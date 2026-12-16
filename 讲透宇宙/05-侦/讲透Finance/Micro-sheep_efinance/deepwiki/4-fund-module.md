<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 4 Fund Module · fetched 2026-11-12 -->

# Fund Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/fund/__init__.py](efinance/fund/__init__.py)
- [efinance/fund/getter.py](efinance/fund/getter.py)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



The Fund Module is a core component of the efinance package, designed to retrieve and process mutual fund data from Eastmoney's financial data services. This module provides a comprehensive set of functions to access various types of fund information including basic fund details, historical net values, real-time performance estimates, portfolio holdings, industry distributions, and fund manager information.

## Module Architecture and Position in the System

The Fund Module is one of the main asset-specific modules within the efinance package. It follows the same architectural pattern as the other asset modules (stock, bond, and futures), leveraging common infrastructure components for data retrieval and processing.

```mermaid
graph TD
    Client["Client Application"] --> |"import efinance as ef\nef.fund.get_quote_history()"| FundModule

    subgraph "Fund Module"
        FundModule["fund/__init__.py\n(API Exports)"] --> FundGetter["fund/getter.py\n(Core Functions)"]
        FundGetter --> FundConfig["fund/config.py\n(Eastmoney Fund Headers)"]
    end

    FundGetter --> |"Uses"| CommonInfra

    subgraph "Common Infrastructure"
        CommonInfra["common/\n(Shared Components)"] 
        CommonInfra --> CommonGetter["common/getter.py\n(Base Data Retrieval)"]
        CommonInfra --> CommonConfig["common/config.py\n(Magic Config)"]
        CommonInfra --> Utils["utils/\n(Data Processing)"]
        Utils --> ToNumeric["@to_numeric\n(Type Conversion)"]
        Utils --> Session["Session Management"]
        Utils --> Multitasking["Multitasking\n(Concurrent Requests)"]
    end

    FundGetter --> |"HTTP Requests"| Eastmoney[("Eastmoney API")]
    Eastmoney --> |"JSON Response"| FundGetter
```

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:1-940]()

## Core Functions and Capabilities

The Fund Module provides a rich set of functions to retrieve different types of fund data:

```mermaid
graph TD
    fundmodule["ef.fund\n(Fund Module)"]
    
    fundmodule --> base["get_base_info()\n(Fund Basic Information)"]
    fundmodule --> codes["get_fund_codes()\n(List of All Funds)"]
    fundmodule --> history["get_quote_history()\n(Historical Net Values)"]
    fundmodule --> realtime["get_realtime_increase_rate()\n(Realtime Rate Estimates)"]
    fundmodule --> position["get_invest_position()\n(Fund Holdings)"]
    fundmodule --> industry["get_industry_distribution()\n(Industry Allocations)"]
    fundmodule --> types["get_types_percentage()\n(Asset Type Percentages)"]
    fundmodule --> period["get_period_change()\n(Performance by Period)"]
    fundmodule --> dates["get_public_dates()\n(Disclosure Dates)"]
    fundmodule --> manager["get_fund_manager()\n(Fund Manager Info)"]
    fundmodule --> reports["get_pdf_reports()\n(Download Fund Reports)"]
    fundmodule --> multihistory["get_quote_history_multi()\n(Multiple Fund Histories)"]
```

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:31-940]()

### Data Flow Process

Each function in the Fund Module follows a consistent pattern for retrieving and processing data:

```mermaid
flowchart LR
    UserCode["Client Code\nef.fund.get_xxx()"] --> FundFunction["Fund Function\n(e.g. get_quote_history)"]
    
    FundFunction --> |"1. Prepare Request"| PrepareParams["Build Query Parameters\nand Headers"]
    PrepareParams --> |"2. Make Request"| HTTPRequest["HTTP Request to\nEastmoney API"]
    HTTPRequest --> |"3. Get Response"| JSONResponse["JSON Response"]
    JSONResponse --> |"4. Extract Data"| DataExtraction["Extract Data with\njsonpath or parsing"]
    DataExtraction --> |"5. Create DataFrame"| DataFrame["pandas DataFrame"]
    DataFrame --> |"6. Process Data"| DataProcessing["Type Conversion\n(@to_numeric)"]
    DataProcessing --> |"7. Return Result"| ReturnData["Return DataFrame\nor Series to User"]
```

Sources:
- [efinance/fund/getter.py:31-109]()
- [efinance/fund/getter.py:111-133]()
- [efinance/fund/getter.py:136-200]()

## Key Functions Reference

### Basic Fund Information

The module provides functions to retrieve basic fund information including net asset value, fund name, creation date, and fund company.

#### Single Fund Information

```python
# Get basic information for a single fund
import efinance as ef
fund_info = ef.fund.get_base_info('161725')
```

Returns a pandas Series with fund information like code, name, creation date, latest value, etc.

#### Multiple Funds Information

```python
# Get basic information for multiple funds
import efinance as ef
funds_info = ef.fund.get_base_info(['161725', '005827'])
```

Returns a pandas DataFrame with information for multiple funds.

Sources:
- [efinance/fund/getter.py:631-759]()
- [examples/fund.ipynb:35-60]()
- [examples/fund.ipynb:69-155]()

### Historical Fund Data

#### Net Value History

`get_quote_history()` retrieves the historical net values of a fund.

```python
# Get historical net values for a fund
import efinance as ef
history = ef.fund.get_quote_history('161725')
```

Returns a DataFrame with dates, unit net values, accumulated net values, and daily change rates.

#### Multiple Funds History

`get_quote_history_multi()` retrieves historical data for multiple funds simultaneously using multitasking.

```python
# Get historical data for multiple funds
import efinance as ef
histories = ef.fund.get_quote_history_multi(['161725', '005827'])
```

Sources:
- [efinance/fund/getter.py:31-109]()
- [efinance/fund/getter.py:111-133]()
- [examples/fund.ipynb:166-304]()

### Fund Holdings and Portfolio Analysis

The module provides functions to analyze a fund's holdings and portfolio allocations:

#### Position Information

`get_invest_position()` retrieves a fund's stock holdings:

```python
# Get fund's stock holdings
import efinance as ef
positions = ef.fund.get_invest_position('161725')
```

#### Industry Distribution

`get_industry_distribution()` shows how a fund's assets are distributed across industries:

```python
# Get industry distribution
import efinance as ef
industries = ef.fund.get_industry_distribution('161725')
```

#### Asset Type Percentages

`get_types_percentage()` shows the percentage allocation to different asset types (stocks, bonds, cash):

```python
# Get asset type percentages
import efinance as ef
types = ef.fund.get_types_percentage('161725')
```

Sources:
- [efinance/fund/getter.py:321-428]()
- [efinance/fund/getter.py:552-626]()
- [efinance/fund/getter.py:763-851]()
- [examples/fund.ipynb:426-653]()

### Performance Analysis

#### Period Performance

`get_period_change()` analyzes a fund's performance over different time periods:

```python
# Get performance by time period
import efinance as ef
performance = ef.fund.get_period_change('161725')
```

Returns a DataFrame with performance metrics for different periods (1 week, 1 month, 3 months, etc.)

#### Real-time Performance Estimation

`get_realtime_increase_rate()` provides real-time performance estimates:

```python
# Get real-time performance estimates
import efinance as ef
realtime = ef.fund.get_realtime_increase_rate(['161725', '005827'])
```

Sources:
- [efinance/fund/getter.py:433-505]()
- [efinance/fund/getter.py:136-200]()
- [examples/fund.ipynb:309-415]()

### Fund Management Information

#### Fund Manager

`get_fund_manager()` retrieves information about a fund's management:

```python
# Get fund manager information
import efinance as ef
manager = ef.fund.get_fund_manager('161725')
```

#### Public Disclosure Dates

`get_public_dates()` retrieves the dates when a fund disclosed its holdings:

```python
# Get public disclosure dates
import efinance as ef
dates = ef.fund.get_public_dates('161725')
```

Sources:
- [efinance/fund/getter.py:281-316]()
- [efinance/fund/getter.py:508-547]()
- [examples/fund.ipynb:662-726]()

### Fund Reports

`get_pdf_reports()` downloads PDF reports published by the fund:

```python
# Download PDF reports
import efinance as ef
ef.fund.get_pdf_reports('161725', max_count=2)
```

Sources:
- [efinance/fund/getter.py:854-939]()

## Implementation Details

### Data Structure and Return Types

The functions in the Fund Module typically return one of these data structures:

| Function | Input | Return Type | Description |
|----------|-------|-------------|-------------|
| `get_base_info` | String/List | Series/DataFrame | Basic fund information |
| `get_quote_history` | String | DataFrame | Historical net values |
| `get_quote_history_multi` | List | Dict[str, DataFrame] | Multiple fund histories |
| `get_realtime_increase_rate` | String/List | DataFrame | Real-time estimates |
| `get_invest_position` | String, (dates) | DataFrame | Stock holdings |
| `get_industry_distribution` | String, (dates) | DataFrame | Industry distribution |
| `get_types_percentage` | String, (dates) | DataFrame | Asset type percentages |
| `get_period_change` | String | DataFrame | Performance by period |
| `get_public_dates` | String | List[str] | Disclosure dates |
| `get_fund_manager` | String | DataFrame | Fund manager information |
| `get_fund_codes` | (ft) | DataFrame | List of fund codes |

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:1-940]()

### Request Handling and Processing

The Fund Module utilizes several key techniques for efficient and reliable data retrieval:

1. **HTTP Sessions**: Uses a persistent HTTP session via the `fund_session` object to improve performance for multiple requests.

2. **Retry Mechanism**: Most functions are decorated with `@retry(tries=3)` to automatically retry failed requests up to 3 times.

3. **Type Conversion**: The `@to_numeric` decorator converts string representations of numeric values to actual numeric types.

4. **Multitasking**: Functions like `get_quote_history_multi()` use the `multitasking` library to make concurrent API requests.

5. **Progress Tracking**: Operations on multiple funds show progress bars using the `tqdm` library.

```mermaid
flowchart LR
    subgraph "Request Processing"
        direction TB
        Request["Client Request"] --> |"@retry(tries=3)"| RetryWrapper["Retry Wrapper"]
        RetryWrapper --> |"@to_numeric"| TypeConversion["Type Conversion"]
        TypeConversion --> Function["Function Logic"]
        Function --> |"HTTP Request"| API["Eastmoney API"]
        API --> |"JSON Response"| Parse["JSON Parsing"]
        Parse --> DataFrame["DataFrame Creation"]
        DataFrame --> Return["Return Result"]
    end

    subgraph "Multitasking (for *_multi functions)"
        direction TB
        Items["Fund Codes List"] --> Tasks["Create Tasks"]
        Tasks --> |"@multitasking.task"| Parallel["Parallel Execution"]
        Parallel --> WaitForAll["Wait for All Tasks"]
        WaitForAll --> Combine["Combine Results"]
    end
```

Sources:
- [efinance/fund/getter.py:17-26]()
- [efinance/fund/getter.py:31-32]()
- [efinance/fund/getter.py:111-133]()

## API Endpoints

The Fund Module interacts with several Eastmoney API endpoints:

| Function | API Endpoint | Description |
|----------|--------------|-------------|
| `get_quote_history` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNHisNetList` | Historical net values |
| `get_realtime_increase_rate` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNFInfo` | Real-time estimates |
| `get_invest_position` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNInverstPosition` | Stock holdings |
| `get_period_change` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNPeriodIncrease` | Performance by period |
| `get_public_dates` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNIVInfoMultiple` | Disclosure dates |
| `get_types_percentage` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNAssetAllocationNew` | Asset type percentages |
| `get_base_info` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNNBasicInformation` | Basic fund information |
| `get_industry_distribution` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNSectorAllocation` | Industry distribution |
| `get_fund_codes` | `fund.eastmoney.com/data/rankhandler.aspx` | List of fund codes |
| `get_pdf_reports` | `api.fund.eastmoney.com/f10/JJGG` | Fund reports list |

Sources:
- [efinance/fund/getter.py:85-88]()
- [efinance/fund/getter.py:192-194]()
- [efinance/fund/getter.py:412-415]()
- [efinance/fund/getter.py:476-478]()
- [efinance/fund/getter.py:542-544]()
- [efinance/fund/getter.py:615-618]()
- [efinance/fund/getter.py:654-656]()
- [efinance/fund/getter.py:842-844]()
- [efinance/fund/getter.py:272-273]()
- [efinance/fund/getter.py:923-925]()

## Module Dependencies

The Fund Module has the following dependencies:

- **Internal Dependencies**:
  - `efinance.utils`: For type conversion and data processing
  - `efinance.common.config`: For configuration constants
  - `efinance.shared`: For session management
  - `efinance.fund.config`: For fund-specific headers

- **External Dependencies**:
  - `pandas`: For data structures and manipulation
  - `requests`: For HTTP requests
  - `jsonpath`: For JSON data extraction
  - `multitasking`: For concurrent processing
  - `tqdm`: For progress bars
  - `retry`: For request retry logic
  - `BeautifulSoup`: For HTML parsing (used in `get_fund_manager`)

Sources:
- [efinance/fund/getter.py:1-21]()
- [efinance/fund/__init__.py:1-29]()

## Usage Examples

For detailed examples of how to use the Fund Module functions, see the [Fund Examples](#8) page.

---

