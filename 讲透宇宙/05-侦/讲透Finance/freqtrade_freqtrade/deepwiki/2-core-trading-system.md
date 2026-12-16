<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 2 Core Trading System · fetched 2026-11-12 -->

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

