<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 4 Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchange/exchangeUtils.js](exchange/exchangeUtils.js)
- [exchange/gekkoBroker.js](exchange/gekkoBroker.js)
- [exchange/orders/order.js](exchange/orders/order.js)
- [exchange/orders/sticky.js](exchange/orders/sticky.js)
- [exchange/wrappers/binance.js](exchange/wrappers/binance.js)
- [exchange/wrappers/bitfinex.js](exchange/wrappers/bitfinex.js)
- [exchange/wrappers/coinfalcon.js](exchange/wrappers/coinfalcon.js)
- [exchange/wrappers/gdax.js](exchange/wrappers/gdax.js)
- [exchange/wrappers/poloniex.js](exchange/wrappers/poloniex.js)
- [importers/exchanges/bitfinex.js](importers/exchanges/bitfinex.js)
- [importers/exchanges/kraken.js](importers/exchanges/kraken.js)

</details>



This page explains how Gekko interfaces with cryptocurrency exchanges to access market data and execute trades. We'll cover the architecture, components, and functionality of the exchange integration system. For specific information about creating trading strategies, see [Trading Strategies](#5).

## Overview

Gekko's exchange integration system provides a unified interface to interact with various cryptocurrency exchanges. The system is designed to abstract the differences between exchange APIs, allowing the core Gekko functionality to work seamlessly across different exchanges.

The exchange integration system has two main functions:
1. **Market Data Retrieval** - Fetching current prices, historical trades, and account information
2. **Trade Execution** - Creating, managing, and monitoring orders on exchanges

Sources: [exchange/gekkoBroker.js:1-43](), [exchange/exchangeUtils.js]()

## Exchange Integration Architecture

The following diagram illustrates the main components of Gekko's exchange integration system:

```mermaid
classDiagram
    class GekkoBroker {
        -api
        -portfolio
        -orders
        +createOrder()
        +sync()
        +setTicker()
        +isValidOrder()
    }
    
    class Exchange {
        <<interface>>
        +getCapabilities() static
        +getTrades()
        +getTicker()
        +getFee()
        +getPortfolio()
        +buy()
        +sell()
        +getOrder()
        +checkOrder()
        +cancelOrder()
        +roundPrice()
        +roundAmount()
    }
    
    class Order {
        +create()
        +cancel()
        +moveLimit()
        +moveAmount()
    }
    
    class StickyOrder {
        -market
        -capabilities
        -price
        -limit
        +create()
        +calculatePrice()
        +checkOrder()
        +move()
    }
    
    class PortfolioManager {
        -balances
        +setFee()
        +setBalances()
    }

    GekkoBroker o-- Exchange : uses
    GekkoBroker o-- PortfolioManager : manages
    GekkoBroker o-- Order : creates
    Order <|-- StickyOrder : extends
    Exchange <|-- BinanceExchange : implements
    Exchange <|-- BitfinexExchange : implements
    Exchange <|-- GDAXExchange : implements
    Exchange <|-- PoloniexExchange : implements
```

Sources: [exchange/gekkoBroker.js](), [exchange/orders/sticky.js](), [exchange/wrappers/binance.js]()

## Exchange Interface

Gekko defines a standard interface that all exchange integrations must implement. This interface ensures that Gekko can interact with different exchanges in a consistent manner.

```mermaid
classDiagram
    class Exchange {
        <<interface>>
        +getCapabilities() static
        +getTrades(since, callback, descending)
        +getTicker(callback)
        +getFee(callback)
        +getPortfolio(callback)
        +buy(amount, price, callback)
        +sell(amount, price, callback)
        +getOrder(order, callback)
        +checkOrder(order, callback)
        +cancelOrder(order, callback)
        +roundPrice(price)
        +roundAmount(amount)
        +isValidPrice(price)*
        +isValidLot(price, amount)*
        +outbidPrice(price, isUp)*
    }

    note for Exchange "Methods marked with * are optional"
    
    class BinanceExchange {
        +key
        +secret
        +currency
        +asset
        +pair
        +market
        +handleResponse()
    }
    
    class PoloniexExchange {
        +key
        +secret
        +currency
        +asset
        +pair
        +processResponse()
    }
    
    class GDAXExchange {
        +key
        +secret
        +passphrase
        +post_only
        +processResponse()
    }
    
    Exchange <|-- BinanceExchange : implements
    Exchange <|-- PoloniexExchange : implements
    Exchange <|-- GDAXExchange : implements
```

Sources: [exchange/wrappers/binance.js](), [exchange/wrappers/poloniex.js](), [exchange/wrappers/gdax.js]()

### Key Exchange Methods

Each exchange wrapper must implement these core methods:

| Method | Purpose |
|--------|---------|
| `getTrades` | Fetches historical trade data |
| `getTicker` | Gets current market price (bid/ask) |
| `getFee` | Retrieves trading fees |
| `getPortfolio` | Gets account balances |
| `buy`/`sell` | Places buy or sell orders |
| `getOrder` | Retrieves information about an order |
| `checkOrder` | Checks the status of an order |
| `cancelOrder` | Cancels an open order |
| `roundPrice`/`roundAmount` | Handles exchange-specific rounding |

Sources: [exchange/wrappers/binance.js:137-529](), [exchange/wrappers/poloniex.js:67-533]()

## GekkoBroker

GekkoBroker is the central component that manages all communication with exchanges. It provides a high-level API for the rest of Gekko to interact with exchanges.

```mermaid
flowchart TD
    subgraph "GekkoBroker"
        GB["GekkoBroker\nClass"]
        PM["PortfolioManager"]
        Orders["Order Management"]
    end
    
    subgraph "Exchange Wrapper"
        EW["Exchange Wrapper\n(e.g., Binance)"]
        API["Exchange API\nClient"]
    end
    
    subgraph "Trading Logic"
        TL["Trading Logic"]
    end
    
    TL --> GB
    GB --> PM
    GB --> Orders
    GB --> EW
    EW --> API
    API --> Exchange["Exchange\n(External)"]
```

Sources: [exchange/gekkoBroker.js:24-178]()

### Initialization and Configuration

When initializing GekkoBroker, you provide a configuration object specifying the exchange, API credentials, and market details:

```javascript
// Example configuration
const config = {
  exchange: 'binance',
  currency: 'USDT',
  asset: 'BTC',
  key: 'your-api-key',
  secret: 'your-api-secret',
  // Additional exchange-specific options
};

const broker = new GekkoBroker(config);
```

The broker then loads the appropriate exchange wrapper and sets up the portfolio manager if trading capabilities are required.

Sources: [exchange/gekkoBroker.js:24-73]()

### Order Creation and Management

GekkoBroker provides methods to create different types of orders:

```javascript
// Create a sticky order (an order that "sticks" to the best bid/ask)
const order = broker.createOrder('sticky', 'buy', amount, {
  limit: limitPrice,
  outbid: true
});

// Listen for order events
order.on('filled', () => console.log('Order filled!'));
order.on('error', (error) => console.error('Order error:', error));
```

Sources: [exchange/gekkoBroker.js:136-168](), [exchange/orders/sticky.js:23-50]()

## Order System

Gekko implements a sophisticated order system to handle the complexities of trading on cryptocurrency exchanges.

### Order States

Orders in Gekko can be in one of several states:

```mermaid
stateDiagram-v2
    [*] --> INITIALIZING
    INITIALIZING --> SUBMITTED: submit()
    SUBMITTED --> OPEN: order created
    OPEN --> CHECKING: checkOrder()
    CHECKING --> CHECKED: response received
    CHECKED --> OPEN: still open
    CHECKED --> FILLED: fully executed
    CHECKED --> CANCELLED: cancelled externally
    OPEN --> MOVING: move()
    MOVING --> OPEN: moved successfully
    OPEN --> CANCELLED: cancel()
    CANCELLED --> [*]
    FILLED --> [*]
```

Sources: [exchange/orders/sticky.js](), [exchange/orders/order.js]()

### StickyOrder

The `StickyOrder` class is a special type of order that "sticks" to the current best bid or ask price in the market. It can automatically adjust its price to ensure it gets filled.

```mermaid
sequenceDiagram
    participant User
    participant StickyOrder
    participant Exchange
    
    User->>StickyOrder: create(side, amount, {limit, outbid})
    StickyOrder->>Exchange: getTicker()
    Exchange->>StickyOrder: ticker
    StickyOrder->>StickyOrder: calculatePrice(ticker)
    StickyOrder->>Exchange: buy/sell(amount, price)
    Exchange->>StickyOrder: orderId
    StickyOrder->>StickyOrder: scheduleNextCheck()
    
    loop Every checkInterval
        StickyOrder->>Exchange: checkOrder(orderId)
        Exchange->>StickyOrder: status
        alt Order still open
            StickyOrder->>Exchange: getTicker()
            Exchange->>StickyOrder: ticker
            alt Price has changed
                StickyOrder->>Exchange: cancelOrder(orderId)
                Exchange->>StickyOrder: cancelled
                StickyOrder->>StickyOrder: calculatePrice(ticker)
                StickyOrder->>Exchange: buy/sell(amount, price)
                Exchange->>StickyOrder: newOrderId
            end
        else Order filled
            StickyOrder->>User: emit('filled')
        end
    end
```

Sources: [exchange/orders/sticky.js:23-96](), [exchange/orders/sticky.js:144-245]()

## Error Handling and Retry Mechanism

Gekko implements a robust error handling and retry mechanism to deal with the instability often encountered when interacting with exchange APIs.

### Recoverable vs. Fatal Errors

Errors are classified as either recoverable or fatal:

```mermaid
flowchart TD
    E["Error Occurs"] --> C{"Is Recoverable?"}
    C -->|Yes| R["Retry Operation"]
    C -->|No| F["Return Fatal Error"]
    R --> S{"Success?"}
    S -->|Yes| D["Return Data"]
    S -->|No| C
```

Sources: [exchange/exchangeUtils.js:7-48](), [exchange/wrappers/binance.js:74-135]()

### Retry Logic

The retry mechanism uses exponential backoff to avoid overwhelming exchanges with requests:

```javascript
const retry = (options, checkFn, callback) => {
  // Default options for retry
  options = options || {
    retries: 100,
    factor: 1.2,
    minTimeout: 1000,
    maxTimeout: 4000
  };
  
  // Create retry operation
  const operation = retry.operation(options);
  
  // Attempt the operation
  operation.attempt(() => {
    checkFn((err, result) => {
      // If no error, return the result
      if (!err) return callback(undefined, result);
      
      // Handle different types of errors
      if (err.notFatal) {
        return operation.retry(err);
      }
      
      // Return fatal error
      callback(err, result);
    });
  });
};
```

Sources: [exchange/exchangeUtils.js:7-48]()

## Exchange-Specific Implementations

Each exchange has its own implementation that handles the unique aspects of that exchange's API. Here's an example of how the Binance implementation handles ticker retrieval:

```javascript
Trader.prototype.getTicker = function(callback) {
  const setTicker = (err, data) => {
    if (err)
      return callback(err);

    var result = _.find(data, ticker => ticker.symbol === this.pair);

    if(!result)
      return callback(new Error(`Market ${this.pair} not found on Binance`));

    var ticker = {
      ask: parseFloat(result.askPrice),
      bid: parseFloat(result.bidPrice),
    };

    callback(undefined, ticker);
  };

  const handler = cb => this.binance._makeRequest({}, this.handleResponse('getTicker', cb), 'api/v1/ticker/allBookTickers');
  retry(undefined, handler, setTicker);
};
```

Sources: [exchange/wrappers/binance.js:237-257]()

## Adding New Exchanges

To add support for a new exchange, you need to create a new wrapper that implements the Exchange interface.

### Exchange Capabilities

Each exchange wrapper must provide a static `getCapabilities()` method that returns information about what the exchange supports:

```javascript
Trader.getCapabilities = function() {
  return {
    name: 'Exchange Name',
    slug: 'exchange_slug',
    currencies: ['USD', 'USDT', 'BTC', ...],
    assets: ['BTC', 'ETH', 'LTC', ...],
    markets: [
      { pair: ['USD', 'BTC'], minimalOrder: { amount: 0.001, price: 0.01, order: 1 } },
      // ...
    ],
    requires: ['key', 'secret'],
    providesHistory: 'date',
    providesFullHistory: true,
    tid: 'tid',
    tradable: true,
    gekkoBroker: 0.6
  };
};
```

Sources: [exchange/wrappers/binance.js:513-527](), [exchange/wrappers/poloniex.js:516-530]()

### Required Methods

To create a new exchange implementation, you must implement all the required methods of the Exchange interface:

| Method | Description |
|--------|-------------|
| `getTrades` | Fetch historical trades for backtesting |
| `getTicker` | Get current bid/ask prices |
| `getFee` | Get trading fees for the exchange |
| `getPortfolio` | Get account balances |
| `buy` | Place a buy order |
| `sell` | Place a sell order |
| `getOrder` | Get details about a specific order |
| `checkOrder` | Check if an order is still open |
| `cancelOrder` | Cancel an open order |
| `roundPrice` | Round price according to exchange rules |
| `roundAmount` | Round amount according to exchange rules |

Sources: [exchange/wrappers/binance.js](), [exchange/wrappers/poloniex.js]()

## Error Handling Best Practices

When implementing exchange wrappers, follow these best practices for error handling:

1. **Identify recoverable errors** - Network issues, rate limiting, and temporary exchange problems should be marked as recoverable
2. **Use consistent error formats** - Normalize different exchange error formats into a standard format
3. **Implement retry logic** - Use the retry utility for all API calls
4. **Log relevant information** - Log meaningful error messages to aid debugging

Example from Binance wrapper:

```javascript
const recoverableErrors = [
  'SOCKETTIMEDOUT',
  'TIMEDOUT',
  'CONNRESET',
  'CONNREFUSED',
  'NOTFOUND',
  'Error -1021',
  'Response code 429',
  'Response code 5',
  'Response code 403',
  'ETIMEDOUT',
  'EHOSTUNREACH',
  'EAI_AGAIN',
  'ENETUNREACH'
];

// In handleResponse method
if(includes(error.message, recoverableErrors)) {
  error.notFatal = true;
}
```

Sources: [exchange/wrappers/binance.js:74-89](), [exchange/wrappers/binance.js:98-134]()

## Conclusion

Gekko's exchange integration system provides a flexible and robust way to interact with cryptocurrency exchanges. By abstracting the differences between exchanges behind a common interface, Gekko can support many exchanges while keeping its core trading logic clean and exchange-agnostic.

For information on adding new exchanges, see [Adding New Exchanges](#10.1).

---

