<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Stock Codes · fetched 2026-11-12 -->

# Stock Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/fund/market/etf_market.py](adata/fund/market/etf_market.py)
- [adata/stock/info/stock_code.py](adata/stock/info/stock_code.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)
- [tests/other/core_test.py](tests/other/core_test.py)

</details>



This page documents the Stock Code subsystem within the adata package, which provides functionality for retrieving and working with stock code information, including associated metadata such as company names, exchange listings, and IPO dates. This is a foundational component used by many other parts of the system for stock identification.

For information about Stock Concepts, which categorize stocks by industry, theme, or other attributes, see [Stock Concepts](#2.2.2).

## Overview

The Stock Code subsystem provides a reliable way to access comprehensive information about all stocks traded on Chinese exchanges (Shanghai, Shenzhen, and Beijing). It serves as a core lookup service that many other modules depend on for proper stock identification.

```mermaid
graph TD
    subgraph "Stock Code System"
        direction TB
        stockCodeClass["StockCode Class"]
        allCodeMethod["all_code() Method"]
        dataSourceStrategy["Multi-Source Strategy"]
    end
    
    subgraph "Data Sources"
        direction LR
        baiduSource["Baidu Source"]
        eastSource["Eastmoney Source"]
        cacheSource["Local Cache Source"]
    end
    
    subgraph "Consumers"
        direction TB
        marketData["Market Data"]
        financialData["Financial Data"]
        conceptData["Concept Data"]
        capitalFlow["Capital Flow"]
    end
    
    stockCodeClass --> allCodeMethod
    allCodeMethod --> dataSourceStrategy
    dataSourceStrategy --> baiduSource
    dataSourceStrategy --> eastSource
    dataSourceStrategy --> cacheSource
    
    allCodeMethod --> |"Returns"| codeData["Stock Code Data\n(stock_code, short_name, exchange, list_date)"]
    
    codeData --> marketData
    codeData --> financialData
    codeData --> conceptData
    codeData --> capitalFlow
```

Sources: [adata/stock/info/stock_code.py:30-61]()

## Data Structure

Stock codes in the Chinese market follow specific patterns based on the exchange. The Stock Code system returns a standardized DataFrame with the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| stock_code | The 6-digit stock code | "000001" |
| short_name | Company name (abbreviated) | "平安银行" |
| exchange | Exchange code: SH (Shanghai), SZ (Shenzhen), BJ (Beijing) | "SZ" |
| list_date | Initial public offering date | 1991-04-03 |

Sources: [adata/stock/info/stock_code.py:34]()

## Implementation Architecture

The Stock Code subsystem implements a robust multi-source data acquisition strategy to ensure reliability. It attempts to fetch data from multiple sources in sequence if the primary source doesn't return sufficient data.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata.stock.info"
    participant StockCode as "StockCode Class"
    participant Baidu as "Baidu Source"
    participant East as "Eastmoney Source"
    participant Cache as "Local CSV Cache"
    
    Client->>API: all_code()
    API->>StockCode: StockCode().all_code()
    StockCode->>Cache: Read stock code list_date from CSV
    StockCode->>Baidu: __market_rank_baidu()
    
    alt Baidu returns sufficient data (>5000 stocks)
        Baidu-->>StockCode: Return stock data
    else Baidu fails or returns insufficient data
        StockCode->>East: __market_rank_east()
        East-->>StockCode: Return stock data
    end
    
    StockCode->>East: __new_sub_east() (for latest IPOs)
    East-->>StockCode: Return newest stock IPO data
    
    StockCode->>StockCode: Merge & process data
    StockCode-->>API: Return DataFrame
    API-->>Client: Return final DataFrame
```

Sources: [adata/stock/info/stock_code.py:39-61](), [adata/stock/info/stock_code.py:63-175]()

## API Usage

To retrieve stock codes, use the `all_code()` method from the `adata.stock.info` module:

```python
import adata

# Get all stock codes with associated information
df = adata.stock.info.all_code()

# Accessing specific stocks
sz_stocks = df[df['exchange'] == 'SZ']  # Shenzhen stocks
new_stocks = df[df['list_date'] > '2023-01-01']  # Recently listed stocks
```

Sources: [tests/adata_test/stock/info_test.py:23-27]()

## Data Sources and Acquisition

The system acquires stock code data from multiple sources in a prioritized sequence:

1. **Baidu Finance** (primary source)
   - URL: https://gushitong.baidu.com/top
   - Implementation: `__market_rank_baidu()`
   - Returns basic stock information including codes, names, and exchanges

2. **Eastmoney** (secondary source & new stock listings)
   - URL: https://quote.eastmoney.com/center/gridlist.html
   - Implementation: `__market_rank_east()`
   - Used as fallback when Baidu returns insufficient data
   
3. **Eastmoney New Stock Listings** (complementary source)
   - URL: https://data.eastmoney.com/xg/xg/default.html
   - Implementation: `__new_sub_east()`
   - Provides latest IPO information including listing dates
   
4. **Local CSV Cache** (for listing dates)
   - Path: Retrieved via `get_code_csv_path()`
   - Contains historical listing dates for stocks

Sources: [adata/stock/info/stock_code.py:63-175]()

## Error Handling and Reliability

The Stock Code subsystem implements several reliability features:

1. **Multi-source fallback**: If the primary data source fails, the system automatically falls back to alternative sources
2. **Data completeness check**: Verifies that a sufficient number of stocks are returned (>5000)
3. **Deduplication**: Removes duplicate entries when combining data from multiple sources
4. **Null handling**: The `@handler_null` decorator ensures graceful handling of failed requests

This design ensures the system can maintain operation even when individual data sources experience downtime or API changes.

Sources: [adata/stock/info/stock_code.py:47-53](), [adata/stock/info/stock_code.py:104]()

## Integration with Other Subsystems

The Stock Code subsystem serves as a foundation for many other components in the adata package:

```mermaid
graph LR
    subgraph "Stock Code System"
        stockCode["StockCode Class"]
        allCode["all_code()"]
    end
    
    subgraph "Market Data Subsystems"
        stockMarket["Stock Market Data"]
        indexMarket["Index Market Data"]
        conceptMarket["Concept Market Data"]
        etfMarket["ETF Market Data"]
    end
    
    subgraph "Information Subsystems"
        stockInfo["Stock Information"]
        stockConcept["Stock Concepts"]
    end
    
    subgraph "Financial Subsystems"
        financialData["Financial Data"]
        dividendData["Dividend Data"]
    end
    
    subgraph "Sentiment Subsystems"
        northFlow["North Flow"]
        hotRanking["Hot Rankings"]
    end
    
    stockCode --> allCode
    
    allCode --> stockMarket
    allCode --> conceptMarket
    allCode --> stockInfo
    allCode --> stockConcept
    allCode --> financialData
    allCode --> dividendData
    allCode --> etfMarket
```

The Stock Code information is particularly crucial for:

1. **Market Data Retrieval**: Used to identify stocks when fetching price data
2. **Stock Concept Analysis**: Used to map stocks to their associated industry concepts
3. **Financial Data Analysis**: Used as the primary key for retrieving financial metrics
4. **ETF Market Analysis**: Used to identify component stocks in ETF market data

Sources: [adata/fund/market/etf_market.py:18-30](), [adata/stock/info/stock_code.py:30-61]()

## Technical Details

### Data Cleaning

The system performs several data cleaning operations before returning the final DataFrame:

1. Ensures stock codes are consistently formatted as 6-character strings (padded with leading zeros if necessary)
2. Converts listing dates to datetime.date objects
3. Removes whitespace from company names
4. Standardizes exchange codes (SH, SZ, BJ)

Sources: [adata/stock/info/stock_code.py:54-61]()

### Implementation Class

The primary implementation is in the `StockCode` class:

```python
class StockCode(object):
    """
    股票代码
    """
    __CODE_COLUMNS = ['stock_code', 'short_name', 'exchange', 'list_date']

    def __init__(self) -> None:
        super().__init__()

    def all_code(self):
        """
        获取所有股票的代码
        :return: 所有股票的代码信息：  ['stock_code', 'short_name', 'exchange', 'list_date']
        """
        # Implementation details...
```

Sources: [adata/stock/info/stock_code.py:30-61]()

## Performance Considerations

The Stock Code system is designed to balance between having up-to-date data and minimizing unnecessary API calls:

1. It attempts to get comprehensive data from the most reliable source first (Baidu)
2. It supplements with newer IPO data from Eastmoney
3. Historical listing dates are stored in a local CSV file to reduce API dependency

For most use cases, retrieving all stock codes is a one-time operation during application initialization, after which the data can be cached in memory for quick lookups.

Sources: [adata/stock/info/stock_code.py:39-61]()

---

