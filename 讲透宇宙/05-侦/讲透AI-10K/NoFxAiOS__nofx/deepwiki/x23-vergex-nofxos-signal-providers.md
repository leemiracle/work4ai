<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Vergex & NOFXOS Signal Providers · fetched 2026-11-19 -->

# Vergex & NOFXOS Signal Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_vergex.go](api/handler_vergex.go)
- [kernel/engine.go](kernel/engine.go)
- [kernel/engine_directional_test.go](kernel/engine_directional_test.go)
- [mcp/client_test.go](mcp/client_test.go)
- [mcp/payment/claw402_test.go](mcp/payment/claw402_test.go)
- [mcp/request_builder_test.go](mcp/request_builder_test.go)
- [provider/nofxos/ai500_cache.go](provider/nofxos/ai500_cache.go)
- [provider/nofxos/ai500_cache_test.go](provider/nofxos/ai500_cache_test.go)
- [provider/nofxos/claw402.go](provider/nofxos/claw402.go)
- [provider/nofxos/client.go](provider/nofxos/client.go)
- [provider/nofxos/client_resolve.go](provider/nofxos/client_resolve.go)
- [provider/nofxos/oi.go](provider/nofxos/oi.go)
- [provider/vergex/client.go](provider/vergex/client.go)
- [provider/vergex/client_test.go](provider/vergex/client_test.go)
- [store/ai_charge_test.go](store/ai_charge_test.go)
- [web/src/lib/api/data.ts](web/src/lib/api/data.ts)

</details>



## Purpose and Scope
This page documents the integration of external intelligence and market-wide quantitative signal providers within the NOFX trading operating system: the **Vergex** directional board and liquidation heatmap client (`provider/vergex`), the **NOFXOS** data aggregator covering AI500, fund netflow, and open interest rankings (`provider/nofxos`), the **Claw402** x402 payment-gated micro-service router, and the backend HTTP routing surface (`api/handler_vergex`).

Sources: `provider/vergex/client.go`, `provider/nofxos/claw402.go`, `api/handler_vergex.go`

---

## 1. Vergex Direction Board & Heatmap Client (`provider/vergex`)

The `provider/vergex` package implements a specialized client that communicates with Vergex endpoints via the Claw402 gateway, utilizing ECP-256 wallet signatures (`CLAW402_WALLET_KEY`) for pay-per-request authentication (`[provider/vergex/client.go:22-114]()`).

### Core Structs and Constants
* **`Client`**: Manages the base URL, ECSDA private key, HTTP client, and logging hooks (`[provider/vergex/client.go:34-40]()`).
* **`Query`**: Encapsulates request parameters including `MarketType`, `Symbol`, `Chain`, `LiqBand`, and `Category` (`[provider/vergex/client.go:41-47]()`).
* **`DirectionChangeItem`**: Represents normalized leaderboard entities carrying score, bias, and ranking metadata (`[provider/vergex/client.go:58-72]()`).

```mermaid
graph TD
    A["StrategyEngine"] --> B["Client.GetDirectionChangeLeaderboard"]
    B --> C["doGET"]
    C --> D["DirectionLeaderboardPath"]
    A --> E["Client.GetCostLiquidationHeatmap"]
    E --> F["CostLiquidationHeatmapPath"]
```
Sources: `provider/vergex/client.go:22-114`, `kernel/engine.go:109-109`

### Key Methods
* `GetDirectionChangeLeaderboard(ctx context.Context)`: Fetches aggregate multi-asset market direction rankings (`[provider/vergex/client.go:116-122]`).
* `GetDirectionChangeCurrent(ctx context.Context, symbol string)`: Queries real-time directional stability and reversal indicators for a specific trading symbol (`[provider/vergex/client.go:124-130]`).
* `GetCostLiquidationHeatmap(ctx context.Context, q Query)`: Retrieves bucketed address cost bases and liquidation risk distributions (`[provider/vergex/client.go:161-168]`).
* `GetFlowMarkets(ctx context.Context, chain, window string, limit int)`: Fetches net-flow market rankings across specified time windows (`[provider/vergex/client.go:174-186]`).

Sources: `provider/vergex/client.go:116-186`

---

## 2. NOFXOS Signal Providers & Claw402 Resolution (`provider/nofxos`)

The `provider/nofxos` package aggregates high-frequency market intelligence, including market-wide Open Interest (`OI`) rankings, net flow statistics, and AI500 candidate lists (`[provider/nofxos/oi.go:1-50]()`).

### Claw402 Payment Gateway Integration
To consume fee-bearing data services, `Claw402DataClient` wraps HTTP requests with micro-payment headers using an Ethereum private key (`[provider/nofxos/claw402.go:17-54]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["Claw402DataClient.DoRequest"] --> B["mapEndpoint"]
    B --> C["payment.MakeClaw402SignFunc"]
    C --> D["payment.DoX402Request"]
    D --> E["httpClient.Do"]
end
```
Sources: `provider/nofxos/claw402.go:17-113`

### Open Interest & Ranking Data Structures
* **`OIPosition`**: Tracks delta percentage, USDT value changes, and net longs/shorts per asset (`[provider/nofxos/oi.go:11-23]()`).
* **`OIRankingData`**: Combines top-increase and low-decrease rankings over a designated timeframe (`[provider/nofxos/oi.go:41-47]()`).
* **`FormatOIRankingForAI`**: Serializes ranking metrics into structured Markdown payloads for strategy consumption (`[provider/nofxos/oi.go:157-202]()`).

Sources: `provider/nofxos/oi.go:11-202`, `provider/nofxos/claw402.go:17-113`

---

## 3. API Handler Surface (`api/handler_vergex`)

The Gin API router exposes Vergex functionality under authenticated proxy endpoints (`[api/handler_vergex.go:14-112]()`). Every request validates the active user session and resolves their specific Claw402 wallet key (`[api/handler_vergex.go:114-135]()`).

### Endpoint Registry
* `GET /api/vergex/direction-change/leaderboard`: Handled by `handleVergexDirectionChangeLeaderboard` (`[api/handler_vergex.go:14-26]()`).
* `GET /api/vergex/direction-change/current`: Handled by `handleVergexDirectionChangeCurrent` (`[api/handler_vergex.go:28-45]()`).
* `GET /api/vergex/direction-change/history`: Handled by `handleVergexDirectionChangeHistory` (`[api/handler_vergex.go:47-71]()`).
* `GET /api/vergex/cost-liquidation-heatmap`: Handled by `handleVergexCostLiquidationHeatmap` (`[api/handler_vergex.go:73-90]()`).
* `GET /api/vergex/flow-markets`: Handled by `handleVergexFlowMarkets` (`[api/handler_vergex.go:92-112]()`).

Sources: `api/handler_vergex.go:14-135`

---

## 4. Data Flow & Natural Language to Code Entity Mapping

The following diagram bridges natural language provider concepts with concrete Go types and methods across the backend modules.

```mermaid
graph TD
    NL_DirectionBoard["Natural Language: Directional Leaderboard"] --> Entity_Client["vergex.Client"]
    NL_DirectionBoard --> Entity_Handler["api.Server.handleVergexDirectionChangeLeaderboard"]
    
    NL_Heatmap["Natural Language: Liquidation Heatmap"] --> Entity_Heatmap["vergex.Query & GetCostLiquidationHeatmap"]
    
    NL_Netflow["Natural Language: Net-Flow Ranking"] --> Entity_Flow["vergex.Client.GetFlowMarkets"]
    
    NL_OI["Natural Language: Open Interest Top/Low"] --> Entity_OI["nofxos.OIRankingData"]
    
    Entity_Client --> Code_Engine["kernel.StrategyEngine"]
    Entity_OI --> Code_Engine
end
```
Sources: `provider/vergex/client.go:116-186`, `provider/nofxos/oi.go:41-47`, `api/handler_vergex.go:14-112`, `kernel/engine.go:107-112`

---

