<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 3 Market Data System · fetched 2026-11-19 -->

# Market Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [abupy/FactorBuyBu/ABuFactorBuyWD.py](abupy/FactorBuyBu/ABuFactorBuyWD.py)
- [abupy/FactorSellBu/ABuFactorSellNDay.py](abupy/FactorSellBu/ABuFactorSellNDay.py)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/ABuSymbolPd.py](abupy/MarketBu/ABuSymbolPd.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/__init__.py](abupy/__init__.py)

</details>



## Purpose and Scope

The Market Data System is a foundational component of the Abu Quantitative Trading System that provides unified access to financial market data across different markets, including US stocks, Chinese A-shares, Hong Kong stocks, futures, and cryptocurrencies. This document explains the architecture, components, and usage of the Market Data System, which serves as the data backbone for trading strategies, analysis, and backtesting functions.

For information about how financial symbols are represented, see [Symbol Representation](#3.1). For details on caching mechanisms, see [Data Acquisition and Caching](#3.2).

## System Overview

The Market Data System abstracts the complexities of fetching, processing, and storing financial time series data from multiple sources. It provides a standardized interface that shields other system components from the underlying data source implementation details.

```mermaid
flowchart TD
    A["External Modules"] -->|"make_kl_df()" or "get_price()"| B["ABuSymbolPd"]
    
    B -->|"Validate Symbol"| C["ABuSymbol"]
    B -->|"Request Data"| D["Data Sources"]
    B -->|"Cache Results"| E["ABuDataCache"]
    
    D -->|"BD API"| F1["Baidu Data"]
    D -->|"TX API"| F2["Tencent Data"]
    D -->|"NT API"| F3["NetEase Data"]
    D -->|"SN API"| F4["Sina Data"]
    D -->|"HB API"| F5["HuoBi Data"]
    
    B --> G["Data Processing"]
    G -->|"Clean Data"| G1["Handle Missing Values"]
    G -->|"Calculate Metrics"| G2["Add ATR Indicators"]
    G -->|"Align Dates"| G3["Benchmark Alignment"]
    
    H["ABuBenchmark"] -->|"Define Time Range"| B
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MarketBu/ABuDataFeed.py:1-443](), [abupy/MarketBu/__init__.py:1-45]()

## Key Components

### Data Interface (ABuSymbolPd)

The `ABuSymbolPd` module serves as the main interface for the Market Data System. All other modules that need market data should use `ABuSymbolPd` instead of directly accessing internal data source modules.

Key functions:

- `make_kl_df()`: The primary function to fetch K-line data for a symbol
- `get_price()`: Simplified interface that returns only closing prices
- `_make_kl_df()`: Internal function that handles the actual data acquisition and processing
- `kl_df_dict_parallel()`: Function for parallel data fetching of multiple symbols

```mermaid
classDiagram
    class ABuSymbolPd {
        +make_kl_df(symbol, data_mode, n_folds, start, end, benchmark)
        +get_price(symbol, start_date, end_date)
        +kl_df_dict_parallel(symbols, data_mode, n_folds, start, end, benchmark)
        -_make_kl_df(symbol, data_mode, n_folds, start, end, benchmark, save)
        -_benchmark(df, benchmark, symbol)
        +calc_atr(kline_df)
    }
    
    class Consumers {
        Strategy Components
        Backtest Engine
        Analysis Tools
    }
    
    Consumers --> ABuSymbolPd: Uses
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:37-143](), [abupy/MarketBu/ABuSymbolPd.py:245-308]()

### Data Sources (ABuDataFeed)

The `ABuDataFeed` module contains implementations of various data sources. Each data source implements a standardized interface and handles the specifics of communicating with different financial data providers.

Key data sources:

- `BDApi`: Baidu data for stocks (US, CN, HK)
- `TXApi`: Tencent data for stocks
- `NTApi`: NetEase data for stocks
- `SNUSApi`: Sina data for US stocks
- `SNFuturesApi`: Sina data for Chinese futures
- `SNFuturesGBApi`: Sina data for global futures
- `HBApi`: Cryptocurrency data

All data sources inherit from base market classes and implement a common interface:

```mermaid
classDiagram
    class BaseMarket {
        <<abstract>>
        +kline(n_folds, start, end)
        +minute(n_fold)
    }
    
    class StockBaseMarket {
        +_fix_kline_pd()
    }
    
    class FuturesBaseMarket {
        +_fix_kline_pd()
    }
    
    class TCBaseMarket {
        +_fix_kline_pd()
    }
    
    class SupportMixin {
        +support_market()
    }
    
    BaseMarket <|-- StockBaseMarket
    BaseMarket <|-- FuturesBaseMarket
    BaseMarket <|-- TCBaseMarket
    
    StockBaseMarket <|-- BDApi
    SupportMixin <|-- BDApi
    
    StockBaseMarket <|-- TXApi
    SupportMixin <|-- TXApi
    
    StockBaseMarket <|-- NTApi
    SupportMixin <|-- NTApi
    
    StockBaseMarket <|-- SNUSApi
    SupportMixin <|-- SNUSApi
    
    FuturesBaseMarket <|-- SNFuturesApi
    SupportMixin <|-- SNFuturesApi
    
    FuturesBaseMarket <|-- SNFuturesGBApi
    SupportMixin <|-- SNFuturesGBApi
    
    TCBaseMarket <|-- HBApi
    SupportMixin <|-- HBApi
```

Sources: [abupy/MarketBu/ABuDataFeed.py:85-442]()

### Market Operations (ABuMarket)

The `ABuMarket` module provides utilities for working with market symbols, including:

- Symbol selection and filtering
- Market splitting for parallel processing
- Training/testing data set splitting for model development

Key functions:

- `all_symbol()`: Returns all available symbols for a specific market
- `choice_symbols()`: Randomly selects a subset of symbols from a market
- `split_k_market()`: Splits a market into multiple subsets for parallel processing
- `market_train_test_split()`: Divides market symbols into training and testing sets

Sources: [abupy/MarketBu/ABuMarket.py:74-290]()

### Benchmark System (ABuBenchmark)

The benchmark system provides market indices as reference points for strategy performance comparison. It also enforces time range constraints and ensures consistent data alignment across symbols.

```mermaid
classDiagram
    class AbuBenchmark {
        +benchmark
        +start
        +end
        +n_folds
        +kl_pd
        +__init__(benchmark, start, end, n_folds)
    }
    
    AbuBenchmark --> ABuSymbolPd: Uses make_kl_df
```

Sources: [abupy/TradeBu/ABuBenchmark.py:22-84]()

## Data Flow Process

### Data Acquisition Flow

The following diagram illustrates the sequence of operations when requesting market data:

```mermaid
sequenceDiagram
    participant Strategy as "Strategy Component"
    participant SymbolPd as "ABuSymbolPd"
    participant Symbol as "ABuSymbol"
    participant DataFeed as "ABuDataFeed"
    participant Cache as "ABuDataCache"
    
    Strategy->>SymbolPd: make_kl_df("usTSLA")
    SymbolPd->>Symbol: code_to_symbol("usTSLA")
    Symbol-->>SymbolPd: Symbol object (US, TSLA)
    
    alt Data exists in cache
        SymbolPd->>Cache: Check cache
        Cache-->>SymbolPd: Return cached data
    else Data not in cache
        SymbolPd->>DataFeed: Request data via API
        DataFeed-->>SymbolPd: Raw market data
        SymbolPd->>SymbolPd: Process data (calc_atr, etc.)
        SymbolPd->>Cache: Save to cache
    end
    
    SymbolPd-->>Strategy: Processed DataFrame
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:108-141](), [abupy/MarketBu/ABuSymbolPd.py:245-308]()

### Data Processing and Transformation

Once raw data is acquired from a data source, the Market Data System processes it to ensure consistency:

1. Time range filtering based on start/end parameters
2. Alignment with benchmark time series if provided
3. Handling of missing values and duplicates
4. Calculation of technical indicators like ATR
5. Assignment of sequential key values for each bar

```python
# Example of data processing in _benchmark function
def _benchmark(df, benchmark, symbol):
    """
    Aligns market data with benchmark time series
    """
    # Find intersection of df and benchmark indices
    kl_pd = df.loc[benchmark.kl_pd.index]
    
    # Handle missing values
    kl_pd.volume.fillna(value=0, inplace=True)
    kl_pd.p_change.fillna(value=0, inplace=True)
    kl_pd.close.fillna(method='pad', inplace=True)
    
    # Use close to fill other price columns
    kl_pd.open.fillna(value=kl_pd.close, inplace=True)
    kl_pd.high.fillna(value=kl_pd.close, inplace=True)
    kl_pd.low.fillna(value=kl_pd.close, inplace=True)
    
    # Recalculate date columns
    kl_pd['date'] = [int(ts.date().strftime("%Y%m%d")) for ts in kl_pd.index]
    
    return kl_pd
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:38-105]()

## Parallel Data Acquisition

The Market Data System supports parallel processing to efficiently fetch data for multiple symbols simultaneously. This is implemented through the `kl_df_dict_parallel` function which can use either threads or processes.

```mermaid
flowchart TB
    A["kl_df_dict_parallel(symbols)"] --> B["Split symbols into subgroups"]
    B --> C{"Select parallelization method"}
    
    C -->|"process"| D1["Parallel with ProcessPoolExecutor"]
    C -->|"thread"| D2["Parallel with ThreadPoolExecutor"]
    C -->|"main"| D3["Single-threaded processing"]
    
    D1 --> E["Collect results"]
    D2 --> E
    D3 --> E
    
    E --> F{"save=True?"}
    F -->|"Yes"| G["Batch save to storage"]
    F -->|"No"| H["Return data without saving"]
    G --> H
```

The parallel processing approach is particularly useful when:
- Processing a large number of symbols
- Performing market-wide analysis or screening
- Building panel data for cross-sectional analysis

Sources: [abupy/MarketBu/ABuSymbolPd.py:144-242]()

## Data Structure and Format

The Market Data System standardizes all financial time series into a consistent pandas DataFrame structure with the following columns:

| Column | Description |
|--------|-------------|
| date | Trading date in YYYYMMDD format |
| open | Opening price |
| high | Highest price during the period |
| low | Lowest price during the period |
| close | Closing price |
| volume | Trading volume |
| pre_close | Previous day's closing price |
| p_change | Percentage change from previous day |
| key | Sequential identifier for each bar |
| atr14 | 14-day Average True Range |
| atr21 | 21-day Average True Range |
| date_week | Day of week |

Sources: [abupy/MarketBu/ABuSymbolPd.py:370-386]()

## Integration with Trading Strategies

The Market Data System is directly integrated with trading strategies through factor components. Buy and sell factors consume the market data to generate trading signals:

```mermaid
flowchart LR
    A["ABuSymbolPd.make_kl_df()"] --> B["kl_pd DataFrame"]
    
    B --> C1["ABuFactorBuyBase subclasses"]
    B --> C2["ABuFactorSellBase subclasses"]
    
    C1 --> D1["fit_day() method"]
    C2 --> D2["fit_day() method"]
    
    D1 --> E1["buy_signal = True/False"]
    D2 --> E2["sell_signal = True/False"]
```

Examples of strategies using market data:

1. **N-Day Sell Strategy** (ABuFactorSellNDay): Sells a position after holding for N days
2. **Day Win Rate Buy Strategy** (ABuFactorBuyWD): Buys based on historical win rates for specific days of the week

Sources: [abupy/FactorSellBu/ABuFactorSellNDay.py:1-41](), [abupy/FactorBuyBu/ABuFactorBuyWD.py:1-109]()

## Usage Examples

### Basic Usage

```python
# Import the module
from abupy import ABuSymbolPd

# Get data for a US stock
tsla_df = ABuSymbolPd.make_kl_df('usTSLA', n_folds=2)

# Get data for a Chinese stock with date range
sz_df = ABuSymbolPd.make_kl_df('sz000001', start='2018-01-01', end='2019-01-01')

# Get only price data
aapl_price = ABuSymbolPd.get_price('usAAPL', start_date='2019-01-01', end_date='2020-01-01')
```

### Using Benchmarks

```python
from abupy import AbuBenchmark, ABuSymbolPd

# Create a benchmark (NASDAQ by default for US market)
benchmark = AbuBenchmark(start='2018-01-01', end='2019-01-01')

# Get data aligned with benchmark
aligned_df = ABuSymbolPd.make_kl_df('usTSLA', benchmark=benchmark)
```

### Parallel Data Acquisition

```python
from abupy import ABuSymbolPd

# Define a list of symbols
symbols = ['usTSLA', 'usAAPL', 'usGOOG', 'usAMZN']

# Get data for all symbols in parallel
df_dict = ABuSymbolPd.kl_df_dict_parallel(symbols, n_folds=2, 
                                         start='2018-01-01', 
                                         end='2019-01-01',
                                         how='thread')
```

## Summary

The Market Data System provides a robust foundation for the Abu Quantitative Trading System by:

1. Abstracting away the complexities of different data sources
2. Standardizing market data into a consistent format
3. Handling data cleaning, alignment, and enrichment
4. Supporting parallel processing for efficiency
5. Integrating seamlessly with trading strategies

This architecture allows users to focus on developing trading strategies rather than dealing with the intricacies of data acquisition and processing.

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MarketBu/ABuDataFeed.py:1-443](), [abupy/MarketBu/ABuMarket.py:1-446](), [abupy/TradeBu/ABuBenchmark.py:1-115]()

---

