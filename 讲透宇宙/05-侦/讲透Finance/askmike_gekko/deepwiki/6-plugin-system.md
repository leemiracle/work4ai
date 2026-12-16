<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 6 Plugin System · fetched 2026-11-12 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)

</details>



The Gekko Plugin System provides a flexible and extensible architecture that allows the core platform to be enhanced with additional functionality. This document explains how the plugin system works, how plugins are configured, and how to create your own plugins.

For information about specific trading strategies, which are handled by the Trading Advisor plugin, see [Trading Strategies](#5).

## Overview

Gekko's plugin system follows a modular event-driven architecture that allows different components to interact without direct dependencies. Plugins can subscribe to events emitted by the core system or other plugins, process the data, and potentially emit their own events.

```mermaid
graph TD
    subgraph "Core System"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Plugin Categories"
        Input["Input Plugins"]
        Processing["Processing Plugins"]
        Output["Output Plugins"]
    end
    
    Pipeline --> Market
    Market --> GekkoStream
    GekkoStream --> Input
    Input --> Processing
    Processing --> Output
```

Sources: [plugins.js:1-260]()

## Plugin Architecture

Plugins in Gekko are defined in the `plugins.js` file, which contains metadata about each available plugin. Each plugin is defined with a set of properties that determine how it interacts with the system.

### Plugin Definition Structure

```mermaid
classDiagram
    class "Plugin Definition" {
        +name: String
        +description: String
        +slug: String
        +async: Boolean
        +modes: Array
        +path(): Function
        +emits: Boolean
        +dependencies: Array
        +greedy: Boolean
    }
    
    note for "Plugin Definition" "Required Properties:
    - name: Human-readable name
    - slug: Configuration key
    - async: Whether init is async
    - modes: ['realtime', 'backtest', 'importer']
    
    Optional Properties:
    - description: What it does
    - dependencies: NPM modules needed
    - emits: Whether it emits events
    - path: Custom file path function
    - greedy: If it wants many events"
```

Sources: [plugins.js:1-27]()

### Plugin Loading and Initialization

When Gekko starts, it loads the plugins specified in the configuration file. Each plugin is initialized based on its definition:

1. For plugins with `async: true`, Gekko waits for the plugin to signal completion
2. Plugins can only run in the specified modes (`realtime`, `backtest`, or `importer`)
3. Dependencies are checked and must be installed for the plugin to function

## Built-in Plugins

Gekko comes with a variety of built-in plugins that serve different purposes within the system.

### Plugin Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| Input | Process market data | Candle Writer |
| Processing | Analyze data and make decisions | Trading Advisor, Paper Trader, Trader |
| Output | Communicate results | Performance Analyzer, Notifiers (Telegram, Email, etc.) |
| Utility | Support other functionalities | Event Logger, Backtest Result Exporter |

### Core Plugins

Some plugins are central to Gekko's functionality:

1. **Trading Advisor** - Manages trading strategies and generates trading advice
2. **Paper Trader** - Simulates trades without using real money
3. **Trader** - Executes real trades on exchanges
4. **Performance Analyzer** - Analyzes trading performance
5. **Candle Writer** - Stores market data

```mermaid
flowchart LR
    subgraph "Data Flow"
        Market["Market Data"] --> TradingAdvisor["Trading Advisor"]
        TradingAdvisor --> |"advice()"| PaperTrader["Paper Trader"]
        TradingAdvisor --> |"advice()"| Trader["Trader"]
        PaperTrader --> PerformanceAnalyzer["Performance Analyzer"]
        Trader --> PerformanceAnalyzer
        PerformanceAnalyzer --> Notifiers["Notification Plugins"]
    end
```

Sources: [plugins.js:28-258](), [sample-config.js:56-263]()

### Notification Plugins

Gekko includes numerous notification plugins that can alert you about trading events:

- Telegram Bot
- Email (Mailer)
- Slack
- Twitter
- Pushbullet
- IFTTT
- IRC
- Pushover
- Kodi
- XMPP

Sources: [plugins.js:47-216](), [sample-config.js:100-263]()

## Plugin Configuration

Plugins are configured in the Gekko configuration file. Each plugin has its own configuration section, identified by its slug.

### Example Configuration

```javascript
// Paper Trader configuration example
config.paperTrader = {
  enabled: true,
  reportInCurrency: true,
  simulationBalance: {
    asset: 1,
    currency: 100,
  },
  feeMaker: 0.15,
  feeTaker: 0.25,
  feeUsing: 'maker',
  slippage: 0.05,
}

// Mailer configuration example
config.mailer = {
  enabled: false,
  sendMailOnStart: true,
  email: '', // Your Gmail address
  muteSoft: true,
  password: '',
  tag: '[GEKKO] ',
  server: 'smtp.gmail.com',
  smtpauth: true,
  user: '',
  from: '',
  to: '',
  ssl: true,
  port: '',
}
```

Sources: [sample-config.js:60-151]()

## Creating Custom Plugins

You can extend Gekko by creating your own plugins. A plugin is typically a Node.js module that follows a specific structure.

### Basic Plugin Structure

```mermaid
classDiagram
    class "Plugin" {
        +constructor(config, done)
        +setup()
        +processEvent(data)
    }
    
    note for "Plugin" "Key Components:
    - Constructor: Initialize plugin state
    - Event handlers: Process events
    - Emitters: Send events to other plugins
    - Cleanup methods: Clean up resources"
```

### Example Plugin Implementation: Blotter

The Blotter plugin demonstrates typical plugin structure:

```javascript
var Blotter = function(done) {
  _.bindAll(this);  // Bind all methods to this instance
  
  // Initialize plugin state
  this.time;
  this.valueAtBuy = 0.0;
  this.filename = blotterConfig.filename;
  
  // Call setup and done callback
  this.done = done;
  this.setup();
};

Blotter.prototype.setup = function(done) {
  // Setup code
};

Blotter.prototype.processTradeCompleted = function(trade) {
  // Event handler implementation
};

module.exports = Blotter;
```

Sources: [plugins/blotter.js:8-118]()

### Plugin Registration

To register your custom plugin, add its definition to the `plugins.js` file:

```javascript
{
  name: 'My Custom Plugin',
  description: 'Description of what your plugin does',
  slug: 'myCustomPlugin',
  async: false,  // or true if your plugin needs async initialization
  modes: ['realtime'], // in which modes should this plugin be enabled
  emits: false,  // does your plugin emit events?
  dependencies: [{ module: 'required-npm-module', version: '1.0.0' }]
}
```

Sources: [plugins.js:28-258]()

## Event System and Plugin Communication

Plugins communicate using an event-driven architecture. They can subscribe to events and emit their own events.

### Event Flow

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant GekkoStream as "GekkoStream"
    participant TradingAdvisor as "Trading Advisor"
    participant PaperTrader as "Paper Trader"
    participant PerformanceAnalyzer as "Performance Analyzer"
    participant Notifiers as "Notification Plugins"
    
    Market->>GekkoStream: emit "candle"
    GekkoStream->>TradingAdvisor: receive "candle"
    TradingAdvisor->>TradingAdvisor: process candle
    TradingAdvisor->>PaperTrader: emit "advice"
    PaperTrader->>PaperTrader: simulate trade
    PaperTrader->>PerformanceAnalyzer: emit "trade"
    PerformanceAnalyzer->>PerformanceAnalyzer: analyze performance
    PerformanceAnalyzer->>Notifiers: emit "tradeCompleted"
    Notifiers->>Notifiers: send notification
```

Sources: [plugins.js:23-24](), [plugins.js:131-150]()

### Common Events

Plugins can subscribe to and emit various events:

| Event | Description | Emitted By |
|-------|-------------|------------|
| candle | New market data | Market |
| advice | Trading recommendation | Trading Advisor |
| trade | Trade execution | Paper Trader, Trader |
| tradeCompleted | Trade completed | Paper Trader, Trader |
| portfolioChange | Portfolio updated | Paper Trader, Trader |
| portfolioValueChange | Portfolio value changed | Performance Analyzer |
| roundtrip | Complete buy/sell cycle | Performance Analyzer |

Sources: [plugins.js:44-150](), [plugins/blotter.js:42-110]()

## Plugin System Implementation Details

The plugin system is implemented using Node.js modules and a custom event-based communication layer.

### Plugin Dependencies

Some plugins require external NPM modules to function. These dependencies are specified in the plugin definition and must be installed for the plugin to work correctly.

```mermaid
graph TD
    subgraph "Plugin System"
        PluginLoader["Plugin Loader"]
        PluginRegistry["Plugin Registry (plugins.js)"]
        PluginConfig["User Configuration"]
        EventSystem["Event System"]
    end
    
    subgraph "Plugin Instances"
        TradingAdvisor["Trading Advisor"]
        PaperTrader["Paper Trader"]
        Notifiers["Notifiers"]
    end
    
    PluginRegistry --> PluginLoader
    PluginConfig --> PluginLoader
    PluginLoader --> TradingAdvisor
    PluginLoader --> PaperTrader
    PluginLoader --> Notifiers
    EventSystem <--> TradingAdvisor
    EventSystem <--> PaperTrader
    EventSystem <--> Notifiers
```

Sources: [plugins.js:21-25](), [plugins.js:53-249]()

## Summary

Gekko's plugin system provides a flexible architecture for extending functionality through modular components. Plugins can process market data, execute trading strategies, analyze performance, and communicate results. The event-driven design allows plugins to interact without direct dependencies, making the system more maintainable and extensible.

To use existing plugins, configure them in your Gekko configuration file. To create custom plugins, follow the plugin structure and register them in the `plugins.js` file.

For more information on extending Gekko with custom plugins, see [Extending Gekko](#10) and [Adding Plugins](#10.2).

---

