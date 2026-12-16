<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 2 Trading Engine · fetched 2026-11-12 -->

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-processor/src/types/bot/bot-template.type.ts](packages/bot-processor/src/types/bot/bot-template.type.ts)
- [packages/bot-templates/src/templates/grid-bot.ts](packages/bot-templates/src/templates/grid-bot.ts)
- [packages/bot-templates/src/templates/grid.ts](packages/bot-templates/src/templates/grid.ts)
- [packages/bot-templates/src/templates/index.ts](packages/bot-templates/src/templates/index.ts)
- [packages/bot-templates/src/templates/rsi.ts](packages/bot-templates/src/templates/rsi.ts)
- [packages/bot-templates/src/templates/test/buySell.ts](packages/bot-templates/src/templates/test/buySell.ts)
- [packages/bot-templates/src/templates/test/debug.ts](packages/bot-templates/src/templates/test/debug.ts)
- [packages/bot-templates/src/templates/test/rsi.ts](packages/bot-templates/src/templates/test/rsi.ts)
- [packages/bot-templates/src/templates/test/state.ts](packages/bot-templates/src/templates/test/state.ts)
- [packages/bot/src/bot.manager.ts](packages/bot/src/bot.manager.ts)
- [packages/bot/src/bot.ts](packages/bot/src/bot.ts)
- [packages/bot/src/platform.ts](packages/bot/src/platform.ts)
- [packages/bot/src/trade.manager.ts](packages/bot/src/trade.manager.ts)
- [packages/bot/src/trade.ts](packages/bot/src/trade.ts)
- [packages/db/src/types/bot-logs/bot-log.schema.ts](packages/db/src/types/bot-logs/bot-log.schema.ts)
- [packages/event-bus/src/index.ts](packages/event-bus/src/index.ts)
- [packages/processing/src/strategy/runPolicy.ts](packages/processing/src/strategy/runPolicy.ts)
- [packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts](packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts)
- [packages/trpc/src/routers/private/bot/get-strategies/handler.ts](packages/trpc/src/routers/private/bot/get-strategies/handler.ts)
- [packages/types/src/strategy-runner/context.ts](packages/types/src/strategy-runner/context.ts)

</details>



The Trading Engine is the core execution system of OpenTrader, responsible for defining, managing and executing trading bots and strategies. This document explains the architecture, components and execution flow of the trading engine, which is the central processing unit that turns trading strategies into actual orders on cryptocurrency exchanges.

For information about Exchange Integration, see [Exchange Integration](#3). For details on the Market Data Pipeline that feeds data to the Trading Engine, see [Market Data Pipeline](#4).

## Overview

The Trading Engine consists of several interconnected components that work together to execute trading strategies based on market data. At its core, the engine uses a generator-based approach for strategy definition, allowing for clear, sequential trading logic while handling asynchronous operations.

```mermaid
flowchart TD
    subgraph "Trading Engine"
        Platform["Platform"] -->|"manages"| BotManager["BotManager"]
        Platform -->|"manages"| TradeManager["TradeManager"]
        Platform -->|"manages"| Markets["MarketsStream"]
        Platform -->|"manages"| Orders["OrdersStream"]
        
        BotManager -->|"creates/manages"| Bot["Bot instances"]
        TradeManager -->|"creates/manages"| Trade["Trade instances"]
        
        Bot -->|"executes"| Strategy["Trading Strategy"]
        Bot -->|"creates"| SmartTrade["Smart Trade"]
        Bot -->|"listens to"| Markets
        Bot -->|"listens to"| Orders
        
        Trade -->|"executes"| SmartTrade
        
        EventBus["Event Bus"] <-->|"events"| Platform
        EventBus <-->|"events"| Bot
        EventBus <-->|"events"| TradeManager
    end
    
    subgraph "External Systems"
        Markets -->|"receives data from"| ExchangeIntegration["Exchange Integration"]
        Orders -->|"receives data from"| ExchangeIntegration
        Trade -->|"places orders via"| ExchangeIntegration
        
        Bot -->|"stores data in"| Database["Database"]
        TradeManager -->|"stores data in"| Database
    end
```

Sources: [packages/bot/src/platform.ts:20-229](), [packages/bot/src/bot.manager.ts:8-79](), [packages/bot/src/bot.ts:28-202](), [packages/bot/src/trade.manager.ts:7-58]()

## Core Components

### Platform

The Platform class serves as the main entry point and orchestrator for the Trading Engine. It initializes and manages all other components, handles loading of custom strategies, and subscribes to system-wide events.

```mermaid
classDiagram
    class Platform {
        -ordersStream: OrdersStream
        -marketStream: MarketsStream
        -botManager: BotManager
        -tradeManager: TradeManager
        +bootstrap()
        +shutdown()
        +stopEnabledBots()
        +cleanOrphanedBots()
        +loadCustomStrategies()
    }
    
    Platform --> BotManager
    Platform --> TradeManager
    Platform --> OrdersStream
    Platform --> MarketsStream
```

Key responsibilities:
- Bootstrapping the entire trading system
- Loading custom trading strategies
- Managing bot lifecycle events 
- Gracefully shutting down the system
- Cleaning up orphaned bots after unexpected shutdowns

Sources: [packages/bot/src/platform.ts:20-229]()

### BotManager

The BotManager is responsible for creating, starting, and stopping bot instances. It maintains a collection of all running bots and orchestrates their lifecycle.

```typescript
export class BotManager {
  bots: Bot[] = [];
  
  async start(id: number) { /* ... */ }
  async stop(id: number) { /* ... */ }
  async stopAll() { /* ... */ }
}
```

Sources: [packages/bot/src/bot.manager.ts:8-79]()

### Bot

The Bot class represents a single trading bot instance. It encapsulates a trading strategy, processes market events, and makes trading decisions.

```mermaid
flowchart TB
    subgraph "Bot Instance"
        BotClass["Bot"] -->|"executes"| Strategy["Strategy"]
        BotClass -->|"manages"| Queue["Event Queue"]
        BotClass -->|"listens to"| MarketEvents["Market Events"]
        BotClass -->|"listens to"| OrderEvents["Order Events"]
        
        Queue -->|"processes"| EventHandler["queueHandler()"]
        EventHandler -->|"runs"| BotProcessor["BotProcessing"]
        
        MarketEvents -->|"triggers"| DecisionMaker["strategyDecisionMaker()"]
        OrderEvents -->|"triggers"| DecisionMaker
        
        DecisionMaker -->|"enqueues events"| Queue
    end
```

Key aspects:
- Loads and executes the appropriate trading strategy
- Processes market events through a queue to prevent race conditions
- Makes decisions on when to execute the strategy based on watchers and run policies
- Emits events during its lifecycle (start, stop, trade creation)

Sources: [packages/bot/src/bot.ts:28-202]()

### TradeManager and Trade

The TradeManager coordinates the creation, execution, and cancellation of trades across the system. The Trade class represents a specific trade being executed on an exchange.

```mermaid
classDiagram
    class TradeManager {
        -trades: Trade[]
        +place(id: number)
        +cancel(id: number)
    }
    
    class Trade {
        -smartTrade: SmartTradeWithOrders
        -exchange: IExchange
        -queue: QueueObject
        +place()
        +cancel()
        +next()
    }
    
    TradeManager "1" --> "*" Trade : manages
    Trade --> SmartTradeExecutor : uses
```

Key responsibilities:
- TradeManager: Maintains a collection of active trades and coordinates their execution
- Trade: Handles the execution logic for a specific trade, including order placement and monitoring

Sources: [packages/bot/src/trade.manager.ts:7-58](), [packages/bot/src/trade.ts:17-128]()

### Event Bus

The Event Bus facilitates communication between components using a publish-subscribe pattern. It enables loose coupling between the Platform, BotManager, Bots, and other system components.

Key events:
- Bot lifecycle events: `startBot`, `onBotStarted`, `stopBot`, `onBotStopped`
- Trade events: `placeTrade`, `onTradeCreated`, `onTradeCompleted`
- Exchange account events: `onExchangeAccountCreated`, `onExchangeAccountUpdated`

Sources: [packages/event-bus/src/index.ts:22-43]()

## Bot Templates and Strategies

### BotTemplate Interface

The BotTemplate interface defines the structure and metadata for trading strategies. It leverages TypeScript's type system to provide a standardized way to define bot behaviors.

```typescript
export interface BotTemplate<T extends IBotConfiguration> {
  (ctx: TBotContext<T>): Generator<unknown, unknown>;
  displayName?: string;
  description?: string;
  requiredHistory?: number | ((botConfig: T) => number | undefined);
  timeframe?: BarSize | null | ((botConfig: T) => BarSize | null | undefined);
  schema: ZodObject<any, any, any>;
  hidden?: boolean;
  watchers?: {
    watchTrades?: WatchCondition<T>;
    watchOrderbook?: WatchCondition<T>;
    watchTicker?: WatchCondition<T>;
    watchCandles?: WatchCondition<T>;
  };
  runPolicy?: {
    onCandleClosed?: boolean | ((botConfig: T) => boolean);
    onPublicTrade?: boolean | ((botConfig: T) => boolean);
    onOrderbookChange?: boolean | ((botConfig: T) => boolean);
    onTickerChange?: boolean | ((botConfig: T) => boolean);
    onOrderFilled?: boolean | ((botConfig: T) => boolean);
    onTradeCompleted?: boolean | ((botConfig: T) => boolean);
  };
}
```

Key components:
- **Main function**: A generator function that defines the strategy logic
- **Metadata**: `displayName`, `description`, and `hidden` properties for UI presentation
- **Schema**: Zod schema defining the configuration parameters
- **Watchers**: Define which market data the strategy needs to watch
- **Run policy**: Define when the strategy should execute based on event types

Sources: [packages/bot-processor/src/types/bot/bot-template.type.ts:6-102]()

### Built-in Strategies

OpenTrader provides several built-in strategies that traders can use and customize:

| Strategy | Description | Key Features |
|----------|-------------|--------------|
| Grid Bot | Places buy and sell orders at predetermined intervals | Capitalizes on market volatility and price fluctuations |
| RSI | Relative Strength Index-based strategy | Buys when RSI is oversold, sells when overbought |
| DCA | Dollar Cost Averaging | Accumulates assets by buying at regular intervals |

Here's an example of the Grid Bot strategy implementation:

```mermaid
flowchart TB
    subgraph "Grid Bot Strategy"
        Grid["grid()"] -->|"wraps"| GridBot["gridBot()"]
        Grid -->|"calculates"| GridLines["calcGridLines()"]
        
        GridBot -->|"uses"| Exchange["useExchange()"]
        GridBot -->|"uses"| SmartTrade["useSmartTrade()"]
        GridBot -->|"cancels trades on stop"| CancelTrade["cancelSmartTrade()"]
        
        GridLines -->|"creates"| BuyOrders["Buy orders at grid levels"]
        GridLines -->|"creates"| SellOrders["Sell orders at grid levels"]
    end
```

Sources: [packages/bot-templates/src/templates/index.ts:1-5](), [packages/bot-templates/src/templates/grid-bot.ts:13-79](), [packages/bot-templates/src/templates/grid.ts:11-49](), [packages/bot-templates/src/templates/rsi.ts:9-129]()

### Strategy Run Policies

Run policies determine when a strategy should execute based on market events. The `shouldRunStrategy` function evaluates whether a given event should trigger strategy execution.

```typescript
// Example run policy from RSI strategy
rsi.runPolicy = {
  onCandleClosed: true
};

// Example run policy from Grid Bot
gridBot.runPolicy = {
  onTradeCompleted: true
};
```

Event types that can trigger strategy execution:
- `onCandleClosed`: When a new candle is formed
- `onPublicTrade`: When a new trade occurs on the market
- `onOrderbookChange`: When the orderbook changes
- `onTickerChange`: When the ticker price updates
- `onOrderFilled`: When an order placed by the bot is filled
- `onTradeCompleted`: When a trade is completed

Sources: [packages/types/src/strategy-runner/context.ts:20-28](), [packages/processing/src/strategy/runPolicy.ts:15-39]()

## Execution Flow

### Bot Lifecycle

The bot lifecycle consists of three main phases: start, process, and stop.

```mermaid
sequenceDiagram
    participant User
    participant Platform
    participant BotManager
    participant Bot
    participant Strategy
    participant TradeManager
    
    User->>Platform: Start Bot
    Platform->>EventBus: emit "startBot"
    EventBus->>BotManager: start(botId)
    BotManager->>Bot: new Bot()
    BotManager->>Bot: start()
    
    Bot->>EventBus: emit "onBeforeBotStarted"
    Bot->>Strategy: process("start")
    Strategy-->>Bot: Pending Trades
    Bot->>EventBus: emit "placeTrade"
    EventBus->>TradeManager: place(tradeId)
    Bot->>Bot: Subscribe to events
    Bot->>EventBus: emit "onBotStarted"
    
    loop While Bot is running
        EventBus->>Bot: Market/Order event
        Bot->>Bot: strategyDecisionMaker()
        Bot->>Bot: Queue event
        Bot->>Strategy: process(event)
        Strategy-->>Bot: Pending Trades
        Bot->>EventBus: emit "placeTrade"
    end
    
    User->>Platform: Stop Bot
    Platform->>EventBus: emit "stopBot"
    EventBus->>BotManager: stop(botId)
    BotManager->>Bot: stop()
    
    Bot->>EventBus: emit "onBeforeBotStopped"
    Bot->>Bot: Unsubscribe from events
    Bot->>Strategy: process("stop")
    Bot->>Bot: Disable bot in database
    Bot->>EventBus: emit "onBotStopped"
```

Sources: [packages/bot/src/bot.ts:145-201](), [packages/bot/src/platform.ts:149-220]()

### Event Processing

Bots process events through a queue system to prevent race conditions and ensure sequential processing. The strategyDecisionMaker function determines which events should trigger strategy execution based on watchers and run policies.

1. Event is received (market event, order event, or trade event)
2. The event is passed to strategyDecisionMaker
3. If the event matches the bot's watchers and run policies, it's added to the queue
4. The queue processor executes the strategy with the event context
5. Any resulting trades are sent to the TradeManager for execution

Sources: [packages/bot/src/bot.ts:78-143]()

### Trade Execution

Trade execution follows these steps:

1. A bot creates a SmartTrade through its strategy
2. The TradeManager places the trade on the exchange
3. The Trade instance monitors market events and order status
4. When conditions are met (e.g., orders filled), the Trade executes the next step
5. When the trade is completed, it emits an onTradeCompleted event

```mermaid
flowchart TB
    subgraph "Trade Execution Flow"
        Bot["Bot"] -->|"creates"| SmartTrade["SmartTrade"]
        Bot -->|"emits"| PlaceTradeEvent["placeTrade event"]
        
        EventBus["Event Bus"] -->|"handles"| PlaceTradeEvent
        EventBus -->|"notifies"| TradeManager["TradeManager"]
        
        TradeManager -->|"creates"| Trade["Trade instance"]
        Trade -->|"places on"| Exchange["Exchange"]
        
        Exchange -->|"order events"| OrdersStream["OrdersStream"]
        OrdersStream -->|"notifies"| Trade
        
        TickerWatcher["TickerWatcher"] -->|"ticker events"| Trade
        
        Trade -->|"processes events via"| Queue["Queue"]
        Queue -->|"executes"| SmartTradeExecutor["SmartTradeExecutor"]
        
        SmartTradeExecutor -->|"updates"| SmartTrade
        SmartTradeExecutor -->|"completed? emits"| TradeCompletedEvent["onTradeCompleted event"]
    end
```

Sources: [packages/bot/src/trade.ts:24-127](), [packages/bot/src/trade.manager.ts:20-58]()

## Integration with Other Systems

### Market Data Streams

The Trading Engine consumes market data through two primary streams:

1. **MarketsStream**: Provides real-time market data like candles, tickers, and trades
2. **OrdersStream**: Tracks order status changes from exchanges

Bots subscribe to these streams based on their watchers configuration and process relevant events according to their run policies.

Sources: [packages/bot/src/platform.ts:30-34]()

### Exchange Integration

The Trading Engine interacts with exchanges through the exchangeProvider, which creates and manages exchange instances. The Trade class uses these exchange instances to place and monitor orders.

Sources: [packages/bot/src/trade.ts:29]()

### Database Interaction

The Trading Engine persists bot and trade state to the database using the xprisma client. This includes:

- Storing bot configuration and state
- Tracking trade status and orders
- Logging bot activity for analysis

Sources: [packages/bot/src/bot.ts:152-156](), [packages/bot/src/bot.ts:190-194]()

## Bot Templates Example

Below is a simplified example of how a trading strategy is defined using the BotTemplate interface:

```typescript
// RSI Strategy example
export function* rsi(ctx: TBotContext<RsiParams, RsiState>) {
  const { config: { settings: params }, state } = ctx;

  if (ctx.onStart) {
    logger.info(params, "[RSI] Bot started with params");
    return;
  }

  if (ctx.onStop) {
    logger.info("[RSI] Bot stopped");
    yield cancelSmartTrade();
    return;
  }

  // Initialize state if needed
  if (!state.trend) {
    state.trend = {
      direction: "none",
      duration: 0,
      persisted: false,
      adviced: false,
    };
  }

  // Get RSI value using effect
  const rsi: number = yield useRSI(params.periods);
  
  // Execute trading logic based on RSI value
  if (rsi > params.high) {
    // ... Handle high RSI (potential sell)
    yield sell({ quantity: params.quantity, orderType: "Market" });
  } else if (rsi < params.low) {
    // ... Handle low RSI (potential buy)
    yield buy({ quantity: params.quantity, orderType: "Market" });
  }
}

// Strategy metadata
rsi.displayName = "RSI Strategy";
rsi.schema = z.object({
  high: z.number().min(0).max(100).default(70),
  low: z.number().min(0).max(100).default(30),
  periods: z.number().positive().default(14),
  persistence: z.number().positive().default(1),
  quantity: z.number().positive().default(0.0001),
});
rsi.requiredHistory = 15;
rsi.runPolicy = { onCandleClosed: true };
rsi.watchers = { watchCandles: ({ symbol }) => symbol };
```

Sources: [packages/bot-templates/src/templates/rsi.ts:9-117]()

## Conclusion

The Trading Engine is the core of OpenTrader, orchestrating the execution of trading strategies based on market data. It uses a generator-based approach for defining strategies, which allows for clear, sequential trading logic while handling asynchronous operations. The main components—Platform, BotManager, Bot, and TradeManager—work together to manage the bot lifecycle, process market events, and execute trades on exchanges.

For more detailed information about specific aspects of the Trading Engine, refer to the following pages:
- [Bot Management](#2.1) - Detailed explanation of bot lifecycle and management
- [Trading Strategies](#2.2) - Information about strategy definition and built-in strategies
- [Trade Execution](#2.3) - Details on how trades are executed and managed

---

