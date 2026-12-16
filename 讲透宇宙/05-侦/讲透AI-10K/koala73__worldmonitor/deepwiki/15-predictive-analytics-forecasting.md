<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 15 Predictive Analytics & Forecasting · fetched 2026-11-19 -->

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

