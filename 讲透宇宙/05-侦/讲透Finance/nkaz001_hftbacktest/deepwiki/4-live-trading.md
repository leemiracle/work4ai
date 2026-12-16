<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 4 Live Trading · fetched 2026-11-12 -->

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collector/src/binance/mod.rs](collector/src/binance/mod.rs)
- [collector/src/binancefuturescm/mod.rs](collector/src/binancefuturescm/mod.rs)
- [collector/src/binancefuturesum/mod.rs](collector/src/binancefuturesum/mod.rs)
- [collector/src/hyperliquid/http.rs](collector/src/hyperliquid/http.rs)
- [hftbacktest/src/backtest/data/npy/parser.rs](hftbacktest/src/backtest/data/npy/parser.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/ipc/config.rs](hftbacktest/src/live/ipc/config.rs)
- [hftbacktest/src/live/ipc/iceoryx.rs](hftbacktest/src/live/ipc/iceoryx.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)

</details>



This page provides an overview of the live trading system in HftBacktest, which enables strategies developed in backtesting to be deployed for real-time trading on cryptocurrency exchanges. The live trading system maintains the same `Bot` trait interface as backtesting, allowing strategies to run with minimal or no code changes.

For detailed information on specific topics, see:
- IPC communication mechanism: [IPC Communication](#4.2)
- Connector implementation details: [Connector Architecture](#4.3)
- Exchange-specific integrations: [Binance Integration](#4.4), [Bybit Integration](#4.5)
- Order lifecycle in live trading: [Order Management](#4.6)
- Recording live data for backtesting: [Data Collection](#4.7)

---

## Architecture Overview

The live trading system uses a **multi-process architecture** that separates the trading strategy execution from exchange communication. This design provides isolation, fault tolerance, and low-latency inter-process communication.

### Multi-Process Design

```mermaid
graph TB
    subgraph BotProcess["Bot Process (Python or Rust)"]
        Strategy["Trading Strategy<br/>@njit decorated function"]
        LiveBot["LiveBot Instance<br/>hftbacktest/src/live/bot.rs"]
        Instruments["Instrument Collection<br/>Vec&lt;Instrument&lt;MD&gt;&gt;"]
        LocalDepth["Local Market Depth<br/>MD: MarketDepth trait"]
        LocalOrders["Local Order HashMap<br/>HashMap&lt;OrderId, Order&gt;"]
    end
    
    subgraph IPCLayer["IPC Layer (Iceoryx2)"]
        FromBotChannel["FromBot Channel<br/>LiveRequest messages"]
        ToBotChannel["ToBot Channel<br/>LiveEvent messages"]
        ZeroCopy["Zero-copy shared memory<br/>Microsecond latency"]
    end
    
    subgraph ConnectorProcess["Connector Process (Rust)"]
        ReceiveTask["run_receive_task()<br/>connector/src/main.rs:57-115"]
        PublishTask["run_publish_task()<br/>connector/src/main.rs:117-203"]
        ConnectorImpl["Connector Implementation<br/>Binance/Bybit/etc"]
        OrderManager["Order Manager<br/>Validation & Tracking"]
        FusedDepth["FusedHashMapMarketDepth<br/>Multi-stream fusion"]
    end
    
    subgraph Exchange["Exchange API"]
        PublicWS["Public WebSocket<br/>Market Data"]
        PrivateWS["Private WebSocket<br/>Account/Orders"]
        TradeWS["Trade WebSocket<br/>Execution Reports"]
        REST["REST API<br/>Order Submission"]
    end
    
    Strategy --> LiveBot
    LiveBot --> Instruments
    LiveBot --> LocalDepth
    LiveBot --> LocalOrders
    
    LiveBot --> FromBotChannel
    ToBotChannel --> LiveBot
    
    FromBotChannel --> ZeroCopy
    ZeroCopy --> ToBotChannel
    
    ZeroCopy --> ReceiveTask
    PublishTask --> ZeroCopy
    
    ReceiveTask --> OrderManager
    ReceiveTask --> ConnectorImpl
    
    ConnectorImpl --> FusedDepth
    ConnectorImpl --> OrderManager
    FusedDepth --> PublishTask
    OrderManager --> PublishTask
    
    ConnectorImpl --> REST
    PublicWS --> ConnectorImpl
    PrivateWS --> ConnectorImpl
    TradeWS --> ConnectorImpl
```

**Process Separation Benefits:**
- **Isolation**: Strategy logic runs independently from network I/O.
- **Fault Tolerance**: Connector crashes don't terminate the bot process.
- **Performance**: Zero-copy IPC minimizes data transfer overhead.
- **Flexibility**: Multiple bots can connect to the same connector instance.

Sources: [hftbacktest/src/live/bot.rs:192-198](), [hftbacktest/src/live/ipc/iceoryx.rs:210-230](), [hftbacktest/src/live/mod.rs:16-27]()

---

## Key Components

### LiveBot

`LiveBot<CH, MD>` implements the `Bot` trait, providing the same interface as backtesting engines. It manages local state including market depth, orders, and positions, and communicates with the connector process via an IPC channel.

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `LiveBot` | Struct | [hftbacktest/src/live/bot.rs:192-198]() | Main bot instance for live trading |
| `LiveBotBuilder` | Builder | [hftbacktest/src/live/bot.rs:68-168]() | Constructs `LiveBot` with instruments |
| `Instrument<MD>` | Struct | [hftbacktest/src/live/mod.rs:16-58]() | Per-instrument state (depth, orders, symbol) |
| `CH: Channel` | Trait | [hftbacktest/src/live/ipc/mod.rs:21-41]() | IPC channel abstraction |
| `IceoryxChannel` | Implementation | [hftbacktest/src/live/ipc/iceoryx.rs:210-230]() | Iceoryx2 zero-copy implementation |

**Key Methods:**

`LiveBot` implements the `Bot` trait ([hftbacktest/src/types.rs:778-962]()):
- `submit_buy_order()` / `submit_sell_order()` - Place orders [hftbacktest/src/live/bot.rs:483-503]()
- `cancel()` - Cancel existing orders [hftbacktest/src/live/bot.rs:505-520]()
- `depth()` - Access local market depth [hftbacktest/src/live/bot.rs:522-526]()
- `orders()` - Get local order hashmap [hftbacktest/src/live/bot.rs:553-557]()
- `position()` - Get current position [hftbacktest/src/live/bot.rs:538-542]()
- `elapse()` / `wait_next_feed()` - Process events [hftbacktest/src/live/bot.rs:413-481]()

Sources: [hftbacktest/src/live/bot.rs:192-656](), [hftbacktest/src/live/mod.rs:16-58](), [hftbacktest/src/types.rs:778-962]()

### Connector Process

The connector process runs independently and handles all exchange communication. It consists of two main async tasks:

| Task | Function | Responsibility |
|------|----------|----------------|
| Receive Task | `run_receive_task()` | Receives requests from bots via IPC |
| Publish Task | `run_publish_task()` | Publishes market data and order updates to bots |

**Connector Trait:**

The `Connector` trait defines the interface that all exchange implementations must follow:
- `register(&mut self, symbol: String)` - Subscribe to instrument feeds.
- `run(&mut self, tx: UnboundedSender<PublishEvent>)` - Start exchange connections.
- `submit(...)` - Submit new order (non-blocking).
- `cancel(...)` - Cancel order (non-blocking).
- `order_manager()` - Get order manager reference.

### IPC Messages

Communication between bot and connector uses two message types:

#### LiveRequest (Bot → Connector)

Defined at [hftbacktest/src/types.rs:717-727]():
- `Order { symbol, order }` - Submit or cancel order (distinguished by `order.req` field).
- `RegisterInstrument { symbol, tick_size, lot_size }` - Register trading instrument.

#### LiveEvent (Connector → Bot)

Defined at [hftbacktest/src/types.rs:127-145]():

| Variant | Fields | Purpose |
|---------|--------|---------|
| `BatchStart` | - | Marks beginning of batch event processing |
| `BatchEnd` | - | Marks end of batch |
| `Feed` | `symbol`, `event: Event` | Market data update (depth, trade) |
| `Order` | `symbol`, `order: Order` | Order status update |
| `Position` | `symbol`, `qty`, `exch_ts` | Position update |
| `Error` | `LiveError` | Error notification |

Sources: [hftbacktest/src/types.rs:127-145](), [hftbacktest/src/types.rs:717-727]()

---

## Message Flow and Event Processing

### Request Flow: Bot → Exchange

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant LiveBot as "LiveBot::submit_order()"
    participant IPC as "Iceoryx2 Channel"
    participant RecvTask as "Connector::run_receive_task()"
    participant ConnImpl as "Connector Implementation"
    participant REST as "Exchange REST API"
    
    Strategy->>LiveBot: submit_buy_order(asset_no, order_id, price, qty)
    LiveBot->>LiveBot: Create Order struct
    LiveBot->>LiveBot: Insert into local orders HashMap
    LiveBot->>IPC: Send LiveRequest::Order
    IPC->>RecvTask: Receive LiveRequest
    RecvTask->>ConnImpl: connector.submit(symbol, order, tx)
    ConnImpl->>REST: HTTP POST /order (async)
```

**Code Path:**
1. Strategy calls `submit_buy_order()` at [hftbacktest/src/live/bot.rs:483-503]().
2. `LiveBot::submit_order()` internal method at [hftbacktest/src/live/bot.rs:360-410]().
3. Creates `Order` struct and inserts into `instrument.orders` HashMap.
4. Sends `LiveRequest::Order` via `channel.send()` at [hftbacktest/src/live/bot.rs:402-403]().

Sources: [hftbacktest/src/live/bot.rs:360-410](), [hftbacktest/src/live/bot.rs:483-503]()

### Event Flow: Exchange → Bot

```mermaid
sequenceDiagram
    participant Exchange as "Exchange WebSocket"
    participant ConnImpl as "Connector Implementation"
    participant PubTask as "Connector::run_publish_task()"
    participant IPC as "Iceoryx2 Channel"
    participant LiveBot as "LiveBot::elapse_()"
    participant Strategy as "Trading Strategy"
    
    Exchange->>ConnImpl: Market depth update (WebSocket)
    ConnImpl->>PubTask: Send PublishEvent::LiveEvent
    PubTask->>IPC: bot_tx.send(LiveEvent::Feed)
    IPC->>LiveBot: Receive LiveEvent
    LiveBot->>LiveBot: process_event() updates local depth
    LiveBot-->>Strategy: Return from elapse() / wait_next_feed()
```

**Code Path:**
1. `LiveBot::elapse_()` at [hftbacktest/src/live/bot.rs:290-357]() receives from channel.
2. `process_event()` at [hftbacktest/src/live/bot.rs:205-288]() updates local state.
3. If the event is a `Feed` type, it updates the local `MarketDepth` at [hftbacktest/src/live/bot.rs:212-231]().

Sources: [hftbacktest/src/live/bot.rs:205-357](), [hftbacktest/src/live/ipc/iceoryx.rs:194-208]()

---

## Error Handling

The live trading system propagates errors through `LiveEvent::Error` messages containing `LiveError` structs.

### Error Types

Defined at [hftbacktest/src/types.rs:118-124]():
- `ConnectionInterrupted`: WebSocket connection lost.
- `CriticalConnectionError`: Unrecoverable connection error.
- `OrderError`: Order rejected by exchange.
- `Custom(i64)`: Implementation-specific error.

### Error Handler Registration

Register a custom error handler at bot creation ([hftbacktest/src/live/bot.rs:105-113]()):

```rust
let bot = LiveBotBuilder::new()
    .error_handler(|live_error| {
        // Handle error
        Ok(())
    })
    .build()?;
```

Sources: [hftbacktest/src/types.rs:90-124](), [hftbacktest/src/live/bot.rs:105-113]()

---

## Data Collection

HftBacktest provides collector tools to record live market data for future backtesting. These collectors handle WebSocket connections, depth snapshots, and rate-limiting.

| Collector | Source File | Features |
|-----------|-------------|----------|
| Binance | [collector/src/binance/mod.rs:78-99]() | Handles `depthUpdate`, fetches snapshots on gaps |
| Binance Futures (UM/CM) | [collector/src/binancefuturesum/mod.rs:79-100]() | Specific logic for USD-M and COIN-M futures |
| Hyperliquid | [collector/src/hyperliquid/http.rs:93-146]() | Custom JSON ping/pong, automatic reconnection |

Collectors use a `Throttler` to manage exchange rate limits when fetching snapshots [collector/src/binance/mod.rs:88-91]().

Sources: [collector/src/binance/mod.rs:1-100](), [collector/src/hyperliquid/http.rs:1-147]()

---

