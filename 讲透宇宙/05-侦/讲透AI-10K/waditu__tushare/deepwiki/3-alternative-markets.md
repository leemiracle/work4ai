<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 3 Alternative Markets · fetched 2026-11-19 -->

# Alternative Markets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)
- [test/nav_test.py](test/nav_test.py)
- [tushare/coins/market.py](tushare/coins/market.py)
- [tushare/fund/cons.py](tushare/fund/cons.py)
- [tushare/fund/nav.py](tushare/fund/nav.py)
- [tushare/futures/__init__.py](tushare/futures/__init__.py)
- [tushare/futures/cons.py](tushare/futures/cons.py)
- [tushare/futures/domestic.py](tushare/futures/domestic.py)

</details>



The Alternative Markets module in TuShare provides access to financial market data beyond traditional stock markets. This includes futures contracts, investment funds, interbank offered rates, and cryptocurrency markets. These alternative markets offer different investment vehicles, risk profiles, and trading opportunities compared to standard equity markets.

For information about the main stock market data, see [Stock Data System](#2).

## Overview

The Alternative Markets module comprises several subsystems that connect to different data sources to retrieve market information for various non-equity financial instruments. The system allows users to obtain historical and real-time data for analysis, research, and trading purposes.

```mermaid
graph TD
    subgraph "Alternative Markets"
        Futures["Futures Markets Module"]
        Funds["Fund NAV Module"]
        Shibor["SHIBOR Module"]
        Crypto["Cryptocurrency Module"]
    end
    
    Futures --> FuturesExchanges["Exchange Data Sources"]
    FuturesExchanges --> CFFEX["China Financial\nFutures Exchange"]
    FuturesExchanges --> SHFE["Shanghai Futures\nExchange"]
    FuturesExchanges --> CZCE["Zhengzhou Commodity\nExchange"]
    FuturesExchanges --> DCE["Dalian Commodity\nExchange"]
    
    Funds --> SinaFunds["Sina Finance Fund Data"]
    
    Shibor --> ShiborOrg["SHIBOR.org"]
    
    Crypto --> CryptoExchanges["Cryptocurrency Exchanges"]
    CryptoExchanges --> Huobi["Huobi Exchange"]
    CryptoExchanges --> OKCoin["OKCoin Exchange"]
    CryptoExchanges --> CHBTC["CHBTC Exchange"]
    
    User[/"User Application"/] --> |"import tushare as ts"| TuShare["TuShare API"]
    TuShare --> Futures
    TuShare --> Funds
    TuShare --> Shibor
    TuShare --> Crypto
```

Sources: `tushare/futures/domestic.py`, `tushare/fund/nav.py`, `tushare/coins/market.py`

## Futures Market Data

The futures market data subsystem provides access to trading information from Chinese futures exchanges. It covers various commodity and financial futures contracts, offering daily trading data including prices, volumes, and open interest.

### Available Exchanges

TuShare supports the following Chinese futures exchanges:

| Exchange Code | Full Name | Description |
|--------------|-----------|-------------|
| CFFEX | China Financial Futures Exchange | Offers financial futures like stock index futures |
| SHFE | Shanghai Futures Exchange | Offers commodity futures like metals and energy |
| CZCE | Zhengzhou Commodity Exchange | Offers agricultural and commodity futures |
| DCE | Dalian Commodity Exchange | Offers agricultural and industrial futures |

### Function Interface

The main function for retrieving futures data is `get_future_daily`, which serves as a unified interface to all supported exchanges:

```mermaid
sequenceDiagram
    participant User
    participant get_future_daily
    participant ExchangeSpecificFunctions
    participant ExchangeAPI
    participant DataFrame
    
    User->>get_future_daily: "Call with market, start, end"
    Note over get_future_daily: "Select appropriate exchange function"
    
    alt market = "CFFEX"
        get_future_daily->>ExchangeSpecificFunctions: "get_cffex_daily"
    else market = "CZCE"
        get_future_daily->>ExchangeSpecificFunctions: "get_czce_daily"
    else market = "SHFE"
        get_future_daily->>ExchangeSpecificFunctions: "get_shfe_daily"
    else market = "DCE"
        get_future_daily->>ExchangeSpecificFunctions: "get_dce_daily"
    end
    
    ExchangeSpecificFunctions->>ExchangeAPI: "HTTP requests with date parameters"
    ExchangeAPI-->>ExchangeSpecificFunctions: "Raw JSON/HTML data"
    ExchangeSpecificFunctions->>ExchangeSpecificFunctions: "Parse and process data"
    ExchangeSpecificFunctions-->>DataFrame: "Convert to DataFrame"
    DataFrame-->>get_future_daily: "Return processed data"
    get_future_daily-->>User: "Return futures DataFrame"
```

Sources: `tushare/futures/domestic.py:401-450`

### Data Fields

The futures data is returned as a pandas DataFrame with the following columns:

| Field | Description |
|-------|-------------|
| symbol | Contract code |
| date | Trading date |
| open | Opening price |
| high | Highest price |
| low | Lowest price |
| close | Closing price |
| volume | Trading volume |
| open_interest | Open interest |
| turnover | Trading value |
| settle | Settlement price |
| pre_settle | Previous settlement price |
| variety | Contract type |

### Usage Example

```python
import tushare as ts

# Get daily data for a specific date range from CFFEX
df = ts.get_future_daily(start='2021-01-01', end='2021-01-10', market='CFFEX')

# Get daily data from SHFE for the current day
df = ts.get_future_daily(market='SHFE')
```

Sources: `tushare/futures/domestic.py`

## Fund NAV Data

The Fund NAV module provides access to Net Asset Value (NAV) data for various types of investment funds in China. This includes open-ended funds, closed-ended funds, and graded subfunds.

### Fund Types

TuShare supports the following types of funds:

| Function | Fund Type | Description |
|----------|-----------|-------------|
| get_nav_open | Open-ended funds | Includes equity, mixed, bond, monetary, and QDII funds |
| get_nav_close | Closed-ended funds | Includes equity and bond funds |
| get_nav_grading | Graded subfunds | Includes fixed income, leveraged, and index funds |

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Fund NAV Data System"
        get_nav_open["get_nav_open()"]
        get_nav_close["get_nav_close()"]
        get_nav_grading["get_nav_grading()"]
        get_nav_history["get_nav_history()"]
        get_fund_info["get_fund_info()"]
    end
    
    SinaAPI["Sina Finance Fund API"]
    DataProcessing["Data Processing Functions"]
    
    User[/"User Application"/]-->get_nav_open
    User-->get_nav_close
    User-->get_nav_grading
    User-->get_nav_history
    User-->get_fund_info
    
    get_nav_open-->|"Request fund count"|SinaAPI
    get_nav_close-->|"Request fund count"|SinaAPI
    get_nav_grading-->|"Request fund count"|SinaAPI
    get_nav_history-->|"Request historical data"|SinaAPI
    get_fund_info-->|"Request fund info"|SinaAPI
    
    SinaAPI-->|"Raw JSON data"|DataProcessing
    DataProcessing-->|"_parse_fund_data()"|PandasDF["Pandas DataFrame"]
    DataProcessing-->|"_parse_nav_history_data()"|PandasDF
    
    PandasDF-->User
    
    style SinaAPI fill:#f9f,stroke:#333
    style DataProcessing fill:#f9f,stroke:#333
```

Sources: `tushare/fund/nav.py:25-419`

### Data Fields

The fund NAV data is returned as a pandas DataFrame with fields including:

#### Open-ended Funds
- symbol: Fund code
- sname: Fund name
- per_nav: Unit NAV
- total_nav: Accumulated NAV
- nav_rate: Growth rate (%)
- nav_date: NAV date
- fund_manager: Fund manager
- jjlx: Fund type
- jjzfe: Fund total shares

#### Historical NAV Data
- date: Publication date
- value: Fund NAV (for equity/mixed/QDII funds) or annual yield (for monetary/bond funds)
- total: Accumulated NAV (for equity/mixed/QDII funds) or 10,000-unit yield (for monetary/bond funds)
- change: NAV growth rate (for equity/mixed/QDII funds)

### Usage Example

```python
import tushare as ts

# Get NAV data for all open-ended funds
open_funds = ts.get_nav_open()

# Get NAV data for equity funds only
equity_funds = ts.get_nav_open('equity')

# Get historical NAV data for a specific fund
hist_data = ts.get_nav_history('000001', start='2020-01-01', end='2020-12-31')

# Get fund information
fund_info = ts.get_fund_info('000001')
```

Sources: `tushare/fund/nav.py`, `tushare/fund/cons.py`

## Cryptocurrency Market Data

The cryptocurrency module provides access to data from major Chinese cryptocurrency exchanges, offering real-time market data for various digital currencies.

### Supported Exchanges

TuShare supports the following cryptocurrency exchanges:

| Code | Exchange | Description |
|------|----------|-------------|
| hb | Huobi | Major Chinese cryptocurrency exchange |
| ok | OKCoin | Large cryptocurrency exchange |
| chbtc | CHBTC | Chinese Bitcoin exchange platform |

### Data Types and Functions

```mermaid
graph LR
    subgraph "Cryptocurrency Data Module"
        coins_tick["coins_tick()"]
        coins_bar["coins_bar()"]
        coins_snapshot["coins_snapshot()"]
        coins_trade["coins_trade()"]
    end
    
    coins_tick -->|"Real-time price data"| TickData["Tick Data\n- Open/High/Low/Close\n- Volume\n- Buy/Sell prices"]
    coins_bar -->|"K-line data"| KlineData["Candlestick Data\n- Date\n- Open/High/Low/Close\n- Volume"]
    coins_snapshot -->|"Order book data"| SnapshotData["Market Depth\n- Asks (sell orders)\n- Bids (buy orders)"]
    coins_trade -->|"Recent trades"| TradeData["Transaction Data\n- Trade ID\n- Price\n- Amount\n- Type (buy/sell)"]
    
    ExchangeAPI["Exchange APIs"] --> coins_tick
    ExchangeAPI --> coins_bar
    ExchangeAPI --> coins_snapshot
    ExchangeAPI --> coins_trade
    
    User[/"User Application"/] --> coins_tick
    User --> coins_bar
    User --> coins_snapshot
    User --> coins_trade
```

Sources: `tushare/coins/market.py:86-249`

### Supported Cryptocurrencies

The main cryptocurrencies supported include:

- BTC (Bitcoin)
- LTC (Litecoin)
- ETH (Ethereum)
- ETC (Ethereum Classic)
- BCC/BCH (Bitcoin Cash)
- EOS (EOS)
- QTUM (Quantum)
- HSR (Hshare)

### Data Period Types

For the `coins_bar` function, the following time periods are supported:

| Code | Description |
|------|-------------|
| D | Daily K-line |
| W | Weekly K-line |
| M | Monthly K-line |
| 1MIN | 1-minute K-line |
| 5MIN | 5-minute K-line |
| 15MIN | 15-minute K-line |
| 30MIN | 30-minute K-line |
| 60MIN | 60-minute K-line |

### Usage Example

```python
import tushare as ts

# Get real-time tick data for Bitcoin from Huobi
btc_tick = ts.coins_tick(broker='hb', code='btc')

# Get daily K-line data for Bitcoin from OKCoin
btc_daily = ts.coins_bar(broker='ok', code='btc', ktype='D')

# Get market depth (order book) for Litecoin
ltc_depth = ts.coins_snapshot(broker='hb', code='ltc', size='10')

# Get recent trade data for Ethereum
eth_trades = ts.coins_trade(broker='chbtc', code='eth')
```

Sources: `tushare/coins/market.py`

## SHIBOR and Interest Rate Data

The SHIBOR (Shanghai Interbank Offered Rate) module provides access to interbank offered rate data, which serves as a reference for financial institutions in China.

Note: The specific implementation details for this module are not available in the provided code files, but the functionality is mentioned in the system architecture and table of contents.

### Usage Example (Conceptual)

```python
import tushare as ts

# Get SHIBOR data
shibor_data = ts.shibor_data()

# Get SHIBOR quote data
shibor_quote = ts.shibor_quote_data()
```

## Conclusion

The Alternative Markets module in TuShare provides a comprehensive set of tools for accessing and analyzing data from various non-equity financial markets. By supporting futures, funds, cryptocurrencies, and interbank rates, it enables users to conduct research and analysis across a diverse range of financial instruments.

The module is designed with a consistent interface pattern, allowing users to easily retrieve data in the form of pandas DataFrames, which can then be used for further analysis or integration with other financial analysis tools.

---

