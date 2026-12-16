<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 2 Stock Data System · fetched 2026-11-19 -->

# Stock Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/main_pic_min.png](docs/_static/main_pic_min.png)
- [docs/classifying.rst](docs/classifying.rst)
- [docs/donate.rst](docs/donate.rst)
- [docs/preface.rst](docs/preface.rst)
- [docs/trading.rst](docs/trading.rst)
- [tushare/stock/cons.py](tushare/stock/cons.py)
- [tushare/stock/trading.py](tushare/stock/trading.py)

</details>



The Stock Data System is the core component of TuShare that provides comprehensive access to Chinese stock market data. This system offers functionality for retrieving historical and real-time trading data, fundamental financial data, reference information, and various stock classifications. It serves as the foundation for financial analysis and quantitative research within the TuShare ecosystem.

For information about alternative markets like futures or funds, see [Alternative Markets](#3). For macroeconomic indicators, see [Macroeconomic Indicators](#2.7).

## System Architecture

The Stock Data System consists of multiple interconnected components designed to efficiently retrieve, process, and deliver stock market data to users.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Stock Data System"
        Trading["Trading Module"]
        Fundamental["Fundamental Module"]
        Reference["Reference Module"]
        Classification["Classification Module"]
        Billboard["Billboard Module"]
        
        Constants["Constants and Configuration"]
        Utils["Utility Functions"]
    end
    
    User["User Application"] --> |"API Calls"| Trading
    User --> |"API Calls"| Fundamental
    User --> |"API Calls"| Reference
    User --> |"API Calls"| Classification
    User --> |"API Calls"| Billboard
    
    Trading --> |"Uses"| Constants
    Trading --> |"Uses"| Utils
    Fundamental --> |"Uses"| Constants
    Reference --> |"Uses"| Constants
    Classification --> |"Uses"| Constants
    Billboard --> |"Uses"| Constants
    
    subgraph "External Data Sources"
        Sina["Sina Finance"]
        NetEase["NetEase Finance"]
        EastMoney["East Money"]
        Exchanges["Stock Exchanges"]
        ifeng["ifeng Finance"]
    end
    
    Trading --> |"Retrieves Data"| Sina
    Trading --> |"Retrieves Data"| NetEase
    Trading --> |"Retrieves Data"| ifeng
    Trading --> |"Retrieves Data"| Exchanges
    Fundamental --> |"Retrieves Data"| Sina
    Reference --> |"Retrieves Data"| Sina
    Classification --> |"Retrieves Data"| Sina
    
    subgraph "Data Storage"
        DataFrame["Pandas DataFrame"]
        Storage["Optional Storage\n(CSV, SQL, etc.)"]
    end
    
    Trading --> |"Returns"| DataFrame
    Fundamental --> |"Returns"| DataFrame
    Reference --> |"Returns"| DataFrame
    Classification --> |"Returns"| DataFrame
    Billboard --> |"Returns"| DataFrame
    
    DataFrame --> |"Can be saved to"| Storage
```

Sources: [tushare/stock/trading.py:1-27](), [tushare/stock/cons.py:1-50]()

## Main Components

The Stock Data System consists of several key modules that work together to provide comprehensive stock market data access:

### 1. Trading Data Module

This core component provides historical and real-time trading data for stocks, including:
- Daily, weekly, and monthly K-line data
- Minute-level data (5min, 15min, 30min, 60min)
- Real-time quotes and tick data
- Transaction details (tick-by-tick)
- Market indices

Key functions include:
- `get_hist_data()`: Retrieves historical trading data with various time frequencies
- `get_realtime_quotes()`: Gets real-time stock quotes
- `get_today_all()`: Retrieves current trading data for all stocks
- `get_tick_data()`: Gets historical transaction details
- `get_index()`: Retrieves market index data

Sources: [tushare/stock/trading.py:32-611]()

### 2. Fundamental Data Module

Provides financial and fundamental information about companies:
- Financial statements
- Performance indicators
- Profit data
- Growth metrics
- Cash flow information

### 3. Reference Data Module

Provides supplementary stock market information:
- Stock basics (listing date, industry, etc.)
- IPO information
- Dividend data
- Rights issue information

### 4. Classification Module

Organizes stocks into various classifications:
- Industry classifications
- Concept classifications 
- Regional classifications
- Special board classifications (SME board, ChiNext board)
- Index constituent stocks (e.g., CSI 300, SSE 50)

### 5. Constants and Configuration

Centralized storage for system configuration, including:
- API URLs
- Data column definitions
- Market codes
- Data source mappings

Sources: [tushare/stock/cons.py:9-348]()

## Data Flow and Processing

### Data Acquisition Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant API as "TuShare API"
    participant Trading as "Trading Module"
    participant Network as "Network Utilities"
    participant DataSource as "External Data Source"
    participant DataFrame as "DataFrame Processing"
    
    User->>API: Call function (e.g., get_hist_data)
    API->>Trading: Forward request with parameters
    Trading->>Network: Create HTTP request
    Network->>DataSource: Send request
    DataSource->>Network: Return raw data
    Network->>Trading: Return response
    Trading->>DataFrame: Parse & transform data
    DataFrame->>Trading: Structured DataFrame
    Trading->>API: Return processed DataFrame
    API->>User: Return final result
```

Sources: [tushare/stock/trading.py:32-100](), [tushare/stock/trading.py:324-394]()

### Data Source Integration

The Stock Data System integrates with multiple external data sources to provide comprehensive market information:

| Data Source | Data Types | Integration Method |
|-------------|------------|-------------------|
| Sina Finance | Real-time quotes, Historical data, Stock info | HTTP API |
| ifeng Finance | K-line data, Historical data | HTTP API |
| NetEase Finance | Tick data, Transaction details | HTTP API |
| Stock Exchanges | Index data, Official listings | HTTP API |
| East Money | Large transaction data | HTTP API |

The system dynamically selects appropriate data sources based on:
- Data type requested
- Time period
- Data availability
- Source reliability

Sources: [tushare/stock/cons.py:19-33](), [tushare/stock/cons.py:79-87]()

## Key Data Types

The Stock Data System provides access to various types of stock market data through specialized functions:

### Historical Trading Data

```mermaid
graph TD
    subgraph "Historical Data Types"
        D["Daily Data"]
        W["Weekly Data"]
        M["Monthly Data"]
        Min5["5-Minute Data"]
        Min15["15-Minute Data"]
        Min30["30-Minute Data"]
        Min60["60-Minute Data"]
    end
    
    subgraph "Access Functions"
        get_hist_data["get_hist_data()"]
        get_k_data["get_k_data()"]
        get_h_data["get_h_data()"]
    end
    
    get_hist_data --> D
    get_hist_data --> W
    get_hist_data --> M
    get_hist_data --> Min5
    get_hist_data --> Min15
    get_hist_data --> Min30
    get_hist_data --> Min60
    
    get_k_data --> D
    get_k_data --> W
    get_k_data --> M
    get_k_data --> Min5
    get_k_data --> Min15
    get_k_data --> Min30
    get_k_data --> Min60
    
    get_h_data --> |"Historical with adjustments"| D
    
    subgraph "Adjustment Types"
        qfq["Forward Adjustment"]
        hfq["Backward Adjustment"]
        none["No Adjustment"]
    end
    
    get_h_data --> qfq
    get_h_data --> hfq
    get_h_data --> none
```

Sources: [tushare/stock/trading.py:32-100](), [tushare/stock/trading.py:397-509](), [tushare/stock/trading.py:624-707]()

### DataFrame Structure Example

The system returns data in pandas DataFrame format. For example, the historical data function returns:

| Column | Description |
|--------|-------------|
| date | Trading date (index) |
| open | Opening price |
| high | Highest price |
| low | Lowest price |
| close | Closing price |
| volume | Trading volume |
| price_change | Price change |
| p_change | Price change percentage |
| ma5, ma10, ma20 | Moving averages (5, 10, 20 days) |
| v_ma5, v_ma10, v_ma20 | Volume moving averages |
| turnover | Turnover rate |

Sources: [tushare/stock/trading.py:53-57](), [tushare/stock/cons.py:63-66]()

### Real-time Data

Real-time data functions like `get_realtime_quotes()` and `get_today_all()` provide current market information with minimal delay:

| Function | Purpose | Update Frequency |
|----------|---------|------------------|
| `get_today_all()` | Current trading data for all stocks | Daily |
| `get_realtime_quotes()` | Real-time quotes for specified stocks | Real-time (seconds) |
| `get_today_ticks()` | Intraday transaction details | Real-time (minutes) |
| `get_index()` | Current market index data | Real-time (minutes) |

Sources: [tushare/stock/trading.py:305-321](), [tushare/stock/trading.py:324-394](), [tushare/stock/trading.py:232-302](), [tushare/stock/trading.py:578-611]()

## Implementation Details

### URL Pattern Mechanism

The system uses a structured approach to manage API endpoints:

```mermaid
graph TD
    subgraph "URL Component Management"
        PT["P_TYPE - Protocol types"]
        DOMAINS["DOMAINS - Domain names"]
        PAGES["PAGES - Page paths"]
        KTYPES["K_TYPE - K-line types"]
    end
    
    subgraph "URL Construction"
        ConstructURL["URL Construction Logic"]
    end
    
    PT --> ConstructURL
    DOMAINS --> ConstructURL
    PAGES --> ConstructURL
    KTYPES --> ConstructURL
    
    ConstructURL --> |"e.g."| ExampleURL["http://api.finance.ifeng.com/akdaily?code=sh600848&type=last"]
    
    subgraph "Request Handling"
        RequestObj["Request Object"]
        Response["Response Data"]
        DataParsing["Data Parsing"]
    end
    
    ConstructURL --> RequestObj
    RequestObj --> Response
    Response --> DataParsing
    DataParsing --> |"Return"| DataFrame["pandas DataFrame"]
```

Sources: [tushare/stock/cons.py:19-45](), [tushare/stock/trading.py:57-66]()

### Error Handling and Retry Mechanism

The system implements robust error handling with automatic retries for network failures:

```mermaid
flowchart TD
    Start["Function Call"] --> InitRetry["Initialize retry_count"]
    InitRetry --> TryRequest["Attempt HTTP Request"]
    TryRequest --> CheckSuccess{"Success?"}
    
    CheckSuccess -->|"Yes"| ParseData["Parse Data"]
    CheckSuccess -->|"No"| CheckRetries{"Retries left?"}
    
    CheckRetries -->|"Yes"| DecrementRetry["Decrement retry_count\nPause for specified time"]
    CheckRetries -->|"No"| RaiseError["Raise IO Error"]
    
    DecrementRetry --> TryRequest
    ParseData --> ReturnData["Return DataFrame"]
    
    RaiseError --> End["End"]
    ReturnData --> End
```

Sources: [tushare/stock/trading.py:67-99](), [tushare/stock/cons.py:191-196]()

## Code to Function Mapping

The following table maps key functions to their implementations:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `get_hist_data()` | Historical trading data | [tushare/stock/trading.py:32-100]() |
| `get_tick_data()` | Historical tick data | [tushare/stock/trading.py:135-187]() |
| `get_today_ticks()` | Current day's tick data | [tushare/stock/trading.py:232-302]() |
| `get_realtime_quotes()` | Real-time market data | [tushare/stock/trading.py:324-394]() |
| `get_h_data()` | Historical data with adjustments | [tushare/stock/trading.py:397-509]() |
| `get_index()` | Market index data | [tushare/stock/trading.py:578-611]() |
| `get_k_data()` | K-line data with options | [tushare/stock/trading.py:624-707]() |
| `get_today_all()` | Current trading data for all stocks | [tushare/stock/trading.py:305-321]() |
| `get_sina_dd()` | Large transaction details | [tushare/stock/trading.py:190-229]() |

## Constants and Configuration

The system uses constants for configuration, making it easy to adapt to changes in external data sources:

| Constant Type | Purpose | Examples |
|--------------|---------|----------|
| Time Periods | Define data frequencies | `K_LABELS` (D/W/M), `K_MIN_LABELS` (5/15/30/60) |
| URL Components | Build API request URLs | `P_TYPE`, `DOMAINS`, `PAGES` |
| Column Definitions | Define DataFrame structure | `DAY_PRICE_COLUMNS`, `TICK_COLUMNS`, `LIVE_DATA_COLS` |
| Market Codes | Identify markets/exchanges | `INDEX_LIST`, `INDEX_LABELS` |
| Retry Settings | Configure error handling | `retry_count`, `pause` parameters |

Sources: [tushare/stock/cons.py:10-16](), [tushare/stock/cons.py:19-45](), [tushare/stock/cons.py:46-73]()

## Integration with Other Systems

The Stock Data System integrates with other components of TuShare:

```mermaid
graph TD
    subgraph "Stock Data System"
        Trading["Trading Module"]
        Fundamental["Fundamental Module"]
        Reference["Reference Module"]
        Classification["Classification Module"]
    end
    
    subgraph "Related TuShare Systems"
        Macro["Macroeconomic Data"]
        Futures["Futures & Fund System"]
        Shibor["SHIBOR Data"]
        Utility["Utility Modules"]
        Pro["TuShare Pro API"]
    end
    
    Trading --> |"Uses"| Utility
    Fundamental --> |"Uses"| Utility
    Trading --> |"Complements"| Macro
    Trading --> |"Complements"| Futures
    Trading --> |"Related to"| Shibor
    Trading --> |"Enhanced by"| Pro
    Fundamental --> |"Enhanced by"| Pro
    Reference --> |"Enhanced by"| Pro
    
    subgraph "External Systems Integration"
        UserApp["User Applications"]
        DataAnalysis["Data Analysis Tools"]
        Storage["Storage Systems"]
    end
    
    Trading --> UserApp
    Trading --> DataAnalysis
    Trading --> Storage
```

Sources: [tushare/stock/trading.py:11-29]()

## Summary

The Stock Data System forms the core of TuShare's functionality, providing comprehensive access to Chinese stock market data through a clean, Pythonic API. It handles the complexities of interacting with multiple data sources, data cleaning, and transformation, allowing users to focus on analysis rather than data acquisition. The system returns data in pandas DataFrame format, making it highly compatible with the broader Python data analysis ecosystem.

The modular design with centralized configuration enables easy maintenance and adaptation to changes in external data sources, ensuring the long-term reliability of the system.

---

