<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 13 Infrastructure · fetched 2026-11-12 -->

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/services/report.py](jesse/services/report.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



## Purpose and Scope

This page documents the core infrastructure services that support the Jesse trading framework. These services manage configuration, logging, database persistence, and real-time communication via Redis. They provide a unified foundation for all execution modes including backtesting, optimization, and live trading.

For detailed information about specific infrastructure subsystems, see:
- **[Configuration System](#13.1)** — Structure of `config.py`, `ENV_VALUES`, and runtime configuration management.
- **[Logging and Notifications](#13.2)** — Multi-mode logging, file storage, and external notification drivers (Telegram, Discord, Slack).
- **[Database and Migrations](#13.3)** — PostgreSQL connection management and the automated schema migration system.
- **[Redis Integration](#13.4)** — Pub/Sub messaging, process tracking, and real-time communication patterns.

---

## Infrastructure Architecture

Jesse's infrastructure is built on a set of singleton services and utility modules that coordinate data flow between the core trading engine, the database, and external interfaces like the Web Dashboard or AI agents.

### System Component Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Environment (.env)"]
        Logs["System Logs"]
        MarketData["Historical Candles"]
        RealTime["Real-time Updates"]
    end

    subgraph "Code Entity Space"
        ENV["ENV_VALUES<br/>jesse/services/env.py"]
        ConfigDict["config singleton<br/>jesse/config.py"]
        Logger["Logger Service<br/>jesse/services/logger.py"]
        DB["Database Class<br/>jesse/services/db.py"]
        Redis["sync_redis / async_redis<br/>jesse/services/redis.py"]
        Migrator["Migrator Service<br/>jesse/services/migrator.py"]
    end

    UserConfig --> ENV
    ENV --> ConfigDict
    ENV --> DB
    ENV --> Redis
    Logs --> Logger
    MarketData --> DB
    RealTime --> Redis
    DB --> Migrator
```
**Diagram: Infrastructure Component Mapping**

Sources: [jesse/config.py:8-103](), [jesse/services/db.py:7-55](), [jesse/services/redis.py:12-28](), [jesse/services/logger.py:8-34]()

---

## Configuration System

The configuration service manages a global `config` dictionary [jesse/config.py:8]() that dictates framework behavior. It is initialized from default values and `ENV_VALUES` [jesse/services/env.py](), then refined at runtime based on the execution mode.

| Component | Role | Source |
|-----------|------|--------|
| `config` | Global dictionary holding strategy, exchange, and app settings | [jesse/config.py:8-103]() |
| `set_config()` | Updates the global config based on dashboard or CLI input | [jesse/config.py:116-172]() |
| `reset_config()`| Restores configuration to its initial state using `backup_config` | [jesse/config.py:173-178]() |

For details, see [Configuration System](#13.1).

---

## Logging and Notifications

Jesse implements a multi-channel logging system that handles standard information, errors, and raw exchange communications. In live mode, logs are persisted to the database and broadcast via Redis.

### Logging Flow

```mermaid
graph LR
    subgraph "Input"
        Info["logger.info()"]
        Error["logger.error()"]
        Exc["report_exception()"]
    end

    subgraph "Processing"
        Store["store.logs"]
        Pub["sync_publish()"]
    end

    subgraph "Output"
        File["storage/logs/*.txt"]
        RChannel["Redis Channel"]
        DBLog["Log Model (PostgreSQL)"]
        Notify["notifier.notify()"]
    end

    Info --> Store
    Info --> File
    Info --> Pub
    Pub --> RChannel
    Error --> Notify
    Error --> DBLog
    Exc --> DBLog
```
**Diagram: Log Data Flow**

Sources: [jesse/services/logger.py:51-81](), [jesse/services/logger.py:84-117](), [jesse/services/notifier.py:56-68]()

The **Notification Service** [jesse/services/notifier.py:9-53]() runs a background loop using `Timeloop` to process a `MSG_QUEUE`. It supports Telegram, Discord, and Slack drivers [jesse/services/notifier.py:70-126]().

For details, see [Logging and Notifications](#13.2).

---

## Database and Migrations

Jesse uses PostgreSQL for persisting historical candles, trades, logs, and session metadata. The `Database` class [jesse/services/db.py:7-55]() manages connection pooling with specific keepalive options to maintain stability.

### Persistence Management
- **Connection**: Managed via `playhouse.postgres_ext.PostgresqlExtDatabase` [jesse/services/db.py:1-49]().
- **Migrations**: The `migrator.py` service [jesse/services/migrator.py:6-38]() automatically checks for schema updates and applies changes to tables like `candle`, `closedtrade`, and `order`.
- **Models**: High-level models (e.g., `Candle`, `Order`, `Log`) are mapped to database tables via Peewee ORM [jesse/services/migrator.py:35-36]().

For details, see [Database and Migrations](#13.3).

---

## Redis Integration

Redis serves as the central nervous system for inter-process communication (IPC) and real-time state broadcasting.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| **Pub/Sub** | `sync_publish()` / `async_publish()` | Broadcasts events (logs, price updates, metrics) to the dashboard [jesse/services/redis.py:31-70](). |
| **Process Tracking** | `is_process_active()` | Monitors the lifecycle of workers using Redis sets [jesse/services/redis.py:73-77](). |
| **Process Manager** | `ProcessManager` | Coordinates multiprocessing workers and tracks them via `active-processes` key [jesse/services/multiprocessing.py:43-148](). |
| **Import Status** | `_store_import_progress()` | Persists candle import progress for real-time reporting [jesse/modes/import_candles_mode/__init__.py:29-47](). |

For details, see [Redis Integration](#13.4).

---

## Reporting and System Info

The `report.py` service [jesse/services/report.py:1-238]() acts as an aggregator, pulling data from the `store` and `router` to generate snapshots of the system state.

- **`positions()`**: Aggregates open position data across all routes [jesse/services/report.py:17-40]().
- **`livetrade()`**: Provides a high-level summary of the current live session, including PNL and balance [jesse/services/report.py:78-137]().
- **`get_general_info()`**: Collects system-level data such as Jesse version, Python version, and CPU cores for the dashboard [jesse/services/general_info.py:8-131]().

Sources: [jesse/services/report.py:1-238](), [jesse/services/general_info.py:8-131]()

---

