<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 2 Architecture · fetched 2026-11-19 -->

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

