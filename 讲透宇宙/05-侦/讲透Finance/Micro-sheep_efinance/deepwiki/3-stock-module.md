<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 3 Stock Module · fetched 2026-11-12 -->

# Stock Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/stock/__init__.py](efinance/stock/__init__.py)
- [efinance/stock/getter.py](efinance/stock/getter.py)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



The Stock Module is a core component of the efinance library that provides comprehensive functionality for retrieving and analyzing stock market data from Eastmoney's financial data services. This module focuses specifically on stock-related data, including real-time quotes, historical prices, company performance metrics, and shareholder information.

For information about other asset types, see [Fund Module](#4), [Bond Module](#5), or [Futures Module](#6).

## 1. Overview

The Stock Module is designed to provide an easy-to-use interface for accessing various types of stock market data. It communicates with Eastmoney's APIs to retrieve data and returns it in convenient pandas DataFrame or Series formats that are ready for analysis.

```mermaid
graph TD
    subgraph "Stock Module Architecture"
        User([Client Code]) --> |"API Calls"| StockFunctions["Stock Module Functions"]
        
        StockFunctions --> |"Delegates to"| CommonInfra["Common Infrastructure"]
        CommonInfra --> |"HTTP Requests"| Eastmoney[(Eastmoney API)]
        Eastmoney --> |"JSON Response"| CommonInfra
        CommonInfra --> |"Data Processing"| PandasDF[(Pandas DataFrame)]
        PandasDF --> User
    end
```

Sources: [efinance/stock/getter.py:1-900](), [efinance/stock/__init__.py:1-37]()

## 2. Key Functions

The Stock Module provides various functions for retrieving different types of stock data:

| Function | Description |
|----------|-------------|
| `get_base_info` | Retrieves basic information about stocks (PE ratio, industry, etc.) |
| `get_quote_history` | Gets historical K-line data with various time intervals |
| `get_realtime_quotes` | Gets real-time quotes for stocks and other markets |
| `get_history_bill` | Gets historical fund inflow/outflow data |
| `get_today_bill` | Gets intraday minute-level fund flow data |
| `get_latest_quote` | Gets real-time price changes for multiple stocks |
| `get_top10_stock_holder_info` | Gets information about top shareholders |
| `get_all_report_dates` | Gets all stock report periods |
| `get_all_company_performance` | Gets company performance in a specific quarter |

Sources: [efinance/stock/__init__.py:1-37](), [efinance/stock/getter.py:51-900]()

### 2.1 Function Relationships and Dependencies

```mermaid
graph LR
    subgraph "Stock Module Function Dependencies"
        get_base_info --> get_base_info_single
        get_base_info --> get_base_info_muliti
        get_base_info_single --> get_quote_id
        get_base_info_muliti --> |"@multitasking.task"| start
        
        get_quote_history --> common_get_quote_history["get_quote_history_for_stock"]
        get_realtime_quotes --> get_realtime_quotes_by_fs
        
        get_history_bill --> get_history_bill_for_stock
        get_today_bill --> get_today_bill_for_stock
        get_latest_quote --> get_latest_quote_for_stock
        get_top10_stock_holder_info --> get_quote_id
        
        common_infrastructure[("Common Infrastructure\n(from common module)")]
        
        get_quote_history_for_stock --> common_infrastructure
        get_realtime_quotes_by_fs --> common_infrastructure
        get_history_bill_for_stock --> common_infrastructure
        get_today_bill_for_stock --> common_infrastructure
        get_latest_quote_for_stock --> common_infrastructure
    end
```

Sources: [efinance/stock/getter.py:19-28](), [efinance/stock/getter.py:28-34](), [efinance/stock/getter.py:110-162](), [efinance/stock/getter.py:165-317]()

## 3. Stock Data Retrieval Functions

### 3.1 Basic Stock Information

The `get_base_info` function retrieves fundamental information about stocks, including P/E ratio, market value, industry classification, and profitability metrics.

```python
get_base_info(stock_codes: Union[str, List[str]]) -> Union[pd.Series, pd.DataFrame]
```

**Parameters**:
- `stock_codes`: A single stock code as string or a list of stock codes

**Returns**:
- A pandas Series for a single stock, or a DataFrame for multiple stocks

**Example**:
```python
import efinance as ef

# Get info for a single stock
single_stock = ef.stock.get_base_info('600519')  # Kweichow Moutai

# Get info for multiple stocks
multiple_stocks = ef.stock.get_base_info(['600519', '300750'])  # Moutai and CATL
```

This function delegates to either `get_base_info_single` for a single stock code or `get_base_info_muliti` for multiple stock codes. The latter uses multitasking to fetch data for multiple stocks in parallel.

Sources: [efinance/stock/getter.py:110-162](), [examples/stock.ipynb:62-203]()

### 3.2 Historical Price Data

The `get_quote_history` function retrieves historical K-line data for stocks with various customization options:

```python
get_quote_history(
    stock_codes: Union[str, List[str]],
    beg: str = "19000101",
    end: str = "20500101",
    klt: int = 101,
    fqt: int = 1,
    market_type: Union[MarketType, None] = None,
    suppress_error: bool = False,
    use_id_cache: bool = True,
    **kwargs
) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]
```

**Parameters**:
- `stock_codes`: Single stock code or list of stock codes
- `beg`: Start date in format 'YYYYMMDD', default is '19000101'
- `end`: End date in format 'YYYYMMDD', default is '20500101'
- `klt`: Time interval between data points, default is 101 (daily)
  - 1: minute
  - 5: 5 minutes
  - 15: 15 minutes
  - 30: 30 minutes
  - 60: 60 minutes
  - 101: daily
  - 102: weekly
  - 103: monthly
- `fqt`: Adjustment method, default is 1 (forward adjustment)
  - 0: No adjustment
  - 1: Forward adjustment
  - 2: Backward adjustment
- `market_type`: Market type filter (A-shares, Hong Kong, US, London)
- `suppress_error`: Whether to suppress errors for unfound stock codes
- `use_id_cache`: Whether to use local cache for Eastmoney stock IDs

**Returns**:
- A DataFrame for a single stock or a dictionary mapping stock codes to DataFrames for multiple stocks

**Example**:
```python
import efinance as ef

# Get daily K-line data for a single stock
daily_data = ef.stock.get_quote_history('600519')

# Get 5-minute K-line data
five_min_data = ef.stock.get_quote_history('600519', klt=5)

# Get data for multiple stocks
stocks_data = ef.stock.get_quote_history(['600519', '300750'])
```

This function builds on the common getter infrastructure and adds stock-specific column renaming.

Sources: [efinance/stock/getter.py:165-317](), [examples/stock.ipynb:204-473]()

### 3.3 Real-time Market Data

The `get_realtime_quotes` function retrieves real-time quotes for various market types:

```python
get_realtime_quotes(fs: Union[str, List[str]] = None, **kwargs) -> pd.DataFrame
```

**Parameters**:
- `fs`: Market type name or list of market types. If None, defaults to A-shares
  - Common options include: '沪深A股', '沪A', '深A', '北A', '可转债', '期货', '创业板', '美股', '港股', 'ETF', 'LOF', etc.

**Returns**:
- DataFrame with real-time quotes for all stocks in the specified markets

**Example**:
```python
import efinance as ef

# Get real-time quotes for all A-shares
a_shares = ef.stock.get_realtime_quotes()

# Get real-time quotes for ChiNext (创业板) and Hong Kong stocks
mixed_market = ef.stock.get_realtime_quotes(['创业板', '港股'])

# Get real-time quotes for ETFs
etfs = ef.stock.get_realtime_quotes('ETF')
```

This function provides a powerful way to get snapshots of entire markets with a single call.

Sources: [efinance/stock/getter.py:320-436]()

### 3.4 Fund Flow Analysis

Two functions provide insights into fund flows for stocks:

**Historical fund flow**:
```python
get_history_bill(stock_code: str) -> pd.DataFrame
```

**Intraday fund flow**:
```python
get_today_bill(stock_code: str) -> pd.DataFrame
```

These functions help analyze institutional and retail investor behaviors by tracking money inflows and outflows.

Sources: [efinance/stock/getter.py:439-512]()

### 3.5 Latest Quotes for Multiple Stocks

```python
get_latest_quote(stock_codes: Union[str, List[str]], **kwargs) -> pd.DataFrame
```

This function efficiently retrieves the latest price quotes for a list of stocks, useful for monitoring a portfolio of stocks.

Sources: [efinance/stock/getter.py:515-554]()

### 3.6 Shareholder Analysis

```python
get_top10_stock_holder_info(stock_code: str, top: int = 4) -> pd.DataFrame
```

**Parameters**:
- `stock_code`: Stock code
- `top`: Number of top 10 shareholder disclosure periods to retrieve (default 4)

**Returns**:
- DataFrame with information about the top 10 shareholders

This function provides insights into major shareholders, useful for understanding ownership concentration and institutional interest.

Sources: [efinance/stock/getter.py:557-669]()

### 3.7 Company Performance Analysis

```python
get_all_company_performance(date: str = None) -> pd.DataFrame
```

**Parameters**:
- `date`: Reporting period date in format 'YYYY-MM-DD', e.g., '2021-06-30' for Q2 2021

**Returns**:
- DataFrame with performance metrics for all companies in the specified quarter

This function provides a comprehensive view of company performance across the market, useful for screening and comparison.

Sources: [efinance/stock/getter.py:742-900](), [examples/stock.ipynb:1080-1136]()

## 4. Data Flow and Processing

The Stock Module follows a consistent pattern for data retrieval and processing:

```mermaid
flowchart LR
    subgraph "Stock Module Data Flow"
        direction LR
        Client([Client Code]) -->|"Function Call"| StockFunc["Stock Function"]
        StockFunc -->|"API Parameters"| CommonGet["Common Getter"]
        CommonGet -->|"HTTP Request"| Eastmoney[(Eastmoney API)]
        Eastmoney -->|"JSON Response"| CommonGet
        CommonGet -->|"Extract Data"| JsonProc["JSON Processing"]
        JsonProc -->|"Raw Data"| DataFrame["Create DataFrame"]
        DataFrame -->|"Apply @to_numeric"| TypeConv["Type Conversion"]
        TypeConv -->|"Rename Columns"| FinalDF["Final DataFrame"]
        FinalDF --> Client
    end
```

Most functions in the Stock Module are decorated with `@to_numeric` which automatically converts appropriate columns to numeric data types, and some use `@process_dataframe_and_series` to clean up the result.

Sources: [efinance/stock/getter.py:51-62](), [efinance/stock/getter.py:110-162](), [efinance/stock/getter.py:320-436]()

## 5. Implementation Details

### 5.1 Multitasking for Parallel Processing

The Stock Module leverages the `multitasking` library to perform parallel data retrieval for multiple stocks. This is particularly evident in the `get_base_info_muliti` function and other functions that deal with multiple stock codes.

```python
@multitasking.task
@retry(tries=3, delay=1)
def start(stock_code: str):
    s = get_base_info_single(stock_code)
    series.append(s)
    pbar.update()
    pbar.set_description(f"Processing => {stock_code}")
```

This approach significantly improves performance when retrieving data for multiple stocks simultaneously.

Sources: [efinance/stock/getter.py:77-107]()

### 5.2 Error Handling and Retry Mechanism

The module incorporates robust error handling through the `retry` decorator, which automatically retries failed API requests up to a specified number of times with a delay between attempts.

Sources: [efinance/stock/getter.py:92-96]()

### 5.3 Integration with Common Infrastructure

The Stock Module builds upon the common infrastructure defined in the `common` module:

```python
from ..common import get_base_info as get_base_info_for_stock
from ..common import get_deal_detail as get_deal_detail_for_stock
from ..common import get_history_bill as get_history_bill_for_stock
from ..common import get_quote_history as get_quote_history_for_stock
from ..common import get_realtime_quotes_by_fs
from ..common import get_today_bill as get_today_bill_for_stock
from ..common.config import EASTMONEY_REQUEST_HEADERS, FS_DICT, MagicConfig, MarketType
from ..common.getter import get_latest_quote as get_latest_quote_for_stock
```

This design promotes code reuse and ensures consistent behavior across different asset modules.

Sources: [efinance/stock/getter.py:19-27]()

## 6. Usage Examples

The Stock Module is designed to be intuitive and easy to use. Here are some common usage patterns:

### 6.1 Basic Stock Analysis

```python
import efinance as ef
import matplotlib.pyplot as plt

# Get historical data
stock_data = ef.stock.get_quote_history('600519', beg='20200101', end='20210101')

# Plot closing prices
plt.figure(figsize=(12, 6))
plt.plot(stock_data['日期'], stock_data['收盘'])
plt.title('Kweichow Moutai (600519) Closing Prices')
plt.xlabel('Date')
plt.ylabel('Price (CNY)')
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

### 6.2 Market Screening

```python
import efinance as ef

# Get all company performance for the latest quarter
performance = ef.stock.get_all_company_performance()

# Filter for companies with high revenue growth and positive profits
high_growth = performance[
    (performance['营业收入同比增长'] > 30) & 
    (performance['净利润'] > 0) &
    (performance['净资产收益率'] > 10)
].sort_values('营业收入同比增长', ascending=False)

# Display top 10 companies
print(high_growth[['股票代码', '股票简称', '营业收入同比增长', '净利润同比增长', '净资产收益率']].head(10))
```

### 6.3 Portfolio Monitoring

```python
import efinance as ef

# Define a portfolio of stocks
portfolio = ['600519', '300750', '601398', '000333', '600276']

# Get latest quotes
latest_quotes = ef.stock.get_latest_quote(portfolio)

# Print current status
print(latest_quotes[['代码', '名称', '最新价', '涨跌幅', '涨跌额']])
```

Sources: [examples/stock.ipynb:40-1077]()

## 7. Related Modules

The Stock Module is part of the broader efinance ecosystem, working alongside other modules:

- **Common Module** ([Core Components](#2)): Provides shared infrastructure for data retrieval
- **Fund Module** ([Fund Module](#4)): Retrieves fund-related data
- **Bond Module** ([Bond Module](#5)): Retrieves bond-related data
- **Futures Module** ([Futures Module](#6)): Retrieves futures-related data
- **Utils** ([Utility Functions](#2.2)): Provides utility functions used across all modules

Sources: [efinance/stock/getter.py:19-34]()

---

