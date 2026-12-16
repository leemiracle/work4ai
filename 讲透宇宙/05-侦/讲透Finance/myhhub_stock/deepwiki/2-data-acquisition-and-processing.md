<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 2 Data Acquisition and Processing · fetched 2026-11-12 -->

# Data Acquisition and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/crawling/fund_etf_em.py](instock/core/crawling/fund_etf_em.py)
- [instock/core/crawling/stock_fund_em.py](instock/core/crawling/stock_fund_em.py)
- [instock/core/crawling/stock_hist_em.py](instock/core/crawling/stock_hist_em.py)
- [instock/core/singleton_stock_web_module_data.py](instock/core/singleton_stock_web_module_data.py)
- [instock/core/stockfetch.py](instock/core/stockfetch.py)
- [instock/job/basic_data_other_daily_job.py](instock/job/basic_data_other_daily_job.py)

</details>



## Overview

The Data Acquisition and Processing system forms the foundation of the InStock quantitative investment platform. This comprehensive system handles the complete data lifecycle from external source collection through normalized storage and processing. The system operates through three main subsystems that work together to provide clean, structured financial data for analysis and strategy execution.

The system architecture encompasses:
- **External Data Sources and Crawling** (detailed in [2.1](#2.1)): Interfaces with Eastmoney, Sina Finance, and other financial data providers
- **Stock and ETF Data Fetching** (detailed in [2.2](#2.2)): Central unified interface through `stockfetch.py` for all data retrieval operations  
- **Daily Data Processing Jobs** (detailed in [2.3](#2.3)): Automated batch processing system that coordinates data collection, transformation, and persistence

Sources: [instock/core/stockfetch.py:1-379](), [instock/job/basic_data_other_daily_job.py:1-287]()

## System Architecture Overview

The Data Acquisition and Processing system implements a layered architecture that cleanly separates external data source interfaces from internal processing logic. The following diagram illustrates the high-level system organization:

### System Component Relationships

```mermaid
flowchart TB
    subgraph "External Sources"
        eastmoney["Eastmoney APIs<br/>股票、ETF、资金流向"]
        sina["Sina Finance APIs<br/>龙虎榜数据"]
        others["Other APIs<br/>补充数据源"]
    end
    
    subgraph "Crawling Layer"
        stock_hist_em["stock_hist_em.py<br/>A股实时和历史数据"]
        fund_etf_em["fund_etf_em.py<br/>ETF数据获取"]
        stock_fund_em["stock_fund_em.py<br/>资金流向数据"]
        stock_lhb_sina["stock_lhb_sina.py<br/>龙虎榜数据"]
        other_crawlers["其他爬虫模块"]
    end
    
    subgraph "Unified Interface"
        stockfetch["stockfetch.py<br/>统一数据获取接口"]
    end
    
    subgraph "Processing Jobs"
        basic_daily["basic_data_daily_job.py<br/>实时数据处理"]
        basic_other["basic_data_other_daily_job.py<br/>非实时数据处理"]
        selection_daily["selection_data_daily_job.py<br/>股票选择数据"]
    end
    
    subgraph "Storage Layer"
        mysql_db[("MySQL Database<br/>instockdb")]
        cache_system["Disk Cache System<br/>cache/hist/"]
    end
    
    eastmoney --> stock_hist_em
    eastmoney --> fund_etf_em  
    eastmoney --> stock_fund_em
    sina --> stock_lhb_sina
    others --> other_crawlers
    
    stock_hist_em --> stockfetch
    fund_etf_em --> stockfetch
    stock_fund_em --> stockfetch
    stock_lhb_sina --> stockfetch
    other_crawlers --> stockfetch
    
    stockfetch --> basic_daily
    stockfetch --> basic_other
    stockfetch --> selection_daily
    
    basic_daily --> mysql_db
    basic_other --> mysql_db
    selection_daily --> mysql_db
    stockfetch --> cache_system
```

The system processes multiple categories of financial data:

| Data Category | Primary Functions | Storage Tables | Processing Jobs |
|---------------|------------------|----------------|-----------------|
| Real-time Stock Data | `fetch_stocks()`, `stock_zh_a_spot_em()` | `CN_STOCK_SPOT` | `basic_data_daily_job.py` |
| Historical Stock Data | `fetch_stock_hist()`, `stock_zh_a_hist()` | Cache system | On-demand |
| ETF Data | `fetch_etfs()`, `fund_etf_spot_em()` | `CN_ETF_SPOT` | `basic_data_daily_job.py` |
| Fund Flow Data | `fetch_stocks_fund_flow()`, `stock_individual_fund_flow_rank()` | `CN_STOCK_FUND_FLOW` | `basic_data_other_daily_job.py` |
| Dragon-Tiger List | `fetch_stock_top_data()`, `stock_lhb_ggtj_sina()` | `CN_STOCK_TOP` | `basic_data_other_daily_job.py` |
| Dividend Data | `fetch_stocks_bonus()`, `stock_fhps_em()` | `CN_STOCK_BONUS` | `basic_data_other_daily_job.py` |

Sources: [instock/core/stockfetch.py:11-23](), [instock/core/crawling/stock_hist_em.py:1-6](), [instock/core/crawling/fund_etf_em.py:1-8](), [instock/core/crawling/stock_fund_em.py:1-17](), [instock/job/basic_data_other_daily_job.py:13-17]()

## Data Processing Pipeline

The system implements a comprehensive data processing pipeline that transforms raw external data into normalized database records. The following diagram shows the complete data flow from external sources through processing to storage:

### Complete Data Processing Flow

```mermaid
flowchart TD
    subgraph "External APIs"
        eastmoney_push["push2.eastmoney.com<br/>实时行情API"]
        eastmoney_his["push2his.eastmoney.com<br/>历史数据API"]
        sina_finance["finance.sina.com.cn<br/>龙虎榜API"]
    end
    
    subgraph "Crawling Functions"
        stock_zh_a_spot_em["stock_zh_a_spot_em()<br/>获取A股实时数据"]
        stock_zh_a_hist["stock_zh_a_hist()<br/>获取A股历史数据"]
        stock_individual_fund_flow["stock_individual_fund_flow_rank()<br/>个股资金流向"]
        stock_lhb_ggtj_sina["stock_lhb_ggtj_sina()<br/>龙虎榜统计"]
    end
    
    subgraph "Unified Interface Layer"
        fetch_stocks["fetch_stocks()<br/>统一股票数据获取"]
        fetch_stock_hist["fetch_stock_hist()<br/>统一历史数据获取"]
        fetch_stocks_fund_flow["fetch_stocks_fund_flow()<br/>统一资金流向获取"]
        fetch_stock_top_data["fetch_stock_top_data()<br/>统一龙虎榜获取"]
    end
    
    subgraph "Data Validation & Filtering"
        is_a_stock["is_a_stock()<br/>A股代码过滤"]
        is_not_st["is_not_st()<br/>ST股票过滤"]
        is_open["is_open()<br/>停牌股票过滤"]
    end
    
    subgraph "Processing Jobs"
        save_nph_stock_fund_flow_data["save_nph_stock_fund_flow_data()<br/>资金流向数据处理"]
        save_nph_stock_top_data["save_nph_stock_top_data()<br/>龙虎榜数据处理"]
        run_check_stock_fund_flow["run_check_stock_fund_flow()<br/>多时间段数据合并"]
    end
    
    subgraph "Storage"
        CN_STOCK_SPOT["CN_STOCK_SPOT<br/>股票基础数据表"]
        CN_STOCK_FUND_FLOW["CN_STOCK_FUND_FLOW<br/>资金流向数据表"]
        CN_STOCK_TOP["CN_STOCK_TOP<br/>龙虎榜数据表"]
        cache_system["stock_hist_cache()<br/>历史数据缓存系统"]
    end
    
    eastmoney_push --> stock_zh_a_spot_em
    eastmoney_his --> stock_zh_a_hist
    eastmoney_push --> stock_individual_fund_flow
    sina_finance --> stock_lhb_ggtj_sina
    
    stock_zh_a_spot_em --> fetch_stocks
    stock_zh_a_hist --> fetch_stock_hist
    stock_individual_fund_flow --> fetch_stocks_fund_flow
    stock_lhb_ggtj_sina --> fetch_stock_top_data
    
    fetch_stocks --> is_a_stock
    fetch_stocks --> is_not_st
    fetch_stocks --> is_open
    
    fetch_stocks_fund_flow --> run_check_stock_fund_flow
    run_check_stock_fund_flow --> save_nph_stock_fund_flow_data
    fetch_stock_top_data --> save_nph_stock_top_data
    
    fetch_stocks --> CN_STOCK_SPOT
    fetch_stock_hist --> cache_system
    save_nph_stock_fund_flow_data --> CN_STOCK_FUND_FLOW
    save_nph_stock_top_data --> CN_STOCK_TOP
```

Sources: [instock/core/stockfetch.py:43-60](), [instock/core/crawling/stock_hist_em.py:14-179](), [instock/core/crawling/stock_fund_em.py:19-234](), [instock/job/basic_data_other_daily_job.py:85-111]()

## Key Subsystems Overview

### External Data Sources and Crawling

The crawling layer provides specialized modules for each external data source. These modules handle the specific API protocols, data formats, and request patterns required by each provider. The implementation abstracts the complexity of different data source interfaces behind consistent function signatures.

Key crawling modules include:
- `stock_hist_em.py`: Handles Eastmoney A-share data with functions like `stock_zh_a_spot_em()` and `stock_zh_a_hist()`
- `fund_etf_em.py`: Manages ETF data acquisition through `fund_etf_spot_em()` and `fund_etf_hist_em()`
- `stock_fund_em.py`: Processes capital flow data via `stock_individual_fund_flow_rank()` and `stock_sector_fund_flow_rank()`

For detailed information about external data sources, API interfaces, and crawling implementations, see [External Data Sources and Crawling](#2.1).

Sources: [instock/core/crawling/stock_hist_em.py:14-179](), [instock/core/crawling/fund_etf_em.py:15-107](), [instock/core/crawling/stock_fund_em.py:19-234]()

### Stock and ETF Data Fetching Interface

The `stockfetch.py` module serves as a unified facade that provides consistent access to all data acquisition functions. This module implements data validation, filtering, and caching logic that ensures data quality and system performance.

#### Core Interface Functions

| Function | Purpose | Data Source | Caching |
|----------|---------|-------------|---------|
| `fetch_stocks(date)` | Real-time A-share data | `stock_zh_a_spot_em()` | No |
| `fetch_etfs(date)` | Real-time ETF data | `fund_etf_spot_em()` | No |
| `fetch_stock_hist(data_base, date_start)` | Historical stock data | `stock_zh_a_hist()` | Yes |
| `fetch_etf_hist(data_base, date_start)` | Historical ETF data | `fund_etf_hist_em()` | Yes |
| `fetch_stocks_fund_flow(index)` | Capital flow data | `stock_individual_fund_flow_rank()` | No |
| `fetch_stock_top_data(date)` | Dragon-tiger list | `stock_lhb_ggtj_sina()` | No |

#### Data Validation and Filtering

The system implements comprehensive filtering through dedicated functions:
- `is_a_stock(code)`: Filters for A-share codes (600/601/603/605/000/001/002/003/300/301 prefixes)
- `is_not_st(name)`: Excludes ST and *ST stocks with special treatment status
- `is_open(price)`: Removes stocks with invalid pricing (NaN values indicating suspension)

For comprehensive documentation of the unified data interface, caching mechanisms, and filtering logic, see [Stock and ETF Data Fetching](#2.2).

Sources: [instock/core/stockfetch.py:43-106](), [instock/core/stockfetch.py:124-169](), [instock/core/stockfetch.py:296-379]()

### Daily Data Processing Jobs

The batch processing system coordinates data acquisition, transformation, and persistence through scheduled job execution. The system implements both sequential and concurrent processing patterns to optimize performance while maintaining data consistency.

#### Job Organization and Execution

The daily processing jobs are organized by data characteristics and timing requirements:

| Job Module | Execution Timing | Primary Functions | Concurrency |
|------------|------------------|-------------------|-------------|
| `basic_data_daily_job.py` | Market hours | Real-time data collection | Sequential |
| `basic_data_other_daily_job.py` | Post-market | Supplementary data processing | Concurrent |
| `selection_data_daily_job.py` | Post-market | Stock selection analysis | Sequential |

#### Data Processing Workflow

Each processing job follows a consistent pattern:
1. Data acquisition through `stockfetch.py` interface
2. Data validation and transformation
3. Database cleanup (deletion of existing records for the same date)
4. Batch insertion of processed data
5. Error handling and logging

For detailed information about job scheduling, execution patterns, and data processing workflows, see [Daily Data Processing Jobs](#2.3).

Sources: [instock/job/basic_data_other_daily_job.py:22-287]()

## Data Acquisition Schedule

The data acquisition process is scheduled and executed through daily jobs, as shown in the following diagram:

```mermaid
flowchart TB
    subgraph "Daily Job Execution"
        BasicDataJob["basic_data_other_daily_job.py"]
        
        subgraph "Acquisition Functions"
            StockTop["save_nph_stock_top_data()"]
            StockBonus["save_nph_stock_bonus()"]
            FundFlow["save_nph_stock_fund_flow_data()"]
            SectorFlow["save_nph_stock_sector_fund_flow_data()"]
        end
    end
    
    subgraph "Data Sources"
        StockFetch["stockfetch.py functions"]
    end
    
    subgraph "Database"
        Tables["MySQL Tables:
        - CN_STOCK_TOP
        - CN_STOCK_BONUS
        - CN_STOCK_FUND_FLOW
        - CN_STOCK_FUND_FLOW_INDUSTRY
        - CN_STOCK_FUND_FLOW_CONCEPT"]
    end
    
    BasicDataJob --> StockTop
    BasicDataJob --> StockBonus
    BasicDataJob --> FundFlow
    BasicDataJob --> SectorFlow
    
    StockTop --> StockFetch
    StockBonus --> StockFetch
    FundFlow --> StockFetch
    SectorFlow --> StockFetch
    
    StockFetch --> Tables
```

The main functions in the daily job process:

1. `save_nph_stock_top_data()`: Saves dragon-tiger list data
2. `save_nph_stock_bonus()`: Saves dividend and stock split data
3. `save_nph_stock_fund_flow_data()`: Saves fund flow data
4. `save_nph_stock_sector_fund_flow_data()`: Saves sector fund flow data

Each function follows a similar pattern:
1. Fetch data from external sources using `stockfetch.py` functions
2. Check and clean the data
3. Delete old data for the same date in the database
4. Insert the new data into the database

For most datasets, the system also implements concurrency using `concurrent.futures.ThreadPoolExecutor` to improve performance when fetching multiple related datasets.

Sources: [instock/job/basic_data_other_daily_job.py:22-238]()

## Data Validation and Filtering

The system implements several validation and filtering mechanisms to ensure data quality:

### Stock Type Filtering

The `is_a_stock()` function filters stocks to include only A-shares based on stock code prefixes:
- 600, 601, 603, 605: Shanghai A-shares
- 000, 001, 002, 003: Shenzhen A-shares
- 300, 301: ChiNext (创业板) stocks

Sources: [instock/core/stockfetch.py:32-46]()

### Stock Status Filtering

- `is_not_st()`: Filters out ST and *ST stocks (stocks with special treatment due to financial issues)
- `is_open()`: Filters out stocks that are not trading (NaN price)
- `is_open_with_line()`: Alternative filter for non-trading stocks

Sources: [instock/core/stockfetch.py:47-57]()

## Conclusion

The Data Acquisition module serves as the foundation for the entire InStock system by providing reliable, consistent access to various financial data sources. Its key features include:

1. Comprehensive data collection from multiple sources (primarily Eastmoney and Sina Finance)
2. Efficient caching mechanism to minimize redundant network requests
3. Data validation and filtering to ensure quality
4. Concurrent execution for improved performance
5. Scheduled data acquisition through daily jobs

This module provides the raw data that is further processed by the [Data Processing](#3) component to calculate technical indicators, identify patterns, and apply trading strategies.

---

