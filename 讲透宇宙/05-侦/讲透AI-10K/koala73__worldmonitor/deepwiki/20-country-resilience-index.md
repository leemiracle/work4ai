<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 20 Country Resilience Index · fetched 2026-11-19 -->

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

