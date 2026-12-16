<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/__init__.py](blankly/__init__.py)
- [blankly/exchanges/abc_exchange_websocket.py](blankly/exchanges/abc_exchange_websocket.py)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py](blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade.py](blankly/exchanges/interfaces/paper_trade/paper_trade.py)
- [blankly/exchanges/interfaces/websocket.py](blankly/exchanges/interfaces/websocket.py)
- [setup.py](setup.py)

</details>



Blankly Finance is a Python framework designed for algorithmic trading across stocks, cryptocurrencies, futures, and forex markets. It provides a unified API that abstracts exchange-specific details, allowing developers to build, backtest, paper trade, and deploy trading strategies using consistent code.

Sources: [README.md:37-45](), [setup.py:18-20]()

## System Architecture

The Blankly framework follows a modular architecture with clearly separated components:

```mermaid
graph TD
    A["User Trading Strategies"] --> B["Strategy Framework"]
    B --> C["Exchange Interface Layer"]
    C --> D["Live Exchanges"]
    C --> E["Paper Trading/Backtesting"]
    
    F["CLI Tools"] --> G["Deployment System"]
    G --> B
    
    B --> H["Data Management"]
    H --> I["Historical Data"]
    H --> J["Real-time Data Streams"]
    
    K["Utility Functions"] -.-> B
    K -.-> C
    K -.-> E
    K -.-> G
    
    subgraph "Core Components"
        B
        C
        E
        G
    end
```

**Diagram: High-level Blankly Architecture**

Sources: [README.md:37-45](), [blankly/__init__.py:18-56]()

## Core Components

### Exchange Interface Layer

The Exchange Interface Layer provides a unified API for interacting with different exchanges through a class hierarchy system that normalizes functionality:

```mermaid
classDiagram
    class ABCBaseExchangeInterface {
        <<abstract>>
        +get_exchange_type()
        +get_product_history()
        +history()
    }
    
    class ABCExchangeInterface {
        <<abstract>>
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
        +cancel_order()
    }
    
    class FuturesExchangeInterface {
        <<abstract>>
        +get_position()
        +set_leverage()
        +get_funding_rate()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    ABCExchangeInterface <|-- FuturesExchangeInterface
    
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    
    FuturesExchangeInterface <|-- BinanceFuturesInterface
    FuturesExchangeInterface <|-- FTXFuturesInterface
    
    ExchangeInterface <|-- PaperTradeInterface
    FuturesExchangeInterface <|-- FuturesPaperTradeInterface
```

**Diagram: Exchange Interface Class Hierarchy**

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:36-46](), [blankly/__init__.py:20-27](), [blankly/__init__.py:47-48]()

The abstract base classes (`ABCBaseExchangeInterface` and `ABCExchangeInterface`) define common methods that all exchange implementations must provide. This abstraction ensures consistent interaction regardless of the underlying exchange.

### Strategy and Backtesting System

The Strategy and Backtesting components enable defining trading logic and testing it on historical data:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController
    participant PaperTradeInterface
    participant ExchangeInterface
    
    User->>Strategy: "Define strategy (price events, order logic)"
    User->>Strategy: "strategy.backtest(to='1y')"
    Strategy->>BackTestController: "Initiate backtest"
    BackTestController->>BackTestController: "Add prices"
    BackTestController->>PaperTradeInterface: "Set up paper trading environment"
    
    loop "For each time step"
        BackTestController->>ExchangeInterface: "Get price at time"
        ExchangeInterface-->>BackTestController: "Price data"
        BackTestController->>Strategy: "Execute price events with current price"
        Strategy->>PaperTradeInterface: "Place orders (if strategy logic triggers)"
        PaperTradeInterface->>PaperTradeInterface: "Update simulated account state"
        BackTestController->>BackTestController: "value_account()"
    end
    
    BackTestController->>Strategy: "Return BacktestResult"
    Strategy->>User: "Display backtest results"
```

**Diagram: Backtesting Process Flow**

Sources: [blankly/__init__.py:29-31](), [README.md:69-102]()

### Paper Trading System

The Paper Trading system simulates trading without real capital, using actual market data:

```mermaid
graph TD
    A["PaperTradeInterface"] --> B["Real Exchange Interface"]
    A --> C["LocalAccount"]
    
    A --> D["Order Management"]
    D --> E["paper_trade_orders"]
    D --> F["canceled_orders"]
    D --> G["executed_orders"]
    
    A --> H["Evaluate Limits Thread"]
    H --> I["Check and Execute Limit Orders"]
    
    B --> J["Get real market prices"]
    J --> H
    
    C --> K["Update Account State"]
    I --> K
```

**Diagram: Paper Trading System**

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade.py:23-69](), [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py:7-25]()

The `PaperTradeInterface` wraps a real exchange interface to simulate trading. It maintains a local account state and manages order execution based on real market data.

### Websocket Management for Real-time Data

```mermaid
graph TD
    A["WebsocketManager"] --> B["TickerManager"]
    A --> C["OrderbookManager"]
    A --> D["GeneralManager"]
    
    B --> E["Exchange Websockets"]
    C --> E
    D --> E
    
    E --> F["Coinbase Pro Websocket"]
    E --> G["Binance Websocket"]
    E --> H["Kucoin Websocket"]
    E --> I["FTX Websocket"]
    E --> J["Okx Websocket"]
    E --> K["Alpaca Websocket"]
    
    L["User Callbacks"] --> B
    L --> C
    L --> D
```

**Diagram: Websocket Management System**

Sources: [blankly/__init__.py:35-37](), [blankly/exchanges/interfaces/websocket.py:29-163](), [blankly/exchanges/abc_exchange_websocket.py:22-60]()

The websocket system manages real-time data streams from exchanges, providing standardized access to price tickers, order books, and other market data. Each manager class connects to exchange-specific websocket implementations and processes the incoming data streams.

### CLI and Deployment System

```mermaid
graph TD
    A["User"] --> B["blankly CLI"]
    B --> C["blankly init"]
    B --> D["blankly login"]
    B --> E["blankly deploy"]
    B --> F["blankly backtest"]
    
    C --> G["Generate project template"]
    G --> H["bot.py"]
    G --> I["keys.json"]
    G --> J["settings.json"]
    G --> K["backtest.json"]
    G --> L["blankly.json"]
    
    E --> M["Deployment API"]
    M --> N["Blankly Platform"]
    
    F --> O["Local Backtest Engine"]
    O --> P["BacktestResult"]
```

**Diagram: CLI and Deployment Workflow**

Sources: [setup.py:25-27](), [README.md:126-142]()

The CLI provides commands for initializing projects, deploying models, and running backtests. The `blankly init` command generates a project template with necessary configuration files.

## Supported Exchanges

Blankly supports multiple exchanges across different asset classes:

| Exchange            | Live Trading | Websockets | Paper Trading | Backtesting |
|---------------------|--------------|------------|---------------|-------------|
| Coinbase Pro        | ✓            | ✓          | ✓             | ✓           |
| Binance             | ✓            | ✓          | ✓             | ✓           |
| Alpaca              | ✓            | ✓          | ✓             | ✓           |
| OANDA               | ✓            |            | ✓             | ✓           |
| FTX                 | ✓            | ✓          | ✓             | ✓           |
| KuCoin              | ✓            | ✓          | ✓             | ✓           |
| Binance Futures     | ✓            | ✓          | ✓             | ✓           |
| FTX Futures         | ✓            | ✓          | ✓             | ✓           |
| Okx                 | ✓            | ✓          | ✓             | ✓           |
| Keyless Backtesting |              |            |               | ✓           |

Sources: [README.md:171-195](), [blankly/__init__.py:20-28](), [blankly/__init__.py:47-48]()

## Key Features

1. **Unified Exchange API**: The same code works across different exchanges
2. **Backtesting**: Test strategies on historical data with accurate simulation
3. **Paper Trading**: Simulate trading in real-time without using real capital
4. **Live Trading**: Deploy strategies to trade with real assets
5. **Event-driven Architecture**: Respond to price events, order fills, and custom events
6. **Alternative Data Support**: Backtest with custom events and data sources
7. **Deployment Pipeline**: Seamless transition from development to production

Sources: [README.md:37-45](), [README.md:53-67](), [README.md:69-102]()

## Getting Started

To use Blankly Finance, install the package and initialize a project:

```bash
pip install blankly
blankly init
```

This creates the necessary configuration files:
- `keys.json`: API keys for exchanges
- `settings.json`: Configuration settings
- `backtest.json`: Backtesting parameters
- `blankly.json`: Project metadata
- `bot.py`: Example strategy script

After configuration, you can develop trading strategies using the Strategy, Model, or Screener frameworks.

Sources: [README.md:126-142](), [setup.py:32-44]()

## Related Pages

For more detailed information on specific components, refer to:
- [Installation and Setup](#1.1) for detailed setup instructions
- [Exchange Interfaces](#2) for information about exchange integration
- [Strategy Development](#3) for building trading strategies
- [Backtesting System](#4) for testing strategies on historical data
- [Deployment](#5) for deploying strategies to production

---

