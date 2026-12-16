<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 14 User Features & Interactions · fetched 2026-11-19 -->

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

