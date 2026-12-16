<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 2 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data.py](tests/test_data.py)
- [vectorbt/data/__init__.py](vectorbt/data/__init__.py)
- [vectorbt/data/base.py](vectorbt/data/base.py)
- [vectorbt/data/custom.py](vectorbt/data/custom.py)
- [vectorbt/data/updater.py](vectorbt/data/updater.py)

</details>



This page covers how vectorbt acquires, stores, aligns, and incrementally updates time-series data. It documents the `vectorbt.data` module: the `Data` base class, all built-in data source subclasses (`YFData`, `BinanceData`, `CCXTData`, `AlpacaData`, `GBMData`), the `symbol_dict` helper, and the `DataUpdater` scheduling wrapper.

For indicator computation on top of fetched data, see [Indicators](#3). For portfolio simulation driven by data, see [Portfolio Simulation](#5). For scheduled live-feed automation patterns, see [Benchmarks and Performance Measurement](#8.3).

---

## Module Layout

The `vectorbt.data` package exposes the following public names via [vectorbt/data/__init__.py:1-22]():

| Export | File | Role |
|---|---|---|
| `symbol_dict` | `data/base.py` | Per-symbol keyword argument dispatch |
| `Data` | `data/base.py` | Abstract base class for all data sources |
| `SyntheticData` | `data/custom.py` | Base for generative data sources |
| `GBMData` | `data/custom.py` | Geometric Brownian Motion price paths |
| `YFData` | `data/custom.py` | Yahoo Finance via `yfinance` |
| `BinanceData` | `data/custom.py` | Binance REST API via `python-binance` |
| `CCXTData` | `data/custom.py` | Any CCXT exchange via `ccxt` |
| `AlpacaData` | `data/custom.py` | Alpaca Markets via `alpaca-py` |
| `DataUpdater` | `data/updater.py` | Scheduled incremental update driver |

All top-level classes are also importable as `vbt.YFData`, `vbt.BinanceData`, etc.

---

## Class Hierarchy

**Figure 1 — Data class inheritance and key methods**

```mermaid
graph TD
    Wrapping["\"Wrapping\n(base/array_wrapper.py)\""]
    StatsBuilderMixin["\"StatsBuilderMixin\""]
    PlotsBuilderMixin["\"PlotsBuilderMixin\""]
    Data["\"Data\n(data/base.py)\""]
    SyntheticData["\"SyntheticData\n(data/custom.py)\""]
    GBMData["\"GBMData\""]
    YFData["\"YFData\""]
    BinanceData["\"BinanceData\""]
    CCXTData["\"CCXTData\""]
    AlpacaData["\"AlpacaData\""]
    DataUpdater["\"DataUpdater\n(data/updater.py)\""]

    Wrapping --> Data
    StatsBuilderMixin --> Data
    PlotsBuilderMixin --> Data
    Data --> SyntheticData
    Data --> YFData
    Data --> BinanceData
    Data --> CCXTData
    Data --> AlpacaData
    SyntheticData --> GBMData
    Data --"wraps"--> DataUpdater
```

Sources: [vectorbt/data/base.py:291-316](), [vectorbt/data/custom.py:34-174](), [vectorbt/data/updater.py:16-154]()

---

## The `Data` Base Class

`Data` ([vectorbt/data/base.py:291-664]()) is an abstract class that subclasses `Wrapping` (giving it `ArrayWrapper`-backed pandas indexing) as well as `StatsBuilderMixin` and `PlotsBuilderMixin`.

Its internal state consists of:

| Attribute | Type | Description |
|---|---|---|
| `data` | `dict[label, Series/DataFrame]` | Per-symbol data keyed by symbol label |
| `symbols` | `list` | Ordered list of symbol keys |
| `wrapper` | `ArrayWrapper` | Shared index/column metadata for all symbols |
| `download_kwargs` | `dict` | Original keyword arguments used during `download()` |
| `tz_localize` | timezone | Applied to tz-naive DatetimeIndex on load |
| `tz_convert` | timezone | Converts the index from one timezone to another |
| `missing_index` | `str` | Strategy for mismatched row indices (`'nan'`, `'drop'`, `'raise'`) |
| `missing_columns` | `str` | Strategy for mismatched columns |

### Lifecycle: Download → Align → Store

**Figure 2 — Data.download() call flow**

```mermaid
sequenceDiagram
    participant caller as "Caller"
    participant Data as "Data.download()"
    participant sym as "Data.download_symbol()"
    participant from_data as "Data.from_data()"
    participant align_idx as "Data.align_index()"
    participant align_col as "Data.align_columns()"
    participant wrapper as "ArrayWrapper"

    caller->>Data: "download(symbols, **kwargs)"
    loop "for each symbol"
        Data->>sym: "download_symbol(s, **_kwargs)"
        sym-->>Data: "Series or DataFrame"
    end
    Data->>from_data: "from_data(data_dict, ...)"
    from_data->>align_idx: "align_index(data, missing)"
    from_data->>align_col: "align_columns(data, missing)"
    from_data->>wrapper: "ArrayWrapper.from_obj(data[symbols[0]])"
    from_data-->>caller: "Data instance"
```

Sources: [vectorbt/data/base.py:548-595](), [vectorbt/data/base.py:466-541]()

### `download_symbol`

This is the only method subclasses **must** override. It receives a single symbol label plus any keyword arguments and returns a `pd.Series` or `pd.DataFrame`. The `download()` class method iterates over all requested symbols, calls `download_symbol` for each, and then hands the result dict to `from_data`.

### `from_data`

`from_data` ([vectorbt/data/base.py:466-541]()) is the canonical constructor. It:

1. Converts raw arrays to pandas objects.
2. Applies `tz_localize` and `tz_convert` to any `DatetimeIndex`.
3. Calls `align_index` and `align_columns` to ensure all symbols share the same shape.
4. Constructs an `ArrayWrapper` from the first symbol's data.

### Index and Column Alignment

Both `align_index` ([vectorbt/data/base.py:372-404]()) and `align_columns` ([vectorbt/data/base.py:406-452]()) accept a `missing` parameter:

| Value | Behavior |
|---|---|
| `'nan'` | Union of all indices; missing entries filled with `NaN` (default for index) |
| `'drop'` | Intersection of all indices; rows/columns absent from any symbol are dropped |
| `'raise'` | Raises `ValueError` if any mismatch exists (default for columns) |

Global defaults are read from `vectorbt._settings.settings['data']['missing_index']` and `['missing_columns']`.

### Per-Symbol Keyword Arguments with `symbol_dict`

To pass different values to `download_symbol` for different symbols, wrap the argument in a `symbol_dict` ([vectorbt/data/base.py:279-281]()):

```python
start_value = vbt.symbol_dict({'RANDNX2': 200})
rand_data = RandomData.download(['RANDNX1', 'RANDNX2'], start_value=start_value)
```

`select_symbol_kwargs` ([vectorbt/data/base.py:454-464]()) extracts the correct value for a given symbol at call time.

### Updating Data

`update()` ([vectorbt/data/base.py:601-664]()) calls `update_symbol()` for each symbol, then:

1. Applies the same timezone operations as `from_data`.
2. Re-aligns the new data across symbols.
3. Concatenates old and new data with `pd.concat`, using `keep='last'` to resolve duplicate index entries (so the latest fetch overwrites the most recent existing row).
4. Returns a **new** `Data` instance; the original is never mutated.

`update_symbol` is abstract in `Data` and must be overridden by subclasses. Each built-in subclass implements it by re-running `download_symbol` starting from the last known index value, then merging.

### Accessing Data with `get`

`get()` ([vectorbt/data/base.py:699-717]()) is the primary retrieval interface:

- **Single symbol**: returns the raw `Series` or `DataFrame` for that symbol.
- **Multiple symbols**: calls `concat()` to pivot the data so symbols become columns, then returns a `DataFrame` for one field or a tuple of `DataFrames` for multiple fields.

### Persistence

`Data` inherits `save()` / `load()` from `Pickleable` (via `Configured`). The whole object including `download_kwargs` is pickled:

```python
rand_data.save('rand_data')
rand_data = RandomData.load('rand_data')
```

### Pandas Indexing

Because `Data` subclasses `Wrapping`, standard pandas loc/iloc indexing is forwarded to every symbol's `Series`/`DataFrame` simultaneously:

```python
rand_data.loc['2021-01-07':'2021-01-09'].get()
```

This is implemented via `indexing_func` ([vectorbt/data/base.py:327-334]()).

### Built-in Stats and Plots

`Data` registers default metrics via `_metrics` ([vectorbt/data/base.py:735-773]()):

| Metric | Description |
|---|---|
| `Start` | First index value |
| `End` | Last index value |
| `Period` | Number of rows |
| `Total Symbols` | `len(self.symbols)` |
| `Null Counts` | Per-symbol null counts |

`Data.plot()` ([vectorbt/data/base.py:781-812]()) plots all symbols for a given column, optionally rebased to a common starting value via `base=`.

---

## Built-in Data Sources

### `YFData`

Wraps `yfinance.Ticker.history()`. [vectorbt/data/custom.py:177-287]()

| Parameter | Default | Notes |
|---|---|---|
| `period` | `'max'` | Used when no explicit `start`/`end` given |
| `start` | `None` | Converted via `to_tzaware_datetime(tz=local_tz)` |
| `end` | `None` | Same |
| `ticker_kwargs` | `{}` | Passed to `yfinance.Ticker()` |
| `**kwargs` | — | Passed to `.history()` |

`update_symbol` sets `start` to the last known index value and re-fetches.

> **Note:** Yahoo Finance data quality is inconsistent; it is primarily used for demonstrations.

### `BinanceData`

Wraps the `python-binance` client to paginate OHLCV klines. [vectorbt/data/custom.py:293-546]()

The `download()` classmethod is overridden to auto-instantiate a `binance.client.Client` if not provided, pulling credentials from `vbt.settings['data']['binance']`.

`download_symbol` iterates in batches of `limit` klines, sleeping `delay` ms between requests, until `end_ts` is reached.

| Parameter | Default | Notes |
|---|---|---|
| `interval` | `'1d'` | Binance kline interval string |
| `start` | `0` | Epoch or human-readable |
| `end` | `'now UTC'` | |
| `delay` | `500` ms | Rate-limit courtesy sleep |
| `limit` | `500` | Max klines per request |
| `show_progress` | `True` | tqdm progress bar |

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`, `Close time`, `Quote volume`, `Number of trades`, `Taker base volume`, `Taker quote volume`.

### `CCXTData`

Wraps any `ccxt` exchange that supports `fetchOHLCV`. [vectorbt/data/custom.py:549-762]()

| Parameter | Default | Notes |
|---|---|---|
| `exchange` | `'binance'` | Exchange name string or instantiated object |
| `config` | `{}` | Passed to exchange constructor |
| `timeframe` | `'1d'` | Must be in `exchange.timeframes` |
| `start` | `0` | |
| `end` | `'now UTC'` | |
| `delay` | `None` | Use `enableRateLimit` in config instead |
| `retries` | `3` | Retries on `NetworkError`/`ExchangeError` |

Defaults for each exchange can be set under `vbt.settings['data']['ccxt'][exchange_name]`.

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`.

### `AlpacaData`

Wraps `alpaca-py` for US equities and crypto. [vectorbt/data/custom.py:765-]()

Automatically chooses `CryptoHistoricalDataClient` if `/` appears in the symbol (e.g. `BTC/USD`), otherwise `StockHistoricalDataClient`.

| Parameter | Default | Notes |
|---|---|---|
| `timeframe` | `'1d'` | Format: `'15m'`, `'1h'`, `'1d'` |
| `start` | `0` | |
| `end` | `'now UTC'` | |
| `adjustment` | `'all'` | Corporate action adjustment |
| `feed` | `None` | `'iex'`, `'sip'`, or `'otc'` |

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`.

### `GBMData` (Synthetic)

Generates price paths using Geometric Brownian Motion. [vectorbt/data/custom.py:93-174]()

Inherits from `SyntheticData` ([vectorbt/data/custom.py:34-73]()) which generates a `pd.date_range` index and delegates to `generate_symbol`.

| Parameter | Default | Notes |
|---|---|---|
| `S0` | `100.0` | Initial price (not included in output) |
| `mu` | `0.0` | Drift (mean % change per step) |
| `sigma` | `0.05` | Volatility (std % change per step) |
| `T` | `len(index)` | Number of time steps |
| `I` | `1` | Number of independent paths → columns |
| `seed` | `None` | Set for reproducibility |

`update_symbol` sets `S0` to the second-to-last value of existing data and forces `seed=None` to generate new random data.

---

## Data Flow Summary

**Figure 3 — End-to-end data acquisition and access**

```mermaid
flowchart LR
    subgraph "External Sources"
        yf["\"yfinance\""]
        bn["\"python-binance\""]
        cx["\"ccxt\""]
        al["\"alpaca-py\""]
        rng["\"numpy.random\""]
    end

    subgraph "vectorbt/data/custom.py"
        YFData["\"YFData.download_symbol()\""]
        BinanceData["\"BinanceData.download_symbol()\""]
        CCXTData["\"CCXTData.download_symbol()\""]
        AlpacaData["\"AlpacaData.download_symbol()\""]
        GBMData["\"GBMData.generate_symbol()\""]
    end

    subgraph "vectorbt/data/base.py"
        download["\"Data.download()\""]
        from_data["\"Data.from_data()\""]
        align["\"align_index()\nalign_columns()\""]
        store["\"Data.data dict\""]
        get["\"Data.get()\""]
    end

    yf --> YFData
    bn --> BinanceData
    cx --> CCXTData
    al --> AlpacaData
    rng --> GBMData

    YFData --> download
    BinanceData --> download
    CCXTData --> download
    AlpacaData --> download
    GBMData --> download

    download --> from_data
    from_data --> align
    align --> store
    store --> get
```

Sources: [vectorbt/data/base.py:548-595](), [vectorbt/data/custom.py:177-762]()

---

## `DataUpdater`

`DataUpdater` ([vectorbt/data/updater.py:16-154]()) is a thin scheduling wrapper around any `Data` instance. It subclasses `Configured`, so its constructor arguments (including the `Data` object) are stored in the configuration and can be pickled.

### Constructor

```
DataUpdater(data: Data, schedule_manager: Optional[ScheduleManager] = None, **kwargs)
```

If no `ScheduleManager` is provided, one is created automatically.

### Key Methods

| Method | Description |
|---|---|
| `update(**kwargs)` | Calls `self.data.update(**kwargs)`, replaces `self._data` with the result, logs the new index range |
| `update_every(*args, to, tags, in_background, **kwargs)` | Registers `update` with `ScheduleManager.every(...)`, then starts the loop |

`update_every` passes `*args` directly to `ScheduleManager.every()`, so the interval can be expressed as seconds (int), `'minute'`, `'hour'`, etc.

Setting `in_background=True` launches the loop as an asyncio background task, allowing it to run alongside other code (e.g. a Telegram bot). The task can be stopped via `schedule_manager.stop()`.

**Figure 4 — DataUpdater scheduling flow**

```mermaid
sequenceDiagram
    participant user as "User code"
    participant DU as "DataUpdater"
    participant SM as "ScheduleManager"
    participant Data as "Data.update()"

    user->>DU: "update_every(60)"
    DU->>SM: "every(60).do(self.update)"
    SM->>DU: "start()"
    loop "every 60 seconds"
        SM->>DU: "update()"
        DU->>Data: "self.data.update()"
        Data-->>DU: "new Data instance"
        DU->>DU: "self._data = new_data"
    end
```

Sources: [vectorbt/data/updater.py:126-154]()

### Subclassing Pattern

Override `update()` to add pre/post-processing logic. Raise `vbt.CancelledError` (which is `schedule_.CancelledError`) to stop the loop from within the callback:

```python
class MyDataUpdater(vbt.DataUpdater):
    def update(self, count_limit=None):
        super().update()          # triggers Data.update() internally
        self.update_count += 1
        if count_limit is not None and self.update_count >= count_limit:
            raise vbt.CancelledError
```

Sources: [vectorbt/data/updater.py:16-98]()

---

## Settings

The `data` section of `vbt.settings` ([vectorbt/_settings.py]()) provides global defaults consumed by `Data.from_data`:

| Key | Default | Description |
|---|---|---|
| `data.tz_localize` | `None` | Applied to tz-naive index on construction |
| `data.tz_convert` | `None` | Converts index timezone |
| `data.missing_index` | `'nan'` | Index alignment strategy |
| `data.missing_columns` | `'raise'` | Column alignment strategy |
| `data.binance.*` | — | Default Binance client arguments |
| `data.ccxt.*` | — | Default CCXT exchange config |
| `data.alpaca.*` | — | Default Alpaca client arguments |

Sources: [vectorbt/data/base.py:491-503](), [vectorbt/data/custom.py:408-416](), [vectorbt/data/custom.py:640-662]()

---

## Merging Data from Multiple Sources

Symbols from different `Data` instances can be merged by combining their `data` dicts manually and calling `Data.from_data`:

```python
merged = vbt.Data.from_data(vbt.merge_dicts(data1.data, data2.data))
```

`align_index` will union (or intersect) the indices according to the `missing_index` policy. This is documented in [vectorbt/data/base.py:155-177]().

---

## Child Pages

- [Data Sources and Acquisition](#2.1) — Detailed reference for `Data.download()`, `download_symbol()`, `from_data()`, `get()`, and each built-in source class.
- [Data Updating and Scheduling](#2.2) — Detailed reference for `DataUpdater`, `update_every()`, `ScheduleManager` integration, and live-feed patterns.
- [OHLCV Accessors and Plotting](#2.3) — Document `vectorbt.ohlcv_accessors` and `px_accessors`: the `.vbt.ohlcv` accessor, candlestick/OHLC plotting, stats, and Plotly Express integration.

---

