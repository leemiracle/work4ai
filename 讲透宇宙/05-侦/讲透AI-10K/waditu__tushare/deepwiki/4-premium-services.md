<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 4 Premium Services · fetched 2026-11-19 -->

# Premium Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tushare/VERSION.txt](tushare/VERSION.txt)
- [tushare/pro/client.py](tushare/pro/client.py)
- [tushare/pro/data_pro.py](tushare/pro/data_pro.py)
- [tushare/trader/__init__.py](tushare/trader/__init__.py)
- [tushare/trader/trader.py](tushare/trader/trader.py)
- [tushare/trader/utils.py](tushare/trader/utils.py)
- [tushare/trader/vars.py](tushare/trader/vars.py)
- [tushare/util/upass.py](tushare/util/upass.py)

</details>



This document describes the premium services available within the TuShare financial data platform. TuShare offers enhanced data access and trading capabilities through two main premium services: TuShare Pro API and Trader API. For information about the free data services, see [Overview of TuShare](#1).

## Overview of Premium Services

TuShare provides two premium service offerings that extend beyond the capabilities of the standard free API:

```mermaid
flowchart TD
    subgraph "TuShare Premium Services"
        ProAPI["TuShare Pro API"]
        TraderAPI["Trader API"]
    end
    
    subgraph "Functionality"
        EnhancedData["Enhanced Financial Data"]
        HistoricalData["Expanded Historical Data"]
        RealTimeTrading["Real-Time Trading"]
        AccountManagement["Account Management"]
    end
    
    ProAPI --> EnhancedData
    ProAPI --> HistoricalData
    TraderAPI --> RealTimeTrading
    TraderAPI --> AccountManagement
    
    subgraph "Authentication"
        TokenAuth["Token-based Authentication"]
        BrokerAuth["Broker Credentials"]
    end
    
    ProAPI --> TokenAuth
    TraderAPI --> BrokerAuth
```

Sources: [tushare/pro/data_pro.py](), [tushare/trader/trader.py]()

The premium services provide the following key benefits:

1. **Extended data coverage** - Access to a wider range of financial instruments and data points
2. **Higher frequency updates** - More timely data for market analysis
3. **Real-time trading capabilities** - Ability to execute trades programmatically
4. **Account management** - Programmatic access to portfolio and account information

## TuShare Pro API

The TuShare Pro API provides enhanced data services with more comprehensive financial information and higher frequency updates than the free version.

### Authentication and Setup

The Pro API uses token-based authentication. Users need to obtain a token from the TuShare platform and configure it before using the service.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "TuShare Client" as T
    participant "Token Manager" as M
    participant "Pro API Server" as S
    
    U->>T: Initialize pro_api()
    T->>M: get_token()
    alt Token exists
        M-->>T: Return token
    else No token
        M-->>T: Return None
        T-->>U: Raise Exception
    end
    T->>S: Initialize DataApi with token
    S-->>T: Authenticate
    T-->>U: Return Pro API instance
```

Sources: [tushare/pro/data_pro.py:21-31](), [tushare/util/upass.py:16-31]()

To set up the Pro API, users must:

1. Obtain a token from the TuShare platform
2. Set the token using the `set_token()` function
3. Initialize the API using `pro_api()`

```python
# Set token (only needed once)
import tushare as ts
ts.set_token('your_token_here')

# Initialize Pro API
pro = ts.pro_api()
```

### Data Access Functions

The Pro API provides access to various financial data through specialized functions. The core function is `pro_bar()`, which retrieves time-series data across multiple asset classes.

```mermaid
flowchart TD
    proAPI["pro_api()"] --> DataAPI["DataApi Class"]
    
    subgraph "Data Access Methods"
        proBar["pro_bar()"]
        query["query()"]
        daily["daily()"]
        weekly["weekly()"]
        monthly["monthly()"]
        indexDaily["index_daily()"]
        futDaily["fut_daily()"]
        fundDaily["fund_daily()"]
        coinbar["coinbar()"]
    end
    
    proAPI --> proBar
    DataAPI --> query
    
    proBar --> |"asset='E'"| daily
    proBar --> |"freq='W'"| weekly
    proBar --> |"freq='M'"| monthly
    proBar --> |"asset='I'"| indexDaily
    proBar --> |"asset='FT'"| futDaily
    proBar --> |"asset='FD'"| fundDaily
    proBar --> |"asset='C'"| coinbar
```

Sources: [tushare/pro/data_pro.py:34-140](), [tushare/pro/client.py:17-51]()

The `pro_bar()` function supports different asset types:

| Asset Code | Description | Example |
|------------|-------------|---------|
| 'E' | Stocks and ETFs | '000001.SZ' |
| 'I' | Indices | '000905.SH' |
| 'FT' | Futures | 'CU1811.SHF' |
| 'FD' | Funds | '150023.SZ' |
| 'O' | Options | - |
| 'C' | Cryptocurrencies | 'btcusdt' |

The function also supports various frequencies ('D' for daily, 'W' for weekly, 'M' for monthly) and adjustments (qfq: forward-adjusted, hfq: backward-adjusted).

Example usage:

```python
# Get daily data for a stock with qfq adjustment and 5, 10, 15-day moving averages
df = pro_bar(ts_code='000001.SZ', start_date='20180101', end_date='20181231', adj='qfq', ma=[5, 10, 15])

# Get weekly data for an index
df = pro_bar(ts_code='000905.SH', start_date='20180101', end_date='20181231', asset='I', freq='W')
```

## Trader API

The Trader API provides real-time trading capabilities, allowing users to programmatically execute trades and manage their accounts.

### Setup and Authentication

The Trader API uses broker-specific credentials for authentication. Users need to set up their broker information before using the service.

```mermaid
flowchart TD
    subgraph "Trader API Setup"
        setBroker["set_broker()"]
        getBroker["get_broker()"]
        traderInit["TraderAPI()"]
        login["login()"]
    end
    
    setBroker --> |"Store credentials"| BrokerStore[("Broker credentials\nstorage")]
    traderInit --> |"Initialize with\nbroker name"| getBroker
    getBroker --> |"Retrieve credentials"| BrokerStore
    traderInit --> login
    login --> |"Authenticate with\nbroker server"| BrokerServer["Broker Trading Server"]
```

Sources: [tushare/trader/trader.py:20-75](), [tushare/util/upass.py:34-56]()

To set up the Trader API:

1. Set broker credentials using `set_broker()`
2. Initialize the `TraderAPI` with the broker name
3. Call the `login()` method to authenticate

```python
import tushare as ts

# Set broker credentials (only needed once)
ts.set_broker(broker='broker_name', user='your_username', passwd='your_password')

# Initialize Trader API
trader = ts.TraderAPI(broker='broker_name')
trader.login()
```

### Trading Operations

The Trader API provides functions for executing trades and managing positions.

```mermaid
classDiagram
    class TraderAPI {
        +login()
        +buy(stkcode, price, count, amount)
        +sell(stkcode, price, count, amount)
        +cancel(ordersno, orderdate)
        +position()
        +entrust_list()
        +deal_list(begin, end)
        +baseinfo()
    }
    
    TraderAPI --> "BrokerServer" : Communicates with
    
    class Trading {
        Operations
    }
    
    class Account {
        Information
    }
    
    Trading <|-- buy
    Trading <|-- sell
    Trading <|-- cancel
    
    Account <|-- position
    Account <|-- entrust_list
    Account <|-- deal_list
    Account <|-- baseinfo
```

Sources: [tushare/trader/trader.py:106-315]()

The main trading operations include:

1. **Buy** - Purchase securities using the `buy()` method
   ```python
   # Buy 100 shares of stock '000001' at price 10.5
   trader.buy(stkcode='000001', price=10.5, count=100)
   ```

2. **Sell** - Sell securities using the `sell()` method
   ```python
   # Sell 100 shares of stock '000001' at price 11.0
   trader.sell(stkcode='000001', price=11.0, count=100)
   ```

3. **Cancel** - Cancel pending orders using the `cancel()` method
   ```python
   # Cancel an order
   trader.cancel(ordersno='123456', orderdate='20180101')
   ```

### Account Management

The Trader API also provides functions for monitoring account information and trade history:

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `position()` | Get current positions | stkcode, stkname, stkqty, stkavl, lastprice, costprice, income |
| `entrust_list()` | Get pending orders | ordersno, stkcode, stkname, bsflagState, orderqty, matchqty, orderprice, operdate, opertime, orderdate, state |
| `deal_list()` | Get transaction history | ordersno, matchcode, trddate, matchtime, stkcode, stkname, bsflagState, orderprice, matchprice, orderqty, matchqty, matchamt |
| `baseinfo()` | Get account information | fundid, gpsz, fundvalue, jihelicai, fundbal, marketvalue, fundavl, daixiao, otc |

Sources: [tushare/trader/trader.py:176-315]()

Example usage:

```python
# Get current positions
positions = trader.position()

# Get pending orders
orders = trader.entrust_list()

# Get transaction history
transactions = trader.deal_list(begin='20180101', end='20181231')

# Get account information
account = trader.baseinfo()
```

## Integration Architecture

The premium services can be integrated into a complete financial data and trading system:

```mermaid
flowchart TD
    User["User Application"] --> ProAPI["Pro API"]
    User --> TraderAPI["Trader API"]
    
    subgraph "Data Flow"
        ProAPI --> |"Request data"| ProServer["TuShare Pro Server"]
        ProServer --> |"Return data"| ProAPI
        TraderAPI --> |"Submit orders"| BrokerServer["Broker Server"]
        BrokerServer --> |"Confirm execution"| TraderAPI
    end
    
    subgraph "Authentication"
        TokenManager["Token Manager\nupass.py"] --> ProAPI
        BrokerManager["Broker Manager\nupass.py"] --> TraderAPI
    end
    
    ProAPI --> Analysis["Data Analysis"]
    Analysis --> TradingStrategy["Trading Strategy"]
    TradingStrategy --> TraderAPI
```

Sources: [tushare/pro/data_pro.py](), [tushare/trader/trader.py](), [tushare/util/upass.py]()

This integration allows users to:

1. Retrieve comprehensive market data using the Pro API
2. Analyze the data to develop trading strategies
3. Execute those strategies using the Trader API
4. Monitor performance and adjust accordingly

## Additional Requirements

### Dependencies

The premium services require the following dependencies:

- pandas >= 0.18.0
- requests >= 2.0.0
- simplejson >= 3.16.0

For the Trader API's verification code recognition functionality:
- PIL (Pillow)
- pytesseract

Sources: [requirements.txt](), [tushare/trader/utils.py:28-36]()

### Security Considerations

- The Pro API token and broker credentials should be kept secure
- The Trader API includes safety measures like a heartbeat mechanism to maintain connection security
- Users should carefully test trading strategies before implementing them with real funds

Sources: [tushare/trader/trader.py:85-96]()

## Conclusion

TuShare's premium services provide powerful capabilities for financial data analysis and automated trading. The Pro API offers comprehensive market data, while the Trader API enables programmatic trading execution. Together, these services form a complete ecosystem for algorithmic trading and quantitative finance applications.

For more information on the specific data available through the Pro API, see [TuShare Pro API](#4.1). For more details on trading functionality, see [Trader API](#4.2).

---

