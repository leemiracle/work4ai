<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 2 Data Layer · fetched 2026-11-13 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/FinRL_PaperTrading_Demo_refactored.py](examples/FinRL_PaperTrading_Demo_refactored.py)
- [examples/Stock_NeurIPS2018_1_Data.ipynb](examples/Stock_NeurIPS2018_1_Data.ipynb)
- [finrl/agents/stablebaselines3/models.py](finrl/agents/stablebaselines3/models.py)
- [finrl/meta/data_processor.py](finrl/meta/data_processor.py)
- [finrl/meta/data_processors/processor_alpaca.py](finrl/meta/data_processors/processor_alpaca.py)
- [finrl/meta/data_processors/processor_sinopac.py](finrl/meta/data_processors/processor_sinopac.py)
- [finrl/meta/data_processors/processor_wrds.py](finrl/meta/data_processors/processor_wrds.py)
- [finrl/meta/data_processors/processor_yahoofinance.py](finrl/meta/data_processors/processor_yahoofinance.py)
- [finrl/meta/paper_trading/common.py](finrl/meta/paper_trading/common.py)
- [finrl/meta/preprocessor/tusharedownloader.py](finrl/meta/preprocessor/tusharedownloader.py)
- [finrl/meta/preprocessor/yahoodownloader.py](finrl/meta/preprocessor/yahoodownloader.py)
- [unit_tests/preprocessors/test_yahoodownloader.py](unit_tests/preprocessors/test_yahoodownloader.py)

</details>



The Data Layer is the foundational component of FinRL's three-layer architecture, responsible for data acquisition, processing, and feature engineering. It provides a unified interface for accessing multiple financial data providers and converting raw market data into ML-ready formats that feed into the Environment Layer.

The Data Layer encompasses three main components:
- **Data Acquisition**: Interfaces to external financial data sources and APIs
- **Data Processing**: Cleaning, validation, and standardization of raw market data  
- **Feature Engineering**: Technical indicators, turbulence calculation, and array conversion

For information about how the Data Layer integrates with the broader system, see [System Architecture](1.1). For environment-specific data handling, see [Environment Layer](3).

## Supported Data Sources

FinRL supports multiple financial data providers through dedicated processor classes:

| Data Source | Processor Class | Primary Use Case | Market Coverage |
|-------------|-----------------|------------------|-----------------|
| Yahoo Finance | `YahooFinanceProcessor` | Historical stock data | Global markets |
| Alpaca | `AlpacaProcessor` | US stock data and trading | US equities |
| WRDS | `WrdsProcessor` | High-frequency tick data | US equities |
| Sinopac | `SinopacProcessor` | Taiwan market data | Taiwan stocks |
| Tushare | `TushareDownloader` | Chinese market data | China A-shares |

## Data Processor Architecture

The data processing system uses a factory pattern with `DataProcessor` as the unified interface for integrated processors, plus standalone processors for specialized markets:

**DataProcessor Factory Pattern**
```mermaid
graph TB
    subgraph "Client_Code"
        CLIENT["Client Application"]
    end
    
    subgraph "Factory_Layer"
        DP["DataProcessor"]
        INIT["__init__(data_source)"]
    end
    
    subgraph "Integrated_Processors"
        YFP["YahooFinanceProcessor"]
        AP["AlpacaProcessor"]  
        WP["WrdsProcessor"]
    end
    
    subgraph "External_APIs"
        YF["yfinance API"]
        ALPACA["alpaca.data API"]
        WRDS["wrds.Connection()"]
    end
    
    CLIENT --> DP
    DP --> INIT
    INIT -->|"data_source='yahoofinance'"| YFP
    INIT -->|"data_source='alpaca'"| AP
    INIT -->|"data_source='wrds'"| WP
    
    YFP --> YF
    AP --> ALPACA
    WP --> WRDS
```

**Standalone Processors**
```mermaid
graph TB
    subgraph "Direct_Usage"
        CLIENT2["Client Application"]
    end
    
    subgraph "Standalone_Processors"
        SP["SinopacProcessor"]
        TD["TushareDownloader"]
        YD["YahooDownloader"]
    end
    
    subgraph "External_APIs"
        SINO["shioaji.Shioaji()"]
        TS["tushare.get_hist_data()"]
        YF2["yfinance.download()"]
    end
    
    CLIENT2 --> SP
    CLIENT2 --> TD
    CLIENT2 --> YD
    SP --> SINO
    TD --> TS
    YD --> YF2
```

**Sources:** [finrl/meta/data_processor.py:13-32](), [finrl/meta/data_processors/processor_sinopac.py:14-29](), [finrl/meta/preprocessor/tusharedownloader.py:12-46](), [finrl/meta/preprocessor/yahoodownloader.py:11-35]()

## Data Processing Pipeline

Each data processor implements a standard pipeline for transforming raw market data into ML-ready formats:

```mermaid
graph LR
    subgraph "Raw Data Acquisition"
        API["External API"]
        DOWN["download_data()"]
    end
    
    subgraph "Data Cleaning"
        CLEAN["clean_data()"]
        FILL["Fill missing values"]
        ALIGN["Align timestamps"]
    end
    
    subgraph "Feature Engineering"
        TECH["add_technical_indicator()"]
        TURB["add_turbulence()"]
        VIX["add_vix()"]
    end
    
    subgraph "Array Conversion"
        ARRAY["df_to_array()"]
        PRICE["price_array"]
        TECH_ARR["tech_array"]
        TURB_ARR["turbulence_array"]
    end
    
    API --> DOWN
    DOWN --> CLEAN
    CLEAN --> FILL
    FILL --> ALIGN
    ALIGN --> TECH
    TECH --> TURB
    TURB --> VIX
    VIX --> ARRAY
    ARRAY --> PRICE
    ARRAY --> TECH_ARR
    ARRAY --> TURB_ARR
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:222-272](), [finrl/meta/data_processors/processor_alpaca.py:41-134](), [finrl/meta/data_processors/processor_wrds.py:20-100]()

## Yahoo Finance Integration

The `YahooFinanceProcessor` provides comprehensive Yahoo Finance data access:

### Core Methods

- `download_data()` - Fetches historical OHLCV data using yfinance
- `clean_data()` - Handles missing values and timestamp alignment
- `add_technical_indicator()` - Calculates technical indicators using stockstats
- `add_turbulence()` - Computes market turbulence index
- `add_vix()` - Integrates VIX volatility data
- `fetch_latest_data()` - Gets real-time market data

### Time Interval Support

The processor supports multiple time intervals with automatic conversion:

```python
# Supported intervals: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
time_interval = processor.convert_interval("1Min")  # converts to "1m"
```

### Web Scraping Capability

The `YahooFinanceProcessor` includes advanced web scraping using Selenium for cases where the yfinance API is insufficient:

```python
# Web scraping methods for historical data
df = processor.scrap_data(stock_names, start_date, end_date)
period1 = processor.date_to_unix(start_date)
df = processor.fetch_stock_data(stock_name, period1, period2)
```

The scraping implementation uses Chrome WebDriver with headless mode and handles popups automatically. Data is extracted using BeautifulSoup and converted to the standard OHLCV format.

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:157-178](), [finrl/meta/data_processors/processor_yahoofinance.py:71-155](), [finrl/meta/data_processors/processor_yahoofinance.py:182-220]()

## Alpaca Integration

The `AlpacaProcessor` provides US equity data and trading capabilities:

### Authentication Setup

```python
processor = AlpacaProcessor(
    API_KEY="your_key",
    API_SECRET="your_secret", 
    API_BASE_URL="https://paper-api.alpaca.markets"
)
```

### Concurrent Data Fetching

The `AlpacaProcessor` uses `ThreadPoolExecutor` for efficient multi-ticker data retrieval:

```python
# Concurrent fetching with thread pool  
with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(self._fetch_data_for_ticker, ticker, start_date, end_date, time_interval)
              for ticker in ticker_list]
```

### Real-time Data Support

The processor includes methods for live trading data using the Alpaca `StockHistoricalDataClient`:

- `fetch_latest_data()` - Gets most recent market data with configurable limit
- `clean_individual_ticker()` - Processes individual ticker data streams  
- `_fetch_data_for_ticker()` - Core data fetching method using `StockBarsRequest`

**Sources:** [finrl/meta/data_processors/processor_alpaca.py:20-28](), [finrl/meta/data_processors/processor_alpaca.py:64-76](), [finrl/meta/data_processors/processor_alpaca.py:411-534](), [finrl/meta/data_processors/processor_alpaca.py:30-39]()

## WRDS High-Frequency Data

The `WrdsProcessor` handles high-frequency tick data from WRDS:

### Database Connection

```python
processor = WrdsProcessor(if_offline=False)
# Establishes wrds.Connection() to WRDS database
```

### Tick Data Processing  

The `WrdsProcessor` converts raw tick data to OHLCV format using pandas resampling:

```python
# Preprocessing tick data to OHLCV
dataset = processor.preprocess_to_ohlcv(dataset, time_interval="60S")
# Uses resample().ohlc() for price data and .agg({"size": "sum"}) for volume
```

### Data Filtering

Supports filtering by share volume and trading hours with SQL queries:

```python
# Filter trades by minimum share volume and trading hours
data = processor.download_data(filter_shares=100)
# SQL: "where time_m between '9:30:00' and '16:00:00' and size > %(num_shares)s"
```

**Sources:** [finrl/meta/data_processors/processor_wrds.py:15-19](), [finrl/meta/data_processors/processor_wrds.py:102-132](), [finrl/meta/data_processors/processor_wrds.py:44-66](), [finrl/meta/data_processors/processor_wrds.py:52-60]()

## Technical Indicator Integration

All processors support technical indicator calculation through consistent interfaces:

### Common Technical Indicators

- `macd` - Moving Average Convergence Divergence
- `boll_ub`, `boll_lb` - Bollinger Bands
- `rsi_30` - Relative Strength Index
- `close_30_sma`, `close_60_sma` - Simple Moving Averages
- `dx_30` - Directional Movement Index

### Implementation Pattern

```python
# Standard technical indicator addition across processors
df = processor.add_technical_indicator(df, tech_indicator_list)
```

**Library Usage by Processor:**
- `YahooFinanceProcessor`, `AlpacaProcessor`, `WrdsProcessor`: Use `stockstats.StockDataFrame` 
- `SinopacProcessor`: Uses `talib.abstract` for all available TA-Lib indicators
- `YahooDownloader`: Standalone, no technical indicators

**Example SinopacProcessor Pattern:**
```python
# Uses all available TA-Lib functions
tech_indicator_list = talib.get_functions()
indicator_function = getattr(talib.abstract, indicator)
result = indicator_function(df)
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:376-411](), [finrl/meta/data_processors/processor_alpaca.py:222-286](), [finrl/meta/data_processors/processor_sinopac.py:91-143](), [finrl/meta/data_processors/processor_sinopac.py:94-127]()

## Turbulence Index Calculation

The turbulence index measures market instability and is calculated consistently across processors:

### Calculation Method

```python
def calculate_turbulence(self, data, time_period=252):
    # Creates price pivot table
    df_price_pivot = data.pivot(index="timestamp", columns="tic", values="close")
    # Calculates returns
    df_price_pivot = df_price_pivot.pct_change()
    # Computes turbulence using covariance matrix
    turbulence_temp = current_temp.values.dot(np.linalg.pinv(cov_temp)).dot(current_temp.values.T)
```

### Usage in Risk Management

The turbulence index is used for:
- Market volatility assessment
- Risk threshold determination
- Trading strategy adjustment

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:433-481](), [finrl/meta/data_processors/processor_alpaca.py:314-363](), [finrl/meta/data_processors/processor_wrds.py:247-293]()

## Data Array Conversion

The final step converts processed DataFrames to numpy arrays for ML model consumption:

### Array Output Structure

```python
def df_to_array(self, df, tech_indicator_list, if_vix):
    # Returns three arrays:
    # 1. price_array: Close prices for all tickers
    # 2. tech_array: Technical indicators for all tickers  
    # 3. turbulence_array: VIX or turbulence values
    return price_array, tech_array, turbulence_array
```

### Array Stacking

Data is horizontally stacked by ticker to create unified feature matrices:

```python
# Stack data across tickers
price_array = np.hstack([price_array, df[df.tic == tic][["close"]].values])
tech_array = np.hstack([tech_array, df[df.tic == tic][tech_indicator_list].values])
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:497-520](), [finrl/meta/data_processors/processor_alpaca.py:377-398](), [finrl/meta/data_processor.py:78-87]()

## Configuration and Usage

### DataProcessor Factory Usage

```python
# Initialize processor for specific data source
processor = DataProcessor(
    data_source="alpaca",
    API_KEY="your_key",
    API_SECRET="your_secret", 
    API_BASE_URL="https://paper-api.alpaca.markets"
)

# Standard workflow - all methods delegate to underlying processor
df = processor.download_data(ticker_list, start_date, end_date, time_interval)
df = processor.clean_data(df)
df = processor.add_technical_indicator(df, tech_indicator_list)
df = processor.add_turbulence(df)
df = processor.add_vix(df)
price_array, tech_array, turbulence_array = processor.df_to_array(df, if_vix=True)
```

### Standalone Processor Usage

```python
# Direct usage for specialized markets
downloader = YahooDownloader(start_date, end_date, ticker_list)
df = downloader.fetch_data(proxy=None, auto_adjust=False)

# Or for Taiwan market
processor = SinopacProcessor(API_KEY=key, API_SECRET=secret)
df = processor.download_data()
```

### Error Handling

The processors include comprehensive error handling for API failures, missing data, and network issues:

```python
try:
    data = self.db.raw_sql(query, params=parm)
    if_empty = False
except BaseException:
    print("Data for date: " + date + " error") 
    if_empty = True
```

**Sources:** [finrl/meta/data_processor.py:13-87](), [finrl/meta/data_processors/processor_wrds.py:63-66](), [finrl/meta/data_processors/processor_yahoofinance.py:166-173]()

---

