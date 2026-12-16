<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · extra page Brazilian Market Utilities · fetched 2026-12-07 -->

# Brazilian Market Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/utils/di_utilities.py](market_gym/utils/di_utilities.py)

</details>



This document covers the Brazilian market-specific utilities provided by the `di_utilities` module, which implements functions and classes for working with Brazilian DI1 (Depósito Interbancário) interest rate futures contracts. These utilities handle market calendar calculations, contract expiration logic, and settlement price retrieval from the Brazilian exchange (B3/BVMF).

For information about other utility modules like visualization, see [Visualization](#3.4.1). For details about how these utilities integrate with trading environments, see [Interest Rate Environment](#3.2.2).

## Overview

The `di_utilities` module provides three main categories of functionality:

- **Market Calendar Operations**: Working day calculations using Brazilian business day calendars
- **Contract Mathematics**: DI1 futures contract expiration and pricing calculations  
- **Data Management**: Settlement price retrieval and caching from B3 exchange website

```mermaid
graph TB
    subgraph "Brazilian Market Utilities"
        WD["WorkingDays()"]
        CALC["calulateDI1expirationDays()"]
        PARAM["get_param_to_env()"]
        SETTLE["Settlements class"]
    end
    
    subgraph "Data Sources"
        DU_FILE["data/misc/du.txt"]
        CONFIG_FILE["data/misc/config.txt"] 
        AJUSTES_FILE["data/misc/ajustes.tsv"]
        B3_WEB["B3 Exchange Website"]
    end
    
    subgraph "Environment Integration"
        YIELD_ENV["YieldCrvEnv"]
        ENV_SETUP["Environment Parameter Setup"]
    end
    
    WD --> DU_FILE
    CALC --> CONFIG_FILE
    CALC --> DU_FILE
    PARAM --> SETTLE
    PARAM --> CALC
    SETTLE --> AJUSTES_FILE
    SETTLE --> B3_WEB
    
    PARAM --> ENV_SETUP
    ENV_SETUP --> YIELD_ENV
```

Sources: [market_gym/utils/di_utilities.py:1-324]()

## Market Calendar System

The working days calculation system uses Brazilian market calendar data to compute business days between dates, which is essential for interest rate calculations in the Brazilian market.

### Core Calendar Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `WorkingDays()` | Calculate business days between two dates | `s_start`, `s_end`, `df_du`, `b_returnDF` |
| `truncate()` | Round financial values to specified decimal places | `f`, `n` |

```mermaid
graph LR
    subgraph "Calendar Data Loading"
        DU_TXT["du.txt"] --> DF_DU["DF_DU DataFrame"]
        CONFIG_TXT["config.txt"] --> DF_CONFIG["DF_CONFIG DataFrame"]
    end
    
    subgraph "Working Days Calculation"
        START_DATE["Start Date"] --> WD_FUNC["WorkingDays()"]
        END_DATE["End Date"] --> WD_FUNC
        DF_DU --> WD_FUNC
        WD_FUNC --> BUS_DAYS["Business Days Count"]
        WD_FUNC --> DATE_RANGE["Date Range DataFrame"]
    end
    
    subgraph "Date Processing"
        STR_INPUT["String Dates<br/>dd/mm/yyyy"] --> DATE_CONV["Date Conversion"]
        TS_INPUT["Timestamp Objects"] --> DATE_CONV
        DATE_CONV --> WD_FUNC
    end
```

The `WorkingDays()` function handles multiple input formats and can return either a count of business days or a DataFrame containing all valid dates in the range [market_gym/utils/di_utilities.py:34-69]().

Sources: [market_gym/utils/di_utilities.py:21-28](), [market_gym/utils/di_utilities.py:34-69](), [market_gym/utils/di_utilities.py:72-78]()

## DI1 Contract Calculations

The module provides specialized functions for calculating DI1 futures contract parameters, which are central to Brazilian interest rate trading.

### Contract Expiration Logic

The `calulateDI1expirationDays()` function extracts contract information from instrument names and calculates days to expiration:

```mermaid
graph TB
    subgraph "Contract Name Parsing"
        INSTRUMENT["DI1 Instrument Name<br/>e.g., 'DI1F18'"] --> YEAR_EXTRACT["Extract Year: 4:7 + 2000"]
        INSTRUMENT --> MONTH_EXTRACT["Extract Month Code: 3:4"]
        MONTH_EXTRACT --> CONFIG_LOOKUP["Config Lookup<br/>DI_VENC mapping"]
    end
    
    subgraph "Expiration Calculation"
        YEAR_EXTRACT --> EXP_DATE["Expiration Date<br/>datetime(year, month, 1)"]
        CONFIG_LOOKUP --> EXP_DATE
        TODAY_DATE["Today Date"] --> WD_CALC["WorkingDays()"]
        EXP_DATE --> WD_CALC
        WD_CALC --> DAYS_TO_EXP["Days to Expiration"]
    end
    
    subgraph "Return Values"
        DAYS_TO_EXP --> RTN_DU["i_du: Working Days"]
        EXP_DATE --> RTN_VENC["ts_venc: Expiration Date"]
        TODAY_DATE --> RTN_TODAY["ts_today: Today Date"]
    end
```

The function supports both current date calculation and historical date specification [market_gym/utils/di_utilities.py:85-112]().

### Environment Parameter Generation

The `get_param_to_env()` function integrates contract calculations with settlement data to provide complete parameter sets for trading environments:

```mermaid
flowchart LR
    subgraph "Input Processing"
        DATE_STR["Date String<br/>AAAAMMDD"] --> DATE_CONV["Date Conversion<br/>dd/mm/yyyy"]
        INSTRUMENTS["Instrument List"] --> LOOP_PROC["Loop Processing"]
    end
    
    subgraph "Per-Instrument Calculation"
        LOOP_PROC --> EXP_CALC["calulateDI1expirationDays()"]
        LOOP_PROC --> SETTLE_DATA["Settlements.getData()"]
        EXP_CALC --> DU_LIST["Days to Maturity"]
        SETTLE_DATA --> PU_CURRENT["Current PU"]
        SETTLE_DATA --> PRICE_ADJ["Adjusted Price<br/>Interest Rate"]
    end
    
    subgraph "Output Lists"
        DU_LIST --> L_DU["l_du: [[days...]]"]
        PU_CURRENT --> L_PU["l_pu: [[prices...]]"]
        PRICE_ADJ --> L_PRICE_ADJ["l_price_adj: [[rates...]]"]
    end
```

This function provides the standardized interface between market data and the YieldCrvEnv environment [market_gym/utils/di_utilities.py:115-143]().

Sources: [market_gym/utils/di_utilities.py:85-112](), [market_gym/utils/di_utilities.py:115-143]()

## Settlement Data Management

The `Settlements` class provides comprehensive management of DI1 contract settlement prices, including data retrieval, caching, and web scraping capabilities.

### Settlements Class Architecture

```mermaid
graph TB
    subgraph "Settlements Class"
        INIT["__init__()"] --> LOAD_LOCAL["Load Local Data<br/>ajustes.tsv"]
        INIT --> WEB_CONFIG["Web URL Configuration"]
        
        GET_DATA["getData()"] --> CHECK_CACHE["Check Local Cache"]
        CHECK_CACHE --> WEB_FETCH["_getFromWeb()"]
        CHECK_CACHE --> RETURN_DATA["Return DataFrame"]
        
        GET_SETTLE["getSettlements()"] --> MULTI_CMM["Multiple Commodities"]
        MULTI_CMM --> PU_ANT["PU_Anterior DataFrame"]
        MULTI_CMM --> PU_ATUAL["PU_Atual DataFrame"]
        
        WEB_FETCH --> PARSE_HTML["Parse B3 HTML"]
        PARSE_HTML --> UPDATE_CACHE["Update Local Cache"]
        UPDATE_CACHE --> SAVE_TSV["Save ajustes.tsv"]
    end
    
    subgraph "Data Storage Structure"
        D_SETTLE["d_settlements<br/>{cmm: {date: {PU_Anterior, PU_Atual}}}"]
        TSV_FILE["ajustes.tsv<br/>Persistent Storage"]
    end
    
    LOAD_LOCAL --> D_SETTLE
    UPDATE_CACHE --> D_SETTLE
    SAVE_TSV --> TSV_FILE
```

### Data Retrieval Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `getData()` | Get settlement data for single commodity | `s_cmm`, `s_start`, `s_end`, `b_notInclude` | DataFrame with PU_Anterior, PU_Atual |
| `getSettlements()` | Get settlement data for multiple commodities | `l_cmm`, `s_start`, `s_end` | Two DataFrames (anterior, atual) |
| `_getFromWeb()` | Scrape settlement data from B3 website | `s_date`, `s_filter` | Dictionary of settlement data |

The class implements intelligent caching, only fetching new data when local cache misses occur [market_gym/utils/di_utilities.py:146-323]().

### Web Scraping Process

```mermaid
sequenceDiagram
    participant Client as "getData()"
    participant Cache as "Local Cache"
    participant Web as "_getFromWeb()"
    participant B3 as "B3 Website"
    participant File as "ajustes.tsv"
    
    Client->>Cache: Check for date/commodity
    alt Cache Hit
        Cache->>Client: Return cached data
    else Cache Miss
        Client->>Web: Request settlement data
        Web->>B3: HTTP GET request
        B3->>Web: HTML response
        Web->>Web: Parse table with BeautifulSoup
        Web->>Cache: Store parsed data
        Cache->>File: Update persistent storage
        Web->>Client: Return settlement data
    end
```

The web scraping targets the B3 exchange settlements page and parses HTML tables to extract current and previous settlement prices [market_gym/utils/di_utilities.py:274-323]().

Sources: [market_gym/utils/di_utilities.py:146-175](), [market_gym/utils/di_utilities.py:176-243](), [market_gym/utils/di_utilities.py:245-272](), [market_gym/utils/di_utilities.py:274-323]()

## Data File Structure

The module relies on several configuration and data files that define Brazilian market parameters:

| File | Purpose | Format | Usage |
|------|---------|--------|-------|
| `data/misc/du.txt` | Brazilian business day calendar | Tab-separated, DATE column | Working day calculations |
| `data/misc/config.txt` | DI1 contract configuration | Tab-separated, TIPO/ITEM/VALOR | Month code mapping |
| `data/misc/ajustes.tsv` | Cached settlement prices | Tab-separated, multiple columns | Settlement data storage |

### Configuration File Usage

The `config.txt` file provides mappings between DI1 contract month codes and numeric months, enabling the contract name parsing logic [market_gym/utils/di_utilities.py:106-108]().

The global variables `DF_DU` and `DF_CONFIG` are loaded at module import time and used throughout the utility functions [market_gym/utils/di_utilities.py:21-27]().

Sources: [market_gym/utils/di_utilities.py:21-27](), [market_gym/utils/di_utilities.py:156](), [market_gym/utils/di_utilities.py:161-164]()

## Integration with Trading System

These utilities integrate with the broader trading system through the YieldCrvEnv environment, providing the market-specific calculations needed for Brazilian interest rate futures trading.

```mermaid
graph LR
    subgraph "di_utilities Module"
        GET_PARAM["get_param_to_env()"]
        SETTLEMENTS["Settlements class"]
        WD_FUNC["WorkingDays()"]
        DI1_CALC["calulateDI1expirationDays()"]
    end
    
    subgraph "Environment System"
        YIELD_ENV["YieldCrvEnv"]
        ENV_INIT["Environment Initialization"]
        REWARD_CALC["Reward Calculation"]
    end
    
    subgraph "Market Data Flow"
        HIST_DATA["Historical Settlement Data"]
        CONTRACT_PARAMS["Contract Parameters"]
        TRADING_STATE["Trading State"]
    end
    
    GET_PARAM --> ENV_INIT
    SETTLEMENTS --> HIST_DATA
    DI1_CALC --> CONTRACT_PARAMS
    WD_FUNC --> CONTRACT_PARAMS
    
    ENV_INIT --> YIELD_ENV
    HIST_DATA --> YIELD_ENV
    CONTRACT_PARAMS --> YIELD_ENV
    YIELD_ENV --> TRADING_STATE
```

The module serves as the bridge between raw Brazilian market data and the standardized environment interface expected by the reinforcement learning framework.

Sources: [market_gym/utils/di_utilities.py:115-143]()

---

