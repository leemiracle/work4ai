<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/index.rst](doc/advanced/index.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/profession.rst](doc/profession.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/demo/example/__init__.py](tqsdk/demo/example/__init__.py)
- [tqsdk/demo/tutorial/__init__.py](tqsdk/demo/tutorial/__init__.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



TqSdk is a comprehensive Python quantitative trading platform developed by [ShinnyTech](https://www.shinnytech.com). It provides a unified interface for market data access, trading execution, backtesting, and strategy development across futures, options, and stocks markets [README.md:14-16](). The SDK is designed to handle the entire lifecycle of quantitative trading, from data ingestion to risk management, within a high-performance memory-based architecture [README.md:30-33]().

For detailed information about specific subsystems, see [Architecture Overview](#1.1) for the Diff protocol and networking, and [Core Components](#1.2) for the central `TqApi` interface and data objects.

## System Architecture

TqSdk follows a client-server architecture where the local Python SDK communicates with remote Market Data and Trading Gateways. These gateways standardize exchange-specific protocols into a unified "Diff Protocol" delivered over WebSockets [README.md:47-52]().

```mermaid
graph TB
    subgraph "External_Systems"
        MD["Market Data Gateways"]
        TD["Trading Gateways"]
        EX["Exchanges (SHFE, DCE, etc.)"]
    end
    
    subgraph "Communication_Layer"
        direction LR
        WS["WebSockets"]
        DP["Diff Protocol"]
        TqConnect["TqConnect"]
    end
    
    subgraph "Core_TqSdk_Entity_Space"
        TqApi["TqApi (api.py)"]
        DataStore["_data (Internal Store)"]
        EventLoop["wait_update()"]
    end
    
    subgraph "User_Space"
        Strategy["User Strategy Code"]
        TqWebHelper["TqWebHelper (Web GUI)"]
        Backtest["TqBacktest / TqReplay"]
    end
    
    EX --> MD
    EX --> TD
    MD --> DP
    TD --> DP
    DP --> WS
    WS --> TqConnect
    TqConnect --> TqApi
    TqApi --> DataStore
    TqApi --> EventLoop
    
    TqApi --> Strategy
    TqApi --> TqWebHelper
    TqApi --> Backtest
```

**System Architecture and Data Flow**

Sources: [tqsdk/api.py:92-104](), [tqsdk/connect.py:35-44](), [README.md:45-53]()

## Core Components

The TqSdk system is orchestrated by the `TqApi` class, which manages authentication, account connections, and the central data repository.

```mermaid
graph LR
    subgraph "Authentication_&_Identity"
        TqAuth["TqAuth (auth.py)"]
    end
    
    subgraph "Account_Entities"
        TqAccount["TqAccount (Real)"]
        TqSim["TqSim (Local Sim)"]
        TqKq["TqKq (Cloud Sim)"]
        TqCtp["TqCtp (Direct CTP)"]
        TqMultiAccount["TqMultiAccount"]
    end
    
    subgraph "Data_Entities"
        Quote["Quote (objs.py)"]
        Account["Account (objs.py)"]
        Position["Position (objs.py)"]
        Order["Order (objs.py)"]
    end
    
    subgraph "Engine_Logic"
        TqApi["TqApi (api.py)"]
        MergeDiff["_merge_diff (diff.py)"]
        DataExtension["DataExtension"]
    end
    
    TqAuth --> TqApi
    TqApi --> TqMultiAccount
    TqMultiAccount --> TqAccount
    TqMultiAccount --> TqSim
    TqApi --> Quote
    TqApi --> Account
    TqApi --> Order
    TqApi --> MergeDiff
```

**Core Code Entities and Relationships**

Sources: [tqsdk/api.py:92-138](), [tqsdk/tradeable.py:75-80](), [tqsdk/objs.py:67-70](), [tqsdk/diff.py:63-64]()

## Core Capabilities

TqSdk provides a high-level API to abstract complex trading operations into simple function calls.

| Capability | Code Entity / Method | Description |
|-----------|----------------------|-------------|
| **Market Data** | `TqApi.get_quote()` | Subscribes to real-time quotes for futures, options, or stocks [tqsdk/api.py:40](). |
| **Historical Data** | `TqApi.get_kline_serial()` | Returns a `pandas.DataFrame` of OHLCV data [doc/quickstart.rst:108](). |
| **Trading** | `TqApi.insert_order()` | Places a new order into the pending queue [doc/usage/trade.rst:87-89](). |
| **Position Mgmt** | `TargetPosTask` | Automatically adjusts positions to a target volume [tqsdk/lib/target_pos_task.py](). |
| **Backtesting** | `TqBacktest` | Switches the API into a historical simulation mode [tqsdk/backtest/backtest.py](). |
| **Visualization** | `TqWebHelper` | Launches a web-based GUI for monitoring strategies [tqsdk/tqwebhelper.py:25](). |

For details, see [Architecture Overview](#1.1) and [Core Components](#1.2).

## Event Model and Data Synchronization

TqSdk uses an asynchronous, non-blocking model driven by `wait_update()`. All data in the system (quotes, account balances, orders) are "live" objects that are automatically updated in the background when the server pushes new data [doc/quickstart.rst:82-98]().

1.  **Diff Protocol**: The server sends only the changes (diffs) to the client [tqsdk/diff.py:63]().
2.  **Memory Store**: `TqApi` maintains a complete snapshot of the business data in a central `_data` dictionary [tqsdk/api.py:7-8]().
3.  **Wait Update**: User code calls `api.wait_update()` to yield control to the event loop, allowing the memory store to sync with the latest server packets [tqsdk/api.py:2980-3000]().
4.  **Change Detection**: `api.is_changing()` allows users to react only to specific data updates [doc/quickstart.rst:169-176]().

Sources: [tqsdk/api.py:45-57](), [tqsdk/diff.py:11-20](), [README.md:65-68]()

## AI and Advanced Development

The platform integrates with modern AI development workflows, providing:
*   **TianQin AI Assistant**: A specialized LLM for code generation and debugging [README.md:116]().
*   **TqSdk Skills**: Packaged knowledge for AI agents to understand the SDK's specific trading logic [README.md:92-100]().
*   **Editor Integration**: Optimized configurations for AI-powered IDEs like Trae and Cursor [doc/version.rst:36]().

Sources: [README.md:88-100](), [doc/version.rst:14-16]()

---

