<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 8 Usage Examples · fetched 2026-11-12 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/example.md](docs/example.md)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive examples demonstrating how to use the `efinance` library for various financial data analysis tasks. It covers examples for all asset-specific modules (stock, fund, bond, and futures), ranging from basic data retrieval to more complex analytical scenarios. For detailed API documentation of specific modules, refer to the respective module pages: [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## Common Usage Pattern

Before diving into specific examples, let's understand the typical workflow when using `efinance`:

```mermaid
flowchart LR
    User(["User Code"]) --> |"import efinance as ef"| Library["efinance Package"]
    Library --> |"Function Call"| Module["Asset Module\n(stock/fund/bond/futures)"]
    Module --> |"HTTP Request"| API[("Eastmoney API")]
    API --> |"JSON Response"| Processing["Data Processing"]
    Processing --> |"Conversion"| DataFrame[("Pandas DataFrame")]
    DataFrame --> User
```

Sources: [README.md:1-548]()

## Stock Module Examples

### Historical Stock Data

```python
import efinance as ef

# Get historical daily K-line data for Guizhou Maotai
stock_code = '600519'
df = ef.stock.get_quote_history(stock_code)

# With date range filter
beg = '20200101'  # Start date
end = '20210101'  # End date
df = ef.stock.get_quote_history(stock_code, beg=beg, end=end)

# Get multiple stocks (returns a dictionary with stock codes as keys)
stock_codes = ['600519', '300750']
stock_data_dict = ef.stock.get_quote_history(stock_codes)
```

The result includes open/close prices, high/low prices, volume, amount, and other trading metrics.

Sources: [README.md:58-103](), [examples/stock.ipynb:62-817]()

### Intraday K-line Data

```python
# Get 5-minute K-line data
stock_code = '600519'
frequency = 5
df = ef.stock.get_quote_history(stock_code, klt=frequency)
```

Sources: [README.md:146-169](), [examples/stock.ipynb:486-493]()

### Stock Basic Information

```python
# Get basic info for a single stock
stock_code = '600519'
info = ef.stock.get_base_info(stock_code)

# Get basic info for multiple stocks
stock_codes = ['600519', '300750']
info_df = ef.stock.get_base_info(stock_codes)
```

Returns fundamental data like P/E ratio, market cap, industry, ROE, profit margin, etc.

Sources: [examples/stock.ipynb:66-202]()

### Real-time Market Data

```python
# Get real-time quotes for all A-shares
df = ef.stock.get_realtime_quotes()
```

Sources: [README.md:171-190]()

### Capital Flow Analysis

```python
# Get historical capital flows (daily)
stock_code = '300750'
df = ef.stock.get_history_bill(stock_code)

# Get intraday capital flows (minute-level)
df = ef.stock.get_today_bill(stock_code)
```

Sources: [README.md:255-295]()

### Stock Market Analytics

```python
# Get daily stock bulletin board (龙虎榜)
df = ef.stock.get_daily_billboard()

# Get with date range
start_date = '2021-08-20'
end_date = '2021-08-27'
df = ef.stock.get_daily_billboard(start_date=start_date, end_date=end_date)

# Get quarterly performance data for all companies
df = ef.stock.get_all_company_performance()
```

Sources: [README.md:192-253]()

## Fund Module Examples

### Fund Net Value History

```python
import efinance as ef

# Get historical net values for a fund
fund_code = '161725'  # 招商中证白酒指数(LOF)A
df = ef.fund.get_quote_history(fund_code)
```

Returns daily net value, accumulated net value, and daily change percentage.

Sources: [README.md:299-318](), [examples/fund.ipynb:302-303]()

### Fund Portfolio Analysis

```python
# Get fund stock holdings
fund_code = '161725'
holdings = ef.fund.get_invest_position(fund_code)
```

Returns the fund's stock holdings with percentages and change from previous period.

Sources: [README.md:320-336](), [examples/fund.ipynb:413-414]()

### Fund Real-time Estimates

```python
# Get real-time estimates for multiple funds
fund_codes = ['161725', '005827']
estimates = ef.fund.get_realtime_increase_rate(fund_codes)
```

Returns estimated current net values based on the performance of the fund's holdings.

Sources: [examples/fund.ipynb:413-414]()

### Fund Basic Information

```python
# Get basic info for multiple funds
fund_codes = ['161725', '005827']
info = ef.fund.get_base_info(fund_codes)
```

Returns fund information including name, inception date, latest NAV, fund company, etc.

Sources: [README.md:338-347](), [examples/fund.ipynb:154-155]()

## Bond Module Examples

### Bond Market Overview

```python
import efinance as ef

# Get real-time quotes for all convertible bonds
bonds = ef.bond.get_realtime_quotes()
```

Returns current trading data for all convertible bonds.

Sources: [README.md:352-368]()

### Bond Details

```python
# Get detailed information for all bonds
bond_info = ef.bond.get_all_base_info()
```

Returns comprehensive data about bonds including ratings, issue dates, maturity dates, etc.

Sources: [README.md:370-389]()

### Historical Bond Prices

```python
# Get historical data for a specific bond
bond_code = '123111'  # 东财转3
df = ef.bond.get_quote_history(bond_code)
```

Returns historical price data for the specified bond.

Sources: [README.md:391-415]()

## Futures Module Examples

### Futures Market Information

```python
import efinance as ef

# Get basic information for all futures
futures_info = ef.futures.get_futures_base_info()
```

Returns information about available futures contracts.

Sources: [README.md:419-436]()

### Historical Futures Prices

```python
# Get all futures quote IDs
quote_ids = ef.futures.get_realtime_quotes()['行情ID']

# Get historical data for a specific future
quote_id = '115.ZCM'  # Thermal coal futures
df = ef.futures.get_quote_history(quote_id)

# For multiple futures (returns a dictionary)
quote_ids = ['115.ZCM', '115.ZC109']
df_dict = ef.futures.get_quote_history(quote_ids)
```

Returns historical price data for futures contracts.

Sources: [README.md:438-488]()

## Advanced Usage Examples

### Data Integration Diagram

The following diagram illustrates how to integrate data from different modules for comprehensive analysis:

```mermaid
flowchart TD
    subgraph "Data Retrieval"
        Stock["ef.stock.get_quote_history()"] --> StockData[("Stock Price\nDataFrame")]
        Fund["ef.fund.get_quote_history()"] --> FundData[("Fund NAV\nDataFrame")]
        Holdings["ef.fund.get_invest_position()"] --> PortfolioData[("Fund Holdings\nDataFrame")]
        Market["ef.stock.get_realtime_quotes()"] --> MarketData[("Market Data\nDataFrame")]
    end
    
    subgraph "Data Processing"
        StockData --> Clean["Data Cleaning\n- Handle missing values\n- Convert dates\n- Format numbers"]
        FundData --> Clean
        PortfolioData --> Join["Data Integration\n- Merge holdings with prices\n- Calculate weighted returns\n- Compare fund vs holdings"]
        MarketData --> Filter["Filtering\n- Industry filter\n- Financial metrics\n- Performance thresholds"]
    end
    
    subgraph "Analysis"
        Clean --> Compare["Performance Comparison\n- Stock vs Fund\n- Benchmark analysis"]
        Join --> Attribution["Performance Attribution\n- Holdings contribution\n- Sector analysis"]
        Filter --> Screening["Stock Screening\n- Fundamental filters\n- Technical indicators"]
    end
```

Sources: [examples/stock.ipynb:1-817](), [examples/fund.ipynb:1-587]()

### Module Relationship and Usage Flow

This diagram shows the key functions across different modules and how they relate to typical analysis workflows:

```mermaid
graph TD
    User(["User Code"]) --> Import["import efinance as ef"]
    
    Import --> StockModule["Stock Module"]
    Import --> FundModule["Fund Module"]
    Import --> BondModule["Bond Module"]
    Import --> FuturesModule["Futures Module"]
    
    subgraph "Stock Analysis Flow"
        StockModule --> S1["get_quote_history()\nHistorical prices"]
        StockModule --> S2["get_realtime_quotes()\nCurrent market data"]
        StockModule --> S3["get_base_info()\nFundamentals"]
        S1 --> ST1["Technical Analysis\n- Moving averages\n- Volume analysis\n- Price patterns"]
        S2 --> ST2["Market Monitoring\n- Sector performance\n- Market breadth\n- Volatility"]
        S3 --> ST3["Fundamental Analysis\n- Valuation metrics\n- Financial health\n- Growth rates"]
    end
    
    subgraph "Fund Analysis Flow"
        FundModule --> F1["get_quote_history()\nHistorical NAV"]
        FundModule --> F2["get_invest_position()\nHoldings"]
        FundModule --> F3["get_industry_distribution()\nSector allocation"]
        F1 --> FT1["Performance Analysis\n- Returns\n- Volatility\n- Sharpe ratio"]
        F2 --> FT2["Holdings Analysis\n- Concentration\n- Top contributors\n- Position changes"]
        F3 --> FT3["Sector Analysis\n- Sector weights\n- Sector performance\n- Market trends"]
    end
    
    subgraph "Integrated Analysis"
        ST1 --> Combined["Comprehensive Analysis"]
        ST2 --> Combined
        ST3 --> Combined
        FT1 --> Combined
        FT2 --> Combined
        FT3 --> Combined
    end
```

Sources: [README.md:1-547]()

### Example: Comparing Stock and Fund Performance

This example shows how to compare a stock's performance with a fund that invests in it:

```python
import efinance as ef
import pandas as pd
import matplotlib.pyplot as plt

# Get stock data for Guizhou Maotai
maotai_df = ef.stock.get_quote_history('600519', beg='20200101', end='20210101')

# Get fund data for Baijiu Index Fund
baijiu_fund_df = ef.fund.get_quote_history('161725')

# Filter fund data to match stock data date range
baijiu_fund_df['日期'] = pd.to_datetime(baijiu_fund_df['日期'])
fund_filtered = baijiu_fund_df[(baijiu_fund_df['日期'] >= '2020-01-01') & 
                              (baijiu_fund_df['日期'] <= '2021-01-01')]

# Normalize data for comparison (starting value = 100)
first_stock_price = maotai_df.iloc[0]['收盘']
first_fund_nav = fund_filtered.iloc[-1]['单位净值']

maotai_df['normalized'] = maotai_df['收盘'] / first_stock_price * 100
fund_filtered['normalized'] = fund_filtered['单位净值'] / first_fund_nav * 100

# Plot comparison
plt.figure(figsize=(12, 6))
plt.plot(maotai_df['日期'], maotai_df['normalized'], label='Guizhou Maotai')
plt.plot(fund_filtered['日期'], fund_filtered['normalized'], label='Baijiu Index Fund')
plt.legend()
plt.title('Comparison: Stock vs Fund Performance (2020)')
plt.grid(True)
plt.show()
```

Sources: [examples/stock.ipynb:1-817](), [examples/fund.ipynb:1-587]()

### Example: Building a Simple Stock Screener

```python
import efinance as ef
import pandas as pd

# Get real-time market data
market_data = ef.stock.get_realtime_quotes()

# Get quarterly performance data
performance = ef.stock.get_all_company_performance()

# Merge datasets
merged = pd.merge(market_data, performance, on='股票代码', how='inner')

# Define screening criteria
criteria = (
    (merged['动态市盈率'] > 0) &  # Positive P/E
    (merged['动态市盈率'] < 30) &  # P/E below 30
    (merged['净利润同比增长'] > 20) &  # Profit growth > 20%
    (merged['换手率'] > 1) &  # Reasonable liquidity
    (merged['涨跌幅'] < 0)  # Currently down (potential opportunity)
)

# Apply filter and select columns
screened_stocks = merged[criteria][['股票代码', '股票名称', '最新价', '涨跌幅', 
                                  '动态市盈率', '净利润同比增长', '净利润']]

# Sort by profit growth
screened_stocks = screened_stocks.sort_values('净利润同比增长', ascending=False)

print(f"Found {len(screened_stocks)} stocks matching criteria")
print(screened_stocks.head(10))
```

Sources: [README.md:171-190](), [README.md:233-253]()

## Data Processing Flow

The following diagram illustrates how data is processed within the `efinance` system:

```mermaid
flowchart LR
    subgraph "User Request"
        UserCode["User Code"] --> |"API Call"| EfinanceFunc["efinance Function"]
    end
    
    subgraph "Data Acquisition"
        EfinanceFunc --> |"HTTP Request"| EastmoneyAPI[("Eastmoney API")]
        EastmoneyAPI --> |"JSON Response"| RawJSON["Raw JSON Data"]
    end
    
    subgraph "Data Processing"
        RawJSON --> ExtractData["Extract Data\n(jsonpath)"]
        ExtractData --> CleanData["Clean Data\n- Remove invalid entries\n- Format dates"]
        CleanData --> TypeConversion["Type Conversion\n(to_numeric)"]
        TypeConversion --> ColumnRename["Column Renaming"]
        ColumnRename --> FinalDF["Final DataFrame"]
    end
    
    FinalDF --> UserCode
```

Sources: [README.md:1-548]()

## Conclusion

The `efinance` library provides a comprehensive set of tools for retrieving and analyzing financial data from Chinese markets. By combining data from different modules, users can perform sophisticated analyses of stocks, funds, bonds, and futures. The examples in this document demonstrate the basic usage patterns as well as more advanced analytical techniques.

For more detailed information on each module's capabilities, refer to the specific module documentation pages.