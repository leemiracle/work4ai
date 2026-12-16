<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)

</details>



The Core Architecture defines the foundational design patterns, initialization flow, and orchestration mechanisms that underpin the FinanceToolkit. This document covers the `Toolkit` controller class, the controller-model separation pattern, lazy module initialization, and the data pipeline infrastructure.

For specific data acquisition details, see [Data Acquisition Pipeline](#2.2). For module-specific architectures, see sections 3-8 for individual analysis modules. For data normalization specifics, see [Normalization and Caching](#2.3).

---

## Controller-Model Separation Pattern

The FinanceToolkit implements a strict controller-model architecture where the `Toolkit` class acts as the central controller, while separate model files handle data retrieval and processing. This separation ensures modularity and testability.

### Class Structure

```mermaid
graph TB
    subgraph "Controller Layer"
        Toolkit["Toolkit<br/>(toolkit_controller.py:80)"]
    end
    
    subgraph "Analysis Controllers"
        Ratios["Ratios<br/>(ratios_controller.py:39)"]
        Models["Models<br/>(models_controller.py:37)"]
        Options["Options<br/>(options_controller.py)"]
        Performance["Performance<br/>(performance_controller.py:40)"]
        Risk["Risk<br/>(risk_controller.py:57)"]
        Technicals["Technicals<br/>(technicals_controller.py)"]
    end
    
    subgraph "Data Models"
        FMP["fmp_model.py<br/>get_financial_data()<br/>get_historical_data()"]
        YF["yfinance_model.py<br/>get_financial_statement()<br/>get_reported_currency()"]
        Historical["historical_model.py<br/>get_historical_data()<br/>_covers_requested_range()"]
        Fundamentals["fundamentals_model.py<br/>collect_financial_statements()"]
        Normalization["normalization_model.py<br/>convert_financial_statements()<br/>initialize_statements_and_normalization()"]
    end
    
    subgraph "Utilities"
        Cache["cache_controller.py<br/>Cache class"]
        Logger["logger_model.py<br/>setup_logger()"]
        Error["error_model.py<br/>handle_errors decorator"]
        Helpers["helpers.py<br/>convert_period_end_dates_to_calendar_periods()<br/>enrich_historical_data()"]
    end
    
    Toolkit --> Ratios
    Toolkit --> Models
    Toolkit --> Options
    Toolkit --> Performance
    Toolkit --> Risk
    Toolkit --> Technicals
    
    Toolkit --> Historical
    Toolkit --> Fundamentals
    Toolkit --> Normalization
    
    Historical --> FMP
    Historical --> YF
    Fundamentals --> FMP
    Fundamentals --> YF
    Fundamentals --> Normalization
    
    Toolkit --> Cache
    Toolkit --> Logger
    FMP --> Error
    YF --> Error
    Historical --> Helpers
```

**Sources:** [financetoolkit/toolkit_controller.py:80-116](), [financetoolkit/historical_model.py:173-183](), [financetoolkit/fundamentals_model.py:27-44](), [financetoolkit/normalization_model.py:19-52]()

The controller never directly calls external APIs. Instead, it delegates to model functions that encapsulate all data source interactions. This allows for consistent error handling, caching, and source fallback logic.

**Key Responsibilities:**

| Component | Responsibility | Primary Methods |
|-----------|---------------|-----------------|
| `Toolkit` | Configuration, state management, module orchestration | `__init__()`, property getters |
| Model files | Data acquisition, API calls, data transformation | `get_*()`, `collect_*()` |
| Controller modules | Analysis calculations, ratio/metric computation | Module-specific methods |
| Utilities | Cross-cutting concerns (logging, caching, errors) | Helper functions |

---

## Initialization Flow

The `Toolkit` class initialization follows a multi-stage process that validates configuration, loads cached data, and prepares data structures without immediately fetching data (lazy loading).

### Initialization Sequence

```mermaid
graph TB
    Start["Toolkit.__init__()"]
    
    Start --> ValidateParams["Validate Parameters<br/>Lines 176-200<br/>Date format, risk_free_rate"]
    ValidateParams --> CheckCache["Check use_cached_data<br/>Lines 250-319"]
    
    CheckCache --> LoadCache{"Cache<br/>Exists?"}
    LoadCache -->|Yes| OverwriteConfig["Overwrite Config from Cache<br/>Lines 258-302<br/>tickers, dates, benchmark"]
    LoadCache -->|No| SaveConfig["Save Current Config<br/>Lines 306-319"]
    
    OverwriteConfig --> ProcessTickers["Process Tickers<br/>Lines 321-338"]
    SaveConfig --> ProcessTickers
    
    ProcessTickers --> ConvertISIN["Convert ISIN to Ticker<br/>Line 337<br/>convert_isin_to_ticker()"]
    ConvertISIN --> Deduplicate["Remove Duplicates<br/>Lines 340-350"]
    Deduplicate --> ValidateSource["Validate enforce_source<br/>Lines 361-372"]
    
    ValidateSource --> TestAPI["Test API Key<br/>Lines 374-409<br/>_determine_subscription_plan()"]
    TestAPI --> InitDataFrames["Initialize Empty DataFrames<br/>Lines 415-559"]
    
    InitDataFrames --> InitHistorical["Historical Data Structures<br/>Lines 478-498<br/>daily, weekly, monthly, etc."]
    InitDataFrames --> InitStatements["Financial Statement Structures<br/>Lines 500-530<br/>balance, income, cash"]
    InitDataFrames --> InitRates["Risk-Free & Exchange Rates<br/>Lines 539-558"]
    
    InitHistorical --> LoadNormalization["Load Normalization Formats<br/>Lines 503-526<br/>_initialize_statements_and_normalization()"]
    InitStatements --> LoadNormalization
    
    LoadNormalization --> End["Initialization Complete<br/>No data fetched yet"]
```

**Sources:** [financetoolkit/toolkit_controller.py:91-564](), [financetoolkit/normalization_model.py:19-143]()

### Configuration Parameters

The `__init__` method accepts 20+ parameters that control behavior:

```python
# Core configuration - Lines 93-101
tickers: list | str | None = None
api_key: str = API_KEY
start_date: str | None = None
end_date: str | None = None
quarterly: bool = False
use_cached_data: bool | str = False
risk_free_rate: str = "10y"
benchmark_ticker: str | None = "SPY"
enforce_source: str | None = None

# Custom data - Lines 102-106
historical: pd.DataFrame = pd.DataFrame()
balance: pd.DataFrame = pd.DataFrame()
income: pd.DataFrame = pd.DataFrame()
cash: pd.DataFrame = pd.DataFrame()
format_location: str = ""

# Behavior flags - Lines 107-116
convert_currency: bool | None = None
reverse_dates: bool = True
intraday_period: str | None = None
rounding: int | None = 4
remove_invalid_tickers: bool = False
sleep_timer: bool | None = None
progress_bar: bool = True
fred_api_key: str = FRED_API_KEY
allow_stale_oecd_cache: bool = True
```

**Sources:** [financetoolkit/toolkit_controller.py:91-116]()

### API Key Testing and Plan Detection

The initialization automatically tests the API key to determine the user's subscription plan, which affects retry logic, rate limiting, and currency conversion capabilities:

```mermaid
graph LR
    Init["__init__"] --> TestKey{"API Key<br/>Provided?"}
    
    TestKey -->|Yes| CallTest["Call FMP Test Endpoint<br/>Lines 378-382<br/>_determine_subscription_plan()"]
    TestKey -->|No| SetFree["Set _fmp_plan = 'Free'<br/>_enforce_source = 'YahooFinance'"]
    
    CallTest --> CheckResponse{"Response<br/>Type?"}
    
    CheckResponse -->|"PREMIUM QUERY PARAMETER"| SetFreePlan["_fmp_plan = 'Free'"]
    CheckResponse -->|"EXCLUSIVE ENDPOINT"| SetFreePlan
    CheckResponse -->|"INVALID API KEY"| InvalidKey["_fmp_plan = 'Free'<br/>_enforce_source = 'YahooFinance'<br/>Log Error"]
    CheckResponse -->|"LIMIT REACH"| SetFreePlan
    CheckResponse -->|Valid Data| SetPremium["_fmp_plan = 'Premium'"]
    
    SetFreePlan --> ConfigTimer["Configure sleep_timer<br/>Lines 407-409<br/>Premium: True, Free: False"]
    SetPremium --> ConfigTimer
    InvalidKey --> ConfigTimer
    SetFree --> ConfigTimer
    
    ConfigTimer --> SetCurrency["Set convert_currency<br/>Lines 533-537<br/>Premium: True, Free: False"]
```

**Sources:** [financetoolkit/toolkit_controller.py:374-409](), [financetoolkit/fmp_model.py:146-200]()

---

## Module Property Pattern

Analysis modules (Ratios, Models, Options, etc.) are accessed via Python `@property` decorators that implement lazy initialization. Modules are only instantiated when first accessed, and data is fetched on-demand.

### Property-Based Lazy Loading

```mermaid
graph TB
    Access["User: toolkit.ratios"]
    
    Access --> PropertyCall["@property ratios<br/>Line 566"]
    PropertyCall --> CheckStatements{"Financial<br/>Statements<br/>Empty?"}
    
    CheckStatements -->|Yes| FetchStatements["Fetch Statements<br/>Lines 616-652<br/>get_balance_sheet_statement()<br/>get_income_statement()<br/>get_cash_flow_statement()"]
    CheckStatements -->|No| CheckHistorical
    
    FetchStatements --> ValidateData{"All Statements<br/>Still Empty?"}
    ValidateData -->|Yes| RaiseError["Raise ValueError<br/>Lines 654-663<br/>'datasets could not be populated'"]
    ValidateData -->|No| CheckHistorical
    
    CheckHistorical{"Historical<br/>Data Empty?"}
    CheckHistorical -->|Yes| FetchHistorical["Fetch Historical Data<br/>Lines 674-677<br/>get_historical_data(period)"]
    CheckHistorical -->|No| BuildDict
    
    FetchHistorical --> BuildDict["Build Historical Dict<br/>Lines 679-686<br/>period: quarterly/yearly<br/>daily: daily_historical_data"]
    
    BuildDict --> Instantiate["Instantiate Ratios<br/>Lines 692-702<br/>Ratios(tickers, historical,<br/>balance, income, cash)"]
    
    Instantiate --> CheckPortfolio{"Portfolio<br/>Weights?"}
    CheckPortfolio -->|Yes| SetWeights["Set Portfolio Weights<br/>Lines 704-705<br/>ratios._portfolio_weights"]
    CheckPortfolio -->|No| Return
    SetWeights --> Return["Return Ratios Instance"]
```

**Sources:** [financetoolkit/toolkit_controller.py:566-707]()

### Module Instantiation Pattern

Each analysis module property follows this pattern:

1. **Check Required Data:** Verify that necessary datasets exist
2. **Fetch Missing Data:** Call appropriate `get_*` methods to populate missing data
3. **Validate Data:** Ensure data was successfully retrieved
4. **Prepare Configuration:** Build dictionaries/parameters for the module
5. **Instantiate Module:** Create the analysis controller instance
6. **Apply Extensions:** Add portfolio weights or other context
7. **Return Instance:** Provide the fully-configured module

**Example - Models Property:**

```python
@property
def models(self) -> Models:
    # 1. Check required data (lines 741-773)
    empty_data: list = []
    if self._balance_sheet_statement.empty:
        empty_data.append("Balance Sheet Statement")
    
    # 2. Fetch missing data (lines 760-773)
    for statement in empty_data:
        if statement == "Balance Sheet Statement":
            self.get_balance_sheet_statement(progress_bar=False)
    
    # 3. Validate data (lines 775-783)
    if (self._balance_sheet_statement.empty and 
        self._income_statement.empty and 
        self._cash_flow_statement.empty):
        raise ValueError("datasets could not be populated...")
    
    # 4. Prepare configuration (lines 795-812)
    historical_data = {
        "daily": self._daily_historical_data,
        "weekly": self._weekly_historical_data,
    }
    
    # 5. Instantiate module (lines 814-828)
    models = Models(
        tickers=self._tickers,
        historical_data=historical_data,
        balance=self._balance_sheet_statement,
        # ... other parameters
    )
    
    # 6-7. Apply extensions and return (lines 830-832)
    if self._portfolio_weights:
        models._portfolio_weights = self._portfolio_weights
    return models
```

**Sources:** [financetoolkit/toolkit_controller.py:709-832]()

---

## State Management

The `Toolkit` class maintains extensive internal state across multiple categories of data. All state variables are prefixed with `_` to indicate they are private.

### State Categories

```mermaid
graph TB
    subgraph "Configuration State"
        Config["_api_key<br/>_tickers<br/>_start_date<br/>_end_date<br/>_quarterly<br/>_benchmark_ticker<br/>_risk_free_rate<br/>_rounding"]
    end
    
    subgraph "Cache Configuration"
        CacheConfig["_use_cached_data<br/>_cached_data_location"]
    end
    
    subgraph "Source Configuration"
        SourceConfig["_enforce_source<br/>_fmp_plan ('Free'/'Premium')<br/>_sleep_timer<br/>_progress_bar"]
    end
    
    subgraph "Historical Data State (Daily)"
        DailyHist["_daily_historical_data<br/>_intraday_historical_data"]
    end
    
    subgraph "Historical Data State (Periods)"
        PeriodHist["_weekly_historical_data<br/>_monthly_historical_data<br/>_quarterly_historical_data<br/>_yearly_historical_data"]
    end
    
    subgraph "Financial Statement State"
        Statements["_balance_sheet_statement<br/>_income_statement<br/>_cash_flow_statement<br/>_statistics_statement"]
    end
    
    subgraph "Statement Growth State"
        Growth["_balance_sheet_statement_growth<br/>_income_statement_growth<br/>_cash_flow_statement_growth"]
    end
    
    subgraph "FMP Additional Data"
        FMPData["_profile<br/>_quote<br/>_rating<br/>_analyst_estimates<br/>_dividend_calendar<br/>_earnings_calendar<br/>_esg_scores"]
    end
    
    subgraph "Risk-Free Rate State"
        RiskFree["_daily_risk_free_rate<br/>_weekly_risk_free_rate<br/>_monthly_risk_free_rate<br/>_quarterly_risk_free_rate<br/>_yearly_risk_free_rate"]
    end
    
    subgraph "Treasury & Exchange State"
        Rates["_daily_treasury_data<br/>_weekly_treasury_data<br/>...<br/>_daily_exchange_rate_data<br/>_weekly_exchange_rate_data<br/>..."]
    end
    
    subgraph "Normalization Formats"
        Formats["_fmp_balance_sheet_statement_generic<br/>_yf_balance_sheet_statement_generic<br/>_fmp_income_statement_generic<br/>_yf_income_statement_generic<br/>_fmp_cash_flow_statement_generic<br/>_yf_cash_flow_statement_generic"]
    end
    
    subgraph "Currency & Portfolio"
        Other["_currencies<br/>_statement_currencies<br/>_convert_currency<br/>_portfolio_weights"]
    end
```

**Sources:** [financetoolkit/toolkit_controller.py:203-562]()

### State Initialization Phases

| Phase | Lines | State Variables | Purpose |
|-------|-------|-----------------|---------|
| Core Config | 203-248 | `_api_key`, `_tickers`, `_start_date`, `_end_date`, `_quarterly` | Basic user configuration |
| Cache Config | 250-319 | `_use_cached_data`, `_cached_data_location` | Cache management and loading |
| Source Config | 361-412 | `_enforce_source`, `_fmp_plan`, `_sleep_timer` | Data source and API behavior |
| FMP Data | 415-452 | `_profile`, `_quote`, `_rating`, etc. | Additional FMP endpoints |
| Intraday | 454-475 | `_intraday_period`, `_intraday_historical_data` | Intraday data support |
| Daily Historical | 478-491 | `_daily_historical_data`, `_historical` | Primary historical data |
| Period Historical | 493-498 | `_weekly_historical_data`, `_monthly_historical_data`, etc. | Aggregated periods |
| Statements | 503-526 | `_balance_sheet_statement`, `_income_statement`, `_cash_flow_statement` | Financial statements |
| Statement Growth | 528-530 | `_balance_sheet_statement_growth`, etc. | Growth calculations |
| Currency | 531-537 | `_currencies`, `_statement_currencies`, `_convert_currency` | Currency conversion |
| Risk-Free Rates | 539-544 | `_daily_risk_free_rate`, etc. | Risk-free rate data |
| Treasury | 546-551 | `_daily_treasury_data`, etc. | Treasury data |
| Exchange Rates | 553-558 | `_daily_exchange_rate_data`, etc. | Exchange rate data |
| Portfolio | 560-562 | `_portfolio_weights` | Portfolio analysis |

**Sources:** [financetoolkit/toolkit_controller.py:203-562]()

---

## Data Fetching Methods

The `Toolkit` class provides public methods for fetching and populating data on-demand. These methods handle threading, caching, and source fallback automatically.

### Primary Data Fetching Methods

```mermaid
graph TB
    subgraph "Financial Statements"
        GetBalance["get_balance_sheet_statement()<br/>Lines 1476-1572"]
        GetIncome["get_income_statement()<br/>Lines 1574-1670"]
        GetCash["get_cash_flow_statement()<br/>Lines 1672-1768"]
    end
    
    subgraph "Historical Data"
        GetHistorical["get_historical_data()<br/>Lines 1770-2015<br/>period: daily/weekly/monthly/quarterly/yearly"]
        GetStatistics["get_historical_statistics()<br/>Lines 2017-2071"]
    end
    
    subgraph "Additional FMP Data"
        GetProfile["get_profile()<br/>Lines 2073-2124"]
        GetQuote["get_quote()<br/>Lines 2126-2176"]
        GetRating["get_rating()<br/>Lines 2178-2228"]
        GetAnalyst["get_analyst_estimates()<br/>Lines 2230-2295"]
    end
    
    GetBalance --> CollectStatements["fundamentals_model.collect_financial_statements()"]
    GetIncome --> CollectStatements
    GetCash --> CollectStatements
    
    GetHistorical --> HistoricalModel["historical_model.get_historical_data()"]
    GetHistorical --> ConvertPeriod["historical_model.convert_daily_to_other_period()"]
    
    GetStatistics --> HistoricalModel
    
    GetProfile --> FMPModel["fmp_model.get_profile()"]
    GetQuote --> FMPModel
    GetRating --> FMPModel
    GetAnalyst --> FMPModel
```

**Sources:** [financetoolkit/toolkit_controller.py:1476-2401](), [financetoolkit/fundamentals_model.py:27-44](), [financetoolkit/historical_model.py:173-183]()

### Method Call Pattern

Each `get_*` method follows this pattern:

```python
def get_balance_sheet_statement(
    self,
    growth: bool = False,
    lag: int | list[int] = 1,
    rounding: int | None = None,
    progress_bar: bool | None = None,
) -> pd.DataFrame:
    # 1. Check if already populated
    if not self._balance_sheet_statement.empty and not growth:
        return self._balance_sheet_statement
    
    # 3. Call model function
    (
        balance_sheet_statement,
        balance_sheet_statement_statistics,
        no_data,
    ) = collect_financial_statements(
        tickers=self._tickers,
        statement="balance",
        api_key=self._api_key,
        # ... other parameters
    )
    
    # 5. Store results in instance state
    self._balance_sheet_statement = balance_sheet_statement
    
    # 6. Calculate growth if requested
    if growth:
        self._balance_sheet_statement_growth = calculate_growth(...)
        return self._balance_sheet_statement_growth
    
    return self._balance_sheet_statement
```

**Sources:** [financetoolkit/toolkit_controller.py:1476-1572]()

---

## Threading Model

Data fetching operations use Python's `threading` module to parallelize API calls across multiple tickers, significantly reducing total fetch time.

### Multi-Threaded Data Acquisition

```mermaid
graph TB
    Start["get_historical_data(tickers=['AAPL', 'MSFT', 'GOOGL'])"]
    
    Start --> CreateDict["Initialize Dictionaries<br/>Lines 207-211<br/>historical_data_dict = {}<br/>threads = []"]
    
    Iterator --> LoopStart{"For Each<br/>Ticker"}
    
    LoopStart -->|Next Ticker| Sleep["time.sleep(0.1)<br/>Line 216<br/>Rate limit protection"]
    
    Sleep --> CreateThread["Create Thread<br/>Lines 218-223<br/>threading.Thread(<br/>  target=worker,<br/>  args=(ticker, dict, ...))"]
    
    CreateThread --> StartThread["thread.start()<br/>Line 222"]
    
    LoopStart -->|All Tickers| JoinThreads["Join All Threads<br/>Lines 225-226<br/>for thread in threads:<br/>  thread.join()"]
    
    subgraph "Worker Function (Parallel Execution)"
        Worker["worker(ticker, dict, ...)<br/>Line 132"]
        Worker --> TryFMP{"enforce_source?"}
        TryFMP -->|FMP| CallFMP["fmp_model.get_historical_data()"]
        TryFMP -->|YF| CallYF["yfinance_model.get_historical_data()"]
        CallFMP --> CheckEmpty{"Data Empty?"}
        CheckEmpty -->|Yes, No Enforce| CallYF
        CheckEmpty -->|No| StoreResult["data_dict[ticker] = data"]
    end
    
    JoinThreads --> Concat["Concatenate Results<br/>Lines 279-281<br/>pd.concat(historical_data_dict)"]
```

**Sources:** [financetoolkit/historical_model.py:119-226](), [financetoolkit/fundamentals_model.py:132-170]()

---

## Normalization Pipeline

Financial statement data from different sources (FMP, Yahoo Finance) and custom inputs require normalization to a common format for consistent analysis.

### Normalization Process Flow

```mermaid
graph TB
    Start["collect_financial_statements()"]
    
    Start --> Threaded["Multi-Threaded Fetch<br/>Lines 132-170<br/>FMP & Yahoo Finance"]
    
    Threaded --> CheckSource{"Data<br/>Source?"}
    
    CheckSource -->|FMP| FMPPath["FMP Data Pipeline"]
    CheckSource -->|Yahoo Finance| YFPath["Yahoo Finance Pipeline"]
    
    FMPStats --> FMPNorm["Convert to Standard Format<br/>normalization_model.convert_financial_statements()"]
    
    Combine --> ConvertDates["Convert Date Labels<br/>PeriodIndex (Q or Y)"]
    
    ConvertDates --> Round["Round Values<br/>apply_rounding()"]
    
    Round --> Return["Return<br/>(statement_total, statistics, no_data)"]
```

**Sources:** [financetoolkit/fundamentals_model.py:27-304](), [financetoolkit/normalization_model.py:190-339]()

---

## Error Handling Architecture

The toolkit implements comprehensive error handling across multiple levels to ensure graceful degradation and informative error messages.

### Error Handling Levels

```mermaid
graph TB
    subgraph "Level 1: API Call Level"
        API["fmp_model.get_financial_data()<br/>Lines 40-135"]
        API --> Retry["Retry Logic<br/>Lines 63-134<br/>RETRY_LIMIT for connection errors"]
        Retry --> ErrorDF["Return Error DataFrame<br/>Lines 88-121<br/>Columns: LIMIT REACH, INVALID API KEY, etc."]
    end
    
    subgraph "Level 2: Model Function Level"
        Model["get_historical_data()<br/>historical_model.py"]
        Model --> EmptyCheck["Check if Data Empty<br/>Lines 150-171<br/>_covers_requested_range()"]
    end
    
    subgraph "Level 3: Controller Level"
        Controller["Toolkit.get_*_statement()"]
        Controller --> RemoveInvalid{"remove_invalid_tickers?"}
        RemoveInvalid -->|Yes| UpdateTickers["Remove from self._tickers<br/>Lines 1555-1560"]
    end
```

**Sources:** [financetoolkit/fmp_model.py:40-135](), [financetoolkit/historical_model.py:106-171](), [financetoolkit/toolkit_controller.py:1476-1572]()

---

## Summary

The Core Architecture of FinanceToolkit is built on these foundational principles:

1. **Controller-Model Separation:** The `Toolkit` class orchestrates, while model files handle data operations [financetoolkit/toolkit_controller.py:80]().
2. **Lazy Initialization:** Modules and data are only instantiated/fetched when accessed via `@property` decorators [financetoolkit/toolkit_controller.py:566]().
3. **Multi-Threaded Fetching:** Parallel API calls significantly reduce data retrieval time [financetoolkit/historical_model.py:119]().
4. **Comprehensive State Management:** Extensive instance variables track configuration, data, and normalization formats [financetoolkit/toolkit_controller.py:203]().
5. **Automatic Normalization:** Data from different sources is standardized using CSV mapping files [financetoolkit/normalization_model.py:146]().
6. **Robust Error Handling:** Multiple levels of error checking with subscription-aware messages [financetoolkit/fmp_model.py:77]().
7. **Source Fallback:** Automatic fallback from FMP to Yahoo Finance ensures data availability [financetoolkit/historical_model.py:173]().

**Sources:** [financetoolkit/toolkit_controller.py](), [financetoolkit/historical_model.py](), [financetoolkit/fundamentals_model.py](), [financetoolkit/normalization_model.py](), [financetoolkit/fmp_model.py](), [financetoolkit/yfinance_model.py]()

---

