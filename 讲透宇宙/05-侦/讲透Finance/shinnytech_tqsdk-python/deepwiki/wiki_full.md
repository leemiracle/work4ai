# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/images/system.drawio](doc/images/system.drawio)
- [doc/images/wait_update.png](doc/images/wait_update.png)
- [doc/make.bat](doc/make.bat)
- [doc/usage/framework.rst](doc/usage/framework.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This document provides a high-level overview of TqSdk's system architecture, covering the core components, communication protocols, and design principles that enable quantitative trading functionality. It focuses on the structural organization of the codebase and how major subsystems interact.

## System Design Philosophy

TqSdk follows a **centralized hub architecture** with `TqApi` as the primary orchestrator. The system is built around several key design principles:

- **Single-threaded async model**: Built on Python's `asyncio` framework to manage concurrent network I/O and data processing [tqsdk/api.py:18-31]().
- **In-memory data management**: Maintains a complete business data snapshot (market + trading) in memory, updated automatically via the DIFF protocol [tqsdk/api.py:5-8]().
- **Event-driven programming model**: Driven by the `wait_update()` mechanism which blocks until the internal data state changes [tqsdk/api.py:45-46]().
- **Modular account system**: Supports diverse backends including local simulation (`TqSim`), broker connections (`TqAccount`, `TqCtp`), and multi-account management (`TqMultiAccount`) [tqsdk/api.py:99-138]().
- **Protocol abstraction**: Unified interface for different gateways (market data and trading relay) using the Diff protocol [README.md:45-52]().

Sources: [tqsdk/api.py:5-138](), [README.md:45-52]()

## High-Level Architecture

The architecture consists of three layers: the External Gateway Layer (Servers), the Protocol Layer (Network), and the Application Layer (SDK).

```mermaid
graph TB
    subgraph "External Services"
        Exchanges["Exchanges<br/>(Market Data)"]
        Brokers["Brokers<br/>(Trading Systems)"]
        TqServers["TqSdk Servers<br/>(Data & Trading)"]
    end
    
    subgraph "Network Layer"
        TqConnect["TqConnect<br/>(WebSocket Management)"]
        ReconnectHandler["MdReconnectHandler<br/>(Connection Recovery)"]
        DIFFProtocol["DIFF Protocol<br/>(_merge_diff)"]
    end
    
    subgraph "Core Engine"
        TqApi["TqApi<br/>(Central Hub)"]
        DataStore["_data<br/>(In-Memory Store)"]
        EventLoop["asyncio Event Loop"]
    end
    
    subgraph "Account System"
        TqAuth["TqAuth<br/>(Authentication)"]
        AccountTypes["Tradeable Types<br/>(TqSim, TqAccount, TqCtp, etc.)"]
    end
    
    subgraph "Data Management"
        Quotes["Quote Objects"]
        Klines["Kline Series"]
        Ticks["Tick Objects"]
    end
    
    subgraph "User Interface"
        UserCode["User Trading Code"]
        WebGUI["TqWebHelper<br/>(Web Interface)"]
    end
    
    Exchanges --> TqConnect
    Brokers --> TqConnect
    TqServers --> TqConnect
    
    TqConnect --> ReconnectHandler
    ReconnectHandler --> DIFFProtocol
    DIFFProtocol --> TqApi
    
    TqApi --> DataStore
    TqApi --> EventLoop
    TqApi --> TqAuth
    TqApi --> AccountTypes
    
    DataStore --> Quotes
    DataStore --> Klines
    DataStore --> Ticks
    
    TqApi --> UserCode
    TqApi --> WebGUI
```

This architecture ensures that the user's strategy code always interacts with a consistent, locally-cached version of the global state.

Sources: [tqsdk/api.py:92-106](), [tqsdk/connect.py:75-82](), [README.md:61-68]()

## Core Component Relationships

The following diagram bridges the natural language concepts to the specific Python classes and modules in the codebase.

```mermaid
graph LR
    subgraph "tqsdk.api"
        TqApi_class["TqApi"]
    end
    
    subgraph "tqsdk.connect"
        TqConnect_class["TqConnect"]
        ReconnectTimer_class["ReconnectTimer"]
    end
    
    subgraph "tqsdk.auth"
        TqAuth_class["TqAuth"]
    end
    
    subgraph "tqsdk.tradeable"
        TqAccount_class["TqAccount"]
        TqSim_class["TqSim"]
        TqCtp_class["TqCtp"]
        TqMultiAccount_class["TqMultiAccount"]
    end
    
    subgraph "tqsdk.objs"
        Quote_class["Quote"]
        Account_class["Account"]
        Position_class["Position"]
        Order_class["Order"]
    end
    
    subgraph "tqsdk.channel"
        TqChan_class["TqChan"]
    end
    
    TqApi_class --> TqConnect_class
    TqApi_class --> TqAuth_class
    TqApi_class --> TqAccount_class
    TqApi_class --> TqSim_class
    TqApi_class --> TqCtp_class
    TqApi_class --> TqMultiAccount_class
    TqApi_class --> Quote_class
    TqApi_class --> Account_class
    TqApi_class --> TqChan_class
    
    TqConnect_class --> ReconnectTimer_class
```

Sources: [tqsdk/api.py:51-81](), [tqsdk/connect.py:50-82](), [tqsdk/objs.py:13-226]()

## Data Flow Architecture

The system follows a **unidirectional data flow** pattern. Data enters via WebSockets, is merged into a central tree, and is then exposed to the user.

```mermaid
flowchart TD
    WebSocket["WebSocket<br/>(websockets.connect)"]
    
    subgraph "Protocol Processing"
        TqConnect["TqConnect._run"]
        DIFF["_merge_diff"]
        Channels["TqChan<br/>(api_send_chan / api_recv_chan)"]
    end
    
    subgraph "In-Memory Store"
        EntityData["api._data<br/>(Root Entity)"]
        Quotes["_data['quotes']"]
        Accounts["_data['accounts']"]
    end
    
    subgraph "User API" 
        WaitUpdate["api.wait_update()"]
        IsChanging["api.is_changing()"]
        UserCode["Strategy Loop"]
    end
    
    WebSocket --> TqConnect
    TqConnect --> Channels
    Channels --> DIFF
    DIFF --> EntityData
    
    EntityData --> WaitUpdate
    WaitUpdate --> IsChanging
    IsChanging --> UserCode
    
    UserCode -.->|insert_order| Channels
```

### Key Data Flow Mechanisms

1.  **WebSocket Reception**: `TqConnect` manages the raw `websockets` connection and forwards JSON packets to internal channels [tqsdk/connect.py:148-179]().
2.  **Protocol Merging**: The `_merge_diff` function recursively applies incremental updates (diffs) from the server to the local `_data` object [tqsdk/diff.py:63]().
3.  **Entity Mapping**: Raw dictionary data is wrapped in `Entity` subclasses like `Quote` or `Order` to provide attribute-style access [tqsdk/objs.py:13-16]().
4.  **Change Tracking**: `TqApi` tracks which parts of the data tree were modified during the last update cycle to support `is_changing()` [tqsdk/api.py:63]().

Sources: [tqsdk/connect.py:148-179](), [tqsdk/diff.py:63](), [tqsdk/api.py:63]()

## Communication Protocols

### DIFF Protocol
TqSdk uses the **DIFF protocol** for efficient data synchronization. Instead of sending complete data snapshots, only changes are transmitted:

-   **Initial State**: On connection, the server sends the current data state.
-   **Incremental Updates**: Only modified fields are sent in subsequent messages.
-   **Structure**: Diffs are structured as nested dictionaries mirroring the data tree.
-   **Implementation**: Handled by `_merge_diff` and `_simple_merge_diff` [tqsdk/diff.py:63](), [tqsdk/tqwebhelper.py:21]().

### Connection Management
The `TqConnect` class handles WebSocket lifecycle:

-   **Automatic Reconnection**: Uses `ReconnectTimer` with exponential backoff [tqsdk/connect.py:50-60]().
-   **SSL/TLS**: Supports secure connections using `certifi` for certificate validation [tqsdk/connect.py:110-113]().
-   **Context Managers**: Uses specialized contexts like `SMContext` or `ZqContext` to resolve connection URLs [tqsdk/connect.py:114-121]().

Sources: [tqsdk/connect.py:50-121](), [tqsdk/diff.py:63]()

## Account and Trading Architecture

TqSdk supports a wide range of trading environments through a unified `Tradeable` interface.

| Class | Type | Description |
| :--- | :--- | :--- |
| `TqSim` | Local Simulation | Matches orders locally against market data; supports custom margin/commission [tqsdk/api.py:118](). |
| `TqAccount` | Broker Relay | Connects to a broker's trading system via TqSdk's relay servers [tqsdk/api.py:112](). |
| `TqCtp` | Direct CTP | Direct connection to CTP (Comprehensive Transaction Platform) [tqsdk/api.py:124](). |
| `TqMultiAccount` | Aggregator | Manages multiple accounts of different types simultaneously [tqsdk/api.py:134-138](). |
| `TqTradingUnit` | Multi-Strategy | Supports managing multiple strategy units within accounts [tqsdk/api.py:132](). |

Sources: [tqsdk/api.py:109-138](), [tqsdk/tradeable.py:75]()

## User Interface and Visualization

The `TqWebHelper` class provides a bridge between the core SDK and a web-based GUI.

-   **Data Synchronization**: It captures chart data (`set_chart_data`) and report data (`set_report_data`) from the API and serves it over HTTP/WebSockets [tqsdk/tqwebhelper.py:121-140]().
-   **Web Server**: Runs an `aiohttp` web server to host the GUI assets and data stream [tqsdk/tqwebhelper.py:14-116]().
-   **Action Modes**: Supports "run", "backtest", and "replay" modes visible in the GUI [tqsdk/tqwebhelper.py:99-106]().

Sources: [tqsdk/tqwebhelper.py:14-140]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/channel.py](tqsdk/channel.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/exceptions.py](tqsdk/exceptions.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This page documents the essential components that make up the TqSdk (TianQin SDK) system architecture. It provides an overview of the key classes, objects, and mechanisms that form the backbone of the SDK and how they interact with each other.

## System Architecture Overview

TqSdk follows a modular architecture centered around `TqApi` as the primary interface, coordinating data flow, trading operations, and account management across multiple subsystems.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Core API Layer"
        TqApi["TqApi<br/>Central Interface"]
        TqAuth["TqAuth<br/>Authentication"]
        Entity["Entity<br/>_data storage"]
    end
    
    subgraph "Account Management"
        TqMultiAccount["TqMultiAccount<br/>Multi-Account Manager"]
        TqSim["TqSim<br/>Local Simulation"]
        TqSimStock["TqSimStock<br/>Stock Simulation"]
        TqKq["TqKq<br/>Quick Simulation"]
        TqKqStock["TqKqStock<br/>Quick Stock Sim"]
        TqAccount["TqAccount<br/>Broker Account"]
        TqCtp["TqCtp<br/>Direct CTP"]
        TqRohon["TqRohon<br/>Rohon Platform"]
        TqJees["TqJees<br/>Jees Platform"]
        TqYida["TqYida<br/>Yida Platform"]
        TqZq["TqZq<br/>Zhongqi Platform"]
        TqTradingUnit["TqTradingUnit<br/>Multi-Strategy"]
    end
    
    subgraph "Data & Communication"
        TqConnect["TqConnect<br/>WebSocket Handler"]
        TqChan["TqChan<br/>Message Channels"]
        DataSeries["DataSeries<br/>Time Series Cache"]
        QuoteObjects["Quote/Kline/Tick<br/>Data Objects"]
    end
    
    subgraph "Trading Operations"
        OrderObjects["Order/Trade<br/>Objects"]
        PositionObjects["Position/Account<br/>Objects"]
        TargetPosTask["TargetPosTask<br/>Position Manager"]
        TqRiskManager["TqRiskManager<br/>Risk Controls"]
    end
    
    subgraph "Testing & Analysis"
        TqBacktest["TqBacktest<br/>Historical Testing"]
        TqReplay["TqReplay<br/>Data Replay"]
        TqWebHelper["TqWebHelper<br/>Web Interface"]
        TechnicalAnalysis["tqsdk.ta/tafunc<br/>Technical Analysis"]
    end
    
    TqApi --> TqAuth
    TqApi --> Entity
    TqApi --> TqConnect
    TqApi --> TqChan
    TqApi --> TqMultiAccount
    TqMultiAccount --> TqSim
    TqMultiAccount --> TqSimStock
    TqMultiAccount --> TqKq
    TqMultiAccount --> TqKqStock
    TqMultiAccount --> TqAccount
    TqMultiAccount --> TqCtp
    TqMultiAccount --> TqRohon
    TqMultiAccount --> TqJees
    TqMultiAccount --> TqYida
    TqMultiAccount --> TqZq
    TqMultiAccount --> TqTradingUnit
    
    TqConnect --> TqChan
    TqChan --> Entity
    Entity --> DataSeries
    Entity --> QuoteObjects
    Entity --> OrderObjects
    Entity --> PositionObjects
    
    TqApi --> TargetPosTask
    TqApi --> TqRiskManager
    TqApi --> TqBacktest
    TqApi --> TqReplay
    TqApi --> TqWebHelper
    TechnicalAnalysis --> DataSeries
```

Sources: [tqsdk/__init__.py:6-14](), [tqsdk/tradeable/__init__.py:7-11](), [tqsdk/tradeable/otg/__init__.py:6-13](), [tqsdk/multiaccount.py:18-33]()

## TqApi - The Central Hub

The `TqApi` class serves as the central orchestrator of the entire TqSdk system, coordinating all subsystems and providing a unified interface for users.

### Core Responsibilities

The `TqApi` class manages:

| Component | Description |
|-----------|-------------|
| **Data Management** | Maintains complete business data snapshot using `Entity` tree structure |
| **Market Data Access** | Real-time and historical market data retrieval via `get_quote`, `get_kline_serial`, etc. |
| **Trading Operations** | Order management and account information via `insert_order`, `get_account` |
| **Event Processing** | Event-driven programming model with `wait_update` and `is_changing` |
| **Connection Management** | WebSocket communication and reconnection handling via `TqChan` |

Sources: [tqsdk/__init__.py:6-6](), [tqsdk/objs.py:13-160]()

## Authentication System

The authentication system is centered around the `TqAuth` class, which handles user authentication with the ShinnyTech servers.

```mermaid
flowchart LR
    User[/"User Application"/] --> TqApi
    TqApi --> TqAuth
    TqAuth --> Server[/"https://auth.shinnytech.com"/]
    
    subgraph "TqAuth Internal Logic"
        direction TB
        login["login()"] --> request_token["_request_token()"]
        request_token --> JWT["JWT Decode (Grants)"]
        JWT --> FeatureAccess["Feature Access Control"]
    end
```

Every `TqApi` instance requires authentication through a `TqAuth` object. It manages JWT tokens (access and refresh) and determines feature availability based on the user's subscription.

Key aspects of `TqAuth`:
- **Login**: Authenticates via username/password to retrieve tokens [tqsdk/auth.py:105-115]().
- **Token Management**: Handles token refreshes and base headers for all API requests [tqsdk/auth.py:55-60]().
- **Account Verification**: Validates and adds trading accounts to the authorized session [tqsdk/auth.py:132-148]().
- **Gateway Discovery**: Resolves dynamic URLs for market data (MD) and trading (TD) gateways [tqsdk/auth.py:150-172]().

Sources: [tqsdk/auth.py:18-52](), [tqsdk/auth.py:105-130]()

## Data Management Systems

The data management system in TqSdk consists of several interconnected components that handle real-time market data, historical data, and data caching.

### Data Flow Architecture

```mermaid
flowchart TB
    subgraph "External Data Sources"
        MDGateway["MD Gateway<br/>(Market Data Server)"]
    end
    
    subgraph "TqSdk Data Layer"
        DataExtension["DataExtension<br/>(Field Augmentation)"]
        Entity["Entity<br/>(Data Tree)"]
        diff_py["diff.py<br/>(_merge_diff)"]
    end
    
    subgraph "Data Objects"
        Quote["Quote Object"]
        Kline["Kline Object"]
        Order["Order Object"]
    end
    
    MDGateway --> DataExtension
    DataExtension --> diff_py
    diff_py --> Entity
    Entity --> Quote
    Entity --> Kline
    Entity --> Order
```

### Data Augmentation (DataExtension)
The `DataExtension` class plays a critical role in augmenting raw server data with computed fields for developer convenience [tqsdk/data_extension.py:11-40]().
- **Quotes**: Adds `expire_rest_days` (days until contract expiration) [tqsdk/data_extension.py:170-175]().
- **Positions**: Computes net `pos` and split `pos_long`/`pos_short` [tqsdk/data_extension.py:23-27]().
- **Orders**: Computes helper booleans like `is_dead`, `is_online`, `is_error`, and `trade_price` (average execution price) [tqsdk/data_extension.py:29-35]().

Sources: [tqsdk/data_extension.py:11-40](), [tqsdk/diff.py:11-69](), [tqsdk/objs.py:13-160]()

## Account Management System

TqSdk supports multiple account types for different trading scenarios, from local simulation to live trading across various brokerages.

### Account Categories

| Account Type | Class | Purpose |
|-------------|-------|---------|
| **Local Simulation** | `TqSim` | Strategy development with a local matching engine [tqsdk/tradeable/__init__.py:10-10](). |
| **Cloud Simulation** | `TqKq` | ShinnyTech's "Quick" simulation environment [tqsdk/tradeable/otg/__init__.py:8-8](). |
| **Broker Accounts** | `TqAccount` | Standard live trading via broker gateways [tqsdk/tradeable/otg/__init__.py:6-6](). |
| **Direct CTP** | `TqCtp` | Direct connection to Comprehensive Transaction Platform [tqsdk/tradeable/otg/__init__.py:9-9](). |
| **Multi-Account** | `TqMultiAccount` | Aggregate multiple accounts into a single `TqApi` [tqsdk/multiaccount.py:18-31](). |

### TqMultiAccount
The `TqMultiAccount` class allows developers to trade across different brokers or account types simultaneously. It handles the routing of orders and aggregation of data streams [tqsdk/multiaccount.py:33-79]().

Sources: [tqsdk/multiaccount.py:18-31](), [tqsdk/tradeable/__init__.py:7-11]()

## Event-Driven System (Diff Protocol)

TqSdk implements a reactive programming model based on the "Diff Protocol." Data is updated incrementally via diff packets.

### Core Logic: `diff.py`
The `_merge_diff` function is the engine of the SDK's data consistency [tqsdk/diff.py:11-21]().
1. **Recursive Update**: It traverses the `Entity` tree and applies changes from the incoming `diff` dictionary [tqsdk/diff.py:52-53]().
2. **Deletion**: If a key is `None` in the diff, it is removed from the local state [tqsdk/diff.py:26-35]().
3. **Notification**: After merging, it triggers listeners registered on the data objects, which unblocks `api.wait_update()` [tqsdk/diff.py:80-88]().

Sources: [tqsdk/diff.py:11-69](), [tqsdk/diff.py:90-102]()

## Data Objects

All business objects in TqSdk inherit from `Entity` [tqsdk/objs.py:13-13]().

### Quote Object
The `Quote` object represents a market snapshot for a contract. It includes:
- **Market Depth**: 5 levels of bid/ask prices and volumes [tqsdk/objs.py:20-59]().
- **Price Info**: `last_price`, `highest`, `lowest`, `open`, `close` [tqsdk/objs.py:60-69]().
- **Contract Specs**: `price_tick`, `volume_multiple`, `instrument_id`, `exchange_id` [tqsdk/objs.py:90-123]().
- **Derivatives**: `underlying_symbol`, `strike_price`, `option_class` [tqsdk/objs.py:112-141]().

### Trading Time
Contracts include a `TradingTime` object that defines `day` and `night` trading sessions [tqsdk/objs.py:192-204]().

Sources: [tqsdk/objs.py:13-160](), [tqsdk/objs.py:192-204](), [doc/usage/mddatas.rst:95-169]()

## Summary

The Core Components of TqSdk form a comprehensive system for accessing market data and executing trades.
- **TqApi**: Central hub for all operations.
- **TqAuth**: Secure gateway to ShinnyTech services.
- **DataExtension**: Enhances raw data with trading-friendly logic.
- **Diff Protocol**: Ensures efficient, real-time data synchronization.
- **MultiAccount**: Enables complex, cross-account trading strategies.

---

# Page: Core API

# Core API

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
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



The Core API documentation covers the `TqApi` class, which serves as the central interface for all TqSdk operations. The `TqApi` class orchestrates market data access, trading operations, account management, and event handling within a unified programming interface.

For detailed coverage of specific functionality areas, see [TqApi Basics](#2.1), [Data Access](#2.2), [Trading Functions](#2.3), [Event Model](#2.4), and [Utility Functions](#2.5). For account system components, see [Account System](#3). For backtesting and simulation features, see [Backtesting and Simulation](#6).

## TqApi Class Architecture

The `TqApi` class inherits from `TqBaseApi` and serves as the primary orchestrator for all TqSdk functionality. It maintains network connections, manages data storage, handles authentication, and provides the programming interface for trading strategies.

### Core API System Overview

```mermaid
graph TB
    subgraph "TqApi Core"
        TqApi["TqApi<br/>Central Orchestrator"]
        TqBaseApi["TqBaseApi<br/>Base Infrastructure"]
        TqAuth["TqAuth<br/>Authentication Manager"]
        DataEntity["_data: Entity<br/>In-Memory Data Store"]
        RiskManager["_risk_manager: TqRiskManager<br/>Risk Control"]
    end
    
    subgraph "Network Layer"
        SendChan["_send_chan: TqChan<br/>Outbound Messages"]
        RecvChan["_recv_chan: TqChan<br/>Inbound Messages"]
        TqConnect["TqConnect<br/>WebSocket Handler"]
    end
    
    subgraph "Account Management"
        AccountVar["_account: UnionTradeable<br/>Trading Account"]
        TqMultiAccount["TqMultiAccount<br/>Multi-Account Support"]
        TqSim["TqSim, TqAccount, etc.<br/>Account Types"]
    end
    
    subgraph "Data Management"
        Requests["_requests: dict<br/>Active Subscriptions"]
        Serials["_serials: dict<br/>Data Series Cache"]
        Prototype["_prototype: dict<br/>Data Structure Templates"]
    end
    
    TqApi --> TqBaseApi
    TqApi --> TqAuth
    TqApi --> DataEntity
    TqApi --> RiskManager
    TqApi --> SendChan
    TqApi --> RecvChan
    TqApi --> AccountVar
    
    SendChan --> TqConnect
    RecvChan --> TqConnect
    AccountVar --> TqMultiAccount
    AccountVar --> TqSim
    
    TqApi --> Requests
    TqApi --> Serials
    TqApi --> Prototype
```

Sources: [tqsdk/api.py:92-104](), [tqsdk/api.py:244-267](), [tqsdk/api.py:51-75]()

### Key Components and Responsibilities

| Component | Type | Purpose |
|-----------|------|---------|
| `_data` | `Entity` | Central in-memory data store for quotes, klines, accounts, orders |
| `_auth` | `TqAuth` | User authentication and permission management |
| `_account` | `UnionTradeable` | Trading account interface (TqSim, TqAccount, etc.) |
| `_requests` | `dict` | Tracks active subscriptions for quotes, klines, ticks |
| `_serials` | `dict` | Caches pandas DataFrames for time series data |
| `_send_chan` | `TqChan` | Message queue for outbound WebSocket messages |
| `_recv_chan` | `TqChan` | Message queue for inbound WebSocket messages |
| `_risk_manager` | `TqRiskManager` | Local risk control and validation |

Sources: [tqsdk/api.py:244-267](), [tqsdk/api.py:51-81]()

## Functional Architecture

The `TqApi` class organizes functionality into several key areas, each handling specific aspects of quantitative trading operations.

### TqApi Functional Areas

```mermaid
graph LR
    subgraph "Market Data Functions"
        GetQuote["get_quote()<br/>get_quote_list()"]
        GetKline["get_kline_serial()<br/>get_tick_serial()"]
        GetData["get_kline_data_series()<br/>get_tick_data_series()"]
        QueryFuncs["query_quotes()<br/>query_options()"]
    end
    
    subgraph "Trading Functions"  
        InsertOrder["insert_order()"]
        CancelOrder["cancel_order()"]
        GetAccount["get_account()<br/>get_position()"]
        GetTrade["get_order()<br/>get_trade()"]
    end
    
    subgraph "Event Handling"
        WaitUpdate["wait_update()"]
        IsChanging["is_changing()"]
        RegisterUpdate["register_update_notify()"]
    end
    
    subgraph "System Functions"
        Close["close()"]
        Copy["copy()"]
        CreateTask["create_task()"]
    end
    
    subgraph "Data Storage"
        DataEntity["_data: Entity"]
        RequestsDict["_requests: dict"]
        SerialsDict["_serials: dict"]
    end
    
    GetQuote --> DataEntity
    GetKline --> SerialsDict
    InsertOrder --> RequestsDict
    WaitUpdate --> DataEntity
    
    GetQuote -.-> WaitUpdate
    InsertOrder -.-> IsChanging
    GetKline -.-> RegisterUpdate
```

Sources: [tqsdk/api.py:371-436](), [tqsdk/api.py:592-831](), [tqsdk/api.py:1081-1205](), [tqsdk/api.py:1757-1820]()

## Data Flow and Message Processing

The `TqApi` class implements an event-driven architecture where data flows through WebSocket connections, gets processed and stored in the central data entity, and triggers updates that user code can respond to.

### TqApi Data Flow

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant TqApi as "TqApi"
    participant SendChan as "_send_chan"
    participant TqConnect as "TqConnect"
    participant RecvChan as "_recv_chan"
    participant DataEntity as "_data: Entity"
    
    User->>TqApi: get_quote("SHFE.cu2401")
    TqApi->>SendChan: subscribe_quote message
    SendChan->>TqConnect: WebSocket send
    TqConnect->>RecvChan: Market data received
    RecvChan->>TqApi: Process incoming data
    TqApi->>DataEntity: Update quote data
    
    User->>TqApi: wait_update()
    TqApi->>DataEntity: Check for changes
    DataEntity->>TqApi: Changes detected
    TqApi->>User: Return from wait_update()
    
    User->>TqApi: is_changing(quote)
    TqApi->>User: True/False based on diffs
```

Sources: [tqsdk/api.py:371-436](), [tqsdk/api.py:1757-1820](), [tqsdk/connect.py:91-147]()

## Initialization and Lifecycle

The `TqApi` initialization process sets up all necessary components and establishes connections before becoming ready for user operations.

### TqApi Initialization Flow

```mermaid
graph TD
    Init["TqApi.__init__()"] --> ValidateParams["Validate Parameters<br/>auth, account, backtest"]
    ValidateParams --> SetupLogger["Setup Logging<br/>debug, disable_print"]
    SetupLogger --> CreateLoop["Create Event Loop<br/>TqBaseApi.__init__()"]
    CreateLoop --> InitComponents["Initialize Components<br/>_data, _requests, _serials"]
    InitComponents --> SetupConnection["_setup_connection()<br/>WebSocket, channels"]
    SetupConnection --> WaitInit["Wait for Initial Data<br/>mdhis_more_data, trade_more_data"]
    WaitInit --> Ready["TqApi Ready for Use"]
    
    Ready --> WaitUpdate["wait_update() calls"]
    Ready --> GetQuote["get_quote() calls"]
    Ready --> InsertOrder["insert_order() calls"]
    
    Ready --> Close["close() called"]
    Close --> Cleanup["Release Resources<br/>Cancel tasks, close connections"]
```

Sources: [tqsdk/api.py:99-104](), [tqsdk/api.py:244-267](), [tqsdk/api.py:285-302]()

## Key Interface Methods

The `TqApi` class exposes its functionality through well-defined method categories, each serving specific use cases in quantitative trading strategies.

### Primary Interface Methods

| Category | Methods | Purpose |
|----------|---------|---------|
| **Market Data** | `get_quote()`, `get_quote_list()` | Real-time market data access |
| **Time Series** | `get_kline_serial()`, `get_tick_serial()` | Historical and streaming data series |
| **Trading** | `insert_order()`, `cancel_order()` | Order management and execution |
| **Account Data** | `get_account()`, `get_position()`, `get_order()`, `get_trade()` | Trading state information |
| **Event Loop** | `wait_update()`, `is_changing()` | Event-driven programming support |
| **Queries** | `query_quotes()`, `query_options()`, `query_edb_data()` | Instrument and non-price data discovery |

Sources: [tqsdk/api.py:371-491](), [tqsdk/api.py:592-831](), [tqsdk/api.py:1081-1205](), [tqsdk/api.py:1757-1820](), [tqsdk/api.py:20-22]()

## Error Handling and Resource Management

The `TqApi` class implements comprehensive error handling and automatic resource management to ensure robust operation in production trading environments.

### Resource Management Pattern

```mermaid
graph LR
    subgraph "Automatic Management"
        TaskTracking["Task Tracking<br/>create_task()"]
        ChannelCleanup["Channel Cleanup<br/>TqChan management"]
        ConnectionMgmt["Connection Management<br/>WebSocket lifecycle"]
    end
    
    subgraph "Error Recovery"
        ReconnectTimer["ReconnectTimer<br/>Exponential backoff"]
        DataValidation["Data Validation<br/>_prototype checking"]
        RiskChecks["Risk Validation<br/>_risk_manager"]
    end
    
    subgraph "User Interface"
        ContextManager["with TqApi() as api:<br/>Context manager support"]
        ExplicitClose["api.close()<br/>Explicit cleanup"]
        ExceptionHandling["Exception propagation<br/>Timeout, network errors"]
    end
    
    ContextManager --> TaskTracking
    ExplicitClose --> ChannelCleanup
    ReconnectTimer --> ConnectionMgmt
    DataValidation --> RiskChecks
```

Sources: [tqsdk/api.py:331-368](), [tqsdk/connect.py:50-60](), [tqsdk/connect.py:148-178]()

The `TqApi` class serves as the cornerstone of the TqSdk framework, providing a unified, event-driven interface that abstracts the complexities of market data access, order management, and real-time data processing while maintaining the flexibility needed for sophisticated quantitative trading strategies.

---

# Page: TqApi Basics

# TqApi Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/_static/demo_t10.png](doc/_static/demo_t10.png)
- [doc/_static/faq1.png](doc/_static/faq1.png)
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
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



This document covers the fundamental concepts and usage patterns for the `TqApi` class, which serves as the central hub for all TqSdk operations. It explains initialization patterns, authentication mechanisms, and the event-driven programming model that forms the foundation of TqSdk applications.

## TqApi Overview

The `TqApi` class is the core orchestrator of the TqSdk framework, serving as the single entry point for market data subscription, trading operations, and system coordination. Each application typically maintains exactly one `TqApi` instance that manages all connections, data flows, and asynchronous operations [tqsdk/api.py:92-97]().

### Core Responsibilities

```mermaid
graph TB
    TqApi["TqApi<br/>(Central Orchestrator)"]
    
    subgraph "Connection Management"
        TqConnect["TqConnect<br/>(WebSocket Handler)"]
        Reconnect["MdReconnectHandler<br/>(Reconnection Logic)"]
        Protocol["Diff Protocol<br/>(_merge_diff)"]
    end
    
    subgraph "Data Management"
        Memory["In-Memory Data Store<br/>(self._data)"]
        Updates["Data Updates<br/>(wait_update)"]
        Entity["Entity Class<br/>(Data Objects)"]
    end
    
    subgraph "Authentication"
        TqAuth["TqAuth<br/>(User Credentials)"]
        Permissions["Permission Validation"]
    end
    
    subgraph "Account Integration"
        TqSim["TqSim<br/>(Local Simulation)"]
        TqAccount["TqAccount<br/>(Broker Connection)"]
        TqKq["TqKq<br/>(Quick Simulation)"]
        TqCtp["TqCtp<br/>(Direct CTP)"]
    end
    
    TqApi --> TqConnect
    TqApi --> Memory
    TqApi --> TqAuth
    TqApi --> TqSim
    TqApi --> TqAccount
    TqApi --> TqCtp
    
    TqConnect --> Reconnect
    TqConnect --> Protocol
    Memory --> Updates
    Memory --> Entity
    TqAuth --> Permissions
```

**TqApi Architecture Components**

Sources: [tqsdk/api.py:92-139](), [tqsdk/api.py:250-281](), [tqsdk/connect.py:75-91](), [tqsdk/diff.py:63-64]()

## Basic Initialization Patterns

The `TqApi` constructor accepts several key parameters that determine the operating mode and capabilities of your application [tqsdk/api.py:99-104]().

### Minimal Initialization

```python
from tqsdk import TqApi, TqAuth

# Minimal setup with simulation account
api = TqApi(auth=TqAuth("user@example.com", "password"))
```

### Common Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `account` | `UnionTradeable` | Specifies trading account type (TqSim, TqAccount, TqKq, TqCtp, etc.) [tqsdk/api.py:109-139]() |
| `auth` | `TqAuth` | User authentication credentials (mandatory) [tqsdk/api.py:140-145]() |
| `backtest` | `TqBacktest` | Enables historical backtesting or replay mode [tqsdk/api.py:154-159]() |
| `web_gui` | `bool/str` | Activates web-based visualization interface [tqsdk/api.py:192-196]() |
| `debug` | `bool/str` | Controls debug logging output to file [tqsdk/api.py:160-178]() |

```mermaid
graph TB
    Init["TqApi.__init__"]
    
    subgraph "Parameter Processing"
        AuthProc["TqAuth Validation<br/>(lines 209-218)"]
        AccountProc["Account Initialization<br/>(lines 219-237)"]
        LoopProc["Event Loop Setup<br/>(lines 238-249)"]
    end
    
    subgraph "Initialization Sequence"
        DataInit["_data Entity Creation<br/>(line 250)"]
        ConnSetup["_setup_connection<br/>(line 280)"]
        SyncWait["Wait for Sync<br/>(lines 282-296)"]
    end
    
    Init --> AuthProc
    AuthProc --> AccountProc
    AccountProc --> LoopProc
    
    LoopProc --> DataInit
    DataInit --> ConnSetup
    ConnSetup --> SyncWait
```

**TqApi Initialization Flow**

Sources: [tqsdk/api.py:99-297](), [tqsdk/api.py:280-281]()

## Authentication with TqAuth

Authentication in TqSdk is mandatory and handled through the `TqAuth` class [tqsdk/auth.py:18](). It manages user credentials and permission validation for market data and trading services.

### TqAuth Configuration

The `TqAuth` class supports credentials in the form of a username/email and password [tqsdk/api.py:140-145]():

```python
# Standard authentication
from tqsdk import TqAuth
auth = TqAuth("tianqin@qq.com", "123456")
```

### Permission System
The authentication system validates access to:
- Market data for specific exchanges (e.g., CFFEX, SHFE) [tqsdk/objs_not_entity.py:59]().
- Professional features like historical data downloading and advanced backtesting.
- Expiration tracking for professional subscriptions [doc/version.rst:128]().

Sources: [tqsdk/auth.py:18-53](), [tqsdk/api.py:140-145](), [tqsdk/objs_not_entity.py:58-60]()

## Event-Driven Programming Model

TqSdk operates on an event-driven architecture centered around the `wait_update()` method, which serves as the primary synchronization point for all data updates and operations [tqsdk/api.py:2087-2134]().

### The wait_update() Cycle

```mermaid
graph TB
    Start["Main Loop"]
    WaitUpdate["api.wait_update()"]
    
    subgraph "wait_update Internal Logic"
        SendPending["Send Pending Requests<br/>(_send_pack)"]
        TaskExec["Execute Async Tasks<br/>(asyncio.gather)"]
        RecvData["Receive Server Diff<br/>(TqConnect)"]
        UpdateMem["Merge Diff to Data<br/>(_merge_diff)"]
        NotifyChans["Notify Update Channels<br/>(_register_update_chan)"]
    end
    
    subgraph "User Strategy"
        CheckChange["api.is_changing()"]
        Logic["Trading Logic"]
        Order["api.insert_order()"]
    end
    
    Start --> WaitUpdate
    WaitUpdate --> SendPending
    SendPending --> TaskExec  
    TaskExec --> RecvData
    RecvData --> UpdateMem
    UpdateMem --> NotifyChans
    NotifyChans --> CheckChange
    CheckChange --> Logic
    Logic --> Order
    Order --> WaitUpdate
```

**Event Loop Pattern with wait_update()**

### Key Characteristics

1. **Blocking Behavior**: `wait_update()` blocks until new data arrives or a deadline is reached [tqsdk/api.py:2087-2104]().
2. **Atomic Updates**: All data changes received in a single network packet are applied together before `wait_update()` returns [tqsdk/api.py:2128-2134]().
3. **Task Coordination**: Background tasks like `TargetPosTask` rely on `wait_update()` to drive their internal state machines [tqsdk/lib/target_pos_task.py]().
4. **Network I/O**: Actual network communication for `insert_order` and `cancel_order` is deferred until the next `wait_update()` call [doc/quickstart.rst:148-149]().

Sources: [tqsdk/api.py:2087-2134](), [doc/quickstart.rst:84-99](), [doc/usage/trade.rst:119-120]()

## Account Types

TqSdk supports multiple account types, categorized by their execution environment and connection method [tqsdk/api.py:75]().

### Account Type Classification

| Category | Classes | Description |
|----------|---------|-------------|
| **Simulation** | `TqSim`, `TqSimStock` | Local simulation using market data and configurable margin/commission [tqsdk/tradeable.py:75](). |
| **Quick Sim** | `TqKq`, `TqKqStock` | Cloud-based simulation via ShinnyTech servers [tqsdk/tradeable.py:75](). |
| **Live Broker** | `TqAccount` | Standard broker connection (e.g., "H海通期货") [tqsdk/tradeable.py:75](). |
| **Direct Access**| `TqCtp`, `TqRohon`, `TqJees`, `TqYida` | High-performance direct connections to specific trading gateways [tqsdk/api.py:75](). |
| **Multi-Account**| `TqMultiAccount`, `TqTradingUnit` | Orchestration of multiple accounts in a single API instance [tqsdk/api.py:53](). |

Sources: [tqsdk/api.py:75](), [tqsdk/api.py:109-139](), [tqsdk/tradeable.py:75]()

## Basic Usage Patterns

### Complete Initialization Example

```python
from tqsdk import TqApi, TqAuth, TqAccount

# Initialize with a live account and web GUI enabled
api = TqApi(
    account=TqAccount("H海通期货", "123456", "password"),
    auth=TqAuth("tianqin@qq.com", "123456"),
    web_gui=True
)

# Basic data subscription
quote = api.get_quote("SHFE.rb2310")

try:
    while True:
        api.wait_update()
        if api.is_changing(quote):
            print(f"Latest Price: {quote.last_price}")
finally:
    api.close() # Ensure connections are closed [tqsdk/api.py:2158-2169]()
```

### Resource Management
`TqApi` supports the context manager pattern to ensure proper resource cleanup (closing WebSocket connections and stopping background tasks) [tqsdk/api.py:2153-2156]().

```python
with TqApi(auth=TqAuth("user", "pass")) as api:
    # Logic here...
    pass # api.close() is called automatically
```

Sources: [tqsdk/api.py:2153-2169](), [doc/quickstart.rst:48-57](), [doc/usage/trade.rst:31-33]()

---

# Page: Data Access

# Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/usage/index.rst](doc/usage/index.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [doc/usage/targetpostask.rst](doc/usage/targetpostask.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This document covers the methods and mechanisms for accessing market data in TqSdk, including real-time quotes, historical K-line data, tick data, and data subscriptions. The `TqApi` class provides the primary interface for all data access operations.

For information about trading functions and order management, see [Trading Functions](#2.3). For details about the event-driven programming model, see [Event Model](#2.4).

## Overview

TqSdk's data access system is built around a unified subscription model where data is automatically updated and synchronized through the `wait_update()` mechanism. All data access methods return reference objects (entities) that are continuously updated as new data arrives from market data servers.

### Data Access Flow

"Natural Language Space" to "Code Entity Space" mapping:

```mermaid
graph TD
    ExternalSources["External Market Data Sources"]
    MDGateway["Market Data Gateway"]
    DiffProtocol["Diff Protocol (_merge_diff)"]
    TqConnect["TqConnect (WebSocket Handler)"]
    TqApi["TqApi (Data Access Interface)"]
    UserCode["User Strategy Code"]
    
    ExternalSources --> MDGateway
    MDGateway --> DiffProtocol
    DiffProtocol --> TqConnect
    TqConnect --> TqApi
    TqApi --> UserCode
    
    TqApi --> QuoteSubscription["get_quote()"]
    TqApi --> KlineSubscription["get_kline_serial()"]
    TqApi --> TickSubscription["get_tick_serial()"]
    TqApi --> HistoricalData["get_kline_data_series()"]
```

**Data Access Architecture**

Sources: [tqsdk/api.py:92-104](), [tqsdk/connect.py:75-91](), [tqsdk/diff.py:10-30]()

## Real-time Market Data

### Quote Data Access

The `get_quote()` method provides access to real-time market data and contract information for individual symbols.

```mermaid
graph LR
    GetQuote["TqApi.get_quote(symbol)"]
    QuoteObject["Quote (Entity Object)"]
    DataFields["Market Data Fields"]
    
    GetQuote --> QuoteObject
    QuoteObject --> DataFields
    
    DataFields --> LastPrice["last_price"]
    DataFields --> BidAsk["bid_price1 / ask_price1"]
    DataFields --> Volume["volume"]
    DataFields --> OpenInterest["open_interest"]
    DataFields --> TradingTime["trading_time (TradingTime object)"]
```

**Quote Data Structure and Access Methods**

The `get_quote()` method returns a `Quote` object containing comprehensive market data including price, volume, and contract information. For multiple contracts, `get_quote_list()` provides batch access and returns a `QuoteList` which can be awaited to ensure all data is loaded.

Sources: [tqsdk/api.py:371-436](), [tqsdk/api.py:439-490](), [tqsdk/objs.py:13-160](), [tqsdk/objs_not_entity.py:43-78]()

### Data Subscription Management

Subscriptions are managed internally by tracking requested symbols and sending `subscribe_quote` messages to the server.

```mermaid
graph TD
    UserRequest["User calls get_quote()"]
    RequestsTracking["TqApi._requests['quotes']"]
    SubscribeQuote["aid: 'subscribe_quote'"]
    DataUpdate["wait_update() loop"]
    QuoteUpdate["Quote entity updated in TqApi._data"]
    
    UserRequest --> RequestsTracking
    RequestsTracking --> SubscribeQuote
    SubscribeQuote --> DataUpdate
    DataUpdate --> QuoteUpdate
    
    RequestsTracking --> EnsureSymbol["TqApi._ensure_symbol()"]
    EnsureSymbol --> SymbolValidation["Symbol validation via ins_query"]
```

**Subscription Management Flow**

Sources: [tqsdk/api.py:492-532](), [tqsdk/api.py:246-251](), [tqsdk/objs_not_entity.py:57-68]()

## Historical Data Access

### K-line Data

The K-line data access system supports both real-time streaming and historical data retrieval via `pandas.DataFrame`.

| Method | Purpose | Data Updates | Use Case |
|--------|---------|--------------|----------|
| `get_kline_serial()` | Real-time K-line series | Continuous via `wait_update()` | Live strategy execution |
| `get_kline_data_series()` | Historical K-line data | Static snapshot | Data analysis and backtesting |

```mermaid
graph TD
    KlineRequest["TqApi.get_kline_serial(symbol, duration, length)"]
    SerialInit["TqApi._init_serial()"]
    ChartSubscription["aid: 'set_chart'"]
    DataFlow["K-line data updates via Diff"]
    PandasDF["TqDataFrame (pandas.DataFrame)"]
    
    KlineRequest --> SerialInit
    SerialInit --> ChartSubscription
    ChartSubscription --> DataFlow
    DataFlow --> PandasDF
    
    KlineRequest --> MultiContract["Multi-contract support"]
    MultiContract --> Alignment["Time-based alignment"]
```

**K-line Data Flow and Multi-contract Support**

Sources: [tqsdk/api.py:592-736](), [tqsdk/api.py:833-902](), [tqsdk/objs_not_entity.py:172-186]()

### Tick Data Access

Tick data provides the highest resolution market data available, including 5-level market depth.

```mermaid
graph LR
    TickSerial["TqApi.get_tick_serial()"]
    TickObject["Tick (Entity Object)"]
    TickFields["Tick Data Fields"]
    
    TickSerial --> TickObject
    TickObject --> TickFields
    
    TickFields --> Timestamp["datetime (nanoseconds)"]
    TickFields --> Price["last_price"]
    TickFields --> Depth["bid_price1-5 / ask_price1-5"]
    TickFields --> Volume["volume / amount"]
```

**Tick Data Structure**

Sources: [tqsdk/api.py:747-830](), [tqsdk/objs.py:247-307]()

## Data Objects and Fields

### Quote Object Structure

The `Quote` class contains comprehensive market data with the following key field categories:

| Field Category | Key Fields | Description |
|----------------|------------|-------------|
| Price Data | `last_price`, `open`, `high`, `low`, `close` | Current and session price information |
| Market Depth | `bid_price1-5`, `ask_price1-5`, `bid_volume1-5`, `ask_volume1-5` | 5-level order book |
| Volume/Interest | `volume`, `amount`, `open_interest` | Trading activity metrics |
| Contract Info | `price_tick`, `volume_multiple`, `trading_time` | Contract specifications |
| Derivative Fields | `underlying_symbol`, `strike_price`, `option_class` | Option/derivative information |
| New (v3.7+) | `position_limit`, `categories` | Risk limits and sector info |

Sources: [tqsdk/objs.py:13-160](), [doc/version.rst:125-127](), [doc/version.rst:222-226]()

### Data Series Structure

K-line and tick data are returned as `TqDataFrame` objects (subclass of `pandas.DataFrame`) with specific column structures:

- **K-line Columns**: `datetime`, `open`, `high`, `low`, `close`, `volume`, `open_oi`, `close_oi`.
- **Tick Columns**: `datetime`, `last_price`, `average`, `highest`, `lowest`, `bid_price1-5`, `ask_price1-5`, `bid_volume1-5`, `ask_volume1-5`.

Sources: [tqsdk/api.py:634-644](), [tqsdk/api.py:765-780](), [tqsdk/objs_not_entity.py:172-186]()

## Advanced Data Access Features

### Trading Status and Settlement

The API provides methods to query non-price market data:
- `get_trading_status(symbol)`: Returns a `TradingStatus` object containing `trade_status` (e.g., `AUCTIONORDERING`, `CONTINOUS`).
- `query_symbol_settlement(symbol, date)`: Returns historical settlement prices.
- `query_edb_data(series_id)`: Access to non-price economic data (EDB).

Sources: [tqsdk/api.py:534-574](), [tqsdk/api.py:1186-1215](), [tqsdk/objs.py:209-218](), [doc/version.rst:20-22]()

### Symbol Validation and GraphQL Querying

TqSdk uses a GraphQL-based query system (`ins_query`) for symbol validation and discovery.

```mermaid
graph TD
    SymbolRequest["Symbol requested (e.g. get_quote)"]
    EnsureSymbol["TqApi._ensure_symbol_async()"]
    ValidateCache["Check TqApi._data['symbols']"]
    QueryServer["aid: 'ins_query' (GraphQL)"]
    SymbolInfo["Contract information merged"]
    
    SymbolRequest --> EnsureSymbol
    EnsureSymbol --> ValidateCache
    ValidateCache --> QueryServer
    QueryServer --> SymbolInfo
    
    ValidateCache --> CacheHit["Cache hit - return immediately"]
    QueryServer --> ServerResponse["Contract details from server"]
```

**Symbol Validation Process**

Sources: [tqsdk/api.py:492-532](), [tqsdk/objs_not_entity.py:81-93](), [tqsdk/symbols.py:1-50]()

### Data Caching and Efficiency

- **Request Tracking**: `TqApi._requests` tracks active subscriptions to avoid redundant network traffic.
- **DataSeries**: The `DataSeries` class manages historical data chunks and local caching.
- **Diff Protocol**: Only changed data fields are transmitted over the network and merged into the local `_data` state.

Sources: [tqsdk/api.py:246-251](), [tqsdk/data_series.py:1-46](), [tqsdk/diff.py:10-30]()

---

# Page: Trading Functions

# Trading Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/order.rst](doc/advanced/order.rst)
- [doc/advanced/pandas.rst](doc/advanced/pandas.rst)
- [doc/advanced/processing.rst](doc/advanced/processing.rst)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/account.py](tqsdk/account.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



This page provides a technical deep dive into the trading functions of TqSdk, covering order placement, cancellation, and the management of accounts and positions. These functions form the core of the trading execution layer, interfacing between user strategy code and the underlying trading gateways.

## Overview

Trading functions in TqSdk are primarily exposed through the `TqApi` class. The system uses an asynchronous, event-driven model where trading commands (like `insert_order`) are sent to a server, and state updates (like order fills or position changes) are received via a data synchronization protocol and made available after a `wait_update()` call.

### Trading Entity Relationship

The following diagram maps the relationship between high-level trading actions and the internal code entities that manage them.

**Diagram: Trading Action to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        place_order["Place Order"]
        cancel_order_action["Cancel Order"]
        check_pos["Check Position"]
        check_acc["Check Account"]
    end

    subgraph "Code Entity Space (tqsdk/api.py)"
        TqApi_insert["TqApi.insert_order()"]
        TqApi_cancel["TqApi.cancel_order()"]
        TqApi_pos["TqApi.get_position()"]
        TqApi_acc["TqApi.get_account()"]
    end

    subgraph "Data Objects (tqsdk/objs.py)"
        Order_Obj["Order Class"]
        Position_Obj["Position Class"]
        Account_Obj["Account Class"]
        Trade_Obj["Trade Class"]
    end

    place_order --> TqApi_insert
    cancel_order_action --> TqApi_cancel
    check_pos --> TqApi_pos
    check_acc --> TqApi_acc

    TqApi_insert -- returns --> Order_Obj
    TqApi_cancel -- modifies --> Order_Obj
    TqApi_pos -- returns --> Position_Obj
    TqApi_acc -- returns --> Account_Obj
    TqApi_insert -- generates --> Trade_Obj
```
**Sources:** [tqsdk/api.py:2083-2145](), [tqsdk/api.py:2336-2380](), [tqsdk/objs.py:310-650]()

## Order Management

### Order Insertion (`insert_order`)

The `insert_order` method is the primary entry point for trade execution. It performs local validation before generating a unique `order_id` and transmitting the request to the trading gateway.

**Implementation Details:**
- **Validation:** Calls `_check_insert_order` to verify parameters like symbol format, direction (BUY/SELL), and offset (OPEN/CLOSE/CLOSETODAY) [tqsdk/api.py:2130-2140]().
- **ID Generation:** Uses `_generate_uuid()` to create a tracking ID [tqsdk/api.py:2142]().
- **Data Flow:** Packages the order into a dictionary with `aid: "insert_order"` and sends it via `_send_pack()` [tqsdk/api.py:2144]().

**Function Signature:**
```python
def insert_order(self, symbol: str, direction: str, offset: str, volume: int, 
                 limit_price: Union[str, float, None] = None, 
                 advanced: Union[str, None] = None) -> Order:
```

### Order Cancellation (`cancel_order`)

Orders can be cancelled by passing either the `order_id` string or the `Order` object itself.

**Implementation Details:**
- If an `Order` object is passed, the API extracts the `order_id` [tqsdk/api.py:2372]().
- It sends a packet with `aid: "cancel_order"` containing the `order_id` [tqsdk/api.py:2378]().
- The API does not immediately change the order status; it waits for the server's confirmation via the `rtn_data` stream [tqsdk/api.py:2380]().

**Sources:** [tqsdk/api.py:2083-2145](), [tqsdk/api.py:2336-2380]()

## Account and Position Management

TqSdk maintains a local "memory database" of the account state, which is updated incrementally via the Diff protocol.

### Account Monitoring (`get_account`)
Returns an `Account` object (or `SecurityAccount` for stocks). This object contains real-time financial metrics:
- `balance`: Total equity including floating P&L [tqsdk/objs.py:328]().
- `available`: Funds available for new margins [tqsdk/objs.py:329]().
- `risk_ratio`: Current account risk level [tqsdk/objs.py:348]().

### Position Tracking (`get_position`)
Returns a `Position` object for a specific symbol. It tracks:
- `pos_long` / `pos_short`: Total volume held [tqsdk/objs.py:439-440]().
- `pos_long_today` / `pos_short_today`: Intraday positions [tqsdk/objs.py:441-442]().
- `float_profit`: Unrealized profit based on the latest market price [tqsdk/objs.py:433]().

**Diagram: Data Flow for Trading Updates**
```mermaid
graph LR
    subgraph "Trading Gateway"
        GW["Gateway Server"]
    end

    subgraph "TqSdk Internal (tqsdk/connect.py)"
        Conn["TqConnect"]
        Recv["_recv_chan"]
    end

    subgraph "Memory State (tqsdk/api.py)"
        Data["self._data (Entity Tree)"]
        Merge["_merge_diff()"]
    end

    GW -- "Diff Packet (rtn_data)" --> Conn
    Conn --> Recv
    Recv -- "JSON payload" --> Merge
    Merge -- "Update Fields" --> Data
    Data -- "Notify" --> User["User Strategy (wait_update)"]
```
**Sources:** [tqsdk/connect.py:148-176](), [tqsdk/api.py:1655-1685](), [tqsdk/api.py:1755-1785](), [tqsdk/diff.py:63-64]()

## Automated Position Management: TargetPosTask

For higher-level strategy development, TqSdk provides `TargetPosTask`, which automates the transition from a current position to a target volume.

**Key Characteristics:**
- **Singleton Pattern:** Managed by `TargetPosTaskSingleton` to ensure only one task exists per account/symbol pair [tqsdk/lib/target_pos_task.py:22-35]().
- **Execution Logic:** It does not place orders immediately. Instead, it calculates the required change and issues `insert_order` or `cancel_order` commands during the API's `wait_update()` cycle [tqsdk/lib/target_pos_task.py:76-78]().
- **Price Strategies:** Supports "ACTIVE" (aggressive/market-crossing) and "PASSIVE" (queueing) price types [tqsdk/lib/target_pos_task.py:100-103]().

**Sources:** [tqsdk/lib/target_pos_task.py:22-124]()

## Summary of Trading Objects

| Class | Purpose | Key Fields | Source |
| :--- | :--- | :--- | :--- |
| `Order` | Represents a single order | `status`, `volume_left`, `limit_price` | [tqsdk/objs.py:458]() |
| `Trade` | Represents a specific fill | `price`, `volume`, `trade_date_time` | [tqsdk/objs.py:526]() |
| `Position` | Holds contract-level totals | `pos_long`, `pos_short`, `float_profit` | [tqsdk/objs.py:357]() |
| `Account` | Financial overview | `balance`, `available`, `margin` | [tqsdk/objs.py:310]() |

**Sources:** [tqsdk/objs.py:310-570]()

---

# Page: Event Model

# Event Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/index.rst](doc/advanced/index.rst)
- [doc/conf.py](doc/conf.py)
- [doc/images/system.drawio](doc/images/system.drawio)
- [doc/images/wait_update.png](doc/images/wait_update.png)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/make.bat](doc/make.bat)
- [doc/profession.rst](doc/profession.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/framework.rst](doc/usage/framework.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



This document explains TqSdk's event-driven architecture, focusing on the core mechanisms of `wait_update()`, `is_changing()`, and the asynchronous event system that coordinates data flow and strategy execution.

## Overview

TqSdk implements a single-threaded, event-driven architecture where all data updates, trading operations, and strategy logic are coordinated through a central event loop managed by `TqApi` [tqsdk/api.py:92-97](). The system processes incoming data packets sequentially, maintains an in-memory business data snapshot, and provides mechanisms for strategies to react to specific data changes using a "diff" protocol [tqsdk/api.py:6-9]().

The event model is built around three core concepts:
- **Data Updates**: Changes propagated through the DIFF protocol and merged into a local memory tree [tqsdk/diff.py:63-64]().
- **Event Detection**: Mechanisms to identify what changed between updates using `is_changing`.
- **Asynchronous Coordination**: Managing concurrent tasks (like `TargetPosTask`) within the single-threaded model [tqsdk/api.py:18-31]().

## Core Event Loop

### wait_update() Mechanism

The `wait_update()` function is the heart of TqSdk's event system. It is a blocking function that drives the entire SDK's internal state machine [tqsdk/api.py:1608-1612]().

**Wait Update Logic Flow**
Title: TqApi.wait_update Execution Flow
```mermaid
flowchart TD
    A["Strategy calls wait_update(deadline)"] --> B["_send_chan.send(pending_packs)"]
    B --> C["Execute asyncio.gather(background_tasks)"]
    C --> D["Wait for _recv_chan packet or deadline"]
    D --> E["_merge_diff() updates _data Entity"]
    E --> F["Clear and rebuild _diffs set"]
    F --> G["Notify register_update_notify listeners"]
    G --> H["Return True (updated) or False (timeout)"]
```

**Key responsibilities of wait_update():**
- Flushes the outgoing message queue to the network [tqsdk/api.py:1674-1675]().
- Drives background tasks like `TargetPosTask` or `DataDownloader` [tqsdk/api.py:1639-1641]().
- Blocks until a new data packet arrives from the server or a `deadline` is reached [tqsdk/api.py:1652-1662]().
- Updates the internal `_data` snapshot which contains quotes, accounts, and orders [tqsdk/api.py:7-8]().

Sources: [tqsdk/api.py:1608-1687](), [tqsdk/api.py:7-11]()

### Data Update Processing

When `wait_update()` receives a data packet, it uses `_merge_diff` to apply incremental updates to the local `Entity` tree.

Title: Data Flow from Network to Entity Space
```mermaid
sequenceDiagram
    participant Net as TqConnect (WebSocket)
    participant API as TqApi (Logic)
    participant Data as _data (Entity Tree)
    participant S as Strategy (User Code)
    
    Net->>API: rtn_data (JSON Diff Packet)
    API->>API: _merge_diff(self._data, packet)
    Note right of API: tqsdk/diff.py:63
    API->>Data: Update specific nodes (e.g. last_price)
    API->>API: Record path in self._diffs
    API->>S: wait_update() returns True
    S->>API: is_changing(obj)
    API->>S: Boolean result
```

The system maintains several internal structures to track updates:
- `_data`: The root `Entity` object representing the full state [tqsdk/api.py:246]().
- `_diffs`: A set of paths that were modified in the current update cycle [tqsdk/api.py:256]().
- `_requests`: Tracks active subscriptions to avoid redundant network calls [tqsdk/api.py:261]().

Sources: [tqsdk/api.py:246-261](), [tqsdk/diff.py:63-70](), [tqsdk/entity.py:1-20]()

## Change Detection System

### is_changing() Function

The `is_changing(obj, [field])` function allows strategies to detect exactly what data changed during the last `wait_update()` call [tqsdk/api.py:1705-1710]().

Title: Change Detection Logic
```mermaid
flowchart LR
    A["is_changing(obj, field)"] --> B["Get obj._path"]
    B --> C{"Is path in _diffs?"}
    C -->|No| D["Return False"]
    C -->|Yes| E{"Is field provided?"}
    E -->|No| F["Return True"]
    E -->|Yes| G{"Is obj.path + field in _diffs?"}
    G -->|Yes| H["Return True"]
    G -->|No| I["Return False"]
```

**Implementation Details:**
- Every `Entity` object (Quote, Order, Account) knows its own path in the `_data` tree [tqsdk/entity.py:15-20]().
- `is_changing` performs a set lookup against `self._diffs` using these paths [tqsdk/api.py:1744-1755]().
- It supports checking for specific fields (e.g., `is_changing(quote, "last_price")`) or entire objects [tqsdk/api.py:1705-1715]().

Sources: [tqsdk/api.py:1705-1760](), [tqsdk/entity.py:10-25]()

## Update Notification System

### Channel-based Communication

TqSdk uses an internal asynchronous channel system (`TqChan`) to bridge the networking layer and the API layer [tqsdk/channel.py:1-15]().

Title: Internal Component Interconnects
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        Conn["TqConnect (tqsdk/connect.py)"]
        API["TqApi (tqsdk/api.py)"]
        ChanR["_recv_chan (TqChan)"]
        ChanS["_send_chan (TqChan)"]
    end

    Conn -- "Push Data" --> ChanR
    ChanR -- "Read Packets" --> API
    API -- "Queue Commands" --> ChanS
    ChanS -- "Network Send" --> Conn
```

The `TqConnect` class handles the physical WebSocket connection and pushes raw JSON packets into `_recv_chan` [tqsdk/connect.py:140-148](). `TqApi` then consumes these in its main loop.

Sources: [tqsdk/api.py:265-270](), [tqsdk/connect.py:140-180](), [tqsdk/channel.py:1-30]()

### register_update_notify

For advanced asynchronous programming, TqSdk provides `register_update_notify(obj)`. This returns an async context manager that yields whenever the specified object is updated [tqsdk/api.py:1815-1820]().

**Workflow:**
1. Call `register_update_notify(quote)`.
2. Use `async for _ in update_chan:` to wait for updates [tqsdk/objs_not_entity.py:30-33]().
3. This is used internally by classes like `QuoteList` to ensure data is ready before returning to the user [tqsdk/objs_not_entity.py:57-65]().

Sources: [tqsdk/api.py:1815-1870](), [tqsdk/objs_not_entity.py:27-40]()

## Asynchronous Event Coordination

### Task Management

`TqApi` inherits from `TqBaseApi` and manages an internal `asyncio` event loop [tqsdk/api.py:92](). It tracks several categories of tasks:
- **Core Tasks**: WebSocket readers/writers [tqsdk/api.py:283]().
- **Data Extension Tasks**: Tasks for calculating indicators or managing data series [tqsdk/api.py:285]().
- **User Tasks**: Tasks created via `api.create_task()` which are guaranteed to be driven by `wait_update()` [tqsdk/api.py:1783-1785]().

### Event Ordering

The system guarantees that:
1. **Outgoing packets** are sent before waiting for new data [tqsdk/api.py:1674]().
2. **Background tasks** (like `TargetPosTask`) run their logic cycle within every `wait_update` [tqsdk/api.py:1639]().
3. **Snapshot Consistency**: The `_data` tree is only updated when `wait_update` is called, preventing race conditions where data changes in the middle of a strategy's calculation block [tqsdk/api.py:1608-1615]().

Sources: [tqsdk/api.py:1608-1687](), [tqsdk/api.py:1783-1800]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tqsdk/datetime.py](tqsdk/datetime.py)
- [tqsdk/ins_schema.py](tqsdk/ins_schema.py)
- [tqsdk/utils.py](tqsdk/utils.py)

</details>



This document covers the utility functions and helper methods available in TqApi that support query operations, data retrieval, and system utilities. These functions provide essential services for querying contract information, retrieving historical data series, managing trading calendars, and other auxiliary operations.

For information about the main trading and market data functions, see [Data Access](#2.2) and [Trading Functions](#2.3). For technical analysis functions, see [Technical Analysis](#5).

## Query Functions

TqApi provides a comprehensive set of query functions for retrieving contract information, market data, and trading statistics. These functions use GraphQL queries to fetch data from TqSdk's symbol services.

Contract Query Functions Diagram:
```mermaid
graph TB
    subgraph "Basic Query Functions"
        query_quotes["query_quotes()"] 
        query_cont_quotes["query_cont_quotes()"]
        query_symbol_info["query_symbol_info()"]
    end
    
    subgraph "Option Query Functions"
        query_options["query_options()"]
        query_atm_options["query_atm_options()"]
        query_all_level_options["query_all_level_options()"]
        query_all_level_finance_options["query_all_level_finance_options()"]
        query_option_greeks["query_option_greeks()"]
    end
    
    subgraph "Market Statistics"
        query_symbol_ranking["query_symbol_ranking()"]
        query_his_cont_quotes["query_his_cont_quotes()"]
        query_symbol_settlement["query_symbol_settlement()"]
    end
    
    subgraph "Output Types"
        SymbolList["SymbolList"]
        SymbolLevelList["SymbolLevelList"] 
        TqSymbolDataFrame["TqSymbolDataFrame"]
        TqSymbolRankingDataFrame["TqSymbolRankingDataFrame"]
        TqOptionGreeksDataFrame["TqOptionGreeksDataFrame"]
        TqMdSettlementDataFrame["TqMdSettlementDataFrame"]
    end
    
    query_quotes --> SymbolList
    query_cont_quotes --> SymbolList
    query_options --> SymbolList
    query_atm_options --> SymbolList
    query_all_level_options --> SymbolLevelList
    query_all_level_finance_options --> SymbolLevelList
    query_symbol_info --> TqSymbolDataFrame
    query_symbol_ranking --> TqSymbolRankingDataFrame
    query_option_greeks --> TqOptionGreeksDataFrame
    query_symbol_settlement --> TqMdSettlementDataFrame
```

### Contract Information Queries

**`query_quotes(ins_class, exchange_id, product_id, expired)`** - Query contracts by classification.

**`query_cont_quotes(ins_class, exchange_id, product_id, has_night)`** - Query continuous contracts (main contracts).

**`query_symbol_info(symbols)`** - Batch query detailed symbol information including trading parameters, expiration dates, and exchange details.

Sources: [tqsdk/api.py:1484-1750]()

### Option Contract Queries

**Option Query System:**
```mermaid
graph LR
    subgraph "Option Query Input"
        underlying_symbol["underlying_symbol"]
        price_range["price_range"] 
        option_class["option_class (CALL/PUT)"]
        nearbys["nearbys (expiry months)"]
    end
    
    subgraph "Query Functions"
        query_options["query_options()"]
        query_atm_options["query_atm_options()"]
        query_all_level_options["query_all_level_options()"]
        query_all_level_finance_options["query_all_level_finance_options()"]
    end
    
    subgraph "Output Structure"
        in_money["In-the-money Options"]
        at_money["At-the-money Options"] 
        out_money["Out-of-the-money Options"]
    end
    
    underlying_symbol --> query_options
    price_range --> query_atm_options
    option_class --> query_all_level_options
    nearbys --> query_all_level_finance_options
    
    query_all_level_options --> in_money
    query_all_level_options --> at_money
    query_all_level_options --> out_money
```

**`query_options(underlying_symbol, option_class, price_range, nearbys)`** - Query option contracts for a specific underlying.

**`query_atm_options(underlying_symbol, price_level, option_class)`** - Query at-the-money options at specific price levels.

**`query_option_greeks(symbols)`** - Calculate and retrieve option Greeks (delta, gamma, theta, vega, rho) and implied volatility.

Sources: [tqsdk/api.py:1750-2200]()

## Data Series Functions

TqApi provides specialized functions for retrieving historical data series over specified time periods.

**`get_kline_data_series(symbol, duration_seconds, start_dt, end_dt, adj_type=None)`**
Retrieves K-line data for a specified time range with caching support. Professional version users only.

**`get_tick_data_series(symbol, start_dt, end_dt, adj_type=None)`**
Retrieves tick data for a specified time range with caching support. Professional version users only.

Sources: [tqsdk/api.py:832-950]()

## Trading Calendar and Time Utilities

The `tqsdk.datetime` module provides critical time conversion and trading session logic.

**`get_trading_calendar(start_dt, end_dt)`**
Retrieves trading calendar information including trading days and holidays.

**Time Conversion Utilities:**
- `_convert_to_cst_datetime(user_dt)`: Ensures all input time is handled in the China Standard Time (CST) zone [tqsdk/datetime.py:22-30]().
- `_datetime_to_timestamp_nano(dt)`: Converts a datetime object to a nanosecond timestamp, which is the standard internal time format for TqSdk [tqsdk/datetime.py:50-55]().
- `_is_in_trading_time(quote, current_datetime, local_time_record)`: Determines if a given time falls within the trading sessions of a specific contract [tqsdk/datetime.py:125-135]().

Sources: [tqsdk/api.py:2200-2300](), [tqsdk/datetime.py:1-153]()

## Change Detection and Data Monitoring

**`is_changing(obj, fields=None)`**
Determines whether specific data objects or fields have been updated since the last `wait_update()` call.

**`wait_update(deadline=None)`**
Blocks execution until new data arrives or deadline is reached. Returns `True` if data was updated.

Sources: [tqsdk/api.py:2800-3200]()

## System Utility Functions

### UUID Generation and Internal Utilities

TqSdk uses internal utility functions for system operation, located primarily in `tqsdk/utils.py`.

Internal Utility System:
```mermaid
graph TB
    subgraph "UUID Generation"
        _generate_uuid["_generate_uuid()"]
        RD["Random Generator"]
        secrets["secrets.randbits(128)"]
    end
    
    subgraph "Symbol Processing"
        _query_for_quote["_query_for_quote()"]
        ins_schema["ins_schema"]
        Operation["sgqlc.operation.Operation"]
    end
    
    subgraph "Trading Time Management" 
        night_trading_table["night_trading_table"]
        _quotes_add_night["_quotes_add_night()"]
    end
    
    subgraph "Data Processing"
        _bisect_value["_bisect_value()"]
        BlockManagerUnconsolidated["BlockManagerUnconsolidated"]
        _get_dividend_factor["_get_dividend_factor()"]
    end
    
    secrets --> RD
    RD --> _generate_uuid
    _generate_uuid --> OrderIDs["Order IDs"]
    _generate_uuid --> ChartIDs["Chart IDs"]
    
    Operation --> _query_for_quote
    ins_schema --> _query_for_quote
    _query_for_quote --> GraphQLQueries["GraphQL Queries"]
    
    night_trading_table --> _quotes_add_night
    _quotes_add_night --> QuotesObj["Quotes Object"]
```

**Key Internal Functions:**
- `_generate_uuid(prefix='')`: Generates unique 128-bit identifiers. It uses a random seed initialized with `secrets.randbits` to prevent duplicate IDs across multiple strategy instances [tqsdk/utils.py:20-36]().
- `_reinit_rd()`: A fork-safe re-initializer for the random engine, registered via `os.register_at_fork` to ensure child processes generate unique UUIDs [tqsdk/utils.py:23-32]().
- `_query_for_quote(symbol, single_symbol_set)`: Constructs GraphQL queries for fetching instrument info. It handles batching for multiple symbols to optimize network usage [tqsdk/utils.py:39-71]().
- `_quotes_add_night(quotes)`: A patch utility that injects night trading session information into quote objects based on the `night_trading_table` if the exchange file is missing them [tqsdk/utils.py:123-131]().
- `_bisect_value(a, x, priority="right")`: An enhanced binary search that returns the value (not index) and allows priority selection when the target is equidistant between two elements [tqsdk/utils.py:133-153]().
- `BlockManagerUnconsolidated`: A specialized subclass of pandas `BlockManager` that prevents automatic consolidation of blocks, ensuring K-line data updates are not suppressed by pandas optimization [tqsdk/utils.py:156-163]().

Sources: [tqsdk/utils.py:1-163]()

### GraphQL Schema and Validation

The `tqsdk/ins_schema.py` file defines the GraphQL schema for instrument queries and includes a monkey-patch for validation.

**Input Validation:**
TqSdk patches `sgqlc.types.Arg.__to_graphql_input__` to prevent the use of empty strings or empty lists in GraphQL variables, raising an exception if invalid inputs are detected [tqsdk/ins_schema.py:13-22]().

**Schema Interfaces:**
- `basic`: Defines standard fields like `instrument_id`, `exchange_id`, and `price_tick` [tqsdk/ins_schema.py:95-166]().
- `tradeable`: Contains trading limits and multipliers [tqsdk/ins_schema.py:206-219]().

Sources: [tqsdk/ins_schema.py:1-219]()

## Integration with Core Systems

These utility functions integrate throughout TqSdk's architecture:

```mermaid
graph TB
    subgraph "Core API Integration"
        TqApi["TqApi"] --> UUIDs["UUID Generation<br/>(_generate_uuid)"]
        TqApi --> SymbolQueries["Symbol Queries<br/>(_query_for_quote)"]
        TqApi --> TradingTimes["Trading Times<br/>(_quotes_add_night)"]
    end
    
    subgraph "Data Systems Integration"
        DataSeries["Data Series"] --> DataFrameUtils["DataFrame Utilities<br/>(BlockManagerUnconsolidated)"]
        StockData["Stock Data"] --> DividendUtils["Dividend Utilities<br/>(_get_dividend_factor)"]
    end
    
    subgraph "Time Management"
        TqApi --> CSTConv["CST Conversion<br/>(_convert_to_cst_datetime)"]
        TqApi --> TradeTimeCheck["Session Check<br/>(_is_in_trading_time)"]
    end
    
    subgraph "Multi-Process Support"
        ProcessFork["Process Fork"] --> UUIDReinit["UUID Reinitialization<br/>(_reinit_rd)"]
    end
```

Sources: [tqsdk/utils.py:1-163](), [tqsdk/datetime.py:1-153]()

---

# Page: Account System

# Account System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



The Account System in TqSdk provides authentication, account management, and multi-account trading capabilities. This system handles user authentication via `TqAuth`, manages different types of trading accounts (simulation, real, and direct broker connections), and enables simultaneous operation of multiple accounts through `TqMultiAccount`.

For information about the Core API that uses these accounts, see [Core API](#2). For trading strategies that operate across accounts, see [Trading Strategies](#4).

## Authentication

The authentication system in TqSdk is built around the `TqAuth` class, which manages user credentials and JWT token authentication with the Shinny authentication server. It handles login, token refreshing, and queries for account expiration dates.

```mermaid
graph TB
    subgraph "UserSpace [Natural Language]"
        UserCredentials["User Credentials<br/>'username + password'"]
    end

    subgraph "CodeEntitySpace [tqsdk/auth.py]"
        TqAuth["class TqAuth"]
        Login["TqAuth.login()"]
        RequestToken["TqAuth._request_token()"]
        GetExpire["TqAuth.expire_datetime"]
    end

    subgraph "ExternalSpace"
        AuthServer["auth.shinnytech.com<br/>Authentication Server"]
        JWTToken["JWT Token<br/>Session Management"]
    end
    
    UserCredentials --> TqAuth
    TqAuth --> Login
    Login --> RequestToken
    RequestToken --> AuthServer
    AuthServer --> JWTToken
    JWTToken --> TqAuth
    TqAuth --> GetExpire
```

For details, see [Authentication](#3.1).

Sources: [tqsdk/auth.py:18-53](), [tqsdk/auth.py:105-130](), [tqsdk/__init__.py:8]()

## Account Type Hierarchy

TqSdk supports multiple account types organized into two main categories: simulation accounts and real trading accounts (OTG - Over The Gateway). Each account type inherits from either `BaseSim` or `BaseOtg` base classes.

```mermaid
graph TB
    subgraph "Account Types"
        BaseSim["class BaseSim<br/>Simulation Base Class"]
        BaseOtg["class BaseOtg<br/>Real Account Base Class"]
    end
    
    subgraph "Simulation Accounts"
        TqSim["class TqSim<br/>Internal Simulation"]
        TqSimStock["class TqSimStock<br/>Stock Simulation"]
    end
    
    subgraph "Kuaqi Accounts"
        TqKq["class TqKq<br/>Kuaqi Futures Simulation"]
        TqKqStock["class TqKqStock<br/>Kuaqi Stock Simulation"]
    end
    
    subgraph "Real Trading Accounts"
        TqAccount["class TqAccount<br/>Generic Real Account"]
        TqZq["class TqZq<br/>Zhengquan Account"]
    end
    
    subgraph "Direct Broker Connections"
        TqCtp["class TqCtp<br/>CTP Direct Connection"]
        TqRohon["class TqRohon<br/>Rohon Asset Management"]
        TqJees["class TqJees<br/>Jees Securities"]
        TqYida["class TqYida<br/>Yida Securities"]
    end
    
    subgraph "Multi-Strategy System"
        TqTradingUnit["class TqTradingUnit<br/>Trading Unit Manager"]
    end
    
    BaseSim --> TqSim
    BaseSim --> TqSimStock
    BaseOtg --> TqKq
    BaseOtg --> TqKqStock
    BaseOtg --> TqAccount
    BaseOtg --> TqZq
    BaseOtg --> TqCtp
    BaseOtg --> TqRohon
    BaseOtg --> TqJees
    BaseOtg --> TqYida
    BaseOtg --> TqTradingUnit
```

For details, see [Account Types](#3.2).

Sources: [tqsdk/tradeable/__init__.py:7-10](), [tqsdk/tradeable/otg/__init__.py:6-13](), [tqsdk/__init__.py:7]()

## Simulation Accounts

Simulation accounts provide risk-free trading environments. TqSdk offers internal simulation (matching against market data locally) and Kuaqi simulation (matching on Shinny servers).

| Account Type | Purpose | Market Support | Base Class |
|-------------|---------|----------------|------------|
| `TqSim` | Internal simulation | Futures | `BaseSim` |
| `TqSimStock` | Internal stock simulation | Stocks | `BaseSim` |
| `TqKq` | Kuaqi futures simulation | Futures | `BaseOtg` |
| `TqKqStock` | Kuaqi stock simulation | Stocks | `BaseOtg` |

Internal simulation accounts use `BaseSim`, while `TqKq` variants are treated as external gateways via `BaseOtg`.

Sources: [tqsdk/tradeable/sim/__init__.py:9-10](), [tqsdk/tradeable/otg/tqkq.py:8](), [tqsdk/multiaccount.py:81]()

## Real Trading Accounts

Real trading accounts connect to actual brokers. TqSdk supports generic accounts and direct protocol connections for lower latency or specific broker requirements.

### Generic and Direct Connections
- `TqAccount`: The standard interface for most futures broker connections.
- `TqCtp`, `TqRohon`, `TqJees`, `TqYida`: Direct connections to specific trading backends/brokers.

For details, see [Direct Broker Connections](#3.4).

Sources: [tqsdk/tradeable/otg/__init__.py:6-13](), [tqsdk/auth.py:150-167]()

## Multi-Account Management

The `TqMultiAccount` class enables simultaneous operation of multiple trading accounts within a single `TqApi` instance. It handles routing orders to specific accounts and aggregating position/account data.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Strategy["'Trading Strategy'"]
        MultiAcc["'Multi-Account Manager'"]
    end

    subgraph "Code Entity Space [tqsdk/multiaccount.py]"
        TqMultiAccount["class TqMultiAccount"]
        AccountList["_account_list"]
        CheckValid["_check_valid()"]
        SetupConn["_setup_connection()"]
        MapConnId["_map_conn_id"]
    end

    subgraph "Code Entity Space [tqsdk/api.py]"
        TqApi["class TqApi"]
        InsertOrder["TqApi.insert_order(..., account=acc)"]
    end
    
    Strategy --> TqApi
    TqApi --> InsertOrder
    InsertOrder --> TqMultiAccount
    TqMultiAccount --> CheckValid
    CheckValid --> AccountList
    TqMultiAccount --> SetupConn
    SetupConn --> MapConnId
```

### Key Features
1. **Account Routing**: Functions like `insert_order` and `get_position` use an `account` parameter to route requests [tqsdk/multiaccount.py:28-30]().
2. **Connection Chaining**: The `_setup_connection` method chains multiple account communication channels (`TqChan`) to the API [tqsdk/multiaccount.py:128-145]().
3. **Validation**: `_check_valid` ensures the provided account instance exists within the managed list [tqsdk/multiaccount.py:91-102]().

For details, see [Multi-Account Trading](#3.3).

Sources: [tqsdk/multiaccount.py:18-80](), [tqsdk/multiaccount.py:128-145]()

## Trading Unit System

The `TqTradingUnit` class provides a specialized account management system that allows running independent trading strategies (units) within a single physical account. It acts as a virtual account layer that handles internal position accounting and order attribution.

Sources: [tqsdk/tradeable/otg/tqtradingunit.py:13](), [tqsdk/__init__.py:7]()

## Data Extensions for Accounts

The `DataExtension` class enriches raw account data with calculated fields to simplify strategy logic. It processes the data diffs received from gateways and adds fields such as `is_dead`, `is_online`, and `trade_price` to order objects [tqsdk/data_extension.py:11-40]().

| Field | Description |
|-------|-------------|
| `is_dead` | True if the order status is `FINISHED` [tqsdk/data_extension.py:151]() |
| `is_online` | True if the order has an exchange ID and is `ALIVE` [tqsdk/data_extension.py:152]() |
| `trade_price` | The average filled price calculated from individual trades [tqsdk/data_extension.py:162-165]() |

Sources: [tqsdk/data_extension.py:11-40](), [tqsdk/data_extension.py:143-166]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/index.rst](doc/advanced/index.rst)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/profession.rst](doc/profession.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [doc/usage/shinny_account.rst](doc/usage/shinny_account.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/tradeable/sim/basesim.py](tqsdk/tradeable/sim/basesim.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This document covers the TqSdk authentication system, specifically the `TqAuth` class and its role in user credential management, token-based authentication, and permission validation. For information about account types and trading setup, see **3.2 Account Types**.

## Overview

The TqSdk authentication system provides secure access to market data and trading services through a centralized authentication mechanism. All TqSdk operations require valid authentication credentials provided through the `TqAuth` class, which manages user login, token lifecycle, and permission validation.

The authentication system consists of three main components:
- **Credential Management**: Handles user credentials and secure communication with authentication servers.
- **Token Management**: Manages JWT access and refresh tokens for API authorization.
- **Permission Validation**: Enforces feature and symbol-level access controls based on user subscriptions.

Sources: [tqsdk/auth.py:18-52](), [doc/quickstart.rst:40-57](), [doc/usage/trade.rst:7-13]()

## TqAuth Class

The `TqAuth` class ([tqsdk/auth.py:18-52]()) serves as the primary interface for user authentication in TqSdk. It encapsulates user credentials, manages authentication tokens, and provides methods for permission validation. The authentication service URL is configurable via the `TQ_AUTH_URL` environment variable, defaulting to `https://auth.shinnytech.com` ([tqsdk/auth.py:40]()).

### Basic Usage

```python
from tqsdk import TqApi, TqAuth

# Create authentication instance
auth = TqAuth("快期账户", "账户密码")

# Use with TqApi
api = TqApi(auth=auth)
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_name` | str | [Required] Shinny account identifier (email, username, or phone number) |
| `password` | str | [Required] Account password |

Sources: [tqsdk/auth.py:21-37](), [doc/quickstart.rst:69-72]()

### Key Properties and Methods

| Method/Property | Description | Implementation |
|----------------|-------------|----------------|
| `expire_datetime` | Returns the authorization expiration date (CST/UTC+8) | [tqsdk/auth.py:63-100]() |
| `login()` | Performs initial authentication and token acquisition via OpenID Connect | [tqsdk/auth.py:105-115]() |
| `_base_headers` | Property returning HTTP headers with Bearer token authorization | [tqsdk/auth.py:55-60]() |
| `_request_token(payload)` | Internal method for token requests (login/refresh) | [tqsdk/auth.py:117-131]() |
| `_add_account(account_id)` | Binds a trading account to the user authentication | [tqsdk/auth.py:133-149]() |
| `_get_td_url(broker_id, account_id)` | Retrieves trading gateway URL for specific broker | [tqsdk/auth.py:151-168]() |
| `_get_md_url(stock, backtest)` | Retrieves market data gateway URL based on service type | [tqsdk/auth.py:170-182]() |

Sources: [tqsdk/auth.py:54-182]()

## Authentication Flow

The following diagram illustrates the complete authentication flow from user credentials to authorized API access, mapping Natural Language concepts to Code Entities.

### TqSdk Authentication Sequence

```mermaid
sequenceDiagram
    participant "User Code" as UC
    participant "TqAuth" as TA
    participant "Auth Server" as AS
    participant "TqApi" as API
    participant "MD Gateway" as MD
    participant "TD Gateway" as TD
    
    UC->>TA: "new TqAuth(user_name, password)"
    UC->>API: "new TqApi(auth=auth)"
    API->>TA: "login()"
    TA->>AS: "POST /protocol/openid-connect/token"
    AS-->>TA: "access_token, refresh_token"
    TA->>TA: "jwt.decode(_access_token)"
    TA-->>API: "authentication complete"
    
    API->>TA: "_get_md_url(stock, backtest)"
    TA->>AS: "GET /ns (with Bearer token)"
    AS-->>TA: "market data URL"
    TA-->>API: "md_url"
    
    API->>MD: "connect to market data"
    MD-->>API: "market data stream"
    
    Note over API,TD: "For trading operations"
    API->>TA: "_has_td_grants(symbol)"
    TA->>TA: "validate trading permissions"
    TA-->>API: "permission granted/denied"
    API->>TD: "trading operations (if authorized)"
```

Sources: [tqsdk/auth.py:105-131](), [tqsdk/auth.py:151-182](), [doc/quickstart.rst:48-57]()

### Authentication State Management

The `TqAuth` instance maintains internal state to manage the session:
- **`_access_token`**: JWT token used in `_base_headers` for API authorization ([tqsdk/auth.py:41]()).
- **`_refresh_token`**: Token used to obtain a new access token when the current one expires ([tqsdk/auth.py:42]()).
- **`_grants`**: A dictionary containing `features` and `accounts` permissions extracted from the JWT ([tqsdk/auth.py:45-48]()).
- **`_mode`**: Operating mode, either `"real"` or `"bt"` (backtest), affecting permission checks ([tqsdk/auth.py:44]()).

Sources: [tqsdk/auth.py:38-52](), [tqsdk/auth.py:112-114]()

## Permission System

The TqSdk permission system controls access to different feature sets and market data based on the user's subscription level (Free vs. Professional).

### Permission Architecture

```mermaid
graph TB
    subgraph "TqAuth Entity Space"
        AUTH["TqAuth Instance"]
        GRANTS["_grants Structure"]
        FEATURES["features: []"]
        ACCOUNTS["accounts: []"]
    end
    
    subgraph "Code-Level Validation"
        HAS_FEATURE["_has_feature(feature_id)"]
        HAS_MD["_has_md_grants(symbol)"]
        HAS_TD["_has_td_grants(symbol)"]
    end
    
    subgraph "Exchange Constants"
        F_EX["FUTURE_EXCHANGES"]
        S_EX["STOCK_EXCHANGES"]
        K_EX["KQ_EXCHANGES"]
    end
    
    AUTH --> GRANTS
    GRANTS --> FEATURES
    GRANTS --> ACCOUNTS
    
    AUTH --> HAS_FEATURE
    AUTH --> HAS_MD
    AUTH --> HAS_TD
    
    HAS_MD --> F_EX
    HAS_MD --> S_EX
    HAS_MD --> K_EX
    
    FEATURES -.->|"contains"| F_ID["'futr', 'sec', 'lmt_idx'"]
```

### Permission Validation Logic

The system uses specific feature IDs to determine access:
- **`futr`**: Access to futures and options on futures (SHFE, DCE, CZCE, CFFEX, INE, GFEX) ([tqsdk/auth.py:194-197]()).
- **`sec`**: Access to stock market data (SSE, SZSE) ([tqsdk/auth.py:198-200]()).
- **`lmt_idx`**: Access to limited indices like SSE 50, CSI 300, CSI 500, and CSI 1000 ([tqsdk/auth.py:201-203]()).

| Exchange Group | Required Feature | Symbol Logic |
|----------------|------------------|--------------|
| `FUTURE_EXCHANGES`, `KQ_EXCHANGES` | `"futr"` | Most futures and KQ synthetic contracts |
| `STOCK_EXCHANGES` | `"sec"` | A-share stocks and ETFs |
| Selected Indices | `"lmt_idx"` | `SSE.000016`, `SSE.000300`, `SSE.000905`, `SSE.000852` |

**Backtest Exception**: In backtesting mode (`_mode == "bt"`), the `_has_feature` method automatically returns `True` for `"futr"`, `"sec"`, and `"lmt_idx"`, allowing simulation without specific feature grants ([tqsdk/auth.py:185-186]()).

Sources: [tqsdk/auth.py:184-213](), [tqsdk/constants.py:13](), [doc/profession.rst:49-65]()

## Account Integration

### Real Trading and Binding
For real trading accounts (`TqAccount`), the `TqAuth` system manages the binding between the Shinny account and the broker account.
- **Automatic Binding**: TqSdk version > 1.8.3 automatically binds the first real account used to the Shinny account ([doc/usage/trade.rst:14-15]()).
- **Manual Management**: Users can manage bindings (limited to 3 accounts for free users) at the [Shinny Management Center](https://account.shinnytech.com/) ([doc/usage/trade.rst:17-21]()).
- **Code Execution**: The `_add_account(account_id)` method is called during `TqApi` initialization to register the account with the auth server ([tqsdk/auth.py:133-149]()).

### Simulation and Backtesting
- **`TqKq`**: Uses the same Shinny account system as the mobile app and web terminal ([doc/usage/trade.rst:53-59]()).
- **`TqSim`**: A local simulation account that still requires a `TqAuth` instance for market data access ([doc/usage/trade.rst:64-68]()).

Sources: [doc/usage/trade.rst:7-71](), [tqsdk/auth.py:133-149](), [doc/usage/backtest.rst:11-17]()

---

# Page: Account Types

# Account Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/tqsdk2ctptest.rst](doc/advanced/tqsdk2ctptest.rst)
- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/usage/shinny_account.rst](doc/usage/shinny_account.rst)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/tradeable/otg/tqaccount.py](tqsdk/tradeable/otg/tqaccount.py)
- [tqsdk/tradeable/otg/tqkq.py](tqsdk/tradeable/otg/tqkq.py)
- [tqsdk/tradeable/sim/basesim.py](tqsdk/tradeable/sim/basesim.py)

</details>



This page documents the various account types available in TqSdk for both simulation and real trading scenarios. Different account types provide access to different trading platforms, markets, and functionalities to meet various user needs.

## Overview

TqSdk supports a variety of account types that can be broadly categorized into two main groups:

1.  **Simulation Accounts**: For paper trading, backtesting, and strategy development without real funds.
2.  **Real Trading Accounts**: For connecting to brokers and executing actual trades with real funds.

Additionally, TqSdk provides a multi-account mechanism (`TqMultiAccount`) that allows managing multiple accounts simultaneously through a single API instance.

### Class Hierarchy and Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities in the `tqsdk.tradeable` module.

```mermaid
classDiagram
    class Tradeable {
        <<interface>>
        +_run(api, api_send_chan, api_recv_chan, ...)
    }
    
    class BaseSim {
        <<abstract>>
        #tqsdk/tradeable/sim/basesim.py
        +_init_balance
        +_sim_trade
        +_run()
    }
    
    class BaseOtg {
        <<abstract>>
        #tqsdk/tradeable/otg/base_otg.py
        +_broker_id
        +_account_id
        +_connect_td()
    }
    
    class TqSim {
        #tqsdk/tradeable/sim/__init__.py
        +__init__(init_balance)
    }
    
    class TqSimStock {
        #tqsdk/tradeable/sim/__init__.py
        +__init__(init_balance)
    }
    
    class TqAccount {
        #tqsdk/tradeable/otg/tqaccount.py
        +__init__(broker_id, account_id, password)
    }
    
    class TqKq {
        #tqsdk/tradeable/otg/tqkq.py
        +__init__(td_url, number)
    }
    
    class TqKqStock {
        #tqsdk/tradeable/otg/tqkq.py
        +__init__(td_url, number)
    }
    
    class TqCtp {
        #tqsdk/tradeable/otg/tqctp.py
        +__init__(account_id, password, ...)
    }
    
    Tradeable <|-- BaseSim
    Tradeable <|-- BaseOtg
    BaseSim <|-- TqSim
    BaseSim <|-- TqSimStock
    BaseOtg <|-- TqAccount
    BaseOtg <|-- TqKq
    BaseOtg <|-- TqKqStock
    BaseOtg <|-- TqCtp
```

Sources: [tqsdk/__init__.py:6-8](), [tqsdk/tradeable/__init__.py:7-11](), [tqsdk/tradeable/sim/basesim.py:24-60]()

## Simulation Accounts

Simulation accounts allow you to test trading strategies without risking real money.

### TqSim

`TqSim` provides a local simulation environment for futures trading. It maintains an in-memory account state and simulates order execution based on market data received via the `md_recv_chan` [tqsdk/tradeable/sim/basesim.py:62-70]().

```python
from tqsdk import TqApi, TqSim, TqAuth

# Create a simulated account with 10,000,000 initial balance (default)
sim = TqSim(init_balance=10000000)
api = TqApi(sim, auth=TqAuth("username", "password"))
```

Key features:
- **Local Execution**: Order matching is performed locally by the `SimTrade` class [tqsdk/tradeable/sim/basesim.py:36-40]().
- **Persistence**: Trading logs and settlement reports are handled at the end of the run [tqsdk/tradeable/sim/basesim.py:80-81]().
- **Customization**: Supports setting an initial balance [tqsdk/tradeable/sim/basesim.py:32]().

### TqSimStock

`TqSimStock` is the stock-specific version of local simulation, using `SimTradeStock` for matching logic [tqsdk/tradeable/sim/basesim.py:20-26]().

Sources: [tqsdk/tradeable/sim/basesim.py:24-50](), [tqsdk/tradeable/__init__.py:10]()

## Shinny Trading Accounts (OTG)

These accounts connect to Shinny Technology's "Over-The-Gateway" (OTG) service.

### TqKq (快期模拟)

`TqKq` provides a server-based simulation environment. Unlike `TqSim`, the account state is maintained on Shinny's servers, allowing it to be shared across TqSdk, the Shinny mobile app, and the Shinny terminal [tqsdk/tradeable/otg/tqkq.py:12-23]().

```python
from tqsdk import TqApi, TqKq, TqAuth

kq = TqKq()
api = TqApi(kq, auth=TqAuth("username", "password"))
```

- **Auxiliary Accounts**: Users can specify a `number` (1-99) to use auxiliary simulation accounts [tqsdk/tradeable/otg/tqkq.py:23-24]().
- **Shared State**: Persists across different sessions and devices [doc/usage/shinny_account.rst:12-18]().

### TqKqStock

`TqKqStock` is the stock equivalent of `TqKq`, designed for professional users to simulate securities trading [tqsdk/tradeable/otg/tqkq.py:99-112]().

Sources: [tqsdk/tradeable/otg/tqkq.py:11-168](), [doc/usage/shinny_account.rst:12-18]()

## Brokerage Connection Accounts

### TqAccount (Standard Brokerage)

`TqAccount` is used for real trading through supported futures companies. It handles the regulatory "穿透式监管" (CTP-SE) client information collection [tqsdk/tradeable/otg/tqaccount.py:73-81]().

```python
from tqsdk import TqApi, TqAccount, TqAuth

# Connect to a real brokerage account
account = TqAccount("H宏源期货", "123456", "password")
api = TqApi(account, auth=TqAuth("username", "password"))
```

Key Implementation Details:
- **Authentication**: Sends `req_login` with `client_system_info` for regulatory compliance [tqsdk/tradeable/otg/tqaccount.py:83-99]().
- **Auto-Settlement**: Automatically sends `confirm_settlement` upon login [tqsdk/tradeable/otg/tqaccount.py:100-102]().

### Direct Connections (TqCtp, TqRohon, etc.)

For users requiring direct access to counter systems (bypassing the Shinny gateway), TqSdk provides direct connection classes.

- **TqCtp**: Direct CTP protocol connection [tqsdk/tradeable/otg/tqctp.py:9]().
- **TqRohon**: Connection to Rohon systems [tqsdk/tradeable/otg/tqrohon.py:10]().
- **TqZq**: Z-Quantum platform connection [tqsdk/tradeable/otg/tqzq.py:7]().

Sources: [tqsdk/tradeable/otg/tqaccount.py:16-103](), [doc/usage/shinny_account.rst:20-29]()

## Multi-Account Trading

The `TqMultiAccount` class allows a single `TqApi` instance to manage an arbitrary combination of account types [tqsdk/multiaccount.py:18-31]().

### Data Flow in Multi-Account

The diagram below shows how `TqMultiAccount` chains communication channels between the API and multiple account instances.

```mermaid
flowchart LR
    subgraph TqApi_Space ["TqApi Instance"]
        API_S["api_send_chan"]
        API_R["api_recv_chan"]
    end

    subgraph MultiAccount ["TqMultiAccount Logic"]
        direction TB
        Chain1["Account_0 (TqSim)"]
        Chain2["Account_1 (TqAccount)"]
        Chain3["Account_N (TqKq)"]
    end

    API_S <--> Chain3
    Chain3 <--> Chain2
    Chain2 <--> Chain1
    
    subgraph Functions ["Required Params"]
        IO["insert_order(..., account=acc)"]
        GP["get_position(..., account=acc)"]
    end

    IO -.-> Chain2
    GP -.-> Chain1
```

### Usage Requirements
- **Account Parameter**: When using `insert_order`, `get_position`, or `set_target_volume`, the `account` parameter **must** be specified [tqsdk/multiaccount.py:28-29]().
- **Initialization**: If no accounts are provided, it defaults to a single `TqSim()` [tqsdk/multiaccount.py:80]().

```python
from tqsdk import TqApi, TqAccount, TqSim, TqMultiAccount, TqAuth

acc1 = TqAccount("H海通期货", "123456", "password")
acc2 = TqSim()
api = TqApi(TqMultiAccount([acc1, acc2]), auth=TqAuth("user", "pass"))

# Specify account for orders
api.insert_order(symbol="DCE.m2101", direction="BUY", offset="OPEN", volume=1, account=acc1)
```

Sources: [tqsdk/multiaccount.py:33-145]()

## Account Selection Summary

| Account Class | Type | matching | Persistent? | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `TqSim` | Simulation | Local | No | Strategy testing, Backtesting |
| `TqKq` | Simulation | Server | Yes | Cross-device simulation |
| `TqAccount` | Real | Broker | Yes | Standard live trading |
| `TqCtp` | Real | Broker | Yes | Direct high-speed connection |
| `TqTradingUnit` | Real | Server | Yes | Fund/Asset management units |

Sources: [tqsdk/__init__.py:7-13](), [tqsdk/tradeable/otg/tqkq.py:12-24](), [tqsdk/tradeable/sim/basesim.py:24-40]()

---

# Page: Multi-Account Trading

# Multi-Account Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/multi_strategy.rst](doc/advanced/multi_strategy.rst)
- [doc/advanced/tq_trading_unit.rst](doc/advanced/tq_trading_unit.rst)
- [doc/ai_editor/index.rst](doc/ai_editor/index.rst)
- [doc/ai_editor/tqsdk_codex.rst](doc/ai_editor/tqsdk_codex.rst)
- [doc/ai_editor/tqsdk_skills.rst](doc/ai_editor/tqsdk_skills.rst)
- [doc/reference/index.rst](doc/reference/index.rst)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)

</details>



This document covers TqSdk's multi-account trading capabilities, which enable managing multiple trading accounts simultaneously through a single API instance. The system supports both **multi-account trading** (using different accounts for different instruments or strategies) and **multi-strategy trading** (splitting one real account into multiple virtual accounts for strategy isolation).

For basic account types and authentication, see [Account Types](#3.2). For direct broker connections, see [Direct Broker Connections](#3.4).

## Purpose and Architecture

The multi-account system addresses two main use cases:

1.  **Cross-account trading**: Execute trades across multiple real or simulated accounts simultaneously [tqsdk/multiaccount.py:22-24]().
2.  **Multi-strategy isolation**: Split a single real account into multiple virtual accounts (frontend accounts) for independent strategy execution with isolated positions and P&L tracking [doc/advanced/tq_trading_unit.rst:9-13]().

The system is built around two core components: `TqMultiAccount` for managing multiple distinct accounts, and `TqTradingUnit` for multi-strategy account splitting.

## Core Components

### TqMultiAccount Class

The `TqMultiAccount` class serves as the primary interface for multi-account operations, allowing a single `TqApi` instance to manage multiple trading accounts concurrently. It supports any combination of `TqAccount`, `TqSim`, `TqKq`, and `TqTradingUnit` [tqsdk/multiaccount.py:22-22](), [tqsdk/multiaccount.py:38-38]().

**Natural Language to Code Entity Space: TqMultiAccount System**

```mermaid
graph TB
    subgraph "TqMultiAccount System [tqsdk/multiaccount.py]"
        MA["TqMultiAccount [line 18]<br/>_account_list: List[UnionTradeable]<br/>_map_conn_id: Dict"]
        
        subgraph "Account Entities [tqsdk/tradeable/]"
            RA["Real Accounts<br/>TqAccount, TqCtp [otg/]<br/>TqRohon, TqJees"]
            SA["Simulation Accounts<br/>TqSim [sim/], TqKq [otg/]<br/>TqKqStock, TqSimStock"]
            TU["TqTradingUnit [otg/]<br/>Multi-Strategy Accounts"]
        end
        
        subgraph "Internal Logic [tqsdk/multiaccount.py]"
            CV["_check_valid() [line 91]<br/>Account Validation"]
            GAI["_get_account_id() [line 104]<br/>Account ID Retrieval"]
            GAK["_get_account_key() [line 109]<br/>Account Key Retrieval"]
            SC["_setup_connection() [line 128]<br/>Channel Chaining"]
        end
    end
    
    subgraph "TqApi Interface [tqsdk/api.py]"
        API["TqApi"]
        IO["insert_order()<br/>account parameter"]
        GP["get_position()<br/>account parameter"]
        ST["set_target_volume()<br/>account parameter"]
    end
    
    MA --> RA
    MA --> SA
    MA --> TU
    MA --> CV
    MA --> GAI
    MA --> GAK
    MA --> SC
    
    API --> MA
    API --> IO
    API --> GP
    API --> ST
    
    IO --> CV
    GP --> CV
    ST --> CV
```

**Sources:** [tqsdk/multiaccount.py:18-145](), [tqsdk/tradeable/__init__.py:7-10](), [tqsdk/tradeable/otg/__init__.py:6-13]()

### TqTradingUnit Multi-Strategy System

`TqTradingUnit` enables splitting a single real trading account into multiple virtual front-end accounts. This is managed via the `tqsdk-zq` local server, which provides a web interface for position allocation and monitoring [doc/advanced/tq_trading_unit.rst:9-13](), [doc/advanced/tq_trading_unit.rst:34-70]().

**Natural Language to Code Entity Space: Multi-Strategy Flow**

```mermaid
graph TB
    subgraph "Physical Account Layer"
        BA["Backend Account<br/>TqAccount/TqCtp/etc"]
    end
    
    subgraph "Virtual Strategy Layer [tqsdk/tradeable/otg/tqtradingunit.py]"
        TU1["TqTradingUnit<br/>account_id: 'Strategy_A'"]
        TU2["TqTradingUnit<br/>account_id: 'Strategy_B'"]
    end
    
    subgraph "Isolation Metrics"
        P1["Isolated Positions"]
        O1["Isolated Orders"]
        PL1["Isolated P&L"]
    end
    
    subgraph "Management [tqsdk-zq]"
        WEB["Web Interface<br/>tqsdk-zq web [line 47]"]
        QP["Quick Pro Professional<br/>Site Config [line 92]"]
    end
    
    BA --> TU1
    BA --> TU2
    
    TU1 --> P1
    TU1 --> O1
    TU1 --> PL1
    
    TU1 --> WEB
    TU2 --> WEB
    
    TU1 --> QP
```

**Sources:** [doc/advanced/tq_trading_unit.rst:9-13](), [doc/advanced/tq_trading_unit.rst:47-52](), [doc/advanced/tq_trading_unit.rst:71-79](), [doc/advanced/tq_trading_unit.rst:92-104]()

## Account Connection Architecture

The `TqMultiAccount` system uses a chaining mechanism in `_setup_connection` to connect multiple accounts through a series of communication channels (`TqChan`) [tqsdk/multiaccount.py:128-145]().

```mermaid
graph LR
    subgraph "Channel Chain Architecture"
        API["TqApi<br/>api_send_chan<br/>api_recv_chan"]
        
        subgraph "Account Chain [tqsdk/multiaccount.py:132-144]"
            A1["Account 0<br/>_run task"]
            A2["Account 1<br/>_run task"]
            A3["Account N<br/>_run task"]
        end
        
        subgraph "Market Data"
            WSMD["ws_md_send_chan<br/>ws_md_recv_chan"]
        end
    end
    
    API --> A1
    A1 --> A2
    A2 --> A3
    
    WSMD --> A1
    A1 --> A2
    A2 --> A3
    
    A1 -.-> |"TqChan"| A2
    A2 -.-> |"TqChan"| A3
```

**Sources:** [tqsdk/multiaccount.py:128-145](), [tqsdk/channel.py:1-13]()

## Multi-Account Trading Operations

### Account Parameter Requirement

In multi-account mode, all trading-related functions require explicit account specification through the `account` parameter [tqsdk/multiaccount.py:28-29]().

| Function | Required Parameter | Purpose |
| :--- | :--- | :--- |
| `insert_order()` | `account=account_instance` | Specify which account places the order [tqsdk/multiaccount.py:48-49]() |
| `get_position()` | `account=account_instance` | Retrieve position for specific account [tqsdk/multiaccount.py:67-68]() |
| `account.get_account()` | `account_instance.get_account()` | Get account information [tqsdk/multiaccount.py:53-54]() |
| `TargetPosTask()` | `account=account_instance` | Bind调仓工具 to specific account [tqsdk/multiaccount.py:70-71]() |

### Account Validation Process

The `_check_valid()` method handles account parameter validation and resolution by checking the internal `_account_list` [tqsdk/multiaccount.py:91-102]().

```mermaid
graph TD
    CV["_check_valid(account) [line 91]"]
    
    subgraph "Input Types"
        STR["String<br/>account_key"]
        NONE["None<br/>Default"]
        OBJ["Account Object"]
    end
    
    subgraph "Resolution Logic"
        FIND["Match by _account_key [line 97]"]
        DEFAULT["Return list[0] if len==1 [line 100]"]
        CHECK["Verify in _account_list [line 102]"]
    end
    
    CV --> STR
    CV --> NONE
    CV --> OBJ
    
    STR --> FIND
    NONE --> DEFAULT
    OBJ --> CHECK
```

**Sources:** [tqsdk/multiaccount.py:91-102]()

## Implementation Details

### Account List Management

The `TqMultiAccount` constructor accepts a list of account instances and performs validation [tqsdk/multiaccount.py:33-38]():

*   **Duplicate Detection**: Uses `_has_duplicate_account()` to prevent duplicate account instances based on `_account_key` [tqsdk/multiaccount.py:83-89]().
*   **Simulation Detection**: Tracks whether all accounts are simulation accounts via `_all_sim_account` [tqsdk/multiaccount.py:81-81]().
*   **Default Behavior**: If no accounts are provided, it defaults to `[TqSim()]` [tqsdk/multiaccount.py:80-80]().

### Data Synchronization

The system maintains data consistency across accounts through:

*   **Trade Data Readiness**: `_get_trade_more_data()` aggregates the `trade_more_data` flag across all accounts to ensure the data snapshot is ready [tqsdk/multiaccount.py:119-126]().
*   **Connection Mapping**: `_map_conn_id` records which account belongs to which connection ID upon establishing the trade connection [tqsdk/multiaccount.py:82-82](), [tqsdk/multiaccount.py:139-141]().

**Sources:** [tqsdk/multiaccount.py:80-145]()

## Usage Examples

### Basic Multi-Account Setup

```python
from tqsdk import TqApi, TqAccount, TqMultiAccount, TqAuth

account1 = TqAccount("H海通期货", "123456", "123456")
account2 = TqAccount("H宏源期货", "654321", "123456")
api = TqApi(TqMultiAccount([account1, account2]), auth=TqAuth("快期账户", "账户密码"))

# Place orders specifying the account
order1 = api.insert_order(symbol="DCE.m2101", direction="BUY", offset="OPEN", volume=3, account=account1)
order2 = api.insert_order(symbol="SHFE.au2012C308", direction="BUY", offset="OPEN", volume=3, limit_price=78.0, account=account2)
```

**Sources:** [tqsdk/multiaccount.py:40-55]()

### Multi-Strategy with TqTradingUnit

```python
from tqsdk import TqApi, TqTradingUnit, TqAuth

# Frontend accounts created via tqsdk-zq management interface
account = TqTradingUnit(account_id="前端账户号")
api = TqApi(account, auth=TqAuth("快期账户", "账户密码"))
```

**Sources:** [doc/advanced/tq_trading_unit.rst:71-79]()

---

# Page: Direct Broker Connections

# Direct Broker Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/enterprise.rst](doc/enterprise.rst)
- [doc/reference/tqsdk.tqjees.rst](doc/reference/tqsdk.tqjees.rst)
- [doc/reference/tqsdk.tqyida.rst](doc/reference/tqsdk.tqyida.rst)
- [tqsdk/tradeable/otg/base_otg.py](tqsdk/tradeable/otg/base_otg.py)
- [tqsdk/tradeable/otg/tqctp.py](tqsdk/tradeable/otg/tqctp.py)
- [tqsdk/tradeable/otg/tqjees.py](tqsdk/tradeable/otg/tqjees.py)
- [tqsdk/tradeable/otg/tqrohon.py](tqsdk/tradeable/otg/tqrohon.py)
- [tqsdk/tradeable/otg/tqyida.py](tqsdk/tradeable/otg/tqyida.py)
- [tqsdk/zq_otg.py](tqsdk/zq_otg.py)

</details>



This document covers the direct broker connection system in TqSdk, which enables direct communication with futures brokers like CTP, Rohon Asset Management, Jees, and Yida without routing through TqSdk's standard gateway infrastructure. This system provides lower latency and direct access to broker-specific features.

For general account types and authentication, see [Account Types](#3.2). For multi-account management that can include direct connections, see [Multi-Account Trading](#3.3).

## Overview

The direct broker connection system consists of two main components: the OTG (Open Trade Gateway) adapter system that manages external broker connectivity, and specific account classes that implement direct connections to different brokers.

### Direct Connection Architecture

```mermaid
graph TB
    subgraph "TqSdk Core"
        TqApi["TqApi"]
        MultiAccount["TqMultiAccount"]
    end
    
    subgraph "Direct Connection Classes"
        TqCtp["TqCtp<br/>CTP Direct Connection"]
        TqRohon["TqRohon<br/>Rohon Asset Management"]
        TqJees["TqJees<br/>Jees Asset Management"]
        TqYida["TqYida<br/>Yida Direct Connection"]
        BaseOtg["BaseOtg<br/>Base Implementation"]
    end
    
    subgraph "OTG Adapter System"
        ZqOtgContext["ZqOtgContext<br/>Process Manager"]
        OtgAdapter["otg_adapter<br/>External Binary"]
        ZqOtgPackage["tqsdk_zq_otg<br/>External Package"]
    end
    
    subgraph "Broker Systems"
        CtpBroker["CTP Broker"]
        RohonBroker["Rohon Broker"]
        JeesBroker["Jees Broker"]
        YidaBroker["Yida Broker"]
    end
    
    TqApi --> MultiAccount
    MultiAccount --> TqCtp
    MultiAccount --> TqRohon
    MultiAccount --> TqJees
    MultiAccount --> TqYida
    
    TqCtp --> BaseOtg
    TqRohon --> BaseOtg
    TqJees --> BaseOtg
    TqYida --> BaseOtg
    BaseOtg --> ZqOtgContext
    
    ZqOtgContext --> ZqOtgPackage
    ZqOtgContext --> OtgAdapter
    
    OtgAdapter --> CtpBroker
    OtgAdapter --> RohonBroker
    OtgAdapter --> JeesBroker
    OtgAdapter --> YidaBroker
```

Sources: [tqsdk/zq_otg.py:17-33](), [tqsdk/tradeable/otg/tqctp.py:11-47](), [tqsdk/tradeable/otg/tqrohon.py:11-47](), [tqsdk/tradeable/otg/tqjees.py:11-47](), [tqsdk/tradeable/otg/tqyida.py:11-44]()

## OTG Adapter System

The `ZqOtgContext` class manages the lifecycle of the external `otg_adapter` process that handles direct broker connections.

### ZqOtgContext Process Management

```mermaid
graph LR
    subgraph "Initialization"
        Init["ZqOtgContext.__init__()"]
        VersionCheck["Version Validation"]
        PathSetup["Binary Path Setup"]
    end
    
    subgraph "Runtime"
        Enter["__aenter__()"]
        TempDir["Create Temporary Directory"]
        GetUrl["get_url()"]
        StartProcess["Start otg_adapter Process"]
        WaitPort["Wait for Port File"]
    end
    
    subgraph "Cleanup"
        Exit["__aexit__()"]
        CloseStdin["Close Process stdin"]
        WaitProcess["Wait for Process"]
        CleanupDir["Cleanup Temp Directory"]
    end
    
    Init --> VersionCheck
    VersionCheck --> PathSetup
    PathSetup --> Enter
    Enter --> TempDir
    TempDir --> GetUrl
    GetUrl --> StartProcess
    StartProcess --> WaitPort
    WaitPort --> Exit
    Exit --> CloseStdin
    CloseStdin --> WaitProcess
    WaitProcess --> CleanupDir
```

Sources: [tqsdk/zq_otg.py:17-76]()

### Key Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `ZqOtgContext` | Manages `otg_adapter` process lifecycle | [tqsdk/zq_otg.py:17]() |
| `otg_adapter` | External binary for broker communication | Referenced in [tqsdk/zq_otg.py:29]() |
| `tqsdk_zq_otg` | External package providing OTG functionality | Imported in [tqsdk/zq_otg.py:21-23]() |
| Port configuration | JSON-based process communication setup | [tqsdk/zq_otg.py:44-49]() |

The system requires version synchronization between `tqsdk` and `tqsdk_zq_otg` packages, validated in [tqsdk/zq_otg.py:26-27]().

Sources: [tqsdk/zq_otg.py:18-32](), [tqsdk/zq_otg.py:39-67]()

## Direct Connection Classes

TqSdk provides several classes for direct broker connections, all inheriting from `BaseOtg` and `FutureMixin`.

### Class Hierarchy and Structure

```mermaid
classDiagram
    class BaseOtg {
        +_broker_id: str
        +_account_id: str
        +_password: str
        +_td_url: str
        +_td_send_chan: TqChan
        +_send_login_pack()
    }
    
    class FutureMixin {
        +futures trading methods
    }
    
    class TqCtp {
        +backend: "ctp"
    }
    
    class TqRohon {
        +backend: "rohon"
    }

    class TqJees {
        +backend: "jees"
    }

    class TqYida {
        +backend: "yida"
    }
    
    BaseOtg <|-- TqCtp
    BaseOtg <|-- TqRohon
    BaseOtg <|-- TqJees
    BaseOtg <|-- TqYida
    FutureMixin <|-- TqCtp
    FutureMixin <|-- TqRohon
    FutureMixin <|-- TqJees
    FutureMixin <|-- TqYida
```

Sources: [tqsdk/tradeable/otg/base_otg.py:18](), [tqsdk/tradeable/otg/tqctp.py:11](), [tqsdk/tradeable/otg/tqrohon.py:11](), [tqsdk/tradeable/otg/tqjees.py:11](), [tqsdk/tradeable/otg/tqyida.py:11]()

### Connection Parameters

Each direct connection class requires specific parameters to authenticate with the broker's front-end systems:

| Class | Backend Identifier | Key Parameters |
|-------|-------------------|----------------|
| `TqCtp` | `"ctp"` | `front_broker`, `front_url`, `app_id`, `auth_code` |
| `TqRohon` | `"rohon"` | `front_broker`, `front_url`, `app_id`, `auth_code` |
| `TqJees` | `"jees"` | `front_broker`, `front_url`, `app_id`, `auth_code` |
| `TqYida` | `"yida"` | `front_url`, `app_id`, `auth_code` |

Sources: [tqsdk/tradeable/otg/tqctp.py:63-75](), [tqsdk/tradeable/otg/tqrohon.py:63-75](), [tqsdk/tradeable/otg/tqjees.py:63-75](), [tqsdk/tradeable/otg/tqyida.py:59-71]()

### Authentication Flow

The login packet structure is standardized across OTG classes. For example, `TqCtp` sends the following structure to the `otg_adapter` via `_td_send_chan`:

```json
{
    "aid": "req_login",
    "bid": "tqsdk_zq_otg",
    "user_name": self._account_id,
    "password": self._password,
    "broker_id": self._front_broker,
    "front": self._front_url,
    "app_id": self._app_id,
    "auth_code": self._auth_code,
    "backend": "ctp"
}
```

Sources: [tqsdk/tradeable/otg/tqctp.py:63-75](), [tqsdk/tradeable/otg/tqyida.py:59-71]()

## Implementation Details

### BaseOtg and Data Flow

The `BaseOtg` class handles the core logic for managing the connection to the local `otg_adapter` and processing the data diffs.

1.  **Initialization**: Sets up account credentials and target `td_url` (defaults to `zqotg://127.0.0.1:0/trade` for direct connections) [tqsdk/tradeable/otg/base_otg.py:42-55]().
2.  **Connection**: `_connect_td` creates the `TqConnect` and `TdReconnectHandler` tasks to maintain the WebSocket connection to the local adapter [tqsdk/tradeable/otg/base_otg.py:105-124]().
3.  **Data Handling**: `_handle_recv_data` processes incoming packets. For `rtn_data` packets from the trading channel, it injects the `_account_name` into notifications [tqsdk/tradeable/otg/base_otg.py:144-150]().
4.  **Account Mapping**: The `_td_handler` method ensures that the `account_key` in the returned trade data matches the local TqSdk account key instead of the raw broker user ID [tqsdk/tradeable/otg/base_otg.py:158-166]().

Sources: [tqsdk/tradeable/otg/base_otg.py:105-166]()

### Account Feature Identification

Both direct connection classes use the `"tq_direct"` feature flag in their `_account_auth` property:

```python
@property
def _account_auth(self):
    return {
        "feature": "tq_direct",
        "account_id": self._account_id,
        "auto_add": True,
    }
```

This feature flag is used by `ZqOtgContext` to identify accounts requiring the OTG adapter process to be spawned [tqsdk/zq_otg.py:19]().

Sources: [tqsdk/tradeable/otg/tqctp.py:50-55](), [tqsdk/zq_otg.py:19]()

### Package Dependencies

Direct broker connections require the external `tqsdk_zq_otg` package. 
- **Installation**: `pip install -U tqsdk_zq_otg` [tqsdk/tradeable/otg/tqctp.py:38]().
- **Validation**: `ZqOtgContext` checks if the package is installed and if its version matches the `tqsdk` version [tqsdk/zq_otg.py:21-27]().

Sources: [tqsdk/zq_otg.py:21-27](), [tqsdk/tradeable/otg/tqctp.py:38]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/__init__.py](tqsdk/lib/__init__.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



This document covers the tools and frameworks for implementing automated trading strategies in TqSdk. The trading strategies system provides position management, algorithmic trading capabilities, and order execution frameworks that work seamlessly with both live trading and backtesting environments.

For market data access and technical analysis functions used within trading strategies, see [Technical Analysis](#5). For backtesting and simulation capabilities, see [Backtesting and Simulation](#6).

## Overview

TqSdk's trading strategy framework is built around three core concepts:

- **Position Management**: Automated adjustment of positions to target levels using `TargetPosTask`.
- **Algorithmic Trading**: Time-based execution strategies like TWAP and multi-phase schedulers.
- **Order Execution**: Underlying order management and price tracking systems.

The framework handles the complexities of different exchanges, offset priorities (today/yesterday positions), order splitting for large volumes, and price modes while providing a simple interface for strategy implementation.

## Position Management Architecture

### TargetPosTask System

The `TargetPosTask` class is the core position management tool that automatically adjusts positions to target levels. It uses a singleton pattern to ensure only one instance per account-symbol combination exists [tqsdk/lib/target_pos_task.py:22-35]().

```mermaid
graph TB
    subgraph "Position Management Layer"
        TPS["TargetPosTaskSingleton"] 
        TPT["TargetPosTask"]
        TPT_instances["TargetPosTaskSingleton._instances dict<br/>key: account_key#symbol"]
    end
    
    subgraph "Order Execution Layer"
        IOUATT["InsertOrderUntilAllTradedTask"]
        IOT["InsertOrderTask"]
        PriceCalculator["Price Calculator<br/>ACTIVE/PASSIVE/Custom"]
    end
    
    subgraph "Market Data Integration"
        Quote["Quote Object"]
        TradingTime["_is_in_trading_time"]
        LocalTime["Local Time Record"]
    end
    
    subgraph "Account Integration"
        Position["Position Object"]
        Orders["Orders Collection"]
        AccountValidation["_check_valid"]
    end
    
    TPS --> TPT_instances
    TPS --> TPT
    TPT --> IOUATT
    TPT --> Quote
    TPT --> Position
    TPT --> TradingTime
    
    IOUATT --> IOT
    IOUATT --> PriceCalculator
    
    IOT --> Quote
    IOT --> Orders
    
    Quote --> LocalTime
    Position --> AccountValidation
```

**TargetPosTask Workflow**

The `TargetPosTask` does not place orders immediately upon calling `set_target_volume`; instead, it executes actions during subsequent `wait_update` calls [tqsdk/lib/target_pos_task.py:76-76]().

```mermaid
graph LR
    subgraph "Initialization"
        Create["Create TargetPosTask"]
        Validate["Validate Parameters"]
        Register["Register in Singleton"]
    end
    
    subgraph "Position Adjustment"
        SetTarget["set_target_volume()"]
        CalcDelta["Calculate Position Delta"]
        CheckTime["Check Trading Time"]
        GenOrders["Generate Order Sequence"]
    end
    
    subgraph "Order Execution"
        CreateTask["Create InsertOrderUntilAllTradedTask"]
        TrackPrice["Track Price Changes"]
        CancelReorder["Cancel & Reorder on Price Change"]
        Complete["Wait for Completion"]
    end
    
    Create --> Validate
    Validate --> Register
    Register --> SetTarget
    SetTarget --> CalcDelta
    CalcDelta --> CheckTime
    CheckTime --> GenOrders
    GenOrders --> CreateTask
    CreateTask --> TrackPrice
    TrackPrice --> CancelReorder
    CancelReorder --> Complete
    Complete --> SetTarget
```

Sources: [tqsdk/lib/target_pos_task.py:22-63](), [tqsdk/lib/target_pos_task.py:65-124](), [tqsdk/lib/target_pos_task.py:355-408]()

### Order Execution Framework

The order execution system handles different aspects of order management:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `InsertOrderTask` | Basic order placement | Order lifecycle management, trade notifications [tqsdk/lib/target_pos_task.py:625-696]() |
| `InsertOrderUntilAllTradedTask` | Chase orders until filled | Price tracking, automatic cancel/reorder [tqsdk/lib/target_pos_task.py:503-593]() |
| `TargetPosTask` | Position-based trading | Offset priority handling, volume limits [tqsdk/lib/target_pos_task.py:65-124]() |

**Order Splitting and Volume Management**

When `min_volume` and `max_volume` are set, the system enters "large order splitting mode" [tqsdk/lib/target_pos_task.py:82-93]().

```mermaid
graph TB
    subgraph "Volume Calculation"
        TotalVol["Total Volume"]
        CheckLimit["volume >= max_volume?"]
        RandomVol["Random Volume<br/>[min_volume, max_volume]"]
        DirectVol["Direct Volume<br/>(remaining volume)"]
    end
    
    subgraph "Order Execution"
        PlaceOrder["Place Order"]
        WaitFill["Wait for Fill"]
        UpdateRemaining["Update Remaining Volume"]
        CheckComplete["Complete?"]
    end
    
    TotalVol --> CheckLimit
    CheckLimit -->|Yes| RandomVol
    CheckLimit -->|No| DirectVol
    RandomVol --> PlaceOrder
    DirectVol --> PlaceOrder
    PlaceOrder --> WaitFill
    WaitFill --> UpdateRemaining
    UpdateRemaining --> CheckComplete
    CheckComplete -->|No| CheckLimit
    CheckComplete -->|Yes| End["End"]
```

Sources: [tqsdk/lib/target_pos_task.py:82-93](), [tqsdk/lib/target_pos_task.py:503-593](), [tqsdk/lib/target_pos_task.py:625-696]()

## Algorithmic Trading Tools

### TWAP Algorithm

The `Twap` class implements Time-Weighted Average Price execution, breaking large orders into smaller pieces over a specified time duration [tqsdk/algorithm/twap.py:18-153]().

```mermaid
graph TB
    subgraph "TWAP Initialization"
        TwapCreate["Twap Constructor"]
        ValidateParams["Validate Parameters"]
        GenVolList["Generate Volume List"]
        GenTimeList["Generate Time Intervals"]
    end
    
    subgraph "Execution Engine"
        StartExec["Start Execution"]
        PassiveOrder["Place Passive Order"]
        MonitorTime["Monitor Time Progress"]
        SwitchActive["Switch to Active Price"]
        TradeTracking["Track Trades"]
    end
    
    subgraph "Time Management"
        TradingTime["Trading Time Calculation"]
        DeadlineCalc["Calculate Deadlines"]
        StrictDeadline["Strict Deadline (2/3 time)"]
        FinalDeadline["Final Deadline"]
    end
    
    TwapCreate --> ValidateParams
    ValidateParams --> GenVolList
    GenVolList --> GenTimeList
    GenTimeList --> StartExec
    
    StartExec --> PassiveOrder
    PassiveOrder --> MonitorTime
    MonitorTime --> SwitchActive
    SwitchActive --> TradeTracking
    
    MonitorTime --> TradingTime
    TradingTime --> DeadlineCalc
    DeadlineCalc --> StrictDeadline
    DeadlineCalc --> FinalDeadline
```

Sources: [tqsdk/algorithm/twap.py:18-153](), [tqsdk/algorithm/twap.py:154-242]()

### TargetPosScheduler

The `TargetPosScheduler` enables multi-phase strategy execution based on a time table with different target positions and price modes [tqsdk/lib/target_pos_scheduler.py:19-151]().

```mermaid
graph TB
    subgraph "Schedule Definition"
        DataFrame["DataFrame Input"]
        Columns["interval | target_pos | price"]
        ValidateTable["Validate Time Table"]
        CalcDeadlines["Calculate Deadlines"]
    end
    
    subgraph "Phase Execution"
        IterateRows["Iterate Table Rows"]
        CheckPrice["price != None?"]
        CreateTPT["Create TargetPosTask"]
        SetTarget["Set Target Position"]
        MonitorDeadline["Monitor Deadline"]
        CancelTPT["Cancel TargetPosTask"]
    end
    
    subgraph "Completion Logic"
        LastPhase["Last Phase?"]
        WaitComplete["Wait for Position Match"]
        NextPhase["Move to Next Phase"]
        Finished["Mark Finished"]
    end
    
    DataFrame --> Columns
    Columns --> ValidateTable
    ValidateTable --> CalcDeadlines
    CalcDeadlines --> IterateRows
    
    IterateRows --> CheckPrice
    CheckPrice -->|Yes| CreateTPT
    CheckPrice -->|No| MonitorDeadline
    CreateTPT --> SetTarget
    SetTarget --> MonitorDeadline
    MonitorDeadline --> LastPhase
    
    LastPhase -->|No| CancelTPT
    LastPhase -->|Yes| WaitComplete
    CancelTPT --> NextPhase
    WaitComplete --> Finished
    NextPhase --> IterateRows
```

Sources: [tqsdk/lib/target_pos_scheduler.py:19-151]()

## Price Modes and Order Types

### Price Mode Implementation

The trading system supports `ACTIVE`, `PASSIVE`, and custom `Callable` price modes [tqsdk/lib/target_pos_task.py:100-103]().

```mermaid
graph TB
    subgraph "Price Mode Selection"
        PriceParam["price parameter"]
        CheckType["Check Type"]
        StringMode["String Mode"]
        FunctionMode["Function Mode"]
    end
    
    subgraph "String Price Modes"
        Active["ACTIVE<br/>Aggressive Price"]
        Passive["PASSIVE<br/>Queue Price"]
        ActiveLogic["BUY: ask_price1<br/>SELL: bid_price1"]
        PassiveLogic["BUY: bid_price1<br/>SELL: ask_price1"]
    end
    
    subgraph "Custom Price Function"
        CustomFunc["Callable[[str], Union[float, int]]"]
        DirectionParam["direction: 'BUY' or 'SELL'"]
        ReturnPrice["Return: price value"]
        ValidatePrice["Validate: not NaN"]
    end
    
    subgraph "Fallback Logic"
        CheckNaN["Price is NaN?"]
        FallbackBid["Use opposite side"]
        FallbackLast["Use last_price"]
        FallbackPreClose["Use pre_close"]
    end
    
    PriceParam --> CheckType
    CheckType --> StringMode
    CheckType --> FunctionMode
    
    StringMode --> Active
    StringMode --> Passive
    Active --> ActiveLogic
    Passive --> PassiveLogic
    
    FunctionMode --> CustomFunc
    CustomFunc --> DirectionParam
    DirectionParam --> ReturnPrice
    ReturnPrice --> ValidatePrice
    
    ActiveLogic --> CheckNaN
    PassiveLogic --> CheckNaN
    ReturnPrice --> CheckNaN
    CheckNaN -->|Yes| FallbackBid
    FallbackBid --> FallbackLast
    FallbackLast --> FallbackPreClose
```

Sources: [tqsdk/lib/target_pos_task.py:100-103](), [tqsdk/lib/target_pos_task.py:594-612]()

### Offset Priority System

The `offset_priority` system handles rules for closing today's vs yesterday's positions [tqsdk/lib/target_pos_task.py:105-113]().

```mermaid
graph TB
    subgraph "Offset Priority Modes"
        Priority["offset_priority parameter"]
        TodayYesterday["今昨,开<br/>Today, Yesterday, then Open"]
        TodayYesterdayOpen["今昨开<br/>Today, Yesterday, and Open simultaneously"]
        YesterdayOpen["昨开<br/>Yesterday and Open only"]
        OpenOnly["开<br/>Open only (no closing)"]
    end
    
    subgraph "Exchange Rules"
        SHFE["SHFE/INE<br/>Distinguish Today/Yesterday"]
        CFFEX["CFFEX<br/>Auto Today/Yesterday"]
        ExchangeCheck["Exchange Check"]
    end
    
    subgraph "Position Calculation"
        GetOrder["Calculate Order Requirements"]
        TodayPos["Today Position"]
        YesterdayPos["Yesterday Position"]
        FrozenVolume["Frozen Volume"]
        AvailableVolume["Available Volume"]
    end
    
    Priority --> TodayYesterday
    Priority --> TodayYesterdayOpen
    Priority --> YesterdayOpen
    Priority --> OpenOnly
    
    TodayYesterday --> ExchangeCheck
    ExchangeCheck --> SHFE
    ExchangeCheck --> CFFEX
    
    SHFE --> GetOrder
    CFFEX --> GetOrder
    GetOrder --> TodayPos
    GetOrder --> YesterdayPos
    TodayPos --> FrozenVolume
    YesterdayPos --> FrozenVolume
    FrozenVolume --> AvailableVolume
```

Sources: [tqsdk/lib/target_pos_task.py:105-113](), [tqsdk/lib/target_pos_task.py:288-338]()

## Integration with Trading System

### Account and Multi-Account Support

`TargetPosTask` supports multiple account types including `TqSim`, `TqAccount`, and `TqCtp` [tqsdk/api.py:109-138](). In multi-account mode, the `account` parameter must be specified [tqsdk/lib/target_pos_task.py:41-41]().

```mermaid
graph TB
    subgraph "Account Validation"
        AccountParam["account parameter"]
        CheckValid["api._account._check_valid()"]
        MultiAccountMode["Multi-account mode?"]
        RequireAccount["Require account specification"]
    end
    
    subgraph "Account Types"
        TqSim["TqSim<br/>Simulation Account"]
        TqAccount["TqAccount<br/>Real Trading Account"] 
        TqKq["TqKq<br/>Kuaqi Simulation"]
        TqCtp["TqCtp<br/>Direct CTP Connection"]
    end
    
    subgraph "Position and Order Access"
        GetPosition["account.get_position(symbol)"]
        GetOrders["position.orders"]
        InsertOrder["api.insert_order(..., account=account)"]
        CancelOrder["api.cancel_order(..., account=account)"]
    end
    
    AccountParam --> CheckValid
    CheckValid --> MultiAccountMode
    MultiAccountMode -->|Yes| RequireAccount
    
    RequireAccount --> TqSim
    RequireAccount --> TqAccount
    RequireAccount --> TqKq
    RequireAccount --> TqCtp
    
    TqSim --> GetPosition
    TqAccount --> GetPosition
    GetPosition --> GetOrders
    GetPosition --> InsertOrder
    InsertOrder --> CancelOrder
```

Sources: [tqsdk/lib/target_pos_task.py:39-42](), [tqsdk/api.py:109-138]()

### Trading Time Validation

The system ensures orders are only placed during valid trading sessions using `_is_in_trading_time` [tqsdk/lib/target_pos_task.py:372-372]().

```mermaid
graph TB
    subgraph "Time Sources"
        BacktestMode["Backtest Mode"]
        LiveMode["Live Trading Mode"]
        BacktestTime["TqBacktest._current_dt"]
        QuoteTime["quote.datetime"]
        LocalTime["Local Time Record"]
    end
    
    subgraph "Trading Time Check"
        GetTradingTime["Get Trading Time Ranges"]
        DaySession["Day Session Times"]
        NightSession["Night Session Times"]
        ValidateTime["_is_in_trading_time()"]
    end
    
    subgraph "Wait Logic"
        InTradingTime["In Trading Time?"]
        WaitUpdate["Wait for Time Update"]
        ProceedTrading["Proceed with Trading"]
        UpdateTimeRecord["Update Time Record"]
    end
    
    BacktestMode --> BacktestTime
    LiveMode --> QuoteTime
    LiveMode --> LocalTime
    
    BacktestTime --> ValidateTime
    QuoteTime --> ValidateTime
    LocalTime --> ValidateTime
    
    ValidateTime --> GetTradingTime
    GetTradingTime --> DaySession
    GetTradingTime --> NightSession
    DaySession --> InTradingTime
    NightSession --> InTradingTime
    
    InTradingTime -->|No| WaitUpdate
    InTradingTime -->|Yes| ProceedTrading
    WaitUpdate --> UpdateTimeRecord
    UpdateTimeRecord --> InTradingTime
```

Sources: [tqsdk/lib/target_pos_task.py:372-382](), [tqsdk/lib/target_pos_task.py:340-353]()

---

# Page: Position Management

# Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/usage/index.rst](doc/usage/index.rst)
- [doc/usage/targetpostask.rst](doc/usage/targetpostask.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/__init__.py](tqsdk/lib/__init__.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



## Purpose and Scope

This document covers TqSdk's position management system, which provides automated tools for adjusting portfolio positions to target levels. The system centers around the `TargetPosTask` class and related components that handle the complexities of order placement, execution monitoring, and position adjustment across different market conditions and account types.

The core philosophy of TqSdk's position management is to abstract away the "how" of trading (order types, offsets, price following) so developers can focus on the "what" (target net position).

## Core Architecture Overview

The position management system is built around a hierarchical task-based architecture that automates the complex process of adjusting positions while handling market microstructure concerns like order timing, price improvement, and partial fills.

### Code Entity Mapping: Strategy to Execution

This diagram maps the high-level natural language concepts to the specific classes and functions implemented in the codebase.

```mermaid
graph TB
    subgraph "User Strategy Space"
        User["User Strategy Code"]
        TargetPosScheduler["TargetPosScheduler<br/>(tqsdk.lib.target_pos_scheduler.TargetPosScheduler)"]
    end
    
    subgraph "Position Management Logic"
        TargetPosTask["TargetPosTask<br/>(tqsdk.lib.target_pos_task.TargetPosTask)"]
        TargetPosTaskSingleton["TargetPosTaskSingleton<br/>(tqsdk.lib.target_pos_task.TargetPosTaskSingleton)"]
    end
    
    subgraph "Order Management System (OMS)"
        AllTradedTask["InsertOrderUntilAllTradedTask<br/>(tqsdk.lib.target_pos_task.InsertOrderUntilAllTradedTask)"]
        OrderTask["InsertOrderTask<br/>(tqsdk.lib.target_pos_task.InsertOrderTask)"]
    end
    
    subgraph "SDK Core & Connectivity"
        TqApi["TqApi.insert_order()<br/>(tqsdk.api.TqApi)"]
        Account["Account Entities<br/>(tqsdk.objs.Account / Position)"]
    end
    
    User -- "set_target_volume()" --> TargetPosTask
    User -- "Time Table" --> TargetPosScheduler
    TargetPosScheduler -- "Manages" --> TargetPosTask
    TargetPosTask -- "Instance Check" --> TargetPosTaskSingleton
    TargetPosTask -- "Spawns" --> AllTradedTask
    AllTradedTask -- "Spawns" --> OrderTask
    OrderTask -- "Calls" --> TqApi
    TqApi -- "Updates" --> Account
```

**Sources:** [tqsdk/lib/target_pos_task.py:65-123](), [tqsdk/lib/target_pos_scheduler.py:19-50](), [tqsdk/api.py:92-138]()

## TargetPosTask: Automated Position Adjustment

The `TargetPosTask` is the workhorse of the position management system. It ensures that the net position of a specific symbol in a specific account matches a user-defined target.

### Key Features
*   **Singleton Enforcement**: Uses `TargetPosTaskSingleton` to ensure that only one task manages a specific `(account, symbol)` pair. This prevents conflicting orders from multiple instances [tqsdk/lib/target_pos_task.py:22-62]().
*   **Price Following**: Automatically adjusts order prices based on market updates if the `price` parameter is set to `"ACTIVE"` or `"PASSIVE"` [tqsdk/lib/target_pos_task.py:100-103]().
*   **Offset Priority**: Handles complex exchange rules for closing "today" vs "yesterday" positions through the `offset_priority` string [tqsdk/lib/target_pos_task.py:105-114]().
*   **Large Order Fragmentation**: Supports "Big Order Splitting" using `min_volume` and `max_volume` to randomize order sizes [tqsdk/lib/target_pos_task.py:82-94]().

### Internal Data Flow and Task Loop

The `TargetPosTask` operates as an asynchronous loop that reacts to changes in the target position or market data.

```mermaid
graph TD
    subgraph "Input Processing"
        SetTarget["set_target_volume()"]
        PosChan["_pos_chan (TqChan)"]
    end

    subgraph "Main Loop: _target_pos_task()"
        WaitUpdate["api.wait_update()"]
        CheckTime["_is_in_trading_time()"]
        GetPosition["Current Position (api.get_position)"]
        CalcDiff["Calculate Target Delta"]
    end

    subgraph "Execution Logic"
        OffsetPriority["Apply offset_priority logic"]
        SpawnExecution["Spawn InsertOrderUntilAllTradedTask"]
        MonitorTrades["Monitor trade_chan"]
    end

    SetTarget --> PosChan
    PosChan --> WaitUpdate
    WaitUpdate --> CheckTime
    CheckTime -- "Yes" --> GetPosition
    GetPosition --> CalcDiff
    CalcDiff -- "Delta != 0" --> OffsetPriority
    OffsetPriority --> SpawnExecution
    SpawnExecution --> MonitorTrades
    MonitorTrades --> WaitUpdate
```

**Sources:** [tqsdk/lib/target_pos_task.py:355-409](), [tqsdk/lib/target_pos_task.py:411-447](), [tqsdk/lib/target_pos_task.py:503-520]()

## The Order Management System (OMS)

The underlying execution layers handle the "dirty work" of interacting with the `TqApi`.

### Execution Layer Responsibilities

| Class | Role | Key Functions |
| :--- | :--- | :--- |
| `InsertOrderUntilAllTradedTask` | High-level execution manager. Handles price following, retries, and large order splitting. | `_get_price()`, `_check_price()`, `_get_order()` [tqsdk/lib/target_pos_task.py:503-623]() |
| `InsertOrderTask` | Low-level order tracker. Manages a single `insert_order` call and waits for it to be filled or cancelled. | `api.insert_order()`, `api.cancel_order()` [tqsdk/lib/target_pos_task.py:625-696]() |

### Price Following Logic

The `InsertOrderUntilAllTradedTask` implements a reactive price strategy. If the market moves and the order is no longer at the target price (e.g., the "Ask" price moves away from an "ACTIVE" buy order), the task cancels the existing order and resubmits at the new price.

```mermaid
graph LR
    subgraph "Price Monitoring"
        MarketUpdate["Market Quote Update"]
        PriceCheck["_check_price()"]
    end

    subgraph "Action"
        CancelOrder["api.cancel_order()"]
        NewOrder["New InsertOrderTask"]
    end

    MarketUpdate --> PriceCheck
    PriceCheck -- "Price Discrepancy > 0" --> CancelOrder
    CancelOrder --> NewOrder
```

**Sources:** [tqsdk/lib/target_pos_task.py:594-613](), [tqsdk/lib/target_pos_task.py:614-623]()

## Advanced Orchestration: TargetPosScheduler

For strategies that require changing positions over time (e.g., a time-weighted execution or a scheduled rebalance), `TargetPosScheduler` provides a higher-level abstraction.

### Scheduler Operation
The scheduler takes a `pandas.DataFrame` (the "Time Table") containing columns for `interval` (seconds) and `target_pos`. It iterates through these rows, creating a `TargetPosTask` for each interval and ensuring the position is adjusted before the deadline [tqsdk/lib/target_pos_scheduler.py:116-151]().

```mermaid
graph TD
    subgraph "Scheduler Input"
        DF["Time Table (DataFrame)<br/>[interval, target_pos, price]"]
    end

    subgraph "Execution Phase"
        Loop["Iterate Rows"]
        CalcDeadline["Calculate Deadline<br/>(Market Time + Interval)"]
        CreateTask["TargetPosTask.set_target_volume()"]
        Wait["Wait for Deadline or Completion"]
    end

    DF --> Loop
    Loop --> CalcDeadline
    CalcDeadline --> CreateTask
    CreateTask --> Wait
    Wait --> Loop
```

**Sources:** [tqsdk/lib/target_pos_scheduler.py:52-114](), [tqsdk/lib/target_pos_scheduler.py:153-197]()

## Summary of Usage Rules
1.  **Avoid Conflicts**: Do not use `api.insert_order()` manually on a symbol that is being managed by a `TargetPosTask` [tqsdk/lib/target_pos_task.py:80-81]().
2.  **Wait for Updates**: `TargetPosTask` only performs actions during `api.wait_update()`. If the main loop stops calling `wait_update()`, position adjustment will cease [tqsdk/lib/target_pos_task.py:76-77]().
3.  **Multi-Account**: In multi-account setups, the `account` parameter must be explicitly passed to the `TargetPosTask` constructor [tqsdk/lib/target_pos_task.py:39-41]().

**Sources:** [tqsdk/lib/target_pos_task.py:1-696](), [tqsdk/lib/target_pos_scheduler.py:1-197](), [tqsdk/api.py:92-138]()

---

# Page: Algorithmic Trading

# Algorithmic Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/algorithm/twap.py](tqsdk/algorithm/twap.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/symbols.py](tqsdk/symbols.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



This document covers the algorithmic trading capabilities within TqSdk, including sophisticated order execution algorithms, position scheduling systems, and automated trading strategies. The focus is on higher-level algorithmic components that build upon the basic position management functionality.

## Overview

TqSdk provides a comprehensive algorithmic trading framework that enables automated execution of complex trading strategies. The system is built around several key components that work together to provide sophisticated order execution, timing control, and strategy scheduling capabilities.

```mermaid
graph TB
    subgraph "Algorithmic Trading Layer"
        Twap["Twap<br/>tqsdk.algorithm.twap.Twap"]
        TargetPosScheduler["TargetPosScheduler<br/>tqsdk.lib.target_pos_scheduler.TargetPosScheduler"]
        VwapTable["vwap_table<br/>tqsdk.algorithm.time_table_generater.vwap_table"]
    end
    
    subgraph "Order Execution Engine"
        IOUATTask["InsertOrderUntilAllTradedTask<br/>tqsdk.lib.InsertOrderUntilAllTradedTask"]
        TargetPosTask["TargetPosTask<br/>tqsdk.lib.TargetPosTask"]
    end
    
    subgraph "Core Trading Infrastructure"
        TqApi["TqApi<br/>tqsdk.api.TqApi"]
        TqChan["TqChan<br/>tqsdk.channel.TqChan"]
        TradingAccounts["Trading Accounts<br/>TqSim, TqAccount"]
    end
    
    subgraph "Market Data & Timing"
        QuoteData["Quote<br/>tqsdk.objs.Quote"]
        TimeTable["TqTimeTable<br/>tqsdk.lib.time_table.TqTimeTable"]
    end
    
    Twap --> IOUATTask
    TargetPosScheduler --> TargetPosTask
    VwapTable --> TargetPosScheduler
    
    TargetPosTask --> IOUATTask
    
    IOUATTask --> TqApi
    TargetPosTask --> TqChan
    TqApi --> TradingAccounts
    
    Twap --> QuoteData
    TargetPosScheduler --> TimeTable
    
    QuoteData --> TqApi
```

**Sources:** [tqsdk/algorithm/twap.py:18-53](), [tqsdk/algorithm/time_table_generater.py:21-48](), [tqsdk/algorithm/time_table_generater.py:145-178]()

## TWAP Algorithm

The Time-Weighted Average Price (TWAP) algorithm implemented in the `Twap` class provides sophisticated order slicing and execution over specified time periods. This algorithm breaks large orders into smaller chunks and executes them at random intervals to minimize market impact [tqsdk/algorithm/twap.py:18-35]().

### TWAP Architecture

```mermaid
graph TB
    subgraph "TWAP Logic Space"
        TwapInit["Twap.__init__"]
        VolumeGen["_get_volume_list"]
        TimeGen["_get_deadline_timestamp"]
        
        subgraph "Execution Loop"
            InsertOrder["_insert_order"]
            ActiveOrder["_insert_order_active"]
        end
        
        TradeTracking["_trade_recv"]
    end
    
    subgraph "Code Entity Space"
        IOUAT["InsertOrderUntilAllTradedTask"]
        QuoteObj["Quote Entity"]
        TradingTime["_get_trading_timestamp"]
        RandomList["_gen_random_list"]
    end
    
    TwapInit --> VolumeGen
    TwapInit --> TimeGen
    VolumeGen --> RandomList
    TimeGen --> TradingTime
    
    VolumeGen --> InsertOrder
    TimeGen --> InsertOrder
    
    InsertOrder --> IOUAT
    ActiveOrder --> IOUAT
    InsertOrder --> QuoteObj
    
    TradeTracking --> TwapInit
```

**Sources:** [tqsdk/algorithm/twap.py:51-144](), [tqsdk/algorithm/twap.py:154-167](), [tqsdk/algorithm/twap.py:182-185]()

### TWAP Implementation Details

The TWAP algorithm operates through several key phases:

| Phase | Component | Function | Description |
|-------|-----------|----------|-------------|
| **Initialization** | `Twap.__init__` | Parameter Setup | Validates volume ranges, duration, and account [tqsdk/algorithm/twap.py:120-137](). |
| **Volume Distribution** | `_get_volume_list` | Order Slicing | Creates random volume list within `min_volume_each_order` and `max_volume_each_order` [tqsdk/algorithm/twap.py:136-137](). |
| **Time Distribution** | `_get_deadline_timestamp` | Time Slicing | Calculates random time intervals for execution using `_get_trading_timestamp` [tqsdk/algorithm/twap.py:182-185](). |
| **Passive Execution** | `_insert_order` | Initial Orders | Places orders at passive prices; switches to active when 2/3 of interval has passed or 2s remain [tqsdk/algorithm/twap.py:24-29](). |
| **Trade Monitoring** | `_trade_recv` | Performance Tracking | Accumulates trades into `self.trades` and calculates `average_trade_price` [tqsdk/algorithm/twap.py:147-152](). |

**Sources:** [tqsdk/algorithm/twap.py:18-175]()

## TargetPosScheduler and Time Tables

The `TargetPosScheduler` provides a framework for executing multi-phase trading strategies based on a `TqTimeTable`. Instead of a single target, it manages a sequence of targets over time [tqsdk/algorithm/time_table_generater.py:21-48]().

### Schedule Generation

TqSdk provides utility functions to generate common algorithmic schedules:

*   **`twap_table`**: Generates a `TqTimeTable` based on TWAP logic. It splits the total `delta_pos` into random steps and alternates between `PASSIVE` and `ACTIVE` pricing [tqsdk/algorithm/time_table_generater.py:21-142]().
*   **`vwap_table`**: Generates a schedule based on Volume-Weighted Average Price. it samples the last 10 days of 1-minute K-line data to estimate volume distribution and allocates orders accordingly [tqsdk/algorithm/time_table_generater.py:145-160]().

### Time Table Structure

A `TqTimeTable` is a specialized `pandas.DataFrame` [tqsdk/lib/time_table.py:9-15]().

| Column | Type | Description |
|--------|------|-------------|
| `interval` | float | Duration in seconds for this specific task phase [tqsdk/algorithm/time_table_generater.py:45](). |
| `target_pos` | int | The target net position to achieve by the end of the interval [tqsdk/algorithm/time_table_generater.py:46](). |
| `price` | str | Pricing mode: `PASSIVE` (queue), `ACTIVE` (take), or `None` (pause) [tqsdk/algorithm/time_table_generater.py:47](). |

**Sources:** [tqsdk/algorithm/time_table_generater.py:21-160](), [tqsdk/lib/time_table.py:9-15]()

## Data Tools for Algorithms

Algorithmic trading often requires historical data for parameter estimation (like VWAP). TqSdk provides `DataDownloader` and `DataSeries` for these purposes.

### Data Acquisition Flow

```mermaid
graph TB
    subgraph "Data Entity Space"
        DD["DataDownloader"]
        DS["DataSeries"]
        BT["TqBacktest"]
    end
    
    subgraph "Code Function Space"
        RunDD["DataDownloader._run"]
        RunDS["DataSeries._run"]
        BTHandler["TqBacktest._md_handler"]
    end
    
    subgraph "Storage & Network"
        CacheDir["~/.tqsdk/data_series_1"]
        MDChan["_md_send_chan"]
    end
    
    DD --> RunDD
    DS --> RunDS
    BT --> BTHandler
    
    RunDS --> CacheDir
    BTHandler --> MDChan
```

**Sources:** [tqsdk/tools/downloader.py:32-130](), [tqsdk/data_series.py:18-71](), [tqsdk/backtest.py:145-157]()

### Historical Data Components

1.  **`DataDownloader`**: A tool for professional users to download large batches of historical tick or K-line data to CSV files [tqsdk/tools/downloader.py:32-41]().
2.  **`DataSeries`**: An internal module supporting arbitrary time-range K-line/Tick requests. It implements local caching in `~/.tqsdk/data_series_1` and handles data merging and adjustment (split/dividend) [tqsdk/data_series.py:18-43]().
3.  **`TqBacktest`**: Provides the environment for testing these algorithms. It simulates `Quote` updates from K-line or Tick data and handles order matching based on price/volume [tqsdk/backtest.py:34-66]().

**Sources:** [tqsdk/tools/downloader.py:32-130](), [tqsdk/data_series.py:18-61](), [tqsdk/backtest.py:34-66]()

---

# Page: Example Strategies

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/_static/trading_system.svg](doc/_static/trading_system.svg)
- [doc/demo/index.rst](doc/demo/index.rst)
- [doc/images/vscode_kill_terminal.png](doc/images/vscode_kill_terminal.png)
- [tqsdk/demo/example/doublema.py](tqsdk/demo/example/doublema.py)
- [tqsdk/demo/example/dualthrust.py](tqsdk/demo/example/dualthrust.py)
- [tqsdk/demo/example/escalator.py](tqsdk/demo/example/escalator.py)
- [tqsdk/demo/example/fairy_four_price.py](tqsdk/demo/example/fairy_four_price.py)
- [tqsdk/demo/example/gridtrading.py](tqsdk/demo/example/gridtrading.py)
- [tqsdk/demo/example/gridtrading_async.py](tqsdk/demo/example/gridtrading_async.py)
- [tqsdk/demo/example/momentum.py](tqsdk/demo/example/momentum.py)
- [tqsdk/demo/example/random_forest.py](tqsdk/demo/example/random_forest.py)
- [tqsdk/demo/example/rbreaker.py](tqsdk/demo/example/rbreaker.py)
- [tqsdk/demo/example/rbreaker2.py](tqsdk/demo/example/rbreaker2.py)
- [tqsdk/demo/example/turtle.py](tqsdk/demo/example/turtle.py)
- [tqsdk/demo/example/vwap.py](tqsdk/demo/example/vwap.py)
- [tqsdk/demo/tutorial/t10.py](tqsdk/demo/tutorial/t10.py)
- [tqsdk/demo/tutorial/t20.py](tqsdk/demo/tutorial/t20.py)
- [tqsdk/demo/tutorial/t30.py](tqsdk/demo/tutorial/t30.py)
- [tqsdk/demo/tutorial/t40.py](tqsdk/demo/tutorial/t40.py)
- [tqsdk/demo/tutorial/t41.py](tqsdk/demo/tutorial/t41.py)
- [tqsdk/demo/tutorial/t60.py](tqsdk/demo/tutorial/t60.py)
- [tqsdk/demo/tutorial/t70.py](tqsdk/demo/tutorial/t70.py)
- [tqsdk/demo/tutorial/t71.py](tqsdk/demo/tutorial/t71.py)
- [tqsdk/demo/tutorial/t80.py](tqsdk/demo/tutorial/t80.py)

</details>



This document covers the tutorial examples and demo strategies provided in TqSdk that demonstrate common trading patterns and usage scenarios. These examples serve as practical guides for implementing automated trading strategies using the TqSdk framework.

For information about the underlying position management tools used in these strategies, see [Position Management](#4.1). For details about the algorithmic trading components, see [Algorithmic Trading](#4.2).

## Tutorial Example Categories

The TqSdk tutorial examples are organized in a numbered sequence that progressively introduces concepts from basic market data access to complex trading strategies. These examples demonstrate real-world usage patterns of the core TqSdk components.

```mermaid
graph TB
    subgraph "Basic Data Access"
        t10["t10.py<br/>Basic Quote Access"]
        t20["t20.py<br/>Change Detection"]
        t30["t30.py<br/>Tick & K-line Monitoring"]
    end
    
    subgraph "Order Management"
        t40["t40.py<br/>Order Status Monitoring"]
        t41["t41.py<br/>Open & Close Positions"]
    end
    
    subgraph "Trading Strategies"
        t60["t60.py<br/>MA Strategy (Direct Orders)"]
        t70["t70.py<br/>MA Strategy (TargetPosTask)"]
        t71["t71.py<br/>Candlestick Pattern Strategy"]
        t80["t80.py<br/>Spread Trading Strategy"]
    end
    
    subgraph "Core Components Used"
        TqApi["TqApi"]
        TqAuth["TqAuth"]
        TargetPosTask["TargetPosTask"]
        get_quote["get_quote()"]
        get_kline_serial["get_kline_serial()"]
        insert_order["insert_order()"]
        wait_update["wait_update()"]
        is_changing["is_changing()"]
    end
    
    t10 --> TqApi
    t10 --> TqAuth
    t10 --> get_quote
    
    t20 --> wait_update
    t20 --> is_changing
    
    t30 --> get_kline_serial
    
    t40 --> insert_order
    t41 --> insert_order
    
    t60 --> insert_order
    t70 --> TargetPosTask
    t71 --> TargetPosTask
    t80 --> TargetPosTask
```

Sources: [tqsdk/demo/tutorial/t10.py:1-17](), [tqsdk/demo/tutorial/t20.py:1-25](), [tqsdk/demo/tutorial/t30.py:1-29](), [tqsdk/demo/tutorial/t40.py:1-23](), [tqsdk/demo/tutorial/t41.py:1-21](), [tqsdk/demo/tutorial/t60.py:1-37](), [tqsdk/demo/tutorial/t70.py:1-30](), [tqsdk/demo/tutorial/t71.py:1-39](), [tqsdk/demo/tutorial/t80.py:1-34]()

## Basic Market Data Examples

### Quote Access Pattern (t10)

The simplest example demonstrates basic market data access using `TqApi.get_quote()`. This pattern establishes the foundation for all trading strategies that require real-time price information.

| Component | Usage | Purpose |
|-----------|-------|---------|
| `TqApi` | Primary interface | Main API entry point |
| `TqAuth` | Authentication | User credential management |
| `get_quote()` | Market data access | Real-time quote subscription |

**Key Pattern**: [tqsdk/demo/tutorial/t10.py:8-13]() shows the basic initialization and quote access pattern used throughout all examples.

### Change Detection Pattern (t20)

Demonstrates the event-driven programming model using `wait_update()` and `is_changing()` methods. This pattern is fundamental to all reactive trading strategies.

**Key Concepts**:
- Event loop with `api.wait_update()` [tqsdk/demo/tutorial/t20.py:15]()
- Field-specific change detection [tqsdk/demo/tutorial/t20.py:20]()
- Multi-field change monitoring [tqsdk/demo/tutorial/t20.py:23]()

### Time Series Data Access (t30)

Shows how to work with tick data and K-line series using `get_tick_serial()` and `get_kline_serial()`. This example introduces the pandas DataFrame interface for historical data analysis.

**Data Access Methods**:
- `get_tick_serial()` for tick-level data [tqsdk/demo/tutorial/t30.py:10]()
- `get_kline_serial()` for K-line data [tqsdk/demo/tutorial/t30.py:12]()
- Time series change detection [tqsdk/demo/tutorial/t30.py:22-28]()

Sources: [tqsdk/demo/tutorial/t10.py:1-17](), [tqsdk/demo/tutorial/t20.py:1-25](), [tqsdk/demo/tutorial/t30.py:1-29]()

## Order Management Examples

### Order Status Monitoring (t40)

Demonstrates comprehensive order, position, and account monitoring. This example shows how to track the complete lifecycle of a trading order and its effects on positions and account balance.

```mermaid
graph LR
    insert_order["insert_order()"] --> OrderRef["Order Reference"]
    OrderRef --> StatusMonitoring["Status Monitoring"]
    StatusMonitoring --> PositionUpdate["Position Update"]
    StatusMonitoring --> AccountUpdate["Account Update"]
    
    subgraph "Monitored Fields"
        OrderStatus["order.status"]
        VolumeOrign["order.volume_orign"]
        VolumeLeft["order.volume_left"]
        PosLongToday["position.pos_long_today"]
        Available["account.available"]
    end
    
    StatusMonitoring --> OrderStatus
    StatusMonitoring --> VolumeOrign
    StatusMonitoring --> VolumeLeft
    PositionUpdate --> PosLongToday
    AccountUpdate --> Available
```

**Monitoring Pattern**: [tqsdk/demo/tutorial/t40.py:15-22]() shows the standard pattern for monitoring order execution, position changes, and account updates simultaneously.

### Position Lifecycle Management (t41)

Demonstrates the complete lifecycle of opening and closing positions using direct order placement. Shows the synchronous pattern of waiting for order completion.

**Order Sequence**:
1. Open position with `insert_order()` [tqsdk/demo/tutorial/t41.py:9]()
2. Wait for completion [tqsdk/demo/tutorial/t41.py:10-11]()
3. Close position [tqsdk/demo/tutorial/t41.py:14-15]()
4. Wait for completion [tqsdk/demo/tutorial/t41.py:16-17]()

Sources: [tqsdk/demo/tutorial/t40.py:1-23](), [tqsdk/demo/tutorial/t41.py:1-21]()

## Strategy Implementation Patterns

### Moving Average Strategy Comparison

Two implementations of the same moving average strategy demonstrate different approaches to position management:

#### Direct Order Approach (t60)

Uses `insert_order()` directly for position management. This approach provides fine-grained control but requires manual order lifecycle management.

**Strategy Logic**:
- Calculate 15-period moving average [tqsdk/demo/tutorial/t60.py:19]()
- Open position when price > MA [tqsdk/demo/tutorial/t60.py:21-24]()
- Close position when price < MA [tqsdk/demo/tutorial/t60.py:31-34]()

#### TargetPosTask Approach (t70)

Uses `TargetPosTask` for automated position management. This approach simplifies position handling by managing the order lifecycle automatically.

**Strategy Logic**:
- Same MA calculation [tqsdk/demo/tutorial/t70.py:20]()
- Set target position when price > MA [tqsdk/demo/tutorial/t70.py:24-25]()
- Set target to zero when price < MA [tqsdk/demo/tutorial/t70.py:27-29]()

```mermaid
graph TB
    subgraph "Direct Order Approach (t60)"
        MA_Calc1["MA Calculation"]
        Price_Check1["Price vs MA Check"]
        Direct_Order["insert_order()"]
        Manual_Lifecycle["Manual Order Management"]
    end
    
    subgraph "TargetPosTask Approach (t70)"
        MA_Calc2["MA Calculation"]
        Price_Check2["Price vs MA Check"]
        Set_Target["set_target_volume()"]
        Auto_Lifecycle["Automatic Order Management"]
    end
    
    MA_Calc1 --> Price_Check1
    Price_Check1 --> Direct_Order
    Direct_Order --> Manual_Lifecycle
    
    MA_Calc2 --> Price_Check2
    Price_Check2 --> Set_Target
    Set_Target --> Auto_Lifecycle
    
    style Auto_Lifecycle fill:#e1f5fe
    style Manual_Lifecycle fill:#fff3e0
```

### Candlestick Pattern Strategy (t71)

Implements a strategy based on consecutive candlestick patterns. Demonstrates pandas DataFrame operations for pattern recognition.

**Pattern Recognition Logic**:
- Monitor K-line generation [tqsdk/demo/tutorial/t71.py:22]()
- Compare close vs open prices [tqsdk/demo/tutorial/t71.py:27-28]()
- Detect consecutive patterns [tqsdk/demo/tutorial/t71.py:29-38]()

**Position Management**: Uses `TargetPosTask` with `offset_priority="今昨开"` for optimal position handling [tqsdk/demo/tutorial/t71.py:17]().

### Spread Trading Strategy (t80)

Demonstrates pairs trading using spread calculation between near-month and deferred contracts. Shows how to manage multiple instruments simultaneously.

**Strategy Components**:
- Dual quote monitoring [tqsdk/demo/tutorial/t80.py:13-14]()
- Spread calculation [tqsdk/demo/tutorial/t80.py:23]()
- Paired position management [tqsdk/demo/tutorial/t80.py:25-33]()

**Multi-Instrument Pattern**:
```mermaid
graph LR
    NearQuote["quote_near<br/>(SHFE.rb2104)"]
    DeferredQuote["quote_deferred<br/>(SHFE.rb2105)"]
    SpreadCalc["Spread Calculation"]
    NearTarget["target_pos_near<br/>TargetPosTask"]
    DeferredTarget["target_pos_deferred<br/>TargetPosTask"]
    
    NearQuote --> SpreadCalc
    DeferredQuote --> SpreadCalc
    SpreadCalc --> NearTarget
    SpreadCalc --> DeferredTarget
    
    subgraph "Trading Logic"
        Condition1["spread > 250:<br/>Short Near, Long Deferred"]
        Condition2["spread < 200:<br/>Close All Positions"]
    end
    
    SpreadCalc --> Condition1
    SpreadCalc --> Condition2
```

Sources: [tqsdk/demo/tutorial/t60.py:1-37](), [tqsdk/demo/tutorial/t70.py:1-30](), [tqsdk/demo/tutorial/t71.py:1-39](), [tqsdk/demo/tutorial/t80.py:1-34]()

## Advanced Demo Strategies

Beyond the basic tutorials, TqSdk provides several production-style strategy demos that implement well-known trading algorithms.

### R-Breaker Strategy

The R-Breaker strategy is a classic intraday trading system that combines trend-following and reversal components.

**Implementation Variations**:
- **Overnight (rbreaker.py)**: Maintains positions across trading sessions [tqsdk/demo/example/rbreaker.py:6]().
- **Intraday (rbreaker2.py)**: Closes all positions before the market close (typically 14:50) [tqsdk/demo/example/rbreaker2.py:6-15]().

**Core Logic**:
The strategy calculates seven price levels (Pivot, Breakout Buy/Sell, Setup Buy/Sell, Enter Buy/Sell) based on the previous day's High, Low, and Close [tqsdk/demo/example/rbreaker.py:17-33](). It then triggers trades based on price interaction with these levels.

### Dual Thrust Strategy

Dual Thrust is a range-breakout strategy that calculates upper and lower rails based on the maximum of several range calculations (High-Close or Close-Low) over a lookback period [tqsdk/demo/example/dualthrust.py:6-36]().

**Key Logic**:
- Calculates `range` based on $N$ days of history [tqsdk/demo/example/dualthrust.py:28-32]().
- Dynamic rail updates: Recalculates when a new daily K-line is generated [tqsdk/demo/example/dualthrust.py:43-44]().
- Execution: Long when price > `buy_line`, short when price < `sell_line` [tqsdk/demo/example/dualthrust.py:47-52]().

### Fairy Four Price (菲阿里四价)

An intraday breakout strategy based on four key prices from the previous session: High, Low, Close, and the current session's Open [tqsdk/demo/example/fairy_four_price.py:6-26]().

**Features**:
- **Intraday Liquidation**: Uses a specific `close_hour` and `close_minute` to exit positions before the market closes [tqsdk/demo/example/fairy_four_price.py:53-60]().
- **Stop Loss**: Implements a stop-loss mechanism that triggers if the price breaks a rail but then reverses back past the day's opening price [tqsdk/demo/example/fairy_four_price.py:46-49]().

### Escalator Strategy (自动扶梯)

A trend-following strategy that uses dual Moving Averages (MA) and relative price position within a K-line's range to identify entry points [tqsdk/demo/example/escalator.py:6-59]().

**Technical Indicators**:
- Uses the `tqsdk.ta.MA` function for calculating slow and fast averages [tqsdk/demo/example/escalator.py:37-38]().
- Implements a custom `kline_range` function to determine where the close sits relative to the High-Low range [tqsdk/demo/example/escalator.py:29-32]().

Sources: [tqsdk/demo/example/rbreaker.py:1-92](), [tqsdk/demo/example/rbreaker2.py:1-101](), [tqsdk/demo/example/dualthrust.py:1-55](), [tqsdk/demo/example/fairy_four_price.py:1-61](), [tqsdk/demo/example/escalator.py:1-91]()

## Common Implementation Patterns

### Authentication and API Initialization

All examples follow the standard initialization pattern:

```python
api = TqApi(auth=TqAuth("快期账户", "账户密码"))
```

This pattern appears consistently across [tqsdk/demo/tutorial/t10.py:8](), [tqsdk/demo/tutorial/t20.py:8](), [tqsdk/demo/tutorial/t30.py:8](), and all other examples.

### Event Loop Structure

The canonical event-driven pattern used throughout the examples:

1. Initialize API and data references.
2. Enter infinite loop with `api.wait_update()`.
3. Check for specific changes using `api.is_changing()`.
4. Execute trading logic based on changes.
5. Continue monitoring.

### Data Reference Management

Examples demonstrate proper data reference handling:
- Quote references: `api.get_quote(symbol)` 
- K-line references: `api.get_kline_serial(symbol, duration)`
- Position references: `api.get_position(symbol)`
- Account references: `api.get_account()`

### Position Management Approaches

| Approach | Use Case | Complexity | Control Level |
|----------|----------|------------|---------------|
| Direct Orders | Simple strategies, full control | High | Maximum |
| TargetPosTask | Most strategies, automated management | Low | Standard |
| Multi-account | Complex strategies, multiple accounts | Medium | Advanced |

Sources: [tqsdk/demo/tutorial/t10.py:1-17](), [tqsdk/demo/tutorial/t20.py:1-25](), [tqsdk/demo/tutorial/t30.py:1-29](), [tqsdk/demo/tutorial/t40.py:1-23](), [tqsdk/demo/tutorial/t41.py:1-21](), [tqsdk/demo/tutorial/t60.py:1-37](), [tqsdk/demo/tutorial/t70.py:1-30](), [tqsdk/demo/tutorial/t71.py:1-39](), [tqsdk/demo/tutorial/t80.py:1-34]()

---

# Page: Technical Analysis

# Technical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)

</details>



This document covers TqSdk's comprehensive technical analysis capabilities, including fundamental mathematical functions, technical indicators, and option pricing models. The technical analysis system is implemented through two main modules: `tqsdk.tafunc` for core mathematical functions and `tqsdk.ta` for complete technical indicators.

For details on core mathematical building blocks, see [Base Functions](#5.1).
For details on standard market indicators like MACD and RSI, see [Indicators](#5.2).
For details on Greeks and Black-Scholes pricing, see [Option Analysis](#5.3).

## System Architecture

The technical analysis system follows a layered architecture where basic mathematical functions form the foundation for complex technical indicators. It heavily leverages `pandas` and `numpy` for vectorized calculations on market data series.

### Technical Analysis Module Structure

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserStrategy["User Strategy Code"]
        JupyterNotebook["Jupyter Notebook Analysis"]
        Demo["tqsdk.demo.ta_option"]
    end
    
    subgraph "Technical Indicators Layer [tqsdk.ta]"
        MACD["MACD()"]
        RSI["RSI()"]
        ATR["ATR()"]
        BOLL["BOLL()"]
        KDJ["KDJ()"]
        DMI["DMI()"]
        OptionIndicators["BS_VALUE()<br/>OPTION_GREEKS()<br/>OPTION_IMPV()"]
    end
    
    subgraph "Base Functions Layer [tqsdk.tafunc]"
        BasicMath["ma(), ema(), sma()<br/>std(), ref()"]
        CrossFunctions["crossup(), crossdown()"]
        StatFunctions["hhv(), llv(), count()<br/>exist(), every()"]
        OptionPricing["get_bs_price()<br/>get_delta(), get_gamma()<br/>get_theta(), get_vega()"]
        TimeUtils["_timestamp_nano_to_str()<br/>_datetime_to_timestamp_nano()"]
    end
    
    subgraph "Data Sources [tqsdk.api]"
        MarketData["Market Data<br/>get_kline_serial()"]
        QuoteData["Quote Objects<br/>get_quote()"]
    end
    
    UserStrategy --> MACD
    UserStrategy --> RSI
    UserStrategy --> OptionIndicators
    JupyterNotebook --> BasicMath
    Demo --> OptionIndicators
    
    MACD --> BasicMath
    RSI --> BasicMath
    ATR --> BasicMath
    BOLL --> BasicMath
    KDJ --> BasicMath
    DMI --> BasicMath
    OptionIndicators --> OptionPricing
    
    BasicMath --> MarketData
    OptionPricing --> QuoteData
    StatFunctions --> MarketData
```

**Sources:** [tqsdk/tafunc.py:1-22](), [tqsdk/ta.py:1-16](), [tqsdk/demo/ta_option.py:1-36]()

### Function Categories and Data Flow

```mermaid
graph LR
    subgraph "Input Entities"
        KlineData["pandas.DataFrame<br/>(from get_kline_serial)"]
        QuoteData["TqQuote Object<br/>(from get_quote)"]
    end
    
    subgraph "tafunc Core Entities"
        MovingAverages["ma()<br/>ema()<br/>sma()<br/>ema2()"]
        Statistical["std()<br/>hhv()<br/>llv()"]
        Logical["crossup()<br/>crossdown()<br/>count()"]
        Mathematical["ref()"]
    end
    
    subgraph "ta Indicator Entities"
        TrendIndicators["MACD()<br/>DMA()<br/>EXPMA()"]
        MomentumIndicators["RSI()<br/>KDJ()<br/>WR()"]
        VolatilityIndicators["ATR()<br/>BOLL()"]
    end
    
    KlineData --> MovingAverages
    KlineData --> Statistical
    KlineData --> TrendIndicators
    KlineData --> MomentumIndicators
    QuoteData --> MovingAverages
    
    MovingAverages --> TrendIndicators
    Statistical --> VolatilityIndicators
    Logical --> MomentumIndicators
```

**Sources:** [tqsdk/tafunc.py:24-283](), [tqsdk/ta.py:18-257]()

## Base Functions (tafunc)

The `tqsdk.tafunc` module provides fundamental mathematical and statistical functions that serve as building blocks. These functions typically take `pandas.Series` as input and return `pandas.Series` to allow for easy chaining and integration with K-line dataframes.

### Core Mathematical Functions

| Function | Purpose | Parameters | Implementation |
|----------|---------|------------|----------------|
| `ma(series, n)` | Simple moving average | series, period | `series.rolling(n).mean()` |
| `ema(series, n)` | Exponential moving average | series, period | `series.ewm(span=n).mean()` |
| `sma(series, n, m)` | Extended exponential weighted MA | series, period, weight | `series.ewm(alpha=m/n).mean()` |
| `std(series, n)` | Standard deviation | series, period | `series.rolling(n).std()` |
| `ref(series, n)` | Reference (shift) function | series, shift_periods | `series.shift(n)` |

**Sources:** [tqsdk/tafunc.py:24-172]()

For a complete list of mathematical and statistical utilities, see [Base Functions](#5.1).

## Technical Indicators (ta)

The `tqsdk.ta` module provides high-level technical indicators. Unlike `tafunc`, these functions generally take a `pandas.DataFrame` (representing a K-line series) and return a `pandas.DataFrame` containing the calculated indicator components (e.g., the "diff", "dea", and "bar" columns for MACD).

### Major Indicator Categories

- **Trend Indicators**: Includes `MACD`, `DMA`, and `EXPMA` for identifying market direction. [tqsdk/ta.py:227-257]()
- **Momentum Indicators**: Includes `RSI`, `KDJ`, and `WR` for identifying overbought/oversold conditions. [tqsdk/ta.py:181-224]()
- **Volatility Indicators**: Includes `ATR` (Average True Range) and `BOLL` (Bollinger Bands). [tqsdk/ta.py:18-126]()

For details on specific indicator parameters and return columns, see [Indicators](#5.2).

## Option Analysis

TqSdk provides specialized functions for option traders, including Black-Scholes model implementations and Greeks calculations. These are split between `tafunc` (for raw calculations) and `ta` (for DataFrame-based analysis).

### Analysis Capabilities

- **Pricing Models**: Implementation of the Black-Scholes model via `BS_VALUE`. [tqsdk/demo/ta_option.py:15-16]()
- **Greeks**: Calculation of Delta, Gamma, Theta, Vega, and Rho using `OPTION_GREEKS`. [tqsdk/demo/ta_option.py:28-33]()
- **Volatility**: Support for both historical volatility (`get_his_volatility`) and implied volatility (`OPTION_IMPV`). [tqsdk/demo/ta_option.py:11-25]()

For a deep dive into option pricing and risk metrics, see [Option Analysis](#5.3).

## Integration with TqSdk Core

The technical analysis modules are designed to work directly with the data structures returned by `TqApi`.

```python
from tqsdk import TqApi, TqAuth, tafunc
from tqsdk.ta import MACD

api = TqApi(auth=TqAuth("user", "pass"))
# 1. Get K-line data (returns pandas.DataFrame)
klines = api.get_kline_serial("SHFE.cu2009", 60)

# 2. Use ta module for complex indicators
macd_data = MACD(klines, 12, 26, 9)

# 3. Use tafunc for custom logic
ma5 = tafunc.ma(klines.close, 5)
cross_up = tafunc.crossup(klines.close, ma5)
```

**Sources:** [tqsdk/tafunc.py:40-47](), [tqsdk/ta.py:230-240]()

---

# Page: Base Functions

# Base Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)

</details>



The `tqsdk.tafunc` module provides core mathematical functions for time series analysis that serve as the foundational building blocks for technical indicators. These functions operate on `pandas.Series` objects and implement essential mathematical operations, statistical calculations, pattern recognition, and data transformations needed for quantitative analysis. [tqsdk/tafunc.py:1-10]()

For higher-level technical indicators built using these base functions, see [Indicators](5.2). For specialized options pricing and Greeks calculations, see [Option Analysis](5.3).

## Function Categories

The base functions in `tqsdk.tafunc` are organized into several categories based on their mathematical purpose:

### Series Manipulation Functions

These functions perform basic operations on time series data:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `ref(series, n)` | Shift series by n periods | Get previous close: `ref(klines.close, 1)` |

Sources: [tqsdk/tafunc.py:24-49]()

### Statistical Functions

Core statistical operations for analysis:

| Function | Purpose | Mathematical Formula |
|----------|---------|---------------------|
| `ma(series, n)` | Simple moving average | `(x₁ + x₂ + ... + xₙ) / n` |
| `ema(series, n)` | Exponential moving average | `2*x/(n+1) + (n-1)*EMAₜ₋₁/(n+1)` |
| `std(series, n)` | Rolling standard deviation | `√(Σ(x-μ)²/n)` |

Sources: [tqsdk/tafunc.py:52-77](), [tqsdk/tafunc.py:79-109](), [tqsdk/tafunc.py:143-173]()

### Range and Extrema Functions

Functions for identifying peaks, valleys, and ranges:

| Function | Purpose | Description |
|----------|---------|-------------|
| `count(cond, n)` | Count conditions | Number of times condition is true in n periods |

Sources: [tqsdk/tafunc.py:260-283]()

### Pattern Recognition Functions

Functions for detecting crossovers and patterns:

| Function | Purpose | Logic |
|----------|---------|-------|
| `crossup(a, b)` | Upward crossover | Returns 1 when series `a` crosses above series `b` |
| `crossdown(a, b)` | Downward crossover | Returns 1 when series `a` crosses below series `b` |

Sources: [tqsdk/tafunc.py:210-233](), [tqsdk/tafunc.py:235-258]()

## Data Flow Architecture

The base functions form a processing pipeline that transforms raw market data into analytical insights. The following diagram illustrates how raw data from `TqApi` flows through `tafunc` entities to reach high-level indicators and strategies.

### Market Data to Analytical Output

```mermaid
graph TB
    subgraph "Market Data Sources (TqApi Entities)"
        Klines["K-line Data<br/>(klines.close, klines.high)"]
        Quotes["Quote Data<br/>(api.get_quote)"]
    end
    
    subgraph "tqsdk.tafunc Base Functions"
        SeriesOps["ref(series, n)<br/>(Series Shift)"]
        StatFunc["ma(series, n)<br/>ema(series, n)"]
        PatternFunc["crossup(a, b)<br/>crossdown(a, b)"]
    end
    
    subgraph "Output Transformations"
        PandasSeries["pandas.Series<br/>(Processed Values)"]
        Indicators["tqsdk.ta Indicators<br/>(ATR, MACD, BOLL)"]
        Strategies["Trading Strategies<br/>(Custom Logic)"]
    end
    
    Klines --> SeriesOps
    Klines --> StatFunc
    Quotes --> StatFunc
    
    SeriesOps --> PandasSeries
    StatFunc --> PandasSeries
    PatternFunc --> PandasSeries
    
    PandasSeries --> Indicators
    PandasSeries --> Strategies
    
    StatFunc --> Indicators
    SeriesOps --> PatternFunc
```

Sources: [tqsdk/tafunc.py:1-50](), [tqsdk/tafunc.py:79-109](), [tqsdk/tafunc.py:210-258](), [tqsdk/ta.py:18-54](), [tqsdk/ta.py:227-260]()

## Core Function Implementation Patterns

All base functions in `tqsdk.tafunc` follow consistent implementation patterns for handling `pandas.Series`.

### Moving Average Family

The moving average functions demonstrate the typical implementation approach using `rolling` and `ewm` methods from the pandas library.

```mermaid
graph LR
    Input["pandas.Series<br/>(Price Data)"]
    Processing["Rolling/EWM Window<br/>Calculation"]
    Output["pandas.Series<br/>(Averaged Values)"]
    
    Input --> Processing
    Processing --> Output
    
    subgraph "Implementation Details in tafunc.py"
        MA["ma(series, n)<br/>series.rolling(n).mean()"]
        EMA["ema(series, n)<br/>series.ewm(span=n).mean()"]
        SMA["sma(series, n, m)<br/>series.ewm(alpha=m/n).mean()"]
    end
    
    Processing --> MA
    Processing --> EMA
    Processing --> SMA
```

Sources: [tqsdk/tafunc.py:79-109](), [tqsdk/tafunc.py:143-173](), [tqsdk/tafunc.py:111-141]()

### Pattern Recognition Implementation

Pattern recognition functions use vectorized operations with `numpy.where` for performance, comparing current values against shifted values to detect state changes.

```mermaid
graph TB
    SeriesA["Series A<br/>(a)"]
    SeriesB["Series B<br/>(b)"]
    ShiftedA["Series A Shifted<br/>(a.shift(1))"]
    ShiftedB["Series B Shifted<br/>(b.shift(1))"]
    
    SeriesA --> Comparison["Vectorized Comparison<br/>np.where()"]
    SeriesB --> Comparison
    ShiftedA --> Comparison
    ShiftedB --> Comparison
    
    Comparison --> CrossUp["crossup(a, b)<br/>(a > b) & (a.shift(1) <= b.shift(1))"]
    Comparison --> CrossDown["crossdown(a, b)<br/>(a < b) & (a.shift(1) >= b.shift(1))"]
    
    CrossUp --> Result["pandas.Series<br/>(1 or 0)"]
    CrossDown --> Result
```

Sources: [tqsdk/tafunc.py:210-233](), [tqsdk/tafunc.py:235-258]()

## Specialized Mathematical Functions

### Advanced Averages

Beyond simple moving averages, the module provides specialized techniques:

- **Linear Weighted Moving Average (`ema2`)**: Recent values are weighted more heavily using a linear progression. [tqsdk/tafunc.py:175-208]()
- **Extended Exponential Weighted Moving Average (`sma`)**: Uses a specific weight `m` over period `n`. [tqsdk/tafunc.py:111-141]()

### Statistical Analysis

The module includes robust statistical functions:

- **Standard Deviation (`std`)**: A measure of volatility and dispersion using `series.rolling(n).std()`. [tqsdk/tafunc.py:52-77]()

## Integration with TqSdk Ecosystem

The base functions are the mathematical engine for the `tqsdk.ta` module. For example, the `ATR` (Average True Range) indicator uses `tafunc.ma` to smooth the true range values. [tqsdk/ta.py:53-54]() Similarly, the `MACD` indicator relies on `tafunc.ema` for its signal line and histogram calculations. [tqsdk/ta.py:257-259]()

### Indicator Dependency Example

| Indicator (`tqsdk.ta`) | Dependency (`tqsdk.tafunc`) |
|-----------------------|----------------------------|
| `ATR`                 | `ma`                       |
| `BIAS`                | `ma`                       |
| `BOLL`                | `ma`                       |
| `DMI`                 | `ma`                       |
| `KDJ`                 | `sma`                      |
| `MACD`                | `ema`                      |

Sources: [tqsdk/ta.py:53](), [tqsdk/ta.py:83](), [tqsdk/ta.py:121](), [tqsdk/ta.py:171-176](), [tqsdk/ta.py:221-222](), [tqsdk/ta.py:257-259]()

---

# Page: Indicators

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)

</details>



This page documents the technical indicators in the `tqsdk.ta` module, including MACD, BOLL, ATR, and other commonly used indicators. These indicators are mathematical calculations based on K-line data for technical analysis. For base calculation functions that support these indicators, see page 5.1.

## tqsdk.ta Module Overview  

The `tqsdk.ta` module provides 28 technical indicator functions that take pandas DataFrame K-line data as input and return calculated indicator values. Each function is implemented to work with TqSdk's data format and integrates with `tqsdk.tafunc` base calculation functions.

### Technical Analysis Architecture

```mermaid
graph TD
    subgraph "tqsdk.ta Module Functions"
        ATR["ATR()<br/>line 18"]
        MACD["MACD()<br/>line 227"] 
        BOLL["BOLL()<br/>line 88"]
        RSI["RSI()<br/>line 382"]
        KDJ["KDJ()<br/>line 181"]
        DMI["DMI()<br/>line 129"]
        SAR["SAR()<br/>line 311"]
        CCI["CCI()<br/>line 640"]
        OBV["OBV()<br/>line 678"]
        WR["WR()<br/>line 350"]
        BIAS["BIAS()<br/>line 57"]
        VR["VR()<br/>line 453"]
        ARBR["ARBR()<br/>line 487"]
        DMA["DMA()<br/>line 525"]
        EXPMA["EXPMA()<br/>line 564"]
        CR["CR()<br/>line 601"]
        Other["13 More Functions"]
    end
    
    subgraph "tqsdk.tafunc Base Functions"
        ma["tafunc.ma()<br/>line 79"]
        ema["tafunc.ema()<br/>line 143"] 
        sma["tafunc.sma()<br/>line 111"]
        std["tafunc.std()<br/>line 52"]
        rolling_ops["pandas.rolling()<br/>operations"]
    end
    
    subgraph "Data Flow"
        df_input["df (pandas.DataFrame)<br/>K-line data with OHLCV"]
        df_output["pandas.DataFrame<br/>with indicator columns"]
    end
    
    df_input --> ATR & MACD & BOLL & RSI & KDJ & DMI & SAR & CCI & OBV & WR & BIAS & VR & ARBR & DMA & EXPMA & CR & Other
    ATR & MACD & BOLL & RSI & KDJ & DMI & SAR & CCI & OBV & WR & BIAS & VR & ARBR & DMA & EXPMA & CR & Other --> df_output
    
    MACD --> ema
    BOLL --> ma & rolling_ops
    RSI --> sma
    ATR --> ma
    DMI --> ma
    KDJ --> sma
    DMA --> ma
    EXPMA --> ema
    CR --> ma
```

Sources: [tqsdk/ta.py:5-8](), [tqsdk/ta.py:18](), [tqsdk/ta.py:227](), [tqsdk/ta.py:88](), [tqsdk/tafunc.py:79](), [tqsdk/tafunc.py:143]()

## Core Indicator Functions

The `tqsdk.ta` module exposes indicator functions that follow a consistent signature pattern. Each function accepts a K-line DataFrame as the first parameter, followed by indicator-specific parameters, and returns a pandas DataFrame with calculated columns.

### Function Signature and Return Value Patterns

```mermaid
graph TB
    subgraph "Common Function Signatures"
        ATR_sig["ATR(df, n)<br/>→ DataFrame['tr', 'atr']"]
        MACD_sig["MACD(df, short, long, m)<br/>→ DataFrame['diff', 'dea', 'bar']"]
        BOLL_sig["BOLL(df, n, p)<br/>→ DataFrame['mid', 'top', 'bottom']"]
        RSI_sig["RSI(df, n)<br/>→ DataFrame['rsi']"]
        KDJ_sig["KDJ(df, n, m1, m2)<br/>→ DataFrame['k', 'd', 'j']"]
        Single_param["Single Period Functions<br/>WR, CCI, BIAS, VR"]
        Multi_param["Multi Period Functions<br/>DMI, DMA, EXPMA, CR"]
        No_param["No Parameter Functions<br/>ASI, OBV, B3612"]
    end
    
    subgraph "Return DataFrame Pattern"
        all_return["All functions return<br/>pandas.DataFrame<br/>with calculated columns"]
    end
    
    ATR_sig & MACD_sig & BOLL_sig & RSI_sig & KDJ_sig & Single_param & Multi_param & No_param --> all_return
```

Sources: [tqsdk/ta.py:18-28](), [tqsdk/ta.py:227-240](), [tqsdk/ta.py:88-100](), [tqsdk/ta.py:382-392](), [tqsdk/ta.py:181-197]()

## Available Technical Indicators

The `tqsdk.ta` module provides 28 technical indicator functions. Each function takes a K-line DataFrame as the first parameter and returns a DataFrame with calculated indicator values:

| Function | Line | Parameters | Return Columns | Category |
|----------|------|------------|----------------|----------|
| `ATR` | 18 | `n`: period | `tr`, `atr` | Volatility |
| `BIAS` | 57 | `n`: period | `bias` | Momentum |
| `BOLL` | 88 | `n`: period, `p`: factor | `mid`, `top`, `bottom` | Volatility |
| `DMI` | 129 | `n`, `m`: periods | `atr`, `pdi`, `mdi`, `adx`, `adxr` | Trend |
| `KDJ` | 181 | `n`, `m1`, `m2`: periods | `k`, `d`, `j` | Momentum |
| `MACD` | 227 | `short`, `long`, `m`: periods | `diff`, `dea`, `bar` | Trend |
| `SAR` | 311 | `n`: period, `step`, `max` | `sar` | Trend |
| `WR` | 350 | `n`: period | `wr` | Momentum |
| `RSI` | 382 | `n`: period | `rsi` | Momentum |
| `ASI` | 415 | - | `asi` | Momentum |
| `VR` | 453 | `n`: period | `vr` | Volume |
| `ARBR` | 487 | `n`: period | `ar`, `br` | Sentiment |
| `DMA` | 525 | `short`, `long`, `m`: periods | `ddd`, `ama` | Trend |
| `EXPMA` | 564 | `p1`, `p2`: periods | `ma1`, `ma2` | Trend |
| `CR` | 601 | `n`, `m`: periods | `cr`, `crma` | Energy |
| `CCI` | 640 | `n`: period | `cci` | Momentum |
| `OBV` | 678 | - | `obv` | Volume |
| `CDP` | 709 | `n`: period | `ah`, `al`, `nh`, `nl` | Support/Resistance |
| `HCL` | 752 | `n`: period | `mah`, `mal`, `mac` | Trend |
| `ENV` | 790 | `n`: period, `k`: factor | `upper`, `lower` | Volatility |
| `MIKE` | 827 | `n`: period | `wr`, `mr`, `sr`, `ws`, `ms`, `ss` | Support/Resistance |
| `PUBU` | 877 | `m`: period | `pb` | Trend |
| `BBI` | 909 | `n1`, `n2`, `n3`, `n4`: periods | `bbi` | Trend |
| `DKX` | 948 | `m`: period | `b`, `d` | Trend |
| `BBIBOLL` | 990 | `n`, `m`: parameters | `bbiboll`, `upr`, `dwn` | Volatility |
| `ADTM` | 1032 | `n`, `m`: periods | `adtm`, `adtmma` | Sentiment |
| `B3612` | 1077 | - | `b36`, `b612` | Bias |
| `DBCD` | 1110 | `n`, `m`, `t`: parameters | `dbcd`, `mm` | Bias |

Sources: [tqsdk/ta.py:18-1110]()

## Indicator Categories

The technical indicators provided by TqSdk can be categorized by their analytical purpose:

### Trend Indicators

Trend indicators help identify the direction of market movement:

- **MACD (Moving Average Convergence Divergence)**: Uses the convergence and divergence of moving averages to indicate trend direction and strength [tqsdk/ta.py:227]().
- **BOLL (Bollinger Bands)**: Uses a moving average with upper and lower bands based on standard deviation to identify volatility and potential overbought/oversold conditions [tqsdk/ta.py:88]().
- **DMA (Different of Moving Average)**: Measures the difference between two moving averages [tqsdk/ta.py:525]().
- **EXPMA (Exponential Moving Average)**: Shows two exponential moving averages for different periods [tqsdk/ta.py:564]().

Sources: [tqsdk/ta.py:88](), [tqsdk/ta.py:227](), [tqsdk/ta.py:525](), [tqsdk/ta.py:564]()

### Momentum Indicators

Momentum indicators help identify the strength or weakness of a price trend:

- **RSI (Relative Strength Index)**: Measures the speed and change of price movements on a scale of 0 to 100 [tqsdk/ta.py:382]().
- **KDJ (Stochastic Oscillator)**: Shows the position of the current price relative to the high-low range over a specified period [tqsdk/ta.py:181]().
- **WR (Williams %R)**: Shows the current closing price in relation to the high and low of the past N periods [tqsdk/ta.py:350]().
- **CCI (Commodity Channel Index)**: Measures a security's variation from its statistical mean [tqsdk/ta.py:640]().

Sources: [tqsdk/ta.py:181](), [tqsdk/ta.py:350](), [tqsdk/ta.py:382](), [tqsdk/ta.py:640]()

### Volatility Indicators

Volatility indicators help measure the rate of price movement:

- **ATR (Average True Range)**: Measures market volatility by decomposing the entire range of an asset price for that period [tqsdk/ta.py:18]().
- **SAR (Parabolic SAR)**: Used to determine trend direction and potential reversals [tqsdk/ta.py:311]().

Sources: [tqsdk/ta.py:18](), [tqsdk/ta.py:311]()

### Volume Indicators

Volume indicators help analyze the strength of a trend based on volume:

- **OBV (On-Balance Volume)**: Uses volume flow to predict changes in stock price [tqsdk/ta.py:678]().
- **VR (Volume Ratio)**: Compares volume on up days to volume on down days [tqsdk/ta.py:453]().

Sources: [tqsdk/ta.py:453](), [tqsdk/ta.py:678]()

## Using Technical Indicators

To use the technical indicators, you need to:

1. Import the desired indicator from `tqsdk.ta`.
2. Get K-line data using `TqApi.get_kline_serial()`.
3. Pass the K-line data to the indicator function.
4. Access the calculated values from the returned DataFrame.

Here's a basic example using the MACD indicator:

```python
from tqsdk import TqApi, TqAuth
from tqsdk.ta import MACD

api = TqApi(auth=TqAuth("account", "password"))
klines = api.get_kline_serial("CFFEX.IF1908", 24 * 60 * 60)  # Daily K-lines
macd = MACD(klines, 12, 26, 9)  # Calculate MACD with parameters 12, 26, 9

# Access the calculated values
print("DIFF:", macd["diff"].iloc[-1])
print("DEA:", macd["dea"].iloc[-1])
print("MACD Bar:", macd["bar"].iloc[-1])

api.close()
```

Sources: [tqsdk/ta.py:227-267]()

## Option Analysis Indicators

The `tqsdk.ta` module includes specialized option analysis indicators that integrate with `tqsdk.tafunc` option functions for pricing and Greeks calculation.

### Option Indicator Functions

The option indicators demonstrated in `tqsdk/demo/ta_option.py` include:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `BS_VALUE()` | Black-Scholes theoretical price | [tqsdk/demo/ta_option.py:15]() |
| `OPTION_VALUE()` | Intrinsic and time value decomposition | [tqsdk/demo/ta_option.py:21]() |
| `OPTION_IMPV()` | Implied volatility calculation | [tqsdk/demo/ta_option.py:25]() |
| `OPTION_GREEKS()` | Greeks (Delta, Gamma, Theta, Vega, Rho) | [tqsdk/demo/ta_option.py:28]() |

### Option Analysis Integration

```mermaid
graph LR
    subgraph "Input Data Sources"
        underlying_klines["api.get_kline_serial('SHFE.cu2009')"]
        option_klines["api.get_kline_serial(['SHFE.cu2009C44000', 'SHFE.cu2009'])"]
        option_quote["api.get_quote('SHFE.cu2009C44000')"]
    end
    
    subgraph "tafunc Base Functions"
        get_his_volatility["tafunc.get_his_volatility(klines, quote)"]
    end
    
    subgraph "ta Option Functions"
        BS_VALUE["BS_VALUE(klines, quote, r)"]
        OPTION_IMPV["OPTION_IMPV(klines, quote, r)"]
        OPTION_GREEKS["OPTION_GREEKS(klines, quote, r, v)"]
        OPTION_VALUE["OPTION_VALUE(klines, quote)"]
    end
    
    underlying_klines --> get_his_volatility
    option_klines --> BS_VALUE & OPTION_IMPV & OPTION_GREEKS & OPTION_VALUE
    option_quote --> BS_VALUE & OPTION_IMPV & OPTION_GREEKS & OPTION_VALUE
```

Sources: [tqsdk/demo/ta_option.py:9-33](), [tqsdk/tafunc.py:11]()

## Implementation Details

The technical indicators in `tqsdk.ta` are built on top of the base calculation functions in `tqsdk.tafunc`. 

### Implementation Pattern Analysis

The indicator functions follow consistent patterns using `tqsdk.tafunc` base functions:

**MACD Implementation** ([tqsdk/ta.py:227-267]()):
```python
def MACD(df, short, long, m):
    new_df = pd.DataFrame()
    eshort = tqsdk.tafunc.ema(df["close"], short)    # line 262
    elong = tqsdk.tafunc.ema(df["close"], long)      # line 263
    new_df["diff"] = eshort - elong                  # line 264
    new_df["dea"] = tqsdk.tafunc.ema(new_df["diff"], m)  # line 265
    new_df["bar"] = 2 * (new_df["diff"] - new_df["dea"])  # line 266
```

**ATR Implementation** ([tqsdk/ta.py:18-54]()):
- Calculates true range (`tr`) by comparing high-low, high-prev_close, and prev_close-low [tqsdk/ta.py:48-52]().
- Smooths true range using `tqsdk.tafunc.ma(new_df["tr"], n)` at line 53.

**RSI Implementation** ([tqsdk/ta.py:382-412]()):
- Uses `tqsdk.tafunc.sma()` for both gain and loss smoothing at lines 409-410.
- Calculates RSI ratio as `gain_sma / (gain_sma + loss_sma) * 100`.

**BOLL Implementation** ([tqsdk/ta.py:88-126]()):
- Uses `tqsdk.tafunc.ma(df["close"], n)` for middle band at line 121.
- Uses `df["close"].rolling(n).std()` for standard deviation at line 122.
- Calculates upper/lower bands as `mid ± p * std` at lines 124-125.

Sources: [tqsdk/ta.py:18-54](), [tqsdk/ta.py:88-126](), [tqsdk/ta.py:227-267](), [tqsdk/ta.py:382-412]()

## Best Practices for Using Indicators

1. **Combine Multiple Indicators**: No single indicator works perfectly in all market conditions. Consider using a combination of trend, momentum, and volume indicators.
2. **Backtest Your Strategies**: Use TqSdk's backtesting capabilities to validate your indicator-based strategies before trading live.
3. **Customize Parameters**: Experiment with different parameter values for the indicators to find the best fit for your trading style and the specific instruments you're trading.
4. **Monitor Computational Efficiency**: When using many indicators in real-time trading, be mindful of computational efficiency, especially when working with large datasets.
5. **Use Base Functions for Custom Indicators**: If the built-in indicators don't meet your needs, use the base functions in `tqsdk.tafunc` to build custom indicators.

Sources: [tqsdk/ta.py:5-8](), [tqsdk/tafunc.py:7-10](), [requirements.txt:15-16]()

---

# Page: Option Analysis

# Option Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo/option_base.rst](doc/demo/option_base.rst)
- [doc/usage/option_trade.rst](doc/usage/option_trade.rst)
- [requirements.txt](requirements.txt)
- [tqsdk/demo/option_tutorial/o20.py](tqsdk/demo/option_tutorial/o20.py)
- [tqsdk/demo/option_tutorial/o74.py](tqsdk/demo/option_tutorial/o74.py)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)

</details>



This page documents TqSdk's option analysis capabilities, including option pricing models, Greeks calculation, and volatility analysis functions. These functions provide comprehensive tools for quantitative option trading and risk management.

For basic mathematical functions and time series operations, see [Base Functions](#5.1). For general technical indicators, see [Indicators](#5.2).

## Overview

TqSdk's option analysis module provides a complete suite of functions for option valuation and risk analysis built on the Black-Scholes model. The system calculates theoretical option prices, implied volatility, and all major Greeks (Delta, Gamma, Theta, Vega, Rho) using market data and user-specified parameters.

## Option Pricing Model

### Black-Scholes Implementation

The core pricing functionality is implemented through the `get_bs_price()` function in `tafunc.py`, which calculates theoretical option prices using the Black-Scholes model. Higher-level wrappers like `BS_VALUE` in `ta.py` provide a `pandas.DataFrame` interface for K-line sequences.

```mermaid
graph TB
    subgraph "Pricing_Logic_Space"
        S["Underlying Price (S)"]
        K["Strike Price (K)"]
        R["Risk-free Rate (r)"]
        V["Volatility (v)"]
        T["Time to Expiry (t)"]
        OC["Option Class (CALL/PUT)"]
        
        S & K & R & V & T --> D1_CALC["tafunc.get_d1()"]
        D1_CALC --> D2_CALC["d2 = d1 - v * sqrt(t)"]
        
        D1_CALC --> CDF1["scipy.stats.norm.cdf(d1)"]
        D2_CALC --> CDF2["scipy.stats.norm.cdf(d2)"]
        
        CDF1 & CDF2 & OC --> BS_FORMULA["Black-Scholes Formula Implementation"]
        BS_FORMULA --> PRICE["Theoretical Price"]
    end

    subgraph "Code_Entity_Space"
        TA_BS["ta.BS_VALUE()"]
        TAFUNC_BS["tafunc.get_bs_price()"]
        TAFUNC_D1["tafunc.get_d1()"]
        
        TA_BS -- "calls" --> TAFUNC_BS
        TAFUNC_BS -- "calls" --> TAFUNC_D1
    end
```

**Key Parameters:**
- `series`: Underlying asset price series.
- `k`: Strike price.
- `r`: Risk-free interest rate.
- `v`: Volatility (can be scalar or series).
- `t`: Time to expiration (annualized).
- `option_class`: "CALL" or "PUT" designation.

Sources: [tqsdk/tafunc.py:3485-3538](), [tqsdk/tafunc.py:3382-3384](), [tqsdk/tafunc.py:3397-3413](), [tqsdk/ta.py:393-426]()

### Volatility Analysis

The system provides both historical and implied volatility calculations. Historical volatility uses price returns, while implied volatility uses the market price of the option to back-solve the BS model.

```mermaid
graph LR
    subgraph "Volatility_Calculation_Flow"
        KLINE["klines (DataFrame)"]
        QUOTE["quote (Quote Object)"]
        
        KLINE & QUOTE --> HV_FUNC["tafunc.get_his_volatility()"]
        HV_FUNC --> VOL_RET["_get_volatility()"]
        
        MKT_P["Market Option Price"]
        HV_FUNC --> IV_FUNC["tafunc.get_impv()"]
        MKT_P --> IV_FUNC
        
        IV_FUNC -- "Newton-Raphson" --> IV_RESULT["Implied Volatility"]
    end

    subgraph "Entity_Mapping"
        TA_IMPV["ta.OPTION_IMPV()"]
        TAFUNC_IMPV["tafunc.get_impv()"]
        TAFUNC_HV["tafunc.get_his_volatility()"]
        
        TA_IMPV -- "wraps" --> TAFUNC_IMPV
    end
```

**Historical Volatility Calculation:**
- Uses log returns of closing prices [tqsdk/tafunc.py:3442-3469]().
- Adjusts for trading hours when available [tqsdk/tafunc.py:3472-3482]().
- Annualizes based on 250 trading days.

**Implied Volatility Calculation:**
- Iterative solver to find volatility that matches market price.
- Uses Newton-Raphson method with Vega as the derivative [tqsdk/tafunc.py:3830-3894]().

Sources: [tqsdk/tafunc.py:3442-3482](), [tqsdk/tafunc.py:3830-3894](), [tqsdk/ta.py:469-503]()

## Greeks Calculation

The Greeks measure the sensitivity of option prices to various factors. TqSdk provides individual functions in `tafunc` and a combined `OPTION_GREEKS` function in `ta`.

### Risk Sensitivities

| Greek | Function | Sensitivity | Definition |
| :--- | :--- | :--- | :--- |
| **Delta** | `get_delta` | Price | $\partial V / \partial S$ |
| **Gamma** | `get_gamma` | Delta | $\partial^2 V / \partial S^2$ |
| **Theta** | `get_theta` | Time | $\partial V / \partial t$ |
| **Vega** | `get_vega` | Volatility | $\partial V / \partial \sigma$ |
| **Rho** | `get_rho` | Interest Rate | $\partial V / \partial r$ |

All Greeks functions support both scalar and series inputs. For efficiency, they can accept a pre-calculated `d1` parameter [tqsdk/tafunc.py:3541-3598]().

Sources: [tqsdk/tafunc.py:3541-3598](), [tqsdk/tafunc.py:3601-3651](), [tqsdk/tafunc.py:3654-3713](), [tqsdk/tafunc.py:3716-3766](), [tqsdk/tafunc.py:3769-3827](), [tqsdk/ta.py:506-553]()

## Time to Expiration

### Annualized Time Calculation

The `get_t()` function converts K-line datetime data into annualized time to expiration, which is required for option pricing models.

**Key Features:**
- Automatically handles nanosecond or second timestamps [tqsdk/tafunc.py:3357-3373]().
- Uses a 360-day year convention for options [tqsdk/tafunc.py:3376-3379]().
- Accounts for K-line duration in calculations to provide the time at the end of each period [tqsdk/tafunc.py:3416-3439]().

Sources: [tqsdk/tafunc.py:3416-3439](), [tqsdk/tafunc.py:3376-3379](), [tqsdk/tafunc.py:3357-3373]()

## Integration with Market Data

### Data Flow Architecture

The analysis functions are designed to work directly with the output of `TqApi.get_kline_serial` and `TqApi.get_quote`.

```mermaid
graph TB
    subgraph "Market_Data_Source"
        API["TqApi"]
        API -- "get_quote" --> Q["Quote Object"]
        API -- "get_kline_serial" --> K["K-line Series"]
    end

    subgraph "Analysis_Processing"
        K -- "underlying close" --> T_CALC["tafunc.get_t()"]
        Q -- "expire_datetime" --> T_CALC
        
        K -- "close" --> HV["tafunc.get_his_volatility()"]
        
        T_CALC & HV & K --> GREEKS["ta.OPTION_GREEKS()"]
        T_CALC & HV & K --> IMPV["ta.OPTION_IMPV()"]
    end

    subgraph "Results"
        GREEKS --> DF_G["DataFrame (delta, gamma...)"]
        IMPV --> DF_I["DataFrame (impv)"]
    end
```

**Multi-Asset Support:**
The system supports analysis of option chains by accepting multi-symbol K-line data (e.g., `api.get_kline_serial(["OPTION", "UNDERLYING"], ...)`), allowing simultaneous analysis of options and their underlying assets [tqsdk/demo/ta_option.py:19-33]().

Sources: [tqsdk/demo/ta_option.py:1-36](), [doc/usage/option_trade.rst:22-38]()

## Usage Examples

### Basic Option Valuation
Calculating theoretical prices and volatility for a specific copper option.

```python
# Calculate historical volatility
underlying_quote = api.get_quote("SHFE.cu2009")
klines = api.get_kline_serial('SHFE.cu2009', 24 * 60 * 60, 20)
v = tafunc.get_his_volatility(klines, underlying_quote)

# Calculate theoretical price via BS_VALUE wrapper
option_quote = api.get_quote("SHFE.cu2009C44000")
bs_series = BS_VALUE(klines, option_quote, 0.025)
```

### Greeks Analysis
Using implied volatility to calculate risk metrics.

```python
# Multi-asset K-line data for option and underlying
klines2 = api.get_kline_serial(["SHFE.cu2009C44000", "SHFE.cu2009"], 24 * 60 * 60, 20)

# Calculate implied volatility
impv = OPTION_IMPV(klines2, option_quote, 0.025)

# Calculate all Greeks
greeks = OPTION_GREEKS(klines2, option_quote, 0.025, impv['impv'])
print(greeks["delta"], greeks["gamma"])
```

Sources: [tqsdk/demo/ta_option.py:1-36](), [tqsdk/tafunc.py:3416-3894]()

---

# Page: Backtesting and Simulation

# Backtesting and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



The backtesting and simulation framework provides comprehensive testing capabilities for trading strategies, allowing users to evaluate performance against historical data and simulate live trading conditions without real capital risk. This system supports historical backtesting with `TqBacktest`, step-by-step replay with `TqReplay`, and real-time simulation with `TqSim`.

For live trading functionality, see [Account System](#3). For strategy implementation patterns, see [Trading Strategies](#4). For data analysis tools, see [Technical Analysis](#5).

## Architecture Overview

The backtesting and simulation system operates through several interconnected components that handle data management, order matching, and performance tracking. The `TqApi` serves as the central entry point, where the `backtest` parameter accepts either `TqBacktest` or `TqReplay` objects [tqsdk/api.py:101-102]().

**Backtesting and Simulation Architecture**
```mermaid
graph TB
    subgraph "User_Interface"
        Strategy["Strategy_Code"]
        WebUI["TqWebHelper<br/>(Web_Dashboard)"]
    end
    
    subgraph "Backtesting_Core"
        TqBacktest["TqBacktest<br/>(Historical_Testing)"]
        TqReplay["TqReplay<br/>(Step-by-step_Replay)"]
    end
    
    subgraph "Simulation_Engine"
        TqSim["TqSim<br/>(Order_Matching)"]
        BaseSim["BaseSim<br/>(Base_Simulation)"]
    end
    
    subgraph "Data_Management"
        DataDownloader["DataDownloader<br/>(Historical_Data)"]
        DataSeries["DataSeries<br/>(Caching_&_Processing)"]
        BtQuote["BtQuote<br/>(Quote_Generation)"]
    end
    
    Strategy --> TqBacktest
    Strategy --> TqReplay
    Strategy --> TqSim
    
    TqBacktest --> TqSim
    TqReplay --> TqSim
    
    TqSim --> BaseSim
    
    TqBacktest --> DataSeries
    TqBacktest --> BtQuote
    DataDownloader --> DataSeries
    
    WebUI --> TqBacktest
    WebUI --> TqReplay
    WebUI --> TqSim
```

Sources: [tqsdk/api.py:101-102](), [tqsdk/backtest.py:34-68](), [tqsdk/tradeable/sim/tqsim.py:16-47](), [tqsdk/tqwebhelper.py:25-73]()

## TqBacktest - Historical Backtesting

`TqBacktest` is the primary class for running strategies against historical market data. When passed to `TqApi`, the strategy enters backtest mode, where `wait_update` advances time based on historical data availability [tqsdk/backtest.py:34-64]().

**TqBacktest Data Flow**
```mermaid
graph LR
    subgraph "Initialization"
        StartDT["start_dt"]
        EndDT["end_dt"]
        Config["TqBacktest(start_dt, end_dt)"]
    end
    
    subgraph "Data_Pipeline"
        ContTable["continuous_table<br/>(Main_Contract_History)"]
        SerialGen["_gen_serial<br/>(K-line/Tick_Generator)"]
        QuoteGen["BtQuote<br/>(Quote_Generation)"]
    end
    
    subgraph "Time_Management"
        CurrentDT["_current_dt<br/>(Current_Time)"]
        Diffs["_diffs<br/>(Market_Data_Updates)"]
    end
    
    StartDT --> Config
    EndDT --> Config
    Config --> ContTable
    Config --> SerialGen
    
    SerialGen --> QuoteGen
    SerialGen --> CurrentDT
    QuoteGen --> Diffs
    CurrentDT --> Diffs
```

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `TqBacktest` | Main class for historical backtesting | [tqsdk/backtest.py:34-68]() |
| `BtQuote` | Prototype for backtest quote objects | [tqsdk/backtest.py:27-32]() |
| `_run` | Internal task managing the backtest loop | [tqsdk/backtest.py:96-150]() |
| `continuous_table` | Map of historical main/continuous contracts | [tqsdk/backtest.py:104-105]() |

For details, see [TqBacktest](#6.1).

Sources: [tqsdk/backtest.py:27-105](), [tqsdk/api.py:154-159]()

## TqReplay - Data Replay

`TqReplay` provides time-driven replay mode for detailed analysis. It allows users to "replay" a specific trading day or period, which is particularly useful for debugging strategies under realistic time constraints [tqsdk/api.py:101]().

In the `TqWebHelper` system, the action mode is explicitly set to "replay" when an instance of `TqReplay` is detected [tqsdk/tqwebhelper.py:100](). This mode supports stepping through market data to observe strategy behavior at specific timestamps [tqsdk/tqwebhelper.py:59-61]().

For details, see [TqReplay](#6.2).

Sources: [tqsdk/api.py:101-102](), [tqsdk/tqwebhelper.py:59-61](), [tqsdk/tqwebhelper.py:99-100]()

## Simulation Trading

Simulation trading is handled by `TqSim` (for futures) and `TqSimStock` (for stocks), which inherit from `BaseSim` [tqsdk/api.py:75](). These classes provide a local matching engine that simulates exchange behavior without requiring a real broker connection.

**Simulation Order Matching**
```mermaid
graph TB
    subgraph "Entity_Space"
        TqSimClass["tqsdk.tradeable.TqSim"]
        BaseSimClass["tqsdk.tradeable.sim.BaseSim"]
        TqApiClass["tqsdk.api.TqApi"]
    end

    subgraph "Logic_Flow"
        Match["Order_Matching_Logic"]
        QuoteUpdate["Quote_Update_Trigger"]
        Balance["Balance_Calculation"]
    end

    TqApiClass -- "manages" --> TqSimClass
    TqSimClass -- "inherits" --> BaseSimClass
    BaseSimClass -- "executes" --> Match
    QuoteUpdate -- "triggers" --> Match
    Match -- "updates" --> Balance
```

### Matching Rules
- **Price Matching**: Orders are matched against `ask_price1` and `bid_price1` from the market data stream [tqsdk/backtest.py:59-60]().
- **Configurable Rules**: Users can set custom margin rates and commission fees to simulate specific broker environments.
- **Account Types**: `TqSim` for futures and `TqSimStock` for stock simulation [tqsdk/api.py:118-120]().

For details, see [Simulation Trading](#6.3).

Sources: [tqsdk/api.py:75](), [tqsdk/api.py:118-120](), [tqsdk/backtest.py:59-60]()

## Performance Analysis

TqSdk includes tools to evaluate the effectiveness of strategies post-backtest. This includes generating trade logs and calculating key performance metrics.

**Performance Analysis Flow**
```mermaid
graph LR
    subgraph "Data_Sources"
        Orders["Order_History"]
        Trades["Trade_Records"]
        Daily["Daily_Settlement"]
    end

    subgraph "Analysis_Entities"
        TqWebHelper["TqWebHelper<br/>(Visualization)"]
        DataDownloader["DataDownloader<br/>(Export)"]
    end

    Orders --> TqWebHelper
    Trades --> TqWebHelper
    Daily --> TqWebHelper
    TqWebHelper -- "displays" --> Metrics["ROI_/_Drawdown_/_Sharpe"]
```

The `DataDownloader` tool is often used in conjunction with backtesting to export historical data to CSV for external analysis [tqsdk/tools/downloader.py:32-45](). It supports downloading ticks and K-lines for multiple symbols aligned by time [tqsdk/tools/downloader.py:52-54]().

For details, see [Performance Analysis](#6.4).

Sources: [tqsdk/tools/downloader.py:32-54](), [tqsdk/tqwebhelper.py:133-140]()

---

# Page: TqBacktest

# TqBacktest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/backtest.rst](doc/advanced/backtest.rst)
- [doc/conf.py](doc/conf.py)
- [doc/demo/notebooks/factor.ipynb](doc/demo/notebooks/factor.ipynb)
- [doc/usage/jupyter.rst](doc/usage/jupyter.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



TqBacktest is the historical backtesting system in TqSdk that enables strategy validation against past market data. It simulates trading strategies by replaying historical market conditions and executing trades through a built-in simulation engine, providing comprehensive performance analysis without risking real capital.

For real-time strategy simulation, see TqReplay ([6.2]()). For simulated trading accounts, see Simulation Trading ([6.3]()).

## Overview

TqBacktest transforms any TqSdk strategy into a historical testing environment by replacing live market data feeds with historical data streams. When a `TqBacktest` instance is passed to `TqApi`, the system automatically switches from real-time mode to historical simulation mode, maintaining the same API interface for seamless strategy testing [tqsdk/api.py:101-101]().

The system integrates with `TqSim` accounts to provide realistic trading simulation, including order matching, commission calculation, and risk management, while generating detailed performance reports and trade logs [tqsdk/api.py:154-158]().

Sources: [tqsdk/backtest.py:34-66](), [tqsdk/api.py:101-101](), [tqsdk/api.py:154-158]()

## System Architecture

The following diagram illustrates the interaction between the strategy layer, the backtest engine, and the underlying data systems.

**Backtest System Entity Map**
```mermaid
graph TB
    subgraph "Strategy Layer"
        UserStrategy["User Strategy"]
        TqApi["TqApi (tqsdk/api.py)"]
    end
    
    subgraph "Backtesting Engine (tqsdk/backtest.py)"
        TqBacktest["TqBacktest Class"]
        BtQuote["BtQuote Entity"]
        DataGenerator["_gen_serial()"]
    end
    
    subgraph "Market Data System"
        MdHandler["_md_handler()"]
        DataFetcher["Historical Data Fetcher"]
        SerialManager["_serials{} Map"]
        GeneratorManager["_generators{} Map"]
    end
    
    subgraph "Simulation Engine"
        TqSim["TqSim Account (tqsdk/tradeable/sim/tqsim.py)"]
        OrderMatching["Order Matching Logic"]
    end
    
    subgraph "Time Management"
        TimeController["_current_dt (nanoseconds)"]
        DiffSender["_send_diff()"]
        SnapshotSender["_send_snapshot()"]
    end
    
    UserStrategy --> TqApi
    TqApi --> TqBacktest
    TqBacktest --> BtQuote
    TqBacktest --> DataGenerator
    
    DataGenerator --> MdHandler
    MdHandler --> DataFetcher
    DataFetcher --> SerialManager
    SerialManager --> GeneratorManager
    
    TqBacktest --> TqSim
    TqSim --> OrderMatching
    
    TqBacktest --> TimeController
    TimeController --> DiffSender
    DiffSender --> SnapshotSender
    
    TqBacktest --> TqApi
```

Sources: [tqsdk/backtest.py:96-145](), [tqsdk/backtest.py:349-403](), [tqsdk/backtest.py:458-637]()

## Core Components

### TqBacktest Class

The main backtesting controller manages time progression, data distribution, and simulation coordination. It is initialized with a start and end date/time [tqsdk/backtest.py:68-90]().

| Attribute | Purpose |
|-----------|---------|
| `_start_dt` | Backtest start time in nanoseconds [tqsdk/backtest.py:78-81]() |
| `_end_dt` | Backtest end time in nanoseconds [tqsdk/backtest.py:85-88]() | 
| `_current_dt` | Current simulation time [tqsdk/backtest.py:91-91]() |
| `_serials` | Dictionary of subscribed data series [tqsdk/backtest.py:137-137]() |
| `_generators` | Async generators for market data [tqsdk/backtest.py:139-139]() |
| `_quotes` | Quote update management and initial quote tracking [tqsdk/backtest.py:142-142]() |

Sources: [tqsdk/backtest.py:68-95](), [tqsdk/backtest.py:136-144]()

### Data Flow Management

The backtest engine intercepts data requests and satisfies them using historical data generators.

**Data Generation Flow**
```mermaid
graph LR
    subgraph "Data Request Flow"
        SetChart["set_chart request"]
        EnsureSerial["_ensure_serial()"]
        GenSerial["_gen_serial()"]
    end
    
    subgraph "Data Generation Flow"
        MdSendChan["md_send_chan"]
        SerialData["Serial Data Stream"]
        QuoteGeneration["_get_quotes_from_*()"]
    end
    
    subgraph "Time Progression"
        GeneratorDiffs["_generator_diffs()"]
        TimeUpdate["_current_dt update"]
        DiffDistribution["_send_diff()"]
    end
    
    SetChart --> EnsureSerial
    EnsureSerial --> GenSerial
    
    GenSerial --> MdSendChan
    MdSendChan --> SerialData
    SerialData --> QuoteGeneration
    
    QuoteGeneration --> GeneratorDiffs
    GeneratorDiffs --> TimeUpdate
    TimeUpdate --> DiffDistribution
```

Sources: [tqsdk/backtest.py:413-449](), [tqsdk/backtest.py:349-403]()

### Quote Generation System

TqBacktest generates quote updates through different mechanisms depending on data availability:

- **Tick-based quotes**: Generated from tick data with full market depth [tqsdk/backtest.py:43-45]().
- **Kline-based quotes**: Generated from K-line data with synthetic bid/ask spreads (last price ± 1 price tick) [tqsdk/backtest.py:47-50]().
- **Auto-subscription**: If neither ticks nor K-lines (or K-lines > 1min) are subscribed, TqBacktest automatically subscribes to 1-minute data for quote generation [tqsdk/backtest.py:51-51]().

Sources: [tqsdk/backtest.py:42-57](), [tqsdk/backtest.py:690-737]()

## Time Control and Synchronization

### Backtest Time Progression

The backtesting engine uses a `peek_message` mechanism to coordinate with the `TqApi`. It ensures that `wait_update()` advances the simulation by exactly one market data timestamp [tqsdk/backtest.py:61-61]().

**Time Step Logic**
```mermaid
graph TD
    PeekMessage["peek_message received"]
    DiffCheck{"_diffs empty?"}
    GeneratorCheck{"generators available?"}
    MinTime["Find min timestamp across all generators"]
    TimeCompare{"timestamp > _current_dt?"}
    UpdateTime["Update _current_dt = timestamp"]
    ProcessDiff["Process generator diff"]
    SendData["_send_diff() to TqApi"]
    
    PeekMessage --> DiffCheck
    DiffCheck -->|"No (Pending Diffs)"| SendData
    DiffCheck -->|"Yes"| GeneratorCheck
    GeneratorCheck -->|"Yes"| MinTime
    GeneratorCheck -->|"No"| BacktestFinished["Raise BacktestFinished"]
    MinTime --> TimeCompare
    TimeCompare -->|"Yes"| UpdateTime
    TimeCompare -->|"No"| ProcessDiff
    UpdateTime --> ProcessDiff
    ProcessDiff --> SendData
```

Sources: [tqsdk/backtest.py:288-348](), [tqsdk/backtest.py:349-403]()

### Event Ordering Rules

1. **Instruction Processing**: Requests like `ins_query` or `subscribe_quote` are handled before time advances [tqsdk/backtest.py:148-165]().
2. **Timestamp Merging**: Multiple data series (e.g., different symbols or durations) are merged by timestamp [tqsdk/backtest.py:356-365]().
3. **End Condition**: When all data generators are exhausted, the system raises `BacktestFinished` [tqsdk/backtest.py:348-348]().

Sources: [tqsdk/backtest.py:148-180](), [tqsdk/backtest.py:349-403]()

## Integration with TqWebHelper

TqBacktest integrates with the web GUI system to provide visualization of the backtesting process.

| Feature | Implementation |
|-----------|---------|
| Mode Identification | `TqWebHelper` detects `TqBacktest` to set GUI mode to "backtest" [tqsdk/tqwebhelper.py:100-100]() |
| Date Range Display | Start and end dates are passed to the GUI for progress tracking [tqsdk/tqwebhelper.py:56-58]() |
| Chart Data | Backtest-generated K-lines are forwarded to the web interface via `set_chart_data` [tqsdk/tqwebhelper.py:121-132]() |

Sources: [tqsdk/tqwebhelper.py:56-61](), [tqsdk/tqwebhelper.py:99-106]()

## Performance and Memory Management

### Data Garbage Collection

TqBacktest implements a garbage collection system to manage memory during long backtests. It executes a cleanup every 10,000 data packets sent to the downstream API [tqsdk/backtest.py:141-141]().

### Continuous Contract Support

To support backtesting on main contracts (e.g., `KQ.m@SHFE.rb`), TqBacktest downloads a historical mapping table (`continuous_table.json`) to resolve underlying contracts at any given historical timestamp [tqsdk/backtest.py:100-105]().

Sources: [tqsdk/backtest.py:100-105](), [tqsdk/backtest.py:337-340]()

---

# Page: TqReplay

# TqReplay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/replay.png](doc/images/replay.png)
- [doc/usage/replay.rst](doc/usage/replay.rst)
- [doc/usage/web_gui.rst](doc/usage/web_gui.rst)
- [tqsdk/demo/tutorial/replay.py](tqsdk/demo/tutorial/replay.py)
- [tqsdk/demo/tutorial/replay2.py](tqsdk/demo/tutorial/replay2.py)

</details>



This document covers `TqReplay`, a time-driven replay system for analyzing historical market conditions on a single trading day. `TqReplay` provides real-time simulation of past market data, allowing strategies to experience historical market movements as if they were happening live.

For historical backtesting across multiple days or periods, see [TqBacktest](#6.1). For simulated trading account functionality, see [Simulation Trading](#6.3).

## Purpose and Scope

`TqReplay` enables time-driven replay of historical market data for a specific trading day. Unlike `TqBacktest`'s event-driven approach, `TqReplay` streams all historical tick and quote data for subscribed instruments, recreating the exact timing and sequence of market events. This allows for detailed analysis of strategy behavior under realistic market conditions with proper time-based data flow.

Sources: [doc/usage/replay.rst:1-47]()

## System Architecture

`TqReplay` integrates with the core `TqSdk` system to provide time-controlled historical data replay. It acts as a specialized backtest engine passed to the `TqApi` constructor.

```mermaid
graph TB
    subgraph "User Strategy [tqsdk/demo/tutorial/replay2.py]"
        UserCode["User Strategy Code"]
        TqApi_Obj["TqApi Instance"]
    end
    
    subgraph "Replay System [tqsdk/backtest.py]"
        TqReplay_Class["TqReplay Class"]
        ReplayServer["Replay Server Backend"]
        SpeedControl["Speed Control Logic"]
    end
    
    subgraph "Data Flow"
        HistoricalData["Historical Market Data"]
        QuoteStream["Real-time Quote Stream"]
        KlineUpdates["K-line Updates"]
    end
    
    subgraph "Visualization [doc/usage/web_gui.rst]"
        TqWebHelper["TqWebHelper"]
        WebGUI["Web Interface"]
        SpeedControls["Speed Control UI"]
    end
    
    UserCode --> TqApi_Obj
    TqApi_Obj -- "backtest parameter" --> TqReplay_Class
    TqReplay_Class --> ReplayServer
    ReplayServer --> HistoricalData
    HistoricalData --> QuoteStream
    QuoteStream --> KlineUpdates
    KlineUpdates --> TqApi_Obj
    
    TqReplay_Class --> TqWebHelper
    TqWebHelper --> WebGUI
    WebGUI --> SpeedControls
    SpeedControls --> SpeedControl
    SpeedControl --> ReplayServer
```

Sources: [doc/usage/replay.rst:8-22](), [doc/usage/web_gui.rst:34-72](), [tqsdk/demo/tutorial/replay2.py:15-15]()

## Core Differences from TqBacktest

`TqReplay` operates fundamentally differently from `TqBacktest` in its data delivery mechanism:

| Aspect | `TqReplay` | `TqBacktest` |
|--------|----------|------------|
| **Data Drive** | Time-driven | Event-driven |
| **K-line Updates** | Real-time tick-based updates | Frequency-based batch updates |
| **Time Scope** | Single trading day | Multiple days/periods |
| **Data Flow** | Streams all historical ticks | Processes by subscription frequency |
| **Speed Control** | Adjustable replay speed | Fixed processing speed |

In `TqReplay`, K-line updates behave exactly like live trading; the `close` price and other fields update with every tick. In `TqBacktest`, K-lines only update once at the end of the period.

Sources: [doc/usage/replay.rst:10-23]()

## Replay Execution Flow

The following sequence diagram illustrates how `TqReplay` manages the historical data stream compared to the strategy's execution loop.

```mermaid
sequenceDiagram
    participant Strategy as "Strategy [tqsdk/demo/tutorial/replay.py]"
    participant TqApi as "TqApi"
    participant TqReplay as "TqReplay Engine"
    participant Server as "ShinnyTech Replay Server"
    
    Strategy->>TqApi: TqApi(backtest=TqReplay(date(2020,5,26)))
    TqApi->>TqReplay: Initialize Replay Mode
    TqReplay->>Server: Request Data for 2020-05-26
    Server-->>TqReplay: Confirm Data Availability
    
    loop Replay Loop
        Server->>TqReplay: Stream Next Tick/Quote
        TqReplay->>TqApi: Update Data Cache (Diff Protocol)
        Strategy->>TqApi: wait_update()
        TqApi-->>Strategy: return (Data Changed)
        Strategy->>TqApi: is_changing(quote)
        Note over Strategy: Execute Logic based on Quote/Kline
    end
```

Sources: [doc/usage/replay.rst:10-18](), [tqsdk/demo/tutorial/replay.py:13-19]()

## Basic Usage

### Simple Replay Implementation
To enter replay mode, pass a `TqReplay` instance to the `backtest` parameter of `TqApi`.

```python
from datetime import date
from tqsdk import TqApi, TqAuth, TqReplay

# Create TqApi instance with TqReplay for a specific date
api = TqApi(backtest=TqReplay(date(2020, 5, 26)), auth=TqAuth("快期账户", "账户密码"))
quote = api.get_quote("SHFE.cu2009")

while True:
    api.wait_update()
    if api.is_changing(quote):
        print("最新价", quote.datetime, quote.last_price)
```

Sources: [tqsdk/demo/tutorial/replay.py:1-20]()

### Strategy Integration with Position Management
`TqReplay` supports complex tasks like `TargetPosTask` for automated trading simulation during the replay.

```python
from datetime import date
from tqsdk import TqApi, TqAuth, TqReplay, TargetPosTask

# Replay with strategy logic and Web GUI enabled
api = TqApi(backtest=TqReplay(date(2020, 5, 26)), web_gui=True, auth=TqAuth("快期账户", "账户密码"))
klines = api.get_kline_serial("SHFE.cu2009", 5 * 60, data_length=15)
target_pos = TargetPosTask(api, "SHFE.cu2009")

while True:
    api.wait_update()
    if api.is_changing(klines):
        ma = sum(klines.close.iloc[-15:]) / 15
        if klines.close.iloc[-1] > ma:
            target_pos.set_target_volume(5)
        elif klines.close.iloc[-1] < ma:
            target_pos.set_target_volume(0)
```

Sources: [tqsdk/demo/tutorial/replay2.py:1-34]()

## Web GUI and Speed Control

`TqReplay` is best used with `web_gui=True`. In this mode, the user can visually monitor the replay on a chart and adjust the replay speed using on-screen controls.

| Feature | Description |
| :--- | :--- |
| **Speed Control** | Buttons in the Web GUI allow speeding up or slowing down the historical data stream. |
| **Visualization** | Historical K-lines and Ticks are drawn in real-time as the replay progresses. |
| **Single Day** | Currently, replay is limited to a single trading day to manage server load. |

Sources: [doc/usage/replay.rst:33-38](), [doc/usage/web_gui.rst:70-72]()

## Operational Constraints

*   **Single-Day Limitation**: Due to the high server pressure of providing all historical tick data, `TqReplay` currently only supports selecting a single trading day for replay. [doc/usage/replay.rst:20-23]()
*   **Data Availability**: The specified replay date must have historical market data available on the ShinnyTech servers, otherwise the replay server cannot be created. [doc/usage/replay.rst:40-42]()
*   **Contract Listing**: Subscribed contracts must have been listed and not yet delisted on the chosen replay date. [doc/usage/replay.rst:44-45]()

Sources: [doc/usage/replay.rst:20-46]()

---

# Page: Simulation Trading

# Simulation Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/usage/shinny_account.rst](doc/usage/shinny_account.rst)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/basesim.py](tqsdk/tradeable/sim/basesim.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)
- [tqsdk/tradeable/sim/trade_base.py](tqsdk/tradeable/sim/trade_base.py)
- [tqsdk/tradeable/sim/trade_future.py](tqsdk/tradeable/sim/trade_future.py)

</details>



This document covers the TqSim simulation engine and the underlying `SimTradeBase` framework. TqSdk provides a robust local simulation environment that mimics real market conditions, enabling realistic order matching, position tracking, and account management without requiring a live broker connection.

## Overview

Simulation trading in TqSdk is primarily handled by the `TqSim` class. It operates by intercepting trading requests from the `TqApi` and processing them against a local matching engine that uses incoming market data (quotes, ticks, or K-lines) to determine execution.

**Key Components:**
- **`TqSim`**: The user-facing class for local simulation [tqsdk/tradeable/sim/tqsim.py:16-27]().
- **`BaseSim`**: An abstract base class managing the communication channels between the API and the simulation logic [tqsdk/tradeable/sim/basesim.py:24-48]().
- **`SimTradeBase`**: The core synchronous matching engine logic, independent of network IO [tqsdk/tradeable/sim/trade_base.py:15-38]().
- **`SimTrade`**: A specialized implementation of `SimTradeBase` for futures and options [tqsdk/tradeable/sim/trade_future.py:11-14]().

## Architecture and Data Flow

The simulation system sits between the `TqApi` and the Market Data (MD) server. It acts as a gateway that forwards market data while consuming and responding to trade requests locally.

### Entity Relationship Diagram

The following diagram maps the relationship between the simulation classes and their roles in the system.

```mermaid
classDiagram
    class Tradeable {
        <<Interface>>
        _run()
    }
    class BaseSim {
        -account_id: str
        -sim_trade: SimTradeBase
        _handle_req_data(pack)
        _handle_recv_data(pack)
    }
    class TqSim {
        +set_commission(symbol, commission)
        +set_margin(symbol, margin)
    }
    class SimTradeBase {
        <<Abstract>>
        -orders: dict
        -positions: dict
        +insert_order(symbol, pack)
        +match_order(order, quote)
    }
    class SimTrade {
        _on_settle()
        _generate_trade()
    }

    Tradeable <|-- BaseSim
    BaseSim <|-- TqSim
    BaseSim o-- SimTradeBase : contains
    SimTradeBase <|-- SimTrade
```
Sources: [tqsdk/tradeable/sim/basesim.py:24-48](), [tqsdk/tradeable/sim/tqsim.py:16-27](), [tqsdk/tradeable/sim/trade_base.py:15-38](), [tqsdk/tradeable/sim/trade_future.py:11-14]()

### Data Processing Loop

When a user calls `api.insert_order()`, the request is packaged into an "aid" (action ID) and sent via the `api_send_chan`.

1.  **Request Handling**: `BaseSim._handle_req_data` receives the `insert_order` packet [tqsdk/tradeable/sim/basesim.py:99-115]().
2.  **Order Insertion**: It calls `SimTradeBase.insert_order`, which creates a local order object with status `ALIVE` [tqsdk/tradeable/sim/trade_base.py:121-134]().
3.  **Matching**: The engine immediately attempts to match the order using the latest available `quote` [tqsdk/tradeable/sim/trade_base.py:133]().
4.  **Updates**: On every subsequent market data update (`rtn_data`), `BaseSim` triggers `SimTradeBase.update_quotes`, which re-evaluates all `ALIVE` orders [tqsdk/tradeable/sim/trade_base.py:146-160]().

## Order Matching Logic

The matching engine in `SimTradeBase` follows strict rules to ensure simulation accuracy.

### Matching Rules
- **Limit Orders**: An order is filled if the buy price is $\ge$ `ask_price1` or the sell price is $\le$ `bid_price1`. In backtest/simulation, the execution price is the price specified in the order [tqsdk/tradeable/sim/tqsim.py:22-23]().
- **Market Orders**: These use the current counterpart price (`ask_price1` for buys, `bid_price1` for sells). If the contract is at a limit up/down (no counterpart), the order is automatically cancelled [tqsdk/tradeable/sim/tqsim.py:24-25]().
- **Fill Policy**: TqSim does not support partial fills; orders are either fully filled or remain pending/cancelled [tqsdk/tradeable/sim/tqsim.py:26-27]().

```mermaid
graph TD
    subgraph "SimTradeBase.match_order Logic"
        Start["Order Received"] --> IsLimit{"Is Limit Order?"}
        IsLimit -- Yes --> PriceCheck{"Order Price vs Counterpart?"}
        IsLimit -- No --> MarketCheck{"Counterpart Exists?"}
        
        PriceCheck -- "Match" --> Filled["Status: FINISHED<br/>Msg: 全部成交"]
        PriceCheck -- "No Match" --> Alive["Status: ALIVE"]
        
        MarketCheck -- Yes --> Filled
        MarketCheck -- No --> Cancelled["Status: FINISHED<br/>Msg: 市价指令未成交,已撤单"]
    end
```
Sources: [tqsdk/tradeable/sim/trade_base.py:255-278](), [tqsdk/tradeable/sim/tqsim.py:20-27]()

## Account and Position Management

TqSim maintains a complete local state of accounts and positions, updated in real-time as trades occur and market prices fluctuate.

### Account State
The `SimTrade._generate_account` function initializes the simulation account with fields like `balance`, `available`, `margin`, and `float_profit` [tqsdk/tradeable/sim/trade_future.py:16-38]().

### Position State
Positions track `pos_long_his`, `pos_short_today`, `open_cost`, and `position_profit`. The `_on_update_quotes` method recalculates these values whenever a new price is received [tqsdk/tradeable/sim/trade_future.py:40-83]().

### Customization
Users can override default exchange settings for simulation:
- **Commission**: `set_commission(symbol, commission)` allows setting a fixed fee per hand [tqsdk/tradeable/sim/tqsim.py:57-88]().
- **Margin**: `set_margin(symbol, margin)` sets the required margin per hand for futures [tqsdk/tradeable/sim/tqsim.py:90-140]().

Sources: [tqsdk/tradeable/sim/tqsim.py:57-140](), [tqsdk/tradeable/sim/trade_future.py:16-83]()

## Settlement and Reporting

At the end of a trading day (or backtest), the simulation performs a settlement process.

1.  **Order Cancellation**: All `ALIVE` GFD (Good For Day) orders are cancelled [tqsdk/tradeable/sim/trade_future.py:119-125]().
2.  **Position Transfer**: Today's positions are moved to historical positions (`volume_long_today` $\rightarrow$ `volume_long_his`) [tqsdk/tradeable/sim/trade_future.py:148-167]().
3.  **Statistics**: `BaseSim` triggers `_handle_stat_report` which uses `TqReport` to calculate performance metrics like Sharpe Ratio and Max Drawdown [tqsdk/tradeable/sim/basesim.py:151-166]().

```mermaid
sequenceDiagram
    participant API as TqApi
    participant BS as BaseSim
    participant STB as SimTradeBase
    participant MD as MD Server

    MD->>BS: rtn_data (New Quote)
    BS->>STB: update_quotes(symbol, pack)
    STB->>STB: _match_order()
    alt Order Filled
        STB->>STB: _on_order_traded()
        STB->>BS: diff (Trade/Position Update)
        BS->>API: rtn_data (to User)
    end
    Note over BS, STB: Settlement at Trading Day End
    BS->>STB: settle()
    STB->>BS: _tqsdk_stat (Report)
```
Sources: [tqsdk/tradeable/sim/basesim.py:85-98](), [tqsdk/tradeable/sim/trade_base.py:146-160](), [tqsdk/tradeable/sim/trade_future.py:118-167]()

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/backtest.rst](doc/advanced/backtest.rst)
- [doc/demo/notebooks/factor.ipynb](doc/demo/notebooks/factor.ipynb)
- [doc/usage/jupyter.rst](doc/usage/jupyter.rst)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



Performance analysis in TqSdk encompasses the tools and methodologies used to evaluate backtest results, analyze trade execution logs, and calculate key financial metrics. This process is essential for strategy validation, parameter optimization, and risk assessment.

## Performance Metrics and Statistics

TqSdk automatically calculates comprehensive performance statistics during backtesting. These metrics are stored within the simulation account object (typically `TqSim`) and become fully populated once a backtest finishes.

```mermaid
graph TD
    subgraph "Execution Layer"
        TqBacktest["TqBacktest [tqsdk.backtest.TqBacktest]"]
        TqSim["TqSim [tqsdk.tradeable.sim.tqsim.TqSim]"]
    end
    
    subgraph "Data Processing"
        SimTrade["SimTrade [tqsdk.tradeable.sim.trade_future.SimTrade]"]
        TqReport["TqReport [tqsdk.report.TqReport]"]
    end

    subgraph "Output Entities"
        tqsdk_stat["tqsdk_stat (Dict)"]
        trade_log["trade_log (Dict)"]
    end

    TqBacktest -->|Drives Time| TqSim
    TqSim -->|Records Trades| SimTrade
    SimTrade -->|Generates| TqReport
    TqReport -->|Populates| tqsdk_stat
    TqReport -->|Populates| trade_log
```

**Key Performance Metrics:**

| Metric | Code Entity / Field | Description |
| :--- | :--- | :--- |
| **Initial Balance** | `init_balance` | The starting capital defined at `TqSim` initialization [tqsdk/tradeable/sim/tqsim.py:29-47](). |
| **Final Balance** | `balance` | The account equity at the end of the backtest period [tqsdk/tradeable/sim/tqsim.py:51-55](). |
| **Max Drawdown** | `max_drawdown` | The maximum peak-to-trough decline in account equity. |
| **Sharpe Ratio** | `sharpe_ratio` | A measure of risk-adjusted return. |
| **Win Rate** | `winning_rate` | The percentage of profitable trades. |
| **Annual Yield** | `annual_yield` | The annualized rate of return based on the backtest duration. |

Sources: [tqsdk/tradeable/sim/tqsim.py:10-16](), [tqsdk/tradeable/sim/tqsim.py:29-47](), [tqsdk/backtest.py:68-91]()

## Trade Log and Execution Analysis

The `trade_log` provides a granular view of every transaction and daily equity snapshot. This data is critical for understanding the timing of entries and exits and identifying periods of significant drawdown.

### Implementation Pattern for Analysis
The standard pattern for accessing these results involves catching the `BacktestFinished` exception, which signals that the `TqBacktest` engine has reached the `end_dt` [tqsdk/backtest.py:63-63]().

```python
from tqsdk import TqApi, TqAuth, TqSim, TqBacktest, BacktestFinished
from datetime import date

sim = TqSim()
try:
    api = TqApi(sim, backtest=TqBacktest(start_dt=date(2021, 1, 1), end_dt=date(2021, 2, 1)), auth=TqAuth("user", "pass"))
    # ... strategy logic ...
except BacktestFinished:
    # Access performance metrics
    print(sim.tqsdk_stat)
    # Access detailed trade logs
    print(sim.trade_log)
finally:
    api.close()
```

Sources: [tqsdk/backtest.py:63-91](), [tqsdk/tradeable/sim/tqsim.py:186-205]()

## Algorithmic Performance: TWAP/VWAP
For high-frequency or institutional-grade execution, TqSdk provides tools to analyze the performance of execution algorithms like TWAP (Time Weighted Average Price) and VWAP (Volume Weighted Average Price).

The `TargetPosScheduler` records all trades executed by the algorithm into a `trades_df` [tqsdk/algorithm/time_table_generater.py:90-95](). This allows users to calculate "Slippage" or "Implementation Shortfall" by comparing the average trade price against market benchmarks.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ExecutionPlan["Execution Plan"]
        TradeExecution["Trade Execution"]
        PerformanceResult["Performance Result"]
    end

    subgraph "Code Entity Space"
        twap_table["twap_table() [tqsdk.algorithm.time_table_generater.twap_table]"]
        TargetPosScheduler["TargetPosScheduler [tqsdk.lib.target_pos_scheduler.TargetPosScheduler]"]
        trades_df["trades_df (DataFrame)"]
    end

    ExecutionPlan -.-> twap_table
    TradeExecution -.-> TargetPosScheduler
    PerformanceResult -.-> trades_df

    twap_table -->|Generates TimeTable| TargetPosScheduler
    TargetPosScheduler -->|Records Trades| trades_df
```

Sources: [tqsdk/algorithm/time_table_generater.py:21-59](), [tqsdk/algorithm/time_table_generater.py:145-188]()

## Data Analysis with DataDownloader
For users performing external performance analysis (e.g., in R or specialized MATLAB toolboxes), the `DataDownloader` utility allows exporting historical market data to CSV format [tqsdk/tools/downloader.py:32-45]().

**Key Features:**
* **Alignment:** Automatically aligns multiple contracts to the same time axis [tqsdk/tools/downloader.py:52-53]().
* **Precision:** Supports Tick-level and any Kline duration [tqsdk/tools/downloader.py:54-55]().
* **Adjustments:** Supports "Forward" (F) and "Backward" (B) price adjustments for stocks and funds [tqsdk/tools/downloader.py:72-73]().

Sources: [tqsdk/tools/downloader.py:32-103](), [tqsdk/data_series.py:21-43]()

## Advanced Analysis in Jupyter Notebooks
TqSdk is compatible with Jupyter Notebooks for interactive data exploration and visualization [doc/usage/jupyter.rst:7-14](). By utilizing `get_kline_data_series`, researchers can pull large datasets into `pandas.DataFrame` objects for statistical modeling [doc/demo/notebooks/factor.ipynb:82-90]().

**Analysis Workflow in Jupyter:**
1. **Data Retrieval:** Use `api.get_kline_data_series` to fetch historical bars [tqsdk/data_series.py:45-61]().
2. **Feature Engineering:** Calculate custom factors or indicators using `numpy` and `pandas`.
3. **Visualization:** Use libraries like `plotly` or `matplotlib` to plot equity curves and factor correlations [doc/demo/notebooks/factor.ipynb:30-42]().

Sources: [doc/usage/jupyter.rst:7-14](), [tqsdk/data_series.py:21-43](), [doc/demo/notebooks/factor.ipynb:82-90]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/demo/tutorial/replay.py](tqsdk/demo/tutorial/replay.py)
- [tqsdk/demo/tutorial/replay2.py](tqsdk/demo/tutorial/replay2.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



TqSdk provides web-based GUI components for visualization and interactive monitoring of trading strategies. The user interface system consists of the `TqWebHelper` class that manages a local web server and dashboard, along with charting capabilities for drawing indicators and custom elements on financial charts.

The web GUI operates as a separate layer that receives data from the core `TqApi` through internal channels and presents it via HTTP/WebSocket connections to a browser-based interface.

## TqWebHelper Architecture

The `TqWebHelper` class [tqsdk/tqwebhelper.py:25-25]() serves as the central component for web-based interfaces. It is initialized within `TqApi` when the `web_gui` parameter is enabled [tqsdk/api.py:102-102]().

**Core Component Integration**

```mermaid
graph TD
    subgraph "Code Entity Space"
        TqApi["class TqApi"]
        TqWebHelper["class TqWebHelper"]
        TqChan_Send["api_send_chan (TqChan)"]
        TqChan_Recv["api_recv_chan (TqChan)"]
    end

    subgraph "Natural Language Space"
        UserCode["Strategy Code"]
        Browser["Web Browser"]
    end

    UserCode -- "web_gui=True" --> TqApi
    TqApi -- "instantiates" --> TqWebHelper
    TqWebHelper -- "listens on" --> TqChan_Send
    TqWebHelper -- "sends to" --> TqChan_Recv
    TqWebHelper -- "serves" --> Browser
    
    TqWebHelper -- "manages" --> DataHandler["_data_handler()"]
    DataHandler -- "updates" --> InternalData["self._data dict"]
```

Sources: [tqsdk/tqwebhelper.py:25-115](), [tqsdk/api.py:102-102](), [tqsdk/api.py:77-77]()

## Web Server Implementation

The `TqWebHelper` class implements a web server using `aiohttp` [tqsdk/tqwebhelper.py:14-14](). It parses the `web_gui` argument to determine the host and port [tqsdk/tqwebhelper.py:30-32]().

**HTTP Server Components**

```mermaid
graph TD
    subgraph "Server Logic (tqsdk/tqwebhelper.py)"
        LinkServer["link_httpserver()"]
        ConnHandler["connection_handler()"]
        IndexHandler["httpserver_index_handler()"]
    end

    subgraph "Network Entities"
        Socket["socket.socket"]
        WS["WebSocketResponse"]
    end

    LinkServer -- "binds" --> Socket
    LinkServer -- "routes /ws" --> ConnHandler
    LinkServer -- "routes /" --> IndexHandler
    ConnHandler -- "upgrades to" --> WS
```

The server configuration is determined by `TqWebHelper.parse_url` [tqsdk/tqwebhelper.py:30-30]() and can be overridden by environment arguments via `TqWebHelper.parser_env_arguments()` [tqsdk/tqwebhelper.py:33-33]().

Sources: [tqsdk/tqwebhelper.py:292-374](), [tqsdk/tqwebhelper.py:30-33]()

## Enabling the Web GUI

The Web GUI is enabled by passing a boolean or a URL string to the `web_gui` parameter of the `TqApi` constructor [tqsdk/api.py:102-102]().

```python
from tqsdk import TqApi, TqAuth

# Enable on default port
api = TqApi(web_gui=True, auth=TqAuth("user", "pass"))

# Enable on specific address
api = TqApi(web_gui="http://127.0.0.1:8080", auth=TqAuth("user", "pass"))
```

When enabled, `TqWebHelper` is instantiated [tqsdk/api.py:77-77]() and its `_run` coroutine is scheduled as a task to manage data flow [tqsdk/tqwebhelper.py:74-74]().

Sources: [tqsdk/api.py:102-102](), [tqsdk/tqwebhelper.py:74-74]()

## Mode-Specific Functionality

`TqWebHelper` detects the execution mode (run, backtest, or replay) and adjusts the interface accordingly. This is handled during initialization by checking the `backtest` parameter of the API [tqsdk/tqwebhelper.py:100-100]().

| Mode | Trigger | Behavior |
| :--- | :--- | :--- |
| **Run** | Default | Monitors live accounts and real-time quotes. |
| **Backtest** | `TqBacktest` instance | Displays historical data progress and performance metrics. |
| **Replay** | `TqReplay` instance | Provides playback controls for historical market data. |

For details on backtesting and replay interfaces, see [Backtesting and Simulation](#6).

Sources: [tqsdk/tqwebhelper.py:53-61](), [tqsdk/tqwebhelper.py:100-100]()

## Child Pages

This section provides an overview of specific UI capabilities. For deep technical details, refer to the following sub-pages:

### [Web GUI](#7.1)
Covers the internal workings of the `TqWebHelper` system, including the `_data_handler` [tqsdk/tqwebhelper.py:168-168]() which merges diffs into the web data snapshot, and how the `aiohttp` server manages multiple client connections via `_conn_diff_chans` [tqsdk/tqwebhelper.py:114-114]().

### [Charting Capabilities](#7.2)
Explains the visualization system that processes `set_chart_data` [tqsdk/tqwebhelper.py:121-121]() and `set_report_data` [tqsdk/tqwebhelper.py:133-133]() packets. It details how strategy-generated indicators and drawings are transmitted to the frontend for rendering on K-line charts.

Sources: [tqsdk/tqwebhelper.py:121-141](), [tqsdk/tqwebhelper.py:168-209]()

---

# Page: Web GUI

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/images/replay.png](doc/images/replay.png)
- [doc/usage/replay.rst](doc/usage/replay.rst)
- [doc/usage/web_gui.rst](doc/usage/web_gui.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



The Web GUI system provides a browser-based interface for monitoring trading strategies, visualizing market data, and managing strategy execution in real-time. This system enables users to access comprehensive charts, trading information, and backtest reports through a web browser without requiring additional desktop applications.

For information about backtesting functionality that integrates with the web GUI, see [TqBacktest](#6.1). For replay analysis features, see [TqReplay](#6.2).

## Architecture Overview

The Web GUI system is built around the `TqWebHelper` class, which acts as a bridge between the TqSdk core API and a browser-based interface. The system uses an embedded HTTP server with WebSocket communication to provide real-time data updates to the web interface.

**Web GUI System Architecture**

```mermaid
graph TB
    subgraph "Strategy Process"
        TqApi["TqApi<br/>Strategy Core"]
        TqWebHelper["TqWebHelper<br/>Web Interface Manager"]
        DataProcessor["Data Processing<br/>Chart & Trade Data"]
    end
    
    subgraph "Web Server"
        HttpServer["HTTP Server<br/>aiohttp.web.Application"]
        StaticFiles["Static Files<br/>web/ directory"]
        WebSocketHandler["WebSocket Handler<br/>connection_handler()"]
    end
    
    subgraph "Browser Interface"
        WebApp["Web Application<br/>Vue.js Frontend"]
        Charts["Charts & Visualizations<br/>Market Data Display"]
        Controls["Strategy Controls<br/>Speed, Mode Settings"]
    end
    
    subgraph "Data Sources"
        MarketData["Market Data<br/>Quotes, Klines, Ticks"]
        TradingData["Trading Data<br/>Orders, Positions, Account"]
        BacktestData["Backtest Data<br/>Performance Metrics"]
    end
    
    TqApi --> TqWebHelper
    TqWebHelper --> HttpServer
    TqWebHelper --> DataProcessor
    HttpServer --> StaticFiles
    HttpServer --> WebSocketHandler
    WebSocketHandler --> WebApp
    WebApp --> Charts
    WebApp --> Controls
    
    MarketData --> DataProcessor
    TradingData --> DataProcessor
    BacktestData --> DataProcessor
    
    DataProcessor --> WebSocketHandler
```

Sources: [tqsdk/tqwebhelper.py:25-374](), [tqsdk/api.py:77-77](), [tqsdk/api.py:102-102]()

## Core Components

### TqWebHelper Class

The `TqWebHelper` class serves as the central coordinator for the web GUI functionality. It is initialized within `TqApi` when the `web_gui` parameter is set to `True` or a URL string [tqsdk/api.py:102-102](). It handles environment argument parsing, account configuration, and the lifecycle of the web server.

**TqWebHelper Component Structure**

```mermaid
graph TB
    subgraph "TqWebHelper Initialization"
        EnvParser["parser_env_arguments()<br/>Environment Configuration"]
        ServerConfig["HTTP Server Config<br/>Host, Port, Address"]
        AccountConfig["Account Configuration<br/>Broker, Auth, Mode Setup"]
    end
    
    subgraph "Data Management"
        DataSnapshot["_data<br/>Current State Snapshot"]
        DiffProcessor["_diffs<br/>Change Processing"]
        ConnectionManager["_conn_diff_chans<br/>Client Connection Pool"]
    end
    
    subgraph "Communication Handlers"
        DataHandler["_data_handler()<br/>Process Incoming Data"]
        HttpHandler["link_httpserver()<br/>HTTP Server Management"]
        ConnectionHandler["connection_handler()<br/>WebSocket Management"]
    end
    
    subgraph "Mode Support"
        RunMode["Run Mode<br/>Live Trading"]
        BacktestMode["Backtest Mode<br/>Historical Analysis"] 
        ReplayMode["Replay Mode<br/>Time-driven Simulation"]
    end
    
    EnvParser --> ServerConfig
    EnvParser --> AccountConfig
    AccountConfig --> RunMode
    AccountConfig --> BacktestMode
    AccountConfig --> ReplayMode
    
    DataSnapshot --> DiffProcessor
    DiffProcessor --> ConnectionManager
    ConnectionManager --> ConnectionHandler
    
    DataHandler --> DiffProcessor
    HttpHandler --> ConnectionHandler
```

Sources: [tqsdk/tqwebhelper.py:25-73](), [tqsdk/tqwebhelper.py:346-373]()

### HTTP Server and Static Assets

The system uses `aiohttp` to serve static web files and handle WebSocket connections [tqsdk/tqwebhelper.py:14-14](). The web interface files are located in the `web/` directory relative to the `tqwebhelper.py` file [tqsdk/tqwebhelper.py:87-87]().

| Component | Purpose | Implementation |
|-----------|---------|----------|
| `aiohttp.web.Application` | Main web server instance | [tqsdk/tqwebhelper.py:301-301]() |
| `link_httpserver` | Method to start and manage the server task | [tqsdk/tqwebhelper.py:292-321]() |
| `connection_handler` | WebSocket endpoint handler for browser clients | [tqsdk/tqwebhelper.py:255-290]() |
| `static` | Serving frontend JS/CSS assets | [tqsdk/tqwebhelper.py:308-308]() |

Sources: [tqsdk/tqwebhelper.py:292-321](), [tqsdk/tqwebhelper.py:87-87]()

## Data Flow and Processing

### Real-time Data Pipeline

The web GUI receives data through a pipeline that processes different types of information from the trading system. It monitors `api_send_chan` for outgoing requests and `api_recv_chan` for incoming market/account data [tqsdk/tqwebhelper.py:74-74]().

**Data Processing Pipeline**

```mermaid
graph LR
    subgraph "Data Sources"
        ApiSend["api_send_chan<br/>Outgoing Strategy Data"]
        WebRecv["web_recv_chan<br/>Incoming Market Data"]
    end
    
    subgraph "Data Filters"
        ChartFilter["set_chart_data<br/>Chart Drawing Data"]
        ReportFilter["set_report_data<br/>Backtest Reports"]
        SubscriptionFilter["subscribe_quote<br/>Market Subscriptions"]
        OrderFilter["insert_order<br/>Trading Orders"]
    end
    
    subgraph "Data Processing"
        DiffMerger["_simple_merge_diff()<br/>State Synchronization"]
        SnapshotGen["get_snapshot()<br/>Account State Capture"]
    end
    
    subgraph "Client Distribution"
        ConnChans["_conn_diff_chans<br/>Connected Clients"]
        WebSocket["WebSocket Broadcast<br/>Real-time Updates"]
    end
    
    ApiSend --> ChartFilter
    ApiSend --> ReportFilter
    ApiSend --> SubscriptionFilter
    ApiSend --> OrderFilter
    
    WebRecv --> DiffMerger
    
    ChartFilter --> DiffMerger
    ReportFilter --> DiffMerger
    SubscriptionFilter --> DiffMerger
    OrderFilter --> DiffMerger
    
    DiffMerger --> SnapshotGen
    DiffMerger --> ConnChans
    ConnChans --> WebSocket
```

Sources: [tqsdk/tqwebhelper.py:74-161](), [tqsdk/tqwebhelper.py:168-209](), [tqsdk/tqwebhelper.py:21-21]()

### Chart Data Processing

Chart data processing handles visualization information sent from strategies using drawing functions. The system processes `set_chart_data` messages [tqsdk/tqwebhelper.py:121-121]() and updates the internal `_data` snapshot [tqsdk/tqwebhelper.py:130-130]().

```python
# Chart data processing in _run() method
if pack['aid'] == 'set_chart_data':
    diff_data = {}
    for series_id, series in pack['datas'].items():
        diff_data[series_id] = series
    if diff_data != {}:
        web_diff = {'draw_chart_datas': {}}
        web_diff['draw_chart_datas'][pack['symbol']] = {}
        web_diff['draw_chart_datas'][pack['symbol']][pack['dur_nano']] = diff_data
        _simple_merge_diff(self._data, web_diff)
```

Sources: [tqsdk/tqwebhelper.py:121-132]()

## WebSocket Communication

### Connection Management

The web GUI uses WebSocket connections to provide real-time updates to browser clients. Each connection is managed through a dedicated `TqChan` that receives filtered data updates [tqsdk/tqwebhelper.py:273-273]().

**WebSocket Communication Flow**

```mermaid
sequenceDiagram
    participant Browser as "Browser Client"
    participant WSHandler as "connection_handler()"
    participant ConnChan as "TqChan"
    participant DataProcessor as "Data Processor"
    
    Browser->>WSHandler: WebSocket Connection
    WSHandler->>ConnChan: Create Channel
    WSHandler->>Browser: Send Initial Snapshot
    
    loop Real-time Updates
        DataProcessor->>ConnChan: Send Diff Data
        ConnChan->>WSHandler: Receive Update
        WSHandler->>Browser: Forward JSON Message
    end
    
    Browser->>WSHandler: peek_message Request
    WSHandler->>ConnChan: Get Latest Diff
    ConnChan->>WSHandler: Return Changes
    WSHandler->>Browser: Send Response
```

Sources: [tqsdk/tqwebhelper.py:255-290](), [tqsdk/tqwebhelper.py:213-221]()

### Message Protocol

The WebSocket communication uses a JSON-based protocol. The server sends data using `simplejson.dumps` to handle specialized types like `NaN` [tqsdk/tqwebhelper.py:13-13](), [tqsdk/tqwebhelper.py:267-267]().

| Message Type | Purpose | Implementation |
|-------------|---------|----------------|
| `rtn_data` | Real-time updates | `{"aid": "rtn_data", "data": [diff_list]}` [tqsdk/tqwebhelper.py:267-267]() |
| `peek_message` | Client data request | Sent by browser to trigger update [tqsdk/tqwebhelper.py:275-275]() |
| Initial snapshot | Complete state | Sent immediately upon connection [tqsdk/tqwebhelper.py:265-265]() |

Sources: [tqsdk/tqwebhelper.py:265-275](), [tqsdk/tqwebhelper.py:13-13]()

## Mode Integration

### Environment Configuration

The web GUI system supports different execution modes through environment variable configuration parsed via `parser_env_arguments()` [tqsdk/tqwebhelper.py:33-33]().

**Mode Configuration Matrix**

| Environment Variable | Purpose | Supported Values |
|---------------------|---------|------------------|
| `TQ_ACTION` | Execution mode | `run`, `backtest`, `replay` [tqsdk/tqwebhelper.py:348-348]() |
| `TQ_HTTP_SERVER_ADDRESS` | Server binding | `host:port` format [tqsdk/tqwebhelper.py:371-371]() |
| `TQ_AUTH` | Authentication | `username,password` [tqsdk/tqwebhelper.py:368-368]() |
| `TQ_BROKER_ID` | Broker selection | Broker identifier [tqsdk/tqwebhelper.py:351-351]() |
| `TQ_START_DT` / `TQ_END_DT` | Backtest period | `YYYYMMDD` format [tqsdk/tqwebhelper.py:357-358]() |
| `TQ_REPLAY_DT` | Replay date | `YYYYMMDD` format [tqsdk/tqwebhelper.py:365-365]() |

Sources: [tqsdk/tqwebhelper.py:346-373]()

### Backtest and Replay Integration

The web GUI provides specialized support for backtesting and replay modes. It initializes `TqBacktest` or `TqReplay` based on command-line arguments [tqsdk/tqwebhelper.py:55-61]().

```python
# Mode detection and configuration in TqWebHelper.__init__
if args["_action"] == "backtest":
    self._api._backtest = TqBacktest(start_dt=datetime.strptime(args["_start_dt"], '%Y%m%d'),
                                     end_dt=datetime.strptime(args["_end_dt"], '%Y%m%d'))
elif args["_action"] == "replay":
    self._api._backtest = TqReplay(datetime.strptime(args["_replay_dt"], '%Y%m%d'))
```

Sources: [tqsdk/tqwebhelper.py:55-61](), [tqsdk/tqwebhelper.py:100-100]()

## Web Interface Setup

### Server Initialization

The web server is initialized through the `link_httpserver()` method, which configures routes, static file serving, and WebSocket endpoints [tqsdk/tqwebhelper.py:292-321]().

```python
app = web.Application()
app.router.add_get(path='/url', handler=lambda request: TqWebHelper.httpserver_url_handler(url_response))
app.router.add_get(path='/', handler=self.httpserver_index_handler)
app.router.add_static('/web', self._web_dir, show_index=True)
app.add_routes([web.get('/ws', self.connection_handler)])
```

The server automatically selects an available port if `_http_server_port` is 0 [tqsdk/tqwebhelper.py:32-32]().

Sources: [tqsdk/tqwebhelper.py:301-317](), [tqsdk/tqwebhelper.py:32-32]()

---

# Page: Charting Capabilities

# Charting Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/gui.rst](doc/advanced/gui.rst)
- [doc/dev_general.rst](doc/dev_general.rst)
- [doc/devtools/drawindex.rst](doc/devtools/drawindex.rst)
- [doc/devtools/index.rst](doc/devtools/index.rst)
- [doc/devtools/tq/index.rst](doc/devtools/tq/index.rst)
- [doc/devtools/vscode.rst](doc/devtools/vscode.rst)
- [doc/images/vscode_backtest_report.png](doc/images/vscode_backtest_report.png)
- [doc/images/vscode_backtest_report_detail.png](doc/images/vscode_backtest_report_detail.png)
- [doc/images/web_gui_backtest.png](doc/images/web_gui_backtest.png)
- [doc/images/web_gui_klines.png](doc/images/web_gui_klines.png)
- [tqsdk/demo/tutorial/replay.py](tqsdk/demo/tutorial/replay.py)
- [tqsdk/demo/tutorial/replay2.py](tqsdk/demo/tutorial/replay2.py)

</details>



This document covers TqSdk's charting and visualization capabilities, which allow users to create interactive charts with custom indicators, annotations, and graphical elements through a web-based interface or integrated IDE plugins. The charting system integrates with the `TqApi` to provide real-time visualization of market data, technical indicators, and trading signals.

For information about the underlying web GUI system, see [Web GUI](#7.1). For technical analysis functions that can be visualized, see [Base Functions](#5.1) and [Indicators](#5.2).

## Overview

TqSdk's charting capabilities are built around the `TqApi` class with web GUI functionality enabled. The system allows drawing various graphical elements on charts including indicator lines, text annotations, geometric shapes, and custom K-line data in multiple chart panes.

### System Interaction Diagram
The following diagram illustrates how the `TqApi` entities interact with the visualization layer.

```mermaid
graph TB
    TqApi["TqApi (tqsdk.api.TqApi)"]
    WebGUI["web_gui parameter"]
    BrowserInterface["Browser Interface / VS Code Panel"]
    
    subgraph "Drawing Logic"
        DrawLine["draw_line()"]
        DrawText["draw_text()"]
        DrawBox["draw_box()"]
    end
    
    subgraph "Data Entities"
        KlineData["klines (DataSeries)"]
        IndicatorData["ta.ATR / ta.MA"]
        ChartProperties["Indicator Properties (.color, .width)"]
    end
    
    subgraph "Visualization Layout"
        MainChart["Main Chart (MAIN)"]
        SubCharts["Sub-charts (B2, ATR_atr, etc.)"]
    end
    
    TqApi --> WebGUI
    WebGUI --> BrowserInterface
    TqApi --> DrawLine
    TqApi --> DrawText
    TqApi --> DrawBox
    
    KlineData --> MainChart
    KlineData --> SubCharts
    IndicatorData --> ChartProperties
    ChartProperties --> MainChart
    ChartProperties --> SubCharts
    
    DrawLine --> MainChart
    DrawLine --> SubCharts
    DrawText --> MainChart
    DrawText --> SubCharts
    DrawBox --> MainChart
    DrawBox --> SubCharts
```

Sources: [doc/devtools/drawindex.rst:15-23](), [doc/devtools/drawindex.rst:35-41](), [tqsdk/demo/tutorial/replay2.py:14-17]()

## Enabling Visualization

Charts are displayed through TqSdk's web interface or the "TianQin" panel in VS Code. Visualization is triggered by initializing the `TqApi` with specific parameters or by running within a supported environment.

### Initialization and Access
The web GUI can be configured to run on specific IP addresses and ports, allowing remote monitoring.

```mermaid
graph LR
    TqApiInit["TqApi()"]
    WebGUIParam["web_gui parameter"]
    
    subgraph "Environment Modes"
        WebGUITrue["web_gui=True"]
        TqReplayMode["TqReplay()"]
        VSCodePlugin["VS Code 'TianQin' Plugin"]
    end
    
    subgraph "Output Channels"
        LocalAccess["http://localhost:9878"]
        RemoteAccess["http://IP:PORT"]
        IDEPanel["VS Code Side Panel"]
    end
    
    TqApiInit --> WebGUIParam
    WebGUIParam --> WebGUITrue
    TqApiInit --> TqReplayMode
    
    WebGUITrue --> LocalAccess
    WebGUITrue --> RemoteAccess
    VSCodePlugin --> IDEPanel
```

Sources: [tqsdk/demo/tutorial/replay2.py:14-15](), [doc/devtools/vscode.rst:32-45](), [doc/devtools/drawindex.rst:33-41]()

## Indicator Visualization

Indicators are visualized by attaching data to the `klines` (a pandas-based `DataSeries`) and setting metadata properties using a specific naming convention.

### Property Naming Convention
To draw a line, the user adds a column to the `klines` dataframe. Styling is controlled by adding columns with specific suffixes.

| Property Suffix | Purpose | Example Code |
|-----------------|---------|--------------|
| `(column name)` | Data values to plot | `klines["ATR_atr"] = atr.atr` |
| `.board` | Target chart pane | `klines["ATR_atr.board"] = "ATR_atr"` |
| `.color` | Line/Text color | `klines["ATR_tr.color"] = 0xFF00FF00` |
| `.width` | Line/Border width | `klines["ATR_tr.width"] = 3` |

### Chart Board Management
- **Main Chart**: Default pane, identified as `"MAIN"`.
- **Sub-charts**: Created automatically by assigning a unique string to the `.board` property. Common examples include `"ATR_atr"` or `"B2"`.

Sources: [doc/devtools/drawindex.rst:35-41](), [doc/devtools/drawindex.rst:49-62]()

## Integrated Development Tools

TqSdk provides specialized support for VS Code and the "TianQin Terminal" (天勤终端) to enhance the charting experience.

### VS Code Plugin Features
The VS Code plugin (`天勤量化` or `tqsdk`) provides an integrated environment for strategy development and visualization:
* **Automatic Charting**: Automatically displays K-line charts for contracts referenced in the strategy. [doc/devtools/vscode.rst:8-8]()
* **Strategy Reports**: Visualizes backtest results and performance metrics in a dedicated panel. [doc/devtools/vscode.rst:72-78]()
* **Replay Controls**: Provides a GUI for pausing and adjusting the speed of market replays. [doc/devtools/vscode.rst:90-94]()

### Replay Mode Visualization
When using `TqReplay`, the chart reflects the historical state of the market at the specific replay time, allowing for visual debugging of strategy logic. [tqsdk/demo/tutorial/replay2.py:14-15]()

Sources: [doc/devtools/vscode.rst:3-13](), [doc/devtools/vscode.rst:80-94](), [doc/devtools/drawindex.rst:31-33]()

## Advanced Drawing Functions

While simple indicators are added via `klines` columns, complex annotations use dedicated API methods (typically demonstrated in tutorials t90-t95).

### Core Drawing Methods
| Method | Description | Primary Use Case |
|--------|-------------|------------------|
| `draw_line()` | Draws segments or rays | Trend lines, support/resistance |
| `draw_text()` | Places text at (x, y) | Trade signals, status labels |
| `draw_box()` | Draws rectangles | Price zones, consolidation areas |

### Color and Styling
TqSdk supports integer-based Hex colors (e.g., `0xFF00FF00` for green). The alpha channel is supported in the first byte (e.g., `0x70...` for transparency). [doc/devtools/drawindex.rst:54-56]()

Sources: [doc/devtools/drawindex.rst:68-68](), [doc/devtools/drawindex.rst:53-56](), [doc/devtools/drawindex.rst:35-41]()

## Data Flow for Visual Updates

The visualization system relies on the `wait_update()` loop to synchronize local data changes with the GUI front-end.

```mermaid
graph LR
    Loop["while True"]
    WaitUpdate["api.wait_update()"]
    DataChange["klines['indicator'] = val"]
    DiffProtocol["Diff Protocol Sync"]
    GUI["Web GUI / VS Code View"]

    Loop --> WaitUpdate
    WaitUpdate --> DataChange
    DataChange --> DiffProtocol
    DiffProtocol --> GUI
    GUI --> Loop
```

Sources: [doc/devtools/drawindex.rst:27-28](), [doc/devtools/drawindex.rst:39-41](), [tqsdk/demo/tutorial/replay2.py:21-23]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/context7add_to_cursor.png](doc/images/context7add_to_cursor.png)
- [doc/images/github_add_cursor.png](doc/images/github_add_cursor.png)
- [doc/tqsdk_cursor.rst](doc/tqsdk_cursor.rst)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/risk_manager.py](tqsdk/risk_manager.py)
- [tqsdk/risk_rule.py](tqsdk/risk_rule.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



This page documents TqSdk's advanced capabilities that extend beyond basic trading functionality. These features include professional data management tools, risk control systems, algorithmic trading utilities, and specialized development integrations.

For basic trading operations, see [Core API](#2). For backtesting capabilities, see [Backtesting and Simulation](#6). For user interface basics, see [User Interfaces](#7).

## Data Management Systems

TqSdk provides sophisticated data management capabilities through two primary systems: `DataDownloader` for historical data acquisition and `DataSeries` for efficient local caching.

### DataDownloader Architecture

```mermaid
graph TB
    subgraph "Professional Data Access"
        AuthCheck["TqAuth Feature Check<br/>_has_feature('tq_dl')"]
        DataDownloader["DataDownloader<br/>Historical Data Export"]
        SymbolList["Symbol List<br/>Multi-Contract Support"]
    end
    
    subgraph "Data Processing Pipeline"
        ChartAPI["Chart API<br/>set_chart Requests"]
        DataAlignment["Time Alignment<br/>Multi-Contract Sync"]
        DividendAdj["Dividend Adjustment<br/>Stock/Fund Support"]
        OutputWriter["CSV Writer<br/>StreamWriter Support"]
    end
    
    subgraph "Data Sources"
        TickData["Tick Data<br/>dur_sec = 0"]
        KlineData["Kline Data<br/>Any Duration"]
        DeadIns["Dead Instruments<br/>DEAD_INS Cache"]
    end
    
    AuthCheck --> DataDownloader
    DataDownloader --> ChartAPI
    DataDownloader --> SymbolList
    ChartAPI --> DataAlignment
    DataAlignment --> DividendAdj
    DividendAdj --> OutputWriter
    
    TickData --> DataAlignment
    KlineData --> DataAlignment
    DeadIns --> DataDownloader
```

**DataDownloader Professional Features**

Sources: [tqsdk/tools/downloader.py:32-46](), [tqsdk/tools/downloader.py:104-107]()

The `DataDownloader` class provides professional-grade historical data export capabilities:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Authentication** | Requires professional subscription | `_has_feature("tq_dl")` check |
| **Multi-Contract** | Time-aligned data export | First contract sets timing reference |
| **Dividend Adjustment** | Stock/fund price corrections | Forward/backward adjustment support |
| **Flexible Output** | CSV files or `StreamWriter` | Configurable write modes ("w"/"a") |

For details, see [Data Downloading](#8.1).

### DataSeries Caching System

Sources: [tqsdk/data_series.py:21-43](), [tqsdk/data_series.py:77-102]()

The `DataSeries` class implements efficient local data caching to minimize network overhead:

- **File Format**: Binary storage using `numpy.dtype` structures [tqsdk/data_series.py:126-127]().
- **Range Tracking**: Manages data via `rangeset_id` and `rangeset_dt` to identify missing segments [tqsdk/data_series.py:82-93]().
- **Concurrency**: Uses `FileLock` to coordinate multi-process access to the same cache files [tqsdk/data_series.py:79-80]().
- **Memory Efficiency**: Employs `numpy.memmap` for fast access to large datasets without loading everything into RAM [tqsdk/data_series.py:127-133]().

## Risk Management

TqSdk includes a extensible risk management framework to prevent unauthorized or erroneous trading activity.

### Risk Control Architecture

```mermaid
graph TD
    subgraph "Risk Framework Entities"
        TqApi["TqApi<br/>Main Interface"]
        TqRiskManager["TqRiskManager<br/>Rule Coordinator"]
        TqRiskRule["TqRiskRule<br/>Base Class"]
    end

    subgraph "Concrete Rules"
        OpenCounts["TqRuleOpenCountsLimit<br/>Daily Trade Count"]
        OpenVolumes["TqRuleOpenVolumesLimit<br/>Daily Volume Limit"]
    end

    subgraph "Check Hooks"
        InsertOrder["_could_insert_order()"]
        CancelOrder["_could_cancel_order()"]
        OnSettle["_on_settle()"]
    end

    TqApi -- "add_risk_rule()" --> TqRiskManager
    TqRiskManager -- "contains" --> TqRiskRule
    TqRiskRule <|-- OpenCounts
    TqRiskRule <|-- OpenVolumes

    TqApi -- "Calls before send" --> InsertOrder
    InsertOrder -- "Raises" --> TqRiskRuleError["TqRiskRuleError"]
```

**Risk Management Implementation**

Sources: [tqsdk/risk_rule.py:16-26](), [tqsdk/risk_manager.py:11-16](), [tqsdk/risk_manager.py:36-42]()

- **Rule Enforcement**: The `TqRiskManager` intercepts order requests and iterates through registered `TqRiskRule` instances [tqsdk/risk_manager.py:38-41]().
- **Daily Resets**: The system tracks trading day boundaries and triggers `_on_settle()` to reset daily counters [tqsdk/risk_manager.py:22-26]().
- **Custom Rules**: Developers can inherit from `TqRiskRule` to implement proprietary logic [tqsdk/risk_rule.py:27-32]().

For details, see [Risk Management](#8.2).

## Algorithmic Trading Utilities

TqSdk provides algorithm generation tools for time-weighted (TWAP) and volume-weighted (VWAP) execution.

### Algorithm Table Generation

Sources: [tqsdk/algorithm/time_table_generater.py:21-48](), [tqsdk/algorithm/time_table_generater.py:145-178]()

The algorithm generators produce a `TqTimeTable` (a specialized `pandas.DataFrame`) that defines execution steps:

| Algorithm | Logic | Key Parameters |
|-----------|-------|----------------|
| **TWAP** | Distributes orders randomly over time to achieve a time-weighted average price | `duration`, `min_volume_each_step`, `max_volume_each_step` |
| **VWAP** | Analyzes 10-day historical volume patterns to align execution with market liquidity | `duration`, `symbol`, `target_pos` |

- **Execution**: Generated tables are typically passed to `TargetPosScheduler` for automated execution [tqsdk/algorithm/time_table_generater.py:61-63]().
- **Randomization**: TWAP uses `_gen_random_list` to prevent predictable order patterns [tqsdk/algorithm/time_table_generater.py:118-126]().

## AI and Development Integrations

Modern quantitative development in TqSdk is supported by specialized AI tool integrations, particularly for the Cursor editor.

Sources: [doc/tqsdk_cursor.rst:7-35](), [doc/tqsdk_cursor.rst:78-108]()

- **Cursor Integration**: Guidance on using AI-powered editors to understand `TqApi` and `TqAccount` concepts [doc/tqsdk_cursor.rst:25-27]().
- **Source Context**: Recommends adding the `tqsdk` source code to the editor workspace to allow AI models to "read" the implementation details [doc/tqsdk_cursor.rst:81-101]().
- **Context7**: Integration with MCP (Model Context Protocol) tools to provide authoritative documentation context to LLMs [doc/tqsdk_cursor.rst:177-183]().

## System Utilities

### Logging and Monitoring

Sources: [tqsdk/log.py:10-17](), [tqsdk/log.py:46-59]()

The logging system provides automatic maintenance:
- **File Organization**: Log files are stored in `~/.tqsdk/logs` with timestamps and PIDs [tqsdk/log.py:10-17]().
- **Retention Policy**: Controlled by `TQ_SAVE_LOG_DAYS` (default 30 days) [tqsdk/log.py:50-53]().
- **Disk Safety**: Automatically clears logs if disk space falls below 3GB, ensuring the system remains operational [tqsdk/log.py:56-57]().

### Calendar and Time Management

Sources: [tqsdk/backtest.py:77-94](), [tqsdk/algorithm/time_table_generater.py:14-16]()

Advanced time utilities manage complex trading calendars:
- **Trading Day Logic**: Functions like `_get_trading_day_start_time` and `_get_trading_day_end_time` handle market session boundaries [tqsdk/backtest.py:80-88]().
- **Backtest Clock**: `TqBacktest` manages its own internal `_current_dt` to simulate time progression [tqsdk/backtest.py:91]().

For details, see [Calendar and Utilities](#8.3).

---

# Page: Data Downloading

# Data Downloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/tqsdk.tools.download.rst](doc/reference/tqsdk.tools.download.rst)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/demo/example/aberration.py](tqsdk/demo/example/aberration.py)
- [tqsdk/demo/tutorial/downloader.py](tqsdk/demo/tutorial/downloader.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



This document covers TqSdk's historical data downloading and caching capabilities, implemented through the `DataDownloader` and `DataSeries` classes. These components enable users to download tick-level and K-line historical data with local caching for improved performance.

For real-time market data access, see [Data Access](#2.2). For backtesting functionality that uses historical data, see [TqBacktest](#6.1).

## Core Components

TqSdk provides two primary classes for historical data management:

| Component | Purpose | Output Format | Caching |
|-----------|---------|---------------|---------|
| `DataDownloader` | Batch historical data export | CSV files or `StreamWriter` | No |
| `DataSeries` | Programmatic data access | `pandas.DataFrame` | Yes |

**DataDownloader Architecture**
```mermaid
graph TB
    User["User Code"]
    DD["DataDownloader"]
    API["TqApi"]
    Chart["Chart Subscription"]
    CSV["CSV Output"]
    
    User --> DD
    DD --> API
    API --> Chart
    Chart --> DD
    DD --> CSV
    
    DD --> AdjCalc["Adjustment Calculation"]
    AdjCalc --> CSV
```

**DataSeries Caching System**
```mermaid
graph TB
    User["User Code"]
    DS["DataSeries"]
    Cache["Local Cache<br/>~/.tqsdk/data_series_1"]
    API["TqApi"]
    
    User --> DS
    DS --> Cache
    Cache --> DS
    DS --> API
    API --> DS
    DS --> DF["pandas.DataFrame"]
    DF --> User
    
    Cache --> Files["symbol.dur.start_id.end_id"]
    Cache --> Lock["FileLock"]
```

Sources: [tqsdk/tools/downloader.py:32-45](), [tqsdk/data_series.py:21-43]()

## DataDownloader

The `DataDownloader` class provides professional-grade historical data export functionality with support for multiple instruments and flexible time alignment.

### Key Features

- **Multi-instrument support**: Downloads data for multiple symbols with time alignment based on the first symbol's trading hours [tqsdk/tools/downloader.py:52-52]().
- **Flexible periods**: Supports tick data (`dur_sec=0`) and any K-line period in seconds [tqsdk/tools/downloader.py:54-54]().
- **Output formats**: CSV files or direct `asyncio.StreamWriter` output [tqsdk/tools/downloader.py:66-69]().
- **Stock adjustments**: Front adjustment (`"F"`), back adjustment (`"B"`), or no adjustment (`None`) [tqsdk/tools/downloader.py:73-73]().
- **Progress tracking**: Real-time download progress monitoring via `get_progress()` [tqsdk/tools/downloader.py:141-149]().

### Constructor Parameters

```python
DataDownloader(api, symbol_list, dur_sec, start_dt, end_dt, csv_file_name, write_mode="w", adj_type=None)
```

The downloader validates professional features access and configures timeout based on instrument status (e.g., shorter timeouts for `DEAD_INS` instruments) [tqsdk/tools/downloader.py:105-111]().

### Data Flow Process

**Download Process Flow**
```mermaid
graph TB
    Init["DataDownloader.__init__"]
    Validate["Feature Validation"]
    Convert["Time Conversion"]
    ChartReq["Chart Subscription"]
    DataGen["_download_data Generator"]
    Process["Data Processing"]
    Output["CSV/StreamWriter Output"]
    
    Init --> Validate
    Validate --> Convert
    Convert --> ChartReq
    ChartReq --> DataGen
    DataGen --> Process
    Process --> Output
    
    Process --> AdjCheck{"Stock Adjustment?"}
    AdjCheck -->|Yes| AdjCalc["Dividend Factor Calculation"]
    AdjCheck -->|No| Output
    AdjCalc --> Output
```

The core download loop uses chart subscriptions and a generator `_download_data` to fetch data incrementally from the server [tqsdk/tools/downloader.py:268-334]().

### Stock Adjustment Handling

For stock and fund instruments, the downloader supports price adjustments using dividend factors retrieved via `_get_dividend_factor` [tqsdk/tools/downloader.py:188-216](), [tqsdk/tools/downloader.py:237-255]().

Sources: [tqsdk/tools/downloader.py:32-130](), [tqsdk/tools/downloader.py:268-334]()

## DataSeries

The `DataSeries` class provides cached historical data access with automatic local storage management and efficient retrieval.

### Caching Architecture

**File Storage Structure**
```mermaid
graph TB
    CacheDir["~/.tqsdk/data_series_1/"]
    
    CacheDir --> DataFiles["symbol.dur_nano.start_id.end_id"]
    CacheDir --> TempFiles["symbol.dur_nano.temp"]
    CacheDir --> LockFiles[".symbol.dur_nano.lock"]
    
    DataFiles --> BinaryFormat["Binary Format<br/>numpy.memmap"]
    BinaryFormat --> Columns["id, datetime, ohlcv..."]
    
    LockFiles --> FileLock["FileLock Prevention"]
```

The cache directory is located at `~/.tqsdk/data_series_1` [tqsdk/data_series.py:18](). It uses `FileLock` to prevent multi-process conflicts [tqsdk/data_series.py:80-80]().

### Range Set Management

`DataSeries` uses range sets to track downloaded data segments and calculate the difference between requested time ranges and cached data [tqsdk/data_series.py:82-93]().

**Range Set Operations**
```mermaid
graph LR
    UserRange["User Requested Range"]
    CachedRanges["Cached Ranges"]
    DiffCalc["Difference Calculation"]
    Download["Download Missing Ranges"]
    Merge["Merge Files"]
    
    UserRange --> DiffCalc
    CachedRanges --> DiffCalc
    DiffCalc --> Download
    Download --> Merge
    Merge --> Output["Final DataFrame"]
```

### File Operations

The system uses `numpy.memmap` for efficient binary file access [tqsdk/data_series.py:127-127](). It supports merging adjacent data files into larger contiguous segments via `_merge_rangeset` [tqsdk/data_series.py:246-301]().

### Data Type Structure

`DataSeries` defines specific numpy dtypes for storing historical data, including `id`, `datetime`, and OHLCV columns [tqsdk/data_series.py:125-126]().

Sources: [tqsdk/data_series.py:18-134](), [tqsdk/data_series.py:246-301]()

## Integration with TqSdk

Both components integrate with the core `TqApi` and use its task management and communication channels.

### Chart Subscription Mechanism

**Data Retrieval Integration**
```mermaid
graph TB
    DataComponent["DataDownloader/DataSeries"]
    ChartInfo["Chart Info Request"]
    SendChan["api._send_chan"]
    MdService["Market Data Service"]
    RecvChan["Update Notifications"]
    DataObj["api._data"]
    
    DataComponent --> ChartInfo
    ChartInfo --> SendChan
    SendChan --> MdService
    MdService --> RecvChan
    RecvChan --> DataObj
    DataObj --> DataComponent
    
    ChartInfo --> ChartConfig["chart_id, ins_list<br/>duration, view_width<br/>focus_datetime"]
```

Both components use `set_chart` messages to request historical data slices:
- `DataDownloader`: [tqsdk/tools/downloader.py:270-280]()
- `DataSeries`: [tqsdk/data_series.py:193-201]()

### Professional Feature Integration

`DataDownloader` checks for the `tq_dl` feature in the user's authentication profile [tqsdk/tools/downloader.py:105-106]().

### Backtest Integration

The `TqBacktest` system uses similar internal logic for managing historical data ranges and generator-based data feeding [tqsdk/backtest.py:136-140]().

Sources: [tqsdk/tools/downloader.py:105-106](), [tqsdk/data_series.py:193-201](), [tqsdk/backtest.py:136-140]()

## Usage Patterns

### DataDownloader Usage

```python
from datetime import date, datetime
from tqsdk.tools import DataDownloader

# Download SR901 daily data to CSV
kd = DataDownloader(api, symbol_list="CZCE.SR901", dur_sec=86400,
                    start_dt=date(2018, 1, 1), end_dt=date(2018, 9, 1), 
                    csv_file_name="SR901_daily.csv")
```

### DataSeries Usage

```python
from tqsdk.data_series import DataSeries

# Access cached 1-minute K-lines for SHFE.cu2112
ds = DataSeries(api, "SHFE.cu2112", 60 * 1e9, start_nano, end_nano)
# After ds._task is done, ds.df contains the data
```

### Progress Monitoring

Completion and progress can be tracked via the `is_finished()` and `get_progress()` methods in `DataDownloader` [tqsdk/tools/downloader.py:132-149](), or the `is_ready` property in `DataSeries` [tqsdk/data_series.py:73-75]().

Sources: [tqsdk/tools/downloader.py:75-102](), [tqsdk/data_series.py:45-75]()

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/context7add_to_cursor.png](doc/images/context7add_to_cursor.png)
- [doc/images/github_add_cursor.png](doc/images/github_add_cursor.png)
- [doc/tqsdk_cursor.rst](doc/tqsdk_cursor.rst)
- [tqsdk/risk_manager.py](tqsdk/risk_manager.py)
- [tqsdk/risk_rule.py](tqsdk/risk_rule.py)

</details>



This document covers TqSdk's risk management system, which provides configurable rules to control and limit trading operations. The system allows users to implement various risk controls such as order count limits, volume limits, and rate limiting to prevent excessive or unintended trading activity.

For information about account management and authentication, see [Account System](). For details about order placement and trading functions, see [Trading Functions]().

## System Architecture

The TqSdk risk management system consists of two main components: individual risk rules and a central risk manager that orchestrates them.

### Code Entity Mapping
The following diagram bridges the natural language concepts of risk control to the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Control["Risk Control Strategy"]
        Validation["Order Validation"]
        StateUpdate["State Tracking"]
        DailyReset["Daily Limit Reset"]
    end

    subgraph "Code Entity Space"
        TqRiskManager["TqRiskManager (tqsdk/risk_manager.py)"]
        TqRiskRule["TqRiskRule (tqsdk/risk_rule.py)"]
        
        subgraph "Concrete Rules"
            RuleCount["TqRuleOpenCountsLimit"]
            RuleVol["TqRuleOpenVolumesLimit"]
            RuleRate["TqRuleOrderRateLimit"]
        end

        ValidationMethod["_could_insert_order()"]
        UpdateMethod["_on_insert_order()"]
        SettleMethod["_on_settle()"]
    end

    Control -.-> TqRiskRule
    Validation -.-> ValidationMethod
    StateUpdate -.-> UpdateMethod
    DailyReset -.-> SettleMethod

    TqRiskManager -- "contains list of" --> TqRiskRule
    TqRiskRule <|-- RuleCount
    TqRiskRule <|-- RuleVol
    TqRiskRule <|-- RuleRate
```

**Sources:** [tqsdk/risk_rule.py:16-135](), [tqsdk/risk_manager.py:11-61]()

## Risk Rule Base Class

The `TqRiskRule` class provides the foundation for all risk management rules in TqSdk. Each rule must specify which account it applies to and implement validation logic for trading operations.

```mermaid
graph TB
    subgraph "TqRiskRule Lifecycle"
        Init["__init__<br/>(api, account)"]
        CouldInsert["_could_insert_order<br/>(pack) -> (bool, str)"]
        OnInsert["_on_insert_order<br/>(pack)"]
        CouldCancel["_could_cancel_order<br/>(pack) -> (bool, str)"]
        OnCancel["_on_cancel_order<br/>(pack)"]
        OnSettle["_on_settle<br/>()"]
    end
    
    subgraph "Integration"
        OrderValidation["Order Validation<br/>Before Execution"]
        StateUpdate["State Updates<br/>After Execution"]
        DailyReset["Daily Reset<br/>At Trading Day End"]
    end
    
    Init --> CouldInsert
    Init --> CouldCancel
    CouldInsert --> OrderValidation
    CouldCancel --> OrderValidation
    OnInsert --> StateUpdate
    OnCancel --> StateUpdate
    OnSettle --> DailyReset
```

**Sources:** [tqsdk/risk_rule.py:16-61]()

### Core Methods

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `_could_insert_order(pack)` | Validates if an order can be placed | `(bool, str)` - allowed flag and error message |
| `_on_insert_order(pack)` | Updates internal state after order placement | `None` |
| `_could_cancel_order(pack)` | Validates if an order can be cancelled | `(bool, str)` - allowed flag and error message |
| `_on_cancel_order(pack)` | Updates internal state after order cancellation | `None` |
| `_on_settle()` | Resets rule state at trading day end | `None` |

**Sources:** [tqsdk/risk_rule.py:27-60]()

## Risk Manager Implementation

The `TqRiskManager` class extends Python's `list` to manage multiple risk rules and integrate with TqSdk's trading system. It is responsible for iterating through all rules and raising `TqRiskRuleError` if any rule validation fails.

```mermaid
graph LR
    subgraph "TqRiskManager Operations"
        AddRule["append(rule)<br/>Add Risk Rule"]
        RemoveRule["remove(rule)<br/>Remove Risk Rule"]
        ValidateInsert["_could_insert_order(pack)<br/>Check All Rules"]
        ValidateCancel["_could_cancel_order(pack)<br/>Check All Rules"]
        UpdateState["_on_insert_order(pack)<br/>_on_cancel_order(pack)<br/>Update All Rules"]
        HandleSettle["_on_recv_data(diffs)<br/>Trading Day Management"]
    end
    
    subgraph "Error Handling"
        TqRiskRuleError["TqRiskRuleError<br/>Exception Raised"]
    end
    
    ValidateInsert --> TqRiskRuleError
    ValidateCancel --> TqRiskRuleError
```

**Sources:** [tqsdk/risk_manager.py:11-61]()

The risk manager automatically detects trading day transitions by monitoring datetime state updates via `TqDatetimeState` and calls `_on_settle()` on all registered rules when a new trading day begins [tqsdk/risk_manager.py:18-26]().

## Built-in Risk Rules

### Order Count Limit Rule
`TqRuleOpenCountsLimit` restricts the number of opening orders per symbol within a trading day. It initializes by scanning existing orders in `_api._data` to recover the current count [tqsdk/risk_rule.py:112-116]().

### Volume Limit Rule
`TqRuleOpenVolumesLimit` restricts the total volume of opening orders per symbol within a trading day.

### Accumulated Volume Limit Rule
`TqRuleAccOpenVolumesLimit` restricts the total opening volume across multiple specified symbols (e.g., all options of an underlying) within a trading day.

### Order Rate Limit Rule
`TqRuleOrderRateLimit` restricts the number of order operations (insert and cancel) per second for specific exchanges to prevent exchange-level rate limiting penalties. It uses `time.perf_counter()` (monotonic clock) for precise timing [tqsdk/risk_rule.py:312-489]().

## Trading Day Management

The risk management system integrates with TqSdk's trading calendar to automatically reset rule states.

```mermaid
graph LR
    subgraph "Trading Day Lifecycle"
        DataUpdate["_on_recv_data(diffs)<br/>Process Market Updates"]
        TimeCheck["current_dt > trading_day_end?<br/>Check Trading Day Boundary"]
        CalculateEnd["_get_trading_day_end_time<br/>Calculate New End Time"]
        ResetRules["[r._on_settle() for r in self]<br/>Reset All Rules"]
    end
    
    subgraph "Dependencies"
        TqDatetimeState["TqDatetimeState<br/>Current Time Tracking"]
        TradingCalendar["Trading Calendar Functions<br/>_get_trading_day_*"]
    end
    
    DataUpdate --> TimeCheck
    TimeCheck --> CalculateEnd
    CalculateEnd --> ResetRules
    TqDatetimeState --> TimeCheck
    TradingCalendar --> CalculateEnd
```

**Sources:** [tqsdk/risk_manager.py:18-26](), [tqsdk/datetime.py:6-7]()

## Error Handling

When a risk rule is violated, the system raises a `TqRiskRuleError` with a descriptive message indicating which rule was triggered and the current state [tqsdk/risk_manager.py:41](). This allows applications to handle risk violations gracefully using `try...except` blocks as shown in the `TqRuleOpenCountsLimit` example [tqsdk/risk_rule.py:101-102]().

**Sources:** [tqsdk/risk_manager.py:8](), [tqsdk/risk_manager.py:41](), [tqsdk/risk_manager.py:54]()

---

# Page: Calendar and Utilities

# Calendar and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo/base.rst](doc/demo/base.rst)
- [tqsdk/calendar.py](tqsdk/calendar.py)
- [tqsdk/datetime.py](tqsdk/datetime.py)
- [tqsdk/demo/tutorial/t72.py](tqsdk/demo/tutorial/t72.py)
- [tqsdk/sim/__init__.py](tqsdk/sim/__init__.py)
- [tqsdk/tradeable/mixin.py](tqsdk/tradeable/mixin.py)
- [tqsdk/trading_status.py](tqsdk/trading_status.py)

</details>



This page covers the trading calendar management system, time utilities, and other system utilities in TqSdk. These components provide essential infrastructure for handling trading dates, time zones, and operational utilities used throughout the platform.

## Purpose and Architecture Overview

TqSdk provides a comprehensive calendar and utilities system that manages trading dates, handles time zone conversions, validates trading hours, and provides essential operational utilities. The system integrates with external data sources to maintain accurate holiday calendars and supports both real-time and historical trading operations.

### Calendar and Utilities Architecture

```mermaid
graph TB
    subgraph "External Data Sources"
        HolidayAPI["Chinese Holiday API<br/>files.shinnytech.com"]
        ContTableAPI["Continuous Table API<br/>continuous_table.json"]
    end
    
    subgraph "Calendar System"
        CalendarInit["_init_chinese_rest_days"]
        TradingCalendar["_get_trading_calendar"]
        TqContCalendar["TqContCalendar<br/>Continuous Contract Calendar"]
    end
    
    subgraph "Time Utilities (tqsdk.datetime)"
        CST_TZ["_cst_tz (UTC+8)"]
        TimestampUtils["_timestamp_nano_to_datetime"]
        TradingTimeCheck["_is_in_trading_time"]
        TradeDayCalc["_get_trading_day_from_timestamp"]
    end
    
    subgraph "Trading Status System"
        TqTradingStatus["TqTradingStatus Module"]
        TS_WS["Trading Status WebSocket"]
        StatusNormalize["_normalize_trade_status"]
    end
    
    subgraph "Simulation Utilities (TqSim)"
        SimTrade["SimTrade<br/>Time Management"]
        TradeTimestamp["_get_trade_timestamp"]
        MarginComm["set_margin / set_commission"]
    end
    
    HolidayAPI --> CalendarInit
    ContTableAPI --> TqContCalendar
    CalendarInit --> TradingCalendar
    TradingCalendar --> TqContCalendar
    
    CST_TZ --> TimestampUtils
    TimestampUtils --> TradingTimeCheck
    TradingTimeCheck --> SimTrade
    TradeDayCalc --> SimTrade
    
    TqTradingStatus --> TS_WS
    TS_WS --> StatusNormalize
    
    SimTrade --> TradeTimestamp
    TradeTimestamp --> TqSim
```

Sources: [tqsdk/calendar.py:21-32](), [tqsdk/calendar.py:54-114](), [tqsdk/datetime.py:14-19](), [tqsdk/trading_status.py:16-41](), [tqsdk/sim/__init__.py:62-64]()

## Trading Calendar System

The trading calendar system is implemented through the `TqContCalendar` class and supporting functions, which provide management of trading dates and continuous contract mappings.

### Trading Calendar Components

| Component | Function | Description |
|-----------|----------|-------------|
| `_init_chinese_rest_days` | Holiday data initialization | Downloads Chinese holiday data from `TQ_CHINESE_HOLIDAY_URL` [tqsdk/calendar.py:21-32](). |
| `_get_trading_calendar` | Trading day calculation | Generates a DataFrame where `trading` is `True` for weekdays not in `rest_days_df` [tqsdk/calendar.py:35-51](). |
| `TqContCalendar` | Continuous contract mapping | Maps trading dates to active continuous contracts (e.g., `KQ.m@DCE.a`) [tqsdk/calendar.py:54-65](). |

### Continuous Contract Mapping (`TqContCalendar`)

The `TqContCalendar` class maintains a mapping of "Main Continuous" symbols to their actual underlying contracts for any given trading day.

- **Initialization**: Downloads the history table from `continuous_table.json` [tqsdk/calendar.py:82-84]().
- **Alignment**: Uses `_ensure_cont_on_df` to merge continuous data with the trading calendar using `pd.merge` and `ffill()` to ensure every trading day has a mapped contract [tqsdk/calendar.py:93-105]().
- **Internal Time**: Converts all dates to East Eight District (CST) using `_cst_tz` for consistency [tqsdk/calendar.py:80-89]().

Sources: [tqsdk/calendar.py:21-32](), [tqsdk/calendar.py:35-51](), [tqsdk/calendar.py:69-91](), [tqsdk/calendar.py:93-105]()

## Time and Datetime Utilities

The `tqsdk.datetime` module is the central authority for time handling, enforcing nanosecond precision and CST (China Standard Time) timezone alignment.

### Key Time Functions

| Function | Logic | Citation |
|----------|-------|----------|
| `_cst_tz` | Fixed `timezone(timedelta(hours=8))` | [tqsdk/datetime.py:14]() |
| `_datetime_to_timestamp_nano` | Converts `datetime` to nanosecond `int` | [tqsdk/datetime.py:50-55]() |
| `_get_trading_day_from_timestamp` | Calculates trading day (rolls over at 18:00) | [tqsdk/datetime.py:85-95]() |
| `_is_in_trading_time` | Validates if a timestamp falls within `quote["trading_time"]` | [tqsdk/datetime.py:125-135]() |
| `_get_trade_timestamp` | Estimates current exchange time based on local clock and last quote | [tqsdk/datetime.py:138-143]() |

### Time Data Flow in Simulation

In `TqSim`, time is driven by incoming market data. The `_get_trade_timestamp` method in simulation accounts for the delay between the last quote and the current local time to provide a "mock" exchange timestamp [tqsdk/sim/__init__.py:63-64](), [tqsdk/datetime.py:138-143]().

Sources: [tqsdk/datetime.py:14-143](), [tqsdk/sim/__init__.py:62-64]()

## Trading Status and System Utilities

### Trading Status Management (`TqTradingStatus`)

This module manages the connection to the ShinnyTech trading status service, which provides real-time state information (e.g., `AUCTIONORDERING`, `CONTINOUS`, `NOTRADING`).

- **WebSocket Connection**: Connects to `wss://trading-status.shinnytech.com/status` [tqsdk/trading_status.py:141]().
- **Option Extension**: Automatically extends the trading status of an underlying instrument to its related options [tqsdk/trading_status.py:60-78]().
- **Normalization**: Simplifies various exchange states into a standard set: `AUCTIONORDERING`, `CONTINOUS`, or `NOTRADING` [tqsdk/trading_status.py:80-85]().

### Simulation Account Utilities

`TqSim` provides utilities to override exchange-default values for testing:

- **Margin/Commission**: Users can set custom values via `set_margin` and `set_commission` [tqsdk/sim/__init__.py:74-152]().
- **Immediate Update**: When `set_margin` is called, the system performs a `wait_update` loop until the internal position state reflects the new margin requirement [tqsdk/sim/__init__.py:150-151]().

### Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        C1["tqsdk.calendar.TqContCalendar"]
        C2["tqsdk.datetime._cst_tz"]
        C3["tqsdk.trading_status.TqTradingStatus"]
        C4["tqsdk.sim.TqSim"]
    end
    
    subgraph "System Roles"
        R1["Continuous Contract Mapping"]
        R2["Timezone Standard (UTC+8)"]
        R3["Exchange State Monitoring"]
        R4["Mock Account Management"]
    end
    
    C1 --- R1
    C2 --- R2
    C3 --- R3
    C4 --- R4
```

Sources: [tqsdk/calendar.py:54](), [tqsdk/datetime.py:14](), [tqsdk/trading_status.py:16](), [tqsdk/sim/__init__.py:23](), [tqsdk/trading_status.py:141]()

---

# Page: AI Tools Integration

# AI Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/tq_trading_unit.rst](doc/advanced/tq_trading_unit.rst)
- [doc/ai_editor/index.rst](doc/ai_editor/index.rst)
- [doc/ai_editor/nl_research.rst](doc/ai_editor/nl_research.rst)
- [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md](doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md](doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml](doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md)
- [doc/ai_editor/tqsdk_codex.rst](doc/ai_editor/tqsdk_codex.rst)
- [doc/ai_editor/tqsdk_skills.rst](doc/ai_editor/tqsdk_skills.rst)
- [doc/tqsdk_llm.rst](doc/tqsdk_llm.rst)

</details>



The TqSdk ecosystem provides a suite of AI-assisted development tools designed to accelerate strategy authoring, simplify debugging, and enable natural language investment research. These integrations bridge the gap between natural language requirements and the technical execution within the TqSdk framework.

### AI Integration Landscape

The following diagram illustrates how AI tools interact with the core TqSdk components and external data services.

**TqSdk AI Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Requirements"]
        Assistant["TianQin AI Assistant"]
        Coze["Coze (EDB Skill)"]
        Editors["AI Editors (Cursor/Trae/Codex)"]
    end

    subgraph "Code Entity Space"
        TqApi["TqApi (tqsdk/api.py)"]
        TqAuth["TqAuth (tqsdk/auth.py)"]
        EDB["EDB Data Service (HTTP)"]
        Skills["TqSdk Skills Package"]
    end

    User --> Assistant
    User --> Coze
    User --> Editors

    Assistant -- "Generates" --> TqApi
    Editors -- "References" --> Skills
    Skills -- "Context for" --> TqApi
    Coze -- "Calls" --> EDB
    
    TqApi -- "Auth via" --> TqAuth
```
Sources: [doc/tqsdk_llm.rst:20-25](), [doc/ai_editor/nl_research.rst:6-15](), [doc/ai_editor/tqsdk_skills.rst:10-15]()

---

### 9.1 TianQin AI Assistant
The **TianQin AI Assistant** is a built-in intelligent robot designed to help users navigate the TqSdk documentation and solve programming challenges. It is particularly effective for:
*   **Function Reference**: Explaining specific parameters and behaviors of TqSdk functions [doc/tqsdk_llm.rst:22-22]().
*   **Code Generation**: Providing implementation examples for specific trading strategies [doc/tqsdk_llm.rst:23-23]().
*   **Error Resolution**: Suggesting solutions for TqSdk or general Python exceptions [doc/tqsdk_llm.rst:24-24]().

For details on accessing the assistant and optimization tips, see [TianQin AI Assistant](#9.1).

### 9.2 AI Editor Integration
Modern AI-powered code editors like **Cursor**, **Trae**, and **Codex** can be integrated with the TqSdk codebase to provide context-aware development. 
*   **Codex Integration**: Best used as a "code agent" that operates on the entire repository, allowing it to read `tqsdk-python` source code to explain API behavior rather than relying on generalized knowledge [doc/ai_editor/tqsdk_codex.rst:10-18]().
*   **Workflow**: Recommended workflows involve preparing the full repository context and using specific verification commands (e.g., `python -m pytest`) to ensure generated strategies are valid [doc/ai_editor/tqsdk_codex.rst:192-205]().

For setup guides and recommended prompts, see [AI Editor Integration](#9.2).

### 9.3 TqSdk Skills and Natural Language Research
This section covers advanced distribution of TqSdk capabilities to third-party AI agents and research platforms.
*   **TqSdk Skills Package**: A structured directory (including `SKILL.md` and `references/`) that provides AI agents with the necessary context to distinguish between futures and stock workflows, account types, and the `wait_update()` event loop [doc/ai_editor/tqsdk_skills.rst:38-46](), [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:24-41]().
*   **EDB & Coze Integration**: Users can utilize the **EDB (Economic Data Bank)** skill within the Coze platform to perform natural language investment research, such as calculating spread curves or generating backtest reports via simple text prompts [doc/ai_editor/nl_research.rst:6-15]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Prompts"
        P1["'Get 1min K-lines'"]
        P2["'Login to real account'"]
        P3["'Adjust position to 5'"]
    end

    subgraph "TqSdk Code Entities"
        E1["api.get_kline_serial()"]
        E2["TqAccount()"]
        E3["TargetPosTask()"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3

    E1 -- "Defined in" --> F1["tqsdk/api.py"]
    E2 -- "Defined in" --> F2["tqsdk/tradeable/mixin.py"]
    E3 -- "Defined in" --> F3["tqsdk/lib/target_pos_task.py"]
```
Sources: [doc/ai_editor/skills/tqsdk-trading-and-data/references/market-data.md:15-15](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:18-18](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/order-functions-and-position-tools.md:19-19]()

For details on skill distribution and EDB integration, see [TqSdk Skills and Natural Language Research](#9.3).

---

# Page: TianQin AI Assistant

# TianQin AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tqsdk_llm.rst](doc/tqsdk_llm.rst)

</details>



The TianQin AI Assistant is a specialized Large Language Model (LLM) integration designed to streamline the development lifecycle for quantitative traders using TqSdk. It serves as a technical support layer capable of interpreting natural language queries to provide code generation, API documentation lookup, and automated debugging assistance.

## Overview and Purpose

The assistant addresses the learning curve associated with quantitative trading by bridging the gap between strategy conceptualization and Python implementation. It is specifically trained on the TqSdk codebase, documentation, and common trading patterns.

Key capabilities include:
*   **Feature Discovery**: Answering questions regarding the functional scope of TqSdk.
*   **Code Synthesis**: Generating boilerplate and complex strategy logic based on natural language requirements.
*   **API Reference**: Providing detailed parameter explanations and usage examples for functions within the `tqsdk` package.
*   **Error Resolution**: Interpreting Python tracebacks and TqSdk-specific error messages to suggest logical or syntax fixes.

**Sources:** [doc/tqsdk_llm.rst:1-25]()

## Data Flow and Interaction Model

The TianQin AI Assistant operates as a cloud-based service accessible via the ShinnyTech web interface. The interaction flow involves translating user intent into executable TqSdk code entities.

### From Natural Language to Code Entity Space
The following diagram illustrates how a user's natural language request is processed and mapped to specific components within the TqSdk library.

**Diagram: Intent Mapping to TqSdk Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query: 'How do I track MACD cross?'"]
        ErrorLog["Error Log: 'TqTimeoutError at wait_update'"]
    end

    subgraph "TianQin LLM Engine"
        IntentParser["Intent Parser"]
        ContextRetriever["Context Retriever (Docs/Source)"]
    end

    subgraph "Code Entity Space"
        TqApi_wait_update["tqsdk.api.TqApi.wait_update()"]
        TA_MACD["tqsdk.ta.MACD()"]
        TargetPosTask["tqsdk.lib.TargetPosTask"]
    end

    UserQuery --> IntentParser
    ErrorLog --> IntentParser
    IntentParser --> ContextRetriever
    ContextRetriever --> TqApi_wait_update
    ContextRetriever --> TA_MACD
    ContextRetriever --> TargetPosTask
```
**Sources:** [doc/tqsdk_llm.rst:20-25]()

## Core Use Cases

### 1. Strategy Generation and Prototyping
Users can describe trading logic (e.g., "Open a long position when the 5-minute K-line crosses the upper Bollinger Band") and the assistant generates a structured Python script. This script typically includes the initialization of `TqApi`, data subscription via `get_kline_serial`, and position management using `TargetPosTask`.

### 2. Technical Documentation Retrieval
Instead of manual searches through the `doc/` directory, the assistant provides immediate technical details for:
*   **Function Parameters**: Explaining arguments for complex calls like `TqApi.copy_quotation_snapshot`.
*   **Data Structures**: Describing the fields in `Quote` or `Kline` objects returned by the Diff protocol.

### 3. Debugging and Optimization
When a strategy fails, the assistant analyzes the logic flow. Common debug scenarios include:
*   Identifying missing `wait_update()` calls in event loops.
*   Correcting account authentication issues related to `TqAuth`.
*   Optimizing data polling frequencies to reduce latency.

**Sources:** [doc/tqsdk_llm.rst:8-17]()

## System Integration Architecture

The AI Assistant is positioned as an external intelligence layer that interacts with the TqSdk ecosystem. While the core SDK handles the execution and market data connectivity, the Assistant facilitates the "Development" and "Analysis" phases.

**Diagram: TqSdk AI Integration Flow**
```mermaid
sequenceDiagram
    participant User as "Quant Developer"
    participant LLM as "TianQin AI Assistant"
    participant SDK as "TqSdk (Local Environment)"
    participant Server as "ShinnyTech Data Server"

    User->>LLM: Ask: 'How to use TargetPosTask for CTP?'
    LLM->>LLM: Search TqSdk Source & Docs
    LLM-->>User: Returns Code Snippet with TqAccount & TargetPosTask
    User->>SDK: Execute Script
    SDK->>Server: Auth & Market Data Request
    Server-->>SDK: Diff Protocol Updates
    SDK-->>User: Strategy Execution Results
    User->>LLM: Paste Error Traceback
    LLM-->>User: Suggests fix: 'Add tqsdk.api.TqApi.close() at end'
```
**Sources:** [doc/tqsdk_llm.rst:28-36]()

## Accessing the Assistant

The assistant is hosted as a web-based service integrated with the ShinnyTech ecosystem.

| Access Method | Purpose |
| :--- | :--- |
| **Web Interface** | Primary portal for interactive chat and code generation. |
| **Documentation Links** | Integrated links within the official TqSdk documentation to jump to AI help. |
| **Error Links** | (Planned) Direct links from console error outputs to AI explanations. |

**Sources:** [doc/tqsdk_llm.rst:5-5](), [doc/tqsdk_llm.rst:26-26]()

---

# Page: AI Editor Integration

# AI Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/tq_trading_unit.rst](doc/advanced/tq_trading_unit.rst)
- [doc/ai_editor/index.rst](doc/ai_editor/index.rst)
- [doc/ai_editor/nl_research.rst](doc/ai_editor/nl_research.rst)
- [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md](doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md](doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml](doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md)
- [doc/ai_editor/tqsdk_codex.rst](doc/ai_editor/tqsdk_codex.rst)
- [doc/ai_editor/tqsdk_skills.rst](doc/ai_editor/tqsdk_skills.rst)

</details>



The integration of TqSdk with AI-powered code editors (such as Cursor, Trae, and Codex) allows developers to leverage large language models (LLMs) for strategy generation, API debugging, and automated code reviews. This page details the setup, data flow between natural language and code entities, and recommended workflows for these tools.

## Overview

AI editor integration for TqSdk is built on three pillars:
1.  **Source Code Context**: Providing the AI with access to the `tqsdk-python` repository or specific strategy files.
2.  **TqSdk Skills**: A structured package of markdown references and YAML metadata that defines TqSdk-specific behaviors (e.g., the `wait_update` loop).
3.  **Natural Language Research**: Bridging the gap between high-level investment ideas and executable Python code via tools like Coze and the EDB data service.

## Natural Language to Code Entity Mapping

To effectively use AI editors, it is critical to understand how natural language concepts map to specific classes and functions within the TqSdk codebase.

### Trading and Data Entity Mapping
The following diagram illustrates how user intent in "Natural Language Space" is resolved to specific "Code Entities" within `tqsdk-python`.

**Diagram: Entity Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Get Market Price'"]
        B["'Place an Order'"]
        C["'Adjust Position'"]
        D["'Historical Data'"]
    end

    subgraph "Code Entity Space (tqsdk-python)"
        A -->|Resolves to| E["api.get_quote()"]
        B -->|Resolves to| F["api.insert_order()"]
        C -->|Resolves to| G["TargetPosTask"]
        D -->|Resolves to| H["DataDownloader"]
        
        E -.->|Defined in| I["tqsdk/api.py"]
        F -.->|Defined in| I
        G -.->|Defined in| J["tqsdk/lib/target_pos_task.py"]
        H -.->|Defined in| K["tqsdk/tools/downloader.py"]
    end
```
**Sources:** [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-23](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/market-data.md:1-20](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/order-functions-and-position-tools.md:1-20]()

### Account Type Selection Mapping
AI tools must distinguish between different account types based on the user's environment (simulation vs. live).

**Diagram: Account Logic Mapping**
```mermaid
graph LR
    subgraph "User Intent"
        SIM["'Local Backtest'"]
        KQ["'Quick Sim (Cloud)'"]
        REAL["'Live Broker'"]
    end

    subgraph "TqSdk Account Classes"
        SIM -->|Instantiate| TqSim["TqSim()"]
        KQ -->|Instantiate| TqKq["TqKq()"]
        REAL -->|Instantiate| TqAccount["TqAccount()"]
    end

    subgraph "Data Structures"
        TqSim -->|Returns| FUT["Account / Position"]
        TqKq -->|Returns| FUT
        TqAccount -->|Returns| FUT
        
        TqSimStock["TqSimStock()"] -->|Returns| STK["SecurityAccount / SecurityPosition"]
    end
```
**Sources:** [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:9-35](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:30-47]()

## AI Editor Setup and Workflow

### 1. Repository Integration (Codex/Cursor/Trae)
For editors that act as "Code Agents" (like Codex), providing the full repository context is essential. This allows the AI to read actual implementations in `tqsdk/api.py` rather than hallucinating API signatures.

*   **Step 1**: Clone the repository: `git clone https://github.com/shinnytech/tqsdk-python.git` [doc/ai_editor/tqsdk_codex.rst:71-74]().
*   **Step 2**: Open the root directory in the editor to ensure the AI sees `requirements.txt` and the `tqsdk/` source folder [doc/ai_editor/tqsdk_codex.rst:90-97]().
*   **Step 3**: Install in editable mode: `pip install -e .` [doc/ai_editor/tqsdk_codex.rst:111-111]().

### 2. Utilizing TqSdk Skills
TqSdk provides a specialized "Skills" package (`tqsdk-trading-and-data.zip`) designed for AI consumption. It contains:
*   `SKILL.md`: Core rules for the `wait_update()` loop and update cycles [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-10]().
*   `references/`: Modular markdown files covering market data, account matrices, and error FAQs [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:14-22]().

**Recommended Prompting Pattern:**
> "Using the TqSdk Skill, implement a dual-moving average strategy. Ensure `api.wait_update()` is called in the main loop and use `TargetPosTask` for position management."

### 3. Natural Language Research (Coze/EDB)
For high-level research, TqSdk integrates with the EDB (Economic Database) service via Coze.

| Feature | Entity/Interface | Purpose |
| :--- | :--- | :--- |
| **Data Fetching** | `edb.shinnytech.com/md/kline` | Retrieves historical CSV data for analysis [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:5-16](). |
| **Logic Generation** | Coze Skill | Converts "Compare gold vs silver spreads" into Python code [doc/ai_editor/nl_research.rst:103-109](). |
| **Authentication** | `edb.shinnytech.com/token` | JWT-based access for professional data tiers [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:22-38](). |

**Sources:** [doc/ai_editor/tqsdk_codex.rst:37-48](), [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-49](), [doc/ai_editor/nl_research.rst:1-40]()

## Implementation Best Practices

When working with AI editors, the following technical constraints must be explicitly communicated to the AI to prevent runtime errors:

1.  **Live References**: Objects returned by `get_account`, `get_position`, and `get_quote` are live references. They only update when `api.wait_update()` is invoked [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:21-28]().
2.  **Update Detection**: Use `api.is_changing(obj, "field")` to trigger logic only when specific data points refresh [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:61-67]().
3.  **Account Isolation**: In multi-account setups (using `TqMultiAccount`), the AI must be instructed to pass the `account` parameter to all getter functions [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:56-65]().
4.  **Stock vs. Futures**: AI must distinguish between `Account` (Futures) and `SecurityAccount` (Stock). Stocks do not support the `offset` parameter in orders [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:30-47]().

**Sources:** [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:24-41](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:50-78](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:38-49]()

---

# Page: TqSdk Skills and Natural Language Research

# TqSdk Skills and Natural Language Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ai_editor/nl_research.rst](doc/ai_editor/nl_research.rst)
- [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md](doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md](doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml](doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md)

</details>



This section covers the integration of TqSdk with AI ecosystems through specialized "Skills" packages and the use of natural language for investment research. It details how the TqSdk codebase is exposed to Large Language Models (LLMs) and how the External Database (EDB) service enables natural language data retrieval and strategy generation.

## 1. TqSdk Skills for AI Tools

TqSdk provides a structured "Skill" definition that allows AI agents (such as those in Cursor, Trae, or Coze) to understand the library's specific workflows, particularly the unique `wait_update` event loop and the distinction between futures and stock objects.

### 1.1. Skill Definition and Routing
The Skill is defined by a metadata layer that maps natural language requests to specific technical references within the TqSdk documentation and codebase. This ensures that the AI assistant does not hallucinate APIs and follows the "Live Reference" pattern essential for TqSdk.

**Data Flow: AI Request to TqSdk Reference**
1. **User Input**: "How do I check my position in gold?"
2. **Skill Routing**: The agent identifies keywords like `position` and `gold`.
3. **Reference Selection**: The agent is directed to `references/accounts-and-trading.md` [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:17-17]() and `references/market-data.md` [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:15-15]().
4. **Code Generation**: The agent uses `api.get_position()` and `api.wait_update()` based on the selected references.

### 1.2. Key Constraints for AI Agents
The TqSdk Skill enforces several core rules to ensure generated code is functional:
* **Live References**: Results from `get_*` methods are live objects, not static snapshots; they only refresh during `wait_update()` [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:26-27]().
* **Type Separation**: Futures accounts use `Account/Position` while stock accounts use `SecurityAccount/SecurityPosition` [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:29-30]().
* **Multi-Account Handling**: In `TqMultiAccount` mode, the `account=` parameter must be explicitly passed to all getters [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:33-33]().

**Sources:**
* [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-49]()
* [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml:1-5]()

---

## 2. EDB Data Service Integration with Coze

The External Database (EDB) service is a high-performance data interface that can be integrated into the Coze (扣子) platform as a "Skill." This allows users to perform investment research using natural language.

### 2.1. System Architecture: Natural Language Research
The integration bridges the "Natural Language Space" (user prompts) with the "Code Entity Space" (EDB HTTP Endpoints).

**Natural Language to EDB Entity Mapping**

| Natural Language Concept | Code Entity / Endpoint | Implementation Detail |
| :--- | :--- | :--- |
| "Historical K-line" | `GET /kline` | Returns CSV stream from `edb.shinnytech.com/md` [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:8-8]() |
| "Macro/Fundamental Data" | `POST /index_data` | JSON interface for EDB indicators [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:46-46]() |
| "Auth Token" | `POST /token` | JWT authentication service [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:25-25]() |
| "Search Indicators" | `POST /index_table` | Directory lookup for EDB IDs [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:45-45]() |

### 2.2. Research Workflow
The workflow follows a "Retrieve → Verify → Backtest → Report" cycle:
1. **Retrieve**: The Coze agent calls the EDB Skill to fetch data (e.g., `SHFE.rb2401` daily bars) [doc/ai_editor/nl_research.rst:6-8]().
2. **Verify**: The agent generates Python code (using `pandas` or `matplotlib`) to analyze the data [doc/ai_editor/nl_research.rst:12-14]().
3. **Backtest**: The agent applies strategy logic (e.g., Moving Average Crossover) to the retrieved historical data [doc/ai_editor/nl_research.rst:116-119]().
4. **Report**: The agent outputs a summary, equity curve, and the final Python script [doc/ai_editor/nl_research.rst:69-70]().

**Sources:**
* [doc/ai_editor/nl_research.rst:1-41]()
* [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:1-52]()

---

## 3. Technical Implementation Diagrams

### 3.1. Data Flow: Natural Language to EDB Service
This diagram illustrates how a natural language prompt is translated into technical calls against the EDB infrastructure.

**EDB Natural Language Processing Flow**
```mermaid
graph TD
    User["User Prompt (Natural Language)"] --> CozeAgent["Coze Agent (LLM)"]
    CozeAgent --> SkillSelection["TqSdk EDB Skill"]
    
    subgraph "EDB Service Entities"
        SkillSelection --> TokenSrv["Token Service (POST /token)"]
        SkillSelection --> MDSrv["MD Server (GET /kline)"]
        SkillSelection --> DataSrv["Data Server (POST /index_data)"]
    end
    
    TokenSrv --> JWT["JWT Token"]
    JWT -.->|Authorization: Bearer| MDSrv
    JWT -.->|Authorization: Bearer| DataSrv
    
    MDSrv --> CSV["CSV Data Stream"]
    DataSrv --> JSON["JSON Indicator Data"]
    
    CSV --> PythonRuntime["Agent Python Code (pandas/matplotlib)"]
    JSON --> PythonRuntime
    PythonRuntime --> FinalReport["Research Report & Charts"]
```
**Sources:**
* [doc/ai_editor/nl_research.rst:38-40]()
* [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md:7-50]()

### 3.2. Account and Trading Skill Mapping
This diagram bridges the user's intent to manage accounts with the specific classes and methods in the `tqsdk` package.

**Trading Skill Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Direction["'Buy/Sell'"]
        Position["'Check Holdings'"]
        Account["'Check Balance'"]
    end

    subgraph "TqSdk Code Entities (tqsdk.api)"
        Direction --> insert_order["api.insert_order()"]
        Position --> get_position["api.get_position()"]
        Account --> get_account["api.get_account()"]
    end

    subgraph "Account Contexts (tqsdk.tradeable)"
        get_account --> TqAccount["TqAccount (Real)"]
        get_account --> TqKq["TqKq (Sim)"]
        get_account --> TqSim["TqSim (Local)"]
    end

    subgraph "Return Objects"
        TqAccount --> AccountObj["Account/Position (Futures)"]
        TqKq --> AccountObj
        TqSim --> AccountObj
    end
```
**Sources:**
* [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md:21-26]()
* [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:13-21]()

---

## 4. Distributing Skills to AI Agents

To distribute TqSdk capabilities to other agents, the system utilizes a standardized Skill package format.

### 4.1. Skill Components
A distributed skill consists of:
1. **Metadata (`SKILL.md`)**: Contains the `name`, `description`, and routing logic for the agent [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-4]().
2. **Reference Docs**: Curated Markdown files that provide the agent with context on specific topics like the `wait_update` loop [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:14-14]() or `TargetPosTask` [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:18-18]().
3. **Agent Configuration (`openai.yaml`)**: Defines the interface and default prompts for LLM providers [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml:1-5]().

### 4.2. Distribution via Coze
For the EDB service, distribution is handled via a shared Skill link. Once added, the agent gains the ability to call the EDB API endpoints without the user needing to provide the API documentation manually [doc/ai_editor/nl_research.rst:27-30]().

**Sources:**
* [doc/ai_editor/nl_research.rst:27-34]()
* [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:1-22]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tqsdk.yml](.github/workflows/run-tqsdk.yml)

</details>



The TqSdk project utilizes GitHub Actions to automate the integration and deployment processes. The pipeline is designed to ensure code stability across different environments and handle the automated release of new versions to GitHub.

## Workflow Overview

The primary CI/CD logic is defined in `.github/workflows/run-tqsdk.yml` [.github/workflows/run-tqsdk.yml:1-1](). This workflow is triggered on every `push` to the `master` branch [.github/workflows/run-tqsdk.yml:4-6]().

### Execution Environment
The pipeline currently targets the following environment specifications:
*   **Operating System**: `ubuntu-latest` [.github/workflows/run-tqsdk.yml:19-19]()
*   **Python Version**: `3.6.x` [.github/workflows/run-tqsdk.yml:13-13]()
*   **Architecture**: `x64` [.github/workflows/run-tqsdk.yml:14-14]()
*   **Encoding**: `PYTHONIOENCODING` is explicitly set to `utf-8` to ensure consistent log and data handling [.github/workflows/run-tqsdk.yml:16-17]().

### CI/CD Data Flow and Entity Mapping

The following diagram illustrates how the GitHub Action workflow transforms a commit into a published release by interacting with environment variables and external tools.

**Diagram: Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "GitHub Event Space"
        A["push to master"] --> B{"Check Commit Message"}
    end

    subgraph "Code Entity Space (.github/workflows/run-tqsdk.yml)"
        B -- "matches 'Update Version'" --> C["Extract TAG_NAME"]
        C --> D["mathieudutour/github-tag-action"]
        D --> E["Install ghr (Go GitHub Release)"]
        E --> F["Execute ghr command"]
    end

    subgraph "External Systems"
        F --> G["GitHub Releases"]
        D --> H["Git Tags"]
    end

    style B dash-line
```
Sources: [.github/workflows/run-tqsdk.yml:1-59]()

## Automated Release Process

The pipeline includes logic to automate version tagging and release creation. This is conditionally triggered based on the commit message.

### Version Detection
The workflow checks if the head commit message starts with "Update Version" [.github/workflows/run-tqsdk.yml:28-28](). If it does, it extracts the version string from the message (starting from the 15th character) and stores it in the `TAG_NAME` environment variable [.github/workflows/run-tqsdk.yml:30-30]().

### Tagging and Deployment
1.  **Tag Creation**: Uses `github-tag-action` to create an annotated git tag using the extracted `TAG_NAME` [.github/workflows/run-tqsdk.yml:35-42]().
2.  **Release Tooling**: The workflow downloads and installs `ghr` (a tool for uploading artifacts to GitHub Releases) [.github/workflows/run-tqsdk.yml:44-53]().
3.  **Publishing**: Executes `ghr` to create a formal GitHub release under the `shinny-yangyang` user account [.github/workflows/run-tqsdk.yml:55-58]().

**Diagram: Conditional Release Logic**
```mermaid
flowchart LR
    subgraph "Workflow Conditionals"
        MSG["github.event.head_commit.message"]
        COND{"startsWith('Update Version')"}
    end

    subgraph "Actions"
        TAG["Create Git Tag"]
        GHR["Install ghr_v0.14.0"]
        PUB["ghr -u shinny-yangyang"]
    end

    MSG --> COND
    COND -- "True" --> TAG
    COND -- "True" --> GHR
    GHR --> PUB
```
Sources: [.github/workflows/run-tqsdk.yml:27-58]()

## Local Testing

While the GitHub Actions workflow handles remote deployment, developers are expected to run the test suite locally before pushing to `master`. 

### Running Tests Locally
To mirror the CI environment, ensure your local environment uses Python 3.6+ and the `utf-8` encoding. The test suite is typically executed using standard Python testing frameworks (like `unittest` or `pytest`), targeting the `tests/` directory.

| Component | Local Requirement | CI Equivalent |
| :--- | :--- | :--- |
| **Python** | 3.6.x | `python-version: [3.6.x]` |
| **Encoding** | UTF-8 | `PYTHONIOENCODING: "utf-8"` |
| **Platform** | Linux/macOS/Windows | `runs-on: ubuntu-latest` |

Sources: [.github/workflows/run-tqsdk.yml:13-19]()

---

# Page: Glossary

# Glossary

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
- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [doc/version.rst](doc/version.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the TqSdk codebase. It serves as a reference for onboarding engineers to understand the underlying architecture and domain-specific logic.

## Core System Concepts

### Diff Protocol
The fundamental data synchronization mechanism used by TqSdk. Instead of sending full data snapshots, the server (Market Data or Trading Gateway) sends only the "diffs" (changes) to the client. The client maintains a local memory image of the business data by merging these diffs.

*   **Implementation**: Handled primarily via `_merge_diff` and `_simple_merge_diff` functions.
*   **Data Flow**: Gateway -> `TqConnect` -> `TqApi` -> `_merge_diff` -> Local Data Entity.

Sources: [tqsdk/diff.py:1-100](), [tqsdk/api.py:63-63](), [README.md:65-68]()

### Wait Update (`wait_update`)
The central event loop driver in TqSdk. It is a blocking call that suspends the strategy execution until a new data packet (diff) is received from the server and merged into the local memory.

*   **Key Function**: `TqApi.wait_update(deadline=None)`
*   **Behavior**: Triggers the processing of all pending coroutines and returns `True` when data has changed.

Sources: [tqsdk/api.py:46-46](), [doc/quickstart.rst:85-88]()

### Entity
The base class for all data objects in TqSdk that are automatically synchronized via the Diff protocol. Any class inheriting from `Entity` can be updated dynamically when the underlying data in the API changes.

*   **Base Class**: `tqsdk.entity.Entity`
*   **Subclasses**: `Quote`, `Order`, `Position`, `Account`, `Kline`, `Tick`.

Sources: [tqsdk/entity.py:1-50](), [tqsdk/objs.py:10-13]()

---

## Code Entity Space Mapping

The following diagram bridges the natural language domain concepts to the specific classes and files within the TqSdk codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Data"]
        B["Trading Operations"]
        C["Strategy Control"]
        D["Data Analysis"]
    end

    subgraph "Code Entity Space"
        A --> E["tqsdk.objs.Quote"]
        A --> F["tqsdk.objs.Kline"]
        B --> G["tqsdk.tradeable.TqAccount"]
        B --> H["tqsdk.objs.Order"]
        C --> I["tqsdk.api.TqApi"]
        C --> J["tqsdk.lib.TargetPosTask"]
        D --> K["tqsdk.tafunc"]
        D --> L["tqsdk.data_series.DataSeries"]
    end

    I -- "manages" --> E
    I -- "executes" --> G
    J -- "uses" --> I
```
Sources: [tqsdk/api.py:92-104](), [tqsdk/objs.py:13-225](), [tqsdk/lib/target_pos_task.py:1-50](), [tqsdk/tafunc.py:1-10]()

---

## Domain Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Auth** | Authentication object containing user credentials for ShinnyTech services. | `tqsdk.auth.TqAuth` |
| **Backtest** | Simulation mode using historical data to validate strategy performance. | `tqsdk.backtest.TqBacktest` |
| **K-Line** | Candlestick data (Open, High, Low, Close, Volume) for a specific duration. | `tqsdk.objs.Kline` |
| **Quote** | Real-time market snapshot including best bid/ask and last price. | `tqsdk.objs.Quote` |
| **TargetPos** | A high-level task that automates orders to reach a target position volume. | `tqsdk.lib.TargetPosTask` |
| **TqSim** | Local simulation trading account that performs matching internally. | `tqsdk.tradeable.TqSim` |
| **Web GUI** | A built-in web server providing a visual dashboard for the strategy. | `tqsdk.tqwebhelper.TqWebHelper` |
| **Duration** | The time interval for K-lines, represented in nanoseconds (e.g., 60s = 60,000,000,000). | `tqsdk/api.py` |

Sources: [tqsdk/auth.py:1-20](), [tqsdk/backtest.py:34-68](), [tqsdk/objs.py:224-230](), [tqsdk/lib/target_pos_task.py:1-20](), [tqsdk/tqwebhelper.py:25-30]()

---

## Technical Architecture Components

### Communication Layer
TqSdk uses WebSockets to maintain persistent connections to market and trade gateways.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Server Side"
        MD["Market Data Gateway"]
        TD["Trade Relay Gateway"]
    end

    subgraph "TqSdk Client"
        Conn["TqConnect"]
        Api["TqApi"]
        LocalData["Local Data Image (Entity)"]
    end

    MD -- "Diff Stream (WS)" --> Conn
    TD -- "Diff Stream (WS)" --> Conn
    Conn -- "Raw Packets" --> Api
    Api -- "_merge_diff()" --> LocalData
    Api -- "wait_update()" --> Strategy["User Strategy"]
```
Sources: [tqsdk/connect.py:1-100](), [tqsdk/api.py:63-63](), [README.md:47-52]()

### Tradeable Types
The SDK supports various "Tradeable" backends. These are classes that implement the trading interface for different account types.

*   **Real Accounts**: `TqAccount` (Brokerage), `TqCtp` (Direct CTP), `TqRohon` (Rohon).
*   **Simulation**: `TqSim` (Local), `TqKq` (ShinnyTech Demo Server).
*   **Management**: `TqMultiAccount` (Aggregator), `TqTradingUnit` (Strategy isolation).

Sources: [tqsdk/api.py:75-75](), [tqsdk/api.py:89-89](), [tqsdk/tradeable/__init__.py:1-10]()

### Data Series & Pandas Integration
TqSdk heavily utilizes `pandas` for data representation.
*   **`get_kline_serial`**: Returns a `TqDataFrame` which is a standard pandas DataFrame that updates in real-time.
*   **`tafunc`**: A library of technical analysis functions (MA, EMA, MACD) designed to work directly with these DataFrames.

Sources: [tqsdk/api.py:39-41](), [tqsdk/tafunc.py:7-10](), [tqsdk/objs_not_entity.py:69-70]()

---

## Specialized Abbreviations

*   **aid**: Action ID. A string field in every JSON packet sent between client and server (e.g., `subscribe_quote`, `insert_order`, `peek_message`).
*   **ins_list**: Instrument List. A comma-separated string of symbols (e.g., `"SHFE.rb2305,DCE.m2305"`).
*   **dur_nano**: Duration in nanoseconds. Used to identify K-line timeframes.
*   **snapshot**: A full data state sent at the beginning of a connection before incremental diffs start.

Sources: [tqsdk/api.py:121-143](), [tqsdk/backtest.py:147-150](), [tqsdk/tqwebhelper.py:120-130]()