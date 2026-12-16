<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Binance, Bybit, OKX & Bitget · fetched 2026-11-19 -->

# Binance, Bybit, OKX & Bitget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/hyperliquid/coins.go](provider/hyperliquid/coins.go)
- [provider/hyperliquid/perp_dex_cache_test.go](provider/hyperliquid/perp_dex_cache_test.go)
- [trader/aster/trader_account.go](trader/aster/trader_account.go)
- [trader/aster/trader_sync.go](trader/aster/trader_sync.go)
- [trader/binance/futures.go](trader/binance/futures.go)
- [trader/binance/futures_account.go](trader/binance/futures_account.go)
- [trader/binance/order_sync.go](trader/binance/order_sync.go)
- [trader/bitget/order_sync.go](trader/bitget/order_sync.go)
- [trader/bitget/trader_account.go](trader/bitget/trader_account.go)
- [trader/bybit/order_sync.go](trader/bybit/order_sync.go)
- [trader/bybit/trader.go](trader/bybit/trader.go)
- [trader/bybit/trader_account.go](trader/bybit/trader_account.go)
- [trader/gate/order_sync.go](trader/gate/order_sync.go)
- [trader/gate/trader.go](trader/gate/trader.go)
- [trader/kucoin/order_sync.go](trader/kucoin/order_sync.go)
- [trader/lighter/account.go](trader/lighter/account.go)
- [trader/lighter/order_sync.go](trader/lighter/order_sync.go)
- [trader/okx/order_sync.go](trader/okx/order_sync.go)
- [trader/okx/trader_account.go](trader/okx/trader_account.go)
- [trader/okx/trader_margin_mode_test.go](trader/okx/trader_margin_mode_test.go)
- [trader/okx/trader_orders.go](trader/okx/trader_orders.go)

</details>



## Purpose and Scope

This page documents the centralized exchange (CEX) integrations in NOFX for Binance Futures, Bybit V5, OKX V5, and Bitget V2. It covers venue-specific authentication flows, margin mode configuration (cross vs. isolated), order types, contract size normalizations, and incremental trade synchronization logic feeding the local [store.PositionBuilder]() pipeline.

For the general exchange abstraction layer, see [Exchange Interface & Abstraction](). For decentralized or other venue implementations, see [Hyperliquid Integration]() and [Aster, Lighter, Gate, KuCoin & Indodax]().

---

## Architecture Overview & Unified CEX Abstraction

All four centralized exchange implementations fulfill the core `types.Trader` interface, translating standard order intents and balance queries into the respective REST/WebSocket signatures and payload schemas required by each exchange.

**CEX Integration Topology & Code Entities**

```mermaid
graph TB
    subgraph "NOFX Core Trading Engine"
        AutoTrader["AutoTrader Run Loop"]
        PosBuilder["store.PositionBuilder"]
    end

    subgraph "Trader Interface [types.Trader]"
        FT["binance.FuturesTrader"]
        BT["bybit.BybitTrader"]
        OT["okx.OKXTrader"]
        BgT["bitget.BitgetTrader"]
    end

    subgraph "Exchange APIs"
        BinanceAPI["Binance Futures REST/WS"]
        BybitAPI["Bybit V5 REST/WS"]
        OKXAPI["OKX V5 REST/WS"]
        BitgetAPI["Bitget V2 REST/WS"]
    end

    AutoTrader --> FT & BT & OT & BgT
    FT --> BinanceAPI
    BT --> BybitAPI
    OT --> OKXAPI
    BgT --> BitgetAPI

    FT & BT & OT & BgT --> PosBuilder
```

**CEX Comparison Matrix**

| Venue | SDK / Client Model | Position Mode | Margin Mode Handling | Order Sync Mechanism |
|---|---|---|---|---|
| **Binance** | `github.com/adshao/go-binance/v2/futures` | Dual-side (Hedge) enforced [trader/binance/futures.go:83-90]() | Per-account/request leverage and margin mode | Multi-method (Commission, PnL, Positions, `fromId`) [trader/binance/order_sync.go:25-114]() |
| **Bybit** | Direct HMAC-SHA256 HTTP API (`api.bybit.com/v5`) | Hedge/One-way | Configured per request / account settings | `/v5/execution/list` pagination [trader/bybit/order_sync.go:39-46]() |
| **OKX** | Direct signed HTTP API (`/api/v5/`) | Dual-side / Net mode | Injected via `tdMode` and `mgnMode` per request [trader/okx/trader_account.go:93-113]() | `/api/v5/trade/fills-history` [trader/okx/order_sync.go:46]() |
| **Bitget** | Direct signed HTTP API (`/api/v2/mix/`) | One-way & Hedge support | Product type `USDT-FUTURES` | `/api/v2/mix/order/fill-history` [trader/bitget/order_sync.go:47]() |

Sources: [trader/binance/futures.go:83-90](), [trader/binance/order_sync.go:25-114](), [trader/bybit/order_sync.go:39-46](), [trader/okx/trader_account.go:93-113](), [trader/okx/order_sync.go:46](), [trader/bitget/order_sync.go:47]()

---

## Binance Futures Integration (`FuturesTrader`)

The Binance integration (`FuturesTrader`) relies on the official go-binance SDK with custom broker tagging and robust time synchronization [trader/binance/futures.go:1-90]().

### Initialization & Server Time Alignment
To prevent HTTP 400 signature errors due to clock drift, `FuturesTrader` queries Binance server time upon instantiation and computes an offset applied to all outgoing signed requests [trader/binance/futures.go:65-90](). Hedge mode is strictly enforced (`setDualSidePosition(true)`) to enable simultaneous long and short holdings [trader/binance/futures.go:83-90]().

Sources: [trader/binance/futures.go:65-90]()

---

## Bybit V5 Integration (`BybitTrader`)

The Bybit V5 integration communicates directly with Bybit's V5 REST API using HMAC-SHA256 signatures with `X-BAPI-*` headers [trader/bybit/order_sync.go:39-74]().

### Execution List & Pagination
Trade and fill history is fetched via `getTradesViaHTTP`, querying `/v5/execution/list` with a `category=linear` parameter [trader/bybit/order_sync.go:43-46](). 

```mermaid
sequenceDiagram
    participant BT as BybitTrader
    participant API as Bybit V5 API (/v5/execution/list)
    participant PB as store.PositionBuilder

    BT->>API: GET /v5/execution/list (category=linear, startTime)
    API-->>BT: JSON Response (retCode=0, list:[...])
    BT->>BT: parseTradesResult() (Extract execPrice, closedSize, closedPnl)
    BT->>PB: ProcessTrade() (Reconcile fills & positions)
```

Bybit identifies closing executions through the `closedSize` field; if `closedSize > 0`, the execution action is classified as `close_long` or `close_short` depending on the fill side [trader/bybit/order_sync.go:133-151]().

Sources: [trader/bybit/order_sync.go:39-173]()

---

## OKX V5 Integration (`OKXTrader`)

OKX V5 unified accounts require special handling for margin modes and contract sizing conversions (`ctVal`) [trader/okx/trader_account.go:90-113](), [trader/okx/trader_orders.go:26-34]().

### Margin Mode & Leverage Injection
OKX V5 unified accounts do not expose a per-symbol mode-switch endpoint that works reliably across all account configurations. Calling the legacy `/api/v5/account/set-isolated-mode` endpoint returns error `51000` (`Parameter isoMode error`) on unified accounts. 

NOFX bypasses this restriction by storing the margin mode locally in `OKXTrader` and injecting it per-request via `mgnMode` on leverage requests (`/api/v5/account/set-leverage`) and via `tdMode` on order placement (`/api/v5/trade/order`) [trader/okx/trader_account.go:90-113](), [trader/okx/trader_orders.go:46-57]().

```mermaid
graph TD
    subgraph "OKXTrader State & Margin Mode"
        SetMode["SetMarginMode(symbol, isCross)"]
        StoreMode["Store isCrossMargin locally"]
        SetLev["SetLeverage() -> mgnMode injected"]
        PlaceOrd["OpenLong/Short() -> tdMode injected"]
    end

    SetMode --> StoreMode
    StoreMode --> SetLev
    StoreMode --> PlaceOrd
```

### Contract Multiplier Conversion
OKX futures (`SWAP`) operate on contract counts rather than direct base asset quantities. `OKXTrader` fetches instrument metadata (`ctVal`) to convert base asset quantities into contract lots (`sz = quantity / ctVal`) [trader/okx/trader_orders.go:26-36]().

Sources: [trader/okx/trader_account.go:90-113](), [trader/okx/order_sync.go:84-93](), [trader/okx/trader_orders.go:26-57]()

---

## Bitget V2 Integration (`BitgetTrader`)

Bitget V2 Futures integration interacts with `/api/v2/mix/` endpoints using `USDT-FUTURES` as the product type [trader/bitget/order_sync.go:33-50]().

### Fill History & Fee Extraction
Fill history extraction parses `fillList` or direct array payloads from `/api/v2/mix/order/fill-history` [trader/bitget/order_sync.go:47-88](). Bitget returns fees inside a nested `feeDetail` array, which `BitgetTrader` extracts and normalizes to positive commission values [trader/bitget/order_sync.go:98-104](). Order actions (`open_long`, `close_long`, etc.) are resolved by analyzing the `tradeSide` attribute (`buy_single`/`sell_single` for one-way mode, or `open`/`close` for hedge mode) [trader/bitget/order_sync.go:106-133]().

Sources: [trader/bitget/order_sync.go:33-153]()

---

## Order Synchronization & Consistency Logic Across CEXs

All four CEX integration modules implement background synchronization loops (`syncloop.Run`) that periodically call their respective `SyncOrdersFrom*` methods [trader/binance/order_sync.go](), [trader/bybit/order_sync.go](), [trader/okx/order_sync.go](), [trader/lighter/order_sync.go:149-159]().

### Unified Sync Pipeline

```mermaid
graph TD
    subgraph "Sync Loop [syncloop.Run]"
        Timer["Ticker Interval (e.g., 10s-60s)"]
    end

    subgraph "Venue Fetchers"
        B_Sync["SyncOrdersFromBinance"]
        By_Sync["SyncOrdersFromBybit"]
        O_Sync["SyncOrdersFromOKX"]
        Bg_Sync["SyncOrdersFromBitget"]
    end

    subgraph "Persistence Layer"
        GetOrder["orderStore.GetOrderByExchangeID()"]
        CreateOrd["orderStore.CreateOrder()"]
        CreateFill["orderStore.CreateFill()"]
        PosBuilder["store.PositionBuilder.ProcessTrade()"]
    end

    Timer --> B_Sync & By_Sync & O_Sync & Bg_Sync
    B_Sync & By_Sync & O_Sync & Bg_Sync --> GetOrder
    GetOrder -->|New Trade| CreateOrd --> CreateFill --> PosBuilder
```

1. **Deduplication**: Each trade is checked against local storage using `orderStore.GetOrderByExchangeID(exchangeID, tradeID)` to prevent duplicate entries [trader/bitget/order_sync.go:190-193]().
2. **Persistence**: New orders and fills are committed to the `store` database tables (`trader_orders`, `trader_fills`) [trader/lighter/order_sync.go:98-123]().
3. **Position Reconstruction**: `store.NewPositionBuilder` processes each chronological trade to maintain exact FIFO position states, cost bases, and realized PnL calculations locally across restarts [trader/lighter/order_sync.go:127-137]().

Sources: [trader/binance/order_sync.go:171-186](), [trader/bybit/order_sync.go:202-215](), [trader/okx/order_sync.go:176-190](), [trader/bitget/order_sync.go:182-194](), [trader/lighter/order_sync.go:149-159]()

---

