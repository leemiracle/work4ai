<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 4 Market Data Pipeline · fetched 2026-11-12 -->

# Market Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-store/src/index.ts](packages/bot-store/src/index.ts)
- [packages/bot-templates/src/templates/test/candle.ts](packages/bot-templates/src/templates/test/candle.ts)
- [packages/bot/src/channels/candles/candles.aggregator.test.ts](packages/bot/src/channels/candles/candles.aggregator.test.ts)
- [packages/bot/src/channels/candles/candles.aggregator.ts](packages/bot/src/channels/candles/candles.aggregator.ts)
- [packages/bot/src/channels/candles/utils.ts](packages/bot/src/channels/candles/utils.ts)
- [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts](packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts)
- [packages/bot/src/market-data/ccxt-candles.provider.ts](packages/bot/src/market-data/ccxt-candles.provider.ts)
- [packages/bot/src/streams/candles.stream.ts](packages/bot/src/streams/candles.stream.ts)
- [packages/bot/src/streams/markets.stream.ts](packages/bot/src/streams/markets.stream.ts)
- [packages/bot/src/streams/orderbook.stream.ts](packages/bot/src/streams/orderbook.stream.ts)
- [packages/bot/src/streams/orders.stream.ts](packages/bot/src/streams/orders.stream.ts)
- [packages/bot/src/streams/ticker.stream.ts](packages/bot/src/streams/ticker.stream.ts)
- [packages/bot/src/streams/trades.stream.ts](packages/bot/src/streams/trades.stream.ts)
- [packages/processing/src/strategy/getWatchers.ts](packages/processing/src/strategy/getWatchers.ts)
- [packages/tools/src/candlesticks/aggregateCandles.ts](packages/tools/src/candlesticks/aggregateCandles.ts)
- [packages/tools/src/mocks/candlesticks.ts](packages/tools/src/mocks/candlesticks.ts)
- [packages/types/src/exchange/market-data/get-candlesticks.ts](packages/types/src/exchange/market-data/get-candlesticks.ts)
- [packages/types/src/market/events.ts](packages/types/src/market/events.ts)

</details>



This page documents the Market Data Pipeline of OpenTrader, which is responsible for acquiring, processing, and distributing market data from cryptocurrency exchanges to trading bots in the system. The pipeline handles real-time data such as candlestick charts, orderbooks, tickers, and public trades.

For information about Exchange Integration, see [Exchange Integration](#3).

## Overview

The Market Data Pipeline is a critical component of OpenTrader that ensures trading bots have access to accurate and timely market data. It follows an event-driven architecture where data flows from exchanges through various processing components before reaching the bots.

```mermaid
flowchart TB
    subgraph "External"
        Exchanges["Cryptocurrency Exchanges"]
    end

    subgraph "Market Data Pipeline"
        direction TB
        Channels["Data Channels"]
        Watchers["Data Watchers"]
        Aggregators["Data Aggregators"]
        Streams["Data Streams"]
        MarketStore["BotStore"]
    end

    subgraph "Consumers"
        TradingBots["Trading Bots"]
    end

    Exchanges --> Channels
    Channels --> Watchers
    Watchers --> Aggregators
    Aggregators --> Streams
    Watchers --> Streams
    Streams --> MarketStore
    MarketStore --> TradingBots
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot-store/src/index.ts:1-141]()

## Architecture

The Market Data Pipeline consists of several interconnected components organized in a hierarchical structure. At the highest level is the `MarketsStream`, which orchestrates the flow of different types of market data.

```mermaid
classDiagram
    class MarketsStream {
        +candlesStream: CandlesStream
        +orderbookStream: OrderbookStream
        +tradesStream: TradesStream
        +tickerStream: TickerStream
        +create()
        +add(bot)
        +clean(bots)
        +destroy()
    }

    class CandlesStream {
        +channels: CandlesChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class OrderbookStream {
        +channels: OrderbookChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class TradesStream {
        +channels: TradesChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class TickerStream {
        +channels: TickerChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class CandlesAggregator {
        +timeframe: BarSize
        +bucketSize: number
        +bucket: ICandlestick[]
        +candlesHistory: ICandlestick[]
        +init(requiredHistory)
        +enable()
        +disable()
        -aggregate()
        -aggregateAndEmit()
        -downloadLastCandle()
        -warmup(requiredHistory)
    }

    MarketsStream "1" --* "1" CandlesStream
    MarketsStream "1" --* "1" OrderbookStream
    MarketsStream "1" --* "1" TradesStream
    MarketsStream "1" --* "1" TickerStream
    CandlesStream "1" --* "n" CandlesChannel
    CandlesChannel "1" --* "n" CandlesWatcher
    CandlesChannel "1" --* "n" CandlesAggregator
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot/src/streams/candles.stream.ts:1-158](), [packages/bot/src/channels/candles/candles.aggregator.ts:1-354]()

## Data Flow

The Market Data Pipeline processes data through multiple layers, starting from the exchange APIs down to the bot trading strategies.

```mermaid
flowchart TD
    Exchange["Exchange API"] -->|"raw data"| Channel["Exchange Channels"]
    
    Channel -->|"symbol-specific data"| Watcher["Data Watchers"]
    Watcher -->|"standardized events"| Stream["Data Streams"]
    
    Watcher -->|"1m candles"| Aggregator["CandlesAggregator"]
    Aggregator -->|"aggregated timeframes"| Stream
    
    Stream -->|"market events"| MarketsStream["MarketsStream"]
    MarketsStream -->|"uniform market events"| BotStore["BotStore"]
    
    BotStore -->|"stored market data"| Bot["Bot Strategy"]
    
    Bot -->|"useMarket, useCandle, etc."| MarketData["MarketData"]
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot-store/src/index.ts:1-141](), [packages/bot-templates/src/templates/test/candle.ts:1-38]()

## Components

### Streams

Streams are the high-level components responsible for managing the flow of market data. Each stream specializes in a particular type of market data.

#### MarketsStream

The `MarketsStream` class is the central hub that aggregates data from all specialized streams and emits standardized market events.

```typescript
// Creates different stream types and manages their lifecycle
MarketsStream {
  candlesStream: CandlesStream;
  orderbookStream: OrderbookStream;
  tradesStream: TradesStream;
  tickerStream: TickerStream;
}
```

Sources: [packages/bot/src/streams/markets.stream.ts:21-38]()

#### CandlesStream

Manages candlestick data for different symbols and timeframes.

```typescript
// Handles candle data across multiple exchanges
CandlesStream {
  private channels: CandlesChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/candles.stream.ts:16-23]()

#### OrderbookStream

Manages orderbook data for different symbols.

```typescript
// Handles orderbook data across multiple exchanges
OrderbookStream {
  private channels: OrderbookChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/orderbook.stream.ts:16-23]()

#### TradesStream

Manages public trade data for different symbols.

```typescript
// Handles trade data across multiple exchanges
TradesStream {
  private channels: TradesChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/trades.stream.ts:17-24]()

#### TickerStream

Manages ticker data for different symbols.

```typescript
// Handles ticker data across multiple exchanges
TickerStream {
  private channels: TickerChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/ticker.stream.ts:16-23]()

#### OrdersStream

Handles order-related events, which is slightly different from the other streams as it deals with user orders rather than public market data.

```typescript
// Monitors order status changes
OrdersStream {
  private channels: OrdersChannel[];
  private initialExchangeAccounts: ExchangeAccountWithCredentials[];
}
```

Sources: [packages/bot/src/streams/orders.stream.ts:20-27]()

### Channels

Channels establish connections to specific exchanges and manage the data watchers for different symbols.

Each channel:
1. Connects to a specific exchange
2. Creates and manages watchers for individual symbols
3. Relays exchange-specific data to the appropriate watchers

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:32-325]()

### Watchers

Watchers are specialized components that monitor specific data types for individual symbols.

#### CandlesWatcher

Watches for candlestick data updates for a specific symbol.

#### OrderbookWatcher

Watches for orderbook changes for a specific symbol.

#### TradesWatcher

Watches for public trades for a specific symbol.

#### TickerWatcher

Watches for ticker updates for a specific symbol.

#### OrderSynchronizerWatcher

Monitors and synchronizes order status changes.

```typescript
// Uses WebSockets to watch for order updates
OrderSynchronizerWsWatcher {
  protocol = "ws";
  async disable();
  protected async watchOrders();
}
```

Sources: [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts:24-117]()

### Aggregators

Aggregators are responsible for processing raw data into more useful forms.

#### CandlesAggregator

The `CandlesAggregator` is a key component that aggregates 1-minute candles into higher timeframes (e.g., 5 minutes, 15 minutes, 1 hour).

```typescript
/**
 * Aggregates 1m candles to higher timeframes.
 *
 * Emits:
 * - candle(lastCandle: `ICandlestick`, candlesHistory: ICandlestick[]): void
 */
CandlesAggregator {
  private exchange: IExchange;
  public timeframe: BarSize;
  private readonly bucketSize: number;
  private bucket: ICandlestick[] = [];
  private candlesHistory: ICandlestick[] = [];
}
```

The aggregator works by:
1. Collecting 1-minute candles in a "bucket"
2. When enough candles are collected (based on the desired timeframe), it aggregates them into a single candle
3. Emits the aggregated candle and adds it to the history
4. Supports features like gap filling for missing candles
5. Provides warmup capabilities to load historical data

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:32-325]()

## Data Types

The Market Data Pipeline handles several types of market data:

### Candlestick Data (OHLCV)

Candlestick data represents price movements over specific time intervals.

```typescript
interface ICandlestick {
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  timestamp: number;
}
```

Sources: [packages/types/src/exchange/market-data/get-candlesticks.ts:19-37]()

### Orderbook Data

Orderbook data represents the current buy and sell orders in the market.

### Ticker Data

Ticker data provides a snapshot of the current market state, including the latest price.

### Trade Data

Trade data represents individual trades that have occurred in the market.

## Event Types

The Market Data Pipeline uses several event types to communicate data changes:

```typescript
// Different types of market events
export type MarketEvent =
  | CandleClosedMarketEvent
  | PublicTradeMarketEvent
  | OrderbookChangeMarketEvent
  | TickerChangeMarketEvent;
```

Sources: [packages/types/src/market/events.ts:30-34]()

## BotStore

The `BotStore` class serves as a central repository for market data, making it available to bots.

```typescript
// Stores market data for bots to consume
BotStore {
  bots: TBotWithExchangeAccount[];
  state: Record<BotId, BotState>;
  processing: Record<BotId, boolean>;
  markets: Record<MarketId, MarketData>;
  
  getMarket(marketId: MarketId): MarketData | undefined;
  updateMarket(data: MarketEvent);
}
```

The BotStore:
1. Stores the latest market data for each symbol and timeframe
2. Provides methods for bots to access this data
3. Updates data when new market events are received

Sources: [packages/bot-store/src/index.ts:26-138]()

## Bot Market Data Consumption

Trading bots consume market data through specialized hooks provided by the bot processor:

```typescript
// Example of a bot consuming market data
export function* testCandle(ctx: TBotContext<any>) {
  // Get exchange instance
  const exchange: IExchange = yield useExchange();
  
  // Get market data including candles, orderbook, etc.
  const market: MarketData = yield useMarket();
  
  // Get just the latest candle
  const candle: MarketData["candle"] = yield useCandle();
}
```

Sources: [packages/bot-templates/src/templates/test/candle.ts:8-34]()

## Adding a New Data Type

To add a new type of market data to the pipeline:

1. Define the data structure in the types package
2. Create a new stream class to manage the data flow
3. Create channel and watcher classes to handle exchange-specific implementations
4. Update the `MarketsStream` to include the new stream
5. Update the `BotStore` to store the new data type
6. Add hooks in the bot processor to allow bots to access the new data

## Performance Considerations

The Market Data Pipeline is designed to be efficient and scalable:

1. Data is only fetched from exchanges when at least one bot is actively using it
2. Unused watchers and channels are automatically cleaned up
3. The aggregation process minimizes memory usage while providing access to historical data
4. WebSockets are used where possible to reduce API load and latency

Sources: [packages/bot/src/streams/candles.stream.ts:84-135](), [packages/bot/src/streams/orderbook.stream.ts:74-109](), [packages/bot/src/streams/ticker.stream.ts:73-108](), [packages/bot/src/streams/trades.stream.ts:68-102]()

## Troubleshooting

Common issues with the Market Data Pipeline include:

1. **Missing candles**: Check if the exchange provides data for the requested timeframe
2. **Delayed data**: Verify WebSocket connections are functioning properly
3. **Inconsistent data**: Some exchanges may not support all data types or may provide them in different formats

The pipeline includes extensive logging to help diagnose issues:

```typescript
// Example of logging in the CandlesAggregator
logger.debug(
  `[${this.symbol}#${this.timeframe}] Pushed ${isFirstCandle ? "first " : ""}candle ${new Date(candle.timestamp).toISOString()}. Bucket length is ${this.bucket.length}/${this.bucketSize}`
);
```

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:119-121]()

---

