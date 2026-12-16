<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 1 Overview · fetched 2026-11-12 -->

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

