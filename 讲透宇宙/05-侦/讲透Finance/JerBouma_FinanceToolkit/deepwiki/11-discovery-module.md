<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 11 Discovery Module · fetched 2026-11-12 -->

# Discovery Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/__init__.py](financetoolkit/__init__.py)
- [financetoolkit/discovery/discovery_controller.py](financetoolkit/discovery/discovery_controller.py)
- [financetoolkit/discovery/discovery_model.py](financetoolkit/discovery/discovery_model.py)
- [financetoolkit/fixedincome/__init__.py](financetoolkit/fixedincome/__init__.py)
- [financetoolkit/fixedincome/fred_model.py](financetoolkit/fixedincome/fred_model.py)
- [financetoolkit/portfolio/overview_model.py](financetoolkit/portfolio/overview_model.py)
- [financetoolkit/portfolio/portfolio_controller.py](financetoolkit/portfolio/portfolio_controller.py)
- [financetoolkit/portfolio/portfolio_model.py](financetoolkit/portfolio/portfolio_model.py)

</details>



## Purpose and Scope

The Discovery Module provides functions for searching and discovering financial instruments across multiple asset classes without requiring initialization of the main Toolkit controller. This module operates independently and directly queries the Financial Modeling Prep API to retrieve instrument lists, perform stock screening, and access market performance data.

The Discovery Module is a standalone component (Pattern 2 from the architecture diagrams) that can be used without ticker symbols or historical data. For company-specific analysis using discovered instruments, see the [Toolkit Controller](#2.1). For economics data not tied to specific instruments, see [Economics and Fixed Income Module](#9).

## Architecture Overview

The Discovery Module follows the controller-model separation pattern used throughout the FinanceToolkit. It consists of two primary components:

```mermaid
graph TB
    User["User/Analyst"]
    
    subgraph "Discovery Module"
        [DiscoveryController]["Discovery Controller<br/>financetoolkit/discovery/discovery_controller.py<br/>Discovery class"]
        [DiscoveryModel]["Discovery Model<br/>financetoolkit/discovery/discovery_model.py<br/>Pure functions"]
    end
    
    subgraph "External Services"
        [FMP]["Financial Modeling Prep API<br/>Primary Data Source"]
    end
    
    subgraph "Utilities"
        [FMPModel]["FMP Model<br/>get_financial_data()"]
        [ErrorModel]["Error Model<br/>handle_errors decorator<br/>check_for_error_messages()"]
        [Logger]["Logger Model<br/>setup_logger()"]
    end
    
    User -->|"Instantiates with API key"| [DiscoveryController]
    [DiscoveryController] -->|"Calls pure functions"| [DiscoveryModel]
    [DiscoveryModel] -->|"Uses"| [FMPModel]
    [DiscoveryModel] -->|"Uses"| [ErrorModel]
    [DiscoveryController] -->|"Uses"| [Logger]
    [FMPModel] -->|"HTTP requests"| [FMP]
    
    [DiscoveryController] -->|"Returns"| DataFrames["pd.DataFrame<br/>Symbol-indexed results"]
    DataFrames -->|"Can feed into"| Toolkit["Toolkit Controller<br/>For further analysis"]
```

**Diagram: Discovery Module Architecture**

The controller provides a user-friendly interface with validation and logging, while the model contains pure functions that construct API URLs and process responses. This separation allows the model functions to be reused elsewhere in the codebase if needed.

Sources: [financetoolkit/discovery/discovery_controller.py:27-100](), [financetoolkit/discovery/discovery_model.py:1-28]()

## Discovery Controller Class

The `Discovery` class serves as the primary entry point for the module. It requires a Financial Modeling Prep API key and automatically determines the user's subscription tier (Free or Premium) during initialization [financetoolkit/discovery/discovery_controller.py:35-99]().

```mermaid
graph LR
    [Init]["Discovery.__init__()"]
    
    subgraph "Initialization Steps"
        [APIKeyCheck]["Validate API key<br/>provided"]
        [PlanDetection]["determine_subscription_plan()"]
        [CacheSetup]["parse_use_cached_data()"]
        [SetPlan]["Set self._fmp_plan<br/>Free or Premium"]
    end
    
    subgraph "Public Methods"
        [Search]["search_instruments()"]
        [Screen]["get_stock_screener()"]
        [Lists]["get_*_list() methods<br/>stock, etf, crypto, forex<br/>commodity, index"]
        [Market]["Market data methods<br/>biggest gainers/losers<br/>most active, sector performance"]
        [Special]["Special queries<br/>shares float, delisted stocks"]
    end
    
    [Init] --> [APIKeyCheck]
    [APIKeyCheck] --> [PlanDetection]
    [PlanDetection] --> [CacheSetup]
    [CacheSetup] --> [SetPlan]
    
    [SetPlan] -.enables.-> [Search]
    [SetPlan] -.enables.-> [Screen]
    [SetPlan] -.enables.-> [Lists]
    [SetPlan] -.enables.-> [Market]
    [SetPlan] -.enables.-> [Special]
```

**Diagram: Discovery Controller Initialization and Methods**

The Discovery module also supports standalone caching via the `use_cached_data` parameter, allowing discovery results to be stored in the shared SQLite cache [financetoolkit/discovery/discovery_controller.py:87-96]().

Sources: [financetoolkit/discovery/discovery_controller.py:35-100](), [financetoolkit/discovery/discovery_model.py:31-78]()

## Search and Screening Functions

For details, see [Instrument Search and Screening](#11.1).

### search_instruments
The `search_instruments` method allows querying for financial instruments using different search criteria like `symbol`, `name`, `cik`, `cusip`, or `isin` [financetoolkit/discovery/discovery_controller.py:102-139](). It calls `discovery_model.get_instruments` which constructs the query URL and standardizes the response [financetoolkit/discovery/discovery_model.py:81-126]().

### get_stock_screener
The `get_stock_screener` method filters stocks based on multiple financial criteria including market cap, beta, dividend yield, and industry [financetoolkit/discovery/discovery_controller.py:160-252](). It handles complex query parameter construction in the model layer [financetoolkit/discovery/discovery_model.py:129-182]().

Sources: [financetoolkit/discovery/discovery_controller.py:102-252](), [financetoolkit/discovery/discovery_model.py:81-209]()

## Market Performance and Lists

For details, see [Market Performance and Lists](#11.2).

### Instrument List Functions
The module provides functions to retrieve complete lists for various asset classes:
*   `get_stock_list()`: Over 60,000 stocks [financetoolkit/discovery/discovery_controller.py:254-295]().
*   `get_etf_list()`: Global ETF listings [financetoolkit/discovery/discovery_controller.py:543-584]().
*   `get_crypto_list()`: Cryptocurrency pairs [financetoolkit/discovery/discovery_controller.py:586-625]().
*   `get_forex_list()`: Currency pairs [financetoolkit/discovery/discovery_controller.py:627-666]().

### Market Performance
Real-time and historical market trends are available via:
*   `get_biggest_gainers()` / `get_biggest_losers()`: Daily top movers [financetoolkit/discovery/discovery_controller.py:382-461]().
*   `get_sectors_performance()`: Historical sector returns [financetoolkit/discovery/discovery_controller.py:463-500]().
*   `get_delisted_stocks()`: Historical data on companies no longer trading [financetoolkit/discovery/discovery_controller.py:502-541]().

Sources: [financetoolkit/discovery/discovery_controller.py:254-747](), [financetoolkit/discovery/discovery_model.py:246-584]()

## Data Format and Standardization

All Discovery Module functions return pandas DataFrames with consistent column naming conventions. The standardization process occurs in the `discovery_model` functions, which rename raw API fields to user-friendly titles like `Market Cap`, `Exchange`, and `Change %` [financetoolkit/discovery/discovery_model.py:109-124]().

### API Integration and Error Handling
The module uses the `@handle_errors` decorator to manage API exceptions and rate limits [financetoolkit/discovery/discovery_controller.py:101](). It also utilizes `check_for_error_messages` to identify subscription-related restrictions [financetoolkit/discovery/discovery_model.py:104-106]().

Sources: [financetoolkit/discovery/discovery_controller.py:13-24](), [financetoolkit/discovery/discovery_model.py:104-126]()

---

