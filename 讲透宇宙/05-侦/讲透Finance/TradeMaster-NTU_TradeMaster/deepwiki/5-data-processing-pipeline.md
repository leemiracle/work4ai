<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 5 Data Processing Pipeline · fetched 2026-11-12 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/data_preprocessor/yahoofinance/dj30.py](configs/_base_/data_preprocessor/yahoofinance/dj30.py)
- [configs/_base_/datasets/algorithmic_trading/FX.py](configs/_base_/datasets/algorithmic_trading/FX.py)
- [configs/data_preprocessor/yahoofinance/dj30.py](configs/data_preprocessor/yahoofinance/dj30.py)
- [configs/data_preprocessor/yahoofinance/sp500.py](configs/data_preprocessor/yahoofinance/sp500.py)
- [configs/data_preprocessor/yahoofinance/sse50.py](configs/data_preprocessor/yahoofinance/sse50.py)
- [tools/data_preprocessor/yahoofinance/dj30.py](tools/data_preprocessor/yahoofinance/dj30.py)
- [tools/data_preprocessor/yahoofinance/sp500.py](tools/data_preprocessor/yahoofinance/sp500.py)
- [tools/data_preprocessor/yahoofinance/sse50.py](tools/data_preprocessor/yahoofinance/sse50.py)
- [trademaster/collector/helper/celery_app.py](trademaster/collector/helper/celery_app.py)
- [trademaster/collector/helper/celery_config.py](trademaster/collector/helper/celery_config.py)
- [trademaster/collector/helper/pika_connection.py](trademaster/collector/helper/pika_connection.py)
- [trademaster/collector/helper/run_celery.py](trademaster/collector/helper/run_celery.py)
- [trademaster/collector/helper/websocket_consumer.py](trademaster/collector/helper/websocket_consumer.py)
- [trademaster/collector/helper/websocket_producer.py](trademaster/collector/helper/websocket_producer.py)
- [trademaster/preprocessor/__init__.py](trademaster/preprocessor/__init__.py)
- [trademaster/preprocessor/yfinance_preprocessor/processor.py](trademaster/preprocessor/yfinance_preprocessor/processor.py)

</details>



This page documents the data processing pipeline in the TradeMaster framework, covering the collection, preprocessing, and feature engineering of market data for use in quantitative trading models. The pipeline plays a critical role in preparing high-quality data inputs for the trading environments and reinforcement learning agents.

For information about the market dynamics modeling system that utilizes processed data, see [Market Dynamics Modeling System](#2).

## Pipeline Overview

The TradeMaster data processing pipeline transforms raw financial data from multiple sources into feature-rich datasets suitable for training and evaluating reinforcement learning trading agents.

```mermaid
flowchart TD
    subgraph "Data Sources"
        A1["Yahoo Finance API"]
        A2["Binance WebSocket"]
        A3["Custom CSV Files"]
    end

    subgraph "Data Collection"
        B1["YfinancePreprocessor"]
        B2["WebSocket Producer"]
        B3["Data Loader"]
    end

    subgraph "Data Preprocessing"
        C1["Data Cleaning"]
        C2["Missing Value Handling"]
        C3["Data Standardization"]
    end

    subgraph "Feature Engineering"
        D1["Basic Price Features"]
        D2["Technical Indicators"]
        D3["Alpha158 Features"]
    end

    subgraph "Data Splitting"
        E1["Train Dataset"]
        E2["Validation Dataset"]
        E3["Test Dataset"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    
    C3 --> D1
    C3 --> D2
    C3 --> D3
    
    D1 --> E1 & E2 & E3
    D2 --> E1 & E2 & E3
    D3 --> E1 & E2 & E3
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:18-36](), [trademaster/collector/helper/websocket_producer.py:1-16]()

## Data Collection Mechanisms

TradeMaster supports multiple data collection mechanisms to handle different data sources and trading frequencies.

### Yahoo Finance Data Collection

The Yahoo Finance preprocessor uses the `yfinance` Python library to collect historical stock price data. It supports configuration of:
- Ticker symbols
- Date ranges
- Types of technical indicators to generate

```python
# Example configuration for Yahoo Finance data collection
data = dict(
    type="YfinancePreprocessor",
    data_path="workdir/dj30",
    train_path="workdir/dj30/train.csv",
    valid_path="workdir/dj30/valid.csv",
    test_path="workdir/dj30/test.csv",
    start_date="2000-01-01",
    end_date="2019-01-01",
    train_valid_test_portion=[0.8, 0.1, 0.1],
    indicator='alpha158_novolume',
    tickers=["AAPL", "MSFT", "JPM", /* other tickers */],
)
```

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:6-49](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:38-49]()

### Real-time Data Collection

TradeMaster implements a WebSocket-based real-time data collection system for high-frequency trading applications, primarily focused on cryptocurrency markets through Binance.

```mermaid
flowchart TD
    subgraph "Binance WebSocket API"
        A["wss://stream.binance.com:9443"]
    end

    subgraph "Data Collection System"
        B["WebSocketApp"]
        C["Data Processor"]
        D["Message Queue\n(RabbitMQ)"]
    end

    subgraph "Data Consumers"
        E["Celery Workers"]
        F["High-Frequency Trading Environment"]
    end

    A --"Orderbook Data\nKline Data"--> B
    B --"Raw JSON"--> C
    C --"Processed Data"--> D
    D --> E
    E --> F
```

The WebSocket producer:
1. Establishes connection to Binance WebSocket API
2. Processes orderbook and kline (candlestick) data
3. Combines synchronized data points
4. Publishes to RabbitMQ for consumption by trading agents

Sources: [trademaster/collector/helper/websocket_producer.py:8-103](), [trademaster/collector/helper/pika_connection.py:1-27]()

## Data Preprocessing

After collection, raw financial data undergoes several preprocessing steps to ensure quality and consistency.

### Data Cleaning

The preprocessing pipeline includes several data cleaning operations:
- Removing stocks with missing data
- Handling date alignment across multiple instruments
- Normalizing column names
- Removing duplicates

```python
# Example of the cleaning process for Yahoo Finance data
def clean_data(self):
    # Find tickers that exist for all dates
    initial_ticker_list = self.df[self.df.index == self.df.index.unique()[0]]["ticker"].values.tolist()
    initial_ticker_list = set(initial_ticker_list)
    for index in tqdm(self.df.index.unique()):
        ticker_list = self.df[self.df.index == index]["ticker"].values.tolist()
        ticker_list = set(ticker_list)
        initial_ticker_list = initial_ticker_list & ticker_list
    
    # Filter and reformat the dataframe
    # ...
    return df
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:51-76]()

### Missing Value Handling

Missing values are handled through:
- Forward filling (using the last known value)
- Backward filling (using the next known value) when forward filling is not possible
- For more complex imputation methods, see [Missing Value Imputation](#5.3)

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:113-114](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:279-280]()

## Feature Engineering

The TradeMaster framework provides comprehensive feature engineering capabilities, generating technical indicators from raw price data.

### Basic Price Features

Basic price features include:
- Normalized open, high, low, close prices
- Price ratios between different points
- Simple moving averages

```python
# Examples of basic feature creation
self.df["zopen"] = self.df["open"] / self.df["close"] - 1
self.df["zhigh"] = self.df["high"] / self.df["close"] - 1
self.df["zlow"] = self.df["low"] / self.df["close"] - 1
self.df["zadjcp"] = self.df["adjclose"] / self.df["close"] - 1
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:79-116]()

### Advanced Technical Indicators

TradeMaster implements Microsoft's Qlib Alpha158 technical indicators (with and without volume-related features). These indicators include:

| Indicator Category | Examples | Description |
|-------------------|----------|-------------|
| Price Signals | KMID, KLEN, KMID2 | Price relationship indicators |
| Trend Indicators | MA5, MA10, MA20, MA30, MA60 | Moving averages with different windows |
| Momentum Indicators | RSV5, RSV10, RSV20 | Price position between resistance levels |
| Volatility Indicators | STD5, STD10, STD20 | Standard deviation of price |
| Volume Indicators | VMA5, VMA10, VMA20 | Volume moving averages |
| Pattern Recognition | IMAX, IMIN, IMXD | Indicators for trend pattern recognition |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:147-275](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:314-481]()

```mermaid
flowchart TB
    subgraph "Raw Price Data"
        A["OHLCV Data"]
    end

    subgraph "Feature Engineering Process"
        B["Basic Normalization"]
        C["Simple Moving Averages"]
        
        subgraph "Alpha158 Features" 
            D1["Price-Based\nIndicators"]
            D2["Trend\nIndicators"]
            D3["Momentum\nIndicators"]
            D4["Volatility\nIndicators"]
            D5["Volume\nIndicators"]
        end
        
        E["Feature Selection"]
    end

    subgraph "Final Dataset"
        F["Feature-Rich\nDataset"]
    end

    A --> B
    B --> C
    C --> D1 & D2 & D3 & D4 & D5
    D1 & D2 & D3 & D4 & D5 --> E
    E --> F
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-482]()

### Key Technical Indicators Implementation

Below are the key categories of technical indicators implemented in TradeMaster:

1. **Candlestick Pattern Indicators**:
   - `KMID`: (Close + Open) / Open
   - `KLEN`: (High - Low) / Open
   - `KSFT`: (2×Close - High - Low) / Open

2. **Price Trend Indicators**:
   - `MA`: Simple Moving Averages (various windows)
   - `ROC`: Rate of Change
   - `BETA`: Linear regression slope of price

3. **Momentum Indicators**:
   - `RSV`: Price position relative to high/low range
   - `CNTP/CNTN`: Percentage of up/down days
   - `SUMP/SUMN`: Similar to Relative Strength Index (RSI)

4. **Volatility Indicators**:
   - `STD`: Standard deviation of price
   - `MAX/MIN`: Maximum/minimum price in window
   - `QTLU/QTLD`: Quantile-based resistance levels

5. **Cycle Indicators**:
   - `IMAX/IMIN`: Days since high/low (Aroon indicator components)
   - `IMXD`: Momentum direction indicator

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:327-448]()

## Data Splitting

TradeMaster implements time-based splitting for financial datasets, respecting the temporal nature of market data:

```mermaid
flowchart LR
    subgraph "Time Series Data"
        A["Full Dataset\n(2000-01-01 to 2019-01-01)"]
    end
    
    A --> B["Training Set\n(80%)"]
    A --> C["Validation Set\n(10%)"]
    A --> D["Test Set\n(10%)"]
    
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

The splitting procedure:
1. Calculates date ranges based on configured proportions
2. Creates chronologically sequential train, validation, and test sets
3. Ensures no data leakage between sets

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:492-541]()

## Configuration System

TradeMaster uses a flexible configuration system for data preprocessing. Configuration files define:

- Data source parameters
- Preprocessing steps
- Feature engineering options
- Data splitting ratios

Example configuration file structure:
```python
_base_ = [
    "../../_base_/data_preprocessor/yahoofinance/dj30.py",
]

data = dict(
    type="YfinancePreprocessor",
    data_path="workdir/dj30",
    train_path="workdir/dj30/train.csv",
    valid_path="workdir/dj30/valid.csv",
    test_path="workdir/dj30/test.csv",
    start_date="2000-01-01",
    end_date="2019-01-01",
    train_valid_test_portion=[0.8, 0.1, 0.1],
    indicator='alpha158_novolume',  # Options: 'basic', 'alpha158_novolume', 'alpha158'
    tickers=[
        "AAPL", "MSFT", "JPM", /* other tickers */
    ],
)
```

To run the data preprocessor, use the corresponding tool script:
```bash
python tools/data_preprocessor/yahoofinance/dj30.py --config configs/data_preprocessor/yahoofinance/dj30.py
```

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:1-49](), [tools/data_preprocessor/yahoofinance/dj30.py:25-34]()

## End-to-End Processing Flow

The complete data processing pipeline executes the following steps:

```mermaid
sequenceDiagram
    participant Config as "Configuration Files"
    participant Builder as "Preprocessor Builder"
    participant YFProcessor as "YahooFinance Preprocessor"
    participant DataCleaner as "Data Cleaning Modules"
    participant FeatureEng as "Feature Engineering"
    participant FileSys as "File System"
    
    Config->>Builder: Load configuration
    Builder->>YFProcessor: Create preprocessor instance
    YFProcessor->>YFProcessor: Download data from Yahoo Finance
    Note over YFProcessor: download_data()
    
    YFProcessor->>DataCleaner: Clean downloaded data
    Note over DataCleaner: clean_data()
    
    DataCleaner->>YFProcessor: Return cleaned data
    
    YFProcessor->>FeatureEng: Generate features
    Note over FeatureEng: make_feature() or make_alpha() or make_alpha158()
    
    FeatureEng->>YFProcessor: Return featured data
    
    YFProcessor->>YFProcessor: Split into train/valid/test
    Note over YFProcessor: split()
    
    YFProcessor->>FileSys: Save processed datasets
    Note over FileSys: CSV files in configured paths
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:543-579](), [tools/data_preprocessor/yahoofinance/dj30.py:25-35]()

## Conclusion

The data processing pipeline in TradeMaster provides a robust framework for collecting, preprocessing, and engineering features from financial data. It supports multiple data sources and includes extensive feature engineering capabilities, particularly the implementation of Microsoft's Qlib Alpha158 technical indicators. The configuration-driven approach allows flexibility in specifying data sources, processing steps, and output formats.

For information on collecting and processing additional data types, see [Data Collection](#5.1). For details on advanced feature engineering techniques, see [Feature Engineering](#5.2).

---

