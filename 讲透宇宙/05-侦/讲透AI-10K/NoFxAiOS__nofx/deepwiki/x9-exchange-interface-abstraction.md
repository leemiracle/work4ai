<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Exchange Interface & Abstraction · fetched 2026-11-19 -->

# Exchange Interface & Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [provider/hyperliquid/coins.go](provider/hyperliquid/coins.go)
- [provider/hyperliquid/perp_dex_cache_test.go](provider/hyperliquid/perp_dex_cache_test.go)
- [trader/aster/trader_sync.go](trader/aster/trader_sync.go)
- [trader/binance/order_sync.go](trader/binance/order_sync.go)
- [trader/bitget/order_sync.go](trader/bitget/order_sync.go)
- [trader/bybit/order_sync.go](trader/bybit/order_sync.go)
- [trader/gate/order_sync.go](trader/gate/order_sync.go)
- [trader/interface.go](trader/interface.go)
- [trader/kucoin/order_sync.go](trader/kucoin/order_sync.go)
- [trader/lighter/order_sync.go](trader/lighter/order_sync.go)
- [trader/okx/order_sync.go](trader/okx/order_sync.go)
- [trader/syncloop/syncloop.go](trader/syncloop/syncloop.go)

</details>



## Purpose & Scope

This page documents the exchange integration layer that provides a unified interface for interacting with multiple centralized and decentralized cryptocurrency venues. The core abstraction centers around the `Trader` interface (`[trader/interface.go:13]()`), which normalizes perpetual futures trading operations, account management, leverage control, and market data retrieval across heterogeneous APIs. 

Additionally, this layer coordinates state synchronization between venues and the local database via background sync loops (`[trader/syncloop/syncloop.go:20-48]()`) and position tracking modules, ensuring AI decision engines operate on real-time, verified balances and order fills.

---

## Interface Architecture & Abstraction

The exchange abstraction layer uses the **Adapter Pattern** to provide a consistent contract across diverse venues. Two primary interfaces govern this layer:

- **`Trader` interface**: Re-exported from `types.Trader` (`[trader/interface.go:13]`), defining core perpetual futures methods (placing orders, setting leverage, fetching balances and positions).
- **`GridTrader` interface**: Extends basic trading capabilities with limit order support and order book access required by grid strategies (`[trader/interface.go:17]()`).

```mermaid
graph TB
    subgraph "Interface Definitions [trader/interface.go]"
        TraderInterface["Trader Interface<br/>types.Trader"]
        GridTraderInterface["GridTrader Interface<br/>GridTrader"]
    end
    
    subgraph "Venue Implementations"
        BinanceTrader["FuturesTrader<br/>[trader/binance/]"]
        OKXTrader["OKXTrader<br/>[trader/okx/]"]
        BybitTrader["BybitTrader<br/>[trader/bybit/]"]
        HyperliquidTrader["HyperliquidTrader<br/>[provider/hyperliquid/]"]
        AsterTrader["AsterTrader<br/>[trader/aster/]"]
    end
    
    subgraph "Adapter Layer [trader/interface.go]"
        GridTraderAdapter["GridTraderAdapter<br/>NewGridTraderAdapter()"]
    end
    
    TraderInterface --> BinanceTrader
    TraderInterface --> OKXTrader
    TraderInterface --> BybitTrader
    TraderInterface --> HyperliquidTrader
    TraderInterface --> AsterTrader
    
    GridTraderInterface --> BinanceTrader
    GridTraderInterface --> HyperliquidTrader
    
    GridTraderAdapter -.->|"wraps"| TraderInterface
    GridTraderAdapter -->|"implements"| GridTraderInterface
```

**Sources:** [trader/interface.go:10-18](), [trader/interface.go:22-29]()

---

## Order Synchronization & Background Loops

Maintaining data consistency between external exchanges and the local PostgreSQL/SQLite database (`store/`) is handled by venue-specific sync loops.

### Background Sync Loop (`syncloop`)
The `syncloop.Run` function (`[trader/syncloop/syncloop.go:20-48]()`) orchestrates background polling for trade history and fill records. It implements resilience mechanisms:
- **Exponential Backoff**: When a sync function returns an error (such as HTTP 429 rate limiting), the polling interval doubles, capped at `maxBackoff` (`[trader/syncloop/syncloop.go:15]`).
- **Automatic Recovery**: A successful execution resets the wait duration back to the base interval (`[trader/syncloop/syncloop.go:40-42]()`).
- **Graceful Shutdown**: The loop listens on a `stop` channel to immediately terminate when a trader instance halts (`[trader/syncloop/syncloop.go:29-32]()`).

```mermaid
sequenceDiagram
    participant SL as syncloop.Run<br/>[trader/syncloop/syncloop.go]
    participant Sync as SyncOrdersFromExchange<br/>[e.g. SyncOrdersFromBinance]
    participant DB as store.Store<br/>[store/]
    
    Note over SL: Timer triggers every interval
    SL->>Sync: Call syncFn()
    alt Success
        Sync->>DB: ProcessTrade() / CreateOrder()
        Sync-->>SL: nil (success)
        Note over SL: Reset wait to base interval
    else Failure / Rate Limited (429)
        Sync-->>SL: error
        Note over SL: Double wait time (capped at 5m)
    end
    SL->>SL: timer.Reset(wait)
```

**Sources:** [trader/syncloop/syncloop.go:13-48](), [trader/binance/order_sync.go:25-28]()

### Venue-Specific Order Sync Implementations
Each exchange adapter implements dedicated sync logic to normalize fill history into `store.TraderOrder` and `store.TraderFill` records:
- **Binance**: Uses incremental sync based on last known trade ID (`GetMaxTradeIDsByExchange`) combined with commission and realized PnL symbol detection (`[trader/binance/order_sync.go:65-113]()`).
- **Bybit**: Fetches execution lists via V5 HTTP endpoints (`getTradesViaHTTP`), mapping `closedSize` to determine `open_long`/`close_long` order actions (`[trader/bybit/order_sync.go:44-151]()`).
- **Gate, KuCoin, Bitget, OKX, Lighter, Aster**: Implement parallel trade fetchers (`GetTrades`) that filter by timestamps and normalize contract multipliers into base currency quantities (`[trader/gate/order_sync.go:35-148]`, `[trader/kucoin/order_sync.go:31-160]`, `[trader/bitget/order_sync.go:33-152]`, `[trader/okx/order_sync.go:36-146]`, `[trader/lighter/order_sync.go:28-32]`, `[trader/aster/trader_sync.go:28-32]()`).

**Sources:** [trader/binance/order_sync.go:25-154](), [trader/bybit/order_sync.go:38-172](), [trader/gate/order_sync.go:35-148](), [trader/kucoin/order_sync.go:31-160]()

---

## GridTraderAdapter & Limit Order Emulation

For venues lacking native limit order support or individual order cancellation primitives, NOFX provides the `GridTraderAdapter` wrapper (`[trader/interface.go:22-29]()`).

### Limit Order Mapping
`PlaceLimitOrder` translates limit requests into conditional stop/take-profit triggers when necessary (`[trader/interface.go:33-64]()`):
1. **Leverage Configuration**: Explicitly calls `SetLeverage` prior to order placement (`[trader/interface.go:35-40]()`).
2. **Conditional Execution**: 
   - Buy orders below market price use `SetStopLoss` as a conditional trigger (`[trader/interface.go:46-47]()`).
   - Sell orders above market price use `SetTakeProfit` (`[trader/interface.go:48-49]()`).

### Cancellation Safeguards
`CancelOrder` performs a type assertion on the underlying `Trader` (`[trader/interface.go:69-73]()`). If an exchange only supports global cancellation (`CancelAllOrders`), the adapter rejects individual cancellations with an error rather than clearing all active strategy orders (`[trader/interface.go:75-81]()`).

**Sources:** [trader/interface.go:22-82]()

---

## Key Components Reference

| Class / Function | File Path | Role & Description |
| :--- | :--- | :--- |
| `Trader` | `[trader/interface.go:13]()` | Core re-exported interface for perpetual futures account and order operations. |
| `GridTraderAdapter` | `[trader/interface.go:22]()` | Adapts basic `Trader` instances to support `GridTrader` limit order semantics. |
| `syncloop.Run` | `[trader/syncloop/syncloop.go:20]()` | Manages background order/fill synchronization with exponential backoff. |
| `SyncOrdersFromBinance` | `[trader/binance/order_sync.go:25]()` | Incremental trade history synchronizer using trade IDs and income detection. |
| `GetPerpDexCoins` | `[provider/hyperliquid/coins.go:192]()` | Fetches and caches tradable USDC perp assets with stale-fallback support. |

**Sources:** [trader/interface.go:13-22](), [trader/syncloop/syncloop.go:20-24](), [trader/binance/order_sync.go:25-28](), [provider/hyperliquid/coins.go:192-203]()

---

