<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 16 Consumer Prices & Economic Microservices · fetched 2026-11-19 -->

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

