<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 4 Data Management · fetched 2026-11-13 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/download.rst](docs/source/download.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This document provides an overview of data management in Gym-Trading-Env, covering how market data is acquired, stored, and prepared for use in trading environments. This includes the data acquisition pipeline, data format requirements, and feature engineering workflows.

For detailed information on specific aspects:
- Downloading market data from exchanges: see [4.1](#4.1)
- Required DataFrame structure and data types: see [4.2](#4.2)  
- Creating technical features for observations: see [4.3](#4.3)

For information on using preprocessed data in training environments, see [3](#3).

## Overview

Data management in Gym-Trading-Env is organized around a three-stage pipeline:

1. **Acquisition**: Download OHLCV (Open, High, Low, Close, Volume) data from cryptocurrency exchanges using the async downloader
2. **Storage**: Save raw market data in pickle format for efficient loading
3. **Preprocessing**: Transform raw OHLCV data into feature-rich DataFrames for environment observations

The system is designed for performance and flexibility. The downloader leverages `asyncio` and `ccxt` to fetch data from multiple exchanges concurrently, implementing rate limiting to respect API constraints. Data is stored locally as pandas DataFrames in pickle format, which provides fast serialization and deserialization.

## Data Pipeline Architecture

The following diagram illustrates the complete data flow from exchange APIs to trading environments:

```mermaid
flowchart TB
    subgraph "External Data Sources"
        BINANCE["Binance API"]
        BITFINEX["Bitfinex2 API"]
        HUOBI["Huobi API"]
        CUSTOM["Custom Exchange API"]
    end
    
    subgraph "Acquisition Layer"
        CCXT["ccxt library<br/>async_support"]
        LIMIT_RATES["EXCHANGE_LIMIT_RATES<br/>Rate Limiting Config"]
        DOWNLOAD_FUNC["download()<br/>Entry Point"]
        ASYNC_DOWNLOAD["_download()<br/>Async Coordinator"]
        DOWNLOAD_SYMBOLS["_download_symbols()<br/>Per-Exchange Handler"]
        DOWNLOAD_SYMBOL["_download_symbol()<br/>Single Symbol Handler"]
        OHLCV_FETCH["_ohlcv()<br/>Fetch OHLCV Data"]
    end
    
    subgraph "Storage Layer"
        PKL_FILES[("Pickle Files<br/>.pkl")]
        DATAFRAME["pandas.DataFrame<br/>OHLCV + Timestamps"]
    end
    
    subgraph "Preprocessing Layer"
        LOAD["pd.read_pickle()"]
        FEATURE_ENG["Feature Engineering<br/>Technical Indicators"]
        PROCESSED_DF["Preprocessed DataFrame<br/>with Features"]
    end
    
    subgraph "Consumption Layer"
        TRADING_ENV["TradingEnv"]
        MULTI_ENV["MultiDatasetTradingEnv"]
    end
    
    BINANCE --> CCXT
    BITFINEX --> CCXT
    HUOBI --> CCXT
    CUSTOM --> CCXT
    
    DOWNLOAD_FUNC --> ASYNC_DOWNLOAD
    LIMIT_RATES --> ASYNC_DOWNLOAD
    ASYNC_DOWNLOAD --> DOWNLOAD_SYMBOLS
    DOWNLOAD_SYMBOLS --> CCXT
    DOWNLOAD_SYMBOLS --> DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL --> OHLCV_FETCH
    OHLCV_FETCH --> DATAFRAME
    DATAFRAME --> PKL_FILES
    
    PKL_FILES --> LOAD
    LOAD --> FEATURE_ENG
    FEATURE_ENG --> PROCESSED_DF
    
    PROCESSED_DF --> TRADING_ENV
    PROCESSED_DF --> MULTI_ENV
```

**Data Pipeline Architecture**

Sources: [docs/source/download.rst:1-77](), [src/gym_trading_env/downloader.py:1-106]()

## Downloader Module Structure

The downloader module implements a hierarchical async architecture for efficient parallel data fetching:

```mermaid
graph TB
    subgraph "Public API"
        DOWNLOAD["download()<br/>sync wrapper"]
    end
    
    subgraph "Async Coordination"
        ASYNC_DOWNLOAD["_download()<br/>exchange_names, symbols, timeframe, dir, since, until"]
        DOWNLOAD_SYMBOLS["_download_symbols()<br/>exchange_name, symbols, dir, timeframe"]
    end
    
    subgraph "Data Fetching"
        DOWNLOAD_SYMBOL["_download_symbol()<br/>exchange, symbol, timeframe, since, until, limit, pause_every, pause"]
        OHLCV["_ohlcv()<br/>exchange, symbol, timeframe, limit, step_since, timedelta"]
    end
    
    subgraph "Configuration"
        EXCHANGE_CONFIG["EXCHANGE_LIMIT_RATES<br/>bitfinex2: limit=10000, pause_every=1, pause=3<br/>binance: limit=1000, pause_every=10, pause=1<br/>huobi: limit=1000, pause_every=10, pause=1"]
    end
    
    subgraph "External Dependencies"
        CCXT_LIB["ccxt.async_support"]
        PANDAS["pandas"]
        ASYNCIO["asyncio"]
        NEST_ASYNCIO["nest_asyncio"]
    end
    
    DOWNLOAD --> ASYNCIO
    ASYNCIO --> ASYNC_DOWNLOAD
    ASYNC_DOWNLOAD --> DOWNLOAD_SYMBOLS
    EXCHANGE_CONFIG --> ASYNC_DOWNLOAD
    DOWNLOAD_SYMBOLS --> DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL --> OHLCV
    
    OHLCV --> CCXT_LIB
    DOWNLOAD_SYMBOLS --> PANDAS
    ASYNC_DOWNLOAD --> ASYNCIO
    DOWNLOAD --> NEST_ASYNCIO
    
    OHLCV -.->|"pd.DataFrame"| DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL -.->|"pd.DataFrame"| DOWNLOAD_SYMBOLS
    DOWNLOAD_SYMBOLS -.->|"saves .pkl"| PKL["Pickle Files"]
```

**Downloader Module Component Hierarchy**

Sources: [src/gym_trading_env/downloader.py:1-106]()

### Core Components

| Component | Type | Responsibility | Location |
|-----------|------|----------------|----------|
| `download()` | Function | Public sync API wrapper, calls `asyncio.run()` | [src/gym_trading_env/downloader.py:87-91]() |
| `_download()` | Async Function | Orchestrates parallel downloads across multiple exchanges | [src/gym_trading_env/downloader.py:72-86]() |
| `_download_symbols()` | Async Function | Downloads all symbols for a single exchange | [src/gym_trading_env/downloader.py:63-70]() |
| `_download_symbol()` | Async Function | Downloads single symbol with pagination and rate limiting | [src/gym_trading_env/downloader.py:40-61]() |
| `_ohlcv()` | Async Function | Fetches single OHLCV batch from exchange API | [src/gym_trading_env/downloader.py:30-38]() |
| `EXCHANGE_LIMIT_RATES` | Dict | Rate limiting configuration for supported exchanges | [src/gym_trading_env/downloader.py:12-28]() |

Sources: [src/gym_trading_env/downloader.py:1-106]()

## Data Acquisition Process

The download process operates in multiple concurrent layers:

```mermaid
sequenceDiagram
    participant User
    participant download
    participant _download
    participant _download_symbols
    participant _download_symbol
    participant _ohlcv
    participant Exchange_API
    participant FileSystem
    
    User->>download: download(exchange_names, symbols, timeframe, dir, since, until)
    download->>_download: asyncio.run(_download(...))
    
    par For each exchange
        _download->>_download_symbols: Create task for exchange
        _download_symbols->>Exchange_API: getattr(ccxt, exchange_name)
        
        loop For each symbol
            _download_symbols->>_download_symbol: await _download_symbol(...)
            
            loop Paginate time range
                _download_symbol->>_ohlcv: Create task for time chunk
                Note over _download_symbol: Batch tasks up to pause_every
            end
            
            par Execute batch
                _ohlcv->>Exchange_API: fetch_ohlcv(symbol, timeframe, limit, since)
                Exchange_API-->>_ohlcv: OHLCV data array
                _ohlcv-->>_download_symbol: DataFrame with timestamp_open, OHLCV, date_open, date_close
            end
            
            _download_symbol->>_download_symbol: await asyncio.sleep(pause)
            _download_symbol->>_download_symbol: Concatenate, filter, deduplicate
            _download_symbol-->>_download_symbols: Final DataFrame
            
            _download_symbols->>FileSystem: df.to_pickle(save_file)
        end
    end
    
    _download-->>download: Complete
    download-->>User: Return
```

**Async Download Sequence**

This architecture enables:
- **Parallelism**: Multiple exchanges downloaded concurrently via `asyncio.gather()`
- **Rate Limiting**: Configurable pause intervals via `EXCHANGE_LIMIT_RATES`
- **Pagination**: Large time ranges split into chunks based on exchange `limit`
- **Robustness**: Automatic deduplication and missing data handling

Sources: [src/gym_trading_env/downloader.py:30-91]()

## Data Storage Format

Downloaded data is saved as pandas DataFrames in pickle format with the following naming convention:

```
{dir}/{exchange_name}-{symbol_no_slash}-{timeframe}.pkl
```

Examples:
- `data/binance-BTCUSDT-1h.pkl`
- `data/bitfinex2-ETHUSDT-30m.pkl`
- `data/huobi-BTCUSDT-5m.pkl`

The DataFrame structure after download contains:

| Column | Type | Description |
|--------|------|-------------|
| `date_open` | DatetimeIndex | Opening timestamp (index) |
| `open` | float | Opening price |
| `high` | float | Highest price in period |
| `low` | float | Lowest price in period |
| `close` | float | Closing price |
| `volume` | float | Trading volume |
| `date_close` | datetime | Closing timestamp |

The data is:
- Sorted by `date_open` (ascending)
- Deduplicated
- Filtered to the requested time range
- Free of NaN values

Sources: [src/gym_trading_env/downloader.py:54-60](), [src/gym_trading_env/downloader.py:32-37](), [docs/source/download.rst:28-39]()

## Rate Limiting Configuration

The `EXCHANGE_LIMIT_RATES` dictionary controls download behavior for each exchange:

```python
EXCHANGE_LIMIT_RATES = {
    "bitfinex2": {
        "limit": 10_000,      # Candlesticks per request
        "pause_every": 1,     # Pause after N requests
        "pause": 3            # Pause duration in seconds
    },
    "binance": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1
    },
    "huobi": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1
    }
}
```

These parameters must be tuned according to each exchange's API policies to avoid rate limiting or bans. New exchanges can be added by extending this dictionary with appropriate values.

Sources: [src/gym_trading_env/downloader.py:12-28](), [docs/source/download.rst:47-63]()

## Data Loading and Preprocessing

Once downloaded, data must be loaded and preprocessed before use in trading environments:

```mermaid
flowchart LR
    subgraph "Loading"
        PKL["Pickle File<br/>exchange-SYMBOL-timeframe.pkl"]
        READ["pd.read_pickle()"]
        RAW_DF["Raw DataFrame<br/>OHLCV + dates"]
    end
    
    subgraph "Feature Engineering"
        TECH_IND["Technical Indicators<br/>SMA, RSI, MACD, etc"]
        CUSTOM_FEAT["Custom Features<br/>Domain-specific"]
        PROCESSED["Processed DataFrame<br/>OHLCV + features"]
    end
    
    subgraph "Environment Input"
        ENV_DF["Environment df<br/>parameter"]
        OBSERVATION["Observation Space<br/>selected features"]
    end
    
    PKL --> READ
    READ --> RAW_DF
    RAW_DF --> TECH_IND
    RAW_DF --> CUSTOM_FEAT
    TECH_IND --> PROCESSED
    CUSTOM_FEAT --> PROCESSED
    PROCESSED --> ENV_DF
    ENV_DF --> OBSERVATION
```

**Data Transformation Pipeline**

The raw OHLCV data typically requires feature engineering to create informative observations for RL agents. This preprocessing step is performed by the user before passing data to the environment.

For detailed guidance on creating features, see [4.3](#4.3).
For DataFrame format requirements, see [4.2](#4.2).

Sources: [docs/source/download.rst:39]()

## Platform Compatibility

The downloader handles platform-specific event loop configurations:

| Platform | Configuration | Purpose |
|----------|---------------|---------|
| All | `nest_asyncio.apply()` | Enable nested event loops for Jupyter notebooks |
| Windows | `asyncio.WindowsSelectorEventLoopPolicy()` | Compatibility with Windows async implementation |

Sources: [src/gym_trading_env/downloader.py:6-10]()

## Integration with Multi-Dataset Training

The data management system integrates with the multi-dataset training feature to prevent overfitting:

```mermaid
flowchart TB
    subgraph "Downloaded Data"
        BIN_BTC["binance-BTCUSDT-1h.pkl"]
        BIT_BTC["bitfinex2-BTCUSDT-1h.pkl"]
        HUO_BTC["huobi-BTCUSDT-1h.pkl"]
        BIN_ETH["binance-ETHUSDT-1h.pkl"]
        BIT_ETH["bitfinex2-ETHUSDT-1h.pkl"]
        HUO_ETH["huobi-ETHUSDT-1h.pkl"]
    end
    
    subgraph "Preprocessing"
        PREPROCESS_BIN["Feature Engineering<br/>Binance Data"]
        PREPROCESS_BIT["Feature Engineering<br/>Bitfinex Data"]
        PREPROCESS_HUO["Feature Engineering<br/>Huobi Data"]
    end
    
    subgraph "Environment"
        MULTI_ENV["MultiDatasetTradingEnv<br/>dataset_list parameter"]
        ROTATION["Random Dataset Selection<br/>per episode"]
    end
    
    BIN_BTC --> PREPROCESS_BIN
    BIN_ETH --> PREPROCESS_BIN
    BIT_BTC --> PREPROCESS_BIT
    BIT_ETH --> PREPROCESS_BIT
    HUO_BTC --> PREPROCESS_HUO
    HUO_ETH --> PREPROCESS_HUO
    
    PREPROCESS_BIN --> MULTI_ENV
    PREPROCESS_BIT --> MULTI_ENV
    PREPROCESS_HUO --> MULTI_ENV
    
    MULTI_ENV --> ROTATION
```

**Multi-Dataset Data Flow**

By downloading data from multiple exchanges or symbols, users can create diverse training datasets. The `MultiDatasetTradingEnv` then randomly selects from these datasets each episode to improve generalization.

For details on multi-dataset training, see [3.2](#3.2) and [6.1](#6.1).

Sources: [docs/source/download.rst:12-27]()

## Key Design Decisions

The data management system reflects several architectural choices:

1. **Pickle Format**: Fast serialization/deserialization compared to CSV, preserves pandas data types
2. **Async Architecture**: Concurrent downloads drastically reduce acquisition time for multiple datasets
3. **Local Storage**: Data persisted locally rather than fetched on-demand for reproducibility and speed
4. **Decoupled Preprocessing**: Feature engineering separated from download to allow experimentation
5. **Rate Limiting**: Built-in respect for API limits prevents bans and ensures long-term usability

These decisions prioritize performance (async downloads, pickle storage), flexibility (decoupled preprocessing), and reliability (rate limiting, local caching).

Sources: [src/gym_trading_env/downloader.py:1-106](), [docs/source/download.rst:1-77]()

---

