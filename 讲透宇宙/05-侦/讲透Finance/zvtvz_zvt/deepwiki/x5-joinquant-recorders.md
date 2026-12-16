<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page JoinQuant Recorders · fetched 2026-11-12 -->

# JoinQuant Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [init_env.sh](init_env.sh)
- [tests/recorders/joinquant/test_quote_recorder.py](tests/recorders/joinquant/test_quote_recorder.py)

</details>



## Overview

This document details the recorders specific to the JoinQuant data provider within the ZVT (Zhou Variable Trading) framework. JoinQuant recorders are responsible for fetching financial data from the JoinQuant platform and storing it in the ZVT database system. These recorders are a crucial part of the data acquisition pipeline in ZVT, specifically designed to interface with the JoinQuant API.

For information about other data provider recorders, see [Eastmoney Recorders](#2.3.1), [JQKA Recorders](#2.3.3), or [QMT Recorders](#2.3.4). For a general overview of the recorder system, see [Data Recorders](#2.3).

## JoinQuant Integration in ZVT

JoinQuant is a popular Chinese quantitative trading platform that provides comprehensive financial data. The ZVT framework leverages this data source through a set of specialized recorders that fetch different types of financial information.

```mermaid
flowchart TD
    subgraph "JoinQuant Data Source"
        JQApi["JoinQuant API"]
        StockData["Stock Data"]
        KData["K-line Data"]
        FinancialData["Financial Statements"]
        ValuationData["Valuation Data"]
    end

    subgraph "ZVT JoinQuant Recorders"
        JqChinaStockKdataRecorder["JqChinaStockKdataRecorder"]
        JqChinaStockListRecorder["JqChinaStockListRecorder"]
        JqChinaStockBalanceSheetRecorder["JqChinaStockBalanceSheetRecorder"]
        JqChinaStockIncomeStatementRecorder["JqChinaStockIncomeStatementRecorder"]
        JqChinaStockValuationRecorder["JqChinaStockValuationRecorder"]
    end

    subgraph "ZVT Database"
        StockMetaDB[("Stock Metadata DB")]
        KDataDB[("K-line Data DB")]
        FinancialDB[("Financial Data DB")]
        ValuationDB[("Valuation Data DB")]
    end

    JQApi --> StockData & KData & FinancialData & ValuationData
    
    StockData --> JqChinaStockListRecorder
    KData --> JqChinaStockKdataRecorder
    FinancialData --> JqChinaStockBalanceSheetRecorder & JqChinaStockIncomeStatementRecorder
    ValuationData --> JqChinaStockValuationRecorder
    
    JqChinaStockListRecorder --> StockMetaDB
    JqChinaStockKdataRecorder --> KDataDB
    JqChinaStockBalanceSheetRecorder & JqChinaStockIncomeStatementRecorder --> FinancialDB
    JqChinaStockValuationRecorder --> ValuationDB
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py]()

## JqChinaStockKdataRecorder

The `JqChinaStockKdataRecorder` is the primary class for recording stock price data (K-line data) from JoinQuant. This recorder supports various time intervals and adjustment types.

### Features and Capabilities

- Records K-line data (price and volume information) for Chinese stocks
- Supports multiple time intervals: 5 minutes, 1 hour, 1 day, 1 week, 1 month
- Supports different adjustment types (e.g., hfq - forward adjustment)
- Can fetch historical data based on specified start and end dates
- Supports real-time data recording option

### Usage Example

The `JqChinaStockKdataRecorder` can be configured with different parameters to fetch data at various granularities:

```python
# Example for daily data recording
recorder = JqChinaStockKdataRecorder(
    codes=["000338"], 
    sleeping_time=0, 
    level=IntervalLevel.LEVEL_1DAY, 
    real_time=False
)
recorder.run()

# Example for hourly data with specific start date
recorder = JqChinaStockKdataRecorder(
    codes=["000338"],
    sleeping_time=0,
    level=IntervalLevel.LEVEL_1HOUR,
    real_time=False,
    start_timestamp="2019-01-01"
)
recorder.run()
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:32-63]()

## JoinQuant Recorder Architecture

The following diagram illustrates the architecture of the JoinQuant recorders and their relationship with the broader ZVT system:

```mermaid
classDiagram
    class DataRecorder {
        <<abstract>>
        +entity_schema
        +provider
        +data_schema
        +run()
        +record_data()
    }
    
    class TimeSeriesDataRecorder {
        <<abstract>>
        +start_timestamp
        +end_timestamp
        +process_items()
    }
    
    class JqChinaStockKdataRecorder {
        +level: IntervalLevel
        +adjust_type: str
        +real_time: bool
        +init_entities()
        +record()
        +format_kdata()
    }
    
    class IntervalLevel {
        <<enum>>
        +LEVEL_5MIN
        +LEVEL_15MIN
        +LEVEL_30MIN
        +LEVEL_1HOUR
        +LEVEL_4HOUR
        +LEVEL_1DAY
        +LEVEL_1WEEK
        +LEVEL_1MON
    }

    DataRecorder <|-- TimeSeriesDataRecorder
    TimeSeriesDataRecorder <|-- JqChinaStockKdataRecorder
    JqChinaStockKdataRecorder --> IntervalLevel
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:6-9]()

## Supported Time Intervals

The JoinQuant recorders support multiple time intervals for K-line data, as defined in the `IntervalLevel` enumeration. This allows for flexible data gathering based on the trading strategy requirements.

| Interval Level | Description | Use Case |
|----------------|-------------|----------|
| LEVEL_5MIN     | 5-minute intervals | Short-term trading, intraday patterns |
| LEVEL_1HOUR    | 1-hour intervals | Intraday trends, momentum strategies |
| LEVEL_1DAY     | Daily data | Swing trading, technical analysis |
| LEVEL_1WEEK    | Weekly data | Medium-term trends, sector rotation |
| LEVEL_1MON     | Monthly data | Long-term analysis, market cycles |

Sources: [tests/recorders/joinquant/test_quote_recorder.py:12-73]()

## Data Adjustment Options

When recording stock price data, it's often necessary to adjust historical prices to account for corporate actions like dividends and splits. The `JqChinaStockKdataRecorder` supports different adjustment types:

| Adjustment Type | Description |
|-----------------|-------------|
| None (default)  | Raw price data without adjustments |
| hfq             | Forward adjustment (prices adjusted based on latest corporate actions) |
| qfq             | Backward adjustment (historical corporate actions applied to current prices) |

Sources: [tests/recorders/joinquant/test_quote_recorder.py:42-49]()

## Integration with ZVT Data System

JoinQuant recorders integrate with the broader ZVT data system by:

1. Using the entity and schema registration system to define data structures
2. Storing recorded data in SQLite databases
3. Making data available through the ZVT data API for analysis components

```mermaid
flowchart LR
    subgraph "JoinQuant Recorders"
        JqRecorders["JoinQuant Recorders"]
    end
    
    subgraph "ZVT Core"
        DataSchema["Data Schema System"]
        EntityRegistry["Entity Registry"]
        DataAPI["ZVT Data API"]
    end
    
    subgraph "Analysis & Trading"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        TradingSystem["Trading System"]
    end
    
    JqRecorders --> DataSchema
    JqRecorders --> EntityRegistry
    
    DataSchema --> DataAPI
    EntityRegistry --> DataAPI
    
    DataAPI --> Factors
    DataAPI --> Selectors
    
    Factors --> TradingSystem
    Selectors --> TradingSystem
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:6-9]()

## Configuration and Setup

To use JoinQuant recorders in ZVT, you need to:

1. Have a valid JoinQuant account with API access
2. Configure your JoinQuant credentials in the ZVT system
3. Install the required dependencies through the provided setup script

The initialization environment script handles most of the dependency installation:

Sources: [init_env.sh]()

## Performance Considerations

When using JoinQuant recorders, consider the following performance aspects:

1. **API Rate Limits**: JoinQuant imposes rate limits on API calls, so setting appropriate `sleeping_time` is important
2. **Data Volume**: Recording high-frequency data (e.g., 5-minute intervals) generates large volumes of data
3. **Historical Range**: Specifying appropriate `start_timestamp` and `end_timestamp` helps optimize data retrieval
4. **Real-time Mode**: Setting `real_time=True` configures the recorder for continuous operation, which requires stable network connection

## Conclusion

JoinQuant recorders are essential components of the ZVT data pipeline, providing access to comprehensive Chinese market data. They support various data types and time intervals, making them versatile tools for different trading strategies and analysis requirements.

For implementing custom recorders or extending the existing ones, see [Custom Recorder Development](#9.3).

---

