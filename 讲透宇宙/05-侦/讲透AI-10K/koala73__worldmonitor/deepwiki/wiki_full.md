# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/seed-freshness-monitor.yml](.github/workflows/seed-freshness-monitor.yml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [docs/solutions/integration-issues/railway-seeder-watch-paths-can-skip-deployments.md](docs/solutions/integration-issues/railway-seeder-watch-paths-can-skip-deployments.md)
- [index.html](index.html)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [scripts/audit-railway-watch-paths.mjs](scripts/audit-railway-watch-paths.mjs)
- [scripts/check-seed-freshness.mjs](scripts/check-seed-freshness.mjs)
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
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [tests/railway-watch-path-audit.test.mjs](tests/railway-watch-path-audit.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/seed-freshness-monitor.test.mjs](tests/seed-freshness-monitor.test.mjs)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose

This document describes the high-level architecture of World Monitor, including the three-tier deployment model (client, edge functions, relay server), dual runtime execution (web vs desktop), and multi-variant configuration system. It covers the organization of major subsystems, deployment topology, and architectural patterns that govern the codebase.

For details on specific subsystems:
- Application initialization and lifecycle: see [Application Orchestration & Lifecycle](#2.1)
- Variant configuration and build-time customization: see [Multi-Variant System](#2.2)
- Manager responsibilities and delegation: see [Manager Layer Architecture](#2.3)
- Frontend component hierarchy: see [Frontend Application](#3)
- Map rendering system: see [Map System](#4)
- Panel implementations: see [Panel System](#5)
- Data ingestion and processing: see [Data Layer](#6)

---

## System Overview

World Monitor implements a **three-tier architecture** with clear separation between client-side application logic, edge-distributed API layer, and stateful relay servers for long-lived connections.

### High-Level Deployment Topology

```mermaid
graph TB
    subgraph ClientTier["Client Tier"]
        WebBrowser["Web Browser<br/>Vanilla TypeScript SPA"]
        DesktopApp["Desktop Application<br/>Tauri 2.x (Rust + WebView)"]
    end
    
    subgraph EdgeTier["Edge Tier (Vercel)"]
        EdgeFunctions["Edge Functions<br/>api/*.js (60+ endpoints)"]
        BootstrapAPI["bootstrap.js<br/>15-key hydration pipeline"]
        RSSProxy["rss-proxy.js<br/>Feed aggregation"]
        TheaterAPI["theater-posture.js<br/>Military analysis"]
    end
    
    subgraph RelayTier["Relay Tier (Railway)"]
        AISRelay["ais-relay.cjs<br/>WebSocket hub"]
        TelegramPoller["Telegram MTProto<br/>26 OSINT channels"]
        UCDPSeeder["UCDP conflict seeder"]
        OREFPoller["OREF siren poller"]
    end
    
    subgraph StorageTier["Storage Tier"]
        Redis["Redis (Upstash)<br/>3-tier caching"]
        R2["Cloudflare R2<br/>PMTiles + GeoJSON"]
        IndexedDB["IndexedDB<br/>Circuit breaker cache"]
    end
    
    WebBrowser --> EdgeFunctions
    DesktopApp --> LocalSidecar["local-api-server.mjs<br/>Node.js on localhost:46123"]
    LocalSidecar --> EdgeFunctions
    
    EdgeFunctions --> Redis
    EdgeFunctions --> RSSProxy
    EdgeFunctions --> BootstrapAPI
    EdgeFunctions --> TheaterAPI
    
    RSSProxy --> AISRelay
    EdgeFunctions --> AISRelay
    AISRelay --> TelegramPoller
    AISRelay --> UCDPSeeder
    AISRelay --> OREFPoller
    
    WebBrowser --> R2
    DesktopApp --> R2
    WebBrowser --> IndexedDB
    DesktopApp --> IndexedDB
```

**Sources:** [README.md:51-63](), [src/App.ts:88-100](), [package.json:57-65](), [vercel.json:25-53]()

### Three-Tier Breakdown

| Tier | Components | Responsibilities | Deployment |
|------|-----------|------------------|------------|
| **Client** | TypeScript SPA, Tauri app | UI rendering, state management, ML inference | Browser / Desktop OS |
| **Edge** | Vercel Edge Functions | API proxying, caching, protobuf services | Vercel Edge (global) |
| **Relay** | Railway long-lived processes | WebSocket streaming, polling, background jobs | Railway containers |

**Key architectural decisions:**
- **Edge-first API design:** Lightweight stateless handlers with aggressive Redis caching (3-tier: memory → Redis → upstream).
- **Relay server for stateful workloads:** Long-lived WebSocket connections (AIS), Telegram polling, and OREF siren polling run on a persistent relay [src/services/index.ts:25-28]().
- **Client-side circuit breakers:** Used in `DataLoaderManager` to ensure availability during upstream failures [src/app/data-loader.ts:1-165]().
- **Dual runtime model:** Same frontend codebase runs in browser and desktop (Tauri) with runtime detection [src/services/runtime.ts:77-78]().

**Sources:** [src/App.ts:25-31](), [src/app/data-loader.ts:1-165](), [src/services/runtime.ts:77-78]()

---

## Frontend Application Architecture

The frontend is a **vanilla TypeScript SPA** built with Vite. The `App` class orchestrates specialized manager modules following the **manager pattern** via shared `AppContext`.

### Core Class Structure

The following diagram bridges the natural language system components to the specific TypeScript classes and files.

```mermaid
graph TB
    App["App<br/>(src/App.ts)"]
    AppContext["AppContext<br/>(src/app/app-context.ts)"]
    
    PanelLayout["PanelLayoutManager<br/>(src/app/panel-layout.ts)"]
    DataLoader["DataLoaderManager<br/>(src/app/data-loader.ts)"]
    EventHandler["EventHandlerManager<br/>(src/app/event-handlers.ts)"]
    RefreshScheduler["RefreshScheduler<br/>(src/app/refresh-scheduler.ts)"]
    SearchManager["SearchManager<br/>(src/app/search-manager.ts)"]
    CountryIntel["CountryIntelManager<br/>(src/app/country-intel.ts)"]
    
    MapContainer["MapContainer<br/>(src/components/MapContainer.ts)"]
    DeckGLMap["DeckGLMap<br/>(src/components/DeckGLMap.ts)"]
    MapComponent["MapComponent<br/>(src/components/Map.ts)"]
    
    NewsPanel["NewsPanel<br/>(src/components/NewsPanel.ts)"]
    LiveNewsPanel["LiveNewsPanel<br/>(src/components/LiveNewsPanel.ts)"]
    
    App --> AppContext
    App --> PanelLayout
    App --> DataLoader
    App --> EventHandler
    App --> RefreshScheduler
    App --> SearchManager
    App --> CountryIntel
    
    PanelLayout --> MapContainer
    PanelLayout --> NewsPanel
    PanelLayout --> LiveNewsPanel
    
    MapContainer --> DeckGLMap
    MapContainer --> MapComponent
```

**Sources:** [src/App.ts:98-106](), [src/app/panel-layout.ts:1-10](), [src/app/data-loader.ts:1-165](), [src/components/MapContainer.ts:1-20]()

### Initialization Sequence

The `App` initialization follows a structured sequence:

1. **DB & ML initialization**: `initDB()` and `mlWorker` startup [src/App.ts:23-35]().
2. **Bootstrap hydration**: Pre-fetches critical data via `fetchBootstrapData()` to populate the UI instantly [src/services/bootstrap.ts:89-94]().
3. **Layout construction**: `PanelLayoutManager` creates the map and panel grid [src/app/panel-layout.ts:90-150]().
4. **Manager initialization**: Search, event handlers, and URL sync are established [src/App.ts:98-107]().
5. **Data loading**: `loadAllData()` triggers parallel fetching for all enabled layers and panels [src/app/data-loader.ts:1-165]().
6. **Refresh scheduling**: `RefreshScheduler` begins polling cycles [src/App.ts:103-103]().

**Sources:** [src/App.ts:23-107](), [src/app/panel-layout.ts:90-150](), [src/services/bootstrap.ts:89-94]()

---

## Dual Runtime Model

World Monitor supports two deployment modes from a single codebase: browser (CORS-restricted) and desktop (localhost sidecar, no CORS).

### Desktop vs Web Runtime Architecture

```mermaid
graph TB
    FetchCall["fetch('/api/...')"]
    RuntimeCheck{"isDesktopRuntime()"}
    
    WebPath["Web Path<br/>(CORS Restricted)"]
    DesktopPath["Desktop Path<br/>(No CORS)"]
    
    VercelEdge["api.worldmonitor.app<br/>Vercel Edge Function"]
    LocalSidecar["localhost:46123<br/>local-api-server.mjs"]
    
    WebPath --> VercelEdge
    DesktopPath --> LocalSidecar
    LocalSidecar -->|Optional Fallback| VercelEdge
```

**Sources:** [src/services/runtime.ts:77-78](), [src-tauri/tauri.conf.json:1-50](), [src/App.ts:77-77]()

**Desktop-specific features:**
- **Local API Sidecar**: A Node.js process `local-api-server.mjs` handles API requests locally, bypassing browser CORS and enabling native features [src-tauri/sidecar/local-api-server.mjs:1-50]().
- **Native Integration**: Tauri 2.x provides access to the OS filesystem, keychain, and system menus [src-tauri/tauri.conf.json:1-79]().
- **Feature Gating**: Some features are locked or enhanced on desktop based on runtime detection, such as `cii` and `strategic-risk` [src/config/panels.ts:33-34]().

---

## Multi-Variant System

The codebase supports **six application variants** (full, tech, finance, commodity, happy, energy) built from a single source tree using environment variables like `VITE_VARIANT`.

| Variant | Purpose | Key Data Focus |
|---------|---------|----------------|
| **full** | Geopolitical Intelligence | Conflicts, military bases, nuclear sites, sanctions [src/config/panels.ts:24-52]() |
| **tech** | Technology & Infrastructure | Datacenters, subsea cables, startup hubs, AI/ML news [src/config/panels.ts:66-70]() |
| **finance** | Markets & Macroeconomics | Stock exchanges, central banks, commodities, ETF flows [src/config/panels.ts:56-65]() |
| **commodity** | Resource Security | Mining sites, processing plants, energy complex [src/config/panels.ts:53-55]() |
| **happy** | Positive News | Global giving, species recovery, renewable energy [src/config/panels.ts:114-119]() |

**Sources:** [src/config/panels.ts:24-119](), [package.json:34-38](), [README.md:17-23]()

For details on the variant system, see [Multi-Variant System](#2.2).

---

## Manager Layer Architecture

The application logic is partitioned into six core manager classes, each with a distinct domain of responsibility.

| Manager | Responsibility |
|---------|----------------|
| `PanelLayoutManager` | Manages the DOM grid, panel resizing, and drag-and-drop lifecycle [src/app/panel-layout.ts:90-150](). |
| `DataLoaderManager` | Orchestrates parallel data fetching and distribution to panels and map layers [src/app/data-loader.ts:1-165](). |
| `EventHandlerManager` | Handles global events: keyboard shortcuts, URL state sync, and idle detection [src/app/event-handlers.ts:1-100](). |
| `RefreshScheduler` | Manages background polling intervals with smart jitter and tab-visibility awareness [src/app/refresh-scheduler.ts:103-103](). |
| `SearchManager` | Maintains the fuzzy search index for panels, layers, and command palette [src/app/search-manager.ts:102-102](). |
| `CountryIntelManager` | Aggregates country-specific data for briefings and instability scoring [src/app/country-intel.ts:98-98](). |

**Sources:** [src/App.ts:98-106](), [src/app/panel-layout.ts:90-150](), [src/app/data-loader.ts:1-165]()

For details on manager responsibilities, see [Manager Layer Architecture](#2.3).

---

# Page: Application Orchestration & Lifecycle

# Application Orchestration & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pro-test/src/debugbear-rum.ts](pro-test/src/debugbear-rum.ts)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts](server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts)
- [src/App.ts](src/App.ts)
- [src/app/app-context.ts](src/app/app-context.ts)
- [src/app/country-intel.ts](src/app/country-intel.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/bootstrap/debugbear-rum.ts](src/bootstrap/debugbear-rum.ts)
- [src/bootstrap/sentry-defer.ts](src/bootstrap/sentry-defer.ts)
- [src/bootstrap/sentry-init.ts](src/bootstrap/sentry-init.ts)
- [src/components/CountryBriefPage.ts](src/components/CountryBriefPage.ts)
- [src/components/CountryBriefPanel.ts](src/components/CountryBriefPanel.ts)
- [src/components/CountryDeepDivePanel.ts](src/components/CountryDeepDivePanel.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/ResilienceWidget.ts](src/components/ResilienceWidget.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/components/resilience-widget-utils.ts](src/components/resilience-widget-utils.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/main.ts](src/main.ts)
- [src/services/country-instability.ts](src/services/country-instability.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/styles/country-deep-dive.css](src/styles/country-deep-dive.css)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/supplier-route-risk.ts](src/utils/supplier-route-risk.ts)
- [tests/country-evidence-bundle-export.test.mts](tests/country-evidence-bundle-export.test.mts)
- [tests/csp-filter.test.mjs](tests/csp-filter.test.mjs)
- [tests/debugbear-rum.test.mts](tests/debugbear-rum.test.mts)
- [tests/helpers/country-deep-dive-panel-harness.mjs](tests/helpers/country-deep-dive-panel-harness.mjs)
- [tests/multi-sector-cost-shock.test.mjs](tests/multi-sector-cost-shock.test.mjs)
- [tests/resilience-country-brief.test.mjs](tests/resilience-country-brief.test.mjs)
- [tests/resilience-widget.test.mts](tests/resilience-widget.test.mts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/search-open-state-machine.test.mjs](tests/search-open-state-machine.test.mjs)
- [tests/sentry-beforesend.test.mjs](tests/sentry-beforesend.test.mjs)
- [tests/sentry-defer-replay.test.mts](tests/sentry-defer-replay.test.mts)
- [tests/supplier-route-risk.test.mjs](tests/supplier-route-risk.test.mjs)

</details>



The `App` class [src/App.ts:164-1191]() serves as the root orchestrator for World Monitor. It follows a **manager pattern** where specialized concerns are delegated to six manager classes. The `App` class is responsible for instantiating managers, wiring cross-manager callbacks, and coordinating the initialization/teardown lifecycle.

The application architecture consists of:
- **App**: Root orchestrator that owns manager instances.
- **AppContext**: Shared state container passed to all managers.
- **Managers**: Specialized classes handling layout, data, events, refresh, search, and country intelligence.
- **Callbacks**: Cross-manager communication through dependency injection.

---

## Manager Pattern Architecture

### Manager Layer Overview

**Diagram: Manager Architecture and Responsibilities**

```mermaid
graph TB
    subgraph "App_Class_Root_Orchestrator"
        APP["App<br/>src/App.ts"]
        CONTEXT["AppContext<br/>src/app/app-context.ts"]
    end
    
    subgraph "Manager_Layer"
        PANEL_LAYOUT["PanelLayoutManager<br/>src/app/panel-layout.ts"]
        DATA_LOADER["DataLoaderManager<br/>src/app/data-loader.ts"]
        EVENT_HANDLER["EventHandlerManager<br/>src/app/event-handlers.ts"]
        REFRESH_SCHED["RefreshScheduler<br/>src/app/refresh-scheduler.ts"]
        SEARCH_MGR["SearchManager<br/>src/app/search-manager.ts"]
        COUNTRY_INTEL["CountryIntelManager<br/>src/app/country-intel.ts"]
    end
    
    subgraph "Supporting_Modules"
        DESKTOP_UPD["DesktopUpdater<br/>src/app/desktop-updater.ts"]
    end
    
    APP --> CONTEXT
    CONTEXT -. "shared state" .-> PANEL_LAYOUT
    CONTEXT -. "shared state" .-> DATA_LOADER
    CONTEXT -. "shared state" .-> EVENT_HANDLER
    CONTEXT -. "shared state" .-> REFRESH_SCHED
    CONTEXT -. "shared state" .-> SEARCH_MGR
    CONTEXT -. "shared state" .-> COUNTRY_INTEL
    
    APP -- "owns & coordinates" --> PANEL_LAYOUT
    APP -- "owns & coordinates" --> DATA_LOADER
    APP -- "owns & coordinates" --> EVENT_HANDLER
    APP -- "owns & coordinates" --> REFRESH_SCHED
    APP -- "owns & coordinates" --> SEARCH_MGR
    APP -- "owns & coordinates" --> COUNTRY_INTEL
    APP -- "owns & coordinates" --> DESKTOP_UPD
    
    PANEL_LAYOUT -. "callbacks" .-> DATA_LOADER
    DATA_LOADER -. "callbacks" .-> PANEL_LAYOUT
    DATA_LOADER -. "callbacks" .-> SEARCH_MGR
    EVENT_HANDLER -. "callbacks" .-> DATA_LOADER
    EVENT_HANDLER -. "callbacks" .-> REFRESH_SCHED
```

**Sources:** [src/App.ts:88-107](), [src/app/app-context.ts:1-120]()

### Manager Responsibilities

| Manager | Responsibilities | Key Methods |
|---------|-----------------|-------------|
| **PanelLayoutManager** | DOM rendering, panel lifecycle, drag-and-drop, grid management, and entitlement gating. | `renderLayout()`, `init()`, `updatePanelGating()` [src/app/panel-layout.ts:127-188]() |
| **DataLoaderManager** | Data fetching, caching, layer loading, and intelligence aggregation. | `loadAllData()`, `loadDataForLayer()`, `hydrateHappyPanelsFromCache()` [src/app/data-loader.ts:1-165]() |
| **EventHandlerManager** | Global event handlers, keyboard shortcuts, URL sync, and theme switching. | `init()`, `setupEventListeners()`, `setupUrlStateSync()` [src/app/event-handlers.ts:204-211]() |
| **RefreshScheduler** | Polling intervals, hidden-tab detection, and conditional refresh logic. | `scheduleRefresh()`, `flushStaleRefreshes()`, `setHiddenSince()` [src/app/refresh-scheduler.ts:1-178]() |
| **SearchManager** | Search index, command palette, fuzzy matching, and result navigation. | `init()`, `updateSearchIndex()`, `handleSearchResult()` [src/app/search-manager.ts:1-200]() |
| **CountryIntelManager** | Country modal, brief generation, and country-specific data aggregation. | `init()`, `openCountryBriefByCode()`, `refreshOpenBrief()` [src/app/country-intel.ts:1-150]() |

**Sources:** [src/app/panel-layout.ts:127-188](), [src/App.ts:94-106](), [src/app/refresh-scheduler.ts:1-178]()

---

## Application Lifecycle

### Constructor and Manager Instantiation

The `App` constructor [src/App.ts:164-338]() performs variant detection, storage migration, and manager instantiation. It wires cross-manager callbacks to ensure that when data is loaded, the search index or panel UI can update without direct tight coupling.

**Diagram: Constructor Initialization Sequence**

```mermaid
sequenceDiagram
    participant Constructor as App Constructor
    participant Storage as localStorage
    participant State as AppContext
    participant Managers as Manager Instances
    
    Constructor->>Storage: Load variant, monitors, panels, mapLayers
    Constructor->>Storage: Check variant migration (v1.9, v2.5)
    alt Variant Changed
        Constructor->>Storage: Clear settings via STORAGE_KEYS
        Constructor->>Storage: Reset to VARIANT_DEFAULTS
    end
    
    Constructor->>State: Build AppContext object
    Note over State: panels, panelSettings, mapLayers,<br/>allNews, intelligenceCache, monitors
    
    Constructor->>Managers: Instantiate RefreshScheduler
    Constructor->>Managers: Instantiate CountryIntelManager
    Constructor->>Managers: Instantiate DesktopUpdater
    
    Constructor->>Managers: Instantiate DataLoaderManager<br/>(with posture & brief callbacks)
    Constructor->>Managers: Instantiate SearchManager<br/>(with country brief callback)
    Constructor->>Managers: Instantiate PanelLayoutManager<br/>(with data & story callbacks)
    Constructor->>Managers: Instantiate EventHandlerManager<br/>(with search & data callbacks)
    
    Constructor->>Constructor: Wire dataLoader.updateSearchIndex = searchManager.updateSearchIndex
    Constructor->>Constructor: Register modules for destroy()
```

**Sources:** [src/App.ts:164-338](), [src/config/variant.ts:1-15]()

### Initialization Sequence

The `init()` method [src/App.ts:340-524]() coordinates initialization in nine distinct phases, from low-level database setup to high-level UI tracking.

**Diagram: Application Initialization Phases**

```mermaid
graph TB
    INIT_START["init() entry<br/>src/App.ts:340"]
    
    PHASE1["Phase 1: Database & Runtime"]
    INIT_DB["initDB()<br/>IndexedDB setup"]
    INIT_I18N["initI18n()<br/>Load locale"]
    ML_WORKER["mlWorker.init()<br/>Browser model ready"]
    SIDECAR_WAIT["waitForSidecarReady()<br/>Desktop: 3s timeout"]
    BOOTSTRAP["fetchBootstrapData()<br/>Hydrate cache from Redis"]
    
    PHASE2["Phase 2: User Location"]
    USER_REGION["resolveUserRegion()<br/>IP-based lookup"]
    PRECISE_COORDS["resolvePreciseUserCoordinates()<br/>Mobile only"]
    
    PHASE3["Phase 3: Layout"]
    PANEL_INIT["panelLayoutManager.init()<br/>renderLayout(), createPanels()"]
    SHOW_PRO["showProBanner()<br/>Community widget"]
    
    PHASE4["Phase 4: Variant Hydration"]
    HAPPY_CHECK{"SITE_VARIANT === 'happy'?"}
    HAPPY_HYDRATE["dataLoader.hydrateHappyPanelsFromCache()"]
    
    PHASE5["Phase 5: UI Components"]
    SIGNAL_MODAL["new SignalModal()"]
    INTEL_BADGE["new IntelligenceGapBadge()<br/>Desktop only"]
    BREAKING_BANNER["new BreakingNewsBanner()<br/>Desktop only"]
    
    PHASE6["Phase 6: Event Setup"]
    HEADER_CLOCK["eventHandlers.startHeaderClock()"]
    SETTINGS["eventHandlers.setupUnifiedSettings()"]
    
    PHASE7["Phase 7: Search & Intel"]
    SEARCH_INIT["searchManager.init()"]
    COUNTRY_INIT["countryIntel.init()"]
    EVENT_INIT["eventHandlers.init()"]
    URL_SYNC["eventHandlers.setupUrlStateSync()"]
    DEEPLINK["handleDeepLinks()<br/>Check ?c= or ?country="]
    
    PHASE8["Phase 8: Data Load"]
    SYNC_FRESHNESS["dataLoader.syncDataFreshnessWithLayers()"]
    LOAD_DATA["dataLoader.loadAllData()<br/>Parallel data fetch"]
    START_LEARNING["startLearning()<br/>CII learning mode"]
    
    PHASE9["Phase 9: Refresh & Updates"]
    REFRESH["setupRefreshIntervals()<br/>Schedule polling"]
    DESKTOP_UPDATE["desktopUpdater.init()<br/>Check for updates"]
    ANALYTICS["trackEvent('wm_app_loaded')"]
    
    INIT_START --> PHASE1
    PHASE1 --> INIT_DB
    PHASE1 --> BOOTSTRAP
    
    BOOTSTRAP --> PHASE2
    PHASE2 --> USER_REGION
    
    USER_REGION --> PHASE3
    PHASE3 --> PANEL_INIT
    
    PANEL_INIT --> PHASE4
    PHASE4 --> HAPPY_CHECK
    HAPPY_CHECK -->|Yes| HAPPY_HYDRATE
    HAPPY_CHECK -->|No| PHASE5
    HAPPY_HYDRATE --> PHASE5
    
    PHASE5 --> SIGNAL_MODAL
    
    SIGNAL_MODAL --> PHASE6
    PHASE6 --> SETTINGS
    
    SETTINGS --> PHASE7
    PHASE7 --> SEARCH_INIT
    PHASE7 --> EVENT_INIT
    PHASE7 --> DEEPLINK
    
    DEEPLINK --> PHASE8
    PHASE8 --> LOAD_DATA
    
    LOAD_DATA --> PHASE9
    PHASE9 --> REFRESH
    PHASE9 --> DESKTOP_UPDATE
```

**Sources:** [src/App.ts:340-524](), [src/services/bootstrap.ts:88-94](), [src/services/runtime.ts:77-78]()

---

## AppContext: Shared State Container

The `AppContext` [src/app/app-context.ts:13-112]() is the "source of truth" passed to all components and managers. It contains references to active panels, the map container, and the global data cache.

| Category | Key Properties |
|----------|----------------|
| **Component Refs** | `map`, `panels`, `newsPanels`, `unifiedSettings`, `signalModal` |
| **Data Cache** | `allNews`, `newsByCategory`, `latestMarkets`, `latestPredictions`, `intelligenceCache` |
| **Configuration** | `panelSettings`, `mapLayers`, `disabledSources`, `currentTimeRange` |
| **Runtime Flags** | `isMobile`, `isDesktopApp`, `initialLoadComplete`, `isIdle`, `isPlaybackMode` |
| **Tracking** | `inFlight` (pending requests), `seenGeoAlerts`, `monitors` |

**Sources:** [src/app/app-context.ts:13-112](), [src/App.ts:250-301]()

---

## Refresh & Connectivity Lifecycle

### Refresh Scheduling

The `setupRefreshIntervals()` method [src/App.ts:577-683]() configures the polling loops via `RefreshScheduler`. Polling frequency is determined by `REFRESH_INTERVALS` defined in the configuration.

- **Global Data**: News (`loadNews`) and Markets (`loadMarkets`) refresh on fixed intervals (e.g., 10m for news) [src/App.ts:583-594]().
- **Conditional Refreshes**: Layers like `weather`, `natural`, and `ais` only poll if their respective map layers are enabled [src/App.ts:614-637]().
- **Viewport Optimization**: Intelligence panels (`strategic-posture`, `strategic-risk`) refresh more frequently if they are near the viewport [src/App.ts:129-132]().

### Connectivity UI Management

The `updateConnectivityUi()` method [src/App.ts:129-162]() monitors network status and bootstrap hydration source:
- **Live**: Data is fetched from the production API [src/services/bootstrap.ts:91]().
- **Cached**: Data is loaded from local persistence or the `bootstrap` cache due to network failure or offline state [src/services/persistent-cache.ts:96]().

**Sources:** [src/App.ts:577-683](), [src/App.ts:129-162](), [src/app/refresh-scheduler.ts:1-178]()

---

## Teardown and Resource Cleanup

The application handles clean teardown to prevent memory leaks, especially important in the Tauri desktop runtime and during development HMR.

### Destroy Sequence

The `destroy()` method [src/App.ts:1143-1191]() executes the following:
1. **Set `isDestroyed` flag**: Stops any in-flight async processes from updating state [src/App.ts:1144]().
2. **Clear Intervals**: Stops the header clock and snapshot saving loop [src/App.ts:1147-1149]().
3. **Module Cleanup**: Iterates through the `modules` array (containing managers) and calls `destroy()` on each [src/App.ts:1152-1154]().
4. **Service Cleanup**: Calls `destroyBreakingNewsAlerts()` and `disconnectAisStream()` [src/App.ts:1158-1159]().
5. **Worker Termination**: Terminates the `mlWorker` if it exists [src/App.ts:1174]().

**Sources:** [src/App.ts:1143-1191](), [src/app/panel-layout.ts:127-188]()

---

# Page: Multi-Variant System

# Multi-Variant System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [index.html](index.html)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [settings.html](settings.html)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/config/map-layer-definitions.ts](src/config/map-layer-definitions.ts)
- [src/config/variants/commodity.ts](src/config/variants/commodity.ts)
- [src/config/variants/finance.ts](src/config/variants/finance.ts)
- [src/config/variants/full.ts](src/config/variants/full.ts)
- [src/config/variants/happy.ts](src/config/variants/happy.ts)
- [src/config/variants/tech.ts](src/config/variants/tech.ts)
- [src/e2e/map-harness.ts](src/e2e/map-harness.ts)
- [src/e2e/mobile-map-integration-harness.ts](src/e2e/mobile-map-integration-harness.ts)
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
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document explains World Monitor's multi-variant architecture, which enables deployment of six distinct application profiles from a single codebase. The variant system controls panel visibility, map layer defaults, feed sources, and branding through build-time configuration and runtime detection. This architecture allows the platform to serve specialized audiences (e.g., finance professionals vs. tech enthusiasts) while maintaining a unified core.

For application initialization and lifecycle management, see [2.1 Application Orchestration & Lifecycle](). For data loading behavior specific to variants, see [6.1 Data Loading & Distribution]().

---

## Variant Profiles

World Monitor supports six application variants, each optimized for a specific domain:

| Variant      | Subdomain                   | Focus Area                        | Feed Categories | Key Layers                                  |
|--------------|----------------------------|-----------------------------------|-----------------|---------------------------------------------|
| **full**     | worldmonitor.app           | Geopolitics, military, conflicts  | 15 Categories   | `conflicts`, `bases`, `hotspots`, `military` |
| **tech**     | tech.worldmonitor.app      | Startups, AI/ML, hardware         | Tech-focused    | `datacenters`, `startupHubs`, `techHQs`     |
| **finance**  | finance.worldmonitor.app   | Markets, trading, central banks   | Finance-focused | `stockExchanges`, `financialCenters`        |
| **happy**    | happy.worldmonitor.app     | Positive news, conservation       | Positive-only   | `positiveEvents`, `kindness`                |
| **commodity**| commodity.worldmonitor.app | Mining, metals, energy resources  | Commodity-focused| `miningSites`, `processingPlants`           |
| **energy**   | energy.worldmonitor.app    | Oil, gas, renewables, grid        | Energy-focused  | `pipelines`, `refineries`, `powerGrid`      |

Each variant has distinct:
- Default panel visibility defined in `DEFAULT_PANELS` [src/config/variants/full.ts:19-54]()
- Default map layer toggles [src/config/variants/full.ts:57-116]()
- RSS feed sources defined in variant-specific config files such as `src/config/variants/tech.ts` [src/config/variants/tech.ts:31-135]() and `src/config/variants/finance.ts` [src/config/variants/finance.ts:28-106]()
- Meta tags (title, description, keywords, OG tags) managed via `VARIANT_META` [src/config/variant-meta.ts:1-50]()

**Sources:** [README.md:18-23](), [README.md:59-59](), [src/config/variants/full.ts:19-116](), [src/config/variants/tech.ts:31-135](), [src/config/variants/finance.ts:28-106]()

---

## Build-Time Configuration

### Environment Variable Selection

Variants are selected at build time via the `VITE_VARIANT` environment variable. The `package.json` defines specific build scripts for each variant [package.json:60-65]().

### HTML Meta Tag Injection and Rewrites

The build process generates variant-specific HTML files. The `vercel.json` configuration uses host-based rewrites to serve the correct entry point (e.g., `dashboard-tech.html` for `tech.worldmonitor.app`) [vercel.json:46-51]().

**Diagram: Build-Time Variant Pipeline**

```mermaid
graph TB
    subgraph "Build Pipeline (package.json)"
        Script["npm run build:tech"]
        Env["VITE_VARIANT=tech"]
    end

    subgraph "Vite Orchestration (vite.config.ts)"
        Config["defineConfig"]
        Plugin["htmlVariantPlugin"]
        Meta["VARIANT_META<br/>(src/config/variant-meta.ts)"]
    end

    subgraph "Output Artifacts"
        Index["dashboard.html"]
        TechDash["dashboard-tech.html"]
        FinDash["dashboard-finance.html"]
    end

    Script --> Env
    Env --> Config
    Config --> Plugin
    Meta --> Plugin
    Plugin --> TechDash
    Plugin --> FinDash
    Plugin --> Index
```

**Sources:** [package.json:60-65](), [vercel.json:46-51](), [vite.config.ts:9-14](), [src/config/variant-meta.ts:1-50]()

### Tree-Shaking and Bundle Optimization

To minimize bundle size, the system employs `manualChunks` in `vite.config.ts` to group domain-specific panels into clusters (e.g., `panels-markets`, `panels-energy`, `panels-defense`) [vite.config.ts:91-140](). This allows variants to avoid loading code for unrelated domains.

**Sources:** [vite.config.ts:45-53](), [vite.config.ts:91-140]()

---

## Runtime Detection

### Variant Resolution Strategy

The `SITE_VARIANT` is determined by inspecting the current environment or the hostname.

**Diagram: Runtime Variant Detection Logic**

```mermaid
graph TB
    subgraph "Resolution Logic (src/config/variant.ts)"
        Start["App Initialization"]
        CheckStored["localStorage.getItem<br/>('worldmonitor-variant')"]
        CheckHostname["window.location.hostname"]
        
        Start --> CheckStored
        CheckStored -->|"exists"| UseStored["SITE_VARIANT = stored"]
        CheckStored -->|"null"| CheckHostname
        
        CheckHostname -->|"tech.worldmonitor.app"| SetTech["SITE_VARIANT = 'tech'"]
        CheckHostname -->|"finance.worldmonitor.app"| SetFinance["SITE_VARIANT = 'finance'"]
        CheckHostname -->|"worldmonitor.app"| SetFull["SITE_VARIANT = 'full'"]
    end

    subgraph "State Persistence"
        Storage["STORAGE_KEYS.variant"]
    end

    SetTech --> Storage
    SetFinance --> Storage
    SetFull --> Storage
```

**Sources:** [src/config/variant.ts:1-40]()

### Variant Change Handling

When a variant change is detected, the application logic resets specific local storage keys to ensure a clean state. It clears `STORAGE_KEYS.mapLayers` and `STORAGE_KEYS.panels` [src/config/variants/base.ts:66-75]() to force a reload of variant-specific defaults.

**Sources:** [src/config/variants/base.ts:66-75]()

---

## Variant-Specific Configurations

### Panel Visibility

Visibility is managed via `DEFAULT_PANELS` in each variant's configuration file. The application merges these based on the active `SITE_VARIANT`.

| Panel Key | Full | Tech | Finance | Happy | Energy |
|-----------|------|------|---------|-------|--------|
| `map`     | Enabled | Enabled | Enabled | Enabled | Enabled |
| `intel`   | Enabled | Disabled | Disabled | Disabled | Disabled |
| `markets` | Enabled | Enabled | Enabled | Disabled | Enabled |
| `energy`  | Enabled | Disabled | Disabled | Disabled | Enabled |
| `positive`| Disabled | Disabled | Disabled | Enabled | Disabled |

**Sources:** [src/config/variants/full.ts:19-54](), [src/config/variants/tech.ts:1-130](), [src/config/variants/finance.ts:1-110]()

### Map Layer Defaults

Map layers are restricted by variant using the `DEFAULT_MAP_LAYERS` definition.
- **Full:** Focuses on `conflicts`, `bases`, `nuclear`, and `sanctions` [src/config/variants/full.ts:62-70]().
- **Tech:** Focuses on `datacenters`, `startupHubs`, and `cloudRegions` [src/e2e/map-harness.ts:157-171]().
- **Energy:** Focuses on `pipelines`, `refineries`, and `powerGrid`.

**Sources:** [src/config/variants/full.ts:57-116](), [src/e2e/map-harness.ts:138-193]()

### Feed Source Filtering

The `FEEDS` object is defined uniquely in each variant configuration.
- `src/config/variants/tech.ts` includes categories like `ai`, `startups`, and `hardware` [src/config/variants/tech.ts:31-135]().
- `src/config/variants/finance.ts` focuses on `markets`, `forex`, `bonds`, and `centralbanks` [src/config/variants/finance.ts:28-85]().

**Sources:** [src/config/variants/tech.ts:31-135](), [src/config/variants/finance.ts:28-106]()

---

## Deployment and Routing

### Web Deployments
On Vercel, `vercel.json` defines host-based redirects and rewrites to ensure subdomains map to the correct dashboard files [vercel.json:5-51]().

### Desktop Deployments
For Tauri apps, the variant can be fixed at build time using the `VITE_VARIANT` environment variable [package.json:59-65](). The desktop app branding and dataset defaults are configured to support World and Tech variants specifically [src-tauri/tauri.conf.json:45-46](). The desktop runtime also includes a `RuntimeConfigPanel` for managing secrets across variants [src/components/RuntimeConfigPanel.ts]().

**Sources:** [vercel.json:5-51](), [package.json:59-65](), [src-tauri/tauri.conf.json:45-46](), [src/components/RuntimeConfigPanel.ts]()

---

# Page: Manager Layer Architecture

# Manager Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [scripts/enforce-safe-html.mjs](scripts/enforce-safe-html.mjs)
- [scripts/generate-oref-locations.mjs](scripts/generate-oref-locations.mjs)
- [scripts/safe-html-baseline.json](scripts/safe-html-baseline.json)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/App.ts](src/App.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/refresh-scheduler.ts](src/app/refresh-scheduler.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/ChokepointStripPanel.ts](src/components/ChokepointStripPanel.ts)
- [src/components/ClimateNewsPanel.ts](src/components/ClimateNewsPanel.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/OrefSirensPanel.ts](src/components/OrefSirensPanel.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/oref-alerts.ts](src/services/oref-alerts.ts)
- [src/services/oref-locations.ts](src/services/oref-locations.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/sanitize.ts](src/utils/sanitize.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/flush-stale-refreshes.test.mjs](tests/flush-stale-refreshes.test.mjs)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/oref-breaking.test.mjs](tests/oref-breaking.test.mjs)
- [tests/oref-locations.test.mjs](tests/oref-locations.test.mjs)
- [tests/safe-html-guard.test.mjs](tests/safe-html-guard.test.mjs)
- [tests/sanitize-safe-html.test.mts](tests/sanitize-safe-html.test.mts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/smart-poll-loop.test.mjs](tests/smart-poll-loop.test.mjs)

</details>



## Purpose and Scope

This document describes the **manager layer** — a set of six specialized orchestrator classes that coordinate the World Monitor application's major subsystems. Each manager owns a distinct domain of responsibility and communicates with other managers through explicit callback interfaces defined in `App.ts`.

For information about the application's overall structure and lifecycle, see [Application Orchestration & Lifecycle](2.1). For panel-specific implementation details, see [Panel System](5). For data ingestion and caching, see [Data Layer](6).

---

## Manager Pattern Overview

The application implements a **manager-orchestrator pattern** where the `App` class delegates specialized concerns to six independent manager modules. These managers are instantiated in the `App` constructor and stored as private members [src/App.ts:257-268]().

| Manager | Primary Responsibility | File |
|---------|------------------------|------|
| `PanelLayoutManager` | UI grid, panel lifecycle, DOM structure, and entitlement gating | [src/app/panel-layout.ts:204]() |
| `DataLoaderManager` | Data fetching, distribution, circuit breakers, and geo-convergence | [src/app/data-loader.ts:206]() |
| `EventHandlerManager` | UI event handling, URL sync, idle detection, and TV mode | [src/app/event-handlers.ts:204]() |
| `RefreshScheduler` | Smart polling, jitter, hidden-tab throttling | [src/app/refresh-scheduler.ts:16]() |
| `SearchManager` | Global search index, fuzzy matching, command palette | [src/app/search-manager.ts:18]() |
| `CountryIntelManager` | Country briefs, instability index display | [src/app/country-intel.ts:18]() |

Each manager:
- Receives the shared `AppContext` state object on construction [src/App.ts:303-311]().
- Accepts callback interfaces for cross-manager communication [src/App.ts:313-342]().
- Implements `init()` and `destroy()` lifecycle methods [src/app/app-context.ts:1-2]().
- Operates independently with minimal direct coupling to other managers.

**Sources:** [src/App.ts:257-268](), [src/App.ts:303-353](), [src/app/app-context.ts:1-2]()

---

## Dependency Injection via AppContext

All managers receive an `AppContext` object that serves as a centralized state container and dependency registry. This object contains references to the map, all active panels, and global data stores.

### Code Entity Mapping: AppContext to Managers

The following diagram shows how the `AppContext` (Code Entity Space) provides state to the Manager Layer.

```mermaid
graph TB
    App["App Class<br/>(src/App.ts)"]
    AppContext["AppContext Interface<br/>(src/app/app-context.ts)"]
    
    subgraph "Manager Layer Entities"
        PanelLayout["PanelLayoutManager<br/>(src/app/panel-layout.ts)"]
        DataLoader["DataLoaderManager<br/>(src/app/data-loader.ts)"]
        EventHandler["EventHandlerManager<br/>(src/app/event-handlers.ts)"]
        Refresh["RefreshScheduler<br/>(src/app/refresh-scheduler.ts)"]
        Search["SearchManager<br/>(src/app/search-manager.ts)"]
        CountryIntel["CountryIntelManager<br/>(src/app/country-intel.ts)"]
    end
    
    subgraph "AppContext State Members"
        map["map: MapContainer"]
        panels["panels: Record&lt;string, Panel&gt;"]
        panelSettings["panelSettings: Record&lt;string, PanelConfig&gt;"]
        mapLayers["mapLayers: MapLayers"]
        allNews["allNews: NewsItem[]"]
        latestMarkets["latestMarkets: MarketData[]"]
        intelligenceCache["intelligenceCache: Map&lt;string, any&gt;"]
    end
    
    App --> AppContext
    App --> PanelLayout
    App --> DataLoader
    App --> EventHandler
    App --> Refresh
    App --> Search
    App --> CountryIntel
    
    PanelLayout -.reads/writes.-> AppContext
    DataLoader -.reads/writes.-> AppContext
    EventHandler -.reads/writes.-> AppContext
    Refresh -.reads.-> AppContext
    Search -.reads.-> AppContext
    CountryIntel -.reads/writes.-> AppContext
    
    AppContext --> map
    AppContext --> panels
    AppContext --> panelSettings
    AppContext --> mapLayers
    AppContext --> allNews
    AppContext --> latestMarkets
    AppContext --> intelligenceCache
```

Key `AppContext` properties accessed by managers:
- `map`: Reference to the `MapContainer` facade for rendering map layers [src/app/app-context.ts:13]().
- `panels`: Registry of all instantiated panel components [src/app/app-context.ts:14]().
- `panelSettings`: User's enabled/disabled panel configuration [src/app/app-context.ts:16]().
- `allNews`: Centralized news feed array populated by `DataLoaderManager` [src/app/app-context.ts:25]().
- `latestMarkets`: Market data cache [src/app/app-context.ts:26]().

**Sources:** [src/App.ts:250-301](), [src/app/app-context.ts:1-100](), [src/app/data-loader.ts:246-248]()

---

## Manager Initialization Sequence

Managers are instantiated in the `App` constructor and initialized in a specific order to resolve dependencies during the `App.init()` sequence.

```mermaid
sequenceDiagram
    participant App as App.ts
    participant PLM as PanelLayoutManager
    participant SM as SearchManager
    participant EHM as EventHandlerManager
    participant CIM as CountryIntelManager
    participant DLM as DataLoaderManager
    participant RS as RefreshScheduler
    
    Note over App: App.init() Sequence
    App->>PLM: init() - Render layout & panels
    App->>SM: init() - Build search index
    App->>EHM: init() - Setup event listeners
    App->>CIM: init() - Prepare country modals
    App->>DLM: loadAllData() - Fetch initial data
    App->>RS: scheduleRefresh() - Start polling
```

**Initialization order rationale:**
1. **PanelLayoutManager** initializes first to render the DOM structure and instantiate panels [src/App.ts:420]().
2. **SearchManager** builds its index once panels are registered [src/App.ts:430]().
3. **EventHandlerManager** sets up listeners once the UI is in place [src/App.ts:431]().
4. **DataLoaderManager** performs the first heavy data fetch [src/App.ts:446]().
5. **RefreshScheduler** begins the polling loops once initial data is loaded [src/App.ts:474]().

**Sources:** [src/App.ts:419-520](), [src/app/panel-layout.ts:210](), [src/app/event-handlers.ts:210]()

---

## PanelLayoutManager: UI Grid & Panel Lifecycle

### Responsibilities

- Renders the main application layout including the header and panel grid [src/app/panel-layout.ts:211]().
- Creates and initializes all panel component instances based on variant defaults [src/app/panel-layout.ts:241-280]().
- Manages panel drag-and-drop reordering using Sortable.js [src/app/panel-layout.ts:515-530]().
- Handles panel gating and entitlements, ensuring Pro features are locked for free users [src/app/panel-layout.ts:107-136]().
- Integrates Dodo Payments and subscription status monitoring [src/app/panel-layout.ts:119-125]().

### Key Methods

| Method | Purpose | Trigger |
|--------|---------|---------|
| `renderLayout()` | Injects header, panels grid, and footer HTML | Called once in `init()` [src/app/panel-layout.ts:211]() |
| `createPanels()` | Instantiates panel components based on variant and user settings | Called by `renderLayout()` [src/app/panel-layout.ts:241]() |
| `setupPanelDragDrop()` | Initializes Sortable.js for panel reordering | Called by `renderLayout()` [src/app/panel-layout.ts:515]() |
| `updatePanelGating()` | Re-evaluates which panels should be locked based on auth/pro status | Called on auth state change [src/app/panel-layout.ts:215]() |

### Callbacks to Other Managers

`PanelLayoutManager` receives callbacks to coordinate with other subsystems:

```typescript
export interface PanelLayoutManagerCallbacks {
  openCountryStory: (code: string, name: string) => void;
  openCountryBrief: (code: string) => void;
  loadAllData: () => Promise<void>;
  updateMonitorResults: () => void;
  loadSecurityAdvisories?: () => Promise<void>;
}
```

**Sources:** [src/app/panel-layout.ts:107-136](), [src/app/panel-layout.ts:204-220](), [src/app/panel-layout.ts:241-280]()

---

## DataLoaderManager: Data Fetching & Distribution

### Responsibilities

- Orchestrates parallel data fetching from edge functions and relay servers [src/app/data-loader.ts:182-200]().
- Implements a circuit breaker pattern for the news digest API [src/app/data-loader.ts:103]().
- Distributes fetched data to panels via direct method calls (e.g., `renderNews`, `renderData`) [src/app/data-loader.ts:246-260]().
- Performs geo-convergence detection between different data types (e.g., news and military presence) [src/app/data-loader.ts:81]().
- Manages the circuit breaker cooldown logic to prevent hammering failing endpoints [src/app/data-loader.ts:103]().

### Data Distribution Pattern

The `DataLoaderManager` pushes data directly to components registered in `AppContext.panels`.

```mermaid
graph LR
    DLM["DataLoaderManager<br/>(src/app/data-loader.ts)"]
    
    subgraph "Service Calls"
        fetchNews["runNewsLoadPass()"]
        fetchStocks["publicRpcFetch()"]
        fetchConflict["fetchConflictEvents()"]
    end
    
    subgraph "Distribution to Components"
        NewsPanel["NewsPanel.renderNews()"]
        MarketPanel["MarketPanel.renderData()"]
        Map["MapContainer.setHotspots()"]
    end
    
    DLM --> fetchNews
    DLM --> fetchStocks
    DLM --> fetchConflict
    
    fetchNews --> NewsPanel
    fetchStocks --> MarketPanel
    fetchConflict --> Map
```

**Sources:** [src/app/data-loader.ts:206-250](), [src/app/data-loader.ts:246-260](), [src/app/data-loader.ts:103]()

---

## EventHandlerManager: UI Interactions & State Sync

### Responsibilities

- Wires global UI event listeners including resize, visibility change, and keyboard shortcuts [src/app/event-handlers.ts:210]().
- Syncs map and layer state to the URL query parameters using `debouncedUrlSync` [src/app/event-handlers.ts:117-121]().
- Implements idle detection to pause animations after `IDLE_PAUSE_MS` [src/app/event-handlers.ts:38]().
- Manages TV Mode for the "Happy" variant, including key handling and UI toggles [src/app/event-handlers.ts:91]().
- Handles the "Undo" stack for closed panels [src/app/event-handlers.ts:140-160]().

### Idle Detection Implementation

The manager monitors user activity and pauses the application after 5 minutes of inactivity to save resources.

```typescript
private setupIdleDetection(): void {
  const resetIdle = () => {
    if (this.ctx.isIdle) {
      this.ctx.isIdle = false;
      document.body.classList.remove('animations-paused');
    }
    clearTimeout(this.idleTimeoutId);
    this.idleTimeoutId = setTimeout(() => {
      this.ctx.isIdle = true;
      document.body.classList.add('animations-paused');
    }, this.idlePauseMs);
  };
  // resetIdle is bound to: mousedown, keydown, scroll, touchstart, mousemove
}
```

**Sources:** [src/app/event-handlers.ts:38](), [src/app/event-handlers.ts:210](), [src/styles/main.css:232-237]()

---

## RefreshScheduler: Smart Polling Intervals

### Responsibilities

- Schedules periodic data refreshes for all active data sources [src/app/refresh-scheduler.ts:16]().
- Implements jitter (±10%) to prevent synchronized API requests from multiple clients [src/App.ts:600]().
- Pauses refreshes when the browser tab is hidden using `setHiddenSince` [src/app/event-handlers.ts:201]().
- Executes "stale" refreshes immediately upon tab visibility return [src/app/event-handlers.ts:200]().

### Refresh Intervals

Intervals are defined in `REFRESH_INTERVALS` and applied based on the active map layers and panels [src/App.ts:5]().

| Data Source | Interval | Source |
|-------------|----------|--------|
| News Feeds | 5 min | `REFRESH_INTERVALS.news` |
| Market Data | 2 min | `REFRESH_INTERVALS.markets` |
| AIS Signals | 30 sec | `REFRESH_INTERVALS.ais` |
| Conflict Data| 10 min | `REFRESH_INTERVALS.conflicts` |

**Sources:** [src/App.ts:5](), [src/App.ts:577-680](), [src/app/refresh-scheduler.ts:16]()

---

## SearchManager: Global Search & Command Palette

### Responsibilities

- Maintains a fuzzy search index of panels, map layers, countries, and commands [src/app/search-manager.ts:18]().
- Orchestrates the `SearchModal` UI component [src/components/SearchModal.ts:20]().
- Executes navigation commands (e.g., `goto:mena`, `panel:insights`) and country lookups [src/app/search-manager.ts:100]().

### Searchable Entities

The `SearchManager` registers multiple sources into the search index:
- **Panels**: Localized names from `ALL_PANELS` [src/config/panels.ts:24-100]().
- **Map Layers**: Layer names from `map-layer-definitions` [src/config/map-layer-definitions.ts:122]().
- **Countries**: ISO codes and names from `country-geometry` [src/services/country-geometry.ts:145]().

**Sources:** [src/app/search-manager.ts:18](), [src/components/SearchModal.ts:20]()

---

## CountryIntelManager: Country Intelligence Features

### Responsibilities

- Manages the lifecycle of the `CountryBriefPage` and `CountryBriefPanel` [src/app/country-intel.ts:18]().
- Coordinates country-specific data aggregation for briefings [src/App.ts:98]().
- Handles country deep links (e.g., `?country=UA`) [src/App.ts:538-575]().
- Displays country instability indices and briefing signals [src/app/country-intel.ts:50]().

### Deep Link Processing

The manager processes pending deep links after the application has initialized and initial data is loaded.

```typescript
private handleDeepLinks(): void {
  if (this.pendingDeepLinkCountry) {
    this.countryIntel.openCountryBriefByCode(
      this.pendingDeepLinkCountry, 
      this.pendingDeepLinkExpanded
    );
  }
}
```

**Sources:** [src/App.ts:98](), [src/App.ts:538-575](), [src/app/country-intel.ts:18]()

---

## Inter-Manager Communication Summary

Managers communicate primarily through **callbacks** wired by the `App` class during construction.

| Calling Manager | Called Manager | Purpose |
|-----------------|----------------|---------|
| `EventHandlerManager` | `SearchManager` | `updateSearchIndex()` when layers toggle [src/app/event-handlers.ts:189]() |
| `EventHandlerManager` | `DataLoaderManager` | `loadDataForLayer()` when layer activated [src/app/event-handlers.ts:194]() |
| `DataLoaderManager` | `PanelLayoutManager` | `updateMonitorResults()` on threat detection [src/app/data-loader.ts:124]() |
| `SearchManager` | `CountryIntelManager` | `openCountryBrief()` on search selection [src/app/search-manager.ts:150]() |
| `PanelLayoutManager` | `DataLoaderManager` | `loadAllData()` on manual refresh click [src/app/panel-layout.ts:191]() |

**Sources:** [src/App.ts:313-342](), [src/app/event-handlers.ts:187-202](), [src/app/panel-layout.ts:119-125]()

---

# Page: Frontend Application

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

# Page: Component Architecture & Base Classes

# Component Architecture & Base Classes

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



## Purpose & Scope

This document covers the foundational component architecture of the World Monitor frontend, focusing on the `Panel` base class and common component patterns. It explains the component lifecycle, state management, DOM structure, and premium feature system that underpins all UI panels.

For panel layout and positioning within the grid, see [Manager Layer Architecture](#2.3). For specific panel implementations (news, markets, etc.), see [Panel System](#5).

---

## Panel Base Class Hierarchy

All UI panels in World Monitor extend from a common `Panel` base class, which provides standardized lifecycle management, state handling, and DOM structure.

**Class Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Base Layer"
        Panel["Panel (base class)"]
    end

    subgraph "Implementation Layer"
        NewsPanel["NewsPanel"]
        LiveNewsPanel["LiveNewsPanel"]
        MarketPanel["MarketPanel"]
        CIIPanel["CIIPanel"]
        LiveWebcamsPanel["LiveWebcamsPanel"]
        OtherPanels["40+ Other Panels"]
    end
    
    Panel --> NewsPanel
    Panel --> LiveNewsPanel
    Panel --> MarketPanel
    Panel --> CIIPanel
    Panel --> LiveWebcamsPanel
    Panel --> OtherPanels
    
    Panel -.-> Lifecycle["Lifecycle (init/destroy)"]
    Panel -.-> State["State Management (loading/error/empty)"]
    Panel -.-> DOM["DOM Structure (header/content)"]
    Panel -.-> Resize["Resize Handling (grid spanning)"]
    Panel -.-> Premium["Premium Features (locked/enhanced)"]
```

**Sources:**
- [src/components/Panel.ts:102-102]()
- [src/components/LiveNewsPanel.ts:140-140]()
- [src/components/LiveWebcamsPanel.ts:100-100]()
- [src/components/CIIPanel.ts:21-21]()
- [src/components/StrategicPosturePanel.ts:11-11]()

---

## Panel Options & Configuration

Panels are configured via the `PanelOptions` interface at construction time. This configuration determines the panel's behavior, appearance, and access level.

**PanelOptions Interface**

```mermaid
classDiagram
    class PanelOptions {
        +string id
        +string title
        +boolean showCount
        +string className
        +boolean trackActivity
        +string infoTooltip
        +string premium
        +boolean closable
        +boolean collapsible
        +number defaultRowSpan
    }
    
    class PremiumTier {
        <<enumeration>>
        locked
        enhanced
    }
    
    PanelOptions --> PremiumTier
```

| Option | Type | Purpose |
|--------|------|---------|
| `id` | `string` | Unique panel identifier (e.g., `'news'`, `'cii'`) |
| `title` | `string` | Display title in panel header |
| `showCount` | `boolean?` | Show item count badge in header |
| `className` | `string?` | Additional CSS classes (e.g., `'panel-wide'`) |
| `trackActivity` | `boolean?` | Enable new item tracking/notifications |
| `infoTooltip` | `string?` | Help text for info button (ⓘ) |
| `premium` | `'locked' \| 'enhanced'?` | Feature tier restriction based on runtime/keys |
| `closable` | `boolean?` | Allow user to close panel |
| `collapsible` | `boolean?` | Enable collapse/expand toggle |
| `defaultRowSpan` | `number?` | Initial grid height (1-4) |

**Sources:**
- [src/components/Panel.ts:33-44]()
- [src/components/StrategicPosturePanel.ts:21-28]()
- [src/components/CIIPanel.ts:38-47]()

---

## Component Lifecycle

Panels follow a strict lifecycle pattern that manages DOM creation, event listeners, resize observers, and cleanup. The `Panel` class uses `AbortController` for clean event unbinding.

**Lifecycle Sequence Diagram**

```mermaid
sequenceDiagram
    participant App
    participant PLM as PanelLayoutManager
    participant P as Panel
    participant D as DOM
    participant RO as ResizeObserver
    
    App->>PLM: renderLayout()
    PLM->>P: new Panel(options)
    
    activate P
    P->>P: constructor()
    P->>D: document.createElement('div')
    P->>P: setupResizeHandling()
    P->>RO: observe(element)
    
    P->>P: setupEventListeners()
    P-->>PLM: Panel instance
    deactivate P
    
    Note over P: Panel is now active
    
    PLM->>P: fetchData()
    P->>P: render()
    P->>D: replaceChildren()
    
    opt user resizes panel
        D->>P: handleResize()
        P->>P: savePanelSpan()
    end
    
    App->>PLM: destroy()
    PLM->>P: destroy()
    
    activate P
    P->>P: abortController.abort()
    P->>RO: disconnect()
    P->>D: element.remove()
    deactivate P
```

**Key Lifecycle Methods:**

| Method | Purpose | Called By |
|--------|---------|-----------|
| `constructor(options)` | Initializes DOM, storage state, and observers | Subclass `super()` |
| `showLoading(msg)` | Replaces content with a loading indicator | Subclasses [src/components/Panel.ts:413-435]() |
| `showError(msg, retry)` | Displays error message with optional retry button | Subclasses [src/components/Panel.ts:437-474]() |
| `setSafeContent(html)` | Safely updates content area using `TrustedHTML` | Subclasses [src/components/Panel.ts:401-408]() |
| `destroy()` | Performs cleanup, unbinds listeners, and removes DOM | Layout Manager [src/components/Panel.ts:336-368]() |

**Sources:**
- [src/components/Panel.ts:164-368]()
- [src/components/Panel.ts:401-474]()

---

## DOM Structure & Standard Classes

The system uses a custom `h` helper and `replaceChildren` for efficient DOM manipulation without a heavy framework.

**Panel DOM Hierarchy**

```mermaid
graph TB
    PanelRoot[".panel root container"]
    PanelHeader[".panel-header title bar"]
    HeaderLeft[".panel-header-left title + badges"]
    HeaderRight[".panel-header-right buttons"]
    PanelTitle[".panel-title text"]
    CountBadge[".panel-count item count"]
    InfoBtn[".panel-info-btn tooltip trigger"]
    CloseBtn[".panel-close-btn close"]
    PanelContent[".panel-content scrollable area"]
    ResizeHandleRow[".panel-resize-handle bottom drag"]
    ResizeHandleCol[".panel-col-resize-handle right drag"]
    
    PanelRoot --> PanelHeader
    PanelRoot --> PanelContent
    PanelRoot --> ResizeHandleRow
    PanelRoot --> ResizeHandleCol
    
    PanelHeader --> HeaderLeft
    PanelHeader --> HeaderRight
    
    HeaderLeft --> PanelTitle
    HeaderLeft --> CountBadge
    
    HeaderRight --> InfoBtn
    HeaderRight --> CloseBtn
```

**Standard CSS Classes:**

| Class | Applied To | Purpose |
|-------|------------|---------|
| `.panel` | Root `<div>` | Base container styling |
| `.panel-wide` | Root `<div>` | Default 2-column span [src/components/Panel.ts:55-55]() |
| `.panel-header` | Header `<div>` | Layout for title and controls [src/components/Panel.ts:182-182]() |
| `.panel-content` | Content `<div>` | Flex-grow container for data [src/components/Panel.ts:184-184]() |
| `.span-1` to `.span-4` | Root `<div>` | Grid row height [src/components/Panel.ts:97-98]() |
| `.col-span-1` to `.col-span-3` | Root `<div>` | Grid column width [src/components/Panel.ts:67-67]() |

**Sources:**
- [src/components/Panel.ts:164-230]()
- [src/styles/panels.css:1-40]()

---

## State Management System

Panels manage loading, error, and empty states through dedicated CSS classes and DOM fragments.

**State Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> Loading: constructor()
    Loading --> Success: setSafeContent(html)
    Loading --> Error: showError(msg)
    Success --> Loading: showLoading()
    Success --> Empty: showNoData()
    Success --> Error: showError()
    Error --> Loading: retry click
    Empty --> Success: data arrives
    Empty --> Loading: refetch
    Error --> [*]: destroy()
    Success --> [*]: destroy()
```

### Loading & Error Handling
Panels use a circuit-breaker and retry logic. `showError` allows for a `retryCallback` which increments a `retryAttempt` counter and triggers a cooldown period if failures persist [src/components/Panel.ts:437-474]().

### Content Debouncing
To prevent layout thrashing during rapid data updates (e.g., live news streams), the `Panel` class includes a `contentDebounceMs` (150ms) timer. Calls to `setSafeContent` are queued if they occur too frequently [src/components/Panel.ts:386-399]().

**Sources:**
- [src/components/Panel.ts:386-474]()

---

## Premium & Locked Features

The application differentiates features based on the deployment environment (Web vs Desktop) and the presence of API secrets or Pro subscriptions.

**Premium Tier Architecture**

```mermaid
graph TB
    subgraph "Environment Detection"
        isDesktop["isDesktopRuntime()"]
        getSecret["getSecretState()"]
    end
    
    subgraph "Config Tiers"
        Enhanced["premium: 'enhanced' (Pro Features)"]
        Locked["premium: 'locked' (Restricted Access)"]
    end
    
    isDesktop -->|False| LockedUI["showLocked() Overlay"]
    getSecret -->|False| ProBadge["Show Pro/Upgrade Icon"]
```

**Implementation Details:**
- **Locked State**: If a panel is marked as `premium: 'locked'` and is not running in the desktop environment, `showLocked()` is called, replacing the content with a lock icon and an "Open in Desktop" CTA [src/components/Panel.ts:476-501]().
- **Enhanced State**: Panels marked as `enhanced` check for valid API secrets or Pro entitlements. If missing, they may show a "Gated" CTA via `showGatedCta()` [src/components/Panel.ts:503-533]().
- **DOM Persistence**: When a panel is locked or gated, the existing DOM nodes are cached in `_savedContent` so they can be restored without a full re-render if the user authenticates [src/components/Panel.ts:148-155]().

**Sources:**
- [src/components/Panel.ts:476-533]()
- [src/components/Panel.ts:311-334]()

---

## Resize System & Grid Spanning

The `Panel` class implements a custom drag-to-resize system for both rows and columns, persisting settings to `localStorage`.

**Resize Interaction Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Handle as ResizeHandle
    participant Panel
    participant Storage as panel-storage.ts
    
    User->>Handle: mousedown
    Handle->>Panel: startResize()
    Panel->>Panel: capture startY / startRowSpan
    
    User->>Handle: mousemove
    Panel->>Panel: deltaToRowSpan()
    Panel->>Panel: setSpanClass()
    
    User->>Handle: mouseup
    Panel->>Storage: savePanelSpan()
    Panel->>Panel: trackPanelResized()
```

**Grid Mechanics:**
- **Row Resizing**: Uses `ROW_RESIZE_STEP_PX` (80px) to determine span increments from 1 to 4 [src/components/Panel.ts:50-94]().
- **Column Resizing**: Uses `COL_RESIZE_STEP_PX` (80px) to determine column span from 1 to 3, clamped by the current grid column count [src/components/Panel.ts:75-80]().
- **Persistence**: Row spans are saved under `worldmonitor-panel-spans`, and column spans under `worldmonitor-panel-col-spans` via utility functions in `panel-storage.ts` [src/components/Panel.ts:12-29]().

**Sources:**
- [src/components/Panel.ts:50-162]()
- [src/utils/panel-storage.ts:1-21]()
- [src/utils/panel-grid.ts:22-29]()

---

# Page: Unified Settings & Configuration UI

# Unified Settings & Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_convex-error.js](api/_convex-error.js)
- [api/_idempotency.d.ts](api/_idempotency.d.ts)
- [api/_idempotency.js](api/_idempotency.js)
- [api/customer-portal.ts](api/customer-portal.ts)
- [api/user-prefs.ts](api/user-prefs.ts)
- [convex/__tests__/followed-countries-mutations.test.ts](convex/__tests__/followed-countries-mutations.test.ts)
- [convex/__tests__/followed-countries-queries.test.ts](convex/__tests__/followed-countries-queries.test.ts)
- [convex/__tests__/userPreferences.test.ts](convex/__tests__/userPreferences.test.ts)
- [convex/followedCountries.ts](convex/followedCountries.ts)
- [convex/lib/iso2.ts](convex/lib/iso2.ts)
- [convex/userPreferences.ts](convex/userPreferences.ts)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [server/worldmonitor/market/v1/stock-news-search.ts](server/worldmonitor/market/v1/stock-news-search.ts)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/bootstrap/secondary-startup.ts](src/bootstrap/secondary-startup.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/EnergyRiskOverviewPanel.ts](src/components/EnergyRiskOverviewPanel.ts)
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
- [src/services/analytics.ts](src/services/analytics.ts)
- [src/services/followed-countries.ts](src/services/followed-countries.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/settings-constants.ts](src/services/settings-constants.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/cloud-prefs-flush.ts](src/utils/cloud-prefs-flush.ts)
- [src/utils/cloud-prefs-migrations.ts](src/utils/cloud-prefs-migrations.ts)
- [src/utils/cloud-prefs-sync.ts](src/utils/cloud-prefs-sync.ts)
- [tests/api-idempotency.test.mjs](tests/api-idempotency.test.mjs)
- [tests/cloud-prefs-conflict-merge.test.mts](tests/cloud-prefs-conflict-merge.test.mts)
- [tests/cloud-prefs-disabled-feeds-migration.test.mts](tests/cloud-prefs-disabled-feeds-migration.test.mts)
- [tests/cloud-prefs-flush-version-guard.test.mjs](tests/cloud-prefs-flush-version-guard.test.mjs)
- [tests/cloud-prefs-panel-sync-guard.test.mjs](tests/cloud-prefs-panel-sync-guard.test.mjs)
- [tests/cloud-prefs-retry-after.test.mjs](tests/cloud-prefs-retry-after.test.mjs)
- [tests/follow-button.test.mjs](tests/follow-button.test.mjs)
- [tests/followed-countries-service.test.mjs](tests/followed-countries-service.test.mjs)
- [tests/followed-countries-sign-in-handoff.test.mjs](tests/followed-countries-sign-in-handoff.test.mjs)
- [tests/save-to-storage-quota-guard.test.mjs](tests/save-to-storage-quota-guard.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/secondary-startup.test.mts](tests/secondary-startup.test.mts)
- [tests/stock-news-search.test.mts](tests/stock-news-search.test.mts)
- [tests/user-prefs-convex-error.test.mjs](tests/user-prefs-convex-error.test.mjs)
- [tests/user-prefs-rate-limit.test.mts](tests/user-prefs-rate-limit.test.mts)
- [tests/user-prefs-sentry-context.test.mts](tests/user-prefs-sentry-context.test.mts)

</details>



This document describes the `UnifiedSettings` component, a modal-based configuration interface that provides centralized control over panel visibility, news source filtering, theme management, and application preferences.

---

## System Purpose & Scope

The `UnifiedSettings` component consolidates four distinct configuration domains into a tabbed modal interface:

1.  **Panels Tab**: Enable/disable UI panels, filter by category, and manage plan-based panel limits.
2.  **Sources Tab**: Control which RSS feeds are active, filter by geographic region, or search by source name.
3.  **Settings Tab**: Configure theme, map provider, AI flow (LLM settings), language, and globe rendering.
4.  **Account/Pro Tabs**: Manage subscriptions, billing, API keys, and MCP (Model Context Protocol) client connections.

All settings persist to `localStorage` (or synced via Cloud Prefs if signed in) and are applied immediately. The component serves as the primary configuration surface for the web application, while desktop-specific secrets management is handled by the separate `RuntimeConfigPanel` [src/components/RuntimeConfigPanel.ts:1-40]().

**Sources:** [src/components/UnifiedSettings.ts:64-101](), [src/App.ts:9-18](), [src/app/panel-layout.ts:26-38]()

---

## Component Architecture

The `UnifiedSettings` class is a singleton modal overlay managed by a lazy-loading controller in the `EventHandlerManager` [src/app/event-handlers.ts:125-184](). This ensures the heavy settings UI code is only downloaded when the user requests it.

### Code Entity Relationship Diagram

Title: Unified Settings Component Architecture
```mermaid
graph TB
    EventHandlerManager["EventHandlerManager<br/>(src/app/event-handlers.ts)"]
    LazyController["LazyUnifiedSettings<br/>(Internal Class)"]
    UnifiedSettings["UnifiedSettings<br/>(src/components/UnifiedSettings.ts)"]
    Config["UnifiedSettingsConfig<br/>(Interface)"]
    
    Tabs["Tab System"]
    SettingsTab["renderPreferences()<br/>(src/services/preferences-content.ts)"]
    PanelsTab["renderPanelsTab()"]
    SourcesTab["renderSourcesTab()"]
    ProTab["renderProTab()"]
    
    Persistence["State & Persistence"]
    DraftPanels["draftPanelSettings: Record"]
    CloudSync["cloud-prefs-sync.ts"]
    LocalStorage["localStorage / STORAGE_KEYS"]
    
    EventHandlerManager --> LazyController
    LazyController -->|dynamic import| UnifiedSettings
    UnifiedSettings --> Config
    UnifiedSettings --> Tabs
    Tabs --> SettingsTab
    Tabs --> PanelsTab
    Tabs --> SourcesTab
    Tabs --> ProTab
    
    UnifiedSettings --> Persistence
    Persistence --> DraftPanels
    Persistence --> CloudSync
    Persistence --> LocalStorage
```

**Sources:** [src/app/event-handlers.ts:125-184](), [src/components/UnifiedSettings.ts:64-102](), [src/utils/cloud-prefs-sync.ts:1-20]()

---

## Configuration Interface & Persistence

The `UnifiedSettingsConfig` interface defines the contract between the settings UI and the application state [src/components/UnifiedSettings.ts:49-60]().

| Method | Purpose | Source |
| :--- | :--- | :--- |
| `getPanelSettings()` | Read current panel enabled/disabled state | [src/components/UnifiedSettings.ts:50]() |
| `savePanelSettings()` | Commit staged panel changes to storage | [src/components/UnifiedSettings.ts:51]() |
| `getDisabledSources()`| Read currently disabled RSS feeds | [src/components/UnifiedSettings.ts:52]() |
| `toggleSource()` | Enable/disable a single feed | [src/components/UnifiedSettings.ts:53]() |
| `resetLayout()` | Clear panel order/sizing and restore defaults | [src/components/UnifiedSettings.ts:57]() |

### Draft State Pattern
To prevent expensive grid re-layouts on every click, the component uses a **Draft State Pattern**. Panel toggles are staged in `draftPanelSettings` [src/components/UnifiedSettings.ts:76](). These are committed to `localStorage` and the `PanelLayoutManager` only when the user switches tabs or closes the modal [src/components/UnifiedSettings.ts:1012-1030]().

**Sources:** [src/components/UnifiedSettings.ts:49-80](), [src/app/panel-layout.ts:151-170]()

---

## Panel Management & Gating

The Panels tab displays all available panels grouped by category (e.g., Core, Intelligence, Markets).

### Entitlements and Limits
The UI enforces limits based on the user's tier:
*   **Free Tier Limit**: Free users are limited to `FREE_MAX_PANELS` (usually 5) [src/config/panels.ts:9](). The `countFreePanelCapUsage` function calculates current usage [src/config/panels.ts:10]().
*   **Premium Indicators**: Panels with `premium: 'locked'` display a lock icon (🔒) and trigger a "Pro" CTA [src/components/UnifiedSettings.ts:705-720]().
*   **Enhanced Panels**: Desktop-only or Pro-only features are marked as `enhanced` [src/config/panels.ts:33-34]().

### Category Filtering
Panels are organized using the `PANEL_CATEGORY_MAP` [src/config/panels.ts:3-12](). Users can filter by category or search via text, which updates the view in real-time by manipulating the `activePanelCategory` and `panelFilter` state [src/components/UnifiedSettings.ts:70-71]().

**Sources:** [src/components/UnifiedSettings.ts:650-750](), [src/config/panels.ts:1-100](), [src/services/entitlements.ts:26-30]()

---

## Source Filtering & Regions

The Sources tab manages the activation of news feeds from `CANONICAL_FEEDS` and `INTEL_SOURCES` [src/config/feeds.ts:1-10]().

### Geographic & Tiered Organization
Feeds are mapped to regions via `SOURCE_REGION_MAP` [src/config/feeds.ts:1](). The UI allows users to:
1.  **Filter by Region**: Show only feeds from "Middle East", "Asia", etc. [src/components/UnifiedSettings.ts:68]().
2.  **Bulk Actions**: "Enable All" or "Disable All" within a filtered view [src/components/UnifiedSettings.ts:880-900]().
3.  **Propaganda Risk**: Sources with `propagandaRisk: 'high'` are visually flagged to the user [src/types/index.ts:67-77]().

**Sources:** [src/components/UnifiedSettings.ts:850-950](), [src/config/feeds.ts:1-85](), [src/types/index.ts:69-77]()

---

## Theme & Preference Management

The Settings tab acts as a host for the `renderPreferences` service [src/services/preferences-content.ts:22]().

### Theme Switching
Themes are managed via the `setTheme()` utility [src/utils/index.ts:33-34]().
*   **Data Attribute**: Switching themes updates the `data-theme` attribute on the `<html>` element [src/styles/main.css:125]().
*   **CSS Variables**: All semantic colors (e.g., `--bg`, `--text`, `--accent`) are redefined within the `[data-theme="light"]` selector [src/styles/main.css:125-204]().
*   **Transitions**: A global transition rule ensures smooth 0.2s color interpolation during theme changes [src/styles/main.css:242-249]().

### Globe & Map Preferences
The component allows users to toggle "Globe Mode" and configure rendering parameters like `GlobeRenderScale` (1x, 1.5x, 2x) and `GlobePerformanceProfile` [src/services/globe-render-settings.ts:26]().

**Sources:** [src/styles/main.css:8-249](), [src/services/globe-render-settings.ts:26](), [src/components/UnifiedSettings.ts:402-434]()

---

## Settings Persistence & Data Flow

Title: Unified Settings Data Flow
```mermaid
sequenceDiagram
    participant User
    participant US as UnifiedSettings
    participant PLM as PanelLayoutManager
    participant LS as LocalStorage
    participant CPS as CloudPrefsSync
    
    User->>US: Toggle Panel Checkbox
    US->>US: Update draftPanelSettings
    Note right of US: No immediate layout change
    
    User->>US: Switch Tab or Close Modal
    US->>US: applyDraftPanels()
    US->>LS: saveToStorage(STORAGE_KEYS.panels)
    US->>CPS: uploadPrefs() (If Signed In)
    US->>PLM: trigger refreshPanelToggles()
    PLM->>PLM: Re-render Grid
```

**Persistence Keys:**
*   `worldmonitor-panels`: JSON map of panel IDs to configuration [src/App.ts:9]().
*   `worldmonitor-disabled-feeds`: Set of source names to exclude from ingestion [src/App.ts:9]().
*   `theme`: String value ('dark' | 'light') [src/styles/main.css:125]().

**Sources:** [src/components/UnifiedSettings.ts:1012-1035](), [src/App.ts:9-37](), [src/utils/cloud-prefs-sync.ts:111-117]()

---

# Page: Global Search & Command Palette

# Global Search & Command Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/geo.ts](src/config/geo.ts)
- [src/config/index.ts](src/config/index.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/related-assets.ts](src/services/related-assets.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/dashboard-eager-chunks.test.mjs](tests/dashboard-eager-chunks.test.mjs)
- [tests/related-assets-lazy-datacenters.test.mjs](tests/related-assets-lazy-datacenters.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)

</details>



## Purpose and Scope

The Global Search and Command Palette system provides a unified interface for data discovery and application control. It combines a multi-source search engine—indexing news, market data, and geopolitical infrastructure—with a command-driven navigation system. The system utilizes fuzzy matching and variant-aware configurations to provide context-sensitive results across the web and desktop runtimes.

The core logic is encapsulated in the `SearchManager`, which orchestrates the `SearchModal` component, manages search indices, and dispatches actions to other application modules like the `MapContainer` and `PanelLayoutManager`.

---

## Architecture Overview

The search architecture follows a provider-consumer pattern where various data modules register themselves as "sources" with the `SearchManager`.

### System Data Flow

The following diagram illustrates how the `SearchManager` bridges Natural Language Space (user input) to Code Entity Space (internal functions and configurations).

```mermaid
graph TB
    subgraph "User Input (Natural Language)"
        INPUT["User Query / Command"]
    end

    subgraph "SearchManager [src/app/search-manager.ts]"
        SM_INIT["init()"]
        SM_MODAL["SearchModal Instance"]
        SM_INDEX["updateSearchIndex()"]
        SM_DISPATCH["handleSearchResult() / onCommand()"]
    end

    subgraph "Code Entity Space (Data & Actions)"
        CONFIG_GEO["INTEL_HOTSPOTS / MILITARY_BASES<br/>[src/config/geo.ts]"]
        CONFIG_CMD["COMMANDS / LAYER_PRESETS<br/>[src/config/commands.ts]"]
        
        MAP_ACTIONS["map.setView()<br/>map.triggerHotspotClick()"]
        PANEL_ACTIONS["panelManager.scrollToPanel()"]
        NAV_ACTIONS["callbacks.openCountryBriefByCode()"]
    end

    INPUT --> SM_MODAL
    SM_INIT --> SM_MODAL
    SM_MODAL -- "Query Change" --> SM_INDEX
    SM_INDEX -- "Pull Data" --> CONFIG_GEO
    SM_MODAL -- "Selection" --> SM_DISPATCH
    
    SM_DISPATCH -- "Execute" --> CONFIG_CMD
    SM_DISPATCH -- "Update UI" --> MAP_ACTIONS
    SM_DISPATCH -- "Update UI" --> PANEL_ACTIONS
    SM_DISPATCH -- "Navigation" --> NAV_ACTIONS
```

**Sources:** [src/app/search-manager.ts:38-51](), [src/components/SearchModal.ts:81-111]()

---

## SearchManager Implementation

The `SearchManager` is an `AppModule` responsible for initializing the `SearchModal` and wiring it to the application state. It handles the registration of searchable entities based on the `SITE_VARIANT` [src/app/search-manager.ts:61-68]().

### Source Registration Pattern
During `init()`, the manager registers static data sources. The registration varies significantly by variant:

| Variant | Registered Sources | Source Data Citations |
| :--- | :--- | :--- |
| **Tech** | `techcompany`, `ailab`, `startup`, `datacenter`, `cable`, `techhq`, `accelerator` | [src/app/search-manager.ts:72-120]() |
| **Full** | `hotspot`, `conflict`, `base`, `pipeline`, `cable`, `datacenter`, `nuclear`, `irradiator` | [src/app/search-manager.ts:121-177]() |
| **Finance**| `exchange`, `financialcenter`, `centralbank`, `commodityhub` | [src/app/search-manager.ts:179-208]() |

### Dynamic Indexing
Dynamic data (News, Markets, Predictions) is indexed via `updateSearchIndex()`, which is typically called right before the modal opens to ensure data freshness [src/app/search-manager.ts:400-402]().

- **News:** Indexes the top 500 items from `allNews` [src/app/search-manager.ts:404-411]().
- **Aviation:** Supports real-time flight search by callsign, triggering `fetchAircraftPositions` [src/app/search-manager.ts:315-334]().
- **Markets:** Indexes `MARKET_SYMBOLS` and `COMMODITIES` for quick access to financial tickers [src/app/search-manager.ts:421-438]().

**Sources:** [src/app/search-manager.ts:59-220](), [src/app/search-manager.ts:400-440]()

---

## Command Palette & Navigation

The system supports a command-driven workflow through the `Command` interface [src/config/commands.ts:7-13](). Commands are categorized into `navigate`, `layers`, `panels`, `view`, `actions`, and `country`.

### Command Execution Flow
When a command is selected in the `SearchModal`, it is passed to the `SearchManager`'s `onCommand` handler [src/app/search-manager.ts:442]().

```mermaid
graph TD
    CMD_SEL["onCommand(command) [src/app/search-manager.ts]"]
    
    subgraph "Action Dispatcher"
        PREFIX_NAV["nav:*"] --> NAV_GEO["getCountryBbox(region) [src/services/country-geometry.ts]"]
        PREFIX_LAYER["layer:*"] --> TOGGLE_LYR["map.toggleLayer(id)"]
        PREFIX_PANEL["panel:*"] --> SCROLL_PNL["panelManager.scrollToPanel(id)"]
        PREFIX_COUNTRY["country:*"] --> OPEN_BRIEF["callbacks.openCountryBriefByCode()"]
    end
    
    NAV_GEO --> MAP_FLY["map.flyTo(bbox)"]
    TOGGLE_LYR --> STORE["saveToStorage(STORAGE_KEYS.mapLayers)"]
```

### Key Navigation Commands
- **Region Navigation:** `nav:global`, `nav:mena`, `nav:eu`, etc. These use predefined bounding boxes to reposition the map [src/config/commands.ts:34-43]().
- **Layer Presets:** `layers:military`, `layers:finance`, `layers:infra`. These toggle multiple layers simultaneously using `LAYER_PRESETS` definitions [src/config/commands.ts:15-21]().
- **Individual Layer Toggles:** Commands like `layer:ais` or `layer:conflicts` map directly to `MapLayers` keys, sometimes using `LAYER_KEY_MAP` for normalization (e.g., `cyber` → `cyberThreats`) [src/config/commands.ts:24-32]().
- **Country Briefs:** Dynamically generated for all `CURATED_COUNTRIES`, allowing users to type a country name to open its intelligence briefing [src/app/search-manager.ts:210-220]().

**Sources:** [src/config/commands.ts:34-85](), [src/app/search-manager.ts:442-550]()

---

## SearchModal Component

The `SearchModal` [src/components/SearchModal.ts:81]() is the UI layer for the search system. It handles DOM orchestration, keyboard event listening, and fuzzy result rendering.

### Fuzzy Matching Logic
The modal performs local filtering of registered sources. It calculates a relevance score based on:
1.  **Title Match:** Primary weight.
2.  **Subtitle/Keywords Match:** Secondary weight.
3.  **Command Matching:** If the input matches command keywords or labels, it is prioritized in the results [src/components/SearchModal.ts:518-560]().

### UI Interaction & Keyboard Shortcuts
- **Activation:** `Cmd+K` or `Ctrl+K` triggers the search modal via a global listener in `SearchManager` [src/app/search-manager.ts:384-398]().
- **Selection:** `Enter` key or click triggers the `onSelect` or `onCommand` callback.
- **Mobile Support:** Implements a `search-mobile` class with a bottom-sheet style UI and quick-action chips for common categories like "Navigate" or "Layers" [src/components/SearchModal.ts:204-215]().

**Sources:** [src/components/SearchModal.ts:146-195](), [src/components/SearchModal.ts:518-600]()

---

## Aviation Search Integration

A unique feature of the search system is its integration with real-time aviation tracking. When a user enters a flight-like string (e.g., "FORZE01"), the system performs an on-demand lookup.

1.  **Input Detection:** The `SearchModal` detects potential callsigns (alphanumeric strings) and fires `onFlightSearch` [src/components/SearchModal.ts:585-595]().
2.  **API Call:** `SearchManager` calls `fetchAircraftPositions` via the aviation service [src/app/search-manager.ts:315-325]().
3.  **Result Handling:** If aircraft data is returned, the manager registers it as a temporary search source and triggers a refresh [src/app/search-manager.ts:326-334]().
4.  **Map Focus:** Selecting a flight result centers the map on the aircraft's current coordinates using `map.flyTo` [src/app/search-manager.ts:345-355]().

**Sources:** [src/app/search-manager.ts:315-334](), [src/services/aviation.ts]()

---

# Page: Map System

# Map System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/map-layer-definitions.ts](src/config/map-layer-definitions.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/config/variants/commodity.ts](src/config/variants/commodity.ts)
- [src/config/variants/finance.ts](src/config/variants/finance.ts)
- [src/config/variants/full.ts](src/config/variants/full.ts)
- [src/config/variants/happy.ts](src/config/variants/happy.ts)
- [src/config/variants/tech.ts](src/config/variants/tech.ts)
- [src/e2e/map-harness.ts](src/e2e/map-harness.ts)
- [src/e2e/mobile-map-integration-harness.ts](src/e2e/mobile-map-integration-harness.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)

</details>



## Purpose and Scope

The Map System is the primary visualization interface for World Monitor, rendering geopolitical, economic, and military intelligence data through an adaptive, multi-layer map. This document covers the map's architecture, rendering strategies (including the 3D Globe), layer management, and interaction patterns.

For details on specific data sources displayed on the map, see [Data Layer](#6). For map rendering technicalities, see [Map Rendering Engines](#4.1). For layer definitions, see [Map Layers & Data Types](#4.2). For interaction logic, see [Map Interactions & State Management](#4.3).

## Overview

The Map System implements a device-aware rendering strategy that selects between WebGL2-accelerated (`DeckGLMap`), SVG-based (`MapComponent`), or 3D Globe (`GlobeMap`) rendering at initialization. It manages over 45 toggleable layers, implements zoom-based progressive disclosure, and synchronizes state with URL parameters for deep linking.

**Sources:** [src/components/MapContainer.ts:1-86](), [src/App.ts:88-150]()

---

## Architecture and Component Selection

### Renderer Selection Logic

`MapContainer` acts as a facade that selects the appropriate rendering implementation based on device capabilities, variant configuration, and user settings.

```mermaid
graph TB
    APP["App.ts<br/>init()"]
    
    CONTAINER["MapContainer<br/>facade"]
    
    subgraph "Selection Logic"
        GLOBE_SETTING["getStoredMapModePreference()"]
        WEBGL_CHECK["hasWebGL2()"]
        MOBILE_CHECK["isMobileDevice()"]
    end
    
    GLOBE["GlobeMap<br/>3D globe.gl"]
    DECKGL["DeckGLMap<br/>WebGL2 deck.gl"]
    SVG["MapComponent<br/>D3/SVG fallback"]
    
    APP -->|instantiates| CONTAINER
    CONTAINER --> GLOBE_SETTING
    
    GLOBE_SETTING -->|"globe"| GLOBE
    GLOBE_SETTING -->|"map"| MOBILE_CHECK
    
    MOBILE_CHECK -->|"mobile"| SVG
    MOBILE_CHECK -->|"desktop"| WEBGL_CHECK
    
    WEBGL_CHECK -->|"supported"| DECKGL
    WEBGL_CHECK -->|"unsupported"| SVG
```

**Diagram: Renderer Selection Flow**

The selection logic in `MapContainer` determines the active engine:
- **GlobeMap**: Used when the 3D globe setting is active. It uses `globe.gl` to render data on a 3D sphere [src/components/GlobeMap.ts:17-30]().
- **DeckGLMap**: Default for desktop with WebGL2 support, providing high-performance rendering of large datasets via `MapboxOverlay` [src/components/DeckGLMap.ts:1-6]().
- **MapComponent**: SVG/D3 fallback for mobile devices, using `topojson` for base geometry and a `clusterCanvas` for performance on low-end devices [src/components/Map.ts:1-5](), [src/components/Map.ts:143-144]().

**Sources:** [src/App.ts:21-21](), [src/components/DeckGLMap.ts:1-10](), [src/components/Map.ts:117-134]()

### MapContainer Interface

`MapContainer` provides a unified API that delegates calls to the active renderer. This allows the `App` and `DataLoaderManager` to update map data without knowing which engine is currently active.

| Method Category | Purpose |
|----------------|---------|
| **View Control** | `setView()`, `setZoom()`, `setCenter()` - Viewport navigation and `MapView` handling [src/components/Map.ts:79-84]() |
| **Data Updates** | `setEarthquakes()`, `setMilitaryFlights()`, `setAisData()` - Update layer data from `DataLoaderManager` [src/app/data-loader.ts:105-105]() |
| **Layer Control** | `setLayers()`, `enableLayer()` - Toggle visibility based on `MapLayers` definitions [src/config/map-layer-definitions.ts:116-122]() |
| **Interactions** | `onHotspotClick()`, `onCountryClick()` - Event registration for bidirectional communication [src/components/MapContainer.ts:103-120]() |

**Sources:** [src/components/MapContainer.ts:103-522](), [src/app/data-loader.ts:105-105]()

---

## Map Rendering Engines

The system supports three distinct rendering paths to ensure compatibility across all devices while providing high-end visuals where possible.

### DeckGLMap (WebGL2)
Uses `deck.gl` and `maplibre-gl` to render complex layers like maritime AIS density, flight paths, and infrastructure grids. It supports high-performance rendering using specialized layers like `ArcLayer` for displacement flows and `GeoJsonLayer` for country boundaries [src/components/DeckGLMap.ts:6-9](), [src/components/DeckGLMap.ts:57-57]().

### GlobeMap (3D)
A replacement engine using `globe.gl`. It renders data on a 3D sphere with an atmosphere effect and specialized markers for satellites, global displacement flows, and thermal anomalies [src/components/GlobeMap.ts:17-30](). It uses a discriminated union `BaseMarker` for all 3D objects to maintain type safety [src/components/GlobeMap.ts:86-90]().

### MapComponent (SVG)
The legacy fallback using D3.js. It renders a 2D equirectangular projection. It is primarily used on mobile to conserve battery and ensure broad compatibility [src/components/Map.ts:1-5](). It handles marker settling via `MARKER_SETTLE_MS` to reduce CPU load from infinite CSS animations [src/components/Map.ts:125-125]().

For deep technical details on these engines, see [Map Rendering Engines](#4.1).

---

## Map Layers & Data Architecture

The system supports over 45 distinct layers, categorized by their data source and visual representation.

### Layer Registry and Variants
Layers are filtered based on the active `SITE_VARIANT` (Full, Tech, Finance, Happy, or Commodity).

```mermaid
graph LR
    CONFIG["map-layer-definitions.ts"]
    
    subgraph "Layer Categories"
        GEO["Geopolitical<br/>conflicts, hotspots"]
        MIL["Military<br/>bases, nukes, flights"]
        INFRA["Infrastructure<br/>cables, pipelines, dc"]
        ECON["Economic<br/>waterways, centers"]
        TECH["Tech Ecosystem<br/>hubs, hqs, events"]
    end
    
    VARIANT["SITE_VARIANT"]
    VARIANT -->|"full"| GEO
    VARIANT -->|"full"| MIL
    VARIANT -->|"tech"| INFRA
    VARIANT -->|"tech"| TECH
    
    CONFIG --> VARIANT
```

**Diagram: Layer Registry to Code Entities**

### Progressive Disclosure
To prevent visual clutter, layers use `LAYER_ZOOM_THRESHOLDS` to control visibility. For example, military bases (`bases`) are hidden until zoom level 3 and only show labels at zoom level 5 [src/components/Map.ts:126-134]().

### Data Accessor Patterns
Layers use discriminated unions for markers (e.g., `ConflictMarker`, `VesselMarker`, `FlightMarker`) to handle diverse data types within a unified rendering loop [src/components/GlobeMap.ts:91-128]().

For a full list of layers and their data structures, see [Map Layers & Data Types](#4.2).

**Sources:** [src/config/map-layer-definitions.ts:116-122](), [src/components/DeckGLMap.ts:16-40](), [src/components/Map.ts:126-134]()

---

## Interactions & State Management

### Bidirectional Communication
The map is integrated with the rest of the UI via the `EventHandlerManager` [src/app/event-handlers.ts:204-206]().
- **Map to Panel**: Clicking a country on the map triggers the `CountryIntelManager` to open a briefing panel [src/App.ts:98-98]().
- **Panel to Map**: Selecting a news story in the `NewsPanel` can "flash" the associated location on the map via `MapContainer` [src/components/MapContainer.ts:480-490]().

### URL State Synchronization
The map state (view, zoom, lat, lon, active layers) is serialized into the URL via `buildMapUrl`. This allows for deep linking to specific geopolitical events [src/app/event-handlers.ts:29-30]().

For details on event flow and state persistence, see [Map Interactions & State Management](#4.3).

**Sources:** [src/app/event-handlers.ts:29-30](), [src/components/MapContainer.ts:450-522](), [src/App.ts:37-37]()

---

# Page: Map Rendering Engines

# Map Rendering Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/investments-panel.spec.ts](e2e/investments-panel.spec.ts)
- [e2e/keyword-spike-flow.spec.ts](e2e/keyword-spike-flow.spec.ts)
- [e2e/map-harness.spec.ts](e2e/map-harness.spec.ts)
- [e2e/mobile-map-popup.spec.ts](e2e/mobile-map-popup.spec.ts)
- [playwright.config.ts](playwright.config.ts)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [scripts/measure-dashboard-render-axis.mjs](scripts/measure-dashboard-render-axis.mjs)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/news-loader-sequencing.ts](src/app/news-loader-sequencing.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/bootstrap/chunk-reload.ts](src/bootstrap/chunk-reload.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/InvestmentsPanel.ts](src/components/InvestmentsPanel.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/gulf-fdi.ts](src/config/gulf-fdi.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/e2e/mobile-map-harness.ts](src/e2e/mobile-map-harness.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/investments-focus.ts](src/services/investments-focus.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/layout-batch.ts](src/utils/layout-batch.ts)
- [tests/energy-variant-atlas-guard.test.mts](tests/energy-variant-atlas-guard.test.mts)
- [tests/feed-date-ranking-uses-effective.test.mts](tests/feed-date-ranking-uses-effective.test.mts)
- [tests/layout-batch.test.mts](tests/layout-batch.test.mts)
- [tests/load-all-data-scheduling.test.mts](tests/load-all-data-scheduling.test.mts)
- [tests/map-container-size-cache.test.mjs](tests/map-container-size-cache.test.mjs)
- [tests/map-deferred-overlays.test.mts](tests/map-deferred-overlays.test.mts)
- [tests/map-mobile-feature-caps.test.mjs](tests/map-mobile-feature-caps.test.mjs)
- [tests/map-svg-zoom-layer-dom.test.mjs](tests/map-svg-zoom-layer-dom.test.mjs)
- [tests/measure-dashboard-render-axis.test.mts](tests/measure-dashboard-render-axis.test.mts)
- [tests/mobile-map-harness.html](tests/mobile-map-harness.html)
- [tests/mobile-map-integration-harness.html](tests/mobile-map-integration-harness.html)
- [tests/news-loader-sequencing.test.mts](tests/news-loader-sequencing.test.mts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)

</details>



This document describes the map rendering system's architecture, including device detection logic, the three rendering implementations, and their selection criteria. For information about the specific map layers and their data sources, see **4.2 Map Layers & Data Types**. For map interaction handling and URL state synchronization, see **4.3 Map Interactions & State Management**.

## Purpose and Scope

The map rendering system provides a unified interface for visualizing geopolitical and geospatial data across diverse device capabilities. It automatically selects between three rendering strategies:

| Engine | Primary Use | Technology |
|--------|-------------|------------|
| `DeckGLMap` | Desktop 2D map | WebGL2 via MapLibre GL + deck.gl |
| `GlobeMap` | Desktop 3D globe | WebGL via globe.gl (Three.js) |
| `MapComponent` | Mobile/Legacy fallback | D3.js + SVG |

The system handles projection calculations, layer composition, progressive disclosure based on zoom levels, and coordinate transformations. Each engine implements a consistent internal API, allowing `MapContainer` to switch between them at runtime based on user preference or hardware constraints.

## Architecture Overview

The rendering system uses a **facade pattern**. `MapContainer` acts as the single entry point for the application, while the specific rendering logic is delegated to one of the three engine classes.

**Map Rendering Engine Delegation**

```mermaid
graph TB
    subgraph "Orchestration Layer"
        App["App.ts"]
        PLM["PanelLayoutManager"]
        MC["MapContainer.ts"]
    end

    subgraph "Selection Logic"
        Detect["Capability Detection"]
        isMob["isMobileDevice()"]
        hasGL["hasWebGLSupport()"]
        pref["getStoredMapModePreference()"]
    end

    subgraph "Engines (Code Entities)"
        DGL["DeckGLMap.ts"]
        GMap["GlobeMap.ts"]
        SMap["Map.ts"]
    end

    App --> PLM
    PLM --> MC
    MC --> Detect
    Detect --> isMob
    Detect --> hasGL
    Detect --> pref

    isMob -- "true" --> SMap
    hasGL -- "false" --> SMap
    pref -- "3D" --> GMap
    pref -- "2D" --> DGL

    MC -- "Delegates Data" --> DGL
    MC -- "Delegates Data" --> GMap
    MC -- "Delegates Data" --> SMap
```

Sources: `[src/components/MapContainer.ts:78-137]()`, `[src/App.ts:21-21]()`, `[src/app/panel-layout.ts:127-180]()`

## Device Detection and Capability Testing

`MapContainer` determines the engine at instantiation. It prioritizes user preference for the 3D globe but falls back to 2D WebGL or SVG if hardware requirements are not met.

| Check | Method | Logic |
|-------|--------|-------|
| **Mobile** | `isMobileDevice()` | Checks user agent. Forces `MapComponent` (SVG) on mobile devices to preserve battery and memory. `[src/utils/index.ts:37-37]()` |
| **WebGL2** | `hasWebGLSupport()` | Internal check for `webgl2` context availability. |
| **User Pref** | `getStoredMapModePreference()` | Retrieves `'2d'` or `'3d'` from storage. `[src/services/map-mode-preference.ts:1-21]()` |

**Engine Selection Logic (Pseudo-code):**
```typescript
const isMobile = isMobileDevice();
const pref = getStoredMapModePreference();

if (isMobile) return new MapComponent(); // SVG fallback for mobile
if (pref === '3d') return new GlobeMap(); // 3D visualization
return new DeckGLMap(); // Default 2D WebGL for desktop
```

Sources: `[src/components/MapContainer.ts:78-137]()`, `[src/utils/index.ts:37-37]()`, `[src/services/map-mode-preference.ts:1-21]()`

## DeckGLMap: WebGL2 Accelerated 2D Map

`DeckGLMap` is the primary desktop engine. It integrates `maplibre-gl` for the base map and `@deck.gl/mapbox` for high-performance data overlays.

### Implementation Details
- **Base Map**: Uses MapLibre GL with styles resolved by `getStyleForProvider`. It supports dark/light themes via `FALLBACK_DARK_STYLE` and `FALLBACK_LIGHT_STYLE`. `[src/components/DeckGLMap.ts:6-12]()`
- **Overlays**: Data is rendered using `MapboxOverlay`. This allows deck.gl layers to be interleaved with MapLibre layers for correct depth sorting. `[src/components/DeckGLMap.ts:6-6]()`
- **Layer Construction**: The engine generates an array of deck.gl primitives including `GeoJsonLayer`, `ScatterplotLayer`, `PathLayer`, `IconLayer`, `TextLayer`, `PolygonLayer`, and `ArcLayer`. `[src/components/DeckGLMap.ts:8-57]()`
- **Interactions**: Implements specialized controllers like `CountryHoverQueryController` to handle pointer interactions with high-latency GeoJSON data. `[src/components/DeckGLMap.ts:82-87]()`

**DeckGL Data Flow**

```mermaid
graph LR
    Data["DataLoaderManager"] -- "setData()" --> MC["MapContainer"]
    MC -- "updateData()" --> DGL["DeckGLMap"]
    DGL -- "buildLayers()" --> Layers["deck.gl Layers"]
    Layers -- "setProps()" --> Overlay["MapboxOverlay"]
    Overlay -- "GL Context" --> Canvas["HTMLCanvasElement"]
```

Sources: `[src/components/DeckGLMap.ts:6-12]()`, `[src/components/DeckGLMap.ts:8-57]()`, `[src/app/data-loader.ts:105-105]()`

## GlobeMap: 3D Interactive Globe

`GlobeMap` uses the `globe.gl` library (built on Three.js) to provide a spherical visualization. It is optimized for global strategic overviews and 3D theater analysis.

### Key Features
- **Textures**: Loads Earth textures and night sky backgrounds via `GLOBE_TEXTURE_URLS`. `[src/components/GlobeMap.ts:9-12]()`, `[src/services/globe-render-settings.ts:26-26]()`
- **Marker System**: Uses a discriminated union (`BaseMarker`) for elements including `ConflictMarker`, `HotspotMarker`, `FlightMarker`, `VesselMarker`, and `ClusterMarker`. `[src/components/GlobeMap.ts:86-136]()`
- **Performance Scaling**: Adjusts render scale and pixel ratio via `getGlobeRenderScale` and `resolveGlobePixelRatio`. `[src/services/globe-render-settings.ts:26-26]()`
- **Interactions**: Uses `guardOrbitControlsPointerTracking` to prevent camera drift during UI interactions. `[src/components/GlobeMap.ts:36-36]()`

Sources: `[src/components/GlobeMap.ts:9-12]()`, `[src/components/GlobeMap.ts:86-136]()`, `[src/services/globe-render-settings.ts:26-26]()`

## MapComponent: D3/SVG Implementation

The `MapComponent` is a robust fallback using D3.js. It renders geographic features as SVG elements, ensuring functionality on mobile devices.

### Implementation Details
- **Projection**: Utilizes D3 and TopoJSON to transform geographic data into SVG paths. `[src/components/Map.ts:1-2]()`
- **Layer Groups**: Organizes elements into `baseLayerGroup` (static geography) and `dynamicLayerGroup` (real-time markers). `[src/components/Map.ts:150-151]()`
- **Marker Settling**: Implements a `MARKER_SETTLE_MS` (6000ms) window where markers pulse after a render before becoming static to save CPU/compositing resources. `[src/components/Map.ts:125-125]()`
- **Zoom Constraints**: Restricts specific layers (e.g., military bases) to high zoom levels via `LAYER_ZOOM_THRESHOLDS` to prevent SVG DOM bloat. `[src/components/Map.ts:126-134]()`

Sources: `[src/components/Map.ts:1-2]()`, `[src/components/Map.ts:125-134]()`, `[src/components/Map.ts:150-151]()`

## Common Logic and Zoom Thresholds

All engines share a progressive disclosure system defined by `LAYER_ZOOM_THRESHOLDS`. This ensures the map is not cluttered at low zoom levels.

| Layer | Min Zoom | Label Zoom |
|-------|----------|------------|
| Military Bases | 3 | 5 |
| Nuclear Facilities | 2 | N/A |
| Conflict Zones | 1 | 3 |
| Economic Centers | 2 | N/A |
| Natural Events | 1 | 2 |

Sources: `[src/components/Map.ts:126-134]()`

## Runtime Selection Logic

The `MapContainer` manages the lifecycle of these engines. If a user toggles settings or changes device context:
1. `MapContainer` detects the required engine type. `[src/components/MapContainer.ts:78-137]()`
2. It dynamically imports the heavy WebGL stacks (`DeckGLMap` or `GlobeMap`) only when needed to optimize initial bundle size. `[src/components/index.ts:5-11]()`
3. It initializes the selected engine and binds it to the DOM container. `[src/components/MapContainer.ts:110-120]()`
4. The `DataLoaderManager` distributes the current global state to the active engine instance. `[src/app/data-loader.ts:105-105]()`

Sources: `[src/components/MapContainer.ts:78-137]()`, `[src/components/index.ts:5-11]()`, `[src/app/data-loader.ts:105-105]()`

---

# Page: Map Layers & Data Types

# Map Layers & Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/geo.ts](src/config/geo.ts)
- [src/config/index.ts](src/config/index.ts)
- [src/config/map-layer-definitions.ts](src/config/map-layer-definitions.ts)
- [src/config/variants/commodity.ts](src/config/variants/commodity.ts)
- [src/config/variants/finance.ts](src/config/variants/finance.ts)
- [src/config/variants/full.ts](src/config/variants/full.ts)
- [src/config/variants/happy.ts](src/config/variants/happy.ts)
- [src/config/variants/tech.ts](src/config/variants/tech.ts)
- [src/e2e/map-harness.ts](src/e2e/map-harness.ts)
- [src/e2e/mobile-map-integration-harness.ts](src/e2e/mobile-map-integration-harness.ts)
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
- [src/services/related-assets.ts](src/services/related-assets.ts)
- [tests/dashboard-eager-chunks.test.mjs](tests/dashboard-eager-chunks.test.mjs)
- [tests/related-assets-lazy-datacenters.test.mjs](tests/related-assets-lazy-datacenters.test.mjs)

</details>



This page documents the map visualization layer system, covering the 45+ available layers, the layer registry architecture, marker type discriminated unions, and data accessor patterns. For information about the map rendering engines that consume these layers, see [Map Rendering Engines](). For user interactions with layers (toggles, filtering, click handlers), see [Map Interactions & State Management]().

---

## Overview

The map system supports 45+ toggleable layers organized into categories: geopolitical intelligence, military infrastructure, network infrastructure, natural events, technology ecosystem, financial centers, commodity infrastructure, and positive events (happy variant). Each layer has:

- A unique key in the `MapLayers` type (boolean flag) [src/types/index.ts:355-448]().
- A registry entry in `LAYER_REGISTRY` with metadata (icon, label, renderer compatibility) [src/config/map-layer-definitions.ts:28-85]().
- One or more TypeScript data types for the layer's markers.
- Rendering logic in each map implementation (DeckGL, SVG, Globe).

The layer system is **variant-aware**: different World Monitor variants (full/tech/finance/happy/commodity) expose different subsets of layers with variant-specific defaults [src/config/variants/full.ts:57-116](), [src/config/variants/tech.ts:225-282](), [src/config/variants/commodity.ts:51-120]().

**Sources:** [src/types/index.ts:355-448](), [src/config/map-layer-definitions.ts:1-85]()

---

## Layer Registry Architecture

### Layer Definition Structure

The `LAYER_REGISTRY` in `src/config/map-layer-definitions.ts` is the single source of truth for layer metadata. Each layer is defined using the `LayerDefinition` interface [src/config/map-layer-definitions.ts:10-17]():

```typescript
interface LayerDefinition {
  key: keyof MapLayers;           // Unique layer key
  icon: string;                   // HTML entity for UI buttons
  i18nSuffix: string;             // i18n key suffix for label
  fallbackLabel: string;          // English fallback label
  renderers: MapRenderer[];       // ['flat', 'globe']
  premium?: 'locked' | 'enhanced'; // Desktop-only or enhanced features
}
```

Layers are registered using the `def()` helper which constructs a `LayerDefinition` object. The registry supports both flat (DeckGL/SVG) and globe (globe.gl) renderers, with some layers restricted to specific renderers (e.g., `ciiChoropleth` and `dayNight` only work in flat mode) [src/config/map-layer-definitions.ts:60-62]().

**Example registry entry:**

```typescript
iranAttacks: def('iranAttacks', '&#127919;', 'iranAttacks', 'Iran Attacks', 
                 ['flat', 'globe'], _desktop ? 'locked' : undefined)
```
[src/config/map-layer-definitions.ts:29-29]()

**Sources:** [src/config/map-layer-definitions.ts:8-26](), [src/config/map-layer-definitions.ts:27-85]()

---

### Layer Taxonomy Diagram

This diagram bridges the **Natural Language Space** (UI Categories) to the **Code Entity Space** (Registry Keys).

Title: Layer Taxonomy and Registry Mapping
```mermaid
graph TB
    subgraph "GEOPOLITICAL [Intelligence]"
        iranAttacks["iranAttacks"]
        hotspots["hotspots"]
        conflicts["conflicts"]
        sanctions["sanctions"]
        protests["protests"]
        ucdpEvents["ucdpEvents"]
    end
    
    subgraph "MILITARY [Infrastructure]"
        bases["bases"]
        nuclear["nuclear"]
        irradiators["irradiators"]
        spaceports["spaceports"]
        military["military (flights + vessels)"]
        satellites["satellites"]
    end
    
    subgraph "NETWORK [Connectivity]"
        cables["cables"]
        pipelines["pipelines"]
        datacenters["datacenters"]
        outages["outages"]
        cyberThreats["cyberThreats"]
    end
    
    subgraph "NATURAL [Events]"
        natural["natural"]
        weather["weather"]
        fires["fires"]
        climate["climate"]
        displacement["displacement"]
        diseaseOutbreaks["diseaseOutbreaks"]
    end
    
    subgraph "TECH [Ecosystem]"
        startupHubs["startupHubs"]
        techHQs["techHQs"]
        cloudRegions["cloudRegions"]
        accelerators["accelerators"]
        techEvents["techEvents"]
    end
    
    subgraph "FINANCE [Markets]"
        stockExchanges["stockExchanges"]
        financialCenters["financialCenters"]
        centralBanks["centralBanks"]
        commodityHubs["commodityHubs"]
        gulfInvestments["gulfInvestments"]
    end
    
    subgraph "HAPPY [Progress]"
        positiveEvents["positiveEvents"]
        kindness["kindness"]
        happiness["happiness"]
        speciesRecovery["speciesRecovery"]
        renewableInstallations["renewableInstallations"]
    end
    
    subgraph "COMMODITY [Resources]"
        miningSites["miningSites"]
        processingPlants["processingPlants"]
        commodityPorts["commodityPorts"]
        minerals["minerals"]
    end
    
    subgraph "TRANSPORT [Logistics]"
        ais["ais"]
        flights["flights"]
        gpsJamming["gpsJamming"]
        tradeRoutes["tradeRoutes"]
    end
    
    subgraph "OVERLAYS [Visuals]"
        ciiChoropleth["ciiChoropleth"]
        dayNight["dayNight"]
        economic["economic"]
        waterways["waterways"]
    end
    
    "LAYER_REGISTRY"["LAYER_REGISTRY Record"]
    
    "LAYER_REGISTRY" --> "GEOPOLITICAL"
    "LAYER_REGISTRY" --> "MILITARY"
    "LAYER_REGISTRY" --> "NETWORK"
    "LAYER_REGISTRY" --> "NATURAL"
    "LAYER_REGISTRY" --> "TECH"
    "LAYER_REGISTRY" --> "FINANCE"
    "LAYER_REGISTRY" --> "HAPPY"
    "LAYER_REGISTRY" --> "COMMODITY"
    "LAYER_REGISTRY" --> "TRANSPORT"
    "LAYER_REGISTRY" --> "OVERLAYS"
```

**Sources:** [src/config/map-layer-definitions.ts:28-85](), [src/types/index.ts:355-448]()

---

### Variant-Specific Layer Filtering

The application filters available layers based on the `SITE_VARIANT`. Defaults are defined in variant-specific config files:

| Variant | Key File | Primary Focus |
|---------|----------|---------------|
| `full` | `src/config/variants/full.ts` | Geopolitical, Military, Conflict [src/config/variants/full.ts:57-116]() |
| `tech` | `src/config/variants/tech.ts` | Startups, Cloud, AI Datacenters [src/config/variants/tech.ts:225-282]() |
| `finance` | `src/config/variants/finance.ts` | Exchanges, Banks, Commodity Hubs [src/config/variants/finance.ts:386-428]() |
| `commodity` | `src/config/variants/commodity.ts` | Mines, Processing, Critical Minerals [src/config/variants/commodity.ts:51-120]() |
| `happy` | `src/config/variants/happy.ts` | Progress, Kindness, Species Recovery [src/config/variants/happy.ts:22-82]() |

**Sources:** [src/config/variants/full.ts:180-186](), [src/config/variants/tech.ts:875-881](), [src/config/variants/commodity.ts:186-192](), [src/config/variants/happy.ts:147-153]()

---

## Marker Type System

### Discriminated Union Architecture

All map markers use a **discriminated union pattern** with a `_kind` field for type-safe rendering. This pattern is consistent across map renderers.

#### Base Marker Interface

```typescript
interface BaseMarker {
  _kind: string;
  _lat: number;
  _lng: number;
}
```

Each marker type extends `BaseMarker` with a unique `_kind` literal and type-specific fields.

**Sources:** [src/components/GlobeMap.ts:54-58](), [src/e2e/map-harness.ts:30-48]()

---

### Marker Type Hierarchy Diagram

Title: Marker Type Discriminated Union Mapping
```mermaid
graph TD
    "BaseMarker"["BaseMarker {_kind, _lat, _lng}"]
    
    subgraph "CONFLICT_MARKERS"
        "ConflictMarker"["ConflictMarker [_kind: 'conflict']"]
        "HotspotMarker"["HotspotMarker [_kind: 'hotspot']"]
        "IranMarker"["IranMarker [_kind: 'iran']"]
        "ProtestMarker"["ProtestMarker [_kind: 'protest']"]
        "UcdpMarker"["UcdpMarker [_kind: 'ucdp']"]
    end
    
    subgraph "MILITARY_MARKERS"
        "FlightMarker"["FlightMarker [_kind: 'flight']"]
        "VesselMarker"["VesselMarker [_kind: 'vessel']"]
        "MilBaseMarker"["MilBaseMarker [_kind: 'milbase']"]
        "NuclearSiteMarker"["NuclearSiteMarker [_kind: 'nuclearSite']"]
        "SatelliteMarker"["SatelliteMarker [_kind: 'satellite']"]
    end
    
    subgraph "INFRASTRUCTURE_MARKERS"
        "OutageMarker"["OutageMarker [_kind: 'outage']"]
        "CyberMarker"["CyberMarker [_kind: 'cyber']"]
        "DatacenterMarker"["DatacenterMarker [_kind: 'datacenter']"]
        "CableAdvisoryMarker"["CableAdvisoryMarker [_kind: 'cableAdvisory']"]
        "RepairShipMarker"["RepairShipMarker [_kind: 'repairShip']"]
    end
    
    subgraph "NATURAL_MARKERS"
        "NaturalMarker"["NaturalMarker [_kind: 'natural']"]
        "WeatherMarker"["WeatherMarker [_kind: 'weather']"]
        "EarthquakeMarker"["EarthquakeMarker [_kind: 'earthquake']"]
        "FireMarker"["FireMarker [_kind: 'fire']"]
        "ClimateMarker"["ClimateMarker [_kind: 'climate']"]
    end
    
    subgraph "TECH_MARKERS"
        "TechMarker"["TechEventMarker [_kind: 'tech']"]
        "EconomicMarker"["EconomicMarker [_kind: 'economic']"]
    end
    
    "GlobeMarker"["GlobeMarker Union Type"]
    
    "BaseMarker" --> "ConflictMarker"
    "BaseMarker" --> "HotspotMarker"
    "BaseMarker" --> "IranMarker"
    "BaseMarker" --> "ProtestMarker"
    "BaseMarker" --> "UcdpMarker"
    "BaseMarker" --> "FlightMarker"
    "BaseMarker" --> "VesselMarker"
    "BaseMarker" --> "MilBaseMarker"
    "BaseMarker" --> "NuclearSiteMarker"
    "BaseMarker" --> "SatelliteMarker"
    "BaseMarker" --> "OutageMarker"
    "BaseMarker" --> "CyberMarker"
    "BaseMarker" --> "DatacenterMarker"
    "BaseMarker" --> "CableAdvisoryMarker"
    "BaseMarker" --> "RepairShipMarker"
    "BaseMarker" --> "NaturalMarker"
    "BaseMarker" --> "WeatherMarker"
    "BaseMarker" --> "EarthquakeMarker"
    "BaseMarker" --> "FireMarker"
    "BaseMarker" --> "ClimateMarker"
    "BaseMarker" --> "TechMarker"
    "BaseMarker" --> "EconomicMarker"
    
    "ConflictMarker" --> "GlobeMarker"
    "HotspotMarker" --> "GlobeMarker"
    "FlightMarker" --> "GlobeMarker"
    "VesselMarker" --> "GlobeMarker"
    "WeatherMarker" --> "GlobeMarker"
    "NaturalMarker" --> "GlobeMarker"
```

**Sources:** [src/components/GlobeMap.ts:54-349](), [src/e2e/map-harness.ts:30-45]()

---

### Example Marker Definitions

**Military Flight Marker:**
```typescript
interface MilitaryFlight {
  id: string;
  callsign: string;
  hexCode: string;
  aircraftType: MilitaryAircraftType;
  operator: MilitaryOperator;
  lat: number;
  lon: number;
  altitude: number;
  heading: number;
  speed: number;
  track?: [number, number][]; // Flight history trails
}
```
[src/services/military-flights.ts:110-134]()

The discriminated union allows type-safe rendering in switch statements across the application, particularly in the `MapPopup` and `GlobeMap` components [src/components/GlobeMap.ts:66-124]().

**Sources:** [src/services/military-flights.ts:110-134](), [src/components/GlobeMap.ts:66-124]()

---

## Data Flow: Source to Visualization

### Layer Data Pipeline

The following diagram shows how raw data flows from external sources through type transformations to rendered markers on the map:

Title: Data Flow from Source to Map Rendering
```mermaid
graph TB
    subgraph "SOURCES [External APIs]"
        OpenSky["OpenSky Network"]
        Wingbits["Wingbits (ADS-B)"]
        USGS["USGS (Earthquakes)"]
        NOAA["NOAA (Weather)"]
        NASA["NASA EONET"]
        ACLED["ACLED (Protests)"]
    end
    
    subgraph "TYPED_DATA [Internal Stores]"
        militaryFlights["militaryFlights: MilitaryFlight[]"]
        gpsJamData["gpsJamData: GpsJamData"]
        earthquakes["earthquakes: Earthquake[]"]
        weatherAlerts["weatherAlerts: WeatherAlert[]"]
        naturalEvents["naturalEvents: NaturalEvent[]"]
        protests["protests: SocialUnrestEvent[]"]
    end
    
    subgraph "TRANSFORM [MapContainer Logic]"
        toFlightMarker["toFlightMarker()"]
        toGpsJamHex["toGpsJamHex()"]
        toEarthquakeMarker["toEarthquakeMarker()"]
        toWeatherMarker["toWeatherMarker()"]
        toNaturalMarker["toNaturalMarker()"]
    end
    
    subgraph "RENDERING [Visual Components]"
        DeckGL["DeckGLMap Layers"]
        Globe["GlobeMap Elements"]
        SVG["MapComponent Markers"]
    end
    
    OpenSky --> militaryFlights
    Wingbits --> militaryFlights
    Wingbits --> gpsJamData
    USGS --> earthquakes
    NOAA --> weatherAlerts
    NASA --> naturalEvents
    ACLED --> protests
    
    militaryFlights --> toFlightMarker
    gpsJamData --> toGpsJamHex
    earthquakes --> toEarthquakeMarker
    weatherAlerts --> toWeatherMarker
    naturalEvents --> toNaturalMarker
    
    toFlightMarker --> DeckGL
    toGpsJamHex --> DeckGL
    toEarthquakeMarker --> Globe
    toWeatherMarker --> SVG
```

**Sources:** [src/services/military-flights.ts:97-135](), [src/e2e/map-harness.ts:138-192](), [api/gpsjam.js:17-58]()

---

### Data Accessor Pattern

Each layer follows a consistent data accessor pattern where a manager (like `DataLoaderManager`) fetches data and pushes it to the map facade (`MapContainer`).

**Example: GPS Jamming Layer (`gpsjam.js` / `fetch-gpsjam.mjs`):**
1. **Fetch**: `fetchWingbits(apiKey)` retrieves raw ADS-B interference data [scripts/fetch-gpsjam.mjs:64-87]().
2. **Process**: `processHexes()` filters for high/medium interference and converts H3 indices to Lat/Lon [scripts/fetch-gpsjam.mjs:89-157]().
3. **Store**: Results are seeded into Redis with a 48h TTL [scripts/fetch-gpsjam.mjs:159-202]().
4. **Serve**: The Edge function `api/gpsjam.js` retrieves from Redis and applies a 5-minute local cache [api/gpsjam.js:10-58]().

**Sources:** [api/gpsjam.js:1-89](), [scripts/fetch-gpsjam.mjs:1-202]()

---

## Layer-Specific Data Types

### Military Infrastructure & Assets

Military data is highly structured, using specific enums for operators and aircraft types to enable filtering and custom icons.

| Field | Type / Enum | Description |
|-------|-------------|-------------|
| `operator` | `MilitaryOperator` | usaf, raf, faf, plaaf, vks, etc. [src/services/military-flights.ts:162]() |
| `aircraftType`| `MilitaryAircraftType`| transport, fighter, tanker, drone, awacs [src/config/military.ts:17-38]() |
| `confidence` | `high \| medium \| low` | Based on callsign vs hex code match [src/services/military-flights.ts:153-167]() |

**Sources:** [src/services/military-flights.ts:110-134](), [src/config/military.ts:1-71]()

---

### Geopolitical & Intelligence

| Layer Key | Primary Type | Metadata Source |
|-----------|--------------|-----------------|
| `hotspots` | `Hotspot` | `INTEL_HOTSPOTS` with `escalationScore` [src/config/geo.ts:7-21]() |
| `cables` | `UnderseaCable` | `UNDERSEA_CABLES` static registry [src/config/geo.ts:21]() |
| `bases` | `MilitaryBase` | `MILITARY_BASES_EXPANDED` [src/config/geo.ts:2]() |
| `pipelines`| `Pipeline` | `PIPELINES` static registry [src/config/variants/full.ts:12]() |

**Sources:** [src/config/geo.ts:1-111](), [src/config/variants/full.ts:1-17]()

---

## Summary Table: Layer Registry (Partial)

| Layer Key | Icon | Renderer Compatibility | Description |
|-----------|------|------------------------|-------------|
| `iranAttacks` | &#127919; | flat, globe | Recent strikes involving Iranian assets [src/config/map-layer-definitions.ts:29]() |
| `hotspots` | &#127919; | flat, globe | Global flashpoints and monitoring zones [src/config/map-layer-definitions.ts:30]() |
| `bases` | &#127963; | flat, globe | Military installations and outposts [src/config/map-layer-definitions.ts:33]() |
| `nuclear` | &#9762; | flat, globe | Nuclear power and research facilities [src/config/map-layer-definitions.ts:34]() |
| `gpsJamming` | &#128225; | flat, globe | Real-time interference monitoring [src/config/map-layer-definitions.ts:59]() |
| `ciiChoropleth`| &#127758; | flat | Country Instability Index heatmap [src/config/map-layer-definitions.ts:60]() |
| `miningSites` | &#128301; | flat, globe | Major global mining operations [src/config/map-layer-definitions.ts:79]() |

**Sources:** [src/config/map-layer-definitions.ts:28-85]()

---

# Page: Map Interactions & State Management

# Map Interactions & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/investments-panel.spec.ts](e2e/investments-panel.spec.ts)
- [e2e/keyword-spike-flow.spec.ts](e2e/keyword-spike-flow.spec.ts)
- [e2e/map-harness.spec.ts](e2e/map-harness.spec.ts)
- [playwright.config.ts](playwright.config.ts)
- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/bootstrap/chunk-reload.ts](src/bootstrap/chunk-reload.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/InvestmentsPanel.ts](src/components/InvestmentsPanel.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/geo.ts](src/config/geo.ts)
- [src/config/gulf-fdi.ts](src/config/gulf-fdi.ts)
- [src/config/index.ts](src/config/index.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/investments-focus.ts](src/services/investments-focus.ts)
- [src/services/related-assets.ts](src/services/related-assets.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [tests/dashboard-eager-chunks.test.mjs](tests/dashboard-eager-chunks.test.mjs)
- [tests/energy-variant-atlas-guard.test.mts](tests/energy-variant-atlas-guard.test.mts)
- [tests/related-assets-lazy-datacenters.test.mjs](tests/related-assets-lazy-datacenters.test.mjs)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)

</details>



This document covers the interactive layer of the map system: how users control layer visibility, filter data by time range, navigate using view presets, interact with map markers, and how the map coordinates with panels. For renderer implementation details, see [4.1 Map Rendering Engines](). For data layer structure, see [4.2 Map Layers & Data Types]().

## State Management Architecture

The map system maintains state through a hierarchical interface structure that supports three rendering engines (`DeckGLMap`, `MapComponent`, `GlobeMap`) through a unified `MapContainer` facade.

### State Interfaces

The system uses a unified state object to synchronize the camera and active layers across different renderers.

```mermaid
graph TB
    MapContainerState["MapContainerState (facade interface)"]
    DeckMapState["DeckMapState (DeckGLMap)"]
    MapState["MapState (MapComponent)"]
    
    MapContainerState -->|"implemented by"| DeckMapState
    MapContainerState -->|"implemented by"| MapState
    
    subgraph "State Fields"
    zoom["zoom: number"]
    pan["pan: {x, y}"]
    view["view: MapView"]
    layers["layers: MapLayers"]
    timeRange["timeRange: TimeRange"]
    end
    
    MapContainerState -.-> zoom
    MapContainerState -.-> pan
    MapContainerState -.-> view
    MapContainerState -.-> layers
    MapContainerState -.-> timeRange
    
    Persistence["State Persistence"]
    URLState["URL State Sync"]
    LocalStorage["localStorage (STORAGE_KEYS.mapLayers)"]
    
    zoom --> Persistence
    layers --> Persistence
    Persistence --> URLState
    Persistence --> LocalStorage
```

**Sources:** [src/components/Map.ts:81-87](), [src/components/DeckGLMap.ts:143-149](), [src/App.ts:37-39]()

### MapContainerState Structure

The `MapState` interface (and its counterparts in the facade) defines the canonical map state structure:

| Field | Type | Description |
|-------|------|-------------|
| `zoom` | `number` | Current zoom level (1-20 scale) |
| `pan` | `{x: number, y: number}` | Pan offset from center |
| `view` | `MapView` | Active view preset identifier (e.g., 'mena', 'asia') |
| `layers` | `MapLayers` | Boolean flags for 45+ layer types |
| `timeRange` | `TimeRange` | Active time filter (`'1h'` | `'6h'` | `'24h'` | `'48h'` | `'7d'` | `'all'`) |

**Sources:** [src/components/Map.ts:81-87](), [src/components/Map.ts:78-79]()

### State Initialization Flow

The initialization sequence merges three state sources with priority ordering: URL parameters (highest) → localStorage → variant defaults (lowest).

```mermaid
sequenceDiagram
    participant App["App.ts"]
    participant loadFromStorage["utils/index.ts"]
    participant parseMapUrlState["utils/index.ts"]
    participant sanitizeLayers["config/map-layer-definitions.ts"]
    participant MapContainer["components/MapContainer.ts"]
    
    App->>loadFromStorage: "Load saved layers (STORAGE_KEYS.mapLayers)"
    loadFromStorage-->>App: "MapLayers | defaultLayers"
    
    App->>parseMapUrlState: "Parse ?lat=&lon=&layers="
    parseMapUrlState-->>App: "ParsedMapUrlState"
    
    Note over App: "URL state overrides saved state"
    
    App->>sanitizeLayers: "Filter by variant (full/tech/finance)"
    sanitizeLayers-->>App: "Sanitized MapLayers"
    
    App->>MapContainer: "new MapContainer(container, state)"
    MapContainer->>MapContainer: "Select renderer (DeckGL/SVG/Globe)"
    MapContainer-->>App: "Initialized map"
```

**Sources:** [src/App.ts:37-39](), [src/config/map-layer-definitions.ts:19-20](), [src/App.ts:10-18]()

## Layer Toggle System

Layer toggles provide UI controls for enabling/disabling map layers, with variant-specific filtering and zoom-dependent visibility.

### Layer Toggle UI Creation

The map components generate layer controls by filtering available layers through the active `SITE_VARIANT` configuration.

```mermaid
graph LR
    getLayersForVariant["getLayersForVariant(SITE_VARIANT)"]
    resolveLayerLabel["resolveLayerLabel() (i18n translation)"]
    toggleBtn["button.layer-toggle"]
    
    getLayersForVariant --> resolveLayerLabel
    resolveLayerLabel --> toggleBtn
    
    toggleBtn -->|"click event"| toggleLayer["toggleLayer(key)"]
    toggleLayer --> updateLayerState["Update layers[key]"]
```

**Sources:** [src/config/map-layer-definitions.ts:116-122](), [src/components/DeckGLMap.ts:116-122](), [src/components/Map.ts:61-67]()

### Zoom-Dependent Layer Visibility

Certain layers only render above specific zoom thresholds to avoid visual clutter at global scale. This is defined in `LAYER_ZOOM_THRESHOLDS`.

| Layer | Min Zoom | Show Labels At |
|-------|----------|----------------|
| `bases` | 3 | 5 |
| `nuclear` | 2 | — |
| `conflicts` | 1 | 3 |
| `economic` | 2 | — |
| `natural` | 1 | 2 |

**Sources:** [src/components/Map.ts:126-134]()

## Time Range Filtering

Time range filtering controls which data points render based on their timestamp, implemented through a sliding time window UI.

### Time Range Mapping

The map uses a `TimeRange` union type to filter temporal data.

| Range | Label |
|-------|-------|
| `'1h'` | 1 Hour |
| `'6h'` | 6 Hours |
| `'24h'` | 24 Hours |
| `'48h'` | 48 Hours |
| `'7d'` | 7 Days |
| `'all'` | All Time |

**Sources:** [src/components/Map.ts:78-79]()

### Time Filtering Implementation

In the map renderers, data is filtered by comparing item timestamps against the current time window before passing it to the drawing logic.

**Sources:** [src/components/Map.ts:293-346]()

## View Presets & Camera Controls

View presets provide one-click navigation to predefined geographic regions with optimal zoom levels.

### View Preset Definitions

Common view presets are used to jump the camera to strategic regions:

| View | Longitude | Latitude | Zoom |
|------|-----------|----------|------|
| `global` | 0 | 20 | 1.5 |
| `america` | -95 | 38 | 3 |
| `mena` | 45 | 28 | 3.5 |
| `eu` | 15 | 50 | 3.5 |
| `asia` | 105 | 35 | 3 |

**Sources:** [src/components/Map.ts:79-80]()

## User Interaction Handling

The map processes various user interactions through a unified callback system that enables bidirectional communication with panels.

### Interaction Flow

```mermaid
graph TB
    MapContainer["MapContainer (facade)"]
    
    subgraph "Callbacks"
    onHotspotClick["onHotspotClick(hotspot)"]
    onCountryClick["onCountryClick(payload)"]
    onLayerChange["onLayerChange(layer, enabled, source)"]
    end
    
    MapContainer --> onHotspotClick
    MapContainer --> onCountryClick
    MapContainer --> onLayerChange
    
    DeckGLMap["DeckGLMap.onClick()"]
    MapPopup["MapPopup.show()"]
    
    DeckGLMap -->|"marker clicked"| MapPopup
    MapPopup -->|"hotspot link"| onHotspotClick
```

**Sources:** [src/components/DeckGLMap.ts:128-129](), [src/components/MapPopup.ts:89-91]()

### MapPopup System

The `MapPopup` class renders contextual information for clicked map markers. It supports a wide variety of types including conflicts, military bases, undersea cables, and economic centers.

**Sources:** [src/components/MapPopup.ts:1-30](), [src/components/MapPopup.ts:89-91]()

## Bidirectional Panel-Map Communication

Panels and the map coordinate through method calls and callbacks to synchronize highlights and state changes.

### Panel → Map: Interaction

Panels can trigger map movements or highlights. For example, the `StrategicPosturePanel` or `CIIPanel` interacts with map data to provide geographic context to intelligence findings.

**Sources:** [src/components/index.ts:34-37](), [src/app/panel-layout.ts:151-160]()

### Map → Panel: Event Propagation

When users click map markers or countries, the `App` class and `EventHandlerManager` propagate these events to the relevant panels or managers, such as the `CountryIntelManager`.

**Sources:** [src/App.ts:98-100](), [src/app/event-handlers.ts:204-209]()

## URL State Synchronization

The map state (zoom, center, active layers) is persisted in the URL to enable sharing and bookmarking.

### URL Sync Implementation

The `EventHandlerManager` handles debounced URL synchronization when the map state changes.

**Sources:** [src/app/event-handlers.ts:29-35](), [src/App.ts:37-39]()

---

# Page: Panel System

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

# Page: News Panel & Clustering

# News Panel & Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [Dockerfile.relay](Dockerfile.relay)
- [docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md](docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md)
- [docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md](docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md)
- [docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md](docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md)
- [scripts/_country-stock-index.mjs](scripts/_country-stock-index.mjs)
- [scripts/lib/watchlist-story-scan.mjs](scripts/lib/watchlist-story-scan.mjs)
- [scripts/shared/closed-market-equity-maintenance.cjs](scripts/shared/closed-market-equity-maintenance.cjs)
- [scripts/shared/country-name-to-iso2.cjs](scripts/shared/country-name-to-iso2.cjs)
- [server/worldmonitor/market/v1/get-country-stock-index.ts](server/worldmonitor/market/v1/get-country-stock-index.ts)
- [shared/country-name-to-iso2.cjs](shared/country-name-to-iso2.cjs)
- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/breaking-news-alerts.ts](src/services/breaking-news-alerts.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/notifications-settings.ts](src/services/notifications-settings.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [tests/china-country-stock-index-seed.test.mjs](tests/china-country-stock-index-seed.test.mjs)
- [tests/closed-market-equity-maintenance.test.mjs](tests/closed-market-equity-maintenance.test.mjs)
- [tests/country-stock-index-cache-isolation.test.mts](tests/country-stock-index-cache-isolation.test.mts)
- [tests/dockerfile-relay-imports.test.mjs](tests/dockerfile-relay-imports.test.mjs)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/notification-channels-watchlist-sync.test.mts](tests/notification-channels-watchlist-sync.test.mts)
- [tests/notification-relay-country-filter.test.mjs](tests/notification-relay-country-filter.test.mjs)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



This page documents the `NewsPanel` component and its associated news clustering, analysis, and alerting systems. It covers the rendering pipeline, the Jaccard similarity-based clustering algorithm, keyword-based threat classification, and real-time alerting.

---

## 1. NewsPanel Overview

`NewsPanel` [src/components/NewsPanel.ts:32-32]() is the primary UI component for displaying aggregated global intelligence. It extends the base `Panel` class and utilizes a `WindowedList` [src/components/NewsPanel.ts:86-86]() for high-performance virtual scrolling when the item count exceeds `VIRTUAL_SCROLL_THRESHOLD` (15 items) [src/components/NewsPanel.ts:19-19]().

### Core Functionality
*   **Rendering Modes**: Supports "Clustered" (topic-grouped) and "Flat" (raw feed) views [src/components/NewsPanel.ts:33-33]().
*   **Sorting**: Users can toggle between `relevance` (threat priority) and `newest` [src/components/NewsPanel.ts:16-16](). Relevance is determined by `THREAT_PRIORITY` [src/services/threat-classifier.ts:29-35]().
*   **AI Summarization**: A "Summarize" feature uses `generateSummary` [src/components/NewsPanel.ts:8-8]() to provide a concise brief of the current panel headlines, grounded by RSS descriptions to prevent hallucination [src/components/NewsPanel.ts:60-63]().
*   **Activity Tracking**: Interfaces with `activityTracker` [src/components/NewsPanel.ts:104-104]() to pulse the panel badge when new items arrive and mark them as seen upon scroll [src/components/NewsPanel.ts:113-116]().

**Sources:** [src/components/NewsPanel.ts:1-123](), [src/services/threat-classifier.ts:29-35]()

---

## 2. News Clustering & Analysis

The system groups disparate news items into unified "Stories" (clusters) to reduce noise and identify significant geopolitical events.

### Clustering Algorithm (Jaccard Similarity)
Clustering logic is defined in `analysis-core.ts` [src/services/analysis-core.ts:217-217]() and typically executed within the `analysisWorker` [src/components/NewsPanel.ts:8-8]().

*   **Tokenization**: Headlines are converted into sets of unique tokens [src/services/analysis-core.ts:243-243](), excluding common `STOP_WORDS` [src/utils/analysis-constants.ts:13-23]().
*   **Similarity Metric**: The system calculates the **Jaccard Similarity** [src/services/analysis-core.ts:96-96]() (Intersection over Union) between token sets.
*   **Threshold**: Items are grouped into a cluster if their similarity score meets or exceeds `SIMILARITY_THRESHOLD` (0.5) [src/utils/analysis-constants.ts:11-11]().
*   **Representative Selection**: Each cluster identifies a "Primary Title" and "Primary Source" based on source tiering [src/services/analysis-core.ts:234-237]().

### Data Flow: From RSS to UI
The following diagram maps the transformation from raw data strings to structured UI entities.

| System Phase | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Ingestion** | `fetchWithProxy` [src/services/rss.ts:3-3]() | Fetches XML/JSON from remote RSS sources. |
| **Classification** | `classifyByKeyword` [src/services/rss.ts:4-4]() | Assigns `ThreatLevel` and `EventCategory`. |
| **Clustering** | `clusterNewsCore` [src/services/analysis-core.ts:217-217]() | Groups `NewsItemCore` into `ClusteredEventCore`. |
| **Virtualization** | `WindowedList` [src/components/NewsPanel.ts:86-86]() | Manages DOM nodes for the `NewsPanel`. |

**Sources:** [src/services/analysis-core.ts:204-250](), [src/utils/analysis-constants.ts:11-23](), [src/services/rss.ts:1-12]()

---

## 3. Threat Classification & Trending

Headlines are analyzed in real-time to detect spikes in specific topics or high-risk events.

### Keyword-Based Classification
The `threat-classifier.ts` service categorizes events into levels: `critical`, `high`, `medium`, `low`, and `info` [src/services/threat-classifier.ts:9-15]().
*   **Critical Keywords**: Terms like "nuclear strike", "invasion", or "martial law" trigger immediate critical status [src/services/threat-classifier.ts:53-103]().
*   **Category Mapping**: Keywords are mapped to categories such as `military`, `conflict`, `terrorism`, or `economic` [src/services/threat-classifier.ts:105-164]().

### Trending Keyword Detection
The `trending-keywords.ts` service tracks the frequency of terms to identify "Spikes" [src/services/trending-keywords.ts:46-54]().
*   **Entity Extraction**: Uses regex patterns to identify `CVE`, `APT`, and `FIN` actors [src/services/trending-keywords.ts:86-88](), as well as a list of global leaders [src/services/trending-keywords.ts:90-98]().
*   **Baseline Analysis**: Compares current term frequency against a 7-day baseline [src/services/trending-keywords.ts:67-67](). A spike is detected if the frequency exceeds a `spikeMultiplier` [src/services/trending-keywords.ts:82-82]().

**Sources:** [src/services/threat-classifier.ts:1-200](), [src/services/trending-keywords.ts:46-106]()

---

## 4. Breaking News & Alert System

High-severity events are promoted to the `BreakingNewsBanner` and `IntelligenceFindingsBadge`.

### Alert Propagation
1.  **Detection**: A `NewsItem` is flagged as `isAlert` during ingestion or classification.
2.  **Event Dispatch**: The system dispatches a `wm:breaking-news` CustomEvent [src/services/breaking-news-alerts.ts:193-193]().
3.  **UI Notification**: The `BreakingNewsBanner` (if present) catches the event and renders a persistent overlay.

### Visual & Audio Cues
*   **Deduplication**: Alerts are deduped using `makeAlertKey` [src/services/breaking-news-alerts.ts:97-100]() and a persistent `DEDUPE_KEY` [src/services/breaking-news-alerts.ts:54-54]() to prevent re-firing on refresh.
*   **Audio**: A base64-encoded WAV file provides an audible ping in the `SignalModal` [src/components/SignalModal.ts:59-61]() and `IntelligenceFindingsBadge` [src/components/IntelligenceGapBadge.ts:157-159]().
*   **Intelligence Findings**: Significant signals (e.g., `geo_convergence`, `military_surge`) are aggregated in the `IntelligenceFindingsBadge` [src/components/IntelligenceGapBadge.ts:34-44]().

**Sources:** [src/services/breaking-news-alerts.ts:1-193](), [src/components/IntelligenceGapBadge.ts:1-160](), [src/components/SignalModal.ts:58-61]()

---

## 5. Implementation Diagrams

### Logic to Component Mapping
This diagram bridges the "Natural Language Space" of news analysis to the "Code Entity Space".

```mermaid
graph TD
    subgraph "AnalysisLogic"
        JAC["Jaccard Similarity"] -- "implemented in" --> ACC["analysis-core.ts"]
        KWC["Keyword Classifier"] -- "defined in" --> TCS["threat-classifier.ts"]
        TRD["Trending Spike"] -- "calculated in" --> TKS["trending-keywords.ts"]
    end

    subgraph "UIComponents"
        ACC -- "feeds" --> NP["NewsPanel.ts"]
        TCS -- "colors" --> BNA["breaking-news-alerts.ts"]
        TKS -- "signals" --> IFB["IntelligenceGapBadge.ts"]
        BNA -- "triggers" --> SM["SignalModal.ts"]
    end

    NP -- "uses" --> WL["WindowedList (Virtual Scrolling)"]
    SM -- "plays" --> AUD["Audio Ping (base64)"]
```

### News Processing Sequence
```mermaid
sequenceDiagram
    participant RSS as rss.ts
    participant CORE as analysis-core.ts
    participant UI as NewsPanel.ts
    participant ALRT as breaking-news-alerts.ts

    RSS->>RSS: fetchWithProxy()
    RSS->>RSS: classifyByKeyword()
    RSS->>CORE: clusterNewsCore(items)
    CORE-->>UI: return ClusteredEventCore[]
    
    alt isAlert == true
        UI->>ALRT: dispatchAlert(alert)
        ALRT->>ALRT: saveDedupeMap()
        ALRT->>UI: dispatch "wm:breaking-news" CustomEvent
    end

    UI->>UI: renderClusters()
    UI->>UI: update WindowedList
```

**Sources:** [src/components/NewsPanel.ts:85-100](), [src/services/analysis-core.ts:217-245](), [src/services/breaking-news-alerts.ts:186-193]()

---

# Page: Live News Panel & Streaming

# Live News Panel & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_github-release.js](api/_github-release.js)
- [api/_json-response.js](api/_json-response.js)
- [api/_relay.js](api/_relay.js)
- [api/download.js](api/download.js)
- [api/fwdstart.js](api/fwdstart.js)
- [api/geo.js](api/geo.js)
- [api/opensky.js](api/opensky.js)
- [api/oref-alerts.js](api/oref-alerts.js)
- [api/polymarket.js](api/polymarket.js)
- [api/telegram-feed.js](api/telegram-feed.js)
- [api/version.js](api/version.js)
- [api/youtube/live.js](api/youtube/live.js)
- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [server/_shared/relay.ts](server/_shared/relay.ts)
- [server/worldmonitor/intelligence/v1/_relay.ts](server/worldmonitor/intelligence/v1/_relay.ts)
- [server/worldmonitor/maritime/v1/get-vessel-snapshot.ts](server/worldmonitor/maritime/v1/get-vessel-snapshot.ts)
- [server/worldmonitor/military/v1/list-military-flights.ts](server/worldmonitor/military/v1/list-military-flights.ts)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [tests/relay-helper.test.mjs](tests/relay-helper.test.mjs)
- [tests/shared-relay.test.mjs](tests/shared-relay.test.mjs)

</details>



## Overview

The `LiveNewsPanel` component provides 24/7 live news streaming from YouTube channels and HLS sources. It implements three playback backends (native HLS via `<video>`, YouTube IFrame API, and desktop embed proxy), lazy initialization, idle detection/eco mode, and a channel management UI.

**Core responsibilities:**

- Channel list persistence (`loadChannelsFromStorage`, `saveChannelsToStorage`) [src/components/LiveNewsPanel.ts:251-285]()
- Playback backend selection (HLS → Desktop Embed → YouTube API) [src/components/LiveNewsPanel.ts:911-925]()
- Live stream discovery via `/api/youtube/live.js` [api/youtube/live.js:9-121]()
- Idle detection with configurable `IDLE_PAUSE_MS` [src/components/LiveNewsPanel.ts:556-578]()
- Drag-and-drop channel reordering [src/components/LiveNewsPanel.ts:780-842]()
- Channel management window (add/remove/rename channels) [src/live-channels-window.ts:82-99]()

**Related components:**

- Base class: `Panel` [src/components/Panel.ts:102-163]()
- Variant configuration: `SITE_VARIANT` controls default channel list [src/components/LiveNewsPanel.ts:184-186]()
- Edge functions: `/api/youtube/live.js` [api/youtube/live.js:9-121]()
- Global Controller: `live-media-controller.ts` manages cross-panel playback state [src/components/LiveNewsPanel.ts:10]()

Sources: [src/components/LiveNewsPanel.ts:1-1172](), [src/live-channels-window.ts:1-172](), [src/components/Panel.ts:1-163]()

---

## Channel Configuration

### Channel Lists

Three compiled-in channel arrays are defined at module scope in `LiveNewsPanel.ts`:

| Constant | Lines | Count | Default for Variant |
|---|---|---|---|
| `FULL_LIVE_CHANNELS` | [src/components/LiveNewsPanel.ts:68-78]() | 9 | `full` (default) |
| `TECH_LIVE_CHANNELS` | [src/components/LiveNewsPanel.ts:81-86]() | 4 | `tech` |
| `OPTIONAL_LIVE_CHANNELS` | [src/components/LiveNewsPanel.ts:90-169]() | ~60 | User-addable via UI |

At module load, `DEFAULT_LIVE_CHANNELS` is assigned based on `SITE_VARIANT` [src/components/LiveNewsPanel.ts:184-186]():

```typescript
const DEFAULT_LIVE_CHANNELS = SITE_VARIANT === 'tech' 
  ? TECH_LIVE_CHANNELS 
  : SITE_VARIANT === 'happy' 
    ? [] 
    : FULL_LIVE_CHANNELS;
```

### The `LiveChannel` Interface

[src/components/LiveNewsPanel.ts:54-64]()

| Field | Type | Purpose |
|---|---|---|
| `id` | `string` | Stable identifier (e.g. `bloomberg`, `custom-cnn-brasil`) |
| `name` | `string` | Display label shown in switcher tabs |
| `handle` | `string?` | YouTube channel handle (e.g. `@markets`) |
| `fallbackVideoId` | `string?` | Static video ID used if live detection fails |
| `videoId` | `string?` | Dynamically resolved live video ID |
| `isLive` | `boolean?` | Whether the resolved `videoId` is a live stream |
| `hlsUrl` | `string?` | HLS manifest URL (.m3u8) for native playback |
| `useFallbackOnly` | `boolean?` | Skip `/api/youtube/live` detection; use `fallbackVideoId` |
| `geoAvailability` | `string[]?` | ISO 3166-1 alpha-2 country codes for filtering |

Sources: [src/components/LiveNewsPanel.ts:51-186]()

---

## Panel Lifecycle & Playback Selection

### Initialization

The `LiveNewsPanel` constructor [src/components/LiveNewsPanel.ts:365-385]() extends `Panel` with `id: 'live-news'` and executes:

1. **`loadChannelsFromStorage()`** — Loads persisted channel list [src/components/LiveNewsPanel.ts:370-372]().
2. **`createLiveButton()`** — Adds play/pause toggle to header [src/components/LiveNewsPanel.ts:656-665]().
3. **`createMuteButton()`** — Adds mute/unmute toggle [src/components/LiveNewsPanel.ts:686-701]().
4. **`createChannelSwitcher()`** — Renders channel tabs and drag-and-drop handlers [src/components/LiveNewsPanel.ts:772-851]().
5. **`setupLazyInit()`** — Configures `IntersectionObserver` for deferred player init [src/components/LiveNewsPanel.ts:411-430]().
6. **`setupIdleDetection()`** — Configures idle timer and `visibilitychange` handler [src/components/LiveNewsPanel.ts:556-578]().

### Playback Backend Selection

The system selects a playback method based on the runtime environment and channel metadata.

**Diagram: Playback Backend Selection Logic**

```mermaid
flowchart TD
    A["LiveNewsPanel.renderPlayer()"] --> B{"getDirectHlsUrl(channelId)\nreturns URL?"}
    B -->|"yes"| C["createNativeVideo()\nHTMLVideoElement\nHLS.js attaches to src"]
    B -->|"no"| D{"isDesktopRuntime() &&\ngetProxiedHlsUrl(channelId)?"}
    D -->|"yes"| E["createNativeVideo()\nProxy via local-api-server.mjs"]
    D -->|"no"| F{"isDesktopRuntime()?"}
    F -->|"yes"| G["renderDesktopEmbed()\nsrc=/api/youtube/embed?videoId=..."]
    F -->|"no"| H["initializePlayer()\nnew window.YT.Player()"]
```

Sources: [src/components/LiveNewsPanel.ts:911-1084](), [src/components/LiveNewsPanel.ts:448-463](), [src/services/runtime.ts:1-16]()

---

## YouTube IFrame API & Detection

### API Script Injection

The API script is loaded once per page via a shared static promise `LiveNewsPanel.apiPromise` [src/components/LiveNewsPanel.ts:312](). `ensureYouTubeApiLoaded()` [src/components/LiveNewsPanel.ts:888-910]() injects the YouTube IFrame API and resolves when `window.onYouTubeIframeAPIReady` fires.

### Live Detection Edge Function

The panel calls `/api/youtube/live.js` to resolve channel handles to active video IDs. This function proxies to a Railway relay to bypass datacenter IP blocks [api/youtube/live.js:32-50]().

**Diagram: YouTube Live Detection Flow**

```mermaid
sequenceDiagram
    participant LNP as "LiveNewsPanel.ts"
    participant API as "api/youtube/live.js\n(Vercel Edge)"
    participant RLY as "Railway Relay Server"
    participant YT as "YouTube.com"

    LNP->>API: "GET /api/youtube/live?channel=@markets"
    API->>RLY: "Forward to /youtube-live"
    RLY->>YT: "Scrape /@markets/live\n(Residential Proxy)"
    YT-->>RLY: "HTML with videoId & isLive:true"
    RLY-->>API: "JSON { videoId: '...', isLive: true }"
    API-->>LNP: "JSON response with Cache-Control"
```

Sources: [api/youtube/live.js:9-121](), [src/components/LiveNewsPanel.ts:1115-1172]()

---

## Desktop Runtime & Embed Proxy

Tauri webviews run on `tauri://localhost`, which YouTube rejects for standard embeds. The desktop runtime uses a specialized proxy and postMessage protocol.

### Desktop Embed Protocol

When `isDesktopRuntime()` is true [src/services/runtime.ts:1-16](), the panel renders an iframe pointing to `/api/youtube/embed` [src/components/LiveNewsPanel.ts:470-501](). This proxy page includes its own instance of the YouTube API and relays state back to the main window.

**Diagram: Desktop Embed postMessage Bridge**

```mermaid
sequenceDiagram
    participant APP as "Main App (Tauri)\nLiveNewsPanel.ts"
    participant PRX as "Embed Proxy\n(api/youtube/embed.js)"
    participant YT as "YouTube API"

    APP->>PRX: "Load IFrame with videoId"
    PRX->>YT: "new YT.Player()"
    YT-->>PRX: "onReady"
    PRX-->>APP: "postMessage({ type: 'yt-ready' })"
    
    loop State Sync
        PRX->>YT: "getVolume() / isMuted()"
        PRX-->>APP: "postMessage({ type: 'yt-mute-state', ... })"
    end
```

Sources: [src/components/LiveNewsPanel.ts:470-501](), [src/services/runtime.ts:1-16]()

---

## Idle Detection & Eco Mode

To conserve resources, the panel implements an "Eco Mode" that pauses streams during inactivity.

- **Activity Events:** `mousedown`, `keydown`, `scroll`, `touchstart`, `mousemove` [src/components/LiveNewsPanel.ts:63]().
- **Threshold:** `IDLE_PAUSE_MS` (default 5 minutes) [src/config:6]().
- **Behavior:** `pauseForIdle()` [src/components/LiveNewsPanel.ts:580-587]() destroys the player instance and shows a "Paused for inactivity" overlay. Playback resumes automatically upon user interaction via `resumeFromIdle()` [src/components/LiveNewsPanel.ts:648-654]().

Sources: [src/components/LiveNewsPanel.ts:556-654](), [src/config:6]()

---

## Channel Management UI

The `LiveNewsPanel` provides a management interface for adding, removing, and reordering channels.

### Manage Channels Window

The window (`live-channels-window.ts`) allows users to:
1. **Search & Filter:** Browse `OPTIONAL_LIVE_CHANNELS` by region (North America, Europe, etc.) [src/live-channels-window.ts:87-88]().
2. **Custom Add:** Add channels by YouTube URL or HLS `.m3u8` link [src/live-channels-window.ts:21-73]().
3. **Reorder:** Drag-and-drop rows to change the switcher tab order [src/live-channels-window.ts:119-169]().

### Storage & Sync

Channel configurations are persisted to `localStorage` via `STORAGE_KEYS.liveChannels` [src/components/LiveNewsPanel.ts:251-285](). The `loadChannelsFromStorage` function merges user customizations with the built-in defaults for the current `SITE_VARIANT`.

Sources: [src/live-channels-window.ts:1-172](), [src/components/LiveNewsPanel.ts:251-285]()

---

# Page: Strategic Posture Panel

# Strategic Posture Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/config/military.ts](src/config/military.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/military-flights.ts](src/services/military-flights.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/services/military-vessels.ts](src/services/military-vessels.ts)
- [src/services/wingbits.ts](src/services/wingbits.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [tests/military-classification.test.mjs](tests/military-classification.test.mjs)

</details>



## Purpose and Scope

This document covers the `StrategicPosturePanel` component, which displays real-time military theater analysis across 9 global theaters. The panel aggregates aircraft positions (from OpenSky ADS-B) and naval vessels (from AIS maritime tracking) to compute theater-specific readiness levels (`normal`, `elevated`, `critical`). 

For the underlying military surge detection algorithms and posture calculation logic, see [Military Surge Analysis](#7.3). For the backend API that provides aircraft data, see [Theater Posture API & Military Services](#9.2). For general panel architecture patterns, see [Component Architecture & Base Classes](#3.1).

---

## Component Architecture

The `StrategicPosturePanel` extends the `Panel` base class and implements a multi-stage data loading workflow with progressive enhancement through vessel augmentation.

### Class Structure

```mermaid
graph TB
    Panel["Panel (base class)"]
    StrategicPosturePanel["StrategicPosturePanel"]
    
    Panel -->|extends| StrategicPosturePanel
    
    StrategicPosturePanel -->|"private postures"| TheaterPostureSummary["TheaterPostureSummary[]"]
    StrategicPosturePanel -->|"private vesselTimeouts"| Timeouts["setTimeout[] (4 stages)"]
    StrategicPosturePanel -->|"private loadingElapsedInterval"| LoadingTimer["setInterval (elapsed timer)"]
    StrategicPosturePanel -->|"private onLocationClick"| LocationHandler["(lat, lon) => void"]
    StrategicPosturePanel -->|"private getLatestNews"| NewsGetter["() => NewsItem[]"]
    
    StrategicPosturePanel -->|init| Init["showLoading() + fetchAndRender()"]
    StrategicPosturePanel -->|schedule| Reaugment["reaugmentVessels() at 30s, 60s, 90s, 120s"]
    
    Init -->|fetch| FetchCachedTheaterPosture["fetchCachedTheaterPosture()"]
    Init -->|augment| AugmentWithVessels["augmentWithVessels()"]
    Init -->|render| Render["render()"]
    
    Reaugment -->|if visible| AugmentWithVessels
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:11-30]()
- [src/components/StrategicPosturePanel.ts:32-41]()

### Initialization Sequence

The panel follows a 4-stage initialization pattern with progressive vessel augmentation:

```mermaid
sequenceDiagram
    participant Constructor
    participant Init
    participant FetchAndRender
    participant AugmentWithVessels
    participant Render
    participant Timeouts
    
    Constructor->>Init: init()
    Init->>FetchAndRender: showLoading() + fetchAndRender()
    Init->>Timeouts: Schedule 4 reaugment calls
    
    Note over Timeouts: setTimeout(..., 30s)<br/>setTimeout(..., 60s)<br/>setTimeout(..., 90s)<br/>setTimeout(..., 120s)
    
    FetchAndRender->>FetchAndRender: fetchCachedTheaterPosture(signal)
    FetchAndRender->>AugmentWithVessels: augmentWithVessels()
    AugmentWithVessels->>AugmentWithVessels: fetchMilitaryVessels()
    AugmentWithVessels->>AugmentWithVessels: Filter vessels by theater.bounds
    AugmentWithVessels->>AugmentWithVessels: recalcPostureWithVessels()
    AugmentWithVessels->>FetchAndRender: Return
    FetchAndRender->>Render: render()
    
    Note over Timeouts,Render: AIS stream accumulates data gradually
    
    Timeouts->>AugmentWithVessels: reaugmentVessels() @ 30s
    AugmentWithVessels->>Render: render()
    Timeouts->>AugmentWithVessels: reaugmentVessels() @ 60s
    AugmentWithVessels->>Render: render()
    Timeouts->>AugmentWithVessels: reaugmentVessels() @ 90s
    AugmentWithVessels->>Render: render()
    Timeouts->>AugmentWithVessels: reaugmentVessels() @ 120s
    AugmentWithVessels->>Render: render()
```

**Progressive Enhancement Rationale:**  
AIS maritime data arrives via WebSocket stream and accumulates gradually. Initial render uses aircraft data only, then vessel counts are merged at 30-second intervals as more ships report positions.

**Sources:**
- [src/components/StrategicPosturePanel.ts:32-41]()
- [src/components/StrategicPosturePanel.ts:47-53]()
- [src/components/StrategicPosturePanel.ts:123-164]()

---

## Data Flow and Augmentation

The panel orchestrates three data sources into a unified theater summary:

### Data Source Integration

```mermaid
graph LR
    subgraph "Backend (Vercel Edge Function)"
        TheaterAPI["get-theater-posture.ts<br/>getTheaterPosture RPC"]
        Redis["Redis Cache<br/>theater-posture:sebuf:v1"]
    end
    
    subgraph "Client-Side Service Layer"
        CachedTheaterPosture["fetchCachedTheaterPosture()<br/>cached-theater-posture.ts"]
        MilitaryVessels["fetchMilitaryVessels()<br/>military-vessels-lazy.ts"]
        CircuitBreaker["Circuit Breaker<br/>+ localStorage wm:theater-posture"]
    end
    
    subgraph "Panel Component"
        FetchAndRender["fetchAndRender()"]
        AugmentWithVessels["augmentWithVessels()"]
        RecalcPosture["recalcPostureWithVessels()"]
        Render["render()"]
    end
    
    subgraph "Data Structures"
        TheaterPostureSummary["TheaterPostureSummary[]<br/>postures field"]
    end
    
    TheaterAPI --> Redis
    Redis --> CachedTheaterPosture
    CachedTheaterPosture --> CircuitBreaker
    CircuitBreaker --> FetchAndRender
    
    MilitaryVessels --> AugmentWithVessels
    FetchAndRender --> AugmentWithVessels
    
    AugmentWithVessels --> TheaterPostureSummary
    TheaterPostureSummary --> RecalcPosture
    RecalcPosture --> TheaterPostureSummary
    TheaterPostureSummary --> Render
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:123-164]()
- [src/components/StrategicPosturePanel.ts:166-224]()
- [src/services/cached-theater-posture.ts:181-211]()
- [src/services/cached-theater-posture.ts:13-24]()
- [src/services/military-vessels-lazy.ts:4-5]()

### TheaterPostureSummary Data Structure

Each theater summary contains aircraft counts, vessel counts, and computed metadata:

| Field | Type | Source | Description |
|-------|------|--------|-------------|
| `theaterId` | `string` | Backend | `"iran-theater"`, `"taiwan-theater"`, etc. |
| `theaterName` | `string` | Client metadata | `"Iran Theater"`, `"Taiwan Strait"` |
| `shortName` | `string` | Client metadata | `"IRAN"`, `"TAIWAN"` |
| `targetNation` | `string \| null` | Client metadata | Theater focus country |
| `fighters`, `tankers`, `awacs`, `reconnaissance`, `transport`, `bombers`, `drones` | `number` | Backend | Aircraft type counts |
| `totalAircraft` | `number` | Backend | Sum of all aircraft types |
| `destroyers`, `frigates`, `carriers`, `submarines`, `patrol`, `auxiliaryVessels` | `number` | **Client-side** | Vessel type counts (merged from AIS) |
| `totalVessels` | `number` | **Client-side** | Sum of all vessel types |
| `byOperator` | `Record<string, number>` | Both | Operator counts (e.g., `"usaf": 3`) |
| `postureLevel` | `"normal" \| "elevated" \| "critical"` | Computed | Theater readiness level |
| `strikeCapable` | `boolean` | Computed | Has tankers + AWACS + fighters |
| `trend` | `"increasing" \| "stable" \| "decreasing"` | Computed | Activity trend vs baseline |
| `changePercent` | `number` | Computed | Percent change from baseline |
| `bounds` | `{ north, south, east, west }` | Client metadata | Geographic bounding box |
| `centerLat`, `centerLon` | `number` | Client metadata | Theater center for map clicks |

**Sources:**
- [src/services/military-surge.ts:101-109]()
- [src/services/cached-theater-posture.ts:37-47]()
- [src/components/StrategicPosturePanel.ts:137-141]()

---

## Loading States and Animation

The panel implements a 3-stage radar animation during initial data fetch:

### Loading UI Stages

```mermaid
stateDiagram-v2
    [*] --> LoadingRadar: showLoading()
    
    state LoadingRadar {
        Stage1: Stage 1 (active)<br/>Aircraft Positions
        Stage2: Stage 2 (pending)<br/>Naval Vessels
        Stage3: Stage 3 (pending)<br/>Theater Analysis
        
        Stage1 --> Stage2: showLoadingStage('vessels')
        Stage2 --> Stage3: showLoadingStage('analysis')
    }
    
    LoadingRadar --> Rendered: render()
    Rendered --> [*]
```

**DOM Structure:**

```html
<div class="posture-loading">
  <div class="posture-loading-radar">
    <div class="posture-radar-sweep"></div>  <!-- CSS rotation animation -->
    <div class="posture-radar-dot"></div>    <!-- Pulsing center dot -->
  </div>
  <div class="posture-loading-title">Scanning Theaters...</div>
  <div class="posture-loading-stages">
    <div class="posture-stage active">
      <span class="posture-stage-dot"></span>
      <span>Aircraft Positions</span>
    </div>
    <div class="posture-stage pending">...</div>
    <div class="posture-stage pending">...</div>
  </div>
  <div class="posture-loading-elapsed">Elapsed: 3s</div>
</div>
```

**Elapsed Timer Implementation:**

The panel tracks loading duration with a 1-second interval timer:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `loadingStartTime` | `number` | `Date.now()` when loading begins |
| `loadingElapsedInterval` | `setInterval \| null` | Timer handle for 1s updates |

**Sources:**
- [src/components/StrategicPosturePanel.ts:55-86]()
- [src/components/StrategicPosturePanel.ts:88-104]()
- [src/components/StrategicPosturePanel.ts:106-121]()

---

## Theater Display Logic

The panel uses conditional rendering based on `postureLevel`:

### Display Mode Decision Tree

```mermaid
graph TD
    Theater["TheaterPostureSummary"]
    CheckLevel{"postureLevel"}
    
    Theater --> CheckLevel
    
    CheckLevel -->|"normal"| Compact["renderTheater (compact mode)"]
    CheckLevel -->|"elevated"| Expanded["renderTheater (expanded mode)"]
    CheckLevel -->|"critical"| Expanded
    
    Compact --> CompactDOM["Single-line layout<br/>- shortName only<br/>- Chips: ✈️ count, ⚓ count<br/>- Badge (normal)"]
    
    Expanded --> ExpandedDOM["Multi-row layout<br/>- Full theater name<br/>- Air domain row (fighters, tankers, AWACS, etc.)<br/>- Sea domain row (carriers, destroyers, etc.)<br/>- Footer (strike capable, trend, target)"]
    
    Expanded --> AIButton{"isDesktopRuntime()"}
    AIButton -->|true| AIDeduceBtn["🧠 Deduce button"]
    AIButton -->|false| NoBtn["(button omitted)"]
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:379-447]()

### Compact Mode (Normal Theaters)

For `postureLevel === 'normal'`, theaters render as single lines:

```html
<div class="posture-theater posture-compact" 
     data-lat="31" data-lon="47.5" 
     title="Click to view Iran Theater">
  <span class="posture-name">IRAN</span>
  <div class="posture-chips">
    <span class="posture-chip air">✈️ 5</span>
    <span class="posture-chip naval">⚓ 2</span>
  </div>
  <span class="posture-badge posture-normal">Normal</span>
</div>
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:383-395]()

### Expanded Mode (Elevated/Critical Theaters)

For elevated or critical theaters, full asset breakdown is displayed:

```html
<div class="posture-theater posture-expanded critical" 
     data-lat="31" data-lon="47.5">
  <div class="posture-theater-header">
    <span class="posture-name">Iran Theater</span>
    <span class="posture-badge posture-critical">Critical</span>
  </div>
  
  <div class="posture-forces">
    <div class="posture-force-row">
      <span class="posture-domain">Air</span>
      <div class="posture-stats">
        <span class="posture-stat" title="Fighters">✈️ 8</span>
        <span class="posture-stat" title="Tankers">⛽ 3</span>
        <span class="posture-stat" title="AWACS">📡 2</span>
      </div>
    </div>
    <div class="posture-force-row">
      <span class="posture-domain">Sea</span>
      <div class="posture-stats">
        <span class="posture-stat carrier" title="Carriers">🚢 1</span>
        <span class="posture-stat" title="Destroyers">⚓ 4</span>
      </div>
    </div>
  </div>
  
  <div class="posture-footer">
    <span class="posture-strike">⚡ Strike Capable</span>
    <span class="posture-trend trend-up">↗ +25%</span>
    <span class="posture-focus">→ Iran</span>
    <button class="posture-deduce-btn" data-theater='{...}'>🧠</button>
  </div>
</div>
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:397-446]()

### Asset Type Mapping

The panel uses emoji icons for visual identification:

| Aircraft Type | Icon | Tooltip Key |
|---------------|------|-------------|
| `fighters` | ✈️ | `components.strategicPosture.units.fighters` |
| `tankers` | ⛽ | `components.strategicPosture.units.tankers` |
| `awacs` | 📡 | `components.strategicPosture.units.awacs` |
| `reconnaissance` | 🔍 | `components.strategicPosture.units.recon` |
| `transport` | 📦 | `components.strategicPosture.units.transport` |
| `bombers` | 💣 | `components.strategicPosture.units.bombers` |
| `drones` | 🛸 | `components.strategicPosture.units.drones` |

| Naval Type | Icon | Tooltip Key |
|------------|------|-------------|
| `carriers` | 🚢 | `components.strategicPosture.units.carriers` |
| `destroyers` | ⚓ | `components.strategicPosture.units.destroyers` |
| `frigates` | 🛥️ | `components.strategicPosture.units.frigates` |
| `submarines` | 🦈 | `components.strategicPosture.units.submarines` |
| `patrol` | 🚤 | `components.strategicPosture.units.patrol` |
| `auxiliaryVessels` | ⚓ | `components.strategicPosture.units.auxiliary` |

**Sources:**
- [src/components/StrategicPosturePanel.ts:399-422]()

---

## Posture Level Calculation

Posture levels are computed server-side by the theater-posture API and recalculated client-side after vessel augmentation. The calculation uses **"either triggers"** logic:

### Calculation Formula

The `recalcPostureWithVessels` function adjusts theater levels based on merged vessel counts and target nation instability.

**Theater-Specific Thresholds:**

| Theater | Elevated (Air) | Critical (Air) | Elevated (Naval) | Critical (Naval) |
|---------|----------------|----------------|------------------|------------------|
| Iran Theater | 8 | 20 | 2 | 5 |
| Taiwan Strait | 6 | 15 | 4 | 10 |
| Baltic Theater | 5 | 12 | 3 | 8 |
| Black Sea | 4 | 10 | 3 | 6 |
| Korean Peninsula | 5 | 12 | 3 | 8 |

**CII Boost Logic:**

Theaters with target nations (e.g., Iran Theater targets Iran) receive an automatic posture boost if the target nation's Country Instability Index exceeds thresholds:
- CII ≥ 85 → `critical` level
- CII ≥ 70 → `elevated` level

**Sources:**
- [src/services/military-surge.ts:111-151]() (theater definitions)
- [src/services/cached-theater-posture.ts:37-47]()
- [src/services/military-surge.ts:5-6]() (CII dependencies)

---

## Vessel Augmentation

The panel performs **client-side vessel merging** by fetching AIS maritime data and filtering vessels within each theater's geographic bounds.

### Vessel Augmentation Algorithm

```mermaid
graph TD
    Start["augmentWithVessels()"]
    FetchVessels["fetchMilitaryVessels()"]
    CheckEmpty{"vessels.length === 0?"}
    
    Start --> FetchVessels
    FetchVessels --> CheckEmpty
    
    CheckEmpty -->|Yes| RestoreCache["restoreVesselCounts()<br/>(from localStorage)"]
    CheckEmpty -->|No| LoopTheaters["For each posture"]
    
    RestoreCache --> Recalc["recalcPostureWithVessels()"]
    
    LoopTheaters --> FilterBounds["Filter vessels<br/>within theater.bounds"]
    FilterBounds --> CountByType["Count by vesselType<br/>(destroyer, frigate, carrier, etc.)"]
    CountByType --> UpdatePosture["posture.destroyers = count<br/>posture.frigates = count<br/>..."]
    UpdatePosture --> UpdateOperators["Add to posture.byOperator"]
    UpdateOperators --> LoopTheaters
    
    LoopTheaters --> CacheResults["cacheVesselCounts()<br/>(to localStorage)"]
    CacheResults --> Recalc
    Recalc --> End["Return"]
```

**Geographic Filtering Logic:**

```typescript
const theaterVessels = vessels.filter(
  (v) =>
    v.lat >= posture.bounds!.south &&
    v.lat <= posture.bounds!.north &&
    v.lon >= posture.bounds!.west &&
    v.lon <= posture.bounds!.east
);
```

**Vessel Type Categorization:**

| `vesselType` | Mapped Field |
|--------------|--------------|
| `"destroyer"` | `posture.destroyers` |
| `"frigate"` | `posture.frigates` |
| `"carrier"` | `posture.carriers` |
| `"submarine"` | `posture.submarines` |
| `"patrol"` | `posture.patrol` |
| `"auxiliary"`, `"special"`, `"amphibious"`, `"icebreaker"`, `"research"`, `"unknown"` | `posture.auxiliaryVessels` |

**Sources:**
- [src/components/StrategicPosturePanel.ts:166-224]()
- [src/components/StrategicPosturePanel.ts:178-199]()

### Vessel Count Persistence

To provide instant visual feedback on page refresh, vessel counts are cached in `localStorage` with a 30-minute staleness threshold:

**Sources:**
- [src/components/StrategicPosturePanel.ts:226-244]() (cacheVesselCounts)
- [src/components/StrategicPosturePanel.ts:246-267]() (restoreVesselCounts)

---

## User Interactions

### 1. Theater Click → Map Navigation

Clicking any theater card triggers `onLocationClick(lat, lon)` to center the map on the theater:

**Sources:**
- [src/components/StrategicPosturePanel.ts:485-514]()

### 2. AI Deduction Button (Desktop Only)

For elevated/critical theaters, a 🧠 button triggers AI-powered situation analysis:

```mermaid
sequenceDiagram
    participant User
    participant DeduceBtn as "🧠 Button"
    participant Panel as "StrategicPosturePanel"
    participant NewsCtx as "buildNewsContext()"
    participant Event as "wm:deduct-context"
    participant DeductPanel as "Deduct Panel"
    
    User->>DeduceBtn: Click
    DeduceBtn->>Panel: Parse data-theater JSON
    Panel->>Panel: Build query string
    Panel->>NewsCtx: getLatestNews() → buildNewsContext()
    NewsCtx-->>Panel: Related news headlines
    Panel->>Event: CustomEvent with DeductContextDetail
    Event->>DeductPanel: Receive context + autoSubmit
    DeductPanel->>DeductPanel: Submit to LLM
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:516-539]()
- [src/components/StrategicPosturePanel.ts:443]()
- [src/utils/news-context.ts:9-30]() (buildNewsContext utility)

### 3. Manual Refresh

The footer refresh button triggers `fetchAndRender()` to re-fetch theater data and re-augment vessels:

**Sources:**
- [src/components/StrategicPosturePanel.ts:481-483]()
- [src/components/StrategicPosturePanel.ts:300-302]()

---

## Badge Notifications

The panel sets visual badges on the panel header when elevated/critical theaters are detected:

**Sources:**
- [src/components/StrategicPosturePanel.ts:288-298]()

---

## Error States and Fallbacks

### 1. No Data State

Displayed when `fetchCachedTheaterPosture()` returns empty postures.

**Sources:**
- [src/components/StrategicPosturePanel.ts:304-329]()

### 2. Fetch Error State

Displayed when the API request throws an error.

**Sources:**
- [src/components/StrategicPosturePanel.ts:331-349]()

### 3. Stale Data Warning

If `isStale === true` (data loaded from circuit breaker fallback), a warning banner displays.

**Sources:**
- [src/components/StrategicPosturePanel.ts:154-158]()
- [src/components/StrategicPosturePanel.ts:460-462]()

---

## Lifecycle Management

The panel implements proper cleanup to prevent memory leaks:

**Sources:**
- [src/components/StrategicPosturePanel.ts:561-566]()
- [src/components/StrategicPosturePanel.ts:43-53]() (Visibility check)

---

## Integration Points

### Data Dependencies

```mermaid
graph TD
    Panel["StrategicPosturePanel"]
    
    subgraph "Service Layer"
        CachedPosture["fetchCachedTheaterPosture()<br/>cached-theater-posture.ts"]
        MilitaryVessels["fetchMilitaryVessels()<br/>military-vessels-lazy.ts"]
        RecalcPosture["recalcPostureWithVessels()<br/>military-surge.ts"]
        BuildNewsCtx["buildNewsContext()<br/>utils/news-context.ts"]
    end
    
    subgraph "Backend APIs"
        TheaterAPI["get-theater-posture.ts<br/>getTheaterPosture RPC"]
        AISRelay["ais-relay.cjs<br/>WebSocket /vessel-status"]
    end
    
    Panel -->|fetch aircraft| CachedPosture
    Panel -->|fetch vessels| MilitaryVessels
    Panel -->|recalculate| RecalcPosture
    Panel -->|AI deduction| BuildNewsCtx
    
    CachedPosture -->|gRPC| TheaterAPI
```

**Sources:**
- [src/components/StrategicPosturePanel.ts:3-9]()
- [src/services/cached-theater-posture.ts:13-20]()

### Performance Optimizations

1. **Deep Clone Prevention**: Postures are deep-cloned to avoid mutating cached data. [src/components/StrategicPosturePanel.ts:137-141]()
2. **Visibility-Gated Rendering**: Re-augment operations only execute when the panel is visible. [src/components/StrategicPosturePanel.ts:47-53]()
3. **Sorted Rendering**: Theaters are sorted by `postureLevel` before rendering to surface critical threats first. [src/components/StrategicPosturePanel.ts:451-454]()

---

# Page: Intelligence & Analysis Panels

# Intelligence & Analysis Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/algorithms.mdx](docs/algorithms.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/country-instability-index.mdx](docs/country-instability-index.mdx)
- [docs/methodology/cii-risk-scores.mdx](docs/methodology/cii-risk-scores.mdx)
- [docs/strategic-risk.mdx](docs/strategic-risk.mdx)
- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [server/worldmonitor/intelligence/v1/_risk-config.ts](server/worldmonitor/intelligence/v1/_risk-config.ts)
- [server/worldmonitor/intelligence/v1/get-risk-scores.ts](server/worldmonitor/intelligence/v1/get-risk-scores.ts)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/cii-scoring.test.mts](tests/cii-scoring.test.mts)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/seed-health-risk-scores.test.mjs](tests/seed-health-risk-scores.test.mjs)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)

</details>



This page documents the primary intelligence and analysis panels: `InsightsPanel`, `StrategicRiskPanel`, and `CIIPanel`. These panels synthesize raw data from multiple sources—including news, military movements, conflicts, and economic indicators—into actionable intelligence summaries.

---

## Overview

Intelligence & Analysis panels transform raw global data into structured assessments. They operate at different analytical levels:

| Panel | Focus | Update Frequency | Primary Dependencies |
|---|---|---|---|
| `InsightsPanel` | AI-generated news brief & focal points | Every news refresh | `mlWorker`, `generateSummary`, `focalPointDetector` |
| `StrategicRiskPanel` | Global composite risk scoring | 5 minutes (debounced) | `calculateStrategicRiskOverview`, `dataFreshness` |
| `CIIPanel` | Country Instability Index | Real-time / Cached | `fetchCachedRiskScores`, `toCountryScore` |
| `StrategicPosturePanel` | Military theater analysis | 30s-120s re-augmentation | `fetchCachedTheaterPosture`, `recalcPostureWithVessels` |

Sources: [src/components/InsightsPanel.ts:33-59](), [src/components/StrategicRiskPanel.ts:40-60](), [src/components/CIIPanel.ts:21-47](), [src/components/StrategicPosturePanel.ts:11-30]()

---

## InsightsPanel

`InsightsPanel` is the primary AI-driven intelligence surface. It ranks incoming news clusters by geopolitical importance and generates a natural-language "World Brief" using a multi-tier LLM fallback chain.

### InsightsPanel Service Dependencies

**Title: InsightsPanel Code Entity Map**

```mermaid
graph TD
    IP["InsightsPanel (InsightsPanel.ts)"]
    GS["generateSummary (summarization.ts)"]
    MLW["mlWorker (ml-worker.ts)"]
    PA["parallelAnalysis (parallel-analysis.ts)"]
    SA["signalAggregator (signal-aggregator.ts)"]
    FPD["focalPointDetector (focal-point-detector.ts)"]
    CII["ingestNewsForCII (country-instability.ts)"]
    MS["getTheaterPostureSummaries (military-surge.ts)"]
    ISQ["computeISQ (signal-quality.ts)"]
    EX["extractEntitiesFromTitle (entity-extraction.ts)"]

    IP -- "headlines + context" --> GS
    IP -- "classifySentiment" --> MLW
    IP -- "analyzeHeadlines" --> PA
    IP -- "getSummary" --> SA
    IP -- "analyze" --> FPD
    IP -- "ingest" --> CII
    IP -- "posture summary" --> MS
    IP -- "Signal Quality" --> ISQ
    IP -- "Entity Index" --> EX
```

Sources: [src/components/InsightsPanel.ts:1-31](), [src/components/InsightsPanel.ts:61-83]()

### Intelligence Signal Quality (ISQ)

The `InsightsPanel` utilizes `computeISQ` to rank stories. This metric combines source volume, threat levels, and geographic focal points into a composite score to select the most significant events for the brief.

| Factor | Weighting Logic | Code Reference |
|---|---|---|
| **Source Count** | Higher volume increases base confidence | [src/components/InsightsPanel.ts:153]() |
| **Threat Level** | Critical/High levels boost priority | [src/components/InsightsPanel.ts:154]() |
| **Geographic Focal** | Alignment with known hotspots increases score | [src/components/InsightsPanel.ts:156]() |
| **CII Influence** | Instability in the region acts as a multiplier | [src/components/InsightsPanel.ts:157]() |

Sources: [src/components/InsightsPanel.ts:150-165](), [src/utils/signal-quality.ts:25-40]()

### Theater Posture Integration

`InsightsPanel` integrates military data via `getTheaterPostureContext()`. It filters for `critical` or `elevated` postures and `strikeCapable` assets, injecting this context into the LLM prompt to ensure the generated brief accounts for physical military surges.

Sources: [src/components/InsightsPanel.ts:89-114]()

---

## StrategicRiskPanel

`StrategicRiskPanel` provides a high-level "Strategic Risk Index" (0-100). It aggregates signals from `GeoConvergenceAlert`, theater postures, and breaking news threat levels.

### Data Flow & Scoring

The panel uses `calculateStrategicRiskOverview()` to derive a composite score.

1. **Breaking News Boost**: Critical breaking news adds points to the risk score (critical=15, high=8) [src/components/StrategicRiskPanel.ts:123-128]().
2. **Convergence Zones**: Detects "hotspots" where multiple event types overlap via `detectConvergence()` [src/components/StrategicRiskPanel.ts:100]().
3. **Freshness Monitoring**: Subscribes to `dataFreshness` to trigger refreshes when sources update [src/components/StrategicRiskPanel.ts:67-73]().
4. **Backend Sync**: Fetches canonical scores via `fetchCachedRiskScores()` to align client visualization with server-side methodology [src/components/StrategicRiskPanel.ts:137-147]().

Sources: [src/components/StrategicRiskPanel.ts:98-176](), [src/services/cross-module-integration.ts:89-101]()

---

## CIIPanel (Country Instability Index)

The `CIIPanel` visualizes the stability of individual nations based on four sub-components: **Unrest (U)**, **Conflict (C)**, **Security (S)**, and **Information (I)**.

### CII Calculation & Rendering

- **Local Partitioning**: Rows are partitioned by followed status using `partitionByFollowed` to pin user-watched countries to the top [src/components/CIIPanel.ts:55-57]().
- **Component Breakdown**: Each country entry displays its `U:C:S:I` breakdown [src/components/CIIPanel.ts:148-153]().
- **Trend Detection**: Displays rising (↑) or falling (↓) arrows based on `change24h` [src/components/CIIPanel.ts:93-97]().
- **Server Methodology**: The authoritative formula and coefficients are defined in `shared/cii-weights.ts` and validated in `server/worldmonitor/intelligence/v1/get-risk-scores.ts` [server/worldmonitor/intelligence/v1/get-risk-scores.ts:48-50]().

Sources: [src/components/CIIPanel.ts:136-155](), [src/services/cached-risk-scores.ts:82-99]()

---

## Strategic Posture Panel

`StrategicPosturePanel` monitors military theaters (e.g., East Asia, Middle East) by combining aircraft data from the server with real-time maritime vessel data from the client.

### Hybrid Data Integration
- **Aircraft (Server-side)**: Fetched via `fetchCachedTheaterPosture` [src/components/StrategicPosturePanel.ts:129]().
- **Vessels (Client-side)**: Dynamically augmented using `getMilitaryVesselsModule()` and `recalcPostureWithVessels()` [src/components/StrategicPosturePanel.ts:168-175]().
- **Radar Visualization**: Displays a loading state with a radar sweep animation during theater analysis [src/components/StrategicPosturePanel.ts:57-82]().

Sources: [src/components/StrategicPosturePanel.ts:166-184]()

---

## Intelligence Interaction Logic

**Title: Natural Language to Code Entity Space**

| UI Concept | Code Implementation | Source File |
|---|---|---|
| **World Brief** | `generateSummary()` | [src/services/summarization.ts:167]() |
| **Instability Index** | `CiiScore` (Proto) / `toCachedCII` | [src/services/cached-risk-scores.ts:82]() |
| **Strategic Risk** | `calculateStrategicRiskOverview()` | [src/services/cross-module-integration.ts:89]() |
| **Geo-Convergence** | `detectConvergence()` | [src/services/geo-convergence.ts:13]() |
| **Theater Posture** | `TheaterPostureSummary` | [src/services/military-surge.ts:5]() |
| **Signal Quality** | `computeISQ()` | [src/utils/signal-quality.ts:25]() |

---

## Summary Generation Fallback Chain

The `generateSummary` service employs a 4-tier fallback mechanism to ensure intelligence is available even during API outages or offline states.

**Title: LLM Fallback Chain (summarization.ts)**

```mermaid
graph TD
    Start["generateSummary()"]
    Cache["summaryResultBreaker (Circuit Breaker)"]
    Ollama["Ollama (Local Feature)"]
    Groq["Groq AI"]
    OR["OpenRouter"]
    T5["Browser T5 (mlWorker.summarize)"]

    Start --> Cache
    Cache -- "Miss" --> Ollama
    Ollama -- "Fail/Skip" --> Groq
    Groq -- "Fail/Skip" --> OR
    OR -- "Fail/Skip" --> T5
```

Sources: [src/services/summarization.ts:21-35](), [src/services/summarization.ts:167-200]()

---

# Page: Market & Economic Panels

# Market & Economic Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/MarketService.openapi.json](docs/api/MarketService.openapi.json)
- [docs/api/MarketService.openapi.yaml](docs/api/MarketService.openapi.yaml)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [proto/worldmonitor/market/v1/analyze_stock.proto](proto/worldmonitor/market/v1/analyze_stock.proto)
- [proto/worldmonitor/market/v1/service.proto](proto/worldmonitor/market/v1/service.proto)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [server/worldmonitor/market/v1/handler.ts](server/worldmonitor/market/v1/handler.ts)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/DailyMarketBriefPanel.ts](src/components/DailyMarketBriefPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StockAnalysisPanel.ts](src/components/StockAnalysisPanel.ts)
- [src/components/StockBacktestPanel.ts](src/components/StockBacktestPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/components/WatchlistTableView.ts](src/components/WatchlistTableView.ts)
- [src/generated/client/worldmonitor/market/v1/service_client.ts](src/generated/client/worldmonitor/market/v1/service_client.ts)
- [src/generated/server/worldmonitor/market/v1/service_server.ts](src/generated/server/worldmonitor/market/v1/service_server.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/stock-analysis-history.ts](src/services/stock-analysis-history.ts)
- [src/services/stock-analysis.ts](src/services/stock-analysis.ts)
- [src/services/stock-backtest.ts](src/services/stock-backtest.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/services/throttled-target-requests.ts](src/services/throttled-target-requests.ts)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/stock-analysis.test.mts](tests/stock-analysis.test.mts)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)
- [tests/watchlist-table-view-virtualization.test.mts](tests/watchlist-table-view-virtualization.test.mts)

</details>



## Purpose and Scope

This document describes the market and economic data panels in World Monitor, covering their architecture, data flow via Protobuf-defined services, and rendering logic. These panels provide real-time and historical financial market data, macro indicators, and consumer price indices.

For panel base classes and lifecycle management, see [Component Architecture & Base Classes](src/components/Panel.ts). For data loading orchestration, see [Data Loading & Distribution](src/services/economic/index.ts).

---

## Panel Types and Architecture

World Monitor implements several distinct market and economic panel types, each serving a specific financial data domain. Data is fetched using the `EconomicServiceClient` and `MarketServiceClient` generated from Protobuf definitions.

| Panel Type | Purpose | Key Implementation | Data Source |
|------------|---------|--------------------|-------------|
| `MarketPanel` | Live stock quotes, indices, forex | [src/components/MarketPanel.ts:10]() | Yahoo Finance / RPC |
| `HeatmapPanel` | Sector performance & valuations | [src/components/MarketPanel.ts:55]() | Yahoo Finance / RPC |
| `EconomicPanel` | Macro indicators & Stress Index | [src/components/EconomicPanel.ts:137]() | FRED, BIS, BLS, ECB |
| `ETFFlowsPanel` | Institutional fund flow tracking | [src/components/ETFFlowsPanel.ts:31]() | MarketService RPC |
| `CIIPanel` | Country Instability & Risk scores | [src/components/CIIPanel.ts:21]() | Risk Scores API |

### Code Entity Mapping: UI to RPC Services

```mermaid
graph TD
    subgraph "UI Component Layer (src/components/)"
        MP["MarketPanel.ts"]
        EP["EconomicPanel.ts"]
        EFP["ETFFlowsPanel.ts"]
        CP["CIIPanel.ts"]
    end

    subgraph "Client Service Layer (src/services/)"
        ES["economic/index.ts"]
        MS["market/index.ts"]
    end

    subgraph "Generated RPC Clients"
        ESC["EconomicServiceClient"]
        MSC["MarketServiceClient"]
    end

    MP --> MSC
    EFP --> MSC
    EP --> ES
    ES --> ESC
    CP -.-> "CachedRiskScores"

    style ESC stroke-dasharray: 5 5
    style MSC stroke-dasharray: 5 5
```

**Sources:**
- [src/components/MarketPanel.ts:10-53]()
- [src/components/EconomicPanel.ts:137-162]()
- [src/services/economic/index.ts:20-31]()
- [src/components/ETFFlowsPanel.ts:31-37]()

---

## MarketPanel & Heatmap

`MarketPanel` displays real-time stock quotes and indices. `HeatmapPanel` provides a visual representation of sector performance and fundamental valuations.

### Watchlist Management
The `MarketPanel` integrates a watchlist button in its header [src/components/MarketPanel.ts:13](). 
- **Rendering**: The `renderMarkets` method handles the injection of market data rows, including mini-sparklines and price change formatting [src/components/MarketPanel.ts:16-41]().
- **Rate Limiting**: Displays a specific retry state if the upstream provider returns 429 status [src/components/MarketPanel.ts:18-18]().

### Heatmap and Valuations
The `HeatmapPanel` supports two distinct view modes: `performance` and `valuations` [src/components/MarketPanel.ts:56-60]().
- **Tab Switching**: Listeners on the content area detect clicks on `[data-tab]` elements to toggle views [src/components/MarketPanel.ts:63-70]().
- **Valuation Logic**: Renders Forward P/E, Trailing P/E, and Beta for market sectors [src/components/MarketPanel.ts:44-51](). It calculates a median P/E to normalize visualization scales [src/components/MarketPanel.ts:182-182]().
- **Performance Bars**: If `sectorBars` data is available, it renders a horizontal bar chart sorted by daily change [src/components/MarketPanel.ts:153-166]().

**Sources:**
- [src/components/MarketPanel.ts:10-42]()
- [src/components/MarketPanel.ts:55-185]()

---

## EconomicPanel & Stress Index

The `EconomicPanel` aggregates diverse macro data into a unified interface with multiple tabs: Indicators, Spending, Central Banks, Labor, and Stress [src/components/EconomicPanel.ts:14-14]().

### Economic Stress Calculation
The panel visualizes a composite stress index tracked by the backend.
- **Scoring**: Components like `VIXCLS` (VIX) and `STLFSI4` (St. Louis Fed Financial Stress Index) are formatted according to their specific raw value types [src/components/EconomicPanel.ts:24-29]().
- **Color Coding**: `stressScoreColor` maps numerical scores to a color scale from Green (low stress) to Purple (extreme stress) [src/components/EconomicPanel.ts:16-22]().
- **Alerting**: `notifyIfStressCrossed(score)` triggers OS-level notifications if the index reaches "Severe" (70) or "Critical" (85) levels [src/components/EconomicPanel.ts:33-47]().

### Macro Pressure Logic
The `getMacroPressure` function evaluates key series to categorize market conditions:
1. **VIX**: >= 25 indicates stress [src/components/EconomicPanel.ts:109-109]().
2. **Yield Curve (T10Y2Y)**: <= 0 (inversion) indicates stress [src/components/EconomicPanel.ts:110-110]().
3. **Unemployment (UNRATE)**: >= 4.5% triggers a watch [src/components/EconomicPanel.ts:111-111]().

**Sources:**
- [src/components/EconomicPanel.ts:16-133]()
- [src/services/economic/index.ts:108-115]()

---

## ETF Flows & Institutional Activity

The `ETFFlowsPanel` provides insights into institutional capital movement using data from the `MarketServiceClient`.

### Data Acquisition
- **Hydration**: The panel first attempts to load data from the global bootstrap state via `getHydratedData('etfFlows')` [src/components/ETFFlowsPanel.ts:40-41]().
- **RPC Fallback**: If no hydrated data exists, or to refresh the view, it calls `listEtfFlows` on the `MarketServiceClient` [src/components/ETFFlowsPanel.ts:52-62]().

### Summary Visualization
The panel renders a summary header showing net direction (Inflow/Outflow), total estimated flow volume, and the ratio of ETFs moving up vs. down [src/components/ETFFlowsPanel.ts:108-125]().

**Sources:**
- [src/components/ETFFlowsPanel.ts:31-73]()
- [src/components/ETFFlowsPanel.ts:106-141]()

---

## Data Resilience & Caching

The economic service utilizes a sophisticated caching and circuit breaker pattern to handle upstream API instability.

### Circuit Breakers
`src/services/economic/index.ts` defines multiple breakers to prevent cascading failures:
- **World Bank**: A dynamic `wbBreakers` map creates a separate breaker for each indicator code (e.g., GDP, Inflation) to isolate failures of specific data series [src/services/economic/index.ts:33-47]().
- **Energy Data**: Dedicated breakers for EIA prices and capacity [src/services/economic/index.ts:48-49]().
- **Financial Institutions**: Breakers for BIS (Bank for International Settlements) policy rates, exchange rates, and credit data [src/services/economic/index.ts:51-53]().

### Persistence and Recovery
The `CircuitBreaker` class supports optional persistence to `IndexedDB` via `persistCache: true` [src/utils/circuit-breaker.ts:28-28]().
- **Stale Ceiling**: Entries older than 24 hours are discarded during hydration to ensure data relevance [src/utils/circuit-breaker.ts:44-44]().
- **Hydration**: The breaker attempts to populate the in-memory cache from persistent storage on the first data request [src/utils/circuit-breaker.ts:146-156]().

```mermaid
graph LR
    subgraph "Request Lifecycle"
        REQ["Data Request"]
        CB["Circuit Breaker"]
        MEM["In-Memory Cache"]
        IDB["IndexedDB Persistence"]
        RPC["Upstream RPC"]
    end

    REQ --> CB
    CB --> MEM
    MEM -- "Miss" --> IDB
    IDB -- "Miss/Stale" --> RPC
    RPC -- "Success" --> MEM
    MEM -- "Write-Through" --> IDB
```

**Sources:**
- [src/services/economic/index.ts:32-82]()
- [src/utils/circuit-breaker.ts:54-82]()
- [src/utils/circuit-breaker.ts:146-183]()

---

# Page: Live Webcams Panel

# Live Webcams Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)

</details>



## Purpose and Scope

The Live Webcams Panel provides real-time access to YouTube live stream webcams from geopolitically significant locations worldwide. Users can view multiple feeds simultaneously in a grid layout or focus on a single stream, with filters for regions including conflict hotspots, Middle East, Europe, Asia, Americas, and Space.

This document covers the `LiveWebcamsPanel` implementation, iframe lifecycle management, visibility detection, idle/eco mode, and desktop-specific embedding. For the Live News Panel (which handles 24/7 news channels), see [5.2](). For general panel architecture patterns, see [3.1]().

**Sources:** [src/components/LiveWebcamsPanel.ts:1-665]()

---

## System Architecture

### Component Hierarchy

```mermaid
graph TB
    Panel["Panel (Base Class)<br/>src/components/Panel.ts"]
    LiveWebcamsPanel["LiveWebcamsPanel<br/>src/components/LiveWebcamsPanel.ts"]
    IntersectionObserver["IntersectionObserver API<br/>Browser Native"]
    MessageAPI["MessageEvent API<br/>postMessage Bridge"]
    Analytics["Analytics Service<br/>trackWebcamSelected()"]
    Settings["Settings Services<br/>getStreamQuality()<br/>getLiveStreamsAlwaysOn()"]
    Runtime["Runtime Detection<br/>isDesktopRuntime()"]
    Sidecar["Desktop Sidecar<br/>youtube-embed endpoint<br/>localhost:PORT"]
    YouTubeEmbed["YouTube IFrame Embed<br/>www.youtube.com/embed"]
    
    Panel --> LiveWebcamsPanel
    LiveWebcamsPanel --> IntersectionObserver
    LiveWebcamsPanel --> MessageAPI
    LiveWebcamsPanel --> Analytics
    LiveWebcamsPanel --> Settings
    LiveWebcamsPanel --> Runtime
    
    Runtime -->|Desktop| Sidecar
    Runtime -->|Web| YouTubeEmbed
    Sidecar --> YouTubeEmbed
    MessageAPI --> YouTubeEmbed
```

**Sources:** [src/components/LiveWebcamsPanel.ts:1-123](), [src/components/Panel.ts:1-50]()

---

### Data Flow Architecture

```mermaid
graph LR
    WEBCAM_FEEDS["WEBCAM_FEEDS<br/>Hardcoded Array<br/>src/components/LiveWebcamsPanel.ts"]
    RegionFilter["Region Filter<br/>middle-east | europe<br/>asia | americas | space"]
    ViewMode["View Mode<br/>grid | single"]
    GridFeeds["gridFeeds<br/>filteredFeeds.slice(0,4)"]
    ActiveFeed["activeFeed<br/>WebcamFeed"]
    
    IframeContainer["Iframe Container<br/>webcam-cell | webcam-single"]
    IframeTracker["WebcamIframeTracker<br/>timeout | blocked state"]
    DesktopProxy["Desktop Embed Proxy<br/>localhost:PORT/api/youtube-embed"]
    DirectEmbed["Direct YouTube Embed<br/>youtube.com/embed"]
    
    WEBCAM_FEEDS --> RegionFilter
    RegionFilter --> GridFeeds
    RegionFilter --> ActiveFeed
    ViewMode --> GridFeeds
    ViewMode --> ActiveFeed
    
    GridFeeds --> IframeContainer
    ActiveFeed --> IframeContainer
    IframeContainer --> IframeTracker
    
    IframeContainer -->|Desktop| DesktopProxy
    IframeContainer -->|Web| DirectEmbed
```

**Sources:** [src/components/LiveWebcamsPanel.ts:28-57](), [src/components/LiveWebcamsPanel.ts:153-167](), [src/components/LiveWebcamsPanel.ts:250-261]()

---

## Core Components

### LiveWebcamsPanel Class

The `LiveWebcamsPanel` class extends `Panel` and manages the complete lifecycle of webcam stream rendering.

| Property | Type | Purpose |
|----------|------|---------|
| `viewMode` | `'grid' \| 'single'` | Current display mode [src/components/LiveWebcamsPanel.ts:101]() |
| `regionFilter` | `RegionFilter` | Active geographic filter [src/components/LiveWebcamsPanel.ts:102]() |
| `activeFeed` | `WebcamFeed` | Currently selected webcam in single view [src/components/LiveWebcamsPanel.ts:103]() |
| `iframes` | `HTMLIFrameElement[]` | Active iframe elements [src/components/LiveWebcamsPanel.ts:105]() |
| `iframeTrackers` | `Map<HTMLIFrameElement, WebcamIframeTracker>` | Per-iframe state tracking [src/components/LiveWebcamsPanel.ts:106]() |
| `observer` | `IntersectionObserver` | Visibility detection [src/components/LiveWebcamsPanel.ts:110]() |
| `isVisible` | `boolean` | Panel intersection state [src/components/LiveWebcamsPanel.ts:111]() |
| `isIdle` | `boolean` | Eco mode idle state [src/components/LiveWebcamsPanel.ts:117]() |
| `alwaysOn` | `boolean` | User preference: disable eco mode [src/components/LiveWebcamsPanel.ts:118]() |

**Sources:** [src/components/LiveWebcamsPanel.ts:100-118]()

### WebcamFeed Data Structure

```typescript
interface WebcamFeed {
  id: string;                    // Unique identifier (e.g. 'jerusalem')
  city: string;                  // Display name (e.g. 'Jerusalem')
  country: string;               // Country name
  region: WebcamRegion;          // Geographic region
  channelHandle: string;         // YouTube handle (e.g. '@TheWesternWall')
  fallbackVideoId: string;       // Static video ID for fallback
}
```

The `WEBCAM_FEEDS` constant contains verified YouTube live stream IDs, including conflict hotspots like Jerusalem, Tehran, Kyiv, and Taipei for rapid monitoring.

**Sources:** [src/components/LiveWebcamsPanel.ts:17-24](), [src/components/LiveWebcamsPanel.ts:28-57]()

### WebcamIframeTracker

Each iframe is tracked individually to handle loading failures gracefully:

```typescript
interface WebcamIframeTracker {
  feed: WebcamFeed;              // Associated webcam data
  container: HTMLElement;         // Parent DOM element
  timeout: ReturnType<typeof setTimeout> | null;  // 15s ready timeout
  blocked: boolean;               // Embed blocked/failed flag
}
```

The tracker implements a 15-second timeout (`EMBED_READY_TIMEOUT_MS`). If no `yt-ready` or `onReady` message arrives within this window, the iframe is marked as blocked and a retry overlay is rendered.

**Sources:** [src/components/LiveWebcamsPanel.ts:93-98](), [src/components/LiveWebcamsPanel.ts:308-323]()

---

## View Modes

### Grid View

Grid view displays up to 4 webcams simultaneously (`MAX_GRID_CELLS = 4`). When `regionFilter` is `'all'`, it shows a hardcoded set of strategic locations: Jerusalem, Tehran, Kyiv, Washington (`ALL_GRID_IDS`).

```mermaid
graph TB
    RenderGrid["renderGrid()"]
    ForceSingleCheck{forceSingleView?}
    CreateGridDOM["Create .webcam-grid container"]
    GridFeeds["gridFeeds<br/>(4 channels max)"]
    
    Desktop{isDesktopRuntime?}
    
    CreateCell["Create .webcam-cell<br/>+ label + expand button"]
    StaggerCheck{i > 0?}
    CreateImmediately["createIframe() immediately"]
    StaggerDelay["setTimeout(i * 800ms)<br/>staggered load"]
    
    TrackIframe["trackIframe(iframe, feed, cell)"]
    
    RenderGrid --> ForceSingleCheck
    ForceSingleCheck -->|Yes| RenderSingle
    ForceSingleCheck -->|No| CreateGridDOM
    CreateGridDOM --> GridFeeds
    GridFeeds --> CreateCell
    CreateCell --> Desktop
    Desktop -->|Yes| StaggerCheck
    StaggerCheck -->|Yes| StaggerDelay
    StaggerCheck -->|No| CreateImmediately
    Desktop -->|No| CreateImmediately
    StaggerDelay --> TrackIframe
    CreateImmediately --> TrackIframe
```

**On mobile devices** (`forceSingleView = true`), grid mode is disabled and the view automatically switches to single mode [src/components/LiveWebcamsPanel.ts:158-167]().

**Staggered loading on desktop:** The first iframe loads immediately; subsequent iframes load with 800ms delays to prevent resource contention [src/components/LiveWebcamsPanel.ts:484-492]().

**Sources:** [src/components/LiveWebcamsPanel.ts:59](), [src/components/LiveWebcamsPanel.ts:158-167](), [src/components/LiveWebcamsPanel.ts:435-502]()

### Single View

Single view displays one webcam at a time with a horizontal switcher showing all feeds from the current region.

```mermaid
graph TB
    RenderSingle["renderSingle()"]
    CreateWrapper["Create .webcam-single wrapper"]
    CreateMainIframe["createIframe(activeFeed)"]
    TrackMain["trackIframe(mainIframe)"]
    CreateSwitcher["Create .webcam-switcher"]
    
    CheckMobile{forceSingleView?}
    AddBackButton["Add 'Back to Grid' button"]
    SkipBackButton["Skip back button"]
    
    LoopFeeds["Loop filteredFeeds"]
    CreateFeedButton["Create .webcam-feed-btn<br/>for each feed"]
    MarkActive{feed.id === activeFeed.id?}
    AddActiveClass["Add .active class"]
    
    RenderSingle --> CreateWrapper
    CreateWrapper --> CreateMainIframe
    CreateMainIframe --> TrackMain
    TrackMain --> CreateSwitcher
    CreateSwitcher --> CheckMobile
    CheckMobile -->|No| AddBackButton
    CheckMobile -->|Yes| SkipBackButton
    AddBackButton --> LoopFeeds
    SkipBackButton --> LoopFeeds
    LoopFeeds --> CreateFeedButton
    CreateFeedButton --> MarkActive
    MarkActive -->|Yes| AddActiveClass
    MarkActive -->|No| LoopFeeds
```

**Sources:** [src/components/LiveWebcamsPanel.ts:504-541]()

---

## Iframe Lifecycle Management

### Embed URL Construction

The `buildEmbedUrl()` method constructs different URLs for desktop vs web:

| Runtime | URL Format | Origin Handling |
|---------|-----------|----------------|
| Desktop | `http://localhost:PORT/api/youtube-embed?videoId=...` | Sidecar proxy avoids tauri:// origin rejection [src/components/LiveWebcamsPanel.ts:252-258]() |
| Web | `https://www.youtube.com/embed/VIDEO_ID?autoplay=1&mute=1&origin=ORIGIN` | Direct YouTube embed with `enablejsapi=1` [src/components/LiveWebcamsPanel.ts:259-261]() |

**Sources:** [src/components/LiveWebcamsPanel.ts:250-261]()

### Blocked Stream Fallback UI

When an iframe fails to load (timeout expires without `yt-ready` message), the panel renders an overlay with a **Retry button** that destroys and recreates the iframe [src/components/LiveWebcamsPanel.ts:325-344]().

**Sources:** [src/components/LiveWebcamsPanel.ts:325-379]()

---

## Stream Lifecycle: Visibility and Idle Detection

### IntersectionObserver-Based Visibility

The panel uses `IntersectionObserver` to detect when it enters/exits the viewport [src/components/LiveWebcamsPanel.ts:559-573](). Streams only load when `isVisible === true`.

**Sources:** [src/components/LiveWebcamsPanel.ts:559-573]()

### Eco Mode and Idle Detection

When `alwaysOn === false` (default), the panel implements eco mode:

- **Idle timeout:** Pauses streams after inactivity (`ECO_IDLE_PAUSE_MS`) [src/components/LiveWebcamsPanel.ts:62]()
- **Activity events:** Listens for `mousedown`, `keydown`, `scroll`, `touchstart`, `mousemove` to reset the idle timer [src/components/LiveWebcamsPanel.ts:63]()
- **Behavior:** After the timeout, all iframes are destroyed to save CPU and bandwidth [src/components/LiveWebcamsPanel.ts:604-639]()

**Sources:** [src/components/LiveWebcamsPanel.ts:62-64](), [src/components/LiveWebcamsPanel.ts:575-639]()

---

## Fullscreen Support

The panel includes a fullscreen toggle button in the header (`createFullscreenButton()`). It implements a CSS-based fullscreen mode by adding `.live-news-fullscreen` to the panel element [src/components/LiveWebcamsPanel.ts:124-151]().

**Sources:** [src/components/LiveWebcamsPanel.ts:124-151]()

---

## Integration with Settings and Analytics

### Stream Quality Settings

The panel queries `getStreamQuality()` from the AI flow settings service when building embed URLs [src/components/LiveWebcamsPanel.ts:251]().

**Sources:** [src/components/LiveWebcamsPanel.ts:7](), [src/components/LiveWebcamsPanel.ts:251]()

### Analytics Tracking

The panel tracks user interactions including region filtering and webcam selection:
- `trackWebcamSelected(id, city, source)` [src/components/LiveWebcamsPanel.ts:468]()
- `trackWebcamRegionFiltered(filter)` [src/components/LiveWebcamsPanel.ts:228]()

**Sources:** [src/components/LiveWebcamsPanel.ts:6](), [src/components/LiveWebcamsPanel.ts:228](), [src/components/LiveWebcamsPanel.ts:468]()

---

## Lifecycle Methods

### destroy() Cleanup

The `destroy()` method removes all event listeners, disconnects the `IntersectionObserver`, and cleans up all active iframes and trackers [src/components/LiveWebcamsPanel.ts:647-664]().

**Sources:** [src/components/LiveWebcamsPanel.ts:647-664]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_rss-allowed-domains.js](api/_rss-allowed-domains.js)
- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/rss-proxy.js](api/rss-proxy.js)
- [api/seed-health.js](api/seed-health.js)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [public/offline.html](public/offline.html)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [scripts/shared/rss-allowed-domains.json](scripts/shared/rss-allowed-domains.json)
- [scripts/shared/source-tiers.json](scripts/shared/source-tiers.json)
- [scripts/sync-offline-translations.mjs](scripts/sync-offline-translations.mjs)
- [scripts/translate-locales.mjs](scripts/translate-locales.mjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/worldmonitor/news/v1/_feeds.ts](server/worldmonitor/news/v1/_feeds.ts)
- [shared/rss-allowed-domains.json](shared/rss-allowed-domains.json)
- [shared/source-tiers.json](shared/source-tiers.json)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/config/feeds.ts](src/config/feeds.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/i18n.ts](src/services/i18n.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)

</details>



## Purpose and Scope

The Data Layer is the backbone of World Monitor, responsible for the end-to-end lifecycle of geopolitical and financial intelligence: from raw ingestion and multi-tier caching to client-side distribution. It manages 100+ external sources through a hybrid architecture of Vercel Edge Functions, a dedicated Railway relay server, and sophisticated client-side managers.

This layer ensures that the application remains performant and resilient by implementing circuit breakers, parallel fetching strategies, and a source credibility system (tiers and propaganda risk).

For details on specific subsystems, see the child pages:
- [Data Loading & Distribution](#6.1) — Orchestration via `DataLoaderManager` [src/app/data-loader.ts:1-160]().
- [RSS Feed System](#6.2) — Proxy architecture and feed categorization [api/rss-proxy.js:11-32]().
- [Real-Time Data Streams](#6.3) — AIS maritime and WebSocket handling [scripts/ais-relay.cjs:55-76]().
- [Intelligence Data Sources](#6.4) — Military, conflict, and OREF data [api/health.js:71-116]().
- [Breaking News & Alert System](#6.5) — Threat classification and flash alerts [src/app/data-loader.ts:77]().

## Data Ingestion & Distribution Architecture

The system uses a "Pull-Push" hybrid model. Most data is pulled via the `DataLoaderManager` during the `loadAllData` sequence, while high-velocity data (AIS, OREF) is pushed via WebSockets or polling.

### Ingestion & Flow Diagram

```mermaid
graph TB
    subgraph "External Universe"
        RSS["RSS Feeds"]
        AIS_SRC["AISStream.io"]
        MIL_SRC["OpenSky / ADS-B"]
        MKT_SRC["Market APIs"]
    end

    subgraph "Edge & Relay Layer"
        BOOT["api/bootstrap.js<br/>'Fast' vs 'Slow' Tiers"]
        R_PROXY["api/rss-proxy.js<br/>Domain Allowlist"]
        RELAY["scripts/ais-relay.cjs<br/>Railway WebSocket Hub"]
    end

    subgraph "Client Data Layer"
        DLM["DataLoaderManager<br/>src/app/data-loader.ts"]
        CII["CountryInstability<br/>src/services/country-instability.ts"]
        FRESH["DataFreshness<br/>src/services/data-freshness.ts"]
    end

    subgraph "State & UI"
        STORE["AppContext / Panels"]
        MAP["Map Layers"]
    end

    RSS --> R_PROXY
    R_PROXY --> DLM
    AIS_SRC --> RELAY
    RELAY --> DLM
    MKT_SRC --> BOOT
    BOOT --> DLM
    
    DLM --> CII
    DLM --> FRESH
    DLM --> STORE
    DLM --> MAP
```

### Ingestion Patterns

| Pattern | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Bootstrap** | `api/bootstrap.js` | Hydrates the app with "Fast" and "Slow" cached data from Redis. [api/bootstrap.js:37-54]() |
| **RSS Proxy** | `api/rss-proxy.js` | Bypasses CORS and follows redirects for 150+ domains. [api/rss-proxy.js:132-173]() |
| **WebSocket Relay** | `scripts/ais-relay.cjs` | Maintains a single upstream connection to `aisstream.io` and broadcasts to clients. [scripts/ais-relay.cjs:55-65]() |
| **Health Monitoring** | `api/health.js` | Tracks staleness of 100+ data keys across bootstrap and standalone services. [api/health.js:71-144]() |

**Sources:**
- [src/app/data-loader.ts:1-160]()
- [api/bootstrap.js:1-102]()
- [api/rss-proxy.js:107-162]()
- [scripts/ais-relay.cjs:37-57]()
- [api/health.js:7-144]()

## Source Credibility & Tiering

World Monitor implements a rigorous source authority system defined in `src/config/feeds.ts`. This system influences how news is clustered and how intelligence metrics are weighted.

### Source Tiers
Sources are ranked from Tier 1 (Wire Services) to Tier 4 (Aggregators).
- **Tier 1**: Reuters, AP, Bloomberg, AFP. [src/config/feeds.ts:18-19]()
- **Specialty/Intel**: Defense One, Janes, USNI News, Bellingcat. [src/config/feeds.ts:28-31]()
- **Think Tanks**: Brookings, CSIS, RAND, Chatham House. [src/config/feeds.ts:35-85]()

### Propaganda Risk
To prevent disinformation from skewing intelligence metrics, sources are assigned a `PropagandaRisk`.
- **High Risk**: State-controlled entities like Xinhua (China), TASS (Russia), RT, or Press TV (Iran). [src/config/feeds.ts:124-135]()
- **Medium Risk**: State-affiliated but editorially diverse, such as Al Jazeera or Al Arabiya. [src/config/feeds.ts:138-139]()

**Sources:**
- [src/config/feeds.ts:11-140]()
- [server/_shared/source-tiers.ts]()

## Intelligence Aggregation: CII & Resilience

The system aggregates disparate data points (protests, military flights, internet outages) into a unified **Country Instability Index (CII)** and a **Country Resilience Index (CRI)**.

### Intelligence Flow Diagram

```mermaid
graph LR
    subgraph "Signal Ingestion"
        P["Protests"]
        M["Military"]
        O["Outages"]
        N["News"]
    end

    subgraph "Processing [src/services/country-instability.ts]"
        INGEST["ingestSignals()"]
        SCORE["calculateCII()"]
    end

    subgraph "Presentation"
        CIM["CountryIntelManager"]
        RES["Resilience Ranking"]
    end

    P --> INGEST
    M --> INGEST
    O --> INGEST
    N --> INGEST
    INGEST --> SCORE
    SCORE --> CIM
    CIM --> RES
```

- **Signal Ingestion**: The `DataLoaderManager` triggers ingestion for various domains (e.g., `ingestProtestsForCII`, `ingestMilitaryForCII`, `ingestUcdpForCII`) to update the instability model. [src/app/data-loader.ts:86]()
- **CII Calculation**: Factors in 20+ data types including GPS jamming, sanctions, and thermal escalation to produce a real-time risk score. [src/app/data-loader.ts:86-97]()
- **Resilience Index**: The app integrates a resilience ranking system to contextualize instability against a country's structural robustness. [src/app/data-loader.ts:100-101]()

**Sources:**
- [src/app/data-loader.ts:86-101]()
- [api/seed-health.js:68-78]()

## Resilience & Caching

The Data Layer prioritizes availability over freshness during network partitions or upstream failures through a multi-tier strategy.

- **Circuit Breakers**: `DataLoaderManager` tracks circuit breaker cooldown info to prevent cascading failures when upstream services are down. [src/app/data-loader.ts:103]()
- **Multi-Tier Caching**:
    1. **In-Memory**: Immediate access for active panels managed by `DataLoaderManager`.
    2. **Bootstrap Hydration**: Initial state delivered via `api/bootstrap.js` using `FAST_KEYS` and `SLOW_KEYS`. [api/bootstrap.js:40-42]()
    3. **Edge Cache (Redis)**: Shared across all users with varying TTLs (e.g., 60s for fast, 300s for slow). [api/bootstrap.js:47-54]()
- **Relay-Only Domains**: Certain domains (e.g., CNN, DefenseNews, IAEA) that consistently block Vercel edge IPs are routed exclusively through the Railway relay server. [api/rss-proxy.js:13-32]()

**Sources:**
- [api/rss-proxy.js:13-32]()
- [api/bootstrap.js:40-54]()
- [src/app/data-loader.ts:103]()
- [server/_shared/cache-keys.ts:57-58]()

---

# Page: Data Loading & Distribution

# Data Loading & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)

</details>



## Purpose & Scope

This page documents the **data loading and distribution system** that orchestrates fetching, caching, and delivering data throughout the application. The `DataLoaderManager` serves as the central coordinator, implementing parallel fetching, circuit breakers, and intelligent distribution to panels and map layers. It manages the lifecycle from initial bootstrap hydration to real-time updates and country-specific intelligence briefings.

**Sources**: [src/app/data-loader.ts:1-22](), [src/app/data-loader.ts:137-186]()

---

## System Architecture

The data layer is structured to prioritize immediate availability via bootstrap data, followed by parallel background refreshes and specialized loaders for high-frequency or heavy datasets.

Title: Data Flow and Orchestration
```mermaid
graph TB
    subgraph "Application Bootstrap"
        AppInit["App.init()"]
        Bootstrap["getHydratedData()"]
        BootstrapKeys["api/health.js<br/>130+ Redis keys"]
    end
    
    subgraph "Data Orchestration Layer"
        DataLoaderMgr["DataLoaderManager"]
        LoadAllData["loadAllData()"]
        LayerLoaders["Layer-specific loaders<br/>loadNews(), loadMarkets()<br/>loadConflictEvents(), etc."]
    end
    
    subgraph "Fetching Infrastructure"
        CircuitBreaker["CircuitBreaker.execute()"]
        PersistentCache["PersistentCache<br/>IndexedDB / Desktop File"]
        Upstream["RPC Services / Edge Functions<br/>EconomicServiceClient, etc."]
    end
    
    subgraph "Distribution Targets"
        Panels["Panel Components<br/>NewsPanel, CIIPanel, etc."]
        Map["MapContainer<br/>DeckGL / Globe"]
        GlobalState["AppContext<br/>allNews[], latestClusters[]"]
    end
    
    subgraph "Intelligence Aggregation"
        CII["Country Instability Index<br/>calculateCII()"]
        SignalAgg["SignalAggregator"]
        Postures["Theater Posture Analysis"]
    end
    
    AppInit --> Bootstrap
    Bootstrap --> BootstrapKeys
    
    AppInit --> DataLoaderMgr
    DataLoaderMgr --> LoadAllData
    LoadAllData --> LayerLoaders
    
    LayerLoaders --> CircuitBreaker
    CircuitBreaker --> PersistentCache
    CircuitBreaker --> Upstream
    
    DataLoaderMgr --> Panels
    DataLoaderMgr --> Map
    DataLoaderMgr --> GlobalState
    
    LayerLoaders --> SignalAgg
    SignalAgg --> CII
    CII --> GlobalState
    
    style DataLoaderMgr fill:none
    style CircuitBreaker fill:none
    style Bootstrap fill:none
```

**Sources**: [src/app/data-loader.ts:232-580](), [api/health.js:71-144](), [src/services/bootstrap.ts:67-116]()

---

## DataLoaderManager Class

The `DataLoaderManager` is the central orchestrator. It is an `AppModule` that maintains references to the `AppContext` and coordinates 50+ specialized loading functions.

### Core Responsibilities
- **Parallel Orchestration**: Executes `loadAllData()` which triggers phased parallel fetches for news, markets, and intelligence.
- **Layer Dispatch**: Maps map layer toggles to specific data fetches via `loadDataForLayer()`.
- **Panel Synchronization**: Uses `enqueuePanelCall()` to handle data distribution before UI components are fully mounted [src/app/data-loader.ts:3]().
- **State Hydration**: Updates `AppContext` properties (e.g., `allNews`, `latestClusters`, `latestPredictions`).

**Sources**: [src/app/data-loader.ts:137-186](), [src/app/data-loader.ts:232-580](), [src/app/pending-panel-data.ts:1-20]()

---

## Bootstrap Hydration

To eliminate network waterfalls on startup, the system uses a bootstrap mechanism. Critical data is bundled into a single response or retrieved from Redis keys defined in the health monitoring system.

### Bootstrap Key Tiers
The system tracks over 130 cache keys to ensure data freshness. These keys are defined in `BOOTSTRAP_KEYS` and monitored by the `api/health.js` endpoint [api/health.js:71-144]().

| Tier | Category | Examples |
| :--- | :--- | :--- |
| **Market** | Market Data | `marketQuotes`, `commodityQuotes`, `cryptoQuotes`, `fearGreedIndex` [api/health.js:83-135]() |
| **Intel** | Intelligence | `riskScores`, `theaterPosture`, `gdeltIntel`, `newsInsights` [api/health.js:90-105]() |
| **Climate** | Environmental | `earthquakes`, `wildfires`, `climateAnomalies`, `radiationWatch` [api/health.js:72-116]() |
| **Economic** | Macro Indicators | `fredBatch`, `consumerPricesOverview`, `bigmac`, `nationalDebt` [api/health.js:117-130]() |

**Sources**: [api/health.js:71-144](), [api/bootstrap.js:37-43](), [src/services/bootstrap.ts:12-43]()

### Client-Side Hydration
During application initialization, the system attempts to fetch tiered bundles (`fast` and `slow`) via `/api/bootstrap?tier=...&public=1` [src/services/bootstrap.ts:177-200](). Panels use `getHydratedData(key)` to instantly render from memory without waiting for individual RPC calls [src/services/bootstrap.ts:67-71]().

**Sources**: [src/services/bootstrap.ts:177-200](), [src/services/bootstrap.ts:67-71]()

---

## Circuit Breaker & Persistence

The `CircuitBreaker` pattern protects the UI from failing upstream services and provides Stale-While-Revalidate (SWR) behavior.

### Implementation Details
- **Failure Tracking**: Opens the circuit after repeated failures, preventing further requests during a cooldown period.
- **Multi-Tier Persistence**:
    1. **In-Memory**: Fast access during the current session.
    2. **Persistent Cache**: Saves to IndexedDB (web) or the native file system (desktop) [src/services/persistent-cache.ts:1-30]().
    3. **Stale Fallback**: If a network request fails, the system falls back to the most recent cached data.

Title: Circuit Breaker Logic Space
```mermaid
graph LR
    subgraph "Code Entity: CircuitBreaker"
        Execute["execute(task, fallback)"]
        RecordSuccess["recordSuccess()"]
        RecordFailure["recordFailure()"]
        Hydrate["hydratePersistentCache()"]
    end

    subgraph "States"
        Closed["State: Closed<br/>(Traffic flows)"]
        Open["State: Open<br/>(Cooldown active)"]
    end

    Execute --> Hydrate
    Hydrate -->|Cache Hit| ReturnCached["Return T from Cache"]
    Hydrate -->|Cache Miss| Network["Fetch from RPC"]
    
    Network -->|Success| RecordSuccess
    Network -->|Failure| RecordFailure
    
    RecordFailure -->|Failures > Threshold| Open
    Open -->|Time > Cooldown| Closed
```

**Sources**: [src/utils/circuit-breaker.ts:1-50](), [src/services/economic/index.ts:35-82]()

---

## Intelligence & Country Data Distribution

Data distribution for country-specific intelligence is managed by `CountryIntelManager` and the `country-instability` service.

### Data Ingestion Pipeline
Loaders in `DataLoaderManager` feed the Country Instability Index (CII) engine to calculate risk scores.

| Loader | Ingestion Function | Impacted Metric |
| :--- | :--- | :--- |
| `loadNews()` | `ingestNewsForCII()` | Information/News Activity |
| `loadConflictEvents()` | `ingestConflictsForCII()` | Conflict Score |
| `loadMilitaryFlights()` | `ingestMilitaryForCII()` | Security/Military Activity |
| `loadInternetOutages()` | `ingestOutagesForCII()` | Infrastructure Stability |

**Sources**: [src/app/data-loader.ts:86](), [src/services/country-instability.ts:1-50]()

---

## Data Loading Sequence

The `loadAllData()` method follows a strict sequence to ensure dependencies are met.

Title: loadAllData Execution Sequence
```mermaid
sequenceDiagram
    participant DLM as DataLoaderManager
    participant MKT as MarketServiceClient
    participant NEWS as NewsLoader
    participant INTEL as IntelligenceService
    participant CII as CountryInstability

    DLM->>MKT: loadMarkets() / loadCrypto()
    DLM->>NEWS: loadNews() (RSS + Clusters)
    DLM->>INTEL: loadGdeltTensions() / loadConflictEvents()
    
    Note over NEWS,INTEL: Data flows into Ingestion Maps
    
    DLM->>CII: calculateCII()
    Note right of CII: Aggregates all ingested signals
    
    DLM->>DLM: updateSearchIndex()
    DLM->>DLM: syncDataFreshnessWithLayers()
```

**Sources**: [src/app/data-loader.ts:232-580](), [src/services/data-freshness.ts:1-50]()

---

## Data Distribution Targets

| Target | Code Entity | Mechanism |
| :--- | :--- | :--- |
| **Map Layers** | `DeckGLMap` / `GlobeMap` | Direct setters via `MapContainer` facade |
| **Panels** | `Panel` Base Class | `enqueuePanelCall()` or direct `fetchData()` triggers [src/app/data-loader.ts:3]() |
| **Economic Data** | `EconomicServiceClient` | RPC calls through `premiumFetch` for signed-in users [src/services/economic/index.ts:31]() |
| **Global State** | `AppContext` | Property assignment (e.g., `ctx.allNews`, `ctx.latestClusters`) |

**Sources**: [src/app/data-loader.ts:137-186](), [src/services/economic/index.ts:12-31](), [src/app/pending-panel-data.ts:1-20]()

---

# Page: RSS Feed System

# RSS Feed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.digest-notifications](Dockerfile.digest-notifications)
- [api/_rss-allowed-domains.js](api/_rss-allowed-domains.js)
- [api/rss-proxy.js](api/rss-proxy.js)
- [public/offline.html](public/offline.html)
- [scripts/lib/brief-compose.mjs](scripts/lib/brief-compose.mjs)
- [scripts/lib/digest-opinion-track-filter.mjs](scripts/lib/digest-opinion-track-filter.mjs)
- [scripts/seed-digest-notifications.mjs](scripts/seed-digest-notifications.mjs)
- [scripts/shared/rss-allowed-domains.json](scripts/shared/rss-allowed-domains.json)
- [scripts/shared/source-tiers.json](scripts/shared/source-tiers.json)
- [scripts/sync-offline-translations.mjs](scripts/sync-offline-translations.mjs)
- [scripts/translate-locales.mjs](scripts/translate-locales.mjs)
- [server/_shared/opinion-classifier.d.ts](server/_shared/opinion-classifier.d.ts)
- [server/_shared/opinion-classifier.js](server/_shared/opinion-classifier.js)
- [server/worldmonitor/news/v1/_feeds.ts](server/worldmonitor/news/v1/_feeds.ts)
- [server/worldmonitor/news/v1/list-feed-digest.ts](server/worldmonitor/news/v1/list-feed-digest.ts)
- [shared/brief-filter.d.ts](shared/brief-filter.d.ts)
- [shared/brief-filter.js](shared/brief-filter.js)
- [shared/rss-allowed-domains.json](shared/rss-allowed-domains.json)
- [shared/source-tiers.json](shared/source-tiers.json)
- [src/config/feeds.ts](src/config/feeds.ts)
- [src/services/i18n.ts](src/services/i18n.ts)
- [tests/brief-filter.test.mjs](tests/brief-filter.test.mjs)
- [tests/brief-from-digest-stories.test.mjs](tests/brief-from-digest-stories.test.mjs)
- [tests/digest-buildDigest-feelgood-filter.test.mjs](tests/digest-buildDigest-feelgood-filter.test.mjs)
- [tests/digest-buildDigest-opinion-filter.test.mjs](tests/digest-buildDigest-opinion-filter.test.mjs)
- [tests/digest-cache-key-sensitivity.test.mjs](tests/digest-cache-key-sensitivity.test.mjs)
- [tests/news-rss-description-extract.test.mts](tests/news-rss-description-extract.test.mts)
- [tests/news-story-track-description-persistence.test.mts](tests/news-story-track-description-persistence.test.mts)
- [tests/opinion-classifier.test.mjs](tests/opinion-classifier.test.mjs)

</details>



## Purpose and Scope

The RSS Feed System is a multi-tier aggregation and proxy architecture designed to provide high-availability news data while circumventing IP-based blocking and ensuring content security. It handles feed categorization (tiers, types), propaganda risk assessment, and provides a dual-path fetch mechanism (Direct Vercel Edge vs. Railway Relay) alongside a high-performance pre-aggregated Digest API and notification system.

For real-time streaming data (AIS, Telegram, OREF), see [6.3](). For breaking news detection, see [6.5](). For client-side clustering, see [7.1]().

---

## Architecture Overview

### System Components and Data Flow

The system bridges the "Natural Language Space" of news sources to the "Code Entity Space" through a configuration-driven pipeline.

```mermaid
graph TB
    subgraph "Client (Browser/Desktop)"
        App["App.ts<br/>rssProxyUrl()"]
        NewsPanel["NewsPanel.ts<br/>UI Consumer"]
        RSSService["services/rss.ts<br/>fetchFeed()"]
    end
    
    subgraph "Vercel Edge (api/)"
        RSSProxy["rss-proxy.js<br/>Handler"]
        DigestAPI["list-feed-digest.ts<br/>Server-side Aggregator"]
        Allowlist["_rss-allowed-domains.js<br/>RSS_ALLOWED_DOMAINS"]
        RelayOnly["RELAY_ONLY_DOMAINS<br/>32 high-risk domains"]
    end
    
    subgraph "Railway Relay (Backend)"
        RelayServer["ais-relay.cjs<br/>/rss endpoint"]
        RelayAuth["RELAY_SHARED_SECRET<br/>Header Validation"]
        DigestCron["seed-digest-notifications.mjs<br/>Cron Dispatcher"]
    end
    
    subgraph "External Sources"
        Direct["Direct RSS<br/>(BBC, NPR, etc.)"]
        Blocked["Blocked Sources<br/>(CNN, UN, CISA)"]
    end

    RSSService -->|GET /api/rss-proxy| RSSProxy
    NewsPanel -->|RPC ListFeedDigest| DigestAPI
    DigestAPI -->|fetch| RSSProxy
    RSSProxy -->|Check| Allowlist
    RSSProxy -->|If RelayOnly| RelayServer
    RSSProxy -->|Else| Direct
    RelayServer -->|Fallback/RelayOnly| Blocked
    RelayServer -->|Fallback| Direct
    
    DigestCron -->|Accumulate| DigestAPI
    NewsPanel -.->|Uses Config| FeedsConfig["src/config/feeds.ts"]
```

**Sources:** [api/rss-proxy.js:9-32](), [server/worldmonitor/news/v1/list-feed-digest.ts:1-35](), [src/config/feeds.ts:1-13](), [scripts/seed-digest-notifications.mjs:1-13]()

---

## RSS Proxy Implementation

### Dual-Path Fetch Strategy

The `api/rss-proxy.js` handler implements a fallback chain to handle domains that block Vercel's Edge IP ranges.

1.  **Direct Fetch**: Attempted via `fetchDirect()` using a standard browser `User-Agent` and handling up to 3 redirects [api/rss-proxy.js:34-40](), [api/rss-proxy.js:147-173]().
2.  **Railway Relay**: Attempted via `fetchViaRailway()` if direct fetch fails or if the domain is explicitly listed in `RELAY_ONLY_DOMAINS` [api/rss-proxy.js:50-60](), [api/rss-proxy.js:178-182]().

```mermaid
flowchart TD
    Start["Request for feedUrl"] --> Auth["validateApiKey()"]
    Auth --> RL["checkRateLimit()"]
    RL --> Allowed{"isAllowedDomain()?"}
    Allowed -- No --> R403["403 Forbidden"]
    Allowed -- Yes --> RelayOnly{"In RELAY_ONLY_DOMAINS?"}
    
    RelayOnly -- Yes --> ViaRelay["fetchViaRailway()"]
    RelayOnly -- No --> ViaDirect["fetchDirect()"]
    
    ViaDirect -- Success --> Cache["Set Cache-Control"]
    ViaDirect -- Fail/Non-2xx --> ViaRelay
    
    ViaRelay -- Success --> Cache
    ViaRelay -- Fail --> R502["502 Bad Gateway"]
    
    Cache --> Finish["Return Response.text()"]
```

**Sources:** [api/rss-proxy.js:90-201](), [api/rss-proxy.js:178-199]()

### Domain Security and Normalization

To prevent the proxy from being used for arbitrary SSRF, it uses a strict allowlist defined in `shared/rss-allowed-domains.json` and mirrored in `api/_rss-allowed-domains.js`.

*   **Normalization**: The `isAllowedDomain` function (imported into the proxy) ensures consistent matching across apex and `www` subdomains [api/rss-proxy.js:5](), [api/rss-proxy.js:135-139]().
*   **Redirect Protection**: If a fetch results in a 3xx redirect, the proxy manually validates the `Location` header using `assertAllowedRedirect` before following [api/rss-proxy.js:80-88](), [api/rss-proxy.js:170]().

**Sources:** [api/rss-proxy.js:5-6](), [shared/rss-allowed-domains.json:1-300](), [api/_rss-allowed-domains.js:1-300]()

### RELAY_ONLY_DOMAINS

Certain domains consistently block Vercel's IP ranges. These are hardcoded to skip the direct fetch attempt to save execution time and avoid timeouts:

| Domain | Reason |
| :--- | :--- |
| `rss.cnn.com` | Aggressive Cloud IP blocking [api/rss-proxy.js:14]() |
| `www.cisa.gov` | US Gov firewall restrictions [api/rss-proxy.js:18]() |
| `news.un.org` | UN firewall [api/rss-proxy.js:17]() |
| `kyivindependent.com` | DDoS protection filters [api/rss-proxy.js:26]() |
| `www.who.int` | Institutional firewall [api/rss-proxy.js:20]() |
| `www.atlanticcouncil.org`| Known Edge blocking [api/rss-proxy.js:31]() |

**Sources:** [api/rss-proxy.js:11-32]()

---

## Feed Categorization System

### Source Tiering (Authoritativeness)

The system uses `SOURCE_TIERS` to prioritize news items in the UI and clustering algorithms.

| Tier | Category | Examples |
| :--- | :--- | :--- |
| **1** | Wire Services / Official | Reuters, AP News, AFP, Bloomberg, White House [src/config/feeds.ts:18-22]() |
| **2** | Major Global Outlets | BBC World, Guardian, Al Jazeera, CNBC [src/config/feeds.ts:41-43]() |
| **3** | Specialty / Intel | Defense One, Janes, Bellingcat, Foreign Policy [src/config/feeds.ts:28-32]() |
| **4** | Tech / Niche | Hacker News, Ars Technica, The Verge [src/config/feeds.ts:69-70]() |

**Sources:** [src/config/feeds.ts:11-105](), [server/worldmonitor/news/v1/list-feed-digest.ts:24]()

### Propaganda Risk and State Affiliation

The `SOURCE_PROPAGANDA_RISK` object tracks the risk profile of various sources, specifically identifying state-affiliated media.

| Source | Risk | State Affiliation | Note |
| :--- | :--- | :--- | :--- |
| `Xinhua` | High | China | Official CCP news agency [src/config/feeds.ts:126]() |
| `TASS` | High | Russia | Russian state news agency [src/config/feeds.ts:127]() |
| `Al Jazeera` | Medium | Qatar | State-funded, independent editorial [src/config/feeds.ts:138]() |
| `Al Arabiya` | Medium | Saudi Arabia | Reflects Gulf perspective [src/config/feeds.ts:139]() |
| `Reuters` | Low | None | Independent journalism [src/config/feeds.ts:108-109]() |

**Sources:** [src/config/feeds.ts:111-140]()

---

## Digest API and Notification System

### Importance Scoring
The `ListFeedDigest` service computes an `importanceScore` (0-100) based on weighted components:
*   **Severity (55%)**: Primary signal from `ThreatLevel` [server/worldmonitor/news/v1/list-feed-digest.ts:142]().
*   **Source Tier (20%)**: Boost based on authoritativeness [server/worldmonitor/news/v1/list-feed-digest.ts:143]().
*   **Corroboration (15%)**: Validation by independent sources [server/worldmonitor/news/v1/list-feed-digest.ts:144]().
*   **Recency (10%)**: Minor tiebreaker for fresh items [server/worldmonitor/news/v1/list-feed-digest.ts:145]().

**Sources:** [server/worldmonitor/news/v1/list-feed-digest.ts:141-146]()

### Implementation Details
*   **Freshness Floor**: Items older than 96 hours are dropped (`NEWS_MAX_AGE_HOURS`) [server/worldmonitor/news/v1/list-feed-digest.ts:53-76]().
*   **Opinion Filtering**: RETROSPECTIVE or OPINION items are detected and excluded from digests using `isOpinion` flags [tests/news-story-track-description-persistence.test.mts:72-113]().
*   **Notification Cron**: `seed-digest-notifications.mjs` runs every 30 minutes on Railway to batch stories and dispatch to Telegram, Slack, and Email [scripts/seed-digest-notifications.mjs:1-13]().

**Sources:** [server/worldmonitor/news/v1/list-feed-digest.ts:53-76](), [scripts/seed-digest-notifications.mjs:110-160](), [tests/news-story-track-description-persistence.test.mts:72-113]()

---

## Caching and Performance

### Cache-Control Strategy

The proxy returns specific headers based on the success and source of the feed.

| Scenario | `cdnTtl` (s-maxage) | `browserTtl` (max-age) | `swr` |
| :--- | :--- | :--- | :--- |
| **Success (Normal)** | 900 (15m) | 180 (3m) | 1800 (30m) |
| **Success (RelayOnly)** | 3600 (1h) | 600 (10m) | 7200 (2h) |
| **Failure** | 60 (1m) | 15 (15s) | 120 (2m) |

**Sources:** [api/rss-proxy.js:203-215]()

### Variant-Specific Feeds
Feeds are grouped by variants (`full`, `tech`, `finance`, `happy`, `commodity`) to tailor the dashboard experience. The `VARIANT_FEEDS` map defines these categories [server/worldmonitor/news/v1/_feeds.ts:18-115]().

**Sources:** [server/worldmonitor/news/v1/_feeds.ts:18-115]()

---

# Page: Real-Time Data Streams

# Real-Time Data Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_github-release.js](api/_github-release.js)
- [api/_json-response.js](api/_json-response.js)
- [api/_relay.js](api/_relay.js)
- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/download.js](api/download.js)
- [api/fwdstart.js](api/fwdstart.js)
- [api/geo.js](api/geo.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/opensky.js](api/opensky.js)
- [api/oref-alerts.js](api/oref-alerts.js)
- [api/polymarket.js](api/polymarket.js)
- [api/seed-health.js](api/seed-health.js)
- [api/telegram-feed.js](api/telegram-feed.js)
- [api/version.js](api/version.js)
- [api/youtube/live.js](api/youtube/live.js)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/_shared/relay.ts](server/_shared/relay.ts)
- [server/worldmonitor/intelligence/v1/_relay.ts](server/worldmonitor/intelligence/v1/_relay.ts)
- [server/worldmonitor/maritime/v1/get-vessel-snapshot.ts](server/worldmonitor/maritime/v1/get-vessel-snapshot.ts)
- [server/worldmonitor/military/v1/list-military-flights.ts](server/worldmonitor/military/v1/list-military-flights.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/relay-helper.test.mjs](tests/relay-helper.test.mjs)
- [tests/shared-relay.test.mjs](tests/shared-relay.test.mjs)

</details>



## Purpose and Scope

This document covers the real-time data streaming infrastructure, focusing on **AIS maritime vessel tracking**, **Telegram OSINT channel ingestion**, **OREF siren alerts**, and the **backpressure queue management** system. The Railway relay server (`ais-relay.cjs`) acts as a WebSocket hub and long-running poller, aggregating multiple real-time data sources and serving them via HTTP snapshots to the frontend application.

For RSS feed proxying and general data loading patterns, see [6.2 RSS Feed System](). For intelligence data sources beyond real-time streams, see [6.4 Intelligence Data Sources]().

---

## System Architecture Overview

The real-time streaming system operates as a **hub-and-spoke model** where the Railway relay server maintains persistent connections to upstream sources and serves aggregated snapshots to clients.

### Relay Server Architecture

The `ais-relay.cjs` script is the core of the real-time pipeline, managing upstream WebSocket connections, HTTP polling loops, and a local vessel registry.

Title: Relay Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "Upstream Sources"
        AISStream["aisstream.io<br/>WebSocket"]
        TelegramAPI["Telegram MTProto<br/>26 OSINT Channels"]
        OREFServer["oref.org.il<br/>HTTP/1.1 + Proxy"]
        OpenSky["OpenSky Network<br/>Aviation Data"]
    end
    
    subgraph "Railway Relay [scripts/ais-relay.cjs]"
        WSClient["WebSocket Client<br/>upstreamSocket"]
        TelegramPoller["Telegram Poller<br/>pollTelegramOnce()"]
        OREFPoller["OREF Poller<br/>orefFetchAlerts()"]
        OpenSkyProxy["OpenSky Proxy<br/>Residential Exit"]
        
        UpstreamQueue["upstreamQueue[]<br/>Backpressure Buffer"]
        VesselRegistry["vesselRegistry Map"]
        TelegramState["telegramState.items[]"]
        OREFState["orefState.history[]"]
        
        HTTPServer["HTTP Server<br/>PORT 3004"]
    end
    
    subgraph "Caching Layer"
        Redis["Upstash Redis<br/>UPSTASH_REDIS_REST_URL"]
    end
    
    subgraph "Client Layer [src/app/data-loader.ts]"
        DataLoader["DataLoaderManager<br/>fetchAisSignals()"]
        Bootstrap["Bootstrap Pipeline<br/>api/bootstrap.js"]
    end
    
    AISStream -->|"WSS connect"| WSClient
    TelegramAPI -->|"MTProto poll"| TelegramPoller
    OREFServer -->|"curl via proxy"| OREFPoller
    OpenSky -->|"HTTP Proxy"| OpenSkyProxy
    
    WSClient --> UpstreamQueue
    UpstreamQueue --> VesselRegistry
    TelegramPoller --> TelegramState
    OREFPoller --> OREFState
    
    VesselRegistry --> HTTPServer
    TelegramState --> HTTPServer
    OREFState --> HTTPServer
    
    HTTPServer -->|"/ais/snapshot"| DataLoader
    HTTPServer -->|"/telegram/feed"| TelegramPoller
    
    Redis -->|"bootstrap fetch"| Bootstrap
```

**Sources:**
- [scripts/ais-relay.cjs:55-58]() (AIS and Port configuration)
- [scripts/ais-relay.cjs:111-122]() (Proxy and OREF URLs)
- [src/app/data-loader.ts:40-41]() (Frontend AIS data fetching)

---

## AIS Maritime Streaming

### WebSocket Connection

The relay maintains a persistent WebSocket connection to `aisstream.io` for real-time vessel position updates.

**Key Configuration:**

| Constant | Value | Source |
|----------|-------|--------|
| `AISSTREAM_URL` | `wss://stream.aisstream.io/v0/stream` | [scripts/ais-relay.cjs:55]() |
| `MAX_WS_CLIENTS` | 10 | [scripts/ais-relay.cjs:65]() |
| `MAX_VESSELS` | 20,000 (default) | [scripts/ais-relay.cjs:82]() |

**Sources:**
- [scripts/ais-relay.cjs:55-82]() (AIS configuration constants)

### Vessel Registry and Memory Management

The `vesselRegistry` Map stores vessel state with automatic cleanup based on memory thresholds.

Title: Vessel State Lifecycle [scripts/ais-relay.cjs]
```mermaid
graph LR
    AISMessage["AIS Message<br/>normalizeAisMessage()"]
    VesselRegistry["vesselRegistry<br/>Map&lt;mmsi, VesselState&gt;"]
    
    AISMessage --> VesselRegistry
    
    MemoryCheck["Memory Check<br/>MEMORY_CLEANUP_THRESHOLD_GB"]
    
    MemoryCheck -->|"Threshold: 2.0GB"| VesselRegistry
```

**Cleanup Thresholds:**

```javascript
// scripts/ais-relay.cjs:85-88
const MEMORY_CLEANUP_THRESHOLD_GB = (() => {
  const n = Number(process.env.RELAY_MEMORY_CLEANUP_GB);
  return Number.isFinite(n) && n > 0 ? n : 2.0;
})();
```

**Sources:**
- [scripts/ais-relay.cjs:85-88]() (Memory cleanup logic)

---

## OREF Siren Alerts

The relay polls **Israel Home Front Command (OREF)** siren alerts via an HTTP CONNECT tunnel through a residential proxy (Israel exit node) to bypass geographic protection.

### Persistence and Recovery

The system uses Redis for shared state tracking and provides Hebrew-to-English translation for city names and threat types.

**Sources:**
- [scripts/ais-relay.cjs:117-122]() (OREF URLs and intervals)
- [scripts/ais-relay.cjs:127-134]() (Translation dictionary loading)

---

## Queue Management & Backpressure

The `upstreamQueue` implements a **two-level backpressure system** to prevent memory exhaustion during AIS message spikes.

### Queue Configuration

```javascript
// scripts/ais-relay.cjs:66-76
const UPSTREAM_QUEUE_HIGH_WATER = Math.max(500, Number(process.env.AIS_UPSTREAM_QUEUE_HIGH_WATER || 4000));
const UPSTREAM_QUEUE_LOW_WATER = Math.max(100, Math.min(UPSTREAM_QUEUE_HIGH_WATER - 1, Number(process.env.AIS_UPSTREAM_QUEUE_LOW_WATER || 1000)));
const UPSTREAM_QUEUE_HARD_CAP = Math.max(UPSTREAM_QUEUE_HIGH_WATER + 1, Number(process.env.AIS_UPSTREAM_QUEUE_HARD_CAP || 8000));
const UPSTREAM_DRAIN_BATCH = Math.max(1, Number(process.env.AIS_UPSTREAM_DRAIN_BATCH || 250));
const UPSTREAM_DRAIN_BUDGET_MS = Math.max(2, Number(process.env.AIS_UPSTREAM_DRAIN_BUDGET_MS || 20));
```

### Backpressure Flow

Title: AIS Upstream Backpressure [scripts/ais-relay.cjs]
```mermaid
stateDiagram-v2
    [*] --> Flowing
    
    Flowing: "upstreamQueue.length < HIGH_WATER"
    Flowing: "upstreamPaused = false"
    
    Paused: "upstreamQueue.length >= HIGH_WATER"
    Paused: "upstreamPaused = true"
    
    Dropping: "upstreamQueue.length >= HARD_CAP"
    
    Flowing --> Paused: "Threshold Reached"
    Paused --> Flowing: "Drain to LOW_WATER"
    Paused --> Dropping: "Hard Cap Hit"
    Dropping --> Paused: "Queue Reduced"
```

**Sources:**
- [scripts/ais-relay.cjs:66-76]() (Queue watermarks and batching)

---

## Real-Time Integration & Hydration

Real-time data is integrated into the application via a multi-tier hydration strategy. Fast-changing data is prioritized in the `fast` bootstrap tier.

### Bootstrap Tiering

The `api/bootstrap.js` endpoint serves shared production seed bundles. Real-time data like `weatherAlerts` or `marketQuotes` ride in specific tiers to optimize initial load time.

| Tier | Refresh Rate | Cache Policy | Source |
|------|--------------|--------------|--------|
| **Fast** | 60s | `s-maxage=600` | [api/bootstrap.js:49-53]() |
| **Slow** | 300s | `s-maxage=7200` | [api/bootstrap.js:48-52]() |

**Key Bootstrap Keys:**
- `weatherAlerts`: `weather:alerts:v1` [api/health.js:102]()
- `marketQuotes`: `market:stocks-bootstrap:v1` [api/health.js:83]()
- `ucdpEvents`: `conflict:ucdp-events:v1` [api/health.js:100]()

**Sources:**
- [api/bootstrap.js:47-54]() (Tier cache headers)
- [api/health.js:71-110]() (Bootstrap key registry)
- [src/services/bootstrap.ts:67-71]() (Frontend hydration cache)

---

## Monitoring & Freshness

The health monitoring system tracks real-time stream freshness via **seed-meta keys** in Redis, alerting when data ingestion stales.

### Freshness Thresholds

| Data Domain | Interval (min) | Source |
|-------------|----------------|--------|
| `military:flights` | 8 | [api/seed-health.js:76]() |
| `prediction:markets` | 8 | [api/seed-health.js:84]() |
| `seismology:earthquakes` | 15 | [api/seed-health.js:22]() |
| `weather:alerts` | 15 | [api/seed-health.js:72]() |

**Sources:**
- [api/seed-health.js:19-85]() (Seed domain interval configuration)
- [api/health.js:18-48]() (Health verdict snapshot logic)

---

# Page: Intelligence Data Sources

# Intelligence Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_conflict-gdelt-bulk.mjs](scripts/_conflict-gdelt-bulk.mjs)
- [scripts/_ucdp-dashboard.mjs](scripts/_ucdp-dashboard.mjs)
- [scripts/enforce-safe-html.mjs](scripts/enforce-safe-html.mjs)
- [scripts/generate-oref-locations.mjs](scripts/generate-oref-locations.mjs)
- [scripts/natural/western-pacific-cyclones.mjs](scripts/natural/western-pacific-cyclones.mjs)
- [scripts/safe-html-baseline.json](scripts/safe-html-baseline.json)
- [scripts/seed-conflict-intel.mjs](scripts/seed-conflict-intel.mjs)
- [scripts/seed-iran-events.mjs](scripts/seed-iran-events.mjs)
- [scripts/seed-ucdp-events.mjs](scripts/seed-ucdp-events.mjs)
- [src/app/refresh-scheduler.ts](src/app/refresh-scheduler.ts)
- [src/components/ChokepointStripPanel.ts](src/components/ChokepointStripPanel.ts)
- [src/components/ClimateNewsPanel.ts](src/components/ClimateNewsPanel.ts)
- [src/components/OrefSirensPanel.ts](src/components/OrefSirensPanel.ts)
- [src/components/ProBanner.ts](src/components/ProBanner.ts)
- [src/components/SanctionsPressurePanel.ts](src/components/SanctionsPressurePanel.ts)
- [src/config/military.ts](src/config/military.ts)
- [src/services/conflict/index.ts](src/services/conflict/index.ts)
- [src/services/conflict/ucdp-classify.ts](src/services/conflict/ucdp-classify.ts)
- [src/services/conflict/ucdp-dedupe.ts](src/services/conflict/ucdp-dedupe.ts)
- [src/services/military-flights.ts](src/services/military-flights.ts)
- [src/services/military-vessels.ts](src/services/military-vessels.ts)
- [src/services/oref-alerts.ts](src/services/oref-alerts.ts)
- [src/services/oref-locations.ts](src/services/oref-locations.ts)
- [src/services/sanctions-pressure.ts](src/services/sanctions-pressure.ts)
- [src/services/wingbits.ts](src/services/wingbits.ts)
- [src/utils/sanitize.ts](src/utils/sanitize.ts)
- [tests/acled-resolution-feed-seed.test.mjs](tests/acled-resolution-feed-seed.test.mjs)
- [tests/conflict-gdelt-bulk.test.mjs](tests/conflict-gdelt-bulk.test.mjs)
- [tests/conflict-gdelt.test.mjs](tests/conflict-gdelt.test.mjs)
- [tests/conflict-ucdp-date-window.test.mts](tests/conflict-ucdp-date-window.test.mts)
- [tests/flush-stale-refreshes.test.mjs](tests/flush-stale-refreshes.test.mjs)
- [tests/health-classify.test.mjs](tests/health-classify.test.mjs)
- [tests/military-classification.test.mjs](tests/military-classification.test.mjs)
- [tests/oref-breaking.test.mjs](tests/oref-breaking.test.mjs)
- [tests/oref-locations.test.mjs](tests/oref-locations.test.mjs)
- [tests/safe-html-guard.test.mjs](tests/safe-html-guard.test.mjs)
- [tests/sanitize-safe-html.test.mts](tests/sanitize-safe-html.test.mts)
- [tests/seed-conflict-intel-no-source-exit0.test.mjs](tests/seed-conflict-intel-no-source-exit0.test.mjs)
- [tests/seed-fetch-deadline-budget-invariants.test.mjs](tests/seed-fetch-deadline-budget-invariants.test.mjs)
- [tests/seed-ttl-outlives-health-staleness.test.mjs](tests/seed-ttl-outlives-health-staleness.test.mjs)
- [tests/seed-utils-envelope-reads.test.mjs](tests/seed-utils-envelope-reads.test.mjs)
- [tests/smart-poll-loop.test.mjs](tests/smart-poll-loop.test.mjs)
- [tests/western-pacific-cyclones.test.mjs](tests/western-pacific-cyclones.test.mjs)

</details>



This page documents the ingestion, classification, and distribution of specialized intelligence data including military movements (flights and vessels), conflict events (ACLED, UCDP), civil defense alerts (OREF), and curated OSINT indicators. These sources provide the raw signals for theater posture analysis, risk scoring, and real-time map visualizations.

---

## Military Flight Data

The military flight pipeline ingests ADS-B state vectors, classifies them against known military patterns, and enriches them with airframe-specific metadata.

### Data Acquisition Paths

There are two primary modes of acquisition depending on the runtime environment:

| Mode | Source | Implementation | Purpose |
|---|---|---|---|
| **Web (Relay)** | `MilitaryServiceClient` | `fetchViaProto()` | High-performance, pre-processed global military feed via Protobuf RPC [src/services/military-flights.ts:159-181](). |
| **Desktop (Direct)** | OpenSky Network API | `toApiUrl('/api/opensky')` | Direct regional queries via the Railway relay proxy for lower latency [src/services/military-flights.ts:63-68](). |

The system uses a `createCircuitBreaker` named "Military Flight Tracking" with a 3-failure threshold and a 5-minute cooldown [src/services/military-flights.ts:100-113](). It also maintains a `flightHistory` map to render aircraft trails (up to 20 points) [src/services/military-flights.ts:76-77]().

### Classification Decision Tree

Every aircraft is processed through `mapProtoFlight` to assign an operator and type based on callsigns, hex codes, and registration [src/services/military-flights.ts:115-157]().

```mermaid
graph TD
    subgraph "Code Entity Space [src/config/military.ts]"
        Input["ADS-B State (icao24, callsign)"]
        CS["identifyByCallsign()"]
        HEX["isKnownMilitaryHex()"]
        TYPE["identifyByAircraftType()"]
    end
    
    subgraph "Natural Language Space"
        High["Confidence: High (Regex Match)"]
        Med["Confidence: Medium (Hex Range)"]
        Low["Confidence: Low (Type Match)"]
        Unk["Confidence: Low (Unknown)"]
    end

    Input --> CS
    CS -->|"Matched"| High
    CS -->|"No Match"| HEX
    HEX -->|"Matched"| Med
    HEX -->|"No Match"| TYPE
    TYPE -->|"Matched"| Low
    TYPE -->|"No Match"| Unk
```

**Key Code Entities:**
- `US_MILITARY_CALLSIGNS`: Regex patterns for USAF, USN, USMC, and Army (e.g., `^RCH` for Reach, `^SNTRY` for AWACS) [src/config/military.ts:15-92]().
- `NATO_ALLIED_CALLSIGNS`: Patterns for RAF, French AF, IAF, etc. [src/config/military.ts:95-152]().
- `MILITARY_HEX_RANGES`: 24-bit ICAO address blocks assigned to global militaries [src/config/military.ts:313-392]().

### Wingbits Enrichment
The `WingbitsAircraftDetails` service provides deep metadata (serial number, owner, built year) via the `MilitaryServiceClient` [src/services/wingbits.ts:5-15](). It uses a `localCache` with a 1-hour TTL (max 2000 entries) to minimize RPC overhead [src/services/wingbits.ts:55-57]().

Sources: [src/services/military-flights.ts:100-181](), [src/config/military.ts:15-392](), [src/services/wingbits.ts:5-57]()

---

## Maritime Intelligence (AIS)

Military vessel tracking combines live AIS (Automatic Identification System) streams with static naval fleet reports.

### Ingestion & Tracking
- **Stream**: Real-time position data is received via `registerAisCallback` [src/services/military-vessels.ts:10-15]().
- **History**: Maintains `vesselHistory` with up to 30 positions per ship [src/services/military-vessels.ts:23-24]().
- **Staleness**: Vessels are considered stale after 1 hour (`VESSEL_STALE_TIME`) [src/services/military-vessels.ts:26]().

### Identification Logic
Vessels are identified as military if they meet any of the following criteria [src/services/military-vessels.ts:86-170]():
1. **MMSI Prefix**: `analyzeMmsi` matches known military Maritime Identification Digit (MID) blocks [src/services/military-vessels.ts:92-155]().
2. **Known Names**: Matches the `KNOWN_NAVAL_VESSELS` list (e.g., "USS Gerald R. Ford", "Liaoning") [src/config/military.ts:422-467]().
3. **USNI Merge**: The `fetchUSNIFleetReport` service associates generic AIS targets with specific carrier strike groups [src/services/military-vessels.ts:16]().

Sources: [src/services/military-vessels.ts:10-170](), [src/config/military.ts:422-467]()

---

## Conflict & Humanitarian Data

The `ConflictServiceClient` aggregates data from ACLED (Armed Conflict Location & Event Data Project) and UCDP (Uppsala Conflict Data Program) [src/services/conflict/index.ts:1-15]().

### Conflict Data Flow

```mermaid
flowchart LR
    subgraph "Upstream Providers"
        ACLED_API["ACLED API"]
        UCDP_API["UCDP API"]
        HAPI_API["HDX HAPI"]
    end

    subgraph "ConflictServiceClient [src/services/conflict/index.ts]"
        Client["ConflictServiceClient"]
        ABreaker["acledBreaker"]
        UBreaker["ucdpBreaker"]
        Adapter["toConflictEvent()"]
    end

    ACLED_API --> Client
    UCDP_API --> Client
    HAPI_API --> Client
    Client --> ABreaker & UBreaker
    ABreaker --> Adapter
    Adapter --> Output["ConflictData Object"]
```

### Seeding & Resolution
Conflict data is seeded to Redis using `scripts/seed-conflict-intel.mjs`. 
- **ACLED**: Fetches events for the last 30 days for display and 60 days for forecast resolution [scripts/seed-conflict-intel.mjs:41-44]().
- **UCDP**: Seeds a 1-year trailing window of GED (Georeferenced Event Dataset) events [scripts/seed-ucdp-events.mjs:24]().
- **Resolution**: Long-window keys like `conflict:acled-resolution:v1` are used for forecast scoring rather than map display [tests/acled-resolution-feed-seed.test.mjs:25-33]().

Sources: [src/services/conflict/index.ts:1-15](), [scripts/seed-conflict-intel.mjs:41-44](), [scripts/seed-ucdp-events.mjs:24](), [tests/acled-resolution-feed-seed.test.mjs:25-33]()

---

## Regional Intelligence: Iran & OREF

### Iran Events Pipeline
A specialized scraper and seeding script tracks regional tensions. It uses `LOCATION_COORDS` for sensitive sites including Parchin, Bandar Abbas, and various IRGC facilities [scripts/seed-iran-events.mjs:22-148](). This domain is currently subject to "sunset" logic but can be reactivated via `IRAN_EVENTS_ENABLED` [scripts/seed-iran-events.mjs:10-17]().

### OREF (Israel Civil Defense)
The application polls OREF alerts via `startSmartPollLoop` [src/services/oref-alerts.ts:38]().
- **Translation**: Since OREF broadcasts in Hebrew, the system uses `staticTranslate` for common terms (e.g., "ירי רקטות" → "Rocket fire") and `translateText` for LLM-based field translation [src/services/oref-alerts.ts:68-103, 135-160]().
- **Locations**: A specialized `locationTranslator` maps Hebrew city names to English coordinates [src/services/oref-alerts.ts:41-51]().

Sources: [scripts/seed-iran-events.mjs:10-148](), [src/services/oref-alerts.ts:38-160]()

---

## Health & Staleness Monitoring

The `api/health.js` service classifies data sources into `HEALTHY`, `WARNING`, `DEGRADED`, or `UNHEALTHY` based on `maxStaleMin` thresholds [tests/health-classify.test.mjs:47-54]().

| Key | Max Staleness (Min) | Source |
|---|---|---|
| `acledIntel` | 38 | `conflict:acled:v1` [tests/acled-resolution-feed-seed.test.mjs:77]() |
| `earthquakes` | 30 | `seed-meta:seismology` [tests/health-classify.test.mjs:82]() |
| `socialVelocity` | 540 | `seed-meta:intelligence:social-reddit` [tests/health-classify.test.mjs:132]() |

Sources: [tests/health-classify.test.mjs:47-132](), [tests/acled-resolution-feed-seed.test.mjs:77]()

---

# Page: Breaking News & Alert System

# Breaking News & Alert System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [Dockerfile.relay](Dockerfile.relay)
- [docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md](docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md)
- [docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md](docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md)
- [docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md](docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md)
- [scripts/_country-stock-index.mjs](scripts/_country-stock-index.mjs)
- [scripts/jsconfig.json](scripts/jsconfig.json)
- [scripts/lib/watchlist-story-scan.mjs](scripts/lib/watchlist-story-scan.mjs)
- [scripts/regional-snapshot/_helpers.mjs](scripts/regional-snapshot/_helpers.mjs)
- [scripts/regional-snapshot/actor-scoring.mjs](scripts/regional-snapshot/actor-scoring.mjs)
- [scripts/regional-snapshot/alert-emitter.mjs](scripts/regional-snapshot/alert-emitter.mjs)
- [scripts/regional-snapshot/balance-vector.mjs](scripts/regional-snapshot/balance-vector.mjs)
- [scripts/regional-snapshot/diff-snapshot.mjs](scripts/regional-snapshot/diff-snapshot.mjs)
- [scripts/regional-snapshot/evidence-collector.mjs](scripts/regional-snapshot/evidence-collector.mjs)
- [scripts/regional-snapshot/persist-snapshot.mjs](scripts/regional-snapshot/persist-snapshot.mjs)
- [scripts/regional-snapshot/regime-derivation.mjs](scripts/regional-snapshot/regime-derivation.mjs)
- [scripts/regional-snapshot/scenario-builder.mjs](scripts/regional-snapshot/scenario-builder.mjs)
- [scripts/regional-snapshot/trigger-evaluator.mjs](scripts/regional-snapshot/trigger-evaluator.mjs)
- [scripts/seed-cross-source-signals.mjs](scripts/seed-cross-source-signals.mjs)
- [scripts/seed-regional-snapshots.mjs](scripts/seed-regional-snapshots.mjs)
- [scripts/shared/closed-market-equity-maintenance.cjs](scripts/shared/closed-market-equity-maintenance.cjs)
- [scripts/shared/country-name-to-iso2.cjs](scripts/shared/country-name-to-iso2.cjs)
- [scripts/shared/geography.js](scripts/shared/geography.js)
- [scripts/shared/notification-dedup.cjs](scripts/shared/notification-dedup.cjs)
- [scripts/shared/package.json](scripts/shared/package.json)
- [server/worldmonitor/market/v1/get-country-stock-index.ts](server/worldmonitor/market/v1/get-country-stock-index.ts)
- [shared/country-name-to-iso2.cjs](shared/country-name-to-iso2.cjs)
- [shared/geography.d.ts](shared/geography.d.ts)
- [shared/geography.js](shared/geography.js)
- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/CrossSourceSignalsPanel.ts](src/components/CrossSourceSignalsPanel.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/breaking-news-alerts.ts](src/services/breaking-news-alerts.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/notifications-settings.ts](src/services/notifications-settings.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [tests/china-country-stock-index-seed.test.mjs](tests/china-country-stock-index-seed.test.mjs)
- [tests/closed-market-equity-maintenance.test.mjs](tests/closed-market-equity-maintenance.test.mjs)
- [tests/country-stock-index-cache-isolation.test.mts](tests/country-stock-index-cache-isolation.test.mts)
- [tests/cross-source-signals-regulatory.test.mjs](tests/cross-source-signals-regulatory.test.mjs)
- [tests/dockerfile-relay-imports.test.mjs](tests/dockerfile-relay-imports.test.mjs)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/notification-channels-watchlist-sync.test.mts](tests/notification-channels-watchlist-sync.test.mts)
- [tests/notification-relay-coalesce-key.test.mjs](tests/notification-relay-coalesce-key.test.mjs)
- [tests/notification-relay-country-filter.test.mjs](tests/notification-relay-country-filter.test.mjs)
- [tests/regional-snapshot-alerts.test.mjs](tests/regional-snapshot-alerts.test.mjs)
- [tests/regional-snapshot-envelope-unwrap.test.mjs](tests/regional-snapshot-envelope-unwrap.test.mjs)
- [tests/regional-snapshot-narrative.test.mjs](tests/regional-snapshot-narrative.test.mjs)
- [tests/regional-snapshot.test.mjs](tests/regional-snapshot.test.mjs)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



This page documents the real-time breaking news detection pipeline, keyword-based threat classification, and the multi-channel alert delivery system. The system processes high-velocity data from RSS feeds, Pikud HaOref (Israel's national alert system), and internal intelligence signals to generate visual, auditory, and remote notifications.

---

## System Architecture

The breaking news system operates as a reactive pipeline where data ingestion sources emit signals that are filtered, deduped, and classified before reaching the UI layer or the remote notification relay.

### Data Flow: Signal Generation to UI & Relay

The diagram below maps the flow from raw data ingestion to user-facing alerts, bridging the natural language space of "news" to specific code entities.

```mermaid
flowchart TD
    subgraph Ingestion["Ingestion Sources"]
        RSS["rss.ts\nNews Items"]
        Oref["oref-alerts.ts\nSiren Data"]
        Intel["correlation.ts\nIntelligence Signals"]
    end

    subgraph Analysis["Classification & Filtering"]
        Threat["threat-classifier.ts\nclassifyByKeyword()"]
        Gate["breaking-news-alerts.ts\ncheckBatchForBreakingAlerts()"]
        Dedupe["breaking-news-alerts.ts\ndedupeMap (localStorage)"]
    end

    subgraph Dispatch["Dispatch Logic"]
        CustomEvent["'wm:breaking-news'\nCustomEvent"]
        NotifyAPI["/api/notify\nEdge Function"]
        Relay["ais-relay.cjs\nRailway Service"]
    end

    subgraph UI["Presentation Layer"]
        Banner["BreakingNewsBanner.ts\nTop-level Overlay"]
        Badge["IntelligenceGapBadge.ts\nDiscovery UI"]
        SignalMod["SignalModal.ts\nDetailed Analysis"]
    end

    RSS --> Threat
    Threat --> Gate
    Oref --> Gate
    Gate --> Dedupe
    Dedupe --> CustomEvent
    CustomEvent --> Banner
    
    Gate -- "if !RELAY_GATES_READY" --> NotifyAPI
    NotifyAPI --> Relay
    Relay -- "Channels" --> Telegram["Telegram / Slack / Email"]
    
    Intel --> SignalMod
    SignalMod --> Badge
```

Sources: [src/services/breaking-news-alerts.ts:186-210](), [src/services/rss.ts:4-5](), [src/components/BreakingNewsBanner.ts:1-50](), [Dockerfile.relay:87-88]()

---

## Threat Classification

The system uses a multi-tier keyword-based engine to assign threat levels and categories to incoming news items. This is the primary driver for "Breaking News" status.

### Keyword Classification Engine

The `threat-classifier.ts` service maps specific terms to `ThreatLevel` (`critical`, `high`, `medium`, `low`, `info`) and `EventCategory` (`military`, `conflict`, `terrorism`, etc.) [src/services/threat-classifier.ts:1-35]().

| Level | Key Examples | Category |
|-------|--------------|----------|
| **Critical** | `nuclear strike`, `invasion`, `martial law`, `coup` | `military`/`conflict` |
| **High** | `airstrike`, `missile launch`, `cyber attack`, `tsunami` | `conflict`/`cyber`/`disaster` |
| **Medium** | `protest`, `diplomatic crisis`, `market crash`, `blackout` | `protest`/`economic`/`infrastructure` |

**Logic Flow: `classifyByKeyword(title, summary)`**
1. Checks for **Critical** keywords first (highest priority) [src/services/threat-classifier.ts:53-103]().
2. Falls back to **High**, **Medium**, then **Low** [src/services/threat-classifier.ts:105-230]().
3. Specifically handles **Tech** variant high-priority keywords like `zero-day` or `global outage` [src/services/threat-classifier.ts:232-240]().

Sources: [src/services/threat-classifier.ts:53-240](), [src/services/rss.ts:4-5]()

---

## Breaking Alert Logic

The `breaking-news-alerts.ts` service acts as a gatekeeper to prevent alert fatigue and ensure only high-confidence, recent events trigger system-wide notifications.

### Filtering & Deduplication

| Feature | Implementation | Logic |
|---------|----------------|-------|
| **Recency Gate** | `RECENCY_GATE_MS` | Ignores items older than 15 minutes [src/services/breaking-news-alerts.ts:55, 153-161](). |
| **Startup Grace** | `STARTUP_GRACE_MS` | Suppresses RSS alerts for 10s after load to prevent stale fires [src/services/breaking-news-alerts.ts:60, 163-165](). |
| **Deduplication** | `makeAlertKey()` | Hashes title, source, and hostname; persists to `localStorage` via `DEDUPE_KEY` [src/services/breaking-news-alerts.ts:54, 97-100](). |
| **Cooldown** | `GLOBAL_COOLDOWN_MS` | Enforces a 60s gap between alerts unless the new one is `critical` [src/services/breaking-news-alerts.ts:57, 180-184](). |

### OREF Siren Integration
Pikud HaOref (Home Front Command) alerts bypass the startup grace period and standard RSS filters. Real-time sirens are dispatched immediately to ensure zero-latency delivery for life-safety events [src/services/breaking-news-alerts.ts:59-60]().

Sources: [src/services/breaking-news-alerts.ts:53-184](), [src/utils/index.ts:120-147]()

---

## Intelligence & Signal Detection

Beyond simple keyword matching, the system detects complex "signals" through cross-module correlation.

### Signal Correlation Types
The `analysis-core.ts` and `trending-keywords.ts` services detect patterns that transcend individual headlines:
- **Keyword Spikes**: Detected when a term's frequency exceeds its 7-day baseline by a multiplier (default 3x) [src/services/trending-keywords.ts:67-84]().
- **Convergence**: Multiple independent sources reporting on the same entity or location [src/services/analysis-core.ts:155-169]().
- **Military Surge**: Automated detection of foreign military presence or theater posture shifts [src/services/analysis-core.ts:169]().

### Presentation: `SignalModal` and `IntelligenceGapBadge`
Signals are surfaced to the user via specialized UI components:
- **`SignalModal`**: Displays detailed context for `CorrelationSignal` objects, including location links and keyword suppression controls [src/components/SignalModal.ts:17-45]().
- **`IntelligenceFindingsBadge`**: A persistent badge that aggregates recent signals and alerts, providing a dropdown for quick review [src/components/IntelligenceGapBadge.ts:46-82]().

```mermaid
graph LR
    subgraph Logic["Signal Detection"]
        TK["trending-keywords.ts"]
        AC["analysis-core.ts"]
    end
    
    subgraph UI["Signal UI Entities"]
        Badge["IntelligenceFindingsBadge"]
        Modal["SignalModal"]
    end
    
    TK -- "TrendingSpike" --> Badge
    AC -- "CorrelationSignal" --> Modal
    Badge -- "Click" --> Modal
```

Sources: [src/services/analysis-core.ts:155-191](), [src/services/trending-keywords.ts:46-54](), [src/components/SignalModal.ts:135-180](), [src/components/IntelligenceGapBadge.ts:46-82]()

---

## Presentation Layer Implementation

### `BreakingNewsBanner`
A persistent overlay that manages the local lifecycle of active alerts.
- **Capacity**: Displays multiple simultaneous alerts with distinct visual priorities based on `threatLevel` [src/services/breaking-news-alerts.ts:20]().
- **Audio**: Plays a base64-encoded WAV alert sound when `soundEnabled` is active [src/components/SignalModal.ts:59-61]().

### `NewsPanel` Integration
The `NewsPanel` utilizes the `THREAT_PRIORITY` map to sort and highlight clusters. It also integrates with the `activityTracker` to manage "seen" states for breaking items [src/components/NewsPanel.ts:102-123]().

| Code Entity | Role | File |
|-------------|------|------|
| `NewsPanel` | Renders clustered news with threat badges | [src/components/NewsPanel.ts:32]() |
| `SignalModal` | Detailed drill-down for intelligence findings | [src/components/SignalModal.ts:17]() |
| `IntelligenceFindingsBadge` | Global UI entry point for recent alerts | [src/components/IntelligenceGapBadge.ts:46]() |

Sources: [src/components/NewsPanel.ts:32-123](), [src/components/SignalModal.ts:17-61](), [src/services/breaking-news-alerts.ts:40-45]()

---

# Page: Data Processing & Analysis

# Data Processing & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



## Purpose and Scope

The Data Processing & Analysis layer transforms raw data from external sources into actionable intelligence through clustering, classification, military surge detection, and correlation analysis. This page provides an overview of the processing pipeline and its core operations.

For details on specific components:
- **News clustering & analysis** (Jaccard similarity, inverted index) is detailed in [News Clustering & Analysis](#7.1)
- **AI classification & threat detection** (Keyword and ML categorization) is explained in [AI Classification & Threat Detection](#7.2)
- **Military surge analysis** (Theater posture, vessel augmentation) is documented in [Military Surge Analysis](#7.3)
- **Correlation & signal detection** (Cross-module signal integration) is covered in [Correlation & Signal Detection](#7.4)
- **AI/ML worker infrastructure** (Transformers.js, T5, embeddings) is covered in [ML Worker & Browser-Side AI](#8.1)

---

## Processing Pipeline Architecture

The data processing layer sits between ingestion and presentation, transforming raw data streams into intelligence products. Processing occurs in multiple stages with progressive enrichment.

**Diagram: End-to-End Processing Flow**

```mermaid
graph TB
    subgraph "Input Sources"
        RSS["RSS Feeds<br/>(100+ sources)"]
        PROTESTS["Protest Data<br/>(ACLED/GDELT)"]
        MILITARY["Military Data<br/>(ADS-B/AIS)"]
        MARKETS["Market Data<br/>(stocks/crypto)"]
    end
    
    subgraph "Stage 1: Initial Processing"
        RSS --> CLASSIFY["Threat Classification<br/>classifyByKeyword()"]
        RSS --> GEO["Geo-location<br/>inferGeoHubsFromTitle()"]
        CLASSIFY --> ENRICH["Enriched NewsItem[]"]
        GEO --> ENRICH
    end
    
    subgraph "Stage 2: Clustering"
        ENRICH --> WORKER["analysisWorker<br/>clusterNewsCore()"]
        WORKER --> JACCARD["Jaccard Similarity<br/>SIMILARITY_THRESHOLD = 0.5"]
        JACCARD --> CLUSTERS["ClusteredEvent[]"]
    end
    
    subgraph "Stage 3: Quality & Velocity"
        CLUSTERS --> ISQ["Intelligence Signal Quality<br/>computeISQ()"]
        CLUSTERS --> TRENDING["Trending Detection<br/>ingestHeadlines()"]
        ISQ --> ENRICHED["Enriched Clusters<br/>w/ ISQ + velocity"]
        TRENDING --> ENRICHED
    end
    
    subgraph "Stage 4: Correlation Analysis"
        ENRICHED --> CORR["calculateStrategicRiskOverview()"]
        PROTESTS --> CORR
        MILITARY --> CORR
        CORR --> SIGNALS["UnifiedAlert[]<br/>(CII, Convergence, etc)"]
    end
    
    subgraph "Stage 5: AI Summarization"
        ENRICHED --> SELECT["InsightsPanel.updateInsights()"]
        SELECT --> GEN["generateSummary()<br/>fallback chain"]
        GEN --> BRIEF["World Brief"]
    end
    
    subgraph "Output Products"
        ENRICHED --> PANELS["NewsPanel / InsightsPanel"]
        SIGNALS --> MODAL["SignalModal / IntelligenceFindingsBadge"]
        BRIEF --> INSIGHTS["InsightsPanel Brief Display"]
    end
```

**Sources:** [src/services/rss.ts:4-12](), [src/services/summarization.ts:1-50](), [src/components/InsightsPanel.ts:151-180](), [src/services/cross-module-integration.ts:149-204](), [src/utils/signal-quality.ts:41-92]()

---

## Core Processing Operations

### Clustering Engine

The clustering engine groups similar news items using Jaccard similarity to deduplicate headlines and identify emerging stories.

- **Similarity Threshold**: `SIMILARITY_THRESHOLD = 0.5` is the default for grouping related headlines [src/utils/analysis-constants.ts:11-11]().
- **Tokenization**: Headlines are cleaned using `STOP_WORDS` to focus on significant entities and verbs [src/utils/analysis-constants.ts:13-23]().
- **Virtualization**: Large sets of clusters are rendered in the `NewsPanel` using `WindowedList` to maintain performance [src/components/NewsPanel.ts:85-100]().

**Sources:** [src/utils/analysis-constants.ts:10-23](), [src/components/NewsPanel.ts:1-43]()

---

### Intelligence Signal Quality (ISQ)

The system calculates an **Intelligence Signal Quality (ISQ)** score for news clusters to determine their importance and "signal-to-noise" ratio [src/utils/signal-quality.ts:41-92]().

- **Input Parameters**: The `computeISQ` function takes `SignalQualityInput` including confidence, intensity, timeliness, and expectation gap [src/utils/signal-quality.ts:41-41]().
- **Expectation Gap**: Measures how "novel" a story is. If a country is already a focal point, the gap is lower; if a country is absent from focal data but has news, the gap is higher [src/utils/signal-quality.ts:67-76]().
- **Severity Scoring**: Breaking news triggers a threat level classification (`critical`, `high`, `medium`, `low`) which heavily weights the ISQ [src/services/threat-classifier.ts:29-35]().

**Sources:** [src/utils/signal-quality.ts:1-92](), [src/components/InsightsPanel.ts:151-160](), [src/services/threat-classifier.ts:29-35]()

---

### Military Surge Analysis

The system analyzes real-time military data to detect concentrations and posture changes.

- **Theater Posture**: `getCachedPosture` provides the current calculated state of military theaters based on flight and vessel movements [src/services/cached-theater-posture.ts:1-20]().
- **Context Injection**: Posture data is injected into the AI summarization pipeline via `getTheaterPostureContext` to ground LLM deductions in physical military movements [src/components/InsightsPanel.ts:89-114]().
- **Alert Generation**: Significant surges trigger `UnifiedAlert` objects with `priority` levels based on the intensity of the movement [src/services/cross-module-integration.ts:12-31]().

**Sources:** [src/components/InsightsPanel.ts:89-114](), [src/services/cross-module-integration.ts:10-50]()

---

### Correlation & Signal Detection

The correlation system identifies relationships between disparate data streams to generate alerts.

- **Strategic Risk Overview**: `calculateStrategicRiskOverview` aggregates convergence alerts, CII deviations, and military posture into a composite score [src/services/cross-module-integration.ts:89-101]().
- **Geographic Convergence**: `detectConvergence` identifies areas where multiple types of events (protests, conflict, news) overlap geographically [src/services/geo-convergence.ts:1-50]().
- **Deduplication**: `addAndMergeAlert` ensures that similar alerts within a time/distance window are combined to prevent alert fatigue [src/services/cross-module-integration.ts:203-204]().

**Sources:** [src/services/cross-module-integration.ts:89-204](), [src/components/StrategicRiskPanel.ts:98-176]()

---

## AI Summarization & World Briefing

The `generateSummary` service uses a multi-tier fallback chain to ensure high-availability summarization [src/services/summarization.ts:1-10]().

**Diagram: Summarization & Context Space**

```mermaid
graph LR
    subgraph "Code Entity Space"
        IP["InsightsPanel.ts"]
        GEN["generateSummary()"]
        RPC["IntelligenceServiceClient"]
        MLW["mlWorker.ts"]
    end

    subgraph "Natural Language Space"
        BRIEF["World Brief"]
        CONTEXT["Theater Posture Context"]
        LANG["i18n (12 languages)"]
    end

    IP -->|collects| CONTEXT
    IP -->|calls| GEN
    GEN -->|Tier 1-3| RPC
    GEN -->|Tier 4 Fallback| MLW
    RPC -->|produces| BRIEF
    MLW -->|produces| BRIEF
    BRIEF -->|translated via| LANG
```

**Key Features:**
- **Persistent Caching**: The "World Brief" is cached in IndexedDB via `setPersistentCache` to allow "early paint" on application load [src/components/InsightsPanel.ts:117-149]().
- **Contextual Grounding**: Summaries are grounded using RSS descriptions (`currentBodies`) to prevent LLM hallucinations [src/components/NewsPanel.ts:59-65]().
- **Framework Support**: Analysis can be filtered through different intelligence frameworks (e.g., DIME, PMESII) via `FrameworkSelector` [src/components/InsightsPanel.ts:70-75]().

**Sources:** [src/services/summarization.ts:1-20](), [src/components/InsightsPanel.ts:117-149](), [src/components/NewsPanel.ts:59-65]()

---

## Trending & Entity Extraction

The system monitors keyword trends to identify emerging signals.

- **Keyword Classification**: `classifyByKeyword` maps headlines to categories like `military`, `conflict`, or `cyber` based on extensive dictionaries [src/services/threat-classifier.ts:53-230]().
- **Suppression**: A comprehensive set of `SUPPRESSED_TRENDING_TERMS` (e.g., "reuters", "exclusive", "update") filters out noise from the trending engine [src/utils/analysis-constants.ts:45-146]().
- **Entity Extraction**: `extractEntitiesFromTitle` identifies countries and organizations to facilitate geographic indexing [src/components/InsightsPanel.ts:26-27]().

**Sources:** [src/services/threat-classifier.ts:53-230](), [src/utils/analysis-constants.ts:45-146]()

---

# Page: News Clustering & Analysis

# News Clustering & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lib/brief-dedup-jaccard.mjs](scripts/lib/brief-dedup-jaccard.mjs)
- [scripts/lib/digest-orchestration-helpers.mjs](scripts/lib/digest-orchestration-helpers.mjs)
- [server/_shared/brief-render.js](server/_shared/brief-render.js)
- [shared/brief-envelope.d.ts](shared/brief-envelope.d.ts)
- [shared/brief-envelope.js](shared/brief-envelope.js)
- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [tests/brief-composer-rule-dedup.test.mjs](tests/brief-composer-rule-dedup.test.mjs)
- [tests/brief-magazine-render.test.mjs](tests/brief-magazine-render.test.mjs)
- [tests/digest-orchestration-helpers.test.mjs](tests/digest-orchestration-helpers.test.mjs)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



This document describes the news clustering and analysis system, which groups similar news articles from multiple RSS feeds into unified events and identifies trending signals. The system uses Jaccard similarity with inverted index optimization to identify related stories and prioritizes sources by credibility tier.

---

## Purpose and Scope

The news clustering system addresses the redundancy of global news coverage across 100+ RSS feeds. Instead of displaying dozens of separate articles about the same event, the system groups them into a single "Clustered Event" with metadata regarding source count, credibility, and velocity.

Key capabilities include:
- **Headline Deduplication**: Grouping identical or near-identical headlines to reduce visual noise.
- **Story Grouping**: Identifying related coverage across different outlets (e.g., "Reuters" and "BBC" reporting the same event).
- **Trend Detection**: Identifying keyword spikes and news velocity via `trending-keywords.ts`.
- **Source Prioritization**: Selecting the most authoritative headline (e.g., Wire services over blogs) as the cluster primary.

The clustering logic is isolated in `analysis-core.ts` and executed within an asynchronous worker context to ensure the UI remains responsive during heavy data processing.

---

## Architecture: Natural Language to Code Entity Space

The following diagram bridges the conceptual "News Space" with the specific TypeScript classes and worker threads that handle the data.

### Analysis Pipeline Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace (Input)"
        RSS["RSS Feeds<br/>(Raw Text)"]
        HEADLINES["Article Headlines"]
    end

    subgraph "CodeEntitySpace (Processing)"
        CORE["analysis-core.ts<br/>(Pure Logic)"]
        ANALYSIS_WORKER["analysisWorker<br/>(Worker Instance)"]
        TREND["trending-keywords.ts<br/>(Spike Detection)"]
        CONST["analysis-constants.ts<br/>(Thresholds)"]
    end

    subgraph "DataStructures (Output)"
        ITEM["NewsItemCore"]
        CLUSTER["ClusteredEventCore"]
        SIGNAL["CorrelationSignalCore"]
    end

    RSS -->|Fetch| HEADLINES
    HEADLINES -->|PostMessage| ANALYSIS_WORKER
    ANALYSIS_WORKER -->|"clusterNewsCore()"| CORE
    CORE -->|Jaccard Similarity| CLUSTER
    HEADLINES -->|"ingestHeadlines()"| TREND
    TREND -->|Keyword Spikes| SIGNAL
    CONST -.->|SIMILARITY_THRESHOLD = 0.5| CORE
    
    style CORE stroke-dasharray: 5 5
    style ANALYSIS_WORKER stroke-width:2px
```
**Sources**: [src/services/analysis-core.ts:1-30](), [src/components/NewsPanel.ts:8-8](), [src/utils/analysis-constants.ts:1-12](), [src/services/trending-keywords.ts:100-105]()

---

## Clustering Algorithm: Jaccard Similarity

The system identifies related articles by calculating the **Jaccard Similarity Index** between tokenized headlines.

### Implementation Details
1.  **Tokenization**: Headlines are converted to lowercase, punctuation is removed, and common "stop words" (e.g., "the", "and", "in") are filtered out using the `STOP_WORDS` set defined in [src/utils/analysis-constants.ts:13-23]().
2.  **Inverted Index**: To avoid $O(n^2)$ comparisons, `clusterNewsCore` builds an inverted index mapping tokens to item indices [src/services/analysis-core.ts:241-246]().
3.  **Similarity Threshold**: Articles are clustered if their Jaccard score is **>= 0.5** [src/utils/analysis-constants.ts:11-11](). (Note: While some logic refers to 0.6 in specific contexts, the core constant is 0.5).
4.  **Greedy Assignment**: The algorithm iterates through items and assigns them to the first compatible cluster found via token overlaps in the inverted index [src/services/analysis-core.ts:248-280]().

### Similarity Calculation Logic
```mermaid
graph LR
    subgraph "HeadlineA"
        A["'US warns of Russian cyber threat'"]
    end
    subgraph "HeadlineB"
        B["'Russia cyber attack warning from US'"]
    end

    TOK_A["Tokens: {us, warns, russian, cyber, threat}"]
    TOK_B["Tokens: {russia, cyber, attack, warning, us}"]

    INTER["Intersection: {us, cyber}"]
    UNION["Union: {us, warns, russian, cyber, threat, russia, attack, warning}"]

    JACCARD["Jaccard = |Intersection| / |Union|"]

    A --> TOK_A
    B --> TOK_B
    TOK_A --> INTER
    TOK_B --> INTER
    TOK_A --> UNION
    TOK_B --> UNION
    INTER --> JACCARD
    UNION --> JACCARD
```
**Sources**: [src/services/analysis-core.ts:202-280](), [src/utils/analysis-constants.ts:11-23]()

---

## News Analysis & Trending Keywords

Beyond clustering, the system monitors the "velocity" of specific terms to detect breaking news spikes and geopolitical signals.

### Trending Keyword Detection (`trending-keywords.ts`)
The `trending-keywords.ts` service maintains a rolling window of headlines to identify statistical anomalies in word frequency.

| Feature | Implementation |
| :--- | :--- |
| **Rolling Window** | 2-hour rolling window (`ROLLING_WINDOW_MS`) for active spikes [src/services/trending-keywords.ts:66-66](). |
| **Baseline** | 7-day historical baseline (`BASELINE_WINDOW_MS`) to determine "normal" frequency [src/services/trending-keywords.ts:67-67](). |
| **Spike Multiplier** | A term is flagged as a "spike" if its current frequency is **3x** the baseline [src/services/trending-keywords.ts:82-82](). |
| **Suppression** | Common news verbs (e.g., "says", "reports") and generic nouns are ignored via `SUPPRESSED_TRENDING_TERMS` [src/utils/analysis-constants.ts:45-146](). |

### Entity Extraction
The system extracts high-value entities like **CVE IDs** (vulnerabilities), **APT groups** (hackers), and **World Leaders** using regex patterns and predefined lists [src/services/trending-keywords.ts:86-98](). It also supports ML-powered entity extraction via `mlWorker` [src/services/trending-keywords.ts:243-250]().

**Sources**: [src/services/trending-keywords.ts:38-54](), [src/services/trending-keywords.ts:183-203](), [src/services/trending-keywords.ts:243-250]()

---

## Source Tiering & Headline Selection

When multiple articles are clustered, the system must choose one "Primary Headline" to display in the UI. This is determined by a hierarchical tier system defined in the feed configuration.

| Tier | Priority | Examples |
| :--- | :--- | :--- |
| **Tier 1** | Highest | Wire Services (Reuters, AP, AFP) |
| **Tier 2** | High | Major Outlets (BBC, CNN, NYT) |
| **Tier 3** | Medium | Specialty / Niche (DefenseOne, TechCrunch) |
| **Tier 4** | Low | Aggregators / Blogs |

The `clusterNewsCore` function sorts items within a cluster by tier (ascending) and then by publication date (descending) to pick the primary source [src/services/analysis-core.ts:223-232]().

**Sources**: [src/services/analysis-core.ts:118-125](), [src/services/analysis-core.ts:223-232](), [src/components/NewsPanel.ts:9-9]()

---

## Performance: Worker Threading & Virtualization

To prevent UI jank, clustering and analysis are offloaded to `analysisWorker`, while the UI uses virtual scrolling for large lists.

### Data Flow for Worker Processing
```mermaid
sequenceDiagram
    participant Main as NewsPanel (UI)
    participant Worker as analysisWorker (Service)
    participant Core as analysis-core.ts (Logic)

    Main->>Worker: postMessage({ type: 'CLUSTER_NEWS', items })
    Worker->>Core: clusterNewsCore(items, getSourceTier)
    Note over Core: Tokenize Headlines
    Note over Core: Build Inverted Index
    Note over Core: Calculate Jaccard Scores
    Core-->>Worker: return ClusteredEventCore[]
    Worker-->>Main: onMessage({ clusters })
    Main->>Main: "renderClusters(clusters)"
```

### UI Virtualization
The `NewsPanel` utilizes a `WindowedList` to render clusters. This ensures that only the visible portion of the news feed is in the DOM, maintaining performance even with hundreds of active clusters [src/components/NewsPanel.ts:85-100]().

**Sources**: [src/components/NewsPanel.ts:8-8](), [src/components/NewsPanel.ts:85-100](), [src/services/analysis-core.ts:217-232]()

---

## Summary of Analysis Constants

Key thresholds used across the analysis pipeline are centralized in `analysis-constants.ts`.

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `SIMILARITY_THRESHOLD` | `0.5` | Minimum Jaccard score to group two articles [src/utils/analysis-constants.ts:11-11](). |
| `NEWS_VELOCITY_THRESHOLD` | `3` | Minimum sources per hour to flag a "velocity spike" [src/utils/analysis-constants.ts:28-28](). |
| `TOPIC_BASELINE_WINDOW_MS` | `7 days` | Duration used to calculate historical frequency [src/services/analysis-core.ts:82-82](). |
| `SUMMARY_CACHE_TTL` | `10 min` | Time to cache AI-generated summaries of news clusters [src/components/NewsPanel.ts:22-22](). |

**Sources**: [src/utils/analysis-constants.ts:11-28](), [src/components/NewsPanel.ts:22-22](), [src/services/analysis-core.ts:82-82]()

---

# Page: AI Classification & Threat Detection

# AI Classification & Threat Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_conflict-gdelt-bulk.mjs](scripts/_conflict-gdelt-bulk.mjs)
- [scripts/natural/western-pacific-cyclones.mjs](scripts/natural/western-pacific-cyclones.mjs)
- [scripts/seed-conflict-intel.mjs](scripts/seed-conflict-intel.mjs)
- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [tests/acled-resolution-feed-seed.test.mjs](tests/acled-resolution-feed-seed.test.mjs)
- [tests/conflict-gdelt-bulk.test.mjs](tests/conflict-gdelt-bulk.test.mjs)
- [tests/conflict-gdelt.test.mjs](tests/conflict-gdelt.test.mjs)
- [tests/health-classify.test.mjs](tests/health-classify.test.mjs)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/seed-conflict-intel-no-source-exit0.test.mjs](tests/seed-conflict-intel-no-source-exit0.test.mjs)
- [tests/seed-fetch-deadline-budget-invariants.test.mjs](tests/seed-fetch-deadline-budget-invariants.test.mjs)
- [tests/seed-ttl-outlives-health-staleness.test.mjs](tests/seed-ttl-outlives-health-staleness.test.mjs)
- [tests/seed-utils-envelope-reads.test.mjs](tests/seed-utils-envelope-reads.test.mjs)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)
- [tests/western-pacific-cyclones.test.mjs](tests/western-pacific-cyclones.test.mjs)

</details>



This page documents the threat classification system that analyzes news items and global data to detect and categorize security threats, geopolitical risks, and critical events. The system employs a hybrid approach combining fast keyword-based classification with ML-powered analysis to assign threat levels, categories, and severity scores.

---

## Threat Classification Overview

The threat classification system processes news items through a multi-stage pipeline. It first attempts deterministic keyword matching before falling back to asynchronous AI classification via browser-side ML or remote LLMs.

### Classification Pipeline

```mermaid
graph TB
    NewsItem["NewsItem<br/>(src/types)"]
    KeywordMatch["classifyByKeyword()<br/>(src/services/threat-classifier.ts)"]
    AIQueue["AI Classification Queue<br/>(src/services/ai-classify-queue.ts)"]
    AIClassify["classifyWithAI()<br/>(src/services/threat-classifier.ts)"]
    ThreatField["ThreatClassification<br/>{level, category, confidence}"]
    SignalGen["Signal Generation<br/>(src/services/analysis-core.ts)"]
    
    NewsItem --> KeywordMatch
    KeywordMatch -->|"Match found"| ThreatField
    KeywordMatch -->|"No match + queue available"| AIQueue
    AIQueue -->|"Under rate limit"| AIClassify
    AIClassify --> ThreatField
    ThreatField --> SignalGen
```

**Sources**: [src/services/rss.ts:4-12](), [src/services/threat-classifier.ts:53-230](), [src/services/analysis-core.ts:171-191]()

---

## Threat Taxonomy

### Threat Levels & Priorities
The system defines five threat levels. In code, these are mapped to numeric priorities used by `NewsPanel` and `BreakingNewsBanner` to determine UI prominence and alert sounds.

| Level | Identifier | Priority | CSS Variable | UI Action |
|-------|-----------|----------|--------------|-----------|
| **Critical** | `critical` | 5 | `--threat-critical` | Banner + Sound + Auto-dismiss |
| **High** | `high` | 4 | `--threat-high` | Banner + Sound + Auto-dismiss |
| **Medium** | `medium` | 3 | `--threat-medium` | Badge in NewsPanel |
| **Low** | `low` | 2 | `--threat-low` | Standard Listing |
| **Info** | `info` | 1 | `--threat-info` | Standard Listing |

**Sources**: [src/services/threat-classifier.ts:17-35](), [src/services/threat-classifier.ts:43-49](), [src/components/NewsPanel.ts:4-5]()

### Event Categories
The `EventCategory` type (defined in `src/types`) categorizes the nature of the threat. Key mappings include:
- **Military**: Nuclear activity, troop movements, strikes. [src/services/threat-classifier.ts:53-103]()
- **Conflict**: War declarations, invasions, casualties. [src/services/threat-classifier.ts:105-114]()
- **Cyber**: Zero-day exploits, critical vulnerabilities, ransomware. [src/services/threat-classifier.ts:131-133]()
- **Economic**: Market crashes, sanctions, inflation. [src/services/threat-classifier.ts:181-185]()

---

## Keyword-Based Classification

The primary engine uses a hierarchical keyword map. It processes headlines by tokenizing them and checking against severity tiers.

### Deterministic Rules
The system includes specific logic for high-sensitivity regions. For example, keywords involving "Iran" or "Nuclear" are automatically escalated to `critical` or `high` levels to ensure zero-latency detection for breaking alerts.

| Keyword Group | Target Category | Example Keywords |
|---------------|-----------------|------------------|
| **Critical** | `military`/`conflict` | "nuclear strike", "invasion", "martial law", "coup" |
| **High** | `conflict`/`military` | "missile launch", "airstrike", "drone strike", "troops deployed" |
| **Infrastructure**| `infrastructure` | "pipeline explosion", "blackout", "internet outage" |

**Sources**: [src/services/threat-classifier.ts:53-103](), [src/services/threat-classifier.ts:105-164](), [src/services/threat-classifier.ts:195-200]()

---

## AI-Powered Analysis & Detection

When keywords are insufficient, the system leverages Machine Learning and Correlation analysis to detect emerging signals.

### Trending Keyword Spike Detection
The `trending-keywords.ts` service tracks the frequency of terms in a rolling window to detect anomalies.

```mermaid
graph LR
    subgraph "Ingestion (src/services/trending-keywords.ts)"
        Headlines["ingestHeadlines()"]
        Tokenize["tokenize()"]
    end

    subgraph "ML Enrichment (src/services/ml-worker.ts)"
        NER["Named Entity Recognition"]
    end

    subgraph "Scoring (src/services/trending-keywords.ts)"
        Baseline["7d Baseline"]
        Multiplier["Spike Multiplier"]
    end

    Headlines --> Tokenize
    Tokenize --> NER
    NER --> Baseline
    Baseline --> Multiplier
    Multiplier -->|"Exceeds Threshold"| Signal["CorrelationSignal"]
```

- **ML Enrichment**: Named Entity Recognition (NER) is used to extract persons, organizations, and locations with a minimum confidence of 0.75. [src/services/trending-keywords.ts:75-77]()
- **Baseline Logic**: Tracks a 7-day baseline and triggers a spike if current frequency exceeds the baseline by a configured multiplier (default 3x). [src/services/trending-keywords.ts:67-83]()

**Sources**: [src/services/trending-keywords.ts:38-54](), [src/services/trending-keywords.ts:217-231](), [src/services/trending-keywords.ts:100-108]()

### Correlation & Signal Generation
The `analysis-core.ts` module provides pure functions for detecting complex signals like "news leads markets" or "military surge".

- **Similarity Threshold**: Uses a Jaccard similarity threshold of 0.5 for clustering news items. [src/utils/analysis-constants.ts:11-11]()
- **Signal Types**: Includes `velocity_spike`, `keyword_spike`, `geo_convergence`, and `military_surge`. [src/services/analysis-core.ts:155-170]()

**Sources**: [src/services/analysis-core.ts:12-30](), [src/services/analysis-core.ts:171-191]()

---

## Intelligence UI Components

### Signal Modal & Alerts
Detected threats and signals are presented to the user via the `SignalModal`.
- **Priority Coloring**: Uses semantic colors for critical, high, and medium priorities. [src/components/SignalModal.ts:138-143]()
- **Type Icons**: Maps signal types to specific emojis (e.g., `radiation` -> ☢️, `convergence` -> 🌍). [src/components/SignalModal.ts:144-153]()

### Intelligence Findings Badge
The `IntelligenceFindingsBadge` provides a persistent UI element showing the count of recent signals and alerts.
- **Refresh Interval**: Updates findings every 180 seconds. [src/components/IntelligenceGapBadge.ts:14-14]()
- **Persistence**: Remembers hidden states and popup preferences in `localStorage`. [src/components/IntelligenceGapBadge.ts:16-17]()

**Sources**: [src/components/SignalModal.ts:17-45](), [src/components/IntelligenceGapBadge.ts:75-85](), [src/components/IntelligenceGapBadge.ts:131-145]()

---

## Reliability & Performance

### Circuit Breakers & Cooldowns
- **RSS Cooldown**: If a feed fails more than 2 times, it enters a 5-minute cooldown. [src/services/rss.ts:17-21]()
- **Circuit Breakers**: Shared utility used for data fetching to prevent cascading failures. [src/utils/index.ts:193-194]()

### Data Freshness
The system monitors the age of intelligence data (e.g., ACLED conflict data).
- **ACLED TTL**: Data is cached for 2700 seconds (45 minutes) to ensure freshness for forecasting. [scripts/seed-conflict-intel.mjs:41-41]()
- **Health Checks**: The `/api/health` endpoint monitors "seed-meta" to ensure seeders are running at correct intervals (e.g., 19-minute interval for ACLED). [tests/acled-resolution-feed-seed.test.mjs:74-80]()

**Sources**: [src/services/rss.ts:124-133](), [scripts/seed-conflict-intel.mjs:26-41](), [tests/health-classify.test.mjs:78-87]()

---

# Page: Military Surge Analysis

# Military Surge Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/mobile-map-native.spec.ts](e2e/mobile-map-native.spec.ts)
- [public/favico/android-chrome-96x96.png](public/favico/android-chrome-96x96.png)
- [src/components/CIIPanel.ts](src/components/CIIPanel.ts)
- [src/components/ETFFlowsPanel.ts](src/components/ETFFlowsPanel.ts)
- [src/components/GdeltIntelPanel.ts](src/components/GdeltIntelPanel.ts)
- [src/components/GulfEconomiesPanel.ts](src/components/GulfEconomiesPanel.ts)
- [src/components/LiveNewsPanel.ts](src/components/LiveNewsPanel.ts)
- [src/components/LiveWebcamsPanel.ts](src/components/LiveWebcamsPanel.ts)
- [src/components/MacroSignalsPanel.ts](src/components/MacroSignalsPanel.ts)
- [src/components/Panel.ts](src/components/Panel.ts)
- [src/components/ServiceStatusPanel.ts](src/components/ServiceStatusPanel.ts)
- [src/components/StablecoinPanel.ts](src/components/StablecoinPanel.ts)
- [src/components/StrategicPosturePanel.ts](src/components/StrategicPosturePanel.ts)
- [src/components/TechEventsPanel.ts](src/components/TechEventsPanel.ts)
- [src/config/military.ts](src/config/military.ts)
- [src/live-channels-window.ts](src/live-channels-window.ts)
- [src/services/cached-theater-posture.ts](src/services/cached-theater-posture.ts)
- [src/services/military-flights.ts](src/services/military-flights.ts)
- [src/services/military-surge.ts](src/services/military-surge.ts)
- [src/services/military-vessels.ts](src/services/military-vessels.ts)
- [src/services/wingbits.ts](src/services/wingbits.ts)
- [src/utils/user-location.ts](src/utils/user-location.ts)
- [tests/military-classification.test.mjs](tests/military-classification.test.mjs)

</details>



## Purpose and Scope

The Military Surge Analysis system detects and analyzes anomalous military activity in strategic theaters worldwide. It processes real-time military flight and vessel data to identify three types of alerts:

1.  **Baseline-based surges**: Statistical anomalies where current aircraft counts exceed historical baseline by 2x or more. [src/services/military-surge.ts:153-153]()
2.  **Foreign presence alerts**: Detection of military operators in sensitive regions outside their normal areas of operation (immediate, no baseline required). [src/services/military-surge.ts:7-21]()
3.  **Theater posture summaries**: Aggregated readiness assessments combining aircraft, naval vessels, and country instability data. [src/services/military-surge.ts:943-984]()

This system feeds the `StrategicPosturePanel` [src/components/StrategicPosturePanel.ts:11-30]() and contributes signals to the `focalPointDetector` [src/services/military-surge.ts:4-4]().

**Sources:** [src/services/military-surge.ts:1-166](), [src/components/StrategicPosturePanel.ts:1-121]()

---

## System Architecture

### Component Overview Diagram

```mermaid
graph TB
    subgraph "Data Ingestion (RPC & AIS)"
        FlightsService["MilitaryServiceClient.listMilitaryFlights<br/>gRPC Protobuf Ingestion"]
        VesselsService["getMilitaryVesselsModule<br/>AIS Real-time Stream"]
    end

    subgraph "Core Analysis Engine (Service)"
        SurgeDetector["analyzeFlightsForSurge()<br/>Baseline-based detection"]
        ForeignPresence["detectForeignMilitaryPresence()<br/>Immediate alerts"]
        TheaterAggregator["getTheaterPostureSummaries()<br/>Theater-level rollup"]
        PostureRecalc["recalcPostureWithVessels()<br/>Combined air+naval+CII"]
    end
    
    subgraph "Supporting Services"
        FocalPoint["focalPointDetector<br/>News correlation"]
        CII["getCachedCountryScoreValue()<br/>Country Instability Index"]
        BaseData["MILITARY_BASES_EXPANDED<br/>Config-driven base registry"]
    end
    
    subgraph "State & History"
        ActivityHistory["activityHistory<br/>Map[theaterId, Activity[]]"]
        ActiveSurges["activeSurges<br/>Map[surgeId, SurgeAlert]"]
        ForeignPresenceMap["activeForeignPresence<br/>Map[key, Alert]"]
    end
    
    subgraph "UI Layer"
        PosturePanel["StrategicPosturePanel<br/>Theater display + Radar UI"]
    end
    
    FlightsService --> SurgeDetector
    SurgeDetector --> ActivityHistory
    SurgeDetector --> ActiveSurges
    ForeignPresence --> ForeignPresenceMap
    
    TheaterAggregator --> PostureRecalc
    CII --> PostureRecalc
    
    ForeignPresence --> FocalPoint
    
    TheaterAggregator --> BaseData
    
    VesselsService --> PosturePanel
    PosturePanel --> PostureRecalc
```

**Sources:** [src/services/military-surge.ts:1-166](), [src/components/StrategicPosturePanel.ts:11-53](), [src/services/military-flights.ts:21-25](), [src/services/military-surge.ts:161-162]()

---

## Surge Detection (Baseline-Based)

### Detection Algorithm

The surge detection system tracks historical military activity to establish dynamic baselines, then triggers alerts when current counts exceed baseline by a threshold multiple.

**Key Constants:**

*   `SURGE_THRESHOLD = 2.0` - 2x baseline triggers alert [src/services/military-surge.ts:153-153]()
*   `BASELINE_WINDOW_HOURS = 48` - rolling window for baseline calculation [src/services/military-surge.ts:154-154]()
*   `BASELINE_MIN_SAMPLES = 6` - minimum data points before baseline is trusted [src/services/military-surge.ts:155-155]()
*   `CLEANUP_INTERVAL = 60 * 60 * 1000` - hourly cleanup of stale history [src/services/military-surge.ts:164-164]()
*   `MAX_HISTORY_HOURS = 72` - maximum age of retained activity data [src/services/military-surge.ts:165-165]()

### Theater Definitions

Five predefined theaters with associated military base IDs used for proximity grouping:

| Theater ID | Name | Base IDs (examples) | Center Coordinates |
| :--- | :--- | :--- | :--- |
| `middle-east` | Middle East / Persian Gulf | al_udeid, ali_al_salem, bahrain | 27.0°N, 50.0°E |
| `europe-east` | Eastern Europe | camp_bondsteel, bezmer, graf_ignatievo | 45.0°N, 25.0°E |
| `europe-west` | Western Europe | ramstein, spangdahlem, raf_lakenheath | 50.0°N, 8.0°E |
| `pacific-west` | Western Pacific | kadena, osan, yokota, andersen | 30.0°N, 130.0°E |
| `africa-horn` | Horn of Africa | camp_lemonnier, niger_air_base_201 | 10.0°N, 40.0°E |

**Sources:** [src/services/military-surge.ts:111-151]()

### Flight Classification Logic

Military flights are classified based on callsign patterns and aircraft types defined in `src/config/military.ts`.

```mermaid
graph TB
    Callsign["CallsignPattern Registry<br/>US_MILITARY_CALLSIGNS"]
    Classifier["MilitaryFlight Service<br/>mapProtoFlight()"]
    
    Callsign --> Classifier
    
    Classifier --> Transport["'transport'<br/>/^RCH/, /^REACH/"]
    Classifier --> Fighter["'fighter'<br/>/^BOLT/, /^VIPER/"]
    Classifier --> Tanker["'tanker'<br/>/^KING/, /^SHELL/"]
    Classifier --> Recon["'reconnaissance'<br/>/^DRAGN/, /^COBRA/"]
```

**Sources:** [src/config/military.ts:15-40](), [src/services/military-flights.ts:115-157](), [src/services/military-surge.ts:156-158]()

---

## Foreign Presence Detection

### Concept

Unlike surge detection (which requires historical baselines), foreign presence detection triggers **immediate alerts** when military operators appear in sensitive regions outside their defined home areas. [src/services/military-surge.ts:7-21]()

### Sensitive Regions

Predefined regions with radius-based detection (e.g., `persian-gulf`, `strait-hormuz`, `taiwan-strait`, `alaska-adiz`).

| Region ID | Name | Coordinates | Radius (km) | Strategic Significance |
| :--- | :--- | :--- | :--- | :--- |
| `persian-gulf` | Persian Gulf | 26.5°N, 52.0°E | 600 | Iran tensions |
| `strait-hormuz` | Strait of Hormuz | 26.5°N, 56.5°E | 300 | Oil chokepoint |
| `taiwan-strait` | Taiwan Strait | 24.5°N, 119.5°E | 400 | US-China flashpoint |
| `alaska-adiz` | Alaska ADIZ | 62.0°N, -165.0°W | 600 | Russian bomber intercepts |

**Sources:** [src/services/military-surge.ts:24-50]()

### Operator Home Regions

Major military operators have defined home regions where their presence is "normal":

```typescript
const OPERATOR_HOMES: OperatorHomeRegions[] = [
  { operator: 'usaf', country: 'USA', homeRegions: ['alaska-adiz'], alertThreshold: 2 },
  { operator: 'vks', country: 'Russia', homeRegions: ['kaliningrad', 'arctic-russia', 'black-sea'], alertThreshold: 2 },
  { operator: 'plaaf', country: 'China', homeRegions: ['taiwan-strait', 'south-china-sea'], alertThreshold: 2 },
];
```

**Sources:** [src/services/military-surge.ts:53-65]()

---

## Theater Posture Aggregation

### Posture Level Calculation

The `recalcPostureWithVessels()` function combines aircraft, naval, and instability data. A theater is escalated to `elevated` or `critical` if **any** domain crosses its threshold. [src/services/military-surge.ts:943-984]()

```mermaid
graph TB
    Input["TheaterPostureSummary[]"]
    
    Input --> AirLevel["Air Level Thresholds:<br/>Elevated: 8-20 aircraft<br/>Critical: >20 aircraft"]
    Input --> NavalLevel["Naval Level Thresholds:<br/>Elevated: 2-5 vessels<br/>Critical: >5 vessels"]
    Input --> CIILevel["CII Level Boost:<br/>CII > 85 -> Critical<br/>CII > 70 -> Elevated"]
    
    AirLevel --> MaxLevel["postureLevel = max(Air, Naval, CII)"]
    NavalLevel --> MaxLevel
    CIILevel --> MaxLevel
```

**Sources:** [src/services/military-surge.ts:943-984](), [src/services/military-surge.ts:929-941]()

---

## Client-Side Data Flow

### UI Integration: StrategicPosturePanel

The `StrategicPosturePanel` manages the lifecycle of fetching and augmenting theater data. It features a "Radar" loading UI while aggregating multiple data streams. [src/components/StrategicPosturePanel.ts:55-86]()

```mermaid
graph TB
    Panel["StrategicPosturePanel"]
    
    Panel --> FetchAircraft["fetchCachedTheaterPosture()<br/>Server-side Aircraft data"]
    Panel --> FetchVessels["getMilitaryVesselsModule()<br/>Client-side AIS data"]
    
    FetchAircraft --> Merge["Merge Data"]
    FetchVessels --> Merge
    
    Merge --> Recalc["recalcPostureWithVessels()"]
    Recalc --> Render["render() UI Update"]
```

**Vessel Re-augmentation:** AIS data accumulates gradually; the panel schedules re-augmentation at 30s, 60s, 90s, and 120s intervals. [src/components/StrategicPosturePanel.ts:37-40]()

**Sources:** [src/components/StrategicPosturePanel.ts:11-121](), [src/components/StrategicPosturePanel.ts:166-223]()

---

## Data Sources & Caching

### Military Flight Service

The `MilitaryFlight` data is fetched via a circuit-breaker protected RPC client. [src/services/military-flights.ts:100-113](). It supports direct OpenSky proxying on desktop runtimes for reduced latency. [src/services/military-flights.ts:63-68]()

### Theater Posture Cache

The `fetchCachedTheaterPosture()` function provides access to pre-aggregated theater states:
1.  **Hydration**: Initial state from `getHydratedData('theaterPosture')`. [src/services/cached-theater-posture.ts:185-187]()
2.  **RPC Refresh**: Fetches from `MilitaryServiceClient.getTheaterPosture`. [src/services/cached-theater-posture.ts:192-192]()
3.  **Persistence**: Caches to `wm:theater-posture` in local storage. [src/services/cached-theater-posture.ts:123-123]()

**Sources:** [src/services/military-flights.ts:21-25](), [src/services/cached-theater-posture.ts:181-219]()

---

# Page: Correlation & Signal Detection

# Correlation & Signal Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_upstash-json.js](api/_upstash-json.js)
- [api/gpsjam.js](api/gpsjam.js)
- [scripts/_gpsjam-parse.mjs](scripts/_gpsjam-parse.mjs)
- [scripts/fetch-gpsjam.mjs](scripts/fetch-gpsjam.mjs)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/correlation-engine/adapters/economic.ts](src/services/correlation-engine/adapters/economic.ts)
- [src/services/correlation-engine/engine.ts](src/services/correlation-engine/engine.ts)
- [src/services/correlation-engine/types.ts](src/services/correlation-engine/types.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/gps-interference.ts](src/services/gps-interference.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/utils/export.ts](src/utils/export.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/globe-tooltip-enrichment.test.mjs](tests/globe-tooltip-enrichment.test.mjs)
- [tests/gpsjam-org-restore.test.mjs](tests/gpsjam-org-restore.test.mjs)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)

</details>



## Purpose and Scope

The correlation and signal detection system identifies non-obvious relationships between news coverage, market movements, prediction market shifts, and geographic events. It implements a variety of signal types—such as "geo-convergence" (multiple event types in one location) and "military surge" (abnormal concentration of assets). This cross-module integration layer bridges the gap between raw data streams and actionable intelligence by providing a unified signal context that powers the `InsightsPanel` [src/components/InsightsPanel.ts:33-59](), `StrategicRiskPanel` [src/components/StrategicRiskPanel.ts:40-60](), and the story generation system [src/services/story-data.ts:55-87]().

---

## Signal Types & Detection Logic

The system identifies patterns using thresholds across different specialized detectors. Signals are generated when specific data conditions are met, comparing current state against baselines or regional definitions.

### Core Signal Reference

| Signal Type | Description | Implementation Source |
|-------------|-------------|-----------------------|
| `geo_convergence` | Multiple event types in same location | `geo-convergence.ts` |
| `military_surge` | Concentration of aircraft/vessels in theater | `military-surge.ts` |
| `radiation_anomaly` | Radiation readings above local baseline | `radiation.ts` |
| `internet_outage` | Infrastructure/connectivity disruption | `signal-aggregator.ts` |
| `cii_spike` | Rapid rise in Country Instability Index | `cross-module-integration.ts` |
| `sanctions_pressure` | Deviation in sanctions monitoring baseline | `sanctions-pressure.ts` |
| `temporal_anomaly` | Time-based deviation in event frequency | `signal-aggregator.ts` |

Sources: [src/services/signal-aggregator.ts:20-31](), [src/services/cross-module-integration.ts:13-13](), [src/services/geo-convergence.ts:13-13]()

---

## Core Analysis Architecture

The detection system relies on the `SignalAggregator` to collect disparate map signals and the `FocalPointDetector` to synthesize them with news entities.

### Data Flow: From Signal to Insight

```mermaid
graph TB
    subgraph "Data Sources"
        FLIGHTS["MilitaryFlight[]"]
        VESSELS["MilitaryVessel[]"]
        OUTAGES["InternetOutage[]"]
        RADIATION["RadiationObservation[]"]
    end
    
    subgraph "signal-aggregator.ts :: SignalAggregator"
        AGGR_INGEST["ingestFlights() / ingestVessels()"]
        AGGR_PRUNE["pruneOld()"]
        AGGR_CONV["RegionalConvergence[]"]
    end
    
    subgraph "focal-point-detector.ts :: FocalPointDetector"
        FP_EXTRACT["extractEntitiesFromClusters()"]
        FP_BUILD["buildFocalPoints()"]
        FP_SCORE["focalScore Calculation"]
    end
    
    subgraph "Insights Layer"
        INSIGHTS["InsightsPanel.ts"]
        RISK["StrategicRiskPanel.ts"]
    end
    
    FLIGHTS --> AGGR_INGEST
    VESSELS --> AGGR_INGEST
    OUTAGES --> AGGR_INGEST
    
    AGGR_INGEST --> AGGR_CONV
    AGGR_CONV --> FP_BUILD
    
    FP_EXTRACT --> FP_BUILD
    FP_BUILD --> FP_SCORE
    
    FP_SCORE --> INSIGHTS
    AGGR_CONV --> RISK

    style FP_SCORE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Intelligence Synthesis Pipeline**  
The `SignalAggregator` processes raw telemetry [src/services/signal-aggregator.ts:108-109]() while the `FocalPointDetector` correlates these signals with `ClusteredEvent` entities [src/services/focal-point-detector.ts:69-84]().

Sources: [src/services/signal-aggregator.ts:108-181](), [src/services/focal-point-detector.ts:69-84](), [src/components/InsightsPanel.ts:333-350]()

---

## Focal Point Detection

The `FocalPointDetector` identifies "main characters" in the global narrative by correlating news entities with real-time map signals.

### Detection Logic
1. **Entity Aggregation**: Mentions are collected across all news clusters using `extractEntitiesFromClusters` [src/services/focal-point-detector.ts:89-93]().
2. **Title Validation**: An entity is only associated with a headline if its name or alias appears in the title, ensuring relevance [src/services/focal-point-detector.ts:49-64]().
3. **Signal Correlation**: News entities (countries/companies) are linked to map signals like `internet_outage`, `military_flight`, or `protest` [src/services/focal-point-detector.ts:16-27]().
4. **Scoring**: A `focalScore` is calculated based on news volume, signal diversity, and source reliability. Scores > 20 are required for inclusion if no news mentions exist [src/services/focal-point-detector.ts:190-192]().

Sources: [src/services/focal-point-detector.ts:42-84](), [src/services/focal-point-detector.ts:137-174](), [src/services/focal-point-detector.ts:176-198]()

---

## Geo-Convergence & Regional Analysis

The system identifies "Convergence Zones" where multiple intelligence types overlap geographically.

### Convergence Logic
- **Spatial Binning**: Events are grouped into geographic cells (approx 200km resolution).
- **Type Diversity**: High convergence scores are triggered when 3+ distinct types (e.g., a military flight, a news cluster, and an AIS gap) appear in the same zone [src/services/geo-convergence.ts:153-158]().
- **Regional Definitions**: `SignalAggregator` maintains hardcoded boundaries for critical regions like `middle_east`, `east_asia`, and `africa_sahel` to group signals for AI context [src/services/signal-aggregator.ts:72-97]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NEWS["News Cluster: 'Tensions in Red Sea'"]
    end
    
    subgraph "Code Entity Space"
        CELL["CellID: 14_82_31"]
        SIG_A["Signal: military_vessel"]
        SIG_B["Signal: ais_disruption"]
        DETECTOR["detectConvergence()"]
    end

    NEWS -- "Entity: Yemen" --> CELL
    SIG_A -- "Lat/Lon" --> CELL
    SIG_B -- "Lat/Lon" --> CELL
    CELL --> DETECTOR
    DETECTOR --> RESULT["GeoConvergenceAlert"]
```

**Diagram: Geo-Convergence Resolution**  
The `detectConvergence` function maps disparate data types to a shared coordinate space to identify high-risk hotspots [src/services/geo-convergence.ts:100-110]().

Sources: [src/services/geo-convergence.ts:153-158](), [src/services/signal-aggregator.ts:72-97](), [src/services/cross-module-integration.ts:185-198]()

---

## Strategic Risk Integration

Detected signals are funneled into the `StrategicRiskPanel` to calculate a global `compositeScore` [src/services/cross-module-integration.ts:89-101]().

### Alert Priorities
- **Critical**: Convergence score > 90, 4+ event types, or radiation spikes [src/services/cross-module-integration.ts:154-155](), [src/services/cross-module-integration.ts:179]().
- **High**: 3 event types, convergence score > 70, or significant CII deviations [src/services/cross-module-integration.ts:140-141](), [src/services/cross-module-integration.ts:156]().
- **Deduplication**: Alerts are merged if they occur within 200km and 2 hours of each other to prevent UI spam [src/services/cross-module-integration.ts:105-106]().

### UI Presentation
- **InsightsPanel**: Uses `focalPointDetector` to generate `aiContext` for LLM summarization [src/components/InsightsPanel.ts:333-350]().
- **StoryModal**: Renders a visual "Intelligence Story" using `renderStoryToCanvas`, highlighting the `cii` score and active signals [src/services/story-renderer.ts:51-195]().

Sources: [src/services/cross-module-integration.ts:103-134](), [src/services/cross-module-integration.ts:136-183](), [src/services/story-renderer.ts:197-210]()

---

# Page: AI & Machine Learning

# AI & Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/internal/brief-why-matters.ts](api/internal/brief-why-matters.ts)
- [api/market/v1/[rpc].ts](api/market/v1/[rpc].ts)
- [scripts/_llm-model-timeouts.d.mts](scripts/_llm-model-timeouts.d.mts)
- [scripts/_llm-model-timeouts.mjs](scripts/_llm-model-timeouts.mjs)
- [scripts/lib/brief-llm.mjs](scripts/lib/brief-llm.mjs)
- [scripts/shared/brief-llm-core.d.ts](scripts/shared/brief-llm-core.d.ts)
- [scripts/shared/brief-llm-core.js](scripts/shared/brief-llm-core.js)
- [server/_shared/llm.ts](server/_shared/llm.ts)
- [server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts](server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts)
- [server/worldmonitor/market/v1/analyze-stock.ts](server/worldmonitor/market/v1/analyze-stock.ts)
- [server/worldmonitor/market/v1/premium-stock-store.ts](server/worldmonitor/market/v1/premium-stock-store.ts)
- [shared/brief-llm-core.d.ts](shared/brief-llm-core.d.ts)
- [shared/brief-llm-core.js](shared/brief-llm-core.js)
- [tests/brief-llm-core.test.mjs](tests/brief-llm-core.test.mjs)
- [tests/brief-llm.test.mjs](tests/brief-llm.test.mjs)
- [tests/brief-why-matters-analyst.test.mjs](tests/brief-why-matters-analyst.test.mjs)
- [tests/forecast-llm-flash-routing-and-timeout.test.mjs](tests/forecast-llm-flash-routing-and-timeout.test.mjs)
- [tests/llm-usage-telemetry.test.mts](tests/llm-usage-telemetry.test.mts)
- [tests/market-implications-budget-starve.test.mjs](tests/market-implications-budget-starve.test.mjs)
- [tests/market-implications-seed-health.test.mjs](tests/market-implications-seed-health.test.mjs)
- [tests/shared-llm.test.mts](tests/shared-llm.test.mts)
- [tests/stock-dividend-profile.test.mts](tests/stock-dividend-profile.test.mts)

</details>



This document provides a high-level overview of the AI and machine learning systems in World Monitor. The system architecture balances privacy-preserving browser-side inference with high-quality cloud LLM synthesis, connected via a robust multi-tier fallback chain and structured context engineering.

For details on browser-side ONNX models, see [ML Worker & Browser-Side AI](#8.1). For API provider routing and fallbacks, see [LLM Integration & 4-Tier Fallback Chain](#8.2). For editorial prompt construction and grounding, see [Summarization & Context Engineering](#8.3).

---

## Architecture Overview

The AI system is split into a **Client-Side Inference Layer** for real-time analysis (sentiment, clustering) and a **Cloud Synthesis Layer** for natural language intelligence reporting.

**Diagram: AI System & Data Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        INSIGHTS["InsightsPanel"]
        BRIEF["WorldMonitor Brief"]
        ANALYST["Analyst Prompt (v2)"]
    end

    subgraph "Execution Layer"
        WORKER["ml.worker.ts (Transformers.js)"]
        EDGE["Vercel Edge (api/internal/brief-why-matters)"]
        RELAY["Railway (seed-forecasts.mjs)"]
    end

    subgraph "Model & Provider Space"
        subgraph "Local/Browser"
            T5["Flan-T5-small"]
            MINILM["all-MiniLM-L6-v2"]
        end
        subgraph "Cloud Providers"
            OR["OpenRouter (DeepSeek V4 Flash)"]
            GROQ["Groq (Llama-3.3-70b)"]
            OLLAMA["Ollama (Local Sidecar)"]
        end
    end

    INSIGHTS --> WORKER
    WORKER --> MINILM
    
    BRIEF --> EDGE
    EDGE --> OR
    OR -->|"Fallback"| GROQ
    
    RELAY --> OR
    
    ANALYST --> OR
```

Sources: [api/internal/brief-why-matters.ts:37-49](), [server/_shared/llm.ts:191-205](), [scripts/lib/brief-llm.mjs:105-109]()

---

## Browser-Side AI (ML Worker)

The application utilizes a dedicated Web Worker to run machine learning models directly in the user's browser using `@xenova/transformers`. This ensures that sensitive geopolitical data analysis, such as news sentiment and vector embeddings for search, can occur without mandatory cloud round-trips.

*   **Task Specialization**: The worker handles `feature-extraction` for vector search, `text-classification` for sentiment, and `token-classification` for Named Entity Recognition (NER).
*   **Local Fallback**: A browser-side `Flan-T5` model serves as the ultimate fallback for summarization if all cloud LLM providers are unreachable.

For details on model loading and vector DB integration, see [ML Worker & Browser-Side AI](#8.1).

---

## Cloud LLM Integration & Provider Chain

World Monitor employs a prioritized 4-tier provider chain to ensure high availability for intelligence synthesis. The system is designed to favor local deployments (Ollama) when available, then high-throughput cloud providers.

**Provider Chain Priority**:
1.  **Ollama**: Used for local/desktop sidecar deployments when `OLLAMA_API_URL` is set. [server/_shared/llm.ts:62-88]()
2.  **OpenRouter**: The primary cloud provider, typically routing to `deepseek/deepseek-v4-flash` for utility tasks. [server/_shared/llm.ts:103-125]()
3.  **Groq**: The secondary cloud fallback, utilizing `llama-3.3-70b-versatile`. [server/_shared/llm.ts:90-101]()
4.  **Generic/Browser**: Final fallback to generic OpenAI-compatible endpoints or local T5. [server/_shared/llm.ts:128-140]()

### Resilience and Routing
The system implements strict timeout handling, such as the `getLlmAttemptTimeoutMs` which bounds `deepseek-v4-flash` calls to 15 seconds to trigger fast failover. [server/_shared/llm.ts:5-8](). It also enforces `OPENROUTER_PROVIDER_ROUTING` to exclude specific high-latency regions. [server/_shared/llm.ts:120-123]()

For details on API management and timeout logic, see [LLM Integration & 4-Tier Fallback Chain](#8.2).

---

## Summarization & Editorial Synthesis

The AI system is responsible for transforming raw news clusters and map signals into editorial insights. This process is governed by structured context engineering to prevent hallucinations and ensure relevance.

| Component | Responsibility | Source |
|-----------|----------------|--------|
| **Why Matters** | One-sentence global stakes analysis per story. | [shared/brief-llm-core.js:21-26]() |
| **Executive Digest** | Synthesis of daily threads, signals, and numbers. | [scripts/lib/brief-llm.mjs:23-28]() |
| **Market Implications** | LLM-derived forecasts for tickers based on news. | [scripts/seed-forecasts.mjs:1-11]() |
| **Grounding Gate** | Proper-noun and date validation to prevent hallucination. | [shared/brief-llm-core.js:52-61]() |

### Context Engineering
Prompts are dynamically constructed using `buildWhyMattersUserPrompt`, which injects story metadata (Headline, Source, Severity, Category, Country) and a `briefDateLine` to ground the model in the current date. [shared/brief-llm-core.js:74-85]()

For details on world brief generation and grounding validators, see [Summarization & Context Engineering](#8.3).

**Diagram: Context Synthesis to Code Entities**

```mermaid
graph LR
    subgraph "Code Entity Space"
        STORY["StoryPayload (Object)"]
        PROMPT["buildWhyMattersUserPrompt()"]
        LLM["callLlm()"]
        CACHE["Upstash Redis (v10)"]
    end

    subgraph "Logic Flow"
        STORY -->|"Sanitize"| PROMPT
        PROMPT -->|"Execute"| LLM
        LLM -->|"Validate"| PARSE["parseWhyMatters()"]
        PARSE -->|"Persist"| CACHE
    end
```

Sources: [api/internal/brief-why-matters.ts:143-161](), [shared/brief-llm-core.js:109-123](), [scripts/lib/brief-llm.mjs:129-142]()

---

# Page: ML Worker & Browser-Side AI

# ML Worker & Browser-Side AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/market/v1/[rpc].ts](api/market/v1/[rpc].ts)
- [scripts/_llm-model-timeouts.d.mts](scripts/_llm-model-timeouts.d.mts)
- [scripts/_llm-model-timeouts.mjs](scripts/_llm-model-timeouts.mjs)
- [server/_shared/llm.ts](server/_shared/llm.ts)
- [server/worldmonitor/market/v1/analyze-stock.ts](server/worldmonitor/market/v1/analyze-stock.ts)
- [server/worldmonitor/market/v1/premium-stock-store.ts](server/worldmonitor/market/v1/premium-stock-store.ts)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/forecast-llm-flash-routing-and-timeout.test.mjs](tests/forecast-llm-flash-routing-and-timeout.test.mjs)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/llm-usage-telemetry.test.mts](tests/llm-usage-telemetry.test.mts)
- [tests/market-implications-budget-starve.test.mjs](tests/market-implications-budget-starve.test.mjs)
- [tests/market-implications-seed-health.test.mjs](tests/market-implications-seed-health.test.mjs)
- [tests/shared-llm.test.mts](tests/shared-llm.test.mts)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)
- [tests/stock-dividend-profile.test.mts](tests/stock-dividend-profile.test.mts)

</details>



## Purpose and Scope

This page documents the browser-side machine learning infrastructure, specifically the `mlWorker` service and its associated Web Worker integration. This system provides local AI capabilities using **Transformers.js** and **ONNX Runtime**, including T5-based text summarization, sentence embeddings for semantic search, and entity extraction.

**Out of scope:** For server-side LLM integration (Ollama, Groq, OpenRouter) and the 4-tier fallback chain, see [LLM Integration & 4-Tier Fallback Chain](). For high-level summarization logic and world brief generation, see [Summarization & Context Engineering]().

---

## Overview

The ML Worker provides browser-native AI capabilities without requiring external API calls. It runs in a dedicated Web Worker to avoid blocking the UI thread during heavy model inference tasks [src/components/InsightsPanel.ts:2-3]().

**Key Capabilities:**
- **Text Summarization:** Uses T5 models for local generation when cloud providers are unavailable [src/components/InsightsPanel.ts:3]().
- **Sentence Embeddings:** Generates vector representations for semantic similarity and clustering.
- **Entity Extraction:** Extracts key actors and locations from text via `extractEntitiesFromTitle` [src/components/InsightsPanel.ts:26]().
- **Integrated Signal Quality (ISQ):** Calculates a composite score for news clusters, factoring in source count, threat levels, and geographic convergence [src/components/InsightsPanel.ts:150-151]().

**Sources:** [src/components/InsightsPanel.ts:1-27](), [src/utils/signal-quality.ts:1-10]()

---

## Architecture

### System Components and Data Flow

The ML infrastructure bridges the gap between high-level application logic and low-level ONNX inference.

**ML System Architecture Diagram**
```mermaid
graph TB
    subgraph "Main_Thread"
        App["App Class"]
        MLW["mlWorker (Service)"]
        IP["InsightsPanel"]
        SQ["computeISQ"]
    end
    
    subgraph "Worker_Thread"
        Worker["ml.worker.ts"]
        TJS["Transformers.js / ONNX"]
        
        subgraph "Pipelines"
            EmbedP["Embeddings Pipeline"]
            SummP["Summarization (T5)"]
            NERP["Entity Extraction"]
        end
    end
    
    IP -->|"request"| MLW
    MLW -->|"postMessage"| Worker
    Worker -->|"onmessage"| MLW
    
    Worker -->|"inference"| TJS
    TJS --> EmbedP
    TJS --> SummP
    
    IP -->|"extractEntities"| EE["entity-extraction.ts"]
    SQ -->|"score"| IP
```
**Sources:** [src/components/InsightsPanel.ts:2-6](), [src/components/InsightsPanel.ts:25-27](), [src/utils/signal-quality.ts:25-30]()

---

## Implementation Details

### InsightsPanel Integration
The `InsightsPanel` is the primary consumer of ML capabilities. It manages the lifecycle of world briefs and intelligence summaries, utilizing `mlWorker` for local processing when necessary [src/components/InsightsPanel.ts:33-59]().

**Key Logic:**
- **Early Paint:** The panel attempts to load a cached brief from `IndexedDB` (via `getPersistentCache`) at construction to improve LCP (Largest Contentful Paint) [src/components/InsightsPanel.ts:82-83]().
- **Integrated Signal Quality (ISQ):** Uses `computeISQ` to evaluate the importance of news clusters. This factors in the number of sources, the presence of critical threat levels, and convergence with other signals [src/components/InsightsPanel.ts:150-155]().
- **Context Construction:** Gathers military posture context from `getCachedPosture` to provide the ML models with situational awareness [src/components/InsightsPanel.ts:89-91]().

**Sources:** [src/components/InsightsPanel.ts:82-114](), [src/utils/signal-quality.ts:25-40]()

### Signal Quality & Classification
The system uses a weighted scoring mechanism to classify signals before they are processed by AI models.

**Code Entity Space: Signal Processing**
```mermaid
graph LR
    subgraph "Natural Language Space"
        H["Headlines"]
        T["Threat Keywords"]
    end

    subgraph "Code Entity Space"
        SQ["computeISQ()"]
        SA["signalAggregator"]
        FP["focalPointDetector"]
        CII["ingestNewsForCII()"]
    end

    H --> SQ
    T --> SQ
    SQ --> SA
    SA --> FP
    FP --> CII
```
**Sources:** [src/components/InsightsPanel.ts:4-8](), [src/utils/signal-quality.ts:25-45](), [src/services/signal-aggregator.ts:1-15]()

---

## Summarization & Fallback

The system implements a multi-tier fallback for summarization. If high-performance cloud models (Groq/OpenRouter) fail, the system falls back to the local `mlWorker` using T5 [src/components/InsightsPanel.ts:3-5]().

**Operational Flow:**
1. **Parallel Analysis:** `parallelAnalysis` groups headlines and prepares them for the ML pipeline [src/components/InsightsPanel.ts:4]().
2. **Context Engineering:** `getTheaterPostureContext` extracts critical military posture levels (e.g., 'critical', 'elevated') to append to the prompt [src/components/InsightsPanel.ts:89-97]().
3. **Local Inference:** If the `aiFlowSettings` are configured for local-only or if the network is down, `mlWorker` executes the summarization task in the background thread [src/components/InsightsPanel.ts:20]().

**Sources:** [src/components/InsightsPanel.ts:89-114](), [src/services/ai-flow-settings.ts:1-10]()

---

## Data Freshness & Reliability

ML-driven insights are only as reliable as the underlying data. The `StrategicRiskPanel` monitors `dataFreshness` to ensure that signals (like GDELT news or RSS feeds) are not stale before calculating risks [src/components/StrategicRiskPanel.ts:15-19]().

- **Core Sources:** `gdelt` and `rss` are marked as `requiredForRisk: true` [src/services/data-freshness.ts:89-91]().
- **Thresholds:** Data is considered `stale` after 2 hours and `very_stale` after 6 hours [src/services/data-freshness.ts:74-75]().
- **Circuit Breakers:** The system uses `createCircuitBreaker` to stop calling the ML backend if error rates exceed thresholds [src/services/cached-risk-scores.ts:6]().

**Sources:** [src/services/data-freshness.ts:72-119](), [src/components/StrategicRiskPanel.ts:99-101](), [src/services/cached-risk-scores.ts:1-12]()

---

**Related Documentation:**
- [News Clustering & Analysis]() — For details on Jaccard-based headline grouping.
- [LLM Integration & 4-Tier Fallback Chain]() — For server-side AI provider logic.
- [Intelligence & Analysis Panels]() — For the UI implementation of `InsightsPanel`.

---

# Page: LLM Integration & 4-Tier Fallback Chain

# LLM Integration & 4-Tier Fallback Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/internal/brief-why-matters.ts](api/internal/brief-why-matters.ts)
- [api/market/v1/[rpc].ts](api/market/v1/[rpc].ts)
- [scripts/_llm-model-timeouts.d.mts](scripts/_llm-model-timeouts.d.mts)
- [scripts/_llm-model-timeouts.mjs](scripts/_llm-model-timeouts.mjs)
- [scripts/lib/brief-llm.mjs](scripts/lib/brief-llm.mjs)
- [scripts/shared/brief-llm-core.d.ts](scripts/shared/brief-llm-core.d.ts)
- [scripts/shared/brief-llm-core.js](scripts/shared/brief-llm-core.js)
- [server/_shared/llm.ts](server/_shared/llm.ts)
- [server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts](server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts)
- [server/worldmonitor/market/v1/analyze-stock.ts](server/worldmonitor/market/v1/analyze-stock.ts)
- [server/worldmonitor/market/v1/premium-stock-store.ts](server/worldmonitor/market/v1/premium-stock-store.ts)
- [shared/brief-llm-core.d.ts](shared/brief-llm-core.d.ts)
- [shared/brief-llm-core.js](shared/brief-llm-core.js)
- [tests/brief-llm-core.test.mjs](tests/brief-llm-core.test.mjs)
- [tests/brief-llm.test.mjs](tests/brief-llm.test.mjs)
- [tests/brief-why-matters-analyst.test.mjs](tests/brief-why-matters-analyst.test.mjs)
- [tests/forecast-llm-flash-routing-and-timeout.test.mjs](tests/forecast-llm-flash-routing-and-timeout.test.mjs)
- [tests/llm-usage-telemetry.test.mts](tests/llm-usage-telemetry.test.mts)
- [tests/market-implications-budget-starve.test.mjs](tests/market-implications-budget-starve.test.mjs)
- [tests/market-implications-seed-health.test.mjs](tests/market-implications-seed-health.test.mjs)
- [tests/shared-llm.test.mts](tests/shared-llm.test.mts)
- [tests/stock-dividend-profile.test.mts](tests/stock-dividend-profile.test.mts)

</details>



This page documents the 4-tier summarization architecture of World Monitor, covering the prioritized provider chain (Ollama, Groq, OpenRouter, T5), API key management, regional routing, and the prompt engineering pipeline used for intelligence briefings and market analysis.

---

## 4-Tier Fallback Chain

The system implements a prioritized chain for text summarization and intelligence enrichment. If a tier is unavailable (missing API key, disabled in settings, or network failure), the system transparently falls back to the next level.

| Priority | Tier | Implementation | Primary Model | Requirement |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Local LLM** | Ollama / LM Studio | `llama3.1:8b` | `OLLAMA_API_URL` |
| **2** | **Cloud (High-Speed)** | Groq | `llama-3.3-70b-versatile` | `GROQ_API_KEY` |
| **3** | **Cloud (Intelligence)**| OpenRouter | `deepseek/deepseek-v4-flash` | `OPENROUTER_API_KEY` |
| **4** | **In-Browser ML** | Transformers.js | `T5-Small` | WebGPU/WASM Support |

Sources: [server/_shared/llm.ts:62-125](), [server/_shared/llm.ts:191-197](), [scripts/lib/brief-llm.mjs:109-110]()

---

## Architecture & Data Flow

The LLM integration spans edge functions for real-time analyst features and backend seeders for long-form briefings.

### System Entity Mapping

**Diagram: Natural Language Space to Code Entity Space**

```mermaid
graph TD
    subgraph "Client_Side" ["Client Application"]
        A["InsightsPanel"] -- "Request Summary" --> B["callLlm()"]
        B -- "Local ML Fallback" --> C["mlWorker.ts"]
    end

    subgraph "Vercel_Edge" ["Vercel Edge Functions"]
        D["brief-why-matters.ts"] -- "POST /api/internal/brief-why-matters" --> E["callLlm()"]
        E -- "1. Try Provider" --> F["getProviderCredentials()"]
        F -- "2. Execute" --> G["External LLM API"]
    end

    subgraph "Railway_Seeder" ["Railway Seeder (Node.js)"]
        H["brief-llm.mjs"] -- "Enrich Brief" --> I["generateWhyMatters()"]
        I -- "4-Layer Degradation" --> J["callAnalystWhyMatters"]
        J -- "RPC" --> D
    end

    B -.-> D
```

Sources: [api/internal/brief-why-matters.ts:49-60](), [scripts/lib/brief-llm.mjs:131-152](), [server/_shared/llm.ts:191-205]()

---

## Implementation Details

### Provider Credential Resolution: `llm.ts`

The `getProviderCredentials` function is the central authority for resolving API endpoints and models. It handles provider-specific logic such as:

*   **Ollama Security**: Implements an `OLLAMA_HOST_ALLOWLIST` (localhost, 127.0.0.1, etc.) to prevent SSRF in cloud deployments [server/_shared/llm.ts:42-76]().
*   **OpenRouter Routing**: Automatically injects `OPENROUTER_PROVIDER_ROUTING` to exclude specific high-latency or China-hosted providers (e.g., Baidu, Alibaba) and sorts by throughput [server/_shared/llm.ts:103-125](), [tests/shared-llm.test.mts:79-111]().
*   **Reasoning Control**: Explicitly disables reasoning tokens for utility calls (like summarization) via the `reasoning: { enabled: false }` body parameter to control costs [server/_shared/llm.ts:120-124]().

### Timeout Handling & Reliability

The system uses a dynamic timeout strategy defined in `_llm-model-timeouts.mjs`.

*   **Attempt Timeouts**: Calls to `deepseek/deepseek-v4-flash` are capped at 15 seconds to trigger rapid fallback if a provider stalls, while reasoning models are permitted longer windows [scripts/_llm-model-timeouts.mjs:20-35](), [tests/shared-llm.test.mts:42-48]().
*   **Error Body Capping**: `readBoundedErrorBody` limits error response reading to ~1024 characters to prevent slow error streams from delaying the fallback chain [server/_shared/llm.ts:151-167]().
*   **Budget Management**: For long-running seeders, the system tracks a `run-budget`. If upstream stages consume the budget, tail stages like `market_implications` will skip LLM calls to prevent system-wide health degradation [tests/market-implications-budget-starve.test.mjs:56-90]().

Sources: [server/_shared/llm.ts:146-167](), [scripts/_llm-model-timeouts.mjs:20-35](), [tests/market-implications-budget-starve.test.mjs:5-11]()

---

## Prompt Engineering & Sanitization

### Editorial Enrichment: `brief-llm-core.js`

The "Why Matters" enrichment uses a specialized pipeline to generate editorial prose:

1.  **Sanitization**: `sanitizeForPrompt` strips potentially hostile injection vectors from RSS headlines and descriptions [server/_shared/llm-sanitize.js:1-10](), [scripts/lib/brief-llm.mjs:83-92]().
2.  **Grounding**: A `briefDateLine` is injected into every prompt to prevent the LLM from hallucinating dates based on training data priors [shared/brief-llm-core.js:52-61]().
3.  **Validation**: The `parseWhyMatters` function enforces strict length constraints (30–400 chars) and checks for `hasTerminalPunctuation` to ensure the output is a complete sentence [shared/brief-llm-core.js:111-123]().

### Output Post-Processing

To maintain a clean UI, the system aggressively strips reasoning artifacts:
*   **`stripThinkingTags`**: Uses regex to remove `<think>`, `<reasoning>`, `<reflection>`, and `<|begin_of_thought|>` blocks, including handling for unterminated tags [server/_shared/llm.ts:169-188]().

Sources: [shared/brief-llm-core.js:21-31](), [shared/brief-llm-core.js:95-101](), [server/_shared/llm.ts:169-188]()

---

## Intelligence & Market Integration

The LLM chain is utilized by high-level analysis services:

*   **Stock Analysis**: `analyze-stock.ts` uses `callLlm` to generate an `AiOverlay`, summarizing technical indicators and news sentiment for specific tickers [server/worldmonitor/market/v1/analyze-stock.ts:69-81]().
*   **Brief Synthesis**: `brief-llm.mjs` orchestrates the `generateWhyMatters` and `generateDigestProse` calls, using deterministic hashing (`hashBriefStory`) to cache results in Upstash Redis [scripts/lib/brief-llm.mjs:152-180](), [shared/brief-llm-core.js:157-178]().

**Diagram: Brief Enrichment Cache Flow**

```mermaid
graph LR
    subgraph "Input" ["Input Story"]
        S1["Headline/Source/Desc"]
    end

    subgraph "Processing" ["LLM Pipeline"]
        P1["hashBriefStory()"] -- "Async SHA-256" --> P2["16-char Hex Hash"]
        P2 -- "Cache Key" --> P3["Upstash Redis"]
    end

    subgraph "Execution" ["LLM Call"]
        E1["callLlm()"] -- "Result" --> E2["parseWhyMatters()"]
        E2 -- "Valid?" --> P3
    end

    S1 --> P1
    P3 -- "Miss" --> E1
    P3 -- "Hit" --> Result["Editorial Prose"]
```

Sources: [shared/brief-llm-core.js:157-178](), [scripts/lib/brief-llm.mjs:128-152](), [api/internal/brief-why-matters.ts:117-128]()

---

# Page: Summarization & Context Engineering

# Summarization & Context Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/chat-analyst.ts](api/chat-analyst.ts)
- [api/internal/brief-why-matters.ts](api/internal/brief-why-matters.ts)
- [docs/plans/2026-03-29-001-feat-gold-layer-commodity-variant-plan.md](docs/plans/2026-03-29-001-feat-gold-layer-commodity-variant-plan.md)
- [scripts/lib/brief-llm.mjs](scripts/lib/brief-llm.mjs)
- [scripts/shared/brief-llm-core.d.ts](scripts/shared/brief-llm-core.d.ts)
- [scripts/shared/brief-llm-core.js](scripts/shared/brief-llm-core.js)
- [scripts/shared/commodities.json](scripts/shared/commodities.json)
- [server/_shared/llm-sanitize.d.ts](server/_shared/llm-sanitize.d.ts)
- [server/_shared/llm-sanitize.js](server/_shared/llm-sanitize.js)
- [server/worldmonitor/intelligence/v1/brief-story-context.ts](server/worldmonitor/intelligence/v1/brief-story-context.ts)
- [server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts](server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts)
- [server/worldmonitor/intelligence/v1/chat-analyst-actions.ts](server/worldmonitor/intelligence/v1/chat-analyst-actions.ts)
- [server/worldmonitor/intelligence/v1/chat-analyst-context.ts](server/worldmonitor/intelligence/v1/chat-analyst-context.ts)
- [server/worldmonitor/intelligence/v1/chat-analyst-prompt.ts](server/worldmonitor/intelligence/v1/chat-analyst-prompt.ts)
- [server/worldmonitor/news/v1/_shared.ts](server/worldmonitor/news/v1/_shared.ts)
- [server/worldmonitor/news/v1/summarize-article.ts](server/worldmonitor/news/v1/summarize-article.ts)
- [shared/agent-bus-actions.ts](shared/agent-bus-actions.ts)
- [shared/brief-llm-core.d.ts](shared/brief-llm-core.d.ts)
- [shared/brief-llm-core.js](shared/brief-llm-core.js)
- [shared/commodities.json](shared/commodities.json)
- [shared/mining-sites.js](shared/mining-sites.js)
- [src/app/agent-bus-applier.ts](src/app/agent-bus-applier.ts)
- [src/components/ChatAnalystPanel.ts](src/components/ChatAnalystPanel.ts)
- [src/utils/analyst-markdown.ts](src/utils/analyst-markdown.ts)
- [src/utils/summary-cache-key.ts](src/utils/summary-cache-key.ts)
- [tests/brief-llm-core.test.mjs](tests/brief-llm-core.test.mjs)
- [tests/brief-llm.test.mjs](tests/brief-llm.test.mjs)
- [tests/brief-why-matters-analyst.test.mjs](tests/brief-why-matters-analyst.test.mjs)
- [tests/chat-analyst-panel-unlock.test.mts](tests/chat-analyst-panel-unlock.test.mts)
- [tests/chat-analyst.test.mts](tests/chat-analyst.test.mts)
- [tests/helpers/chat-analyst-panel-harness.mjs](tests/helpers/chat-analyst-panel-harness.mjs)
- [tests/llm-sanitize.test.mjs](tests/llm-sanitize.test.mjs)
- [tests/summarize-reasoning.test.mjs](tests/summarize-reasoning.test.mjs)
- [tests/summary-cache-key.test.mts](tests/summary-cache-key.test.mts)

</details>



## Purpose and Scope

This document documents the AI summarization pipeline and context engineering systems. These systems transform raw news headlines, military telemetry, and geographic intelligence signals into structured prompts for LLM-based analysis. Key features include story selection, variant-aware prompting (e.g., Tech vs. Geopolitical), multi-signal context injection, and automated cleanup of LLM "reasoning" leaks.

For the underlying fallback chain (Ollama → Groq → OpenRouter → Browser T5), see **8.2 LLM Integration & 4-Tier Fallback Chain**. For browser-based ML model implementation, see **8.1 ML Worker & Browser-Side AI**.

---

## System Overview

The summarization system operates in four stages: (1) story selection and deduplication, (2) context aggregation from intelligence services, (3) prompt engineering with variant-specific templates, and (4) LLM inference with multi-tier caching and output sanitization.

### Context Engineering & Data Flow

```mermaid
graph TD
    subgraph "Data Ingestion [api/internal/brief-why-matters.ts]"
        STORY["StoryPayload<br/>Headline/Source/Threat"]
        DESC["Story Description<br/>Contextual Grounding"]
    end
    
    subgraph "Context Synthesis [server/worldmonitor/intelligence/v1/chat-analyst-context.ts]"
        WBRIEF["buildWorldBrief()<br/>Sanitized Situational Summary"]
        RISK["buildRiskScores()<br/>Top 15 Country CII Scores"]
        FORECAST["buildForecasts()<br/>Active Predictions & Probabilities"]
        ANALYST_CTX["AnalystContext Object<br/>Aggregated Intelligence"]
    end
    
    subgraph "Prompt Engineering [server/worldmonitor/news/v1/_shared.ts]"
        DEDUP["deduplicateHeadlines()<br/>Jaccard Similarity"]
        PROMPT_BUILD["buildArticlePrompts()<br/>System + User Prompts"]
        DATE_GROUND["briefDateLine()<br/>Date-Grounding Guard"]
    end
    
    subgraph "LLM Execution [server/worldmonitor/news/v1/summarize-article.ts]"
        CACHE_KEY["getCacheKey()<br/>Deterministic Input Hash"]
        LLM_CALL["summarizeArticle RPC<br/>Multi-Provider LLM"]
        STRIP["stripThinkingTags()<br/>Reasoning Removal"]
    end
    
    STORY --> WBRIEF
    DESC --> WBRIEF
    WBRIEF --> ANALYST_CTX
    RISK --> ANALYST_CTX
    FORECAST --> ANALYST_CTX
    
    ANALYST_CTX --> PROMPT_BUILD
    DEDUP --> PROMPT_BUILD
    DATE_GROUND --> PROMPT_BUILD
    
    PROMPT_BUILD --> CACHE_KEY
    CACHE_KEY --> LLM_CALL
    LLM_CALL --> STRIP
```

**Sources**: [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:81-107](), [server/worldmonitor/news/v1/summarize-article.ts:63-100](), [shared/brief-llm-core.js:157-178]()

---

## World Brief Generation & Enrichment

The system generates high-density intelligence summaries (World Briefs) by combining live news with structured analytical data.

### Analyst Context Aggregation
The `AnalystContext` interface defines the schema for the "Ground Truth" provided to the LLM [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:37-63](). 
*   **buildWorldBrief**: Consolidates `worldBrief` text and `topStories` headlines, applying `sanitizeForPrompt` to prevent instruction-override phrases from untrusted feeds [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:81-107]().
*   **buildRiskScores**: Extracts and sorts the top 15 highest-risk countries based on CII (Country Instability Index) scores [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:109-133]().
*   **buildForecasts**: Injects active geopolitical forecasts and their associated probabilities (e.g., "[Geopolitics] Ukraine ceasefire — 22%") [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:154-171]().

### The "Why Matters" Enrichment
Individual stories in the brief are enriched with a one-sentence editorial blurb explaining regional stakes.
*   **Graceful Degradation**: The `generateWhyMatters` function uses a four-layer fallback: Analyst edge endpoint → Cached envelope → Direct Gemini chain → Baseline stub [scripts/lib/brief-llm.mjs:129-152]().
*   **Grounding**: To prevent hallucinations, the system uses `leadGroundsAgainstStory` to verify that the generated summary shares at least one anchor token with the source headline [scripts/lib/brief-llm.mjs:50-56]().

**Sources**: [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:37-171](), [scripts/lib/brief-llm.mjs:129-152](), [shared/brief-llm-core.js:21-26]()

---

## Variant-Aware Prompting

The `buildArticlePrompts` utility generates specialized instructions based on the application variant (Full, Tech, Finance) and requested mode (Brief, Analysis, Translate) [server/worldmonitor/news/v1/_shared.ts:37-53]().

### Variant Logic Table

| Variant | Focus Area | Instruction Logic |
|---------|------------|-------------------|
| **Tech** | Technology & Startups | "IGNORE political news... Lead with company/product name" [server/worldmonitor/news/v1/_shared.ts:81-92]() |
| **Full** | Geopolitics & Conflict | "Lead with WHAT happened and WHERE... Start directly with the subject" [server/worldmonitor/news/v1/_shared.ts:94-105]() |
| **Finance** | Markets & Macro | Handled via `market` domain focus in `ChatAnalystPanel` [src/components/ChatAnalystPanel.ts:29-41]() |

### Context Grounding
When `bodies` (RSS descriptions) are available, the prompt interleaves them as `Context: <body>` under each headline. This forces the LLM to ground its summary on the article content rather than hallucinating from the headline alone [server/worldmonitor/news/v1/_shared.ts:57-70]().

**Sources**: [server/worldmonitor/news/v1/_shared.ts:37-135](), [src/components/ChatAnalystPanel.ts:27-41]()

---

## Context Construction & Sanitization

To defend against prompt injection (Issue #3724), all untrusted text from news feeds undergoes strict sanitization before being placed in a system prompt.

### Sanitization Tiers
1.  **sanitizeForPrompt**: The most aggressive tier, used for any string feeding into an LLM's system prompt. It mangles potential instruction-override phrases [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:2-10]().
2.  **sanitizeHeadlinesLight**: Strips structural delimiters and control characters but preserves semantic phrases for display surfaces [server/worldmonitor/news/v1/summarize-article.ts:80-84]().

### Date Grounding
The `briefDateLine` function appends a "today is [ISO-DATE]" instruction to every prompt. This prevents models from guessing years or stating contradictory dates based on their training data priors [shared/brief-llm-core.js:52-61]().

### Reasoning & Preamble Removal
The `summarizeArticle` handler detects and strips model meta-commentary:
*   **Reasoning Blocks**: `stripThinkingTags` removes `<thought>` or `<|thinking|>` tags [server/worldmonitor/news/v1/summarize-article.ts:18]().
*   **Narration Detection**: The `TASK_NARRATION` regex identifies phrases like "I will summarize..." or "The instructions state...", which are then rejected in brief mode [server/worldmonitor/news/v1/summarize-article.ts:50-56]().

**Sources**: [server/worldmonitor/intelligence/v1/chat-analyst-context.ts:2-10](), [server/worldmonitor/news/v1/summarize-article.ts:50-56](), [shared/brief-llm-core.js:52-61]()

---

## Headline Deduplication & Caching

### Jaccard Similarity Deduplication
The `deduplicateHeadlines` utility (imported into `_shared.ts`) ensures the LLM does not process redundant information from multiple sources covering the same event [server/worldmonitor/news/v1/_shared.ts:29]().

### Cache Key Engineering
The `getCacheKey` function creates a deterministic 52-bit FNV-1a hash of the following inputs to ensure cache hits across identical requests [src/utils/summary-cache-key.ts:1-20]():
*   Headlines (bounded to 10 max)
*   Mode (Brief/Analysis/Translate)
*   Sanitized Geo-Context
*   Site Variant & Language
*   Optional Article Bodies

The resulting key is used for a 24-hour Redis cache entry (`CACHE_TTL_SECONDS = 86400`) [server/worldmonitor/news/v1/_shared.ts:5]().

**Sources**: [server/worldmonitor/news/v1/_shared.ts:5-29](), [server/worldmonitor/news/v1/summarize-article.ts:72-100](), [src/utils/summary-cache-key.ts:1-20]()

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-worker.yml](.github/workflows/deploy-worker.yml)
- [api/_cors.js](api/_cors.js)
- [api/_cors.test.mjs](api/_cors.test.mjs)
- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [api/youtube/embed.js](api/youtube/embed.js)
- [api/youtube/embed.test.mjs](api/youtube/embed.test.mjs)
- [docs/api/EconomicService.openapi.json](docs/api/EconomicService.openapi.json)
- [docs/api/EconomicService.openapi.yaml](docs/api/EconomicService.openapi.yaml)
- [docs/solutions/2026-07-16-bootstrap-kv-verify.md](docs/solutions/2026-07-16-bootstrap-kv-verify.md)
- [proto/worldmonitor/economic/v1/service.proto](proto/worldmonitor/economic/v1/service.proto)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [public/wm-widget-sandbox.html](public/wm-widget-sandbox.html)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/cors.ts](server/cors.ts)
- [server/gateway.ts](server/gateway.ts)
- [server/worldmonitor/economic/v1/handler.ts](server/worldmonitor/economic/v1/handler.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/generated/client/worldmonitor/economic/v1/service_client.ts](src/generated/client/worldmonitor/economic/v1/service_client.ts)
- [src/generated/server/worldmonitor/economic/v1/service_server.ts](src/generated/server/worldmonitor/economic/v1/service_server.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/shared/public-rpc-cache.ts](src/shared/public-rpc-cache.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/cors-fail-closed.test.mts](tests/cors-fail-closed.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/gateway-cdn-origin-policy.test.mts](tests/gateway-cdn-origin-policy.test.mts)
- [tests/gateway-required-bbox.test.mts](tests/gateway-required-bbox.test.mts)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [workers/api-cors-preflight/index.test.mjs](workers/api-cors-preflight/index.test.mjs)
- [workers/api-cors-preflight/kv-serve.test.mjs](workers/api-cors-preflight/kv-serve.test.mjs)
- [workers/api-cors-preflight/package.json](workers/api-cors-preflight/package.json)
- [workers/api-cors-preflight/src/index.js](workers/api-cors-preflight/src/index.js)
- [workers/api-cors-preflight/src/kv-serve-mode.js](workers/api-cors-preflight/src/kv-serve-mode.js)
- [workers/api-cors-preflight/src/kv-serve.js](workers/api-cors-preflight/src/kv-serve.js)
- [workers/api-cors-preflight/src/kv-shadow.js](workers/api-cors-preflight/src/kv-shadow.js)
- [workers/api-cors-preflight/wrangler.toml](workers/api-cors-preflight/wrangler.toml)

</details>



## Purpose and Scope

This page describes the server-side infrastructure that powers World Monitor, consisting of a **Vercel edge function layer** for RPC handling and a **Railway relay server** for long-lived data ingestion and regional proxying. It explains their respective responsibilities, authentication mechanisms, and how they cooperate on tasks like data seeding and RSS proxying.

- For the full RPC gateway request pipeline, see [Edge Functions Architecture](#9.1).
- For the theater posture endpoint specifically, see [Theater Posture API & Military Services](#9.2).
- For a complete reference to the relay server's endpoints, see [Railway Relay Server](#9.3).
- For the system health and staleness monitoring logic, see [Health Monitoring & System Status](#9.4).
- For the notification delivery pipeline, see [Notifications & Alert Delivery](#9.5).

---

## Two-Tier Server Architecture

The backend is split across two independent server environments with complementary roles:

| Feature | Vercel Edge Functions | Railway Relay (`ais-relay.cjs`) |
|---|---|---|
| **Runtime** | Vercel edge runtime (`runtime: 'edge'`) [api/health.js:13]() | Node.js, long-running process [scripts/ais-relay.cjs:1-10]() |
| **Lifecycle** | Stateless, per-request [server/gateway.ts:8-10]() | Stateful, persistent background loops [scripts/ais-relay.cjs:122-125]() |
| **Primary role** | RPC gateway, AI proxying, RSS proxy [server/gateway.ts:4-7]() | AIS/OREF/Telegram polling, WebSocket hub [scripts/ais-relay.cjs:3-5]() |
| **Auth inbound** | `validateApiKey()` [api/_api-key.js:1-30]() | `isAuthorizedRequest()` [scripts/ais-relay.cjs:791-814]() |
| **Rate limiting** | `checkRateLimit()` (60 req/min) [server/gateway.ts:23-27]() | `consumeRateLimit()` (per route group) [scripts/ais-relay.cjs:101-107]() |
| **Persistence** | Redis (via Upstash REST) [api/health.js:10]() | Redis + In-memory state [scripts/ais-relay.cjs:82-84]() |

**System-Level Architecture (Code Entities)**

```mermaid
graph TD
    subgraph "Client (Browser or Desktop)"
        FE["Frontend Services\nsrc/services/"]
        RPC_C["EconomicServiceClient\nsrc/services/economic/index.ts"]
    end

    subgraph "Vercel Edge Functions"
        GW["server/gateway.ts\ncreateDomainGateway()"]
        H_HANDLER["server/worldmonitor/economic/v1/handler.ts"]
        RSS_FN["api/rss-proxy.js\nhandler()"]
        HEALTH["api/health.js\nBOOTSTRAP_KEYS"]
        BOOT["api/bootstrap.js\ngetCachedJsonBatch()"]
    end

    subgraph "Railway scripts/ais-relay.cjs"
        AIS_LOOP["WebSocket upstream\nupstreamQueue[]"]
        OREF_LOOP["orefFetchAlerts()\nIsrael Proxy"]
        TG_LOOP["pollTelegramOnce()\nGramJS Client"]
        HTTP_SRV["HTTP server\nconsumeRateLimit()"]
        REDIS["upstashGet() / upstashSet()\nUpstash Redis"]
    end

    subgraph "External Sources"
        AISSTREAMIO["aisstream.io WebSocket"]
        OREF_SRC["oref.org.il\nvia curl + proxy"]
        TG_API["Telegram MTProto"]
        FRED["FRED API\nSt. Louis Fed"]
    end

    RPC_C -->|"RPC calls"| GW
    GW --> H_HANDLER
    FE -->|"feed fetches"| RSS_FN
    FE -->|"/ais/snapshot /oref/alerts"| HTTP_SRV
    FE -->|"/api/bootstrap"| BOOT
    RSS_FN -->|"fallback /rss?url="| HTTP_SRV
    H_HANDLER -->|"Redis / Upstream"| FRED
    GW -->|"Redis Cache"| REDIS
    BOOT -->|"Batch Read"| REDIS
    HTTP_SRV --> REDIS
    AISSTREAMIO --> AIS_LOOP
    OREF_SRC --> OREF_LOOP
    TG_API --> TG_LOOP
```

Sources: [scripts/ais-relay.cjs:1-110](), [api/health.js:7-89](), [server/gateway.ts:1-10](), [api/bootstrap.js:37-54](), [api/seed-health.js:19-85]()

---

## Vercel Edge Functions

### Unified RPC Gateway
The backend uses a domain-driven routing structure where each major category (e.g., `economic`, `military`, `aviation`) has its own Vercel Edge Function. These call `createDomainGateway(routes)` to apply standard middleware.

- **Request Pipeline**: Handles CORS, API key validation, and rate limiting before routing to specific domain handlers like `EconomicServiceClient` [server/gateway.ts:1-20]().
- **Caching**: Implements a multi-tier cache strategy (`fast`, `medium`, `slow`, `static`, `daily`) using `Cache-Control` and `CDN-Cache-Control` headers [server/gateway.ts:126-160]().
- **Service Definitions**: Over 30 services are defined using Protobuf, generating server stubs for consistent type safety [docs/api/EconomicService.openapi.yaml:1-20]().

### RSS Proxy
`api/rss-proxy.js` fetches RSS/Atom feeds server-side to bypass browser CORS restrictions.
- **Security**: Enforces an `ALLOWED_DOMAINS` list [scripts/ais-relay.cjs:49]().
- **Resilience**: Attempts a direct fetch first; if blocked, it falls back to the Railway relay server.

### Health Monitoring & Bootstrap
The `api/health.js` and `api/seed-health.js` endpoints monitor the freshness of data in Redis.
- **Staleness Tracking**: Defines `BOOTSTRAP_KEYS` (keys loaded on app startup) such as `earthquakes`, `outages`, and `marketQuotes` with specific `maxStaleMin` thresholds [api/health.js:71-140]().
- **Seed Metadata**: Tracks the health of background seeding processes via `SEED_DOMAINS` which maps logical domains to their metadata keys (e.g., `seed-meta:seismology:earthquakes`) and expected intervals [api/seed-health.js:19-85]().
- **Bootstrap Hydration**: `api/bootstrap.js` provides a batched retrieval mechanism for the frontend to hydrate its initial state in two tiers: `fast` and `slow` [api/bootstrap.js:37-54]().

Sources: [server/gateway.ts:1-140](), [api/health.js:71-140](), [api/seed-health.js:19-85](), [api/bootstrap.js:37-54](), [server/_shared/cache-keys.ts:73-108]()

---

## Railway Relay Server

The `scripts/ais-relay.cjs` server handles long-lived connections and regional-specific egress that Vercel's ephemeral environment cannot support.

### AIS Maritime Data
Maintains a persistent WebSocket connection to `aisstream.io` to track global vessel movements [scripts/ais-relay.cjs:55-57]().
- **Backpressure**: Implements a sophisticated queue management system with high (`UPSTREAM_QUEUE_HIGH_WATER`) and low water marks to prevent memory exhaustion [scripts/ais-relay.cjs:66-74]().
- **Snapshot API**: Serves snapshots of the maritime state to clients via HTTP, capped at `MAX_VESSELS` (default 20,000) [scripts/ais-relay.cjs:65-82]().

### Regional Intelligence & Polling
- **OREF (Israel)**: Polls Israeli Home Front Command siren alerts (`OREF_ALERTS_URL`) via an Israeli residential proxy to bypass geo-blocking [scripts/ais-relay.cjs:119-122]().
- **Upstash Persistence**: Persists OREF history across relay restarts using Upstash Redis keys like `relay:oref:history:v1` [scripts/ais-relay.cjs:121-122]().
- **Rate Limiting**: Enforces independent rate limits for different upstream providers (e.g., OpenSky, OREF, RSS) to protect infrastructure and API keys [scripts/ais-relay.cjs:101-107]().

Sources: [scripts/ais-relay.cjs:55-82](), [scripts/ais-relay.cjs:101-122](), [scripts/ais-relay.cjs:66-74]()

---

## Data Seeding Pipeline

The backend relies on periodic "seeding" scripts (often run as Railway crons) to populate Redis with external data. This decouples slow external APIs from fast client requests.

| Script | Domain | Key Entity |
|---|---|---|
| `api/seed-health.js` | `infra` | `seed-meta:*` tracking [api/seed-health.js:19-85]() |
| `scripts/ais-relay.cjs` | `maritime` | `relay:oref:history:v1` [scripts/ais-relay.cjs:121-122]() |
| `server/_shared/cache-keys.ts` | `shared` | `STORY_TRACK_KEY` and `CII_RISK_SCORE_CACHE_KEYS` [server/_shared/cache-keys.ts:13-77]() |

**Seeding Flow (Code Entities)**

```mermaid
graph LR
    subgraph "Railway Cron / Loop"
        SEED["seed-*.mjs\nScripts"]
    end
    
    subgraph "Upstash Redis"
        R_DATA["market:stocks-bootstrap:v1"]
        R_META["seed-meta:market:stocks"]
    end

    subgraph "Vercel API"
        H_API["api/health.js\nBOOTSTRAP_KEYS"]
        B_API["api/bootstrap.js\ngetCachedJsonBatch()"]
    end

    SEED -->|"write data"| R_DATA
    SEED -->|"write timestamp"| R_META
    H_API -->|"check staleness"| R_META
    B_API -->|"read batch"| R_DATA
```

Sources: [api/seed-health.js:19-85](), [api/bootstrap.js:37-54](), [server/_shared/cache-keys.ts:73-108](), [api/health.js:71-140]()

---

# Page: Edge Functions Architecture

# Edge Functions Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-worker.yml](.github/workflows/deploy-worker.yml)
- [api/_cors.js](api/_cors.js)
- [api/_cors.test.mjs](api/_cors.test.mjs)
- [api/_rate-limit.js](api/_rate-limit.js)
- [api/_rate-limit.test.mjs](api/_rate-limit.test.mjs)
- [api/youtube/embed.js](api/youtube/embed.js)
- [api/youtube/embed.test.mjs](api/youtube/embed.test.mjs)
- [docs/api/EconomicService.openapi.json](docs/api/EconomicService.openapi.json)
- [docs/api/EconomicService.openapi.yaml](docs/api/EconomicService.openapi.yaml)
- [docs/solutions/2026-07-16-bootstrap-kv-verify.md](docs/solutions/2026-07-16-bootstrap-kv-verify.md)
- [proto/worldmonitor/economic/v1/service.proto](proto/worldmonitor/economic/v1/service.proto)
- [public/wm-widget-sandbox.html](public/wm-widget-sandbox.html)
- [server/__tests__/gateway-summarize-article-security.test.ts](server/__tests__/gateway-summarize-article-security.test.ts)
- [server/_shared/rate-limit.ts](server/_shared/rate-limit.ts)
- [server/cors.ts](server/cors.ts)
- [server/gateway.ts](server/gateway.ts)
- [server/worldmonitor/economic/v1/handler.ts](server/worldmonitor/economic/v1/handler.ts)
- [src/generated/client/worldmonitor/economic/v1/service_client.ts](src/generated/client/worldmonitor/economic/v1/service_client.ts)
- [src/generated/server/worldmonitor/economic/v1/service_server.ts](src/generated/server/worldmonitor/economic/v1/service_server.ts)
- [src/services/summarization.ts](src/services/summarization.ts)
- [src/services/summarize-gate.ts](src/services/summarize-gate.ts)
- [src/shared/public-rpc-cache.ts](src/shared/public-rpc-cache.ts)
- [tests/cors-fail-closed.test.mts](tests/cors-fail-closed.test.mts)
- [tests/gateway-cdn-origin-policy.test.mts](tests/gateway-cdn-origin-policy.test.mts)
- [tests/gateway-required-bbox.test.mts](tests/gateway-required-bbox.test.mts)
- [tests/rate-limit.test.mts](tests/rate-limit.test.mts)
- [tests/summarize-entitlement-gate.test.mts](tests/summarize-entitlement-gate.test.mts)
- [workers/api-cors-preflight/index.test.mjs](workers/api-cors-preflight/index.test.mjs)
- [workers/api-cors-preflight/kv-serve.test.mjs](workers/api-cors-preflight/kv-serve.test.mjs)
- [workers/api-cors-preflight/package.json](workers/api-cors-preflight/package.json)
- [workers/api-cors-preflight/src/index.js](workers/api-cors-preflight/src/index.js)
- [workers/api-cors-preflight/src/kv-serve-mode.js](workers/api-cors-preflight/src/kv-serve-mode.js)
- [workers/api-cors-preflight/src/kv-serve.js](workers/api-cors-preflight/src/kv-serve.js)
- [workers/api-cors-preflight/src/kv-shadow.js](workers/api-cors-preflight/src/kv-shadow.js)
- [workers/api-cors-preflight/wrangler.toml](workers/api-cors-preflight/wrangler.toml)

</details>



This document covers the Vercel Edge Functions layer, including the `sebufApiPlugin` routing system, standalone API endpoints, protobuf-based service handlers, CORS policies, and the Railway relay fallback mechanism. For information about the Railway relay server itself (Telegram polling, AIS WebSocket hub, OREF alerts), see [9.3 Railway Relay Server](). For client-side API consumption and runtime fetch patching, see [10.4 Desktop vs Web Runtime Differences]().

---

## Overview

World Monitor deploys **60+ Vercel Edge Functions** split into two architectural patterns:

| Pattern | Count | Examples | Routing |
|---------|-------|----------|---------|
| **Standalone Functions** | 25+ | `rss-proxy.js`, `health.js`, `reverse-geocode.js`, `version.js` | Direct file mapping (`/api/rss-proxy` → `api/rss-proxy.js`) |
| **sebuf-routed Services** | 30+ | Economic, Seismology, Aviation, Maritime, Cyber, etc. | Single catch-all gateway (`/api/[...catch-all].js`) routing to domain handlers |

**Key Design Goals:**
- **Minimize cold starts** — Splitting domains into separate edge functions cuts cold-start cost by ~20× as Vercel bundles only the code for one domain per function. [server/gateway.ts:8-10]()
- **Type safety** — Protobuf contracts generate TypeScript clients and server interfaces. [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-5]()
- **Cache Tiers** — Centralized cache definitions (`fast`, `medium`, `slow`, `static`, `daily`) map RPC paths to specific TTLs. [server/gateway.ts:126-145]()
- **Local dev parity** — `sebufApiPlugin` emulates production routing in the Vite dev server.

**Sources:** [server/gateway.ts:1-10](), [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-5](), [server/gateway.ts:126-145]()

---

## Edge Function Request Flow

The following diagram illustrates the path of a request from the client through the Vercel Edge network to the final data source or cache.

**Request Flow: Natural Language to Code Entities**

```mermaid
graph TB
    Client["Client (Browser/Desktop)"]
    Vercel["Vercel Edge Network"]
    
    subgraph "Standalone Entry Points (api/*.js)"
        RSSProxy["api/rss-proxy.js"]
        Health["api/health.js"]
    end

    subgraph "sebuf Gateway Pattern"
        CatchAll["api/[...catch-all].ts"]
        Gateway["server/gateway.ts<br/>createDomainGateway()"]
        Router["server/router.ts<br/>createRouter()"]
        EconomicHandler["server/worldmonitor/economic/v1/handler.ts<br/>economicHandler"]
    end
    
    subgraph "Shared Middleware (server/gateway.ts)"
        CORS["server/cors.ts<br/>getCorsHeaders()"]
        Auth["server/_shared/auth-session.ts<br/>resolveClerkSession()"]
        TierCheck["server/_shared/entitlement-check.ts<br/>checkEntitlementDetailed()"]
        RateLimit["server/_shared/rate-limit.ts<br/>checkRateLimit()"]
    end

    subgraph "Data & Cache"
        Upstash["Upstash Redis"]
        Railway["Railway Relay Server"]
    end
    
    Client -->|"GET /api/rss-proxy"| RSSProxy
    Client -->|"GET /api/economic/v1/get-fred-series"| CatchAll
    
    RSSProxy --> CORS
    CatchAll --> Gateway
    Gateway --> Router
    Router --> EconomicHandler
    
    Gateway --> Auth
    Gateway --> TierCheck
    Gateway --> RateLimit
    
    EconomicHandler --> Upstash
```

**Request Lifecycle:**

1.  **Origin Check**: `isDisallowedOrigin()` validates against the allowlist in `server/cors.ts`. [server/gateway.ts:13]()
2.  **Auth & Entitlement**: `resolveClerkSession()` identifies the user, and `checkEntitlementDetailed()` verifies if the user has the required tier for the requested RPC. [server/gateway.ts:31-32]()
3.  **Rate Limiting**: `checkRateLimit()` and `checkEndpointRateLimit()` enforce limits via Upstash Redis. [server/gateway.ts:23-24]()
4.  **Routing**: The gateway delegates to domain handlers (e.g., `economicHandler`) using `createRouter()`. [server/gateway.ts:12](), [server/worldmonitor/economic/v1/handler.ts:1-10]()
5.  **Projection**: `projectJsonResponse` applies server-side JMESPath filtering if requested by the client. [server/gateway.ts:29]()

**Sources:** [server/gateway.ts:12-32](), [server/cors.ts:62-84](), [server/_shared/rate-limit.ts:27-45]()

---

## sebuf API Plugin System

The `sebufApiPlugin` bridges local development and production by intercepting `/api/{domain}/v1/*` requests in the Vite dev server and routing them through the same handler pipeline as the Vercel gateway.

**Plugin Architecture: Development Emulation**

```mermaid
graph LR
    ViteServer["Vite Dev Server"]
    Plugin["sebufApiPlugin()"]
    
    subgraph "Local Execution Context"
        GatewayMod["server/gateway.ts<br/>createDomainGateway()"]
        EconomicSvc["server/worldmonitor/economic/v1/handler.ts"]
        SeismologySvc["server/worldmonitor/seismology/v1/handler.ts"]
    end
    
    ViteServer --> Plugin
    Plugin --> GatewayMod
    GatewayMod --> EconomicSvc
    GatewayMod --> SeismologySvc
```

**Key Features:**
- **Dynamic Routing**: Emulates the production catch-all behavior locally using `createRouter`. [server/gateway.ts:12]()
- **Protobuf Integration**: Handles the serialization/deserialization logic required by service handlers defined in `.proto` files. [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-3]()
- **Local Dev Health**: `maybeAttachDevHealthHeader` adds diagnostic headers when running in non-production environments. [server/gateway.ts:82]()

**Sources:** [server/gateway.ts:12](), [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-3](), [server/gateway.ts:82]()

---

## Service Endpoints & Handlers

World Monitor implements 50+ service endpoints. These are organized into domain-specific handlers that utilize shared utilities for caching and circuit breaking.

### Economic Service (`economic/v1`)
Aggregates macroeconomic data from FRED, World Bank, BIS, and EIA.
- **Key Function**: `GetFredSeries` retrieves time series data from Federal Reserve Economic Data. [docs/api/EconomicService.openapi.yaml:11-17]()
- **Batching**: `GetFredSeriesBatch` allows fetching multiple indicators (VIX, Unemployment, Fed Funds) in a single RPC. [src/generated/server/worldmonitor/economic/v1/service_server.ts:268-277]()
- **Data Types**: Supports `BisPolicyRate`, `EcbFxRate`, and `CrudeInventoryWeek` (EIA). [docs/api/EconomicService.openapi.json:1-10]()

### Summarization Service
Handles article summarization with a robust fallback chain.
- **Chain Logic**: `ollama` -> `groq` -> `openrouter` -> `browser` (T5). [src/services/summarization.ts:4-8]()
- **Gating**: Spend is premium-gated server-side; client-side `hasPremiumAccess` prevents doomed RPCs. [src/services/summarization.ts:74-82]()
- **Circuit Breaker**: `summaryBreaker` tracks failures and applies cooldowns. [src/services/summarization.ts:83]()

### Standalone Endpoints (`api/*.js`)
Legacy or utility endpoints that operate outside the sebuf routing system.
- **YouTube Embed**: `api/youtube/embed.js` handles desktop-specific embedding logic.
- **Rate Limit Proxy**: `api/_rate-limit.js` provides shared rate limiting logic for non-sebuf routes. [api/_rate-limit.js:1-13]()

**Sources:** [docs/api/EconomicService.openapi.yaml:11-17](), [src/services/summarization.ts:4-8](), [src/services/summarization.ts:74-83](), [api/_rate-limit.js:1-13]()

---

## CORS & Caching Strategy

### CORS Handling
CORS policies are strictly enforced to protect the API while allowing the World Monitor ecosystem.

- **Allowed Patterns**: Includes `worldmonitor.app`, Vercel previews, and `tauri.localhost` for desktop apps. [api/_cors.js:1-11]()
- **Public CORS**: `getPublicCorsHeaders()` uses `Access-Control-Allow-Origin: *` for public cacheable responses (e.g., seeded data) to eliminate cache fragmentation. [api/_cors.js:85-93]()
- **Cloudflare Preflight**: `workers/api-cors-preflight` short-circuits OPTIONS requests at the edge to reduce Vercel invocation costs. [workers/api-cors-preflight/src/index.js:1-6]()

### Multi-Tier Caching
The system uses a dual-header strategy to optimize for both browser and CDN caching.

- **TIER_HEADERS**: Standard `Cache-Control` for the browser (e.g., `fast` tier is 60s). [server/gateway.ts:136-145]()
- **TIER_CDN_CACHE**: `CDN-Cache-Control` for Vercel's edge cache, overriding standard headers for aggressive caching (e.g., `daily` tier is 86400s). [server/gateway.ts:150-159]()
- **Live Tier**: Special 30s/60s tier for strict freshness contracts like the energy-atlas live-tanker map layer. [server/gateway.ts:131-135]()

**Sources:** [api/_cors.js:1-11](), [api/_cors.js:85-93](), [server/gateway.ts:136-159](), [workers/api-cors-preflight/src/index.js:1-6]()

---

## Rate Limiting & Resilience

### Fail-Closed Posture
Endpoints where the rate limit is the primary abuse defense (LLM, checkout) use a `failClosed: true` posture. If Upstash Redis is unreachable, these return a 503 instead of failing open. [server/_shared/rate-limit.ts:137-147]()

### Client-IP Derivation
To prevent spoofing, `getClientIp` prefers `cf-connecting-ip` only if a valid Cloudflare edge-proof secret is present. [tests/rate-limit.test.mts:86-110]()

**Rate Limiting Components**

```mermaid
graph TD
    Request["Incoming Request"]
    IP["getClientIp()"]
    Policy["getRateLimitPolicy()"]
    Redis["Upstash Redis"]
    
    Request --> IP
    Request --> Policy
    IP --> Limiter["Ratelimit.slidingWindow()"]
    Policy --> Limiter
    Limiter --> Redis
    
    Redis -- "Success" --> Allow["Allow Request"]
    Redis -- "429" --> Reject["Too Many Requests (429)"]
    Redis -- "Error & failClosed" --> Degraded["Service Unavailable (503)"]
```

**Sources:** [server/_shared/rate-limit.ts:137-147](), [tests/rate-limit.test.mts:86-110](), [api/_rate-limit.js:117-170]()

---

# Page: Theater Posture API & Military Services

# Theater Posture API & Military Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/_shared/parse-string-array.ts](server/_shared/parse-string-array.ts)
- [server/worldmonitor/aviation/v1/_avstack-budget.ts](server/worldmonitor/aviation/v1/_avstack-budget.ts)
- [server/worldmonitor/aviation/v1/_shared.ts](server/worldmonitor/aviation/v1/_shared.ts)
- [server/worldmonitor/aviation/v1/get-airport-ops-summary.ts](server/worldmonitor/aviation/v1/get-airport-ops-summary.ts)
- [server/worldmonitor/aviation/v1/get-carrier-ops.ts](server/worldmonitor/aviation/v1/get-carrier-ops.ts)
- [server/worldmonitor/aviation/v1/get-flight-status.ts](server/worldmonitor/aviation/v1/get-flight-status.ts)
- [server/worldmonitor/aviation/v1/list-airport-delays.ts](server/worldmonitor/aviation/v1/list-airport-delays.ts)
- [server/worldmonitor/aviation/v1/list-airport-flights.ts](server/worldmonitor/aviation/v1/list-airport-flights.ts)
- [server/worldmonitor/aviation/v1/track-aircraft.ts](server/worldmonitor/aviation/v1/track-aircraft.ts)
- [server/worldmonitor/military/v1/get-usni-fleet-report.ts](server/worldmonitor/military/v1/get-usni-fleet-report.ts)
- [src/config/airports.ts](src/config/airports.ts)
- [src/config/military.ts](src/config/military.ts)
- [src/services/aviation/index.ts](src/services/aviation/index.ts)
- [src/services/military-flights.ts](src/services/military-flights.ts)
- [src/services/military-vessels.ts](src/services/military-vessels.ts)
- [src/services/wingbits.ts](src/services/wingbits.ts)
- [tests/aviation-budget-cap.test.mjs](tests/aviation-budget-cap.test.mjs)
- [tests/aviation-cache-poison.test.mts](tests/aviation-cache-poison.test.mts)
- [tests/aviation-hydration-path.test.mts](tests/aviation-hydration-path.test.mts)
- [tests/handlers.test.mts](tests/handlers.test.mts)
- [tests/list-airport-delays.test.mjs](tests/list-airport-delays.test.mjs)
- [tests/military-classification.test.mjs](tests/military-classification.test.mjs)

</details>



## Purpose and Scope

The Theater Posture API and associated military services provide a real-time global intelligence view of military aviation and naval activity across operational theaters. This system aggregates data from OpenSky Network, Wingbits (ADS-B), and AIS maritime streams to classify aircraft and vessels, map them to geographic theaters, and calculate posture levels (Normal, Elevated, Critical).

The architecture spans Vercel Edge Functions for API delivery, a Railway relay for data ingestion, and a TypeScript client for real-time augmentation and visualization.

Sources: [src/services/military-flights.ts:21-25](), [src/services/military-vessels.ts:34-47]()

---

## API & RPC Architecture

The system uses a Protobuf-defined service layer (`MilitaryServiceClient`) to handle theater posture, aircraft enrichment, and fleet reports.

### Protobuf Schema

The core data structures provide a strict contract between the backend and frontend, defining entities like `MilitaryFlight`, `MilitaryVessel`, and `TheaterPosture`.

| Entity | Purpose |
|------|---------|
| `MilitaryFlight` | Represents a tracked aircraft with operator, type, and position data. |
| `USNIFleetReport` | Aggregated report of US Naval deployments from USNI News. |
| `TheaterPosture` | Regional summary including posture levels and active operations. |

Sources: [src/services/military-flights.ts:12-13](), [src/services/wingbits.ts:13-14](), [server/worldmonitor/military/v1/get-usni-fleet-report.ts:1-6]()

### RPC Implementation: Military Services

The military backend is composed of several specialized RPC handlers:

*   **ListMilitaryFlights**: Filters and returns aircraft based on bounding boxes and operator types [src/services/military-flights.ts:166-175]().
*   **GetUSNIFleetReport**: Retrieves the latest USNI fleet deployment data from Redis [server/worldmonitor/military/v1/get-usni-fleet-report.ts:46-67]().
*   **GetWingbitsStatus**: Checks if the enrichment service is active and configured [src/services/wingbits.ts:189-203]().

---

## Military Data Aggregation & Processing

### Data Flow: Natural Language to Code Entities

The following diagram bridges the high-level concept of "Military Posture" to the specific code entities that process the data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Is there a strike group near Taiwan?'"]
        B["'What is the alert level in the Persian Gulf?'"]
    end

    subgraph "Code Entity Space (Server)"
        S1["getTheaterPosture"]
        S2["trackAircraft"]
        S3["getUSNIFleetReport"]
    end

    subgraph "Code Entity Space (Client)"
        C1["MilitaryServiceClient"]
        C2["MilitaryFlightTracking"]
        C3["MilitaryVesselTracking"]
    end

    A --> S2
    A --> S3
    B --> S1
    S1 --> C1
    S2 --> C2
    S3 --> C3
```

Sources: [src/services/military-flights.ts:100-113](), [src/services/military-vessels.ts:34-47](), [server/worldmonitor/military/v1/get-usni-fleet-report.ts:46-67]()

### Aircraft Identification & Enrichment

The system identifies military aircraft using a combination of ICAO 24-bit hex addresses and callsign patterns.

1.  **Callsign Analysis**: Matches prefixes like `RCH` (USAF Reach), `NAVY`, or `PLAN` (China) against known patterns [src/config/military.ts:15-85]().
2.  **Wingbits Enrichment**: Fetches manufacturer, model, and owner details via `getAircraftDetails` [src/services/wingbits.ts:208-215]().
3.  **Military Classification**: Uses keywords like "Air Force", "Navy", and "Defense" in operator names to confirm military status [src/services/wingbits.ts:115-133]().

Sources: [src/config/military.ts:7-12](), [src/services/wingbits.ts:146-163]()

---

## Maritime & Naval Monitoring

### Vessel Tracking and Classification

Naval monitoring combines real-time AIS data with curated fleet reports.

*   **MMSI Analysis**: Analyzes Maritime Identification Digits (MID) to determine the vessel's country of origin [src/services/military-vessels.ts:86-151]().
*   **Strategic Chokepoints**: Monitors 12 critical areas including the Strait of Hormuz, Taiwan Strait, and Suez Canal [src/services/military-vessels.ts:50-63]().
*   **Naval Base Proximity**: Detects vessels near major hubs like Norfolk, Yokosuka, and Sevastopol [src/services/military-vessels.ts:66-79]().

Sources: [src/services/military-vessels.ts:1-16](), [src/services/military-vessels.ts:50-79]()

### USNI Fleet Integration

The system integrates official USNI Fleet Reports to augment real-time AIS data.

```mermaid
graph LR
    AIS["AIS Stream<br/>(maritime.ts)"]
    USNI["USNI Report<br/>(getUSNIFleetReport)"]
    
    MERGE["mergeUSNIWithAIS"]
    RESULT["MilitaryVessel<br/>(enriched)"]

    AIS --> MERGE
    USNI --> MERGE
    MERGE --> RESULT
```

Sources: [src/services/military-vessels.ts:16](), [server/worldmonitor/military/v1/get-usni-fleet-report.ts:10-11]()

---

## Aviation Intelligence & Operations

### Airport Delay & NOTAM Analysis

Military posture is often reflected in civilian aviation disruptions. The `AviationService` monitors airport health globally.

*   **FAA & International Data**: Aggregates US data from `nasstatus.faa.gov` and international data via `AviationStack` [server/worldmonitor/aviation/v1/_shared.ts:21-23]().
*   **NOTAM Parsing**: Monitors `ICAO_NOTAM_URL` for airport closures and airspace restrictions [server/worldmonitor/aviation/v1/_shared.ts:23](), [server/worldmonitor/aviation/v1/list-airport-delays.ts:85-112]().
*   **Severity Classification**: Calculates disruption levels (Minor to Severe) based on cancellation rates and average delay minutes [server/worldmonitor/aviation/v1/_shared.ts:191-201]().

Sources: [server/worldmonitor/aviation/v1/list-airport-delays.ts:30-55](), [server/worldmonitor/aviation/v1/get-airport-ops-summary.ts:21-45]()

### Multi-Source Aircraft Tracking

The `trackAircraft` RPC implements a sophisticated parallel fetch strategy to maximize coverage within Vercel's execution limits.

| Source | Priority | Description |
|------|----------|-------------|
| **Wingbits** | Primary | Preferred for commercial flights and high-accuracy positions [server/worldmonitor/aviation/v1/track-aircraft.ts:139-141](). |
| **OpenSky Relay** | Secondary | Broad coverage via authenticated relay [server/worldmonitor/aviation/v1/track-aircraft.ts:122-127](). |
| **OpenSky Public** | Fallback | Anonymous, rate-limited public API [server/worldmonitor/aviation/v1/track-aircraft.ts:49-66](). |

Sources: [server/worldmonitor/aviation/v1/track-aircraft.ts:82-134]()

---

# Page: Railway Relay Server

# Railway Relay Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [Dockerfile.relay](Dockerfile.relay)
- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [docs/railway-seed-consolidation-runbook.md](docs/railway-seed-consolidation-runbook.md)
- [docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md](docs/solutions/best-practices/gate-rollouts-on-traffic-weighted-data-not-a-hand-picked-cohort.md)
- [docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md](docs/solutions/design-patterns/hedge-cache-read-against-origin-not-hard-timeout.md)
- [docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md](docs/solutions/logic-errors/country-scope-filter-permissive-default-leaked-unattributed-alerts.md)
- [docs/solutions/logic-errors/ttl-staleness-audit-must-ignore-comments.md](docs/solutions/logic-errors/ttl-staleness-audit-must-ignore-comments.md)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/_country-stock-index.mjs](scripts/_country-stock-index.mjs)
- [scripts/_thermal-dashboard.mjs](scripts/_thermal-dashboard.mjs)
- [scripts/_wildfire-dashboard.mjs](scripts/_wildfire-dashboard.mjs)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [scripts/audit-china-coverage.mjs](scripts/audit-china-coverage.mjs)
- [scripts/lib/watchlist-story-scan.mjs](scripts/lib/watchlist-story-scan.mjs)
- [scripts/railway-services.json](scripts/railway-services.json)
- [scripts/seed-bundle-health.mjs](scripts/seed-bundle-health.mjs)
- [scripts/seed-china-coverage-health.mjs](scripts/seed-china-coverage-health.mjs)
- [scripts/seed-fire-detections.mjs](scripts/seed-fire-detections.mjs)
- [scripts/seed-military-cii.mjs](scripts/seed-military-cii.mjs)
- [scripts/seed-thermal-escalation.mjs](scripts/seed-thermal-escalation.mjs)
- [scripts/shared/closed-market-equity-maintenance.cjs](scripts/shared/closed-market-equity-maintenance.cjs)
- [scripts/shared/country-name-to-iso2.cjs](scripts/shared/country-name-to-iso2.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/worldmonitor/market/v1/get-country-stock-index.ts](server/worldmonitor/market/v1/get-country-stock-index.ts)
- [shared/country-name-to-iso2.cjs](shared/country-name-to-iso2.cjs)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/breaking-news-alerts.ts](src/services/breaking-news-alerts.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/notifications-settings.ts](src/services/notifications-settings.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/china-country-stock-index-seed.test.mjs](tests/china-country-stock-index-seed.test.mjs)
- [tests/closed-market-equity-maintenance.test.mjs](tests/closed-market-equity-maintenance.test.mjs)
- [tests/country-stock-index-cache-isolation.test.mts](tests/country-stock-index-cache-isolation.test.mts)
- [tests/dockerfile-relay-imports.test.mjs](tests/dockerfile-relay-imports.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/notification-channels-watchlist-sync.test.mts](tests/notification-channels-watchlist-sync.test.mts)
- [tests/notification-relay-country-filter.test.mjs](tests/notification-relay-country-filter.test.mjs)
- [tests/railway-services-registry-coverage.test.mts](tests/railway-services-registry-coverage.test.mts)
- [tests/scripts-railway-nixpacks-no-escape-import.test.mts](tests/scripts-railway-nixpacks-no-escape-import.test.mts)
- [tests/seed-military-cii-production-registration.test.mts](tests/seed-military-cii-production-registration.test.mts)
- [tests/seed-military-cii.test.mts](tests/seed-military-cii.test.mts)
- [tests/seed-ttl-outlives-staleness-fleet.test.mjs](tests/seed-ttl-outlives-staleness-fleet.test.mjs)
- [tests/thermal-dashboard-cap.test.mjs](tests/thermal-dashboard-cap.test.mjs)
- [tests/wildfire-payload-cap.test.mts](tests/wildfire-payload-cap.test.mts)

</details>



The Railway Relay Server is a long-running Node.js process that handles stateful connections and polling-based data aggregation unsuitable for serverless edge functions. It serves as a WebSocket hub for real-time maritime tracking (AIS), polls Telegram OSINT channels for early signals, fetches Israel Home Front Command (OREF) siren alerts, seeds UCDP conflict events to Redis, and provides HTTP proxy endpoints for services that block Vercel Edge IPs.

For information about the Vercel Edge Functions that handle most API requests, see [Edge Functions Architecture](). For desktop-specific local API handling, see [Local API Sidecar]().

## Architecture Overview

The Railway relay server (`ais-relay.cjs`) is a multi-purpose aggregation hub that bridges external real-time data sources with the World Monitor application through Redis and WebSocket connections.

```mermaid
graph TB
    subgraph "External Sources"
        AISStream["AISStream.io<br/>WebSocket"]
        TelegramAPI["Telegram MTProto<br/>26 Channels"]
        OREF["OREF<br/>oref.org.il"]
        UCDP["UCDP GED API<br/>ucdpapi.pcr.uu.se"]
        OpenSky["OpenSky Network<br/>opensky-network.org"]
        RSSFeeds["RSS Feeds<br/>RELAY_ONLY_DOMAINS"]
    end
    
    subgraph "Railway Relay Server (scripts/ais-relay.cjs)"
        AISRelay["AIS WebSocket Relay<br/>upstreamSocket<br/>upstreamQueue"]
        TelegramPoller["Telegram Poller<br/>pollTelegramOnce()<br/>telegramState.items"]
        OREFPoller["OREF Poller<br/>orefFetchAlerts()<br/>orefState.history"]
        UCDPSeeder["UCDP Seeder<br/>seedUcdpEvents()<br/>ucdpFetchPage()"]
        HTTPServer["HTTP Server<br/>handleRequest()<br/>sendCompressed()"]
        RateLimiter["Rate Limiter<br/>requestRateBuckets<br/>checkRateLimit()"]
        MemoryManager["Memory Manager<br/>cleanupVesselData()<br/>MAX_VESSELS"]
    end
    
    subgraph "Storage (Upstash Redis)"
        RedisAIS["Redis Keys<br/>ais:snapshot:v1<br/>ais:density-cells:v1"]
        RedisOREF["Redis Keys<br/>relay:oref:history:v1"]
        RedisUCDP["Redis Keys<br/>conflict:ucdp-events:v1"]
        RedisTelegram["Telegram Feed<br/>/telegram/feed endpoint"]
    end
    
    subgraph "Clients"
        Browser["Web Browsers<br/>DataLoaderManager"]
        Desktop["Desktop Apps<br/>local-api-server.mjs"]
        EdgeFunctions["Vercel Edge Functions<br/>rss-proxy.js"]
    end
    
    AISStream -->|"WSS stream"| AISRelay
    TelegramAPI -->|"getMessages()"| TelegramPoller
    OREF -->|"curl via proxy"| OREFPoller
    UCDP -->|"HTTPS GET"| UCDPSeeder
    OpenSky -->|"HTTP proxy"| HTTPServer
    RSSFeeds -->|"HTTP relay"| HTTPServer
    
    AISRelay -->|"JSON.stringify"| RedisAIS
    TelegramPoller -->|"items array"| RedisTelegram
    OREFPoller -->|"upstashSet()"| RedisOREF
    UCDPSeeder -->|"pipeline SET"| RedisUCDP
    
    HTTPServer --> RateLimiter
    AISRelay --> MemoryManager
    
    RedisAIS --> Browser
    RedisAIS --> Desktop
    RedisTelegram --> Browser
    RedisOREF --> Browser
    RedisUCDP --> Browser
    
    HTTPServer --> EdgeFunctions
```

**Sources:** [scripts/ais-relay.cjs:1-139](), [api/health.js:100-116]()

## AIS WebSocket Relay

The AIS relay maintains a persistent WebSocket connection to AISStream.io and redistributes vessel position updates to clients via HTTP snapshots and WebSocket connections. It implements queue-based backpressure management to prevent memory exhaustion during high-velocity data bursts.

### Connection Management

```mermaid
graph LR
    AISStreamWS["AISStream WebSocket<br/>upstreamSocket<br/>AISSTREAM_URL"]
    Queue["Upstream Queue<br/>upstreamQueue[]<br/>upstreamQueueReadIndex"]
    Processor["Drain Processor<br/>drainUpstreamQueue()<br/>UPSTREAM_DRAIN_BATCH"]
    VesselData["Vessel Data Store<br/>vesselData Map<br/>vesselHistory Map"]
    DensityGrid["Density Grid<br/>densityCells Map<br/>H3 resolution 1"]
    
    AISStreamWS -->|"on('message')"| Queue
    Queue -->|"UPSTREAM_QUEUE_HIGH_WATER"| Processor
    Processor -->|"processAisMessage()"| VesselData
    Processor --> DensityGrid
    
    VesselData -->|"GET /ais/snapshot"| HTTPResponse["HTTP Response<br/>sendPreGzipped()"]
    VesselData -->|"cleanupVesselData()"| MemCleanup["Memory Cleanup<br/>MAX_VESSELS"]
    DensityGrid -->|"GET /ais/density"| HTTPResponse
```

**Queue Backpressure Algorithm:**

The relay implements a three-tier queue management system to handle AIS message bursts:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `UPSTREAM_QUEUE_LOW_WATER` | 1,000 | Resume upstream consumption [scripts/ais-relay.cjs:67-70]() |
| `UPSTREAM_QUEUE_HIGH_WATER` | 4,000 | Pause upstream to drain queue [scripts/ais-relay.cjs:66-66]() |
| `UPSTREAM_QUEUE_HARD_CAP` | 8,000 | Drop oldest messages if cap exceeded [scripts/ais-relay.cjs:71-74]() |
| `UPSTREAM_DRAIN_BATCH` | 250 | Messages processed per drain cycle [scripts/ais-relay.cjs:75-75]() |
| `UPSTREAM_DRAIN_BUDGET_MS` | 20 | Max milliseconds per drain cycle [scripts/ais-relay.cjs:76-76]() |

**Memory Management:**

The relay implements automatic cleanup of vessel data based on configurable limits. Heap limit is verified at startup [scripts/ais-relay.cjs:51-53]().
- `MAX_VESSELS` (default: 20,000) caps total vessels in memory [scripts/ais-relay.cjs:82-82]().
- `MAX_VESSEL_HISTORY` (default: 20,000) caps history entries per vessel [scripts/ais-relay.cjs:83-83]().
- `MEMORY_CLEANUP_THRESHOLD_GB` (default: 2.0) triggers proactive pruning [scripts/ais-relay.cjs:85-88]().

**Sources:** [scripts/ais-relay.cjs:51-88]()

## Telegram OSINT Polling

The relay polls curated Telegram channels for early intelligence signals. Channels are defined in `data/telegram-channels.json` and grouped by region and topic.

### Polling Architecture

```mermaid
graph TB
    ChannelConfig["Channel Configuration<br/>telegram-channels.json"]
    Client["TelegramClient<br/>StringSession"]
    PollLoop["Poll Loop<br/>pollTelegramOnce()"]
    
    subgraph "Per-Channel Processing"
        GetEntity["getEntity(handle)"]
        GetMessages["getMessages(entity)"]
        Normalize["normalizeTelegramMessage()"]
    end
    
    State["Telegram State<br/>telegramState.items[]"]
    Endpoint["HTTP Endpoint<br/>GET /telegram/feed"]
    
    ChannelConfig --> PollLoop
    Client --> PollLoop
    PollLoop -->|"for each channel"| GetEntity
    GetEntity --> GetMessages
    GetMessages --> Normalize
    Normalize --> State
    State --> Endpoint
```

**Implementation Details:**
- **Rate Limiting:** Telegram polling is governed by the `RELAY_RATE_LIMIT_WINDOW_MS` [scripts/ais-relay.cjs:101-101]().
- **Data Integration:** Telegram messages are normalized and exposed via the `/telegram/feed` endpoint, which is consumed by the `DataLoaderManager` in the frontend [src/app/data-loader.ts:98-98]().

**Sources:** [scripts/ais-relay.cjs:101-108](), [src/app/data-loader.ts:98-98]()

## OREF Siren Alerts

The OREF (Israel Home Front Command) poller fetches real-time rocket siren alerts and maintains a history. It uses `curl` via an Israel-exit proxy to bypass residential IP blocks and Akamai TLS fingerprinting.

### Data Flow

```mermaid
graph TB
    Upstream["OREF API<br/>oref.org.il"]
    Proxy["HTTP CONNECT Proxy<br/>OREF_PROXY_AUTH"]
    Curl["curl subprocess<br/>orefFetchAlerts()"]
    
    State["OREF State<br/>orefState.history[]"]
    
    subgraph "Persistence"
        LocalFile["Local File<br/>OREF_DATA_DIR"]
        RedisCache["Redis Cache<br/>relay:oref:history:v1"]
    end
    
    Endpoint["HTTP Endpoint<br/>GET /oref/alerts"]
    
    Upstream --> Proxy
    Proxy --> Curl
    Curl --> State
    
    State --> LocalFile
    State --> RedisCache
    State --> Endpoint
```

**Implementation Details:**
- **Proxy Requirement:** OREF polling uses `OREF_PROXY_AUTH` [scripts/ais-relay.cjs:119-119]().
- **Translation:** Hebrew threat and city names are translated to English using dictionaries in `data/oref-threat-translations-he-en.json` and `data/israeli-localities-he-en.json` [scripts/ais-relay.cjs:127-134]().
- **Frontend Integration:** Alerts are checked for breaking status via `checkBatchForBreakingAlerts` [src/app/data-loader.ts:77-77]() and dispatched as alerts [src/services/breaking-news-alerts.ts:7-8]().

**Sources:** [scripts/ais-relay.cjs:119-134](), [src/app/data-loader.ts:77-77](), [src/services/breaking-news-alerts.ts:7-8]()

## Conflict and Infrastructure Seeding

The relay server and associated cron jobs seed conflict data (UCDP) and infrastructure health data into Redis.

### UCDP Conflict Events
The UCDP seeder fetches conflict data from the Uppsala Conflict Data Program. The health monitor tracks the freshness of `conflict:ucdp-events:v1` [api/health.js:100-100]() with a maximum staleness threshold monitored via the `SEED_META` registry [api/seed-health.js:70-70]().

### Cable Health Monitoring
Infrastructure monitoring includes submarine cable health.
- **Key:** `cable-health` [api/seed-health.js:82-82]().
- **Interval:** Monitored with a 30-minute interval [api/seed-health.js:82-82]().
- **Consumer:** The frontend fetches cable health via `fetchCableHealth` in the `DataLoaderManager` [src/app/data-loader.ts:43-43]().

**Sources:** [api/health.js:100-100](), [api/seed-health.js:70-82](), [src/app/data-loader.ts:43-43]()

## HTTP Endpoints & Rate Limiting

The relay exposes an HTTP server (default port 3004) [scripts/ais-relay.cjs:57-57]() that serves as a proxy and data provider.

### Rate Limiting Configuration
Sliding window rate limiting is applied to all endpoints:
- **General Limit:** `RELAY_RATE_LIMIT_MAX` (default: 1200/min) [scripts/ais-relay.cjs:102-103]().
- **OpenSky Proxy:** `RELAY_OPENSKY_RATE_LIMIT_MAX` (default: 600/min) [scripts/ais-relay.cjs:104-105]().
- **RSS Proxy:** `RELAY_RSS_RATE_LIMIT_MAX` (default: 300/min) [scripts/ais-relay.cjs:106-107]().

### Security and Authentication
- **Shared Secret:** Production relay requires `RELAY_SHARED_SECRET` [scripts/ais-relay.cjs:89-89]().
- **Auth Bypass:** Can be disabled via `I_UNDERSTAND_THIS_DISABLES_AUTH=true` [scripts/ais-relay.cjs:95-97]().
- **CORS:** Only allowed domains (e.g., worldmonitor.app) can access the relay, checked via `RSS_ALLOWED_DOMAINS` [scripts/ais-relay.cjs:49-49]().

**Sources:** [scripts/ais-relay.cjs:49-107]()

## Health Monitoring

The relay provides a `/health` endpoint and reports metadata to the central health monitoring system.

### Central Health Integration
The central `api/health.js` monitor checks several keys managed or updated by the relay or associated seed scripts:
- `ucdpEvents`: `conflict:ucdp-events:v1` [api/health.js:100-100]().
- `iranEvents`: `conflict:iran-events:v1` [api/health.js:99-99]().
- `riskScores`: `CII_RISK_SCORE_CACHE_KEYS.stale` [api/health.js:90-90]().

### Staleness Thresholds
Health thresholds are defined in `SEED_DOMAINS` and checked via the `api/seed-health.js` handler:
- **Military Flights:** 8 min interval [api/seed-health.js:76-76]().
- **UCDP Events:** 210 min interval [api/seed-health.js:70-70]().
- **Weather Alerts:** 15 min interval [api/seed-health.js:72-72]().

**Sources:** [api/health.js:90-100](), [api/seed-health.js:70-76]()

---

# Page: Health Monitoring & System Status

# Health Monitoring & System Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap-cors.test.mjs](api/bootstrap-cors.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health-cors.test.mjs](api/health-cors.test.mjs)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [docs/data-sources.mdx](docs/data-sources.mdx)
- [docs/health-endpoints.mdx](docs/health-endpoints.mdx)
- [docs/openapi/CommerceService.openapi.yaml](docs/openapi/CommerceService.openapi.yaml)
- [docs/pricing.mdx](docs/pricing.mdx)
- [docs/solutions/logic-errors/locale-specific-china-news-coverage-projection.md](docs/solutions/logic-errors/locale-specific-china-news-coverage-projection.md)
- [docs/solutions/test-failures/deterministic-gdelt-bulk-fixtures.md](docs/solutions/test-failures/deterministic-gdelt-bulk-fixtures.md)
- [docs/zh/health-endpoints.mdx](docs/zh/health-endpoints.mdx)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [public/pricing.md](public/pricing.md)
- [scripts/_china-news-coverage.mjs](scripts/_china-news-coverage.mjs)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [scripts/china-coverage-health.mjs](scripts/china-coverage-health.mjs)
- [scripts/china-coverage-manifest.mjs](scripts/china-coverage-manifest.mjs)
- [scripts/seed-aviation.mjs](scripts/seed-aviation.mjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/health-freshness.ts](src/services/health-freshness.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/china-aviation-coverage.test.mjs](tests/china-aviation-coverage.test.mjs)
- [tests/china-coverage-health.test.mjs](tests/china-coverage-health.test.mjs)
- [tests/china-coverage-production-registration.test.mts](tests/china-coverage-production-registration.test.mts)
- [tests/china-news-coverage.test.mjs](tests/china-news-coverage.test.mjs)
- [tests/data-freshness-health.test.mts](tests/data-freshness-health.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/global-tender-health.test.mjs](tests/global-tender-health.test.mjs)
- [tests/health-compact-cdn-cache.test.mjs](tests/health-compact-cdn-cache.test.mjs)
- [tests/health-history-endpoint.test.mjs](tests/health-history-endpoint.test.mjs)
- [tests/health-redis-down-status.test.mjs](tests/health-redis-down-status.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/pricing-docs-drift.test.mjs](tests/pricing-docs-drift.test.mjs)

</details>



## Purpose and Scope

This document describes the health monitoring infrastructure that tracks the freshness and availability of all data sources in World Monitor. The system provides real-time visibility into which data pipelines are functioning correctly, which are stale, and which have failed entirely. It encompasses the `health.js` API, the `seed-health.js` snapshot monitor, and the client-side `dataFreshness` service.

For information about caching strategies and circuit breaker patterns, see [Multi-Tier Caching Strategy](11.1) and [Circuit Breakers & Error Handling](11.2). For client-side freshness indicators in the UI, see [Data Freshness Monitoring](11.3).

---

## System Architecture

The health monitoring system operates across three deployment contexts: Vercel Edge Functions expose health check endpoints, Railway relay servers run long-lived seeders and WebSocket proxies, and Redis (Upstash) serves as the shared state repository.

Title: Health Monitoring Data Flow & Entity Mapping
```mermaid
graph TB
    subgraph "Edge Runtime (Vercel)"
        HealthAPI["api/health.js<br/>(System Health Verdict)"]
        SeedHealthAPI["api/seed-health.js<br/>(Seeder Snapshot)"]
        BootstrapAPI["api/bootstrap.js<br/>(Hydration Engine)"]
    end
    
    subgraph "Redis State (Upstash)"
        DataKeys["BOOTSTRAP_KEYS<br/>(e.g., market:sectors:v2)"]
        MetaKeys["seed-meta:*<br/>(Fetched Timestamps)"]
        VerdictKeys["health:verdict:v1<br/>(Cached Snapshots)"]
    end
    
    subgraph "Relay & Seeding (Railway/Cron)"
        AISRelay["scripts/ais-relay.cjs<br/>(Live AIS/Telegram/OREF)"]
        AviationSeed["scripts/seed-aviation.mjs<br/>(FAA/NOTAM/Delays)"]
        ChinaHealth["scripts/china-coverage-health.mjs<br/>(Regional Audit)"]
    end
    
    subgraph "Client Runtime (Browser)"
        FreshnessService["dataFreshness<br/>(src/services/data-freshness.ts)"]
        LoaderManager["DataLoaderManager<br/>(src/app/data-loader.ts)"]
    end
    
    HealthAPI -->|"GET"| DataKeys
    HealthAPI -->|"Check Age"| MetaKeys
    HealthAPI -->|"Memoize"| VerdictKeys
    
    AISRelay -->|"Update"| DataKeys
    AviationSeed -->|"Write + Meta"| MetaKeys
    
    LoaderManager -->|"fetchTier()"| BootstrapAPI
    BootstrapAPI -->|"Read"| DataKeys
    
    FreshnessService -->|"monitor"| LoaderManager
```

**Sources:**
- [api/health.js:13-27]()
- [api/seed-health.js:8-20]()
- [scripts/ais-relay.cjs:55-108]()
- [src/app/data-loader.ts:90-103]()

---

## Health Check Endpoint (`api/health.js`)

The `/api/health` endpoint performs comprehensive checks by querying Redis and comparing data age against configured `maxStaleMin` thresholds. To handle high traffic, it uses a dual-snapshot caching strategy in Redis: a full snapshot (`health:verdict:v1`) and a compact snapshot (`health:verdict:compact:v1`) for browser polling [api/health.js:18-43]().

### Key Registries

The system tracks three categories of Redis keys:

**BOOTSTRAP_KEYS** - Critical data required for application initialization [api/health.js:71-144]():
- **Infrastructure**: `outages`, `weatherAlerts`, `radiationWatch` [api/health.js:73-116]().
- **Markets**: `sectors`, `marketQuotes`, `commodityQuotes`, `cryptoQuotes` [api/health.js:74-95]().
- **Intelligence**: `riskScores`, `newsInsights`, `unrestEvents`, `ucdpEvents` [api/health.js:90-101]().
- **Economic**: `consumerPricesOverview`, `groceryBasket`, `bigmac`, `fredBatch` [api/health.js:117-130]().

**STANDALONE_KEYS** - Data fetched on-demand or via specific RPCs [api/health.js:146-213]():
- `serviceStatuses`, `bisPolicy`, `shippingRates`, `chokepoints`, `gpsjam` [api/health.js:147-158]().
- `theaterPostureLive`, `usniFleet`, `faaDelays`, `satellites` [api/health.js:160-176]().

**CHINA_COVERAGE_ENTRIES** - A specialized regional audit manifest tracking China-specific data availability, including `bis-policy`, `imf-macro`, and `china-hubs` [scripts/china-coverage-manifest.mjs:36-190]().

**Sources:**
- [api/health.js:18-144]()
- [scripts/china-coverage-manifest.mjs:36-190]()

---

## Seed-Meta Tracking & Staleness

Seeders write metadata to `seed-meta:*` keys. The health endpoint uses `unwrapEnvelope` to extract the `fetchedAt` timestamp from these records [api/health.js:8-10]().

| Data Source | Max Stale (min) | Update Interval | Source File |
|-------------|-----------------|-----------------|-------------|
| Aviation (Intl) | 90 | 55 min | [scripts/seed-aviation.mjs:97-100]() |
| Earthquakes | 30 | 15 min | [api/seed-health.js:22]() |
| Wildfires | 120 | 60 min | [api/seed-health.js:23]() |
| Military Flights | 15 | 8 min | [api/seed-health.js:76]() |
| Risk Scores (CII) | 30 | 15 min | [api/seed-health.js:68]() |

**Sources:**
- [api/seed-health.js:19-86]()
- [scripts/seed-aviation.mjs:97-102]()

---

## Cascade Groups & Fallback Logic

To prevent false alarms during primary source rotations or failures, the system uses `CASCADE_GROUPS`. If the primary key is empty, the system checks siblings before declaring a failure [api/health.js:274-288]().

### Theater Posture Cascade
The `theaterPosture` group ensures the Strategic Posture Panel has data [api/health.js:103-105]():
1.  **Live**: `theater-posture:sebuf:v1`
2.  **Stale (Default)**: `theater_posture:sebuf:stale:v1`
3.  **Backup**: `theater-posture:sebuf:backup:v1`

### Implementation
The `checkKeyHealth` function iterates through siblings in `CASCADE_GROUPS`. If any sibling has a `dataSize > 0`, the status is upgraded to `OK_CASCADE`, which is treated as healthy in the final verdict [api/health.js:283-286]().

**Sources:**
- [api/health.js:103-105]()
- [api/health.js:274-288]()

---

## Status Resolution & Degradation Levels

The system aggregates individual key statuses into a global health verdict [api/health.js:327-333]().

Title: Status Resolution Logic
```mermaid
graph TD
    Key["Key Check"] --> Size{Size > 0?}
    Size -- No --> Cascade{Cascade Sibling OK?}
    Cascade -- Yes --> OK_C["OK_CASCADE (Healthy)"]
    Cascade -- No --> Crit["EMPTY (Critical)"]
    
    Size -- Yes --> Age{Age > MaxStale?}
    Age -- Yes --> Stale["STALE_SEED (Warning)"]
    Age -- No --> OK["OK (Healthy)"]
    
    Crit --> Verdict{Crit Count?}
    Verdict -- "0" --> H_OK["HEALTHY (200)"]
    Verdict -- "1-3" --> H_DEG["DEGRADED (503)"]
    Verdict -- ">3" --> H_UN["UNHEALTHY (503)"]
```

**Sources:**
- [api/health.js:260-310]()
- [api/health.js:327-350]()

---

## Client-Side Monitoring (`dataFreshness`)

The `dataFreshness` service in the frontend tracks the state of data loaded via `DataLoaderManager` [src/app/data-loader.ts:90]().

### Freshness States
The service categorizes data based on the time elapsed since the last successful fetch [src/services/health-freshness.ts]():
- **FRESH**: Data is current.
- **STALE**: Data has passed its expected refresh window.
- **OFFLINE**: The client is unable to reach the API, triggering a fallback to `readCachedTier` from IndexedDB [src/services/bootstrap.ts:182-189]().

### Bootstrap Key Monitoring
During initialization, `fetchTier` tracks whether data was sourced from the `live` API or `cached` persistent storage [src/services/bootstrap.ts:17-30](). This state is exposed via `getBootstrapHydrationState()` to provide UI indicators of system readiness [src/services/bootstrap.ts:135-143]().

**Sources:**
- [src/app/data-loader.ts:90-103]()
- [src/services/bootstrap.ts:17-40]()
- [src/services/bootstrap.ts:182-189]()

---

## Pipeline Optimization

The health check utilizes `redisPipeline` to fetch ~130 keys in a single round-trip, significantly reducing Edge Function execution time and Upstash request costs [api/health.js:186-189]().

```javascript
// Example Pipeline Execution in api/health.js
const allKeys = [...Object.values(BOOTSTRAP_KEYS), ...Object.values(STANDALONE_KEYS)];
const results = await redisPipeline(allKeys.map(k => ['GET', k]));
```

**Sources:**
- [api/health.js:128-141]()
- [api/health.js:186-189]()

---

# Page: Notifications & Alert Delivery

# Notifications & Alert Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/discord/oauth/callback.ts](api/discord/oauth/callback.ts)
- [api/discord/oauth/start.ts](api/discord/oauth/start.ts)
- [api/notification-channels.ts](api/notification-channels.ts)
- [api/notify.ts](api/notify.ts)
- [api/slack/oauth/callback.ts](api/slack/oauth/callback.ts)
- [api/slack/oauth/start.ts](api/slack/oauth/start.ts)
- [convex/__tests__/alertRules.test.ts](convex/__tests__/alertRules.test.ts)
- [convex/__tests__/apiPlanLimitUsage.test.ts](convex/__tests__/apiPlanLimitUsage.test.ts)
- [convex/__tests__/billing.test.ts](convex/__tests__/billing.test.ts)
- [convex/__tests__/checkout.test.ts](convex/__tests__/checkout.test.ts)
- [convex/__tests__/comp-entitlement.test.ts](convex/__tests__/comp-entitlement.test.ts)
- [convex/__tests__/dunningEmails.test.ts](convex/__tests__/dunningEmails.test.ts)
- [convex/__tests__/subscription-updated.test.ts](convex/__tests__/subscription-updated.test.ts)
- [convex/__tests__/webhook.test.ts](convex/__tests__/webhook.test.ts)
- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/alertRules.ts](convex/alertRules.ts)
- [convex/apiPlanLimitUsage.ts](convex/apiPlanLimitUsage.ts)
- [convex/broadcast/_resendContacts.ts](convex/broadcast/_resendContacts.ts)
- [convex/broadcast/audienceExport.ts](convex/broadcast/audienceExport.ts)
- [convex/broadcast/audienceWaveExport.ts](convex/broadcast/audienceWaveExport.ts)
- [convex/broadcast/backfillCanaryWaveStamps.ts](convex/broadcast/backfillCanaryWaveStamps.ts)
- [convex/constants.ts](convex/constants.ts)
- [convex/crons.ts](convex/crons.ts)
- [convex/http.ts](convex/http.ts)
- [convex/lib/identitySigning.ts](convex/lib/identitySigning.ts)
- [convex/notificationChannels.ts](convex/notificationChannels.ts)
- [convex/payments/billing.ts](convex/payments/billing.ts)
- [convex/payments/checkout.ts](convex/payments/checkout.ts)
- [convex/payments/subscriptionEmails.ts](convex/payments/subscriptionEmails.ts)
- [convex/payments/subscriptionHelpers.ts](convex/payments/subscriptionHelpers.ts)
- [convex/payments/webhookMutations.ts](convex/payments/webhookMutations.ts)
- [convex/schema.ts](convex/schema.ts)
- [scripts/notification-relay.cjs](scripts/notification-relay.cjs)
- [src/services/_billing-error.ts](src/services/_billing-error.ts)
- [src/services/anonymous-identity-storage.ts](src/services/anonymous-identity-storage.ts)
- [src/services/notification-channels.ts](src/services/notification-channels.ts)
- [src/services/preferences-content.ts](src/services/preferences-content.ts)
- [src/services/user-identity.ts](src/services/user-identity.ts)
- [tests/billing-convex-error.test.mts](tests/billing-convex-error.test.mts)
- [tests/notification-relay-effective-sensitivity.test.mjs](tests/notification-relay-effective-sensitivity.test.mjs)
- [tests/notifications-settings-ui-invariants.test.mjs](tests/notifications-settings-ui-invariants.test.mjs)

</details>



The World Monitor notification system is a multi-channel alerting pipeline designed to deliver high-priority geopolitical and security intelligence to users in real-time. It leverages a hybrid architecture comprising **Vercel Edge Functions** for user-facing management, a **Convex** backend for rule persistence, and a dedicated **Railway-hosted relay** (`notification-relay.cjs`) for high-throughput delivery and cross-channel orchestration.

## System Architecture & Data Flow

Alerts originate from various detection engines (e.g., RSS keyword spikes, OREF sirens, military surges) and flow through the `notification-relay.cjs` for delivery.

### High-Level Alert Pipeline
1.  **Detection**: Systems like `breaking-news-alerts.ts` detect critical events.
2.  **Ingestion**: Alerts are pushed to an Upstash Redis list (`wm:events:queue`) [api/notification-channels.ts:92-94]().
3.  **Relay Processing**: `notification-relay.cjs` polls the queue, fetches enabled user rules from Convex via the `/relay/enabled-rules` endpoint [scripts/notification-relay.cjs:50-57](), and applies delivery logic.
4.  **Delivery**: The relay dispatches to Telegram, Slack, Discord, Email, or Web Push [scripts/notification-relay.cjs:110-138]().

### Component Interaction Diagram

"Code Entity Space" mapping for the notification lifecycle:

```mermaid
graph TD
    subgraph "Detection Layer"
        A["breaking-news-alerts.ts"] -- "dispatchAlert()" --> B["api/notify.ts"]
        S["Railway Relay Pollers"] -- "LPUSH" --> Q[("Upstash Redis Queue wm:events:queue")]
    end

    subgraph "Relay Server (Railway)"
        R["notification-relay.cjs"] -- "BRPOP" --> Q
        R -- "GET /relay/enabled-rules" --> C["Convex HTTP Actions"]
        R -- "checkDedup()" --> D{Deliver?}
        R -- "isUserPro()" --> D
    end

    subgraph "Delivery Channels"
        D -- "sendTelegram()" --> T["Telegram Bot API"]
        D -- "sendEmail()" --> E["Resend API"]
        D -- "sendSlack() / sendDiscord()" --> SL["Webhooks"]
        D -- "sendWebPush()" --> WP["Browser Push Service"]
    end

    B -- "LPUSH" --> Q
    C -- "Query alertRules" --> DB[("Convex DB")]
```
Sources: [scripts/notification-relay.cjs:50-57](), [api/notification-channels.ts:86-112](), [convex/schema.ts:141-169]()

## Notification Relay (`notification-relay.cjs`)

The relay is a standalone Node.js process responsible for the heavy lifting of alert distribution. It ensures that delivery does not block the main API or frontend threads.

### Key Responsibilities
*   **Deduplication**: Uses `checkDedup` to verify if an alert has already been sent to a specific user. It generates a SHA-256 hash from event metadata and stores it in Redis with a 30-minute TTL (`DEDUP_TTL_SECONDS`) [scripts/notification-relay.cjs:95-106]().
*   **Entitlement Enforcement**: Implements a "Layer 3" PRO gate. The relay calls `isUserPro` which checks a Redis cache (15-min TTL) or falls back to the Convex `/api/internal-entitlements` endpoint [scripts/notification-relay.cjs:128-142]().
*   **Quiet Hours**: Checks user-defined quiet hour windows. When enabled, it can silence all alerts or batch them for later delivery [scripts/notification-relay.cjs:31-33]().
*   **Channel Deactivation**: If a delivery attempt fails with a terminal error, the relay calls `deactivateChannel` to update the channel status in Convex to `verified: false` [scripts/notification-relay.cjs:110-126]().

Sources: [scripts/notification-relay.cjs:31-142]()

## Alert Rules & Channel Management

User preferences and delivery channels are managed via the `NotificationChannels` service and persisted in Convex.

### Channel Types
| Channel | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Telegram** | Linked via `chatId` and verified through bot interaction | [convex/schema.ts:77-83]() |
| **Slack** | OAuth2 flow with encrypted `webhookEnvelope` | [api/notification-channels.ts:37-53]() |
| **Discord** | Webhook-based delivery via `webhookEnvelope` | [convex/schema.ts:103-109]() |
| **Email** | Managed via Resend; tracks verified `email` address | [convex/schema.ts:96-100]() |
| **Web Push** | Standard browser push using `endpoint`, `p256dh`, and `auth` | [convex/notificationChannels.ts:115-170]() |

### Security: Webhook SSRF Protection
The system implements strict SSRF protection for custom webhooks and push endpoints. `isAllowedPushEndpointHost` restricts Web Push to known providers (Google, Mozilla, Apple, Microsoft) [api/notification-channels.ts:76-84](). Custom webhooks are validated via `assertNotificationWebhookRegistrationUrlSafe` [api/notification-channels.ts:23]().

Sources: [convex/schema.ts:75-139](), [api/notification-channels.ts:76-84]()

## Delivery Logic & User Preferences

The system allows granular control over alert sensitivity and delivery timing.

### Delivery Modes & Sensitivity
The system enforces a strict relationship between `digestMode` and `sensitivity` to prevent notification fatigue:
*   **Real-time**: Reserved exclusively for `critical` severity events [convex/alertRules.ts:59-62]().
*   **Digest**: `daily`, `twice_daily`, or `weekly` cadences allow `all` or `high` sensitivity alerts [convex/alertRules.ts:87-96]().

### Quiet Hours & Overrides
Rules can include `quietHoursEnabled`, `quietHoursStart`, and `quietHoursEnd` (0-1440 minute offset from midnight) [convex/schema.ts:149-152](). 
*   **Override**: Users can set a `quietHoursOverride` (e.g., `critical_only`) to allow urgent alerts through the window [convex/schema.ts:153]().

### User Preference Sync
Preferences are synced between the client and Convex via the `/api/user-prefs` edge endpoint [convex/http.ts:183-202](). The system uses a `syncVersion` to handle concurrent updates and prevent state clobbering [convex/http.ts:114-118]().

```mermaid
graph TD
    subgraph "Frontend"
        UI["UnifiedSettings UI"] -- "syncNow()" --> CPS["cloud-prefs-sync.ts"]
    end

    subgraph "Edge / Backend"
        CPS -- "POST /api/user-prefs" --> EF["Vercel Edge Function"]
        EF -- "ctx.runMutation" --> UP["userPreferences.ts"]
        UP -- "Update Table" --> DB[("Convex DB")]
    end
```
Sources: [src/services/preferences-content.ts:12-21](), [convex/http.ts:183-215](), [convex/schema.ts:59-66]()

## Security & Reliability

### Data Encryption
Sensitive delivery data, specifically Slack and Discord webhook URLs, are encrypted using **AES-256-GCM** via the Web Crypto API before storage [api/notification-channels.ts:37-53](). The relay decrypts these values using a shared `NOTIFICATION_ENCRYPTION_KEY` [scripts/notification-relay.cjs:5]().

### Entitlement Gating (PRO)
Notifications are a PRO feature. Enforcement occurs at three layers:
1.  **UI Layer**: Settings are locked for non-PRO users [convex/alertRules.ts:16-17]().
2.  **Write Layer**: Mutations like `setChannelForUser` and `addAlertRule` call `assertProEntitlement`, which throws a `PRO_REQUIRED` error if the user's tier is < 1 [convex/alertRules.ts:36-55](), [convex/notificationChannels.ts:30-41]().
3.  **Delivery Layer**: The relay performs a final check before dispatching alerts [scripts/notification-relay.cjs:128-142]().

Sources: [convex/alertRules.ts:36-55](), [api/notification-channels.ts:37-53](), [scripts/notification-relay.cjs:128-142]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docs/TAURI_VALIDATION_REPORT.md](docs/TAURI_VALIDATION_REPORT.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/desktop-package.mjs](scripts/desktop-package.mjs)
- [scripts/download-node.sh](scripts/download-node.sh)
- [scripts/sync-desktop-version.mjs](scripts/sync-desktop-version.mjs)
- [settings.html](settings.html)
- [src-tauri/.cargo/config.local.toml.example](src-tauri/.cargo/config.local.toml.example)
- [src-tauri/.cargo/config.toml](src-tauri/.cargo/config.toml)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/nsis/installer-hooks.nsh](src-tauri/nsis/installer-hooks.nsh)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.finance.conf.json](src-tauri/tauri.finance.conf.json)
- [src-tauri/tauri.tech.conf.json](src-tauri/tauri.tech.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)

</details>



**Purpose**: This page documents the Tauri-based desktop application architecture, including the native Rust backend, local API sidecar, OS keychain integration, and desktop-specific features. The desktop app provides enhanced security (user-managed API keys), bypasses CORS restrictions, and enables local-first data fetching with cloud fallback.

**Scope**: Covers the high-level desktop architecture, runtime detection, and how the desktop and web runtimes differ. For detailed documentation of specific subsystems:
- [Tauri Backend & Native Integration](#10.1) — Document main.rs, IPC commands, OS keychain integration, persistent cache, and menu system
- [Local API Sidecar](#10.2) — Document local-api-server.mjs, port resolution, token authentication, secret validation, and cloud fallback mechanism
- [Runtime Configuration & Secret Management](#10.3) — Document runtime-config service, feature toggles, secret management, RuntimeConfigPanel, and settings window integration
- [Desktop vs Web Runtime Differences](#10.4) — Document installRuntimeFetchPatch, API routing differences, security models, and deployment-specific behaviors

---

## Architecture Overview

The desktop application wraps the same TypeScript frontend used by the web app in a native shell powered by Tauri v2 [src-tauri/tauri.conf.json:1-6](). The desktop runtime provides three core enhancements:

1.  **OS Keychain Storage**: API keys are stored in macOS Keychain, Windows Credential Manager, or Linux Secret Service via the `keyring` crate [src-tauri/Cargo.toml:15]().
2.  **Local API Sidecar**: A Node.js HTTP server running on a dynamic port executes the same edge function handlers as Vercel but with direct keychain access [src-tauri/src/main.rs:68-88]().
3.  **CORS Bypass**: The native environment avoids browser CORS restrictions when calling external APIs, allowing direct connections to services like Yahoo Finance or government endpoints [src-tauri/tauri.conf.json:31-33]().

### Desktop Application Component Diagram

```mermaid
graph TB
    subgraph "Frontend (WebView)"
        TSApp["TypeScript Application"]
        RuntimePatch["installRuntimeFetchPatch()<br/>runtime.ts"]
        TauriBridge["Tauri IPC Bridge<br/>tauri-bridge.ts"]
    end
    
    subgraph "Tauri Native Backend (Rust)"
        MainRS["main.rs<br/>IPC Command Handlers"]
        SecretsCache["SecretsCache<br/>In-memory vault mirror"]
        PersistentCache["PersistentCache<br/>JSON file mirror"]
        Keychain["OS Keychain<br/>keyring-rs"]
        SidecarProcess["Child Process<br/>Node.js sidecar"]
    end
    
    subgraph "Local API Sidecar (Node.js)"
        SidecarServer["local-api-server.mjs<br/>HTTP Server"]
        HandlerRouter["Route Table<br/>api/*.js handlers"]
        SecretInjection["Environment Injection<br/>from IPC"]
        CloudFallback["tryCloudFallback()"]
    end
    
    subgraph "External Services"
        VercelEdge["Vercel Edge Functions<br/>api.worldmonitor.app"]
        UpstreamAPIs["Upstream APIs<br/>(FRED, EIA, etc.)"]
    end
    
    TSApp --> RuntimePatch
    RuntimePatch -->|"/api/*"| TauriBridge
    TauriBridge -->|IPC| MainRS
    
    MainRS --> SecretsCache
    MainRS --> PersistentCache
    MainRS --> Keychain
    MainRS -->|spawn| SidecarProcess
    
    SidecarProcess --> SidecarServer
    SidecarServer --> HandlerRouter
    HandlerRouter --> SecretInjection
    HandlerRouter --> UpstreamAPIs
    HandlerRouter --> CloudFallback
    CloudFallback --> VercelEdge
    
    SecretsCache -.load once.-> Keychain
    PersistentCache -.debounced writes.-> Keychain
```

**Sources**: [src-tauri/src/main.rs:68-105](), [src-tauri/sidecar/local-api-server.mjs:1-136](), [src/services/runtime.ts:264-415](), [src-tauri/tauri.conf.json:31-33]()

---

## Tauri Backend (`main.rs`)

The Rust backend implements IPC commands that the frontend invokes via the Tauri bridge. Commands are gated by `TRUSTED_WINDOWS` to ensure only the main window, settings window, and live-channels window can execute sensitive operations [src-tauri/src/main.rs:33]().

### IPC Commands Summary

| Category | Commands | Purpose |
| :--- | :--- | :--- |
| **Secrets** | `get_secret`, `set_secret` | Interface with OS Keychain [src-tauri/src/main.rs:107-160]() |
| **Cache** | `read_cache_entry`, `write_cache_entry` | Manage `persistent-cache.json` for local data persistence [src-tauri/src/main.rs:162-210]() |
| **Lifecycle** | `get_local_api_port`, `get_local_api_token` | Sidecar auth and connectivity [src-tauri/src/main.rs:242-260]() |
| **Windows** | `open_settings_window_command` | Launch native sub-windows [src-tauri/src/main.rs:635-660]() |

**Sources**: [src-tauri/src/main.rs:33-66](), [src-tauri/src/main.rs:107-210](), [src-tauri/src/main.rs:242-660]()

### Secrets Vault Migration

The desktop app migrates individual keychain entries to a consolidated `secrets-vault` JSON blob on first launch to reduce the number of OS-level permission prompts (e.g., macOS Keychain "Allow" dialogs) [src-tauri/src/main.rs:108-160]().

```mermaid
sequenceDiagram
    participant App as main.rs
    participant Cache as SecretsCache
    participant KC as OS Keychain
    
    App->>Cache: load_from_keychain()
    Cache->>KC: Read "secrets-vault"
    alt Vault exists
        KC-->>Cache: JSON blob
    else Vault missing
        Cache->>KC: Read individual keys (GROQ_API_KEY, etc.)
        Cache->>Cache: Consolidate into Map
        Cache->>KC: Write "secrets-vault"
        Cache->>KC: Delete individual entries
    end
```

**Sources**: [src-tauri/src/main.rs:108-160]()

---

## Local API Sidecar

The sidecar (`local-api-server.mjs`) is a Node.js HTTP server spawned as a child process by the Rust backend [src-tauri/src/main.rs:698-880](). It handles requests to `/api/*` by executing local JavaScript handlers bundled with the application [src-tauri/sidecar/local-api-server.mjs:1-12]() [src-tauri/tauri.conf.json:54-61]().

### Key Sidecar Features
- **IPv4 Force**: Monkey-patches `globalThis.fetch` to use IPv4 for government APIs (NASA, FRED, EIA) that have broken IPv6 endpoints [src-tauri/sidecar/local-api-server.mjs:19-24]().
- **Rate Gating**: Implements a global 600ms gate (`sidecarYahooGate`) for Yahoo Finance requests to prevent 429 errors [src-tauri/sidecar/local-api-server.mjs:104-114]().
- **SSRF Protection**: Blocks requests to private/reserved IP ranges via `assertSafeSidecarFetchUrl` [src-tauri/sidecar/local-api-server.mjs:183-193]().
- **Cloud Fallback**: Proxies requests to the remote API if local keys are missing or handlers fail [src-tauri/sidecar/local-api-server.mjs:828-889]().

**Sources**: [src-tauri/sidecar/local-api-server.mjs:19-114](), [src-tauri/sidecar/local-api-server.mjs:183-193](), [src-tauri/sidecar/local-api-server.mjs:828-889]()

---

## Runtime Detection & Fetch Patching

The frontend detects the desktop environment and intercepts `fetch` calls to redirect them to the local sidecar [src/services/runtime.ts:98-114]().

### Desktop Runtime Detection Logic

```mermaid
flowchart TD
    Start["isDesktopRuntime()"]
    CheckGlobals{"__TAURI__ in window?"}
    CheckUA{"User-Agent has 'Tauri'?"}
    CheckProto{"Protocol is 'tauri:' or 'asset:'?"}
    
    Desktop["Return: true"]
    Web["Return: false"]
    
    Start --> CheckGlobals
    CheckGlobals -->|Yes| Desktop
    CheckGlobals -->|No| CheckUA
    CheckUA -->|Yes| Desktop
    CheckUA -->|No| CheckProto
    CheckProto -->|Yes| Desktop
    CheckProto -->|No| Web
```

**Sources**: [src/services/runtime.ts:73-114]()

---

## Secret Management System

Secrets are managed via the `RuntimeConfigPanel` and persisted to the OS keychain via Rust IPC [src/components/RuntimeConfigPanel.ts:34-51]().

### Supported Secret Keys
The system supports specific keys defined in `SUPPORTED_SECRET_KEYS` [src-tauri/src/main.rs:36-66]():
- **AI**: `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `OLLAMA_API_URL` [src-tauri/src/main.rs:37-59]()
- **Markets/Energy**: `FINNHUB_API_KEY`, `FRED_API_KEY`, `EIA_API_KEY` [src-tauri/src/main.rs:42-56]()
- **Tracking**: `AISSTREAM_API_KEY`, `WINGBITS_API_KEY`, `OPENSKY_CLIENT_ID` [src-tauri/src/main.rs:49-54]()

**Sources**: [src-tauri/src/main.rs:36-66](), [src/components/RuntimeConfigPanel.ts:1-20]()

---

## Build & Distribution

The application uses a multi-stage build process to package the frontend, sidecar, and native binary [package.json:58-65]().

| Platform | Format | Build Command |
| :--- | :--- | :--- |
| **macOS** | `.dmg`, `.app` | `npm run build:desktop` (triggered by Tauri) [package.json:59]() |
| **Windows** | `.exe`, `.msi` | `npm run build:desktop` [package.json:59]() |
| **Linux** | `.AppImage` | `tauri build` [src-tauri/tauri.conf.json:37-43]() |

**Sources**: [package.json:58-65](), [src-tauri/tauri.conf.json:35-43]()

---

# Page: Tauri Backend & Native Integration

# Tauri Backend & Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [settings.html](settings.html)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)

</details>



## Purpose and Scope

This document covers the Tauri Rust backend ([src-tauri/src/main.rs]()) that provides native OS integration for the World Monitor desktop application. It details the IPC command system, OS keychain integration, persistent disk cache, sidecar process management, and native menu/window system.

For the Node.js local API sidecar, see [Local API Sidecar](10.2). For frontend secret management and runtime configuration, see [Runtime Configuration & Secret Management](10.3). For fetch patching and API routing differences, see [Desktop vs Web Runtime Differences](10.4).

---

## Architecture Overview

The Tauri backend serves as the native shell that bridges the WebView-based frontend with OS-level capabilities. It manages three primary concerns: secure storage (OS keychain), persistent data (JSON cache), and process orchestration (Node.js sidecar).

### System Entity Mapping
This diagram associates logical system components with their corresponding Rust structs and file entities.

Title: Tauri Backend Entity Mapping
```mermaid
graph TB
    subgraph "Frontend (TypeScript/WebView)"
        FE["window.__TAURI_INTERNALS__<br/>IPC Bridge"]
    end
    
    subgraph "Tauri Backend (main.rs)"
        IPC["IPC Command Router<br/>require_trusted_window()"]
        LocalApiState["struct LocalApiState<br/>child: Mutex&lt;Child&gt;<br/>token: Mutex&lt;String&gt;<br/>port: Mutex&lt;u16&gt;"]
        SecretsCache["struct SecretsCache<br/>secrets: Mutex&lt;HashMap&lt;String,String&gt;&gt;"]
        PersistentCache["struct PersistentCache<br/>data: Mutex&lt;Map&lt;String,Value&gt;&gt;<br/>dirty: Mutex&lt;bool&gt;"]
        MenuSystem["Menu System<br/>build_app_menu()<br/>handle_menu_event()"]
        WindowMgr["Window Manager<br/>TRUSTED_WINDOWS"]
    end
    
    subgraph "OS Integration"
        Keychain["OS Keychain<br/>secrets-vault entry<br/>KEYRING_SERVICE"]
        CacheFile["persistent-cache.json<br/>atomic writes"]
        SidecarProc["Node.js Sidecar<br/>local-api-server.mjs<br/>DEFAULT_LOCAL_API_PORT"]
    end
    
    FE -->|invoke| IPC
    IPC --> LocalApiState
    IPC --> SecretsCache
    IPC --> PersistentCache
    IPC --> MenuSystem
    IPC --> WindowMgr
    
    LocalApiState -->|spawn/manage| SidecarProc
    SecretsCache <-->|read/write| Keychain
    PersistentCache <-->|debounced flush| CacheFile
```

Sources: [src-tauri/src/main.rs:68-105](), [src-tauri/src/main.rs:21-33]()

---

## IPC Command System

The backend exposes IPC commands to the frontend via Tauri's `#[tauri::command]` macro. All sensitive commands validate the caller window label against `TRUSTED_WINDOWS` to prevent unauthorized access from injected content.

### Trusted Window Validation

Title: IPC Security Validation Flow
```mermaid
graph LR
    Caller["IPC Caller"] -->|"webview.label()"| Validator["require_trusted_window()"]
    Validator -->|"label in TRUSTED_WINDOWS"| Allowed["Command Executed"]
    Validator -->|"other label"| Blocked["Error: 'Command not allowed'"]
```

**Trusted Windows:** `main`, `settings`, `live-channels` [src-tauri/src/main.rs:33]()

Sources: [src-tauri/src/main.rs:234-240]()

### Command Categories

| Category | Commands | Purpose |
|----------|----------|---------|
| **Sidecar** | `get_local_api_token`, `get_local_api_port`, `get_desktop_runtime_info` | Sidecar connectivity and authentication [src-tauri/src/main.rs:242-280]() |
| **Secrets** | `list_supported_secret_keys`, `get_secret`, `get_all_secrets`, `set_secret`, `delete_secret` | OS keychain operations (29 supported keys) [src-tauri/src/main.rs:282-351]() |
| **Cache** | `read_cache_entry`, `write_cache_entry`, `delete_cache_entry` | Persistent JSON cache operations [src-tauri/src/main.rs:416-450]() |
| **Windows** | `open_settings_window_command`, `close_settings_window`, `open_live_channels_window_command` | Window lifecycle management [src-tauri/src/main.rs:635-685]() |
| **System** | `open_url`, `open_logs_folder`, `open_sidecar_log_file` | OS integration (shell open, logs) [src-tauri/src/main.rs:486-550]() |
| **Network** | `fetch_polymarket` | Native TLS bypass for Cloudflare JA3 blocking [src-tauri/src/main.rs:609-633]() |

Sources: [src-tauri/src/main.rs:242-685]()

### Supported Secret Keys

29 secret keys are supported for keychain storage, defined in `SUPPORTED_SECRET_KEYS` [src-tauri/src/main.rs:36-66]():

```
GROQ_API_KEY, OPENROUTER_API_KEY, TAVILY_API_KEYS, BRAVE_API_KEYS,
SERPAPI_API_KEYS, FRED_API_KEY, EIA_API_KEY, CLOUDFLARE_API_TOKEN,
ACLED_ACCESS_TOKEN, URLHAUS_AUTH_KEY, OTX_API_KEY, ABUSEIPDB_API_KEY,
WINGBITS_API_KEY, WS_RELAY_URL, VITE_OPENSKY_RELAY_URL,
OPENSKY_CLIENT_ID, OPENSKY_CLIENT_SECRET, AISSTREAM_API_KEY,
VITE_WS_RELAY_URL, FINNHUB_API_KEY, NASA_FIRMS_API_KEY,
UCDP_ACCESS_TOKEN, OLLAMA_API_URL, OLLAMA_MODEL,
WORLDMONITOR_API_KEY, WTO_API_KEY, AVIATIONSTACK_API, ICAO_API_KEY,
WM_DESKTOP_SHARED_SECRET
```

---

## Secrets Management

The backend implements a two-tier secret storage strategy: a consolidated vault (single keychain prompt) and an in-memory cache (avoids repeated OS prompts).

### SecretsCache Architecture

Title: Keychain Vault and Cache Flow
```mermaid
graph TB
    subgraph "Initialization (App Launch)"
        Start["SecretsCache::load_from_keychain()"]
        TryVault["Read 'secrets-vault' entry"]
        TryIndividual["Read individual keys<br/>(migration path)"]
        Consolidate["Write consolidated vault<br/>Delete individual entries"]
    end
    
    subgraph "Runtime"
        MemCache["In-Memory HashMap<br/>secrets: Mutex&lt;HashMap&lt;String,String&gt;&gt;"]
        IPCGet["IPC: get_secret()<br/>get_all_secrets()"]
        IPCSet["IPC: set_secret()<br/>delete_secret()"]
    end
    
    subgraph "OS Keychain"
        Vault["Entry::new(KEYRING_SERVICE, 'secrets-vault')<br/>JSON-serialized HashMap"]
    end
    
    Start --> TryVault
    TryVault -->|success| MemCache
    TryVault -->|missing| TryIndividual
    TryIndividual --> Consolidate
    Consolidate --> MemCache
    
    IPCGet --> MemCache
    IPCSet --> Consolidate
    Consolidate --> Vault
    MemCache --> IPCGet
```

**Vault Consolidation Benefits:**
- **Single keychain prompt** at startup (macOS Keychain Access requires user approval per `Entry::get_password()`) [src-tauri/src/main.rs:91, 109-111]()
- **Migration path** from old individual-key format to consolidated vault [src-tauri/src/main.rs:127-140]()
- **Atomic updates** via `save_vault()` helper [src-tauri/src/main.rs:217-226]()

Sources: [src-tauri/src/main.rs:107-160](), [src-tauri/src/main.rs:217-226]()

### Secret Lifecycle

Title: Secret Update Sequence
```mermaid
sequenceDiagram
    participant FE as Frontend
    participant IPC as IPC Command
    participant Cache as SecretsCache
    participant OS as OS Keychain
    participant Sidecar as Local API Sidecar
    
    Note over FE,OS: Initial Load
    FE->>IPC: get_all_secrets()
    IPC->>Cache: secrets.lock()
    Cache-->>FE: HashMap&lt;key,value&gt;
    
    Note over FE,Sidecar: Secret Update
    FE->>IPC: set_secret(key, value)
    IPC->>Cache: Build proposed state
    Cache->>OS: save_vault(proposed)
    OS-->>Cache: OK
    Cache->>Cache: Commit to in-memory
    IPC-->>FE: Success
    FE->>Sidecar: POST /api/local-env-update
    Note over Sidecar: Secret available immediately
```

**Persistence Strategy:**
1. Build proposed state (add/update/delete key) [src-tauri/src/main.rs:324-330]()
2. Persist to keychain first (durability guarantee) via `save_vault` [src-tauri/src/main.rs:331]()
3. Commit to in-memory cache only if keychain write succeeds [src-tauri/src/main.rs:332]()

Sources: [src-tauri/src/main.rs:308-351](), [src/services/runtime-config.ts:80-82]()

---

## Persistent Cache

The `PersistentCache` provides a persistent JSON key-value store with debounced writes to minimize disk I/O. It mirrors `persistent-cache.json` in memory and uses atomic write semantics (temp file + rename) to prevent corruption.

### Cache Architecture

Title: Persistent Cache Sync Logic
```mermaid
graph TB
    subgraph "In-Memory State"
        Data["data: Mutex&lt;Map&lt;String,Value&gt;&gt;"]
        Dirty["dirty: Mutex&lt;bool&gt;"]
        Gen["generation: Mutex&lt;u64&gt;"]
        Sched["flush_scheduled: Mutex&lt;bool&gt;"]
    end
    
    subgraph "IPC Operations"
        Read["read_cache_entry(key)"]
        Write["write_cache_entry(key,value)"]
        Delete["delete_cache_entry(key)"]
    end
    
    subgraph "Flush Thread"
        Debounce["2-second debounce timer"]
        FlushLogic["PersistentCache::flush()"]
        AtomicWrite["Write to .tmp<br/>Rename to .json"]
    end
    
    Read --> Data
    Write --> Data
    Write --> Dirty
    Write --> Debounce
    Delete --> Data
    Delete --> Dirty
    Delete --> Debounce
    
    Dirty -->|changed| Debounce
    Debounce -->|"after 2s"| FlushLogic
    FlushLogic -->|dirty=true| AtomicWrite
    AtomicWrite --> Gen
```

**Debounced Flush Logic:**
- Writes set `dirty = true` and increment `generation` [src-tauri/src/main.rs:427-448]()
- `schedule_debounced_flush()` spawns a background thread if not already scheduled [src-tauri/src/main.rs:371-414]()
- Retries up to 5 times on flush errors [src-tauri/src/main.rs:369, 404-414]()

**Atomic Write Implementation:**
1. Serialize `Map` to JSON string [src-tauri/src/main.rs:201-202]()
2. Write to `.tmp` file [src-tauri/src/main.rs:206-208]()
3. `fs::rename(tmp, path)` to ensure atomic replacement [src-tauri/src/main.rs:209-210]()
4. Set `dirty = false` [src-tauri/src/main.rs:214]()

Sources: [src-tauri/src/main.rs:162-216](), [src-tauri/src/main.rs:366-450]()

---

## Sidecar Process Management

The backend spawns and manages a Node.js child process running `local-api-server.mjs` on `localhost:46123` (default port). Process state is tracked in `LocalApiState`.

### LocalApiState Structure

```rust
struct LocalApiState {
    child: Mutex<Option<Child>>,     // Node.js process handle
    token: Mutex<Option<String>>,    // 64-char hex Bearer token
    port: Mutex<Option<u16>>,        // Dynamic port (46123 default)
    http_client: reqwest::Client,    // For fetch_polymarket fallback
}
```

Sources: [src-tauri/src/main.rs:68-88]()

### Sidecar Startup Sequence

Title: Node.js Sidecar Lifecycle
```mermaid
sequenceDiagram
    participant Main as main.rs::main()
    participant Resolver as resolve_node_binary()
    participant Launcher as start_local_api()
    participant Node as Node.js Process
    participant PortFile as sidecar.port
    
    Note over Main,Node: App Launch
    Main->>Resolver: Find node executable
    Resolver-->>Main: /usr/bin/node (or bundled)
    Main->>Launcher: start_local_api()
    
    Launcher->>Launcher: generate_local_token() (64 hex)
    Launcher->>Launcher: Resolve sidecar script path
    Launcher->>Node: spawn node local-api-server.mjs
    Note over Node: ENV: LOCAL_API_PORT=46123<br/>LOCAL_API_TOKEN=...
    
    Node->>PortFile: Write actual port (46123)
    Launcher->>PortFile: read_port_file() (poll 3s)
    PortFile-->>Launcher: 46123
    Launcher->>Launcher: Update port state
    
    Note over Main,Node: Frontend IPC
    Main->>Main: get_local_api_token()
    Main-->>Main: Return Bearer token
```

**Node Binary Resolution Priority** [src-tauri/src/main.rs:916-975]():
1. `LOCAL_API_NODE_BIN` environment variable (explicit override)
2. Bundled runtime: `resources/sidecar/node/node` (production builds)
3. System `PATH` lookup

**Token Security:**
- 32-byte CSPRNG via `getrandom` crate [src-tauri/src/main.rs:228-232]()
- 64-character hex string (256-bit entropy)
- Prevents other local processes from accessing sidecar on `localhost:46123` [src-tauri/sidecar/local-api-server.mjs:13-17]()

Sources: [src-tauri/src/main.rs:994-1216](), [src-tauri/sidecar/local-api-server.mjs:1-17]()

---

## Menu System

Native menus are built using Tauri's menu API. macOS uses a shared app-wide menu bar; Windows/Linux use per-window menus.

### Menu Structure

Title: Native Menu Hierarchy
```mermaid
graph TB
    AppMenu["build_app_menu()"]
    
    FileMenu["File Menu"]
    EditMenu["Edit Menu"]
    HelpMenu["Help Menu"]
    
    Settings["Settings...<br/>Cmd+,<br/>→ open_settings_window()"]
    Quit["Quit<br/>→ app.exit()"]
    
    About["About World Monitor<br/>→ show about dialog"]
    GitHub["GitHub Repository<br/>→ open browser"]
    DevTools["Toggle Developer Tools<br/>Cmd+Alt+I<br/>(devtools feature)"]
    
    EditItems["Undo/Redo/Cut/Copy/<br/>Paste/Select All"]
    
    AppMenu --> FileMenu
    AppMenu --> EditMenu
    AppMenu --> HelpMenu
    
    FileMenu --> Settings
    FileMenu --> Quit
    
    HelpMenu --> About
    HelpMenu --> GitHub
    HelpMenu --> DevTools
    
    EditMenu --> EditItems
```

Sources: [src-tauri/src/main.rs:731-834]()

---

## Window Management

The backend manages window types: `main` (primary app), `settings` (configuration UI), and `live-channels` (YouTube stream manager).

### Settings Window

Title: Settings Window Creation
```mermaid
graph LR
    Trigger["Menu: Settings...<br/>or IPC: open_settings_window_command"] --> Check["Check if 'settings' window exists"]
    Check -->|exists| Focus["window.show()<br/>window.set_focus()"]
    Check -->|missing| Create["WebviewWindowBuilder::new()<br/>url: settings.html"]
    Create --> RemoveMenu["#[cfg(not(target_os='macos'))]<br/>window.remove_menu()"]
```

**Configuration:**
- **URL:** `settings.html` (separate HTML entry point) [src-tauri/src/main.rs:644]()
- **Title bar:** Overlay style (native controls + draggable region) [src-tauri/src/main.rs:646]()

Sources: [src-tauri/src/main.rs:635-660]()

---

## System Integration

### Shell Open (URLs and Paths)

`open_url()` and related commands use platform-specific shell commands [src-tauri/src/main.rs:486-533]():

| Platform | Command |
|----------|---------|
| macOS | `open <arg>` |
| Windows | `cmd /c start "" <arg>` |
| Linux | `xdg-open <arg>` |

Sources: [src-tauri/src/main.rs:486-533]()

### Native TLS Fetch (Polymarket)

`fetch_polymarket()` bypasses Cloudflare fingerprinting by using Rust's `reqwest::Client` with native TLS instead of the WebView's fetch implementation [src-tauri/src/main.rs:609-633]().

Sources: [src-tauri/src/main.rs:609-633]()

---

## Initialization and Lifecycle

The Tauri app initialization sequence:

Title: App Initialization Sequence
```mermaid
sequenceDiagram
    participant Main as main.rs::main()
    participant Builder as tauri::Builder
    participant Setup as .setup()
    participant App as tauri::App
    participant Runtime as RunEvent Loop
    
    Main->>Builder: tauri::Builder::default()
    Builder->>Builder: .manage(LocalApiState)
    Builder->>Builder: .manage(SecretsCache)
    Builder->>Builder: .manage(PersistentCache)
    
    Builder->>Setup: .setup(|app|)
    Setup->>Setup: build_app_menu()
    Setup->>Setup: start_local_api(app)
    Setup-->>Builder: Ok(())
    
    Builder->>App: .run()
    App->>Runtime: Event loop start
    
    loop Main Window Events
        Runtime->>Runtime: WindowEvent::CloseRequested
        Note over Runtime: If main window, stop sidecar
        Runtime->>Runtime: child.kill()
        Runtime->>Runtime: app.exit()
    end
```

Sources: [src-tauri/src/main.rs:1219-1304]()

---

# Page: Local API Sidecar

# Local API Sidecar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [settings.html](settings.html)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)

</details>



## Purpose and Scope

The **local API sidecar** is a Node.js HTTP server (`local-api-server.mjs`) that runs as a child process in the Tauri desktop application, enabling direct execution of API handler code on the user's machine. The sidecar serves API requests at `http://127.0.0.1:<dynamic-port>`, bypassing CORS restrictions and allowing the desktop app to access user-managed API keys stored in the OS keychain. This document covers the sidecar server implementation, lifecycle management, request routing, secret synchronization, and cloud fallback mechanisms.

For information about the Rust backend that launches the sidecar, see [Tauri Backend & Native Integration](). For the frontend fetch interception that routes requests to the sidecar, see [Desktop vs Web Runtime Differences](). For secret management workflows, see [Runtime Configuration & Secret Management]().

---

## Architecture Overview

The sidecar bridges the Tauri WebView (frontend) and cloud API endpoints, providing a local execution environment for API handlers while maintaining cloud fallback capabilities.

**Sidecar Architecture & Data Flow**
```mermaid
graph TB
    subgraph "Tauri_Desktop_Application"
        WebView["WebView (Preact App)"]
        FetchPatch["installRuntimeFetchPatch<br/>(runtime.ts)"]
        TauriBackend["main.rs<br/>Rust Backend"]
        Keychain["OS Keychain<br/>(secrets-vault)"]
    end
    
    subgraph "Local_Sidecar_Process"
        SidecarServer["local-api-server.mjs<br/>Node.js HTTP Server"]
        RouteTable["Route Table<br/>(api/*.js modules)"]
        EnvRuntime["Environment Runtime<br/>(ALLOWED_ENV_KEYS)"]
    end
    
    subgraph "External_Resources"
        CloudAPI["Vercel Edge Functions<br/>api.worldmonitor.app"]
        UpstreamAPIs["Upstream APIs<br/>(FRED, EIA, Groq, etc)"]
    end
    
    WebView -->|"fetch('/api/*')"| FetchPatch
    FetchPatch -->|"GET http://127.0.0.1:PORT/api/*<br/>Authorization: Bearer TOKEN"| SidecarServer
    SidecarServer -->|"match route"| RouteTable
    RouteTable -->|"execute handler"| UpstreamAPIs
    SidecarServer -->|"fallback on error"| CloudAPI
    
    TauriBackend -->|"spawn child process"| SidecarServer
    TauriBackend -->|"read secrets"| Keychain
    TauriBackend -->|"IPC: get_local_api_token"| FetchPatch
    
    WebView -->|"setSecretValue()"| Keychain
    Keychain -->|"sync to sidecar"| EnvRuntime
```
Sources: [src-tauri/sidecar/local-api-server.mjs:1-136](), [src-tauri/src/main.rs:994-1110](), [src/services/runtime.ts:179-254]()

---

## Sidecar Lifecycle

### Startup Sequence

The sidecar is launched during Tauri application initialization and follows this startup protocol:

**Sidecar Bootstrap Sequence**
```mermaid
sequenceDiagram
    participant Main as "main.rs"
    participant Node as "local-api-server.mjs"
    participant PortFile as "sidecar.port"
    participant Frontend as "runtime.ts"

    Main->>Main: "generate_local_token()"
    Main->>Main: "resolve_node_binary()"
    Main->>Main: "delete old sidecar.port"
    
    Main->>Node: "spawn node process"<br/>env: "LOCAL_API_PORT=46123"<br/>env: "LOCAL_API_TOKEN=..."
    
    Node->>Node: "scan for available port"<br/>(46123 -> 46124 -> ...)
    Node->>PortFile: "write actual port number"
    Node->>Node: "start HTTP server"
    
    Main->>PortFile: "poll for port (timeout 5s)"
    PortFile-->>Main: "return PORT"
    Main->>Main: "store port in LocalApiState"
    
    Frontend->>Main: "IPC: get_local_api_port()"
    Main-->>Frontend: "return PORT"
    Frontend->>Main: "IPC: get_local_api_token()"
    Main-->>Frontend: "return TOKEN"
    
    Frontend->>Node: "fetch('http://127.0.0.1:PORT/api/*')"<br/>"Authorization: Bearer TOKEN"
```
Sources: [src-tauri/src/main.rs:994-1110](), [src-tauri/sidecar/local-api-server.mjs:1462-1527]()

### Port Resolution

The sidecar uses **dynamic port allocation** to avoid conflicts. The Rust backend prefers port `46123` but allows the Node.js process to select an alternative if unavailable.

| Component | Responsibility |
|-----------|---------------|
| `main.rs` | Passes `DEFAULT_LOCAL_API_PORT` (46123) as preferred port; polls `LOCAL_API_PORT_FILE` with 5-second timeout [src-tauri/src/main.rs:25-27](). |
| `local-api-server.mjs` | Attempts preferred port, increments on `EADDRINUSE`, writes actual port to `LOCAL_API_PORT_FILE` [src-tauri/sidecar/local-api-server.mjs:1462-1527](). |
| `runtime.ts` | Calls `resolveLocalApiPort()` once at first API request via `tryInvokeTauri('get_local_api_port')`, caches `_resolvedPort` globally [src/services/runtime.ts:36-55](). |

Sources: [src-tauri/src/main.rs:25-27](), [src-tauri/sidecar/local-api-server.mjs:1462-1527](), [src/services/runtime.ts:30-59]()

### Token Authentication

The sidecar uses a **per-session Bearer token** to authenticate requests from the WebView, preventing access from other local processes.

- **Generation:** Generated in `main.rs` using a 64-character hexadecimal CSPRNG [src-tauri/src/main.rs:228-232]().
- **Validation:** `local-api-server.mjs` extracts the token from the `Authorization` header and compares it against the `LOCAL_API_TOKEN` environment variable [src-tauri/sidecar/local-api-server.mjs:1316-1334]().
- **Frontend Storage:** The token is retrieved via `tryInvokeTauri('get_local_api_token')` and included in all requests routed to the sidecar [src/services/runtime.ts:497-507]().

Sources: [src-tauri/src/main.rs:228-232](), [src-tauri/sidecar/local-api-server.mjs:1316-1334](), [src/services/runtime.ts:497-507]()

---

## Request Routing & Cloud Fallback

### Routing Logic

The sidecar **dynamically loads** JavaScript modules from the `api/` directory at startup, building a route table that mirrors Vercel's file-system routing [src-tauri/sidecar/local-api-server.mjs:344-370]().

**Routing Decision Tree**
```mermaid
graph TD
    Fetch["window.fetch(input, init)"]
    Target["getApiTargetFromRequestInput()"]
    
    Fetch --> Target
    
    Target -->|"not /api/*"| Passthrough["nativeFetch(input, init)"]
    Target -->|"/api/*"| PortCheck["_resolvedPort === null?"]
    
    PortCheck -->|"yes"| ResolvePort["await resolveLocalApiPort()"]
    PortCheck -->|"no"| TokenCheck
    
    ResolvePort --> TokenCheck["localApiToken valid?"]
    TokenCheck -->|"expired"| RefreshToken["tryInvokeTauri('get_local_api_token')"]
    TokenCheck -->|"valid"| BuildRequest
    
    RefreshToken --> BuildRequest["localUrl = http://127.0.0.1:PORT + target<br/>headers.set('Authorization', 'Bearer ' + token)"]
    
    BuildRequest --> LocalFetch["fetchLocalWithStartupRetry(localUrl)"]
    LocalFetch -->|"success"| CheckStatus["response.ok?"]
    LocalFetch -->|"connection error"| CloudFallback
    
    CheckStatus -->|"401 & token not stale"| RetryAuth["refresh token, retry once"]
    CheckStatus -->|"other error"| CloudFallback["allowCloudFallback?"]
    
    CloudFallback -->|"yes"| CloudRequest["fetch(remoteBase + target)"]
    CloudFallback -->|"no"| ThrowError["throw error"]
```
Sources: [src/services/runtime.ts:499-628](), [src/services/runtime.ts:238-260]()

### Cloud Fallback Mechanism

The sidecar supports an optional `cloudFallback` mode. If enabled via environment variable `LOCAL_API_CLOUD_FALLBACK=true`, the sidecar will proxy requests to the remote API (e.g., `api.worldmonitor.app`) if the local handler returns a 5xx error or is missing [src-tauri/sidecar/local-api-server.mjs:1255-1288]().

| Condition | Action |
|-----------|--------|
| Handler returns 500 | Retry against `remoteBase` [src-tauri/sidecar/local-api-server.mjs:1270-1280](). |
| Handler missing | Proxy to `remoteBase` [src-tauri/sidecar/local-api-server.mjs:1255-1260](). |
| Network Timeout | Detected via `isTransientVerificationError`, triggers fallback [src-tauri/sidecar/local-api-server.mjs:75-83](). |

Sources: [src-tauri/sidecar/local-api-server.mjs:1255-1288](), [src-tauri/sidecar/local-api-server.mjs:75-83]()

---

## Secret Management & Validation

### Environment Synchronization

The sidecar provides endpoints for the frontend to synchronize secrets stored in the Rust `SecretsCache` (keychain) to the Node.js process environment.

- **Single Update:** `/api/local-env-update` updates one key [src-tauri/sidecar/local-api-server.mjs:1091-1110]().
- **Batch Update:** `/api/local-env-update-batch` updates multiple keys at once [src-tauri/sidecar/local-api-server.mjs:1112-1168]().
- **Security:** Only keys in `ALLOWED_ENV_KEYS` (e.g., `GROQ_API_KEY`, `FRED_API_KEY`) can be updated [src-tauri/sidecar/local-api-server.mjs:138-146]().

Sources: [src-tauri/sidecar/local-api-server.mjs:1091-1168](), [src-tauri/sidecar/local-api-server.mjs:138-146]()

### Secret Validation

The sidecar implements `verifySecretWithApi`, which probes upstream providers to ensure a key is valid before it is persisted to the keychain [src-tauri/sidecar/local-api-server.mjs:680-700]().

**Supported Validation Providers:**
- **Groq/OpenRouter:** Probes `/v1/models` endpoint [src-tauri/sidecar/local-api-server.mjs:702-720]().
- **FRED:** Fetches a sample series [src-tauri/sidecar/local-api-server.mjs:763-780]().
- **EIA:** Probes the category API [src-tauri/sidecar/local-api-server.mjs:782-799]().
- **Ollama:** Checks `/api/tags` or `/v1/models` [src/services/ollama-models.ts:8-33]().

Sources: [src-tauri/sidecar/local-api-server.mjs:680-1088](), [src/services/ollama-models.ts:8-33]()

---

## Performance & Reliability

### Concurrency and Rate Limiting

To prevent overwhelming upstream APIs or local resources, the sidecar implements:
1. **Upstream Concurrency Limiter:** Restricts total active fetches to `MAX_CONCURRENT_UPSTREAM = 6` [src-tauri/sidecar/local-api-server.mjs:85-102]().
2. **Yahoo Finance Gating:** Shared queue `sidecarYahooGate` ensures 600ms spacing between requests to Yahoo Finance [src-tauri/sidecar/local-api-server.mjs:104-114]().

### Network Reliability

- **IPv4 Override:** The sidecar monkey-patches `globalThis.fetch` to use `family: 4`, forcing IPv4. This bypasses broken IPv6 implementations on government endpoints (EIA, NASA FIRMS) that cause `ETIMEDOUT` [src-tauri/sidecar/local-api-server.mjs:19-165]().
- **SSRF Protection:** Blocks requests to private/reserved IP ranges (e.g., `127.0.0.1`, `10.0.0.0/8`) in the RSS proxy to prevent the sidecar from being used as an internal network scanner [src-tauri/sidecar/local-api-server.mjs:183-239]().

Sources: [src-tauri/sidecar/local-api-server.mjs:19-165](), [src-tauri/sidecar/local-api-server.mjs:183-239](), [src-tauri/sidecar/local-api-server.mjs:85-114]()

---

# Page: Runtime Configuration & Secret Management

# Runtime Configuration & Secret Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [api/_rate-limit-fallback.js](api/_rate-limit-fallback.js)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.redis-rest](docker/Dockerfile.redis-rest)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/nginx-embed-security-headers.conf](docker/nginx-embed-security-headers.conf)
- [docker/nginx.conf.template](docker/nginx.conf.template)
- [docker/redis-rest-proxy.mjs](docker/redis-rest-proxy.mjs)
- [e2e/runtime-fetch.spec.ts](e2e/runtime-fetch.spec.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-content-corpus-sitemap.mjs](scripts/build-content-corpus-sitemap.mjs)
- [scripts/run-seeders.sh](scripts/run-seeders.sh)
- [scripts/shared/market-hours.cjs](scripts/shared/market-hours.cjs)
- [scripts/shared/market-quote-refresh.cjs](scripts/shared/market-quote-refresh.cjs)
- [scripts/shared/stocks.json](scripts/shared/stocks.json)
- [scripts/vercel-ignore.sh](scripts/vercel-ignore.sh)
- [settings.html](settings.html)
- [shared/stocks.json](shared/stocks.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-compose-no-default-secrets.test.mts](tests/docker-compose-no-default-secrets.test.mts)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/market-hours.test.mjs](tests/market-hours.test.mjs)

</details>



The runtime configuration and secret management system provides dynamic feature toggles and secure credential storage, with fundamentally different implementations for web and desktop deployments. This system enables features to degrade gracefully when credentials are missing and allows users to configure API keys at runtime without rebuilding the application.

---

## System Architecture

The runtime configuration system operates in two distinct modes depending on the deployment context. Web deployments rely on server-side environment variables read at build time, while desktop deployments use OS-native keychain storage with real-time updates via IPC and a local Node.js sidecar.

### Code Entity Mapping: Configuration Flow

The following diagram maps high-level configuration concepts to specific code entities in the `worldmonitor` repository.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrefs["User Preferences"]
        APIKeys["API Credentials"]
        FeatureSwitches["Feature Toggles"]
    end

    subgraph "Code Entity Space (src/services/runtime-config.ts)"
        RC_Object["RuntimeConfig [74-77]"]
        RC_Features["RUNTIME_FEATURES [118-296]"]
        RC_SecretKey["RuntimeSecretKey [4-31]"]
        RC_FeatureId["RuntimeFeatureId [33-58]"]
    end

    subgraph "Storage & Sync Entities"
        Tauri_Main["src-tauri/src/main.rs [34-66]"]
        Sidecar_JS["sidecar/local-api-server.mjs [15-17]"]
        LS_Toggles["worldmonitor-runtime-feature-toggles [79]"]
    end

    UserPrefs --> LS_Toggles
    APIKeys --> RC_SecretKey
    FeatureSwitches --> RC_FeatureId
    
    RC_SecretKey --> Tauri_Main
    RC_FeatureId --> RC_Features
    RC_Features --> RC_Object
    Tauri_Main --> Sidecar_JS
```

**Sources:** [src/services/runtime-config.ts:4-116](), [src/services/runtime-config.ts:118-296](), [src-tauri/src/main.rs:34-66](), [src-tauri/sidecar/local-api-server.mjs:15-17]()

---

## Secret Storage & Keychain Integration

### Vault Consolidation Strategy

Desktop deployments use a consolidated vault approach to minimize OS-level prompts (e.g., macOS Keychain). Instead of storing each secret as an individual entry, which triggers one authorization prompt per secret, all secrets are serialized into a single JSON object stored under the `secrets-vault` key [src-tauri/src/main.rs:110-125]().

The `SecretsCache` struct in `main.rs` manages this in-memory cache of keychain secrets [src-tauri/src/main.rs:92-94](). The `load_from_keychain` function handles the migration from individual keys to the consolidated vault format [src-tauri/src/main.rs:108-160]().

**Sources:** [src-tauri/src/main.rs:92-94](), [src-tauri/src/main.rs:108-160]()

### Keyring Operations (Tauri IPC)

The Rust backend exposes several IPC commands for secure keyring operations:

| Command | File:Line | Purpose |
|---------|-----------|---------|
| `get_all_secrets` | [src-tauri/src/main.rs:308]() | Reads the entire consolidated vault from the keychain. |
| `set_secret` | [src-tauri/src/main.rs:319]() | Updates or adds a specific key-value pair in the vault. |
| `delete_secret` | [src-tauri/src/main.rs:339]() | Removes a secret from the keychain vault. |
| `list_supported_secret_keys` | [src-tauri/src/main.rs:274]() | Returns the `SUPPORTED_SECRET_KEYS` allowlist. |

All commands are protected by `require_trusted_window`, restricting access to specific windows like `main`, `settings`, and `live-channels` [src-tauri/src/main.rs:33]().

**Sources:** [src-tauri/src/main.rs:33](), [src-tauri/src/main.rs:274-351]()

---

## Sidecar Environment Synchronization

The desktop sidecar (`local-api-server.mjs`) is a Node.js process that executes API handlers. It requires access to the same secrets as the frontend. Secrets are synchronized from the Tauri backend to the sidecar via authenticated HTTP endpoints using a shared secret [src-tauri/src/main.rs:34]().

### Code Entity Mapping: Secret Synchronization

```mermaid
sequenceDiagram
    participant UI as RuntimeConfigPanel (src/components/RuntimeConfigPanel.ts)
    participant RC as Runtime Service (src/services/runtime-config.ts)
    participant Tauri as Rust Backend (src-tauri/src/main.rs)
    participant Sidecar as Sidecar Server (local-api-server.mjs)

    UI->>RC: setSecretValue(key, value) [482]
    RC->>Tauri: invoke('set_secret') [488]
    Tauri->>Tauri: SecretsCache::load_from_keychain [108-160]
    RC->>Sidecar: POST /api/local-env-update [81]
    Sidecar->>Sidecar: Update process.env via verify_auth [15-17]
```

The sidecar uses `WM_DESKTOP_SHARED_SECRET` to sign and verify requests between the Tauri frontend and the local API server [src-tauri/sidecar/local-api-server.mjs:15-17]().

**Sources:** [src/services/runtime-config.ts:81-85](), [src/services/runtime-config.ts:482-500](), [src-tauri/src/main.rs:108-160](), [src-tauri/sidecar/local-api-server.mjs:15-17]()

---

## Feature Toggle System

### Feature Definitions

The system defines features via the `RUNTIME_FEATURES` array [src/services/runtime-config.ts:118](). Each definition includes required secrets and fallback behaviors.

| Feature ID | Required Secrets | Fallback Behavior |
|------------|------------------|-------------------|
| `aiGroq` | `GROQ_API_KEY` | Falls back to OpenRouter, then local browser model. |
| `economicFred` | `FRED_API_KEY` | Economic panel remains available with non-FRED metrics. |
| `aisRelay` | `AISSTREAM_API_KEY`, `WS_RELAY_URL` | AIS vessel tracking is disabled. |
| `aiOllama` | `OLLAMA_API_URL`, `OLLAMA_MODEL` | Falls back to Groq, then OpenRouter. |

**Sources:** [src/services/runtime-config.ts:118-296]()

### Availability Calculation

Feature availability is calculated in `isFeatureAvailable` [src/services/runtime-config.ts:415](). For web deployments, it returns `true` if the toggle is enabled. For desktop, it additionally verifies that all `requiredSecrets` (or `desktopRequiredSecrets`) have valid values in the vault [src/services/runtime-config.ts:415-442]().

**Sources:** [src/services/runtime-config.ts:415-442]()

---

## Secret Validation System

Secrets undergo two-tier validation: local format checking and remote provider verification.

1.  **Local Validation**: `validateSecret` performs regex and length checks (e.g., ensuring `OLLAMA_API_URL` is a valid URL) [src/services/runtime-config.ts:325-353]().
2.  **Remote Verification**: `verifySecretWithApi` calls the sidecar's `/api/local-validate-secret` endpoint [src/services/runtime-config.ts:526-576](). The sidecar performs provider-specific probes to confirm the key is active.

**Sources:** [src/services/runtime-config.ts:325-353](), [src/services/runtime-config.ts:526-576]()

---

## Settings Window Integration

The settings window uses `src/settings-main.ts` to provide a unified UI for managing configuration.

### Key Components:
*   **Feature Cards**: Rendered via `renderFeatureCard`, these display toggles and secret input fields with real-time validation feedback [src/settings-main.ts:326]().
*   **Status Indicators**: Visual feedback on feature readiness is provided through status dots [src/styles/settings-window.css:187-197]().
*   **Desktop Runtime Detection**: The `isDesktopRuntime` utility determines whether to use local storage or the Tauri IPC bridge for settings persistence [src/services/runtime.ts:98-114]().

**Sources:** [src/settings-main.ts:326-448](), [src/styles/settings-window.css:187-197](), [src/services/runtime.ts:98-114]()

---

## RuntimeConfigPanel Component

The `RuntimeConfigPanel` provides an embeddable UI for configuration management [src/components/RuntimeConfigPanel.ts:34](). It supports a `buffered` mode where changes are staged in `pendingSecrets` before being committed [src/components/RuntimeConfigPanel.ts:47]().

### Key Functions:
*   **`verifyPendingSecrets`**: Triggers remote verification for all staged changes in parallel with a 15s timeout [src/components/RuntimeConfigPanel.ts:109-156]().
*   **`commitVerifiedSecrets`**: Persists only the keys that passed verification to the keychain and sidecar [src/components/RuntimeConfigPanel.ts:62-71]().
*   **`getMissingRequiredSecrets`**: Identifies gaps in configuration for enabled features [src/components/RuntimeConfigPanel.ts:84-98]().

**Sources:** [src/components/RuntimeConfigPanel.ts:34-51](), [src/components/RuntimeConfigPanel.ts:62-71](), [src/components/RuntimeConfigPanel.ts:84-98](), [src/components/RuntimeConfigPanel.ts:109-156]()

---

## Premium Auth Injection

The `premiumFetch` wrapper ensures that authenticated requests to premium RPC endpoints include the necessary credentials regardless of the runtime [src/services/premium-fetch.ts:66]().

1.  **Desktop/Test**: Checks `WORLDMONITOR_API_KEY` from the runtime config snapshot [src/services/premium-fetch.ts:80]().
2.  **Clerk**: Falls back to a Clerk Bearer token if available [src/services/premium-fetch.ts:110]().
3.  **Local Sidecar**: In desktop mode, requests are routed to `127.0.0.1:46123` with local auth headers [src/services/runtime.ts:30]().

**Sources:** [src/services/premium-fetch.ts:66-129](), [src/services/runtime.ts:30](), [src/services/runtime.ts:126]()

---

# Page: Desktop vs Web Runtime Differences

# Desktop vs Web Runtime Differences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [api/_rate-limit-fallback.js](api/_rate-limit-fallback.js)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.redis-rest](docker/Dockerfile.redis-rest)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/nginx-embed-security-headers.conf](docker/nginx-embed-security-headers.conf)
- [docker/nginx.conf.template](docker/nginx.conf.template)
- [docker/redis-rest-proxy.mjs](docker/redis-rest-proxy.mjs)
- [e2e/runtime-fetch.spec.ts](e2e/runtime-fetch.spec.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-content-corpus-sitemap.mjs](scripts/build-content-corpus-sitemap.mjs)
- [scripts/run-seeders.sh](scripts/run-seeders.sh)
- [scripts/shared/market-hours.cjs](scripts/shared/market-hours.cjs)
- [scripts/shared/market-quote-refresh.cjs](scripts/shared/market-quote-refresh.cjs)
- [scripts/shared/stocks.json](scripts/shared/stocks.json)
- [scripts/vercel-ignore.sh](scripts/vercel-ignore.sh)
- [settings.html](settings.html)
- [shared/stocks.json](shared/stocks.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [tests/docker-compose-no-default-secrets.test.mts](tests/docker-compose-no-default-secrets.test.mts)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/market-hours.test.mjs](tests/market-hours.test.mjs)

</details>



## Purpose and Scope

This document describes the dual runtime architecture that allows World Monitor to run as both a web application (browser-based) and a native desktop application (Tauri-based) from a single codebase. It covers runtime detection, API request routing differences, security model variations, and deployment-specific behaviors.

For the Tauri backend implementation details, see [Tauri Backend & Native Integration](). For the local API sidecar server architecture, see [Local API Sidecar](). For secret management specifics, see [Runtime Configuration & Secret Management]().

---

## Runtime Detection

World Monitor detects the execution environment at startup to determine whether it's running in desktop or web mode. The detection logic uses multiple signals to handle both production and development scenarios.

### Detection Probe

The `detectDesktopRuntime()` function evaluates three categories of signals:

1.  **Tauri Globals**: Presence of `__TAURI_INTERNALS__` or `__TAURI__` in the global scope [src/services/runtime.ts:108]().
2.  **User Agent**: `Tauri` substring in `navigator.userAgent` [src/services/runtime.ts:74]().
3.  **Location Protocol/Host**: `tauri:`, `asset:`, `tauri.localhost`, or `https://localhost` (secure localhost for dev mode) [src/services/runtime.ts:86-95]().

Title: "Runtime Detection Logic"
```mermaid
graph TB
    Start["isDesktopRuntime()"]
    ForceCheck["VITE_DESKTOP_RUNTIME<br/>environment flag?"]
    GlobalCheck["__TAURI_INTERNALS__<br/>in window?"]
    UACheck["'Tauri' in<br/>navigator.userAgent?"]
    LocationCheck["tauri:// or asset://<br/>or tauri.localhost<br/>or https://localhost?"]
    Desktop["Return true<br/>(Desktop Runtime)"]
    Web["Return false<br/>(Web Runtime)"]
    
    Start --> ForceCheck
    ForceCheck -->|Yes| Desktop
    ForceCheck -->|No| GlobalCheck
    GlobalCheck -->|Yes| Desktop
    GlobalCheck -->|No| UACheck
    UACheck -->|Yes| Desktop
    UACheck -->|No| LocationCheck
    LocationCheck -->|Yes| Desktop
    LocationCheck -->|No| Web
```
Sources: [src/services/runtime.ts:73-114]()

---

## API Request Flow

The desktop and web runtimes route API requests through completely different infrastructure, enabling distinct security and caching strategies.

### Web Runtime Flow

Title: "Web API Request Path"
```mermaid
sequenceDiagram
    participant Browser
    participant VercelEdge as "Vercel Edge Functions<br/>(api.worldmonitor.app)"
    participant Redis as "Upstash Redis<br/>(Shared Cache)"
    participant Upstream as "External APIs"
    
    Browser->>Browser: "fetch('/api/market/v1/list-market-quotes')"
    Browser->>VercelEdge: "GET api.worldmonitor.app/api/..."
    VercelEdge->>Redis: "Check cache key"
    alt Cache Hit
        Redis-->>VercelEdge: "Return cached data"
        VercelEdge-->>Browser: "200 OK (X-Cache: REDIS-HIT)"
    else Cache Miss
        VercelEdge->>Upstream: "Fetch from external API"
        Upstream-->>VercelEdge: "Return fresh data"
        VercelEdge->>Redis: "Store with TTL"
        VercelEdge-->>Browser: "200 OK (X-Cache: MISS)"
    end
```

**Web characteristics:**
*   All requests go to `api.worldmonitor.app` (Cloudflare-fronted Vercel) [src/services/runtime.ts:153]().
*   API keys stored as Vercel environment variables [.env.example:28-101]().
*   Shared Redis cache benefits all users [src/services/runtime.ts:225]().
*   CORS restrictions apply via `vercel.json` configuration.

### Desktop Runtime Flow

Title: "Desktop API Request Path (Sidecar)"
```mermaid
sequenceDiagram
    participant Frontend as "Tauri WebView<br/>(Frontend Code)"
    participant FetchPatch as "installRuntimeFetchPatch<br/>(Request Interceptor)"
    participant Sidecar as "local-api-server.mjs<br/>(localhost:46123)"
    participant Keychain as "OS Keychain<br/>(Credentials)"
    participant Handler as "Handler Module<br/>(api/market.js)"
    participant Upstream as "External API"
    
    Frontend->>FetchPatch: "fetch('/api/market/v1/list-market-quotes')"
    FetchPatch->>FetchPatch: "Detect /api/* path"
    FetchPatch->>Sidecar: "http://127.0.0.1:46123/api/..."<br/>"Authorization: Bearer <token>"
    Sidecar->>Keychain: "Read FINNHUB_API_KEY"
    Keychain-->>Sidecar: "Return secret"
    Sidecar->>Handler: "Execute handler function"
    Handler->>Upstream: "Fetch with user's API key"
    alt Upstream Success
        Upstream-->>Handler: "Return data"
        Handler-->>Sidecar: "Return response"
        Sidecar-->>FetchPatch: "200 OK"
        FetchPatch-->>Frontend: "Return response"
    end
```

**Desktop characteristics:**
*   Requests intercepted and routed to localhost sidecar [src/services/runtime.ts:400-481]().
*   API keys stored in OS keychain via `SecretsCache` [src-tauri/src/main.rs:107-160]().
*   Sidecar forces IPv4 for upstream requests to bypass IPv6 timeouts at government endpoints like NASA or FRED [src-tauri/sidecar/local-api-server.mjs:19-23]().
*   Local sidecar failure results in logging to `local-api.log` [src-tauri/src/main.rs:27]().

Sources: [src/services/runtime.ts:400-481](), [src-tauri/sidecar/local-api-server.mjs:19-23](), [src-tauri/src/main.rs:107-160]()

---

## Fetch Patching Mechanism

The `installRuntimeFetchPatch()` function intercepts the global `fetch` API in desktop builds to redirect API calls to the local sidecar.

### Interception Logic

| Component | Behavior |
| :--- | :--- |
| **Trigger** | Called early in application lifecycle [src/services/runtime.ts:400]() |
| **Guard** | Only active when `isDesktopRuntime()` returns `true` [src/services/runtime.ts:401]() |
| **Pattern Match** | Intercepts paths matching `KEYED_CLOUD_API_PATTERN` [src/services/runtime.ts:20]() |
| **Token Injection** | Retrieves Bearer token via `get_local_api_token` IPC [src/services/runtime.ts:422]() |
| **Port Resolution** | Calls `resolveLocalApiPort()` to get dynamic sidecar port [src/services/runtime.ts:36-55]() |
| **URL Rewrite** | `fetch('/api/foo')` → `fetch('http://127.0.0.1:<port>/api/foo')` [src/services/runtime.ts:126-127]() |

Title: "Request Normalization and Routing"
```mermaid
graph LR
    subgraph "Original Request"
        OrigFetch["fetch('/api/market/v1/list-market-quotes')"]
    end
    
    subgraph "Fetch Patch Layer"
        Intercept["getApiTargetFromRequestInput()"]
        Match{"Matches /api/* pattern?"}
        BuildUrl["toRuntimeUrl(path)"]
        InjectToken["Add Authorization:<br/>Bearer token"]
    end
    
    subgraph "Network Layer"
        Sidecar["http://127.0.0.1:46123/api/market/v1/list-market-quotes<br/>Authorization: Bearer abc123..."]
    end
    
    OrigFetch --> Intercept
    Intercept --> Match
    Match -->|Yes| BuildUrl
    Match -->|No| OrigFetch
    BuildUrl --> InjectToken
    InjectToken --> Sidecar
```

Sources: [src/services/runtime.ts:14-481]()

---

## Security Models

### Web Runtime: Server-Side Secrets
Secrets are stored as environment variables in the Vercel project and accessed only by Edge Functions. They are never exposed to the browser. CSP headers in `src-tauri/tauri.conf.json` (for desktop) and `vercel.json` (for web) enforce strict `connect-src` and `frame-src` policies [src-tauri/tauri.conf.json:32]().

### Desktop Runtime: OS Keychain and IPC
Secrets are stored in the OS Keychain using the `keyring` crate [src-tauri/Cargo.toml:15](). The Rust backend provides an in-memory `SecretsCache` to avoid repeated keychain prompts (which trigger OS-level UI popups) [src-tauri/src/main.rs:92-160]().

**Trusted Window Pattern:**
Desktop IPC commands are restricted to a set of `TRUSTED_WINDOWS` ("main", "settings", "live-channels") to prevent unauthorized access from dynamic frames [src-tauri/src/main.rs:33]().

Title: "Desktop Security and Secrets Flow"
```mermaid
graph TB
    subgraph "Rust Backend (main.rs)"
        IPC["IPC Commands<br/>(get_secret, set_secret)"]
        SecretsCache["SecretsCache<br/>(In-Memory HashMap)"]
        KeyringLib["keyring crate<br/>(OS Keychain Wrapper)"]
    end
    
    subgraph "OS Keychain"
        macOS["macOS Keychain"]
        Windows["Windows Credential Manager"]
        Linux["Secret Service API"]
    end
    
    subgraph "Sidecar (local-api-server.mjs)"
        EnvVars["process.env<br/>(Populated from IPC)"]
        Handler["Handler Code<br/>(Reads process.env)"]
    end
    
    Frontend["Frontend Code"] -->|"invokeTauri('get_secret', 'FINNHUB_API_KEY')"| IPC
    IPC --> SecretsCache
    SecretsCache -.->|"On startup: load vault"| KeyringLib
    KeyringLib --> macOS
    KeyringLib --> Windows
    KeyringLib --> Linux
    
    Frontend -->|"fetch('/api/market/...')"| Handler
    Handler -->|"Read process.env.FINNHUB_API_KEY"| EnvVars
    EnvVars -.->|"Injected at sidecar launch"| IPC
```

Sources: [src-tauri/src/main.rs:33-160](), [src-tauri/Cargo.toml:15]()

---

## Sidecar Architecture

The desktop sidecar is a Node.js HTTP server (`local-api-server.mjs`) bundled with the Tauri app [src-tauri/tauri.conf.json:56]().

### SSRF Protection
The sidecar includes explicit protection against Server-Side Request Forgery (SSRF) by validating URLs and resolving addresses to ensure they do not point to private network ranges unless explicitly allowed [src-tauri/sidecar/local-api-server.mjs:183-193]().

### Concurrency and Rate Limiting
The sidecar implements a global concurrency limiter (`MAX_CONCURRENT_UPSTREAM = 6`) and a specific rate gate for Yahoo Finance (`sidecarYahooGate`) to prevent IP blocking [src-tauri/sidecar/local-api-server.mjs:85-114]().

### Lifecycle Management
Title: "Sidecar Process Lifecycle"
```mermaid
stateDiagram-v2
    [*] --> LaunchAttempt: "Tauri app startup"
    LaunchAttempt --> PortResolution: "Find available port (46123+)"
    PortResolution --> TokenGeneration: "Generate random token"
    TokenGeneration --> ProcessSpawn: "spawn('node', ['local-api-server.mjs'])"
    ProcessSpawn --> Ready: "Sidecar listening"
    Ready --> Serving: "Frontend resolves port via IPC"
    Serving --> Shutdown: "Tauri app quit event"
    Shutdown --> [*]
```

Sources: [src-tauri/sidecar/local-api-server.mjs:85-193](), [src-tauri/src/main.rs:68-88](), [src/services/runtime.ts:36-55]()

---

## Deployment Matrix

| Aspect | Web (Vercel) | Desktop (Tauri) |
| :--- | :--- | :--- |
| **API Layer** | Vercel Edge Functions | Local Node.js Sidecar |
| **Secrets** | Edge Environment Variables | OS Keychain (`keyring`) |
| **Updates** | Immediate Deployment | App Update Mechanism |
| **Variants** | Hostname Detection | Build-time Flag (`VITE_VARIANT`) |
| **Local Port** | N/A | Dynamic (default 46123) |
| **CSP** | Vercel-enforced | Tauri-enforced (`tauri.conf.json`) |

Sources: [src/services/runtime.ts:153](), [src-tauri/src/main.rs:25](), [src-tauri/tauri.conf.json:32](), [package.json:59-65]()

---

# Page: Caching & Resilience

# Caching & Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)

</details>



This page provides an overview of the multi-tier caching strategy, circuit breaker patterns, and resilience mechanisms that keep the system operational under degraded conditions. The system continuously polls 50+ external data sources and employs layered defenses to handle failures gracefully without visible degradation.

---

## Overview

Four complementary resilience mechanisms work together to ensure data availability:

| Mechanism | Primary Implementation | Purpose |
|---|---|---|
| Multi-tier caching | Upstash Redis + IndexedDB + in-memory | Serve stale data during upstream outages |
| Circuit breakers | `createCircuitBreaker` [src/utils/circuit-breaker.ts:13]() | Stop retrying broken endpoints; auto-recover after cooldown |
| Railway relay fallback | [scripts/ais-relay.cjs:1-120]() | Route around blocked IPs; provide alternative data paths |
| Data freshness monitoring | [api/health.js:15-144]() | Detect and surface when data is too stale to trust |

---

## Multi-Tier Caching Strategy

The system employs five caching tiers with distinct scopes and eviction policies.

**Resilience Architecture — Request Path with Fallback Layers**

```mermaid
flowchart TD
    Client["DataLoaderManager\nsrc/app/data-loader.ts"]
    
    subgraph "Circuit Breaker Layer"
        CB["CircuitBreaker Instance\nstate: closed | open | half-open\nfailures counter\ncooldownUntil timestamp"]
    end
    
    subgraph "Cache Tiers (fastest → slowest)"
        MEM["In-Memory Cache\nhydrationCache Map\nsrc/services/bootstrap.ts"]
        IDB["IndexedDB / PersistentCache\nsrc/services/persistent-cache.ts\n24h stale ceiling"]
        REDIS["Upstash Redis (Edge)\napi/bootstrap.js\nFAST/SLOW tiers"]
        RAIL["Railway Relay\nscripts/ais-relay.cjs\nOREF/Telegram/AIS\nbackup for blocked IPs"]
    end
    
    subgraph "External Sources"
        EDGE["Vercel Edge Functions\napi/bootstrap.js\nRPC handlers"]
        RSS["RSS Feeds\nscripts/ais-relay.cjs\nRSS_ALLOWED_DOMAINS"]
        AIS["AISStream WebSocket\nUPSTREAM_QUEUE_HARD_CAP"]
    end
    
    subgraph "Monitoring"
        HEALTH["Health API\napi/health.js\nBOOTSTRAP_KEYS monitoring"]
        SH["Seed Health\napi/seed-health.js\nSEED_DOMAINS interval tracking"]
    end
    
    Client -->|"execute()"| CB
    CB -->|"state=open"| MEM
    MEM -->|"miss"| IDB
    CB -->|"state=closed"| EDGE
    EDGE -->|"timeout/error"| CB
    CB -->|"failures >= max"| IDB
    IDB -->|"cache miss"| EDGE
    EDGE -->|"success"| REDIS
    RAIL --> RSS
    RAIL --> AIS
    REDIS --> HEALTH
    RAIL --> HEALTH
```

**Key Caching Mechanisms:**
- **Bootstrap Hydration** [api/bootstrap.js:37-42](): On startup, the client fetches data categorized into `FAST_KEYS` and `SLOW_KEYS` from the Edge.
- **On-Demand Hydration** [src/services/bootstrap.ts:91-116](): Keys not in tiers are fetched individually via `?keys=<name>&public=1` to leverage CDN caching without loading the full tier.
- **Persistent Cache** [src/services/bootstrap.ts:158-167](): A unified interface that hydrates the in-memory cache from persistent storage (`IndexedDB` on web or native filesystem on desktop).
- **Edge Cache Tiers** [api/bootstrap.js:47-54](): Vercel Edge Functions use `TIER_CACHE` for browsers and `TIER_CDN_CACHE` for Vercel's CDN, with tiers ranging from `fast` (600s s-maxage) to `slow` (7200s s-maxage).

For details, see [Multi-Tier Caching Strategy](#11.1).

Sources: [api/bootstrap.js:37-54](), [src/services/bootstrap.ts:91-116](), [src/services/bootstrap.ts:158-167]()

---

## Circuit Breaker Pattern

The `createCircuitBreaker` utility is used extensively in data services like Economic [src/services/economic/index.ts:33-82]() and Market [src/services/market/index.ts:31-38]() to prevent the system from repeatedly hammering broken endpoints.

**Circuit Breaker State Machine**

```mermaid
stateDiagram-v2
    [*] --> closed
    
    closed --> open : "failures >= maxFailures\n(Default: 2)"
    
    open --> half_open : "now >= cooldownUntil\n(Default: 5 min)"
    
    half_open --> closed : "Request succeeds\nreset failures=0"
    half_open --> open : "Request fails\nincrement failures\nreset cooldown"
    
    closed --> closed : "Success: reset failures\nFailure: increment failures"
    
    note right of open
        Bypass upstream call.
        Return:
        1. In-memory LRU cache
        2. Hydrate from IndexedDB
        3. Empty Fallback
    end note
```

**Implementation Details:**
- **Persistence:** Breakers like `fredBatchBreaker` opt-in to `persistCache: true` [src/services/economic/index.ts:60](), which saves successful results to `PersistentCache`.
- **Custom TTLs:** Different breakers define specific `cacheTtlMs`, such as 15 minutes for FRED [src/services/economic/index.ts:60]() versus 4 hours for EU Gas Storage [src/services/economic/index.ts:66]().
- **Stale-on-Error Fallback:** When a request fails, the system returns the last good cached value while the circuit remains open.

For details, see [Circuit Breakers & Error Handling](#11.2).

Sources: [src/services/economic/index.ts:33-82](), [src/utils/circuit-breaker.ts:13]()

---

## Resilience Patterns

Beyond circuit breakers and caching, the system employs several specialized resilience patterns:

### Backpressure Control (AIS Relay)
The Railway AIS relay manages upstream data flow with three thresholds [scripts/ais-relay.cjs:65-76]():
- `UPSTREAM_QUEUE_HIGH_WATER` (4000): Signal to pause upstream.
- `UPSTREAM_QUEUE_LOW_WATER` (1000): Signal to resume.
- `UPSTREAM_QUEUE_HARD_CAP` (8000): Absolute limit before dropping messages.

### Request Coalescing
The `ensureHydrated` function [src/services/bootstrap.ts:75-116]() uses an `onDemandInflight` Map to coalesce multiple concurrent requests for the same key into a single upstream fetch, preventing redundant network calls.

### Desktop Sidecar Fallback
In Tauri desktop mode, the system can route cache requests to a local sidecar [src/services/runtime.ts:106](), providing a bridge between the web runtime and native storage.

Sources: [scripts/ais-relay.cjs:65-76](), [src/services/bootstrap.ts:75-116]()

---

## Data Freshness Monitoring

The system monitors data freshness via the `health.js` and `seed-health.js` endpoints, tracking the last successful update of critical keys.

**Reliability Stack — Code Entity Map**

```mermaid
flowchart TD
    EXT["External APIs\nAIS / OpenSky / Market / Conflict\n...50+ sources"]

    subgraph "Resilience Logic"
        CB["CircuitBreaker\nsrc/utils/circuit-breaker.ts\nexecute() / persistCache"]
        REDIS["Redis Helpers\napi/_upstash-json.js\nredisPipeline()"]
    end

    subgraph "Cache Layers"
        MEM["In-Memory Map\nsrc/services/bootstrap.ts\nhydrationCache"]
        IDB["PersistentCache\nsrc/services/persistent-cache.ts"]
        R_DATA["Upstash Redis\napi/bootstrap.js\nBOOTSTRAP_KEYS"]
    end

    subgraph "Observability"
        HEALTH["Health API\napi/health.js\nBOOTSTRAP_KEYS / compact=1"]
        SH["Seed Health\napi/seed-health.js\nSEED_DOMAINS / intervalMin"]
    end

    EXT -->|"wrapped calls"| CB
    CB -->|"fetch"| REDIS
    CB -->|"persist"| IDB
    REDIS -->|"GET/SET"| R_DATA
    R_DATA -->|"monitoring"| HEALTH
    R_DATA -->|"interval tracking"| SH
```

**Freshness Monitoring:**
- **Health Registry:** `api/health.js` maintains a registry of `BOOTSTRAP_KEYS` [api/health.js:71-144]() to track the global state of the data pipeline.
- **Seeding Health:** `api/seed-health.js` tracks the health of cron-based seeders using `SEED_DOMAINS` and `intervalMin` [api/seed-health.js:19-86]().
- **Compact Snapshots:** To reduce egress, `health.js` provides a `compact=1` parameter that returns only problem entries and summary status [api/health.js:28-43]().

For details, see [Data Freshness Monitoring](#11.3).

Sources: [api/health.js:71-144](), [api/seed-health.js:19-86]()

---

## State Persistence & Recovery

Persistence ensures that the dashboard remains functional across page reloads and browser restarts.

| Data Type | Storage Implementation | Managed by |
|---|---|---|
| Large Data Blobs | `IndexedDB` / `PersistentCache` | [src/services/persistent-cache.ts]() |
| Circuit Breaker State | In-Memory / `PersistentCache` | [src/services/economic/index.ts:33-82]() |
| Story Tracking | Redis Hashes/Sets | [server/_shared/cache-keys.ts:13-32]() |
| Simulation Artifacts | Redis Pointers | [server/_shared/cache-keys.ts:65-67]() |

**Persistence Keys:**
- **Story Tracking:** Uses `STORY_TRACK_KEY_PREFIX` [server/_shared/cache-keys.ts:13]() with a 7-day TTL [server/_shared/cache-keys.ts:57]().
- **Risk Scores:** Cached with `CII_RISK_SCORE_CACHE_KEYS` [server/_shared/cache-keys.ts:73-77]() to ensure cross-session stability of country instability scores.

For details, see [State Persistence & Recovery](#11.4).

Sources: [server/_shared/cache-keys.ts:13-77](), [src/services/persistent-cache.ts]()

---

# Page: Multi-Tier Caching Strategy

# Multi-Tier Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [server/_shared/redis.ts](server/_shared/redis.ts)
- [server/worldmonitor/economic/v1/get-fred-series-batch.ts](server/worldmonitor/economic/v1/get-fred-series-batch.ts)
- [server/worldmonitor/intelligence/v1/_country-brief-context.ts](server/worldmonitor/intelligence/v1/_country-brief-context.ts)
- [server/worldmonitor/intelligence/v1/_shared.ts](server/worldmonitor/intelligence/v1/_shared.ts)
- [server/worldmonitor/intelligence/v1/classify-event.ts](server/worldmonitor/intelligence/v1/classify-event.ts)
- [server/worldmonitor/intelligence/v1/deduct-situation.ts](server/worldmonitor/intelligence/v1/deduct-situation.ts)
- [server/worldmonitor/intelligence/v1/deduction-prompt.ts](server/worldmonitor/intelligence/v1/deduction-prompt.ts)
- [server/worldmonitor/intelligence/v1/get-country-intel-brief.ts](server/worldmonitor/intelligence/v1/get-country-intel-brief.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/config/countries.ts](src/config/countries.ts)
- [src/config/ports.ts](src/config/ports.ts)
- [src/config/tech-geo.ts](src/config/tech-geo.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/positive-classifier.ts](src/services/positive-classifier.ts)
- [src/utils/news-context.ts](src/utils/news-context.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/country-intel-brief-cache-key.test.mjs](tests/country-intel-brief-cache-key.test.mjs)
- [tests/deduct-situation-edge-budget.test.mjs](tests/deduct-situation-edge-budget.test.mjs)
- [tests/deduction-prompt.test.mjs](tests/deduction-prompt.test.mjs)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/fred-series-batch.test.mts](tests/fred-series-batch.test.mts)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/news-digest-timeout-budget.test.mts](tests/news-digest-timeout-budget.test.mts)
- [tests/redis-caching.test.mjs](tests/redis-caching.test.mjs)

</details>



## Purpose and Scope

This document describes the multi-tier caching architecture used throughout World Monitor to optimize performance, reduce external API calls, and enable graceful degradation. The system implements a **3-tier caching strategy**: in-memory (Tier 1) → Redis (Tier 2) → upstream APIs (Tier 3). 

Key features include **bootstrap hydration** for sub-second first renders, **IndexedDB persistence** for circuit breaker state, and **localStorage fallbacks** for user-specific metadata. This architecture ensures the dashboard remains functional during upstream outages by serving stale data from lower tiers. [api/bootstrap.js:142-152](), [src/app/data-loader.ts:103-109](), [api/health.js:15-31]().

---

## Multi-Tier Caching Architecture

The caching strategy is designed to minimize latency and API costs while maintaining data freshness through intelligent invalidation and fallback chains.

### Caching Layers Overview

**3-Tier Caching Strategy Diagram**

```mermaid
graph TB
    subgraph "Client Space (Browser/Desktop)"
        APP["DataLoaderManager<br/>src/app/data-loader.ts"]
        
        subgraph "Tier 1: In-Memory"
            HYD_MAP["hydrationCache (Map)<br/>src/services/bootstrap.ts"]
            ON_DEMAND["onDemandInflight (Map)<br/>Request Coalescing"]
        end
        
        subgraph "Tier 0: Persistent Client"
            IDB["IndexedDB / PersistentCache<br/>src/services/persistent-cache.ts"]
        end
    end
    
    subgraph "Edge Space (Vercel/Railway)"
        BOOT_EP["api/bootstrap.js<br/>Edge Function"]
        HEALTH_EP["api/health.js<br/>Health Snapshot"]
    end
    
    subgraph "Tier 2: Shared Cache (Upstash Redis)"
        REDIS_PIPE["redisPipeline<br/>api/_upstash-json.js"]
        REDIS_ENV["unwrapEnvelope<br/>api/_seed-envelope.js"]
    end
    
    subgraph "Tier 3: Upstream"
        UPSTREAM["Upstream RPCs / APIs<br/>server/worldmonitor/"]
    end
    
    APP --> ON_DEMAND
    ON_DEMAND --> HYD_MAP
    
    BOOT_EP --> REDIS_PIPE
    REDIS_PIPE --> REDIS_ENV
    
    HYD_MAP -.-> IDB
    UPSTREAM --> REDIS_PIPE
```

**Cache Tier Characteristics:**

| Tier | Scope | Implementation | Key Functions |
|------|-------|----------------|---------------|
| **Tier 1: In-Memory** | Per-session | `Map<string, unknown>` | `getHydratedData` [src/services/bootstrap.ts:67-71]() |
| **Tier 2: Redis** | Cross-user | Upstash REST API | `getCachedJsonBatch` [server/_shared/redis.ts:186-210]() |
| **Tier 3: Upstream** | Source of Truth | RPC Handlers / Seeders | `cachedFetchJson` [server/_shared/redis.ts:186-210]() |
| **Persistent** | Per-user | IndexedDB / Sidecar | `getPersistentCache` [src/services/persistent-cache.ts:1-2]() |

**Sources:** [server/_shared/redis.ts:64-97](), [src/services/bootstrap.ts:12-14](), [api/bootstrap.js:47-54]().

---

## Bootstrap Hydration

Bootstrap hydration pre-fetches over 130 critical data points in single Redis pipeline calls during application initialization. This avoids sequential network roundtrips for every panel. [api/health.js:71-139](), [api/bootstrap.js:37-42]().

### Hydration Sequence

1.  **Client Init**: `fetchTier` is called for `fast` and `slow` tiers. [src/services/bootstrap.ts:177-181]().
2.  **Edge Fetch**: The `/api/bootstrap` endpoint executes a `redisPipeline` to retrieve multiple keys (e.g., `marketQuotes`, `riskScores`) in one roundtrip. [api/bootstrap.js:20-21](), [api/bootstrap.js:142-152]().
3.  **R2 Shadowing**: Production requests are shadowed to Cloudflare R2 to measure latency improvements for future migration. [api/bootstrap.js:112-132]().
4.  **Client Hydration**: Data is stored in `hydrationCache`. Subsequent service calls use `getHydratedData(key)` before making network requests. [src/services/bootstrap.ts:67-71]().
5.  **Persistence**: The hydrated data is mirrored to `PersistentCache` to enable offline starts. [src/services/bootstrap.ts:154-167]().

**Sources:** [api/bootstrap.js:159-170](), [api/health.js:71-139](), [src/services/bootstrap.ts:145-152]().

---

## Data Freshness & Health Monitoring

The system uses a dedicated `health.js` endpoint to monitor the staleness of cached data in Tier 2 (Redis). [api/health.js:1-13]().

### Staleness Tracking
Each data domain (e.g., `wildfire:fires`, `military:flights`) has a `seed-meta` key in Redis that stores the last successful update timestamp. [api/seed-health.js:19-85]().
*   **Compact Verdicts**: The health endpoint stores a compact snapshot (~1KB) in Redis to serve 100k+ browser polls daily without hitting the full 20KB check map. [api/health.js:28-43]().
*   **Cascade Groups**: If a "live" key is missing, the system automatically falls back to a "stale" or "backup" key defined in `CASCADE_GROUPS`. [api/health.js:188-210]().

**Sources:** [api/health.js:47-54](), [api/seed-health.js:19-30](), [server/_shared/redis.ts:109-115]().

---

## AIS Relay & Maritime Caching

The `ais-relay.cjs` server manages real-time maritime data with its own internal caching and backpressure logic. [scripts/ais-relay.cjs:1-16]().

*   **Upstream Queue**: Implements a high/low water mark system (`UPSTREAM_QUEUE_HIGH_WATER`) to manage incoming AIS messages. [scripts/ais-relay.cjs:66-76]().
*   **Vessel History**: Caps vessel history to `MAX_VESSEL_HISTORY` to prevent memory exhaustion in the long-running relay process. [scripts/ais-relay.cjs:83-83]().
*   **Density Mapping**: Aggregates vessel positions into a density grid for the client-side heatmap, cached in-memory. [scripts/ais-relay.cjs:84-84]().

**Sources:** [scripts/ais-relay.cjs:65-88](), [scripts/ais-relay.cjs:118-125]().

---

## Implementation by Service

### Economic Data (FRED)
The `getFredSeriesBatch` RPC uses `getCachedJsonBatch` to fetch multiple economic indicators (e.g., `FEDFUNDS`, `CPIAUCSL`) in a single Redis call. [server/worldmonitor/economic/v1/get-fred-series-batch.ts:13-15](). It enforces an `ALLOWED_SERIES` allowlist to prevent cache pollution. [server/worldmonitor/economic/v1/get-fred-series-batch.ts:17-25]().

### News Digest & Story Tracking
Stories are tracked using a SHA-256 hash of the normalized title. Caching involves three Redis keys:
1.  `story:track:v1:${titleHash}`: Metadata hash (firstSeen, severity, etc.). [server/_shared/cache-keys.ts:13-13]().
2.  `story:sources:v1:${titleHash}`: Set of feed IDs mentioning the story. [server/_shared/cache-keys.ts:15-15]().
3.  `story:peak:v1:${titleHash}`: ZSet tracking the highest importance score. [server/_shared/cache-keys.ts:17-17]().

**Sources:** [server/worldmonitor/economic/v1/get-fred-series-batch.ts:38-40](), [server/_shared/cache-keys.ts:44-58]().

---

## Data Flow & Entities

**Entity Association Diagram**

```mermaid
classDiagram
    class DataLoaderManager {
        +loadAllData()
        +ensureHydrated(key)
    }
    class RedisShared {
        +getCachedJson(key)
        +getCachedJsonBatch(keys)
        +getRawJson(key)
    }
    class BootstrapService {
        +fetchTier(tier)
        +getHydratedData(key)
    }
    class HealthService {
        +checkBootstrapKeys()
        +getHealthVerdict()
    }

    DataLoaderManager ..> BootstrapService : uses for Tier 1
    BootstrapService ..> RedisShared : uses for Tier 2
    HealthService ..> RedisShared : monitors Tier 2
    DataLoaderManager ..> RedisShared : fallback for on-demand
```

**Sources:** [src/app/data-loader.ts:91-101](), [src/services/bootstrap.ts:91-116](), [server/_shared/redis.ts:122-140](), [api/health.js:18-27]().

---

# Page: Circuit Breakers & Error Handling

# Circuit Breakers & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-auth.test.mjs](api/bootstrap-auth.test.mjs)
- [api/bootstrap.js](api/bootstrap.js)
- [api/health.js](api/health.js)
- [api/mcp/registry/cache-tools.ts](api/mcp/registry/cache-tools.ts)
- [api/seed-health.js](api/seed-health.js)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto](proto/worldmonitor/forecast/v1/get_forecast_scorecard.proto)
- [scripts/ais-relay.cjs](scripts/ais-relay.cjs)
- [server/_shared/cache-keys.ts](server/_shared/cache-keys.ts)
- [src/app/data-loader.ts](src/app/data-loader.ts)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/services/bootstrap.ts](src/services/bootstrap.ts)
- [src/services/cyber/index.ts](src/services/cyber/index.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/bootstrap.test.mjs](tests/bootstrap.test.mjs)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/embed-public-data-auth.test.mts](tests/embed-public-data-auth.test.mts)
- [tests/forecast-health-registration.test.mjs](tests/forecast-health-registration.test.mjs)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/mcp-bootstrap-parity.test.mjs](tests/mcp-bootstrap-parity.test.mjs)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)

</details>



## Purpose and Scope

This document describes the circuit breaker pattern implementation and error handling strategies used throughout the World Monitor application to ensure resilience and availability during upstream failures. The system implements multiple circuit breakers to protect against cascading failures when fetching data from external APIs and internal services. 

The architecture emphasizes a "stale-on-error" approach where the system prefers serving cached data—even if significantly aged—over displaying empty states or error messages.

## Circuit Breaker Implementation

The system implements circuit breakers using a standardized utility that tracks failure rates and manages transitions between `Closed`, `Open`, and `Half-Open` states.

### Circuit Breaker State Machine

```mermaid
stateDiagram-v2
    [*] --> "Closed"
    "Closed" --> "Open": "failures >= maxFailures"
    "Open" --> "HalfOpen": "cooldownMs elapsed"
    "HalfOpen" --> "Closed": "request succeeds"
    "HalfOpen" --> "Open": "request fails"
    
    note right of "Closed"
        "Normal operation"
        "All requests pass through"
    end note
    
    note right of "Open"
        "Failure threshold exceeded"
        "Serve cached/fallback data"
        "Do not attempt upstream requests"
    end note
    
    note right of "HalfOpen"
        "Test recovery"
        "Allow single probe request"
    end note
```

**Sources**: [src/utils/circuit-breaker.ts:54-102](), [src/utils/circuit-breaker.ts:145-183]()

### Core Configuration (CircuitBreakerOptions)

The `CircuitBreaker` class is configured via `CircuitBreakerOptions` [src/utils/circuit-breaker.ts:20-39]():

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `maxFailures` | 2 | Number of consecutive failures before opening the circuit [src/utils/circuit-breaker.ts:41]() |
| `cooldownMs` | 5 mins | Duration the breaker stays open before a probe request [src/utils/circuit-breaker.ts:42]() |
| `cacheTtlMs` | 10 mins | Time before in-memory data is considered stale [src/utils/circuit-breaker.ts:43]() |
| `persistCache` | false | Whether to mirror cache to IndexedDB/Tauri [src/utils/circuit-breaker.ts:28]() |
| `persistentStaleCeilingMs` | 24 hours | Absolute age limit for persistent data [src/utils/circuit-breaker.ts:44]() |

**Sources**: [src/utils/circuit-breaker.ts:41-47](), [src/utils/circuit-breaker.ts:70-82]()

## Data Flow & Resilience Patterns

The application uses a multi-layered data recovery strategy, bridging the frontend services to persistent storage and remote RPCs.

### Request Execution Logic

When `breaker.execute()` is called, the system follows a prioritized resolution path:

```mermaid
flowchart TD
    Start["breaker.execute(fetchFn)"] --> CheckMem["Check In-Memory Cache"]
    CheckMem -->|Fresh| ReturnMem["Return Data"]
    CheckMem -->|Stale/Miss| CheckPersist["Hydrate from Persistent Storage"]
    
    CheckPersist -->|Hit| ReturnStale["Return Stale Data + Background Refresh"]
    CheckPersist -->|Miss| CheckBreaker{"Breaker Open?"}
    
    CheckBreaker -->|Yes| ReturnFallback["Return fallbackValue"]
    CheckBreaker -->|No| ExecFetch["Execute fetchFn()"]
    
    ExecFetch -->|Success| UpdateCache["Update Mem + Persist<br/>Reset Failures<br/>state = 'Closed'"]
    ExecFetch -->|Failure| IncFail["failures++"]
    
    IncFail --> Threshold{"failures >= maxFailures?"}
    Threshold -->|Yes| OpenState["state = 'Open'<br/>cooldownUntil = now + cooldownMs"]
    Threshold -->|No| ReturnFallback
    
    UpdateCache --> ReturnMem
    OpenState --> ReturnFallback
```

**Sources**: [src/utils/circuit-breaker.ts:208-285](), [src/utils/circuit-breaker.ts:290-335]()

### Service Integration Examples

Circuit breakers are instantiated globally for specific domain services. Modern services use granular keying (e.g., by symbol or indicator code) to prevent "cascading silence" where one failing instrument trips the breaker for all others [tests/tech-readiness-circuit-breakers.test.mjs:1-20]().

| Service | Instance/Factory | TTL | Persistence |
|---------|------------------|-----|-------------|
| `Market Quotes` | `stockBreaker` | 5m | Yes [src/services/market/index.ts:31]() |
| `Commodity Quotes` | `commodityBreaker` | 5m | Yes [src/services/market/index.ts:32]() |
| `World Bank Data` | `getWbBreaker(indicatorCode)` | 30m | Yes [src/services/economic/index.ts:33-47]() |
| `EU Gas Storage` | `euGasBreaker` | 4h | Yes [src/services/economic/index.ts:66]() |
| `FRED Batch` | `fredBatchBreaker` | 15m | Yes [src/services/economic/index.ts:60]() |

**Sources**: [src/services/market/index.ts:30-38](), [src/services/economic/index.ts:33-82](), [tests/tech-readiness-circuit-breakers.test.mjs:166-178]()

## Persistent Storage & Fallbacks

The `PersistentCache` service abstracts the underlying storage mechanism based on the runtime environment (Web vs Desktop).

### Storage Tiering

1.  **Tauri Backend (Desktop)**: Uses native Rust commands `read_cache_entry` and `write_cache_entry` for filesystem persistence [src/services/persistent-cache.ts:121-150]().
2.  **IndexedDB (Web)**: The primary browser storage, using the `worldmonitor_persistent_cache` database [src/services/persistent-cache.ts:12-14]().
3.  **localStorage (Fallback)**: Used if IndexedDB is unavailable or quota is exceeded [src/services/persistent-cache.ts:138-170]().

**Sources**: [src/services/persistent-cache.ts:118-174](), [src/services/persistent-cache.ts:23-49]()

## Health Monitoring & Staleness

The system provides a unified health endpoint at `/api/health` that tracks the status of various data domains and their underlying Redis keys.

### Health Verdict System

The `api/health.js` function calculates a system-wide health verdict by checking the age of "bootstrap keys" and "seed meta" keys.

- **BOOTSTRAP_KEYS**: A registry of ~70 critical Redis keys used for application hydration [api/health.js:71-140]().
- **Cascade Groups**: Logic that defines primary and fallback keys (e.g., `theaterPosture` maps to `theater-posture:sebuf:v1` with a fallback to `theater-posture:sebuf:stale:v1`) [api/health.js:451-468]().
- **Staleness Thresholds**: Defined in `SEED_META`, specifying `maxStaleMin` for different data domains [api/health.js:197-280]().

**Sources**: [api/health.js:71-140](), [api/health.js:197-280](), [api/health.js:451-468]()

### Digest Breaker & Failure Tracking

For news delivery, the system tracks story persistence and digest accumulation.

- **STORY_TTL**: 7 days for sustained multi-day stories [server/_shared/cache-keys.ts:57]().
- **DIGEST_ACCUMULATOR_TTL**: 48 hours for lookback window [server/_shared/cache-keys.ts:58]().
- **Failure Tracking**: The `DataLoaderManager` uses `getCircuitBreakerCooldownInfo` to determine if a specific source is currently blocked and provides UI feedback [src/app/data-loader.ts:103](), [src/app/data-loader.ts:1225-1235]().

**Sources**: [server/_shared/cache-keys.ts:57-58](), [src/app/data-loader.ts:1225-1235]()

## Rate Limiting & API Security

The system enforces error handling for rate limits at both the global and per-endpoint levels using Upstash Redis.

### Server-Side Rate Limiting

The relay server and edge functions implement rate limiting to protect upstream providers (OpenSky, AISStream, RSS).

- **Relay Rate Limits**: Configurable via environment variables like `RELAY_RATE_LIMIT_MAX` (default 1200/min) [scripts/ais-relay.cjs:101-103]().
- **Domain Specific Limits**: `RELAY_OPENSKY_RATE_LIMIT_MAX` (600) and `RELAY_RSS_RATE_LIMIT_MAX` (300) [scripts/ais-relay.cjs:104-107]().

**Sources**: [scripts/ais-relay.cjs:101-107](), [api/bootstrap.js:15-19]()

## UI Error Feedback

Components like the `EconomicPanel` and `MarketPanel` handle data unavailability gracefully using the circuit breaker state.

- **EconomicPanel**: Monitors the `fredState`. If an error occurs, it displays a retry UI with the specific error message [src/components/EconomicPanel.ts:145-146](), [src/components/EconomicPanel.ts:172-175]().
- **MarketPanel**: Displays "Retrying" states if data is empty or rate-limited [src/components/MarketPanel.ts:16-20]().
- **Economic Stress Alerts**: A specialized error handler that notifies the user if the composite stress index reaches critical levels (>= 85) [src/components/EconomicPanel.ts:33-47]().

**Sources**: [src/components/EconomicPanel.ts:33-47](), [src/components/EconomicPanel.ts:172-175](), [src/components/MarketPanel.ts:16-20]()

---

# Page: Data Freshness Monitoring

# Data Freshness Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/bootstrap-cors.test.mjs](api/bootstrap-cors.test.mjs)
- [api/health-cors.test.mjs](api/health-cors.test.mjs)
- [docs/openapi/CommerceService.openapi.yaml](docs/openapi/CommerceService.openapi.yaml)
- [docs/pricing.mdx](docs/pricing.mdx)
- [docs/zh/health-endpoints.mdx](docs/zh/health-endpoints.mdx)
- [public/pricing.md](public/pricing.md)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/health-freshness.ts](src/services/health-freshness.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/data-freshness-health.test.mts](tests/data-freshness-health.test.mts)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/global-tender-health.test.mjs](tests/global-tender-health.test.mjs)
- [tests/health-compact-cdn-cache.test.mjs](tests/health-compact-cdn-cache.test.mjs)
- [tests/health-history-endpoint.test.mjs](tests/health-history-endpoint.test.mjs)
- [tests/health-redis-down-status.test.mjs](tests/health-redis-down-status.test.mjs)
- [tests/pricing-docs-drift.test.mjs](tests/pricing-docs-drift.test.mjs)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)

</details>



This page documents how the application tracks the age and availability of each external data source, and how that information is surfaced in the UI. It covers the `dataFreshness` service (`DataFreshnessTracker` singleton), the `LAYER_TO_SOURCE` mapping that connects map layers to their data sources, staleness thresholds, and UI indicators in both the map and status panels.

For the broader reliability infrastructure this fits into — caching layers and circuit breakers — see pages [11.1]() and [11.2](). For the health monitoring API endpoint, see [9.4]().

---

## Overview

The system ingests data from 50+ external sources with varying update frequencies. The `dataFreshness` service maintains a timestamped record for each source and derives an `overallStatus` that downstream consumers (like the Strategic Risk Panel) use to gate intelligence displays. [src/services/data-freshness.ts:1-5]()

**Architecture diagram: Data freshness tracking and layer mapping**

```mermaid
flowchart TD
    subgraph "Backend Monitoring"
        HEALTH["/api/health?compact=1"]
    end

    subgraph "src/services/data-freshness.ts"
        DFT["DataFreshnessTracker"]
        REC["recordUpdate(sourceId, itemCount)"]
        RSH["recordSeedHealth(updates)"]
        SUM["getSummary()"]
    end

    subgraph "Logic & UI"
        SRP["StrategicRiskPanel"]
        IP["InsightsPanel"]
        UI["StatusPanel / Data Badges"]
    end

    HEALTH -->|"SeedHealthUpdate[]"| RSH
    RSH --> DFT
    REC --> DFT
    DFT --> SUM
    
    SUM --> SRP
    SUM --> IP
    DFT -->|"Freshness State"| UI
```

Sources: [src/services/data-freshness.ts:156-158](), [src/services/health-freshness.ts:30-35](), [src/components/StrategicRiskPanel.ts:98-101]()

---

## DataSourceId Registry

Every external data source is assigned a string literal ID in the `DataSourceId` union type. [src/services/data-freshness.ts:9-11]()

| `DataSourceId` | Display Name | Required for Risk | Associated Panel |
|---|---|---|---|
| `gdelt` | News Intelligence | **Yes** | intel |
| `rss` | Live News Feeds | **Yes** | live-news |
| `acled` | Protests & Conflicts | No | protests |
| `opensky` | Military Flights | No | military |
| `ais` | Vessel Tracking | No | shipping |
| `usgs` | Earthquakes | No | natural |
| `radiation` | Radiation Watch | No | radiation-watch |
| `sanctions_pressure` | Sanctions Pressure | No | sanctions-pressure |

Sources: [src/services/data-freshness.ts:83-119]()

The `requiredForRisk` flag controls the `overallStatus`. Only `gdelt` and `rss` form the `CORE_SOURCES` that must be active for the system to report `'sufficient'` data coverage in the Strategic Risk view. [src/services/data-freshness.ts:81-83]()

---

## FreshnessStatus State Machine

Each source is in exactly one of six states. The state is derived on every read by `calculateStatus()`. [src/services/data-freshness.ts:13-14]()

**State machine: FreshnessStatus transitions**

```mermaid
stateDiagram-v2
    [*] --> no_data : "Initialization"
    no_data --> fresh : "recordUpdate() < 15m"
    fresh --> stale : "age >= 15m"
    stale --> very_stale : "age >= 2h"
    very_stale --> no_data : "age >= 6h"
    fresh --> error : "recordError() or SEED_ERROR"
    error --> fresh : "recordUpdate()"
```

Sources: [src/services/data-freshness.ts:72-76](), [src/services/data-freshness.ts:241-270]()

### Thresholds
- **FRESH_THRESHOLD**: 15 minutes [src/services/data-freshness.ts:73]()
- **STALE_THRESHOLD**: 2 hours [src/services/data-freshness.ts:74]()
- **VERY_STALE_THRESHOLD**: 6 hours [src/services/data-freshness.ts:75]()

---

## Server-Side Health Integration

The frontend periodically polls the `/api/health?compact=1` endpoint via `refreshDataFreshnessFromHealth`. [src/services/health-freshness.ts:30-35]() This allows the client to detect "silent failures" where the backend scraper has stopped, even if the frontend cache still has old data.

### Health Status Ranking
When multiple health checks map to a single frontend source, the tracker uses `statusRank` to pick the most severe status. [src/services/health-freshness.ts:49-50]()

| Rank | Health Status | Freshness Mapping |
|---|---|---|
| 5 | `SEED_ERROR`, `REDIS_DOWN` | `error` |
| 4 | `EMPTY`, `EMPTY_DATA` | `no_data` |
| 3 | `STALE_SEED`, `COVERAGE_PARTIAL` | `stale` |
| 0 | `OK` | `fresh` |

Sources: [src/services/health-freshness.ts:49-75](), [tests/data-freshness-health.test.mts:83-85]()

---

## UI and Intelligence Integration

### Strategic Risk Panel
The `StrategicRiskPanel` subscribes to `dataFreshness` updates. [src/components/StrategicRiskPanel.ts:67-73]() It uses `dataFreshness.getSummary()` to display a "Data Badge" indicating source coverage (e.g., "32/32 Sources Active"). [src/components/StrategicRiskPanel.ts:161-167]()

### Insights Panel
The `InsightsPanel` displays a `cached` or `unavailable` badge based on the availability of server-side insights. [src/components/InsightsPanel.ts:144-145]() It uses the `lastUpdated` timestamp from the `BRIEF_CACHE_KEY` to ensure the "World Brief" is not stale. [src/components/InsightsPanel.ts:128-130]()

### Signal Aggregator
The `SignalAggregator` ingests various data streams (flights, vessels, outages) and correlates them by region. [src/services/signal-aggregator.ts:1-5]() It maintains a `WINDOW_MS` of 24 hours for signals, after which they are pruned to ensure only fresh data contributes to "Geographic Convergence" scores. [src/services/signal-aggregator.ts:110-111]()

Sources: [src/components/StrategicRiskPanel.ts:99-101](), [src/services/signal-aggregator.ts:159-180](), [src/services/focal-point-detector.ts:69-72]()

---

# Page: State Persistence & Recovery

# State Persistence & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [deploy/nginx/brotli-api-proxy.conf](deploy/nginx/brotli-api-proxy.conf)
- [e2e/circuit-breaker-persistence.spec.ts](e2e/circuit-breaker-persistence.spec.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [settings.html](settings.html)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/sidecar/local-api-server.mjs](src-tauri/sidecar/local-api-server.mjs)
- [src-tauri/sidecar/local-api-server.test.mjs](src-tauri/sidecar/local-api-server.test.mjs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/EconomicPanel.ts](src/components/EconomicPanel.ts)
- [src/components/MarketPanel.ts](src/components/MarketPanel.ts)
- [src/components/RuntimeConfigPanel.ts](src/components/RuntimeConfigPanel.ts)
- [src/components/TechReadinessPanel.ts](src/components/TechReadinessPanel.ts)
- [src/services/economic/index.ts](src/services/economic/index.ts)
- [src/services/market/index.ts](src/services/market/index.ts)
- [src/services/persistent-cache.ts](src/services/persistent-cache.ts)
- [src/services/runtime-config.ts](src/services/runtime-config.ts)
- [src/services/runtime.ts](src/services/runtime.ts)
- [src/services/storage.ts](src/services/storage.ts)
- [src/settings-main.ts](src/settings-main.ts)
- [src/styles/settings-window.css](src/styles/settings-window.css)
- [src/utils/circuit-breaker.ts](src/utils/circuit-breaker.ts)
- [src/utils/storage-quota.ts](src/utils/storage-quota.ts)
- [src/workers/vector-db.ts](src/workers/vector-db.ts)
- [tests/circuit-breaker-persistent-stale-ceiling.test.mts](tests/circuit-breaker-persistent-stale-ceiling.test.mts)
- [tests/docker-sidecar-auth-config.test.mjs](tests/docker-sidecar-auth-config.test.mjs)
- [tests/market-quote-cache-keying.test.mjs](tests/market-quote-cache-keying.test.mjs)
- [tests/market-service-symbol-casing.test.mjs](tests/market-service-symbol-casing.test.mjs)
- [tests/tech-readiness-circuit-breakers.test.mjs](tests/tech-readiness-circuit-breakers.test.mjs)

</details>



This page documents the application's state persistence mechanisms across web and desktop runtimes. It covers `localStorage` (user settings), `IndexedDB` (structured snapshots), and the desktop-specific `PersistentCache` (filesystem JSON cache). Recovery patterns ensure graceful degradation when storage quota is exceeded or cached data becomes stale.

For multi-tier caching of fetched intelligence data (in-memory → Redis → upstream), see **Multi-Tier Caching Strategy (11.1)**. For circuit breakers and stale-on-error fallback patterns, see **Circuit Breakers & Error Handling (11.2)**.

---

## AppContext: In-Memory Runtime State

`AppContext` is a plain object acting as the single shared state container. It is constructed once inside the `App` class constructor and passed by reference into every sub-manager. It is **not** serialized; it is rebuilt from `localStorage` and defaults on every page load.

**AppContext fields by category:**

| Category | Fields |
|---|---|
| Device / runtime | `isMobile`, `isDesktopApp`, `isDestroyed`, `isPlaybackMode`, `isIdle` |
| DOM anchors | `container`, `map`, `panels`, `newsPanels` |
| Persisted settings | `panelSettings`, `mapLayers`, `disabledSources`, `monitors` |
| In-flight data | `allNews`, `newsByCategory`, `latestMarkets`, `latestPredictions`, `latestClusters`, `intelligenceCache` |
| UI component refs | `signalModal`, `statusPanel`, `searchModal`, `findingsBadge`, `breakingBanner` |
| URL / navigation | `initialUrlState`, `resolvedLocation`, `currentTimeRange` |
| Panel layout | `PANEL_ORDER_KEY`, `PANEL_SPANS_KEY` |
| Ephemeral sets | `inFlight`, `seenGeoAlerts` |

Sources: [src/App.ts:233-284]()

---

## localStorage: Persistent Storage

### Utility Functions

All `localStorage` operations are abstracted to handle schema merging and quota errors.

**`loadFromStorage<T>(key, defaultValue): T`** [src/utils/index.ts:98-113]()
- Calls `localStorage.getItem(key)` and JSON-parses the result.
- Merges stored objects onto `defaultValue` using object spread: `{ ...defaultValue, ...parsed }`. This ensures new properties added to defaults are present even if an older stored value lacks them.

**`saveToStorage<T>(key, value): void`** [src/utils/index.ts:132-143]()
- Serializes `value` via `JSON.stringify`.
- If the `_storageQuotaExceeded` flag is `true`, the call is a no-op.
- On a `QuotaExceededError`, it calls `markStorageQuotaExceeded()` to set a session-wide flag.

### Storage Keys Reference

| Key / Constant | Type | Description |
|---|---|---|
| `STORAGE_KEYS.monitors` | `Monitor[]` | User-defined keyword monitor configurations |
| `STORAGE_KEYS.mapLayers` | `MapLayers` | Enabled/disabled state of map layer toggles |
| `STORAGE_KEYS.panels` | `Record<string, PanelConfig>` | Per-panel enabled flag, name, priority |
| `STORAGE_KEYS.disabledFeeds` | `string[]` | Source names the user has opted out of |
| `'worldmonitor-variant'` | `string` | Last-seen site variant; triggers full reset on change |
| `'panel-order'` | `string[]` | User's drag-reordered panel sequence |
| `'worldmonitor-panel-spans'` | `object` | Per-panel row/column span sizes |
| `'worldmonitor-runtime-feature-toggles'` | `Record<string, boolean>` | Feature flags for runtime capabilities |

Sources: [src/App.ts:66-230](), [src/services/runtime-config.ts:79-79]()

---

## Session Initialization & Variant Reset

On startup, the `App` constructor reads `'worldmonitor-variant'` from `localStorage`. If it differs from the build-time `SITE_VARIANT`, layout settings are cleared to apply variant-specific defaults.

**Variant Reset Logic**
```mermaid
flowchart LR
    A["Read 'worldmonitor-variant'"] --> B{"Matches\nSITE_VARIANT?"}
    B -->|"Yes"| C["Load saved mapLayers\nLoad saved panelSettings"]
    B -->|"No"| D["localStorage.removeItem(STORAGE_KEYS.mapLayers)\nlocalStorage.removeItem(STORAGE_KEYS.panels)\nlocalStorage.removeItem('panel-order')"]
    D --> E["mapLayers = defaultLayers\npanelSettings = DEFAULT_PANELS"]
    D --> F["localStorage.setItem('worldmonitor-variant', currentVariant)"]
```

Sources: [src/App.ts:80-99]()

---

## Desktop State & Secret Persistence

In the Tauri desktop runtime, persistence extends beyond the browser to native storage.

### PersistentCache (Rust)
The desktop app uses an in-memory mirror of `persistent-cache.json`. This file can grow large (10+ MB), so it is loaded once into RAM at startup. Writes are serialized and debounced to preserve performance.

- **Atomic Writes**: Uses a `.tmp` file and rename strategy to prevent corruption on crash [src-tauri/src/main.rs:182-205]().
- **Dirty Tracking**: Only flushes to disk if the `dirty` flag is set [src-tauri/src/main.rs:185-192]().
- **Cache Management**: Provides `get` and `set` methods via the `PersistentCache` struct to manage the `serde_json::Map` data [src-tauri/src/main.rs:155-179]().

### Secrets & Keychain
API keys and secrets are managed via the `SecretsCache` struct [src-tauri/src/main.rs:85-87]().
- **Vault Pattern**: Secrets are consolidated into a single "secrets-vault" entry in the OS Keychain (via `keyring` crate) to minimize repeated biometric/password prompts [src-tauri/src/main.rs:103-118]().
- **In-Memory Cache**: Populated once at startup to avoid repeated native IPC calls for secret retrieval [src-tauri/src/main.rs:83-84]().
- **Migration**: Automatically migrates individual legacy keys into the consolidated vault format [src-tauri/src/main.rs:120-147]().

---

## Circuit Breaker Persistence (IndexedDB)

The `CircuitBreaker` class supports optional persistence of cached payloads to `IndexedDB` [src/utils/circuit-breaker.ts:25-28]().

- **Hydration**: On first call, the breaker attempts to hydrate its in-memory cache from `IndexedDB` [src/utils/circuit-breaker.ts:146-183]().
- **Stale Ceiling**: Persistent entries older than 24h (or a custom `persistentStaleCeilingMs`) are discarded during hydration [src/utils/circuit-breaker.ts:44-159]().
- **LRU Eviction**: Limits in-memory cache to `maxCacheEntries` (default 256) before evicting the oldest entries from both RAM and `IndexedDB` [src/utils/circuit-breaker.ts:128-143]().

**Circuit Breaker Recovery Flow**
```mermaid
sequenceDiagram
    participant App
    participant CB as CircuitBreaker
    participant IDB as IndexedDB
    participant API as Remote API

    App->>CB: execute()
    CB->>IDB: hydratePersistentCache()
    IDB-->>CB: { data, updatedAt }
    alt withinStaleCeiling
        CB->>App: return cached data (mode: cached)
    else stale or empty
        CB->>API: fetch()
        API-->>CB: live data
        CB->>IDB: writePersistentCache()
        CB->>App: return live data (mode: live)
    end
```

Sources: [src/utils/circuit-breaker.ts:146-183](), [src/services/market/index.ts:31-38]()

---

## Storage Layer Comparison

**System Storage Mapping**
```mermaid
graph TD
    subgraph "Web Runtime"
        LS["localStorage"] ---|"UI Settings"| SM["SettingsManager"]
        IDB["IndexedDB"] ---|"Cached Data"| CB["CircuitBreaker"]
    end
    subgraph "Desktop Runtime (Tauri)"
        FS["Filesystem (JSON)"] ---|"App State"| PC["PersistentCache (main.rs)"]
        KC["OS Keychain"] ---|"API Keys"| SC["SecretsCache (main.rs)"]
    end
    SM ---|"saveToStorage"| LS
    CB ---|"setPersistentCache"| IDB
```

| Layer | Implementation | Data stored | Quota | Recovery on failure |
|---|---|---|---|---|
| `localStorage` | `loadFromStorage` | UI settings, toggles, monitors | ~5 MB | No-op writes, app uses defaults |
| `IndexedDB` | `persistent-cache.ts` | Circuit breaker payloads, market quotes | Browser-managed | TTL-based eviction |
| `Rust Cache` | `PersistentCache` | API response mirror (Desktop) | Filesystem | Atomic write (temp file + rename) |
| `Keychain` | `SecretsCache` | API Keys (Desktop) | OS Secure Storage | Consolidated vault migration |

Sources: [src-tauri/src/main.rs:92-173](), [src/utils/circuit-breaker.ts:70-82](), [src/utils/index.ts:132-143](), [src/services/runtime-config.ts:74-77]()

---

# Page: Configuration & Deployment

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/convex-deploy.yml](.github/workflows/convex-deploy.yml)
- [.github/workflows/deploy-gate.yml](.github/workflows/deploy-gate.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/feed-validation.yml](.github/workflows/feed-validation.yml)
- [.github/workflows/lint-code.yml](.github/workflows/lint-code.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mcp-live-smoke.yml](.github/workflows/mcp-live-smoke.yml)
- [.github/workflows/pro-bundle-freshness.yml](.github/workflows/pro-bundle-freshness.yml)
- [.github/workflows/proto-check.yml](.github/workflows/proto-check.yml)
- [.github/workflows/publish-go.yml](.github/workflows/publish-go.yml)
- [.github/workflows/publish-python.yml](.github/workflows/publish-python.yml)
- [.github/workflows/publish-ruby.yml](.github/workflows/publish-ruby.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/test-linux-app.yml](.github/workflows/test-linux-app.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [api/_rate-limit-fallback.js](api/_rate-limit-fallback.js)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.redis-rest](docker/Dockerfile.redis-rest)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/nginx-embed-security-headers.conf](docker/nginx-embed-security-headers.conf)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [docker/nginx.conf.template](docker/nginx.conf.template)
- [docker/redis-rest-proxy.mjs](docker/redis-rest-proxy.mjs)
- [e2e/runtime-fetch.spec.ts](e2e/runtime-fetch.spec.ts)
- [index.html](index.html)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [scripts/build-content-corpus-sitemap.mjs](scripts/build-content-corpus-sitemap.mjs)
- [scripts/mcp-live-smoke.mjs](scripts/mcp-live-smoke.mjs)
- [scripts/run-seeders.sh](scripts/run-seeders.sh)
- [scripts/shared/market-hours.cjs](scripts/shared/market-hours.cjs)
- [scripts/shared/market-quote-refresh.cjs](scripts/shared/market-quote-refresh.cjs)
- [scripts/shared/stocks.json](scripts/shared/stocks.json)
- [scripts/vercel-ignore.sh](scripts/vercel-ignore.sh)
- [shared/stocks.json](shared/stocks.json)
- [tests/ci-workflow-coverage.test.mts](tests/ci-workflow-coverage.test.mts)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/docker-compose-no-default-secrets.test.mts](tests/docker-compose-no-default-secrets.test.mts)
- [tests/market-hours.test.mjs](tests/market-hours.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the build system, deployment configuration, and infrastructure requirements for World Monitor. The system deploys as a multi-variant web application (Vercel), native desktop application (Tauri), and high-throughput relay services (Railway). For variant system architecture, see [Multi-Variant System](#2.2). For backend services, see [Backend Services](#9).

---

## Overview

World Monitor configuration is divided into build-time constants, environment-specific secrets, and infrastructure routing rules. The project supports five deployment variants (`full`, `tech`, `finance`, `happy`, `commodity`) targeting web, desktop, and containerized environments [vite.config.ts:9-14]().

**Deployment Infrastructure:**
*   **Web Frontend**: Vercel Edge with strict Security Headers and Brotli pre-compression [vercel.json:1-123](), [vite.config.ts:19-21]().
*   **Desktop App**: Tauri framework packaging a Node.js sidecar for local API execution [.github/workflows/build-desktop.yml:115-132]().
*   **Data Relay**: Railway-hosted services for persistent WebSocket connections (AIS maritime data) and Telegram polling [.env.example:104-108]().
*   **Pro & Marketing**: Standalone Next.js/React marketing pages for Pro features with custom prerendering [pro-test/prerender.mjs:1-65]().

**Sources:** [vercel.json:1-123](), [vite.config.ts:1-140](), [.env.example:1-187]()

---

## Build System & Vite Configuration

### Vite Pipeline & Custom Plugins

The build system uses Vite 6 to orchestrate TypeScript compilation, CSS modules, and asset optimization. A set of custom internal plugins handles the unique multi-variant requirements.

#### Build-Time Transformation Logic
```mermaid
graph TD
    "Input"["Source (TS/HTML/CSS)"] --> "Vite"["Vite 6 Build Engine"]
    "Vite" --> "P1"["htmlVariantPlugin"]
    "Vite" --> "P2"["sebufApiPlugin"]
    "Vite" --> "P3"["brotliPrecompressPlugin"]
    
    "P1" -- "Injects" --> "Meta"["Variant Meta (Title/OG/Favicons)"]
    "P2" -- "Emulates" --> "DevAPI"["Local RPC Handlers"]
    "P3" -- "Outputs" --> "Br"["Static .br Assets"]
    
    "Meta" --> "Dist"["/dist (Production Bundle)"]
    "Br" --> "Dist"
```

*   **`htmlVariantPlugin`**: Dynamically rewrites `index.html` based on the active `VARIANT_META`. It replaces SEO tags, OpenGraph properties, and switches favicon paths [vite.config.ts:9-14]().
*   **`brotliPrecompressPlugin`**: Generates `.br` versions of all text-based assets (`.js`, `.css`, `.html`, `.svg`, `.json`, `.txt`, `.xml`, `.wasm`) to ensure maximum compression efficiency [vite.config.ts:19-20]().
*   **Chunk Splitting**: The build splits the monolithic `panels` chunk into domain-specific clusters (e.g., `panels-markets`, `panels-energy`, `panels-defense`) to improve cache hit rates and prune unused code in specific variants [vite.config.ts:45-130]().

**Sources:** [vite.config.ts:1-140](), [index.html:1-100]()

---

## Vercel & Infrastructure Configuration

### Routing and Security

The `vercel.json` file defines the edge network behavior, including SPA routing rewrites and a hardened Security Header policy.

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **SPA Routing** | Rewrites all non-asset paths to `dashboard.html` | [vercel.json:52]() |
| **Variant Routing** | Host-based rewrites (e.g., `tech.worldmonitor.app` -> `dashboard-tech.html`) | [vercel.json:46-50]() |
| **Security Headers** | Hardened CSP, HSTS, and Permissions-Policy | [docker/nginx-security-headers.conf:1-14]() |
| **MCP Integration** | CORS-enabled endpoints for Model Context Protocol | [vercel.json:56-62]() |
| **Documentation** | Reverse proxy for Mintlify-hosted docs at `/docs` | [vercel.json:26]() |

### Content Security Policy (CSP)
The system implements a multi-layered CSP. A primary policy is defined for web users, while a static nonce `wm-static-bootstrap` is used to trust critical bootstrap scripts without requiring inline hashes for every build [vite.config.ts:21](), [index.html:124]().

**Sources:** [vercel.json:1-123](), [docker/nginx-security-headers.conf:1-14](), [tests/deploy-config.test.mjs:38-58]()

---

## Desktop Packaging & Distribution

### Tauri & GitHub Actions

Desktop builds are automated via GitHub Actions, targeting macOS (ARM/Intel), Windows (x64), and Linux (x64/ARM64) [.github/workflows/build-desktop.yml:31-63]().

**Desktop Component Mapping**
```mermaid
graph LR
    subgraph "Native_Host_Rust"["Native Host (Rust)"]
        "Main"["main.rs"]
        "TauriConf"["tauri.conf.json"]
    end

    subgraph "Sidecar_Runtime_Node"["Sidecar Runtime (Node.js)"]
        "LocalSrv"["local-api-server.mjs"]
        "BundledNode"["node (binary)"]
    end

    subgraph "Frontend_WebView"["Frontend (WebView)"]
        "SPA"["index.html"]
        "AuthSync"["clerk-user-state.ts"]
    end

    "Main" -- "Spawns" --> "LocalSrv"
    "SPA" -- "IPC" --> "Main"
    "LocalSrv" -- "Executes" --> "Node"
```

*   **Sidecar Management**: The build pipeline downloads a platform-specific Node.js binary and bundles it as a Tauri sidecar to run the local API gateway [.github/workflows/build-desktop.yml:115-132]().
*   **Code Signing**: macOS builds utilize Apple Developer certificates and notarization logic when secrets are available [.github/workflows/build-desktop.yml:149-187]().
*   **Clerk Integration**: Desktop builds use a specific major version of `@clerk/clerk-js` (major 6) to ensure compatibility with the runtime UI controller [vite.config.ts:30-43]().

**Sources:** [.github/workflows/build-desktop.yml:1-200](), [vite.config.ts:30-43]()

---

## Testing & Quality Assurance

The deployment process is protected by guardrail tests that validate configuration integrity before code reaches production.

*   **`deploy-config.test.mjs`**: Validates that `vercel.json` and `vite.config.ts` do not accidentally enable caching for HTML files or allow insecure script execution [tests/deploy-config.test.mjs:108-118]().
*   **Security Validation**: Checks that all required security headers (CSP, X-Content-Type-Options, etc.) are correctly configured for all subdomains [tests/deploy-config.test.mjs:38-40]().
*   **Prerendering**: A post-build script injects critical SEO content into the Pro marketing pages so search engines see content without executing JS [pro-test/prerender.mjs:1-10]().

**Sources:** [tests/deploy-config.test.mjs:1-150](), [pro-test/prerender.mjs:1-92]()

---

## Child Pages

For deep technical details on specific deployment and build topics, see the following child pages:

*   **[Build System & Vite Configuration](#12.1)** — Document `vite.config.ts`, custom plugins (htmlVariantPlugin, sebufApiPlugin, brotliPrecompressPlugin), and build pipeline.
*   **[Deployment & Infrastructure](#12.2)** — Document `vercel.json` configuration, rewrites, headers (security, caching), CDN strategy, and production optimizations.
*   **[Desktop Packaging & Distribution](#12.3)** — Document Tauri build process, platform-specific packaging (macOS/Windows/Linux), code signing, and update mechanism.
*   **[Testing & Quality Assurance](#12.4)** — Document `deploy-config.test.mjs`, security validation tests, cache policy tests, and e2e testing harnesses.

---

# Page: Build System & Vite Configuration

# Build System & Vite Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [index.html](index.html)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the Vite-based build system, custom plugins, variant-specific compilation, and development/production workflows. It covers the build configuration in `vite.config.ts`, npm scripts in `package.json`, and how the multi-variant architecture is implemented at build time.

For runtime variant detection and behavior, see [Multi-Variant System](#2.2). For deployment configuration and CDN caching, see [Deployment & Infrastructure](#12.2). For desktop-specific packaging, see [Desktop Packaging & Distribution](#12.3).

---

## Build System Architecture

World Monitor uses Vite 6 as its build tool, configured with custom plugins that handle variant-specific HTML transformations, development API emulation, and asset optimization.

### Build Pipeline Overview

Title: Build Pipeline Data Flow
```mermaid
graph TB
    subgraph "Input Sources"
        EntryHTML["index.html"]
        EntryTS["src/main.ts"]
        VariantConfig["src/config/variant-meta.ts"]
        EnvVars["VITE_VARIANT env var"]
    end
    
    subgraph "Vite Build Pipeline"
        ViteCore["Vite Core"]
        TypeScript["TypeScript Compiler"]
        TreeShake["Tree Shaking"]
        
        subgraph "Custom Plugins"
            HTMLVariant["htmlVariantPlugin"]
            Brotli["brotliPrecompressPlugin"]
            PWA["VitePWA"]
            Sebuf["sebufApiPlugin"]
        end
    end
    
    subgraph "Outputs"
        DistHTML["dist/index.html<br/>(variant-specific meta)"]
        DistJS["dist/assets/*.js<br/>(chunked + minified)"]
        DistCSS["dist/assets/*.css"]
        DistBr["dist/**/*.br<br/>(pre-compressed)"]
        ServiceWorker["dist/sw.js"]
        Manifest["dist/manifest.webmanifest"]
    end
    
    EnvVars --> ViteCore
    EntryHTML --> HTMLVariant
    EntryTS --> TypeScript
    VariantConfig --> HTMLVariant
    
    ViteCore --> TypeScript
    TypeScript --> TreeShake
    TreeShake --> HTMLVariant
    HTMLVariant --> PWA
    PWA --> Brotli
    
    HTMLVariant --> DistHTML
    TreeShake --> DistJS
    TreeShake --> DistCSS
    Brotli --> DistBr
    PWA --> ServiceWorker
    PWA --> Manifest
```

**Sources:** [vite.config.ts:1-111](), [package.json:24-31](), [src/config/variant-meta.ts:1-100]()

---

## Vite Configuration File Structure

The main configuration file exports a Vite `defineConfig` with conditional logic for environment detection and desktop builds.

| Section | Purpose | File Pointer |
|---------|---------|--------------|
| Brotli Precompression | Compresses assets >1KB to `.br` files | [vite.config.ts:19-39]() |
| HTML Variant Plugin | Injects metadata based on `VITE_VARIANT` | [vite.config.ts:41-111]() |
| Polyfill/Proxy Plugins | Emulates Polymarket and RSS APIs in dev | [vite.config.ts:113-161](), [vite.config.ts:454-510]() |
| Sebuf API Plugin | Local emulation of 50+ Edge Functions | [vite.config.ts:170-396]() |
| Build Options | Manual chunks for MapLibre, deck.gl, and Globe.gl | [vite.config.ts:630-662]() |

**Sources:** [vite.config.ts:1-719]()

### Environment Variable Detection

The build system reads `VITE_VARIANT` and `VITE_DESKTOP_RUNTIME` to determine the target environment and branding.

```typescript
const activeVariant = process.env.VITE_VARIANT || 'full';
const activeMeta = VARIANT_META[activeVariant] || VARIANT_META.full;
const isDesktopBuild = process.env.VITE_DESKTOP_RUNTIME === '1';
```

**Sources:** [vite.config.ts:41-43]()

---

## Custom Vite Plugins

### 1. htmlVariantPlugin

Performs build-time HTML transformation to inject variant-specific metadata, favicons, and CSP rules. It iterates through the `VARIANT_META` configuration to replace template strings in `index.html`.

Title: HTML Variant Transformation
```mermaid
graph LR
    Input["index.html"]
    Plugin["htmlVariantPlugin"]
    Meta["VARIANT_META"]
    Output["dist/index.html"]
    
    Input --> Plugin
    Meta --> Plugin
    Plugin --> Output
    
    subgraph "Replacements"
        Title["activeMeta.title"]
        Desc["activeMeta.description"]
        OG["og:title / og:url"]
        Favicon["/favico/{variant}/"]
        CSP["Desktop CSP Rules"]
    end
    
    Plugin --> Title
    Plugin --> Desc
    Plugin --> OG
    Plugin --> Favicon
    Plugin --> CSP
```

**Key Replacements:**

| Target Pattern | Replacement Source | Lines |
|----------------|--------------------|-------|
| `<title>.*</title>` | `activeMeta.title` | [vite.config.ts:46]() |
| `og:description` | `activeMeta.description` | [vite.config.ts:54]() |
| `theme-color` | `#FAFAF5` (if happy variant) | [vite.config.ts:68-73]() |
| `data-variant` | Forced to `activeVariant` (desktop only) | [vite.config.ts:77-83]() |
| `/favico/favicon` | `/favico/{variant}/favicon` | [vite.config.ts:100-106]() |

**Sources:** [vite.config.ts:41-111](), [src/config/variant-meta.ts:1-100]()

---

### 2. sebufApiPlugin

Emulates Vercel Edge Functions during local development by routing `/api/{domain}/v1/*` requests through the server-side handler pipeline. This plugin allows the frontend to interact with the full suite of backend services without a live deployment. It uses a `sebuf.Router` to map incoming requests to their respective service handlers defined in the `server/` directory.

Title: Sebuf API Local Emulation
```mermaid
graph TB
    Request["HTTP Request<br/>/api/theater-posture/v1/GetTheaterPosture"]
    
    Middleware["configureServer() Middleware"]
    Router["sebuf.Router"]
    
    subgraph "Service Handlers"
        TP["theater-posture.js"]
        Health["health.js"]
        Other["50+ Other Services"]
    end
    
    Request --> Middleware
    Middleware --> Router
    Router --> TP
    Router --> Health
    Router --> Other
    TP --> Response["Standard Web Response"]
```

**Sources:** [vite.config.ts:170-396](), [server/worldmonitor/infrastructure/v1/get-cable-health.ts:1-174](), [server/worldmonitor/infrastructure/v1/list-service-statuses.ts:1-50]()

---

### 3. brotliPrecompressPlugin

Pre-compresses static assets during build to enable Brotli serving without runtime compression overhead. This is critical for high-performance delivery on platforms like Vercel or custom Nginx setups.

**Compression Extensions:**
The plugin targets `.js`, `.mjs`, `.css`, `.html`, `.svg`, `.json`, `.txt`, `.xml`, and `.wasm` [vite.config.ts:20]().

**Algorithm:**
1. Iterates over all files in the output bundle [vite.config.ts:24]().
2. Filters by extension and ensures file size is > 1024 bytes [vite.config.ts:25-31]().
3. Uses `zlib.brotliCompress` (promisified as `brotliCompressAsync`) to generate a `.br` version of the file [vite.config.ts:19](), [vite.config.ts:33-35]().

**Sources:** [vite.config.ts:19-39]()

---

## Build Scripts

### Variant Build Matrix

The project supports multiple site variants built from a single codebase via environment variables. The `package.json` defines specific scripts for each variant to facilitate CI/CD pipelines.

| Script | Command | Variant |
|--------|---------|---------|
| `build:full` | `VITE_VARIANT=full vite build` | Global World Monitor |
| `build:tech` | `VITE_VARIANT=tech vite build` | Tech Monitor |
| `build:finance` | `VITE_VARIANT=finance vite build` | Finance Monitor |
| `build:happy` | `VITE_VARIANT=happy vite build` | Happy Monitor |
| `build:commodity` | `VITE_VARIANT=commodity vite build` | Commodity Monitor |

**Sources:** [package.json:27-31]()

### Desktop Build Pipeline

Desktop builds include additional sidecar compilation steps before the Vite build to ensure the local API server and Tauri bridge are ready.

1. **`build:sidecar-sebuf`**: Generates Sebuf API descriptors [package.json:25]().
2. **`build:sidecar-handlers`**: Bundles local API server logic [package.json:26]().
3. **`vite build`**: Compiles the frontend with `VITE_DESKTOP_RUNTIME=1`.

**Sources:** [package.json:25-26](), [src-tauri/tauri.conf.json:8-12]()

---

## Asset Optimization & Chunking

### Manual Chunking Strategy

World Monitor uses a sophisticated manual chunking strategy to prevent large dependencies from blocking the initial paint. Heavy WebGL and mapping libraries are isolated so they can be loaded only when the `MapContainer` is initialized.

| Chunk Name | Included Libraries / Modules | Logic |
|------------|------------------------------|-------|
| `deck-stack` | `@deck.gl/core`, `@deck.gl/layers` | [vite.config.ts:643]() |
| `maplibre` | `maplibre-gl` | [vite.config.ts:644]() |
| `panels-news` | `NewsPanel`, `LiveNewsPanel` | [vite.config.ts:49](), [vite.config.ts:118]() |
| `panels-intel` | `CII`, `Correlation`, `Deduction` | [vite.config.ts:51](), [vite.config.ts:131-136]() |

Chunks listed in `LAZY_HTML_PRELOAD_CHUNKS` are explicitly excluded from the entry HTML's `modulepreload` list via `modulePreload.resolveDependencies` to prevent eager loading of the WebGL stack [vite.config.ts:70-84]().

**Sources:** [vite.config.ts:45-84](), [vite.config.ts:91-145](), [vite.config.ts:630-662]()

---

## PWA Configuration

The `VitePWA` plugin handles service worker generation and offline manifest creation.

**Key Settings:**
- **Precache Patterns**: Captures `.js`, `.css`, `.ico`, `.png`, `.svg`, and `.woff2` [vite.config.ts:610]().
- **Navigation Caching**: Uses a `NetworkOnly` strategy for HTML to prevent stale caching on deployment, ensuring users always receive the latest variant configuration [vite.config.ts:616-621]().
- **External Caching**: Implements `CacheFirst` for MapLibre tiles and static assets like fonts and textures [vite.config.ts:622-628]().

**Sources:** [vite.config.ts:604-629]()

---

## Development Server Configuration

The Vite development server is configured with custom middleware to emulate the production environment, including CORS handling and proxying for external APIs.

### Middleware Stack
1. **Sebuf API**: Intercepts `/api/*/v1/*` using the local handler router [vite.config.ts:289]().
2. **Polymarket Proxy**: Intercepts `/api/polymarket` for prediction market data [vite.config.ts:121]().
3. **RSS Proxy**: Intercepts `/api/rss-proxy` to bypass browser CORS for news feeds [vite.config.ts:458]().
4. **YouTube Live**: Intercepts `/api/youtube/live` for streaming panel support [vite.config.ts:516]().

### HTTPS and Security
- **Port**: Default is `3000` [vite.config.ts:664]().
- **HTTPS**: Enabled using `localhost.pem` and `localhost-key.pem` to match production secure context requirements [vite.config.ts:666-669]().
- **CORS**: Set to `origin: '*'` to allow cross-origin requests during local testing of MCP and other external integrations [vite.config.ts:671]().

**Sources:** [vite.config.ts:663-719]()

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/deploy-worker.yml](.github/workflows/deploy-worker.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [api/_cors.js](api/_cors.js)
- [api/_cors.test.mjs](api/_cors.test.mjs)
- [api/_rate-limit-fallback.js](api/_rate-limit-fallback.js)
- [api/youtube/embed.js](api/youtube/embed.js)
- [api/youtube/embed.test.mjs](api/youtube/embed.test.mjs)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.redis-rest](docker/Dockerfile.redis-rest)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/nginx-embed-security-headers.conf](docker/nginx-embed-security-headers.conf)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [docker/nginx.conf.template](docker/nginx.conf.template)
- [docker/redis-rest-proxy.mjs](docker/redis-rest-proxy.mjs)
- [docs/solutions/2026-07-16-bootstrap-kv-verify.md](docs/solutions/2026-07-16-bootstrap-kv-verify.md)
- [e2e/runtime-fetch.spec.ts](e2e/runtime-fetch.spec.ts)
- [index.html](index.html)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [public/wm-widget-sandbox.html](public/wm-widget-sandbox.html)
- [scripts/build-content-corpus-sitemap.mjs](scripts/build-content-corpus-sitemap.mjs)
- [scripts/run-seeders.sh](scripts/run-seeders.sh)
- [scripts/shared/market-hours.cjs](scripts/shared/market-hours.cjs)
- [scripts/shared/market-quote-refresh.cjs](scripts/shared/market-quote-refresh.cjs)
- [scripts/shared/stocks.json](scripts/shared/stocks.json)
- [scripts/vercel-ignore.sh](scripts/vercel-ignore.sh)
- [server/cors.ts](server/cors.ts)
- [shared/stocks.json](shared/stocks.json)
- [src/shared/public-rpc-cache.ts](src/shared/public-rpc-cache.ts)
- [tests/cors-fail-closed.test.mts](tests/cors-fail-closed.test.mts)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/docker-compose-no-default-secrets.test.mts](tests/docker-compose-no-default-secrets.test.mts)
- [tests/gateway-cdn-origin-policy.test.mts](tests/gateway-cdn-origin-policy.test.mts)
- [tests/gateway-required-bbox.test.mts](tests/gateway-required-bbox.test.mts)
- [tests/market-hours.test.mjs](tests/market-hours.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)
- [workers/api-cors-preflight/index.test.mjs](workers/api-cors-preflight/index.test.mjs)
- [workers/api-cors-preflight/kv-serve.test.mjs](workers/api-cors-preflight/kv-serve.test.mjs)
- [workers/api-cors-preflight/package.json](workers/api-cors-preflight/package.json)
- [workers/api-cors-preflight/src/index.js](workers/api-cors-preflight/src/index.js)
- [workers/api-cors-preflight/src/kv-serve-mode.js](workers/api-cors-preflight/src/kv-serve-mode.js)
- [workers/api-cors-preflight/src/kv-serve.js](workers/api-cors-preflight/src/kv-serve.js)
- [workers/api-cors-preflight/src/kv-shadow.js](workers/api-cors-preflight/src/kv-shadow.js)
- [workers/api-cors-preflight/wrangler.toml](workers/api-cors-preflight/wrangler.toml)

</details>



This document covers the production deployment configuration, build pipeline, infrastructure topology, and CDN optimization strategies for World Monitor. It details the interaction between the Vercel Edge network, the Railway relay server, and the multi-platform distribution strategy (Web, Desktop, Docker).

---

## Infrastructure Topology

World Monitor operates across three distinct deployment environments with specialized responsibilities:

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser<br/>(worldmonitor.app)"]
        Desktop["Desktop App<br/>(Tauri Native)"]
        Docker["Docker Container<br/>(nginx + frontend)"]
    end
    
    subgraph "Vercel Edge Network"
        EdgeFunctions["60+ Edge Functions<br/>/api/*"]
        StaticAssets["Static Assets<br/>Vite Build Output"]
        Middleware["Edge Middleware<br/>Bot Protection"]
    end
    
    subgraph "Railway Deployment"
        AISRelay["ais-relay.cjs<br/>WebSocket Hub"]
        TelegramPoller["Telegram MTProto<br/>26 OSINT Channels"]
        SeedJobs["Seed Jobs<br/>Military/Aviation/UCDP"]
    end
    
    subgraph "Cloudflare Services"
        R2["R2 Object Storage<br/>PMTiles + GeoJSON"]
        CDN["Cloudflare CDN<br/>maps.worldmonitor.app"]
    end
    
    subgraph "Caching Layer"
        RedisCache["Upstash Redis<br/>3-Tier Strategy"]
    end
    
    subgraph "Container Registry"
        GHCR["GitHub Container Registry<br/>ghcr.io/koala73/worldmonitor"]
    end
    
    Browser --> EdgeFunctions
    Browser --> StaticAssets
    Desktop --> EdgeFunctions
    Docker --> EdgeFunctions
    
    EdgeFunctions --> RedisCache
    EdgeFunctions --> AISRelay
    
    Browser --> CDN
    Desktop --> R2
    
    StaticAssets --> CDN
    R2 --> CDN
    
    SeedJobs --> RedisCache
    AISRelay --> RedisCache
    
    Docker --> GHCR
    
    style EdgeFunctions fill:#e1f5ff
    style RedisCache fill:#ffe1e1
    style R2 fill:#fff9c4
```

**Infrastructure Components:**

| Component | Purpose | Scalability Model | Deployment Target |
|-----------|---------|-------------------|-------------------|
| **Vercel Edge Functions** | API gateway, data aggregation, RSS proxy | Serverless autoscaling | 60+ edge locations |
| **Railway Relay** | Long-lived connections (WebSocket, Telegram polling, USNI seeding) | Single instance | Railway.app |
| **Cloudflare R2** | Static map tiles (PMTiles), GeoJSON layers | Global CDN | Cloudflare edge |
| **Upstash Redis** | Multi-tier caching (in-memory → Redis → upstream) | Managed Redis cluster | Upstash.com |
| **GitHub Container Registry** | Docker images for self-hosting | Container registry | ghcr.io |

**Sources:** [vercel.json:1-137](), [api/youtube/embed.js:1-1]()

---

## Vercel Deployment Configuration

The `vercel.json` file defines routing, security headers, and cache policies for the production deployment.

### SPA Routing & Rewrites

The application uses complex host-based rewrites and redirects to manage variants (Tech, Finance, Commodity, etc.) and external documentation.

| Rule | Purpose |
|------|---------|
| `/docs` → `https://worldmonitor.mintlify.dev` | Rewrites documentation paths to the Mintlify host. [vercel.json:26-26]() |
| Host-based `/dashboard` | Rewrites `/dashboard` to specific HTML files based on host (e.g., `tech.worldmonitor.app` → `dashboard-tech.html`). [vercel.json:46-50]() |
| `/mcp` | Proxy to the Model Context Protocol API endpoint. [vercel.json:31-31]() |
| `/pro` | Entry point for the Pro subscription landing page. [vercel.json:30-30]() |
| `/api-reference` | Redirects to external documentation. [vercel.json:6-6]() |

The exclusion regex in the catch-all rewrite ensures that API routes, static assets, and PWA manifests are not intercepted by the SPA router:
`((?!api|mcp|a2a|ask|oauth|assets|blog|docs|countries|chokepoints|reference|changelog|embed|embed\\.html|favico|map-styles|data|textures|pro|sw\\.js|workbox-[a-f0-9]+\\.js|manifest\\.webmanifest|offline\\.html|robots\\.txt|sitemap\\.xml|llms\\.txt|llms-full\\.txt|openapi\\.yaml|openapi\\.json|auth\\.md|pricing\\.md|support\\.md|ai-search\\.md|agents\\.md|developers\\.md|mcp-server\\.md|openapi\\.md|sdks\\.md|agent\\.txt|\\.well-known|wm-widget-sandbox\\.html|mcp-grant\\.html|mcp-grant).*)` [vercel.json:52-52]()

**Sources:** [vercel.json:4-53]()

### Security Headers & CSP

Security headers are enforced globally, with specific allow-lists for AI services and payment providers.

| Header | Value / Policy |
|--------|----------------|
| `X-Content-Type-Options` | `nosniff` [docker/nginx-security-headers.conf:3-3]() |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains; preload` [docker/nginx-security-headers.conf:4-4]() |
| `Referrer-Policy` | `strict-origin-when-cross-origin` [docker/nginx-security-headers.conf:5-5]() |
| `Permissions-Policy` | Restricts access to `camera`, `microphone`, and `bluetooth`. Allows `geolocation` and `autoplay` for specific domains. [docker/nginx-security-headers.conf:13-13]() |

**Content Security Policy (CSP):**
The CSP is designed to support high-performance WebGL rendering and ML model execution:
- **`script-src`**: Uses `'strict-dynamic'` and a static nonce (`wm-static-bootstrap`) for trusted scripts. [vite.config.ts:21-21](), [docker/nginx-security-headers.conf:14-14]()
- **`connect-src`**: Allows `wss:` for real-time data and specific AI endpoints (Groq, OpenRouter). [docker/nginx-security-headers.conf:14-14]()
- **`frame-src`**: Whitelists YouTube, Windy, Clerk (auth), and Dodo Payments. [docker/nginx-security-headers.conf:14-14]()
- **`worker-src`**: Supports `blob:` for spawning the `analysisWorker` and `mlWorker`. [docker/nginx-security-headers.conf:14-14]()

**Sources:** [docker/nginx-security-headers.conf:1-15](), [vite.config.ts:21-21](), [tests/deploy-config.test.mjs:135-145]()

---

## Build System & Optimization

The build pipeline uses Vite with custom plugins to optimize the delivery of the dashboard and its variants.

### Code Splitting & Chunking
To manage the ~2.3MB panel footprint, `vite.config.ts` implements a domain-based manual chunking strategy:
- **Panel Clusters**: Panels are grouped into domain-specific chunks (e.g., `panels-markets`, `panels-energy`, `panels-defense`) to localize cache invalidation. [vite.config.ts:45-53](), [vite.config.ts:91-127]()
- **Lazy Preloading**: Heavy WebGL dependencies (`maplibre`, `deck-stack`) and secondary flows (`UnifiedSettings`, `checkout`) are excluded from the entry HTML's `modulepreload` list to speed up First Contentful Paint. [vite.config.ts:70-84]()

### Compression & Pre-rendering
- **Brotli Pre-compression**: A custom Vite plugin pre-compresses static assets (`.js`, `.css`, `.html`, `.wasm`) using Brotli during the build. [vite.config.ts:19-20]()
- **SEO Pre-rendering**: The `prerender.mjs` script injects critical SEO content and JSON-LD structured data into built HTML files, ensuring search engines see content without executing JS. [pro-test/prerender.mjs:3-9](), [pro-test/prerender.mjs:32-65]()

**Sources:** [vite.config.ts:45-127](), [pro-test/prerender.mjs:1-92]()

---

## Production Environments

### Docker & Self-Hosting
The application supports self-hosted deployments via Docker and Nginx.
- **Security Parity**: The `docker/nginx-security-headers.conf` file is kept in sync with `vercel.json` to ensure consistent security posture across environments. [docker/nginx-security-headers.conf:1-2]()
- **Environment Variables**: Local deployments require configuration of keys for AI (Groq/OpenRouter), Market data (Finnhub), and Energy data (EIA). [.env.example:26-87]()

### Desktop (Tauri)
The desktop build leverages the same frontend assets but applies specific runtime patches for native integration.
- **Fetch Patching**: `installRuntimeFetchPatch` (documented in 10.4) handles the transition between web-based API calls and Tauri's IPC. [tests/deploy-config.test.mjs:29-32]()

---

## Deployment Validation

A dedicated test suite, `tests/deploy-config.test.mjs`, validates infrastructure settings before every release.

```mermaid
graph LR
    subgraph "Validation Pipeline"
        VercelJson["vercel.json"] --> SourceParser["sourceToRegExp()"]
        SourceParser --> CacheCheck["effectiveCacheControl()"]
        SourceParser --> HeaderCheck["getHeadersForSource()"]
        
        HtmlFiles["index.html / pro/*.html"] --> HashGen["getInlineScriptHashTokens()"]
        HashGen --> CSPMatch["Validate CSP Hashes"]
    end
    
    CacheCheck --> PassFail["CI Success/Failure"]
    HeaderCheck --> PassFail
    CSPMatch --> PassFail
```

**Key Validations:**
- **Cache Policy Integrity**: Ensures `index.html` is never cached (`no-store`) while assets are immutable. [tests/deploy-config.test.mjs:110-118]()
- **CSP Hash Consistency**: Scans all HTML files for inline scripts and ensures their SHA-256 hashes are present in the CSP header. [tests/deploy-config.test.mjs:139-145]()
- **Variant Host Matching**: Validates that all URL variants defined in `variant-meta.ts` have corresponding rewrite rules in `vercel.json`. [tests/deploy-config.test.mjs:156-161]()

**Sources:** [tests/deploy-config.test.mjs:74-161](), [vercel.json:96-118]()

---

# Page: Desktop Packaging & Distribution

# Desktop Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/convex-deploy.yml](.github/workflows/convex-deploy.yml)
- [.github/workflows/deploy-gate.yml](.github/workflows/deploy-gate.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/feed-validation.yml](.github/workflows/feed-validation.yml)
- [.github/workflows/lint-code.yml](.github/workflows/lint-code.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mcp-live-smoke.yml](.github/workflows/mcp-live-smoke.yml)
- [.github/workflows/pro-bundle-freshness.yml](.github/workflows/pro-bundle-freshness.yml)
- [.github/workflows/proto-check.yml](.github/workflows/proto-check.yml)
- [.github/workflows/publish-go.yml](.github/workflows/publish-go.yml)
- [.github/workflows/publish-python.yml](.github/workflows/publish-python.yml)
- [.github/workflows/publish-ruby.yml](.github/workflows/publish-ruby.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/test-linux-app.yml](.github/workflows/test-linux-app.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [docs/TAURI_VALIDATION_REPORT.md](docs/TAURI_VALIDATION_REPORT.md)
- [scripts/desktop-package.mjs](scripts/desktop-package.mjs)
- [scripts/download-node.sh](scripts/download-node.sh)
- [scripts/mcp-live-smoke.mjs](scripts/mcp-live-smoke.mjs)
- [scripts/sync-desktop-version.mjs](scripts/sync-desktop-version.mjs)
- [src-tauri/.cargo/config.local.toml.example](src-tauri/.cargo/config.local.toml.example)
- [src-tauri/.cargo/config.toml](src-tauri/.cargo/config.toml)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src-tauri/nsis/installer-hooks.nsh](src-tauri/nsis/installer-hooks.nsh)
- [src-tauri/tauri.finance.conf.json](src-tauri/tauri.finance.conf.json)
- [src-tauri/tauri.tech.conf.json](src-tauri/tauri.tech.conf.json)
- [tests/ci-workflow-coverage.test.mts](tests/ci-workflow-coverage.test.mts)

</details>



This page documents the desktop application packaging and distribution system for World Monitor. It covers the build pipeline, platform-specific packaging, code signing, and the update mechanism for macOS, Windows, and Linux.

World Monitor utilizes **Tauri v2** to wrap its TypeScript frontend in a native Rust shell, leveraging OS-specific webviews (WebView2 on Windows, WKWebView on macOS, and WebKitGTK on Linux).

---

## Platform Support & Matrix

The build system supports cross-platform compilation targeting multiple architectures and package formats via GitHub Actions.

| Platform | Architectures | Package Formats | CI Matrix Label |
|----------|---------------|-----------------|-----------------|
| **macOS** | x64, ARM64 (Apple Silicon) | `.app`, `.dmg` | `macOS-x64`, `macOS-ARM64` |
| **Windows** | x64 | `.msi`, `.exe` (NSIS) | `Windows-x64` |
| **Linux** | x64, ARM64 | `.AppImage` | `Linux-x64`, `Linux-ARM64` |

**Sources:** [.github/workflows/build-desktop.yml:36-62](), [src-tauri/tauri.tech.conf.json:16-22](), [src-tauri/tauri.finance.conf.json:16-22]()

---

## Build Pipeline Architecture

The desktop build process is orchestrated primarily through GitHub Actions and specialized Node.js scripts.

### Automated Build Workflow

The `build-tauri` job in GitHub Actions handles the end-to-end compilation and packaging process.

**Diagram: Desktop Build Pipeline Flow**
```mermaid
graph TD
    "Start"["Workflow Dispatch / Tag Push"] --> "Setup"["Setup Node.js & Rust"]
    "Setup" --> "Deps"["Install Dependencies (npm ci)"]
    "Deps" --> "Version"["Check Version (npm run version:check)"]
    "Version" --> "NodeRuntime"["Bundle Node.js Sidecar Runtime"]
    "NodeRuntime" --> "Signing"["Prepare OS Signing (Certificates/Keychains)"]
    "Signing" --> "TauriBuild"["Tauri Build (cargo + vite)"]
    "TauriBuild" --> "Artifacts"["Upload Release Assets"]

    subgraph "Node Runtime Bundling"
        "DownloadNode"["scripts/download-node.sh"]
        "VerifyPayload"["Verify src-tauri/sidecar/node/node"]
    end
    
    "NodeRuntime" --> "DownloadNode"
    "DownloadNode" --> "VerifyPayload"
```

**Key Build Steps:**
1.  **Version Consistency:** The workflow runs `npm run version:check` to ensure `package.json` and Tauri configs match before proceeding [[.github/workflows/build-desktop.yml:113-113]]().
2.  **Node.js Sidecar:** A specific Node.js binary (v22.14.0) is downloaded and placed in `src-tauri/sidecar/node/` to act as the runtime for the local API server [[.github/workflows/build-desktop.yml:115-132]]().
3.  **Linux Dependencies:** Linux builds require specific system libraries including `libwebkit2gtk-4.1-dev` and `gstreamer1.0` plugins for media playback in the `LiveNewsPanel` [[.github/workflows/build-desktop.yml:93-107]]().
4.  **Smoke Testing:** Linux builds include an automated smoke test using `Xvfb` or `xwfb-run` to verify the `AppImage` launches and renders successfully before completion [[.github/workflows/test-linux-app.yml:76-163]]().

**Sources:** [.github/workflows/build-desktop.yml:68-132](), [scripts/desktop-package.mjs:110-136](), [.github/workflows/test-linux-app.yml:76-163]()

---

## Code Signing & Notarization

### macOS Signing
The pipeline detects Apple signing secrets (`APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD`, `KEYCHAIN_PASSWORD`) [[.github/workflows/build-desktop.yml:135-146]](). If present, it imports the certificate into a temporary keychain using `security import` and sets the `APPLE_SIGNING_IDENTITY` environment variable for the Tauri bundler [[.github/workflows/build-desktop.yml:149-187]]().

### Windows Signing
For Windows, the `desktop-package.mjs` script validates the presence of signing credentials. It checks for either a certificate thumbprint (`TAURI_BUNDLE_WINDOWS_CERTIFICATE_THUMBPRINT`) or a PFX certificate file combined with a password [[scripts/desktop-package.mjs:98-107]]().

**Sources:** [.github/workflows/build-desktop.yml:135-187](), [scripts/desktop-package.mjs:86-108]()

---

## Desktop Update Mechanism

World Monitor implements a custom update check system via the `DesktopUpdater` module.

### Update Logic Flow

The `DesktopUpdater` polls the central API to compare the local version against the latest release.

**Diagram: Update Check and Download Logic**
```mermaid
sequenceDiagram
    participant "U"["DesktopUpdater"]
    participant "API"["api.worldmonitor.app/api/version"]
    participant "DL"["api.worldmonitor.app/api/download"]
    participant "UI"["UpdateToast"]

    "U"->>"API": Fetch Latest Version
    "API"-->>"U": { "version": "2.6.2", "url": "..." }
    "U"->>"U": isNewerVersion("2.6.2", __APP_VERSION__)
    
    alt Update Available
        "U"->>"U": resolveUpdateDownloadUrl()
        "U"->>"DL": Get Platform/Variant Specific Link
        "U"->>"UI": Render Toast (v2.6.1 -> v2.6.2)
        "UI"->>"U": User clicks "Download"
        "U"->>"U": invokeTauri("open_url", { "url" })
    end
```

**Key Implementation Details:**
- **Polling Interval:** Checks for updates every 6 hours [[src/app/desktop-updater.ts:24-24]]().
- **Version Comparison:** Splits version strings by `.` and compares segments numerically [[src/app/desktop-updater.ts:110-120]]().
- **Platform Mapping:** Maps internal OS/Arch strings to download platform identifiers (e.g., `windows-msi`, `macos-arm64`) [[src/app/desktop-updater.ts:122-146]]().
- **Persistence:** Uses `setDismissed` to prevent showing the same update notification after a user closes it [[src/app/desktop-updater.ts:188-192]]().
- **RTL Support:** The update toast UI is mirrored for RTL languages like Arabic using specific CSS overrides [[src/styles/rtl-overrides.css:22-25]]().

**Sources:** [src/app/desktop-updater.ts:21-205](), [api/version.js:1-27](), [src/styles/rtl-overrides.css:22-25]()

---

## Variant Distribution

The distribution system handles multiple application variants (`full`, `tech`, `finance`) through specific build configurations and download redirection logic.

### Download Redirection (`/api/download`)
The `api/download.js` edge function acts as a router, redirecting users to the correct GitHub release asset based on their platform and requested variant [[api/download.js:42-76]]().

```javascript
// Example platform matching patterns in api/download.js
const PLATFORM_PATTERNS = {
  'windows-msi': (name) => name.endsWith('_x64_en-US.msi'),
  'macos-arm64': (name) => name.endsWith('_aarch64.dmg'),
  'linux-appimage': (name) => name.endsWith('_amd64.AppImage'),
};
```
[[api/download.js:8-15]]()

The function identifies assets by searching for variant keywords (e.g., `techmonitor` for the tech variant, `financemonitor` for finance) in the asset filenames [[api/download.js:17-40]]().

### Build-Time Variant Selection
The `desktop-package.mjs` script accepts a `--variant` flag which determines the Tauri configuration file used:
- **Full:** Uses default `tauri.conf.json`.
- **Tech:** Uses `src-tauri/tauri.tech.conf.json` [[scripts/desktop-package.mjs:67-69]]().
- **Finance:** Uses `src-tauri/tauri.finance.conf.json`.

The `tauri.tech.conf.json` file overrides the `productName` to "Tech Monitor" and changes the bundle `identifier` to `app.worldmonitor.tech.desktop` [[src-tauri/tauri.tech.conf.json:3-5]](). Similarly, `tauri.finance.conf.json` sets the identifier to `app.worldmonitor.finance.desktop` [[src-tauri/tauri.finance.conf.json:3-5]]().

### Frontend Detection
The `detectPlatform` function in `DownloadBanner.ts` uses the `UserAgent` and WebGL renderer info to suggest the correct download link to the user (e.g., distinguishing between Apple Silicon and Intel Macs) [[src/components/DownloadBanner.ts:6-26]]().

**Sources:** [api/download.js:1-76](), [scripts/desktop-package.mjs:16-69](), [src-tauri/tauri.tech.conf.json:1-39](), [src-tauri/tauri.finance.conf.json:1-39](), [src/components/DownloadBanner.ts:6-53]()

---

## Infrastructure & Quality Assurance

### Preflight Validation
The `docs/TAURI_VALIDATION_REPORT.md` outlines critical preflight checks for desktop builds, including registry reachability (npm and crates.io) and environment-level proxy configurations [[docs/TAURI_VALIDATION_REPORT.md:7-18]](). It classifies failures into "External environment outage" versus code defects to streamline QA [[docs/TAURI_VALIDATION_REPORT.md:34-45]]().

### Build Scripts
- **`desktop-package.mjs`**: The main entry point for packaging. It handles version synchronization via `scripts/sync-desktop-version.mjs`, Node runtime bundling, and calling the Tauri CLI [[scripts/desktop-package.mjs:1-151]]().
- **`sync-desktop-version.mjs`**: Ensures version numbers are synchronized across all metadata files (package.json, tauri.conf.json) before a build [[scripts/desktop-package.mjs:40-49]]().

**Sources:** [docs/TAURI_VALIDATION_REPORT.md:1-70](), [scripts/desktop-package.mjs:1-151](), [scripts/sync-desktop-version.mjs:1-20]()

---

# Page: Testing & Quality Assurance

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/convex-deploy.yml](.github/workflows/convex-deploy.yml)
- [.github/workflows/deploy-gate.yml](.github/workflows/deploy-gate.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/feed-validation.yml](.github/workflows/feed-validation.yml)
- [.github/workflows/lint-code.yml](.github/workflows/lint-code.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mcp-live-smoke.yml](.github/workflows/mcp-live-smoke.yml)
- [.github/workflows/pro-bundle-freshness.yml](.github/workflows/pro-bundle-freshness.yml)
- [.github/workflows/proto-check.yml](.github/workflows/proto-check.yml)
- [.github/workflows/publish-go.yml](.github/workflows/publish-go.yml)
- [.github/workflows/publish-python.yml](.github/workflows/publish-python.yml)
- [.github/workflows/publish-ruby.yml](.github/workflows/publish-ruby.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/test-linux-app.yml](.github/workflows/test-linux-app.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [e2e/investments-panel.spec.ts](e2e/investments-panel.spec.ts)
- [e2e/keyword-spike-flow.spec.ts](e2e/keyword-spike-flow.spec.ts)
- [e2e/map-harness.spec.ts](e2e/map-harness.spec.ts)
- [index.html](index.html)
- [playwright.config.ts](playwright.config.ts)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [scripts/mcp-live-smoke.mjs](scripts/mcp-live-smoke.mjs)
- [src/bootstrap/chunk-reload.ts](src/bootstrap/chunk-reload.ts)
- [src/components/InvestmentsPanel.ts](src/components/InvestmentsPanel.ts)
- [src/config/gulf-fdi.ts](src/config/gulf-fdi.ts)
- [src/services/investments-focus.ts](src/services/investments-focus.ts)
- [tests/ci-workflow-coverage.test.mts](tests/ci-workflow-coverage.test.mts)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/energy-variant-atlas-guard.test.mts](tests/energy-variant-atlas-guard.test.mts)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose & Scope

This document describes the testing infrastructure and quality assurance practices implemented in the World Monitor codebase. It covers automated configuration validation, end-to-end (E2E) browser testing, security policy enforcement, and runtime routing guardrails. The system uses a hybrid testing approach with Node.js-based configuration tests and Playwright-driven browser integration harnesses.

For information about the build system and deployment pipeline, see [Build System & Vite Configuration](). For production deployment configuration, see [Deployment & Infrastructure]().

---

## Test Infrastructure Overview

World Monitor implements a **multi-tier testing architecture** integrated into the CI/CD pipeline.

1.  **Node.js Test Suite** (`tests/` directory): Fast, synchronous validation of configuration files, security policies, and deployment settings using the native `node:test` runner [tests/deploy-config.test.mjs:1-5]().
2.  **Browser E2E Harnesses** (`e2e/` directory): Playwright-based suites that validate map rendering, layer visibility, and desktop-specific runtime behaviors [e2e/map-harness.spec.ts:1-10]().
3.  **CI Automation** (`.github/workflows/`): Automated checks for type safety, linting, and version synchronization [ .github/workflows/typecheck.yml:1-10](), [ .github/workflows/lint-code.yml:1-10]().
4.  **Deployment Gates**: A central gatekeeper workflow (`deploy-gate.yml`) that aggregates results from 13+ specialized check jobs (including `consumer-prices`, `convex-tests`, and `resilience-validation-smoke`) before allowing a deployment to proceed [.github/workflows/deploy-gate.yml:25-35]().

### Quality Pipeline Data Flow

```mermaid
graph TB
    subgraph "CI_Quality_Gates"
        TypeCheck["typecheck.yml"]
        LintCode["lint-code.yml"]
        TestRunner["test.yml"]
        DeployGate["deploy-gate.yml"]
    end

    subgraph "Validation_Suites"
        ConfigTests["deploy-config.test.mjs"]
        MapHarness["map-harness.spec.ts"]
        ResilienceVal["resilience-validation-smoke"]
    end

    subgraph "Code_Entities"
        VercelConfig["vercel.json"]
        ViteConfig["vite.config.ts"]
        RuntimeService["src/services/runtime.ts"]
        DeckGL["DeckGLMap instance"]
    end

    TypeCheck -->|"npm run typecheck"| RuntimeService
    LintCode -->|"npm run lint"| VercelConfig
    TestRunner --> ConfigTests
    TestRunner --> MapHarness
    
    ConfigTests -->|"Asserts"| VercelConfig
    ConfigTests -->|"Asserts"| ViteConfig
    MapHarness -->|"Inspects"| DeckGL
    
    ConfigTests --> DeployGate
    MapHarness --> DeployGate
    ResilienceVal --> DeployGate
```

**Sources:** [tests/deploy-config.test.mjs:1-17](), [e2e/map-harness.spec.ts:1-132](), [.github/workflows/deploy-gate.yml:25-35]()

---

## Configuration & Deployment Tests

### Deployment Guardrails (`deploy-config.test.mjs`)

The configuration test suite ensures that deployment settings in `vercel.json` and `vite.config.ts` align with security and performance requirements. It uses `sourceToRegExp` to simulate Vercel's path matching logic and verify effective headers [tests/deploy-config.test.mjs:74-118]().

#### Cache Policy Validation
The test suite enforces strict cache-control headers to prevent stale HTML entry points while allowing long-term caching for immutable assets.

| Target Path | Required Header | Purpose |
| :--- | :--- | :--- |
| `/index.html` | `no-cache, no-store, must-revalidate` | Ensure users always get the latest entry point [tests/deploy-config.test.mjs:110-118](), [vercel.json:52-53]() |
| `/assets/(.*)` | `public, max-age=31536000, immutable` | Leverage CDN for hashed static files [tests/deploy-config.test.mjs:60-64]() |
| `.well-known/(.*)` | `public, max-age=3600` | Standard TTL for discovery files [vercel.json:107-108]() |

#### PWA & Precache Safety
To prevent "zombie" versions of the app, the test suite ensures that HTML files are **never** included in the PWA precache glob. It validates that the `vite.config.ts` setup for `VitePWA` correctly handles `LAZY_HTML_PRELOAD_CHUNKS` to avoid eager-loading heavy WebGL dependencies like `maplibre` or `deck-stack` [vite.config.ts:70-84]().

**Sources:** [tests/deploy-config.test.mjs:17-46](), [vercel.json:52-123](), [vite.config.ts:70-84]()

---

## Security Validation

### Security Header Guardrails
The test suite validates the presence and configuration of critical security headers. These are mirrored in the Nginx configuration for Docker deployments to ensure parity [docker/nginx-security-headers.conf:1-15]().

1.  **Permissions-Policy**: Disables 15+ browser APIs including `camera`, `microphone`, and `hid`, while delegating `autoplay` and `payment` to specific origins like YouTube and Dodo Payments [docker/nginx-security-headers.conf:13]().
2.  **Content-Security-Policy (CSP)**:
    *   **Nonce-Based Trust**: Uses `wm-static-bootstrap` as a static nonce for critical initialization scripts [vite.config.ts:21](), [public/pro/index.html:12]().
    *   **Strict Dynamic**: Enforces `strict-dynamic` in the `script-src` directive, requiring hashes for inline scripts not protected by the static nonce [tests/deploy-config.test.mjs:139-145]().
    *   **Frame Ancestors**: Restricts framing to `self` and the World Monitor domain family (tech, finance, etc.) to prevent clickjacking [docker/nginx-security-headers.conf:14]().

#### Integrity Sync
The test suite `getInlineScriptHashTokens` function scans `index.html` and other entry points to ensure every `<script>` tag either has the trusted nonce or a corresponding SHA-256 hash in the CSP header [tests/deploy-config.test.mjs:139-145]().

**Sources:** [tests/deploy-config.test.mjs:139-145](), [docker/nginx-security-headers.conf:1-15](), [vite.config.ts:21]()

---

## End-to-End Testing Harnesses

### Map Rendering Harness (`map-harness.spec.ts`)

The map harness uses Playwright to load a specialized test page and interact with a global `__mapHarness` object. It is used to verify the integrity of the 45+ map layers.

```mermaid
sequenceDiagram
    participant Playwright
    participant Harness as window.__mapHarness
    participant DeckGL as DeckGLMap Instance

    Playwright->>Harness: seedAllDynamicData()
    Harness->>DeckGL: Inject synthetic markers (AIS/ADS-B)
    Playwright->>Harness: setZoom(5)
    Playwright->>Harness: getDeckLayerSnapshot()
    Harness->>DeckGL: buildLayers()
    DeckGL-->>Harness: Layer array (GeoJson/Icon/Arc)
    Harness-->>Playwright: {id: string, dataCount: number}[]
    Playwright->>Playwright: expect(dataCount).toBeGreaterThan(0)
```

**Key Validation Features:**
*   **Layer Count Verification**: Ensures every renderable layer for the current variant contains non-empty visual data [e2e/map-harness.spec.ts:217-245]().
*   **Variant Consistency**: Verifies that build-time constants from `VARIANT_META` are correctly applied to the runtime environment [vite.config.ts:9-14]().

**Sources:** [e2e/map-harness.spec.ts:1-250](), [vite.config.ts:9-14]()

---

## CI/CD Quality Workflow

The World Monitor pipeline enforces quality through cascading checks in GitHub Actions, managed by the `Deploy Gate` [.github/workflows/deploy-gate.yml:1-10]().

### Required PR Smoke Gates
The `gate` job in `deploy-gate.yml` requires the following 13 jobs to pass before a PR is considered "clean":
1.  `unit`: Standard unit tests.
2.  `variant-smoke-full`: Build and smoke test of the "full" app variant.
3.  `resilience-validation-smoke`: Validates the Country Resilience Index scoring engine.
4.  `consumer-prices`: Tests the economic scraping and product matching pipeline.
5.  `security-audit`: Runs `npm audit` and internal security policy checks.
6.  `typecheck`: Full TypeScript verification [.github/workflows/deploy-gate.yml:25-35]().

### Desktop Build Validation
Desktop-specific quality is handled via `build-desktop.yml`, which performs:
*   **Version Consistency**: Runs `npm run version:check` to ensure `package.json` matches Tauri's `conf.json` [.github/workflows/build-desktop.yml:112-113]().
*   **Code Signing**: Conditional signing for macOS using Apple Developer Certificates [.github/workflows/build-desktop.yml:149-186]().
*   **Runtime Bundling**: Verifies the bundled Node.js sidecar payload for the local API server [.github/workflows/build-desktop.yml:122-132]().

**Sources:** [.github/workflows/deploy-gate.yml:25-55](), [.github/workflows/build-desktop.yml:112-186]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/_rss-allowed-domains.js](api/_rss-allowed-domains.js)
- [api/rss-proxy.js](api/rss-proxy.js)
- [public/offline.html](public/offline.html)
- [scripts/shared/rss-allowed-domains.json](scripts/shared/rss-allowed-domains.json)
- [scripts/shared/source-tiers.json](scripts/shared/source-tiers.json)
- [scripts/sync-offline-translations.mjs](scripts/sync-offline-translations.mjs)
- [scripts/translate-locales.mjs](scripts/translate-locales.mjs)
- [server/worldmonitor/news/v1/_feeds.ts](server/worldmonitor/news/v1/_feeds.ts)
- [shared/rss-allowed-domains.json](shared/rss-allowed-domains.json)
- [shared/source-tiers.json](shared/source-tiers.json)
- [src/config/feeds.ts](src/config/feeds.ts)
- [src/locales/ar.json](src/locales/ar.json)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/el.json](src/locales/el.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/fr.json](src/locales/fr.json)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/nl.json](src/locales/nl.json)
- [src/locales/pl.json](src/locales/pl.json)
- [src/locales/pt.json](src/locales/pt.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/sv.json](src/locales/sv.json)
- [src/locales/th.json](src/locales/th.json)
- [src/locales/tr.json](src/locales/tr.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh.json](src/locales/zh.json)
- [src/services/i18n.ts](src/services/i18n.ts)

</details>



This page documents the i18n system: the locale file structure, supported languages, service initialization, and the `t()` lookup function. It also covers Arabic RTL support, the translation workflow, and how regional feeds are handled in the news system.

---

## Overview

The application uses [i18next](https://www.i18next.com/) with the `i18next-browser-languagedetector` plugin. English is bundled eagerly at build time and serves as the fallback locale. All other languages are lazy-loaded on demand. The i18n system is designed to handle geopolitical nuances, such as state-affiliated media risk profiles and region-specific news feeds.

---

## Supported Languages

The `src/locales/` directory contains one JSON file per language. The system supports 12+ primary languages.

| Code | Language | Script | Direction | File Path |
|------|----------|--------|-----------|-----------|
| `en` | English | Latin | LTR | [src/locales/en.json:1-5]() |
| `fr` | French | Latin | LTR | [src/locales/fr.json:1-5]() |
| `de` | German | Latin | LTR | [src/locales/de.json:1-5]() |
| `es` | Spanish | Latin | LTR | [src/locales/es.json:1-5]() |
| `it` | Italian | Latin | LTR | [src/locales/it.json:1-5]() |
| `pl` | Polish | Latin | LTR | [src/locales/pl.json:1-5]() |
| `pt` | Portuguese | Latin | LTR | [src/locales/pt.json:1-5]() |
| `nl` | Dutch | Latin | LTR | [src/locales/nl.json:1-5]() |
| `sv` | Swedish | Latin | LTR | [src/locales/sv.json:1-5]() |
| `ru` | Russian | Cyrillic | LTR | [src/locales/ru.json:1-5]() |
| `ar` | Arabic | Arabic | **RTL** | [src/locales/ar.json:1-5]() |
| `zh` | Chinese | Han | LTR | [src/locales/zh.json:1-5]() |

**Sources:** [src/locales/en.json:1-5](), [src/locales/fr.json:1-5](), [src/locales/sv.json:1-5](), [src/locales/pt.json:1-5](), [src/locales/nl.json:1-5](), [src/locales/it.json:1-5](), [src/locales/es.json:1-5](), [src/locales/ar.json:1-5](), [src/locales/pl.json:1-5]()

---

## Locale File Structure

Each locale file is a single JSON object. The keys represent namespaces for different UI segments.

**Top-level namespace map:**

| Namespace | Purpose |
|-----------|---------|
| `shell` | Application title and metadata [src/locales/en.json:2-8]() |
| `widgets` | AI Widget Builder strings and examples [src/locales/en.json:9-70]() |
| `countryBrief` | Country intelligence modal strings, levels, and trends [src/locales/en.json:71-166]() |
| `panels` | Panel display names (e.g., `strategicPosture`, `cii`) [src/locales/nl.json:2-109]() |
| `commands` | Command palette categories and tips [src/locales/nl.json:110-196]() |

**Diagram: Locale File Namespace Hierarchy**

```mermaid
graph TD
  enJson["src/locales/en.json"]

  enJson --> NS_shell["shell"]
  enJson --> NS_widgets["widgets"]
  enJson --> NS_countryBrief["countryBrief"]
  enJson --> NS_panels["panels"]
  enJson --> NS_commands["commands"]

  NS_widgets --> W_examples["examples"]
  NS_widgets --> W_pro["proExamples"]

  NS_countryBrief --> CB_signals["signals"]
  NS_countryBrief --> CB_infra["infra"]
  NS_countryBrief --> CB_levels["levels"]
  NS_countryBrief --> CB_china["china"]

  NS_commands --> CMD_tips["tips"]
  NS_commands --> CMD_labels["labels"]
```

**Sources:** [src/locales/en.json:1-166](), [src/locales/nl.json:2-196](), [src/locales/fr.json:2-170]()

---

## Service Initialization & Data Flow

The i18n system manages the transition from natural language selection to code-level string resolution.

**Diagram: Language Space to Code Entity Space Mapping**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserSelect["User selects 'Français'"]
        BrowserLang["navigator.language (e.g. 'nl-BE')"]
    end

    subgraph "Code Entity Space"
        I18nSvc["src/services/i18n.ts"]
        LangDetector["i18next-browser-languagedetector"]
        T_Fn["t() function"]
        JsonRes["src/locales/fr.json"]
        
        subgraph "UI Consumption"
            PanelComp["Panel.tsx"]
            BriefModal["CountryBriefModal.tsx"]
        end
    end

    UserSelect --> I18nSvc
    BrowserLang --> LangDetector
    LangDetector --> I18nSvc
    I18nSvc -->|"Dynamic Import"| JsonRes
    JsonRes --> T_Fn
    T_Fn -->|"t('panels.liveNews')"| PanelComp
    T_Fn -->|"t('countryBrief.identifying')"| BriefModal
```

**Sources:** [src/locales/fr.json:3-3](), [src/locales/nl.json:2-109](), [src/locales/en.json:72-72]()

---

## Geopolitical Localization & News Feeds

Localization extends beyond UI strings into data sourcing. The news system uses locale-aware RSS queries to ensure high-quality regional coverage.

### Regional News Feeds
The `VARIANT_FEEDS` configuration uses `gnLocale` to target specific Google News editions for regional publishers [server/worldmonitor/news/v1/_feeds.ts:15-16]().
- **German:** `Tagesschau` uses `lang: 'de'` [server/worldmonitor/news/v1/_feeds.ts:45-45]().
- **Hungarian:** Feeds like `Telex` and `Index.hu` are tagged with `lang: 'hu'` [server/worldmonitor/news/v1/_feeds.ts:50-57]().
- **Arabic:** `BBC Persian` is tagged with `lang: 'fa'` [server/worldmonitor/news/v1/_feeds.ts:69-69]().

### Propaganda Risk Classification
The system tracks `PropagandaRisk` levels for international sources [src/config/feeds.ts:111-122]().
- **High Risk:** State-controlled media like `Xinhua` (China) and `TASS` (Russia) [src/config/feeds.ts:126-127]().
- **Medium Risk:** State-affiliated sources like `Al Jazeera` (Qatar) [src/config/feeds.ts:138-138]().

**Diagram: News Source Localization Flow**

```mermaid
flowchart LR
    subgraph "Source Configuration"
        FeedsTS["src/config/feeds.ts"]
        ServerFeeds["server/worldmonitor/news/v1/_feeds.ts"]
    end

    subgraph "Processing"
        RssProxy["api/rss-proxy.js"]
        RiskProfile["PropagandaRisk"]
    end

    ServerFeeds -->|"lang: 'de'"| RssProxy
    FeedsTS -->|"SOURCE_PROPAGANDA_RISK"| RiskProfile
    RssProxy -->|"Fetch"| RegionalPublisher["Regional Publisher (e.g. Tagesschau)"]
```

**Sources:** [server/worldmonitor/news/v1/_feeds.ts:15-69](), [src/config/feeds.ts:111-138](), [api/rss-proxy.js:1-90]()

---

## RTL Considerations (Arabic)

Arabic (`ar`) requires layout mirroring. When the `ar` locale is active:
1. `document.documentElement.dir` is set to `rtl`.
2. The UI uses the `ar.json` definitions for specific components like the `instabilityIndex` [src/locales/ar.json:9-9]() and `militaryActivity` [src/locales/ar.json:79-79]().
3. Time strings are localized using the `timeAgo` namespace (e.g., `{{count}}د مضت` for minutes) [src/locales/ar.json:44-44]().

**Sources:** [src/locales/ar.json:9-79]()

---

## Translation Workflow

1. **Interpolation:** Strings use `{{count}}` or `{{country}}` for dynamic data [src/locales/en.json:115-117]().
2. **Pluralization:** Some keys support plural forms, such as `activeDisruptions_one` vs `activeDisruptions_few` in the China snapshot [src/locales/pl.json:154-156]().
3. **Fallback:** If a key is missing in a specific locale (e.g., `it.json`), the system falls back to the definition in `en.json`.

**Sources:** [src/locales/en.json:115-117](), [src/locales/pl.json:154-156]()

---

# Page: User Features & Interactions

# User Features & Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/og-story.js](api/og-story.js)
- [api/og-story.test.mjs](api/og-story.test.mjs)
- [api/story.js](api/story.js)
- [server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts](server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts)
- [src/app/app-context.ts](src/app/app-context.ts)
- [src/app/country-intel.ts](src/app/country-intel.ts)
- [src/components/CountryBriefPage.ts](src/components/CountryBriefPage.ts)
- [src/components/CountryBriefPanel.ts](src/components/CountryBriefPanel.ts)
- [src/components/CountryDeepDivePanel.ts](src/components/CountryDeepDivePanel.ts)
- [src/components/ResilienceWidget.ts](src/components/ResilienceWidget.ts)
- [src/components/resilience-widget-utils.ts](src/components/resilience-widget-utils.ts)
- [src/services/country-instability.ts](src/services/country-instability.ts)
- [src/services/meta-tags.ts](src/services/meta-tags.ts)
- [src/services/story-share.ts](src/services/story-share.ts)
- [src/styles/country-deep-dive.css](src/styles/country-deep-dive.css)
- [src/utils/supplier-route-risk.ts](src/utils/supplier-route-risk.ts)
- [tests/country-evidence-bundle-export.test.mts](tests/country-evidence-bundle-export.test.mts)
- [tests/dashboard-critical-css.test.mjs](tests/dashboard-critical-css.test.mjs)
- [tests/energy-variant-renewable-guard.test.mts](tests/energy-variant-renewable-guard.test.mts)
- [tests/helpers/country-deep-dive-panel-harness.mjs](tests/helpers/country-deep-dive-panel-harness.mjs)
- [tests/live-news-panel-guard.test.mts](tests/live-news-panel-guard.test.mts)
- [tests/meta-tags.test.mts](tests/meta-tags.test.mts)
- [tests/multi-sector-cost-shock.test.mjs](tests/multi-sector-cost-shock.test.mjs)
- [tests/panel-layout-dynamic-import-guard.test.mts](tests/panel-layout-dynamic-import-guard.test.mts)
- [tests/resilience-country-brief.test.mjs](tests/resilience-country-brief.test.mjs)
- [tests/resilience-widget.test.mts](tests/resilience-widget.test.mts)
- [tests/supplier-route-risk.test.mjs](tests/supplier-route-risk.test.mjs)
- [tests/tech-readiness-variant-gate.test.mts](tests/tech-readiness-variant-gate.test.mts)
- [tests/threat-timeline-panel.test.mts](tests/threat-timeline-panel.test.mts)

</details>



## Purpose & Scope

This document covers the user-facing features and interaction patterns in World Monitor, including the global search system, country intelligence briefings, settings management, and sharing capabilities. It focuses on how user actions are captured, routed, and processed through the application's manager layer.

For detailed information about specific subsystems:
- Country intelligence features → see [Country Intelligence & Briefings](#14.1)
- URL state management and sharing → see [Story Sharing & Deep Links](#14.2)
- Modal components and overlays → see [Modals & Overlays](#14.3)
- Panel-level interactions → see [Panel System](#5)
- Map-specific interactions → see [Map Interactions & State Management](#4.3)

---

## User Interaction Architecture

World Monitor implements a **manager-based interaction architecture** where user actions are captured by the `EventHandlerManager` and delegated to specialized managers. This design centralizes event handling while maintaining separation of concerns across different feature domains.

### System Interaction Flow
The following diagram maps user interface triggers to the underlying code entities that manage them.

```mermaid
graph TB
    User["User Actions<br/>(click, keyboard, touch)"]
    
    subgraph "Event Capture Layer"
        HeaderControls["Header Controls<br/>.search-btn, .settings-btn"]
        MapControls["Map Controls<br/>onCountryClicked(), onMapContextMenu()"]
        PanelControls["Panel Controls<br/>.panel-close-btn, .panel-sort-btn"]
        KeyboardShortcuts["Keyboard Shortcuts<br/>Cmd+K, Escape"]
    end
    
    subgraph "EventHandlerManager"
        EventRouter["Event Router<br/>setupEventListeners()"]
        URLSync["URL State Sync<br/>syncUrlState()"]
    end
    
    subgraph "Feature Managers"
        SearchMgr["SearchManager<br/>openSearchModal()"]
        CountryMgr["CountryIntelManager<br/>openCountryBriefByCode()"]
        DataLoader["DataLoaderManager<br/>loadAllData()"]
        PanelLayout["PanelLayoutManager<br/>togglePanel()"]
    end
    
    subgraph "UI Components"
        SearchModal["SearchModal"]
        CountryBrief["CountryDeepDivePanel<br/>(CountryBriefPage)"]
        UnifiedSettings["UnifiedSettings"]
        SignalModal["SignalModal"]
        FindingsBadge["IntelligenceFindingsBadge"]
    end
    
    User --> HeaderControls
    User --> MapControls
    User --> PanelControls
    User --> KeyboardShortcuts
    
    HeaderControls --> EventRouter
    MapControls --> EventRouter
    PanelControls --> EventRouter
    KeyboardShortcuts --> EventRouter
    
    EventRouter --> SearchMgr
    EventRouter --> CountryMgr
    EventRouter --> DataLoader
    EventRouter --> PanelLayout
    EventRouter --> URLSync
    
    SearchMgr --> SearchModal
    CountryMgr --> CountryBrief
    EventRouter --> UnifiedSettings
    EventRouter --> SignalModal
    EventRouter --> FindingsBadge
```

**Sources:**
- [src/app/app-context.ts:87-100]()
- [src/app/country-intel.ts:124-151]()
- [src/components/CountryDeepDivePanel.ts:101-152]()

---

## Primary User Features

### 1. Country Intelligence System
The `CountryIntelManager` serves as the orchestration layer for the "Deep Dive" experience. It aggregates data from the `country-instability` service (CII scores), `signal-aggregator`, and `related-assets` (infrastructure) to populate the `CountryDeepDivePanel`.

| Feature | Code Entity | Description |
|:---|:---|:---|
| **CII Score** | `CountryScore` | Real-time instability index based on 20+ data types including protests, strikes, and military activity [src/services/country-instability.ts:17-27](). |
| **Deep Dive Panel** | `CountryDeepDivePanel` | Full-screen interactive panel containing signals, news, and military summaries [src/components/CountryDeepDivePanel.ts:101-138](). |
| **Geo-Trigger** | `openCountryBriefByCode` | Resolves country selection to an interactive brief, tracking selection via analytics [src/app/country-intel.ts:126-136](). |
| **Learning Mode** | `isInLearningMode()` | 15-minute period where system calibrates baselines if cached scores are unavailable [src/services/country-instability.ts:143-154](). |
| **Resilience Widget** | `ResilienceWidget` | Visualizes a country's 6-domain resilience score within the deep dive [src/components/ResilienceWidget.ts:45-72](). |

**Sources:**
- [src/app/country-intel.ts:105-151]()
- [src/services/country-instability.ts:17-154]()
- [src/components/CountryDeepDivePanel.ts:101-152]()
- [src/components/ResilienceWidget.ts:45-138]()

### 2. Intelligence Findings & Signals
Users interact with automated intelligence findings via specialized modals and badges. These components surface anomalies detected by the backend and correlation engine.

- **Signal Detail**: The `SignalModal` (accessed via the manager) provides context for specific intelligence findings [src/app/app-context.ts:87-88]().
- **Country Signals**: The `CountryDeepDivePanel` displays a breakdown of signals by severity (Critical, High, Medium, Low) and type (Military, Protest, Cyber, etc.) [src/components/CountryBriefPanel.ts:35-48]().
- **Pro Gating**: Certain advanced intelligence features, like national debt or detailed trade exposure, are gated behind Pro entitlements via `hasPremiumAccess` [src/components/CountryDeepDivePanel.ts:18-20]().

**Sources:**
- [src/app/app-context.ts:87-91]()
- [src/components/CountryBriefPanel.ts:35-48]()
- [src/components/CountryDeepDivePanel.ts:18-22]()

### 3. Story Sharing & Deep Links
World Monitor supports generating visual summaries and sharing state via URLs.

```mermaid
graph LR
    Brief["CountryDeepDivePanel"]
    ShareHandler["onShareStory()"]
    OGGenerator["og-story.js"]
    DeepLink["URL ?c=CODE"]
    
    Brief -- "Click Share" --> ShareHandler
    ShareHandler -- "Request" --> OGGenerator
    OGGenerator -- "SVG Preview" --> User["Social Media Card"]
    User -- "Click" --> DeepLink
    DeepLink -- "Init" --> Brief
```

- **OG Image Generation**: A standalone Vercel function `og-story.js` generates dynamic SVG images for social previews based on country code and instability level [api/og-story.js:33-58]().
- **Deep Links**: The application uses URL parameters (e.g., `?c=UA`) to allow users to share a specific country's intelligence view directly [src/components/CountryBriefPage.ts:101-102]().
- **Exporting**: Users can export intelligence data in Markdown, JSON, or CSV formats for external reporting [src/components/CountryBriefPage.ts:15-16]().

**Sources:**
- [api/og-story.js:7-58]()
- [src/components/CountryBriefPage.ts:97-108]()
- [src/components/CountryDeepDivePanel.ts:52-53]()

---

## Page Hierarchy
- [Country Intelligence & Briefings](#14.1) — Detailed documentation of `CountryIntelManager`, `CountryDeepDivePanel`, and the `ResilienceWidget`.
- [Story Sharing & Deep Links](#14.2) — Technical details of URL state management and the `og-story` generation service.
- [Modals & Overlays](#14.3) — Documentation for `SignalModal`, `SearchModal`, and modal state management.

---

# Page: Country Intelligence & Briefings

# Country Intelligence & Briefings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/_shared/redis.ts](server/_shared/redis.ts)
- [server/worldmonitor/economic/v1/get-fred-series-batch.ts](server/worldmonitor/economic/v1/get-fred-series-batch.ts)
- [server/worldmonitor/intelligence/v1/_country-brief-context.ts](server/worldmonitor/intelligence/v1/_country-brief-context.ts)
- [server/worldmonitor/intelligence/v1/_shared.ts](server/worldmonitor/intelligence/v1/_shared.ts)
- [server/worldmonitor/intelligence/v1/classify-event.ts](server/worldmonitor/intelligence/v1/classify-event.ts)
- [server/worldmonitor/intelligence/v1/deduct-situation.ts](server/worldmonitor/intelligence/v1/deduct-situation.ts)
- [server/worldmonitor/intelligence/v1/deduction-prompt.ts](server/worldmonitor/intelligence/v1/deduction-prompt.ts)
- [server/worldmonitor/intelligence/v1/get-country-intel-brief.ts](server/worldmonitor/intelligence/v1/get-country-intel-brief.ts)
- [server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts](server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts)
- [src/app/app-context.ts](src/app/app-context.ts)
- [src/app/country-intel.ts](src/app/country-intel.ts)
- [src/components/CountryBriefPage.ts](src/components/CountryBriefPage.ts)
- [src/components/CountryBriefPanel.ts](src/components/CountryBriefPanel.ts)
- [src/components/CountryDeepDivePanel.ts](src/components/CountryDeepDivePanel.ts)
- [src/components/ResilienceWidget.ts](src/components/ResilienceWidget.ts)
- [src/components/resilience-widget-utils.ts](src/components/resilience-widget-utils.ts)
- [src/config/countries.ts](src/config/countries.ts)
- [src/config/ports.ts](src/config/ports.ts)
- [src/config/tech-geo.ts](src/config/tech-geo.ts)
- [src/services/country-instability.ts](src/services/country-instability.ts)
- [src/services/positive-classifier.ts](src/services/positive-classifier.ts)
- [src/styles/country-deep-dive.css](src/styles/country-deep-dive.css)
- [src/utils/news-context.ts](src/utils/news-context.ts)
- [src/utils/supplier-route-risk.ts](src/utils/supplier-route-risk.ts)
- [tests/country-evidence-bundle-export.test.mts](tests/country-evidence-bundle-export.test.mts)
- [tests/country-intel-brief-cache-key.test.mjs](tests/country-intel-brief-cache-key.test.mjs)
- [tests/deduct-situation-edge-budget.test.mjs](tests/deduct-situation-edge-budget.test.mjs)
- [tests/deduction-prompt.test.mjs](tests/deduction-prompt.test.mjs)
- [tests/fred-series-batch.test.mts](tests/fred-series-batch.test.mts)
- [tests/helpers/country-deep-dive-panel-harness.mjs](tests/helpers/country-deep-dive-panel-harness.mjs)
- [tests/multi-sector-cost-shock.test.mjs](tests/multi-sector-cost-shock.test.mjs)
- [tests/news-digest-timeout-budget.test.mts](tests/news-digest-timeout-budget.test.mts)
- [tests/redis-caching.test.mjs](tests/redis-caching.test.mjs)
- [tests/resilience-country-brief.test.mjs](tests/resilience-country-brief.test.mjs)
- [tests/resilience-widget.test.mts](tests/resilience-widget.test.mts)
- [tests/supplier-route-risk.test.mjs](tests/supplier-route-risk.test.mjs)

</details>



The country intelligence system provides detailed country-specific analysis through a modal overlay triggered by map clicks or search. The system resolves geographic coordinates to country codes, aggregates signals from multiple data sources, calculates the Country Instability Index (CII), and generates AI-powered intelligence briefings. Core implementation spans `CountryIntelManager` (orchestration), `CountryDeepDivePanel` (UI rendering), and `CountryTimeline` (temporal visualization).

**Key Components:**
- `CountryIntelManager` at [src/app/country-intel.ts:105]() - Orchestrates data fetching and modal lifecycle.
- `CountryDeepDivePanel` at [src/components/CountryDeepDivePanel.ts:101]() - The primary "Deep Dive" modal UI with multi-section data rendering.
- `CountryBriefPage` at [src/components/CountryBriefPage.ts:27]() - A full-page briefing implementation with export capabilities.
- `CountryTimeline` at [src/components/CountryTimeline.ts:18]() - D3-based event timeline visualization.

---

## Component Architecture

`CountryIntelManager` acts as the controller for country-specific intelligence. It mediates between the map interface and the data layer, populating the `CountryDeepDivePanel` (or the `CountryBriefPage` variant) with aggregated signals.

**Component relationships and data dependencies**

```mermaid
graph TD
  App["App\n(src/app/app-context.ts)"]
  CIM["CountryIntelManager\n(src/app/country-intel.ts)"]
  
  CDDP["CountryDeepDivePanel\n(src/components/CountryDeepDivePanel.ts)"]
  CBP["CountryBriefPage\n(src/components/CountryBriefPage.ts)"]
  RW["ResilienceWidget\n(src/components/ResilienceWidget.ts)"]
  
  MapContainer["MapContainer\n(src/components/MapContainer.ts)"]
  
  IntelSvc["IntelligenceServiceClient\n(src/app/country-intel.ts:67)"]
  TradeSvc["TradeServiceClient\n(src/app/country-intel.ts:67)"]
  CII["getCountryData\n(src/services/country-instability.ts:30)"]
  
  App -->|"instantiates"| CIM
  CIM -->|"manages"| CDDP
  CIM -->|"manages"| CBP
  
  CDDP -->|"lazy loads"| RW
  
  MapContainer -->|"onCountryClicked"| CIM
  
  CIM -->|"fetches risk"| CII
  CIM -->|"fetches brief"| IntelSvc
  CIM -->|"fetches trade"| TradeSvc
```

Sources: [src/app/country-intel.ts:105-151](), [src/components/CountryDeepDivePanel.ts:101-150](), [src/app/app-context.ts:59-124]()

---

## CountryIntelManager

`CountryIntelManager` implements the `AppModule` interface. It is responsible for the transition from a spatial coordinate (lat/lon) to a country-specific data context.

### Lifecycle & Initialization
During `init()`, the manager sets up the country intelligence environment and registers an `authUnsubscribe` listener to refetch PRO-gated sections (like national debt or sanctions) when a user's entitlement status changes.

| Method | Behavior | Code Reference |
|---|---|---|
| `init()` | Subscribes to framework changes and auth state transitions. | [src/app/country-intel.ts:124-151]() |
| `openCountryBriefByCode()` | Orchestrates parallel fetching of news, economic indicators, and AI briefings. | [src/app/country-intel.ts:208-285]() |
| `fetchProSections()` | Triggers fetching of Comtrade data, sanctions, and tariffs for entitled users. | [src/app/country-intel.ts:474-510]() |

### Data Aggregation
The manager aggregates data into a `CountryIntelData` structure. This includes:
- **Military Posture**: Summaries of foreign presence and theater posture [src/app/country-intel.ts:544-570]().
- **China Macro**: Specialized data for China including policy and credit snapshots [src/app/country-intel.ts:646-670]().
- **Supply Chain**: Multi-sector exposure and cost shock analysis [src/app/country-intel.ts:446-472]().

Sources: [src/app/country-intel.ts:105-200](), [src/services/country-instability.ts:17-78]()

---

## Country Instability Index (CII)

The instability index is a composite score representing geopolitical risk. While the server is authoritative, the client maintains a legacy engine for local state recalculation.

### Scoring Model
The system tracks curated countries with specific baselines and monitors a wide array of event types.

| Component | Weight/Logic | Source |
|---|---|---|
| **Conflict** | Fatalities, UCDP status, and HAPI summaries. | [src/services/country-instability.ts:45-47]() |
| **Security** | Security advisories, GPS jamming, and AIS disruptions. | [src/services/country-instability.ts:58-65]() |
| **Information** | Internet outages and cyber threat levels. | [src/services/country-instability.ts:51-70]() |
| **Physical** | Seismology (earthquakes) and satellite fire counts. | [src/services/country-instability.ts:66-75]() |

### Learning Mode
If cached scores are unavailable, the system enters a "Learning Mode" for 15 minutes (`LEARNING_DURATION_MS`) to calibrate local data baselines.

Sources: [src/services/country-instability.ts:17-78](), [src/services/country-instability.ts:137-154]()

---

## CountryDeepDivePanel UI

The `CountryDeepDivePanel` provides a multi-sectioned interface for country intelligence. It features a specialized `ResilienceWidget` for high-fidelity economic and infrastructure risk analysis.

### Resilience Widget
The `ResilienceWidget` is a premium component that displays a country's resilience across 6 domains (Economic, Infrastructure, Energy, Social-Governance, Health-Food, Recovery).

- **Gating**: Non-pro users see a `LOCKED_PREVIEW` which is a blurred, non-interactive fixture [src/components/ResilienceWidget.ts:196-204]().
- **Confidence Scoring**: The widget displays "Coverage %" based on data freshness and imputation classes [src/components/resilience-widget-utils.ts:46-51]().
- **Dynamic Loading**: `CountryDeepDivePanel` lazy-imports the `ResilienceWidget` to keep the main bundle size small [tests/resilience-widget.test.mts:50-60]().

### UI Rendering Logic
The panel uses specialized CSS classes for state management:
- `.maximized`: Expands the panel to a 960px centered view with a 2-column grid [src/styles/country-deep-dive.css:28-60]().
- `.cdp-china-summary-group`: Specialized styling for China-specific macro indicators, with color-coding for stale or unavailable data [src/styles/country-deep-dive.css:259-274]().

Sources: [src/components/ResilienceWidget.ts:45-138](), [src/styles/country-deep-dive.css:1-340]()

---

## Data Flow: Briefing Generation

The AI "Intel Brief" is generated by the `IntelligenceServiceClient` and formatted for display using a specialized utility.

### Generation & Caching
Briefings are requested via `getCountryIntelBrief`. The `CountryIntelManager` tracks a `briefRequestToken` to prevent race conditions from overlapping requests [src/app/country-intel.ts:107](). Briefings can be returned from a server-side cache, indicated by the `cached` flag in the response [src/app/country-intel.ts:98-103]().

### Context and Formatting
The briefing includes:
- **Citations**: Interactive links to source news items or data points [src/components/CountryBriefPage.ts:150-161]().
- **Metadata**: Generation timestamp and a list of sources used for the synthesis [src/components/CountryBriefPage.ts:66-68]().

Sources: [src/app/country-intel.ts:208-250](), [src/components/CountryBriefPage.ts:60-161]()

---

## Export & Sharing

The intelligence modal provides multiple export paths to facilitate reporting and dissemination.

- **Markdown Export**: `exportCountryEvidenceMarkdown` generates a bundle of evidence for analysts [src/components/CountryDeepDivePanel.ts:52]().
- **JSON/CSV Export**: `CountryBriefPage` supports structured data exports via `exportCountryBriefJSON` and `exportCountryBriefCSV` [src/components/CountryBriefPage.ts:15]().
- **Deep Links**: Users can copy a direct URL to a specific country brief (e.g., `/?c=US`) to the clipboard [src/components/CountryBriefPage.ts:101-102]().

Sources: [src/components/CountryBriefPage.ts:98-148](), [src/components/CountryDeepDivePanel.ts:52-53]()

---

# Page: Story Sharing & Deep Links

# Story Sharing & Deep Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/og-story.js](api/og-story.js)
- [api/og-story.test.mjs](api/og-story.test.mjs)
- [api/story.js](api/story.js)
- [src/services/meta-tags.ts](src/services/meta-tags.ts)
- [src/services/story-share.ts](src/services/story-share.ts)
- [tests/dashboard-critical-css.test.mjs](tests/dashboard-critical-css.test.mjs)
- [tests/energy-variant-renewable-guard.test.mts](tests/energy-variant-renewable-guard.test.mts)
- [tests/live-news-panel-guard.test.mts](tests/live-news-panel-guard.test.mts)
- [tests/meta-tags.test.mts](tests/meta-tags.test.mts)
- [tests/panel-layout-dynamic-import-guard.test.mts](tests/panel-layout-dynamic-import-guard.test.mts)
- [tests/tech-readiness-variant-gate.test.mts](tests/tech-readiness-variant-gate.test.mts)
- [tests/threat-timeline-panel.test.mts](tests/threat-timeline-panel.test.mts)

</details>



## Purpose and Scope

This document describes the URL-based sharing and deep linking system in World Monitor. The system enables users to share specific application states through URLs, including country intelligence stories, map views, and layer configurations. Two primary sharing mechanisms exist:

1.  **Story Deep Links**: URL-based navigation to country-specific intelligence briefs with pre-loaded Country Instability Index (CII) scores, convergence data, and threat analysis.
2.  **Map State URLs**: Query parameter-based encoding of map viewport (latitude, longitude, zoom), enabled layers, time ranges, and selected countries.

## URL State Management Architecture

The application maintains two parallel URL state systems: map state synchronization and story deep links. Map state updates continuously as users interact with the UI, while story links are generated on-demand for sharing.

### URL State Synchronization Flow

```mermaid
graph TB
    UserAction["User modifies map/layers/view"]
    
    subgraph "Map State Tracking"
        OnStateChange["map.onStateChange()"]
        OnLayerChange["map.onLayerChange()"]
        OnCountrySelect["Country selected"]
        OnViewChange["View preset changed"]
    end
    
    subgraph "URL Sync (event-handlers.ts)"
        SyncUrlState["syncUrlState()"]
        GetShareUrl["getShareUrl()"]
        BuildMapUrl["buildMapUrl()"]
        DebounceSync["debounce 250ms"]
        HistoryReplace["history.replaceState()"]
    end
    
    subgraph "URL Parsing (urlState.ts)"
        ParseMapUrlState["parseMapUrlState()"]
        ExtractLayers["layers: MapLayers"]
        ExtractView["view: MapView"]
        ExtractCenter["lat, lon, zoom"]
        ExtractCountry["country code"]
        ExtractExpanded["expanded flag"]
    end
    
    subgraph "App Initialization (App.ts)"
        InitialUrlState["initialUrlState"]
        ApplyToMap["Apply to map center"]
        ApplyToLayers["Enable layers"]
        PendingDeepLink["pendingDeepLinkCountry"]
        OpenCountryBrief["Open country brief modal"]
    end
    
    UserAction --> OnStateChange
    UserAction --> OnLayerChange
    UserAction --> OnCountrySelect
    UserAction --> OnViewChange
    
    OnStateChange --> SyncUrlState
    OnLayerChange --> SyncUrlState
    OnCountrySelect --> SyncUrlState
    OnViewChange --> SyncUrlState
    
    SyncUrlState --> GetShareUrl
    GetShareUrl --> BuildMapUrl
    BuildMapUrl --> DebounceSync
    DebounceSync --> HistoryReplace
    
    InitialUrlState --> ParseMapUrlState
    ParseMapUrlState --> ExtractLayers
    ParseMapUrlState --> ExtractView
    ParseMapUrlState --> ExtractCenter
    ParseMapUrlState --> ExtractCountry
    ParseMapUrlState --> ExtractExpanded
    
    ExtractLayers --> ApplyToMap
    ExtractView --> ApplyToMap
    ExtractCenter --> ApplyToMap
    ExtractCountry --> PendingDeepLink
    ExtractExpanded --> PendingDeepLink
    PendingDeepLink --> OpenCountryBrief
```

Sources: [src/utils/urlState.ts:80-134](), [src/utils/urlState.ts:136-179]()

## Deep Linking System

Deep links enable direct navigation to country intelligence briefs or specific map states via URL query parameters.

### URL Patterns

**Story Deep Links**
The system uses a dedicated `/api/story` endpoint for social crawlers (bots), while real users are redirected to the SPA with equivalent parameters.

```
https://worldmonitor.app/api/story?c={code}&t={type}&s={score}&l={level}&ts={timestamp}
```

**Map State Links**
These parameters are parsed by `parseMapUrlState` during application bootstrap.

```
https://worldmonitor.app?lat={lat}&lon={lon}&zoom={zoom}&view={view}&layers={enabled}
https://worldmonitor.app?country={code}&expanded=1
```

Sources: [api/story.js:18-37](), [src/utils/urlState.ts:80-134]()

### Deep Link Generation

The `generateStoryDeepLink` function in `story-share.ts` constructs shareable URLs for country intelligence stories.

**Query Parameters**

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `c` | string | Yes | ISO 3166-1 alpha-2 country code (e.g., `US`, `RU`) |
| `t` | string | No | Story type (`ciianalysis`, `convergence`, `brief`) |
| `s` | number | No | CII score (0-100) |
| `l` | string | No | CII level (e.g., `critical`, `high`) |
| `ts` | string | Yes | Unix timestamp for cache busting |

Sources: [src/services/story-share.ts:19-35]()

### Map State URL Format

The `buildMapUrl` utility encodes the current map state into query parameters.

**Encoded Parameters**

| Parameter | Description | Example |
| :--- | :--- | :--- |
| `lat` / `lon` | Center coordinates (fixed to 4 decimals) | `38.9072`, `-77.0369` |
| `zoom` | Zoom level (fixed to 2 decimals) | `6.50` |
| `view` | Regional view preset | `america`, `mena`, `global` |
| `layers` | Comma-separated enabled layers or `none` | `conflicts,bases,hotspots` |
| `country` | Selected country code | `US` |
| `expanded` | Boolean flag for expanded brief UI | `1` |

Sources: [src/utils/urlState.ts:136-179]()

## Social Metadata & Bot Handling

World Monitor uses a dual-strategy for social sharing:
1.  **Bot Response**: `api/story.js` detects bots (TwitterBot, LinkedInBot, etc.) using a regex `BOT_UA` and serves a static HTML page with OpenGraph and Twitter meta tags [api/story.js:16-27]().
2.  **Dynamic OG Images**: `api/og-story.js` generates a dynamic SVG image (1200x630) representing the country's current intelligence state (CII score, level, and gauge).

### Dynamic OG Image (api/og-story.js)

The OG image generator creates a rich visual card containing:
*   **Country Name & Code**: Large typography and a bordered badge [api/og-story.js:101-108]().
*   **CII Score Gauge**: A semi-circle arc path calculated via `scoreAngle = (scoreNum / 100) * Math.PI` [api/og-story.js:53-56]().
*   **Instability Level**: A status pill colored according to the severity (`critical` = `#ef4444`, `high` = `#f97316`, `elevated` = `#eab308`, `normal` = `#22c55e`, `low` = `#3b82f6`) [api/og-story.js:15-26]().

Sources: [api/og-story.js:15-152](), [api/story.js:39-76]()

### Client-Side Meta Tag Updates

The `updateMetaTagsForStory` function dynamically updates the DOM's `<meta>` tags when a story is viewed in the SPA. This includes `og:title`, `og:image`, and `twitter:card` tags [src/services/meta-tags.ts:20-42](). It also stores the metadata in `sessionStorage` for persistence across the current session [src/services/meta-tags.ts:44-48]().

The `initMetaTags` function checks the URL on load; if the path is `/story` or contains a country parameter `c`, it triggers the story metadata update [src/services/meta-tags.ts:155-166]().

Sources: [src/services/meta-tags.ts:20-48](), [src/services/meta-tags.ts:155-166]()

## Social Sharing Logic

The `story-share.ts` service provides templates and URL generators for various social platforms.

### Share Text Templates
Platform-specific templates are defined in `shareTexts`, incorporating flag emojis via `toFlagEmoji` and dynamic data from `StoryData` [src/services/story-share.ts:71-106]().

| Platform | Features |
| :--- | :--- |
| **Twitter** | Includes flag, instability score/level, and critical threat counts [src/services/story-share.ts:72-76](). |
| **WhatsApp** | Uses bold markdown for score, trend, and threat counts [src/services/story-share.ts:78-85](). |
| **LinkedIn** | Formatted as a professional intelligence update with 24h change percentages [src/services/story-share.ts:87-94](). |
| **Telegram** | Uses bold markdown and specific emoji for signals [src/services/story-share.ts:96-105](). |

### Share URL Generation
The `getShareUrls` function returns a dictionary of intent URLs for Twitter, LinkedIn, Reddit, Facebook, WhatsApp, and Telegram [src/services/story-share.ts:109-121]().

Sources: [src/services/story-share.ts:71-121]()

## Implementation Details

### Validation and Sanitization
The system implements strict sanitization for incoming URL parameters to prevent injection or crashes:
*   `sanitizeCountryCode`: Validates that the code is exactly two uppercase letters [src/services/story-share.ts:8-11]().
*   `normalizeLevel`: Normalizes instability levels to a known allowlist, defaulting to `normal` [api/og-story.js:28-31]().
*   `parseStoryParams`: Validates the `type` parameter against a set of allowed values (`ciianalysis`, `crisisalert`, `dailybrief`, `marketfocus`) [src/services/meta-tags.ts:129-153]().

### Metadata Reset
When navigating away from a story to the main dashboard, `resetMetaTags()` restores the site's default title, description, and OG image defined in `VARIANT_META` [src/services/meta-tags.ts:51-71]().

Sources: [src/services/story-share.ts:8-11](), [api/og-story.js:28-31](), [src/services/meta-tags.ts:129-166]()

---

# Page: Modals & Overlays

# Modals & Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/textures/earth-blue-marble.jpg](public/textures/earth-blue-marble.jpg)
- [src/App.ts](src/App.ts)
- [src/app/event-handlers.ts](src/app/event-handlers.ts)
- [src/app/panel-layout.ts](src/app/panel-layout.ts)
- [src/app/search-manager.ts](src/app/search-manager.ts)
- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/DeckGLMap.ts](src/components/DeckGLMap.ts)
- [src/components/GlobeMap.ts](src/components/GlobeMap.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/Map.ts](src/components/Map.ts)
- [src/components/MapContainer.ts](src/components/MapContainer.ts)
- [src/components/MapPopup.ts](src/components/MapPopup.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SearchModal.ts](src/components/SearchModal.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/components/UnifiedSettings.ts](src/components/UnifiedSettings.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/config/commands.ts](src/config/commands.ts)
- [src/config/panels.ts](src/config/panels.ts)
- [src/config/variants/base.ts](src/config/variants/base.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/globe-render-settings.ts](src/services/globe-render-settings.ts)
- [src/services/index.ts](src/services/index.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/styles/main.css](src/styles/main.css)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/search-mobile-first-paint.test.mts](tests/search-mobile-first-paint.test.mts)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



This page documents the modal dialog and overlay systems in World Monitor, covering full-screen modals (search, settings, country briefs), map popups, and notification overlays.

---

## Modal System Architecture

World Monitor implements a layered modal system with distinct rendering strategies for desktop and mobile platforms. Modals are instantiated during application initialization and managed through the `AppContext` state container.

### Natural Language to Code Entity Space: Modals
The following diagram maps high-level UI concepts to their specific TypeScript implementations and management classes.

```mermaid
graph TB
    subgraph "AppContext_State [src/app/app-context.ts]"
        [SignalModalRef] --> "signalModal: SignalModal | null"
        [SearchModalRef] --> "searchModal: SearchModal | null"
        [SettingsRef] --> "unifiedSettings: UnifiedSettings | null"
        [CountryBriefRef] --> "countryBriefPage: CountryBriefPage | null"
        [FindingsBadgeRef] --> "findingsBadge: IntelligenceFindingsBadge | null"
    end
    
    subgraph "Modal_Components"
        [SignalModal] --> "SignalModal [src/components/SignalModal.ts]"
        [SearchModal] --> "SearchModal [src/components/SearchModal.ts]"
        [UnifiedSettings] --> "UnifiedSettings [src/components/UnifiedSettings.ts]"
        [IntelligenceFindingsBadge] --> "IntelligenceFindingsBadge [src/components/IntelligenceGapBadge.ts]"
    end
    
    subgraph "Managers"
        [SearchManager] --> "SearchManager [src/app/search-manager.ts]"
        [CountryIntelManager] --> "CountryIntelManager [src/app/country-intel.ts]"
        [EventHandlerManager] --> "EventHandlerManager [src/app/event-handlers.ts]"
    end
    
    [SearchManager] -- "instantiates" --> [SearchModal]
    [CountryIntelManager] -- "instantiates" --> [CountryBriefPage]
    [IntelligenceFindingsBadge] -- "triggers" --> [SignalModal]
    [EventHandlerManager] -- "lazy loads" --> [UnifiedSettings]
    
    [SignalModalRef] -. "references" .-> [SignalModal]
    [SearchModalRef] -. "references" .-> [SearchModal]
    [FindingsBadgeRef] -. "references" .-> [IntelligenceFindingsBadge]
```
**Sources:** `[src/components/SignalModal.ts:9-46]()`, `[src/components/SearchModal.ts:81-111]()`, `[src/app/search-manager.ts:38-68]()`, `[src/components/IntelligenceGapBadge.ts:31-62]()`, `[src/app/event-handlers.ts:125-184]()`

---

## Core Modal Components

### SignalModal — Intelligence Findings
`SignalModal` displays intelligence findings, geo-convergence alerts, and correlated signals. It includes an audio alert system and location navigation.

*   **Implementation:** Defined in `SignalModal` class `[src/components/SignalModal.ts:9]()`.
*   **Audio Alerts:** Uses a base64 encoded WAV for immediate feedback `[src/components/SignalModal.ts:48-51]()`.
*   **Interaction:** Features a `setLocationClickHandler` that allows the user to jump to the map coordinates of a finding `[src/components/SignalModal.ts:99-101]()`.
*   **Data Flow:** Accepts `CorrelationSignal` or `UnifiedAlert` objects via `show()` or `showAlert()` methods `[src/components/SignalModal.ts:107-145]()`.
*   **Clustering & Trends:** Integrated with `suppressTrendingTerm` to allow users to ignore specific keywords directly from the modal `[src/components/SignalModal.ts:86-95]()`.

**Sources:** `[src/components/SignalModal.ts:9-145]()`, `[src/types/index.ts:158-175]()`, `[src/services/correlation.ts:1-20]()`

### SearchModal — Command Palette
`SearchModal` serves as the global command palette and fuzzy search interface. It supports multiple searchable sources including countries, infrastructure, and system commands.

*   **Searchable Sources:** Registered via `registerSource(type, items)` `[src/components/SearchModal.ts:113-120]()`.
*   **Command Execution:** Integrated with `Command` objects from `src/config/commands.ts` `[src/config/commands.ts:7-13]()`.
*   **Recent Searches:** Persisted in `localStorage` under `worldmonitor_recent_searches` `[src/components/SearchModal.ts:72]()`.
*   **Mobile Support:** Implements a "bottom sheet" UI on mobile devices, triggered by `isMobileDevice()` `[src/components/SearchModal.ts:204-207]()`.
*   **Variant Awareness:** The placeholder text and available sources adapt based on `SITE_VARIANT` (e.g., tech, finance, happy) `[src/app/search-manager.ts:61-68]()`.

**Sources:** `[src/components/SearchModal.ts:81-210]()`, `[src/app/search-manager.ts:60-177]()`, `[src/config/commands.ts:34-81]()`

### UnifiedSettings — Global Configuration
The `UnifiedSettings` modal provides a centralized interface for theme management, panel toggles, source filtering, and account/API management.

*   **Lazy Loading:** To optimize initial bundle size, `UnifiedSettings` is loaded on-demand via `LazyUnifiedSettings` when the user clicks the settings button `[src/app/event-handlers.ts:125-184]()`.
*   **Tabbed Interface:** Supports multiple tabs: `settings` (general), `panels` (visibility), `sources` (feed filtering), `notifications`, and `account` (Pro/API keys) `[src/components/UnifiedSettings.ts:67-92]()`.
*   **Gating:** Premium features and the "Account" tab are gated using `hasPremiumAccess()` and `isEntitled()` `[src/components/UnifiedSettings.ts:26-27]()`, `[src/components/UnifiedSettings.ts:131-134]()`.
*   **API Management:** Allows Pro users to generate and revoke API keys `[src/components/UnifiedSettings.ts:29]()`, `[src/components/UnifiedSettings.ts:79-83]()`.

**Sources:** `[src/components/UnifiedSettings.ts:64-168]()`, `[src/app/event-handlers.ts:125-184]()`

---

## Intelligence & Signal Overlays

### IntelligenceFindingsBadge
A floating UI element (typically a target icon 🎯) that tracks recent geopolitical signals and alerts.

*   **State Management:** Tracks "hidden" state in `localStorage` under `worldmonitor-intel-findings` `[src/components/IntelligenceGapBadge.ts:14-16]()`.
*   **Thresholds:** Only displays a count if findings exceed a `LOW_COUNT_THRESHOLD` `[src/components/IntelligenceGapBadge.ts:9]()`.
*   **Dropdown Menu:** Provides a quick-view list of the latest findings `[src/components/IntelligenceGapBadge.ts:64-66]()`.
*   **Interaction:** Clicking a finding in the badge dropdown triggers `onSignalClick` or `onAlertClick` callbacks, which usually open the `SignalModal` `[src/components/IntelligenceGapBadge.ts:119-123]()`.

**Sources:** `[src/components/IntelligenceGapBadge.ts:31-154]()`

---

## Command & Search Logic

The `SearchManager` orchestrates the population of the `SearchModal` based on the application variant.

### Natural Language to Code Entity Space: Search Sources
This diagram illustrates how domain-specific data is mapped into the `SearchModal` search index.

```mermaid
graph LR
    subgraph "Data_Sources [src/config/*]"
        [TECH_HQS] --> "TECH_HQS [src/config/tech-geo.ts]"
        [MILITARY_BASES] --> "MILITARY_BASES [src/services/military-base-config.ts]"
        [STOCK_EXCHANGES] --> "STOCK_EXCHANGES [src/config/index.ts]"
    end
    
    subgraph "SearchManager_Class [src/app/search-manager.ts]"
        [RegSource] --> "registerSource()"
    end
    
    subgraph "SearchModal_Class [src/components/SearchModal.ts]"
        [Index] --> "Internal Search Index"
    end
    
    [TECH_HQS] -- "map to SearchResult" --> [RegSource]
    [MILITARY_BASES] -- "map to SearchResult" --> [RegSource]
    [STOCK_EXCHANGES] -- "map to SearchResult" --> [RegSource]
    
    [RegSource] -- "type: 'techcompany' | 'base' | 'exchange'" --> [Index]
```
**Sources:** `[src/app/search-manager.ts:72-121]()`, `[src/app/search-manager.ts:136-141]()`, `[src/app/search-manager.ts:180-187]()`, `[src/components/SearchModal.ts:113-120]()`

### Search & Command Logic Flow
1.  **Input:** User types in `SearchModal` input field.
2.  **Filtering:** Fuzzy scoring is performed against `sources` and `getAllCommands()` `[src/components/SearchModal.ts:81-111]()`.
3.  **Categories:** Results are grouped into categories like `navigate`, `layers`, `panels`, and `actions` `[src/components/SearchModal.ts:13-20]()`.
4.  **Selection:** Upon selection, `onSelect` or `onCommand` callbacks are fired `[src/components/SearchModal.ts:122-129]()`.
5.  **Execution:** `SearchManager` handles the selection, performing actions like `map.flyTo()`, toggling layers via `LAYER_KEY_MAP`, or opening panels `[src/app/search-manager.ts:244-280]()`.

**Sources:** `[src/components/SearchModal.ts:81-135]()`, `[src/app/search-manager.ts:49-68]()`, `[src/config/commands.ts:24-32]()`

---

## State Coordination

Modals are coordinated to prevent UI overlap and ensure a clean user experience.

| Modal Component | Trigger | Key Persistence / State |
| :--- | :--- | :--- |
| `SearchModal` | `Ctrl+K` or Search Icon | `worldmonitor_recent_searches` `[src/components/SearchModal.ts:72]()` |
| `SignalModal` | `FindingsBadge` click | `currentSignals` array `[src/components/SignalModal.ts:11]()` |
| `UnifiedSettings` | Settings Button click | `draftPanelSettings` `[src/components/UnifiedSettings.ts:76]()` |
| `FindingsBadge` | App Initialization | `worldmonitor-intel-findings` `[src/components/IntelligenceGapBadge.ts:14]()` |

**Sources:** `[src/components/SearchModal.ts:72]()`, `[src/components/SignalModal.ts:11]()`, `[src/components/UnifiedSettings.ts:76]()`, `[src/components/IntelligenceGapBadge.ts:14]()`

---

# Page: Predictive Analytics & Forecasting

# Predictive Analytics & Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/ForecastService.openapi.json](docs/api/ForecastService.openapi.json)
- [docs/api/ForecastService.openapi.yaml](docs/api/ForecastService.openapi.yaml)
- [docs/api/worldmonitor.openapi.yaml](docs/api/worldmonitor.openapi.yaml)
- [docs/panels/forecast.mdx](docs/panels/forecast.mdx)
- [proto/worldmonitor/forecast/v1/forecast.proto](proto/worldmonitor/forecast/v1/forecast.proto)
- [proto/worldmonitor/forecast/v1/get_simulation_outcome.proto](proto/worldmonitor/forecast/v1/get_simulation_outcome.proto)
- [scripts/_bet-baserate.mjs](scripts/_bet-baserate.mjs)
- [scripts/_bet-templates-commodities.mjs](scripts/_bet-templates-commodities.mjs)
- [scripts/_bet-templates-energy.mjs](scripts/_bet-templates-energy.mjs)
- [scripts/_bet-templates.mjs](scripts/_bet-templates.mjs)
- [scripts/_forecast-bets-keys.mjs](scripts/_forecast-bets-keys.mjs)
- [scripts/_forecast-resolution-eval.mjs](scripts/_forecast-resolution-eval.mjs)
- [scripts/_forecast-resolution.mjs](scripts/_forecast-resolution.mjs)
- [scripts/_forecast-scorecard.mjs](scripts/_forecast-scorecard.mjs)
- [scripts/seed-forecast-bets.mjs](scripts/seed-forecast-bets.mjs)
- [scripts/seed-forecast-resolutions.mjs](scripts/seed-forecast-resolutions.mjs)
- [scripts/seed-forecasts.mjs](scripts/seed-forecasts.mjs)
- [scripts/seed-forecasts.types.d.ts](scripts/seed-forecasts.types.d.ts)
- [server/worldmonitor/forecast/v1/get-simulation-outcome.ts](server/worldmonitor/forecast/v1/get-simulation-outcome.ts)
- [src/components/ForecastPanel.ts](src/components/ForecastPanel.ts)
- [src/components/forecast-case-files.ts](src/components/forecast-case-files.ts)
- [src/generated/client/worldmonitor/forecast/v1/service_client.ts](src/generated/client/worldmonitor/forecast/v1/service_client.ts)
- [src/generated/server/worldmonitor/forecast/v1/service_server.ts](src/generated/server/worldmonitor/forecast/v1/service_server.ts)
- [src/services/forecast.ts](src/services/forecast.ts)
- [tests/bet-baserate.test.mjs](tests/bet-baserate.test.mjs)
- [tests/bet-templates-commodities.test.mjs](tests/bet-templates-commodities.test.mjs)
- [tests/bet-templates.test.mjs](tests/bet-templates.test.mjs)
- [tests/forecast-detectors.test.mjs](tests/forecast-detectors.test.mjs)
- [tests/forecast-get-forecasts.test.mts](tests/forecast-get-forecasts.test.mts)
- [tests/forecast-get-simulation-outcome.test.mts](tests/forecast-get-simulation-outcome.test.mts)
- [tests/forecast-history.test.mjs](tests/forecast-history.test.mjs)
- [tests/forecast-integrity-provenance.test.mjs](tests/forecast-integrity-provenance.test.mjs)
- [tests/forecast-resolution-eval.test.mjs](tests/forecast-resolution-eval.test.mjs)
- [tests/forecast-resolution.test.mjs](tests/forecast-resolution.test.mjs)
- [tests/forecast-resolutions-seeder.test.mjs](tests/forecast-resolutions-seeder.test.mjs)
- [tests/forecast-trace-export.test.mjs](tests/forecast-trace-export.test.mjs)
- [tests/simulation-outcome-by-run-write.test.mjs](tests/simulation-outcome-by-run-write.test.mjs)

</details>



The World Monitor forecasting system is a high-level geopolitical intelligence engine that synthesizes real-time data from military theaters, financial markets, and conflict zones to generate probabilistic scenarios. It bridges the gap between raw data (e.g., troop movements, shipping delays) and actionable intelligence by simulating potential escalations and cross-domain cascades.

### System Overview

The forecasting architecture operates on a recurring cycle managed by `seed-forecasts.mjs` [scripts/seed-forecasts.mjs:1-20](). It ingests diverse signals—ranging from military surges and GPS jamming to prediction market prices—to identify "situations" that warrant analysis. These situations are then processed through a cascade resolution engine to determine how a localized event (like a port closure) might ripple into global markets or supply chains.

The system now includes a "Deep Forecast" simulation pipeline that evaluates complex market consequences and cross-theater interactions [scripts/seed-forecasts.mjs:38-55]().

**Geopolitical Forecasting Data Flow**
```mermaid
graph TD
    subgraph "Data Ingestion (Scripts/Relay)"
        A["scripts/seed-forecasts.mjs"] -- "polls" --> B["scripts/_prediction-scoring.mjs"]
        A -- "fetches" --> C["scripts/_ema-threat-engine.mjs"]
        A -- "queries" --> D["scripts/_r2-storage.mjs"]
    end

    subgraph "Analysis Engine (Code Entity Space)"
        E["detectConflictScenarios()"]
        F["resolveCascades()"]
        G["calibrateWithMarkets()"]
        H["buildSimulationPackageFromDeepSnapshot()"]
    end

    subgraph "Storage & Distribution"
        I[("Redis: forecast:predictions:v2")]
        J[("Cloudflare R2: Trace Artifacts")]
    end

    subgraph "Frontend Space"
        K["src/components/ForecastPanel.ts"]
        L["src/generated/client/worldmonitor/forecast/v1/service_client.ts"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    I -- "DataLoaderManager" --> K
    I -- "ForecastServiceClient" --> L
```
Sources: [scripts/seed-forecasts.mjs:1-120](), [src/components/ForecastPanel.ts:65-76](), [src/generated/client/worldmonitor/forecast/v1/service_client.ts:195-230]()

---

## Forecast Engine & Scenario Detection

The core of the system is the `seed-forecasts.mjs` script, which acts as the orchestrator for identifying geopolitical risks. It uses specialized detectors for different domains:
*   **Conflict & Military:** Monitors theater posture and military surges using functions like `detectMilitaryScenarios` [tests/forecast-detectors.test.mjs:17]().
*   **Market & Economic:** Analyzes chokepoint commodities and market regions using `detectMarketScenarios` [tests/forecast-detectors.test.mjs:14]().
*   **Supply Chain:** Detects chokepoint stress and maritime disruptions via `detectSupplyChainScenarios` [tests/forecast-detectors.test.mjs:15]().
*   **Political:** Identifies political instability scenarios using `detectPoliticalScenarios` [tests/forecast-detectors.test.mjs:16]().
*   **Cyber:** Tracks cyber threats using `detectCyberScenarios` [tests/forecast-detectors.test.mjs:19]().

### Cascade Resolution & Probability
Once a scenario is detected, the `resolveCascades` function determines secondary effects [tests/forecast-detectors.test.mjs:10](). For example, a conflict in the Middle East automatically triggers a `supply_chain` and `market` cascade [tests/forecast-detectors.test.mjs:166-176](). Probabilities are calibrated against real-world prediction markets using `calibrateWithMarkets` [tests/forecast-detectors.test.mjs:11](). The system also handles "hard" resolutions based on quantifiable metrics from specific data feeds and "judged" resolutions that require LLM evaluation [scripts/_forecast-resolution.mjs:1-25]().

For details, see [Forecast Engine & Scenario Detection](#15.1).

Sources: [scripts/seed-forecasts.mjs:142-175](), [tests/forecast-detectors.test.mjs:10-210](), [scripts/seed-forecasts.types.d.ts:39-56](), [scripts/_forecast-resolution.mjs:1-25]()

---

## Forecast Visualization & Trace Export

Forecasts are visualized in the `ForecastPanel`, which provides a filtered view of active risks [src/components/ForecastPanel.ts:6-28](). The UI supports domain-specific filtering (e.g., Cyber, Infra, Military) and displays trend indicators alongside the calculated probability [src/components/ForecastPanel.ts:86-128](). The `ForecastPanel` also displays simulation theater data, showing top paths, dominant reactions, stabilizers, and invalidators for a given scenario [src/components/ForecastPanel.ts:71-93]().

### Simulated Branches & Actor Lenses
The engine generates "simulation branches" and actor-specific perspectives [proto/worldmonitor/forecast/v1/forecast.proto:70-92]():
*   **Base Case:** The most likely path.
*   **Escalatory:** A worst-case scenario.
*   **Contrarian:** A perspective challenging the consensus.
*   **Simulation Adjustment:** A score delta (+0.08 to -0.15) applied when the deep simulation pipeline detects specific market or actor matches [scripts/seed-forecasts.types.d.ts:96-107]().

### Trace Artifacts
For transparency and debugging, every forecast run generates a "trace artifact" stored in Cloudflare R2 using `_r2-storage.mjs` [scripts/_r2-storage.mjs:82-125](). These artifacts include a `world-state.json` snapshot and per-forecast trace details [tests/forecast-trace-export.test.mjs:130-160](). The `buildForecastTraceArtifacts` function is responsible for creating these artifacts [tests/forecast-trace-export.test.mjs:169-170]().

**Forecast Simulation & Trace Structure**
```mermaid
classDiagram
    class ForecastRun {
        +string runId
        +number generatedAt
        +ForecastWorldState worldState
    }
    class Forecast {
        +string id
        +string domain
        +float probability
        +string trend
        +ForecastCase caseFile
    }
    class ForecastBranch {
        +string kind
        +string summary
        +float projectedProbability
    }
    class R2Trace {
        +JSON manifest
        +JSON summary
        +JSON worldState
    }
    ForecastRun "1" -- "*" Forecast : contains
    Forecast "1" -- "1" ForecastCase : has
    ForecastCase "1" -- "*" ForecastBranch : simulates
    ForecastRun ..> R2Trace : exports to
```
Sources: [src/generated/client/worldmonitor/forecast/v1/service_client.ts:15-38](), [proto/worldmonitor/forecast/v1/forecast.proto:94-122](), [scripts/_r2-storage.mjs:151-177]()

For details, see [Forecast Visualization & Trace Export](#15.2).

---

## Related Components

| Component | Responsibility | File Path |
| :--- | :--- | :--- |
| **ForecastPanel** | Frontend component for rendering scenarios and simulations. | [src/components/ForecastPanel.ts:1-151]() |
| **ForecastServiceClient** | Generated client for fetching probabilistic data. | [src/generated/client/worldmonitor/forecast/v1/service_client.ts:195-230]() |
| **seed-forecasts.mjs** | Backend orchestrator for detection and simulation. | [scripts/seed-forecasts.mjs:1-91]() |
| **_r2-storage.mjs** | Handles communication with Cloudflare R2 for trace persistence. | [scripts/_r2-storage.mjs:1-125]() |
| **_forecast-resolution.mjs** | Defines the contract for forecast resolvability and deadline math. | [scripts/_forecast-resolution.mjs:1-60]() |
| **_forecast-resolution-eval.mjs** | Evaluates hard resolution specs against feed data. | [scripts/_forecast-resolution-eval.mjs:1-15]() |

Sources: [src/components/ForecastPanel.ts:1-151](), [src/generated/client/worldmonitor/forecast/v1/service_client.ts:1-200](), [scripts/seed-forecasts.mjs:1-100](), [scripts/_r2-storage.mjs:1-125](), [scripts/_forecast-resolution.mjs:1-60](), [scripts/_forecast-resolution-eval.mjs:1-15]()

---

# Page: Forecast Engine & Scenario Detection

# Forecast Engine & Scenario Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/ForecastService.openapi.json](docs/api/ForecastService.openapi.json)
- [docs/api/ForecastService.openapi.yaml](docs/api/ForecastService.openapi.yaml)
- [docs/api/worldmonitor.openapi.yaml](docs/api/worldmonitor.openapi.yaml)
- [docs/panels/forecast.mdx](docs/panels/forecast.mdx)
- [proto/worldmonitor/forecast/v1/forecast.proto](proto/worldmonitor/forecast/v1/forecast.proto)
- [proto/worldmonitor/forecast/v1/get_simulation_outcome.proto](proto/worldmonitor/forecast/v1/get_simulation_outcome.proto)
- [proto/worldmonitor/prediction/v1/prediction_market.proto](proto/worldmonitor/prediction/v1/prediction_market.proto)
- [proto/worldmonitor/prediction/v1/service.proto](proto/worldmonitor/prediction/v1/service.proto)
- [scripts/_bet-baserate.mjs](scripts/_bet-baserate.mjs)
- [scripts/_bet-templates-commodities.mjs](scripts/_bet-templates-commodities.mjs)
- [scripts/_bet-templates-energy.mjs](scripts/_bet-templates-energy.mjs)
- [scripts/_bet-templates.mjs](scripts/_bet-templates.mjs)
- [scripts/_forecast-bets-keys.mjs](scripts/_forecast-bets-keys.mjs)
- [scripts/_forecast-resolution-eval.mjs](scripts/_forecast-resolution-eval.mjs)
- [scripts/_forecast-resolution.mjs](scripts/_forecast-resolution.mjs)
- [scripts/_forecast-scorecard.mjs](scripts/_forecast-scorecard.mjs)
- [scripts/_prediction-scoring.mjs](scripts/_prediction-scoring.mjs)
- [scripts/data/prediction-tags.json](scripts/data/prediction-tags.json)
- [scripts/seed-forecast-bets.mjs](scripts/seed-forecast-bets.mjs)
- [scripts/seed-forecast-resolutions.mjs](scripts/seed-forecast-resolutions.mjs)
- [scripts/seed-forecasts.mjs](scripts/seed-forecasts.mjs)
- [scripts/seed-forecasts.types.d.ts](scripts/seed-forecasts.types.d.ts)
- [scripts/seed-prediction-markets.mjs](scripts/seed-prediction-markets.mjs)
- [server/worldmonitor/forecast/v1/get-simulation-outcome.ts](server/worldmonitor/forecast/v1/get-simulation-outcome.ts)
- [server/worldmonitor/prediction/v1/list-prediction-markets.ts](server/worldmonitor/prediction/v1/list-prediction-markets.ts)
- [src/components/ForecastPanel.ts](src/components/ForecastPanel.ts)
- [src/components/PredictionPanel.ts](src/components/PredictionPanel.ts)
- [src/components/forecast-case-files.ts](src/components/forecast-case-files.ts)
- [src/generated/client/worldmonitor/forecast/v1/service_client.ts](src/generated/client/worldmonitor/forecast/v1/service_client.ts)
- [src/generated/client/worldmonitor/prediction/v1/service_client.ts](src/generated/client/worldmonitor/prediction/v1/service_client.ts)
- [src/generated/server/worldmonitor/forecast/v1/service_server.ts](src/generated/server/worldmonitor/forecast/v1/service_server.ts)
- [src/generated/server/worldmonitor/prediction/v1/service_server.ts](src/generated/server/worldmonitor/prediction/v1/service_server.ts)
- [src/services/forecast.ts](src/services/forecast.ts)
- [src/services/prediction/index.ts](src/services/prediction/index.ts)
- [tests/bet-baserate.test.mjs](tests/bet-baserate.test.mjs)
- [tests/bet-templates-commodities.test.mjs](tests/bet-templates-commodities.test.mjs)
- [tests/bet-templates.test.mjs](tests/bet-templates.test.mjs)
- [tests/forecast-detectors.test.mjs](tests/forecast-detectors.test.mjs)
- [tests/forecast-get-forecasts.test.mts](tests/forecast-get-forecasts.test.mts)
- [tests/forecast-get-simulation-outcome.test.mts](tests/forecast-get-simulation-outcome.test.mts)
- [tests/forecast-history.test.mjs](tests/forecast-history.test.mjs)
- [tests/forecast-integrity-provenance.test.mjs](tests/forecast-integrity-provenance.test.mjs)
- [tests/forecast-resolution-eval.test.mjs](tests/forecast-resolution-eval.test.mjs)
- [tests/forecast-resolution.test.mjs](tests/forecast-resolution.test.mjs)
- [tests/forecast-resolutions-seeder.test.mjs](tests/forecast-resolutions-seeder.test.mjs)
- [tests/forecast-trace-export.test.mjs](tests/forecast-trace-export.test.mjs)
- [tests/prediction-scoring.test.mjs](tests/prediction-scoring.test.mjs)
- [tests/simulation-outcome-by-run-write.test.mjs](tests/simulation-outcome-by-run-write.test.mjs)

</details>



The Forecast Engine is the predictive core of World Monitor, responsible for synthesizing real-time data into geopolitical and economic projections. It utilizes a multi-domain detection system to identify emerging risks, resolves cross-domain cascades (e.g., how a conflict impacts supply chains), and calibrates internal model probabilities against external prediction markets like Polymarket and Kalshi.

## System Architecture & Data Flow

The forecasting pipeline is primarily orchestrated by `seed-forecasts.mjs`. This script runs as a periodic job (typically every hour), ingesting high-fidelity data from various modules (military, conflict, market) to generate a unified state of global risk.

### Forecast Generation Pipeline

The pipeline follows a structured sequence: Ingestion → Detection → Cascade Resolution → Calibration → Enrichment → Persistence.

1.  **Ingestion**: Loads bootstrap data for markets, military theater postures, and conflict events via functions like `getFreshMilitaryForecastInputs` [tests/forecast-detectors.test.mjs:22]().
2.  **Detection**: Domain-specific detectors evaluate raw signals against thresholds.
3.  **Cascade Resolution**: `resolveCascades` applies logic rules to determine if a detected scenario in one domain triggers a secondary effect in another [scripts/seed-forecasts.mjs:165-172]().
4.  **Calibration**: `calibrateWithMarkets` compares internal probabilities with live betting prices from prediction markets [tests/forecast-detectors.test.mjs:11]().
5.  **Simulation & Impact Expansion**: High-priority forecasts undergo "Deep Forecast" evaluation, where LLMs expand impact paths and simulate outcomes across multiple "theaters" [scripts/seed-forecasts.mjs:84-90]().
6.  **Persistence**: The final payload is stored in Redis using `CANONICAL_KEY` [scripts/seed-forecasts.mjs:50]() and exported as JSON traces to Cloudflare R2 [scripts/seed-forecasts.mjs:13]().

Sources: `[scripts/seed-forecasts.mjs:1-100]()`, `[tests/forecast-detectors.test.mjs:1-86]()`

### Entity Mapping: Forecast Space to Code Space

The following diagram maps the conceptual "Natural Language" forecast entities to their specific TypeScript/JavaScript implementations.

**Forecast Entity Relationship Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Geopolitical Risk"]
        B["Probability & Trend"]
        C["Scenario Branching"]
        D["Market Signal"]
    end

    subgraph "Code Entity Space"
        A --- E["forecastId()"]
        B --- F["makePrediction()"]
        C --- G["buildForecastBranches()"]
        D --- H["calibrateWithMarkets()"]
        
        E --> I["scripts/seed-forecasts.mjs"]
        F --> I
        G --> I
        H --> I
    end

    subgraph "Storage & API"
        I --> J["CANONICAL_KEY (forecast:predictions:v2)"]
        I --> K["Cloudflare R2 (scripts/_r2-storage.mjs)"]
        J --> L["src/services/forecast.ts"]
    end
```
Sources: `[scripts/seed-forecasts.mjs:50-56]()`, `[tests/forecast-detectors.test.mjs:5-15]()`, `[scripts/_r2-storage.mjs:1-20]()`

## Domain Detectors & Scenario Logic

Scenario detection is partitioned into specialized functions that handle the nuances of different data types.

| Detector | Source Data | Logic Summary |
| :--- | :--- | :--- |
| `detectConflictScenarios` | UCDP/ACLED events | Identifies intensity spikes and geographic clustering [tests/forecast-detectors.test.mjs:13](). |
| `detectMilitaryScenarios` | Theater Posture API | Evaluates carrier group movements and aerial surge metrics [tests/forecast-detectors.test.mjs:17](). |
| `detectMarketScenarios` | FRED, Commodities | Monitors price shocks in energy and critical chokepoints [tests/forecast-detectors.test.mjs:14](). |
| `detectSupplyChainScenarios` | Shipping rates, AIS | Tracks chokepoint congestion (e.g., Suez, Hormuz) [tests/forecast-detectors.test.mjs:15](). |
| `detectCyberScenarios` | Threat intelligence | Monitors malware-hosting concentrations and GPS jamming [tests/forecast-detectors.test.mjs:19](). |

Sources: `[tests/forecast-detectors.test.mjs:13-20]()`, `[scripts/seed-forecasts.mjs:100-130]()`

### Cascade Resolution Logic

The `resolveCascades` function implements a rule-based system where a "source" prediction generates "effect" predictions. For example, a conflict in the Middle East with a probability $> 0.6$ automatically generates a `market` cascade for "Oil price shock" and a `supply_chain` cascade for "Shipping disruption" [tests/forecast-detectors.test.mjs:166-176]().

*   **Deduplication**: The engine prevents duplicate cascade entries within a single resolution call using a domain:effect key set [tests/forecast-detectors.test.mjs:189-198]().
*   **Probability Capping**: Cascaded probabilities are capped at $0.8$ to prevent feedback loops [tests/forecast-detectors.test.mjs:178-187]().
*   **No Self-Edges**: The system ensures the cascade domain always differs from the source domain [tests/forecast-detectors.test.mjs:200-209]().

Sources: `[tests/forecast-detectors.test.mjs:165-210]()`, `[scripts/_forecast-resolution.mjs:119-134]()`

## Prediction Market Calibration

Internal forecasts are calibrated against external truth sources via `calibrateWithMarkets`.

*   **Data Ingestion**: Prediction market data is tagged by region (e.g., MENA, Asia) using `tagRegions` [src/services/prediction/index.ts:51-55]().
*   **Filtering**: Markets are filtered for volume and uncertainty (proximity to 50% price) [src/services/prediction/index.ts:97-101]().
*   **RPC Exposure**: `ForecastService` (via `GetForecasts`) exposes `CalibrationInfo` containing drift and market price [docs/api/ForecastService.openapi.yaml:58-62]().
*   **Frontend Integration**: The `PredictionPanel` (and `fetchPredictions` service) handles circuit breaking and hydrates from the initial bootstrap payload [src/services/prediction/index.ts:23-25]().

Sources: `[src/services/prediction/index.ts:51-106]()`, `[docs/api/ForecastService.openapi.yaml:51-62]()`

## Forecast Resolution & Calibration

The system tracks the accuracy of its forecasts through a structured resolution pipeline.

### Resolution Specs
Every published forecast is attached a `ResolutionSpec` [scripts/_forecast-resolution.mjs:3-5]():
*   **Hard Specs**: Auto-resolvable via machine-checkable metrics from internal feeds (e.g., `conflict:ucdp-events:v1`) [scripts/_forecast-resolution.mjs:70-75]().
*   **Judged Specs**: Questions for a later LLM judge when stable metrics are unavailable (e.g., military theater ID) [scripts/_forecast-resolution.mjs:139-142]().

### Scorecard Engine
The `seed-forecast-resolutions.mjs` script runs daily to ingest history snapshots and resolve due entries [scripts/seed-forecast-resolutions.mjs:3-9]().
*   **Ledger Persistence**: A working ledger is maintained in Redis (`forecast:resolutions:v1`) [scripts/seed-forecast-resolutions.mjs:28]().
*   **Scorecard Generation**: `computeScorecard` calculates rolling Brier scores and calibration metrics over a 180-day window [scripts/seed-forecast-resolutions.mjs:68-90]().

Sources: `[scripts/_forecast-resolution.mjs:1-146]()`, `[scripts/seed-forecast-resolutions.mjs:1-102]()`, `[tests/forecast-resolutions-seeder.test.mjs:88-118]()`

## Simulation & Trace Artifacts

For high-priority risks, the engine generates simulated branches and actor lenses.

### Simulation Pipeline
The system identifies "Deep Forecast" candidates based on ranking scores and readiness [tests/forecast-detectors.test.mjs:54-56]().
1.  **Impact Expansion**: LLMs identify potential "Impact Paths" for a given scenario [tests/forecast-trace-export.test.mjs:28-29]().
2.  **Theater Simulation**: Scenarios are simulated across multiple theaters [tests/forecast-trace-export.test.mjs:98]().
3.  **Simulation Merge**: Results are merged back into the forecast, applying adjustments to acceptance scores [tests/forecast-trace-export.test.mjs:72-73]().

### Trace Export
Trace artifacts are exported to Cloudflare R2 via `buildForecastTraceArtifacts` [tests/forecast-trace-export.test.mjs:8-12]().
*   **Manifest**: Contains run metadata and trigger context [tests/forecast-trace-export.test.mjs:174-186]().
*   **World State**: A snapshot of global variables (`buildForecastRunWorldState`) [tests/forecast-trace-export.test.mjs:10-11]().

Sources: `[tests/forecast-trace-export.test.mjs:8-196]()`, `[scripts/seed-forecasts.mjs:84-91]()`

## Frontend Visualization

The `ForecastPanel` renders the synthesized world state and simulation results.

**Data Flow: Backend to UI**
```mermaid
graph LR
    subgraph "Backend Services"
        R["Redis (CANONICAL_KEY)"]
        S["seed-forecast-resolutions.mjs"]
    end

    subgraph "API Layer"
        F["ForecastService (GetForecasts)"]
    end

    subgraph "UI Components"
        FP["src/components/ForecastPanel.ts"]
        FC["src/components/forecast-case-files.ts"]
    end

    R --> F
    S --> R
    F --> FP
    FP --> FC
```

### Component Logic
*   **ForecastPanel**: Visualizes domain-specific forecasts, handles macro-region filtering (MENA, East Asia, etc.), and renders "Theater Cards" for simulations [src/components/ForecastPanel.ts:28-37, 124-140]().
*   **Simulation UI**: Displays escalation vs. containment paths with confidence gauges [src/components/ForecastPanel.ts:143-154]().
*   **Case Files**: Merges cached narrative data via `mergeCachedCaseFiles` to reduce payload sizes for initial hydration [src/components/ForecastPanel.ts:8-9]().

Sources: `[src/components/ForecastPanel.ts:1-168]()`, `[docs/api/ForecastService.openapi.yaml:11-93]()`

---

# Page: Forecast Visualization & Trace Export

# Forecast Visualization & Trace Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/ForecastService.openapi.json](docs/api/ForecastService.openapi.json)
- [docs/api/ForecastService.openapi.yaml](docs/api/ForecastService.openapi.yaml)
- [docs/api/worldmonitor.openapi.yaml](docs/api/worldmonitor.openapi.yaml)
- [docs/panels/forecast.mdx](docs/panels/forecast.mdx)
- [proto/worldmonitor/forecast/v1/forecast.proto](proto/worldmonitor/forecast/v1/forecast.proto)
- [proto/worldmonitor/forecast/v1/get_simulation_outcome.proto](proto/worldmonitor/forecast/v1/get_simulation_outcome.proto)
- [scripts/seed-forecasts.mjs](scripts/seed-forecasts.mjs)
- [scripts/seed-forecasts.types.d.ts](scripts/seed-forecasts.types.d.ts)
- [server/worldmonitor/forecast/v1/get-simulation-outcome.ts](server/worldmonitor/forecast/v1/get-simulation-outcome.ts)
- [src/components/ForecastPanel.ts](src/components/ForecastPanel.ts)
- [src/components/forecast-case-files.ts](src/components/forecast-case-files.ts)
- [src/generated/client/worldmonitor/forecast/v1/service_client.ts](src/generated/client/worldmonitor/forecast/v1/service_client.ts)
- [src/generated/server/worldmonitor/forecast/v1/service_server.ts](src/generated/server/worldmonitor/forecast/v1/service_server.ts)
- [src/services/forecast.ts](src/services/forecast.ts)
- [tests/forecast-detectors.test.mjs](tests/forecast-detectors.test.mjs)
- [tests/forecast-get-forecasts.test.mts](tests/forecast-get-forecasts.test.mts)
- [tests/forecast-get-simulation-outcome.test.mts](tests/forecast-get-simulation-outcome.test.mts)
- [tests/forecast-integrity-provenance.test.mjs](tests/forecast-integrity-provenance.test.mjs)
- [tests/forecast-trace-export.test.mjs](tests/forecast-trace-export.test.mjs)
- [tests/simulation-outcome-by-run-write.test.mjs](tests/simulation-outcome-by-run-write.test.mjs)

</details>



This page documents the visualization layer and export infrastructure for the World Monitor forecasting engine. It covers the `ForecastPanel` UI, the generation of world-state snapshots, simulated branches (base/escalatory/contrarian), actor lenses, and the Cloudflare R2 trace artifact system used for auditing AI-generated geopolitical predictions.

## ForecastPanel Visualization

The `ForecastPanel` is the primary UI component for interacting with geopolitical predictions. It filters and displays forecasts generated by the `seed-forecasts.mjs` engine, allowing users to drill down into specific domains and view simulation outcomes.

### Filtering and Display Logic
- **Probability Thresholding**: The panel only displays forecasts with a probability $\ge 0.1$ (`PANEL_MIN_PROBABILITY`) [src/components/ForecastPanel.ts:11]().
- **Domain Filtering**: Users can filter by domains: `conflict`, `market`, `supply_chain`, `political`, `military`, `cyber`, and `infrastructure` [src/components/ForecastPanel.ts:10]().
- **Trend Indicators**: Visualizes directionality (`rising`, `falling`, `stable`) using color-coded indicators [src/generated/client/worldmonitor/forecast/v1/service_client.ts:29]().

### Component Structure & Simulation Nexus
The panel uses a card-based layout where each `Forecast` object is rendered with its probability, trend, and supporting signals. A specialized "Nexus" view provides a grid of simulation theaters.

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Theater Grid** | `.fc-theater-grid` displaying `SimulationTheater` cards | [src/components/ForecastPanel.ts:122]() |
| **Path Types** | `escalation`, `containment`, `market_cascade` | [src/components/ForecastPanel.ts:71-74]() |
| **Simulation Gauge** | SVG-based confidence meter for simulation paths | [src/components/ForecastPanel.ts:145-149]() |
| **Actor Chips** | Entity-space actor names (geo-political) | [src/components/ForecastPanel.ts:150]() |

**Sources:** [src/components/ForecastPanel.ts:1-151]()

---

## World-State Snapshots & Simulation Branches

The system generates high-fidelity snapshots of the "world state" to provide context for each forecast run. This includes simulated branches that explore different geopolitical trajectories.

### Simulation Branches
For every high-priority forecast, the engine generates distinct narratives to bracket uncertainty. These are defined in the `ForecastCase` structure [src/generated/client/worldmonitor/forecast/v1/service_client.ts:74-87]():
1. **Base Case**: The most likely progression based on current signals [src/generated/client/worldmonitor/forecast/v1/service_client.ts:79]().
2. **Escalatory Case**: A "worst-case" scenario where tensions or disruptions intensify [src/generated/client/worldmonitor/forecast/v1/service_client.ts:80]().
3. **Contrarian Case**: A "best-case" or alternative scenario where the predicted event fails to materialize [src/generated/client/worldmonitor/forecast/v1/service_client.ts:81]().

### Actor Lenses
The system applies "Actor Lenses" to simulate how different nations or organizations perceive the forecast. This is implemented via `buildActorLenses`, which generates perspectives for expected actors in a given theater [tests/forecast-detectors.test.mjs:51](). The `ForecastCase` object includes an `actorLenses` field [src/generated/client/worldmonitor/forecast/v1/service_client.ts:76]().

**Sources:** [tests/forecast-detectors.test.mjs:51](), [src/generated/client/worldmonitor/forecast/v1/service_client.ts:74-87]()

---

## Trace Artifact Export (Cloudflare R2)

To ensure transparency in AI decision-making, the system exports "Trace Artifacts" to Cloudflare R2. These artifacts contain the raw data, prompts, and logic used to arrive at a specific probability.

### Artifact Types
When a forecast run completes, `buildForecastTraceArtifacts` generates a structured directory in R2 [tests/forecast-trace-export.test.mjs:8]():

- **`manifest.json`**: Metadata about the run, including `runId`, timestamp, and `triggerContext` (e.g., `military_chain`) [tests/forecast-trace-export.test.mjs:187-190]().
- **`summary.json`**: Aggregated quality metrics, including domain counts and suppression telemetry [tests/forecast-trace-export.test.mjs:173-186]().
- **`world-state.json`**: The complete snapshot of global indicators at the time of the forecast run [tests/forecast-trace-export.test.mjs:10]().
- **`forecasts/{id}.json`**: Detailed trace for individual forecasts, including news context and calibration data [tests/forecast-trace-export.test.mjs:143-152]().

### Storage Configuration
The `_r2-storage.mjs` utility handles the interaction with Cloudflare R2 using the S3-compatible API or the Cloudflare API [scripts/seed-forecasts.mjs:13](). The configuration is resolved by `resolveR2StorageConfig` [tests/forecast-trace-export.test.mjs:113]().

### Trace Data Flow
Title: Forecast Trace Generation and Storage Flow
```mermaid
graph TD
    subgraph "Logic Space (Node.js Scripts)"
        A["seed-forecasts.mjs"] -- "1. Generate Predictions" --> B["buildForecastCase()"]
        B -- "2. Aggregate Data" --> C["buildForecastTraceArtifacts()"]
    end

    subgraph "Entity Space (Trace Objects)"
        C --> D["manifest.json"]
        C --> E["summary.json"]
        C --> F["world-state.json"]
    end

    subgraph "Storage Space (Cloudflare R2)"
        G["resolveR2StorageConfig()"]
        D & E & F --> H["putR2JsonObject()"]
        H --> I[("Cloudflare R2 Bucket")]
    end

    style I stroke-width:2px
```
**Sources:** [scripts/seed-forecasts.mjs:13](), [tests/forecast-trace-export.test.mjs:8-10](), [tests/forecast-trace-export.test.mjs:113](), [tests/forecast-trace-export.test.mjs:143-152](), [tests/forecast-trace-export.test.mjs:173-190]()

---

## System Mapping: Natural Language to Code

This diagram bridges the conceptual "Forecast Trace" with the actual implementation functions and file paths.

Title: Forecast Trace Implementation Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        NL1["Simulation Branch"]
        NL2["Actor Lens"]
        NL3["Trace Export"]
        NL4["World State Snapshot"]
        NL5["Forecast Case File"]
    end

    subgraph "Code Entity Space"
        CE1["ForecastBranch (interface)"]
        CE2["ForecastActor (interface)"]
        CE3["buildForecastTraceArtifacts()"]
        CE4["ForecastWorldState (interface)"]
        CE5["ForecastCase (interface)"]
    end

    subgraph "File Location"
        FL1["src/generated/client/worldmonitor/forecast/v1/service_client.ts"]
        FL2["scripts/seed-forecasts.mjs"]
        FL3["tests/forecast-trace-export.test.mjs"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5

    CE1 & CE2 & CE4 & CE5 --> FL1
    CE3 --> FL2
    CE3 --> FL3
```
**Sources:** [src/generated/client/worldmonitor/forecast/v1/service_client.ts:74-128](), [scripts/seed-forecasts.mjs:1-100](), [tests/forecast-trace-export.test.mjs:8-10]()

---

## Quality Metrics & Suppression Telemetry

The system tracks why certain forecasts are published or suppressed to tune the engine's signal-to-noise ratio.

### Suppression Logic
The engine enforces several constraints to prevent panel clutter:
- **Duplicate Suppression**: Suppresses forecasts that are too similar based on a `DUPLICATE_SCORE_THRESHOLD` of 6 [scripts/seed-forecasts.mjs:129]().
- **Domain Caps**: Limits forecasts per situation and per domain within a situation [docs/panels/forecast.mdx:57-58]().
- **Family Caps**: Limits related forecast families [docs/panels/forecast.mdx:59]().

### Telemetry Reporting
The `publishTelemetry` object in the trace summary captures these suppression events, providing visibility into the "suppressedTotal" and "reasonCounts" (e.g., `situation_overlap`, `situation_cap`) [tests/forecast-trace-export.test.mjs:173-186]().

**Sources:** [scripts/seed-forecasts.mjs:129](), [docs/panels/forecast.mdx:57-59](), [tests/forecast-trace-export.test.mjs:173-186]()

---

# Page: Consumer Prices & Economic Microservices

# Consumer Prices & Economic Microservices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [consumer-prices-core/.env.example](consumer-prices-core/.env.example)
- [consumer-prices-core/configs/baskets/essentials_ae.yaml](consumer-prices-core/configs/baskets/essentials_ae.yaml)
- [consumer-prices-core/configs/retailers/bigbasket_in.yaml](consumer-prices-core/configs/retailers/bigbasket_in.yaml)
- [consumer-prices-core/configs/retailers/tamimi_sa.yaml](consumer-prices-core/configs/retailers/tamimi_sa.yaml)
- [consumer-prices-core/migrations/002_seed_reference_data.sql](consumer-prices-core/migrations/002_seed_reference_data.sql)
- [consumer-prices-core/migrations/003_canonical_products_null_idx.sql](consumer-prices-core/migrations/003_canonical_products_null_idx.sql)
- [consumer-prices-core/migrations/004_drop_unused_schema.sql](consumer-prices-core/migrations/004_drop_unused_schema.sql)
- [consumer-prices-core/migrations/005_computed_indices_null_idx.sql](consumer-prices-core/migrations/005_computed_indices_null_idx.sql)
- [consumer-prices-core/migrations/007_pinning_columns.sql](consumer-prices-core/migrations/007_pinning_columns.sql)
- [consumer-prices-core/plans/scraper-stability.md](consumer-prices-core/plans/scraper-stability.md)
- [consumer-prices-core/src/acquisition/playwright.ts](consumer-prices-core/src/acquisition/playwright.ts)
- [consumer-prices-core/src/adapters/exa-search.ts](consumer-prices-core/src/adapters/exa-search.ts)
- [consumer-prices-core/src/adapters/types.ts](consumer-prices-core/src/adapters/types.ts)
- [consumer-prices-core/src/cli/validate.ts](consumer-prices-core/src/cli/validate.ts)
- [consumer-prices-core/src/config/types.ts](consumer-prices-core/src/config/types.ts)
- [consumer-prices-core/src/db/queries/matches.ts](consumer-prices-core/src/db/queries/matches.ts)
- [consumer-prices-core/src/jobs/aggregate.ts](consumer-prices-core/src/jobs/aggregate.ts)
- [consumer-prices-core/src/jobs/publish.ts](consumer-prices-core/src/jobs/publish.ts)
- [consumer-prices-core/src/jobs/scrape.ts](consumer-prices-core/src/jobs/scrape.ts)
- [consumer-prices-core/src/jobs/validate.ts](consumer-prices-core/src/jobs/validate.ts)
- [consumer-prices-core/src/snapshots/worldmonitor.ts](consumer-prices-core/src/snapshots/worldmonitor.ts)
- [proto/worldmonitor/economic/v1/get_bls_series.proto](proto/worldmonitor/economic/v1/get_bls_series.proto)
- [scripts/_trade-parse-utils.mjs](scripts/_trade-parse-utils.mjs)
- [scripts/seed-bls-series.mjs](scripts/seed-bls-series.mjs)
- [scripts/seed-consumer-prices.mjs](scripts/seed-consumer-prices.mjs)
- [scripts/seed-correlation.mjs](scripts/seed-correlation.mjs)
- [scripts/seed-economic-calendar.mjs](scripts/seed-economic-calendar.mjs)
- [scripts/seed-economy.mjs](scripts/seed-economy.mjs)
- [scripts/seed-research.mjs](scripts/seed-research.mjs)
- [scripts/seed-security-advisories.mjs](scripts/seed-security-advisories.mjs)
- [scripts/seed-supply-chain-trade.mjs](scripts/seed-supply-chain-trade.mjs)
- [server/worldmonitor/economic/v1/get-bls-series.ts](server/worldmonitor/economic/v1/get-bls-series.ts)
- [src/app/desktop-updater.ts](src/app/desktop-updater.ts)
- [src/components/CotPositioningPanel.ts](src/components/CotPositioningPanel.ts)
- [src/components/CountersPanel.ts](src/components/CountersPanel.ts)
- [src/components/DownloadBanner.ts](src/components/DownloadBanner.ts)
- [src/components/EconomicCalendarPanel.ts](src/components/EconomicCalendarPanel.ts)
- [src/styles/rtl-overrides.css](src/styles/rtl-overrides.css)
- [tests/resilience-trade-policy-formula.test.mts](tests/resilience-trade-policy-formula.test.mts)
- [tests/seed-economy-fred-concurrency.test.mjs](tests/seed-economy-fred-concurrency.test.mjs)
- [tests/seed-supply-chain-trade-wto-resilience.test.mjs](tests/seed-supply-chain-trade-wto-resilience.test.mjs)
- [tests/seeder-validation-floors.test.mjs](tests/seeder-validation-floors.test.mjs)
- [tests/trade-policy-tariffs.test.mjs](tests/trade-policy-tariffs.test.mjs)

</details>



The World Monitor economic infrastructure provides high-frequency tracking of global inflation, purchasing power, and macroeconomic indicators. This system is split between a specialized, standalone scraping microservice (`consumer-prices-core`) for deep retail price analysis and a set of lightweight seeding pipelines for broader economic data.

## [Consumer Prices Core Service](#16.1)

The `consumer-prices-core` service is a standalone Node.js microservice responsible for high-fidelity tracking of consumer goods prices across global markets. It utilizes Playwright and specialized adapters to monitor retail websites, normalizes the data into a unified PostgreSQL schema, and calculates custom inflation indices.

### Core Pipeline
The service operates in three distinct stages, typically orchestrated as independent Railway cron jobs:

1.  **Scrape**: Discovers product targets and writes price observations to PostgreSQL. It handles rate limiting and uses `GenericPlaywrightAdapter`, `ExaSearchAdapter`, or `SearchAdapter` for data acquisition [consumer-prices-core/src/jobs/scrape.ts:120-125](). It also manages a "pin recovery" mechanism to re-verify products that were previously marked out-of-stock or stale [consumer-prices-core/src/jobs/scrape.ts:96-104]().
2.  **Aggregate**: Computes the **Fixed Basket Index** (weighted average) and **Value Basket Index** (cheapest available floor price) for defined grocery baskets [consumer-prices-core/src/jobs/aggregate.ts:98-148](). Results are stored in the `computed_indices` table [consumer-prices-core/src/jobs/aggregate.ts:150-185]().
3.  **Publish**: Builds compact JSON snapshots (Overview, Movers, Categories, Freshness) and writes them to Redis using a `buildEnvelope` wrapper for bootstrap hydration [consumer-prices-core/src/jobs/publish.ts:61-98]().

### Retailer Adapters & Normalization
*   **Adapters**: Supports multiple strategies for data extraction, including `GenericPlaywrightAdapter` for direct DOM scraping and `SearchAdapter` which leverages `ExaProvider` and `FirecrawlProvider` for discovery and extraction [consumer-prices-core/src/jobs/scrape.ts:120-125]().
*   **Normalization**: Raw size text is parsed into base units via `parseSize` to calculate standardized `unitPrice` (e.g., price per kg/liter) [consumer-prices-core/src/jobs/scrape.ts:8-9]().

### Data Flow Diagram: Consumer Prices

```mermaid
graph TD
    subgraph "ConsumerPricesCore [PostgreSQL]"
        A["scrape.ts"] -- "Adapter.fetchTarget()" --> B["Retailer Sites"]
        B -- "Adapter.parseListing()" --> A
        A -- "upsertRetailerProduct()" --> C[("PostgreSQL DB")]
        D["aggregate.ts"] -- "getBasketRows()" --> C
        D -- "computeFixedIndex()" --> D
        D -- "writeComputedIndex()" --> C
        E["publish.ts"] -- "buildOverviewSnapshot()" --> F[("Upstash Redis")]
    end

    subgraph "World Monitor Frontend"
        G["ConsumerPricesPanel.ts"] -- "RPC Call" --> H["EconomicServiceClient"]
        H -- "GET consumer-prices:overview" --> F
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [consumer-prices-core/src/jobs/scrape.ts](), [consumer-prices-core/src/jobs/aggregate.ts](), [consumer-prices-core/src/jobs/publish.ts](), [consumer-prices-core/src/snapshots/worldmonitor.ts]()

For deep technical details on the scraper architecture and schema, see **[Consumer Prices Core Service](#16.1)**.

---

## [Economic Data Seeding](#16.2)

Broad economic indicators are managed through a series of "seed" scripts. These scripts aggregate data from various public and private APIs, normalize them, and cache the results in Redis.

### Key Seeding Pipelines
*   **Economic Calendar**: Scrapes FOMC and ECB meeting dates directly from official central bank websites [scripts/seed-economic-calendar.mjs:52-160]() and fetches Eurostat release schedules [scripts/seed-economic-calendar.mjs:43-47]().
*   **Macro Indicators & Stress Index**: Fetches 24+ FRED series (e.g., `WALCL`, `VIXCLS`, `T10Y2Y`) using bounded concurrency to compute a composite **Economic Stress Index** [scripts/seed-economy.mjs:70-101]().
*   **Supply Chain & Trade**: Tracks global shipping via the Baltic Dry Index (BDI), Shanghai Container Freight Index (SCFI) [scripts/seed-supply-chain-trade.mjs:144-152](), and WTO trade barriers [scripts/seed-supply-chain-trade.mjs:59-75]().
*   **Security Advisories**: Aggregates travel alerts from US State Dept, UK FCDO, and AU Smartraveller, parsing severity levels into a unified schema [scripts/seed-security-advisories.mjs:13-38]().

### Economic Entity Mapping

| Code Entity | System/Service | Purpose |
| :--- | :--- | :--- |
| `EconomicCalendarPanel` | Frontend | Visualizes upcoming central bank and macro releases [src/components/EconomicCalendarPanel.ts:87]() |
| `EconomicServiceClient` | RPC Client | Typesafe access to seeded economic data [src/components/EconomicCalendarPanel.ts:7]() |
| `seed-economy.mjs` | Seeding | Script for FRED data and Stress Index calculation [scripts/seed-economy.mjs:12]() |
| `fredFetchJson` | Utility | Standardized wrapper for FRED API requests with HTTP CONNECT tunneling [scripts/seed-economy.mjs:3]() |
| `seed-correlation.mjs` | Seeding | Aggregates signals from military, markets, and news to find geo-convergence [scripts/seed-correlation.mjs:8]() |

### Data Relationship Diagram

```mermaid
erDiagram
    "EconomicServiceClient" ||--o{ "EconomicEvent" : "queries"
    "EconomicServiceClient" ||--o{ "FredSeries" : "queries"
    "seed-economy.mjs" ||--|| "Upstash Redis" : "writes economic:fred:v1"
    "seed-economic-calendar.mjs" ||--|| "Upstash Redis" : "writes economic:econ-calendar:v1"
    "seed-supply-chain-trade.mjs" ||--|| "Upstash Redis" : "writes supply_chain:shipping:v2"
    "FRED API" ||--o{ "seed-economy.mjs" : "provides raw series"
    "WTO API" ||--o{ "seed-supply-chain-trade.mjs" : "provides trade barriers"
```
**Sources:** [src/components/EconomicCalendarPanel.ts](), [scripts/seed-economy.mjs](), [scripts/seed-economic-calendar.mjs](), [scripts/seed-supply-chain-trade.mjs]()

For details on specific data sources, FRED series IDs, and validation logic, see **[Economic Data Seeding](#16.2)**.

---

# Page: Consumer Prices Core Service

# Consumer Prices Core Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [consumer-prices-core/.env.example](consumer-prices-core/.env.example)
- [consumer-prices-core/configs/baskets/essentials_ae.yaml](consumer-prices-core/configs/baskets/essentials_ae.yaml)
- [consumer-prices-core/configs/retailers/bigbasket_in.yaml](consumer-prices-core/configs/retailers/bigbasket_in.yaml)
- [consumer-prices-core/configs/retailers/tamimi_sa.yaml](consumer-prices-core/configs/retailers/tamimi_sa.yaml)
- [consumer-prices-core/migrations/002_seed_reference_data.sql](consumer-prices-core/migrations/002_seed_reference_data.sql)
- [consumer-prices-core/migrations/003_canonical_products_null_idx.sql](consumer-prices-core/migrations/003_canonical_products_null_idx.sql)
- [consumer-prices-core/migrations/004_drop_unused_schema.sql](consumer-prices-core/migrations/004_drop_unused_schema.sql)
- [consumer-prices-core/migrations/005_computed_indices_null_idx.sql](consumer-prices-core/migrations/005_computed_indices_null_idx.sql)
- [consumer-prices-core/migrations/007_pinning_columns.sql](consumer-prices-core/migrations/007_pinning_columns.sql)
- [consumer-prices-core/plans/scraper-stability.md](consumer-prices-core/plans/scraper-stability.md)
- [consumer-prices-core/src/acquisition/playwright.ts](consumer-prices-core/src/acquisition/playwright.ts)
- [consumer-prices-core/src/adapters/exa-search.ts](consumer-prices-core/src/adapters/exa-search.ts)
- [consumer-prices-core/src/adapters/types.ts](consumer-prices-core/src/adapters/types.ts)
- [consumer-prices-core/src/cli/validate.ts](consumer-prices-core/src/cli/validate.ts)
- [consumer-prices-core/src/config/types.ts](consumer-prices-core/src/config/types.ts)
- [consumer-prices-core/src/db/queries/matches.ts](consumer-prices-core/src/db/queries/matches.ts)
- [consumer-prices-core/src/jobs/aggregate.ts](consumer-prices-core/src/jobs/aggregate.ts)
- [consumer-prices-core/src/jobs/publish.ts](consumer-prices-core/src/jobs/publish.ts)
- [consumer-prices-core/src/jobs/scrape.ts](consumer-prices-core/src/jobs/scrape.ts)
- [consumer-prices-core/src/jobs/validate.ts](consumer-prices-core/src/jobs/validate.ts)
- [consumer-prices-core/src/snapshots/worldmonitor.ts](consumer-prices-core/src/snapshots/worldmonitor.ts)
- [scripts/seed-consumer-prices.mjs](scripts/seed-consumer-prices.mjs)
- [src/components/BigMacPanel.ts](src/components/BigMacPanel.ts)
- [src/components/ConsumerPricesPanel.ts](src/components/ConsumerPricesPanel.ts)
- [src/components/FuelPricesPanel.ts](src/components/FuelPricesPanel.ts)
- [src/components/GroceryBasketPanel.ts](src/components/GroceryBasketPanel.ts)
- [src/services/consumer-prices/index.ts](src/services/consumer-prices/index.ts)

</details>



The **Consumer Prices Core Service** is a standalone microservice responsible for high-frequency tracking of grocery and essential goods prices across various global retailers. It employs a multi-stage pipeline—Scrape, Validate, Aggregate, and Publish—to transform raw web data into normalized economic indices (e.g., the "Essentials Basket Index") used by the World Monitor dashboard.

## System Architecture & Data Flow

The service operates as a collection of scheduled jobs running in a containerized environment. It uses Playwright and specialized search adapters for web scraping, PostgreSQL for long-term price observation storage, and Redis as the delivery mechanism for the frontend application.

### Pipeline Flow Diagram
This diagram illustrates the progression from raw retailer websites to the final Redis snapshots consumed by the World Monitor UI.

"Consumer Prices Core Data Pipeline"
```mermaid
graph TD
    subgraph "Scrape Stage [scrape.ts]"
        A["Retailer Configs (.yaml)"] --> B["SearchAdapter"]
        A --> C["GenericPlaywrightAdapter"]
        B --> D["ExaProvider (Search)"]
        B --> E["FirecrawlProvider (Extract)"]
        D & E & C --> F["Raw Product Data"]
        F --> G["insertObservation()"]
    end

    subgraph "Validation [validate.ts]"
        G --> H[("PostgreSQL")]
        H --> I["validateBasket()"]
        I -- "Flag Outliers" --> J["product_matches (status='review')"]
    end

    subgraph "Aggregation [aggregate.ts]"
        H --> K["aggregateBasket()"]
        K --> L["computeFixedIndex()"]
        K --> M["computeValueIndex()"]
        L & M --> N[("computed_indices")]
    end

    subgraph "Publish [publish.ts]"
        N --> O["buildOverviewSnapshot()"]
        O --> P["writeSnapshot()"]
        P --> Q[("Upstash Redis")]
    end

    Q --> R["World Monitor Frontend"]
```
Sources: `[consumer-prices-core/src/jobs/scrape.ts:1-25]()`, `[consumer-prices-core/src/jobs/aggregate.ts:1-9]()`, `[consumer-prices-core/src/jobs/publish.ts:1-13]()`

## Core Components

### 1. Scraper & Acquisition Layer
The scraping engine is driven by `scrape.ts`, which iterates through enabled retailers and uses `SearchAdapter` or `GenericPlaywrightAdapter` to fetch data.

*   **SearchAdapter**: A two-stage pipeline. Stage 1 uses `ExaProvider` for neural search on retailer domains to find product URLs. Stage 2 uses `FirecrawlProvider` for structured extraction of prices and stock status `[consumer-prices-core/src/jobs/scrape.ts:120-125]()`.
*   **Pinning & Recovery**: Successful matches are "pinned" in the `product_matches` table. Subsequent scrapes attempt to fetch the pinned URL directly. If a pin fails or is out-of-stock 3 times, it is moved to a recovery rotation where it is probed periodically via `getDisabledPinsForRecovery` until it recovers 3 consecutive in-stock observations `[consumer-prices-core/src/db/queries/matches.ts:75-104]()`, `[consumer-prices-core/src/jobs/scrape.ts:96-111]()`.
*   **Normalization**: Raw size strings (e.g., "1.5L", "600g") are parsed into base units to calculate a standardized `unitPrice` for comparison across retailers `[consumer-prices-core/src/jobs/scrape.ts:8-18]()`.

### 2. Validation & Sanity Gates
The `validate.ts` job acts as a cross-retailer price sanity gate between scraping and aggregation.

*   **Outlier Detection**: Products are flagged for manual review if their price deviates significantly from the median.
*   **Status Management**: Flagged items are moved to `review` status in the `product_matches` table and excluded from index calculations until the review workflow resolves it `[consumer-prices-core/src/db/queries/matches.ts:31-44]()`.

### 3. Aggregation & Indexing
The `aggregate.ts` job calculates two primary economic metrics daily:

| Metric | Methodology | Implementation |
| :--- | :--- | :--- |
| **Fixed Basket Index** | Weighted average of the average price of each item across all retailers. | `computeFixedIndex()` `[consumer-prices-core/src/jobs/aggregate.ts:98-121]()` |
| **Value Basket Index** | Weighted average using the *cheapest* available price (floor price) for each item. | `computeValueIndex()` `[consumer-prices-core/src/jobs/aggregate.ts:123-148]()` |

The indices are weighted according to `BasketItem.weight`, allowing the system to simulate a typical household's cost of living `[consumer-prices-core/src/config/types.ts:98-113]()`, `[consumer-prices-core/src/jobs/aggregate.ts:113-115]()`.

### 4. Publish & Redis Pipeline
The `publish.ts` job acts as the handoff point to the World Monitor dashboard. It builds compact JSON snapshots (Overview, Movers, Freshness, Categories) and writes them to Upstash Redis with a 26-hour TTL `[consumer-prices-core/src/jobs/publish.ts:101-104]()`.

*   **Snapshot Building**: Functions like `buildOverviewSnapshot` query the `computed_indices` table to create a consolidated view of market health `[consumer-prices-core/src/snapshots/worldmonitor.ts:189-210]()`.
*   **Freshness Gating**: The job only advances the `seed-meta` timestamp if at least one retailer in the market was successfully scraped within the last 120 minutes (`FRESH_DATA_THRESHOLD_MIN`) `[consumer-prices-core/src/jobs/publish.ts:102-103]()`, `[consumer-prices-core/src/jobs/publish.ts:128-132]()`.

Sources: `[consumer-prices-core/src/jobs/publish.ts:1-166]()`, `[consumer-prices-core/src/jobs/aggregate.ts:1-187]()`, `[consumer-prices-core/src/jobs/scrape.ts:1-171]()`, `[consumer-prices-core/src/snapshots/worldmonitor.ts:1-111]()`

## Database Schema & Code Entities

The PostgreSQL schema manages the relationship between raw retailer products and "Canonical" products used for indexing.

"Database Entity Mapping"
```mermaid
erDiagram
    RETAILERS ||--o{ RETAILER_PRODUCTS : "hosts"
    RETAILER_PRODUCTS ||--o{ PRICE_OBSERVATIONS : "has"
    RETAILER_PRODUCTS ||--o{ PRODUCT_MATCHES : "linked via"
    CANONICAL_PRODUCTS ||--o{ PRODUCT_MATCHES : "matched to"
    CANONICAL_PRODUCTS ||--o{ BASKET_ITEMS : "defines"
    BASKETS ||--o{ BASKET_ITEMS : "contains"
    BASKETS ||--o{ COMPUTED_INDICES : "generates"
    SCRAPE_RUNS ||--o{ PRICE_OBSERVATIONS : "recorded in"

    RETAILERS {
        string slug
        string market_code
        string adapter_key
    }
    PRICE_OBSERVATIONS {
        decimal price
        decimal unit_price
        timestamp observed_at
        boolean in_stock
    }
    PRODUCT_MATCHES {
        string match_status
        timestamp pin_disabled_at
        jsonb evidence_json
    }
```
Sources: `[consumer-prices-core/src/jobs/scrape.ts:31-50]()`, `[consumer-prices-core/src/jobs/aggregate.ts:41-61]()`, `[consumer-prices-core/src/db/queries/matches.ts:3-10]()`

## Frontend Integration

The World Monitor dashboard consumes the scraped data through several specialized panels.

### Consumer Prices Panel
The `ConsumerPricesPanel.ts` is the primary interface for exploring the scraped data. It supports multiple tabs:
*   **Overview**: Displays the current Essentials Index, Value Index, and 30-day change `[src/components/ConsumerPricesPanel.ts:115-120]()`.
*   **Categories**: Breakdown of inflation by category (e.g., Dairy, Produce) `[src/components/ConsumerPricesPanel.ts:176-182]()`.
*   **Movers**: Lists specific products with the largest price increases or decreases `[src/components/ConsumerPricesPanel.ts:117-117]()`.
*   **Spread**: Compares the total basket cost across different retailers in the same market `[src/components/ConsumerPricesPanel.ts:118-118]()`.

### Global Economic Panels
In addition to the core scraper, the economic data layer includes:
*   **Big Mac Panel**: Tracks the Big Mac Index across countries using data from `EconomicServiceClient` `[src/components/BigMacPanel.ts:12-25]()`.
*   **Grocery Basket Panel**: A cross-country comparison of a standard basket of goods `[src/components/GroceryBasketPanel.ts:12-30]()`.
*   **Fuel Prices Panel**: Tracks global gasoline and diesel prices `[src/components/FuelPricesPanel.ts:12-30]()`.

### Data Fetching & Resilience
The frontend uses a `ConsumerPricesServiceClient` with built-in circuit breakers to fetch data from the backend. It also utilizes `getHydratedData` to bootstrap initial state from the server-rendered payload, reducing time-to-first-paint `[src/services/consumer-prices/index.ts:42-71]()`, `[src/services/consumer-prices/index.ts:139-143]()`.

Sources: `[src/components/ConsumerPricesPanel.ts:1-192]()`, `[src/services/consumer-prices/index.ts:1-166]()`, `[src/components/BigMacPanel.ts:1-40]()`, `[src/components/GroceryBasketPanel.ts:1-40]()`

---

# Page: Economic Data Seeding

# Economic Data Seeding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/worldmonitor/economic/v1/get_bls_series.proto](proto/worldmonitor/economic/v1/get_bls_series.proto)
- [proto/worldmonitor/intelligence/v1/get_country_energy_profile.proto](proto/worldmonitor/intelligence/v1/get_country_energy_profile.proto)
- [scripts/_imf-weo-content-age-helpers.mjs](scripts/_imf-weo-content-age-helpers.mjs)
- [scripts/_trade-parse-utils.mjs](scripts/_trade-parse-utils.mjs)
- [scripts/post-pr3427-force-refresh.mjs](scripts/post-pr3427-force-refresh.mjs)
- [scripts/post-pr3487-force-refresh.mjs](scripts/post-pr3487-force-refresh.mjs)
- [scripts/seed-bls-series.mjs](scripts/seed-bls-series.mjs)
- [scripts/seed-comtrade-bilateral-hs4.mjs](scripts/seed-comtrade-bilateral-hs4.mjs)
- [scripts/seed-correlation.mjs](scripts/seed-correlation.mjs)
- [scripts/seed-economic-calendar.mjs](scripts/seed-economic-calendar.mjs)
- [scripts/seed-economy.mjs](scripts/seed-economy.mjs)
- [scripts/seed-energy-spine.mjs](scripts/seed-energy-spine.mjs)
- [scripts/seed-imf-external.mjs](scripts/seed-imf-external.mjs)
- [scripts/seed-imf-growth.mjs](scripts/seed-imf-growth.mjs)
- [scripts/seed-imf-labor.mjs](scripts/seed-imf-labor.mjs)
- [scripts/seed-imf-macro.mjs](scripts/seed-imf-macro.mjs)
- [scripts/seed-recovery-external-debt.mjs](scripts/seed-recovery-external-debt.mjs)
- [scripts/seed-recovery-fiscal-space.mjs](scripts/seed-recovery-fiscal-space.mjs)
- [scripts/seed-recovery-import-hhi.mjs](scripts/seed-recovery-import-hhi.mjs)
- [scripts/seed-recovery-reserve-adequacy.mjs](scripts/seed-recovery-reserve-adequacy.mjs)
- [scripts/seed-research.mjs](scripts/seed-research.mjs)
- [scripts/seed-security-advisories.mjs](scripts/seed-security-advisories.mjs)
- [scripts/seed-supply-chain-trade.mjs](scripts/seed-supply-chain-trade.mjs)
- [scripts/seed-trade-flows.mjs](scripts/seed-trade-flows.mjs)
- [scripts/shared/comtrade-reporter-overrides.json](scripts/shared/comtrade-reporter-overrides.json)
- [scripts/verify-import-hhi-coverage.mjs](scripts/verify-import-hhi-coverage.mjs)
- [server/worldmonitor/economic/v1/get-bls-series.ts](server/worldmonitor/economic/v1/get-bls-series.ts)
- [server/worldmonitor/intelligence/v1/_comtrade-reporters.ts](server/worldmonitor/intelligence/v1/_comtrade-reporters.ts)
- [server/worldmonitor/intelligence/v1/get-country-energy-profile.ts](server/worldmonitor/intelligence/v1/get-country-energy-profile.ts)
- [server/worldmonitor/trade/v1/list-comtrade-flows.ts](server/worldmonitor/trade/v1/list-comtrade-flows.ts)
- [src/app/desktop-updater.ts](src/app/desktop-updater.ts)
- [src/components/CotPositioningPanel.ts](src/components/CotPositioningPanel.ts)
- [src/components/CountersPanel.ts](src/components/CountersPanel.ts)
- [src/components/DownloadBanner.ts](src/components/DownloadBanner.ts)
- [src/components/EconomicCalendarPanel.ts](src/components/EconomicCalendarPanel.ts)
- [src/services/imf-country-data.ts](src/services/imf-country-data.ts)
- [src/styles/rtl-overrides.css](src/styles/rtl-overrides.css)
- [src/utils/country-codes.ts](src/utils/country-codes.ts)
- [tests/comtrade-bilateral-hs4.test.mjs](tests/comtrade-bilateral-hs4.test.mjs)
- [tests/country-codes-toiso2.test.mjs](tests/country-codes-toiso2.test.mjs)
- [tests/energy-spine-seed.test.mjs](tests/energy-spine-seed.test.mjs)
- [tests/imf-country-data.test.mts](tests/imf-country-data.test.mts)
- [tests/imf-weo-content-age.test.mjs](tests/imf-weo-content-age.test.mjs)
- [tests/resilience-trade-policy-formula.test.mts](tests/resilience-trade-policy-formula.test.mts)
- [tests/seed-comtrade-5xx-retry.test.mjs](tests/seed-comtrade-5xx-retry.test.mjs)
- [tests/seed-comtrade-bilateral-freshness-gate.test.mjs](tests/seed-comtrade-bilateral-freshness-gate.test.mjs)
- [tests/seed-economy-fred-concurrency.test.mjs](tests/seed-economy-fred-concurrency.test.mjs)
- [tests/seed-empty-data-is-failure.test.mjs](tests/seed-empty-data-is-failure.test.mjs)
- [tests/seed-imf-extended.test.mjs](tests/seed-imf-extended.test.mjs)
- [tests/seed-recovery-fiscal-space.test.mts](tests/seed-recovery-fiscal-space.test.mts)
- [tests/seed-recovery-import-hhi.test.mjs](tests/seed-recovery-import-hhi.test.mjs)
- [tests/seed-supply-chain-trade-wto-resilience.test.mjs](tests/seed-supply-chain-trade-wto-resilience.test.mjs)
- [tests/seed-trade-flows-period-gate.test.mjs](tests/seed-trade-flows-period-gate.test.mjs)
- [tests/seeder-validation-floors.test.mjs](tests/seeder-validation-floors.test.mjs)
- [tests/trade-policy-tariffs.test.mjs](tests/trade-policy-tariffs.test.mjs)

</details>



The economic data seeding pipeline is a collection of Node.js scripts responsible for fetching, normalizing, and publishing global economic indicators to a Redis-based shared cache. This system ensures that high-latency or rate-limited external APIs (FRED, EIA, BIS, WTO, UN Comtrade) do not block frontend requests. Data is fetched asynchronously on a schedule and served to the client via Vercel Edge Functions that read directly from the seeded Redis keys.

### Data Flow Architecture

The seeding process follows a "Railway Writes, Vercel Reads" pattern to maintain high availability and performance.

1.  **Ingestion**: Seeding scripts run on a recurring schedule (CRON) via a relay server or Railway tasks.
2.  **Normalization**: Raw data from multiple providers (e.g., FRED for macro, EIA for energy, UN Comtrade for trade flows) is transformed into standardized Protobuf-compatible JSON structures.
3.  **Atomic Publishing**: Data is written to a staging key in Redis before being moved to the canonical key to prevent partial reads [scripts/_seed-utils.mjs:160-186]().
4.  **Edge Serving**: Vercel Edge Functions (e.g., `getFredSeriesBatch`) fetch the pre-computed data from Redis with minimal latency.

#### Economic Data Ingestion Pipeline
```mermaid
graph TD
    subgraph "External Providers"
        FRED["FRED (St. Louis Fed)"]
        EIA["EIA (Energy Dept)"]
        SSE["Shanghai Shipping Exchange"]
        WTO["WTO API"]
        COM["UN Comtrade"]
    end

    subgraph "Seeding Scripts (Railway/Node.js)"
        SE["seed-economy.mjs"]
        SSCT["seed-supply-chain-trade.mjs"]
        STF["seed-trade-flows.mjs"]
        SHHI["seed-recovery-import-hhi.mjs"]
    end

    subgraph "Persistence (Upstash Redis)"
        R_MACRO["economic:fred:v1:*"]
        R_ENERGY["economic:energy:v1:all"]
        R_TRADE["supply_chain:shipping:v2"]
        R_FLOWS["comtrade:flows:v1"]
        R_HHI["resilience:recovery:import-hhi:v1"]
    end

    FRED --> SE
    EIA --> SE
    SSE --> SSCT
    WTO --> SSCT
    COM --> STF
    COM --> SHHI

    SE --> R_MACRO
    SE --> R_ENERGY
    SSCT --> R_TRADE
    STF --> R_FLOWS
    SHHI --> R_HHI

    subgraph "API Layer (Vercel Edge)"
        V_FRED["getFredSeriesBatch"]
        V_ENERGY["getEnergyPrices"]
        V_TRADE["listComtradeFlows"]
    end

    R_MACRO --> V_FRED
    R_ENERGY --> V_ENERGY
    R_FLOWS --> V_TRADE
```
Sources: [scripts/seed-economy.mjs:12-23](), [scripts/seed-supply-chain-trade.mjs:18-23](), [scripts/seed-trade-flows.mjs:10-12](), [scripts/seed-recovery-import-hhi.mjs:12-15]()

---

### Macroeconomic & Energy Seeding (`seed-economy.mjs`)

This script manages the primary macroeconomic indicators and energy market data.

*   **FRED Series**: Fetches 24 critical series including Federal Funds Rate (`FEDFUNDS`), 10-Year Treasury Yield (`DGS10`), VIX Index (`VIXCLS`), and M2 Money Supply (`M2SL`) [scripts/seed-economy.mjs:70-70]().
*   **Concurrency Control**: To prevent "Deploy Crashed" alerts during proxy failures, the script uses a concurrency limit of 12 for FRED fetches [scripts/seed-economy.mjs:75-78]().
*   **Economic Stress Index**: Computes a composite score based on yield curves (`T10Y2Y`), volatility (`VIXCLS`), financial stress (`STLFSI4`), supply chain pressure (`GSCPI`), and job claims (`ICSA`) [scripts/seed-economy.mjs:85-92]().
*   **Energy Prices**: Connects to the EIA API with transient error retries to retrieve spot prices and inventory levels [scripts/seed-economy.mjs:46-68]().

**Key Functions:**
*   `computeStressIndex(fr)`: Scans observations backwards to skip null sentinels and calculates a weighted average of stress components [scripts/seed-economy.mjs:144-180]().
*   `extractGscpiObservations(parsed)`: Normalizes GSCPI data which is seeded separately by `ais-relay` [scripts/seed-economy.mjs:112-116]().

Sources: [scripts/seed-economy.mjs:38-116](), [scripts/seed-economy.mjs:144-180]()

---

### Supply Chain & Trade Seeding (`seed-supply-chain-trade.mjs`)

Focuses on global logistics, shipping costs, and trade policy barriers.

| Indicator Type | Source | Implementation Detail |
| :--- | :--- | :--- |
| **Shipping Rates** | FRED | Fetches Freight PPI and Transportation Services indices [scripts/seed-supply-chain-trade.mjs:90-93]() |
| **Container Indices** | SSE | Scrapes SCFI and CCFI from the Shanghai Shipping Exchange [scripts/seed-supply-chain-trade.mjs:144-150]() |
| **Trade Barriers** | WTO | Dynamically fetches reporter list and calculates tariff gaps [scripts/seed-supply-chain-trade.mjs:59-75]() |
| **Customs Revenue** | Treasury | Monthly data tracked with a 24h TTL [scripts/seed-supply-chain-trade.mjs:37-37]() |

**Spike Detection**: The script implements a `detectSpike` function using a 2-standard-deviation threshold over a history of at least 3 observations [scripts/seed-supply-chain-trade.mjs:95-104]().

Sources: [scripts/seed-supply-chain-trade.mjs:34-37](), [scripts/seed-supply-chain-trade.mjs:59-104](), [scripts/seed-supply-chain-trade.mjs:144-150]()

---

### UN Comtrade & Bilateral Trade Pipeline

The system utilizes specialized scripts to handle the complex, rate-limited UN Comtrade API for strategic trade analysis.

#### 1. Strategic Trade Flows (`seed-trade-flows.mjs`)
Seeds trade data for strategic commodities (Energy, Semiconductors, Critical Minerals) for major economies like USA, China, and India [scripts/seed-trade-flows.mjs:40-49]().
*   **Coverage Gates**: Enforces a global coverage ratio of 70% and a per-reporter ratio of 40% to prevent publishing "flatlined" data [scripts/seed-trade-flows.mjs:25-30]().
*   **Transient Retries**: Implements up to two retries for 5xx errors with exponential backoff (5s, 15s) [scripts/seed-trade-flows.mjs:115-142]().

#### 2. Import Concentration (HHI) (`seed-recovery-import-hhi.mjs`)
Calculates the Herfindahl-Hirschman Index (HHI) for import concentration to assess national resilience [scripts/seed-recovery-import-hhi.mjs:158-160]().
*   **Quota Management**: Uses a multi-key rotation system (`COMTRADE_API_KEYS`) and configurable per-key delays [scripts/seed-recovery-import-hhi.mjs:36-43]().
*   **Checkpointing**: Saves partial progress every 25 successful fetches to survive timeouts [scripts/seed-recovery-import-hhi.mjs:26-28]().
*   **Validation**: Rejects snapshots that do not meet a 135-country floor or miss critical "watched" reporters (AE, RU, NO, CH) [scripts/seed-recovery-import-hhi.mjs:127-132](), [tests/seed-recovery-import-hhi.test.mjs:64-90]().

#### 3. Bilateral HS4 Trade (`seed-comtrade-bilateral-hs4.mjs`)
Tracks granular trade pairs for 20 strategic HS4-coded products [scripts/seed-comtrade-bilateral-hs4.mjs:65-70]().
*   **Freshness Gate**: Skips runs if data was updated within the last 24 days to protect the 500-call/month API quota [scripts/seed-comtrade-bilateral-hs4.mjs:35-46]().

Sources: [scripts/seed-trade-flows.mjs:25-49](), [scripts/seed-recovery-import-hhi.mjs:26-43](), [scripts/seed-comtrade-bilateral-hs4.mjs:35-70]()

---

### Fiscal & Macroeconomic Resilience

These scripts seed the Country Resilience Index (CRI) with data from the IMF World Economic Outlook (WEO).

*   **Fiscal Space (`seed-recovery-fiscal-space.mjs`)**: Computes the IMF DSA debt-sustainability gap [scripts/seed-recovery-fiscal-space.mjs:108-119]().
    *   **Inflation Cap**: Drops the gap indicator if inflation exceeds 10%, as high inflation mechanically erodes debt ratios in a misleading way [scripts/seed-recovery-fiscal-space.mjs:16-35]().
    *   **Year Alignment**: Uses `latestCommonYear` to ensure debt, growth, and inflation data all originate from the same WEO vintage [scripts/seed-recovery-fiscal-space.mjs:74-84]().
*   **IMF Macro (`seed-imf-macro.mjs`)**: Fetches core indicators like CPI inflation, Current Account % GDP, and Government Revenue [scripts/seed-imf-macro.mjs:48-56](). It uses a 35-day TTL to match the IMF release cadence [scripts/seed-imf-macro.mjs:10-10]().

Sources: [scripts/seed-recovery-fiscal-space.mjs:16-119](), [scripts/seed-imf-macro.mjs:10-56]()

---

### Economic Calendar Seeding (`seed-economic-calendar.mjs`)

This script aggregates major central bank and macroeconomic release dates.

*   **FOMC/ECB Scraping**: Attempts to scrape official calendars for rate decision dates [scripts/seed-economic-calendar.mjs:52-125]().
*   **Fallback Logic**: If scraping fails, it reverts to hardcoded dates for 2026 meetings [scripts/seed-economic-calendar.mjs:26-39]().
*   **Eurostat Integration**: Fetches EU-specific release schedules for HICP and GDP [scripts/seed-economic-calendar.mjs:43-47]().

#### Seeding Utility & Logic Map
```mermaid
graph LR
    subgraph "Scripts (Code Space)"
        SU["_seed-utils.mjs"]
        SHHI["seed-recovery-import-hhi.mjs"]
        SE["seed-economy.mjs"]
    end

    subgraph "Logic Entities"
        ALS["acquireLockSafely"]
        AP["atomicPublish"]
        RKC["resolveImportHhiRuntimeConfig"]
        CSI["computeStressIndex"]
    end

    subgraph "External Resources"
        REDIS["Upstash Redis"]
        COM["Comtrade API"]
        FRED["FRED API"]
    end

    SU -- "exports" --> ALS
    SU -- "exports" --> AP
    
    SHHI -- "calls" --> ALS
    SHHI -- "uses" --> RKC
    RKC -- "configures" --> COM
    
    SE -- "uses" --> CSI
    CSI -- "processes" --> FRED
    
    AP -- "writes to" --> REDIS
```
Sources: [scripts/_seed-utils.mjs:1-15](), [scripts/seed-recovery-import-hhi.mjs:82-96](), [scripts/seed-economy.mjs:144-180]()

---

### Desktop Update & Metadata Pipeline

The system also seeds metadata required for the desktop application lifecycle.

*   **Desktop Updater (`DesktopUpdater.ts`)**: Polls the version API every 6 hours to check for newer builds [src/app/desktop-updater.ts:26-26]().
*   **Platform Detection**: Maps OS and Architecture to specific download artifacts (e.g., `macos-arm64`, `windows-msi`) [src/app/desktop-updater.ts:124-148]().
*   **Download Banners**: Provides typed download links based on the detected platform [src/components/DownloadBanner.ts:30-39]().

Sources: [src/app/desktop-updater.ts:26-148](), [src/components/DownloadBanner.ts:30-39]()

---

# Page: MCP Integration & Widget Builder

# MCP Integration & Widget Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.zh-CN.md](README.zh-CN.md)
- [api/api-route-exceptions.json](api/api-route-exceptions.json)
- [api/mcp.ts](api/mcp.ts)
- [api/mcp/constants.ts](api/mcp/constants.ts)
- [api/mcp/handler.ts](api/mcp/handler.ts)
- [api/mcp/types.ts](api/mcp/types.ts)
- [api/mcp/ui/shell.ts](api/mcp/ui/shell.ts)
- [docs/mcp-apps.mdx](docs/mcp-apps.mdx)
- [docs/mcp-overview.mdx](docs/mcp-overview.mdx)
- [e2e/widget-builder.spec.ts](e2e/widget-builder.spec.ts)
- [middleware.ts](middleware.ts)
- [public/.well-known/api-catalog](public/.well-known/api-catalog)
- [public/.well-known/mcp-registry-auth](public/.well-known/mcp-registry-auth)
- [public/.well-known/mcp/docs-server-card.json](public/.well-known/mcp/docs-server-card.json)
- [public/.well-known/mcp/server-card.json](public/.well-known/mcp/server-card.json)
- [public/agent.txt](public/agent.txt)
- [public/agents.md](public/agents.md)
- [public/api/llms.txt](public/api/llms.txt)
- [public/developers.md](public/developers.md)
- [public/llms-full.txt](public/llms-full.txt)
- [public/llms.txt](public/llms.txt)
- [public/mcp-server.md](public/mcp-server.md)
- [public/openapi.md](public/openapi.md)
- [public/robots.txt](public/robots.txt)
- [public/sdks.md](public/sdks.md)
- [public/sitemap.xml](public/sitemap.xml)
- [server.json](server.json)
- [src/components/CustomWidgetPanel.ts](src/components/CustomWidgetPanel.ts)
- [src/components/WidgetChatModal.ts](src/components/WidgetChatModal.ts)
- [src/config/variant-meta.ts](src/config/variant-meta.ts)
- [src/config/variant.ts](src/config/variant.ts)
- [src/services/panel-gating.ts](src/services/panel-gating.ts)
- [src/services/widget-store.ts](src/services/widget-store.ts)
- [src/utils/widget-sanitizer.ts](src/utils/widget-sanitizer.ts)
- [tests/live-api-cache-auth-regression.test.mjs](tests/live-api-cache-auth-regression.test.mjs)
- [tests/llms-txt-mcp-tools.test.mjs](tests/llms-txt-mcp-tools.test.mjs)
- [tests/mcp-capability-parity.test.mjs](tests/mcp-capability-parity.test.mjs)
- [tests/mcp-jmespath.test.mjs](tests/mcp-jmespath.test.mjs)
- [tests/mcp-registry-artifacts.test.mjs](tests/mcp-registry-artifacts.test.mjs)
- [tests/mcp-resources.test.mjs](tests/mcp-resources.test.mjs)
- [tests/mcp-tools-list-compression.test.mjs](tests/mcp-tools-list-compression.test.mjs)
- [tests/mcp-transport-conformance.test.mjs](tests/mcp-transport-conformance.test.mjs)
- [tests/mcp.test.mjs](tests/mcp.test.mjs)
- [tests/middleware-bot-gate.test.mts](tests/middleware-bot-gate.test.mts)
- [tests/variant-meta-index-html-drift.test.mts](tests/variant-meta-index-html-drift.test.mts)
- [tests/widget-builder.test.mjs](tests/widget-builder.test.mjs)
- [tests/widget-store.test.mts](tests/widget-store.test.mts)

</details>



World Monitor extends its core intelligence dashboard capabilities through the **Model Context Protocol (MCP)** and an **AI-powered Widget Builder**. These systems allow users to integrate external data sources and generate custom visualization panels using natural language, bridging the gap between static geopolitical data and dynamic, user-defined intelligence needs.

## MCP Integration

The Model Context Protocol (MCP) integration enables World Monitor to act as a high-performance server for MCP-compatible clients (Claude Desktop, Cursor, etc.) while also allowing the dashboard to connect to external data providers. The system implements the Model Context Protocol to expose World Monitor's live global-intelligence stack—including markets, conflict events, and military posture—as machine-readable tools.

### Architecture & Protocol Negotiation
The MCP implementation resides in the `api/mcp/` directory, with a thin re-export shim at `api/mcp.ts` to preserve the Vercel edge route [api/mcp.ts:1-25](). The server supports protocol versions `2025-03-26` and `2025-06-18`, negotiating the version during the `initialize` handshake [api/mcp.ts:35-41](). It supports both standard JSON-RPC over HTTP and SSE (Server-Sent Events) transports for clients advertising `text/event-stream` [api/mcp/handler.ts:119-129]().

### Security & Public Discovery
The system implements a "public discovery" model where metadata is accessible without authentication to allow agents to learn server capabilities before challenging for credentials [api/mcp/handler.ts:34-52]().
*   **Public Methods**: `initialize`, `tools/list`, `resources/list`, and `prompts/list` are servable without credentials [api/mcp/handler.ts:63-73]().
*   **Protected Data**: Methods that return live intelligence data (`tools/call` and data-bearing `resources/read`) require either an OAuth 2.1 Bearer token or a `X-WorldMonitor-Key` [api/mcp/handler.ts:57-62, 79-82]().
*   **Quota Management**: Pro users are subject to a daily reservation of 50 quota-consuming calls, managed via an INCR-first reservation loop in Redis [api/mcp/quota.ts:41-45]().

### MCP Workflow
The system maps internal intelligence services to a standardized tool registry.

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `TOOL_REGISTRY` | Merged catalog of RPC-based and cache-backed intelligence tools | [api/mcp/registry/index.ts:83-85]() |
| `dispatchToolsCall` | Router that executes requested tools and handles telemetry/budgets | [api/mcp/dispatch.ts:48-50]() |
| `McpAuthContext` | Resolved identity containing principal ID and entitlement tier | [api/mcp/types.ts:65]() |
| `evaluateFreshness` | Logic determining if tool output is stale based on `seed-meta` timestamps | [api/mcp/freshness.ts:111]() |

For technical implementation details, see **[MCP Proxy & Data Connectors](#17.1)**.

---

## Widget Builder & Custom Panels

The Widget Builder is an AI-driven system that allows users to create bespoke visualization panels using natural language prompts. It utilizes a specialized LLM agent to generate HTML, CSS, and (in Pro mode) JavaScript to visualize data fetched from World Monitor's internal APIs.

### Natural Language to Code Mapping
The following diagram illustrates how user intent is transformed into a functional UI component within the `WidgetChatModal` and stored via the `widget-store`.

**Widget Generation & Security Flow**
```mermaid
graph TD
    User["User Prompt"] -- "Natural Language" --> ChatModal["WidgetChatModal"]
    ChatModal -- "POST /widget-agent" --> Relay["ais-relay.cjs (Railway)"]
    Relay -- "isWidgetEndpointAllowed" --> Guard["isWidgetEndpointAllowed()"]
    Guard -- "fetch(api.worldmonitor.app)" --> WM_API["DataLoaderManager"]
    Relay -- "SSE (html_complete)" --> ChatModal
    ChatModal -- "sanitizeWidgetHtml" --> Sanitizer["widget-sanitizer.ts"]
    Sanitizer -- "saveWidget" --> Store["widget-store.ts"]
    Store -- "render" --> Panel["CustomWidgetPanel"]

    subgraph "Natural Language Space"
    User
    ChatModal
    end

    subgraph "Code Entity Space"
    Relay
    Guard
    Sanitizer
    Store
    Panel
    end
```
Sources: [src/components/WidgetChatModal.ts:63-106](), [scripts/ais-relay.cjs:98-107](), [tests/widget-builder.test.mjs:97-101](), [src/services/widget-store.ts:50-85](), [src/utils/widget-sanitizer.ts:90-110]()

### SSRF Guardrails & Sanitization
Because the Widget Builder can fetch data from internal APIs, the `ais-relay.cjs` implements a strict SSRF guard.
*   **Endpoint Allowlist**: The `isWidgetEndpointAllowed` function restricts the agent to `/api/` prefixes and explicitly blocks dangerous inference or write paths like `deduct-situation` [tests/widget-builder.test.mjs:97-107, 127-141]().
*   **HTML Sanitization**: All generated code passes through `widget-sanitizer.ts`, which uses `DOMPurify` to strip unsafe tags and attributes [src/utils/widget-sanitizer.ts:3-19]().
*   **Pro Capabilities**: Pro widgets can use `Chart.js` for advanced visualization, rendered within a sandboxed `iframe` [src/utils/widget-sanitizer.ts:57-87]().

### Data Persistence
Widgets and their metadata (titles, prompts, conversation history) are persisted in `localStorage`. 

**Entity Association**
| System Concept | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Agent Key** | `WIDGET_AGENT_KEY` | [scripts/ais-relay.cjs:57-60]() |
| **Body Limit** | `163840` (160KB) | [tests/widget-builder.test.mjs:84-88]() |
| **Storage Key** | `wm-custom-widgets` | [src/services/widget-store.ts:5]() |
| **Sandbox Page** | `/wm-widget-sandbox.html` | [src/utils/widget-sanitizer.ts:138]() |

For details on the AI agent and rendering logic, see **[Widget Builder & Custom Panels](#17.2)**.

---

## Analytics & Monitoring
Both MCP and Widget Builder interactions are tracked to monitor feature engagement and success rates.

*   **MCP Telemetry**: Emits structured logs for `tools/call` and `initialize` events, including tool names and principal IDs [api/mcp/telemetry.ts:54-61]().
*   **Usage Tracking**: The `createMcpUsage` utility tracks phase-to-reason mapping for the `/mcp` funnel [api/mcp/usage.ts:31, 62-67]().
*   **Bot Protection**: The `middleware.ts` bot gate explicitly allows AI crawlers to access `llms.txt` and `product-catalog` while blocking them from general `/api/` paths [middleware.ts:19-46]().

Sources: [api/mcp/telemetry.ts:54-61](), [api/mcp/usage.ts:31](), [middleware.ts:19-46]()

---

# Page: MCP Proxy & Data Connectors

# MCP Proxy & Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.husky/pre-push](.husky/pre-push)
- [SECURITY.md](SECURITY.md)
- [api/_notification-webhook-ssrf.ts](api/_notification-webhook-ssrf.ts)
- [api/api-route-exceptions.json](api/api-route-exceptions.json)
- [api/mcp-proxy.ts](api/mcp-proxy.ts)
- [api/mcp.ts](api/mcp.ts)
- [api/mcp/constants.ts](api/mcp/constants.ts)
- [api/mcp/handler.ts](api/mcp/handler.ts)
- [api/mcp/types.ts](api/mcp/types.ts)
- [docs/Docs_To_Review/README.md](docs/Docs_To_Review/README.md)
- [docs/adding-endpoints.mdx](docs/adding-endpoints.mdx)
- [docs/agent-discovery.mdx](docs/agent-discovery.mdx)
- [docs/api-brief.mdx](docs/api-brief.mdx)
- [docs/api-commerce.mdx](docs/api-commerce.mdx)
- [docs/api-notifications.mdx](docs/api-notifications.mdx)
- [docs/api-oauth.mdx](docs/api-oauth.mdx)
- [docs/api-platform.mdx](docs/api-platform.mdx)
- [docs/api-proxies.mdx](docs/api-proxies.mdx)
- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/mcp-error-catalog.mdx](docs/mcp-error-catalog.mdx)
- [docs/mcp-jmespath.mdx](docs/mcp-jmespath.mdx)
- [docs/mcp-quickstart.mdx](docs/mcp-quickstart.mdx)
- [docs/mcp-tools-reference.mdx](docs/mcp-tools-reference.mdx)
- [docs/panels/chat-analyst.mdx](docs/panels/chat-analyst.mdx)
- [docs/panels/daily-market-brief.mdx](docs/panels/daily-market-brief.mdx)
- [docs/panels/deduction.mdx](docs/panels/deduction.mdx)
- [docs/panels/latest-brief.mdx](docs/panels/latest-brief.mdx)
- [docs/panels/regional-intelligence.mdx](docs/panels/regional-intelligence.mdx)
- [docs/usage-auth.mdx](docs/usage-auth.mdx)
- [docs/usage-errors.mdx](docs/usage-errors.mdx)
- [docs/usage-quickstart.mdx](docs/usage-quickstart.mdx)
- [docs/usage-rate-limits.mdx](docs/usage-rate-limits.mdx)
- [public/.well-known/mcp/server-card.json](public/.well-known/mcp/server-card.json)
- [scripts/check-unicode-safety.mjs](scripts/check-unicode-safety.mjs)
- [scripts/enforce-mintlify-reserved-slugs.mjs](scripts/enforce-mintlify-reserved-slugs.mjs)
- [scripts/enforce-rate-limit-policies.mjs](scripts/enforce-rate-limit-policies.mjs)
- [scripts/lib/notification-webhook-ssrf.cjs](scripts/lib/notification-webhook-ssrf.cjs)
- [server/_shared/api-key-rate-limit.ts](server/_shared/api-key-rate-limit.ts)
- [server/_shared/ip-address-classification.ts](server/_shared/ip-address-classification.ts)
- [server/worldmonitor/shipping/v2/register-webhook.ts](server/worldmonitor/shipping/v2/register-webhook.ts)
- [server/worldmonitor/shipping/v2/webhook-shared.ts](server/worldmonitor/shipping/v2/webhook-shared.ts)
- [src-tauri/open-url-safety.test.mjs](src-tauri/open-url-safety.test.mjs)
- [src-tauri/src/cache_bounds.rs](src-tauri/src/cache_bounds.rs)
- [src/components/McpConnectModal.ts](src/components/McpConnectModal.ts)
- [src/services/mcp-store.ts](src/services/mcp-store.ts)
- [tests/api-key-rate-limit.test.mts](tests/api-key-rate-limit.test.mts)
- [tests/edge-functions.test.mjs](tests/edge-functions.test.mjs)
- [tests/live-api-cache-auth-regression.test.mjs](tests/live-api-cache-auth-regression.test.mjs)
- [tests/mcp-api-parity.test.mjs](tests/mcp-api-parity.test.mjs)
- [tests/mcp-capability-parity.test.mjs](tests/mcp-capability-parity.test.mjs)
- [tests/mcp-jmespath-doc-parity.test.mjs](tests/mcp-jmespath-doc-parity.test.mjs)
- [tests/mcp-jmespath.test.mjs](tests/mcp-jmespath.test.mjs)
- [tests/mcp-presets.test.mjs](tests/mcp-presets.test.mjs)
- [tests/mcp-proxy.test.mjs](tests/mcp-proxy.test.mjs)
- [tests/mcp-resources.test.mjs](tests/mcp-resources.test.mjs)
- [tests/mcp-tools-list-compression.test.mjs](tests/mcp-tools-list-compression.test.mjs)
- [tests/mcp-tools-reference-docs.test.mjs](tests/mcp-tools-reference-docs.test.mjs)
- [tests/mcp-transport-conformance.test.mjs](tests/mcp-transport-conformance.test.mjs)
- [tests/mcp.test.mjs](tests/mcp.test.mjs)
- [tests/notification-webhook-ssrf.test.mts](tests/notification-webhook-ssrf.test.mts)
- [tests/shipping-v2-handler.test.mjs](tests/shipping-v2-handler.test.mjs)

</details>



The Model Context Protocol (MCP) integration allows World Monitor to ingest real-time data from external, third-party sources directly into the dashboard via a standardized JSON-RPC over HTTP/SSE transport. This system enables users to extend the intelligence capabilities of the platform by connecting to specialized tools. Additionally, World Monitor provides its own **PRO MCP Server** to expose its internal curated intelligence to external AI agents like Claude Desktop.

## System Architecture & Data Flow

The MCP integration is split between a client-side management layer, a server-side proxy for external connectors, and a dedicated provider for internal data.

### MCP Interaction Sequence

The following diagram illustrates the flow from a user selecting a preset to the `McpDataPanel` rendering live data.

**Diagram: MCP Initialization and Data Fetching Flow**
```mermaid
sequenceDiagram
    participant U as "User (UI)"
    participant M as "McpConnectModal.ts"
    participant P as "mcp-proxy.ts (Edge)"
    participant S as "External MCP Server"

    U->>M: "Select Preset (e.g., Exa Search)"
    M->>P: "GET /api/mcp-proxy?serverUrl=... (List Tools)"
    P->>S: "POST /initialize (JSON-RPC)"
    S-->>P: "protocolVersion, capabilities"
    P->>S: "POST /notifications/initialized"
    P->>S: "POST /tools/list"
    S-->>P: "{ tools: [...] }"
    P-->>M: "tools JSON"
    M->>U: "Show Tool Config"
    U->>M: "Click 'Add Panel'"
    M->>M: "Save to mcp-store.ts"
    M->>U: "Create McpDataPanel.ts"
    loop "Every refreshIntervalMs"
        McpDataPanel->>P: "POST /api/mcp-proxy (Call Tool)"
        P->>S: "POST /tools/call { name, arguments }"
        S-->>P: "{ result: { content: [...] } }"
        P-->>McpDataPanel: "result JSON"
        McpDataPanel->>McpDataPanel: "renderResult()"
    end
```
**Sources:** `[api/mcp-proxy.ts:154-173]()`, `[api/mcp-proxy.ts:241-260]()`, `[api/mcp-proxy.ts:68-70]()`

## Server-Side Proxy (`mcp-proxy.ts`)

The `mcp-proxy.ts` edge function acts as a secure gateway for client-initiated external connections. It abstracts transport versions and enforces security constraints.

### Key Responsibilities
*   **Protocol Negotiation:** Handles the `initialize` and `notifications/initialized` handshake required by the MCP spec. It defaults to `2025-03-26` `[api/mcp-proxy.ts:69-69]()`.
*   **Transport Support:** Supports standard JSON-RPC over HTTP. It includes specific handling for SSE (Server-Sent Events) where the server emits an `endpoint` event `[api/mcp-proxy.ts:245-255]()`.
*   **SSRF Protection:** Validates all `serverUrl` inputs against `BLOCKED_HOSTNAMES` and performs DNS resolution to block private/reserved IP addresses via `isBlockedResolvedAddress` `[api/mcp-proxy.ts:75-84]()`, `[api/mcp-proxy.ts:154-178]()`.
*   **Audit Logging:** Implements `logProxyCall` to record target hosts and status codes without leaking sensitive header values `[api/mcp-proxy.ts:39-57]()`.
*   **Rate Limiting:** Enforces a per-IP rate limit (30/min) sourced from `ENDPOINT_RATE_POLICIES['/api/mcp-proxy']` to prevent abuse `[api/mcp-proxy.ts:25-36]()`.

**Sources:** `[api/mcp-proxy.ts:1-129]()`, `[api/mcp-proxy.ts:154-180]()`

## PRO MCP Server (`api/mcp.ts`)

World Monitor exposes its internal data layer via a PRO-only MCP server. This allows external tools (like Claude Desktop) to query World Monitor's real-time intelligence.

### Tool Registry
The server implements 41 live tools mapped to logical domain groups. These tools read directly from the curated bootstrap cache.
*   `get_market_data`: Equity quotes, commodities (GC=F), crypto, and FX rates `[public/.well-known/mcp/server-card.json:33-35]()`.
*   `get_conflict_events`: UCDP conflict events and country risk scores `[public/.well-known/mcp/server-card.json:37-39]()`.
*   `get_military_posture`: Theater posture assessment and military risk scores `[public/.well-known/mcp/server-card.json:53-55]()`.
*   `get_news_intelligence`: AI-classified geopolitical threat news summaries `[public/.well-known/mcp/server-card.json:45-47]()`.

### Implementation Details
*   **Protocol Versions:** Supports `2025-03-26` and `2025-06-18` (negotiated by default) `[api/mcp.ts:35-41]()`.
*   **Public Discovery:** Discovery methods (`initialize`, `tools/list`, `resources/list`) are public to allow agent scanners to learn server capabilities without initial auth `[api/mcp/handler.ts:34-62]()`.
*   **Auth Wall:** Data-bearing methods (`tools/call`, `resources/read` for templates) require a valid `Bearer` token or `X-WorldMonitor-Key` `[api/mcp/handler.ts:57-62]()`, `[tests/mcp.test.mjs:82-94]()`.
*   **JMESPath Projection:** Supports server-side projection via `applyJmespath` to trim large payloads before they cross the wire `[api/mcp.ts:44-44]()`, `[tests/mcp-jmespath.test.mjs:94-106]()`.

**Sources:** `[api/mcp.ts:1-71]()`, `[api/mcp/handler.ts:63-73]()`, `[public/.well-known/mcp/server-card.json:1-115]()`

## Component Association Map

The following diagram bridges the conceptual "MCP Data Source" to the specific classes and files in the codebase.

**Diagram: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External Data Source"]
        B["User Configuration"]
        C["Dashboard Widget"]
        D["Internal Data API"]
    end

    subgraph "Code Entity Space"
        A -->|Communicates via| E["api/mcp-proxy.ts"]
        B -->|Managed by| F["McpConnectModal.ts"]
        B -->|Persisted in| G["mcp-store.ts"]
        C -->|Rendered by| H["McpDataPanel.ts"]
        D -->|Served by| I["api/mcp/handler.ts"]
    end

    E -.->|Validates| J["BLOCKED_HOSTNAMES"]
    F -.->|Uses| K["MCP_PRESETS"]
    I -.->|Dispatches| L["api/mcp/dispatch.ts"]
    I -.->|Checks Quota| M["api/mcp/quota.ts"]
```
**Sources:** `[api/mcp-proxy.ts:75-84]()`, `[api/mcp/handler.ts:18-32]()`, `[api/mcp-proxy.ts:1-11]()`

## Validation and Testing

*   **Transport Conformance:** `tests/mcp-transport-conformance.test.mjs` binds the handler to a real HTTP listener to verify `Mcp-Session-Id` and SSE frame delivery `[tests/mcp-transport-conformance.test.mjs:1-148]()`.
*   **SSRF Regression:** `tests/mcp-proxy.test.mjs` ensures the proxy correctly blocks requests to local and metadata addresses `[tests/mcp-proxy.test.mjs:163-170]()`.
*   **JMESPath Limits:** `tests/mcp-jmespath.test.mjs` verifies that projections exceeding `JMESPATH_MAX_OUTPUT_BYTES` (256KB) are rejected with a `projection_too_large` error `[tests/mcp-jmespath.test.mjs:151-166]()`.
*   **Auth Enforcement:** `tests/mcp.test.mjs` confirms that protected methods return `401` with a `WWW-Authenticate` header when credentials are missing `[tests/mcp.test.mjs:82-94]()`.

**Sources:** `[tests/mcp-transport-conformance.test.mjs:149-176]()`, `[tests/mcp-proxy.test.mjs:1-170]()`, `[tests/mcp-jmespath.test.mjs:123-166]()`

---

# Page: Widget Builder & Custom Panels

# Widget Builder & Custom Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/widget-builder.spec.ts](e2e/widget-builder.spec.ts)
- [src/components/CustomWidgetPanel.ts](src/components/CustomWidgetPanel.ts)
- [src/components/WidgetChatModal.ts](src/components/WidgetChatModal.ts)
- [src/services/panel-gating.ts](src/services/panel-gating.ts)
- [src/services/widget-store.ts](src/services/widget-store.ts)
- [src/utils/widget-sanitizer.ts](src/utils/widget-sanitizer.ts)
- [tests/widget-builder.test.mjs](tests/widget-builder.test.mjs)
- [tests/widget-store.test.mts](tests/widget-store.test.mts)

</details>



The Widget Builder is an AI-powered subsystem that allows users to generate, modify, and persist custom data visualization panels within the World Monitor dashboard. It leverages a multi-tier LLM architecture to transform natural language prompts into functional HTML/JS widgets, supporting both a sanitized "Basic" mode and an "iframe-sandboxed" "Pro" mode for complex visualizations like interactive charts. Additionally, the system supports external data integration via the Model Context Protocol (MCP).

## System Architecture & Data Flow

The widget ecosystem bridges natural language intent with structured UI components. The flow starts in the `WidgetChatModal`, travels through a specialized relay endpoint, and results in a `CustomWidgetSpec` stored in the browser.

### AI-Driven Generation Flow

The following diagram illustrates the transformation from a user prompt to a rendered `CustomWidgetPanel`.

**Natural Language to Code Entity Mapping**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant WCM as WidgetChatModal
    participant R as ais-relay.cjs
    participant WS as widget-store.ts
    participant CWP as CustomWidgetPanel

    U->>WCM: Input Prompt (e.g., "Crude Oil vs Gold")
    WCM->>R: POST /widget-agent (SSE)
    Note over R: Auth: X-Widget-Key or Clerk JWT
    R->>R: Tool Loop (maxTurns 6-10)
    R-->>WCM: SSE: html_complete
    R-->>WCM: SSE: done (title)
    WCM->>WS: saveWidget(CustomWidgetSpec)
    WS->>WS: sanitizeWidgetHtml (if Basic)
    WCM->>CWP: new CustomWidgetPanel(spec)
    CWP->>U: Rendered Panel
```
**Sources:** [src/services/widget-store.ts:68-96](), [src/components/WidgetChatModal.ts:74-117](), [src/components/CustomWidgetPanel.ts:8-22]()

## Widget Storage & Tiering

The system distinguishes between **Basic** and **Pro** widgets based on the user's configured API keys or subscription status. Access is determined by `isProUser`, which aggregates Clerk roles, Convex entitlements, and tester keys [src/services/widget-store.ts:186-193]().

| Feature | Basic Widget | Pro Widget |
| :--- | :--- | :--- |
| **Storage Key** | `wm-custom-widgets` (JSON) | `wm-custom-widgets` (JSON) |
| **Sanitization** | Strict DOMPurify allowlist | CSP-restricted iframe sandbox |
| **Max HTML Size** | 50,000 characters | 80,000 characters |
| **Scripting** | Forbidden | `allow-scripts` (Chart.js enabled) |
| **Persistence** | `localStorage` | `localStorage` |

### Storage Implementation
The `widget-store.ts` manages persistence. While legacy versions used separate `wm-pro-html-[id]` keys, current implementation stores the HTML within the `CustomWidgetSpec` inside the `wm-custom-widgets` array [src/services/widget-store.ts:69-83](). Pro widgets are capped at 80KB [src/services/widget-store.ts:15]().

**Sources:** [src/services/widget-store.ts:11-15](), [src/services/widget-store.ts:45-66](), [src/services/widget-store.ts:68-96](), [tests/widget-store.test.mts:157-170]()

## Security & Sanitization

Security is enforced at the Relay (server) and Client levels to prevent SSRF and XSS.

### Relay Security & SSRF Guard (ais-relay.cjs)
The relay server (`ais-relay.cjs`) implements several critical guards:
1.  **Public Route Exemption**: `/widget-agent` is registered as a public route to allow AI generation before full dashboard load [tests/widget-builder.test.mjs:33-41]().
2.  **Auth Gate**: The handler requires `x-widget-key` and validates it against `WIDGET_AGENT_KEY` [tests/widget-builder.test.mjs:51-60]().
3.  **SSRF Protection**: The `isWidgetEndpointAllowed` function restricts the AI agent to specific `/api/` paths and blocks dangerous inference or write paths like `deduct-situation` [tests/widget-builder.test.mjs:97-107](), [tests/widget-builder.test.mjs:120-130]().
4.  **Body Limits**: Enforces a 160KB payload limit for incoming requests [tests/widget-builder.test.mjs:84-95]().

### Client-Side Sanitization (widget-sanitizer.ts)
Basic widgets undergo strict processing using `DOMPurify`.
*   **Allowed Tags**: Structural and SVG tags (e.g., `div`, `table`, `svg`, `path`, `circle`) [src/utils/widget-sanitizer.ts:4-9]().
*   **Forbidden Tags**: Interactive or executable tags (e.g., `script`, `iframe`, `button`, `form`, `input`) [src/utils/widget-sanitizer.ts:16]().
*   **Style Hook**: A custom hook strips `url()`, `expression()`, and `javascript:` protocols from inline styles [src/utils/widget-sanitizer.ts:21-27]().

**Sources:** [src/utils/widget-sanitizer.ts:3-19](), [tests/widget-builder.test.mjs:30-107](), [src/components/WidgetChatModal.ts:58-72]()

## CustomWidgetPanel & Pro Rendering

The `CustomWidgetPanel` class provides a container for generated content, supporting dynamic modification.

### Implementation Details
*   **Pro Rendering**: Pro widgets use `wrapProWidgetHtml` which leverages a specialized sandbox mechanism [src/components/CustomWidgetPanel.ts:57-58]().
*   **Sandbox Security**: The sandbox includes a strict Content Security Policy (CSP) that blocks all external scripts except `cdn.jsdelivr.net` for `chart.umd.min.js` [src/utils/widget-sanitizer.ts:90-91]().
*   **Tokenized Delivery**: To prevent leaks, Pro widgets use a unique token system. The parent window listens for a `wm-widget-ready` message containing the correct `id` and `token` before delivering the HTML payload [src/utils/widget-sanitizer.ts:137-143]().
*   **Modification Trigger**: The panel includes a `chatBtn` (✧) that dispatches a `wm:widget-modify` event, allowing the `WidgetChatModal` to reopen with the existing widget's context [src/components/CustomWidgetPanel.ts:27-38]().

**Sources:** [src/components/CustomWidgetPanel.ts:8-22](), [src/utils/widget-sanitizer.ts:85-116](), [src/utils/widget-sanitizer.ts:137-147]()

## Panel Gating & Entitlements

Access to custom panels is controlled by the `panel-gating.ts` service, which provides a unified signal for both paying users and developers using tester keys.

*   **hasPremiumAccess**: Returns true if a `WORLDMONITOR_API_KEY` is present, if the user has a `pro` role, or if they are entitled via Convex [src/services/panel-gating.ts:29-34]().
*   **Gating Reasons**: If access is denied, the system returns `ANONYMOUS` (prompting sign-in) or `FREE_TIER` (prompting upgrade) [src/services/panel-gating.ts:40-53]().

**Sources:** [src/services/panel-gating.ts:5-9](), [src/services/panel-gating.ts:29-34](), [src/services/panel-gating.ts:40-53]()

## Code Entity Space Diagram

This diagram maps the logical components of the Widget Builder to implementation files and classes.

```mermaid
graph TD
    subgraph "Frontend UI"
        A["WidgetChatModal (Modal)"] --> B["CustomWidgetPanel (Panel)"]
        B --> C["widget-store.ts (Storage)"]
    end

    subgraph "Processing & Security"
        C --> D["sanitizeWidgetHtml (DOMPurify)"]
        D --> E["wrapProWidgetHtml (Iframe/CSP)"]
        E --> I["iframeTokenStore (WeakMap)"]
    end

    subgraph "Backend / Relay"
        F["ais-relay.cjs (Auth Gate)"]
        G["handleWidgetAgentRequest (SSE)"]
        H["isWidgetEndpointAllowed (SSRF Guard)"]
    end

    A -- "POST /widget-agent" --> F
    F --> G
    G --> H
```

**Sources:** [src/components/CustomWidgetPanel.ts:8-22](), [src/services/widget-store.ts:68-96](), [src/utils/widget-sanitizer.ts:55-56](), [tests/widget-builder.test.mjs:73-77](), [tests/widget-builder.test.mjs:97-101]()

---

# Page: Payments & Entitlements

# Payments & Entitlements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [api/create-checkout.ts](api/create-checkout.ts)
- [convex/__tests__/apiPlanLimitUsage.test.ts](convex/__tests__/apiPlanLimitUsage.test.ts)
- [convex/__tests__/billing.test.ts](convex/__tests__/billing.test.ts)
- [convex/__tests__/checkout.test.ts](convex/__tests__/checkout.test.ts)
- [convex/__tests__/comp-entitlement.test.ts](convex/__tests__/comp-entitlement.test.ts)
- [convex/__tests__/dunningEmails.test.ts](convex/__tests__/dunningEmails.test.ts)
- [convex/__tests__/subscription-updated.test.ts](convex/__tests__/subscription-updated.test.ts)
- [convex/__tests__/webhook.test.ts](convex/__tests__/webhook.test.ts)
- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/apiPlanLimitUsage.ts](convex/apiPlanLimitUsage.ts)
- [convex/broadcast/_resendContacts.ts](convex/broadcast/_resendContacts.ts)
- [convex/broadcast/audienceExport.ts](convex/broadcast/audienceExport.ts)
- [convex/broadcast/audienceWaveExport.ts](convex/broadcast/audienceWaveExport.ts)
- [convex/broadcast/backfillCanaryWaveStamps.ts](convex/broadcast/backfillCanaryWaveStamps.ts)
- [convex/crons.ts](convex/crons.ts)
- [convex/lib/identitySigning.ts](convex/lib/identitySigning.ts)
- [convex/payments/billing.ts](convex/payments/billing.ts)
- [convex/payments/checkout.ts](convex/payments/checkout.ts)
- [convex/payments/subscriptionEmails.ts](convex/payments/subscriptionEmails.ts)
- [convex/payments/subscriptionHelpers.ts](convex/payments/subscriptionHelpers.ts)
- [convex/payments/webhookMutations.ts](convex/payments/webhookMutations.ts)
- [convex/schema.ts](convex/schema.ts)
- [docs/generated/stats.json](docs/generated/stats.json)
- [pro-test/src/services/checkout-transport.ts](pro-test/src/services/checkout-transport.ts)
- [pro-test/src/services/checkout.ts](pro-test/src/services/checkout.ts)
- [public/pro/assets/index-CE6BFSlb.js](public/pro/assets/index-CE6BFSlb.js)
- [scripts/docs-stats.mjs](scripts/docs-stats.mjs)
- [server/auth-session.ts](server/auth-session.ts)
- [src/components/LatestBriefPanel.ts](src/components/LatestBriefPanel.ts)
- [src/components/checkout-failure-banner.ts](src/components/checkout-failure-banner.ts)
- [src/components/payment-failure-banner.ts](src/components/payment-failure-banner.ts)
- [src/services/_billing-error.ts](src/services/_billing-error.ts)
- [src/services/anonymous-identity-storage.ts](src/services/anonymous-identity-storage.ts)
- [src/services/auth-state.ts](src/services/auth-state.ts)
- [src/services/billing.ts](src/services/billing.ts)
- [src/services/checkout-duplicate-dialog.ts](src/services/checkout-duplicate-dialog.ts)
- [src/services/checkout-sentry-policy.ts](src/services/checkout-sentry-policy.ts)
- [src/services/checkout-transport.ts](src/services/checkout-transport.ts)
- [src/services/checkout.ts](src/services/checkout.ts)
- [src/services/clerk.ts](src/services/clerk.ts)
- [src/services/entitlements.ts](src/services/entitlements.ts)
- [src/services/user-identity.ts](src/services/user-identity.ts)
- [tests/auth-session.test.mts](tests/auth-session.test.mts)
- [tests/billing-convex-error.test.mts](tests/billing-convex-error.test.mts)
- [tests/checkout-overlay-lifecycle.test.mts](tests/checkout-overlay-lifecycle.test.mts)
- [tests/checkout-report-error.test.mts](tests/checkout-report-error.test.mts)
- [tests/checkout-transport.test.mts](tests/checkout-transport.test.mts)
- [tests/clerk-surface-open.test.mts](tests/clerk-surface-open.test.mts)
- [tests/create-checkout-active-subscription.test.mts](tests/create-checkout-active-subscription.test.mts)
- [tests/entitlement-transition.test.mts](tests/entitlement-transition.test.mts)
- [tests/helpers/minimal-panel-harness.mjs](tests/helpers/minimal-panel-harness.mjs)
- [tests/panel-attached-fetch-guard.test.mts](tests/panel-attached-fetch-guard.test.mts)
- [tests/panel-run-when-connected.test.mts](tests/panel-run-when-connected.test.mts)
- [tests/panel-unlock-restore.test.mts](tests/panel-unlock-restore.test.mts)

</details>



The World Monitor Pro subscription system provides a multi-tiered intelligence platform, transitioning from a free public dashboard to a premium suite featuring equity research, macro analytics, and AI-powered briefings. The system integrates **Clerk** for authentication, **Dodo Payments** for subscription management, and **Convex** for entitlement resolution and webhook processing.

### System Overview

The payment architecture bridges the marketing site (`/pro`), the main dashboard application, and a secure backend gateway.

```mermaid
graph TD
  subgraph "ClientSpace"
    DASH["src/App.ts"]
    PRO["pro-test/src/App.tsx"]
    CH_SVC["src/services/checkout.ts"]
  end

  subgraph "IdentitySpace"
    CLERK["src/services/clerk.ts"]
    AUTH_SES["server/auth-session.ts"]
  end

  subgraph "BusinessLogicSpace"
    CVX_PAY["convex/payments/checkout.ts"]
    CVX_BILL["convex/payments/billing.ts"]
    CVX_SUB["convex/payments/subscriptionHelpers.ts"]
    DB[("convex/schema.ts")]
  end

  subgraph "ExternalSpace"
    DODO["Dodo Payments API"]
  end

  PRO -- "startCheckout" --> CH_SVC
  CH_SVC -- "createCheckout" --> CVX_PAY
  CVX_PAY -- "REST SDK" --> DODO
  DODO -- "Webhook" --> CVX_SUB
  CVX_SUB -- "upsertEntitlements" --> DB
  DASH -- "JWT" --> AUTH_SES
  AUTH_SES -- "validate" --> CLERK
```

**Sources:**
- [src/services/checkout.ts:4-16]()
- [convex/payments/checkout.ts:1-10]()
- [server/auth-session.ts:1-10]()
- [convex/payments/subscriptionHelpers.ts:1-7]()

---

### Core Components

#### 1. Product Catalog & Pricing
The system maintains a single source of truth for all tiers (Free, Pro, API, Enterprise). 
- **Catalog Definition:** The `PRODUCT_CATALOG` defines plan keys, Dodo product IDs, and feature tiers [convex/config/productCatalog.ts:21-27]().
- **Live Pricing:** The system resolves product IDs to internal plan keys using `resolveProductToPlan` to ensure consistent gating [convex/payments/billing.ts:21-27]().
- **Fallback Mechanism:** The `pro-test` environment uses generated tiers to provide UI rendering if live data is unavailable [pro-test/src/services/checkout.ts:33-34]().

#### 2. Subscription Lifecycle
Subscriptions are handled via Dodo Payments. The checkout flow is orchestrated by `startCheckout`, which utilizes a hosted redirect mode to handle 3DS and fraud checks securely [src/services/checkout.ts:4-9]().
- **Metadata Sync:** User IDs are HMAC-signed and passed as `wm_user_id` and `wm_user_id_sig` to Dodo to prevent identity spoofing during webhook processing [convex/payments/checkout.ts:192-194]().
- **States:** Convex tracks subscription states including `active`, `on_hold`, `cancelled`, and `expired` [convex/schema.ts:6-11]().
- **Reconciliation:** A background process in `billing.ts` reconciles stale subscriptions by polling the Dodo API [convex/payments/billing.ts:73-85]().

#### 3. Entitlement Resolution
Feature gating is enforced through a combination of authenticated queries and backend checks.
- **Entitlement Storage:** Entitlements are persisted in a dedicated table, mapping `userId` to a `planKey` and `features` list [convex/schema.ts:208-216]().
- **Upsert Logic:** The `upsertEntitlements` helper ensures that only one entitlement record exists per user, recalculating feature sets based on the active plan [convex/payments/subscriptionHelpers.ts:136-156]().
- **Anonymous Claims:** Users who subscribe before signing up can claim their entitlements using a signed `wm_anon_claim` token [convex/payments/billing.ts:18-21]().

**Sources:**
- [convex/schema.ts:5-58]()
- [convex/payments/checkout.ts:156-200]()
- [convex/payments/billing.ts:1-10]()
- [src/services/checkout.ts:80-107]()

---

### Code Entity Mapping

This diagram maps natural language payment concepts to specific code identifiers.

```mermaid
classDiagram
    class CheckoutOrchestrator {
        +startCheckout(productId)
        +consumePostCheckoutFlag()
    }
    class SubscriptionManager {
        +upsertEntitlements()
        +recomputeEntitlementFromAllSubs()
    }
    class WebhookProcessor {
        +derivePaymentEventStatus()
        +isNewerEvent()
    }
    class BillingService {
        +claimSubscription()
        +getCustomerPortalUrl()
    }

    CheckoutOrchestrator --|> src_services_checkout_ts
    SubscriptionManager --|> convex_payments_subscriptionHelpers_ts
    WebhookProcessor --|> convex_payments_subscriptionHelpers_ts
    BillingService --|> convex_payments_billing_ts
```

| Concept | Code Entity | Path |
|:---|:---|:---|
| **Checkout Entry** | `startCheckout` | [src/services/checkout.ts:220]() |
| **Subscription Record** | `subscriptions` table | [convex/schema.ts:246]() |
| **Entitlement Record** | `entitlements` table | [convex/schema.ts:208]() |
| **Payment Event** | `paymentEvents` table | [convex/schema.ts:276]() |
| **Webhook Identity** | `signUserId` | [convex/lib/identitySigning.ts:1-10]() |
| **Dodo Client** | `getDodoClient` | [convex/payments/billing.ts:43]() |

---

### Subscription & Checkout Flow
This section details the transition from the marketing site to an active subscription, including the "Resume Checkout" logic for users who sign up mid-flow, and the pending-payment guards that prevent duplicate charges.

For details, see [Subscription & Checkout Flow](#18.1).

### Entitlements & Panel Gating
This section details how the application resolves user roles, handles anonymous-to-authenticated subscription claims, and enforces feature restrictions across the dashboard panels.

For details, see [Entitlements & Panel Gating](#18.2).

**Sources:**
- [src/services/checkout.ts:109-133]()
- [convex/payments/checkout.ts:95-127]()
- [convex/payments/billing.ts:154-179]()
- [convex/schema.ts:59-139]()

---

# Page: Subscription & Checkout Flow

# Subscription & Checkout Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [api/_product-fallback-prices.js](api/_product-fallback-prices.js)
- [api/create-checkout.ts](api/create-checkout.ts)
- [api/product-catalog.js](api/product-catalog.js)
- [convex/__tests__/apiPlanLimitUsage.test.ts](convex/__tests__/apiPlanLimitUsage.test.ts)
- [convex/__tests__/billing.test.ts](convex/__tests__/billing.test.ts)
- [convex/__tests__/checkout.test.ts](convex/__tests__/checkout.test.ts)
- [convex/__tests__/comp-entitlement.test.ts](convex/__tests__/comp-entitlement.test.ts)
- [convex/__tests__/dunningEmails.test.ts](convex/__tests__/dunningEmails.test.ts)
- [convex/__tests__/subscription-updated.test.ts](convex/__tests__/subscription-updated.test.ts)
- [convex/__tests__/webhook.test.ts](convex/__tests__/webhook.test.ts)
- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/apiPlanLimitUsage.ts](convex/apiPlanLimitUsage.ts)
- [convex/broadcast/_resendContacts.ts](convex/broadcast/_resendContacts.ts)
- [convex/broadcast/audienceExport.ts](convex/broadcast/audienceExport.ts)
- [convex/broadcast/audienceWaveExport.ts](convex/broadcast/audienceWaveExport.ts)
- [convex/broadcast/backfillCanaryWaveStamps.ts](convex/broadcast/backfillCanaryWaveStamps.ts)
- [convex/config/productCatalog.ts](convex/config/productCatalog.ts)
- [convex/crons.ts](convex/crons.ts)
- [convex/lib/entitlements.ts](convex/lib/entitlements.ts)
- [convex/lib/identitySigning.ts](convex/lib/identitySigning.ts)
- [convex/payments/billing.ts](convex/payments/billing.ts)
- [convex/payments/checkout.ts](convex/payments/checkout.ts)
- [convex/payments/seedProductPlans.ts](convex/payments/seedProductPlans.ts)
- [convex/payments/subscriptionEmails.ts](convex/payments/subscriptionEmails.ts)
- [convex/payments/subscriptionHelpers.ts](convex/payments/subscriptionHelpers.ts)
- [convex/payments/webhookMutations.ts](convex/payments/webhookMutations.ts)
- [convex/schema.ts](convex/schema.ts)
- [docs/generated/stats.json](docs/generated/stats.json)
- [pro-test/src/components/PricingSection.tsx](pro-test/src/components/PricingSection.tsx)
- [pro-test/src/generated/tiers.json](pro-test/src/generated/tiers.json)
- [pro-test/src/locales/fa.json](pro-test/src/locales/fa.json)
- [pro-test/src/services/checkout-transport.ts](pro-test/src/services/checkout-transport.ts)
- [pro-test/src/services/checkout.ts](pro-test/src/services/checkout.ts)
- [pro-test/tsconfig.json](pro-test/tsconfig.json)
- [public/pro/assets/index-CE6BFSlb.js](public/pro/assets/index-CE6BFSlb.js)
- [scripts/docs-stats.mjs](scripts/docs-stats.mjs)
- [scripts/generate-product-config.mjs](scripts/generate-product-config.mjs)
- [src/config/products.generated.ts](src/config/products.generated.ts)
- [src/config/products.ts](src/config/products.ts)
- [src/services/_billing-error.ts](src/services/_billing-error.ts)
- [src/services/anonymous-identity-storage.ts](src/services/anonymous-identity-storage.ts)
- [src/services/checkout-sentry-policy.ts](src/services/checkout-sentry-policy.ts)
- [src/services/checkout-transport.ts](src/services/checkout-transport.ts)
- [src/services/checkout.ts](src/services/checkout.ts)
- [src/services/user-identity.ts](src/services/user-identity.ts)
- [tests/billing-convex-error.test.mts](tests/billing-convex-error.test.mts)
- [tests/checkout-overlay-lifecycle.test.mts](tests/checkout-overlay-lifecycle.test.mts)
- [tests/checkout-report-error.test.mts](tests/checkout-report-error.test.mts)
- [tests/checkout-transport.test.mts](tests/checkout-transport.test.mts)
- [tests/create-checkout-active-subscription.test.mts](tests/create-checkout-active-subscription.test.mts)
- [tests/product-catalog-freshness.test.mjs](tests/product-catalog-freshness.test.mjs)

</details>



The World Monitor subscription system provides a transition from the free dashboard to premium tiers (Pro, API, Enterprise) using **Dodo Payments** as the merchant of record and **Clerk** for identity management. The system uses a "fail-open" logic for duplicate prevention but a "fail-closed" logic for entitlement gating, ensuring premium features are only accessible to verified subscribers.

## Checkout Architecture & Data Flow

The checkout process spans the frontend dashboard, a dedicated pricing site (`/pro`), and a backend layer consisting of Vercel Edge Functions and Convex actions. The flow has transitioned to a **top-level redirect mode** to ensure compatibility with 3DS and fraud prevention stacks that fail inside iframes [src/services/checkout.ts:4-9]().

### System Sequence Diagram

This diagram maps the user purchase journey to the specific code entities and service calls.

"Checkout Initialization Sequence (Redirect Mode)"
```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant ProSite as "pro-test/PricingSection.tsx"
    participant CheckoutSvc as "src/services/checkout.ts"
    participant Convex as "convex/payments/checkout.ts"
    participant Dodo as "Dodo Payments API"

    User->>ProSite: "Clicks 'Get Started'"
    ProSite->>CheckoutSvc: "startCheckout(productId)"
    CheckoutSvc->>Convex: "createCheckout(productId)"
    Note over Convex: "Validates Identity & Blocks Duplicates"
    Convex->>Dodo: "Create Checkout Session"
    Dodo-->>Convex: "hosted_checkout_url"
    Convex-->>CheckoutSvc: "url"
    CheckoutSvc->>User: "window.location.assign(url)"
    Note over User: "Completes 3DS/Payment on Dodo Host"
    User->>CheckoutSvc: "Redirect to /dashboard?wm_checkout=return"
```
Sources: [src/services/checkout.ts:4-10](), [convex/payments/checkout.ts:156-210](), [pro-test/src/services/checkout.ts:4-9]()

## Product Catalog & Pricing Tiers

The product catalog is defined in `convex/config/productCatalog.ts` and includes mapping between internal plan keys and Dodo Product IDs [convex/config/productCatalog.ts:21-22]().

### Tier Definitions
| Tier | Internal Plan Key | Dodo Product IDs (Example) | Entitlement Features |
| :--- | :--- | :--- | :--- |
| **Free** | `free` | N/A | Basic map, public news |
| **Pro** | `pro_monthly` / `pro_annual` | `pdp_...` | AI analysis, military layers, Pro alerts |
| **API** | `api_monthly` | `pdp_...` | REST API access, MCP tools |

Sources: [convex/config/productCatalog.ts:21-22](), [convex/lib/entitlements.ts:11-12](), [docs/generated/stats.json:18-21]()

## Checkout Session Implementation

Checkout sessions are created via `_createCheckoutSession` in Convex. This function handles identity bridging and duplicate prevention.

### Identity Bridging & Security
To link Dodo subscriptions to internal accounts securely, the system signs the `userId` using an HMAC:
*   `wm_user_id`: The plain Clerk/Internal User ID [convex/payments/checkout.ts:193]().
*   `wm_user_id_sig`: HMAC signature generated by `signUserId` [convex/payments/checkout.ts:194]().
*   `wm_anon_claim`: A "v2" flag for anonymous users claiming subscriptions later [convex/payments/checkout.ts:199]().

### Duplicate Payment Guard (#4438)
The system prevents double-charging via `getCheckoutBlockingPendingPayment`. It blocks a new checkout if a recent (15-minute window) 3DS/SCA payment is currently `processing` for the same tier [convex/payments/checkout.ts:129-154](). This guard "fails open" on infrastructure errors to ensure paying customers aren't locked out by transient DB issues [convex/payments/checkout.ts:140-153]().

## Subscription Lifecycle Management

The system tracks subscriptions through states defined in the schema and synchronized via webhooks.

### State Transitions
"Subscription State Machine"
```mermaid
stateDiagram-v2
    [*] --> "active" : "webhook: payment.succeeded"
    "active" --> "on_hold" : "webhook: subscription.payment_failed"
    "on_hold" --> "active" : "webhook: payment.succeeded (retry)"
    "active" --> "cancelled" : "webhook: subscription.cancelled"
    "cancelled" --> "expired" : "currentPeriodEnd reached"
    "expired" --> [*]
```
Sources: [convex/schema.ts:6-11](), [convex/payments/subscriptionHelpers.ts:88-115]()

### Webhook Handling
Webhooks are processed in `convex/payments/webhookMutations.ts`.
1.  **Signature Verification**: Validates the Dodo webhook secret [convex/lib/dodo.ts:15]().
2.  **Identity Verification**: Extracts `wm_user_id` and verifies the HMAC `wm_user_id_sig` [convex/payments/subscriptionHelpers.ts:13-14]().
3.  **Idempotency**: Uses `isNewerEvent` to reject out-of-order webhooks based on `updatedAt` timestamps [convex/payments/subscriptionHelpers.ts:125-130]().
4.  **Upsert**: Updates the `subscriptions` and `entitlements` tables [convex/payments/subscriptionHelpers.ts:136-178]().

## Anonymous-to-Authenticated Handoff

A critical feature allows users to start checkout anonymously (e.g., on a marketing page) and claim the subscription after signing up.

1.  **Intent Capture**: The `PendingCheckoutIntent` is saved in `localStorage` [src/services/checkout.ts:109-133]().
2.  **Claim Token**: If the user is anonymous, a `wm_anon_claim` token is generated [convex/payments/checkout.ts:195-200]().
3.  **Claim Mutation**: After authentication, the frontend calls `claimSubscription` [convex/payments/billing.ts:9]().
4.  **Proof of Ownership**: The mutation requires the signed `claimToken` to prove the authenticated user is the same one who initiated the anonymous checkout [convex/__tests__/billing.test.ts:154-164]().

## Entitlement Watchdog

Because webhooks are asynchronous, the frontend uses an `EntitlementWatchdog` to poll for the "unlock" after a successful checkout return [src/services/checkout.ts:55]().

*   **Polling**: Checks `isEntitled()` every 2 seconds [src/services/checkout.ts:43]().
*   **Timeout**: If the entitlement isn't found within `EXTENDED_UNLOCK_TIMEOUT_MS` (60s), it shows a "Pending" dialog [src/services/checkout.ts:46]().
*   **Success**: Once `onEntitlementChange` fires, it clears the checkout UI and reloads the panel layout [src/services/checkout.ts:43]().

Sources: [src/services/checkout.ts:43-56](), [pro-test/src/services/checkout.ts:28]()

---

# Page: Entitlements & Panel Gating

# Entitlements & Panel Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/payments/cacheActions.ts](convex/payments/cacheActions.ts)
- [server/__tests__/entitlement-check.test.ts](server/__tests__/entitlement-check.test.ts)
- [server/__tests__/summarize-article-cache-readonly.test.ts](server/__tests__/summarize-article-cache-readonly.test.ts)
- [server/__tests__/summarize-article-handler-security.test.ts](server/__tests__/summarize-article-handler-security.test.ts)
- [server/_shared/entitlement-check.ts](server/_shared/entitlement-check.ts)
- [server/_shared/premium-check.ts](server/_shared/premium-check.ts)
- [server/auth-session.ts](server/auth-session.ts)
- [src/components/LatestBriefPanel.ts](src/components/LatestBriefPanel.ts)
- [src/components/checkout-failure-banner.ts](src/components/checkout-failure-banner.ts)
- [src/components/payment-failure-banner.ts](src/components/payment-failure-banner.ts)
- [src/services/auth-state.ts](src/services/auth-state.ts)
- [src/services/billing.ts](src/services/billing.ts)
- [src/services/checkout-duplicate-dialog.ts](src/services/checkout-duplicate-dialog.ts)
- [src/services/clerk.ts](src/services/clerk.ts)
- [src/services/entitlements.ts](src/services/entitlements.ts)
- [src/services/premium-fetch.ts](src/services/premium-fetch.ts)
- [src/utils/dom-utils.ts](src/utils/dom-utils.ts)
- [tests/auth-session.test.mts](tests/auth-session.test.mts)
- [tests/clerk-surface-open.test.mts](tests/clerk-surface-open.test.mts)
- [tests/dom-utils.test.mts](tests/dom-utils.test.mts)
- [tests/entitlement-transition.test.mts](tests/entitlement-transition.test.mts)
- [tests/helpers/mini-dom.mts](tests/helpers/mini-dom.mts)
- [tests/helpers/minimal-panel-harness.mjs](tests/helpers/minimal-panel-harness.mjs)
- [tests/panel-attached-fetch-guard.test.mts](tests/panel-attached-fetch-guard.test.mts)
- [tests/panel-run-when-connected.test.mts](tests/panel-run-when-connected.test.mts)
- [tests/panel-unlock-restore.test.mts](tests/panel-unlock-restore.test.mts)
- [tests/premium-fetch.test.mts](tests/premium-fetch.test.mts)
- [tests/premium-stock-gateway.test.mts](tests/premium-stock-gateway.test.mts)
- [tests/sanitize.test.mts](tests/sanitize.test.mts)
- [tests/summarize-article-premium-fetch.test.mts](tests/summarize-article-premium-fetch.test.mts)
- [tests/wm-session-auto-refresh.test.mts](tests/wm-session-auto-refresh.test.mts)

</details>



This section documents the technical implementation of the World Monitor "Pro" subscription system, user entitlement resolution, and the gating mechanisms that restrict access to premium panels and features. The system integrates **Clerk** for identity, **Convex** for entitlement state, and **Dodo Payments** for checkout orchestration.

## Auth Session & Identity

World Monitor uses Clerk for authentication. Identity is verified at the edge using JSON Web Tokens (JWT). The system supports both standard Clerk session tokens and custom "Convex" template tokens that include specific claims like the user's subscription plan.

### Server-Side JWT Verification
The Vercel Edge gateway validates bearer tokens using the `jose` library. It implements a "fail-closed" security model where unverifiable or expired tokens default to a `free` role.

*   **JWKS Caching**: The system fetches and caches the JSON Web Key Set (JWKS) from the Clerk issuer domain to verify signatures without a round-trip to Clerk's API for every request [server/auth-session.ts:27-37]().
*   **Plan Resolution**: If the JWT contains a `plan` claim (from a custom Clerk template), it is used directly. Otherwise, the service performs a cached lookup against the Clerk Backend API [server/auth-session.ts:121-130]().
*   **Audience Validation**: The validator checks for the `convex` audience by default, alongside any configured environment-specific audiences [server/auth-session.ts:47-57]().

### Identity Flow Diagram
The following diagram illustrates how a client request is authenticated and authorized at the edge.

**Edge Authentication Flow**
```mermaid
sequenceDiagram
    participant Client as "Browser (Clerk SDK)"
    participant Edge as "Vercel Edge (validateBearerToken)"
    participant ClerkJWKS as "Clerk JWKS Endpoint"
    participant ClerkAPI as "Clerk Backend API"

    Client->>Edge: Request + Bearer Token
    Edge->>Edge: getJWKS() (Internal Cache)
    alt JWKS Not Cached
        Edge->>ClerkJWKS: GET /.well-known/jwks.json
        ClerkJWKS-->>Edge: Public Keys
    end
    Edge->>Edge: jwtVerify(token, jwks)
    
    alt No "plan" claim in JWT
        Edge->>ClerkAPI: GET /v1/users/{id} (Cached 5m)
        ClerkAPI-->>Edge: User Metadata (plan: pro)
    end
    
    Edge-->>Client: SessionResult { valid: true, role: "pro" }
```
Sources: [server/auth-session.ts:12-141](), [tests/auth-session.test.mts:1-14]()

## Entitlement Resolution

Entitlements are managed via a reactive bridge between the frontend and the Convex backend. The system tracks two primary "Pro" indicators: the official subscription status and "Tester Keys" used for internal development and previewing.

### Reactive Subscription Watch
The `billing.ts` service maintains a real-time WebSocket connection to Convex to track subscription lifecycle events (active, on_hold, cancelled, expired).

*   **Lazy Initialization**: The watch starts only when requested by the UI, preventing unnecessary WebSocket overhead for anonymous users [src/services/billing.ts:50-58]().
*   **State Persistence**: The `currentSubscription` state is held in module scope and distributed to listeners via `onSubscriptionChange` [src/services/billing.ts:24-26]().
*   **Graceful Degradation**: If the Convex client is unavailable, the system defaults to `null` subscription info, ensuring the dashboard remains functional in "Free" mode [src/services/billing.ts:55-58]().

### Entitlement Enforcement Middleware
On the server side, `entitlement-check.ts` acts as a gatekeeper for Vercel Edge Functions.

*   **Tier Hierarchy**: Access is governed by tiers: 0=free, 1=pro, 2=api, 3=enterprise [server/_shared/entitlement-check.ts:65]().
*   **Redis Caching**: Entitlements are cached in Redis for 15 minutes to mitigate Convex load [server/_shared/entitlement-check.ts:124-163]().
*   **Fail-Closed Behavior**: If entitlements cannot be verified (e.g., Redis miss + Convex failure), the gateway returns a 403 [server/_shared/entitlement-check.ts:8-12]().

**Tier Gating Logic**
| Endpoint | Required Tier | File Source |
| :--- | :--- | :--- |
| `/api/market/v1/analyze-stock` | 1 (Pro) | [server/_shared/entitlement-check.ts:79]() |
| `/api/forecast/v1/trigger-simulation` | 1 (Pro) | [server/_shared/entitlement-check.ts:77]() |
| `/api/sanctions/v1/list-sanctions-pressure` | 1 (Pro) | [server/_shared/entitlement-check.ts:84]() |

Sources: [src/services/billing.ts:16-135](), [server/_shared/entitlement-check.ts:1-163]()

## Panel Gating & Premium Fetching

Premium features are protected by both UI-level gating and network-level credential injection.

### Premium Fetch Wrapper
The `premium-fetch.ts` module provides a specialized fetch wrapper for RPC clients targeting gated routes.

*   **Bearer Injection**: Automatically injects the Clerk JWT or a Tester Key into requests [src/services/premium-fetch.ts:4-6]().
*   **Path Gating**: Bearer tokens are only attached to paths enumerated in `PREMIUM_RPC_PATHS` to prevent leaking credentials to public endpoints [src/services/premium-fetch.ts:8-12]().
*   **Tester Key Fallback**: If no Clerk session is present, the wrapper attempts to use `X-WorldMonitor-Key` from local storage (tester/enterprise keys) [src/services/premium-fetch.ts:125-138]().

### Panel Gating Implementation
Gating is enforced at the component level via the `Panel` base class.

*   **LatestBriefPanel**: Marks itself as `premium: 'locked'` [src/components/LatestBriefPanel.ts:114]().
*   **Dynamic Re-locking**: The panel subscribes to auth state changes. If a user signs out, it clears content and renders a sign-in CTA even if premium keys are present in the environment [src/components/LatestBriefPanel.ts:127-150]().
*   **Race Condition Handling**: The panel performs entitlement checks before and after fetching data to close the "downgrade-mid-fetch" window [src/components/LatestBriefPanel.ts:168-171]().

**Panel Gating Component Logic**
```mermaid
graph TD
    A["Panel (Base Class)"] --> B{"isProUser()"}
    B -- "No" --> C["Render Locked Overlay"]
    B -- "Yes" --> D["renderReady()"]
    
    subgraph "LatestBriefPanel (Implementation)"
    D --> E["fetch(/api/latest-brief)"]
    E --> F{"Response Status"}
    F -- "200 OK" --> G["Render Magazine Content"]
    F -- "401/403" --> H["Render Upgrade/Sign-in CTA"]
    end
```
Sources: [src/services/premium-fetch.ts:1-165](), [src/components/LatestBriefPanel.ts:84-171]()

## Pro Feature: AI Widget Builder

The AI Widget Builder is a flagship Pro feature allowing users to generate custom dashboard panels using LLMs.

### Security Guardrails
Because custom widgets execute in the dashboard context, they are subject to strict sanitization and execution constraints:
*   **HTML Sanitization**: Uses `DOMPurify` with a strict allowlist of tags and attributes to prevent XSS.
*   **CSS Restrictions**: Unsafe patterns like `url()` and `@import` are stripped.
*   **Iframe Sandboxing**: Pro widgets are rendered inside a sandboxed iframe with a restrictive Content Security Policy (CSP).

### Widget Storage Logic
Widgets are stored in `localStorage` with a tier-based split. "Pro" widgets store their heavy HTML content in separate keys to avoid exceeding the 5MB storage limit for the main widget manifest.

Sources: [src/services/entitlements.ts:1-50](), [src/services/billing.ts:16-135]()

## Pro-Test Landing Page

The application includes a specialized testing surface for Pro features, ensuring that the gating mechanisms function across different user states.

*   **Dodo Customer Portal**: The `billing.ts` service provides `openBillingPortal()`, which requests a personalized session URL from Convex to allow users to manage their subscription [src/services/billing.ts:163-186]().
*   **Popup Blocker Mitigation**: `prereserveBillingPortalTab()` is used to open a blank window synchronously within a user gesture, which is then navigated once the async portal URL is resolved [src/services/billing.ts:155-157]().

Sources: [src/services/billing.ts:137-186](), [src/services/clerk.ts:1-160]()

---

# Page: Protobuf & API Schema

# Protobuf & API Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/EconomicService.openapi.json](docs/api/EconomicService.openapi.json)
- [docs/api/EconomicService.openapi.yaml](docs/api/EconomicService.openapi.yaml)
- [docs/api/IntelligenceService.openapi.json](docs/api/IntelligenceService.openapi.json)
- [docs/api/IntelligenceService.openapi.yaml](docs/api/IntelligenceService.openapi.yaml)
- [docs/api/ResilienceService.openapi.json](docs/api/ResilienceService.openapi.json)
- [docs/api/ResilienceService.openapi.yaml](docs/api/ResilienceService.openapi.yaml)
- [proto/worldmonitor/economic/v1/service.proto](proto/worldmonitor/economic/v1/service.proto)
- [proto/worldmonitor/intelligence/v1/compute_energy_shock.proto](proto/worldmonitor/intelligence/v1/compute_energy_shock.proto)
- [proto/worldmonitor/intelligence/v1/intelligence.proto](proto/worldmonitor/intelligence/v1/intelligence.proto)
- [proto/worldmonitor/intelligence/v1/service.proto](proto/worldmonitor/intelligence/v1/service.proto)
- [proto/worldmonitor/resilience/v1/get_resilience_score.proto](proto/worldmonitor/resilience/v1/get_resilience_score.proto)
- [proto/worldmonitor/resilience/v1/resilience.proto](proto/worldmonitor/resilience/v1/resilience.proto)
- [server/gateway.ts](server/gateway.ts)
- [server/worldmonitor/economic/v1/handler.ts](server/worldmonitor/economic/v1/handler.ts)
- [server/worldmonitor/intelligence/v1/_shock-compute.ts](server/worldmonitor/intelligence/v1/_shock-compute.ts)
- [server/worldmonitor/intelligence/v1/compute-energy-shock.ts](server/worldmonitor/intelligence/v1/compute-energy-shock.ts)
- [server/worldmonitor/intelligence/v1/handler.ts](server/worldmonitor/intelligence/v1/handler.ts)
- [src/generated/client/worldmonitor/economic/v1/service_client.ts](src/generated/client/worldmonitor/economic/v1/service_client.ts)
- [src/generated/client/worldmonitor/intelligence/v1/service_client.ts](src/generated/client/worldmonitor/intelligence/v1/service_client.ts)
- [src/generated/client/worldmonitor/resilience/v1/service_client.ts](src/generated/client/worldmonitor/resilience/v1/service_client.ts)
- [src/generated/server/worldmonitor/economic/v1/service_server.ts](src/generated/server/worldmonitor/economic/v1/service_server.ts)
- [src/generated/server/worldmonitor/intelligence/v1/service_server.ts](src/generated/server/worldmonitor/intelligence/v1/service_server.ts)
- [src/generated/server/worldmonitor/resilience/v1/service_server.ts](src/generated/server/worldmonitor/resilience/v1/service_server.ts)
- [tests/energy-shock-seed.test.mts](tests/energy-shock-seed.test.mts)
- [tests/energy-shock-v2.test.mjs](tests/energy-shock-v2.test.mjs)

</details>



World Monitor employs a **protobuf-first** architecture for its entire API surface. This design ensures strict type safety across the boundary between the TypeScript/Rust clients and the Vercel Edge/Railway backend services. The schema acts as the single source of truth for over 30 domain-specific services, ranging from military intelligence to economic indicators.

### System Schema Flow

The diagram below illustrates how a single `.proto` definition propagates through the system to generate server interfaces, client SDKs, and public documentation.

**API Entity Propagation**
```mermaid
graph TD
    Proto["service.proto (Protobuf Definition)"] -- "sebuf-gen" --> SrvStub["service_server.ts (Server Interfaces)"]
    Proto -- "sebuf-gen" --> CliStub["service_client.ts (Client SDK)"]
    Proto -- "sebuf-gen" --> OpenAPI["OpenAPI YAML/JSON"]
    
    SrvStub --> Gateway["createDomainGateway() in gateway.ts"]
    CliStub --> DataLoader["DataLoaderManager.ts"]
    OpenAPI --> Mintlify["Mintlify Dev Portal"]
    
    subgraph "Code Entity Space"
        Gateway
        SrvStub
        CliStub
    end
```
Sources: [server/gateway.ts:1-23](), [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-40](), [server/gateway.ts:4-10]()

---

## Service Definitions & Code Generation

The system uses `sebuf`, a custom Protobuf plugin, to generate idiomatic TypeScript code for both clients and servers. Unlike standard gRPC, this implementation focuses on JSON-over-HTTP, making it compatible with Vercel Edge Functions while maintaining the benefits of Protobuf's structured messaging.

### Key Characteristics:
*   **Domain Isolation**: Services are grouped by domain (e.g., `economic`, `intelligence`, `resilience`) to minimize bundle sizes in edge environments [server/gateway.ts:8-10]().
*   **Dual Generation**: Every `.proto` file produces a `service_server.ts` for the backend to implement (e.g., `ResilienceServiceHandler`) [src/generated/server/worldmonitor/resilience/v1/service_server.ts:177-181]() and a `service_client.ts` for the frontend to consume [src/generated/client/worldmonitor/economic/v1/service_client.ts:1-3]().
*   **HTTP Annotations**: The generation process maps Protobuf RPCs to specific HTTP methods and paths, such as mapping `getResilienceScore` to `GET /api/resilience/v1/get-resilience-score` [src/generated/server/worldmonitor/resilience/v1/service_server.ts:189-191]().

For details on the build pipeline and directory structure, see [Service Definitions & Code Generation](#19.1).

---

## OpenAPI & Documentation

The Protobuf definitions are also used to generate comprehensive OpenAPI 3.1.0 specifications. These specs power the World Monitor Developer Portal, providing interactive documentation for external integrations and internal reference.

### Documentation Stack:
*   **OpenAPI Specs**: Detailed specifications are maintained in YAML and JSON formats for every service, including `IntelligenceService` and `EconomicService` [docs/api/IntelligenceService.openapi.yaml:1-10](), [docs/api/EconomicService.openapi.json:1-10]().
*   **Automatic Sync**: Changes in `.proto` files update the OpenAPI files which include detailed schema definitions for complex objects like `CiiScore` or `ResilienceDomain` [docs/api/IntelligenceService.openapi.json:44-55](), [docs/api/ResilienceService.openapi.json:172-177]().
*   **JMESPath Support**: Most GET endpoints support a `jmespath` parameter for server-side response projection, documented directly in the OpenAPI spec [docs/api/IntelligenceService.openapi.yaml:26-33](), [server/gateway.ts:29-29]().

For details on the developer portal and public API keys, see [OpenAPI Documentation & Developer Portal](#19.2).

---

## Global API Configuration

API behavior, including CORS, caching, and rate limiting, is centralized in the `gateway.ts` logic via `createDomainGateway`. This ensures that all 30+ services adhere to the same security and performance standards.

### Cache Tiers
The system defines standard `CacheTier` levels that map to specific `Cache-Control` and `CDN-Cache-Control` headers to optimize performance across the browser, Cloudflare edge, and Vercel CDN [server/gateway.ts:126-159]().

| Tier | TTL (s-maxage) | Use Case |
| :--- | :--- | :--- |
| `fast` | 300s | Rapidly changing signals [server/gateway.ts:137]() |
| `medium` | 600s | Standard intelligence feeds [server/gateway.ts:138]() |
| `slow` | 1800s | Strategic assessments [server/gateway.ts:139]() |
| `live` | 60s | High-precision tracking (e.g. Tankers) [server/gateway.ts:144]() |
| `daily` | 14400s | Economic indicators and static data [server/gateway.ts:142]() |

### Security & Rate Limiting
Access is managed through a multi-layered approach:
*   **API Key Validation**: Handled via `validateApiKey` [server/gateway.ts:16-16]().
*   **Entitlement Checks**: PRO-gated endpoints (like `ResilienceService`) verify subscription tiers [server/gateway.ts:31-31](), [docs/api/ResilienceService.openapi.yaml:16-17]().
*   **Rate Limiting**: Implements burst protection and daily quotas [server/gateway.ts:54-64]().

**Request Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant C as Client (TS SDK)
    participant G as Gateway (server/gateway.ts)
    participant H as Handler (e.g. ResilienceServiceHandler)
    
    C->>G: GET /api/resilience/v1/...
    G->>G: resolveClerkSession()
    G->>G: checkEntitlementDetailed()
    G->>G: checkRateLimit()
    G->>H: Invoke handler.getResilienceScore()
    H-->>G: GetResilienceScoreResponse
    G->>G: projectJsonResponse (JMESPath)
    G-->>C: JSON + TIER_HEADERS
```
Sources: [server/gateway.ts:31-32](), [server/gateway.ts:22-29](), [src/generated/server/worldmonitor/resilience/v1/service_server.ts:177-181]()

---

## Child Pages
*   [Service Definitions & Code Generation](#19.1) — Protobuf structure, sebuf HTTP annotations, and TypeScript stub generation.
*   [OpenAPI Documentation & Developer Portal](#19.2) — Mintlify-based docs, OpenAPI specs, and public API key management.
*   [SDKs & CLI](#19.3) — Official language SDKs, CLI tools, and MCP (Model Context Protocol) integration patterns.

---

# Page: Service Definitions & Code Generation

# Service Definitions & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/EconomicService.openapi.json](docs/api/EconomicService.openapi.json)
- [docs/api/EconomicService.openapi.yaml](docs/api/EconomicService.openapi.yaml)
- [docs/api/IntelligenceService.openapi.json](docs/api/IntelligenceService.openapi.json)
- [docs/api/IntelligenceService.openapi.yaml](docs/api/IntelligenceService.openapi.yaml)
- [docs/api/SupplyChainService.openapi.json](docs/api/SupplyChainService.openapi.json)
- [docs/api/SupplyChainService.openapi.yaml](docs/api/SupplyChainService.openapi.yaml)
- [proto/worldmonitor/economic/v1/service.proto](proto/worldmonitor/economic/v1/service.proto)
- [proto/worldmonitor/intelligence/v1/compute_energy_shock.proto](proto/worldmonitor/intelligence/v1/compute_energy_shock.proto)
- [proto/worldmonitor/intelligence/v1/intelligence.proto](proto/worldmonitor/intelligence/v1/intelligence.proto)
- [proto/worldmonitor/intelligence/v1/service.proto](proto/worldmonitor/intelligence/v1/service.proto)
- [proto/worldmonitor/supply_chain/v1/service.proto](proto/worldmonitor/supply_chain/v1/service.proto)
- [proto/worldmonitor/supply_chain/v1/supply_chain_data.proto](proto/worldmonitor/supply_chain/v1/supply_chain_data.proto)
- [server/gateway.ts](server/gateway.ts)
- [server/worldmonitor/economic/v1/handler.ts](server/worldmonitor/economic/v1/handler.ts)
- [server/worldmonitor/intelligence/v1/_shock-compute.ts](server/worldmonitor/intelligence/v1/_shock-compute.ts)
- [server/worldmonitor/intelligence/v1/compute-energy-shock.ts](server/worldmonitor/intelligence/v1/compute-energy-shock.ts)
- [server/worldmonitor/intelligence/v1/handler.ts](server/worldmonitor/intelligence/v1/handler.ts)
- [server/worldmonitor/supply-chain/v1/get-chokepoint-status.ts](server/worldmonitor/supply-chain/v1/get-chokepoint-status.ts)
- [server/worldmonitor/supply-chain/v1/handler.ts](server/worldmonitor/supply-chain/v1/handler.ts)
- [src/components/SupplyChainPanel.ts](src/components/SupplyChainPanel.ts)
- [src/generated/client/worldmonitor/economic/v1/service_client.ts](src/generated/client/worldmonitor/economic/v1/service_client.ts)
- [src/generated/client/worldmonitor/intelligence/v1/service_client.ts](src/generated/client/worldmonitor/intelligence/v1/service_client.ts)
- [src/generated/client/worldmonitor/supply_chain/v1/service_client.ts](src/generated/client/worldmonitor/supply_chain/v1/service_client.ts)
- [src/generated/server/worldmonitor/economic/v1/service_server.ts](src/generated/server/worldmonitor/economic/v1/service_server.ts)
- [src/generated/server/worldmonitor/intelligence/v1/service_server.ts](src/generated/server/worldmonitor/intelligence/v1/service_server.ts)
- [src/generated/server/worldmonitor/supply_chain/v1/service_server.ts](src/generated/server/worldmonitor/supply_chain/v1/service_server.ts)
- [src/services/supply-chain/index.ts](src/services/supply-chain/index.ts)
- [src/shared/premium-paths.ts](src/shared/premium-paths.ts)
- [tests/energy-shock-seed.test.mts](tests/energy-shock-seed.test.mts)
- [tests/energy-shock-v2.test.mjs](tests/energy-shock-v2.test.mjs)

</details>



World Monitor utilizes a protobuf-first API design to maintain strict type safety across its distributed architecture. The system uses a custom code generation pipeline, powered by the `sebuf` tool, to transform `.proto` definitions into TypeScript client stubs, server interfaces, and OpenAPI specifications.

## Proto Directory Structure

The `proto/` directory serves as the single source of truth for all data models and service interfaces. It is organized by domain and versioned to ensure backward compatibility.

*   **Domain Isolation**: Each major system (e.g., `economic`, `intelligence`, `supply_chain`) has its own subdirectory [src/generated/client/worldmonitor/economic/v1/service_client.ts:2-2]() [src/generated/client/worldmonitor/intelligence/v1/service_client.ts:2-2]().
*   **Message Granularity**: RPC request and response messages are strictly defined as interfaces in the generated code, mirroring the `.proto` structure [src/generated/client/worldmonitor/economic/v1/service_client.ts:4-11]().
*   **Annotations**: The system uses HTTP annotations to define RESTful mappings (paths and HTTP methods) directly within the IDL, which are then reflected in the generated OpenAPI specs [docs/api/IntelligenceService.openapi.yaml:11-12]().

### API Schema Organization
| Component | Path Pattern | Description |
| :--- | :--- | :--- |
| **Client Stubs** | `src/generated/client/worldmonitor/<domain>/v1/service_client.ts` | Generated TypeScript classes for frontend API calls. |
| **Server Interfaces** | `src/generated/server/worldmonitor/<domain>/v1/service_server.ts` | Type definitions for backend handler implementation. |
| **OpenAPI Specs** | `docs/api/<Service>.openapi.json` | JSON/YAML schema for documentation and external SDK generation. |

Sources: [src/generated/client/worldmonitor/economic/v1/service_client.ts:1-20](), [src/generated/server/worldmonitor/intelligence/v1/service_server.ts:1-20](), [docs/api/IntelligenceService.openapi.json:1-50]()

## Code Generation Pipeline

The build pipeline automates the creation of typed interfaces for both the frontend (client) and the Vercel Edge Functions (server).

### 1. TypeScript Client Generation
The generator produces `service_client.ts` files containing class-based clients. These clients handle the serialization of request parameters into URL query strings (for GET) or JSON bodies (for POST).
*   **Location**: `src/generated/client/worldmonitor/<domain>/v1/service_client.ts` [src/generated/client/worldmonitor/supply_chain/v1/service_client.ts:1-4]().
*   **Usage**: Frontend services instantiate these clients, often passing a custom `fetch` wrapper like `premiumFetch` to handle authentication [src/services/supply-chain/index.ts:51-51]().

### 2. TypeScript Server Generation
The generator produces `service_server.ts` files containing interface definitions that backend handlers must implement.
*   **Location**: `src/generated/server/worldmonitor/<domain>/v1/service_server.ts` [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-4]().
*   **Usage**: The `gateway.ts` utilizes `ServerOptions` from these generated files to configure error mapping and response handling [server/gateway.ts:88-90]().

### 3. OpenAPI Documentation
The pipeline generates OpenAPI 3.1.0 specifications. These are used to power the Mintlify-based developer portal and define the public API surface.
*   **Location**: `docs/api/<ServiceName>.openapi.yaml` [docs/api/EconomicService.openapi.yaml:1-10]().
*   **Projections**: The specs document the `jmespath` parameter, which allows server-side JSON projection [docs/api/IntelligenceService.openapi.yaml:26-33]().

### Data Flow: Definition to Implementation

Title: "Protobuf Code Generation & Usage Flow"
```mermaid
graph TD
    subgraph "IDL Space"
        PROTO["service.proto"]
        ANN["sebuf.http annotations"]
    end

    subgraph "Build Pipeline"
        SEBUF["sebuf compiler"]
    end

    subgraph "Code Entity Space"
        CLIENT_STUB["service_client.ts (Client Class)"]
        SERVER_INT["service_server.ts (Interfaces)"]
        OPENAPI["OpenAPI Specs (JSON/YAML)"]
    end

    subgraph "Runtime Space"
        UI_COMP["SupplyChainPanel.ts"]
        FE_SERVICE["services/supply-chain/index.ts"]
        EDGE_GATEWAY["gateway.ts (Vercel Edge)"]
        RPC_HANDLER["SupplyChainServiceClient"]
    end

    PROTO --> SEBUF
    ANN --> SEBUF
    
    SEBUF --> CLIENT_STUB
    SEBUF --> SERVER_INT
    SEBUF --> OPENAPI

    CLIENT_STUB --> FE_SERVICE
    FE_SERVICE --> UI_COMP
    
    SERVER_INT --> EDGE_GATEWAY
    RPC_HANDLER --> EDGE_GATEWAY
```
Sources: [src/generated/client/worldmonitor/supply_chain/v1/service_client.ts:1-4](), [src/services/supply-chain/index.ts:8-51](), [server/gateway.ts:88-90](), [docs/api/IntelligenceService.openapi.json:1-20]()

## Sebuf HTTP Annotations & Premium Paths

World Monitor utilizes `sebuf` annotations to bridge the gap between gRPC-style definitions and standard HTTP/1.1 requirements. Additionally, specific paths are flagged as "Premium" to enforce authentication.

*   **Method Configuration**: Defines the specific sub-path and the `HTTP_METHOD`. For example, `GetRiskScores` is mapped to `/api/intelligence/v1/get-risk-scores` [docs/api/IntelligenceService.openapi.yaml:11-12]().
*   **Premium Enforcement**: The `PREMIUM_RPC_PATHS` set acts as a secondary registry. If a generated path (e.g., `/api/supply-chain/v1/get-bypass-options`) is in this set, the client automatically attaches auth tokens via `premiumFetch` [src/shared/premium-paths.ts:7-24]().
*   **Gateway Validation**: The `gateway.ts` checks these paths to validate API keys or Clerk sessions before allowing the request to reach the domain handler [server/gateway.ts:31-32]().

## Client-Side Implementation

The frontend consumes generated clients within the `src/services/` layer. These services wrap raw RPC calls with circuit breakers and caching.

*   **Initialization**: Clients like `SupplyChainServiceClient` are initialized with a base URL and a fetch implementation [src/services/supply-chain/index.ts:51-51]().
*   **Resilience**: Methods use `CircuitBreaker` instances (e.g., `shippingBreaker`) to prevent cascading failures if an edge function is down [src/services/supply-chain/index.ts:53-68]().
*   **UI Integration**: UI components like `SupplyChainPanel` import the generated response types to ensure strict typing of data update functions [src/components/SupplyChainPanel.ts:2-9]().

### Example: Supply Chain Service Integration

Title: "Supply Chain RPC Request Trace"
```mermaid
sequenceDiagram
    participant UI as "SupplyChainPanel.ts"
    participant SVC as "services/supply-chain/index.ts"
    participant CL as "SupplyChainServiceClient"
    participant GW as "gateway.ts (Vercel Edge)"
    participant PR as "PREMIUM_RPC_PATHS"

    UI->>SVC: fetchCountryChokepointIndex(iso2)
    SVC->>PR: hasPremiumAccess() check
    SVC->>CL: getCountryChokepointIndex({iso2})
    CL->>GW: HTTP GET /api/supply-chain/v1/get-country-chokepoint-index
    GW->>GW: checkRateLimit()
    GW->>GW: checkEntitlementDetailed()
    GW-->>UI: Returns GetCountryChokepointIndexResponse
```
Sources: [src/components/SupplyChainPanel.ts:93-96](), [src/services/supply-chain/index.ts:138-153](), [src/shared/premium-paths.ts:23-23](), [server/gateway.ts:22-32]()

## Server-Side Implementation

Backend services are deployed as Vercel Edge Functions. A centralized `gateway.ts` manages cross-cutting concerns for all RPC handlers.

*   **Gateway Logic**: `createDomainGateway` (referenced by `serverOptions`) applies CORS, rate limiting, and error mapping [server/gateway.ts:1-23]().
*   **Cache Tiers**: The gateway references `RPC_CACHE_TIER` to apply specific TTLs, such as the `live` tier (60s) for high-frequency data [server/gateway.ts:132-144]().
*   **Response Projection**: The gateway supports server-side JMESPath projection, allowing clients to request only a subset of the generated response types [server/gateway.ts:29-29]().

Sources: [server/gateway.ts:1-161](), [src/generated/server/worldmonitor/economic/v1/service_server.ts:1-12]()

---

# Page: OpenAPI Documentation & Developer Portal

# OpenAPI Documentation & Developer Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blog-site/src/content.config.ts](blog-site/src/content.config.ts)
- [blog-site/src/content/blog/free-vs-paid-real-time-intelligence-dashboards.md](blog-site/src/content/blog/free-vs-paid-real-time-intelligence-dashboards.md)
- [blog-site/src/layouts/Base.astro](blog-site/src/layouts/Base.astro)
- [blog-site/src/layouts/BlogPost.astro](blog-site/src/layouts/BlogPost.astro)
- [blog-site/src/pages/index.astro](blog-site/src/pages/index.astro)
- [blog-site/src/pages/posts/[...id].astro](blog-site/src/pages/posts/[...id].astro)
- [blog-site/src/styles/global.css](blog-site/src/styles/global.css)
- [docs/COMMUNITY-PROMOTION-GUIDE.md](docs/COMMUNITY-PROMOTION-GUIDE.md)
- [docs/Docs_To_Review/DOCUMENTATION.md](docs/Docs_To_Review/DOCUMENTATION.md)
- [docs/Docs_To_Review/README.md](docs/Docs_To_Review/README.md)
- [docs/PRESS_KIT.md](docs/PRESS_KIT.md)
- [docs/adding-endpoints.mdx](docs/adding-endpoints.mdx)
- [docs/agent-discovery.mdx](docs/agent-discovery.mdx)
- [docs/ai-intelligence.mdx](docs/ai-intelligence.mdx)
- [docs/api-brief.mdx](docs/api-brief.mdx)
- [docs/api-commerce.mdx](docs/api-commerce.mdx)
- [docs/api-key-deployment.mdx](docs/api-key-deployment.mdx)
- [docs/api-notifications.mdx](docs/api-notifications.mdx)
- [docs/api-oauth.mdx](docs/api-oauth.mdx)
- [docs/api-platform.mdx](docs/api-platform.mdx)
- [docs/api-proxies.mdx](docs/api-proxies.mdx)
- [docs/api-reference.mdx](docs/api-reference.mdx)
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
- [docs/mcp-error-catalog.mdx](docs/mcp-error-catalog.mdx)
- [docs/mcp-jmespath.mdx](docs/mcp-jmespath.mdx)
- [docs/mcp-quickstart.mdx](docs/mcp-quickstart.mdx)
- [docs/mcp-tools-reference.mdx](docs/mcp-tools-reference.mdx)
- [docs/orbital-surveillance.mdx](docs/orbital-surveillance.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/panels/chat-analyst.mdx](docs/panels/chat-analyst.mdx)
- [docs/panels/daily-market-brief.mdx](docs/panels/daily-market-brief.mdx)
- [docs/panels/deduction.mdx](docs/panels/deduction.mdx)
- [docs/panels/latest-brief.mdx](docs/panels/latest-brief.mdx)
- [docs/panels/regional-intelligence.mdx](docs/panels/regional-intelligence.mdx)
- [docs/relay-parameters.mdx](docs/relay-parameters.mdx)
- [docs/usage-auth.mdx](docs/usage-auth.mdx)
- [docs/usage-errors.mdx](docs/usage-errors.mdx)
- [docs/usage-quickstart.mdx](docs/usage-quickstart.mdx)
- [docs/usage-rate-limits.mdx](docs/usage-rate-limits.mdx)
- [public/data/country-boundary-overrides.geojson](public/data/country-boundary-overrides.geojson)
- [scripts/enforce-mintlify-reserved-slugs.mjs](scripts/enforce-mintlify-reserved-slugs.mjs)
- [scripts/fetch-country-boundary-overrides.mjs](scripts/fetch-country-boundary-overrides.mjs)
- [server/_shared/api-key-rate-limit.ts](server/_shared/api-key-rate-limit.ts)
- [tests/api-key-rate-limit.test.mts](tests/api-key-rate-limit.test.mts)
- [tests/blog-faq-ld.test.mjs](tests/blog-faq-ld.test.mjs)
- [tests/docs-signal-alignment.test.mts](tests/docs-signal-alignment.test.mts)
- [tests/mcp-api-parity.test.mjs](tests/mcp-api-parity.test.mjs)
- [tests/mcp-jmespath-doc-parity.test.mjs](tests/mcp-jmespath-doc-parity.test.mjs)
- [tests/mcp-tools-reference-docs.test.mjs](tests/mcp-tools-reference-docs.test.mjs)

</details>



World Monitor provides a comprehensive developer ecosystem including a Mintlify-powered documentation site, OpenAPI specifications for its 35+ microservices, a dedicated Astro-based engineering blog, and a public API key infrastructure for external integrations and Model Context Protocol (MCP) agents.

## Mintlify Documentation Engine

The primary documentation hub is managed via Mintlify, configured through a central `docs/docs.json` file. This site serves as the "Source of Truth" for both high-level design philosophy and low-level API references.

### Configuration & Structure
The documentation is organized into logical groups that reflect the platform's multi-domain intelligence approach:
*   **Intelligence & Analysis**: Documentation on algorithms like the Country Instability Index (CII) and Geographic Convergence [docs/docs.json:92-111]().
*   **Map Layers**: Technical details on the 56 data layers, including Orbital Surveillance and Maritime Intelligence [docs/docs.json:122-133]().
*   **MCP & Integrations**: Detailed guides for connecting AI agents via the Model Context Protocol [docs/docs.json:194-209]().

### OpenAPI Integration
The portal dynamically renders API documentation from YAML and JSON specifications. The platform exposes a bundled spec at `/openapi.yaml` covering every REST service, from Conflict and Resilience to Market and Climate data [docs/agent-discovery.mdx:41-42]().

**Documentation Data Flow**
The documentation site aggregates content from Markdown/MDX files and OpenAPI specs to provide a unified developer experience.

Title: Documentation Assembly Flow
```mermaid
graph TD
    subgraph "Content Sources"
        MDX["MDX Files (.mdx)"]
        OAS["OpenAPI Specs (.yaml)"]
        META["docs.json"]
    end

    subgraph "Mintlify Engine"
        PARSER["Mintlify Parser"]
        RENDER["Static Site Generator"]
    end

    subgraph "Developer Portal"
        SITE["docs.worldmonitor.app"]
    end

    META --> PARSER
    MDX --> PARSER
    OAS --> PARSER
    PARSER --> RENDER
    RENDER --> SITE
```
Sources: [docs/docs.json:1-52](), [docs/documentation.mdx:1-30](), [docs/architecture.mdx:1-20](), [docs/agent-discovery.mdx:41-42]()

## Engineering Blog (Astro)

The engineering blog, hosted at `/blog`, is built using **Astro** to ensure high SEO performance and minimal JavaScript overhead.

### Key Components
*   **Base Layout**: A global Astro layout (`Base.astro`) that handles SEO metadata, JSON-LD for structured data (FAQs, Breadcrumbs), and OpenGraph tags for social previews [blog-site/src/layouts/Base.astro:1-85]().
*   **BlogPost Layout**: Specialized layout (`BlogPost.astro`) that calculates reading time and extracts FAQ schema from Markdown content using `extractFaqLd` [blog-site/src/layouts/BlogPost.astro:57-145]().
*   **Analytics**: Integrated with the "Abacus" analytics script to track engagement across subdomains including `tech`, `finance`, and `commodity` [blog-site/src/layouts/Base.astro:91]().

Sources: [blog-site/src/layouts/Base.astro:1-145](), [blog-site/src/layouts/BlogPost.astro:1-183]()

## Agent Discovery & MCP

World Monitor is "agent-native," exposing machine-readable discovery endpoints that allow AI agents to navigate the API surface without hardcoded paths.

### Discovery Endpoints
The system utilizes RFC 8288 `Link` headers to point agents toward the API catalog and service descriptors [docs/agent-discovery.mdx:10-34]().

| Endpoint | Standard | Purpose |
| :--- | :--- | :--- |
| `/.well-known/api-catalog` | RFC 9727 | JSON linkset bundling all discovery URLs [docs/agent-discovery.mdx:40]() |
| `/.well-known/mcp/server-card.json` | MCP | Descriptor for MCP transport and capabilities [docs/agent-discovery.mdx:43]() |
| `/llms.txt` | llmstxt.org | LLM-friendly markdown briefing of capabilities [docs/agent-discovery.mdx:47]() |

### Model Context Protocol (MCP) Tools
The MCP server exposes 41 live tools (e.g., `get_market_data`, `get_conflict_events`) over a JSON-RPC interface [docs/mcp-quickstart.mdx:6-8]().
*   **JMESPath Projection**: Tools accept a `jmespath` argument to filter responses server-side, reducing context window usage by up to 95% [docs/mcp-quickstart.mdx:98-109]().
*   **Output Schema**: Every tool declares a `Tool.outputSchema` (MCP 2025-06-18) for client-side validation and type generation [docs/mcp-tools-reference.mdx:78-83]().

Sources: [docs/agent-discovery.mdx:1-112](), [docs/mcp-quickstart.mdx:1-123](), [docs/mcp-tools-reference.mdx:1-140]()

## Public API & Security Model

World Monitor implements a tiered rate-limiting and security model for its public endpoints.

### Rate Limiting Strategy
Limits are enforced at the Vercel Edge runtime using Upstash Redis counters, utilizing a sliding 60-second window [docs/usage-rate-limits.mdx:5-6]().

| Tier | Burst Limit | Daily Allowance |
| :--- | :--- | :--- |
| **Public IP** | 600 req/min | N/A [docs/usage-rate-limits.mdx:12]() |
| **API Starter** | 60 req/min | 1,000 req/day [docs/usage-rate-limits.mdx:30]() |
| **API Business**| 300 req/min | 10,000 req/day [docs/usage-rate-limits.mdx:31]() |
| **Pro (MCP)** | 60 req/min | 50 calls/day [docs/usage-rate-limits.mdx:122]() |

### API Key Infrastructure
Public API keys (`wm_...`) are authenticated via the `X-WorldMonitor-Key` header [docs/mcp-quickstart.mdx:54](). The system maintains parity between the REST API and MCP tools through automated CI tests that verify every public OpenAPI operation is mapped to an MCP tool or explicitly excluded with a reason (e.g., `mutating`, `llm-passthrough`) [tests/mcp-api-parity.test.mjs:1-15](), [tests/mcp-api-parity.test.mjs:63-84]().

**Request Validation Flow**
Title: API Request Authentication Sequence
```mermaid
sequenceDiagram
    participant Client
    participant Auth as "api/mcp/auth.ts"
    participant Limiter as "api/_rate-limit.js"
    participant Handler as "Edge Function"

    Client->>Auth: Request with X-WorldMonitor-Key
    Note over Auth: Resolve Auth Context
    Auth->>Limiter: Check Quota (Redis)
    alt Quota Exceeded
        Limiter-->>Client: 429 Too Many Requests
    else Allowed
        Limiter->>Handler: Invoke Service
        Handler-->>Client: 200 OK (with RateLimit headers)
    end
```
Sources: [docs/usage-rate-limits.mdx:1-129](), [tests/mcp-api-parity.test.mjs:1-130](), [docs/mcp-error-catalog.mdx:25-46]()

## Developer Tooling & Monitoring

### Health & Monitoring
The `/api/health` endpoint provides real-time status of data seeds, including freshness timestamps and record counts [docs/agent-discovery.mdx:49](). It bypasses standard CDN caching to ensure agents receive current system status [docs/usage-rate-limits.mdx:69]().

### Error Handling
The MCP and REST APIs use a unified error catalog. JSON-RPC errors include specific codes like `-32001` (Unauthorized) and `-32029` (Rate Limited), paired with standard HTTP statuses [docs/mcp-error-catalog.mdx:37-46]().

Sources: [docs/agent-discovery.mdx:49-51](), [docs/usage-rate-limits.mdx:64-71](), [docs/mcp-error-catalog.mdx:1-85]()

---

# Page: SDKs & CLI

# SDKs & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api-route-exceptions.json](api/api-route-exceptions.json)
- [api/mcp.ts](api/mcp.ts)
- [api/mcp/constants.ts](api/mcp/constants.ts)
- [api/mcp/handler.ts](api/mcp/handler.ts)
- [api/mcp/types.ts](api/mcp/types.ts)
- [docs/Docs_To_Review/README.md](docs/Docs_To_Review/README.md)
- [docs/adding-endpoints.mdx](docs/adding-endpoints.mdx)
- [docs/agent-discovery.mdx](docs/agent-discovery.mdx)
- [docs/api-brief.mdx](docs/api-brief.mdx)
- [docs/api-commerce.mdx](docs/api-commerce.mdx)
- [docs/api-notifications.mdx](docs/api-notifications.mdx)
- [docs/api-oauth.mdx](docs/api-oauth.mdx)
- [docs/api-platform.mdx](docs/api-platform.mdx)
- [docs/api-proxies.mdx](docs/api-proxies.mdx)
- [docs/api-reference.mdx](docs/api-reference.mdx)
- [docs/mcp-error-catalog.mdx](docs/mcp-error-catalog.mdx)
- [docs/mcp-jmespath.mdx](docs/mcp-jmespath.mdx)
- [docs/mcp-quickstart.mdx](docs/mcp-quickstart.mdx)
- [docs/mcp-tools-reference.mdx](docs/mcp-tools-reference.mdx)
- [docs/panels/chat-analyst.mdx](docs/panels/chat-analyst.mdx)
- [docs/panels/daily-market-brief.mdx](docs/panels/daily-market-brief.mdx)
- [docs/panels/deduction.mdx](docs/panels/deduction.mdx)
- [docs/panels/latest-brief.mdx](docs/panels/latest-brief.mdx)
- [docs/panels/regional-intelligence.mdx](docs/panels/regional-intelligence.mdx)
- [docs/usage-auth.mdx](docs/usage-auth.mdx)
- [docs/usage-errors.mdx](docs/usage-errors.mdx)
- [docs/usage-quickstart.mdx](docs/usage-quickstart.mdx)
- [docs/usage-rate-limits.mdx](docs/usage-rate-limits.mdx)
- [public/.well-known/agent-skills/check-chokepoint-status/SKILL.md](public/.well-known/agent-skills/check-chokepoint-status/SKILL.md)
- [public/.well-known/agent-skills/check-sanctions-pressure/SKILL.md](public/.well-known/agent-skills/check-sanctions-pressure/SKILL.md)
- [public/.well-known/agent-skills/fetch-country-brief/SKILL.md](public/.well-known/agent-skills/fetch-country-brief/SKILL.md)
- [public/.well-known/agent-skills/fetch-news-digest/SKILL.md](public/.well-known/agent-skills/fetch-news-digest/SKILL.md)
- [public/.well-known/agent-skills/fetch-resilience-score/SKILL.md](public/.well-known/agent-skills/fetch-resilience-score/SKILL.md)
- [public/.well-known/agent-skills/get-market-quotes/SKILL.md](public/.well-known/agent-skills/get-market-quotes/SKILL.md)
- [public/.well-known/agent-skills/index.json](public/.well-known/agent-skills/index.json)
- [public/.well-known/agent-skills/scan-cyber-threats/SKILL.md](public/.well-known/agent-skills/scan-cyber-threats/SKILL.md)
- [public/.well-known/agent-skills/track-conflict-events/SKILL.md](public/.well-known/agent-skills/track-conflict-events/SKILL.md)
- [public/.well-known/mcp/server-card.json](public/.well-known/mcp/server-card.json)
- [scripts/build-agent-skills-index.mjs](scripts/build-agent-skills-index.mjs)
- [scripts/enforce-mintlify-reserved-slugs.mjs](scripts/enforce-mintlify-reserved-slugs.mjs)
- [server/_shared/api-key-rate-limit.ts](server/_shared/api-key-rate-limit.ts)
- [tests/agent-skills-index.test.mjs](tests/agent-skills-index.test.mjs)
- [tests/api-key-rate-limit.test.mts](tests/api-key-rate-limit.test.mts)
- [tests/live-api-cache-auth-regression.test.mjs](tests/live-api-cache-auth-regression.test.mjs)
- [tests/mcp-api-parity.test.mjs](tests/mcp-api-parity.test.mjs)
- [tests/mcp-capability-parity.test.mjs](tests/mcp-capability-parity.test.mjs)
- [tests/mcp-jmespath-doc-parity.test.mjs](tests/mcp-jmespath-doc-parity.test.mjs)
- [tests/mcp-jmespath.test.mjs](tests/mcp-jmespath.test.mjs)
- [tests/mcp-resources.test.mjs](tests/mcp-resources.test.mjs)
- [tests/mcp-tools-list-compression.test.mjs](tests/mcp-tools-list-compression.test.mjs)
- [tests/mcp-tools-reference-docs.test.mjs](tests/mcp-tools-reference-docs.test.mjs)
- [tests/mcp-transport-conformance.test.mjs](tests/mcp-transport-conformance.test.mjs)
- [tests/mcp.test.mjs](tests/mcp.test.mjs)

</details>



World Monitor provides programmatic access to its global intelligence stack through multiple channels, including a Model Context Protocol (MCP) server, a command-line interface (CLI), and official SDKs. The system is designed with an "MCP-first" philosophy, ensuring that all real-time data layers—from maritime chokepoints to geopolitical conflict events—are machine-readable and projection-ready.

## MCP Server Architecture

The World Monitor MCP server implements the [Model Context Protocol](https://modelcontextprotocol.io) to bridge the gap between LLM agents and the intelligence data layer. It supports the `2025-06-18` protocol version by default, with fallback to `2025-03-26` [api/mcp.ts:35-41]().

### Request Handling & Transport
The server utilizes a `streamableHttp` transport [public/.well-known/mcp/server-card.json:17-20](). The core logic is decoupled from the Vercel Edge entry point, residing in a dedicated handler that manages JSON-RPC 2.0 envelopes [api/mcp/handler.ts:27-32]().

### Authentication & Quota
The server employs a dual-tier authentication model:
1.  **Public Discovery**: Methods like `initialize`, `tools/list`, and `resources/list` are accessible without credentials to allow agents to scan capabilities [api/mcp/handler.ts:63-73]().
2.  **Gated Data Access**: Data-bearing methods such as `tools/call` and `resources/read` require either a Bearer token (OAuth2) or an `X-WorldMonitor-Key` header [api/mcp/handler.ts:79-82]().

Pro users are subject to a daily quota (typically 50 calls/day), which is enforced via an `INCR`-first reservation pattern in Redis [api/mcp/quota.ts:41-43]().

### MCP System Data Flow
The following diagram illustrates how an MCP request is processed, from the initial anonymous discovery to authenticated tool execution.

**MCP Request Lifecycle**
```mermaid
graph TD
    subgraph "Client Space"
        A["Claude Desktop / Cursor"] -- "POST /api/mcp" --> B["mcpHandler"]
    end

    subgraph "Logic Space (api/mcp/)"
        B --> C{"isPublicMethod?"}
        C -- "Yes" --> D["applyAnonDiscoveryLimit"]
        C -- "No" --> E["resolveAuthContext"]
        
        E -- "Valid Key/Token" --> F["runProPreChecks"]
        F --> G["reserveQuota (Redis)"]
        G --> H["dispatchToolsCall"]
        
        H --> I["executeTool"]
        I --> J["applyJmespath"]
    end

    subgraph "Data Space"
        J --> K[("Bootstrap Cache (Redis)")]
        J --> L["RPC Upstream"]
    end

    K --> M["rpcOk Response"]
    L --> M
    M --> A
```
Sources: [api/mcp/handler.ts:34-73](), [api/mcp/auth.ts:1-15](), [api/mcp/dispatch.ts:48-50](), [api/mcp/quota.ts:41-43]()

---

## Programmatic Projection with JMESPath

To minimize context window usage and reduce latency, the SDKs and MCP server support server-side projection using **JMESPath**. Every tool accepts a `jmespath` argument [docs/mcp-quickstart.mdx:98-100]().

### Constraints and Implementation
The projection engine is implemented in `api/mcp/jmespath.ts` and enforces strict safety limits to prevent resource exhaustion:
*   **Max Expression Size**: 1024 UTF-8 bytes [api/mcp.ts:17-18]().
*   **Max Output Size**: 256 KB [api/mcp.ts:17-18]().

If a projection exceeds these limits, the server returns a "soft-fail" envelope containing an error code (e.g., `projection_too_large`) rather than a hard HTTP error, allowing the agent to retry with a narrower filter [tests/mcp-jmespath.test.mjs:151-166]().

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| Expression Validation | `utf8ByteLength` check | [api/mcp/jmespath.ts:123-130]() |
| Error Handling | `ApplyJmespathResult` union | [api/mcp/types.ts:62-68]() |
| Identity Fallback | Returns original JSON if no expr | [tests/mcp-jmespath.test.mjs:59-64]() |

Sources: [api/mcp/jmespath.ts:1-120](), [tests/mcp-jmespath.test.mjs:1-170]()

---

## World Monitor CLI

The official CLI is distributed via the `worldmonitor` npm package [public/.well-known/agent-skills/index.json:75](). It provides a bridge for shell scripts and local development.

### Key Commands
*   `worldmonitor tools`: Lists all available intelligence tools (Public, no key required).
*   `worldmonitor call <tool_name> --api-key <key>`: Executes a specific tool.
*   `worldmonitor mcp`: Starts a local stdio-to-HTTP bridge for clients that do not support the `streamableHttp` transport.

Sources: [public/.well-known/agent-skills/index.json:72-76](), [docs/mcp-quickstart.mdx:37-50]()

---

## Tool Catalog & Agent Skills

The system exposes 40+ specialized tools categorized by intelligence domain [docs/mcp-tools-reference.mdx:115-122](). To aid discovery, the server implements `describe_tool`, which returns the full, uncompressed documentation for a specific tool [docs/mcp-tools-reference.mdx:34-45]().

### Agent Discovery (RFC v0.2.0)
World Monitor implements the **Agent Skills Discovery** protocol. A manifest at `/.well-known/agent-skills/index.json` provides high-level guidance to LLMs on when to reach for specific tools [public/.well-known/agent-skills/index.json:1-4]().

**Agent Skill Association**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        NL1["'Check if Suez is blocked'"]
        NL2["'Get risk score for Iran'"]
    end

    subgraph "Code Entity Space (MCP Tools)"
        T1["check-chokepoint-status"]
        T2["check-country-risk"]
    end

    subgraph "Implementation (api/mcp/registry/)"
        R1["get_chokepoint_status"]
        R2["get_country_risk"]
    end

    NL1 --> T1
    NL2 --> T2
    T1 -.-> R1
    T2 -.-> R2
```
Sources: [public/.well-known/agent-skills/index.json:41-50](), [public/.well-known/mcp/server-card.json:31-114]()

### Freshness & Caching
Most tools are "cache-backed," meaning they read from a high-performance Redis bootstrap cache. Responses include a standard envelope:
*   `cached_at`: ISO-8601 timestamp of the oldest data point [docs/mcp-tools-reference.mdx:112]().
*   `stale`: Boolean flag indicating if data has exceeded its freshness budget [docs/mcp-tools-reference.mdx:113]().

Sources: [docs/mcp-tools-reference.mdx:105-117](), [api/mcp/freshness.ts:1-15]()

---

## Implementation Details: `mcpHandler`

The `mcpHandler` is the primary entry point for all SDK and CLI interactions. It manages the lifecycle of a request, including protocol negotiation and SSE (Server-Sent Events) framing.

### SSE Framing
For `streamableHttp` transport, the handler converts JSON-RPC responses into SSE frames. It ensures that the `initialize` result is the first event in the stream and supports session-scoped replay via the `Last-Event-ID` header [api/mcp/handler.ts:103-143]().

### Protocol Negotiation
The server negotiates the protocol version at call-time. It checks the `MCP_PROTOCOL_FLOOR_2025_06_18` environment variable to determine if the 2025-06-18 features (like `outputSchema`) should be advertised [api/mcp.ts:24-41]().

Sources: [api/mcp/handler.ts:1-166](), [api/mcp.ts:1-42](), [tests/mcp-transport-conformance.test.mjs:149-176]()

---

# Page: Country Resilience Index

# Country Resilience Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/methodology/country-resilience-index.mdx](docs/methodology/country-resilience-index.mdx)
- [docs/methodology/indicator-sources.yaml](docs/methodology/indicator-sources.yaml)
- [scripts/backtest-resilience-outcomes.mjs](scripts/backtest-resilience-outcomes.mjs)
- [scripts/benchmark-resilience-external.mjs](scripts/benchmark-resilience-external.mjs)
- [scripts/compare-resilience-current-vs-proposed.mjs](scripts/compare-resilience-current-vs-proposed.mjs)
- [scripts/seed-resilience-scores.mjs](scripts/seed-resilience-scores.mjs)
- [scripts/seed-resilience-static.mjs](scripts/seed-resilience-static.mjs)
- [scripts/shared/wgi-indicator-keys.json](scripts/shared/wgi-indicator-keys.json)
- [scripts/validate-resilience-backtest.mjs](scripts/validate-resilience-backtest.mjs)
- [scripts/validate-resilience-correlation.mjs](scripts/validate-resilience-correlation.mjs)
- [server/error-mapper.ts](server/error-mapper.ts)
- [server/worldmonitor/resilience/v1/_dimension-scorers.ts](server/worldmonitor/resilience/v1/_dimension-scorers.ts)
- [server/worldmonitor/resilience/v1/_indicator-registry.ts](server/worldmonitor/resilience/v1/_indicator-registry.ts)
- [server/worldmonitor/resilience/v1/_shared.ts](server/worldmonitor/resilience/v1/_shared.ts)
- [server/worldmonitor/resilience/v1/get-resilience-ranking.ts](server/worldmonitor/resilience/v1/get-resilience-ranking.ts)
- [shared/wgi-indicator-keys.json](shared/wgi-indicator-keys.json)
- [tests/helpers/fake-upstash-redis.mts](tests/helpers/fake-upstash-redis.mts)
- [tests/helpers/resilience-fixtures.mts](tests/helpers/resilience-fixtures.mts)
- [tests/helpers/resilience-release-fixtures.mts](tests/helpers/resilience-release-fixtures.mts)
- [tests/helpers/resilience-scorer-doc-parity-specs.mts](tests/helpers/resilience-scorer-doc-parity-specs.mts)
- [tests/resilience-confidence-averaging.test.mts](tests/resilience-confidence-averaging.test.mts)
- [tests/resilience-dimension-monotonicity.test.mts](tests/resilience-dimension-monotonicity.test.mts)
- [tests/resilience-dimension-scorers.test.mts](tests/resilience-dimension-scorers.test.mts)
- [tests/resilience-doc-parity.test.mts](tests/resilience-doc-parity.test.mts)
- [tests/resilience-handlers.test.mts](tests/resilience-handlers.test.mts)
- [tests/resilience-indicator-extraction-plan.test.mjs](tests/resilience-indicator-extraction-plan.test.mjs)
- [tests/resilience-indicator-registry.test.mts](tests/resilience-indicator-registry.test.mts)
- [tests/resilience-pillar-aggregation.test.mts](tests/resilience-pillar-aggregation.test.mts)
- [tests/resilience-ranking.test.mts](tests/resilience-ranking.test.mts)
- [tests/resilience-release-gate.test.mts](tests/resilience-release-gate.test.mts)
- [tests/resilience-retired-dimensions-parity.test.mts](tests/resilience-retired-dimensions-parity.test.mts)
- [tests/resilience-scorers.test.mts](tests/resilience-scorers.test.mts)
- [tests/resilience-scores-seed.test.mjs](tests/resilience-scores-seed.test.mjs)
- [tests/resilience-static-seed.test.mjs](tests/resilience-static-seed.test.mjs)

</details>



The Country Resilience Index (CRI) is a high-level geopolitical intelligence system that provides real-time resilience scoring for 196 countries. Unlike static risk ratings, the CRI refreshes every 6 hours, combining long-run structural capacity with live operational stress signals. It utilizes a multi-dimensional model to measure absolute national shock-absorption and recovery capacity.

For implementation details on the mathematical engine, see [CRI Scoring Engine & Dimension Scorers](#20.1).

## System Architecture

The CRI operates as a pipeline starting from upstream data providers (World Bank, IMF, BIS, etc.), moving through a server-side seeding process, and terminating in a Redis-backed serving layer.

### 6-Domain / 20-Dimension Model
The index is structured into six functional domains which aggregate 20 active dimensions. Each dimension is composed of specific indicators defined in the `INDICATOR_REGISTRY` [server/worldmonitor/resilience/v1/_indicator-registry.ts:77-77]().

| Domain | Key Dimensions |
| :--- | :--- |
| **Economic** | Macro-Fiscal, Currency & External, Trade Policy, Financial Exposure |
| **Infrastructure** | Logistics & Supply, Cyber & Digital, Physical Infrastructure |
| **Energy** | Power System Security, Imported Fossil Dependence, Low Carbon Share |
| **Social-Governance** | Governance, Social Cohesion, Information/Cognitive |
| **Health-Food** | Public Service Health, Food & Water Security |
| **Recovery** | Fiscal Space, Liquid Reserves, Sovereign Buffers |

### Data Flow Diagram
The following diagram illustrates the transition from raw data ingestion to the final overall score calculation.

**CRI Data Pipeline**
```mermaid
graph TD
    subgraph "Upstream Data Sources"
        A["World Bank / IMF / BIS"]
        B["OWID / RSF / UCDP"]
    end

    subgraph "Seeding Layer (Node.js Scripts)"
        C["seed-resilience-static.mjs"]
        D["seed-resilience-scores.mjs"]
    end

    subgraph "Storage (Redis)"
        E[("resilience:static:XX")]
        F[("resilience:score:v25:")]
    end

    subgraph "Scoring Engine (Edge Functions)"
        G["scoreAllDimensions()"]
        H["weightedBlend()"]
        I["buildPillarList()"]
    end

    A --> C
    B --> C
    C --> E
    E --> G
    G --> H
    H --> I
    I --> D
    D --> F
```
Sources: [scripts/seed-resilience-static.mjs:28-30](), [scripts/seed-resilience-scores.mjs:76-77](), [server/worldmonitor/resilience/v1/_dimension-scorers.ts:61-62]()

## Scoring Philosophy

The CRI follows a **Mechanism Test**: every indicator must measure a direct shock-absorption or recovery channel [docs/methodology/country-resilience-index.mdx:22-24](). It intentionally avoids "wealth proxies" (e.g., pure GDP per capita) in favor of functional capacities like power grid integrity or reserve adequacy.

### Key Scoring Mechanics:
*   **Non-Compensatory Logic**: High scores in one pillar cannot fully offset critical failures in another. The `overall_score` uses a penalized formula that accounts for the minimum-performing pillar [docs/methodology/country-resilience-index.mdx:10-11]().
*   **Imputation Taxonomy**: When data is missing, the system distinguishes between "stable absence" (e.g., no conflict reported by UCDP implies stability) and "unmonitored" (data is simply unavailable), applying different penalty weights accordingly [server/worldmonitor/resilience/v1/_dimension-scorers.ts:97-131]().
*   **Pillar Integration**: Domains are regrouped into three strategic pillars: **Structural Readiness**, **Live Shock Exposure**, and **Recovery Capacity** [docs/methodology/country-resilience-index.mdx:10-10]().

For a deep dive into the math and formula flags, see [CRI Scoring Engine & Dimension Scorers](#20.1).

## Data Seeding & Validation

The system maintains high data integrity through a rigorous seeding and validation framework. 

*   **Static Seeder**: `seed-resilience-static.mjs` fetches annual and quarterly indicators from international organizations and stores them in a normalized per-country format [scripts/seed-resilience-static.mjs:52-62]().
*   **Score Seeder**: `seed-resilience-scores.mjs` triggers the scoring engine for the entire rankable universe and warms the Redis cache to ensure sub-100ms API responses [scripts/seed-resilience-scores.mjs:26-28]().
*   **Doc-Parity Gates**: Automated tests ensure that the prose in the methodology documentation exactly matches the constants defined in the code (e.g., cache prefixes, weights) [tests/resilience-doc-parity.test.mts:1-9]().

For details on the registry and CI gates, see [CRI Data Seeding & Validation](#20.2).

## User Interface & Deep Dives

The resilience data is surfaced to users via specialized components in the World Monitor dashboard.

*   **Resilience Widget**: Provides a high-level summary of a country's score, trend, and confidence level.
*   **Country Deep Dive**: An analytical panel that compares the CRI against the **Country Instability Index (CII)**, allowing analysts to distinguish between structural resilience and immediate volatility.
*   **Multi-Sector Shock Analysis**: Tools to simulate how specific shocks (e.g., energy price spikes) propagate through a country's resilience dimensions.

For implementation details of the frontend components, see [Country Deep Dive & Resilience Widget](#20.3).

## Code Map: Core Entities

The following diagram maps the logical resilience concepts to their specific implementations in the codebase.

**Logic-to-Code Mapping**
```mermaid
classDiagram
    class "ResilienceService" {
        <<Service>>
        getResilienceScore()
        getResilienceRanking()
    }
    class "ScoringEngine" {
        <<Logic>>
        scoreAllDimensions()
        weightedBlend()
    }
    class "DataSeeder" {
        <<Script>>
        seed-resilience-static.mjs
        seed-resilience-scores.mjs
    }
    class "Registry" {
        <<Config>>
        INDICATOR_REGISTRY
        RESILIENCE_DOMAIN_ORDER
    }

    ResilienceService --> ScoringEngine : "invokes"
    ScoringEngine --> Registry : "reads weights"
    DataSeeder --> ResilienceService : "warms cache"
    DataSeeder ..> Registry : "validates coverage"
```
Sources: [server/worldmonitor/resilience/v1/get-resilience-ranking.ts:7-8](), [server/worldmonitor/resilience/v1/_dimension-scorers.ts:16-48](), [server/worldmonitor/resilience/v1/_indicator-registry.ts:77-77]()

## Child Pages
- [CRI Scoring Engine & Dimension Scorers](#20.1)
- [CRI Data Seeding & Validation](#20.2)
- [Country Deep Dive & Resilience Widget](#20.3)

---
**Sources:**
- [docs/methodology/country-resilience-index.mdx:6-35]()
- [server/worldmonitor/resilience/v1/_dimension-scorers.ts:16-149]()
- [server/worldmonitor/resilience/v1/_indicator-registry.ts:77-164]()
- [server/worldmonitor/resilience/v1/_shared.ts:44-115]()
- [scripts/seed-resilience-scores.mjs:76-85]()
- [scripts/seed-resilience-static.mjs:28-62]()
- [tests/resilience-doc-parity.test.mts:1-40]()

---

# Page: CRI Scoring Engine & Dimension Scorers

# CRI Scoring Engine & Dimension Scorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/methodology/country-resilience-index.mdx](docs/methodology/country-resilience-index.mdx)
- [docs/methodology/country-resilience-index/validation/backtest-results.json](docs/methodology/country-resilience-index/validation/backtest-results.json)
- [docs/methodology/country-resilience-index/validation/benchmark-results.json](docs/methodology/country-resilience-index/validation/benchmark-results.json)
- [docs/methodology/energy-v2-flag-flip-runbook.md](docs/methodology/energy-v2-flag-flip-runbook.md)
- [docs/methodology/indicator-sources.yaml](docs/methodology/indicator-sources.yaml)
- [docs/snapshots/resilience-ranking-2026-05-28.json](docs/snapshots/resilience-ranking-2026-05-28.json)
- [scripts/capture-resilience-energy-v2-acceptance.mjs](scripts/capture-resilience-energy-v2-acceptance.mjs)
- [scripts/compare-resilience-current-vs-proposed.mjs](scripts/compare-resilience-current-vs-proposed.mjs)
- [scripts/freeze-resilience-ranking.mjs](scripts/freeze-resilience-ranking.mjs)
- [scripts/lib/resilience-formula.mjs](scripts/lib/resilience-formula.mjs)
- [scripts/seed-resilience-static.mjs](scripts/seed-resilience-static.mjs)
- [scripts/shared/wgi-indicator-keys.json](scripts/shared/wgi-indicator-keys.json)
- [server/worldmonitor/resilience/v1/_dimension-scorers.ts](server/worldmonitor/resilience/v1/_dimension-scorers.ts)
- [server/worldmonitor/resilience/v1/_indicator-registry.ts](server/worldmonitor/resilience/v1/_indicator-registry.ts)
- [shared/wgi-indicator-keys.json](shared/wgi-indicator-keys.json)
- [tests/backtest-resilience-outcomes.test.mjs](tests/backtest-resilience-outcomes.test.mjs)
- [tests/benchmark-resilience-external.test.mjs](tests/benchmark-resilience-external.test.mjs)
- [tests/fixtures/resilience-cohort-anti-inversion-ranking.json](tests/fixtures/resilience-cohort-anti-inversion-ranking.json)
- [tests/freeze-resilience-ranking-metadata-parity.test.mts](tests/freeze-resilience-ranking-metadata-parity.test.mts)
- [tests/freeze-resilience-ranking-metadata.test.mjs](tests/freeze-resilience-ranking-metadata.test.mjs)
- [tests/helpers/resilience-fixtures.mts](tests/helpers/resilience-fixtures.mts)
- [tests/helpers/resilience-matched-pairs.mts](tests/helpers/resilience-matched-pairs.mts)
- [tests/helpers/resilience-release-fixtures.mts](tests/helpers/resilience-release-fixtures.mts)
- [tests/helpers/resilience-scorer-doc-parity-specs.mts](tests/helpers/resilience-scorer-doc-parity-specs.mts)
- [tests/resilience-cohort-anti-inversion.test.mts](tests/resilience-cohort-anti-inversion.test.mts)
- [tests/resilience-confidence-averaging.test.mts](tests/resilience-confidence-averaging.test.mts)
- [tests/resilience-dimension-monotonicity.test.mts](tests/resilience-dimension-monotonicity.test.mts)
- [tests/resilience-dimension-scorers.test.mts](tests/resilience-dimension-scorers.test.mts)
- [tests/resilience-doc-parity.test.mts](tests/resilience-doc-parity.test.mts)
- [tests/resilience-energy-v2.test.mts](tests/resilience-energy-v2.test.mts)
- [tests/resilience-indicator-extraction-plan.test.mjs](tests/resilience-indicator-extraction-plan.test.mjs)
- [tests/resilience-indicator-registry.test.mts](tests/resilience-indicator-registry.test.mts)
- [tests/resilience-methodology-lint.test.mts](tests/resilience-methodology-lint.test.mts)
- [tests/resilience-pillar-combine-activation.test.mts](tests/resilience-pillar-combine-activation.test.mts)
- [tests/resilience-ranking-snapshot.test.mts](tests/resilience-ranking-snapshot.test.mts)
- [tests/resilience-release-gate.test.mts](tests/resilience-release-gate.test.mts)
- [tests/resilience-retired-dimensions-parity.test.mts](tests/resilience-retired-dimensions-parity.test.mts)
- [tests/resilience-scorers.test.mts](tests/resilience-scorers.test.mts)
- [tests/resilience-static-seed.test.mjs](tests/resilience-static-seed.test.mjs)
- [tests/resilience-validation-artifacts-schema.test.mts](tests/resilience-validation-artifacts-schema.test.mts)

</details>



The Country Resilience Index (CRI) Scoring Engine is a real-time analytical framework that calculates resilience scores for 196 countries. It utilizes a hierarchical model consisting of 6 domains and 20 active dimensions, refreshed every 6 hours [docs/methodology/country-resilience-index.mdx:3-6](). The engine is designed to prioritize functional shock-absorption mechanisms over simple wealth proxies [docs/methodology/country-resilience-index.mdx:17-23]().

## Implementation Overview

The scoring logic is centralized in the `worldmonitor/resilience/v1` directory. The engine transforms raw indicators from static and real-time seeds into normalized 0-100 scores.

### Data Flow & Scoring Pipeline

The pipeline moves from raw data ingestion to dimension scoring, which are then aggregated into pillars and an overall index.

Title: CRI Scoring Pipeline Data Flow
```mermaid
graph TD
    subgraph "Data Sources"
        A1["World Bank / IMF / WHO"]
        A2["BIS / WTO / IEA"]
        A3["Real-time Feeds (Cyber/Conflict)"]
    end

    subgraph "Seeding Layer (scripts/)"
        B1["seed-resilience-static.mjs"]
        B2["seed-resilience-scores.mjs"]
    end

    subgraph "Scoring Engine (server/)"
        C1["scoreAllDimensions"]
        C2["weightedBlend"]
        C3["Dimension Scorers (e.g., scoreEnergy)"]
    end

    subgraph "Aggregation"
        D1["Pillar Combined Formula"]
        D2["Non-Compensatory Penalty"]
    end

    A1 & A2 & A3 --> B1 & B2
    B1 & B2 --> C1
    C1 --> C3
    C3 --> C2
    C2 --> D1
    D1 --> D2
    D2 --> E["overall_score (0-100)"]
```
Sources: `[server/worldmonitor/resilience/v1/_dimension-scorers.ts:50-65]()`, `[scripts/seed-resilience-static.mjs:28-52]()`, `[docs/methodology/country-resilience-index.mdx:8-15]()`

## Dimension Scorers & `weightedBlend`

Each of the 20 dimensions (e.g., `macroFiscal`, `energy`, `cyberDigital`) is calculated by a dedicated scorer function. These functions utilize `weightedBlend` to aggregate multiple sub-indicators into a single dimension score [server/worldmonitor/resilience/v1/_dimension-scorers.ts:16-41]().

### `weightedBlend` Logic
The `weightedBlend` function (internal to `_dimension-scorers.ts`) handles:
1.  **Normalization**: Aligning different indicator scales.
2.  **Coverage Calculation**: Determining how much of the score is based on observed data vs. imputed values [server/worldmonitor/resilience/v1/_dimension-scorers.ts:50-58]().
3.  **Weight Attenuation**: Using `nominalWeight` to prevent sparse data from artificially inflating coverage reports [server/worldmonitor/resilience/v1/_dimension-scorers.ts:83-90]().

### Imputation Taxonomy
When data is missing, the engine applies a four-class imputation taxonomy defined in `ImputationClass` [server/worldmonitor/resilience/v1/_dimension-scorers.ts:127-131]():
*   `stable-absence`: High-certainty positive signal (e.g., no conflict events reported by UCDP) [server/worldmonitor/resilience/v1/_dimension-scorers.ts:145]().
*   `unmonitored`: Low-certainty conservative penalty for curated lists (e.g., country not in BIS 64-economy set) [server/worldmonitor/resilience/v1/_dimension-scorers.ts:148]().
*   `source-failure`: Transient upstream API unavailability [server/worldmonitor/resilience/v1/_dimension-scorers.ts:130]().
*   `not-applicable`: Dimension is structurally irrelevant (e.g., landlocked country and maritime risk) [server/worldmonitor/resilience/v1/_dimension-scorers.ts:131]().

Sources: `[server/worldmonitor/resilience/v1/_dimension-scorers.ts:97-149]()`, `[tests/resilience-scorers.test.mts:48-63]()`

## Indicator Registry

The `INDICATOR_REGISTRY` serves as the single source of truth for all sub-indicators. Each `IndicatorSpec` defines the metadata required for scoring and auditing [server/worldmonitor/resilience/v1/_indicator-registry.ts:77]().

| Field | Purpose |
| :--- | :--- |
| `goalposts` | Defines `worst` and `best` values for linear normalization [server/worldmonitor/resilience/v1/_indicator-registry.ts:38](). |
| `direction` | `higherBetter` or `lowerBetter` [server/worldmonitor/resilience/v1/_indicator-registry.ts:37](). |
| `tier` | `core` (affects overall score), `enrichment`, or `experimental` [server/worldmonitor/resilience/v1/_indicator-registry.ts:52](). |
| `comprehensive` | Boolean flag indicating if the source covers all UN members [server/worldmonitor/resilience/v1/_indicator-registry.ts:68](). |

Sources: `[server/worldmonitor/resilience/v1/_indicator-registry.ts:33-69]()`, `[docs/methodology/indicator-sources.yaml:33-110]()`

## Pillar-Combined Scoring Formula

The `overall_score` uses a non-compensatory formula (schema version 2.0). This approach penalizes countries with extreme weaknesses in a single pillar, even if other pillars are strong [docs/methodology/country-resilience-index.mdx:10-15]().

### The 3 Pillars
Dimensions are grouped into three pillars [docs/methodology/country-resilience-index.mdx:10]():
1.  **Structural Readiness**: Long-term capacity (e.g., Infrastructure, Governance).
2.  **Live Shock Exposure**: Real-time stress (e.g., Cyber threats, Conflict).
3.  **Recovery Capacity**: Financial and resource buffers (e.g., Fiscal Space, Food/Water).

Title: Natural Language to Code Entity Mapping (Scoring)
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["Shock Absorption"]
        NL2["Missing Data"]
        NL3["Extreme Weakness"]
    end

    subgraph "Code Entities (server/worldmonitor/resilience/v1/)"
        CE1["scoreAllDimensions()"]
        CE2["ImputationClass"]
        CE3["PILLAR_WEIGHTS"]
        CE4["weightedBlend()"]
    end

    NL1 -- "Implemented by" --> CE1
    NL2 -- "Classified by" --> CE2
    NL3 -- "Penalized via" --> CE3
    CE1 -- "Uses" --> CE4
```
Sources: `[docs/methodology/country-resilience-index.mdx:8-15]()`, `[server/worldmonitor/resilience/v1/_pillar-membership.ts:52-55]()`, `[server/worldmonitor/resilience/v1/_dimension-scorers.ts:127-131]()`

## Construct Repair Mechanics

The engine includes "repair" logic to remove structural biases, such as wealth proxies being mistaken for resilience signals [docs/methodology/country-resilience-index.mdx:27-29]().

### Energy v2 Case Study
The legacy energy scorer penalized fossil fuels even if domestically produced. The **Energy v2 construct** replaced this with [docs/methodology/country-resilience-index.mdx:31-33]():
*   `importedFossilDependence`: Penalizes import reliance, not the fuel type itself.
*   `lowCarbonGenerationShare`: Credits nuclear and renewables equally as "firm" low-carbon power.
*   `powerLossesPct`: Measures grid integrity directly.

### Reserve/SWF Split
The `reserveAdequacy` dimension was retired and split into `liquidReserveAdequacy` (immediate cash) and `sovereignFiscalBuffer` (Sovereign Wealth Funds with a liquidity/transparency haircut) [docs/methodology/country-resilience-index.mdx:34]().

Sources: `[docs/methodology/country-resilience-index.mdx:27-40]()`, `[server/worldmonitor/resilience/v1/_dimension-scorers.ts:32-40]()`, `[docs/methodology/energy-v2-flag-flip-runbook.md:12-19]()`

## Validation Framework

The system enforces "doc-parity" and "release-gate" tests to ensure the code behavior matches the published methodology.

*   **`resilience-doc-parity.test.mts`**: Asserts that domain weights and dimension counts in `country-resilience-index.mdx` match the constants in `_dimension-scorers.ts` [tests/resilience-doc-parity.test.mts:1-24]().
*   **`resilience-release-gate.test.mts`**: Enforces that all 20 active dimensions produce numeric scores and maintain minimum coverage for G20 countries before a release is considered stable [tests/resilience-release-gate.test.mts:54-84]().
*   **Monotonicity Tests**: Ensures that increasing a positive indicator (like `hospitalBeds`) always results in a non-decreasing score [tests/resilience-dimension-monotonicity.test.mts:1-10]().

Sources: `[tests/resilience-doc-parity.test.mts:1-24]()`, `[tests/resilience-release-gate.test.mts:54-111]()`, `[tests/resilience-scorers.test.mts:36-46]()`

---

# Page: CRI Data Seeding & Validation

# CRI Data Seeding & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internal/country-resilience-upgrade-plan.md](docs/internal/country-resilience-upgrade-plan.md)
- [docs/internal/upgrading-country-resilience.md](docs/internal/upgrading-country-resilience.md)
- [docs/methodology/country-resilience-index.mdx](docs/methodology/country-resilience-index.mdx)
- [docs/methodology/indicator-sources.yaml](docs/methodology/indicator-sources.yaml)
- [docs/plans/resilience-phase-2-structural-rebuild.md](docs/plans/resilience-phase-2-structural-rebuild.md)
- [scripts/backtest-resilience-outcomes.mjs](scripts/backtest-resilience-outcomes.mjs)
- [scripts/benchmark-resilience-external.mjs](scripts/benchmark-resilience-external.mjs)
- [scripts/compare-resilience-current-vs-proposed.mjs](scripts/compare-resilience-current-vs-proposed.mjs)
- [scripts/lib/brief-embedding.mjs](scripts/lib/brief-embedding.mjs)
- [scripts/lib/story-track-batch-reader.mjs](scripts/lib/story-track-batch-reader.mjs)
- [scripts/seed-resilience-scores.mjs](scripts/seed-resilience-scores.mjs)
- [scripts/seed-resilience-static.mjs](scripts/seed-resilience-static.mjs)
- [scripts/shared/wgi-indicator-keys.json](scripts/shared/wgi-indicator-keys.json)
- [scripts/validate-resilience-backtest.mjs](scripts/validate-resilience-backtest.mjs)
- [scripts/validate-resilience-correlation.mjs](scripts/validate-resilience-correlation.mjs)
- [server/_shared/resilience-freshness.ts](server/_shared/resilience-freshness.ts)
- [server/error-mapper.ts](server/error-mapper.ts)
- [server/worldmonitor/resilience/v1/_dimension-scorers.ts](server/worldmonitor/resilience/v1/_dimension-scorers.ts)
- [server/worldmonitor/resilience/v1/_indicator-registry.ts](server/worldmonitor/resilience/v1/_indicator-registry.ts)
- [server/worldmonitor/resilience/v1/_shared.ts](server/worldmonitor/resilience/v1/_shared.ts)
- [server/worldmonitor/resilience/v1/get-resilience-ranking.ts](server/worldmonitor/resilience/v1/get-resilience-ranking.ts)
- [shared/wgi-indicator-keys.json](shared/wgi-indicator-keys.json)
- [tests/helpers/fake-upstash-redis.mts](tests/helpers/fake-upstash-redis.mts)
- [tests/helpers/resilience-fixtures.mts](tests/helpers/resilience-fixtures.mts)
- [tests/helpers/resilience-release-fixtures.mts](tests/helpers/resilience-release-fixtures.mts)
- [tests/helpers/resilience-scorer-doc-parity-specs.mts](tests/helpers/resilience-scorer-doc-parity-specs.mts)
- [tests/resilience-cache-keys-health-sync.test.mts](tests/resilience-cache-keys-health-sync.test.mts)
- [tests/resilience-confidence-averaging.test.mts](tests/resilience-confidence-averaging.test.mts)
- [tests/resilience-dimension-monotonicity.test.mts](tests/resilience-dimension-monotonicity.test.mts)
- [tests/resilience-dimension-scorers.test.mts](tests/resilience-dimension-scorers.test.mts)
- [tests/resilience-doc-parity.test.mts](tests/resilience-doc-parity.test.mts)
- [tests/resilience-freshness.test.mts](tests/resilience-freshness.test.mts)
- [tests/resilience-handlers.test.mts](tests/resilience-handlers.test.mts)
- [tests/resilience-indicator-extraction-plan.test.mjs](tests/resilience-indicator-extraction-plan.test.mjs)
- [tests/resilience-indicator-registry.test.mts](tests/resilience-indicator-registry.test.mts)
- [tests/resilience-intervals.test.mjs](tests/resilience-intervals.test.mjs)
- [tests/resilience-pillar-aggregation.test.mts](tests/resilience-pillar-aggregation.test.mts)
- [tests/resilience-ranking.test.mts](tests/resilience-ranking.test.mts)
- [tests/resilience-release-gate.test.mts](tests/resilience-release-gate.test.mts)
- [tests/resilience-retired-dimensions-parity.test.mts](tests/resilience-retired-dimensions-parity.test.mts)
- [tests/resilience-scorers.test.mts](tests/resilience-scorers.test.mts)
- [tests/resilience-scores-seed.test.mjs](tests/resilience-scores-seed.test.mjs)
- [tests/resilience-static-seed.test.mjs](tests/resilience-static-seed.test.mjs)
- [tests/seed-health-resilience-intervals.test.mjs](tests/seed-health-resilience-intervals.test.mjs)
- [tests/story-track-batch-reader.test.mjs](tests/story-track-batch-reader.test.mjs)

</details>



The Country Resilience Index (CRI) data infrastructure manages the ingestion, normalization, and validation of geopolitical and economic indicators for 196 countries. The system utilizes a multi-stage seeding pipeline that separates long-run structural data (static) from high-frequency operational stress signals (dynamic), ensuring the 0-100 resilience score remains accurate and defensible.

## Data Seeding Pipeline

The seeding process is split into two primary scripts executed via cron jobs. This separation allows the system to handle slow, multi-source scraping for structural data independently from the fast, compute-heavy scoring and ranking updates.

### 1. Static Data Ingestion (`seed-resilience-static.mjs`)
This script populates the `resilience:static:{ISO2}` keys in Redis. It aggregates data from 11 major datasets, including the World Bank, WHO, and Reporters Without Borders [scripts/seed-resilience-static.mjs:51-52]().

**Key Features:**
*   **Locking Mechanism:** Uses `acquireLockSafely` to prevent concurrent writes to the static index [scripts/seed-resilience-static.mjs:4-11]().
*   **Proxy Rotation:** Implements `httpsProxyFetchRaw` to handle rate-limiting from upstream providers like the World Bank API [scripts/seed-resilience-static.mjs:8-15]().
*   **Version Guarding:** The `RESILIENCE_STATIC_SOURCE_VERSION` (currently `resilience-static-v9`) ensures that logic changes in the seeder trigger a full re-scrape even if a successful seed exists for the current year [scripts/seed-resilience-static.mjs:46-48]().

### 2. Dynamic Scoring & Ranking (`seed-resilience-scores.mjs`)
This script executes the scoring logic for the entire rankable universe. It reads the static data, fetches real-time signals (e.g., cyber threats, energy prices), and computes the final `overall_score`.

**Key Features:**
*   **Formula Tagging:** Every score is tagged with a formula identifier (`pc` for pillar-combined or `d6` for legacy 6-domain). The seeder fetches the `formulaTag` from the live runtime manifest to ensure it generates scores compatible with the active production engine [scripts/seed-resilience-scores.mjs:131-144]().
*   **Cache Warming:** It proactively warms the `resilience:score:v{N}:{ISO2}` keys to ensure zero-latency for client requests [scripts/seed-resilience-scores.mjs:76-77]().
*   **Interval Generation:** Computes `scoreInterval` and `rankStable` metrics using the `computeIntervals` utility to provide users with a "margin of error" visualization [scripts/seed-resilience-scores.mjs:15-17]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "External Sources"
        WB["World Bank API"]
        WHO["WHO GHO API"]
        RSF["RSF Ranking (Scraped)"]
        RT["Real-time Feeds (Cyber/Energy)"]
    end

    subgraph "Seeding Layer"
        Static["seed-resilience-static.mjs"]
        Scores["seed-resilience-scores.mjs"]
    end

    subgraph "Storage (Redis)"
        R_Static["resilience:static:ISO2"]
        R_Score["resilience:score:vN:ISO2"]
        R_Rank["resilience:ranking:vN"]
    end

    WB --> Static
    WHO --> Static
    RSF --> Static
    
    Static --> R_Static
    R_Static --> Scores
    RT --> Scores
    
    Scores --> R_Score
    Scores --> R_Rank
```
*Sources: [scripts/seed-resilience-static.mjs:51-82](), [scripts/seed-resilience-scores.mjs:76-89]()*

## Indicator Registry

The `INDICATOR_REGISTRY` serves as the single source of truth for every metric used in the CRI. It defines the metadata required for normalization, weighting, and imputation.

### Indicator Specification
Each entry in the registry must satisfy the `IndicatorSpec` type, which includes:
*   **Goalposts:** Defines the `worst` and `best` values for linear normalization [server/worldmonitor/resilience/v1/_indicator-registry.ts:38-38]().
*   **Tiering:** Categorized into `core` (affects overall score), `enrichment` (drill-down only), or `experimental` [server/worldmonitor/resilience/v1/_indicator-registry.ts:52-52]().
*   **Comprehensive Flag:** A boolean indicating if the source covers the entire UN-member universe. If `false`, the system defaults to `unmonitored` imputation instead of `stable-absence` [server/worldmonitor/resilience/v1/_indicator-registry.ts:68-68]().

### Imputation Taxonomy
The system uses a four-class taxonomy to handle missing data [server/worldmonitor/resilience/v1/_dimension-scorers.ts:97-127]():
1.  `stable-absence`: Source publishes globally; absence implies the phenomenon is not occurring (e.g., no conflict events).
2.  `unmonitored`: Source is a curated list; absence is ambiguous.
3.  `source-failure`: Upstream API was unavailable.
4.  `not-applicable`: Dimension is structurally irrelevant (e.g., maritime indicators for landlocked countries).

*Sources: [server/worldmonitor/resilience/v1/_indicator-registry.ts:33-69](), [server/worldmonitor/resilience/v1/_dimension-scorers.ts:127-131]()*

## Validation & Quality Gates

To prevent "methodology drift," the codebase includes automated CI gates that ensure documentation and code remain in sync.

### Doc-Parity CI Gates
The `resilience-doc-parity.test.mts` script asserts that the prose in `docs/methodology/country-resilience-index.mdx` matches the actual constants in the code [tests/resilience-doc-parity.test.mts:1-9]().

**Validated Constraints:**
*   **Dimension Count:** Verifies the "6 domains × 20 dimensions" claim against `RESILIENCE_DIMENSION_ORDER` [tests/resilience-doc-parity.test.mts:17-18]().
*   **Domain Weights:** Ensures the weights displayed in documentation tables match the return values of `getResilienceDomainWeight` [tests/resilience-doc-parity.test.mts:19-20]().
*   **Cache Prefixes:** Validates that the cache versions mentioned in the methodology changelog match the `RESILIENCE_SCORE_CACHE_PREFIX` in `_shared.ts` [tests/resilience-doc-parity.test.mts:16-16]().

### Backtest & Benchmark Scripts
The system includes specialized scripts for analytical validation:
*   `backtest-resilience-outcomes.mjs`: Correlates CRI scores with historical outcomes (e.g., food crises or conflict) to validate predictive power.
*   `benchmark-resilience-external.mjs`: Compares CRI rankings against external indices like the Global Peace Index (GPI) or World Bank WGI to identify significant deviations.

*Sources: [tests/resilience-doc-parity.test.mts:32-68](), [scripts/seed-resilience-scores.mjs:15-17]()*

## Implementation Details

### Cache Management
The system uses a strict versioning strategy for Redis keys to prevent serving malformed or stale data during deployment.

| Key Type | Constant | TTL | Purpose |
| :--- | :--- | :--- | :--- |
| **Score Cache** | `RESILIENCE_SCORE_CACHE_PREFIX` | 6 Hours | Stores individual country payloads [server/worldmonitor/resilience/v1/_shared.ts:121-121](). |
| **Ranking Cache** | `RESILIENCE_RANKING_CACHE_KEY` | 12 Hours | Stores the sorted global list [scripts/seed-resilience-scores.mjs:81-81](). |
| **Static Index** | `RESILIENCE_STATIC_INDEX_KEY` | 400 Days | Registry of all countries with static data [scripts/seed-resilience-static.mjs:36-36](). |

### Entity Mapping Diagram

```mermaid
classDiagram
    class INDICATOR_REGISTRY {
        +IndicatorSpec[] entries
        +getIndicatorSourceKeys()
    }
    class IndicatorSpec {
        +string id
        +ResilienceDimensionId dimension
        +IndicatorTier tier
        +boolean comprehensive
        +Goalposts goalposts
    }
    class seed_resilience_static {
        +fetchWorldBankIndicatorRows()
        +RESILIENCE_STATIC_SOURCE_VERSION
    }
    class seed_resilience_scores {
        +computeIntervals()
        +RESILIENCE_SCORE_CACHE_PREFIX
    }
    class doc_parity_test {
        +assertOrdered()
        +SCORER_DOC_PARITY_SPECS
    }

    INDICATOR_REGISTRY *-- IndicatorSpec
    seed_resilience_static ..> INDICATOR_REGISTRY : Uses for mapping
    seed_resilience_scores ..> INDICATOR_REGISTRY : Uses for weights
    doc_parity_test ..> INDICATOR_REGISTRY : Validates against docs
```
*Sources: [server/worldmonitor/resilience/v1/_indicator-registry.ts:77-77](), [scripts/seed-resilience-static.mjs:46-46](), [scripts/seed-resilience-scores.mjs:76-76](), [tests/resilience-doc-parity.test.mts:71-71]()*

---

# Page: Country Deep Dive & Resilience Widget

# Country Deep Dive & Resilience Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/ResilienceService.openapi.json](docs/api/ResilienceService.openapi.json)
- [docs/api/ResilienceService.openapi.yaml](docs/api/ResilienceService.openapi.yaml)
- [proto/worldmonitor/resilience/v1/get_resilience_score.proto](proto/worldmonitor/resilience/v1/get_resilience_score.proto)
- [proto/worldmonitor/resilience/v1/resilience.proto](proto/worldmonitor/resilience/v1/resilience.proto)
- [server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts](server/worldmonitor/supply-chain/v1/_multi-sector-shock.ts)
- [src/app/app-context.ts](src/app/app-context.ts)
- [src/app/country-intel.ts](src/app/country-intel.ts)
- [src/components/CountryBriefPage.ts](src/components/CountryBriefPage.ts)
- [src/components/CountryBriefPanel.ts](src/components/CountryBriefPanel.ts)
- [src/components/CountryDeepDivePanel.ts](src/components/CountryDeepDivePanel.ts)
- [src/components/ResilienceWidget.ts](src/components/ResilienceWidget.ts)
- [src/components/resilience-widget-utils.ts](src/components/resilience-widget-utils.ts)
- [src/generated/client/worldmonitor/resilience/v1/service_client.ts](src/generated/client/worldmonitor/resilience/v1/service_client.ts)
- [src/generated/server/worldmonitor/resilience/v1/service_server.ts](src/generated/server/worldmonitor/resilience/v1/service_server.ts)
- [src/services/country-instability.ts](src/services/country-instability.ts)
- [src/styles/country-deep-dive.css](src/styles/country-deep-dive.css)
- [src/utils/supplier-route-risk.ts](src/utils/supplier-route-risk.ts)
- [tests/country-evidence-bundle-export.test.mts](tests/country-evidence-bundle-export.test.mts)
- [tests/helpers/country-deep-dive-panel-harness.mjs](tests/helpers/country-deep-dive-panel-harness.mjs)
- [tests/multi-sector-cost-shock.test.mjs](tests/multi-sector-cost-shock.test.mjs)
- [tests/resilience-country-brief.test.mjs](tests/resilience-country-brief.test.mjs)
- [tests/resilience-widget.test.mts](tests/resilience-widget.test.mts)
- [tests/supplier-route-risk.test.mjs](tests/supplier-route-risk.test.mjs)

</details>



The Country Deep Dive system provides a comprehensive intelligence interface for individual nations, aggregating real-time conflict data, economic indicators, and supply chain vulnerabilities. It is anchored by the `CountryDeepDivePanel`, which integrates the `ResilienceWidget` to visualize the Country Resilience Index (CRI) alongside the Country Instability Index (CII).

## CountryDeepDivePanel

The `CountryDeepDivePanel` is the primary UI component for national intelligence. It implements the `CountryBriefPanel` interface and is managed by the `CountryIntelManager` [src/components/CountryDeepDivePanel.ts:101-101](). It supports two view states: a standard sidebar mode and a maximized "Atlas" mode for high-density analysis [src/components/CountryDeepDivePanel.ts:113-113]().

### Data Integration & Flow

The panel aggregates data from over a dozen services to build a unified country profile.

| Data Category | Source / Service | Purpose |
| :--- | :--- | :--- |
| **Instability (CII)** | `country-instability.ts` | Real-time conflict, protest, and security scores [src/app/country-intel.ts:30-31](). |
| **Resilience (CRI)** | `ResilienceWidget.ts` | Structural 6-domain resilience scoring [src/components/CountryDeepDivePanel.ts:139-139](). |
| **Supply Chain** | `supply-chain.ts` | Multi-sector cost shock and chokepoint exposure [src/components/CountryDeepDivePanel.ts:46-47](). |
| **Infrastructure** | `related-assets.ts` | Pipelines, cables, and military bases [src/components/CountryDeepDivePanel.ts:6-6](). |
| **Economic** | `imf-country-data.ts` | IMF and BIS macroeconomic indicators [src/app/country-intel.ts:64-65](). |

### Logic & Implementation Diagram

The following diagram illustrates how the `CountryDeepDivePanel` coordinates multiple services to render the deep-dive view.

```mermaid
graph TD
    subgraph "UI Layer"
        CDDP["CountryDeepDivePanel"]
        RW["ResilienceWidget"]
    end

    subgraph "Manager Layer"
        CIM["CountryIntelManager"]
    end

    subgraph "Service Layer"
        CII["country-instability.ts"]
        SCS["supply-chain.ts"]
        RA["related-assets.ts"]
        RS["resilience.ts"]
    end

    CIM -- "openCountryBriefByCode()" --> CDDP
    CDDP -- "new" --> RW
    CDDP -- "fetchMultiSectorCostShock()" --> SCS
    CDDP -- "getCountryInfrastructure()" --> RA
    RW -- "getResilienceScore()" --> RS
    CIM -- "getCountryData()" --> CII
```
Sources: [src/components/CountryDeepDivePanel.ts:101-140](), [src/app/country-intel.ts:126-135](), [src/components/ResilienceWidget.ts:114-114]()

## Resilience Widget

The `ResilienceWidget` is a specialized component that visualizes the 6-domain/20-dimension Country Resilience Index (CRI) [src/components/ResilienceWidget.ts:45-45](). It is dynamically loaded into the `CountryDeepDivePanel` to minimize the initial bundle size [tests/resilience-widget.test.mts:50-60]().

### Core Features
*   **Domain Scoring:** Displays scores for Economic, Infrastructure, Energy, Social-Governance, Health-Food, and Recovery [src/components/resilience-widget-utils.ts:81-135]().
*   **Imputation Tracking:** Indicates when data is imputed via a four-class taxonomy: `stable-absence`, `unmonitored`, `source-failure`, or `not-applicable` [docs/api/ResilienceService.openapi.json:1-1]().
*   **Staleness Monitoring:** Tracks the "freshness" of constituent signals (fresh, aging, or stale) and adjusts confidence scores accordingly [src/components/resilience-widget-utils.ts:46-51]().
*   **Premium Gating:** Non-Pro users see a blurred `LOCKED_PREVIEW` with a call-to-action to upgrade [src/components/ResilienceWidget.ts:196-204]().

### Data Schema (CRI)
The widget consumes the `GetResilienceScoreResponse` protobuf-generated interface:
*   `overallScore`: The final weighted blend [src/generated/server/worldmonitor/resilience/v1/service_server.ts:10-10]().
*   `baselineScore`: The structural resilience without current stressors [src/generated/server/worldmonitor/resilience/v1/service_server.ts:17-17]().
*   `stressScore`: The current real-time resilience level [src/generated/server/worldmonitor/resilience/v1/service_server.ts:18-18]().
*   `imputationShare`: Percentage of the score derived from imputed data [src/generated/server/worldmonitor/resilience/v1/service_server.ts:16-16]().

Sources: [src/components/ResilienceWidget.ts:45-72](), [src/components/resilience-widget-utils.ts:21-51](), [src/generated/server/worldmonitor/resilience/v1/service_server.ts:8-25]()

## Comparison View: CRI vs. CII

A key analytical feature of the Deep Dive is the comparison between **Resilience (CRI)** and **Instability (CII)**.

| Index | Type | Focus | Key Logic File |
| :--- | :--- | :--- | :--- |
| **CII** | Real-time | Kinetic events, protests, and cyber threats | `src/services/country-instability.ts` |
| **CRI** | Structural | Economic buffers, infrastructure redundancy, and governance | `src/services/resilience.ts` |

The `CountryDeepDivePanel` visualizes this relationship to identify "brittle" countries (low resilience, high instability) versus "robust" countries (high resilience, high instability) [src/components/CountryDeepDivePanel.ts:54-54]().

### Code Entity Association

```mermaid
graph LR
    subgraph "Instability Space (CII)"
        CII_S["country-instability.ts"]
        CII_Data["CountryScore Interface"]
        CII_Calc["getCountryData()"]
    end

    subgraph "Resilience Space (CRI)"
        CRI_W["ResilienceWidget.ts"]
        CRI_Data["ResilienceScoreResponse"]
        CRI_Calc["getResilienceScore()"]
    end

    CDDP_UI["CountryDeepDivePanel.ts"]
    
    CDDP_UI -- "Displays" --> CII_Data
    CDDP_UI -- "Mounts" --> CRI_W
    CII_S -- "Provides" --> CII_Data
    CRI_W -- "Fetches" --> CRI_Data
```
Sources: [src/services/country-instability.ts:17-27](), [src/components/ResilienceWidget.ts:45-50](), [src/app/country-intel.ts:30-31]()

## Multi-Sector Cost Shock Analysis

The Deep Dive integrates a supply chain simulation engine via `fetchMultiSectorCostShock` [src/components/CountryDeepDivePanel.ts:47-47]().

1.  **Input:** The user selects a specific HS2 sector (e.g., Energy, Electronics) within the panel [src/components/CountryDeepDivePanel.ts:145-145]().
2.  **Processing:** The `supply-chain.ts` service calculates the impact of route disruptions (chokepoints) on that country's trade [src/app/country-intel.ts:63-63]().
3.  **Output:** The panel renders `SectorExposureSummary` and `MultiSectorShock` data, highlighting dependency flags such as `SINGLE_SOURCE_CRITICAL` or `COMPOUND_RISK` [src/components/CountryDeepDivePanel.ts:56-61]().

Sources: [src/components/CountryDeepDivePanel.ts:41-47](), [src/app/country-intel.ts:63-63]()

## Country Brief Integration

The `CountryIntelManager` orchestrates the "Country Brief" experience, which is an AI-augmented summary of the deep-dive data [src/app/country-intel.ts:105-105]().

*   **Trigger:** When a user selects a country on the map, `openCountryBriefByCode` is called [src/app/country-intel.ts:134-134]().
*   **Entitlement Check:** The manager uses `hasPremiumAccess` to determine if PRO sections (national debt, sanctions, detailed trade) should be fetched [src/app/country-intel.ts:146-148]().
*   **Export:** Users can export the entire intelligence bundle as Markdown, JSON, or CSV via `exportCountryEvidenceMarkdown` [src/components/CountryDeepDivePanel.ts:52-52]().

Sources: [src/app/country-intel.ts:105-151](), [src/components/CountryDeepDivePanel.ts:52-53]()

---

# Page: Glossary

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