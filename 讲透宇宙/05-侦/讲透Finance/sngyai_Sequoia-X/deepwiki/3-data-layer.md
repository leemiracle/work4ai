<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 3 Data Layer · fetched 2026-11-12 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/data/__init__.py](sequoia_x/data/__init__.py)
- [sequoia_x/data/engine.py](sequoia_x/data/engine.py)

</details>



The Data Layer is responsible for the acquisition, persistence, and retrieval of historical and daily market data for the Chinese A-share market. It abstracts the complexities of the `baostock` API and provides a clean interface for strategies to consume OHLCV (Open, High, Low, Close, Volume) data via a local SQLite database.

## Overview

The data layer is encapsulated in the `sequoia_x/data/` package [sequoia_x/data/__init__.py:1-1](). The primary entry point is the `DataEngine` class, which manages the lifecycle of the local database and handles synchronization logic.

### Data Flow Architecture

The following diagram illustrates how data flows from the external provider into the local storage and finally to the strategy execution logic.

**Diagram: Data Ingestion and Retrieval Flow**
```mermaid
graph TD
    subgraph "External Provider"
        BS["baostock API"]
    end

    subgraph "Data Layer (sequoia_x/data/engine.py)"
        DE["DataEngine Class"]
        SQL[("SQLite: stock_daily")]
    end

    subgraph "Strategy Layer"
        STRAT["BaseStrategy Subclasses"]
    end

    BS -- "query_history_k_data_plus()" --> DE
    DE -- "to_sql() / execute()" --> SQL
    SQL -- "read_sql() / get_ohlcv()" --> DE
    DE -- "pd.DataFrame" --> STRAT
```
**Sources:** [sequoia_x/data/engine.py:56-62](), [sequoia_x/data/engine.py:80-87](), [sequoia_x/data/engine.py:188-195]()

## Key Components

### DataEngine
The `DataEngine` is the central orchestrator for data operations. Upon initialization, it ensures the SQLite database and necessary indices exist [sequoia_x/data/engine.py:64-70](). It handles:
*   **Symbol Mapping:** Converts numeric stock codes (e.g., "600000") to Baostock-specific formats (e.g., "sh.600000") [sequoia_x/data/engine.py:89-93]().
*   **Data Retrieval:** Provides `get_ohlcv()` to return historical price data as a `pandas.DataFrame` for strategy analysis [sequoia_x/data/engine.py:80-87]().
*   **State Management:** Tracks the latest available data per symbol using `MAX(date)` to prevent redundant API calls [sequoia_x/data/engine.py:72-78]().

### Local Storage (SQLite)
Data is stored in a single table named `stock_daily`. The schema is designed for efficient time-series lookups by enforcing a unique constraint on the combination of `symbol` and `date` [sequoia_x/data/engine.py:14-27]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `symbol` | TEXT | Stock ticker (numeric) |
| `date` | TEXT | ISO format date (YYYY-MM-DD) |
| `open/high/low/close` | REAL | Post-adjusted (后复权) prices |
| `volume` | REAL | Trading volume |
| `turnover` | REAL | Trading amount/turnover |

**Sources:** [sequoia_x/data/engine.py:14-31]()

## Synchronization Workflows

The system supports two primary methods for keeping the local database up to date:

1.  **Backfill (`backfill`)**: A sequential process used to populate historical data for a list of symbols from a defined `start_date`. It is typically run once during initial setup [sequoia_x/data/engine.py:158-185]().
2.  **Bulk Sync (`sync_today_bulk`)**: A high-performance, parallelized process that uses `multiprocessing.Pool` to fetch the latest daily bars for all symbols currently in the database [sequoia_x/data/engine.py:97-132]().

**Diagram: DataEngine Entity Mapping**
```mermaid
classDiagram
    class DataEngine {
        +db_path: str
        +start_date: str
        +_init_db()
        +get_ohlcv(symbol) pd.DataFrame
        +sync_today_bulk() int
        +backfill(symbols)
    }
    class SQLite_Internal {
        <<Database>>
        table stock_daily
        index idx_symbol_date
    }
    class Baostock_Worker {
        <<Function>>
        _bs_fetch_batch(tasks)
    }

    DataEngine --> SQLite_Internal : "manages"
    DataEngine ..> Baostock_Worker : "spawns via multiprocessing.Pool"
```
**Sources:** [sequoia_x/data/engine.py:34-53](), [sequoia_x/data/engine.py:56-70](), [sequoia_x/data/engine.py:100-132]()

## Detailed Sub-Pages

For deeper technical implementation details, refer to the following child pages:

*   **[DataEngine Internals](#3.1)**: Details on database initialization, the `stock_daily` schema, and internal helper methods for symbol formatting and local data retrieval.
*   **[Data Synchronization: Backfill and Incremental Update](#3.2)**: Comprehensive explanation of the `backfill()` and `sync_today_bulk()` workflows, including the use of multiprocessing and data cleaning logic.

---

