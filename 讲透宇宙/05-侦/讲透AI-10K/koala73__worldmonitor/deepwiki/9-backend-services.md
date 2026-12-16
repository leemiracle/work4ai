<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 9 Backend Services · fetched 2026-11-19 -->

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

