<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 4 Map System · fetched 2026-11-19 -->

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

