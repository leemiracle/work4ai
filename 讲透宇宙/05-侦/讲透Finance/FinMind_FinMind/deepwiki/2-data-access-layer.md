<!-- source: DeepWiki mcp.deepwiki.com · repo FinMind/FinMind · page 2 Data Access Layer · fetched 2026-11-12 -->

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/data/finmind_api.py](FinMind/data/finmind_api.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [FinMind/utility/request.py](FinMind/utility/request.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_finmind_api.py](tests/data/test_finmind_api.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)
- [tests/utility/test_request.py](tests/utility/test_request.py)

</details>



The Data Access Layer provides comprehensive access to 50+ financial datasets covering Taiwan stocks, futures, options, US markets, and economic indicators. This layer abstracts HTTP communication, authentication, versioning, and data formatting, delivering data as pandas DataFrames. The architecture supports both historical data retrieval and real-time streaming, with synchronous and asynchronous request modes for efficient bulk operations.

## System Components

The Data Access Layer consists of four primary subsystems:

| Component | Purpose | Details |
|-----------|---------|---------|
| **DataLoader / FinMindApi** | Historical data retrieval via REST API | 50+ typed methods, sync/async support, authentication, versioning | See [DataLoader and FinMindApi](#2.1) |
| **DataSubscriber** | Real-time streaming via WebSocket | Tick-level and bid/ask data for stocks, futures, options | See [Real-time Data Subscription](#2.2) |
| **Dataset Catalog** | Schema definitions and enumeration | `Dataset` enum, field validation, data structures | See [Dataset Catalog and Schemas](#2.3) |
| **Data Crawlers** | Web scraping supplements | Government bonds, commodities data from non-API sources | See [Data Crawlers](#2.4) |

### Architecture Diagram: Data Access Layer Components

```mermaid
graph TB
    subgraph External["External Data Sources"]
        API["FinMind REST API<br/>api.finmindtrade.com/api"]
        WS["WebSocket Endpoints<br/>Real-time Feeds"]
        WEB["Web Sources<br/>Government Sites"]
    end
    
    subgraph DataAccess["Data Access Layer"]
        subgraph Historical["Historical Data (2.1)"]
            FMA["FinMindApi<br/>Base HTTP Client"]
            DL["DataLoader<br/>50+ Dataset Methods"]
            REQ["request_get()<br/>async_request_get()"]
        end
        
        subgraph Realtime["Real-time Data (2.2)"]
            DS["DataSubscriber<br/>WebSocket Client"]
        end
        
        subgraph Schema["Schema & Validation (2.3)"]
            ENUM["Dataset Enum<br/>129 Datasets"]
            VALID["Pydantic Schemas<br/>Field Validation"]
        end
        
        subgraph Crawl["Web Scraping (2.4)"]
            GB["GovBondsCrawler<br/>get_government_bonds_yield()"]
            COMM["CommoditiesCrawler<br/>get_crude_oil_prices()"]
        end
    end
    
    subgraph Output["Data Consumers"]
        BT["BackTest Engine"]
        STRAT["Strategy Classes"]
        USER["User Analysis"]
    end
    
    API -->|"HTTPS"| FMA
    API -->|"HTTPS"| REQ
    WS -->|"WSS"| DS
    WEB -->|"HTTP Scraping"| GB
    WEB -->|"HTTP Scraping"| COMM
    
    FMA -->|"inherits"| DL
    DL -->|"uses"| REQ
    DL -->|"references"| ENUM
    DS -->|"references"| ENUM
    GB -->|"scrapes"| VALID
    COMM -->|"scrapes"| VALID
    
    DL -->|"pd.DataFrame"| BT
    DL -->|"pd.DataFrame"| STRAT
    DL -->|"pd.DataFrame"| USER
    DS -->|"pd.DataFrame"| USER
    GB -->|"pd.DataFrame"| DL
    COMM -->|"pd.DataFrame"| DL
```

Sources:
- [FinMind/data/data_loader.py:9-13]()
- [FinMind/data/finmind_api.py:15-31]()
- [FinMind/schema/data.py:1-163]()
- [FinMind/utility/request.py:16-156]()

## Data Retrieval Patterns

The Data Access Layer supports three primary data retrieval patterns:

### Pattern 1: Synchronous Historical Data

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant FinMindApi
    participant request_get
    participant API["api.finmindtrade.com"]
    
    User->>DataLoader: "taiwan_stock_daily('2330', ...)"
    DataLoader->>FinMindApi: "get_data(Dataset.TaiwanStockPrice, ...)"
    FinMindApi->>FinMindApi: "_compatible_api_version()"
    FinMindApi->>request_get: "HTTP GET with params"
    request_get->>API: "HTTPS Request + Bearer Token"
    API-->>request_get: "JSON Response"
    request_get-->>FinMindApi: "response.json()"
    FinMindApi-->>DataLoader: "pd.DataFrame(data)"
    DataLoader-->>User: "pandas DataFrame"
```

Sources:
- [FinMind/data/data_loader.py:68-105]()
- [FinMind/data/finmind_api.py:118-175]()
- [FinMind/utility/request.py:16-65]()

### Pattern 2: Asynchronous Bulk Retrieval

For fetching data across multiple securities, asynchronous requests reduce total time from O(N) sequential requests to O(1) concurrent batch:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant FinMindApi
    participant async_request_get
    participant ThreadPool["ThreadPoolExecutor"]
    participant API["api.finmindtrade.com"]
    
    User->>DataLoader: "taiwan_stock_tick(stock_id_list=[...], use_async=True)"
    DataLoader->>FinMindApi: "_get_data_with_async(data_id_list=[...])"
    FinMindApi->>FinMindApi: "Build params_list for each stock_id"
    FinMindApi->>async_request_get: "params_list, max_concurrency"
    async_request_get->>ThreadPool: "Create asyncio.Semaphore(max_concurrency)"
    
    loop For each batch
        ThreadPool->>API: "Concurrent HTTP requests"
        API-->>ThreadPool: "JSON responses"
    end
    
    async_request_get-->>FinMindApi: "List[Response]"
    FinMindApi->>FinMindApi: "Combine all data into single list"
    FinMindApi-->>DataLoader: "pd.DataFrame(combined_data)"
    DataLoader-->>User: "pandas DataFrame"
```

Sources:
- [FinMind/data/finmind_api.py:177-218]()
- [FinMind/utility/request.py:93-156]()
- [tests/data/test_data_loader.py:735-769]()

### Pattern 3: Real-time WebSocket Streaming

Real-time tick data is delivered via WebSocket connections with callback-based processing (see [Real-time Data Subscription](#2.2) for details):

```mermaid
graph LR
    User["User Code"] -->|"subscribe()"| DataSubscriber
    DataSubscriber -->|"WSS Connect"| WS["WebSocket Server"]
    WS -->|"Tick Data Stream"| DataSubscriber
    DataSubscriber -->|"on_message callback"| Handler["User Handler Function"]
```

Sources:
- [FinMind/data/finmind_api.py:263-347]()

## Quick Start: Basic Usage

### Authentication and DataLoader Initialization

The `DataLoader` class provides the primary interface for historical data retrieval. Authentication uses API tokens stored in `Authorization: Bearer <token>` headers:

```python
from FinMind.data import DataLoader

# Initialize with token (recommended)
dl = DataLoader(token="YOUR_API_TOKEN")

# Check rate limits
print(f"Usage: {dl.api_usage}/{dl.api_usage_limit}")  # e.g., "45/600"
```

Sources:
- [FinMind/data/data_loader.py:10-13]()
- [FinMind/data/finmind_api.py:16-30, 71-87]()

### Retrieving Historical Data

All dataset methods return pandas DataFrames with typed columns documented in docstrings:

```python
# Taiwan stock price data
price_df = dl.taiwan_stock_daily(
    stock_id="2330",           # TSMC
    start_date="2023-01-01",
    end_date="2023-12-31"
)
# Returns: date, stock_id, Trading_Volume, open, max, min, close, spread, ...

# Institutional investor activity
inst_df = dl.taiwan_stock_institutional_investors(
    stock_id="2330",
    start_date="2023-01-01"
)
# Returns: date, stock_id, buy, sell, name (Foreign/Investment Trust/Dealer)

# Financial statements (supports quarterly notation)
financials_df = dl.taiwan_stock_financial_statement(
    stock_id="2330",
    start_date="2023-Q1",      # Quarterly format
    end_date="2023-Q4"
)
# Returns: date, stock_id, type, value, origin_name
```

Sources:
- [FinMind/data/data_loader.py:68-105, 390-422, 641-675]()
- [tests/data/test_data_loader.py:170-189, 321-326, 372-400]()

### Asynchronous Bulk Retrieval

For fetching data across multiple securities, enable `use_async=True` to parallelize requests:

```python
# Fetch tick data for multiple stocks concurrently
stock_id_list = ["2330", "2317", "2454", "0050", "0056"]
tick_df = dl.taiwan_stock_tick(
    stock_id_list=stock_id_list,
    date="2023-05-15",
    use_async=True  # Concurrent requests
)
# Significantly faster than sequential requests for large lists
```

Sources:
- [FinMind/data/data_loader.py:146-177]()
- [tests/data/test_data_loader.py:772-809]()

## Dataset Categories

The Data Access Layer provides 50+ dataset methods organized into logical categories. Each method corresponds to a `Dataset` enum value and returns a specific schema:

### Taiwan Stock Market Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_info()` | `TaiwanStockInfo` | Stock listing information | `stock_id`, `stock_name`, `industry_category`, `type` |
| `taiwan_stock_daily()` | `TaiwanStockPrice` | Daily OHLCV price data | `date`, `open`, `high`, `low`, `close`, `Trading_Volume` |
| `taiwan_stock_tick()` | `TaiwanStockPriceTick` | Intraday tick-level trades | `date`, `Time`, `deal_price`, `volume`, `TickType` |
| `taiwan_stock_per_pbr()` | `TaiwanStockPER` | Valuation ratios | `date`, `dividend_yield`, `PER`, `PBR` |

Sources:
- [FinMind/data/data_loader.py:15-29, 68-105, 146-177, 179-211]()
- [FinMind/schema/data.py:34, 15, 24, 14]()

### Institutional and Chip Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_institutional_investors()` | `TaiwanStockInstitutionalInvestorsBuySell` | Three major institutional investors | `date`, `buy`, `sell`, `name` (Foreign/Trust/Dealer) |
| `taiwan_stock_margin_purchase_short_sale()` | `TaiwanStockMarginPurchaseShortSale` | Margin trading activity | `MarginPurchaseBuy`, `ShortSaleSell`, `*TodayBalance` |
| `taiwan_stock_shareholding()` | `TaiwanStockShareholding` | Foreign ownership limits | `ForeignInvestmentShares`, `ForeignInvestmentSharesRatio` |

Sources:
- [FinMind/data/data_loader.py:390-422, 319-362, 447-487]()
- [FinMind/schema/data.py:7-9, 18, 13]()

### Financial Statements

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_balance_sheet()` | `TaiwanStockBalanceSheet` | Assets and liabilities | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_financial_statement()` | `TaiwanStockFinancialStatements` | Income statement | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_cash_flows_statement()` | `TaiwanStockCashFlowsStatement` | Cash flow statement | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_month_revenue()` | `TaiwanStockMonthRevenue` | Monthly revenue | `revenue`, `revenue_month`, `revenue_year` |

Sources:
- [FinMind/data/data_loader.py:677-711, 641-675, 605-639, 803-851]()
- [FinMind/schema/data.py:5-6, 16-17]()

### Futures and Options

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_futures_daily()` | `TaiwanFuturesDaily` | Daily futures prices | `future_id`, `contract_date`, `open`, `close`, `settlement_price` |
| `taiwan_option_daily()` | `TaiwanOptionDaily` | Daily options prices | `option_id`, `contract_date`, `strike_price`, `call_put` |
| `taiwan_futures_institutional_investors()` | `TaiwanFuturesInstitutionalInvestors` | Futures positions by institution | `long_deal_volume`, `short_deal_volume`, `*_open_interest_balance` |

Sources:
- [FinMind/data/data_loader.py:942-982, 984-1024, 1330-1371]()
- [FinMind/schema/data.py:28-29, 55]()

### US Stock Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `us_stock_info()` | `USStockInfo` | US stock listings | `stock_id`, `stock_name`, `Country`, `MarketCap`, `Subsector` |
| `us_stock_price()` | `USStockPrice` | Daily US stock prices | `date`, `Open`, `High`, `Low`, `Close`, `Adj_Close`, `Volume` |

Sources:
- [FinMind/data/data_loader.py:1619-1627, 1629-1649]()
- [FinMind/schema/data.py:48, 32]()

### Economic Indicators

| Method | Dataset Enum | Description |
|--------|--------------|-------------|
| `taiwan_exchange_rate()` | `TaiwanExchangeRate` | TWD exchange rates |
| `exchange_rate()` | `ExchangeRate` | Global currency pairs |
| `gold_price()` | `GoldPrice` | Gold spot prices |
| `crude_oil_prices()` | `CrudeOilPrices` | Crude oil prices |
| `interest_rate()` | `InterestRate` | Central bank rates |

Sources:
- [FinMind/data/data_loader.py:1496-1594]()
- [FinMind/schema/data.py:20-23, 46-47]()

For a complete catalog with field schemas, see [Dataset Catalog and Schemas](#2.3).

## API Versioning and Compatibility

The FinMind API supports two versions (`v3` and `v4`) with parameter name differences. The `FinMindApi` class automatically translates parameters based on the configured version:

### Version Translation Logic

| v3 Parameter | v4 Parameter | Translation Function |
|--------------|--------------|----------------------|
| `date` | `start_date` | `_compatible_api_version()` |
| `stock_id` | `data_id` | `_compatible_api_version()` |

```python
# Internal translation example (automatic)
# User calls: dl.get_data(dataset="TaiwanStockPrice", data_id="2330", start_date="2023-01-01")

# If api_version == "v3":
#   Translated to: {"dataset": "...", "stock_id": "2330", "date": "2023-01-01"}
# If api_version == "v4":
#   Sent as: {"dataset": "...", "data_id": "2330", "start_date": "2023-01-01"}
```

The default version is `v4`. Users can change it via:

```python
dl = DataLoader(token="...")
dl.api_version = "v3"  # Switch to legacy version
```

Sources:
- [FinMind/data/finmind_api.py:21, 59-69, 89-108]()

## Request Management and Retry Logic

The underlying HTTP layer provides robust error handling and automatic retries:

### Synchronous Request Flow

The `request_get()` function in [FinMind/utility/request.py:16-65]() implements retry logic with exponential backoff:

```python
# Pseudo-code for request_get() behavior
for retry_times in range(1, max_retry_times + 1):
    try:
        response = session.get(url, params=params, timeout=timeout)
        if response.status_code == 504:
            time.sleep(retry_times * 0.1)  # Exponential backoff
        else:
            break  # Success
    except (ConnectionError, SSLError, ReadTimeout):
        time.sleep(retry_times * 0.1)  # Retry
```

Default: `max_retry_times=10`, `timeout=60` seconds.

Sources:
- [FinMind/utility/request.py:16-65]()

### Asynchronous Request Flow

The `async_request_get()` function manages concurrent requests with:
- **Semaphore-based concurrency control**: Limits simultaneous requests
- **Batch processing**: Processes `params_list` in chunks (default `batch_size=10`)
- **Auto-tuning**: Adjusts `max_concurrency` based on CPU count (`cpu_count * 2`)

```python
# Configuration for async requests
max_concurrency = max(1, os.cpu_count() * 2)  # Default: auto-tuned
semaphore = asyncio.Semaphore(max_concurrency)

# Progress tracking via tqdm
pbar = tqdm(total=len(params_list))
```

Sources:
- [FinMind/utility/request.py:93-156]()
- [tests/utility/test_request.py:9-44]()

## Data Flow to Consumers

Data retrieved from the Data Access Layer flows to three primary consumer types:

### Flow Diagram: From API to Analysis

```mermaid
graph LR
    subgraph "Data Access Layer"
        DL["DataLoader<br/>50+ Methods"]
        DS["DataSubscriber<br/>Real-time"]
    end
    
    subgraph "Data Consumers"
        BT["BackTest.simulate()<br/>Strategy Backtesting"]
        STRAT["Strategy.create_trade_sign()<br/>Signal Generation"]
        PLOT["plotting.kline()<br/>Visualization"]
        USER["User pd.DataFrame<br/>Analysis"]
    end
    
    DL -->|"Historical OHLCV"| BT
    DL -->|"Price + Indicators"| STRAT
    DL -->|"Price + Institutional"| PLOT
    DL -->|"Any Dataset"| USER
    DS -->|"Real-time Ticks"| STRAT
    DS -->|"Streaming Data"| USER
```

Sources:
- [FinMind/data/data_loader.py:9-13]()
- Diagram references from system overview

### Integration with Backtesting

The `BackTest` engine consumes DataLoader output directly:

```python
from FinMind.data import DataLoader
from FinMind.BackTest import BackTest

dl = DataLoader(token="...")

# Step 1: Fetch stock price data
stock_price = dl.taiwan_stock_daily(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2021-01-01"
)

# Step 2: Run backtest with strategy
obj = BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2021-01-01",
    trader_fund=500000,
    fee=0.001425,
)
obj.add_strategy(...)
obj.simulate(stock_price)  # Pass DataFrame directly

# Output: trade_detail, final_stats, compare_market
```

See [Trading Strategies and Backtesting](#3) for details.

Sources:
- [FinMind/data/data_loader.py:68-105]()
- Referenced from BackTest documentation

## Rate Limits and Best Practices

### API Usage Limits

The FinMind API enforces hourly rate limits based on account status:

| Account Type | Requests per Hour | Check Method |
|--------------|-------------------|--------------|
| Anonymous (no token) | 300 | N/A |
| Authenticated (with token) | 600 | `dl.api_usage` / `dl.api_usage_limit` |

Usage monitoring:

```python
print(f"Current usage: {dl.api_usage}/{dl.api_usage_limit}")
# Example output: "Current usage: 127/600"
```

Sources:
- [FinMind/data/finmind_api.py:32-56]()
- [tests/data/test_finmind_api.py:15-20]()

### Performance Optimization Guidelines

| Scenario | Recommendation | Rationale |
|----------|----------------|-----------|
| Single stock, short period | Use synchronous `use_async=False` (default) | Lower overhead for single request |
| Multiple stocks, any period | Use `use_async=True` with `stock_id_list` | Parallel requests reduce total time |
| Repeated analysis | Cache DataFrames locally (pickle/parquet) | Avoid redundant API calls |
| Large date ranges | Split into monthly chunks | Reduce response size and timeout risk |
| Tick data | Use `taiwan_stock_tick_snapshot()` for latest only | WebSocket for continuous streaming (see [Real-time Data Subscription](#2.2)) |

### Error Handling Patterns

```python
import pandas as pd

# Always check for empty DataFrames
df = dl.taiwan_stock_daily(stock_id="INVALID", start_date="2023-01-01")
if df.empty:
    print("No data returned - check stock_id and date range")

# Handle API errors with try/except
try:
    df = dl.taiwan_stock_daily(stock_id="2330", start_date="2023-01-01", timeout=30)
except Exception as e:
    print(f"API request failed: {e}")
```

Sources:
- [FinMind/utility/request.py:61-65]()
- [tests/data/test_data_loader.py:130-136]()

## Implementation Details

The Data Access Layer implementation consists of:

1. **FinMindApi Class**: Handles low-level API communication
   - Manages authentication tokens
   - Constructs API requests with proper parameters
   - Handles API version compatibility
   - Processes API responses into DataFrames

2. **DataLoader Class**: Provides domain-specific methods
   - Inherits from FinMindApi
   - Adds a large collection of specialized methods for different data types
   - Each method is properly documented with parameter and return value descriptions

3. **Dataset Enum**: Defines valid dataset identifiers
   - Used to specify which dataset to request from the API
   - Ensures consistency in dataset naming

Sources:
- [FinMind/data/finmind_api.py:18-304]()
- [FinMind/data/data_loader.py:9-1693]()
- [FinMind/schema/data.py:4-118]()

---

