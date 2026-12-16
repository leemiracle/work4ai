# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/deployment/exchange_data.py](blankly/deployment/exchange_data.py)
- [blankly/deployment/keys.py](blankly/deployment/keys.py)
- [blankly/deployment/login.py](blankly/deployment/login.py)
- [blankly/deployment/new_cli.py](blankly/deployment/new_cli.py)
- [blankly/deployment/ui.py](blankly/deployment/ui.py)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [setup.py](setup.py)

</details>



This document provides a step-by-step guide for installing the Blankly Finance framework and setting up your first algorithmic trading project. It covers installation requirements, project initialization, and configuration of exchange API keys. For understanding the core concepts of the framework after installation, see [Key Concepts](#1.2).

## Prerequisites

Before installing Blankly, ensure you have:

- Python 3.7, 3.8, 3.9, 3.10, 3.11, or 3.12 installed
- pip (Python package installer)
- Git (optional, used for starter templates)

Blankly officially supports these Python versions as specified in the package classifiers.

Sources: [setup.py:47-56](), [.github/workflows/test.yml:16-17]()

## Installation

Blankly is available on PyPI and can be installed using pip:

```bash
pip install blankly
```

This command installs the Blankly package and all its dependencies, which include:

- questionary (for interactive CLI)
- yaspin (for spinner animations in CLI)
- alpaca-trade-api (for Alpaca integration)
- bokeh (for visualization)
- dateparser (for date parsing)
- newnewtulipy (for technical indicators)
- numpy and pandas (for data manipulation)
- python-binance (for Binance integration)
- requests and websocket-client (for API communication)

Sources: [setup.py:32-44](), [README.md:130-134]()

## Project Setup

### Initializing a Project

After installing Blankly, initialize a new project using the CLI:

```bash
blankly init
```

This command creates a new project with the necessary configuration files in your current directory. If the directory is not empty, the CLI will ask for confirmation before proceeding.

Sources: [blankly/deployment/new_cli.py:180-243](), [README.md:137-140]()

### Project Directory Structure

The initialization process creates the following files in your directory:

```
project/
   |-bot.py             # Main script with example trading logic
   |-keys.json          # Configuration for exchange API keys
   |-settings.json      # General settings for exchanges
   |-backtest.json      # Backtesting configuration
   |-blankly.json       # Deployment settings
   |-requirements.txt   # Project dependencies
```

Sources: [README.md:152-158](), [blankly/deployment/new_cli.py:224-232]()

### Configuration Process Flow

The following diagram illustrates the project initialization process:

```mermaid
sequenceDiagram
    participant User
    participant BlanklyInit as "blankly init"
    participant FileSystem as "File System"
    
    User->>BlanklyInit: Execute command
    BlanklyInit->>BlanklyInit: Check if directory is empty
    BlanklyInit->>User: Prompt for exchange selection
    User->>BlanklyInit: Select exchange
    BlanklyInit->>User: Prompt for model type
    User->>BlanklyInit: Select model type
    BlanklyInit->>User: Prompt for template
    User->>BlanklyInit: Select template
    
    alt User wants to add API keys
        BlanklyInit->>User: Prompt for exchange API keys
        User->>BlanklyInit: Provide API key information
        BlanklyInit->>BlanklyInit: Validate API keys
    end
    
    BlanklyInit->>FileSystem: Generate bot.py
    BlanklyInit->>FileSystem: Generate backtest.json
    BlanklyInit->>FileSystem: Generate requirements.txt
    BlanklyInit->>FileSystem: Generate keys.json
    BlanklyInit->>FileSystem: Generate blankly.json
    BlanklyInit->>FileSystem: Generate settings.json
    
    BlanklyInit->>User: Display success message
```

Sources: [blankly/deployment/new_cli.py:180-243]()

## Configuration Files

### keys.json

This file stores your exchange API keys. Each exchange has its own section with portfolios containing API credentials:

```json
{
  "coinbase_pro": {
    "example-portfolio": {
      "API_KEY": "your_api_key",
      "API_SECRET": "your_api_secret",
      "API_PASS": "your_api_passphrase",
      "sandbox": false
    }
  },
  "binance": {
    "example-portfolio": {
      "API_KEY": "your_api_key",
      "API_SECRET": "your_api_secret",
      "sandbox": false
    }
  }
}
```

The structure varies slightly depending on the exchange, as different exchanges require different credentials.

Sources: [blankly/deployment/new_cli.py:293-306](), [blankly/deployment/keys.py:33-68]()

### settings.json

Contains general settings for exchanges, such as TLD configurations for Binance and FTX:

```json
{
  "settings": {
    "binance": {
      "binance_tld": "com"
    },
    "ftx": {
      "ftx_tld": "com"
    },
    "ftx_futures": {
      "ftx_tld": "com"
    }
  }
}
```

Sources: [blankly/deployment/new_cli.py:284-290]()

### backtest.json

Configures backtesting parameters including the currency used for account valuation:

```json
{
  "settings": {
    "quote_account_value_in": "USD"
  }
}
```

Sources: [blankly/deployment/new_cli.py:327-332]()

### blankly.json

Contains deployment settings and model information:

```json
{
  "main_script": "bot.py",
  "type": "strategy",
  "python_version": "3.10"
}
```

Sources: [blankly/deployment/new_cli.py:309-325]()

## Exchange API Key Management

### Supported Exchanges

Blankly supports multiple exchanges for trading different asset types:

| Exchange      | Asset Types                 | Required Credentials                           |
|---------------|-----------------------------|-------------------------------------------------|
| Coinbase Pro  | Cryptocurrencies            | API Key, API Secret, API Pass                   |
| Binance       | Cryptocurrencies, Futures   | API Key, API Secret                             |
| Alpaca        | Stocks                      | API Key, API Secret                             |
| OANDA         | Forex                       | Account ID, Personal Access Token               |
| FTX           | Cryptocurrencies, Futures   | API Key, API Secret                             |
| Kucoin        | Cryptocurrencies            | API Key, API Secret, API Pass                   |
| Okx           | Cryptocurrencies            | API Key, API Secret, API Pass                   |

Sources: [blankly/deployment/exchange_data.py:63-93](), [README.md:173-187]()

### Adding API Keys

There are two ways to add API keys:

1. **During Initialization**: When running `blankly init`, you can add keys interactively.

2. **Using the Key Management Command**:
   ```bash
   blankly key add
   ```
   This interactive command guides you through adding keys for a specific exchange.

The CLI verifies keys to ensure they're valid before saving.

Sources: [blankly/deployment/new_cli.py:452-454](), [blankly/deployment/keys.py:46-68]()

### API Key Validation Flow

```mermaid
flowchart TD
    A["User Provides API Key"] --> B["add_key() Function"]
    B --> C["Check Key with Exchange API"]
    
    C -->|"Success"| D["Save Key to keys.json"]
    C -->|"Failure"| E["Prompt: Save Anyway?"]
    
    E -->|"Yes"| D
    E -->|"No"| F["Key Not Saved"]
    
    subgraph "Validation Process"
        C
        G["Exchange-specific Test Functions"]
        C --> G
        G -->|"Returns"| C
    end
```

Sources: [blankly/deployment/keys.py:46-79]()

## Exchange Interface System

Blankly uses a unified interface system that abstracts away the differences between exchanges. This allows you to write code that works across multiple exchanges with minimal changes.

```mermaid
classDiagram
    class ABCBaseExchangeInterface {
        <<abstract>>
        +get_exchange_type()
        +get_product_history()
        +history()
        +calculate_epochs()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        +market_order()
        +limit_order()
    }
    
    ABCBaseExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface
    ExchangeInterface <|-- KucoinInterface
    
    class Exchange {
        +interface
        +get_interface()
        +get_type()
    }
    
    Exchange o-- ExchangeInterface : contains
```

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:36-167]()

## Usage Example

After setting up your project, you can start writing trading strategies. Here's a simple example from the template:

```python
from blankly import Alpaca  # Or another exchange class

# Initialize your exchange
exchange = Alpaca()

# Create a market order
exchange.interface.market_order('AAPL', 'buy', 1)

# Get historical data
historical_data = exchange.interface.history('AAPL', to='1y', resolution='1d')
```

For more advanced usage, see [Strategy Development](#3) and [Example Strategies](#3.3).

Sources: [README.md:56-67](), [README.md:197-201]()

## Next Steps

After completing the installation and setup:

1. Explore the Strategy Framework (see [Strategy Development](#3))
2. Try backtesting your strategy (see [Backtesting System](#4))
3. Learn about deploying your strategies (see [Deployment](#5))

Sources: [README.md:126-149]()

---

# Page: Key Concepts

# Key Concepts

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
- [blankly/utils/scheduler.py](blankly/utils/scheduler.py)
- [setup.py](setup.py)

</details>



This page explains the fundamental concepts and terminology used in the Blankly Finance framework. It covers the core components that enable algorithmic trading across different asset classes and exchanges. For a practical guide on setting up your first project, see [Installation and Setup](#1.1), and for a deeper architectural overview, refer to [Architecture](#1.3).

## Core Framework Concepts

Blankly is built around several key concepts that work together to provide a comprehensive algorithmic trading framework:

```mermaid
graph TD
    U["User Code"] --> S["Strategy Framework"]
    S --> EI["Exchange Interface Layer"]
    EI --> LE["Live Exchanges"]
    EI --> PT["Paper Trading/Backtesting"]
    
    S --> WM["Websocket Managers"]
    WM --> RD["Real-time Data"]
    
    S --> SC["Scheduler"]
    SC --> TM["Time Management"]
    
    D["Deployment System"] --> S
    D --> CLI["CLI Tools"]
```

Sources: [README.md:37-45](), [blankly/__init__.py:18-50]()

### Exchange Interface System

The Exchange Interface system provides a unified API for interacting with different exchanges. This abstraction allows you to write code once and run it across multiple exchanges without modification.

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
    
    ExchangeInterface <|-- PaperTradeInterface
    FuturesExchangeInterface <|-- FuturesPaperTradeInterface
```

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:36-167](), [blankly/exchanges/interfaces/paper_trade/paper_trade.py:23-70](), [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py:7-26]()

Key features of the exchange interface system:

- **Abstract Base Interfaces**: Define a consistent API that all exchange implementations must follow
- **Interface Homogeneity**: Ensures consistent behavior across different exchanges
- **Support for Multiple Asset Classes**: Handles stocks, crypto, futures, and forex through the same interface paradigm

Example of the unified API in action:

```python
# Same method signature works across different exchanges
stocks.interface.market_order('AAPL', 'buy', 1)
crypto.interface.market_order('BTC-USD', 'buy', 1)
futures.interface.market_order('BTC-USDT', 'buy', 1)
```

### Strategy Framework

The Strategy Framework is the core component for defining trading strategies in Blankly. It uses an event-driven architecture where events such as price updates trigger user-defined callbacks.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Strategy as "Strategy Class"
    participant Interface as "Exchange Interface"
    participant Data as "Price/Market Data"
    
    User->>Strategy: Define strategy
    User->>Strategy: Add price event(symbol, callback)
    User->>Strategy: backtest() or start()
    
    alt Live Trading
        Strategy->>Interface: Connect to exchange
        Interface->>Data: Subscribe to real-time data
        loop For each price update
            Data-->>Interface: New price data
            Interface-->>Strategy: Price update event
            Strategy->>User: Execute callback
            User->>Interface: Place orders (if needed)
        end
    else Backtesting
        Strategy->>Data: Request historical data
        Data-->>Strategy: Historical price data
        loop For each historical point
            Strategy->>User: Execute callback with historical data
            User->>Interface: Simulate orders
            Interface->>Interface: Update simulated account
        end
        Strategy-->>User: Return backtest results
    end
```

Sources: [README.md:77-101](), [blankly/__init__.py:29-32]()

Key concepts in the Strategy Framework:

- **Event-driven Architecture**: Strategies respond to events like price updates
- **Price Events**: Register callbacks that execute when prices change
- **Seamless Switching**: The same strategy code can be used for backtesting or live trading by changing a single line

### Backtesting and Paper Trading

Blankly provides robust capabilities for testing strategies without risking real capital:

- **Backtesting**: Test strategies on historical data to evaluate performance
- **Paper Trading**: Simulate trading with real-time data but without real capital

```mermaid
graph TD
    S["Strategy"] --> BC["Backtesting Controller"]
    S --> PT["Paper Trading"]
    
    BC --> HD["Historical Data"]
    BC --> SA["Simulated Account"]
    
    PT --> RD["Real-time Data"]
    PT --> SA
    
    PT --> RT["Real Exchange Interface"]
    RT --> MP["Market Prices"]
    
    subgraph "Paper Trade Interface"
        PT
        SA
        LO["Limit Order Thread"]
    end
    
    LO --> MP
    LO --> SA
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade.py:23-70](), [README.md:69-101]()

Key features:

- **Accurate Simulation**: Paper trading uses real market data to simulate order execution
- **Limit Order Execution**: Simulates limit orders that execute when price conditions are met
- **Custom Event Testing**: Test strategies against custom events like news or tweets

### Websocket Management

The Websocket system manages real-time data streams from exchanges:

```mermaid
graph TD
    WM["WebsocketManager"] --> TM["TickerManager"]
    WM --> OM["OrderbookManager"]
    WM --> GM["GeneralManager"]
    
    TM --> EWS["Exchange Websockets"]
    OM --> EWS
    GM --> EWS
    
    EWS --> CB["Coinbase Pro WS"]
    EWS --> BI["Binance WS"]
    EWS --> KC["Kucoin WS"]
    EWS --> FT["FTX WS"]
    EWS --> AL["Alpaca WS"]
    
    UC["User Callbacks"] --> TM
    UC --> OM
    UC --> GM
```

Sources: [blankly/exchanges/interfaces/websocket.py:29-163](), [blankly/exchanges/abc_exchange_websocket.py:22-60](), [blankly/__init__.py:35-37]()

Key features:

- **Unified Interface**: Consistent API across different exchange websockets
- **Buffered Data**: Maintains a fixed-length buffer of recent data
- **Callback Registration**: Allows registering callbacks that execute on new data

### Scheduler and Time Management

The Scheduler provides functionality for running functions at set intervals, which is essential for periodic strategy updates or data collection:

```mermaid
graph TD
    SC["Scheduler"] --> FN["Function Execution"]
    SC --> TI["Time Intervals"]
    SC --> SY["Synchronization"]
    
    TI --> S["Seconds"]
    TI --> M["Minutes"]
    TI --> H["Hours"]
    TI --> D["Days"]
    
    SY --> UT["UTC Alignment"]
    SY --> BT["Bar Time"]
```

Sources: [blankly/utils/scheduler.py:29-141]()

Key features:

- **Interval Specification**: Supports both numeric (seconds) and string ('1h', '5m', '1d') intervals
- **Time Synchronization**: Can align execution with UTC time intervals
- **Thread Management**: Safely creates and manages background threads

## Asset Class Support

Blankly supports multiple asset classes through a unified interface:

| Asset Class | Supported Exchanges | Key Features |
|-------------|---------------------|--------------|
| Stocks      | Alpaca              | Market/limit orders, account management |
| Crypto      | Coinbase Pro, Binance, Kucoin, FTX, Okx | Websockets, order book data |
| Futures     | Binance Futures, FTX Futures | Leverage, funding rates, position management |
| Forex       | OANDA               | Currency pair trading |

Sources: [README.md:172-195]()

## Deployment and CLI Tools

Blankly provides tools for deploying and managing trading strategies:

```mermaid
graph TD
    BC["Blankly CLI"] --> IN["blankly init"]
    BC --> LG["blankly login"]
    BC --> DP["blankly deploy"]
    BC --> BT["blankly backtest"]
    
    IN --> PT["Project Template"]
    PT --> BPY["bot.py"]
    PT --> KJS["keys.json"]
    PT --> SJS["settings.json"]
    
    DP --> BP["Blankly Platform"]
    BT --> BR["Backtest Results"]
```

Sources: [setup.py:26-27](), [README.md:127-149]()

Key CLI commands:

- **blankly init**: Initialize a new project with necessary configuration files
- **blankly deploy**: Deploy a strategy to the Blankly platform
- **blankly backtest**: Run backtests locally

## Switching Between Modes

One of Blankly's key features is the ability to seamlessly switch between backtesting, paper trading, and live trading:

```python
# For backtesting
strategy.backtest(to='1y')

# For live trading
strategy.start()
```

This design allows for rapid iteration during development and smooth transition to production.

Sources: [README.md:113-124]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/__init__.py](blankly/__init__.py)
- [blankly/exchanges/abc_exchange_websocket.py](blankly/exchanges/abc_exchange_websocket.py)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [blankly/exchanges/interfaces/okx/__init__.py](blankly/exchanges/interfaces/okx/__init__.py)
- [blankly/exchanges/interfaces/okx/okx.py](blankly/exchanges/interfaces/okx/okx.py)
- [blankly/exchanges/interfaces/okx/okx_api.py](blankly/exchanges/interfaces/okx/okx_api.py)
- [blankly/exchanges/interfaces/okx/okx_interface.py](blankly/exchanges/interfaces/okx/okx_interface.py)
- [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py](blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade.py](blankly/exchanges/interfaces/paper_trade/paper_trade.py)
- [blankly/exchanges/interfaces/websocket.py](blankly/exchanges/interfaces/websocket.py)
- [setup.py](setup.py)
- [tests/exchanges/test_interface_homogeneity.py](tests/exchanges/test_interface_homogeneity.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This document provides an overview of the Blankly Finance system architecture, explaining how the various components interact to enable algorithmic trading across multiple exchanges and asset classes. For information about installation and setup, see [Installation and Setup](#1.1). For details on individual exchange interfaces, see [Exchange Interfaces](#2).

## Overview

The Blankly Finance framework is designed with modularity and extensibility in mind, providing a unified interface for developing, testing, and deploying trading algorithms across multiple exchanges and asset classes (stocks, crypto, futures, and forex). The architecture follows key design principles:

1. **Exchange agnosticism** - Common interface for interacting with different exchanges
2. **Interface homogeneity** - Consistent behavior and responses across exchanges
3. **Separation of concerns** - Distinct components for strategy development, exchange communication, and backtesting
4. **Code reusability** - Inheritance hierarchies for maximizing code reuse

### Core System Components

```mermaid
graph TD
    A["User Code/Trading Strategies"] --> B["Strategy Framework"]
    B --> C["Exchange Interface Layer"]
    C --> D["Live Exchanges"]
    C --> E["Paper Trading/Backtesting"]
    
    F["CLI Tools"] --> G["Deployment System"]
    G --> B
    
    B --> H["Data Management"]
    H --> I["Price Data/History"]
    H --> J["Real-time Data Streams"]
    
    K["Utility Functions"] -.-> B
    K -.-> C
    K -.-> E
    K -.-> G
    
    subgraph "Key Components"
        B
        C
        E
        G
    end
```

Sources: [blankly/__init__.py](), [setup.py:13-57](), [README.md:37-41]()

## Exchange Interface Layer

The Exchange Interface Layer is the foundation of Blankly's architecture, providing a consistent API for interacting with different exchanges. This layer abstracts away the exchange-specific details, allowing trading strategies to operate identically across different platforms.

### Interface Hierarchy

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
    
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface
    
    FuturesExchangeInterface <|-- BinanceFuturesInterface
    FuturesExchangeInterface <|-- FTXFuturesInterface
    
    ExchangeInterface <|-- PaperTradeInterface
    FuturesExchangeInterface <|-- FuturesPaperTradeInterface
```

The interface hierarchy follows a well-structured inheritance pattern:

1. **ABCBaseExchangeInterface** - The base abstract class defining fundamental methods like `get_exchange_type()` and `history()`
2. **ABCExchangeInterface** - Extends the base interface with core trading functionality like `market_order()` and `limit_order()`
3. **FuturesExchangeInterface** - Specialized interface for futures trading with methods like `set_leverage()` and `get_funding_rate()`
4. **ExchangeInterface** - Concrete implementation that exchange-specific interfaces inherit from
5. **Exchange-specific interfaces** - Implementations for each supported exchange (Coinbase Pro, Binance, Alpaca, etc.)

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:34-167](), [blankly/exchanges/interfaces/abc_exchange_interface.py](), [tests/exchanges/test_interface_homogeneity.py:18-34]()

### Interface Homogeneity

A critical aspect of Blankly's architecture is maintaining consistent behavior across all exchange interfaces. This is enforced through the abstract base classes and extensive testing to ensure that all exchanges:

1. Return data in the same format with identical structure
2. Provide the same methods with identical signatures
3. Handle errors in a consistent manner

This homogeneity allows strategies to work across exchanges without modification, enabling code portability and reuse.

```mermaid
graph TD
    A["User Code"] --> B["Exchange Interface Layer"]
    B --> C["CoinbasePro Interface"]
    B --> D["Binance Interface"]
    B --> E["Alpaca Interface"]
    B --> F["Other Exchange Interfaces"]
    
    C --> G["Coinbase Pro API"]
    D --> H["Binance API"]
    E --> I["Alpaca API"]
    F --> J["Other Exchange APIs"]
    
    subgraph "Standardized Responses"
        K["Orders"]
        L["Account Data"]
        M["Market Data"]
    end
    
    G --> K
    H --> K
    I --> K
    J --> K
    
    G --> L
    H --> L
    I --> L
    J --> L
    
    G --> M
    H --> M
    I --> M
    J --> M
```

Sources: [tests/exchanges/test_interface_homogeneity.py:36-796](), [blankly/exchanges/interfaces/okx/okx_interface.py:13-430]()

## Strategy Framework

The Strategy Framework provides a structured way to develop trading algorithms. It handles strategy lifecycle management, event processing, and manages the interaction between trading logic and exchange interfaces.

### Strategy and Backtesting Flow

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController
    participant PaperTradeInterface
    participant ExchangeInterface
    
    User->>Strategy: Define strategy (price events, order logic)
    User->>Strategy: strategy.backtest(to='1y')
    Strategy->>BackTestController: Initiate backtest
    BackTestController->>BackTestController: Add prices
    BackTestController->>PaperTradeInterface: Set up paper trading environment
    
    loop For each time step
        BackTestController->>ExchangeInterface: Get price at time
        ExchangeInterface-->>BackTestController: Price data
        BackTestController->>Strategy: Execute price events with current price
        Strategy->>PaperTradeInterface: Place orders (if strategy logic triggers)
        PaperTradeInterface->>PaperTradeInterface: Update simulated account state
        BackTestController->>BackTestController: value_account()
    end
    
    BackTestController->>Strategy: Return BacktestResult
    Strategy->>User: Display backtest results
```

The Strategy Framework supports an event-driven architecture where strategies can react to:
- Price updates
- Time-based events (scheduling)
- Custom events (like news or social media data)

A key feature of the framework is that the same strategy code can be used for both backtesting and live trading, with only a single line change:

```python
# For backtesting
strategy.backtest(to='1y')

# For live trading
strategy.start()
```

Sources: [README.md:93-125](), [blankly/__init__.py:29-34]()

## Paper Trading and Backtesting

The Paper Trading and Backtesting systems allow for testing strategies without risking real capital. These systems simulate exchange behavior and account management.

### Paper Trading System

```mermaid
graph TD
    A["PaperTradeInterface"] --> B["LocalAccount"]
    A --> C["Real Exchange Interface"]
    
    A --> D["Order Management"]
    D --> E["paper_trade_orders"]
    D --> F["canceled_orders"]
    D --> G["executed_orders"]
    
    A --> H["Evaluate Limits Thread"]
    H --> I["Check and Execute Limit Orders"]
    
    C --> J["Get real market prices"]
    J --> H
    
    B --> K["Update Account State"]
    I --> K
```

The Paper Trading system:
1. Wraps a real exchange interface
2. Simulates order execution and account management
3. Uses real market prices from the wrapped exchange
4. Maintains a virtual account balance and order book

For backtesting, this system is integrated with historical data to simulate trading on past market conditions.

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade.py:23-69](), [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py:7-25]()

## Data Stream Management

Real-time data is crucial for trading strategies. Blankly provides a comprehensive system for managing data streams from various exchanges.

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

The websocket system:
1. Manages connections to exchange websockets
2. Normalizes streaming data across exchanges
3. Provides callbacks for user code to react to real-time data
4. Maintains buffers of recent data

Sources: [blankly/exchanges/interfaces/websocket.py:18-164](), [blankly/exchanges/abc_exchange_websocket.py:18-61](), [blankly/__init__.py:35-37]()

## Deployment System

The Deployment System enables moving from development to production with a streamlined workflow.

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

The Deployment System consists of:
1. A CLI for managing projects and deployments
2. Project templating for quick setup
3. Configuration management for exchanges and strategies
4. Integration with the Blankly Platform for hosted trading

Sources: [setup.py:26-27](), [.github/workflows/test.yml:1-37]()

## Integration of Components

Blankly's architecture is designed for seamless integration between components, allowing for a smooth workflow from development to production.

```mermaid
graph TD
    A["User Code"] --> |"1. Define Strategy"| B["Strategy Object"]
    B --> |"2. Attach to Exchange"| C["Exchange Interface"]
    
    subgraph "Development Phase"
        B --> |"3a. Backtest"| D["Backtesting Engine"]
        D --> |"4a. Simulate Orders"| E["Paper Trade Interface"]
        E --> |"5a. Get Historical Data"| C
        D --> |"6a. Analyze Results"| F["Backtest Results"]
    end
    
    subgraph "Production Phase"
        B --> |"3b. Deploy"| G["Deployment System"]
        G --> |"4b. Monitor"| H["Live Trading"]
        H --> |"5b. Execute Orders"| C
        C --> |"6b. Connect to"| I["Real Exchanges"]
    end
```

This integrated architecture enables:
1. Seamless transition from backtesting to live trading
2. Consistent behavior across different exchanges
3. Code reusability across different trading strategies
4. Simplified deployment and monitoring

Sources: [README.md:52-125](), [blankly/__init__.py:18-65]()

## Supported Exchanges

Blankly's architecture supports a variety of exchanges, each implemented through the exchange interface hierarchy:

| Exchange | Live Trading | Websockets | Paper Trading | Backtesting |
|----------|--------------|------------|--------------|-------------|
| Coinbase Pro | ✓ | ✓ | ✓ | ✓ |
| Binance | ✓ | ✓ | ✓ | ✓ |
| Alpaca | ✓ | ✓ | ✓ | ✓ |
| OANDA | ✓ |  | ✓ | ✓ |
| FTX | ✓ | ✓ | ✓ | ✓ |
| KuCoin | ✓ | ✓ | ✓ | ✓ |
| Binance Futures | ✓ | ✓ | ✓ | ✓ |
| FTX Futures | ⚠️ | ⚠️ | ✓ | ✓ |
| Okx | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:171-196](), [blankly/__init__.py:20-26](), [blankly/exchanges/interfaces/okx/okx.py:7-60]()

## Summary

The Blankly Finance architecture is built around core principles of modularity, extensibility, and exchange agnosticism. Its layered design with clear separation of concerns allows for:

1. Easy development of trading strategies that work across multiple exchanges
2. Comprehensive testing through backtesting and paper trading
3. Streamlined deployment from development to production
4. Consistent behavior across different exchanges and asset classes

This architecture enables traders and developers to focus on their trading logic rather than the complexities of exchange interactions and deployment.

---

# Page: Exchange Interfaces

# Exchange Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/okx/__init__.py](blankly/exchanges/interfaces/okx/__init__.py)
- [blankly/exchanges/interfaces/okx/okx.py](blankly/exchanges/interfaces/okx/okx.py)
- [blankly/exchanges/interfaces/okx/okx_api.py](blankly/exchanges/interfaces/okx/okx_api.py)
- [blankly/exchanges/interfaces/okx/okx_interface.py](blankly/exchanges/interfaces/okx/okx_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [setup.py](setup.py)
- [tests/exchanges/test_interface_homogeneity.py](tests/exchanges/test_interface_homogeneity.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Overview

Exchange Interfaces in Blankly Finance provide a uniform API layer for interacting with different cryptocurrency, stock, and forex exchanges. They serve as a critical abstraction layer that allows trading strategies to be written once and executed across multiple exchanges without modification. This page explains the architecture, design principles, and implementation details of the Exchange Interface system.

For information on specific strategies built on top of these interfaces, see [Strategy Development](#3).

## Purpose and Scope

The Exchange Interface system fulfills several key purposes:

1. **Abstraction**: Provides a consistent interface over different exchange APIs
2. **Normalization**: Transforms exchange-specific data formats into standardized formats
3. **Error Handling**: Gracefully handles exchange-specific errors and rate limits
4. **Type Safety**: Ensures consistent return types and data structures
5. **Extensibility**: Allows easy addition of new exchanges through the interface hierarchy

Sources: [blankly/exchanges/interfaces/exchange_interface.py:1-40](), [blankly/exchanges/interfaces/abc_exchange_interface.py:1-33]()

## Interface Architecture

The Exchange Interface system uses an inheritance hierarchy to provide consistent behavior across different exchanges while allowing for exchange-specific implementations.

### Class Hierarchy

```mermaid
classDiagram
    class ABCBaseExchangeInterface {
        <<abstract>>
        +get_exchange_type()
        +get_product_history()
        +history()
        +calculate_epochs()
        +cast_type()
    }
    
    class ABCExchangeInterface {
        <<abstract>>
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
        +take_profit_order()
        +stop_loss_order()
        +cancel_order()
        +get_open_orders()
        +get_order()
        +get_fees()
        +get_order_filter()
        +get_price()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        +account (property)
        +orders (property)
        +cash (property)
        +choose_order_specificity()
        +evaluate_multiples()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface
```

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:1-168](), [blankly/exchanges/interfaces/abc_exchange_interface.py:1-240](), [blankly/exchanges/interfaces/exchange_interface.py:1-268]()

### Abstract Base Interface

The `ABCBaseExchangeInterface` is the root abstract class that defines the most fundamental methods required by all exchange interfaces:

- `get_exchange_type()`: Returns a string identifier for the exchange (e.g., "coinbase_pro", "binance")
- `get_product_history()`: Retrieves historical price data for a specific product
- `history()`: A higher-level method that wraps `get_product_history` with additional functionality

This base interface is primarily concerned with retrieving and formatting market data, which is essential for both live trading and backtesting.

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:36-167]()

### Exchange Interface Abstract Class

The `ABCExchangeInterface` extends the base interface with methods for trading and account management:

- Account methods: `get_account()`, `get_fees()`
- Market data methods: `get_products()`, `get_price()`
- Order methods: `market_order()`, `limit_order()`, `cancel_order()`, etc.

This abstract class defines the contract that all concrete exchange implementations must fulfill, ensuring consistent behavior across different exchanges.

Sources: [blankly/exchanges/interfaces/abc_exchange_interface.py:31-240]()

### Concrete Exchange Interface

The `ExchangeInterface` provides common implementation details used across all exchange-specific interfaces:

- Authentication and API key management
- Error handling and response normalization
- Order validation and formatting
- Position tracking and management

Exchange-specific implementations (e.g., `AlpacaInterface`, `BinanceInterface`) inherit from this class and override methods as needed to handle exchange-specific behaviors.

Sources: [blankly/exchanges/interfaces/exchange_interface.py:27-268]()

## Data Flow

The following diagram illustrates how data flows through the Exchange Interface system when a user interacts with an exchange:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant ExchangeInterface
    participant ExchangeAPI
    
    User->>Strategy: strategy.market_order('BTC-USD', 'buy', 1)
    Strategy->>ExchangeInterface: interface.market_order('BTC-USD', 'buy', 1)
    ExchangeInterface->>ExchangeInterface: Format order parameters
    ExchangeInterface->>ExchangeInterface: Apply order protection
    ExchangeInterface->>ExchangeAPI: Submit order to exchange
    ExchangeAPI-->>ExchangeInterface: Raw exchange response
    ExchangeInterface->>ExchangeInterface: Normalize response format
    ExchangeInterface-->>Strategy: Return OrderObject
    Strategy-->>User: Return OrderObject
```

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:136-169](), [blankly/exchanges/interfaces/binance/binance_interface.py:274-342]()

## Interface Homogeneity

A core principle of the Exchange Interface system is "interface homogeneity" - ensuring that all exchanges provide the same API and return data in the same format, regardless of how their native APIs differ.

### Response Normalization

Each exchange-specific interface handles the task of converting exchange-specific responses into a standardized format. This typically involves:

1. Renaming fields to use consistent naming (e.g., converting "qty" to "size")
2. Converting data types to standard types (e.g., ensuring timestamps are in seconds since epoch)
3. Isolating exchange-specific details in an "exchange_specific" field
4. Ensuring all required fields are present, even if the exchange doesn't provide them

```mermaid
flowchart TD
    A["Exchange API Response"] --> B["Rename Fields"]
    B --> C["Convert Data Types"]
    C --> D["Add Missing Fields"]
    D --> E["Isolate Exchange-Specific Data"]
    E --> F["Standardized Response"]
```

Sources: [blankly/utils/utils.py:411-456](), [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:273-282]()

### Test Suite

The framework includes an extensive test suite (`test_interface_homogeneity.py`) that verifies consistent behavior across all exchange interfaces. This ensures that:

1. All exchanges return the same data structure for the same API call
2. Response fields have the same types and meanings across exchanges
3. Order operations (market, limit, etc.) behave consistently
4. Account information is formatted consistently

Sources: [tests/exchanges/test_interface_homogeneity.py:36-723]()

## Exchange Implementations

Blankly Finance supports a variety of exchanges across different asset classes:

| Exchange | Asset Type | Interface Class | Features |
|----------|------------|----------------|----------|
| Coinbase Pro | Cryptocurrency | CoinbaseProInterface | Market, limit, stop orders |
| Binance | Cryptocurrency | BinanceInterface | Market, limit, stop orders |
| Alpaca | Stocks | AlpacaInterface | Market, limit orders, fractional shares |
| Kucoin | Cryptocurrency | KucoinInterface | Market, limit, stop orders |
| OKX | Cryptocurrency | OkxInterface | Market, limit orders |
| Oanda | Forex | OandaInterface | Market, limit orders |
| FTX | Cryptocurrency | FTXInterface | Market, limit orders |

Each exchange implementation has specific features and limitations based on what the underlying exchange API supports.

Sources: [README.md:171-196]()

## Order Management

The Exchange Interface system provides a unified approach to order management across all supported exchanges.

### Order Types

The interface supports several common order types:

1. **Market Orders**: Immediately executed at current market price
2. **Limit Orders**: Executed when price reaches specified limit
3. **Stop Loss Orders**: Market sell when price falls below threshold
4. **Take Profit Orders**: Market sell when price rises above threshold

Each order type is represented by a corresponding order object that encapsulates the order details and provides methods for checking status and handling cancellations.

Sources: [blankly/exchanges/interfaces/abc_exchange_interface.py:89-144]()

### Order Objects

When an order is placed, the interface returns an order object (e.g., `MarketOrder`, `LimitOrder`) that provides methods for:

- Getting order status: `get_status()`
- Getting order details: `get_response()`, `get_id()`, `get_symbol()`, etc.
- Accessing exchange-specific details: `get_response()`

These order objects provide a consistent interface for interacting with orders, regardless of the underlying exchange.

```mermaid
flowchart TD
    A["Exchange Interface"] -->|"market_order()"| B["MarketOrder Object"]
    A -->|"limit_order()"| C["LimitOrder Object"]
    A -->|"stop_loss_order()"| D["StopLossOrder Object"]
    A -->|"take_profit_order()"| E["TakeProfitOrder Object"]
    
    B --> F["get_status()"]
    B --> G["get_id()"]
    B --> H["get_side()"]
    B --> I["get_size()"]
    B --> J["get_response()"]
    
    C --> K["...similar methods..."]
    D --> L["...similar methods..."]
    E --> M["...similar methods..."]
```

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:136-285](), [blankly/exchanges/interfaces/binance/binance_interface.py:274-456]()

## Account Management

The Exchange Interface provides a consistent way to access account information across exchanges.

### Account Properties

The `get_account()` method returns standardized account information, including:

- Available balance for each asset
- Amount on hold (in open orders) for each asset
- Total balance (available + hold) for each asset

The interface also provides convenience properties:

- `account`: Access account information as an attribute dictionary
- `cash`: Get available cash in the primary currency

Sources: [blankly/exchanges/interfaces/exchange_interface.py:176-188](), [blankly/exchanges/interfaces/binance/binance_interface.py:159-255]()

## Historical Data

The Exchange Interface provides methods for retrieving historical price data, which is essential for backtesting and strategy development.

### Data Retrieval

The `history()` method provides a flexible way to retrieve historical data with various parameters:

- `symbol`: The trading pair to retrieve data for
- `to`: Number of data points or time range (e.g., "1y" for 1 year)
- `resolution`: Time interval (e.g., "1d" for daily, "1h" for hourly)
- `start_date`, `end_date`: Specific date range to retrieve data for

Data is returned as a pandas DataFrame with columns for time, open, high, low, close, and volume.

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py:46-97]()

## Using Exchange Interfaces

Exchange Interfaces are typically accessed through the higher-level `Exchange` objects:

```python
# Create exchange objects
coinbase = blankly.CoinbasePro()
alpaca = blankly.Alpaca()

# Access the interfaces
coinbase_interface = coinbase.get_interface()
alpaca_interface = alpaca.get_interface()

# Place orders using the interfaces
coinbase_interface.market_order('BTC-USD', 'buy', 0.1)
alpaca_interface.limit_order('AAPL', 'buy', 150.0, 10)
```

The interfaces provide a consistent API across exchanges, allowing strategies to be exchange-agnostic.

Sources: [README.md:52-67]()

## Integration with Other Components

The Exchange Interface system integrates with other components of the Blankly Finance framework:

```mermaid
flowchart TD
    A["User Trading Strategy"] --> B["Strategy Framework"]
    B --> C["Exchange Interface Layer"]
    C --> D["Live Exchanges"]
    C --> E["Paper Trading"]
    C --> F["Backtesting"]
    
    G["Historical Data"] --> C
    H["WebSocket Managers"] --> C
    
    C --> I["Order Objects"]
    I --> J["Order Status Tracking"]
    I --> K["Position Management"]
```

The Exchange Interface serves as the foundation for higher-level components such as the Strategy Framework, Paper Trading, and Backtesting, providing a consistent way to interact with exchanges across different modes of operation.

Sources: [blankly/exchanges/interfaces/exchange_interface.py:1-40]()

## Conclusion

The Exchange Interface system is a core component of the Blankly Finance framework, providing a uniform API for interacting with various exchanges. By abstracting away the differences between exchange APIs, it allows trading strategies to be written once and deployed across multiple exchanges, significantly simplifying the development of algorithmic trading systems.

Key features of the Exchange Interface system include:

- Consistent API across different exchanges
- Standardized response formats
- Support for various order types
- Historical data retrieval
- Account management
- Extensive testing for interface homogeneity

This abstraction enables the development of exchange-agnostic trading strategies and is a foundation for the higher-level components of the Blankly Finance framework.

---

# Page: Abstract Exchange Interface

# Abstract Exchange Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py](blankly/exchanges/interfaces/abc_base_exchange_interface.py)
- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [setup.py](setup.py)

</details>



The Abstract Exchange Interface is a foundational component of the Blankly Finance framework that provides a uniform API layer for interacting with various cryptocurrency and stock exchanges. It standardizes common operations such as retrieving market data, placing orders, and managing accounts, allowing trading algorithms to work consistently across different exchanges without modification.

For details about specific exchange implementations, see [Spot Exchange Interfaces](#2.2) and [Futures Exchange Interfaces](#2.3). For an explanation of how interfaces maintain consistent behavior, see [Interface Homogeneity](#2.4).

## Interface Hierarchy

The Abstract Exchange Interface follows a hierarchical structure to define required functionality and provide common implementations:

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
        +get_open_orders()
        +get_order()
        +get_fees()
        +get_order_filter()
        +get_price()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        +needed: dict
        +homogenize_order()
        +choose_order_specificity()
        +evaluate_multiples()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface
    ExchangeInterface <|-- PaperTradeInterface
```

Sources:
- [blankly/exchanges/interfaces/abc_base_exchange_interface.py]()
- [blankly/exchanges/interfaces/abc_exchange_interface.py]()
- [blankly/exchanges/interfaces/exchange_interface.py]()

In this hierarchy:
- `ABCBaseExchangeInterface`: The base abstract class that defines minimum required methods for any exchange interface.
- `ABCExchangeInterface`: Extends the base interface with trading operations like order placement and account management.
- `ExchangeInterface`: Concrete implementation that handles common tasks and provides utility methods for standardization.
- Specific exchange interfaces (e.g., `CoinbaseProInterface`, `BinanceInterface`): Implementations for individual exchanges.

## System Architecture

The Abstract Exchange Interface serves as the bridge between trading strategies and exchange APIs:

```mermaid
flowchart TB
    A["User Trading Algorithm"] --> B["Strategy Framework"]
    B --> C["ExchangeInterface"]
    
    C --> D["Live Exchange APIs"]
    C --> E["Paper Trading/Backtesting"]
    
    C --> F["OrderObjects"]
    F --> F1["MarketOrder"]
    F --> F2["LimitOrder"]
    F --> F3["StopLossOrder"]
    F --> F4["TakeProfitOrder"]
    
    D --> D1["Coinbase Pro API"]
    D --> D2["Binance API"]
    D --> D3["Alpaca API"]
    D --> D4["Other Exchange APIs"]
    
    C --> G["Common Data Format"]
    G --> G1["Account Data"]
    G --> G2["Market Data"]
    G --> G3["Order Data"]
```

Sources:
- [blankly/exchanges/interfaces/exchange_interface.py]()
- [blankly/exchanges/orders/market_order.py]()
- [blankly/exchanges/orders/limit_order.py]()

## Core Abstract Methods

The Abstract Exchange Interface defines the following core methods that all exchange implementations must provide:

### Exchange Information Methods

| Method | Description |
|--------|-------------|
| `get_exchange_type()` | Returns the exchange identifier (e.g., "coinbase_pro", "binance") |
| `get_products()` | Retrieves available trading pairs and their specifications |
| `get_fees(symbol)` | Gets the fee rates for a particular symbol |
| `get_order_filter(symbol)` | Gets order limits and constraints for a symbol |

### Account Methods

| Method | Description |
|--------|-------------|
| `get_account(symbol=None)` | Gets account balances, either for all assets or filtered by symbol |
| `account` (property) | Accesses account information through a property |
| `cash` (property) | Quickly accesses the cash balance in the default currency |

### Order Management Methods

| Method | Description |
|--------|-------------|
| `market_order(symbol, side, size)` | Places a market order |
| `limit_order(symbol, side, price, size)` | Places a limit order |
| `take_profit_order(symbol, price, size)` | Places a take-profit order |
| `stop_loss_order(symbol, price, size)` | Places a stop-loss order |
| `cancel_order(symbol, order_id)` | Cancels an existing order |
| `get_open_orders(symbol=None)` | Lists all open orders, optionally filtered by symbol |
| `get_order(symbol, order_id)` | Retrieves a specific order's details |
| `orders` (property) | Accesses all open orders through a property |

### Market Data Methods

| Method | Description |
|--------|-------------|
| `get_product_history(symbol, epoch_start, epoch_stop, resolution)` | Gets historical price data for a specific time range |
| `history(symbol, to, resolution, start_date, end_date, return_as)` | More flexible way to get historical data with various options |
| `get_price(symbol)` | Gets the current price of a symbol |

Sources:
- [blankly/exchanges/interfaces/abc_exchange_interface.py:32-240]()
- [blankly/exchanges/interfaces/exchange_interface.py:27-268]()

## Data Standardization

A key feature of the Abstract Exchange Interface is its ability to standardize data from different exchanges into a consistent format:

### Order Placement Flow

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant Interface as "ExchangeInterface"
    participant Exchange as "Exchange API"
    
    Strategy->>Interface: market_order("BTC-USD", "buy", 0.1)
    Interface->>Interface: Validate parameters
    Interface->>Exchange: Exchange-specific order placement
    Exchange-->>Interface: Raw exchange response
    Interface->>Interface: Standardize with utils.isolate_specific()
    Interface->>Interface: Create MarketOrder object
    Interface-->>Strategy: Return standardized MarketOrder
```

Sources:
- [blankly/exchanges/interfaces/binance/binance_interface.py:275-342]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:137-169]()

### Standard Field Definitions

`ExchangeInterface` defines standard fields required for each operation:

```python
self.needed = {
    'market_order': [
        ["symbol", str],
        ["id", str],
        ["created_at", float],
        ["size", float],
        ["status", str],
        ["type", str],
        ["side", str]
    ],
    'limit_order': [
        ["symbol", str],
        ["id", str],
        ["created_at", float],
        ["price", float],
        ["size", float],
        ["status", str],
        ["time_in_force", str],
        ["type", str],
        ["side", str]
    ],
    # ... other operation types
}
```

Sources:
- [blankly/exchanges/interfaces/exchange_interface.py:39-147]()

### Homogenization Process

Exchange responses are standardized through several key utility functions:

1. **`rename_to()`**: Maps exchange-specific field names to standard names
   ```python
   response = utils.rename_to([
       ["orderId", "id"],
       ["transactTime", "created_at"],
       ["origQty", "size"]
   ], response)
   ```

2. **`isolate_specific()`**: Extracts only required fields while preserving exchange-specific data
   ```python
   response = utils.isolate_specific(needed, response)
   ```

This standardization ensures that regardless of the exchange being used, trading algorithms receive consistent data structures.

Sources:
- [blankly/utils/utils.py:384-457]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:257-272]()

## Implementation Example

Here's how the `market_order()` method is implemented across different exchanges, while maintaining a consistent interface:

### Binance Implementation
```python
@utils.order_protection
def market_order(self, symbol, side, size) -> MarketOrder:
    needed = self.needed['market_order']
    order = utils.build_order_info(0, side, size, symbol, 'market')
    modified_symbol = utils.to_exchange_symbol(symbol, "binance")
    response = self.calls.order_market(symbol=modified_symbol, side=side, quantity=size)
    response = self._fix_response(needed, response)
    return MarketOrder(order, response, self)
```

### Coinbase Pro Implementation
```python
@utils.order_protection
def market_order(self, symbol, side, size) -> MarketOrder:
    needed = self.needed['market_order']
    order = utils.build_order_info(0, side, size, symbol, 'market')
    response = self.calls.place_market_order(symbol, side, size=size)
    response = self._fix_response(needed, response)
    return MarketOrder(order, response, self)
```

Sources:
- [blankly/exchanges/interfaces/binance/binance_interface.py:275-342]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:137-169]()

## Symbol Standardization

Exchanges use different formats for trading pairs (e.g., "BTCUSD" on Binance vs "BTC-USD" on Coinbase). The interface handles this through conversion utilities:

```python
# Blankly standard format: "BTC-USD"
# Converting to exchange format
modified_symbol = utils.to_exchange_symbol(symbol, exchange_name)

# Converting from exchange format to Blankly format
blankly_symbol = utils.to_blankly_symbol(exchange_symbol, exchange_name)
```

Sources:
- [blankly/utils/utils.py:328-366]()

## Implementing a New Exchange Interface

To implement a new exchange interface, you must:

1. Extend the `ExchangeInterface` class
2. Implement all abstract methods 
3. Normalize exchange-specific responses to match the standard format
4. Handle exchange-specific error cases

The minimum required implementation includes:

```python
class NewExchangeInterface(ExchangeInterface):
    def __init__(self, exchange_name, authenticated_api):
        super().__init__(exchange_name, authenticated_api)
        
    def init_exchange(self):
        # Initialize connection to the exchange
        pass
        
    def get_products(self):
        # Get product list and normalize format
        pass
        
    def get_account(self, symbol=None):
        # Get account balances and normalize format
        pass
        
    def market_order(self, symbol, side, size):
        # Place market order and normalize response
        pass
        
    # ... implement all other abstract methods
```

Sources:
- [blankly/exchanges/interfaces/abc_exchange_interface.py:31-239]()

## Conclusion

The Abstract Exchange Interface is the core abstraction that enables Blankly's "write once, trade anywhere" approach. By providing a consistent API layer across different exchanges, it allows trading strategies to be written without concern for exchange-specific details. This significantly simplifies algorithmic trading development by eliminating the need to rewrite code when moving between exchanges or asset classes.

This interface forms the foundation for Blankly's exchange support, enabling both live trading and paper trading/backtesting through the same API surface. For more information on specific exchange implementations, see [Spot Exchange Interfaces](#2.2) and [Futures Exchange Interfaces](#2.3).

---

# Page: Spot Exchange Interfaces

# Spot Exchange Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/exchange.py](blankly/exchanges/exchange.py)
- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/ftx/__init__.py](blankly/exchanges/interfaces/ftx/__init__.py)
- [blankly/exchanges/interfaces/ftx/ftx.py](blankly/exchanges/interfaces/ftx/ftx.py)
- [blankly/exchanges/interfaces/ftx/ftx_api.py](blankly/exchanges/interfaces/ftx/ftx_api.py)
- [blankly/exchanges/interfaces/ftx/ftx_interface.py](blankly/exchanges/interfaces/ftx/ftx_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/oanda/oanda_api.py](blankly/exchanges/interfaces/oanda/oanda_api.py)
- [blankly/exchanges/interfaces/oanda/oanda_interface.py](blankly/exchanges/interfaces/oanda/oanda_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [tests/config/settings.json](tests/config/settings.json)
- [tests/exchanges/interfaces/alpaca/test_alpaca_interface.py](tests/exchanges/interfaces/alpaca/test_alpaca_interface.py)
- [tests/exchanges/interfaces/alpaca/test_alpaca_interface_functional.py](tests/exchanges/interfaces/alpaca/test_alpaca_interface_functional.py)
- [tests/exchanges/interfaces/binance/test_binance_interface.py](tests/exchanges/interfaces/binance/test_binance_interface.py)
- [tests/exchanges/interfaces/coinbase_pro/test_coinbase_pro_interface.py](tests/exchanges/interfaces/coinbase_pro/test_coinbase_pro_interface.py)
- [tests/exchanges/interfaces/oanda/test_oanda_interface.py](tests/exchanges/interfaces/oanda/test_oanda_interface.py)

</details>



Spot Exchange Interfaces in Blankly Finance provide a unified API for interacting with various cryptocurrency and stock exchanges for spot trading. These interfaces abstract away the differences between exchanges, enabling you to write trading strategies that work seamlessly across multiple platforms. This page covers the specific implementations for spot trading exchanges like Coinbase Pro, Binance, Alpaca, FTX, Oanda, Kucoin, and OKX.

For information about futures trading interfaces, see [Futures Exchange Interfaces](#2.3).

## Interface Architecture 

The Spot Exchange Interfaces are built on an inheritance hierarchy that ensures consistency across different exchange implementations.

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
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        +choose_order_specificity()
        +evaluate_multiples()
        +get_account()
        +get_asset_precision()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
    ExchangeInterface <|-- FTXInterface

    class AlpacaInterface {
        -__unique_assets
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
    
    class BinanceInterface {
        -_asset_precision
        -__available_currencies
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
    
    class CoinbaseProInterface {
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
    
    class KucoinInterface {
        -_market
        -_trade
        -_user
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
    
    class OandaInterface {
        -supported_multiples
        -multiples_keys
        -unique_assets
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
    
    class FTXInterface {
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
    }
```

Sources: 
- [blankly/exchanges/interfaces/exchange_interface.py:1-268]()
- [blankly/exchanges/interfaces/abc_exchange_interface.py:1-122]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:1-654]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:1-150]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:1-135]()
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:1-171]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:1-115]()
- [blankly/exchanges/interfaces/ftx/ftx_interface.py:1-132]()

## Core Interface Components

Each Spot Exchange Interface implements a consistent set of methods to provide uniform access to exchange functionality:

```mermaid
flowchart TD
    subgraph "Interface Methods"
        A["init_exchange()"] --> B["Authenticate & Initialize"]
        C["get_products()"] --> D["Retrieve Available Trading Pairs"]
        E["get_account()"] --> F["Get Account Balances"]
        G["market_order()"] --> H["Place Market Orders"]
        I["limit_order()"] --> J["Place Limit Orders"]
        K["cancel_order()"] --> L["Cancel Open Orders"]
        M["get_price()"] --> N["Get Current Asset Price"]
        O["get_product_history()"] --> P["Get Historical OHLCV Data"]
        Q["get_open_orders()"] --> R["Get Active Orders"]
        S["get_order()"] --> T["Get Order Details"]
        U["get_fees()"] --> V["Get Trading Fees"]
        W["get_order_filter()"] --> X["Get Exchange Limits"]
    end
```

Sources:
- [blankly/exchanges/interfaces/exchange_interface.py:153-266]()
- [blankly/exchanges/interfaces/abc_exchange_interface.py:66-129]()

## Exchange Authentication and Initialization

Exchange interfaces are initialized with authentication credentials and configured settings. The `init_exchange()` method performs authentication checks and collects exchange-specific information necessary for trading operations.

```mermaid
sequenceDiagram
    participant User
    participant Exchange
    participant Interface
    participant API

    User->>Exchange: Create exchange(keys_path, settings_path)
    Exchange->>Interface: construct_interface_and_cache(calls)
    Interface->>API: Authentication API Call
    API-->>Interface: Authentication Response
    Interface->>Interface: init_exchange()
    Interface->>API: Get Products/Account Info
    API-->>Interface: Exchange Data
    Interface-->>Exchange: Initialized Interface
    Exchange-->>User: Exchange Object with Interface
```

Sources:
- [blankly/exchanges/exchange.py:65-89]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:38-51]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:43-67]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:44-66]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:56-76]()
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:49-58]()
- [blankly/exchanges/interfaces/ftx/ftx_interface.py:40-52]()

## Supported Spot Exchanges

The table below provides an overview of the supported spot exchanges and their key characteristics:

| Exchange     | Asset Types           | Key Features                                        | Module Path                                |
|--------------|------------------------|-----------------------------------------------------|-------------------------------------------|
| Coinbase Pro | Cryptocurrencies      | Standard fee structure, good for beginners          | exchanges/interfaces/coinbase_pro/         |
| Binance      | Cryptocurrencies      | Wide range of trading pairs, low fees               | exchanges/interfaces/binance/              |
| Alpaca       | US Stocks, ETFs       | Commission-free, fractional shares, paper trading   | exchanges/interfaces/alpaca/               |
| Kucoin       | Cryptocurrencies      | Broad token selection, staking options              | exchanges/interfaces/kucoin/               |
| Oanda        | Forex                 | Forex-specific, supports currency pairs              | exchanges/interfaces/oanda/                |
| FTX          | Cryptocurrencies      | Spot and derivatives trading                         | exchanges/interfaces/ftx/                  |
| OKX          | Cryptocurrencies      | Margin trading, staking                             | exchanges/interfaces/okx/                  |

Sources:
- [blankly/exchanges/exchange.py:71-84]()

## Data Structure Normalization

A key function of all exchange interfaces is normalizing exchange-specific data structures into a consistent format. This includes account information, product details, orders, and historical price data.

```mermaid
flowchart LR
    subgraph "Data Normalization Process"
        A["Exchange Raw Response"] --> B["rename_to()"]
        B --> C["isolate_specific()"]
        C --> D["Standardized Format"]
    end
```

The `utils.rename_to()` and `utils.isolate_specific()` functions transform exchange-specific fields to match a standardized format defined in the `needed` dictionary of each interface.

Sources:
- [blankly/utils/utils.py:384-456]()
- [blankly/exchanges/interfaces/exchange_interface.py:39-146]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:272-282]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:257-272]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:208-215]()

## Example: Account Data Retrieval

All interfaces implement a `get_account()` method that returns a consistent account structure regardless of the underlying exchange. This format separation is achieved using specialized utilities:

```mermaid
flowchart TD
    subgraph "Account Data Standardization"
        A["get_account() Call"] --> B{"Symbol Specified?"}
        B -->|Yes| C["Filter by Symbol"]
        B -->|No| D["Retrieve All Assets"]
        C --> E["Normalize Response Format"]
        D --> E
        E --> F["Return AttributeDict"]
    end
```

The standard account format for all exchanges is:

```
{
    "ASSET_SYMBOL": {
        "available": float,  // Available balance
        "hold": float        // Amount on hold (in orders)
    },
    ...
}
```

Sources:
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:112-198]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:159-255]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:86-134]()
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:110-171]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:143-207]()
- [blankly/exchanges/interfaces/ftx/ftx_interface.py:122-164]()

## Order Management

Each interface provides standardized methods for placing orders and querying order status. Order types include market, limit, stop loss, and take profit orders.

```mermaid
flowchart TD
    A["Order Method Call"] --> B["Build Order Parameters"]
    B --> C["Validate Parameters"]
    C --> D["Call Exchange API"]
    D --> E["Normalize Response"]
    E --> F["Create Order Object"]
    F --> G["Return Order"]
    
    subgraph "Order Objects"
        H["MarketOrder"]
        I["LimitOrder"]
        J["StopLossOrder"]
        K["TakeProfitOrder"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
```

All order methods follow a similar pattern:
1. Build order parameters
2. Call the exchange API
3. Normalize the response
4. Create and return an appropriate order object

Sources:
- [blankly/exchanges/interfaces/exchange_interface.py:229-238]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:214-271]()
- [blankly/exchanges/interfaces/binance/binance_interface.py:274-342]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:136-206]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:210-281]()

## Historical Data Retrieval

The `get_product_history()` method provides historical OHLCV (Open, High, Low, Close, Volume) data in a consistent format across all exchanges.

```mermaid
flowchart TD
    A["get_product_history()"] --> B["Validate Resolution"]
    B --> C["Determine Time Windows"]
    C --> D["Fetch Data from Exchange"]
    D --> E["Convert to DataFrame"]
    E --> F["Normalize Column Names"]
    F --> G["Return Standard DataFrame"]
```

The standard format for historical data is a pandas DataFrame with columns:
- time (epoch timestamp)
- open
- high
- low
- close
- volume

Sources:
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:371-432]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:361-388]()
- [blankly/exchanges/interfaces/ftx/ftx_interface.py:469-537]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:672-698]()

## Exchange-Specific Features

While the interfaces provide a uniform API, they also expose exchange-specific features when needed:

### Alpaca (Stocks Trading)
- Supports both real-time and delayed data feeds
- Option to use YFinance for historical data
- Special handling for stock-specific operations

```python
# Alpaca-specific settings in settings.json
"alpaca": {
    "websocket_stream": "iex",  # Can be "iex" or "sip"
    "cash": "USD",
    "enable_shorting": True,
    "use_yfinance": False       # Option to use YFinance for historical data
}
```

Sources:
- [blankly/utils/utils.py:52-57]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:371-505]()

### Oanda (Forex Trading)
- Specialized for forex pairs
- Supports trading currencies with specific granularity requirements

```python
# Oanda-specific settings in settings.json
"oanda": {
    "cash": "USD"
}
```

Sources:
- [blankly/utils/utils.py:58-60]()
- [blankly/exchanges/interfaces/oanda/oanda_interface.py:44-54]()

### Cryptocurrency Exchanges
Each crypto exchange interface handles specific nuances:

```python
# Exchange-specific settings
"coinbase_pro": {
    "cash": "USD"
},
"binance": {
    "cash": "USDT",
    "binance_tld": "us"  # Can be "us" or "com"
},
"kucoin": {
    "cash": "USDT"
},
"ftx": {
    "cash": "USD",
    "ftx_tld": "us"  # Can be "us" or "com"
}
```

Sources:
- [blankly/utils/utils.py:41-73]()

## Common Utilities for Exchange Interfaces

All exchange interfaces use a set of common utilities to maintain consistent behavior:

```mermaid
flowchart TD
    subgraph "Common Utilities"
        A["to_blankly_symbol()"] --> B["Standardize Symbol Format"]
        C["to_exchange_symbol()"] --> D["Convert to Exchange Format"]
        E["isolate_specific()"] --> F["Extract Required Fields"]
        G["rename_to()"] --> H["Standardize Field Names"]
        I["trunc()"] --> J["Ensure Precision"]
        K["get_base_asset()"] --> L["Extract Base Currency"]
        M["get_quote_asset()"] --> N["Extract Quote Currency"]
    end
```

Sources:
- [blankly/utils/utils.py:328-381]()
- [blankly/utils/utils.py:369-381]()
- [blankly/utils/utils.py:412-456]()
- [blankly/utils/utils.py:384-408]()
- [blankly/utils/utils.py:699-708]()

## Order Protection and Auto-Truncation

The interfaces implement two important safety features:

1. **Order Protection**: Prevents live orders during backtesting
```python
@utils.order_protection
def market_order(self, symbol, side, size):
    # Implementation
```

2. **Auto-Truncation**: Automatically truncates order sizes to match exchange precision requirements
```python
if self.should_auto_trunc:
    size = utils.trunc(size, self.get_asset_precision(symbol))
```

Sources:
- [blankly/utils/utils.py:786-796]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:214]()
- [blankly/exchanges/interfaces/exchange_interface.py:257-260]()

## Using Spot Exchange Interfaces

Exchange interfaces are typically accessed through an Exchange object, which handles authentication and initialization:

```python
# Create exchange object
coinbase = blankly.CoinbasePro(
    portfolio_name="My Portfolio",
    keys_path="keys.json",
    settings_path="settings.json"
)

# Get interface
interface = coinbase.interface

# Use interface methods
price = interface.get_price("BTC-USD")
account = interface.get_account()
order = interface.market_order("BTC-USD", "buy", 0.01)
```

Sources:
- [tests/exchanges/interfaces/coinbase_pro/test_coinbase_pro_interface.py:41-51]()
- [tests/exchanges/interfaces/alpaca/test_alpaca_interface.py:41-47]()
- [tests/exchanges/interfaces/oanda/test_oanda_interface.py:35-41]()

## Error Handling

Exchange interfaces implement robust error handling, particularly for authentication issues and invalid API responses:

```python
try:
    account_info = self.calls.get_account()
except binance.exceptions.BinanceAPIException as e:
    raise exceptions.APIException(f"Debugging info: {e} - {e.response} - {e.message}\n"
                                  "Invalid API Key, IP, or permissions for action - are you trying "
                                  "to use your normal exchange keys while in sandbox mode? "
                                  "\nTry toggling the \'sandbox\' setting in your keys.json, check "
                                  "if the keys were input correctly into your keys.json or ensure you have set "
                                  "the correct binance_tld in settings.json.\n")
```

Sources:
- [blankly/exchanges/interfaces/binance/binance_interface.py:45-53]()
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:46-51]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:42-47]()

Each interface provides detailed error messages that help diagnose authentication issues, including suggestions about sandbox mode settings and API key validation.

---

# Page: Futures Exchange Interfaces

# Futures Exchange Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py](blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py](blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py)
- [blankly/exchanges/interfaces/futures_exchange_interface.py](blankly/exchanges/interfaces/futures_exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade_interface.py](blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade_interface.py)
- [blankly/utils/exceptions.py](blankly/utils/exceptions.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [examples/futures_rsi.py](examples/futures_rsi.py)
- [tests/new_interface_tests/conftest.py](tests/new_interface_tests/conftest.py)
- [tests/new_interface_tests/test_interfaces.py](tests/new_interface_tests/test_interfaces.py)
- [tests/new_interface_tests/test_utils.py](tests/new_interface_tests/test_utils.py)

</details>



This page documents the Futures Exchange Interfaces in the Blankly Finance framework, which provide a standardized API for interacting with futures markets across different exchanges. Unlike spot trading interfaces (covered in [Spot Exchange Interfaces](#2.2)), futures interfaces include additional functionality specific to derivatives trading such as leverage, margin types, position management, and funding rates.

## Architecture

The Futures Exchange Interface fits into Blankly's overall exchange interface hierarchy through inheritance from the base exchange interface. It adds futures-specific functionality while maintaining the common interface pattern.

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
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
    }
    
    class FuturesExchangeInterface {
        <<abstract>>
        +get_position()
        +set_leverage()
        +get_leverage()
        +set_margin_type()
        +get_margin_type()
        +set_hedge_mode()
        +get_hedge_mode()
        +get_funding_rate()
        +get_funding_rate_history()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCBaseExchangeInterface <|-- FuturesExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    FuturesExchangeInterface <|-- BinanceFuturesInterface
    FuturesExchangeInterface <|-- FTXFuturesInterface
    FuturesExchangeInterface <|-- FuturesPaperTradeInterface
```

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py](), [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py](), [blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py](), [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade_interface.py]()

## Core Functionality

The `FuturesExchangeInterface` abstract base class defines the standard API for futures trading operations that each implementation must provide.

```mermaid
graph TD
    A["FuturesExchangeInterface"] --> B["Position Management"]
    A --> C["Leverage Control"]
    A --> D["Order Management"]
    A --> E["Funding Rate Access"]
    
    B --> B1["get_position()"]
    B --> B2["set_hedge_mode()"]
    B --> B3["get_hedge_mode()"]
    
    C --> C1["set_leverage()"]
    C --> C2["get_leverage()"]
    C --> C3["set_margin_type()"]
    C --> C4["get_margin_type()"]
    
    D --> D1["market_order()"]
    D --> D2["limit_order()"]
    D --> D3["take_profit_order()"]
    D --> D4["stop_loss_order()"]
    D --> D5["cancel_order()"]
    D --> D6["get_open_orders()"]
    
    E --> E1["get_funding_rate()"]
    E --> E2["get_funding_rate_history()"]
    E --> E3["get_funding_rate_resolution()"]
```

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:29-216]()

### Position Management

Futures trading fundamentally involves managing positions, with methods to:

- Retrieve positions with `get_position(symbol)` - returns information about open positions
- Set hedge modes with `set_hedge_mode(hedge_mode)` - configure whether the account can have both long and short positions simultaneously (hedge mode) or only one direction at a time (one-way mode)
- Check the current hedge mode with `get_hedge_mode()`

Example position data structure:
```python
{
    'symbol': 'BTC-USDT',
    'base_asset': 'BTC',
    'quote_asset': 'USDT',
    'size': 0.1,             # Positive for long, negative for short
    'leverage': 5.0,
    'margin_type': MarginType.CROSSED,
    'position': PositionMode.BOTH,
    'contract_type': ContractType.PERPETUAL,
    'exchange_specific': {...}
}
```

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:76-78](), [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:204-233]()

### Leverage and Margin Type

Futures trading allows the use of leverage to control larger positions with less capital:

- `set_leverage(leverage, symbol)` - Sets the leverage for a specific symbol or account-wide
- `get_leverage(symbol)` - Gets the current leverage
- `set_margin_type(symbol, type)` - Sets margin type to `MarginType.ISOLATED` or `MarginType.CROSSED`
- `get_margin_type(symbol)` - Gets the current margin type

Different exchanges have different implementations and limitations. For example:

```python
# Binance Futures requires setting leverage per symbol
binance_futures.set_leverage(5, 'BTC-USDT')

# FTX Futures sets leverage account-wide
ftx_futures.set_leverage(5)
```

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:131-144](), [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:108-145](), [blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py:246-274]()

### Order Types

The interface supports various order types specific to futures trading:

1. **Market Orders**: Immediate execution at current market price
   ```python
   market_order(symbol, side, size, position=PositionMode.BOTH, reduce_only=False)
   ```

2. **Limit Orders**: Orders at a specific price
   ```python
   limit_order(symbol, side, price, size, position=PositionMode.BOTH, reduce_only=False, time_in_force=TimeInForce.GTC)
   ```

3. **Take Profit Orders**: Orders that trigger when price reaches target
   ```python
   take_profit_order(symbol, side, price, size, position=PositionMode.BOTH)
   ```

4. **Stop Loss Orders**: Orders that trigger when price hits stop level
   ```python
   stop_loss_order(symbol, side, price, size, position=PositionMode.BOTH)
   ```

The `reduce_only` parameter is specific to futures trading, ensuring that an order can only reduce an existing position, not open a new one or reverse direction.

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:81-120](), [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:266-355]()

### Funding Rate Mechanisms

Perpetual futures contracts use funding rates to keep futures prices aligned with spot prices:

- `get_funding_rate(symbol)` - Gets the current funding rate for a symbol
- `get_funding_rate_history(symbol, epoch_start, epoch_stop)` - Gets historical funding rates
- `get_funding_rate_resolution()` - Gets the time interval of funding rate data

Example funding rate history response:
```python
[
    {'rate': 0.0001, 'time': 1613721600},
    {'rate': -0.00005, 'time': 1613743200},
    {'rate': 0.00015, 'time': 1613764800}
]
```

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:189-211](), [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:400-452]()

## Exchange Implementation Details

### Binance Futures Interface

The `BinanceFuturesInterface` implements futures trading functionality for Binance Futures:

- Supports perpetual contracts
- Handles symbol conversion between Blankly format (e.g., "BTC-USDT") and Binance format (e.g., "BTCUSDT")
- Implements position mode control (one-way or hedge)
- Provides access to funding rates with 8-hour intervals
- Supports isolated and cross margin modes

Key implementation notes:
- Uses cached properties for efficiency
- Converts between exchange-specific data formats and standardized Blankly formats
- Handles detailed order response parsing

Sources: [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:60-453]()

### FTX Futures Interface

The `FTXFuturesInterface` implements futures trading for FTX:

- Supports perpetual contracts (e.g., "BTC-PERP")
- Converts between Blankly symbol format (e.g., "BTC-USD") and FTX format (e.g., "BTC-PERP")
- Only supports cross margin and one-way positions (no hedge mode)
- Provides account-wide leverage only (not per symbol)

Implementation limitations:
- Does not support hedge mode (`HedgeMode.HEDGE`)
- Does not support isolated margin (`MarginType.ISOLATED`)
- Leverage is set account-wide, not per symbol

Sources: [blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py:32-339]()

### Paper Trading Futures Interface

The `FuturesPaperTradeInterface` provides a simulated environment for testing futures trading strategies without real funds:

- Maintains local state of accounts, positions, and orders
- Simulates order execution based on current prices
- Supports all standard futures trading functionality
- Integrates with backtesting system for historical simulations

This implementation is particularly useful for:
- Testing strategies before deploying with real funds
- Running backtests using historical data
- Educational purposes to understand futures trading

Sources: [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade_interface.py:17-343]()

## Order Flow Example

The sequence diagram below illustrates the typical flow when working with futures interfaces:

```mermaid
sequenceDiagram
    participant Strategy as "Strategy (User Code)"
    participant Interface as "FuturesExchangeInterface"
    participant Exchange as "Exchange API"
    
    Strategy->>Interface: set_leverage(5, "BTC-USDT")
    Interface->>Exchange: Set leverage API call
    Exchange-->>Interface: Confirmation response
    Interface-->>Strategy: Return maximum notional value
    
    Strategy->>Interface: market_order("BTC-USDT", Side.BUY, 0.1)
    Interface->>Exchange: Place market order API call
    Exchange-->>Interface: Order response
    Interface-->>Strategy: Return FuturesOrder object
    
    Strategy->>Interface: get_position("BTC-USDT")
    Interface->>Exchange: Get position information API call
    Exchange-->>Interface: Position data
    Interface-->>Strategy: Return position details
    
    Strategy->>Interface: get_funding_rate("BTC-USDT")
    Interface->>Exchange: Get funding rate API call
    Exchange-->>Interface: Funding rate data
    Interface-->>Strategy: Return funding rate info
    
    Strategy->>Interface: market_order("BTC-USDT", Side.SELL, 0.1, reduce_only=True)
    Interface->>Exchange: Close position API call
    Exchange-->>Interface: Order response
    Interface-->>Strategy: Return FuturesOrder object
```

Sources: [examples/futures_rsi.py:19-75](), [tests/new_interface_tests/test_interfaces.py:134-177]()

## Usage Example: RSI Strategy with Futures

Here's a practical example of a simple RSI-based trading strategy using the futures interface:

```python
def price_event(price, symbol, state: FuturesStrategyState):
    # Add current price to history
    state.variables['history'].append(price)
    
    # Calculate RSI indicator
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    # Get current position if any
    position = state.interface.get_position('BTC-USDT')
    position_size = position['size'] if position else 0
    
    if rsi[-1] < 30:
        # RSI below 30 - go long (buy)
        side = Side.BUY
    elif rsi[-1] > 70:
        # RSI above 70 - go short (sell)
        side = Side.SELL
    else:
        # RSI in neutral range - close any open position
        close_position(symbol, state)
        return
    
    # Skip if we already have a position in the same direction
    if (position_size != 0) and (side == Side.BUY) == (position_size > 0):
        return
    
    # Calculate order size (99% of available cash)
    order_size = (state.interface.cash / price) * 0.99
    
    if order_size <= 0:
        return
    
    # Execute order
    state.interface.market_order(symbol, side=side, size=order_size)
```

This strategy:
1. Calculates the RSI based on price history
2. Goes long when RSI is below 30 (oversold)
3. Goes short when RSI is above 70 (overbought)
4. Closes positions when RSI is between 30-70 (neutral)

Sources: [examples/futures_rsi.py:26-54]()

## Key Differences from Spot Trading

When working with futures interfaces compared to spot interfaces (covered in [Spot Exchange Interfaces](#2.2)), the key differences are:

| Feature | Futures Trading | Spot Trading |
|---------|----------------|--------------|
| Position Types | Can be long or short | Only long positions |
| Leverage | Configurable up to exchange limits | Not available |
| Margin Types | Isolated or cross | N/A |
| Funding Rates | Periodic payments between longs and shorts | N/A |
| Position Management | `get_position()` method | `get_account()` method |
| Risk Management | `reduce_only` parameter, stop orders | Basic stop orders |
| Symbols | Often includes contract type (e.g., "-PERP") | Basic asset pairs |

Sources: [blankly/exchanges/interfaces/futures_exchange_interface.py:29-216](), [blankly/exchanges/interfaces/exchange_interface.py:27-268]()

## Common Interface Design Patterns

The futures exchange interfaces follow several design patterns across all implementations:

1. **Symbol Standardization**: Convert between exchange-specific symbols and Blankly's standard format
   ```python
   # Convert from Blankly format to exchange format
   to_exchange_symbol(symbol)
   
   # Convert from exchange format to Blankly format
   to_blankly_symbol(symbol)
   ```

2. **Order Response Parsing**: Convert exchange-specific responses to standard formats
   ```python
   # Parse exchange order response to standardized format
   parse_order_response(response)
   ```

3. **Enum Mapping**: Convert between exchange-specific enums and Blankly's standard enums
   ```python
   # Convert exchange status to Blankly status
   to_order_status(status)
   ```

4. **Error Handling**: Exchange-specific error handling for each API call
   ```python
   try:
       # Make API call
   except BinanceAPIException as e:
       # Handle specific error codes
   ```

These patterns ensure that all futures interfaces provide a consistent experience regardless of the underlying exchange.

Sources: [blankly/exchanges/interfaces/binance_futures/binance_futures_interface.py:63-246](), [blankly/exchanges/interfaces/ftx_futures/ftx_futures_interface.py:35-77]()

---

# Page: Interface Homogeneity

# Interface Homogeneity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/okx/__init__.py](blankly/exchanges/interfaces/okx/__init__.py)
- [blankly/exchanges/interfaces/okx/okx.py](blankly/exchanges/interfaces/okx/okx.py)
- [blankly/exchanges/interfaces/okx/okx_api.py](blankly/exchanges/interfaces/okx/okx_api.py)
- [blankly/exchanges/interfaces/okx/okx_interface.py](blankly/exchanges/interfaces/okx/okx_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)
- [tests/exchanges/test_interface_homogeneity.py](tests/exchanges/test_interface_homogeneity.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



Interface Homogeneity in the Blankly Finance framework refers to the system's ability to present a consistent API across different cryptocurrency and traditional stock exchanges, regardless of their underlying differences in API structure, data formats, and naming conventions. This page explains how Blankly achieves this homogeneity and why it's critical for algorithmic trading.

For information about specific exchange implementations, see [Spot Exchange Interfaces](#2.2) and [Futures Exchange Interfaces](#2.3).

## Purpose and Importance

Interface homogeneity serves several critical purposes:

1. **Exchange-Agnostic Strategies**: Write trading algorithms once and run them on any supported exchange without modification.
2. **Simplified Development**: Work with a consistent API without learning the intricacies of each exchange's native API.
3. **Reliable Testing**: Test strategies across different exchanges with confidence that behavior will be consistent.
4. **Easy Migration**: Move strategies between exchanges without code changes.

## Abstract Interface Hierarchy

The foundation of interface homogeneity is a well-defined hierarchy of abstract interfaces:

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
        +get_open_orders()
        +get_order()
        +get_fees()
        +get_order_filter()
        +get_price()
    }
    
    class ExchangeInterface {
        +init_exchange()
        +get_calls()
        -needed: dict
        +homogenize_order()
        +evaluate_multiples()
        +choose_order_specificity()
    }
    
    ABCBaseExchangeInterface <|-- ABCExchangeInterface
    ABCExchangeInterface <|-- ExchangeInterface
    
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- KucoinInterface
    ExchangeInterface <|-- OkxInterface
    ExchangeInterface <|-- OandaInterface
```

Sources: [blankly/exchanges/interfaces/abc_base_exchange_interface.py](), [blankly/exchanges/interfaces/abc_exchange_interface.py](), [blankly/exchanges/interfaces/exchange_interface.py]()

This hierarchy ensures that all exchange interfaces implement the same methods with consistent signatures, return types, and behavior. Let's examine key components:

- **ABCBaseExchangeInterface**: Defines fundamental methods like historical data retrieval.
- **ABCExchangeInterface**: Extends with essential trading operations like order placement and account management.
- **ExchangeInterface**: Provides common implementations and utilities for homogenization.
- **Concrete Interfaces**: Exchange-specific implementations (e.g., `BinanceInterface`, `AlpacaInterface`) that handle the unique aspects of each exchange.

## Homogenization Process

Exchange homogeneity is achieved through a systematic data transformation process:

```mermaid
graph TD
    A["Exchange API Response"] --> B["Exchange Interface"]
    B --> C["rename_to() - Map exchange-specific keys to standard keys"]
    C --> D["isolate_specific() - Extract required fields, preserve exchange-specific data"]
    D --> E["Homogenized Response Dictionary"]
    E --> F["User Code"]
```

Sources: [blankly/utils/utils.py:384-408](), [blankly/utils/utils.py:412-457]()

### Key Homogenization Components

1. **The `needed` Dictionary**

   Each exchange interface defines a `needed` dictionary that specifies the expected structure and types for various API responses:

   ```python
   self.needed = {
       'get_products': [
           ["symbol", str],
           ["base_asset", str],
           ["quote_asset", str],
           ["base_min_size", float],
           ["base_max_size", float],
           ["base_increment", float]
       ],
       'get_account': [
           ["available", float],
           ["hold", float]
       ],
       # ... other API responses
   }
   ```

   Source: [blankly/exchanges/interfaces/exchange_interface.py:39-147]()

2. **Utility Functions**

   - **rename_to**: Maps exchange-specific field names to standardized Blankly field names.
   - **isolate_specific**: Extracts required fields while preserving exchange-specific data in an `exchange_specific` field.
   - **compare_dictionaries**: Validates that two dictionaries have the same structure, used for testing.

   Source: [blankly/utils/utils.py:384-550]()

3. **Implementation in Exchange Interfaces**

   Exchange interfaces implement a `_fix_response` or similar method that applies these transformations to exchange API responses:

   ```python
   def _fix_response(self, needed, response):
       response['side'] = response['side'].lower()
       response['type'] = response['type'].lower()
       response['status'] = super().homogenize_order_status('binance', response['status'].lower())
       response['symbol'] = utils.to_blankly_symbol(response['symbol'], 'binance')
       # Convert timestamp
       if 'transactTime' in response:
           response["transactTime"] /= 1000
       # Rename fields
       response = utils.rename_to([
           ["orderId", "id"],
           ["transactTime", "created_at"],
           ["origQty", "size"],
           ["timeInForce", "time_in_force"],
           ["cummulativeQuoteQty", "funds"]
       ], response)
       # Filter and add exchange_specific
       response = utils.isolate_specific(needed, response)
       return response
   ```

   Source: [blankly/exchanges/interfaces/binance/binance_interface.py:257-272]()

## Symbol Standardization

Exchanges use different formats for symbols (e.g., Binance: `BTCUSDT`, Coinbase Pro: `BTC-USD`). Blankly standardizes these to a common format: `BASE-QUOTE` (e.g., `BTC-USD`).

```mermaid
graph TD
    A["Exchange-Specific Symbol Format"] --> B["to_blankly_symbol()"]
    B --> C["Standardized Blankly Symbol Format"]
    C --> D["to_exchange_symbol()"]
    D --> E["Exchange-Specific Symbol Format"]
    
    F["'BTCUSDT' (Binance)"] --> G["to_blankly_symbol('BTCUSDT', 'binance')"]
    G --> H["'BTC-USDT'"]
    I["'BTC-USD' (Coinbase Pro)"] --> J["Already standard format"]
```

Sources: [blankly/utils/utils.py:328-366]()

Key utility functions include:
- **to_blankly_symbol**: Converts exchange-specific symbols to Blankly's standard format.
- **to_exchange_symbol**: Converts from Blankly's standard format back to exchange-specific format.
- **get_base_asset** and **get_quote_asset**: Extract the base and quote currencies from a symbol.

## Consistent Order Objects

Orders are represented consistently across exchanges through a common set of order objects:

```mermaid
classDiagram
    class Order {
        +get_id()
        +get_status()
        +get_response()
        +get_symbol()
    }
    
    class MarketOrder {
        +get_type(): "market"
        +get_side(): "buy"/"sell"
        +get_size(): float
    }
    
    class LimitOrder {
        +get_type(): "limit"
        +get_side(): "buy"/"sell"
        +get_price(): float
        +get_size(): float
        +get_time_in_force(): str
    }
    
    class StopLossOrder {
        +get_type(): "stop_loss"
        +get_side(): "sell"
        +get_price(): float
        +get_size(): float
    }
    
    class TakeProfitOrder {
        +get_type(): "take_profit"
        +get_side(): "sell"
        +get_price(): float
        +get_size(): float
    }
    
    Order <|-- MarketOrder
    Order <|-- LimitOrder
    Order <|-- StopLossOrder
    Order <|-- TakeProfitOrder
```

Sources: [blankly/exchanges/orders/market_order.py](), [blankly/exchanges/orders/limit_order.py](), [blankly/exchanges/orders/stop_loss.py](), [blankly/exchanges/orders/take_profit.py]()

These objects provide a consistent interface for order creation, status checking, and management across different exchanges.

## Consistency Decorators

Several decorators help maintain consistent behavior across exchange interfaces:

1. **@utils.enforce_base_asset**: Ensures that when a symbol is provided to `get_account()`, it's treated consistently as the base asset.

   ```python
   @utils.enforce_base_asset
   def get_account(self, symbol=None):
       # Implementation
   ```

   Source: [blankly/utils/utils.py:771-783]()

2. **@utils.order_protection**: Prevents live orders during backtesting, providing safety and consistency:

   ```python
   @utils.order_protection
   def market_order(self, symbol, side, size):
       # Implementation
   ```

   Source: [blankly/utils/utils.py:786-796]()

## Testing Homogeneity

A comprehensive test suite ensures interface homogeneity across all supported exchanges:

```mermaid
graph TD
    A["InterfaceHomogeneity Test Class"] --> B["Setup: Initialize all exchange interfaces"]
    B --> C["Test Methods"]
    
    C --> D["test_get_products()"]
    C --> E["test_get_account()"]
    C --> F["test_market_order()"]
    C --> G["test_limit_order()"]
    C --> H["test_stop_loss_order()"]
    C --> I["test_take_profit_order()"]
    C --> J["test_get_fees()"]
    C --> K["test_product_history()"]
    
    D --> L["compare_responses()"]
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["compare_dictionaries()"]
```

Source: [tests/exchanges/test_interface_homogeneity.py]()

The test suite:
1. Creates instances of all supported exchange interfaces
2. Calls identical methods on each interface
3. Compares responses to ensure structural and behavioral consistency
4. Verifies that functions like market and limit orders have consistent effects across exchanges

## Practical Examples

### Getting Account Information

```python
# Works the same with any exchange interface
account = interface.get_account()

# Access specific assets with consistent dictionary structure
btc_balance = account['BTC']['available']

# Or use AttributeDict dot notation for cleaner code
eth_available = interface.account.ETH.available
eth_hold = interface.account.ETH.hold
```

### Placing Orders

```python
# Market orders work the same across all exchanges
market_order = interface.market_order("BTC-USD", "buy", 0.1)

# So do limit orders
limit_order = interface.limit_order("ETH-USD", "sell", 3000, 0.5)

# Order status checking is consistent
status = market_order.get_status()
order_id = limit_order.get_id()
```

## Summary

Interface homogeneity in Blankly Finance is achieved through:

1. **Abstract Interfaces**: A well-defined hierarchy that all exchange interfaces must implement.
2. **Data Homogenization**: Consistent transformation of exchange-specific data to standard formats.
3. **Symbol Standardization**: Converting between exchange-specific and standardized symbol formats.
4. **Consistent Order Objects**: Uniform representation of orders across exchanges.
5. **Utility Decorators**: Enforcing consistent behavior patterns.
6. **Comprehensive Testing**: Ensuring structural and behavioral consistency across exchanges.

This homogeneity allows algorithmic traders to write strategies once and run them anywhere, significantly reducing development time and complexity.

Sources: [blankly/exchanges/interfaces/exchange_interface.py](), [blankly/utils/utils.py](), [tests/exchanges/test_interface_homogeneity.py]()

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/frameworks/multiprocessing/blankly_bot.py](blankly/frameworks/multiprocessing/blankly_bot.py)
- [blankly/frameworks/strategy/strategy_state.py](blankly/frameworks/strategy/strategy_state.py)
- [blankly/utils/scheduler.py](blankly/utils/scheduler.py)
- [examples/custom_model.py](examples/custom_model.py)
- [examples/golden_cross.py](examples/golden_cross.py)
- [examples/macd.py](examples/macd.py)
- [examples/mlp_model.py](examples/mlp_model.py)
- [examples/multicore_bot.py](examples/multicore_bot.py)
- [examples/rsi.py](examples/rsi.py)

</details>



This page documents Blankly's strategy development framework, which provides a structured approach for creating, testing, and deploying trading algorithms. The framework abstracts away exchange-specific implementations, allowing you to write strategies that work across multiple exchanges while providing tools for backtesting and deployment.

For information about backtesting strategies, see [Backtesting System](#4). For deployment details, see [Deployment](#5).

## Strategy Framework Overview

The strategy framework in Blankly provides a unified approach to implementing trading algorithms through an event-driven architecture. Strategies respond to market events (primarily price updates) and maintain state between events.

```mermaid
graph TD
    A["User Strategy Code"] --> B["Strategy Class"]
    B --> C["Price Events"]
    B --> D["Strategy State"]
    B --> E["Exchange Interface"]
    
    C --- F["Backtesting Mode"]
    C --- G["Live Trading Mode"]
    
    E --> H["Exchange Implementations"]
    H --> I["Coinbase Pro"]
    H --> J["Binance"]
    H --> K["Alpaca"]
    H --> L["Other Exchanges"]
    
    D --> M["Variables Dictionary"]
    D --> N["Symbol Information"]
    D --> O["Time Management"]
```

Sources: [examples/rsi.py](), [examples/golden_cross.py](), [blankly/frameworks/strategy/strategy_state.py]()

## Core Components

### Strategy Class

The `Strategy` class is the main entry point for defining a trading algorithm. It manages the lifecycle of your strategy, including:

- Registering price events
- Managing state
- Connecting to exchange interfaces
- Handling backtesting and live trading

```mermaid
classDiagram
    class Strategy {
        +add_price_event(function, symbol, resolution, init)
        +start()
        +backtest(to, initial_values)
        +time()
    }
    
    class StrategyState {
        +interface
        +variables
        +resolution
        +symbol
        +base_asset
        +quote_asset
        +time
    }
    
    class Interface {
        +market_order()
        +limit_order()
        +history()
        +account
        +cash
    }
    
    Strategy -- StrategyState : creates
    StrategyState -- Interface : provides access to
```

Sources: [examples/rsi.py:31-35](), [examples/golden_cross.py:44-48](), [blankly/frameworks/strategy/strategy_state.py]()

### The Strategy State

The `StrategyState` object is passed to your strategy functions, providing:

1. Access to the exchange interface
2. A variables dictionary for persistent state
3. Symbol information (base and quote assets)
4. Time management (especially important during backtesting)

The state object ensures your strategy maintains context between price events and provides a consistent interface regardless of the execution mode (live or backtesting).

Sources: [blankly/frameworks/strategy/strategy_state.py](), [examples/golden_cross.py:10-16]()

## Creating a Strategy

### Basic Structure

A Blankly strategy consists of three main components:

1. **Initialization function**: Sets up the initial state
2. **Price event function**: Executes on each price update
3. **Strategy setup**: Configures and starts the strategy

Here's the typical pattern:

```python
# 1. Initialization function
def init(symbol, state: StrategyState):
    # Initialize variables that persist between price events
    state.variables['history'] = state.interface.history(symbol, 150, return_as='deque', 
                                                       resolution=state.resolution)['close']
    state.variables['owns_position'] = False

# 2. Price event function
def price_event(price, symbol, state: StrategyState):
    # Add current price to history
    state.variables['history'].append(price)
    
    # Strategy logic
    if some_condition:
        state.interface.market_order(symbol, 'buy', size)
    elif other_condition:
        state.interface.market_order(symbol, 'sell', size)

# 3. Strategy setup
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='1d', init=init)

# Run live or backtest
strategy.start()  # For live trading
# OR
results = strategy.backtest(to='1y', initial_values={'USD': 10000})  # For backtesting
```

Sources: [examples/rsi.py](), [examples/golden_cross.py]()

### The Initialization Function

The `init` function is called once per symbol when the strategy starts. It's responsible for:

1. Setting up initial state variables
2. Loading historical data
3. Initializing any models or indicators

```python
def init(symbol, state: StrategyState):
    # Initialize historical data
    state.variables['history'] = state.interface.history(symbol, 150, return_as='deque',
                                                       resolution=state.resolution)['close']
    # Initialize state tracking
    state.variables['owns_position'] = False
    
    # Optional: Initialize models or other complex objects
    state.variables['model'] = SomeModel()
```

Sources: [examples/rsi.py:20-24](), [examples/golden_cross.py:10-16](), [examples/mlp_model.py:20-29]()

### The Price Event Function

The `price_event` function is called each time a new price is available, at the frequency specified by the `resolution` parameter. This function contains your trading logic:

```python
def price_event(price, symbol, state: StrategyState):
    # Update state with the latest price
    state.variables['history'].append(price)
    
    # Calculate indicators or signals
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    # Trading logic
    if rsi[-1] < 30 and not state.variables['owns_position']:
        # Buy logic
        buy_amount = state.interface.cash / price
        state.interface.market_order(symbol, side='buy', size=buy_amount)
        state.variables['owns_position'] = True
    elif rsi[-1] > 70 and state.variables['owns_position']:
        # Sell logic
        sell_amount = state.interface.account[state.base_asset].available
        state.interface.market_order(symbol, side='sell', size=sell_amount)
        state.variables['owns_position'] = False
```

Sources: [examples/rsi.py:4-17](), [examples/golden_cross.py:19-41]()

## Event-Driven Architecture

Blankly's strategy framework uses an event-driven architecture where price events trigger your strategy's logic. Behind the scenes, this is managed by the `Scheduler` class.

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant Sch as "Scheduler"
    participant PE as "price_event()"
    participant I as "Interface"
    
    S->>Sch: Create scheduler for price_event
    Sch->>Sch: Start timer thread
    
    loop At each interval
        Sch->>I: Get current price
        I-->>Sch: Return price
        Sch->>PE: Call with price data
        PE->>I: Execute orders if needed
        I-->>PE: Order confirmation
    end
```

Sources: [blankly/utils/scheduler.py]()

### Resolution Types

The `resolution` parameter in `add_price_event` determines how frequently your `price_event` function is called:

| Resolution Format | Example | Description |
|-------------------|---------|-------------|
| String with unit  | `'15m'`, `'1h'`, `'1d'` | Time interval with units (s=seconds, m=minutes, h=hours, d=days, w=weeks, M=months, y=years) |
| Integer/Float     | `15`, `3600` | Number of seconds between events |

The scheduler can also be synchronized with time intervals in UTC using the `synced` parameter, ensuring events occur at specific times (e.g., on the hour).

Sources: [blankly/utils/scheduler.py:28-70]()

## Working with Exchange Interfaces

The `StrategyState` object provides access to the exchange interface through `state.interface`. This interface offers a consistent API across different exchanges.

### Common Interface Methods

| Method | Description |
|--------|-------------|
| `market_order(symbol, side, size)` | Place a market order |
| `limit_order(symbol, side, price, size)` | Place a limit order |
| `history(symbol, to, resolution)` | Get historical price data |
| `get_account()` | Get account information |
| `get_products()` | Get available trading pairs |
| `get_price(symbol)` | Get current price |

### Account Properties

| Property | Description |
|----------|-------------|
| `interface.cash` | Available cash balance |
| `interface.account` | Full account information including positions |

Sources: [examples/rsi.py:10-11](), [examples/golden_cross.py:36-40](), [examples/macd.py:49-55]()

## Strategy Examples

### Simple RSI Strategy

This example uses the Relative Strength Index (RSI) indicator to make trading decisions:

```python
def price_event(price, symbol, state: blankly.StrategyState):
    state.variables['history'].append(price)
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    if rsi[-1] < 30 and not state.variables['owns_position']:
        # Buy when RSI is below 30 (oversold)
        buy = blankly.trunc(state.interface.cash/price, 2)
        state.interface.market_order(symbol, side='buy', size=buy)
        state.variables['owns_position'] = True
    elif rsi[-1] > 70 and state.variables['owns_position']:
        # Sell when RSI is above 70 (overbought)
        curr_value = state.interface.account[state.base_asset].available
        state.interface.market_order(symbol, side='sell', size=curr_value)
        state.variables['owns_position'] = False
```

Sources: [examples/rsi.py:4-17]()

### Golden Cross Strategy

This example implements a golden cross strategy that buys when the 50-day moving average crosses above the 200-day moving average:

```python
def price_event(price, symbol, state: StrategyState):
    variables = state.variables
    variables['history'].append(price)

    sma200 = sma(variables['history'], period=200)
    sma50 = sma(variables['history'], period=50)[-len(sma200):]
    diff = sma200 - sma50
    slope_sma50 = (sma50[-1] - sma50[-5]) / 5
    prev_diff = diff[-2]
    curr_diff = diff[-1]
    
    is_cross_up = slope_sma50 > 0 > prev_diff and curr_diff >= 0
    is_cross_down = slope_sma50 < 0 < prev_diff and curr_diff <= 0
    
    if is_cross_up and not variables['owns_position']:
        interface.market_order(symbol, 'buy', int(interface.cash/price))
        variables['owns_position'] = True
    elif is_cross_down and variables['owns_position']:
        interface.market_order(symbol, 'sell', int(interface.account[symbol].available))
        variables['owns_position'] = False
```

Sources: [examples/golden_cross.py:19-41]()

### Machine Learning Strategy

Blankly also supports more advanced strategies using machine learning models:

```python
def price_event(price, symbol, state: StrategyState):
    variables = state.variables
    variables['history'].append(price)
    
    model = variables['model']
    
    # Feature engineering
    rsi_value = rsi(variables['history'], period=14)[-1]
    ma_value = sma(variables['history'], period=50)[-1]
    ma100_value = sma(variables['history'], period=100)[-1]
    
    # Normalize and predict
    features = process_features(rsi_value, ma_value, ma100_value)
    prediction = model.predict_proba(features)[0][1]
    
    # Trade based on prediction
    if prediction > 0.4 and not variables['has_bought']:
        interface.market_order(symbol, 'buy', trunc(interface.cash/price, 8))
        variables['has_bought'] = True
    elif prediction <= 0.4 and variables['has_bought']:
        interface.market_order(symbol, 'sell', interface.account[state.base_asset]['available'])
        variables['has_bought'] = False
```

Sources: [examples/mlp_model.py:32-57]()

## Backtesting Strategies

Backtesting is a critical part of strategy development. Blankly makes it easy to test your strategies on historical data:

```python
# Initialize the strategy
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='1d', init=init)

# Run a backtest
results = strategy.backtest(
    to='1y',                    # Test on the last year of data
    initial_values={'USD': 10000},  # Start with $10,000
    metrics=['sharpe_ratio', 'max_drawdown']  # Optional metrics to calculate
)

# Analyze results
print(results)
```

The key parameters for backtesting are:

| Parameter | Description |
|-----------|-------------|
| `to` | Time period to backtest (e.g., '1y', '6m', '30d') |
| `initial_values` | Starting portfolio values |
| `metrics` | Performance metrics to calculate |

Sources: [examples/rsi.py:40-41](), [examples/golden_cross.py:49](), [examples/macd.py:72]()

## Multi-Symbol Strategies

You can add multiple price events to a single strategy, allowing you to trade multiple assets with the same logic:

```python
# Create a strategy on Alpaca
alpaca = blankly.Alpaca()
strategy = blankly.Strategy(alpaca)

# Add multiple symbols with the same price_event function
strategy.add_price_event(price_event, 'AAPL', resolution='1d', init=init)
strategy.add_price_event(price_event, 'MSFT', resolution='1d', init=init)
strategy.add_price_event(price_event, 'GOOGL', resolution='1d', init=init)

# Backtest across all symbols
results = strategy.backtest(to='1y', initial_values={'USD': 10000})
```

This allows you to easily diversify your strategy across multiple assets.

Sources: [examples/macd.py:64-70](), [examples/golden_cross.py:47-48]()

## Running Strategies Live

To run a strategy live, use the `start()` method instead of `backtest()`:

```python
# Initialize the strategy
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='15m', init=init)

# Start live trading
strategy.start()
```

When running live, the strategy will automatically connect to the exchange, authenticate using your API keys, and execute trades based on your `price_event` function.

For more advanced deployment options, see the [Deployment](#5) section.

Sources: [examples/rsi.py:37-38]()

## Multi-Process Strategies with BlanklyBot

For more advanced use cases, Blankly provides the `BlanklyBot` class that allows running strategies in separate processes:

```mermaid
graph TD
    A["Main Process"] --> B["Portfolio"]
    B --> C["Model 1 (BTC-USD)"]
    B --> D["Model 2 (ETH-USD)"]
    B --> E["Model 3 (AAPL)"]
    
    C --> F["Separate Process"]
    D --> G["Separate Process"]
    E --> H["Separate Process"]
    
    F --> I["Ticker Manager"]
    F --> J["Orderbook Manager"]
    F --> K["Interface"]
```

This approach is useful for:

1. CPU-intensive strategies that need dedicated resources
2. Running multiple independent strategies simultaneously
3. Isolating strategies for better fault tolerance

Sources: [examples/multicore_bot.py](), [blankly/frameworks/multiprocessing/blankly_bot.py]()

## Best Practices

1. **Separate Logic from State**: Keep your trading logic separate from state management by using the `state.variables` dictionary.

2. **Error Handling**: Add error handling to your `price_event` functions to prevent crashes during live trading.

3. **Test Thoroughly**: Always backtest strategies before deploying them live, and test across different market conditions.

4. **Use Reusable Components**: Create reusable functions for indicators and common trading patterns.

5. **Leverage Initialization**: Use the `init` function to load historical data and setup indicators rather than doing it repeatedly in each price event.

6. **Optimize Data Structures**: Use efficient data structures like `deque` for price history to improve performance.

7. **Modularize**: For complex strategies, consider breaking down logic into multiple functions or even separate models.

Sources: [examples/custom_model.py](), [examples/rsi.py](), [examples/mlp_model.py]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/__init__.py](blankly/__init__.py)
- [blankly/exchanges/abc_exchange_websocket.py](blankly/exchanges/abc_exchange_websocket.py)
- [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py](blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade.py](blankly/exchanges/interfaces/paper_trade/paper_trade.py)
- [blankly/exchanges/interfaces/websocket.py](blankly/exchanges/interfaces/websocket.py)
- [blankly/utils/scheduler.py](blankly/utils/scheduler.py)

</details>



The Strategy Framework is the core component of Blankly Finance that provides a structured way to build algorithmic trading strategies. It serves as an abstraction layer between user-defined trading logic and exchange interfaces, enabling developers to create, test, and deploy trading strategies across multiple exchanges using a consistent API.

For information about creating specific strategies using this framework, see [Creating a Strategy](#3.2). For backtesting strategies, see [Backtesting System](#4).

## Architecture Overview

The Strategy Framework uses an event-driven architecture where trading strategies respond to various events such as price updates, orderbook changes, or scheduled intervals. This design allows for reactive trading strategies that can adapt to market conditions in real-time.

```mermaid
classDiagram
    class "Strategy" {
        +StrategyState state
        +price_event(price, symbol, state)
        +orderbook_event(orderbook, symbol, state)
        +schedule(function, interval, synced)
        +backtest(to, initial_values)
        +submit_order(symbol, side, type, size)
    }

    class "StrategyState" {
        +interface
        +variables
        +get_account()
        +get_price(symbol)
        +get_position(symbol)
    }

    class "FuturesStrategy" {
        +FuturesStrategyState state
        +set_leverage(symbol, leverage)
        +get_funding_rate(symbol)
    }

    class "FuturesStrategyState" {
        +get_position_value(symbol)
        +get_pnl(symbol)
    }

    class "Scheduler" {
        +start()
        +stop_scheduler()
        +make_daemon()
    }

    "Strategy" --> "StrategyState" : contains
    "Strategy" --> "Scheduler" : uses
    "Strategy" <|-- "FuturesStrategy" : extends
    "StrategyState" <|-- "FuturesStrategyState" : extends
```

Sources: [blankly/__init__.py:29-31](), [blankly/__init__.py:49-50](), [blankly/utils/scheduler.py:29-141]()

## Core Components

The Strategy Framework consists of the following key components:

| Component | Description | Source |
|-----------|-------------|--------|
| `Strategy` | Main class for defining trading strategies | [blankly/__init__.py:29]() |
| `StrategyState` | Manages the state of a strategy during execution | [blankly/__init__.py:31]() |
| `FuturesStrategy` | Extended version for futures trading | [blankly/__init__.py:49]() |
| `FuturesStrategyState` | State management for futures trading | [blankly/__init__.py:50]() |
| `Scheduler` | Enables scheduling of recurring events | [blankly/utils/scheduler.py:29]() |

Sources: [blankly/__init__.py:29-31](), [blankly/__init__.py:49-50](), [blankly/utils/scheduler.py:29-141]()

## Strategy and StrategyState Classes

The `Strategy` class is the primary interface for defining trading strategies. It provides methods for:

1. Registering event handlers for price updates and orderbook changes
2. Scheduling recurring functions with the `Scheduler`
3. Executing orders across different exchanges
4. Managing strategy state through the `StrategyState` class
5. Running backtests on historical data

The `StrategyState` class maintains the current state of a strategy, including:

1. Account balances and positions
2. Open orders and their status
3. Custom strategy variables defined by the user
4. Access to current market prices and historical data

Sources: [blankly/__init__.py:29-31]()

## Event-Driven Architecture

The Strategy Framework follows an event-driven architecture where strategies react to different types of events:

```mermaid
graph TD
    A["User Strategy"] --> B["Strategy Class"]
    B --> C["Event Handlers"]
    C --> D["Price Events"]
    C --> E["Orderbook Events"]
    C --> F["Scheduled Events"]
    
    G["Scheduler"] --> F
    
    B --> H["Exchange Interface"]
    H --> I["Order Execution"]
    H --> J["Account Information"]
    H --> K["Market Data"]
    
    L["Data Streams"] --> D
    L --> E
```

The three main types of events in the Strategy Framework are:

1. **Price Events**: Triggered when price updates are received from the exchange
2. **Orderbook Events**: Triggered when the orderbook changes
3. **Scheduled Events**: Triggered at regular intervals defined by the `Scheduler`

Sources: [blankly/__init__.py:29-31](), [blankly/utils/scheduler.py:29-141]()

## Scheduler System

The `Scheduler` class is a key component that enables scheduled events in the Strategy Framework. It runs functions at specified intervals and can be synchronized with UTC time.

```python
# Example of how a Scheduler might be used in a strategy
scheduler = Scheduler(
    function=self.rebalance_portfolio,
    interval="1h",  # Run every hour
    synced=True,    # Align with UTC hours (run at XX:00:00)
    portfolio_id=1  # Custom argument passed to the function
)
```

Key features of the `Scheduler` include:

1. **Flexible Interval Specification**: Accept intervals as seconds or human-readable strings (e.g., "5m", "1h", "1d")
2. **UTC Synchronization**: Align executions with specific time boundaries
3. **Thread Management**: Handle background execution and cleanup
4. **Custom Arguments**: Pass additional arguments to the scheduled function

Sources: [blankly/utils/scheduler.py:29-141]()

## Futures Trading Support

For futures trading, the Strategy Framework provides specialized classes:

1. **FuturesStrategy**: Extends the base `Strategy` class with futures-specific functionality
2. **FuturesStrategyState**: Extends `StrategyState` with futures-specific state management

These classes interact with futures exchange interfaces like `BinanceFutures` and `FTXFutures` to provide features such as:

- Setting leverage on positions
- Accessing funding rates
- Managing futures-specific order types
- Tracking unrealized PnL

Sources: [blankly/__init__.py:47-50]()

## Integration with Data Streams

The Strategy Framework integrates with various data stream managers to provide access to real-time market data:

```mermaid
graph TD
    A["Strategy"] --> B["Data Stream Managers"]
    B --> C["TickerManager"]
    B --> D["OrderbookManager"]
    B --> E["GeneralManager"]
    
    C --> F["Exchange Websockets"]
    D --> F
    E --> F
    
    F --> G["Event Callbacks"]
    G --> H["Price Events in Strategy"]
    G --> I["Orderbook Events in Strategy"]
```

The Strategy Framework uses these managers to register callbacks for different types of market data, which then trigger the appropriate event handlers in the strategy.

Sources: [blankly/__init__.py:35-37](), [blankly/exchanges/interfaces/websocket.py:29-163]()

## Integration with Paper Trading and Backtesting

The Strategy Framework integrates seamlessly with the paper trading and backtesting systems:

1. **Paper Trading**: Uses the `PaperTrade` class to simulate trading without real capital
2. **Backtesting**: Allows testing strategies on historical data

This integration is crucial for strategy development, as it allows developers to test their strategies without financial risk before deploying them with real capital.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Strategy" as S
    participant "BacktestController" as B
    participant "PaperTradeInterface" as P
    participant "Exchange" as E
    
    U->>S: Define strategy(price_event, orderbook_event)
    U->>S: strategy.backtest(to="1y")
    S->>B: Initialize backtest
    B->>P: Create paper trading environment
    
    loop For each time point in historical data
        B->>E: Get historical price
        E-->>B: Return price
        B->>S: Execute price_event with current price
        S->>P: Submit orders (if strategy logic triggers)
        P->>P: Update simulated account state
    end
    
    B->>S: Return backtest results
    S->>U: Display performance metrics
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade.py:23-70](), [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py:7-26]()

## Workflow Example

A typical workflow using the Strategy Framework involves:

1. **Defining a Strategy**: Subclass the `Strategy` class and define event handlers
2. **Implementing Logic**: Implement trading logic in the event handlers
3. **Backtesting**: Test the strategy on historical data
4. **Paper Trading**: Test the strategy with simulated trading
5. **Deployment**: Deploy the strategy for live trading

This workflow allows for iterative development and testing of trading strategies before risking real capital.

Sources: [blankly/__init__.py:29-31](), [blankly/__init__.py:49-50]()

---

# Page: Creating a Strategy

# Creating a Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/frameworks/multiprocessing/blankly_bot.py](blankly/frameworks/multiprocessing/blankly_bot.py)
- [blankly/frameworks/strategy/strategy_state.py](blankly/frameworks/strategy/strategy_state.py)
- [blankly/utils/scheduler.py](blankly/utils/scheduler.py)
- [examples/custom_model.py](examples/custom_model.py)
- [examples/golden_cross.py](examples/golden_cross.py)
- [examples/macd.py](examples/macd.py)
- [examples/mlp_model.py](examples/mlp_model.py)
- [examples/multicore_bot.py](examples/multicore_bot.py)
- [examples/rsi.py](examples/rsi.py)

</details>



This document provides a practical guide to creating and implementing trading strategies using the Blankly Finance framework. It covers the fundamental components of a strategy, how to define price events, manage state, and implement trading logic. For information about the overall strategy framework architecture, see [Strategy Framework](#3.1), and for example implementations, see [Example Strategies](#3.3).

## Strategy Fundamentals

In Blankly, a strategy is a collection of price event handlers that execute trading logic at specified intervals for different trading symbols. The strategy framework abstracts away the complexities of connecting to exchanges, handling data, and managing orders, allowing you to focus on your trading logic.

### Key Components of a Strategy

```mermaid
graph TD
    A["Exchange Object"] --> B["Strategy Object"]
    B --> C["Price Events"]
    C --> D["Init Function"]
    C --> E["Price Event Function"]
    E --> F["Trading Logic"]
    F --> G["Orders"]
    D --> H["State Initialization"]
    
    subgraph "Strategy Framework Components"
        B
        C
        D["Init Function (setup)"]
        E["Price Event Function (logic)"]
        H["State Variables"]
    end
```

Sources: examples/rsi.py, examples/golden_cross.py, examples/macd.py

## Creating a Basic Strategy

The typical workflow for creating a strategy involves:

1. Creating an exchange object
2. Initializing a Strategy object with the exchange
3. Defining initialization and price event functions
4. Adding price events to the strategy
5. Running the strategy (backtest or live)

```mermaid
classDiagram
    class Strategy {
        +add_price_event()
        +backtest()
        +start()
        +time()
        +interface
    }
    
    class StrategyState {
        +interface
        +variables
        +resolution
        +symbol
        +base_asset
        +quote_asset
        +time()
    }
    
    class Interface {
        +market_order()
        +limit_order()
        +history()
        +account
        +cash
    }
    
    Strategy --> StrategyState: creates
    StrategyState --> Interface: provides access to
    
    class PriceEvent {
        function(price, symbol, state)
    }
    
    class InitFunction {
        function(symbol, state)
    }
    
    Strategy --> PriceEvent: schedules
    Strategy --> InitFunction: calls once
```

Sources: blankly/frameworks/strategy/strategy_state.py, examples/golden_cross.py

### Basic Strategy Structure

Here's a minimal structure for creating a strategy:

1. **Initialize Exchange**:
   ```python
   exchange = blankly.CoinbasePro()  # Or other supported exchanges
   ```

2. **Create Strategy**:
   ```python
   strategy = blankly.Strategy(exchange)
   ```

3. **Define Init Function**:
   ```python
   def init(symbol, state: blankly.StrategyState):
       # Initialize strategy state
       state.variables['history'] = state.interface.history(
           symbol, to=150, return_as='deque', resolution=state.resolution)['close']
       state.variables['owns_position'] = False
   ```

4. **Define Price Event Function**:
   ```python
   def price_event(price, symbol, state: blankly.StrategyState):
       # Implement trading logic
       # Use state.interface to place orders
   ```

5. **Add Price Event**:
   ```python
   strategy.add_price_event(price_event, symbol='BTC-USD', resolution='1d', init=init)
   ```

6. **Run or Backtest**:
   ```python
   # For backtesting:
   results = strategy.backtest(to='1y', initial_values={'USD': 10000})
   
   # For live trading:
   strategy.start()
   ```

Sources: examples/rsi.py, examples/golden_cross.py, examples/macd.py

## Understanding Strategy State

The `StrategyState` object is passed to both your init and price event functions, providing access to:

- **Interface**: For placing orders and accessing account information
- **Variables**: A dictionary for storing strategy-specific state
- **Symbol Information**: Details about the trading pair
- **Time**: Access to the current time (automatically adjusted during backtesting)

### Working with State Variables

State variables are used to maintain the state of your strategy across multiple price events:

```python
# In init function:
state.variables['history'] = state.interface.history(...)
state.variables['owns_position'] = False

# In price event function:
state.variables['history'].append(price)
if condition and not state.variables['owns_position']:
    # Buy logic
    state.variables['owns_position'] = True
```

Sources: blankly/frameworks/strategy/strategy_state.py, examples/rsi.py

## Implementing Price Event Functions

The price event function is the core of your trading strategy. It receives:

- **price**: The current price of the asset
- **symbol**: The trading symbol (e.g., 'BTC-USD')
- **state**: The StrategyState object

A typical price event function:

1. Updates internal state with the latest price
2. Calculates indicators or signals
3. Makes trading decisions based on those signals
4. Executes orders through the interface

### Example: RSI Strategy

```python
def price_event(price, symbol, state: blankly.StrategyState):
    state.variables['history'].append(price)
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    if rsi[-1] < 30 and not state.variables['owns_position']:
        # Buy when RSI is below 30
        buy = blankly.trunc(state.interface.cash/price, 2)
        state.interface.market_order(symbol, side='buy', size=buy)
        state.variables['owns_position'] = True
    elif rsi[-1] > 70 and state.variables['owns_position']:
        # Sell when RSI is above 70
        curr_value = state.interface.account[state.base_asset].available
        state.interface.market_order(symbol, side='sell', size=curr_value)
        state.variables['owns_position'] = False
```

Sources: examples/rsi.py

## The Scheduler System

Behind the scenes, price events are managed by Blankly's Scheduler system. The scheduler:

1. Runs your price event functions at specified intervals (resolution)
2. Synchronizes with the exchange's time intervals if requested
3. Handles errors gracefully to ensure your strategy continues running

```mermaid
sequenceDiagram
    participant Strategy
    participant Scheduler
    participant PriceEvent
    
    Strategy->>Scheduler: Create(price_event, interval="1d")
    Scheduler->>Scheduler: Calculate interval in seconds
    
    loop Every interval
        Scheduler->>PriceEvent: Execute(price, symbol, state)
        PriceEvent-->>Scheduler: Return
        Scheduler->>Scheduler: Wait for next interval
    end
```

Sources: blankly/utils/scheduler.py

## Advanced Strategy Patterns

### Multi-Symbol Strategies

You can monitor and trade multiple symbols with the same strategy by adding multiple price events:

```python
strategy.add_price_event(price_event, 'BTC-USD', resolution='1d', init=init)
strategy.add_price_event(price_event, 'ETH-USD', resolution='1d', init=init)
```

Sources: examples/macd.py

### Integrating Machine Learning Models

Blankly allows seamless integration of machine learning models into trading strategies:

```python
def init(symbol, state: blankly.StrategyState):
    # Train your model and store in state
    state.variables['model'] = MLPClassifier().fit(x_train, y_train)
    state.variables['history'] = state.interface.history(...)
    
def price_event(price, symbol, state: blankly.StrategyState):
    # Use model for predictions
    features = prepare_features(state.variables['history'])
    prediction = state.variables['model'].predict_proba(features)[0][1]
    
    # Make trading decisions based on prediction
    if prediction > threshold:
        # Buy logic
    else:
        # Sell logic
```

Sources: examples/mlp_model.py

### Custom Model Integration

You can integrate external models and scripts into your Blankly strategy:

```python
def init(symbol, state: blankly.StrategyState):
    # Initialize external models
    state.variables['decision_model'] = OrderDecisionModel(symbol)
    state.variables['pricing_model'] = OrderPricingModel(symbol)
    
def price_event(price, symbol, state: blankly.StrategyState):
    # Use external models for trading decisions
    decision = state.variables['decision_model'](symbol)
    # Execute trades based on model output
```

Sources: examples/custom_model.py

## Backtesting vs. Live Trading

Blankly provides the same API for backtesting and live trading, allowing seamless transition between the two:

### Backtesting

```python
results = strategy.backtest(
    to='1y',                  # Backtest period
    initial_values={'USD': 10000},  # Initial portfolio values
)
```

### Live Trading

```python
strategy.start()  # Start the strategy live
```

The backtesting process:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController
    participant PaperTradeInterface
    
    User->>Strategy: strategy.backtest(to='1y')
    Strategy->>BackTestController: Initialize backtest
    BackTestController->>PaperTradeInterface: Create simulation environment
    
    loop For each historical price point
        BackTestController->>Strategy: Execute price_event with historical price
        Strategy->>PaperTradeInterface: Place orders (if any)
        PaperTradeInterface->>PaperTradeInterface: Simulate order execution
        BackTestController->>BackTestController: Update portfolio value
    end
    
    BackTestController->>Strategy: Return backtest results
    Strategy->>User: Display performance metrics
```

Sources: examples/rsi.py, examples/golden_cross.py, examples/macd.py

## Strategy Best Practices

1. **Initialize properly**: Always download sufficient historical data in your init function for indicators to work correctly.

2. **Handle edge cases**: Ensure your strategy handles situations like insufficient funds, failed orders, and missing data.

3. **Use state variables wisely**: Store all strategy state in `state.variables` to ensure proper functioning during backtesting and live trading.

4. **Separate logic from execution**: Consider separating signal generation from order execution for cleaner code.

5. **Test thoroughly**: Always backtest strategies extensively before deploying to live trading.

## Summary

Creating a strategy in Blankly Finance involves:

1. Setting up exchange objects
2. Creating a Strategy instance
3. Defining initialization and price event functions
4. Adding price events with appropriate symbols and resolutions
5. Either backtesting or starting live trading

This modular approach allows you to focus on your trading logic while the framework handles the complexities of exchange interactions, data management, and execution.

---

# Page: Example Strategies

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/frameworks/multiprocessing/blankly_bot.py](blankly/frameworks/multiprocessing/blankly_bot.py)
- [blankly/frameworks/strategy/strategy_state.py](blankly/frameworks/strategy/strategy_state.py)
- [examples/custom_model.py](examples/custom_model.py)
- [examples/golden_cross.py](examples/golden_cross.py)
- [examples/macd.py](examples/macd.py)
- [examples/mlp_model.py](examples/mlp_model.py)
- [examples/multicore_bot.py](examples/multicore_bot.py)
- [examples/rsi.py](examples/rsi.py)

</details>



This page provides a collection of example strategies included in the Blankly Finance framework to help users understand how to implement different trading approaches. These examples demonstrate how to create various types of trading strategies, from technical indicator-based approaches to machine learning models, using the Blankly framework.

For information about creating your own strategies from scratch, see [Creating a Strategy](#3.2).

## Strategy Structure Overview

All strategies in Blankly follow a consistent structure that includes initialization, event handling, and execution components. This structure makes it easy to develop, test, and deploy trading strategies across different markets and exchanges.

```mermaid
flowchart TD
    subgraph "Strategy Structure"
        A["init() function"] --> B["StrategyState initialization"]
        B --> C["Historical data setup"]
        B --> D["Strategy variables setup"]
        
        E["price_event() function"] --> F["Process new price data"]
        F --> G["Apply trading logic"]
        G --> H["Execute trades via interface"]
        
        I["Strategy execution"] --> J["strategy.backtest()"]
        I --> K["strategy.start()"]
    end
```

Sources: [examples/rsi.py](), [examples/golden_cross.py](), [examples/macd.py]()

A Blankly strategy typically consists of:

1. An `init()` function that sets up the initial state, including historical data and variables
2. A `price_event()` function that processes new price data and executes trading logic
3. Strategy execution through either backtesting or live trading

## Technical Indicator Strategies

Blankly includes several example strategies based on common technical indicators. These strategies demonstrate how to use Blankly's built-in indicator functions and strategy framework.

### RSI Strategy

The RSI (Relative Strength Index) strategy is a momentum oscillator that measures the speed and change of price movements. The example implementation uses overbought and oversold conditions to generate buy and sell signals.

```mermaid
flowchart TD
    A["price_event()"] --> B["Append price to history"]
    B --> C["Calculate RSI"]
    C --> D{"RSI < 30 and\nnot owns_position?"}
    D -->|Yes| E["Buy"]
    D -->|No| F{"RSI > 70 and\nowns_position?"}
    F -->|Yes| G["Sell"]
    F -->|No| H["Hold"]
```

Sources: [examples/rsi.py]()

Key elements of the RSI strategy:
- Tracks price history in a deque data structure
- Calculates RSI using Blankly's indicator function: `blankly.indicators.rsi()`
- Buys when RSI is below 30 (oversold)
- Sells when RSI is above 70 (overbought)
- Tracks position state in `state.variables['owns_position']`

The implementation in [examples/rsi.py:4-17]() shows how to implement the price event function, while [examples/rsi.py:20-24]() shows the initialization function.

### Golden Cross Strategy

The Golden Cross strategy is based on moving average crossovers, specifically when a shorter-term moving average crosses above a longer-term moving average.

```mermaid
flowchart TD
    A["price_event()"] --> B["Append price to history"]
    B --> C["Calculate SMA200 and SMA50"]
    C --> D["Calculate diff = SMA200 - SMA50"]
    D --> E["Calculate SMA50 slope"]
    E --> F{"Is cross up and\nnot owns_position?"}
    F -->|Yes| G["Buy"]
    F -->|No| H{"Is cross down and\nowns_position?"}
    H -->|Yes| I["Sell"]
    H -->|No| J["Hold"]
```

Sources: [examples/golden_cross.py]()

Key elements of the Golden Cross strategy:
- Calculates 50-day and 200-day simple moving averages using `sma()` function
- Determines crossovers by comparing the difference between the SMAs
- Considers the slope of the SMA50 to confirm trend direction
- Defines cross up as: `slope_sma50 > 0 > prev_diff and curr_diff >= 0`
- Defines cross down as: `slope_sma50 < 0 < prev_diff and curr_diff <= 0`

The implementation can be found in [examples/golden_cross.py:10-41]().

### MACD Strategy

The MACD (Moving Average Convergence Divergence) strategy uses the relationship between the MACD line and its signal line to generate trading signals.

```mermaid
flowchart TD
    A["price_event()"] --> B["Append price to history"]
    B --> C["Calculate MACD, Signal, Histogram"]
    C --> D["Calculate MACD slope"]
    D --> E{"Is cross up?"}
    E -->|Yes| F["Buy with 40% of available cash"]
    E -->|No| G{"Is cross down and\nhas bought?"}
    G -->|Yes| H["Sell entire position"]
    G -->|No| I["Hold"]
```

Sources: [examples/macd.py]()

Key elements of the MACD strategy:
- Uses Blankly's MACD indicator function with configurable periods
- Calculates MACD slope to confirm trend direction
- Defines cross up as: `slope_macd > 0 and curr_macd >= curr_signal_macd > prev_macd`
- Defines cross down as: `slope_macd < 0 and curr_macd <= curr_signal_macd < prev_macd`
- Uses position sizing (40% of available cash) for buy orders
- Can be applied to multiple symbols simultaneously

The implementation can be found in [examples/macd.py:27-56](), with period configurations at [examples/macd.py:10-12]().

## Machine Learning Strategies

Blankly makes it easy to integrate machine learning models into trading strategies. The framework provides examples of how to incorporate ML models for making trading decisions.

### MLP Model Strategy

The Multi-Layer Perceptron (MLP) example demonstrates how to train a neural network model and use it for trading decisions.

```mermaid
flowchart TD
    subgraph "init()"
        A["Create and train MLP model"] --> B["Store model in state.variables"]
        B --> C["Initialize historical data"]
    end
    
    subgraph "price_event()"
        D["Append new price to history"] --> E["Prepare feature inputs"]
        E --> F["Scale features"]
        F --> G["Get model prediction"]
        G --> H{"prediction > 0.4?"}
        H -->|Yes| I["Buy if not already bought"]
        H -->|No| J["Sell if currently holding"]
    end
```

Sources: [examples/mlp_model.py]()

Key elements of the MLP strategy:
- Trains a scikit-learn MLPClassifier in the `init()` function
- Uses RSI and different moving averages as features
- Scales features using MinMaxScaler
- Makes trading decisions based on the probability output of the model
- Buys when prediction probability is greater than 0.4
- Sells when prediction probability is less than or equal to 0.4

The implementation includes:
- Model training: [examples/mlp_model.py:20-27]()
- Feature preparation and prediction: [examples/mlp_model.py:32-48]()
- Trading logic: [examples/mlp_model.py:51-57]()

## Custom Model Integration

Blankly allows for easy integration of external models and custom logic into the strategy framework. The custom model example demonstrates how to incorporate your own models.

```mermaid
flowchart TD
    subgraph "Strategy Framework"
        A["StrategyState"] --> B["interface"]
        A --> C["variables"]
        C --> D["Custom Models"]
    end
    
    subgraph "Custom Models"
        E["OrderDecisionModel"] --> G["Make buy/sell/hold decision"]
        F["OrderPricingModel"] --> H["Determine order size"]
    end
    
    G --> I["Trading Decision"]
    H --> J["Order Execution"]
    I --> J
```

Sources: [examples/custom_model.py]()

The custom model example demonstrates:
- How to initialize custom models in the `init()` function
- How to store model instances in `state.variables`
- How to call model methods in the `price_event()` function
- A separation of concerns between decision making and order sizing

In the example, two hypothetical models are used:
1. `OrderDecisionModel` - Determines whether to buy, sell, or hold
2. `OrderPricingModel` - Determines the size of the order

The implementation pattern can be found in [examples/custom_model.py:13-39]().

## Multi-core Bot Strategies

For more computationally intensive strategies, Blankly provides a multi-core bot framework that allows strategies to run on separate processes.

```mermaid
classDiagram
    class BlanklyBot {
        +ticker_manager: TickerManager
        +orderbook_manager: OrderbookManager
        +interface: ABCExchangeInterface
        +direct_calls: ExchangeAPI
        +setup_process()
        +main(args)
        +get_state()
        +update_state(key, value)
    }
    
    class Bot {
        +main(args)
        +price_event(tick)
    }
    
    BlanklyBot <|-- Bot
    
    class Portfolio {
        +append_model(model, symbol, args)
        +start_models(symbol)
        +get_full_state(symbol)
    }
    
    Portfolio --> Bot : manages
```

Sources: [examples/multicore_bot.py](), [blankly/frameworks/multiprocessing/blankly_bot.py]()

The multi-core bot framework provides:
- Separate processes for computationally intensive tasks
- Inter-process state management
- Access to real-time market data through ticker and orderbook managers
- Consistent interface for trading across exchanges

Key components in the example:
1. `BlanklyBot` - Base class that provides process management and state sharing
2. `Bot` - Custom implementation that defines the strategy logic
3. `Portfolio` - Manages bot instances and their processes

The implementation includes:
- Bot definition: [examples/multicore_bot.py:10-45]()
- Portfolio setup and model management: [examples/multicore_bot.py:53-60]()
- Main process interaction with bot state: [examples/multicore_bot.py:66-70]()

## The StrategyState Class

The `StrategyState` class plays a central role in all Blankly strategies, providing consistent access to trading interfaces, time information, and strategy variables.

```mermaid
classDiagram
    class StrategyState {
        +interface: Interface
        +variables: AttributeDict
        +resolution: int
        +symbol: str
        +base_asset: str
        +quote_asset: str
        +time: float
        +append_bar(history_reference, new_bar)
    }
    
    StrategyState --> "1" Interface : provides access to
    StrategyState --> "1" AttributeDict : stores variables in
```

Sources: [blankly/frameworks/strategy/strategy_state.py]()

Key properties and methods:
- `interface` - Provides access to the exchange interface for trading operations
- `variables` - An AttributeDict that stores strategy-specific variables
- `resolution` - The time resolution for price data (e.g., '1d', '1h')
- `symbol` - The trading pair or symbol being traded
- `base_asset` - The base asset of the trading pair (e.g., 'BTC' in 'BTC-USD')
- `quote_asset` - The quote asset of the trading pair (e.g., 'USD' in 'BTC-USD')
- `time` - The current time (automatically adjusted during backtesting)
- `append_bar()` - Helper method to append new bars to historical data

The `StrategyState` is passed to both the `init()` and `price_event()` functions, allowing strategies to maintain state between price events and access trading functionality through the interface.

## Summary

Blankly Finance provides a diverse range of example strategies that demonstrate how to implement different trading approaches using the framework. These examples serve as valuable templates for developing your own strategies, whether they're based on technical indicators, machine learning models, or custom logic.

Key takeaways:
- All strategies follow a consistent structure with initialization and price event functions
- The `StrategyState` provides access to trading interfaces and maintains strategy variables
- Technical indicator strategies can be implemented using Blankly's built-in indicator functions
- Machine learning models can be easily integrated into the strategy framework
- Custom models and logic can be incorporated for more advanced strategies
- Multi-core bot framework is available for computationally intensive strategies

These examples can be extended and combined to create more complex trading strategies suited to your specific trading goals and market conditions.

---

# Page: Backtesting System

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py](blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py](blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)
- [examples/settings.json](examples/settings.json)

</details>



The Backtesting System in Blankly Finance provides a comprehensive framework for simulating trading strategies using historical market data. It allows developers to test and evaluate their trading algorithms across different market conditions without risking real capital. The system accurately models order execution, account balances, fee structures, and market behavior to deliver realistic simulation results.

For information about analyzing backtest results specifically, see [Analyzing Backtest Results](#4.4).

## Core Architecture

The backtesting system consists of several interconnected components that work together to create a realistic trading simulation environment.

```mermaid
graph TD
    A["Strategy"] --> B["BackTestController"]
    B --> C["PaperTradeInterface"]
    C --> D["LocalAccount"]
    B --> E["Historical Price Data"]
    B --> F["Event Processing"]
    B --> G["BacktestResult"]
    G --> H["Performance Metrics"]
    
    subgraph "Core Backtesting"
        B
        C
        G
    end
    
    subgraph "Data Management"
        E
        F
    end
    
    subgraph "Account Simulation"
        D
    end
    
    subgraph "Analysis"
        H
    end
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-152](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-37](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-23](), [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-25]()

### Key Components

#### BackTestController

The `BackTestController` class is the central orchestrator of the backtesting process, responsible for:
- Managing historical price data
- Simulating the passage of time
- Triggering strategy execution at appropriate time steps
- Tracking account value and calculating performance metrics
- Processing events in chronological order

```mermaid
classDiagram
    class ABCBacktestController {
        <<abstract>>
    }
    
    class BackTestController {
        +prices: dict
        +events: list
        +traded_account_values: list
        +time: float
        +interface: PaperTradeInterface
        +sync_prices()
        +add_prices()
        +add_custom_prices()
        +add_custom_events()
        +advance_time_and_price_index()
        +sleep()
        +value_account()
        +run()
    }
    
    ABCBacktestController <|-- BackTestController
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-229]()

#### PaperTradeInterface

The `PaperTradeInterface` class simulates a trading interface by:
- Maintaining virtual account balances through a `LocalAccount` instance
- Processing market and limit orders without executing real trades
- Simulating order execution based on historical prices
- Tracking order history for later analysis and reporting

```mermaid
classDiagram
    class ABCExchangeInterface {
        <<abstract>>
        +market_order()
        +limit_order()
        +cancel_order()
        +get_price()
        +get_account()
    }
    
    class ExchangeInterface {
        +get_exchange_type()
        +get_products()
    }
    
    class BacktestingWrapper {
        +time()
        +receive_time()
        +receive_price()
        +backtesting: bool
    }
    
    class PaperTradeInterface {
        +paper_trade_orders: list
        +canceled_orders: list
        +executed_orders: list
        +local_account: LocalAccount
        +traded_assets: list
        +evaluate_limits()
        +override_local_account()
    }
    
    ABCExchangeInterface <|-- ExchangeInterface
    ExchangeInterface <|-- PaperTradeInterface
    BacktestingWrapper <|-- PaperTradeInterface
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-178]()

#### LocalAccount

The `LocalAccount` class manages the simulated trading account:
- Tracks available and held balances for each asset
- Validates trades based on available funds
- Updates account state after trades are executed
- Supports margin trading and shorting where configured

Sources: [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-227]()

#### BacktestResult

The `BacktestResult` class provides a container for comprehensive backtest results:
- Account history and returns data
- Performance metrics
- Trade details
- Methods for analyzing and visualizing results

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199]()

## Backtesting Process Flow

The complete backtesting process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController as BTC
    participant PaperTradeInterface as PTI
    participant LocalAccount
    
    User->>Strategy: strategy.backtest(to="1y")
    Strategy->>BTC: run()
    
    BTC->>BTC: Load backtest preferences
    BTC->>BTC: sync_prices()
    BTC->>BTC: parse_events()
    
    BTC->>PTI: Set initial account values
    PTI->>LocalAccount: Initialize account
    
    Note over BTC: Set initial time to user_start
    
    loop For each time step until user_stop
        BTC->>BTC: advance_time_and_price_index()
        BTC->>PTI: receive_time(current_time)
        BTC->>PTI: receive_price(symbol, price)
        
        BTC->>Strategy: Execute price events
        Strategy->>PTI: Place orders (if strategy logic triggers)
        
        alt If limit orders exist
            PTI->>PTI: evaluate_limits()
        end
        
        BTC->>BTC: value_account()
        BTC->>BTC: sleep(time_increment)
    end
    
    BTC->>BTC: Calculate performance metrics
    BTC->>Strategy: Return BacktestResult
    Strategy->>User: Return BacktestResult
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-792](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:208-326]()

### Initialization

When starting a backtest, the system:

1. Loads backtest preferences from configuration file
2. Initializes the `BackTestController` with the strategy model
3. Sets up the `PaperTradeInterface` with initial account values
4. Synchronizes historical price data for all requested symbols
5. Parses any custom events to be triggered during the backtest

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-846]()

### Historical Data Management

The backtesting system handles historical data through several sophisticated mechanisms:

1. **Caching**: Downloaded historical data is cached to disk for future use
2. **Split Detection**: The system intelligently detects which data ranges need to be downloaded versus which can be loaded from cache
3. **Custom Data Integration**: Support for custom price readers, event readers, and tick readers
4. **Data Synchronization**: All data is synchronized to ensure consistency during the simulation

```mermaid
graph TD
    A["add_prices()"] --> B["__add_prices()"]
    B --> C["__check_user_time_bounds()"]
    
    D["run()"] --> E["sync_prices()"]
    E --> F["parse_identifiers()"]
    F --> G["sort_identifiers()"]
    
    E --> H["split()"]
    H --> I["Check if data needs to be downloaded"]
    I -->|"Yes"| J["Download from exchange"]
    I -->|"No"| K["Read from cache"]
    
    J --> L["Merge and sort data"]
    K --> L
    
    M["add_custom_prices()"] --> N["Add PriceReader data"]
    O["add_custom_events()"] --> P["Add EventReader data"]
    Q["add_tick_events()"] --> R["Add TickReader data"]
    
    N --> L
    P --> S["parse_events()"]
    R --> S
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:276-491](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-579]()

### Order Execution Simulation

The system realistically simulates order execution through the `PaperTradeInterface`:

1. **Market Orders**: Executed immediately at the current simulated price
2. **Limit Orders**: Added to a queue and executed when price conditions are met
3. **Stop Loss Orders**: Similar to limit orders but with different execution conditions
4. **Order Management**: Tracking of pending, executed, and canceled orders

The system also simulates:
- Transaction fees based on exchange fee structures
- Order size and price constraints from exchange rules
- Account balance updates after order execution

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:208-468](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:485-625]()

## Performance Metrics

The backtesting system calculates a comprehensive set of financial performance metrics using functions in `blankly/exchanges/interfaces/paper_trade/metrics.py` and `blankly/metrics/portfolio.py`.

| Metric | Description | Function |
|--------|-------------|----------|
| CAGR | Compound Annual Growth Rate | `metrics.cagr()` |
| Cumulative Returns | Total percentage return | `metrics.cum_returns()` |
| Sortino Ratio | Risk-adjusted return focusing on downside risk | `metrics.sortino()` |
| Sharpe Ratio | Risk-adjusted return using standard deviation | `metrics.sharpe()` |
| Calmar Ratio | Return relative to maximum drawdown | `metrics.calmar()` |
| Volatility | Standard deviation of returns | `metrics.volatility()` |
| Maximum Drawdown | Largest peak-to-trough decline | `metrics.max_drawdown()` |
| Beta | Correlation with benchmark | `metrics.beta()` |
| Value at Risk (VaR) | Potential loss at given confidence level | `metrics.var()` |
| Conditional VaR (CVaR) | Expected loss beyond VaR | `metrics.cvar()` |

Sources: [blankly/exchanges/interfaces/paper_trade/metrics.py:23-104](), [blankly/metrics/portfolio.py:27-102]()

## Configuration

The backtesting system is configured through several settings in the backtest preferences file:

```json
{
  "settings": {
    "use_price": "close",
    "quote_account_value_in": "USD",
    "benchmark_symbol": "SPY",
    "show_tickers_with_zero_delta": true,
    "show_progress_during_backtest": true,
    "cache_location": "./price_caches",
    "continuous_caching": true,
    "simulate_margin": true,
    "global_shorting": false
  }
}
```

Key settings:
- `use_price`: Which price point to use (open, high, low, close)
- `quote_account_value_in`: The currency used for account valuation
- `benchmark_symbol`: Symbol to use as performance benchmark
- `cache_location`: Where to store cached price data
- `simulate_margin`: Whether to simulate margin trading
- `global_shorting`: Whether to enable shorting across all assets

Sources: [examples/settings.json:1-49](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-846]()

## Usage Examples

### Basic Backtest

```python
from blankly import Alpaca, Strategy

def price_event(price, symbol, state):
    # Simple strategy logic
    if price > state.variables["previous_price"]:
        state.interface.market_order(symbol, "buy", 1)
    else:
        state.interface.market_order(symbol, "sell", 1)
    state.variables["previous_price"] = price

def init(symbol, state):
    state.variables["previous_price"] = 0

# Create exchange and strategy
exchange = Alpaca()
strategy = Strategy(exchange)
strategy.add_price_event(price_event, "SPY", resolution="1d", init=init)

# Run backtest
results = strategy.backtest(to="1y", initial_values={"USD": 10000})
print(results)
```

### Risk On/Risk Off Strategy Example

Below is an example of a more complex strategy that switches between leveraged ETFs and treasury bonds based on market conditions:

```python
def compare_price_event(prices, symbols, state):
    # Calculate 60-day returns for risk assessment
    state.variables['cum_return_BND_60'] = cum_returns(state.variables['BND_history'][-60],
                                                      state.variables['BND_history'][-1])
    state.variables['cum_return_BIL_60'] = cum_returns(state.variables['BIL_history'][-60],
                                                      state.variables['BIL_history'][-1])

    # If bonds outperform T-bills -> risk-on mode
    if state.variables['cum_return_BND_60'] > state.variables['cum_return_BIL_60']:
        # Sell treasury bonds, buy leveraged S&P 500
        curr_value_IEF = trunc(state.interface.account['IEF'].available, 2)
        if curr_value_IEF > 0:
            state.interface.market_order(symbol='IEF', side='sell', size=curr_value_IEF)
            
        # Buy leveraged ETF with available cash
        price = state.variables['UPRO_history'][-1]
        size = trunc(state.interface.cash / price, 2)
        if size > 0:
            state.interface.market_order(symbol='UPRO', side='buy', size=size)
    else:
        # Risk-off mode: sell leveraged ETF, buy treasury bonds
        curr_value_UPRO = trunc(state.interface.account['UPRO'].available, 2)
        if curr_value_UPRO > 0:
            state.interface.market_order(symbol='UPRO', side='sell', size=curr_value_UPRO)
            
        # Buy treasury bonds with available cash
        price = state.variables['IEF_history'][-1]
        size = trunc(state.interface.cash / price, 2)
        if size > 0:
            state.interface.market_order(symbol='IEF', side='buy', size=size)
```

Sources: [examples/leveragedSPY.py:7-50]()

### Analyzing Results

```python
# Get account history
history = results.get_account_history()

# Get performance metrics
metrics = results.get_metrics()
print(f"Sharpe Ratio: {metrics['sharpe']['value']}")
print(f"Max Drawdown: {metrics['max_drawdown']['value']}%")

# Resample account value to different intervals
daily_values = results.resample_account("Account Value (USD)", "1d")

# Plot returns using Python visualization libraries
import matplotlib.pyplot as plt
plt.plot(history['time'], history['Account Value (USD)'])
plt.title('Backtest Performance')
plt.xlabel('Time')
plt.ylabel('Account Value ($)')
plt.show()
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:41-68](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:141-176]()

## Advanced Features

### Custom Data Integration

The backtesting system provides APIs for integrating custom data sources:

```python
from blankly.data.data_reader import PriceReader, EventReader

# Add custom price data
price_reader = PriceReader()
price_reader.add_prices("BTC-USD", my_dataframe)
controller.add_custom_prices(price_reader)

# Add custom events
event_reader = EventReader()
event_reader.add_events("news", news_dataframe)
controller.add_custom_events(event_reader)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:535-542]()

### Time Simulation Control

The backtesting system provides fine-grained control over time simulation:

1. **Resolution Control**: Set the granularity of time steps through the `resolution` parameter
2. **Time Range Control**: Define the backtest period using `to`, `start_date`, and `stop_date` parameters
3. **Event Timing**: Custom events can be scheduled at specific times during the backtest

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-542](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:762-776]()

### Multiple Asset Simulation

The system can simultaneously simulate trading across multiple assets:

1. **Multi-Symbol Backtesting**: Test strategies that trade across multiple symbols
2. **Arbitrage Strategies**: Test strategies that exploit price differences between assets
3. **Portfolio Rebalancing**: Test portfolio allocation and rebalancing strategies

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:600-691]()

## Integration with Blankly Framework

The backtesting system integrates seamlessly with the broader Blankly framework:

```mermaid
graph TD
    A["Strategy Class"] --> B["Backtesting System"]
    A --> C["Live Trading"]
    
    B --> D["BackTestController"]
    D --> E["PaperTradeInterface"]
    
    C --> F["Exchange Interface"]
    C --> G["Websocket Managers"]
    
    E -. "Implements same API" .-> F
    
    B --> H["BacktestResult"]
    H --> I["Metrics"]
    H --> J["Visualization"]
    
    K["Model Deployment"] -. "Uses same Strategy" .-> A
```

Key integration points:
- The `Strategy` class provides a unified interface for both backtesting and live trading
- The `PaperTradeInterface` implements the same API as live exchange interfaces, allowing strategies to function identically in both environments
- Models developed and backtested can be deployed directly to live trading without code changes
- The backtesting system shares data handling components with the rest of the framework

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-57](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-764]()

## Conclusion

The Blankly Finance backtesting system provides a robust and flexible framework for simulating trading strategies with high fidelity. By accurately modeling market conditions, order execution, and account management, it enables traders and developers to thoroughly test their strategies before deploying them to live markets. The system's integration with the broader Blankly framework ensures a seamless transition from strategy development to live deployment.

---

# Page: Backtesting Controller

# Backtesting Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)

</details>



The Backtesting Controller is a core component of Blankly's backtesting system that orchestrates the process of testing trading strategies against historical data. It handles the simulation of time passing, manages price and event data, executes strategy logic at appropriate times, and tracks account performance throughout the simulation. For information about paper trading functionality, see [Paper Trading](#4.2), and for analyzing backtest results, see [Analyzing Backtest Results](#4.4).

## Purpose and Responsibilities

The Backtesting Controller has several key responsibilities:

- Managing historical price data and events
- Simulating the passage of time
- Executing strategy logic on historical data
- Tracking account performance throughout the backtest
- Calculating performance metrics
- Generating visualizations and backtest results

At a high level, the controller acts as the "time machine" for your strategy - allowing you to see how it would have performed in the past under specific market conditions.

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-164]()

## System Architecture

The Backtesting Controller sits at the center of the backtesting process, coordinating between the user's strategy, historical data sources, and the paper trading interface that simulates trades.

```mermaid
classDiagram
    class BackTestController {
        +run()
        +sleep()
        +add_prices()
        +value_account()
        +format_account_data()
        +advance_time_and_price_index()
    }
    class ABCBacktestController {
        <<abstract>>
    }
    class PaperTradeInterface {
        +market_order()
        +limit_order()
        +get_price()
        +receive_price()
    }
    class BacktestResult {
        +get_account_history()
        +get_returns()
        +get_metrics()
    }
    class Strategy {
        +backtest()
        +add_price_event()
    }
    
    ABCBacktestController <|-- BackTestController
    BackTestController --> PaperTradeInterface: uses
    BackTestController --> BacktestResult: produces
    Strategy --> BackTestController: invokes
    PaperTradeInterface --> BackTestController: reports to
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-802](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199]()

## Backtesting Process Flow

The following diagram illustrates the typical flow of the backtesting process:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant BackTestController
    participant PaperTradeInterface
    participant DataSource

    User->>Strategy: strategy.backtest(to='1y')
    Strategy->>BackTestController: run(args, exchange, initial_values)
    BackTestController->>DataSource: sync_prices()
    DataSource-->>BackTestController: historical price data
    BackTestController->>BackTestController: parse_events()
    
    BackTestController->>PaperTradeInterface: initialize with initial_account_values
    
    loop For each time step
        BackTestController->>BackTestController: advance_time_and_price_index()
        BackTestController->>PaperTradeInterface: receive_time(current_time)
        BackTestController->>PaperTradeInterface: receive_price(symbol, price)
        BackTestController->>Strategy: execute callbacks
        Strategy->>PaperTradeInterface: place orders
        PaperTradeInterface->>PaperTradeInterface: simulate order execution
        BackTestController->>BackTestController: value_account()
    end
    
    BackTestController->>BackTestController: calculate metrics
    BackTestController-->>Strategy: return BacktestResult
    Strategy-->>User: return BacktestResult
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-1902]()

## Key Methods and Functionality

### Adding Price Data

Before running a backtest, you need to add historical price data for the assets you're trading:

```python
controller.add_prices(
    symbol="BTC-USD",
    resolution="1d",
    to="1y"  # Get 1 year of data up to now
)

# Or with specific date range
controller.add_prices(
    symbol="BTC-USD",
    resolution="1h",
    start_date="2021-01-01",
    stop_date="2021-12-31"
)
```

The controller also supports custom data sources through:
- `add_custom_prices()`: Add price data from a custom reader
- `add_custom_events()`: Add custom events data (news, etc.)
- `add_tick_events()`: Add tick-by-tick data

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-543]()

### Running a Backtest

The main entry point for backtesting is the `run()` method:

```python
result = controller.run(
    args,
    exchange,
    initial_account_values,
    backtest_settings_path
)
```

This method:
1. Sets up the backtesting environment
2. Loads historical data
3. Simulates the passage of time
4. Tracks account performance
5. Returns a `BacktestResult` object with performance metrics

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-1902]()

### Time Simulation

The controller simulates the passage of time through the `sleep()` method:

```python
controller.sleep(seconds)
```

This advances the simulation time and triggers updates to prices and execution of strategy logic.

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:763-776]()

### Account Valuation

Throughout the backtest, the controller tracks account performance:

```python
controller.value_account()
```

This calculates the current value of all assets in the account, which is later used to compute performance metrics.

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:778-791]()

## Data Management

The controller manages several types of data:

1. **Price Data**: Historical OHLCV (Open, High, Low, Close, Volume) data for each asset
2. **Events**: Time-based events like news announcements or funding rate changes
3. **Account State**: Current holdings and valuations
4. **Trades**: Record of all executed trades

The data is organized chronologically and processed in sequence during the backtest.

```mermaid
graph TD
    A["Data Sources"] --> B["Price Data"]
    A --> C["Events Data"]
    
    B --> D["BackTestController"]
    C --> D
    
    D --> E["sync_prices()"]
    D --> F["parse_events()"]
    
    E --> G["Prices Dictionary"]
    F --> H["Events List"]
    
    G --> I["advance_time_and_price_index()"]
    H --> I
    
    I --> J["Strategy Logic"]
    J --> K["PaperTradeInterface"]
    
    K --> L["Orders"]
    L --> M["Account State"]
    
    M --> N["value_account()"]
    N --> O["Account History"]
    
    O --> P["BacktestResult"]
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:275-491](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:600-683]()

## Backtest Results and Metrics

After completion, the backtest generates a `BacktestResult` object containing:

1. Account history
2. Trade history
3. Performance metrics
4. Custom user callback results

The following performance metrics are calculated:

| Metric | Description |
|--------|-------------|
| CAGR | Compound Annual Growth Rate |
| Cumulative Returns | Total percentage return |
| Sortino Ratio | Risk-adjusted return using downside deviation |
| Sharpe Ratio | Risk-adjusted return using standard deviation |
| Calmar Ratio | Return relative to maximum drawdown |
| Volatility | Standard deviation of returns |
| Maximum Drawdown | Largest peak-to-trough decline |
| Value at Risk (VaR) | Potential loss at a given confidence level |
| Conditional VaR (CVaR) | Expected loss beyond VaR |

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199](), [blankly/exchanges/interfaces/paper_trade/metrics.py:18-105]()

## Usage Example

Below is an example of a strategy using the backtesting system:

```python
from blankly import Alpaca, Strategy

def price_event(prices, symbols, state):
    # Trading logic here
    pass

def init(symbols, state):
    # Initialize strategy state
    pass

# Create exchange and strategy
exchange = Alpaca()
strategy = Strategy(exchange)

# Add price event
strategy.add_price_event(price_event, "SPY", resolution="1d", init=init)

# Run backtest
results = strategy.backtest(to="2y", initial_values={"USD": 10000})
print(results)
```

Under the hood, the Strategy object creates and configures a BackTestController to run the backtest.

Sources: [examples/leveragedSPY.py:1-79]()

## Integration with Paper Trading

The Backtesting Controller works closely with the Paper Trading Interface, which simulates the execution of orders without actually placing them on a real exchange. The Paper Trading Interface:

1. Maintains a simulated account state
2. Processes market and limit orders
3. Evaluates limit orders against historical prices
4. Reports trade executions back to the controller

For more details on the Paper Trading system, see [Paper Trading](#4.2).

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:40-41]()

## Cache Management

To improve performance, the Backtesting Controller implements a caching system for historical price data:

1. Downloaded price data is cached to disk
2. Subsequent backtest runs can reuse cached data
3. The controller manages cache validation and updates

The cache location and other settings can be configured in the `backtest.json` configuration file.

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:324-461]()

## Practical Considerations

When using the Backtesting Controller, keep these considerations in mind:

1. **Data Resolution**: Higher resolution data (1m vs 1d) leads to more accurate but slower backtests
2. **Look-ahead Bias**: The controller prevents accessing future data to avoid unrealistic results
3. **Quote Currency**: Set the `quote_account_value_in` setting to match your base currency
4. **Initial Account**: Configure realistic starting capital for meaningful results
5. **Benchmark Comparison**: Use the `benchmark_symbol` setting to compare against a market benchmark

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:844-853]()

---

# Page: Paper Trading

# Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py](blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py](blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)
- [examples/settings.json](examples/settings.json)

</details>



Paper trading in the Blankly Finance framework provides a simulated trading environment that allows developers to test their algorithmic trading strategies without risking real capital. The system handles order execution, account management, price simulation, and more to create a realistic trading experience.

For information about how paper trading fits into the backtesting system, see [Backtesting System](#4) and [Backtesting Controller](#4.1).

## Architecture Overview

Paper trading in Blankly is built as a wrapper around real exchange interfaces. This design allows strategies to be developed against the paper trading environment and later deployed to live exchanges without code changes.

### Paper Trading Component Architecture

```mermaid
classDiagram
    class "ABCExchangeInterface" {
        <<abstract>>
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
        +cancel_order()
    }
    
    class "ExchangeInterface" {
        +init_exchange()
        +get_calls()
    }
    
    class "PaperTradeInterface" {
        -paper_trade_orders[]
        -canceled_orders[]
        -executed_orders[]
        -traded_assets[]
        +start_paper_trade_watchdog()
        +evaluate_limits()
        +market_order()
        +limit_order()
        +cancel_order()
        +get_account()
    }
    
    class "LocalAccount" {
        -local_account
        +trade_local()
        +test_trade()
        +get_accounts()
        +get_account()
        +update_available()
        +update_hold()
    }
    
    class "BacktestingWrapper" {
        +backtesting_time()
        +time()
        +receive_time()
        +receive_price()
        +receive_price_cache()
    }
    
    "ABCExchangeInterface" <|-- "ExchangeInterface"
    "ExchangeInterface" <|-- "PaperTradeInterface"
    "BacktestingWrapper" <|-- "PaperTradeInterface"
    "PaperTradeInterface" *-- "LocalAccount" : uses
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-47](), [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-36]()

## Core Functionality

The paper trading system has several key components working together:

### PaperTradeInterface

The `PaperTradeInterface` class provides the main interface for paper trading. It inherits from both `ExchangeInterface` and `BacktestingWrapper`, allowing it to simulate trading while maintaining the same API as real exchanges.

```mermaid
flowchart TD
    A["Strategy Code"] --> B["PaperTradeInterface"]
    B -- "Wraps" --> C["Real Exchange Interface"]
    B -- "Uses" --> D["LocalAccount"]
    
    subgraph "Paper Trading System"
        B
        D
        E["Order Tracking"]
        F["Limit Order Watchdog Thread"]
    end
    
    B -- "Maintains" --> E
    B -- "Starts" --> F
    F -- "Evaluates" --> E
    
    C -- "Price Data" --> B
    D -- "Balance Checks" --> B
    B -- "Updates" --> D
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:37-59](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:157-181]()

Key features of the `PaperTradeInterface`:

1. **Order Management**: Tracks pending, executed, and canceled orders
2. **Account Simulation**: Maintains a simulated trading account with balances
3. **Price Simulation**: Uses real market data from the wrapped exchange
4. **Limit Order Evaluation**: Periodically checks limit orders against current prices

### LocalAccount Management

The `LocalAccount` class tracks the simulated account balances and provides methods for:

- Validating trades against available funds
- Executing trades by updating balances
- Managing funds on hold for open orders
- Supporting shorting and margin trading (when enabled)

```
LocalAccount Structure:
- Accounts Dictionary: {"BTC": {"available": 1.2, "hold": 0.5}, "USD": {"available": 5000, "hold": 0}, ...}
- Methods for updating balances
- Trade validation logic
```

Sources: [blankly/exchanges/interfaces/paper_trade/local_account/trade_local.py:25-228]()

## Order Processing System

The paper trading interface supports different order types that are executed in ways that simulate real exchange behavior:

### Market Orders

When a market order is placed:

1. The system checks if sufficient funds are available in the `LocalAccount`
2. The order is executed immediately at the current price
3. Account balances are updated accordingly, including calculating and applying fees
4. The order is added to the executed orders list

### Limit Orders

Limit orders follow a more complex flow:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PTI as "PaperTradeInterface"
    participant LA as "LocalAccount"
    participant Watch as "Watchdog Thread"
    
    User->>PTI: limit_order(symbol, side, price, size)
    PTI->>LA: test_trade(check if funds available)
    LA-->>PTI: Validation result
    
    alt Validation passes
        PTI->>LA: Update available/hold balances
        PTI->>PTI: Add to paper_trade_orders array
        
        loop Every 10 seconds or during backtesting
            Watch->>PTI: evaluate_limits()
            PTI->>PTI: Check each pending limit order
            
            alt Price conditions met
                PTI->>LA: Execute trade
                PTI->>PTI: Update order status to "done"
                PTI->>PTI: Add to executed_orders
            end
        end
    else Validation fails
        PTI-->>User: Raise InvalidOrder exception
    end
```

Sources: [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:485-625](), [blankly/exchanges/interfaces/paper_trade/paper_trade_interface.py:208-328]()

## Integration with Backtesting

The paper trading system can be used both for real-time simulation and for backtesting with historical data:

### Time Control

When used for backtesting, the `BacktestingWrapper` functionality in the `PaperTradeInterface` allows it to:

1. Receive timestamps from the `BackTestController`
2. Update prices based on historical data at those timestamps
3. Evaluate limit orders at each time step

### Backtest Result Generation

After a backtest completes, a `BacktestResult` object is generated, containing:

- Account value history over time
- Trade history and execution details
- Performance metrics (Sharpe ratio, Sortino ratio, CAGR, maximum drawdown, etc.)
- Visual charts and figures (when supported)

The metrics calculation is handled by dedicated functions in the metrics module:

```
Key Metrics:
- CAGR (Compound Annual Growth Rate)
- Cumulative Returns
- Sortino Ratio
- Sharpe Ratio
- Calmar Ratio
- Maximum Drawdown
- Volatility
- Value at Risk (VaR)
- Conditional Value at Risk (CVaR)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199](), [blankly/exchanges/interfaces/paper_trade/metrics.py:19-105](), [blankly/metrics/portfolio.py:27-102]()

## Configuration Options

Paper trading behavior can be customized through the `settings.json` file:

| Setting | Description | Default |
|---------|-------------|---------|
| `auto_truncate` | Automatically truncate values to match exchange precision | `true` |
| `global_shorting` | Enable shorting across all exchanges | `false` |
| `simulate_margin` | Simulate margin trading | `true` |
| `paper.price_source` | Source for price data (`"api"` or `"websocket"`) | `"api"` |

For exchange-specific settings, such as Alpaca's shorting capability:

```json
"alpaca": {
  "enable_shorting": true
}
```

Sources: [examples/settings.json:1-49]()

## Usage Example

Here's how to use paper trading with a strategy:

```python
# Create an exchange and wrap it with paper trading
exchange = Alpaca()  # This creates a paper trading interface by default

# Create a strategy with the paper trading exchange
strategy = Strategy(exchange)

# Define your strategy logic
def price_event(price, symbol, state):
    # Your trading logic here
    # Use state.interface to place orders, which will be paper trades
    
# Add your price event and start the strategy or run a backtest
strategy.add_price_event(price_event, "SPY", resolution="1d")

# For backtesting with paper trading
results = strategy.backtest(to="2y", initial_values={"USD": 10000})
```

Sources: [examples/leveragedSPY.py:64-78]()

## How Paper Trading Works in Backtesting

When using paper trading for backtesting, the system follows these steps:

```mermaid
flowchart TD
    A["BackTestController.run()"] --> B["Initialize PaperTradeInterface"]
    B --> C["Load Historical Data"]
    C --> D["Set Initial Account Values"]
    
    D --> E["Start Backtest Loop"]
    
    subgraph "For Each Time Step"
        E --> F["Update Current Time"]
        F --> G["Update Prices at Current Time"]
        G --> H["Execute Strategy Price Events"]
        H --> I["Evaluate Limit Orders"]
        I --> J["Value Account"]
        J --> K["Move to Next Time Step"]
        K -.-> F
    end
    
    subgraph "Order Execution"
        H --> L["Market Orders Execute Immediately"]
        I --> M["Limit Orders Execute When Conditions Met"]
    end
    
    K --> N["Generate BacktestResult"]
    N --> O["Calculate Performance Metrics"]
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-799](), [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:762-777]()

The key advantage of this approach is that it allows strategies to be developed and tested in a simulated environment using the same code that would be used in production. When ready, the strategy can be deployed to live exchanges without any code changes.

---

# Page: Working with Historical Data

# Working with Historical Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/data/__init__.py](blankly/data/__init__.py)
- [blankly/data/data_reader.py](blankly/data/data_reader.py)
- [blankly/data/templates/__init__.py](blankly/data/templates/__init__.py)
- [blankly/exchanges/interfaces/paper_trade/abc_backtest_controller.py](blankly/exchanges/interfaces/paper_trade/abc_backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)

</details>



This document explains how to work with historical data in the Blankly Finance framework. Historical data is essential for backtesting trading strategies, performing market analysis, and making informed trading decisions. This page focuses on loading, formatting, and utilizing historical price and event data for backtesting purposes.

For information about analyzing the results after running backtests, see [Analyzing Backtest Results](#4.4).

## Data Types and Readers

Blankly supports various types of historical data through specialized reader classes that can parse different data formats.

```mermaid
classDiagram
    class DataReader {
        <<abstract>>
        +data
        +_check_length()
        +_write_dataset()
    }
    
    class PriceReader {
        +__init__(file_path, symbol)
        +prices_info
        +_guess_resolutions()
    }
    
    class TickReader {
        +__init__(file_path, symbol)
    }
    
    class EventReader {
        +__init__(event_type, events)
    }
    
    class JsonEventReader {
        +__init__(file_path)
    }
    
    class FundingRateEventReader {
        +__init__(symbol, start, stop, interface)
    }
    
    DataReader <|-- PriceReader
    DataReader <|-- TickReader
    DataReader <|-- EventReader
    EventReader <|-- JsonEventReader
    EventReader <|-- FundingRateEventReader
```

Sources: [blankly/data/data_reader.py](). 

### Supported Data Types

| Data Type | Description | Reader Class |
|-----------|-------------|--------------|
| OHLCV Data | Price history with Open, High, Low, Close, and Volume | `PriceReader` |
| Tick Data | Granular price updates with timestamp and price | `TickReader` |
| Event Data | Non-price events like news or announcements | `JsonEventReader` |
| Funding Rate Data | Funding rates for futures trading | `FundingRateEventReader` |

## Data Formats

Blankly supports multiple formats for historical data:

### OHLCV CSV Format
```
time,open,high,low,close,volume
1609459200,29000,29100,28900,29100,100
1609462800,29100,29200,29000,29200,200
1609466400,29200,29300,29100,29300,300
```

### OHLCV JSON Format
```json
{
    "BTC-USD": {
        "time": [1609459200, 1609462800, 1609466400],
        "open": [29000, 29100, 29200],
        "high": [29100, 29200, 29300],
        "low": [28900, 29000, 29100],
        "close": [29100, 29200, 29300],
        "volume": [100, 200, 300]
    }
}
```

### Event JSON Format
```json
{
    "news": {
        "time": [1609459200, 1609462800],
        "data": ["News event 1", "News event 2"]
    }
}
```

Sources: [blankly/data/__init__.py:20-49]() and [blankly/data/data_reader.py:152-240]()

## Historical Data Flow in Backtesting

The following diagram illustrates how historical data flows through the Blankly backtesting system:

```mermaid
graph TD
    A["Strategy"] --> B["BackTestController"]
    B --> C["add_prices()"]
    B --> D["add_custom_prices()"]
    B --> E["add_custom_events()"]
    B --> F["add_tick_events()"]
    
    G["CSV/JSON/DataFrame"] --> H["PriceReader"]
    I["Event JSON"] --> J["JsonEventReader"]
    K["Tick CSV"] --> L["TickReader"]
    
    H --> D
    J --> E
    L --> F
    
    C --> M["sync_prices()"]
    D --> M
    E --> N["parse_events()"]
    F --> N
    
    M --> O["Price Cache"]
    N --> P["Events List"]
    
    O --> Q["advance_time_and_price_index()"]
    P --> Q
    
    Q --> R["BacktestResult"]
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:152-796]()

## Adding Historical Data to Backtests

The `BackTestController` provides several methods for adding historical data to a backtest:

### Adding Price Data

You can add price data directly to the backtest engine using the `add_prices` method:

```python
# Using specific date range
strategy.backtest_controller.add_prices(
    symbol="BTC-USD",
    resolution="1h",
    start_date="2021-01-01",
    stop_date="2021-12-31"
)

# Using relative time period
strategy.backtest_controller.add_prices(
    symbol="BTC-USD",
    resolution="1h",
    to="1y"  # Data for the past year
)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:493-533]()

### Using Custom Price Data

For custom price data from files or DataFrames, use the `add_custom_prices` method with a `PriceReader`:

```python
from blankly.data import PriceReader

# Create a price reader for CSV data
price_reader = PriceReader("path/to/btc_prices.csv", "BTC-USD")

# Add to backtest
strategy.backtest_controller.add_custom_prices(price_reader)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:535-536]()

### Adding Event Data

For event data, use the `add_custom_events` method with a `JsonEventReader`:

```python
from blankly.data import JsonEventReader

# Create an event reader
event_reader = JsonEventReader("path/to/events.json")

# Add to backtest
strategy.backtest_controller.add_custom_events(event_reader)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:538-539]()

### Adding Tick Data

For tick data, use the `add_tick_events` method with a `TickReader`:

```python
from blankly.data import TickReader

# Create a tick reader
tick_reader = TickReader("path/to/btc_ticks.csv", "BTC-USD")

# Add to backtest
strategy.backtest_controller.add_tick_events(tick_reader)
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:541-542]()

## Using Historical Data in Strategies

Within your strategy, you can access historical data using the `history` method of the interface object.

### Initializing Historical Data

It's common to initialize historical data in the `init` function of your strategy:

```python
def init(symbols, state: StrategyState):
    # Download historical data for each symbol
    for symbol in symbols:
        history_name = f"{symbol}_history"
        state.variables[history_name] = state.interface.history(
            symbol, 
            to=150,  # Get 150 periods
            return_as='deque',  # Store as a deque for efficient updates
            resolution=state.resolution
        )['close']
```

Sources: [examples/leveragedSPY.py:52-61]()

### Using Historical Data for Decision Making

In your price event function, you can use historical data for calculations and decision making:

```python
def price_event(price, symbol, state: StrategyState):
    # Update history with new price
    state.variables[f"{symbol}_history"].append(price)
    
    # Calculate metrics using historical data
    short_ma = sum(list(state.variables[f"{symbol}_history"])[-20:]) / 20
    long_ma = sum(list(state.variables[f"{symbol}_history"])[-50:]) / 50
    
    # Make trading decisions based on historical analysis
    if short_ma > long_ma:
        # Buy logic
        cash = state.interface.cash
        size = cash / price
        state.interface.market_order(symbol, 'buy', size)
    elif short_ma < long_ma and state.interface.account[symbol].available > 0:
        # Sell logic
        size = state.interface.account[symbol].available
        state.interface.market_order(symbol, 'sell', size)
```

### Real Example: Leveraged SPY Strategy

The following example from the Blankly repository calculates cumulative returns over a 60-day period to determine market conditions and make trading decisions:

```python
def compare_price_event(prices, symbols, state: StrategyState):
    # Keep track of price history for all symbols
    for symbol in symbols:
        history_name = f"{symbol}_history"
        state.variables[history_name].append(prices[symbol])
    
    # Calculate 60-day cumulative returns
    state.variables['cum_return_BND_60'] = cum_returns(
        state.variables['BND_history'][-60],
        state.variables['BND_history'][-1]
    )
    state.variables['cum_return_BIL_60'] = cum_returns(
        state.variables['BIL_history'][-60],
        state.variables['BIL_history'][-1]
    )
    
    # Make trading decisions based on returns comparison
    if state.variables['cum_return_BND_60'] > state.variables['cum_return_BIL_60']:
        # Market is doing well - trade leveraged S&P 500
        # Trading logic here
    else:
        # Market is shaky - trade treasury bonds
        # Trading logic here
```

Sources: [examples/leveragedSPY.py:7-50]()

## Working with BacktestResult

After running a backtest, you get a `BacktestResult` object that provides several methods for analyzing historical data:

```mermaid
classDiagram
    class BacktestResult {
        +history_and_returns: dict
        +metrics: dict
        +trades: dict
        +history: dict
        +quote_currency: str
        +start_time: float
        +stop_time: float
        +figures: list
        +get_account_history()
        +get_returns()
        +get_resampled_account()
        +resample_account(symbol, interval)
        +get_quantstats_metrics()
    }
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199]()

### Available Methods

| Method | Description |
|--------|-------------|
| `get_account_history()` | Returns a DataFrame with historical account values |
| `get_returns()` | Returns a DataFrame with period returns |
| `get_resampled_account()` | Returns a DataFrame with resampled account values |
| `resample_account(symbol, interval)` | Resamples account data to a specific interval |
| `get_quantstats_metrics()` | Returns metrics calculated using quantstats (if installed) |

Example usage:

```python
# Run backtest
results = strategy.backtest(to='1y', initial_values={'USD': 10000})

# Get account history
account_history = results.get_account_history()

# Get returns
returns = results.get_returns()

# Resample account to daily intervals
daily_account = results.resample_account('BTC-USD', '1d')
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:41-141]()

## Metrics Calculation

Blankly provides a metrics module for calculating various performance metrics using historical data:

```mermaid
graph TD
    A["BacktestResult"] --> B["Metrics Calculation"]
    B --> C["cagr()"]
    B --> D["cum_returns()"]
    B --> E["sortino()"]
    B --> F["sharpe()"]
    B --> G["calmar()"]
    B --> H["volatility()"]
    B --> I["var()"]
    B --> J["cvar()"]
    B --> K["max_drawdown()"]
```

Sources: [blankly/exchanges/interfaces/paper_trade/metrics.py:41-104]() and [blankly/metrics/portfolio.py:27-102]()

## Time Intervals and Resolutions

Blankly uses time intervals for specifying periods of historical data and resolutions for specifying the granularity:

- **Time Intervals**: Can be specified as strings (e.g., "1h", "1d", "1y") or as seconds
- **Resolutions**: The granularity of the data (e.g., "1m" for 1-minute intervals, "1h" for 1-hour intervals)

The `time_interval_to_seconds` utility converts string time intervals to seconds:

```python
from blankly.utils.time_builder import time_interval_to_seconds

# Convert "1h" to seconds
seconds = time_interval_to_seconds("1h")  # 3600 seconds

# Convert "1d" to seconds
seconds = time_interval_to_seconds("1d")  # 86400 seconds
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:505]()

## Example: Complete Strategy Using Historical Data

Here's a complete example of a strategy that uses historical data for a simple moving average crossover:

```python
from blankly import Strategy, StrategyState, Alpaca
import numpy as np

def init(symbols, state: StrategyState):
    # Initialize variables
    state.variables['short_period'] = 20
    state.variables['long_period'] = 50
    
    # Get historical data
    for symbol in symbols:
        # Get close prices for the past 'long_period' periods
        state.variables[f'{symbol}_history'] = state.interface.history(
            symbol, 
            to=state.variables['long_period'], 
            return_as='deque',
            resolution=state.resolution
        )['close']

def price_event(price, symbol, state: StrategyState):
    # Update history with new price
    state.variables[f'{symbol}_history'].append(price)
    
    # Calculate moving averages
    short_data = list(state.variables[f'{symbol}_history'])[-state.variables['short_period']:]
    long_data = list(state.variables[f'{symbol}_history'])[-state.variables['long_period']:]
    
    short_ma = np.mean(short_data)
    long_ma = np.mean(long_data)
    
    # Trading logic
    curr_value = state.interface.account[symbol].available
    
    if short_ma > long_ma and curr_value == 0:
        # Buy signal
        cash = state.interface.cash
        size = cash / price
        state.interface.market_order(symbol, 'buy', size)
    elif short_ma < long_ma and curr_value > 0:
        # Sell signal
        state.interface.market_order(symbol, 'sell', curr_value)

# Create and run the strategy
exchange = Alpaca()
strategy = Strategy(exchange)
strategy.add_price_event(price_event, 'SPY', resolution='1d', init=init)

# Backtest
results = strategy.backtest(to='2y', initial_values={'USD': 10000})
print(results)
```

This strategy:
1. Initializes by downloading historical data for calculating moving averages
2. Updates the historical data with each new price
3. Calculates short and long-term moving averages
4. Buys when the short-term average crosses above the long-term average
5. Sells when the short-term average crosses below the long-term average

Sources: Based on the understanding of [examples/leveragedSPY.py:7-78]() and [blankly/exchanges/interfaces/paper_trade/backtest_controller.py]()

---

By following the approaches outlined in this document, you can effectively work with historical data in the Blankly Finance framework for backtesting your trading strategies.

---

# Page: Analyzing Backtest Results

# Analyzing Backtest Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [blankly/exchanges/interfaces/paper_trade/backtest/__init__.py](blankly/exchanges/interfaces/paper_trade/backtest/__init__.py)
- [blankly/exchanges/interfaces/paper_trade/backtest/format_platform_result.py](blankly/exchanges/interfaces/paper_trade/backtest/format_platform_result.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_controller.py](blankly/exchanges/interfaces/paper_trade/backtest_controller.py)
- [blankly/exchanges/interfaces/paper_trade/backtest_result.py](blankly/exchanges/interfaces/paper_trade/backtest_result.py)
- [blankly/exchanges/interfaces/paper_trade/metrics.py](blankly/exchanges/interfaces/paper_trade/metrics.py)
- [blankly/metrics/portfolio.py](blankly/metrics/portfolio.py)
- [examples/leveragedSPY.py](examples/leveragedSPY.py)

</details>



## Purpose and Scope

This document explains how to effectively analyze the results of backtests conducted using the Blankly Finance framework. It covers retrieving backtest data, interpreting performance metrics, and visualizing strategy performance. For information about running backtests, see [Backtesting System](#4) and [Working with Historical Data](#4.3).

## BacktestResult Object Overview

After running a backtest using Blankly's strategy framework, you receive a `BacktestResult` object that encapsulates all data and metrics from your backtest. This object is the foundation for all post-backtest analysis.

```mermaid
classDiagram
    class BacktestResult {
        +history_and_returns: dict
        +metrics: dict
        +user_callbacks: dict
        +exchange: str
        +trades: dict
        +history: dict
        +quote_currency: str
        +start_time: float
        +stop_time: float
        +figures: list
        +get_account_history()
        +get_returns()
        +get_resampled_account()
        +get_user_callback_results()
        +get_metrics()
        +resample_account()
        +get_quantstats_metrics()
        +to_dict()
    }
```

The `BacktestResult` is populated with comprehensive data about your strategy's performance including:
- Historical account values
- Returns calculations
- All executed trades
- Performance metrics
- Time series data

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:23-199](). [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:794-800]()

## Accessing Backtest Data

### Basic Results Access

```python
# Run a backtest and store results
results = strategy.backtest(to='2y', initial_values={'USD': 10000})

# Print standard metrics overview
print(results)
```

The default string representation of `BacktestResult` provides a compact overview of the most important metrics and data.

### Detailed Data Access Methods

```mermaid
flowchart TD
    A["BacktestResult"] --> B["get_account_history()"]
    A --> C["get_returns()"]
    A --> D["get_resampled_account()"]
    A --> E["get_metrics()"]
    A --> F["get_user_callback_results()"]
    
    B --> G["DataFrame with account\nvalue time series"]
    C --> H["DataFrame with returns\ncalculations"]
    D --> I["DataFrame with resampled\naccount values"]
    E --> J["Dictionary of performance\nmetrics"]
    F --> K["Dictionary of user-defined\ncallback results"]
```

Each access method returns specific data in a pandas DataFrame or dictionary format for further analysis:

```python
# Access account history (returns pandas DataFrame)
account_history = results.get_account_history()

# Access return calculations (returns pandas DataFrame)
returns = results.get_returns()

# Access calculated metrics (returns dictionary)
metrics = results.get_metrics()

# Access trades executed during backtest
trades = results.trades
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:41-54](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:178-199]()

## Key Performance Metrics

The `BacktestResult` object calculates and provides access to numerous financial performance metrics. These metrics help evaluate the quality of your strategy's performance.

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| CAGR | Compound Annual Growth Rate | Higher is better. Shows annualized growth rate of your strategy. |
| Cumulative Returns | Total percentage return over the backtest period | Higher is better. Total return achieved. |
| Sortino Ratio | Return divided by downside deviation | Higher is better. Measures return adjusted for downside risk. |
| Sharpe Ratio | Return divided by standard deviation | Higher is better. Measures risk-adjusted return. |
| Calmar Ratio | Return divided by maximum drawdown | Higher is better. Measures return relative to drawdown risk. |
| Maximum Drawdown | Largest peak-to-trough decline | Lower is better. Shows worst-case historical loss. |
| Volatility | Standard deviation of returns | Lower generally better. Measures return fluctuation. |
| Variance | Variance of returns | Lower generally better. Another measure of risk. |
| VaR (Value at Risk) | Potential loss at a given confidence level | Lower is better. Estimates potential loss. |
| CVaR (Conditional VaR) | Expected loss when losses exceed VaR | Lower is better. Measures tail risk. |
| Beta | Correlation with benchmark multiplied by ratio of volatilities | Depends on strategy. Measures market exposure. |

```python
# Access individual metrics
sharpe = results.get_metrics()['sharpe']['value']
max_drawdown = results.get_metrics()['max_drawdown']['value']
cagr = results.get_metrics()['cagr']['value']
```

Sources: [blankly/exchanges/interfaces/paper_trade/metrics.py:41-105](), [blankly/metrics/portfolio.py:27-102](), [blankly/exchanges/interfaces/paper_trade/backtest/format_platform_result.py:170-186]()

## Analyzing Returns Distribution

Understanding the distribution of returns helps assess risk and reliability of your strategy.

```mermaid
flowchart TD
    A["Returns Analysis"] --> B["Metrics-Based Analysis"]
    A --> C["Visual Analysis"]
    A --> D["Resampling & Comparison"]
    
    B --> E["Sharpe, Sortino, Calmar\nMaximum Drawdown"]
    C --> F["Returns Histogram\nDrawdown Curve"]
    D --> G["Different Time Periods\nBenchmark Comparison"]
    
    E --> H["Risk-Adjusted Performance"]
    F --> I["Return Pattern Identification"]
    G --> J["Performance Consistency\nMarket Correlation"]
```

Key aspects to analyze:
- **Return consistency**: Do returns show high variance or stable growth?
- **Drawdowns**: How severe are drawdowns and how quickly does the strategy recover?
- **Risk-adjusted performance**: How do Sharpe, Sortino, and Calmar ratios compare to benchmarks?
- **Return distribution**: Is the return distribution normal or skewed?

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:790-792](), [blankly/exchanges/interfaces/paper_trade/metrics.py:41-105](), [blankly/metrics/portfolio.py:27-102]()

## Resampling Account Values

The `resample_account` method allows you to analyze account values at different time resolutions:

```python
# Resample account values to daily resolution
daily_account = results.resample_account('Account Value (USD)', '1d')

# Resample account values to weekly resolution
weekly_account = results.resample_account('Account Value (USD)', '1w')

# Resample a specific asset's value history
btc_daily = results.resample_account('BTC', '1d', use_asset_history=True, use_price='close')
```

This is useful for:
- Smoothing high-frequency data for clearer trend analysis
- Comparing performance across different time frames
- Matching analysis periods with benchmark data

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:56-128]()

## Advanced Analysis with QuantStats

Blankly integrates with the QuantStats library to provide advanced portfolio analysis capabilities:

```python
# Get QuantStats metrics (requires 'pip install quantstats')
quantstats_metrics = results.get_quantstats_metrics()
```

QuantStats provides extended metrics including:
- Omega ratio
- Gain to pain ratio
- Skewness and kurtosis
- Payoff ratio
- Profit factor
- Win rate and recovery factor

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_result.py:130-141]()

## Analyzing Trades

Examining individual trades provides insights into how your strategy operates at a granular level.

```mermaid
flowchart TD
    A["Trade Analysis"] --> B["Execution Quality"]
    A --> C["Timing Analysis"]
    A --> D["Win/Loss Patterns"]
    
    B --> E["Limit Order Fill Rate\nSlippage Analysis"]
    C --> F["Entry/Exit Timing\nHolding Periods"]
    D --> G["Position Sizing\nProfit/Loss Distribution"]
```

Trade data stored in the `trades` dictionary contains:
- Order type (market/limit)
- Execution price and time
- Trade size
- Asset being traded
- For limit orders: execution or cancellation status

Sources: [blankly/exchanges/interfaces/paper_trade/backtest/format_platform_result.py:73-109](), [blankly/exchanges/interfaces/paper_trade/backtest/format_platform_result.py:163-166]()

## Visualization Techniques

Effective visualization helps identify patterns and issues that might not be apparent from metrics alone.

```python
# Default visualization
results.figures

# Convert to pandas DataFrame for custom visualization
import pandas as pd
import matplotlib.pyplot as plt

# Plot account value over time
account_history = results.get_account_history()
plt.figure(figsize=(12, 6))
plt.plot(pd.to_datetime(account_history['time'], unit='s'), 
         account_history['Account Value (USD)'])
plt.title('Strategy Performance')
plt.xlabel('Date')
plt.ylabel('Account Value (USD)')
plt.grid(True)
plt.show()

# Plot drawdowns
returns = results.get_returns()
cumulative = (returns['value'] + 1).cumprod()
peak = cumulative.expanding(min_periods=1).max()
drawdown = (cumulative / peak) - 1
plt.figure(figsize=(12, 6))
plt.plot(drawdown)
plt.title('Drawdowns')
plt.xlabel('Trading Period')
plt.ylabel('Drawdown (%)')
plt.grid(True)
plt.show()
```

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:32-35](), [blankly/metrics/portfolio.py:97-102]()

## Example: Complete Analysis Workflow

Here's a complete workflow for thorough backtest analysis:

```python
# Run backtest
from blankly import Strategy, Alpaca
exchange = Alpaca()
strategy = Strategy(exchange)
# Add strategy logic...
results = strategy.backtest(to='2y', initial_values={'USD': 10000})

# 1. Initial overview
print(results)  # Print standard metrics

# 2. Detailed metrics analysis
metrics = results.get_metrics()
print(f"CAGR: {metrics['cagr']['value']}%")
print(f"Sharpe Ratio: {metrics['sharpe']['value']}")
print(f"Max Drawdown: {metrics['max_drawdown']['value']}%")
print(f"Sortino Ratio: {metrics['sortino']['value']}")

# 3. Returns analysis
returns = results.get_returns()
annual_return = returns['value'].mean() * 252 * 100  # Assuming daily returns
print(f"Annualized Return: {annual_return:.2f}%")

# 4. Trade analysis
trades = results.trades['created']
profitable_trades = sum(1 for trade in trades if trade.get('profit', 0) > 0)
win_rate = profitable_trades / len(trades) if len(trades) > 0 else 0
print(f"Win Rate: {win_rate:.2%}")

# 5. Compare to benchmark (if specified in backtest.json)
if 'benchmark_returns' in results.history_and_returns:
    benchmark = results.history_and_returns['benchmark_returns']
    strategy_cum_return = (returns['value'] + 1).prod() - 1
    benchmark_cum_return = (benchmark['value'] + 1).prod() - 1
    print(f"Strategy Return: {strategy_cum_return:.2%}")
    print(f"Benchmark Return: {benchmark_cum_return:.2%}")
    print(f"Alpha: {strategy_cum_return - benchmark_cum_return:.2%}")

# 6. Advanced analysis with QuantStats (optional)
try:
    qs_metrics = results.get_quantstats_metrics()
    print(f"Win Rate (QuantStats): {qs_metrics['Win Rate']:.2%}")
    print(f"Profit Factor: {qs_metrics['Profit Factor']:.2f}")
    print(f"Tail Ratio: {qs_metrics['Tail Ratio']:.2f}")
except (ImportError, Exception) as e:
    print(f"QuantStats analysis unavailable: {e}")
```

Sources: [examples/leveragedSPY.py:76-78](), [blankly/exchanges/interfaces/paper_trade/backtest_result.py:143-176]()

## Interpreting Results in Context

When analyzing backtest results, consider these contextual factors:

1. **Time period**: Different market regimes can produce dramatically different results
2. **Transaction costs**: Ensure your backtest includes realistic commission and slippage costs
3. **Market impact**: Consider whether your strategy's trades would move the market in reality
4. **Overfitting risk**: Be cautious of strategies that perform extremely well on historical data without clear logic
5. **Robustness**: Test your strategy across different assets and time periods
6. **Multiple metrics**: Don't rely on a single metric; analyze the complete profile

Sources: [blankly/exchanges/interfaces/paper_trade/backtest_controller.py:881-891]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/deployment/api.py](blankly/deployment/api.py)
- [blankly/deployment/cli.py](blankly/deployment/cli.py)
- [blankly/deployment/exchange_data.py](blankly/deployment/exchange_data.py)
- [blankly/deployment/keys.py](blankly/deployment/keys.py)
- [blankly/deployment/login.py](blankly/deployment/login.py)
- [blankly/deployment/new_cli.py](blankly/deployment/new_cli.py)
- [blankly/deployment/ui.py](blankly/deployment/ui.py)
- [blankly/frameworks/model/model.py](blankly/frameworks/model/model.py)
- [blankly/frameworks/strategy/strategy.py](blankly/frameworks/strategy/strategy.py)
- [blankly/frameworks/strategy/strategy_base.py](blankly/frameworks/strategy/strategy_base.py)

</details>



This page documents the deployment system in Blankly Finance, which enables users to package, upload, and run their trading strategies on the Blankly platform. For information about strategy development, see [Strategy Development](#3) and for backtesting locally, see [Backtesting System](#4).

## Overview of the Deployment System

The Blankly deployment system provides a command-line interface (CLI) for packaging trading strategies and deploying them to the Blankly platform. This enables users to run their strategies on dedicated infrastructure with monitoring, logging, and management capabilities.

### Deployment Workflow

```mermaid
graph TD
    A["Local Development"] --> B["Initialize Project"]
    B --> C["Configure API Keys"]
    C --> D["Develop Strategy"]
    D --> E["Local Testing/Backtesting"]
    E --> F["Platform Authentication"]
    F --> G["Package Model"]
    G --> H["Deploy to Blankly Platform"]
    H --> I["Monitor Performance"]
```

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/cli.py:284-298]()

## CLI Commands

The Blankly CLI provides commands for initializing projects, authenticating with the platform, and deploying models. The primary commands include:

| Command | Description |
|---------|-------------|
| `blankly init` | Initialize a new Blankly project with template files |
| `blankly login` | Authenticate with the Blankly platform |
| `blankly logout` | Log out of the Blankly platform |
| `blankly deploy` | Package and deploy a model to the platform |
| `blankly backtest` | Upload a model for backtesting on the platform |
| `blankly run` | Run a model locally for testing |
| `blankly key` | Manage exchange API keys |

Sources: [blankly/deployment/cli.py:339-384](), [blankly/deployment/new_cli.py:493-522]()

### CLI Architecture

```mermaid
graph TD
    A["blankly CLI"] --> B["blankly init"]
    A --> C["blankly login"]
    A --> D["blankly logout"]
    A --> E["blankly deploy"]
    A --> F["blankly backtest"]
    A --> G["blankly run"]
    A --> H["blankly key"]
    
    B --> B1["Generate project template"]
    B1 --> B2["Create configuration files"]
    
    E --> E1["Package model"]
    E1 --> E2["Select plan"]
    E2 --> E3["Upload to platform"]
    
    F --> F1["Package model"]
    F1 --> F2["Select backtest plan"]
    F2 --> F3["Upload for backtesting"]
    
    G --> G1["Run model locally"]
    
    H --> H1["Add key"]
    H --> H2["List keys"]
    H --> H3["Remove key"]
```

Sources: [blankly/deployment/cli.py:597-871](), [blankly/deployment/new_cli.py:483-532]()

## Deployment Process

The deployment process involves packaging the model, authenticating with the platform, selecting a deployment plan, and uploading the model. The following sequence diagram illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Blankly CLI"
    participant API as "Blankly API"
    participant Platform as "Blankly Platform"
    
    User->>CLI: blankly deploy
    CLI->>User: Prompt for model information
    User->>CLI: Provide description
    CLI->>CLI: Zip project files
    
    CLI->>User: Select deployment plan
    User->>CLI: Choose plan
    
    CLI->>API: Upload package
    API->>Platform: Deploy model
    Platform-->>API: Deployment status
    API-->>CLI: Status response
    CLI-->>User: Deployment result
    CLI->>User: Open browser to model dashboard
```

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/api.py:127-138]()

## Configuration Files

Blankly uses several configuration files for deployment:

### blankly.json

The main deployment configuration file that specifies model information, Python version, and deployment settings.

```
{
  "model_id": "unique-model-identifier",
  "project_id": "project-identifier",
  "type": "strategy",
  "python_version": "3.9",
  "main_script": "bot.py",
  "working_directory": ".",
  "ignore_files": [".git/", "venv/", "__pycache__/", "price_caches/"],
  "api_key": "platform-api-key",
  "api_pass": "platform-api-pass",
  "backtest_args": {}
}
```

Sources: [blankly/deployment/cli.py:45](), [blankly/deployment/cli.py:191-273](), [blankly/deployment/new_cli.py:309-324]()

### keys.json

Contains API keys for connecting to exchanges.

```
{
  "coinbase_pro": {
    "portfolio-name": {
      "API_KEY": "your-api-key",
      "API_SECRET": "your-api-secret",
      "API_PASS": "your-api-passphrase",
      "sandbox": false
    }
  }
}
```

Sources: [blankly/deployment/keys.py:33-43](), [blankly/deployment/new_cli.py:292-306]()

### settings.json

Contains exchange-specific settings and configuration.

```
{
  "settings": {
    "binance": {
      "binance_tld": "com"
    },
    "alpaca": {},
    "coinbase_pro": {},
    "ftx": {
      "ftx_tld": "com"
    }
  }
}
```

Sources: [blankly/deployment/new_cli.py:284-290]()

### backtest.json

Specifies backtest configuration settings.

```
{
  "settings": {
    "use_price": "close",
    "smooth_prices": false,
    "GUI_output": true,
    "show_tickers_with_zero_delta": false,
    "save_initial_account_value": true,
    "show_progress_during_backtest": true,
    "quote_account_value_in": "USD"
  }
}
```

Sources: [blankly/deployment/new_cli.py:327-332]()

## Deployment System Components

The deployment system comprises several interrelated components:

```mermaid
classDiagram
    class CLI {
        +main()
        +login()
        +deploy()
        +backtest()
        +run()
    }
    
    class API {
        +exchange_token()
        +deploy()
        +backtest()
        +create_model()
        +list_models()
        +get_plans()
    }
    
    class AuthManager {
        +login()
        +logout()
        +is_logged_in()
        +get_token()
    }
    
    class PackageManager {
        +zip_dir()
        +zipdir()
    }
    
    class Model {
        +backtest()
        +run()
        +main()
        +teardown()
    }
    
    class Strategy {
        +start()
        +backtest()
        +add_price_event()
        +add_bar_event()
    }
    
    CLI --> API: "uses"
    CLI --> AuthManager: "uses"
    CLI --> PackageManager: "uses"
    API --> Model: "deploys"
    Model <|-- Strategy: "extends"
```

Sources: [blankly/deployment/cli.py:597-871](), [blankly/deployment/api.py:30-202](), [blankly/frameworks/model/model.py:34-113](), [blankly/frameworks/strategy/strategy.py:36-380]()

### CLI Component

The CLI component provides the user interface for interacting with the deployment system. It handles command parsing, user input, and interacting with other components.

Sources: [blankly/deployment/cli.py:339-384](), [blankly/deployment/cli.py:597-871]()

### API Component

The API component interfaces with the Blankly platform, handling authentication, model creation, and deployment.

```mermaid
graph TD
    A["API Class"] --> B["Authentication"]
    A --> C["Model Management"]
    A --> D["Deployment"]
    A --> E["Backtesting"]
    
    B --> B1["exchange_token()"]
    
    C --> C1["create_model()"]
    C --> C2["list_models()"]
    C --> C3["get_plans()"]
    
    D --> D1["deploy()"]
    
    E --> E1["backtest()"]
    E --> E2["backtest_deployed()"]
```

Sources: [blankly/deployment/api.py:30-202]()

### Authentication System

The authentication system manages user credentials and authentication with the Blankly platform.

```mermaid
graph TD
    A["Authentication"] --> B["login()"]
    A --> C["logout()"]
    A --> D["is_logged_in()"]
    
    B --> B1["Launch browser"]
    B1 --> B2["Wait for callback"]
    B2 --> B3["Store token"]
    
    C --> C1["Remove token"]
    
    D --> D1["Check token exists"]
    D1 --> D2["Verify token valid"]
```

Sources: [blankly/deployment/cli.py:390-561](), [blankly/deployment/login.py:32-109]()

### Packaging System

The packaging system prepares the model for deployment by creating a zip archive of the necessary files.

```mermaid
graph TD
    A["Packaging System"] --> B["zip_dir()"]
    B --> C["zipdir()"]
    
    C --> D["Create Temp Directory"]
    D --> E["Create Zip File"]
    E --> F["Add Project Files"]
    F --> G["Filter Ignored Files"]
    G --> H["Return Zip Path"]
```

Sources: [blankly/deployment/cli.py:284-298](), [blankly/deployment/cli.py:564-592]()

## Exchange Integration

The deployment system includes tools for managing exchange API keys and configurations:

```mermaid
graph TD
    A["Exchange Management"] --> B["Exchange Class"]
    A --> C["Key Management"]
    
    B --> B1["Exchange Metadata"]
    B --> B2["Test Functions"]
    
    C --> C1["load_keys()"]
    C --> C2["write_keys()"]
    C --> C3["add_key()"]
    C --> C4["check_key()"]
```

Sources: [blankly/deployment/exchange_data.py:31-103](), [blankly/deployment/keys.py:46-78]()

## Platform Integration

When a model is deployed to the Blankly platform, it benefits from several platform features:

1. **Hosting**: Models run on dedicated infrastructure with configurable resources
2. **Monitoring**: Real-time performance monitoring and alerting
3. **Backtesting**: Cloud-based backtesting with historical data
4. **Reporting**: Performance analytics and visualization
5. **Management**: Start, stop, and update deployed models

## Deployment Plans

The platform offers different deployment plans with varying resources:

```mermaid
graph TD
    A["Deployment Plans"] --> B["Live Trading Plans"]
    A --> C["Backtesting Plans"]
    
    B --> B1["Micro: Low CPU/RAM"]
    B --> B2["Small: Medium CPU/RAM"]
    B --> B3["Medium: High CPU/RAM"]
    
    C --> C1["Standard: Balanced resources"]
    C --> C2["Performance: High resources"]
```

Sources: [blankly/deployment/cli.py:301-315]()

## Examples

### Deploying a Strategy

To deploy a strategy to the Blankly platform:

1. Initialize the project:
   ```bash
   blankly init
   ```

2. Develop your strategy in `bot.py` (see [Strategy Development](#3))

3. Log in to the Blankly platform:
   ```bash
   blankly login
   ```

4. Deploy the strategy:
   ```bash
   blankly deploy
   ```

5. Follow the prompts to select a plan and provide version information

Sources: [blankly/deployment/cli.py:603-644]()

### Running a Backtest on the Platform

To run a backtest on the platform:

1. Configure your backtest parameters in `backtest.json`

2. Run the backtest command:
   ```bash
   blankly backtest
   ```

3. Select a backtest plan and provide a description

Sources: [blankly/deployment/cli.py:763-798]()

## Troubleshooting

Common deployment issues and solutions:

| Issue | Solution |
|-------|----------|
| Authentication failure | Run `blankly login` to re-authenticate |
| Missing configuration files | Run `blankly init` to regenerate files |
| Invalid API keys | Use `blankly key add` to update exchange API keys |
| Deployment failure | Check error messages and ensure all required files are present |
| Resource constraints | Select a higher-tier deployment plan |

Sources: [blankly/deployment/cli.py:603-644](), [blankly/deployment/new_cli.py:483-532]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/deployment/api.py](blankly/deployment/api.py)
- [blankly/deployment/cli.py](blankly/deployment/cli.py)
- [blankly/deployment/exchange_data.py](blankly/deployment/exchange_data.py)
- [blankly/deployment/keys.py](blankly/deployment/keys.py)
- [blankly/deployment/login.py](blankly/deployment/login.py)
- [blankly/deployment/new_cli.py](blankly/deployment/new_cli.py)
- [blankly/deployment/ui.py](blankly/deployment/ui.py)
- [blankly/frameworks/model/model.py](blankly/frameworks/model/model.py)
- [blankly/frameworks/strategy/strategy.py](blankly/frameworks/strategy/strategy.py)
- [blankly/frameworks/strategy/strategy_base.py](blankly/frameworks/strategy/strategy_base.py)

</details>



This page documents the command-line interface (CLI) tools provided by the Blankly Finance framework for managing and deploying algorithmic trading models. The CLI provides commands for initializing projects, logging in to the Blankly platform, deploying models, running backtests, and managing API keys. For information about the deployment process itself, see [Deployment Process](#5.2).

## Overview of CLI Structure

The Blankly CLI is designed to support the entire model development lifecycle, from initialization to deployment and monitoring. Below is a diagram showing the main CLI commands and their relationships:

```mermaid
flowchart TD
    A["blankly CLI"] --> B["blankly init"]
    A --> C["blankly login"]
    A --> D["blankly logout"]
    A --> E["blankly deploy"]
    A --> F["blankly backtest"]
    A --> G["blankly run"]
    A --> H["blankly key"]

    B --> B1["Generate project files"]
    C --> C1["Authenticate with platform"]
    D --> D1["Remove credentials"]
    E --> E1["Upload & start model"]
    F --> F1["Run backtest on platform"]
    G --> G1["Run model locally"]
    H --> H1["Manage exchange API keys"]

    H --> H2["key add"]
    H --> H3["key list"]
    H --> H4["key remove"]
```

Sources: [blankly/deployment/cli.py:340-387](), [blankly/deployment/new_cli.py:492-513]()

## Command Details

### `blankly init`

Initializes a new Blankly project by creating necessary configuration files and an example trading strategy.

**Usage:**
```
blankly init [exchange]
```

**Example:**
```
blankly init coinbase_pro
```

**Options:**
- `exchange`: Optional. Specifies the exchange to initialize with. Supported exchanges include:
  - `coinbase_pro`
  - `binance.com` or `binance.us`
  - `alpaca`
  - `ftx`
  - `oanda`
  - `kucoin`
  - `getting-started`

**Files created:**
- `bot.py`: Example trading strategy
- `keys.json`: Template for API keys
- `settings.json`: Framework settings
- `backtest.json`: Backtest configuration
- `blankly.json`: Deployment settings
- `requirements.txt`: Basic dependencies

```mermaid
sequenceDiagram
    participant User
    participant CLI as "blankly init"
    participant Files as "Project Files"
    
    User->>CLI: Execute with optional exchange parameter
    CLI->>CLI: Detect Python version
    CLI->>Files: Create keys.json
    CLI->>Files: Create settings.json
    CLI->>Files: Create backtest.json
    CLI->>Files: Create bot.py
    CLI->>Files: Create requirements.txt
    CLI->>Files: Create blankly.json
    CLI->>User: Project initialized
```

Sources: [blankly/deployment/cli.py:647-742](), [blankly/deployment/new_cli.py:180-243]()

### `blankly login`

Logs in to the Blankly platform to enable deploying models and running backtests on the platform.

**Usage:**
```
blankly login
```

**Process:**
1. Opens a web browser to the Blankly platform login page
2. User logs in through the browser
3. Platform redirects back to a local callback with an authentication token
4. Token is stored locally for future CLI commands

```mermaid
sequenceDiagram
    participant User
    participant CLI as "blankly login"
    participant Browser
    participant Platform as "Blankly Platform"
    participant LocalAuth as "Local Auth Cache"
    
    User->>CLI: Execute login command
    CLI->>Browser: Open authentication URL
    Browser->>Platform: User logs in
    Platform->>Browser: Redirect with token
    Browser->>CLI: Token received
    CLI->>LocalAuth: Store token
    CLI->>User: Login successful
```

Sources: [blankly/deployment/cli.py:447-561](), [blankly/deployment/login.py:40-67]()

### `blankly logout`

Logs out of the Blankly platform by removing stored authentication credentials.

**Usage:**
```
blankly logout
```

Sources: [blankly/deployment/cli.py:402-416](), [blankly/deployment/login.py:104-109]()

### `blankly deploy`

Uploads and deploys a model to the Blankly platform.

**Usage:**
```
blankly deploy [path]
```

**Options:**
- `path`: Optional. Path to the directory containing the Blankly model. Defaults to the current directory.

**Process:**
1. Zips the model directory
2. Prompts for a deployment plan
3. Prompts for a version description
4. Uploads the model to the Blankly platform
5. Starts the model on the platform

```mermaid
flowchart TD
    A["blankly deploy"] --> B["Login authentication"]
    B --> C["Read model configuration"]
    C --> D["Zip project directory"]
    D --> E["Select deployment plan"]
    E --> F["Enter version description"]
    F --> G["Upload to platform"]
    G --> H["Start model"]
```

Sources: [blankly/deployment/cli.py:604-644]()

### `blankly backtest`

Uploads a model to the Blankly platform and runs a backtest.

**Usage:**
```
blankly backtest [path]
```

**Options:**
- `path`: Optional. Path to the directory containing the Blankly model. Defaults to the current directory.

**Process:**
1. Zips the model directory
2. Prompts for a backtest plan
3. Prompts for a backtest description
4. Uploads the model to the Blankly platform for backtesting

```mermaid
flowchart TD
    A["blankly backtest"] --> B["Login authentication"]
    B --> C["Read model configuration"]
    C --> D["Zip project directory"]
    D --> E["Select backtest plan"]
    E --> F["Enter backtest description"]
    F --> G["Upload for backtesting"]
```

Sources: [blankly/deployment/cli.py:763-798]()

### `blankly run`

Runs a model locally, mimicking the deployment environment.

**Usage:**
```
blankly run [--monitor] path
```

**Options:**
- `path`: Path to the directory containing the Blankly model.
- `--monitor`: Optional. Monitor CPU and memory usage of the process.

**Process:**
1. Reads the deployment configuration
2. Sets up the Python path
3. Runs the main script specified in the configuration
4. Optionally monitors resource usage

```mermaid
flowchart TD
    A["blankly run"] --> B["Read deployment config"]
    B --> C["Set working directory"]
    C --> D["Add directory to Python path"]
    D --> E["Run main script"]
    
    E --> F{"--monitor flag?"}
    F -->|Yes| G["Monitor CPU & Memory"]
    F -->|No| H["Exit when complete"]
```

Sources: [blankly/deployment/cli.py:816-871]()

### `blankly key`

Manages exchange API keys for the model.

**Usage:**
```
blankly key [add|list|remove]
```

**Subcommands:**
- `add`: Add a new API key
- `list`: List all configured API keys
- `remove`: Remove an API key

```mermaid
flowchart TD
    A["blankly key"] --> B["Select action"]
    B --> C["key add"]
    B --> D["key list"]
    B --> E["key remove"]
    
    C --> C1["Select exchange"]
    C1 --> C2["Enter key details"]
    C2 --> C3["Validate key"]
    C3 --> C4["Save to keys.json"]
    
    D --> D1["Read keys.json"]
    D1 --> D2["Display all keys"]
    
    E --> E1["Select key to remove"]
    E1 --> E2["Remove from keys.json"]
```

Sources: [blankly/deployment/new_cli.py:452-489](), [blankly/deployment/keys.py:33-78]()

## CLI Architecture

The CLI is implemented using Python's `argparse` library with a hierarchical command structure. Here's a diagram showing the high-level architecture of the CLI system:

```mermaid
classDiagram
    class ArgumentParser {
        +add_subparsers()
        +parse_args()
    }
    
    class CommandHandler {
        +process_args()
        +execute_command()
    }
    
    class API {
        +deploy()
        +backtest()
        +create_model()
        +list_models()
        +generate_keys()
    }
    
    class ProjectManager {
        +zip_dir()
        +get_project_model_and_name()
        +select_plan()
    }
    
    ArgumentParser --> CommandHandler : provides args to
    CommandHandler --> API : calls
    CommandHandler --> ProjectManager : uses
```

Sources: [blankly/deployment/cli.py:340-387](), [blankly/deployment/api.py:30-203]()

## Project File Structure

When initializing a project with `blankly init`, several configuration files are created. Here's a breakdown of these files and their purposes:

| File | Purpose |
|------|---------|
| `bot.py` | Main script containing the trading strategy |
| `keys.json` | Configuration file for exchange API keys |
| `settings.json` | Framework settings including exchange-specific configurations |
| `backtest.json` | Configuration for backtesting parameters |
| `blankly.json` | Deployment settings including model ID, type, and Python version |
| `requirements.txt` | Python dependencies needed for the project |

Sources: [blankly/deployment/cli.py:704-724](), [blankly/deployment/new_cli.py:224-239]()

## Integration with Strategy Framework

The CLI is integrated with the Strategy framework, which is the core of the Blankly system for defining trading strategies. When running `blankly run` or deploying with `blankly deploy`, the system executes the Strategy code defined in the project files.

```mermaid
flowchart TD
    A["CLI Commands"] --> B["Strategy Framework"]
    B --> C["Exchange Interface Layer"]
    C --> D["Live Exchanges"]
    C --> E["Paper Trading/Backtesting"]
    
    F["blankly init"] -->|Creates| G["Project Template"]
    G -->|Contains| H["Strategy Implementation"]
    
    I["blankly run"] -->|Executes| H
    J["blankly deploy"] -->|Uploads| H
    K["blankly backtest"] -->|Tests| H
```

Sources: [blankly/frameworks/strategy/strategy_base.py:42-302](), [blankly/frameworks/strategy/strategy.py:231-381]()

## Authentication Flow

The authentication system used by the CLI relies on a token-based approach. Here's how it works:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant LocalServer as "Local HTTP Server"
    participant BlanklyPlatform as "Blankly Platform"
    participant TokenCache as "Token Cache File"
    
    User->>CLI: Execute login command
    CLI->>User: Open browser
    User->>BlanklyPlatform: Login with credentials
    BlanklyPlatform->>LocalServer: Redirect with token
    LocalServer->>CLI: Pass token
    CLI->>TokenCache: Store token
    CLI->>User: Login successful
    
    Note over CLI,TokenCache: Future commands
    CLI->>TokenCache: Read token
    TokenCache->>CLI: Return token
    CLI->>BlanklyPlatform: Authenticate request
```

Sources: [blankly/deployment/cli.py:447-561](), [blankly/deployment/login.py:19-110]()

## Deployment and Backtesting Process

The deployment and backtesting processes share similar steps but result in different actions on the Blankly platform.

```mermaid
flowchart TD
    A["User Code"] --> B{"blankly deploy or blankly backtest"}
    B -->|deploy| C["Package Code"]
    B -->|backtest| D["Package Code"]
    
    C --> E["Upload to Platform"]
    D --> F["Upload to Platform"]
    
    E --> G["Start Live Model"]
    F --> H["Run Backtest"]
    
    G --> I["Monitor Performance"]
    H --> J["View Backtest Results"]
```

Sources: [blankly/deployment/cli.py:604-644](), [blankly/deployment/cli.py:763-798]()

## API Key Management System

The `blankly key` command interacts with a system for managing exchange API keys. Here's a diagram of how this system works:

```mermaid
flowchart TD
    A["blankly key add"] --> B["Select exchange"]
    B --> C["Enter key details"]
    C --> D["Test connection"]
    D --> E{"Connection successful?"}
    E -->|Yes| F["Save to keys.json"]
    E -->|No| G["Prompt to save anyway"]
    G -->|Yes| F
    G -->|No| H["Discard key"]
    
    I["blankly key list"] --> J["Read keys.json"]
    J --> K["Display keys by exchange"]
    
    L["blankly key remove"] --> M["Select key to remove"]
    M --> N["Remove from keys.json"]
```

Sources: [blankly/deployment/new_cli.py:452-489](), [blankly/deployment/keys.py:33-78](), [blankly/deployment/exchange_data.py:31-104]()

## Relationship to Model Framework

The CLI commands ultimately interact with the Model framework, which is the core abstraction for trading models in Blankly. Here's how they relate:

```mermaid
flowchart TD
    A["CLI Commands"] --> B["Model Framework"]
    
    B --> C["Strategy"]
    B --> D["Screener"]
    
    C --> E["Exchange Interface"]
    D --> E
    
    E --> F["Live Trading"]
    E --> G["Backtesting"]
    
    H["blankly init"] -->|Creates| I["Model Implementation"]
    J["blankly run"] -->|Executes| B
    K["blankly deploy"] -->|Deploys| B
    L["blankly backtest"] -->|Tests| B
```

Sources: [blankly/frameworks/model/model.py:34-114](), [blankly/frameworks/strategy/strategy.py:231-381]()

## Best Practices

When using the Blankly CLI, consider the following best practices:

1. Always run `blankly init` in an empty directory to avoid overwriting existing files
2. Include all dependencies in your `requirements.txt` file
3. Test your strategy locally with `blankly run` before deploying
4. Use `blankly backtest` to validate your strategy before deploying for live trading
5. Keep your API keys secure and never commit your `keys.json` file to version control
6. Use descriptive names when adding API keys with `blankly key add`
7. Use descriptive version descriptions when deploying models

Sources: [blankly/deployment/cli.py:647-742](), [blankly/deployment/cli.py:604-644]()

## Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Authentication errors | Run `blankly login` to refresh your token |
| Missing configuration files | Run `blankly init` to regenerate needed files |
| Deployment failures | Check your `blankly.json` configuration and ensure all dependencies are listed in `requirements.txt` |
| API key validation failures | Verify the key details and permissions on your exchange account |
| Path errors | Use relative paths from the directory containing `blankly.json` |

Sources: [blankly/deployment/cli.py:273-276](), [blankly/deployment/cli.py:827-845]()

---

# Page: Deployment Process

# Deployment Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/deployment/api.py](blankly/deployment/api.py)
- [blankly/deployment/cli.py](blankly/deployment/cli.py)
- [blankly/frameworks/model/model.py](blankly/frameworks/model/model.py)
- [blankly/frameworks/strategy/strategy.py](blankly/frameworks/strategy/strategy.py)
- [blankly/frameworks/strategy/strategy_base.py](blankly/frameworks/strategy/strategy_base.py)

</details>



This page documents the process of deploying a Blankly Finance strategy to the Blankly platform for live trading or automated strategy execution. For information about CLI commands used in deployment, see [CLI Commands](#5.1). For information about monitoring deployed strategies, see [Reporting and Monitoring](#5.3).

## Overview

The Blankly deployment system allows you to take trading strategies from local development to cloud execution. The deployment process packages your code, configuration, and dependencies into a deployable unit and uploads it to the Blankly platform, where it can be executed in a controlled environment with proper monitoring and reporting.

```mermaid
flowchart TD
    A["Local Strategy Development"] --> B["blankly deploy command"]
    B --> C["Authentication"]
    C --> D["Project/Model Configuration"]
    D --> E["Code Packaging"]
    E --> F["Plan Selection"]
    F --> G["API Upload"]
    G --> H["Cloud Execution"]
    
    subgraph "Local Environment"
        A
        B
        C
        D
        E
        F
    end
    
    subgraph "Blankly Cloud"
        G
        H
    end
```

Sources: [blankly/deployment/cli.py:599-644](), [blankly/deployment/api.py:127-138]()

## Prerequisites

Before deploying a strategy, you need to have:

1. A Blankly account
2. A local Blankly project with a strategy
3. A properly configured `blankly.json` file
4. Authentication with the Blankly platform

### Authentication

Authentication is required to deploy a strategy to the Blankly platform. The CLI provides a login command that initiates a web-based authentication flow.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Blankly CLI"
    participant Browser as "Web Browser"
    participant Platform as "Blankly Platform"
    
    User->>CLI: blankly login
    CLI->>Browser: Open login page
    Browser->>Platform: Authenticate user
    Platform->>Browser: Return authentication token
    Browser->>CLI: Pass token via localhost callback
    CLI->>CLI: Store token locally
    CLI->>User: Confirmation message
```

Sources: [blankly/deployment/cli.py:447-561]()

## Configuration with blankly.json

The `blankly.json` file is the central configuration for deployment. It defines your model's metadata, Python version, working directory, and other deployment parameters.

### Structure of blankly.json

```mermaid
classDiagram
    class "blankly.json" {
        +string model_id
        +string model_name
        +string type
        +string python_version
        +string main_script
        +string working_directory
        +array ignore_files
        +object backtest_args
        +object api_credentials
    }
    
    class "type" {
        "strategy" or "screener"
    }
    
    class "screener" {
        +string schedule
    }
    
    "blankly.json" --> "type"
    "blankly.json" --> "screener" : if type is "screener"
```

Sources: [blankly/deployment/cli.py:185-278]()

### Creating/Updating Configuration

When you run `blankly deploy` for the first time, the CLI will help you create or update your `blankly.json` file by:

1. Creating a new model or selecting an existing one
2. Generating API credentials if needed
3. Configuring model type (strategy or screener)
4. Setting Python version based on your environment

```mermaid
flowchart TD
    A["Run blankly deploy"] --> B{"blankly.json exists?"}
    B -->|"Yes"| C["Read existing configuration"]
    B -->|"No"| D["Error: Must create blankly.json first"]
    
    C --> E{"Complete configuration?"}
    E -->|"No"| F["Interactive configuration"]
    E -->|"Yes"| G["Use existing configuration"]
    
    F --> H["Create New Model or Select Existing"]
    H --> I["Generate API Credentials if needed"]
    I --> J["Write updated configuration"]
    
    G --> K["Continue with deployment"]
    J --> K
```

Sources: [blankly/deployment/cli.py:185-278]()

## Deployment Process Step-by-Step

### 1. Authentication

```
blankly login
```

This command initiates a web-based authentication flow and stores your authentication token locally.

Sources: [blankly/deployment/cli.py:744-745]()

### 2. Project Preparation

Ensure your project is properly structured with:
- A `blankly.json` file
- A `requirements.txt` file listing dependencies
- Your strategy code (typically in a file like `bot.py`)

### 3. Initiate Deployment

```
blankly deploy [path]
```

Where `[path]` is the path to your project directory (defaults to current directory).

Sources: [blankly/deployment/cli.py:599-644]()

### 4. Model Configuration

If this is your first deployment, the CLI will:
- Ask you to create a new model or select an existing one
- Configure model name and description
- Set the model type (strategy or screener)
- Generate API credentials

Sources: [blankly/deployment/cli.py:185-278]()

### 5. Code Packaging

The CLI packages your code into a ZIP archive for deployment, excluding any files specified in the `ignore_files` list in `blankly.json`.

```mermaid
flowchart TD
    A["zip_dir() function"] --> B["Create temporary directory"]
    B --> C["Zip project files"]
    C --> D["Filter out ignored files"]
    D --> E["Return path to ZIP file"]
```

Sources: [blankly/deployment/cli.py:284-298](), [blankly/deployment/cli.py:564-595]()

### 6. Plan Selection

You'll be prompted to select a deployment plan for your strategy. Plans determine the compute resources allocated to your strategy.

```
Choose a plan: (Use your arrow keys ← →)
```

Sources: [blankly/deployment/cli.py:301-315](), [blankly/deployment/cli.py:617]()

### 7. Version Description

You'll be asked to provide a description for this version of the model:

```
Enter a description for this version of the model:
```

This helps track changes between different versions of your deployed strategy.

Sources: [blankly/deployment/cli.py:619-620]()

### 8. Upload and Deployment

The CLI uploads your packaged code to the Blankly platform using the API.

```mermaid
sequenceDiagram
    participant CLI as "Blankly CLI"
    participant API as "Blankly API Client"
    participant Server as "Blankly Deployment Server"
    
    CLI->>API: deploy(file_path, model_id, version_description, ...)
    API->>API: Prepare multipart form data
    API->>Server: POST to /model/deploy
    Server->>Server: Process uploaded model
    Server->>API: Return deployment status
    API->>CLI: Return response
    CLI->>CLI: Open browser to model page
```

Sources: [blankly/deployment/api.py:127-138](), [blankly/deployment/cli.py:622-644]()

### 9. Confirmation

Upon successful deployment, the CLI will display a confirmation message with:
- Model ID
- Version ID
- Timestamp
- A URL to view your model in the Blankly platform

Sources: [blankly/deployment/cli.py:637-644]()

## Deployment Options

### Model Types

Blankly supports two types of deployable models:

1. **Strategy** - Models that use `blankly.Strategy` for trading
2. **Screener** - Models that use `blankly.Screener` for market analysis on a schedule

For screeners, you must specify a schedule in the `blankly.json` file:

```json
{
  "type": "screener",
  "screener": {
    "schedule": "0 */6 * * *"  // Example: Run every 6 hours
  }
}
```

Sources: [blankly/deployment/cli.py:218-222](), [blankly/deployment/cli.py:631-632]()

### Deployment Plans

When deploying a model, you'll be prompted to select a deployment plan. Plans determine the compute resources (CPU, RAM) allocated to your strategy.

```
Choose a plan: (Use your arrow keys ← →)
```

Plans are retrieved from the Blankly platform and displayed with their specifications.

Sources: [blankly/deployment/cli.py:301-315](), [blankly/deployment/api.py:116-121]()

### File Filtering

You can specify files to exclude from deployment in the `ignore_files` array in `blankly.json`:

```json
{
  "ignore_files": [
    "data/",
    "cache/",
    "logs/",
    ".git/"
  ]
}
```

Sources: [blankly/deployment/cli.py:564-595]()

## Relationship to Strategy Framework

Deployed strategies are built on the Blankly Strategy framework, which provides mechanisms for event-driven trading.

```mermaid
classDiagram
    class StrategyBase {
        +add_price_event()
        +add_bar_event()
        +add_scheduled_event()
        +add_tick_event()
        +add_orderbook_event()
        +start()
        +backtest()
    }
    
    class Strategy {
        +backtest()
        +start()
        +setup_model()
        +add_prices()
    }
    
    class Model {
        +backtest()
        +run()
        +main()
        +teardown()
    }
    
    class StrategyStructure {
        +construct_strategy()
        +rest_event()
        +run_price_events()
        +run_backtest()
        +run_live()
    }
    
    StrategyBase <|-- Strategy
    Model <|-- StrategyStructure
    Strategy *-- StrategyStructure : uses
```

Sources: [blankly/frameworks/strategy/strategy_base.py:41-302](), [blankly/frameworks/strategy/strategy.py:36-380](), [blankly/frameworks/model/model.py:34-113]()

The deployment process packages your strategy and its configuration, which references the Blankly framework code that will be available in the deployment environment.

## API Interaction

The deployment process interacts with the Blankly platform through the API client.

```mermaid
classDiagram
    class API {
        +__request()
        +exchange_token()
        +deploy()
        +backtest()
        +create_model()
        +list_models()
        +generate_keys()
    }
    
    class CLI {
        +login()
        +deploy()
        +backtest()
        +init()
        +run()
    }
    
    CLI --> API : uses
```

Sources: [blankly/deployment/api.py:30-202](), [blankly/deployment/cli.py:597-872]()

### API Methods

The `API` class provides methods for interacting with the Blankly platform:

| Method | Purpose |
|--------|---------|
| `deploy()` | Upload and deploy a model |
| `backtest()` | Submit a model for backtesting |
| `create_model()` | Create a new model in the platform |
| `list_models()` | List existing models |
| `generate_keys()` | Generate API credentials |
| `get_plans()` | Retrieve available deployment plans |

Sources: [blankly/deployment/api.py:127-138](), [blankly/deployment/api.py:148-160](), [blankly/deployment/api.py:162-172]()

## Troubleshooting

### Authentication Issues

If you encounter authentication issues:

1. Try logging out and logging back in:
   ```
   blankly logout
   blankly login
   ```

2. Check if your token is valid. Tokens are stored in a temporary file and may expire.

Sources: [blankly/deployment/cli.py:403-445](), [blankly/deployment/cli.py:744-749]()

### Deployment Failures

If deployment fails:

1. Check the error message from the API response
2. Ensure your `blankly.json` is properly configured
3. Verify that your Python version is supported
4. Check that your code doesn't have syntax errors
5. Make sure your dependencies are properly specified in `requirements.txt`

Sources: [blankly/deployment/cli.py:635-637]()

### Configuration Issues

If you encounter issues with your configuration:

1. Check the structure of your `blankly.json` file
2. Ensure all required fields are present
3. Verify that your model type is correctly specified
4. For screeners, ensure the schedule is properly formatted

Sources: [blankly/deployment/cli.py:185-278]()

## Summary

The Blankly deployment process takes your locally developed trading strategy and deploys it to the Blankly platform for live execution or scheduled running. The process involves authenticating with the platform, configuring your model, packaging your code, selecting a deployment plan, and uploading to the platform. The `blankly.json` file serves as the central configuration for deployment, specifying model metadata, Python version, and other deployment parameters.

---

# Page: Reporting and Monitoring

# Reporting and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/deployment/api.py](blankly/deployment/api.py)
- [blankly/deployment/cli.py](blankly/deployment/cli.py)
- [blankly/deployment/reporter_headers.py](blankly/deployment/reporter_headers.py)
- [blankly/exchanges/orders/limit_order.py](blankly/exchanges/orders/limit_order.py)
- [blankly/exchanges/orders/market_order.py](blankly/exchanges/orders/market_order.py)
- [blankly/exchanges/orders/order.py](blankly/exchanges/orders/order.py)
- [blankly/exchanges/strategy_logger.py](blankly/exchanges/strategy_logger.py)
- [blankly/frameworks/model/model.py](blankly/frameworks/model/model.py)
- [blankly/frameworks/strategy/strategy.py](blankly/frameworks/strategy/strategy.py)
- [blankly/frameworks/strategy/strategy_base.py](blankly/frameworks/strategy/strategy_base.py)

</details>



## Overview

The Blankly Finance framework includes a robust reporting and monitoring system designed to track strategy execution, monitor orders, and provide notifications about important events. This system integrates with the strategy framework and offers visibility into both live and backtested trading activities.

Key capabilities of the reporting and monitoring system include:

- Automatic tracking of strategy execution and orders
- Order annotation for better context and record-keeping
- Multi-channel notifications (email, text messages, Google Chat)
- Live variable monitoring
- Integration with the Blankly platform for visualization

For information about deploying models to enable full monitoring capabilities, see [Deployment Process](#5.2).

Sources: [blankly/deployment/reporter_headers.py:30-191](), [blankly/exchanges/strategy_logger.py:30-196]()

## Reporting Architecture

The Blankly reporting architecture consists of several key components that work together to collect, process, and present monitoring data.

### Architecture Overview

```mermaid
graph TD
    A["User Strategy"] --> B["StrategyBase"]
    B -->|"auto-registers"| C["Reporter"]
    B --> D["StrategyLogger"]
    D -->|"wraps"| E["Exchange Interface"]
    E --> F["Exchange API"]
    C --> G["Notification System"]
    C --> H["Blankly Platform"]
    
    D -->|"log_market_order"| C
    D -->|"log_limit_order"| C
    D -->|"update_order"| C
    
    I["Order Object"] -->|"annotate()"| C
```

### Reporter Class

The `Reporter` class serves as the central hub for all reporting functionality. It provides methods for:

- Exporting strategies with `export_strategy()`
- Exporting screeners with `export_screener()`
- Logging orders with `log_market_order()` and `log_limit_order()`
- Tracking order updates with `update_order()`
- Sending notifications through `email()`, `text()`, and `chat()`
- Monitoring variables with `export_live_var()`

Sources: [blankly/deployment/reporter_headers.py:30-90](), [blankly/deployment/reporter_headers.py:132-227]()

### Strategy Logger

The `StrategyLogger` class acts as a middleware that intercepts trading operations and logs them. It wraps the exchange interface and adds logging functionality to key methods:

```mermaid
graph TD
    A["Strategy"] --> B["StrategyLogger"]
    B -->|"wraps"| C["Exchange Interface"]
    
    B -->|"market_order()"| D["log_market_order()"]
    B -->|"limit_order()"| E["log_limit_order()"]
    B -->|"get_order()"| F["update_order()"]
    
    D --> G["Reporter"]
    E --> G
    F --> G
```

When a trading operation occurs, the StrategyLogger intercepts it, passes it to the underlying exchange interface, and also logs it through the Reporter.

Sources: [blankly/exchanges/strategy_logger.py:30-196](), [blankly/frameworks/strategy/strategy_base.py:41-68]()

## Order Tracking and Annotation

The system automatically tracks all orders placed through the strategy framework, providing visibility into trading activities without requiring additional code.

### Order Tracking Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Strategy as "Strategy"
    participant Logger as "StrategyLogger"
    participant Interface as "Exchange Interface"
    participant Reporter as "Reporter"
    
    User->>Strategy: interface.market_order(symbol, side, size)
    Strategy->>Logger: market_order(symbol, side, size)
    Logger->>Interface: market_order(symbol, side, size)
    Interface-->>Logger: Return order object
    Logger->>Reporter: log_market_order(order_data, exchange_type)
    Reporter-->>Reporter: Record order information
    Logger-->>Strategy: Return order object
    Strategy-->>User: Return order object
```

### Market and Limit Orders

The `StrategyLogger` logs different information for different order types:

| Order Type    | Information Logged                              |
|---------------|------------------------------------------------|
| Market Order  | Symbol, Exchange, Size, ID, Side                |
| Limit Order   | Symbol, Exchange, Size, ID, Side, Price         |

Sources: [blankly/exchanges/strategy_logger.py:93-124]()

### Order Annotation

Orders can be annotated with additional information for monitoring and record-keeping. The `Order` class provides an `annotate()` method:

```python
def annotate(self, annotation: str) -> None:
    """
    Add an annotation to the order on the platform
    """
    return blankly.reporter.annotate_order(self.get_id(), annotation)
```

Annotations can record the reasoning behind trades, add context about market conditions, or provide other information for later review.

Sources: [blankly/exchanges/orders/order.py:137-141]()

## Notification System

Blankly provides multiple notification channels for alerting users about important events. These notifications allow users to stay informed about strategy operation without constant manual monitoring.

### Notification Channels

```mermaid
graph TD
    A["Reporter"] --> B["Email Notification"]
    A --> C["Text Message"]
    A --> D["Google Chat"]
    
    B -->|"SMTP"| E["User Email Inbox"]
    C -->|"SMS Gateway"| F["User Mobile Phone"]
    D -->|"Webhook"| G["Google Chat Space"]
```

### Email Notifications

The email notification system sends messages to the specified email address, configured in the `notify.json` file or through platform settings.

```python
# Send an email notification
blankly.reporter.email("Strategy has started trading successfully")
```

Sources: [blankly/deployment/reporter_headers.py:183-190](), [blankly/deployment/reporter_headers.py:161-182]()

### Text Message Alerts

Text messages can be sent to a user's phone number for time-sensitive notifications, requiring configuration including the phone number and carrier.

```python
# Send a text message
blankly.reporter.text("Alert: BTC price has dropped by 5%")
```

The system supports multiple carriers through email-to-SMS gateways:

| Carrier       | Gateway Domain          |
|---------------|-------------------------|
| AT&T          | @txt.att.net            |
| T-Mobile      | @tmomail.net            |
| Verizon       | @vtext.com              |
| Sprint        | @messaging.sprintpcs.com|
| And others    | Various domains         |

Sources: [blankly/deployment/reporter_headers.py:132-159]()

### Google Chat Integration

Blankly supports sending notifications to Google Chat spaces through webhooks, allowing for team-wide notifications.

```python
# Send a message to Google Chat
blankly.reporter.chat("New trade: Bought 0.1 BTC at $50,000")
```

Sources: [blankly/deployment/reporter_headers.py:192-227]()

## Monitoring Deployed Models

Models deployed through the CLI can be monitored on the Blankly platform, providing insights into performance, order history, and other metrics.

### Deployment and Monitoring Flow

```mermaid
graph TD
    A["Local Model"] --> B["blankly deploy Command"]
    B --> C["Blankly API"]
    C --> D["Blankly Platform"]
    D --> E["Model Dashboard"]
    
    E --> F["Performance Metrics"]
    E --> G["Order History"]
    E --> H["Logs & Notifications"]
```

### Deploying for Monitoring

Models are deployed to the Blankly platform using the `blankly deploy` command:

1. Authenticate with the platform
2. Package model files
3. Select a deployment plan
4. Upload and deploy the model
5. View monitoring on the model dashboard

After deployment, the dashboard provides a comprehensive view of the model's performance, including metrics, order history, logs, and live variables.

Sources: [blankly/deployment/cli.py:604-644](), [blankly/deployment/api.py:127-138]()

### Backtest Monitoring

Backtests can also be monitored on the platform using the `blankly backtest` command. This runs a backtest on the platform with results available for analysis and comparison.

```bash
blankly backtest
```

The command uploads the model, runs the backtest on the platform, and provides a link to view the results.

Sources: [blankly/deployment/cli.py:763-798](), [blankly/deployment/api.py:148-160]()

## Live Variable Monitoring

The Reporter provides functionality for exporting variables from your strategy for monitoring on the platform, allowing tracking of important metrics as your strategy runs.

```python
# Create a variable to monitor
current_rsi = 32.5

# Export the variable for monitoring
blankly.reporter.export_live_var(current_rsi, "RSI", "Current RSI value for BTC")

# Later, update the variable
current_rsi = 45.2
# The platform will reflect the updated value
```

Live variables are useful for monitoring internal strategy state, calculated indicators, or other values that help understand strategy behavior.

Sources: [blankly/deployment/reporter_headers.py:36-55]()

## Common Usage Patterns

Here are some effective patterns for utilizing the reporting and monitoring system:

### Regular Status Updates

Send periodic notifications about strategy status:

```python
def status_update(state):
    portfolio_value = state.interface.account['portfolio_value']
    blankly.reporter.email(f"Daily update: Portfolio value is ${portfolio_value}")

# Add a scheduled event that runs daily
strategy.add_scheduled_event(status_update, "1d")
```

### Critical Alert Thresholds

Send alerts when certain thresholds are crossed:

```python
def price_event(price, symbol, state):
    if price < state.variables['alert_threshold']:
        blankly.reporter.text(f"Alert: {symbol} price has dropped below ${state.variables['alert_threshold']}")
    
    # Trading logic...

# Initialize with alert threshold
strategy.add_price_event(price_event, "BTC-USD", "1h", variables={'alert_threshold': 45000})
```

### Trade Annotations

Annotate all trades with the signals that triggered them:

```python
def price_event(price, symbol, state):
    rsi = calculate_rsi(state.variables['history'])
    
    if rsi < 30:
        order = state.interface.market_order(symbol, 'buy', 0.1)
        order.annotate(f"RSI oversold signal: {rsi}")
    elif rsi > 70:
        order = state.interface.market_order(symbol, 'sell', 0.1)
        order.annotate(f"RSI overbought signal: {rsi}")
```

Sources: [blankly/frameworks/strategy/strategy_base.py:83-101](), [blankly/frameworks/strategy/strategy.py:230-381]()

## Configuration

The notification system is configured through the `notify.json` file, which specifies settings for email, text, and chat notifications:

```json
{
  "email": {
    "port": 465,
    "smtp_server": "smtp.gmail.com",
    "sender_email": "your.email@gmail.com",
    "receiver_email": "your.email@gmail.com",
    "password": "your-app-password"
  },
  "text": {
    "provider": "t_mobile",
    "phone_number": "1234567890"
  },
  "chat": {
    "webhook_url": "https://chat.googleapis.com/v1/spaces/..."
  }
}
```

When deploying models to the Blankly platform, notification settings can also be configured through the platform interface, which will override the local settings.

Sources: [blankly/deployment/reporter_headers.py:139-153](), [blankly/deployment/reporter_headers.py:166-174](), [blankly/deployment/reporter_headers.py:214-216]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)

</details>



The Blankly Finance framework provides a comprehensive set of utilities and helper functions that support the core functionality of the trading platform. These utilities handle common tasks like configuration management, data processing, symbol standardization, and order management, enabling a consistent experience across different exchanges and reducing code duplication throughout the framework.

This page provides an overview of these utilities, their purpose, and how they're used within the Blankly ecosystem. For information about data management specifically, see [Data Management](#6.1), and for details about websocket management, see [Websocket Managers](#6.2).

## Core Utilities Architecture

The utilities in Blankly can be categorized into several functional areas that work together to support the framework's operations.

```mermaid
graph TD
    A["Settings Management"] --> B["Configuration Files"]
    B --> C["Default Settings"]
    B --> D["User Preferences"]
    
    E["Data Processing"] --> F["Symbol Conversion"]
    E --> G["Time Handling"]
    E --> H["Dictionary Processing"]
    
    I["Order Management"] --> J["Order Utilities"]
    I --> K["Price Processing"]
    
    L["User Feedback"] --> M["Progress Reporting"]
    L --> N["Email/Notifications"]
    
    O["Utility Decorators"] --> P["Order Protection"]
    O --> Q["Base Asset Enforcement"]
```

Sources: [blankly/utils/utils.py:1-869]()

## Settings Management System

The settings management system provides a way to load, validate, and cache configuration settings with default fallbacks. It's designed to make configuration straightforward while ensuring required settings are always available.

```mermaid
classDiagram
    class __BlanklySettings {
        -settings_cache: dict
        -default_path: str
        -default_settings: dict
        -not_found_err: str
        -allow_nonexistent: bool
        +load(override_path, override_allow_nonexistent): dict
        +write(json_information, override_path): void
        -__compare_dicts(default_settings, user_settings): dict
    }
    
    __BlanklySettings <|-- "general_settings"
    __BlanklySettings <|-- "backtest_settings"
    __BlanklySettings <|-- "notify_settings"
    __BlanklySettings <|-- "deployment_settings"
    
    class "UserCode" {
    }
    
    "UserCode" --> "general_settings" : load_user_preferences()
    "UserCode" --> "backtest_settings" : load_backtest_preferences()
    "UserCode" --> "notify_settings" : load_notify_preferences()
    "UserCode" --> "deployment_settings" : load_deployment_settings()
```

Sources: [blankly/utils/utils.py:141-246]()

The settings system consists of:

1. **`__BlanklySettings` Class**: A utility class that manages loading and caching settings files.
2. **Default Settings**: Predefined configuration dictionaries that serve as fallbacks if user settings are missing.
3. **Loading Functions**: Helper functions like `load_user_preferences()` that encapsulate the settings loading logic.

### Configuration Files

Blankly uses several configuration files:

| File | Purpose | Loading Function |
|------|---------|------------------|
| `settings.json` | General exchange settings | `load_user_preferences()` |
| `backtest.json` | Backtesting configuration | `load_backtest_preferences()` |
| `notify.json` | Email notification settings | `load_notify_preferences()` |
| `blankly.json` | Deployment configuration | `load_deployment_settings()` |

When a configuration file is loaded, missing settings are automatically populated with defaults, and warnings are issued to inform the user of any defaults being applied.

```python
# Example of loading settings
from blankly.utils.utils import load_user_preferences

# Load with default path
settings = load_user_preferences()

# Or with custom path
settings = load_user_preferences('path/to/custom/settings.json')
```

Sources: [blankly/utils/utils.py:232-246]()

## Symbol Handling

The framework provides utilities for standardizing and converting symbols between different exchange formats.

```mermaid
graph TD
    A["to_blankly_symbol()"] --> B["Standardized format (e.g., BTC-USD)"]
    C["to_exchange_symbol()"] --> D["Exchange-specific format (varies by exchange)"]
    E["get_base_asset()"] --> F["Extract base currency (e.g., BTC from BTC-USD)"]
    G["get_quote_asset()"] --> H["Extract quote currency (e.g., USD from BTC-USD)"]
```

Sources: [blankly/utils/utils.py:328-382]()

### Key Symbol Functions

- **`to_blankly_symbol(symbol, exchange, quote_guess=None)`**: Converts exchange-specific symbols to Blankly's standard format (e.g., `BTCUSDT` → `BTC-USDT`).
- **`to_exchange_symbol(blankly_symbol, exchange)`**: Converts Blankly symbols back to exchange-specific formats.
- **`get_base_asset(symbol)`**: Extracts the base asset from a symbol (e.g., `BTC` from `BTC-USD`).
- **`get_quote_asset(symbol)`**: Extracts the quote asset from a symbol (e.g., `USD` from `BTC-USD`).

```python
# Example usage
from blankly.utils.utils import to_blankly_symbol, get_base_asset

# Convert from Binance format to Blankly format
blankly_symbol = to_blankly_symbol('BTCUSDT', 'binance')  # Returns 'BTC-USDT'

# Extract the base asset
base = get_base_asset('BTC-USD')  # Returns 'BTC'
```

Sources: [blankly/utils/utils.py:328-382]()

## Dictionary Processing

Blankly includes several utilities for processing and transforming dictionaries, which are especially useful for handling exchange responses and ensuring a consistent interface.

```mermaid
graph TD
    A["rename_to()"] --> B["Renames dictionary keys"]
    C["isolate_specific()"] --> D["Extracts specific keys from dictionary"]
    E["compare_dictionaries()"] --> F["Checks for consistent structure"]
    G["AttributeDict"] --> H["Dot notation access to dictionary items"]
```

Sources: [blankly/utils/utils.py:384-550](), [blankly/utils/utils.py:669-687]()

### Key Dictionary Functions

- **`rename_to(keys_array, renaming_dictionary)`**: Renames keys in a dictionary according to a mapping.
- **`isolate_specific(needed, compare_dictionary)`**: Creates a new dictionary with only the specified keys.
- **`compare_dictionaries(dict1, dict2, force_exchange_specific=True)`**: Compares two dictionaries to check if they have the same structure.
- **`AttributeDict` class**: Extends the dictionary class to allow attribute-style access (e.g., `dict.key` instead of `dict['key']`).

These utilities are extensively used in exchange interfaces to normalize data between different exchanges.

Sources: [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:104](), [blankly/exchanges/interfaces/binance/binance_interface.py:156]()

## Time and Date Utilities

The framework provides functions for working with different time formats, which is crucial for historical data and scheduling.

```mermaid
graph TD
    A["epoch_from_iso8601()"] --> B["Converts ISO8601 string to epoch timestamp"]
    C["iso8601_from_epoch()"] --> D["Converts epoch timestamp to ISO8601 string"]
    E["convert_input_to_epoch()"] --> F["Flexible conversion of various formats to epoch"]
    G["convert_epochs()"] --> H["Normalizes epoch timestamps"]
    I["ceil_date()"] --> J["Rounds up a datetime to nearest interval"]
```

Sources: [blankly/utils/utils.py:262-278](), [blankly/utils/utils.py:460-468](), [blankly/utils/utils.py:664-667]()

### Key Time Functions

- **`epoch_from_iso8601(iso8601)`**: Converts an ISO8601 timestamp string to epoch time.
- **`iso8601_from_epoch(epoch)`**: Converts an epoch timestamp to ISO8601 format.
- **`convert_input_to_epoch(value)`**: Flexibly converts various time formats to epoch time.
- **`convert_epochs(epoch)`**: Normalizes epoch times that might include decimals.
- **`ceil_date(date, **kwargs)`**: Rounds up a datetime to the next interval.

These functions simplify working with the different time formats used across exchanges and within Blankly itself.

Sources: [blankly/utils/utils.py:262-278]()

## Order Management Utilities

Blankly provides utilities to simplify order creation and management across different exchanges.

```mermaid
graph TD
    A["build_order_info()"] --> B["Creates standardized order dictionary"]
    C["order_protection Decorator"] --> D["Prevents live orders in backtesting"]
    E["enforce_base_asset Decorator"] --> F["Ensures consistent handling of base assets"]
    G["trunc()"] --> H["Truncates values for precision requirements"]
```

Sources: [blankly/utils/utils.py:699-707](), [blankly/utils/utils.py:771-796](), [blankly/utils/utils.py:860-868]()

### Key Order Functions

- **`build_order_info(price, side, size, symbol, type_)`**: Creates a standardized order information dictionary.
- **`order_protection` decorator**: Prevents live orders from being executed in a backtesting environment.
- **`enforce_base_asset` decorator**: Ensures that functions like `get_account` always receive the base asset.
- **`trunc(number, decimals)`**: Truncates a number to a specified number of decimal places, which is useful for order sizing.

These utilities ensure consistent order handling across different exchange interfaces.

Sources: [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:167-169](), [blankly/exchanges/interfaces/binance/binance_interface.py:331-332]()

## Data Processing and Analysis

Blankly includes utilities for processing and analyzing price data, which are essential for backtesting and strategy development.

```mermaid
graph TD
    A["split_df()"] --> B["Splits dataframe into groups"]
    C["get_ohlcv()"] --> D["Extracts OHLCV data from candles"]
    E["aggregate_candles()"] --> F["Aggregates 1m data to larger timeframes"]
    G["get_ohlcv_from_list()"] --> H["Creates OHLCV data from tick data"]
    I["trim_df_time_column()"] --> J["Filters dataframe by time range"]
```

Sources: [blankly/utils/utils.py:579-608](), [blankly/utils/utils.py:634-661](), [blankly/utils/utils.py:828-832]()

### Key Data Processing Functions

- **`split_df(df, n)`**: Splits a dataframe into groups of n rows.
- **`get_ohlcv(candles, n, from_zero)`**: Creates resampled OHLCV data from candles.
- **`aggregate_candles(history, aggregation_size)`**: Aggregates candle data to larger timeframes.
- **`get_ohlcv_from_list(tick_list, last_price)`**: Creates OHLCV data from a list of price ticks.
- **`trim_df_time_column(df, epoch_start, epoch_stop)`**: Filters a dataframe by time range.

These functions help with processing price data for analysis and backtesting.

Sources: [blankly/utils/utils.py:579-608]()

## User Feedback and Reporting

The framework includes utilities for providing feedback to users during execution.

```mermaid
graph TD
    A["update_progress()"] --> B["Displays console progress bar"]
    C["info_print()"] --> D["Prints information messages"]
    E["pretty_print_json()"] --> F["Formats JSON for display"]
    G["Email Class"] --> H["Simplifies sending email notifications"]
```

Sources: [blankly/utils/utils.py:553-576](), [blankly/utils/utils.py:710-716](), [blankly/utils/utils.py:252-259](), [blankly/utils/utils.py:719-747]()

### Key Feedback Functions

- **`update_progress(progress)`**: Displays a console progress bar.
- **`info_print(message)`**: Prints information messages to stderr.
- **`pretty_print_json(json_object, actually_print=True)`**: Formats and optionally prints JSON.
- **`Email` class**: Simplifies sending email notifications.

These utilities improve the user experience by providing feedback during long-running operations and enabling notifications.

Sources: [blankly/utils/utils.py:553-576](), [blankly/utils/utils.py:719-747]()

## Integration with Exchange Interfaces

The utilities are extensively used by exchange interfaces to ensure consistent behavior across different exchanges.

```mermaid
flowchart TD
    A["Utils and Helpers"] --> B["Standardization"]
    A --> C["Error Handling"]
    A --> D["Data Processing"]
    
    B --> E["Symbol Format"]
    B --> F["Response Format"]
    B --> G["Order Format"]
    
    C --> H["API Exceptions"]
    C --> I["Order Protection"]
    
    D --> J["Historical Data"]
    D --> K["Account Info"]
    
    E -.-> L["Exchange Interfaces"]
    F -.-> L
    G -.-> L
    H -.-> L
    I -.-> L
    J -.-> L
    K -.-> L
    
    L --> M["Coinbase Pro"]
    L --> N["Binance"]
    L --> O["Alpaca"]
    L --> P["Kucoin"]
    L --> Q["Other Exchanges"]
```

Sources: [blankly/exchanges/interfaces/exchange_interface.py:22](), [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:32](), [blankly/exchanges/interfaces/binance/binance_interface.py:24](), [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:24](), [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:24]()

### Example of Utility Usage in Exchange Interfaces

Exchange interfaces use utilities like `isolate_specific` to normalize responses, `to_blankly_symbol` to standardize symbols, and decorators like `order_protection` to add safety features.

```python
# Example from AlpacaInterface.market_order
@utils.order_protection
def market_order(self, symbol, side, size) -> MarketOrder:
    needed = self.needed['market_order']
    order = utils.build_order_info(0, side, size, symbol, 'market')
    
    response = self.calls.submit_order(symbol, side=side, type='market', time_in_force='day', qty=size)
    
    response = self._fix_response(needed, response)
    return MarketOrder(order, response, self)
```

These utilities ensure that despite differences in the underlying exchange APIs, Blankly provides a consistent interface to the user.

Sources: [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:214-224]()

## Conclusion

The utilities and helpers in Blankly Finance provide a foundation for the framework's functionality, enabling:

1. Consistent configuration through settings management
2. Standardized symbol handling across exchanges
3. Normalized dictionary processing for exchange responses
4. Consistent time and date handling
5. Safe order management with protections
6. Price data processing for analysis
7. User feedback and reporting

These utilities work behind the scenes to create a seamless trading experience across different exchanges, simplifying both live trading and backtesting workflows.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/data/__init__.py](blankly/data/__init__.py)
- [blankly/data/data_reader.py](blankly/data/data_reader.py)
- [blankly/data/templates/__init__.py](blankly/data/templates/__init__.py)
- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/exchanges/interfaces/paper_trade/abc_backtest_controller.py](blankly/exchanges/interfaces/paper_trade/abc_backtest_controller.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)

</details>



## Purpose and Scope

This document explains how Blankly Finance manages financial data for algorithmic trading. It covers how to read, transform, and utilize price history (OHLCV), tick data, and event data from both exchanges and custom sources. For information about real-time data streams, see [Websocket Managers](#6.2).

## Data Types and Formats

Blankly supports several types of financial data:

```mermaid
graph TD
    A["Data Types"] --> A1["OHLCV Data"]
    A --> A2["Tick Data"]
    A --> A3["Event Data"]
    
    B["Data Formats"] --> B1["CSV Files"]
    B --> B2["JSON Files"]
    B --> B3["Pandas DataFrames"]
    
    A1 --> C1["PriceReader"]
    A2 --> C2["TickReader"]
    A3 --> C3["EventReader/JsonEventReader"]
    
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B2 --> C3
    B3 --> C1
```

### OHLCV Data

Open, High, Low, Close, Volume data typically used for candlestick charts and trading strategies. In Blankly, this data is represented as pandas DataFrames with the following columns:

| Column | Description |
|--------|-------------|
| time   | Timestamp (epoch seconds) |
| open   | Opening price |
| high   | Highest price |
| low    | Lowest price |
| close  | Closing price |
| volume | Trading volume |

Example CSV format:
```
time,open,high,low,close,volume
1609459200,29277.10,29286.65,29277.10,29282.85,0.45
1609459260,29282.85,29289.05,29282.85,29289.05,0.03
```

Example JSON format:
```json
{
    "BTC-USD": {
        "time": [1609459200, 1609459260],
        "open": [29277.10, 29282.85],
        "high": [29286.65, 29289.05],
        "low": [29277.10, 29282.85],
        "close": [29282.85, 29289.05],
        "volume": [0.45, 0.03]
    }
}
```

### Tick Data

Individual price updates at specific points in time, represented as a DataFrame with `time` and `price` columns.

Example CSV format:
```
time,price
1609459200,29282.85
1609459201,29283.10
```

### Event Data

Generic time-series data for custom events (like funding rates), represented as a DataFrame with `time` and `data` columns.

Example JSON format:
```json
{
    "event_type": {
        "time": [1609459200, 1609459260],
        "data": [{"key": "value"}, {"key": "value"}]
    }
}
```

Sources: [blankly/data/__init__.py](), [blankly/data/data_reader.py]()

## Data Reader Architecture

Blankly provides specialized readers for each data type:

```mermaid
classDiagram
    class DataReader {
        +data
        +_write_dataset()
    }
    class __FormatReader {
        +_convert_to_list()
        +_parse_df_prices()
        +_parse_csv_prices()
        +_parse_json_prices()
    }
    class PriceReader {
        +prices_info
        +__associate()
        +_guess_resolutions()
    }
    class EventReader {
    }
    class JsonEventReader {
        +__parse_json_events()
    }
    class FundingRateEventReader {
    }
    class TickReader {
    }
    
    DataReader <|-- __FormatReader
    __FormatReader <|-- PriceReader
    __FormatReader <|-- TickReader
    DataReader <|-- EventReader
    DataReader <|-- JsonEventReader
    EventReader <|-- FundingRateEventReader
```

### DataReader Base Class

All data readers inherit from the base `DataReader` class, which provides:

- A common interface for accessing data through the `data` property
- Methods for writing datasets with required columns
- Data type enumeration via `DataTypes` enum

### PriceReader

Used to read OHLCV price data from various sources:

```python
# Load from CSV
reader = PriceReader('data.csv', 'BTC-USD')
# Or load from a pandas DataFrame
reader = PriceReader(my_dataframe, 'BTC-USD')
# Access the data
price_data = reader.data['BTC-USD']
```

The `PriceReader` automatically determines the data resolution and provides metadata through the `prices_info` property:

```python
resolution = reader.prices_info['BTC-USD']['resolution']  # Resolution in seconds
start_time = reader.prices_info['BTC-USD']['start_time']  # Start time (epoch)
stop_time = reader.prices_info['BTC-USD']['stop_time']    # Stop time (epoch)
```

### TickReader

Reads tick data from CSV files:

```python
reader = TickReader('ticks.csv', 'BTC-USD')
tick_data = reader.data['BTC-USD']
```

### Event Readers

Read event data from dictionaries or JSON files:

```python
# From a JSON file
reader = JsonEventReader('events.json')
# Access the data by event type
event_data = reader.data['event_type']
```

### FundingRateEventReader

Specifically for reading funding rate events from futures exchange interfaces:

```python
reader = FundingRateEventReader('BTC-USDT', start_time, end_time, futures_interface)
funding_data = reader.data['__blankly__funding_rate']
```

Sources: [blankly/data/data_reader.py:47-266]()

## Fetching Data from Exchanges

Each exchange interface provides a `get_product_history` method that returns OHLCV data for a given symbol, time range, and resolution.

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant Exchange
    
    User->>Interface: get_product_history(symbol, start, stop, resolution)
    Interface->>Exchange: API call to fetch historical data
    Exchange-->>Interface: Raw historical data
    Interface->>Interface: Parse and format data
    Interface-->>User: Pandas DataFrame with OHLCV data
```

Example usage:

```python
interface = BinanceInterface('binance', binance_api)
data = interface.get_product_history('BTC-USDT', epoch_start, epoch_stop, 60)  # 1-minute data
```

Each exchange interface supports different time resolutions defined in their `valid_resolutions` list:

| Exchange | Supported Resolutions (seconds) |
|----------|--------------------------------|
| Binance | 60, 180, 300, 900, 1800, 3600, 7200, 14400, 21600, 28800, 43200, 86400, 259200, 604800, 2592000 |
| Coinbase Pro | 60, 300, 900, 3600, 21600, 86400 |
| Alpaca | 60, 300, 900, 3600, 86400 |
| Kucoin | 60, 180, 300, 900, 1800, 3600, 7200, 14400, 21600, 28800, 43200, 86400, 604800 |

Sources: [blankly/exchanges/interfaces/binance/binance_interface.py:434-512](), [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:434-512](), [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:371-512](), [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:434-523]()

## Data Management Utilities

Blankly provides utilities for manipulating and transforming financial data:

### Time Conversion Functions

```python
# Convert ISO8601 to epoch
epoch_time = utils.epoch_from_iso8601('2021-01-01T00:00:00Z')

# Convert epoch to ISO8601
iso_time = utils.iso8601_from_epoch(1609459200)

# Normalize large epoch values (milliseconds to seconds)
normalized_epoch = utils.convert_epochs(1609459200000)  # Returns 1609459200
```

### Data Transformation Functions

```python
# Aggregate 1-minute candles to 15-minute candles
aggregated_data = utils.aggregate_candles(one_minute_data, 15)

# Convert tick data to OHLCV format
ohlcv_data = utils.get_ohlcv_from_list(tick_list, last_price)

# Trim a DataFrame to a specific time range
trimmed_df = utils.trim_df_time_column(df, epoch_start, epoch_stop)

# Extract price data at a specific resolution
price_data = utils.extract_price_by_resolution(prices, symbol, epoch_start, epoch_stop, resolution)

# Aggregate prices by resolution
aggregated_prices = utils.aggregate_prices_by_resolution(price_dict, symbol, resolution, data)
```

### Symbol Handling

```python
# Convert exchange symbol to Blankly symbol format
blankly_symbol = utils.to_blankly_symbol('BTCUSDT', 'binance')  # Returns 'BTC-USDT'

# Convert Blankly symbol to exchange-specific format
exchange_symbol = utils.to_exchange_symbol('BTC-USDT', 'binance')  # Returns 'BTCUSDT'

# Get base asset from symbol
base_asset = utils.get_base_asset('BTC-USDT')  # Returns 'BTC'

# Get quote asset from symbol
quote_asset = utils.get_quote_asset('BTC-USDT')  # Returns 'USDT'
```

Sources: [blankly/utils/utils.py:262-278](), [blankly/utils/utils.py:579-856](), [blankly/utils/utils.py:328-366]()

## Integration with Backtesting

The data management system integrates with the backtesting engine, providing various methods to add data to backtests:

```mermaid
sequenceDiagram
    participant Strategy
    participant BacktestController
    participant DataReader
    participant PaperTradeInterface
    
    Strategy->>BacktestController: add_prices('BTC-USD', '1d')
    BacktestController->>DataReader: Fetch or load price data
    DataReader-->>BacktestController: Price data
    BacktestController->>PaperTradeInterface: Initialize with price data
    
    loop For each time step
        BacktestController->>Strategy: Execute price events with current price
        Strategy->>PaperTradeInterface: Place orders (if strategy triggers)
        PaperTradeInterface->>PaperTradeInterface: Update account state
        BacktestController->>BacktestController: value_account()
    end
    
    BacktestController-->>Strategy: Return backtest results
```

The `ABCBacktestController` abstract class defines methods for adding different types of data:

```python
# Add price data from exchanges
backtest.add_prices('BTC-USD', '1d', to='1y')  # Get 1 day candles for the past year

# Add custom price data
backtest.add_custom_prices(price_reader)

# Add custom events
backtest.add_custom_events(event_reader)

# Add tick data
backtest.add_tick_events(tick_reader)
```

This data is then used by the backtesting engine to simulate market conditions for strategy testing.

Sources: [blankly/exchanges/interfaces/paper_trade/abc_backtest_controller.py]()

## Data Caching and Settings

Blankly provides settings for controlling data caching behavior. These are defined in the `backtest.json` configuration file:

```json
{
    "settings": {
        "cache_location": "./price_caches",
        "continuous_caching": true
    }
}
```

- `cache_location`: Directory where price data is cached
- `continuous_caching`: Whether to continuously save price data to cache

The settings can be loaded and modified programmatically:

```python
# Load backtest settings
settings = utils.load_backtest_preferences()

# Write modified settings
utils.write_backtest_preferences(modified_settings)
```

Sources: [blankly/utils/utils.py:84-102](), [blankly/utils/utils.py:236-245]()

## Practical Examples

### Working with OHLCV Data

```python
# Load historical data from an exchange
interface = BinanceInterface('binance', api)
start_time = time.time() - (86400 * 30)  # 30 days ago
end_time = time.time()
data = interface.get_product_history('BTC-USDT', start_time, end_time, 3600)  # 1-hour candles

# Aggregate to 4-hour candles
four_hour_data = utils.aggregate_candles(data, 4)

# Save to CSV for later use
four_hour_data.to_csv('btc_4h_data.csv', index=False)

# Later, load from CSV
reader = PriceReader('btc_4h_data.csv', 'BTC-USDT')
loaded_data = reader.data['BTC-USDT']
```

### Custom Events in Backtesting

```python
# Create a custom event reader
from blankly.data.data_reader import EventReader

# Dictionary of events: {timestamp: event_data}
events = {
    1609459200: {"news": "positive", "impact": 0.8},
    1609545600: {"news": "negative", "impact": -0.6}
}

# Create event reader
reader = EventReader('news_events', events)

# Add to backtest
strategy = MyStrategy()
backtest = strategy.backtest()
backtest.add_custom_events(reader)
```

Sources: Examples constructed from [blankly/data/data_reader.py]() and [blankly/utils/utils.py]()

---

# Page: Websocket Managers

# Websocket Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/PENDING.md](blankly/PENDING.md)
- [blankly/__init__.py](blankly/__init__.py)
- [blankly/exchanges/abc_exchange_websocket.py](blankly/exchanges/abc_exchange_websocket.py)
- [blankly/exchanges/interfaces/binance/binance_websocket.py](blankly/exchanges/interfaces/binance/binance_websocket.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_websocket.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_websocket.py)
- [blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py](blankly/exchanges/interfaces/paper_trade/futures/futures_paper_trade.py)
- [blankly/exchanges/interfaces/paper_trade/paper_trade.py](blankly/exchanges/interfaces/paper_trade/paper_trade.py)
- [blankly/exchanges/interfaces/websocket.py](blankly/exchanges/interfaces/websocket.py)
- [blankly/exchanges/managers/general_stream_manager.py](blankly/exchanges/managers/general_stream_manager.py)
- [blankly/exchanges/managers/orderbook_manager.py](blankly/exchanges/managers/orderbook_manager.py)
- [blankly/exchanges/managers/ticker_manager.py](blankly/exchanges/managers/ticker_manager.py)
- [blankly/exchanges/managers/websocket_manager.py](blankly/exchanges/managers/websocket_manager.py)

</details>



Websocket Managers in the Blankly Finance framework provide a standardized interface for creating and managing real-time data streams from various cryptocurrency and stock exchanges. These managers abstract away the complexity of working with different exchange-specific websocket implementations, allowing users to focus on developing trading strategies rather than handling the intricacies of each exchange's API.

## Overview

The Websocket Manager system provides three specialized managers for different types of data streams:

1. **TickerManager** - For receiving real-time price updates
2. **OrderbookManager** - For tracking order book changes 
3. **GeneralManager** - For connecting to other websocket channels not covered by the specialized managers

These managers handle connection creation, maintenance, and data processing, delivering clean, exchange-agnostic data to your callbacks.

Sources:
- [blankly/__init__.py:35-37]()
- [blankly/exchanges/managers/websocket_manager.py:22-29]()

## Architecture

```mermaid
classDiagram
    class ABCExchangeWebsocket {
        <<abstract>>
        +is_websocket_open()
        +append_callback()
        +get_most_recent_tick()
        +get_most_recent_time()
        +get_time_feed()
        +get_feed()
        +get_response()
        +close_websocket()
        +restart_ticker()
    }
    
    class WebsocketManager {
        +websockets
        +preferences
        +close_all_websockets()
        +get_ticker()
        +get_all_tickers()
        +append_callback()
        +is_websocket_open()
        +get_most_recent_time()
        +get_time_feed()
        +get_feed()
        +get_response()
        +close_websocket()
        +restart_ticker()
        +get_most_recent_tick()
    }
    
    class TickerManager {
        +create_ticker()
    }
    
    class OrderbookManager {
        +create_orderbook()
        +get_most_recent_orderbook()
        +append_orderbook_callback()
    }
    
    class GeneralManager {
        +create_general_connection()
    }
    
    ABCExchangeWebsocket <|-- WebsocketManager
    WebsocketManager <|-- TickerManager
    WebsocketManager <|-- OrderbookManager
    WebsocketManager <|-- GeneralManager
```

The diagram shows the inheritance hierarchy of websocket managers. `ABCExchangeWebsocket` defines the abstract interface that all exchange implementations must follow. `WebsocketManager` provides the common functionality, which is then specialized by the three manager types.

Sources:
- [blankly/exchanges/abc_exchange_websocket.py:22-60]()
- [blankly/exchanges/managers/websocket_manager.py:22-167]()
- [blankly/exchanges/managers/ticker_manager.py:32-201]() 
- [blankly/exchanges/managers/orderbook_manager.py:77-642]()
- [blankly/exchanges/managers/general_stream_manager.py:32-190]()

## Websocket Implementation

```mermaid
classDiagram
    class Websocket {
        <<abstract>>
        +start_websocket()
        +log_response()
        +is_websocket_open()
        +get_currency_id()
        +append_callback()
        +get_most_recent_tick()
        +get_most_recent_time()
        +get_time_feed()
        +get_feed()
        +get_response()
        +close_websocket()
        +on_open()*
        +on_error()*
        +on_message()*
        +on_close()*
    }
    
    class CoinbaseProTicker {
        +run_forever()
        +read_websocket()
        +on_message()
        +on_error()
        +on_close()
        +on_open()
        +restart_ticker()
    }
    
    class BinanceTicker {
        +read_websocket()
        +on_message()
        +on_error()
        +on_close()
        +on_open()
        +restart_ticker()
    }
    
    class FTXTicker
    class KucoinTicker
    class OkxTicker
    class AlpacaTicker
    
    Websocket <|-- CoinbaseProTicker
    Websocket <|-- BinanceTicker
    Websocket <|-- FTXTicker
    Websocket <|-- KucoinTicker
    Websocket <|-- OkxTicker
    Websocket <|-- AlpacaTicker
```

Each exchange implements its own websocket handler that inherits from the abstract `Websocket` class. These exchange-specific implementations handle the unique connection protocols, message formats, and authentication methods of their respective exchanges.

Sources:
- [blankly/exchanges/interfaces/websocket.py:29-163]()
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_websocket.py:53-213]()
- [blankly/exchanges/interfaces/binance/binance_websocket.py:28-114]()

## Data Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Manager as "WebsocketManager (TickerManager, OrderbookManager, GeneralManager)"
    participant WS as "Exchange Websocket"
    participant Exchange as "Exchange Server"
    
    User->>Manager: create_ticker/create_orderbook/create_general_connection
    Manager->>WS: Create websocket connection
    WS->>Exchange: Connect and subscribe to feed
    Exchange-->>WS: Connection acknowledgment
    
    User->>Manager: append_callback(my_callback_function)
    Manager->>WS: append_callback()
    
    loop Continuous data streaming
        Exchange-->>WS: Send real-time data
        WS->>WS: Process data
        WS->>Manager: Emit processed data
        Manager->>User: Invoke callback(data)
    end
    
    User->>Manager: get_most_recent_tick()
    Manager->>WS: get_most_recent_tick()
    WS-->>Manager: Return most recent data
    Manager-->>User: Return processed data
    
    User->>Manager: close_websocket()
    Manager->>WS: close_websocket()
    WS->>Exchange: Close connection
```

This sequence diagram illustrates the flow of data through the websocket system. The user interacts with the appropriate manager, which creates and manages the websocket connection. Data flows from the exchange to the user's callback functions, with the managers and websocket handlers processing and normalizing the data along the way.

Sources:
- [blankly/exchanges/managers/ticker_manager.py:61-201]()
- [blankly/exchanges/managers/orderbook_manager.py:99-642]()
- [blankly/exchanges/managers/general_stream_manager.py:41-150]()

## WebsocketManager Base Class

The `WebsocketManager` serves as the foundation for all specialized websocket managers. It provides common functionality for managing websocket connections, including:

- Connection management (opening, closing, restarting)
- Callback registration
- Data access methods (getting feeds, most recent data, etc.)

Key methods include:

| Method | Description |
|--------|-------------|
| `append_callback()` | Register a callback function to receive data |
| `close_websocket()` | Close a specific websocket connection |
| `close_all_websockets()` | Close all managed websocket connections |
| `get_most_recent_tick()` | Get the latest data point |
| `get_feed()` | Get the full data feed (buffer) |
| `restart_ticker()` | Restart a stopped websocket |

The manager handles the logic for determining which exchange and symbol to use, applying overrides when provided by the user.

Sources:
- [blankly/exchanges/managers/websocket_manager.py:22-167]()

## Specialized Managers

### TickerManager

The `TickerManager` is specialized for handling real-time price updates. It creates and manages ticker websockets for various exchanges and provides methods to access price data.

Key methods:
- `create_ticker(callback, log=None, override_symbol=None, override_exchange=None, **kwargs)` - Creates a ticker for a specific symbol and exchange

Usage example:
```python
# Create a ticker for BTC-USD on Coinbase Pro
def price_event(price_data):
    print(f"Price update: {price_data}")

ticker_manager = TickerManager("coinbase_pro", "BTC-USD")
ticker_manager.create_ticker(price_event)
```

Sources:
- [blankly/exchanges/managers/ticker_manager.py:32-201]()

### OrderbookManager

The `OrderbookManager` provides access to real-time order book data, managing the continuous updates to buy and sell orders on exchanges.

Key methods:
- `create_orderbook(callback, override_symbol=None, override_exchange=None, initially_stopped=False, **kwargs)` - Creates an orderbook for a specific symbol and exchange
- `get_most_recent_orderbook(override_symbol=None, override_exchange=None)` - Gets the latest order book state
- `append_orderbook_callback(callback_object, override_symbol=None, override_exchange=None)` - Adds another callback to an existing orderbook

The `OrderbookManager` handles the complex task of maintaining an accurate order book, which involves applying incremental updates to an initial snapshot.

Usage example:
```python
# Create an orderbook for ETH-USD on Binance
def orderbook_event(orderbook):
    best_bid = orderbook['bids'][0] if orderbook['bids'] else None
    best_ask = orderbook['asks'][0] if orderbook['asks'] else None
    print(f"Best bid: {best_bid}, Best ask: {best_ask}")

orderbook_manager = OrderbookManager("binance", "ETH-USD")
orderbook_manager.create_orderbook(orderbook_event)
```

Sources:
- [blankly/exchanges/managers/orderbook_manager.py:77-642]()

### GeneralManager

The `GeneralManager` provides a flexible interface for connecting to any websocket channel offered by supported exchanges, beyond just tickers and orderbooks.

Key methods:
- `create_general_connection(callback, channel, log=None, override_symbol=None, override_exchange=None)` - Creates a connection to a specified channel

The `GeneralManager` overrides several methods from the base `WebsocketManager` class to account for the extra channel parameter required.

Usage example:
```python
# Connect to the 'user' channel on Coinbase Pro
def user_event(data):
    print(f"User event: {data}")

general_manager = GeneralManager("coinbase_pro", "BTC-USD")
general_manager.create_general_connection(user_event, "user")
```

Sources:
- [blankly/exchanges/managers/general_stream_manager.py:32-190]()

## Exchange Support

The websocket manager system supports multiple exchanges, each with its own implementation:

| Exchange | Ticker | Orderbook | General |
|----------|--------|-----------|---------|
| Coinbase Pro | ✓ | ✓ | ✓ |
| Binance | ✓ | ✓ | ✓ |
| Kucoin | ✓ | ✓ | ✓ |
| FTX | ✓ | ✓ | ✓ |
| Okx | ✓ | ✓ | ✓ |
| Alpaca | ✓ | ✓ (limited) | ✓ |

Each exchange has specific quirks in how its websockets operate, which the manager system abstracts away. For example, Alpaca only provides the bid/ask spread rather than full orderbook depth, and the managers handle these differences internally.

Sources:
- [blankly/exchanges/managers/ticker_manager.py:61-201]()
- [blankly/exchanges/managers/orderbook_manager.py:99-642]()
- [blankly/exchanges/managers/general_stream_manager.py:41-150]()

## Integration with Trading Strategies

Websocket Managers integrate seamlessly with Blankly's strategy framework, allowing strategies to react to real-time market data. For more information on strategy development, see [Strategy Development](#3).

When developing a strategy that needs real-time data, you can create the appropriate websocket manager and register your strategy's methods as callbacks. This enables event-driven trading where your strategy can react immediately to market changes.

```python
from blankly import Strategy, TickerManager

class MyStrategy(Strategy):
    def __init__(self, exchange, symbol):
        super().__init__(exchange, symbol)
        # Create a ticker manager for real-time price updates
        self.ticker_manager = TickerManager(exchange.get_type(), symbol)
        self.ticker_manager.create_ticker(self.price_event)
        
    def price_event(self, price_data):
        # React to real-time price updates
        current_price = price_data['price']
        # Implement trading logic
        # ...
```

## Performance Considerations

The websocket system includes several features to optimize performance:

1. **Buffering** - Data feeds are stored in a circular buffer (collections.deque) with a configurable size to prevent memory issues
2. **Thread Management** - Each websocket runs in its own thread to prevent blocking
3. **Connection Recovery** - Managers can restart connections if they drop
4. **Logging Control** - Optional logging to file for debugging or analysis

Sources:
- [blankly/exchanges/interfaces/websocket.py:60-62]()
- [blankly/exchanges/interfaces/websocket.py:77-79]()

## Summary

The Websocket Manager system provides a robust, exchange-agnostic interface for real-time market data. By abstracting away the complexities of different exchange APIs, it allows strategy developers to focus on their trading logic rather than the intricacies of websocket handling.

The three specialized managers (TickerManager, OrderbookManager, and GeneralManager) cover the most common use cases for algorithmic trading, and the system's architecture makes it easy to extend to support additional exchanges or data types.

---

# Page: Common Utility Functions

# Common Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/exchanges/interfaces/abc_exchange_interface.py](blankly/exchanges/interfaces/abc_exchange_interface.py)
- [blankly/exchanges/interfaces/alpaca/alpaca_interface.py](blankly/exchanges/interfaces/alpaca/alpaca_interface.py)
- [blankly/exchanges/interfaces/binance/binance_interface.py](blankly/exchanges/interfaces/binance/binance_interface.py)
- [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py](blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py)
- [blankly/exchanges/interfaces/exchange_interface.py](blankly/exchanges/interfaces/exchange_interface.py)
- [blankly/exchanges/interfaces/kucoin/kucoin_interface.py](blankly/exchanges/interfaces/kucoin/kucoin_interface.py)
- [blankly/utils/utils.py](blankly/utils/utils.py)

</details>



The Blankly Finance framework provides a robust set of utility functions that support various aspects of algorithmic trading development. These utilities handle tasks like configuration management, data transformation, time handling, and symbol conversion across different exchanges. This page documents the key utility functions that serve as the foundation for the framework's consistency and interoperability.

For information about data management utilities, see [Data Management](#6.1). For details on websocket management, see [Websocket Managers](#6.2).

## Overview of Utility Functions

The utilities in Blankly are primarily located in the `utils.py` file and provide consistent functionality across the entire framework. These functions enable smooth operation between different exchanges, making them critical for maintaining the framework's exchange-agnostic design.

```mermaid
graph TD
    subgraph "Common Utility Categories"
        Config["Configuration Utilities"]
        Data["Data Format Utilities"]
        Time["Time Handling Utilities"]
        Symbol["Symbol Conversion Utilities"]
        Order["Order Utilities"]
        Progress["Progress & Notification Utilities"]
        Math["Math & Precision Utilities"]
    end

    subgraph "Framework Components"
        Exchanges["Exchange Interfaces"]
        Strategy["Strategy Framework"]
        Backtest["Backtesting System"]
        Deploy["Deployment System"]
    end

    Config --> Exchanges
    Config --> Backtest
    Config --> Deploy
    
    Data --> Exchanges
    Data --> Strategy
    Data --> Backtest
    
    Time --> Exchanges
    Time --> Backtest
    
    Symbol --> Exchanges
    Symbol --> Strategy
    
    Order --> Exchanges
    Order --> Strategy
    
    Progress --> Backtest
    Progress --> Deploy
    
    Math --> Exchanges
    Math --> Strategy
```

Sources: [blankly/utils/utils.py:1-869](). [blankly/exchanges/interfaces/exchange_interface.py:1-268]().

## Configuration Management Utilities

Blankly uses a robust configuration system that loads settings from JSON files with built-in defaults and caching for performance.

### Settings Management Class

The `__BlanklySettings` class manages loading and writing to configuration files with support for default values, caching, and validation.

```mermaid
classDiagram
    class "__BlanklySettings" {
        -settings_cache
        -default_path
        -default_settings
        -not_found_err
        -allow_nonexistent
        +load()
        +write()
        -compare_dicts()
    }
    
    note for "__BlanklySettings" "Manages user preference loading\nwith defaults and caching"
    
    class "Global Settings Objects" {
        general_settings
        backtest_settings
        notify_settings
        deployment_settings
    }
    
    "__BlanklySettings" --> "Global Settings Objects" : creates
```

Sources: [blankly/utils/utils.py:141-211](). [blankly/utils/utils.py:214-229]().

### Key Configuration Functions

| Function | Purpose |
|----------|---------|
| `load_user_preferences` | Loads general settings from settings.json |
| `load_backtest_preferences` | Loads backtesting preferences from backtest.json |
| `load_deployment_settings` | Loads deployment settings from blankly.json |
| `load_notify_preferences` | Loads notification settings from notify.json |
| `load_json_file` | Generic function to load JSON files |

Sources: [blankly/utils/utils.py:232-249]().

The default settings provide sensible starting points for the framework:

```python
# Example of default settings available
default_general_settings = { ... }  # Settings for exchanges, API behavior
default_backtest_settings = { ... }  # Settings for backtesting
default_notify_settings = { ... }    # Settings for notifications
default_deploy_settings = { ... }    # Settings for deployment
```

Sources: [blankly/utils/utils.py:32-131]().

## Data Format Utilities

These utilities help with converting, transforming, and homogenizing data from different exchanges.

### Dictionary Manipulation Functions

| Function | Purpose |
|----------|---------|
| `rename_to` | Renames keys in a dictionary based on mapping array |
| `isolate_specific` | Extracts specific fields from a dictionary and handles exchange-specific data |
| `compare_dictionaries` | Compares two dictionaries, ignoring exchange-specific fields |
| `pretty_print_json` | Formats JSON objects for readable output |
| `AttributeDict` | Enhanced dictionary class that allows attribute-style access |

Sources: [blankly/utils/utils.py:384-409](). [blankly/utils/utils.py:412-457](). [blankly/utils/utils.py:471-550](). [blankly/utils/utils.py:252-259](). [blankly/utils/utils.py:669-687]().

The `isolate_specific` function is particularly important as it standardizes data across different exchanges:

```mermaid
graph LR
    A["Exchange-Specific Response"] --> B["isolate_specific()"]
    B --> C["Standardized Response"]
    
    D["Typed Field Definition"] --> B
    
    subgraph "Exchange Response"
        E["Required Fields"]
        F["Exchange-Specific Fields"]
    end
    
    subgraph "Standardized Output"
        G["Standard Fields"]
        H["exchange_specific Dict"]
    end
    
    E --> G
    F --> H
```

Sources: [blankly/utils/utils.py:412-457](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:208-215](). [blankly/exchanges/interfaces/binance/binance_interface.py:257-272]().

## Time and Date Utilities

Time conversion functions help manage different time formats across exchanges and simplify historical data handling.

| Function | Purpose |
|----------|---------|
| `epoch_from_iso8601` | Converts ISO 8601 timestamp to epoch seconds |
| `iso8601_from_epoch` | Converts epoch seconds to ISO 8601 format |
| `convert_epochs` | Normalizes different epoch formats (ms, μs to seconds) |
| `convert_input_to_epoch` | Converts various time input formats to epoch |
| `ceil_date` | Rounds a datetime to the next time boundary |

Sources: [blankly/utils/utils.py:262-277](). [blankly/utils/utils.py:460-468](). [blankly/utils/utils.py:664-666]().

These time utilities are crucial for historical data requests and backtesting:

```mermaid
graph TD
    A["User Time Input"] --> B["convert_input_to_epoch()"]
    B --> C["Normalized Epoch Time"]
    
    D["ISO 8601 String"] --> E["epoch_from_iso8601()"]
    E --> C
    
    F["Datetime Object"] --> B
    
    C --> G["Exchange API Request"]
    C --> H["Backtesting System"]
    
    I["Exchange Response"] --> J["convert_epochs()"]
    J --> K["Normalized Data"]
```

Sources: [blankly/utils/utils.py:262-277](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:494-556](). [blankly/exchanges/interfaces/binance/binance_interface.py:692-793]().

## Symbol Conversion Utilities

Symbol conversion utilities ensure consistent representation of trading pairs across different exchanges.

| Function | Purpose |
|----------|---------|
| `to_blankly_symbol` | Converts exchange-specific symbols to Blankly format (BTC-USD) |
| `to_exchange_symbol` | Converts Blankly symbols to exchange-specific format |
| `get_base_asset` | Extracts base asset from a symbol (BTC from BTC-USD) |
| `get_quote_asset` | Extracts quote asset from a symbol (USD from BTC-USD) |

Sources: [blankly/utils/utils.py:328-366](). [blankly/utils/utils.py:369-381]().

Symbol conversion is a key component in creating exchange-agnostic strategies:

```mermaid
graph TB
    subgraph "Exchange Symbols"
        Binance["Binance: BTCUSDT"]
        Coinbase["Coinbase Pro: BTC-USD"]
        FTX["FTX: BTC/USD"]
        Alpaca["Alpaca: BTC"]
    end
    
    subgraph "Blankly Internal Format"
        BlanklySymbol["BTC-USD"]
    end
    
    Binance -- "to_blankly_symbol()" --> BlanklySymbol
    Coinbase -- "to_blankly_symbol()" --> BlanklySymbol
    FTX -- "to_blankly_symbol()" --> BlanklySymbol
    Alpaca -- "to_blankly_symbol()" --> BlanklySymbol
    
    BlanklySymbol -- "to_exchange_symbol()" --> Binance
    BlanklySymbol -- "to_exchange_symbol()" --> Coinbase
    BlanklySymbol -- "to_exchange_symbol()" --> FTX
    BlanklySymbol -- "to_exchange_symbol()" --> Alpaca
    
    BlanklySymbol -- "get_base_asset()" --> BaseAsset["BTC"]
    BlanklySymbol -- "get_quote_asset()" --> QuoteAsset["USD"]
```

Sources: [blankly/utils/utils.py:328-366](). [blankly/exchanges/interfaces/binance/binance_interface.py:396-398](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:214]().

## Order and Account Utilities

These utilities standardize order creation and management across exchanges.

### Order Building and Protection

| Function | Purpose |
|----------|---------|
| `build_order_info` | Creates a standardized order information dictionary |
| `order_protection` | Decorator that prevents live orders during backtesting |
| `enforce_base_asset` | Decorator for get_account functions to use base asset |
| `add_all_products` | Adds products with zero balances to account dictionaries |

Sources: [blankly/utils/utils.py:859-868](). [blankly/utils/utils.py:786-796](). [blankly/utils/utils.py:771-783](). [blankly/utils/utils.py:799-813]().

```mermaid
sequenceDiagram
    participant User as "Trading Strategy"
    participant Interface as "Exchange Interface"
    participant Utils as "Utility Functions"
    participant Exchange as "Live Exchange"
    
    User->>Interface: market_order(symbol, side, size)
    
    alt During Backtesting
        Interface->>Utils: @order_protection check
        Utils->>Interface: Raise Exception
    else During Live Trading
        Interface->>Utils: build_order_info()
        Utils->>Interface: standardized order
        Interface->>Exchange: Submit order
        Exchange->>Interface: Response
        Interface->>Utils: isolate_specific()
        Utils->>Interface: Normalized response
        Interface->>User: Return order object
    end
```

Sources: [blankly/utils/utils.py:786-796](). [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:214-224](). [blankly/exchanges/interfaces/binance/binance_interface.py:274-342]().

## Data Processing Utilities

Functions for handling price data, OHLCV manipulation, and dataframe operations.

| Function | Purpose |
|----------|---------|
| `get_ohlcv` | Extracts OHLCV data from candles DataFrame |
| `aggregate_candles` | Aggregates history data (e.g., 1m to 15m) |
| `get_ohlcv_from_list` | Parses ticker data into OHLCV pattern |
| `split_df` | Splits a dataframe into groups |
| `trim_df_time_column` | Filters a dataframe by time range |
| `aggregate_prices_by_resolution` | Aggregates price data by time resolution |
| `extract_price_by_resolution` | Extracts price data for a specific resolution |

Sources: [blankly/utils/utils.py:579-603](). [blankly/utils/utils.py:606-631](). [blankly/utils/utils.py:634-661](). [blankly/utils/utils.py:828-856]().

These functions are particularly important in the backtesting system:

```mermaid
graph TD
    A["Historical Price Data"] --> B["aggregate_candles()"]
    B --> C["Aggregated OHLCV Data"]
    
    D["Ticker List"] --> E["get_ohlcv_from_list()"]
    E --> F["OHLCV Candle"]
    
    G["Raw Market Data"] --> H["get_ohlcv()"]
    H --> I["Standard OHLCV Format"]
    
    I --> J["Backtesting Engine"]
    C --> J
    F --> J
```

Sources: [blankly/utils/utils.py:579-661](). [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:371-428]().

## Math and Precision Utilities

Utilities for handling number precision and calculations.

| Function | Purpose |
|----------|---------|
| `trunc` | Truncates a number to specific decimal places (without rounding) |
| `count_decimals` | Counts the number of decimal places in a float |
| `increment_to_precision` | Converts increment to precision |
| `precision_to_increment` | Converts precision to increment |
| `get_asset_precision` | Gets the precision for a specific asset |

Sources: [blankly/utils/utils.py:699-707](). [blankly/utils/utils.py:750-754](). [blankly/utils/utils.py:816-825](). [blankly/exchanges/interfaces/exchange_interface.py:261-267]().

These utilities are crucial for order sizing and price calculation:

```mermaid
graph LR
    A["Base Increment: 0.00001"] --> B["increment_to_precision()"]
    B --> C["Precision: 5"]
    
    D["Precision: 8"] --> E["precision_to_increment()"]
    E --> F["Increment: 0.00000001"]
    
    G["Order Size: 1.23456789"] --> H["trunc(size, precision)"]
    H --> I["Truncated Size: 1.23456"]
```

Sources: [blankly/utils/utils.py:699-825](). [blankly/exchanges/interfaces/binance/binance_interface.py:329-330](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:165]().

## Progress and Notification Utilities

Functions for user feedback and notifications.

| Function | Purpose |
|----------|---------|
| `update_progress` | Displays a console progress bar |
| `info_print` | Prints information to stderr |
| `Email` | Class for sending emails |
| `format_with_new_line` | Formats strings with components and adds a new line |
| `check_backtesting` | Tests if environment is in backtesting mode |

Sources: [blankly/utils/utils.py:553-576](). [blankly/utils/utils.py:710-716](). [blankly/utils/utils.py:719-747](). [blankly/utils/utils.py:757-768]().

## Architecture Context: Exchange Homogeneity Pattern

One of the most important aspects of Blankly's utility functions is how they enable exchange homogeneity through systematic transformation of exchange-specific data.

```mermaid
graph TD
    subgraph "Exchange-Specific Data"
        BinanceData["Binance Response"]
        CoinbaseData["Coinbase Pro Response"]
        AlpacaData["Alpaca Response"]
    end
    
    subgraph "Utility Transformation Functions"
        RenameFunc["rename_to()"]
        IsolateFunc["isolate_specific()"]
        SymbolFunc["to_blankly_symbol()"]
        TimeFunc["convert_epochs()"]
    end
    
    subgraph "Homogenized Data"
        StandardOrder["Standard Order Format"]
        StandardAccount["Standard Account Format"]
        StandardProducts["Standard Products Format"]
    end
    
    BinanceData --> RenameFunc
    CoinbaseData --> RenameFunc
    AlpacaData --> RenameFunc
    
    RenameFunc --> IsolateFunc
    SymbolFunc --> IsolateFunc
    TimeFunc --> IsolateFunc
    
    IsolateFunc --> StandardOrder
    IsolateFunc --> StandardAccount
    IsolateFunc --> StandardProducts
    
    StandardOrder --> H["Exchange Interface Methods"]
    StandardAccount --> H
    StandardProducts --> H
    
    H --> I["Strategy Framework"]
```

Sources: [blankly/utils/utils.py:384-457](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:208-215](). [blankly/exchanges/interfaces/binance/binance_interface.py:257-272](). [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:273-282]().

## Integration with Exchange Interfaces

The utility functions are extensively used in exchange interfaces to ensure consistent behavior across different exchanges. This pattern follows the Adapter design pattern where each exchange interface adapts exchange-specific responses to a standard format.

```mermaid
classDiagram
    class ExchangeInterface {
        +init_exchange()
        +get_products()
        +get_account()
        +market_order()
        +limit_order()
        +cancel_order()
        +get_open_orders()
        +get_order()
        +get_fees()
        +get_product_history()
        +get_order_filter()
        +get_price()
    }
    
    class Utils {
        +rename_to()
        +isolate_specific()
        +to_blankly_symbol()
        +to_exchange_symbol()
        +convert_epochs()
        +trunc()
        +build_order_info()
        +order_protection()
    }
    
    ExchangeInterface --> Utils : uses
    
    class CoinbaseProInterface {
        -_fix_response()
    }
    
    class BinanceInterface {
        -_fix_response()
    }
    
    class AlpacaInterface {
        -_fix_response()
    }
    
    class KucoinInterface {
        -_fetch_response_details()
    }
    
    ExchangeInterface <|-- CoinbaseProInterface
    ExchangeInterface <|-- BinanceInterface
    ExchangeInterface <|-- AlpacaInterface
    ExchangeInterface <|-- KucoinInterface
```

Sources: [blankly/exchanges/interfaces/exchange_interface.py:27-268](). [blankly/exchanges/interfaces/coinbase_pro/coinbase_pro_interface.py:208-215](). [blankly/exchanges/interfaces/binance/binance_interface.py:257-272](). [blankly/exchanges/interfaces/alpaca/alpaca_interface.py:273-282](). [blankly/exchanges/interfaces/kucoin/kucoin_interface.py:215-226]().

## Conclusion

The common utility functions in Blankly Finance provide a robust foundation for the framework's exchange-agnostic design. By abstracting away exchange-specific details and providing consistent data handling, these utilities enable developers to write trading strategies that work across multiple exchanges without modification. The utilities handle everything from configuration management to data transformation and order processing, making them an essential part of the framework's architecture.