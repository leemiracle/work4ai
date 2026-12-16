<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 4 User Interfaces and Control · fetched 2026-11-12 -->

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

