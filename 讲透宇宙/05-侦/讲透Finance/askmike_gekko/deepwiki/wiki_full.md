# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gekko.js](gekko.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)

</details>



This document provides a comprehensive introduction to Gekko, an open-source Bitcoin trading bot platform designed for cryptocurrency technical analysis, backtesting, and automated trading. Gekko connects to popular cryptocurrency exchanges, allowing users to implement custom trading strategies and execute trades both in simulation and live environments.

Sources: [package.json:1-60](), [README.md:17-26]()

## What is Gekko?

Gekko is a Node.js application that enables automated cryptocurrency trading and strategy backtesting. It's designed with a modular architecture that separates market data collection, strategy execution, and trade execution into distinct components. The system can operate in multiple modes:

- **Backtesting Mode**: Test trading strategies against historical data
- **Paper Trading Mode**: Simulate trading in real-time without using real funds
- **Live Trading Mode**: Execute actual trades on supported cryptocurrency exchanges

Gekko comes with a web-based interface for configuration and monitoring, as well as a command-line interface for more advanced users.

Sources: [gekko.js:1-21](), [sample-config.js:1-9]()

## System Architecture

Gekko uses an event-driven, plugin-based architecture to process market data, execute trading strategies, and perform trades. Below is a high-level overview of the system:

### Core System Components

```mermaid
graph TD
    subgraph "Core Components"
        GekkoJS["gekko.js (Main Entry Point)"]
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
        Market["Market"]
        Config["Configuration"]
    end
    
    subgraph "Exchange Interface"
        ExchangeWrappers["Exchange Wrappers"]
        GekkoBroker["Gekko Broker"]
        OrderManager["Order Manager"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["Trading Advisor"]
        BaseTradingMethod["Base Trading Method"]
        Strategies["Trading Strategies"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Data Storage"
        DataImporters["Data Importers"]
        Databases["Database Adapters"]
        CandleStore["Candle Storage"]
    end
    
    subgraph "User Interface"
        WebServer["Web Server (Koa)"]
        VueUI["Vue.js UI"]
        API["REST API"]
        WebSockets["WebSockets"]
    end
    
    GekkoJS --> Config
    GekkoJS --> Pipeline
    Pipeline --> Market
    Pipeline --> GekkoStream
    
    Market --> ExchangeWrappers
    ExchangeWrappers --> GekkoBroker
    GekkoBroker --> OrderManager
    
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> BaseTradingMethod
    BaseTradingMethod --> Strategies
    Strategies --> Indicators
    
    Market --> DataImporters
    DataImporters --> Databases
    CandleStore --> Databases
    
    GekkoJS --> WebServer
    WebServer --> VueUI
    WebServer --> API
    WebServer --> WebSockets
```

Sources: [gekko.js:34-62](), [sample-config.js:10-33]()

## Data Flow Through The System

The following diagram shows how data flows through Gekko from market sources to trading decisions:

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        LocalDB["Local Database"]
    end
    
    subgraph "Data Processing"
        Importer["Exchange Importer"]
        MarketFetcher["Market Fetcher"]
        TradeBatcher["Trade Batcher"]
        CandleBatcher["Candle Batcher"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["Trading Advisor"]
        Strategy["Strategy"]
        Indicators["Indicators (Native/TA-Lib/Tulip)"]
    end
    
    subgraph "Trading Execution"
        PaperTrader["Paper Trader"]
        Trader["Live Trader"]
        GekkoBroker["Gekko Broker"]
    end
    
    Exchange --> Importer
    Exchange --> MarketFetcher
    Importer --> LocalDB
    
    MarketFetcher --> TradeBatcher
    TradeBatcher --> CandleBatcher
    LocalDB --> CandleBatcher
    
    CandleBatcher --> TradingAdvisor
    TradingAdvisor --> Strategy
    Strategy <--> Indicators
    
    Strategy -- "advice()" --> PaperTrader
    Strategy -- "advice()" --> Trader
    Trader --> GekkoBroker
    GekkoBroker --> Exchange
```

Sources: [sample-config.js:26-50](), [plugins.js:39-151]()

## Plugin System

Gekko is highly extensible through its plugin system. Plugins handle specific functions like trading, data storage, notifications, and analysis. They are loaded based on the configuration and the mode of operation.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Core System"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Plugin Categories"
        subgraph "Input Plugins"
            CandleWriter["Candle Writer"]
            TradingAdvisor["Trading Advisor"]
        end
        
        subgraph "Processing Plugins"
            PaperTrader["Paper Trader"]
            Trader["Trader"]
        end
        
        subgraph "Output Plugins"
            PerformanceAnalyzer["Performance Analyzer"]
            Notifiers["Notification Plugins"]
        end
    end
    
    Pipeline --> Market
    Market --> GekkoStream
    GekkoStream --> CandleWriter
    GekkoStream --> TradingAdvisor
    
    TradingAdvisor --> PaperTrader
    TradingAdvisor --> Trader
    
    PaperTrader --> PerformanceAnalyzer
    Trader --> PerformanceAnalyzer
    
    PerformanceAnalyzer --> Notifiers
    
    subgraph "Notification Examples"
        Notifiers --> Telegram["Telegram Bot"]
        Notifiers --> Email["Mailer"]
        Notifiers --> Slack["Slack"]
        Notifiers --> Twitter["Twitter"]
        Notifiers --> IFTTT["IFTTT"]
    end
```

Sources: [plugins.js:1-261](), [sample-config.js:59-263]()

### Available Plugins

Gekko includes numerous plugins that extend its functionality:

| Plugin Category | Examples | Purpose |
|-----------------|----------|---------|
| Data Management | Candle Writer, Candle Uploader | Store or upload market data |
| Trading | Trading Advisor, Paper Trader, Trader | Calculate advice and execute trades |
| Performance | Performance Analyzer | Analyze trading results |
| Notification | Mailer, Telegram, Slack, Twitter | Send notifications about trades |
| Reporting | Blotter, Advice Logger, Event Logger | Log trades and events |

Sources: [plugins.js:28-258](), [sample-config.js:60-290]()

## Exchange Integration

Gekko abstracts cryptocurrency exchange interactions through a common interface, allowing strategies to work across multiple exchanges without modification.

### Exchange Integration Architecture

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
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
    }
    
    class GekkoBroker {
        -api
        -portfolio
        -orders
        +createOrder()
        +sync()
        +setTicker()
        +isValidOrder()
    }
    
    class ExchangeWrappers {
        +Binance
        +Bitfinex
        +GDAX
        +Kraken
        +Poloniex
        +Others...
    }
    
    Exchange <|-- ExchangeWrappers
    GekkoBroker o-- Exchange : uses
```

Sources: [sample-config.js:83-92]()

## Configuration System

Gekko is configured through a JavaScript configuration file that defines all aspects of the system's operation:

```mermaid
graph TD
    subgraph "Configuration"
        WatchConfig["Watch Configuration"]
        TraderConfig["Trading Advisor Configuration"]
        PluginConfig["Plugin Configuration"]
        AdapterConfig["Database Adapter Configuration"]
        BacktestConfig["Backtest Configuration"]
        ImporterConfig["Importer Configuration"]
        StrategyConfig["Strategy-specific Configuration"]
    end
    
    subgraph "System Components"
        Market["Market"]
        TradingAdvisor["Trading Advisor"]
        Plugins["Plugins"]
        Database["Database Adapters"]
        Backtest["Backtest Module"]
        Importer["Importer Module"]
        Strategies["Trading Strategies"]
    end
    
    WatchConfig --> Market
    TraderConfig --> TradingAdvisor
    PluginConfig --> Plugins
    AdapterConfig --> Database
    BacktestConfig --> Backtest
    ImporterConfig --> Importer
    StrategyConfig --> Strategies
```

Sources: [sample-config.js:10-537]()

## Operational Modes

Gekko operates in several distinct modes:

### Backtesting Mode
In this mode, Gekko tests trading strategies against historical market data to evaluate performance without risking real funds. The backtest results can be analyzed through the Performance Analyzer plugin.

### Paper Trading Mode
Paper trading simulates real-time trading without executing actual trades. This mode is useful for testing strategies in current market conditions without financial risk.

### Live Trading Mode
In live trading mode, Gekko connects to exchanges and executes real trades based on the configured strategy. This requires API keys from the exchange and careful configuration.

### Import Mode
This mode is used to collect and store historical market data for later use in backtesting.

Sources: [sample-config.js:340-365](), [gekko.js:46-62]()

## Trading Strategy System

Trading strategies are the core of Gekko's decision-making process. The Trading Advisor plugin manages strategies and their indicators:

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant Indicators
    participant Trader
    
    Market->>TradingAdvisor: emit "candle"
    TradingAdvisor->>CandleBatcher: write([candle])
    
    alt If batch complete
        CandleBatcher->>TradingAdvisor: emit "candle"
        TradingAdvisor->>Strategy: tick(candle)
        Strategy->>Indicators: update(candle)
        
        alt If warmup completed
            Strategy->>Strategy: check(candle)
            Strategy->>TradingAdvisor: emit "advice"
            TradingAdvisor->>Trader: processAdvice(advice)
        end
    end
```

Sources: [sample-config.js:28-50](), [sample-config.js:372-503]()

## Gekko's User Interface

Gekko provides a web-based user interface for configuration, monitoring, and analysis:

```mermaid
graph TD
    subgraph "Client Side"
        VueUI["Vue.js UI"]
        VueComponents["Vue Components"]
        VueRouter["Vue Router"]
        VuexStore["Vuex Store"]
        WebSocketClient["WebSocket Client"]
    end
    
    subgraph "Server Side"
        WebServer["Web Server (Koa)"]
        APIRoutes["API Routes"]
        WebSocketServer["WebSocket Server"]
        GekkoManager["Gekko Manager"]
    end
    
    VueUI --> VueComponents
    VueUI --> VueRouter
    VueUI --> VuexStore
    VuexStore <--> WebSocketClient
    
    WebSocketClient <--> WebSocketServer
    
    WebServer --> APIRoutes
    WebServer --> WebSocketServer
    
    APIRoutes --> GekkoManager
    GekkoManager --> WebSocketServer
```

Sources: [gekko.js:42-44]()

## Summary

Gekko is a comprehensive cryptocurrency trading platform with a modular, event-driven architecture. Its plugin system allows for extensive customization and extension, while its exchange abstraction layer enables strategy reuse across multiple exchanges. The system supports backtesting, paper trading, and live trading, making it suitable for both strategy development and actual trading.

For detailed information about specific aspects of Gekko, please refer to the following pages:
- For installation and configuration, see [Getting Started](#2)
- For detailed explanation of the core architecture, see [Core Architecture](#3)
- For exchange integration details, see [Exchange Integration](#4)
- For information about trading strategies, see [Trading Strategies](#5)
- For plugin system details, see [Plugin System](#6)

Sources: [README.md:25-36](), [gekko.js:3-10]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/installation/configuring_gekko_on_a_server.md](docs/installation/configuring_gekko_on_a_server.md)
- [docs/installation/installing_gekko.md](docs/installation/installing_gekko.md)
- [docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md](docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md)
- [docs/installation/installing_gekko_on_windows.md](docs/installation/installing_gekko_on_windows.md)
- [docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md](docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md)
- [docs/installation/updating_gekko.md](docs/installation/updating_gekko.md)

</details>



This document provides technical instructions for installing the Gekko trading bot on various operating systems and environments. For information on configuring Gekko after installation, see [Configuration](#2.2).

## Overview of Installation Process

The installation process consists of four key steps: installing prerequisites, downloading Gekko, installing dependencies, and starting the application. Each operating system requires slightly different procedures, as detailed in the following sections.

```mermaid
flowchart TD
    A["Install Prerequisites"]
    B["Download Gekko"]
    C["Install Dependencies"]
    D["Start Gekko"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Prerequisites"
        A1["Node.js (v8.11.2+)"]
        A2["Git"]
        A1 --> A
        A2 --> A
    end
    
    subgraph "Dependencies"
        C1["Main Dependencies"]
        C2["Exchange Dependencies"]
        C3["Tulip Indicators (Optional)"]
        C1 --> C
        C2 --> C
        C3 -.-> C
    end
```

Sources: [docs/installation/installing_gekko.md:14-20](docs/installation/installing_gekko.md:14-20), [docs/installation/installing_gekko_on_windows.md:13-17](docs/installation/installing_gekko_on_windows.md:13-17)

## Prerequisites

### Node.js

Gekko requires Node.js version 8.11.2 or higher. For optimal stability, install the current LTS (Long Term Support) version.

### Git

Git is used to download and update Gekko. While you can download Gekko as a ZIP file, using Git provides a more streamlined update process.

Sources: [docs/installation/installing_gekko.md:21-27](docs/installation/installing_gekko.md:21-27)

## Platform-Specific Installation

Gekko can be installed on various platforms with platform-specific procedures.

```mermaid
flowchart LR
    START["Gekko Installation"]
    
    START --> LINUX["Linux/macOS"]
    START --> WIN["Windows"]
    START --> RASPI["Raspberry Pi"]
    START --> SERVER["Server Setup"]
    START --> DOCKER["Docker"]
    START --> WSL["Windows+WSL"]
    
    LINUX --> LINUX_PROC["Standard Process"]
    WIN --> WIN_PROC["Windows-specific Process"]
    RASPI --> RASPI_PROC["Pi-specific Process"]
    SERVER --> SERVER_PROC["Server Configuration"]
    DOCKER --> DOCKER_PROC["Container Setup"]
    WSL --> WSL_PROC["WSL Process for TA-lib"]
```

Sources: [docs/installation/installing_gekko.md:5-7](docs/installation/installing_gekko.md:5-7)

## Standard Installation (Linux/macOS)

1. **Install Node.js and Git**:
   ```bash
   # Example for Debian/Ubuntu
   sudo apt-get update
   sudo apt-get install git
   curl -sL https://deb.nodesource.com/setup_8.x | sudo -E bash -
   sudo apt-get install -y nodejs
   ```

2. **Download Gekko**:
   ```bash
   git clone git://github.com/askmike/gekko.git -b stable
   cd gekko
   ```

3. **Install Dependencies**:
   ```bash
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

4. **Start Gekko**:
   ```bash
   node gekko --ui
   ```

Your browser should automatically open with the UI. If it doesn't, manually browse to http://localhost:3000.

Sources: [docs/installation/installing_gekko.md:21-62](docs/installation/installing_gekko.md:21-62)

## Windows Installation

Windows installation requires additional steps due to platform differences:

1. **Install Node.js**:
   - Download and install the LTS version from the Node.js website

2. **Download Gekko**:
   - Download the ZIP file from the Gekko GitHub repository
   - Extract the ZIP file

3. **Install Dependencies**:
   ```
   cd path\to\gekko-stable
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

4. **Install Windows Build Tools and Tulip Indicators**:
   ```
   npm install windows-build-tools --global --production
   npm install tulind --only=production
   ```

5. **Start Gekko**:
   ```
   node gekko --ui
   ```

Sources: [docs/installation/installing_gekko_on_windows.md:19-67](docs/installation/installing_gekko_on_windows.md:19-67)

## Raspberry Pi Installation

For Raspberry Pi 2 or 3 with Raspbian Stretch (Lite):

1. **Update System**:
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   ```

2. **Install Node.js**:
   ```bash
   curl -sL https://deb.nodesource.com/setup_8.x | sudo -E bash -
   sudo apt-get install -y nodejs
   ```
   
   Note: Ignore errors during Node.js installation; it will build from source automatically (this may take over 10 minutes).

3. **Download Gekko**:
   ```bash
   sudo apt-get install git
   git clone git://github.com/askmike/gekko.git -b stable
   cd gekko
   ```

4. **Install Dependencies**:
   ```bash
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

5. **Configure for Headless Operation (Optional)**:
   ```bash
   cd web/vue/dist
   nano UIconfig.js
   ```
   Set `headless` to `true`
   Set `api.host` to `0.0.0.0`
   Set `ui.host` to your Pi's IP address

6. **Start Gekko**:
   ```bash
   node gekko --ui
   ```

Sources: [docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md:5-68](docs/installation/installing_gekko_on_raspberry_pi_2_or_3.md:5-68)

## Windows 10 with Windows Subsystem for Linux (WSL)

For advanced users who need TA-lib support on Windows:

1. **Enable WSL on Windows 10**:
   - Settings → Update & Security → For Developers → Enable Developer Mode
   - Control Panel → Programs → Turn Windows features on or off → Enable "Windows Subsystem for Linux (beta)"
   - Restart your computer

2. **Install a Linux distribution**:
   - Search for "bash.exe" in Start menu
   - Follow the prompts to install a Linux distribution
   - Create a UNIX user account

3. **Install Node.js in WSL**:
   ```bash
   sudo apt-get update
   curl -sL https://deb.nodesource.com/setup_8.x | sudo -E bash -
   sudo apt-get install -y nodejs
   sudo apt-get install -y build-essential
   ```

4. **Install Git and download Gekko**:
   ```bash
   sudo apt-get install git
   git clone git://github.com/askmike/gekko.git
   cd gekko
   ```

5. **Install Dependencies**:
   ```bash
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

6. **Start Gekko**:
   ```bash
   node gekko --ui
   ```

Sources: [docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md:11-91](docs/installation/installing_gekko_on_windows_with_bash_on_windows_10.md:11-91)

## Server Configuration

To run Gekko on a server and access it remotely:

1. **Follow Standard Installation Steps** (Linux/macOS section)

2. **Configure for Headless Operation**:
   Edit `gekko/web/vue/dist/UIconfig.js`:

   For trusted environments (home network):
   ```javascript
   const CONFIG = {
       headless: true,
       api: {
           host: '0.0.0.0',
           port: 3000,
       },
       ui: {
           ssl: false,
           host: 'x.x.x.x', // Your server's IP
           port: 3000,
           path: '/'
       },
       adapter: 'sqlite'
   }
   ```

   For cloud deployments (requires reverse proxy):
   ```javascript
   const CONFIG = {
       headless: true,
       api: {
           host: '127.0.0.1',
           port: 3000,
       },
       ui: {
           ssl: true,
           host: 'gekko.example.com',
           port: 443,
           path: '/' 
       },
       adapter: 'sqlite'
   }
   ```

3. **Set Up NGINX as Reverse Proxy (for cloud deployments)**:
   Configure NGINX to forward requests to Gekko with SSL and authentication.

Sources: [docs/installation/configuring_gekko_on_a_server.md:7-148](docs/installation/configuring_gekko_on_a_server.md:7-148)

## Installed Component Structure

The following diagram illustrates the key components installed during the Gekko setup process and their relationship to actual code entities:

```mermaid
graph TD
    subgraph "Runtime Environment"
        Node["Node.js Runtime"]
        NPM["npm package manager"]
    end
    
    subgraph "Gekko Core Components"
        GekkoJS["gekko.js (Main Entry)"]
        PipelineJS["pipeline.js"]
        GekkoStreamJS["gekkoStream.js"]
        MarketJS["market.js"]
    end
    
    subgraph "Dependency Components"
        MainDeps["Main Dependencies"]
        ExchangeDeps["Exchange Dependencies (exchange/)"]
        TulipIndicators["Tulip Indicators (Optional)"]
    end
    
    subgraph "UI Components"
        WebServer["Web Server (web/)"]
        VueUI["Vue.js UI (web/vue/)"]
        UIConfig["UIconfig.js"]
    end
    
    Node --> |runs| GekkoJS
    Node --> NPM
    NPM --> |installs| MainDeps
    NPM --> |installs| ExchangeDeps
    NPM --> |installs| TulipIndicators
    
    GekkoJS --> PipelineJS
    GekkoJS --> WebServer
    PipelineJS --> GekkoStreamJS
    PipelineJS --> MarketJS
    
    WebServer --> VueUI
    VueUI --> UIConfig
```

Sources: [docs/installation/installing_gekko.md:41-52](docs/installation/installing_gekko.md:41-52), [docs/installation/configuring_gekko_on_a_server.md:11-17](docs/installation/configuring_gekko_on_a_server.md:11-17)

## Installation Data Flow

The installation process creates a specific structure that determines how data flows through the Gekko system:

```mermaid
sequenceDiagram
    participant User
    participant NodeJS as "Node.js"
    participant GekkoJS as "gekko.js"
    participant PipelineJS as "pipeline.js"
    participant MarketJS as "market.js"
    participant ExchangeWrappers as "exchange/wrappers/"
    participant WebServer as "web/server.js"
    participant WebUI as "web/vue/dist/"
    
    User->>NodeJS: Run "node gekko --ui"
    NodeJS->>GekkoJS: Execute main entry point
    GekkoJS->>WebServer: Initialize web server
    GekkoJS->>PipelineJS: Create market pipeline
    PipelineJS->>MarketJS: Initialize market
    MarketJS->>ExchangeWrappers: Load exchange adapters
    WebServer->>WebUI: Serve frontend files
    WebUI->>User: Display UI in browser
```

Sources: [docs/installation/installing_gekko.md:54-62](docs/installation/installing_gekko.md:54-62), [docs/installation/installing_gekko_on_windows.md:65-69](docs/installation/installing_gekko_on_windows.md:65-69)

## Updating Gekko

To update an existing Gekko installation:

1. **Back up any custom configurations**

2. **For stable branch**:
   ```bash
   git checkout stable
   git pull
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

3. **For development branch** (less stable, more recent fixes):
   ```bash
   git checkout develop
   git pull
   npm install --only=production
   cd exchange
   npm install --only=production
   cd ..
   ```

4. **Recompile frontend if using develop branch**:
   ```bash
   cd web/vue
   npm install
   npm run build
   cd ../..
   ```

Sources: [docs/installation/updating_gekko.md:1-42](docs/installation/updating_gekko.md:1-42)

## Troubleshooting

### Vulnerability Warnings
You may see vulnerability warnings from NPM during installation. Do not run `npm audit fix --force` as this may break Gekko.

### Windows-specific Issues
If you encounter node-gyp or build errors on Windows, ensure you've installed the Windows Build Tools package.

### WebUI Access Issues
If you can't access the WebUI, check that:
- The correct host and port are configured
- No firewall is blocking access
- You're using the correct protocol (http vs https)

Sources: [docs/installation/installing_gekko.md:46-46](docs/installation/installing_gekko.md:46-46), [docs/installation/installing_gekko_on_windows.md:47-47](docs/installation/installing_gekko_on_windows.md:47-47)

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/util.js](core/util.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)
- [web/vue/src/components/data/import/importer.vue](web/vue/src/components/data/import/importer.vue)
- [web/vue/src/store/modules/config/sync.js](web/vue/src/store/modules/config/sync.js)

</details>



## Purpose and Scope

This document explains the configuration system in Gekko, detailing how to configure the trading bot for various use cases. It covers the structure of the configuration file, available configuration options, and how the configuration is loaded and used throughout the system. For information about installing Gekko, see [Installation](#2.1). For details about the core architecture that the configuration controls, see [Core Architecture](#3).

## Configuration Overview

Gekko uses a JavaScript configuration file to control all aspects of the trading bot. This configuration file determines which cryptocurrency exchange to connect to, which trading strategy to use, how to store data, and what notifications to send when trading events occur.

The following diagram illustrates how configuration flows through the Gekko system:

### Configuration Flow Diagram

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        ConfigFile["Configuration File\n(config.js)"]
        ConfigObj["Configuration Object"]
        
        subgraph "Core Components"
            GekkoCore["Gekko Core"]
            Market["Market"]
            TradingAdvisor["TradingAdvisor"]
        end
        
        subgraph "Plugins"
            Trader["Trader"]
            PaperTrader["PaperTrader"]
            DB["Database Adapter"]
            Notifiers["Notification Plugins"]
        end
        
        ConfigFile -->|"require()"| ConfigObj
        ConfigObj -->|"util.getConfig()"| GekkoCore
        GekkoCore -->|"config.watch"| Market
        GekkoCore -->|"config.tradingAdvisor"| TradingAdvisor
        GekkoCore -->|"plugin-specific config"| Plugins
        
        Trader -->|"reads config.trader"| ConfigObj
        PaperTrader -->|"reads config.paperTrader"| ConfigObj
        DB -->|"reads config.adapter"| ConfigObj
        Notifiers -->|"reads notification config"| ConfigObj
    end
```

Sources: [core/util.js:20-33](), [sample-config.js:4-60]()

## Configuration File Structure

The configuration file defines a JavaScript object with multiple sections that control different aspects of Gekko's behavior. Here's an overview of the main configuration sections:

### Configuration Sections Diagram

```mermaid
classDiagram
    class "ConfigObject" {
        +debug: Boolean
        +watch: Object
        +tradingAdvisor: Object
        +paperTrader: Object
        +trader: Object
        +adapter: String
        +sqlite: Object
        +postgresql: Object
        +mongodb: Object
        +backtest: Object
        +importer: Object
        +strategies: Object
    }
    
    class "WatchConfig" {
        +exchange: String
        +currency: String
        +asset: String
    }
    
    class "TradingAdvisorConfig" {
        +enabled: Boolean
        +method: String
        +candleSize: Number
        +historySize: Number
    }
    
    class "PaperTraderConfig" {
        +enabled: Boolean
        +reportInCurrency: Boolean
        +simulationBalance: Object
        +feeMaker: Number
        +feeTaker: Number
        +feeUsing: String
        +slippage: Number
    }
    
    class "TraderConfig" {
        +enabled: Boolean
        +key: String
        +secret: String
        +username: String
        +passphrase: String
    }
    
    class "BacktestConfig" {
        +daterange: Object|String
        +batchSize: Number
    }
    
    class "ImporterConfig" {
        +daterange: Object
    }
    
    "ConfigObject" --> "WatchConfig"
    "ConfigObject" --> "TradingAdvisorConfig"
    "ConfigObject" --> "PaperTraderConfig"
    "ConfigObject" --> "TraderConfig"
    "ConfigObject" --> "BacktestConfig"
    "ConfigObject" --> "ImporterConfig"
```

Sources: [sample-config.js:10-60]()

## Detailed Configuration Settings

### General Settings

```javascript
config.debug = true; // Enable/disable additional logging
```

This setting controls whether Gekko outputs additional debugging information during operation.

Sources: [sample-config.js:10]()

### Market Watching Settings

```javascript
config.watch = {
  exchange: 'binance',
  currency: 'USDT',
  asset: 'BTC',
}
```

This section configures which market Gekko should watch:
- `exchange`: The exchange to use (e.g., 'binance', 'kraken')
- `currency`: The currency to trade (e.g., 'USD', 'USDT', 'BTC')
- `asset`: The asset to trade (e.g., 'BTC', 'ETH', 'LTC')

Sources: [sample-config.js:16-22]()

### Trading Advisor Settings

```javascript
config.tradingAdvisor = {
  enabled: true,
  method: 'MACD',
  candleSize: 60,
  historySize: 10,
}
```

This configures the trading advisor, which calculates trading advice:
- `enabled`: Whether the advisor is enabled
- `method`: The trading strategy to use
- `candleSize`: The size of candles in minutes
- `historySize`: The number of candles to keep in memory

Sources: [sample-config.js:28-33]()

### Strategy-Specific Settings

Each trading strategy has its own configuration section. For example, the MACD strategy:

```javascript
config.MACD = {
  short: 10,
  long: 21,
  signal: 9,
  thresholds: {
    down: -0.025,
    up: 0.025,
    persistence: 1
  }
};
```

The available options depend on the specific strategy being used. Gekko comes with several built-in strategies, including:

| Strategy | Description |
|----------|-------------|
| MACD | Moving Average Convergence Divergence |
| RSI | Relative Strength Index |
| DEMA | Double Exponential Moving Average |
| PPO | Percentage Price Oscillator |
| StochRSI | Stochastic Relative Strength Index |
| CCI | Commodity Channel Index |

Sources: [sample-config.js:36-50](), [sample-config.js:373-522]()

### Plugin Settings

Gekko uses a plugin system to extend its functionality. The available plugins and their configurations are:

#### Paper Trader

```javascript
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
```

The paper trader simulates trades without using real money, allowing you to test strategies safely.

Sources: [sample-config.js:60-76](), [plugins.js:134-142]()

#### Live Trader

```javascript
config.trader = {
  enabled: false,
  key: '',
  secret: '',
  username: '', // only required for specific exchanges
  passphrase: '', // GDAX requires a passphrase
}
```

The trader plugin executes real trades on the configured exchange. Exercise caution when enabling this!

Sources: [sample-config.js:86-92](), [plugins.js:126-133]()

#### Performance Analyzer

```javascript
config.performanceAnalyzer = {
  enabled: true,
  riskFreeReturn: 5
}
```

Analyzes the performance of your trading strategy, calculating metrics like profit/loss, win/loss ratio, and more.

Sources: [sample-config.js:78-81](), [plugins.js:144-151]()

#### Notification Plugins

Gekko supports a wide variety of notification plugins:

| Plugin | Description |
|--------|-------------|
| `pushover` | Sends Pushover notifications |
| `mailer` | Sends email notifications |
| `telegrambot` | Integrates with Telegram |
| `ircbot` | Connects to IRC |
| `xmppbot` | Connects to XMPP/Jabber |
| `campfire` | Integrates with Campfire |
| `slack` | Sends notifications to Slack |
| `twitter` | Posts to Twitter |
| `pushbullet` | Sends Pushbullet notifications |
| `kodi` | Displays notifications on Kodi |
| `ifttt` | Integrates with IFTTT |
| `blotter` | Writes trades to a CSV file |
| `eventLogger` | Logs all Gekko events |

Each notification plugin has its own configuration options, typically including API keys and notification preferences.

Sources: [plugins.js:48-216](), [sample-config.js:94-263](), [plugins/blotter.js:8-18]()

### Data Storage Settings

Gekko can store data in different databases:

```javascript
config.adapter = 'sqlite';

config.sqlite = {
  path: 'plugins/sqlite',
  dataDirectory: 'history',
  version: 0.1,
  journalMode: require('./web/isWindows.js') ? 'DELETE' : 'WAL',
  dependencies: []
}
```

Available adapters:
- `sqlite`: Simple, file-based database (default)
- `postgresql`: PostgreSQL database for more scalable storage
- `mongodb`: MongoDB database for NoSQL storage

Sources: [sample-config.js:296-331]()

### Backtesting Settings

```javascript
config.backtest = {
  daterange: 'scan',
  // daterange: {
  //   from: "2018-03-01",
  //   to: "2018-04-28"
  //},
  batchSize: 50
}
```

Configures backtesting parameters:
- `daterange`: The date range to test ('scan' automatically finds available data, or you can specify 'from' and 'to' dates)
- `batchSize`: The batch size for processing data

Sources: [sample-config.js:346-353]()

### Importing Settings

```javascript
config.importer = {
  daterange: {
    from: "2017-11-01 00:00:00",
    to: "2017-11-20 00:00:00"
  }
}
```

Configures the importer for historical data:
- `daterange.from`: Start date for importing data
- `daterange.to`: End date for importing data

Sources: [sample-config.js:359-365]()

## Configuration Loading and Management

Gekko provides utility functions for working with configuration in the `core/util.js` file:

```javascript
// Load configuration
const config = util.getConfig();

// Overwrite the entire configuration
util.setConfig(newConfig);

// Set a specific configuration property
util.setConfigProperty('tradingAdvisor', 'method', 'RSI');
```

These functions are used throughout Gekko to access and modify configuration settings.

Sources: [core/util.js:20-43]()

## Command Line Configuration

Gekko supports several command-line arguments to control its behavior:

```
node gekko --config config.js --ui
```

Available options:
- `--config <file>`: Specify the configuration file (default: config.js)
- `--backtest`: Run in backtesting mode
- `--import`: Run in import mode
- `--ui`: Launch the web UI

Sources: [core/util.js:169-177]()

## Web UI Configuration

Gekko provides a web-based user interface for configuring and running the trading bot. The web UI communicates with the backend to retrieve and update configuration data.

### Web UI Configuration Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "WebUI" as Web UI
    participant "API" as Backend API
    participant "ConfigModule" as Config Module
    participant "GekkoCore" as Gekko Core
    
    User->>Web UI: Open configuration page
    Web UI->>Backend API: GET /api/exchanges
    Backend API->>Web UI: Return supported exchanges
    Web UI->>User: Display configuration form
    
    User->>Web UI: Fill in configuration
    Web UI->>Web UI: Validate configuration
    Web UI->>Backend API: POST /api/config
    Backend API->>Config Module: Update configuration
    Config Module->>Gekko Core: Apply new configuration
    Backend API->>Web UI: Configuration saved
    Web UI->>User: Show success message
```

Sources: [web/vue/src/store/modules/config/sync.js:35-48](), [web/vue/src/components/data/import/importer.vue:51-85]()

## Sample Configuration

Gekko includes a sample configuration file (`sample-config.js`) that demonstrates all available configuration options. You can use this as a template for your own configuration:

```javascript
// Copy sample-config.js to config.js and modify as needed
var config = {};

// General settings
config.debug = true;

// Market settings
config.watch = {
  exchange: 'binance',
  currency: 'USDT',
  asset: 'BTC',
}

// Add other settings as needed...

module.exports = config;
```

## Security Considerations

When configuring Gekko, be mindful of security:

1. **API Keys**: When using the live trader, your exchange API keys are stored in the configuration file. Ensure this file is secure and not shared.

2. **Email Credentials**: If using the mailer plugin, password information may be stored in the configuration.

3. **Live Trading**: Always thoroughly test strategies with paper trading before enabling live trading.

4. **Understanding Warning**: Gekko includes a safety check that requires you to acknowledge your understanding:

```javascript
// Only set to true if you understand the implications
config['I understand that Gekko only automates MY OWN trading strategies'] = false;
```

Sources: [sample-config.js:533-537]()

## Conclusion

The configuration system in Gekko is flexible and comprehensive, allowing you to customize the trading bot for various use cases. By understanding the different configuration options and how they interact with different components of the system, you can effectively configure Gekko for your trading needs.

By properly configuring Gekko, you can:
- Connect to different cryptocurrency exchanges
- Use various trading strategies
- Simulate trades or execute real trades
- Store market data in different databases
- Receive notifications through different channels
- Backtest strategies with historical data
- Import historical data for analysis

Remember to be cautious when configuring live trading (`config.trader.enabled = true`), as this will use real money on your configured exchange.

Sources: [package.json:3-4](), [sample-config.js:1-538](), [core/util.js:20-43]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/internals/events.md](docs/internals/events.md)
- [gekko.js](gekko.js)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



## Purpose and Scope

This document describes the core architecture of Gekko, a Bitcoin trading bot that supports multiple exchanges, strategies, and modes of operation. It explains how data flows through the system, how components communicate with each other, and the main architectural patterns used. For information about configuring and running Gekko, see [Getting Started](#2), and for details on extending Gekko, see [Extending Gekko](#10).

## Overview

Gekko is built on a modular, event-driven architecture. The main components include:

1. **Core Pipeline**: Handles data flow through the system
2. **Event System**: Enables communication between components
3. **Market Data Management**: Processes market data from exchanges
4. **Trading Advisor**: Evaluates strategies and generates advice
5. **Plugin System**: Enables extensibility through plugins

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        GekkoJS["gekko.js (Main Entry Point)"]
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
        MarketManager["Market"]
        Config["Configuration"]
    end
    
    subgraph "Event System"
        EventEmitter["Event Emitter"]
        EventSubscriptions["Subscriptions System"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["TradingAdvisor"]
        BaseTradingMethod["BaseTradingMethod"]
        Strategies["Trading Strategies"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Market Interface"
        MarketFetcher["Market Fetcher"]
        CandleBatcher["Candle Batcher"]
    end
    
    subgraph "Plugins"
        Trader["Trader"]
        PaperTrader["Paper Trader"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    GekkoJS -->|initializes| Config
    GekkoJS -->|creates| Pipeline
    Pipeline -->|manages| MarketManager
    Pipeline -->|creates| GekkoStream
    GekkoStream -->|flows through| EventEmitter
    
    MarketManager -->|produces| MarketFetcher
    MarketFetcher -->|emits candles| EventEmitter
    
    EventEmitter -->|propagates events| EventSubscriptions
    EventSubscriptions -->|routes to| TradingAdvisor
    EventSubscriptions -->|routes to| Plugins
    
    TradingAdvisor -->|uses| CandleBatcher
    TradingAdvisor -->|wraps| BaseTradingMethod
    BaseTradingMethod -->|implements| Strategies
    Strategies -->|use| Indicators
    
    Strategies -->|emit advice| EventEmitter
    EventEmitter -->|routes advice to| Trader
    EventEmitter -->|routes advice to| PaperTrader
    Trader -->|emits results| EventEmitter
    PaperTrader -->|emits results| EventEmitter
    EventEmitter -->|routes performance data to| PerformanceAnalyzer
```

Sources: [gekko.js:21-62](), [plugins/tradingAdvisor/tradingAdvisor.js:1-122](), [subscriptions.js:1-114]()

## Pipeline Architecture

The Pipeline is the backbone of Gekko, responsible for processing data from market sources through various components. The flow starts from the main entry point `gekko.js` which creates and configures the pipeline.

### Pipeline Data Flow

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        LocalDB["Local Database"]
    end
    
    subgraph "Pipeline Components"
        Market["Market"]
        MarketFetcher["Market Fetcher"]
        CandleBatcher["Candle Batcher"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Consumers"
        TradingAdvisor["Trading Advisor"]
        OtherPlugins["Other Plugins"]
    end
    
    Exchange -->|raw data| Market
    LocalDB -->|historical data| Market
    
    Market -->|1m candles| MarketFetcher
    MarketFetcher -->|candle events| GekkoStream
    GekkoStream -->|1m candles| CandleBatcher
    
    CandleBatcher -->|strategy timeframe candles| TradingAdvisor
    GekkoStream -->|events| OtherPlugins
```

The Pipeline process works as follows:

1. **Initialization**: `gekko.js` creates the pipeline with a configuration and mode
2. **Market Data Acquisition**: Market component fetches data from exchanges or local databases
3. **Candle Processing**: Market data is converted into standardized 1-minute candles
4. **Candle Batching**: For strategies requiring larger timeframes, candles are batched (e.g., into 5m, 15m, or 1h candles)
5. **Event Distribution**: Processed data is emitted as events to various subscribers

Sources: [gekko.js:46-62](), [plugins/tradingAdvisor/tradingAdvisor.js:19-35]()

## Event System

Gekko operates on an event-driven architecture, where components communicate by emitting and subscribing to events. This approach provides loose coupling between components and makes the system highly extensible.

### Event System Architecture

```mermaid
graph TD
    subgraph "Event Emitters"
        Market["Market"]
        TradingAdvisor["Trading Advisor"]
        Trader["Trader"]
        PaperTrader["Paper Trader"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    subgraph "Event Subscription System"
        Subscriptions["subscriptions.js"]
    end
    
    subgraph "Event Handlers"
        Plugin1["Plugin 1"]
        Plugin2["Plugin 2"]
        PluginN["Plugin N"]
    end
    
    Market -->|"emits(candle, marketUpdate, etc.)"| Subscriptions
    TradingAdvisor -->|"emits(advice, stratUpdate, etc.)"| Subscriptions
    Trader -->|"emits(tradeCompleted, portfolioChange, etc.)"| Subscriptions
    PaperTrader -->|"emits(tradeCompleted, portfolioChange, etc.)"| Subscriptions
    PerformanceAnalyzer -->|"emits(performanceReport, roundtrip, etc.)"| Subscriptions
    
    Subscriptions -->|"routes to processCandle()"| Plugin1
    Subscriptions -->|"routes to processAdvice()"| Plugin2
    Subscriptions -->|"routes to process*()"| PluginN
```

Key events in the system include:

| Event | Emitter | Purpose |
|-------|---------|---------|
| `candle` | Market | Provides market data in candle format |
| `stratWarmupCompleted` | TradingAdvisor | Signals that strategy has enough data to operate |
| `advice` | TradingAdvisor | Trading signal (long/short) from strategy |
| `stratUpdate` | TradingAdvisor | Updates on strategy indicators |
| `tradeInitiated` | Trader/PaperTrader | Signals that a trade is being executed |
| `tradeCompleted` | Trader/PaperTrader | Details of a completed trade |
| `portfolioChange` | Trader/PaperTrader | Updates to portfolio content |
| `performanceReport` | PerformanceAnalyzer | Trading performance summary |

The subscription system maps events to handler methods in plugins. When an event is emitted, the system finds all plugins that have registered to handle that event and calls their corresponding handler methods.

Sources: [docs/internals/events.md:1-359](), [subscriptions.js:1-114](), [plugins/eventLogger.js:1-20]()

## Market Data Management

The Market component is responsible for collecting, processing, and distributing market data. It can obtain data from live exchanges or historical databases, convert it to a standardized format, and emit it as events.

### Market Data Flow

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant Market as "Market"
    participant MarketFetcher as "MarketFetcher"
    participant GekkoStream as "GekkoStream"
    participant CandleBatcher as "CandleBatcher"
    participant TradingAdvisor as "TradingAdvisor"
    participant Strategy as "Strategy"
    
    Exchange->>Market: Raw trade data
    Market->>MarketFetcher: Process data
    MarketFetcher->>GekkoStream: emit 'candle' event
    GekkoStream->>TradingAdvisor: processCandle(candle)
    TradingAdvisor->>CandleBatcher: write([candle])
    
    Note over CandleBatcher: Accumulates candles until batch complete
    
    CandleBatcher->>TradingAdvisor: emit 'candle' (batched)
    TradingAdvisor->>Strategy: tick(candle)
    
    Note over Strategy: Processes candle with indicators
    
    Strategy->>TradingAdvisor: emit 'advice' (optional)
```

The Market Data Management process involves:

1. **Data Acquisition**: The Market component fetches data from an exchange or database
2. **Normalization**: Data is converted into standardized candles with open, high, low, close, volume
3. **Emission**: Candles are emitted as events
4. **Batching**: For strategies requiring larger timeframes, the CandleBatcher aggregates candles
5. **Processing**: Batched candles are sent to the TradingAdvisor and then to the Strategy

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:78-104]()

## Trading Advisor System

The Trading Advisor is responsible for loading the configured trading strategy, processing candles, and relaying trading advice to other components. It uses a strategy wrapper (BaseTradingMethod) that provides a common interface for all strategies.

### Trading Advisor Architecture

```mermaid
classDiagram
    class TradingAdvisor {
        -strategy
        -batcher
        -strategyName
        +processCandle(candle)
        +emitStratCandle(candle)
        +relayAdvice(advice)
    }
    
    class BaseTradingMethod {
        -indicators
        -requiredHistory
        -age
        +addIndicator(name, type, parameters)
        +addTalibIndicator(name, type, parameters)
        +addTulipIndicator(name, type, parameters)
        +update(candle)
        +tick(candle)
        +check(candle)
        +advice(direction)
    }
    
    class Strategy {
        +init()
        +check(candle)
        +update(candle)
    }
    
    class CandleBatcher {
        -size
        -candles
        +write(candles)
        +flush()
    }
    
    TradingAdvisor --> BaseTradingMethod : creates
    BaseTradingMethod <|-- Strategy : extends
    TradingAdvisor --> CandleBatcher : uses
```

The Trading Advisor workflow:

1. **Strategy Loading**: The configured strategy is loaded and wrapped with BaseTradingMethod
2. **Candle Processing**: 1-minute candles from Market are batched to the strategy's timeframe
3. **Strategy Execution**: Batched candles are passed to the strategy for analysis
4. **Advice Relaying**: When the strategy makes a trading decision, it's relayed as an advice event
5. **Event Subscription**: Other components (like Trader or PaperTrader) act on the advice

Each strategy can use various technical indicators:
- **Native Indicators**: Simple indicators implemented in JavaScript
- **Talib Indicators**: Indicators from the Technical Analysis Library
- **Tulip Indicators**: Indicators from the Tulip Indicators Library

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:1-122](), [plugins/tradingAdvisor/baseTradingMethod.js:1-334]()

## Plugin System

Gekko's plugin system allows for extending functionality without modifying the core code. Plugins subscribe to events and can react to them, allowing features like trading execution, performance analysis, and notifications.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Core Event System"
        Events["Event Emitter"]
        Subscriptions["subscriptions.js"]
    end
    
    subgraph "Plugin Types"
        subgraph "Input Plugins"
            TradingAdvisor["Trading Advisor"]
            CandleWriter["Candle Writer"]
        end
        
        subgraph "Processing Plugins"
            PaperTrader["Paper Trader"]
            Trader["Trader"]
        end
        
        subgraph "Output Plugins"
            PerformanceAnalyzer["Performance Analyzer"]
            Mailer["Mailer"]
            TelegramBot["Telegram Bot"]
        end
    end
    
    Events -->|"emits events"| Subscriptions
    Subscriptions -->|"routes to handlers"| TradingAdvisor
    Subscriptions -->|"routes to handlers"| CandleWriter
    Subscriptions -->|"routes to handlers"| PaperTrader
    Subscriptions -->|"routes to handlers"| Trader
    Subscriptions -->|"routes to handlers"| PerformanceAnalyzer
    Subscriptions -->|"routes to handlers"| Mailer
    Subscriptions -->|"routes to handlers"| TelegramBot
    
    TradingAdvisor -->|"emits advice"| Events
    Trader -->|"emits trade results"| Events
    PaperTrader -->|"emits simulated trade results"| Events
```

The plugin system works as follows:

1. **Registration**: Each plugin registers methods to handle specific events
2. **Subscription**: The subscription system maps events to plugin handler methods
3. **Event Handling**: When an event occurs, subscribed plugins' handlers are called
4. **Event Emission**: Plugins can also emit their own events for other plugins to consume

Common plugin types include:

| Plugin Type | Role | Examples |
|-------------|------|----------|
| Input | Process market data | Trading Advisor, Candle Writer |
| Processing | Act on trading signals | Paper Trader, Trader, Portfolio Manager |
| Output | Provide information to users | Performance Analyzer, Notification Plugins |

The plugin architecture makes Gekko highly extensible, allowing users to add features like:
- New trading strategies
- Support for additional exchanges
- Custom notification systems
- Performance visualization tools
- Risk management modules

Sources: [subscriptions.js:1-114](), [plugins/eventLogger.js:1-20]()

## Conclusion

Gekko's core architecture is built around a flexible event-driven system with a modular plugin architecture. This design allows for:

1. **Separation of Concerns**: Each component has a specific role
2. **Loose Coupling**: Components communicate via events rather than direct dependencies
3. **Extensibility**: New features can be added through plugins without modifying core code
4. **Flexibility**: Different market data sources, strategies, and execution methods can be swapped easily

This architecture makes Gekko a powerful, adaptable platform for cryptocurrency trading strategy development, backtesting, and execution.

Sources: [gekko.js:1-62](), [docs/internals/events.md:1-359](), [plugins/tradingAdvisor/baseTradingMethod.js:1-334]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/gekkoStream.js](core/gekkoStream.js)
- [core/markets/backtest.js](core/markets/backtest.js)
- [core/prepareDateRange.js](core/prepareDateRange.js)
- [core/tools/dateRangeScanner.js](core/tools/dateRangeScanner.js)
- [gekko.js](gekko.js)

</details>



## Purpose and Scope

The Pipeline System is the backbone of Gekko's data processing architecture. It manages the flow of market data from various sources through a series of processing components and plugins, ultimately enabling trading decisions based on this data. This document explains how the Pipeline functions, its key components, and the data flow architecture.

For information about the event-driven communication between components, see [Event System](#3.2).

## Overview

The Pipeline System connects different components of Gekko in a structured data flow, using Node.js streams as the underlying mechanism. It acts as the glue between data sources, processing modules, trading logic, and execution components.

```mermaid
flowchart TB
    subgraph "Pipeline System"
        direction TB
        Mode["Mode (backtest/realtime)"] --> Pipeline["pipeline()"]
        Config["Configuration"] --> Pipeline
        Pipeline --> MarketStream["Market Stream"]
        Pipeline --> GekkoStream["Gekko Stream"]
        
        MarketStream --> |"candles"| GekkoStream
        GekkoStream --> |"processed data"| PluginSystem["Plugin System"]
    end
```

Sources: [gekko.js:46-62]()

## Key Components

### Pipeline Function

The Pipeline function is the entry point of the system. It's invoked from the main Gekko application and is responsible for setting up the entire data processing pipeline based on the provided configuration and operating mode.

```mermaid
classDiagram
    class "pipeline()" {
        +Function initialize(config, mode)
        -Creates appropriate Market
        -Sets up GekkoStream
        -Connects components
    }
```

Sources: [gekko.js:46-62]()

### Market Component

The Market component acts as a Readable stream that produces market data (candles). Depending on the mode Gekko is operating in, different Market implementations are used:

- **Backtest Market**: Reads historical data from a local database
- **Realtime Market**: Connects to exchange APIs to fetch live market data

```mermaid
classDiagram
    class "Market" {
        <<Readable Stream>>
        +_read()
        +get()
        +processCandles()
    }
    
    class "BacktestMarket" {
        -reader
        -batchSize
        -iterator
        +get()
        +processCandles()
    }
    
    Market <|-- BacktestMarket
```

Sources: [core/markets/backtest.js:24-106]()

### GekkoStream Component

GekkoStream is a Writable stream that consumes market data candles and passes them through a series of plugins for processing. It manages the flow of data through the plugin system.

```mermaid
classDiagram
    class "GekkoStream" {
        <<Writable Stream>>
        -plugins
        -candleConsumers
        -producers
        +_write(chunk, encoding, done)
        +flushDefferedEvents()
        +finalize()
        +shutdown()
    }
```

Sources: [core/gekkoStream.js:15-119]()

## Data Flow Architecture

The Pipeline creates a unidirectional flow of data through the system. Market data enters the system as candles, flows through various processing steps, and ultimately results in trading decisions.

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        LocalDB["Local Database"]
    end
    
    subgraph "Pipeline System"
        direction LR
        MarketModule["Market Module"] --> GekkoStreamModule["GekkoStream"]
    end
    
    subgraph "Plugins"
        direction TB
        InputPlugins["Input Plugins"] --> ProcessingPlugins["Processing Plugins"]
        ProcessingPlugins --> OutputPlugins["Output Plugins"]
    end
    
    Exchange --> MarketModule
    LocalDB --> MarketModule
    GekkoStreamModule --> InputPlugins
```

Sources: [core/gekkoStream.js:15-119](), [gekko.js:46-62]()

## Pipeline Execution Process

The Pipeline execution follows these steps:

1. The main Gekko application initializes the pipeline with a configuration and mode
2. The pipeline creates appropriate Market and GekkoStream instances
3. Market begins producing candles (market data)
4. GekkoStream consumes these candles and passes them to plugins
5. Plugins process the data and may emit events for other plugins
6. Trading decisions are made based on processed data
7. Actions are executed (in live mode) or simulated (in backtest mode)

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant Pipeline as "Pipeline Function"
    participant Market as "Market"
    participant GekkoStream as "GekkoStream"
    participant Plugins as "Plugins"
    
    Main->>Pipeline: initialize(config, mode)
    Pipeline->>Market: create
    Pipeline->>GekkoStream: create(plugins)
    Pipeline->>Market: pipe(gekkoStream)
    
    loop Data Processing
        Market->>GekkoStream: push(candle)
        GekkoStream->>Plugins: processCandle(candle)
        Plugins-->>Plugins: internal communication
    end
    
    Market->>GekkoStream: push(isFinished: true)
    GekkoStream->>Plugins: finalize()
    GekkoStream->>Pipeline: end()
```

Sources: [core/gekkoStream.js:31-77](), [core/markets/backtest.js:51-106]()

## Plugin System Integration

The Pipeline System integrates tightly with Gekko's Plugin System. The GekkoStream component identifies plugins that can process candles and routes data to them appropriately.

### Plugin Types in the Pipeline

| Plugin Type | Role in Pipeline | Examples |
|-------------|------------------|----------|
| Input Plugins | Receive candles directly from GekkoStream | Candle Writer, Trading Advisor |
| Processing Plugins | Process data and may generate trading advice | Paper Trader, Live Trader |
| Output Plugins | Handle results of processing | Performance Analyzer, Notifiers |

```mermaid
flowchart TB
    GekkoStream["GekkoStream"] --> |"candles"| CandleConsumers["Candle Consumers"]
    
    subgraph "CandleConsumers"
        TradingAdvisor["Trading Advisor"]
        CandleWriter["Candle Writer"]
        OtherPlugins["Other Input Plugins"]
    end
    
    TradingAdvisor --> |"advice"| PaperTrader["Paper Trader"]
    TradingAdvisor --> |"advice"| Trader["Live Trader"]
    
    PaperTrader --> PerformanceAnalyzer["Performance Analyzer"]
    Trader --> PerformanceAnalyzer
    
    PerformanceAnalyzer --> Notifiers["Notification Plugins"]
```

Sources: [core/gekkoStream.js:15-29](), [core/gekkoStream.js:62-76]()

## Technical Implementation Details

### Stream Processing

GekkoStream extends Node.js's Writable stream and processes candles through its `_write` method. It routes each candle to all registered plugin candle processors.

In debug mode, GekkoStream includes additional safety checks to ensure plugins process candles in a timely manner, preventing system slowdowns:

```javascript
// Simplified representation of GekkoStream._write in debug mode
_write(chunk, encoding, _done) {
  // Check if processing is complete
  if(chunk.isFinished) {
    return this.finalize();
  }
  
  // Set timer to detect slow plugins
  const timer = setTimeout(() => {
    if(!relayed)
      log.error(`The plugin "${at}" has not processed a candle for 1 second.`);
  }, 1000);
  
  // Process candle through all plugins
  _.each(this.candleConsumers, function(c) {
    at = c.meta.name;
    c.processCandle(chunk, flushEvents);
  }, this);
}
```

Sources: [core/gekkoStream.js:31-77]()

### Event Broadcasting

The Pipeline System includes a mechanism for broadcasting events between plugins. When a plugin emits an event, GekkoStream ensures it's properly distributed to all relevant components:

```javascript
// Simplified representation of event broadcasting
flushDefferedEvents() {
  const broadcasted = _.find(
    this.producers,
    producer => producer.broadcastDeferredEmit()
  );

  // Recursively process until all events are handled
  if(broadcasted)
    this.flushDefferedEvents();
}
```

Sources: [core/gekkoStream.js:79-90]()

## Pipeline Shutdown Process

When data processing is complete, the Pipeline System executes a graceful shutdown sequence:

1. The Market signals completion by pushing a final candle with `isFinished: true`
2. GekkoStream calls its `finalize` method
3. The Trading Advisor is given a chance to complete any pending operations
4. All plugins have their `finalize` methods called
5. The process exits or signals completion to its parent process

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant GekkoStream as "GekkoStream"
    participant TradingAdvisor as "Trading Advisor"
    participant Plugins as "Other Plugins"
    participant Process as "Process"
    
    Market->>GekkoStream: push({isFinished: true})
    GekkoStream->>GekkoStream: finalize()
    GekkoStream->>TradingAdvisor: finish(callback)
    TradingAdvisor-->>GekkoStream: callback()
    GekkoStream->>GekkoStream: shutdown()
    GekkoStream->>Plugins: finalize(callback)
    Plugins-->>GekkoStream: callback()
    GekkoStream->>Process: exit(0) or send('done')
```

Sources: [core/gekkoStream.js:92-119](), [core/markets/backtest.js:69-77]()

## Configuration Options

The Pipeline System's behavior is configured through Gekko's main configuration system. Key configuration options that affect the Pipeline include:

- **Mode**: Determines whether to run in backtest, paper trading, or live trading mode
- **Adapter**: Specifies the database adapter for storing/retrieving market data
- **Backtest Settings**: For backtest mode, includes date range and batch size
- **Exchange Settings**: For live mode, includes exchange credentials and trading pairs

Sources: [gekko.js:47-48](), [core/markets/backtest.js:8-10]()

## Summary

The Pipeline System is the central data processing architecture of Gekko. It manages the flow of market data from sources through various processing stages and ultimately to trading decisions. By leveraging Node.js streams and an event-driven design, it creates a flexible and extensible system for algorithmic trading.

For information on how to extend this system with custom plugins, see [Plugin Architecture](#6.1).

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/events.md](docs/internals/events.md)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



The Event System is the central communication backbone of Gekko, enabling different components to interact without direct dependencies. This document explains how events flow through the system, how components emit and subscribe to events, and the standard event types used throughout Gekko.

For information about the overall architecture of Gekko, see [Core Architecture](#3), and for details about the Pipeline System that processes data, see [Pipeline System](#3.1).

## Overview of the Event-Driven Architecture

Gekko's architecture is event-driven, meaning components communicate by emitting and listening to events rather than calling each other directly. This design allows for loose coupling between components, making the system more maintainable and extensible.

Events serve as the primary means of communication between plugins and core components, enabling a modular system where functionality can be added or removed without affecting other parts of the application.

```mermaid
flowchart TB
    subgraph "Event System"
        Events["Event Bus"]
    end
    
    subgraph "Event Emitters"
        Market["Market"]
        TradingAdvisor["Trading Advisor"]
        Trader["Trader/Paper Trader"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    subgraph "Event Subscribers (Plugins)"
        Plugin1["Trading Plugin"]
        Plugin2["Notification Plugin"]
        Plugin3["Logging Plugin"]
        Plugin4["Analysis Plugin"]
    end
    
    Market -->|"emits events"| Events
    TradingAdvisor -->|"emits events"| Events
    Trader -->|"emits events"| Events
    PerformanceAnalyzer -->|"emits events"| Events
    
    Events -->|"delivers events"| Plugin1
    Events -->|"delivers events"| Plugin2
    Events -->|"delivers events"| Plugin3
    Events -->|"delivers events"| Plugin4
```

Sources: [docs/internals/events.md:1-10]()

## Event System Implementation

At its core, Gekko's event system is built on Node.js's EventEmitter pattern. Components are made into event emitters using the `makeEventEmitter` utility function, which adds event emitting capabilities to any object.

### Making Components Event Emitters

The `makeEventEmitter` function is used to add event emitter functionality to various components in Gekko. For example, the `baseTradingMethod.js` file shows how trading strategies are made event emitters:

```mermaid
classDiagram
    class EventEmitter {
        +on(event, callback)
        +emit(event, data)
        +removeListener(event, callback)
    }
    
    class BaseTradingMethod {
        +age: number
        +indicators: object
        +advice(direction)
        +notify(content)
        +emit(event, data)
        +on(event, callback)
    }
    
    EventEmitter <|-- BaseTradingMethod : enhanced by makeEventEmitter
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:88]()

The line `util.makeEventEmitter(Base);` adds EventEmitter functionality to the Base trading method class, enabling it to emit events such as:

1. `stratWarmupCompleted` - When strategy warmup is complete
2. `advice` - When the strategy has a trading recommendation
3. `stratUpdate` - When the strategy processes a new candle
4. `stratNotification` - When the strategy wants to notify about something

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:158-162](), [plugins/tradingAdvisor/baseTradingMethod.js:195-198](), [plugins/tradingAdvisor/baseTradingMethod.js:303](), [plugins/tradingAdvisor/baseTradingMethod.js:309-312]()

## Subscription System

Gekko's event system uses a subscription mechanism to connect event emitters with event handlers in plugins. This is defined in the `subscriptions.js` file, which maps emitters, events, and handler methods.

```mermaid
flowchart LR
    subgraph "subscriptions.js"
        SubscriptionDefinitions["Subscription Definitions"]
    end
    
    subgraph "Plugin"
        HandlerMethods["Handler Methods"]
    end
    
    subgraph "System"
        Emitters["Emitters"]
    end
    
    SubscriptionDefinitions -->|"defines relationship"| Emitters
    SubscriptionDefinitions -->|"specifies handler"| HandlerMethods
    Emitters -->|"emit events"| HandlerMethods
```

The subscription system is a simple but powerful mechanism that defines which events a plugin can listen to and what methods should be called when those events occur.

Sources: [subscriptions.js:1-112]()

### Subscription Definition Structure

Each subscription is defined with three key elements:

- `emitter`: The component that emits the event (e.g., 'market', 'tradingAdvisor')
- `event`: The name of the event (e.g., 'candle', 'advice')
- `handler`: The method name in the plugin that should be called when the event occurs

For example:

```javascript
{
  emitter: 'tradingAdvisor',
  event: 'advice',
  handler: 'processAdvice'
}
```

This defines that when the 'tradingAdvisor' emits an 'advice' event, the 'processAdvice' method in the subscribing plugin will be called.

Sources: [subscriptions.js:22-31]()

## Event Flow Through the System

The following diagram illustrates how events flow through Gekko's system, from market data to trading decisions:

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant Strategy
    participant Trader
    participant Plugins

    Market->>TradingAdvisor: emit "candle" event
    TradingAdvisor->>Strategy: process candle
    TradingAdvisor->>Plugins: emit "stratCandle" event
    
    Note over Strategy: Strategy analyzes candle
    
    Strategy->>TradingAdvisor: emit "advice" event
    TradingAdvisor->>Trader: relay advice
    TradingAdvisor->>Plugins: emit "advice" event
    
    Trader->>Plugins: emit "tradeInitiated" event
    
    Note over Trader: Execute trade
    
    Trader->>Plugins: emit "tradeCompleted" event
    Trader->>Plugins: emit "portfolioChange" event
```

This sequence shows how a market candle event triggers a cascade of events through the system, ultimately resulting in trading actions and notifications to plugins.

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:62-83](), [plugins/tradingAdvisor/tradingAdvisor.js:116-119]()

## Standard Events

Gekko uses a standardized set of events for communication between components. These events carry specific payloads that provide information to listeners.

### Key Event Categories

| Event Category | Emitter | Description |
|----------------|---------|-------------|
| Market Events | Market | Events related to market data (candles, updates) |
| Strategy Events | TradingAdvisor | Events related to strategy analysis and advice |
| Trade Events | Trader/PaperTrader | Events related to trade execution |
| Portfolio Events | Trader/PaperTrader | Events related to portfolio changes |
| Performance Events | PerformanceAnalyzer | Events related to performance metrics |

Sources: [docs/internals/events.md:11-31]()

### Example Event Types and Payloads

#### Market Events
- `candle`: Raw one-minute candle data from the market
  ```javascript
  {
    start: [moment object],
    open: [number],
    high: [number],
    low: [number],
    close: [number],
    vwp: [number],
    volume: [number],
    trades: [number]
  }
  ```

#### Strategy Events
- `advice`: Trading recommendation from the strategy
  ```javascript
  {
    recommendation: ["long" or "short"],
    date: [moment object],
    id: [string],
    trigger: {
      type: [trigger type],
      // Additional trigger parameters
    }
  }
  ```

#### Trade Events
- `tradeCompleted`: Details of a completed trade
  ```javascript
  {
    id: [string],
    adviceId: [number],
    action: ["buy" or "sell"],
    price: [number],
    amount: [number],
    cost: [number],
    date: [moment object],
    portfolio: [object],
    balance: [number],
    feePercent: [number],
    effectivePrice: [number]
  }
  ```

Sources: [docs/internals/events.md:37-120](), [docs/internals/events.md:190-208]()

## Subscribing to Events in Plugins

Plugins can subscribe to events by implementing handler methods that match the names defined in the subscriptions. When a plugin is loaded, Gekko automatically connects these handlers to the corresponding events.

```mermaid
classDiagram
    class Plugin {
        +processCandle(candle, next)
        +processAdvice(advice)
        +processTradeCompleted(trade)
    }
    
    class EventSystem {
        +register(plugin)
        +connectHandlers(plugin, subscriptions)
    }
    
    EventSystem --> Plugin : connects handlers to events
```

The naming convention for handler methods follows a pattern of "process" + Event Name. For example, to handle the "advice" event, a plugin would implement a method called "processAdvice".

Sources: [plugins/eventLogger.js:8-18]()

### Example: Event Logger Plugin

The Event Logger plugin demonstrates how to subscribe to and handle events in Gekko:

```javascript
// For each subscription in the system
_.each(subscriptions, sub => {
  // Check if this event is in the whitelist (if using a whitelist)
  if(config.whitelist && !config.whitelist.includes(sub.event)) {
    return;
  }

  // Create a handler method for this event
  EventLogger.prototype[sub.handler] = (event, next) => {
    log.info(`\t\t\t\t[EVENT ${sub.event}]\n`, event);
    if(_.isFunction(next))
      next();
  }
});
```

This plugin dynamically creates handler methods for all events in the system, logging the event name and data when events occur.

Sources: [plugins/eventLogger.js:8-18]()

## Asynchronous Event Handling

Some events in Gekko support asynchronous handling, which is particularly important for plugins that need to perform time-consuming operations. For these events, a callback function (`next`) is provided as a second parameter to the handler method.

```javascript
// Example of an asynchronous event handler
Plugin.prototype.processCandle = function(candle, next) {
  // Process the candle...
  
  // Call next when done
  next();
}
```

Not calling the `next` callback in asynchronous handlers can block the system, as Gekko will wait for the handler to complete before continuing.

Sources: [docs/internals/events.md:42-43]()

## Event System in the Trading Advisor

The Trading Advisor component plays a central role in Gekko's event system, acting as both an event emitter and an event consumer.

```mermaid
flowchart TD
    subgraph "Trading Advisor"
        ProcessCandle["processCandle"]
        EmitStratCandle["emitStratCandle"]
        RelayAdvice["relayAdvice"]
    end
    
    subgraph "Market"
        MarketCandle["candle event"]
    end
    
    subgraph "Strategy"
        StrategyTick["strategy.tick()"]
        StrategyAdvice["advice event"]
    end
    
    subgraph "Plugins"
        AdviceListeners["advice listeners"]
        StratCandleListeners["stratCandle listeners"]
    end
    
    MarketCandle -->|"trigger"| ProcessCandle
    ProcessCandle -->|"batch candles"| EmitStratCandle
    EmitStratCandle -->|"send to"| StrategyTick
    StrategyAdvice -->|"trigger"| RelayAdvice
    RelayAdvice -->|"broadcast to"| AdviceListeners
    EmitStratCandle -->|"broadcast to"| StratCandleListeners
```

The Trading Advisor:
1. Receives candle events from the market
2. Batches these candles to the strategy's preferred timeframe
3. Forwards the batched candles to the strategy
4. Relays advice events from the strategy to trader plugins
5. Emits additional events like `stratCandle` and `stratUpdate` for monitoring plugins

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:87-104](), [plugins/tradingAdvisor/tradingAdvisor.js:116-119]()

## Integration with the Pipeline System

The Event System works closely with Gekko's Pipeline System, with the pipeline feeding market data into the event system. While the Pipeline provides the structural flow of data, the Event System enables the communication between different components.

```mermaid
flowchart TB
    subgraph "Pipeline System"
        Market["Market"]
        -->|"data flow"| Plugins["Plugins"]
    end
    
    subgraph "Event System"
        EventEmitters["Event Emitters"]
        -->|"events"| EventHandlers["Event Handlers"]
    end
    
    Market -->|"emits events"| EventEmitters
    Plugins -->|"implements handlers"| EventHandlers
```

For more details on how the Pipeline System works, see [Pipeline System](#3.1).

## Conclusion

Gekko's Event System is a fundamental aspect of its architecture, enabling loose coupling between components and providing a framework for extending functionality through plugins. By understanding how events flow through the system, developers can effectively create custom plugins that integrate with Gekko's existing functionality or modify its behavior.

The standardized event types and subscription system make it straightforward to create new components that can seamlessly participate in the event-driven architecture, whether for trading, analysis, notification, or other purposes.

---

# Page: Market Data Management

# Market Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/markets/leech.js](core/markets/leech.js)
- [core/markets/realtime.js](core/markets/realtime.js)
- [core/tools/dataStitcher.js](core/tools/dataStitcher.js)
- [exchange/dependencyCheck.js](exchange/dependencyCheck.js)
- [importers/exchanges/bitfinex.js](importers/exchanges/bitfinex.js)
- [importers/exchanges/kraken.js](importers/exchanges/kraken.js)
- [web/state/listManager.js](web/state/listManager.js)

</details>



## Purpose and Scope

This document describes how Gekko manages market data, including acquisition, processing, storage, and retrieval. It explains the components responsible for obtaining data from cryptocurrency exchanges, how historical and real-time data are handled, and how data is prepared for use by trading strategies. 

For information about trading strategies that consume this market data, see [Trading Strategies](#5).

## Overview

Gekko's market data management system is responsible for providing candlestick (OHLCV) data to the trading advisor and other components. It supports both historical data for backtesting and real-time data for live trading.

```mermaid
flowchart TD
    subgraph "Data Sources"
        Exchanges["Exchange APIs"]
        LocalDB["Local Database Storage"]
    end
    
    subgraph "Data Acquisition"
        Importer["Exchange Importers"]
        RealTime["Real-time Markets"]
        Leech["Leech Markets"]
    end
    
    subgraph "Data Processing"
        DataStitcher["DataStitcher"]
        TradeBatcher["Trade Batcher"]
    end
    
    subgraph "Consumers"
        TradingAdvisor["Trading Advisor"]
        Backtester["Backtester"]
    end
    
    Exchanges --> Importer
    Exchanges --> RealTime
    LocalDB --> Leech
    LocalDB --> DataStitcher
    
    Importer --> LocalDB
    RealTime --> TradeBatcher
    TradeBatcher --> LocalDB
    
    Leech --> TradingAdvisor
    DataStitcher --> Backtester
    RealTime --> TradingAdvisor
```

Sources: [core/tools/dataStitcher.js](), [importers/exchanges/bitfinex.js](), [importers/exchanges/kraken.js](), [core/markets/leech.js](), [core/markets/realtime.js]()

## Market Types

Gekko supports different types of markets that provide data in different ways:

### Real-time Markets

Real-time markets connect directly to exchange APIs to stream the latest market data. This is used for live trading.

```mermaid
classDiagram
    class RealTimeMarket {
        +slug: string
        +exchange: object
    }
    
    class BudFox {
        +marketDataProvider
        +candleManager
        +emitCandles()
    }
    
    RealTimeMarket --> BudFox: uses
```

Sources: [core/markets/realtime.js]()

### Leech Markets

Leech markets are "semi-realtime" and pull candles from a local database, which is expected to be updated regularly (for example, by a separate real-time market instance running in parallel).

```mermaid
classDiagram
    class LeechMarket {
        +reader: Reader
        +latestTs: timestamp
        +get()
        +processCandles()
    }
    
    class Reader {
        +get()
    }
    
    LeechMarket --> Reader: uses
```

Sources: [core/markets/leech.js:35-89]()

## Data Import System

Gekko can import historical data from exchanges for backtesting and analysis. The import process is handled by exchange-specific importers.

### Exchange Importers

Exchange importers are responsible for fetching historical trade data from specific exchanges, handling pagination, and respecting rate limits.

```mermaid
flowchart TD
    subgraph "Exchange Importer"
        Fetcher["Exchange Fetcher\n(e.g., Bitfinex, Kraken)"]
        FetchFunction["fetch()"]
        HandleFunction["handleFetch()"]
    end
    
    subgraph "Events"
        TradesEvent["'trades' event"]
        DoneEvent["'done' event"]
    end
    
    Input["Date Range"] --> Fetcher
    Fetcher --> FetchFunction
    FetchFunction --> "Exchange API"
    "Exchange API" --> HandleFunction
    HandleFunction --> TradesEvent
    HandleFunction --> DoneEvent
    TradesEvent --> "Import Process"
    DoneEvent --> "Import Complete"
```

Sources: [importers/exchanges/bitfinex.js:63-138](), [importers/exchanges/kraken.js:22-68]()

### Import Process

1. Specify a date range to import
2. Fetcher connects to the exchange API
3. Trades are fetched in batches, handling pagination and rate limits
4. Trades are processed, filtered, and emitted as events
5. Once complete, the 'done' event is emitted

The implementation varies by exchange to handle different API formats and limitations:

| Exchange | Notable Characteristics |
|----------|-------------------------|
| Bitfinex | Uses a stride-based approach for scanning and iterating through data |
| Kraken   | Uses trade IDs for pagination, converting them to timestamps |

Sources: [importers/exchanges/bitfinex.js:73-138](), [importers/exchanges/kraken.js:24-68]()

## Data Stitcher

The `DataStitcher` is a key component that prepares historical data for trading strategies. It combines locally stored data with data from exchanges to provide a complete dataset.

```mermaid
sequenceDiagram
    participant TS as Trading Strategy
    participant DS as DataStitcher
    participant DB as Local Database
    participant EX as Exchange API
    
    TS->>DS: prepareHistoricalData()
    DS->>DB: mostRecentWindow(idealStartTime, endTime)
    DB-->>DS: localData
    
    alt Local data available
        DS->>DS: Calculate overlap needed
        DS->>EX: getTrades(idealExchangeStartTime)
        EX-->>DS: exchangeData
        
        alt Data can be stitched
            DS->>DB: get(from, to)
            DB-->>DS: rows
            DS->>TS: Write data to batcher
        end
    else No local data
        DS->>EX: getTrades(idealStartTime)
        EX-->>DS: exchangeData
    end
```

Sources: [core/tools/dataStitcher.js:39-185]()

### Stitching Process

1. Check most recent stored candle window in the local database
2. Check oldest trade reachable by the exchange API
3. Determine if there's an overlap between local and exchange data
4. If stitchable, seed the trading method with local data up to the point the exchange can provide
5. Feed the candle stream into the CandleBatcher

The DataStitcher handles various scenarios:
- No usable local data available
- Local data available but not sufficient
- Full history locally available
- Partial history locally available

Sources: [core/tools/dataStitcher.js:39-185]()

## Exchange Verification

Before attempting to fetch data, Gekko verifies that:
1. The exchange is supported
2. The required dependencies are installed
3. The requested market can be monitored

```mermaid
flowchart TD
    subgraph "Exchange Verification"
        Check1["Check Dependencies"]
        Check2["Get Exchange Capabilities"]
        Check3["Check If Can Monitor"]
        
        Error1["Die: Missing Dependencies"]
        Error2["Die: Unsupported Exchange"]
        Error3["Die: Cannot Monitor Market"]
        
        Continue["Continue Processing"]
    end
    
    Check1 -->|Missing| Error1
    Check1 -->|OK| Check2
    
    Check2 -->|Not Found| Error2
    Check2 -->|Found| Check3
    
    Check3 -->|Cannot Monitor| Error3
    Check3 -->|Can Monitor| Continue
```

Sources: [core/tools/dataStitcher.js:20-37](), [exchange/dependencyCheck.js](), [core/markets/leech.js:12-27](), [core/markets/realtime.js:8-17]()

## Data Storage and Retrieval

Imported and processed market data is stored in a local database for later retrieval. The specific database adapter is configurable.

### Reader Component

The Reader component retrieves data from the database:

```mermaid
classDiagram
    class Reader {
        +get(from, to, what, callback)
        +mostRecentWindow(from, to, callback)
        +close()
    }
    
    class DataConsumer {
        +use(data)
    }
    
    Reader --> "Database" : reads from
    Reader --> DataConsumer : provides data to
```

Sources: [core/tools/dataStitcher.js:51-231](), [core/markets/leech.js:41-68]()

## Integration with Trading System

The market data management system integrates with the trading system by:
1. Providing candles to the trading advisor
2. Ensuring enough historical data is available for strategies
3. Maintaining a continuous flow of data in live trading scenarios

The required history size is determined by the trading strategy configuration:

```
requiredHistory = config.tradingAdvisor.candleSize * config.tradingAdvisor.historySize
```

Sources: [core/tools/dataStitcher.js:50]()

## Web Interface Integration

The market data management system is integrated with the web UI through the List Manager component, which tracks running imports and provides status updates.

```mermaid
classDiagram
    class ListManager {
        -_list: array
        +add(obj): boolean
        +update(id, updates): boolean
        +get(id): object
        +push(id, prop, value): boolean
        +delete(id): boolean
        +list(): array
    }
    
    class WebUI {
        +trackImports()
    }
    
    WebUI --> ListManager : uses to track imports
```

Sources: [web/state/listManager.js]()

## Summary

Gekko's market data management system is a flexible and robust component that handles data acquisition from exchanges, local storage and retrieval, and data preparation for trading strategies. It supports both historical data for backtesting and real-time data for live trading, with mechanisms to stitch together data from multiple sources when needed.

---

# Page: Exchange Integration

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

# Page: Exchange Wrappers

# Exchange Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/introduction/supported_exchanges.md](docs/introduction/supported_exchanges.md)
- [importers/exchanges/binance.js](importers/exchanges/binance.js)
- [importers/exchanges/bitfinex.js](importers/exchanges/bitfinex.js)
- [importers/exchanges/kraken.js](importers/exchanges/kraken.js)

</details>



Exchange Wrappers form the core abstraction layer that allows Gekko to communicate with various cryptocurrency exchanges through a unified interface. They provide a standardized way to access exchange-specific functionality such as retrieving market data, executing trades, and checking account balances, regardless of the underlying exchange API's implementation details.

For information about actually executing trades and managing orders, see [Trading System](#4.2). For guidance on adding support for new exchanges, see [Adding New Exchanges](#4.3).

## Purpose and Role

Exchange Wrappers serve as adapters between Gekko's internal systems and the external cryptocurrency exchange APIs. They translate Gekko's standardized method calls into exchange-specific API requests and then transform the responses back into a format that Gekko can understand.

```mermaid
graph TB
    subgraph "Gekko Trading Bot"
        Market["Market Module"]
        Importer["Data Importer"]
        Trader["Trader Plugin"]
    end
    
    subgraph "Exchange Wrapper Layer"
        ExchangeWrappers["Exchange Wrapper Interface"]
        Binance["Binance Wrapper"]
        Bitfinex["Bitfinex Wrapper"]
        Kraken["Kraken Wrapper"]
        OtherExchanges["Other Exchange Wrappers..."]
    end
    
    subgraph "External APIs"
        BinanceAPI["Binance API"]
        BitfinexAPI["Bitfinex API"]
        KrakenAPI["Kraken API"]
        OtherAPIs["Other Exchange APIs..."]
    end
    
    Market --> ExchangeWrappers
    Importer --> ExchangeWrappers
    Trader --> ExchangeWrappers
    
    ExchangeWrappers --> Binance
    ExchangeWrappers --> Bitfinex
    ExchangeWrappers --> Kraken
    ExchangeWrappers --> OtherExchanges
    
    Binance --> BinanceAPI
    Bitfinex --> BitfinexAPI
    Kraken --> KrakenAPI
    OtherExchanges --> OtherAPIs
```

Sources: `docs/introduction/supported_exchanges.md`

## Exchange Wrapper Interface

All exchange wrappers implement a common interface that defines the methods required to interact with exchanges. This interface ensures that Gekko can work with any supported exchange without modifying the core codebase.

```mermaid
classDiagram
    class "Exchange Interface" {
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
    
    class "Binance" {
        -credentials
        -pair
        -market
        -getTrades()
        -getTicker()
        ...
    }
    
    class "Bitfinex" {
        -credentials
        -pair
        -market
        -getTrades()
        -getTicker()
        ...
    }
    
    class "Kraken" {
        -credentials
        -pair
        -market
        -getTrades()
        -getTicker()
        ...
    }
    
    "Exchange Interface" <|-- "Binance"
    "Exchange Interface" <|-- "Bitfinex"
    "Exchange Interface" <|-- "Kraken"
```

Sources: `importers/exchanges/binance.js`, `importers/exchanges/bitfinex.js`, `importers/exchanges/kraken.js`

### Core Methods

Each exchange wrapper must implement the following core methods:

1. **Market Data Methods**:
   - `getTrades(since, callback, descending)`: Retrieves historical trade data
   - `getTicker(callback)`: Gets the current market ticker (price, volume, etc.)

2. **Account Methods**:
   - `getPortfolio(callback)`: Retrieves the user's available balances
   - `getFee(callback)`: Gets the trading fee for the exchange

3. **Trading Methods**:
   - `buy(amount, price, callback)`: Places a buy order
   - `sell(amount, price, callback)`: Places a sell order
   - `getOrder(order, callback)`: Gets details about a specific order
   - `checkOrder(order, callback)`: Checks the status of an order
   - `cancelOrder(order, callback)`: Cancels an existing order

4. **Utility Methods**:
   - `roundPrice(rawPrice)`: Rounds a price value to the precision supported by the exchange
   - `roundAmount(rawAmount)`: Rounds an amount value to the precision supported by the exchange

5. **Static Methods**:
   - `getCapabilities()`: Returns the exchange's capabilities (which features it supports)

All methods that interact with the exchange API use Node.js-style callbacks for handling responses and errors, maintaining an asynchronous programming model.

Sources: `importers/exchanges/binance.js:19-22`, `importers/exchanges/bitfinex.js:14-43`, `importers/exchanges/kraken.js:24-35`

## Exchange Capabilities

Each exchange wrapper provides information about its capabilities through the `getCapabilities()` static method. These capabilities determine which Gekko features can be used with the exchange.

The three main capabilities are:

- **Monitoring**: Ability to retrieve live market data
- **Live Trading**: Ability to execute trades automatically
- **Importing**: Ability to retrieve historical market data

```mermaid
graph LR
    subgraph "Exchange Capabilities"
        Monitor["Monitoring"]
        Trade["Live Trading"]
        Import["Importing"]
    end
    
    subgraph "Gekko Features"
        LiveData["Live Data Collection"]
        Backtest["Backtesting"]
        Strategy["Strategy Execution"]
        TradingBot["Automated Trading"]
    end
    
    Monitor --> LiveData
    Monitor --> Strategy
    Import --> Backtest
    Trade --> TradingBot
```

The table below shows which exchanges support which capabilities:

| Exchange    | Monitoring | Live Trading | Importing |
|-------------|:----------:|:------------:|:---------:|
| Binance     | ✓          | ✓            | ✓         |
| Poloniex    | ✓          | ✓            | ✓         |
| GDAX        | ✓          | ✓            | ✓         |
| Bitfinex    | ✓          | ✓            | ✓         |
| Kraken      | ✓          | ✓            | ✓         |
| Bittrex     | ✓          | ✕            | ✕         |
| Bitstamp    | ✓          | ✓            | ✕         |
| Others      | Varies     | Varies       | Varies    |

Sources: `docs/introduction/supported_exchanges.md:9-34`

## Data Flow Architecture

The following diagram illustrates how data flows through Exchange Wrappers in different use cases:

```mermaid
sequenceDiagram
    participant User
    participant Gekko
    participant ExchangeWrapper
    participant ExchangeAPI
    
    Note over User,ExchangeAPI: Live Trading Flow
    User->>Gekko: Start trading
    Gekko->>ExchangeWrapper: getTicker()
    ExchangeWrapper->>ExchangeAPI: API-specific request
    ExchangeAPI-->>ExchangeWrapper: Response data
    ExchangeWrapper-->>Gekko: Standardized ticker data
    Gekko->>Gekko: Process with strategy
    Gekko->>ExchangeWrapper: buy(amount, price)
    ExchangeWrapper->>ExchangeAPI: API-specific order request
    ExchangeAPI-->>ExchangeWrapper: Order confirmation
    ExchangeWrapper-->>Gekko: Standardized order data
    
    Note over User,ExchangeAPI: Data Import Flow
    User->>Gekko: Import historical data
    Gekko->>ExchangeWrapper: getTrades(since)
    ExchangeWrapper->>ExchangeAPI: API-specific history request
    ExchangeAPI-->>ExchangeWrapper: Historical trade data
    ExchangeWrapper-->>Gekko: Standardized trade data
    Gekko->>Gekko: Store in database
```

Sources: `importers/exchanges/binance.js:19-50`, `importers/exchanges/bitfinex.js:73-138`, `importers/exchanges/kraken.js:24-68`

## Implementation Patterns

Exchange Wrappers employ several common implementation patterns to ensure robustness and maintainability:

### 1. Standardized Data Formats

All exchange-specific data formats are transformed into Gekko's standard format. For example, trade data is normalized to include:

- `tid`: A unique trade identifier
- `date`: Trade timestamp in Unix format
- `price`: The price of the trade
- `amount`: The amount of the base currency traded

Example from Bitfinex implementation:

```javascript
trades = _.map(data, function(trade) {
  return {
    tid: trade.ID,
    date: moment(trade.MTS).format('X'),
    price: +trade.PRICE,
    amount: +Math.abs(trade.AMOUNT),
  };
});
```

Sources: `importers/exchanges/bitfinex.js:19-27`

### 2. Error Handling and Retries

Exchange wrappers implement retry mechanisms to handle temporary API failures, rate limits, and network issues. This is particularly important for importing historical data where a single failure could interrupt a long-running process.

```javascript
// Example from Bitfinex
const fetch = cb => this.bitfinex.makePublicRequest(path, this.handleResponse('getTrades', cb));
retry(null, fetch, handle);
```

Sources: `importers/exchanges/bitfinex.js:41-42`

### 3. Batched Data Retrieval

When importing historical data, exchange wrappers often implement a batching strategy to retrieve data in manageable chunks. This helps with rate limits and also allows for better error recovery.

```mermaid
flowchart TD
    Start["Start Import"] --> SetTimeRange["Set Initial Time Range"]
    SetTimeRange --> FetchBatch["Fetch Batch of Trades"]
    FetchBatch --> HasTrades{"Has Trades?"}
    HasTrades -- "Yes" --> ProcessTrades["Process & Store Trades"]
    HasTrades -- "No" --> AdjustTimeRange["Adjust Time Range"]
    ProcessTrades --> IsComplete{"Import Complete?"}
    AdjustTimeRange --> IsComplete
    IsComplete -- "No" --> FetchBatch
    IsComplete -- "Yes" --> End["End Import"]
```

Sources: `importers/exchanges/binance.js:19-50`, `importers/exchanges/bitfinex.js:73-138`, `importers/exchanges/kraken.js:24-68`

## Exchange Wrapper in System Context

To better understand how Exchange Wrappers fit into the overall Gekko system, here's a context diagram:

```mermaid
graph TB
    subgraph "Core Components"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["GekkoStream"]
    end
    
    subgraph "Exchange Interface"
        ExchangeWrapper["Exchange Wrapper"]
        GekkoBroker["Gekko Broker"]
    end
    
    subgraph "Plugins"
        DataImporter["Data Importer"]
        TradingAdvisor["Trading Advisor"]
        Trader["Trader Plugin"]
    end
    
    subgraph "External"
        ExchangeAPI["Exchange API"]
        MarketData["Market Data"]
    end
    
    Pipeline --> Market
    Market --> ExchangeWrapper
    ExchangeWrapper <--> ExchangeAPI
    ExchangeAPI <--> MarketData
    
    Market --> GekkoStream
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> Trader
    Trader --> GekkoBroker
    GekkoBroker --> ExchangeWrapper
    
    DataImporter --> ExchangeWrapper
```

Sources: `importers/exchanges/binance.js`, `importers/exchanges/bitfinex.js`, `importers/exchanges/kraken.js`, `docs/introduction/supported_exchanges.md`

## Performance Considerations

When implementing or using Exchange Wrappers, it's important to consider:

1. **Rate Limits**: Each exchange has different API rate limits. Exchange wrappers implement throttling to avoid hitting these limits.

2. **Batch Sizes**: When retrieving historical data, exchanges typically limit the number of records that can be retrieved in a single request.

3. **Data Consistency**: Exchanges may structure their data differently or have different precision requirements for prices and amounts.

4. **API Stability**: Exchange APIs can change, requiring updates to the wrapper implementation.

The Exchange Wrappers in Gekko handle these concerns through various mechanisms like request throttling, data normalization, and graceful error handling.

Sources: `importers/exchanges/binance.js:19-50`, `importers/exchanges/bitfinex.js:73-138`

## Usage Summary

Exchange Wrappers are used in three primary scenarios in Gekko:

1. **Live Market Data**: Retrieving current market data for strategy analysis
2. **Historical Data Import**: Importing past trades for backtesting
3. **Trade Execution**: Executing buy and sell orders based on strategy signals

Each Exchange Wrapper provides the same interface for these operations, allowing Gekko to work with different exchanges without changing the core codebase. This abstraction is key to Gekko's flexibility and extensibility.

---

# Page: Trading System

# Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchange/exchangeUtils.js](exchange/exchangeUtils.js)
- [exchange/gekkoBroker.js](exchange/gekkoBroker.js)
- [exchange/orders/order.js](exchange/orders/order.js)
- [exchange/orders/sticky.js](exchange/orders/sticky.js)
- [exchange/trigger.js](exchange/trigger.js)
- [exchange/triggers/index.js](exchange/triggers/index.js)
- [exchange/triggers/trailingStop.js](exchange/triggers/trailingStop.js)
- [exchange/wrappers/binance.js](exchange/wrappers/binance.js)
- [exchange/wrappers/bitfinex.js](exchange/wrappers/bitfinex.js)
- [exchange/wrappers/bittrex.js](exchange/wrappers/bittrex.js)
- [exchange/wrappers/coinfalcon.js](exchange/wrappers/coinfalcon.js)
- [exchange/wrappers/gdax.js](exchange/wrappers/gdax.js)
- [exchange/wrappers/poloniex.js](exchange/wrappers/poloniex.js)
- [plugins/paperTrader/paperTrader.js](plugins/paperTrader/paperTrader.js)
- [plugins/trader/trader.js](plugins/trader/trader.js)
- [strategies/DEBUG_single-advice.js](strategies/DEBUG_single-advice.js)
- [test/triggers/trailingStop.js](test/triggers/trailingStop.js)

</details>



This document explains the trading execution system within Gekko, which is responsible for creating, managing, and executing cryptocurrency orders on exchanges. The trading system handles the transformation of trading signals into actual market orders and manages their lifecycle. For information about how trading strategies generate advice signals, see [Trading Strategies](#5).

## 1. Overview of the Trading System

Gekko's trading system transforms strategy advice into actual market orders, manages their execution, and handles error conditions. It bridges the gap between Gekko's strategic decision-making components and cryptocurrency exchanges, providing both live trading capabilities and paper trading simulation.

The system supports various order types and risk management tools like trailing stops. It provides a consistent interface across different exchanges while handling the unique requirements and limitations of each platform.

Sources: [plugins/trader/trader.js](), [exchange/gekkoBroker.js](), [exchange/orders/sticky.js]()

## 2. Trading System Architecture

```mermaid
graph TD
    subgraph "Strategy Layer"
        Strategy["Trading Strategy"]
    end

    subgraph "Trading System Core"
        Trader["Trader Plugin"]
        PaperTrader["Paper Trader"]
        GekkoBroker["Gekko Broker"]
        StickyOrder["Sticky Order"]
        Trigger["Triggers (TrailingStop)"]
        Orders["Order Management"]
    end

    subgraph "Exchange Layer"
        ExchangeWrappers["Exchange Wrappers"]
        Exchanges["Cryptocurrency Exchanges"]
    end

    Strategy -- "advice()" --> Trader
    Strategy -- "advice()" --> PaperTrader
    Trader --> GekkoBroker
    GekkoBroker --> StickyOrder
    GekkoBroker --> Trigger
    GekkoBroker --> Orders
    Trader -.-> Trigger
    GekkoBroker --> ExchangeWrappers
    ExchangeWrappers --> Exchanges
```

The trading system consists of several key components:

1. **Trader Plugin** - Receives trading advice from strategies and converts it into orders
2. **Paper Trader** - Simulates trading for backtesting and risk-free testing
3. **Gekko Broker** - Manages communication with exchanges
4. **Order Management** - Handles different order types, primarily the "sticky" order type
5. **Triggers** - Provides automated price-based actions like trailing stops
6. **Exchange Wrappers** - Provides a consistent interface to different exchanges

Sources: [plugins/trader/trader.js](), [plugins/paperTrader/paperTrader.js](), [exchange/gekkoBroker.js](), [exchange/orders/sticky.js](), [exchange/trigger.js]()

## 3. Order Execution Flow

```mermaid
sequenceDiagram
    participant Strategy
    participant Trader as "Trader Plugin"
    participant Broker as "Gekko Broker"
    participant StickyOrder
    participant Exchange as "Exchange Wrapper"
    
    Strategy->>Trader: emit advice(long/short)
    Trader->>Trader: processAdvice()
    Note over Trader: Determine amount based on portfolio
    Trader->>Trader: createOrder()
    Trader->>Broker: createOrder("sticky", side, amount)
    Broker->>Broker: syncPrivateData()
    Broker->>StickyOrder: new StickyOrder()
    StickyOrder->>StickyOrder: create(side, amount, params)
    StickyOrder->>Exchange: getTicker()
    Exchange-->>StickyOrder: ticker data
    StickyOrder->>StickyOrder: calculatePrice()
    StickyOrder->>Exchange: buy/sell(amount, price)
    Exchange-->>StickyOrder: orderId
    StickyOrder->>StickyOrder: checkOrder()
    Exchange-->>StickyOrder: order status
    alt If market moved
        StickyOrder->>Exchange: cancelOrder()
        StickyOrder->>Exchange: buy/sell(amount, newPrice)
    end
    StickyOrder-->>Trader: emit completed
    Trader->>Trader: emit tradeCompleted
```

The order execution process involves:

1. A strategy emits advice (buy/sell signal)
2. The Trader plugin processes this advice and determines the trade amount
3. The Trader creates an order through GekkoBroker
4. GekkoBroker creates a StickyOrder instance
5. The StickyOrder interacts with the exchange to place and monitor the order
6. If market conditions change, the StickyOrder adjusts by canceling and recreating orders
7. When the order completes, events are emitted back to inform the system

Sources: [plugins/trader/trader.js:140-390](), [exchange/orders/sticky.js:23-78](), [exchange/orders/sticky.js:144-478]()

## 4. StickyOrder: The Primary Order Type

Gekko primarily uses a specialized order type called "StickyOrder" which is designed to get the best possible execution in volatile cryptocurrency markets.

### Key Features of StickyOrder

| Feature | Description |
|---------|-------------|
| Dynamic Price Adjustment | Adjusts order price as market moves to maintain position at best available price |
| Limit Price Support | Can be constrained by a maximum/minimum price limit |
| Outbidding | Optional capability to outbid existing orders in the order book |
| Persistence | Continuously attempts to execute until filled or canceled |
| Partial Fill Handling | Tracks and handles partially filled orders |

### StickyOrder State Machine

```mermaid
stateDiagram-v2
    [*] --> INITIALIZING
    INITIALIZING --> SUBMITTED: submit order
    SUBMITTED --> OPEN: order accepted
    OPEN --> CHECKING: regular interval check
    CHECKING --> CHECKED: status received
    CHECKED --> MOVING: price changed
    MOVING --> SUBMITTED: cancel & recreate
    CHECKED --> OPEN: still open
    CHECKED --> FILLED: order completed
    CHECKED --> CANCELLED: order cancelled
    CHECKED --> ERROR: error occurred
    MOVING --> FILLED: order filled before cancel
    FILLED --> [*]
    CANCELLED --> [*]
    REJECTED --> [*]
    ERROR --> [*]
```

#### How StickyOrder Works:

1. When created, it fetches the current ticker and calculates the initial price
2. It submits the order to the exchange at the calculated price
3. Periodically checks the order status and current market price
4. If the market price moves, it cancels the existing order and creates a new one at the updated price
5. Continues this process until the order is fully filled or canceled
6. Handles partial fills by adjusting the remaining amount for subsequent orders

Sources: [exchange/orders/sticky.js:23-78](), [exchange/orders/sticky.js:144-178](), [exchange/orders/sticky.js:278-396](), [exchange/orders/sticky.js:447-479]()

## 5. Trading Triggers

Gekko supports automated trading triggers that can execute actions based on price movements. The primary trigger type is the Trailing Stop.

### Trailing Stop Trigger

The Trailing Stop automatically sells a position if the price drops by a specified amount or percentage from its peak:

```mermaid
graph LR
    subgraph "Trailing Stop Mechanism"
        Price["Current Price"] --> Compare["Compare to High-Water Mark"]
        Compare --> |"Price > High-Water Mark"| Update["Update High-Water Mark & Trail Point"]
        Compare --> |"Price <= Trail Point"| Trigger["Trigger Sell Order"]
        Update --> NewCheck["Check Next Price"]
        NewCheck --> Compare
    end
```

#### How Trailing Stop Works:

1. Initialize with an initial price and a trail amount
2. As price increases, the "high-water mark" and "trail point" move up
3. The trail point is always set at (high-water mark - trail amount)
4. If price falls to or below the trail point, the trigger fires
5. When triggered, it automatically initiates a sell order

#### Using Trailing Stops in Strategies

Strategies can include a trailing stop in their advice:

```
this.advice({
  direction: 'long',
  trigger: {
    type: 'trailingStop',
    trailValue: 0.05  // 5% trailing stop
  }
});
```

When this advice is processed, Gekko creates a TrailingStop instance that monitors prices. If the price falls below the trail point, it automatically sells the position.

Sources: [exchange/triggers/trailingStop.js](), [exchange/trigger.js](), [plugins/trader/trader.js:336-365](), [plugins/paperTrader/paperTrader.js:186-219]()

## 6. Exchange Integration

Gekko connects to cryptocurrency exchanges through a consistent interface provided by exchange wrappers.

```mermaid
classDiagram
    class GekkoBroker {
        +createOrder(type, side, amount)
        +syncPrivateData()
        +setTicker()
        +isValidOrder()
        +createTrigger()
    }
    
    class ExchangeWrapper {
        <<interface>>
        +getTicker()
        +getPortfolio()
        +getFee()
        +buy(amount, price)
        +sell(amount, price)
        +checkOrder(order)
        +getOrder(order)
        +cancelOrder(order)
        +roundAmount(amount)
        +roundPrice(price)
    }
    
    class BinanceWrapper {
        +handleResponse()
        +processResponse()
        +outbidPrice()
    }
    
    class PoloniexWrapper {
        +processResponse()
        +findLastOrder()
        +outbidPrice()
    }
    
    class GDAXWrapper {
        +processResponse()
        +getMaxDecimalsNumber()
    }
    
    GekkoBroker --> ExchangeWrapper: uses
    ExchangeWrapper <|-- BinanceWrapper: implements
    ExchangeWrapper <|-- PoloniexWrapper: implements
    ExchangeWrapper <|-- GDAXWrapper: implements
```

### Exchange Wrapper Interface

Each exchange wrapper implements a consistent API including:

| Method | Description |
|--------|-------------|
| getTicker() | Get current market prices |
| getPortfolio() | Get account balances |
| getFee() | Get trading fee information |
| buy/sell() | Place buy/sell orders |
| checkOrder() | Check status of an order |
| getOrder() | Get detailed order information |
| cancelOrder() | Cancel an active order |
| roundAmount/roundPrice() | Format values according to exchange requirements |

### Exchange-Specific Features

Some exchange wrappers implement additional features:

- **outbidPrice()**: Used by some exchanges to place orders just above/below the current best price
- **Recovery mechanisms**: Different exchanges have different error patterns that require specific recovery logic
- **Rate limiting**: Handling of exchange-specific API rate limits
- **Format requirements**: Each exchange has specific formatting requirements for order sizes and prices

Sources: [exchange/gekkoBroker.js:14-177](), [exchange/wrappers/binance.js:12-125](), [exchange/wrappers/poloniex.js:7-128](), [exchange/wrappers/gdax.js:13-155]()

## 7. Paper Trading vs. Live Trading

Gekko supports both paper trading (simulation) and live trading, with an almost identical interface but different underlying implementations.

### Comparison of Paper Trading and Live Trading

| Aspect | Paper Trading | Live Trading |
|--------|---------------|--------------|
| Execution | Simulated locally | Real orders on exchanges |
| Risk | No real funds used | Real cryptocurrency used |
| Fee Calculation | Uses configured fee values | Uses actual exchange fees |
| Order Types | Simplified simulation | Full order lifecycle management |
| Triggers | Simulated | Real market monitoring |
| Portfolio | Virtual balances | Actual exchange balances |
| Order Execution | Immediate | Subject to market liquidity |
| Slippage | Configurable simulation | Real market conditions |

### Paper Trader Implementation

The Paper Trader processes strategy advice similar to the live Trader, but it:

1. Updates a simulated portfolio instead of placing real orders
2. Calculates fees based on configuration settings
3. Simulates triggering of trailing stops and other triggers
4. Provides the same event interface as the live trader for compatibility with the rest of Gekko

Sources: [plugins/paperTrader/paperTrader.js:14-281](), [plugins/trader/trader.js:12-412]()

## 8. Error Handling and Retry Mechanisms

Trading on cryptocurrency exchanges requires robust error handling due to API instability, rate limits, and other issues.

### Types of Errors Handled

1. **Connection issues**: Network timeouts, connection resets, DNS failures
2. **Exchange maintenance**: API maintenance windows, temporary outages
3. **Rate limiting**: Exceeding exchange API rate limits
4. **Order errors**: Insufficient funds, minimum order requirements
5. **Market conditions**: Orders that cannot be executed due to market conditions

### Retry Strategy

Gekko uses a sophisticated retry system:

```mermaid
flowchart TD
    A["API Call"] --> B{"Error?"}
    B -->|"Yes"| C{"Recoverable?"}
    B -->|"No"| D["Process Response"]
    C -->|"Yes"| E{"Retry limit exceeded?"}
    C -->|"No"| F["Fatal Error"]
    E -->|"No"| G["Backoff & Retry"]
    E -->|"Yes"| F
    G --> A
    D --> H["Success"]
```

The retry mechanism categorizes errors as:

- **Fatal errors**: Errors that cannot be recovered from (e.g., invalid API credentials)
- **Recoverable errors**: Temporary issues that may resolve with a retry (e.g., network timeouts)
- **Unknown result errors**: Errors where the operation might have succeeded but the response was lost

For recoverable errors, the system implements exponential backoff to avoid overwhelming the exchange API.

Sources: [exchange/exchangeUtils.js:7-47](), [exchange/wrappers/binance.js:74-135](), [exchange/wrappers/poloniex.js:30-146](), [exchange/wrappers/coinfalcon.js:41-146]()

## 9. Integration with Trading Strategies

The trading system receives advice from trading strategies through the event system:

```mermaid
sequenceDiagram
    participant Strategy
    participant Event as "Event System"
    participant Trader
    participant GekkoBroker
    
    Strategy->>Event: emit 'advice'
    Event->>Trader: processAdvice(advice)
    Note over Trader: Validate & prepare order
    
    alt Valid order
        Trader->>GekkoBroker: createOrder(type, side, amount)
        GekkoBroker-->>Trader: order object
        
        Trader->>Event: emit 'tradeInitiated'
        
        alt Order completed
            Trader->>Event: emit 'tradeCompleted'
        else Order error
            Trader->>Event: emit 'tradeErrored'
        else Order cancelled
            Trader->>Event: emit 'tradeCancelled'
        end
    else Invalid order
        Trader->>Event: emit 'tradeAborted'
    end
```

Strategy advice includes:
- **Direction**: 'long' (buy) or 'short' (sell)
- **Optional trigger**: Configuration for trailing stops or other triggers

For more details on how strategies generate advice, see [Trading Strategies](#5) and [Trading Advisor](#5.1).

Sources: [plugins/trader/trader.js:140-228](), [plugins/paperTrader/paperTrader.js:117-167]()

## 10. Configuration Options

The trading system can be configured through several settings in the Gekko configuration file:

| Setting | Description | Default |
|---------|-------------|---------|
| enabled | Enable or disable live trading | false |
| exchange | The exchange to trade on | (required) |
| currency | The quote currency for trading | (required) |
| asset | The base asset for trading | (required) |
| private.key | API key for exchange | (required) |
| private.secret | API secret for exchange | (required) |
| tradingAdvisor.enabled | Enable the trading advisor | true |
| paperTrader.enabled | Enable paper trading simulation | false |
| paperTrader.feeMaker | Maker fee percentage for paper trading | 0.25 |
| paperTrader.feeTaker | Taker fee percentage for paper trading | 0.25 |
| paperTrader.slippage | Simulated slippage percentage | 0.05 |

Sources: [plugins/trader/trader.js:12-47](), [plugins/paperTrader/paperTrader.js:14-44]()

## 11. Summary

Gekko's trading system provides a robust framework for executing trading strategies on cryptocurrency exchanges. The system:

1. Translates strategy advice into exchange orders
2. Manages order lifecycle, including adjustments for changing market conditions
3. Provides risk management tools like trailing stops
4. Offers both live trading and paper trading simulation
5. Handles exchange-specific requirements and error conditions
6. Implements sophisticated retry mechanisms for API reliability

The primary components (Trader plugin, GekkoBroker, StickyOrder, and exchange wrappers) work together to provide a complete trading execution system that can operate across multiple exchanges with consistent behavior.

Sources: [plugins/trader/trader.js](), [exchange/gekkoBroker.js](), [exchange/orders/sticky.js](), [exchange/trigger.js]()

---

# Page: Adding New Exchanges

# Adding New Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pipeline.js](core/pipeline.js)
- [docs/extending/add_a_plugin.md](docs/extending/add_a_plugin.md)
- [docs/extending/add_an_exchange.md](docs/extending/add_an_exchange.md)
- [docs/internals/gekko_ui.md](docs/internals/gekko_ui.md)
- [docs/introduction/supported_exchanges.md](docs/introduction/supported_exchanges.md)
- [importers/exchanges/binance.js](importers/exchanges/binance.js)
- [web/routes/baseConfig.js](web/routes/baseConfig.js)

</details>



This document provides comprehensive guidance on integrating new cryptocurrency exchanges into the Gekko trading bot. It covers the requirements, implementation details, and testing procedures necessary to add support for a new exchange. For information on how to use existing exchanges, see [Exchange Integration](#4) and [Exchange Wrappers](#4.1).

## 1. Exchange Integration Overview

In Gekko's architecture, exchanges are abstracted through "exchange wrappers" that provide a consistent interface for communicating with different cryptocurrency exchanges. The Gekko Broker component acts as an intermediary between trading strategies and these exchange wrappers, allowing the system to trade on any supported exchange using the same code.

```mermaid
flowchart TD
    subgraph "Gekko Architecture"
        Strategy["Trading Strategy"] --> |"advice()"| TradingAdvisor["Trading Advisor"]
        TradingAdvisor --> |"processAdvice()"| Trader["Trader"]
        Trader --> |"creates orders"| GekkoBroker["Gekko Broker"]
        GekkoBroker --> |"uses"| ExchangeWrapper["Exchange Wrapper"]
        ExchangeWrapper --> |"API calls"| ExchangeAPI["Exchange API"]
    end
```

Sources: docs/extending/add_an_exchange.md

## 2. File Structure and Location

When adding a new exchange to Gekko, you need to create an exchange wrapper file in the correct location:

```mermaid
graph TD
    subgraph "File Structure"
        GekkoRoot["gekko/"] --> Exchange["exchange/"]
        Exchange --> Wrappers["wrappers/"]
        Wrappers --> NewExchange["your-exchange.js"]
    end
```

The exchange file must be named using the slug of the exchange name (lowercase, no spaces) with a `.js` extension. For example, the Binance exchange wrapper is defined in `gekko/exchange/wrappers/binance.js`.

Sources: docs/extending/add_an_exchange.md:7

## 3. Required Dependencies

It's recommended to use an existing npm module that handles API communication with your exchange rather than implementing API calls from scratch. This separates the Gekko-specific logic from the raw API interaction.

```javascript
// Example from an exchange wrapper
const ExchangeAPI = require('exchange-api-npm-module');
```

If no suitable npm module exists for your exchange, you may need to create one, as was done for Bitstamp.

Sources: docs/extending/add_an_exchange.md:9

## 4. Required Methods

Your exchange wrapper must implement several methods for Gekko to work properly. These methods can be divided into two categories:

### 4.1 Basic Methods (Required for Paper Trading)

```mermaid
classDiagram
    class ExchangeWrapper {
        +getTrades(since, callback, descending)
        +static getCapabilities()
    }
```

- `getTrades(since, callback, descending)`: Retrieves historical trade data
- `static getCapabilities()`: Returns information about exchange capabilities

With just these methods, Gekko can perform paper trading and backtesting but not live trading.

### 4.2 Trading Methods (Required for Live Trading)

```mermaid
classDiagram
    class ExchangeWrapper {
        +getTicker(callback)
        +getFee(callback)
        +getPortfolio(callback)
        +getLotSize(tradeType, amount, size, callback)
        +buy(amount, price, callback)
        +sell(amount, price, callback)
        +getOrder(order, callback)
        +checkOrder(order, callback)
        +cancelOrder(order, callback)
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
        +isValidPrice(price)*
        +isValidLot(price, amount)*
    }
    note for ExchangeWrapper "* Optional methods"
```

Sources: docs/extending/add_an_exchange.md:14-123

## 5. Method Implementation Details

### 5.1 getTrades

```javascript
this.watcher.getTrades(since, callback, descending);
```

Retrieves historical trades. Parameters:
- `since`: A timestamp to fetch trades from (if provided)
- `callback`: Function(err, trades) that will receive the trades
- `descending`: Boolean indicating order (true = newest first)

The `trades` parameter in the callback should be an array of objects, each containing:
- `date`: Unix timestamp (string or int)
- `price`: Price in currency per 1 asset (float)
- `amount`: Amount of asset (float)
- `tid`: Trade ID (float)

Sources: docs/extending/add_an_exchange.md:22-36

### 5.2 Trading Methods

| Method | Purpose | Callback Parameters |
|--------|---------|---------------------|
| `getTicker` | Get current bid/ask prices | (err, ticker) - ticker must have `bid` and `ask` properties |
| `getFee` | Get exchange fee | (err, fee) - fee is a float (e.g., 0.2% = 0.002) |
| `getPortfolio` | Get current balances | (err, portfolio) - portfolio is array of {name, amount} objects |
| `getLotSize` | Get minimum trade size | (err, lot) - lot is an object with `amount` and `purchase` properties |
| `buy`/`sell` | Create buy/sell orders | (err, order) - order is an ID to reference this order later |
| `getOrder` | Get order details | (err, order) - order has `price`, `amount`, and `date` properties |
| `checkOrder` | Check order status | (err, result) - result has `open`, `executed`, and optionally `filledAmount` |
| `cancelOrder` | Cancel an open order | (err, filled, fill) - filled is boolean, fill optionally has amount info |

Sources: docs/extending/add_an_exchange.md:41-109

### 5.3 Price and Amount Rounding

```javascript
this.exchange.roundPrice(rawPrice);
this.exchange.roundAmount(rawAmount);
```

These methods handle rounding prices and amounts to values acceptable by the exchange. You can return strings if the exchange requires specific number formats (e.g., avoiding scientific notation).

Sources: docs/extending/add_an_exchange.md:100-109

### 5.4 Optional Validation Methods

```javascript
this.exchange.isValidPrice(price); // Returns boolean
this.exchange.isValidLot(price, amount); // Returns boolean
```

Implement these only if the exchange has specific restrictions on prices or lot sizes.

Sources: docs/extending/add_an_exchange.md:113-123

## 6. Error Handling

Your exchange wrapper must handle errors properly and implement retry logic for temporary issues. Gekko provides a retry helper for implementing exponential backoff.

Error objects should be classified as:
- Fatal errors: Pass directly to callback (e.g., invalid API keys)
- Retryable errors: Set `error.notFatal = true` (e.g., network timeouts)
- Temporary errors: Set `error.retry = n` where n is number of retry attempts (e.g., balance not updated yet)

```mermaid
sequenceDiagram
    participant Gekko as Gekko Broker
    participant Wrapper as Exchange Wrapper
    participant API as Exchange API
    
    Gekko->>Wrapper: buy(amount, price, callback)
    Wrapper->>API: Make API call
    
    alt API Success
        API-->>Wrapper: Success response
        Wrapper-->>Gekko: Normalized response
    else API Failure (Temporary)
        API-->>Wrapper: Error response
        Wrapper->>Wrapper: Classify error (notFatal=true)
        Wrapper->>Wrapper: Retry with backoff
        Wrapper->>API: Retry API call
        API-->>Wrapper: Success response
        Wrapper-->>Gekko: Normalized response
    else API Failure (Fatal)
        API-->>Wrapper: Error response
        Wrapper->>Wrapper: Classify as fatal
        Wrapper-->>Gekko: Error callback
    end
```

Sources: docs/extending/add_an_exchange.md:125-136

## 7. Exchange Capabilities

You must implement a static `getCapabilities()` method that returns detailed information about your exchange. This informs Gekko about which features your exchange supports.

```javascript
ExchangeWrapper.getCapabilities = function() {
  return {
    name: 'Exchange Name',
    slug: 'exchange_slug',
    currencies: ['USD', 'EUR', ...],
    assets: ['BTC', 'ETH', ...],
    markets: [
      { pair: ['USD', 'BTC'], minimalOrder: { amount: 1, unit: 'currency' } },
      // more market pairs...
    ],
    requires: ['key', 'secret', ...],
    fetchTimespan: 60,
    tid: 'tid',
    providesHistory: 'date', // or 'tid' or false
    maxHistoryFetch: null, // or a number
    tradable: true,
    gekkoBroker: '0.6.2',
    limitedCancelConfirmation: false
  };
}
```

Key properties explained:
- `name`: Proper name of the exchange
- `slug`: Slug name (must match filename in `gekko/exchanges/`)
- `currencies`/`assets`: Supported currencies and assets
- `markets`: Available trading pairs with minimal order sizes
- `requires`: Required API credentials
- `providesHistory`: How the exchange provides historical data
- `tradable`: Whether the exchange supports automatic trading
- `gekkoBroker`: Compatible version of Gekko Broker

Sources: docs/extending/add_an_exchange.md:137-181

## 8. Testing Your Exchange Implementation

To test your exchange implementation, you should:

1. Start with paper trading to verify market data retrieval
2. Test live trading with minimal amounts
3. Verify all required methods work correctly

The minimum functionality checklist:
- [ ] `getTrades` returns properly formatted trade history
- [ ] `getCapabilities` returns valid exchange information
- [ ] Price and amount rounding functions work correctly

For trading, additionally test:
- [ ] `getTicker` returns current prices
- [ ] `getPortfolio` returns current balances
- [ ] Buy and sell orders can be created
- [ ] Orders can be checked and canceled

Sources: docs/extending/add_an_exchange.md

## 9. Example: Capabilities from Bitstamp

The Bitstamp exchange implementation provides a good reference for how to structure the `getCapabilities()` method:

```javascript
Trader.getCapabilities = function () {
  return {
    name: 'Bitstamp',
    slug: 'bitstamp',
    currencies: ['USD', 'EUR'],
    assets: ['BTC', 'EUR'],
    maxTradesAge: 60,
    maxHistoryFetch: null,
    markets: [
      { pair: ['USD', 'BTC'], minimalOrder: { amount: 1, unit: 'currency' } },
      { pair: ['EUR', 'BTC'], minimalOrder: { amount: 1, unit: 'currency' } },
      { pair: ['USD', 'EUR'], minimalOrder: { amount: 1, unit: 'currency' } }
    ],
    requires: ['key', 'secret', 'username'],
    fetchTimespan: 60,
    tid: 'tid',
    gekkoBroker: '0.6.2',
    limitedCancelConfirmation: false
  };
}
```

Sources: docs/extending/add_an_exchange.md:158-181

## 10. Supported Exchanges Reference

Gekko currently supports several exchanges with varying levels of functionality. When implementing a new exchange, you can refer to these as examples.

| Exchange Features | Monitoring | Live Trading | Importing |
|-------------------|:----------:|:------------:|:---------:|
| Binance           | ✓          | ✓            | ✓         |
| Poloniex          | ✓          | ✓            | ✓         |
| GDAX              | ✓          | ✓            | ✓         |
| Kraken            | ✓          | ✓            | ✓         |
| Bitfinex          | ✓          | ✓            | ✓         |
| And more...       |            |              |           |

Check the existing exchange implementations in `gekko/exchange/wrappers/` for reference code.

Sources: docs/introduction/supported_exchanges.md:1-66

## 11. Contributors

When you successfully implement a new exchange, consider submitting a pull request to add it to the main Gekko repository so others can benefit from your work.

Sources: docs/extending/add_an_exchange.md

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commandline/plugins.md](docs/commandline/plugins.md)
- [docs/internals/architecture.md](docs/internals/architecture.md)
- [docs/internals/events.md](docs/internals/events.md)
- [docs/introduction/about_gekko.md](docs/introduction/about_gekko.md)
- [docs/strategies/creating_a_strategy.md](docs/strategies/creating_a_strategy.md)
- [docs/strategies/introduction.md](docs/strategies/introduction.md)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



This document outlines how trading strategies work within the Gekko trading bot ecosystem. Trading strategies are the core decision-making components that analyze market data using technical indicators to generate buy/sell signals. For information about the Trading Advisor component that manages these strategies, see [Trading Advisor](#5.1).

## Overview

Trading strategies in Gekko analyze market data (candles) to make trading decisions. They can use various technical indicators, implement custom logic, and emit advice signals that trigger trades in either paper trading or live trading modes.

```mermaid
flowchart TB
    subgraph "Market Data Sources"
        Exchange["Exchange APIs"]
        Database["Historical Database"]
    end
    
    subgraph "Trading Advisor"
        CandleBatcher["Candle Batcher"]
        Strategy["Trading Strategy"]
        Indicators["Indicators"]
    end
    
    subgraph "Trading Execution"
        PaperTrader["Paper Trader"]
        LiveTrader["Live Trader"]
    end

    Exchange --> CandleBatcher
    Database --> CandleBatcher
    CandleBatcher --> Strategy
    Strategy <--> Indicators
    Strategy -- "advice event" --> PaperTrader
    Strategy -- "advice event" --> LiveTrader
```

Sources: [docs/internals/events.md](), [plugins/tradingAdvisor/tradingAdvisor.js](), [docs/strategies/creating_a_strategy.md]()

## Strategy Architecture

Trading strategies are built on a modular architecture that facilitates code reuse and extension through inheritance.

```mermaid
classDiagram
    class BaseTradingMethod {
        +age: number
        +indicators: object
        +requiredHistory: number
        +init()
        +update(candle)
        +check(candle)
        +log()
        +end()
        +addIndicator(name, type, parameters)
        +addTalibIndicator(name, type, parameters)
        +addTulipIndicator(name, type, parameters)
        +advice(direction)
        +notify(content)
    }
    
    class UserStrategy {
        +init()
        +update(candle)
        +check(candle)
        +log()
        +end()
    }
    
    BaseTradingMethod <|-- UserStrategy
    
    class TradingAdvisor {
        +batcher: CandleBatcher
        +strategy: WrappedStrategy
        +processCandle(candle)
        +emitStratCandle(candle)
        +relayAdvice(advice)
    }
    
    TradingAdvisor o-- BaseTradingMethod : manages
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js](), [plugins/tradingAdvisor/tradingAdvisor.js]()

### Base Trading Method

All trading strategies extend the Base Trading Method, which handles:

- Indicator management (native, TA-lib, and Tulip indicators)
- Strategy lifecycle management
- Advice generation and emission
- Event handling

The base method is defined in [plugins/tradingAdvisor/baseTradingMethod.js]() and is wrapped by the Trading Advisor plugin.

### Strategy Lifecycle Methods

Each strategy implements several key methods that are called at different points:

| Method | Description | When It's Called |
|--------|-------------|------------------|
| `init()` | Initialize indicators and strategy state | Once, when strategy starts |
| `update(candle)` | Update strategy state with new data | On each new candle |
| `check(candle)` | Determine if a trade should be made | After update (if warmup completed) |
| `log()` | Output debug information | After update (if debug mode enabled) |
| `end()` | Clean up resources | When strategy is shutting down |

Sources: [docs/strategies/creating_a_strategy.md:52-61](), [plugins/tradingAdvisor/baseTradingMethod.js:30-84]()

## Strategy Execution Flow

The following sequence diagram illustrates how strategies process market data and generate trading advice:

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant Indicators
    participant Trader
    
    Market->>TradingAdvisor: emit 'candle'
    TradingAdvisor->>CandleBatcher: write([candle])
    
    alt If batch complete
        CandleBatcher->>TradingAdvisor: emit 'candle'
        TradingAdvisor->>Strategy: tick(candle)
        Strategy->>Indicators: update(candle)
        
        alt If warmup completed
            Strategy->>Strategy: check(candle)
            opt If advice generated
                Strategy->>TradingAdvisor: emit 'advice'
                TradingAdvisor->>Trader: processAdvice(advice)
            end
        end
    end
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:86-103](), [plugins/tradingAdvisor/baseTradingMethod.js:90-204]()

## Strategy Implementation

### Strategy Boilerplate

A basic strategy implementation looks like:

```javascript
// Let's create our own strategy
var strat = {};

// Prepare everything our strat needs
strat.init = function() {
  // Initialize indicators, set required history, etc.
}

// What happens on every new candle?
strat.update = function(candle) {
  // Update state with new candle data
}

// For debugging purposes.
strat.log = function() {
  // Log strategy state when debug enabled
}

// Based on the newly calculated information, check if we should act
strat.check = function(candle) {
  // Check indicators and possibly issue trading advice
}

// Optional for executing code after completion of a backtest
strat.end = function() {
  // Clean up or output final analysis
}

module.exports = strat;
```

Sources: [docs/strategies/creating_a_strategy.md:14-49]()

### Adding Indicators

Strategies can use three types of indicators:

1. **Native Indicators** - Implemented within Gekko
2. **TA-lib Indicators** - From the Technical Analysis library
3. **Tulip Indicators** - From the Tulip Indicators library

Example of adding indicators in the `init()` function:

```javascript
// Add a native indicator
this.addIndicator('mynativemacd', 'MACD', {short: 10, long: 20, signal: 9});

// Add a TA-lib indicator
this.addTalibIndicator('mytalibmacd', 'macd', {
  optInFastPeriod: 10, 
  optInSlowPeriod: 21, 
  optInSignalPeriod: 9
});

// Add a Tulip indicator
this.addTulipIndicator('mytulipmacd', 'macd', {
  optInFastPeriod: 10, 
  optInSlowPeriod: 21, 
  optInSignalPeriod: 9
});
```

Sources: [docs/strategies/creating_a_strategy.md:116-158](), [plugins/tradingAdvisor/baseTradingMethod.js:221-237]()

### Generating Trading Advice

Strategies generate trading advice using the `advice()` method:

```javascript
// In check function:
this.advice({
  direction: 'long', // or 'short'
  trigger: { // optional, for trailing stops
    type: 'trailingStop',
    trailPercentage: 5
  }
});
```

This emits an `advice` event that the trading systems respond to.

Sources: [docs/strategies/creating_a_strategy.md:80-92](), [plugins/tradingAdvisor/baseTradingMethod.js:241-306]()

## Event Communication

Strategies communicate with the rest of Gekko through an event system. Key events include:

| Event | Description | Data |
|-------|-------------|------|
| `stratWarmupCompleted` | Emitted when the strategy has processed enough historical data | Start time |
| `advice` | Emitted when a strategy recommends a trade | Direction and optional trigger info |
| `stratUpdate` | Emitted when the strategy processes a new candle | Candle date and indicator values |
| `stratNotification` | Emitted when the strategy has a notification to share | Notification content |

Sources: [docs/internals/events.md:59-117](), [subscriptions.js:22-46]()

## Strategy Configuration

Strategies can be configured through the `config.js` file or the web UI:

```javascript
// Global trading advisor settings
config.tradingAdvisor = {
  enabled: true,
  method: 'MACD', // Strategy name
  candleSize: 60,  // Candle size in minutes
  historySize: 10  // How much candles to build before starting
}

// Strategy-specific settings
config.MACD = {
  short: 10,
  long: 21,
  signal: 9,
  thresholds: {
    down: -0.025,
    up: 0.025,
    persistence: 1
  }
}
```

Sources: [docs/strategies/creating_a_strategy.md:160-174](), [docs/commandline/plugins.md:20-25]()

## Strategy Warmup Process

Many indicators require historical data to produce valid signals. The strategy warmup process ensures that indicators have enough data before generating advice:

```mermaid
flowchart LR
    subgraph "Strategy Initialization"
        Init["1. init() called"] --> SetRequired["2. Set requiredHistory"]
    end
    
    subgraph "Candle Processing"
        NewCandle["3. New candle received"] --> IncrementAge["4. Increment age"]
        IncrementAge --> UpdateIndicators["5. Update indicators"]
        UpdateIndicators --> CheckWarmup{"6. age >= requiredHistory?"}
        CheckWarmup -- "No" --> WaitForNextCandle["Wait for next candle"]
        CheckWarmup -- "Yes" --> WarmupComplete["7. Emit stratWarmupCompleted"]
        WarmupComplete --> RunCheck["8. Begin calling check()"]
    end
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:133-168](), [plugins/tradingAdvisor/tradingAdvisor.js:19-36]()

## Built-in Strategies

Gekko comes with several example strategies:

| Strategy | Description | Key Parameters |
|----------|-------------|----------------|
| DEMA | Uses Exponential Moving Average crossovers | short/long periods, up/down thresholds |
| MACD | Moving Average Convergence Divergence | short/long/signal periods, thresholds, persistence |
| PPO | Percentage Price Oscillator | short/long/signal periods, thresholds, persistence |
| RSI | Relative Strength Index | interval, low/high thresholds, persistence |
| StochRSI | Stochastic Relative Strength Index | interval, low/high thresholds, persistence |
| CCI | Commodity Channel Index | constant, history, up/down thresholds |
| talib-macd | MACD using TA-lib | fastPeriod, slowPeriod, signalPeriod, thresholds |
| tulip-macd | MACD using Tulip indicators | fastPeriod, slowPeriod, signalPeriod, thresholds |

Sources: [docs/strategies/introduction.md:12-192]()

## Creating Custom Strategies

To create a custom strategy:

1. Create a new JavaScript file in the `strategies` directory
2. Implement the required methods (init, update, check)
3. Add indicators in the init method
4. Implement your trading logic in the check method
5. Export the strategy object
6. Configure Gekko to use your strategy by setting `config.tradingAdvisor.method` to your strategy's name

For detailed information on creating custom strategies, see [Creating Strategies](#5.2).

Sources: [docs/strategies/creating_a_strategy.md]()

---

# Page: Trading Advisor

# Trading Advisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/events.md](docs/internals/events.md)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



The Trading Advisor is a core component in Gekko's trading system architecture. It serves as the bridge between market data and trading strategies, orchestrating the execution of trading strategies, and relaying trading signals (advice) to traders. This document covers the internal workings and architecture of the Trading Advisor module. For information about creating custom strategies, see [Creating Strategies](#5.2).

## Overview

The Trading Advisor is implemented as a plugin that handles:

1. Creating and managing the configured trading strategy
2. Batching market candles to the configured size
3. Processing candles through the strategy
4. Relaying advice from the strategy to traders
5. Managing the strategy warmup period

It serves as the operational core of Gekko's strategy execution framework.

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:1-123]()

## Architecture

The Trading Advisor connects market data to trading strategies through a pipeline architecture. Here's a diagram showing its place in Gekko's event flow:

```mermaid
flowchart TD
    subgraph "Market Data Flow"
        Market["Market"] -->|"candle event"| TradingAdvisor["Trading Advisor"]
    end

    subgraph "Trading Advisor Components"
        TradingAdvisor -->|"write([candle])"| CandleBatcher["CandleBatcher"]
        CandleBatcher -->|"candle event"| TradingAdvisor
        TradingAdvisor -->|"tick(candle)"| Strategy["Strategy (BaseTradingMethod)"]
        Strategy -->|"advice event"| TradingAdvisor
    end

    subgraph "Downstream Consumers"
        TradingAdvisor -->|"advice event"| Traders["Traders (Paper/Live)"]
        TradingAdvisor -->|"stratUpdate event"| UI["UI/Plugins"]
        TradingAdvisor -->|"stratCandle event"| StratConsumers["Strategy Consumers"]
    end
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:86-119](), [plugins/tradingAdvisor/baseTradingMethod.js:87-118]()

## Key Components

### 1. Actor Class

The main Trading Advisor implementation is in the `Actor` class in the `tradingAdvisor.js` file. This class:

- Sets up the strategy
- Creates a candle batcher
- Receives market candles
- Emits strategy events

```mermaid
classDiagram
    class Actor {
        +strategyName: String
        +batcher: CandleBatcher
        +strategy: WrappedStrategy
        +candle: Object
        +next: Function
        +setupStrategy()
        +processCandle(candle, done)
        +emitStratCandle(candle)
        +relayAdvice(advice)
        +processTradeCompleted(trade)
        +finish(done)
    }
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:14-37](), [plugins/tradingAdvisor/tradingAdvisor.js:39-84]()

### 2. BaseTradingMethod (Strategy Base Class)

The `BaseTradingMethod` class (`baseTradingMethod.js`) serves as the parent class for all trading strategies, providing common functionality:

- Indicator management
- Strategy warmup handling
- Advice generation
- Event emission

```mermaid
classDiagram
    class BaseTradingMethod {
        +age: Number
        +processedTicks: Number
        +indicators: Object
        +requiredHistory: Number
        +completedWarmup: Boolean
        +asyncIndicatorRunner: AsyncIndicatorRunner
        +tick(candle, done)
        +propogateTick(candle)
        +advice(direction)
        +addIndicator(name, type, parameters)
        +addTalibIndicator(name, type, parameters)
        +addTulipIndicator(name, type, parameters)
        +update(candle)
        +check(candle)
        +notify(content)
    }
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:30-85](), [plugins/tradingAdvisor/baseTradingMethod.js:241-306]()

### 3. CandleBatcher

The CandleBatcher takes 1-minute candles from the market and batches them into the configured candle size for strategy processing.

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:19](), [plugins/tradingAdvisor/tradingAdvisor.js:78-83]()

## Initialization and Startup Flow

When Gekko starts, the Trading Advisor initializes in the following sequence:

1. Create a new CandleBatcher with the configured candle size
2. Identify and load the configured strategy
3. Wrap the strategy in the BaseTradingMethod
4. Set up event listeners
5. In realtime mode, prepare historical data for warmup
6. Begin processing candles

```mermaid
sequenceDiagram
    participant Pipeline
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant DataStitcher

    Pipeline->>TradingAdvisor: initialize
    TradingAdvisor->>CandleBatcher: create(candleSize)
    TradingAdvisor->>TradingAdvisor: setupStrategy()
    TradingAdvisor->>Strategy: new WrappedStrategy(settings)
    
    alt if realtime mode
        TradingAdvisor->>DataStitcher: new Stitcher(batcher)
        TradingAdvisor->>DataStitcher: prepareHistoricalData(done)
    end
    
    Pipeline->>TradingAdvisor: processCandle(candle, done)
    TradingAdvisor->>CandleBatcher: write([candle])
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:14-37](), [plugins/tradingAdvisor/tradingAdvisor.js:39-62]()

## Candle Processing Flow

The Trading Advisor processes market data as follows:

1. Receives 1-minute candles from the market
2. Writes candles to the CandleBatcher
3. When the CandleBatcher completes a batch (accumulates enough candles):
   - Emits a 'stratCandle' event
   - Sends the batched candle to the strategy via tick()
4. Strategy processes the candle and may emit advice
5. Trading Advisor relays advice to traders

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant Traders

    Market->>TradingAdvisor: emit 'candle'
    TradingAdvisor->>TradingAdvisor: processCandle(candle, done)
    TradingAdvisor->>CandleBatcher: write([candle])
    
    alt If batch complete
        CandleBatcher->>TradingAdvisor: emit 'candle'
        TradingAdvisor->>TradingAdvisor: emitStratCandle(candle)
        TradingAdvisor->>Strategy: tick(candle, next)
        Strategy->>Strategy: calculateSyncIndicators(candle)
        Strategy->>Strategy: propogateTick(candle)
        
        alt If warmup completed
            Strategy->>Strategy: check(candle)
            Strategy->>TradingAdvisor: emit 'advice'
            TradingAdvisor->>TradingAdvisor: relayAdvice(advice)
            TradingAdvisor->>Traders: emit 'advice'
        end
        
        Strategy->>TradingAdvisor: emit 'stratUpdate'
    end
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:87-104](), [plugins/tradingAdvisor/baseTradingMethod.js:90-110](), [plugins/tradingAdvisor/baseTradingMethod.js:134-204]()

## Strategy Warmup

Trading strategies often require historical data to initialize technical indicators. The Trading Advisor manages this warmup process:

1. Sets the required history size (from configuration)
2. Tracks the age of the strategy (number of candles processed)
3. Determines when the strategy has seen enough candles for warmup
4. Emits a 'stratWarmupCompleted' event when warmup is complete
5. Only allows the strategy to emit advice after warmup

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:71-74](), [plugins/tradingAdvisor/baseTradingMethod.js:139-163]()

## Technical Indicators

The Trading Advisor provides three ways to add indicators to strategies:

1. Native indicators (through `addIndicator`)
2. Talib indicators (through `addTalibIndicator`)
3. Tulip indicators (through `addTulipIndicator`)

The BaseTradingMethod automatically loads all native indicators from the `methods/indicators` directory and makes them available to strategies.

```mermaid
flowchart TD
    subgraph "Indicator Management"
        Strategy["Strategy"] -->|"addIndicator()"| NativeIndicators["Native Indicators"]
        Strategy -->|"addTalibIndicator()"| TalibIndicators["Talib Indicators"]
        Strategy -->|"addTulipIndicator()"| TulipIndicators["Tulip Indicators"]
        
        AsyncRunner["AsyncIndicatorRunner"] --- TalibIndicators
        AsyncRunner --- TulipIndicators
        
        Strategy -->|"update indicators"| NativeIndicators
        AsyncRunner -->|"processCandle"| TalibIndicators
        AsyncRunner -->|"processCandle"| TulipIndicators
    end
```

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:12-28](), [plugins/tradingAdvisor/baseTradingMethod.js:221-237]()

## Advice System

Strategies emit trading signals through the `advice()` method, which the Trading Advisor relays to traders:

1. Strategy calls `this.advice('long')` or `this.advice('short')`
2. BaseTradingMethod emits an 'advice' event
3. Trading Advisor receives the advice and adds timestamp information
4. Trading Advisor relays the advice to subscribers (typically traders)

The advice can also include more complex instructions, such as trailing stops.

Sources: [plugins/tradingAdvisor/baseTradingMethod.js:241-306](), [plugins/tradingAdvisor/tradingAdvisor.js:115-119]()

## Events

The Trading Advisor emits and subscribes to the following events:

| Event | Direction | Description |
|-------|-----------|-------------|
| `candle` | Inbound | Receives 1-minute candles from the market |
| `stratWarmupCompleted` | Outbound | Signals that strategy warmup is complete |
| `advice` | Outbound | Trading signals from the strategy |
| `stratCandle` | Outbound | Emits the candles processed by the strategy |
| `stratUpdate` | Outbound | Updates with indicator values |
| `stratNotification` | Outbound | Custom notifications from the strategy |
| `tradeCompleted` | Inbound | Receives information about completed trades |

Sources: [docs/internals/events.md:12-123](), [subscriptions.js:22-46]()

## Configuration

The Trading Advisor is configured through the `tradingAdvisor` section in the configuration file:

| Setting | Description |
|---------|-------------|
| `method` | The name of the strategy to use |
| `candleSize` | Size of candles for the strategy in minutes |
| `historySize` | Number of candles required for warmup |

Example configuration:

```
tradingAdvisor: {
  enabled: true,
  method: 'MACD',
  candleSize: 60,
  historySize: 10
}
```

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:21-22](), [plugins/tradingAdvisor/baseTradingMethod.js:38-74]()

## Integration with Strategies

Trading strategies are loaded dynamically based on the configured `method`. The Trading Advisor:

1. Loads the strategy module from the methods directory
2. Extends the BaseTradingMethod with the strategy's functions
3. Creates an instance of the strategy with the configuration
4. Sets up event listeners for strategy events

This architecture allows strategies to focus on trading logic while the Trading Advisor handles all the infrastructure.

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:39-84]()

## Summary

The Trading Advisor is the central component for strategy execution in Gekko. It manages the lifecycle of trading strategies, from initialization and warmup to processing market data and emitting trading signals. By abstracting away the complexity of indicator management, event handling, and candle processing, it allows strategy developers to focus on implementing their trading logic.

---

# Page: Creating Strategies

# Creating Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commandline/plugins.md](docs/commandline/plugins.md)
- [docs/internals/architecture.md](docs/internals/architecture.md)
- [docs/introduction/about_gekko.md](docs/introduction/about_gekko.md)
- [docs/strategies/creating_a_strategy.md](docs/strategies/creating_a_strategy.md)
- [docs/strategies/introduction.md](docs/strategies/introduction.md)

</details>



This page explains how to create custom trading strategies for the Gekko trading bot. Strategies are a core component of Gekko that analyze market data and make trading decisions based on technical indicators. For information about the Trading Advisor component that manages strategies, see [Trading Advisor](#5.1). For details about the technical indicators available for use in strategies, see [Technical Indicators](#5.3).

## Understanding Strategies in Gekko

Strategies in Gekko are JavaScript modules that analyze market data and produce trading advice. They receive candle data (OHLC - Open, High, Low, Close prices, volume, and weighted average price) and use technical analysis to determine when to buy or sell.

```mermaid
flowchart TD
    subgraph "Gekko Strategy System"
        Market["Market Data"] --> GekkoStream["Gekko Stream"]
        GekkoStream --> TradingAdvisor["Trading Advisor Plugin"]
        TradingAdvisor --> Strategy["Your Custom Strategy"]
        Strategy <--> Indicators["Technical Indicators"]
        Strategy --> Advice["Trading Advice (long/short)"]
        
        Advice --> PaperTrader["Paper Trader Plugin"]
        Advice --> Trader["Trader Plugin (Live Trading)"]
    end
```

Sources: [docs/strategies/creating_a_strategy.md:5-11](), [docs/internals/architecture.md:26-27]()

## Strategy Lifecycle

Gekko executes your strategy methods in a specific sequence:

```mermaid
sequenceDiagram
    participant Gekko as "Gekko System"
    participant Strategy as "Your Strategy"
    participant Indicators as "Technical Indicators"
    
    Note over Gekko,Strategy: Start Phase
    Gekko->>Strategy: init()
    Strategy->>Indicators: Register indicators
    
    Note over Gekko,Strategy: For Each Candle
    Gekko->>Strategy: update(candle)
    Strategy->>Indicators: Update with new data
    
    alt Warmup Completed
        Gekko->>Strategy: log() (only when debug enabled)
        Gekko->>Strategy: check(candle) 
        
        alt Strategy decides to trigger advice
            Strategy->>Gekko: this.advice({direction: 'long'|'short'})
        end
    end
    
    Note over Gekko,Strategy: Backtest Completion (not in live mode)
    Gekko->>Strategy: end()
```

Sources: [docs/strategies/creating_a_strategy.md:51-61](), [docs/strategies/creating_a_strategy.md:62-94]()

## Strategy Boilerplate

Here is the basic structure of a Gekko strategy:

```javascript
// Let's create our own strategy
var strat = {};

// Prepare everything our strat needs
strat.init = function() {
  // your code!
}

// What happens on every new candle?
strat.update = function(candle) {
  // your code!
}

// For debugging purposes.
strat.log = function() {
  // your code!
}

// Based on the newly calculated
// information, check if we should
// update or not.
strat.check = function(candle) {
  // your code!
}

// Optional for executing code
// after completion of a backtest.
// This block will not execute in
// live use as a live gekko is
// never ending.
strat.end = function() {
  // your code!
}

module.exports = strat;
```

Sources: [docs/strategies/creating_a_strategy.md:13-49]()

## Strategy Functions in Detail

### init Function

The `init` function is executed when the trading strategy starts. Use this function to:
1. Initialize state variables
2. Register technical indicators
3. Set required history length

Example:

```javascript
strat.init = function() {
  // Initialize state
  this.trend = 'none';
  
  // Require 5 candles before generating advice
  this.requiredHistory = 5;
  
  // Add a MACD indicator
  var parameters = {short: 10, long: 20, signal: 9};
  this.addIndicator('macd', 'MACD', parameters);
}
```

Sources: [docs/strategies/creating_a_strategy.md:62-64](), [docs/strategies/creating_a_strategy.md:75-78]()

### update Function

The `update` function executes on every new candle. It receives the latest candle data and allows you to update your strategy's state based on this new information.

Example:

```javascript
strat.update = function(candle) {
  // You can access candle properties like this
  var currentPrice = candle.close;
  
  // Update your internal state
  this.lastPrice = currentPrice;
  
  // Your indicator values are automatically updated
  var macdValue = this.indicators.macd.result;
}
```

Sources: [docs/strategies/creating_a_strategy.md:66-68](), [docs/strategies/creating_a_strategy.md:94-103]()

### log Function

The `log` function is for debugging and runs on each candle when the `debug` flag is enabled. Use it to output important state information.

Example:

```javascript
strat.log = function() {
  var macdValue = this.indicators.macd.result;
  log.debug('Current MACD value:', macdValue);
}
```

Sources: [docs/strategies/creating_a_strategy.md:70-72](), [docs/strategies/creating_a_strategy.md:186-195]()

### check Function

The `check` function is where you implement your trading logic. It runs after the `update` function on each candle, but only after the warmup period is completed.

Example:

```javascript
strat.check = function(candle) {
  var macdResult = this.indicators.macd.result;
  
  // Simple MACD crossover strategy
  if(macdResult > 0 && this.trend !== 'long') {
    this.trend = 'long';
    this.advice({ direction: 'long' });
  } else if(macdResult < 0 && this.trend !== 'short') {
    this.trend = 'short';
    this.advice({ direction: 'short' });
  }
}
```

Sources: [docs/strategies/creating_a_strategy.md:74-94]()

### end Function

The `end` function is optional and only executes after completing a backtest. It will not run in live trading mode.

Example:

```javascript
strat.end = function() {
  // Calculate final performance statistics
  log.debug('Strategy finished with trend:', this.trend);
}
```

Sources: [docs/strategies/creating_a_strategy.md:40-47]()

## Candle Data Structure

Each candle object contains the following properties:

| Property | Description |
|----------|-------------|
| `candle.close` | The closing price of the candle |
| `candle.high` | The highest price of the candle |
| `candle.low` | The lowest price of the candle |
| `candle.open` | The opening price of the candle |
| `candle.volume` | The trading volume during that candle |
| `candle.trades` | Number of trades in that candle |
| `candle.start` | A moment.js object representing the start time of the candle |

Sources: [docs/strategies/creating_a_strategy.md:94-103](), [docs/strategies/creating_a_strategy.md:109]()

## Using Technical Indicators

Gekko supports three types of indicators:

1. Native indicators (built into Gekko)
2. TA-lib indicators (technical analysis library)
3. Tulip indicators (another technical analysis library)

```mermaid
classDiagram
    class Strategy {
        +init()
        +update(candle)
        +log()
        +check(candle)
        +end()
        +advice(direction)
    }
    
    class Indicators {
        <<interface>>
        +result
        +update(candle)
    }
    
    class NativeIndicator {
        +result
        +update(candle)
    }
    
    class TalibIndicator {
        +result
        +update(candle)
    }
    
    class TulipIndicator {
        +result
        +update(candle)
    }
    
    Strategy --> "many" Indicators : uses
    Indicators <|.. NativeIndicator
    Indicators <|.. TalibIndicator
    Indicators <|.. TulipIndicator
```

Sources: [docs/strategies/creating_a_strategy.md:115-132](), [docs/strategies/creating_a_strategy.md:156-158]()

### Adding Indicators

You can add indicators in your strategy's `init` function:

```javascript
// Add a native indicator
this.addIndicator('name', 'type', parameters);

// Add a TA-lib indicator
this.addTalibIndicator('name', 'type', parameters);

// Add a Tulip indicator
this.addTulipIndicator('name', 'type', parameters);
```

Example with MACD indicator:

```javascript
// Native MACD
var parameters = {short: 10, long: 20, signal: 9};
this.addIndicator('mynativemacd', 'MACD', parameters);

// TA-lib MACD
var parameters = {optInFastPeriod: 10, optInSlowPeriod: 21, optInSignalPeriod: 9};
this.addTalibIndicator('mytalibmacd', 'macd', parameters);

// Tulip MACD
var parameters = {optInFastPeriod: 10, optInSlowPeriod: 21, optInSignalPeriod: 9};
this.addTulipIndicator('mytulipmacd', 'macd', parameters);
```

Sources: [docs/strategies/creating_a_strategy.md:122-151](), [docs/strategies/creating_a_strategy.md:156-158]()

### Accessing Indicator Results

After adding indicators, you can access their results in your strategy methods:

```javascript
// In your update or check function
var result = this.indicators.mytalibmacd.result;
```

See [Technical Indicators](#5.3) for a complete list of available indicators and their parameters.

Sources: [docs/strategies/creating_a_strategy.md:153-154]()

## Strategy Parameters

You can create custom configuration settings for your strategies, allowing you to run the same strategy with different parameters for different markets.

Create a configuration file in the `config/strategies` directory with the same name as your strategy:

```javascript
// config/strategies/mystrategy.js
config.custom = {
  my_custom_setting: 10,
};
```

Access these settings in your strategy:

```javascript
// In your strategy code
log.debug(this.settings.my_custom_setting); // Logs 10
```

Sources: [docs/strategies/creating_a_strategy.md:160-172]()

## External Libraries

Gekko provides access to several useful libraries that you can use in your strategies:

```javascript
// At the top of your strategy file
var _ = require('lodash');
var async = require('async');
var log = require('../core/log.js');
```

Sources: [docs/strategies/creating_a_strategy.md:176-195]()

## Generating Trading Advice

To generate trading advice in your strategy's `check` function, use the `advice` method:

```javascript
// Go long (buy)
this.advice({ direction: 'long' });

// Go short (sell)
this.advice({ direction: 'short' });

// With a trailing stop (only for 'long')
this.advice({
  direction: 'long',
  trigger: {
    type: 'trailingStop',
    trailPercentage: 5
    // or: trailValue: 100
  }
});
```

Sources: [docs/strategies/creating_a_strategy.md:82-92]()

## Important Considerations

When creating strategies, keep these points in mind:

1. Set your strategy in the configuration by setting `config.tradingAdvisor.strategy` to the name of your strategy file.

2. The `update` function runs for every new candle, with candle size configured at `config.tradingAdvisor.candleSize`.

3. Set the `historySize` configuration parameter equal to your `requiredHistory` value to ensure Gekko has enough initial data.

4. Never rely on system time - use `candle.start` instead, as your strategy will run both in live markets and during backtesting.

Sources: [docs/strategies/creating_a_strategy.md:104-109](), [docs/commandline/plugins.md:20-24]()

## Example Complete Strategy

Here's a simple complete strategy that uses a moving average crossover:

```javascript
// Simple Moving Average Crossover Strategy
var strat = {};

strat.init = function() {
  this.requiredHistory = 50; // Needs at least 50 candles
  
  // Add two moving average indicators
  this.addIndicator('shortMA', 'SMA', { length: 10 });
  this.addIndicator('longMA', 'SMA', { length: 20 });
  
  this.trend = 'none'; // Current market trend
};

strat.update = function(candle) {
  // Everything gets updated automatically
};

strat.log = function() {
  var shortMA = this.indicators.shortMA.result;
  var longMA = this.indicators.longMA.result;
  
  log.debug('Short MA:', shortMA);
  log.debug('Long MA:', longMA);
  log.debug('Current trend:', this.trend);
};

strat.check = function(candle) {
  var shortMA = this.indicators.shortMA.result;
  var longMA = this.indicators.longMA.result;
  
  // If short crosses above long, go long
  if(shortMA > longMA && this.trend !== 'long') {
    this.trend = 'long';
    this.advice({ direction: 'long' });
  }
  // If short crosses below long, go short
  else if(shortMA < longMA && this.trend !== 'short') {
    this.trend = 'short';
    this.advice({ direction: 'short' });
  }
};

strat.end = function() {
  log.debug('Strategy finished!');
};

module.exports = strat;
```

Sources: [docs/strategies/creating_a_strategy.md:13-49](), [docs/strategies/introduction.md:25-47]()

## Conclusion

Creating strategies in Gekko allows you to implement custom trading logic based on technical analysis. By following the structure outlined in this document and understanding the lifecycle of a strategy, you can develop sophisticated trading systems tailored to your specific needs.

For inspiration and examples, review the built-in strategies that come with Gekko, such as MACD, RSI, and DEMA. Don't hesitate to share your strategies with the Gekko community once you've developed and tested them.

Sources: [docs/strategies/creating_a_strategy.md:198-199](), [docs/strategies/introduction.md:11-23]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/strategies/tulip-adx.toml](config/strategies/tulip-adx.toml)
- [core/budfox/marketFetcher.js](core/budfox/marketFetcher.js)
- [core/budfox/tradeBatcher.js](core/budfox/tradeBatcher.js)
- [core/candleBatcher.js](core/candleBatcher.js)
- [core/talib.js](core/talib.js)
- [core/tulind.js](core/tulind.js)
- [strategies/tulip-adx.js](strategies/tulip-adx.js)

</details>



This page documents the technical indicators available in Gekko and how they can be used in trading strategies. Technical indicators are mathematical calculations based on price, volume, or open interest of a security to predict price movements. In Gekko, they are used by trading strategies to make trading decisions.

For information on how to create strategies that use these indicators, see [Creating Strategies](#5.2).

## Overview

Gekko supports three major sources of technical indicators:

1. **Native Indicators** - Simple indicators implemented directly in Gekko
2. **TALib Indicators** - Indicators from the Technical Analysis Library (TALib)
3. **Tulip Indicators** - Indicators from the Tulip Indicators Library

These indicators process market data (candles) and provide calculations that strategies can use to determine when to enter or exit positions.

## Indicator Libraries and Integration

### Library Architecture

Gekko uses a wrapper-based approach to integrate external indicator libraries. This allows for a consistent interface across different indicator sources and simplifies the usage of indicators in strategies.

```mermaid
flowchart TD
    subgraph "Trading Strategies"
        Strategy["Trading Strategy"]
    end
    
    subgraph "Indicator System"
        IndicatorInterface["Indicator Interface"]
        
        subgraph "Native Indicators"
            NativeIndicators["Gekko Native Indicators"]
        end
        
        subgraph "External Libraries"
            TALib["TALib Wrapper\n(core/talib.js)"]
            Tulind["Tulip Indicators Wrapper\n(core/tulind.js)"]
        end
    end
    
    subgraph "Market Data"
        Candles["Price Candles"]
    end
    
    Candles --> IndicatorInterface
    IndicatorInterface --> NativeIndicators
    IndicatorInterface --> TALib
    IndicatorInterface --> Tulind
    NativeIndicators --> Strategy
    TALib --> Strategy
    Tulind --> Strategy
```

Sources: [core/talib.js](), [core/tulind.js]()

### Data Flow Through Indicators

The following diagram illustrates how market data flows through the system and is processed by indicators before being used by strategies:

```mermaid
sequenceDiagram
    participant Exchange
    participant MarketFetcher as "MarketFetcher\n(budfox/marketFetcher.js)"
    participant TradeBatcher as "TradeBatcher\n(budfox/tradeBatcher.js)"
    participant CandleBatcher as "CandleBatcher\n(candleBatcher.js)"
    participant Strategy as "Trading Strategy"
    participant Indicators as "Technical Indicators"
    
    Exchange->>MarketFetcher: Raw trade data
    MarketFetcher->>TradeBatcher: Process trades
    TradeBatcher->>CandleBatcher: Batched trades
    CandleBatcher->>Strategy: Candles of desired timeframe
    Strategy->>Indicators: Request indicator calculation
    Indicators->>Strategy: Return indicator values
    Strategy->>Strategy: Make trading decision
```

Sources: [core/budfox/marketFetcher.js](), [core/budfox/tradeBatcher.js](), [core/candleBatcher.js]()

## Using Indicators in Strategies

### Adding Indicators to a Strategy

Indicators can be added to strategies using one of three methods:

1. **Native Indicators**: `this.addIndicator(name, type, parameters)`
2. **TALib Indicators**: `this.addTalibIndicator(name, type, parameters)`
3. **Tulip Indicators**: `this.addTulipIndicator(name, type, parameters)`

### Example Strategy Using Indicators

Here's an example of a strategy that uses the ADX (Average Directional Index) indicator from the Tulip Indicators library:

```javascript
var method = {};

method.init = function() {
  this.name = 'tulip-adx'
  this.trend = 'none';
  this.requiredHistory = this.tradingAdvisor.historySize;
  this.addTulipIndicator('myadx', 'adx', this.settings);
}

method.check = function(candle) {
  var price = candle.close;
  var adx = this.tulipIndicators.myadx.result.result;

  if(this.settings.thresholds.down > adx && this.trend !== 'short') {
    this.trend = 'short';
    this.advice('short');
  } else if(this.settings.thresholds.up < adx && this.trend !== 'long'){
    this.trend = 'long';
    this.advice('long');
  }
}

module.exports = method;
```

Sources: [strategies/tulip-adx.js]()

### Configuration Example

The indicators are configured through the strategy's configuration file:

```toml
historySize = 80
optInTimePeriod = 15
candleSize = 10

[thresholds]
up = 30
down = 20
```

Sources: [config/strategies/tulip-adx.toml]()

## Available Indicators

### TALib Indicators

TALib provides a comprehensive set of technical indicators. Here's a categorized list of some of the indicators available through the TALib wrapper:

#### Overlap Studies
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- Double Exponential Moving Average (DEMA)
- Bollinger Bands (BBANDS)

#### Momentum Indicators
- Relative Strength Index (RSI)
- Stochastic Oscillator (STOCH)
- Moving Average Convergence Divergence (MACD)
- Rate of Change (ROC)

#### Volume Indicators
- On Balance Volume (OBV)
- Volume Weighted Average Price (VWAP)
- Accumulation/Distribution Line (AD)

#### Volatility Indicators
- Average True Range (ATR)
- Standard Deviation (STDDEV)

#### Pattern Recognition
- Candlestick pattern recognition (over 60 patterns including Doji, Hammer, Engulfing, etc.)

Sources: [core/talib.js:54-976]()

### Tulip Indicators

Tulip Indicators offers another set of technical indicators with a different implementation. Some of the key indicators available:

#### Overlap Studies
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- Hull Moving Average (HMA)
- Volume Weighted Moving Average (VWMA)

#### Momentum Indicators
- Relative Strength Index (RSI)
- Commodity Channel Index (CCI)
- Awesome Oscillator (AO)
- Williams %R (WILLR)

#### Volume Indicators
- On Balance Volume (OBV)
- Volume Oscillator (VOSC)

#### Volatility Indicators
- Average True Range (ATR)
- Volatility

#### Trend Indicators
- Average Directional Movement Index (ADX)
- Directional Movement (DI)
- Parabolic SAR (PSAR)

Sources: [core/tulind.js:49-998]()

## Indicator Implementation Details

### Wrapper Architecture

Both TALib and Tulip Indicators use a similar wrapper pattern that handles:

1. Validating parameters
2. Executing the indicator calculation
3. Processing the results into a consistent format
4. Handling callback-based asynchronous execution

```mermaid
classDiagram
    class IndicatorWrapper {
        +methods
        +verifyParams()
        +execute()
    }
    
    class IndicatorMethod {
        +requires
        +create()
    }
    
    class IndicatorFunction {
        +process(data, callback)
    }
    
    IndicatorWrapper *-- IndicatorMethod: contains many
    IndicatorMethod --> IndicatorFunction: creates
    
    class Strategy {
        +indicators
        +addIndicator()
        +addTalibIndicator()
        +addTulipIndicator()
    }
    
    Strategy --> IndicatorFunction: uses
```

Sources: [core/talib.js:16-31](), [core/tulind.js:15-45]()

### TALib Integration

TALib indicators are integrated through a wrapper that:

1. Validates the indicator exists in the TALib library
2. Verifies required parameters are provided
3. Converts Gekko's candle format to TALib's expected input format
4. Executes the indicator and returns the result

Example of the execute function in TALib wrapper:

```javascript
var execute = function(callback, params) {
    var talibCallback = function(err, result) {
        if(err) return callback(err);
        callback(null, result.result);
    };

    var talibLegacyCallback = function(result) {
        var error = result.error;
        talibCallback.apply(this, [error, result]);
    };

    return talib.execute(params, talibGTEv103 ? talibCallback : talibLegacyCallback);
}
```

Sources: [core/talib.js:16-31]()

### Tulip Indicators Integration

The Tulip Indicators wrapper follows a similar pattern but with some differences in how results are processed:

```javascript
var execute = function(callback, params) {
    var tulindCallback = function(err, result) {
        if (err) return callback(err);
        var table = {}
        for (var i = 0; i < params.results.length; ++i) {
            table[params.results[i]] = result[i];
        }
        callback(null, table);
    };

    return params.indicator.indicator(params.inputs, params.options, tulindCallback);
}
```

Sources: [core/tulind.js:15-27]()

## Parameters and Configuration

Most indicators require configuration parameters to determine their behavior. These parameters vary by indicator but commonly include:

### Common Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| optInTimePeriod | The number of periods to use in the calculation | 14 (for a 14-period RSI) |
| optInFastPeriod | The number of periods for the fast moving average (in indicators like MACD) | 12 |
| optInSlowPeriod | The number of periods for the slow moving average | 26 |
| optInSignalPeriod | The number of periods for the signal line | 9 |
| optInNbStdDevs | The number of standard deviations (for Bollinger Bands) | 2 |
| optInMAType | The type of moving average to use | 0 (Simple), 1 (Exponential) |

Sources: [core/talib.js:1152-1168](), [core/tulind.js:189-201]()

## Best Practices for Using Indicators

1. **Understand the indicator's purpose**: Each indicator is designed to measure specific market conditions. Understanding what an indicator is measuring is crucial for proper use.

2. **Consider timeframes carefully**: Indicators can produce different signals on different timeframes. Choose a timeframe appropriate for your trading strategy.

3. **Test combinations of indicators**: Often, the most effective strategies use multiple indicators to confirm signals.

4. **Avoid redundancy**: Using multiple indicators that measure the same market characteristic can lead to false confidence. Choose diverse indicators.

5. **Be aware of indicator lag**: Many indicators are lagging by nature. Understanding this lag is important when making trading decisions.

## Integration with Trading Advisor

The Trading Advisor component manages the lifecycle of strategies and their indicators. It ensures that indicators receive the correct market data and that strategy decisions are properly propagated.

```mermaid
flowchart TD
    subgraph "Trading System"
        MarketData["Market Data"]
        TradingAdvisor["Trading Advisor"]
        Strategy["Strategy"]
        Indicators["Technical Indicators"]
        Advice["Trading Advice"]
    end
    
    MarketData -->|"Candles"| TradingAdvisor
    TradingAdvisor -->|"tick(candle)"| Strategy
    Strategy -->|"calculate()"| Indicators
    Indicators -->|"result"| Strategy
    Strategy -->|"advice()"| TradingAdvisor
    TradingAdvisor -->|"emit(advice)"| Advice
```

The Trading Advisor maintains the state of the strategy and ensures that indicators have enough historical data before making trading decisions.

Sources: [strategies/tulip-adx.js:3-28]()

## Conclusion

Technical indicators are a core component of Gekko's trading strategy system. They provide mathematical tools for analyzing market data and generating trading signals. By leveraging the extensive libraries of TALib and Tulip Indicators, as well as native implementations, Gekko offers a comprehensive toolset for developing sophisticated trading strategies.

---

# Page: Plugin System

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

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)

</details>



This document explains the plugin architecture in Gekko, a central design pattern that enables extensibility and modularity throughout the system. The plugin system allows traders to enable, disable, and configure various components that add functionality to the core trading bot.

For information about specific built-in plugins, see [Built-in Plugins](#6.2). For guidance on creating your own plugins, see [Creating Plugins](#6.3).

## Core Plugin System Overview

Gekko uses a flexible plugin system where individual components can be enabled or disabled through configuration. Plugins represent modular units of functionality that can be added to Gekko without modifying the core codebase.

### Plugin Architecture Diagram

```mermaid
graph TD
    subgraph "Core System"
        GekkoCore["Gekko Core"]
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["Gekko Stream"]
        EventBus["Event Bus"]
    end
    
    subgraph "Plugin System"
        PluginManager["Plugin Manager"]
        PluginRegistry["Plugin Registry"]
    end
    
    subgraph "Plugin Types"
        InputPlugins["Input Plugins"]
        ProcessingPlugins["Processing Plugins"]
        OutputPlugins["Output Plugins"]
    end
    
    GekkoCore --> Pipeline
    GekkoCore --> PluginManager
    Pipeline --> Market
    Market --> GekkoStream
    
    PluginManager --> PluginRegistry
    PluginManager --> InputPlugins
    PluginManager --> ProcessingPlugins
    PluginManager --> OutputPlugins
    
    GekkoStream --> EventBus
    EventBus --> InputPlugins
    InputPlugins --> EventBus
    EventBus --> ProcessingPlugins
    ProcessingPlugins --> EventBus
    EventBus --> OutputPlugins
```

Sources: [plugins.js:1-28](), [sample-config.js:56-263]()

## Plugin Definition and Registration

Plugins are defined in `plugins.js`, which serves as a central registry of all available plugins. Each plugin entry contains metadata about the plugin's functionality, requirements, and behavior.

### Key Plugin Attributes

| Attribute     | Description                                                  | Required |
|---------------|--------------------------------------------------------------|----------|
| name          | Human-readable name of the plugin                            | Yes      |
| slug          | Identifier used in configuration and file paths              | Yes      |
| async         | Whether the plugin performs asynchronous initialization      | Yes      |
| modes         | Gekko modes the plugin can run in (realtime, backtest, etc.) | Yes      |
| description   | Description of the plugin's functionality                    | No       |
| dependencies  | NPM modules required by the plugin                           | No       |
| emits         | Whether the plugin emits events                              | No       |
| path          | Function that returns the plugin's file path                 | No       |
| greedy        | Whether the plugin subscribes to many events                 | No       |

Sources: [plugins.js:1-28](), [plugins.js:28-258]()

### Example Plugin Definition

```mermaid
classDiagram
    class PluginDefinition {
        +String name
        +String description
        +String slug
        +Boolean async
        +Array modes
        +Boolean emits
        +Function path
        +Array dependencies
    }
    
    PluginDefinition "1" -- "*" DependencyDefinition
    
    class DependencyDefinition {
        +String module
        +String version
    }
```

Sources: [plugins.js:28-258]()

## Plugin Types

Gekko's plugins fall into three main categories based on their role in the system:

### 1. Input Plugins

These plugins handle data input and storage:

- **Candle Writer**: Stores market candles in a database
- **Candle Uploader**: Uploads candles to an external server

### 2. Processing Plugins

These plugins process data and generate signals:

- **Trading Advisor**: Calculates trading advice using strategies
- **Paper Trader**: Simulates trading without real money
- **Performance Analyzer**: Analyzes trading performance

### 3. Output Plugins

These plugins handle outputs and notifications:

- **Trader**: Executes real trades on exchanges
- **Notification Plugins**: Send alerts through various channels (Telegram, Email, Slack, etc.)
- **Reporting Plugins**: Generate reports (Blotter, Event Logger, etc.)

Sources: [plugins.js:28-258](), [sample-config.js:60-284]()

## Plugin Communication and Data Flow

Plugins in Gekko communicate primarily through an event-based architecture. Plugins can subscribe to events, process them, and emit new events for other plugins to consume.

### Plugin Data Flow Diagram

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant Strategy
    participant Trader
    participant PerformanceAnalyzer
    participant NotificationPlugins
    
    Market->>TradingAdvisor: candle event
    TradingAdvisor->>Strategy: process candle
    Strategy->>TradingAdvisor: advice event
    TradingAdvisor->>Trader: advice event
    Trader->>PerformanceAnalyzer: trade event
    PerformanceAnalyzer->>NotificationPlugins: performance update
```

Sources: [plugins.js:23-24](), [plugins.js:44-45](), [plugins.js:131-132](), [plugins.js:140-141](), [plugins.js:149-150]()

## Plugin Lifecycle

The lifecycle of a plugin in Gekko follows several stages:

### Plugin Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Registration: Define in plugins.js
    Registration --> Configuration: Enable in config
    Configuration --> Initialization: Gekko startup
    Initialization --> Operation: Process events
    Operation --> Cleanup: Gekko shutdown
    Cleanup --> [*]
    
    state Initialization {
        [*] --> Instantiate: new Plugin(config)
        Instantiate --> SyncReady: Synchronous plugin
        Instantiate --> AsyncWait: Async plugin
        AsyncWait --> AsyncReady: Call done()
        SyncReady --> [*]
        AsyncReady --> [*]
    }
```

Sources: [plugins.js:10-12](), [blotter.js:8-23](), [blotter.js:25-39]()

## Asynchronous Plugins

Plugins that need to perform asynchronous initialization (like connecting to external services or databases) are marked as `async: true` in their definition. These plugins receive a callback function as the second parameter to their constructor, which they must call when initialization is complete.

```mermaid
sequenceDiagram
    participant GekkoCore
    participant PluginManager
    participant AsyncPlugin
    
    GekkoCore->>PluginManager: Load enabled plugins
    PluginManager->>AsyncPlugin: new Plugin(config, done)
    AsyncPlugin->>AsyncPlugin: Perform async init
    AsyncPlugin-->>PluginManager: done()
    PluginManager-->>GekkoCore: Plugin ready
```

Sources: [plugins.js:10-12](), [blotter.js:8-23]()

## Plugin Configuration

Plugins are configured in the main Gekko configuration file. Each plugin has its own configuration section, identified by the plugin's slug. The configuration is passed to the plugin constructor during initialization.

### Configuration Example

```javascript
// Configuration for the paperTrader plugin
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
```

Sources: [sample-config.js:60-76](), [blotter.js:6]()

## Plugin Implementation Example

A simplified Blotter plugin implementation demonstrates how plugins are structured in Gekko:

```mermaid
classDiagram
    class Blotter {
        -String filename
        -String dateformat
        -Number timezone
        -String headertxt
        -String outtxt
        -Boolean tradeError
        -setup()
        -processTradeCompleted(trade)
        -writeBlotter()
        -processRoundtrip(trip)
        -roundUp(value)
    }
```

The plugin:
1. Imports required dependencies
2. Retrieves its configuration
3. Defines a constructor for initialization
4. Implements methods to process events
5. Handles its specific functionality (writing trade data to a CSV file)

Sources: [blotter.js:1-119]()

## Conclusion

Gekko's plugin architecture provides a flexible and extensible framework that allows for easy addition of new functionality without modifying the core system. The event-based communication between plugins creates a loosely-coupled system where components can be added, removed, or replaced as needed.

Understanding this architecture is essential for both using Gekko effectively and extending it with custom functionality.

---

# Page: Built-in Plugins

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchange/trigger.js](exchange/trigger.js)
- [exchange/triggers/index.js](exchange/triggers/index.js)
- [exchange/triggers/trailingStop.js](exchange/triggers/trailingStop.js)
- [exchange/wrappers/bittrex.js](exchange/wrappers/bittrex.js)
- [importers/exchanges/gdax.js](importers/exchanges/gdax.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [plugins/paperTrader/paperTrader.js](plugins/paperTrader/paperTrader.js)
- [plugins/trader/trader.js](plugins/trader/trader.js)
- [sample-config.js](sample-config.js)
- [strategies/DEBUG_single-advice.js](strategies/DEBUG_single-advice.js)
- [test/triggers/trailingStop.js](test/triggers/trailingStop.js)

</details>



This page documents the built-in plugins that come with Gekko. Plugins extend Gekko's functionality by adding features such as trading execution, performance analysis, data storage, notifications, and more. For information about the general plugin architecture and how to create custom plugins, see [Plugin Architecture](#6.1) and [Creating Plugins](#6.3).

## Plugin System Overview

Gekko's plugin system provides a modular approach to extending functionality. Plugins can subscribe to events, process data, and emit their own events that other plugins can respond to. Each plugin serves a specific purpose within the trading bot ecosystem.

```mermaid
flowchart TD
    subgraph "Gekko Core"
        Market["Market"]
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
    end
    
    subgraph "Trading Plugins"
        TradingAdvisor["Trading Advisor"] 
        PaperTrader["Paper Trader"]
        Trader["Live Trader"]
    end
    
    subgraph "Analysis Plugins"
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    subgraph "Data Storage Plugins"
        CandleWriter["Candle Writer"]
        AdviceWriter["Advice Writer"]
        BacktestResultExporter["Backtest Result Exporter"]
    end
    
    subgraph "Notification Plugins"
        Notifiers["Notification Plugins"]
        Mailer["Mailer"]
        Telegram["Telegram Bot"]
        Slack["Slack"]
        Twitter["Twitter"]
        IFTTT["IFTTT"]
        Pushover["Pushover"]
        Pushbullet["Pushbullet"]
    end
    
    subgraph "Utility Plugins"
        EventLogger["Event Logger"]
        Blotter["Blotter"]
        ChildToParent["Child To Parent"]
    end
    
    Market -->|"emits candles"| GekkoStream
    GekkoStream -->|"candles"| CandleWriter
    GekkoStream -->|"candles"| TradingAdvisor
    
    TradingAdvisor -->|"advice"| PaperTrader
    TradingAdvisor -->|"advice"| Trader
    TradingAdvisor -->|"advice"| AdviceWriter
    
    PaperTrader -->|"trade events"| PerformanceAnalyzer
    Trader -->|"trade events"| PerformanceAnalyzer
    
    PerformanceAnalyzer -->|"performance data"| BacktestResultExporter
    PerformanceAnalyzer -->|"performance data"| Notifiers
    
    Notifiers --> Mailer
    Notifiers --> Telegram
    Notifiers --> Slack
    Notifiers --> Twitter
    Notifiers --> IFTTT
    Notifiers --> Pushover
    Notifiers --> Pushbullet
    
    GekkoStream -->|"all events"| EventLogger
    Trader -->|"trades"| Blotter
    PaperTrader -->|"trades"| Blotter
```

Sources: [plugins.js:1-260](), [sample-config.js:56-290]()

## Plugin Categories

Gekko's built-in plugins can be categorized based on their functionality:

| Category | Description | Examples |
|----------|-------------|----------|
| Trading Execution | Execute or simulate trades | Trader, Paper Trader |
| Strategy & Analysis | Process market data and generate signals | Trading Advisor, Performance Analyzer |
| Data Storage | Store candles, trades, and other data | Candle Writer, Advice Writer, Backtest Result Exporter |
| Notification | Send alerts and updates | Mailer, Telegram, Slack, Twitter, etc. |
| Utility | Miscellaneous functionality | Event Logger, Blotter, Child to Parent |

Sources: [plugins.js:28-258]()

## Trading Execution Plugins

### Paper Trader

The Paper Trader simulates trading without actual exchange interactions. It calculates theoretical portfolio changes based on trading advice and calculates performance metrics.

Key features:
- Simulates buy/sell trades
- Calculates fees based on configured rates
- Tracks portfolio value over time
- Supports trailing stop functionality
- Works in both realtime and backtest modes

```mermaid
classDiagram
    class PaperTrader {
        +portfolio
        +fee
        +rawFee
        +exposed
        +trades
        +processAdvice()
        +updatePosition()
        +processCandle()
        +createTrigger()
        +onStopTrigger()
    }
    
    class TrailingStop {
        +trail
        +isLive
        +trailingPoint
        +updatePrice()
        +updateTrail()
        +trigger()
    }
    
    PaperTrader -- TrailingStop : creates
```

Sources: [plugins.js:134-142](), [plugins/paperTrader/paperTrader.js:1-283](), [exchange/triggers/trailingStop.js:1-62]()

### Trader

The Trader plugin executes actual trades on cryptocurrency exchanges. It translates trading advice into real orders on the configured exchange.

Key features:
- Connects to exchange API via GekkoBroker
- Places real buy/sell orders
- Tracks portfolio balance and exposure
- Manages order lifecycle (creation, monitoring, cancellation)
- Supports trailing stop orders
- Reports trade performance metrics

```mermaid
sequenceDiagram
    participant TradingAdvisor
    participant Trader
    participant Broker as "GekkoBroker"
    participant Exchange
    
    TradingAdvisor->>Trader: advice(recommendation)
    Trader->>Trader: processAdvice()
    Trader->>Broker: createOrder()
    Broker->>Exchange: buy/sell order
    Exchange-->>Broker: order confirmation
    Broker-->>Trader: order completed
    Trader->>Trader: sync portfolio
    Trader->>Trader: emit tradeCompleted
```

Sources: [plugins.js:126-133](), [plugins/trader/trader.js:1-412]()

## Strategy & Analysis Plugins

### Trading Advisor

The Trading Advisor processes market data, manages strategy execution, and produces trading advice. It acts as the bridge between raw market data and trading decisions.

Key features:
- Loads and initializes trading strategies
- Passes candle data to strategies
- Receives and propagates trading signals
- Manages candle batching for different timeframes
- Core component of Gekko's strategy execution pipeline

Sources: [plugins.js:38-46]()

### Performance Analyzer

The Performance Analyzer tracks and calculates performance metrics for trades, including profit/loss calculation, drawdown analysis, and other statistical measures.

Key features:
- Calculates profit/loss for each trade
- Computes overall performance metrics (total P&L, win rate, etc.)
- Tracks portfolio value over time
- Produces performance reports for the UI
- Works in both realtime and backtest modes

Sources: [plugins.js:144-151](), [sample-config.js:78-81]()

## Data Storage Plugins

### Candle Writer

The Candle Writer saves market data (candles) to the configured database. It's essential for historical data storage and later backtesting.

Key features:
- Stores candle data in the configured database adapter
- Supports SQLite, PostgreSQL, and MongoDB
- Used in both realtime mode and importer mode
- Essential for building historical data for backtesting

Sources: [plugins.js:29-37](), [sample-config.js:265-267]()

### Advice Writer

The Advice Writer logs trading advice generated by strategies. This is useful for reviewing strategy decisions without actually executing trades.

Key features:
- Records strategy advice (buy/sell signals)
- Can be configured to ignore "soft" advice
- Helps with strategy development and debugging

Sources: [plugins.js:118-124](), [sample-config.js:269-272]()

### Backtest Result Exporter

The Backtest Result Exporter saves the results of backtests to disk or memory for later analysis or visualization.

Key features:
- Exports strategy updates, portfolio values, and trades
- Can write results to disk in JSON format
- Configurable to export specific subsets of data
- Used exclusively in backtest mode

Sources: [plugins.js:226-231](), [sample-config.js:274-284]()

## Notification Plugins

Gekko includes numerous notification plugins that send alerts about trading events through various channels. These plugins typically trigger on events like advice generation or trade completion.

```mermaid
flowchart LR
    subgraph "Core Events"
        Advice["Strategy Advice"]
        TradeInitiated["Trade Initiated"]
        TradeCompleted["Trade Completed"]
        PortfolioUpdate["Portfolio Update"]
    end
    
    subgraph "Notification Plugins"
        Mailer["Mailer"]
        TelegramBot["Telegram Bot"]
        SlackBot["Slack"]
        Twitter["Twitter"]
        IFTTT["IFTTT"]
        Pushover["Pushover"]
        Pushbullet["Pushbullet"]
        XMPPBot["XMPP Bot"]
        IRCBot["IRC Bot"]
        Kodi["Kodi"]
        Campfire["Campfire"]
    end
    
    Advice --> Mailer
    Advice --> TelegramBot
    Advice --> SlackBot
    Advice --> Twitter
    Advice --> IFTTT
    Advice --> Pushover
    Advice --> Pushbullet
    Advice --> XMPPBot
    Advice --> IRCBot
    Advice --> Kodi
    Advice --> Campfire
    
    TradeInitiated --> Mailer
    TradeInitiated --> TelegramBot
    TradeInitiated --> SlackBot
    
    TradeCompleted --> Mailer
    TradeCompleted --> TelegramBot
    TradeCompleted --> SlackBot
    
    PortfolioUpdate --> TelegramBot
```

### Mailer

Sends email notifications when Gekko generates advice or executes trades.

Key features:
- Sends emails via SMTP (supports Gmail)
- Can be configured to send startup notifications
- Can silence "soft" advice
- Customizable subject prefixes

Sources: [plugins.js:103-116](), [sample-config.js:118-151]()

### Telegram Bot

Sends notifications to a Telegram chat via a Telegram bot.

Key features:
- Real-time notifications via Telegram
- Requires a Telegram bot token
- Can send trade notifications and error alerts
- Allows remote monitoring of trading activity

Sources: [plugins.js:59-68](), [sample-config.js:189-194]()

### Other Notification Plugins

Gekko includes many other notification plugins:

| Plugin | Description | Configuration Section |
|--------|-------------|----------------------|
| Slack | Sends notifications to Slack channels | [sample-config.js:249-255]() |
| Twitter | Posts trading updates to Twitter | [sample-config.js:196-212]() |
| IFTTT | Triggers IFTTT webhooks for integration with other services | [sample-config.js:257-263]() |
| Pushover | Sends push notifications via Pushover | [sample-config.js:101-108]() |
| Pushbullet | Sends push notifications via Pushbullet | [sample-config.js:153-170]() |
| IRC Bot | Communicates with users via IRC | [sample-config.js:180-187]() |
| XMPP Bot | Sends notifications via Jabber/XMPP | [sample-config.js:214-223]() |
| Kodi | Displays notifications on Kodi media center | [sample-config.js:172-178]() |
| Campfire | Sends messages to a Campfire chat room | [sample-config.js:225-232]() |

Sources: [plugins.js:48-210](), [sample-config.js:101-263]()

## Utility Plugins

### Event Logger

Logs all events in the Gekko system, useful for debugging and development.

Key features:
- Can log all events or a whitelist of specific events
- Works in both realtime and backtest modes
- "Greedy" plugin that subscribes to all events by default
- Useful for understanding the sequence of internal Gekko events

Sources: [plugins.js:218-224](), [sample-config.js:94-99]()

### Blotter

Records all trades in a CSV file, providing an audit trail of trading activity.

Key features:
- Writes buy/sell trades to a CSV file
- Records trade date, price, amount, fees, and P&L
- Handles timezone adjustments
- Useful for accounting and external analysis

Sources: [plugins.js:252-257](), [plugins/blotter.js:1-118](), [sample-config.js:110-115]()

### Redis Beacon

Publishes Gekko events over Redis Pub/Sub for integration with external systems.

Key features:
- Broadcasts events like candles over Redis
- Configurable channel prefix
- Selectable events to broadcast
- Enables external applications to receive real-time Gekko data

Sources: [plugins.js:152-162](), [sample-config.js:234-247]()

### Candle Uploader

Uploads candle data to an external server in real-time.

Key features:
- Posts market data to configurable URL
- Requires API key for authentication
- Enables distributed data collection
- Useful for centralized data aggregation from multiple Gekko instances

Sources: [plugins.js:182-187](), [sample-config.js:286-290]()

### Child to Parent

Relays events from child processes to the parent process in Gekko's multi-process architecture.

Key features:
- Internal communication mechanism 
- Enables event propagation across process boundaries
- "Greedy" plugin that relays all events
- Essential for Gekko's process isolation model

Sources: [plugins.js:233-239]()

## Configuring Plugins

Plugins are configured in Gekko's configuration file. Each plugin has its own configuration section, as shown in the sample configuration file.

Example of Paper Trader configuration:

```javascript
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
```

Sources: [sample-config.js:60-76]()

## Plugin Interaction Flow

The following diagram illustrates how data flows through different plugins in a typical Gekko setup:

```mermaid
sequenceDiagram
    participant Market
    participant GekkoStream
    participant CandleWriter
    participant TradingAdvisor
    participant Strategy
    participant PaperTrader
    participant PerformanceAnalyzer
    participant Notifications
    
    Market->>GekkoStream: Market Data
    GekkoStream->>CandleWriter: Store Candle
    GekkoStream->>TradingAdvisor: Process Candle
    TradingAdvisor->>Strategy: Update with Candle
    Strategy-->>TradingAdvisor: Generate Advice
    TradingAdvisor->>PaperTrader: Execute Advice
    PaperTrader->>PerformanceAnalyzer: Report Trade
    PerformanceAnalyzer->>Notifications: Send Update
```

Sources: [plugins.js:28-258](), [plugins/trader/trader.js:1-412](), [plugins/paperTrader/paperTrader.js:1-283]()

## Plugin Mode Compatibility

Not all plugins work in all Gekko modes. The table below shows which plugins are compatible with each mode:

| Plugin | Realtime | Backtest | Importer |
|--------|----------|----------|----------|
| Candle Writer | ✓ | | ✓ |
| Trading Advisor | ✓ | ✓ | |
| Paper Trader | ✓ | ✓ | |
| Trader | ✓ | | |
| Performance Analyzer | ✓ | ✓ | |
| Notification Plugins | ✓ | | |
| Event Logger | ✓ | ✓ | |
| Backtest Result Exporter | | ✓ | |
| Child to Parent | ✓ | | |

Sources: [plugins.js:28-258]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/emitter.js](core/emitter.js)
- [core/pluginUtil.js](core/pluginUtil.js)
- [plugins/mongodb/writer.js](plugins/mongodb/writer.js)
- [plugins/postgresql/handle.js](plugins/postgresql/handle.js)
- [plugins/postgresql/reader.js](plugins/postgresql/reader.js)
- [plugins/postgresql/scanner.js](plugins/postgresql/scanner.js)
- [plugins/postgresql/util.js](plugins/postgresql/util.js)
- [plugins/postgresql/writer.js](plugins/postgresql/writer.js)
- [plugins/sqlite/handle.js](plugins/sqlite/handle.js)
- [plugins/sqlite/reader.js](plugins/sqlite/reader.js)
- [plugins/sqlite/util.js](plugins/sqlite/util.js)
- [plugins/sqlite/writer.js](plugins/sqlite/writer.js)

</details>



This page documents how Gekko stores, retrieves, and manages market data through its database adapters. It covers the architecture of Gekko's data storage system, supported database options, and internal data flow mechanisms. For information about importing market data from exchanges, see [Import System](#7.3).

## Database Architecture

Gekko uses a plugin-based database architecture to store market data, primarily candle (OHLCV) information. The system is designed to support multiple database backends through database adapters, each implemented as a plugin.

### Supported Databases

Gekko currently supports the following databases:

| Database    | Plugin Location        | Description                                              |
|-------------|------------------------|----------------------------------------------------------|
| SQLite      | `/plugins/sqlite/`     | File-based database, good for local single-user setups   |
| PostgreSQL  | `/plugins/postgresql/` | Client-server database, suitable for production use      |
| MongoDB     | `/plugins/mongodb/`    | Document-oriented database, alternative storage option   |

### Architectural Overview

```mermaid
graph TD
    subgraph "Gekko Core"
        GekkoStream["GekkoStream"]
        CandleWriter["Candle Writer Plugin"]
    end

    subgraph "Database Abstraction"
        DBAdapter["Database Adapters"]
        Reader["Reader Interface"]
        Writer["Writer Interface"]
    end

    subgraph "Database Implementations"
        SQLite["SQLite"]
        PostgreSQL["PostgreSQL"]
        MongoDB["MongoDB"]
    end

    GekkoStream --> CandleWriter
    CandleWriter --> DBAdapter
    DBAdapter --> Reader
    DBAdapter --> Writer
    
    Reader --> SQLite
    Reader --> PostgreSQL
    Reader --> MongoDB
    
    Writer --> SQLite
    Writer --> PostgreSQL
    Writer --> MongoDB
```

Sources: [plugins/sqlite/handle.js](), [plugins/postgresql/handle.js](), [plugins/mongodb/writer.js](), [core/pluginUtil.js]()

## Database Adapter Components

Each database adapter in Gekko consists of several key components:

```mermaid
classDiagram
    class "Handle" {
        +initDB()
        -connectionSetup
    }
    
    class "Writer" {
        +processCandle(candle)
        +writeCandles()
        +finalize()
        -cache
    }
    
    class "Reader" {
        +mostRecentWindow(from, to)
        +get(from, to, what)
        +count(from, to)
        +countTotal()
        +getBoundry()
        +tableExists(name)
        +close()
    }
    
    class "Util" {
        +table(name)
        +settings
    }
    
    Handle <-- Writer: uses
    Handle <-- Reader: uses
    Writer --> Util: uses for table names
    Reader --> Util: uses for table names
```

Sources: [plugins/sqlite/handle.js](), [plugins/sqlite/writer.js](), [plugins/sqlite/reader.js](), [plugins/sqlite/util.js](), [plugins/postgresql/handle.js](), [plugins/postgresql/writer.js](), [plugins/postgresql/reader.js](), [plugins/postgresql/util.js]()

## Data Models

Gekko primarily stores candlestick data in its databases. The candle schema is consistent across all database adapters.

### Candle Schema

| Field       | Type    | Description                                     |
|-------------|---------|-------------------------------------------------|
| id/start    | Integer | Unix timestamp marking the start of the candle  |
| open        | Float   | Opening price of the period                     |
| high        | Float   | Highest price during the period                 |
| low         | Float   | Lowest price during the period                  |
| close       | Float   | Closing price of the period                     |
| vwp         | Float   | Volume-weighted price                           |
| volume      | Float   | Total volume during the period                  |
| trades      | Integer | Number of trades during the period              |

Sources: [plugins/sqlite/writer.js:21-35](), [plugins/postgresql/handle.js:92-104](), [plugins/mongodb/writer.js:34-47]()

## Data Flow

Gekko processes market data through several stages, from acquisition to storage:

```mermaid
sequenceDiagram
    participant Exchange
    participant Market as "Market Fetcher"
    participant Stream as "Gekko Stream"
    participant Writer as "Candle Writer"
    participant DB as "Database"
    
    Exchange->>Market: Raw Market Data
    Market->>Stream: Processed Candles
    Stream->>Writer: processCandle(candle)
    
    Note over Writer: Add to cache
    
    alt Cache threshold reached
        Writer->>Writer: writeCandles()
        Writer->>DB: Batch Insert
    end
    
    Note over Writer,DB: On finalize()
    Writer->>Writer: writeCandles()
    Writer->>DB: Final Batch Insert
```

Sources: [plugins/sqlite/writer.js:51-91](), [plugins/postgresql/writer.js:17-52](), [plugins/mongodb/writer.js:28-62]()

## Reader/Writer Pattern

Gekko uses a Reader/Writer pattern to separate data reading and writing operations.

### Writer

The Writer handles storing candle data in the database:

1. **Buffering**: Candles are buffered in memory to reduce database writes
2. **Batch Writing**: Candles are written in batches for better performance
3. **Transaction Support**: Some adapters (SQLite, PostgreSQL) use transactions for data integrity

```mermaid
flowchart TD
    subgraph "Writer Process"
        ProcessCandle["processCandle(candle)"]
        Cache["Cache"]
        WriteCandles["writeCandles()"]
        Transaction["Transaction Handling"]
        DBInsert["Database Insert"]
    end
    
    ProcessCandle --> Cache
    Cache --> |"Threshold reached"| WriteCandles
    WriteCandles --> Transaction
    Transaction --> DBInsert
```

Sources: [plugins/sqlite/writer.js:51-91](), [plugins/postgresql/writer.js:17-52](), [plugins/mongodb/writer.js:28-62]()

### Reader

The Reader handles retrieving candle data from the database:

1. **Time Window Queries**: Data is retrieved based on time windows
2. **Gap Detection**: The reader can detect gaps in candle data
3. **Range Queries**: Support for counting and retrieving ranges of candles

```mermaid
flowchart TD
    subgraph "Reader Functions"
        MostRecent["mostRecentWindow(from, to)"]
        Get["get(from, to, what)"]
        Count["count(from, to)"]
        Boundry["getBoundry()"]
    end
    
    MostRecent --> |"Returns complete window"| Result1["Time Window"]
    Get --> |"Returns candles"| Result2["Candle Array"]
    Count --> |"Returns count"| Result3["Count"]
    Boundry --> |"Returns range"| Result4["Min/Max Time"]
```

Sources: [plugins/sqlite/reader.js:15-76](), [plugins/postgresql/reader.js:17-92]()

## Database Adapter Implementation Details

### SQLite Adapter

The SQLite adapter creates a file-based database with the naming pattern: `[exchange]_[version].db`

#### Key Components:
- **Handle**: Initializes the database connection with appropriate journal mode
- **Writer**: Buffers and writes candles in batches using transactions
- **Reader**: Provides methods to query candles within time windows
- **Util**: Manages table names following the pattern `[type]_[currency]_[asset]`

#### Database Setup:
```javascript
// Database initialization from SQLite handle.js
var db = new sqlite3.Database(fullPath);
db.run('PRAGMA synchronous = ' + syncMode);
db.run('PRAGMA journal_mode = ' + journalMode);
db.configure('busyTimeout', 10000);
```

Sources: [plugins/sqlite/handle.js:47-57](), [plugins/sqlite/writer.js:9-15](), [plugins/sqlite/reader.js:9-12]()

### PostgreSQL Adapter

The PostgreSQL adapter connects to a PostgreSQL server using either a single-database or multi-database approach.

#### Key Components:
- **Handle**: Manages database connections and table creation
- **Writer**: Writes candles using SQL transactions with conflict handling
- **Reader**: Provides query methods using connection pooling
- **Util**: Manages schema and table naming with support for different configurations
- **Scanner**: Scans PostgreSQL databases to find available market data

#### Single vs. Multi-Database:
The PostgreSQL adapter can operate in two modes:
1. **Single-Database**: All exchange data stored in one database (configured via `postgresql.database`)
2. **Multi-Database**: Each exchange gets its own database (default)

Sources: [plugins/postgresql/handle.js:25-88](), [plugins/postgresql/util.js:11-20](), [plugins/postgresql/scanner.js:26-28]()

### MongoDB Adapter

The MongoDB adapter stores candles as documents in collections.

#### Key Components:
- **Writer**: Stores candles in the history collection and advice in the advice collection
- **Collections**: `history` for candles and `advice` for trading advice

Sources: [plugins/mongodb/writer.js:11-26]()

## Configuration

### SQLite Configuration

```javascript
config.sqlite = {
  path: 'plugins/sqlite/sqlite.js',
  version: 0.1,
  dataDirectory: 'history',
  dependencies: [{
    module: 'sqlite3',
    version: '3.1.4'
  }],
  journalMode: 'PERSIST' // PERSIST, WAL
};
```

### PostgreSQL Configuration

```javascript
config.postgresql = {
  path: 'plugins/postgresql/postgresql.js',
  version: 0.1,
  connectionString: 'postgres://user:pass@localhost',
  database: null, // if set, uses one database for all exchanges
  schema: 'public',
  dependencies: [{
    module: 'pg',
    version: '7.4.3'
  }]
};
```

Sources: [plugins/sqlite/handle.js:8-22](), [plugins/postgresql/handle.js:11-26](), [plugins/postgresql/util.js:16-28]()

## Data Management in Different Modes

Gekko operates in different modes, each with specific requirements for data management:

| Mode       | Description                       | Data Management Behavior                       |
|------------|-----------------------------------|------------------------------------------------|
| Realtime   | Live market monitoring            | Creates database if needed, appends new data   |
| Importer   | Import historical data            | Creates database if needed, bulk imports data  |
| Backtest   | Test strategies on historical data| Requires existing database, read-only access   |

Sources: [plugins/sqlite/handle.js:33-45](), [plugins/postgresql/handle.js:31-74]()

## Reader Functions

The database reader is responsible for retrieving market data for backtesting and analysis. Key functions include:

### mostRecentWindow

Finds the most recent complete data window between two timestamps:

```javascript
reader.mostRecentWindow(from, to, function(window) {
  // window contains { from: timestamp, to: timestamp }
});
```

This function is crucial for backtesting as it:
1. Checks if data exists for the entire requested period
2. Detects gaps in the data
3. Returns the largest continuous data window available

### getBoundry

Retrieves the oldest and newest candle timestamps in the database:

```javascript
reader.getBoundry(function(err, boundry) {
  // boundry contains { first: timestamp, last: timestamp }
});
```

Sources: [plugins/sqlite/reader.js:15-77](), [plugins/sqlite/reader.js:139-162](), [plugins/postgresql/reader.js:17-93](), [plugins/postgresql/reader.js:177-202]()

## Writer Functions

The database writer is responsible for storing market data. Key functions include:

### processCandle

Adds a candle to the write cache:

```javascript
writer.processCandle(candle, function() {
  // Called when candle is processed
});
```

### writeCandles

Writes cached candles to the database:

```javascript
writer.writeCandles(); // Batches candles in a transaction
```

### finalize

Ensures all cached candles are written before shutting down:

```javascript
writer.finalize(function() {
  // Called when all data is written
});
```

Sources: [plugins/sqlite/writer.js:93-105](), [plugins/postgresql/writer.js:54-66](), [plugins/mongodb/writer.js:64-84]()

## Data Scanning

Gekko can scan the database to discover available markets and timeframes. This is particularly useful for the UI to show which markets have data available for backtesting.

The PostgreSQL adapter includes a scanner that:
1. Discovers all databases (if in multi-database mode)
2. Identifies tables with candle data
3. Extracts exchange, currency, and asset information from table names

Sources: [plugins/postgresql/scanner.js:13-93]()

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/emitter.js](core/emitter.js)
- [core/pluginUtil.js](core/pluginUtil.js)
- [plugins/mongodb/writer.js](plugins/mongodb/writer.js)
- [plugins/postgresql/handle.js](plugins/postgresql/handle.js)
- [plugins/postgresql/reader.js](plugins/postgresql/reader.js)
- [plugins/postgresql/scanner.js](plugins/postgresql/scanner.js)
- [plugins/postgresql/util.js](plugins/postgresql/util.js)
- [plugins/postgresql/writer.js](plugins/postgresql/writer.js)
- [plugins/sqlite/handle.js](plugins/sqlite/handle.js)
- [plugins/sqlite/reader.js](plugins/sqlite/reader.js)
- [plugins/sqlite/util.js](plugins/sqlite/util.js)
- [plugins/sqlite/writer.js](plugins/sqlite/writer.js)

</details>



This document explains how Gekko integrates with different database systems to store and retrieve market data (candles) for backtesting, paper trading, and live trading purposes. The database integration is implemented through a plugin-based architecture that supports multiple database systems.

For information about managing backtest data specifically, see [Backtest Data](#7.2). For importing historical data from exchanges, see [Import System](#7.3).

## Database Architecture

Gekko uses a modular plugin architecture for database integration. Each database implementation consists of several core components that work together to provide seamless data storage and retrieval capabilities.

### Database Component Diagram

```mermaid
classDiagram
    class DatabaseAdapter {
        <<interface>>
        +connect()
        +initDB()
    }
    
    class Writer {
        -cache
        +processCandle(candle, callback)
        +writeCandles()
        +finalize(callback)
    }
    
    class Reader {
        -db
        +mostRecentWindow(from, to, callback)
        +get(from, to, what, callback)
        +count(from, to, callback)
        +countTotal(callback)
        +getBoundry(callback)
        +close()
    }
    
    class SQLiteAdapter {
        -db
        +initDB()
    }
    
    class PostgreSQLAdapter {
        -pool
        +connect()
    }
    
    class MongoDBAdapter {
        -db
        +connect()
    }
    
    DatabaseAdapter <|-- SQLiteAdapter
    DatabaseAdapter <|-- PostgreSQLAdapter
    DatabaseAdapter <|-- MongoDBAdapter
    
    SQLiteAdapter -- SQLiteWriter
    SQLiteAdapter -- SQLiteReader
    
    PostgreSQLAdapter -- PostgreSQLWriter
    PostgreSQLAdapter -- PostgreSQLReader
    
    MongoDBAdapter -- MongoDBWriter
    
    class SQLiteWriter {
        -cache
        +processCandle(candle, callback)
        +writeCandles()
        +finalize(callback)
    }
    
    class SQLiteReader {
        -db
        +mostRecentWindow(from, to, callback)
        +get(from, to, what, callback)
        +count(from, to, callback)
        +countTotal(callback)
        +getBoundry(callback)
        +close()
    }
    
    Writer <|-- SQLiteWriter
    Writer <|-- PostgreSQLWriter
    Writer <|-- MongoDBWriter
    
    Reader <|-- SQLiteReader
    Reader <|-- PostgreSQLReader
```

Sources:
- [plugins/sqlite/handle.js]()
- [plugins/sqlite/writer.js]()
- [plugins/sqlite/reader.js]()
- [plugins/postgresql/handle.js]()
- [plugins/postgresql/writer.js]()
- [plugins/postgresql/reader.js]()
- [plugins/mongodb/writer.js]()

## Supported Databases

Gekko currently supports the following database systems:

| Database   | Description                                      | Default | Plugin Path        |
|------------|--------------------------------------------------|---------|-------------------|
| SQLite     | Lightweight, file-based relational database      | Yes     | plugins/sqlite    |
| PostgreSQL | Advanced, open-source relational database system | No      | plugins/postgresql|
| MongoDB    | NoSQL document database                          | No      | plugins/mongodb   |

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "DataSources"
        Exchanges["Exchange APIs"]
        LocalData["Local Data Files"]
    end
    
    subgraph "Processing"
        Importer["Market Data Importer"]
        CandleWriter["Candle Writer Plugin"]
    end
    
    subgraph "DatabaseAdapters"
        SQLiteAdapter["SQLite Adapter"]
        PostgreSQLAdapter["PostgreSQL Adapter"]
        MongoDBAdapter["MongoDB Adapter"]
    end
    
    subgraph "Consumers"
        Backtester["Backtester"]
        TradingBot["Trading Bot"]
        WebUI["Web UI"]
    end
    
    Exchanges --> Importer
    LocalData --> Importer
    Importer --> CandleWriter
    
    CandleWriter --> SQLiteAdapter
    CandleWriter --> PostgreSQLAdapter
    CandleWriter --> MongoDBAdapter
    
    SQLiteAdapter --> Backtester
    PostgreSQLAdapter --> Backtester
    MongoDBAdapter --> Backtester
    
    SQLiteAdapter --> TradingBot
    PostgreSQLAdapter --> TradingBot
    MongoDBAdapter --> TradingBot
    
    SQLiteAdapter --> WebUI
    PostgreSQLAdapter --> WebUI
    MongoDBAdapter --> WebUI
```

Sources:
- [plugins/sqlite/writer.js]()
- [plugins/postgresql/writer.js]()
- [plugins/mongodb/writer.js]()
- [core/pluginUtil.js]()

## Database Schema

Gekko uses a standardized schema for storing market data across all database implementations. The primary table/collection is `candles`, which stores OHLCV (Open, High, Low, Close, Volume) data.

### Candles Table Schema

| Column  | Type    | Description                       |
|---------|---------|-----------------------------------|
| id      | Integer | Primary key (auto-incrementing)   |
| start   | Integer | Candle start time (Unix timestamp)|
| open    | Float   | Opening price                     |
| high    | Float   | Highest price during the period   |
| low     | Float   | Lowest price during the period    |
| close   | Float   | Closing price                     |
| vwp     | Float   | Volume-weighted price             |
| volume  | Float   | Trading volume                    |
| trades  | Integer | Number of trades                  |

Sources:
- [plugins/sqlite/writer.js:22-35]()
- [plugins/postgresql/handle.js:93-104]()

## SQLite Integration

SQLite is the default database system used by Gekko. It stores data in a file-based database, making it easy to set up and use.

### Configuration

SQLite configuration is defined in the Gekko configuration file:

```javascript
config.sqlite = {
  path: 'plugins/sqlite',
  version: 0.1,
  dataDirectory: 'history',
  journalMode: 'PERSIST', // Optional: PERSIST, WAL, etc.
  dependencies: [{
    module: 'sqlite3',
    version: '3.1.4'
  }]
}
```

### SQLite Implementation Details

#### Handler (handle.js)

The SQLite handler (`plugins/sqlite/handle.js`) is responsible for:
- Initializing the SQLite database connection
- Setting up the journal mode and synchronization settings
- Creating the database file if it doesn't exist

The handler creates a database file with the naming pattern `<exchange>_<version>.db` in the configured data directory.

#### Writer (writer.js)

The SQLite writer (`plugins/sqlite/writer.js`) implements:
- Caching candles in memory to reduce disk I/O
- Writing candles to the database in batches using transactions
- Creating the candles table if it doesn't exist

The writer uses `INSERT OR IGNORE` statements to handle potential duplicate entries gracefully.

#### Reader (reader.js)

The SQLite reader (`plugins/sqlite/reader.js`) provides methods to:
- Query candle data within a specific time range
- Count candles in the database
- Find the earliest and latest candle timestamps
- Check if a table exists

Sources:
- [plugins/sqlite/handle.js]()
- [plugins/sqlite/writer.js]()
- [plugins/sqlite/reader.js]()
- [plugins/sqlite/util.js]()

## PostgreSQL Integration

PostgreSQL is a powerful, open-source relational database system that provides more advanced features compared to SQLite.

### Configuration

PostgreSQL configuration is defined in the Gekko configuration file:

```javascript
config.postgresql = {
  path: 'plugins/postgresql',
  version: 0.1,
  connectionString: 'postgres://user:pass@localhost',
  database: null, // if set, uses this DB instead of exchange-specific DB
  schema: 'public',
  dependencies: [{
    module: 'pg',
    version: '7.4.3'
  }]
}
```

### PostgreSQL Implementation Details

#### Handler (handle.js)

The PostgreSQL handler (`plugins/postgresql/handle.js`) is responsible for:
- Establishing the database connection using a connection pool
- Creating the database if it doesn't exist
- Creating the necessary tables for storing candle data

By default, PostgreSQL creates a separate database for each exchange, but this can be configured to use a single database with the `database` configuration option.

#### Writer (writer.js)

The PostgreSQL writer (`plugins/postgresql/writer.js`) implements:
- Caching candles in memory
- Writing candles to the database using SQL INSERT statements with conflict resolution
- Using transactions to ensure data integrity

#### Reader (reader.js)

The PostgreSQL reader (`plugins/postgresql/reader.js`) provides methods to:
- Query candle data within a specific time range
- Count candles in the database
- Find the earliest and latest candle timestamps
- Check if a table exists

#### Utility (util.js)

The PostgreSQL utility module (`plugins/postgresql/util.js`) provides helper functions for:
- Generating table names based on exchange and trading pair
- Determining database names
- Managing schema names

#### Scanner (scanner.js)

The PostgreSQL scanner (`plugins/postgresql/scanner.js`) is a utility to scan PostgreSQL databases for existing market data, which is useful for the Gekko UI to display available markets.

Sources:
- [plugins/postgresql/handle.js]()
- [plugins/postgresql/writer.js]()
- [plugins/postgresql/reader.js]()
- [plugins/postgresql/util.js]()
- [plugins/postgresql/scanner.js]()

## MongoDB Integration

MongoDB is a NoSQL document database that stores data in JSON-like documents.

### MongoDB Implementation Details

#### Writer (writer.js)

The MongoDB writer (`plugins/mongodb/writer.js`) implements:
- Caching candles in memory
- Writing candles to the database in batches
- Storing additional metadata like the trading pair
- Error handling for duplicate entries

MongoDB stores candles in a collection called `historyCollection` (configured in the settings), with each document representing a candle along with metadata.

Sources:
- [plugins/mongodb/writer.js]()

## Data Storage and Retrieval Process

### Writing Process

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant CandleWriter as "CandleWriter Plugin"
    participant DBAdapter as "Database Adapter"
    participant Database as "Database"
    
    Market->>CandleWriter: emit 'candle'
    CandleWriter->>CandleWriter: processCandle(candle)
    CandleWriter->>CandleWriter: cache.push(candle)
    
    alt Cache Threshold Reached
        CandleWriter->>CandleWriter: writeCandles()
        CandleWriter->>DBAdapter: BEGIN TRANSACTION
        loop For each candle in cache
            CandleWriter->>DBAdapter: Insert candle
            DBAdapter->>Database: Execute INSERT
        end
        CandleWriter->>DBAdapter: COMMIT TRANSACTION
        CandleWriter->>CandleWriter: cache = []
    end
```

Sources:
- [plugins/sqlite/writer.js:51-91]()
- [plugins/postgresql/writer.js:17-52]()
- [plugins/mongodb/writer.js:28-62]()

### Reading Process

```mermaid
sequenceDiagram
    participant Consumer as "Data Consumer"
    participant Reader as "Database Reader"
    participant DBAdapter as "Database Adapter"
    participant Database as "Database"
    
    Consumer->>Reader: get(from, to, what, callback)
    Reader->>DBAdapter: Execute SELECT query
    DBAdapter->>Database: Query candles
    Database->>DBAdapter: Return result rows
    DBAdapter->>Reader: Process result rows
    Reader->>Consumer: Return processed data
```

Sources:
- [plugins/sqlite/reader.js:94-110]()
- [plugins/postgresql/reader.js:113-135]()

## Plugin Registration and Dependency Management

The database plugins use Gekko's plugin system, which handles:
- Checking if required dependencies are installed
- Loading the plugin if dependencies are met
- Registering the plugin with the appropriate event emitters

The `pluginUtil.js` module provides utility functions for checking dependencies and loading plugins.

```mermaid
flowchart TD
    subgraph "PluginRegistration"
        config["Configuration"] --> pluginUtil["pluginUtil.js"]
        pluginUtil --> CanLoad{"Can Load?"}
        CanLoad -->|Yes| LoadPlugin["Load Plugin"]
        CanLoad -->|No| Error["Error: Missing Dependencies"]
        LoadPlugin --> CreateInstance["Create Instance"]
        CreateInstance --> RegisterEvents["Register Events"]
    end
```

Sources:
- [core/pluginUtil.js:14-117]()

## Extending Database Support

To add support for a new database system in Gekko, you need to:

1. Create a new directory in the `plugins` folder for your database adapter
2. Implement the required components:
   - **Handler**: For database connection management
   - **Writer**: For writing candle data to the database
   - **Reader**: For reading candle data from the database
   - **Utility**: For helper functions

3. Define the configuration in the Gekko configuration file
4. Update the candle writer plugin to use your new database adapter

The implementation should follow the patterns established by the existing database adapters, ensuring compatibility with Gekko's event-driven architecture.

---

# Page: Backtest Data

# Backtest Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/backtest.toml](config/backtest.toml)
- [core/tools/candleLoader.js](core/tools/candleLoader.js)
- [core/workers/dateRangeScan/child.js](core/workers/dateRangeScan/child.js)
- [core/workers/dateRangeScan/parent.js](core/workers/dateRangeScan/parent.js)
- [core/workers/loadCandles/child.js](core/workers/loadCandles/child.js)
- [core/workers/loadCandles/parent.js](core/workers/loadCandles/parent.js)
- [core/workers/pipeline/child.js](core/workers/pipeline/child.js)
- [core/workers/pipeline/messageHandlers/backtestHandler.js](core/workers/pipeline/messageHandlers/backtestHandler.js)
- [core/workers/pipeline/parent.js](core/workers/pipeline/parent.js)
- [plugins/backtestResultExporter.js](plugins/backtestResultExporter.js)
- [web/routes/getCandles.js](web/routes/getCandles.js)
- [web/vue/src/components/backtester/result/result.vue](web/vue/src/components/backtester/result/result.vue)
- [web/vue/src/components/backtester/result/roundtripTable.vue](web/vue/src/components/backtester/result/roundtripTable.vue)

</details>



## Purpose and Scope

This document explains how backtest data is managed, stored, and processed within the Gekko trading bot. It covers the data flow during backtesting, how historical price data is loaded, how backtest results are collected, and how this information is stored and displayed. For information about running backtests, see [Backtesting System](#9.1), and for information about importing historical data, see [Import System](#7.3).

## Backtest Data Architecture

Gekko's backtest data system consists of several interconnected components that work together to provide historical price data for strategy backtesting and to collect, process, and store the results of these backtests.

```mermaid
flowchart TB
    subgraph "Backtest Data Flow"
        CandleLoader["CandleLoader\n(Historical Data Retrieval)"]
        Pipeline["Pipeline\n(Backtest Process)"]
        BacktestResultExporter["BacktestResultExporter\n(Result Collection)"]
        
        Database[(Database Storage)]
        ResultFile[("JSON Result File")]
        
        CandleLoader --> Pipeline
        Pipeline --> BacktestResultExporter
        Database --> CandleLoader
        BacktestResultExporter --> ResultFile
    end
    
    subgraph "Workers"
        LoadCandlesWorker["LoadCandles\n(Worker)"]
        PipelineWorker["Pipeline\n(Worker)"]
    end
    
    CandleLoader <--> LoadCandlesWorker
    Pipeline <--> PipelineWorker
```

Sources: [core/tools/candleLoader.js](), [plugins/backtestResultExporter.js](), [core/workers/pipeline/parent.js](), [core/workers/loadCandles/parent.js]()

## Historical Data Loading

Before running a backtest, Gekko needs to load historical price data (candles). This is handled by the candle loading system.

```mermaid
sequenceDiagram
    participant Parent as "Parent Process"
    participant Child as "Candle Loader Worker"
    participant Loader as "CandleLoader"
    participant Reader as "Database Reader"
    participant Batcher as "CandleBatcher"
    
    Parent->>Child: Send config with daterange
    Child->>Loader: Initialize loader
    Loader->>Reader: Initialize reader
    Loader->>Batcher: Initialize batcher
    loop Batch Loading
        Loader->>Reader: Get batch of candles
        Reader->>Loader: Return candles
        Loader->>Batcher: Process candles
        Batcher->>Loader: Return batched candles
        Loader->>Loader: Store results
    end
    Loader->>Child: Return all candles
    Child->>Parent: Send candles
```

The candle loading process works in batches to efficiently handle large amounts of historical data:

1. A database reader retrieves raw candles from the configured database
2. Candles are loaded in batches of 1000 minutes at a time
3. A `CandleBatcher` processes the candles to match the configured timeframe
4. The processed candles are collected and returned to the parent process

Sources: [core/tools/candleLoader.js:1-100](), [core/workers/loadCandles/parent.js:1-68](), [core/workers/loadCandles/child.js:1-29]()

## Backtest Result Collection

During a backtest, the `BacktestResultExporter` plugin collects various types of data:

| Data Type | Description | Configuration Flag |
|-----------|-------------|-------------------|
| Performance Report | Overall backtest performance metrics | Always collected |
| Strategy Updates | Updates from the trading strategy | `stratUpdates` |
| Roundtrips | Complete trade cycles (entry to exit) | `roundtrips` |
| Strategy Candles | Price candles with strategy indicators | `stratCandles` |
| Portfolio Values | Portfolio balance over time | `portfolioValues` |
| Trades | Individual trades executed | `trades` |

The collection of each data type can be configured in the backtest configuration to control the amount of data collected.

Sources: [plugins/backtestResultExporter.js:12-37]()

## Data Processing Flow

```mermaid
flowchart TD
    subgraph "Parent Process"
        Config["Backtest Configuration"]
        ParentHandler["Backtest Handler"]
    end
    
    subgraph "Child Process"
        ChildProcess["Pipeline Child Process"]
        BacktestPlugin["BacktestResultExporter Plugin"]
        
        subgraph "Data Collection"
            PerfReport["Performance Report"]
            Roundtrips["Roundtrips"]
            StratUpdates["Strategy Updates"]
            StratCandles["Strategy Candles"]
            Trades["Trades"]
        end
    end
    
    Config --> ParentHandler
    ParentHandler --> ChildProcess
    
    ChildProcess --> BacktestPlugin
    
    PerfReport --> BacktestPlugin
    Roundtrips --> BacktestPlugin
    StratUpdates --> BacktestPlugin
    StratCandles --> BacktestPlugin
    Trades --> BacktestPlugin
    
    BacktestPlugin --> ResultObject["Backtest Result Object"]
    ResultObject --> ParentHandler
    ResultObject --> DiskStorage["JSON File (optional)"]
```

Sources: [plugins/backtestResultExporter.js:86-144](), [core/workers/pipeline/parent.js:1-34](), [core/workers/pipeline/messageHandlers/backtestHandler.js:1-25]()

## Backtest Result Structure

The backtest result object has the following structure:

```
{
  market: {           // Market configuration
    exchange: String,
    currency: String,
    asset: String
  },
  tradingAdvisor: {   // Trading advisor configuration
    method: String,
    candleSize: Number,
    historySize: Number
  },
  strategyParameters: Object,  // Strategy-specific parameters
  performanceReport: {         // Performance metrics
    startBalance: Number,
    endBalance: Number,
    timespan: Number,
    market: Number,
    relativeProfit: Number,
    absoluteProfit: Number,
    trades: Number,
    ...
  },
  stratUpdates: [     // Optional: Strategy update events
    {
      date: Number,   // Unix timestamp
      ...             // Strategy-specific data
    }
  ],
  roundtrips: [       // Optional: Complete trade cycles
    {
      entryAt: Number,   // Entry timestamp
      exitAt: Number,    // Exit timestamp
      entryBalance: Number,
      exitBalance: Number,
      pnl: Number,       // Profit/Loss
      profit: Number     // Percentage profit
    }
  ],
  stratCandles: [     // Optional: Candles with indicators
    {
      start: Number,  // Candle timestamp
      open: Number,
      high: Number,
      low: Number,
      close: Number,
      volume: Number,
      portfolioValue: Number,  // Optional
      ...              // Strategy-specific indicators
    }
  ],
  trades: [           // Optional: Individual trades
    {
      date: Number,   // Trade timestamp
      action: String, // 'buy' or 'sell'
      price: Number,
      portfolio: Object,
      balance: Number
    }
  ]
}
```

Sources: [plugins/backtestResultExporter.js:91-108]()

## Data Storage

Backtest results can be stored in two ways:

1. **IPC Communication**: The backtest results are sent from the child process to the parent process using Node.js IPC (Inter-Process Communication). This happens automatically when backtesting via the API or UI.

2. **File Storage**: Optionally, backtest results can be written to a JSON file on disk. This is controlled by the `writeToDisk` configuration option.

When writing to disk, the filename can be specified in the configuration, or it will default to a format including the strategy name and timestamp: `backtest-[strategy]-[timestamp].json`.

Sources: [plugins/backtestResultExporter.js:110-144]()

## Date Range Scanning

Before loading candles for backtesting, Gekko can scan the database to determine what date ranges are available for a specific market.

```mermaid
flowchart LR
    subgraph "Parent Process"
        Config["Market Configuration"]
        DateRangeScanTask["DateRangeScan Task"]
    end
    
    subgraph "Child Process"
        Scanner["DateRangeScanner"]
        Reader["Database Reader"]
    end
    
    Config --> DateRangeScanTask
    DateRangeScanTask --> Scanner
    Scanner --> Reader
    Reader --> Scanner
    Scanner --> DateRangeScanTask
    DateRangeScanTask --> AvailableRanges["Available Date Ranges"]
```

This scanning process checks the database for the earliest and latest available candles for the specified market, allowing Gekko to set appropriate date ranges for backtesting.

Sources: [core/workers/dateRangeScan/parent.js:1-21](), [core/workers/dateRangeScan/child.js:1-27]()

## Configuration Options

The backtest data system can be configured through several options:

| Option | Description | Default |
|--------|-------------|---------|
| `batchSize` | Number of candles to process in each batch | 50 |
| `daterange.from` | Start date for backtesting | Required or "scan" |
| `daterange.to` | End date for backtesting | Required or "scan" |
| `backtestResultExporter.data.stratUpdates` | Whether to collect strategy updates | false |
| `backtestResultExporter.data.roundtrips` | Whether to collect roundtrips | false |
| `backtestResultExporter.data.stratCandles` | Whether to collect strategy candles | false |
| `backtestResultExporter.data.portfolioValues` | Whether to include portfolio values in candles | false |
| `backtestResultExporter.data.trades` | Whether to collect trades | false |
| `backtestResultExporter.data.stratCandleProps` | Which candle properties to include | All |
| `backtestResultExporter.writeToDisk` | Whether to write results to disk | false |
| `backtestResultExporter.filename` | Custom filename for results | Auto-generated |

Sources: [plugins/backtestResultExporter.js:19-34](), [config/backtest.toml:1-8]()

## User Interface Display

The backtest data collected is used to display results in the web UI. The main components for this display include:

1. **Result Summary**: Shows the overall performance metrics.
2. **Price Chart**: Displays the price chart with trades marked.
3. **Roundtrip Table**: Shows a table of all trades (entry and exit points).

The roundtrip table displays key information for each completed trade:
- Entry and exit timestamps
- Exposure duration
- Entry and exit balance
- Profit and loss (P&L)
- Percentage profit

Sources: [web/vue/src/components/backtester/result/result.vue:1-42](), [web/vue/src/components/backtester/result/roundtripTable.vue:1-93]()

---

# Page: Import System

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/introduction/supported_exchanges.md](docs/introduction/supported_exchanges.md)
- [importers/exchanges/binance.js](importers/exchanges/binance.js)
- [importers/exchanges/bitfinex.js](importers/exchanges/bitfinex.js)
- [importers/exchanges/kraken.js](importers/exchanges/kraken.js)

</details>



## Purpose and Scope

The Import System is a core component of Gekko's data management infrastructure that retrieves historical market data from cryptocurrency exchanges. This historical data is essential for backtesting trading strategies to evaluate their performance before deploying them in live environments. This document details the architecture, workflow, and implementation of the import system.

For information about how the imported data is stored, see [Database Integration](#7.1). For details on how this data is used in backtesting, see [Backtest Data](#7.2).

## System Overview

The Import System allows Gekko to fetch historical trade data from supported exchanges within a specified date range. This data is then processed and stored for later use in backtesting and strategy development.

```mermaid
graph TD
    subgraph "Import System"
        ImportManager["Import Manager"]
        ExchangeImporters["Exchange Importers"]
        FetchProcess["Fetch Process"]
        TradeConverter["Trade Converter"]
    end
    
    subgraph "External Components"
        UI["User Interface"]
        Database["Database Storage"]
        BacktestEngine["Backtest Engine"]
    end
    
    UI -->|"Request import\n(exchange, market, timeframe)"| ImportManager
    ImportManager -->|"Initialize with\ndate range"| ExchangeImporters
    ExchangeImporters -->|"Execute fetch\noperations"| FetchProcess
    FetchProcess -->|"Emit trades"| TradeConverter
    TradeConverter -->|"Standardized\ntrade data"| Database
    Database -->|"Provide historical\ndata"| BacktestEngine
```

Sources: [importers/exchanges/binance.js](), [importers/exchanges/bitfinex.js](), [importers/exchanges/kraken.js]()

## Exchange Support

Not all exchanges support importing historical data. The table below shows which exchanges support the import feature:

| Exchange | Import Support | Notes |
|----------|:-------------:|-------|
| Binance | ✓ | Full import support |
| Poloniex | ✓ | Full import support |
| GDAX (Coinbase Pro) | ✓ | Full import support |
| Kraken | ✓ | Full import support |
| Bitfinex | ✓ | Full import support |
| Bitstamp | ✕ | No import capability |
| Bittrex | ✕ | No import capability |

For a complete list of supported exchanges and their capabilities, refer to the official documentation.

Sources: [docs/introduction/supported_exchanges.md:5-34]()

## Architecture

The Import System follows a modular architecture where each exchange has its own implementation while adhering to a common interface and behavior pattern.

```mermaid
classDiagram
    class "Module Entry Point" {
        +function(daterange)
        -from
        -end
        +return {bus, fetch}
    }
    
    class "Fetcher" {
        +getTrades(upto, callback)
        +import: boolean
        +emit(event, data)
    }
    
    class "Exchange API" {
        +makeRequest()
        +handleResponse()
    }
    
    "Module Entry Point" --> "Fetcher" : creates and configures
    "Fetcher" --> "Exchange API" : makes API calls
    "Fetcher" --> "EventEmitter" : emits events
    
    note for "Module Entry Point" "Each exchange importer exports\nthis function that returns\na bus and fetch method"
    
    note for "Fetcher" "Exchange-specific implementation\nthat knows how to communicate\nwith the exchange API"
```

Sources: [importers/exchanges/binance.js:17-60](), [importers/exchanges/bitfinex.js:14-148](), [importers/exchanges/kraken.js:11-79]()

## Import Process Workflow

The following diagram illustrates the typical workflow of the import process:

```mermaid
sequenceDiagram
    participant User
    participant ImportSystem
    participant ExchangeImporter
    participant ExchangeAPI
    participant Database
    
    User->>ImportSystem: Request import with date range
    ImportSystem->>ExchangeImporter: Initialize with date range
    activate ExchangeImporter
    
    loop Until Complete
        ExchangeImporter->>ExchangeAPI: Fetch trades for time period
        ExchangeAPI-->>ExchangeImporter: Return trade data
        
        alt If trades received
            ExchangeImporter->>ImportSystem: Emit 'trades' event with data
            ImportSystem->>Database: Store trade data
        else If error or no trades
            ExchangeImporter->>ImportSystem: Emit error or retry
        end
        
        ExchangeImporter->>ExchangeImporter: Update time window
    end
    
    ExchangeImporter->>ImportSystem: Emit 'done' event
    deactivate ExchangeImporter
    ImportSystem->>User: Import complete
```

Sources: [importers/exchanges/binance.js:19-50](), [importers/exchanges/bitfinex.js:73-138](), [importers/exchanges/kraken.js:24-68]()

## Exchange Importer Implementation

Each exchange importer follows a similar structure while accounting for exchange-specific requirements and limitations.

### Common Components

1. **Module Export Function**: Each importer exports a function that accepts a date range and returns an object with a bus (event emitter) and a fetch method.
2. **Fetcher Instance**: Creates an instance of an exchange-specific fetcher to handle API communication.
3. **Event Emitter**: Uses an event-driven approach to signal when trades are available or the import is complete.
4. **Fetch Logic**: Implements the logic to fetch trades, often with batching and pagination to handle API limits.

```javascript
module.exports = function(daterange) {
  from = daterange.from.clone();
  end = daterange.to.clone();

  return {
    bus: fetcher,
    fetch: fetch
  };
};
```

Sources: [importers/exchanges/binance.js:52-60](), [importers/exchanges/bitfinex.js:140-148](), [importers/exchanges/kraken.js:70-79]()

### Exchange-Specific Implementations

#### Binance Importer

The Binance importer handles data in 1-hour chunks and uses a simple approach to fetch trades sequentially.

```javascript
var fetch = () => {
  fetcher.import = true;
  fetcher.getTrades(from, handleFetch);
};

var handleFetch = (err, trades) => {
  // Process trades and emit events
  // ...
  fetcher.emit('trades', trades);
};
```

Sources: [importers/exchanges/binance.js:19-50]()

#### Bitfinex Importer

The Bitfinex importer uses a more complex approach with adaptive stride lengths and batching to handle rate limits effectively.

```javascript
const SCANNING_STRIDE = 24;
const ITERATING_STRIDE = 2;
var stride = ITERATING_STRIDE;

// Fetches trades with batching and retries
var fetch = () => {
  // Implementation with batching and rate limiting
  // ...
};
```

Sources: [importers/exchanges/bitfinex.js:59-91]()

#### Kraken Importer

The Kraken importer uses trade IDs for pagination and adds small delays between requests to respect rate limits.

```javascript
var fetch = () => {
  fetcher.import = true;

  if (lastId) {
    var tidAsTimestamp = lastId / 1000000;
    setTimeout(() => {
      fetcher.getTrades(tidAsTimestamp, handleFetch)
    }, 500);
  }
  else
    fetcher.getTrades(from, handleFetch);
};
```

Sources: [importers/exchanges/kraken.js:24-35]()

## Data Standardization

The import system standardizes the trade data from different exchanges into a common format before storing it. This ensures that the rest of Gekko's systems can work with a consistent data structure regardless of the data source.

Typical trade object structure:
```javascript
{
  tid: trade.ID,           // Trade ID
  date: timestamp,         // Unix timestamp
  price: +trade.PRICE,     // Trade price
  amount: +trade.AMOUNT    // Trade amount/volume
}
```

Sources: [importers/exchanges/bitfinex.js:19-27]()

## Integration with Other Components

The Import System is designed to work seamlessly with other Gekko components:

```mermaid
graph TD
    subgraph "User Interface"
        WebUI["Web UI"]
        CommandLine["Command Line Interface"]
    end
    
    subgraph "Import System"
        ImportManager["ImportManager"]
        ExchangeImporters["Exchange Importers"]
    end
    
    subgraph "Data Storage"
        DatabaseAdapters["Database Adapters"]
        CandleStorage["Candle Storage"]
    end
    
    subgraph "Trading Systems"
        BacktestEngine["Backtest Engine"]
        StrategyTester["Strategy Tester"]
    end
    
    WebUI --> ImportManager
    CommandLine --> ImportManager
    
    ImportManager --> ExchangeImporters
    ExchangeImporters --> DatabaseAdapters
    
    DatabaseAdapters --> CandleStorage
    CandleStorage --> BacktestEngine
    BacktestEngine --> StrategyTester
```

Sources: [importers/exchanges/binance.js](), [importers/exchanges/bitfinex.js](), [importers/exchanges/kraken.js]()

## Error Handling and Resilience

The Import System includes several mechanisms to handle errors and ensure reliable data import:

1. **Error Detection**: Captures and logs errors from API calls and data processing.
2. **Retries**: Some importers implement retry logic to handle temporary API failures.
3. **Rate Limiting**: Includes delays and adaptive batch sizes to respect exchange rate limits.
4. **Validation**: Filters and validates trade data to ensure consistency.

Sources: [importers/exchanges/binance.js:24-29](), [importers/exchanges/bitfinex.js:66-71](), [importers/exchanges/kraken.js:37-47]()

## Conclusion

The Import System is a crucial component of Gekko that enables historical data collection for strategy backtesting. Its modular design allows for exchange-specific implementations while maintaining a consistent interface and data structure. By leveraging event-driven architecture, it efficiently handles the complexities of fetching large amounts of historical trade data from various cryptocurrency exchanges.

For more information on how to use the imported data for backtesting, see [Backtesting System](#9.1).

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/routes/backtest.js](web/routes/backtest.js)
- [web/server.js](web/server.js)
- [web/vue/package.json](web/vue/package.json)

</details>



This document provides an overview of Gekko's web-based user interface system, explaining its architecture, components, and how it interfaces with the rest of the trading bot. For details about the programmatic API for working with Gekko, see [API](#8.2).

## Architecture Overview

Gekko's user interface follows a client-server architecture with a Vue.js front-end communicating with a Node.js-based back-end. The UI is designed to provide an intuitive way to configure trading strategies, run backtests, manage live trading instances, and visualize performance.

```mermaid
graph TD
    subgraph "Client Side"
        VueUI["Vue.js UI"]
        VueRouter["Vue Router"]
        VuexStore["Vuex Store"]
        SuperAgent["SuperAgent HTTP Client"]
        WSClient["WebSocket Client"]
    end
    
    subgraph "Server Side"
        KoaServer["Koa Web Server"]
        APIRoutes["API Routes"]
        WSServer["WebSocket Server"]
        Cache["Cache"]
        ListManager["ListManager"]
        GekkoManager["GekkoManager"]
        APIKeyManager["APIKeyManager"]
    end
    
    VueUI --> VueRouter
    VueUI --> VuexStore
    VuexStore --> SuperAgent
    VuexStore --> WSClient
    
    SuperAgent --> KoaServer
    WSClient --> WSServer
    
    KoaServer --> APIRoutes
    APIRoutes --> ListManager
    APIRoutes --> GekkoManager
    APIRoutes --> APIKeyManager
    
    WSServer --> Cache
    Cache --> ListManager
    Cache --> GekkoManager
    Cache --> APIKeyManager
```

Sources: [web/server.js:1-139](), [web/vue/package.json:1-36]()

## Server-Side Components

The server-side of the UI consists of several key components that handle different aspects of the application:

### Web Server

The web server is built using Koa.js and serves both the static Vue.js application and API endpoints. It creates an HTTP server and a WebSocket server for real-time communication.

```mermaid
classDiagram
    class KoaApp {
        +use(middleware)
        +callback()
    }
    
    class HttpServer {
        +listen(port, host)
        +on(event, callback)
    }
    
    class WebSocketServer {
        +on(event, callback)
        +clients
        +broadcast(data)
    }
    
    class Router {
        +routes()
        +allowedMethods()
        +get(path, handler)
        +post(path, handler)
    }
    
    class Cache {
        +set(key, value)
        +get(key)
    }
    
    KoaApp --> Router : uses
    HttpServer --> KoaApp : serves
    HttpServer --> WebSocketServer : hosts
    WebSocketServer --> Cache : updates via
    Router --> Cache : accesses
```

Sources: [web/server.js:3-18](), [web/server.js:109-139]()

### WebSocket Communication

The WebSocket server provides real-time updates to the UI. It:
1. Maintains connections with clients
2. Periodically checks for stale connections (ping/pong mechanism)
3. Provides a broadcast function to send messages to all connected clients

```javascript
// Broadcast function for sending data to all connected clients
const broadcast = data => {
  if(_.isEmpty(data)) {
    return;
  }
  const payload = JSON.stringify(data);
  wss.clients.forEach(ws => {
    ws.send(payload, err => {
      if(err) {
        console.log(new Date, '[WS] unable to send data to client:', err);
      }
    });
  });
}
```

Sources: [web/server.js:23-64]()

### State Management

The server maintains state through several managers that are cached for access across the application:

1. **ListManager**: Manages lists like imports
2. **GekkoManager**: Manages running Gekko instances
3. **APIKeyManager**: Manages API keys for exchanges

These managers are initialized and stored in a cache for access by API routes and the WebSocket server.

Sources: [web/server.js:67-73]()

### API Routes

The server exposes a comprehensive set of RESTful API endpoints that the UI uses to interact with Gekko:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/info` | GET | Get general information about Gekko |
| `/api/strategies` | GET | Get available trading strategies |
| `/api/configPart/:part` | GET | Get specific parts of the configuration |
| `/api/apiKeys` | GET | Get configured API keys |
| `/api/imports` | GET | Get list of data imports |
| `/api/gekkos` | GET | Get list of running Gekko instances |
| `/api/exchanges` | GET | Get available exchanges |
| `/api/backtest` | POST | Run a backtest with specified parameters |
| `/api/import` | POST | Import market data |
| `/api/startGekko` | POST | Start a new Gekko instance |
| `/api/stopGekko` | POST | Stop a running Gekko instance |
| `/api/deleteGekko` | POST | Delete a Gekko instance |
| `/api/getCandles` | POST | Get candle data |

Sources: [web/server.js:77-101]()

## Client-Side Components

The client-side of the UI is a Single-Page Application (SPA) built with Vue.js:

### Vue.js Application

The Vue.js application uses modern front-end architecture with:

1. **Vue Router**: For client-side navigation between different sections
2. **Vuex**: For centralized state management
3. **SuperAgent**: For making HTTP requests to the API
4. **WebSocket Client**: For receiving real-time updates

Sources: [web/vue/package.json:9-15]()

### Data Flow in the UI

```mermaid
sequenceDiagram
    participant User
    participant VueUI as "Vue.js UI"
    participant Vuex as "Vuex Store"
    participant API as "SuperAgent API Client"
    participant WS as "WebSocket Client"
    participant Server as "Koa Server"
    
    User->>VueUI: Interact with UI
    
    alt HTTP Request Flow
        VueUI->>Vuex: Dispatch action
        Vuex->>API: Make API request
        API->>Server: HTTP Request
        Server->>API: HTTP Response
        API->>Vuex: Update state
        Vuex->>VueUI: Reactive update
    end
    
    alt WebSocket Flow
        Server->>WS: Send update
        WS->>Vuex: Update state
        Vuex->>VueUI: Reactive update
    end
    
    VueUI->>User: Display updated UI
```

Sources: [web/vue/package.json:9-15]()

## Key Features of the UI

### Configuration Interface

The UI provides interfaces for configuring:
- Trading strategies
- Exchanges and markets
- Timeframes and data settings
- API keys for exchanges

### Backtesting Interface

The backtesting interface allows users to:
1. Select a strategy and configure its parameters
2. Choose a market and time range
3. Run the backtest
4. View performance metrics and charts

When a backtest is submitted, it's sent to the server as a POST request to `/api/backtest` with a configuration object:

```javascript
{
  gekkoConfig: {
    watch: {exchange: "poloniex", currency: "USDT", asset: "BTC"},
    // other config options...
  },
  data: {
    candleProps: ["close", "start"],
    indicatorResults: true,
    report: true,
    roundtrips: true
  }
}
```

The server then runs the backtest and returns the results, which are displayed in the UI.

Sources: [web/routes/backtest.js:1-31]()

### Live Trading & Paper Trading Interface

The UI provides interfaces for:
1. Starting new Gekko instances for paper trading or live trading
2. Monitoring running instances
3. Stopping or deleting instances

### Data Import Interface

The UI allows users to import historical market data for backtesting, with options for:
1. Selecting an exchange and market
2. Specifying a date range
3. Monitoring import progress

## Starting and Accessing the UI

The UI is automatically started when Gekko is run without the `--headless` flag. The server listens on the port and host specified in the configuration (default: http://localhost:3000).

```javascript
server.listen(config.api.port, config.api.host, '::', () => {
  const host = `${config.ui.host}:${config.ui.port}${config.ui.path}`;

  if(config.ui.ssl) {
    var location = `https://${host}`;
  } else {
    var location = `http://${host}`;
  }

  console.log('Serving Gekko UI on ' + location + '\n');

  // only open a browser when running `node gekko`
  if(!isDevServer && !config.headless) {
    opn(location)
      .catch(err => {
        console.log('Something went wrong when trying to open your web browser. UI is running on ' + location + '.');
    });
  }
});
```

Sources: [web/server.js:119-139]()

## Integration with Gekko Core

The UI communicates with the core Gekko functionality through:

1. **API Routes**: Routes like `/api/backtest` that call core Gekko functions like `pipelineRunner`
2. **WebSocket Updates**: Real-time updates from running Gekko instances
3. **GekkoManager**: Manages the lifecycle of Gekko instances

```mermaid
graph TD
    subgraph "UI System"
        WebUI["Web UI (Vue.js)"]
        KoaServer["Koa Server"]
        APIRoutes["API Routes"]
        WSServer["WebSocket Server"]
        GekkoManager["GekkoManager"]
    end
    
    subgraph "Core System"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["GekkoStream"]
        TradingAdvisor["Trading Advisor"]
        Strategies["Strategies"]
    end
    
    WebUI --> KoaServer
    KoaServer --> APIRoutes
    KoaServer --> WSServer
    
    APIRoutes --> Pipeline
    APIRoutes --> GekkoManager
    
    GekkoManager --> Pipeline
    WSServer --> GekkoManager
    
    Pipeline --> Market
    Pipeline --> GekkoStream
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> Strategies
```

Sources: [web/routes/backtest.js:5](), [web/server.js:67-73]()

## UI Development

For developers looking to modify the UI:

1. The Vue.js application is located in the `web/vue` directory
2. The server-side code is in the `web` directory
3. API routes are defined in `web/routes`

The UI can be built using the Vue CLI:
```
cd web/vue
npm run build
```

For development, you can run the UI in development mode:
```
cd web/vue
npm run serve
```

Sources: [web/vue/package.json:5-8]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/server_api.md](docs/internals/server_api.md)
- [web/state/gekkoManager.js](web/state/gekkoManager.js)
- [web/vue/package.json](web/vue/package.json)
- [web/vue/src/components/gekko/list.vue](web/vue/src/components/gekko/list.vue)
- [web/vue/src/components/gekko/new.vue](web/vue/src/components/gekko/new.vue)
- [web/vue/src/components/gekko/singleGekko.vue](web/vue/src/components/gekko/singleGekko.vue)
- [web/vue/src/components/global/ws.js](web/vue/src/components/global/ws.js)
- [web/vue/src/store/index.js](web/vue/src/store/index.js)
- [web/vue/src/store/init.js](web/vue/src/store/init.js)
- [web/vue/src/store/modules/gekkos/mutations.js](web/vue/src/store/modules/gekkos/mutations.js)
- [web/vue/src/store/modules/gekkos/sync.js](web/vue/src/store/modules/gekkos/sync.js)

</details>



The Web UI is the browser-based graphical interface for managing and monitoring Gekko trading bot instances. It allows users to create, monitor, and control various types of Gekko instances, view market data, analyze trading performance, and configure system settings.

For information about the underlying API that powers the UI, see [API](#8.2).

## Architecture Overview

The Web UI is built as a single-page application using Vue.js (v2.5.16), with state management handled by Vuex. It communicates with the Gekko server through both RESTful API calls and WebSocket connections for real-time updates.

```mermaid
graph TD
    subgraph "Client Browser"
        VueApp["Vue Application"]
        VueComponents["Vue Components"]
        VuexStore["Vuex Store"]
        WebSocketClient["WebSocket Client"]
        RESTClient["REST Client (SuperAgent)"]
    end
    
    subgraph "Gekko Server"
        WebServer["Web Server (Koa)"]
        APIEndpoints["API Endpoints"]
        WSServer["WebSocket Server"]
        GekkoManager["Gekko Manager"]
        EventBroadcaster["Event Broadcaster"]
    end
    
    VueApp --> VueComponents
    VueComponents <--> VuexStore
    VuexStore --> RESTClient
    VuexStore <--> WebSocketClient
    
    RESTClient --> APIEndpoints
    WebSocketClient <--> WSServer
    
    APIEndpoints --> GekkoManager
    GekkoManager --> EventBroadcaster
    EventBroadcaster --> WSServer
```

Sources: [web/vue/package.json](), [docs/internals/server_api.md](), [web/vue/src/components/global/ws.js]()

## Key UI Components

The Web UI consists of several main components that provide the core functionality:

### Gekko List View

The Gekko list view displays all running and archived Gekko instances, categorized by type:

- **Market Watchers**: Instances that only collect and store market data
- **Strategy Runners**: Instances that execute trading strategies (either paper trading or live trading)

Each entry shows key information such as:
- Exchange, currency, and asset
- Current status (running, stopped, errored)
- Runtime statistics
- Profit metrics (for strategy runners)

```mermaid
classDiagram
    class GekkoList {
        +stratrunners
        +watchers
        +status()
        +timespan()
        +fmt()
        +report()
    }
    
    class VuexStore {
        +state.gekkos
        +state.archivedGekkos
    }
    
    GekkoList --> VuexStore: reads from
```

Sources: [web/vue/src/components/gekko/list.vue]()

### Single Gekko View

The single Gekko view provides detailed information about a specific Gekko instance:

- Market information (exchange, currency, asset)
- Runtime statistics (start time, data span)
- Strategy details and parameters (for strategy runners)
- Performance metrics and profit report
- Market chart with trade visualizations
- Roundtrip information for completed trades

```mermaid
classDiagram
    class SingleGekko {
        +id
        +data
        +config
        +isStratrunner
        +isArchived
        +warmupRemaining
        +report
        +stopGekko()
        +deleteGekko()
        +getCandles()
    }
    
    class Chart {
        +chartData
        +height
    }
    
    class RoundtripTable {
        +roundtrips
    }
    
    SingleGekko --> Chart: displays
    SingleGekko --> RoundtripTable: displays when isStratrunner
```

Sources: [web/vue/src/components/gekko/singleGekko.vue]()

### New Gekko Creation

The new Gekko component allows users to create new Gekko instances:

- **Market Watcher**: Only collects and stores market data
- **Paper Trader**: Simulates trades using a trading strategy without real funds
- **Live Trader**: Executes actual trades on exchanges using the configured strategy

The component handles the validation of configurations and coordinates the creation of interdependent components (e.g., a strategy runner needs a market watcher for the same market).

```mermaid
sequenceDiagram
    participant User
    participant NewGekko as "New Gekko Component"
    participant ConfigBuilder as "Config Builder"
    participant API as "API"
    participant Server as "Gekko Server"
    
    User->>NewGekko: Configure new Gekko
    NewGekko->>ConfigBuilder: Get configuration
    ConfigBuilder-->>NewGekko: Configuration object
    
    alt If type is "market watcher"
        alt If market already watched
            NewGekko->>User: Redirect to existing watcher
        else New market
            NewGekko->>API: POST startGekko (watcher config)
            API->>Server: Create market watcher
            Server-->>NewGekko: Watcher ID
            NewGekko->>User: Redirect to watcher view
        end
    else If type is "strategy runner"
        alt If market already watched
            NewGekko->>API: POST startGekko (strategy config)
            API->>Server: Create strategy runner
            Server-->>NewGekko: Runner ID
            NewGekko->>User: Redirect to strategy view
        else Need new market watcher
            NewGekko->>API: POST startGekko (watcher config)
            API->>Server: Create market watcher
            Server-->>NewGekko: Watcher created
            NewGekko->>API: POST startGekko (strategy config)
            API->>Server: Create strategy runner
            Server-->>NewGekko: Runner ID
            NewGekko->>User: Redirect to strategy view
        end
    end
```

Sources: [web/vue/src/components/gekko/new.vue]()

## State Management

The Web UI uses Vuex for centralized state management. The store maintains information about all Gekko instances (running and archived), import operations, and system configuration.

### Store Structure

The main Vuex store modules include:

- **gekkos**: State of running Gekko instances
- **archivedGekkos**: State of stopped or errored Gekko instances
- **imports**: Data import operations
- **notifications**: System notifications
- **config**: System configuration

```mermaid
graph TD
    subgraph "Vuex Store"
        State["State:
        - gekkos
        - archivedGekkos
        - imports
        - connection
        - apiKeys
        - exchanges"]
        
        subgraph "Mutations"
            GekkoMutations["Gekko Mutations:
            - syncGekkos
            - addGekko
            - updateGekko
            - archiveGekko
            - errorGekko
            - deleteGekko"]
            
            ImportMutations["Import Mutations"]
            ConfigMutations["Config Mutations"]
            NotificationMutations["Notification Mutations"]
        end
    end
    
    State <--> GekkoMutations
    State <--> ImportMutations
    State <--> ConfigMutations
    State <--> NotificationMutations
```

Sources: [web/vue/src/store/index.js](), [web/vue/src/store/modules/gekkos/mutations.js]()

### WebSocket Event Handling

The Web UI subscribes to WebSocket events from the server, which trigger corresponding mutations in the Vuex store:

| WebSocket Event | Vuex Mutation | Description |
|-----------------|---------------|-------------|
| gekko_new | addGekko | A new Gekko instance was created |
| gekko_event | updateGekko | A Gekko emitted an event (e.g., candle, trade) |
| gekko_archived | archiveGekko | A Gekko was stopped and archived |
| gekko_error | errorGekko | A Gekko encountered an error |
| gekko_deleted | deleteGekko | An archived Gekko was deleted |

Sources: [web/vue/src/store/modules/gekkos/sync.js](), [web/vue/src/components/global/ws.js]()

## Data Flow Architecture

The Web UI follows a unidirectional data flow model where:

1. Initial state is loaded from the server via REST API calls
2. Real-time updates flow through WebSockets
3. User actions trigger state changes via Vuex mutations
4. Components re-render based on state changes

```mermaid
flowchart TD
    subgraph "Server Side"
        GekkoManager["Gekko Manager"]
        BroadcastSystem["Broadcast System"]
        WSServer["WebSocket Server"]
    end
    
    subgraph "Client Side"
        WSClient["WebSocket Client"]
        VuexSync["Store Sync Modules"]
        VuexStore["Vuex Store"]
        UIComponents["UI Components"]
    end
    
    GekkoManager -->|"Events (gekko_new, gekko_event, etc.)"| BroadcastSystem
    BroadcastSystem --> WSServer
    WSServer -->|"JSON Messages"| WSClient
    WSClient -->|"Event Bus"| VuexSync
    VuexSync -->|"Mutations"| VuexStore
    VuexStore -->|"Reactive Data"| UIComponents
    UIComponents -->|"User Actions"| RESTClient["REST API Client"]
    RESTClient --> ServerAPI["Server API"]
    ServerAPI --> GekkoManager
```

Sources: [web/state/gekkoManager.js](), [web/vue/src/store/init.js]()

## Initialization Process

When the Web UI loads, it follows this initialization sequence:

1. Establish WebSocket connection to the server
2. Initialize the Vuex store with initial state from the server
3. Subscribe to WebSocket events for real-time updates
4. Render UI components based on the current state

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant WS as "WebSocket Connection"
    participant Store as "Vuex Store"
    participant API as "REST API"
    participant UI as "UI Components"
    
    Client->>WS: Connect to WebSocket server
    
    alt Connection Successful
        WS->>Store: Initialize store state
        Store->>API: GET /api/gekkos
        API-->>Store: Return active and archived Gekkos
        Store->>API: GET /api/exchanges
        API-->>Store: Return exchange information
        Store->>API: GET /api/apiKeys
        API-->>Store: Return available API keys
    else Connection Failed
        WS->>Store: Initialize with empty state
    end
    
    Store->>UI: Render components with state
    WS->>Store: Subscribe to real-time events
```

Sources: [web/vue/src/components/global/ws.js](), [web/vue/src/store/init.js]()

## Gekko Instance Lifecycle

Each Gekko instance follows a specific lifecycle that is managed by the GekkoManager on the server and reflected in the UI:

1. **Creation**: A new Gekko instance is created with a specific configuration
2. **Running**: The Gekko is actively processing data and possibly executing trades
3. **Stopping**: A user-initiated stop command is processed
4. **Error Handling**: Runtime errors are captured and displayed
5. **Archiving**: Stopped or errored Gekkos are moved to the archive
6. **Deletion**: Archived Gekkos can be permanently deleted

```mermaid
stateDiagram-v2
    [*] --> Active: startGekko API call
    Active --> Stopped: stopGekko API call
    Active --> Errored: Runtime error
    Stopped --> Archived: Automatic
    Errored --> Archived: Automatic
    Archived --> [*]: deleteGekko API call
```

Sources: [web/state/gekkoManager.js]()

## Technical Implementation Details

The Web UI is built with the following main technologies:

- **Vue.js**: Frontend framework (v2.5.16)
- **Vue Router**: Client-side routing
- **Vuex**: State management
- **SuperAgent**: HTTP client for API requests
- **ReconnectingWebSocket**: WebSocket client with auto-reconnect capability
- **Pug**: Template language (former Jade)

The UI is compiled using Vue CLI (v3), which handles build tooling, bundling, and optimization.

Sources: [web/vue/package.json]()

## UI Components and Views

The Web UI provides several main views:

| View | Purpose | Main Components |
|------|---------|-----------------|
| Home | Dashboard with system overview | SystemStats, GekkoList |
| Live Gekkos | List of running Gekkos | GekkoList |
| Single Gekko | Detailed view of a specific Gekko | SingleGekko, Chart, RoundtripTable |
| New Gekko | Configuration interface for new Gekkos | GekkoConfigBuilder |
| Backtesting | Interface for backtesting strategies | BacktestConfigBuilder, BacktestResult |
| Import | Data import interface | ImportConfigBuilder |
| Config | System configuration | ConfigEditor |

Sources: [web/vue/src/components/gekko/list.vue](), [web/vue/src/components/gekko/singleGekko.vue](), [web/vue/src/components/gekko/new.vue]()

## Conclusion

The Gekko Web UI provides a user-friendly interface for interacting with the Gekko trading bot system. Its component-based architecture, real-time updates via WebSockets, and centralized state management make it a flexible and responsive application for cryptocurrency trading and market analysis.

---

# Page: API

# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/routes/backtest.js](web/routes/backtest.js)
- [web/routes/startGekko.js](web/routes/startGekko.js)
- [web/server.js](web/server.js)
- [web/vue/src/components/backtester/result/chartWrapper.vue](web/vue/src/components/backtester/result/chartWrapper.vue)
- [web/vue/src/components/backtester/result/summary.vue](web/vue/src/components/backtester/result/summary.vue)
- [web/vue/src/components/gekko/singleWatcher.vue](web/vue/src/components/gekko/singleWatcher.vue)
- [web/vue/src/components/global/paperTradeSummary.vue](web/vue/src/components/global/paperTradeSummary.vue)

</details>



## Purpose and Scope

This document details Gekko's REST API system, which provides programmatic access to Gekko's trading bot functionality. The API enables external applications to interact with Gekko without using the web UI, allowing for automated trading, custom interfaces, or integration with other systems.

The API serves two primary purposes:
1. Providing backend services for Gekko's Vue.js web interface
2. Enabling programmatic access for third-party applications and scripts

For information about the web user interface that consumes this API, see [Web UI](#8.1).

## API Architecture Overview

Gekko's API is built on a Koa.js server that exposes HTTP endpoints for various operations. The system also includes a WebSocket server for real-time communication. The API integrates with Gekko's core components to provide functionality for backtesting, live trading, and market data management.

```mermaid
graph TD
    subgraph "API Layer"
        KoaServer["Koa.js Server"]
        Router["Koa Router"]
        WSServer["WebSocket Server"]
        APIRoutes["API Routes"]
    end
    
    subgraph "State Management"
        Cache["State Cache"]
        GekkoManager["Gekko Manager"]
        ListManager["List Manager"]
        APIKeyManager["API Key Manager"]
    end
    
    subgraph "Core Functionality"
        PipelineRunner["Pipeline Runner"]
        BacktestEngine["Backtest Engine"]
        ImportSystem["Import System"]
        ExchangeInterface["Exchange Interface"]
    end
    
    Client["Client Applications"] --> KoaServer
    Client --> WSServer
    
    KoaServer --> Router
    Router --> APIRoutes
    
    APIRoutes --> Cache
    Cache -- "broadcast()" --> WSServer
    
    Cache --> GekkoManager
    Cache --> ListManager
    Cache --> APIKeyManager
    
    GekkoManager --> PipelineRunner
    APIRoutes --> PipelineRunner
    APIRoutes --> BacktestEngine
    APIRoutes --> ImportSystem
    APIRoutes --> ExchangeInterface
```

Sources: [web/server.js:1-139]()

## Server Configuration

The API server is configured in the `web/server.js` file and uses the settings defined in the UI configuration file. Key configuration options include:

| Setting | Description | Default |
|---------|-------------|---------|
| `api.host` | Hostname or IP address to bind | localhost |
| `api.port` | Port number to listen on | 3000 |
| `api.timeout` | Request timeout in milliseconds | 120000 |
| `ui.ssl` | Whether to use HTTPS | false |

Sources: [web/server.js:1-5](), [web/server.js:117-139]()

## REST API Endpoints

The API provides endpoints for various operations organized by functionality. All endpoints are prefixed with `/api`.

```mermaid
classDiagram
    class "Information Endpoints" {
        GET /api/info
        GET /api/strategies
        GET /api/exchanges
        GET /api/configPart/:part
    }
    
    class "API Key Management" {
        GET /api/apiKeys
        POST /api/addApiKey
        POST /api/removeApiKey
    }
    
    class "Data Management" {
        POST /api/import
        POST /api/scan
        POST /api/scansets
        POST /api/getCandles
    }
    
    class "Gekko Instance Management" {
        GET /api/gekkos
        POST /api/startGekko
        POST /api/stopGekko
        POST /api/deleteGekko
    }
    
    class "Backtesting" {
        POST /api/backtest
    }
    
    class "Import Management" {
        GET /api/imports
    }
```

Sources: [web/server.js:80-101]()

### Information Endpoints

These endpoints provide general information about the Gekko system:

- `GET /api/info` - Returns general information about the Gekko instance
- `GET /api/strategies` - Returns a list of available trading strategies
- `GET /api/exchanges` - Returns information about supported exchanges
- `GET /api/configPart/:part` - Returns a specific part of the configuration

Sources: [web/server.js:82-84](), [web/server.js:90]()

### API Key Management

These endpoints manage exchange API keys:

- `GET /api/apiKeys` - Lists configured API keys (without sensitive data)
- `POST /api/addApiKey` - Adds a new API key
- `POST /api/removeApiKey` - Removes an existing API key

Sources: [web/server.js:85](), [web/server.js:92-93]()

### Data Management

These endpoints handle market data:

- `POST /api/import` - Starts an import process for historical data
- `POST /api/scan` - Scans for available market data in a date range
- `POST /api/scansets` - Scans for available datasets
- `POST /api/getCandles` - Retrieves candle data for a specific market and timeframe

Sources: [web/server.js:94-97](), [web/server.js:101]()

### Gekko Instance Management

These endpoints manage Gekko trading instances:

- `GET /api/gekkos` - Lists all running Gekko instances
- `POST /api/startGekko` - Starts a new Gekko instance
- `POST /api/stopGekko` - Stops a running Gekko instance
- `POST /api/deleteGekko` - Deletes a Gekko instance

Sources: [web/server.js:89](), [web/server.js:98-100]()

### Backtesting

- `POST /api/backtest` - Runs a backtest with the provided configuration

Sources: [web/server.js:96](), [web/routes/backtest.js:1-31]()

## Example API Endpoint: Starting a Gekko Instance

The `/api/startGekko` endpoint demonstrates how Gekko's API works. This endpoint starts a new Gekko instance with the provided configuration.

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant StartGekkoRoute
    participant APIKeyManager
    participant GekkoManager
    participant PipelineRunner
    
    Client->>Router: POST /api/startGekko
    Router->>StartGekkoRoute: Forward request
    StartGekkoRoute->>StartGekkoRoute: Merge config with base config
    
    alt Live trading with API keys required
        StartGekkoRoute->>APIKeyManager: Get API keys for exchange
        APIKeyManager-->>StartGekkoRoute: Return keys
        StartGekkoRoute->>StartGekkoRoute: Merge keys into config
    end
    
    StartGekkoRoute->>GekkoManager: Add new Gekko instance
    GekkoManager->>PipelineRunner: Start pipeline with config
    GekkoManager-->>StartGekkoRoute: Return instance state
    StartGekkoRoute-->>Client: Return response
```

Sources: [web/routes/startGekko.js:1-38]()

### Request Format

```json
{
  "mode": "realtime",
  "watch": {
    "exchange": "binance",
    "currency": "USDT",
    "asset": "BTC"
  },
  "trader": {
    "enabled": true
  },
  "strategy": "MACD",
  "strategyParameters": {
    "short": 10,
    "long": 21,
    "signal": 9
  }
}
```

### Response Format

```json
{
  "id": "gekko-12345",
  "mode": "realtime",
  "type": "watcher",
  "logType": "log",
  "startAt": "2023-04-01T12:00:00Z",
  "config": {
    "watch": {
      "exchange": "binance",
      "currency": "USDT",
      "asset": "BTC"
    },
    "strategy": "MACD"
  },
  "events": {
    "initial": true,
    "latest": "initialized"
  }
}
```

## Example API Endpoint: Backtesting

The `/api/backtest` endpoint runs a backtest with the provided configuration and returns detailed results.

### Request Format

```json
{
  "gekkoConfig": {
    "watch": {
      "exchange": "binance",
      "currency": "USDT",
      "asset": "BTC"
    },
    "daterange": {
      "from": "2023-01-01T00:00:00Z",
      "to": "2023-02-01T00:00:00Z"
    },
    "strategy": "MACD",
    "strategyParameters": {
      "short": 10,
      "long": 21,
      "signal": 9
    },
    "paperTrader": {
      "feeTaker": 0.25,
      "feeMaker": 0.15,
      "feeUsing": "maker",
      "slippage": 0.05,
      "simulationBalance": {
        "asset": 0,
        "currency": 1000
      },
      "reportRoundtrips": true,
      "enabled": true
    }
  },
  "data": {
    "candleProps": ["close", "high", "low", "open", "start", "volume"],
    "indicatorResults": true,
    "report": true,
    "roundtrips": true
  }
}
```

Sources: [web/routes/backtest.js:10-18]()

### Response Format

```json
{
  "strategyParameters": {
    "short": 10,
    "long": 21,
    "signal": 9
  },
  "performanceReport": {
    "startTime": "2023-01-01T00:00:00Z",
    "endTime": "2023-02-01T00:00:00Z",
    "timespan": "1 month",
    "startPrice": 16500.0,
    "endPrice": 23000.0,
    "market": 39.39,
    "trades": 12,
    "startBalance": 1000,
    "balance": 1350.25,
    "relativeProfit": 35.03,
    "sharpe": 2.5,
    "currency": "USDT"
  },
  "roundtrips": [
    {
      "entry": {
        "price": 16800,
        "date": "2023-01-03T14:00:00Z"
      },
      "exit": {
        "price": 17500,
        "date": "2023-01-05T08:00:00Z"
      },
      "profit": 4.17,
      "duration": "1 day, 18 hours"
    }
  ],
  "indicators": {
    "macd": [
      {
        "short": 16750,
        "long": 16600,
        "signal": 16680,
        "result": 70,
        "time": "2023-01-03T12:00:00Z"
      }
    ]
  },
  "candles": [
    {
      "open": 16500,
      "high": 16550,
      "low": 16480,
      "close": 16520,
      "volume": 1500,
      "start": "2023-01-01T00:00:00Z"
    }
  ]
}
```

Sources: [web/vue/src/components/backtester/result/summary.vue:1-58](), [web/vue/src/components/global/paperTradeSummary.vue:1-64]()

## WebSocket API

In addition to the REST API, Gekko provides a WebSocket interface for real-time updates. The WebSocket server is initialized in the same file as the HTTP server.

### WebSocket Server Setup

The WebSocket server is created using the `ws` library and attached to the same HTTP server as the REST API.

```mermaid
sequenceDiagram
    participant Client
    participant WebSocketServer
    participant Cache
    participant GekkoManager
    
    Client->>WebSocketServer: Connect
    WebSocketServer->>Client: Connection established
    WebSocketServer->>WebSocketServer: Set client as alive
    
    loop Every 10 seconds
        WebSocketServer->>Client: Ping
        Client->>WebSocketServer: Pong
        WebSocketServer->>WebSocketServer: Mark client as alive
    end
    
    GekkoManager->>Cache: Update state
    Cache->>WebSocketServer: broadcast(data)
    WebSocketServer->>Client: Send updated data
```

Sources: [web/server.js:15-64]()

### WebSocket Events

The WebSocket server doesn't directly handle incoming message events. Instead, it's primarily used to broadcast updates from the Gekko system to connected clients. The broadcast function is stored in the cache and used throughout the application to send real-time updates.

## Using the API Programmatically

Below are examples of how to interact with Gekko's API using HTTP clients.

### Starting a Gekko Instance

```javascript
const axios = require('axios');

async function startGekko() {
  const response = await axios.post('http://localhost:3000/api/startGekko', {
    mode: 'realtime',
    watch: {
      exchange: 'binance',
      currency: 'USDT',
      asset: 'BTC'
    },
    strategy: 'MACD',
    strategyParameters: {
      short: 10,
      long: 21,
      signal: 9
    }
  });
  
  console.log('Gekko instance started:', response.data);
  return response.data;
}
```

### Running a Backtest

```javascript
const axios = require('axios');

async function runBacktest() {
  const response = await axios.post('http://localhost:3000/api/backtest', {
    gekkoConfig: {
      watch: {
        exchange: 'binance',
        currency: 'USDT',
        asset: 'BTC'
      },
      daterange: {
        from: '2023-01-01T00:00:00Z',
        to: '2023-02-01T00:00:00Z'
      },
      strategy: 'MACD',
      strategyParameters: {
        short: 10,
        long: 21,
        signal: 9
      }
    },
    data: {
      candleProps: ['close', 'high', 'low', 'open', 'start', 'volume'],
      indicatorResults: true,
      report: true,
      roundtrips: true
    }
  });
  
  console.log('Backtest results:', response.data);
  return response.data;
}
```

### Connecting to WebSocket for Real-time Updates

```javascript
const WebSocket = require('ws');

function connectToGekkoWebSocket() {
  const ws = new WebSocket('ws://localhost:3000');
  
  ws.on('open', function open() {
    console.log('Connected to Gekko WebSocket');
  });
  
  ws.on('message', function incoming(data) {
    const message = JSON.parse(data);
    console.log('Received update:', message);
  });
  
  ws.on('close', function close() {
    console.log('Disconnected from Gekko WebSocket');
  });
  
  return ws;
}
```

## API Security Considerations

The Gekko API doesn't include built-in authentication mechanisms. When deploying Gekko in a production environment, consider implementing additional security measures:

1. Run the API server behind a reverse proxy with proper authentication
2. Use firewall rules to restrict access to the API endpoints
3. Configure Gekko to bind only to localhost if you're accessing it from the same machine
4. Consider using HTTPS by configuring SSL in your environment

## Handling API Errors

Gekko's API returns appropriate HTTP status codes and error messages when requests fail. Common error scenarios include:

| Error Scenario | HTTP Status | Description |
|----------------|-------------|-------------|
| Invalid configuration | 400 | The request body contains invalid configuration |
| Exchange API error | 422 | Error communicating with the exchange API |
| Resource not found | 404 | The requested resource (Gekko instance, strategy, etc.) was not found |
| Internal error | 500 | An unexpected error occurred in the Gekko system |

When implementing API clients, ensure you handle these error scenarios appropriately.

Sources: [web/routes/startGekko.js:19-33]()

---

# Page: Backtesting and Paper Trading

# Backtesting and Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/gekkoStream.js](core/gekkoStream.js)
- [core/markets/backtest.js](core/markets/backtest.js)
- [core/prepareDateRange.js](core/prepareDateRange.js)
- [core/tools/dateRangeScanner.js](core/tools/dateRangeScanner.js)
- [exchange/trigger.js](exchange/trigger.js)
- [exchange/triggers/index.js](exchange/triggers/index.js)
- [exchange/triggers/trailingStop.js](exchange/triggers/trailingStop.js)
- [exchange/wrappers/bittrex.js](exchange/wrappers/bittrex.js)
- [plugins/paperTrader/paperTrader.js](plugins/paperTrader/paperTrader.js)
- [plugins/trader/trader.js](plugins/trader/trader.js)
- [strategies/DEBUG_single-advice.js](strategies/DEBUG_single-advice.js)
- [test/triggers/trailingStop.js](test/triggers/trailingStop.js)

</details>



This page documents Gekko's backtesting and paper trading functionality, which allows you to test trading strategies safely without risking real capital. While backtesting evaluates strategies against historical data, paper trading simulates trades in real-time with current market conditions.

For information about creating trading strategies to test, see [Trading Strategies](#5). For details on configuring Gekko for live trading with real money, see [Trading System](#4.2).

## Overview of Testing Methods

Gekko provides two primary methods for testing trading strategies:

1. **Backtesting** - Test strategies against historical market data to evaluate past performance
2. **Paper Trading** - Simulate real-time trading using live market data without making actual trades

```mermaid
flowchart TB
    subgraph "Strategy Testing Methods"
        Backtesting["Backtesting\n(Historical Testing)"]
        PaperTrading["Paper Trading\n(Real-time Simulation)"]
    end
    
    subgraph "Data Sources"
        Historical["Historical Data\n(Local Database)"]
        Live["Live Market Data\n(Exchange APIs)"]
    end
    
    subgraph "Evaluation"
        Performance["Performance Metrics\n- Profit/Loss\n- # of Trades\n- Win Rate\n- etc."]
    end
    
    Historical --> Backtesting
    Live --> PaperTrading
    
    Backtesting --> Performance
    PaperTrading --> Performance
```

Sources: 
- [core/markets/backtest.js:1-108]()
- [plugins/paperTrader/paperTrader.js:1-283]()

## Backtesting System

Backtesting in Gekko allows you to run a trading strategy against historical market data to see how it would have performed in the past.

### How Backtesting Works

```mermaid
sequenceDiagram
    participant Config as "Backtest Configuration"
    participant Scanner as "DateRangeScanner"
    participant Market as "Backtest Market"
    participant Reader as "Database Reader"
    participant Stream as "GekkoStream"
    participant Strategy as "Trading Strategy"
    participant PaperTrader as "Paper Trader"
    participant Analyzer as "Performance Analyzer"
    
    Config->>Scanner: Set date range
    Scanner->>Reader: Query available data
    Reader-->>Scanner: Return valid dateranges
    Scanner-->>Config: Store selected daterange
    Config->>Market: Initialize with daterange
    
    loop For Each Batch of Data
        Market->>Reader: Request candles
        Reader-->>Market: Return candle batch
        Market->>Stream: Push candles
        Stream->>Strategy: Process candles
        Strategy->>PaperTrader: Generate trading advice
        PaperTrader->>Analyzer: Record simulated trades
    end
    
    Market->>Stream: Signal end of data
    Stream->>Analyzer: Generate final report
```

Sources:
- [core/markets/backtest.js:14-106]()
- [core/prepareDateRange.js:1-67]()
- [core/tools/dateRangeScanner.js:1-138]()
- [core/gekkoStream.js:15-90]()

### Setting Up a Backtest

To run a backtest in Gekko, you need to:

1. **Select a date range** - Either manually or using the dateRangeScanner tool
2. **Choose a strategy** - Select a trading strategy to test
3. **Configure paper trader settings** - Set simulated fees and starting capital

Gekko will automatically scan the database for available historical data and present valid date ranges for backtesting.

```javascript
// Example backtest configuration (not for direct copying, reference only)
config.backtest = {
  daterange: {
    from: "2018-01-01",
    to: "2018-03-01"
  },
  batchSize: 50 // Number of candles per batch
};

config.paperTrader = {
  feeTaker: 0.25, // Simulated exchange fee for taker (%)
  feeMaker: 0.15, // Simulated exchange fee for maker (%)
  feeUsing: 'maker', // Fee setting to use
  simulationBalance: {
    asset: 0,     // Starting amount of the asset (e.g., BTC)
    currency: 1000 // Starting amount of currency (e.g., USD)
  }
};
```

Sources:
- [core/prepareDateRange.js:14-19]()
- [plugins/paperTrader/paperTrader.js:17-31]()

### Backtest Data Processing

The backtest system processes historical data in batches, transforming it into candles that are fed through Gekko's event system:

1. The `Market` class reads historical data from the database
2. Data is processed in configurable batches (default: 50 candles)
3. Each candle is pushed through the system
4. The trading strategy analyzes each candle and generates advice
5. The paper trader simulates trades based on advice
6. At the end, performance metrics are calculated

```mermaid
flowchart LR
    subgraph "Backtest Data Flow"
        direction LR
        DB[("Local Database")]
        Reader["Database Reader"]
        Market["Backtest Market"]
        Stream["GekkoStream"]
        Strategy["Trading Strategy"]
        PaperTrader["Paper Trader"]
        
        DB --> Reader
        Reader --> Market
        Market --> Stream
        Stream --> Strategy
        Strategy --> PaperTrader
    end
```

Sources:
- [core/markets/backtest.js:69-106]()
- [core/gekkoStream.js:31-77]()

## Paper Trading System

Paper trading allows you to test strategies in real-time with current market data, but without making actual trades on the exchange.

### How Paper Trading Works

The paper trader plugin:
1. Maintains a simulated portfolio
2. Calculates trade costs including fees
3. Updates the simulated portfolio based on trading advice
4. Tracks performance in real-time

```mermaid
classDiagram
    class PaperTrader {
        +portfolio {asset, currency}
        +fee
        +rawFee
        +balance
        +exposed
        +setStartBalance()
        +updatePosition(what)
        +processAdvice(advice)
        +processCandle(candle)
        +createTrigger(advice)
        +onStopTrigger()
    }
    
    class TrailingStop {
        +trail
        +initialPrice
        +previousPrice
        +trailingPoint
        +isLive
        +updatePrice(price)
        +updateTrail(trail)
        +trigger()
    }
    
    PaperTrader --> TrailingStop : creates
```

Sources:
- [plugins/paperTrader/paperTrader.js:14-283]()
- [exchange/triggers/trailingStop.js:1-62]()
- [test/triggers/trailingStop.js:1-181]()

### Paper Trading Simulation

When running in paper trading mode, the following occurs:

1. Candles from the market are processed in real-time
2. The strategy analyzes candles and generates advice (buy/sell signals)
3. The paper trader simulates the execution of these signals
4. Portfolio values and trade history are tracked
5. Performance metrics are updated in real-time

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant Stream as "GekkoStream"
    participant Strategy as "Trading Strategy"
    participant PaperTrader as "Paper Trader"
    participant EventSystem as "Event System"
    
    Market->>Stream: New candle
    Stream->>Strategy: processCandle()
    Strategy->>PaperTrader: advice (buy/sell)
    
    alt Buy Advice
        PaperTrader->>PaperTrader: updatePosition('long')
        PaperTrader->>PaperTrader: Calculate fees
        PaperTrader->>PaperTrader: Update portfolio
        PaperTrader->>EventSystem: Emit 'tradeCompleted'
        
        opt If advice has trailing stop
            PaperTrader->>PaperTrader: createTrigger()
            PaperTrader->>EventSystem: Emit 'triggerCreated'
        end
    else Sell Advice
        PaperTrader->>PaperTrader: updatePosition('short')
        PaperTrader->>PaperTrader: Calculate fees
        PaperTrader->>PaperTrader: Update portfolio
        PaperTrader->>EventSystem: Emit 'tradeCompleted'
    end
    
    PaperTrader->>EventSystem: Emit 'portfolioChange'
    PaperTrader->>EventSystem: Emit 'portfolioValueChange'
```

Sources:
- [plugins/paperTrader/paperTrader.js:117-184]()
- [plugins/paperTrader/paperTrader.js:257-281]()

### Fee Calculation

The paper trader simulates exchange fees to provide realistic results:

```javascript
// Method for extracting fees from a trade amount
PaperTrader.prototype.extractFee = function(amount) {
  amount *= 1e8;
  amount *= this.fee;
  amount = Math.floor(amount);
  amount /= 1e8;
  return amount;
}
```

Sources:
- [plugins/paperTrader/paperTrader.js:60-66]()

### Risk Management with Trailing Stop

Both paper trading and live trading support trailing stop orders, which automatically adjust stop loss prices as the market moves favorably:

```mermaid
flowchart TD
    subgraph "Trailing Stop Behavior"
        Init["Initialize Trailing Stop\nwith initial price and trail value"]
        PriceUp["Market price increases"]
        AdjustStop["Move stop price up\n(keeping the same trail distance)"]
        PriceDown["Market price decreases\nbut stays above stop price"]
        NoAction["No action\n(stop remains at current level)"]
        PriceTrigger["Market price falls\nto or below stop price"]
        TriggerSell["Trigger sell order"]
        
        Init --> PriceUp
        PriceUp --> AdjustStop
        AdjustStop --> PriceUp
        
        Init --> PriceDown
        PriceDown --> NoAction
        NoAction --> PriceDown
        
        NoAction --> PriceTrigger
        AdjustStop --> PriceTrigger
        PriceTrigger --> TriggerSell
    end
```

Sources:
- [exchange/triggers/trailingStop.js:1-62]()
- [test/triggers/trailingStop.js:1-181]()
- [plugins/paperTrader/paperTrader.js:186-219]()

## Comparing Live Trading and Paper Trading

The table below shows key differences between paper trading and live trading:

| Feature | Paper Trading | Live Trading |
|---------|--------------|--------------|
| Real Funds | No (simulated) | Yes (actual exchange balance) |
| Market Data | Real-time or historical | Real-time only |
| Order Execution | Instant (simulated) | May experience slippage, partial fills |
| API Keys Required | No | Yes |
| Risk | None | Financial risk |
| Fee Calculation | Simulated based on config | Actual exchange fees |
| Order Types | Simplified | Limited by exchange capabilities |
| Interface | Same as live trading | Same as paper trading |

Sources:
- [plugins/paperTrader/paperTrader.js:1-283]()
- [plugins/trader/trader.js:1-413]()

## Transitioning from Testing to Live Trading

When you're satisfied with a strategy's performance in backtesting and paper trading, you can transition to live trading by:

1. Confirming the strategy works well in paper trading under current market conditions
2. Setting up exchange API keys
3. Configuring proper risk management settings
4. Switching from paper trader to live trader in Gekko's configuration

Both paper trading and live trading use the same event system and data flow, making the transition seamless:

```mermaid
flowchart LR
    subgraph "Common Components"
        Market["Market Data"]
        Stream["GekkoStream"]
        Strategy["Trading Strategy"]
    end
    
    subgraph "Trading Modes"
        PaperTrader["Paper Trader Plugin"]
        LiveTrader["Live Trader Plugin"]
    end
    
    Market --> Stream
    Stream --> Strategy
    Strategy --> PaperTrader
    Strategy --> LiveTrader
    
    PaperTrader --> |"If paper trading mode"|SimResult["Simulated Results"]
    LiveTrader --> |"If live trading mode"|Exchange["Exchange API\n(Real Orders)"]
```

Sources:
- [plugins/paperTrader/paperTrader.js:117-184]()
- [plugins/trader/trader.js:140-228]()
- [core/gekkoStream.js:15-29]()

## Common Issues and Troubleshooting

### Backtesting Issues

- **Missing or incomplete data**: Gekko will warn you if your historical data has gaps
- **Unrealistic results**: Ensure your fee settings and starting balance are realistic
- **Strategy warmup**: Some indicators require a warmup period before generating valid signals

### Paper Trading Issues

- **Unrealistic execution**: Paper trading assumes perfect order execution, which may not reflect real market conditions
- **Trailing stop behavior**: Paper trading simulates trailing stops locally, while exchanges may implement them differently
- **Configuration issues**: Ensure your paper trader settings mirror your intended exchange settings

Sources:
- [core/markets/backtest.js:83-90]()
- [plugins/paperTrader/paperTrader.js:252-256]()

## Summary

Backtesting and paper trading are essential tools for developing and validating trading strategies before risking real capital. Gekko implements both tools as part of its plugin system, allowing seamless testing and transition to live trading.

Backtesting provides historical performance analysis, while paper trading offers a risk-free environment to test strategies under current market conditions. Both methods use the same core components as live trading, ensuring consistent behavior when transitioning from simulation to real money.

Sources:
- [core/markets/backtest.js:1-108]()
- [plugins/paperTrader/paperTrader.js:1-283]()
- [plugins/trader/trader.js:1-413]()
- [core/gekkoStream.js:1-121]()

---

# Page: Backtesting System

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/gekkoStream.js](core/gekkoStream.js)
- [core/markets/backtest.js](core/markets/backtest.js)
- [core/prepareDateRange.js](core/prepareDateRange.js)
- [core/tools/dateRangeScanner.js](core/tools/dateRangeScanner.js)
- [core/workers/pipeline/child.js](core/workers/pipeline/child.js)
- [core/workers/pipeline/messageHandlers/backtestHandler.js](core/workers/pipeline/messageHandlers/backtestHandler.js)
- [plugins/backtestResultExporter.js](plugins/backtestResultExporter.js)
- [web/vue/src/components/backtester/result/result.vue](web/vue/src/components/backtester/result/result.vue)
- [web/vue/src/components/backtester/result/roundtripTable.vue](web/vue/src/components/backtester/result/roundtripTable.vue)

</details>



This document describes the backtesting system in Gekko, which allows users to test trading strategies against historical market data without risking real funds. The backtesting system simulates how a strategy would have performed over a specific time period using historical price data stored in a local database.

For information about paper trading (real-time simulation), see [Paper Trading](#9.2).

## Overview

The backtesting system in Gekko takes historical market data and feeds it through a trading strategy as if it were happening in real-time. It simulates buying and selling based on the strategy's signals and calculates performance metrics to help assess strategy effectiveness.

```mermaid
flowchart TD
    subgraph "Backtesting System"
        DateRangeScanner["DateRangeScanner"] --> BacktestMarket["Backtest Market"]
        BacktestMarket --> GekkoStream["GekkoStream"]
        GekkoStream --> TradingAdvisor["TradingAdvisor"]
        TradingAdvisor --> Strategy["Trading Strategy"]
        TradingAdvisor --> PaperTrader["PaperTrader"]
        PaperTrader --> BacktestResultExporter["BacktestResultExporter"]
    end
```

Sources: [core/tools/dateRangeScanner.js:1-137](), [core/markets/backtest.js:1-109](), [core/gekkoStream.js:1-121](), [plugins/backtestResultExporter.js:1-147]()

## Architecture

The backtesting system is implemented as a special instance of Gekko's overall pipeline architecture, with components specifically designed for historical data processing.

```mermaid
classDiagram
    class BacktestMarket {
        +get()
        +processCandles()
    }
    
    class GekkoStream {
        +_write()
        +flushDefferedEvents()
        +finalize()
    }
    
    class TradingAdvisor {
        +processCandle()
        +finish()
    }
    
    class PaperTrader {
        +processCandle()
        +relayPortfolioChange()
    }
    
    class BacktestResultExporter {
        +processRoundtrip()
        +processPerformanceReport()
        +processStratCandle()
        +writeToDisk()
    }
    
    BacktestMarket --> GekkoStream: candles
    GekkoStream --> TradingAdvisor: processCandle
    TradingAdvisor --> PaperTrader: advice
    PaperTrader --> BacktestResultExporter: trades, portfolio
```

Sources: [core/markets/backtest.js:24-106](), [core/gekkoStream.js:15-119](), [plugins/backtestResultExporter.js:12-144]()

## Data Flow Process

The backtesting process consists of several sequential steps:

```mermaid
sequenceDiagram
    participant User
    participant DateRangeScanner
    participant BacktestMarket
    participant GekkoStream
    participant Strategy
    participant PaperTrader
    participant ResultExporter
    
    User->>DateRangeScanner: Request available dateranges
    DateRangeScanner->>User: Display available dateranges
    User->>BacktestMarket: Select daterange
    
    loop For each batch of candles
        BacktestMarket->>GekkoStream: Push historical candles
        GekkoStream->>Strategy: Process candles
        Strategy->>GekkoStream: Emit trading advice
        GekkoStream->>PaperTrader: Process advice
        PaperTrader->>ResultExporter: Record simulated trades
    end
    
    BacktestMarket->>GekkoStream: Signal end of data
    GekkoStream->>ResultExporter: Finalize backtest
    ResultExporter->>User: Return performance metrics
```

Sources: [core/tools/dateRangeScanner.js:18-136](), [core/markets/backtest.js:51-106](), [core/gekkoStream.js:31-102](), [plugins/backtestResultExporter.js:86-119]()

## Key Components

### Date Range Scanner

Before running a backtest, Gekko scans the local database to find available historical data. The `dateRangeScanner` module handles this by:

1. Checking if the candles table exists
2. Finding the earliest and latest data points
3. Scanning for gaps in the data
4. Returning valid date ranges for backtesting

The scanner uses a batch-based approach to efficiently detect complete data segments in the database.

Sources: [core/tools/dateRangeScanner.js:1-137](), [core/prepareDateRange.js:1-67]()

### Backtest Market

The backtest market provides historical candle data for the chosen date range. Unlike live markets, it:

- Reads data from a local database rather than an exchange API
- Processes data in batches for efficiency
- Converts timestamps to moment.js objects for consistent handling
- Pushes candles through the stream in chronological order
- Outputs a special "isFinished" message at the end of the data

The backtest market is implemented as a Node.js Readable stream, allowing it to integrate with Gekko's streaming pipeline architecture.

Sources: [core/markets/backtest.js:24-106]()

### GekkoStream

The GekkoStream serves as the central pipeline that:

- Receives candles from the backtest market
- Distributes candles to all registered "candle consumers" (plugins)
- Manages the flow of events between components
- Ensures proper finalization when backtesting is complete

Its core functionality is in the `_write` method, which distributes each candle to all registered plugins.

Sources: [core/gekkoStream.js:15-119]()

### Result Exporter

The `backtestResultExporter` plugin collects and compiles the results of the backtest, including:

- Performance metrics
- Trade roundtrips (entry and exit points)
- Strategy updates
- Candle data with indicators
- Portfolio value changes

It can export this data as JSON for analysis or visualization.

Sources: [plugins/backtestResultExporter.js:12-144]()

## Configuration and Execution

The backtesting system is configured through Gekko's config file. Important configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `backtest.daterange` | The time period to test (from/to) |
| `backtest.batchSize` | Number of candles to process in each batch |
| `backtestResultExporter.writeToDisk` | Whether to save results to disk |
| `backtestResultExporter.data` | What data to include in results |

Backtests are executed in a child process to isolate them from the main Gekko application:

```mermaid
flowchart LR
    subgraph "Main Process"
        WebUI["Web UI"]
        PipelineParent["Pipeline Parent"]
    end
    
    subgraph "Child Process"
        PipelineChild["Pipeline Child"]
        BacktestMarket["Backtest Market"]
        GekkoStream["GekkoStream"]
        Plugins["Plugins"]
    end
    
    WebUI --> PipelineParent
    PipelineParent --> PipelineChild: "start message"
    PipelineChild --> BacktestMarket
    BacktestMarket --> GekkoStream
    GekkoStream --> Plugins
    Plugins --> PipelineChild: "backtest results"
    PipelineChild --> PipelineParent: "backtest message"
```

Sources: [core/workers/pipeline/child.js:1-66](), [core/workers/pipeline/messageHandlers/backtestHandler.js:1-25]()

## Result Visualization

The backtest results are displayed in the web UI, showing:

1. Performance summary (profit/loss, number of trades, win rate, etc.)
2. Price chart with trade indicators
3. Detailed roundtrips table showing each trade

The roundtrips table is particularly useful for understanding strategy performance:

| Field | Description |
|-------|-------------|
| Entry at | When the position was opened |
| Exit at | When the position was closed |
| Exposure | How long the position was held |
| Entry balance | Portfolio value at entry |
| Exit balance | Portfolio value at exit |
| P&L | Profit or loss (absolute) |
| Profit | Profit or loss (percentage) |

Sources: [web/vue/src/components/backtester/result/result.vue:1-42](), [web/vue/src/components/backtester/result/roundtripTable.vue:1-94]()

## Technical Implementation Details

### Data Batching

To handle large datasets efficiently, the backtesting system processes data in batches:

```mermaid
flowchart LR
    subgraph "Database"
        HistoricalData["Historical Data"]
    end
    
    subgraph "Backtest Market"
        Reader["Reader"]
        BatchIterator["Batch Iterator"]
    end
    
    subgraph "Processing"
        GekkoStream["GekkoStream"]
    end
    
    HistoricalData --> Reader
    Reader --> BatchIterator
    BatchIterator --> GekkoStream
    
    BatchIterator --> BatchIterator: "Move to next batch"
```

The batch size is configurable and affects memory usage and processing speed. Each batch is processed completely before the next is loaded.

Sources: [core/markets/backtest.js:38-106]()

### Error Handling

The backtesting system includes several error handling mechanisms:

1. Validation of date ranges before starting
2. Detection and warning about incomplete data
3. Proper process termination on errors
4. Message passing between parent and child processes for error reporting

Sources: [core/workers/pipeline/child.js:57-66](), [core/markets/backtest.js:69-90]()

## Limitations

The backtesting system has several inherent limitations to be aware of:

1. **Look-ahead bias** - Care must be taken in strategy development to avoid using future information
2. **Execution simulation** - Order execution is simplified compared to real markets
3. **Liquidity assumptions** - Backtests assume orders can be fully filled at the candle price
4. **Historical data completeness** - Results can only be as good as the historical data available

Sources: [core/markets/backtest.js:33-36]()

---

# Page: Paper Trading

# Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchange/trigger.js](exchange/trigger.js)
- [exchange/triggers/index.js](exchange/triggers/index.js)
- [exchange/triggers/trailingStop.js](exchange/triggers/trailingStop.js)
- [exchange/wrappers/bittrex.js](exchange/wrappers/bittrex.js)
- [plugins/paperTrader/paperTrader.js](plugins/paperTrader/paperTrader.js)
- [plugins/trader/trader.js](plugins/trader/trader.js)
- [strategies/DEBUG_single-advice.js](strategies/DEBUG_single-advice.js)
- [test/triggers/trailingStop.js](test/triggers/trailingStop.js)

</details>



## Overview

Paper Trading in Gekko is a simulation mode that allows users to test trading strategies using real market data without risking actual funds. This feature enables strategy development, testing, and refinement in a risk-free environment that closely mirrors live trading behavior.

For information about backtesting (testing strategies against historical data), see [Backtesting System](#9.1).

Sources: [plugins/paperTrader/paperTrader.js:1-284]()

## How Paper Trading Works

Paper trading operates as a plugin within Gekko's event-driven architecture. It maintains a simulated portfolio with virtual currency and assets, processes market data in real-time, and executes virtual trades based on strategy advice.

Unlike backtesting, paper trading runs in real-time and processes live market data, providing a more realistic simulation of how a strategy would perform in actual market conditions.

### Paper Trading Workflow

Paper Trading in Gekko:
1. Initializes a virtual portfolio with configurable starting balances
2. Receives real-time market data (candles)
3. Updates portfolio valuations as prices change
4. Receives and processes trading advice from strategies
5. Simulates trade execution including fees
6. Tracks performance metrics
7. Emits events for other plugins to consume

Paper Trading Diagram

```mermaid
sequenceDiagram
    participant Market as "Market"
    participant TradingAdvisor as "TradingAdvisor"
    participant Strategy as "Strategy"
    participant PaperTrader as "PaperTrader"
    participant PerformanceAnalyzer as "PerformanceAnalyzer"
    
    Market->>PaperTrader: candle event
    PaperTrader->>PaperTrader: update price
    PaperTrader->>PaperTrader: update portfolio value
    
    Market->>TradingAdvisor: candle event
    TradingAdvisor->>Strategy: process candle
    Strategy->>TradingAdvisor: emit advice
    TradingAdvisor->>PaperTrader: advice event
    
    PaperTrader->>PaperTrader: processAdvice()
    PaperTrader->>PaperTrader: updatePosition()
    PaperTrader->>PaperTrader: calculate fees
    PaperTrader->>PerformanceAnalyzer: tradeCompleted event
    
    PaperTrader->>PaperTrader: relayPortfolioChange()
    PaperTrader->>PaperTrader: relayPortfolioValueChange()
```

Sources: [plugins/paperTrader/paperTrader.js:117-184](), [plugins/paperTrader/paperTrader.js:257-281]()

### Paper Trading in the Plugin System

This diagram shows how Paper Trading fits into Gekko's plugin-based architecture:

```mermaid
graph TD
    subgraph "Core System"
        Market["Market Data"]
        Pipeline["Pipeline"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Strategy Layer"
        TradingAdvisor["TradingAdvisor Plugin"]
        Strategy["Trading Strategy"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Execution Layer"
        PaperTrader["PaperTrader Plugin"]
        LiveTrader["Trader Plugin (Live)"]
    end
    
    subgraph "Analysis Layer"
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    Market -->|"candle data"| GekkoStream
    Pipeline -->|"configures"| GekkoStream
    GekkoStream -->|"candle events"| TradingAdvisor
    GekkoStream -->|"candle events"| PaperTrader
    
    TradingAdvisor -->|"manages"| Strategy
    Strategy -->|"uses"| Indicators
    Strategy -->|"advice events"| PaperTrader
    Strategy -->|"advice events"| LiveTrader
    
    PaperTrader -->|"trade events"| PerformanceAnalyzer
    LiveTrader -->|"trade events"| PerformanceAnalyzer
```

Sources: [plugins/paperTrader/paperTrader.js:14-45]()

## Configuration

The paper trader accepts several configuration parameters that affect how trades are simulated:

```javascript
// Configuration structure (in config.js)
config.paperTrader = {
  // Fee structure
  feeMaker: 0.25, // Maker fee percentage
  feeTaker: 0.25, // Taker fee percentage
  feeUsing: 'maker', // Which fee to use ('maker' or 'taker')
  
  // Starting balance
  simulationBalance: {
    asset: 1,     // Initial asset amount (e.g., 1 BTC)
    currency: 100 // Initial currency amount (e.g., 100 USD)
  },
  
  // Reporting settings
  reportRoundtrips: true, // Report closed trades
  enabled: true
}
```

The configuration defines:
- Fee structure used for simulating trading costs
- Initial portfolio balance (asset and currency amounts)
- Reporting preferences

Sources: [plugins/paperTrader/paperTrader.js:17-31]()

## Core Components

### PaperTrader Class

The `PaperTrader` class forms the heart of the paper trading system in Gekko. It implements an event emitter interface and handles the following responsibilities:

1. Portfolio management
2. Trade simulation
3. Fee calculation
4. Performance tracking
5. Event handling

Here's a breakdown of its main methods:

| Method | Description |
|--------|-------------|
| `processCandle` | Updates current price and recalculates portfolio value |
| `processAdvice` | Handles buy/sell recommendations from the strategy |
| `updatePosition` | Simulates executing a trade, applies fees |
| `getBalance` | Calculates total portfolio value |
| `extractFee` | Applies trading fees to a transaction amount |
| `createTrigger` | Sets up trailing stop loss triggers |
| `onStopTrigger` | Handles when a trailing stop is triggered |

Sources: [plugins/paperTrader/paperTrader.js:14-45](), [plugins/paperTrader/paperTrader.js:117-184](), [plugins/paperTrader/paperTrader.js:257-281]()

### Trade Simulation Logic

Paper trading simulates buying and selling by updating a virtual portfolio. Here's how trade execution works:

```mermaid
flowchart TD
    A["Strategy produces advice (buy/sell)"]
    B["PaperTrader receives advice"]
    C["Check if trade is valid"]
    D1["For BUY: Convert currency to asset minus fees"]
    D2["For SELL: Convert asset to currency minus fees"]
    E["Update virtual portfolio"]
    F["Calculate new portfolio value"]
    G["Emit trade events"]
    
    A --> B
    B --> C
    C --> D1
    C --> D2
    D1 --> E
    D2 --> E
    E --> F
    F --> G
```

The trade simulation takes into account:
- Current price at time of trade
- Trading fees (configurable)
- Available portfolio balance
- Asset and currency conversion

Sources: [plugins/paperTrader/paperTrader.js:75-107](), [plugins/paperTrader/paperTrader.js:117-184]()

### Fee Calculation

The paper trader can simulate trading fees using either maker or taker fee structures. The fees are applied when simulating trades:

```javascript
// Fee is applied as a percentage of the transaction
amount = this.extractFee(this.portfolio.currency / this.price);
```

The `extractFee` method applies the configured fee percentage to the trade amount:

```javascript
PaperTrader.prototype.extractFee = function(amount) {
  amount *= 1e8;
  amount *= this.fee;
  amount = Math.floor(amount);
  amount /= 1e8;
  return amount;
}
```

This ensures that simulated trades account for transaction costs similar to those on real exchanges.

Sources: [plugins/paperTrader/paperTrader.js:60-66](), [plugins/paperTrader/paperTrader.js:84](), [plugins/paperTrader/paperTrader.js:96]()

## Advanced Features

### Trailing Stop Loss

Paper trading supports trailing stop loss orders, which are triggered when the price drops by a certain percentage from its peak. This mimics a common risk management technique used in live trading.

#### Trailing Stop Implementation

```mermaid
classDiagram
    class TrailingStop {
        -trail: number
        -initialPrice: number
        -trailingPoint: number
        -isLive: boolean
        -previousPrice: number
        +constructor(options)
        +updatePrice(price)
        +updateTrail(trail)
        +trigger()
        +cancel()
    }
    
    class PaperTrader {
        -activeStopTrigger: object
        +createTrigger(advice)
        +onStopTrigger()
    }
    
    PaperTrader --> TrailingStop : creates
```

Trailing stop functionality:
1. When a strategy sends a buy advice with a trailing stop trigger
2. Paper trader creates a TrailingStop instance
3. The stop adjusts its trigger price upward as the market price rises
4. If the price falls below the trailing point, the stop is triggered
5. Paper trader automatically executes a sell when triggered

Sources: [plugins/paperTrader/paperTrader.js:186-219](), [plugins/paperTrader/paperTrader.js:221-250](), [exchange/triggers/trailingStop.js:1-62]()

## Events System

Paper Trader emits events to communicate with other parts of the Gekko system:

| Event | Description | Data Payload |
|-------|-------------|--------------|
| `tradeInitiated` | A new trade is started | Trade ID, action, portfolio state |
| `tradeCompleted` | A trade has been executed | Trade details, price, amount, fees |
| `portfolioChange` | Asset allocation changed | Current asset and currency amounts |
| `portfolioValueChange` | Total value changed | Current balance |
| `triggerCreated` | Stop loss created | Trigger ID and properties |
| `triggerFired` | Stop loss triggered | Trigger ID and time |
| `triggerAborted` | Stop loss cancelled | Trigger ID and reason |

These events are consumed by other plugins, especially the Performance Analyzer, which tracks metrics like profit/loss, winning ratio, and other performance indicators.

Sources: [plugins/paperTrader/paperTrader.js:47-58](), [plugins/paperTrader/paperTrader.js:157-183](), [plugins/paperTrader/paperTrader.js:197-205](), [plugins/paperTrader/paperTrader.js:225-247]()

## Paper Trading vs. Live Trading

This table highlights the key differences between paper trading and live trading in Gekko:

| Feature | Paper Trading | Live Trading |
|---------|--------------|--------------|
| **Risk** | No real money at risk | Real funds at risk |
| **Execution** | Instantaneous simulated execution | Real exchange API calls with potential delays |
| **Slippage** | Not simulated | Real slippage occurs |
| **Order Types** | Limited simulation | Full range available on exchange |
| **Fees** | Configured fixed rates | Actual exchange fees |
| **Implementation** | `PaperTrader` class | `Trader` class |
| **Data Source** | Live market data | Live market data |
| **Portfolio** | Virtual, simulated balance | Actual exchange balances |

Paper trading provides a good approximation of live trading but cannot perfectly simulate all market conditions like liquidity issues, partial fills, and execution delays.

Sources: [plugins/paperTrader/paperTrader.js:1-284](), [plugins/trader/trader.js:1-413]()

## Conclusion

Paper trading serves as a crucial bridge between backtesting and live trading in Gekko. It allows users to:

1. Test strategies with real-time data before risking actual funds
2. Understand how a strategy performs in market conditions
3. Refine strategy parameters in a realistic environment
4. Gain confidence in a strategy's performance

While it doesn't capture all nuances of live trading, it provides a valuable risk-free environment for strategy development and testing. This makes it an essential tool in the workflow from strategy conception to live deployment.

---

# Page: Extending Gekko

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

# Page: Adding Exchanges

# Adding Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pipeline.js](core/pipeline.js)
- [docs/extending/add_a_plugin.md](docs/extending/add_a_plugin.md)
- [docs/extending/add_an_exchange.md](docs/extending/add_an_exchange.md)
- [docs/internals/gekko_ui.md](docs/internals/gekko_ui.md)
- [web/routes/baseConfig.js](web/routes/baseConfig.js)

</details>



This document provides a technical guide for implementing support for new cryptocurrency exchanges in Gekko. It covers the requirements, interface methods, and capabilities that must be exposed by an exchange wrapper to integrate successfully with the Gekko trading bot system. For information about using existing exchanges, see [Exchange Integration](#4) and for information on how exchanges work within the trading system, see [Trading System](#4.2).

## Overview

Gekko uses an exchange abstraction layer to communicate with different cryptocurrency exchanges. This abstraction allows trading strategies to remain exchange-agnostic while Gekko Broker handles the specifics of interacting with each exchange's API. To add support for a new exchange, you need to create an exchange wrapper that implements a standardized interface.

### Exchange Wrapper System Architecture

```mermaid
graph TD
    subgraph "Gekko System"
        Strategy["Trading Strategy"]
        GekkoBroker["Gekko Broker"]
        Pipeline["Pipeline"]
    end
    
    subgraph "Exchange Wrappers"
        ExchangeInterface["Exchange Interface"]
        Binance["Binance Wrapper"]
        Bitfinex["Bitfinex Wrapper"]
        GDAX["GDAX Wrapper"]
        Kraken["Kraken Wrapper"]
        CustomExchange["Your Custom Exchange"]
    end
    
    Strategy --> GekkoBroker
    GekkoBroker --> ExchangeInterface
    Pipeline --> GekkoBroker
    
    ExchangeInterface --> Binance
    ExchangeInterface --> Bitfinex
    ExchangeInterface --> GDAX
    ExchangeInterface --> Kraken
    ExchangeInterface --> CustomExchange
```

Sources: [docs/extending/add_an_exchange.md:1-11](). [core/pipeline.js:1-11]()

## Creating an Exchange Wrapper

### File Structure and Dependencies

To add a new exchange to Gekko:

1. Create a new file in the `exchange/wrappers` directory named after your exchange's slug (e.g., `binance.js`)
2. Use an npm module to query the exchange's API when possible
3. Implement the required methods and capabilities

```mermaid
classDiagram
    class Exchange {
        <<interface>>
        +getCapabilities() static
        +getTrades(since, callback, descending)
        +getTicker(callback)
        +getFee(callback)
        +getPortfolio(callback)
        +getLotSize(tradeType, amount, size, callback)
        +buy(amount, price, callback)
        +sell(amount, price, callback)
        +getOrder(order, callback)
        +checkOrder(order, callback)
        +cancelOrder(order, callback)
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
        +isValidPrice(price)*
        +isValidLot(price, amount)*
    }
    
    class YourExchangeWrapper {
        -api
        +constructor(config)
        +methods...
    }
    
    Exchange <|-- YourExchangeWrapper
```

*Note: Methods marked with asterisk (*) are optional*

Sources: [docs/extending/add_an_exchange.md:7-11]()

## Required Methods

### Market Data Methods

#### getTrades

```javascript
this.exchange.getTrades(since, callback, descending);
```

This method fetches historical trade data from the exchange. Required for both paper trading and backtesting.

- **Parameters**:
  - `since`: Unix timestamp (string or integer) to fetch trades from
  - `callback`: Function to call with `(error, trades)` parameters
  - `descending`: Boolean indicating the order of trades

- **Expected `trades` format**:
  - Array of trade objects with:
    - `date`: Unix timestamp (string or int)
    - `price`: Price in currency per asset
    - `amount`: Amount of asset
    - `tid`: Trade ID

Sources: [docs/extending/add_an_exchange.md:22-36]()

### Exchange Information Methods

#### getTicker

```javascript
this.exchange.getTicker(callback);
```

Gets the current market data.

- **Parameters**:
  - `callback`: Function to call with `(error, ticker)` parameters

- **Expected `ticker` format**:
  - Object with at least `bid` and `ask` properties (floats)

#### getFee

```javascript
this.exchange.getFee(callback);
```

Gets the trading fee.

- **Parameters**:
  - `callback`: Function to call with `(error, fee)` parameters

- **Expected `fee` format**:
  - Float representing the percentage (e.g., 0.002 for 0.2%)

#### getPortfolio

```javascript
this.exchange.getPortfolio(callback);
```

Gets the current portfolio/balance.

- **Parameters**:
  - `callback`: Function to call with `(error, portfolio)` parameters

- **Expected `portfolio` format**:
  - Array of objects with `name` (uppercase string) and `amount` (float)

#### getLotSize

```javascript
this.exchange.getLotSize(tradeType, amount, size, callback);
```

Gets the minimum order size for the exchange.

- **Parameters**:
  - `tradeType`: Buy or sell
  - `amount`: Amount to trade
  - `size`: Size of the order
  - `callback`: Function to call with `(error, lot)` parameters

- **Expected `lot` format**:
  - Object with `amount` and `purchase` size
  - Return 0 for both if lot size is too small

Sources: [docs/extending/add_an_exchange.md:41-67]()

### Trading Methods

#### buy / sell

```javascript
this.exchange.buy(amount, price, callback);
this.exchange.sell(amount, price, callback);
```

Creates a buy or sell order.

- **Parameters**:
  - `amount`: Amount of asset to buy/sell
  - `price`: Price per asset
  - `callback`: Function to call with `(error, order)` parameters

- **Expected `order` format**:
  - Identifier that can be passed to other order methods

#### getOrder

```javascript
this.exchange.getOrder(order, callback);
```

Gets information about a completed order.

- **Parameters**:
  - `order`: Order identifier from buy/sell
  - `callback`: Function to call with `(error, order)` parameters

- **Expected `order` format**:
  - Object with `price` (average), `amount` (traded), and `date` (moment object)

#### checkOrder

```javascript
this.exchange.checkOrder(order, callback);
```

Checks the status of an order.

- **Parameters**:
  - `order`: Order identifier from buy/sell
  - `callback`: Function to call with `(error, result)` parameters

- **Expected `result` format**:
  - Object with:
    - `open`: Whether order is in orderbook
    - `executed`: Whether order is filled
    - `filledAmount`: Amount filled (only needed if `open` is true and `executed` is false)

#### cancelOrder

```javascript
this.exchange.cancelOrder(order, callback);
```

Cancels an open order.

- **Parameters**:
  - `order`: Order identifier from buy/sell
  - `callback`: Function to call with `(error, filled, fill)` parameters

- **Expected parameters**:
  - `filled`: Boolean indicating if order was filled before cancellation
  - `fill`: Optional object with `amountFilled` or `remaining` properties

Sources: [docs/extending/add_an_exchange.md:67-97]()

### Number Formatting Methods

#### roundPrice / roundAmount

```javascript
this.exchange.roundPrice(rawPrice);
this.exchange.roundAmount(rawAmount);
```

Format numbers according to exchange requirements.

- Returns a price/amount that Gekko Broker can use in orders
- Can return a string if representation is important for the exchange

Sources: [docs/extending/add_an_exchange.md:99-109]()

## Optional Methods

#### isValidPrice

```javascript
this.exchange.isValidPrice(price);
```

Checks if a price is valid for the exchange.

- Returns boolean

#### isValidLot

```javascript
this.exchange.isValidLot(price, amount);
```

Checks if the lot size (order size) is valid.

- Returns boolean

Sources: [docs/extending/add_an_exchange.md:111-123]()

## Error Handling

Exchange wrappers must handle errors appropriately, including:

1. **Temporary errors** (network issues, exchange overload):
   - Pass an error with `notFatal: true` property

2. **Retryable errors** (e.g., insufficient funds after order cancellation):
   - Pass an error with `retry: n` property where `n` is the number of retries

3. **Fatal errors** (invalid API keys, permanent issues):
   - Pass the error directly

Gekko provides a retry helper with exponential backoff strategy.

```mermaid
flowchart TD
    A["API Call"] --> B["Response"]
    B --> C{"Error?"}
    C -->|"Yes"| D{"Error Type"}
    C -->|"No"| E["Handle Success"]
    
    D -->|"Temporary"| F["Add notFatal: true"]
    D -->|"Retryable"| G["Add retry: n"]
    D -->|"Fatal"| H["Pass Error Directly"]
    
    F --> I["Retry Helper"]
    G --> I
    I -->|"Retry Limit Not Reached"| A
    I -->|"Retry Limit Reached"| H
    
    E --> J["Return Formatted Data"]
    H --> K["Upstream Error"]
```

Sources: [docs/extending/add_an_exchange.md:125-137]()

## Exchange Capabilities

Each exchange wrapper must provide a static `getCapabilities()` method that returns an object with the following properties:

| Property | Type | Description |
|----------|------|-------------|
| name | String | Proper name of the exchange |
| slug | String | Slug name (should match filename) |
| currencies | Array | Supported currencies |
| assets | Array | Supported assets |
| pairs | Array | Allowed currency/asset combinations |
| maxHistoryFetch | Number/null | Max trades to fetch in getTrades |
| providesHistory | String/Boolean | How historical data is provided ('date', 'tid', or false) |
| fetchTimespan | Number | Fixed timespan in minutes between first and last trade per fetch |
| tradable | Boolean | If Gekko supports automatic trading on this exchange |
| requires | Array | Required API credentials |
| forceReorderDelay | Boolean | Whether a delay is needed after canceling orders |
| gekkoBroker | String | Compatible version of Gekko Broker |
| limitedCancelConfirmation | Boolean | Whether partial fill information is excluded from cancel responses |

### Example Capabilities Implementation

```javascript
Trader.getCapabilities = function () {
  return {
    name: 'Example Exchange',
    slug: 'exampleexchange',
    currencies: ['USD', 'EUR'],
    assets: ['BTC', 'ETH'],
    maxTradesAge: 60,
    maxHistoryFetch: null,
    markets: [
      { pair: ['USD', 'BTC'], minimalOrder: { amount: 0.001, unit: 'asset' } },
      { pair: ['EUR', 'BTC'], minimalOrder: { amount: 0.001, unit: 'asset' } },
      { pair: ['USD', 'ETH'], minimalOrder: { amount: 0.01, unit: 'asset' } }
    ],
    requires: ['key', 'secret'],
    fetchTimespan: 60,
    providesHistory: 'date',
    gekkoBroker: '0.6.2',
    limitedCancelConfirmation: false
  };
}
```

Sources: [docs/extending/add_an_exchange.md:137-181]()

## Exchange Implementation Flow

```mermaid
sequenceDiagram
    participant Gekko as "Gekko/Strategy"
    participant Broker as "Gekko Broker"
    participant Wrapper as "Exchange Wrapper"
    participant API as "Exchange API"
    
    Gekko->>Broker: Trading action
    Broker->>Wrapper: Call method (buy/sell/etc.)
    Wrapper->>API: Format & send API request
    API-->>Wrapper: Response
    
    alt Success
        Wrapper-->>Broker: Formatted response
        Broker-->>Gekko: Order result
    else Error
        Wrapper->>Wrapper: Error handling
        alt Temporary Error
            Wrapper->>Wrapper: Retry with backoff
            Wrapper->>API: Retry request
            API-->>Wrapper: Response
            Wrapper-->>Broker: Formatted response
            Broker-->>Gekko: Order result
        else Fatal Error
            Wrapper-->>Broker: Error
            Broker-->>Gekko: Error
        end
    end
```

Sources: [docs/extending/add_an_exchange.md:125-137]()

## Integration with Gekko System

When you add a new exchange, it becomes part of Gekko's plugin ecosystem. The pipeline system will load your exchange wrapper when a user configures Gekko to use your exchange.

```mermaid
graph TD
    subgraph "Gekko Core"
        Pipeline["Pipeline System"]
        GekkoStream["Gekko Stream"]
        PluginSystem["Plugin System"]
    end
    
    subgraph "Exchange Integration"
        ExchangeWrappers["Exchange Wrappers"]
        GekkoBroker["Gekko Broker"]
        YourExchange["Your New Exchange"]
    end
    
    subgraph "Plugins"
        TradingAdvisor["Trading Advisor"]
        PaperTrader["Paper Trader"]
        LiveTrader["Live Trader"]
    end
    
    Pipeline --> GekkoStream
    Pipeline --> PluginSystem
    PluginSystem --> TradingAdvisor
    PluginSystem --> PaperTrader
    PluginSystem --> LiveTrader
    
    LiveTrader --> GekkoBroker
    GekkoBroker --> ExchangeWrappers
    ExchangeWrappers --> YourExchange
```

Sources: [core/pipeline.js:22-55](), [docs/extending/add_an_exchange.md:1-11]()

## Testing Your Exchange Integration

To test your new exchange integration:

1. Implement all required methods
2. Add adequate error handling
3. Test with paper trading before going live
4. Verify order creation, status checking, and cancellation
5. Test trading with minimal amounts to ensure proper functionality

## Conclusion

Adding a new exchange to Gekko requires implementing a wrapper that adheres to a specific interface. By following this guide, you can extend Gekko's capabilities to work with additional cryptocurrency exchanges. Make sure your implementation handles errors properly and provides accurate information about its capabilities.

For related topics, see [Exchange Wrappers](#4.1) and [Trading System](#4.2).

---

# Page: Adding Strategies

# Adding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/commandline/plugins.md](docs/commandline/plugins.md)
- [docs/internals/architecture.md](docs/internals/architecture.md)
- [docs/introduction/about_gekko.md](docs/introduction/about_gekko.md)
- [docs/strategies/creating_a_strategy.md](docs/strategies/creating_a_strategy.md)
- [docs/strategies/introduction.md](docs/strategies/introduction.md)

</details>



This document provides a comprehensive guide for creating custom trading strategies in Gekko. Strategies are the core decision-making components that analyze market data and generate trading signals. For information about implementing existing strategies, see [Trading Strategies](#5) and [Trading Advisor](#5.1).

## Understanding Strategies in Gekko

Strategies in Gekko are JavaScript modules that analyze market data using technical indicators to generate trading advice. Each strategy is limited to a single market on a single exchange and operates on candle data (OHLC - Open, High, Low, Close, volume, and the average weighted price).

```mermaid
flowchart TD
    subgraph "Strategy Context"
        Candles["Candle Data\n(OHLC + Volume)"] --> Strategy["Custom Strategy"]
        Strategy --> |"advice()"| TradingDecision["Trading Decision\n(long/short)"]
        
        subgraph "Technical Analysis"
            Strategy --> Indicators["Technical Indicators"]
            Indicators --> Strategy
        end
    end
    
    subgraph "Gekko System"
        TradingAdvisor["Trading Advisor"] --> Strategy
        TradingDecision --> |"Signal"| Trader["Trader/Paper Trader"]
    end
```

Sources: docs/strategies/creating_a_strategy.md, docs/internals/architecture.md

## Strategy Lifecycle

Strategies in Gekko follow a specific lifecycle with several key methods that are called at different stages during execution:

```mermaid
sequenceDiagram
    participant TradingAdvisor
    participant Strategy
    participant Indicators

    TradingAdvisor->>Strategy: init()
    Strategy->>Indicators: register indicators
    
    loop For each candle
        TradingAdvisor->>Strategy: update(candle)
        Strategy->>Indicators: update indicators
        
        alt If warmup completed
            TradingAdvisor->>Strategy: log()
            TradingAdvisor->>Strategy: check(candle)
            Strategy-->>TradingAdvisor: advice (optional)
        end
    end
    
    alt Only in backtests
        TradingAdvisor->>Strategy: end()
    end
```

Sources: docs/strategies/creating_a_strategy.md:52-61

## Strategy Boilerplate Structure

Every strategy must follow this basic structure:

```javascript
// Strategy module boilerplate
var strat = {};

// Initialize the strategy
strat.init = function() {
  // Register indicators, set up state variables, define settings
  this.requiredHistory = 5; // optional: specify required candles before advice
};

// Update function - called on each new candle
strat.update = function(candle) {
  // Update internal state based on new candle data
};

// Log function - for debugging (only called when debug flag is on)
strat.log = function() {
  // Output debug information
};

// Check function - determine whether to generate trading advice
strat.check = function(candle) {
  // Analyze indicators and potentially call this.advice()
};

// End function - optional, called at the end of a backtest
strat.end = function() {
  // Clean up, calculate final metrics
};

module.exports = strat;
```

Sources: docs/strategies/creating_a_strategy.md:15-49

## Creating Your First Strategy

Let's walk through the process of creating a basic custom strategy:

1. **Create a new file** in the `strategies` folder of your Gekko installation
2. **Implement the strategy structure** based on the boilerplate
3. **Register indicators** that your strategy will use
4. **Implement decision logic** in the check function

### Core Strategy Methods

#### The init Method

The `init` method is called once when the strategy starts. Use it to:
- Register technical indicators your strategy will use
- Set up initial state variables
- Define the required history before the strategy can produce advice

```javascript
strat.init = function() {
  // Example: Register a Simple Moving Average indicator
  this.addIndicator('sma', 'SMA', { period: 14 });
  
  // Set required history
  this.requiredHistory = 14;
};
```

Sources: docs/strategies/creating_a_strategy.md:62-64

#### The update Method

The `update` method is called on each new candle, before the `check` method. Use it to:
- Update internal state based on new market data
- Perform calculations that don't need to happen during the decision phase

```javascript
strat.update = function(candle) {
  // Access the current candle data
  var currentPrice = candle.close;
  
  // Store state if needed
  this.lastPrice = currentPrice;
};
```

Sources: docs/strategies/creating_a_strategy.md:66-68

#### The check Method

The `check` method is called after `update` and is where you implement your trading logic:

```javascript
strat.check = function(candle) {
  // Get indicator values
  var smaValue = this.indicators.sma.result;
  
  // Decision logic
  if(candle.close > smaValue) {
    // Bullish signal - go long
    this.advice('long');
  } else if(candle.close < smaValue) {
    // Bearish signal - go short
    this.advice('short');
  }
};
```

Sources: docs/strategies/creating_a_strategy.md:74-76

## Using Indicators in Strategies

Gekko supports three types of indicators:

1. **Native indicators** - built into Gekko
2. **TA-lib indicators** - from the Technical Analysis library
3. **Tulip indicators** - from the Tulip Indicators library

### Registering Indicators

```javascript
// Native indicator
this.addIndicator('indicatorName', 'indicatorType', parameters);

// TA-lib indicator
this.addTalibIndicator('indicatorName', 'indicatorType', parameters);

// Tulip indicator
this.addTulipIndicator('indicatorName', 'indicatorType', parameters);
```

### Example: Using MACD Indicator

```javascript
// In init function
// Native MACD
this.addIndicator('myMACD', 'MACD', {
  short: 10,
  long: 20,
  signal: 9
});

// TA-lib MACD
this.addTalibIndicator('myTalibMACD', 'macd', {
  optInFastPeriod: 10,
  optInSlowPeriod: 21,
  optInSignalPeriod: 9
});

// Accessing in check function
var macdValue = this.indicators.myMACD.result;
var talibMacd = this.indicators.myTalibMACD.result;
```

Sources: docs/strategies/creating_a_strategy.md:115-156

## Strategy Configuration Parameters

You can make your strategies configurable by using strategy-specific parameters:

1. Create a configuration file in `config/strategies/[strategy-name].js`
2. Define custom parameters that users can adjust

```javascript
// In config/strategies/myStrategy.js
config.custom = {
  buyThreshold: 0.5,
  sellThreshold: -0.5,
  period: 14
};
```

Access these parameters in your strategy using `this.settings`:

```javascript
// In your strategy
strat.init = function() {
  this.buyThreshold = this.settings.buyThreshold;
  this.sellThreshold = this.settings.sellThreshold;
  this.period = this.settings.period;
  
  // Use settings when creating indicators
  this.addIndicator('rsi', 'RSI', { period: this.period });
};
```

Sources: docs/strategies/creating_a_strategy.md:160-172

## Generating Trading Advice

The `advice` method is used to signal trading decisions:

```javascript
// Go long (buy)
this.advice('long');

// Go short (sell)
this.advice('short');

// Advanced usage with trailing stop
this.advice({
  direction: 'long',
  trigger: {
    type: 'trailingStop',
    trailPercentage: 5
  }
});
```

Sources: docs/strategies/creating_a_strategy.md:80-92

## Strategy Integration with Gekko Architecture

The following diagram shows how strategies integrate into Gekko's broader architecture:

```mermaid
graph TD
    subgraph "Market Data Flow"
        Market["Market"] --> |"emit candles"| TradingAdvisor["Trading Advisor"]
        TradingAdvisor --> |"tick(candle)"| Strategy["Custom Strategy"]
        Strategy --> |"update indicators"| Indicators["Technical Indicators"]
        Strategy --> |"emit advice"| TradingAdvisor
    end
    
    subgraph "Trading Execution"
        TradingAdvisor --> |"processAdvice"| TradingExecutor["Paper Trader/Live Trader"]
        TradingExecutor --> |"create orders"| Exchange["Exchange API"]
    end
    
    subgraph "Strategy Components"
        Strategy --> |"uses"| StratImplementation["Strategy Implementation\n- init()\n- update(candle)\n- check(candle)\n- log()\n- end()"]
        StratImplementation --> |"registers"| Indicators
        StratImplementation --> |"accesses"| StratSettings["Strategy Settings\n(from config)"]
    end
```

Sources: docs/internals/architecture.md, docs/strategies/creating_a_strategy.md

## Using External Libraries

Your strategies can leverage external libraries like lodash and async:

```javascript
// At the top of your strategy file
var _ = require('lodash');
var async = require('async');

// Use in your strategy methods
strat.check = function(candle) {
  var prices = _.map(this.priceHistory, 'close');
  var average = _.mean(prices);
  
  // Decision logic
};
```

Sources: docs/strategies/creating_a_strategy.md:176-185

## Debugging Strategies

Gekko offers a logging utility to help debug your strategies:

```javascript
// At the top of your strategy file
var log = require('../core/log.js');

// In your strategy methods
strat.log = function() {
  log.debug('Current indicator value:', this.indicators.myIndicator.result);
  log.debug('Current price:', this.candle.close);
};
```

Sources: docs/strategies/creating_a_strategy.md:186-195

## Important Considerations

When creating strategies, keep these points in mind:

1. Strategies must be time-independent - never rely on system time as strategies run both in live markets and backtests
2. Set appropriate `requiredHistory` to ensure your indicators have enough data
3. Match your `historySize` in Gekko configuration with your strategy's `requiredHistory`
4. Configure strategies in `config.tradingAdvisor.strategy` to use your custom strategy
5. A candle's size is determined by `config.tradingAdvisor.candleSize` in minutes

Sources: docs/strategies/creating_a_strategy.md:104-109

## Candle Data Structure

Your strategy will receive candle objects with the following properties:

| Property | Description |
|----------|-------------|
| candle.close | The closing price of the candle |
| candle.high | The highest price of the candle |
| candle.low | The lowest price of the candle |
| candle.volume | The trading volume of that candle |
| candle.trades | Number of trades in that candle |
| candle.start | Moment.js object with candle start time |

Sources: docs/strategies/creating_a_strategy.md:94-103

By following this guide, you should be able to create and implement your own custom trading strategies in Gekko. Remember to thoroughly test your strategies using backtesting before deploying them in live trading environments.