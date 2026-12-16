<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 6 Data Layer · fetched 2026-11-19 -->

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

