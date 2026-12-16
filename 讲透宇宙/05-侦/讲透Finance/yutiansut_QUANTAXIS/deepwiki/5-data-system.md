<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 5 Data System · fetched 2026-11-12 -->

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QACmd/__init__.py](QUANTAXIS/QACmd/__init__.py)
- [QUANTAXIS/QAData/QADataStruct.py](QUANTAXIS/QAData/QADataStruct.py)
- [QUANTAXIS/QAData/__init__.py](QUANTAXIS/QAData/__init__.py)
- [QUANTAXIS/QAData/base_datastruct.py](QUANTAXIS/QAData/base_datastruct.py)
- [QUANTAXIS/QAData/data_fq.py](QUANTAXIS/QAData/data_fq.py)
- [QUANTAXIS/QAData/data_resample.py](QUANTAXIS/QAData/data_resample.py)
- [QUANTAXIS/QAFetch/QAQuery.py](QUANTAXIS/QAFetch/QAQuery.py)
- [QUANTAXIS/QAFetch/QAQuery_Advance.py](QUANTAXIS/QAFetch/QAQuery_Advance.py)
- [QUANTAXIS/QAFetch/QATdx.py](QUANTAXIS/QAFetch/QATdx.py)
- [QUANTAXIS/QAFetch/QATushare.py](QUANTAXIS/QAFetch/QATushare.py)
- [QUANTAXIS/QAFetch/__init__.py](QUANTAXIS/QAFetch/__init__.py)
- [QUANTAXIS/QASU/main.py](QUANTAXIS/QASU/main.py)
- [QUANTAXIS/QASU/save_backtest.py](QUANTAXIS/QASU/save_backtest.py)
- [QUANTAXIS/QASU/save_tdx.py](QUANTAXIS/QASU/save_tdx.py)
- [QUANTAXIS/QASU/save_tushare.py](QUANTAXIS/QASU/save_tushare.py)

</details>



The QUANTAXIS Data System is a comprehensive framework for fetching, processing, storing, and analyzing financial market data. It provides standardized interfaces for accessing data from various sources, unified data structures for efficient manipulation, and a robust storage solution using MongoDB and ClickHouse.

## Overview

The Data System is a core component of the QUANTAXIS architecture, providing foundational data services that support trading, backtesting, and analysis functions. It is designed to handle multiple data sources, frequencies, and financial instruments in a consistent manner.

```mermaid
flowchart TD
    subgraph "Data System"
        Fetch["Data Fetching (QAFetch)"]
        DataStruct["Data Structures (QADataStruct)"]
        Storage["Data Storage (QASU)"]
        
        Fetch --> Storage
        Storage --> DataStruct
    end
    
    subgraph "External Data Sources"
        TDX["TDX (Tongdaxin)"]
        Tushare["Tushare API"]
        Eastmoney["Eastmoney"]
        Baostock["Baostock"]
        Crypto["Crypto Exchanges"]
    end
    
    subgraph "Consumers"
        Backtest["Backtesting Engine"]
        Analysis["Analysis Tools"]
        Trading["Trading Systems"]
    end
    
    TDX --> Fetch
    Tushare --> Fetch
    Eastmoney --> Fetch
    Baostock --> Fetch
    Crypto --> Fetch
    
    DataStruct --> Backtest
    DataStruct --> Analysis
    DataStruct --> Trading
```

Sources:
- [QUANTAXIS/QAFetch/__init__.py:25-50]()
- [QUANTAXIS/QAData/base_datastruct.py:50-98]()
- [QUANTAXIS/QASU/main.py:41-101]()

## Core Data Structures (QADataStruct)

The foundation of the Data System is the `_quotation_base` abstract class, which implements common functionality for all financial data structures. It serves as the parent class for specialized data structures for various financial instruments and timeframes.

```mermaid
classDiagram
    class _quotation_base {
        +data: DataFrame
        +type: str
        +if_fq: str
        +choose_db()
        +to_json()
        +to_pandas()
        +open/high/low/close
    }
    
    class QA_DataStruct_Stock_day {
        +choose_db()
        +to_qfq()
        +to_hfq()
    }
    
    class QA_DataStruct_Stock_min {
        +choose_db()
    }
    
    class QA_DataStruct_Future_day {
        +choose_db()
    }
    
    class QA_DataStruct_CryptoCurrency_day {
        +choose_db()
    }
    
    _quotation_base <|-- QA_DataStruct_Stock_day
    _quotation_base <|-- QA_DataStruct_Stock_min
    _quotation_base <|-- QA_DataStruct_Future_day
    _quotation_base <|-- QA_DataStruct_CryptoCurrency_day
```

Sources:
- [QUANTAXIS/QAData/base_datastruct.py:50-101]()
- [QUANTAXIS/QAData/QADataStruct.py:114-135]()
- [QUANTAXIS/QAFetch/QAQuery_Advance.py:31-45]()

The `_quotation_base` class provides standardized accessors (`open`, `high`, `low`, `close`, `volume`) and supports multi-level indexing by `date`/`datetime` and `code`. This allows for efficient querying across multiple securities simultaneously [QUANTAXIS/QAData/base_datastruct.py:76-83]().

## Data Fetching (QAFetch)

The Data Fetching subsystem provides a unified interface to acquire financial data from various external sources. It supports multiple data vendors through a factory-like `use()` function [QUANTAXIS/QAFetch/__init__.py:65-79]().

| Data Source | Module | Description |
|-------------|--------|-------------|
| **TDX** | `QATdx` | Best-IP selection and high-speed binary protocol for A-shares and Futures [QUANTAXIS/QAFetch/QATdx.py:108-160](). |
| **Tushare** | `QATushare` | Integration with Tushare Pro for fundamental and market data [QUANTAXIS/QAFetch/QATushare.py:33-40](). |
| **Baostock** | `QABaostock` | Support for free market data without token requirements [QUANTAXIS/QAFetch/__init__.py:89-91](). |
| **EastMoney** | `QAEastMoney` | Web crawler for financial reports and EastMoney specific indicators [QUANTAXIS/QASU/main.py:45-48](). |

For details, see [Data Fetching](#5.1).

## Cryptocurrency Support

QUANTAXIS provides specialized support for digital assets. This includes integration with major exchanges like Binance, Huobi, and OKEx [QUANTAXIS/QACmd/__init__.py:86-106](). The system handles unique crypto requirements such as 24/7 trading calendars, gap detection via `QA_util_find_missing_kline`, and high-frequency WebSocket streaming.

For details, see [Cryptocurrency Support](#5.2).

## Financial Data Processing

This component handles the transformation of raw market data into analysis-ready formats. Key features include:

*   **Price Adjustment (XDXR)**: Calculation of Forward (QFQ) and Backward (HFQ) adjustment factors using Ex-Dividend and Rights (XDXR) data [QUANTAXIS/QAData/data_fq.py:102-157]().
*   **Resampling Engine**: Conversion of tick data to minutes, or minutes to daily bars using `QA_data_tick_resample` [QUANTAXIS/QAData/data_resample.py:32-82]().
*   **Storage Abstraction**: Unified query interface via `QAQuery` and `QAQuery_Advance` which returns `QADataStruct` objects [QUANTAXIS/QAFetch/QAQuery_Advance.py:82-91]().

For details, see [Financial Data Processing](#5.3).

## Data Storage (QASU)

The QASU (QUANTAXIS Save Utilities) module manages persistence to MongoDB. It implements incremental update logic: checking the latest local record and fetching only the missing data from the provider [QUANTAXIS/QASU/save_tdx.py:127-154]().

```mermaid
flowchart LR
    subgraph "QASU Logic"
        Check["Check MongoDB Latest Date"]
        Fetch["Fetch Delta from Provider"]
        Insert["Insert Many to Collection"]
    end
    
    Check -- "ref[-1]['date']" --> Fetch
    Fetch -- "QA_util_to_json_from_pandas" --> Insert
    Insert --> DB[("MongoDB / ClickHouse")]
```

Sources:
- [QUANTAXIS/QASU/save_tdx.py:119-155]()
- [QUANTAXIS/QASU/save_tushare.py:119-156]()
- [QUANTAXIS/QAFetch/QAQuery.py:55-98]()

### Database Collections
*   `stock_day`: Daily K-line data for A-shares [QUANTAXIS/QASU/save_tdx.py:110]().
*   `stock_min`: Minute-level data (1min, 5min, etc.) [QUANTAXIS/QAFetch/QAQuery.py:190]().
*   `stock_xdxr`: Ex-dividend and rights information [QUANTAXIS/QASU/save_tdx.py:48]().
*   `stock_info`: Metadata such as industry, area, and IPO date [QUANTAXIS/QASU/save_tushare.py:185-212]().

---

