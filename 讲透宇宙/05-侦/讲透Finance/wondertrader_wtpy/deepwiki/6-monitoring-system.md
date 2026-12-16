<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 6 Monitoring System · fetched 2026-11-12 -->

# Monitoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/monitor/DataMgr.py](wtpy/monitor/DataMgr.py)
- [wtpy/monitor/EventReceiver.py](wtpy/monitor/EventReceiver.py)
- [wtpy/monitor/PushSvr.py](wtpy/monitor/PushSvr.py)
- [wtpy/monitor/WatchDog.py](wtpy/monitor/WatchDog.py)
- [wtpy/monitor/WtBtMon.py](wtpy/monitor/WtBtMon.py)
- [wtpy/monitor/WtLogger.py](wtpy/monitor/WtLogger.py)
- [wtpy/monitor/WtMonSvr.py](wtpy/monitor/WtMonSvr.py)
- [wtpy/monitor/__init__.py](wtpy/monitor/__init__.py)

</details>



The Monitoring System in wtpy provides a comprehensive framework for monitoring, controlling, and visualizing trading strategies in real-time. It offers a web-based interface to track strategy performance, manage strategy execution, view logs and trading data, and control the lifecycle of trading applications.

For information about backtesting capabilities, see [Backtesting](#5). For details on data management, see [Data Management](#7).

## Overview

The wtpy Monitoring System consists of a web server, WebSocket communication layer, event processing system, and process management components. Together these elements provide:

- Real-time monitoring of running strategies
- Visualization of strategy performance metrics
- User management with role-based access control
- Process management with automatic scheduling
- WebSocket-based push notifications
- REST API for strategy management
- Backtesting monitoring and management

### System Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        WebConsole["Web Console"]
        MobileApp["Mobile App"]
    end
    
    subgraph "WtMonSvr"
        FastAPI["FastAPI Server"]
        WsEndpoint["WebSocket Endpoint"]
        PushSvr["PushServer"]
        MonitorApis["Monitor APIs"]
        BtApis["Backtest APIs"]
        CommApis["Common APIs"]
    end
    
    subgraph "Core Components"
        WatchDog["WatchDog"]
        DataMgr["DataMgr"]
        EventReceiver["EventReceiver"]
        WtBtMon["WtBtMon"]
    end
    
    subgraph "Strategy Processes"
        AppInfo1["AppInfo (Strategy 1)"]
        AppInfo2["AppInfo (Strategy 2)"]
    end
    
    WebConsole -->|HTTP/WebSocket| FastAPI
    MobileApp -->|HTTP/WebSocket| FastAPI
    
    FastAPI --> MonitorApis
    FastAPI --> BtApis
    FastAPI --> CommApis
    FastAPI --> WsEndpoint
    
    WsEndpoint --> PushSvr
    
    MonitorApis --> WatchDog
    MonitorApis --> DataMgr
    BtApis --> WtBtMon
    
    WatchDog --> AppInfo1
    WatchDog --> AppInfo2
    
    AppInfo1 --> EventReceiver
    AppInfo2 --> EventReceiver
    
    EventReceiver --> PushSvr
    WatchDog --> PushSvr
```

Sources: [wtpy/monitor/WtMonSvr.py:304-357](). [wtpy/monitor/WatchDog.py:353-410]()

### Data Flow

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant EventRcv as EventReceiver
    participant WatchDog as WatchDog
    participant DataMgr as DataMgr
    participant PushSvr as PushServer
    participant Client as Web Client

    Strategy->>EventRcv: Send order/trade events
    Strategy->>EventRcv: Send log messages
    EventRcv->>WatchDog: Forward events via AppInfo
    WatchDog->>DataMgr: Store event data
    
    Client->>WtMonSvr: Connect WebSocket
    WtMonSvr->>PushSvr: Register client
    
    WatchDog->>PushSvr: Notify of strategy events
    PushSvr->>Client: Send real-time updates
    
    Client->>WtMonSvr: Request historical data
    WtMonSvr->>DataMgr: Query stored data
    WtMonSvr->>Client: Return historical data
```

Sources: [wtpy/monitor/EventReceiver.py:44-90](). [wtpy/monitor/PushSvr.py:9-152]()

## Core Components

### WtMonSvr

`WtMonSvr` is the central component of the monitoring system, providing a FastAPI-based web server with REST API endpoints and WebSocket support. It integrates all other components and serves as the entry point for client applications.

Key functionalities:
- User authentication and session management
- API endpoints for strategy management and monitoring
- Static file serving for web console and mobile interfaces
- Integration with WatchDog for process management
- Support for backtesting via WtBtMon

```python
# Example initialization
from wtpy.monitor import WtMonSvr

monitor = WtMonSvr(static_folder="static/", deploy_dir="/path/to/strategies")
monitor.enable_token(seckey="your_secret_key")  # Enable token-based auth
monitor.run_svr(port=8080)  # Start the server
```

Sources: [wtpy/monitor/WtMonSvr.py:305-359](), [wtpy/monitor/WtMonSvr.py:1011-1142]()

### WatchDog

`WatchDog` manages and monitors strategy processes. It can automatically start, stop, and restart strategies based on schedules or in response to failures.

Key functionalities:
- Process monitoring and status tracking
- Scheduled execution of strategies
- Manual control of strategy processes 
- Event collection from running strategies
- Memory usage monitoring

The `WatchDog` uses `AppInfo` instances to track individual strategy processes.

Sources: [wtpy/monitor/WatchDog.py:353-527](), [wtpy/monitor/WatchDog.py:69-351]()

### DataMgr

`DataMgr` handles data storage and retrieval for the monitoring system. It manages:
- User credentials and permissions
- Strategy group configurations
- Trading data (trades, funds, signals)
- Process monitoring data

It uses an SQLite database for persistent storage and provides caching mechanisms for performance optimization.

Sources: [wtpy/monitor/DataMgr.py:23-628]()

### PushServer

`PushServer` manages WebSocket connections for real-time data pushing to clients. It handles:
- Client connection management
- Message broadcasting
- Group-specific notifications
- Heartbeat management

Sources: [wtpy/monitor/PushSvr.py:9-152]()

### EventReceiver

`EventReceiver` receives events from trading strategies through a message queue. It processes:
- Order events
- Trade events
- Log messages
- General notifications
- Timeout events

The events are collected and forwarded to the appropriate handlers.

Sources: [wtpy/monitor/EventReceiver.py:44-90]()

### WtBtMon

`WtBtMon` provides monitoring and management for backtesting operations. It handles:
- Backtest execution and monitoring
- Backtest result analysis
- Strategy code management
- Performance metric calculation

Sources: [wtpy/monitor/WtBtMon.py:166-737]()

## API Structure

The Monitoring System provides three main categories of APIs:

### Management APIs

Management APIs handle user authentication, strategy group management, and configuration:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/mgr/login` | POST | User login |
| `/mgr/modpwd` | POST | Change user password |
| `/mgr/addgrp` | POST | Add a strategy group |
| `/mgr/delgrp` | POST | Delete a strategy group |
| `/mgr/modgrp` | POST | Modify a strategy group |
| `/mgr/getgrps` | POST | Get strategy groups |
| `/mgr/getsetting` | POST | Get strategy settings |
| `/mgr/setsetting` | POST | Set strategy settings |

Sources: [wtpy/monitor/WtMonSvr.py:1012-1412]()

### Command APIs

Command APIs handle strategy execution control:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cmd/start` | POST | Start a strategy |
| `/cmd/stop` | POST | Stop a strategy |
| `/cmd/restart` | POST | Restart a strategy |

Sources: [wtpy/monitor/WtMonSvr.py:2095-2172]()

### Query APIs

Query APIs provide access to monitoring data:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/qry/trades` | POST | Query trades |
| `/qry/funds` | POST | Query funds |
| `/qry/signals` | POST | Query signals |
| `/qry/rounds` | POST | Query trading rounds |
| `/qry/positions` | POST | Query positions |

Sources: [wtpy/monitor/WtMonSvr.py:1781-2095]()

### Backtest APIs

Backtest APIs handle backtest operations and result analysis:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/bt/qrybars` | POST | Query bar data |
| `/bt/qrystras` | POST | Query strategies |
| `/bt/qrycode` | POST | Query strategy code |
| `/bt/setcode` | POST | Set strategy code |
| `/bt/addstra` | POST | Add strategy |
| `/bt/delstra` | POST | Delete strategy |
| `/bt/runstrabt` | POST | Run strategy backtest |

Sources: [wtpy/monitor/WtMonSvr.py:388-1009]()

## User Interface

The Monitoring System provides two user interfaces:

1. **Web Console**: A desktop web application accessible at `/console`
2. **Mobile App**: A mobile-optimized interface accessible at `/mobile`

Both interfaces connect to the same backend API and WebSocket endpoint, providing real-time monitoring and control capabilities.

```mermaid
graph LR
    subgraph "User Interfaces"
        WebConsole["Web Console<br>(/console)"]
        MobileApp["Mobile App<br>(/mobile)"]
    end
    
    subgraph "API Endpoints"
        RESTApi["REST API<br>(/mgr, /cmd, /qry, /bt)"]
        WSEndpoint["WebSocket Endpoint<br>(/)"]
    end
    
    WebConsole -->|HTTP Requests| RESTApi
    WebConsole -->|WebSocket| WSEndpoint
    
    MobileApp -->|HTTP Requests| RESTApi
    MobileApp -->|WebSocket| WSEndpoint
```

Sources: [wtpy/monitor/WtMonSvr.py:342-348]()

## Authentication and Authorization

The Monitoring System provides two authentication methods:

1. **Session-based authentication**: Uses cookies for session tracking
2. **Token-based authentication**: Uses AES-encrypted tokens for API access

The system supports multiple user roles:

- **superman**: Full access to all features
- **admin**: Administrative access to manage strategies
- **trader**: Access to trading features
- **researcher**: Access to research and backtesting features

```python
# Enable token-based authentication
monitor.enable_token(seckey="your_secret_key")
```

Sources: [wtpy/monitor/WtMonSvr.py:46-73](), [wtpy/monitor/WtMonSvr.py:94-132](), [wtpy/monitor/WtMonSvr.py:362-369]()

## Process Management

The Monitoring System provides automatic process management through the `WatchDog` component:

```mermaid
graph TD
    subgraph "WatchDog Process Management"
        WatchDog["WatchDog"]
        ConfigDB[("SQLite DB<br>schedules table")]
        APInfo1["AppInfo (Strategy 1)"]
        APInfo2["AppInfo (Strategy 2)"]
        APInfo3["AppInfo (Strategy 3)"]
    end
    
    subgraph "Controlled Processes"
        Proc1["Trading Process 1"]
        Proc2["Trading Process 2"]
        Proc3["Trading Process 3"]
    end
    
    WatchDog -->|Reads configuration| ConfigDB
    WatchDog -->|Manages| APInfo1
    WatchDog -->|Manages| APInfo2
    WatchDog -->|Manages| APInfo3
    
    APInfo1 -->|Controls| Proc1
    APInfo2 -->|Controls| Proc2
    APInfo3 -->|Controls| Proc3
    
    Proc1 -->|Sends events| APInfo1
    Proc2 -->|Sends events| APInfo2
    Proc3 -->|Sends events| APInfo3
```

Key features:
- **Automatic restart**: Restart crashed strategies
- **Scheduled execution**: Start/stop strategies at specific times
- **Manual control**: Start/stop/restart strategies on demand
- **Resource monitoring**: Track memory usage and process status

Each strategy is defined by:
- Path to executable
- Working directory
- Command-line parameters
- Execution schedule
- Monitoring configuration

Sources: [wtpy/monitor/WatchDog.py:353-527](), [wtpy/monitor/WatchDog.py:69-351]()

## Event System

The Monitoring System includes a comprehensive event system for collecting and distributing real-time information:

```mermaid
graph TD
    subgraph "Strategy Process"
        Strategy["Trading Strategy"]
        MsgQueue["Message Queue<br>(ZeroMQ)"]
    end
    
    subgraph "Monitoring System"
        EventRcv["EventReceiver"]
        AppInfo["AppInfo"]
        WatchDog["WatchDog"]
        PushSvr["PushServer"]
    end
    
    subgraph "Client"
        WebSocket["WebSocket Connection"]
        UI["User Interface"]
    end
    
    Strategy -->|"Sends events (orders, trades, logs)"| MsgQueue
    MsgQueue -->|"Delivers events"| EventRcv
    EventRcv -->|"Forwards events"| AppInfo
    AppInfo -->|"Updates status"| WatchDog
    WatchDog -->|"Notifies"| PushSvr
    PushSvr -->|"Pushes updates"| WebSocket
    WebSocket -->|"Updates display"| UI
```

Event types:
- **Order events**: Updates on order status
- **Trade events**: Information about executed trades
- **Log events**: Strategy log messages
- **Notification events**: General notifications
- **Timeout events**: Connection timeout notifications

For backtesting, additional event types are supported:
- **Backtest start/finish events**
- **Backtest state updates**
- **Fund updates**

Sources: [wtpy/monitor/EventReceiver.py:44-90](), [wtpy/monitor/EventReceiver.py:111-144](), [wtpy/monitor/PushSvr.py:9-152]()

## Integration with Backtesting

The Monitoring System integrates with backtesting capabilities through the `WtBtMon` component:

```mermaid
graph TD
    subgraph "Monitoring System"
        WtMonSvr["WtMonSvr"]
        WtBtMon["WtBtMon"]
        DataServo["WtDtServo"]
    end
    
    subgraph "Backtest Tasks"
        BtTask1["WtBtTask 1"]
        BtTask2["WtBtTask 2"]
    end
    
    subgraph "Backtest Results"
        Results[("Backtest Results<br>(Funds, Trades, Signals)")]
    end
    
    WtMonSvr -->|"Uses"| WtBtMon
    WtMonSvr -->|"Uses"| DataServo
    
    WtBtMon -->|"Manages"| BtTask1
    WtBtMon -->|"Manages"| BtTask2
    WtBtMon -->|"Accesses"| Results
    
    DataServo -->|"Provides data"| BtTask1
    DataServo -->|"Provides data"| BtTask2
    
    BtTask1 -->|"Stores results"| Results
    BtTask2 -->|"Stores results"| Results
```

Key backtesting features:
- Strategy code management
- Backtest execution control
- Result analysis and visualization
- Performance metrics calculation

Sources: [wtpy/monitor/WtBtMon.py:166-737](), [wtpy/monitor/WtMonSvr.py:371-386]()

## Conclusion

The wtpy Monitoring System provides a comprehensive framework for monitoring, controlling, and analyzing trading strategies. Its modular design allows for flexible deployment and integration with other components of the wtpy ecosystem. The web-based interface, real-time updates, and extensive API make it a powerful tool for trading strategy development and operation.

Sources: [wtpy/monitor/__init__.py:2-7]()

---

