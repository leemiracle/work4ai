<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 4 Exchange Integrations · fetched 2026-11-12 -->

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dict/order.js](src/dict/order.js)
- [src/exchange/binance.js](src/exchange/binance.js)
- [src/exchange/binance_margin.js](src/exchange/binance_margin.js)
- [src/exchange/bitfinex.js](src/exchange/bitfinex.js)
- [src/exchange/bybit.js](src/exchange/bybit.js)
- [src/exchange/coinbase_pro.js](src/exchange/coinbase_pro.js)
- [src/modules/listener/exchange_order_watchdog_listener.js](src/modules/listener/exchange_order_watchdog_listener.js)
- [src/modules/order/risk_reward_ratio_calculator.js](src/modules/order/risk_reward_ratio_calculator.js)
- [src/utils/common_util.js](src/utils/common_util.js)
- [src/utils/order_util.js](src/utils/order_util.js)
- [src/utils/queue.js](src/utils/queue.js)
- [test/exchange/binance.test.js](test/exchange/binance.test.js)
- [test/exchange/binance/account-info.json](test/exchange/binance/account-info.json)
- [test/exchange/binance/orders.json](test/exchange/binance/orders.json)
- [test/exchange/bitfinex.test.js](test/exchange/bitfinex.test.js)
- [test/exchange/bitmex.test.js](test/exchange/bitmex.test.js)
- [test/exchange/bybit.test.js](test/exchange/bybit.test.js)
- [test/exchange/bybit/ws-orders.json](test/exchange/bybit/ws-orders.json)
- [test/exchange/coinbase_pro.test.js](test/exchange/coinbase_pro.test.js)
- [test/modules/listener/exchange_order_watchdog_listener.test.js](test/modules/listener/exchange_order_watchdog_listener.test.js)
- [test/modules/listener/tick_listener.test.js](test/modules/listener/tick_listener.test.js)
- [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js](test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js)

</details>



This document outlines how the crypto-trading-bot connects to and interacts with various cryptocurrency exchanges. It covers the exchange interface architecture, supported exchanges, common integration patterns, and specific implementation details.

For information about order management specifically, see [Order Management](#7).

## Exchange Interface Architecture

The trading bot uses a common interface pattern that allows it to interact with multiple cryptocurrency exchanges in a consistent way, while handling the specific implementation details for each exchange API.

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +getName()
        +start(config, symbols)
        +order(order)
        +updateOrder(id, order)
        +cancelOrder(id)
        +cancelAll(symbol)
        +getOrders()
        +findOrderById(id)
        +getOrdersForSymbol(symbol)
        +getPositions()
        +getPositionForSymbol(symbol)
        +calculatePrice(price, symbol)
        +calculateAmount(amount, symbol)
        +isInverseSymbol(symbol)
    }
    
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- Bybit
    ExchangeInterface <|-- BitfinexPro
    ExchangeInterface <|-- CoinbasePro
    
    class Binance {
        -client
        -tickers
        -positions
        -orders
        -balances
        -orderbag
        +start(config, symbols)
        +syncOrders()
        +syncBalances()
        +syncPairInfo()
        +triggerOrder(order)
    }
    
    class Bybit {
        -client
        -tickers
        -positions
        -orders
        -throttler
        +syncOrdersViaRestApi(symbols)
        +syncPositionViaRestApi()
        +updateLeverage(symbol)
        +triggerOrder(order)
    }
    
    class BitfinexPro {
        -client
        -tickers
        -positions
        -orders
        -balances
        +openPublicWebsocketChunk(subscriptions)
        +openAuthenticatedPublicWebsocket(apiKey, apiSecret)
        +onPositionUpdate(position)
    }
    
    class CoinbasePro {
        -client
        -tickers
        -positions
        -orders
        -balances
        -fills
        +calculateEntryOnFills(fills, size)
        +syncSymbolDetails()
    }
```

Sources: 
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)
- [src/exchange/binance_margin.js:18-630](src/exchange/binance_margin.js:18-630)

## Exchange Communication Flow

Each exchange integration manages its own API communication, authentication, and data processing. The diagram below illustrates how the trading bot interacts with exchange APIs:

```mermaid
sequenceDiagram
    participant TB as "Trading Bot"
    participant EM as "Exchange Manager"
    participant EI as "Exchange Implementation"
    participant API as "Exchange API/WebSocket"
    
    Note over TB,API: Initialization
    TB->>EM: Get exchange by name
    EM->>EI: Initialize exchange
    EI->>API: Establish connections (REST/WebSocket)
    
    Note over TB,API: Market Data Flow
    API->>EI: Ticker updates (WebSocket)
    EI->>TB: Emit ticker events
    API->>EI: Candlestick updates
    EI->>TB: Process and store candles
    
    Note over TB,API: Trading Operations
    TB->>EI: Create/Update/Cancel order
    EI->>API: Send API request
    API->>EI: Return response
    EI->>TB: Return formatted result
    
    Note over TB,API: Position/Balance Updates
    API->>EI: Position updates (WebSocket)
    EI->>TB: Update internal positions
    API->>EI: Balance updates (WebSocket)
    EI->>TB: Update internal balances
```

Sources:
- [src/exchange/binance.js:32-150](src/exchange/binance.js:32-150)
- [src/exchange/bybit.js:40-292](src/exchange/bybit.js:40-292)
- [src/exchange/bitfinex.js:27-602](src/exchange/bitfinex.js:27-602)

## Supported Exchanges

The bot currently supports the following exchanges:

| Exchange | Implementation | Features | Notes |
|----------|----------------|----------|-------|
| Binance | Standard, Margin, Futures | Spot trading, Margin trading, Futures | Most comprehensive implementation |
| BitMEX | Standard | Perpetual contracts | Inverse pricing model |
| Bybit | Standard | Perpetual contracts | Supports leverage configuration |
| Bitfinex | Standard | Spot and margin trading | WebSocket chunking for subscription limits |
| Coinbase Pro | Standard | Spot trading | Uses fills for position entry price calculations |

Sources:
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/binance_margin.js:18-630](src/exchange/binance_margin.js:18-630)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)
- [src/exchange/coinbase_pro.js:14-1039](src/exchange/coinbase_pro.js:14-1039)

## Common Implementation Patterns

### Exchange Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Connecting
    Connecting --> Connected
    Connected --> DataSync
    DataSync --> Ready
    
    Ready --> OrderManagement
    Ready --> PositionTracking
    Ready --> MarketDataProcessing
    
    Connected --> Reconnecting
    Reconnecting --> Connected
    
    Ready --> ConnectionLost
    ConnectionLost --> Reconnecting
    
    state Initialization {
        [*] --> LoadConfig
        LoadConfig --> PrepareSymbols
        PrepareSymbols --> SetupQueues
    }
    
    state DataSync {
        [*] --> SyncBalances
        [*] --> SyncPositions
        [*] --> SyncOrders
        [*] --> SyncPairInfo
    }
```

Sources:
- [src/exchange/binance.js:32-83](src/exchange/binance.js:32-83)
- [src/exchange/bybit.js:40-61](src/exchange/bybit.js:40-61)

### Common Patterns Across Exchange Implementations

1. **WebSocket Connections**:
   - All exchanges use WebSockets for real-time data
   - Automatic reconnection handling
   - Subscription to specific channels (ticker, trades, orders, positions)

2. **REST API**:
   - Used for order management and data synchronization
   - Throttled requests to prevent rate limiting
   - Error handling with retry mechanisms

3. **State Management**:
   - Internal caching of orders, positions, and balances
   - Regular synchronization with exchange
   - Event-based updates for real-time changes

4. **Order Processing**:
   - Standardized order format conversion
   - Status mapping between exchange-specific and internal representation
   - Order tracking through `OrderBag` utility

Sources:
- [src/exchange/binance.js:539-578](src/exchange/binance.js:539-578)
- [src/exchange/bybit.js:127-228](src/exchange/bybit.js:127-228)
- [src/exchange/binance.js:580-597](src/exchange/binance.js:580-597)

## Exchange-Specific Implementation Details

### Binance Implementation

The Binance implementation supports three modes:
- Standard spot trading
- Margin trading
- Futures trading

Key features:
- WebSocket connection for real-time data
- Order management with proper status handling
- Position entry calculation based on trade history
- Regular synchronization with REST API

The implementation handles:
- Ticker data via WebSocket subscription
- Candlestick data both via backfill and real-time websocket
- Order updates via WebSocket events with REST API fallback
- Position tracking synthesized from balance and trade history

```javascript
// Example order creation
async order(order) {
  const payload = Binance.createOrderBody(order);
  let result;

  try {
    result = await this.client.order(payload);
  } catch (e) {
    this.logger.error(`Binance: order create error: ${JSON.stringify(e.code, e.message, order, payload)}`);

    if ((e.message && e.message.toLowerCase().includes('insufficient balance')) || (e.code && e.code === -2010)) {
      return ExchangeOrder.createRejectedFromOrder(order, `${e.code} - ${e.message}`);
    }

    return undefined;
  }

  const exchangeOrder = Binance.createOrders(result)[0];
  this.triggerOrder(exchangeOrder);
  return exchangeOrder;
}
```

Sources:
- [src/exchange/binance.js:152-170](src/exchange/binance.js:152-170)
- [src/exchange/binance.js:32-150](src/exchange/binance.js:32-150)

### Bybit Implementation

The Bybit implementation focuses on futures trading with leverage support.

Key features:
- Comprehensive WebSocket event handling
- Support for stop orders and conditional orders
- Position synchronization with profit calculation
- Leverage management

```javascript
// Leverage configuration
async updateLeverage(symbol) {
  const config = this.symbols.find(cSymbol => cSymbol.symbol === symbol);
  if (!config) {
    this.logger.error(`Bybit: Invalid leverage config for:${symbol}`);
    return;
  }

  // use default leverage to "3"
  const leverageSize = _.get(config, 'extra.bybit_leverage', 5);
  if (leverageSize < 0 || leverageSize > 100) {
    throw Error(`Invalid leverage size for: ${leverageSize} ${symbol}`);
  }

  // we dont get the selected leverage value in websocket or api endpoints
  // so we update them only in a given time window; system overload is often blocked
  if (symbol in this.leverageUpdated && this.leverageUpdated[symbol] > moment().subtract(45, 'minutes')) {
    this.logger.debug(`Bybit: leverage update not needed: ${symbol}`);
    return;
  }

  if (await this.getPositionForSymbol(symbol)) {
    this.logger.debug(`Bybit: leverage update with open position not needed: ${symbol}`);
    return;
  }

  // Implementation continues...
}
```

Sources:
- [src/exchange/bybit.js:607-677](src/exchange/bybit.js:607-677)
- [src/exchange/bybit.js:40-246](src/exchange/bybit.js:40-246)

### Bitfinex Implementation

Bitfinex implementation supports margin trading and handles the complex WebSocket API.

Key features:
- WebSocket chunking to handle subscription limits
- Separate authenticated and public WebSockets
- Position and order state management
- Trade and ticker processing

```javascript
// WebSocket chunking implementation
openPublicWebsocketChunk(subscriptions, index) {
  const me = this;

  me.logger.debug(`Bitfinex: public websocket ${index} chunks connecting: ${JSON.stringify(subscriptions)}`);

  const ws = new BFX({
    transform: true,
    ws: {
      autoReconnect: true,
      reconnectDelay: 10 * 1000,
      packetWDDelay: 60 * 1000 // - watch-dog forced reconnection delay
    }
  }).ws();

  // Additional WebSocket setup...
}
```

Sources:
- [src/exchange/bitfinex.js:423-518](src/exchange/bitfinex.js:423-518)
- [src/exchange/bitfinex.js:526-602](src/exchange/bitfinex.js:526-602)

### Coinbase Pro Implementation

Coinbase Pro implementation focuses on spot trading and has unique position tracking.

Key features:
- Fill-based position entry price calculation
- Candlestick generation from trades
- REST API synchronization
- WebSocket connection for real-time data

```javascript
// Unique position entry calculation from fills
static calculateEntryOnFills(fills, size) {
  // Sort by time descending, most recent first
  const sortedFills = _.orderBy(fills, ['created_at'], ['desc']);

  // Only consider fills from the last 7 days
  const recentFills = sortedFills.filter(fill => {
    return moment().diff(moment(fill.created_at), 'days') <= 7;
  });

  let remainingAmount = size;
  const entries = [];

  // Find fills that make up our position
  for (const fill of recentFills) {
    // Only consider buys for long positions
    if (fill.side !== 'buy') {
      continue;
    }

    const fillAmount = parseFloat(fill.size);
    
    // Position size exceeded or filled
    if (remainingAmount <= 0) {
      break;
    }

    // Add the fill data
    // Implementation continues...
  }

  // Calculate the entry price
  // Implementation continues...
}
```

Sources:
- [src/exchange/coinbase_pro.js:1-36](src/exchange/coinbase_pro.js:1-36)
- [test/exchange/coinbase_pro.test.js:8-39](test/exchange/coinbase_pro.test.js:8-39)

## Order Management Flow

```mermaid
flowchart TD
    StrategySystem["Strategy System"] -->|"Generates Signal"| OrderExecutor["Order Executor"]
    
    OrderExecutor -->|"Creates Order"| ExchangeManager["Exchange Manager"]
    ExchangeManager -->|"Routes to"| ExchangeImplementation["Exchange Implementation"]
    
    ExchangeImplementation -->|"Formats Order"| OrderBodyCreation["Order Body Creation"]
    OrderBodyCreation -->|"Sends to"| ExchangeAPI["Exchange API"]
    
    ExchangeAPI -->|"Returns Response"| OrderProcessing["Order Processing"]
    OrderProcessing -->|"Creates"| ExchangeOrder["Exchange Order Object"]
    
    ExchangeOrder -->|"Store in"| OrderBag["Order Bag"]
    
    WebSocketEvents["WebSocket Events"] -->|"Update"| OrderUpdateHandling["Order Update Handling"]
    OrderUpdateHandling -->|"Updates"| OrderBag
    
    subgraph "Order Creation Flow"
        OrderBodyCreation
        OrderProcessing
        ExchangeOrder
    end
    
    subgraph "Order State Management"
        OrderBag
        OrderUpdateHandling
    end
```

Sources:
- [src/exchange/binance.js:214-248](src/exchange/binance.js:214-248)
- [src/exchange/binance.js:250-377](src/exchange/binance.js:250-377)
- [src/exchange/binance.js:384-398](src/exchange/binance.js:384-398)

## Position Tracking

Each exchange has a different approach to position tracking:

1. **Binance Spot/Margin**:
   - Positions are derived from account balances
   - Entry prices calculated from trade history
   - Profit calculation using current ticker price

2. **Bybit and BitMEX**:
   - Native position tracking from exchange
   - WebSocket events for position updates
   - Regular REST API synchronization as fallback

3. **Bitfinex**:
   - Direct position subscription via WebSocket
   - Position events for creation, update, and close
   - Profit calculation on each ticker update

4. **Coinbase Pro**:
   - Synthesized from account balances
   - Entry price calculated from fill history
   - Periodic synchronization with REST API

Sources:
- [src/exchange/binance.js:430-516](src/exchange/binance.js:430-516)
- [src/exchange/bybit.js:358-391](src/exchange/bybit.js:358-391)
- [src/exchange/bitfinex.js:190-210](src/exchange/bitfinex.js:190-210)

## Rate Limiting and Queue Management

To prevent rate limit issues, the bot implements queue systems for API requests:

```javascript
// Queue implementation
constructor() {
  this.queue = new Queue({
    concurrent: 1,
    interval: 1120, // every seconds; include some random ms
    start: true
  });

  this.queue2 = new Queue({
    concurrent: 2,
    interval: 1120,
    start: true
  });

  this.queue3 = new Queue({
    concurrent: 2,
    interval: 1180,
    start: true
  });
}
```

Different exchange implementations use these queues for different purposes:
- Candlestick imports
- Order updates
- Position synchronization
- Balance updates

Sources:
- [src/utils/queue.js:3-35](src/utils/queue.js:3-35)
- [src/exchange/binance.js:100-121](src/exchange/binance.js:100-121)
- [src/exchange/bybit.js:102-122](src/exchange/bybit.js:102-122)

## Adding a New Exchange

To add a new exchange, you need to create a class that implements all the required methods of the exchange interface. The minimum requirements include:

1. **Core Exchange Methods**:
   - `getName()`: Return exchange identifier
   - `start(config, symbols)`: Initialize exchange connection
   - `order(order)`: Place a new order
   - `cancelOrder(id)`: Cancel an existing order
   - `getOrders()`: Get all open orders
   - `getPositions()`: Get all open positions

2. **Price and Amount Calculation**:
   - `calculatePrice(price, symbol)`: Adjust price to exchange tick size
   - `calculateAmount(amount, symbol)`: Adjust amount to exchange lot size

3. **Order Type Conversion**:
   - Convert internal order types to exchange-specific formats
   - Map exchange order status to internal representation

4. **WebSocket Management**:
   - Establish and maintain WebSocket connections
   - Process ticker, trade, and order events

5. **Position and Balance Tracking**:
   - Maintain internal position and balance state
   - Synchronize with exchange periodically

The key to a successful exchange integration is proper order and position state management, as well as reliable event processing from WebSockets with REST API fallbacks.

Sources:
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)

---

