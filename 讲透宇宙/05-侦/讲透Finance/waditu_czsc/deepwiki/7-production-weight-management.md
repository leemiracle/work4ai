<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 7 Production Weight Management · fetched 2026-11-12 -->

# Production Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/py/__init__.py](czsc/py/__init__.py)
- [czsc/py/bar_generator.py](czsc/py/bar_generator.py)
- [czsc/traders/cwc.py](czsc/traders/cwc.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [test/test_import_performance.py](test/test_import_performance.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This section covers the production-facing infrastructure czsc provides for publishing, storing, and monitoring live strategy holding weights. It describes the two backend clients (`rwc` for Redis, `cwc` for ClickHouse), the shared data model they operate on, and how strategy lifecycle state is tracked over time.

For information on computing those weights during backtesting, see [WeightBacktest Framework](#6.1). For the ensemble utilities that combine weights from multiple positions before publishing, see [Ensemble Weight Construction](#6.4). For the Feishu integration that distributes reports, see [Feishu Integration](#7.5).

---

## Overview

czsc provides two interchangeable production storage backends:

| Backend | Module | Class / API style | Primary use case |
|---|---|---|---|
| Redis | `czsc/traders/rwc.py` | `RedisWeightsClient` (class) | Low-latency, real-time signal delivery; pub/sub notification |
| ClickHouse | `czsc/traders/cwc.py` | Module-level functions | Long-term weight and returns archival; SQL analytics |

Both backends share the same logical data model: a **strategy** publishes timestamped `(dt, symbol, weight)` triples, stores metadata describing the strategy, and emits a periodic heartbeat so monitoring systems can detect stale strategies.

Both modules are loaded lazily via `czsc/__init__.py`'s `_LAZY_MODULES` mapping so that neither `redis` nor `clickhouse_connect` is imported unless the respective submodule is accessed.

[czsc/__init__.py:95-103]()

---

## Shared Data Model

**Strategy weight data** has the following canonical columns regardless of backend:

| Column | Type | Description |
|---|---|---|
| `dt` | datetime | Timestamp of the holding weight (bar end time) |
| `symbol` | str | Instrument identifier (e.g. `SFIF9001`) |
| `weight` | float | Signed or unsigned position weight |
| `strategy` | str | Unique strategy name |
| `update_time` | datetime | Wall-clock time of the write |

**Strategy metadata** includes:

| Field | Description |
|---|---|
| `strategy` | Unique strategy name (primary key) |
| `base_freq` | Base K-line frequency |
| `description` | Human-readable description |
| `author` | Author string |
| `outsample_sdt` | Out-of-sample start date |
| `weight_type` | `ts` (time-series) or `cs` (cross-sectional) |
| `status` | `实盘` (live) or `废弃` (deprecated) |
| `heartbeat_time` | Timestamp of most-recent heartbeat |

---

## Architecture

**Production Weight Management Architecture**

```mermaid
graph TD
    subgraph "Strategy Process"
        ST["CzscTrader / CzscStrategyBase"]
        WB["WeightBacktest"]
    end

    subgraph "czsc/traders/rwc.py"
        RWC["RedisWeightsClient"]
        RWC_pub["publish()"]
        RWC_pubdf["publish_dataframe()"]
        RWC_meta["set_metadata()"]
        RWC_hb["__heartbeat()"]
        RWC_lua["register_lua_publish()"]
    end

    subgraph "czsc/traders/cwc.py"
        CWC_init["initialize()"]
        CWC_smeta["set_meta()"]
        CWC_pw["publish_weights()"]
        CWC_pr["publish_returns()"]
        CWC_hb["__send_heartbeat()"]
    end

    subgraph "Redis"
        R_key["Weights:STRATEGY:SYMBOL:YYYYMMDDHHMMSS"]
        R_last["Weights:STRATEGY:SYMBOL:LAST"]
        R_hb["Weights:heartbeat:STRATEGY"]
        R_meta["Weights:META:STRATEGY"]
        R_set["Weights:StrategyNames"]
        R_pubsub["PUBSUB channel"]
    end

    subgraph "ClickHouse czsc_strategy DB"
        CH_metas["metas table"]
        CH_weights["weights table"]
        CH_returns["returns table"]
        CH_cs["cs_latest_weights VIEW"]
        CH_ts["ts_latest_weights VIEW"]
        CH_lw["latest_weights VIEW"]
    end

    ST --> RWC
    ST --> CWC_pw
    WB --> CWC_pw
    RWC --> RWC_pub
    RWC --> RWC_pubdf
    RWC_pub --> RWC_lua
    RWC_pubdf --> RWC_lua
    RWC_lua --> R_key
    RWC_lua --> R_last
    RWC_lua --> R_pubsub
    RWC_meta --> R_meta
    RWC_meta --> R_set
    RWC_hb --> R_hb

    CWC_init --> CH_metas
    CWC_init --> CH_weights
    CWC_init --> CH_returns
    CWC_init --> CH_cs
    CWC_init --> CH_ts
    CWC_init --> CH_lw
    CWC_smeta --> CH_metas
    CWC_pw --> CH_weights
    CWC_pr --> CH_returns
    CWC_hb --> CH_metas
```

Sources: [czsc/traders/rwc.py:17-450](), [czsc/traders/cwc.py:134-280](), [czsc/__init__.py:95-103]()

---

## RedisWeightsClient (`rwc`)

`RedisWeightsClient` in `czsc/traders/rwc.py` manages per-strategy weights in Redis using a structured key namespace.

**Key Namespace**

```
{key_prefix}:{strategy_name}:{symbol}:{YYYYMMDDHHMMSS}   → hash (weight, price, dt, ref, update_time)
{key_prefix}:{strategy_name}:{symbol}:LAST               → hash (same fields, always latest)
{key_prefix}:{strategy_name}                             → sorted set (scores = action_time int)
{key_prefix}:META:{strategy_name}                        → hash (strategy metadata)
{key_prefix}:LAST:{strategy_name}                        → hash (last update info)
{key_prefix}:heartbeat:{strategy_name}                   → string (last heartbeat timestamp)
{key_prefix}:StrategyNames                               → set (all known strategy names)
PUBSUB:{key_prefix}:{strategy_name}:{symbol}             → pub/sub channel
```

**Core methods:**

| Method | Description |
|---|---|
| `set_metadata()` | Write strategy metadata to `META:` key |
| `publish()` | Publish a single `(symbol, dt, weight)` via Lua script |
| `publish_dataframe()` | Batch-publish a DataFrame, deduplicate adjacent identical weights |
| `get_last_weights()` | Retrieve the `LAST` hash for every symbol |
| `get_hist_weights()` | Retrieve sorted-set history for a symbol over a time range |
| `get_all_weights()` | Retrieve all weight records and forward-fill to a uniform time grid |
| `get_last_times()` | Return `{symbol: datetime}` of the last published signal time |
| `clear_all()` | Delete all keys belonging to the strategy |

The Lua script `register_lua_publish` handles atomicity: it checks deduplication, writes the timestamped key, updates the `LAST` key, and publishes to the pub/sub channel in a single Redis server-side script.

[czsc/traders/rwc.py:278-321]()

**Module-level helpers:**

- `clear_strategy()` — convenience wrapper around `RedisWeightsClient.clear_all()`
- `get_strategy_weights()` — fetch full or latest weight history
- `get_strategy_mates()` — list all strategies with their metadata
- `get_heartbeat_time()` — return last heartbeat timestamp per strategy
- `get_strategy_names()` — return the `StrategyNames` set members
- `get_strategy_latest()` — return the latest `LAST` entry for every strategy

[czsc/traders/rwc.py:451-658]()

---

## ClickHouseWeightsClient (`cwc`)

`czsc/traders/cwc.py` is module-level (no class). All functions accept an optional `db` parameter (`clickhouse_connect.driver.Client`); if omitted, a client is constructed from environment variables.

**Environment variables:**

| Variable | Default | Description |
|---|---|---|
| `CLICKHOUSE_HOST` | required | Server IP / hostname |
| `CLICKHOUSE_PORT` | required | Native port (e.g. `9000`) |
| `CLICKHOUSE_USER` | required | Username |
| `CLICKHOUSE_PASS` | required | Password |
| `CLICKHOUSE_CONNECT_TIMEOUT` | `10` | Connection timeout (s) |
| `CLICKHOUSE_SEND_RECEIVE_TIMEOUT` | `60` | Read/write timeout (s) |

[czsc/traders/cwc.py:97-131]()

**Database schema (`czsc_strategy` database):**

**ClickHouse Schema: czsc_strategy**

```mermaid
erDiagram
    metas {
        String strategy PK
        String base_freq
        String description
        String author
        DateTime outsample_sdt
        DateTime create_time
        DateTime update_time
        DateTime heartbeat_time
        String weight_type
        String status
        String memo
    }
    weights {
        DateTime dt
        String symbol
        Float64 weight
        String strategy FK
        DateTime update_time
    }
    returns {
        DateTime dt
        String symbol
        Float64 returns
        String strategy FK
        DateTime update_time
    }
    cs_latest_weights["cs_latest_weights VIEW"]
    ts_latest_weights["ts_latest_weights VIEW"]
    latest_weights["latest_weights VIEW"]

    metas ||--o{ weights : "strategy"
    metas ||--o{ returns : "strategy"
    metas ||--o{ cs_latest_weights : "weight_type=cs"
    metas ||--o{ ts_latest_weights : "weight_type=ts"
    cs_latest_weights ||--o{ latest_weights : "UNION ALL"
    ts_latest_weights ||--o{ latest_weights : "UNION ALL"
```

Sources: [czsc/traders/cwc.py:204-268](), [czsc/traders/cwc.py:134-201]()

All three tables use `ENGINE = ReplacingMergeTree()` with `ORDER BY (strategy, dt, symbol)` (or `strategy` alone for `metas`), which means duplicate writes to the same primary key are deduplicated on merge, so re-publishing the same timestamp is safe.

**Core functions:**

| Function | Description |
|---|---|
| `initialize()` | Create database, tables, and all views |
| `init_tables()` | Create `metas`, `weights`, `returns` tables |
| `init_latest_weights_view()` | Create `cs_latest_weights`, `ts_latest_weights`, `latest_weights` views |
| `set_meta()` | Insert or update a strategy's metadata row |
| `get_meta()` | Retrieve metadata for one strategy |
| `get_all_metas()` | Retrieve metadata for all strategies |
| `publish_weights()` | Incremental batch insert of weight rows; sends heartbeats during write |
| `publish_returns()` | Incremental batch insert of daily return rows |
| `get_strategy_weights()` | Query `weights` table with optional date/symbol filters |
| `get_latest_weights()` | Query `latest_weights` view (most-recent weight per symbol) |
| `get_strategy_returns()` | Query `returns` table with optional date/symbol filters |
| `update_strategy_status()` | Set `status` to `实盘` or `废弃` |
| `get_strategies_by_status()` | List strategies filtered by status |
| `clear_strategy()` | Delete all rows for a strategy from all tables (with human confirmation) |

[czsc/traders/cwc.py:270-824]()

**Weight type distinction:**

The `weight_type` field on `metas` is critical for the latest-weight views:

- **`ts`** (time-series): each symbol advances independently; the view picks the `MAX(dt)` per `(strategy, symbol)`.
- **`cs`** (cross-sectional): all symbols share the same `dt`; the view picks the `MAX(dt)` per `strategy` and returns all symbols at that date.

[czsc/traders/cwc.py:134-201]()

---

## Heartbeat Monitoring

Both backends implement a heartbeat mechanism so that monitoring systems can detect when a strategy process has stopped.

**RWC:** `RedisWeightsClient` spawns a daemon thread (`__heartbeat`) on construction (when `send_heartbeat=True`) that writes `datetime.now()` to the `heartbeat:{strategy_name}` key every 15 seconds.

[czsc/traders/rwc.py:243-250]()

**CWC:** `__send_heartbeat()` is called inside `publish_weights()` at the start, between batches, and at the end. It issues an `ALTER TABLE metas UPDATE heartbeat_time = ...` mutation.

[czsc/traders/cwc.py:396-419]()

**Monitoring pattern:**

```mermaid
sequenceDiagram
    participant "Strategy Process" as SP
    participant "Redis / ClickHouse" as DB
    participant "Monitor" as MON

    SP->>DB: publish_weights() / publish()
    SP->>DB: heartbeat (every 15s via thread or on publish)
    MON->>DB: get_heartbeat_time() / get_all_metas()
    DB-->>MON: heartbeat_time per strategy
    MON->>MON: "compare now() - heartbeat_time to threshold"
```

Sources: [czsc/traders/rwc.py:561-603](), [czsc/traders/cwc.py:396-419]()

---

## Module Access

Both submodules are accessible via czsc's lazy-import mechanism. They are **not** imported at `import czsc` time to avoid mandatory `redis` / `clickhouse_connect` dependencies:

```python
import czsc
rwc = czsc.rwc            # triggers import of czsc.traders.rwc
cwc = czsc.cwc            # triggers import of czsc.traders.cwc

# Or import directly:
from czsc.traders import rwc, cwc
```

[czsc/__init__.py:95-103]()

---

## Choosing a Backend

| Consideration | Redis (`rwc`) | ClickHouse (`cwc`) |
|---|---|---|
| Latency | Sub-millisecond | Milliseconds to seconds |
| Real-time notification | Yes — pub/sub channels | No |
| Historical query | Limited (Lua scan) | Full SQL, views, date filters |
| Returns storage | Not supported | `returns` table |
| Status management | Not supported | `update_strategy_status()` |
| Data volume | RAM-constrained | Column-store, compresses well |
| Setup complexity | Single Redis URL | Four env vars + schema init |

For sub-second signal delivery and pub/sub consumers, use `RedisWeightsClient`. For long-term archival, analytics, and lifecycle management, use `czsc.traders.cwc`. The two are not mutually exclusive — a production system may publish to Redis for live consumption and to ClickHouse for historical analysis.

---

## Subpages

- [RedisWeightsClient (RWC)](#7.1) — full API reference for the Redis backend
- [ClickHouseWeightsClient (CWC)](#7.2) — full ClickHouse schema and function reference
- [Strategy Lifecycle and Monitoring](#7.3) — metadata creation, status transitions, heartbeat monitoring
- [Data Connectors and Research Cache](#7.4) — local data access for offline research
- [Feishu Integration](#7.5) — pushing strategy reports to Feishu group chats

---

