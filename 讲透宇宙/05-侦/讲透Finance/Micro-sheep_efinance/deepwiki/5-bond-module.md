<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 5 Bond Module · fetched 2026-11-12 -->

# Bond Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/bond/__init__.py](efinance/bond/__init__.py)
- [efinance/bond/config.py](efinance/bond/config.py)
- [efinance/bond/getter.py](efinance/bond/getter.py)

</details>



## Purpose and Scope

The Bond Module provides a comprehensive set of functions for retrieving and analyzing bond data from the Eastmoney financial data service. It allows users to access basic bond information, historical price data, real-time quotes, capital flow data, and transaction details. The module is part of the efinance package and follows a similar structure to the other asset modules (stock, fund, and futures).

Sources: [efinance/bond/__init__.py:1-20]()

## Architecture Overview

The Bond Module integrates with the broader efinance architecture by leveraging common infrastructure components. It focuses on bond-specific functionality while delegating common operations to shared utilities.

### Bond Module in efinance Architecture

```mermaid
graph TD
    Client["Client Code"] --> BondModule["efinance.bond"]
    BondModule --> CommonInfra["efinance.common"]
    CommonInfra --> EastmoneyAPI["Eastmoney API"]
    EastmoneyAPI --> CommonInfra
    CommonInfra --> BondModule
    BondModule --> Client

    subgraph "Bond Module Functions (getter.py)"
        get_base_info["get_base_info()"]
        get_all_base_info["get_all_base_info()"]
        get_quote_history["get_quote_history()"]
        get_realtime_quotes["get_realtime_quotes()"]
        get_history_bill["get_history_bill()"]
        get_today_bill["get_today_bill()"]
        get_deal_detail["get_deal_detail()"]
    end

    subgraph "Common Infrastructure"
        CommonGetter["common.getter"]
        Utils["utils"]
        Config["config"]
    end
    
    BondModule --> get_base_info
    BondModule --> get_all_base_info
    BondModule --> get_quote_history
    BondModule --> get_realtime_quotes
    BondModule --> get_history_bill
    BondModule --> get_today_bill
    BondModule --> get_deal_detail
    
    CommonInfra --> CommonGetter
    CommonInfra --> Utils
    CommonInfra --> Config
```

Sources: [efinance/bond/__init__.py:1-20](), [efinance/bond/getter.py:1-15]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant BondGetter as efinance.bond.getter
    participant CommonGetter as efinance.common.getter
    participant Utils as efinance.utils
    participant Eastmoney as Eastmoney API
    
    Client->>BondGetter: Call function (e.g., get_base_info)
    BondGetter->>Utils: get_quote_id (if needed)
    BondGetter->>CommonGetter: Delegate request
    CommonGetter->>Eastmoney: HTTP request with parameters
    Eastmoney->>CommonGetter: JSON response
    CommonGetter->>Utils: Process data with to_numeric decorators
    CommonGetter->>BondGetter: Return processed data
    BondGetter->>BondGetter: Rename columns using config mappings
    BondGetter->>Client: Return DataFrame/Series
```

Sources: [efinance/bond/getter.py:1-15](), [efinance/bond/getter.py:224-301]()

## Core Functions

The Bond Module provides seven main functions for accessing different types of bond data:

### Bond Information Retrieval

#### get_base_info

Retrieves basic information for single or multiple bonds.

```python
def get_base_info(bond_codes: Union[str, List[str]]) -> Union[pd.DataFrame, pd.Series]:
```

- Parameters:
  - `bond_codes`: Bond code(s) or name(s) as string or list of strings
- Returns:
  - Series (for single bond) or DataFrame (for multiple bonds) with bond information

Sources: [efinance/bond/getter.py:81-130]()

#### get_all_base_info

Retrieves basic information for all available bonds.

```python
def get_all_base_info() -> pd.DataFrame:
```

- Returns:
  - DataFrame with basic information for all bonds

Sources: [efinance/bond/getter.py:133-187]()

### Historical & Real-time Quotes

#### get_quote_history

Retrieves historical K-line data for bonds.

```python
def get_quote_history(bond_codes: Union[str, List[str]], beg: str = "19000101", 
                      end: str = "20500101", klt: int = 101, fqt: int = 1, 
                      **kwargs) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]:
```

- Parameters:
  - `bond_codes`: Bond code(s) or name(s)
  - `beg`: Start date in format 'YYYYMMDD'
  - `end`: End date in format 'YYYYMMDD'
  - `klt`: Time interval (1=minute, 5=5min, 15=15min, 30=30min, 60=60min, 101=daily, 102=weekly, 103=monthly)
  - `fqt`: Price adjustment method (0=none, 1=forward, 2=backward)
- Returns:
  - DataFrame or dict of DataFrames with K-line data

Sources: [efinance/bond/getter.py:224-301]()

#### get_realtime_quotes

Retrieves real-time quotes for all bonds in the market.

```python
def get_realtime_quotes(**kwargs) -> pd.DataFrame:
```

- Returns:
  - DataFrame with real-time quotes for all bonds

Sources: [efinance/bond/getter.py:190-221]()

### Capital Flow Data

#### get_history_bill

Retrieves historical capital flow data for a bond.

```python
def get_history_bill(bond_code: str) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code
- Returns:
  - DataFrame with historical capital flow data

Sources: [efinance/bond/getter.py:304-327]()

#### get_today_bill

Retrieves intraday minute-level capital flow data for a bond.

```python
def get_today_bill(bond_code: str) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code
- Returns:
  - DataFrame with intraday capital flow data

Sources: [efinance/bond/getter.py:330-365]()

### Transaction Details

#### get_deal_detail

Retrieves transaction details for a bond's latest trading day.

```python
def get_deal_detail(bond_code: str, max_count: int = 1000000, **kwargs) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code or name
  - `max_count`: Maximum number of records to retrieve
- Returns:
  - DataFrame with transaction details

Sources: [efinance/bond/getter.py:368-413]()

## Data Structures

### Bond Base Information Fields

The base information returned by `get_base_info` and `get_all_base_info` includes:

| Field | Description |
|-------|-------------|
| 债券代码 | Bond code |
| 债券名称 | Bond name |
| 正股代码 | Underlying stock code |
| 正股名称 | Underlying stock name |
| 债券评级 | Bond rating |
| 申购日期 | Subscription date |
| 发行规模(亿) | Issue size (billion yuan) |
| 网上发行中签率(%) | Online issue winning rate (%) |
| 上市日期 | Listing date |
| 到期日期 | Maturity date |
| 期限(年) | Duration (years) |
| 利率说明 | Interest rate description |

Sources: [efinance/bond/config.py:1-19]()

### Quote History Data Fields

The historical quotes returned by `get_quote_history` include:

| Field | Description |
|-------|-------------|
| 债券名称 | Bond name |
| 债券代码 | Bond code |
| 日期 | Date |
| 开盘 | Opening price |
| 收盘 | Closing price |
| 最高 | Highest price |
| 最低 | Lowest price |
| 成交量 | Trading volume |
| 成交额 | Trading amount |
| 振幅 | Amplitude |
| 涨跌幅 | Price change percentage |
| 涨跌额 | Price change amount |
| 换手率 | Turnover rate |

Sources: [efinance/bond/getter.py:224-301]()

### Real-time Quote Fields

The real-time quotes returned by `get_realtime_quotes` include:

| Field | Description |
|-------|-------------|
| 债券代码 | Bond code |
| 债券名称 | Bond name |
| 涨跌幅 | Price change percentage |
| 最新价 | Latest price |
| 最高 | Highest price |
| 最低 | Lowest price |
| 今开 | Opening price |
| 涨跌额 | Price change amount |
| 换手率 | Turnover rate |
| 量比 | Volume ratio |
| 成交量 | Trading volume |
| 成交额 | Trading amount |
| 昨日收盘 | Yesterday's closing price |
| 总市值 | Total market value |
| 流通市值 | Circulating market value |
| 市场类型 | Market type |

Sources: [efinance/bond/getter.py:190-221]()

## Implementation Details

### Field Mapping Configuration

The Bond Module uses the `EASTMONEY_BOND_BASE_INFO_FIELDS` configuration constant to map API response fields to user-friendly names:

```mermaid
graph TD
    ApiResponse["Eastmoney API Response"] --> JsonExtraction["JSON Extraction"]
    JsonExtraction --> FieldMapping["Field Mapping via EASTMONEY_BOND_BASE_INFO_FIELDS"]
    FieldMapping --> PandasDataFrame["Pandas DataFrame with User-Friendly Column Names"]
    
    subgraph "Field Mapping Examples"
        SECURITY_CODE["SECURITY_CODE"] --> BondCode["债券代码"]
        SECURITY_NAME_ABBR["SECURITY_NAME_ABBR"] --> BondName["债券名称"]
        CONVERT_STOCK_CODE["CONVERT_STOCK_CODE"] --> UnderlyingCode["正股代码"]
    end
```

Sources: [efinance/bond/config.py:5-19](), [efinance/bond/getter.py:32-50]()

### Multitasking for Parallel Requests

For retrieving data for multiple bonds, the module uses multitasking to parallelize HTTP requests:

```mermaid
graph TD
    get_base_info_multi["get_base_info_multi()"] --> ForEachBond["For each bond_code"]
    ForEachBond --> ParallelTask["@multitasking.task decorator"]
    ParallelTask --> StartFunction["start(bond_code)"]
    StartFunction --> SingleBondRequest["get_base_info_single(bond_code)"]
    SingleBondRequest --> AppendResult["Append Series to results list"]
    AppendResult --> WaitForCompletion["multitasking.wait_for_tasks()"]
    WaitForCompletion --> CombineResults["Combine Series into DataFrame"]
```

Sources: [efinance/bond/getter.py:53-78]()

### Integration with Common Infrastructure

The Bond Module delegates data retrieval operations to common infrastructure components:

| Bond Module Function | Common Module Delegate |
|----------------------|------------------------|
| `get_quote_history` | `get_quote_history_for_bond` |
| `get_realtime_quotes` | `get_realtime_quotes_by_fs` |
| `get_history_bill` | `get_history_bill_for_bond` |
| `get_today_bill` | `get_today_bill_for_bond` |
| `get_deal_detail` | `get_deal_detail_for_bond` |

Sources: [efinance/bond/getter.py:7-12](), [efinance/bond/getter.py:289-291](), [efinance/bond/getter.py:219](), [efinance/bond/getter.py:325-326](), [efinance/bond/getter.py:362-363](), [efinance/bond/getter.py:411-412]()

## Evolution History

Notable changes to the Bond Module over time include:

| Version | Date | Changes |
|---------|------|---------|
| v0.4.5 | 2022-06-05 | Fixed an issue in `get_base_info` when converting stock codes |
| v0.4.5 | 2022-06-05 | Added functionality to get the latest transaction details for bonds (`get_deal_detail`) |
| v0.3.5 | 2021-08-15 | Added functionality to get historical bill data for bonds (`get_history_bill`) |

Sources: [changelog.md:93-102]()

## Usage Examples

### Retrieving Bond Basic Information

```python
import efinance as ef

# Get information for a single bond
bond_info = ef.bond.get_base_info('123111')
print(bond_info['债券名称'], bond_info['正股名称'])

# Get information for multiple bonds
bonds_df = ef.bond.get_base_info(['123111', '113050'])
print(bonds_df[['债券代码', '债券名称', '正股名称']])

# Get information for all bonds
all_bonds = ef.bond.get_all_base_info()
```

### Retrieving Historical Price Data

```python
import efinance as ef

# Get daily K-line data
daily_data = ef.bond.get_quote_history('123111')

# Get 5-minute K-line data
intraday_data = ef.bond.get_quote_history('123111', klt=5)

# Get data for a specific date range
date_range_data = ef.bond.get_quote_history('123111', beg='20210101', end='20210630')
```

### Analyzing Capital Flow

```python
import efinance as ef

# Get historical capital flow data
history_bill = ef.bond.get_history_bill('123111')

# Get intraday capital flow data
today_bill = ef.bond.get_today_bill('123111')
```

### Retrieving Transaction Details

```python
import efinance as ef

# Get transaction details for the latest trading day
deal_detail = ef.bond.get_deal_detail('113050')

# Limit the number of records
limited_detail = ef.bond.get_deal_detail('113050', max_count=100)
```

## Summary

The Bond Module provides a comprehensive set of tools for retrieving and analyzing bond data from the Eastmoney financial data service. It follows a consistent design pattern with other asset modules in the efinance library, leveraging common infrastructure while providing bond-specific functionality. The module supports retrieving basic bond information, historical and real-time price data, capital flow data, and transaction details, making it suitable for a wide range of bond analysis tasks.

---

