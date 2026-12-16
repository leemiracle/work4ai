<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/installation/configuring_gekko_on_a_server.md](docs/installation/configuring_gekko_on_a_server.md)
- [docs/installation/installing_gekko.md](docs/installation/installing_gekko.md)
- [docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md](docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md)
- [docs/installation/installing_gekko_on_windows.md](docs/installation/installing_gekko_on_windows.md)
- [docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md](docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md)
- [docs/installation/updating_gekko.md](docs/installation/updating_gekko.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)

</details>



This guide will help you install, configure, and begin using Gekko, an open-source cryptocurrency trading bot platform. Gekko allows you to create automated trading strategies, backtest them against historical data, paper trade (simulate without real money), and perform live trading on various cryptocurrency exchanges.

For detailed installation instructions specific to your platform, see [Installation](#2.1). For comprehensive configuration options, see [Configuration](#2.2).

## System Overview

Before diving into installation, let's understand Gekko's architecture and how its components work together.

```mermaid
flowchart TD
    subgraph "Core System"
        GekkoJS["gekko.js (Main Entry Point)"]
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "User Interaction"
        WebUI["Web UI"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["Trading Advisor"]
        Strategies["Trading Strategies"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Exchange Interface"
        PaperTrader["Paper Trader"]
        Trader["Live Trader"]
        GekkoBroker["Gekko Broker"]
        ExchangeWrappers["Exchange Wrappers"]
    end
    
    subgraph "Data Management"
        CandleStore["Candle Storage"]
        Database["Database Adapter"]
        Importer["Data Importer"]
    end
    
    WebUI --> GekkoJS
    CLI --> GekkoJS
    GekkoJS --> Pipeline
    Pipeline --> Market
    Pipeline --> GekkoStream
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> Strategies
    Strategies --> Indicators
    TradingAdvisor --> PaperTrader
    TradingAdvisor --> Trader
    Trader --> GekkoBroker
    GekkoBroker --> ExchangeWrappers
    Market --> CandleStore
    CandleStore --> Database
    Market --> Importer
    Importer --> Database
```

Sources: `package.json`, `plugins.js`, `sample-config.js`

Gekko operates in different modes:
- **Backtest Mode**: Test strategies against historical data
- **Paper Trading Mode**: Simulate trading without using real funds
- **Live Trading Mode**: Execute trades on actual exchanges
- **Import Mode**: Import historical market data

## Prerequisites

Before installing Gekko, ensure you have:

- **Node.js** (version 8.11.2 or higher)
- **Git** (for downloading and updating Gekko)
- Basic knowledge of command-line operations

Sources: `docs/installation/installing_gekko.md:22-26`, `package.json:53-54`

## Installation

Here's a quick installation guide. For platform-specific details, see [Installation](#2.1).

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Node
    participant Git
    participant NPM
    
    User->>System: Install Node.js (≥8.11.2)
    User->>System: Install Git
    User->>Git: git clone git://github.com/askmike/gekko.git -b stable
    User->>System: cd gekko
    User->>NPM: npm install --only=production
    User->>System: cd exchange
    User->>NPM: npm install --only=production
    User->>System: cd ..
    User->>Node: node gekko --ui
```

Sources: `docs/installation/installing_gekko.md:14-58`, `package.json:14`

1. **Install Node.js** (version 8.11.2 or higher)
2. **Install Git**
3. **Download Gekko**:
   ```
   git clone git://github.com/askmike/gekko.git -b stable
   cd gekko
   ```
4. **Install dependencies**:
   ```
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```
5. **Start Gekko**:
   ```
   node gekko --ui
   ```

This will start Gekko with the web UI, which should automatically open in your browser. If it doesn't, manually navigate to http://localhost:3000.

Sources: `docs/installation/installing_gekko.md:30-62`

## Configuration Basics

Gekko uses a configuration file to define how it should operate. You can use the sample configuration file as a starting point:

1. Copy `sample-config.js` to `config.js`
2. Edit `config.js` to suit your needs

The main configuration sections are:

| Section | Purpose |
|---------|---------|
| `watch` | Define which market to monitor (exchange, currency pair) |
| `tradingAdvisor` | Configure the strategy and its parameters |
| `paperTrader` | Settings for paper trading simulation |
| `trader` | Settings for live trading (API keys) |
| `adapter` | Database configuration for storing market data |

Here's a minimal example configuration:

```javascript
// config.js
var config = {};

// Exchange and currency pair to watch
config.watch = {
  exchange: 'binance',
  currency: 'USDT',
  asset: 'BTC'
};

// Strategy configuration
config.tradingAdvisor = {
  enabled: true,
  method: 'MACD',
  candleSize: 60,
  historySize: 10
};

// Paper trading simulation settings
config.paperTrader = {
  enabled: true,
  reportInCurrency: true,
  simulationBalance: {
    asset: 1,
    currency: 100
  },
  feeMaker: 0.15,
  feeTaker: 0.25,
  feeUsing: 'maker',
  slippage: 0.05
};

// Set database adapter
config.adapter = 'sqlite';

module.exports = config;
```

Sources: `sample-config.js:10-76`, `sample-config.js:296-307`

## Running Your First Session

### Start Gekko with the UI

The easiest way to get started is using the web UI:

```
node gekko --ui
```

This starts the web interface where you can:
1. Select an exchange and currency pair
2. Choose a strategy
3. Configure strategy parameters
4. Start backtesting or live trading

### Alternative: Command-line Usage

You can also run Gekko directly from the command line:

```
node gekko --config config.js
```

Sources: `package.json:14`

## Data Flow Through Gekko

To understand how data moves through the system when Gekko is running:

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        DB["Local Database"]
    end
    
    subgraph "Data Processing"
        Market["Market"]
        TradeBatcher["Trade Batcher"]
        CandleBatcher["Candle Batcher"]
    end
    
    subgraph "Analysis"
        TradingAdvisor["Trading Advisor"]
        Strategy["Strategy (e.g., MACD)"]
        Indicators["Indicators"]
    end
    
    subgraph "Execution"
        PaperTrader["Paper Trader"]
        LiveTrader["Live Trader"]
    end
    
    subgraph "Results"
        PerformanceAnalyzer["Performance Analyzer"]
        Notifications["Notification Plugins"]
    end
    
    Exchange --> Market
    DB --> Market
    Market --> TradeBatcher
    TradeBatcher --> CandleBatcher
    CandleBatcher --> TradingAdvisor
    TradingAdvisor --> Strategy
    Strategy <--> Indicators
    Strategy --> PaperTrader
    Strategy --> LiveTrader
    PaperTrader --> PerformanceAnalyzer
    LiveTrader --> PerformanceAnalyzer
    PerformanceAnalyzer --> Notifications
```

Sources: `plugins.js:28-258`, `sample-config.js:60-186`

## Available Plugins

Gekko uses a plugin system to extend functionality. Here are some key plugins:

| Plugin | Purpose |
|--------|---------|
| `tradingAdvisor` | Calculates trading advice based on strategies |
| `paperTrader` | Simulates trading without real money |
| `trader` | Executes real trades on exchanges |
| `performanceAnalyzer` | Analyzes trading performance |
| `candleWriter` | Stores market data in the database |
| Various notification plugins | Send alerts via email, Telegram, Slack, etc. |

To enable a plugin, set its `enabled` property to `true` in your configuration file.

Sources: `plugins.js:28-258`, `sample-config.js:60-263`

## Next Steps

After getting Gekko up and running, you can:

1. **Learn about strategies**: Explore the built-in strategies or create your own
2. **Import historical data**: For backtesting your strategies
3. **Set up paper trading**: To simulate trading without risk
4. **Configure notifications**: To receive alerts about trading activities
5. **Explore advanced configuration**: Fine-tune Gekko's behavior

For more detailed information on these topics, refer to the relevant sections in this wiki.

## Common Issues and Troubleshooting

- **API rate limits**: Exchanges limit how frequently you can query their APIs
- **Historical data availability**: Some exchanges limit how far back you can retrieve data
- **Strategy parameters**: Different markets may require different strategy parameters

If you encounter any issues, check the Gekko GitHub repository for known problems and solutions.

Sources: `docs/installation/installing_gekko.md:46`, `docs/installation/installing_gekko_on_windows.md:47`

---

