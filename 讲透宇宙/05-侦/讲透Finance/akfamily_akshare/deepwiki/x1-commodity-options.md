<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Commodity Options · fetched 2026-11-12 -->

# Commodity Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_contract_detail.py](akshare/futures/futures_contract_detail.py)
- [akshare/option/cons.py](akshare/option/cons.py)
- [akshare/option/option_commodity.py](akshare/option/option_commodity.py)
- [akshare/option/option_contract_info_ctp.py](akshare/option/option_contract_info_ctp.py)
- [akshare/option/option_czce.py](akshare/option/option_czce.py)

</details>



## Purpose and Scope

This document describes AKShare's commodity options data retrieval system, which provides daily trading data and risk indicators for commodity futures options from four Chinese commodity exchanges: Dalian Commodity Exchange (DCE), Zhengzhou Commodity Exchange (CZCE), Shanghai Futures Exchange (SHFE), and Guangzhou Futures Exchange (GFEX). 

For financial options data (stock index options and ETF options), see [Financial Options and Greeks](#4.3.2). For underlying futures data, see [Quantitative Analysis Integration](#4.2).

Sources: [akshare/option/option_commodity.py:1-15](), [akshare/option/option_czce.py:1-28]()

## Overview

The commodity options module provides unified access to options trading data across four exchanges, covering over 60 commodity option varieties. Each exchange has distinct data formats and access methods, which are abstracted into consistent pandas DataFrames with standardized Chinese column names.

### Supported Exchanges and Varieties

| Exchange | Code | Option Varieties | Function Prefix |
|----------|------|------------------|-----------------|
| Dalian Commodity Exchange | DCE | 17 varieties (玉米期权, 豆粕期权, 铁矿石期权, etc.) | `option_hist_dce` [akshare/option/option_commodity.py:32-46]() |
| Zhengzhou Commodity Exchange | CZCE | 20 varieties (白糖期权, 棉花期权, 甲醇期权, etc.) | `option_hist_czce`, `option_hist_yearly_czce` [akshare/option/option_commodity.py:186-200](), [akshare/option/option_czce.py:38-50]() |
| Shanghai Futures Exchange | SHFE | 13 varieties (原油期权, 铜期权, 铝期权, etc.) | `option_hist_shfe`, `option_vol_shfe` [akshare/option/option_commodity.py:365-384](), [akshare/option/option_commodity.py:445-468]() |
| Guangzhou Futures Exchange | GFEX | 3 varieties (工业硅, 碳酸锂, 多晶硅) | `option_hist_gfex`, `option_vol_gfex` [akshare/option/option_commodity.py:504-521]() |

Sources: [akshare/option/option_commodity.py:32-65](), [akshare/option/option_czce.py:38-45](), [akshare/option/cons.py:14-61]()

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        User["User<br/>Python Code"]
    end
    
    subgraph "AKShare API Functions"
        DCE_Hist["option_hist_dce()<br/>symbol, trade_date"]
        CZCE_Hist["option_hist_czce()<br/>symbol, trade_date"]
        CZCE_Yearly["option_hist_yearly_czce()<br/>symbol, year"]
        SHFE_Hist["option_hist_shfe()<br/>symbol, trade_date"]
        SHFE_Vol["option_vol_shfe()<br/>symbol, trade_date"]
        GFEX_Hist["option_hist_gfex()<br/>symbol, trade_date"]
        GFEX_Vol["option_vol_shfe()<br/>symbol, trade_date"]
    end
    
    subgraph "Data Processing Layer"
        Calendar["get_calendar()<br/>Trading Date Validation"]
        DateConvert["convert_date()<br/>Date Format Conversion"]
        Numeric["__option_czce_daily_convert_numeric_columns()<br/>Type Conversion & Cleaning"]
    end
    
    subgraph "Exchange APIs & Files"
        DCE_API["DCE JSON API<br/>POST /dayQuotes<br/>Returns JSON"]
        CZCE_FILE["CZCE Text File<br/>OptionDataDaily.txt<br/>Pipe-delimited"]
        CZCE_YEARLY_FILE["CZCE History File<br/>{symbol}OPTIONS{year}.txt"]
        SHFE_API["SHFE JSON API<br/>GET /kxYYYYMMDD.dat<br/>Returns JSON"]
        GFEX_API["GFEX JSON API<br/>POST /loadList<br/>Returns JSON"]
    end
    
    subgraph "Output"
        DF["pandas.DataFrame<br/>Standardized Columns<br/>Chinese Labels"]
    end
    
    User --> DCE_Hist
    User --> CZCE_Hist
    User --> CZCE_Yearly
    User --> SHFE_Hist
    User --> SHFE_Vol
    User --> GFEX_Hist
    User --> GFEX_Vol
    
    DCE_Hist --> Calendar
    CZCE_Hist --> Calendar
    SHFE_Hist --> Calendar
    SHFE_Vol --> Calendar
    GFEX_Hist --> Calendar
    GFEX_Vol --> Calendar
    
    Calendar --> DateConvert
    
    DCE_Hist --> DCE_API
    CZCE_Hist --> CZCE_FILE
    CZCE_Yearly --> CZCE_YEARLY_FILE
    SHFE_Hist --> SHFE_API
    SHFE_Vol --> SHFE_API
    GFEX_Hist --> GFEX_API
    GFEX_Vol --> GFEX_API
    
    CZCE_Hist --> Numeric
    
    DCE_API --> DF
    CZCE_FILE --> Numeric
    CZCE_YEARLY_FILE --> DF
    Numeric --> DF
    SHFE_API --> DF
    GFEX_API --> DF
    
    DF --> User
```

Sources: [akshare/option/option_commodity.py:1-667](), [akshare/option/cons.py:1-153](), [akshare/option/option_czce.py:37-78]()

## Data Retrieval Process

### Trading Date Validation

All commodity option functions validate the input date against a trading calendar before making requests. Non-trading dates return an empty DataFrame with a warning.

```mermaid
graph LR
    Input["User Input<br/>trade_date string"]
    Convert["convert_date()<br/>Parse to datetime.date"]
    Calendar["get_calendar()<br/>Load calendar.json"]
    Check{"Date in<br/>Calendar?"}
    Warn["Warning:<br/>非交易日"]
    Empty["Return<br/>pd.DataFrame()"]
    Fetch["Fetch Data<br/>from Exchange"]
    
    Input --> Convert
    Convert --> Calendar
    Calendar --> Check
    Check -->|No| Warn
    Warn --> Empty
    Check -->|Yes| Fetch
```

Sources: [akshare/option/option_commodity.py:66-70](), [akshare/option/cons.py:65-83](), [akshare/option/cons.py:96-104]()

### Exchange-Specific Data Retrieval Methods

Each exchange has unique data access patterns:

| Exchange | Method | URL Pattern | Response Format | Special Handling |
|----------|--------|-------------|-----------------|------------------|
| DCE | POST with JSON payload | `http://www.dce.com.cn/dcereport/publicweb/dailystat/dayQuotes` [akshare/option/option_commodity.py:71]() | JSON | Direct API, clean response |
| CZCE (Daily) | GET text file | `http://www.czce.com.cn/cn/DFSStaticFiles/Option/{year}/{date}/OptionDataDaily.txt` [akshare/option/cons.py:56-57]() | Pipe-delimited text | Requires string filtering, comma removal |
| CZCE (Yearly) | GET text file | `http://www.czce.com.cn/cn/DFSStaticFiles/Option/{year}/OptionDataAllHistory/{symbol}OPTIONS{year}.txt` [akshare/option/option_czce.py:75]() | Pipe-delimited text | Historical bulk download |
| SHFE | GET JSON file | `https://tsite.shfe.com.cn/data/dailydata/option/kx/kx{}.dat` [akshare/option/cons.py:53]() | JSON | Separate endpoints for OHLC and volatility |
| GFEX | POST with form data | Internal GFEX interface endpoint | JSON | Requires custom headers and payload |

Sources: [akshare/option/option_commodity.py:71-81](), [akshare/option/option_commodity.py:207-212](), [akshare/option/option_czce.py:75-77](), [akshare/option/cons.py:52-58]()

## Function Reference

### option_hist_dce

Retrieves daily OHLC and volume data for DCE commodity options.

**Function Signature:**
```python
option_hist_dce(symbol: str = "聚丙烯期权", trade_date: str = "20251016") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Chinese option variety name. Supported values include: "玉米期权", "豆粕期权", "铁矿石期权", "液化石油气期权", "聚乙烯期权", "聚氯乙烯期权", "聚丙烯期权", "棕榈油期权", "黄大豆1号期权", "黄大豆2号期权", "豆油期权", "乙二醇期权", "苯乙烯期权", "鸡蛋期权", "玉米淀粉期权", "生猪期权", "原木期权" [akshare/option/option_commodity.py:40-43]()
- `trade_date`: Trading date in format "YYYYMMDD" [akshare/option/option_commodity.py:38-39]()

**Output Columns:**
| Column | Type | Description |
|--------|------|-------------|
| 品种名称 | object | Variety name [akshare/option/option_commodity.py:86]() |
| 合约 | object | Contract code [akshare/option/option_commodity.py:87]() |
| 开盘价 | float64 | Open price [akshare/option/option_commodity.py:88]() |
| 最高价 | float64 | High price [akshare/option/option_commodity.py:89]() |
| 最低价 | float64 | Low price [akshare/option/option_commodity.py:90]() |
| 收盘价 | float64 | Close price [akshare/option/option_commodity.py:91]() |
| 前结算价 | float64 | Previous settlement [akshare/option/option_commodity.py:92]() |
| 结算价 | float64 | Settlement price [akshare/option/option_commodity.py:93]() |
| 涨跌 | float64 | Change from previous settlement [akshare/option/option_commodity.py:94]() |
| 涨跌1 | float64 | Change from current settlement [akshare/option/option_commodity.py:95]() |
| Delta | float64 | Delta risk indicator [akshare/option/option_commodity.py:96]() |
| 隐含波动率(%) | float64 | Implied volatility [akshare/option/option_commodity.py:102]() |
| 成交量 | int64 | Volume (bilateral) [akshare/option/option_commodity.py:97]() |
| 持仓量 | int64 | Open interest (bilateral) [akshare/option/option_commodity.py:98]() |
| 持仓量变化 | int64 | Change in open interest [akshare/option/option_commodity.py:99]() |
| 成交额 | float64 | Turnover (10,000 yuan) [akshare/option/option_commodity.py:100]() |
| 行权量 | int64 | Exercise volume [akshare/option/option_commodity.py:101]() |

**Implementation Details:**
- Maps Chinese variety names to exchange codes using `option_code_map` dictionary [akshare/option/option_commodity.py:47-65]()
- Validates date against trading calendar [akshare/option/option_commodity.py:66-70]()
- Posts JSON payload with `varietyId`, `tradeDate`, and `tradeType=2` (options) [akshare/option/option_commodity.py:72-80]()
- Handles comma-separated numeric values, converting them to proper floats [akshare/option/option_commodity.py:126-146]()

Sources: [akshare/option/option_commodity.py:32-146]()

### option_hist_czce

Retrieves daily OHLC and volume data for CZCE commodity options.

**Function Signature:**
```python
option_hist_czce(symbol: str = "白糖期权", trade_date: str = "20191017") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Chinese option variety name. Supported values include: "白糖期权", "棉花期权", "甲醇期权", "PTA期权", "动力煤期权", "菜籽粕期权", "菜籽油期权", "花生期权", "对二甲苯期权", "烧碱期权", "纯碱期权", "短纤期权", "锰硅期权", "硅铁期权", "尿素期权", "苹果期权", "红枣期权", "玻璃期权", "瓶片期权" [akshare/option/option_commodity.py:194-196]()
- `trade_date`: Trading date in format "YYYYMMDD" [akshare/option/option_commodity.py:192-193]()

**Implementation Details:**
- Retrieves pipe-delimited text file from CZCE website [akshare/option/option_commodity.py:207-211]()
- Uses `pd.read_table` with `sep="|"` to parse the file [akshare/option/option_commodity.py:211]()
- Filters contracts by symbol using string matching (e.g., "SR" for sugar) [akshare/option/option_commodity.py:230-238]()
- Applies `__option_czce_daily_convert_numeric_columns` helper to clean numeric fields [akshare/option/option_commodity.py:149-183]()

Sources: [akshare/option/option_commodity.py:149-238]()

### option_hist_yearly_czce

Retrieves bulk historical daily option data for a specific year and variety from CZCE.

**Function Signature:**
```python
option_hist_yearly_czce(symbol: str = "SR", year: str = "2021") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Exchange code for the variety (e.g., "SR" for Sugar, "CF" for Cotton) [akshare/option/option_czce.py:41-44]()
- `year`: Target year (e.g., "2025") [akshare/option/option_czce.py:46-47]()

**Implementation Details:**
- Validates that the requested year is after the variety's listing date using `symbol_year_dict` [akshare/option/option_czce.py:51-73]()
- Downloads historical text files directly from the CZCE DFS storage [akshare/option/option_czce.py:74-77]()

Sources: [akshare/option/option_czce.py:38-78]()

### option_contract_info_ctp

Retrieves option contract specifications via OpenCTP interface.

**Function Signature:**
```python
option_contract_info_ctp() -> pd.DataFrame
```

**Implementation Details:**
- Fetches contract metadata from `http://dict.openctp.cn/instruments?types=option` [akshare/option/option_contract_info_ctp.py:21-23]()
- Maps English CTP field names (e.g., `ExchangeID`, `InstrumentID`, `StrikePrice`) to structured Chinese column headers [akshare/option/option_contract_info_ctp.py:27-58]()

Sources: [akshare/option/option_contract_info_ctp.py:14-58]()

## Data Standardization Pipeline

```mermaid
graph TB
    subgraph "Raw Data Sources"
        DCE_Raw["DCE JSON<br/>Clean numeric values"]
        CZCE_Raw["CZCE Text<br/>Comma-separated numbers"]
        SHFE_Raw["SHFE JSON<br/>English column names"]
        GFEX_Raw["GFEX JSON<br/>Mixed format"]
    end
    
    subgraph "Processing Steps"
        Parse["Parse Response<br/>JSON/CSV/Text"]
        Filter["Filter Rows<br/>Remove summaries, blanks"]
        Rename["Rename Columns<br/>English to Chinese"]
        Clean["Clean Numeric<br/>Remove commas, convert type"]
        Select["Select Columns<br/>Standardized order"]
    end
    
    subgraph "Output Format"
        DF["pandas.DataFrame<br/>Chinese column names<br/>Proper dtypes<br/>Reset index"]
    end
    
    DCE_Raw --> Parse
    CZCE_Raw --> Parse
    SHFE_Raw --> Parse
    GFEX_Raw --> Parse
    
    Parse --> Filter
    Filter --> Rename
    Rename --> Clean
    Clean --> Select
    Select --> DF
```

**Column Renaming Examples:**

- **DCE**: `"contractId" → "合约"`, `"impliedVolatility" → "隐含波动率(%)"` [akshare/option/option_commodity.py:84-103]()
- **SHFE**: `"INSTRUMENTID" → "合约代码"`, `"DELTA" → "德尔塔"` [akshare/option/option_commodity.py:398-416]()
- **GFEX**: `"variety" → "商品名称"`, `"impliedVolatility" → "隐含波动率"` [akshare/option/option_commodity.py:544-566]()

Sources: [akshare/option/option_commodity.py:84-103](), [akshare/option/option_commodity.py:150-184]()

## Key Technical Concepts

### Delta and Greeks

The functions return Delta values, which measure the rate of change of the option price with respect to changes in the underlying asset's price. This is part of the "Greeks" - sensitivity measures used in options pricing:

- **Delta**: Returned in columns "Delta", "DELTA", or "德尔塔" depending on exchange [akshare/option/option_commodity.py:96]().
- **Implied Volatility**: Calculated by exchanges based on market prices using option pricing models [akshare/option/option_commodity.py:14]().

### Contract Series

A "合约系列" (contract series) groups all option contracts (different strikes, call/put) that share the same underlying futures contract month. For example, all options on a specific commodity futures contract form one series [akshare/option/option_commodity.py:13]().

Sources: [akshare/option/option_commodity.py:13-14](), [akshare/option/option_commodity.py:96]()

### Trading Hours and Bilateral Counting

Commodity options follow the same trading hours as their underlying futures contracts. Volume and open interest are reported on a bilateral basis (双边计算), meaning both the buyer's and seller's sides are counted [akshare/option/option_commodity.py:9-10]().

Sources: [akshare/option/option_commodity.py:9-10]()

## Configuration and Dependencies

### Trading Calendar

The module depends on `calendar.json` file which contains valid trading dates:

- Location: `akshare/file_fold/calendar.json` via `get_json_path` [akshare/option/cons.py:92]()
- Access: `get_calendar()` function [akshare/option/cons.py:96-104]()
- Used by: All option functions for date validation [akshare/option/option_commodity.py:66-70]()

### Constants

Key configuration constants in [akshare/option/cons.py]():

- `CZCE_DAILY_OPTION_URL_3`: Template for CZCE text file URLs [akshare/option/cons.py:56-58]()
- `SHFE_HEADERS`: User-Agent header required by SHFE [akshare/option/cons.py:60-61]()
- `DATE_PATTERN`: Regex for date string parsing [akshare/option/cons.py:63]()

Sources: [akshare/option/cons.py:1-153](), [akshare/option/option_commodity.py:17-29]()

---

