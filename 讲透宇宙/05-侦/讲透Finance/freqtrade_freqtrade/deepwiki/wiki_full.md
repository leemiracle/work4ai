# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build_helpers/binance_update_lev_tiers.py](build_helpers/binance_update_lev_tiers.py)
- [build_helpers/freqtrade_client_version_align.py](build_helpers/freqtrade_client_version_align.py)
- [build_helpers/pre_commit_update.py](build_helpers/pre_commit_update.py)
- [docs/developer.md](docs/developer.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [freqtrade/__init__.py](freqtrade/__init__.py)
- [freqtrade/configuration/detect_environment.py](freqtrade/configuration/detect_environment.py)
- [freqtrade/configuration/directory_operations.py](freqtrade/configuration/directory_operations.py)
- [freqtrade/exceptions.py](freqtrade/exceptions.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/main.py](freqtrade/main.py)
- [freqtrade/misc.py](freqtrade/misc.py)
- [freqtrade/optimize/__init__.py](freqtrade/optimize/__init__.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [ft_client/freqtrade_client/__init__.py](ft_client/freqtrade_client/__init__.py)
- [ft_client/freqtrade_client/ft_client.py](ft_client/freqtrade_client/ft_client.py)
- [ft_client/freqtrade_client/ft_rest_client.py](ft_client/freqtrade_client/ft_rest_client.py)
- [ft_client/test_client/__init__.py](ft_client/test_client/__init__.py)
- [ft_client/test_client/test_rest_client.py](ft_client/test_client/test_rest_client.py)
- [tests/test_directory_operations.py](tests/test_directory_operations.py)
- [tests/test_misc.py](tests/test_misc.py)
- [user_data/logs/.gitkeep](user_data/logs/.gitkeep)

</details>



This document provides a high-level introduction to Freqtrade, explaining its purpose, architecture, and major subsystems. Freqtrade is a free and open-source cryptocurrency trading bot framework written in Python that enables algorithmic trading on various cryptocurrency exchanges.

**Scope**: This page covers the overall system architecture and introduces the key components. For detailed information about specific subsystems:
- Architecture details: see [Architecture Overview](#1.1)
- Installation procedures: see [Installation and Setup](#1.2)
- Configuration system: see [Configuration System](#1.4)
- Core trading logic: see [Core Trading System](#2)
- Strategy development: see [Strategy Interface and Development](#2.3)
- Backtesting and optimization: see [Testing and Optimization](#3)
- Control interfaces: see [User Interfaces and Control](#4)

---

## System Purpose

Freqtrade is designed to provide a comprehensive framework for developing, testing, and deploying cryptocurrency trading strategies. The system supports:

- **Automated Trading**: Execute trades on major cryptocurrency exchanges including Binance, Kraken, OKX, and Bybit via `ccxt` integration [README.md:30-56]().
- **Strategy Development**: Implement custom trading logic through the `IStrategy` interface [freqtrade/strategy/interface.py:52-61]().
- **Backtesting**: Validate strategies against historical market data [freqtrade/optimize/backtesting.py:123-130]().
- **Hyperparameter Optimization**: Tune strategy parameters using Bayesian optimization via Optuna [README.md:77]().
- **Machine Learning**: Integrate ML predictions via the FreqAI framework [README.md:78]().
- **Live Monitoring**: Control and monitor the bot through Telegram, WebUI, or CLI [README.md:81-82]().

The framework operates in both dry-run (paper trading) and live modes, supporting spot and futures trading with long and short positions [freqtrade/freqtradebot.py:114-115](), [freqtrade/strategy/interface.py:89]().

Sources: [README.md:9-11](), [README.md:30-56](), [freqtrade/freqtradebot.py:74-78](), [freqtrade/strategy/interface.py:52-61]()

---

## Core Components Overview

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.py<br/>Entry Point"]
        Arguments["Arguments<br/>CLI Parser"]
    end
    
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>commands/"]
        RPCManager["RPCManager<br/>rpc/"]
        ExternalConsumer["ExternalMessageConsumer<br/>rpc/external_message_consumer.py"]
    end
    
    subgraph "Core Trading Engine"
        FreqtradeBot["FreqtradeBot<br/>freqtradebot.py"]
        IStrategy["IStrategy<br/>strategy/interface.py"]
        Worker["Worker Loop<br/>worker.py"]
    end
    
    subgraph "Exchange & Data"
        Exchange["Exchange Resolver<br/>resolvers/exchange_resolver.py"]
        DataProvider["DataProvider<br/>data/dataprovider.py"]
        Wallets["Wallets<br/>wallets.py"]
    end
    
    subgraph "Persistence"
        SQLAlchemy["Trade/Order Models<br/>persistence/"]
        PairLocks["PairLocks<br/>persistence/pairlock.py"]
    end
    
    subgraph "Analysis & Optimization"
        Backtesting["Backtesting<br/>optimize/backtesting.py"]
        Hyperopt["Hyperopt<br/>optimize/hyperopt.py"]
    end
    
    Main --> Arguments
    Arguments --> FreqtradeBot
    
    FreqtradeBot --> IStrategy
    FreqtradeBot --> RPCManager
    FreqtradeBot --> DataProvider
    FreqtradeBot --> Wallets
    FreqtradeBot --> Exchange
    FreqtradeBot --> ExternalConsumer
    
    IStrategy --> DataProvider
    IStrategy --> Wallets
    
    Backtesting --> IStrategy
    Backtesting --> DataProvider
    
    Hyperopt --> Backtesting
```

**Diagram: System-Level Component Architecture**

This diagram shows the primary code entities and their relationships. The entry point at `freqtrade/main.py` [freqtrade/main.py:31-83]() initializes the system and routes to the appropriate command handler via the `Arguments` class [freqtrade/main.py:41-42]().

Sources: [freqtrade/main.py:31-83](), [freqtrade/freqtradebot.py:80-140](), [freqtrade/strategy/interface.py:52-152]()

---

## Key Subsystems

### 1. FreqtradeBot - Main Orchestrator

The `FreqtradeBot` class [freqtrade/freqtradebot.py:74]() is the central orchestrator that manages the trading lifecycle:

| Responsibility | Implementation |
|---------------|----------------|
| Initialize components | `__init__()` loads `ExchangeResolver`, `StrategyResolver`, `DataProvider`, `Wallets`, and `init_db` [freqtrade/freqtradebot.py:80-140](). |
| Data Provisioning | `DataProvider` provides OHLCV and market data to strategies [freqtrade/freqtradebot.py:125](). |
| RPC Management | `RPCManager` handles external commands from Telegram/API [freqtrade/freqtradebot.py:123](). |
| Pairlist Management | `PairListManager` handles dynamic whitelisting and blacklisting [freqtrade/freqtradebot.py:126](). |
| Protection Management | `ProtectionManager` enforces safety guards like stoploss or cooldowns [freqtrade/freqtradebot.py:52](). |

Sources: [freqtrade/freqtradebot.py:74-172]()

### 2. Strategy Interface - IStrategy

The `IStrategy` abstract base class [freqtrade/strategy/interface.py:52]() defines the interface for user-defined trading strategies:

```mermaid
graph LR
    subgraph "Strategy Definition [IStrategy]"
        Indicators["populate_indicators()<br/>TA Indicators"]
        Entry["populate_entry_trend()<br/>Entry Signals"]
        Exit["populate_exit_trend()<br/>Exit Signals"]
    end
    
    subgraph "Configuration & State"
        Stoploss["stoploss<br/>Static/Trailing"]
        ROI["minimal_roi<br/>Take Profit"]
        Short["can_short<br/>Futures support"]
    end
    
    subgraph "Strategy Hooks"
        CustomExit["custom_exit()<br/>Dynamic exit logic"]
        AdjustPos["adjust_trade_position()<br/>DCA logic"]
    end
    
    Indicators --> Entry
    Entry --> Exit
    Short -.-> Entry
    AdjustPos -.-> Entry
```

**Diagram: IStrategy Component Interaction**

Strategies implement technical analysis using `pandas` DataFrames [freqtrade/strategy/interface.py:11](). They can access current balances via `self.wallets` and historical/live data via `self.dp` (DataProvider) [freqtrade/strategy/interface.py:136-137]().

Sources: [freqtrade/strategy/interface.py:52-120](), [freqtrade/strategy/interface.py:133-152]()

### 3. Backtesting and Optimization

**Backtesting Engine** [freqtrade/optimize/backtesting.py:123](): Simulates strategy execution on historical data. It supports both spot and futures simulation, including liquidation price updates for futures [freqtrade/optimize/backtesting.py:53]().

**Hyperopt**: Uses machine learning methods to find the best parameters for entry, exit, ROI, and stoploss [README.md:77](). It leverages the `Backtesting` class to evaluate parameter sets.

Sources: [freqtrade/optimize/backtesting.py:123-201](), [README.md:76-77]()

### 4. Persistence Layer

The bot uses SQLAlchemy for persistence [freqtrade/freqtradebot.py:49]().
- **Trade**: Stores open and closed trade information [freqtrade/persistence/__init__.py]().
- **Order**: Tracks individual exchange orders associated with trades [freqtrade/persistence/__init__.py]().
- **PairLocks**: Manages temporary trading bans on specific pairs [freqtrade/persistence/__init__.py]().

Sources: [freqtrade/freqtradebot.py:49-50](), [freqtrade/freqtradebot.py:108]()

---

## Execution Modes

Freqtrade supports multiple execution modes defined by CLI subcommands:

| Mode | Command | Purpose |
|------|---------|---------|
| **Trade** | `trade` | Live or Dry-run trading loop [freqtrade/main.py:83](). |
| **Backtesting** | `backtesting` | Historical simulation of strategies [freqtrade/main.py:83](). |
| **Hyperopt** | `hyperopt` | Bayesian optimization of parameters [freqtrade/main.py:83](). |
| **Download Data** | `download-data` | Fetch historical OHLCV data from exchanges [freqtrade/main.py:83](). |
| **FreqUI** | `install-ui` | Setup the web-based management interface [freqtrade/main.py:83](). |

Sources: [freqtrade/main.py:83]()

---

## System Requirements

- **Python**: Version 3.11 or higher is strictly required [freqtrade/main.py:12-13]().
- **Architecture**: Supports Windows, macOS, and Linux. Docker is recommended for all platforms, especially Windows and ARM64 [docs/installation.md:18-20](), [docs/installation.md:49-50]().
- **Synchronization**: System clock must be synchronized via NTP to avoid exchange API authentication issues [docs/installation.md:40-41]().

Sources: [freqtrade/main.py:12-13](), [docs/installation.md:18-50]()

---

## Next Steps

After understanding this overview:

1. **Installation**: Follow [Installation and Setup](#1.2) to prepare your environment.
2. **Configuration**: Learn how to set up your `config.json` in [Configuration System](#1.4).
3. **Strategy**: Start developing by exploring the [Strategy Interface and Development](#2.3).
4. **Testing**: Validate your ideas with the [Backtesting System](#3.1).

For a deep dive into how these components interact during a trading cycle, proceed to [Architecture Overview](#1.1).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freqtrade/enums/__init__.py](freqtrade/enums/__init__.py)
- [freqtrade/enums/marginmode.py](freqtrade/enums/marginmode.py)
- [freqtrade/enums/ordertypevalue.py](freqtrade/enums/ordertypevalue.py)
- [freqtrade/enums/pricetype.py](freqtrade/enums/pricetype.py)
- [freqtrade/enums/runmode.py](freqtrade/enums/runmode.py)
- [freqtrade/enums/signaltype.py](freqtrade/enums/signaltype.py)
- [freqtrade/enums/tradingmode.py](freqtrade/enums/tradingmode.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/ft_types/__init__.py](freqtrade/ft_types/__init__.py)
- [freqtrade/ft_types/backtest_result_type.py](freqtrade/ft_types/backtest_result_type.py)
- [freqtrade/ft_types/plot_annotation_type.py](freqtrade/ft_types/plot_annotation_type.py)
- [freqtrade/ft_types/valid_exchanges_type.py](freqtrade/ft_types/valid_exchanges_type.py)
- [freqtrade/main.py](freqtrade/main.py)
- [freqtrade/misc.py](freqtrade/misc.py)
- [freqtrade/optimize/__init__.py](freqtrade/optimize/__init__.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/worker.py](freqtrade/worker.py)
- [tests/test_misc.py](tests/test_misc.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of Freqtrade, a cryptocurrency trading bot framework. It covers the major components of the system, their responsibilities, and how they interact during live trading operations.

For detailed information about specific subsystems:
- Strategy development and customization: see [2.3]()
- Data management and storage: see [2.4]() and [2.5]()
- User interfaces and control: see [4]()
- Backtesting and optimization: see [3]()
- Advanced features (FreqAI, position adjustment): see [5]()

---

## System Overview

Freqtrade is structured around a central orchestrator (`FreqtradeBot`) that coordinates between user-defined strategies, exchange integrations, data management, and user interfaces. The system supports multiple operational modes (live trading, dry-run, backtesting, hyperparameter optimization) while maintaining a consistent codebase.

### System Component Hierarchy

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["freqtrade.commands.Arguments"]
        TelegramBot["freqtrade.rpc.telegram.Telegram"]
        ApiServer["freqtrade.rpc.api_server.ApiServer"]
        WebSocket["freqtrade.rpc.api_server.ws.ApiWebSocket"]
    end
    
    subgraph "Core Trading Engine"
        Worker["freqtrade.worker.Worker"]
        FreqtradeBot["freqtrade.freqtradebot.FreqtradeBot"]
        IStrategy["freqtrade.strategy.interface.IStrategy"]
        DataProvider["freqtrade.data.dataprovider.DataProvider"]
        Wallets["freqtrade.wallets.Wallets"]
        PairListManager["freqtrade.plugins.pairlistmanager.PairListManager"]
        ProtectionManager["freqtrade.plugins.protectionmanager.ProtectionManager"]
    end
    
    subgraph "Exchange Integration"
        ExchangeBase["freqtrade.exchange.exchange.Exchange"]
        CCXTLib["ccxt / ccxt.pro"]
    end
    
    subgraph "Persistence Layer"
        TradeModel["freqtrade.persistence.Trade"]
        OrderModel["freqtrade.persistence.Order"]
        PairLockModel["freqtrade.persistence.PairLocks"]
        DBEngine["SQLAlchemy Engine"]
    end
    
    subgraph "Optimization & Analysis"
        BacktestingEngine["freqtrade.optimize.backtesting.Backtesting"]
        HyperoptEngine["freqtrade.optimize.hyperopt.Hyperopt"]
    end
    
    CLI --> Worker
    Worker --> FreqtradeBot
    TelegramBot --> FreqtradeBot
    ApiServer --> FreqtradeBot
    
    FreqtradeBot --> IStrategy
    FreqtradeBot --> ExchangeBase
    FreqtradeBot --> DataProvider
    FreqtradeBot --> Wallets
    FreqtradeBot --> PairListManager
    FreqtradeBot --> ProtectionManager
    FreqtradeBot --> TradeModel
    
    IStrategy --> DataProvider
    IStrategy --> Wallets
    
    DataProvider --> ExchangeBase
    Wallets --> ExchangeBase
    
    ExchangeBase --> CCXTLib
    
    TradeModel --> OrderModel
    TradeModel --> DBEngine
    OrderModel --> DBEngine
    
    BacktestingEngine --> IStrategy
    BacktestingEngine --> DataProvider
    HyperoptEngine --> BacktestingEngine
```

**Sources:** [freqtrade/freqtradebot.py:74-158](), [freqtrade/worker.py:26-56](), [freqtrade/strategy/interface.py:52-152](), [freqtrade/optimize/backtesting.py:123-201](), [freqtrade/main.py:31-52]()

---

## Core Components

### Worker - The Process Manager

**Class:** `freqtrade.worker.Worker`

The `Worker` class is the entry point for the trading bot's execution loop. It manages the lifecycle of the `FreqtradeBot` instance, handles state transitions, and implements the throttling mechanism to ensure the bot doesn't overwhelm system resources or exchange APIs.

**Key Responsibilities:**
- Initializing the `FreqtradeBot` instance [freqtrade/worker.py:55-55]().
- Managing the main loop and state transitions (e.g., RELOAD_CONFIG) [freqtrade/worker.py:78-82]().
- Implementing the `_throttle` mechanism to control iteration frequency [freqtrade/worker.py:145-181]().
- Notifying systemd via `sdnotify` [freqtrade/worker.py:67-74]().

**Sources:** [freqtrade/worker.py:26-181]()

### FreqtradeBot - Main Orchestrator

**Class:** `freqtrade.freqtradebot.FreqtradeBot`

The `FreqtradeBot` class is the central orchestrator responsible for coordinating all trading operations. It initializes on startup and is driven by the `Worker` during live/dry-run modes.

**Key Responsibilities:**
- Initializing and coordinating subsystems (exchange, strategy, database, RPC) [freqtrade/freqtradebot.py:80-158]().
- Managing the internal state (RUNNING, STOPPED, PAUSED) [freqtrade/freqtradebot.py:89-89]().
- Orchestrating pairlist refreshes and protection checks [freqtrade/freqtradebot.py:126-146]().
- Handling futures-specific updates like funding fees and liquidation prices [freqtrade/freqtradebot.py:160-172]().

**FreqtradeBot Initialization Sequence:**

```mermaid
sequenceDiagram
    participant Config as "Config"
    participant Bot as "FreqtradeBot.__init__"
    participant ExchResolver as "ExchangeResolver"
    participant StratResolver as "StrategyResolver"
    participant DB as "init_db()"
    participant RPC as "RPCManager"
    participant DP as "DataProvider"
    
    Config->>Bot: "__init__(config)"
    Bot->>ExchResolver: "load_exchange()"
    ExchResolver-->>Bot: "self.exchange"
    Bot->>StratResolver: "load_strategy()"
    StratResolver-->>Bot: "self.strategy"
    Bot->>DB: "init_db(db_url)"
    Bot->>RPC: "RPCManager(self)"
    Bot->>DP: "DataProvider(config, exchange, rpc)"
    Bot->>Bot: "Attach DP and Wallets to Strategy"
```

**Key FreqtradeBot Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.exchange` | `Exchange` | CCXT abstraction layer [freqtrade/freqtradebot.py:97-99]() |
| `self.strategy` | `IStrategy` | User-defined trading logic [freqtrade/freqtradebot.py:101-101]() |
| `self.wallets` | `Wallets` | Balance and position tracking [freqtrade/freqtradebot.py:110-110]() |
| `self.dataprovider` | `DataProvider` | Market data access layer [freqtrade/freqtradebot.py:125-125]() |
| `self.pairlists` | `PairListManager` | Dynamic pair selection [freqtrade/freqtradebot.py:126-126]() |
| `self.rpc` | `RPCManager` | External communication hub [freqtrade/freqtradebot.py:123-123]() |

**Sources:** [freqtrade/freqtradebot.py:74-172]()

---

### IStrategy - User Trading Logic Interface

**Class:** `freqtrade.strategy.interface.IStrategy`

The `IStrategy` abstract base class defines the mandatory structure for custom strategies. It provides hooks for indicator calculation, signal generation, and advanced position management.

**Key Attributes and Hooks:**
- `INTERFACE_VERSION`: Defines the strategy API version (current: 3) [freqtrade/strategy/interface.py:68-68]().
- `populate_indicators()`: Abstract method for technical analysis [freqtrade/strategy/interface.py:186-187]().
- `dp`: Reference to the `DataProvider` [freqtrade/strategy/interface.py:136-136]().
- `informative_decorator`: Support for `@informative()` data fetching [freqtrade/strategy/interface.py:36-42]().

**Sources:** [freqtrade/strategy/interface.py:52-187]()

---

### Persistence Layer - Database Models

**Primary Classes:** `freqtrade.persistence.Trade`, `freqtrade.persistence.Order`, `freqtrade.persistence.PairLocks`

The persistence layer manages trading state using SQLAlchemy. It tracks the lifecycle of every trade from entry to exit.

**Key Responsibilities:**
- `Trade`: Stores the main trade state, including entry/exit rates and profit [freqtrade/persistence/__init__.py:13]().
- `Order`: Tracks individual exchange orders associated with a trade [freqtrade/persistence/__init__.py:13]().
- `PairLocks`: Manages temporary bans on specific pairs (e.g., after a stoploss) [freqtrade/persistence/__init__.py:13]().

**Sources:** [freqtrade/freqtradebot.py:49-50](), [freqtrade/persistence/__init__.py:13]()

---

## Data Flow Architecture

### DataProvider - Central Data Hub

**Class:** `freqtrade.data.dataprovider.DataProvider`

The `DataProvider` serves as the primary interface for strategies to access OHLCV data, tickers, and order books. It bridges the gap between the `Exchange` and the `IStrategy`.

**DataProvider Data Flow:**

```mermaid
graph LR
    Exchange["Exchange Layer"] --> DP["DataProvider"]
    DP --> Strat["IStrategy"]
    DP --> FreqAI["FreqAI"]
    DP --> RPC["RPC Manager"]
```

**Key Capabilities:**
- Access to OHLCV data via `get_pair_dataframe` [freqtrade/strategy/interface.py:136-136]().
- Support for informative pairs and timeframes [freqtrade/strategy/interface.py:161-180]().
- Integration with `ExternalMessageConsumer` for external signal inputs [freqtrade/freqtradebot.py:136-140]().

**Sources:** [freqtrade/freqtradebot.py:125-131](), [freqtrade/strategy/interface.py:136-137]()

---

## Optimization Modes

### Backtesting Engine

**Class:** `freqtrade.optimize.backtesting.Backtesting`

The backtesting engine simulates strategy performance using historical data. It bypasses the live `Worker` loop and uses a specialized simulation environment.

**Key Characteristics:**
- Uses `LocalTrade` instead of the standard database `Trade` model [freqtrade/optimize/backtesting.py:64-72]().
- Operates in `RunMode.BACKTEST` [freqtrade/optimize/backtesting.py:201-201]().
- Supports multiple strategies via `strategylist` [freqtrade/optimize/backtesting.py:156-156]().

**Sources:** [freqtrade/optimize/backtesting.py:123-201]()

---

## Summary of Execution Flow

1.  **Main Entry:** `freqtrade.main.main()` parses arguments and calls the subcommand (e.g., `trade`) [freqtrade/main.py:31-52]().
2.  **Worker Start:** `Worker` initializes and starts the infinite loop [freqtrade/worker.py:76-79]().
3.  **Bot Iteration:** `Worker` calls `FreqtradeBot.process()` (orchestrated by the `_throttle` method) [freqtrade/worker.py:116-129]().
4.  **Strategy Execution:** `FreqtradeBot` calls `strategy.analyze()` which triggers `populate_indicators`, `populate_entry_trend`, and `populate_exit_trend`.
5.  **Order Management:** `FreqtradeBot` checks signals, verifies against `PairLocks` and `Protections`, and executes orders via the `Exchange` layer.
6.  **Persistence:** All trade changes are committed to the database [freqtrade/freqtradebot.py:108-108]().
7.  **Communication:** `RPCManager` sends notifications (Telegram, Webhook) and handles incoming commands [freqtrade/freqtradebot.py:123-123]().

**Sources:** [freqtrade/main.py:31-83](), [freqtrade/worker.py:76-143](), [freqtrade/freqtradebot.py:74-172]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile.armhf](docker/Dockerfile.armhf)
- [docker/Dockerfile.custom](docker/Dockerfile.custom)
- [docker/Dockerfile.jupyter](docker/Dockerfile.jupyter)
- [docker/Dockerfile.plot](docker/Dockerfile.plot)
- [docker/docker-compose-freqai.yml](docker/docker-compose-freqai.yml)
- [docker/docker-compose-jupyter.yml](docker/docker-compose-jupyter.yml)
- [docs/advanced-setup.md](docs/advanced-setup.md)
- [docs/developer.md](docs/developer.md)
- [docs/docker_quickstart.md](docs/docker_quickstart.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/strategy-101.md](docs/strategy-101.md)
- [freqtrade/exceptions.py](freqtrade/exceptions.py)
- [freqtrade/freqai/torch/PyTorchTransformerModel.py](freqtrade/freqai/torch/PyTorchTransformerModel.py)
- [freqtrade/freqai/torch/datasets.py](freqtrade/freqai/torch/datasets.py)
- [requirements-freqai-rl.txt](requirements-freqai-rl.txt)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)
- [tests/setup.Tests.ps1](tests/setup.Tests.ps1)

</details>



This page provides step-by-step instructions for installing Freqtrade, setting up the required environment, and running the bot for the first time. It covers native installation (Linux, MacOS, Windows), Docker-based setup, and the initial configuration workflow.

---

## System Requirements

### Hardware Requirements
To run the bot effectively, a Linux cloud instance (VPS) is recommended with the following minimum specifications:
- **RAM:** 2GB [docs/index.md:87]()
- **Disk Space:** 1GB [docs/index.md:88]()
- **CPU:** 2vCPU [docs/index.md:89]()

### Software Requirements
- **Python Version:** 3.11 or higher (3.11, 3.12, 3.13, and 3.14 are supported) [setup.sh:11-12](), [docs/index.md:97]()
- **Package Manager:** `pip` or `uv` (recommended for faster installation) [docs/installation.md:37](), [setup.sh:31-36]()
- **Version Control:** `git` [docs/installation.md:57]()
- **Environment:** `virtualenv` (highly recommended for native installs) [docs/installation.md:58]()
- **System Headers:** Python development headers (e.g., `python3-dev`) [docs/installation.md:38]()

---

## Installation Methods

### Method 1: Docker (Recommended)
Docker is the recommended installation method, especially for Windows and ARM64 (MacOS M1/M2) users [docs/installation.md:19,49]().

1. **Quick Start:**
   ```bash
   mkdir ft_userdata && cd ft_userdata/
   curl https://raw.githubusercontent.com/freqtrade/freqtrade/stable/docker-compose.yml -o docker-compose.yml
   docker compose pull
   docker compose run --rm freqtrade create-userdir --userdir user_data
   docker compose run --rm freqtrade new-config --config user_data/config.json
   ```
   Sources: [docs/docker_quickstart.md:33-46]()

2. **Docker Architecture:**
   The `Dockerfile` uses a multi-stage build starting from `python:3.14.7-slim-trixie` [Dockerfile:1](). It installs system dependencies like `libatlas3-base` and `sqlite3` [Dockerfile:14]() and sets up a non-root user `ftuser` [Dockerfile:17]().

### Method 2: Script Installation (Linux/MacOS)
The `./setup.sh` script automates dependency installation and environment setup.

```bash
git clone https://github.com/freqtrade/freqtrade.git
cd freqtrade
git checkout stable  # Recommended for most users
./setup.sh -i        # Interactive installation
```
Sources: [docs/installation.md:123-135](), [setup.sh:106]()

**Installation Logic:**
The script detects the OS and installs specific libraries:
- **Debian/Ubuntu:** Installs `gcc`, `build-essential`, and `python3-venv` [setup.sh:147-150]().
- **MacOS:** Installs `gettext` and `libomp` via Homebrew [setup.sh:133-144]().
- **Raspberry Pi:** Uses `piwheels.org` to speed up binary installation [docs/installation.md:101]().

### Method 3: Manual Installation
For environments not supported by the script:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip wheel setuptools
pip install -e .
```
Sources: [docs/developer.md:25](), [setup.sh:64-112]()

---

## User Directory and Configuration

### Creating User Data
The bot requires a specific directory structure for strategies, data, and logs.
```bash
freqtrade create-userdir --userdir user_data
```
Sources: [README.md:106](), [docs/docker_quickstart.md:42]()

### Configuration Setup
The `new-config` command interactively generates `config.json`.
```bash
freqtrade new-config --config user_data/config.json
```
Sources: [README.md:107](), [docs/docker_quickstart.md:45]()

**Key Configuration Prompts:**
- **Dry-run:** Simulate trades without real money [README.md:75]().
- **Exchange:** Select from supported exchanges like Binance, Kraken, or OKX [README.md:30-54]().
- **Stake Currency:** The currency used to buy assets (e.g., USDT).
- **Telegram:** Optional bot control via Telegram [README.md:82]().

---

## Component Orchestration Diagram

This diagram shows how the installation scripts and Docker setup relate to the core `freqtrade` entry point and user data.

```mermaid
graph TD
    subgraph "Installation_Layer"
        SetupSH["setup.sh"]
        DockerFile["Dockerfile"]
        SetupPS1["setup.ps1"]
    end

    subgraph "Environment"
        Venv[".venv / Docker Container"]
        Deps["Requirements (TA-Lib, Pandas, CCXT)"]
    end

    subgraph "Application_Entry"
        FTMain["freqtrade/main.py"]
        CLI["freqtrade CLI"]
    end

    subgraph "User_Space"
        UserData["user_data/"]
        ConfigJSON["config.json"]
        Strategies["strategies/"]
        DB["tradesv3.sqlite"]
    end

    SetupSH -->|Creates| Venv
    DockerFile -->|Builds| Venv
    Venv -->|Contains| Deps
    CLI -->|Command: create-userdir| UserData
    CLI -->|Command: new-config| ConfigJSON
    FTMain -->|Executes| CLI
    CLI -->|Command: trade| DB
    CLI -->|Loads| Strategies
    ConfigJSON -->|Configures| FTMain

    Sources: [setup.sh:198](), [Dockerfile:51](), [README.md:97-126](), [docs/docker_quickstart.md:102]()
```

---

## Data Flow: Initial Startup

The following diagram illustrates the data flow when a user runs `freqtrade trade` for the first time after setup.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "freqtrade CLI (main.py)"
    participant Config as "Config Engine"
    participant DB as "SQLite (tradesv3.sqlite)"
    participant Exch as "Exchange (CCXT)"

    User->>CLI: freqtrade trade --config config.json
    CLI->>Config: Load config.json
    Config-->>CLI: Validated Configuration
    CLI->>DB: Initialize/Connect to Database
    DB-->>CLI: Session Ready
    CLI->>Exch: Verify API Keys / Connection
    Exch-->>CLI: Connection Successful
    CLI->>CLI: Start Worker Loop
    Note over CLI: Bot is now RUNNING

    Sources: [freqtrade/main.py:32-81](), [docs/advanced-setup.md:19-22](), [README.md:74]()
```

---

## Feature-Specific Dependencies

Users can customize their installation by adding specific dependency groups during the `pip install` or `setup.sh` process.

| Feature | Dependency File | Description |
| :--- | :--- | :--- |
| **Hyperopt** | `requirements-hyperopt.txt` | Required for strategy parameter optimization [setup.sh:91](). |
| **FreqAI** | `requirements-freqai.txt` | Required for Machine Learning features [setup.sh:98](). |
| **FreqAI-RL** | `requirements-freqai-rl.txt` | Required for Reinforcement Learning (includes PyTorch) [requirements-freqai-rl.txt:5-8](). |
| **Plotting** | `requirements-plot.txt` | Required for generating profit and strategy plots [setup.sh:81](). |

---

## Running the Bot

### Native Execution
Activate the environment and start trading:
```bash
source .venv/bin/activate
freqtrade trade --config user_data/config.json --strategy SampleStrategy
```
Sources: [docs/faq.md:46](), [docs/advanced-setup.md:28]()

### Docker Execution
```bash
docker compose up -d
```
Sources: [docs/docker_quickstart.md:72]()

### Verification
To ensure the bot is correctly installed and can communicate with an exchange:
```bash
freqtrade list-exchanges
```
Sources: [README.md:123]()

---
**Sources:**
- [docs/installation.md:1-157]()
- [setup.sh:1-216]()
- [Dockerfile:1-53]()
- [docs/docker_quickstart.md:1-136]()
- [docs/index.md:81-102]()
- [README.md:86-126]()
- [docs/advanced-setup.md:1-55]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [docker/Dockerfile.armhf](docker/Dockerfile.armhf)
- [docker/Dockerfile.freqai](docker/Dockerfile.freqai)
- [docs/includes/pricing.md](docs/includes/pricing.md)
- [docs/javascripts/config.js](docs/javascripts/config.js)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [freqtrade.service](freqtrade.service)
- [freqtrade.service.watchdog](freqtrade.service.watchdog)
- [freqtrade/exchange/binance_leverage_tiers.json](freqtrade/exchange/binance_leverage_tiers.json)
- [freqtrade/freqai/torch/PyTorchTransformerModel.py](freqtrade/freqai/torch/PyTorchTransformerModel.py)
- [freqtrade/freqai/torch/datasets.py](freqtrade/freqai/torch/datasets.py)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [ft_client/requirements.txt](ft_client/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-freqai-rl.txt](requirements-freqai-rl.txt)
- [requirements-freqai.txt](requirements-freqai.txt)
- [requirements-hyperopt.txt](requirements-hyperopt.txt)
- [requirements-plot.txt](requirements-plot.txt)
- [requirements.txt](requirements.txt)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)
- [tests/setup.Tests.ps1](tests/setup.Tests.ps1)

</details>



This document provides a comprehensive overview of Freqtrade's Python dependencies, system requirements, and optional component installations. It covers the core requirements needed for basic trading functionality as well as additional dependencies for advanced features like hyperparameter optimization, plotting, and machine learning integration.

## Core Dependencies Overview

Freqtrade's dependency structure is organized into several requirement files that support different functional areas. The core system requires a substantial set of Python packages to handle data processing, exchange connectivity, web APIs, and database operations. The project defines its primary metadata and base dependencies in `pyproject.toml` [pyproject.toml:31-78]().

### Dependency Categories

The main dependency categories serve distinct purposes within the system architecture:

| Category | Purpose | Key Packages |
|----------|---------|--------------|
| Data Processing | Numerical computation and data manipulation | `numpy`, `pandas`, `bottleneck`, `numexpr` |
| Technical Analysis | Trading indicators and market analysis | `ft-pandas-ta`, `ta-lib`, `technical` |
| Exchange Connectivity | Cryptocurrency exchange integration | `ccxt`, `cryptography`, `aiohttp` |
| Database Operations | Data persistence and ORM | `SQLAlchemy` |
| Communication | Telegram bot and HTTP clients | `python-telegram-bot`, `requests`, `httpx` |
| API Server | REST API and web interface | `fastapi`, `pydantic`, `uvicorn` |
| Data Serialization | Efficient data formats and JSON processing | `pyarrow`, `python-rapidjson`, `orjson` |

Sources: [requirements.txt:1-63](), [pyproject.toml:31-78]()

### Core Requirements Architecture

```mermaid
graph TB
    subgraph "Core System Dependencies"
        DATA["Data Processing Layer"]
        INDICATORS["Technical Analysis"]
        EXCHANGE["Exchange Integration"]
        DATABASE["Database Layer"]
        API["API Server"]
        COMMS["Communications"]
    end
    
    subgraph "Data Processing Libraries"
        DATA --> NUMPY["numpy==2.4.6"]
        DATA --> PANDAS["pandas==3.0.5"]
        DATA --> BOTTLENECK["bottleneck==1.6.0"]
        DATA --> NUMEXPR["numexpr==2.14.2"]
    end
    
    subgraph "Technical Analysis Libraries"
        INDICATORS --> FTPANDASTA["ft-pandas-ta==0.3.16"]
        INDICATORS --> TALIB["ta-lib==0.7.1"]
        INDICATORS --> TECHNICAL["technical==1.7.0"]
    end
    
    subgraph "Exchange and Network"
        EXCHANGE --> CCXT["ccxt==4.5.76"]
        EXCHANGE --> CRYPTO["cryptography==50.0.0"]
        EXCHANGE --> AIOHTTP["aiohttp==3.14.3"]
        COMMS --> TELEGRAM["python-telegram-bot==22.8"]
        COMMS --> REQUESTS["requests==2.34.2"]
        COMMS --> HTTPX["httpx>=0.24.1"]
    end
    
    subgraph "Persistence and API"
        DATABASE --> SQLALCHEMY["SQLAlchemy==2.0.52"]
        API --> FASTAPI["fastapi==0.141.1"]
        API --> PYDANTIC["pydantic==2.13.4"]
        API --> UVICORN["uvicorn==0.52.4"]
    end
    
    subgraph "Data Serialization"
        SERIALIZATION["High-Performance JSON/Data"]
        SERIALIZATION --> RAPIDJSON["python-rapidjson==1.23"]
        SERIALIZATION --> ORJSON["orjson==3.11.9"]
        SERIALIZATION --> PYARROW["pyarrow==25.0.1"]
    end
```

Sources: [requirements.txt:1-63](), [pyproject.toml:31-78]()

## Optional Dependency Groups

Freqtrade provides several optional dependency groups that extend core functionality for specific use cases. These are defined as `optional-dependencies` in the project configuration [pyproject.toml:80-134]().

### Hyperparameter Optimization Dependencies

The hyperopt functionality requires additional scientific computing and optimization libraries, notably `optuna` for parameter search and `scikit-learn` for data handling [requirements-hyperopt.txt:5-8]().

```mermaid
graph LR
    subgraph "Hyperopt Requirements"
        BASE["requirements.txt<br/>Base Dependencies"]
        HYPEROPT["requirements-hyperopt.txt"]
    end
    
    subgraph "Additional Libraries"
        SKLEARN["scikit-learn==1.9.0<br/>Machine Learning"]
        FILELOCK["filelock==3.32.4<br/>Process Locking"]
        OPTUNA["optuna==4.9.0<br/>Optimization Framework"]
        CMAES["cmaes==0.13.1<br/>Evolution Strategy"]
    end
    
    BASE --> HYPEROPT
    HYPEROPT --> SKLEARN
    HYPEROPT --> FILELOCK
    HYPEROPT --> OPTUNA
    HYPEROPT --> CMAES
```

Sources: [requirements-hyperopt.txt:1-8](), [pyproject.toml:83-88]()

### FreqAI Machine Learning Dependencies

The FreqAI system extends the core dependencies with gradient boosting frameworks and visualization tools [requirements-freqai.txt:6-11](). FreqAI-RL further adds reinforcement learning capabilities including `torch` and `stable-baselines3` [requirements-freqai-rl.txt:5-11]().

| Package | Version | Purpose | Platform Notes |
|---------|---------|---------|----------------|
| `lightgbm` | 4.7.0 | Gradient boosting | Cross-platform |
| `xgboost` | 3.2.0 | Extreme gradient boosting | Cross-platform |
| `tensorboard` | 2.21.0 | ML visualization | Cross-platform |
| `datasieve` | 0.1.9 | Data preprocessing | Cross-platform |
| `torch` | 2.13.0 | Deep Learning / RL | Excluded on x86_64 MacOS |
| `stable-baselines3` | 2.9.0 | RL Framework | Excluded on x86_64 MacOS |

Sources: [requirements-freqai.txt:1-11](), [requirements-freqai-rl.txt:1-11](), [pyproject.toml:89-103]()

### Plotting and Visualization

Plotting capabilities require `plotly`, which is defined in `requirements-plot.txt` [requirements-plot.txt:4]() and the `plot` optional dependency group [pyproject.toml:82]().

## Component Dependency Mapping

This diagram shows how requirement groups map to major system components and their associated code entities.

```mermaid
graph TB
    subgraph "Requirements Files"
        REQ_BASE["requirements.txt<br/>Core Dependencies"]
        REQ_HYPEROPT["requirements-hyperopt.txt<br/>Optimization Extensions"]
        REQ_FREQAI["requirements-freqai.txt<br/>ML Extensions"]
        REQ_PLOT["requirements-plot.txt<br/>Visualization Extensions"]
    end
    
    subgraph "System Components"
        FREQTRADEBOT["FreqtradeBot<br/>Core Trading Engine"]
        STRATEGY["IStrategy<br/>Trading Logic"]
        EXCHANGE["Exchange<br/>Market Integration"]
        BACKTEST["Backtesting<br/>Strategy Testing"]
        HYPEROPT_COMP["Hyperopt<br/>Parameter Optimization"]
        FREQAI_COMP["FreqAI<br/>ML Integration"]
        API_SERVER["REST API<br/>FastAPI"]
    end
    
    REQ_BASE --> FREQTRADEBOT
    REQ_BASE --> STRATEGY
    REQ_BASE --> EXCHANGE
    REQ_BASE --> BACKTEST
    REQ_BASE --> API_SERVER
    
    REQ_HYPEROPT --> HYPEROPT_COMP
    REQ_FREQAI --> FREQAI_COMP
    REQ_PLOT --> BACKTEST
    
    HYPEROPT_COMP --> STRATEGY
    FREQAI_COMP --> STRATEGY
```

Sources: [requirements.txt:1-63](), [requirements-hyperopt.txt:1-8](), [requirements-freqai.txt:1-11](), [requirements-plot.txt:1-4]()

## Platform-Specific Considerations

### ARM Architecture Limitations

Several dependencies have platform-specific versions or limitations, particularly for Raspberry Pi (armv7l) and other ARM devices:

- **PyArrow**: Version 25.0.1 is excluded on `armv7l` [requirements.txt:29]().
- **Hyperopt**: The `setup.sh` script detects `armv7l` or `armv6l` and skips hyperopt installation, instead upgrading `cython` [setup.sh:83-93]().
- **FreqAI-RL**: Reinforcement learning components like `torch`, `stable-baselines3`, and `sb3-contrib` have platform markers to exclude them on `x86_64` MacOS due to upstream compatibility issues [requirements-freqai-rl.txt:5-9](), [pyproject.toml:99-101]().

### Version Pinning Strategy

Freqtrade uses strict version pinning for most dependencies in `requirements.txt` to ensure reproducible builds. A notable exception is `httpx>=0.24.1`, which uses a minimum version because `python-telegram-bot` pins `httpx` with a tilde operator (~), necessitating flexibility for compatibility [requirements.txt:16-17]().

Sources: [requirements.txt:15-17](), [setup.sh:83-93](), [pyproject.toml:99-101]()

## System Requirements

### Python Version Compatibility

Freqtrade officially supports Python versions **3.11, 3.12, 3.13, and 3.14** [setup.sh:12](). The `pyproject.toml` defines the minimum required version as `python >= 3.11` [pyproject.toml:16]().

### Memory and Performance Considerations

Key performance-oriented dependencies include:

| Package | Purpose | Performance Benefit |
|---------|---------|-------------------|
| `bottleneck` | Fast NumPy array operations | Optimized moving window operations [requirements.txt:3]() |
| `numexpr` | Fast numerical expression evaluation | Optimized mathematical computations [requirements.txt:4]() |
| `python-rapidjson` | Fast JSON parsing | Load ticker files 30% faster [requirements.txt:33]() |
| `orjson` | Fast JSON serialization | Properly format API responses [requirements.txt:35]() |
| `pyarrow` | Columnar data format | Efficient historical data storage [requirements.txt:29]() |

### Optional System Dependencies

Some features require system-level dependencies managed by the `setup.sh` script:

- **TA-Lib**: Requires system installation of the TA-Lib C library [requirements.txt:8]().
- **Build Tools**: Installation on Debian/Ubuntu requires `build-essential`, `gcc`, `autoconf`, and `libtool` [setup.sh:149]().
- **MacOS**: Requires `brew` to install `gettext` and `libomp` [setup.sh:133-140]().
- **Docker**: The `Dockerfile` uses `python:3.14.7-slim-trixie` as a base and installs `libatlas3-base`, `sqlite3`, and `libgomp1` [Dockerfile:1-14]().

Sources: [setup.sh:12](), [requirements.txt:3-35](), [Dockerfile:1-14]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_helpers/schema.json](build_helpers/schema.json)
- [config_examples/config_binance.example.json](config_examples/config_binance.example.json)
- [config_examples/config_freqai.example.json](config_examples/config_freqai.example.json)
- [config_examples/config_full.example.json](config_examples/config_full.example.json)
- [config_examples/config_kraken.example.json](config_examples/config_kraken.example.json)
- [docs/configuration.md](docs/configuration.md)
- [freqtrade/commands/build_config_commands.py](freqtrade/commands/build_config_commands.py)
- [freqtrade/commands/webserver_commands.py](freqtrade/commands/webserver_commands.py)
- [freqtrade/config_schema/config_schema.py](freqtrade/config_schema/config_schema.py)
- [freqtrade/configuration/__init__.py](freqtrade/configuration/__init__.py)
- [freqtrade/configuration/config_secrets.py](freqtrade/configuration/config_secrets.py)
- [freqtrade/configuration/config_setup.py](freqtrade/configuration/config_setup.py)
- [freqtrade/configuration/config_validation.py](freqtrade/configuration/config_validation.py)
- [freqtrade/configuration/deprecated_settings.py](freqtrade/configuration/deprecated_settings.py)
- [freqtrade/configuration/environment_vars.py](freqtrade/configuration/environment_vars.py)
- [freqtrade/configuration/load_config.py](freqtrade/configuration/load_config.py)
- [freqtrade/configuration/timerange.py](freqtrade/configuration/timerange.py)
- [freqtrade/constants.py](freqtrade/constants.py)
- [freqtrade/exchange/krakenfutures.py](freqtrade/exchange/krakenfutures.py)
- [freqtrade/templates/base_config.json.j2](freqtrade/templates/base_config.json.j2)
- [tests/commands/test_build_config.py](tests/commands/test_build_config.py)
- [tests/exchange/test_krakenfutures.py](tests/exchange/test_krakenfutures.py)
- [tests/exchange_online/conftest.py](tests/exchange_online/conftest.py)
- [tests/exchange_online/test_ccxt_compat.py](tests/exchange_online/test_ccxt_compat.py)
- [tests/test_configuration.py](tests/test_configuration.py)
- [tests/test_timerange.py](tests/test_timerange.py)

</details>



## Overview

The Configuration System loads, merges, validates, and processes configuration from multiple sources. It implements a three-tier precedence hierarchy: CLI arguments override environment variables, which override configuration files, which override strategy defaults.

The system is implemented in `freqtrade/configuration/` with the `Configuration` class [freqtrade/configuration/configuration.py:34-547]() as the primary orchestrator.

Related documentation: Strategy configuration (page 2.3), Exchange configuration (page 2.2).

**Sources**: [freqtrade/configuration/configuration.py:34-547](), [docs/configuration.md:1-24]()

## Configuration File Format

Freqtrade configuration files use JSON format with extensions:

- Default filename: `config.json` in current working directory [freqtrade/constants.py:16]()
- CLI override: `-c/--config` argument [docs/configuration.md:12]()
- Comment support: Single-line `//` and multi-line `/* */` [docs/configuration.md:21]()
- Trailing commas allowed in arrays and objects [docs/configuration.md:21]()

The `DEFAULT_CONFIG` constant [freqtrade/constants.py:16]() defines the default filename as `"config.json"`.

Minimum required configuration structure is defined in `MINIMAL_CONFIG` [freqtrade/constants.py:196-206]():

```python
MINIMAL_CONFIG = {
    "stake_currency": "",
    "dry_run": True,
    "exchange": {
        "name": "",
        "api_key": None,
        "secret": None,
        "pair_whitelist": [],
        "ccxt_async_config": {},
    },
}
```

**Sources**: [freqtrade/constants.py:16](), [freqtrade/constants.py:196-206](), [docs/configuration.md:1-24]()

## Configuration Precedence and Loading

### Three-Tier Precedence System

```mermaid
graph TD
    CLI["CLI Arguments<br/>(Highest Priority)"]
    ENV["Environment Variables<br/>FREQTRADE__*"]
    FILES["Configuration Files<br/>config.json + add_config_files"]
    STRATEGY["Strategy Settings<br/>(Lowest Priority)"]
    
    CLI -->|"Overrides"| ENV
    ENV -->|"Overrides"| FILES
    FILES -->|"Overrides"| STRATEGY
    
    RESULT["Final Configuration<br/>Config dict"]
    
    CLI --> RESULT
    ENV --> RESULT
    FILES --> RESULT
    STRATEGY --> RESULT
    
    NOTE["Configuration.load_config()<br/>Arguments.get_parsed_arg()<br/>validate_config_consistency()"]
    
    RESULT -.->|"Validated by"| NOTE
```

**Configuration Loading Precedence Hierarchy**

The configuration system resolves settings in the following order:

1. **CLI Arguments** (highest priority) - parsed by `Arguments` class [freqtrade/commands/__init__.py]()
2. **Environment Variables** - prefixed with `FREQTRADE__` [freqtrade/constants.py:131]()
3. **Configuration Files** - loaded in sequence via `load_from_files()` [freqtrade/configuration/load_config.py:95]()
4. **Strategy Settings** (lowest priority) - defaults from `IStrategy` class.

**Sources**: [docs/configuration.md:25-39](), [freqtrade/configuration/load_config.py:95](), [freqtrade/constants.py:131]()

### Configuration Loading Process

```mermaid
sequenceDiagram
    participant CLI["CLI Input"]
    participant Arguments["Arguments<br/>freqtrade/commands/__init__.py"]
    participant Configuration["Configuration<br/>freqtrade/configuration/configuration.py"]
    participant load_from_files["load_from_files()<br/>load_config.py"]
    participant environment_vars_to_dict["environment_vars_to_dict()<br/>environment_vars.py"]
    participant validate_config_schema["validate_config_schema()<br/>config_validation.py"]
    participant validate_config_consistency["validate_config_consistency()<br/>config_validation.py"]
    
    CLI->>Arguments: sys.argv
    Arguments->>Arguments: get_parsed_arg()
    Arguments->>Configuration: Configuration(args)
    
    Configuration->>load_from_files: load_from_files(config_files)
    
    loop For each file in config_files
        load_from_files->>load_from_files: load_config_file(path)
        load_from_files->>load_from_files: deep_merge_dicts()
    end
    
    load_from_files-->>Configuration: merged_config: Config
    
    Configuration->>environment_vars_to_dict: environment_vars_to_dict()
    environment_vars_to_dict-->>Configuration: env_data: dict
    
    Configuration->>Configuration: deep_merge_dicts(env_data, config)
    Configuration->>Configuration: _args_to_config(config, argname, ...)
    
    Configuration->>validate_config_schema: validate_config_schema(config)
    validate_config_schema-->>Configuration: validated config
    
    Configuration->>validate_config_consistency: validate_config_consistency(config)
    validate_config_consistency->>validate_config_consistency: _validate_trailing_stoploss()
    validate_config_consistency->>validate_config_consistency: _validate_price_config()
    validate_config_consistency->>validate_config_consistency: _validate_whitelist()
    validate_config_consistency-->>Configuration: None or raises
    
    Configuration-->>CLI: config: Config
```

**Configuration Loading Pipeline**

The `Configuration.load_config()` method [freqtrade/configuration/configuration.py:71-121]() executes the following sequence:

1. **Parse CLI Arguments**: `Arguments.get_parsed_arg()` [freqtrade/commands/__init__.py]() parses command-line options.
2. **Load Config Files**: `load_from_files()` [freqtrade/configuration/load_config.py:95-120]() reads and merges JSON files using `deep_merge_dicts()`.
3. **Process Environment Variables**: `environment_vars_to_dict()` [freqtrade/configuration/environment_vars.py:15-55]() converts `FREQTRADE__*` variables to nested dict.
4. **Merge CLI Arguments**: `Configuration._args_to_config()` [freqtrade/configuration/configuration.py:481-510]() overlays CLI arguments.
5. **Validate Schema**: `validate_config_schema()` [freqtrade/configuration/config_validation.py:46-71]() validates against JSON schema using `FreqtradeValidator` [freqtrade/configuration/config_validation.py:43]().
6. **Validate Consistency**: `validate_config_consistency()` [freqtrade/configuration/config_validation.py:73-99]() performs logical validation.

**Sources**: [freqtrade/configuration/configuration.py:71-121](), [freqtrade/configuration/load_config.py:95-120](), [freqtrade/configuration/environment_vars.py:15-55](), [freqtrade/configuration/config_validation.py:46-71](), [freqtrade/configuration/config_validation.py:73-99]()

## Environment Variable System

Environment variables provide configuration without exposing credentials in files. All variables must use the `FREQTRADE__` prefix (double underscore) defined in `ENV_VAR_PREFIX` [freqtrade/constants.py:131]().

### Environment Variable Syntax

| Pattern | Example | Resulting Config |
|---------|---------|------------------|
| `FREQTRADE__{KEY}` | `FREQTRADE__STAKE_AMOUNT=200` | `{"stake_amount": 200}` |
| `FREQTRADE__{SECTION}__{KEY}` | `FREQTRADE__EXCHANGE__KEY=xyz` | `{"exchange": {"key": "xyz"}}` |
| `FREQTRADE__{SECTION}__{SUB}__{KEY}` | `FREQTRADE__TELEGRAM__CHAT_ID=123` | `{"telegram": {"chat_id": "123"}}` |

**Implementation Details**:
- Environment variables are logged at startup [docs/configuration.md:55-56]().
- The `show-config` command [freqtrade/commands/build_config_commands.py:40-53]() displays merged configuration.
- Environment variables cannot override the `config` file path itself [docs/configuration.md:61-62]().
- Variable parsing is handled by `get_var_typed()` [freqtrade/configuration/environment_vars.py:82]() which attempts type conversion for ints, floats, and JSON lists.

**Sources**: [docs/configuration.md:25-64](), [freqtrade/constants.py:131](), [freqtrade/configuration/environment_vars.py:82]()

## Multiple Configuration Files

The configuration system supports loading multiple files to separate concerns.

### Using `add_config_files`

```json
{
  "max_open_trades": 3,
  "stake_currency": "USDT",
  "add_config_files": [
    "config-private.json"
  ]
}
```

Files listed in `add_config_files` [docs/configuration.md:89-93]() are loaded sequentially.

### Configuration File Merging

```mermaid
graph TD
    CONFIG_JSON["config.json<br/>max_open_trades: 3<br/>add_config_files: ['config-import.json']"]
    CONFIG_IMPORT["config-import.json<br/>max_open_trades: 10<br/>stake_amount: unlimited"]
    
    LOAD_FROM_FILES["load_from_files()<br/>load_config.py:95-167"]
    
    RESULT["Final Config<br/>max_open_trades: 3 (parent wins)<br/>stake_amount: unlimited (added)"]
    
    CONFIG_JSON --> LOAD_FROM_FILES
    CONFIG_IMPORT --> LOAD_FROM_FILES
    LOAD_FROM_FILES --> RESULT
```

**Merge Resolution Rules**

- Parent configuration file (primary) takes precedence over imported files [docs/configuration.md:100-102]().
- Imported files add new keys not present in parent [docs/configuration.md:126-128]().
- Within `add_config_files` array, later files override earlier files if they are at the same level [docs/configuration.md:130-131]().

**Sources**: [docs/configuration.md:65-131](), [freqtrade/configuration/load_config.py:95-120]()

## Configuration Validation

### Schema Validation

The configuration validation system uses JSON Schema. The schema adapts based on the `runmode`:

| Run Mode | Required Fields | Schema Constant |
|----------|----------------|-----------------|
| `DRY_RUN` / `LIVE` | `stake_currency`, `exchange`, etc. | `SCHEMA_TRADE_REQUIRED` |
| `BACKTEST` / `HYPEROPT` | Timeframe, exchange, etc. | `SCHEMA_BACKTEST_REQUIRED` |
| `WEBSERVER` | API server settings | `SCHEMA_MINIMAL_WEBSERVER` |

The `FreqtradeValidator` [freqtrade/configuration/config_validation.py:43]() extends `Draft4Validator` to handle defaults.

**Sources**: [freqtrade/configuration/config_validation.py:46-71](), [freqtrade/config_schema/config_schema.py]()

### Consistency Validation

The `validate_config_consistency()` function [freqtrade/configuration/config_validation.py:73-99]() performs logical checks:

- **Trailing Stoploss**: Ensures `trailing_stop_positive_offset` > `trailing_stop_positive` [freqtrade/configuration/config_validation.py:146-150]().
- **Price Configuration**: Validates market order price sides [freqtrade/configuration/config_validation.py:113-126]().
- **Unlimited Amount**: Prevents both `max_open_trades` and `stake_amount` from being unlimited [freqtrade/configuration/config_validation.py:102-110]().
- **FreqAI**: Validates FreqAI specific settings like `include_timeframes` [freqtrade/configuration/config_validation.py:91]().

**Sources**: [freqtrade/configuration/config_validation.py:73-210]()

## Configuration Class Architecture

### Key Classes and Modules

**`Configuration` Class** [freqtrade/configuration/configuration.py:34-547]()
- `load_config()`: Assembles configuration from all sources.
- `_args_to_config()`: Merges CLI arguments into the config dictionary [freqtrade/configuration/configuration.py:481-510]().

**`load_config` Module** [freqtrade/configuration/load_config.py]()
- `load_config_file()`: Reads single JSON file and strips comments [freqtrade/configuration/load_config.py:33-71]().
- `log_config_error_range()`: Displays context for JSON syntax errors [freqtrade/configuration/load_config.py:14-30]().

**`environment_vars` Module** [freqtrade/configuration/environment_vars.py]()
- `environment_vars_to_dict()`: Processes `FREQTRADE__` variables [freqtrade/configuration/environment_vars.py:15-55]().

**`config_validation` Module** [freqtrade/configuration/config_validation.py]()
- `validate_config_schema()`: Validates structural requirements [freqtrade/configuration/config_validation.py:46-71]().
- `validate_config_consistency()`: Validates logical trading rules [freqtrade/configuration/config_validation.py:73-99]().

**Sources**: [freqtrade/configuration/configuration.py](), [freqtrade/configuration/load_config.py](), [freqtrade/configuration/environment_vars.py](), [freqtrade/configuration/config_validation.py]()

## Credential Management

The `remove_exchange_credentials()` function [freqtrade/configuration/__init__.py:8]() removes sensitive keys like `api_key`, `secret`, and `password` from the configuration object before it is logged or passed to certain subsystems.

**Sources**: [freqtrade/configuration/__init__.py:8](), [tests/test_configuration.py:13-14]()

---

# Page: Core Trading System

# Core Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)

</details>



## Purpose and Scope

This document describes the core trading engine components that execute trading logic, manage positions, and interact with exchanges. It covers the primary execution flow for live and dry-run trading modes, focusing on how the bot orchestrates strategy evaluation, order placement, and trade lifecycle management.

For information about testing strategies with historical data, see [Backtesting System](#3.1). For machine learning capabilities, see [FreqAI Machine Learning System](#5.1). For control interfaces, see [User Interfaces and Control](#4).

## System Architecture

The core trading system consists of five primary components that work together to execute trades:

```mermaid
graph TB
    subgraph "Core Components"
        Bot["FreqtradeBot<br/>(Main Orchestrator)"]
        Strategy["IStrategy<br/>(User Logic)"]
        Exchange["Exchange<br/>(Market Interface)"]
        DataProvider["DataProvider<br/>(Data Hub)"]
        Persistence["Trade/Order Models<br/>(Database)"]
    end
    
    subgraph "Supporting Systems"
        Wallets["Wallets"]
        PairListManager["PairListManager"]
        ProtectionManager["ProtectionManager"]
        RPC["RPCManager"]
    end
    
    Bot --> Strategy
    Bot --> Exchange
    Bot --> DataProvider
    Bot --> Persistence
    Bot --> Wallets
    Bot --> PairListManager
    Bot --> ProtectionManager
    Bot --> RPC
    
    Strategy --> DataProvider
    DataProvider --> Exchange
    
    Strategy -.callback.-> Bot
    Exchange -.market data.-> DataProvider
    Persistence -.trade state.-> Bot
```

**Core Trading System Architecture**

The `FreqtradeBot` class serves as the central orchestrator, coordinating all trading activities. It initializes and maintains references to all subsystems, executes the main trading loop, and manages the trade lifecycle from entry to exit.

Sources: [freqtrade/freqtradebot.py:73-156]()

## Component Interactions

```mermaid
sequenceDiagram
    participant Config
    participant Bot as FreqtradeBot
    participant Strategy as IStrategy
    participant Exchange
    participant DP as DataProvider
    participant DB as Trade/Order
    
    Config->>Bot: Initialize with config
    Bot->>Exchange: Load exchange instance
    Bot->>Strategy: Load strategy
    Bot->>DB: Initialize database
    Bot->>DP: Create DataProvider
    
    Note over Bot: Main Trading Loop (process())
    
    loop Every ~5 seconds
        Bot->>DB: Get open trades
        Bot->>Bot: Refresh active whitelist
        Bot->>DP: Refresh OHLCV data
        DP->>Exchange: Fetch candles for pairs
        Exchange-->>DP: Return OHLCV data
        
        Bot->>Strategy: analyze(whitelist)
        Strategy->>Strategy: populate_indicators()
        Strategy->>Strategy: populate_entry_trend()
        Strategy->>Strategy: populate_exit_trend()
        Strategy-->>Bot: Analysis complete
        
        Bot->>Bot: manage_open_orders()
        Bot->>Bot: exit_positions(trades)
        
        alt Has open trade slots
            Bot->>Bot: enter_positions()
            Bot->>Strategy: get_entry_signal(pair)
            Strategy-->>Bot: Signal + tag
            
            alt Entry signal found
                Bot->>Strategy: confirm_trade_entry()
                Strategy-->>Bot: Confirmed
                Bot->>Bot: execute_entry()
                Bot->>Exchange: Place order
                Exchange-->>Bot: Order created
                Bot->>DB: Create Trade record
            end
        end
    end
```

**Main Trading Loop Sequence**

This diagram illustrates the primary execution flow during each bot iteration. The `process()` method coordinates data fetching, strategy analysis, and trade management in a continuous loop.

Sources: [freqtrade/freqtradebot.py:247-301]()

## Core Components

### FreqtradeBot

The `FreqtradeBot` class is the main entry point and orchestrator for all trading operations. It maintains the bot state, coordinates subsystems, and implements the core trading loop.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `config` | `Config` | Bot configuration dictionary |
| `strategy` | `IStrategy` | Loaded trading strategy instance |
| `exchange` | `Exchange` | Exchange connection and API wrapper |
| `dataprovider` | `DataProvider` | Market data access hub |
| `wallets` | `Wallets` | Account balance management |
| `rpc` | `RPCManager` | RPC interface coordination |
| `state` | `State` | Current bot state (RUNNING, STOPPED, etc.) |
| `active_pair_whitelist` | `list[str]` | Current tradable pairs |

Key responsibilities:
- Initialize all subsystems with proper dependencies [freqtrade/freqtradebot.py:80-156]()
- Execute the main `process()` loop and manage bot state [freqtrade/freqtradebot.py:247-301]()
- Coordinate Futures specific updates like funding fees and liquidation prices [freqtrade/freqtradebot.py:160-172]()
- Manage trade entry and exit logic using strategy callbacks.

Sources: [freqtrade/freqtradebot.py:73-172]()

### Exchange Integration

The `Exchange` class provides a unified abstraction over the CCXT library, handling exchange-specific quirks and providing consistent interfaces for market data and order operations.

Key capabilities:
- Market data fetching (OHLCV, orderbook, tickers) via CCXT [freqtrade/exchange/exchange.py:18-20]()
- Precision handling and contract size conversions [freqtrade/exchange/exchange.py:83-95]()
- WebSocket support for real-time data via `ExchangeWS` [freqtrade/exchange/exchange.py:103]()
- Subclasses for specific exchanges like `Binance` [freqtrade/exchange/binance.py:30]() and `Kraken` [freqtrade/exchange/kraken.py:19]() to handle API differences.

The `Exchange` class supports spot, margin, and futures trading modes, with configuration validated at initialization [freqtrade/exchange/exchange.py:182-194]().

For details, see [Exchange Integration](#2.2).

Sources: [freqtrade/exchange/exchange.py:121-200](), [freqtrade/exchange/binance.py:30-86](), [freqtrade/exchange/kraken.py:19-41]()

### Strategy Interface and Development

The `IStrategy` interface defines the contract that all user strategies must implement. It provides callbacks for indicator calculation, signal generation, and trade lifecycle events.

**Mandatory Methods:**

| Method | Purpose |
|--------|---------|
| `populate_indicators()` | Calculate technical indicators on dataframe [freqtrade/strategy/interface.py:39]() |
| `populate_entry_trend()` | Mark entry signals with `enter_long`/`enter_short` columns |
| `populate_exit_trend()` | Mark exit signals with `exit_long`/`exit_short` columns |

**Advanced Strategy Features:**
- **Informative Pairs**: Use `@informative` decorators to fetch data from different timeframes or pairs [freqtrade/strategy/interface.py:36-42]().
- **Position Adjustment**: Enable DCA logic via `position_adjustment_enable` [freqtrade/strategy/interface.py:118]().
- **Futures Support**: Strategies can define `can_short` to enable shorting in futures markets [freqtrade/strategy/interface.py:89]().

For details, see [Strategy Interface and Development](#2.3).

Sources: [freqtrade/strategy/interface.py:52-187]()

### Data Provider and Market Data

The `DataProvider` class serves as the central hub for accessing market data. It caches OHLCV data and provides access to informative pairs.

Key features:
- Cached OHLCV data access for strategies.
- Management of `PairListManager` to handle dynamic whitelists [freqtrade/freqtradebot.py:126-128]().
- Integration with `ExternalMessageConsumer` for external signal sources [freqtrade/freqtradebot.py:136-140]().

For details, see [Data Provider and Market Data](#2.4).

Sources: [freqtrade/freqtradebot.py:125-140]()

### Persistence Layer

The persistence layer uses SQLAlchemy to track trade state in the database.

**Key Models:**
- **Trade**: Represents a position, tracking entry/exit, profit, and leverage [freqtrade/persistence:49]().
- **Order**: Represents individual CCXT orders associated with a trade [freqtrade/persistence:49]().
- **PairLocks**: Manages temporary trading bans on specific pairs [freqtrade/persistence:49]().

The bot initializes the database connection via `init_db` during startup [freqtrade/freqtradebot.py:108]().

For details, see [Persistence Layer](#2.5).

Sources: [freqtrade/freqtradebot.py:49-108](), [freqtrade/persistence/key_value_store.py:50]()

### Order Execution and Pricing

The bot manages the full order lifecycle, from initial creation to final settlement or cancellation.

Key responsibilities:
- **Order Placement**: Uses `exchange.create_order()` to execute strategy signals.
- **Pricing**: Handles limit/market orders and applies exchange-specific precision [freqtrade/exchange/exchange.py:89-94]().
- **Stoploss Management**: Supports on-exchange stoploss orders for supported exchanges like Binance [freqtrade/exchange/binance.py:36-40]() and Kraken [freqtrade/exchange/kraken.py:26-29]().

For details, see [Order Execution and Pricing](#2.6).

Sources: [freqtrade/exchange/binance.py:35-78](), [freqtrade/exchange/kraken.py:25-36]()

## Trading Loop Flow

The `process()` method executes the main trading loop, coordinating data fetching, strategy analysis, and trade management.

```mermaid
flowchart TD
    Start["process() called"] --> ReloadMarkets["exchange.reload_markets()"]
    ReloadMarkets --> UpdateFees["update_trades_without_assigned_fees()"]
    UpdateFees --> GetTrades["trades = Trade.get_open_trades()"]
    GetTrades --> RefreshWhitelist["active_pair_whitelist = _refresh_active_whitelist()"]
    RefreshWhitelist --> RefreshData["dataprovider.refresh(pairs, informative_pairs)"]
    
    RefreshData --> BotLoopStart["strategy.bot_loop_start()"]
    BotLoopStart --> Analyze["strategy.analyze(whitelist)"]
    
    Analyze --> ManageOrders["manage_open_orders()"]
    ManageOrders --> ExitPositions["exit_positions(trades)"]
    
    ExitPositions --> CheckAdjust{"position_adjustment_enable?"}
    CheckAdjust -->|Yes| AdjustPos["process_open_trade_positions()"]
    CheckAdjust -->|No| CheckSlots
    AdjustPos --> CheckSlots
    
    CheckSlots{"Free trade slots?"}
    CheckSlots -->|Yes| EnterPos["enter_positions()"]
    CheckSlots -->|No| Schedule
    EnterPos --> Schedule
    
    Schedule["_schedule.run_pending()"]
    Schedule --> Commit["Trade.commit()"]
    Commit --> ProcessMsgs["rpc.process_msg_queue()"]
    ProcessMsgs --> End["Return"]
```

**Process Loop Flow**

Sources: [freqtrade/freqtradebot.py:247-301]()

---

# Page: FreqtradeBot Core

# FreqtradeBot Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freqtrade/freqai/prediction_models/SKLearnRandomForestClassifier.py](freqtrade/freqai/prediction_models/SKLearnRandomForestClassifier.py)
- [freqtrade/freqai/prediction_models/XGBoostRFClassifier.py](freqtrade/freqai/prediction_models/XGBoostRFClassifier.py)
- [freqtrade/freqai/prediction_models/XGBoostRFRegressor.py](freqtrade/freqai/prediction_models/XGBoostRFRegressor.py)
- [freqtrade/freqai/prediction_models/XGBoostRegressor.py](freqtrade/freqai/prediction_models/XGBoostRegressor.py)
- [freqtrade/freqai/tensorboard/base_tensorboard.py](freqtrade/freqai/tensorboard/base_tensorboard.py)
- [freqtrade/freqai/tensorboard/tensorboard.py](freqtrade/freqai/tensorboard/tensorboard.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/persistence/wallet_history.py](freqtrade/persistence/wallet_history.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/wallets.py](freqtrade/wallets.py)
- [freqtrade/worker.py](freqtrade/worker.py)
- [tests/freqtradebot/test_freqtradebot.py](tests/freqtradebot/test_freqtradebot.py)
- [tests/freqtradebot/test_integration.py](tests/freqtradebot/test_integration.py)
- [tests/freqtradebot/test_stoploss_on_exchange.py](tests/freqtradebot/test_stoploss_on_exchange.py)
- [tests/optimize/conftest.py](tests/optimize/conftest.py)
- [tests/optimize/test_hyperoptloss.py](tests/optimize/test_hyperoptloss.py)
- [tests/persistence/test_trade_custom_data.py](tests/persistence/test_trade_custom_data.py)
- [tests/test_wallets.py](tests/test_wallets.py)

</details>



The `FreqtradeBot` class is the main orchestrator of the Freqtrade trading bot, responsible for coordinating all trading operations, managing the lifecycle of trades, and orchestrating interactions between strategies, exchanges, and data providers. This document covers the initialization, main process loop, trade management, and state handling within the `FreqtradeBot` class.

For information about strategy development and callbacks, see [Strategy Interface and Development](#2.3). For details about exchange integration, see [Exchange Integration](#2.2). For data flow and market data management, see [Data Provider and Market Data](#2.4).

## Overview and Responsibilities

The `FreqtradeBot` class serves as the central control unit that:
- Initializes and coordinates all subsystems (exchange, strategy, persistence, RPC).
- Executes the main trading loop approximately every 5 seconds.
- Manages the complete lifecycle of trades from entry to exit.
- Handles order execution, updates, and cancellations.
- Coordinates with the strategy for trading signals.
- Manages state transitions and error recovery.

Sources: [freqtrade/freqtradebot.py:74-78]()

## Component Architecture

### Core Components and Dependencies

The following diagram illustrates how the `FreqtradeBot` class acts as a hub for all other system components.

**System Entity Mapping**
```mermaid
graph TB
    FreqtradeBot["FreqtradeBot<br/>(freqtrade/freqtradebot.py)"]
    
    Config["Config<br/>(TypedDict)"]
    Exchange["Exchange<br/>(freqtrade/exchange/exchange.py)"]
    Strategy["IStrategy<br/>(freqtrade/strategy/interface.py)"]
    DataProvider["DataProvider<br/>(freqtrade/data/dataprovider.py)"]
    Wallets["Wallets<br/>(freqtrade/wallets.py)"]
    RPCManager["RPCManager<br/>(freqtrade/rpc/rpc_manager.py)"]
    PairListManager["PairListManager<br/>(freqtrade/plugins/pairlistmanager.py)"]
    ProtectionManager["ProtectionManager<br/>(freqtrade/plugins/protectionmanager.py)"]
    Database["Database<br/>(SQLAlchemy Models)"]
    ExternalMessageConsumer["ExternalMessageConsumer<br/>(freqtrade/rpc/external_message_consumer.py)"]
    Scheduler["Scheduler<br/>(schedule library)"]
    
    Config -->|initialize| FreqtradeBot
    FreqtradeBot -->|ExchangeResolver.load_exchange| Exchange
    FreqtradeBot -->|StrategyResolver.load_strategy| Strategy
    FreqtradeBot -->|instantiates| Wallets
    FreqtradeBot -->|instantiates| RPCManager
    FreqtradeBot -->|instantiates| DataProvider
    FreqtradeBot -->|instantiates| PairListManager
    FreqtradeBot -->|instantiates| ProtectionManager
    FreqtradeBot -->|init_db| Database
    FreqtradeBot -->|optional| ExternalMessageConsumer
    FreqtradeBot -->|instantiates| Scheduler
    
    DataProvider -->|calls| Exchange
    DataProvider -->|notifies| PairListManager
    Strategy -->|uses| DataProvider
    Strategy -->|uses| Wallets
    PairListManager -->|calls| Exchange
    PairListManager -->|uses| DataProvider
```

**Initialization Order**: The components are initialized in a specific order to ensure dependencies are available when needed. Exchange and Strategy are created first, followed by database initialization, then Wallets, RPC, DataProvider, and PairListManager.

Sources: [freqtrade/freqtradebot.py:80-140]()

### FreqtradeBot Class Structure

| Attribute | Type | Purpose |
|-----------|------|---------|
| `config` | `Config` | Configuration dictionary [freqtrade/freqtradebot.py:92]() |
| `exchange` | `Exchange` | Exchange interface instance [freqtrade/freqtradebot.py:97]() |
| `strategy` | `IStrategy` | Trading strategy instance [freqtrade/freqtradebot.py:101]() |
| `wallets` | `Wallets` | Wallet balance manager [freqtrade/freqtradebot.py:110]() |
| `dataprovider` | `DataProvider` | Market data access layer [freqtrade/freqtradebot.py:125]() |
| `pairlists` | `PairListManager` | Dynamic pair selection [freqtrade/freqtradebot.py:126]() |
| `rpc` | `RPCManager` | RPC communication manager [freqtrade/freqtradebot.py:123]() |
| `emc` | `ExternalMessageConsumer` | External message consumer (optional) [freqtrade/freqtradebot.py:136]() |
| `state` | `State` | Current bot state (RUNNING, STOPPED, etc.) [freqtrade/freqtradebot.py:89]() |
| `active_pair_whitelist` | `list[str]` | Currently active trading pairs [freqtrade/freqtradebot.py:86]() |
| `trading_mode` | `TradingMode` | SPOT or FUTURES [freqtrade/freqtradebot.py:114]() |
| `margin_mode` | `MarginMode` | CROSS, ISOLATED, or NONE [freqtrade/freqtradebot.py:115]() |
| `_exit_lock` | `Lock` | Threading lock for exit operations [freqtrade/freqtradebot.py:153]() |
| `_schedule` | `Scheduler` | Scheduled task runner [freqtrade/freqtradebot.py:158]() |

Sources: [freqtrade/freqtradebot.py:80-160]()

## Initialization Process

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main
    participant Bot as FreqtradeBot
    participant ExRes as ExchangeResolver
    participant StratRes as StrategyResolver
    participant DB as init_db
    
    Main->>Bot: __init__(config)
    Bot->>Bot: Set state = STOPPED
    
    Bot->>ExRes: load_exchange(config)
    ExRes-->>Bot: Exchange instance
    
    Bot->>StratRes: load_strategy(config)
    StratRes-->>Bot: IStrategy instance
    
    Bot->>Bot: validate_config_consistency(config)
    Bot->>Bot: Exchange.validate_config(config)
    
    Bot->>DB: init_db(db_url)
    
    Bot->>Bot: Create Wallets(config, exchange)
    Bot->>Bot: Create RPCManager(self)
    Bot->>Bot: Create DataProvider(config, exchange, rpc)
    Bot->>Bot: Create PairListManager(exchange, config, dataprovider)
    
    Bot->>Bot: Attach DataProvider/Wallets to Strategy
    
    Bot->>Bot: _refresh_active_whitelist()
    
    alt TradingMode.FUTURES
        Bot->>Bot: Schedule update_funding_fees()
        Bot->>Bot: Schedule update_all_liquidation_prices()
    end
    
    Bot-->>Main: FreqtradeBot ready
```

Sources: [freqtrade/freqtradebot.py:80-172]()

### Configuration Validation and Setup

The initialization process performs several validation steps:

1. **Exchange Configuration**: Credentials are removed from the config copy to prevent accidental exposure [freqtrade/freqtradebot.py:95]().
2. **Exchange Loading**: Uses `ExchangeResolver.load_exchange()` with leverage tiers enabled [freqtrade/freqtradebot.py:97-99]().
3. **Strategy Loading**: Uses `StrategyResolver.load_strategy()` [freqtrade/freqtradebot.py:101]().
4. **Config Consistency**: Validates configuration consistency after strategy is loaded [freqtrade/freqtradebot.py:104]().
5. **Exchange Validation**: Re-validates exchange compatibility with the loaded strategy [freqtrade/freqtradebot.py:106]().

Sources: [freqtrade/freqtradebot.py:92-108]()

### Trading Mode Specific Setup

For **FUTURES** trading mode, the bot schedules periodic tasks to keep internal state synchronized with the exchange:

- **Funding Fee Updates**: Scheduled at minutes 1 and 31 of every hour [freqtrade/freqtradebot.py:170-172]().
- **Liquidation Price Updates**: Recalculates prices for open positions to prevent unexpected liquidations.
- **Wallet Updates**: Refreshes wallet balances after funding/liquidation updates [freqtrade/freqtradebot.py:165]().

Sources: [freqtrade/freqtradebot.py:160-172]()

## Worker Process Manager

The `Worker` class (defined in `freqtrade/worker.py`) is responsible for managing the `FreqtradeBot` instance and the main execution loop.

### Worker Loop and Throttling

The Worker runs an infinite loop that calls the `FreqtradeBot.process()` method. It implements a throttling mechanism to ensure the bot doesn't spam the exchange API.

**Worker Loop Logic**
```mermaid
flowchart TD
    Start["Worker.run()"]
    GetState["state = freqtrade.state"]
    Notify["Notify Systemd / RPC Status"]
    
    CheckState{State?}
    
    Stopped["_process_stopped()"]
    Running["_process_running()"]
    Reload["_reconfigure()"]
    
    Throttle["_throttle(func, throttle_secs)"]
    Heartbeat["Log Heartbeat"]
    
    Start --> GetState
    GetState --> Notify
    Notify --> CheckState
    
    CheckState -->|STOPPED| Stopped
    CheckState -->|RUNNING/PAUSED| Running
    CheckState -->|RELOAD_CONFIG| Reload
    
    Stopped --> Throttle
    Running --> Throttle
    
    Throttle --> Heartbeat
    Heartbeat --> GetState
    Reload --> Start
```

Sources: [freqtrade/worker.py:76-143]()

### Throttling Implementation

The `_throttle` method ensures that the bot waits for a minimum amount of time between iterations. If a `timeframe` is provided, it attempts to align the next iteration with the start of the next candle [freqtrade/worker.py:168-177]().

Sources: [freqtrade/worker.py:145-181]()

## Main Process Loop

The `FreqtradeBot.process()` method is the central execution point called by the Worker. It orchestrates the following flow:

1. **Market Data Refresh**: Reloads exchange markets and fetches new OHLCV data via `dataprovider.refresh()`.
2. **Signal Generation**: Calls `strategy.analyze()` to populate indicators and generate entry/exit signals.
3. **Order Management**: Calls `manage_open_orders()` to handle timeouts and cancellations.
4. **Exit Execution**: Calls `exit_positions()` to process ROI, Stoploss, and Exit signals for open trades.
5. **Position Adjustment**: If enabled, calls `process_open_trade_positions()` for DCA logic.
6. **Entry Execution**: Calls `enter_positions()` to open new trades based on generated signals.

Sources: [freqtrade/freqtradebot.py:247-301]()

## Wallets and Balance Management

The `Wallets` class manages the bot's understanding of available capital.

### Wallet Initialization and Updates

- **Dry-Run**: In dry-run mode, balances are simulated based on the `dry_run_wallet` configuration [freqtrade/wallets.py:49-52](). It calculates "free" balance by taking the starting capital and adding/subtracting profits and locked stake from the database [freqtrade/wallets.py:120-125]().
- **Live**: In live mode, it calls `exchange.get_balances()` to retrieve actual exchange holdings.

### Stake Amount Calculation

The bot determines the stake amount for a new trade using `get_trade_stake_amount`. If `stake_amount` is set to `unlimited`, it divides the available tradable balance by the number of available trade slots [tests/test_wallets.py:157-164]().

Sources: [freqtrade/wallets.py:38-55](), [tests/test_wallets.py:145-181]()

## Sources
- [freqtrade/freqtradebot.py:74-172]()
- [freqtrade/worker.py:26-181]()
- [freqtrade/wallets.py:21-185]()
- [freqtrade/strategy/interface.py:52-187]()
- [tests/freqtradebot/test_freqtradebot.py:80-106]()
- [tests/test_wallets.py:22-181]()

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/exchanges.md](docs/exchanges.md)
- [docs/includes/exchange-features.md](docs/includes/exchange-features.md)
- [docs/stoploss.md](docs/stoploss.md)
- [freqtrade/exchange/__init__.py](freqtrade/exchange/__init__.py)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/binance_public_data.py](freqtrade/exchange/binance_public_data.py)
- [freqtrade/exchange/bingx.py](freqtrade/exchange/bingx.py)
- [freqtrade/exchange/bitget.py](freqtrade/exchange/bitget.py)
- [freqtrade/exchange/bitvavo.py](freqtrade/exchange/bitvavo.py)
- [freqtrade/exchange/bybit.py](freqtrade/exchange/bybit.py)
- [freqtrade/exchange/check_exchange.py](freqtrade/exchange/check_exchange.py)
- [freqtrade/exchange/common.py](freqtrade/exchange/common.py)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/exchange_types.py](freqtrade/exchange/exchange_types.py)
- [freqtrade/exchange/exchange_utils.py](freqtrade/exchange/exchange_utils.py)
- [freqtrade/exchange/exchange_ws.py](freqtrade/exchange/exchange_ws.py)
- [freqtrade/exchange/gate.py](freqtrade/exchange/gate.py)
- [freqtrade/exchange/htx.py](freqtrade/exchange/htx.py)
- [freqtrade/exchange/hyperliquid.py](freqtrade/exchange/hyperliquid.py)
- [freqtrade/exchange/idex.py](freqtrade/exchange/idex.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/exchange/kucoin.py](freqtrade/exchange/kucoin.py)
- [freqtrade/exchange/okx.py](freqtrade/exchange/okx.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_binance_public_data.py](tests/exchange/test_binance_public_data.py)
- [tests/exchange/test_bitget.py](tests/exchange/test_bitget.py)
- [tests/exchange/test_bitpanda.py](tests/exchange/test_bitpanda.py)
- [tests/exchange/test_bybit.py](tests/exchange/test_bybit.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_exchange_utils.py](tests/exchange/test_exchange_utils.py)
- [tests/exchange/test_exchange_ws.py](tests/exchange/test_exchange_ws.py)
- [tests/exchange/test_gate.py](tests/exchange/test_gate.py)
- [tests/exchange/test_htx.py](tests/exchange/test_htx.py)
- [tests/exchange/test_hyperliquid.py](tests/exchange/test_hyperliquid.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/exchange/test_kucoin.py](tests/exchange/test_kucoin.py)
- [tests/exchange/test_okx.py](tests/exchange/test_okx.py)
- [tests/exchange_online/test_ccxt_ws_compat.py](tests/exchange_online/test_ccxt_ws_compat.py)
- [tests/testdata/binance/binance_public_data/futures-APEUSDT-aggTrades-2024-10-18.zip](tests/testdata/binance/binance_public_data/futures-APEUSDT-aggTrades-2024-10-18.zip)
- [tests/testdata/binance/binance_public_data/futures-um-klines-BTCUSDT-1h-2024-10-28.zip](tests/testdata/binance/binance_public_data/futures-um-klines-BTCUSDT-1h-2024-10-28.zip)
- [tests/testdata/binance/binance_public_data/spot-PEPEUSDT-aggTrades-2024-10-27.zip](tests/testdata/binance/binance_public_data/spot-PEPEUSDT-aggTrades-2024-10-27.zip)
- [tests/testdata/binance/binance_public_data/spot-klines-BTCUSDT-1h-2024-10-28.zip](tests/testdata/binance/binance_public_data/spot-klines-BTCUSDT-1h-2024-10-28.zip)

</details>



## Purpose and Scope

The Exchange Integration layer (`freqtrade/exchange/`) provides a unified interface for cryptocurrency exchange interactions through CCXT. The base `Exchange` class abstracts common operations while exchange-specific subclasses (e.g., `Binance`, `Kraken`, `Bybit`, `OKX`) handle unique API requirements. This architecture enables Freqtrade to support 20+ exchanges with consistent behavior.

This page documents the `Exchange` class hierarchy, CCXT integration patterns, exchange-specific implementations, order execution flows, and market data fetching mechanisms.

---

## Architecture Overview

The exchange system is built on a hierarchical architecture with a base class providing common functionality and exchange-specific subclasses handling unique requirements.

```mermaid
graph TB
    subgraph "Core Bot Layer"
        FreqtradeBot["FreqtradeBot<br/>freqtradebot.py"]
    end
    
    subgraph "Exchange Abstraction Layer"
        ExchangeResolver["ExchangeResolver<br/>resolvers/exchange_resolver.py"]
        ExchangeBase["Exchange (Base Class)<br/>exchange/exchange.py"]
    end
    
    subgraph "Exchange Implementations"
        Binance["Binance<br/>exchange/binance.py"]
        Kraken["Kraken<br/>exchange/kraken.py"]
        Bybit["Bybit<br/>exchange/bybit.py"]
        OKX["Okx<br/>exchange/okx.py"]
        OtherExchanges["20+ Other Exchanges"]
    end
    
    subgraph "CCXT Library Layer"
        CCXTSync["ccxt (sync)<br/>ccxt module"]
        CCXTPro["ccxt.pro (async)<br/>ccxt_pro module"]
        ExchangeWS["ExchangeWS<br/>exchange/exchange_ws.py"]
    end
    
    subgraph "External APIs"
        BinanceAPI["Binance API"]
        KrakenAPI["Kraken API"]
        OtherAPIs["Other Exchange APIs"]
    end
    
    FreqtradeBot -->|"load_exchange()"| ExchangeResolver
    ExchangeResolver -->|instantiates| ExchangeBase
    ExchangeBase -.->|inherits| Binance
    ExchangeBase -.->|inherits| Kraken
    ExchangeBase -.->|inherits| Bybit
    ExchangeBase -.->|inherits| OKX
    ExchangeBase -.->|inherits| OtherExchanges
    
    Binance -->|"_init_ccxt()"| CCXTSync
    Binance -->|"_init_ccxt()"| CCXTPro
    Binance -.->|optional| ExchangeWS
    
    CCXTSync -->|REST API| BinanceAPI
    CCXTPro -->|REST API| KrakenAPI
    ExchangeWS -->|WebSocket| BinanceAPI
    CCXTPro -->|REST API| OtherAPIs
    
    style ExchangeBase fill:#f9f,stroke:#333,stroke-width:3px
    style FreqtradeBot fill:#9cf,stroke:#333,stroke-width:2px
```

**Sources:** [freqtrade/exchange/exchange.py:121-198](), [freqtrade/exchange/__init__.py:1-51](), [freqtrade/resolvers/exchange_resolver.py:1-50]()

---

## Exchange Base Class Structure

The `Exchange` class provides the core abstraction layer for all exchange interactions. It manages CCXT instances, market data, caching, and provides a consistent API regardless of the underlying exchange.

### Class Initialization and Configuration

**Title: Exchange Instance Initialization Components**

```mermaid
graph TB
    Init["Exchange.__init__()"]
    
    APISync["self._api<br/>ccxt.Exchange"]
    APIAsync["self._api_async<br/>ccxt_pro.Exchange"]
    APIWS["self._ws_async<br/>ccxt_pro.Exchange"]
    ExWS["self._exchange_ws<br/>ExchangeWS"]
    
    Markets["self._markets<br/>dict[str, Any]"]
    Fees["self._trading_fees<br/>dict[str, Any]"]
    
    KlinesCache["self._klines<br/>dict[PairWithTimeframe, DataFrame]"]
    TradesCache["self._trades<br/>dict[PairWithTimeframe, DataFrame]"]
    TickersCache["self._fetch_tickers_cache<br/>FtTTLCache"]
    RateCache["self._entry_rate_cache<br/>self._exit_rate_cache"]
    
    Init --> APISync
    Init --> APIAsync
    Init --> APIWS
    Init --> ExWS
    
    Init --> Markets
    Init --> Fees
    
    Init --> KlinesCache
    Init --> TradesCache
    Init --> TickersCache
    Init --> RateCache
```

The `Exchange.__init__()` method initializes three CCXT instances: `_api` for synchronous operations, `_api_async` for asynchronous REST calls, and optionally `_ws_async` for WebSocket connections [freqtrade/exchange/exchange.py:182-198](). It also pre-allocates caching dictionaries for market data and rate calculations with TTL-based caches to minimize API calls [freqtrade/exchange/exchange.py:200-240]().

**Sources:** [freqtrade/exchange/exchange.py:182-200]()

### FtHas Capabilities System

The `_ft_has_default` dictionary defines exchange-specific capabilities and behaviors. Exchanges inherit defaults and override specific features using `_ft_has` or `_ft_has_futures` [freqtrade/exchange/exchange.py:131-176]().

| Capability | Type | Default | Description |
|------------|------|---------|-------------|
| `stoploss_on_exchange` | bool | False | Exchange supports native stoploss orders |
| `stop_price_param` | str | "stopLossPrice" | Parameter name for stop price in orders |
| `order_time_in_force` | list | ["GTC"] | Supported time-in-force values |
| `ohlcv_partial_candle` | bool | True | Current candle is incomplete |
| `trades_pagination` | str | "time" | Pagination type: "time" or "id" |
| `trades_has_history` | bool | False | Exchange provides historical trades |
| `ws_enabled` | bool | False | WebSocket support tested and enabled |
| `ccxt_futures_name` | str | "swap" | CCXT futures market type name |

**Sources:** [freqtrade/exchange/exchange.py:131-173]()

---

## Exchange-Specific Implementations

Exchange subclasses override base class methods to handle exchange-specific behavior, parameters, and API quirks.

### Binance Exchange Implementation

Binance is a feature-complete implementation supporting both Spot and Futures (USDM) [freqtrade/exchange/binance.py:30-86]().

**Key Binance Features:**
- **Stoploss on Exchange**: Supported for both Spot and Futures [freqtrade/exchange/binance.py:36-58]().
- **Futures Validation**: `additional_exchange_init()` verifies that Hedge Mode and Multi-Asset Mode are disabled on the user's account [freqtrade/exchange/binance.py:121-157]().
- **Data Download**: Supports fast archive data downloading from Binance Public Data sources [freqtrade/exchange/binance.py:14-21]().
- **Liquidation Price**: Implements exchange-specific liquidation price calculations for Dry-run [freqtrade/exchange/binance.py:295-377]().

**Sources:** [freqtrade/exchange/binance.py:30-157](), [docs/exchanges.md:59-154]()

### Kraken Exchange Implementation

Kraken requires special handling for balance management and parameter formatting.

**Key Kraken Features:**
- **Balance Consolidation**: `consolidate_balances()` merges `.F` reward balances into the base currency [freqtrade/exchange/kraken.py:52-67]().
- **Used Balance Calculation**: Since Kraken's API doesn't always return accurate `used` balances, `get_balances()` manually calculates them by fetching open orders [freqtrade/exchange/kraken.py:86-104]().
- **Darkpool Filtering**: `market_is_tradable()` excludes darkpool pairs [freqtrade/exchange/kraken.py:43-50]().

**Sources:** [freqtrade/exchange/kraken.py:19-113]()

### OKX Exchange Implementation

OKX implementation handles specific futures requirements and account modes.

**Key OKX Features:**
- **Account Mode**: `additional_exchange_init()` detects if the account is in `net_mode` to determine position side logic [freqtrade/exchange/okx.py:86-105]().
- **Leverage Handling**: OKX requires specific `mgnMode` and `posSide` parameters when setting leverage or placing orders [freqtrade/exchange/okx.py:137-178]().
- **Candle Limits**: Overrides `ohlcv_candle_limit()` to handle OKX's 300-candle limit for spot/futures [freqtrade/exchange/okx.py:62-83]().

**Sources:** [freqtrade/exchange/okx.py:23-178]()

### Bybit Exchange Implementation

Bybit implementation handles Unified Account detection and specific futures settling.

**Key Bybit Features:**
- **Unified Account**: `additional_exchange_init()` checks for Unified Account status, which affects order fetching capabilities [freqtrade/exchange/bybit.py:82-110]().
- **Stoploss Props**: Overrides `stop_price_prop` to `"stopPrice"` and handles specific `triggerBy` price types [freqtrade/exchange/bybit.py:42-61]().
- **Order Pricing**: `_order_needs_price()` determines if market orders require a price parameter based on account type and trading mode [freqtrade/exchange/bybit.py:152-161]().

**Sources:** [freqtrade/exchange/bybit.py:19-161]()

---

## Order Execution and Retry Logic

The exchange layer provides methods for creating and managing orders with built-in retry logic for transient failures.

### The Retrier Decorator

Freqtrade uses a `retrier` decorator to handle temporary exchange errors (e.g., DDoS protection, network timeouts).

```mermaid
sequenceDiagram
    participant Bot as FreqtradeBot
    participant Exchange as Exchange Instance
    participant Retrier as retrier decorator
    participant CCXT as CCXT Library
    
    Bot->>Exchange: create_order()
    Exchange->>Retrier: Calls wrapped _create_order()
    
    loop API_RETRY_COUNT times
        Retrier->>CCXT: api.create_order()
        alt Success
            CCXT-->>Retrier: Order Data
            Retrier-->>Exchange: Order Data
            Exchange-->>Bot: Order Data
        else TemporaryError
            CCXT-->>Retrier: ccxt.NetworkError
            Retrier->>Retrier: calculate_backoff()
            Note over Retrier: Wait (exponential)
        else PermanentError
            CCXT-->>Retrier: ccxt.InsufficientFunds
            Retrier-->>Exchange: Raise OperationalException
            Exchange-->>Bot: Error
        end
    end
```

**Key Constants:**
- `API_RETRY_COUNT`: 4 [freqtrade/exchange/common.py:35]().
- `API_FETCH_ORDER_RETRY_COUNT`: 5 [freqtrade/exchange/common.py:36]().

**Sources:** [freqtrade/exchange/common.py:124-204](), [freqtrade/exchange/exchange.py:68-70]()

---

## Market Data Handling

### OHLCV Data Flow

OHLCV data is fetched using `fetch_ohlcv` and converted into Pandas DataFrames.

1. **Fetching**: `get_historic_ohlcv` retrieves data for a specific pair and timeframe [freqtrade/exchange/exchange.py:159-167]().
2. **Conversion**: `ohlcv_to_dataframe` converts the CCXT list format to a DataFrame [freqtrade/data/converter/ohlcv_converter.py]().
3. **Cleaning**: `clean_ohlcv_dataframe` removes duplicates and handles partial candles [freqtrade/data/converter/ohlcv_converter.py]().

### WebSocket Support (ccxt.pro)

Exchanges with `ws_enabled` can use WebSockets for real-time data [freqtrade/exchange/exchange.py:171]().

- **ExchangeWS**: Manages background WebSocket tasks [freqtrade/exchange/exchange_ws.py]().
- **watchOHLCV**: CCXT Pro method used to stream candle updates.

**Sources:** [freqtrade/exchange/exchange.py:195-198](), [freqtrade/exchange/exchange_ws.py:1-103]()

---

## Precision and Rounding

Freqtrade ensures all amounts and prices comply with exchange filters before sending orders.

- **Price Precision**: `price_to_precision()` uses the market's price precision and rounding mode [freqtrade/exchange/exchange_utils.py:94]().
- **Amount Precision**: `amount_to_precision()` handles base currency precision [freqtrade/exchange/exchange_utils.py:89]().
- **Contract Precision**: `amount_to_contract_precision()` handles futures contract sizing [freqtrade/exchange/exchange_utils.py:87]().

**Sources:** [freqtrade/exchange/exchange_utils.py:84-95]()

---

# Page: Strategy Interface and Development

# Strategy Interface and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bot-basics.md](docs/bot-basics.md)
- [docs/data-download.md](docs/data-download.md)
- [docs/deprecated.md](docs/deprecated.md)
- [docs/includes/strategy-imports.md](docs/includes/strategy-imports.md)
- [docs/strategy-advanced.md](docs/strategy-advanced.md)
- [docs/strategy-callbacks.md](docs/strategy-callbacks.md)
- [docs/strategy-customization.md](docs/strategy-customization.md)
- [docs/strategy_migration.md](docs/strategy_migration.md)
- [freqtrade/commands/strategy_utils_commands.py](freqtrade/commands/strategy_utils_commands.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/resolvers/__init__.py](freqtrade/resolvers/__init__.py)
- [freqtrade/resolvers/exchange_resolver.py](freqtrade/resolvers/exchange_resolver.py)
- [freqtrade/resolvers/hyperopt_resolver.py](freqtrade/resolvers/hyperopt_resolver.py)
- [freqtrade/resolvers/iresolver.py](freqtrade/resolvers/iresolver.py)
- [freqtrade/resolvers/pairlist_resolver.py](freqtrade/resolvers/pairlist_resolver.py)
- [freqtrade/resolvers/protection_resolver.py](freqtrade/resolvers/protection_resolver.py)
- [freqtrade/resolvers/strategy_resolver.py](freqtrade/resolvers/strategy_resolver.py)
- [freqtrade/strategy/__init__.py](freqtrade/strategy/__init__.py)
- [freqtrade/strategy/hyper.py](freqtrade/strategy/hyper.py)
- [freqtrade/strategy/informative_decorator.py](freqtrade/strategy/informative_decorator.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/strategy/strategy_helper.py](freqtrade/strategy/strategy_helper.py)
- [freqtrade/strategy/strategy_wrapper.py](freqtrade/strategy/strategy_wrapper.py)
- [freqtrade/strategy/strategyupdater.py](freqtrade/strategy/strategyupdater.py)
- [freqtrade/templates/base_strategy.py.j2](freqtrade/templates/base_strategy.py.j2)
- [freqtrade/templates/sample_strategy.py](freqtrade/templates/sample_strategy.py)
- [freqtrade/templates/strategy_subtemplates/strategy_methods_advanced.j2](freqtrade/templates/strategy_subtemplates/strategy_methods_advanced.j2)
- [tests/strategy/strats/informative_decorator_strategy.py](tests/strategy/strats/informative_decorator_strategy.py)
- [tests/strategy/strats/informative_decorator_strategy_cache.py](tests/strategy/strats/informative_decorator_strategy_cache.py)
- [tests/strategy/test_interface.py](tests/strategy/test_interface.py)
- [tests/strategy/test_strategy_helpers.py](tests/strategy/test_strategy_helpers.py)
- [tests/strategy/test_strategy_loading.py](tests/strategy/test_strategy_loading.py)
- [tests/strategy/test_strategy_safe_wrapper.py](tests/strategy/test_strategy_safe_wrapper.py)
- [tests/test_candle_columns.py](tests/test_candle_columns.py)
- [tests/test_strategy_updater.py](tests/test_strategy_updater.py)

</details>



This page documents the `IStrategy` interface, which defines how trading strategies are implemented in Freqtrade. Strategies contain all trading logic including indicator calculation, entry/exit signal generation, and trade management callbacks.

**Scope**: This page covers the strategy interface structure, mandatory methods, optional callbacks, and development patterns. For callback implementation details, see [Strategy Callbacks and Customization](#5.2). For basic strategy development workflow, see other documentation. For data access patterns in strategies, see [Data Provider and Market Data](#2.4).

---

## IStrategy Interface Overview

The [`IStrategy`](freqtrade/strategy/interface.py:52-1909)() abstract base class defines the contract between user strategies and the Freqtrade bot. All custom strategies must inherit from this class and implement its mandatory methods.

### Interface Version

Strategies specify their interface version via the `INTERFACE_VERSION` class attribute:

```python
INTERFACE_VERSION: int = 3
```

- **Version 1**: Deprecated, no longer supported.
- **Version 2**: Introduced `metadata` dict in populate methods.
- **Version 3**: Added support for short trades and leverage (current).

[freqtrade/strategy/interface.py:63-68]()

### Core Class Structure

**Strategy Inheritance and Mixins**
```mermaid
classDiagram
    class IStrategy {
        <<abstract>>
        +INTERFACE_VERSION: int
        +timeframe: str
        +stoploss: float
        +minimal_roi: dict
        +startup_candle_count: int
        +dp: DataProvider
        +wallets: Wallets
        +populate_indicators()* DataFrame
        +populate_entry_trend()* DataFrame
        +populate_exit_trend()* DataFrame
        +bot_start() None
        +bot_loop_start() None
        +custom_stake_amount() float
        +custom_stoploss() float
        +custom_roi() float
        +custom_exit() str
        +confirm_trade_entry() bool
        +confirm_trade_exit() bool
        +adjust_trade_position() float
    }
    
    class HyperStrategyMixin {
        +load_params_from_file()
        +ft_load_hyper_params()
        +ft_set_special_params_from_file()
    }
    
    class UserStrategy {
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
    }
    
    IStrategy --|> ABC
    IStrategy --|> HyperStrategyMixin
    UserStrategy --|> IStrategy
```

**Sources**: [freqtrade/strategy/interface.py:52-158](), [freqtrade/strategy/hyper.py:26-161]()

---

## Mandatory Methods

Every strategy must implement three abstract methods that define the core trading logic:

### populate_indicators

Calculates technical indicators on OHLCV data. Called once per pair during each data refresh cycle.

```python
@abstractmethod
def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    """
    :param dataframe: DataFrame with OHLCV data from exchange
    :param metadata: Additional info including 'pair'
    :return: DataFrame with calculated indicators
    """
```

**Key points**:
- Adds indicator columns to the dataframe.
- Must return the dataframe with original OHLCV columns intact.
- The `metadata['pair']` contains the trading pair being analyzed.

[freqtrade/strategy/interface.py:227-235]() (Note: lines referenced from standard interface version)

### populate_entry_trend

Generates entry signals by setting the `enter_long` column (and optionally `enter_short` for shorts).

```python
def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    """
    :param dataframe: DataFrame with indicators
    :param metadata: Additional info including 'pair'
    :return: DataFrame with entry signal columns
    """
```

**Signal columns**:
- `enter_long`: Set to `1` for long entry signals, `0` otherwise.
- `enter_short`: Set to `1` for short entry signals (requires `can_short = True`).
- `enter_tag`: Optional string to tag the entry reason.

[freqtrade/strategy/interface.py:246-253]()

### populate_exit_trend

Generates exit signals by setting the `exit_long` column (and optionally `exit_short` for shorts).

```python
def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    """
    :param dataframe: DataFrame with indicators
    :param metadata: Additional info including 'pair'
    :return: DataFrame with exit signal columns
    """
```

**Signal columns**:
- `exit_long`: Set to `1` for long exit signals, `0` otherwise.
- `exit_short`: Set to `1` for short exit signals.
- `exit_tag`: Optional string to tag the exit reason.

[freqtrade/strategy/interface.py:265-272]()

**Sources**: [freqtrade/strategy/interface.py:227-272](), [docs/strategy-customization.md:39-64]()

---

## Strategy Execution Flow

The following diagram shows how strategy methods are called during the bot's main execution loop.

**Bot to Strategy Interaction Flow**
```mermaid
sequenceDiagram
    participant Bot as FreqtradeBot
    participant Strat as IStrategy
    participant DP as DataProvider
    
    Note over Bot,Strat: Initialization Phase
    Bot->>Strat: __init__(config)
    Bot->>Strat: ft_bot_start()
    Strat->>Strat: bot_start()
    
    Note over Bot,Strat: Each Iteration Loop
    Bot->>Strat: bot_loop_start(current_time)
    
    loop For each pair
        Bot->>DP: Refresh OHLCV data
        Bot->>Strat: populate_indicators(df, metadata)
        Strat-->>Bot: df with indicators
        Bot->>Strat: populate_entry_trend(df, metadata)
        Strat-->>Bot: df with entry signals
        Bot->>Strat: populate_exit_trend(df, metadata)
        Strat-->>Bot: df with exit signals
    end
    
    Note over Bot,Strat: Entry Logic
    Bot->>Strat: custom_stake_amount(...)
    Bot->>Strat: leverage(...) [futures only]
    Bot->>Strat: confirm_trade_entry(...)
    Bot->>Strat: custom_entry_price(...)
    
    Note over Bot,Strat: Exit Logic (per open trade)
    Bot->>Strat: custom_stoploss(...)
    Bot->>Strat: custom_roi(...)
    Bot->>Strat: custom_exit(...)
    Bot->>Strat: confirm_trade_exit(...)
    Bot->>Strat: custom_exit_price(...)
    
    Note over Bot,Strat: Position Management
    Bot->>Strat: adjust_trade_position(...) [if enabled]
    Bot->>Strat: order_filled(...) [on order fill]
```

**Sources**: [freqtrade/freqtradebot.py:80-158](), [docs/strategy-callbacks.md:1-27]()

---

## Strategy Loading and Resolution

Freqtrade uses a plugin-based resolution system to load strategies by name. The `StrategyResolver` handles finding the file, validating the class, and merging configuration overrides.

**Strategy Resolution Sequence**
```mermaid
sequenceDiagram
    participant C as CLI/Config
    participant SR as StrategyResolver
    participant IR as IResolver
    participant S as IStrategy Instance

    C->>SR: load_strategy(config)
    SR->>IR: build_search_paths(config)
    IR-->>SR: List of Paths (user_data/strategies, etc.)
    SR->>IR: _load_object(paths, object_name)
    IR->>IR: _search_object(directory, object_name)
    Note right of IR: inspect.isclass(obj) and issubclass(obj, IStrategy)
    IR-->>SR: UserStrategy Class
    SR->>S: Instantiate UserStrategy(config)
    S->>S: ft_set_special_params_from_file()
    SR->>SR: _override_attribute_helper()
    Note right of SR: Config overrides Strategy attributes
    SR-->>C: Initialized Strategy
```

**Key Resolution Attributes**:
- `minimal_roi`: Strategy default overridden by config. [freqtrade/resolvers/strategy_resolver.py:59]()
- `stoploss`: Strategy default overridden by config. [freqtrade/resolvers/strategy_resolver.py:61]()
- `timeframe`: Strategy default overridden by config. [freqtrade/resolvers/strategy_resolver.py:60]()

**Sources**: [freqtrade/resolvers/strategy_resolver.py:26-146](), [freqtrade/resolvers/iresolver.py:38-184]()

---

## State Management and Callbacks

### Lifecycle Callbacks
- `bot_start()`: Called once at startup. [docs/strategy-callbacks.md:45-55]()
- `bot_loop_start()`: Called at the beginning of every bot iteration. [docs/strategy-callbacks.md:73-86]()

### Trade Entry Callbacks
- `custom_stake_amount()`: Adjusts stake for a specific entry. [docs/strategy-callbacks.md:96-113]()
- `confirm_trade_entry()`: Final check before placing an entry order. [freqtrade/strategy/interface.py:353-387]()

### Trade Exit Callbacks
- `custom_exit()`: Dynamic exit signal logic per trade. [docs/strategy-callbacks.md:144-153]()
- `custom_stoploss()`: Dynamically adjust stoploss ratio. [freqtrade/strategy/interface.py:441-470]()
- `custom_roi()`: Dynamically adjust ROI table. [freqtrade/strategy/interface.py:472-499]()

### Position Adjustment (DCA)
Strategies can manage multiple entries and partial exits for a single trade using `adjust_trade_position()`. This requires `position_adjustment_enable = True`.

**Sources**: [freqtrade/strategy/interface.py:649-690](), [docs/strategy-advanced.md:41-82]()

---

## Persistent Storage

Strategies can store trade-specific metadata in the database using the `Trade` object's custom data methods. This allows state to survive bot restarts.

- `trade.set_custom_data(key, value)`: Stores a JSON-serializable value. [docs/strategy-advanced.md:18-22]()
- `trade.get_custom_data(key)`: Retrieves the stored value. [docs/strategy-advanced.md:96-98]()

**Sources**: [docs/strategy-advanced.md:14-101]()

---

## Helper Functions

### Informative Data
The `@informative` decorator and `merge_informative_pair` utility allow strategies to use data from other timeframes or pairs without lookahead bias.

```python
from freqtrade.strategy import merge_informative_pair

# Example usage in populate_indicators
informative = self.dp.get_pair_dataframe(pair="BTC/USDT", timeframe="1h")
dataframe = merge_informative_pair(dataframe, informative, self.timeframe, "1h", ffill=True)
```

**Sources**: [freqtrade/strategy/informative_decorator.py:24-74](), [tests/strategy/test_strategy_helpers.py:19-72]()

### Stoploss Calculations
- `stoploss_from_absolute()`: Calculate stoploss ratio from a price level. [tests/strategy/test_strategy_helpers.py:10]()
- `stoploss_from_open()`: Calculate stoploss ratio relative to the entry price. [tests/strategy/test_strategy_helpers.py:10]()

**Sources**: [tests/strategy/test_strategy_helpers.py:1-15]()

---

# Page: Data Provider and Market Data

# Data Provider and Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced-orderflow.md](docs/advanced-orderflow.md)
- [freqtrade/candle_columns.py](freqtrade/candle_columns.py)
- [freqtrade/data/btanalysis/__init__.py](freqtrade/data/btanalysis/__init__.py)
- [freqtrade/data/btanalysis/bt_fileutils.py](freqtrade/data/btanalysis/bt_fileutils.py)
- [freqtrade/data/btanalysis/historic_precision.py](freqtrade/data/btanalysis/historic_precision.py)
- [freqtrade/data/converter/__init__.py](freqtrade/data/converter/__init__.py)
- [freqtrade/data/converter/converter.py](freqtrade/data/converter/converter.py)
- [freqtrade/data/converter/orderflow.py](freqtrade/data/converter/orderflow.py)
- [freqtrade/data/converter/trade_converter.py](freqtrade/data/converter/trade_converter.py)
- [freqtrade/data/converter/trade_converter_kraken.py](freqtrade/data/converter/trade_converter_kraken.py)
- [freqtrade/data/dataprovider.py](freqtrade/data/dataprovider.py)
- [freqtrade/data/history/__init__.py](freqtrade/data/history/__init__.py)
- [freqtrade/data/history/datahandlers/arrowdatahandler.py](freqtrade/data/history/datahandlers/arrowdatahandler.py)
- [freqtrade/data/history/datahandlers/featherdatahandler.py](freqtrade/data/history/datahandlers/featherdatahandler.py)
- [freqtrade/data/history/datahandlers/idatahandler.py](freqtrade/data/history/datahandlers/idatahandler.py)
- [freqtrade/data/history/datahandlers/jsondatahandler.py](freqtrade/data/history/datahandlers/jsondatahandler.py)
- [freqtrade/data/history/datahandlers/parquetdatahandler.py](freqtrade/data/history/datahandlers/parquetdatahandler.py)
- [freqtrade/data/history/history_utils.py](freqtrade/data/history/history_utils.py)
- [freqtrade/enums/candletype.py](freqtrade/enums/candletype.py)
- [tests/data/test_converter.py](tests/data/test_converter.py)
- [tests/data/test_converter_orderflow.py](tests/data/test_converter_orderflow.py)
- [tests/data/test_datahandler.py](tests/data/test_datahandler.py)
- [tests/data/test_dataprovider.py](tests/data/test_dataprovider.py)
- [tests/data/test_download_data.py](tests/data/test_download_data.py)
- [tests/data/test_historic_precision.py](tests/data/test_historic_precision.py)
- [tests/data/test_history.py](tests/data/test_history.py)
- [tests/data/test_trade_converter_kraken.py](tests/data/test_trade_converter_kraken.py)
- [tests/leverage/test_candletype.py](tests/leverage/test_candletype.py)
- [tests/testdata/kraken/trades_csv/BCHEUR.csv](tests/testdata/kraken/trades_csv/BCHEUR.csv)
- [tests/testdata/kraken/trades_csv/incremental_q2/BCHEUR.csv](tests/testdata/kraken/trades_csv/incremental_q2/BCHEUR.csv)

</details>



## Purpose and Scope

This page documents the `DataProvider` component and the market data infrastructure within Freqtrade. The `DataProvider` acts as the primary technical interface for strategies to access OHLCV candles, tickers, order books, and external data. It orchestrates the flow of data from exchange-level caches to analyzed DataFrames containing technical indicators.

This documentation covers the implementation of the `DataProvider` class, historical data storage formats (JSON, Feather, Parquet), data converters, and the internal mechanisms for data refresh and caching.

---

## Architecture Overview

The DataProvider system is positioned between the `Exchange` layer and the `IStrategy` implementation. It manages the lifecycle of market data, ensuring that strategies operate on consistent, cleaned, and timely information.

### Data Flow Architecture

```mermaid
graph TB
    subgraph StrategyLayer["Strategy Layer (IStrategy)"]
        IStrategy["IStrategy Implementation"]
        DP_Ref["self.dp (DataProvider)"]
    end
    
    subgraph DataProviderLayer["Data Provider Layer"]
        DataProvider["DataProvider<br/>freqtrade/data/dataprovider.py"]
        AnalyzedCache["__cached_pairs<br/>Analyzed DF Cache"]
        BT_Cache["__cached_pairs_backtesting<br/>Backtest Data Cache"]
    end
    
    subgraph HistoryLayer["History & Storage Layer"]
        HistoryUtils["history_utils.py"]
        DataHandler["IDataHandler Implementation<br/>(Feather, Parquet, JSON)"]
        Disk["Local Storage<br/>(user_data/data/)"]
    end
    
    subgraph ExchangeLayer["Exchange Layer"]
        Exchange["Exchange<br/>freqtrade/exchange/exchange.py"]
        KlinesCache["_klines: dict"]
    end
    
    IStrategy -->|"dp.ohlcv()"| DataProvider
    DataProvider -->|"load_pair_history()"| HistoryUtils
    HistoryUtils -->|"ohlcv_load()"| DataHandler
    DataHandler -->|"Read"| Disk
    
    DataProvider -->|"refresh_latest_ohlcv()"| Exchange
    Exchange -->|"fetch_ohlcv()"| CCXT["CCXT Library"]
    
    DataProvider -->|"Store Analyzed"| AnalyzedCache
```

**Sources:** [freqtrade/data/dataprovider.py:39-60](), [freqtrade/data/history/history_utils.py:45-84](), [freqtrade/data/history/datahandlers/idatahandler.py:38-43]()

---

## DataProvider System

The `DataProvider` class ([freqtrade/data/dataprovider.py:39]()) provides a unified API for both Live/Dry-run and Backtesting modes.

### Key Internal Structures

| Attribute | Type | Purpose |
|-----------|------|---------|
| `__cached_pairs` | `dict[PairWithTimeframe, tuple[DataFrame, datetime]]` | Stores analyzed DataFrames in Live/Dry-run modes. [freqtrade/data/dataprovider.py:51]() |
| `__cached_pairs_backtesting` | `dict[PairWithTimeframe, DataFrame]` | Stores pre-loaded historical data for backtesting. [freqtrade/data/dataprovider.py:55]() |
| `__producer_pairs_df` | `dict[str, dict[PairWithTimeframe, ...]]` | Holds data received from external message producers. [freqtrade/data/dataprovider.py:56-58]() |
| `_exchange` | `Exchange` | Reference to the exchange wrapper for live data fetching. [freqtrade/data/dataprovider.py:48]() |

### Core Data Access Methods

*   **`ohlcv(pair, timeframe, candle_type, ...)`**: The primary method for strategies to get candle data. In Live mode, it fetches from the exchange cache; in Backtesting, it uses `__cached_pairs_backtesting`. [freqtrade/data/dataprovider.py:202-243]()
*   **`historic_ohlcv(...)`**: Explicitly loads historical data from disk using `load_pair_history`. [freqtrade/data/dataprovider.py:255-279]()
*   **`get_pair_dataframe(...)`**: Returns the analyzed DataFrame (including indicators) for a specific pair. [freqtrade/data/dataprovider.py:302-332]()
*   **`ticker(pair)`**: Returns the latest ticker data (bid/ask/last) from the exchange. [freqtrade/data/dataprovider.py:438-449]()
*   **`orderbook(pair, maximum)`**: Returns the L2 order book for the specified pair. [freqtrade/data/dataprovider.py:451-464]()

**Sources:** [freqtrade/data/dataprovider.py:39-60](), [freqtrade/data/dataprovider.py:202-243]()

---

## Historical Data Storage

Freqtrade supports multiple storage formats for OHLCV and trade data, managed by the `IDataHandler` interface.

### Data Storage Formats

| Format | Class | Extension | Characteristics |
|--------|-------|-----------|-----------------|
| **Feather** | `FeatherDataHandler` | `.feather` | High-performance columnar storage using Apache Arrow. Default for new installations. |
| **Parquet** | `ParquetDataHandler` | `.parquet` | Efficient columnar storage with excellent compression. |
| **JSON** | `JsonDataHandler` | `.json` | Human-readable but slow and memory-intensive. |
| **JSON GZ** | `JsonGzDataHandler` | `.json.gz` | Compressed JSON files. |

**Sources:** [freqtrade/data/history/datahandlers/idatahandler.py:38-75](), [freqtrade/data/history/datahandlers/arrowdatahandler.py:21-27]()

### IDataHandler Interface

The `IDataHandler` abstract class defines the contract for reading and writing market data to disk.

```mermaid
classDiagram
    class IDataHandler {
        <<abstract>>
        +ohlcv_store(pair, timeframe, data, candle_type)
        +ohlcv_load(pair, timeframe, timerange, candle_type)
        +trades_store(pair, data, trading_mode)
        +trades_load(pair, trading_mode, timerange)
        #_normalize_columns(df, pair, candle_type)
    }
    class ArrowDataHandler {
        <<abstract>>
        #_load_ohlcv_dataframe(filename, timeframe, timerange)
        #_build_arrow_ohlcv_filter(timerange, timeframe)
    }
    class FeatherDataHandler {
        #_store_dataframe(data, filename)
        #_load_dataframe(filename)
    }
    class ParquetDataHandler {
        #_store_dataframe(data, filename)
        #_load_dataframe(filename)
    }
    class JsonDataHandler {
        +ohlcv_store(...)
        +ohlcv_load(...)
    }

    IDataHandler <|-- ArrowDataHandler
    ArrowDataHandler <|-- FeatherDataHandler
    ArrowDataHandler <|-- ParquetDataHandler
    IDataHandler <|-- JsonDataHandler
```

**Sources:** [freqtrade/data/history/datahandlers/idatahandler.py:38-75](), [freqtrade/data/history/datahandlers/arrowdatahandler.py:21-27]()

---

## Data Converters and Cleaning

Raw data from exchanges or disk often requires normalization before being used by technical analysis libraries like TA-Lib.

### OHLCV Normalization (`ohlcv_to_dataframe`)

This process ensures the DataFrame has the correct columns (`date`, `open`, `high`, `low`, `close`, `volume`), correct data types (floats), and handles missing data. [freqtrade/data/converter/converter.py:41-83]()

1.  **Floor Dates**: Align timestamps to the start of the timeframe interval. [freqtrade/data/converter/converter.py:70]()
2.  **Type Conversion**: Ensure OHLCV values are floats to prevent TA-Lib failures. [freqtrade/data/converter/converter.py:75]()
3.  **Deduplication**: Group by date and aggregate to remove duplicate ticks. [freqtrade/data/converter/converter.py:111-113]()
4.  **Fill Missing**: Use `ohlcv_fill_up_missing_data` to interpolate gaps in the data. [freqtrade/data/converter/converter.py:126-174]()

### Missing Data Fill-up Logic

When gaps are detected in OHLCV data, Freqtrade fabricates "no action" candles:
*   **Open/High/Low/Close**: Set to the `close` price of the last available candle. [freqtrade/data/converter/converter.py:151-159]()
*   **Volume**: Set to `0`. [freqtrade/data/converter/converter.py:145]()

**Sources:** [freqtrade/data/converter/converter.py:41-174]()

---

## Orderflow Data Processing

Freqtrade can convert granular public trades into orderflow metrics (Volume Profile, Imbalances, Delta).

### Trade to Orderflow Conversion

The `populate_dataframe_with_trades` function maps trade data onto OHLCV candles:

1.  **Grouping**: Trades are grouped by their `candle_start` time. [freqtrade/data/converter/orderflow.py:113]()
2.  **Volume Profile**: Calculates volume at specific price levels (scales). [freqtrade/data/converter/orderflow.py:135]()
3.  **Delta Calculation**: Computes `ask_volume - bid_volume` per candle. [freqtrade/data/converter/orderflow.py:164-167]()
4.  **Imbalances**: Detects aggressive buying or selling where bid/ask volume ratios exceed a threshold. [freqtrade/data/converter/orderflow.py:141-146]()

**Sources:** [freqtrade/data/converter/orderflow.py:79-169]()

---

## Data Refresh Mechanisms

In Live/Dry-run modes, the bot must periodically refresh its data to get the latest candles.

### Refresh Logic (`refresh_data`)

The `refresh_data` utility in `history_utils.py` coordinates the download of new candles for a list of pairs. [freqtrade/data/history/history_utils.py:146-177]()

1.  **Load Cached**: Load existing data from disk to determine the `since` timestamp for the API call. [freqtrade/data/history/history_utils.py:180-194]()
2.  **Fetch**: Call `exchange.refresh_latest_ohlcv()`.
3.  **Append**: Merge new candles with existing data, removing overlaps.
4.  **Store**: Save the updated DataFrame back to disk using the configured `DataHandler`.

### Arrow Filtering

For `Feather` and `Parquet` formats, the `ArrowDataHandler` uses predicate pushdown to filter data by timerange during the read operation, significantly reducing I/O for large datasets. [freqtrade/data/history/datahandlers/arrowdatahandler.py:105-159]()

```python
# Internal filter building for Arrow
widen = timedelta(seconds=timeframe_to_seconds(timeframe))
date_field = dataset.field("date")
if timerange.startdt:
    exprs.append(date_field >= timerange.startdt - widen)
```

**Sources:** [freqtrade/data/history/datahandlers/arrowdatahandler.py:105-135](), [freqtrade/data/history/history_utils.py:146-177]()

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sql_cheatsheet.md](docs/sql_cheatsheet.md)
- [docs/trade-object.md](docs/trade-object.md)
- [freqtrade/commands/db_commands.py](freqtrade/commands/db_commands.py)
- [freqtrade/data/btanalysis/trade_parallelism.py](freqtrade/data/btanalysis/trade_parallelism.py)
- [freqtrade/persistence/__init__.py](freqtrade/persistence/__init__.py)
- [freqtrade/persistence/base.py](freqtrade/persistence/base.py)
- [freqtrade/persistence/custom_data.py](freqtrade/persistence/custom_data.py)
- [freqtrade/persistence/key_value_store.py](freqtrade/persistence/key_value_store.py)
- [freqtrade/persistence/migrations.py](freqtrade/persistence/migrations.py)
- [freqtrade/persistence/models.py](freqtrade/persistence/models.py)
- [freqtrade/persistence/pairlock.py](freqtrade/persistence/pairlock.py)
- [freqtrade/persistence/pairlock_middleware.py](freqtrade/persistence/pairlock_middleware.py)
- [freqtrade/persistence/trade_model.py](freqtrade/persistence/trade_model.py)
- [freqtrade/persistence/usedb_context.py](freqtrade/persistence/usedb_context.py)
- [freqtrade/util/ft_precise.py](freqtrade/util/ft_precise.py)
- [freqtrade/util/migrations/__init__.py](freqtrade/util/migrations/__init__.py)
- [freqtrade/util/migrations/funding_rate_mig.py](freqtrade/util/migrations/funding_rate_mig.py)
- [freqtrade/util/migrations/migrate_wallet_history.py](freqtrade/util/migrations/migrate_wallet_history.py)
- [freqtrade/util/periodic_cache.py](freqtrade/util/periodic_cache.py)
- [tests/conftest_trades.py](tests/conftest_trades.py)
- [tests/freqtradebot/test_worker.py](tests/freqtradebot/test_worker.py)
- [tests/persistence/test_db_context.py](tests/persistence/test_db_context.py)
- [tests/persistence/test_key_value_store.py](tests/persistence/test_key_value_store.py)
- [tests/persistence/test_migrations.py](tests/persistence/test_migrations.py)
- [tests/persistence/test_persistence.py](tests/persistence/test_persistence.py)
- [tests/persistence/test_trade_fromjson.py](tests/persistence/test_trade_fromjson.py)
- [tests/plugins/test_pairlocks.py](tests/plugins/test_pairlocks.py)

</details>



## Purpose and Scope

The Persistence Layer provides database abstraction and ORM models for storing trading state in Freqtrade. This includes the `Trade` and `Order` models that track all trading activity, `PairLock` models for risk management, `WalletHistory` for tracking balance evolution, and schema migration utilities. The layer uses SQLAlchemy 2.0 and supports both SQLite (default) and PostgreSQL databases.

This page covers database initialization, ORM models, session management, and schema migrations. For information about how the bot uses these models during trading operations, see [FreqtradeBot Core](2.1). For historical market data storage (OHLCV/trades), see [Data Provider and Market Data](2.4).

---

## Database Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        Bot["FreqtradeBot"]
        Backtest["Backtesting Engine"]
        RPC["RPC Handlers"]
    end
    
    subgraph "Session Management"
        ScopedSession["scoped_session<br/>Thread/Request-aware"]
        ContextVar["_request_id_ctx_var<br/>Context Variable"]
        GetID["get_request_or_thread_id()"]
    end
    
    subgraph "ORM Models"
        Trade["Trade<br/>ModelBase"]
        Order["Order<br/>ModelBase"]
        PairLock["PairLock<br/>ModelBase"]
        KeyValue["_KeyValueStoreModel"]
        CustomData["_CustomData"]
        WalletHist["WalletHistory"]
    end
    
    subgraph "Database Engine"
        Engine["SQLAlchemy Engine"]
        SQLite["SQLite with WAL<br/>sqlite:///tradesv3.sqlite"]
        Postgres["PostgreSQL<br/>postgresql://..."]
    end
    
    subgraph "Schema Management"
        ModelBase["ModelBase.metadata"]
        Migrations["check_migrate()"]
    end
    
    Bot --> ScopedSession
    Backtest --> Trade
    RPC --> ScopedSession
    
    ScopedSession --> GetID
    GetID --> ContextVar
    ScopedSession --> Trade
    Trade --> Order
    
    Trade --> Engine
    Order --> Engine
    PairLock --> Engine
    KeyValue --> Engine
    CustomData --> Engine
    WalletHist --> Engine
    
    Engine --> SQLite
    Engine --> Postgres
    
    ModelBase --> Migrations
    Migrations --> Engine
```

**Database Architecture**

The persistence layer is built on SQLAlchemy 2.0 ORM with a scoped session factory that provides thread-safe and async-context-aware database access. The system supports both SQLite (with WAL mode for concurrency) and PostgreSQL backends.

**Sources:** [freqtrade/persistence/models.py:1-117](), [freqtrade/persistence/base.py:1-8](), [freqtrade/persistence/trade_model.py:1-100]()

---

## Database Initialization

### init_db() Function

The `init_db()` function in `freqtrade/persistence/models.py` initializes the database connection and session factory [freqtrade/persistence/models.py:48-99]():

```python
def init_db(db_url: str) -> None
```

**Initialization Process:**

1.  **URL Validation**: Validates the database URL format and rejects invalid configurations like `sqlite:///` (must be `sqlite://` for in-memory) [freqtrade/persistence/models.py:58-62]().
2.  **Engine Creation**: Creates SQLAlchemy engine with appropriate connection parameters, such as `StaticPool` for in-memory SQLite [freqtrade/persistence/models.py:62-82]().
3.  **Session Factory Setup**: Configures scoped sessions with thread/request-aware scope for `Trade`, `Order`, `PairLock`, `_KeyValueStoreModel`, and `WalletHistory` [freqtrade/persistence/models.py:86-95]().
4.  **Schema Creation**: Creates all tables defined in `ModelBase.metadata` [freqtrade/persistence/models.py:98]().
5.  **Migration Check**: Runs `check_migrate()` to update schema if needed [freqtrade/persistence/models.py:99]().

**Configuration by Database Type:**

| Database Type | Configuration | Notes |
| :--- | :--- | :--- |
| `sqlite://` (in-memory) | `poolclass=StaticPool` | Used for testing and dry-runs [freqtrade/persistence/models.py:62-67]() |
| `sqlite:///path` | `connect_args={'check_same_thread': False}` | Enables multi-threading [freqtrade/persistence/models.py:69-74]() |
| PostgreSQL | Default pooling | Production-ready configuration [freqtrade/persistence/models.py:70-82]() |

**Sources:** [freqtrade/persistence/models.py:48-99](), [tests/persistence/test_migrations.py:25-52]()

### Session Scope Management

The system uses `scoped_session` with a custom `scopefunc` to provide isolation [freqtrade/persistence/models.py:33-42]():

```python
def get_request_or_thread_id() -> str | None:
    request_id = _request_id_ctx_var.get()
    if request_id is None:
        # when not in request context - use thread id
        request_id = str(threading.current_thread().ident)
    return request_id
```

This ensures that:
*   **FastAPI requests** get isolated sessions per request via context variables (`_request_id_ctx_var`) [freqtrade/persistence/models.py:30]().
*   **Background threads** (bot main loop) get isolated sessions per thread ID [freqtrade/persistence/models.py:40]().

**Sources:** [freqtrade/persistence/models.py:30-42](), [freqtrade/persistence/models.py:86-94]()

---

## ORM Models

### Model Hierarchy

```mermaid
classDiagram
    class ModelBase {
        +metadata
    }
    
    class LocalTrade {
        +id: int
        +pair: str
        +is_open: bool
        +amount: float
        +orders: list[Order]
        +open_rate: float
        +close_rate: float
        +leverage: float
        +is_short: bool
        +update_trade(order)
        +calc_profit()
    }
    
    class Trade {
        +session: SessionType
        +get_trades_proxy()
        +get_open_trades()
        +commit()
    }
    
    class Order {
        +id: int
        +ft_trade_id: int
        +order_id: str
        +ft_order_side: str
        +status: str
        +filled: float
        +price: float
        +ft_is_open: bool
        +safe_amount: float
        +safe_price: float
    }
    
    class PairLock {
        +id: int
        +pair: str
        +side: str
        +lock_time: datetime
        +lock_end_time: datetime
        +active: bool
    }

    class WalletHistory {
        +timestamp: datetime
        +currency: str
        +balance: float
        +total_quote: float
    }
    
    ModelBase <|-- Trade
    LocalTrade <|-- Trade
    ModelBase <|-- Order
    ModelBase <|-- PairLock
    ModelBase <|-- WalletHistory
    Trade "1" --> "*" Order : orders relationship
```

**ORM Model Hierarchy**

The models follow a hierarchy where `LocalTrade` provides the base trading logic (used for backtesting), `Trade` extends it with database persistence, and `Order` tracks individual exchange orders linked to trades.

**Sources:** [freqtrade/persistence/trade_model.py:65-191](), [freqtrade/persistence/trade_model.py:381-500](), [freqtrade/persistence/pairlock.py:11-43]()

---

## Trade Model

The `Trade` class extends `LocalTrade` and represents a database-persisted trade.

### Core Attributes

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `id` | `Mapped[int]` | Primary key [freqtrade/persistence/trade_model.py:85]() |
| `exchange` | `Mapped[str]` | Exchange name (e.g., "binance") |
| `pair` | `Mapped[str]` | Trading pair (e.g., "BTC/USDT") [freqtrade/persistence/trade_model.py:93]() |
| `is_open` | `Mapped[bool]` | Whether trade is currently open [freqtrade/persistence/trade_model.py:94]() |
| `open_rate` | `Mapped[float]` | Entry price [freqtrade/persistence/trade_model.py:96]() |
| `close_rate` | `Mapped[float]` | Exit price (nullable) |
| `stake_amount` | `Mapped[float]` | Initial stake in quote currency |
| `amount` | `Mapped[float]` | Position size in base currency [freqtrade/persistence/trade_model.py:95]() |
| `leverage` | `Mapped[float]` | Leverage multiplier (default 1.0) |
| `is_short` | `Mapped[bool]` | Short vs long position |
| `orders` | `relationship` | Related orders [freqtrade/persistence/trade_model.py:88]() |

**Sources:** [freqtrade/persistence/trade_model.py:85-118](), [docs/trade-object.md:14-61]()

### Trading Mode Support

The model supports multiple trading modes via the `TradingMode` enum [freqtrade/persistence/trade_model.py:38]():

*   **SPOT**: Standard trading with 1.0 leverage.
*   **MARGIN**: Leveraged trading with interest rates [tests/persistence/test_persistence.py:180-189]().
*   **FUTURES**: Leveraged trading with funding fees [tests/persistence/test_persistence.py:190-191]().

**Sources:** [freqtrade/persistence/trade_model.py:38](), [tests/persistence/test_persistence.py:23-44]()

---

## Order Model

The `Order` class represents individual exchange orders placed by the bot [freqtrade/persistence/trade_model.py:65-75]().

### Order Schema and Uniqueness

Orders are linked to trades via `ft_trade_id` [freqtrade/persistence/trade_model.py:86](). A unique constraint is enforced on `(ft_pair, order_id)` to prevent duplicate records [freqtrade/persistence/trade_model.py:83]().

### Safe Properties

Orders implement "safe" properties to provide fallback values when exchange data is missing [freqtrade/persistence/trade_model.py:130-166]():

*   `safe_amount`: Returns `amount` or `ft_amount` [freqtrade/persistence/trade_model.py:131-132]().
*   `safe_price`: Returns `average`, `price`, `stop_price`, or `ft_price` in order of availability [freqtrade/persistence/trade_model.py:140-141]().
*   `safe_filled`: Returns `filled` or `0.0` [freqtrade/persistence/trade_model.py:144-145]().
*   `safe_cost`: Returns `cost` or `0.0` [freqtrade/persistence/trade_model.py:148-149]().

**Sources:** [freqtrade/persistence/trade_model.py:65-188]()

---

## PairLocks

`PairLock` objects prevent the bot from entering new trades for specific pairs or globally for a defined duration [freqtrade/persistence/pairlock.py:11-14]().

### PairLocks Middleware

The `PairLocks` class abstracts database access for locks, supporting both live trading (DB) and backtesting (in-memory list) [freqtrade/persistence/pairlock_middleware.py:14-22]().

*   `lock_pair()`: Creates a new lock. It rounds the end time up to the next candle based on the timeframe [freqtrade/persistence/pairlock_middleware.py:35-76]().
*   `is_pair_locked()`: Checks if a specific pair is currently locked, considering both pair-specific and global locks [freqtrade/persistence/pairlock_middleware.py:179-190]().
*   `unlock_pair()`: Deactivates all active locks for a pair [freqtrade/persistence/pairlock_middleware.py:119-134]().

**Sources:** [freqtrade/persistence/pairlock.py:11-83](), [freqtrade/persistence/pairlock_middleware.py:14-190]()

---

## Wallet History and Migrations

### Wallet History Migration

The system includes a utility to backfill `WalletHistory` entries from existing trade data [freqtrade/util/migrations/migrate_wallet_history.py:18-32]().

1.  **Balance Distribution**: Calculates how balances were distributed over time using `balance_distribution_over_time` [freqtrade/util/migrations/migrate_wallet_history.py:54-62]().
2.  **OHLCV Refresh**: Fetches historical rates for all traded pairs to calculate quote value at each point in time [freqtrade/util/migrations/migrate_wallet_history.py:72-80]().
3.  **Entry Creation**: Generates `WalletHistory` records for the stake currency and all base currencies held during trades [freqtrade/util/migrations/migrate_wallet_history.py:148-172]().

**Sources:** [freqtrade/util/migrations/migrate_wallet_history.py:18-172](), [freqtrade/data/btanalysis/trade_parallelism.py:69-155]()

### Database Migrations

The `check_migrate()` function handles schema updates [freqtrade/persistence/migrations.py:379-437]().

*   **Detection**: Uses SQLAlchemy `inspect` to check for existing columns like `record_version` [freqtrade/persistence/migrations.py:3-17]().
*   **Table Migration**: If the schema is outdated, it renames old tables (e.g., `trades` to `trades_bak`), creates new tables, and copies data while applying transformations [freqtrade/persistence/migrations.py:104-167]().
*   **PostgreSQL Sequences**: Handles restarting sequences (auto-increments) for PostgreSQL backends [freqtrade/persistence/migrations.py:49-92]().

**Sources:** [freqtrade/persistence/migrations.py:1-167](), [tests/persistence/test_migrations.py:74-179]()

---

## SQL Utility and Direct Queries

While Freqtrade manages the database via ORM, manual inspection is possible using SQLite tools.

| Operation | SQL Query |
| :--- | :--- |
| **List Tables** | `.tables` [docs/sql_cheatsheet.md:44]() |
| **Get All Trades** | `SELECT * FROM trades;` [docs/sql_cheatsheet.md:56]() |
| **Delete Trade** | `DELETE FROM trades WHERE id = <id>;` [docs/sql_cheatsheet.md:115]() |
| **Delete Orders** | `DELETE FROM orders WHERE ft_trade_id = <id>;` [docs/sql_cheatsheet.md:116]() |

**Warning**: Writing to the database manually while the bot is running can lead to data corruption [docs/sql_cheatsheet.md:67-69]().

**Sources:** [docs/sql_cheatsheet.md:1-126]()

---

# Page: Order Execution and Pricing

# Order Execution and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.freqai](docker/Dockerfile.freqai)
- [docs/includes/pricing.md](docs/includes/pricing.md)
- [docs/leverage.md](docs/leverage.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/binance_leverage_tiers.json](freqtrade/exchange/binance_leverage_tiers.json)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/leverage/interest.py](freqtrade/leverage/interest.py)
- [freqtrade/leverage/liquidation_price.py](freqtrade/leverage/liquidation_price.py)
- [ft_client/requirements.txt](ft_client/requirements.txt)
- [requirements-freqai.txt](requirements-freqai.txt)
- [requirements-hyperopt.txt](requirements-hyperopt.txt)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/leverage/test_interest.py](tests/leverage/test_interest.py)
- [tests/leverage/test_update_liquidation_price.py](tests/leverage/test_update_liquidation_price.py)

</details>



## Overview

The Order Execution and Pricing system handles the complete lifecycle from trade signal to order placement on the exchange. This encompasses two primary responsibilities: **order execution** (creating, validating, and placing orders) and **pricing** (determining the exact price at which orders are placed). The system operates in two primary contexts: entry (opening trades) and exit (closing trades), each with independent configuration, validation, and confirmation logic.

This document covers the complete order execution flow, pricing determination mechanisms, order validation, confirmation callbacks, order state management, and leverage/liquidation calculations.

**Sources:** [freqtrade/freqtradebot.py:863-1048](), [freqtrade/freqtradebot.py:653-711](), [docs/includes/pricing.md:1-146]()

## System Architecture

**Diagram: Complete Order Execution and Pricing Flow**

```mermaid
graph TB
    subgraph "Signal Generation"
        Strategy["IStrategy"]
        GetEntrySignal["get_entry_signal()"]
        GetExitSignal["get_exit_signal()"]
    end
    
    subgraph "Order Execution Layer"
        CreateTrade["create_trade()"]
        ExecuteEntry["execute_entry()"]
        ExecuteTradeExit["execute_trade_exit()"]
        CheckDOM["_check_depth_of_market()"]
    end
    
    subgraph "Validation and Confirmation"
        ValidateStake["Validate stake amount"]
        ConfirmEntry["confirm_trade_entry()"]
        ConfirmExit["confirm_trade_exit()"]
        CustomStake["custom_stake_amount()"]
    end
    
    subgraph "Pricing System"
        GetRates["get_rates()"]
        EntryPricing["entry_pricing config"]
        ExitPricing["exit_pricing config"]
        FetchTicker["fetch_ticker()"]
        FetchOrderBook["fetch_l2_order_book()"]
    end
    
    subgraph "Order Placement"
        CreateOrder["create_order()"]
        CreateStoploss["create_stoploss()"]
        CCXT["CCXT API"]
    end
    
    subgraph "Order Tracking"
        OrderModel["Order ORM Model"]
        TradeModel["Trade ORM Model"]
        UpdateTradeState["update_trade_state()"]
    end
    
    Strategy --> GetEntrySignal
    Strategy --> GetExitSignal
    GetEntrySignal --> CreateTrade
    GetExitSignal --> ExecuteTradeExit
    
    CreateTrade --> CheckDOM
    CheckDOM --> FetchOrderBook
    CreateTrade --> ExecuteEntry
    
    ExecuteEntry --> CustomStake
    ExecuteEntry --> ValidateStake
    ExecuteEntry --> GetRates
    ExecuteEntry --> ConfirmEntry
    
    ExecuteTradeExit --> GetRates
    ExecuteTradeExit --> ConfirmExit
    
    GetRates --> EntryPricing
    GetRates --> ExitPricing
    EntryPricing --> FetchTicker
    EntryPricing --> FetchOrderBook
    ExitPricing --> FetchTicker
    ExitPricing --> FetchOrderBook
    
    ConfirmEntry --> CreateOrder
    ConfirmExit --> CreateOrder
    CreateOrder --> CCXT
    CreateOrder --> OrderModel
    OrderModel --> TradeModel
    
    CCXT --> UpdateTradeState
```

**Sources:** [freqtrade/freqtradebot.py:653-711](), [freqtrade/freqtradebot.py:863-1048](), [freqtrade/exchange/exchange.py:1815-1941]()

## Order Execution Flow

The order execution system coordinates multiple steps from trade signal to order placement, including validation, pricing, confirmation, and state tracking.

**Diagram: Entry Order Execution Sequence**

```mermaid
sequenceDiagram
    participant Strategy as IStrategy
    participant Bot as FreqtradeBot
    participant Wallets as Wallets
    participant Exchange as Exchange
    participant DB as Trade/Order Models
    
    Strategy->>Bot: get_entry_signal() returns (signal, tag)
    Bot->>Bot: create_trade(pair)
    
    alt Depth of Market Check Enabled
        Bot->>Exchange: fetch_l2_order_book(pair, 1000)
        Exchange-->>Bot: Orderbook data
        Bot->>Bot: _check_depth_of_market()
        alt DOM check fails
            Bot-->>Bot: Return False (no trade)
        end
    end
    
    Bot->>Wallets: get_trade_stake_amount(pair, max_open_trades)
    Wallets-->>Bot: stake_amount
    
    Bot->>Bot: execute_entry(pair, stake_amount, enter_tag, is_short)
    
    Bot->>Strategy: custom_stake_amount(pair, current_time, current_rate, ...)
    Strategy-->>Bot: Adjusted stake_amount (or None)
    
    Bot->>Exchange: get_min_pair_stake_amount(pair, rate, stoploss, leverage)
    Exchange-->>Bot: min_stake
    Bot->>Bot: Validate stake_amount >= min_stake
    
    Bot->>Exchange: get_rates(pair, refresh=True, is_short)
    Exchange-->>Bot: (entry_rate, exit_rate)
    
    Bot->>Strategy: confirm_trade_entry(pair, order_type, amount, rate, ...)
    Strategy-->>Bot: True/False/cancel_reason
    
    alt confirm_trade_entry returns False
        Bot-->>Bot: Skip trade entry
    end
    
    Bot->>Exchange: create_order(pair, ordertype, side, amount, rate, ...)
    Exchange->>Exchange: Validate order parameters
    Exchange-->>Bot: order dict with id
    
    Bot->>DB: Create Trade record
    Bot->>DB: Create Order record
    DB-->>Bot: Saved to database
    
    Bot->>Bot: Send RPC notification (RPCEntryMsg)
```

**Sources:** [freqtrade/freqtradebot.py:653-711](), [freqtrade/freqtradebot.py:863-1048]()

### Entry Order Execution: execute_entry()

The `execute_entry()` method in `FreqtradeBot` is the central entry point for creating new trades. It orchestrates the complete flow from stake calculation to order placement.

**Key Parameters:**
- `pair`: Trading pair (e.g., "ETH/BTC")
- `stake_amount`: Amount of stake currency to use
- `price`: Optional override price (used for position adjustments)
- `is_short`: Boolean indicating short position
- `ordertype`: Order type override (limit/market)
- `enter_tag`: Entry signal tag from strategy
- `trade`: Existing trade object (for position adjustments)
- `mode`: Execution mode: "initial" or "pos_adjust"

**Execution Steps:**

1. **Stake Amount Customization**: Calls `strategy.custom_stake_amount()` to allow strategy-level stake adjustments
2. **Leverage Calculation**: Determines leverage via `strategy.leverage()` callback
3. **Amount Calculation**: Converts stake to trading amount accounting for leverage
4. **Minimum Stake Validation**: Validates against `exchange.get_min_pair_stake_amount()`
5. **Maximum Stake Validation**: Validates against `exchange.get_max_pair_stake_amount()`
6. **Price Determination**: Calls `exchange.get_rates()` to get entry/exit prices
7. **Order Type Resolution**: Determines final order type from strategy configuration
8. **Entry Confirmation**: Calls `strategy.confirm_trade_entry()` for final approval
9. **Order Creation**: Creates order via `exchange.create_order()`
10. **Trade/Order Persistence**: Creates `Trade` and `Order` database records
11. **Stoploss Order**: Places initial stoploss order if configured
12. **RPC Notification**: Sends `RPCEntryMsg` notification

**Sources:** [freqtrade/freqtradebot.py:863-1048]()

### Exit Order Execution: execute_trade_exit()

The `execute_trade_exit()` method handles closing trades, with support for partial exits and various exit types.

**Key Parameters:**
- `trade`: The `Trade` object to exit
- `exit_rate`: Price at which to exit
- `exit_check`: `ExitCheckTuple` containing exit type and reason
- `sub_trade_amt`: Optional amount for partial exit (DCA)
- `exit_tag`: Custom exit tag

**Execution Steps:**

1. **Exit Amount Determination**: Calculates full or partial exit amount
2. **Remaining Amount Validation**: For partial exits, ensures remaining amount meets minimum
3. **Price Determination**: Uses provided `exit_rate` or calls `exchange.get_rates()`
4. **Exit Confirmation**: Calls `strategy.confirm_trade_exit()` for approval
5. **Custom Exit Price**: Calls `strategy.custom_exit_price()` for price adjustment
6. **Order Type Resolution**: Determines order type from strategy configuration
7. **Order Creation**: Creates exit order via `exchange.create_order()`
8. **Trade State Update**: Updates trade status and profit calculations
9. **Stoploss Cancellation**: Cancels existing stoploss orders
10. **RPC Notification**: Sends `RPCExitMsg` notification

**Sources:** [freqtrade/freqtradebot.py:1471-1649]()

## Pricing Configuration

The pricing system is controlled via two configuration dictionaries: `entry_pricing` and `exit_pricing`. These configurations determine how prices are retrieved and calculated before order placement.

### Entry Pricing Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `price_side` | str | `"same"` | Side of orderbook to use: `"bid"`, `"ask"`, `"same"`, `"other"` |
| `use_order_book` | bool | `False` | Whether to use orderbook or ticker data |
| `order_book_top` | int | `1` | Which orderbook level to use (1=top of book) |
| `price_last_balance` | float | `0.0` | Balance between side price and last price (0.0-1.0) |
| `check_depth_of_market.enabled` | bool | `False` | Enable depth of market validation |
| `check_depth_of_market.bids_to_ask_delta` | float | `1.0` | Minimum ratio of bid/ask depth to allow entry |

### Exit Pricing Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `price_side` | str | `"ask"` | Side of orderbook to use: `"bid"`, `"ask"`, `"same"`, `"other"` |
| `use_order_book` | bool | `False` | Whether to use orderbook or ticker data |
| `order_book_top` | int | `1` | Which orderbook level to use (1=top of book) |
| `price_last_balance` | float | `0.0` | Balance between side price and last price (0.0-1.0) |

**Sources:** [docs/includes/pricing.md:12-146]()

## Price Side Selection Logic

The `price_side` configuration determines which side of the orderbook spread is used for pricing. The system supports both absolute sides (`"bid"`, `"ask"`) and relative sides (`"same"`, `"other"`).

### Price Side Resolution Matrix

```mermaid
graph LR
    subgraph "Long Trade Entry (Buy Order)"
        LongEntry_Same["price_side='same'"] --> LongEntry_Bid["Uses BID side<br/>(no spread cross)"]
        LongEntry_Other["price_side='other'"] --> LongEntry_Ask["Uses ASK side<br/>(crosses spread)"]
    end
    
    subgraph "Long Trade Exit (Sell Order)"
        LongExit_Same["price_side='same'"] --> LongExit_Ask["Uses ASK side<br/>(no spread cross)"]
        LongExit_Other["price_side='other'"] --> LongExit_Bid["Uses BID side<br/>(crosses spread)"]
    end
    
    subgraph "Short Trade Entry (Sell Order)"
        ShortEntry_Same["price_side='same'"] --> ShortEntry_Ask2["Uses ASK side<br/>(no spread cross)"]
        ShortEntry_Other["price_side='other'"] --> ShortEntry_Bid2["Uses BID side<br/>(crosses spread)"]
    end
    
    subgraph "Short Trade Exit (Buy Order)"
        ShortExit_Same["price_side='same'"] --> ShortExit_Bid3["Uses BID side<br/>(no spread cross)"]
        ShortExit_Other["price_side='other'"] --> ShortExit_Ask3["Uses ASK side<br/>(crosses spread)"]
    end
```

**Sources:** [docs/includes/pricing.md:14-110](), [tests/exchange/test_exchange.py:56-105]()

## Pricing Modes

### Orderbook-Based Pricing
When `use_order_book=True`, the system fetches L2 orderbook data and selects a price from a specific depth level. The `order_book_top` parameter specifies which level to use (1-indexed).

**Sources:** [freqtrade/exchange/exchange.py:131-173](), [docs/includes/pricing.md:54-56]()

### Ticker-Based Pricing
When `use_order_book=False`, the system uses ticker data (bid/ask/last prices). The `price_last_balance` parameter controls weighting between the `side` price and `last` traded price:
- `price = side + (last - side) * price_last_balance`

**Sources:** [tests/exchange/test_exchange.py:56-83](), [docs/includes/pricing.md:57-63]()

## Leverage and Liquidation

Freqtrade supports futures trading with configurable leverage and margin modes.

### Leverage Calculation
Leverage is determined during trade entry via the strategy `leverage()` callback. For exchanges like Binance, leverage tiers are used to determine maintenance margin rates.

**Sources:** [freqtrade/exchange/binance.py:54-78](), [freqtrade/exchange/binance_leverage_tiers.json:1-156]()

### Liquidation Price Calculation
Liquidation prices are calculated to estimate the point where the exchange will forcefully close the position.

**Artificial Liquidation Price:**
To prevent reaching actual liquidation, Freqtrade calculates a safety net using `liquidation_buffer`:
`freqtrade_liquidation_price = liquidation_price ± (abs(open_rate - liquidation_price) * liquidation_buffer)`

**Sources:** [docs/leverage.md:107-123]()

## Order Validation

### Stake Amount Validation
Stake amounts are validated against exchange-defined limits (min notional, min amount).

```python
# FreqtradeBot.execute_entry()
min_stake_amount = self.exchange.get_min_pair_stake_amount(
    pair, entry_price, self.strategy.stoploss, leverage
)
```
**Sources:** [freqtrade/freqtradebot.py:920-945](), [freqtrade/exchange/exchange.py:2129-2208]()

### Precision Handling
Prices and amounts are rounded to exchange-specific precision before order placement using `price_to_precision` and `amount_to_precision`.

**Sources:** [freqtrade/exchange/exchange_utils.py:84-95]()

## Order State Management

### Order Tracking
Orders are tracked in the database using the `Order` model, which links to a `Trade`.

**States:** `open`, `closed`, `canceled`, `expired`.

**Sources:** [freqtrade/persistence/models.py:22]()

### Synchronization: update_trade_state()
The bot periodically synchronizes order status from the exchange.

```mermaid
sequenceDiagram
    participant Bot as FreqtradeBot
    participant Exchange as Exchange
    participant DB as Order Model
    
    Bot->>Exchange: fetch_order(order_id, pair)
    Exchange-->>Bot: CcxtOrder data
    Bot->>DB: Update status, filled, average price
    alt Order Filled
        Bot->>Bot: Calculate fees and profit
    end
```

**Sources:** [freqtrade/freqtradebot.py:1191-1378](), [freqtrade/exchange/exchange_types.py:73]()

### Order Timeouts
Open orders are managed by `manage_open_orders()`, which cancels orders exceeding the `unfilledtimeout` configuration.

**Sources:** [freqtrade/freqtradebot.py:1380-1469]()

## Exchange-Specific Pricing Adjustments

### Binance
Binance futures tickers lack bid/ask data in the primary ticker fetch; Freqtrade merges this data from `fetch_bids_asks()`.

**Sources:** [freqtrade/exchange/binance.py:105-118]()

### Kraken
Kraken rewards balances (".F" suffix) are consolidated during balance fetching to ensure accurate stake calculation.

**Sources:** [freqtrade/exchange/kraken.py:52-67]()

## Key Implementation Classes

| Class | File | Role |
|-------|------|------|
| `Exchange` | [freqtrade/exchange/exchange.py:121]() | Base abstraction for exchange interaction and pricing logic |
| `Binance` | [freqtrade/exchange/binance.py:30]() | Exchange-specific overrides for Binance (futures, leverage) |
| `Kraken` | [freqtrade/exchange/kraken.py:19]() | Exchange-specific overrides for Kraken (balances, darkpool) |
| `FreqtradeBot` | [freqtrade/freqtradebot.py:21]() | Orchestrates order lifecycle and state updates |

**Sources:** [freqtrade/exchange/exchange.py:121](), [freqtrade/exchange/binance.py:30](), [freqtrade/exchange/kraken.py:19]()

---

# Page: Testing and Optimization

# Testing and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced-hyperopt.md](docs/advanced-hyperopt.md)
- [docs/backtesting.md](docs/backtesting.md)
- [docs/bot-usage.md](docs/bot-usage.md)
- [docs/hyperopt.md](docs/hyperopt.md)
- [freqtrade/templates/FreqaiExampleHybridStrategy.py](freqtrade/templates/FreqaiExampleHybridStrategy.py)
- [freqtrade/templates/sample_hyperopt_loss.py](freqtrade/templates/sample_hyperopt_loss.py)
- [tests/optimize/__init__.py](tests/optimize/__init__.py)
- [tests/optimize/test_backtest_detail.py](tests/optimize/test_backtest_detail.py)
- [tests/optimize/test_backtesting.py](tests/optimize/test_backtesting.py)
- [tests/optimize/test_hyperopt.py](tests/optimize/test_hyperopt.py)
- [tests/optimize/test_optimize_reports.py](tests/optimize/test_optimize_reports.py)

</details>



This document covers the testing and optimization infrastructure that enables strategy validation and parameter tuning through historical simulation. The Testing and Optimization system consists of two primary components: the **Backtesting Engine** for simulating strategy performance against historical data, and the **Hyperopt System** for automated parameter optimization using Bayesian methods.

For detailed information about specific components:
- **[Backtesting System](#3.1)** — Detailed explanation of the engine, fill logic, performance metrics, and lookahead analysis.
- **[Hyperparameter Optimization](#3.2)** — Documentation on the Optuna-based hyperopt system, parameter spaces, and loss functions.

The optimization system is designed for data-driven strategy development, allowing rapid iteration through scientific parameter tuning and comprehensive performance analysis before risking capital in live trading.

---

## System Architecture

The testing and optimization infrastructure operates as two interconnected systems: a **Backtesting Engine** that simulates historical trading, and a **Hyperparameter Optimization** layer that systematically searches for optimal strategy parameters.

### Testing and Optimization Component Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Commands<br/>backtesting, hyperopt"]
        Config["Configuration<br/>JSON + CLI Args"]
    end
    
    subgraph "Backtesting Engine"
        BT["Backtesting<br/>freqtrade/optimize/backtesting.py"]
        BTInit["init: Load Strategy<br/>Initialize Exchange<br/>Load Data"]
        BTLoop["backtest(): Main Loop<br/>Process Candles<br/>Simulate Orders"]
        BTData["load_bt_data()<br/>Historical OHLCV"]
        BTSignals["_get_ohlcv_as_lists()<br/>Strategy Signals"]
        BTTrade["_enter_trade()<br/>_check_trade_exit()"]
        BTResults["Results DataFrame<br/>Trade Records"]
    end
    
    subgraph "Hyperopt System"
        HO["Hyperopt<br/>freqtrade/optimize/hyperopt.py"]
        HOInit["init: Define Spaces<br/>Load Backtesting"]
        Optuna["Optuna Engine<br/>Bayesian Optimization"]
        HOEpoch["generate_optimizer()<br/>Run Single Epoch"]
        HOLoss["Loss Calculation<br/>Objective Function"]
        HOResults["Epoch Results<br/>.fthypt Files"]
    end
    
    subgraph "Shared Components"
        Strategy["IStrategy Interface<br/>Strategy Logic"]
        DataProvider["DataProvider<br/>Historical Data"]
        Reports["optimize_reports<br/>Statistics & Charts"]
    end
    
    CLI --> Config
    Config --> BT
    Config --> HO
    
    BT --> BTInit
    BTInit --> BTData
    BTInit --> Strategy
    BTData --> DataProvider
    BTInit --> BTLoop
    BTLoop --> BTSignals
    BTSignals --> Strategy
    BTLoop --> BTTrade
    BTTrade --> BTResults
    BTResults --> Reports
    
    HO --> HOInit
    HOInit --> BT
    HOInit --> Optuna
    Optuna --> HOEpoch
    HOEpoch --> BTLoop
    BTResults --> HOLoss
    HOLoss --> Optuna
    HOLoss --> HOResults
    HOResults --> Reports
    
    style BT fill:#e1f5ff
    style HO fill:#ffe1f5
    style Optuna fill:#f5ffe1
```

**Sources:** [freqtrade/optimize/backtesting.py:100-108](), [tests/optimize/test_hyperopt.py:11-16]()

---

## Backtesting Engine

The `Backtesting` class provides a complete simulation environment for evaluating strategy performance against historical market data. It operates in dry-run mode with perfect order fills and configurable fees to model realistic trading conditions.

### Core Backtesting Classes and Methods

| Component | Location | Purpose |
|-----------|----------|---------|
| `Backtesting` | [freqtrade/optimize/backtesting.py:27]() | Main backtesting orchestrator |
| `start_backtesting` | [freqtrade/commands/optimize_commands.py:15]() | CLI entry point for backtesting |
| `generate_backtest_stats` | [freqtrade/optimize/optimize_reports/optimize_reports.py:23]() | Computes aggregate performance metrics |
| `LocalTrade` | [freqtrade/persistence/trade_model.py:28]() | In-memory trade model for simulation |

For details, see **[Backtesting System](#3.1)**.

**Sources:** [freqtrade/optimize/backtesting.py:27-108](), [tests/optimize/test_backtesting.py:15-28]()

### Backtesting Initialization and Data Flow

```mermaid
sequenceDiagram
    participant CLI as CLI Command
    participant BT as Backtesting
    participant Strategy as IStrategy
    participant Exchange as Exchange
    participant DP as DataProvider
    participant History as history.load_data
    
    CLI->>BT: __init__(config)
    BT->>Exchange: patch_exchange()
    BT->>DP: DataProvider(config, exchange)
    BT->>Strategy: StrategyResolver.load_strategy()
    
    CLI->>BT: load_data()
    BT->>History: load_data(pairs, timeframe, timerange)
    History-->>BT: Dict[pair, DataFrame]
    BT->>Strategy: advise_all_indicators(data)
    Strategy-->>BT: processed_data
    BT->>BT: backtest(processed_data)
```

The initialization process handles loading historical candle (OHLCV) data from `user_data/data/<exchange>` [docs/backtesting.md:19-21](). Users can specify a `timerange` to slice data [docs/backtesting.md:139-144]() and provide a `dry_run_wallet` to simulate initial capital [docs/backtesting.md:41-43]().

**Sources:** [tests/optimize/test_backtesting.py:96-108](), [docs/backtesting.md:19-43]()

---

## Hyperparameter Optimization

The Hyperopt system automates the search for optimal strategy parameters using Bayesian optimization via the `optuna` library [docs/hyperopt.md:4-7](). It systematically explores parameter combinations, running backtests for each candidate and guiding the search based on a loss function.

### Hyperopt Architecture

```mermaid
graph TB
    subgraph "Hyperopt Core"
        Hyperopt["Hyperopt<br/>freqtrade/optimize/hyperopt.py"]
        HAuto["HyperOptAuto<br/>hyperopt_auto.py"]
    end
    
    subgraph "Optimization Engine"
        Optuna["Optuna Sampler<br/>NSGAIIISampler"]
        Loss["IHyperOptLoss<br/>Objective Function"]
    end
    
    subgraph "Parameter Spaces"
        BuySpace["Buy Space"]
        SellSpace["Exit Space"]
        ROISpace["ROI Space"]
        StopSpace["Stoploss Space"]
    end
    
    Hyperopt --> Optuna
    Optuna --> BuySpace
    Optuna --> ROISpace
    Optuna --> Loss
    Loss --> Hyperopt
```

**Sources:** [freqtrade/optimize/hyperopt/hyperopt_auto.py:16](), [docs/hyperopt.md:4-7]()

### Parameter Space Definition

Hyperopt optimizes parameters defined in the strategy class using `IntParameter`, `DecimalParameter`, or `CategoricalParameter` [freqtrade/strategy/parameters.py:20](). These parameters are associated with specific "spaces" such as `buy`, `sell`, `roi`, or `stoploss` [docs/hyperopt.md:45-54]().

For details, see **[Hyperparameter Optimization](#3.2)**.

**Sources:** [freqtrade/strategy/interface.py:94-98](), [docs/hyperopt.md:45-76]()

### Loss Functions and Objective Metrics

Hyperopt guides the search by minimizing a loss function. Users can implement custom loss functions by inheriting from `IHyperOptLoss` and defining `hyperopt_loss_function` [docs/advanced-hyperopt.md:21-27]().

Built-in loss functions evaluate results based on metrics like:
- **Total Profit**: Sum of all trade profits [docs/advanced-hyperopt.md:53]().
- **Trade Duration**: Average time trades were open [docs/advanced-hyperopt.md:54]().
- **Sharpe/Sortino Ratios**: Risk-adjusted return metrics [docs/hyperopt.md:73]().

**Sources:** [docs/advanced-hyperopt.md:21-61](), [freqtrade/optimize/hyperopt/hyperopt_loss_interface.py:21]()

---

## Report Generation and Statistics

Both backtesting and hyperopt generate comprehensive performance reports. The `optimize_reports` module handles the calculation and display of these metrics.

| Report Type | Purpose | Key Metrics |
|-------------|---------|-------------|
| **Backtest Results** | Summary of strategy performance | Profit %, Win Rate, Drawdown, Duration [tests/optimize/test_optimize_reports.py:89-102]() |
| **Daily Stats** | Performance over time | Daily profit/loss, winning/losing streaks [tests/optimize/test_optimize_reports.py:24]() |
| **Strategy Comparison** | Benchmarking multiple strategies | Comparative profit and risk metrics [tests/optimize/test_optimize_reports.py:27]() |
| **Hyperopt Epochs** | Optimization progress | Best parameters found per trial [docs/hyperopt.md:82-85]() |

**Sources:** [tests/optimize/test_optimize_reports.py:22-42](), [docs/backtesting.md:35-37]()

---

# Page: Backtesting System

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced-backtesting.md](docs/advanced-backtesting.md)
- [docs/advanced-hyperopt.md](docs/advanced-hyperopt.md)
- [docs/backtesting.md](docs/backtesting.md)
- [docs/bot-usage.md](docs/bot-usage.md)
- [docs/hyperopt.md](docs/hyperopt.md)
- [freqtrade/commands/analyze_commands.py](freqtrade/commands/analyze_commands.py)
- [freqtrade/commands/pairlist_commands.py](freqtrade/commands/pairlist_commands.py)
- [freqtrade/commands/plot_commands.py](freqtrade/commands/plot_commands.py)
- [freqtrade/data/btanalysis/__init__.py](freqtrade/data/btanalysis/__init__.py)
- [freqtrade/data/btanalysis/bt_fileutils.py](freqtrade/data/btanalysis/bt_fileutils.py)
- [freqtrade/data/btanalysis/historic_precision.py](freqtrade/data/btanalysis/historic_precision.py)
- [freqtrade/data/entryexitanalysis.py](freqtrade/data/entryexitanalysis.py)
- [freqtrade/data/metrics.py](freqtrade/data/metrics.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/analysis/base_analysis.py](freqtrade/optimize/analysis/base_analysis.py)
- [freqtrade/optimize/analysis/lookahead.py](freqtrade/optimize/analysis/lookahead.py)
- [freqtrade/optimize/analysis/lookahead_helpers.py](freqtrade/optimize/analysis/lookahead_helpers.py)
- [freqtrade/optimize/analysis/recursive.py](freqtrade/optimize/analysis/recursive.py)
- [freqtrade/optimize/analysis/recursive_helpers.py](freqtrade/optimize/analysis/recursive_helpers.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/optimize/optimize_reports/__init__.py](freqtrade/optimize/optimize_reports/__init__.py)
- [freqtrade/optimize/optimize_reports/bt_output.py](freqtrade/optimize/optimize_reports/bt_output.py)
- [freqtrade/optimize/optimize_reports/bt_storage.py](freqtrade/optimize/optimize_reports/bt_storage.py)
- [freqtrade/optimize/optimize_reports/optimize_reports.py](freqtrade/optimize/optimize_reports/optimize_reports.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/templates/FreqaiExampleHybridStrategy.py](freqtrade/templates/FreqaiExampleHybridStrategy.py)
- [freqtrade/templates/sample_hyperopt_loss.py](freqtrade/templates/sample_hyperopt_loss.py)
- [tests/data/test_download_data.py](tests/data/test_download_data.py)
- [tests/data/test_entryexitanalysis.py](tests/data/test_entryexitanalysis.py)
- [tests/data/test_historic_precision.py](tests/data/test_historic_precision.py)
- [tests/data/test_metrics.py](tests/data/test_metrics.py)
- [tests/optimize/__init__.py](tests/optimize/__init__.py)
- [tests/optimize/test_backtest_detail.py](tests/optimize/test_backtest_detail.py)
- [tests/optimize/test_backtesting.py](tests/optimize/test_backtesting.py)
- [tests/optimize/test_backtesting_adjust_position.py](tests/optimize/test_backtesting_adjust_position.py)
- [tests/optimize/test_hyperopt.py](tests/optimize/test_hyperopt.py)
- [tests/optimize/test_lookahead_analysis.py](tests/optimize/test_lookahead_analysis.py)
- [tests/optimize/test_optimize_reports.py](tests/optimize/test_optimize_reports.py)
- [tests/optimize/test_recursive_analysis.py](tests/optimize/test_recursive_analysis.py)
- [tests/strategy/strats/hyperoptable_strategy.py](tests/strategy/strats/hyperoptable_strategy.py)
- [tests/strategy/strats/lookahead_bias/strategy_test_v3_with_lookahead_bias.py](tests/strategy/strats/lookahead_bias/strategy_test_v3_with_lookahead_bias.py)
- [tests/strategy/strats/strategy_test_v2.py](tests/strategy/strats/strategy_test_v2.py)
- [tests/strategy/strats/strategy_test_v3.py](tests/strategy/strats/strategy_test_v3.py)
- [tests/strategy/strats/strategy_test_v3_recursive_issue.py](tests/strategy/strats/strategy_test_v3_recursive_issue.py)

</details>



The Backtesting Engine is a core component of Freqtrade that simulates trading strategies against historical market data to evaluate their performance. This system allows developers to validate strategy logic, simulate order execution, and analyze performance metrics before deploying to live markets.

## Core Architecture

The backtesting system is built around the `Backtesting` class in [freqtrade/optimize/backtesting.py:123-201](), which orchestrates data loading, strategy signal generation, and the sequential simulation of trades.

### Initialization and Setup

**Backtesting Class Initialization Flow:**

```mermaid
graph TB
    subgraph "Initialization_Sequence"
        INIT["Backtesting.__init__(config)"] --> CONFIG["self.config = config"]
        CONFIG --> DRYRUN["self.config['dry_run'] = True"]
        DRYRUN --> EXCH["self.exchange = ExchangeResolver.load_exchange()"]
        EXCH --> DP["self.dataprovider = DataProvider(config, exchange)"]
        
        DP --> STRATLIST{"config.get('strategy_list')?"}
        STRATLIST -->|"Yes"| MULTI["Loop: StrategyResolver.load_strategy(strat)"]
        STRATLIST -->|"No"| SINGLE["StrategyResolver.load_strategy(config)"]
        
        MULTI --> APPEND["self.strategylist.append(strategy)"]
        SINGLE --> APPEND
        
        APPEND --> TIMEFRAME["self.timeframe = config.get('timeframe')"]
        TIMEFRAME --> METRICS["self.results = get_BacktestResultType_default()"]
    end
```

Sources: [freqtrade/optimize/backtesting.py:132-201]()

### Data Flow Architecture

**Backtesting Execution Sequence:**

```mermaid
sequenceDiagram
    participant CLI as "start_backtesting()"
    participant BT as "Backtesting"
    participant HIST as "history.load_data()"
    participant ST as "IStrategy"
    participant DP as "DataProvider"
    participant LT as "LocalTrade"
    participant ORD as "Order"
    participant REP as "optimize_reports"

    CLI->>BT: "Backtesting(config)"
    BT->>BT: "init_backtest()"
    
    CLI->>BT: "start()"
    BT->>HIST: "load_data()"
    HIST-->>BT: "dict[pair, DataFrame]"
    
    loop "For Each Strategy in strategylist"
        BT->>ST: "_set_strategy(strategy)"
        
        loop "For Each Pair"
            BT->>ST: "strategy.ft_advise_signals(pair_data)"
            ST-->>BT: "DataFrame with signals"
            BT->>DP: "_set_cached_df()"
        end
        
        BT->>BT: "backtest(processed)"
        
        loop "For Each Candle Row"
            alt "Entry Signal"
                BT->>BT: "_enter_trade()"
                BT->>LT: "LocalTrade.open()"
                BT->>ORD: "Order creation"
            end
            
            BT->>BT: "_check_adjust_trade_for_candle()"
            
            alt "Exit Condition Met"
                BT->>BT: "_get_exit_for_signal()"
                BT->>BT: "_get_close_rate()"
                BT->>BT: "_exit_trade()"
                BT->>LT: "LocalTrade.close()"
            end
        end
    end
    
    BT->>REP: "generate_backtest_stats()"
    BT->>REP: "store_backtest_results()"
    BT-->>CLI: "show_backtest_results()"
```

Sources: [freqtrade/optimize/backtesting.py:1262-1400](), [freqtrade/optimize/backtesting.py:459-514](), [freqtrade/optimize/optimize_reports/optimize_reports.py:125-142]()

## Trade Simulation Engine

The engine simulates a sequential sliding window over historical candles. For every candle, it checks for new entry signals and evaluates existing positions for exit conditions.

### Entry Logic Simulation

Trade entry simulation in `_enter_trade()` handles stake calculation and price validation:

- **Price Determination**: Default entry price is the signal candle's `open` price [freqtrade/optimize/backtesting.py:95](). If the strategy implements `custom_entry_price()`, the engine validates that the price is reachable within the candle's `high`/`low` range.
- **Stake Amount**: The engine respects `stake_amount` from configuration, including "unlimited" stake which uses a portion of the `starting_balance` [docs/backtesting.md:44-48]().
- **Validation**: Every entry is passed through `strategy.confirm_trade_entry()` before execution.

Sources: [freqtrade/optimize/backtesting.py:887-1051](), [docs/backtesting.md:44-48]()

### Exit Logic and Fill Simulation

The `_get_exit_for_signal()` method evaluates exit conditions in a specific priority order:

1.  **Liquidation**: For futures trading, checked first.
2.  **Stop Loss**: Includes standard, trailing, and custom stop losses.
3.  **ROI**: Based on the `minimal_roi` table [freqtrade/strategy/interface.py:72]().
4.  **Exit Signal**: Based on signals generated in `populate_exit_trend()`.
5.  **Custom Exit**: From the `custom_exit()` strategy callback.

**Price Fill Logic:**
- **Stop Loss Fills**: Simulated via `_get_close_rate_for_stoploss()` [freqtrade/optimize/backtesting.py:543-595](). It handles "worst-case" scenarios, especially on the trade's opening candle, to prevent lookahead bias.
- **ROI Fills**: Simulated via `_get_close_rate_for_roi()` [freqtrade/optimize/backtesting.py:597-667](), calculating the exact price where ROI was reached within the candle.

Sources: [freqtrade/optimize/backtesting.py:543-667](), [freqtrade/optimize/backtesting.py:1402-1549]()

## Analysis and Reporting

### Performance Metrics

Freqtrade generates comprehensive metrics to evaluate strategy robustness:
- **Profitability**: Total profit, average profit, and profit factor.
- **Risk**: Max drawdown (absolute and relative), Sharpe ratio, and Sortino ratio [freqtrade/optimize/optimize_reports/optimize_reports.py:67-89]().
- **Consistency**: Win/Loss/Draw ratios and streak analysis [freqtrade/optimize/optimize_reports/bt_output.py:41-48]().

Sources: [freqtrade/optimize/optimize_reports/optimize_reports.py:51-122](), [freqtrade/optimize/optimize_reports/bt_output.py:41-48]()

### Advanced Analysis Tools

#### Lookahead Analysis
Detects if a strategy is accidentally using future data to make current decisions. This is common when indicators are calculated on the entire dataset instead of a sliding window.
Sources: [freqtrade/optimize/analysis/lookahead.py]()

#### Recursive Analysis
Identifies if strategy indicators depend on their own previous values in a way that creates inconsistency between backtesting and live trading (e.g., indicators requiring 1000 candles of history but backtesting only providing 100).
Sources: [freqtrade/optimize/analysis/recursive.py]()

### Caching System

To speed up optimization, the engine uses a caching mechanism based on strategy source code and configuration.

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `get_strategy_run_id` | [freqtrade/optimize/backtest_caching.py:43]() | Generates a unique hash of the strategy source and settings. |
| `store_backtest_results` | [freqtrade/optimize/optimize_reports/optimize_reports.py:62-63]() | Saves results to `user_data/backtest_results`. |

Sources: [freqtrade/optimize/backtest_caching.py:43](), [freqtrade/optimize/backtesting.py:55]()

## Realistic Fill Simulation Assumptions

The backtesting engine operates with the following technical constraints:
- **Liquidity**: Assumes infinite liquidity at the candle prices (no order book depth simulation).
- **Slippage**: Does not simulate market slippage by default.
- **Fees**: Applies fees at every entry and exit based on exchange defaults or `--fee` argument [docs/backtesting.md:120-130]().
- **Timing**: Signals are processed at the *close* of a candle, and trades are simulated to open at the *next* candle's open price [freqtrade/optimize/backtesting.py:95]().

Sources: [docs/backtesting.md:25-26](), [docs/backtesting.md:120-133]()

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced-hyperopt.md](docs/advanced-hyperopt.md)
- [docs/backtesting.md](docs/backtesting.md)
- [docs/bot-usage.md](docs/bot-usage.md)
- [docs/hyperopt.md](docs/hyperopt.md)
- [freqtrade/commands/hyperopt_commands.py](freqtrade/commands/hyperopt_commands.py)
- [freqtrade/mixins/__init__.py](freqtrade/mixins/__init__.py)
- [freqtrade/optimize/backtest_caching.py](freqtrade/optimize/backtest_caching.py)
- [freqtrade/optimize/hyperopt/hyperopt.py](freqtrade/optimize/hyperopt/hyperopt.py)
- [freqtrade/optimize/hyperopt/hyperopt_auto.py](freqtrade/optimize/hyperopt/hyperopt_auto.py)
- [freqtrade/optimize/hyperopt/hyperopt_interface.py](freqtrade/optimize/hyperopt/hyperopt_interface.py)
- [freqtrade/optimize/hyperopt/hyperopt_optimizer.py](freqtrade/optimize/hyperopt/hyperopt_optimizer.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_calmar.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_calmar.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_max_drawdown.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_max_drawdown.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_max_drawdown_relative.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_max_drawdown_relative.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_multi_metric.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_multi_metric.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_profit_drawdown.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_profit_drawdown.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_sharpe.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_sharpe.py)
- [freqtrade/optimize/hyperopt_loss/hyperopt_loss_sortino.py](freqtrade/optimize/hyperopt_loss/hyperopt_loss_sortino.py)
- [freqtrade/optimize/hyperopt_tools.py](freqtrade/optimize/hyperopt_tools.py)
- [freqtrade/optimize/space/__init__.py](freqtrade/optimize/space/__init__.py)
- [freqtrade/optimize/space/decimalspace.py](freqtrade/optimize/space/decimalspace.py)
- [freqtrade/optimize/space/optunaspaces.py](freqtrade/optimize/space/optunaspaces.py)
- [freqtrade/rpc/api_server/__init__.py](freqtrade/rpc/api_server/__init__.py)
- [freqtrade/strategy/parameters.py](freqtrade/strategy/parameters.py)
- [freqtrade/templates/FreqaiExampleHybridStrategy.py](freqtrade/templates/FreqaiExampleHybridStrategy.py)
- [freqtrade/templates/sample_hyperopt_loss.py](freqtrade/templates/sample_hyperopt_loss.py)
- [tests/optimize/__init__.py](tests/optimize/__init__.py)
- [tests/optimize/test_backtest_detail.py](tests/optimize/test_backtest_detail.py)
- [tests/optimize/test_backtesting.py](tests/optimize/test_backtesting.py)
- [tests/optimize/test_hyperopt.py](tests/optimize/test_hyperopt.py)
- [tests/optimize/test_hyperopt_tools.py](tests/optimize/test_hyperopt_tools.py)
- [tests/optimize/test_optimize_reports.py](tests/optimize/test_optimize_reports.py)
- [tests/strategy/test_strategy_parameters.py](tests/strategy/test_strategy_parameters.py)

</details>



## Purpose and Scope

This document describes the Hyperparameter Optimization (Hyperopt) system in Freqtrade, which enables automated discovery of optimal strategy parameters through intelligent search algorithms. Hyperopt runs the backtesting engine repeatedly with different parameter combinations, using machine learning techniques from the Optuna library to efficiently explore the parameter space and maximize a configurable objective function.

For information about running backtests without optimization, see [Backtesting System](#3.1). For machine learning-based strategy features, see [FreqAI Machine Learning System](#5.1).

---

## System Overview

The Hyperopt system wraps the Backtesting engine in an optimization loop that systematically searches for optimal strategy parameters. Unlike manual parameter tuning, Hyperopt uses intelligent sampling algorithms (primarily Optuna's `NSGAIIISampler`) to converge on high-performing parameter combinations efficiently.

### Natural Language to Code Entity Space: System Architecture

```mermaid
graph TB
    subgraph "User Interface & Config"
        CLI["freqtrade hyperopt command<br/>(freqtrade/commands/optimize_commands.py)"]
        Config["Configuration Object<br/>(freqtrade/constants.py: Config)"]
    end
    
    subgraph "Hyperopt Core Orchestration"
        Hyperopt["Hyperopt Class<br/>(freqtrade/optimize/hyperopt/hyperopt.py)"]
        HyperOptimizer["HyperOptimizer Engine<br/>(freqtrade/optimize/hyperopt/hyperopt_optimizer.py)"]
        HyperOptAuto["HyperOptAuto Parameter Handler<br/>(freqtrade/optimize/hyperopt/hyperopt_auto.py)"]
    end
    
    subgraph "Optimization Engine (Optuna)"
        OptunaStudy["optuna.study.Study"]
        Sampler["optuna.samplers.NSGAIIISampler"]
        Trial["optuna.trial.Trial"]
    end
    
    subgraph "Evaluation System"
        Backtesting["Backtesting Engine<br/>(freqtrade/optimize/backtesting.py)"]
        LossFunc["IHyperOptLoss Interface<br/>(freqtrade/optimize/hyperopt_loss/hyperopt_loss_interface.py)"]
    end
    
    subgraph "Persistence"
        ResultsFile["Result File (.fthypt)<br/>(user_data/hyperopt_results/)"]
        ParamExport["JSON Parameter Export<br/>(HyperoptTools.export_params)"]
    end
    
    CLI --> Hyperopt
    Config --> Hyperopt
    
    Hyperopt --> HyperOptimizer
    HyperOptimizer --> OptunaStudy
    OptunaStudy --> Sampler
    
    Sampler --> Trial
    Trial --> HyperOptimizer
    
    HyperOptimizer --> Backtesting
    Backtesting --> LossFunc
    LossFunc --> HyperOptimizer
    
    HyperOptimizer --> ResultsFile
    HyperOptimizer --> ParamExport
```

**Sources:** [freqtrade/optimize/hyperopt/hyperopt.py:34-78](), [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:67-109](), [docs/hyperopt.md:1-9]()

---

## Architecture Components

### Main Classes and Their Responsibilities

| Class | File | Primary Responsibility |
|-------|------|----------------------|
| `Hyperopt` | [freqtrade/optimize/hyperopt/hyperopt.py:34-41]() | Main coordinator; manages optimization lifecycle, parallel execution, and result storage. |
| `HyperOptimizer` | [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:67-72]() | Core optimization logic; interfaces with Optuna, manages parameter spaces, and executes backtests. |
| `HyperOptAuto` | [freqtrade/optimize/hyperopt/hyperopt_auto.py:1-20]() | Automatically generates search spaces for standard strategy parameters like ROI, stoploss, and trailing stops. |
| `IHyperOptLoss` | [freqtrade/optimize/hyperopt_loss/hyperopt_loss_interface.py:1-20]() | Interface for objective functions that calculate the "loss" (score) of a backtest result. |
| `HyperoptTools` | [freqtrade/optimize/hyperopt_tools.py:45-46]() | Utility functions for loading/saving results and exporting parameters to JSON files. |

### Parameter Space Definition

Freqtrade uses specialized parameter classes defined in the strategy to mark variables for optimization.

```mermaid
graph LR
    subgraph "freqtrade/strategy/parameters.py"
        IntParam["IntParameter"]
        DecParam["DecimalParameter"]
        CatParam["CategoricalParameter"]
        BoolParam["BooleanParameter"]
    end
    
    subgraph "Optuna Space Mapping"
        IntDist["ft_IntDistribution"]
        FloatDist["ft_FloatDistribution"]
        CatDist["ft_CategoricalDistribution"]
    end
    
    IntParam --> IntDist
    DecParam --> FloatDist
    CatParam --> CatDist
    BoolParam --> CatDist
```

**Sources:** [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:37-43](), [freqtrade/strategy/parameters.py:1-50](), [docs/hyperopt.md:87-115]()

---

## Optimization Workflow

### Execution Flow

1.  **Startup**: The system loads historical data into memory [freqtrade/optimize/hyperopt/hyperopt.py:58-60]().
2.  **Space Discovery**: `HyperOptimizer.init_spaces()` inspects the strategy for `IntParameter`, `DecimalParameter`, etc. [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:129-130]().
3.  **Parallelization**: Using `joblib.Parallel`, the bot spawns multiple worker processes to run backtests concurrently [freqtrade/optimize/hyperopt/hyperopt.py:136-139]().
4.  **Sampling**: Optuna's `NSGAIIISampler` (default) suggests a new set of parameters [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:55-62]().
5.  **Backtesting**: The `Backtesting` engine runs with the suggested parameters [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:82-83]().
6.  **Loss Evaluation**: The `hyperopt_loss_function` evaluates the performance metrics (profit, drawdown, etc.) [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:93-96]().
7.  **Result Persistence**: Each epoch is appended to a `.fthypt` result file [freqtrade/optimize/hyperopt/hyperopt.py:95-110]().

### Natural Language to Code Entity Space: Data Flow

```mermaid
sequenceDiagram
    participant CLI as CLI (optimize_commands.py)
    participant H as Hyperopt (hyperopt.py)
    participant HO as HyperOptimizer (hyperopt_optimizer.py)
    participant Opt as Optuna (NSGAIIISampler)
    participant BT as Backtesting (backtesting.py)
    participant Loss as Loss Function (IHyperOptLoss)

    CLI->>H: start_hyperopt()
    H->>HO: prepare_hyperopt()
    HO->>HO: init_spaces()
    
    loop for epoch in epochs
        H->>Opt: ask()
        Opt-->>H: trial (parameters)
        H->>HO: generate_optimizer_wrapped(trial)
        HO->>BT: backtest(strategy_with_params)
        BT-->>HO: backtest_results
        HO->>Loss: hyperopt_loss_function(backtest_results)
        Loss-->>HO: loss_value
        HO-->>H: epoch_results
        H->>Opt: tell(trial, loss_value)
        H->>H: _save_result(epoch_results)
    end
```

**Sources:** [freqtrade/optimize/hyperopt/hyperopt.py:136-140](), [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:128-142](), [docs/hyperopt.md:76-86]()

---

## Loss Functions and Objective Evaluation

The objective of Hyperopt is to minimize the value returned by the loss function. Freqtrade provides several built-in implementations:

| Loss Function Class | Description |
|---------------------|-------------|
| `SharpeHyperOptLoss` | Uses the Sharpe Ratio to balance returns against volatility. |
| `SortinoHyperOptLoss` | Focuses on downside risk using the Sortino Ratio. |
| `CalmarHyperOptLoss` | Balances annual return against maximum drawdown. |
| `MaxDrawDownHyperOptLoss` | Strictly minimizes the absolute maximum drawdown. |
| `OnlyProfitHyperOptLoss` | Simplistic approach focusing only on maximizing profit. |

**Sources:** [freqtrade/optimize/hyperopt/hyperopt_optimizer.py:93-96](), [docs/advanced-hyperopt.md:7-61]()

---

## Epoch Management and Analysis

### Result Storage
Hyperopt results are stored in `user_data/hyperopt_results/` with the `.fthypt` extension. This file is a line-delimited JSON format, allowing for efficient appending and recovery if the process is interrupted [freqtrade/optimize/hyperopt/hyperopt.py:95-110]().

### Result Analysis Commands
Freqtrade provides tools to inspect previous runs:
- `hyperopt-list`: Lists epochs filtered by profit, trade count, or objective value [freqtrade/commands/hyperopt_commands.py:12-49]().
- `hyperopt-show`: Displays detailed metrics and the specific parameter values for a single epoch [freqtrade/commands/hyperopt_commands.py:59-113]().

### Parameter Export
When a best epoch is identified, parameters can be exported to a JSON file matching the strategy name. These parameters are then automatically loaded by the strategy during live trading or backtesting if the `load=True` flag is set on the parameters [freqtrade/optimize/hyperopt_tools.py:64-85]().

**Sources:** [freqtrade/optimize/hyperopt_tools.py:147-179](), [freqtrade/commands/hyperopt_commands.py:12-113](), [docs/hyperopt.md:586-600]()

---

## HyperOptAuto

`HyperOptAuto` is a specialized component that handles the "standard" spaces that most strategies need to optimize but shouldn't require manual boilerplate code:
- **ROI Table**: Optimizes the steps and percentages of the `minimal_roi` table [freqtrade/optimize/hyperopt/hyperopt_auto.py:104]().
- **Stoploss**: Optimizes the static `stoploss` value [freqtrade/optimize/hyperopt/hyperopt_auto.py:104]().
- **Trailing Stop**: Optimizes `trailing_stop`, `trailing_stop_positive`, and `trailing_stop_positive_offset` [freqtrade/optimize/hyperopt/hyperopt_auto.py:104]().

This is invoked when the user passes `--spaces roi stoploss trailing` to the CLI.

**Sources:** [freqtrade/optimize/hyperopt/hyperopt_auto.py:1-20](), [docs/hyperopt.md:68-75]()

---

# Page: User Interfaces and Control

# User Interfaces and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/webhook-config.md](docs/webhook-config.md)
- [freqtrade/enums/rpcmessagetype.py](freqtrade/enums/rpcmessagetype.py)
- [freqtrade/rpc/api_server/api_schemas.py](freqtrade/rpc/api_server/api_schemas.py)
- [freqtrade/rpc/api_server/api_v1.py](freqtrade/rpc/api_server/api_v1.py)
- [freqtrade/rpc/api_server/web_ui.py](freqtrade/rpc/api_server/web_ui.py)
- [freqtrade/rpc/discord.py](freqtrade/rpc/discord.py)
- [freqtrade/rpc/rpc.py](freqtrade/rpc/rpc.py)
- [freqtrade/rpc/rpc_manager.py](freqtrade/rpc/rpc_manager.py)
- [freqtrade/rpc/telegram.py](freqtrade/rpc/telegram.py)
- [freqtrade/rpc/webhook.py](freqtrade/rpc/webhook.py)
- [tests/rpc/test_rpc.py](tests/rpc/test_rpc.py)
- [tests/rpc/test_rpc_apiserver.py](tests/rpc/test_rpc_apiserver.py)
- [tests/rpc/test_rpc_manager.py](tests/rpc/test_rpc_manager.py)
- [tests/rpc/test_rpc_telegram.py](tests/rpc/test_rpc_telegram.py)
- [tests/rpc/test_rpc_webhook.py](tests/rpc/test_rpc_webhook.py)

</details>



Freqtrade provides multiple interfaces for users to interact with, control, and monitor the trading bot. These interfaces serve different use cases: command-line operations, real-time notifications, programmatic API access, and web-based management.

This page provides an overview of the interface architecture and how the different components work together. For detailed implementation specifics:
- [Command Line Interface](#4.1) - CLI arguments, commands, and utility functions
- [RPC System Architecture](#4.2) - Core RPC abstraction and handler patterns  
- [Telegram Bot Interface](#4.3) - Telegram integration, commands, and authorization
- [REST API and WebSocket](#4.4) - HTTP endpoints, WebSocket streaming, and FreqUI integration

## Interface Categories

Freqtrade exposes four primary interface types:

| Interface | Entry Point | Primary Use Case | User Type |
|-----------|-------------|------------------|-----------|
| **Command Line Interface** | `freqtrade` command via [freqtrade/__main__.py:1-13]() | Bot startup, backtesting, data management, configuration | Developers, advanced users |
| **Telegram Bot** | [freqtrade/rpc/telegram.py:143]() class | Real-time notifications and interactive control | All users |
| **REST API** | [freqtrade/rpc/api_server/api_v1.py:80-80]() routers | Programmatic bot control and data access | Developers, integrations |
| **WebSocket** | `/api/v1/message/ws` endpoint | Real-time streaming updates | FreqUI, custom clients |

**Sources:** [freqtrade/__main__.py:1-13](), [freqtrade/rpc/telegram.py:143](), [freqtrade/rpc/api_server/api_v1.py:78-80]()

## Overall Interface Architecture

This diagram shows how user-facing interfaces connect to the core bot system:

```mermaid
graph TB
    subgraph "User_Entry_Points"
        CLI["freqtrade CLI"]
        TelegramApp["Telegram Bot API"]
        HTTPClient["HTTP Clients"]
        WSClient["WebSocket Clients"]
        FreqUI["FreqUI"]
    end
    
    subgraph "Interface_Layer"
        Arguments["Arguments class"]
        start_trading["start_trading()"]
        start_webserver["start_webserver()"]
        Telegram["Telegram(RPCHandler)<br/>telegram.py:143"]
        ApiServer["ApiServer<br/>api_server.py"]
        router["router APIRouter<br/>api_v1.py:80"]
        router_public["router_public APIRouter<br/>api_v1.py:78"]
    end
    
    subgraph "RPC_Core"
        RPCHandler["RPCHandler abstract<br/>rpc.py:87-110"]
        RPC["RPC class<br/>rpc.py:112-134"]
        RPCManager["RPCManager<br/>rpc_manager.py:17"]
    end
    
    subgraph "Core_Bot_Layer"
        FreqtradeBot["FreqtradeBot<br/>freqtradebot.py"]
        Trade["Trade model<br/>persistence/models.py"]
        Config["Config dict"]
    end
    
    CLI --> Arguments
    Arguments --> start_trading
    Arguments --> start_webserver
    start_trading --> FreqtradeBot
    start_webserver --> ApiServer
    
    TelegramApp --> Telegram
    HTTPClient --> router
    WSClient --> router
    FreqUI --> router
    FreqUI --> router_public
    
    Telegram --> RPCHandler
    ApiServer --> RPCHandler
    RPCHandler --> RPC
    router --> RPC
    
    RPCManager --> Telegram
    RPCManager --> ApiServer
    
    RPC --> FreqtradeBot
    RPC --> Trade
    RPC --> Config
```

**Sources:** [freqtrade/rpc/telegram.py:143](), [freqtrade/rpc/api_server/api_v1.py:78-80](), [freqtrade/rpc/rpc.py:87-134](), [freqtrade/rpc/rpc_manager.py:17-56]()

## Interface Communication Patterns

The following diagram illustrates how different interfaces interact with the bot during a typical operation:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface Layer<br/>(CLI/Telegram/API)"
    participant RPC as "RPC Layer<br/>freqtrade/rpc/rpc.py"
    participant Bot as "FreqtradeBot<br/>freqtrade/freqtradebot.py"
    participant DB as "Database<br/>Trade/Order"
    
    User->>Interface: Command/Request
    Interface->>RPC: RPC Method Call<br/>(e.g., _rpc_trade_status)
    RPC->>Bot: Bot Method Access
    Bot->>DB: Query/Update Trade
    DB-->>Bot: Trade Data
    Bot-->>RPC: Operation Result
    RPC-->>Interface: Formatted Response
    Interface-->>User: Display Result
    
    Note over Bot,DB: For live trading:<br/>Bot also interacts<br/>with Exchange
```

**Sources:** [freqtrade/rpc/rpc.py:112-134](), [freqtrade/rpc/telegram.py:143](), [freqtrade/rpc/api_server/api_v1.py]()

## Command Line Interface Overview

The CLI entry point is `freqtrade/__main__.py` which invokes `main()` [freqtrade/__main__.py:1-13](). The CLI routes commands to specific logic handlers for trading, data management, and optimization.

| Command Category | Commands | Purpose |
|------------------|----------|---------|
| **Trading** | `trade`, `webserver` | Start bot trading or API server |
| **Data Management** | `download-data`, `convert-data` | Handle historical OHLCV data |
| **Analysis** | `backtesting`, `hyperopt` | Strategy validation and optimization |
| **Deployment** | `create-userdir`, `new-strategy` | Scaffolding and environment setup |

**Sources:** [freqtrade/__main__.py:1-13]()

## RPC-Based Interfaces Overview

The RPC system provides a unified abstraction for remote control interfaces. All remote interfaces implement the `RPCHandler` abstract base class [freqtrade/rpc/rpc.py:87-110]():

```python
class RPCHandler:
    def __init__(self, rpc: "RPC", config: Config) -> None
    @abstractmethod
    def cleanup(self) -> None
    @abstractmethod
    def send_msg(self, msg: RPCSendMsg) -> None
```

The `RPCManager` [freqtrade/rpc/rpc_manager.py:17]() orchestrates these handlers, initializing enabled modules such as Telegram, Discord, Webhooks, and the API Server [freqtrade/rpc/rpc_manager.py:22-56]().

| Interface | Handler Implementation | Communication Protocol |
|-----------|------------------------|------------------------|
| **Telegram** | `Telegram(RPCHandler)` [telegram.py:143]() | python-telegram-bot library |
| **Webhook** | `Webhook(RPCHandler)` [webhook.py:22]() | Outbound HTTP POST |
| **REST API** | `ApiServer` [api_server.py]() | FastAPI/Uvicorn HTTP server |

The `RPC` class [freqtrade/rpc/rpc.py:112-134]() provides core methods utilized by these handlers:
- `_rpc_trade_status()`: Query current trade states [freqtrade/rpc/rpc.py:143-144]().
- `_rpc_show_config()`: Return sanitized configuration [freqtrade/rpc/rpc.py:136-187]().

**Sources:** [freqtrade/rpc/rpc.py:87-134](), [freqtrade/rpc/rpc_manager.py:17-56](), [freqtrade/rpc/telegram.py:143](), [freqtrade/rpc/webhook.py:22]()

## Telegram Interface Overview

The Telegram bot [freqtrade/rpc/telegram.py:143]() provides real-time notifications and interactive commands for bot control. Key features:

- **Authorization**: Security via `chat_id`, `topic_id`, and `authorized_users` check in the `@authorized_only` decorator [freqtrade/rpc/telegram.py:93-140]().
- **Commands**: Extensive list including `/status`, `/profit`, `/balance`, `/start`, `/stop` [freqtrade/rpc/telegram.py:172-206]().
- **Notifications**: Automatic alerts for trade entries, fills, and exits [freqtrade/rpc/telegram.py:44-44]().
- **Custom Keyboards**: Configurable command shortcuts initialized in `_init_keyboard()` [freqtrade/rpc/telegram.py:167-176]().

See [Telegram Bot Interface](#4.3) for detailed command reference and configuration.

**Sources:** [freqtrade/rpc/telegram.py:93-140](), [freqtrade/rpc/telegram.py:143](), [freqtrade/rpc/telegram.py:167-206]()

## REST API and WebSocket Overview

The REST API [freqtrade/rpc/api_server/api_v1.py:80]() provides HTTP endpoints for programmatic bot control, currently at version 2.50 [freqtrade/rpc/api_server/api_v1.py:75]():

| Endpoint Category | Examples | Purpose |
|-------------------|----------|---------|
| **Info** | `/ping`, `/version`, `/show_config` | Query current bot state and info |
| **Trading** | `/balance`, `/status`, `/forceenter` | Execute and monitor trading operations |
| **Candle Data** | `/plot_config`, `/markets` | Retrieve data for visualization |

The WebSocket endpoint `/api/v1/message/ws` streams real-time updates for trade events and market data.

See [REST API and WebSocket](#4.4) for endpoint reference and authentication details.

**Sources:** [freqtrade/rpc/api_server/api_v1.py:75-194](), [freqtrade/rpc/api_server/api_schemas.py:18-262]()

## Webhook Interface Overview

The Webhook interface allows Freqtrade to send outbound notifications to external services like IFTTT or Discord [freqtrade/rpc/webhook.py:22]().

- **Formats**: Supports `form`, `json`, and `raw` payloads [freqtrade/rpc/webhook.py:128-140]().
- **Retries**: Configurable retry logic with delays [freqtrade/rpc/webhook.py:119-125]().
- **Templating**: Uses `recursive_format` to inject trade data into custom message structures [freqtrade/rpc/webhook.py:83-95]().

**Sources:** [freqtrade/rpc/webhook.py:22](), [freqtrade/rpc/webhook.py:83-140](), [docs/webhook-config.md:9-49]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_examples/config_binance.example.json](config_examples/config_binance.example.json)
- [config_examples/config_freqai.example.json](config_examples/config_freqai.example.json)
- [config_examples/config_full.example.json](config_examples/config_full.example.json)
- [config_examples/config_kraken.example.json](config_examples/config_kraken.example.json)
- [docs/advanced-hyperopt.md](docs/advanced-hyperopt.md)
- [docs/backtesting.md](docs/backtesting.md)
- [docs/bot-usage.md](docs/bot-usage.md)
- [docs/commands/backtesting-analysis.md](docs/commands/backtesting-analysis.md)
- [docs/commands/backtesting-show.md](docs/commands/backtesting-show.md)
- [docs/commands/backtesting.md](docs/commands/backtesting.md)
- [docs/commands/download-data.md](docs/commands/download-data.md)
- [docs/commands/edge.md](docs/commands/edge.md)
- [docs/commands/hyperopt.md](docs/commands/hyperopt.md)
- [docs/commands/lookahead-analysis.md](docs/commands/lookahead-analysis.md)
- [docs/commands/plot-dataframe.md](docs/commands/plot-dataframe.md)
- [docs/commands/plot-profit.md](docs/commands/plot-profit.md)
- [docs/commands/recursive-analysis.md](docs/commands/recursive-analysis.md)
- [docs/hyperopt.md](docs/hyperopt.md)
- [docs/utils.md](docs/utils.md)
- [freqtrade/commands/__init__.py](freqtrade/commands/__init__.py)
- [freqtrade/commands/arguments.py](freqtrade/commands/arguments.py)
- [freqtrade/commands/build_config_commands.py](freqtrade/commands/build_config_commands.py)
- [freqtrade/commands/cli_options.py](freqtrade/commands/cli_options.py)
- [freqtrade/commands/data_commands.py](freqtrade/commands/data_commands.py)
- [freqtrade/commands/deploy_commands.py](freqtrade/commands/deploy_commands.py)
- [freqtrade/commands/deploy_ui.py](freqtrade/commands/deploy_ui.py)
- [freqtrade/commands/list_commands.py](freqtrade/commands/list_commands.py)
- [freqtrade/commands/optimize_commands.py](freqtrade/commands/optimize_commands.py)
- [freqtrade/configuration/configuration.py](freqtrade/configuration/configuration.py)
- [freqtrade/main.py](freqtrade/main.py)
- [freqtrade/misc.py](freqtrade/misc.py)
- [freqtrade/optimize/__init__.py](freqtrade/optimize/__init__.py)
- [freqtrade/templates/FreqaiExampleHybridStrategy.py](freqtrade/templates/FreqaiExampleHybridStrategy.py)
- [freqtrade/templates/base_config.json.j2](freqtrade/templates/base_config.json.j2)
- [freqtrade/templates/sample_hyperopt_loss.py](freqtrade/templates/sample_hyperopt_loss.py)
- [tests/commands/test_build_config.py](tests/commands/test_build_config.py)
- [tests/commands/test_commands.py](tests/commands/test_commands.py)
- [tests/test_misc.py](tests/test_misc.py)

</details>



## Purpose and Scope

This document describes the Command Line Interface (CLI) system in Freqtrade, which provides the primary method for users to interact with the bot. The CLI handles argument parsing, subcommand routing, configuration loading, and execution of various bot operations including live trading, backtesting, optimization, and data management.

For information about the configuration system that the CLI initializes, see [Configuration System](1.4). For details on the RPC interfaces that provide alternative control methods, see [RPC System Architecture](4.2).

## Architecture Overview

The CLI system is built on Python's `argparse` module and follows a subcommand pattern where each major operation (trade, backtest, hyperopt, etc.) is implemented as a separate subcommand with its own set of arguments.

Title: CLI Architecture and Execution Flow
```mermaid
graph TD
    User["User Shell Command"]
    Main["main()<br/>freqtrade/main.py"]
    Args["Arguments<br/>arguments.py"]
    ArgParse["argparse.ArgumentParser"]
    Config["Configuration<br/>configuration.py"]
    Func["Subcommand Handler<br/>start_*() functions"]
    
    User -->|"freqtrade trade -c config.json"| Main
    Main --> Args
    Args --> ArgParse
    ArgParse -->|"Parsed Namespace"| Main
    Main -->|"args dict"| Config
    Config -->|"Merged config"| Func
    Main -->|"args['func'](args)"| Func
    
    ArgParse -->|"Set defaults"| ArgParse
    ArgParse -->|"Build subparsers"| ArgParse
```

Sources: [freqtrade/main.py:31-53](), [freqtrade/commands/arguments.py:1-14]()

## Main Entry Point

The `main()` function in `freqtrade/main.py` serves as the application entry point and orchestrates the CLI workflow. It handles the initial setup of logging, asyncio, and the global garbage collection thresholds before dispatching to the specific subcommand handler stored in the `func` argument.

Title: CLI Main Entry Point Sequence
```mermaid
sequenceDiagram
    participant Shell
    participant main
    participant Arguments
    participant Configuration
    participant Handler
    
    Shell->>main: freqtrade [command] [options]
    main->>main: setup_logging_pre()
    main->>main: asyncio_setup()
    main->>Arguments: Arguments(sysargv)
    Arguments->>Arguments: _build_subcommands()
    Arguments->>Arguments: _parse_args()
    Arguments-->>main: parsed args dict
    
    alt version flag
        main->>main: print_version_info()
    else func in args
        main->>main: gc_set_threshold()
        main->>main: set_mp_start_method()
        main->>Handler: args["func"](args)
        Handler->>Configuration: setup_utils_configuration()
        Configuration-->>Handler: config dict
        Handler->>Handler: Execute command logic
    else no subcommand
        main->>main: raise OperationalException
    end
```

The key steps are:
1. Pre-logging setup to capture early errors via `setup_logging_pre()` [freqtrade/main.py:39]().
2. Asyncio event loop configuration via `asyncio_setup()` [freqtrade/main.py:40]().
3. Argument parsing via the `Arguments` class [freqtrade/main.py:41-42]().
4. System optimization settings like `gc_set_threshold()` and `set_mp_start_method()` [freqtrade/main.py:50-51]().
5. Execution of the command logic by calling `args["func"](args)` [freqtrade/main.py:52]().

Sources: [freqtrade/main.py:31-83](), [freqtrade/system.py:20-25]()

## Argument System

### Arguments Class

The `Arguments` class manages the entire argument parsing infrastructure. It builds a hierarchy of argument parsers using `argparse` and maintains consistent option handling across subcommands.

| Component | Purpose |
|-----------|---------|
| `Arguments.__init__()` | Initialize with raw `sysargv` or `None` [freqtrade/commands/arguments.py:307]() |
| `Arguments.get_parsed_arg()` | Build parsers and return parsed arguments as a dictionary [freqtrade/commands/arguments.py:317]() |
| `_build_subcommands()` | Construct all subcommand parsers (trade, backtesting, hyperopt, etc.) [freqtrade/commands/arguments.py:427]() |
| `_parse_args()` | Finalize parsing and handle configuration file defaults [freqtrade/commands/arguments.py:327]() |

Sources: [freqtrade/commands/arguments.py:307-364]()

### Argument Groups

Arguments are organized into logical lists that are reused across subcommands to ensure consistency.

Title: Argument Group Relationships
```mermaid
graph LR
    subgraph "Common Arguments"
        ARGS_COMMON["ARGS_COMMON<br/>verbosity, logfile,<br/>config, datadir"]
    end
    
    subgraph "Strategy Arguments"
        ARGS_STRATEGY["ARGS_STRATEGY<br/>strategy, strategy_path,<br/>freqaimodel"]
    end
    
    subgraph "Trade Arguments"
        ARGS_TRADE["ARGS_TRADE<br/>db_url, dry_run,<br/>fee"]
    end
    
    subgraph "Optimization Arguments"
        ARGS_COMMON_OPTIMIZE["ARGS_COMMON_OPTIMIZE<br/>timeframe, timerange,<br/>pairs, stake_amount"]
        ARGS_BACKTEST["ARGS_BACKTEST<br/>position_stacking,<br/>enable_protections"]
        ARGS_HYPEROPT["ARGS_HYPEROPT<br/>epochs, spaces,<br/>hyperopt_loss"]
    end
    
    ARGS_COMMON_OPTIMIZE --> ARGS_BACKTEST
    ARGS_COMMON_OPTIMIZE --> ARGS_HYPEROPT
```

Sources: [freqtrade/commands/arguments.py:15-279]()

### CLI Options Definition

The `AVAILABLE_CLI_OPTIONS` dictionary in `freqtrade/commands/cli_options.py` defines every flag available to the bot using the `Arg` class.

Title: Arg Class Definition and Registry
```mermaid
classDiagram
    class Arg {
        +tuple cli
        +dict fthelp
        +dict kwargs
        __init__(*args, fthelp, **kwargs)
    }
    
    class AVAILABLE_CLI_OPTIONS {
        <<dict>>
        "verbosity": Arg
        "config": Arg
        "strategy": Arg
        "timeframe": Arg
        ...
    }
    
    AVAILABLE_CLI_OPTIONS --> Arg : contains
```

Each `Arg` object encapsulates the CLI flags (e.g., `-c`, `--config`), help text, and specific `argparse` keyword arguments like `action="append"` for configurations [freqtrade/commands/cli_options.py:81-90]().

Sources: [freqtrade/commands/cli_options.py:39-104]()

## Subcommand Structure

### Subcommand Categories

Freqtrade provides subcommands organized into functional categories, each mapped to a specific `start_*` function.

| Category | Subcommands | Purpose | Handler Function |
|----------|-------------|---------|------------------|
| **Trading** | `trade` | Live/Dry-run trading | `start_trading` |
| **Optimization** | `backtesting`, `hyperopt` | Strategy testing | `start_backtesting`, `start_hyperopt` |
| **Data** | `download-data` | Fetch historical data | `start_download_data` |
| **Information** | `list-exchanges` | Show supported exchanges | `start_list_exchanges` |
| **Setup** | `new-strategy` | Create strategy template | `start_new_strategy` |
| **Analysis** | `plot-dataframe` | Strategy visualization | `start_plot_dataframe` |

Sources: [freqtrade/commands/__init__.py:12-37](), [freqtrade/commands/arguments.py:385-718]()

### Subcommand Registration

The registration process happens in `_build_subcommands()`. It creates a subparser and sets the `func` default to the appropriate handler.

Title: Subcommand Registration Flow
```mermaid
graph TD
    Parser["Main ArgumentParser<br/>'freqtrade'"]
    Subparsers["Subparsers Container"]
    
    TradeCmd["trade subparser"]
    BacktestCmd["backtesting subparser"]
    
    Parser --> Subparsers
    Subparsers --> TradeCmd
    Subparsers --> BacktestCmd
    
    TradeCmd -->|"set_defaults(func)"| StartTrading["start_trading()"]
    BacktestCmd -->|"set_defaults(func)"| StartBacktest["start_backtesting()"]
```

Sources: [freqtrade/commands/arguments.py:427-440]()

## Command Handler Functions

Command handlers (found in `freqtrade/commands/`) are the bridge between the CLI and the core logic. They typically call `setup_utils_configuration()` to merge CLI arguments with JSON configurations.

Title: Handler Execution Pattern
```mermaid
graph TD
    Handler["start_*() Handler Function"]
    Setup["setup_utils_configuration()"]
    ConfigClass["Configuration Class"]
    Logic["Command-specific Logic"]
    
    Handler -->|"args, RunMode"| Setup
    Setup --> ConfigClass
    ConfigClass -->|"Merged config dict"| Setup
    Setup -->|"config"| Handler
    Handler --> Logic
    
    Logic -->|"Trading"| Worker["Worker.run()"]
    Logic -->|"Backtesting"| BtEngine["Backtesting.start()"]
```

Sources: [freqtrade/commands/list_commands.py:149-157](), [freqtrade/configuration/configuration.py:40-70]()

### Key Handler Examples

- **`start_list_exchanges`**: Fetches available exchanges via `list_available_exchanges()` and prints them using `rich.table.Table` [freqtrade/commands/list_commands.py:13-97]().
- **`start_list_strategies`**: Uses `StrategyResolver.search_all_objects()` to find strategy files and `detect_all_parameters()` to identify hyperoptable fields [freqtrade/commands/list_commands.py:149-184]().

## Configuration Loading and Precedence

The `Configuration` class in `freqtrade/configuration/configuration.py` is responsible for merging multiple data sources.

### Precedence Rules
1. **CLI Arguments**: Highest priority. These are extracted from `self.args` [freqtrade/configuration/configuration.py:41]().
2. **Environment Variables**: Processed via `environment_vars_to_dict()` [freqtrade/configuration/configuration.py:83]().
3. **JSON Config Files**: Loaded via `load_from_files()` [freqtrade/configuration/configuration.py:77]().

Title: Configuration Merging Logic
```mermaid
graph TD
    JSONFiles["JSON Config Files<br/>(lowest priority)"]
    EnvVars["Environment Variables<br/>FREQTRADE__*"]
    CLIArgs["CLI Arguments<br/>(highest priority)"]
    
    ConfigLoader["Configuration.load_config()"]
    
    JSONFiles --> ConfigLoader
    EnvVars --> ConfigLoader
    CLIArgs --> ConfigLoader
    
    ConfigLoader -->|"deep_merge_dicts"| Output["Final merged config"]
```

Sources: [freqtrade/configuration/configuration.py:71-121](), [freqtrade/misc.py:106-123]()

## Error Handling

The `main()` function implements a robust error handling strategy to provide user-friendly feedback for common CLI issues.

- **`ConfigurationError`**: Triggered when the config is invalid; directs users to the documentation link [freqtrade/main.py:67-71]().
- **`KeyboardInterrupt`**: Handles `SIGINT` (Ctrl+C) gracefully with exit code 130 [freqtrade/main.py:64-66]().
- **`OperationalException`**: Used for general bot operational failures [freqtrade/main.py:55-62]().

Sources: [freqtrade/main.py:64-80]()

## Utility Command Workflows

### Data Downloading
The `download-data` command workflow involves:
1. Parsing pairs and timeframes [freqtrade/commands/arguments.py:168-186]().
2. Initializing the exchange via `RunMode.UTIL_EXCHANGE`.
3. Calling `start_download_data()` to trigger the download logic [freqtrade/commands/data_commands.py:28]().

### Strategy Creation
The `new-strategy` command uses the `deploy_commands.py` module to:
1. Load a strategy template (e.g., `advanced`) [freqtrade/commands/arguments.py:143]().
2. Write the new strategy class to `user_data/strategies/` [docs/utils.md:86-93]().

Sources: [freqtrade/commands/data_commands.py:28-44](), [docs/utils.md:86-112]()

---

# Page: RPC System Architecture

# RPC System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/webhook-config.md](docs/webhook-config.md)
- [freqtrade/enums/rpcmessagetype.py](freqtrade/enums/rpcmessagetype.py)
- [freqtrade/rpc/api_server/api_schemas.py](freqtrade/rpc/api_server/api_schemas.py)
- [freqtrade/rpc/api_server/api_v1.py](freqtrade/rpc/api_server/api_v1.py)
- [freqtrade/rpc/api_server/web_ui.py](freqtrade/rpc/api_server/web_ui.py)
- [freqtrade/rpc/discord.py](freqtrade/rpc/discord.py)
- [freqtrade/rpc/rpc.py](freqtrade/rpc/rpc.py)
- [freqtrade/rpc/rpc_manager.py](freqtrade/rpc/rpc_manager.py)
- [freqtrade/rpc/rpc_types.py](freqtrade/rpc/rpc_types.py)
- [freqtrade/rpc/telegram.py](freqtrade/rpc/telegram.py)
- [freqtrade/rpc/webhook.py](freqtrade/rpc/webhook.py)
- [tests/rpc/test_rpc.py](tests/rpc/test_rpc.py)
- [tests/rpc/test_rpc_apiserver.py](tests/rpc/test_rpc_apiserver.py)
- [tests/rpc/test_rpc_manager.py](tests/rpc/test_rpc_manager.py)
- [tests/rpc/test_rpc_telegram.py](tests/rpc/test_rpc_telegram.py)
- [tests/rpc/test_rpc_webhook.py](tests/rpc/test_rpc_webhook.py)

</details>



This page documents the core RPC (Remote Procedure Call) system that enables external control and monitoring of the Freqtrade bot. The RPC layer acts as an abstraction between the trading bot and multiple user interfaces, providing a unified way to query bot state, execute commands, and receive notifications.

**Scope**: This page covers the RPC core architecture, message routing, and handler interface. For specific interface implementations, see [Telegram Bot Interface](#4.3) and [REST API and WebSocket](#4.4). For command-line interaction patterns, see [Command Line Interface](#4.1).

## Purpose and Design Goals

The RPC system serves as the communication backbone between the `FreqtradeBot` core and external interfaces (Telegram, REST API, WebSocket). It provides:

- **Unified Business Logic**: All bot operations (status queries, trade management, statistics) are implemented once in the `RPC` class.
- **Interface Abstraction**: Multiple communication channels can coexist using the `RPCHandler` interface.
- **Bidirectional Communication**: Both request/response (user queries bot) and publish/subscribe (bot notifies users) patterns.
- **Security Layer**: Authentication and authorization hooks for protecting bot access.

Sources: [freqtrade/rpc/rpc.py:1-130](), [freqtrade/rpc/telegram.py:1-62](), [freqtrade/rpc/rpc_manager.py:17-56]()

## Core Components

### RPCManager - Orchestrator

The `RPCManager` ([freqtrade/rpc/rpc_manager.py:17-144]()) is the central registry for all active RPC modules. It is initialized by the bot and manages the lifecycle of all enabled handlers (Telegram, Discord, Webhook, API Server).

**Key Responsibilities**:
- Instantiates enabled handlers based on the bot configuration [freqtrade/rpc/rpc_manager.py:22-56]().
- Broadcasts messages from the bot core to all registered modules via `send_msg()` [freqtrade/rpc/rpc_manager.py:66-85]().
- Handles the `strategy_msg` queue for custom messages sent from strategy callbacks [freqtrade/rpc/rpc_manager.py:86-100]().
- Sends initial startup summaries (Exchange, Stake, ROI, Stoploss) to all interfaces [freqtrade/rpc/rpc_manager.py:102-144]().

Sources: [freqtrade/rpc/rpc_manager.py:17-144]()

### RPC Class - Business Logic Layer

The `RPC` class ([freqtrade/rpc/rpc.py:112-1835]()) contains all business logic for bot operations. It maintains a reference to the `FreqtradeBot` instance and provides methods (often prefixed with `_rpc_`) that implement actual functionality.

**Key Responsibilities**:
- Query bot state (open trades, balance, configuration).
- Execute commands (force entry/exit, reload config, start/stop).
- Generate statistics and reports (profit, performance, daily summaries).
- Interface with database models (`Trade`, `Order`, `PairLocks`).
- Handle fiat currency conversion via `CryptoToFiatConverter` [freqtrade/rpc/rpc.py:132-133]().

**Notable Methods**:

| Method | Purpose | Returns |
|--------|---------|---------|
| `_rpc_trade_status()` | Get details of open/specific trades | `list[dict]` |
| `_rpc_show_config()` | Return safe configuration subset | `dict` |
| `_rpc_get_logs()` | Retrieve recent bot logs | `dict` |
| `_rpc_plot_config()` | Get plotting metadata from strategy | `dict` |

Sources: [freqtrade/rpc/rpc.py:112-1835](), [freqtrade/rpc/api_server/api_v1.py:99-133]()

### RPCHandler Interface

The `RPCHandler` abstract base class ([freqtrade/rpc/rpc.py:87-110]()) defines the contract that all communication interfaces must implement:

```python
class RPCHandler:
    def __init__(self, rpc: "RPC", config: Config) -> None
    
    @property
    def name(self) -> str  # Returns lowercase class name
    
    @abstractmethod
    def cleanup(self) -> None  # Cleanup resources
    
    @abstractmethod
    def send_msg(self, msg: RPCSendMsg) -> None  # Send notification
```

**Concrete Implementations**:
- `Telegram` ([freqtrade/rpc/telegram.py:143-2287]()): Chat-based interface via `python-telegram-bot`.
- `ApiServer` ([freqtrade/rpc/api_server/api_v1.py]()): REST API and WebSocket server via FastAPI.
- `Webhook` ([freqtrade/rpc/webhook.py:22-147]()): Outbound HTTP POST notifications.
- `Discord` ([freqtrade/rpc/discord.py]()): Discord-specific notification handler.

Sources: [freqtrade/rpc/rpc.py:87-110](), [freqtrade/rpc/telegram.py:143-158](), [freqtrade/rpc/webhook.py:22-40]()

### RPCException

The `RPCException` class ([freqtrade/rpc/rpc.py:68-84]()) is used to signal errors in RPC operations with user-friendly messages. Handlers catch these exceptions and format them appropriately for their communication channel (e.g., sending a text message in Telegram or a 400-range error in the API).

Sources: [freqtrade/rpc/rpc.py:68-84](), [freqtrade/rpc/telegram.py:132-134]()

## Architecture Overview

### Component Relationships

The following diagram bridges the system concepts to specific code entities.

**Diagram: System Entity Mapping**

```mermaid
graph TB
    subgraph "Core Bot (freqtradebot.py)"
        Bot["FreqtradeBot"]
        Strategy["IStrategy"]
    end
    
    subgraph "RPC Core Layer (rpc.py / rpc_manager.py)"
        RPCMgr["RPCManager"]
        RPCLogic["RPC (Business Logic)"]
        RPCHandler["RPCHandler (ABC)"]
        FiatConv["CryptoToFiatConverter"]
    end
    
    subgraph "Handler Implementations"
        Telegram["Telegram (telegram.py)"]
        ApiServer["ApiServer (api_server/)"]
        Webhook["Webhook (webhook.py)"]
        Discord["Discord (discord.py)"]
    end
    
    subgraph "Data Layer (persistence/)"
        TradeModel["Trade"]
        OrderModel["Order"]
        PairLockModel["PairLock"]
    end
    
    Bot --> RPCMgr
    RPCMgr --> RPCLogic
    RPCMgr --> Telegram
    RPCMgr --> ApiServer
    RPCMgr --> Webhook
    RPCMgr --> Discord
    
    RPCLogic --> Bot
    RPCLogic --> TradeModel
    RPCLogic --> OrderModel
    RPCLogic --> PairLockModel
    RPCLogic --> FiatConv
    
    Telegram --|> RPCHandler
    ApiServer --|> RPCHandler
    Webhook --|> RPCHandler
    Discord --|> RPCHandler
    
    Telegram -.->|calls| RPCLogic
    ApiServer -.->|calls| RPCLogic
```

Sources: [freqtrade/rpc/rpc_manager.py:22-56](), [freqtrade/rpc/rpc.py:87-134](), [freqtrade/rpc/telegram.py:143-158]()

### Message Flow - Bot to Handlers

When an event occurs (e.g., a trade is filled), the bot core triggers a broadcast through the `RPCManager`.

**Diagram: Notification Data Flow**

```mermaid
sequenceDiagram
    participant Bot as FreqtradeBot
    participant RPCMgr as RPCManager
    participant TG as Telegram Handler
    participant WH as Webhook Handler
    participant API as ApiServer (WS)
    
    Bot->>RPCMgr: send_msg(RPCSendMsg)
    
    par Telegram Delivery
        RPCMgr->>TG: send_msg(msg)
        TG->>TG: _send_msg(formatted_text)
    and Webhook Delivery
        RPCMgr->>WH: send_msg(msg)
        WH->>WH: recursive_format(payload)
        WH->>WH: requests.post(url, data)
    and API Delivery
        RPCMgr->>API: send_msg(msg)
        API->>API: Broadcast to WebSocket
    end
```

Sources: [freqtrade/rpc/rpc_manager.py:66-85](), [freqtrade/rpc/webhook.py:97-113](), [freqtrade/rpc/telegram.py:616-629]()

## Webhook Integration

The `Webhook` handler ([freqtrade/rpc/webhook.py:22-147]()) allows Freqtrade to send real-time notifications to external services like IFTTT, Slack, or Discord webhooks.

- **Payload Formatting**: Supports `form`, `json`, and `raw` formats [freqtrade/rpc/webhook.py:128-140]().
- **Recursive Formatting**: The `recursive_format` method allows nesting variables like `{pair}` or `{limit}` inside complex JSON structures [freqtrade/rpc/webhook.py:83-96]().
- **Retry Logic**: Includes configurable retries (`webhook.retries`) and delays (`webhook.retry_delay`) to handle transient network issues [freqtrade/rpc/webhook.py:117-126]().

Sources: [freqtrade/rpc/webhook.py:22-147](), [docs/webhook-config.md:1-137]()

## Telegram Integration

The `Telegram` handler ([freqtrade/rpc/telegram.py:143-2287]()) provides a fully interactive interface.

- **Authentication**: The `@authorized_only` decorator [freqtrade/rpc/telegram.py:93-140]() validates the `chat_id` and optional `authorized_users` list from the configuration.
- **Async Execution**: It runs in its own thread (`FTTelegram`) with a dedicated `asyncio` event loop to avoid blocking the main trading loop [freqtrade/rpc/telegram.py:158-165]().
- **Command Mapping**: Maps Telegram commands (e.g., `/status`, `/profit`, `/balance`) to specific `RPC` methods [freqtrade/rpc/telegram.py:172-206]().

Sources: [freqtrade/rpc/telegram.py:93-206](), [freqtrade/rpc/telegram.py:158-165]()

## REST API and WebSocket Architecture

The `ApiServer` ([freqtrade/rpc/api_server/api_v1.py]()) uses FastAPI to provide a modern RESTful interface.

- **FastAPI Routing**: Separates public endpoints (like `/ping`) from private authenticated endpoints [freqtrade/rpc/api_server/api_v1.py:78-80]().
- **Schema Validation**: Uses Pydantic models in `api_schemas.py` to ensure strict data validation for all inputs and outputs [freqtrade/rpc/api_server/api_schemas.py:1-262]().
- **Web UI**: Serves the `FreqUI` dashboard files directly from the `ui/installed/` directory [freqtrade/rpc/api_server/web_ui.py:33-55]().

Sources: [freqtrade/rpc/api_server/api_v1.py:75-194](), [freqtrade/rpc/api_server/api_schemas.py:1-262](), [freqtrade/rpc/api_server/web_ui.py:33-55]()

## Request Flow - Handlers to Bot

**Diagram: Request Execution Sequence**

```mermaid
sequenceDiagram
    participant User as External User
    participant Handler as RPCHandler (API/Telegram)
    participant RPC as RPC (Logic)
    participant Bot as FreqtradeBot
    participant DB as Trade Database
    
    User->>Handler: Request (e.g. /status)
    Handler->>Handler: Check Auth (@authorized_only)
    Handler->>RPC: _rpc_trade_status()
    RPC->>DB: select(Trade).where(is_open)
    DB-->>RPC: Trade Objects
    RPC->>RPC: Enrich with live rates
    RPC-->>Handler: Dict Response
    Handler-->>User: JSON / Formatted Message
```

Sources: [freqtrade/rpc/telegram.py:101-139](), [freqtrade/rpc/rpc.py:194-298](), [tests/rpc/test_rpc.py:143-205]()

---

# Page: Telegram Bot Interface

# Telegram Bot Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rest-api.md](docs/rest-api.md)
- [docs/telegram-usage.md](docs/telegram-usage.md)
- [freqtrade/rpc/api_server/api_schemas.py](freqtrade/rpc/api_server/api_schemas.py)
- [freqtrade/rpc/api_server/api_v1.py](freqtrade/rpc/api_server/api_v1.py)
- [freqtrade/rpc/rpc.py](freqtrade/rpc/rpc.py)
- [freqtrade/rpc/telegram.py](freqtrade/rpc/telegram.py)
- [scripts/rest_client.py](scripts/rest_client.py)
- [tests/rpc/test_rpc.py](tests/rpc/test_rpc.py)
- [tests/rpc/test_rpc_apiserver.py](tests/rpc/test_rpc_apiserver.py)
- [tests/rpc/test_rpc_telegram.py](tests/rpc/test_rpc_telegram.py)

</details>



This document describes the Telegram bot interface implementation in Freqtrade, which provides real-time monitoring and control of trading operations through Telegram messages. The Telegram interface allows users to execute commands, receive notifications about trades, and query bot status via a chat-based interface.

For information about the REST API and WebSocket interfaces, see [REST API and WebSocket](#4.4). For the underlying RPC architecture that powers all interfaces, see [RPC System Architecture](#4.2).

---

## Overview and Purpose

The Telegram bot interface serves as an interactive communication channel between users and the Freqtrade bot. It operates as an `RPCHandler` implementation that:

- **Receives commands** from authorized Telegram users to control bot operations (start/stop, force entry/exit, configuration management)
- **Sends notifications** about trading events (entry/exit fills, protection triggers, warnings)
- **Provides query interfaces** for bot status, trade information, performance metrics, and balance inquiries
- **Supports interactive controls** through inline keyboards and callback buttons for streamlined operation

The interface runs in a separate thread with its own async event loop, using the `python-telegram-bot` library to communicate with Telegram's Bot API.

**Sources:** [freqtrade/rpc/telegram.py:3-62](), [docs/telegram-usage.md:1-100]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Telegram Infrastructure"
        TelegramAPI["Telegram Bot API"]
        TelegramUser["Telegram User/Group"]
    end
    
    subgraph "Freqtrade Thread Model"
        MainThread["Main Bot Thread<br/>FreqtradeBot"]
        TelegramThread["Telegram Thread<br/>FTTelegram"]
        EventLoop["Asyncio Event Loop<br/>_loop"]
    end
    
    subgraph "Telegram Bot Components"
        TelegramClass["Telegram(RPCHandler)<br/>freqtrade/rpc/telegram.py:143"]
        Application["telegram.ext.Application<br/>_app"]
        Handlers["CommandHandler[]<br/>CallbackQueryHandler[]"]
    end
    
    subgraph "Authorization Layer"
        AuthDecorator["@authorized_only<br/>telegram.py:93"]
        ChatIDCheck["chat_id verification<br/>telegram.py:114-117"]
        TopicIDCheck["topic_id verification<br/>telegram.py:118-122"]
        UserCheck["authorized_users check<br/>telegram.py:124-127"]
    end
    
    subgraph "Command Processing"
        StatusCmd["_status()<br/>telegram.py:730"]
        ProfitCmd["_profit()<br/>telegram.py:1123"]
        ForceExitCmd["_force_exit()<br/>telegram.py:1496"]
        ForceEnterCmd["_force_enter()<br/>telegram.py:1585"]
        OtherCmds["30+ other commands"]
    end
    
    subgraph "RPC Integration"
        RPCCore["RPC Core<br/>freqtrade/rpc/rpc.py:112"]
        RPCMethods["_rpc_trade_status()<br/>_rpc_profit()<br/>_rpc_force_exit()"]
    end
    
    subgraph "Message Formatting"
        ComposeMsg["compose_message()<br/>telegram.py:542"]
        FormatEntry["_format_entry_msg()<br/>telegram.py:414"]
        FormatExit["_format_exit_msg()<br/>telegram.py:453"]
        SendMsg["_send_msg()<br/>telegram.py:1956"]
    end
    
    TelegramUser -->|commands| TelegramAPI
    TelegramAPI -->|webhook/polling| Application
    Application -->|routes to| Handlers
    Handlers -->|invoke| AuthDecorator
    
    AuthDecorator -->|validates| ChatIDCheck
    ChatIDCheck -->|validates| TopicIDCheck
    TopicIDCheck -->|validates| UserCheck
    UserCheck -->|authorized| StatusCmd
    UserCheck -->|authorized| ProfitCmd
    UserCheck -->|authorized| ForceExitCmd
    UserCheck -->|authorized| ForceEnterCmd
    UserCheck -->|authorized| OtherCmds
    
    StatusCmd -->|calls| RPCMethods
    ProfitCmd -->|calls| RPCMethods
    ForceExitCmd -->|calls| RPCMethods
    ForceEnterCmd -->|calls| RPCMethods
    
    RPCMethods -->|data| StatusCmd
    RPCMethods -->|controlled by| RPCCore
    RPCCore -->|controls| MainThread
    
    MainThread -->|sends events via| RPCCore
    RPCCore -->|send_msg()| TelegramClass
    TelegramClass -->|formats| ComposeMsg
    ComposeMsg -->|uses| FormatEntry
    ComposeMsg -->|uses| FormatExit
    ComposeMsg -->|result| SendMsg
    
    SendMsg -->|asyncio.run_coroutine_threadsafe| EventLoop
    EventLoop -->|runs in| TelegramThread
    EventLoop -->|sends to| Application
    Application -->|delivers to| TelegramAPI
    TelegramAPI -->|notifies| TelegramUser
    
    TelegramClass -.->|owns| Application
    TelegramClass -.->|owns| EventLoop
    TelegramClass -.->|runs in| TelegramThread
```

**Diagram: Telegram Bot Component Architecture and Message Flow**

The Telegram interface operates through several coordinated layers:

1. **Thread Isolation**: The Telegram bot runs in its own thread (`_thread`) named `FTTelegram` [freqtrade/rpc/telegram.py:164]() with a dedicated asyncio event loop (`_loop`), separate from the main bot thread.
2. **Authorization Pipeline**: All commands pass through multi-layer authorization checks (chat_id, topic_id, authorized_users) via the `@authorized_only` decorator [freqtrade/rpc/telegram.py:93-140]().
3. **Bidirectional Communication**: Commands flow from user → Telegram → RPC → Bot, while notifications flow Bot → RPC → Telegram → user.
4. **Async Bridge**: Messages from the main thread are dispatched to the Telegram thread using `asyncio.run_coroutine_threadsafe()` inside the `_send_msg` implementation [freqtrade/rpc/telegram.py:1956-2011]().

**Sources:** [freqtrade/rpc/telegram.py:143-165](), [freqtrade/rpc/telegram.py:93-140](), [freqtrade/rpc/rpc.py:87-112]()

---

## Initialization and Lifecycle

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant RPC as RPC Instance
    participant Telegram as Telegram Instance
    participant Thread as Telegram Thread (FTTelegram)
    participant Loop as Asyncio Loop
    participant TelegramApp as telegram.ext.Application
    participant BotAPI as Telegram Bot API
    
    Config->>RPC: Initialize RPC(freqtradebot)
    RPC->>Telegram: __init__(rpc, config)
    
    Telegram->>Telegram: _init_keyboard()<br/>telegram.py:167
    Note over Telegram: Validate custom keyboard config
    
    Telegram->>Thread: _start_thread()<br/>telegram.py:160
    Thread->>Telegram: _init()<br/>telegram.py:250
    Note over Telegram: Creates loop in FTTelegram thread
    
    Telegram->>TelegramApp: _init_telegram_app()<br/>telegram.py:247
    TelegramApp-->>Telegram: Application instance
    
    loop Register Handlers
        Telegram->>TelegramApp: add_handler(CommandHandler)<br/>telegram.py:266-311
        Telegram->>TelegramApp: add_handler(CallbackQueryHandler)<br/>telegram.py:312-332
    end
    
    Telegram->>Loop: run_until_complete(_startup_telegram)<br/>telegram.py:343
    Loop->>TelegramApp: app.initialize()
    Loop->>TelegramApp: app.start()
    Loop->>TelegramApp: updater.start_polling()<br/>telegram.py:363-367
    
    TelegramApp->>BotAPI: Begin polling for updates
    
    loop While Running
        BotAPI-->>TelegramApp: Update received
        TelegramApp->>Telegram: Route to handler
    end
```

**Diagram: Telegram Bot Initialization Sequence**

### Initialization Process

The Telegram bot follows a multi-phase initialization:

1. **Configuration Validation** ([telegram.py:167-246]()): The `_init_keyboard()` method validates the custom keyboard configuration against a predefined list of valid commands using regex patterns.
2. **Thread Creation** ([telegram.py:160-165]()): A dedicated thread named "FTTelegram" is spawned to isolate Telegram operations from the main bot.
3. **Event Loop Setup**: The thread creates an asyncio event loop for handling async Telegram operations within the `_init` method [freqtrade/rpc/telegram.py:250]().
4. **Application Setup** ([telegram.py:247-248]()): Creates a `telegram.ext.Application` instance using the bot token from configuration.
5. **Handler Registration** ([telegram.py:266-337]()): Registers 30+ command handlers and callback query handlers for user interactions.
6. **Startup** ([telegram.py:345-371]()): Initializes the application, starts polling for updates with retry logic (up to 3 attempts), and enters an infinite loop.

### Cleanup Process

The `cleanup()` method ([telegram.py:379-386]()) gracefully shuts down the bot by:
- Stopping the updater.
- Stopping the application.
- Shutting down the application.
- Joining the thread back to the main thread.

**Sources:** [freqtrade/rpc/telegram.py:146-246](), [freqtrade/rpc/telegram.py:250-386]()

---

## Authentication and Authorization

### Authorization Mechanism

The `@authorized_only` decorator ([telegram.py:93-140]()) implements a multi-layer security model:

#### Layer 1: Chat ID Verification
- Extracts `chat_id` from the incoming message or callback query ([telegram.py:107-110]()).
- Compares against `config["telegram"]["chat_id"]` ([telegram.py:114-117]()).
- Rejects any message not from the configured chat.
- Supports both individual chats and group chats (negative IDs).

#### Layer 2: Topic ID Verification (Optional)
- Only applied when `topic_id` is configured ([telegram.py:118]()).
- Allows restricting bot responses to specific topics within Telegram groups.
- If `topic_id` doesn't match, silently rejects with debug log ([telegram.py:119-122]()).

#### Layer 3: User-Level Authorization (Optional)
- Only applied when `authorized_users` list is present ([telegram.py:124]()).
- Checks if the user's ID is in the authorized list ([telegram.py:125-127]()).
- If list is `None` or not present, all users in the chat are authorized.

### Session Management

The decorator also handles database session management:
- Performs `Trade.rollback()` before executing handlers to avoid stale data ([telegram.py:129]()).
- Ensures `Trade.session.remove()` in the `finally` block to prevent session leaks ([telegram.py:138]()).
- The `safe_async_db` decorator provides similar session cleanup for other async contexts [freqtrade/rpc/telegram.py:65-80]().

**Sources:** [freqtrade/rpc/telegram.py:93-140](), [freqtrade/rpc/telegram.py:65-80]()

---

## Command System

### Core Command Categories

#### Status and Information Commands

| Command | Handler Method | RPC Method | Description |
|---------|---------------|------------|-------------|
| `/status` | `_status()` | `_rpc_trade_status()` | Lists open trades with details |
| `/status table` | `_status_table()` | `_rpc_status_table()` | Tabular view of open trades |
| `/trades` | `_trades()` | `_rpc_trade_history()` | Recently closed trades |
| `/count` | `_count()` | RPC queries | Open/max trades count |
| `/locks` | `_locks()` | `_rpc_locks()` | Currently locked pairs |

#### Trade Control Commands

| Command | Handler Method | RPC Method | Authorization Required |
|---------|---------------|------------|----------------------|
| `/forceexit <id>` | `_force_exit()` | `_rpc_force_exit()` | Yes + `force_entry_enable` |
| `/forcelong <pair>` | `_force_enter()` | `_rpc_force_entry()` | Yes + `force_entry_enable` |
| `/delete <id>` | `_delete_trade()` | `_rpc_delete()` | Yes |
| `/cancel_open_order`| `_cancel_open_order()`| `_rpc_cancel_open_order()` | Yes |

**Implementation Details:**
- **Message Splitting**: Messages exceeding `MAX_MESSAGE_LENGTH` (4096) are split into chunks [freqtrade/rpc/telegram.py:57]().
- **Pagination**: The `chunks` utility is used to handle long lists of trades or performance data [freqtrade/rpc/telegram.py:41]().

**Sources:** [freqtrade/rpc/telegram.py:690-1900](), [freqtrade/rpc/rpc.py:136-187]()

---

## Notification System

### Message Types and Composition

The system supports various `RPCMessageType` values defined in `freqtrade.enums` [freqtrade/rpc/telegram.py:39]().

| Message Type | Formatter Method | Trigger Event |
|--------------|------------------|---------------|
| `ENTRY` | `_format_entry_msg()` | Order placed |
| `ENTRY_FILL` | `_format_entry_msg()` | Order filled |
| `EXIT` | `_format_exit_msg()` | Exit order placed |
| `EXIT_FILL` | `_format_exit_msg()` | Exit order filled |
| `PROTECTION_TRIGGER`| `compose_message()` | Protection mechanism fired |

### Notification Loudness Control

The `_message_loudness()` method ([telegram.py:590-614]()) determines verbosity based on `notification_settings` in the configuration [docs/telegram-usage.md:114-141]().

**Loudness Levels:**
- `"on"`: Message sent with notification sound.
- `"silent"`: Message sent without notification sound (`disable_notification=True`).
- `"off"`: Message not sent at all.

**Exit Reason Granularity** ([telegram.py:596-606]()): Exit messages support per-reason configuration. The system checks for specific exit reason keys (e.g., `roi`, `stop_loss`), then falls back to wildcard `"*"`.

### Message Formatting

#### Entry Messages
The `_format_entry_msg()` method ([telegram.py:414-451]()) formats entry notifications, including the Trade ID, pair, amount, and entry tag. It also handles position adjustments for DCA strategies [freqtrade/rpc/telegram.py:419]().

#### Exit Messages
The `_format_exit_msg()` method ([telegram.py:453-526]()) calculates and displays profit percentages, absolute profit in stake currency and fiat, and the exit reason. It uses specific emojis based on profit levels [freqtrade/rpc/telegram.py:631-643]().

**Sources:** [freqtrade/rpc/telegram.py:388-643](), [freqtrade/rpc/telegram.py:590-630](), [docs/telegram-usage.md:97-157]()

---

## Interactive Features

### Custom Keyboards

Users can define a custom keyboard layout in `config.json` [docs/telegram-usage.md:158-165](). The `_init_keyboard()` method validates these inputs against `valid_keys` regex patterns to ensure only safe commands are exposed as buttons [freqtrade/rpc/telegram.py:181-225]().

### Inline Keyboards and Callbacks

The bot uses `InlineKeyboardMarkup` [freqtrade/rpc/telegram.py:26]() for interactive selections:

- **Trade Selection**: Commands like `/forceexit` without arguments trigger an inline keyboard listing active trades [freqtrade/rpc/telegram.py:1496-1556]().
- **Reload Buttons**: Metric commands (like `/profit`) can include a reload button that triggers an `update_*` callback query [freqtrade/rpc/telegram.py:921-923]().
- **Callback Registration**: Handlers for these interactions are registered via `CallbackQueryHandler` in the main `_init` loop [freqtrade/rpc/telegram.py:312-332]().

**Sources:** [freqtrade/rpc/telegram.py:167-246](), [freqtrade/rpc/telegram.py:312-332](), [freqtrade/rpc/telegram.py:1496-1556]()

---

## Integration with RPC System

The Telegram class inherits from `RPCHandler` ([telegram.py:143]()) and acts as a consumer of the `RPC` core class [freqtrade/rpc/rpc.py:112]().

### RPCHandler Interface Implementation

```python
class Telegram(RPCHandler):
    def __init__(self, rpc: RPC, config: Config) -> None:
        super().__init__(rpc, config)
        # Initializes FTTelegram thread and asyncio loop
        
    def cleanup(self) -> None:
        # Graceful shutdown of application and polling
        
    def send_msg(self, msg: RPCSendMsg) -> None:
        # Entry point for notifications from the RPC manager
```

### Data Flow for Commands

When a user sends a command:
1. `telegram.ext.Application` receives the update.
2. The decorator `@authorized_only` validates the user [freqtrade/rpc/telegram.py:93]().
3. The handler (e.g., `_profit`) calls the `RPC` instance method (e.g., `self._rpc._rpc_trade_statistics()`) [freqtrade/rpc/telegram.py:1123]().
4. The `RPC` instance interacts with the `FreqtradeBot` core or `Trade` persistence models [freqtrade/rpc/rpc.py:124-134]().
5. The result is returned to the handler, formatted, and sent via `_send_msg()`.

**Sources:** [freqtrade/rpc/telegram.py:143-158](), [freqtrade/rpc/rpc.py:87-112](), [freqtrade/rpc/telegram.py:1123]()

---

# Page: REST API and WebSocket

# REST API and WebSocket

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_helpers/binance_update_lev_tiers.py](build_helpers/binance_update_lev_tiers.py)
- [build_helpers/freqtrade_client_version_align.py](build_helpers/freqtrade_client_version_align.py)
- [build_helpers/pre_commit_update.py](build_helpers/pre_commit_update.py)
- [docs/assets/freqUI-backtesting-dark.png](docs/assets/freqUI-backtesting-dark.png)
- [docs/assets/freqUI-backtesting-light.png](docs/assets/freqUI-backtesting-light.png)
- [docs/freq-ui.md](docs/freq-ui.md)
- [docs/includes/cors.md](docs/includes/cors.md)
- [docs/rest-api.md](docs/rest-api.md)
- [docs/telegram-usage.md](docs/telegram-usage.md)
- [freqtrade/__init__.py](freqtrade/__init__.py)
- [freqtrade/configuration/detect_environment.py](freqtrade/configuration/detect_environment.py)
- [freqtrade/configuration/directory_operations.py](freqtrade/configuration/directory_operations.py)
- [freqtrade/rpc/api_server/api_auth.py](freqtrade/rpc/api_server/api_auth.py)
- [freqtrade/rpc/api_server/api_background_tasks.py](freqtrade/rpc/api_server/api_background_tasks.py)
- [freqtrade/rpc/api_server/api_backtest.py](freqtrade/rpc/api_server/api_backtest.py)
- [freqtrade/rpc/api_server/api_download_data.py](freqtrade/rpc/api_server/api_download_data.py)
- [freqtrade/rpc/api_server/api_pair_history.py](freqtrade/rpc/api_server/api_pair_history.py)
- [freqtrade/rpc/api_server/api_pairlists.py](freqtrade/rpc/api_server/api_pairlists.py)
- [freqtrade/rpc/api_server/api_schemas.py](freqtrade/rpc/api_server/api_schemas.py)
- [freqtrade/rpc/api_server/api_trading.py](freqtrade/rpc/api_server/api_trading.py)
- [freqtrade/rpc/api_server/api_v1.py](freqtrade/rpc/api_server/api_v1.py)
- [freqtrade/rpc/api_server/api_webserver.py](freqtrade/rpc/api_server/api_webserver.py)
- [freqtrade/rpc/api_server/api_ws.py](freqtrade/rpc/api_server/api_ws.py)
- [freqtrade/rpc/api_server/deps.py](freqtrade/rpc/api_server/deps.py)
- [freqtrade/rpc/api_server/webserver.py](freqtrade/rpc/api_server/webserver.py)
- [freqtrade/rpc/api_server/webserver_bgwork.py](freqtrade/rpc/api_server/webserver_bgwork.py)
- [freqtrade/rpc/api_server/ws/__init__.py](freqtrade/rpc/api_server/ws/__init__.py)
- [freqtrade/rpc/api_server/ws/channel.py](freqtrade/rpc/api_server/ws/channel.py)
- [freqtrade/rpc/api_server/ws/message_stream.py](freqtrade/rpc/api_server/ws/message_stream.py)
- [freqtrade/rpc/api_server/ws/proxy.py](freqtrade/rpc/api_server/ws/proxy.py)
- [freqtrade/rpc/api_server/ws/serializer.py](freqtrade/rpc/api_server/ws/serializer.py)
- [freqtrade/rpc/api_server/ws/ws_types.py](freqtrade/rpc/api_server/ws/ws_types.py)
- [freqtrade/rpc/api_server/ws_schemas.py](freqtrade/rpc/api_server/ws_schemas.py)
- [freqtrade/rpc/external_message_consumer.py](freqtrade/rpc/external_message_consumer.py)
- [freqtrade/rpc/rpc.py](freqtrade/rpc/rpc.py)
- [freqtrade/rpc/telegram.py](freqtrade/rpc/telegram.py)
- [freqtrade/util/rich_progress.py](freqtrade/util/rich_progress.py)
- [freqtrade/util/template_renderer.py](freqtrade/util/template_renderer.py)
- [ft_client/freqtrade_client/__init__.py](ft_client/freqtrade_client/__init__.py)
- [ft_client/freqtrade_client/ft_client.py](ft_client/freqtrade_client/ft_client.py)
- [ft_client/freqtrade_client/ft_rest_client.py](ft_client/freqtrade_client/ft_rest_client.py)
- [ft_client/test_client/__init__.py](ft_client/test_client/__init__.py)
- [ft_client/test_client/test_rest_client.py](ft_client/test_client/test_rest_client.py)
- [scripts/rest_client.py](scripts/rest_client.py)
- [scripts/ws_client.py](scripts/ws_client.py)
- [tests/rpc/test_rpc.py](tests/rpc/test_rpc.py)
- [tests/rpc/test_rpc_apiserver.py](tests/rpc/test_rpc_apiserver.py)
- [tests/rpc/test_rpc_telegram.py](tests/rpc/test_rpc_telegram.py)
- [tests/test_directory_operations.py](tests/test_directory_operations.py)
- [user_data/logs/.gitkeep](user_data/logs/.gitkeep)

</details>



This document describes the REST API server and WebSocket system that enable external access to Freqtrade bot functionality. The API provides programmatic control over trading operations, access to bot state and performance metrics, and real-time message streaming via WebSocket. For information about the Telegram bot interface, see page 4.3. For the RPC core system that underlies both interfaces, see page 4.2.

## Purpose and Scope

The REST API and WebSocket system serves as a programmatic interface to Freqtrade, providing:

- **Remote Control**: Start/stop/pause bot operations, force entry/exit trades via HTTP POST endpoints [freqtrade/rpc/api_server/api_v1.py:206]()
- **Monitoring**: Query trade status, performance metrics, system health via HTTP GET endpoints [freqtrade/rpc/api_server/api_v1.py:148-206]()
- **Configuration Management**: View and reload configuration dynamically [freqtrade/rpc/api_server/api_v1.py:99-109]()
- **Data Access**: Retrieve OHLCV candles, analyzed dataframes, backtest results [freqtrade/rpc/api_server/api_v1.py:206]()
- **Real-time Streaming**: Subscribe to bot events via WebSocket (entries, exits, whitelist changes, new candles) [freqtrade/rpc/api_server/api_ws.py]()
- **FreqUI Integration**: Serves the web-based user interface and powers its real-time updates [freqtrade/rpc/api_server/webserver.py:166-187]()

The system is implemented using FastAPI and uvicorn, providing both synchronous REST endpoints and asynchronous WebSocket channels. The API runs in a separate thread to avoid blocking the main trading loop [freqtrade/rpc/api_server/uvicorn_threaded.py:37-55]().

**Sources**: [freqtrade/rpc/api_server/webserver.py:148-157](), [freqtrade/rpc/api_server/uvicorn_threaded.py:37-55](), [freqtrade/rpc/api_server/api_v1.py:75]()

## Architecture Overview

The following diagram shows the complete API server architecture with actual file paths and class names:

```mermaid
graph TB
    subgraph "External Clients"
        FreqUI["FreqUI<br/>(Web Interface)"]
        FtRestClient["freqtrade-client<br/>(FtRestClient class)"]
        CustomClient["Custom Client<br/>(HTTP/WebSocket)"]
    end
    
    subgraph "API Server Thread"
        UvicornServer["UvicornServer<br/>uvicorn_threaded.py:UvicornServer"]
        ApiServer["ApiServer<br/>webserver.py:ApiServer"]
        FastAPIApp["FastAPI()<br/>app instance"]
        
        subgraph "Route Registration"
            router_public["router_public: APIRouter<br/>api_v1.py:78"]
            router["router: APIRouter<br/>api_v1.py:80"]
            ws_router["ws_router: APIRouter<br/>api_ws.py"]
        end
        
        subgraph "Endpoint Handlers"
            api_v1["api_v1.py<br/>REST endpoints<br/>API_VERSION=2.50"]
            api_ws["api_ws.py<br/>message_endpoint()"]
        end
        
        subgraph "Supporting Modules"
            api_auth["api_auth.py<br/>create_token()<br/>get_user_from_token()<br/>validate_ws_token()"]
            deps["deps.py<br/>get_rpc()<br/>get_rpc_optional()<br/>get_config()<br/>get_exchange()"]
            api_schemas["api_schemas.py<br/>Pydantic models"]
            channel["ws/channel.py<br/>RpcMessageChannel"]
        end
    end
    
    subgraph "RPC Layer"
        RPC["RPC<br/>rpc.py:RPC<br/>_rpc_* methods"]
    end
    
    subgraph "Core Bot"
        FreqtradeBot["FreqtradeBot<br/>freqtradebot.py"]
        TradeModel["Trade<br/>persistence/models.py"]
    end
    
    FreqUI -->|"HTTP/WS<br/>127.0.0.1:8080"| UvicornServer
    FtRestClient -->|"HTTP"| UvicornServer
    CustomClient -->|"HTTP/WS"| UvicornServer
    
    UvicornServer --> ApiServer
    ApiServer --> FastAPIApp
    FastAPIApp --> router_public
    FastAPIApp --> router
    FastAPIApp --> ws_router
    
    router_public --> api_v1
    router --> api_v1
    ws_router --> api_ws
    
    router --> api_auth
    ws_router --> api_auth
    api_ws --> channel
    
    api_v1 --> deps
    deps --> RPC
    
    api_v1 --> api_schemas
    api_ws --> api_schemas
    
    RPC --> FreqtradeBot
    FreqtradeBot --> TradeModel
    
    channel -.broadcasts.-> api_ws
    api_ws -.sends messages.-> FreqUI
```

**Sources**: [freqtrade/rpc/api_server/api_v1.py:75-80](), [freqtrade/rpc/api_server/webserver.py:117-157](), [freqtrade/rpc/api_server/uvicorn_threaded.py:11-30](), [tests/rpc/test_rpc_apiserver.py:62-98]()

The API server runs in a separate thread managed by `UvicornServer` [freqtrade/rpc/api_server/uvicorn_threaded.py:11-30](), which extends `uvicorn.Server` to support background execution. The `ApiServer` class in [freqtrade/rpc/api_server/webserver.py:117]() initializes the FastAPI application, registers routes from multiple router modules, and manages the server lifecycle. All authenticated endpoints use FastAPI dependency injection via [freqtrade/rpc/api_server/deps.py]() to obtain the `RPC` instance, which executes operations against the bot [freqtrade/rpc/rpc.py:112]().

## Configuration

### Basic Configuration Structure

```mermaid
graph LR
    Config["Configuration<br/>(config.json)"]
    
    subgraph "api_server Section"
        enabled["enabled: bool<br/>(Enable API server)"]
        listen_ip["listen_ip_address: str<br/>(Bind address)"]
        listen_port["listen_port: int<br/>(Port number)"]
        username["username: str<br/>(Basic auth user)"]
        password["password: str<br/>(Basic auth password)"]
        jwt_secret["jwt_secret_key: str<br/>(JWT signing key)"]
        ws_token["ws_token: str<br/>(WebSocket auth token)"]
        cors["CORS_origins: list<br/>(Allowed origins)"]
        verbosity["verbosity: str<br/>(Logging level)"]
        enable_openapi["enable_openapi: bool<br/>(Swagger UI)"]
    end
    
    Config --> enabled
    Config --> listen_ip
    Config --> listen_port
    Config --> username
    Config --> password
    Config --> jwt_secret
    Config --> ws_token
    Config --> cors
    Config --> verbosity
    Config --> enable_openapi
```

**Sources**: [tests/rpc/test_rpc_apiserver.py:69-80](), [docs/rest-api.md:14-26]()

### Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `enabled` | bool | Enable/disable API server | `false` |
| `listen_ip_address` | string | IP address to bind (use "0.0.0.0" for all interfaces) | `"127.0.0.1"` |
| `listen_port` | int | TCP port number | `8080` |
| `username` | string | Username for Basic authentication | Required |
| `password` | string | Password for Basic authentication | Required |
| `jwt_secret_key` | string | Secret key for JWT token signing | Required |
| `ws_token` | string | Token for WebSocket authentication | Optional |
| `CORS_origins` | list[str] | Allowed CORS origins for web clients | `[]` |
| `verbosity` | string | API server logging level (error/info/debug) | `"error"` |
| `enable_openapi` | bool | Enable OpenAPI/Swagger documentation UI | `false` |

**Security Considerations**: The API server listens on `127.0.0.1` (localhost only) by default [docs/rest-api.md:29](). When deploying in Docker or remote environments, binding to `0.0.0.0` exposes the API to external connections [docs/rest-api.md:68](). Users are advised to use strong passwords and secure JWT keys [docs/rest-api.md:57-60]().

**Sources**: [docs/rest-api.md:14-86](), [tests/rpc/test_rpc_apiserver.py:69-80]()

## Server Lifecycle

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant ApiServer as "ApiServer"
    participant UvicornServer as "UvicornServer"
    participant Thread as "API Thread"
    participant FastAPI as "FastAPI App"
    
    Main->>ApiServer: __init__(config)
    ApiServer->>FastAPI: configure_app()
    
    Main->>ApiServer: start_api()
    ApiServer->>UvicornServer: __init__(uvicorn.Config)
    ApiServer->>UvicornServer: run_in_thread()
    UvicornServer->>Thread: Thread.start()
    Thread->>UvicornServer: run()
    UvicornServer->>FastAPI: serve()
    
    Note over FastAPI: API Server Running
    
    Main->>ApiServer: cleanup()
    ApiServer->>UvicornServer: cleanup()
    UvicornServer->>Thread: should_exit = True
    Thread->>Thread: graceful shutdown
```

**Sources**: [freqtrade/rpc/api_server/webserver.py:137-157](), [freqtrade/rpc/api_server/uvicorn_threaded.py:37-64]()

The `UvicornServer` class extends `uvicorn.Server` to support running in a background thread via `run_in_thread()` [freqtrade/rpc/api_server/uvicorn_threaded.py:37](). The server initialization occurs in the main thread, but the actual serving loop runs in a daemon thread. The `cleanup()` method performs graceful shutdown by setting `should_exit = True` [freqtrade/rpc/api_server/uvicorn_threaded.py:63]().

## Authentication System

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "API Endpoint"
    participant Deps as "deps.get_rpc()"
    participant Auth as "api_auth"
    participant RPC
    
    alt Basic Authentication
        Client->>Endpoint: Request + Basic Auth Header
        Endpoint->>Deps: Dependency Injection
        Deps->>Auth: verify_auth()
        Auth->>Auth: Check username/password
        Auth-->>Deps: Validated or 401
        Deps->>RPC: get_rpc_optional()
        RPC-->>Endpoint: RPC instance
        Endpoint->>Client: Response
    end
    
    alt JWT Token Authentication
        Client->>Endpoint: POST /token/login + Basic Auth
        Endpoint->>Auth: create_token(identity, secret)
        Auth-->>Client: access_token + refresh_token
        
        Client->>Endpoint: Request + Bearer Token
        Endpoint->>Auth: get_user_from_token(token, secret)
        Auth-->>Endpoint: username or 401
        Endpoint->>Client: Response
    end
    
    alt WebSocket Authentication
        Client->>Endpoint: WS /message/ws?token=ws_token
        Endpoint->>Auth: validate_ws_token()
        alt Valid ws_token or JWT
            Auth-->>Client: WebSocket Connected
        else Invalid
            Auth-->>Client: WebSocketDisconnect
        end
    end
```

**Sources**: [freqtrade/rpc/api_server/api_auth.py](), [tests/rpc/test_rpc_apiserver.py:206-213]()

### Authentication Methods

The API server supports three authentication methods:

**1. Basic Authentication**: Standard HTTP Basic Auth using `username` and `password` from configuration. Used for initial access and token generation [tests/rpc/test_rpc_apiserver.py:100-111]().

**2. JWT Token Authentication**: After obtaining tokens via `/token/login`, clients use Bearer tokens for subsequent requests. Token creation and validation occur in [freqtrade/rpc/api_server/api_auth.py:38]().

**3. WebSocket Token Authentication**: WebSocket connections accept either the `ws_token` from configuration or a valid JWT access token as a query parameter [freqtrade/rpc/api_server/api_ws.py]().

**Public Endpoints**: The `/ping` endpoint on `router_public` requires no authentication and can be used for health checks [freqtrade/rpc/api_server/api_v1.py:83-90]().

**Sources**: [freqtrade/rpc/api_server/api_auth.py:38](), [tests/rpc/test_rpc_apiserver.py:100-111](), [freqtrade/rpc/api_server/api_v1.py:83-90]()

## REST API Endpoints

### Endpoint Organization

The API is organized into functional groups, with the current version being **2.50** [freqtrade/rpc/api_server/api_v1.py:75]().

| Endpoint | Method | Description | Response Schema |
|----------|--------|-------------|-----------------|
| `/ping` | GET | Health check (public) | `Ping` |
| `/version` | GET | Bot version | `Version` |
| `/show_config` | GET | Configuration details | `ShowConfig` |
| `/balance` | GET | Account balances | `Balances` |
| `/status` | GET | List all open trades | `list[TradeSchema]` |
| `/trades` | GET | Trade history | `list[TradeSchema]` |
| `/profit` | GET | Profit statistics | `Profit` |
| `/start` | POST | Start the bot | `StatusMsg` |
| `/stop` | POST | Stop the bot | `StatusMsg` |
| `/forceenter` | POST | Force entry | `StatusMsg` |
| `/forceexit` | POST | Force exit | `StatusMsg` |

**Sources**: [freqtrade/rpc/api_server/api_v1.py:83-206](), [freqtrade/rpc/api_server/api_schemas.py:18-362]()

### API Schema Definitions

The API uses Pydantic models defined in [freqtrade/rpc/api_server/api_schemas.py]() for validation. Key schema classes include `TradeSchema`, `Profit`, and `Balances`.

```mermaid
classDiagram
    class BaseModel {
        <<pydantic.BaseModel>>
    }
    
    class Balances {
        +list~Balance~ currencies
        +float total
        +float value
        +str stake
    }
    
    class Profit {
        +float profit_closed_coin
        +float profit_factor
        +float winrate
        +float sharpe
    }
    
    class StatusMsg {
        +str status
    }
    
    BaseModel <|-- Balances
    BaseModel <|-- Profit
    BaseModel <|-- StatusMsg
```

**Sources**: [freqtrade/rpc/api_server/api_schemas.py:77-92](), [freqtrade/rpc/api_server/api_schemas.py:124-185](), [freqtrade/rpc/api_server/api_schemas.py:34-36]()

## WebSocket System

### WebSocket Architecture

The WebSocket system provides real-time event streaming via the `MessageStream` and `RpcMessageChannel` classes.

```mermaid
sequenceDiagram
    participant Bot as "FreqtradeBot"
    participant RPC as "RPC Manager"
    participant Channel as "RpcMessageChannel"
    participant Stream as "MessageStream"
    participant WS as "WebSocket Handler"
    participant Client
    
    Bot->>RPC: send_msg(RPCSendMsg)
    RPC->>Channel: send_msg(msg)
    Channel->>Stream: publish(msg)
    Stream->>WS: broadcast to active connections
    WS->>Client: JSON message
```

**Sources**: [freqtrade/rpc/api_server/webserver.py:104-115](), [freqtrade/rpc/api_server/ws/message_stream.py](), [freqtrade/rpc/api_server/ws/channel.py]()

### WebSocket Message Types

Messages are categorized by `RPCMessageType` [freqtrade/enums/rpcmessagetype.py](). Payloads are structured as `RPCSendMsg` [freqtrade/rpc/rpc_types.py:50]().

| Message Type | Description |
|--------------|-------------|
| `ENTRY` | Entry order placed |
| `ENTRY_FILL` | Entry order filled |
| `EXIT` | Exit order placed |
| `EXIT_FILL` | Exit order filled |
| `WHITELIST` | Whitelist update |
| `NEW_CANDLE` | New candle received |
| `STRATEGY_MSG` | Custom message from strategy |

**Sources**: [freqtrade/enums/rpcmessagetype.py](), [freqtrade/rpc/rpc_types.py:50]()

## API Client Library

### FtRestClient

The `freqtrade-client` package (available in `ft_client/`) provides the `FtRestClient` class for programmatic interaction with the bot.

```python
from freqtrade_client import FtRestClient

client = FtRestClient(
    server_url="http://127.0.0.1:8080",
    username="Freqtrader",
    password="SuperSecret1!"
)

# Example usage
print(client.ping())
print(client.status())
```

**Sources**: [ft_client/freqtrade_client/ft_rest_client.py](), [docs/rest-api.md:130-149]()

### External Message Consumer

The `ExternalMessageConsumer` class [freqtrade/rpc/external_message_consumer.py]() allows the bot to consume messages from external sources, enabling remote signal integration.

## FreqUI

FreqUI is the official web interface served by the API server [docs/freq-ui.md](). It consumes the REST endpoints for management and the WebSocket for live updates. The API server includes logic to serve FreqUI static files and handle directory fallbacks if the UI is not installed [freqtrade/rpc/api_server/webserver.py:166-187]().

## Background Tasks

Long-running operations like backtesting and data downloading are handled as background jobs [freqtrade/rpc/api_server/webserver_bgwork.py]().

```mermaid
graph LR
    subgraph "Background Work (ApiBG)"
        jobs["jobs: dict[str, dict]"]
        backtest["api_backtest.py"]
        download["api_download_data.py"]
    end
    
    API["FastAPI Endpoint"] --> jobs
    jobs --> backtest
    jobs --> download
```

**Sources**: [freqtrade/rpc/api_server/webserver_bgwork.py](), [freqtrade/rpc/api_server/api_backtest.py:46-154](), [freqtrade/rpc/api_server/api_schemas.py:38-55]()

Clients start a job via a POST request and receive a `job_id` [freqtrade/rpc/api_server/api_schemas.py:39](). They can then poll `/background/{job_id}` to get the `BackgroundTaskStatus` [freqtrade/rpc/api_server/api_schemas.py:42-50]().

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/freqai.md](docs/freqai.md)
- [freqtrade/freqai/data_drawer.py](freqtrade/freqai/data_drawer.py)
- [freqtrade/freqai/data_kitchen.py](freqtrade/freqai/data_kitchen.py)
- [freqtrade/freqai/freqai_interface.py](freqtrade/freqai/freqai_interface.py)
- [freqtrade/freqai/utils.py](freqtrade/freqai/utils.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/templates/FreqaiExampleStrategy.py](freqtrade/templates/FreqaiExampleStrategy.py)

</details>



This page documents Freqtrade's advanced trading capabilities that extend beyond basic strategy execution. These features enable sophisticated trading approaches including machine learning predictions, dynamic position sizing, custom order logic, and leveraged trading. For basic strategy development, see [Strategy Interface and Development](#2.3). For order execution fundamentals, see [Order Execution and Pricing](#2.6).

## Overview of Advanced Capabilities

Freqtrade provides four major categories of advanced features:

| Feature Category | Primary Use Case | Key Components |
|-----------------|------------------|----------------|
| **FreqAI Machine Learning** | Predictive modeling for market forecasting | `IFreqaiModel`, `FreqaiDataKitchen`, `FreqaiDataDrawer` |
| **Strategy Callbacks** | Custom trade logic and price optimization | `confirm_trade_entry`, `custom_stoploss`, `custom_exit` |
| **Position Adjustment** | Dollar-cost averaging and dynamic sizing | `adjust_trade_position`, `process_open_trade_positions` |
| **Futures Trading** | Leveraged trading with margin management | `update_funding_fees`, `update_all_liquidation_prices` |

Each feature integrates with the core `FreqtradeBot` orchestrator while maintaining clear separation of concerns through well-defined interfaces.

Sources: [freqtrade/freqtradebot.py:74-172](), [freqtrade/strategy/interface.py:52-137](), [freqtrade/freqai/freqai_interface.py:36-57]()

## FreqAI Machine Learning System

FreqAI is a sandbox for deploying robust machine learning libraries on real-time data. It automates training predictive models to generate market forecasts based on a set of input signals. For details, see [FreqAI Machine Learning System](#5.1).

### System Architecture

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["IStrategy<br/>FreqaiExampleStrategy"]
        FeatureEng["feature_engineering_*()<br/>populate_indicators()"]
    end
    
    subgraph "FreqAI Core"
        FreqAI["IFreqaiModel<br/>concrete implementation"]
        Start["start()<br/>Entry point per pair"]
        Train["train()<br/>Model training"]
        Predict["predict()<br/>Model inference"]
    end
    
    subgraph "Data Management"
        DataKitchen["FreqaiDataKitchen<br/>Non-persistent processing"]
        DataDrawer["FreqaiDataDrawer<br/>Persistent storage"]
        Pipeline["Pipeline<br/>datasieve transforms"]
    end
    
    subgraph "Persistence"
        ModelFiles["*.joblib / *.zip<br/>Trained models"]
        Metadata["global_metadata.json<br/>Model metadata"]
        HistPred["historic_predictions.pkl<br/>Prediction cache"]
        PairDict["pair_dictionary.json<br/>Model tracking"]
    end
    
    Strategy --> FeatureEng
    Strategy --> FreqAI
    
    FreqAI --> Start
    Start --> DataKitchen
    Start --> DataDrawer
    
    DataKitchen --> Pipeline
    Pipeline --> Train
    Train --> Predict
    
    DataDrawer --> ModelFiles
    DataDrawer --> Metadata
    DataDrawer --> HistPred
    DataDrawer --> PairDict
    
    Predict --> Strategy
```

**FreqAI Component Architecture**

The system follows a three-layer design:

1. **Strategy Layer**: Users define features via `feature_engineering_expand_all()`, `feature_engineering_expand_basic()`, and `feature_engineering_standard()` methods. Features are prepended with `%` to be recognized by FreqAI internals [freqtrade/templates/FreqaiExampleStrategy.py:59-59]().
2. **FreqAI Core**: The `IFreqaiModel` abstract class at [freqtrade/freqai/freqai_interface.py:36-36]() provides the training and prediction interface.
3. **Data Management**: `FreqaiDataKitchen` handles per-pair data processing (normalization, train/test splitting) [freqtrade/freqai/data_kitchen.py:32-32](). `FreqaiDataDrawer` manages persistent storage and remains persistent throughout live/dry runs [freqtrade/freqai/data_drawer.py:48-52]().

Sources: [freqtrade/freqai/freqai_interface.py:36-154](), [freqtrade/freqai/data_kitchen.py:32-178](), [freqtrade/freqai/data_drawer.py:48-108](), [freqtrade/templates/FreqaiExampleStrategy.py:14-168]()

## Strategy Callbacks and Customization

Advanced strategy customization is achieved through callbacks that allow the strategy to override default bot behavior for entry, exit, and pricing decisions. For details, see [Strategy Callbacks and Customization](#5.2).

### Lifecycle Callbacks

The `IStrategy` interface defines several optional methods that the `FreqtradeBot` calls during its loop:

- **Confirmation Callbacks**: `confirm_trade_entry()` [freqtrade/strategy/interface.py:353-387]() and `confirm_trade_exit()` [freqtrade/strategy/interface.py:389-425]() allow the strategy to veto a trade just before order placement.
- **Price Customization**: `custom_entry_price()` [freqtrade/strategy/interface.py:501-527]() and `custom_exit_price()` [freqtrade/strategy/interface.py:529-555]() enable strategies to set specific limit prices based on order book depth or other indicators.
- **Risk Management**: `custom_stoploss()` [freqtrade/strategy/interface.py:441-470]() allows for dynamic, non-linear stoploss values that can change over the life of a trade.

Sources: [freqtrade/strategy/interface.py:299-800](), [freqtrade/freqtradebot.py:653-711]()

## Position Adjustment and DCA

The position adjustment system allows strategies to increase or decrease the size of an open position, enabling Dollar-Cost Averaging (DCA) and partial profit-taking. For details, see [Position Adjustment and DCA](#5.3).

The `adjust_trade_position()` callback at [freqtrade/strategy/interface.py:649-690]() is the central hook for this feature. When `position_adjustment_enable` is set to `True` [freqtrade/strategy/interface.py:118-118](), the bot calls this method for every open trade in each loop iteration. The strategy returns a stake amount (positive to buy more, negative to sell some) or `None` to do nothing.

Sources: [freqtrade/freqtradebot.py:716-830](), [freqtrade/strategy/interface.py:649-690]()

## Futures and Margin Trading

Freqtrade supports futures-specific functionality including leverage, short selling, and funding fee tracking. For details, see [Futures and Margin Trading](#5.4).

### Futures Integration Diagram

```mermaid
graph LR
    subgraph "FreqtradeBot Core"
        FTB["FreqtradeBot"]
        Loop["Main Loop"]
        Sched["Scheduler"]
    end
    
    subgraph "Futures Maintenance"
        FF["update_funding_fees()"]
        LP["update_all_liquidation_prices()"]
        Wal["wallets.update()"]
    end
    
    subgraph "Exchange Layer"
        CCXT["Exchange (ccxt)"]
        LevTiers["leverage_tiers"]
    end
    
    FTB --> Sched
    Sched -->|30 min intervals| FF
    Sched -->|30 min intervals| LP
    Sched -->|30 min intervals| Wal
    
    FF --> CCXT
    LP --> CCXT
    FTB -->|load_leverage_tiers| LevTiers
```

When `trading_mode` is set to `FUTURES` [freqtrade/freqtradebot.py:114-114](), the bot initializes a `Scheduler` to periodically update funding fees and liquidation prices [freqtrade/freqtradebot.py:158-172](). Leverage is managed via the `leverage()` callback at [freqtrade/strategy/interface.py:766-800](), allowing the strategy to specify leverage per trade.

Sources: [freqtrade/freqtradebot.py:114-172](), [freqtrade/leverage/liquidation_price.py:46-53](), [freqtrade/strategy/interface.py:766-800]()

## Pair List Management

The `PairListManager` at [freqtrade/plugins/pairlistmanager.py]() provides a plugin-based system for dynamically selecting which pairs the bot should trade. For details, see [Pair List Management](#5.5).

Built-in handlers include:
- **StaticPairList**: A fixed list of pairs.
- **VolumePairList**: Selects top pairs by trading volume.
- **PrecisionFilter**: Removes pairs that don't meet exchange precision requirements.
- **PriceFilter**: Filters pairs based on absolute price or price change.

Sources: [freqtrade/freqtradebot.py:51-51](), [freqtrade/freqtradebot.py:126-128]()

## Protection Mechanisms

The `ProtectionManager` at [freqtrade/plugins/protectionmanager.py]() implements a guard system to stop the bot from trading under specific conditions, such as high drawdown or a series of losing trades. For details, see [Protection Mechanisms](#5.6).

Protections are defined in the strategy via the `protections` list [freqtrade/strategy/interface.py:131-131](). Common protections include `StoplossGuard`, `MaxDrawdownProtection`, and `CooldownPeriod`.

Sources: [freqtrade/freqtradebot.py:52-52](), [freqtrade/strategy/interface.py:131-131]()

## Plotting and Data Analysis

Freqtrade includes a comprehensive plotting system for strategy visualization and backtesting result analysis. For details, see [Plotting and Data Analysis](#5.7).

Strategies can define a `plot_config` [freqtrade/strategy/interface.py:145-145]() to specify which indicators and signals should be rendered on charts. The system supports generating interactive HTML charts that combine OHLCV data, technical indicators, and trade entry/exit points.

Sources: [freqtrade/strategy/interface.py:145-145](), [freqtrade/optimize/backtesting.py:56-63]()

---

# Page: FreqAI Machine Learning System

# FreqAI Machine Learning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/freqai_algorithm-diagram.jpg](docs/assets/freqai_algorithm-diagram.jpg)
- [docs/assets/freqai_inlier-metric.jpg](docs/assets/freqai_inlier-metric.jpg)
- [docs/freqai-configuration.md](docs/freqai-configuration.md)
- [docs/freqai-developers.md](docs/freqai-developers.md)
- [docs/freqai-feature-engineering.md](docs/freqai-feature-engineering.md)
- [docs/freqai-parameter-table.md](docs/freqai-parameter-table.md)
- [docs/freqai-reinforcement-learning.md](docs/freqai-reinforcement-learning.md)
- [docs/freqai-running.md](docs/freqai-running.md)
- [docs/freqai.md](docs/freqai.md)
- [freqtrade/freqai/base_models/BaseClassifierModel.py](freqtrade/freqai/base_models/BaseClassifierModel.py)
- [freqtrade/freqai/base_models/BasePyTorchClassifier.py](freqtrade/freqai/base_models/BasePyTorchClassifier.py)
- [freqtrade/freqai/base_models/BasePyTorchRegressor.py](freqtrade/freqai/base_models/BasePyTorchRegressor.py)
- [freqtrade/freqai/base_models/BaseRegressionModel.py](freqtrade/freqai/base_models/BaseRegressionModel.py)
- [freqtrade/freqai/base_models/FreqaiMultiOutputClassifier.py](freqtrade/freqai/base_models/FreqaiMultiOutputClassifier.py)
- [freqtrade/freqai/base_models/FreqaiMultiOutputRegressor.py](freqtrade/freqai/base_models/FreqaiMultiOutputRegressor.py)
- [freqtrade/freqai/data_drawer.py](freqtrade/freqai/data_drawer.py)
- [freqtrade/freqai/data_kitchen.py](freqtrade/freqai/data_kitchen.py)
- [freqtrade/freqai/freqai_interface.py](freqtrade/freqai/freqai_interface.py)
- [freqtrade/freqai/prediction_models/LightGBMClassifier.py](freqtrade/freqai/prediction_models/LightGBMClassifier.py)
- [freqtrade/freqai/prediction_models/LightGBMClassifierMultiTarget.py](freqtrade/freqai/prediction_models/LightGBMClassifierMultiTarget.py)
- [freqtrade/freqai/prediction_models/LightGBMRegressor.py](freqtrade/freqai/prediction_models/LightGBMRegressor.py)
- [freqtrade/freqai/prediction_models/LightGBMRegressorMultiTarget.py](freqtrade/freqai/prediction_models/LightGBMRegressorMultiTarget.py)
- [freqtrade/freqai/prediction_models/SKLearnRandomForestClassifier.py](freqtrade/freqai/prediction_models/SKLearnRandomForestClassifier.py)
- [freqtrade/freqai/prediction_models/XGBoostClassifier.py](freqtrade/freqai/prediction_models/XGBoostClassifier.py)
- [freqtrade/freqai/prediction_models/XGBoostRFClassifier.py](freqtrade/freqai/prediction_models/XGBoostRFClassifier.py)
- [freqtrade/freqai/prediction_models/XGBoostRFRegressor.py](freqtrade/freqai/prediction_models/XGBoostRFRegressor.py)
- [freqtrade/freqai/prediction_models/XGBoostRegressor.py](freqtrade/freqai/prediction_models/XGBoostRegressor.py)
- [freqtrade/freqai/prediction_models/XGBoostRegressorMultiTarget.py](freqtrade/freqai/prediction_models/XGBoostRegressorMultiTarget.py)
- [freqtrade/freqai/tensorboard/__init__.py](freqtrade/freqai/tensorboard/__init__.py)
- [freqtrade/freqai/tensorboard/base_tensorboard.py](freqtrade/freqai/tensorboard/base_tensorboard.py)
- [freqtrade/freqai/tensorboard/lightgbm_callback.py](freqtrade/freqai/tensorboard/lightgbm_callback.py)
- [freqtrade/freqai/tensorboard/tensorboard.py](freqtrade/freqai/tensorboard/tensorboard.py)
- [freqtrade/freqai/utils.py](freqtrade/freqai/utils.py)
- [freqtrade/persistence/wallet_history.py](freqtrade/persistence/wallet_history.py)
- [freqtrade/templates/FreqaiExampleStrategy.py](freqtrade/templates/FreqaiExampleStrategy.py)
- [freqtrade/wallets.py](freqtrade/wallets.py)
- [tests/freqai/conftest.py](tests/freqai/conftest.py)
- [tests/freqai/test_freqai_backtesting.py](tests/freqai/test_freqai_backtesting.py)
- [tests/freqai/test_freqai_datadrawer.py](tests/freqai/test_freqai_datadrawer.py)
- [tests/freqai/test_freqai_datakitchen.py](tests/freqai/test_freqai_datakitchen.py)
- [tests/freqai/test_freqai_interface.py](tests/freqai/test_freqai_interface.py)
- [tests/test_wallets.py](tests/test_wallets.py)

</details>



## Purpose and Scope

FreqAI is an integrated machine learning system within Freqtrade that enables automated training and prediction of trading signals using custom features. This document covers the core architecture, data flow, and components of the FreqAI system. For information about configuration parameters, see the FreqAI documentation. For strategy development with FreqAI features, see [Strategy Interface and Development](#2.3).

The FreqAI system provides:
- Automated model training and retraining during live/dry-run operations [freqtrade/freqai/freqai_interface.py:14-26]()
- Feature engineering pipelines with data preprocessing and outlier detection [freqtrade/freqai/freqai_interface.py:532-565]()
- Backtesting with realistic training window simulations [freqtrade/freqai/freqai_interface.py:273-404]()
- Model persistence and storage management [freqtrade/freqai/data_drawer.py:504-552]()
- Support for multiple ML frameworks including LightGBM, XGBoost, PyTorch, and Reinforcement Learning [tests/freqai/test_freqai_interface.py:39-53]()

For details on the Reinforcement Learning extension, see [FreqAI Reinforcement Learning](#5.1.1).

---

## System Architecture

The FreqAI system consists of three primary components that work together to manage the complete ML lifecycle:

### Architecture Diagram: Code Entity Association
```mermaid
graph TB
    subgraph StrategyLayer["Strategy Layer (Natural Language Space)"]
        Strategy["IStrategy (Code Entity)<br/>freqtrade/strategy/interface.py"]
        FeatureEng["feature_engineering_expand_all()<br/>feature_engineering_expand_basic()"]
        SetTargets["set_freqai_targets()"]
    end
    
    subgraph FreqAICore["FreqAI Core (Code Entity Space)"]
        IFreqaiModel["IFreqaiModel (Abstract Base Class)<br/>freqai_interface.py"]
        StartMethod["IFreqaiModel.start()"]
        ExtractTrain["IFreqaiModel.extract_data_and_train_model()"]
    end
    
    subgraph DataMgmt["Data Management (Code Entity Space)"]
        DataKitchen["FreqaiDataKitchen (Pair-level logic)<br/>data_kitchen.py"]
        DataDrawer["FreqaiDataDrawer (Global persistence)<br/>data_drawer.py"]
        Pipeline["datasieve.Pipeline (Preprocessing)"]
    end
    
    subgraph Storage["Storage Space"]
        ModelsDir["user_data/models/{identifier}/"]
        PairDict["pair_dictionary.json"]
        HistPred["historic_predictions.pkl"]
    end
    
    Strategy -->|"calls"| StartMethod
    StartMethod --> IFreqaiModel
    IFreqaiModel -->|"uses"| DataKitchen
    IFreqaiModel -->|"attribute: self.dd"| DataDrawer
    DataKitchen -->|"manages"| Pipeline
    DataDrawer -->|"writes to"| ModelsDir
    DataDrawer -->|"writes to"| PairDict
```
**Sources:** [freqtrade/freqai/freqai_interface.py:36-172](), [freqtrade/freqai/data_kitchen.py:32-63](), [freqtrade/freqai/data_drawer.py:48-108]()

---

## Core Components

### IFreqaiModel
The `IFreqaiModel` class is the abstract base class for all FreqAI prediction models [freqtrade/freqai/freqai_interface.py:36](). It orchestrates the complete training and prediction workflow, including the background training thread management [freqtrade/freqai/freqai_interface.py:213-268]().

**Key Attributes:**
- `dd`: `FreqaiDataDrawer` instance for persistent storage [freqtrade/freqai/freqai_interface.py:77]().
- `dk`: `FreqaiDataKitchen` instance for pair-specific data handling [freqtrade/freqai/freqai_interface.py:148]().
- `train_queue`: A `deque` prioritizing pairs for training [freqtrade/freqai/freqai_interface.py:94]().

**Sources:** [freqtrade/freqai/freqai_interface.py:59-119]()

### FreqaiDataKitchen
The `FreqaiDataKitchen` handles data analysis, cleaning, and splitting for a single pair [freqtrade/freqai/data_kitchen.py:32-38](). It is reinstantiated for each coin every time the model needs training or inference.

**Key Methods:**
- `make_train_test_datasets()`: Splits filtered data into training and test sets [freqtrade/freqai/data_kitchen.py:123-178]().
- `set_paths()`: Configures file paths for specific pair/timestamp models [freqtrade/freqai/data_kitchen.py:108-121]().

**Sources:** [freqtrade/freqai/data_kitchen.py:58-106]()

### FreqaiDataDrawer
The `FreqaiDataDrawer` is a persistent object that holds pair models and metadata in memory for rapid inferencing and saving/loading to disk [freqtrade/freqai/data_drawer.py:48-52]().

**Key Responsibilities:**
- `update_metric_tracker()`: Tracks CPU load and training timings [freqtrade/freqai/data_drawer.py:110-124]().
- `load_drawer_from_disk()`: Recovers model metadata from `pair_dictionary.json` [freqtrade/freqai/data_drawer.py:147-159]().

**Sources:** [freqtrade/freqai/data_drawer.py:72-108]()

---

## Data Pipelines and Preprocessing

FreqAI uses `datasieve` to build robust data pipelines [freqtrade/freqai/freqai_interface.py:10-18]().

### Preprocessing Flow Association
```mermaid
graph LR
    subgraph DataSieve["datasieve.pipeline.Pipeline"]
        VarThresh["ds.VarianceThreshold<br/>Remove constant features"]
        Scaler["SKLearnWrapper(MinMaxScaler)<br/>Normalization"]
        PCA["ds.PCA<br/>Dimensionality Reduction"]
        SVM["ds.SVMOutlierExtractor<br/>Outlier Removal"]
        DI["ds.DissimilarityIndex<br/>Inlier Detection"]
    end
    
    Features["Strategy Features (%)"] --> VarThresh
    VarThresh --> Scaler
    Scaler --> PCA
    PCA --> SVM
    SVM --> DI
    DI --> Final["Processed Features for Model.fit()"]
```
**Sources:** [freqtrade/freqai/freqai_interface.py:532-565](), [freqtrade/freqai/data_kitchen.py:81-82]()

---

## Strategy Integration

Users connect their strategies to FreqAI by defining features and targets.

### Feature Engineering Convention
- **Features**: Must be prepended with `%` (e.g., `dataframe["%-rsi"]`) [freqtrade/templates/FreqaiExampleStrategy.py:59]().
- **Targets (Labels)**: Must be prepended with `&` (e.g., `dataframe["&-target"]`) [freqtrade/templates/FreqaiExampleStrategy.py:206]().
- **Raw Data**: RL models require OHLCV prepended with `%-raw_` [docs/freqai-reinforcement-learning.md:62-69]().

### Strategy Methods
- `feature_engineering_expand_all()`: Automatically expands features across periods, timeframes, and correlated pairs [freqtrade/templates/FreqaiExampleStrategy.py:47-57]().
- `feature_engineering_standard()`: Final function for custom exotic feature extractions [freqtrade/templates/FreqaiExampleStrategy.py:142-154]().

**Sources:** [freqtrade/templates/FreqaiExampleStrategy.py:104-140](), [docs/freqai.md:44-50]()

---

## Model Training and Persistence

### Training Logic
- **Live/Dry Mode**: Uses `_start_scanning()` to run retraining in a separate thread [freqtrade/freqai/freqai_interface.py:213-268]().
- **Backtesting**: Emulates self-adaptive training using a sliding window approach defined by `train_period_days` and `backtest_period_days` [freqtrade/freqai/freqai_interface.py:152-154]().

### Persistence Structure
Models and metadata are stored in the `user_data/models/` directory:
- `{identifier}/pair_dictionary.json`: Global metadata [freqtrade/freqai/data_drawer.py:89]().
- `{identifier}/historic_predictions.pkl`: Prediction history [freqtrade/freqai/data_drawer.py:85]().
- `sub-train-{pair}_{timestamp}/`: Specific model artifacts including `.joblib` or `.zip` files [freqtrade/freqai/data_kitchen.py:118-121]().

**Sources:** [freqtrade/freqai/data_drawer.py:504-552](), [freqtrade/freqai/utils.py:156-179]()

---

## FreqAI Configuration

Key configuration parameters within the `freqai` JSON tree:
- `train_period_days`: Width of the sliding training window [docs/freqai-parameter-table.md:13]().
- `live_retrain_hours`: Frequency of retraining during live runs [docs/freqai-parameter-table.md:16]().
- `identifier`: Unique ID for reloading specific pre-trained models [docs/freqai-parameter-table.md:15]().
- `data_kitchen_thread_count`: Threads for data processing [docs/freqai-parameter-table.md:23]().

**Sources:** [docs/freqai-parameter-table.md:7-25](), [tests/freqai/conftest.py:23-67]()

---

## Child Pages
- [FreqAI Reinforcement Learning](#5.1.1): Details on RL agents, gym environments, and stable-baselines3 integration.

---

# Page: FreqAI Reinforcement Learning

# FreqAI Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/freqai_algorithm-diagram.jpg](docs/assets/freqai_algorithm-diagram.jpg)
- [docs/assets/freqai_inlier-metric.jpg](docs/assets/freqai_inlier-metric.jpg)
- [docs/freqai-configuration.md](docs/freqai-configuration.md)
- [docs/freqai-developers.md](docs/freqai-developers.md)
- [docs/freqai-feature-engineering.md](docs/freqai-feature-engineering.md)
- [docs/freqai-parameter-table.md](docs/freqai-parameter-table.md)
- [docs/freqai-reinforcement-learning.md](docs/freqai-reinforcement-learning.md)
- [docs/freqai-running.md](docs/freqai-running.md)
- [freqtrade/freqai/RL/Base3ActionRLEnv.py](freqtrade/freqai/RL/Base3ActionRLEnv.py)
- [freqtrade/freqai/RL/Base4ActionRLEnv.py](freqtrade/freqai/RL/Base4ActionRLEnv.py)
- [freqtrade/freqai/RL/Base5ActionRLEnv.py](freqtrade/freqai/RL/Base5ActionRLEnv.py)
- [freqtrade/freqai/RL/BaseEnvironment.py](freqtrade/freqai/RL/BaseEnvironment.py)
- [freqtrade/freqai/RL/BaseReinforcementLearningModel.py](freqtrade/freqai/RL/BaseReinforcementLearningModel.py)
- [freqtrade/freqai/base_models/BasePyTorchModel.py](freqtrade/freqai/base_models/BasePyTorchModel.py)
- [freqtrade/freqai/prediction_models/PyTorchMLPClassifier.py](freqtrade/freqai/prediction_models/PyTorchMLPClassifier.py)
- [freqtrade/freqai/prediction_models/PyTorchMLPRegressor.py](freqtrade/freqai/prediction_models/PyTorchMLPRegressor.py)
- [freqtrade/freqai/prediction_models/PyTorchTransformerRegressor.py](freqtrade/freqai/prediction_models/PyTorchTransformerRegressor.py)
- [freqtrade/freqai/prediction_models/ReinforcementLearner.py](freqtrade/freqai/prediction_models/ReinforcementLearner.py)
- [freqtrade/freqai/prediction_models/ReinforcementLearner_multiproc.py](freqtrade/freqai/prediction_models/ReinforcementLearner_multiproc.py)
- [freqtrade/freqai/torch/PyTorchDataConvertor.py](freqtrade/freqai/torch/PyTorchDataConvertor.py)
- [freqtrade/freqai/torch/PyTorchMLPModel.py](freqtrade/freqai/torch/PyTorchMLPModel.py)
- [freqtrade/freqai/torch/PyTorchModelTrainer.py](freqtrade/freqai/torch/PyTorchModelTrainer.py)
- [freqtrade/freqai/torch/PyTorchTrainerInterface.py](freqtrade/freqai/torch/PyTorchTrainerInterface.py)

</details>



The Reinforcement Learning (RL) extension for FreqAI enables the training of adaptive agents that learn optimal trading policies through interaction with a simulated market environment. Unlike standard classifiers or regressors that predict fixed targets, RL agents learn to maximize a custom reward function by executing actions (Long, Short, Neutral, Exit) candle-by-candle [docs/freqai-reinforcement-learning.md:9-11]().

## System Architecture

The RL implementation is built on top of `stable-baselines3` (SB3) and `gymnasium` (formerly OpenAI Gym). It bridges the FreqAI data pipeline with RL training loops by treating the trading process as a Markov Decision Process (MDP) [docs/freqai-reinforcement-learning.md:23-24]().

### RL Data Flow and Component Mapping

The following diagram illustrates how FreqAI components map to Reinforcement Learning entities and the flow of data from the strategy to the agent.

**RL Entity Mapping**
```mermaid
graph TD
    subgraph "Freqtrade Strategy Space"
        A["IStrategy.feature_engineering_*"] -->|"%-features"| B["IFreqaiModel.train()"]
        C["IStrategy.set_freqai_targets"] -->|"&-action (neutral)"| B
    end

    subgraph "FreqAI RL Space"
        B --> D["BaseReinforcementLearningModel"]
        D --> E["BaseEnvironment (gym.Env)"]
        E -->|"Step Reward"| F["SB3 Agent (PPO/DQN/etc)"]
        F -->|"Action"| E
        E -->|"Observation (Window)"| F
    end

    subgraph "Code Entities"
        D --- D_Class["BaseReinforcementLearningModel.py"]
        E --- E_Class["BaseEnvironment.py"]
        F --- F_Lib["stable_baselines3"]
    end
```
**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:40-79](), [docs/freqai-reinforcement-learning.md:39-71]()

## Core Classes and Implementation

### BaseReinforcementLearningModel
The `BaseReinforcementLearningModel` inherits from `IFreqaiModel` and serves as the primary orchestrator for RL operations. It manages the integration with `stable-baselines3` and `sb3_contrib` [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:40-69]().

*   **Supported Models:** Includes standard SB3 models (`PPO`, `A2C`, `DQN`) and contrib models (`TRPO`, `ARS`, `RecurrentPPO`, `MaskablePPO`, `QRDQN`) [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:36-37]().
*   **Thread Management:** Automatically calculates `max_threads` based on `cpu_count` in `rl_config` to optimize environment vectorization [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:47-51]().
*   **Outlier Removal:** RL training requires continuous time-series data; therefore, standard FreqAI outlier removal methods (SVM, DBSCAN, DI_threshold) are forcibly deactivated to maintain data integrity [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:81-98]().

### Reinforcement Learning Environments
The environment defines the "rules" of the market. FreqAI provides several base environments varying by action complexity:

| Class | File | Actions | Description |
| :--- | :--- | :--- | :--- |
| `BaseEnvironment` | `BaseEnvironment.py` | N/A | Abstract base class for all FreqAI RL environments [freqtrade/freqai/RL/BaseEnvironment.py:40](). |
| `Base3ActionRLEnv` | `Base3ActionRLEnv.py` | 3 | Neutral, Long, Exit. |
| `Base4ActionRLEnv` | `Base4ActionRLEnv.py` | 4 | Neutral, Exit, Long_enter, Short_enter [freqtrade/freqai/RL/Base4ActionRLEnv.py:12-17](). |
| `Base5ActionRLEnv` | `Base5ActionRLEnv.py` | 5 | Neutral, Long_enter, Long_exit, Short_enter, Short_exit [freqtrade/freqai/RL/Base5ActionRLEnv.py:12-18](). |

**Sources:** [freqtrade/freqai/RL/BaseEnvironment.py:40-45](), [freqtrade/freqai/RL/Base5ActionRLEnv.py:20-27]()

## The RL Training Loop

The training process involves the agent stepping through a `window_size` of historical data.

**Reinforcement Learning Training Sequence**
```mermaid
sequenceDiagram
    participant DK as FreqaiDataKitchen
    participant BRLM as BaseReinforcementLearningModel
    participant ENV as MyRLEnv (gym.Env)
    participant SB3 as SB3 Model (e.g., PPO)

    DK->>BRLM: train(unfiltered_df)
    BRLM->>BRLM: build_ohlc_price_dataframes()
    BRLM->>ENV: set_train_and_eval_environments()
    BRLM->>SB3: fit(data_dictionary)
    
    loop Training Cycles
        SB3->>ENV: step(action)
        ENV->>ENV: update_unrealized_total_profit()
        ENV->>ENV: calculate_reward(action)
        ENV->>SB3: observation, reward, done, info
    end
    
    SB3-->>BRLM: trained model
    BRLM-->>DK: return model
```
**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:99-151](), [freqtrade/freqai/RL/Base5ActionRLEnv.py:32-116]()

## Customizing Rewards

Users typically interact with the RL system by overriding the `calculate_reward` method in a custom `MyRLEnv` class inside their `ReinforcementLearner` implementation [freqtrade/freqai/prediction_models/ReinforcementLearner.py:106-112]().

Key environmental attributes available for reward calculation:
*   `self._position`: Current agent position (`Long`, `Short`, `Neutral`) [freqtrade/freqai/RL/BaseEnvironment.py:144]().
*   `self.get_unrealized_profit()`: Current PnL of the open trade [freqtrade/freqai/prediction_models/ReinforcementLearner.py:132]().
*   `self._current_tick`: Current candle index in the training window [freqtrade/freqai/RL/Base5ActionRLEnv.py:45]().
*   `self._last_trade_tick`: The index when the current trade was opened [freqtrade/freqai/prediction_models/ReinforcementLearner.py:145]().

**Example Logic:**
A common pattern is to penalize invalid actions (e.g., trying to exit when no position is open) and reward realized profit while discouraging long trade durations [freqtrade/freqai/prediction_models/ReinforcementLearner.py:127-163]().

## Configuration and Setup

### Dependencies
RL requires the `torch` and `stable-baselines3` packages. These are included in the `_freqairl` Docker images or can be installed via `./setup.sh -i` by selecting the FreqAI-RL option [docs/freqai-reinforcement-learning.md:3-5]().

### Strategy Integration
Strategies must define a neutral target column `&-action` and provide raw price data in `feature_engineering_standard` for the environment to calculate PnL [docs/freqai-reinforcement-learning.md:40-69]().

```python
def set_freqai_targets(self, dataframe, **kwargs) -> DataFrame:
    dataframe["&-action"] = 0  # Neutral filler
    return dataframe

def feature_engineering_standard(self, dataframe: DataFrame, **kwargs) -> DataFrame:
    dataframe[f"%-raw_close"] = dataframe["close"]
    dataframe[f"%-raw_open"] = dataframe["open"]
    return dataframe
```
**Sources:** [docs/freqai-reinforcement-learning.md:40-69]()

### RL Configuration Parameters
Parameters are defined under the `freqai.rl_config` section of the configuration file [docs/freqai-parameter-table.md:9-12]().

| Parameter | Description |
| :--- | :--- |
| `model_type` | The SB3 algorithm to use (e.g., "PPO") [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:56](). |
| `reward_params` | Dictionary of user-defined weights for `calculate_reward` [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:52](). |
| `train_cycles` | Number of times the agent iterates over the training data [freqtrade/freqai/prediction_models/ReinforcementLearner.py:57](). |
| `add_state_info` | If true, adds trade state (profit, duration, position) to the observation tensor (Live/Dry only) [freqtrade/freqai/RL/BaseEnvironment.py:80](). |
| `net_arch` | The neural network architecture (e.g., `[128, 128]`) [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:75](). |

**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:47-79](), [freqtrade/freqai/RL/BaseEnvironment.py:78-83]()

---

# Page: Strategy Callbacks and Customization

# Strategy Callbacks and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bot-basics.md](docs/bot-basics.md)
- [docs/data-download.md](docs/data-download.md)
- [docs/deprecated.md](docs/deprecated.md)
- [docs/strategy-advanced.md](docs/strategy-advanced.md)
- [docs/strategy-callbacks.md](docs/strategy-callbacks.md)
- [docs/strategy-customization.md](docs/strategy-customization.md)
- [docs/strategy_migration.md](docs/strategy_migration.md)
- [freqtrade/commands/strategy_utils_commands.py](freqtrade/commands/strategy_utils_commands.py)
- [freqtrade/strategy/__init__.py](freqtrade/strategy/__init__.py)
- [freqtrade/strategy/informative_decorator.py](freqtrade/strategy/informative_decorator.py)
- [freqtrade/strategy/strategy_helper.py](freqtrade/strategy/strategy_helper.py)
- [freqtrade/strategy/strategy_wrapper.py](freqtrade/strategy/strategy_wrapper.py)
- [freqtrade/strategy/strategyupdater.py](freqtrade/strategy/strategyupdater.py)
- [freqtrade/templates/strategy_subtemplates/strategy_methods_advanced.j2](freqtrade/templates/strategy_subtemplates/strategy_methods_advanced.j2)
- [tests/strategy/strats/informative_decorator_strategy.py](tests/strategy/strats/informative_decorator_strategy.py)
- [tests/strategy/strats/informative_decorator_strategy_cache.py](tests/strategy/strats/informative_decorator_strategy_cache.py)
- [tests/strategy/test_strategy_helpers.py](tests/strategy/test_strategy_helpers.py)
- [tests/strategy/test_strategy_safe_wrapper.py](tests/strategy/test_strategy_safe_wrapper.py)
- [tests/test_candle_columns.py](tests/test_candle_columns.py)
- [tests/test_strategy_updater.py](tests/test_strategy_updater.py)

</details>



This page documents the strategy callback system that allows fine-grained customization of trading behavior beyond the basic signal generation methods (`populate_indicators`, `populate_entry_trend`, `populate_exit_trend`). Callbacks provide hooks into various points in the bot's execution lifecycle to implement advanced features like dynamic position sizing, custom stop losses, order price adjustments, and trade confirmation logic.

For basic strategy development concepts, see [Strategy Interface and Development](#2.3). For information about FreqAI-specific callbacks, see [FreqAI Machine Learning System](#5.1). For dollar-cost averaging and position adjustments, see [Position Adjustment and DCA](#5.3).

## Callback Overview

Strategy callbacks are optional methods defined in the `IStrategy` interface that the bot invokes at specific points during execution. While the main strategy functions should be used in a vectorized way, callbacks are called "whenever needed" [docs/strategy-callbacks.md:3-6](). As such, developers should avoid heavy calculations in callbacks to avoid delays during operations [docs/strategy-callbacks.md:5-6]().

**Key Characteristics:**

- **Optional Implementation**: Only implement callbacks that your strategy requires [docs/strategy-advanced.md:8-9]().
- **Performance Critical**: Callbacks are called frequently (per iteration or per trade); avoid heavy computations [docs/strategy-callbacks.md:5-6]().
- **State Access**: Most callbacks receive `Trade` objects, `Order` objects, and current market data [docs/strategy-callbacks.md:144-146]().
- **Return Values**: Callbacks can override default bot behavior by returning specific values like custom prices or stake amounts [docs/strategy-callbacks.md:121-124]().

### Callback Execution Lifecycle

```mermaid
graph TB
    subgraph "Lifecycle Callbacks"
        BOTSTART["bot_start()"]
        BOTLOOP["bot_loop_start()"]
    end
    
    subgraph "Entry Decision Callbacks"
        CONFIRMENTRY["confirm_trade_entry()"]
        CUSTOMENTP["custom_entry_price()"]
        ADJUSTENTP["adjust_entry_price()"]
        STAKECB["custom_stake_amount()"]
        LEVERAGE["leverage()"]
    end
    
    subgraph "Position Management Callbacks"
        ADJUSTPOS["adjust_trade_position()"]
        ORDERFILL["order_filled()"]
    end
    
    subgraph "Exit Decision Callbacks"
        CUSTOMEXIT["custom_exit()"]
        CUSTOMROI["custom_roi()"]
        CUSTOMSL["custom_stoploss()"]
        CONFIRMEXIT["confirm_trade_exit()"]
        CUSTOMEXITP["custom_exit_price()"]
    end
    
    subgraph "Timeout Callbacks"
        ENTRYTIMEOUT["check_entry_timeout()"]
        EXITTIMEOUT["check_exit_timeout()"]
    end
    
    BOTSTART --> BOTLOOP
    BOTLOOP --> STAKECB
    STAKECB --> CONFIRMENTRY
    CONFIRMENTRY --> CUSTOMENTP
    CUSTOMENTP --> ADJUSTENTP
    ADJUSTENTP --> LEVERAGE
    
    LEVERAGE --> ORDERFILL
    ORDERFILL --> ADJUSTPOS
    
    ADJUSTPOS --> CUSTOMROI
    CUSTOMROI --> CUSTOMSL
    CUSTOMSL --> CUSTOMEXIT
    CUSTOMEXIT --> CONFIRMEXIT
    CONFIRMEXIT --> CUSTOMEXITP
    
    CUSTOMENTP --> ENTRYTIMEOUT
    CUSTOMEXITP --> EXITTIMEOUT
```
Sources: [docs/bot-basics.md:36-72](), [docs/strategy-callbacks.md:8-23]()

## Lifecycle Callbacks

### bot_start()

Called once when the strategy is loaded. This can be used to perform actions that must only be performed once and runs after `dataprovider` and `wallet` are set [docs/strategy-callbacks.md:33-36]().

**Method Signature:**
```python
def bot_start(self, **kwargs) -> None:
```
[docs/strategy-callbacks.md:45-49]()

### bot_loop_start()

Called once at the start of every bot throttling iteration in dry/live mode (roughly every 5 seconds) or once per candle in backtest/hyperopt mode [docs/strategy-callbacks.md:59-62](). This is useful for pair-independent tasks like loading external data [docs/strategy-callbacks.md:63-64]().

**Method Signature:**
```python
def bot_loop_start(self, current_time: datetime, **kwargs) -> None:
```
[docs/strategy-callbacks.md:73-80]()

Sources: [docs/strategy-callbacks.md:33-86](), [docs/bot-basics.md:39-47]()

## Position Sizing and Leverage

### custom_stake_amount()

Called before entering a trade, allowing management of position size when placing a new trade [docs/strategy-callbacks.md:88-91](). Returning `0` or `None` will prevent trades from being placed [docs/strategy-callbacks.md:122-122]().

**Method Signature:**
```python
def custom_stake_amount(self, pair: str, current_time: datetime, current_rate: float,
                        proposed_stake: float, min_stake: float | None, max_stake: float,
                        leverage: float, entry_tag: str | None, side: str,
                        **kwargs) -> float:
```
[docs/strategy-callbacks.md:96-99]()

### leverage()

Determines the leverage to be used for a specific trade. This is only relevant for Margin and Futures modes [docs/bot-basics.md:68-68]().

Sources: [docs/strategy-callbacks.md:88-123](), [docs/bot-basics.md:68-69](), [docs/strategy_migration.md:37-37]()

## Custom Entry and Exit Pricing

### custom_entry_price() and custom_exit_price()

These allow defining custom order price rules. They are called to determine the price for entry and exit orders, overriding the default `entry_pricing` or `exit_pricing` configuration [docs/bot-basics.md:67-67]().

### adjust_entry_price()

Allows limit orders to follow a specific price target (e.g., a moving average) by canceling and replacing the order if the price moves [docs/strategy-advanced.md:41-66]().

Sources: [docs/strategy-callbacks.md:16-16](), [docs/strategy-advanced.md:41-66](), [docs/bot-basics.md:58-59]()

## Trade Logic Callbacks

### custom_exit()

Called for open trades every iteration until the trade is closed. It allows defining custom exit signals for individual trades based on trade data (e.g., duration or profit) [docs/strategy-callbacks.md:124-129](). Returning a string from this method is treated as an exit signal [docs/strategy-callbacks.md:134-136]().

### confirm_trade_entry() and confirm_trade_exit()

These act as final gates. `confirm_trade_entry()` is called before an entry order is placed to allow a final confirmation [docs/bot-basics.md:70-70](). `confirm_trade_exit()` is called before an exit order is placed [docs/bot-basics.md:63-63]().

### adjust_trade_position()

Used for Dollar Cost Averaging (DCA) and dynamic position sizing. It allows adding to or reducing an existing position [docs/bot-basics.md:64-64]().

Sources: [docs/strategy-callbacks.md:124-153](), [docs/bot-basics.md:60-70](), [docs/strategy_migration.md:36-36]()

## Data Customization: Informative Decorator

The `@informative` decorator allows defining indicators on timeframes or assets other than the one currently being traded [freqtrade/strategy/informative_decorator.py:70-82]().

### Informative Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space: freqtrade/strategy"
        DECORATOR["@informative decorator"]
        POPULATE["populate_indicators()"]
        MERGE["merge_informative_pair()"]
        CACHE["InformativeCache"]
    end

    subgraph "Natural Language: Data Processing"
        SIGNAL["User Strategy Code"]
        PROCESS["Indicator Calculation"]
        STORAGE["Memory Cache"]
    end

    DECORATOR -.->|Wraps| SIGNAL
    SIGNAL -->|Calls| PROCESS
    PROCESS -->|Uses| MERGE
    MERGE -->|Result| POPULATE
    POPULATE -->|Optional| CACHE
    CACHE -.->|Persists| STORAGE
```
Sources: [freqtrade/strategy/informative_decorator.py:70-134](), [freqtrade/strategy/strategy_helper.py:117-152]()

**Decorator Usage Example:**
```python
@informative('1h')
def populate_indicators_1h(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)
    return dataframe
```
[freqtrade/strategy/informative_decorator.py:85-89]()

The bot handles the merging of these dataframes automatically using `merge_informative_pair`, which prevents lookahead bias by shifting the informative data by one candle [freqtrade/strategy/strategy_helper.py:128-136]().

## Persistent Information Storage

Freqtrade allows storing custom information associated with a trade in the database using `trade.set_custom_data()` and retrieving it via `trade.get_custom_data()` [docs/strategy-advanced.md:16-18]().

| Method | Description |
| :--- | :--- |
| `set_custom_data(key, value)` | Stores a JSON-serializable value in the database for the trade [docs/strategy-advanced.md:98-98](). |
| `get_custom_data(key, default)` | Retrieves the stored value [docs/strategy-advanced.md:96-96](). |
| `get_custom_data_entry(key)` | Returns the full entry including metadata [docs/strategy-advanced.md:97-97](). |

Sources: [docs/strategy-advanced.md:14-101]()

## Strategy Migration (V2 to V3)

With the introduction of futures and short trading, several callbacks and variables were renamed to use "entry/exit" terminology instead of "buy/sell" [docs/strategy_migration.md:1-4]().

| Old Name (V2) | New Name (V3) |
| :--- | :--- |
| `populate_buy_trend` | `populate_entry_trend` [docs/strategy_migration.md:15-15]() |
| `populate_sell_trend` | `populate_exit_trend` [docs/strategy_migration.md:16-16]() |
| `custom_sell` | `custom_exit` [docs/strategy_migration.md:17-17]() |
| `check_buy_timeout` | `check_entry_timeout` [docs/strategy_migration.md:18-18]() |
| `buy_tag` | `enter_tag` [docs/strategy_migration.md:28-28]() |

Sources: [docs/strategy_migration.md:10-77](), [freqtrade/strategy/strategyupdater.py:10-26]()

---

# Page: Position Adjustment and DCA

# Position Adjustment and DCA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/persistence/migrations.py](freqtrade/persistence/migrations.py)
- [freqtrade/persistence/models.py](freqtrade/persistence/models.py)
- [freqtrade/persistence/trade_model.py](freqtrade/persistence/trade_model.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [tests/conftest_trades.py](tests/conftest_trades.py)
- [tests/optimize/test_backtesting_adjust_position.py](tests/optimize/test_backtesting_adjust_position.py)
- [tests/persistence/test_migrations.py](tests/persistence/test_migrations.py)
- [tests/persistence/test_persistence.py](tests/persistence/test_persistence.py)
- [tests/strategy/strats/hyperoptable_strategy.py](tests/strategy/strats/hyperoptable_strategy.py)
- [tests/strategy/strats/strategy_test_v2.py](tests/strategy/strats/strategy_test_v2.py)
- [tests/strategy/strats/strategy_test_v3.py](tests/strategy/strats/strategy_test_v3.py)

</details>



## Purpose and Scope

This document describes the Position Adjustment system in Freqtrade, which allows strategies to dynamically modify existing open positions by either increasing the position size (Dollar Cost Averaging / DCA) or decreasing it (partial exits). This functionality enables advanced position management beyond the initial entry.

For information about initial trade entry logic, see [Core Trading System - Order Execution and Pricing](2.6). For custom exit signals that close entire positions, see [Advanced Features - Strategy Callbacks and Customization](5.2).

---

## System Overview

Position adjustment is an optional feature that must be explicitly enabled in the strategy. When enabled, Freqtrade periodically evaluates open trades and calls the strategy's `adjust_trade_position()` callback, which can return a stake amount to either:

- **Increase the position** (positive stake amount): Add to the existing position, averaging the entry price.
- **Decrease the position** (negative stake amount): Partially exit the position, realizing profit or loss on the sold portion.

The system operates independently of the normal entry/exit signal logic and runs on every bot iteration for positions that have open or recently filled orders.

**Key Characteristics:**

| Aspect | Description |
|--------|-------------|
| Execution Frequency | Every bot iteration (~5 seconds) for qualifying trades |
| Control Flag | `position_adjustment_enable` (default: `False`) |
| Max Adjustments | Controlled by `max_entry_position_adjustment` (default: `-1` = unlimited) |
| Applies To | Open trades with filled or open orders |
| Interaction | Works alongside normal entry/exit logic |

Sources: [freqtrade/freqtradebot.py:290-293](), [freqtrade/strategy/interface.py:118-119]()

---

## Configuration and Enabling

### Strategy-Level Configuration

Position adjustment is disabled by default and must be enabled in the strategy class:

```python
class MyStrategy(IStrategy):
    position_adjustment_enable = True
    max_entry_position_adjustment = -1  # -1 for unlimited, or set a specific limit
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `position_adjustment_enable` | `bool` | `False` | Master switch for position adjustment feature |
| `max_entry_position_adjustment` | `int` | `-1` | Maximum number of position increases allowed (`-1` = unlimited) |

The `max_entry_position_adjustment` limit only applies to position increases (DCA), not to partial exits (position decreases).

Sources: [freqtrade/strategy/interface.py:118-119](), [freqtrade/freqtradebot.py:777-783]()

---

## Execution Flow

### High-Level Process Flow

```mermaid
graph TD
    Start["Bot process() iteration"] --> CheckEnabled{"position_adjustment_enable == True?"}
    CheckEnabled -->|No| End[Continue to next iteration]
    CheckEnabled -->|Yes| GetTrades["Trade.get_open_trades()"]
    
    GetTrades --> IterateTrades["For each open trade"]
    IterateTrades --> CheckOrders{"Has open/filled orders?"}
    CheckOrders -->|No| NextTrade[Next trade]
    CheckOrders -->|Yes| UpdateWallets["wallets.update(False)"]
    
    UpdateWallets --> CallCheck["check_and_call_adjust_trade_position(trade)"]
    CallCheck --> GetRates["exchange.get_rates(pair)"]
    GetRates --> CalcProfit["Calculate current_entry_profit<br/>and current_exit_profit"]
    
    CalcProfit --> GetMinMax["Get min/max stake amounts<br/>from exchange"]
    GetMinMax --> CallStrategy["strategy._adjust_trade_position_internal()"]
    
    CallStrategy --> CheckReturn{"stake_amount returned?"}
    CheckReturn -->|None| NextTrade
    CheckReturn -->|"> 0"| CheckIncrease{"> 0: Increase position"}
    CheckReturn -->|"< 0"| CheckDecrease{"< 0: Decrease position"}
    
    CheckIncrease --> CheckPaused{"state == PAUSED?"}
    CheckPaused -->|Yes| NextTrade
    CheckPaused -->|No| CheckMaxEntries{"Exceeds max_entry_position_adjustment?"}
    CheckMaxEntries -->|Yes| NextTrade
    CheckMaxEntries -->|No| ExecuteEntry["execute_entry()<br/>mode='pos_adjust'"]
    
    CheckDecrease --> CalcAmount["Calculate amount to exit<br/>using exchange precision"]
    CalcAmount --> ValidateAmount{"Amount > 0 and<br/>remaining > min_exit_stake?"}
    ValidateAmount -->|No| NextTrade
    ValidateAmount -->|Yes| ExecuteExit["execute_trade_exit()<br/>exit_type=PARTIAL_EXIT"]
    
    ExecuteEntry --> NextTrade
    ExecuteExit --> NextTrade
    NextTrade --> MoreTrades{More trades?}
    MoreTrades -->|Yes| IterateTrades
    MoreTrades -->|No| End
```

**Key Decision Points:**

1. **Position Adjustment Enabled Check** ([line 291]()): Only proceeds if `strategy.position_adjustment_enable` is `True`.
2. **Trade Qualification** ([line 724]()): Trade must have open position or open orders.
3. **State Check** ([line 772-774]()): Aborts position increase if bot is in `PAUSED` state.
4. **Max Entries Check** ([line 777-781]()): For increases, validates against `max_entry_position_adjustment`.
5. **Amount Validation** ([line 808-821]()): For decreases, ensures remaining position meets minimum stake requirements.

Sources: [freqtrade/freqtradebot.py:291-293](), [freqtrade/freqtradebot.py:716-829]()

### Detailed Call Sequence

```mermaid
sequenceDiagram
    participant Bot as FreqtradeBot
    participant Strategy as IStrategy
    participant Exchange as Exchange
    participant Wallets as Wallets
    participant Trade as Trade Object
    
    Note over Bot: Every ~5 seconds in process()
    Bot->>Bot: Check position_adjustment_enable
    Bot->>Trade: get_open_trades()
    Trade-->>Bot: List of open trades
    
    loop For each qualifying trade
        Bot->>Wallets: update(False)
        Bot->>Exchange: get_rates(pair)
        Exchange-->>Bot: current_entry_rate, current_exit_rate
        
        Bot->>Trade: calc_profit_ratio(entry_rate)
        Trade-->>Bot: current_entry_profit
        Bot->>Trade: calc_profit_ratio(exit_rate)
        Trade-->>Bot: current_exit_profit
        
        Bot->>Exchange: get_min_pair_stake_amount()
        Exchange-->>Bot: min_entry_stake, min_exit_stake
        Bot->>Exchange: get_max_pair_stake_amount()
        Exchange-->>Bot: max_entry_stake
        
        Bot->>Wallets: get_available_stake_amount()
        Wallets-->>Bot: stake_available
        
        Bot->>Strategy: _adjust_trade_position_internal(trade, rates, profits, stakes)
        Strategy->>Strategy: adjust_trade_position(trade, current_time, ...)
        Strategy-->>Bot: (stake_amount, order_tag) or (None, None)
        
        alt stake_amount > 0 (Increase Position)
            Bot->>Bot: Validate max_entry_position_adjustment
            Bot->>Bot: execute_entry(pair, stake_amount, mode='pos_adjust')
        else stake_amount < 0 (Decrease Position)
            Bot->>Bot: Calculate amount from stake_amount
            Bot->>Bot: Validate amount and remaining stake
            Bot->>Bot: execute_trade_exit(trade, amount, exit_type=PARTIAL_EXIT)
        end
    end
```

Sources: [freqtrade/freqtradebot.py:716-829]()

---

## The adjust_trade_position Callback

### Callback Signature

The `adjust_trade_position()` method is the strategy's interface to the position adjustment system. It receives comprehensive information about the current trade state and market conditions.

```python
def adjust_trade_position(
    self,
    trade: Trade,
    current_time: datetime,
    current_rate: float,
    current_profit: float,
    min_stake: float | None,
    max_stake: float,
    current_entry_rate: float,
    current_exit_rate: float,
    current_entry_profit: float,
    current_exit_profit: float,
    **kwargs
) -> tuple[float | None, str | None]:
    """
    Returns: (stake_amount, order_tag)
    - stake_amount: 
        - Positive: Amount to add to position
        - Negative: Stake value to remove from position
        - None: No adjustment
    - order_tag: Optional tag for the adjustment order
    """
```

### Parameter Details

| Parameter | Type | Description |
|-----------|------|-------------|
| `trade` | `Trade` | Trade object with full position information |
| `current_time` | `datetime` | Current timestamp (use this, not `datetime.now()`) |
| `current_rate` | `float` | Alias for `current_entry_rate` (for backwards compatibility) |
| `current_profit` | `float` | Alias for `current_entry_profit` (for backwards compatibility) |
| `min_stake` | `float \| None` | Minimum stake amount for entry (from exchange limits) |
| `max_stake` | `float` | Maximum stake amount (min of exchange limit and available balance) |
| `current_entry_rate` | `float` | Current entry price (bid for long, ask for short) |
| `current_exit_rate` | `float` | Current exit price (ask for long, bid for short) |
| `current_entry_profit` | `float` | Profit ratio if entered at `current_entry_rate` |
| `current_exit_profit` | `float` | Profit ratio if exited at `current_exit_rate` |

Sources: [freqtrade/strategy/interface.py:541-597](), [tests/strategy/strats/strategy_test_v3.py:196-209]()

---

## Position Increase (DCA - Dollar Cost Averaging)

### Mechanism

When `adjust_trade_position()` returns a positive stake amount, Freqtrade executes an additional entry order using the same entry logic as initial trades, but with `mode='pos_adjust'`:

1. **Stake Amount Returned**: Strategy returns positive float (e.g., `50.0` for $50 USD).
2. **Validation**: Checks `max_entry_position_adjustment` limit.
3. **Order Execution**: Calls `execute_entry()` with the specified stake amount [freqtrade/freqtradebot.py:785-793]().
4. **Position Update**: Trade object's `amount`, `stake_amount`, and `open_rate` are updated when order fills.

### Entry Counter

The number of successful entries is tracked in `trade.nr_of_successful_entries`, which can be used to limit adjustments. The bot-level check occurs at [freqtrade/freqtradebot.py:777-781]().

### Average Entry Price Calculation

When a position adjustment entry fills, the `Trade` object automatically recalculates the weighted average entry price. This calculation is handled by the persistence layer when the order is filled, ensuring that `trade.open_rate` reflects the new average.

Sources: [freqtrade/freqtradebot.py:771-793](), [freqtrade/persistence/trade_model.py:65-191]()

---

## Position Decrease (Partial Exit)

### Mechanism

When `adjust_trade_position()` returns a negative stake amount, Freqtrade calculates the corresponding position amount to sell and executes a partial exit:

1. **Negative Stake Returned**: Strategy returns negative float (e.g., `-30.0` to exit $30 worth).
2. **Amount Calculation**: Converts stake amount to base currency amount using precision rules [freqtrade/freqtradebot.py:796-806]().
3. **Validation**: Ensures remaining position meets minimum stake requirements [freqtrade/freqtradebot.py:808-821]().
4. **Order Execution**: Calls `execute_trade_exit()` with `exit_type=ExitType.PARTIAL_EXIT` [freqtrade/freqtradebot.py:823-829]().

### Amount Calculation Logic

The conversion from stake amount to base currency amount follows this logic:

```python
amount = self.exchange.amount_to_contract_precision(
    trade.pair,
    abs(float(FtPrecise(stake_amount) * FtPrecise(trade.amount) / FtPrecise(trade.stake_amount))),
)
```

Sources: [freqtrade/freqtradebot.py:796-806](), [freqtrade/exchange/exchange.py:42-43]()

---

## Integration with Bot Execution Loop

### Position in Main Process Loop

Position adjustment occurs at a specific point in the main `process()` loop of `FreqtradeBot`:

```mermaid
graph TD
    A["FreqtradeBot.process()"] --> B["manage_open_orders()"]
    B --> C["exit_positions()"]
    
    C --> D{"position_adjustment_enable?"}
    D -->|Yes| E["process_open_trade_positions()"]
    D -->|No| F["enter_positions()"]
    E --> F
```

**Key Ordering:**
1. Exit logic runs first (`exit_positions()`).
2. Position adjustments run second (`process_open_trade_positions()`).
3. New entries run last (`enter_positions()`).

Sources: [freqtrade/freqtradebot.py:247-301]()

### Locking and Thread Safety

Position adjustments are protected by the `_exit_lock` to prevent race conditions with force-exit commands or concurrent state changes:

```python
if self.strategy.position_adjustment_enable:
    with self._exit_lock:
        self.process_open_trade_positions()
```

Sources: [freqtrade/freqtradebot.py:284-293]()

---

## Backtesting Support

The position adjustment system is fully supported in backtesting via the `Backtesting` class.

### Backtesting Simulation

During backtesting, the engine simulates the execution of adjustment orders based on the same logic used in live trading. It tracks multiple orders per trade and reflects them in the final results.

```mermaid
graph LR
    subgraph "Backtesting Engine"
        BT["Backtesting.backtest()"] --> ADJ["_get_adjust_trade_position_signals()"]
        ADJ --> EXE["_execute_trade_exit() or _enter_trade()"]
    end
```

### Verification

Tests such as `test_backtest_position_adjustment` verify that:
1. Multiple orders are correctly associated with a single trade [tests/optimize/test_backtesting_adjust_position.py:93-94]().
2. The `open_rate` and `close_rate` are correctly calculated for adjusted positions.
3. The total `stake_amount` and realized profits are accurate [tests/optimize/test_backtesting_adjust_position.py:51-85]().

Sources: [freqtrade/optimize/backtesting.py:123-201](), [tests/optimize/test_backtesting_adjust_position.py:18-106]()

---

# Page: Futures and Margin Trading

# Futures and Margin Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.freqai](docker/Dockerfile.freqai)
- [docs/includes/pricing.md](docs/includes/pricing.md)
- [docs/leverage.md](docs/leverage.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/binance_leverage_tiers.json](freqtrade/exchange/binance_leverage_tiers.json)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/leverage/interest.py](freqtrade/leverage/interest.py)
- [freqtrade/leverage/liquidation_price.py](freqtrade/leverage/liquidation_price.py)
- [ft_client/requirements.txt](ft_client/requirements.txt)
- [requirements-freqai.txt](requirements-freqai.txt)
- [requirements-hyperopt.txt](requirements-hyperopt.txt)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/leverage/test_interest.py](tests/leverage/test_interest.py)
- [tests/leverage/test_update_liquidation_price.py](tests/leverage/test_update_liquidation_price.py)

</details>



This document describes Freqtrade's support for leveraged trading through futures and margin trading modes. It covers the configuration, execution flow, and special considerations for trading with leverage, including liquidation price management, funding fees for futures, and interest rates for margin trading.

For information about position adjustment and dollar-cost averaging strategies that can be used with leveraged trading, see [Position Adjustment and DCA](#5.3). For details on strategy development and signal generation that apply regardless of trading mode, see [2.3 Strategy Interface and Development]().

---

## Overview: Trading Modes and Margin Modes

Freqtrade supports three distinct trading modes, each with different leverage capabilities and risk characteristics.

**Trading Modes:**
- **SPOT**: Traditional spot trading without leverage (leverage = 1.0).
- **MARGIN**: Margin trading with borrowed funds from the exchange (Currently unavailable).
- **FUTURES**: Perpetual or futures contracts with leverage.

**Margin Modes** (applicable to MARGIN and FUTURES):
- **NONE**: No margin (only for SPOT mode).
- **CROSS**: Margin shared across all positions in the account.
- **ISOLATED**: Margin isolated per position.

### System Flow: Trading Mode Selection

```mermaid
graph TB
    subgraph "Configuration"
        Config["Config<br/>trading_mode<br/>margin_mode"]
    end
    
    subgraph "Trading Mode Selection"
        Spot["TradingMode.SPOT<br/>MarginMode.NONE"]
        Margin["TradingMode.MARGIN<br/>Cross/Isolated"]
        Futures["TradingMode.FUTURES<br/>Cross/Isolated"]
    end
    
    subgraph "Exchange Validation"
        Validate["validate_trading_mode_and_margin_mode"]
        SupportedPairs["_supported_trading_mode_margin_pairs"]
    end
    
    subgraph "Exchange Class Attributes"
        SpotCheck["market_is_spot"]
        MarginCheck["market_is_margin"]
        FuturesCheck["market_is_future"]
    end
    
    Config --> Validate
    Validate --> SupportedPairs
    
    Spot --> SpotCheck
    Margin --> MarginCheck
    Futures --> FuturesCheck
    
    SpotCheck --> Validate
    MarginCheck --> Validate
    FuturesCheck --> Validate
```
**Sources:** [freqtrade/exchange/exchange.py:177-180](), [freqtrade/enums.py:46-54](), [docs/leverage.md:23-90]()

The `Exchange` class initializes trading and margin modes during construction, storing them as instance attributes. Each exchange subclass defines which mode combinations it supports via `_supported_trading_mode_margin_pairs`. For example, Binance supports:

```python
_supported_trading_mode_margin_pairs: list[tuple[TradingMode, MarginMode]] = [
    (TradingMode.SPOT, MarginMode.NONE),
    (TradingMode.FUTURES, MarginMode.CROSS),
    (TradingMode.FUTURES, MarginMode.ISOLATED),
]
```
**Sources:** [freqtrade/exchange/binance.py:81-86]()

---

## Configuration

### Basic Configuration

To enable futures or margin trading, set `trading_mode` and `margin_mode` in your configuration:

```json
{
    "trading_mode": "futures",
    "margin_mode": "isolated",
    "liquidation_buffer": 0.05
}
```

**Configuration Parameters:**

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `trading_mode` | string | `spot`, `margin`, `futures` | Determines the trading mode. |
| `margin_mode` | string | `cross`, `isolated` | Margin isolation mode (required for margin/futures). |
| `liquidation_buffer` | float | 0.0 - 0.99 | Safety buffer for liquidation price (default: 0.05). |
| `futures_funding_rate` | float | optional | Override funding rate for backtesting. |

**Sources:** [docs/leverage.md:57-60](), [docs/leverage.md:107-123](), [freqtrade/exchange/exchange.py:158-161]()

### Exchange-Specific Futures Implementation

Different exchanges require specific initialization. Binance futures, for example, checks position mode settings in `additional_exchange_init` [freqtrade/exchange/binance.py:121-157]().

```mermaid
sequenceDiagram
    participant Bot as "FreqtradeBot"
    participant Ex as "Binance (Exchange)"
    participant API as "ccxt (API)"
    
    Bot->>Ex: additional_exchange_init()
    
    alt trading_mode == FUTURES and not dry_run
        Ex->>API: fapiPrivateGetPositionSideDual()
        API-->>Ex: {"dualSidePosition": bool}
        
        Ex->>API: fapiPrivateGetMultiAssetsMargin()
        API-->>Ex: {"multiAssetsMargin": bool}
        
        alt dualSidePosition == true
            Ex-->>Bot: OperationalException("Hedge Mode not supported")
        end
        
        alt multiAssetsMargin == true and margin_mode != CROSS
            Ex-->>Bot: OperationalException("Multi-Asset Mode not supported")
        end
    end
```
**Sources:** [freqtrade/exchange/binance.py:121-157]()

---

## Leverage System

### Leverage in Trades

Leverage is stored at the trade level and affects position sizing, margin requirements, and liquidation calculations. The `leverage` callback in strategies allows for dynamic leverage adjustment [docs/leverage.md:97-106]().

- **leverage**: Multiplier for position size (1.0 for spot, >1.0 for leveraged).
- **is_short**: Direction of the trade (False = long, True = short).
- **liquidation_price**: Price at which position gets liquidated.

**Sources:** [docs/leverage.md:15-21](), [freqtrade/persistence/trade_model.py:22]()

### Leverage Tiers

Exchanges impose maximum leverage limits based on position size. Freqtrade loads these tiers during initialization if `load_leverage_tiers` is True [freqtrade/exchange/exchange.py:188](). These tiers are often stored in JSON files for various exchanges.

**Data Structure (Example: Binance):**
A tier contains `minNotional`, `maxNotional`, `maintenanceMarginRate`, and `maxLeverage`.
**Sources:** [freqtrade/exchange/binance_leverage_tiers.json:2-19]()

---

## Liquidation Price Management

### Liquidation Price Calculation

Liquidation occurs when position losses exhaust the available margin. Freqtrade uses a `liquidation_buffer` to calculate an artificial liquidation price for safety.

`freqtrade_liquidation_price = liquidation_price ± (abs(open_rate - liquidation_price) * liquidation_buffer)`

**Sources:** [docs/leverage.md:107-118]()

### Stoploss vs Liquidation

Freqtrade ensures that the stoploss is always placed "before" the liquidation price to avoid liquidation fees. In Binance futures, `stoploss_blocks_assets` is set to `False` [freqtrade/exchange/binance.py:59](), meaning stoploss orders do not lock collateral.

```python
# Binance Futures stoploss configuration
_ft_has_futures: FtHas = {
    "stoploss_order_types": {"limit": "stop", "market": "stop_market"},
    "stoploss_blocks_assets": False,
    "stoploss_query_requires_stop_flag": True,
    "stop_price_type_field": "workingType",
    "stop_price_type_value_mapping": {
        PriceType.LAST: "CONTRACT_PRICE",
        PriceType.MARK: "MARK_PRICE",
    },
}
```
**Sources:** [freqtrade/exchange/binance.py:54-70]()

---

## Futures Backtesting

### Data Flow for Futures

For accurate futures backtesting, the system requires mark prices and funding rates. These are fetched and combined using `combine_funding_and_mark`.

```mermaid
graph LR
    subgraph "Data Acquisition"
        OHLCV["OHLCV Data<br/>(FUTURES)"]
        Funding["Funding Rates<br/>(FUNDING_RATE)"]
        Mark["Mark Prices<br/>(MARK)"]
    end
    
    subgraph "Exchange Logic"
        Combine["combine_funding_and_mark()"]
        CalcLiq["dry_run_liquidation_price()"]
    end
    
    subgraph "Backtesting Engine"
        BTLoop["Backtesting Loop"]
        FundingFee["_run_funding_fees()"]
        LiqCheck["Liquidation Check"]
    end
    
    OHLCV --> BTLoop
    Funding --> Combine
    Mark --> Combine
    Combine --> FundingFee
    CalcLiq --> LiqCheck
```
**Sources:** [freqtrade/exchange/exchange.py:158-161](), [freqtrade/exchange/binance.py:54-58]()

### Funding Fees Calculation

Funding fees are calculated based on the position size and the funding rate at specific intervals (usually every 8 hours). Binance implements a `funding_fee_timeframe` of `1h` for internal tracking [freqtrade/exchange/exchange.py:160]().

---

## Contract Size Handling

Futures exchanges often trade in "contracts" rather than base currency amounts. Freqtrade handles this via `order_props_in_contracts`.

| Exchange | Properties in Contracts |
|----------|-------------------------|
| Base Exchange | `["amount", "filled", "remaining"]` |
| Binance Futures | `["amount", "cost", "filled", "remaining"]` |

**Sources:** [freqtrade/exchange/exchange.py:164](), [freqtrade/exchange/binance.py:66]()

The system uses `amount_to_contracts` and `contracts_to_amount` utilities to normalize these values for the strategy and persistence layers.
**Sources:** [freqtrade/exchange/exchange_utils.py:88-90]()

---

## Exchange-Specific Implementations

### Binance
- Supports `CROSS` and `ISOLATED` margin modes for `FUTURES` [freqtrade/exchange/binance.py:81-86]().
- Uses `fapi` (Futures API) endpoints for private data [freqtrade/exchange/binance.py:129-131]().
- Mapping for proxy coins like `BNFCR` to `USDC` [freqtrade/exchange/binance.py:74-77]().

### Kraken
- Currently only explicitly supports `SPOT` with `NONE` margin in the subclass configuration [freqtrade/exchange/kraken.py:38-41]().
- Implements `_get_params` to handle leverage parameters for orders [freqtrade/exchange/kraken.py:114-134]().

**Sources:** [freqtrade/exchange/binance.py](), [freqtrade/exchange/kraken.py]()

---

# Page: Pair List Management

# Pair List Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/includes/pairlists.md](docs/includes/pairlists.md)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/AgeFilter.py](freqtrade/plugins/pairlist/AgeFilter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [freqtrade/plugins/pairlist/FullTradesFilter.py](freqtrade/plugins/pairlist/FullTradesFilter.py)
- [freqtrade/plugins/pairlist/IPairList.py](freqtrade/plugins/pairlist/IPairList.py)
- [freqtrade/plugins/pairlist/MarketCapPairList.py](freqtrade/plugins/pairlist/MarketCapPairList.py)
- [freqtrade/plugins/pairlist/OffsetFilter.py](freqtrade/plugins/pairlist/OffsetFilter.py)
- [freqtrade/plugins/pairlist/PairInformationFilter.py](freqtrade/plugins/pairlist/PairInformationFilter.py)
- [freqtrade/plugins/pairlist/PercentChangePairList.py](freqtrade/plugins/pairlist/PercentChangePairList.py)
- [freqtrade/plugins/pairlist/PerformanceFilter.py](freqtrade/plugins/pairlist/PerformanceFilter.py)
- [freqtrade/plugins/pairlist/PrecisionFilter.py](freqtrade/plugins/pairlist/PrecisionFilter.py)
- [freqtrade/plugins/pairlist/PriceFilter.py](freqtrade/plugins/pairlist/PriceFilter.py)
- [freqtrade/plugins/pairlist/ProducerPairList.py](freqtrade/plugins/pairlist/ProducerPairList.py)
- [freqtrade/plugins/pairlist/RemotePairList.py](freqtrade/plugins/pairlist/RemotePairList.py)
- [freqtrade/plugins/pairlist/ShuffleFilter.py](freqtrade/plugins/pairlist/ShuffleFilter.py)
- [freqtrade/plugins/pairlist/SpreadFilter.py](freqtrade/plugins/pairlist/SpreadFilter.py)
- [freqtrade/plugins/pairlist/StaticPairList.py](freqtrade/plugins/pairlist/StaticPairList.py)
- [freqtrade/plugins/pairlist/VolatilityFilter.py](freqtrade/plugins/pairlist/VolatilityFilter.py)
- [freqtrade/plugins/pairlist/VolumePairList.py](freqtrade/plugins/pairlist/VolumePairList.py)
- [freqtrade/plugins/pairlist/pairlist_helpers.py](freqtrade/plugins/pairlist/pairlist_helpers.py)
- [freqtrade/plugins/pairlist/rangestabilityfilter.py](freqtrade/plugins/pairlist/rangestabilityfilter.py)
- [freqtrade/plugins/pairlistmanager.py](freqtrade/plugins/pairlistmanager.py)
- [freqtrade/rpc/fiat_convert.py](freqtrade/rpc/fiat_convert.py)
- [freqtrade/util/coin_gecko.py](freqtrade/util/coin_gecko.py)
- [freqtrade/util/singleton.py](freqtrade/util/singleton.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tests/plugins/test_pairlist.py](tests/plugins/test_pairlist.py)
- [tests/plugins/test_percentchangepairlist.py](tests/plugins/test_percentchangepairlist.py)
- [tests/plugins/test_remotepairlist.py](tests/plugins/test_remotepairlist.py)
- [tests/rpc/test_fiat_convert.py](tests/rpc/test_fiat_convert.py)

</details>



The Pair List Management system in Freqtrade is a plugin-based architecture responsible for defining, filtering, and sorting the set of cryptocurrency pairs the bot is allowed to trade. This system allows for both static configurations and dynamic, data-driven pair selection based on market metrics like volume, market capitalization, or price volatility.

## System Architecture

The core of the system is the `PairListManager`, which orchestrates a chain of `IPairList` implementations. Each implementation (a "Pairlist Handler") performs a specific transformation on the list of pairs, such as generating an initial list or filtering an existing one based on specific criteria [freqtrade/plugins/pairlistmanager.py:19]().

### Data Flow and Orchestration

The `PairListManager` executes handlers in the sequence they are defined in the configuration [docs/includes/pairlists.md:9](). The output of one handler becomes the input for the next.

1.  **Initial Generation**: The first handler in the chain must be a generator (e.g., `StaticPairList`, `VolumePairList`).
2.  **Filtering/Sorting**: Subsequent handlers (e.g., `PriceFilter`, `SpreadFilter`) refine the list.
3.  **Blacklist Removal**: Pairs matching the global `pair_blacklist` or exchange-specific inactive markets are automatically removed at each step [docs/includes/pairlists.md:11]().

### Entity Relationship Diagram

The following diagram illustrates the relationship between the management classes and the provider plugins.

**PairList Component Relationships**
```mermaid
classDiagram
    class PairListManager {
        +_pairlist_handlers: List[IPairList]
        +_whitelist: List[str]
        +_blacklist: List[str]
        +refresh_pairlist()
        +verify_whitelist()
    }

    class IPairList {
        <<abstract>>
        #_exchange: Exchange
        #_config: Config
        +gen_pairlist(tickers)*
        +filter_pairlist(pairlist, tickers)*
    }

    class StaticPairList {
        +gen_pairlist()
    }

    class VolumePairList {
        +is_pairlist_generator: True
        +gen_pairlist()
    }

    class VolatilityFilter {
        +filter_pairlist()
    }

    PairListManager o-- IPairList : manages
    IPairList <|-- StaticPairList
    IPairList <|-- VolumePairList
    IPairList <|-- VolatilityFilter
    PairListManager ..> PairListResolver : uses to load
```
**Sources:** [freqtrade/plugins/pairlistmanager.py:19](), [freqtrade/plugins/pairlist/IPairList.py:71-75](), [freqtrade/plugins/pairlist/VolumePairList.py:25-26](), [freqtrade/plugins/pairlist/VolatilityFilter.py:22]()

---

## PairList Providers (Generators)

Generators are handlers that can produce an initial list of pairs. They typically occupy the first position in the `pairlists` configuration array.

### StaticPairList
The default provider. It uses the `pair_whitelist` defined in the `exchange` section of the configuration [docs/includes/pairlists.md:46-48](). It supports regex patterns (e.g., `".*/USDT"` to include all USDT pairs) [docs/includes/pairlists.md:52]().

### VolumePairList
Dynamically selects pairs based on trading volume.
- **Base Mode**: Uses 24-hour `quoteVolume` from exchange tickers [freqtrade/plugins/pairlist/VolumePairList.py:91-93]().
- **Advanced Mode**: Calculates volume over a custom lookback period using OHLCV data (Typical Price * Volume) [freqtrade/plugins/pairlist/VolumePairList.py:111-114]().
- **Configuration**: `number_assets` defines how many top pairs to return [freqtrade/plugins/pairlist/VolumePairList.py:39]().

### MarketCapPairList
Uses the CoinGecko API to filter or generate pairs based on their global market capitalization rank [freqtrade/plugins/pairlist/MarketCapPairList.py:21-81]().
- **Parameters**: `max_rank` (e.g., top 100 coins) and `categories` (e.g., "layer-1") [freqtrade/plugins/pairlist/MarketCapPairList.py:38-40]().
- **Mapping**: Uses `CryptoToFiatConverter` and `FtCoinGeckoApi` to map exchange symbols to CoinGecko IDs [freqtrade/rpc/fiat_convert.py:34-53]().

### RemotePairList
Fetches a pairlist from an external JSON endpoint or a local file [freqtrade/plugins/pairlist/RemotePairList.py:26-77]().
- **Modes**: Can `filter` the current list or `append` new pairs [freqtrade/plugins/pairlist/RemotePairList.py:41]().
- **Security**: Supports `bearer_token` for authenticated API requests [freqtrade/plugins/pairlist/RemotePairList.py:48]().

**Sources:** [freqtrade/plugins/pairlist/VolumePairList.py:25](), [freqtrade/plugins/pairlist/MarketCapPairList.py:21](), [freqtrade/plugins/pairlist/RemotePairList.py:26](), [docs/includes/pairlists.md:79-115]()

---

## PairList Filters

Filters modify the list generated by providers. They can remove pairs that don't meet specific technical or market criteria.

| Filter | Purpose | Key Parameters |
| :--- | :--- | :--- |
| **PriceFilter** | Removes pairs based on absolute price or price change. | `min_price`, `max_price`, `low_price_ratio` |
| **SpreadFilter** | Removes pairs with high bid/ask spreads. | `max_spread_ratio` |
| **AgeFilter** | Filters pairs based on how long they have been listed. | `min_days_listed`, `max_days_listed` |
| **VolatilityFilter** | Filters by price standard deviation over a lookback. | `min_volatility`, `max_volatility` |
| **RangeStabilityFilter** | Filters pairs based on the rate of change (high/low range). | `min_rate_of_change` |
| **PrecisionFilter** | Removes pairs that don't meet exchange precision requirements. | N/A |

### Implementation Detail: VolatilityFilter
The `VolatilityFilter` calculates the standard deviation of logarithmic returns over a specified `lookback_period` [freqtrade/plugins/pairlist/VolatilityFilter.py:136-142](). It uses `FtTTLCache` to prevent redundant API calls during the same bot iteration [freqtrade/plugins/pairlist/VolatilityFilter.py:38]().

**Sources:** [freqtrade/plugins/pairlist/VolatilityFilter.py:22-40](), [freqtrade/plugins/pairlist/rangestabilityfilter.py:20-30](), [docs/includes/pairlists.md:7]()

---

## Internal Logic and Data Handling

### The IPairList Base Class
All pairlist handlers inherit from `IPairList`. This abstract base class provides common utilities for logging (`log_once`), configuration validation, and lookback period resolution [freqtrade/plugins/pairlist/IPairList.py:71-98]().

**Pairlist Execution Flow**
```mermaid
sequenceDiagram
    participant P as PairListManager
    participant R as PairListResolver
    participant H as IPairList Handler
    participant E as Exchange

    P->>R: load_pairlist(method)
    R->>H: __init__(exchange, config)
    P->>P: refresh_pairlist()
    loop For each Handler
        P->>H: needstickers
        alt needstickers is True
            P->>E: get_tickers()
        end
        P->>H: gen_pairlist() / filter_pairlist()
        H->>E: refresh_ohlcv_with_cache() (if needed)
        H-->>P: Updated Pairlist
    end
    P->>P: verify_blacklist()
    P->>P: Final Whitelist Updated
```
**Sources:** [freqtrade/plugins/pairlistmanager.py:19](), [freqtrade/plugins/pairlist/IPairList.py:109-115](), [freqtrade/plugins/pairlist/VolumePairList.py:132-172]()

### Caching Mechanism
To optimize performance and avoid exchange rate limits, handlers use `FtTTLCache`. For example, `VolumePairList` defaults to a 1800s (30-minute) cache for its generated list [freqtrade/plugins/pairlist/VolumePairList.py:43-44](). The `PairListManager` also maintains a global cache of the final processed list to avoid re-processing within the same `refresh_period`.

### Backtesting Support
Handlers define their compatibility via the `SupportsBacktesting` enum [freqtrade/plugins/pairlist/IPairList.py:60-69]():
- `YES`: Fully supported in backtesting.
- `NO`: Not supported (often due to reliance on real-time ticker data).
- `BIASED`: Supported but may introduce look-ahead bias (e.g., `MarketCapPairList` using current ranks for historical dates) [freqtrade/plugins/pairlist/MarketCapPairList.py:23]().

**Sources:** [freqtrade/plugins/pairlist/IPairList.py:60-73](), [freqtrade/plugins/pairlist/VolumePairList.py:27](), [freqtrade/plugins/pairlist/RemotePairList.py:29]()

---

# Page: Protection Mechanisms

# Protection Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/includes/protections.md](docs/includes/protections.md)
- [freqtrade/plugins/protectionmanager.py](freqtrade/plugins/protectionmanager.py)
- [freqtrade/plugins/protections/cooldown_period.py](freqtrade/plugins/protections/cooldown_period.py)
- [freqtrade/plugins/protections/iprotection.py](freqtrade/plugins/protections/iprotection.py)
- [freqtrade/plugins/protections/low_profit_pairs.py](freqtrade/plugins/protections/low_profit_pairs.py)
- [freqtrade/plugins/protections/max_drawdown_protection.py](freqtrade/plugins/protections/max_drawdown_protection.py)
- [freqtrade/plugins/protections/stoploss_guard.py](freqtrade/plugins/protections/stoploss_guard.py)
- [tests/plugins/test_protections.py](tests/plugins/test_protections.py)

</details>



Protection mechanisms in Freqtrade are designed to safeguard the trading bot from adverse market conditions and strategy-specific failures. They operate by temporarily locking pairs or stopping all trading activities based on historical trade performance [docs/includes/protections.md:1-5]().

## System Architecture

The protection system is orchestrated by the `ProtectionManager`, which manages a collection of protection handlers. These handlers implement the `IProtection` interface and are evaluated during the bot's trading loop to determine if new positions should be blocked.

### Core Orchestration

The `ProtectionManager` initializes handlers using the `ProtectionResolver` and provides two primary entry points for the bot: `global_stop` and `stop_per_pair` [freqtrade/plugins/protectionmanager.py:20-32]().

#### Protection Flow Diagram
"Protection Manager Orchestration"
```mermaid
graph TD
    subgraph "ProtectionManager"
        PM["ProtectionManager"] --> GH["global_stop()"]
        PM --> PH["stop_per_pair()"]
    end

    GH --> |Iterates| H1["IProtection.global_stop()"]
    PH --> |Iterates| H2["IProtection.stop_per_pair()"]

    H1 --> |Returns| PR1["ProtectionReturn"]
    H2 --> |Returns| PR2["ProtectionReturn"]

    PR1 --> |If lock=True| PL["PairLocks.lock_pair('*')"]
    PR2 --> |If lock=True| PL2["PairLocks.lock_pair(pair)"]

    subgraph "Persistence Layer"
        PL
        PL2
    end
```
Sources: [freqtrade/plugins/protectionmanager.py:50-94](), [freqtrade/plugins/protections/iprotection.py:17-22]()

### Configuration and Validation
Protections are configured within the strategy or the configuration file under the `protections` key. The `ProtectionManager` validates these configurations to ensure mutually exclusive parameters (like `stop_duration` vs `stop_duration_candles`) are not mixed [freqtrade/plugins/protectionmanager.py:97-131]().

| Parameter | Purpose | Source |
| :--- | :--- | :--- |
| `method` | The class name of the protection to apply. | [docs/includes/protections.md:25]() |
| `stop_duration` | Duration in minutes to lock trading. | [freqtrade/plugins/protections/iprotection.py:46]() |
| `stop_duration_candles` | Duration in candles to lock trading. | [freqtrade/plugins/protections/iprotection.py:41-42]() |
| `lookback_period` | Time window in minutes to analyze past trades. | [freqtrade/plugins/protections/iprotection.py:53]() |
| `unlock_at` | Specific time (HH:MM) to release the lock. | [freqtrade/plugins/protections/iprotection.py:134-140]() |

Sources: [freqtrade/plugins/protections/iprotection.py:31-54](), [docs/includes/protections.md:21-31]()

## Available Protection Handlers

### StoplossGuard
Monitors the frequency of stoploss exits within a lookback window. If the `trade_limit` is reached with trades resulting in a profit lower than `required_profit`, it triggers a lock [freqtrade/plugins/protections/stoploss_guard.py:14-24]().

- **Exit Types Tracked:** `TRAILING_STOP_LOSS`, `STOP_LOSS`, `STOPLOSS_ON_EXCHANGE`, and `LIQUIDATION` [freqtrade/plugins/protections/stoploss_guard.py:57-63]().
- **Scope:** Supports both global stops and per-pair stops [freqtrade/plugins/protections/stoploss_guard.py:15-16]().

Sources: [freqtrade/plugins/protections/stoploss_guard.py:14-111]()

### MaxDrawdown
Stops trading if the account drawdown exceeds `max_allowed_drawdown` within the lookback period [freqtrade/plugins/protections/max_drawdown_protection.py:16-25]().

- **Calculation Modes:** 
    - `equity`: Standard peak-to-trough drawdown based on account equity [freqtrade/plugins/protections/max_drawdown_protection.py:58-81]().
    - `ratios`: Legacy mode based on cumulative profit ratios [freqtrade/plugins/protections/max_drawdown_protection.py:83-92]().
- **Scope:** Global stop only [freqtrade/plugins/protections/max_drawdown_protection.py:17-18]().

Sources: [freqtrade/plugins/protections/max_drawdown_protection.py:16-133]()

### CooldownPeriod
Enforces a waiting period after a trade is closed before a new trade can be opened for the same pair [freqtrade/plugins/protections/cooldown_period.py:12-14]().

- **Logic:** Identifies the latest closed trade for a pair and calculates the lock end time based on that trade's `close_date` [freqtrade/plugins/protections/cooldown_period.py:39-45]().
- **Scope:** Local (per-pair) stop only [freqtrade/plugins/protections/cooldown_period.py:13-14]().

Sources: [freqtrade/plugins/protections/cooldown_period.py:12-76]()

### LowProfitPairs
Locks specific pairs if their cumulative profit within the lookback window falls below `required_profit` [freqtrade/plugins/protections/low_profit_pairs.py:13-22]().

- **Logic:** Sums `close_profit` for all trades of a pair in the window; if the sum is below the threshold, the pair is locked [freqtrade/plugins/protections/low_profit_pairs.py:62-67]().
- **Scope:** Local (per-pair) stop only [freqtrade/plugins/protections/low_profit_pairs.py:14-15]().

Sources: [freqtrade/plugins/protections/low_profit_pairs.py:13-104]()

## Implementation Details

### IProtection Base Class
All protections inherit from `IProtection`, which provides shared logic for timeframe-to-minute conversions and lock time calculations [freqtrade/plugins/protections/iprotection.py:25-31]().

"Protection Class Hierarchy"
```mermaid
classDiagram
    class IProtection {
        <<abstract>>
        +has_global_stop: bool
        +has_local_stop: bool
        +global_stop(date_now, side, balance) ProtectionReturn
        +stop_per_pair(pair, date_now, side, balance) ProtectionReturn
        +calculate_lock_end(trades) datetime
    }
    class StoplossGuard {
        +global_stop()
        +stop_per_pair()
    }
    class MaxDrawdown {
        +global_stop()
    }
    class CooldownPeriod {
        +stop_per_pair()
    }
    class LowProfitPairs {
        +stop_per_pair()
    }

    IProtection <|-- StoplossGuard
    IProtection <|-- MaxDrawdown
    IProtection <|-- CooldownPeriod
    IProtection <|-- LowProfitPairs
```
Sources: [freqtrade/plugins/protections/iprotection.py:25-30](), [freqtrade/plugins/protections/stoploss_guard.py:14](), [freqtrade/plugins/protections/max_drawdown_protection.py:16](), [freqtrade/plugins/protections/cooldown_period.py:12](), [freqtrade/plugins/protections/low_profit_pairs.py:13]()

### Lock Calculation Logic
The `calculate_lock_end` method determines when a protection should expire. It finds the maximum `close_date` among the trades that triggered the protection and adds the configured `stop_duration` [freqtrade/plugins/protections/iprotection.py:124-143](). If `unlock_at` is used, it calculates the next occurrence of that specific time [freqtrade/plugins/protections/iprotection.py:134-140]().

Sources: [freqtrade/plugins/protections/iprotection.py:124-143]()

---

# Page: Plotting and Data Analysis

# Plotting and Data Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/advanced-backtesting.md](docs/advanced-backtesting.md)
- [docs/advanced-orderflow.md](docs/advanced-orderflow.md)
- [docs/data-analysis.md](docs/data-analysis.md)
- [docs/plotting.md](docs/plotting.md)
- [docs/strategy_analysis_example.md](docs/strategy_analysis_example.md)
- [freqtrade/commands/analyze_commands.py](freqtrade/commands/analyze_commands.py)
- [freqtrade/commands/pairlist_commands.py](freqtrade/commands/pairlist_commands.py)
- [freqtrade/commands/plot_commands.py](freqtrade/commands/plot_commands.py)
- [freqtrade/data/converter/orderflow.py](freqtrade/data/converter/orderflow.py)
- [freqtrade/data/entryexitanalysis.py](freqtrade/data/entryexitanalysis.py)
- [freqtrade/plot/plotting.py](freqtrade/plot/plotting.py)
- [freqtrade/templates/strategy_analysis_example.ipynb](freqtrade/templates/strategy_analysis_example.ipynb)
- [tests/data/test_btanalysis.py](tests/data/test_btanalysis.py)
- [tests/data/test_converter_orderflow.py](tests/data/test_converter_orderflow.py)
- [tests/data/test_entryexitanalysis.py](tests/data/test_entryexitanalysis.py)
- [tests/test_arguments.py](tests/test_arguments.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_plotting.py](tests/test_plotting.py)

</details>



The Freqtrade plotting and data analysis system provides a suite of tools for visualizing strategy performance, analyzing trade signals, and performing deep-dive research into market data. It encompasses CLI-based plotting via Plotly, advanced backtesting analysis for signal tagging, and a dedicated integration for Jupyter notebooks to facilitate interactive research.

## 1. Plotting System Architecture

The plotting system is primarily located in `freqtrade/plot/plotting.py` and uses the Plotly library to generate interactive HTML charts. It can visualize OHLCV data, strategy indicators, and trade execution points simultaneously.

### Data Flow for Visualization

The following diagram illustrates how data flows from historical storage and backtest results into the plotting engine.

**Plotting Data Orchestration**
```mermaid
graph TD
    subgraph "Data Sources"
        OHLCV["OHLCV Data (JSON/Feather/Parquet)"]
        BT_Results["Backtest Results (.json)"]
        DB["SQLite Database"]
    end

    subgraph "Core Plotting Logic"
        init_plot["init_plotscript()"]
        gen_candle["generate_candlestick_graph()"]
        add_ind["add_indicators()"]
        plot_trades["plot_trades()"]
    end

    OHLCV --> init_plot
    BT_Results --> init_plot
    DB --> init_plot

    init_plot -->|"Dict (ohlcv, trades, pairs)"| gen_candle
    gen_candle --> add_ind
    add_ind --> plot_trades
    plot_trades -->|"Plotly Figure"| output["HTML File / Jupyter Output"]
```
**Sources:** [freqtrade/plot/plotting.py:47-105](), [freqtrade/plot/plotting.py:108-154](), [docs/plotting.md:83-94]()

### Core Plotting Functions
*   `init_plotscript`: Initializes the environment by loading the required OHLCV data and trade history based on the provided configuration [freqtrade/plot/plotting.py:47-105]().
*   `add_indicators`: Dynamically appends user-defined indicators to specific rows in the Plotly figure [freqtrade/plot/plotting.py:108-154]().
*   `plot_trades`: Overlays trade entry (cyan circles), profitable exits (green squares), and loss-making exits (red squares) onto the price chart [freqtrade/plot/plotting.py:26-26](), [docs/plotting.md:89-91]().
*   `add_max_drawdown`: Calculates and adds markers for the maximum drawdown period [freqtrade/plot/plotting.py:177-194]().

## 2. Strategy Analysis & Signal Tagging

Advanced analysis allows developers to evaluate the performance of specific entry and exit reasons (tags) defined within the strategy. This is managed via the `backtesting-analysis` command.

### Signal Analysis Workflow
To perform signal analysis, backtesting must be run with the `--export signals` flag, which generates `.pkl` files containing the state of indicators at the moment of entry/exit [docs/advanced-backtesting.md:13-21]().

**Entity Mapping: Analysis Components**
```mermaid
graph LR
    subgraph "CLI Command Space"
        CMD_BT["freqtrade backtesting --export signals"]
        CMD_ANALYZE["freqtrade backtesting-analysis"]
    end

    subgraph "Code Entity Space"
        BT_Logic["Backtesting Class"]
        Analyze_Logic["start_analysis_entries_exits()"]
        Data_Proc["_process_candles_and_indicators()"]
        Loader["load_backtest_analysis_data()"]
    end

    CMD_BT -.-> BT_Logic
    CMD_ANALYZE -.-> Analyze_Logic
    Analyze_Logic --> Loader
    Loader --> Data_Proc
```
**Sources:** [freqtrade/data/entryexitanalysis.py:21-37](), [docs/advanced-backtesting.md:29-34](), [tests/data/test_entryexitanalysis.py:7-11]()

### Analysis Groups
The `backtesting-analysis` tool supports several grouping levels to aggregate profit metrics [docs/advanced-backtesting.md:40-45]():
*   **Group 0:** Overall winrate and profit summary by `enter_tag`.
*   **Group 1:** Profit summaries grouped by `enter_tag`.
*   **Group 2:** Grouped by both `enter_tag` and `exit_tag`.
*   **Group 5:** Grouped exclusively by `exit_reason`.

## 3. Jupyter Notebook Integration

Freqtrade provides a template notebook at `user_data/notebooks/strategy_analysis_example.ipynb` for interactive data exploration [docs/data-analysis.md:3-4]().

### Key Analysis Patterns in Notebooks
1.  **Environment Setup:** Using `Configuration.from_files([])` to initialize the bot's configuration programmatically [docs/strategy_analysis_example.md:45-57]().
2.  **Strategy Loading:** Utilizing `StrategyResolver.load_strategy(config)` to instantiate the strategy and `analyze_ticker()` to generate signals manually [docs/strategy_analysis_example.md:86-96]().
3.  **Performance Metrics:** Loading backtest statistics via `load_backtest_stats()` to inspect `market_change`, `max_drawdown`, and `results_per_pair` [docs/strategy_analysis_example.md:143-163]().
4.  **Equity Curve:** Plotting the cumulative daily profit using `plotly.express` [docs/strategy_analysis_example.md:180-198]().

**Sources:** [freqtrade/templates/strategy_analysis_example.ipynb:122-134](), [docs/strategy_analysis_example.md:1-208]()

## 4. Orderflow Analysis

For strategies utilizing trade-level granularity, Freqtrade supports orderflow visualization (volume profiles, imbalances, and cumulative delta) [freqtrade/data/converter/orderflow.py:1-3]().

### Orderflow Data Conversion
The `populate_dataframe_with_trades` function transforms raw public trade data into OHLCV-aligned orderflow metrics [freqtrade/data/converter/orderflow.py:79-90]().

| Metric | Description | Code Reference |
| :--- | :--- | :--- |
| **Volume Profile** | Distribution of volume at price levels within a candle | `trades_to_volumeprofile_with_total_delta_bid_ask` |
| **Imbalances** | Significant differences between bid and ask volume at price levels | `trades_orderflow_to_imbalances` |
| **Stacked Imbalances** | Multiple consecutive price levels showing imbalances | `stacked_imbalance` |
| **Delta** | Difference between buy and sell volume (Min/Max/Cumulative) | `deltas_per_trade_cumsum` |

**Sources:** [freqtrade/data/converter/orderflow.py:130-169]()

## 5. Configuration for Visualization

Plotting can be customized within the strategy using the `plot_config` property [docs/plotting.md:101-102]().

### plot_config Structure
This property allows for:
*   **Main Plot:** Defining indicators to overlay on candles (e.g., EMA, SAR) [docs/plotting.md:132-148]().
*   **Subplots:** Creating separate charts for oscillators like RSI or MACD [docs/plotting.md:149-160]().
*   **Area Fills:** Using `fill_to` to shade areas between two indicators, such as the Ichimoku Cloud or Bollinger Bands [freqtrade/plot/plotting.py:16-28](), [docs/plotting.md:139-145]().

**Sources:** [docs/plotting.md:121-163](), [freqtrade/plot/plotting.py:108-154]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/docker-tags/action.yml](.github/actions/docker-tags/action.yml)
- [.github/workflows/binance-lev-tier-update.yml](.github/workflows/binance-lev-tier-update.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/devcontainer-build.yml](.github/workflows/devcontainer-build.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/docker-update-readme.yml](.github/workflows/docker-update-readme.yml)
- [.github/workflows/packages-cleanup.yml](.github/workflows/packages-cleanup.yml)
- [.github/workflows/pre-commit-types-update.yml](.github/workflows/pre-commit-types-update.yml)
- [.github/workflows/pre-commit-update.yml](.github/workflows/pre-commit-update.yml)
- [.github/workflows/zizmor_action.yml](.github/workflows/zizmor_action.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



This page provides an overview of the development workflow, deployment strategies, and infrastructure used to build, test, and distribute Freqtrade. It covers local development environment setup, code quality tools, the CI/CD pipeline, Docker containerization, and PyPI distribution.

For detailed information about specific aspects:
- **Development Environment Setup**: Explain how to set up a development environment, install development dependencies, configure development tools, use devcontainers, and understand the build helper scripts. For details, see [Development Environment Setup](#6.1).
- **Testing Infrastructure**: Document the testing framework (pytest), test organization, fixtures (conftest.py), mocking strategies, exchange online tests, and running tests. For details, see [Testing Infrastructure](#6.2).
- **Code Quality and CI/CD**: Document code quality tools (pre-commit, mypy, ruff), linting, type checking, CI/CD pipeline, Docker deployment, multi-architecture builds, and release process. For details, see [Code Quality and CI/CD](#6.3).

## Development Workflow Overview

The Freqtrade project follows a structured development workflow that emphasizes code quality, automated testing, and reproducible deployments. The process begins with local development setup, progresses through automated quality checks, and culminates in distribution via Docker images and PyPI packages.

### Development to Deployment Flow

```mermaid
graph TB
    subgraph "Local Development"
        Setup["setup.sh<br/>Environment Setup"]
        VEnv[".venv/<br/>Virtual Environment"]
        Install["uv pip install -e .<br/>Editable Install"]
        
        Setup --> VEnv
        VEnv --> Install
    end
    
    subgraph "Code Quality"
        PreCommit["pre-commit<br/>.pre-commit-config.yaml"]
        Ruff["ruff<br/>Linter & Formatter"]
        Mypy["mypy<br/>Type Checker"]
        Pytest["pytest<br/>Test Runner"]
        
        PreCommit --> Ruff
        PreCommit --> Mypy
        PreCommit --> Pytest
    end
    
    subgraph "CI/CD Pipeline"
        GHActions[".github/workflows/ci.yml<br/>GitHub Actions"]
        Matrix["Matrix Tests<br/>OS × Python Version"]
        Lint["Ruff & Mypy Checks"]
        Tests["Test Suite<br/>pytest --random-order"]
        Build["Build Distributions<br/>python -m build"]
        
        GHActions --> Matrix
        Matrix --> Lint
        Matrix --> Tests
        Tests --> Build
    end
    
    subgraph "Deployment"
        Docker["Dockerfile<br/>Container Build"]
        DockerHub["Docker Hub<br/>freqtradeorg/freqtrade"]
        PyPI["PyPI<br/>pip install freqtrade"]
        
        Build --> Docker
        Build --> PyPI
        Docker --> DockerHub
    end
    
    Install --> PreCommit
    PreCommit --> GHActions
```

**Sources:** [.github/workflows/ci.yml:1-191](), [.pre-commit-config.yaml:1-75](), [pyproject.toml:1-134]()

## Development Environment

### Dependency Management

Freqtrade uses a modular requirements structure to minimize installation overhead. The core dependencies are defined in `pyproject.toml`, while development-specific tools are listed in `requirements-dev.txt`.

```mermaid
graph TB
    Dev["requirements-dev.txt<br/>Development Tools"]
    Base["requirements.txt<br/>Core Dependencies"]
    Plot["requirements-plot.txt<br/>Plotting Support"]
    Hyperopt["requirements-hyperopt.txt<br/>Optimization Tools"]
    FreqAI["requirements-freqai.txt<br/>Machine Learning"]
    FreqAIRL["requirements-freqai-rl.txt<br/>Reinforcement Learning"]
    
    Dev --> Base
    Dev --> Plot
    Dev --> Hyperopt
    Dev --> FreqAI
    Dev --> FreqAIRL
    
    Base --> Core["ccxt, SQLAlchemy,<br/>pandas, numpy,<br/>python-telegram-bot"]
    Plot --> Plotly["plotly>=4.0"]
    Hyperopt --> Optuna["optuna, scipy,<br/>scikit-learn"]
    FreqAI --> ML["lightgbm, xgboost,<br/>tensorboard"]
    FreqAIRL --> RL["torch, gymnasium,<br/>stable-baselines3"]
```

**Sources:** [requirements-dev.txt:1-36](), [pyproject.toml:31-134]()

The project leverages `uv` for high-performance dependency management and virtual environment orchestration [pyproject.toml:229-236](). Optional feature sets (e.g., `freqai`, `hyperopt`) can be installed via extra tags defined in `[project.optional-dependencies]` [pyproject.toml:80-134]().

## Code Quality Tools

Freqtrade employs multiple automated code quality tools integrated via `pre-commit` hooks and CI checks to maintain a high standard for the codebase.

### Pre-commit Configuration

```mermaid
graph TB
    subgraph "Pre-commit Hooks"
        PreCommit[".pre-commit-config.yaml"]
        
        subgraph "Local Helpers"
            Schema["extract-config-json-schema<br/>Line 9"]
        end
        
        subgraph "Linters & Formatters"
            Ruff["ruff + ruff-format<br/>Line 32"]
        end
        
        subgraph "Type Checking"
            Mypy["mypy<br/>Line 17"]
        end
        
        subgraph "Security & Audit"
            Zizmor["zizmor<br/>GHA Security<br/>Line 72"]
            Codespell["codespell<br/>Line 64"]
        end
        
        PreCommit --> Schema
        PreCommit --> Ruff
        PreCommit --> Mypy
        PreCommit --> Zizmor
        PreCommit --> Codespell
    end
```

**Sources:** [.pre-commit-config.yaml:1-75](), [pyproject.toml:237-263]()

### Tool Configuration Details

| Tool | Purpose | Configuration | Key Settings |
|------|---------|---------------|--------------|
| **ruff** | Fast Python linter and formatter | [pyproject.toml:237-263]() | line-length=100, extends select: C90, B, F, E, W, UP, I, A, TID, YTT, S, PTH, RUF, ASYNC, NPY |
| **mypy** | Static type checker | [pyproject.toml:172-182]() | ignore_missing_imports=true, sqlalchemy plugin |
| **pytest** | Test framework | [pyproject.toml:158-170]() | asyncio_mode="auto", addopts="--dist loadscope" |

**Sources:** [pyproject.toml:158-263]()

## CI/CD Pipeline

The GitHub Actions workflow orchestrates testing, building, and deployment across multiple platforms and Python versions (3.11 to 3.14).

### CI Workflow Components

The main CI workflow `ci.yml` executes the following stages:
1.  **Installation**: Uses `astral-sh/setup-uv` to install dependencies from `requirements-dev.txt` [.github/workflows/ci.yml:53-75]().
2.  **Testing**: Runs `pytest` with `random-order` and `xdist` for parallel execution [.github/workflows/ci.yml:80-83]().
3.  **Validation**: Executes `freqtrade new-strategy`, `backtesting`, and `hyperopt` commands to ensure CLI functional integrity [.github/workflows/ci.yml:138-152]().
4.  **Linting**: Runs `ruff check`, `ruff format`, and `mypy` across the codebase [.github/workflows/ci.yml:153-165]().

**Sources:** [.github/workflows/ci.yml:1-191]()

### Docker Deployment

Freqtrade utilizes multi-architecture Docker builds to support `x64`, `arm64`, and `armv7l` (Raspberry Pi) platforms.

```mermaid
graph LR
    subgraph "Docker Build Pipeline"
        Trigger["ci.yml Success"]
        BuildX64["Deploy Docker x64<br/>ubuntu-22.04"]
        BuildARM["Deploy Docker ARM64<br/>ubuntu-24.04-arm"]
        BuildPi["Build ARMHF (v7)<br/>Dockerfile.armhf"]
    end
    
    Trigger --> BuildX64
    Trigger --> BuildARM
    BuildX64 --> BuildPi
    
    BuildX64 --> Hub["Docker Hub / GHCR"]
    BuildARM --> Hub
    BuildPi --> Hub
```

**Sources:** [.github/workflows/docker-build.yml:1-165](), [.github/workflows/docker-build.yml:166-205]()

The deployment process includes specialized images for plotting (`Dockerfile.plot`), FreqAI (`Dockerfile.freqai`), and Reinforcement Learning (`Dockerfile.freqai_rl`) [.github/workflows/docker-build.yml:128-137]().

## Automation and Maintenance

The repository includes several automated maintenance workflows:
- **Pre-commit Updates**: Automatically updates hook versions via `pre-commit-update.yml` [.github/workflows/pre-commit-update.yml:1-53]().
- **Type Stub Updates**: Synchronizes `mypy` type versions when `dependabot` updates packages [.github/workflows/pre-commit-types-update.yml:1-53]().
- **Exchange Data Updates**: Periodically updates Binance leverage tiers to keep the internal JSON database current [.github/workflows/binance-lev-tier-update.yml:1-58]().
- **Documentation**: Automatically builds and deploys documentation using `mike` for versioned docs [.github/workflows/deploy-docs.yml:1-65]().

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [.github/.devcontainer/Dockerfile](.github/.devcontainer/Dockerfile)
- [.github/.devcontainer/devcontainer.json](.github/.devcontainer/devcontainer.json)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build_helpers/create_command_partials.py](build_helpers/create_command_partials.py)
- [docs/commands/freqtrade-client.md](docs/commands/freqtrade-client.md)
- [docs/developer.md](docs/developer.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [freqtrade/exceptions.py](freqtrade/exceptions.py)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tests/commands/test_startup_time.py](tests/commands/test_startup_time.py)
- [tests/test_pip_audit.py](tests/test_pip_audit.py)

</details>



This document describes the process and tools for setting up a development environment for contributing to Freqtrade. It covers the installation script, virtual environment configuration, development dependencies, code quality tools (`ruff`, `mypy`), pre-commit hooks, and the testing infrastructure.

## Setup Script Architecture

Freqtrade provides automated setup scripts that handle environment initialization across different platforms. The primary script for Linux and macOS is `setup.sh`.

### Setup Script Execution Flow

```mermaid
graph TB
    Entry["setup.sh Entry Point"]
    CheckPython["check_installed_python()"]
    CheckUV{"UV detected?"}
    Install["install()"]
    Update["update()"]
    Reset["reset()"]
    
    Entry --> CheckPython
    CheckPython --> CheckUV
    CheckUV -->|Yes| UseUV["Use uv pip<br/>PIP=uv pip"]
    CheckUV -->|No| CheckVersion["Check python3.11+"]
    CheckVersion --> CheckPip["check_installed_pip()"]
    
    Entry --> CommandSwitch{"Command Line<br/>Argument"}
    CommandSwitch -->|"--install / -i"| Install
    CommandSwitch -->|"--update / -u"| Update
    CommandSwitch -->|"--reset / -r"| Reset
    
    Install --> DetectOS{"Detect OS"}
    DetectOS -->|macOS| InstallMacOS["install_macos()"]
    DetectOS -->|Debian/Ubuntu| InstallDebian["install_debian()"]
    
    InstallMacOS --> RecreateEnv["recreate_environments()"]
    InstallDebian --> RecreateEnv
    
    RecreateEnv --> UpdateEnv["updateenv()"]
    Update --> UpdateEnv
    
    UpdateEnv --> AskDev{"Development<br/>Install?"}
    AskDev -->|Yes| DevReqs["requirements-dev.txt"]
    AskDev -->|No| SelectReqs["Select requirements"]
    
    DevReqs --> PipInstall["pip install -r requirements"]
    PipInstall --> InstallEditable["pip install -e ."]
    
    DevReqs --> PreCommit["pre-commit install"]
```

**Sources:** [docs/installation.md:150-157](), [docs/developer.md:22-37]()

### Platform Requirements

| Platform | Requirements | Recommended Method |
|----------|--------------|-------------------|
| **Linux** | Python 3.11+, git, build-essential | `./setup.sh -i` [docs/installation.md:68-77]() |
| **macOS** | Homebrew, gettext, libomp | `./setup.sh -i` [docs/installation.md:79-90]() |
| **Windows** | Python 3.11+ (64-bit), git | `.\setup.ps1` or Docker [docs/installation.md:18-25]() |
| **ARM64** | M1/M2 Mac, Oracle VM | Docker (Native not supported) [docs/installation.md:49-52]() |

**Sources:** [docs/installation.md:45-116]()

## Development Dependencies

The development dependency chain is defined in `requirements-dev.txt`, which aggregates all functional requirements and adds specialized development tools.

### Dependency Inclusion Hierarchy

```mermaid
graph TD
    DevReq["requirements-dev.txt"]
    CoreReq["requirements.txt"]
    PlotReq["requirements-plot.txt"]
    HyperoptReq["requirements-hyperopt.txt"]
    FreqAIReq["requirements-freqai.txt"]
    FreqAIRL["requirements-freqai-rl.txt"]
    DocsReq["docs/requirements-docs.txt"]
    
    DevReq --> CoreReq
    DevReq --> PlotReq
    DevReq --> HyperoptReq
    DevReq --> FreqAIReq
    DevReq --> FreqAIRL
    DevReq --> DocsReq
    
    DevReq --> Tools["Dev Tools:<br/>ruff, mypy, pytest,<br/>pre-commit, pip-audit"]
```

**Sources:** [requirements-dev.txt:1-36](), [pyproject.toml:104-134]()

### Core Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `ruff` | 0.16.4 | Fast Python linter and formatter [requirements-dev.txt:9]() |
| `mypy` | 2.3.1 | Static type checker [requirements-dev.txt:10]() |
| `pytest` | 9.1.1 | Core testing framework [requirements-dev.txt:12]() |
| `pre-commit`| 4.6.2 | Git hook manager [requirements-dev.txt:11]() |
| `pip-audit` | 2.10.1 | Dependency vulnerability scanner [requirements-dev.txt:32]() |

**Sources:** [requirements-dev.txt:9-36]()

## Devcontainer Setup

The repository includes a `.devcontainer` configuration for VSCode, allowing developers to spin up a fully configured environment using Docker without local dependency installation.

### Devcontainer Components

*   **Image**: `ghcr.io/freqtrade/freqtrade-devcontainer:latest` [ .devcontainer/devcontainer.json:3]()
*   **User**: `ftuser` (non-root) [ .devcontainer/devcontainer.json:10]()
*   **Lifecycle Commands**:
    *   `onCreateCommand`: `pip install --user -e .` [ .devcontainer/devcontainer.json:11]()
    *   `postCreateCommand`: `freqtrade create-userdir --userdir user_data/` [ .devcontainer/devcontainer.json:12]()
*   **Extensions**: Includes `ms-python.python`, `charliermarsh.ruff`, and `ms-azuretools.vscode-docker` [ .devcontainer/devcontainer.json:33-41]()

**Sources:** [.devcontainer/devcontainer.json:1-44]()

## Code Quality and Linting

Freqtrade enforces strict code quality standards through `pre-commit` hooks and `pyproject.toml` configurations.

### Pre-commit Hook Pipeline

```mermaid
graph LR
    Commit["git commit"] --> Schema["extract-config-json-schema"]
    Schema --> Mypy["mypy (Type Check)"]
    Mypy --> Ruff["ruff (Lint & Format)"]
    Ruff --> Std["Standard Hooks<br/>(whitespace, ast, debug)"]
    Std --> Spell["codespell"]
    Spell --> Zizmor["zizmor (GitHub Actions Security)"]
    Zizmor --> Success["Commit Allowed"]
```

**Sources:** [.pre-commit-config.yaml:1-75]()

### Configuration Details

*   **Ruff**: Configured with a line length of 100. It selects multiple rule sets including `Bugbear (B)`, `Pyflakes (F)`, `Isort (I)`, and `Bandit (S)` [pyproject.toml:237-263]().
*   **Mypy**: Uses specific type stubs for `scipy`, `cachetools`, and `SQLAlchemy` [pyproject.toml:172-182]().
*   **Schema Extraction**: A local hook runs `build_helpers/extract_config_json_schema.py` to ensure the JSON schema stays in sync with the codebase [.pre-commit-config.yaml:9-14]().

**Sources:** [pyproject.toml:172-269](), [.pre-commit-config.yaml:5-38]()

## Build Helper Scripts

The `build_helpers/` directory contains scripts used during the development and documentation process.

*   **`extract_config_json_schema.py`**: Generates the `config_schema.json` used for validating user configurations [.pre-commit-config.yaml:11]().
*   **`create_command_partials.py`**: Captures the help output of the `freqtrade` CLI commands to generate documentation partials [build_helpers/create_command_partials.py:20-72](). It uses the `Arguments` class to build the parser and iterate through subcommands like `trade`, `backtesting`, and `hyperopt` [build_helpers/create_command_partials.py:27-68]().

**Sources:** [build_helpers/create_command_partials.py:1-109](), [.pre-commit-config.yaml:5-15]()

## Testing Infrastructure

Freqtrade uses `pytest` for unit and integration testing.

### Test Configuration (`pyproject.toml`)

*   **Parallelism**: Uses `pytest-xdist` with `--dist loadscope` to distribute tests efficiently [pyproject.toml:112, 161]().
*   **Async Support**: `asyncio_mode = "auto"` handles the asynchronous nature of exchange interactions [pyproject.toml:163]().
*   **Coverage**: Tracked via `pytest-cov` [pyproject.toml:108]().

### Running Tests

Developers are expected to run tests locally before submitting Pull Requests:

```bash
# Run all tests
pytest

# Run a specific test file
pytest tests/test_exchange.py

# Run with coverage
pytest --cov=freqtrade tests/
```

**Sources:** [docs/developer.md:61-64](), [CONTRIBUTING.md:31-52](), [pyproject.toml:158-171]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_helpers/schema.json](build_helpers/schema.json)
- [freqtrade/config_schema/config_schema.py](freqtrade/config_schema/config_schema.py)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/exchange/krakenfutures.py](freqtrade/exchange/krakenfutures.py)
- [freqtrade/loggers/__init__.py](freqtrade/loggers/__init__.py)
- [freqtrade/loggers/buffering_handler.py](freqtrade/loggers/buffering_handler.py)
- [freqtrade/loggers/ft_rich_handler.py](freqtrade/loggers/ft_rich_handler.py)
- [freqtrade/loggers/set_log_levels.py](freqtrade/loggers/set_log_levels.py)
- [freqtrade/loggers/std_err_stream_handler.py](freqtrade/loggers/std_err_stream_handler.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/exchange/test_krakenfutures.py](tests/exchange/test_krakenfutures.py)
- [tests/exchange_online/conftest.py](tests/exchange_online/conftest.py)
- [tests/exchange_online/test_ccxt_compat.py](tests/exchange_online/test_ccxt_compat.py)
- [tests/freqtradebot/test_freqtradebot.py](tests/freqtradebot/test_freqtradebot.py)
- [tests/freqtradebot/test_integration.py](tests/freqtradebot/test_integration.py)
- [tests/freqtradebot/test_stoploss_on_exchange.py](tests/freqtradebot/test_stoploss_on_exchange.py)
- [tests/optimize/__init__.py](tests/optimize/__init__.py)
- [tests/optimize/conftest.py](tests/optimize/conftest.py)
- [tests/optimize/test_backtest_detail.py](tests/optimize/test_backtest_detail.py)
- [tests/optimize/test_backtesting.py](tests/optimize/test_backtesting.py)
- [tests/optimize/test_hyperopt.py](tests/optimize/test_hyperopt.py)
- [tests/optimize/test_hyperoptloss.py](tests/optimize/test_hyperoptloss.py)
- [tests/optimize/test_optimize_reports.py](tests/optimize/test_optimize_reports.py)
- [tests/persistence/test_trade_custom_data.py](tests/persistence/test_trade_custom_data.py)
- [tests/rpc/test_rpc_emc.py](tests/rpc/test_rpc_emc.py)
- [tests/test_log_setup.py](tests/test_log_setup.py)

</details>



This page documents Freqtrade's comprehensive testing infrastructure, including the test framework, test organization, mocking strategies, fixtures, exchange online tests, and running tests. For information about CI/CD pipelines and code quality tools, see [Code Quality and CI/CD](#6.3).

## Test Framework Overview

Freqtrade uses **pytest** as its primary testing framework. The infrastructure is designed to handle complex trading simulations, asynchronous exchange interactions, and large-scale optimization testing.

### Core Testing Dependencies

The testing stack includes several specialized plugins to handle the bot's architecture:

| Package | Purpose |
|---------|---------|
| `pytest` | Core test runner and assertion engine. |
| `pytest-asyncio` | Essential for testing `Exchange` and `Worker` async loops. |
| `pytest-mock` | Wrapper around `unittest.mock` for fixture-based mocking. |
| `pytest-xdist` | Enables parallel test execution, crucial for the large test suite. |
| `time-machine` | Used to freeze or travel in time during backtesting and strategy tests. |

### Test Configuration

Pytest is configured to handle the asynchronous nature of the bot automatically. The configuration in `pyproject.toml` sets `asyncio_mode = "auto"` and uses the `loadscope` distribution strategy for `xdist` to ensure tests sharing fixtures run on the same worker.

**Sources:** [freqtrade/exchange/exchange.py:6-15](), [tests/conftest.py:13-27]()

---

## Testing Architecture

The testing infrastructure bridges the gap between high-level trading logic and low-level exchange API calls.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Location |
|----------------|-------------|---------------|
| **Exchange Mock** | `EXMS` | [tests/conftest.py:57]() |
| **Bot Mock** | `get_patched_freqtradebot` | [tests/freqtradebot/test_freqtradebot.py:42]() |
| **Test Data Gen** | `generate_test_data` | [tests/conftest.py:172]() |
| **Log Verifier** | `log_has` / `log_has_re` | [tests/conftest.py:98-110]() |
| **Async Mock** | `AsyncMock` | [tests/exchange/test_exchange.py:7]() |

### Data Flow in Testing

Title: Test Execution and Mocking Flow
```mermaid
graph TD
    subgraph "Pytest Runner"
        A["Test Function"] --> B["Fixtures (conftest.py)"]
        B --> C["Mocking Layer (pytest-mock)"]
    end

    subgraph "Mocked Entities"
        C --> D["EXMS (Exchange Mock)"]
        C --> E["Strategy Mock"]
        C --> F["Database (SQLite in-memory)"]
    end

    subgraph "Data Providers"
        G["generate_test_data()"] --> H["Pandas DataFrame"]
        H --> A
    end

    D -- "Simulated Response" --> A
    E -- "Simulated Signals" --> A
    F -- "Trade Persistence" --> A
```
**Sources:** [tests/conftest.py:172-204](), [tests/exchange/test_exchange.py:7-52](), [tests/freqtradebot/test_freqtradebot.py:38-62]()

---

## Test Organization

Tests are strictly organized to mirror the `freqtrade/` source directory.

*   **`tests/exchange/`**: Unit tests for the exchange abstraction layer and specific exchange implementations (Binance, Kraken, etc.).
*   **`tests/optimize/`**: Tests for backtesting engines and hyperopt logic.
*   **`tests/freqtradebot/`**: Core bot orchestration and state machine tests.
*   **`tests/exchange_online/`**: Integration tests that perform real (read-only) API calls to verified exchanges.

**Sources:** [tests/exchange/test_exchange.py:1-56](), [tests/optimize/test_backtesting.py:1-41](), [tests/exchange_online/conftest.py:39-61]()

---

## Fixtures and conftest.py

The `tests/conftest.py` file is the central hub for shared test logic.

### Key Fixtures and Helpers
*   **`get_patched_exchange`**: Returns an `Exchange` instance with the `ccxt` API mocked out. [tests/exchange/test_exchange.py:123]()
*   **`generate_test_data`**: Creates synthetic OHLCV data for backtesting unit tests. [tests/conftest.py:172-204]()
*   **`log_has` / `log_has_re`**: Specialized assertions to verify that specific internal warnings or info messages were logged. [tests/conftest.py:98-110]()
*   **`patch_RPCManager`**: Mocks the communication layer (Telegram/API) to prevent side effects during bot tests. [tests/freqtradebot/test_freqtradebot.py:66-74]()

---

## Mocking Strategies

### Exchange Mocking (`EXMS`)
The most frequent mock is the Exchange class. The constant `EXMS = "freqtrade.exchange.exchange.Exchange"` is used to patch the base class methods globally.

Title: Exchange Mocking Relationship
```mermaid
graph LR
    subgraph "Real Code"
        Exchange["Exchange Class"]
        CCXT["ccxt Library"]
    end

    subgraph "Test Environment"
        MockAPI["MagicMock (api_mock)"]
        PatchedEx["get_patched_exchange()"]
    end

    PatchedEx -- "Wraps" --> MockAPI
    MockAPI -- "Replaces" --> CCXT
    PatchedEx -- "Inherits from" --> Exchange
```
**Sources:** [tests/conftest.py:57](), [tests/exchange/test_exchange.py:110-138]()

### Exception Handling Tests
Freqtrade uses specialized handlers like `ccxt_exceptionhandlers` to verify that the bot correctly handles network errors, DDoS protection, and insufficient funds.

*   **`DDosProtection`**: Verified to trigger retries. [tests/exchange/test_exchange.py:121-125]()
*   **`TemporaryError`**: Verified to trigger standard retry logic. [tests/exchange/test_exchange.py:127-131]()
*   **`OperationalException`**: Verified to cause immediate failure/stop where appropriate. [tests/exchange/test_exchange.py:133-137]()

---

## Exchange Online Tests

Unlike standard unit tests, the `exchange_online` suite interacts with live exchange endpoints. These are primarily used for `ccxt` compatibility verification.

### Configuration (`tests/exchange_online/conftest.py`)
Exchanges are defined in the `EXCHANGES` dictionary with specific requirements for pairs, stake currencies, and whether they support futures. [tests/exchange_online/conftest.py:40-61]()

### Parallel Scheduling
Because online tests are rate-limited by exchanges, Freqtrade uses a custom `FixtureScheduler` to ensure that tests for the same exchange are grouped together, preventing concurrent requests from the same IP that might trigger DDoS protection. [tests/conftest.py:78-95]()

**Sources:** [tests/exchange_online/conftest.py:13-37](), [tests/conftest.py:78-95]()

---

## Running Tests

### Standard Execution
```bash
# Run all tests
pytest

# Run tests for a specific exchange
pytest tests/exchange/test_binance.py
```

### Optimization and Backtesting Tests
Tests in `tests/optimize/` often use `BTContainer` to define specific candle patterns and verify that the backtesting engine produces the expected `ExitType` (e.g., ROI, Stoploss).

| Test Helper | Purpose | File |
|-------------|---------|------|
| `tc0` to `tc8` | Pre-defined candle scenarios (Stoploss, ROI, Trailing) | [tests/optimize/test_backtest_detail.py:23-184]() |
| `_make_backtest_conf` | Generates a minimal configuration for backtesting units | [tests/optimize/test_backtesting.py:96-108]() |

**Sources:** [tests/optimize/test_backtest_detail.py:23-184](), [tests/optimize/test_backtesting.py:145-178]()

---

# Page: Code Quality and CI/CD

# Code Quality and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/actions/docker-tags/action.yml](.github/actions/docker-tags/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/binance-lev-tier-update.yml](.github/workflows/binance-lev-tier-update.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/devcontainer-build.yml](.github/workflows/devcontainer-build.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/docker-update-readme.yml](.github/workflows/docker-update-readme.yml)
- [.github/workflows/packages-cleanup.yml](.github/workflows/packages-cleanup.yml)
- [.github/workflows/pre-commit-types-update.yml](.github/workflows/pre-commit-types-update.yml)
- [.github/workflows/pre-commit-update.yml](.github/workflows/pre-commit-update.yml)
- [.github/workflows/zizmor_action.yml](.github/workflows/zizmor_action.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/stylesheets/ft.extra.css](docs/stylesheets/ft.extra.css)
- [freqtrade/loggers/json_formatter.py](freqtrade/loggers/json_formatter.py)
- [freqtrade/plugins/pairlist/CrossMarketPairList.py](freqtrade/plugins/pairlist/CrossMarketPairList.py)
- [freqtrade/rpc/api_server/ui/favicon.ico](freqtrade/rpc/api_server/ui/favicon.ico)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This document covers the code quality tools, continuous integration, and deployment infrastructure used in Freqtrade. It details the linting, formatting, type checking, security auditing, and automated testing systems that ensure code correctness and consistency. For information about the testing infrastructure itself (pytest configuration, fixtures, mocking), see [Testing Infrastructure](#6.2). For setting up the development environment, see [Development Environment Setup](#6.1).

---

## Code Quality Tools Overview

Freqtrade employs multiple code quality tools that run both locally via pre-commit hooks and in the CI/CD pipeline. These tools ensure consistent code style, catch type errors, detect security vulnerabilities, and maintain documentation quality.

```mermaid
graph TB
    subgraph "Developer Workflow"
        DevWrite["Developer Writes Code"]
        GitCommit["git commit"]
        PreCommit["pre-commit hooks"]
        DevWrite --> GitCommit
        GitCommit --> PreCommit
    end
    
    subgraph "Pre-commit Hook Execution"
        ExtractSchema["Extract Config Schema<br/>build_helpers/extract_config_json_schema.py"]
        Mypy["mypy<br/>Type Checking"]
        Ruff["ruff + ruff-format<br/>Linting & Formatting"]
        PreCommitHooks["pre-commit-hooks<br/>end-of-file-fixer<br/>trailing-whitespace<br/>debug-statements"]
        Codespell["codespell<br/>Spell Checking"]
        Zizmor["zizmor<br/>GitHub Actions Security"]
        
        PreCommit --> ExtractSchema
        PreCommit --> Mypy
        PreCommit --> Ruff
        PreCommit --> PreCommitHooks
        PreCommit --> Codespell
        PreCommit --> Zizmor
    end
    
    subgraph "Quality Gates"
        AllPass{"All Checks<br/>Pass?"}
        CommitSucceed["Commit Succeeds"]
        CommitFail["Commit Blocked<br/>Fix Issues"]
        
        ExtractSchema --> AllPass
        Mypy --> AllPass
        Ruff --> AllPass
        PreCommitHooks --> AllPass
        Codespell --> AllPass
        Zizmor --> AllPass
        
        AllPass -->|Yes| CommitSucceed
        AllPass -->|No| CommitFail
        CommitFail --> DevWrite
    end
    
    subgraph "CI/CD Pipeline"
        Push["git push"]
        GHActions["GitHub Actions (ci.yml)"]
        RunTests["pytest Test Suite"]
        RunAudit["pip-audit Security Check"]
        BuildDocs["mkdocs Documentation Build"]
        DockerBuild["Docker Build and Deploy"]
        
        CommitSucceed --> Push
        Push --> GHActions
        GHActions --> RunTests
        GHActions --> RunAudit
        GHActions --> BuildDocs
        GHActions --> DockerBuild
    end
```

**Sources:** [.pre-commit-config.yaml:1-75](), [requirements-dev.txt:1-36](), [.github/workflows/ci.yml:1-165]()

---

## Ruff: Fast Python Linter and Formatter

Ruff is the primary linting and code formatting tool, replacing multiple legacy tools. It provides fast execution and comprehensive rule coverage.

### Configuration

The ruff configuration is defined in [pyproject.toml:237-321]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `line-length` | 100 | Maximum line length |
| `extend-exclude` | `.env`, `.venv`, `*.md` | Directories and file types to skip |
| **Enabled Rules** | | |
| `C90` | mccabe | Cyclomatic complexity checking |
| `B` | bugbear | Bug and design problem detection |
| `F` | pyflakes | Logical errors |
| `E`, `W` | pycodestyle | PEP 8 style violations |
| `UP` | pyupgrade | Python syntax modernization |
| `I` | isort | Import sorting |
| `A` | flake8-builtins | Builtin shadowing detection |
| `TID` | flake8-tidy-imports | Import statement checking |
| `YTT` | flake8-2020 | Python version misuse detection |
| `S` | flake8-bandit | Security issue detection |
| `PTH` | flake8-use-pathlib | pathlib usage enforcement |
| `RUF` | ruff-specific | Ruff-specific rules |
| `ASYNC` | flake8-async | Async/await best practices |
| `NPY` | numpy | NumPy-specific rules |

### Complexity and Per-File Overrides

```python
# Complexity limit
[tool.ruff.lint.mccabe]
max-complexity = 12

# Test files allow assert statements
[tool.ruff.lint.per-file-ignores]
"tests/**.py" = [
  "S101",  # allow assert in tests
  "S311",  # allow pseudo-random generators
  # ... other test-specific exceptions
]
```

### Pre-commit Integration

Ruff runs in two phases during pre-commit:

1. **Linting phase** (`ruff`) - Checks code for rule violations.
2. **Formatting phase** (`ruff-format`) - Auto-formats code to match the project style.

[.pre-commit-config.yaml:32-37]()

**Sources:** [pyproject.toml:237-321](), [.pre-commit-config.yaml:32-37]()

---

## Type Checking with Mypy

Freqtrade uses `mypy` as the primary enforced static type checker.

```mermaid
graph LR
    subgraph "Source Code"
        FreqtradeCore["freqtrade/**/*.py<br/>Type-annotated Code"]
        Tests["tests/**/*.py<br/>Type Checking Ignored"]
        Templates["freqtrade/templates/**/*.py<br/>attr-defined disabled"]
    end
    
    subgraph "Type Checking - Mypy"
        MypyConfig["[tool.mypy]<br/>pyproject.toml"]
        MypyPlugins["SQLAlchemy Plugin"]
        MypyStubs["Type Stubs:<br/>scipy-stubs<br/>types-cachetools<br/>types-requests<br/>types-tabulate<br/>types-python-dateutil"]
        
        MypyConfig --> MypyPlugins
        MypyConfig --> MypyStubs
    end
    
    subgraph "Execution"
        PreCommitMypy["pre-commit mypy hook"]
        CIJob["CI Mypy Job"]
        
        PreCommitMypy --> MypyConfig
        CIJob --> MypyConfig
    end
    
    FreqtradeCore --> PreCommitMypy
    Tests -.->|ignore_errors| PreCommitMypy
    Templates -.->|attr-defined disabled| PreCommitMypy
```

### Mypy Configuration

[pyproject.toml:172-195]() defines mypy settings:

```toml
[tool.mypy]
ignore_missing_imports = true
namespace_packages = false
warn_unused_ignores = true
exclude = [
    '^build_helpers\.py$',
    '^ft_client/build/.*$',
]
plugins = [
  "sqlalchemy.ext.mypy.plugin"
]

[[tool.mypy.overrides]]
module = "tests.*"
ignore_errors = true

[[tool.mypy.overrides]]
module = [
  "freqtrade.templates.*",
  "tests.strategy.strats"
]
disable_error_code = "attr-defined"
```

### Type Stub Dependencies

Required type stubs are specified in [requirements-dev.txt:25-31]():

```
scipy-stubs==1.17.1.5
types-cachetools==7.0.0.20260713
types-filelock==3.2.7
types-requests==2.33.0.20260712
types-tabulate==0.10.0.20260508
types-python-dateutil==2.9.0.20260807
```

These stubs are synchronized in [.pre-commit-config.yaml:22-28]() for the pre-commit mypy hook.

**Sources:** [pyproject.toml:172-195](), [requirements-dev.txt:25-31](), [.pre-commit-config.yaml:17-30]()

---

## Security Auditing

### pip-audit

Freqtrade uses `pip-audit` to check for known security vulnerabilities in dependencies. This is integrated into the development requirements to allow local auditing.

[requirements-dev.txt:32]():
```
pip-audit==2.10.1
```

### GitHub Actions Security (Zizmor)

The project uses `zizmor` to ensure GitHub Action workflows remain safe and follow security best practices.

[.pre-commit-config.yaml:72-75]():
```yaml
  - repo: https://github.com/woodruffw/zizmor-pre-commit
    rev: v1.30.0
    hooks:
    - id: zizmor
```

---

## CI/CD Pipeline (GitHub Actions)

Freqtrade uses several GitHub Action workflows to automate testing, building, and deployment.

### Freqtrade CI (`ci.yml`)

The main CI pipeline runs on every push and pull request to `stable`, `develop`, and `ci/*` branches.

**Key Jobs:**
- **Tests and Linting**: Executes across a matrix of OS (Ubuntu, macOS, Windows) and Python versions (3.11, 3.12, 3.13, 3.14) [.github/workflows/ci.yml:21-46]().
- **Dependency Installation**: Uses `astral-sh/setup-uv` for fast, cached dependency installation [.github/workflows/ci.yml:53-62]().
- **Validation Steps**:
    - **Ruff**: Runs both `ruff check` and `ruff format --check` [.github/workflows/ci.yml:153-160]().
    - **Mypy**: Runs static type checking on Ubuntu and macOS runners [.github/workflows/ci.yml:161-165]().
    - **Pytest**: Runs the full test suite with `pytest-xdist` for parallelism [.github/workflows/ci.yml:80-84]().
    - **Code Coverage**: Uploads coverage reports to Codecov for specific runner configurations [.github/workflows/ci.yml:85-95]().
    - **Schema Check**: Ensures `extract_config_json_schema.py` is up to date [.github/workflows/ci.yml:102-105]().

### Docker Build and Deploy (`docker-build.yml`)

Automates the creation and deployment of Docker images to Docker Hub and GitHub Container Registry (GHCR).

**Features:**
- **Multi-Architecture Builds**: Supports `x64`, `arm64` (using native ARM runners), and `armv7l` (using QEMU) [.github/workflows/docker-build.yml:35, 166, 31]().
- **Specialized Images**: Builds base images as well as variants for `plot`, `freqai`, and `freqai_rl` [.github/workflows/docker-build.yml:135-137]().
- **Caching**: Uses registry-based caching to speed up builds [.github/workflows/docker-build.yml:95, 119-120]().

### Automated Updates

- **Pre-commit Update**: Weekly auto-update of pre-commit hook versions via [.github/workflows/pre-commit-update.yml]().
- **Binance Leverage Tiers**: Weekly update of Binance leverage tiers JSON file [.github/workflows/binance-lev-tier-update.yml]().
- **Dependabot**: Daily checks for Docker, pip, and GitHub Action dependency updates [.github/dependabot.yml]().

**Sources:** [.github/workflows/ci.yml:1-187](), [.github/workflows/docker-build.yml:1-205](), [.github/workflows/pre-commit-update.yml:1-53](), [.github/workflows/binance-lev-tier-update.yml:1-58]()

---

## Deployment and Release Process

### Docker Deployment

Freqtrade publishes images to `freqtradeorg/freqtrade` on Docker Hub. The deployment job validates images by running a backtest inside the container before pushing [.github/workflows/docker-build.yml:140-144]().

### Documentation Deployment

Documentation is built using `mkdocs` and deployed using `mike` to support multiple versions (e.g., `stable`, `latest`).

[.github/workflows/deploy-docs.yml:49-61]():
```yaml
      - name: Build and push Mike
        if: ${{ github.event_name == 'push' }}
        run: |
          mike deploy ${REF_NAME} latest --push --update-aliases
```

### Multi-Architecture Support

The build system targets multiple platforms to ensure compatibility with diverse hardware, from cloud servers to Raspberry Pi devices:
- `linux/amd64` (Standard servers)
- `linux/arm64` (Apple Silicon, AWS Graviton)
- `linux/arm/v7` (Raspberry Pi 3/4)

**Sources:** [.github/workflows/docker-build.yml:31, 122, 171](), [.github/workflows/deploy-docs.yml:1-65]()

---

## Development Workflow Summary

| Task | Tool / Command | File Reference |
|------|----------------|----------------|
| **Linting** | `ruff check` | [pyproject.toml:242]() |
| **Formatting** | `ruff format` | [pyproject.toml:237]() |
| **Type Checking** | `mypy` | [pyproject.toml:172]() |
| **Testing** | `pytest` | [pyproject.toml:158]() |
| **Git Hooks** | `pre-commit` | [.pre-commit-config.yaml]() |
| **Dependencies** | `uv pip install` | [.github/workflows/ci.yml:72]() |
| **Security Audit** | `pip-audit` | [requirements-dev.txt:32]() |

**Sources:** [pyproject.toml:1-341](), [.pre-commit-config.yaml:1-75](), [requirements-dev.txt:1-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.freqai](docker/Dockerfile.freqai)
- [docs/configuration.md](docs/configuration.md)
- [docs/freqai.md](docs/freqai.md)
- [docs/includes/pricing.md](docs/includes/pricing.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [freqtrade/configuration/config_validation.py](freqtrade/configuration/config_validation.py)
- [freqtrade/configuration/deprecated_settings.py](freqtrade/configuration/deprecated_settings.py)
- [freqtrade/constants.py](freqtrade/constants.py)
- [freqtrade/enums/__init__.py](freqtrade/enums/__init__.py)
- [freqtrade/enums/marginmode.py](freqtrade/enums/marginmode.py)
- [freqtrade/enums/ordertypevalue.py](freqtrade/enums/ordertypevalue.py)
- [freqtrade/enums/pricetype.py](freqtrade/enums/pricetype.py)
- [freqtrade/enums/runmode.py](freqtrade/enums/runmode.py)
- [freqtrade/enums/signaltype.py](freqtrade/enums/signaltype.py)
- [freqtrade/enums/tradingmode.py](freqtrade/enums/tradingmode.py)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/binance_leverage_tiers.json](freqtrade/exchange/binance_leverage_tiers.json)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/freqai/data_drawer.py](freqtrade/freqai/data_drawer.py)
- [freqtrade/freqai/data_kitchen.py](freqtrade/freqai/data_kitchen.py)
- [freqtrade/freqai/freqai_interface.py](freqtrade/freqai/freqai_interface.py)
- [freqtrade/freqai/utils.py](freqtrade/freqai/utils.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/persistence/migrations.py](freqtrade/persistence/migrations.py)
- [freqtrade/persistence/models.py](freqtrade/persistence/models.py)
- [freqtrade/persistence/trade_model.py](freqtrade/persistence/trade_model.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/templates/FreqaiExampleStrategy.py](freqtrade/templates/FreqaiExampleStrategy.py)
- [ft_client/requirements.txt](ft_client/requirements.txt)
- [requirements-freqai.txt](requirements-freqai.txt)
- [requirements-hyperopt.txt](requirements-hyperopt.txt)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/conftest_trades.py](tests/conftest_trades.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/persistence/test_migrations.py](tests/persistence/test_migrations.py)
- [tests/persistence/test_persistence.py](tests/persistence/test_persistence.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within Freqtrade. It serves as a technical reference for engineers to map natural language trading concepts to specific code entities and implementations.

## Core Bot Concepts

### FreqtradeBot
The central orchestrator of the application. It manages the internal state machine, initializes subsystems (Exchange, RPC, Wallets, Pairlists), and executes the main trading loop.
*   **Implementation**: `FreqtradeBot` class in [freqtrade/freqtradebot.py:74-78]().
*   **Initialization**: Handles configuration validation, database connection, and strategy loading [freqtrade/freqtradebot.py:80-156]().

### Worker
The process wrapper that runs the `FreqtradeBot` in a continuous loop. It handles heartbeats and ensures the bot continues processing even if non-fatal exceptions occur.
*   **Code Pointer**: `Worker` class in [freqtrade/worker.py:27]().

### Strategy (IStrategy)
The user-defined logic that dictates when to enter or exit trades. It defines indicators, entry/exit signals, and risk management parameters like stoploss and ROI.
*   **Interface**: `IStrategy` abstract base class [freqtrade/strategy/interface.py:52-61]().
*   **Lifecycle**: Includes methods for populating indicators, entry signals, and exit signals [freqtrade/strategy/interface.py:162-180]().

### DataProvider
A proxy object provided to strategies to access historical OHLCV data, orderbook information, and other market data without direct exchange interaction.
*   **Implementation**: `DataProvider` class in [freqtrade/data/dataprovider.py:20]().
*   **Usage in Strategy**: Accessible via `self.dp` within the strategy [freqtrade/strategy/interface.py:136]().

---

## Trading Domain Terms

### OHLCV
Acronym for **O**pen, **H**igh, **L**ow, **C**lose, **V**olume. This is the standard data format for "candles" in trading.
*   **Representation**: Handled as a `pandas.DataFrame` [freqtrade/exchange/exchange.py:22]().
*   **Columns**: Defined in [freqtrade/constants.py:11]() (mapping to `OHLCV_COLUMNS`).

### Pairlist
A set of tradable assets (e.g., `BTC/USDT`, `ETH/USDT`). Freqtrade uses a plugin-based system to dynamically filter and sort these pairs.
*   **Manager**: `PairListManager` [freqtrade/plugins/pairlistmanager.py:51]().
*   **Providers**: Includes `StaticPairList`, `VolumePairList`, etc. [freqtrade/constants.py:60-80]().

### Stake Currency
The currency used to buy assets. For example, in the pair `BTC/USDT`, `USDT` is the stake currency.
*   **Config**: Defined in the configuration file [freqtrade/constants.py:197]().

### ROI (Return on Investment)
A table-based exit mechanism where trades are closed automatically after a certain profit percentage is reached over a specific duration.
*   **Code Pointer**: `minimal_roi` attribute in `IStrategy` [freqtrade/strategy/interface.py:72]().

---

## Technical & Infrastructure Terms

### CCXT (CryptoCurrency eXchange Trading Library)
The underlying library used to communicate with over 100 cryptocurrency exchanges.
*   **Dependency**: [requirements.txt:11]().
*   **Abstraction**: Wrapped by the `Exchange` class [freqtrade/exchange/exchange.py:121]().

### Dry Run
A simulated trading mode where the bot executes trades against real market data but uses a local database and virtual wallet instead of sending orders to an exchange.
*   **Config**: `dry_run: true` [freqtrade/constants.py:198]().
*   **Wallet Simulation**: Uses `DRY_RUN_WALLET` constant [freqtrade/constants.py:85]().

### Backtesting
The process of testing a strategy against historical data to evaluate performance.
*   **Engine**: `Backtesting` class [freqtrade/optimize/backtesting.py:123-130]().
*   **Logic**: Simulates order fills using historical OHLCV candles [freqtrade/optimize/backtesting.py:93-120]().

### FreqAI
The machine learning subsystem that allows strategies to use models (like LightGBM, XGBoost, or Reinforcement Learning) to generate predictions.
*   **Interface**: `IFreqaiModel` [freqtrade/freqai/freqai_interface.py:36]().
*   **Data Handling**: Managed by `FreqaiDataKitchen` [freqtrade/freqai/data_kitchen.py:27]() and `FreqaiDataDrawer` [freqtrade/freqai/data_drawer.py:26]().

---

## Entity Relationship Diagrams

### Trading Execution Flow
This diagram maps natural language trading steps to the internal code entities responsible for them.

Title: "Trading Execution Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Movement"]
        B["Strategy Decision"]
        C["Order Execution"]
        D["Persistence"]
    end

    subgraph "Code Entity Space"
        direction LR
        E["Exchange Class"]
        F["IStrategy"]
        G["FreqtradeBot"]
        H["SQLAlchemy Models"]
    end

    A --> E
    E -- "OHLCV Data" --> F
    F -- "Entry/Exit Signal" --> G
    G -- "create_order()" --> E
    G -- "Update Trade State" --> H
    H -- "Order/Trade Records" --> D
```
**Sources**: [freqtrade/freqtradebot.py:74-126](), [freqtrade/exchange/exchange.py:121-200](), [freqtrade/persistence/trade_model.py:65-88]().

### System Component Architecture
This diagram illustrates how the different subsystems are instantiated and linked within the `FreqtradeBot` core.

Title: "Bot Component Linkage"
```mermaid
graph BT
    subgraph "FreqtradeBot [freqtradebot.py]"
        direction TB
        sub["StrategyResolver"] --> strat["IStrategy"]
        ex_res["ExchangeResolver"] --> ex["Exchange (ccxt)"]
        db["init_db()"] --> models["Trade/Order Models"]
        
        strat --> dp["DataProvider"]
        dp --> ex
        
        bot["FreqtradeBot Instance"]
        bot --> strat
        bot --> ex
        bot --> rpc["RPCManager"]
        bot --> pl["PairListManager"]
        bot --> wal["Wallets"]
    end
```
**Sources**: [freqtrade/freqtradebot.py:80-140](), [freqtrade/resolvers/exchange_resolver.py:43](), [freqtrade/strategy/interface.py:136-137]().

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **RPC** | Remote Procedure Call | The system used for bot control (Telegram, API). | [freqtrade/rpc/rpc_manager.py]() |
| **DCA** | Dollar Cost Averaging | Strategy of buying more of an asset as price drops. | `position_adjustment_enable` [freqtrade/strategy/interface.py:118]() |
| **TIF** | Time In Force | Instructions for how long an order remains active (GTC, FOK, IOC). | `ORDERTIF_POSSIBILITIES` [freqtrade/constants.py:30-31]() |
| **PnL** | Profit and Loss | The calculation of gains or losses on a trade. | `ProfitStruct` [freqtrade/persistence/trade_model.py:58-62]() |
| **OHLCV** | Open High Low Close Volume | Standard candle data format. | `DEFAULT_DATAFRAME_COLUMNS` [freqtrade/constants.py:11]() |

**Sources**: [freqtrade/constants.py:11-31](), [freqtrade/persistence/trade_model.py:58-62](), [freqtrade/strategy/interface.py:118]().