<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 10 Extending Gekko · fetched 2026-11-12 -->

# Extending Gekko

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pipeline.js](core/pipeline.js)
- [docs/commandline/plugins.md](docs/commandline/plugins.md)
- [docs/extending/add_a_plugin.md](docs/extending/add_a_plugin.md)
- [docs/extending/add_an_exchange.md](docs/extending/add_an_exchange.md)
- [docs/internals/architecture.md](docs/internals/architecture.md)
- [docs/internals/gekko_ui.md](docs/internals/gekko_ui.md)
- [docs/introduction/about_gekko.md](docs/introduction/about_gekko.md)
- [docs/strategies/creating_a_strategy.md](docs/strategies/creating_a_strategy.md)
- [docs/strategies/introduction.md](docs/strategies/introduction.md)
- [web/routes/baseConfig.js](web/routes/baseConfig.js)

</details>



This document provides technical guidance on how to extend and customize Gekko's functionality. Gekko's modular, event-driven architecture allows for three primary extension points: adding support for new exchanges, creating custom trading strategies, and developing plugins for additional functionality. For information about Gekko's core architecture, see [Core Architecture](#3).

## Extension Architecture Overview

Gekko is designed with extensibility in mind through a modular architecture that separates market data acquisition, analysis, and action components.

### Gekko's Extension Points

```mermaid
flowchart TB
    subgraph "Gekko Core"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["GekkoStream"]
    end
    
    subgraph "Extension Points"
        ExchangeWrappers["Exchange Wrappers\n(Add new exchanges)"]
        Strategies["Trading Strategies\n(Custom trading logic)"]
        Plugins["Plugins\n(Additional functionality)"]
    end
    
    Pipeline --> Market
    Market --> GekkoStream
    
    Market <--> ExchangeWrappers
    GekkoStream <--> Strategies
    GekkoStream <--> Plugins
```

The diagram above illustrates how extension points integrate with Gekko's core architecture:

1. **Exchange Wrappers** - Connect to cryptocurrency exchanges to get market data and execute trades
2. **Trading Strategies** - Implement trading logic to analyze market data and generate trading signals
3. **Plugins** - Add additional functionality like notifications, data storage, or visualization

Sources: [core/pipeline.js:11-22](), [docs/internals/architecture.md:1-15]()

## Adding Exchange Support

To add support for a new cryptocurrency exchange, you need to create an exchange wrapper that implements the required methods for interacting with the exchange API.

### Exchange Wrapper Implementation

```mermaid
classDiagram
    class ExchangeWrapper {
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
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
    }
    
    class YourExchangeImplementation {
        -credentials
        -baseUrls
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
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
    }
    
    ExchangeWrapper <|-- YourExchangeImplementation
```

### Implementation Steps

1. Create a new file in `gekko/exchange/wrappers/[exchange-name].js`
2. Implement all required methods as shown in the diagram
3. Export the exchange capabilities through `getCapabilities()`

The exchange wrapper must implement these core methods:

| Method | Purpose | Required for |
|--------|---------|-------------|
| getTrades | Fetch historical trade data | Paper trading/backtesting |
| getTicker | Get current market price | Live trading |
| getFee | Get exchange fee structure | Live trading |
| getPortfolio | Get current assets and balances | Live trading |
| buy/sell | Create market orders | Live trading |
| getOrder | Get order details | Live trading |
| checkOrder | Check order status | Live trading |
| cancelOrder | Cancel an existing order | Live trading |
| roundPrice/roundAmount | Format values according to exchange requirements | Live trading |

### Error Handling

Exchange wrappers must implement proper error handling, including:
- Retrying temporary failures (network issues, exchange overload)
- Properly indicating fatal errors (invalid API keys, insufficient funds)
- Using the retry helper for implementing exponential backoff strategies

### Exchange Capabilities

The `getCapabilities()` static method must return an object with exchange metadata:

```javascript
{
  name: 'Exchange Name',
  slug: 'exchange-slug',
  currencies: ['USD', 'EUR'],
  assets: ['BTC', 'ETH'],
  markets: [
    { pair: ['USD', 'BTC'], minimalOrder: { amount: 0.001, unit: 'asset' } }
  ],
  requires: ['key', 'secret'],
  fetchTimespan: 60,
  tid: 'tid',
  tradable: true,
  gekkoBroker: '0.6.2'
}
```

Sources: [docs/extending/add_an_exchange.md:3-182]()

## Creating Trading Strategies

Trading strategies are the core of Gekko's decision-making process. They analyze market data and generate buy/sell signals.

### Strategy Implementation Structure

```mermaid
flowchart TB
    subgraph "Strategy Lifecycle"
        Init["init()\nInitialize strategy\nRegister indicators"]
        Update["update(candle)\nProcess new market data\nUpdate indicators"]
        Check["check(candle)\nAnalyze indicators\nGenerate advice"]
        Log["log()\nOutput debug info"]
        End["end()\nFinalize (backtest only)"]
    end
    
    subgraph "Indicator Support"
        NativeIndicators["Native Indicators"]
        TALibIndicators["TA-Lib Indicators"]
        TulipIndicators["Tulip Indicators"]
    end
    
    subgraph "Trading Signals"
        AdviceEngine["this.advice()\nSignal long/short positions"]
    end
    
    Init --> Update
    Update --> Check
    Check --> Log
    Check --> AdviceEngine
    
    Init --> NativeIndicators
    Init --> TALibIndicators
    Init --> TulipIndicators
    
    NativeIndicators --> Update
    TALibIndicators --> Update
    TulipIndicators --> Update
```

### Strategy Boilerplate

To create a new trading strategy:

1. Create a file in `gekko/strategies/[strategy-name].js`
2. Implement the required methods:

```javascript
var strat = {};

// Initialize strategy and register indicators
strat.init = function() {
  this.requiredHistory = 5; // Candles needed before advice
  this.addIndicator('macd', 'MACD', { short: 10, long: 21, signal: 9 });
};

// Process new candle data
strat.update = function(candle) {
  // Update internal state
};

// Debug output when debug flag is on
strat.log = function() {
  // Log debug information
};

// Generate trading advice based on indicators
strat.check = function(candle) {
  // Analyze indicators and generate advice
  this.advice({ direction: 'long' }); // or 'short'
};

// Optional: execute code after backtest completion
strat.end = function() {
  // Clean up or generate final statistics
};

module.exports = strat;
```

### Using Indicators

Strategies can use three types of indicators:

1. **Native indicators**:
   ```javascript
   this.addIndicator('name', 'type', parameters);
   ```

2. **TA-lib indicators**:
   ```javascript
   this.addTalibIndicator('name', 'type', parameters);
   ```

3. **Tulip indicators**:
   ```javascript
   this.addTulipIndicator('name', 'type', parameters);
   ```

### Strategy Parameters

Custom strategy parameters can be configured in `config/strategies/[strategy-name].js`:

```javascript
config.custom = {
  my_parameter: 10
};
```

Access parameters in the strategy:

```javascript
this.settings.my_parameter
```

Sources: [docs/strategies/creating_a_strategy.md:1-199](), [docs/strategies/introduction.md:1-194]()

## Developing Plugins

Plugins extend Gekko's functionality by responding to events in the system. They can add features like notifications, data storage, or custom analysis.

### Plugin System Architecture

```mermaid
flowchart LR
    subgraph "Gekko Core"
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
        EventSystem["Event System"]
    end
    
    subgraph "Plugin Categories"
        direction TB
        InputPlugins["Input Plugins\n(candle data)"]
        ProcessingPlugins["Processing Plugins\n(analysis/trading)"]
        OutputPlugins["Output Plugins\n(notifications/storage)"]
    end
    
    subgraph "Events"
        MarketEvents["Market Events\n(candles, trades)"]
        AdviceEvents["Advice Events\n(buy/sell signals)"]
        TradeEvents["Trade Events\n(order execution)"]
    end
    
    Pipeline --> GekkoStream
    GekkoStream --> EventSystem
    
    EventSystem --> MarketEvents
    EventSystem --> AdviceEvents
    EventSystem --> TradeEvents
    
    MarketEvents --> InputPlugins
    AdviceEvents --> ProcessingPlugins
    ProcessingPlugins --> OutputPlugins
    TradeEvents --> OutputPlugins
```

### Plugin Implementation Steps

To create a new plugin:

1. Create a file in `gekko/plugins/[plugin-name].js`
2. Implement a constructor function that handles relevant events
3. Register the plugin in `plugins.js`
4. Add configuration in `sample-config.js`

### Plugin Boilerplate

```javascript
var Plugin = function(config) {
  this.config = config;
};

// Handle the candle event
Plugin.prototype.processCandle = function(candle, callback) {
  // Process market data
  callback();
};

// Handle the advice event
Plugin.prototype.processAdvice = function(advice) {
  // Process trading signals
};

// Handle trade events
Plugin.prototype.processTrade = function(trade) {
  // Process executed trades
};

// Meta information about this plugin
Plugin.prototype.meta = {
  name: 'Plugin Name',
  description: 'Plugin description',
  slug: 'plugin-slug',
  async: true, // Whether callbacks are used
  emits: false, // Whether this plugin emits events
  greedy: false // Whether this plugin should run even if dependencies are disabled
};

module.exports = Plugin;
```

### Plugin Configuration

Add your plugin configuration to `sample-config.js`:

```javascript
config.pluginName = {
  enabled: true,
  // Additional plugin-specific settings
  setting1: 'value1',
  setting2: 'value2'
};
```

### Example Plugin Types

| Plugin Type | Purpose | Examples |
|-------------|---------|----------|
| Data Storage | Save market data | CandleWriter, MongoDB |
| Notifications | Alert users of events | Mailer, Telegram, Pushbullet |
| Trading | Execute orders | Trader, PaperTrader |
| Analysis | Analyze performance | PerformanceAnalyzer |
| UI | Visualize data | WebUI |

Sources: [docs/extending/add_a_plugin.md:1-38](), [docs/commandline/plugins.md:1-215]()

## Integration with Gekko Pipeline

The following diagram illustrates how extensions integrate with Gekko's pipeline system:

```mermaid
flowchart TB
    subgraph "Market Data Sources"
        Exchanges["Exchange APIs"]
        HistoricalData["Historical Data"]
    end
    
    subgraph "Gekko Core Pipeline"
        Market["Market Module"]
        Pipeline["Pipeline Manager"]
        GekkoStream["GekkoStream"]
    end
    
    subgraph "Extension Points"
        ExchangeWrappers["Exchange Wrappers"]
        TradingStrategies["Trading Strategies"]
        Plugins["Plugins"]
    end
    
    subgraph "Example Extensions"
        NewExchange["New Exchange Support"]
        CustomStrategy["Custom Strategy"]
        NotificationPlugin["Notification Plugin"]
        DataStoragePlugin["Data Storage Plugin"]
    end
    
    Exchanges --> ExchangeWrappers
    HistoricalData --> Market
    
    ExchangeWrappers --> Market
    Market --> Pipeline
    Pipeline --> GekkoStream
    
    GekkoStream --> TradingStrategies
    GekkoStream --> Plugins
    
    ExchangeWrappers --> NewExchange
    TradingStrategies --> CustomStrategy
    Plugins --> NotificationPlugin
    Plugins --> DataStoragePlugin
```

The pipeline system loads all enabled components and subscribes them to the appropriate events. Extensions are dynamically loaded and integrated into this event flow.

Sources: [core/pipeline.js:20-247]()

## Debugging and Testing Extensions

When developing extensions for Gekko, you can use the following approaches for testing:

1. **Paper Trading**: Test trading strategies with real market data but simulated orders
2. **Backtesting**: Test against historical data to evaluate performance
3. **Debug Logging**: Enable debug mode to see detailed logs of your extension's behavior

Configure these settings in your `config.js` file:

```javascript
config.debug = true; // Enable detailed logging
config.backtestResultExporter = {
  enabled: true,
  writeToDisk: true
}; // Export backtest results
```

Sources: [web/routes/baseConfig.js:1-104]()

## Common Extension Patterns

When extending Gekko, consider these best practices:

1. **Modularity**: Keep your extensions focused on a single responsibility
2. **Error Handling**: Implement robust error handling for external services
3. **Configuration**: Make your extensions configurable through Gekko's config system
4. **Event-Driven**: Design your extensions to work with Gekko's event system
5. **Asynchronous Processing**: Use callbacks or promises for asynchronous operations

## Conclusion

Extending Gekko allows you to customize its functionality to suit your trading needs. Whether you're adding support for new exchanges, creating custom trading strategies, or developing plugins for additional features, Gekko's modular architecture provides a flexible framework for extensions.

For more information on specific aspects of Gekko, refer to:
- [Plugin System](#6) for details on the plugin architecture
- [Trading Strategies](#5) for more information on strategy development
- [Exchange Integration](#4) for details on connecting to exchanges

---

