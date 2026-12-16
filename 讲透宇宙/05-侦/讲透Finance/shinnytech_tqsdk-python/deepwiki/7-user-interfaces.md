<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 7 User Interfaces · fetched 2026-11-12 -->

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

