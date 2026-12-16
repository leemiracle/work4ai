<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 7 Order Management · fetched 2026-11-12 -->

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dict/order.js](src/dict/order.js)
- [src/exchange/bitfinex.js](src/exchange/bitfinex.js)
- [src/exchange/coinbase_pro.js](src/exchange/coinbase_pro.js)
- [src/modules/listener/exchange_order_watchdog_listener.js](src/modules/listener/exchange_order_watchdog_listener.js)
- [src/modules/order/risk_reward_ratio_calculator.js](src/modules/order/risk_reward_ratio_calculator.js)
- [src/utils/order_util.js](src/utils/order_util.js)
- [test/dict/order.test.js](test/dict/order.test.js)
- [test/exchange/bitfinex.test.js](test/exchange/bitfinex.test.js)
- [test/exchange/bitmex.test.js](test/exchange/bitmex.test.js)
- [test/modules/listener/exchange_order_watchdog_listener.test.js](test/modules/listener/exchange_order_watchdog_listener.test.js)
- [test/modules/order/order_executor.test.js](test/modules/order/order_executor.test.js)
- [test/modules/order/risk_reward_ratio_calculator.test.js](test/modules/order/risk_reward_ratio_calculator.test.js)
- [test/modules/order/stop_loss_calculator.test.js](test/modules/order/stop_loss_calculator.test.js)
- [test/utils/order_util.test.js](test/utils/order_util.test.js)

</details>



The Order Management system is responsible for creating, executing, tracking, and managing orders across multiple cryptocurrency exchanges. It serves as the bridge between trading strategies and exchange implementations, handling different order types, implementing risk management features, and ensuring proper order lifecycle management. For information about risk management specifically, see [Risk Management](#7.1).

## Core Components Overview

The Order Management system consists of several key components that work together to handle the complete lifecycle of trading orders:

```mermaid
graph TD
    subgraph "Order Management System"
        OrderExecutor["OrderExecutor<br>Executes and manages orders"]
        OrderModel["Order<br>Order data model"]
        ExchangeOrderModel["ExchangeOrder<br>Exchange-specific order data"]
    end
    
    subgraph "Risk Management"
        StopLoss["StopLossCalculator"]
        RiskReward["RiskRewardRatioCalculator"]
        ExchangeWatchdog["ExchangeOrderWatchdogListener"]
    end
    
    subgraph "Exchange Integration"
        ExchangeManager["ExchangeManager"]
        Exchanges["Exchange Implementations"]
    end
    
    subgraph "Position Management"
        PairState["PairStateManager"]
        Positions["Position data"]
    end
    
    StrategyManager["StrategyManager"] --> OrderExecutor
    OrderExecutor --> OrderModel
    OrderExecutor --> ExchangeManager
    ExchangeManager --> Exchanges
    Exchanges --> ExchangeOrderModel
    ExchangeWatchdog --> OrderExecutor
    ExchangeWatchdog --> StopLoss
    ExchangeWatchdog --> RiskReward
    ExchangeWatchdog --> Positions
    ExchangeWatchdog --> PairState
    OrderExecutor --> PairState
```

Sources: [src/dict/order.js](), [test/modules/order/order_executor.test.js](), [src/modules/listener/exchange_order_watchdog_listener.js]()

## Order Models

The system uses two primary order models to represent orders at different stages of their lifecycle:

### Order

The `Order` class ([src/dict/order.js]()) represents an order that should be placed on an exchange. It provides:

- Order sides: `SIDE_LONG` and `SIDE_SHORT`
- Order types: `TYPE_LIMIT`, `TYPE_MARKET`, `TYPE_STOP`, and `TYPE_TRAILING_STOP`
- Order options like `post_only` and `adjust_price`
- Factory methods for creating different types of orders

Key factory methods include:

```
Order.createMarketOrder()
Order.createLimitPostOnlyOrder()
Order.createStopLossOrder()
Order.createTrailingStopLossOrder()
Order.createCloseOrderWithPriceAdjustment()
```

### ExchangeOrder

The `ExchangeOrder` class represents an order as returned by an exchange, containing exchange-specific details like:

- Order ID from the exchange
- Current status (open, done, canceled, rejected)
- Actual price and amount
- Exchange-specific metadata

Sources: [src/dict/order.js](), [test/dict/order.test.js]()

## Order Execution Process

The `OrderExecutor` is responsible for placing orders on exchanges and handling the order lifecycle:

```mermaid
flowchart TD
    Start["executeOrder(exchange, order)"] --> ValidOrder{"Is order valid?"}
    ValidOrder -->|No| ReturnError["Return error"]
    ValidOrder -->|Yes| GetExchange["Get exchange instance"]
    GetExchange --> PlaceOrder["Call exchange.order()"]
    PlaceOrder --> OrderSuccess{"Order successful?"}
    OrderSuccess -->|Yes| TrackOrder["Track in runningOrders"]
    OrderSuccess -->|No| CheckRetry{"Retry < max?"}
    CheckRetry -->|Yes| Wait["Wait retry_ms"]
    CheckRetry -->|No| ReturnNull["Return null"]
    Wait --> GetExchange
    TrackOrder --> ReturnExchangeOrder["Return ExchangeOrder"]
```

Key features of the order execution process:

1. **Configurable retries**: Automatically retries failed orders based on `order.retry` and `order.retry_ms` settings
2. **Price adjustment**: Periodically adjusts prices of open orders to keep them competitive
3. **Order tracking**: Maintains a record of running orders and their states
4. **Exchange-specific handling**: Routes orders to the appropriate exchange implementation

Sources: [test/modules/order/order_executor.test.js]()

## Order Types

The system supports several order types to handle different trading scenarios:

### Market Orders

Market orders are executed immediately at the current market price:

```javascript
Order.createMarketOrder("BTCUSD", 0.1)  // Buy 0.1 BTC at market price
Order.createMarketOrder("BTCUSD", -0.1) // Sell 0.1 BTC at market price
```

### Limit Orders

Limit orders specify a price at which to buy or sell:

```javascript
// Buy 0.1 BTC at $40,000 or better
Order.createLimitPostOnlyOrder("BTCUSD", "long", 40000, 0.1)

// Sell 0.1 BTC at $45,000 or better
Order.createLimitPostOnlyOrder("BTCUSD", "short", 45000, 0.1)
```

Special limit order variants include:
- Post-only orders (guaranteed to be makers, not takers)
- Auto-side orders (side determined by price sign)
- Price-adjusted orders (price automatically adjusted based on current market)

### Stop Orders

Stop orders are triggered when the price reaches a certain level:

```javascript
// Sell 0.1 BTC when price falls to $38,000
Order.createStopLossOrder("BTCUSD", 38000, 0.1)
```

### Trailing Stop Orders

Trailing stop orders follow the price movement at a specified distance:

```javascript
// Create a trailing stop that follows price up, 
// triggering when price falls $500 from highest point
Order.createTrailingStopLossOrder("BTCUSD", 500, 0.1)
```

Sources: [src/dict/order.js](), [test/dict/order.test.js]()

## Order Lifecycle

Orders go through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: Order factory methods
    Created --> Executing: OrderExecutor.executeOrder()
    Executing --> Rejected: Exchange rejects
    Rejected --> Retrying: If retry < max
    Retrying --> Executing
    Executing --> Open: Exchange accepts
    Open --> PriceAdjusting: adjustOpenOrdersPrice()
    PriceAdjusting --> Open
    Open --> Filled: Order matched
    Open --> Canceling: cancelOrder()
    Canceling --> Canceled
    Filled --> [*]
    Canceled --> [*]
```

Key processes in the order lifecycle:

1. **Creation**: Orders are created using factory methods in the `Order` class
2. **Execution**: `OrderExecutor.executeOrder()` sends the order to the exchange
3. **Monitoring**: The system tracks order status and applies adjustments if needed
4. **Adjustment**: `OrderExecutor.adjustOpenOrdersPrice()` may update prices for open orders
5. **Completion**: Orders are either filled or canceled

Sources: [test/modules/order/order_executor.test.js]()

## Exchange Integration

The Order Management system works with multiple exchange implementations through a common interface:

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +order(Order) ExchangeOrder
        +updateOrder(id, Order) ExchangeOrder
        +cancelOrder(id) boolean
        +cancelAll(symbol) boolean
        +getOrdersForSymbol(symbol) ExchangeOrder[]
        +findOrderById(id) ExchangeOrder
    }
    
    class Bitfinex {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    class Bitmex {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    class CoinbasePro {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    ExchangeInterface <|-- Bitfinex
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- CoinbasePro
```

Each exchange implementation handles:

1. **Order format translation**: Converting generic `Order` objects to exchange-specific formats
2. **Price and amount normalization**: Ensuring values match exchange requirements
3. **Order type mapping**: Mapping generic order types to exchange-specific types
4. **Error handling**: Managing exchange-specific errors and retry scenarios

Sources: [src/exchange/bitfinex.js](), [test/exchange/bitmex.test.js](), [src/exchange/coinbase_pro.js]()

## Exchange Order Watchdog

The `ExchangeOrderWatchdogListener` monitors positions and implements risk management strategies:

```mermaid
flowchart TD
    Start["onTick()"] --> GetPositions["Get positions from exchanges"]
    GetPositions --> LoopPositions["For each position"]
    LoopPositions --> CheckWatchdogs["Check configured watchdogs"]
    CheckWatchdogs --> CheckStopLoss{"stoploss?"}
    CheckStopLoss -->|Yes| RunStopLoss["stoplossWatch()"]
    CheckWatchdogs --> CheckRiskReward{"risk_reward_ratio?"}
    CheckRiskReward -->|Yes| RunRiskReward["riskRewardRatioWatchdog()"]
    CheckWatchdogs --> CheckTrailing{"trailing_stop?"}
    CheckTrailing -->|Yes| RunTrailing["trailingStoplossWatch()"]
    
    RunStopLoss --> ComparePrice["Compare current price to entry"]
    ComparePrice --> CheckLossThreshold{"Loss > threshold?"}
    CheckLossThreshold -->|Yes| ClosePosition["Close position"]
    
    RunTrailing --> CalculateProfit["Calculate current profit"]
    CalculateProfit --> CheckTargetReached{"Profit > target?"}
    CheckTargetReached -->|Yes| CreateTrailingStop["Create/update trailing stop"]
    
    RunRiskReward --> CalculateRatios["Calculate stop/target levels"]
    CalculateRatios --> SyncOrders["Create/update stop and target orders"]
```

Key watchdog features:

1. **Stop Loss**: Automatically exits positions when loss exceeds a threshold
2. **Trailing Stop**: Creates stops that follow price movements to lock in profits
3. **Risk/Reward Ratio**: Maintains proper risk/reward ratios by setting stop loss and take profit orders
4. **Position Change Monitoring**: Reacts to position changes to clean up associated orders

Sources: [src/modules/listener/exchange_order_watchdog_listener.js](), [test/modules/listener/exchange_order_watchdog_listener.test.js]()

## Risk Calculation

The system includes specialized calculators for risk management:

### StopLossCalculator

Calculates stop loss levels based on position entry prices and configured percentages.

### RiskRewardRatioCalculator

Calculates both stop loss and take profit levels to maintain a specific risk/reward ratio:

```mermaid
flowchart TD
    Start["calculateForOpenPosition()"] --> GetEntry["Get position entry price"]
    GetEntry --> DetermineSide{"Position side?"}
    DetermineSide -->|Long| CalculateLong["target = entry * (1 + target_percent/100)
stop = entry * (1 - stop_percent/100)"]
    DetermineSide -->|Short| CalculateShort["target = entry * (1 - target_percent/100)
stop = entry * (1 + stop_percent/100)"]
    CalculateLong --> ReturnValues["Return stop and target prices"]
    CalculateShort --> ReturnValues
```

The calculator also handles synchronizing existing orders with current position size and target levels.

Sources: [test/modules/order/stop_loss_calculator.test.js](), [test/modules/order/risk_reward_ratio_calculator.test.js]()

## Error Handling

The Order Management system includes robust error handling:

1. **Order retry**: Failed orders are automatically retried based on configuration
2. **Exchange communication errors**: Timeouts and API errors are handled gracefully
3. **Partial execution**: The system can handle partially filled orders
4. **Invalid parameters**: Parameter validation prevents invalid orders from being submitted

## Order Size and Price Calculation

The system provides utilities for calculating proper order sizes and prices:

- `calculateOrderAmount(price, capital)`: Calculates order amount based on capital
- `calculateNearestSize(num, tickSize)`: Rounds a number to the nearest valid size
- `getPercentDifferent(orderPrice, currentPrice)`: Calculates percent difference between prices

These utilities help ensure orders meet exchange requirements for lot sizes and price increments.

Sources: [src/utils/order_util.js](), [test/utils/order_util.test.js]()

## Integration with Position Management

The Order Management system integrates with the Position Management system through:

1. **PairStateManager**: Updates pair states when risk management triggers are hit
2. **Position monitoring**: Watches positions for changes that require order updates
3. **Order cleanup**: Cancels outstanding orders when positions are closed

This integration ensures that orders are properly managed throughout the lifecycle of trading positions.

Sources: [src/modules/listener/exchange_order_watchdog_listener.js]()

---

