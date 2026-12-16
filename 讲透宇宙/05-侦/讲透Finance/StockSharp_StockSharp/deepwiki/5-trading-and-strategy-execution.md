<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 5 Trading and Strategy Execution · fetched 2026-11-12 -->

# Trading and Strategy Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



This page covers StockSharp's strategy execution framework, which provides the infrastructure for implementing trading algorithms, managing order execution, and tracking positions. The framework consists of the `Strategy` base class, the order lifecycle management system, position tracking via `StrategyPositionManager`, and integration with the `Connector` for market access.

For the complete Strategy Framework API reference, see [Strategy Framework](#5.1).
For position and risk management details, see [Position and Risk Management](#5.2).
For order lifecycle details, see [Order Lifecycle Management](#5.3).
For the market rules system, see [Market Rules Engine](#5.4).

## System Overview

The strategy execution framework provides:

- **Strategy Base Class**: The `Strategy` class provides lifecycle management, parameter configuration, and event-driven logic
- **Order Management**: Registration, cancellation, and modification of orders with state tracking
- **Position Tracking**: Incremental position calculation via `StrategyPositionManager` with average price and P&L
- **Risk Controls**: Integration with `RiskManager` for trade validation and risk limits
- **Event-Driven Logic**: Market rules system for declarative trading conditions and actions
- **Connector Integration**: Seamless connection to live markets or historical emulation

**Diagram: Strategy Execution Architecture**

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["Strategy<br/>Algo/Strategies/Strategy.cs"]
        StrategyParams["StrategyParam&lt;T&gt;<br/>Parameters"]
        MarketRules["IMarketRuleList<br/>Rules"]
        PosMgr["StrategyPositionManager<br/>Position tracking"]
    end
    
    subgraph "Order Management"
        RegisterOrder["RegisterOrder()<br/>Create new orders"]
        CancelOrder["CancelOrder()<br/>Cancel orders"]
        ReRegisterOrder["ReRegisterOrder()<br/>Modify orders"]
        Orders["_ordersInfo<br/>Active orders cache"]
    end
    
    subgraph "Connector Layer"
        Connector["Connector<br/>Algo/Connector.cs"]
        EntityCache["EntityCache<br/>Order/Trade tracking"]
        BasketAdapter["BasketMessageAdapter<br/>Message routing"]
    end
    
    subgraph "Risk & Validation"
        RiskMgr["RiskManager<br/>Risk rules"]
        CanTrade["CanTrade()<br/>Trading mode check"]
    end
    
    subgraph "Market Data"
        MarketDataSubs["Market data subscriptions<br/>Ticks/Candles/Depth"]
        Events["Market events<br/>NewCandle/NewTrade"]
    end
    
    Strategy --> StrategyParams
    Strategy --> MarketRules
    Strategy --> PosMgr
    Strategy --> RegisterOrder
    Strategy --> CancelOrder
    Strategy --> ReRegisterOrder
    
    RegisterOrder --> CanTrade
    CanTrade --> RiskMgr
    RiskMgr --> Connector
    
    Strategy --> Orders
    
    Connector --> EntityCache
    Connector --> BasketAdapter
    
    MarketDataSubs --> Events
    Events --> MarketRules
    MarketRules --> RegisterOrder
    
    BasketAdapter -.->|"Executions"| EntityCache
    EntityCache -.->|"Orders/Trades"| Strategy
    
    PosMgr -.->|"Position updates"| Strategy
```

Sources:
- [Algo/Strategies/Strategy.cs:1-100]()
- [Algo/Connector.cs:15-100]()
- [Algo/BasketMessageAdapter.cs:30-100]()
- [Algo/EntityCache.cs:1-50]()
- [Algo/Strategies/StrategyPositionManager.cs:1-50]()

## Strategy Base Class

The `Strategy` class ([Algo/Strategies/Strategy.cs:97-100]()) is the foundation for implementing trading algorithms. It inherits from `BaseLogReceiver` and implements multiple interfaces to provide market data access, order management, and position tracking.

**Key Interfaces Implemented:**

| Interface | Purpose | Key Members |
|-----------|---------|-------------|
| `IMarketRuleContainer` | Event-driven logic | `Rules` property |
| `IMarketDataProvider` | Market data access | Level1, quotes, trades |
| `ITransactionProvider` | Order management | `RegisterOrder()`, `CancelOrder()` |
| `ISubscriptionProvider` | Data subscriptions | Subscribe/unsubscribe |
| `ISecurityProvider` | Security lookup | Security information |
| `IPortfolioProvider` | Portfolio access | Portfolio information |
| `IPositionProvider` | Position tracking | Current positions |

**Core Properties:**

- **Name** ([Algo/Strategies/Strategy.cs:318-328]()): Strategy identifier
- **Security** ([Algo/Strategies/Strategy.cs:494-498]()): The security being traded
- **Portfolio** ([Algo/Strategies/Strategy.cs:477-481]()): The portfolio used for orders
- **Position** ([Algo/Strategies/Strategy.cs:582-597]()): Current position quantity
- **PnL** ([Algo/Strategies/Strategy.cs:510-540]()): Profit and loss
- **ProcessState** ([Algo/Strategies/Strategy.cs:596-604]()): Lifecycle state (Stopped/Started/Stopping)
- **Connector** ([Algo/Strategies/Strategy.cs:342-428]()): Connection to trading system

**Diagram: Strategy Class Structure**

```mermaid
classDiagram
    class Strategy {
        +Connector Connector
        +Security Security
        +Portfolio Portfolio
        +decimal Volume
        +ProcessStates ProcessState
        +decimal Position
        +decimal PnL
        +StrategyPositionManager _posManager
        +RiskManager _riskManager
        +IMarketRuleList Rules
        +StrategyParameterDictionary Parameters
        +Start()
        +Stop()
        +RegisterOrder(Order order)
        +CancelOrder(Order order)
        +ReRegisterOrder(Order oldOrder, Order newOrder)
        #OnStarted()
        #OnStopping()
        #OnStopped()
        #ProcessNewMyTrade(MyTrade trade)
        #ProcessOrder(Order order, bool isNew, bool isChanged)
    }
    
    class StrategyPositionManager {
        +ProcessMyTrade(MyTrade trade)
        +ProcessOrder(Order order)
        +GetPosition(Security, Portfolio)
    }
    
    class RiskManager {
        +ProcessRules(Message message)
    }
    
    class Connector {
        +RegisterOrder(Order order)
        +CancelOrder(Order order)
        +SendInMessage(Message msg)
    }
    
    Strategy --> StrategyPositionManager
    Strategy --> RiskManager
    Strategy --> Connector
```

Sources:
- [Algo/Strategies/Strategy.cs:97-100]()
- [Algo/Strategies/Strategy.cs:342-428]()
- [Algo/Strategies/Strategy.cs:494-498]()
- [Algo/Strategies/Strategy.cs:510-540]()
- [Algo/Strategies/StrategyPositionManager.cs:1-50]()

## Strategy Lifecycle

The strategy lifecycle is managed through the `ProcessState` property ([Algo/Strategies/Strategy.cs:596-604]()) which transitions through well-defined states.

**Diagram: Strategy Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Stopped
    
    Stopped --> Starting: Start()
    Starting --> Started: OnStarted()
    
    Started --> Stopping: Stop()
    Stopping --> Stopped: OnStopped()
    
    Started --> Started: "Process market data<br/>Execute rules<br/>Manage orders"
    
    note right of Stopped: "Initial state<br/>No subscriptions<br/>No orders"
    note right of Started: "Active trading<br/>Rules enabled<br/>Orders registered"
    note right of Stopping: "Cancel orders (if CancelOrdersWhenStopping)<br/>Unsubscribe data<br/>Wait for trades (if WaitAllTrades)"
```

**Lifecycle Methods:**

| Method | File Location | Purpose |
|--------|--------------|---------|
| `Start()` | [Algo/Strategies/Strategy.cs:702-802]() | Initiates strategy execution |
| `OnStarted()` | [Algo/Strategies/Strategy.cs:1130-1149]() | Virtual hook for initialization logic |
| `Stop()` | [Algo/Strategies/Strategy.cs:826-836]() | Stops the strategy |
| `OnStopping()` | [Algo/Strategies/Strategy.cs:1154-1157]() | Virtual hook called during stop process |
| `OnStopped()` | [Algo/Strategies/Strategy.cs:1162-1165]() | Virtual hook for cleanup logic |

**Lifecycle Configuration:**

- **CancelOrdersWhenStopping** ([Algo/Strategies/Strategy.cs:244]()): Auto-cancel active orders on stop (default: true)
- **WaitAllTrades** ([Algo/Strategies/Strategy.cs:245]()): Wait for all trades to complete before stopping
- **WaitRulesOnStop** ([Algo/Strategies/Strategy.cs:243]()): Wait for active rules to complete
- **DisposeOnStop** ([Algo/Strategies/Strategy.cs:242]()): Dispose strategy resources on stop

During the start process, the strategy:
1. Validates `Connector`, `Security`, and `Portfolio` are set
2. Subscribes to connector events (orders, trades, market data)
3. Initializes the position manager
4. Enables market rules
5. Calls `OnStarted()` for custom initialization

During the stop process, the strategy:
1. Optionally cancels active orders
2. Disables market rules
3. Unsubscribes from connector events
4. Calls `OnStopped()` for custom cleanup
5. Optionally disposes resources

Sources:
- [Algo/Strategies/Strategy.cs:702-802]()
- [Algo/Strategies/Strategy.cs:826-930]()
- [Algo/Strategies/Strategy.cs:1130-1165]()

## Order Lifecycle Management

The strategy manages orders through a complete lifecycle from registration to cancellation or execution. The order tracking system maintains order state and integrates with position management.

**Diagram: Order Processing Flow**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant CT as CanTrade()
    participant RM as RiskManager
    participant C as Connector
    participant EC as EntityCache
    participant PM as StrategyPositionManager
    
    S->>S: RegisterOrder(order)
    S->>CT: Validate trading mode
    CT-->>S: Can proceed
    S->>RM: ProcessRisk(order)
    RM-->>S: Risk check passed
    S->>C: RegisterOrder(order)
    C->>EC: Track order
    
    Note over C: Order sent to exchange
    
    C-->>S: OnConnectorOrderReceived(order)
    S->>EC: Update order state
    S->>S: ProcessOrder(order, isNew, isChanged)
    
    C-->>S: OnConnectorOwnTradeReceived(trade)
    S->>PM: ProcessMyTrade(trade)
    PM->>PM: Update position, avg price, PnL
    PM-->>S: PositionChanged event
    S->>S: ProcessNewMyTrade(trade)
```

**Order Registration:**

The `RegisterOrder()` method ([Algo/Strategies/Strategy.cs:1426-1470]()) performs:

1. **Validation**: Checks `CanTrade()` to ensure trading is allowed
2. **Risk Processing**: Validates order against risk rules
3. **Comment Auto-fill**: Sets order comment based on `CommentMode` setting
4. **Connector Submission**: Sends order to `Connector.RegisterOrder()`
5. **Order Tracking**: Adds to `_ordersInfo` cache for state management

**Order Cancellation:**

The `CancelOrder()` method ([Algo/Strategies/Strategy.cs:1528-1551]()) handles:
- Validation of order state (must be Active or Pending)
- Tracking cancellation in `_ordersInfo`
- Submission via `Connector.CancelOrder()`

**Order Modification:**

The `ReRegisterOrder()` method ([Algo/Strategies/Strategy.cs:1479-1526]()) supports:
- Price changes
- Volume changes
- Atomic cancel-and-replace operations

**Order State Tracking:**

Orders are tracked in `_ordersInfo` ([Algo/Strategies/Strategy.cs:213]()) which maintains:
- `IsCanceled`: Cancellation flag
- `ReceivedVolume`: Cumulative executed volume
- `PrevState`: Previous order state for validation

**Trading Mode Control:**

The `CanTrade()` method ([Algo/Strategies/Strategy.cs:1357-1424]()) checks:

| Mode | Description | Behavior |
|------|-------------|----------|
| `Full` | Normal trading | All operations allowed |
| `Disabled` | Trading disabled | No orders allowed |
| `CancelOrdersOnly` | Cancel-only mode | Only cancellations allowed |
| `ReducePositionOnly` | Reduce position | Only closing orders allowed |
| `LongOnly` | Long positions only | Short sales blocked |

Sources:
- [Algo/Strategies/Strategy.cs:1357-1470]()
- [Algo/Strategies/Strategy.cs:1479-1551]()
- [Algo/Strategies/Strategy.cs:213]()
- [Algo/EntityCache.cs:33-173]()

## Position and Risk Management

The strategy tracks positions incrementally using `StrategyPositionManager` ([Algo/Strategies/StrategyPositionManager.cs]()) which calculates position quantity, average price, realized P&L, and commissions from order executions.

**Diagram: Position Management Flow**

```mermaid
graph TB
    subgraph "Position Tracking"
        SPM["StrategyPositionManager<br/>Incremental calculation"]
        Pos["Position<br/>Entity"]
        
        SPM -->|"creates/updates"| Pos
    end
    
    subgraph "Trade Processing"
        Trade["MyTrade<br/>Execution"]
        Order["Order<br/>Order info"]
        
        Trade --> SPM
        Order --> SPM
    end
    
    subgraph "Position Calculations"
        Qty["CurrentValue<br/>Position quantity"]
        AvgPrice["AveragePrice<br/>Weighted average"]
        RealPnL["RealizedPnL<br/>Closed P&L"]
        UnrealPnL["UnrealizedPnL<br/>Open P&L"]
        Commission["Commission<br/>Total fees"]
        
        Pos --> Qty
        Pos --> AvgPrice
        Pos --> RealPnL
        Pos --> UnrealPnL
        Pos --> Commission
    end
    
    subgraph "Risk Management"
        RiskMgr["RiskManager<br/>Risk validation"]
        Rules["IRiskRule<br/>Risk limits"]
        
        RiskMgr --> Rules
    end
    
    SPM -.->|"Position updates"| Strategy
    Strategy --> RiskMgr
```

**StrategyPositionManager** ([Algo/Strategies/StrategyPositionManager.cs:13-50]())

The position manager processes each trade incrementally using O(1) algorithms:

1. **On Trade Execution** ([Algo/Strategies/StrategyPositionManager.cs:100-200]()):
   - Updates position quantity
   - Recalculates average price (weighted by volume)
   - Computes realized P&L for closing trades
   - Accumulates commissions
   - Updates blocked volume for active orders

2. **Position Calculation**:
   - **Opening Trades**: Increase position, adjust average price
   - **Closing Trades**: Decrease position, realize P&L
   - **Reversing Trades**: Close existing position and open opposite position

3. **Aggregates Maintained**:
   - `CurrentValue`: Net position quantity
   - `AveragePrice`: Volume-weighted average entry price
   - `RealizedPnL`: P&L from closed trades
   - `UnrealizedPnL`: P&L from current open position
   - `Commission`: Cumulative commission costs
   - `BlockedValue`: Volume in active orders

**Risk Management Integration:**

The `RiskManager` ([Algo/Strategies/Strategy.cs:274-278]()) validates orders against risk rules:

- **Position Limits**: Maximum position size constraints
- **P&L Limits**: Stop trading on max loss
- **Commission Limits**: Track excessive trading costs
- **Order Frequency**: Rate limiting for order submission

**Risk Rule Processing** ([Algo/Strategies/Strategy.cs:1007-1023]()):

```
ProcessRisk() flow:
  1. Extract risk message from order/trade
  2. RiskManager.ProcessRules(message)
  3. If rule violated -> throw InvalidOperationException
  4. Strategy catches and logs risk violation
```

Sources:
- [Algo/Strategies/StrategyPositionManager.cs:1-200]()
- [Algo/Strategies/Strategy.cs:274-278]()
- [Algo/Strategies/Strategy.cs:1007-1023]()
- [Algo/Positions/PositionManager.cs:1-100]()

## Market Rules Engine

The Market Rules Engine provides declarative, event-driven logic for trading strategies. Rules consist of conditions that monitor market events and actions that execute when conditions trigger.

**Diagram: Market Rules System**

```mermaid
graph LR
    subgraph "Rule Creation"
        Strategy["Strategy"]
        Helper["StrategyHelper<br/>Extension methods"]
        
        Strategy --> Helper
    end
    
    subgraph "Rule Types"
        Position["WhenPositionMore()<br/>WhenPositionLess()"]
        PnL["WhenPnLMore()<br/>WhenPnLLess()"]
        Time["WhenTimeCome()<br/>WhenIntervalElapsed()"]
        Market["WhenNewTrade()<br/>WhenCandle()"]
        State["WhenStarted()<br/>WhenStopped()"]
        
        Helper --> Position
        Helper --> PnL
        Helper --> Time
        Helper --> Market
        Helper --> State
    end
    
    subgraph "Rule Activation"
        Rule["MarketRule&lt;TArg&gt;"]
        Action["Do() action"]
        Modifier["Once()/Repeat()"]
        
        Position --> Rule
        PnL --> Rule
        Time --> Rule
        Market --> Rule
        State --> Rule
        
        Rule --> Action
        Action --> Modifier
    end
    
    subgraph "Rule Container"
        RuleList["IMarketRuleList<br/>Strategy.Rules"]
        
        Modifier --> RuleList
    end
```

**Rule Definition Methods** ([Algo/Strategies/StrategyHelper.cs]())

| Extension Method | Trigger Condition | File Reference |
|-----------------|-------------------|----------------|
| `WhenPositionMore(decimal)` | Position exceeds value | [Algo/Strategies/StrategyHelper.cs:46-75]() |
| `WhenPositionLess(decimal)` | Position below value | [Algo/Strategies/StrategyHelper.cs:46-75]() |
| `WhenPnLMore(decimal)` | P&L exceeds threshold | [Algo/Strategies/StrategyHelper.cs:15-44]() |
| `WhenPnLLess(decimal)` | P&L below threshold | [Algo/Strategies/StrategyHelper.cs:15-44]() |
| `WhenTimeCome(DateTime)` | Time reached | [Algo/MarketRuleHelper.cs:300-400]() |
| `WhenNewTrade(Security)` | New trade received | [Algo/MarketRuleHelper.cs:500-600]() |
| `WhenCandle(Security)` | New candle received | [Algo/MarketRuleHelper.cs:700-800]() |
| `WhenStarted()` | Strategy started | [Algo/Strategies/StrategyHelper.cs:335-360]() |
| `WhenStopped()` | Strategy stopped | [Algo/Strategies/StrategyHelper.cs:335-360]() |

**Rule Actions:**

Rules chain actions using `Do()` method and control execution with:
- `Once()`: Execute one time then deactivate
- `Repeat()`: Execute on every trigger

Example usage:

```csharp
// Stop-loss rule
strategy
    .WhenPnLLess(-1000)
    .Do(() => {
        strategy.CancelActiveOrders();
        strategy.Stop();
    })
    .Once();

// Time-based close
strategy
    .WhenTimeCome(DateTime.Today.AddHours(16))
    .Do(() => strategy.ClosePosition())
    .Once();

// Position size rule
strategy
    .WhenPositionMore(10)
    .Do(() => strategy.SellAtMarket(5))
    .Once();
```

**Rule Lifecycle:**

1. Rules are added to `Strategy.Rules` ([Algo/Strategies/Strategy.cs:1073-1089]())
2. Rules activate when strategy state is Started
3. Rules suspend when strategy state is Stopping
4. Rules are cleared when strategy is disposed

Sources:
- [Algo/Strategies/StrategyHelper.cs:1-500]()
- [Algo/MarketRuleHelper.cs:1-400]()
- [Algo/Strategies/Strategy.cs:1073-1089]()

## Connector Integration

The strategy connects to markets through the `Connector` class ([Algo/Connector.cs]()), which routes messages between the strategy and exchange adapters.

**Diagram: Message Flow Between Strategy and Market**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant C as Connector
    participant IC as InMessageChannel
    participant BMA as BasketMessageAdapter
    participant Ex as Exchange
    
    Note over S,C: Initialization
    S->>C: Set Connector property
    C->>S: Subscribe to events
    
    Note over S,Ex: Market Data Subscription
    S->>S: Subscribe(marketData)
    S->>C: SendInMessage(MarketDataMessage)
    C->>IC: Queue message
    IC->>BMA: Process subscription
    BMA->>Ex: Subscribe
    
    Note over Ex,S: Market Data Flow
    Ex-->>BMA: Market data
    BMA-->>C: Transform to messages
    C-->>S: OnConnectorXXXReceived events
    S->>S: Market rules triggered
    
    Note over S,Ex: Order Submission
    S->>C: RegisterOrder(order)
    C->>IC: OrderRegisterMessage
    IC->>BMA: Route to adapter
    BMA->>Ex: Submit order
    
    Note over Ex,S: Execution Flow
    Ex-->>BMA: Order accepted
    BMA-->>C: ExecutionMessage
    C->>S: OnConnectorOrderReceived
    S->>S: ProcessOrder()
    
    Ex-->>BMA: Trade execution
    BMA-->>C: ExecutionMessage (trade)
    C->>S: OnConnectorOwnTradeReceived
    S->>S: ProcessNewMyTrade()
    S->>S: StrategyPositionManager.ProcessMyTrade()
```

**Connector Setup** ([Algo/Strategies/Strategy.cs:342-428]())

When `Strategy.Connector` is set:
1. Unsubscribes from previous connector events (if any)
2. Subscribes to new connector events:
   - `OrderReceived`: Order state updates
   - `OwnTradeReceived`: Trade executions
   - `Level1Received`, `OrderBookReceived`, etc.: Market data
   - `SubscriptionReceived`, `SubscriptionStarted`, etc.: Subscription lifecycle
3. Validates connector when strategy starts

**Event Processing:**

| Connector Event | Strategy Handler | Purpose |
|----------------|------------------|---------|
| `OrderReceived` | `OnConnectorOrderReceived` | Process order state changes |
| `OwnTradeReceived` | `OnConnectorOwnTradeReceived` | Process trade executions |
| `Level1Received` | `OnConnectorLevel1Received` | Update security quotes |
| `OrderBookReceived` | `OnConnectorOrderBookReceived` | Process market depth |
| `TickTradeReceived` | `OnConnectorTickTradeReceived` | Process tick trades |
| `CandleReceived` | `OnConnectorCandleReceived` | Process candle data |

**Message Channels:**

The connector uses two message channels ([Algo/Connector_ProcessMessage.cs:104-154]()):

1. **InMessageChannel**: Queues outgoing messages (orders, subscriptions)
2. **OutMessageChannel**: Processes incoming messages (executions, market data)

Both use `MessageByOrderQueue` for FIFO processing.

**Subscription Management:**

Market data subscriptions are managed via `_subscriptionManager` ([Algo/Connector_SubscriptionManager.cs:84-180]()):
- Tracks active subscriptions
- Manages subscription lifecycle (response, online, finished)
- Maps subscription IDs to securities and strategies

Sources:
- [Algo/Strategies/Strategy.cs:342-428]()
- [Algo/Connector.cs:15-100]()
- [Algo/Connector_ProcessMessage.cs:1-200]()
- [Algo/Connector_SubscriptionManager.cs:84-180]()
- [Algo/BasketMessageAdapter.cs:30-300]()

## Testing and Emulation

For strategy testing before live deployment, StockSharp provides backtesting and real-time emulation capabilities.

**Historical Backtesting:**

The `HistoryEmulationConnector` ([Algo/Testing/HistoryEmulationConnector.cs:9-136]()) enables testing against historical data:
- Loads market data from `IStorageRegistry`
- Uses `MarketEmulator` ([Algo/Testing/MarketEmulator.cs:63-100]()) to simulate order matching
- Supports configurable latency and slippage
- Tracks position and P&L realistically

See [Historical Backtesting](#6.1) for detailed documentation.

**Real-Time Paper Trading:**

The `RealTimeEmulationTrader` ([Algo/Testing/RealTimeEmulationTrader.cs:6-50]()) provides:
- Live market data from real exchanges
- Simulated order execution (no real orders)
- Realistic trading conditions testing
- Risk-free strategy verification

See [Market Emulation](#6.2) for implementation details.

**Optimization:**

Strategy parameters can be optimized using:
- `BruteForceOptimizer`: Exhaustive parameter search
- `GeneticOptimizer`: AI-based parameter evolution

See [Strategy Optimization](#6.3) for optimization framework details.

Sources:
- [Algo/Testing/HistoryEmulationConnector.cs:9-136]()
- [Algo/Testing/MarketEmulator.cs:63-100]()
- [Algo/Testing/RealTimeEmulationTrader.cs:6-50]()

## Real-Time Simulation

StockSharp provides a real-time simulation capability through the `RealTimeEmulationTrader` class. This allows you to test strategies with live market data but without placing actual orders, providing a safe environment for strategy verification before committing real capital.

```mermaid
graph TD
    subgraph "Real-Time Simulation"
        RTET["RealTimeEmulationTrader<br>Paper trading connector"]
        EMA["EmulationMessageAdapter<br>Message handling"]
        ME["MarketEmulator<br>Order execution simulation"]
        UMA["Underlying Market Adapter<br>Live market data"]
        
        RTET --> EMA
        EMA --> ME
        EMA --> UMA
        
        subgraph "Market Data Flow"
            UMA -->|"retrieves real"| LiveData["Live Market Data<br>Real-time prices"]
            EMA -->|"passes to"| ME
            LiveData -->|"feeds"| Strategy
        end
        
        subgraph "Order Flow"
            Strategy -->|"sends orders to"| RTET
            RTET -->|"simulates through"| ME
            ME -->|"generates virtual"| Trades["Simulated Trades<br>Virtual executions"]
            Trades -->|"updates"| Strategy
        end
    end
```

Key characteristics of real-time simulation:

1. **Live Market Data**: Uses real-time market data from actual exchanges through the configured market data adapter.

2. **Simulated Order Execution**: Orders are not sent to real exchanges but are simulated internally by the `MarketEmulator`.

3. **Realistic Trading Conditions**: The emulation applies realistic trading conditions such as latency, slippage, and partial fills based on the configured settings.

4. **Risk-Free Testing**: Allows strategies to be tested in real market conditions without financial risk.

Example of setting up a real-time emulation trader:

```csharp
// Create a real market data adapter (e.g., InteractiveBrokersMessageAdapter)
var realAdapter = new InteractiveBrokersMessageAdapter(...);

// Create a real-time emulation trader
var emulationTrader = new RealTimeEmulationTrader<InteractiveBrokersMessageAdapter>(
    realAdapter,        // Market data adapter
    securityProvider,   // Security information
    portfolio           // Simulated portfolio
);

// Configure emulation settings
emulationTrader.EmulationAdapter.Settings.MatchOnTouch = true;
emulationTrader.EmulationAdapter.Settings.Latency = TimeSpan.FromMilliseconds(50);

// Initialize the strategy with the emulation trader
strategy.Connector = emulationTrader;

// Start the strategy and emulation
emulationTrader.Connect();
strategy.Start();
```

Sources:
- [Algo/Testing/RealTimeEmulationTrader.cs:6-54]()
- [Algo/Testing/EmulationMessageAdapter.cs:16-68]()
- [Algo/Testing/BaseEmulationConnector.cs:5-14]()

## Integration with Other Systems

The Trading System integrates with other StockSharp components to provide a complete algorithmic trading solution.

```mermaid
graph TB
    subgraph "Trading System"
        Strategy["Strategy<br>Trading algorithm"]
        Backtesting["HistoryEmulationConnector<br>Backtesting"]
        Optimization["Optimization<br>Parameter tuning"]
    end
    
    subgraph "Core Infrastructure"
        Messages["Message System<br>Communication backbone"]
        Storage["Storage System<br>Market data persistence"]
    end
    
    subgraph "Market Connectivity"
        Connector["Connector<br>Exchange connectivity"]
        MarketData["Market Data<br>Price feeds"]
    end
    
    subgraph "External Systems"
        RM["Risk Management<br>Risk control"]
        PM["Portfolio Management<br>Position tracking"]
        UI["User Interface<br>Visual tools"]
    end
    
    Strategy --> Messages
    Strategy --> Storage
    Strategy --> Connector
    Strategy --> MarketData
    
    Backtesting --> Storage
    Backtesting --> Messages
    
    Optimization --> Backtesting
    
    Strategy --> RM
    Strategy --> PM
    
    UI --> Strategy
    UI --> Backtesting
    UI --> Optimization
```

Key integration points include:

1. **Message System**: The Trading System communicates with other components through the message-based architecture, which provides a unified interface for market data and trading operations.

2. **Storage System**: Strategies can access historical market data through the Storage System, which is essential for backtesting and research.

3. **Connector System**: The Trading System can connect to various exchanges and brokers through the Connector system, which provides a standardized interface for market connectivity.

4. **Risk Management**: Strategies can incorporate risk management rules through the `RiskManager` component, which can limit position sizes, set maximum drawdown thresholds, and implement other risk controls.

5. **User Interface**: The Trading System can be integrated with user interface components for strategy development, monitoring, and control.

Sources:
- [Algo/Strategies/Strategy.cs:327-420]()
- [Algo/Testing/HistoryEmulationConnector.cs:145-147]() 
- [Algo/Strategies/Optimization/BaseOptimizer.cs:78-93]()

## Conclusion

The StockSharp Trading System provides a powerful and flexible framework for algorithmic trading. Its modular design allows for extensive customization, while its backtesting and optimization capabilities enable thorough strategy development and testing before deploying with real capital.

Key advantages of the Trading System include:

1. **Unified Architecture**: Common interfaces and components across live trading, paper trading, and backtesting environments.

2. **Extensibility**: Easy to extend with custom strategies, indicators, and risk management rules.

3. **Performance Measurement**: Comprehensive tools for evaluating strategy performance.

4. **Optimization Framework**: Powerful tools for finding optimal strategy parameters.

5. **Integration**: Seamless integration with other StockSharp components and external systems.

Whether you're developing a simple moving average crossover strategy or a complex multi-instrument statistical arbitrage system, the StockSharp Trading System provides the infrastructure needed to implement, test, and optimize your trading ideas.

Sources:
- [Algo/Strategies/Strategy.cs:85-91]()
- [Algo/Testing/HistoryEmulationConnector.cs:9-15]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:10-15]()
- [Algo/Testing/RealTimeEmulationTrader.cs:6-10]()

---

