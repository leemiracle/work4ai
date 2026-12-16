<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 5 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/models/Candle.py](jesse/models/Candle.py)
- [jesse/models/Log.py](jesse/models/Log.py)
- [jesse/models/Option.py](jesse/models/Option.py)
- [jesse/models/Orderbook.py](jesse/models/Orderbook.py)
- [jesse/models/Ticker.py](jesse/models/Ticker.py)
- [jesse/models/Trade.py](jesse/models/Trade.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents Jesse's data management architecture, covering how the framework handles market data (OHLCV candles), persistence to PostgreSQL, in-memory storage structures, and multi-timeframe generation. It provides an overview of the complete data lifecycle from import to storage to access by strategies.

For details on the internal candle state system and timeframe generation logic, see [Candle State and Multi-Timeframe System](#5.1). For the complete import process and exchange drivers, see [Importing Historical Data](#5.2). For database schema details and persistence patterns, see [Database Models and Persistence](#5.3).

---

## Data Architecture Overview

Jesse's data management system operates across three distinct layers:

1.  **Persistent Layer**: PostgreSQL database storing historical candles, orders, trades, and logs.
2.  **In-Memory Layer**: `CandlesState` with `DynamicNumpyArray` storage for fast access during backtests and live trading.
3.  **Exchange Layer**: Real-time data streams (live mode) or batch imports (backtest mode).

Data flows from exchanges through import drivers to the database, then loads into memory for strategy execution. The system automatically generates higher timeframes (5m, 15m, 1h, etc.) from 1-minute base candles.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Exchange Layer"
        Exchanges["Exchange APIs<br/>(Binance, Bybit, etc.)"]
        Drivers["CandleExchange Drivers<br/>fetch() methods"]
    end
    
    subgraph "Import Layer"
        ImportMode["import_candles_mode.run()<br/>jesse/modes/import_candles_mode"]
        FillAbsent["_fill_absent_candles()<br/>Handle missing data"]
        StoreBatch["store_candles_list()<br/>Batch insert to DB"]
    end
    
    subgraph "Persistent Layer"
        PG[("PostgresqlExtDatabase<br/>Candle table<br/>jesse/services/db.py")]
        FetchDB["fetch_candles_from_db()<br/>jesse/models/Candle.py"]
    end
    
    subgraph "In-Memory Layer"
        CandlesState["CandlesState<br/>jesse/store/state_candles.py"]
        Storage["storage: dict[str, DynamicNumpyArray]<br/>keyed by exchange-symbol-timeframe"]
        AddCandle["add_candle()<br/>Append to numpy arrays"]
    end
    
    Exchanges --> Drivers
    Drivers --> ImportMode
    ImportMode --> FillAbsent
    FillAbsent --> StoreBatch
    StoreBatch --> PG
    
    PG --> FetchDB
    FetchDB --> CandlesState
    CandlesState --> Storage
    Storage --> AddCandle
```

Sources: [jesse/store/state_candles.py:10-41](), [jesse/modes/import_candles_mode/__init__.py:50-101](), [jesse/services/db.py:7-55]()

---

## Data Models and Database Schema

Jesse uses Peewee ORM with PostgreSQL for persistence. All models inherit from `peewee.Model` and define indexes for query optimization.

### Core Data Models

| Model | File | Purpose |
| :--- | :--- | :--- |
| `Candle` | `jesse/models/Candle.py` | OHLCV candlestick data (timestamp, open, close, high, low, volume). |
| `Order` | `jesse/models/Order.py` | Order lifecycle tracking (side, type, qty, price, status). |
| `Trade` | `jesse/models/Trade.py` | Individual trade ticks for research and analysis. |
| `Ticker` | `jesse/models/Ticker.py` | 24h ticker snapshots. |
| `Log` | `jesse/models/Log.py` | Session logs including info and error types. |
| `Orderbook` | `jesse/models/Orderbook.py` | L2/L3 order book snapshots. |

### Database Connection Management

The `Database` class in `jesse/services/db.py` manages the connection lifecycle using `PostgresqlExtDatabase`.

```mermaid
classDiagram
    class Database {
        +PostgresqlExtDatabase db
        +open_connection()
        +close_connection()
        +is_open() bool
    }
    class Candle {
        +timestamp BigInt
        +open Float
        +close Float
        +exchange String
        +symbol String
    }
    Database --> Candle : Persists
```

**Connection Parameters** [jesse/services/db.py:34-49]():
*   Uses `ENV_VALUES` for `POSTGRES_NAME`, `POSTGRES_HOST`, etc.
*   Keepalive settings: `keepalives_idle: 60`, `keepalives_interval: 10`, `keepalives_count: 5`.

Sources: [jesse/services/db.py:7-55](), [jesse/models/Candle.py:1-20](), [jesse/models/Order.py:1-20]()

---

## In-Memory Candle Storage

### CandlesState and DynamicNumpyArray

The `CandlesState` class manages in-memory candles using a dictionary of `DynamicNumpyArray` objects. This allows for fast O(1) access to candle data during strategy execution.

*   **Initialization**: `init_storage()` allocates arrays for the 1m timeframe and all timeframes defined in `config['app']['considering_timeframes']` [jesse/store/state_candles.py:29-42]().
*   **Storage Keys**: Keys are generated using `jh.key(exchange, symbol, timeframe)` [jesse/store/state_candles.py:22-22]().
*   **Bucket Size**: Default allocation is 1000 candles, but it scales based on the timeframe to ensure sufficient history [jesse/store/state_candles.py:40-41]().

Sources: [jesse/store/state_candles.py:10-42](), [jesse/libs/DynamicNumpyArray.py:1-20]()

---

## Historical Data Import

The `import_candles_mode` handles the retrieval of historical data from exchanges.

1.  **Driver Selection**: It selects a `CandleExchange` driver (e.g., Binance, Bybit) based on the exchange name [jesse/modes/import_candles_mode/__init__.py:103-106]().
2.  **Validation**: Validates that the `start_date` is in the past [jesse/modes/import_candles_mode/__init__.py:86-90]().
3.  **Deduplication**: Before fetching, it checks the database to see if candles for the period already exist to avoid redundant API calls [jesse/modes/import_candles_mode/__init__.py:124-130]().
4.  **Gap Filling**: If candles are missing, it uses `_fill_absent_candles()` to ensure a continuous timeline, which is critical for backtesting accuracy.
5.  **Backup Exchanges**: If the primary exchange lacks data, it can fallback to a `backup_exchange` if defined in the driver [jesse/modes/import_candles_mode/__init__.py:160-163]().

Sources: [jesse/modes/import_candles_mode/__init__.py:50-163](), [jesse/modes/import_candles_mode/drivers/interface.py:1-20]()

---

## Process Management and Persistence

During long-running data operations (like imports or backtests), Jesse uses a `ProcessManager` to track active tasks.

*   **Redis Tracking**: Active processes are tracked in Redis using `active-processes` keys [jesse/services/multiprocessing.py:53-53]().
*   **Progress Reporting**: Import progress is persisted to Redis so the dashboard or AI agents can monitor the `current_date` reached [jesse/modes/import_candles_mode/__init__.py:29-47]().
*   **Termination**: Processes can be cancelled via `cancel_process()`, which removes the client ID from the active set [jesse/services/multiprocessing.py:95-96]().

Sources: [jesse/services/multiprocessing.py:43-148](), [jesse/services/redis.py:73-77](), [jesse/modes/import_candles_mode/__init__.py:25-47]()

---

