<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 10 Development and Customization · fetched 2026-11-12 -->

# Development and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc](.eslintrc)
- [.prettierrc](.prettierrc)
- [README.md](README.md)
- [conf.json.dist](conf.json.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/dict/ticker.js](src/dict/ticker.js)
- [src/modules/http.js](src/modules/http.js)
- [src/modules/order/order_executor.js](src/modules/order/order_executor.js)
- [src/modules/services.js](src/modules/services.js)
- [src/utils/instance_util.js](src/utils/instance_util.js)

</details>



This guide provides detailed information for developers who want to extend or customize the Crypto Trading Bot. It covers how to set up a development environment, implement custom trading strategies, add new exchange integrations, customize order management, and extend the web interface.

For information about general system architecture, see [Core Architecture](#3). For exchange-specific implementation details, see [Exchange Integrations](#4).

## System Architecture for Developers

Understanding the system architecture is essential for effective customization. The Crypto Trading Bot uses a service locator pattern to manage dependencies and provide access to various services.

```mermaid
graph TD
    subgraph "Core Infrastructure"
        serviceLocator["ServiceLocator<br>(modules/services.js)"]
        config["Configuration<br>(conf.json/instance.js)"]
        db["SQLite Database<br>(bot.db)"]
    end
    
    subgraph "Customizable Components"
        stratManager["StrategyManager<br>(strategy/strategy_manager.js)"]
        strategies["Trading Strategies<br>(var/strategies/*)"]
        exManager["ExchangeManager<br>(exchange/exchange_manager.js)"]
        exchanges["Exchange Adapters<br>(exchange/*)"]
        orderExec["OrderExecutor<br>(order/order_executor.js)"]
        watchdogs["Watchdogs<br>(order/watchdog/*)"]
        http["HTTP Server<br>(http.js)"]
    end
    
    serviceLocator --> stratManager
    serviceLocator --> exManager
    serviceLocator --> orderExec
    serviceLocator --> http
    
    stratManager --> strategies
    exManager --> exchanges
    orderExec --> watchdogs
    
    config --> serviceLocator
    db --> serviceLocator
```

Sources: [src/modules/services.js](). [README.md]()

## Development Environment Setup

### Prerequisites

- Node.js (version 20.0 or higher, as specified in `package.json`)
- npm 
- SQLite3

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/Haehnchen/crypto-trading-bot.git
   cd crypto-trading-bot
   ```

2. Install all dependencies (including dev dependencies):
   ```bash
   npm install
   ```
   
3. Create configuration files:
   ```bash
   cp conf.json.dist conf.json
   cp instance.js.dist instance.js
   ```
   
4. Initialize the database:
   ```bash
   sqlite3 bot.db < bot.sql
   ```

5. Start the bot:
   ```bash
   npm start
   ```

### Development Tools

The codebase includes several development tools:

| Tool | Configuration File | Purpose |
|------|-------------------|---------|
| ESLint | `.eslintrc` | Code linting |
| Prettier | `.prettierrc` | Code formatting |
| Mocha | `package.json` | Testing framework |

Sources: [package.json:93-105](), [.eslintrc](), [.prettierrc]()

## Implementing Custom Trading Strategies

Custom strategies are the most common extension point in the Crypto Trading Bot. They analyze market data and generate trading signals.

### Strategy Location and Discovery

Place custom strategies in the `var/strategies` directory:

```
var/strategies/
├── my_strategy.js
├── my_strategy_folder/
│   └── my_strategy.js
└── subfolder/
    └── another_strategy/
        └── another_strategy.js
```

Strategies are automatically discovered and loaded by the `StrategyManager` from `src/modules/strategy/strategy_manager.js`.

### Strategy Interface

A custom strategy class must implement the following methods:

```mermaid
classDiagram
    class TradingStrategy {
        +getName() string
        +buildIndicator(indicatorBuilder, options) void
        +period(symbols, options) string
        +getOptions() object
        +getTaIncludes() array
        +getLookbackSize() number
        +executeStrategy(indicatorPeriod, options) object
    }
```

| Method | Purpose |
|--------|---------|
| `getName()` | Returns the unique strategy name |
| `buildIndicator()` | Configures required technical indicators |
| `period()` | Returns the candle timeframe (e.g., '15m') |
| `getOptions()` | Returns default configuration options |
| `getTaIncludes()` | Lists required technical indicators |
| `getLookbackSize()` | Returns number of candles needed for calculation |
| `executeStrategy()` | Contains the actual trading logic |

Sources: [README.md:210-222]()

### Strategy Example

Here's a simplified example of a custom RSI strategy:

```javascript
// var/strategies/my_rsi_strategy.js
module.exports = class MyRsiStrategy {
  getName() {
    return 'my_rsi_strategy';
  }

  buildIndicator(indicatorBuilder, options) {
    indicatorBuilder.add('rsi', 'rsi', options.period, {
      length: options.rsi_length
    });
  }

  period(symbols, options) {
    return options.period || '15m';
  }

  getOptions() {
    return {
      period: '15m',
      rsi_length: 14,
      oversold: 30,
      overbought: 70
    };
  }

  getTaIncludes() {
    return ['rsi'];
  }

  getLookbackSize() {
    return 20;
  }

  executeStrategy(indicatorPeriod, options) {
    const currentValues = indicatorPeriod.getLatestIndicators();
    
    if (!currentValues.rsi) {
      return;
    }

    const rsiValue = currentValues.rsi.slice(-1)[0];
    const currentPrice = indicatorPeriod.getPrice();

    // Go long when RSI is oversold
    if (rsiValue < options.oversold) {
      return {
        signal: 'long',
        rsi: rsiValue,
        price: currentPrice
      };
    }

    // Go short when RSI is overbought
    if (rsiValue > options.overbought) {
      return {
        signal: 'short',
        rsi: rsiValue,
        price: currentPrice
      };
    }

    return {
      signal: 'none',
      rsi: rsiValue
    };
  }
};
```

### Using Your Strategy

Configure your strategy in `instance.js`:

```javascript
c.symbols.push({
  symbol: 'BTCUSDT',
  exchange: 'binance_futures',
  periods: ['1m', '15m', '1h'],
  trade: {
    currency_capital: 10,
    strategies: [
      {
        strategy: 'my_rsi_strategy', // Your strategy name
        interval: '15m',
        options: {
          period: '15m',
          rsi_length: 14,
          oversold: 30,
          overbought: 70
        }
      }
    ]
  }
});
```

Sources: [README.md:305-322](), [README.md:333-362]()

## Extending Exchange Integrations

The Crypto Trading Bot uses an adapter pattern for exchange integrations. You can add support for new exchanges by implementing the exchange interface.

### Exchange Interface Architecture

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +getName() string
        +order(order) ExchangeOrder
        +updateOrder(id, order) ExchangeOrder
        +cancelOrder(id) ExchangeOrder
        +getPositions() array
        +getOrders() array
        +getTickers() array
    }
    
    class ExchangeManager {
        +get(name) ExchangeInterface
        +all() array
        +getPosition(exchange, symbol) Position
    }
    
    ExchangeManager --> ExchangeInterface : manages
    
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- Bybit
    ExchangeInterface <|-- BitfinexPro
    ExchangeInterface <|-- CoinbasePro
    ExchangeInterface <|-- CustomExchange
```

Sources: [src/modules/services.js:414-414](), [src/modules/services.js:618-699]()

### Creating a New Exchange Adapter

1. Create a new file in `src/exchange/` (e.g., `my_exchange.js`)
2. Implement the exchange interface
3. Register it in `src/modules/services.js`

Example exchange adapter skeleton:

```javascript
const Ticker = require('../dict/ticker');
const ExchangeOrder = require('../dict/exchange_order');
const Position = require('../dict/position');

module.exports = class MyExchange {
  constructor(eventEmitter, logger, requestClient) {
    this.eventEmitter = eventEmitter;
    this.logger = logger;
    this.requestClient = requestClient;
    this.positions = {};
    this.orders = {};
    this.tickers = {};
  }

  getName() {
    return 'my_exchange';
  }

  async order(order) {
    // Implement order creation
    // Must return an ExchangeOrder object
  }

  async updateOrder(id, order) {
    // Implement order update
  }

  async cancelOrder(id) {
    // Implement order cancellation
  }

  async getPositions() {
    // Return array of Position objects
  }

  async getOrders() {
    // Return array of ExchangeOrder objects
  }

  async getTickers() {
    // Return exchange tickers
  }
}
```

### Adding Your Exchange to the System

Register your new exchange adapter in the `getExchanges` method in `src/modules/services.js`:

```javascript
getExchanges: function() {
  if (exchanges) {
    return exchanges;
  }

  return (exchanges = [
    // ... existing exchanges
    new MyExchange(
      this.getEventEmitter(),
      this.getLogger(),
      this.getRequestClient()
    ),
    new Noop()
  ]);
}
```

Sources: [src/modules/services.js:613-699]()

## Customizing Order Management

The order management system handles order creation, execution, and risk management.

### OrderExecutor Customization

The `OrderExecutor` class (`src/modules/order/order_executor.js`) is responsible for:

```mermaid
graph TD
    subgraph "OrderExecutor Methods"
        execute["executeOrder()"]
        adjust["adjustOpenOrdersPrice()"]
        createAdj["createAdjustmentOrder()"]
        getPrice["getCurrentPrice()"]
        cancel["cancelOrder()"]
    end
    
    execute --> createAdj
    adjust --> getPrice
    createAdj --> getPrice
```

Key methods you might want to customize:

| Method | Purpose |
|--------|---------|
| `executeOrder()` | Executes an order on an exchange |
| `adjustOpenOrdersPrice()` | Keeps orders at optimal prices |
| `createAdjustmentOrder()` | Creates price-adjusted orders |
| `getCurrentPrice()` | Gets current market price |

Sources: [src/modules/order/order_executor.js:178-182](), [src/modules/order/order_executor.js:22-149](), [src/modules/order/order_executor.js:292-300](), [src/modules/order/order_executor.js:310-352]()

### Custom Watchdogs

Watchdogs monitor positions and implement risk management strategies. To create a custom watchdog:

1. Create a new file in `src/modules/order/watchdog/` (e.g., `my_watchdog.js`)
2. Implement the watchdog interface
3. Configure it in `instance.js`

Example watchdog interface:

```javascript
module.exports = class MyWatchdog {
  constructor(exchange, symbol, options, logger) {
    this.exchange = exchange;
    this.symbol = symbol;
    this.options = options;
    this.logger = logger;
  }

  getName() {
    return 'my_watchdog';
  }

  async check(position) {
    // Implement your risk management logic
    // Return order modifications if needed
  }
};
```

Configuration in `instance.js`:

```javascript
c.symbols.push({
  // ... symbol config
  watchdogs: [
    {
      name: 'my_watchdog',
      param1: 0.5,
      param2: 1.5
    }
  ]
});
```

Sources: [README.md:235-254]()

## Web Interface Customization

The web interface is built with Express.js and Twig templates. You can extend it with new routes and views.

### HTTP Server Structure

```mermaid
graph LR
    subgraph "HTTP Module"
        init["start()"]
        routes["Route Handlers"]
        templates["Twig Templates"]
        middleware["Middleware"]
    end
    
    init --> middleware
    init --> routes
    routes --> templates
```

The HTTP server is defined in `src/modules/http.js` and includes:

1. Route handlers for different pages
2. Twig template rendering
3. API endpoints for data access
4. Authentication middleware

Sources: [src/modules/http.js:10-402]()

### Adding a New Route

To add a new page to the web interface:

1. Add a route handler in `src/modules/http.js`
2. Create a Twig template in `templates/`

Example route handler:

```javascript
// In src/modules/http.js
app.get('/my-custom-page', (req, res) => {
  res.render('../templates/my_custom_page.html.twig', {
    title: 'My Custom Page',
    data: myCustomData
  });
});
```

### Creating a Twig Template

Create your template in the `templates` directory:

```html
<!-- templates/my_custom_page.html.twig -->
{% extends './layout.html.twig' %}

{% block content %}
  <h1>{{ title }}</h1>
  
  <div class="card">
    <div class="card-header">
      <h5>Custom Data</h5>
    </div>
    <div class="card-body">
      <table class="table">
        <thead>
          <tr>
            <th>Field 1</th>
            <th>Field 2</th>
          </tr>
        </thead>
        <tbody>
          {% for item in data %}
            <tr>
              <td>{{ item.field1 }}</td>
              <td>{{ item.field2 }}</td>
            </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
{% endblock %}
```

Sources: [src/modules/http.js:93-166]()

## Testing and Debugging

### Unit Testing

The bot uses Mocha for testing. Run tests with:

```bash
npm test
```

Create your tests in the `test` directory following the existing patterns.

### Backtesting Strategies

Test your strategies with historical data:

1. Web interface: Navigate to `/backtest`
2. Command line:
   ```bash
   node index.js backtest --strategy=my_strategy --exchange=binance --symbol=BTCUSDT --period=15m --hours=48
   ```

Sources: [package.json:89-89](), [src/modules/http.js:97-141]()

### Logging

The bot uses Winston for logging. In your custom code, use:

```javascript
this.logger.debug('Debug information');
this.logger.info('Information message');
this.logger.error('Error message', { details: errorObject });
```

Logs are stored in `var/log/log.log` and viewable in the web interface at `/logs`.

Sources: [src/modules/services.js:302-340](), [src/modules/http.js:167-169]()

## Helper Utilities

The codebase includes several helper utilities for common tasks:

### Instance Utilities

The `instance_util.js` file provides helper functions for initializing pairs from exchanges:

```javascript
// Example: Load all USDT pairs from Binance
const instanceUtil = require('./src/utils/instance_util');

module.exports = async () => {
  const pairs = await instanceUtil.binanceInitUsdT(pair => {
    // Customize each pair configuration
    return pair;
  });
  
  return {
    symbols: pairs
  };
};
```

This is useful for automatically loading trading pairs without hardcoding them.

Sources: [src/utils/instance_util.js:1-749]()

### Technical Analysis Utilities

The system includes built-in technical analysis utilities:

1. Use native indicators from `technicalindicators`, `talib`, and `tulind` libraries
2. Access indicators through the `ta` service
3. Create custom technical analysis logic in your strategies

## Best Practices

1. **Follow the Service Locator Pattern**: Access services through `modules/services.js`
2. **Keep Custom Code Separate**: Place custom strategies, exchange adapters, and watchdogs in separate files
3. **Use Configuration over Code**: Prefer configuration in `conf.json` and `instance.js` over hardcoding values
4. **Handle API Errors**: Exchange APIs can fail; always implement proper error handling
5. **Test Thoroughly**: Backtest strategies with different market conditions before live deployment
6. **Monitor Memory Usage**: Watch for memory leaks in long-running instances
7. **Use Dependency Injection**: Pass dependencies to your custom classes via constructor
8. **Document Your Code**: Add comments explaining your custom logic

Sources: [README.md:386-386](), [README.md:201-209]()