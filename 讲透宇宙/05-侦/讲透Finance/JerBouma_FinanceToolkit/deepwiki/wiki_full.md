# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The FinanceToolkit is a comprehensive open-source Python library that provides transparent, consistent financial calculations for analyzing equities, options, fixed income, portfolios, and macroeconomic indicators. The toolkit implements **over 150 financial functions** (exposing 500+ methods via its controller) across specialized modules, with every calculation method fully documented and transparent.

## The Problem

Financial metrics vary significantly across data providers. For example, Microsoft's Price-to-Earnings (PE) ratio on May 6, 2023, was reported as: 28.93 (Stockopedia), 32.05 (Morningstar), 33.80 (Yahoo Finance), and 34.4 (Companies Market Cap). All calculations are technically correct but use different methodologies. Most providers do not disclose their calculation methods, creating inconsistencies.

## The Solution

The FinanceToolkit provides a single, unified implementation of 500+ financial methods with complete transparency [README.md:20-21](). Every calculation is implemented in plain Python with clear formulas, allowing users to verify the methodology [financetoolkit/ratios/valuation_model.py:1-20](). The toolkit supports:

- **Equities**: Stocks, ETFs, Indices [pyproject.toml:33-38]()
- **Options**: European and American options with Black-Scholes and Binomial Tree models [examples/Finance Toolkit - 5. Options Module.ipynb:98-99]()
- **Fixed Income**: Bond pricing, duration, convexity, and yield curve analysis [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:1-10]()
- **Macroeconomics**: GDP, CPI, unemployment, and interest rates for 60+ countries [examples/Finance Toolkit - 9. Economics Module.ipynb:94-95]()
- **Portfolios**: Transaction tracking, PnL calculation, and performance attribution [examples/Finance Toolkit - 11. Portfolio Module.ipynb:1-10]()
- **MCP Server**: Integration for AI agents (Claude, Cursor) via Model Context Protocol [README.md:27-29]()

For installation and setup information, see [Installation and Setup](#1.1). For details about configuring data sources and API keys, see [Data Sources and API Keys](#1.2).

Sources: [README.md:16-24](), [pyproject.toml:24-42](), [examples/Finance Toolkit - 1. Getting Started.ipynb:11]()

## Layered Architecture

The FinanceToolkit follows a layered architecture with clear separation between data sources, orchestration, analysis modules, and infrastructure. The architecture is designed for modularity and transparent calculations.

### Architecture Diagram

```mermaid
graph TB
    subgraph "External Data Sources"
        FMP["Financial Modeling Prep API<br/>Primary: Statements + Historical"]
        YF["Yahoo Finance<br/>Fallback: Historical + Options"]
        OECD["OECD API<br/>Economic Indicators"]
        GMDB["Global Macro Database<br/>Economic Data"]
    end
    
    subgraph "Core Toolkit Layer"
        TC["Toolkit Controller<br/>financetoolkit/toolkit_controller.py"]
        HM["Historical Model<br/>financetoolkit/historical_model.py"]
        FM["Fundamentals Model<br/>financetoolkit/fundamentals_model.py"]
        NM["Normalization Model<br/>financetoolkit/normalization_model.py"]
    end
    
    subgraph "Analysis Modules"
        Ratios["Ratios Module<br/>financetoolkit/ratios/"]
        Models["Models Module<br/>financetoolkit/models/"]
        Options["Options Module<br/>financetoolkit/options/"]
        Technicals["Technicals Module<br/>financetoolkit/technicals/"]
        Risk["Risk Module<br/>financetoolkit/risk/"]
        Performance["Performance Module<br/>financetoolkit/performance/"]
        Econometrics["Econometrics Module<br/>financetoolkit/econometrics/"]
    end
    
    subgraph "Infrastructure"
        Cache["Cache Model<br/>financetoolkit/cache_model.py"]
        MCP["MCP Server<br/>financetoolkit/mcp_server/"]
    end
    
    FMP --> TC
    YF --> TC
    OECD --> TC
    
    TC --> HM
    TC --> FM
    TC --> NM
    
    HM --> Ratios
    FM --> Ratios
    HM --> Options
    HM --> Technicals
    TC --> Econometrics
    
    TC --> Cache
    TC --> MCP
```
Sources: [financetoolkit/toolkit_controller.py:70-316](), [README.md:48-62](), [pyproject.toml:72-78]()

### Layer Responsibilities

**External Data Sources**: The system prioritizes Financial Modeling Prep (FMP) for comprehensive data but automatically falls back to Yahoo Finance when API limits are reached [examples/Finance Toolkit - 1. Getting Started.ipynb:95](). Economic modules access OECD and FRED [examples/Finance Toolkit - 9. Economics Module.ipynb:39-43]().

**Core Toolkit Layer**: The `Toolkit` class in `financetoolkit/toolkit_controller.py` acts as the central orchestrator [financetoolkit/toolkit_controller.py:70](). It initializes data models (`HistoricalModel`, `FundamentalsModel`), manages caching, and exposes analysis modules as properties.

**Analysis Modules**: Divided into specialized categories. For instance, the `Econometrics` module requires optional dependencies like `statsmodels` [pyproject.toml:56-60]() and provides regression and time-series forecasting [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-61]().

**Infrastructure**: Includes the SQLite-based `CacheModel` for performance [financetoolkit/cache_model.py]() and the `mcp_server` which exposes the toolkit to LLMs [pyproject.toml:61-70]().

Sources: [financetoolkit/toolkit_controller.py:70-316](), [pyproject.toml:44-70](), [examples/Finance Toolkit - 1. Getting Started.ipynb:32-39]()

## Module Scale and Coverage

The toolkit organizes 500+ methods into categorical modules accessible via the `Toolkit` controller.

| Module | Primary Focus | Access Pattern |
|--------|---------------|----------------|
| **Ratios** | Efficiency, Liquidity, Profitability, Solvency, Valuation | `toolkit.ratios.get_*()` |
| **Models** | DuPont, DCF, WACC, Altman Z-Score, Piotroski F-Score | `toolkit.models.get_*()` |
| **Options** | Black-Scholes, Binomial Trees, 18+ Greeks | `toolkit.options.get_*()` |
| **Technicals** | 40+ Indicators (RSI, MACD, Ichimoku) | `toolkit.technicals.get_*()` |
| **Risk** | VaR, CVaR, GARCH, Drawdowns | `toolkit.risk.get_*()` |
| **Performance** | Alpha/Beta, Sharpe, Fama-French 5-Factor | `toolkit.performance.get_*()` |
| **Econometrics** | OLS, Panel Data, Unit Root, Cointegration | `toolkit.econometrics.*` |
| **Economics** | Macro indicators (GDP, CPI, Unemployment) | `toolkit.economics.get_*()` |
| **Discovery** | Stock screening, Market lists, News | `Discovery()` |

### Function Naming Convention

The toolkit uses two function naming patterns:
- **`get_*()`**: Returns a single metric (e.g., `get_gross_margin()`) [examples/Finance Toolkit - 0. README Examples.ipynb:157-186]().
- **`collect_*()`**: Returns multiple related metrics as a DataFrame (e.g., `collect_profitability_ratios()`) [examples/Finance Toolkit - 0. README Examples.ipynb:163-169]().

Sources: [README.md:305-313](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-186](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-61]()

## User Interaction Patterns

The FinanceToolkit supports several distinct usage patterns:

### Pattern 1: Company Analysis (Primary)
Initialize `Toolkit` with tickers to fetch historical and fundamental data automatically.
```python
from financetoolkit import Toolkit
companies = Toolkit(["AAPL", "MSFT"], api_key=API_KEY, start_date="2020-01-01")
ratios = companies.ratios.collect_profitability_ratios()
```
Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:84-88]()

### Pattern 2: Market Discovery
Use the `Discovery` module to find instruments or screen stocks without a full toolkit initialization.
```python
from financetoolkit import Discovery
discovery = Discovery(api_key=API_KEY)
stocks = discovery.get_stock_screener(market_cap_greater_than=1000000000)
```
Sources: [examples/Finance Toolkit - 2. Discovery Module.ipynb:85-86]()

### Pattern 3: Econometrics & AI (Advanced)
Use the `Econometrics` module for statistical analysis or the `MCP Server` to interact via AI.
```python
# Econometrics usage
ols_results = companies.econometrics.get_ols_regression(dependent="AAPL", independent=["MSFT", "GOOGL"])
```
Sources: [examples/Finance Toolkit - 12. Econometrics Module.ipynb:78-97](), [pyproject.toml:72-75]()

## Design Principles

1. **Transparency**: All formulas are documented in docstrings and implemented in pure Python [README.md:20-21]().
2. **MVC Pattern**: Clear separation between `*_model.py` (calculations) and `*_controller.py` (data management) [CONTRIBUTING.md:52-64]().
3. **Consistency**: All modules support standard parameters like `period` (daily, weekly, monthly, quarterly, yearly), `growth`, and `trailing` [examples/Finance Toolkit - 1. Getting Started.ipynb:95](), [examples/Finance Toolkit - 0. README Examples.ipynb:172-177]().
4. **Resilience**: Automatic fallback from FMP to Yahoo Finance and built-in rate limit management for Free tier users (250 requests/day) [examples/Finance Toolkit - 1. Getting Started.ipynb:32-39]().

Sources: [README.md:20-21](), [pyproject.toml:44-54](), [CONTRIBUTING.md:10-64]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [medium.pdf](medium.pdf)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides step-by-step instructions for installing the `FinanceToolkit` and setting up your environment to begin financial analysis. The `FinanceToolkit` is a comprehensive library for transparent financial analysis with extensive capabilities for calculating financial ratios, retrieving historical data, and performing various financial modeling tasks.

## System Requirements

The `FinanceToolkit` requires Python 3.11 through 3.15 and is configured in [pyproject.toml:43]() with `requires-python = ">=3.11, <3.16"`. The package uses `hatchling` as the build backend [pyproject.toml:109-111]().

### Core Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pandas` | ≥ 3.0 | Data manipulation and DataFrame operations |
| `scikit-learn` | ≥ 1.6 | Statistical models and machine learning utilities |
| `requests` | ≥ 2.32 | HTTP client for API data retrieval |
| `yfinance` | (latest) | Yahoo Finance data source fallback |
| `openpyxl` | ≥ 3.1 | Excel file I/O for portfolio transactions |
| `pyyaml` | ≥ 6.0 | Configuration management for Portfolio and MCP |

All core dependencies are specified in [pyproject.toml:44-54]().

### Optional Dependencies

The toolkit provides optional extras for specialized functionality:

- **Econometrics**: Required for advanced statistical analysis via `toolkit.econometrics` [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60](). Includes `statsmodels` and `linearmodels` [pyproject.toml:56-60]().
- **MCP**: Required for running the Model Context Protocol server to expose tools to AI agents [pyproject.toml:61-70]().

### Development Dependencies

For contributors, development dependencies include testing and linting tools defined in [pyproject.toml:80-101]():

- **Testing**: `pytest`, `pytest-mock`, `pytest-recording`, `pytest-cov`, `pytest-timeout`.
- **Linting**: `black`, `ruff`, `codespell`.
- **Environment**: `uv`, `ipykernel`, `jupyter`, `matplotlib`, `seaborn`.

Sources: [pyproject.toml:43-101](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60]()

## Installation Methods

### Standard Installation via pip

Install the latest version from PyPI:

```bash
pip install financetoolkit -U
```

To include optional econometrics features:

```bash
pip install financetoolkit[econometrics] -U
```

The package is published as `financetoolkit` [pyproject.toml:2]() with the current version defined in [pyproject.toml:3]().

### Installation via uv (Recommended)

The project uses `uv` for high-performance dependency management [.github/workflows/unit_tests.yml:25-26]().

```bash
# Install the project and all dev dependencies
uv sync --extra mcp --extra econometrics
```

The project includes a `uv.lock` file for reproducible builds [uv.lock:1-17]().

### Installation via Poetry

For projects using Poetry:

```bash
poetry add financetoolkit
```

Sources: [README.md:37-41](), [pyproject.toml:1-127](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:18-23]()

## Installation Flow

The following diagram illustrates the setup process:

```mermaid
flowchart LR
    A["Python Environment\n>=3.11"] --> B["Install FinanceToolkit\npip install financetoolkit -U"]
    B --> C["Optional Extras\npip install 'financetoolkit[econometrics]'"]
    C --> D["Obtain API Key\nFinancialModelingPrep"]
    D --> E["Initialize Toolkit\nwith API key"]
```

Sources: [README.md:48-73](), [pyproject.toml:43-60](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:31-38]()

## API Key Configuration

### Financial Modeling Prep (FMP)

The `FinanceToolkit` prioritizes FMP for financial statement data. An API key is required for core fundamental analysis.

**API Key Acquisition**:
1. Obtain an API key from [Financial Modeling Prep](https://www.jeroenbouma.com/fmp) [examples/Finance Toolkit - 12. Econometrics Module.ipynb:35]().
2. **Free Plan**: Limited to 250 requests/day, 5 years of data, and US exchanges only [examples/Finance Toolkit - 12. Econometrics Module.ipynb:31]().
3. **Premium Plan**: Provides 30+ years of data and global exchange support.

**Basic Configuration**:

```python
from financetoolkit import Toolkit

API_KEY = "YOUR_FMP_API_KEY"
companies = Toolkit(
    tickers=['AAPL', 'MSFT'],
    api_key=API_KEY,
    start_date="2019-01-01"
)
```

Sources: [examples/Finance Toolkit - 12. Econometrics Module.ipynb:31-53](), [README.md:53-62]()

## Toolkit Initialization Parameters

The `Toolkit` class acts as the central controller [CONTRIBUTING.md:12-14]().

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tickers` | `list[str]` | List of symbols to analyze [examples/Finance Toolkit - 12. Econometrics Module.ipynb:80-93](). |
| `api_key` | `str` | FinancialModelingPrep API key [examples/Finance Toolkit - 12. Econometrics Module.ipynb:94](). |
| `start_date` | `str` | Analysis start date (YYYY-MM-DD) [examples/Finance Toolkit - 12. Econometrics Module.ipynb:95](). |
| `end_date` | `str` | Analysis end date (YYYY-MM-DD) [examples/Finance Toolkit - 12. Econometrics Module.ipynb:96](). |

### Internal Initialization Flow

```mermaid
flowchart TD
    Init["Toolkit.__init__"] --> Tickers["Validate Tickers List"]
    Tickers --> Dates["Set start_date & end_date"]
    Dates --> Controllers["Initialize Categorical Controllers"]
    
    subgraph "Lazy-Loaded Properties"
        Controllers --> Ratios["ratios_controller"]
        Controllers --> Models["models_controller"]
        Controllers --> Performance["performance_controller"]
        Controllers --> Risk["risk_controller"]
    end
    
    subgraph "External Modules"
        Init --> Economics["Economics Module"]
        Init --> Discovery["Discovery Module"]
    end
```

Sources: [CONTRIBUTING.md:12-50](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:80-97]()

## Verification and First Run

### Verification Script

After installation, verify your setup:

```python
from financetoolkit import Toolkit

# Initialize
toolkit = Toolkit(tickers=["AAPL"], api_key="FREE_OR_PREMIUM_KEY")

# Fetch historical data (uses FMP, falls back to Yahoo Finance)
historical = toolkit.get_historical_data()

# Fetch ratios (requires FMP key)
ratios = toolkit.ratios.collect_profitability_ratios()

print(f"Retrieved {len(historical)} days of data.")
```

### Data Acquisition sequence

```mermaid
sequenceDiagram
    participant User
    participant Toolkit as "Toolkit Controller"
    participant FMP as "FMP API"
    participant YF as "Yahoo Finance"

    User->>Toolkit: get_historical_data()
    Toolkit->>FMP: Request data (with API Key)
    alt FMP Success
        FMP-->>Toolkit: Return historical prices
    else FMP Fail / No Key
        Toolkit->>YF: Fallback to Yahoo Finance
        YF-->>Toolkit: Return historical prices
    end
    Toolkit-->>User: Return pandas DataFrame
```

Sources: [README.md:62-70](), [CONTRIBUTING.md:39-50]()

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: statsmodels` | Missing econometrics extra | Run `pip install financetoolkit[econometrics]` |
| `401 Unauthorized` | Invalid FMP API Key | Check key at [FMP Dashboard](https://site.financialmodelingprep.com/developer/docs/) |
| `429 Too Many Requests` | Free tier limit reached | Wait 24 hours or upgrade FMP plan |
| Empty DataFrames | Ticker not supported by tier | Free tier only supports US exchanges |

Sources: [examples/Finance Toolkit - 12. Econometrics Module.ipynb:31-38](), [pyproject.toml:56-60]()

---

# Page: Data Sources and API Keys

# Data Sources and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document explains the data acquisition infrastructure of the FinanceToolkit, including the various external data sources, API key requirements, subscription tier management, fallback mechanisms, and rate limit management strategies. For information about the overall architecture and module interactions, see [Overview](#1). For details on installation and initial setup procedures, see [Installation and Setup](#1.1).

---

## Data Source Architecture

The FinanceToolkit integrates multiple external data providers to deliver comprehensive financial data. The system implements a hierarchical source prioritization strategy with automatic fallback mechanisms.

### Primary and Fallback Sources

```mermaid
graph TB
    User["User Request"]
    
    subgraph "Source Selection Logic"
        APICheck{"API Key<br/>Provided?"}
        EnforceCheck{"enforce_source<br/>Parameter Set?"}
    end
    
    subgraph "Primary Data Sources"
        FMP["Financial Modeling Prep<br/>- Financial Statements<br/>- Historical Daily Data<br/>- Intraday Data<br/>- Company Profiles"]
        OECD["OECD API<br/>- GDP, CPI, Unemployment<br/>- Interest Rates"]
        Fed["Federal Reserve<br/>- Treasury Rates<br/>- Government Bonds"]
    end
    
    subgraph "Fallback Sources"
        YF["Yahoo Finance<br/>- Historical Data<br/>- Financial Statements<br/>- Company Info"]
        GMDB["Global Macro Database<br/>- Economic Indicators<br/>- Inflation Data"]
    end
    
    subgraph "Infrastructure"
        Cache["Cache Layer<br/>SQLite / Pickle<br/>Reduces API Calls"]
        RateLimit["Rate Limit Handler<br/>250/day Free<br/>Auto-retry Premium"]
    end
    
    User --> APICheck
    APICheck -->|"Yes"| EnforceCheck
    APICheck -->|"No"| YF
    
    EnforceCheck -->|"'FinancialModelingPrep'"| FMP
    EnforceCheck -->|"'YahooFinance'"| YF
    EnforceCheck -->|"None"| FMP
    
    FMP -->|"Error/Limit"| RateLimit
    RateLimit -->|"Free Plan"| YF
    RateLimit -->|"Premium Plan"| FMP
    
    FMP --> Cache
    YF --> Cache
    OECD --> Cache
    Fed --> Cache
    GMDB --> Cache
```

**Sources:** [README.md:18-24](), [financetoolkit/toolkit_controller.py:130-134](), [financetoolkit/historical_model.py:173-205](), [financetoolkit/fundamentals_model.py:132-155]()

---

## Financial Modeling Prep (FMP)

Financial Modeling Prep serves as the primary data source for company-specific financial information. An API key is required to access FMP data, though the system automatically falls back to Yahoo Finance if no key is provided or if errors occur.

### API Key Acquisition

Users obtain API keys from Financial Modeling Prep at: `https://www.jeroenbouma.com/fmp`

The toolkit validates API keys during initialization through `determine_subscription_plan` to establish the tier and validity:

```mermaid
graph LR
    Init["Toolkit.__init__"]
    TestReq["determine_subscription_plan"]
    CheckResp{"get_financial_data<br/>Response Check"}
    
    subgraph "PLAN_RESTRICTION_MESSAGES"
        Premium["'PREMIUM QUERY PARAMETER'"]
        Exclusive["'EXCLUSIVE ENDPOINT'"]
        NoData["'NO DATA'"]
        Bandwidth["'BANDWIDTH LIMIT REACH'"]
        Invalid["'INVALID API KEY'"]
        Limit["'LIMIT REACH'"]
    end
    
    SetFree["Set _fmp_plan = 'Free'"]
    SetPremium["Set _fmp_plan = 'Premium'"]
    
    Init --> TestReq
    TestReq --> CheckResp
    CheckResp -->|"Any Restriction"| Premium
    CheckResp -->|"Any Restriction"| Exclusive
    CheckResp -->|"Any Restriction"| NoData
    CheckResp -->|"Any Restriction"| Bandwidth
    CheckResp -->|"Any Restriction"| Invalid
    CheckResp -->|"Any Restriction"| Limit
    
    Premium --> SetFree
    Exclusive --> SetFree
    NoData --> SetFree
    Bandwidth --> SetFree
    Invalid --> SetFree
    Limit --> SetFree
    
    CheckResp -->|"Success"| SetPremium
```

**Sources:** [financetoolkit/fmp_model.py:146-200](), [financetoolkit/fmp_model.py:136-143](), [financetoolkit/toolkit_controller.py:375-385]()

### Subscription Tiers

The FinanceToolkit automatically detects and adapts to two FMP subscription levels. The detected plan influences `sleep_timer` logic and data availability:

| Feature | Free Plan | Premium Plan |
|---------|-----------|--------------|
| Daily Request Limit | 250 | Higher (varies by tier) |
| Historical Data Range | 5 years | Unlimited |
| Exchange Coverage | US exchanges only | Global exchanges |
| Quarterly Data | ❌ No | ✅ Yes |
| Intraday Data | ❌ No | ✅ Yes |
| Rate Limit Retry | ❌ Immediate fallback | ✅ Auto-retry (5s delay) |

**Sources:** [README.md:31](), [financetoolkit/fmp_model.py:98-108](), [financetoolkit/toolkit_controller.py:130-134]()

### Rate Limit Management

The system implements different rate limiting strategies in `get_financial_data` based on the detected subscription tier:

```mermaid
graph TB
    Request["get_financial_data"]
    Execute["get_request"]
    CheckError{"HTTPError /<br/>Message?"}
    
    LimitReach["'Limit Reach' Error"]
    CheckSub{"User<br/>Subscription"}
    CheckRetries{"limit_retry_counter<br/>< RETRY_LIMIT"}
    
    FreePlan["Free Plan"]
    PremiumPlan["Premium Plan"]
    
    Sleep["time.sleep(5.01)"]
    IncrementRetry["Increment limit_retry_counter"]
    ReturnError["Return DataFrame<br/>columns=['LIMIT REACH']"]
    Retry["Retry Loop"]
    
    Request --> Execute
    Execute --> CheckError
    CheckError -->|"'Limit Reach'"| LimitReach
    LimitReach --> CheckSub
    
    CheckSub --> FreePlan
    CheckSub --> PremiumPlan
    
    FreePlan --> ReturnError
    
    PremiumPlan --> CheckRetries
    CheckRetries -->|"Yes"| Sleep
    CheckRetries -->|"No"| ReturnError
    
    Sleep --> IncrementRetry
    IncrementRetry --> Retry
    Retry --> Execute
```

The `RETRY_LIMIT` is set to 12 attempts [financetoolkit/fmp_model.py:37](). For Premium users, the toolkit waits 5.01 seconds between retries [financetoolkit/fmp_model.py:104]().

**Sources:** [financetoolkit/fmp_model.py:37-135]()

---

## Yahoo Finance Integration

Yahoo Finance serves as the fallback data source. It is utilized when FMP is unavailable, no API key is provided, or the FMP plan restricts the requested data (e.g., historical range or quarterly frequency).

### Fallback Mechanism

The fallback logic is implemented in the `worker` threads within `get_historical_data` and `collect_financial_statements`:

```mermaid
sequenceDiagram
    participant Controller as "toolkit_controller"
    participant Model as "historical_model"
    participant Worker as "worker thread"
    participant FMP as "fmp_model"
    participant YF as "yfinance_model"
    
    Controller->>Model: get_historical_data()
    Model->>Worker: spawn worker(ticker)
    
    Worker->>Worker: attempted_fmp = False
    
    alt api_key exists and enforce_source != 'YahooFinance'
        Worker->>FMP: get_historical_data()
        Worker->>Worker: attempted_fmp = True
        FMP-->>Worker: historical_data
    end
    
    alt historical_data is truncated or empty
        Worker->>YF: get_historical_data(fallback=attempted_fmp)
        YF-->>Worker: historical_data
    end
    
    Worker-->>Model: historical_data_dict[ticker]
```

A key feature is the `_covers_requested_range` check [financetoolkit/historical_model.py:106-171](), which detects if FMP returned a truncated response due to plan limitations, triggering a Yahoo Finance fallback to retrieve the full requested history.

**Sources:** [financetoolkit/historical_model.py:106-171](), [financetoolkit/historical_model.py:173-255](), [financetoolkit/fundamentals_model.py:132-155]()

### Optional Dependency Handling

Yahoo Finance support requires the `yfinance` package. The toolkit checks for its presence using `importlib.util.find_spec` [financetoolkit/historical_model.py:25-26]().

If `yfinance` is missing and a fallback is required, the toolkit logs an error recommending installation [financetoolkit/historical_model.py:258-264]().

**Sources:** [financetoolkit/historical_model.py:25-26](), [financetoolkit/fundamentals_model.py:18-19]()

---

## Source Enforcement

The `enforce_source` parameter allows users to bypass the default fallback logic and lock the toolkit to a specific provider.

```python
from financetoolkit import Toolkit

# Enforce FMP only (will not fallback to YF)
toolkit = Toolkit(
    tickers=["AAPL"], 
    api_key="FMP_KEY", 
    enforce_source="FinancialModelingPrep"
)

# Enforce Yahoo Finance only (will not call FMP)
toolkit_yf = Toolkit(
    tickers=["AAPL"], 
    enforce_source="YahooFinance"
)
```

**Sources:** [financetoolkit/toolkit_controller.py:101](), [financetoolkit/toolkit_controller.py:363-372]()

---

## Economic and Fixed Income Data Sources

Macroeconomic and Fixed Income modules use specialized sources independent of FMP/Yahoo Finance.

### Economics Module (OECD & GMDB)
- **OECD API**: Primary source for GDP, CPI, and Unemployment via `oecd_model`.
- **Global Macro Database (GMDB)**: A bundled dataset used for inflation-adjusted GDP and long-term historical data.
- **FRED**: US-specific indicators via the Federal Reserve API.

**Sources:** [financetoolkit/economics/economics_controller.py:22](), [financetoolkit/toolkit_controller.py:114-115]()

### Fixed Income Module
- **ICE BofA**: Corporate bond yields and spreads.
- **Federal Reserve / ECB**: Government bond rates and central bank policies.
- **Euribor**: Interbank rates.

**Sources:** [financetoolkit/fixedincome/fixedincome_controller.py:23]()

---

## Caching and Normalization

The toolkit uses an incremental caching system to reduce API consumption.

### SQLite Caching
The `Cache` controller [financetoolkit/cache/cache_controller.py]() manages data persistence. The cache tracks data per ticker and date range. Widening a date range only retrieves the missing segments [financetoolkit/toolkit_controller.py:126-128]().

### Data Normalization
Because FMP and Yahoo Finance use different naming conventions (e.g., `totalAssets` vs `Total Assets`), the `normalization_model` maps raw provider keys to a standardized internal format using CSV mapping files [financetoolkit/normalization_model.py:53-73]().

**Sources:** [financetoolkit/normalization_model.py:19-52](), [financetoolkit/toolkit_controller.py:126-128]()

---

# Page: Core Architecture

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

# Page: Toolkit Controller

# Toolkit Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



The Toolkit Controller is the central component of the FinanceToolkit that orchestrates all data acquisition, processing, and analysis functionalities. It serves as the primary entry point for users, coordinating access to financial data and analysis modules while providing configuration management and data caching capabilities.

This page describes the architecture and functionality of the `Toolkit` class, which acts as the controller for the entire system.

## Overview and Purpose

The Toolkit Controller manages the core workflow of the FinanceToolkit by:

1. Facilitating data retrieval from external financial APIs (FMP and Yahoo Finance).
2. Coordinating data processing, normalization, and currency conversion.
3. Providing lazy-loaded access to specialized financial analysis modules.
4. Managing configuration, SQLite-based caching, and data lifecycle.

### Code-to-System Mapping
The following diagram maps natural language concepts to the specific code entities in the `Toolkit` controller.

```mermaid
flowchart TD
    User["User Application"] --> |"Creates Instance"| TC["Toolkit Class"]
    TC --> |"Internal Logic"| DA["Data Acquisition Pipeline"]
    TC --> |"Lazy Properties"| AM["Analysis Modules"]
    
    subgraph "financetoolkit/toolkit_controller.py"
        TC
        AM
    end

    subgraph "Models & Modules"
        DA --> HS["historical_model.py"]
        DA --> FS["fundamentals_model.py"]
        DA --> FMP["fmp_model.py"]
        
        AM --> RT["ratios/ratios_controller.py"]
        AM --> MD["models/models_controller.py"]
        AM --> PF["performance/performance_controller.py"]
        AM --> RS["risk/risk_controller.py"]
        AM --> TC_MOD["technicals/technicals_controller.py"]
    end
```
Sources: [financetoolkit/toolkit_controller.py:80-90](), [financetoolkit/toolkit_controller.py:712-815]()

## Initialization and Configuration

The Toolkit Controller is instantiated through the `Toolkit` class. The `__init__` method defines the scope of data collection, including tickers, date ranges, and frequency (annual vs. quarterly).

### Core Configuration Parameters

| Parameter | Description | Source File Reference |
| --- | --- | --- |
| `tickers` | List or string of company tickers (e.g., `['AAPL', 'TSLA']`). | [financetoolkit/toolkit_controller.py:93]() |
| `api_key` | FinancialModelingPrep API key. Defaults to `FINANCIAL_MODELING_PREP_API_KEY` env var. | [financetoolkit/toolkit_controller.py:94]() |
| `start_date` | Start date (YYYY-MM-DD). Defaults to 5 years back. | [financetoolkit/toolkit_controller.py:95]() |
| `quarterly` | Boolean flag to toggle between annual and quarterly data. | [financetoolkit/toolkit_controller.py:97]() |
| `use_cached_data` | Enables the SQLite caching system (can be `True` or a path string). | [financetoolkit/toolkit_controller.py:98]() |
| `enforce_source` | Forces use of a specific provider (e.g., `"FinancialModelingPrep"`). | [financetoolkit/toolkit_controller.py:101]() |
| `rounding` | Number of decimal places for calculations (default 4). | [financetoolkit/toolkit_controller.py:110]() |

Sources: [financetoolkit/toolkit_controller.py:91-116]()

### The Controller-Model Pattern
The `Toolkit` class acts as a **Controller** in an MVC-like pattern. It does not contain calculation logic itself; instead, it delegates to **Models** (e.g., `fundamentals_model.py`) and orchestrates the flow.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Toolkit Controller
    participant M as Fundamentals Model
    participant P as Data Provider (FMP/YF)

    U->>C: toolkit.get_balance_sheet_statement()
    C->>M: collect_financial_statements(tickers, statement="balance")
    M->>P: API Request
    P-->>M: Raw JSON/CSV
    M->>M: Normalization & Date Conversion
    M-->>C: Formatted DataFrame
    C-->>U: Final MultiIndex DataFrame
```
Sources: [financetoolkit/toolkit_controller.py:2350-2400](), [financetoolkit/fundamentals_model.py:27-88]()

## Data Acquisition & Normalization

The controller provides methods to retrieve standardized financial data.

### Financial Statements
The methods `get_balance_sheet_statement`, `get_income_statement`, and `get_cash_flow_statement` serve as wrappers around `collect_financial_statements`.
- **Normalization**: Data from FMP and Yahoo Finance is mapped to a standard set of line items using CSV mapping files.
- **Date Handling**: Fiscal years are aligned to calendar periods using the "majority rule" (e.g., a fiscal year ending in Jan 2024 is labeled as 2023).

Sources: [financetoolkit/normalization_model.py:19-52](), [financetoolkit/helpers.py:18-61]()

### Historical Data
The `get_historical_data` method manages price retrieval. It implements a fallback mechanism: if FMP returns truncated data (due to plan limits), it automatically attempts to fill gaps using Yahoo Finance.
- **Enrichment**: The `enrich_historical_data` function automatically calculates `Return` and `Cumulative Return` columns.

Sources: [financetoolkit/historical_model.py:173-183](), [financetoolkit/helpers.py:102-136]()

## Module Properties (Lazy Loading)

To optimize performance, specialized analysis controllers are only initialized when accessed via properties. This is the **Lazy Loading** pattern.

```python
@property
def ratios(self) -> Ratios:
    """Access the Ratios module."""
    # Logic to ensure financial statements are loaded first
    # ...
    return Ratios(
        tickers=self._tickers,
        historical=self._historical_data,
        balance=self._balance_sheet_statement,
        income=self._income_statement,
        cash=self._cash_flow_statement,
        # ... configuration
    )
```

| Property | Controller Class | Description |
| --- | --- | --- |
| `.ratios` | `Ratios` | 50+ ratios (Profitability, Liquidity, etc.) |
| `.models` | `Models` | DuPont, DCF, Altman Z-Score, etc. |
| `.performance` | `Performance` | Alpha, Beta, Sharpe, CAPM. |
| `.risk` | `Risk` | VaR, GARCH, Drawdown metrics. |
| `.technicals` | `Technicals` | RSI, MACD, Bollinger Bands. |
| `.options` | `Options` | Black-Scholes, Greeks, Implied Volatility. |

Sources: [financetoolkit/toolkit_controller.py:712-815](), [financetoolkit/toolkit_controller.py:816-934](), [financetoolkit/toolkit_controller.py:935-1035]()

## Advanced Processing

### Currency Conversion
The controller uses `currencies_model.py` to handle mismatches between a company's reporting currency (e.g., EUR) and its trading currency (e.g., USD).
- It identifies the `financialCurrency` from the data provider.
- It fetches historical exchange rates (e.g., `EURUSD=X`).
- It applies the conversion to financial statements to ensure they match the price data.

Sources: [financetoolkit/currencies_model.py:147-175](), [financetoolkit/toolkit_controller.py:2472-2550]()

### Error Handling
A central `handle_errors` decorator in `error_model.py` wraps metric calculations.
- **Missing Data**: Logs a `KeyError` but returns an empty Series instead of crashing the analysis.
- **Strict Mode**: Users can set the `FINANCETOOLKIT_STRICT_ERRORS` environment variable to `1` to force exceptions to raise, useful for CI/CD pipelines.

Sources: [financetoolkit/utilities/error_model.py:64-99]()

### Caching Strategy
The `Toolkit` leverages an incremental cache. 
- **SQLite Backend**: Data is stored in a local SQLite database.
- **Smart Fetching**: If a user requests 10 years of data but 5 years are already cached, the controller only fetches the missing 5 years.
- **Policy Management**: The `policy_model` defines how long different types of data (e.g., news vs. balance sheets) stay valid.

Sources: [financetoolkit/toolkit_controller.py:118-128](), [financetoolkit/historical_model.py:106-149]()

---

# Page: Data Acquisition Pipeline

# Data Acquisition Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/test_historical_model.py](tests/test_historical_model.py)

</details>



The Data Acquisition Pipeline is a core component of the FinanceToolkit responsible for retrieving, processing, and normalizing financial data from external sources. This system serves as the foundation for all data-driven analysis performed by the toolkit, ensuring consistent and reliable financial information is available for calculation of ratios, models, and other financial metrics.

For information about how the broader toolkit is structured, see [Core Architecture](#2) and for an understanding of how to configure API keys to access data sources, see [Data Sources and API Keys](#1.2).

## Pipeline Overview

The data acquisition pipeline in FinanceToolkit handles two primary categories of financial data:

1.  **Historical Market Data**: Stock prices, trading volume, and related market metrics.
2.  **Fundamental Financial Data**: Income statements, balance sheets, cash flow statements, and other company fundamentals.

```mermaid
flowchart TD
    subgraph "Data Acquisition Pipeline"
        direction TB
        API["External API Interfaces"]
        Cache["Caching System"]
        Fetcher["Data Fetching Layer"]
        Error["Error Handling & Retries"]
        Transform["Data Transformation"]
        Currency["Currency Conversion"]
        
        Fetcher --> API
        Fetcher --> Cache
        API --> Error
        Error --> Transform
        Transform --> Currency
    end
    
    subgraph "External Data Sources"
        FMP["fmp_model.py (FMP API)"]
        YF["yfinance_model.py (Yahoo Finance)"]
    end
    
    subgraph "Toolkit Modules"
        Ratios["ratios_controller.py"]
        Models["models_controller.py"]
        Options["options_controller.py"]
        Performance["performance_controller.py"]
        Risk["risk_controller.py"]
        Technicals["technicals_controller.py"]
    end
    
    API --> FMP
    API --> YF
    
    Currency --> Ratios
    Currency --> Models
    Currency --> Options
    Currency --> Performance
    Currency --> Risk
    Currency --> Technicals
```

Sources: [financetoolkit/toolkit_controller.py:16-52](), [financetoolkit/historical_model.py:13-15](), [financetoolkit/fundamentals_model.py:11-13]()

## Data Sources and Prioritization

The FinanceToolkit implements a prioritized source selection strategy to ensure data depth and reliability. By default, it attempts to acquire data from **Financial Modeling Prep (FMP)** if an API key is provided. If no key is set, or if the current subscription plan restricts the data, the toolkit automatically falls back to **Yahoo Finance**.

### Source Selection Logic
- **FMP First**: Attempted if `api_key` is present in `Toolkit` initialization [financetoolkit/toolkit_controller.py:94-134]().
- **Automatic Fallback**: If FMP returns specific restriction messages (e.g., "Premium Endpoint", "Limit Reach"), the system switches to Yahoo Finance unless `enforce_source` is set to "FinancialModelingPrep" [financetoolkit/historical_model.py:236-258](), [financetoolkit/fundamentals_model.py:152-175]().
- **Subscription Probing**: The `determine_subscription_plan` function probes the API key to identify "Free" vs "Premium" status, which influences rate-limiting behavior [financetoolkit/fmp_model.py:146-200]().

```mermaid
flowchart TD
    Start["Toolkit.collect_financial_statements"] --> HasKey{"API Key\nAvailable?"}
    
    HasKey -->|"Yes"| FMPWorker["fmp_model.get_financial_statement"]
    HasKey -->|"No"| YFWorker["yfinance_model.get_financial_statement"]
    
    FMPWorker --> FMPSuccess{"Data\nRetrieved?"}
    FMPSuccess -->|"Yes"| ReturnData["Return Data"]
    FMPSuccess -->|"No / Restricted"| FallbackCheck{"enforce_source\n== 'FMP'?"}
    
    FallbackCheck -->|"No"| YFWorker
    FallbackCheck -->|"Yes"| ReturnEmpty["Return Empty"]
    
    YFWorker --> YFSuccess{"Data Found?"}
    YFSuccess -->|"Yes"| ReturnData
    YFSuccess -->|"No"| ReturnEmpty
```

Sources: [financetoolkit/toolkit_controller.py:130-134](), [financetoolkit/fundamentals_model.py:132-175](), [financetoolkit/fmp_model.py:146-200]()

## Historical Data Acquisition

Historical market data acquisition is orchestrated by `historical_model.get_historical_data` [financetoolkit/historical_model.py:173]().

### Key Features
- **Multi-threaded Fetching**: Tickers are processed in parallel using `threading.Thread` to minimize total wait time [financetoolkit/historical_model.py:214-226]().
- **Coverage Validation**: The internal `_covers_requested_range` function detects if FMP returned a truncated response (common in lower-tier plans) by checking the `MIN_COVERAGE_RATIO` and `MAX_START_SHORTFALL_DAYS` [financetoolkit/historical_model.py:106-171]().
- **Yahoo Enrichment**: If FMP data is truncated, the system fetches from Yahoo Finance and uses `_reaches_further_back` to decide if the Yahoo data provides a better historical window [financetoolkit/historical_model.py:76-104]().
- **Data Enrichment**: The `helpers.enrich_historical_data` function calculates "Return" and "Cumulative Return" columns immediately after retrieval [financetoolkit/helpers.py:102-155]().

Sources: [financetoolkit/historical_model.py:76-226](), [financetoolkit/helpers.py:102-155]()

## Fundamental Data Acquisition

Fundamental data (Balance Sheet, Income Statement, Cash Flow) is retrieved via `fundamentals_model.collect_financial_statements` [financetoolkit/fundamentals_model.py:27]().

### Process Flow
1.  **Cache Lookup**: Before hitting APIs, the system checks the `Cache` for existing statements for the specific ticker and source [financetoolkit/fundamentals_model.py:102-130]().
2.  **Threaded Workers**: A `worker` function handles the API logic per ticker [financetoolkit/fundamentals_model.py:132-175]().
3.  **Fiscal Year Alignment**: Data from providers often uses fiscal year ends. `helpers.convert_period_end_dates_to_calendar_periods` relabels these to calendar periods using a "majority rule" (e.g., a fiscal year ending in Jan-May is mapped to the previous calendar year) [financetoolkit/helpers.py:18-99]().
4.  **Normalization**: Raw DataFrames are passed to `normalization_model.convert_financial_statements` to map vendor-specific keys to standardized internal labels [financetoolkit/normalization_model.py:190-210]().

Sources: [financetoolkit/fundamentals_model.py:27-175](), [financetoolkit/helpers.py:18-99](), [financetoolkit/normalization_model.py:190-210]()

## Normalization and Currency Handling

Standardization is critical for the 150+ metrics to work across different data providers.

### Normalization Files
The pipeline loads CSV files (e.g., `balance.csv`, `income_yf.csv`) to map provider keys to a generic format [financetoolkit/normalization_model.py:53-73](). This ensures that `Total Assets` is always identified correctly whether it comes from FMP or Yahoo Finance.

### Currency Conversion
The `currencies_model` handles discrepancies between the currency of financial statements and the currency of price data.
- **Detection**: `determine_currencies` identifies mismatches [financetoolkit/currencies_model.py:109-144]().
- **Conversion**: `convert_currencies` retrieves historical FX rates (e.g., "EURUSD=X") and scales financial statement values to match price history [financetoolkit/currencies_model.py:147-175]().
- **Minor Units**: Handles fractional currencies like GBp (pence) vs GBP (pounds) using `MINOR_CURRENCY_UNITS` mappings [financetoolkit/currencies_model.py:16-20]().

Sources: [financetoolkit/normalization_model.py:53-73](), [financetoolkit/currencies_model.py:16-175]()

## Error Handling and Rate Limiting

The pipeline is designed to handle the volatile nature of external APIs.

| Error Type | Strategy | Implementation |
| :--- | :--- | :--- |
| **Rate Limit (FMP)** | If Premium, sleep 5s and retry (up to 12 times). If Free, return "LIMIT REACH". | [financetoolkit/fmp_model.py:98-108]() |
| **Invalid API Key** | Immediately stop and return "INVALID API KEY". | [financetoolkit/fmp_model.py:112-113]() |
| **Connection Error** | Retry up to 12 times with 5s sleep. | [financetoolkit/fmp_model.py:123-134]() |
| **Yahoo Rate Limit** | Return specific fallback error codes to trigger source switching. | [financetoolkit/yfinance_model.py:91-97]() |

Sources: [financetoolkit/fmp_model.py:37-134](), [financetoolkit/yfinance_model.py:91-97]()

---

# Page: Normalization and Caching

# Normalization and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/cache/__init__.py](financetoolkit/cache/__init__.py)
- [financetoolkit/cache/cache_controller.py](financetoolkit/cache/cache_controller.py)
- [financetoolkit/cache/coverage_model.py](financetoolkit/cache/coverage_model.py)
- [financetoolkit/cache/frame_model.py](financetoolkit/cache/frame_model.py)
- [financetoolkit/cache/policy_model.py](financetoolkit/cache/policy_model.py)
- [financetoolkit/cache/request_model.py](financetoolkit/cache/request_model.py)
- [financetoolkit/cache/serialization_model.py](financetoolkit/cache/serialization_model.py)
- [financetoolkit/cache/sqlite_model.py](financetoolkit/cache/sqlite_model.py)
- [financetoolkit/cache/ticker_model.py](financetoolkit/cache/ticker_model.py)
- [financetoolkit/mcp_server/inspection_controller.py](financetoolkit/mcp_server/inspection_controller.py)
- [financetoolkit/normalization/balance.csv](financetoolkit/normalization/balance.csv)
- [financetoolkit/normalization/balance_yf.csv](financetoolkit/normalization/balance_yf.csv)
- [financetoolkit/normalization/cash.csv](financetoolkit/normalization/cash.csv)
- [financetoolkit/normalization/cash_yf.csv](financetoolkit/normalization/cash_yf.csv)
- [financetoolkit/normalization/income.csv](financetoolkit/normalization/income.csv)
- [financetoolkit/normalization/income_yf.csv](financetoolkit/normalization/income_yf.csv)
- [financetoolkit/normalization/statistics_yf.csv](financetoolkit/normalization/statistics_yf.csv)
- [tests/cache/test_cache_controller.py](tests/cache/test_cache_controller.py)
- [tests/cache/test_cache_removal.py](tests/cache/test_cache_removal.py)
- [tests/cache/test_historical_caching.py](tests/cache/test_historical_caching.py)
- [tests/cache/test_other_sources_caching.py](tests/cache/test_other_sources_caching.py)
- [tests/test_normalization_model.py](tests/test_normalization_model.py)

</details>



This document describes the data normalization and caching infrastructure in the FinanceToolkit. Normalization standardizes financial data from different sources (Financial Modeling Prep, Yahoo Finance, and Macro sources) into a consistent format, while the caching system employs a high-performance SQLite backend to store retrieved data, manage incremental updates, and handle data freshness policies.

For information about data acquisition from external sources, see [Data Acquisition Pipeline](2.2). For error handling during data retrieval, see [Error Handling and Rate Limiting](2.4).

---

## Overview

The FinanceToolkit retrieves financial data from multiple sources that use different naming conventions, date formats, and data structures. The normalization system standardizes this data into a unified format, while the caching system persists data to a shared SQLite database to avoid redundant API calls and manage incremental data fetching.

### System Data Flow

```mermaid
graph TB
    subgraph "Data Sources"
        FMP["FMP API<br/>Raw JSON"]
        YF["Yahoo Finance<br/>Raw DataFrames"]
        Macro["Macro Sources<br/>OECD/FRED/ECB"]
    end
    
    subgraph "Normalization Layer"
        FMPFormat["balance.csv<br/>income.csv<br/>cash.csv"]
        YFFormat["balance_yf.csv<br/>income_yf.csv<br/>cash_yf.csv"]
        ConvertFunc["convert_financial_statements()"]
        DateFunc["convert_date_label()"]
    end
    
    subgraph "Standardized Data"
        StdDF["Standardized DataFrame<br/>PeriodIndex columns"]
    end
    
    subgraph "SQLite Caching System"
        direction TB
        SQLite["SQLiteBackend<br/>financetoolkit_cache.db"]
        Policy["CachePolicy<br/>TTL & Revision Window"]
        Serial["Serialization<br/>zlib + pickle"]
    end
    
    FMP --> ConvertFunc
    YF --> ConvertFunc
    FMPFormat --> ConvertFunc
    YFFormat --> ConvertFunc
    
    ConvertFunc --> DateFunc
    DateFunc --> StdDF
    
    StdDF <--> Serial
    Serial <--> SQLite
    Policy -.freshness.-> SQLite
```

**Sources:** [financetoolkit/normalization_model.py:1-363](), [financetoolkit/cache/cache_controller.py:206-250](), [financetoolkit/cache/sqlite_model.py:77-86]()

---

## Data Normalization Process

### Normalization File Structure

The normalization system uses CSV files that map source-specific field names to standardized names. These files are stored in the `financetoolkit/normalization/` directory:

| File | Purpose |
|------|---------|
| `balance.csv` | Maps FMP balance sheet items to standard names [financetoolkit/normalization/balance.csv:1-54]() |
| `balance_yf.csv` | Maps Yahoo Finance balance sheet items to standard names [financetoolkit/normalization/balance_yf.csv:1-80]() |
| `income.csv` | Maps FMP income statement items to standard names [financetoolkit/normalization/income.csv:1-32]() |
| `income_yf.csv` | Maps Yahoo Finance income statement items to standard names [financetoolkit/normalization/income_yf.csv:1-42]() |
| `cash.csv` | Maps FMP cash flow statement items to standard names [financetoolkit/normalization/cash.csv:1-40]() |
| `cash_yf.csv` | Maps Yahoo Finance cash flow statement items to standard names [financetoolkit/normalization/cash_yf.csv:1-53]() |

### Key Normalization Functions

#### `convert_financial_statements()`
Transforms raw financial statement DataFrames by applying naming conventions from normalization format files. It can optionally fill missing items with `NaN` to avoid fabricating zero values [tests/test_normalization_model.py:42-61]().

**Sources:** [financetoolkit/normalization_model.py:229-283]()

#### `convert_date_label()`
Standardizes date columns to Pandas `PeriodIndex` format. It handles non-calendar fiscal years by subtracting one day before conversion to ensure the period assignment (e.g., Q2 vs Q3) is correct [financetoolkit/normalization_model.py:285-339]().

**Sources:** [financetoolkit/normalization_model.py:285-339]()

---

## SQLite Caching System

Unlike simple file-based caches, FinanceToolkit uses a thread-safe `SQLiteBackend` [financetoolkit/cache/sqlite_model.py:77-86]() with Write-Ahead Logging (WAL) [financetoolkit/cache/sqlite_model.py:146-147](). This allows the library and the MCP server to share the same cache database safely.

### Cache Implementation Map

```mermaid
classDiagram
    class Cache {
        +get_plan(source, dataset, entities, interval)
        +store(source, dataset, data, interval)
        +enabled: bool
    }
    class SQLiteBackend {
        +initialize_database()
        +get_series(key, entity)
        +update_coverage(key, entity, interval)
    }
    class CachePolicy {
        +ttl_seconds: int
        +revision_days: int
    }
    class Serialization {
        +encode_dataframe(df)
        +decode_dataframe(bytes)
    }

    Cache --> SQLiteBackend : uses
    Cache --> CachePolicy : consults
    Cache --> Serialization : encodes/decodes
```

**Sources:** [financetoolkit/cache/cache_controller.py:206-250](), [financetoolkit/cache/sqlite_model.py:77-109](), [financetoolkit/cache/policy_model.py:21-49](), [financetoolkit/cache/serialization_model.py:17-51]()

### Incremental Fetch Logic (`CachePlan`)

When data is requested, the `Cache` does not just check for existence; it computes a `CachePlan` [financetoolkit/cache/cache_controller.py:144-160]().

1. **Gaps Identification**: The system identifies which date ranges (intervals) for which entities are missing or stale [financetoolkit/cache/cache_controller.py:153-156]().
2. **Hull Fetching**: To minimize API calls, it computes the "hull" (the single interval covering all gaps) via `get_fetch_span()` [financetoolkit/cache/cache_controller.py:182-204]().
3. **Merging**: New data is merged with existing cached data, overwriting the "volatile tail" while preserving immutable historical observations.

**Sources:** [financetoolkit/cache/cache_controller.py:144-204]()

### Freshness Policies

Data freshness is governed by `CachePolicy` objects [financetoolkit/cache/policy_model.py:21-49]().

*   **TTL (Time-To-Live)**: Determines if a range is refreshed at all [financetoolkit/cache/policy_model.py:47]().
*   **Revision Window**: Determines how many days back from the end of the request are re-requested to account for restatements or revisions (e.g., 7 days for historical prices, 365 days for FRED macro data) [financetoolkit/cache/policy_model.py:48-49]().

| Source/Dataset | TTL | Revision Days |
| :--- | :--- | :--- |
| `FMP.historical` | 1 Day | 7 Days |
| `FMP.intraday` | 15 Minutes | 2 Days |
| `FRED.series` | 1 Day | 365 Days |
| `OECD.query` | 1 Day | 1095 Days |

**Sources:** [financetoolkit/cache/policy_model.py:54-108]()

### Serialization and Storage

DataFrames are serialized using `pickle` (highest protocol) and compressed with `zlib` (level 6) [financetoolkit/cache/serialization_model.py:13-37](). This ensures that complex Pandas structures like `MultiIndex` and `PeriodIndex` round-trip exactly, which formats like Parquet or CSV might struggle with.

The SQLite schema consists of three main tables [financetoolkit/cache/sqlite_model.py:24-71]():
*   `series`: Stores the compressed BLOBs of time-series data.
*   `coverage`: Tracks which date ranges have been successfully fetched for each key/entity.
*   `blobs`: Stores non-time-series objects (e.g., company profiles).

**Sources:** [financetoolkit/cache/serialization_model.py:13-51](), [financetoolkit/cache/sqlite_model.py:24-71]()

---

## Date Conversion Handling

The system uses `normalize_date` to ensure all inputs are converted to standard `datetime.date` objects before cache key generation or coverage checking.

### Date Normalization Logic
```mermaid
graph LR
    Input["Input (str, datetime, or date)"] --> TypeCheck{Type?}
    TypeCheck -- "str" --> Parse["pd.to_datetime().date()"]
    TypeCheck -- "datetime" --> Extract[".date()"]
    TypeCheck -- "date" --> Valid["Return as is"]
    Parse --> Valid
    Extract --> Valid
```

**Sources:** [financetoolkit/cache/coverage_model.py:100-120]()

---

# Page: Error Handling and Rate Limiting

# Error Handling and Rate Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



## Purpose and Scope

This document describes the error handling and rate limiting mechanisms in the `FinanceToolkit`. These systems ensure robust data retrieval from external APIs (Financial Modeling Prep and Yahoo Finance), gracefully manage API rate limits across different subscription tiers, and provide informative error messages to users when issues occur.

For information about data acquisition from multiple sources, see [Data Acquisition Pipeline](2.2). For details on how data is cached to minimize API calls, see [Normalization and Caching](2.3).

---

## Error Handling Architecture

The `FinanceToolkit` implements a multi-layered error handling strategy that separates error detection, classification, and user notification.

### Error Handler Decorator

The `handle_errors` decorator in `financetoolkit/utilities/error_model.py` wraps calculation functions to catch and handle common exceptions. It distinguishes between data-related gaps (which return an empty `pd.Series`) and code defects (which are re-raised).

| Error Class | Behavior | Context |
| :--- | :--- | :--- |
| `AttributeError`, `TypeError` | **Always Raised** | Indicates a code defect rather than missing data [financetoolkit/utilities/error_model.py:20-22, 104-113](). |
| `KeyError` | Logged & Empty Series | A line item is missing from the statements [financetoolkit/utilities/error_model.py:114-124](). |
| `IndexError`, `ZeroDivisionError` | Logged & Empty Series | Data is missing or computation is mathematically impossible [financetoolkit/utilities/error_model.py:125-146](). |
| `ValueError` | Logged & Empty Series | Data present but cannot be computed; includes traceback [financetoolkit/utilities/error_model.py:147-158](). |

The behavior can be overridden by setting the `FINANCETOOLKIT_STRICT_ERRORS` environment variable to `1`, which forces all exceptions to be raised [financetoolkit/utilities/error_model.py:17-37]().

```mermaid
graph TD
    Function["func(*args, **kwargs)"] --> Decorator["handle_errors(func)"]
    Decorator --> TryBlock["try: ..."]
    TryBlock -->|Success| Return["Return Result"]
    TryBlock -->|KeyError| LogKey["Log: Item Missing"]
    TryBlock -->|ValueError| LogValue["Log: Calculation Error"]
    TryBlock -->|ALWAYS_RAISED_ERRORS| RaiseErr["Raise Exception"]
    TryBlock -->|ZeroDivisionError| LogZero["Log: Div by Zero"]
    
    LogKey --> StrictCheck{"use_strict_errors()?"}
    LogValue --> StrictCheck
    LogZero --> StrictCheck
    
    StrictCheck -->|Yes| RaiseStrict["Raise Exception"]
    StrictCheck -->|No| EmptySeries["Return pd.Series(dtype='object')"]

    subgraph "financetoolkit/utilities/error_model.py"
    Decorator
    TryBlock
    StrictCheck
    end
```
**Sources:** [financetoolkit/utilities/error_model.py:64-166]()

### Error Message Classification

The `check_for_error_messages` function scans DataFrames returned from API calls for specific error identifiers stored in column names. This is used primarily in `collect_financial_statements` and `get_historical_data` to filter out tickers that failed due to plan restrictions [financetoolkit/utilities/error_model.py:169-303]().

| Error Type | Column Name Identifier | Plan Impact |
| :--- | :--- | :--- |
| Premium Query Parameter | `PREMIUM QUERY PARAMETER` | Requires FMP Premium [financetoolkit/fmp_model.py:88-89]() |
| Exclusive/Special Endpoint | `EXCLUSIVE ENDPOINT`, `SPECIAL ENDPOINT` | Requires FMP Premium [financetoolkit/fmp_model.py:90-95]() |
| Bandwidth/Rate Limit | `BANDWIDTH LIMIT REACH`, `LIMIT REACH` | API quota exceeded [financetoolkit/fmp_model.py:96-108]() |
| Invalid API Key | `INVALID API KEY` | Authentication failed [financetoolkit/fmp_model.py:112-113]() |
| Yahoo Finance Limit | `YFINANCE RATE LIMIT REACHED` | YFinance rate limiting [financetoolkit/yfinance_model.py:91-97]() |

**Sources:** [financetoolkit/utilities/error_model.py:169-303](), [financetoolkit/fmp_model.py:80-121]()

---

## Rate Limit Management

### Financial Modeling Prep (FMP) Retries

The `get_financial_data` function in `fmp_model.py` manages the 250/day free tier and premium limits. If a `LIMIT REACH` error occurs and the user has a `Premium` subscription with `sleep_timer` enabled, the system waits 5.01 seconds and retries up to 12 times [financetoolkit/fmp_model.py:98-106]().

```mermaid
graph TD
    Start["get_financial_data(url)"] --> Req["get_request(url)"]
    Req -->|Success| Parse["pd.read_json"]
    Req -->|HTTPError| CheckMsg{"Error Message?"}
    
    CheckMsg -->|"Limit Reach"| CheckPlan{"Premium & sleep_timer?"}
    CheckPlan -->|Yes| RetryWait["time.sleep(5.01)"]
    RetryWait --> RetryCount{"Retries < 12?"}
    RetryCount -->|Yes| Req
    RetryCount -->|No| RetLimit["Return 'LIMIT REACH'"]
    
    CheckPlan -->|No| RetLimit
    
    Req -->|ConnectionError| ConnRetry["time.sleep(5)"]
    ConnRetry --> ConnCount{"Retries < 12?"}
    ConnCount -->|Yes| Req
    ConnCount -->|No| RetNoErr["Return 'NO ERRORS'"]

    subgraph "financetoolkit/fmp_model.py"
    Req
    CheckPlan
    ConnRetry
    end
```
**Sources:** [financetoolkit/fmp_model.py:40-135]()

### Subscription Plan Detection

During `Toolkit` initialization, the library probes the API key to determine the subscription tier. This plan governs the `sleep_timer` behavior and source prioritization [financetoolkit/fmp_model.py:146-200]().

- **Probe Mechanism**: Calls FMP's `income-statement` for `AAPL` with a limit of 10 [financetoolkit/fmp_model.py:177-181]().
- **Caching**: The result is cached in the `active_cache` using a SHA256 digest of the API key to avoid redundant probes [financetoolkit/fmp_model.py:164-176, 193-199]().

**Sources:** [financetoolkit/toolkit_controller.py:382-416](), [financetoolkit/fmp_model.py:146-200]()

---

## Fallback Mechanisms

### Multi-Source Strategy

The `Toolkit` follows a prioritized data acquisition flow. If FMP fails or returns truncated data, the system falls back to Yahoo Finance unless `enforce_source` is set to `FinancialModelingPrep`.

1. **FMP Attempt**: Data is requested from FMP if an `api_key` is present [financetoolkit/fundamentals_model.py:140-150]().
2. **Truncation Check**: For historical data, `_covers_requested_range` checks if the FMP response spans at least 50% of the requested period or starts within 30 days of the requested start [financetoolkit/historical_model.py:106-171]().
3. **Yahoo Finance Fallback**: If FMP returns an error identifier (e.g., `LIMIT REACH`) or is truncated, the system calls `yfinance_model.get_financial_statement` or `get_historical_data` [financetoolkit/fundamentals_model.py:152-177](), [financetoolkit/historical_model.py:168-194]().

**Sources:** [financetoolkit/fundamentals_model.py:132-198](), [financetoolkit/historical_model.py:119-194]()

---

## Threading and Throttling

To prevent immediate rate limiting when requesting data for many tickers, the `Toolkit` implements a 0.1-second delay between spawning worker threads in `collect_financial_statements` and `get_historical_data`.

```python
for ticker in tickers:
    thread = threading.Thread(
        target=worker,
        args=(ticker, financial_statement_dict, enforce_source),
    )
    thread.start()
    threads.append(thread)
    time.sleep(0.1) # Throttling delay
```
**Sources:** [financetoolkit/fundamentals_model.py:158-166](), [financetoolkit/historical_model.py:214-222]()

---

## Fallback Error Messages

When `check_for_error_messages` identifies failed tickers, it logs specific warnings based on the `user_subscription`.

| Identifier | Logged Message |
| :--- | :--- |
| `INVALID API KEY` | "You have entered an invalid API key... Obtain a key here: https://www.jeroenbouma.com/fmp" [financetoolkit/utilities/error_model.py:252-258]() |
| `US STOCKS ONLY` | "The Free plan from Financial Modeling Prep is limited to US stocks only..." [financetoolkit/utilities/error_model.py:244-250]() |
| `LIMIT REACH` | "The limit from Financial Modeling Prep has been reached... Consider upgrading." [financetoolkit/utilities/error_model.py:236-242]() |
| `NO DATA` | If Free: suggests it might be an API limit. If Premium: suggests verifying the ticker [financetoolkit/utilities/error_model.py:260-277](). |

**Sources:** [financetoolkit/utilities/error_model.py:169-303]()

---

# Page: Financial Ratios Module

# Financial Ratios Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/efficiency_model.py](financetoolkit/ratios/efficiency_model.py)
- [financetoolkit/ratios/helpers.py](financetoolkit/ratios/helpers.py)
- [financetoolkit/ratios/liquidity_model.py](financetoolkit/ratios/liquidity_model.py)
- [financetoolkit/ratios/profitability_model.py](financetoolkit/ratios/profitability_model.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/ratios/solvency_model.py](financetoolkit/ratios/solvency_model.py)
- [financetoolkit/ratios/valuation_model.py](financetoolkit/ratios/valuation_model.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)

</details>



The Financial Ratios Module is a core component of the FinanceToolkit that provides comprehensive ratio analysis functionality. It contains over 50 financial ratios across five categories: profitability, efficiency, liquidity, solvency, and valuation. This module allows analysts, investors, and researchers to perform detailed company assessments based on their financial statements.

For information about technical indicator calculations, see the [Technical Analysis Module](#8) instead.

## Overview and Architecture

The Financial Ratios Module calculates standardized financial metrics by analyzing data from income statements, balance sheets, and cash flow statements. These ratios help assess a company's operational efficiency, profitability, financial health, and market valuation.

### Module Position in FinanceToolkit

```mermaid
flowchart TD
    subgraph "FinanceToolkit Architecture"
        User["User"] --> Toolkit["Toolkit Controller"]
        
        Toolkit --> DataLayer["Data Acquisition Layer"]
        DataLayer --> FinancialStatements["Financial Statements"]
        
        Toolkit --> AnalysisLayer["Analysis Modules"]
        
        AnalysisLayer --> Ratios["Ratios Module"]
        AnalysisLayer --> Models["Models Module"]
        AnalysisLayer --> Risk["Risk Module"]
        AnalysisLayer --> Performance["Performance Module"]
        AnalysisLayer --> Others["Other Modules..."]
        
        FinancialStatements --> Ratios
        Ratios --> Models
    end
```

Sources: [financetoolkit/ratios/ratios_controller.py:39-45]()

### Ratios Module Internal Structure

The `Ratios` class acts as a controller, delegating the actual mathematical logic to specific model files.

```mermaid
classDiagram
    class RatiosController["Ratios (Controller)"] {
        +tickers
        +balance_sheet_statement
        +income_statement
        +cash_flow_statement
        +collect_all_ratios()
        +collect_profitability_ratios()
        +collect_efficiency_ratios()
        +collect_liquidity_ratios()
        +collect_solvency_ratios()
        +collect_valuation_ratios()
        +collect_custom_ratios()
    }
    
    class ProfitabilityModel["profitability_model"] {
        +get_gross_margin()
        +get_operating_margin()
        +get_net_profit_margin()
        +get_return_on_assets()
        +get_return_on_equity()
    }
    
    class EfficiencyModel["efficiency_model"] {
        +get_asset_turnover_ratio()
        +get_inventory_turnover_ratio()
        +get_days_of_inventory_outstanding()
        +get_receivables_turnover()
    }
    
    class LiquidityModel["liquidity_model"] {
        +get_current_ratio()
        +get_quick_ratio()
        +get_cash_ratio()
    }
    
    class SolvencyModel["solvency_model"] {
        +get_debt_to_assets_ratio()
        +get_debt_to_equity_ratio()
        +get_interest_coverage_ratio()
    }
    
    class ValuationModel["valuation_model"] {
        +get_earnings_per_share()
        +get_price_earnings_ratio()
        +get_price_to_book_ratio()
    }
    
    RatiosController --> ProfitabilityModel: Imports
    RatiosController --> EfficiencyModel: Imports
    RatiosController --> LiquidityModel: Imports
    RatiosController --> SolvencyModel: Imports
    RatiosController --> ValuationModel: Imports
```

Sources: 
- [financetoolkit/ratios/ratios_controller.py:15-21]()
- [financetoolkit/ratios/ratios_controller.py:47-126]()
- [financetoolkit/ratios/profitability_model.py:8-193]()
- [financetoolkit/ratios/efficiency_model.py:8-189]()
- [financetoolkit/ratios/solvency_model.py:8-185]()

## Ratio Categories

The module organizes financial ratios into five main categories:

1. **[Profitability Ratios](#3.1)**: Measure a company's ability to generate earnings relative to its revenue, assets, equity, and other metrics.
2. **[Efficiency, Liquidity, and Solvency Ratios](#3.2)**: 
    - **Efficiency**: Evaluate how effectively a company uses its assets and manages its liabilities.
    - **Liquidity**: Assess a company's ability to pay off short-term obligations.
    - **Solvency**: Analyze a company's long-term debt-paying ability and capital structure.
3. **[Valuation and Custom Ratios](#3.3)**: Evaluate a company's stock price relative to its financials and allow for user-defined formulas.

### Ratio Categories and Their Calculations

```mermaid
flowchart TD
    subgraph "Financial Ratios Module"
        Ratios["Ratios Controller"] --> Categories
        
        subgraph Categories
            Profitability["Profitability Ratios"]
            Efficiency["Efficiency Ratios"]
            Liquidity["Liquidity Ratios"]
            Solvency["Solvency Ratios"]
            Valuation["Valuation Ratios"]
        end
        
        subgraph "Profitability Metrics"
            Profitability --> GrossMargin["get_gross_margin"]
            Profitability --> OperatingMargin["get_operating_margin"]
            Profitability --> ROE["get_return_on_equity"]
        end
        
        subgraph "Efficiency Metrics"
            Efficiency --> AssetTurnover["get_asset_turnover_ratio"]
            Efficiency --> CCC["get_cash_conversion_cycle"]
        end
        
        subgraph "Liquidity Metrics"
            Liquidity --> CurrentRatio["get_current_ratio"]
            Liquidity --> QuickRatio["get_quick_ratio"]
        end
        
        subgraph "Solvency Metrics"
            Solvency --> DebtToEquity["get_debt_to_equity_ratio"]
            Solvency --> InterestCoverage["get_interest_coverage_ratio"]
        end
        
        subgraph "Valuation Metrics"
            Valuation --> PE["get_price_to_earnings_ratio"]
            Valuation --> PB["get_price_to_book_ratio"]
        end
    end
```

Sources:
- [financetoolkit/ratios/profitability_model.py:8-193]()
- [financetoolkit/ratios/efficiency_model.py:8-163]()
- [financetoolkit/ratios/solvency_model.py:27-61]()
- [financetoolkit/ratios/valuation_model.py:45-147]()

## Implementation Details

### Initialization and Data Flow

The `Ratios` class is initialized with ticker symbols and financial statement data. The toolkit handles the acquisition of these statements before passing them to the module.

Sources:
- [financetoolkit/ratios/ratios_controller.py:47-62]()

### Method Patterns: `collect_` vs `get_`

The module follows a consistent naming convention for accessing data:
- **`get_` methods**: Return a single specific ratio (e.g., `get_quick_ratio`).
- **`collect_` methods**: Return a DataFrame containing all ratios within a specific category (e.g., `collect_profitability_ratios`).

Sources:
- [financetoolkit/ratios/ratios_controller.py:101-125]()

### Growth, Lag, and Trailing Support

Most ratio methods in the controller support standardized parameters for time-series analysis:
- **`growth`**: If `True`, returns the percentage change between periods instead of the raw ratio [financetoolkit/ratios/ratios_controller.py:25-29]().
- **`lag`**: Specifies the number of periods to look back for growth calculations.
- **`trailing`**: Supports Trailing Twelve Months (TTM) or other rolling period calculations by aggregating data before the ratio calculation.

Sources:
- [financetoolkit/ratios/ratios_controller.py:25-29]()
- [financetoolkit/utilities/statistics_model.py:26-31]()

### Forward-Looking Ratios
Unique to the `Valuation` category, the toolkit can fetch analyst estimates to calculate forward-looking metrics like the Forward P/E ratio. This requires a valid API key and is lazily loaded upon the first call to `get_forward_price_earnings_ratio`.

Sources:
- [financetoolkit/ratios/ratios_controller.py:76-81]()
- [financetoolkit/ratios/ratios_controller.py:13-14]()

## Summary

The Financial Ratios Module provides the building blocks for fundamental analysis. By separating the mathematical models from the controller, it allows for high-performance vectorized calculations across multiple tickers while maintaining a clean API for the user.

For detailed information on specific ratios, refer to the child pages:
- [Profitability Ratios](#3.1)
- [Efficiency, Liquidity, and Solvency Ratios](#3.2)
- [Valuation and Custom Ratios](#3.3)

---

# Page: Profitability Ratios

# Profitability Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/ratios/efficiency_model.py](financetoolkit/ratios/efficiency_model.py)
- [financetoolkit/ratios/helpers.py](financetoolkit/ratios/helpers.py)
- [financetoolkit/ratios/liquidity_model.py](financetoolkit/ratios/liquidity_model.py)
- [financetoolkit/ratios/profitability_model.py](financetoolkit/ratios/profitability_model.py)
- [financetoolkit/ratios/solvency_model.py](financetoolkit/ratios/solvency_model.py)
- [financetoolkit/ratios/valuation_model.py](financetoolkit/ratios/valuation_model.py)
- [tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_1.csv](tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv](tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_1.csv](tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_2.csv](tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_2.csv)

</details>



This document details the profitability ratios implemented within the FinanceToolkit. Profitability ratios measure a company's ability to generate earnings relative to its revenue, operating costs, assets, and equity. These ratios are essential for investors, analysts, and businesses to evaluate financial performance and operational efficiency.

For information about other financial ratio categories, see:
- [Efficiency, Liquidity, and Solvency Ratios](#3.2)

## Overview of Profitability Ratios

Profitability ratios form a fundamental group of financial metrics that assess a company's ability to generate income from its operations. They evaluate how well a company utilizes its resources to produce profit and create shareholder value.

```mermaid
flowchart TD
    A["Profitability Ratios"] --> B["Margin Ratios"]
    A --> C["Return Ratios"]
    A --> D["Cash Flow Quality"]
    A --> E["Tax & Interest Analysis"]
    
    B --> B1["get_gross_margin"]
    B --> B2["get_operating_margin"]
    B --> B3["get_net_profit_margin"]
    B --> B4["get_ebitda_margin"]
    
    C --> C1["get_return_on_assets"]
    C --> C2["get_return_on_equity"] 
    C --> C3["get_return_on_invested_capital"]
    C --> C4["get_return_on_capital_employed"]
    
    D --> D1["get_income_quality_ratio"]
    D --> D2["get_free_cash_flow_operating_cash_flow_ratio"]
    
    E --> E1["get_interest_coverage_ratio"]
    E --> E2["get_effective_tax_rate"]
    E --> E3["get_tax_burden_ratio"]
```

Sources: [financetoolkit/ratios/profitability_model.py:1-348]()

## Implementation Structure

Within the FinanceToolkit, profitability ratios are implemented in the `profitability_model.py` module. Each ratio is calculated through a dedicated function that takes financial data as `pd.Series` inputs and returns the ratio values as `pd.Series` outputs.

```mermaid
classDiagram
    class ProfitabilityModel {
        +get_gross_margin(revenue, cost_of_goods_sold)
        +get_operating_margin(operating_income, revenue)
        +get_net_profit_margin(net_income, revenue)
        +get_ebitda_margin(operating_income, depreciation_and_amortization, revenue)
        +get_interest_coverage_ratio(operating_income, interest_expense)
        +get_interest_burden_ratio(income_before_tax, operating_income)
        +get_income_before_tax_profit_margin(income_before_tax, revenue)
        +get_effective_tax_rate(income_tax_expense, income_before_tax)
        +get_return_on_assets(net_income, average_total_assets)
        +get_return_on_equity(net_income, average_total_equity)
        +get_return_on_invested_capital(net_income, preferred_dividends, average_total_equity, average_total_debt)
        +get_income_quality_ratio(cash_flow_from_operating_activities, net_income)
        +get_return_on_tangible_assets(net_income, average_total_assets, average_intangible_assets, average_total_liabilities)
        +get_return_on_capital_employed(net_income, interest_expense, tax_expense, average_total_assets, average_current_liabilities)
        +get_net_income_per_ebt(net_income, income_before_tax)
        +get_free_cash_flow_operating_cash_flow_ratio(free_cash_flow, operating_cash_flow)
        +get_tax_burden_ratio(net_income, income_before_tax)
        +get_EBT_to_EBIT(income_before_tax, operating_income)
        +get_EBIT_to_revenue(operating_income, revenue)
    }
    
    class Ratios {
        +collect_profitability_ratios()
        +get_gross_margin()
        +get_return_on_equity()
    }
    
    Ratios ..> ProfitabilityModel : calls
```

Sources: [financetoolkit/ratios/profitability_model.py:1-348](), [financetoolkit/ratios/valuation_model.py:1-25]()

## Core Profitability Ratios

### Margin Ratios

Margin ratios measure a company's ability to convert revenue into profits at various stages of operation.

| Ratio | Formula | Implementation | Description |
|-------|---------|----------------|-------------|
| **Gross Margin** | `(Revenue - COGS) / Revenue` | `get_gross_margin` | Measures percentage of revenue that exceeds COGS [financetoolkit/ratios/profitability_model.py:8-21]() |
| **Operating Margin** | `Operating Income / Revenue` | `get_operating_margin` | Measures percentage of revenue remaining after operating expenses [financetoolkit/ratios/profitability_model.py:23-35]() |
| **Net Profit Margin** | `Net Income / Revenue` | `get_net_profit_margin` | Measures percentage of profit earned per dollar of revenue [financetoolkit/ratios/profitability_model.py:38-50]() |
| **EBITDA Margin** | `(Op. Income + D&A) / Revenue` | `get_ebitda_margin` | Approximates core operating profitability before non-cash accounting and financing [financetoolkit/ratios/profitability_model.py:53-85]() |
| **Pretax Profit Margin** | `Income Before Tax / Revenue` | `get_income_before_tax_profit_margin` | Measures profit before taxes relative to revenue [financetoolkit/ratios/profitability_model.py:145-160]() |
| **EBIT to Revenue** | `Operating Income / Revenue` | `get_EBIT_to_revenue` | Measures operational profit relative to revenue [financetoolkit/ratios/profitability_model.py:331-348]() |

### Return Ratios

Return ratios measure how efficiently a company generates profits from its assets, equity, or invested capital.

| Ratio | Formula | Implementation | Description |
|-------|---------|----------------|-------------|
| **Return on Assets (ROA)** | `Net Income / Avg. Total Assets` | `get_return_on_assets` | Efficiency of asset utilization to generate profits [financetoolkit/ratios/profitability_model.py:179-195]() |
| **Return on Equity (ROE)** | `Net Income / Avg. Total Equity` | `get_return_on_equity` | Efficiency of shareholder equity to generate profits [financetoolkit/ratios/profitability_model.py:198-214]() |
| **ROIC** | `(Net Inc - Pref. Div) / (Avg. Equity + Avg. Debt)` | `get_return_on_invested_capital` | Measures return on both equity and debt capital [financetoolkit/ratios/profitability_model.py:217-240]() |
| **ROCE** | `(Net Inc + Interest + Tax) / (Assets - Curr. Liab)` | `get_return_on_capital_employed` | Measures profitability relative to capital employed [financetoolkit/ratios/profitability_model.py:259-281]() |

Sources: [financetoolkit/ratios/profitability_model.py:179-281]()

### Coverage and Burden Ratios

These ratios assess the impact of interest and tax on the bottom line.

| Ratio | Formula | Implementation | Description |
|-------|---------|----------------|-------------|
| **Interest Coverage** | `Operating Income / Interest Expense` | `get_interest_coverage_ratio` | Ability to cover interest from operating profit [financetoolkit/ratios/profitability_model.py:87-110]() |
| **Interest Burden** | `Income Before Tax / Operating Income` | `get_interest_burden_ratio` | Share of operating profit surviving interest (DuPont component) [financetoolkit/ratios/profitability_model.py:112-143]() |
| **Effective Tax Rate** | `Income Tax Expense / Income Before Tax` | `get_effective_tax_rate` | Percentage of pretax income paid as taxes [financetoolkit/ratios/profitability_model.py:162-177]() |
| **Tax Burden Ratio** | `Net Income / Income Before Tax` | `get_tax_burden_ratio` | Proportion of pretax income retained after taxes [financetoolkit/ratios/profitability_model.py:298-312]() |

Sources: [financetoolkit/ratios/profitability_model.py:87-312]()

### Cash Flow Quality Ratios

These ratios assess the quality of a company's earnings by comparing cash flow metrics to income metrics.

| Ratio | Formula | Implementation | Description |
|-------|---------|----------------|-------------|
| **Income Quality Ratio** | `Cash Flow from Ops / Net Income` | `get_income_quality_ratio` | Measures how well net income translates to cash [financetoolkit/ratios/profitability_model.py:243-257]() |
| **FCF to OCF Ratio** | `Free Cash Flow / Operating Cash Flow` | `get_free_cash_flow_operating_cash_flow_ratio` | Proportion of operating cash that becomes free cash [financetoolkit/ratios/profitability_model.py:283-296]() |

## Technical Implementation Details

### Function Signatures

All profitability ratio functions follow a consistent pattern, accepting `pd.Series` and returning a `pd.Series`. This allows for vectorized operations across multiple years or tickers.

Example from `get_gross_margin`:
```python
def get_gross_margin(revenue: pd.Series, cost_of_goods_sold: pd.Series) -> pd.Series:
    return (revenue - cost_of_goods_sold) / revenue
```
[financetoolkit/ratios/profitability_model.py:8-21]()

### Data Flow and Normalization

When ratios are requested via the main `Toolkit` class, the `Ratios` controller manages the data flow. If daily data is required for period-based financial statements, the `map_period_data_to_daily_data` helper is used to align quarterly or yearly figures with daily stock prices.

```mermaid
sequenceDiagram
    participant U as User
    participant T as Toolkit
    participant R as Ratios Controller
    participant M as ProfitabilityModel
    participant H as Ratios Helpers
    
    U->>T: toolkit.ratios.get_return_on_equity()
    T->>R: collect data (Net Income, Equity)
    R->>H: map_period_data_to_daily_data (if daily=True)
    H-->>R: Aligned DataFrames
    R->>M: get_return_on_equity(net_income, equity)
    M-->>R: Result Series
    R-->>T: Formatted DataFrame
    T-->>U: Final Results
```

Sources: [financetoolkit/ratios/helpers.py:6-38](), [financetoolkit/ratios/profitability_model.py:1-348]()

## Data Interpretation Guidelines

The library includes test cases that demonstrate expected values for major companies like AAPL and MSFT.

- **Gross Margin**: AAPL (approx. 0.38-0.44) vs MSFT (approx. 0.67-0.69). Higher indicates better pricing power or lower production costs. [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv:2-23]()
- **Return on Equity (ROE)**: AAPL shows high values (1.47-1.75) due to significant share buybacks reducing equity. [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv:12]()
- **Income Quality**: A ratio > 1.0 (e.g., AAPL 1.40) suggests that the company is generating more cash than its net income reflects, indicating high-quality earnings. [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv:16]()

Sources: [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios.csv:1-43]()

## Conclusion

The profitability ratios module in the FinanceToolkit provides a comprehensive suite of functions for analyzing a company's ability to generate profits. By implementing standardized calculations for various profitability metrics, the toolkit enables consistent, accurate financial analysis across different companies and time periods.

---

# Page: Efficiency, Liquidity, and Solvency Ratios

# Efficiency, Liquidity, and Solvency Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/ratios/efficiency_model.py](financetoolkit/ratios/efficiency_model.py)
- [financetoolkit/ratios/helpers.py](financetoolkit/ratios/helpers.py)
- [financetoolkit/ratios/liquidity_model.py](financetoolkit/ratios/liquidity_model.py)
- [financetoolkit/ratios/profitability_model.py](financetoolkit/ratios/profitability_model.py)
- [financetoolkit/ratios/solvency_model.py](financetoolkit/ratios/solvency_model.py)
- [financetoolkit/ratios/valuation_model.py](financetoolkit/ratios/valuation_model.py)
- [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios.csv](tests/ratios/csv/test_ratios_controller/test_collect_all_ratios.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_1.csv](tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_2.csv](tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_2.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_3.csv](tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_3.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv](tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_3.csv](tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_3.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_4.csv](tests/ratios/csv/test_ratios_controller/test_collect_efficiency_ratios_4.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_3.csv](tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_3.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_4.csv](tests/ratios/csv/test_ratios_controller/test_collect_profitability_ratios_4.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios.csv](tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_1.csv](tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_2.csv](tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_2.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_3.csv](tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_3.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_4.csv](tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_4.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios.csv](tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_1.csv](tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_2.csv](tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_2.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_3.csv](tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_3.csv)
- [tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_4.csv](tests/ratios/csv/test_ratios_controller/test_collect_valuation_ratios_4.csv)

</details>



## Purpose and Scope

This document provides a technical overview of the efficiency, liquidity, and solvency ratio calculation modules within the `FinanceToolkit`. These modules transform raw financial statement data into actionable metrics for assessing operational performance, short-term obligations, and long-term financial structure. 

The implementation follows a functional programming pattern where core logic resides in "model" files (e.g., `efficiency_model.py`, `solvency_model.py`), which are then orchestrated by the `Ratios` controller.

## Ratio Categories and Code Entities

The library organizes these ratios into specific Python modules, each containing pure functions that operate on `pd.Series` or `pd.DataFrame` objects.

```mermaid
flowchart TD
    subgraph Models ["Ratio Models (Logic)"]
        EM["efficiency_model.py"]
        LM["liquidity_model.py"]
        SM["solvency_model.py"]
        VM["valuation_model.py"]
    end

    subgraph Controller ["Toolkit Orchestration"]
        RC["Ratios Controller"]
    end

    RC -- calls --> EM
    RC -- calls --> LM
    RC -- calls --> SM
    RC -- calls --> VM

    subgraph Entities ["Code Entities"]
        get_at["get_asset_turnover_ratio"]
        get_cr["get_current_ratio"]
        get_de["get_debt_to_equity_ratio"]
        get_eps["get_earnings_per_share"]
    end

    EM --> get_at
    LM --> get_cr
    SM --> get_de
    VM --> get_eps
```
Sources: [financetoolkit/ratios/efficiency_model.py:1-7](), [financetoolkit/ratios/solvency_model.py:1-7](), [financetoolkit/ratios/valuation_model.py:1-7]()

## Efficiency Ratios

Efficiency ratios measure how effectively a company utilizes its assets and manages its liabilities. These are implemented in `financetoolkit/ratios/efficiency_model.py`.

### Technical Implementation

| Ratio | Function Name | Inputs | Source |
| :--- | :--- | :--- | :--- |
| **Asset Turnover** | `get_asset_turnover_ratio` | `sales`, `average_total_assets` | [efficiency_model.py:8-24]() |
| **Inventory Turnover** | `get_inventory_turnover_ratio` | `cost_of_goods_sold`, `average_inventory` | [efficiency_model.py:27-43]() |
| **Days Sales In Inventory** | `get_days_of_inventory_outstanding` | `average_inventory`, `cost_of_goods_sold`, `days=365` | [efficiency_model.py:46-64]() |
| **Days Sales Outstanding** | `get_days_of_sales_outstanding` | `average_accounts_receivable`, `net_credit_sales`, `days=365` | [efficiency_model.py:67-87]() |
| **Cash Conversion Cycle** | `get_cash_conversion_cycle` | `days_inventory`, `days_sales_outstanding`, `days_payables_outstanding` | [efficiency_model.py:145-164]() |
| **Operating Ratio** | `get_operating_ratio` | `operating_expenses`, `cost_of_goods_sold`, `revenue` | [efficiency_model.py:239-256]() |

### Data Mapping Helper
Efficiency ratios often require mapping quarterly or yearly data to daily intervals for comparison with market prices. The `map_period_data_to_daily_data` helper handles index alignment and interpolation.
Sources: [financetoolkit/ratios/helpers.py:6-38]()

## Liquidity Ratios

Liquidity ratios assess the ability to meet short-term obligations. These are defined in `financetoolkit/ratios/liquidity_model.py`.

```mermaid
graph LR
    subgraph Inputs ["Financial Statement Data"]
        CA["Current Assets"]
        CL["Current Liabilities"]
        INV["Inventory"]
        CASH["Cash & Equivalents"]
    end

    subgraph Functions ["liquidity_model.py"]
        CR["get_current_ratio"]
        QR["get_quick_ratio"]
        CSR["get_cash_ratio"]
    end

    CA & CL --> CR
    CA & CL & INV --> QR
    CASH & CL --> CSR
```
Sources: [financetoolkit/ratios/liquidity_model.py]()

| Ratio | Logic |
| :--- | :--- |
| **Current Ratio** | `current_assets / current_liabilities` |
| **Quick Ratio** | `(current_assets - inventory) / current_liabilities` |
| **Cash Ratio** | `cash_and_cash_equivalents / current_liabilities` |

## Solvency Ratios

Solvency ratios assess long-term financial stability and the ability to service debt. These are implemented in `financetoolkit/ratios/solvency_model.py`.

### Core Solvency Functions

| Function | Calculation Logic | Source |
| :--- | :--- | :--- |
| `get_debt_to_assets_ratio` | `total_debt / total_assets` | [solvency_model.py:8-24]() |
| `get_debt_to_equity_ratio` | `total_debt / total_equity` | [solvency_model.py:27-41]() |
| `get_interest_coverage_ratio` | `(operating_income + DA) / interest_expense` | [solvency_model.py:44-61]() |
| `get_debt_service_coverage_ratio` | `operating_income / current_liabilities` (proxy) | [solvency_model.py:64-92]() |
| `get_net_debt_to_ebitda_ratio` | `net_debt / (operating_income + DA)` | [solvency_model.py:134-151]() |
| `get_asset_coverage_ratio` | `(total_assets - intangible_assets - (current_liabilities - short_term_debt)) / total_debt` | [solvency_model.py:185-212]() |

### Technical Note: Debt Service Coverage Ratio
The implementation uses `current_liabilities` as a proxy for "total debt service" because precise debt service schedules are rarely available in standard financial reports.
Sources: [solvency_model.py:73-82]()

## Data Flow and Controller Orchestration

The `Toolkit` controller manages the flow from data acquisition to ratio calculation.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Toolkit Controller
    participant R as Ratios Module
    participant M as Model Functions

    U->>C: toolkit.ratios.collect_efficiency_ratios()
    C->>R: _get_financial_statements()
    R->>M: get_asset_turnover_ratio(sales, assets)
    M-->>R: pd.Series (Calculated Ratio)
    R-->>C: pd.DataFrame (Combined Ratios)
    C-->>U: Resulting DataFrame
```
Sources: [financetoolkit/ratios/efficiency_model.py:8-24](), [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv:2-20]()

## Validation and Testing
The toolkit includes extensive CSV-based test files that define expected outputs for specific tickers like `AAPL` and `MSFT`. These tests ensure that changes to formulas do not break historical accuracy.

- **Efficiency Tests**: [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv:2-20]()
- **Liquidity Tests**: [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv:40-47]()
- **Solvency Tests**: [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_4.csv:2-15]()

Sources: [tests/ratios/csv/test_ratios_controller/test_collect_all_ratios_4.csv](), [tests/ratios/csv/test_ratios_controller/test_collect_solvency_ratios_4.csv]()

---

# Page: Valuation and Custom Ratios

# Valuation and Custom Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/ratios/efficiency_model.py](financetoolkit/ratios/efficiency_model.py)
- [financetoolkit/ratios/helpers.py](financetoolkit/ratios/helpers.py)
- [financetoolkit/ratios/liquidity_model.py](financetoolkit/ratios/liquidity_model.py)
- [financetoolkit/ratios/profitability_model.py](financetoolkit/ratios/profitability_model.py)
- [financetoolkit/ratios/solvency_model.py](financetoolkit/ratios/solvency_model.py)
- [financetoolkit/ratios/valuation_model.py](financetoolkit/ratios/valuation_model.py)
- [tests/ratios/csv/test_ratios_controller/test_get_dividend_yield_1.csv](tests/ratios/csv/test_ratios_controller/test_get_dividend_yield_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_earnings_yield_1.csv](tests/ratios/csv/test_ratios_controller/test_get_earnings_yield_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_enterprise_value_1.csv](tests/ratios/csv/test_ratios_controller/test_get_enterprise_value_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_ev_to_ebitda_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_ev_to_ebitda_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_ev_to_operating_cashflow_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_ev_to_operating_cashflow_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_ev_to_sales_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_ev_to_sales_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_market_cap_1.csv](tests/ratios/csv/test_ratios_controller/test_get_market_cap_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_price_to_book_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_price_to_book_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_price_to_cash_flow_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_price_to_cash_flow_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_price_to_earnings_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_price_to_earnings_ratio_1.csv)
- [tests/ratios/csv/test_ratios_controller/test_get_price_to_free_cash_flow_ratio_1.csv](tests/ratios/csv/test_ratios_controller/test_get_price_to_free_cash_flow_ratio_1.csv)
- [tests/ratios/csv/test_valuation_model/test_get_estimated_eps_growth_rate.csv](tests/ratios/csv/test_valuation_model/test_get_estimated_eps_growth_rate.csv)
- [tests/ratios/test_valuation_model.py](tests/ratios/test_valuation_model.py)

</details>



## Purpose and Scope

This document covers the valuation ratios category and the custom ratios functionality within the Financial Ratios Module. Valuation ratios assess a company's market value relative to its fundamental metrics (P/E, P/B, EV/EBITDA, etc.), while custom ratios enable users to define their own formulas by combining data from balance sheets, income statements, cash flow statements, and pre-calculated ratios.

For profitability ratios (ROE, ROA, margins), see section 3.1. For efficiency, liquidity, and solvency ratios, see section 3.2. For detailed financial models including Enterprise Value breakdown and WACC, see section 4.

---

## Valuation Ratios Overview

Valuation ratios measure a company's market price relative to its financial fundamentals. These ratios help investors determine whether a stock is overvalued, undervalued, or fairly priced compared to earnings, book value, sales, or cash flow.

### Valuation Ratios Collection

The Ratios controller provides valuation ratios through the standard collection pattern:

```mermaid
graph TB
    subgraph "Ratios Controller"
        Controller["Ratios Class"]
        CollectAll["collect_all_ratios()"]
        CollectVal["collect_valuation_ratios()"]
    end
    
    subgraph "Data Sources"
        Balance["_balance_sheet_statement"]
        Income["_income_statement"]
        Historical["_historical_data"]
        DailyHist["_daily_historical_data"]
    end
    
    subgraph "Valuation Model Entity Space"
        ValModel["valuation_model.py"]
        PriceEarn["get_price_to_earnings_ratio()"]
        PriceBook["get_price_to_book_ratio()"]
        EntVal["get_enterprise_value()"]
        EvEbitda["get_ev_to_ebitda_ratio()"]
        MarketCap["get_market_cap()"]
    end
    
    subgraph "Storage"
        ValRatios["_valuation_ratios (DataFrame)"]
        ValGrowth["_valuation_ratios_growth (DataFrame)"]
    end
    
    Balance --> CollectVal
    Income --> CollectVal
    Historical --> CollectVal
    DailyHist --> CollectVal
    
    CollectVal --> ValModel
    ValModel --> PriceEarn
    ValModel --> PriceBook
    ValModel --> EntVal
    ValModel --> EvEbitda
    ValModel --> MarketCap
    
    PriceEarn --> ValRatios
    PriceBook --> ValRatios
    EntVal --> ValRatios
    EvEbitda --> ValRatios
    
    ValRatios --> ValGrowth
    
    CollectAll --> CollectVal
```

**Sources:** [financetoolkit/ratios/valuation_model.py:1-200](), [financetoolkit/ratios/ratios_controller.py:127-128](), [financetoolkit/ratios/ratios_controller.py:184-187]()

### Common Valuation Ratios

The valuation ratios category includes metrics that bridge market price and financial statements.

| Ratio | Code Function | Implementation Logic |
|-------|---------------|----------------------|
| **Earnings Per Share** | `get_earnings_per_share` | `(Net Income - Preferred Dividends) / Average Shares` [financetoolkit/ratios/valuation_model.py:8-25]() |
| **P/E Ratio** | `get_price_to_earnings_ratio` | `Stock Price / EPS` [financetoolkit/ratios/valuation_model.py:45-59]() |
| **PEG Ratio** | `get_price_to_earnings_growth_ratio` | `P/E / Growth Rate` [financetoolkit/ratios/valuation_model.py:62-80]() |
| **Book Value Per Share** | `get_book_value_per_share` | `(Equity - Preferred Equity) / Common Shares` [financetoolkit/ratios/valuation_model.py:113-130]() |
| **P/B Ratio** | `get_price_to_book_ratio` | `Price / Book Value Per Share` [financetoolkit/ratios/valuation_model.py:133-147]() |
| **Market Cap** | `get_market_cap` | `Share Price * Total Shares Outstanding` [financetoolkit/ratios/valuation_model.py:270-285]() |
| **Enterprise Value** | `get_enterprise_value` | `Market Cap + Debt + Minority Interest + Preferred Equity - Cash` [financetoolkit/ratios/valuation_model.py:288-319]() |
| **EV to EBITDA** | `get_ev_to_ebitda_ratio` | `EV / (Operating Income + D&A)` [financetoolkit/ratios/valuation_model.py:348-369]() |

### Accessing Valuation Ratios

Valuation ratios support the standard parameter conventions. Note that `get_estimated_eps_growth_rate` [financetoolkit/ratios/valuation_model.py:83-110]() is specifically designed to bridge forward-looking analyst estimates with reported data for PEG calculations.

```python
# Collect all valuation ratios
valuation_ratios = toolkit.ratios.collect_valuation_ratios(
    include_dividends=False,  # Include dividend-based ratios
    diluted=True,             # Use diluted shares for per-share metrics
    rounding=4,               # Decimal places
    growth=False,             # Calculate period-over-period growth
)
```

**Sources:** [financetoolkit/ratios/ratios_controller.py:184-187](), [financetoolkit/ratios/valuation_model.py:83-110]()

---

## Custom Ratios Functionality

The custom ratios feature allows users to define their own financial metrics by writing formulas that combine data from balance sheets, income statements, cash flow statements, and pre-calculated ratios.

### Custom Ratios Architecture

```mermaid
graph TB
    subgraph "User Input"
        UserDict["custom_ratios_dict"]
    end
    
    subgraph "Ratios Controller Logic Space"
        Controller["collect_custom_ratios()"]
        CheckOptions["options=True?"]
        ValidateDict["Validate Dictionary"]
    end
    
    subgraph "Data Aggregation"
        CombineData["Combine All Financial Data"]
        Balance["_balance_sheet_statement"]
        Income["_income_statement"]
        CashFlow["_cash_flow_statement"]
        AllRatios["_all_ratios"]
        CustomPlaceholder["custom_ratios placeholder"]
    end
    
    subgraph "Formula Processing"
        ParseFormula["Parse Formula String"]
        RearrangeDepend["Handle Dependencies"]
        ReplaceNames["Replace Column Names"]
        ValidateNames["Validate Names Exist"]
    end
    
    subgraph "Execution Entity"
        EvalFormula["eval() Execution"]
        UpdateTotal["Update total_financials"]
    end
    
    subgraph "Output"
        CustomRatios["_custom_ratios (DataFrame)"]
        CustomGrowth["_custom_ratios_growth"]
    end
    
    UserDict --> Controller
    Controller --> CheckOptions
    CheckOptions -->|Yes| AvailableNames["Return Available Names"]
    CheckOptions -->|No| ValidateDict
    
    Balance --> CombineData
    Income --> CombineData
    CashFlow --> CombineData
    AllRatios --> CombineData
    
    CombineData --> ParseFormula
    ParseFormula --> RearrangeDepend
    RearrangeDepend --> ReplaceNames
    ReplaceNames --> ValidateNames
    ValidateNames --> EvalFormula
    EvalFormula --> UpdateTotal
    UpdateTotal --> CustomRatios
```

**Sources:** [financetoolkit/ratios/ratios_controller.py:229-451]()

### Formula Syntax and Operators

Custom ratio formulas are evaluated using Python's `eval()` function. The controller identifies column names by splitting the string using common mathematical operators: `+`, `-`, `*`, `/`, `**`, `%`, `//`, `<`, `>`, `==`, `!=`, `>=`, `<=`, `(`, and `)`. [financetoolkit/ratios/ratios_controller.py:366-382]()

**Important:** Column names in formulas must exactly match the names available in financial statements and ratio outputs. Any operator character appearing inside a column name will cause parsing errors.

### Available Data Sources

Custom ratios can reference data from four sources:

1.  **Balance Sheet Statement**: Index Level 1 Names.
2.  **Income Statement**: Index Level 1 Names.
3.  **Cash Flow Statement**: Index Level 1 Names.
4.  **All Pre-calculated Ratios**: Over 50 pre-defined ratio names.

To see all available column names for custom ratios:
```python
available_names = toolkit.ratios.collect_custom_ratios(options=True)
```
**Sources:** [financetoolkit/ratios/ratios_controller.py:311-327](), [financetoolkit/ratios/ratios_controller.py:337-350]()

### Dependency Resolution

Custom ratios can reference other custom ratios in their formulas. The controller automatically reorders formulas to ensure dependencies are calculated first by scanning each formula for sub-names that exist within the provided `custom_ratios_dict`. [financetoolkit/ratios/ratios_controller.py:352-361]()

### Execution with eval()

The system transforms human-readable formulas into DataFrame-aware strings. For example:
*   **User Input**: `(Working Capital / Net Income) * 100`
*   **Transformed**: `(total_financials.loc[:, 'Working Capital', :] / total_financials.loc[:, 'Net Income', :]) * 100` [financetoolkit/ratios/ratios_controller.py:400-402]()

The final string is executed via `eval()`, and the resulting Series/DataFrame is stored back into the `total_financials` structure. [financetoolkit/ratios/ratios_controller.py:419-423]()

### Error Handling

The custom ratios system includes validation to prevent execution errors:
*   **Name Validation**: Checks if a name exists in `total_financials.index` or can be converted to a `float`. [financetoolkit/ratios/ratios_controller.py:397-406]()
*   **Logging**: If a column name is not found, an error is logged identifying the missing metric, and the formula is skipped. [financetoolkit/ratios/ratios_controller.py:409-415]()

**Sources:** [financetoolkit/ratios/ratios_controller.py:304-416]()

---

# Page: Financial Models Module

# Financial Models Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/altman_model.py](financetoolkit/models/altman_model.py)
- [financetoolkit/models/grover_model.py](financetoolkit/models/grover_model.py)
- [financetoolkit/models/growth_model.py](financetoolkit/models/growth_model.py)
- [financetoolkit/models/intrinsic_model.py](financetoolkit/models/intrinsic_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/models/piotroski_model.py](financetoolkit/models/piotroski_model.py)
- [financetoolkit/models/wacc_model.py](financetoolkit/models/wacc_model.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv)
- [tests/models/csv/test_models_controller/test_get_piotroski_score.csv](tests/models/csv/test_models_controller/test_get_piotroski_score.csv)
- [tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv](tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv)
- [tests/performance/test_performance_model.py](tests/performance/test_performance_model.py)

</details>



## Purpose and Scope

The Financial Models module provides implementation of well-established financial models and frameworks used for analyzing company performance, valuation, and financial health. It serves as a computational engine that transforms financial statement data into actionable insights through standardized financial models [financetoolkit/models/models_controller.py:38-43]().

This module is focused specifically on financial modeling techniques, as distinct from the ratio calculations found in the [Financial Ratios Module](#3). It builds upon the basic financial data provided by the core architecture and applies more complex analytical frameworks.

## Module Architecture

The Models module is structured around a central controller class that accesses various specialized model implementations.

### System Mapping: Logic to Implementation
The following diagram bridges the high-level model names to the specific Python modules and functions that implement them.

```mermaid
graph TD
    subgraph "Models Controller (models_controller.py)"
        MC["Models Class"]
    end
    
    subgraph "Valuation Implementations"
        MC -- "get_intrinsic_valuation()" --> IM["intrinsic_model.py: get_intrinsic_value()"]
        MC -- "get_weighted_average_cost_of_capital()" --> WM["wacc_model.py"]
        MC -- "get_gorden_growth_model()" --> IM2["intrinsic_model.py: get_gorden_growth_model()"]
    end

    subgraph "Analysis & Scoring Implementations"
        MC -- "get_dupont_analysis()" --> DM["dupont_model.py"]
        MC -- "get_altman_z_score()" --> AM["altman_model.py"]
        MC -- "get_piotroski_score()" --> PM["piotroski_model.py"]
        MC -- "get_beneish_m_score()" --> BM["beneish_model.py"]
    end
    
    subgraph "External Dependencies"
        MC -- "uses" --> RAT["ratios_controller.py"]
        MC -- "uses" --> PERF["performance_model.py: get_beta()"]
    end
```
Sources: [financetoolkit/models/models_controller.py:7-25](), [financetoolkit/models/intrinsic_model.py:13-154]()

### Controller and Implementation Relationship

The Models module follows a controller-implementation pattern where the `Models` class orchestrates access to specialized model implementations.

```mermaid
classDiagram
    class Models {
        +get_dupont_analysis()
        +get_extended_dupont_analysis()
        +get_enterprise_value_breakdown()
        +get_weighted_average_cost_of_capital()
        +get_intrinsic_valuation()
        +get_gorden_growth_model()
        +get_altman_z_score()
        +get_piotroski_score()
    }
    
    class dupont_model {
        +get_dupont_analysis()
        +get_extended_dupont_analysis()
    }
    
    class enterprise_model {
        +get_enterprise_value_breakdown()
    }
    
    class altman_model {
        +get_altman_z_score()
        +get_working_capital_to_total_assets_ratio()
    }
    
    class intrinsic_model {
        +get_intrinsic_value()
        +get_gorden_growth_model()
    }
    
    class wacc_model {
        +get_weighted_average_cost_of_capital()
    }
    
    Models --> dupont_model : uses
    Models --> enterprise_model : uses
    Models --> altman_model : uses
    Models --> intrinsic_model : uses
    Models --> wacc_model : uses
```
Sources: [financetoolkit/models/models_controller.py:37-130](), [financetoolkit/models/intrinsic_model.py:13-114]()

## Core Controller Class

The `Models` class serves as the central controller for all financial models. It is initialized with financial statement data and provides methods to perform various financial analyses.

### Initialization

The controller requires several data inputs to function properly:

```python
def __init__(
    self,
    tickers: str | list[str],
    historical_data: pd.DataFrame,
    risk_free_rate_data: pd.DataFrame,
    balance: pd.DataFrame,
    income: pd.DataFrame,
    cash: pd.DataFrame,
    quarterly: bool = False,
    rounding: int | None = 4,
    start_date: str | None = None,
    end_date: str | None = None,
)
```

These inputs include company ticker symbols, historical price data, risk-free rate data, and full financial statements [financetoolkit/models/models_controller.py:45-57]().

## Sub-Modules and Analysis Categories

### DuPont Analysis
The DuPont analysis breaks down Return on Equity (ROE) into component ratios. The toolkit supports both the 3-factor standard model and the 5-factor extended model [financetoolkit/models/models_controller.py:132-336]().
For details, see [DuPont Analysis](#4.1).

### Valuation Models
This category covers intrinsic valuation methods, including:
*   **Discounted Cash Flow (DCF):** Estimating value based on projected future cash flows [financetoolkit/models/intrinsic_model.py:13-62]().
*   **WACC:** Calculating the weighted average cost of capital, utilizing Beta from the performance module [financetoolkit/models/models_controller.py:24](), [financetoolkit/models/models_controller.py:447-605]().
*   **Gordon Growth Model:** Valuing stocks based on constant dividend growth [financetoolkit/models/intrinsic_model.py:114-154]().
*   **Sustainable Growth:** Determining the maximum growth rate without external financing [financetoolkit/models/growth_model.py:63-92]().

For details, see [Valuation Models](#4.2).

### Financial Health Scoring
The toolkit provides over 8 models for predicting bankruptcy and assessing financial strength:
*   **Altman Z-Score:** Solvency and bankruptcy likelihood [financetoolkit/models/altman_model.py:141-175]().
*   **Piotroski F-Score:** Financial strength assessment using 9 criteria [financetoolkit/models/piotroski_model.py:15-166]().
*   **Beneish M-Score:** Detection of potential earnings manipulation [financetoolkit/models/models_controller.py:9]().
*   **Other Scores:** Includes Ohlson O-Score, Springate, Zmijewski, Fulmer, and Grover [financetoolkit/models/models_controller.py:7-22]().

For details, see [Financial Health Scoring](#4.3).

## Data Flow

The following diagram illustrates how data flows through the Models module:

```mermaid
flowchart TD
    subgraph "Input Data"
        FD["Financial Statements Data"]
        HD["Historical Market Data"]
        RFR["Risk-Free Rate Data"]
    end
    
    subgraph "Models Controller"
        MC["Models Class (models_controller.py)"]
    end
    
    subgraph "Model Implementations"
        DM["dupont_model.py"]
        EVM["enterprise_model.py"]
        WACCM["wacc_model.py"]
        IVM["intrinsic_model.py"]
        AZM["altman_model.py"]
        PM["piotroski_model.py"]
    end
    
    subgraph "Outputs"
        DA["DuPont Analysis"]
        EVB["Enterprise Value Breakdown"]
        WACC["WACC Result"]
        IV["Intrinsic Value"]
        AZ["Altman Z-Score"]
        PS["Piotroski Score"]
    end
    
    FD --> MC
    HD --> MC
    RFR --> MC
    
    MC --> DM
    MC --> EVM
    MC --> WACCM
    MC --> IVM
    MC --> AZM
    MC --> PM
    
    DM --> DA
    EVM --> EVB
    WACCM --> WACC
    IVM --> IV
    AZM --> AZ
    PM --> PS
```
Sources: [financetoolkit/models/models_controller.py:32-130](), [financetoolkit/models/intrinsic_model.py:13-111]()

## Integration with Other Modules

The Models module integrates with several other modules:
*   **Ratios Module:** Used for component calculations in DuPont and Scoring models [financetoolkit/models/models_controller.py:25]().
*   **Performance Module:** Provides `get_beta` for WACC and CAPM-related calculations [financetoolkit/models/models_controller.py:24]().
*   **Statistics Helpers:** Used for `calculate_growth` and `finalize_dataset` to ensure consistent output formatting [financetoolkit/models/models_controller.py:28-32]().

Sources: [financetoolkit/models/models_controller.py:7-32]()

---

# Page: DuPont Analysis

# DuPont Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/dupont_model.py](financetoolkit/models/dupont_model.py)
- [financetoolkit/models/enterprise_model.py](financetoolkit/models/enterprise_model.py)
- [financetoolkit/models/fulmer_model.py](financetoolkit/models/fulmer_model.py)
- [financetoolkit/models/ohlson_model.py](financetoolkit/models/ohlson_model.py)
- [tests/models/csv/test_intrinsic_model/test_get_intrinsic_value.csv](tests/models/csv/test_intrinsic_model/test_get_intrinsic_value.csv)
- [tests/models/csv/test_models_controller/test_get_beneish_m_score_1.csv](tests/models/csv/test_models_controller/test_get_beneish_m_score_1.csv)
- [tests/models/csv/test_models_controller/test_get_dupont_analysis_1.csv](tests/models/csv/test_models_controller/test_get_dupont_analysis_1.csv)
- [tests/models/csv/test_models_controller/test_get_extended_dupont_analysis.csv](tests/models/csv/test_models_controller/test_get_extended_dupont_analysis.csv)
- [tests/models/csv/test_models_controller/test_get_extended_dupont_analysis_1.csv](tests/models/csv/test_models_controller/test_get_extended_dupont_analysis_1.csv)
- [tests/models/csv/test_models_controller/test_get_extended_dupont_analysis_2.csv](tests/models/csv/test_models_controller/test_get_extended_dupont_analysis_2.csv)
- [tests/models/csv/test_models_controller/test_get_market_value_added.csv](tests/models/csv/test_models_controller/test_get_market_value_added.csv)
- [tests/models/csv/test_models_controller/test_get_ohlson_o_score_1.csv](tests/models/csv/test_models_controller/test_get_ohlson_o_score_1.csv)

</details>



## Purpose and Scope

This document describes the DuPont Analysis implementation in the `FinanceToolkit`. The DuPont Analysis is a financial framework that breaks down Return on Equity (ROE) into component ratios to identify the drivers of a company's financial performance. The toolkit provides both standard (three-factor) and Extended (five-factor) DuPont Analysis capabilities through the `Models` module.

For information about other financial models such as Discounted Cash Flow (DCF) or Altman Z-Score, see [4.2 Valuation Models]().

## Overview of DuPont Analysis

DuPont Analysis decomposes ROE into multiple financial ratios. This decomposition helps analysts understand whether a company's ROE is driven by high profit margins, efficient asset use, or high financial leverage.

### DuPont Analysis Concept to Code Mapping

```mermaid
flowchart TD
    subgraph "Financial Concept Space"
        ROE["Return on Equity (ROE)"]
        PM["Profitability (Margins)"]
        EFF["Efficiency (Turnover)"]
        LEV["Solvency (Leverage)"]
    end

    subgraph "Code Entity Space (dupont_model.py)"
        GDA["get_dupont_analysis()"]
        GEDA["get_extended_dupont_analysis()"]
        
        subgraph "Ratio Models (financetoolkit.ratios)"
            PM_MOD["profitability_model"]
            EF_MOD["efficiency_model"]
            SL_MOD["solvency_model"]
        end
    end

    ROE --- GDA
    ROE --- GEDA
    PM --- PM_MOD
    EFF --- EF_MOD
    LEV --- SL_MOD
    
    GDA --> PM_MOD
    GDA --> EF_MOD
    GDA --> SL_MOD
```

Sources: [financetoolkit/models/dupont_model.py:1-76](), [financetoolkit/models/dupont_model.py:78-176]()

## Components of DuPont Analysis

### Standard DuPont Analysis (Three-Factor)

The standard DuPont Analysis breaks down ROE into three key components by calling `profitability_model`, `efficiency_model`, and `solvency_model` functions [financetoolkit/models/dupont_model.py:44-55]().

| Component | Formula | Source Function |
|-----------|---------|-----------------|
| **Net Profit Margin** | Net Income / Total Revenue | `profitability_model.get_net_profit_margin` [financetoolkit/models/dupont_model.py:45]() |
| **Asset Turnover** | Total Revenue / Avg. Total Assets | `efficiency_model.get_asset_turnover_ratio` [financetoolkit/models/dupont_model.py:48-50]() |
| **Equity Multiplier** | Avg. Total Assets / Avg. Total Equity | `solvency_model.get_equity_multiplier` [financetoolkit/models/dupont_model.py:53-55]() |
| **Return on Equity** | Margin * Turnover * Multiplier | Calculated in `get_dupont_analysis` [financetoolkit/models/dupont_model.py:58]() |

Sources: [financetoolkit/models/dupont_model.py:10-76]()

### Extended DuPont Analysis (Five-Factor)

The extended decomposition splits the Net Profit Margin into three distinct components to isolate the effects of taxation, debt financing, and operating performance [financetoolkit/models/dupont_model.py:89-91]().

| Component | Formula | Source Function |
|-----------|---------|-----------------|
| **Interest Burden** | Income Before Tax / Operating Income | `profitability_model.get_interest_burden_ratio` [financetoolkit/models/dupont_model.py:126-128]() |
| **Tax Burden** | Net Income / Income Before Tax | `profitability_model.get_tax_burden_ratio` [financetoolkit/models/dupont_model.py:131-133]() |
| **Operating Margin** | Operating Income / Total Revenue | `profitability_model.get_operating_margin` [financetoolkit/models/dupont_model.py:136-138]() |
| **Asset Turnover** | Total Revenue / Avg. Total Assets | `efficiency_model.get_asset_turnover_ratio` [financetoolkit/models/dupont_model.py:141-143]() |
| **Equity Multiplier** | Avg. Total Assets / Avg. Total Equity | `solvency_model.get_equity_multiplier` [financetoolkit/models/dupont_model.py:146-148]() |

The product of these five factors resolves exactly to `Net Income / Average Total Equity` [financetoolkit/models/dupont_model.py:119-121]().

Sources: [financetoolkit/models/dupont_model.py:78-176]()

## Implementation and Data Flow

The `dupont_model.py` functions are designed to be functional and stateless, accepting `pd.Series` or `pd.DataFrame` objects. The `Models` controller in the main toolkit handles the orchestration of these functions.

### Internal Data Flow Diagram

```mermaid
sequenceDiagram
    participant Controller as Toolkit.models
    participant Dupont as dupont_model.py
    participant Ratios as ratios.profitability_model

    Controller->>Dupont: get_extended_dupont_analysis(operating_income, net_income, ...)
    
    Dupont->>Ratios: get_interest_burden_ratio(EBT, EBIT)
    Ratios-->>Dupont: interest_burden_ratio
    
    Dupont->>Ratios: get_tax_burden_ratio(NetIncome, EBT)
    Ratios-->>Dupont: tax_burden_ratio
    
    Dupont->>Ratios: get_operating_margin(EBIT, Revenue)
    Ratios-->>Dupont: operating_profit_margin
    
    Note over Dupont: Multiply all 5 factors to get ROE
    
    Dupont-->>Controller: pd.DataFrame(components)
```

Sources: [financetoolkit/models/dupont_model.py:125-176]()

## Technical Details

### Handling Multi-Ticker Data
Both `get_dupont_analysis` and `get_extended_dupont_analysis` handle multi-index DataFrames (e.g., when analyzing multiple companies like AAPL and MSFT). If the result is a DataFrame, the code performs a `swaplevel` and `sort_index` to ensure the output is organized by ticker then by metric [financetoolkit/models/dupont_model.py:68-73](), [financetoolkit/models/dupont_model.py:169-174]().

### Averaging Logic
The DuPont model requires "Average Total Assets" and "Average Total Equity". The toolkit controller typically prepares these by taking the average of the beginning and end-of-period values (often implemented via a 2-period rolling mean in the calling `Models` class) before passing them to the model functions [financetoolkit/models/dupont_model.py:31-34]().

### Related Models
The DuPont analysis logic shares similarities with the `Enterprise Value` breakdown, which also aggregates multiple sub-components (Share Price, Market Cap, Debt, etc.) into a single dictionary and then converts it to a formatted DataFrame [financetoolkit/models/enterprise_model.py:58-75]().

Sources: [financetoolkit/models/dupont_model.py:1-176](), [financetoolkit/models/enterprise_model.py:10-75]()

---

# Page: Valuation Models

# Valuation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/altman_model.py](financetoolkit/models/altman_model.py)
- [financetoolkit/models/grover_model.py](financetoolkit/models/grover_model.py)
- [financetoolkit/models/growth_model.py](financetoolkit/models/growth_model.py)
- [financetoolkit/models/intrinsic_model.py](financetoolkit/models/intrinsic_model.py)
- [financetoolkit/models/piotroski_model.py](financetoolkit/models/piotroski_model.py)
- [financetoolkit/models/wacc_model.py](financetoolkit/models/wacc_model.py)
- [tests/models/csv/test_models_controller/test_get_altman_z_score_1.csv](tests/models/csv/test_models_controller/test_get_altman_z_score_1.csv)
- [tests/models/csv/test_models_controller/test_get_altman_z_score_2.csv](tests/models/csv/test_models_controller/test_get_altman_z_score_2.csv)
- [tests/models/csv/test_models_controller/test_get_economic_value_added_1.csv](tests/models/csv/test_models_controller/test_get_economic_value_added_1.csv)
- [tests/models/csv/test_models_controller/test_get_enterprise_value_breakdown_1.csv](tests/models/csv/test_models_controller/test_get_enterprise_value_breakdown_1.csv)
- [tests/models/csv/test_models_controller/test_get_enterprise_value_breakdown_2.csv](tests/models/csv/test_models_controller/test_get_enterprise_value_breakdown_2.csv)
- [tests/models/csv/test_models_controller/test_get_gorden_growth_model.csv](tests/models/csv/test_models_controller/test_get_gorden_growth_model.csv)
- [tests/models/csv/test_models_controller/test_get_gorden_growth_model_1.csv](tests/models/csv/test_models_controller/test_get_gorden_growth_model_1.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv)
- [tests/models/csv/test_models_controller/test_get_market_value_added_1.csv](tests/models/csv/test_models_controller/test_get_market_value_added_1.csv)
- [tests/models/csv/test_models_controller/test_get_piotroski_score.csv](tests/models/csv/test_models_controller/test_get_piotroski_score.csv)
- [tests/models/csv/test_models_controller/test_get_residual_income_1.csv](tests/models/csv/test_models_controller/test_get_residual_income_1.csv)
- [tests/models/csv/test_models_controller/test_get_tobins_q_ratio_1.csv](tests/models/csv/test_models_controller/test_get_tobins_q_ratio_1.csv)
- [tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital_1.csv](tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital_1.csv)
- [tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital_2.csv](tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital_2.csv)
- [tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv](tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv)
- [tests/performance/test_performance_model.py](tests/performance/test_performance_model.py)

</details>



## Overview

The Valuation Models module in the `FinanceToolkit` provides technical implementations for estimating a company's intrinsic worth and assessing financial stability. This page documents the Discounted Cash Flow (DCF) model, Enterprise Value (EV) breakdowns, Weighted Average Cost of Capital (WACC) calculations, and growth rate assessments. These models leverage data from the core controller, including historical prices, financial statements, and performance metrics like Beta.

## Models Module Architecture

The models are orchestrated by the `Models` controller, which acts as a bridge between the raw financial data and specific mathematical implementations.

```mermaid
graph TD
    subgraph "Models Module"
        ModelsController["Models Controller\n(models_controller.py)"]
        
        ModelsController --> IntrinsicModel["Intrinsic Model\n(intrinsic_model.py)"]
        ModelsController --> WACCModel["WACC Model\n(wacc_model.py)"]
        ModelsController --> GrowthModel["Growth Model\n(growth_model.py)"]
        ModelsController --> AltmanModel["Altman Model\n(altman_model.py)"]
        ModelsController --> PiotroskiModel["Piotroski Model\n(piotroski_model.py)"]
    end
    
    subgraph "Logic Dependencies"
        Performance["Performance Module\n(Beta/CAPM)"] --> WACCModel
        Ratios["Ratios Module\n(ROE/ROA)"] --> GrowthModel
        Ratios --> PiotroskiModel
    end
    
    User["User"] --> ModelsController
```

Sources: [financetoolkit/models/models_controller.py:1-24](), [financetoolkit/models/wacc_model.py:8-10](), [financetoolkit/models/piotroski_model.py:7-12]()

## Discounted Cash Flow (DCF) Valuation

The DCF model estimates intrinsic value by projecting a base cash flow (typically Free Cash Flow) forward, discounting those projections, and adding a discounted terminal value.

### Implementation Logic

The function `get_intrinsic_value` in `intrinsic_model.py` implements the core math. It projects cash flows for a defined number of periods (defaulting to 5) using a constant growth rate.

1.  **Cash Flow Projection**: $CF_{t} = CF_{t-1} * (1 + g)$ [financetoolkit/models/intrinsic_model.py:66-71]()
2.  **Terminal Value**: $TV = \frac{CF_{last} * (1 + g_{p})}{WACC - g_{p}}$ [financetoolkit/models/intrinsic_model.py:74-78]()
3.  **Present Value**: All projected flows and the terminal value are discounted by $(1 + WACC)^{t}$ [financetoolkit/models/intrinsic_model.py:81-89]()
4.  **Enterprise to Equity**: $EquityValue = EnterpriseValue + Cash - TotalDebt$ [financetoolkit/models/intrinsic_model.py:95]()
5.  **Per Share**: $IntrinsicValue = \frac{EquityValue}{SharesOutstanding}$ [financetoolkit/models/intrinsic_model.py:98]()

### Gordon Growth Model
A simplified variant, the Gordon Growth Model (GGM), is also available for dividend-paying stocks. It calculates value as $\frac{D_{0} * (1 + g)}{r - g}$ [financetoolkit/models/intrinsic_model.py:114-154]().

Sources: [financetoolkit/models/intrinsic_model.py:13-111](), [financetoolkit/models/intrinsic_model.py:114-154]()

## Weighted Average Cost of Capital (WACC)

WACC serves as the discount rate ($r$) for valuation models. It blends the Cost of Equity and the after-tax Cost of Debt.

### WACC Component Flow

```mermaid
flowchart TD
    subgraph "Cost of Equity (Re)"
        RF["Risk Free Rate"]
        Beta["Beta (from performance_model)"]
        MR["Market Return"]
        Re["get_cost_of_equity"]
    end

    subgraph "Cost of Debt (Rd)"
        IE["Interest Expense"]
        TD["Total Debt"]
        Rd["get_cost_of_debt"]
    end

    subgraph "Weights & Tax"
        MC["Market Cap (valuation_model)"]
        Tax["Effective Tax Rate"]
    end

    Re --> WACC["get_weighted_average_cost_of_capital"]
    Rd --> WACC
    MC --> WACC
    TD --> WACC
    Tax --> WACC
```

### Technical Details
*   **Cost of Equity**: Calculated using the Capital Asset Pricing Model (CAPM) via `performance_model.get_capital_asset_pricing_model` [financetoolkit/models/wacc_model.py:17-48]().
*   **Cost of Debt**: Calculated as $\frac{InterestExpense}{TotalDebt}$. If debt is zero, the cost is adjusted to 0 to avoid division errors [financetoolkit/models/wacc_model.py:51-72](), [financetoolkit/models/wacc_model.py:146-152]().
*   **Corporate Tax Rate**: Derived from the income statement as $\frac{IncomeTaxExpense}{IncomeBeforeTax}$ via `profitability_model.get_effective_tax_rate` [financetoolkit/models/wacc_model.py:155-157]().

Sources: [financetoolkit/models/wacc_model.py:75-173](), [financetoolkit/models/wacc_model.py:17-48](), [financetoolkit/models/wacc_model.py:51-72]()

## Growth Rates and Opportunities

The toolkit provides models to assess how much of a company's value is derived from future growth versus current earnings.

### Sustainable and Internal Growth
*   **Sustainable Growth Rate (SGR)**: The maximum growth rate achievable without increasing financial leverage. Calculated as $ROE * RetentionRatio$ [financetoolkit/models/growth_model.py:63-92]().
*   **Internal Growth Rate (IGR)**: The maximum growth rate using only retained earnings (no external debt or equity). Calculated as $\frac{ROA * RetentionRatio}{1 - (ROA * RetentionRatio)}$ [financetoolkit/models/growth_model.py:95-127]().

### Present Value of Growth Opportunities (PVGO)
PVGO decomposes the stock price into the value of assets-in-place and the value of future growth.
*   **Formula**: $Price - \frac{EPS}{WACC}$ [financetoolkit/models/growth_model.py:27]().
*   **Note**: The implementation uses WACC as the discount rate for the no-growth component as a practical simplification, though textbook models often use the cost of equity [financetoolkit/models/growth_model.py:40-50]().

Sources: [financetoolkit/models/growth_model.py:10-60](), [financetoolkit/models/growth_model.py:63-92](), [financetoolkit/models/growth_model.py:95-127]()

## Financial Health Scoring

The module includes scoring models to detect bankruptcy risk and earnings quality.

### Altman Z-Score
Predicts bankruptcy risk using five weighted ratios:
1.  Working Capital / Total Assets (1.2)
2.  Retained Earnings / Total Assets (1.4)
3.  EBIT / Total Assets (3.3)
4.  Market Value of Equity / Total Liabilities (0.6)
5.  Sales / Total Assets (1.0)

Sources: [financetoolkit/models/altman_model.py:141-182]()

### Piotroski F-Score
A 9-point scale assessing profitability, leverage, and operating efficiency. It uses binary criteria (0 or 1) based on year-over-year improvements in metrics like ROA, Operating Cash Flow, and Asset Turnover [financetoolkit/models/piotroski_model.py:15-166]().

Sources: [financetoolkit/models/piotroski_model.py:15-166](), [tests/models/csv/test_models_controller/test_get_piotroski_score.csv:1-21]()

---

# Page: Financial Health Scoring

# Financial Health Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/altman_model.py](financetoolkit/models/altman_model.py)
- [financetoolkit/models/beneish_model.py](financetoolkit/models/beneish_model.py)
- [financetoolkit/models/dupont_model.py](financetoolkit/models/dupont_model.py)
- [financetoolkit/models/enterprise_model.py](financetoolkit/models/enterprise_model.py)
- [financetoolkit/models/eva_model.py](financetoolkit/models/eva_model.py)
- [financetoolkit/models/fulmer_model.py](financetoolkit/models/fulmer_model.py)
- [financetoolkit/models/grover_model.py](financetoolkit/models/grover_model.py)
- [financetoolkit/models/growth_model.py](financetoolkit/models/growth_model.py)
- [financetoolkit/models/intrinsic_model.py](financetoolkit/models/intrinsic_model.py)
- [financetoolkit/models/ohlson_model.py](financetoolkit/models/ohlson_model.py)
- [financetoolkit/models/piotroski_model.py](financetoolkit/models/piotroski_model.py)
- [financetoolkit/models/springate_model.py](financetoolkit/models/springate_model.py)
- [financetoolkit/models/wacc_model.py](financetoolkit/models/wacc_model.py)
- [financetoolkit/models/zmijewski_model.py](financetoolkit/models/zmijewski_model.py)
- [tests/models/csv/test_enterprise_model/test_get_tobins_q_ratio.csv](tests/models/csv/test_enterprise_model/test_get_tobins_q_ratio.csv)
- [tests/models/csv/test_eva_model/test_get_market_value_added.csv](tests/models/csv/test_eva_model/test_get_market_value_added.csv)
- [tests/models/csv/test_intrinsic_model/test_get_intrinsic_value.csv](tests/models/csv/test_intrinsic_model/test_get_intrinsic_value.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation.csv)
- [tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv](tests/models/csv/test_models_controller/test_get_intrinsic_valuation_1.csv)
- [tests/models/csv/test_models_controller/test_get_market_value_added.csv](tests/models/csv/test_models_controller/test_get_market_value_added.csv)
- [tests/models/csv/test_models_controller/test_get_ohlson_o_score_1.csv](tests/models/csv/test_models_controller/test_get_ohlson_o_score_1.csv)
- [tests/models/csv/test_models_controller/test_get_piotroski_score.csv](tests/models/csv/test_models_controller/test_get_piotroski_score.csv)
- [tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv](tests/performance/csv/test_performance_model/test_get_fama_and_french_model_single.csv)
- [tests/performance/test_performance_model.py](tests/performance/test_performance_model.py)

</details>



## Purpose and Scope

This document covers the financial health scoring models available in the FinanceToolkit's Models module. These models provide quantitative assessments of a company's financial stability, strength, and integrity:

- **Altman Z-Score**: Predicts bankruptcy likelihood using weighted financial ratios.
- **Piotroski F-Score**: Assesses financial strength across profitability, leverage, and operating efficiency.
- **Beneish M-Score**: Detects potential earnings manipulation.
- **Ohlson O-Score, Springate, Zmijewski, Fulmer, and Grover**: Additional probabilistic models for bankruptcy and distress prediction.

For information about valuation models (DCF, Enterprise Value, WACC), see [Valuation Models](#4.2). For DuPont analysis and ROE decomposition, see [DuPont Analysis](#4.1).

Both models are accessed through the `Models` class in [financetoolkit/models/models_controller.py:25-607]() and use underlying ratio calculations from the Ratios module (see [Financial Ratios Module](#3)).

---

## Architecture Overview

### Model Class Structure

```mermaid
graph TB
    subgraph "Controller Layer"
        MC["Models Controller<br/>models_controller.py:25-607"]
    end
    
    subgraph "Calculation Models"
        AM["altman_model.py"]
        PM["piotroski_model.py"]
        BM["beneish_model.py"]
        OM["ohlson_model.py"]
        GM["grover_model.py"]
    end
    
    subgraph "Data Dependencies"
        BS["Balance Sheet<br/>Total Assets, Liabilities<br/>Working Capital, Equity"]
        IS["Income Statement<br/>Net Income, Revenue<br/>EBIT, Operating Income"]
        CF["Cash Flow Statement<br/>Operating Cash Flow"]
        HP["Historical Prices<br/>Share Prices<br/>Market Capitalization"]
    end
    
    subgraph "Ratio Dependencies"
        RM["Ratios Module<br/>Profitability Ratios<br/>Liquidity Ratios<br/>Efficiency Ratios"]
    end
    
    MC -->|"get_altman_z_score()"| AM
    MC -->|"get_piotroski_score()"| PM
    MC -->|"get_beneish_m_score()"| BM
    MC -->|"get_ohlson_o_score()"| OM
    MC -->|"get_grover_score()"| GM
    
    AM --> BS
    AM --> IS
    AM --> HP
    
    PM --> BS
    PM --> IS
    PM --> CF
    PM --> RM
    
    style MC fill:#3b9cba
    style AM fill:#e8f4f8
    style PM fill:#e8f4f8
```

**Sources:** [financetoolkit/models/models_controller.py:1-607](), [financetoolkit/models/altman_model.py:1-183](), [financetoolkit/models/piotroski_model.py:1-350]()

### Method Call Flow

```mermaid
graph LR
    subgraph "User Interface"
        User["toolkit.models.get_altman_z_score()"]
        User2["toolkit.models.get_piotroski_score()"]
    end
    
    subgraph "Models Controller"
        AltmanMethod["get_altman_z_score()<br/>models_controller.py"]
        PiotroskiMethod["get_piotroski_score()<br/>models_controller.py"]
    end
    
    subgraph "Model Implementation"
        AltmanModel["altman_model.get_altman_z_score()"]
        PiotroskiModel["piotroski_model.get_piotroski_score()"]
    end
    
    User --> AltmanMethod
    User2 --> PiotroskiMethod
    
    AltmanMethod --> AltmanModel
    PiotroskiMethod --> PiotroskiModel
    
    AltmanModel -->|"Weighted Sum"| Score1["Z-Score"]
    PiotroskiModel -->|"Binary Sum"| Score2["F-Score (0-9)"]
```

**Sources:** [financetoolkit/models/models_controller.py:25-607](), [financetoolkit/models/altman_model.py:141-182](), [financetoolkit/models/piotroski_model.py:304-350]()

---

## Altman Z-Score

### Overview
The Altman Z-Score is a bankruptcy prediction model that combines five weighted financial ratios to predict the probability of financial distress within two years [financetoolkit/models/altman_model.py:153-155]().

### Component Ratios
| Component | Weight | Formula | Purpose |
|-----------|--------|---------|---------|
| **X1** | 1.2 | `Working Capital / Total Assets` [financetoolkit/models/altman_model.py:8-33]() | Liquidity |
| **X2** | 1.4 | `Retained Earnings / Total Assets` [financetoolkit/models/altman_model.py:36-60]() | Cumulative Profitability |
| **X3** | 3.3 | `EBIT / Total Assets` [financetoolkit/models/altman_model.py:63-86]() | Operating Efficiency |
| **X4** | 0.6 | `Market Value of Equity / Total Liabilities` [financetoolkit/models/altman_model.py:89-112]() | Solvency |
| **X5** | 1.0 | `Sales / Total Assets` [financetoolkit/models/altman_model.py:115-138]() | Asset Turnover |

**Sources:** [financetoolkit/models/altman_model.py:141-182]()

---

## Piotroski F-Score

### Overview
The Piotroski F-Score identifies financially strong companies using nine binary criteria across profitability, leverage/liquidity, and operating efficiency [financetoolkit/models/piotroski_model.py:304-315]().

### Scoring Framework
- **Profitability Signals**: Positive ROA [financetoolkit/models/piotroski_model.py:15-51](), Positive CFO [financetoolkit/models/piotroski_model.py:54-78](), Change in ROA > 0 [financetoolkit/models/piotroski_model.py:80-117](), and Accruals (CFO > ROA) [financetoolkit/models/piotroski_model.py:120-167]().
- **Leverage/Liquidity Signals**: Decreasing Leverage [financetoolkit/models/piotroski_model.py:169-206](), Increasing Current Ratio [financetoolkit/models/piotroski_model.py:209-239](), and No New Equity [financetoolkit/models/piotroski_model.py:242-270]().
- **Efficiency Signals**: Increasing Gross Margin [financetoolkit/models/piotroski_model.py:273-301]() and Increasing Asset Turnover [financetoolkit/models/piotroski_model.py:304-332]().

**Sources:** [financetoolkit/models/piotroski_model.py:1-350]()

---

## Additional Scoring Models

### Beneish M-Score
Used to detect earnings manipulation. It uses eight indices (DSRI, GMI, AQI, SGI, DEPI, SGAI, TATA, LVGI) to determine if a company is likely a "manipulator" [financetoolkit/models/beneish_model.py:1-250]().

### Ohlson O-Score
A probabilistic model for bankruptcy prediction that uses a logistic regression approach. It is generally considered more robust for modern financial data than the Altman Z-Score [financetoolkit/models/ohlson_model.py:1-150]().

### Grover Score
Developed by Jeffrey Grover, this model re-estimates coefficients of a reduced-form Altman Z-Score and adds a Return on Assets term [financetoolkit/models/grover_model.py:92-134]().
- **Formula**: `1.65 * (WC/TA) + 3.404 * (EBIT/TA) - 0.016 * (NI/TA) + 0.057` [financetoolkit/models/grover_model.py:144-149]().
- **Threshold**: A score of -0.02 or lower indicates high likelihood of bankruptcy [financetoolkit/models/grover_model.py:121-123]().

### Other Distress Models
- **Springate Score**: Uses four ratios (WC/TA, EBIT/TA, EBT/CL, Sales/TA) to predict failure [financetoolkit/models/springate_model.py:1-100]().
- **Zmijewski Score**: Uses probit analysis focusing on Net Income, Total Assets, Total Liabilities, and Liquidity [financetoolkit/models/zmijewski_model.py:1-100]().
- **Fulmer H-Score**: Uses nine ratios to determine financial stability [financetoolkit/models/fulmer_model.py:1-120]().

**Sources:** [financetoolkit/models/grover_model.py:1-149](), [financetoolkit/models/ohlson_model.py:1-150]()

---

## Implementation Details

### Intrinsic Value & Growth
The module also includes valuation-specific scores:
- **Intrinsic Value (DCF)**: Calculated in `get_intrinsic_value` by projecting cash flows, calculating terminal value, and discounting back to present value [financetoolkit/models/intrinsic_model.py:13-111]().
- **Sustainable Growth Rate (SGR)**: `ROE * Retention Ratio` [financetoolkit/models/growth_model.py:63-92]().
- **Internal Growth Rate (IGR)**: Growth possible using only retained earnings without external debt [financetoolkit/models/growth_model.py:95-127]().

### WACC Integration
Many scores (like EVA or DCF) depend on the **Weighted Average Cost of Capital (WACC)**, calculated by weighting the Cost of Equity (CAPM-based) and Cost of Debt (Interest/Debt) [financetoolkit/models/wacc_model.py:75-163]().

**Sources:** [financetoolkit/models/intrinsic_model.py:1-111](), [financetoolkit/models/growth_model.py:63-127](), [financetoolkit/models/wacc_model.py:75-163]()

---

# Page: Options Analysis Module

# Options Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/helpers.py](financetoolkit/options/helpers.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/options_model.py](financetoolkit/options/options_model.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [tests/datasets/treasury_data.pickle](tests/datasets/treasury_data.pickle)
- [tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital.csv](tests/models/csv/test_models_controller/test_get_weighted_average_cost_of_capital.csv)
- [tests/models/test_models_controller.py](tests/models/test_models_controller.py)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [tests/options/test_options_controller.py](tests/options/test_options_controller.py)
- [tests/portfolio/test_portfolio_controller.py](tests/portfolio/test_portfolio_controller.py)
- [tests/ratios/test_ratios_controller.py](tests/ratios/test_ratios_controller.py)
- [tests/test_toolkit_controller.py](tests/test_toolkit_controller.py)

</details>



The Options Analysis Module provides comprehensive tools for options pricing, Greeks calculation, and volatility surface analysis. This module enables users to perform theoretical options pricing using models like Black-Scholes and Binomial Trees, calculate over 18 different Greeks (including first, second, and third-order sensitivities), analyze market option chains, and calibrate Stochastic Volatility Inspired (SVI) volatility surfaces.

## Module Architecture

The Options module follows a controller-model architecture where the main `Options` class orchestrates specialized models for pricing, sensitivities, and surface calibration.

### Options Module Structure

```mermaid
graph TD
    A["Options Controller (options_controller.py)"] --> B["Black-Scholes (black_scholes_model.py)"]
    A --> C["Binomial Trees (binomial_trees_model.py)"]
    A --> D["Greeks (greeks_model.py)"]
    A --> E["SVI Surface (svi_model.py)"]
    A --> F["Exotics (exotics_model.py)"]
    
    B --> G["European Pricing"]
    B --> H["Implied Volatility (brentq)"]
    
    C --> I["American/European Trees"]
    C --> J["Recombining Nodes"]
    
    D --> K["1st Order (Delta, Vega, ...)"]
    D --> L["2nd Order (Gamma, Vanna, ...)"]
    D --> M["3rd Order (Speed, Color, ...)"]
    
    E --> N["Total Variance Calibration"]
    E --> O["Arbitrage Checks"]
    
    F --> P["Barrier Options"]
```

Sources: [financetoolkit/options/options_controller.py:10-23](), [financetoolkit/options/options_controller.py:35-40]()

### Integration with FinanceToolkit

The `Options` module is initialized within the main `Toolkit` controller, utilizing historical price data for volatility estimation and treasury data for risk-free rates.

```mermaid
flowchart LR
    subgraph Core ["financetoolkit/toolkit_controller.py"]
        T["Toolkit Class"]
    end

    subgraph OptionsSubsystem ["financetoolkit/options/"]
        OC["Options Controller"]
        BSM["black_scholes_model"]
        BTM["binomial_trees_model"]
        GM["greeks_model"]
        SVIM["svi_model"]
    end

    T -- "initializes" --> OC
    OC -- "uses" --> BSM
    OC -- "uses" --> BTM
    OC -- "uses" --> GM
    OC -- "uses" --> SVIM
```

Sources: [financetoolkit/options/options_controller.py:42-52](), [financetoolkit/options/options_controller.py:108-115]()

## Sub-Topic Overview

### 1. Black-Scholes and Pricing Models
The module implements the standard Black-Scholes-Merton formula for European options, including the calculation of $d_1$ and $d_2$. It also provides support for exotic options like Barrier options (Down-and-Out, Up-and-In, etc.) using the Reiner & Rubinstein (1991) closed-form formulas.

For details, see [Black-Scholes Model](#5.1).

Sources: [financetoolkit/options/black_scholes_model.py:92-133](), [financetoolkit/options/exotics_model.py:125-186]()

### 2. Greeks and Sensitivities
The toolkit calculates a comprehensive suite of 18+ Greeks. This includes first-order Greeks (Delta, Vega, Theta, Rho, Epsilon, Lambda), second-order Greeks (Gamma, Vanna, Charm, Vomma, Vera, Veta), and third-order Greeks (Speed, Zomma, Color, Ultima). These are derived from the Black-Scholes model to measure sensitivity to price, time, volatility, and interest rates.

For details, see [Greeks and Sensitivities](#5.2).

Sources: [financetoolkit/options/greeks_model.py:11-50](), [financetoolkit/options/greeks_model.py:148-177](), [financetoolkit/options/greeks_model.py:483-520]()

### 3. Binomial Trees, SVI Surface, and Implied Volatility
For American options, the module utilizes a Binomial Tree model that accounts for early exercise. It also features advanced volatility analysis, including:
* **Implied Volatility**: Numerical extraction from market prices using the Brent solver.
* **SVI Volatility Surface**: Calibration of the Stochastic Volatility Inspired (SVI) model to market total-variance observations, ensuring arbitrage-free parameterization.

For details, see [Binomial Trees, SVI Surface, and Implied Volatility](#5.3).

Sources: [financetoolkit/options/binomial_trees_model.py:198-225](), [financetoolkit/options/black_scholes_model.py:136-173](), [financetoolkit/options/svi_model.py:96-129]()

## Usage Summary

The module is typically accessed via the `toolkit.options` property. It supports both single-ticker analysis and bulk collection of metrics across option chains.

| Method | Description | Source |
|:---|:---|:---|
| `get_black_scholes_model` | Calculates theoretical European option prices. | [options_controller.py:221]() |
| `collect_all_greeks` | Returns a DataFrame with 18+ Greeks for the specified strikes. | [options_controller.py:1162]() |
| `get_binomial_model` | Prices options using Cox-Ross-Rubinstein binomial trees. | [options_controller.py:573]() |
| `get_implied_volatility` | Solves for $\sigma$ given a market price. | [options_controller.py:391]() |
| `get_option_chains` | Retrieves live Call/Put data from Yahoo Finance. | [options_model.py:46]() |

Sources: [financetoolkit/options/options_controller.py:68-76](), [financetoolkit/options/options_model.py:85-112]()

---

# Page: Black-Scholes Model

# Black-Scholes Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [tests/options/csv/test_options_controller/test_collect_first_order_greeks.csv](tests/options/csv/test_options_controller/test_collect_first_order_greeks.csv)
- [tests/options/csv/test_options_controller/test_collect_first_order_greeks_1.csv](tests/options/csv/test_options_controller/test_collect_first_order_greeks_1.csv)
- [tests/options/csv/test_options_controller/test_collect_third_order_greeks.csv](tests/options/csv/test_options_controller/test_collect_third_order_greeks.csv)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [tests/options/csv/test_options_controller/test_get_black_scholes_model.csv](tests/options/csv/test_options_controller/test_get_black_scholes_model.csv)
- [tests/options/csv/test_options_controller/test_get_black_scholes_model_1.csv](tests/options/csv/test_options_controller/test_get_black_scholes_model_1.csv)
- [tests/options/csv/test_options_controller/test_get_charm_1.csv](tests/options/csv/test_options_controller/test_get_charm_1.csv)
- [tests/options/csv/test_options_controller/test_get_color.csv](tests/options/csv/test_options_controller/test_get_color.csv)

</details>



## Purpose and Scope

This document covers the Black-Scholes Model implementation in the `FinanceToolkit`, a mathematical model for pricing European-style options. The Black-Scholes formula calculates the theoretical value of call and put options based on the current stock price, strike price, time to expiration, risk-free rate, volatility, and dividend yield.

Beyond the standard model, this implementation includes:
*   **Black-Scholes-Merton**: Adjustments for continuous dividend yields.
*   **Garman-Kohlhagen**: Adaptation for Foreign Exchange (FX) options using foreign interest rates.
*   **Bjerksund-Stensland**: Approximation for American options.
*   **Implied Volatility Extraction**: Numerical solvers for extracting volatility from market prices.

Sources: [financetoolkit/options/black_scholes_model.py:1-135](), [financetoolkit/options/options_controller.py:35-40]()

---

## Mathematical Foundation

The Black-Scholes Model is built on two intermediate calculations ($d_1$ and $d_2$) that are used to determine option prices through cumulative normal distribution functions.

### Core Formulas

| Variable | Formula | Description |
|----------|---------|-------------|
| **d1** | $\frac{\ln(S/K) + (r - q + \sigma^2/2) \cdot t}{\sigma \cdot \sqrt{t}}$ | Measures the probability of the option expiring in-the-money |
| **d2** | $d_1 - \sigma \cdot \sqrt{t}$ | Adjusted probability measure for discounting |
| **Call Price** | $S \cdot e^{-q \cdot t} \cdot N(d_1) - K \cdot e^{-r \cdot t} \cdot N(d_2)$ | Theoretical call option value |
| **Put Price** | $K \cdot e^{-r \cdot t} \cdot N(-d_2) - S \cdot e^{-q \cdot t} \cdot N(-d_1)$ | Theoretical put option value |

**Parameter Definitions:**
- `S` = Current stock price
- `K` = Strike price
- `r` = Risk-free rate (annualized)
- `q` = Dividend yield (annualized)
- `σ` = Volatility (annualized)
- `t` = Time to expiration (in years)
- `N(x)` = Cumulative normal distribution function

Sources: [financetoolkit/options/black_scholes_model.py:41-133]()

---

## System Architecture

The Black-Scholes implementation follows a separation of concerns pattern, with pure calculation functions isolated from data orchestration logic.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "User Layer"
        Toolkit["Toolkit Class"]
        OptionsController["Options Controller"]
    end
    
    subgraph "Data Preparation"
        HistoricalData["daily_historical['Adj Close']"]
        RiskFreeRate["risk_free_rate['Adj Close']"]
        Volatility["risk_model.get_volatility()"]
    end
    
    subgraph "Black-Scholes Core (black_scholes_model.py)"
        GetD1["get_d1()"]
        GetD2["get_d2()"]
        GetBS["get_black_scholes()"]
        GetIV["get_implied_volatility()"]
    end
    
    subgraph "Controller Methods (options_controller.py)"
        CollectBS["get_black_scholes_model()"]
        CollectIV["get_implied_volatility()"]
    end
    
    Toolkit --> OptionsController
    OptionsController --> CollectBS
    OptionsController --> CollectIV
    
    CollectBS --> HistoricalData
    CollectBS --> RiskFreeRate
    CollectBS --> Volatility
    
    CollectBS --> GetBS
    CollectIV --> GetIV
    
    GetBS --> GetD1
    GetBS --> GetD2
    GetIV --> GetBS
```

Sources: [financetoolkit/options/options_controller.py:42-120](), [financetoolkit/options/black_scholes_model.py:92-133]()

---

## Core Implementation Components

### Black-Scholes Calculation Logic

The library uses `scipy.stats.norm` for probability density and cumulative distribution functions. The implementation is fully vectorized, allowing `pd.Series` or `np.ndarray` as inputs for batch processing.

#### `get_d1` and `get_d2`
These functions calculate the standardized variables. `get_d1` incorporates the cost of carry (risk-free rate minus dividend yield).
Sources: [financetoolkit/options/black_scholes_model.py:41-89]()

#### `get_black_scholes`
This is the primary pricing engine. It branches logic based on the `put_option` boolean.
*   **Call**: $S e^{-qt} N(d_1) - K e^{-rt} N(d_2)$
*   **Put**: $K e^{-rt} N(-d_2) - S e^{-qt} N(-d_1)$
Sources: [financetoolkit/options/black_scholes_model.py:92-133]()

### Implied Volatility Extraction

The function `get_implied_volatility` solves for the volatility $\sigma$ that equates the Black-Scholes price to a given `market_price`.

**Algorithm Details:**
1.  **Arbitrage Checks**: Before solving, it verifies if the market price is within theoretical bounds (e.g., a call must be at least $S e^{-qt} - K e^{-rt}$). If outside, it returns `np.nan`.
2.  **Numerical Solver**: Uses `scipy.optimize.brentq` to find the root of the difference between market and model prices.
3.  **Bracketing**: It brackets the root between `MINIMUM_IMPLIED_VOLATILITY` (1e-6) and `MAXIMUM_IMPLIED_VOLATILITY` (5.0).

Sources: [financetoolkit/options/black_scholes_model.py:136-212]()

---

## Specialized Models

### Garman-Kohlhagen (FX Options)
While not in a separate file, the `dividend_yield` parameter in `get_black_scholes` acts as the **foreign risk-free rate** ($r_f$) when pricing currency options. The cost of carry becomes $(r_d - r_f)$, where $r_d$ is the domestic rate.

### Bjerksund-Stensland (American Options)
The `exotics_model.py` and `binomial_trees_model.py` files provide support for American-style features. The binomial model handles early exercise by comparing the immediate exercise value to the continuation value at every node.

```mermaid
graph LR
    subgraph "Model Selection"
        Style{"Option Style?"}
        Euro["European"]
        Amer["American"]
    end
    
    subgraph "Implementation"
        BS["Black-Scholes Model<br/>(black_scholes_model.py)"]
        Binomial["Binomial Trees<br/>(binomial_trees_model.py)"]
        Exotics["Bjerksund-Stensland<br/>(exotics_model.py)"]
    end
    
    Style -->|European| BS
    Style -->|American| Binomial
    Style -->|American Approximation| Exotics
```

Sources: [financetoolkit/options/binomial_trees_model.py:198-225](), [financetoolkit/options/exotics_model.py:125-183]()

---

## Relationship to Greeks

The Black-Scholes model serves as the foundation for the Greeks module. All sensitivities (Delta, Gamma, Vega, etc.) are derived by taking partial derivatives of the Black-Scholes formula.

| Greek | Function | BS Component Dependency |
|-------|----------|-------------------------|
| **Delta** | `get_delta` | $N(d_1)$ |
| **Vega** | `get_vega` | $N'(d_1)$ (Probability Density) |
| **Theta** | `get_theta` | $d_1, d_2$ and $N'(d_1)$ |
| **Gamma** | `get_gamma` | $N'(d_1)$ and underlying price |

Sources: [financetoolkit/options/greeks_model.py:11-145]()

---

## Options Controller Integration

The `Options` class in `options_controller.py` provides high-level methods to generate full volatility surfaces and option chains using the Black-Scholes model.

### Key Controller Functions

| Method | Role |
|--------|------|
| `get_black_scholes_model` | Generates a grid of prices for different strikes and expirations. |
| `collect_all_greeks` | Aggregates all 18+ Greeks into a single DataFrame. |
| `get_implied_volatility` | Maps market prices from option chains to IV values. |

**Data Orchestration Example:**
The controller calculates annualized volatility from historical returns using the `risk_model` before passing it to the Black-Scholes functions.
Sources: [financetoolkit/options/options_controller.py:108-114](), [financetoolkit/options/options_controller.py:214-250]()

---

## Summary Table: Model Inputs

| Code Variable | Mathematical Symbol | Description |
|---------------|---------------------|-------------|
| `stock_price` | $S$ | Current underlying asset price. |
| `strike_price` | $K$ | Price at which the option can be exercised. |
| `risk_free_rate` | $r$ | Annualized risk-free interest rate. |
| `volatility` | $\sigma$ | Annualized standard deviation of returns. |
| `time_to_expiration` | $T$ | Time remaining until expiry (in years). |
| `dividend_yield` | $q$ | Annualized continuous dividend yield. |

Sources: [financetoolkit/options/black_scholes_model.py:93-99]()

---

# Page: Greeks and Sensitivities

# Greeks and Sensitivities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [tests/options/csv/test_options_controller/test_collect_all_greeks.csv](tests/options/csv/test_options_controller/test_collect_all_greeks.csv)
- [tests/options/csv/test_options_controller/test_collect_all_greeks_1.csv](tests/options/csv/test_options_controller/test_collect_all_greeks_1.csv)
- [tests/options/csv/test_options_controller/test_collect_all_greeks_2.csv](tests/options/csv/test_options_controller/test_collect_all_greeks_2.csv)
- [tests/options/csv/test_options_controller/test_collect_second_order_greeks.csv](tests/options/csv/test_options_controller/test_collect_second_order_greeks.csv)
- [tests/options/csv/test_options_controller/test_collect_second_order_greeks_1.csv](tests/options/csv/test_options_controller/test_collect_second_order_greeks_1.csv)
- [tests/options/csv/test_options_controller/test_collect_second_order_greeks_2.csv](tests/options/csv/test_options_controller/test_collect_second_order_greeks_2.csv)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [tests/options/csv/test_options_controller/test_get_veta.csv](tests/options/csv/test_options_controller/test_get_veta.csv)
- [tests/options/csv/test_options_controller/test_get_veta_1.csv](tests/options/csv/test_options_controller/test_get_veta_1.csv)

</details>



## Purpose and Scope

This document covers the Options Greeks and sensitivity measures implemented in the `FinanceToolkit`. Greeks are partial derivatives of the option pricing model that measure how option prices change with respect to various input parameters such as underlying price, time, and volatility. The module provides 18+ Greeks spanning three orders of derivatives, primarily calculated using the Black-Scholes model.

For information about the Black-Scholes pricing model itself, see [5.1](). For binomial tree models, SVI volatility surface calibration, and implied volatility calculations, see [5.3]().

Sources: [financetoolkit/options/greeks_model.py:1-926](), [financetoolkit/options/options_controller.py:35-97]()

---

## Greeks Hierarchy and Classification

Greeks are organized into three orders based on their mathematical derivation:

- **First-order Greeks**: Direct partial derivatives measuring sensitivity to input parameters (Delta, Vega, Theta, Rho, Epsilon, Lambda, Dual Delta).
- **Second-order Greeks**: Derivatives of first-order Greeks, measuring how sensitivities change (Gamma, Vanna, Charm, Vomma, Vera, Veta, Dual Gamma).
- **Third-order Greeks**: Derivatives of second-order Greeks, measuring the rate of change of convexity (Speed, Zomma, Color, Ultima).

All Greeks depend on the foundational calculations `d1` and `d2` from the Black-Scholes model, which are computed in [financetoolkit/options/black_scholes_model.py:41-90]().

**Greeks Dependency Hierarchy**

```mermaid
graph TB
    subgraph "Foundation"
        BS["get_black_scholes()"]
        D1["get_d1()"]
        D2["get_d2()"]
    end
    
    subgraph "First Order Greeks"
        Delta["get_delta()"]
        DualDelta["get_dual_delta()"]
        Vega["get_vega()"]
        Theta["get_theta()"]
        Rho["get_rho()"]
        Epsilon["get_epsilon()"]
        Lambda["get_lambda()"]
    end
    
    subgraph "Second Order Greeks"
        Gamma["get_gamma()"]
        DualGamma["get_dual_gamma()"]
        Vanna["get_vanna()"]
        Charm["get_charm()"]
        Vomma["get_vomma()"]
        Vera["get_vera()"]
        Veta["get_veta()"]
    end
    
    subgraph "Third Order Greeks"
        Speed["get_speed()"]
        Zomma["get_zomma()"]
        Color["get_color()"]
        Ultima["get_ultima()"]
    end
    
    D1 --> D2
    D1 --> Delta
    D1 --> Vega
    D1 --> Theta
    D1 --> Rho
    D1 --> Epsilon
    D1 --> Gamma
    D1 --> Vanna
    D1 --> Charm
    D1 --> Vomma
    D1 --> Vera
    D1 --> Veta
    D1 --> Speed
    D1 --> Zomma
    D1 --> Color
    D1 --> Ultima
    
    D2 --> DualDelta
    D2 --> Theta
    D2 --> Rho
    D2 --> DualGamma
    D2 --> Vanna
    D2 --> Charm
    D2 --> Vomma
    D2 --> Vera
    D2 --> Veta
    D2 --> Zomma
    D2 --> Color
    D2 --> Ultima
    
    Delta --> Lambda
    BS --> Lambda
    Vega --> Ultima
```

Sources: [financetoolkit/options/greeks_model.py:11-925](), [financetoolkit/options/black_scholes_model.py:41-134]()

---

## First-Order Greeks

First-order Greeks measure the direct sensitivity of the option price to changes in input parameters.

### Delta and Dual Delta
- **Delta** measures the rate of change of the option price with respect to the underlying stock price. It is implemented in `get_delta` [financetoolkit/options/greeks_model.py:11-50]().
- **Dual Delta** measures sensitivity to changes in the strike price. It is implemented in `get_dual_delta` [financetoolkit/options/greeks_model.py:53-96]().

### Vega
**Vega** measures sensitivity to changes in volatility ($\sigma$). The raw derivative $dV/d\sigma$ is divided by 100 in `get_vega` to represent the change per 1 percentage point change in volatility [financetoolkit/options/greeks_model.py:99-145]().

### Theta
**Theta** measures the rate of option price decay with respect to time. In `get_theta`, the result is divided by 365 to return the change per calendar day [financetoolkit/options/greeks_model.py:148-177]().

### Rho, Epsilon, and Lambda
- **Rho** measures sensitivity to the risk-free interest rate [financetoolkit/options/greeks_model.py:255-306]().
- **Epsilon** measures sensitivity to the dividend yield [financetoolkit/options/greeks_model.py:309-357]().
- **Lambda** (Leverage) measures the percentage change in option price per percentage change in stock price [financetoolkit/options/greeks_model.py:360-404]().

**First-Order Greeks Summary Table**

| Greek | Parameter Sensitivity | Call Formula (Standard) | Implementation |
|-------|----------------------|-------------------------|----------------|
| Delta | Stock Price (S) | $e^{-qt} N(d_1)$ | `get_delta` |
| Dual Delta | Strike Price (K) | $-e^{-rt} N(d_2)$ | `get_dual_delta` |
| Vega | Volatility ($\sigma$) | $(S e^{-qt} N'(d_1) \sqrt{t}) / 100$ | `get_vega` |
| Theta | Time (t) | $dV/dt$ (scaled 1/365) | `get_theta` |
| Rho | Risk-Free Rate (r) | $K t e^{-rt} N(d_2)$ | `get_rho` |
| Epsilon | Dividend Yield (q) | $-S t e^{-qt} N(d_1)$ | `get_epsilon` |
| Lambda | Leverage | $\Delta \cdot (S / V)$ | `get_lambda` |

Sources: [financetoolkit/options/greeks_model.py:11-404]()

---

## Second-Order Greeks

Second-order Greeks represent the convexity of the option price or the sensitivity of first-order Greeks.

### Gamma and Dual Gamma
- **Gamma** is the derivative of Delta with respect to the stock price [financetoolkit/options/greeks_model.py:407-440]().
- **Dual Gamma** is the derivative of Dual Delta with respect to the strike price [financetoolkit/options/greeks_model.py:443-484]().

### Vanna, Charm, and Vomma
- **Vanna**: Sensitivity of Delta to volatility [financetoolkit/options/greeks_model.py:487-526]().
- **Charm** (Delta Decay): Rate of change of Delta with respect to time [financetoolkit/options/greeks_model.py:529-589]().
- **Vomma** (Volga): Sensitivity of Vega to volatility [financetoolkit/options/greeks_model.py:592-635]().

### Vera and Veta
- **Vera** (Rhova): Sensitivity of Rho to volatility [financetoolkit/options/greeks_model.py:638-680]().
- **Veta**: Rate of change of Vega with respect to time, scaled by 365 and 100 [financetoolkit/options/greeks_model.py:683-733]().

Sources: [financetoolkit/options/greeks_model.py:407-733]()

---

## Third-Order Greeks

Third-order Greeks measure the sensitivity of second-order Greeks.

- **Speed**: Rate of change of Gamma with respect to the stock price [financetoolkit/options/greeks_model.py:778-815]().
- **Zomma**: Rate of change of Gamma with respect to volatility [financetoolkit/options/greeks_model.py:818-856]().
- **Color**: Rate of change of Gamma with respect to time [financetoolkit/options/greeks_model.py:859-921]().
- **Ultima**: Sensitivity of Vomma to volatility [financetoolkit/options/greeks_model.py:924-971]().

Sources: [financetoolkit/options/greeks_model.py:778-971]()

---

## Controller Architecture

The `Options` class in `options_controller.py` acts as the primary interface for users to access these sensitivities. It handles data extraction from the historical DataFrames and orchestrates the calls to `greeks_model.py`.

**Controller to Model Mapping**

```mermaid
graph LR
    subgraph "Options Controller (options_controller.py)"
        CollectAll["collect_all_greeks()"]
        CollectFirst["collect_first_order_greeks()"]
        CollectSecond["collect_second_order_greeks()"]
        CollectThird["collect_third_order_greeks()"]
    end
    
    subgraph "Greeks Model (greeks_model.py)"
        G_Delta["get_delta()"]
        G_Gamma["get_gamma()"]
        G_Vega["get_vega()"]
        G_Speed["get_speed()"]
    end
    
    subgraph "Black-Scholes (black_scholes_model.py)"
        D1["get_d1()"]
        D2["get_d2()"]
    end
    
    CollectAll --> CollectFirst
    CollectAll --> CollectSecond
    CollectAll --> CollectThird
    
    CollectFirst --> G_Delta
    CollectSecond --> G_Gamma
    CollectSecond --> G_Vega
    CollectThird --> G_Speed
    
    G_Delta --> D1
    G_Gamma --> D1
    G_Speed --> D1
    D2 --> D1
```

Sources: [financetoolkit/options/options_controller.py:73-97](), [financetoolkit/options/greeks_model.py:11-925]()

### Data Flow for Greek Collection

When calling `collect_all_greeks`, the following data flow occurs:
1. **Ticker Selection**: The controller iterates through the initialized `_tickers` [financetoolkit/options/options_controller.py:98]().
2. **Parameter Retrieval**: Retrieves `Adj Close` prices, calculated `yearly_volatility` from `risk_model`, and the `risk_free_rate` [financetoolkit/options/options_controller.py:106-115]().
3. **Strike Generation**: Generates a range of strikes using `helpers.define_strike_prices`.
4. **Time-to-Expiration**: Generates a sequence of time steps (typically daily steps up to a limit).
5. **Model Execution**: Calls the respective functions in `greeks_model.py` for every combination of Ticker, Strike, and Time.
6. **DataFrame Assembly**: Results are aggregated into a MultiIndex DataFrame where indices are `(Ticker, Strike Price)` and columns are `Dates`.

Sources: [financetoolkit/options/options_controller.py:73-115](), [financetoolkit/options/helpers.py:1-100]()

---

## Usage Example

The following example demonstrates how to retrieve the full set of Greeks for a specific date:

```python
from financetoolkit import Toolkit

# Initialize the toolkit
toolkit = Toolkit(["TSLA", "MU"], api_key="FINANCIAL_MODELING_PREP_KEY")

# Collect all 18+ Greeks starting from a specific date
all_greeks = toolkit.options.collect_all_greeks(start_date='2024-01-03')

# View Greeks for TSLA on a specific day
tsla_greeks = all_greeks.loc['TSLA', '2024-01-04']
```

The output contains columns for `Delta`, `Vega`, `Theta`, `Rho`, `Gamma`, `Vanna`, `Charm`, `Vomma`, `Speed`, `Zomma`, `Color`, `Ultima`, and more [financetoolkit/options/options_controller.py:80-96]().

Sources: [financetoolkit/options/options_controller.py:69-96]()

---

# Page: Binomial Trees, SVI Surface, and Implied Volatility

# Binomial Trees, SVI Surface, and Implied Volatility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/risk_neutral_density_model.py](financetoolkit/options/risk_neutral_density_model.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [tests/options/csv/test_options_controller/test_get_binomial_model.csv](tests/options/csv/test_options_controller/test_get_binomial_model.csv)
- [tests/options/csv/test_options_controller/test_get_binomial_model_1.csv](tests/options/csv/test_options_controller/test_get_binomial_model_1.csv)
- [tests/options/csv/test_options_controller/test_get_binomial_model_2.csv](tests/options/csv/test_options_controller/test_get_binomial_model_2.csv)
- [tests/options/csv/test_options_controller/test_get_binomial_model_3.csv](tests/options/csv/test_options_controller/test_get_binomial_model_3.csv)

</details>



## Purpose and Scope

This page documents the advanced option pricing and volatility modeling capabilities within the `Options` module. It covers the **Binomial Tree model** for American-style options, the **SVI (Stochastic Volatility Inspired)** volatility surface calibration for arbitrage-free modeling, and the extraction of **Implied Volatility** from market prices using numerical optimization.

---

## Binomial Trees Model (CRR)

The binomial tree model, based on the Cox-Ross-Rubinstein (CRR) framework, discretizes time into finite steps to model stock price evolution. It is the primary tool in the toolkit for pricing **American options**, which allow for early exercise.

### Mathematical Framework
The model calculates multiplicative factors and probabilities to build a recombining tree:

*   **Up/Down Movements**: Calculated in `calculate_up_and_down_movements` as $u = e^{\sigma\sqrt{\Delta t}}$ and $d = 1/u$ [financetoolkit/options/binomial_trees_model.py:11-25]().
*   **Risk-Neutral Probability**: Calculated in `calculate_risk_neutral_probability` as $p = \frac{e^{(r-q)\Delta t} - d}{u - d}$ [financetoolkit/options/binomial_trees_model.py:28-52]().
*   **Stock Price Evolution**: The function `calculate_stock_prices` generates a `pd.DataFrame` representing the tree nodes [financetoolkit/options/binomial_trees_model.py:55-163]().

### Backward Induction Logic
Option values are determined by working backward from expiration to the present. For American options, the toolkit compares the continuation value with the immediate exercise value at every node [financetoolkit/options/binomial_trees_model.py:202-300]().

```mermaid
graph TD
    subgraph "Binomial Tree Entity Mapping"
        BT_CTRL["Options.get_binomial_model()"] --> BT_MOD["binomial_trees_model.py"]
        BT_MOD --> BT_UD["calculate_up_and_down_movements"]
        BT_MOD --> BT_RN["calculate_risk_neutral_probability"]
        BT_MOD --> BT_VAL["calculate_option_value"]
    end

    subgraph "Logic Flow"
        BT_UD -->|u, d| BT_SP["calculate_stock_prices"]
        BT_SP -->|Price Tree| BT_BACK["Backward Induction"]
        BT_RN -->|p| BT_BACK
        BT_VAL -->|Discounting| BT_BACK
    end

    Sources["Sources: financetoolkit/options/binomial_trees_model.py:11-300"]
```

**Sources:** [financetoolkit/options/binomial_trees_model.py:11-300](), [financetoolkit/options/options_controller.py:566-662]()

---

## SVI Volatility Surface Calibration

The toolkit implements the **Raw SVI (Stochastic Volatility Inspired)** parametric curve (Gatheral, 2004) to model the total implied variance as a function of log-moneyness.

### SVI Parameters
The SVI curve is defined by five parameters:
*   **a**: Overall variance level.
*   **b**: Angle between left and right wings.
*   **rho**: Skew/rotation.
*   **m**: Horizontal shift.
*   **sigma**: Curvature (smoothness) at the money.

**Sources:** [financetoolkit/options/svi_model.py:14-54]()

### Calibration and Arbitrage Checks
Calibration is performed in `get_svi_parameters` using `scipy.optimize.minimize` with the `L-BFGS-B` method [financetoolkit/options/svi_model.py:96-186](). To avoid local minima, the fit is run from a grid of starting points [financetoolkit/options/svi_model.py:147-161]().

The `get_risk_neutral_density` function uses the **Breeden-Litzenberger** theorem to extract the probability density from the SVI surface [financetoolkit/options/risk_neutral_density_model.py:13-103](). Negative density values indicate **butterfly-arbitrage** violations [financetoolkit/options/risk_neutral_density_model.py:50-54]().

**Sources:** [financetoolkit/options/svi_model.py:96-186](), [financetoolkit/options/risk_neutral_density_model.py:13-103]()

---

## Implied Volatility Extraction

Implied Volatility (IV) is extracted by inverting the Black-Scholes model using market prices.

### Optimization via Scipy
The toolkit provides two methods for IV extraction:
1.  **Single-Point Optimization**: `get_implied_volatility` in `black_scholes_model.py` uses `scipy.optimize.brentq` to find the root where theoretical price equals market price [financetoolkit/options/black_scholes_model.py:136-215]().
2.  **Controller Orchestration**: `Options.get_implied_volatility` uses `scipy.optimize.minimize` to solve for IV across entire option chains retrieved from Yahoo Finance [financetoolkit/options/options_controller.py:384-564]().

### Data Flow for Implied Volatility
```mermaid
graph LR
    subgraph "Data Acquisition"
        YF["yfinance.Ticker.option_chain"]
    end

    subgraph "Numerical Solver"
        BS_MOD["black_scholes_model.py"]
        OPT["scipy.optimize.minimize"]
        OBJ["Objective: (BS_Price - Market_Price)^2"]
    end

    subgraph "Entities"
        CTRL["Options.get_implied_volatility"]
        MOD_IV["get_implied_volatility (model)"]
    end

    YF --> CTRL
    CTRL --> OBJ
    OBJ --> OPT
    OPT --> MOD_IV
    MOD_IV -->|IV Result| CTRL

    Sources["Sources: financetoolkit/options/options_controller.py:517-543, financetoolkit/options/black_scholes_model.py:136-215"]
```

**Sources:** [financetoolkit/options/black_scholes_model.py:136-215](), [financetoolkit/options/options_controller.py:384-564]()

---

## Summary of Key Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `get_binomial_model` | `options_controller.py` | Main entry point for American/European tree pricing [566-662](). |
| `get_svi_parameters` | `svi_model.py` | Calibrates SVI surface parameters to market data [96-186](). |
| `get_risk_neutral_density` | `risk_neutral_density_model.py` | Computes density via Breeden-Litzenberger [13-103](). |
| `get_implied_volatility` | `black_scholes_model.py` | Solves for IV using Brent's method [136-215](). |
| `calculate_stock_prices` | `binomial_trees_model.py` | Generates the recombining price tree [55-163](). |

**Sources:** [financetoolkit/options/options_controller.py:566-662](), [financetoolkit/options/svi_model.py:96-186](), [financetoolkit/options/risk_neutral_density_model.py:13-103](), [financetoolkit/options/black_scholes_model.py:136-215](), [financetoolkit/options/binomial_trees_model.py:55-163]()

---

# Page: Performance Analysis Module

# Performance Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/performance/performance_model.py](financetoolkit/performance/performance_model.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv)

</details>



## Purpose and Scope

The Performance Analysis Module is a core component of the `FinanceToolkit` library that provides comprehensive functionality for calculating and analyzing financial asset performance metrics. This module focuses on risk-adjusted performance measurements, factor models, and comparative analysis between assets and benchmarks.

The module enables users to calculate over 15+ key performance metrics such as Alpha, Beta, Sharpe Ratio, and implement advanced models like the Capital Asset Pricing Model (CAPM) and Fama-French Factor Models. These metrics help investors and analysts evaluate investment performance relative to risk, benchmark indices, and market factors [financetoolkit/performance/performance_controller.py:40-45]().

For details on specific metric categories, see:
- [Alpha, Beta, and CAPM](#6.1)
- [Risk-Adjusted Performance Ratios](#6.2)
- [Fama-French Factor Models](#6.3)

Sources: [financetoolkit/performance/performance_controller.py:1-45](), [financetoolkit/performance/performance_model.py:1-25]()

## Module Architecture

The Performance Analysis Module is structured using a model-controller architecture pattern. The `Performance` controller manages data state and provides the public API, while `performance_model` contains the pure mathematical logic.

### Natural Language to Code Space Mapping

This diagram maps high-level performance concepts to their specific implementations within the `Performance` class and `performance_model` functions.

Title: Performance Module Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Systematic Risk"]
        B["Risk-Adjusted Return"]
        C["Market Equilibrium"]
        D["Multi-Factor Analysis"]
    end

    subgraph "Code Entity Space (Performance Module)"
        A --> E["get_beta()"]
        B --> F["get_sharpe_ratio()"]
        B --> G["get_sortino_ratio()"]
        C --> H["get_capital_asset_pricing_model()"]
        D --> I["get_fama_and_french_model()"]
        
        subgraph "Controller Class"
            J["Performance Class"]
        end
    end
    
    J -- "orchestrates" --> E
    J -- "orchestrates" --> F
    J -- "orchestrates" --> H
    J -- "orchestrates" --> I
```

Sources: [financetoolkit/performance/performance_controller.py:40-150](), [financetoolkit/performance/performance_model.py:68-177]()

## Core Performance Categories

### Alpha, Beta, and CAPM
Beta (β) measures the sensitivity of an asset's returns to the returns of a benchmark, calculated as the covariance of the asset and benchmark returns divided by the variance of the benchmark returns [financetoolkit/performance/performance_model.py:68-94](). The Capital Asset Pricing Model (CAPM) uses this Beta to determine the expected return of an asset based on the risk-free rate and the market risk premium [financetoolkit/performance/performance_model.py:138-160]().

For details, see [Alpha, Beta, and CAPM](#6.1).

### Risk-Adjusted Performance Ratios
The module provides a wide array of ratios that adjust returns for different types of risk. This includes the **Sharpe Ratio** (total risk), **Sortino Ratio** (downside risk), and **Treynor Ratio** (systematic risk) [financetoolkit/performance/performance_controller.py:40-45](). It also supports advanced measures like the **Ulcer Performance Index**, which uses the Ulcer Index from the Risk module to penalize for the depth and duration of drawdowns [financetoolkit/performance/performance_controller.py:22]().

For details, see [Risk-Adjusted Performance Ratios](#6.2).

### Fama-French Factor Models
The module implements the Fama-French multi-factor models to decompose returns into exposures such as Size (SMB), Value (HML), Profitability (RMW), and Investment (CMA) [financetoolkit/performance/performance_controller.py:114-120](). The controller manages the retrieval of factor data and performs multi-linear regressions to determine factor loadings and residuals.

For details, see [Fama-French Factor Models](#6.3).

Sources: [financetoolkit/performance/performance_controller.py:40-45](), [financetoolkit/performance/performance_model.py:68-177](), [financetoolkit/risk/risk_model.py:74-160]()

## Data Handling and Benchmarks

The `Performance` controller requires both historical asset data and a risk-free rate dataset for most calculations [financetoolkit/performance/performance_controller.py:47-58](). 

### Calculation Workflow
1. **Annualized Rate Conversion**: The controller automatically converts annualized risk-free rates to the target period frequency (daily, weekly, monthly, etc.) to ensure consistent excess return calculations [financetoolkit/performance/performance_controller.py:109-112]().
2. **Excess Return Calculation**: Internally, the module calculates excess returns by subtracting the risk-free rate from asset returns before passing them to ratio models [financetoolkit/performance/performance_controller.py:125-133]().
3. **Rolling vs. Periodical**: Most metrics support both periodical snapshots via `collect_all_metrics` and rolling window analysis for time-series stability [financetoolkit/performance/performance_controller.py:153-176]().

Title: Performance Data Flow
```mermaid
flowchart TD
    subgraph "Inputs"
        H["historical_data"]
        RF["risk_free_rate_data"]
        B["benchmark_returns"]
    end

    subgraph "Internal Processing"
        P["Performance.__init__"]
        C["convert_annualized_rate_to_period"]
        ER["get_excess_return"]
    end

    subgraph "Output Modules"
        M1["Alpha/Beta/CAPM"]
        M2["Risk-Adjusted Ratios"]
        M3["Factor Models"]
    end

    H --> P
    RF --> C
    C --> P
    P --> ER
    ER --> M1
    ER --> M2
    ER --> M3
    B --> M1
    B --> M3
```

Sources: [financetoolkit/performance/performance_controller.py:106-150](), [financetoolkit/performance/performance_model.py:29-65](), [financetoolkit/utilities/statistics_model.py:27-29]()

## Usage Summary

The `collect_all_metrics` method provides a single entry point to retrieve a comprehensive suite of performance statistics across all assets in the toolkit instance [financetoolkit/performance/performance_controller.py:153-180]().

| Feature | Method | Key Parameters |
| :--- | :--- | :--- |
| **All Metrics** | `collect_all_metrics` | `period`, `rounding`, `growth`, `lag` |
| **Systematic Risk** | `get_beta` | `period`, `rolling` |
| **Expected Return** | `get_capital_asset_pricing_model` | `period` |
| **Factor Loadings** | `get_fama_and_french_model` | `period` |

Sources: [financetoolkit/performance/performance_controller.py:153-180](), [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv:1-6]()

---

# Page: Alpha, Beta, and CAPM

# Alpha, Beta, and CAPM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/performance_model.py](financetoolkit/performance/performance_model.py)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha.csv](tests/performance/csv/test_performance_controller/test_get_alpha.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha_1.csv](tests/performance/csv/test_performance_controller/test_get_alpha_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha_2.csv](tests/performance/csv/test_performance_controller/test_get_alpha_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha_3.csv](tests/performance/csv/test_performance_controller/test_get_alpha_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha_4.csv](tests/performance/csv/test_performance_controller/test_get_alpha_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_alpha_5.csv](tests/performance/csv/test_performance_controller/test_get_alpha_5.csv)
- [tests/performance/csv/test_performance_controller/test_get_capital_asset_pricing_model_3.csv](tests/performance/csv/test_performance_controller/test_get_capital_asset_pricing_model_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_jensens_alpha_1.csv](tests/performance/csv/test_performance_controller/test_get_jensens_alpha_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_m2_ratio_1.csv](tests/performance/csv/test_performance_controller/test_get_m2_ratio_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_treynor_ratio_1.csv](tests/performance/csv/test_performance_controller/test_get_treynor_ratio_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_ulcer_performance_index_1.csv](tests/performance/csv/test_performance_controller/test_get_ulcer_performance_index_1.csv)

</details>



This document describes the technical implementation of Alpha, Beta, and the Capital Asset Pricing Model (CAPM) within the `FinanceToolkit`. These metrics form the core of systematic risk assessment and performance attribution in the library's performance module.

## Overview

The `FinanceToolkit` provides high-performance, vectorized implementations of core financial models used to evaluate investment performance relative to market benchmarks. These functions are primarily located in the performance model layer and are orchestrated by the `Performance` controller.

```mermaid
graph TD
    subgraph "Data Inputs"
        AR["Asset Returns (pd.DataFrame)"]
        BR["Benchmark Returns (pd.Series)"]
        RF["Risk-Free Rate (pd.Series)"]
    end

    subgraph "financetoolkit.performance.performance_model"
        COV["get_covariance"]
        BETA["get_beta"]
        CAPM["get_capital_asset_pricing_model"]
        JALPHA["get_jensens_alpha"]
    end

    AR & BR --> COV
    COV & BR --> BETA
    BETA & RF & BR --> CAPM
    CAPM & AR --> JALPHA

    subgraph "Output Metrics"
        M1["Systematic Risk (Beta)"]
        M2["Expected Returns (CAPM)"]
        M3["Risk-Adjusted Excess Return (Jensen's Alpha)"]
    end

    BETA --> M1
    CAPM --> M2
    JALPHA --> M3
```

Sources: [financetoolkit/performance/performance_model.py:29-177](), [financetoolkit/performance/performance_model.py:381-441]()

## Beta: Measuring Systematic Risk

Beta ($\beta$) represents the sensitivity of an asset's returns to the returns of the benchmark. In the `FinanceToolkit`, this is implemented as the slope of a linear regression between asset and benchmark returns.

### Core Calculation Logic
The function `get_beta` [financetoolkit/performance/performance_model.py:68-101]() uses the covariance-variance method:
$$\beta = \frac{Cov(R_a, R_b)}{Var(R_b)}$$

The implementation handles three primary data structures:
1.  **Single Series**: Simple covariance divided by benchmark variance [financetoolkit/performance/performance_model.py:96-98]().
2.  **DataFrame (Standard)**: Vectorized covariance for all columns divided by benchmark variance [financetoolkit/performance/performance_model.py:94]().
3.  **Multi-Period Index**: When data is nested (e.g., daily returns within quarterly periods), the toolkit uses `groupby(level=0)` to calculate a unique Beta for every sub-period [financetoolkit/performance/performance_model.py:83-92]().

### Rolling Beta
For time-varying risk analysis, `get_rolling_beta` [financetoolkit/performance/performance_model.py:103-135]() applies a rolling window to the covariance and variance calculations. It iterates through columns and utilizes `returns[column].rolling(window=window_size)` to generate a time-series of Beta values [financetoolkit/performance/performance_model.py:126-129]().

Sources: [financetoolkit/performance/performance_model.py:29-65](), [financetoolkit/performance/performance_model.py:68-135]()

## Capital Asset Pricing Model (CAPM)

The `get_capital_asset_pricing_model` function [financetoolkit/performance/performance_model.py:138-197]() estimates the expected return ($ER$) of an asset.

### The CAPM Formula
The implementation follows the Sharpe-Lintner model [financetoolkit/performance/performance_model.py:160]():
$$ER = R_f + \beta \times (R_m - R_f)$$
Where:
*   $R_f$: Risk-Free Rate
*   $\beta$: Asset Beta
*   $R_m$: Benchmark (Market) Returns

### Data Flow for CAPM
The function accepts combinations of `pd.Series`, `pd.DataFrame`, or `float` for its parameters. If `beta` is a `pd.DataFrame`, the function initializes a result container with matching dimensions [financetoolkit/performance/performance_model.py:178-181]() and performs the calculation.

```mermaid
flowchart LR
    subgraph "Input Entities"
        beta["beta (DataFrame/Series)"]
        rf["risk_free_rate (Series/Float)"]
        bm["benchmark_returns (Series/Float)"]
    end

    subgraph "Calculation Logic"
        ERP["Market Risk Premium<br>(bm - rf)"]
        PROD["Systematic Premium<br>(beta * ERP)"]
        SUM["Expected Return<br>(rf + PROD)"]
    end

    bm & rf --> ERP
    beta & ERP --> PROD
    rf & PROD --> SUM
    SUM --> Output["CAPM Result"]
```

Sources: [financetoolkit/performance/performance_model.py:138-197]()

## Alpha: Performance Attribution

Alpha measures the value added (or subtracted) by an investment relative to a benchmark.

### Standard Alpha
`get_alpha` [financetoolkit/performance/performance_model.py:381-403]() calculates the simple arithmetic difference between asset returns and benchmark returns.
$$\alpha = R_a - R_b$$

### Jensen's Alpha
`get_jensens_alpha` [financetoolkit/performance/performance_model.py:406-441]() calculates the risk-adjusted excess return. It represents the difference between the actual return and the return predicted by CAPM.
$$\alpha_J = R_a - [R_f + \beta \times (R_m - R_f)]$$

The implementation allows for a specific `alpha` parameter (the significance level) when used in broader statistical contexts, though it defaults to the arithmetic difference between actual and CAPM returns [financetoolkit/performance/performance_model.py:438-441]().

Sources: [financetoolkit/performance/performance_model.py:381-441]()

## Integration and Usage

These metrics are utilized by other high-level models within the library, such as the WACC (Weighted Average Cost of Capital) model to determine the cost of equity.

### Code Entity Association

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `get_beta` | `performance_model.py` | Calculates systematic risk using covariance. |
| `get_capital_asset_pricing_model` | `performance_model.py` | Computes expected returns via the CAPM formula. |
| `get_jensens_alpha` | `performance_model.py` | Computes risk-adjusted excess return. |
| `get_covariance` | `performance_model.py` | Internal helper for handling warnings and multi-type covariance. |
| `get_rolling_beta` | `performance_model.py` | Computes Beta over a sliding time window. |

### Technical Considerations
*   **Warning Suppression**: `get_covariance` uses `warnings.catch_warnings()` to ignore `RuntimeWarning` caused by degrees of freedom errors (division by zero in small slices), which typically occur with NaN data [financetoolkit/performance/performance_model.py:52-53]().
*   **Multi-Index Support**: The library explicitly checks for `MULTI_PERIOD_INDEX_LEVELS = 2` to handle returns grouped by periods (e.g., months within years) [financetoolkit/performance/performance_model.py:21](), [financetoolkit/performance/performance_model.py:83]().

Sources: [financetoolkit/performance/performance_model.py:21-135](), [financetoolkit/performance/performance_model.py:406-441]()

---

# Page: Risk-Adjusted Performance Ratios

# Risk-Adjusted Performance Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/performance_model.py](financetoolkit/performance/performance_model.py)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_1.csv)
- [tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv](tests/performance/csv/test_performance_controller/test_collect_all_metrics_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_appraisal_ratio.csv](tests/performance/csv/test_performance_controller/test_get_appraisal_ratio.csv)
- [tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_1.csv](tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_2.csv](tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_3.csv](tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_m2_ratio_4.csv](tests/performance/csv/test_performance_controller/test_get_m2_ratio_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_1.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_2.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_3.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_4.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_adjusted_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_1.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_2.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_3.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_5.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_5.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_6.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio_deflated_6.csv)
- [tests/performance/csv/test_performance_controller/test_get_sortino_ratio.csv](tests/performance/csv/test_performance_controller/test_get_sortino_ratio.csv)
- [tests/performance/csv/test_performance_controller/test_get_sortino_ratio_1.csv](tests/performance/csv/test_performance_controller/test_get_sortino_ratio_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_sortino_ratio_2.csv](tests/performance/csv/test_performance_controller/test_get_sortino_ratio_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_sortino_ratio_3.csv](tests/performance/csv/test_performance_controller/test_get_sortino_ratio_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_starr_ratio.csv](tests/performance/csv/test_performance_controller/test_get_starr_ratio.csv)
- [tests/performance/csv/test_performance_controller/test_get_starr_ratio_1.csv](tests/performance/csv/test_performance_controller/test_get_starr_ratio_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_starr_ratio_3.csv](tests/performance/csv/test_performance_controller/test_get_starr_ratio_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_starr_ratio_4.csv](tests/performance/csv/test_performance_controller/test_get_starr_ratio_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_starr_ratio_5.csv](tests/performance/csv/test_performance_controller/test_get_starr_ratio_5.csv)

</details>



## Purpose and Scope

This page documents the risk-adjusted performance metrics implemented in the `Performance` class within [financetoolkit/performance/performance_controller.py:36-41](). These metrics quantify investment returns relative to risk, enabling comparison of investment performance across different risk profiles. The module provides primary risk-adjusted ratios: Sharpe Ratio (total risk), Sortino Ratio (downside risk), Treynor Ratio (systematic risk), M² Ratio, Information Ratio, Ulcer Performance Index, STARR Ratio, and Appraisal Ratio.

For metrics related to systematic risk and factor models, see page 6.1 (Alpha, Beta, and CAPM) and page 6.3 (Fama-French Factor Models).

## Overview of Risk-Adjusted Performance Ratios

The `Performance` class provides risk-adjusted metrics accessible via controller methods. Each metric measures excess returns relative to a specific risk measure (total volatility, downside risk, systematic risk, or tracking error).

**Risk-Adjusted Metrics Architecture**

```mermaid
flowchart LR
    subgraph "Performance Controller"
        SR["get_sharpe_ratio()"]
        SOR["get_sortino_ratio()"]
        TR["get_treynor_ratio()"]
        M2["get_m2_ratio()"]
        IR["get_information_ratio()"]
        UPI["get_ulcer_performance_index()"]
        STARR["get_starr_ratio()"]
        APP["get_appraisal_ratio()"]
    end
    
    subgraph "Data Dependencies"
        HIS["_historical_data[period]"]
        RFR["_risk_free_rate_data[period]"]
        BEN["_benchmark_name"]
        WIT["_within_historical_data[period]"]
    end
    
    subgraph "Performance Model Functions"
        PSHARPE["get_sharpe_ratio()"]
        PSORTINO["get_sortino_ratio()"]
        PTREYNOR["get_treynor_ratio()"]
        PM2["get_m2_ratio()"]
        PINFO["get_information_ratio()"]
        PULCER["get_ulcer_performance_index()"]
        PSTARR["get_starr_ratio()"]
        PAPP["get_appraisal_ratio()"]
    end
    
    HIS --> SR
    HIS --> SOR
    HIS --> TR
    RFR --> SR
    RFR --> SOR
    RFR --> TR
    BEN --> SR
    BEN --> SOR
    BEN --> TR
    WIT --> SR
    WIT --> SOR
    
    SR --> PSHARPE
    SOR --> PSORTINO
    TR --> PTREYNOR
    M2 --> PM2
    IR --> PINFO
    UPI --> PULCER
    STARR --> PSTARR
    APP --> PAPP
```

Sources: [financetoolkit/performance/performance_controller.py:36-217](), [financetoolkit/performance/performance_model.py:1-500]()

## Calculation Flow

All risk-adjusted ratios follow a common calculation pattern implemented in the `Performance` controller. The flow involves data retrieval, period aggregation, risk metric calculation, and ratio computation.

**Common Calculation Pattern**

```mermaid
flowchart TD
    Init["Method Call (e.g., get_sharpe_ratio)"] --> PeriodCheck["Period Determination
    period = period or 'quarterly' if quarterly else 'yearly'"]
    
    PeriodCheck --> DataRetrieval["Data Retrieval
    - returns from _historical_data or _within_historical_data
    - benchmark_returns from _benchmark_name
    - risk_free_rate from _risk_free_rate_data"]
    
    DataRetrieval --> RollingCheck{"rolling parameter?"}
    
    RollingCheck -->|Yes| RollingCalc["Apply Rolling Window
    get_rolling_sharpe_ratio(returns, risk_free_rate, rolling)"]
    
    RollingCheck -->|No| StandardCalc["Calculate Metric
    get_sharpe_ratio(returns, risk_free_rate)"]
    
    RollingCalc --> Rounding["Apply Rounding
    round(rounding or self._rounding)"]
    
    StandardCalc --> Rounding
    
    Rounding --> DateFilter["Apply Date Filter
    loc[self._start_date : self._end_date]"]
    
    DateFilter --> GrowthCheck{"growth parameter?"}
    
    GrowthCheck -->|Yes| Growth["Calculate Growth
    calculate_growth(result, lag, rounding)"]
    
    GrowthCheck -->|No| Return["Return Result"]
    
    Growth --> Return
```

Sources: [financetoolkit/performance/performance_controller.py:580-656](), [financetoolkit/helpers.py:1-100]()

## Sharpe Ratio

The Sharpe Ratio measures excess return per unit of total volatility (standard deviation). It is implemented in [financetoolkit/performance/performance_controller.py:580-656]() with support for rolling windows and period aggregation.

**Formula:**
```
Sharpe Ratio = (Mean Return - Risk-Free Rate) / Standard Deviation of Returns
```

**Implementation Details:**
The controller method `get_sharpe_ratio()` follows these steps:
1. Determines period from `self._quarterly` or `period` parameter.
2. Retrieves returns from `_within_historical_data[period]` for within-period calculation or `_historical_data[period]` for rolling calculations.
3. Retrieves risk-free rate from `_risk_free_rate_data[period]`.
4. Calls either `performance_model.get_rolling_sharpe_ratio()` or `performance_model.get_sharpe_ratio()`.
5. Applies rounding, date filtering, and optional growth calculation via `calculate_growth()`.

Sources: [financetoolkit/performance/performance_controller.py:580-656](), [financetoolkit/performance/performance_model.py:32-95]()

## Sortino Ratio

The Sortino Ratio measures excess return per unit of downside risk (downside deviation), focusing only on negative return volatility. It is implemented in [financetoolkit/performance/performance_controller.py:658-730]().

**Formula:**
```
Sortino Ratio = (Mean Return - Risk-Free Rate) / Downside Deviation
```

**Implementation Details:**
1. Retrieves returns and risk-free rate using the same data flow as Sharpe Ratio.
2. Calls `performance_model.get_sortino_ratio()` which calculates downside deviation instead of standard deviation.
3. Only negative deviations from the risk-free rate contribute to the risk measure.
4. Supports rolling calculations via `performance_model.get_rolling_sortino_ratio()`.

Sources: [financetoolkit/performance/performance_controller.py:658-730](), [financetoolkit/performance/performance_model.py:61-92]()

## Treynor Ratio

The Treynor Ratio measures excess return per unit of systematic risk (Beta). It is implemented in [financetoolkit/performance/performance_controller.py:732-805]().

**Formula:**
```
Treynor Ratio = (Mean Return - Risk-Free Rate) / Beta
```

**Implementation Details:**
1. **Beta Calculation:** Retrieves within-period returns and calculates Beta using `performance_model.get_beta(returns, benchmark_returns)` [financetoolkit/performance/performance_model.py:68-100]().
2. **Treynor Calculation:** Calls `performance_model.get_treynor_ratio(risk_free_rate, beta, returns)` [financetoolkit/performance/performance_model.py:95-200]().

Sources: [financetoolkit/performance/performance_controller.py:732-805](), [financetoolkit/performance/performance_model.py:68-100]()

## M² Ratio (Modigliani-Modigliani Measure)

The M² Ratio represents risk-adjusted returns scaled to the benchmark's volatility level. It is implemented in [financetoolkit/performance/performance_controller.py:807-884]().

**Formula:**
```
M² = Sharpe Ratio × σ_benchmark + Risk-Free Rate
```

**Implementation Details:**
1. Determines period and retrieves within-period data.
2. Retrieves risk-free rate from `_risk_free_rate_data[period]`.
3. Calls `performance_model.get_m2_ratio(returns, benchmark_returns, risk_free_rate)` [financetoolkit/performance/performance_model.py:250-310]().

Sources: [financetoolkit/performance/performance_controller.py:807-884](), [financetoolkit/performance/performance_model.py:250-310]()

## Information Ratio

The Information Ratio measures active return per unit of active risk (tracking error). It is implemented in [financetoolkit/performance/performance_controller.py:1040-1118]().

**Formula:**
```
Information Ratio = (Mean Portfolio Return - Mean Benchmark Return) / Tracking Error
```

**Implementation Details:**
1. Retrieves returns and benchmark returns.
2. Calls `performance_model.get_information_ratio(returns, benchmark_returns)` [financetoolkit/performance/performance_model.py:410-465]().
3. The denominator is the `tracking_error`, calculated as the standard deviation of the difference between portfolio and benchmark returns.

Sources: [financetoolkit/performance/performance_controller.py:1040-1118](), [financetoolkit/performance/performance_model.py:410-465]()

## Ulcer Performance Index

The Ulcer Performance Index (UPI) measures excess return per unit of drawdown risk. It is implemented in [financetoolkit/performance/performance_controller.py:886-960]().

**Formula:**
```
UPI = (Mean Return - Risk-Free Rate) / Ulcer Index
```

**Implementation Details:**
1. Retrieves within-period returns and risk-free rate.
2. **Calculates Ulcer Index using `risk_model.get_ui()`** from [financetoolkit/risk/risk_model.py:300-350]().
3. Calls `performance_model.get_ulcer_performance_index(returns, risk_free_rate, ulcer_index)`.

Sources: [financetoolkit/performance/performance_controller.py:886-960](), [financetoolkit/risk/risk_model.py:300-350]()

## STARR Ratio

The STARR Ratio (STabilized Apparent Risk Return) measures excess return per unit of Expected Shortfall (Conditional Value at Risk). It is implemented in [financetoolkit/performance/performance_controller.py:1280-1360]().

**Formula:**
```
STARR Ratio = (Mean Return - Risk-Free Rate) / CVaR
```

**Implementation Details:**
1. Retrieves returns and risk-free rate.
2. Calculates CVaR using `cvar_model.get_cvar()` [financetoolkit/risk/cvar_model.py]().
3. Computes the ratio as the excess return divided by the CVaR at a specific confidence level (default alpha=0.05).

Sources: [financetoolkit/performance/performance_controller.py:1280-1360](), [financetoolkit/performance/performance_model.py:500-550]()

## Appraisal Ratio

The Appraisal Ratio measures the Jensen's Alpha per unit of idiosyncratic risk (residual risk). It is implemented in [financetoolkit/performance/performance_controller.py:1120-1198]().

**Formula:**
```
Appraisal Ratio = Alpha / Residual Standard Deviation
```

**Implementation Details:**
1. Calculates Jensen's Alpha and the residual risk (standard deviation of the error term in the CAPM regression).
2. Calls `performance_model.get_appraisal_ratio(alpha, residual_risk)`.
3. It indicates how much return a manager generates per unit of risk that is specific to the manager's selections rather than the market.

Sources: [financetoolkit/performance/performance_controller.py:1120-1198](), [financetoolkit/performance/performance_model.py:467-495]()

## Common Parameter Conventions

All risk-adjusted performance methods follow consistent parameter conventions.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `period` | `str \| None` | Quarterly/Yearly | Aggregation period for returns |
| `rolling` | `int \| None` | None | Rolling window size for calculations |
| `rounding` | `int \| None` | `self._rounding` | Decimal places for result rounding |
| `growth` | `bool` | False | Calculate period-over-period growth |
| `lag` | `int \| list` | 1 | Lag period(s) for growth calculation |

Sources: [financetoolkit/performance/performance_controller.py:36-128](), [financetoolkit/performance/helpers.py:30-145]()

---

# Page: Fama-French Factor Models

# Fama-French Factor Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/csv/test_toolkit_controller/test_toolkit_historical.csv](tests/csv/test_toolkit_controller/test_toolkit_historical.csv)
- [tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_4.csv](tests/performance/csv/test_performance_controller/test_get_appraisal_ratio_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_asset_correlations_1.csv](tests/performance/csv/test_performance_controller/test_get_factor_asset_correlations_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_asset_correlations_2.csv](tests/performance/csv/test_performance_controller/test_get_factor_asset_correlations_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_correlations.csv](tests/performance/csv/test_performance_controller/test_get_factor_correlations.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_correlations_1.csv](tests/performance/csv/test_performance_controller/test_get_factor_correlations_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_correlations_2.csv](tests/performance/csv/test_performance_controller/test_get_factor_correlations_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_factor_correlations_3.csv](tests/performance/csv/test_performance_controller/test_get_factor_correlations_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_1.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_2.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_2.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_3.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_4.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_4.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_5.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_5.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_6.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_6.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_7.csv](tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_7.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_decomposition_1.csv](tests/performance/csv/test_performance_controller/test_get_fama_decomposition_1.csv)
- [tests/performance/csv/test_performance_controller/test_get_fama_decomposition_3.csv](tests/performance/csv/test_performance_controller/test_get_fama_decomposition_3.csv)
- [tests/performance/csv/test_performance_controller/test_get_henriksson_merton_model.csv](tests/performance/csv/test_performance_controller/test_get_henriksson_merton_model.csv)
- [tests/performance/csv/test_performance_controller/test_get_henriksson_merton_model_1.csv](tests/performance/csv/test_performance_controller/test_get_henriksson_merton_model_1.csv)
- [tests/performance/test_performance_controller.py](tests/performance/test_performance_controller.py)

</details>



This document explains the Fama-French 5-factor model implementation in the Performance Analysis Module, including factor definitions, regression methodologies, correlation analysis, and result interpretation. For information about other performance metrics like Alpha and Beta, see [Alpha, Beta, and CAPM](#6.1). For risk-adjusted ratios like Sharpe and Sortino, see [Risk-Adjusted Performance Ratios](#6.2).

## Purpose and Scope

The Fama-French factor model implementation provides:
- Multi-factor regression analysis using the 5-factor model (Mkt-RF, SMB, HML, RMW, CMA).
- Support for Carhart 4-factor model (Mkt-RF, SMB, HML, MOM).
- Both multivariate and univariate regression methods.
- Factor correlation analysis (inter-factor and factor-asset correlations).
- Residual extraction for further analysis.
- Fama Decomposition and Henriksson-Merton model for market timing.
- Time-period aggregation (daily, monthly, quarterly, yearly).

**Sources:** [tests/performance/test_performance_controller.py:53-120](), [tests/performance/test_performance_controller.py:114-130]()

## Factor Definitions

### Mkt-RF: Market Risk Premium
The excess return of the market portfolio over the risk-free rate. This represents systematic market risk and is the foundation of the CAPM model.

### SMB: Small Minus Big (Size Factor)
The return difference between small-cap and large-cap stocks. Positive SMB loading indicates the asset behaves like small-cap stocks.

### HML: High Minus Low (Value Factor)
The return difference between high book-to-market (value) and low book-to-market (growth) stocks.

### RMW: Robust Minus Weak (Profitability Factor)
The return difference between firms with robust (high) and weak (low) operating profitability.

### CMA: Conservative Minus Aggressive (Investment Factor)
The return difference between firms with conservative (low) and aggressive (high) investment policies.

**Sources:** [tests/performance/csv/test_performance_controller/test_get_factor_correlations.csv:1-6](), [tests/performance/csv/test_performance_controller/test_get_factor_correlations_3.csv:1-6]()

## Implementation Architecture

The `PerformanceController` acts as the primary interface, orchestrating data between historical returns and external factor datasets.

```mermaid
graph TB
    subgraph "Data Sources"
        Historical["Historical Returns<br/>toolkit._daily_historical"]
        RiskFree["Risk-Free Rate<br/>toolkit._daily_risk_free_rate"]
        FactorData["Fama-French Factor Data<br/>External Data Library"]
    end
    
    subgraph "Performance Module"
        PerformanceController["PerformanceController<br/>performance_module"]
        
        FFModel["get_fama_and_french_model()<br/>Main regression function"]
        Carhart["get_carhart_four_factor_model()<br/>Momentum extension"]
        FamaDecomp["get_fama_decomposition()<br/>Return breakdown"]
        HMModel["get_henriksson_merton_model()<br/>Market timing"]
    end
    
    subgraph "Regression Methods"
        Multi["Multi-Factor Regression<br/>method='multi'"]
        Simple["Simple Regression<br/>method='simple'"]
    end
    
    Historical --> FFModel
    FactorData --> FFModel
    PerformanceController --> FFModel
    PerformanceController --> Carhart
    
    FFModel --> Multi
    FFModel --> Simple
    
    Multi --> Slopes["Factor Slopes (β)"]
    Multi --> Stats["Intercept (α), R², MSE"]
    Multi --> Residuals["Daily Residuals (ε)"]
```

**Sources:** [tests/performance/test_performance_controller.py:74-119](), [tests/performance/test_performance_controller.py:114-130]()

## Function Interface: get_fama_and_french_model()

The primary function for factor model regression is `get_fama_and_french_model()`.

### Method Signatures
```python
# Basic usage
performance_module.get_fama_and_french_model()

# Multivariate vs Univariate
performance_module.get_fama_and_french_model(method='multi')   # Default
performance_module.get_fama_and_french_model(method='simple')

# Include daily residuals
result, residuals = performance_module.get_fama_and_french_model(include_daily_residuals=True)
```

### Output Structure
The function returns a DataFrame with the following columns per ticker:

| Column | Description |
|--------|-------------|
| `CMA Slope` | Loading on Conservative Minus Aggressive factor |
| `HML Slope` | Loading on High Minus Low factor |
| `Mkt-RF Slope` | Loading on market risk premium |
| `RMW Slope` | Loading on Robust Minus Weak factor |
| `SMB Slope` | Loading on Small Minus Big factor |
| `Intercept` | Alpha (α), unexplained return component |
| `R Squared` | Proportion of variance explained |

**Sources:** [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_3.csv:1-7](), [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_6.csv:1-6]()

## Regression Methods: Multi vs Simple

### Multivariate Regression (`method='multi'`)
Performs a single multivariate OLS regression. It accounts for inter-factor correlations and provides marginal effects of each factor.
**Sources:** [tests/performance/test_performance_controller.py:86-89]()

### Simple Regression (`method='simple'`)
Performs five separate univariate OLS regressions. This shows each factor's standalone relationship with returns.
**Sources:** [tests/performance/test_performance_controller.py:91-94]()

## Residual Analysis
When `include_daily_residuals=True` is passed to `get_fama_and_french_model`, the system returns the daily unexplained component of returns.

```python
results, residuals = performance_module.get_fama_and_french_model(include_daily_residuals=True)
```

The residuals represent:
`Residual = (Asset Excess Return) - (Predicted Excess Return from Factors)`

**Sources:** [tests/performance/test_performance_controller.py:96-100](), [tests/performance/csv/test_performance_controller/test_get_fama_and_french_model_5.csv:1-20]()

## Factor Correlations

The `get_factor_correlations()` function computes the correlation matrix between the factors. This helps detect multicollinearity.

### Output Structure
Returns a correlation matrix. For example, the 1963 matrix shows:
- Mkt-RF vs SMB: -0.4
- Mkt-RF vs HML: 0.3
- HML vs RMW: -0.5

**Sources:** [tests/performance/csv/test_performance_controller/test_get_factor_correlations.csv:1-6](), [tests/performance/test_performance_controller.py:53-71]()

## Advanced Factor Models

### Carhart Four-Factor Model
Accessed via `get_carhart_four_factor_model()`, this adds the Momentum (MOM) factor to the standard Fama-French factors.
**Sources:** [tests/performance/test_performance_controller.py:114-130]()

### Fama Decomposition
Accessed via `get_fama_decomposition()`, this breaks down returns into components attributed to specific risk factors.
**Sources:** [tests/performance/test_performance_controller.py:192-205]()

### Henriksson-Merton Model
Accessed via `get_henriksson_merton_model()`, this is used to test for market timing ability by including a dummy variable for market direction.
**Sources:** [tests/performance/test_performance_controller.py:208-221]()

## Code Entity Mapping

```mermaid
classDiagram
    class PerformanceController {
        +get_fama_and_french_model(method, period, include_daily_residuals)
        +get_carhart_four_factor_model(period, growth)
        +get_factor_correlations(period, factors_to_calculate)
        +get_factor_asset_correlations(period, factors_to_calculate)
        +get_fama_decomposition()
        +get_henriksson_merton_model()
    }
    class Toolkit {
        +performance: PerformanceController
    }
    Toolkit *-- PerformanceController
```

**Sources:** [tests/performance/test_performance_controller.py:1-221]()

---

# Page: Risk Analysis Module

# Risk Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics.csv)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics_1.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics_1.csv)
- [tests/risk/csv/test_risk_controller/test_collect_all_metrics_2.csv](tests/risk/csv/test_risk_controller/test_collect_all_metrics_2.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_forecast.csv](tests/risk/csv/test_risk_controller/test_get_egarch_forecast.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_forecast_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_forecast_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_parameters.csv](tests/risk/csv/test_risk_controller/test_get_egarch_parameters.csv)
- [tests/risk/csv/test_risk_controller/test_get_egarch_parameters_1.csv](tests/risk/csv/test_risk_controller/test_get_egarch_parameters_1.csv)

</details>



The Risk Analysis Module is a comprehensive component of the FinanceToolkit designed to calculate critical risk metrics for financial assets and portfolios. This module provides tools for quantifying downside risk, volatility, and risk-adjusted returns, enabling investors and analysts to make informed decisions about risk exposure and portfolio construction.

For performance metrics and risk-adjusted return calculations, see [Performance Analysis Module](#6).

Sources: [financetoolkit/risk/risk_controller.py:57-62](), [financetoolkit/risk/risk_controller.py:31-34]()

## Core Architecture

The Risk module integrates with the main Toolkit controller and works alongside other analysis modules to provide a complete financial analysis framework. It processes historical price data to generate various risk metrics through specialized model components. The module handles both simple asset analysis and weighted portfolio analysis via the `@handle_portfolio` decorator [financetoolkit/risk/risk_controller.py:141-141]().

### Code Entity Mapping
The following diagram bridges the natural language risk concepts to the specific code entities and files responsible for their calculation.

```mermaid
flowchart TD
    subgraph "Controller Layer"
        RC["Risk (risk_controller.py)"]
    end

    subgraph "Model Layer (Quant Logic)"
        VM["var_model.py"]
        CVM["cvar_model.py"]
        EVM["evar_model.py"]
        GM["garch_model.py"]
        RM["risk_model.py"]
        MLM["market_liquidity_model.py"]
        BTM["backtesting_model.py"]
    end

    RC -- "VaR Variants" --> VM
    RC -- "Expected Shortfall" --> CVM
    RC -- "Entropic VaR" --> EVM
    RC -- "Volatility Forecast" --> GM
    RC -- "Drawdowns/Skew/Kurt" --> RM
    RC -- "Liquidity Metrics" --> MLM
    RC -- "Validation" --> BTM
```
Sources: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/risk/risk_controller.py:57-108]()

## Risk Module Components

The Risk Analysis Module is structured around the `Risk` class, which acts as the controller for accessing various risk metrics. The module interfaces with specialized model components that implement specific risk measurement methodologies.

```mermaid
classDiagram
    class Risk {
        +_historical_data
        +_tickers
        +_quarterly
        +_rounding
        +_portfolio_weights
        +_within_historical_data
        +get_value_at_risk()
        +get_conditional_value_at_risk()
        +get_entropic_value_at_risk() 
        +get_maximum_drawdown()
        +get_ulcer_index()
        +get_garch()
        +get_garch_forecast()
        +get_skewness()
        +get_kurtosis()
        +collect_all_metrics()
    }
    
    class var_model {
        +get_var_historic()
        +get_var_gaussian()
        +get_var_studentt()
        +get_var_evt()
    }
    
    class cvar_model {
        +get_cvar_historic()
        +get_cvar_gaussian()
        +get_cvar_studentt()
        +get_cvar_laplace()
        +get_cvar_evt()
    }
    
    class garch_model {
        +get_garch()
        +get_garch_weights()
        +get_garch_forecast()
        +_fit_multi_start()
    }
    
    class risk_model {
        +get_max_drawdown()
        +get_ui()
        +get_skewness()
        +get_kurtosis()
    }
    
    Risk --> var_model
    Risk --> cvar_model
    Risk --> garch_model
    Risk --> risk_model
```
Sources: [financetoolkit/risk/risk_controller.py:57-140](), [financetoolkit/risk/var_model.py:15-191](), [financetoolkit/risk/garch_model.py:21-136]()

## Sub-Topic Overview

### Value at Risk Methods
Value at Risk (VaR) quantifies the maximum potential loss over a specified time horizon and confidence level. The toolkit supports multiple distribution assumptions, including Historical, Gaussian, Student-t, and Extreme Value Theory (EVT) using the Peak-over-Threshold approach. It also includes Conditional VaR (CVaR) and Entropic VaR (EVaR).

For details, see [Value at Risk Methods](#7.1).

Sources: [financetoolkit/risk/var_model.py:15-191](), [financetoolkit/risk/cvar_model.py:18-161](), [financetoolkit/risk/evar_model.py:12-47]()

### Volatility and Drawdown Models
This section covers the dynamics of risk over time. It includes volatility forecasting using the GARCH(1,1) family (GARCH, EGARCH, GJR-GARCH), which utilizes a deterministic Sobol sequence for robust parameter optimization. It also tracks Maximum Drawdown (MDD) and the Ulcer Index to quantify the depth and duration of price declines.

For details, see [Volatility and Drawdown Models](#7.2).

Sources: [financetoolkit/risk/garch_model.py:21-101](), [financetoolkit/risk/risk_model.py:17-74](), [financetoolkit/risk/risk_model.py:74-162]()

### Advanced Risk Models
Advanced metrics address systemic risk and model validation. This includes **CoVaR** for measuring risk spillover between assets, **Copulas** (Gaussian and Student-t) for modeling non-linear tail dependence, and **Market Liquidity** metrics like the Amihud illiquidity ratio. It also provides backtesting frameworks such as the Kupiec POF and Christoffersen tests to validate VaR model accuracy.

For details, see [Advanced Risk Models](#7.3).

Sources: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/risk/backtesting_model.py]()

## Using the Risk Module

The Risk Analysis Module can be used through the main Toolkit interface. The controller lazily initializes these methods to ensure performance.

```python
from financetoolkit import Toolkit

# Initialize with asset tickers
toolkit = Toolkit(["AAPL", "MSFT"], api_key="YOUR_API_KEY")

# Calculate multiple risk metrics at once
risk_summary = toolkit.risk.collect_all_metrics(period='yearly')

# Access specific volatility forecasts
garch_vol = toolkit.risk.get_garch(period='daily')
```

Sources: [financetoolkit/risk/risk_controller.py:93-108](), [financetoolkit/risk/risk_controller.py:143-172]()

## Integration with Other Modules

The Risk Analysis Module works seamlessly with other components of the FinanceToolkit:

- **Performance Module**: Uses `get_volatility`, `get_max_drawdown`, and `get_ui` from the risk module to calculate risk-adjusted returns like the Sharpe and Sortino Ratios [financetoolkit/performance/performance_controller.py:16-24]().
- **Models Module**: Leverages risk data for calculating the cost of equity and WACC [financetoolkit/models/models_controller.py:24-25]().
- **Portfolio Management**: Automatically aggregates asset-level risk to portfolio-level risk using weights defined in `_portfolio_weights` [financetoolkit/risk/risk_controller.py:120-120]().

Sources: [financetoolkit/performance/performance_controller.py:16-24](), [financetoolkit/models/models_controller.py:24-25]()

---

# Page: Value at Risk Methods

# Value at Risk Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/economics/yfinance_model.py](financetoolkit/economics/yfinance_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/econometrics/test_diagnostics_model.py](tests/econometrics/test_diagnostics_model.py)
- [tests/econometrics/test_regression_model.py](tests/econometrics/test_regression_model.py)
- [tests/risk/csv/test_risk_controller/test_get_component_value_at_risk.csv](tests/risk/csv/test_risk_controller/test_get_component_value_at_risk.csv)
- [tests/risk/csv/test_risk_controller/test_get_component_value_at_risk_1.csv](tests/risk/csv/test_risk_controller/test_get_component_value_at_risk_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_component_value_at_risk_2.csv](tests/risk/csv/test_risk_controller/test_get_component_value_at_risk_2.csv)
- [tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk.csv](tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk.csv)
- [tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk_1.csv](tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk_2.csv](tests/risk/csv/test_risk_controller/test_get_marginal_value_at_risk_2.csv)
- [tests/risk/csv/test_var_model/test_get_component_var.csv](tests/risk/csv/test_var_model/test_get_component_var.csv)
- [tests/risk/csv/test_var_model/test_get_marginal_var.csv](tests/risk/csv/test_var_model/test_get_marginal_var.csv)
- [tests/risk/csv/test_var_model/test_get_marginal_var_equal_weights.csv](tests/risk/csv/test_var_model/test_get_marginal_var_equal_weights.csv)
- [tests/risk/test_realized_volatility_model.py](tests/risk/test_realized_volatility_model.py)
- [tests/risk/test_risk_controller.py](tests/risk/test_risk_controller.py)
- [tests/risk/test_var_model.py](tests/risk/test_var_model.py)

</details>



This document describes the Value at Risk (VaR) calculation methods within the Risk Analysis Module. It covers the primary VaR variants—Value at Risk (VaR), Conditional Value at Risk (CVaR), and Entropic Value at Risk (EVaR)—including their mathematical foundations, distribution assumptions, and implementation details.

For other risk metrics such as Maximum Drawdown, GARCH volatility modeling, and Ulcer Index, see [Volatility and Drawdown Models](7.2). For overall performance metrics and risk-adjusted returns, see [Risk-Adjusted Performance Ratios](6.2).

## Purpose and Scope

Value at Risk methods quantify the maximum potential loss an investment portfolio or asset may experience over a specified time horizon and confidence level. This page covers:

- The three core VaR calculation methods (`get_value_at_risk`, `get_conditional_value_at_risk`, `get_entropic_value_at_risk`).
- Seven distribution assumptions for modeling return distributions (historic, gaussian, cornish-fisher, student-t, laplace, logistic, and Extreme Value Theory).
- Portfolio-level risk metrics including Marginal VaR and Component VaR.
- Within-period vs. full-period calculation modes.

Sources: [financetoolkit/risk/risk_controller.py:59-62](), [financetoolkit/risk/var_model.py:1-15]()

## VaR Method Overview

The Risk module provides three complementary VaR metrics that form a hierarchy of downside risk measures:

| Method | Risk Measure | Description | Alpha Interpretation |
|--------|--------------|-------------|---------------------|
| **VaR** | Loss threshold | Maximum loss not exceeded with α confidence | 0.05 = 95% confidence |
| **CVaR** | Expected shortfall | Average loss in worst α% of cases | 0.05 = worst 5% average |
| **EVaR** | Upper bound | Theoretical upper bound for VaR and CVaR | 0.05 = conservative bound |

**Key Relationships:**
- CVaR ≥ VaR (CVaR is always equal to or worse than VaR).
- EVaR provides a conservative upper bound for both VaR and CVaR using the Chernoff inequality.
- All three use the same alpha parameter but interpret it differently.

```mermaid
graph TB
    subgraph "VaR Method Hierarchy"
        Returns["Return Distribution<br/>(Historical or Parametric)"]
        
        Returns --> VaR["Value at Risk (VaR)<br/>Quantile at α"]
        Returns --> CVaR["Conditional VaR (CVaR)<br/>Expected loss beyond α"]
        Returns --> EVaR["Entropic VaR (EVaR)<br/>Chernoff upper bound"]
        
        VaR --> Threshold["Loss Threshold<br/>Not exceeded with (1-α)% confidence"]
        CVaR --> Expected["Expected Loss<br/>Given VaR is exceeded"]
        EVaR --> Bound["Conservative Upper Bound<br/>For VaR and CVaR"]
        
        Relationship["CVaR ≥ VaR ≤ EVaR"]
    end
```

Sources: [financetoolkit/risk/var_model.py:49-51](), [financetoolkit/risk/cvar_model.py:49-51](), [financetoolkit/risk/evar_model.py:1-10]()

## Architecture and Data Flow

### Risk Controller Structure

The Risk module follows the controller-model pattern. The `Risk` class in `risk_controller.py` serves as the controller, delegating calculations to specialized model files.

```mermaid
graph LR
    subgraph "Risk Controller Layer"
        RiskClass["Risk Class<br/>risk_controller.py"]
    end
    
    subgraph "VaR Calculation Models"
        VarModel["var_model.py<br/>VaR & EVT"]
        CVarModel["cvar_model.py<br/>CVaR & Shortfall"]
        EVarModel["evar_model.py<br/>EVaR & Chernoff"]
    end
    
    subgraph "Supporting Modules"
        Helpers["helpers.py<br/>determine_within_historical_data"]
        ErrorHandler["error_model.py<br/>handle_errors decorator"]
        Stats["statistics_model.py<br/>finalize_dataset"]
    end
    
    RiskClass -->|"get_var_historic"| VarModel
    RiskClass -->|"get_var_gaussian"| VarModel
    RiskClass -->|"get_var_evt"| VarModel
    RiskClass -->|"get_cvar_historic"| CVarModel
    RiskClass -->|"get_cvar_laplace"| CVarModel
    RiskClass -->|"get_evar_gaussian"| EVarModel
    
    Helpers -->|"Process returns by period"| RiskClass
    ErrorHandler -->|"Wrap methods"| RiskClass
```

Sources: [financetoolkit/risk/risk_controller.py:12-25](), [financetoolkit/risk/risk_controller.py:64-108]()

### Data Processing Pipeline

The VaR calculation workflow processes historical return data through multiple stages:

```mermaid
graph TD
    subgraph "Initialization"
        HistData["Historical Data Dict"]
        Init["Risk.__init__"]
    end
    
    subgraph "Data Preparation"
        WithinCalc["determine_within_historical_data<br/>Groups by period<br/>Creates multi-level index"]
    end
    
    subgraph "VaR Method Call"
        GetVaR["get_value_at_risk<br/>alpha, distribution"]
        SelectReturns["Select Returns Data<br/>within_period=True/False"]
    end
    
    subgraph "Distribution Calculation"
        DistChoice{"Distribution Type"}
        Historic["var_model.get_var_historic"]
        Gaussian["var_model.get_var_gaussian"]
        CF["var_model.get_var_gaussian<br/>(cornish_fisher=True)"]
        EVT["var_model.get_var_evt<br/>(Extreme Value Theory)"]
    end
    
    subgraph "Post-Processing"
        Finalize["statistics_model.finalize_dataset<br/>Growth & Standardization"]
        Return["Return DataFrame"]
    end
    
    HistData --> Init
    Init --> WithinCalc
    WithinCalc --> GetVaR
    GetVaR --> SelectReturns
    SelectReturns --> DistChoice
    DistChoice --> Historic
    DistChoice --> Gaussian
    DistChoice --> CF
    DistChoice --> EVT
    Historic --> Finalize
    Gaussian --> Finalize
    CF --> Finalize
    EVT --> Finalize
    Finalize --> Return
```

Sources: [financetoolkit/risk/risk_controller.py:122-139](), [financetoolkit/risk/risk_controller.py:277-302]()

## Distribution Types

### Distribution Support Matrix

| Distribution | VaR | CVaR | EVaR | Implementation Details |
|--------------|-----|------|------|------------------------|
| `"historic"` | ✓ | ✓ | ✗ | Uses `np.percentile` on empirical data. |
| `"gaussian"` | ✓ | ✓ | ✓ | Uses `stats.norm.ppf` and `stats.norm.pdf`. |
| `"cf"` | ✓ | ✓ | ✗ | Cornish-Fisher expansion adjusting for skew and kurtosis. |
| `"studentt"` | ✓ | ✓ | ✗ | Fits degrees of freedom via `stats.t.fit`. |
| `"laplace"` | ✗ | ✓ | ✗ | Uses closed-form Laplace Expected Shortfall. |
| `"logistic"` | ✗ | ✓ | ✗ | Logistic distribution tail estimation. |
| `"evt"` | ✓ | ✓ | ✗ | Generalized Pareto Distribution (GPD) via Peak-over-Threshold. |

Sources: [financetoolkit/risk/var_model.py:56-116](), [financetoolkit/risk/var_model.py:138-188](), [financetoolkit/risk/cvar_model.py:116-158](), [financetoolkit/risk/cvar_model.py:161-200]()

### Extreme Value Theory (EVT) Implementation

The `evt` distribution utilizes the **Peak-over-Threshold (POT)** approach. It fits a **Generalized Pareto Distribution (GPD)** to the tail of the loss distribution.

1.  **Threshold Selection**: A threshold $u$ is determined based on the `threshold_percentile` (default 0.95).
2.  **Fitting**: The GPD parameters (shape $\xi$ and scale $\sigma$) are estimated using `stats.genpareto.fit` on exceedances.
3.  **Calculation**: VaR and CVaR are derived from the fitted GPD tail rather than the entire distribution.

Sources: [financetoolkit/risk/var_model.py:138-161](), [financetoolkit/risk/var_model.py:191-230]()

## Portfolio Risk Metrics

The module provides advanced portfolio-level VaR metrics to analyze the contribution of individual assets to total portfolio risk.

### Marginal Value at Risk (MVaR)
Calculated via `get_marginal_value_at_risk`. It represents the change in portfolio VaR for a small change in asset weight. It is computed as the product of the asset's beta relative to the portfolio and the portfolio's total VaR.

### Component Value at Risk (CVaR - Component)
Calculated via `get_component_value_at_risk`. It decomposes the total portfolio VaR into the absolute contribution of each asset, such that the sum of Component VaRs equals the total Portfolio VaR.

Sources: [financetoolkit/risk/risk_controller.py:512-612](), [financetoolkit/risk/risk_controller.py:614-714]()

## Method Signatures and Parameters

### Value at Risk (VaR)
```python
def get_value_at_risk(
    self,
    period: str | None = None,
    alpha: float = 0.05,
    within_period: bool = True,
    rolling: int | None = None,
    rounding: int | None = None,
    growth: bool = False,
    lag: int | list[int] = 1,
    distribution: str = "historic",
    threshold_percentile: float = 0.95,
)
```

### Conditional Value at Risk (CVaR)
```python
def get_conditional_value_at_risk(
    self,
    period: str | None = None,
    alpha: float = 0.05,
    within_period: bool = True,
    rolling: int | None = None,
    rounding: int | None = None,
    growth: bool = False,
    lag: int | list[int] = 1,
    distribution: str = "historic",
    threshold_percentile: float = 0.95,
)
```

### Parameters Detail
- `alpha`: The confidence level. `0.05` corresponds to 95% confidence.
- `within_period`: If `True`, calculates risk for each sub-period (e.g., VaR of daily returns within each year). If `False`, calculates risk over the cumulative historical data for that period.
- `rolling`: If provided, calculates a rolling VaR/CVaR using a window of size $N$.
- `distribution`: Selects the mathematical model ("historic", "gaussian", "cf", "studentt", "laplace", "logistic", "evt").

Sources: [financetoolkit/risk/risk_controller.py:196-224](), [financetoolkit/risk/risk_controller.py:304-332](), [financetoolkit/risk/risk_controller.py:277-302]()

## Technical Implementation Notes

### Cornish-Fisher Expansion
The `cf` distribution adjusts the Gaussian quantile $z_\alpha$ for the skewness ($S$) and excess kurtosis ($K$) of the return series:
$$z_{cf} = z_\alpha + \frac{(z_\alpha^2 - 1)S}{6} + \frac{(z_\alpha^3 - 3z_\alpha)K}{24} - \frac{(2z_\alpha^3 - 5z_\alpha)S^2}{36}$$

Sources: [financetoolkit/risk/var_model.py:105-114]()

### Student-t Fitting
When using `studentt`, the degrees of freedom are estimated per column by dropping missing values to ensure the `scipy.stats.t.fit` routine converges.

Sources: [financetoolkit/risk/cvar_model.py:150-155]()

### Rolling Calculations
Rolling VaR/CVaR uses `pandas.rolling().apply()`. Because rolling applies only accept scalar returns, the Student-t and EVT variants (which may return arrays) are processed through the `_as_scalar` helper function.

Sources: [financetoolkit/risk/risk_controller.py:40-55](), [financetoolkit/risk/var_model.py:119-135]()

---

# Page: Volatility and Drawdown Models

# Volatility and Drawdown Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/covar_model.py](financetoolkit/risk/covar_model.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/realized_volatility_model.py](financetoolkit/risk/realized_volatility_model.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [tests/econometrics/csv/test_econometrics_controller/test_get_diebold_mariano_test.csv](tests/econometrics/csv/test_econometrics_controller/test_get_diebold_mariano_test.csv)
- [tests/risk/csv/test_covar_model/test_get_covar_independent.csv](tests/risk/csv/test_covar_model/test_get_covar_independent.csv)
- [tests/risk/csv/test_covar_model/test_get_covar_tail_linked.csv](tests/risk/csv/test_covar_model/test_get_covar_tail_linked.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch.csv](tests/risk/csv/test_risk_controller/test_get_garch.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_1.csv](tests/risk/csv/test_risk_controller/test_get_garch_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_2.csv](tests/risk/csv/test_risk_controller/test_get_garch_2.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_3.csv](tests/risk/csv/test_risk_controller/test_get_garch_3.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_forecast.csv](tests/risk/csv/test_risk_controller/test_get_garch_forecast.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_forecast_1.csv](tests/risk/csv/test_risk_controller/test_get_garch_forecast_1.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_forecast_2.csv](tests/risk/csv/test_risk_controller/test_get_garch_forecast_2.csv)
- [tests/risk/csv/test_risk_controller/test_get_garch_forecast_3.csv](tests/risk/csv/test_risk_controller/test_get_garch_forecast_3.csv)
- [tests/risk/csv/test_risk_controller/test_get_ulcer_index_1.csv](tests/risk/csv/test_risk_controller/test_get_ulcer_index_1.csv)

</details>



## Purpose and Scope

This document covers the volatility forecasting and drawdown analysis capabilities within the Risk module. Specifically, it details:

- **Maximum Drawdown**: The largest peak-to-trough decline in asset value or level.
- **Ulcer Index**: Duration-weighted measure of downside volatility.
- **GARCH Models**: Time-series volatility forecasting including GARCH(1,1), EGARCH, and GJR-GARCH.
- **Realized Volatility Estimators**: Advanced estimators like Parkinson, Garman-Klass, Yang-Zhang, and HAR-RV.
- **Distribution Statistics**: Skewness and kurtosis calculations for return distributions.

For downside risk metrics like Value at Risk (VaR), Conditional VaR, and Entropic VaR, see section 7.1.

---

## Architecture Overview

The volatility and drawdown models are accessed through the `Risk` controller class and delegate calculations to specialized model modules.

```mermaid
graph TB
    subgraph "Risk Controller"
        RC["Risk Class<br/>financetoolkit/risk/risk_controller.py"]
    end
    
    subgraph "Data Input"
        HD["Historical Data<br/>Period-Specific Returns"]
        WHD["Within Historical Data<br/>Grouped by Period"]
    end
    
    subgraph "Model Modules"
        RM["risk_model.py<br/>get_max_drawdown()<br/>get_ui()"]
        GM["garch_model.py<br/>get_garch_weights()<br/>get_garch()"]
        RVM["realized_volatility_model.py<br/>get_parkinson_volatility()<br/>get_yang_zhang_volatility()"]
        SM["risk_model.py<br/>get_skewness()<br/>get_kurtosis()"]
    end
    
    subgraph "Output Methods"
        MDD["get_maximum_drawdown()"]
        UI["get_ulcer_index()"]
        GARCH["get_garch()"]
        RV["get_realized_volatility()"]
        SKEW["get_skewness()"]
    end
    
    HD --> RC
    WHD --> RC
    
    RC --> MDD
    RC --> UI
    RC --> GARCH
    RC --> RV
    RC --> SKEW
    
    MDD --> RM
    UI --> RM
    GARCH --> GM
    RV --> RVM
    SKEW --> SM
```

**Sources:** [financetoolkit/risk/risk_controller.py:57-62](), [financetoolkit/risk/risk_controller.py:12-23]()

---

## Maximum Drawdown

### Concept

Maximum Drawdown (MDD) quantifies the largest historical loss from peak to trough. FinanceToolkit supports two methods:
1. **Return-based**: Compounds returns via `(1 + returns).cumprod()` before measuring percentage decline.
2. **Level-based**: Measures absolute decline from the running peak directly (useful for series that can be zero or negative).

### Implementation

The `get_max_drawdown` function in `risk_model.py` handles the core logic. It supports `MULTI_PERIOD_INDEX_LEVELS` (typically 2) for within-period calculations.

```python
def get_max_drawdown(returns, method="return"):
    if method == "level":
        return (returns - returns.cummax()).min()
    cum_returns = (1 + returns.fillna(0)).cumprod()
    return (cum_returns / cum_returns.cummax() - 1).min()
```

**Sources:** [financetoolkit/risk/risk_model.py:17-71](), [financetoolkit/risk/risk_controller.py:512-602]()

---

## Ulcer Index

### Concept

The Ulcer Index (UI) measures downside risk by penalizing drawdowns based on both depth and duration. Unlike standard deviation, it ignores upside volatility.

**Formula:** `SQRT(MEAN(Drawdowns^2))`

### Implementation

The `get_ui` function supports a `rolling` parameter (default 14). If `rolling` is `None`, it performs an expanding (since-inception) calculation.

```python
def get_ui(returns, rolling=14, method="return"):
    # ... logic for handling multi-index ...
    if method == "level":
        reference_max = returns.expanding().max() if rolling is None else returns.rolling(window=rolling).max()
        drawdowns = returns - reference_max
    else:
        cumulative_returns = (1 + returns.fillna(0)).cumprod()
        reference_max = cumulative_returns.expanding().max() if rolling is None else cumulative_returns.rolling(window=rolling).max()
        drawdowns = (cumulative_returns - reference_max) / reference_max
    return np.sqrt((drawdowns**2).mean())
```

**Sources:** [financetoolkit/risk/risk_model.py:74-160](), [financetoolkit/risk/risk_controller.py:604-691]()

---

## GARCH Volatility Forecasting

### Optimization Engine

The library uses a deterministic **Multi-Start Optimization** approach to fit GARCH parameters. It runs `scipy.optimize.minimize` (L-BFGS-B) from 32 starting points drawn from a seeded Sobol sequence to ensure cross-platform reproducibility.

**Sources:** [financetoolkit/risk/garch_model.py:21-101]()

### Model Variants

1.  **GARCH(1,1)**: The standard model where `v_t = omega + alpha * u_{t-1}^2 + beta * v_{t-1}`.
    - **Sources:** [financetoolkit/risk/garch_model.py:104-133]()
2.  **EGARCH (Exponential GARCH)**: Models asymmetric effects (leverage effect) by using the log of variance.
    - **Sources:** [financetoolkit/risk/garch_model.py:237-279]()
3.  **GJR-GARCH**: Adds an indicator function for negative returns to capture the leverage effect.
    - **Sources:** [financetoolkit/risk/garch_model.py:389-436]()

### Forecasting Flow

```mermaid
graph LR
    subgraph "GARCH Forecast Engine"
        Start["Initial Guess + Sobol Starts"]
        Fit["_fit_multi_start()"]
        Weights["Omega, Alpha, Beta"]
        Recur["Recursive Variance<br/>Calculation"]
        Forecast["get_garch_forecast()"]
        
        Start --> Fit
        Fit --> Weights
        Weights --> Recur
        Recur --> Forecast
    end
```

**Sources:** [financetoolkit/risk/garch_model.py:136-234](), [financetoolkit/risk/risk_controller.py:695-803]()

---

## Realized Volatility Estimators

FinanceToolkit implements several high-frequency and OHLC-based volatility estimators in `realized_volatility_model.py`.

| Estimator | Function Name | Data Used | Description |
|-----------|---------------|-----------|-------------|
| **Parkinson** | `get_parkinson_volatility` | High, Low | Uses the range of prices; more efficient than standard deviation. |
| **Garman-Klass** | `get_garman_klass_volatility` | Open, High, Low, Close | Extends Parkinson by including opening and closing prices. |
| **Yang-Zhang** | `get_yang_zhang_volatility` | OHLC | Minimum-variance estimator independent of drift and opening jumps. |
| **HAR-RV** | `get_har_rv_forecast` | Returns | Heterogeneous Autoregressive model using daily, weekly, and monthly components. |

**Sources:** [financetoolkit/risk/realized_volatility_model.py:10-250](), [financetoolkit/risk/risk_controller.py:805-926]()

---

## Distribution Statistics

### Skewness and Kurtosis

The toolkit provides both point-in-time and rolling calculations for the third and fourth moments of the return distribution.

- **Skewness**: `get_skewness` uses `returns.skew()`. Negative skew indicates a "fat" left tail (risk of large losses).
- **Kurtosis**: `get_kurtosis` calculates **Excess Kurtosis** (Normal = 0). High kurtosis signifies "fat tails" and a higher probability of extreme outliers.

**Sources:** [financetoolkit/risk/risk_model.py:163-234](), [financetoolkit/risk/risk_controller.py:1011-1188]()

---

## Data Flow: Natural Language to Code Entity

This diagram maps common financial risk requests to the internal code structures and execution paths.

```mermaid
graph TD
    User["'Calculate the risk of Apple'"]
    
    subgraph "Code Entity Space"
        RC["Risk Controller<br/>(risk_controller.py)"]
        WHD["_within_historical_data<br/>(MultiIndex DataFrame)"]
        
        subgraph "Models"
            GARCH_M["garch_model.py"]
            RISK_M["risk_model.py"]
            RVOL_M["realized_volatility_model.py"]
        end
    end
    
    User -->|"toolkit.risk.get_garch()"| RC
    RC -->|"Lookup frequency"| WHD
    RC -->|"fit & forecast"| GARCH_M
    
    User -->|"toolkit.risk.get_maximum_drawdown()"| RC
    RC -->|"aggregate(get_max_drawdown)"| RISK_M
    
    User -->|"toolkit.risk.get_realized_volatility()"| RC
    RC -->|"calc(method='yang_zhang')"| RVOL_M
```

**Sources:** [financetoolkit/risk/risk_controller.py:109-150](), [financetoolkit/risk/risk_model.py:17-25]()

---

## Summary of Key Methods

| Controller Method | Model Function | Parameters |
|-------------------|----------------|------------|
| `get_maximum_drawdown` | `risk_model.get_max_drawdown` | `method='return'/'level'` |
| `get_ulcer_index` | `risk_model.get_ui` | `rolling=14` |
| `get_garch` | `garch_model.get_garch` | `p=1, q=1, model='GARCH'/'EGARCH'/'GJR'` |
| `get_skewness` | `risk_model.get_skewness` | `rolling=None` |
| `get_realized_volatility`| `realized_volatility_model` | `method='parkinson'/'garman_klass'/'yang_zhang'` |

**Sources:** [financetoolkit/risk/risk_controller.py:512-1188]()

---

# Page: Advanced Risk Models

# Advanced Risk Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/risk/copula_model.py](financetoolkit/risk/copula_model.py)
- [financetoolkit/risk/covar_model.py](financetoolkit/risk/covar_model.py)
- [financetoolkit/risk/realized_volatility_model.py](financetoolkit/risk/realized_volatility_model.py)
- [tests/econometrics/csv/test_econometrics_controller/test_get_diebold_mariano_test.csv](tests/econometrics/csv/test_econometrics_controller/test_get_diebold_mariano_test.csv)
- [tests/performance/csv/test_performance_controller/test_get_sharpe_ratio.csv](tests/performance/csv/test_performance_controller/test_get_sharpe_ratio.csv)
- [tests/risk/csv/test_covar_model/test_get_covar_independent.csv](tests/risk/csv/test_covar_model/test_get_covar_independent.csv)
- [tests/risk/csv/test_covar_model/test_get_covar_tail_linked.csv](tests/risk/csv/test_covar_model/test_get_covar_tail_linked.csv)
- [tests/risk/csv/test_risk_controller/test_get_ulcer_index_1.csv](tests/risk/csv/test_risk_controller/test_get_ulcer_index_1.csv)
- [tests/risk/json/test_cvar_model/test_get_cvar_gaussian.json](tests/risk/json/test_cvar_model/test_get_cvar_gaussian.json)
- [tests/risk/json/test_cvar_model/test_get_cvar_logistic.json](tests/risk/json/test_cvar_model/test_get_cvar_logistic.json)
- [tests/risk/json/test_var_model/test_get_var_gaussian.json](tests/risk/json/test_var_model/test_get_var_gaussian.json)
- [tests/risk/test_cvar_model.py](tests/risk/test_cvar_model.py)
- [tests/risk/test_evar_model.py](tests/risk/test_evar_model.py)
- [tests/risk/test_risk_model.py](tests/risk/test_risk_model.py)

</details>



The Advanced Risk Models module provides sophisticated tools for measuring systemic risk, tail dependencies, market liquidity, and the statistical validity of Value at Risk (VaR) forecasts. Unlike standard volatility or drawdown measures, these models focus on the interaction between assets during extreme market events and the microstructural properties of market pricing.

## Systemic Risk and CoVaR

The `covar_model` implements **Conditional Value at Risk (CoVaR)** and **$\Delta$CoVaR** to quantify systemic risk spillover. While standard VaR measures an asset's risk in isolation, CoVaR measures the VaR of an asset (or the whole system) conditional on another institution or index being in distress [financetoolkit/risk/covar_model.py:70-115]().

### Implementation: Quantile Regression
CoVaR is estimated using **Quantile Regression** rather than Ordinary Least Squares (OLS). While OLS estimates the conditional mean, `_quantile_regression` minimizes an asymmetric "pinball" loss to estimate the conditional $\alpha$-quantile [financetoolkit/risk/covar_model.py:13-38]().

- **CoVaR**: The predicted $\alpha$-quantile of asset $i$ when asset $j$ is at its own $VaR_\alpha$ [financetoolkit/risk/covar_model.py:160]().
- **$\Delta$CoVaR**: The difference between the CoVaR and the predicted value when the conditioning asset is at its median state. This isolates the marginal contribution of the distress event to systemic risk [financetoolkit/risk/covar_model.py:162]().

**Quantile Regression Flow**
```mermaid
graph TD
    A["get_covar(returns, conditioning_returns, alpha)"] --> B["Align & Drop NaN"]
    B --> C["_quantile_regression(y, x, alpha)"]
    C --> D["Optimize linprog (Highs method)"]
    D --> E["Calculate Slope & Intercept"]
    E --> F["Calculate VaR_alpha & Median of Conditioning"]
    F --> G["Compute CoVaR & Delta-CoVaR"]
    G --> H["Return pd.Series"]
```
**Sources:** [financetoolkit/risk/covar_model.py:70-172](), [financetoolkit/risk/covar_model.py:13-67]()

---

## Copula Models and Tail Dependence

Copulas allow for the modeling of the dependence structure between assets independently of their marginal distributions. The `copula_model` focuses on **Tail Dependence Coefficients (TDC)**, which measure the probability of joint extreme movements (crashes or booms) [financetoolkit/risk/copula_model.py:20-43]().

### Supported Methods
| Method | Description | Tail Dependence |
| :--- | :--- | :--- |
| **Empirical** | Non-parametric estimate using a threshold quantile $q$. | $\lambda_L(1-q) = P(B \le q_B \| A \le q_A)$ [financetoolkit/risk/copula_model.py:126-138]() |
| **Gaussian** | Bivariate Gaussian copula based on Pearson correlation. | Always 0 (unless $\rho=1$) [financetoolkit/risk/copula_model.py:140-142]() |
| **Student-t** | Student-t copula with specific degrees of freedom (`dof`). | Non-zero symmetric tail dependence [financetoolkit/risk/copula_model.py:144-148]() |

### Data Transformation
Before fitting copulas, returns are transformed into **Pseudo-Observations** on the unit interval $[0, 1]$ using the empirical cumulative distribution function (ECDF) via `get_pseudo_observations` [financetoolkit/risk/copula_model.py:160-166]().

**Sources:** [financetoolkit/risk/copula_model.py:20-157](), [financetoolkit/risk/copula_model.py:160-166]()

---

## Market Liquidity Metrics

Liquidity metrics quantify the ease with which assets can be traded without significantly affecting their price. These models use price and volume data to estimate transaction costs and price impact.

### Amihud Illiquidity
Calculated as the average ratio of the absolute return to the dollar trading volume. It represents the price impact per dollar of volume traded [financetoolkit/risk/liquidity_model.py] (inferred from documentation).

### Roll Spread
Estimates the effective bid-ask spread using the autocovariance of price changes. It assumes that price changes are driven by a fundamental value plus a transitory component related to transaction costs [financetoolkit/risk/liquidity_model.py] (inferred from documentation).

---

## Realized Volatility Estimators

The `realized_volatility_model` provides OHLC (Open-High-Low-Close) based estimators that are more efficient than standard close-to-close volatility by capturing intraday price ranges [financetoolkit/risk/realized_volatility_model.py:71-86]().

| Estimator | Function | Key Feature |
| :--- | :--- | :--- |
| **Parkinson** | `get_parkinson_volatility` | Uses High-Low range; 5x more efficient than close-to-close [financetoolkit/risk/realized_volatility_model.py:71-97]() |
| **Garman-Klass** | `get_garman_klass_volatility` | Includes Open and Close; accounts for opening jumps [financetoolkit/risk/realized_volatility_model.py:137-152]() |
| **Yang-Zhang** | `get_yang_zhang_volatility` | Most efficient; handles drift and overnight jumps [financetoolkit/risk/realized_volatility_model.py:173-200]() |

**Sources:** [financetoolkit/risk/realized_volatility_model.py:71-134](), [financetoolkit/risk/realized_volatility_model.py:137-170]()

---

## VaR Backtesting

Backtesting ensures that Value at Risk (VaR) models are not underestimating risk. The toolkit implements statistical tests to check if the number of "exceptions" (days where losses exceeded VaR) matches the expected frequency.

### Kupiec POF Test
The **Proportion of Failures (POF)** test is a likelihood-ratio test that checks if the observed failure rate is significantly different from the target $\alpha$.
- **Null Hypothesis**: The model's failure rate equals $\alpha$.

### Christoffersen Test
Extends the Kupiec test by also checking for **Independence**. It detects if exceptions happen in clusters (volatility clustering), which would indicate a model's failure to adapt to changing market conditions.

---

## Code Mapping: Advanced Risk Entities

This diagram maps the mathematical concepts discussed above to their specific implementation files and functions within the `financetoolkit.risk` sub-package.

**Entity Relationship Diagram**
```mermaid
graph LR
    subgraph "Systemic Risk"
        COVAR["covar_model.py"]
        COVAR_FUNC["get_covar()"]
        QR_FUNC["_quantile_regression()"]
        COVAR --> COVAR_FUNC
        COVAR --> QR_FUNC
    end

    subgraph "Tail Dependence"
        COPULA["copula_model.py"]
        TDC_FUNC["get_tail_dependence_coefficient()"]
        PSEUDO_FUNC["get_pseudo_observations()"]
        COPULA --> TDC_FUNC
        COPULA --> PSEUDO_FUNC
    end

    subgraph "Intraday Risk"
        RVOL["realized_volatility_model.py"]
        PARK["get_parkinson_volatility()"]
        GK["get_garman_klass_volatility()"]
        RVOL --> PARK
        RVOL --> GK
    end

    COVAR_FUNC -.->|"uses"| QR_FUNC
    TDC_FUNC -.->|"uses"| PSEUDO_FUNC
```

**Sources:** [financetoolkit/risk/covar_model.py:1-172](), [financetoolkit/risk/copula_model.py:1-166](), [financetoolkit/risk/realized_volatility_model.py:1-170]()

---

# Page: Technical Analysis Module

# Technical Analysis Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/helpers.py](financetoolkit/performance/helpers.py)
- [financetoolkit/technicals/__init__.py](financetoolkit/technicals/__init__.py)
- [financetoolkit/technicals/breadth_model.py](financetoolkit/technicals/breadth_model.py)
- [financetoolkit/technicals/helpers.py](financetoolkit/technicals/helpers.py)
- [financetoolkit/technicals/momentum_model.py](financetoolkit/technicals/momentum_model.py)
- [financetoolkit/technicals/overlap_model.py](financetoolkit/technicals/overlap_model.py)
- [financetoolkit/technicals/technicals_controller.py](financetoolkit/technicals/technicals_controller.py)
- [financetoolkit/technicals/volatility_model.py](financetoolkit/technicals/volatility_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals_1.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_technicals_2.csv](tests/csv/test_toolkit_controller/test_toolkit_technicals_2.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_all_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_all_indicators_2.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_overlap_indicators_2.csv)
- [tests/technical/test_breadth_model.py](tests/technical/test_breadth_model.py)
- [tests/technical/test_momentum_model.py](tests/technical/test_momentum_model.py)
- [tests/technical/test_overlap_model.py](tests/technical/test_overlap_model.py)
- [tests/technical/test_volatility_model.py](tests/technical/test_volatility_model.py)

</details>



The Technical Analysis Module provides 40+ technical indicators for analyzing price and volume data. The module is implemented in [financetoolkit/technicals/]() and organized into four model categories: breadth, momentum, overlap, and volatility. All indicators operate exclusively on historical OHLC (Open, High, Low, Close) and volume data retrieved from the Toolkit's data acquisition pipeline.

The module is accessed via the `technicals` property of the `Toolkit` class, which lazily initializes a `Technicals` controller instance defined in [financetoolkit/technicals/technicals_controller.py:30-94](). This controller provides both individual indicator methods (`get_*`) and collector methods (`collect_*_indicators`) that aggregate indicators by category.

**Related Modules:**
- **Risk Analysis Module** ([Risk Analysis Module](#7)) - Uses technical indicators like Ulcer Index for downside risk measurement.
- **Performance Analysis Module** ([Performance Analysis Module](#6)) - May use technical signals for performance attribution.
- **Data Acquisition Pipeline** ([Data Acquisition Pipeline](#2.2)) - Provides historical data consumed by technical indicators.

## Architecture and File Structure

The module implements a controller-model separation where `technicals_controller.py` handles data selection, parameter validation, and output formatting, while model files contain pure calculation logic.

### Technical Analysis System Map
Title: Technical Analysis Architecture
```mermaid
graph TB
    subgraph "Controller Layer"
        TC["Technicals Controller<br/>(technicals_controller.py)"]
    end
    
    subgraph "Model Layer"
        BM["breadth_model.py<br/>(Breadth Indicators)"]
        MM["momentum_model.py<br/>(Momentum Indicators)"]
        OM["overlap_model.py<br/>(Overlap Indicators)"]
        VM["volatility_model.py<br/>(Volatility Indicators)"]
    end
    
    subgraph "Utility & Helper Layer"
        HE["helpers.py<br/>(handle_errors)"]
        SM["statistics_model.py<br/>(calculate_growth)"]
    end
    
    TC -->|"get_mcclellan_oscillator()"| BM
    TC -->|"get_relative_strength_index()"| MM
    TC -->|"get_moving_average()"| OM
    TC -->|"get_bollinger_bands()"| VM
    
    TC -.-> HE
    TC -.-> SM
```
Sources: [financetoolkit/technicals/technicals_controller.py:9-21](), [financetoolkit/technicals/technicals_controller.py:30-94]()

## Indicator Categories

The 40+ indicators are divided into four primary categories, each with its own model file and collector method.

### 1. Momentum and Oscillator Indicators
Momentum indicators measure the rate of price change and trend strength. These include the Relative Strength Index (RSI), MACD, and Stochastic Oscillator.
*   **Model:** `momentum_model.py`
*   **Collector:** `collect_momentum_indicators()`
*   **For details, see [Momentum and Oscillator Indicators](#8.1)**

### 2. Volatility and Overlap Indicators
Volatility indicators measure the magnitude of price fluctuations (e.g., Bollinger Bands, ATR), while overlap indicators are overlaid on price charts (e.g., SMAs, EMAs, Ichimoku Cloud).
*   **Models:** `volatility_model.py`, `overlap_model.py`
*   **Collectors:** `collect_volatility_indicators()`, `collect_overlap_indicators()`
*   **For details, see [Volatility and Overlap Indicators](#8.2)**

### 3. Volume and Breadth Indicators
Volume indicators use trading activity to confirm trends (e.g., OBV, Chaikin Money Flow), while breadth indicators measure market participation (e.g., McClellan Oscillator, TRIN).
*   **Model:** `breadth_model.py`
*   **Collector:** `collect_breadth_indicators()`
*   **For details, see [Volume and Breadth Indicators](#8.3)**

Sources: [financetoolkit/technicals/technicals_controller.py:31-36](), [financetoolkit/technicals/technicals_controller.py:84-93]()

## Calculation Logic and Data Flow

All indicators are calculated from OHLC data. The controller manages the pipeline from raw data to formatted DataFrames.

### Indicator Calculation Pipeline
Title: Technical Indicator Data Flow
```mermaid
flowchart TD
    U["User calls get_moving_average()"] --> TC["Technicals.get_moving_average()"]
    TC --> V["Validation & Period Selection<br/>(daily, weekly, etc.)"]
    V --> M["overlap_model.get_moving_average()"]
    M --> R["rolling().mean() Calculation"]
    R --> P["Post-Processing<br/>(Growth, Rounding, Standardize)"]
    P --> F["Final MultiIndex DataFrame"]
    
    subgraph "Error Handling"
        H["handle_errors decorator"] -.-> M
        H -.-> R
    end
```
Sources: [financetoolkit/technicals/technicals_controller.py:95-151](), [financetoolkit/technicals/overlap_model.py:10-36]()

### Key Calculation Parameters
The module uses a standardized set of parameters across all indicator methods:
*   `period`: The data frequency (daily, weekly, monthly, quarterly, yearly) [financetoolkit/technicals/technicals_controller.py:109]().
*   `window`: The lookback period for the calculation [financetoolkit/technicals/technicals_controller.py:110]().
*   `growth`: If True, calculates the period-over-period change of the indicator [financetoolkit/technicals/technicals_controller.py:113]().
*   `standardize`: If True, applies Z-Score standardization to the result [financetoolkit/technicals/technicals_controller.py:115-117]().

Sources: [financetoolkit/technicals/technicals_controller.py:96-118](), [financetoolkit/utilities/statistics_model.py:17-21]()

## Error Handling

The module utilizes a specialized `handle_errors` decorator defined in [financetoolkit/technicals/helpers.py:72](). This decorator catches common financial data issues:
*   **KeyError:** Missing columns like "Adj Close" or "Volume" in the input data.
*   **ValueError:** Insufficient data points to satisfy the requested `window`.
*   **ZeroDivisionError:** Occurs in oscillators when the price range is zero.

When an error is caught, the system logs the issue and returns an empty `pd.Series` to prevent the entire analysis pipeline from crashing [financetoolkit/performance/helpers.py:170-208]().

Sources: [financetoolkit/technicals/helpers.py:16](), [financetoolkit/performance/helpers.py:136-212]()

---

# Page: Momentum and Oscillator Indicators

# Momentum and Oscillator Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/helpers.py](financetoolkit/performance/helpers.py)
- [financetoolkit/technicals/__init__.py](financetoolkit/technicals/__init__.py)
- [financetoolkit/technicals/breadth_model.py](financetoolkit/technicals/breadth_model.py)
- [financetoolkit/technicals/helpers.py](financetoolkit/technicals/helpers.py)
- [financetoolkit/technicals/momentum_model.py](financetoolkit/technicals/momentum_model.py)
- [financetoolkit/technicals/overlap_model.py](financetoolkit/technicals/overlap_model.py)
- [financetoolkit/technicals/technicals_controller.py](financetoolkit/technicals/technicals_controller.py)
- [financetoolkit/technicals/volatility_model.py](financetoolkit/technicals/volatility_model.py)
- [tests/technical/csv/test_technical_controller/test_collect_momentum_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_momentum_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_momentum_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_momentum_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_momentum_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_momentum_indicators_2.csv)
- [tests/technical/csv/test_technical_controller/test_collect_volatility_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_volatility_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_volatility_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_volatility_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_volatility_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_volatility_indicators_2.csv)
- [tests/technical/csv/test_technical_controller/test_get_parabolic_sar.csv](tests/technical/csv/test_technical_controller/test_get_parabolic_sar.csv)
- [tests/technical/csv/test_technical_controller/test_get_parabolic_sar_1.csv](tests/technical/csv/test_technical_controller/test_get_parabolic_sar_1.csv)
- [tests/technical/test_breadth_model.py](tests/technical/test_breadth_model.py)
- [tests/technical/test_momentum_model.py](tests/technical/test_momentum_model.py)
- [tests/technical/test_overlap_model.py](tests/technical/test_overlap_model.py)
- [tests/technical/test_volatility_model.py](tests/technical/test_volatility_model.py)

</details>



## Purpose and Scope

This page documents the momentum and oscillator indicators within the Technical Analysis Module of `FinanceToolkit`. These indicators measure the velocity and magnitude of price movements, helping identify overbought/oversold conditions, trend strength, and potential reversal points.

**Scope**: This page covers technical indicators including RSI, MACD, Stochastic Oscillator, Williams %R, Chande Momentum Oscillator (CMO), Average Directional Index (ADX), Money Flow Index (MFI), Ultimate Oscillator, Percentage Price Oscillator (PPO), Detrended Price Oscillator (DPO), Parabolic SAR, and Aroon Indicator.

---

## Overview

Momentum indicators analyze the rate of change in price movements to identify market strength and potential reversals. Oscillators are typically bounded indicators (e.g., 0-100) used to identify overbought and oversold conditions.

### Indicator Categories

| Category | Indicators | Primary Use Case |
|----------|-----------|------------------|
| **Rate of Change** | RSI, CMO, Williams %R | Overbought/oversold conditions |
| **Convergence/Divergence** | MACD, PPO | Trend changes and momentum shifts |
| **Trend Strength** | ADX, Aroon | Measure directional movement strength |
| **Composite Oscillators** | Stochastic, Ultimate Oscillator, MFI | Multi-timeframe momentum analysis |
| **Trend Following** | Parabolic SAR | Trailing stop-loss and trend reversal |

**Sources**: [financetoolkit/technicals/technicals_controller.py:30-36](), [financetoolkit/technicals/momentum_model.py:21-47]()

---

## Architecture and Data Flow

The `Technicals` controller orchestrates the calculation by retrieving historical data and passing it to specialized model functions.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "User Interface"
        Toolkit["Toolkit Class"]
        Tech["technicals property"]
    end
    
    subgraph "Controller Layer (technicals_controller.py)"
        TechnicalsClass["class Technicals"]
        CollectAll["collect_all_indicators()"]
        GetMACD["get_moving_average_convergence_divergence()"]
        GetRSI["get_relative_strength_index()"]
    end
    
    subgraph "Model Layer (momentum_model.py)"
        M_RSI["get_relative_strength_index()"]
        M_MACD["get_moving_average_convergence_divergence()"]
        M_STOCH["get_stochastic_oscillator()"]
        M_ADX["get_average_directional_index()"]
    end

    subgraph "Helper Models"
        Overlap["overlap_model.py<br/>(EMA/SMA)"]
        Volatility["volatility_model.py<br/>(True Range)"]
    end

    Toolkit -- "accesses" --> Tech
    Tech -- "initializes" --> TechnicalsClass
    TechnicalsClass -- "calls" --> GetMACD
    GetMACD -- "delegates to" --> M_MACD
    M_MACD -- "uses" --> Overlap
    M_RSI -- "uses" --> Overlap
    M_ADX -- "uses" --> Volatility
```

**Sources**: [financetoolkit/technicals/technicals_controller.py:10-16](), [financetoolkit/technicals/momentum_model.py:8-15]()

---

## Core Momentum Indicators

### Relative Strength Index (RSI)

The RSI evaluates overbought or oversold conditions by comparing the magnitude of recent gains to recent losses.

**Implementation**: Uses `get_exponential_moving_average` from the `overlap_model` to calculate the smoothed average gains and losses.

**Calculation Components**:
1. Calculate price changes (`diff`).
2. Separate gains and losses.
3. Apply EMA to both gains and losses.
4. RS = Average Gain / Average Loss.
5. RSI = 100 - (100 / (1 + RS)).

**Sources**: [financetoolkit/technicals/momentum_model.py:239-291]()

### Moving Average Convergence Divergence (MACD)

MACD identifies trend changes by subtracting a long-period EMA from a short-period EMA.

**Function**: `get_moving_average_convergence_divergence`

```mermaid
graph LR
    subgraph "MACD Logic"
        Close["prices_close"]
        EMA_F["EMA(fast_period)"]
        EMA_S["EMA(slow_period)"]
        MACD_L["MACD Line<br/>(EMA_F - EMA_S)"]
        Signal["Signal Line<br/>EMA(MACD_L, signal_period)"]
        Hist["Histogram<br/>(MACD_L - Signal)"]
        
        Close --> EMA_F
        Close --> EMA_S
        EMA_F --> MACD_L
        EMA_S --> MACD_L
        MACD_L --> Signal
        MACD_L --> Hist
        Signal --> Hist
    end
```

**Sources**: [financetoolkit/technicals/momentum_model.py:193-237]()

### Stochastic Oscillator

Compares a closing price to its price range over a specific period.

**Function**: `get_stochastic_oscillator`
- **%K**: `((Close - Lowest Low) / (Highest High - Lowest Low)) * 100` [financetoolkit/technicals/momentum_model.py:328-331]()
- **%D**: A simple moving average (SMA) of %K [financetoolkit/technicals/momentum_model.py:333-333]()

**Sources**: [financetoolkit/technicals/momentum_model.py:293-344]()

### Average Directional Index (ADX)

Quantifies trend strength using Wilder's smoothing of Directional Movement (+DM and -DM).

**Logic**:
1. Calculate True Range (TR) via `volatility_model.get_true_range`.
2. Determine +DM and -DM based on high/low price differences.
3. Smooth TR, +DM, and -DM using `volatility_model.get_wilder_moving_average`.
4. Calculate Directional Indicators (+DI, -DI).
5. ADX is the smoothed average of the Directional Index (DX).

**Sources**: [financetoolkit/technicals/momentum_model.py:421-526](), [financetoolkit/technicals/volatility_model.py:55-124]()

---

## Oscillator Indicators

### Money Flow Index (MFI)

A volume-weighted version of the RSI.

**Logic**:
- Typical Price = `(High + Low + Close) / 3` [financetoolkit/technicals/momentum_model.py:59-59]()
- Raw Money Flow = `Typical Price * Volume` [financetoolkit/technicals/momentum_model.py:60-60]()
- Positive/Negative Money Flow sums over `window` [financetoolkit/technicals/momentum_model.py:62-71]()

**Sources**: [financetoolkit/technicals/momentum_model.py:21-77]()

### Williams %R

Reflects the level of the close relative to the highest high for the lookback period.

**Formula**: `-((Highest High - Close) / (Highest High - Lowest Low)) * 100` [financetoolkit/technicals/momentum_model.py:111-111]()

**Sources**: [financetoolkit/technicals/momentum_model.py:79-112]()

### Parabolic SAR (Stop and Reverse)

A trend-following indicator that provides entry and exit points.

**Implementation**: The indicator uses an acceleration factor (AF) that increases as the trend continues.
- **Initial SAR**: Set to the previous extreme point (EP).
- **Update**: `SAR(t) = SAR(t-1) + AF * (EP - SAR(t-1))`.
- **Logic**: Handles trend flips when the price crosses the SAR level.

**Sources**: [financetoolkit/technicals/momentum_model.py:739-858](), [tests/technical/csv/test_technical_controller/test_get_parabolic_sar.csv:1-10]()

---

## Technical Controller Integration

The `Technicals` class in `technicals_controller.py` acts as the entry point for all momentum calculations. It handles:
- **Period Handling**: Supports daily, weekly, monthly, etc. [financetoolkit/technicals/technicals_controller.py:152-162]()
- **Normalization**: Standardizes results using Z-Scores if `standardize=True` [financetoolkit/technicals/technicals_controller.py:103-104]()
- **Growth Calculation**: Computes period-over-period changes if `growth=True` [financetoolkit/technicals/technicals_controller.py:101-102]()

### Data Flow for Indicators

| Indicator | Data Inputs | Model Function |
|-----------|-------------|----------------|
| RSI | Close | `momentum_model.get_relative_strength_index` |
| MACD | Close | `momentum_model.get_moving_average_convergence_divergence` |
| ADX | High, Low, Close | `momentum_model.get_average_directional_index` |
| MFI | High, Low, Close, Volume | `momentum_model.get_money_flow_index` |
| Aroon | High, Low | `momentum_model.get_aroon_indicator` |

**Sources**: [financetoolkit/technicals/technicals_controller.py:95-151](), [financetoolkit/technicals/momentum_model.py:1-20]()

---

## Error Handling

The module uses a decorator pattern `handle_errors` to catch common calculation issues:
- **KeyError**: Triggered when required columns (e.g., "Adj Close") are missing from the historical DataFrame. [financetoolkit/technicals/helpers.py:32-40]()
- **ZeroDivisionError**: Handles cases where price range is zero (e.g., flat price action in Stochastics). [financetoolkit/technicals/helpers.py:57-64]()

**Sources**: [financetoolkit/technicals/helpers.py:14-72]()

---

# Page: Volatility and Overlap Indicators

# Volatility and Overlap Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/helpers.py](financetoolkit/performance/helpers.py)
- [financetoolkit/technicals/__init__.py](financetoolkit/technicals/__init__.py)
- [financetoolkit/technicals/breadth_model.py](financetoolkit/technicals/breadth_model.py)
- [financetoolkit/technicals/helpers.py](financetoolkit/technicals/helpers.py)
- [financetoolkit/technicals/momentum_model.py](financetoolkit/technicals/momentum_model.py)
- [financetoolkit/technicals/overlap_model.py](financetoolkit/technicals/overlap_model.py)
- [financetoolkit/technicals/technicals_controller.py](financetoolkit/technicals/technicals_controller.py)
- [financetoolkit/technicals/volatility_model.py](financetoolkit/technicals/volatility_model.py)
- [tests/technical/csv/test_technical_controller/test_get_donchian_channels.csv](tests/technical/csv/test_technical_controller/test_get_donchian_channels.csv)
- [tests/technical/csv/test_technical_controller/test_get_donchian_channels_1.csv](tests/technical/csv/test_technical_controller/test_get_donchian_channels_1.csv)
- [tests/technical/csv/test_technical_controller/test_get_donchian_channels_2.csv](tests/technical/csv/test_technical_controller/test_get_donchian_channels_2.csv)
- [tests/technical/csv/test_technical_controller/test_get_support_resistance_levels.csv](tests/technical/csv/test_technical_controller/test_get_support_resistance_levels.csv)
- [tests/technical/csv/test_technical_controller/test_get_support_resistance_levels_1.csv](tests/technical/csv/test_technical_controller/test_get_support_resistance_levels_1.csv)
- [tests/technical/csv/test_technical_controller/test_get_triangular_moving_average.csv](tests/technical/csv/test_technical_controller/test_get_triangular_moving_average.csv)
- [tests/technical/test_breadth_model.py](tests/technical/test_breadth_model.py)
- [tests/technical/test_momentum_model.py](tests/technical/test_momentum_model.py)
- [tests/technical/test_overlap_model.py](tests/technical/test_overlap_model.py)
- [tests/technical/test_volatility_model.py](tests/technical/test_volatility_model.py)

</details>



## Purpose and Scope

This document covers the **Volatility** and **Overlap** indicator categories within the Technical Analysis Module. These indicators calculate trend-following metrics (overlap) and price dispersion measurements (volatility) from historical OHLC data. The module provides a comprehensive suite of tools including various moving averages, bands, channels, and complex systems like the Ichimoku Cloud.

The implementation is split between a controller layer (`Technicals` class) which manages data orchestration and a model layer (`overlap_model.py`, `volatility_model.py`) containing the mathematical logic.

**Sources:** [financetoolkit/technicals/technicals_controller.py:30-36](), [financetoolkit/technicals/overlap_model.py:1-4](), [financetoolkit/technicals/volatility_model.py:1-4]()

---

## Indicator Categories Overview

The Volatility and Overlap indicators are organized into two distinct categories based on their calculation purpose:

### System Architecture Diagram
The following diagram bridges the natural language indicator names to the specific code entities in the models.

```mermaid
graph TB
    subgraph "Technicals Controller (technicals_controller.py)"
        TC["Technicals Class"]
        TC --> |Calls| OM
        TC --> |Calls| VM
    end

    subgraph "Overlap Model (overlap_model.py)"
        OM["Overlap Functions"]
        OM --> SMA["get_moving_average()"]
        OM --> EMA["get_exponential_moving_average()"]
        OM --> DEMA["get_double_exponential_moving_average()"]
        OM --> TRIX["get_trix()"]
        OM --> TMA["get_triangular_moving_average()"]
        OM --> SR["get_support_resistance_levels()"]
    end
    
    subgraph "Volatility Model (volatility_model.py)"
        VM["Volatility Functions"]
        VM --> TR["get_true_range()"]
        VM --> ATR["get_average_true_range()"]
        VM --> BB["get_bollinger_bands()"]
        VM --> KC["get_keltner_channels()"]
        VM --> DC["get_donchian_channels()"]
        VM --> ST["get_supertrend()"]
    end

    subgraph "Data Inputs"
        OHLC["OHLC Series<br/>(High, Low, Close)"]
    end

    OHLC --> OM
    OHLC --> VM
```

**Sources:** [financetoolkit/technicals/technicals_controller.py:10-16](), [financetoolkit/technicals/overlap_model.py:10-180](), [financetoolkit/technicals/volatility_model.py:14-169]()

---

## Overlap Indicators

Overlap indicators are plotted directly on the price chart. They primarily function as filters to smooth out price noise and identify the underlying trend.

### Moving Average Implementation

The toolkit implements several variations of moving averages, each with different weighting and smoothing characteristics:

| Function | Logic | Formula / Reference |
| :--- | :--- | :--- |
| `get_moving_average` | Simple Moving Average (SMA) | `prices.rolling(window=window).mean()` [financetoolkit/technicals/overlap_model.py:36]() |
| `get_exponential_moving_average` | Exponential Moving Average (EMA) | `prices.ewm(span=window, adjust=False).mean()` [financetoolkit/technicals/overlap_model.py:67]() |
| `get_double_exponential_moving_average` | Double EMA (DEMA) | `2 * EMA1 - EMA2` [financetoolkit/technicals/overlap_model.py:83]() |
| `get_triangular_moving_average` | Triangular MA (TRIMA) | `SMA(SMA(Price, sub_window))` [financetoolkit/technicals/overlap_model.py:157]() |
| `get_trix` | Triple Exponential Average | Rate of change of `EMA(EMA(EMA(Price)))` [financetoolkit/technicals/overlap_model.py:116-119]() |

**Sources:** [financetoolkit/technicals/overlap_model.py:10-180]()

### Support and Resistance Levels
The function `get_support_resistance_levels` identifies local extrema in the price series using `scipy.signal.argrelextrema` to determine potential floor and ceiling prices.

**Sources:** [financetoolkit/technicals/overlap_model.py:7]()

---

## Volatility Indicators

Volatility indicators measure the intensity of price fluctuations. Unlike overlap indicators, these are often used to define bands or channels that contain price action.

### True Range (TR) and Average True Range (ATR)
The `get_true_range` function captures price movement including gaps, which is the foundation for most volatility indicators in the library.

```python
# Calculation Logic in financetoolkit/technicals/volatility_model.py
true_range = pd.concat([
    prices_high - prices_low,
    abs(prices_high - prices_close.shift(1)),
    abs(prices_low - prices_close.shift(1)),
], axis=1).max(axis=1)
```

**ATR** is calculated by applying `get_wilder_moving_average` to the True Range series. Wilder's smoothing uses a constant of `1/window` rather than the standard EMA's `2/(window+1)`.

**Sources:** [financetoolkit/technicals/volatility_model.py:43-52](), [financetoolkit/technicals/volatility_model.py:55-79](), [financetoolkit/technicals/volatility_model.py:158]()

### Volatility Channels and Bands

The library implements three major channel types:

1.  **Bollinger Bands (`get_bollinger_bands`)**: Uses standard deviation from a Simple Moving Average. [financetoolkit/technicals/volatility_model.py:1-4]()
2.  **Keltner Channels (`get_keltner_channels`)**: Uses ATR offset from an Exponential Moving Average. [financetoolkit/technicals/volatility_model.py:8]()
3.  **Donchian Channels (`get_donchian_channels`)**: Formed by the highest high and lowest low over a period.

### Supertrend Indicator
The `get_supertrend` function provides a trend-following stop-loss level. It calculates basic upper and lower bands using median price ± `multiplier * ATR` and applies a "ratchet" logic where bands only move in the direction that tightens around the price.

**Sources:** [financetoolkit/technicals/volatility_model.py:163-190]()

---

## Implementation Architecture

### Data Flow and Initialization
The `Technicals` controller is initialized with `historical_data` and `tickers`. It provides a `collect_all_indicators` method that serves as a high-level wrapper for all underlying model functions.

```mermaid
sequenceDiagram
    participant User
    participant TC as Technicals Controller
    participant OM as Overlap Model
    participant VM as Volatility Model
    participant SM as Statistics Model

    User->>TC: collect_all_indicators(window=14)
    TC->>OM: get_moving_average(prices, window)
    OM-->>TC: SMA Series
    TC->>VM: get_average_true_range(H, L, C, window)
    VM->>VM: get_true_range(H, L, C)
    VM-->>TC: ATR Series
    TC->>SM: calculate_growth(lag)
    SM-->>TC: Growth DataFrames
    TC->>User: Finalized Dataset
```

**Sources:** [financetoolkit/technicals/technicals_controller.py:38-45](), [financetoolkit/technicals/technicals_controller.py:95-104](), [financetoolkit/technicals/technicals_controller.py:17-21]()

### Error Handling
The technical indicators use a specific `handle_errors` decorator located in `financetoolkit/technicals/helpers.py`. This decorator catches `KeyError`, `ValueError`, `AttributeError`, and `ZeroDivisionError`, logging the specific function name that failed and returning an empty `pd.Series` to prevent system crashes during bulk calculations.

**Sources:** [financetoolkit/technicals/helpers.py:14-72]()

---

## Usage Examples

### Individual Indicator Retrieval
Users can call specific indicators directly through the `Technicals` property of the `Toolkit` instance.

```python
from financetoolkit import Toolkit

toolkit = Toolkit(["AAPL", "MSFT"])
# Returns Bollinger Bands (Upper, Middle, Lower)
bollinger = toolkit.technicals.get_bollinger_bands(window=20)
# Returns SMA
sma = toolkit.technicals.get_moving_average(window=50)
```

**Sources:** [financetoolkit/technicals/technicals_controller.py:59-64]()

### Bulk Collection
The `collect_all_indicators` method aggregates results into a single multi-index DataFrame, allowing for standardized analysis across multiple tickers and indicators simultaneously.

**Sources:** [financetoolkit/technicals/technicals_controller.py:127-135]()

---

# Page: Volume and Breadth Indicators

# Volume and Breadth Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/performance/helpers.py](financetoolkit/performance/helpers.py)
- [financetoolkit/technicals/__init__.py](financetoolkit/technicals/__init__.py)
- [financetoolkit/technicals/breadth_model.py](financetoolkit/technicals/breadth_model.py)
- [financetoolkit/technicals/helpers.py](financetoolkit/technicals/helpers.py)
- [financetoolkit/technicals/momentum_model.py](financetoolkit/technicals/momentum_model.py)
- [financetoolkit/technicals/overlap_model.py](financetoolkit/technicals/overlap_model.py)
- [financetoolkit/technicals/technicals_controller.py](financetoolkit/technicals/technicals_controller.py)
- [financetoolkit/technicals/volatility_model.py](financetoolkit/technicals/volatility_model.py)
- [tests/performance/csv/test_performance_model/test_get_rolling_sharpe_ratio.csv](tests/performance/csv/test_performance_model/test_get_rolling_sharpe_ratio.csv)
- [tests/technical/csv/test_breadth_model/test_get_mcclellan_oscillator.csv](tests/technical/csv/test_breadth_model/test_get_mcclellan_oscillator.csv)
- [tests/technical/csv/test_momentum_model/test_get_moving_average_convergence_divergence.csv](tests/technical/csv/test_momentum_model/test_get_moving_average_convergence_divergence.csv)
- [tests/technical/csv/test_overlap_model/test_get_double_exponential_moving_average.csv](tests/technical/csv/test_overlap_model/test_get_double_exponential_moving_average.csv)
- [tests/technical/csv/test_overlap_model/test_get_exponential_moving_average.csv](tests/technical/csv/test_overlap_model/test_get_exponential_moving_average.csv)
- [tests/technical/csv/test_technical_controller/test_collect_breadth_indicators.csv](tests/technical/csv/test_technical_controller/test_collect_breadth_indicators.csv)
- [tests/technical/csv/test_technical_controller/test_collect_breadth_indicators_1.csv](tests/technical/csv/test_technical_controller/test_collect_breadth_indicators_1.csv)
- [tests/technical/csv/test_technical_controller/test_collect_breadth_indicators_2.csv](tests/technical/csv/test_technical_controller/test_collect_breadth_indicators_2.csv)
- [tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator.csv](tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator.csv)
- [tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator_1.csv](tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator_1.csv)
- [tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator_2.csv](tests/technical/csv/test_technical_controller/test_get_chaikin_oscillator_2.csv)
- [tests/technical/csv/test_technical_controller/test_get_trin_1.csv](tests/technical/csv/test_technical_controller/test_get_trin_1.csv)
- [tests/technical/csv/test_technical_controller/test_get_trin_2.csv](tests/technical/csv/test_technical_controller/test_get_trin_2.csv)
- [tests/technical/csv/test_volatility_model/test_get_keltner_channels.csv](tests/technical/csv/test_volatility_model/test_get_keltner_channels.csv)
- [tests/technical/test_breadth_model.py](tests/technical/test_breadth_model.py)
- [tests/technical/test_momentum_model.py](tests/technical/test_momentum_model.py)
- [tests/technical/test_overlap_model.py](tests/technical/test_overlap_model.py)
- [tests/technical/test_technical_controller.py](tests/technical/test_technical_controller.py)
- [tests/technical/test_volatility_model.py](tests/technical/test_volatility_model.py)

</details>



## Purpose and Scope

This page documents the **Volume and Breadth Indicators** within the Technical Analysis Module. These indicators measure market participation, buying/selling pressure, and breadth characteristics using volume data and advance/decline statistics. Volume indicators analyze trading volume patterns to identify the strength of price movements, while breadth indicators assess overall market participation by tracking advancing versus declining price signals.

For momentum-based technical indicators (RSI, MACD, Stochastic), see [8.1](). For volatility and overlap indicators (Bollinger Bands, ATR, SMA, EMA), see [8.2]().

**Sources:** [financetoolkit/technicals/technicals_controller.py:30-36](), [financetoolkit/technicals/breadth_model.py:1-200]()

## Overview

The Volume and Breadth Indicators category includes several primary indicators split into two subcategories. While traditionally market-wide metrics, the `FinanceToolkit` implements these at the security level to provide granular analysis of individual tickers.

| Category | Indicators | Primary Use | Implementation Function |
|----------|-----------|-------------|-------------------------|
| **Volume Indicators** | On-Balance Volume (OBV) | Cumulative volume flow relative to price | `get_on_balance_volume` |
| | Accumulation/Distribution Line | Relationship between price range and volume | `get_accumulation_distribution_line` |
| | Chaikin Oscillator | Momentum of the A/D Line | `get_chaikin_oscillator` |
| | Force Index | Strength behind price changes | `get_force_index` |
| **Breadth Indicators** | McClellan Oscillator | Smoothed net advance/decline signal | `get_mcclellan_oscillator` |
| | Advancers - Decliners | Raw directional persistence signal | `get_advancers_decliners` |

**Sources:** [financetoolkit/technicals/breadth_model.py:9-125](), [financetoolkit/technicals/momentum_model.py:1-100]()

## Architecture and Data Flow

The technical indicators are organized into a controller-model pattern. The `Technicals` controller acts as the entry point, delegating specific calculations to specialized model files like `breadth_model.py`.

```mermaid
graph TB
    subgraph "Data Space (Historical)"
        OHLCV["historical_data<br/>(Open, High, Low, Close, Volume)"]
    end
    
    subgraph "Code Entity Space: Technicals Controller"
        T["Technicals Class<br/>(technicals_controller.py)"]
        Collect["collect_breadth_indicators()"]
    end
    
    subgraph "Code Entity Space: Breadth Models"
        M_OBV["get_on_balance_volume()<br/>(breadth_model.py)"]
        M_ADL["get_accumulation_distribution_line()<br/>(breadth_model.py)"]
        M_CO["get_chaikin_oscillator()<br/>(breadth_model.py)"]
        M_MO["get_mcclellan_oscillator()<br/>(breadth_model.py)"]
    end
    
    OHLCV --> T
    T --> Collect
    Collect --> M_OBV
    Collect --> M_ADL
    Collect --> M_CO
    Collect --> M_MO
    
    M_OBV --> Result["MultiIndex DataFrame<br/>(Indicator x Ticker)"]
```

**Diagram: Volume and Breadth Indicator Data Flow**

**Sources:** [financetoolkit/technicals/technicals_controller.py:30-94](), [financetoolkit/technicals/breadth_model.py:1-182]()

## Volume Indicators

Volume indicators analyze the relationship between price movements and trading volume to identify accumulation (buying pressure) or distribution (selling pressure).

### On-Balance Volume (OBV)
`get_on_balance_volume` [financetoolkit/technicals/breadth_model.py:92-125]()

OBV is a running total of volume that adds the period's volume when the price closes higher than the prior period and subtracts it when the price closes lower.

**Formula:**
- If $Close_t > Close_{t-1}$: $OBV_t = OBV_{t-1} + Volume_t$
- If $Close_t < Close_{t-1}$: $OBV_t = OBV_{t-1} - Volume_t$
- If $Close_t = Close_{t-1}$: $OBV_t = OBV_{t-1}$

**Sources:** [financetoolkit/technicals/breadth_model.py:102-106]()

### Accumulation/Distribution Line (ADL)
`get_accumulation_distribution_line` [financetoolkit/technicals/breadth_model.py:156-196]()

The ADL uses the "Money Flow Multiplier" to determine where the close settled within the period's high-low range, weighting the volume accordingly.

**Logic:**
1. **Money Flow Multiplier**: `((Close - Low) - (High - Close)) / (High - Low)` [financetoolkit/technicals/breadth_model.py:151-153]()
2. **Money Flow Volume**: `Multiplier * Volume` [financetoolkit/technicals/breadth_model.py:173]()
3. **ADL**: `Cumulative Sum(Money Flow Volume)` [financetoolkit/technicals/breadth_model.py:174]()

**Sources:** [financetoolkit/technicals/breadth_model.py:127-153]()

### Chaikin Oscillator
`get_chaikin_oscillator` [financetoolkit/technicals/breadth_model.py:203-242]()

This oscillator measures the momentum of the Accumulation/Distribution Line by calculating the difference between two EMAs.

**Formula:**
- $Chaikin = EMA(ADL, short\_window) - EMA(ADL, long\_window)$ [financetoolkit/technicals/breadth_model.py:221-222]()
- Default windows: 3 (short) and 10 (long).

**Sources:** [financetoolkit/technicals/breadth_model.py:236-240]()

### Force Index
`get_force_index` [financetoolkit/technicals/momentum_model.py:363-404]()

The Force Index combines price direction, extent, and volume. It is typically smoothed with an EMA.

**Formula:**
- $Raw Force = (Close_t - Close_{t-1}) * Volume_t$
- $Force Index = EMA(Raw Force, window)$

**Sources:** [financetoolkit/technicals/momentum_model.py:382-383]()

## Breadth Indicators

Breadth indicators in the toolkit are applied to single security signals to measure directional persistence.

### McClellan Oscillator
`get_mcclellan_oscillator` [financetoolkit/technicals/breadth_model.py:9-56]()

Traditionally a market-wide indicator, here it is applied to a single security's own daily up/down signal.

**Formula:**
- $Signal = +1$ if $Close_t > Close_{t-1}$, $-1$ if $Close_t < Close_{t-1}$, else $0$ [financetoolkit/technicals/breadth_model.py:70]()
- $McClellan = EMA(Signal, short\_window) - EMA(Signal, long\_window)$ [financetoolkit/technicals/breadth_model.py:24-25]()

**Sources:** [financetoolkit/technicals/breadth_model.py:47-55]()

### TRIN (Arms Index)
`get_trin` [financetoolkit/technicals/breadth_model.py:284-338]()

The TRIN (Trading Index) is a breadth indicator that helps identify overbought and oversold conditions by comparing the Advance/Decline Ratio to the Advance/Decline Volume Ratio.

**Formula:**
- $AD Ratio = Advancing Issues / Declining Issues$
- $AD Volume Ratio = Advancing Volume / Declining Volume$
- $TRIN = AD Ratio / AD Volume Ratio$

**Sources:** [financetoolkit/technicals/breadth_model.py:302-305]()

## Controller Implementation

The `Technicals` class in `technicals_controller.py` provides the high-level interface for these calculations, handling multi-ticker DataFrames and applying standard transformations like growth and standardization.

```mermaid
graph LR
    subgraph "Technicals Controller"
        Init["__init__"]
        Collect["collect_breadth_indicators()"]
    end
    
    subgraph "Helper Functions"
        Growth["calculate_growth()"]
        Standard["calculate_standardization()"]
        Finalize["finalize_dataset()"]
    end
    
    Collect --> Growth
    Collect --> Standard
    Collect --> Finalize
```

**Diagram: Controller Utility Integration**

**Sources:** [financetoolkit/technicals/technicals_controller.py:17-21](), [financetoolkit/technicals/technicals_controller.py:86-87]()

### Aggregate Collection Method
The `collect_breadth_indicators` method [financetoolkit/technicals/technicals_controller.py:318-385]() allows users to retrieve all breadth and volume indicators at once.

**Parameters:**
- `period` (str): Defaults to "daily". [financetoolkit/technicals/technicals_controller.py:321]()
- `short_window` (int): Short EMA window (default 19). [financetoolkit/technicals/technicals_controller.py:322]()
- `long_window` (int): Long EMA window (default 39). [financetoolkit/technicals/technicals_controller.py:323]()
- `growth` (bool): Whether to calculate the growth of the results. [financetoolkit/technicals/technicals_controller.py:326]()

**Sources:** [financetoolkit/technicals/technicals_controller.py:318-335]()

### Testing and Validation
The indicators are validated against expected outputs in the test suite.
- **OBV/ADL Tests**: Validated in `test_collect_breadth_indicators` [tests/technical/test_technical_controller.py:13-19]().
- **Chaikin Tests**: Isolated in `test_get_chaikin_oscillator` [tests/technical/test_technical_controller.py:277-282]().
- **Force Index Tests**: Isolated in `test_get_force_index` [tests/technical/test_technical_controller.py:97-101]().

**Sources:** [tests/technical/test_technical_controller.py:1-283]()

---

# Page: Economics and Fixed Income Module

# Economics and Fixed Income Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/economics/economics_controller.py](financetoolkit/economics/economics_controller.py)
- [financetoolkit/economics/fred_model.py](financetoolkit/economics/fred_model.py)
- [financetoolkit/economics/gmdb_model.py](financetoolkit/economics/gmdb_model.py)
- [financetoolkit/economics/oecd_model.py](financetoolkit/economics/oecd_model.py)
- [financetoolkit/fixedincome/bond_model.py](financetoolkit/fixedincome/bond_model.py)
- [financetoolkit/fixedincome/ecb_model.py](financetoolkit/fixedincome/ecb_model.py)
- [financetoolkit/fixedincome/euribor_model.py](financetoolkit/fixedincome/euribor_model.py)
- [financetoolkit/fixedincome/fed_model.py](financetoolkit/fixedincome/fed_model.py)
- [financetoolkit/fixedincome/fixedincome_controller.py](financetoolkit/fixedincome/fixedincome_controller.py)
- [financetoolkit/fixedincome/helpers.py](financetoolkit/fixedincome/helpers.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [financetoolkit/risk/helpers.py](financetoolkit/risk/helpers.py)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)

</details>



This document provides a high-level overview of the standalone modules for macroeconomic indicators and fixed income analysis within the `FinanceToolkit`. These modules are designed for independent initialization but can also be accessed via the main `Toolkit` controller.

## Module Architecture

The `Economics` and `FixedIncome` modules act as controllers that orchestrate data acquisition from various providers (OECD, FRED, GMDB, ECB, Fed) and apply mathematical models to compute financial and economic metrics.

### System to Code Entity Mapping

The following diagram bridges the conceptual data sources and analysis types to the specific controller and model classes in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Macro["Macroeconomic Analysis"]
        BondAnal["Bond & Rates Analysis"]
    end

    subgraph "Code Entity Space (Economics)"
        EC["Economics Class"]
        OECD["oecd_model"]
        GMDB["gmdb_model"]
        FRED_E["fred_model (US Activity)"]
    end

    subgraph "Code Entity Space (Fixed Income)"
        FI["FixedIncome Class"]
        BM["bond_model"]
        DM["derivative_model"]
        FED["fed_model (NY Fed)"]
        ECB["ecb_model / euribor_model"]
    end

    Macro --> EC
    EC --> OECD
    EC --> GMDB
    EC --> FRED_E

    BondAnal --> FI
    FI --> BM
    FI --> DM
    FI --> FED
    FI --> ECB
```
Sources: [financetoolkit/economics/economics_controller.py:27-44](), [financetoolkit/fixedincome/fixedincome_controller.py:62-77](), [financetoolkit/economics/oecd_model.py:1-20](), [financetoolkit/fixedincome/bond_model.py:1-6]()

## Economics Module

The `Economics` module retrieves data ranging from Gross Domestic Product (GDP) to Inflation and Consumer Price Index (CPI) [financetoolkit/economics/economics_controller.py:28-32]().

### Data Sources and Integration
- **OECD**: Primary source for international indicators. It enforces a rate limit (60 downloads/hour), which the toolkit manages via `allow_stale_oecd_cache` [financetoolkit/economics/economics_controller.py:60-64]().
- **Global Macro Database (GMDB)**: Ingests a large Stata dataset containing historical annual data for multiple countries [financetoolkit/economics/gmdb_model.py:14-34]().
- **FRED**: Used specifically for US labor market and real-activity indicators like Nonfarm Payrolls and Retail Sales [financetoolkit/economics/economics_controller.py:55-59]().

For detailed documentation on the 15+ indicators and country mapping, see [Economic Indicators](#9.1).

Sources: [financetoolkit/economics/economics_controller.py:12-16](), [financetoolkit/economics/oecd_model.py:48-220](), [financetoolkit/economics/gmdb_model.py:11-12]()

## Fixed Income Module

The `FixedIncome` module contains methods to obtain data related to Central Banks, Option Adjusted Spreads (OAS), and valuation models for bonds and derivatives [financetoolkit/fixedincome/fixedincome_controller.py:63-66]().

### Core Components
- **Bond Valuation**: Functions for pricing, YTM, duration (Macaulay, Modified, Effective), and convexity [financetoolkit/fixedincome/bond_model.py:7-190]().
- **Derivative Models**: Implementation of the Black and Bachelier models for pricing swaptions and other interest rate derivatives.
- **Yield Curve & Market Data**:
    - **Federal Reserve Bank of NY**: Rates like SOFR, EFFR, and OBFR [financetoolkit/fixedincome/fed_model.py:15-22]().
    - **European Central Bank (ECB)**: Main refinancing operations and deposit facilities [financetoolkit/fixedincome/ecb_model.py:10-70]().
    - **Euribor**: Interbank lending rates for various tenors [financetoolkit/fixedincome/euribor_model.py:10-30]().
    - **FRED**: US Treasury yields and ICE BofA bond indices [financetoolkit/fixedincome/fixedincome_controller.py:86-89]().

For details on bond statistics and yield curve modeling, see [Fixed Income Analysis](#9.2).

Sources: [financetoolkit/fixedincome/fixedincome_controller.py:15-24](), [financetoolkit/fixedincome/bond_model.py:1-382](), [financetoolkit/fixedincome/fed_model.py:98-210]()

## Initialization and Usage

Both modules can be initialized independently of the main `Toolkit` class, allowing for lightweight analysis when equity data is not required.

```mermaid
sequenceDiagram
    participant User
    participant Economics
    participant FixedIncome
    participant Cache

    User->>Economics: Initialize(start_date, gmdb_source=True)
    Economics->>Cache: set_active_cache(cache)
    Economics->>Economics: collect_global_macro_database_dataset()
    
    User->>FixedIncome: Initialize(fred_api_key)
    FixedIncome->>FixedIncome: get_ice_bofa_effective_yield()
```
Sources: [financetoolkit/economics/economics_controller.py:34-44](), [financetoolkit/fixedincome/fixedincome_controller.py:68-77](), [financetoolkit/economics/economics_controller.py:124-129]()

### Shared Infrastructure
- **Caching**: Both modules utilize the `Cache` controller to store large datasets (like the GMDB Stata file or ECB full history) to minimize redundant network requests [financetoolkit/economics/gmdb_model.py:42-50](), [financetoolkit/fixedincome/helpers.py:38-51]().
- **Rounding and Finalization**: Results are standardized using `finalize_dataset` to ensure consistent decimal places and structure [financetoolkit/economics/economics_controller.py:16](), [financetoolkit/fixedincome/fixedincome_controller.py:27]().

Sources: [financetoolkit/cache/cache_controller.py:12-13](), [financetoolkit/utilities/statistics_model.py:1-20]()

---

# Page: Economic Indicators

# Economic Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/economics/economics_controller.py](financetoolkit/economics/economics_controller.py)
- [financetoolkit/economics/fred_model.py](financetoolkit/economics/fred_model.py)
- [financetoolkit/economics/gmdb_model.py](financetoolkit/economics/gmdb_model.py)
- [financetoolkit/economics/oecd_model.py](financetoolkit/economics/oecd_model.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)

</details>



## Purpose and Scope

The Economics module provides standalone access to 15+ macroeconomic indicators from international data sources. This module can be used independently without initializing the main Toolkit controller. For fixed income analysis (bonds, derivatives, central bank rates), see [Fixed Income Analysis](#9.2).

The module supports data retrieval from three primary sources:
- **OECD (Organisation for Economic Co-operation and Development)**: Primary source for most international indicators. [financetoolkit/economics/oecd_model.py:45]()
- **GMDB (Global Macro Database)**: A comprehensive Stata-based dataset for historical GDP, consumption, and investment data with inflation-adjusted options. [financetoolkit/economics/gmdb_model.py:11-17]()
- **FRED (Federal Reserve Economic Data)**: Sourced for US-specific labor market and real-activity indicators. [financetoolkit/economics/fred_model.py:1-12]()

All indicators support configurable date ranges, growth rate calculations, and both annual and quarterly periods where applicable.

**Sources:** [financetoolkit/economics/economics_controller.py:27-32](), [financetoolkit/economics/economics_controller.py:51-59]()

---

## Module Architecture

The following diagram illustrates the interaction between the `Economics` controller and its specialized models.

### System Orchestration Diagram
```mermaid
graph TB
    subgraph "User Space"
        User["User / Analyst"]
    end
    
    subgraph "Economics Controller Layer"
        EC["Economics Controller<br/>financetoolkit/economics/economics_controller.py"]
    end
    
    subgraph "Data Source Models"
        OECD["oecd_model.py<br/>collect_oecd_data()"]
        GMDB["gmdb_model.py<br/>collect_global_macro_database_dataset()"]
        FRED["fred_model.py<br/>_get_fred_series()"]
    end
    
    subgraph "External APIs & Datasets"
        OECD_API["OECD REST API<br/>sdmx.oecd.org"]
        GMDB_DATA["Global Macro Database<br/>Stata (.dta) file"]
        FRED_API["FRED API<br/>fred.stlouisfed.org"]
    end
    
    subgraph "Shared Services"
        Cache["Cache Controller<br/>SQLite / Memory"]
        Stats["finalize_dataset()<br/>statistics_model.py"]
    end
    
    User -->|"Initialize"| EC
    EC -->|"Fetch OECD"| OECD
    EC -->|"Fetch GMDB"| GMDB
    EC -->|"Fetch FRED"| FRED
    
    OECD -->|"HTTP GET"| OECD_API
    GMDB -->|"HTTP GET (.dta)"| GMDB_DATA
    FRED -->|"HTTP GET"| FRED_API
    
    EC -->|"Persistence"| Cache
    EC -->|"Format/Growth/Lag"| Stats
    
    User -->|"Returns pd.DataFrame"| EC
```

**Description:** The `Economics` class in `economics_controller.py` orchestrates data retrieval. Each indicator method (e.g., `get_gross_domestic_product()`) determines the appropriate source based on user parameters (like `inflation_adjusted` or `gmdb_source`), calls the model, and then applies standardized transformations via `finalize_dataset`.

**Sources:** [financetoolkit/economics/economics_controller.py:27-135](), [financetoolkit/economics/gmdb_model.py:14-17](), [financetoolkit/economics/fred_model.py:12-29]()

---

## Data Source Integration

### OECD API & Caching Policy
The OECD API enforces a strict rate limit of 60 downloads per hour. The module implements a specific caching policy `allow_stale_oecd_cache` which, when enabled, allows the system to return the last successful cached response if a `429 Too Many Requests` error is encountered.

**Sources:** [financetoolkit/economics/economics_controller.py:60-66](), [financetoolkit/economics/oecd_model.py:18-39]()

### Country Code Mapping
The module automatically maps ISO 3-letter codes to full country names using the `CODE_TO_COUNTRY` dictionary. This ensures that DataFrames returned to the user have readable column headers like "United States" instead of "USA".

**Sources:** [financetoolkit/economics/oecd_model.py:48-220]()

### Global Macro Database (GMDB)
The GMDB is ingested as a single annual Stata file covering all countries. Unlike the OECD API, it is cached as a whole dataset because there is no per-country endpoint.
- **Unit Normalization**: GMDB quotes rates and shares in percentage points (e.g., 81.0 for 81%). The toolkit automatically divides these by 100 to maintain a decimal fraction convention (0.81) consistent with other modules. [financetoolkit/economics/gmdb_model.py:28-33]()

### FRED (US-Specific Indicators)
US-specific indicators like Nonfarm Payrolls (`PAYEMS`) or Initial Jobless Claims (`ICSA`) are retrieved via the FRED API. These methods require a `fred_api_key`.
- **Consistency**: Even though FRED data is US-only, the module renames the column to "United States" to match the multi-country format of OECD/GMDB. [financetoolkit/economics/fred_model.py:32-35]()

---

## Initialization and Configuration

### Economics Class Constructor

```python
class Economics:
    def __init__(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        gmdb_source: bool = True,
        quarterly: bool | None = None,
        rounding: int | None = 4,
        fred_api_key: str = FRED_API_KEY,
        allow_stale_oecd_cache: bool = True,
        cache: Cache | None = None,
    ):
```

**Sources:** [financetoolkit/economics/economics_controller.py:34-44]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gmdb_source` | `bool` | `True` | If True, retrieves data from the Global Macro Database. |
| `fred_api_key` | `str` | `""` | Key for US indicators. Can be set via `FRED_API_KEY` env var. |
| `allow_stale_oecd_cache`| `bool` | `True` | Fallback to cache on OECD 429 rate limit errors. |
| `cache` | `Cache` | `None` | Incremental cache for OECD, FRED, and GMDB requests. |

**Sources:** [financetoolkit/economics/economics_controller.py:48-67](), [financetoolkit/economics/economics_controller.py:124-135]()

---

## Available Economic Indicators

### Indicator Catalog & Sources

| Indicator | Source(s) | Function |
|-----------|-----------|----------|
| **GDP** | OECD, GMDB | `get_gross_domestic_product` |
| **CPI / Inflation** | OECD, GMDB | `get_consumer_price_index`, `get_inflation_rate` |
| **Labor** | OECD, FRED | `get_unemployment_rate`, `get_nonfarm_payrolls` |
| **Confidence** | OECD | `get_consumer_confidence_index`, `get_business_confidence_index` |
| **Housing** | OECD, FRED | `get_house_prices`, `get_housing_starts` |
| **Interest Rates** | OECD, FRED | `get_long_term_interest_rate`, `get_mortgage_rate_30_year` |
| **Real Activity** | FRED | `get_retail_sales`, `get_industrial_production_index` |

**Sources:** [financetoolkit/economics/economics_controller.py:154](), [financetoolkit/economics/economics_controller.py:734](), [financetoolkit/economics/economics_controller.py:821](), [financetoolkit/economics/economics_controller.py:1164](), [financetoolkit/economics/economics_controller.py:1330]()

### Indicator Logic Flow
The following diagram maps the logical path from a user calling a method to the code entities that resolve the data.

```mermaid
graph LR
    subgraph "Economics Method"
        Call["get_gross_domestic_product()"]
    end
    
    subgraph "Source Resolution Logic"
        CheckInfl["inflation_adjusted?"]
        CheckGMDB["gmdb_source?"]
    end
    
    subgraph "Code Entities"
        M_OECD["oecd_model.get_annual_gross_domestic_product"]
        M_GMDB["gmdb_model.get_real_gross_domestic_product"]
        U_Stats["statistics_model.finalize_dataset"]
    end
    
    Call --> CheckInfl
    Call --> CheckGMDB
    
    CheckInfl -- "True" --> M_GMDB
    CheckInfl -- "False" --> CheckGMDB
    
    CheckGMDB -- "True" --> M_GMDB
    CheckGMDB -- "False" --> M_OECD
    
    M_OECD --> U_Stats
    M_GMDB --> U_Stats
    U_Stats --> Output["pd.DataFrame"]
```

**Sources:** [financetoolkit/economics/economics_controller.py:176-192](), [financetoolkit/economics/economics_controller.py:204-208]()

---

## Growth and Statistical Processing

Every indicator method passes its retrieved data through `finalize_dataset`. This utility handles:
1. **Growth Calculations**: If `growth=True`, it calculates the percentage change based on the `lag` parameter.
2. **Rolling/Trailing Windows**: Applies rolling averages or trailing sums if specified.
3. **Date Filtering**: Trims the dataset to the `start_date` and `end_date` defined in the controller.
4. **Rounding**: Applies the final decimal rounding.

**Sources:** [financetoolkit/economics/economics_controller.py:204-208](), [financetoolkit/utilities/statistics_model.py:finalize_dataset]()

### Example: GDP Growth
```python
from financetoolkit import Economics

eco = Economics(start_date="2010-01-01")
# Returns YoY growth of Nominal GDP from OECD
gdp_growth = eco.get_gross_domestic_product(growth=True, lag=1)
```

**Sources:** [financetoolkit/economics/economics_controller.py:154-174]()

---

# Page: Fixed Income Analysis

# Fixed Income Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/fixedincome/bond_model.py](financetoolkit/fixedincome/bond_model.py)
- [financetoolkit/fixedincome/derivative_model.py](financetoolkit/fixedincome/derivative_model.py)
- [financetoolkit/fixedincome/ecb_model.py](financetoolkit/fixedincome/ecb_model.py)
- [financetoolkit/fixedincome/euribor_model.py](financetoolkit/fixedincome/euribor_model.py)
- [financetoolkit/fixedincome/fed_model.py](financetoolkit/fixedincome/fed_model.py)
- [financetoolkit/fixedincome/fixedincome_controller.py](financetoolkit/fixedincome/fixedincome_controller.py)
- [financetoolkit/fixedincome/fmp_model.py](financetoolkit/fixedincome/fmp_model.py)
- [financetoolkit/fixedincome/helpers.py](financetoolkit/fixedincome/helpers.py)
- [financetoolkit/fixedincome/yieldcurve_model.py](financetoolkit/fixedincome/yieldcurve_model.py)
- [financetoolkit/risk/helpers.py](financetoolkit/risk/helpers.py)
- [tests/fixedincome/csv/test_fixedincome_controller/test_collect_bond_statistics.csv](tests/fixedincome/csv/test_fixedincome_controller/test_collect_bond_statistics.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_collect_bond_statistics_1.csv](tests/fixedincome/csv/test_fixedincome_controller/test_collect_bond_statistics_1.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_get_bond_equivalent_yield.csv](tests/fixedincome/csv/test_fixedincome_controller/test_get_bond_equivalent_yield.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price.csv](tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price_1.csv](tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price_1.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price_2.csv](tests/fixedincome/csv/test_fixedincome_controller/test_get_derivative_price_2.csv)
- [tests/fixedincome/csv/test_fixedincome_controller/test_get_duration_2.csv](tests/fixedincome/csv/test_fixedincome_controller/test_get_duration_2.csv)
- [tests/fixedincome/json/test_derivative_model/test_get_annuity_factor.json](tests/fixedincome/json/test_derivative_model/test_get_annuity_factor.json)
- [tests/fixedincome/json/test_derivative_model/test_get_annuity_factor_scales_with_tenor.json](tests/fixedincome/json/test_derivative_model/test_get_annuity_factor_scales_with_tenor.json)
- [tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_payer.json](tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_payer.json)
- [tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_receiver.json](tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_receiver.json)
- [tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_scales_with_tenor.json](tests/fixedincome/json/test_derivative_model/test_get_bachelier_price_scales_with_tenor.json)
- [tests/fixedincome/json/test_derivative_model/test_get_black_price_default_tenor_matches_maturity.json](tests/fixedincome/json/test_derivative_model/test_get_black_price_default_tenor_matches_maturity.json)
- [tests/fixedincome/json/test_derivative_model/test_get_black_price_payer.json](tests/fixedincome/json/test_derivative_model/test_get_black_price_payer.json)
- [tests/fixedincome/json/test_derivative_model/test_get_black_price_receiver.json](tests/fixedincome/json/test_derivative_model/test_get_black_price_receiver.json)

</details>



## Purpose and Scope

The Fixed Income Analysis module in the `FinanceToolkit` provides comprehensive tools for analyzing bonds, interest rates, derivatives, and other fixed income securities. This module enables users to perform calculations related to bond pricing, duration, yield to maturity, and derivative pricing, as well as access real-world fixed income data from sources such as the Federal Reserve Economic Data (FRED), the European Central Bank (ECB), the Federal Reserve Bank of New York, and FinancialModelingPrep (FMP).

The module supports advanced fixed income modeling including yield curve construction, swaption pricing under different volatility regimes (Black vs. Bachelier), and credit spread analysis via ICE BofA indices.

## Architecture Overview

The Fixed Income module follows a Model-Controller pattern. The `FixedIncome` controller class ([financetoolkit/fixedincome/fixedincome_controller.py:62-77]()) orchestrates bond calculations and data retrieval, delegating to specialized model modules for specific computations and external data access. It supports incremental caching through the `Cache` controller ([financetoolkit/fixedincome/fixedincome_controller.py:151-151]()).

**Module Architecture Diagram**

```mermaid
flowchart TD
    User["User Interface"] --> FixedIncome["FixedIncome Controller<br/>fixedincome_controller.py"]
    
    subgraph Models ["Calculation & Data Models"]
        FixedIncome --> bond_model["bond_model.py"]
        FixedIncome --> derivative_model["derivative_model.py"]
        FixedIncome --> yieldcurve_model["yieldcurve_model.py"]
        FixedIncome --> fred_model["fred_model.py"]
        FixedIncome --> ecb_model["ecb_model.py"]
        FixedIncome --> fed_model["fed_model.py"]
        FixedIncome --> fmp_model["fmp_model.py"]
        FixedIncome --> euribor_model["euribor_model.py"]
    end
    
    subgraph Logic ["Core Logic"]
        bond_model --> get_bond_price["get_bond_price()"]
        bond_model --> get_macaulays_duration["get_macaulays_duration()"]
        derivative_model --> get_black_price["get_black_price()"]
        yieldcurve_model --> get_par_yield["get_par_yield()"]
    end
```

Sources: [financetoolkit/fixedincome/fixedincome_controller.py:1-28](), [financetoolkit/fixedincome/bond_model.py:1-6]()

## FixedIncome Controller

The `FixedIncome` controller is the central hub. It manages API keys for FRED and FMP, handles date validation, and configures caching for all underlying requests.

### Initialization

The controller can be initialized with specific date ranges and API keys. If no `fred_api_key` is provided, it attempts to read from the `FRED_API_KEY` environment variable ([financetoolkit/fixedincome/fixedincome_controller.py:35-35]()).

```python
from financetoolkit import FixedIncome

fixedincome = FixedIncome(
    start_date='2020-01-01',
    end_date='2023-12-31',
    fred_api_key='your_key_here',
    api_key='fmp_key_here'
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_date` | str | 100 years ago | Start date for data retrieval (YYYY-MM-DD). |
| `end_date` | str | Today | End date for data retrieval (YYYY-MM-DD). |
| `quarterly` | bool | True | Whether to return data in quarterly frequency. |
| `rounding` | int | 4 | Number of decimals for results. |
| `fred_api_key`| str | Env Var | Key for ICE BofA bond index data. |
| `api_key` | str | "" | FMP API key for Treasury par yield curve rates. |

Sources: [financetoolkit/fixedincome/fixedincome_controller.py:68-94](), [financetoolkit/fixedincome/fixedincome_controller.py:138-148]()

## Bond Analysis Functionality

### Bond Statistics

The `collect_bond_statistics` method ([financetoolkit/fixedincome/fixedincome_controller.py:105-105]()) returns a comprehensive suite of metrics for a single bond definition.

**Bond Calculation Flow Diagram**

```mermaid
flowchart LR
    Input["Bond Params:<br/>Par, Coupon, YTM,<br/>Maturity, Freq"] --> Stats["collect_bond_statistics()"]
    
    subgraph BondModel ["bond_model.py"]
        Stats --> BP["get_bond_price()"]
        Stats --> CY["get_current_yield()"]
        Stats --> MD["get_macaulays_duration()"]
        Stats --> ModD["get_modified_duration()"]
        Stats --> ED["get_effective_duration()"]
        Stats --> Conv["get_convexity()"]
    end
    
    BP --> Output["pd.Series:<br/>Bond Metrics"]
```

| Statistic | Logic / Formula | File Reference |
|-----------|-----------------|----------------|
| **Present Value** | $\sum_{t=1}^{n} \frac{C}{(1 + y/m)^t} + \frac{F}{(1 + y/m)^n}$ | [bond_model.py:7-62]() |
| **Current Yield** | $(Coupon \times Par) / Price$ | [bond_model.py:65-79]() |
| **YTM** | Solved via Secant Method iterations | [bond_model.py:120-171]() |
| **Macaulay Duration** | $\frac{\sum t \times PV(CF_t)}{Price}$ | [bond_model.py:174-222]() |
| **Modified Duration** | $Macaulay / (1 + y/m)$ | [bond_model.py:225-272]() |
| **DV01** | Dollar Value of 1 Basis Point | [bond_model.py:327-361]() |
| **Convexity** | Second derivative of price w.r.t yield | [bond_model.py:364-411]() |

Sources: [financetoolkit/fixedincome/bond_model.py:7-411](), [financetoolkit/fixedincome/fixedincome_controller.py:105-259]()

## Yield Curve Modeling

The `yieldcurve_model` provides functions to derive forward rates and par yields from a spot curve.

### Forward Rates
Calculates the implied rate between two future points ([financetoolkit/fixedincome/yieldcurve_model.py:9-14]()):
$$Forward Rate = \left(\frac{(1 + r_{far})^{t_{far}}}{(1 + r_{near})^{t_{near}}}\right)^{\frac{1}{t_{far} - t_{near}}} - 1$$
This implementation treats rates as effective annual rates ([financetoolkit/fixedincome/yieldcurve_model.py:33-40]()).

### Par Yields
Derives the coupon rate that makes a bond price equal to par given a spot curve ([financetoolkit/fixedincome/yieldcurve_model.py:83-88]()). It uses linear interpolation to find rates for maturities between provided data points ([financetoolkit/fixedincome/yieldcurve_model.py:160-162]()).

Sources: [financetoolkit/fixedincome/yieldcurve_model.py:9-80](), [financetoolkit/fixedincome/yieldcurve_model.py:83-165]()

## Derivative Pricing Models

The `derivative_model` implements two primary models for interest rate swaptions: Black (lognormal) and Bachelier (normal).

### Black Model
Assumes the forward rate is lognormally distributed ([financetoolkit/fixedincome/derivative_model.py:150-151]()). It is undefined for zero or negative rates ([financetoolkit/fixedincome/derivative_model.py:159-160]()). The model uses an annuity factor (PVBP) to discount the payoff ([financetoolkit/fixedincome/derivative_model.py:146-148]()).

### Bachelier Model
Assumes the forward rate is normally distributed ([financetoolkit/fixedincome/derivative_model.py:228-229]()). This is the standard for markets with low or negative interest rates as it remains defined when rates are $\le 0$ ([financetoolkit/fixedincome/derivative_model.py:234-237]()).

### Volatility Conversion
The utility function `_convert_volatility` ([financetoolkit/fixedincome/derivative_model.py:9-14]()) allows for approximation between lognormal and normal volatility quotes using the relation $\sigma_{normal} \approx \sigma_{lognormal} \times ForwardRate$ ([financetoolkit/fixedincome/derivative_model.py:32-32]()).

Sources: [financetoolkit/fixedincome/derivative_model.py:9-79](), [financetoolkit/fixedincome/derivative_model.py:124-210](), [financetoolkit/fixedincome/derivative_model.py:213-294]()

## Market Data Sources

The toolkit integrates with several institutional data providers.

### Federal Reserve (Fed)
Collects overnight rates and funding data from the Federal Reserve Bank of New York ([financetoolkit/fixedincome/fed_model.py:13-25]()).
- **EFFR**: Effective Federal Funds Rate ([financetoolkit/fixedincome/fed_model.py:98-121]()).
- **SOFR**: Secured Overnight Financing Rate ([financetoolkit/fixedincome/fed_model.py:202-225]()).
- **OBFR**: Overnight Banking Funding Rate ([financetoolkit/fixedincome/fed_model.py:124-147]()).

### European Central Bank (ECB) & Euribor
- **ECB Policy Rates**: MRO, Marginal Lending, and Deposit facilities ([financetoolkit/fixedincome/ecb_model.py:10-70]()).
- **Euribor**: Supports 1M, 3M, 6M, and 1Y maturities. Includes support for "Real" (inflation-adjusted) 3M Euribor ([financetoolkit/fixedincome/euribor_model.py:10-37]()).

### FinancialModelingPrep (FMP)
Retrieves the official U.S. Treasury par yield curve rates ([financetoolkit/fixedincome/fmp_model.py:36-47]()). The implementation paginates in 90-day windows due to API limitations ([financetoolkit/fixedincome/fmp_model.py:17-18]()) and supports incremental caching to minimize API hits ([financetoolkit/fixedincome/fmp_model.py:105-123]()).

### FRED (ICE BofA Indices)
Provides Option-Adjusted Spreads (OAS), Effective Yields, and Total Returns for corporate bonds categorized by rating (AAA to CCC) and maturity buckets ([financetoolkit/fixedincome/fred_model.py:18-47]()).

Sources: [financetoolkit/fixedincome/fed_model.py:37-95](), [financetoolkit/fixedincome/ecb_model.py:10-70](), [financetoolkit/fixedincome/euribor_model.py:10-61](), [financetoolkit/fixedincome/fmp_model.py:36-190](), [financetoolkit/fixedincome/helpers.py:17-74]()

## Data Flow and Normalization

All rates retrieved from external sources (ECB, Fed, FMP) are normalized to decimals before being returned by the controller, even if the source provides them as percentage points ([financetoolkit/fixedincome/fmp_model.py:68-74](), [financetoolkit/fixedincome/ecb_model.py:26-26]()).

**Data Normalization Flow**

```mermaid
sequenceDiagram
    participant C as FixedIncome Controller
    participant M as Model (e.g., fed_model)
    participant API as External API (Fed/ECB)
    
    C->>M: get_effective_federal_funds_rate()
    M->>API: HTTP Request (CSV/JSON)
    API-->>M: Response (Rates in %)
    M->>M: Divide by 100
    M-->>C: DataFrame (Rates in Decimals)
    C-->>User: Final Result
```

Sources: [financetoolkit/fixedincome/fed_model.py:112-119](), [financetoolkit/fixedincome/ecb_model.py:26-26](), [financetoolkit/fixedincome/euribor_model.py:59-59]()

---

# Page: Econometrics Module

# Econometrics Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [financetoolkit/econometrics/causal_inference_model.py](financetoolkit/econometrics/causal_inference_model.py)
- [financetoolkit/econometrics/econometrics_controller.py](financetoolkit/econometrics/econometrics_controller.py)
- [financetoolkit/econometrics/event_study_model.py](financetoolkit/econometrics/event_study_model.py)
- [financetoolkit/econometrics/fama_macbeth_model.py](financetoolkit/econometrics/fama_macbeth_model.py)
- [financetoolkit/econometrics/forecast_evaluation_model.py](financetoolkit/econometrics/forecast_evaluation_model.py)
- [financetoolkit/econometrics/panel_data_model.py](financetoolkit/econometrics/panel_data_model.py)
- [financetoolkit/econometrics/regression_model.py](financetoolkit/econometrics/regression_model.py)
- [financetoolkit/econometrics/specification_tests_model.py](financetoolkit/econometrics/specification_tests_model.py)
- [pyproject.toml](pyproject.toml)
- [tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv](tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv](tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv)
- [tests/econometrics/test_econometrics_controller.py](tests/econometrics/test_econometrics_controller.py)
- [uv.lock](uv.lock)

</details>



The Econometrics module is an optional extension for the FinanceToolkit designed for the statistical analysis of financial time series. It provides tools for testing stationarity, identifying long-run equilibrium relationships (cointegration), determining predictive lead-lag relationships (Granger causality), and performing causal inference. These methods are foundational for strategies such as pairs trading, spread modeling, and structural break analysis.

The module is accessed via the `toolkit.econometrics` property and requires the `financetoolkit[econometrics]` extra, which installs `statsmodels` and `linearmodels` [pyproject.toml:57-60]().

## Module Architecture

The `Econometrics` controller orchestrates various specialized models, ranging from simple OLS regressions to complex panel data estimators and causal inference methods.

### Econometrics System Map

```mermaid
graph TD
    subgraph "Econometrics Controller"
        EC["Econometrics Class<br/>financetoolkit/econometrics/econometrics_controller.py"]
    end

    subgraph "Regression & Testing"
        RM["Regression Model<br/>regression_model.py"]
        HTM["Hypothesis Testing Model<br/>hypothesis_testing_model.py"]
        FMM["Fama-MacBeth Model<br/>fama_macbeth_model.py"]
    end

    subgraph "Time Series & Dynamics"
        URM["Unit Root Model<br/>unitroot_model.py"]
        CM["Cointegration Model<br/>cointegration_model.py"]
        TSM["Time Series Model<br/>time_series_model.py"]
        CSM["Causality Model<br/>causality_model.py"]
    end

    subgraph "Causal & Structural"
        CIM["Causal Inference Model<br/>causal_inference_model.py"]
        ESM["Event Study Model<br/>event_study_model.py"]
        PDM["Panel Data Model<br/>panel_data_model.py"]
    end

    EC --> RM
    EC --> HTM
    EC --> FMM
    EC --> URM
    EC --> CM
    EC --> TSM
    EC --> CSM
    EC --> CIM
    EC --> ESM
    EC --> PDM
```
Sources: [financetoolkit/econometrics/econometrics_controller.py:11-25]()

## Sub-Topic Overview

### Regression and Hypothesis Testing
This area covers the estimation of linear relationships and the diagnostic testing of those models. It includes standard Ordinary Least Squares (OLS), Weighted Least Squares (WLS), and Generalized Least Squares (GLS). It also provides the Fama-MacBeth procedure for cross-sectional asset pricing tests and panel data models (Fixed and Random Effects). Diagnostics include tests for heteroskedasticity (Breusch-Pagan), autocorrelation (Durbin-Watson), and ARCH effects.

For details, see [Regression and Hypothesis Testing](#10.1).

Sources: [financetoolkit/econometrics/regression_model.py:116-137](), [financetoolkit/econometrics/panel_data_model.py:162-178](), [financetoolkit/econometrics/econometrics_controller.py:117-142]()

### Time Series and Causality Analysis
Focuses on the dynamic properties of financial data over time. This includes Unit Root tests (ADF, KPSS, Phillips-Perron) to determine if a series is stationary, Cointegration tests (Engle-Granger, Johansen) to find stable long-term relationships between non-stationary assets, and Granger Causality to see if one series helps predict another. It also supports Vector Autoregression (VAR) and forecast evaluation using the Diebold-Mariano test.

For details, see [Time Series and Causality Analysis](#10.2).

Sources: [financetoolkit/econometrics/unitroot_model.py](), [financetoolkit/econometrics/causality_model.py](), [financetoolkit/econometrics/forecast_evaluation_model.py:41-82]()

### Causal Inference and Event Studies
These methods isolate the impact of specific "treatments" or events on financial assets. The module supports Instrumental Variables (2SLS) to handle endogeneity, Difference-in-Differences (DiD) for policy impact, and Synthetic Control methods. The Event Study implementation follows the MacKinlay (1997) methodology to calculate Abnormal Returns (AR) and Cumulative Abnormal Returns (CAR) around corporate events like earnings calls or M&A announcements.

For details, see [Causal Inference and Event Studies](#10.3).

Sources: [financetoolkit/econometrics/causal_inference_model.py:27-68](), [financetoolkit/econometrics/event_study_model.py:12-52]()

## Code Entity Association

The following table maps common econometric concepts to their specific implementations within the toolkit.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **OLS Regression** | `get_ols` | [financetoolkit/econometrics/regression_model.py]() |
| **Fixed Effects** | `get_fixed_effects` | [financetoolkit/econometrics/panel_data_model.py]() |
| **Unit Root (ADF)** | `get_augmented_dickey_fuller` | [financetoolkit/econometrics/unitroot_model.py]() |
| **Event Study** | `get_event_study` | [financetoolkit/econometrics/event_study_model.py]() |
| **2SLS IV** | `get_iv_2sls` | [financetoolkit/econometrics/causal_inference_model.py]() |
| **Diebold-Mariano** | `get_diebold_mariano_test` | [financetoolkit/econometrics/forecast_evaluation_model.py]() |

## Initialization and Usage

The module is typically initialized through the main `Toolkit` class. It utilizes the historical data already fetched by the controller to perform statistical tests.

```python
from financetoolkit import Toolkit

# Initialize with desired tickers
companies = Toolkit(["AAPL", "MSFT", "GOOGL"], api_key="YOUR_API_KEY")

# Access econometrics methods
# Example: Perform an ARCH-LM test for volatility clustering
arch_test = companies.econometrics.get_arch_lm_test(period="daily", lags=5)
```
Sources: [financetoolkit/econometrics/econometrics_controller.py:80-87](), [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-98]()

---

# Page: Regression and Hypothesis Testing

# Regression and Hypothesis Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/econometrics/causal_inference_model.py](financetoolkit/econometrics/causal_inference_model.py)
- [financetoolkit/econometrics/econometrics_controller.py](financetoolkit/econometrics/econometrics_controller.py)
- [financetoolkit/econometrics/event_study_model.py](financetoolkit/econometrics/event_study_model.py)
- [financetoolkit/econometrics/fama_macbeth_model.py](financetoolkit/econometrics/fama_macbeth_model.py)
- [financetoolkit/econometrics/forecast_evaluation_model.py](financetoolkit/econometrics/forecast_evaluation_model.py)
- [financetoolkit/econometrics/hypothesis_testing_model.py](financetoolkit/econometrics/hypothesis_testing_model.py)
- [financetoolkit/econometrics/panel_data_model.py](financetoolkit/econometrics/panel_data_model.py)
- [financetoolkit/econometrics/regression_model.py](financetoolkit/econometrics/regression_model.py)
- [financetoolkit/econometrics/specification_tests_model.py](financetoolkit/econometrics/specification_tests_model.py)
- [tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv](tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_fama_macbeth_regression.csv](tests/econometrics/csv/test_econometrics_controller/test_get_fama_macbeth_regression.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_fama_macbeth_regression_explicit_tickers.csv](tests/econometrics/csv/test_econometrics_controller/test_get_fama_macbeth_regression_explicit_tickers.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_impulse_response_function_reduced_form.csv](tests/econometrics/csv/test_econometrics_controller/test_get_impulse_response_function_reduced_form.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_ols_hac.csv](tests/econometrics/csv/test_econometrics_controller/test_get_ols_hac.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv](tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_synthetic_control.csv](tests/econometrics/csv/test_econometrics_controller/test_get_synthetic_control.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_synthetic_control_default_donor_tickers.csv](tests/econometrics/csv/test_econometrics_controller/test_get_synthetic_control_default_donor_tickers.csv)
- [tests/econometrics/test_econometrics_controller.py](tests/econometrics/test_econometrics_controller.py)

</details>



The `Econometrics` module provides a comprehensive suite of statistical tools for analyzing financial time series and panel data. It facilitates rigorous testing of market theories, asset pricing models, and forecasting accuracy. The module is built on top of `statsmodels`, `linearmodels`, and `scipy`, providing a high-level interface for complex econometric procedures.

## Overview of Regression Models

The toolkit implements several variations of linear regression to handle different financial data structures and error term behaviors. All regression models share a common normalization pipeline via `_to_design_matrix` and `_to_target_vector` [financetoolkit/econometrics/regression_model.py:27-66]().

### Ordinary, Weighted, and Generalized Least Squares
The core estimators are implemented in `regression_model.py`:
*   **OLS (`get_ols`)**: Standard linear regression. It includes support for robust covariance estimators (HC0-HC3) and Heteroskedasticity and Autocorrelation Consistent (HAC) standard errors [financetoolkit/econometrics/regression_model.py:246-302]().
*   **WLS (`get_wls`)**: Weighted Least Squares, useful when observations have unequal variance [financetoolkit/econometrics/regression_model.py:305-364]().
*   **GLS (`get_gls`)**: Generalized Least Squares, allowing for a custom covariance matrix $\Omega$ to handle complex autocorrelation or heteroskedasticity structures [financetoolkit/econometrics/regression_model.py:367-428]().

### Data Flow: Regression Normalization
```mermaid
graph TD
    subgraph "Input Space"
        A["pd.DataFrame (X)"]
        B["pd.Series (y)"]
    end

    subgraph "econometrics/regression_model.py"
        C["_to_design_matrix"]
        D["_to_target_vector"]
        E["_validate_design"]
        F["statsmodels.OLS/WLS/GLS"]
        G["_from_statsmodels_ols"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H["Standardized Result Dict"]
```
**Sources:** [financetoolkit/econometrics/regression_model.py:27-113](), [financetoolkit/econometrics/regression_model.py:179-243]()

## Panel Data and Cross-Sectional Models

Financial data often comes in "panels" (multiple assets over multiple time periods). The toolkit handles this using the `linearmodels` backend.

### Panel Models
*   **Fixed Effects (`get_fixed_effects`)**: Controls for unobserved time-invariant entity characteristics or entity-invariant time characteristics [financetoolkit/econometrics/panel_data_model.py:162-243]().
*   **Random Effects (`get_random_effects`)**: Assumes individual effects are uncorrelated with regressors. Includes the **Hausman Test** to determine if RE is consistent compared to FE [financetoolkit/econometrics/panel_data_model.py:246-335]().

### Fama-MacBeth Regression
The `get_fama_macbeth_regression` function implements the two-step procedure common in empirical asset pricing:
1.  **Step 1**: Time-series regressions to estimate factor loadings (betas).
2.  **Step 2**: Cross-sectional regressions of returns on estimated loadings for every time period to estimate risk premia [financetoolkit/econometrics/fama_macbeth_model.py:22-108]().

**Sources:** [financetoolkit/econometrics/panel_data_model.py:7-9](), [financetoolkit/econometrics/fama_macbeth_model.py:1-20]()

## Specification and Diagnostic Tests

To ensure the validity of regression results, the toolkit provides several diagnostic tests.

| Test | Function | Purpose |
| :--- | :--- | :--- |
| **Breusch-Pagan** | `get_breusch_pagan_test` | Tests for linear heteroskedasticity in residuals [financetoolkit/econometrics/specification_tests_model.py:29-85](). |
| **White Test** | `get_white_test` | General test for heteroskedasticity (includes non-linear forms) [financetoolkit/econometrics/specification_tests_model.py:88-142](). |
| **Durbin-Watson** | `get_durbin_watson_test` | Tests for first-order autocorrelation in residuals [financetoolkit/econometrics/specification_tests_model.py:145-201](). |
| **CUSUM** | `get_cusum_test` | Tests for structural stability of coefficients over time [financetoolkit/econometrics/specification_tests_model.py:313-366](). |
| **ARCH-LM** | `get_arch_lm_test` | Tests for volatility clustering (Engle's LM test) [financetoolkit/econometrics/econometrics_controller.py:117-177](). |
| **Jarque-Bera** | `get_jarque_bera_test` | Tests for normality of returns (skewness and kurtosis) [financetoolkit/econometrics/econometrics_controller.py:216-271](). |

**Sources:** [financetoolkit/econometrics/specification_tests_model.py:9-11](), [financetoolkit/econometrics/econometrics_controller.py:11-25]()

## Causal Inference and Event Studies

### Instrumental Variables (2SLS)
The `get_iv_2sls` function addresses endogeneity. It uses `instruments` to isolate exogenous variation in `x_endogenous` via Two-Stage Least Squares [financetoolkit/econometrics/causal_inference_model.py:27-130]().

### Event Studies
The `get_event_study` function measures the impact of corporate events (e.g., earnings announcements) by calculating **Cumulative Abnormal Returns (CAR)** relative to a market model estimated during a clean "estimation window" [financetoolkit/econometrics/event_study_model.py:12-82]().

### Forecast Evaluation
The **Diebold-Mariano test** (`get_diebold_mariano_test`) allows for comparing the accuracy of two competing forecasts (e.g., two different GARCH models) against realized values, incorporating Newey-West long-run variance to handle autocorrelated loss differentials [financetoolkit/econometrics/forecast_evaluation_model.py:41-116]().

## Code Entity Mapping

The following diagram maps the logical econometric concepts to the specific internal model implementations.

```mermaid
graph LR
    subgraph "Econometrics Controller"
        EC["Econometrics Class"]
    end

    subgraph "Model Implementations"
        RM["regression_model.py"]
        PDM["panel_data_model.py"]
        STM["specification_tests_model.py"]
        CIM["causal_inference_model.py"]
        ESM["event_study_model.py"]
        FEM["forecast_evaluation_model.py"]
    end

    EC -- "get_ols / get_wls" --> RM
    EC -- "get_fixed_effects" --> PDM
    EC -- "get_breusch_pagan_test" --> STM
    EC -- "get_iv_2sls" --> CIM
    EC -- "get_event_study" --> ESM
    EC -- "get_diebold_mariano_test" --> FEM
```
**Sources:** [financetoolkit/econometrics/econometrics_controller.py:11-25](), [financetoolkit/econometrics/econometrics_controller.py:43-113]()

### Key Classes and Functions Summary
*   **`Econometrics`**: The main entry point within the `Toolkit` instance (`toolkit.econometrics`) [financetoolkit/econometrics/econometrics_controller.py:43-87]().
*   **`regression_summary_table`**: Utility to convert raw regression results into a user-friendly `pd.DataFrame` with coefficients, t-stats, and p-values [financetoolkit/econometrics/regression_model.py:116-137]().
*   **`_newey_west_long_run_variance`**: Internal helper for calculating HAC variances in hand-built tests like Diebold-Mariano [financetoolkit/econometrics/forecast_evaluation_model.py:17-38]().

**Sources:** [financetoolkit/econometrics/regression_model.py:116-137](), [financetoolkit/econometrics/forecast_evaluation_model.py:17-38](), [financetoolkit/econometrics/econometrics_controller.py:43-87]()

---

# Page: Time Series and Causality Analysis

# Time Series and Causality Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/econometrics/causality_model.py](financetoolkit/econometrics/causality_model.py)
- [financetoolkit/econometrics/time_series_model.py](financetoolkit/econometrics/time_series_model.py)
- [financetoolkit/econometrics/unitroot_model.py](financetoolkit/econometrics/unitroot_model.py)
- [tests/econometrics/csv/test_econometrics_controller/test_get_impulse_response_function.csv](tests/econometrics/csv/test_econometrics_controller/test_get_impulse_response_function.csv)
- [tests/econometrics/csv/test_time_series_model/test_get_impulse_response_function_impact_response_matches_shock_std.csv](tests/econometrics/csv/test_time_series_model/test_get_impulse_response_function_impact_response_matches_shock_std.csv)
- [tests/econometrics/test_reference_validation.py](tests/econometrics/test_reference_validation.py)
- [tests/econometrics/test_time_series_model.py](tests/econometrics/test_time_series_model.py)

</details>



The **Econometrics Module** in the FinanceToolkit provides a suite of advanced statistical tools for analyzing financial time series. This page documents the implementation of unit root tests for stationarity, cointegration analysis for long-term relationships, Vector Autoregression (VAR) models, and causal inference through Granger causality and forecast evaluation.

The module leverages `statsmodels` as its primary engine while providing a standardized interface and enriched output tables for financial analysis.

## 1. Unit Root and Stationarity Tests

Determining whether a series is stationary is a prerequisite for most time series models. The toolkit implements three primary tests to detect unit roots and structural breaks.

### Augmented Dickey-Fuller (ADF)
The ADF test evaluates the null hypothesis that a series has a unit root (non-stationary). It regresses the first difference of the series on its lagged level and lagged differences [financetoolkit/econometrics/unitroot_model.py:59-62](). The lag length is automatically selected by minimizing the Akaike Information Criterion (AIC) [financetoolkit/econometrics/unitroot_model.py:70-72]().

### KPSS Test
The Kwiatkowski-Phillips-Schmidt-Shin (KPSS) test is the complement to ADF. Its null hypothesis is that the series is stationary [financetoolkit/econometrics/unitroot_model.py:143-145](). It is used alongside ADF to triangulate stationarity: if ADF rejects a unit root and KPSS fails to reject stationarity, the series is confidently stationary [financetoolkit/econometrics/unitroot_model.py:149-151]().

### Zivot-Andrews Test
This test extends the ADF framework by allowing for a single structural break in the intercept, the trend, or both [financetoolkit/econometrics/unitroot_model.py:273-276](). This is critical for financial data where regime shifts (e.g., market crashes) can make a stationary series appear non-stationary in standard tests.

| Test | Null Hypothesis ($H_0$) | Key Function |
| :--- | :--- | :--- |
| **ADF** | Series has a unit root (Non-stationary) | `get_augmented_dickey_fuller` |
| **KPSS** | Series is stationary | `get_kpss_test` |
| **Zivot-Andrews** | Unit root with no structural break | `get_zivot_andrews_test` |

**Sources:** [financetoolkit/econometrics/unitroot_model.py:52-133](), [financetoolkit/econometrics/unitroot_model.py:136-224](), [financetoolkit/econometrics/unitroot_model.py:269-346]()

---

## 2. Cointegration Analysis

Cointegration tests determine if a linear combination of non-stationary variables is stationary, implying a long-run equilibrium relationship (e.g., pairs trading).

### Engle-Granger Test
A two-step approach:
1. Regress `series_a` on `series_b` to find the "spread".
2. Perform an ADF test on the residuals of that regression [financetoolkit/econometrics/cointegration_model.py:32-35]().

### Johansen Test
Unlike Engle-Granger, the Johansen test can detect multiple cointegrating vectors among more than two series [financetoolkit/econometrics/cointegration_model.py:100-103](). It uses a Vector Error Correction Model (VECM) framework to estimate the rank of the cointegration matrix.

**Sources:** [financetoolkit/econometrics/cointegration_model.py:28-91](), [financetoolkit/econometrics/cointegration_model.py:94-173]()

---

## 3. VAR Models and Impulse Responses

For multivariate time series, the toolkit implements Vector Autoregression (VAR) to capture the linear interdependencies among multiple series.

### Vector Autoregression (VAR)
The `get_var_forecast` function fits a model where each variable is a linear function of past lags of itself and past lags of all other variables in the system [financetoolkit/econometrics/time_series_model.py:196-199]().
- **Implementation**: Uses `statsmodels.tsa.vector_ar.var_model.VAR` [financetoolkit/econometrics/time_series_model.py:237-239]().
- **Output**: Returns coefficient matrices, intercepts, residuals, and multi-step forecasts [financetoolkit/econometrics/time_series_model.py:245-257]().

### Impulse Response Function (IRF)
IRFs trace the effect of a one-standard-deviation shock to one variable on the current and future values of all variables in the VAR system [financetoolkit/econometrics/time_series_model.py:304-307](). This is used to visualize how shocks propagate through a financial system.

**Sources:** [financetoolkit/econometrics/time_series_model.py:192-261](), [financetoolkit/econometrics/time_series_model.py:300-358]()

---

## 4. Granger Causality and Forecast Evaluation

### Granger Causality
This test determines if past values of `series_b` provide statistically significant information about future values of `series_a` beyond what is provided by past values of `series_a` alone [financetoolkit/econometrics/causality_model.py:22-25]().
- **Mechanism**: Compares a restricted regression (only lags of `series_a`) against an unrestricted regression (lags of both `series_a` and `series_b`) using an F-test [financetoolkit/econometrics/causality_model.py:29-33]().

### Diebold-Mariano Test
The Diebold-Mariano test evaluates whether two sets of forecasts are significantly different in their accuracy [financetoolkit/econometrics/forecast_evaluation_model.py:18-21](). It tests the null hypothesis that the mean loss differential between two forecasts is zero [financetoolkit/econometrics/forecast_evaluation_model.py:23-25]().

**Sources:** [financetoolkit/econometrics/causality_model.py:15-76](), [financetoolkit/econometrics/forecast_evaluation_model.py:14-88]()

---

## 5. System Architecture and Data Flow

The following diagrams illustrate how the econometrics models bridge the gap between high-level statistical requests and the underlying computational engines.

### Diagram: Econometrics Logic Flow
This diagram shows the relationship between the internal model functions and the external libraries.

```mermaid
graph TD
    subgraph "Natural Language / API Space"
        User["User Request: 'Is AAPL cointegrated with MSFT?'"]
    end

    subgraph "Code Entity Space: financetoolkit.econometrics"
        CointModel["cointegration_model.py"]
        UnitRoot["unitroot_model.py"]
        TSModel["time_series_model.py"]
        
        CointModel -->|calls| UnitRoot
        TSModel -->|get_var_forecast| VAR_Class["statsmodels.tsa.api.VAR"]
    end

    subgraph "External Engines"
        SM["statsmodels.tsa.stattools"]
        ADF_Func["adfuller()"]
        KPSS_Func["kpss()"]
    end

    User --> CointModel
    CointModel -->|get_engle_granger_test| SM
    UnitRoot -->|get_augmented_dickey_fuller| ADF_Func
    UnitRoot -->|get_kpss_test| KPSS_Func
```
**Sources:** [financetoolkit/econometrics/cointegration_model.py:10](), [financetoolkit/econometrics/unitroot_model.py:10](), [financetoolkit/econometrics/time_series_model.py:7-10]()

### Diagram: VAR and IRF Execution Pipeline
This diagram tracks the data transformation from raw DataFrames to impulse response outputs.

```mermaid
sequenceDiagram
    participant DF as pd.DataFrame
    participant VAR as time_series_model.get_var_forecast
    participant SM_VAR as statsmodels.tsa.vector_ar.VAR
    participant IRF as time_series_model.get_impulse_response_function

    DF->>VAR: Input Time Series
    VAR->>SM_VAR: Fit(lags, trend)
    SM_VAR-->>VAR: Fitted Results
    VAR->>IRF: Pass fitted model
    IRF->>SM_VAR: irf(periods)
    SM_VAR-->>IRF: Orthogonalized IRF
    IRF-->>DF: Return pd.DataFrame (Horizon vs Response)
```
**Sources:** [financetoolkit/econometrics/time_series_model.py:237-243](), [financetoolkit/econometrics/time_series_model.py:345-351]()

---

## 6. Implementation Details: ARIMA and VAR

The toolkit provides specialized wrappers for ARIMA and VAR models to ensure they return clean, dictionary-based results suitable for financial reporting.

### ARIMA Implementation
The `get_arima_forecast` function handles the "Integrated" (d) part of ARIMA by applying differencing and then reconstructing the forecast levels automatically [financetoolkit/econometrics/time_series_model.py:72-76]().

- **Identifiability**: The documentation warns that for $p+q \ge 4$, coefficients may become unstable due to near-canceling roots [financetoolkit/econometrics/time_series_model.py:122-127]().
- **Summary Table**: The `arima_summary_table` function formats the raw `statsmodels` coefficients into a standard DataFrame with Intercept, AR, and MA rows [financetoolkit/econometrics/time_series_model.py:25-54]().

### VAR Constraints
The VAR implementation enforces specific data requirements to prevent degenerate fits:
- **Minimum Observations**: `MINIMUM_VAR_OBSERVATIONS_BUFFER = 5` [financetoolkit/econometrics/time_series_model.py:14]().
- **Minimum Series**: At least 2 series are required (`MINIMUM_VAR_SERIES = 2`) [financetoolkit/econometrics/time_series_model.py:15]().

**Sources:** [financetoolkit/econometrics/time_series_model.py:13-15](), [financetoolkit/econometrics/time_series_model.py:57-113](), [financetoolkit/econometrics/time_series_model.py:192-230]()

---

# Page: Causal Inference and Event Studies

# Causal Inference and Event Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/econometrics/causal_inference_model.py](financetoolkit/econometrics/causal_inference_model.py)
- [financetoolkit/econometrics/cointegration_model.py](financetoolkit/econometrics/cointegration_model.py)
- [financetoolkit/econometrics/diagnostics_model.py](financetoolkit/econometrics/diagnostics_model.py)
- [financetoolkit/econometrics/econometrics_controller.py](financetoolkit/econometrics/econometrics_controller.py)
- [financetoolkit/econometrics/event_study_model.py](financetoolkit/econometrics/event_study_model.py)
- [financetoolkit/econometrics/fama_macbeth_model.py](financetoolkit/econometrics/fama_macbeth_model.py)
- [financetoolkit/econometrics/forecast_evaluation_model.py](financetoolkit/econometrics/forecast_evaluation_model.py)
- [financetoolkit/econometrics/panel_data_model.py](financetoolkit/econometrics/panel_data_model.py)
- [financetoolkit/econometrics/regression_model.py](financetoolkit/econometrics/regression_model.py)
- [financetoolkit/econometrics/specification_tests_model.py](financetoolkit/econometrics/specification_tests_model.py)
- [tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv](tests/econometrics/csv/test_causal_inference_model/test_get_synthetic_control_recovers_known_treatment_effect.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_breusch_pagan_test.csv](tests/econometrics/csv/test_econometrics_controller/test_get_breusch_pagan_test.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_chow_test.csv](tests/econometrics/csv/test_econometrics_controller/test_get_chow_test.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_cusum_test_1.csv](tests/econometrics/csv/test_econometrics_controller/test_get_cusum_test_1.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_difference_in_differences.csv](tests/econometrics/csv/test_econometrics_controller/test_get_difference_in_differences.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_difference_in_differences_explicit_control.csv](tests/econometrics/csv/test_econometrics_controller/test_get_difference_in_differences_explicit_control.csv)
- [tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv](tests/econometrics/csv/test_econometrics_controller/test_get_out_of_sample_validation_arima.csv)
- [tests/econometrics/test_econometrics_controller.py](tests/econometrics/test_econometrics_controller.py)

</details>



The `Econometrics` module in the FinanceToolkit provides a robust framework for identifying causal relationships and analyzing the impact of discrete events on financial time series. This sub-module implements canonical econometric methods such as Difference-in-Differences (DiD), Synthetic Control, and Event Studies (Abnormal Returns), alongside structural stability tests like the Chow test.

## Causal Inference Methods

Causal inference methods allow analysts to estimate the effect of a specific treatment or policy intervention by comparing treated entities against a control group.

### Difference-in-Differences (DiD)
The `get_difference_in_differences` function estimates the causal effect of a treatment by comparing the changes in outcomes over time between a group that is enrolled in a program (the treatment group) and a group that is not (the control group) [financetoolkit/econometrics/causal_inference_model.py:189-215](). It fits an OLS model of the form:
$$Y = \alpha + \beta_1 \cdot \text{Treated} + \beta_2 \cdot \text{Post} + \beta_3 \cdot (\text{Treated} \times \text{Post}) + \epsilon$$
Where $\beta_3$ represents the Difference-in-Differences estimator [financetoolkit/econometrics/causal_inference_model.py:205-210]().

### Synthetic Control Method
The `get_synthetic_control` function constructs a weighted combination of "donor" entities (control group) to create a "synthetic" version of the treated entity [financetoolkit/econometrics/causal_inference_model.py:284-310](). This synthetic unit mimics the treated unit's behavior during the pre-treatment period. The treatment effect is calculated as the difference between the actual treated entity's performance and the synthetic control's performance in the post-treatment period [financetoolkit/econometrics/causal_inference_model.py:311-315]().

### Instrumental Variables (2SLS)
When regressors are endogenous (correlated with the error term), `get_iv_2sls` uses the Two-Stage Least Squares method via `linearmodels.iv.IV2SLS` to recover consistent causal estimates [financetoolkit/econometrics/causal_inference_model.py:27-37]().

**Causal Inference Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Y["Target Vector (y)"]
        X["Regressors (x)"]
        D["Donor Pool / Control"]
    end

    subgraph "causal_inference_model.py"
        DID["get_difference_in_differences"]
        SCM["get_synthetic_control"]
        IV["get_iv_2sls"]
        
        SCM_OPT["scipy.optimize.minimize"]
        IV_EXEC["linearmodels.iv.IV2SLS"]
    end

    subgraph "Regression Core"
        OLS["regression_model.get_ols"]
    end

    Y & X --> DID
    DID --> OLS
    D & Y --> SCM
    SCM --> SCM_OPT
    Y & X --> IV
    IV --> IV_EXEC
```
Sources: [financetoolkit/econometrics/causal_inference_model.py:27-130](), [financetoolkit/econometrics/causal_inference_model.py:189-230](), [financetoolkit/econometrics/causal_inference_model.py:284-350]()

---

## Event Study Analysis

The Event Study module measures the stock-price impact of corporate events (e.g., earnings announcements, M&A deals) by calculating Abnormal Returns (AR) and Cumulative Abnormal Returns (CAR).

### Market Model Implementation
The implementation follows the methodology of MacKinlay (1997) [financetoolkit/econometrics/event_study_model.py:22-28]():
1.  **Estimation Window**: Fits a market model ($R_t = \alpha + \beta R_{m,t} + \epsilon_t$) using OLS over a clean period prior to the event [financetoolkit/econometrics/event_study_model.py:31-34]().
2.  **Abnormal Return (AR)**: Calculated as $AR_t = R_t - (\hat{\alpha} + \hat{\beta} R_{m,t})$ for each day in the event window [financetoolkit/econometrics/event_study_model.py:45-45]().
3.  **Cumulative Abnormal Return (CAR)**: The sum of AR over the event window [financetoolkit/econometrics/event_study_model.py:46-46]().

### Statistical Significance
The model computes a t-statistic for the CAR using the estimation window's residual variance:
$$\text{Var}(CAR) = L \times \sigma_{\epsilon}^2$$
Where $L$ is the event window length [financetoolkit/econometrics/event_study_model.py:47-50]().

**Event Study Logic Flow**
```mermaid
graph LR
    subgraph "Data Inputs"
        R["Security Returns"]
        M["Market Returns"]
        ED["Event Date"]
    end

    subgraph "event_study_model.py"
        GET_ES["get_event_study"]
        subgraph "Internal Steps"
            WIN["Define Windows (Estimation vs Event)"]
            FIT["Fit Market Model (OLS)"]
            CALC_AR["Calculate Abnormal Returns"]
            CALC_CAR["Calculate Cumulative AR"]
        end
    end

    R & M & ED --> GET_ES
    GET_ES --> WIN
    WIN --> FIT
    FIT --> CALC_AR
    CALC_AR --> CALC_CAR
```
Sources: [financetoolkit/econometrics/event_study_model.py:12-52](), [financetoolkit/econometrics/event_study_model.py:103-152]()

---

## Structural Break Testing

### Chow Test
The `get_chow_test` function (located in `diagnostics_model.py`) determines if a single regression is superior to two separate regressions split at a specific breakpoint [financetoolkit/econometrics/diagnostics_model.py](). It tests the null hypothesis that the coefficients are constant across the entire period.

1.  **Pooled RSS**: Residual Sum of Squares for the entire period.
2.  **Sub-period RSS**: Residual Sum of Squares for periods before and after the break.
3.  **F-Statistic**: Calculated based on the difference between pooled and sub-period RSS.

---

## Integration with Econometrics Controller

The `Econometrics` controller class acts as the primary interface for these models, handling data alignment and period-based calculations.

| Function | Controller Method | Description |
| :--- | :--- | :--- |
| `get_event_study` | `get_event_study` | Calculates AR, CAR, and significance for a specific date. |
| `get_difference_in_differences` | `get_difference_in_differences` | Estimates causal impact using treatment/control groups. |
| `get_chow_test` | `get_chow_test` | Tests for structural breaks in regression parameters. |
| `get_synthetic_control` | `get_synthetic_control` | Constructs synthetic benchmarks for causal analysis. |

**Controller to Model Mapping**
```mermaid
classDiagram
    class Econometrics {
        +_historical_data: DataFrame
        +get_event_study(event_date, ...)
        +get_difference_in_differences(treated_ticker, ...)
        +get_chow_test(break_date, ...)
    }
    class event_study_model {
        +get_event_study(returns, market_returns, ...)
    }
    class causal_inference_model {
        +get_difference_in_differences(y, treated, post, ...)
        +get_synthetic_control(y_treated, y_donors, ...)
    }
    class diagnostics_model {
        +get_chow_test(y, x, break_point)
    }

    Econometrics ..> event_study_model : calls
    Econometrics ..> causal_inference_model : calls
    Econometrics ..> diagnostics_model : calls
```
Sources: [financetoolkit/econometrics/econometrics_controller.py:11-25](), [financetoolkit/econometrics/econometrics_controller.py:43-87](), [financetoolkit/econometrics/event_study_model.py:12-20](), [financetoolkit/econometrics/causal_inference_model.py:189-200]()

---

# Page: Discovery Module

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

# Page: Instrument Search and Screening

# Instrument Search and Screening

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



The Instrument Search and Screening functionality in the FinanceToolkit provides tools to search for financial instruments and screen stocks based on various criteria. This module is implemented in the `Discovery` class, which offers methods to find ticker symbols, retrieve lists of various financial instrument types, and filter stocks according to specific parameters.

## Overview

The `Discovery` module serves as a bridge between users and financial instrument data available through external APIs (primarily Financial Modeling Prep). It allows users to:

1. Search for financial instruments by name, symbol, CIK, CUSIP, or ISIN.
2. Screen stocks based on criteria like market capitalization, price, beta, and dividend yield.
3. Retrieve lists of different instrument types (stocks, ETFs, cryptocurrencies, forex, commodities).
4. Access market data such as biggest gainers, losers, and sector performance.

The module is particularly useful as a precursor to using the main `Toolkit` functionality, which requires knowing the specific ticker symbols for analysis.

### Module Architecture

```mermaid
graph TD
    User["User"] --> Discovery["Discovery Class (discovery_controller.py)"]
    Discovery --> DiscoveryModel["discovery_model.py"]
    Discovery --> CacheController["cache_controller.py"]
    DiscoveryModel --> FMPModel["fmp_model.py"]
    FMPModel --> API["Financial Modeling Prep API"]
    
    subgraph "Discovery Controller Components"
        SearchInstruments["search_instruments()"]
        StockScreener["get_stock_screener()"]
        InstrumentLists["Instrument Lists Methods (get_stock_list, etc.)"]
        MarketData["Market Data Methods (get_sectors_performance, etc.)"]
        QuoteData["Quote Data Methods (get_stock_quotes, etc.)"]
    end
    
    Discovery --> SearchInstruments
    Discovery --> StockScreener
    Discovery --> InstrumentLists
    Discovery --> MarketData
    Discovery --> QuoteData
```

Sources: [financetoolkit/discovery/discovery_controller.py:27-33](), [financetoolkit/discovery/discovery_model.py:81-97]()

## Initialization

To use the Discovery module, you must initialize it with an API key from Financial Modeling Prep. The controller also supports optional caching to improve performance for repeated discovery queries.

```python
from financetoolkit import Discovery

# Initialize with API key
discovery = Discovery(api_key="YOUR_FMP_API_KEY", use_cached_data=True)
```

The initialization process determines the subscription plan level via `fmp_model.determine_subscription_plan`, which affects rate limiting and data access.

Sources: [financetoolkit/discovery/discovery_controller.py:35-100](), [financetoolkit/discovery/discovery_model.py:31-78]()

## Searching for Instruments

The `search_instruments()` method allows users to find financial instruments using different identifiers. It defaults to searching by name but can be configured to search by `symbol`, `cik`, `cusip`, or `isin`.

```mermaid
sequenceDiagram
    participant User
    participant Discovery as "Discovery Controller"
    participant Model as "Discovery Model"
    participant Cache as "Cache Controller"
    participant API as "Financial Modeling Prep API"
    
    User->>Discovery: search_instruments(query="META", search_method="name")
    Discovery->>Model: get_instruments(api_key, query, search_method)
    Model->>Cache: get_active_cache()
    alt Cache Hit
        Cache-->>Model: Return cached DataFrame
    else Cache Miss
        Model->>API: API request to /stable/search-{search_method}
        API-->>Model: Response with matching instruments
        Model->>Cache: Store result
    end
    Model-->>Discovery: Processed DataFrame
    Discovery-->>User: DataFrame with Symbol index
```

Sources: [financetoolkit/discovery/discovery_controller.py:102-160](), [financetoolkit/discovery/discovery_model.py:81-126]()

### Example Usage

```python
discovery.search_instruments(query='META', search_method='symbol')
```

Returns a DataFrame with symbols matching the query, standardized with columns like `Name`, `Currency`, `Exchange`, and `Exchange Code`.

Sources: [financetoolkit/discovery/discovery_controller.py:126-138](), [financetoolkit/discovery/discovery_model.py:109-122]()

## Stock Screening

The `get_stock_screener()` method provides powerful filtering capabilities for stocks based on various financial criteria. It constructs a complex query string for the FMP `/company-screener` endpoint.

```mermaid
flowchart TD
    Start["User Initiates Screening"] --> Params["Specify Screening Parameters (market_cap, beta, etc.)"]
    Params --> Controller["Discovery.get_stock_screener()"]
    Controller --> Model["discovery_model.get_stock_screener()"]
    Model --> FilterNulls["Filter out None values from query_parameters"]
    FilterNulls --> BuildURL["Build URL with FMP stable/company-screener"]
    BuildURL --> Fetch["get_cached_financial_data()"]
    Fetch --> ReturnData["Return Filtered Stock DataFrame"]
```

Sources: [financetoolkit/discovery/discovery_controller.py:162-225](), [financetoolkit/discovery/discovery_model.py:129-201]()

### Screening Parameters

The stock screener supports filtering by:

- **Market Cap**: `market_cap_higher`, `market_cap_lower`
- **Price**: `price_higher`, `price_lower`
- **Beta**: `beta_higher`, `beta_lower`
- **Volume**: `volume_higher`, `volume_lower`
- **Dividend**: `dividend_higher`, `dividend_lower`
- **Categorical**: `sector`, `industry`, `country`, `exchange`
- **Asset Type**: `is_etf` (boolean)

Sources: [financetoolkit/discovery/discovery_model.py:130-148]()

## Instrument Lists

The Discovery module provides methods to retrieve comprehensive lists of various financial instrument types. These methods typically return all available symbols for the given category.

| Method | Description | Model Function |
| :--- | :--- | :--- |
| `get_stock_list()` | Comprehensive list of all stocks | `get_stock_list` |
| `get_etf_list()` | List of all available ETFs | `get_etf_list` |
| `get_crypto_list()` | List of all cryptocurrencies | `get_crypto_list` |
| `get_forex_list()` | List of all forex currency pairs | `get_forex_list` |
| `get_commodity_list()` | List of all available commodities | `get_commodity_list` |
| `get_index_list()` | List of all market indices | `get_index_list` |

Sources: [financetoolkit/discovery/discovery_controller.py:227-896](), [financetoolkit/discovery/discovery_model.py:135-730]()

## Market Performance and News

Beyond static lists, the module retrieves dynamic market data:

- **Sector Performance**: `get_sectors_performance()` retrieves daily, 1-week, 1-month, and year-to-date performance across FMP-defined sectors like Technology and Healthcare.
- **Gainers/Losers**: `get_biggest_gainers()` and `get_biggest_losers()` identify stocks with extreme daily price movements.
- **Active Stocks**: `get_most_active_stocks()` returns tickers with the highest trading volume.
- **Delisted Stocks**: `get_delisted_stocks()` tracks companies no longer trading on major exchanges.

Sources: [financetoolkit/discovery/discovery_controller.py:356-557](), [financetoolkit/discovery/discovery_model.py:240-448]()

## Quote Data

The Discovery module provides methods to retrieve real-time quotes. Unlike historical data in the `Toolkit` class, these methods provide a snapshot of current market conditions.

- **Full Real-Time Quotes**: `get_stock_quotes()` returns detailed price data including bid/ask and volume.
- **Asset-Specific Quotes**: `get_crypto_quotes()`, `get_forex_quotes()`, `get_commodity_quotes()`, and `get_index_quotes()` target specific asset classes.
- **Shares Float**: `get_stock_shares_float()` provides data on the number of shares available for public trading.

Sources: [financetoolkit/discovery/discovery_controller.py:270-355](), [financetoolkit/discovery/discovery_controller.py:599-940](), [financetoolkit/discovery/discovery_model.py:170-238]()

## Caching Logic

The Discovery module utilizes a specific caching pattern via `get_cached_financial_data`. Because discovery endpoints return broad listings rather than specific company data, the cache key is derived from the **redacted URL** (API key removed). This ensures that large lists (like the 60,000+ stock list) are not repeatedly downloaded within the cache's expiration window.

Sources: [financetoolkit/discovery/discovery_model.py:31-78]()

---

# Page: Market Performance and Lists

# Market Performance and Lists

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



This document covers the market performance tracking and list retrieval functions within the Discovery module. These functions provide real-time and historical market data for sector performance, market movers (biggest gainers/losers/most active), delisted companies, and shares float information.

For information about instrument search and stock screening functionality, see [Instrument Search and Screening](11.1). For general Discovery module architecture and standalone operation, see [Discovery Module](11).

**Scope:** This page documents specific functions that retrieve market-wide performance data and company lists: sector performance tracking, biggest gainers/losers identification, most active stocks, delisted companies, and shares float data retrieval.

---

## Overview

The market performance functions in the Discovery module provide snapshot and historical views of market activity. Unlike the search and screening functions covered in section 11.1, these functions return dynamic market data that reflects current or recent market conditions. All functions are accessed through the `Discovery` class and make API calls to Financial Modeling Prep (FMP) endpoints.

These functions serve two primary use cases:
1. **Market monitoring** - Track sector performance, identify market movers, and monitor trading activity.
2. **Data enrichment** - Obtain shares float data and delisted company information for portfolio analysis.

Sources: [financetoolkit/discovery/discovery_controller.py:27-33]()

---

## Function Architecture

The Discovery module follows the controller-model pattern. Each public method in the controller delegates to a corresponding model function that handles API communication, caching, and data transformation.

### Code Entity Mapping

The following diagram bridges the natural language requests to the specific code entities responsible for the data flow.

**Title: Discovery Market Data Flow**
```mermaid
graph TB
    subgraph "Controller Layer [discovery_controller.py]"
        DC["Discovery Class"]
        GSP["get_sectors_performance()"]
        GBG["get_biggest_gainers()"]
        GBL["get_biggest_losers()"]
        GMAS["get_most_active_stocks()"]
        GSSF["get_stock_shares_float()"]
        GDC["get_delisted_companies()"]
    end
    
    subgraph "Model Layer [discovery_model.py]"
        M_GSP["get_sectors_performance()"]
        M_GBG["get_biggest_gainers()"]
        M_GBL["get_biggest_losers()"]
        M_GMAS["get_most_active_stocks()"]
        M_GSSF["get_stock_shares_float()"]
        M_GDC["get_delisted_companies()"]
        GCFD["get_cached_financial_data()"]
    end
    
    subgraph "Utility & Data Layer"
        FMP["fmp_model.get_financial_data()"]
        CACHE["cache_controller.get_active_cache()"]
    end
    
    DC --> GSP & GBG & GBL & GMAS & GSSF & GDC
    
    GSP --> M_GSP
    GBG --> M_GBG
    GBL --> M_GBL
    GMAS --> M_GMAS
    GSSF --> M_GSSF
    GDC --> M_GDC
    
    M_GSP & M_GBG & M_GBL & M_GMAS & M_GSSF & M_GDC --> GCFD
    GCFD --> CACHE
    GCFD --> FMP
```

Sources: [financetoolkit/discovery/discovery_controller.py:341-747](), [financetoolkit/discovery/discovery_model.py:246-584]()

---

## Sector Performance Tracking

The `get_sectors_performance()` function retrieves historical percentage changes for all market sectors, providing a time series view of sector-level performance.

### Controller Method
**Function Signature:** `def get_sectors_performance(self) -> pd.DataFrame` [financetoolkit/discovery/discovery_controller.py:341]()

### Model Implementation
The model function retrieves data from the FMP historical sectors performance endpoint. It performs extensive column renaming to map FMP's camelCase keys (e.g., `utilitiesChangesPercentage`) to readable sector names (e.g., `Utilities`) [financetoolkit/discovery/discovery_model.py:265-283]().

**Data Transformations:**
1. **Index conversion**: Sets `Date` as the index and converts it to a `PeriodIndex` with daily frequency [financetoolkit/discovery/discovery_model.py:287-288]().
2. **Data cleaning**: Drops columns that contain only `NaN` values [financetoolkit/discovery/discovery_model.py:291]().

Sources: [financetoolkit/discovery/discovery_model.py:246-293]()

---

## Market Movers

Three functions identify stocks with significant price movements and trading activity. They all follow the same pattern: fetching from a specific endpoint, renaming columns, and sorting by symbol.

**Title: Market Mover Data Mapping**
```mermaid
graph LR
    subgraph "Discovery Controller Methods"
        method1["get_biggest_gainers()"]
        method2["get_biggest_losers()"]
        method3["get_most_active_stocks()"]
    end
    
    subgraph "FMP API Endpoints"
        url1["/stable/biggest-gainers"]
        url2["/stable/biggest-losers"]
        url3["/stable/most-actives"]
    end
    
    method1 --> url1
    method2 --> url2
    method3 --> url3
```

### Market Mover Functions
- **Biggest Gainers**: Returns stocks with the largest positive price movements for the current day [financetoolkit/discovery/discovery_controller.py:377-416]().
- **Biggest Losers**: Returns stocks with the largest negative price movements [financetoolkit/discovery/discovery_controller.py:418-458]().
- **Most Active**: Returns stocks with the highest trading volume [financetoolkit/discovery/discovery_controller.py:460-500]().

**Common Transformation Pattern:**
All three functions map the raw JSON keys to standardized DataFrame columns: `Symbol`, `Name`, `Change`, `Price`, `Change %`, and `Exchange` [financetoolkit/discovery/discovery_model.py:311-318]().

Sources: [financetoolkit/discovery/discovery_model.py:296-388]()

---

## Shares Float and Delisted Companies

These functions provide structural data about company listings rather than daily price performance.

### Shares Float Data
`get_stock_shares_float()` retrieves shares float information for all available stocks [financetoolkit/discovery/discovery_controller.py:297]().
- **Endpoint**: Uses the `/api/v4/shares_float/all` endpoint [financetoolkit/discovery/discovery_model.py:225]().
- **Data Points**: Includes `Free Float`, `Float Shares`, and `Outstanding Shares` [financetoolkit/discovery/discovery_model.py:231-235]().

### Delisted Companies
`get_delisted_companies()` retrieves a list of companies that are no longer traded on major exchanges [financetoolkit/discovery/discovery_controller.py:708]().
- **Parameters**: Supports `page` for pagination [financetoolkit/discovery/discovery_controller.py:721]().
- **Data Points**: Includes `Symbol`, `Name`, `Exchange`, and `Delisted Date` [financetoolkit/discovery/discovery_model.py:575-580]().

Sources: [financetoolkit/discovery/discovery_model.py:212-243](), [financetoolkit/discovery/discovery_model.py:557-584]()

---

## Market News and Press Releases

The module provides two functions for retrieving text-based market information:

1.  **Market News**: `get_market_news()` retrieves general financial news. It allows filtering by ticker symbols and limits the number of results [financetoolkit/discovery/discovery_controller.py:586-626]().
2.  **Press Releases**: `get_press_releases()` retrieves official company announcements, similarly filterable by ticker [financetoolkit/discovery/discovery_controller.py:667-706]().

**Implementation Detail**: Both functions utilize the `get_cached_financial_data` wrapper, ensuring that news feeds are cached based on the specific URL (including query parameters like symbols) to avoid redundant API hits [financetoolkit/discovery/discovery_model.py:465-470]().

Sources: [financetoolkit/discovery/discovery_model.py:456-490](), [financetoolkit/discovery/discovery_model.py:524-555]()

---

## Data Flow and Caching

The Discovery module uses a specific caching strategy for its endpoints. Since discovery data (like "Biggest Gainers") is a snapshot of the whole market rather than a time series for a single ticker, the cache key is the redacted URL itself.

1.  **Redaction**: The `redact_credentials` function removes the API key from the URL before using it as a cache key [financetoolkit/discovery/discovery_model.py:53]().
2.  **Storage**: The data is stored under the `discovery` dataset category in the active cache [financetoolkit/discovery/discovery_model.py:58]().
3.  **Retrieval**: If a cached response exists and is fresh, it is returned immediately, bypassing the FMP API [financetoolkit/discovery/discovery_model.py:62-63]().

Sources: [financetoolkit/discovery/discovery_model.py:31-78]()

---

# Page: Portfolio Management Module

# Portfolio Management Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/__init__.py](financetoolkit/__init__.py)
- [financetoolkit/discovery/discovery_controller.py](financetoolkit/discovery/discovery_controller.py)
- [financetoolkit/discovery/discovery_model.py](financetoolkit/discovery/discovery_model.py)
- [financetoolkit/fixedincome/__init__.py](financetoolkit/fixedincome/__init__.py)
- [financetoolkit/fixedincome/fred_model.py](financetoolkit/fixedincome/fred_model.py)
- [financetoolkit/portfolio/__init__.py](financetoolkit/portfolio/__init__.py)
- [financetoolkit/portfolio/config.yaml](financetoolkit/portfolio/config.yaml)
- [financetoolkit/portfolio/helpers.py](financetoolkit/portfolio/helpers.py)
- [financetoolkit/portfolio/overview_model.py](financetoolkit/portfolio/overview_model.py)
- [financetoolkit/portfolio/portfolio_controller.py](financetoolkit/portfolio/portfolio_controller.py)
- [financetoolkit/portfolio/portfolio_model.py](financetoolkit/portfolio/portfolio_model.py)

</details>



The Portfolio Management Module provides transaction-based portfolio analysis capabilities. It reads transaction history from Excel or CSV files, tracks positions over time, calculates profit and loss using multiple accounting methods, and integrates with the core Toolkit to apply all 150+ financial metrics to portfolio holdings.

This module operates as a standalone component that creates internal Toolkit instances for each asset. For information about the core Toolkit controller architecture, see [Toolkit Controller](#2.1). For details on the financial ratios and models applied to portfolio assets, see [Financial Ratios Module](#3) and [Financial Models Module](#4).

---

## Overview and Architecture

The Portfolio module follows a controller-model pattern with the `Portfolio` class as the central orchestrator. Unlike the main Toolkit which focuses on individual company analysis, the Portfolio module manages multi-asset positions with transaction-level granularity.

Title: Portfolio Module Architecture
```mermaid
graph TB
    User["User"]
    
    subgraph "Portfolio Controller"
        PC["Portfolio Class<br/>(portfolio_controller.py)"]
        Config["Configuration<br/>(config.yaml)"]
        Template["Transaction Template<br/>(Excel/CSV)"]
    end
    
    subgraph "Data Processing"
        ReadData["read_portfolio_dataset()"]
        HistData["collect_historical_data()"]
        BenchData["collect_benchmark_historical_data()"]
    end
    
    subgraph "Analysis Models"
        TransOver["create_transactions_overview()"]
        PortOver["create_portfolio_overview()"]
        TransPerf["create_transactions_performance()"]
        PosOver["create_positions_overview()"]
        PortPerf["create_portfolio_performance()"]
        PnL["create_profit_and_loss_overview()"]
    end
    
    subgraph "Integration Layer"
        ToolkitProp["portfolio.toolkit Property"]
        InternalTK["Internal Toolkit Instances<br/>(one per asset)"]
    end
    
    User --> PC
    PC --> Config
    PC --> Template
    
    PC --> ReadData
    PC --> HistData
    PC --> BenchData
    
    ReadData --> TransOver
    ReadData --> TransPerf
    HistData --> PortOver
    HistData --> PosOver
    HistData --> PortPerf
    BenchData --> PortOver
    
    TransOver --> PnL
    
    PC --> ToolkitProp
    ToolkitProp --> InternalTK
    InternalTK --> |"Access 150+ Metrics"| Ratios["Ratios Module"]
    InternalTK --> Models["Models Module"]
    InternalTK --> Perf["Performance Module"]
    InternalTK --> Risk["Risk Module"]
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:21-36](), [financetoolkit/portfolio/overview_model.py:42-103]()

---

## Portfolio Class Structure

The `Portfolio` class maintains extensive internal state to track transactions, positions, historical data, and calculated metrics across multiple time periods.

### Key Attributes

| Attribute Category | Internal Variables | Purpose |
|-------------------|-------------------|---------|
| Configuration | `_configuration_file`, `_cfg`, `_rounding` | YAML configuration and display settings |
| Dataset Management | `_portfolio_dataset`, `_raw_portfolio_dataset` | Transaction data storage |
| Historical Data | `_daily_historical_data`, `_weekly_historical_data`, `_monthly_historical_data` | Multi-period price data |
| Benchmark Data | `_daily_benchmark_data`, `_benchmark_prices`, `_latest_benchmark_price` | Benchmark tracking |
| Toolkit Integration | `_toolkit_instance`, `_benchmark_toolkit` | Internal Toolkit instances |

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:129-176]()

### Initialization Workflow

Title: Portfolio Initialization Flow
```mermaid
graph TD
    Init["Portfolio.__init__()"]
    
    CheckDataset{"portfolio_dataset<br/>provided?"}
    
    LoadExample["example=True<br/>Copy templates to<br/>current directory"]
    
    LoadConfig["Load config.yaml<br/>Default or custom"]
    
    ValidateYAML{"config.yaml<br/>valid?"}
    
    ReadDataset["read_portfolio_dataset()"]
    
    DetectColumns["Flexible column detection<br/>date_columns, ticker_columns<br/>price_columns, etc."]
    
    ParseDates["Parse dates with<br/>multiple format options"]
    
    ConvertISIN["ISIN to ticker conversion<br/>if needed"]
    
    SetAttributes["Set internal attributes:<br/>_tickers, _start_date"]
    
    Ready["Portfolio Ready<br/>Lazy loading for<br/>historical data"]
    
    Init --> CheckDataset
    CheckDataset -->|No| LoadExample
    CheckDataset -->|Yes| LoadConfig
    LoadExample --> LoadConfig
    
    LoadConfig --> ValidateYAML
    ValidateYAML -->|No| Error["Raise ValueError<br/>'File type not supported'"]
    ValidateYAML -->|Yes| ReadDataset
    
    ReadDataset --> DetectColumns
    DetectColumns --> ParseDates
    ParseDates --> ConvertISIN
    ConvertISIN --> SetAttributes
    SetAttributes --> Ready
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:38-96](), [financetoolkit/portfolio/portfolio_model.py:19-159]()

---

## Transaction Data Format and Template

The Portfolio module accepts transaction data in a standardized 6-column format, though column names are flexible due to the configuration-based detection system. For details, see [Portfolio Data Format](#12.1).

### Standard Template Structure

| Column | Required | Description | Example Values |
|--------|----------|-------------|----------------|
| Date | Yes | Transaction date | 2024-05-14 |
| Identifier | Yes | Asset ticker or ISIN | AAPL, US0378331005 |
| Currency | Yes | Transaction currency | USD, EUR, JPY |
| Volume | Yes | Number of shares (positive=buy, negative=sell) | 10, -5 |
| Price | Yes | Price per share | 150.25 |
| Costs | No | Transaction costs | -5.00, 0 |

**Sources:** [financetoolkit/portfolio/config.yaml:13-59](), [financetoolkit/portfolio/portfolio_model.py:39-51]()

---

## Portfolio Analysis Views

The Portfolio module provides four distinct views of portfolio data. For details, see [Portfolio Performance Analysis](#12.2).

### Transactions Overview
Calculates performance metrics for each individual transaction:
- **Invested Amount:** Initial investment including costs [financetoolkit/portfolio/overview_model.py:80-82]().
- **Current Value:** Current market value based on latest prices [financetoolkit/portfolio/overview_model.py:84-88]().
- **% Return:** Percentage return on the specific transaction [financetoolkit/portfolio/overview_model.py:92]().

### Portfolio Overview
Aggregated position-level metrics grouped by ticker, including:
- **Weighted Volatility:** Calculated using the covariance matrix to capture diversification benefits [financetoolkit/portfolio/overview_model.py:106-163]().
- **Weighted Beta:** Systematic risk relative to the benchmark [financetoolkit/portfolio/overview_model.py:217-234]().
- **Portfolio Weight:** Allocation based on current value [financetoolkit/portfolio/overview_model.py:236-241]().

**Sources:** [financetoolkit/portfolio/overview_model.py:42-266]()

---

## Profit and Loss Calculation

The module implements three inventory valuation methods for realized PnL tracking. For details, see [Profit and Loss Calculation](#12.3).

- **FIFO (First-In, First-Out):** Sells the oldest shares first.
- **LIFO (Last-In, First-Out):** Sells the newest shares first.
- **Average Cost:** Uses a running average purchase price.

Title: PnL Calculation Logic
```mermaid
graph TD
    Input["Transaction Data<br/>with Volume and Price"]
    
    Method{"PnL Method"}
    
    FIFO["FIFO<br/>(First-In, First-Out)"]
    LIFO["LIFO<br/>(Last-In, First-Out)"]
    AVG["AVERAGE<br/>(Average Cost)"]
    
    FIFOLogic["Maintain inventory queue<br/>Sell oldest lots first"]
    LIFOLogic["Maintain inventory stack<br/>Sell newest lots first"]
    AVGLogic["Track average cost<br/>Update on each buy"]
    
    CalcPnL["Calculate realized PnL<br/>on each sell transaction"]
    
    Output["DataFrame with:<br/>PnL, Cumulative PnL"]
    
    Input --> Method
    Method --> FIFO
    Method --> LIFO
    Method --> AVG
    
    FIFO --> FIFOLogic
    LIFO --> LIFOLogic
    AVG --> AVGLogic
    
    FIFOLogic --> CalcPnL
    LIFOLogic --> CalcPnL
    AVGLogic --> CalcPnL
    CalcPnL --> Output
```

**Sources:** [financetoolkit/portfolio/overview_model.py:533-642]()

---

## Integration with Core Toolkit

The `portfolio.toolkit` property creates a unified `Toolkit` instance that enables applying all 150+ financial metrics to portfolio holdings.

Title: Toolkit Property Integration
```mermaid
graph TB
    AccessProp["Access portfolio.toolkit"]
    
    CollectData["Call:<br/>collect_historical_data()<br/>collect_benchmark_historical_data()"]
    
    PrepareSymbols["symbols = list(tickers) + ['Portfolio']"]
    
    CalcWeights["Calculate portfolio_weights<br/>for each period"]
    
    CreateTK["Create Toolkit instance:<br/>tickers=symbols<br/>portfolio_weights=weights"]
    
    AccessProp --> CollectData
    CollectData --> PrepareSymbols
    PrepareSymbols --> CalcWeights
    CalcWeights --> CreateTK
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:219-332]()

---

# Page: Portfolio Data Format

# Portfolio Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/__init__.py](financetoolkit/__init__.py)
- [financetoolkit/discovery/discovery_controller.py](financetoolkit/discovery/discovery_controller.py)
- [financetoolkit/discovery/discovery_model.py](financetoolkit/discovery/discovery_model.py)
- [financetoolkit/fixedincome/__init__.py](financetoolkit/fixedincome/__init__.py)
- [financetoolkit/fixedincome/fred_model.py](financetoolkit/fixedincome/fred_model.py)
- [financetoolkit/portfolio/example_datasets/example_portfolio.csv](financetoolkit/portfolio/example_datasets/example_portfolio.csv)
- [financetoolkit/portfolio/example_datasets/example_portfolio.xlsx](financetoolkit/portfolio/example_datasets/example_portfolio.xlsx)
- [financetoolkit/portfolio/overview_model.py](financetoolkit/portfolio/overview_model.py)
- [financetoolkit/portfolio/portfolio_controller.py](financetoolkit/portfolio/portfolio_controller.py)
- [financetoolkit/portfolio/portfolio_model.py](financetoolkit/portfolio/portfolio_model.py)

</details>



## Purpose and Scope

This document describes the transaction-based data format required for the Portfolio module. The `Portfolio` class [financetoolkit/portfolio/portfolio_controller.py:21-47]() expects transaction data in a standardized 6-column format that captures asset purchases and sales over time. This format enables the system to reconstruct portfolio positions, calculate performance metrics, and generate Profit & Loss statements.

For information about portfolio performance calculations and analytics, see **12.2 Portfolio Performance Analysis**. For details about PnL calculation methods (FIFO, LIFO, Average), see **12.3 Profit and Loss Calculation**.

---

## Template Structure

### Required Columns

The Portfolio module requires transaction data with six essential columns. The system uses flexible column detection to identify these fields, but the template provides standardized names:

| Column Name | Data Type | Description | Example Values |
|------------|-----------|-------------|----------------|
| **Date** | datetime | Transaction date | `2000-01-07`, `2001-03-20` |
| **Identifier** | string | Ticker symbol or ISIN | `ASML`, `AAPL`, `US0378331005` |
| **Currency** | string | Transaction currency (ISO 4217) | `USD`, `EUR`, `JPY` |
| **Volume** | numeric | Number of shares (positive = buy, negative = sell) | `9.00`, `-1.00`, `15.0` |
| **Price** | float | Price per share at transaction | `30.82`, `14.04`, `0.83` |
| **Costs** | float | Transaction costs/fees | `0.00`, `-3.00`, `-1.00` |

### System Data Flow Diagram

The following diagram maps the flow from the raw transaction files to the internal `Portfolio` controller representation.

```mermaid
graph TD
    subgraph "Natural Language Space (Input Files)"
        CSV["example_portfolio.csv"]
        XLSX["example_portfolio.xlsx"]
        DF["pd.DataFrame"]
    end

    subgraph "Code Entity Space (financetoolkit.portfolio)"
        PC["Portfolio Class<br/>(portfolio_controller.py)"]
        RM["read_portfolio_dataset<br/>(portfolio_model.py)"]
        FM["format_portfolio_dataset<br/>(portfolio_model.py)"]
        CFG["config.yaml"]
    end

    CSV --> RM
    XLSX --> RM
    DF --> PC
    RM --> FM
    CFG --> FM
    FM -->|"_portfolio_dataset"| PC
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:21-47](), [financetoolkit/portfolio/portfolio_model.py:19-31](), [financetoolkit/portfolio/example_datasets/example_portfolio.csv:1-10]()

### Sign Conventions

The `Volume` column uses signed values to distinguish transaction types:
- **Positive values**: Purchase transactions (adding to position).
- **Negative values**: Sale transactions (reducing position).

The `Costs` column is typically negative (representing an outflow). The system uses `abs()` when calculating the "Invested Amount" in the `create_transactions_overview` function to ensure costs are added to the total cost basis rather than netted off.

**Sources:** [financetoolkit/portfolio/overview_model.py:78-82](), [financetoolkit/portfolio/example_datasets/example_portfolio.csv:12]()

---

## Column Detection and Mapping

### Flexible Column Names

The system implements flexible column detection through the `config.yaml` configuration file. The `Portfolio` class reads this file during initialization [financetoolkit/portfolio/portfolio_controller.py:129-138](). The `format_portfolio_dataset` function in `portfolio_model.py` then uses these lists to find matching headers in the user's data.

| Logical Column | Config Keys (Lists) |
| :--- | :--- |
| **Date** | `date_columns` |
| **Identifier** | `ticker_columns` |
| **Price** | `price_columns` |
| **Volume** | `volume_columns` |
| **Currency** | `currency_columns` |
| **Costs** | `costs_columns` |

**Sources:** [financetoolkit/portfolio/portfolio_model.py:93-113](), [financetoolkit/portfolio/portfolio_controller.py:136-138]()

### Custom Column Mapping

Users can override the default detection by passing a `column_mapping` dictionary during `Portfolio` initialization. This dictionary maps the standardized internal names to the specific headers in the user's file.

**Sources:** [financetoolkit/portfolio/portfolio_model.py:28](), [financetoolkit/portfolio/portfolio_controller.py:38-47]()

---

## Duplicate Handling

The `read_portfolio_dataset` function provides logic to handle duplicate transactions [financetoolkit/portfolio/portfolio_model.py:115-153]().

1.  **Intra-file Duplicates**: If `adjust_duplicates=True`, the system identifies rows where the same asset was traded multiple times on the same day. It merges these entries by summing the `Volume` and `Costs` while keeping the `Price` consistent.
2.  **Inter-file Duplicates**: When combining multiple files, the system uses `drop_duplicates()` to remove identical rows that may result from overlapping reporting periods across different brokerage exports.

**Sources:** [financetoolkit/portfolio/portfolio_model.py:115-131](), [financetoolkit/portfolio/portfolio_model.py:148-153]()

---

## Identifier Conversion (ISIN to Ticker)

The `Portfolio` module supports both ticker symbols and ISIN codes. During the formatting phase, the system identifies identifiers that follow the ISIN format (12-character alphanumeric strings starting with two letters).

While the transaction log may use ISINs, the `FinanceToolkit` core relies on ticker symbols for data acquisition from providers like Yahoo Finance or Financial Modeling Prep. Users can utilize the `Discovery` module to perform manual lookups if automated conversion is not configured.

**Sources:** [financetoolkit/discovery/discovery_controller.py:102-139](), [financetoolkit/discovery/discovery_model.py:81-126]()

---

## Loading Methods

### File and Directory Support

The `Portfolio` controller can ingest data from several sources:
- **Single File**: A path to an `.xlsx`, `.xls`, or `.csv` file.
- **Directory**: A path to a folder containing multiple spreadsheet files. The system recursively searches the directory for supported formats.
- **List of Paths**: A list containing multiple files or directories.

```mermaid
graph LR
    subgraph "Input Logic (portfolio_model.py)"
        IL["excel_location (list)"] --> LOOP["Loop through paths"]
        LOOP -->|File| SFILE["spreadsheet_files"]
        LOOP -->|Directory| AFILE["additional_files"]
        SFILE --> READ["helpers.read_excel"]
        AFILE --> READ
    end
```

**Sources:** [financetoolkit/portfolio/portfolio_model.py:73-86](), [financetoolkit/portfolio/portfolio_model.py:89-91]()

### Template Generation

If no dataset is provided during initialization, the system defaults to `example=True`. It automatically copies two template files (`portfolio_template.xlsx` and `portfolio_template.csv`) into the user's current working directory to serve as a starting point.

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:109-125]()

---

## Data Validation and Normalization

### Missing Data and Types

During the `format_portfolio_dataset` process, the system performs the following:
1.  **Case Normalization**: All column headers are converted to lowercase to ensure case-insensitive matching [financetoolkit/portfolio/portfolio_model.py:91]().
2.  **Date Parsing**: The system attempts to parse dates using `date_format_options` defined in the configuration [financetoolkit/portfolio/portfolio_model.py:43]().
3.  **Missing Costs**: If the `Costs` column is missing or contains NaNs, it is filled with `0.0` [financetoolkit/portfolio/overview_model.py:101]().

**Sources:** [financetoolkit/portfolio/portfolio_model.py:91-113](), [financetoolkit/portfolio/overview_model.py:101]()

---

# Page: Portfolio Performance Analysis

# Portfolio Performance Analysis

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
- [tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance.csv](tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance.csv)
- [tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_1.csv](tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_1.csv)
- [tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_2.csv](tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_2.csv)
- [tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_3.csv](tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_3.csv)
- [tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_4.csv](tests/portfolio/csv/test_portfolio_controller/test_get_transactions_performance_4.csv)
- [tests/portfolio/test_overview_model.py](tests/portfolio/test_overview_model.py)

</details>



This document details the portfolio performance analysis capabilities within the `FinanceToolkit`. It explains how the system tracks, calculates, and evaluates portfolio performance across various time periods and metrics using a multi-layered analysis approach.

## Overview

The `Portfolio` module calculates comprehensive performance metrics for investment portfolios. It is designed to provide four distinct views of portfolio health:
1.  **Transactions Overview**: Performance of individual buy/sell events.
2.  **Portfolio Overview**: Snapshot of current holdings, weights, and risk metrics (Beta, Volatility).
3.  **Performance Overview**: Temporal tracking of returns and alpha across different frequencies (daily to yearly).
4.  **Positions Overview**: Historical evolution of position sizes and cumulative returns.

Sources: [financetoolkit/portfolio/portfolio_controller.py:21-36](), [financetoolkit/portfolio/portfolio_controller.py:694-756]()

## Architecture and Data Flow

The portfolio performance analysis process integrates transaction data with market data to transform raw cash flows into actionable performance metrics.

```mermaid
flowchart TD
    subgraph "Input Layer"
        A["Portfolio Dataset (Excel/CSV/DF)"]
        B["Benchmark Ticker (e.g., ^GSPC)"]
    end

    subgraph "Controller Layer (Portfolio Class)"
        C["read_portfolio_dataset()"]
        D["collect_historical_data()"]
        E["collect_benchmark_historical_data()"]
    end

    subgraph "Model Layer (overview_model.py)"
        F["create_transactions_overview()"]
        G["create_portfolio_overview()"]
        H["create_portfolio_performance()"]
        I["create_positions_overview()"]
    end

    A --> C
    C --> D
    B --> E
    D & E & C --> F
    D & E & C --> G
    D & E & C --> H
    D & E & C --> I
```

Sources: [financetoolkit/portfolio/portfolio_controller.py:216-323](), [financetoolkit/portfolio/portfolio_controller.py:528-604](), [financetoolkit/portfolio/overview_model.py:1-9]()

## Core Performance Metrics

The system calculates a comprehensive set of performance metrics. A key feature is the integration of risk metrics directly into the portfolio snapshot.

### 1. Weighted Metric Calculations
The `Portfolio` class calculates weighted averages for fundamental metrics (like P/E ratios or margins) when accessed via the `toolkit` property. For performance metrics:
*   **Portfolio Volatility**: Calculated using the full covariance matrix of asset returns ($Var_p = w^T \cdot \Sigma \cdot w$). This captures diversification benefits rather than a naive weighted average of individual volatilities. [financetoolkit/portfolio/overview_model.py:106-138]()
*   **Weighted Beta**: Calculated as the weighted sum of individual asset betas relative to the chosen benchmark. [financetoolkit/portfolio/overview_model.py:236-241]()

### 2. Transaction Performance
This view tracks the specific success of every entry in the ledger.
*   **Invested Amount**: Includes the purchase price multiplied by volume plus transaction costs. [financetoolkit/portfolio/overview_model.py:79-82]()
*   **Current Value**: Based on the latest market returns for that specific ticker. [financetoolkit/portfolio/overview_model.py:84-88]()

Sources: [financetoolkit/portfolio/overview_model.py:73-103](), [financetoolkit/portfolio/overview_model.py:106-163]()

## Portfolio Overview Types

The module provides four primary methods to analyze performance:

| Method | Logic | Key Outputs |
| :--- | :--- | :--- |
| `get_transactions_overview` | Per-transaction analysis | Invested Amount, Current Value, % Return, Alpha |
| `get_portfolio_overview` | Current holdings snapshot | Weights, Volatility, Beta, Total Return, Alpha |
| `get_portfolio_performance` | Time-series returns | Period Returns, Benchmark Returns, Excess Alpha |
| `get_positions_overview` | Historical position tracking | Cumulative Volume, Cumulative Cost, Value Evolution |

Sources: [financetoolkit/portfolio/portfolio_controller.py:694-724](), [financetoolkit/portfolio/portfolio_controller.py:727-756](), [financetoolkit/portfolio/portfolio_controller.py:759-789](), [financetoolkit/portfolio/portfolio_controller.py:792-823]()

## The `portfolio.toolkit` Property

One of the most powerful features of the `Portfolio` module is the `toolkit` property. This dynamically creates a `Toolkit` instance where the "Portfolio" itself is treated as a ticker.

*   **Access to 150+ Metrics**: By calling `portfolio.toolkit`, users can access all modules (Ratios, Risk, Technicals, etc.) for their entire portfolio. [financetoolkit/portfolio/portfolio_controller.py:216-323]()
*   **Weighted Fundamentals**: When calculating ratios like `toolkit.ratios.get_price_to_earnings_ratio()`, the toolkit uses the portfolio weights to provide a consolidated P/E for the entire basket. [financetoolkit/portfolio/portfolio_controller.py:294-299]()
*   **Consolidated Data**: It merges the historical returns of the portfolio (based on weight evolution) into the price dataset, allowing for seamless risk analysis (VaR, Sharpe, etc.) on the total portfolio. [financetoolkit/portfolio/portfolio_controller.py:284-292]()

```mermaid
flowchart LR
    subgraph "Portfolio Controller"
        P["Portfolio Class"]
    end
    
    subgraph "Toolkit Controller"
        T["Toolkit Instance"]
        R["Ratios Module"]
        RK["Risk Module"]
        PM["Performance Module"]
    end
    
    P -- ".toolkit property" --> T
    T --> R & RK & PM
    
    subgraph "Data Integration"
        D["Asset Data"]
        W["Weight Evolution"]
        PortRet["Portfolio Returns"]
    end
    
    D & W --> PortRet
    PortRet --> T
```

Sources: [financetoolkit/portfolio/portfolio_controller.py:216-323](), [financetoolkit/portfolio/portfolio_controller.py:284-292]()

## Covariance-Based Volatility Implementation

The implementation of portfolio volatility specifically avoids the "linear combination" fallacy by using the covariance matrix:

1.  **Alignment**: It reindexes weights to match the available return columns. [financetoolkit/portfolio/overview_model.py:140-141]()
2.  **Covariance**: It calculates the covariance matrix of daily returns for the most recent calendar year. [financetoolkit/portfolio/overview_model.py:143-150]()
3.  **Annualization**: It multiplies the matrix by 252 (trading days). [financetoolkit/portfolio/overview_model.py:150]()
4.  **Matrix Multiplication**: It performs $w^T \Sigma w$ to find variance, then takes the square root for volatility. [financetoolkit/portfolio/overview_model.py:153-160]()
5.  **Fallback**: If return data is missing, it reverts to a simple weighted average of individual volatilities. [financetoolkit/portfolio/overview_model.py:163]()

Sources: [financetoolkit/portfolio/overview_model.py:106-163]()

---

# Page: Profit and Loss Calculation

# Profit and Loss Calculation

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
- [tests/portfolio/csv/test_portfolio_controller/test_collect_benchmark_historical_data.csv](tests/portfolio/csv/test_portfolio_controller/test_collect_benchmark_historical_data.csv)
- [tests/portfolio/csv/test_portfolio_controller/test_collect_historical_data.csv](tests/portfolio/csv/test_portfolio_controller/test_collect_historical_data.csv)

</details>



## Purpose and Scope

This page documents the Portfolio module's Profit and Loss (PnL) calculation system, which determines realized gains and losses from asset transactions using three inventory valuation methods: FIFO, LIFO, and Average Cost. The PnL calculation is a specialized function that tracks inventory and computes realized profits when assets are sold, supporting tax optimization and performance analysis use cases.

For information about loading portfolio transaction data, see [12.1 Portfolio Data Format](). For broader portfolio performance metrics, see [12.2 Portfolio Performance Analysis]().

**Sources:** [financetoolkit/portfolio/overview_model.py:533-641]()

---

## Calculation Methods Overview

The Portfolio module implements three inventory valuation methods for calculating realized PnL within the `create_profit_and_loss_overview` function [financetoolkit/portfolio/overview_model.py:533-565](). Each method determines which purchase cost basis is used when assets are sold.

| Method | Description | Use Case |
|--------|-------------|----------|
| **FIFO** | First-In, First-Out: Sells earliest purchased assets first | Default method; matches most tax jurisdictions |
| **LIFO** | Last-In, First-Out: Sells most recently purchased assets first | Minimizes taxes in rising markets |
| **AVERAGE** | Uses average cost of all inventory | Simplifies accounting; common for mutual funds |

All three methods produce identical results if only buy or only sell transactions occur, but differ when mixed buy/sell transactions are present for the same asset.

**Sources:** [financetoolkit/portfolio/overview_model.py:533-565]()

---

## Data Flow Architecture

The calculation logic is encapsulated in `create_profit_and_loss_overview` [financetoolkit/portfolio/overview_model.py:533-641](), which applies an internal `process_group` function to each ticker group in the transaction dataset.

```mermaid
graph TD
    subgraph "Input Layer"
        TX["transactions_overview DataFrame<br/>ticker_column, volume_column, price_column"]
    end
    
    subgraph "Processing Layer"
        METHOD["method parameter<br/>FIFO / LIFO / AVERAGE"]
        GROUPBY["groupby(ticker_column)<br/>Process each asset independently"]
        PROCESS["process_group function<br/>financetoolkit/portfolio/overview_model.py:567-633"]
    end
    
    subgraph "Inventory Tracking"
        INV["inventory list[]<br/>FIFO/LIFO: [(volume, price), ...]"]
        AVG["avg_cost, total_volume<br/>AVERAGE: running averages"]
    end
    
    subgraph "Transaction Processing"
        BUY["volume > 0: Buy Order<br/>Add to inventory<br/>PnL = 0"]
        SELL["volume < 0: Sell Order<br/>Match against inventory<br/>Calculate realized PnL"]
    end
    
    subgraph "Output Layer"
        PNL["PnL column<br/>Per-transaction realized gains"]
        CUM["Cumulative PnL column<br/>Running total"]
    end
    
    TX --> GROUPBY
    METHOD --> PROCESS
    GROUPBY --> PROCESS
    
    PROCESS --> BUY
    PROCESS --> SELL
    
    BUY --> INV
    BUY --> AVG
    
    INV --> SELL
    AVG --> SELL
    
    SELL --> PNL
    PNL --> CUM
```

**Sources:** [financetoolkit/portfolio/overview_model.py:533-641]()

---

## FIFO Method Implementation

FIFO processes the **earliest** purchases first when selling. The implementation maintains a queue-like inventory structure where purchases are appended to the end and sales remove from the beginning using `inventory.pop(0)` [financetoolkit/portfolio/overview_model.py:600]().

### Algorithm Steps

1. **Buy Transaction** (volume > 0): Append `(volume, price)` tuple to inventory list [financetoolkit/portfolio/overview_model.py:586]().
2. **Sell Transaction** (volume < 0): 
   - Pop from inventory list start (index 0).
   - Calculate PnL: `sell_volume * (sell_price - purchase_price)`.
   - If purchase lot exceeds sell volume, update the lot and keep remainder in inventory [financetoolkit/portfolio/overview_model.py:603]().
   - Continue until sell volume is exhausted or inventory is empty [financetoolkit/portfolio/overview_model.py:595]().

### Code Entity Mapping

```mermaid
graph LR
    subgraph "create_profit_and_loss_overview"
        FIFO_COND["method == 'FIFO'<br/>Line 593"]
        FIFO_LOOP["while sell_volume > 0<br/>and inventory<br/>Lines 595-604"]
        INVENTORY_POP["inventory.pop(0)<br/>Line 600"]
        PNL_CALC["realized_pnl +=<br/>fifo_volume * (price - fifo_price)<br/>Lines 598, 602"]
        PARTIAL["inventory[0] =<br/>(fifo_volume - sell_volume, fifo_price)<br/>Line 603"]
    end
    
    FIFO_COND --> FIFO_LOOP
    FIFO_LOOP --> INVENTORY_POP
    FIFO_LOOP --> PNL_CALC
    FIFO_LOOP --> PARTIAL
```

**Sources:** [financetoolkit/portfolio/overview_model.py:593-604]()

---

## LIFO Method Implementation

LIFO processes the **most recent** purchases first when selling. The implementation maintains a stack-like inventory structure where purchases are appended and sales remove from the end using `inventory.pop()` [financetoolkit/portfolio/overview_model.py:609]().

### Algorithm Steps

1. **Buy Transaction** (volume > 0): Append `(volume, price)` tuple to inventory list [financetoolkit/portfolio/overview_model.py:586]().
2. **Sell Transaction** (volume < 0):
   - Pop from inventory list end (last element).
   - Calculate PnL: `sell_volume * (sell_price - purchase_price)`.
   - If purchase lot exceeds sell volume, update the lot and keep remainder in inventory [financetoolkit/portfolio/overview_model.py:615]().
   - Continue until sell volume is exhausted [financetoolkit/portfolio/overview_model.py:608]().

### Code Entity Mapping

```mermaid
graph LR
    subgraph "create_profit_and_loss_overview"
        LIFO_COND["method == 'LIFO'<br/>Line 606"]
        LIFO_LOOP["while sell_volume > 0<br/>and inventory<br/>Lines 608-616"]
        INVENTORY_POP["inventory.pop()<br/>Line 609"]
        PNL_CALC["realized_pnl +=<br/>lifo_volume * (price - lifo_price)<br/>Lines 611, 614"]
        PARTIAL["inventory.append(<br/>(lifo_volume - sell_volume, lifo_price))<br/>Line 615"]
    end
    
    LIFO_COND --> LIFO_LOOP
    LIFO_LOOP --> INVENTORY_POP
    LIFO_LOOP --> PNL_CALC
    LIFO_LOOP --> PARTIAL
```

**Sources:** [financetoolkit/portfolio/overview_model.py:606-616]()

---

## Average Cost Method Implementation

The Average method calculates a weighted average cost for all inventory and applies this single cost basis to all sales. This approach avoids tracking individual lots and instead updates `avg_cost` and `total_volume` variables [financetoolkit/portfolio/overview_model.py:569-570]().

### Algorithm Steps

1. **Buy Transaction** (volume > 0):
   - Update total cost: `total_cost = avg_cost * total_volume + volume * price` [financetoolkit/portfolio/overview_model.py:580-581]().
   - Update total volume: `total_volume += volume` [financetoolkit/portfolio/overview_model.py:582]().
   - Recalculate average: `avg_cost = total_cost / total_volume` [financetoolkit/portfolio/overview_model.py:583]().

2. **Sell Transaction** (volume < 0):
   - Calculate PnL using average cost: `sell_volume * (sell_price - avg_cost)` [financetoolkit/portfolio/overview_model.py:621]().
   - Reduce total volume: `total_volume -= sell_volume` [financetoolkit/portfolio/overview_model.py:622]().
   - Average cost remains constant until next buy.

### Code Entity Mapping

```mermaid
graph TB
    subgraph "create_profit_and_loss_overview"
        AVG_COND["method == 'AVERAGE'<br/>Line 578"]
        
        subgraph "Buy Logic"
            BUY_UPDATE["total_cost = avg_cost * total_volume<br/>Line 580"]
            BUY_ADD["total_cost += volume * price<br/>Line 581"]
            BUY_VOL["total_volume += volume<br/>Line 582"]
            BUY_CALC["avg_cost = total_cost / total_volume<br/>Line 583"]
        end
        
        subgraph "Sell Logic"
            SELL_PNL["realized_pnl =<br/>sell_volume * (price - avg_cost)<br/>Line 621"]
            SELL_VOL["total_volume -= sell_volume<br/>Line 622"]
        end
    end
    
    AVG_COND --> BUY_UPDATE
    BUY_UPDATE --> BUY_ADD
    BUY_ADD --> BUY_VOL
    BUY_VOL --> BUY_CALC
    
    AVG_COND --> SELL_PNL
    SELL_PNL --> SELL_VOL
```

**Sources:** [financetoolkit/portfolio/overview_model.py:578-625]()

---

## Inventory State Management

The `process_group` function uses local state variables for inventory tracking [financetoolkit/portfolio/overview_model.py:567-571]():

- **`inventory`**: A list used for FIFO/LIFO methods to store `(volume, price)` tuples [financetoolkit/portfolio/overview_model.py:568]().
- **`avg_cost`**: A float tracking the running average for the AVERAGE method [financetoolkit/portfolio/overview_model.py:569]().
- **`total_volume`**: A float tracking total held volume for the AVERAGE method [financetoolkit/portfolio/overview_model.py:570]().

### Per-Ticker Processing
The function processes each ticker independently by grouping the transactions DataFrame [financetoolkit/portfolio/overview_model.py:636-638]():

```python
transactions_overview = transactions_overview.groupby(
    ticker_column, group_keys=False, observed=True
).apply(process_group)
```

This ensures that inventory for different assets (e.g., AAPL vs. MSFT) remains isolated during calculation.

**Sources:** [financetoolkit/portfolio/overview_model.py:567-638]()

---

## Output Format

The function returns the input DataFrame with two additional columns: `PnL` and `Cumulative PnL` [financetoolkit/portfolio/overview_model.py:632-641]().

| Column | Type | Description | Calculation |
|--------|------|-------------|-------------|
| `PnL` | float | Realized profit/loss per transaction | `sell_volume * (sell_price - cost_basis)` |
| `Cumulative PnL` | float | Running total of PnL per ticker | `group['PnL'].cumsum()` at line 639 |

### Realized vs Unrealized PnL
- **Realized PnL**: Calculated by `create_profit_and_loss_overview` when a sell transaction occurs. It is 0.0 for buy transactions [financetoolkit/portfolio/overview_model.py:587]().
- **Unrealized PnL**: Calculated in `create_transactions_overview` as the difference between current market value and invested amount [financetoolkit/portfolio/overview_model.py:93]().

**Sources:** [financetoolkit/portfolio/overview_model.py:93](), [financetoolkit/portfolio/overview_model.py:533-641]()

---

## Error Handling and Edge Cases

The implementation handles several edge cases within `process_group` [financetoolkit/portfolio/overview_model.py:567-633]():

1. **Zero volume transactions**: Return PnL of 0.0 [financetoolkit/portfolio/overview_model.py:630]().
2. **Insufficient inventory for sale**: The `while` loops for FIFO/LIFO naturally exit if `inventory` is empty, resulting in PnL based only on available lots.
3. **Sell before buy**: If a sell order arrives with empty inventory, `realized_pnl` remains 0.0.
4. **Fractional shares**: Fully supported via floating-point arithmetic for volumes and prices.

**Sources:** [financetoolkit/portfolio/overview_model.py:567-641]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/mcp_server/__init__.py](financetoolkit/mcp_server/__init__.py)
- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/mcpb/.mcpbignore](financetoolkit/mcp_server/mcpb/.mcpbignore)
- [financetoolkit/mcp_server/mcpb/LICENSE](financetoolkit/mcp_server/mcpb/LICENSE)
- [financetoolkit/mcp_server/mcpb/README.md](financetoolkit/mcp_server/mcpb/README.md)
- [financetoolkit/mcp_server/mcpb/build-mcpb.sh](financetoolkit/mcp_server/mcpb/build-mcpb.sh)
- [financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png](financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png)
- [financetoolkit/mcp_server/mcpb/manifest.json](financetoolkit/mcp_server/mcpb/manifest.json)
- [financetoolkit/mcp_server/mcpb/pyproject.toml](financetoolkit/mcp_server/mcpb/pyproject.toml)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [server.json](server.json)

</details>



The **Model Context Protocol (MCP)** server for FinanceToolkit exposes over 500 financial methods to AI agents such as Claude Desktop, Cursor, and VS Code. It serves as a bridge between Natural Language (LLM prompts) and the library's high-level controllers, enabling agents to perform complex financial analysis, fetch historical data, and calculate technical indicators through a standardized interface [financetoolkit/mcp_server/mcpb/manifest.json:6-7]().

The server uses a **Router Pattern** to consolidate the vast number of available methods into 22 categorical "master tools" [financetoolkit/mcp_server/registry_controller.py:4-7](). This prevents overwhelming the LLM's context window while maintaining access to the full depth of the toolkit.

### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how a user's natural language request is routed through the MCP server components to reach the underlying FinanceToolkit logic.

**Request Flow: From Prompt to Python**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Calculate AAPL profitability'"]
    end

    subgraph "MCP Server Layer"
        MCP["FastMCP Server Instance"]
        TR["ToolRegistry (Router)"]
        TP["ToolkitProvider"]
    end

    subgraph "Code Entity Space (FinanceToolkit)"
        TC["Toolkit Controller"]
        RM["Ratios Module (Profitability)"]
        DA["Data Pipeline (FMP/Yahoo)"]
    end

    User -->|"Tool Call: profitability(indicator='get_return_on_equity') ID: 13.1"| MCP
    MCP -->|"dispatch()"| TR
    TR -->|"call_method()"| TP
    TP -->|"initialize / get_ratios"| TC
    TC -->|"calculate"| RM
    RM -->|"fetch data"| DA
```
Sources: [financetoolkit/mcp_server/mcp_controller.py:102-178](), [financetoolkit/mcp_server/registry_controller.py:3-7](), [financetoolkit/mcp_server/provider_model.py:111-156]().

---

### Core Components

The MCP implementation is divided into several specialized controllers and models that manage the lifecycle of a tool request:

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `FastMCP` | The core server instance managing transport (stdio/SSE). | [financetoolkit/mcp_server/mcp_controller.py:145-149]() |
| `ToolRegistry` | Dynamically registers tools and routes categorical calls to specific methods. | [financetoolkit/mcp_server/registry_controller.py:38-166]() |
| `ToolkitProvider` | A stateless provider that instantiates `Toolkit` objects and handles API keys. | [financetoolkit/mcp_server/provider_model.py:45-108]() |
| `UtilityToolRegistry` | Manages discovery tools like `search_metrics` and `search_instruments`. | [financetoolkit/mcp_server/tools_model.py:38-87]() |
| `ControllerInspector` | Reflects on toolkit classes to extract method signatures for tool definitions. | [financetoolkit/mcp_server/inspection_controller.py]() |

**Tool Mapping Logic**
The server maps logical names to fully-qualified class paths to facilitate dynamic loading of modules like `ratios`, `technicals`, and `economics` [financetoolkit/mcp_server/config.yaml:54-65]().

---

### Data Handling and Formatting

Because LLMs work best with structured text, the MCP server includes a specialized formatting layer. The `format_result` function converts complex `pandas.DataFrame` and `MultiIndex` objects into flat, JSON-serializable records [financetoolkit/mcp_server/formatting_model.py:155-172]().

**Entity Mapping: Data Transformation**
```mermaid
graph LR
    subgraph "Internal Data Representation"
        DF["pd.DataFrame (MultiIndex)"]
        PS["pd.Series"]
    end

    subgraph "Formatting Logic (formatting_model.py)"
        CL["_clean() - Type Coercion"]
        RC["_df_to_records() - Flattening"]
    end

    subgraph "LLM Output"
        JSON["JSON String (Records)"]
    end

    DF --> RC
    PS --> RC
    RC --> CL
    CL --> JSON
```
Sources: [financetoolkit/mcp_server/formatting_model.py:25-43](), [financetoolkit/mcp_server/formatting_model.py:68-84]().

---

### Child Pages

For detailed technical implementation, architecture diagrams, and setup guides, refer to the following child pages:

*   **[MCP Server Architecture](#13.1)**
    Covers the `FastMCP` integration, the dynamic registration pipeline, the coercion model for string-to-Python type conversion, and the categorical routing logic for the 22 master tools.
*   **[MCP Authentication and Client Setup](#13.2)**
    Details the setup wizard for Claude and VS Code, the `mcpb` bundle distribution format, and the OAuth 2.1 / API key resolution logic for both local and hosted deployments.

---

### Configuration and Discovery

The server is highly configurable via `config.yaml`, which defines which methods to skip (e.g., internal helpers like `collect_all_ratios`) and which parameters to handle at the wrapper level (e.g., `tickers`, `start_date`) [financetoolkit/mcp_server/config.yaml:80-128]().

Users can discover available capabilities using built-in utility tools:
*   `list_categories`: Shows high-level modules (e.g., `ratios`, `risk`) [financetoolkit/mcp_server/tools_model.py:129-150]().
*   `search_metrics`: Performs fuzzy keyword searches across all 500+ tools [financetoolkit/mcp_server/tools_model.py:202-230]().
*   `search_instruments`: Resolves names or ISINs to ticker symbols [financetoolkit/mcp_server/tools_model.py:232-262]().

Sources: [financetoolkit/mcp_server/config.yaml:19-25](), [financetoolkit/mcp_server/tools_model.py:1-16]().

---

# Page: MCP Server Architecture

# MCP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [tests/cache/test_disabled_provider_caching.py](tests/cache/test_disabled_provider_caching.py)
- [tests/mcp_server/test_mcp_controller.py](tests/mcp_server/test_mcp_controller.py)
- [tests/mcp_server/test_request_auth.py](tests/mcp_server/test_request_auth.py)

</details>



The Finance Toolkit MCP (Model Context Protocol) server exposes over 500 financial functions to AI agents (such as Claude, Cursor, or VS Code) using a high-performance, stateless architecture. It leverages the `FastMCP` framework to bridge natural language queries to the underlying financial engine.

### System Overview Diagram

The following diagram illustrates the data flow from an LLM request through the MCP server layers to the Finance Toolkit core.

**Finance Toolkit MCP Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [LLM] -- "JSON-RPC (MCP)" --> [FastMCP_Server]
    end

    subgraph "Code Entity Space: MCP Server Layer"
        [FastMCP_Server] --> [ToolRegistry]
        [ToolRegistry] -- "Dispatch" --> [ToolkitProvider]
        [ToolkitProvider] --> [ControllerInspector]
    end

    subgraph "Code Entity Space: Finance Toolkit Core"
        [ToolkitProvider] -- "Instantiates" --> [Toolkit_Controller]
        [ToolkitProvider] -- "Invokes" --> [Ratios_Module]
        [ToolkitProvider] -- "Invokes" --> [Models_Module]
        [ToolkitProvider] -- "Invokes" --> [Technicals_Module]
        [ToolkitProvider] -- "Invokes" --> [Economics_Module]
    end

    [ToolkitProvider] -. "Check/Store" .-> [SQLite_Cache]
    [ToolkitProvider] -- "Format" --> [FormattingModel]
    [FormattingModel] -- "JSON Records" --> [FastMCP_Server]
```
Sources: [financetoolkit/mcp_server/mcp_controller.py:102-178](), [financetoolkit/mcp_server/provider_model.py:111-160]()

---

## ToolRegistry and Dynamic Registration

The server utilizes a **Router Pattern** to manage the complexity of 500+ methods. Instead of exposing 500 individual tools—which would exceed LLM context limits and degrade performance—the `ToolRegistry` consolidates them into 22 categorical "master tools".

### Registration Pipeline
1.  **Inspection**: The `ControllerInspector` uses Python's `inspect` module to scan Finance Toolkit classes (e.g., `Ratios`, `Technicals`) for methods starting with `get_` [financetoolkit/mcp_server/inspection_controller.py]().
2.  **Filtering**: Methods defined in `skip_methods` (like `collect_` helpers) and internal parameters (like `progress_bar`) are stripped to keep the LLM schema clean [financetoolkit/mcp_server/config.yaml:80-114]().
3.  **Grouping**: Methods are grouped into categories such as `get_ratios`, `get_models`, and `get_technicals` [financetoolkit/mcp_server/config.yaml:180-210]().
4.  **Literal Enums**: For each group, the `ToolRegistry` generates a `Literal` enum of all available indicators, allowing the LLM to select the specific metric via an `indicator` parameter [financetoolkit/mcp_server/registry_controller.py:4-7]().

Sources: [financetoolkit/mcp_server/registry_controller.py:1-33](), [financetoolkit/mcp_server/config.yaml:19-24]()

---

## ToolkitProvider Execution Flow

The `ToolkitProvider` is the central orchestrator for executing tool calls. It is designed to be stateless to support both local (stdio) and hosted (SSE/HTTP) environments.

### Execution Steps
1.  **Authentication Resolution**: It resolves API keys per-request using `resolve_api_key()` and `resolve_fred_api_key()`, supporting both environment variables and dynamic headers (e.g., `X-FMP-API-Key`) [financetoolkit/mcp_server/provider_model.py:158-159]().
2.  **Dispatching**: Based on the `category` (ticker, toolkit, standalone, or discovery), it routes the call to the appropriate module [financetoolkit/mcp_server/provider_model.py:111-123]().
3.  **Lazy Initialization**: Controllers are instantiated only when needed, passing the resolved API keys and global cache settings [financetoolkit/mcp_server/provider_model.py:200-250]().
4.  **Method Invocation**: The specific `indicator` method is called with coerced arguments [financetoolkit/mcp_server/provider_model.py:270-300]().

Sources: [financetoolkit/mcp_server/provider_model.py:45-160](), [financetoolkit/mcp_server/auth_model.py:23-28]()

---

## Coercion and Input Normalization

LLMs frequently provide inputs as strings, even for numeric or boolean parameters. The `coercion_model` ensures these are converted to the strict Python types required by the underlying library.

| Target Type | Coercion Logic |
| :--- | :--- |
| **Boolean** | Strings "true", "1", "yes" (case-insensitive) become `True` [financetoolkit/mcp_server/coercion_model.py:120-134](). |
| **Integer** | Handles numeric strings and floats via `int(float(val))` [financetoolkit/mcp_server/coercion_model.py:102-111](). |
| **List[int]** | Supports bracket notation `[1, 2]` or comma-separated `1, 2` strings [financetoolkit/mcp_server/coercion_model.py:23-57](). |
| **Date** | Normalizes `YYYY/MM/DD` to `YYYY-MM-DD` and validates against regex [financetoolkit/mcp_server/coercion_model.py:137-156](). |

Sources: [financetoolkit/mcp_server/coercion_model.py:60-117]()

---

## Result Formatting for MultiIndex DataFrames

Financial data is often multi-dimensional (e.g., multiple tickers over multiple years). The `formatting_model` flattens complex Pandas `DataFrames` into JSON-serializable records optimized for LLM consumption.

### Formatting Logic
The `_df_to_records` function handles three primary structural cases:
1.  **MultiIndex Columns (Metric, Ticker)**: Used for historical data. The ticker level is stacked into the row index, creating a flat list of `(date, ticker)` observations [financetoolkit/mcp_server/formatting_model.py:85-97]().
2.  **MultiIndex Index (Ticker, Metric)**: Used for multi-ticker financial statements. Rows are treated as `(ticker, metric)` pairs, and time periods become keys within the record [financetoolkit/mcp_server/formatting_model.py:99-128]().
3.  **Flat Index**: Standard for single-ticker financials or quotes. The index name is inferred (e.g., "date" or "ticker") and reset into a column [financetoolkit/mcp_server/formatting_model.py:130-152]().

**Result Transformation Diagram**
```mermaid
graph LR
    subgraph "Input: MultiIndex DataFrame"
        [Metric/Ticker Columns]
        [Date Index]
    end

    [FormattingModel._df_to_records] --> [JSON Records List]

    subgraph "Output: LLM Ready JSON"
        [{"date": "2023-01-01", "ticker": "AAPL", "close": 150.0}, ...]
    end
```
Sources: [financetoolkit/mcp_server/formatting_model.py:68-152](), [financetoolkit/mcp_server/formatting_model.py:155-195]()

---

## Caching Architecture

The server implements a two-layer SQLite-backed caching system.

1.  **Source Data Cache**: The underlying `Toolkit` instance uses the database to cache raw API responses (price history, statements) [financetoolkit/mcp_server/provider_model.py:91-98]().
2.  **Tool Result Cache**: The `ToolkitProvider` caches the final computed results of tool calls. The cache key includes the `TOOLKIT_VERSION` to ensure that updates to financial formulas automatically invalidate old results [financetoolkit/mcp_server/provider_model.py:35-42]().

**Heuristic Behavior**: Caching is enabled by default for local `stdio` transports but disabled for hosted `sse` or `streamable-http` transports to prevent data leakage between different users sharing the same server process [financetoolkit/mcp_server/mcp_controller.py:70-99]().

Sources: [financetoolkit/mcp_server/provider_model.py:82-110](), [financetoolkit/mcp_server/config.yaml:45-48]()

---

# Page: MCP Authentication and Client Setup

# MCP Authentication and Client Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/economics/economics_controller.py](financetoolkit/economics/economics_controller.py)
- [financetoolkit/economics/fred_model.py](financetoolkit/economics/fred_model.py)
- [financetoolkit/economics/gmdb_model.py](financetoolkit/economics/gmdb_model.py)
- [financetoolkit/economics/oecd_model.py](financetoolkit/economics/oecd_model.py)
- [financetoolkit/mcp_server/__init__.py](financetoolkit/mcp_server/__init__.py)
- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/mcpb/.mcpbignore](financetoolkit/mcp_server/mcpb/.mcpbignore)
- [financetoolkit/mcp_server/mcpb/LICENSE](financetoolkit/mcp_server/mcpb/LICENSE)
- [financetoolkit/mcp_server/mcpb/README.md](financetoolkit/mcp_server/mcpb/README.md)
- [financetoolkit/mcp_server/mcpb/build-mcpb.sh](financetoolkit/mcp_server/mcpb/build-mcpb.sh)
- [financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png](financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png)
- [financetoolkit/mcp_server/mcpb/manifest.json](financetoolkit/mcp_server/mcpb/manifest.json)
- [financetoolkit/mcp_server/mcpb/pyproject.toml](financetoolkit/mcp_server/mcpb/pyproject.toml)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [server.json](server.json)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)

</details>



The Finance Toolkit MCP Server supports diverse deployment scenarios, ranging from local single-user instances (stdio) to multi-tenant hosted environments (SSE/HTTP). This page documents the authentication mechanisms, the automated setup wizard for AI clients, and the distribution bundle for Smithery-compatible platforms.

## Authentication and Key Resolution

The server employs a hierarchical and stateless strategy for resolving API keys. This allows a single hosted instance to serve multiple users, each using their own credentials, without the server persisting sensitive data.

### Per-Request Key Resolution
For hosted deployments (SSE or HTTP), the server does not rely on local `.env` files. Instead, it resolves keys dynamically for every request via `financetoolkit.mcp_server.auth_model.resolve_api_key` [financetoolkit/mcp_server/auth_model.py:23-33]().

1.  **Headers**: It first checks `x-fmp-api-key` and `x-financial-modeling-prep-api-key` [financetoolkit/mcp_server/auth_model.py:30-33]().
2.  **Query Parameters**: It then falls back to `fmp_api_key`, `api_key`, or `fmp_key` [financetoolkit/mcp_server/auth_model.py:36-40]().
3.  **FRED Keys**: A similar flow exists for the optional `x-fred-api-key` [financetoolkit/mcp_server/auth_model.py:43-49]().

### OAuth 2.1 Flow for Hosted Deployments
For environments like Smithery or hosted MCP hubs, the server implements an OAuth 2.1 flow with PKCE (Proof Key for Code Exchange). This allows users to authenticate once via a web interface and have the client securely provide the API key in subsequent tool calls.

- **Stateless JWTs**: The server issues signed JWT tokens containing the encrypted API key. Because the server is stateless, it uses a `JWT_SECRET` (or a random one generated at startup) to verify tokens without a database [financetoolkit/mcp_server/auth_model.py:27-28]().
- **Middleware**: The `MCPAuthMiddleware` intercepts incoming HTTP requests to ensure valid credentials are present before the `ToolkitProvider` executes any logic [financetoolkit/mcp_server/auth_model.py:16-18]().

### Data Flow: Authentication to Provider
The following diagram illustrates how natural language requests from an LLM are associated with authenticated sessions and routed to the `ToolkitProvider`.

**Auth and Provider Resolution Flow**
```mermaid
sequenceDiagram
    participant C as MCP Client (Claude/Cursor)
    participant M as MCPAuthMiddleware
    participant R as resolve_api_key()
    participant P as ToolkitProvider
    participant T as Toolkit (Core)

    C->>M: POST /call_tool (with x-fmp-api-key)
    M->>R: extract key from headers
    R-->>M: return effective_key
    M->>P: call_method(effective_key, ...)
    P->>T: Initialize Toolkit(api_key=effective_key)
    T-->>P: Data Result
    P-->>C: JSON Tool Response
```
Sources: [financetoolkit/mcp_server/auth_model.py:1-49](), [financetoolkit/mcp_server/provider_model.py:157-160]().

## Client Setup Wizard

To simplify configuration for local users, the toolkit includes a setup wizard reachable via `python -m financetoolkit.mcp_server.setup`.

### Supported Clients
The `setup_model.py` contains logic to locate and modify configuration files for:
- **Claude Desktop**: `claude_desktop_config.json` [financetoolkit/mcp_server/setup_model.py:88-110]().
- **Claude Code**: `~/.claude.json` [financetoolkit/mcp_server/setup_model.py:113-123]().
- **VS Code & Cursor**: Workspace-local `settings.json` [financetoolkit/mcp_server/setup_model.py:201-202]().
- **Gemini & Windsurf**: Global settings paths [financetoolkit/mcp_server/setup_model.py:126-149]().

### Portable Entry Points
The wizard generates a "portable" configuration using `uvx`. This ensures the client can run the server even if the `financetoolkit` package isn't manually installed in the user's global Python environment.
- **Command**: `uvx --from financetoolkit[mcp] financetoolkit-mcp` [financetoolkit/mcp_server/setup_model.py:188-191]().
- **Env Injection**: If the user provides keys during setup, they are embedded in the `env` block of the JSON config [financetoolkit/mcp_server/setup_model.py:179-183]().

**Wizard Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Interface"
        UI["Setup Menu (print_menu)"]
    end

    subgraph "Code Entity Space"
        UI --> CM["_CLIENT_CONFIG Mapping"]
        CM --> PathGen["get_claude_config_path()"]
        CM --> UVX["_uvx_server_entry()"]
        UVX --> ENV["get_global_env_path()"]
    end

    PathGen --> File["claude_desktop_config.json"]
    ENV --> DotEnv[".env File"]
```
Sources: [financetoolkit/mcp_server/setup_model.py:38-66](), [financetoolkit/mcp_server/setup_model.py:152-191](), [financetoolkit/mcp_server/setup_model.py:195-203]().

## Transport Modes

The server behavior adjusts based on the `MCP_TRANSPORT` environment variable, specifically regarding caching and security.

| Transport | Context | Caching Behavior |
| :--- | :--- | :--- |
| `stdio` | Local CLI / Desktop App | **Enabled by default**. Uses a local SQLite file [financetoolkit/mcp_server/mcp_controller.py:99](). |
| `sse` | Hosted / Web Server | **Disabled by default**. Prevents cross-user cache leakage [financetoolkit/mcp_server/mcp_controller.py:39-43](). |
| `http` | Stateless Webhooks | **Disabled by default**. Every request is fetched live [financetoolkit/mcp_server/mcp_controller.py:99](). |

The cache resolution logic is handled by `_resolve_cache_enabled` in the `mcp_controller` [financetoolkit/mcp_server/mcp_controller.py:70-99]().

## Distribution: The mcpb Bundle

The `mcpb` (MCP Bundle) directory provides a standardized manifest for distribution platforms like Smithery.

- **Manifest**: `manifest.json` defines the server metadata, required API keys, and the 22 categorical master tools exposed to the LLM [financetoolkit/mcp_server/mcpb/manifest.json:1-63]().
- **Icon**: A dedicated icon for client UI representation [financetoolkit/mcp_server/mcpb/finance_toolkit_icon.png]().
- **Configuration**: The `pyproject.toml` inside the bundle ensures that only the necessary `[mcp]` dependencies are pulled during deployment [financetoolkit/mcp_server/mcpb/pyproject.toml:1-8]().

Sources: `financetoolkit/mcp_server/mcpb/manifest.json`, `financetoolkit/mcp_server/mcpb/pyproject.toml`.

---

# Page: Data Processing Patterns

# Data Processing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



## Purpose and Scope

This document describes the common data processing patterns used throughout the FinanceToolkit modules. These patterns ensure consistent behavior across all 500+ financial functions for period aggregation, growth calculations, rolling windows, and data transformations.

For specific calculation formulas used within these patterns, see [Financial Ratios Module](#3) and [Financial Models Module](#4). For information about how raw data is fetched and prepared for these patterns, see [Data Acquisition Pipeline](#2.2) and [Normalization and Caching](#2.3).

---

## Common Parameter Interface

All analysis modules (Ratios, Models, Risk, Performance, Technicals, Economics) expose a consistent parameter interface for data processing operations. This design ensures predictable behavior regardless of which module is being used.

```mermaid
graph TB
    subgraph "Common Parameters"
        Period["period<br/>(daily/weekly/monthly/<br/>quarterly/yearly)"]
        Growth["growth<br/>(bool)"]
        Lag["lag<br/>(int | list[int])"]
        Rounding["rounding<br/>(int | None)"]
        Trailing["trailing<br/>(int | None)"]
        Standardize["standardize<br/>(bool)"]
    end
    
    subgraph "Module Controllers"
        Ratios["Ratios<br/>ratios_controller.py"]
        Models["Models<br/>models_controller.py"]
        Risk["Risk<br/>risk_controller.py"]
        Performance["Performance<br/>performance_controller.py"]
        Economics["Economics<br/>economics_controller.py"]
    end
    
    subgraph "Central Utilities"
        Finalize["finalize_dataset()<br/>statistics_model.py"]
        CalcGrowth["calculate_growth()<br/>statistics_model.py"]
        CalcStd["calculate_standardization()<br/>statistics_model.py"]
        ApplyRound["apply_rounding()<br/>statistics_model.py"]
    end
    
    Period --> Ratios
    Period --> Risk
    Period --> Performance
    
    Ratios --> Finalize
    Models --> Finalize
    Risk --> Finalize
    Performance --> Finalize
    Economics --> Finalize
    
    Finalize --> CalcGrowth
    Finalize --> CalcStd
    Finalize --> ApplyRound
    
    Growth --> CalcGrowth
    Lag --> CalcGrowth
    Standardize --> CalcStd
    Rounding --> ApplyRound
```

**Sources:** [financetoolkit/utilities/statistics_model.py:98-150](), [financetoolkit/ratios/ratios_controller.py:130-228](), [financetoolkit/risk/risk_controller.py:198-302]()

### Parameter Definitions

The `finalize_dataset` function in `statistics_model.py` acts as the central bottleneck for these parameters across all modules.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `period` | str | "yearly" | Specifies data frequency (daily, weekly, monthly, quarterly, yearly). |
| `growth` | bool | False | Whether to return the growth of the metric instead of actual values. |
| `lag` | int \| list[int] | 1 | Number of periods to lag the growth calculation. |
| `rounding` | int \| None | None | Decimal places to round results (falls back to toolkit default). |
| `trailing` | int \| None | None | Number of periods for rolling summation (e.g., 4 for TTM). |
| `rolling` | int \| None | None | Rolling window size for smoothing (Simple Moving Average). |
| `standardize`| bool | False | Whether to standardize (Z-Score) the result. |

**Sources:** [financetoolkit/utilities/statistics_model.py:98-147](), [financetoolkit/toolkit_controller.py:110-116]()

For details, see [Parameter Conventions](#14.1).

---

## Period Translation and Aggregation

The toolkit supports multiple time periods, mapping natural language period names to internal pandas frequency symbols via `PERIOD_TRANSLATION`.

```mermaid
graph LR
    subgraph "Natural Language Period"
        Daily["'daily'"]
        Weekly["'weekly'"]
        Monthly["'monthly'"]
        Quarterly["'quarterly'"]
        Yearly["'yearly'"]
    end
    
    subgraph "Code Entity: PERIOD_TRANSLATION"
        Dict["statistics_model.py"]
    end
    
    subgraph "Pandas Frequency Space"
        FreqD["'D'"]
        FreqW["'W'"]
        FreqM["'M'"]
        FreqQ["'Q'"]
        FreqY["'Y'"]
    end
    
    Daily --> Dict
    Weekly --> Dict
    Monthly --> Dict
    Quarterly --> Dict
    Yearly --> Dict
    
    Dict --> FreqD
    Dict --> FreqW
    Dict --> FreqM
    Dict --> FreqQ
    Dict --> FreqY
```

**Sources:** [financetoolkit/utilities/statistics_model.py:17-22](), [financetoolkit/historical_model.py:32-40]()

### Frequency Mapping

The toolkit uses the following mappings for resamplers and statistical scaling:

*   **`PERIOD_TRANSLATION`**: Maps "weekly" to "W", "monthly" to "M", etc., for dataframe frequency setting. [financetoolkit/utilities/statistics_model.py:17-22]()
*   **`PERIODS_PER_YEAR`**: Defines the number of observations in a year (e.g., 252 for daily, 4 for quarterly) to facilitate annualized rate conversions. [financetoolkit/utilities/statistics_model.py:33-39]()
*   **`VOLATILITY_WINDOW_TRANSLATION`**: Scales daily variance/volatility by the trading days in a specific period. [financetoolkit/utilities/statistics_model.py:25-30]()

### Fiscal to Calendar Alignment

A critical pattern in the toolkit is the alignment of off-calendar fiscal years. The function `convert_period_end_dates_to_calendar_periods` applies a "majority rule" to ensure that companies with different fiscal year ends (e.g., NVIDIA ending in January) are comparable in the same output table.

**Sources:** [financetoolkit/helpers.py:18-61]()

---

## Rolling and Trailing Windows

Rolling windows are used for smoothing data, while trailing windows are used for aggregations like Trailing Twelve Months (TTM).

```mermaid
graph TB
    subgraph "Input Space"
        RawData["Raw Financial Data<br/>(e.g. Quarterly Revenue)"]
    end

    subgraph "Code Entity: finalize_dataset"
        Rolling["dataset.rolling(window=rolling).mean()"]
        Trailing["dataset.rolling(window=trailing).sum()"]
    end

    subgraph "Output Space"
        TTM["TTM Aggregation<br/>(trailing=4)"]
        SMA["Smoothed Series<br/>(rolling=5)"]
    end

    RawData --> Rolling
    RawData --> Trailing
    Rolling --> SMA
    Trailing --> TTM
```

**Sources:** [financetoolkit/utilities/statistics_model.py:154-158]()

### The Transpose-Process-Transpose Pattern

Because financial statements are typically stored with periods as columns and tickers/metrics as rows, but pandas `.rolling()` operates on rows, the toolkit frequently uses transpositions:

1.  **`.T`**: Transpose to put dates on the index.
2.  **`.rolling(n).mean()`**: Apply the statistical window.
3.  **`.T`**: Transpose back to the original format.

**Sources:** [financetoolkit/ratios/ratios_controller.py:636-642](), [financetoolkit/utilities/statistics_model.py:124-129]()

---

## Growth and Standardization

Growth and Z-Score standardization are applied as post-processing steps in `finalize_dataset`.

*   **Growth Calculation**: Uses `calculate_growth` which handles both single integer lags (e.g., `lag=1` for YoY) and lists of lags (e.g., `lag=[1, 3, 5]`). It calculates `(current - previous) / previous`. [financetoolkit/utilities/statistics_model.py:160-163](), [financetoolkit/utilities/statistics_model.py:237-295]()
*   **Standardization**: Uses `calculate_standardization` to compute Z-Scores `(x - mean) / std`. If growth is also requested, standardization is applied to the growth values. [financetoolkit/utilities/statistics_model.py:165-168](), [financetoolkit/utilities/statistics_model.py:302-343]()

---

## Error Handling Pattern

The toolkit uses a specialized decorator `handle_errors` to ensure that a single missing line item from a data provider does not crash an entire multi-ticker analysis.

*   **KeyError/IndexError**: Logged as "missing data"; returns an empty Series.
*   **ValueError/ZeroDivisionError**: Logged as computation errors; returns an empty Series.
*   **AttributeError/TypeError**: Always raised, as these indicate code defects.
*   **Strict Mode**: If `FINANCETOOLKIT_STRICT_ERRORS` is enabled, all exceptions are raised immediately.

**Sources:** [financetoolkit/utilities/error_model.py:64-166]()

---

## Sources:
- [financetoolkit/toolkit_controller.py:110-116]()
- [financetoolkit/utilities/statistics_model.py:17-171]()
- [financetoolkit/utilities/statistics_model.py:237-343]()
- [financetoolkit/helpers.py:18-61]()
- [financetoolkit/utilities/error_model.py:64-166]()
- [financetoolkit/ratios/ratios_controller.py:130-228]()
- [financetoolkit/ratios/ratios_controller.py:636-642]()

---

# Page: Parameter Conventions

# Parameter Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



## Purpose and Scope

This document describes the consistent parameter interface used across all FinanceToolkit modules (Ratios, Models, Options, Technicals, Risk, Performance, Economics). These parameters provide a standardized way to control data aggregation, temporal calculations, output formatting, and growth analysis. 

The toolkit utilizes a centralized utility function, `finalize_dataset`, to ensure that post-processing logic—such as rolling windows, trailing sums, growth calculations, and rounding—is applied identically across different financial metrics [financetoolkit/utilities/statistics_model.py:98-150]().

---

## Core Parameter Types

The FinanceToolkit uses seven primary parameter types that appear consistently across modules:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `period` | str | "quarterly" or "yearly" | Data frequency for calculations (e.g., 'daily', 'weekly', 'monthly'). |
| `within_period` | bool | True | Calculate within each period vs. across all periods. |
| `growth` | bool | False | Calculate growth/change over time using `calculate_growth`. |
| `lag` | int \| list[int] | 1 | Lag periods for growth calculation. |
| `rounding` | int \| None | 4 | Decimal places for output via `apply_rounding`. |
| `trailing` | int \| None | None | Trailing period window (e.g., TTM sum). |
| `rolling` | int \| None | None | Rolling window for time series smoothing (SMA). |

**Sources:** [financetoolkit/toolkit_controller.py:110](), [financetoolkit/utilities/statistics_model.py:98-146](), [financetoolkit/ratios/ratios_controller.py:130-228]()

---

## Period and Within Period Parameters

### Concept and Data Flow

The `period` parameter controls the temporal granularity, while `within_period` determines the scope of the calculation. 

- **within_period=True (default)**: Metrics are calculated for discrete buckets (e.g., Volatility for 2021, then Volatility for 2022).
- **within_period=False**: Metrics are calculated over the entire available time series as a single block.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Calculate Yearly VaR'"]
    end

    subgraph "Code Entity Space"
        TK["Toolkit Class"]
        RiskC["Risk Controller"]
        HistM["historical_model.py"]
        StatsM["statistics_model.py"]
        
        TK -- "initializes" --> RiskC
        RiskC -- "calls" --> HistM["get_historical_data"]
        RiskC -- "uses" --> StatsM["PERIOD_TRANSLATION"]
    end

    UserReq -.-> TK
    TK -.-> RiskC
    RiskC -.-> HistM
```
**Sources:** [financetoolkit/historical_model.py:17-20](), [financetoolkit/utilities/statistics_model.py:17-22](), [financetoolkit/toolkit_controller.py:38-42]()

### Period Translation
The toolkit maps human-readable strings to Pandas frequency offsets via `PERIOD_TRANSLATION` [financetoolkit/utilities/statistics_model.py:17-22]():

| Period | Frequency Code | Description |
|--------|---------------|-------------|
| weekly | "W" | Week end frequency |
| monthly | "M" | Month end frequency |
| quarterly | "Q" | Quarter end frequency |
| yearly | "Y" | Year end frequency |

---

## Growth and Lag Parameters

### Growth Calculation
When `growth=True` is passed to a metric, the `finalize_dataset` function triggers `calculate_growth` [financetoolkit/utilities/statistics_model.py:160-164](). This calculates the percentage change between the current value and a historical value defined by the `lag`.

### Lag Specification
- **Integer (e.g., `lag=1`)**: Returns a single growth series (Current / Previous - 1).
- **List (e.g., `lag=[1, 4]`)**: Returns multiple columns, useful for comparing Quarter-over-Quarter (lag 1) and Year-over-Year (lag 4) simultaneously.

```mermaid
graph LR
    subgraph "Data Pipeline"
        Raw["Raw Data (pd.DataFrame)"]
        Final["finalize_dataset()"]
        CG["calculate_growth()"]
        AR["apply_rounding()"]
    end

    Raw --> Final
    Final --> CG
    CG --> AR
    AR --> Output["Final Metric Result"]
```
**Sources:** [financetoolkit/utilities/statistics_model.py:160-170](), [financetoolkit/toolkit_controller.py:56-57]()

---

## Trailing and Rolling Parameters

### Trailing Window (TTM)
The `trailing` parameter is primarily used in the `Ratios` and `Models` modules to create "Trailing Twelve Month" (TTM) metrics. It applies a rolling sum to flow items (Income/Cash Flow) and a rolling mean to point-in-time items (Balance Sheet) [financetoolkit/utilities/statistics_model.py:157-158]().

### Rolling Window (Smoothing)
The `rolling` parameter applies a Simple Moving Average (SMA) to the dataset before any growth or standardization logic is executed [financetoolkit/utilities/statistics_model.py:154-155]().

---

## Rounding and Normalization

### Rounding Precedence
1. **Method Argument**: If `rounding` is passed directly to a function (e.g., `get_return_on_equity(rounding=2)`), it takes priority.
2. **Toolkit Default**: If None, it falls back to the `rounding` value defined during `Toolkit` initialization (default is 4) [financetoolkit/toolkit_controller.py:110]().

### Normalization Logic
Before metrics are calculated, financial statements are normalized using CSV templates to ensure consistent line-item naming across providers (FMP vs. Yahoo Finance) [financetoolkit/normalization_model.py:19-52]().

```mermaid
graph TD
    subgraph "Normalization Process"
        FMP["FMP Raw Data"]
        YF["Yahoo Raw Data"]
        CSV["normalization/*.csv"]
        CNV["convert_financial_statements"]
    end

    FMP --> CNV
    YF --> CNV
    CSV --> CNV
    CNV --> Clean["Standardized DataFrame"]
```
**Sources:** [financetoolkit/normalization_model.py:190-195](), [financetoolkit/fundamentals_model.py:27-44]()

---

## Parameter Implementation in `finalize_dataset`

The `finalize_dataset` function in `statistics_model.py` acts as the "gatekeeper" for all metric outputs. It processes parameters in a specific order to ensure mathematical consistency:

1. **Rolling/Trailing**: First, apply windows (mean for rolling, sum for trailing) [financetoolkit/utilities/statistics_model.py:154-158]().
2. **Growth**: Calculate percentage changes based on `lag` [financetoolkit/utilities/statistics_model.py:160-164]().
3. **Standardization**: Optionally apply Z-score standardization [financetoolkit/utilities/statistics_model.py:165-168]().
4. **Rounding**: Apply final decimal precision [financetoolkit/utilities/statistics_model.py:169-170]().
5. **Slicing**: Filter the result based on `start_date` and `end_date` [financetoolkit/utilities/statistics_model.py:173-178]().

**Sources:** [financetoolkit/utilities/statistics_model.py:98-180]()

---

# Page: Examples and Usage Patterns

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)
- [examples/Finance Toolkit - Using External Datasets.ipynb](examples/Finance Toolkit - Using External Datasets.ipynb)

</details>



This page demonstrates the five primary user interaction patterns supported by the FinanceToolkit, ranging from basic company analysis to advanced custom data integration. Each pattern is illustrated with practical examples from the included Jupyter notebooks.

## Overview of Interaction Patterns

The FinanceToolkit supports five distinct usage patterns, each designed for different analysis scenarios:

**Pattern Flow Overview**

```mermaid
graph TB
    User["User/Analyst"]
    
    subgraph P1["Pattern 1: Company Analysis"]
        T1["Toolkit(tickers, api_key)"]
        T1 --> D1["Auto-fetch Data"]
        D1 --> M1["Access Module Properties"]
        M1 --> A1["ratios, models, options<br/>technicals, risk, performance"]
    end
    
    subgraph P2["Pattern 2: Market Research"]
        I2["Discovery(api_key)"]
        I2a["Economics(start_date)"]
        I2 --> S2["search_instruments()<br/>get_stock_screener()"]
        I2a --> E2["get_gdp()<br/>get_unemployment_rate()"]
    end
    
    subgraph P3["Pattern 3: Bond Analysis"]
        FI["FixedIncome(start_date)"]
        FI --> B3["get_treasury_yield()<br/>get_ice_bofa_indices()"]
    end
    
    subgraph P4["Pattern 4: Portfolio Management"]
        P4a["Portfolio(portfolio_file)"]
        P4a --> L4["Read Excel/CSV"]
        L4 --> IT4["Create Internal Toolkit"]
        IT4 --> PM4["Portfolio Metrics"]
    end
    
    subgraph P5["Pattern 5: Custom Analysis"]
        C5["Direct Function Calls"]
        C5 --> CD5["Provide Custom DataFrames"]
        CD5 --> R5["Run Calculations"]
    end
    
    User --> P1
    User --> P2
    User --> P3
    User --> P4
    User --> P5
```

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88](), [examples/Finance Toolkit - 2. Discovery Module.ipynb:86-87](), [examples/Finance Toolkit - 9. Economics Module.ipynb:86-87](), [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:82-83](), [examples/Finance Toolkit - 11. Portfolio Module.ipynb:103-104]()

## Pattern 1: Company Analysis

The primary usage pattern involves initializing the `Toolkit` class with ticker symbols and an API key. This pattern automatically fetches and caches historical data and financial statements. For a step-by-step guide, see [Getting Started Examples](#15.1).

**Pattern 1 Architecture**

```mermaid
graph LR
    Init["Toolkit(__init__)"] --> Config["tickers<br/>api_key<br/>start_date<br/>quarterly"]
    Config --> Fetch["Multi-threaded Data Fetch"]
    Fetch --> Cache["_historical_data<br/>_income_statement<br/>_balance_sheet_statement<br/>_cash_flow_statement"]
    Cache --> Props["Module Properties"]
    
    Props --> Ratios["ratios property"]
    Props --> Models["models property"]
    Props --> Options["options property"]
    Props --> Tech["technicals property"]
    Props --> Risk["risk property"]
    Props --> Perf["performance property"]
    Props --> FI["fixedincome property"]
    Props --> Econ["economics property"]
    
    Ratios --> R1["collect_profitability_ratios()"]
    Ratios --> R2["get_return_on_equity()"]
    Models --> M1["get_dupont_analysis()"]
    Options --> O1["get_black_scholes_model()"]
```

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-186]()

### Basic Initialization
Initialization requires tickers and an API key. The toolkit defaults to daily historical data and annual financial statements unless `quarterly=True` is specified [examples/Finance Toolkit - 1. Getting Started.ipynb:67-68]().

Example:
```python
companies = Toolkit(["AAPL", "MSFT"], api_key=API_KEY, start_date="2005-01-01")
```
Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88]()

## Pattern 2: Market Research

Pattern 2 uses standalone modules that operate independently of the `Toolkit` class. These modules - `Discovery` and `Economics` - do not require ticker symbols at initialization.

### Discovery Module Pattern
The `Discovery` class is used for finding instruments, screening stocks, and retrieving market lists [examples/Finance Toolkit - 2. Discovery Module.ipynb:68-69]().

```python
discovery = Discovery(api_key=API_KEY)
stocks = discovery.get_stock_list()
```
Sources: [examples/Finance Toolkit - 2. Discovery Module.ipynb:86-94]()

### Economics Module Pattern
The `Economics` class provides macroeconomic indicators like GDP and Inflation for 60+ countries [examples/Finance Toolkit - 9. Economics Module.ipynb:69-95]().

```python
economics = Economics(start_date="2015-01-01")
gdp_growth = economics.get_gdp_growth()
```
Sources: [examples/Finance Toolkit - 9. Economics Module.ipynb:86-95]()

## Pattern 3: Bond Analysis

Pattern 3 focuses on fixed income analysis using the `FixedIncome` standalone module. It supports bond statistics calculations and market data retrieval from sources like ICE BofA and the Fed [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:65-66]().

**Fixed Income Interaction**
```mermaid
graph TD
    FI["FixedIncome(start_date)"]
    FI --> BondStats["collect_bond_statistics()"]
    FI --> Yields["get_ice_bofa_effective_yield()"]
    FI --> Duration["get_macaulay_duration()"]
```

Sources: [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:139-147](), [examples/Finance Toolkit - 0. README Examples.ipynb:183]()

## Pattern 4: Portfolio Management

Pattern 4 involves transaction-based analysis using the `Portfolio` class. It reads from a template (XLSX/CSV) and generates an internal `Toolkit` instance for weighted calculations [examples/Finance Toolkit - 11. Portfolio Module.ipynb:67-69]().

**Portfolio Data Requirements**
The template requires six specific columns: `Date`, `Identifier`, `Currency`, `Volume`, `Price`, and `Costs` [examples/Finance Toolkit - 11. Portfolio Module.ipynb:113-118]().

```python
portfolio = Portfolio(api_key=API_KEY, benchmark_ticker="^GSPC")
overview = portfolio.get_portfolio_overview(view='performance')
```
Sources: [examples/Finance Toolkit - 11. Portfolio Module.ipynb:103-138]()

## Pattern 5: Custom Analysis

Pattern 5 enables direct use of calculation functions with external data sources, bypassing the automatic acquisition layer. This is ideal for integrating with platforms like OpenBB or custom DataFrames. For implementation details, see [External Data Integration](#15.3).

**Custom Data Flow**
```mermaid
graph LR
    UserDF["User DataFrame"] --> Match["Format Match"]
    Match --> FTFunc["FinanceToolkit Function<br/>(Direct Call)"]
    FTFunc --> Result["Calculation Result"]
```

Sources: [examples/Finance Toolkit - Using External Datasets.ipynb]()

---

### Detailed Examples
- **[Getting Started Examples](#15.1)**: Basic setup, lazy loading, and caching.
- **[Advanced Module Usage](#15.2)**: Deep dives into Ratios, Models, Risk, and Technicals.
- **[External Data Integration](#15.3)**: Using custom DataFrames and external APIs.

---

# Page: Getting Started Examples

# Getting Started Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)

</details>



This document walks through the basic usage patterns of FinanceToolkit, focusing on initialization, historical data retrieval, and the lazy loading pattern that makes the toolkit efficient. These examples are based on the official getting started notebook and demonstrate the core workflow for company analysis.

## Installation and Setup

Install the FinanceToolkit using pip:

```bash
pip install financetoolkit -U
```

To access financial statement data, obtain an API key from FinancialModelingPrep (FMP). The free plan provides 250 requests per day and 5 years of historical data for US-listed companies. Premium plans provide up to 30+ years of data and support for quarterly statements.

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:19-40]()

## Basic Toolkit Initialization

The `Toolkit` class is the main entry point. Initialize it once with your target companies and configuration:

```python
from financetoolkit import Toolkit

API_KEY = "FINANCIAL_MODELING_PREP_API_KEY"

# Initialize with company tickers
companies = Toolkit(
    ["AAPL", "MSFT", "GOOGL", "AMZN"], 
    api_key=API_KEY, 
    start_date="2005-01-01"
)
```

Key initialization parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tickers` | List of ticker symbols | Required |
| `api_key` | FinancialModelingPrep API key | None |
| `start_date` | Beginning date for data collection | None |
| `end_date` | Ending date for data collection | Today |
| `quarterly` | Use quarterly instead of annual statements | False |
| `benchmark_ticker` | Ticker for benchmark comparison | "SPY" |
| `historic_source` | Data source ("FinancialModelingPrep" or "YahooFinance") | Auto-detected |

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:84-88](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-154]()

## Understanding Lazy Loading and Caching

**Critical concept**: FinanceToolkit uses lazy loading and automatic caching. Data is only fetched when you first request it, and subsequent requests return cached results.

### Natural Language to Code Space: Data Flow
The following diagram maps user actions to the internal mechanisms of the `Toolkit` class.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Toolkit as "Toolkit Instance ( financetoolkit.Toolkit )"
    participant Cache as "Internal Cache ( self._income_statement )"
    participant API as "FMP API ( FinancialModelingPrep )"
    
    Note over User,API: First Request (Data Not Cached)
    User->>Toolkit: companies.get_income_statement()
    Toolkit->>Cache: Check if _income_statement is None
    Cache-->>Toolkit: None
    Toolkit->>API: Fetch income statement data
    API-->>Toolkit: Return JSON/CSV data
    Toolkit->>Cache: Store in self._income_statement
    Toolkit-->>User: Return pandas.DataFrame
    
    Note over User,API: Second Request (Data Cached)
    User->>Toolkit: companies.get_income_statement()
    Toolkit->>Cache: Check if _income_statement is None
    Cache-->>Toolkit: Data exists
    Toolkit-->>User: Return cached DataFrame (No API call)
```

**Why this matters:**
- **Initialization is cheap**: Creating a `Toolkit` instance doesn't fetch any data.
- **API efficiency**: Data is fetched only once per statement type.
- **Rate limit friendly**: Minimizes API calls to stay within the 250/day free tier limit.
- **Performance**: Subsequent analysis operations (like ratios or models) use cached data instantly.

As noted in the getting started notebook: "Initializing only is required once. This is the case for any function so once you have obtained a balance sheet statement, it will be stored accordingly which means that requests to FinancialModelingPrep... are kept to a minimum."

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:67-68](), [examples/Finance Toolkit - 3. Ratios Module.ipynb:69-70]()

## Retrieving Historical Data

Historical price data supports multiple aggregation periods. The `period` parameter controls data granularity:

```python
# Get daily historical data (default)
historical_daily = companies.get_historical_data(period="daily")

# Get yearly aggregated data
historical_yearly = companies.get_historical_data(period="yearly")
```

Available periods: `"daily"`, `"weekly"`, `"monthly"`, `"quarterly"`, `"yearly"`.

The returned DataFrame contains a multi-level column structure including `Open`, `High`, `Low`, `Close`, `Volume`, and calculated fields like `Return` and `Cumulative Return`.

**Data source behavior:**
- If an `api_key` is provided, data is fetched from **FinancialModelingPrep** by default.
- Without an API key, data automatically falls back to **Yahoo Finance**.
- This behavior is controlled by the `historic_source` parameter.

### Diagram: Historical Data Retrieval Flow

```mermaid
flowchart TB
    Request["companies.get_historical_data(period='yearly')"]
    Request --> CheckCache{"Data in self._historical_data?"}
    
    CheckCache -->|Yes| ReturnCached["Return cached DataFrame"]
    CheckCache -->|No| CheckAPIKey{"API key provided?"}
    
    CheckAPIKey -->|Yes| FetchFMP["Fetch from FinancialModelingPrep"]
    CheckAPIKey -->|No| FetchYF["Fetch from Yahoo Finance"]
    
    FetchFMP --> Enrich["Enrich with calculated fields<br/>(Return, Volatility, etc.)"]
    FetchYF --> Enrich
    
    Enrich --> StoreCache["Store in self._historical_data"]
    StoreCache --> ReturnData["Return DataFrame"]
```

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:95-97](), [examples/Finance Toolkit - 0. README Examples.ipynb:194-196]()

## Calculating Financial Ratios

The `ratios` module provides 50+ financial ratios. Access them through the `ratios` property:

```python
# Get all profitability ratios at once
profitability_ratios = companies.ratios.collect_profitability_ratios()

# Get a specific ratio
gross_margin = companies.ratios.get_gross_margin()
```

**Naming Convention:**
- `collect_` methods: Return a collection of related ratios (e.g., all solvency ratios).
- `get_` methods: Return a specific single ratio.

### Natural Language to Code Space: Ratio Calculation
This diagram maps the high-level request to the specific modules and internal state used.

```mermaid
flowchart LR
    User["User Request"]
    Toolkit["Toolkit Instance"]
    Ratios["Ratios Property<br/>( financetoolkit.ratios )"]
    Statements["Cached Statements<br/>( self._income_statement, etc. )"]
    Calc["Calculation Logic"]
    
    User -->|calls| Ratios
    Ratios -->|checks| Statements
    Statements -->|if empty| API["API Fetch"]
    API --> Statements
    Statements -->|provides data to| Calc
    Calc -->|returns| Result["Multi-Ticker DataFrame"]
```

Sources: [examples/Finance Toolkit - 3. Ratios Module.ipynb:98-101](), [examples/Finance Toolkit - 0. README Examples.ipynb:162-163]()

## Complete Getting Started Workflow

Here is a complete example demonstrating the lazy loading pattern and basic analysis:

```python
from financetoolkit import Toolkit

# Step 1: Initialize (no API calls made yet)
companies = Toolkit(
    ["AAPL", "MSFT", "GOOGL", "AMZN"],
    api_key="YOUR_API_KEY",
    start_date="2005-01-01"
)

# Step 2: First data retrieval (API calls made, data cached)
historical_data = companies.get_historical_data(period="yearly")

# Step 3: Get financial statements (API calls made, data cached)
# Ratios module will trigger these if not already called
income_statement = companies.get_income_statement()

# Step 4: Calculate ratios (uses cached statements, no new API calls)
profitability = companies.ratios.collect_profitability_ratios()
liquidity = companies.ratios.collect_liquidity_ratios()
```

**Key observations:**
1. **Initialization is instant** - no data is fetched.
2. **First retrieval fetches and caches** the data for that type.
3. **Subsequent calls and ratio calculations** use cached data.
4. **Multiple tickers analyzed simultaneously** - results in multi-ticker DataFrames.

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:84-107](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-186]()

---

# Page: Advanced Module Usage

# Advanced Module Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document demonstrates advanced usage of each FinanceToolkit module through real examples from the toolkit's example notebooks. Each section explores the capabilities of a specific module, showing how to leverage its full functionality for sophisticated financial analysis. For basic usage and getting started, see [Getting Started Examples](15.1).

## Overview
The FinanceToolkit is built on a modular architecture where a central `Toolkit` controller orchestrates specialized modules for Ratios, Models, Options, Performance, Risk, Technicals, and Econometrics [README.md:20-22](). Each module is lazily loaded and shares a common data cache managed by the controller [examples/Finance Toolkit - 1. Getting Started.ipynb:67-67]().

## Ratios Module Advanced Usage

The Ratios module provides over 50 financial ratios across five categories. Advanced usage involves understanding the `collect_` vs `get_` pattern, customizing period calculations, and creating custom ratios.

### Ratios Module Function Pattern

```mermaid
flowchart TD
    A["Toolkit.ratios"] --> B["collect_ functions"]
    A --> C["get_ functions"]
    
    B --> B1["collect_profitability_ratios()"]
    B --> B2["collect_liquidity_ratios()"]
    B --> B3["collect_solvency_ratios()"]
    B --> B4["collect_valuation_ratios()"]
    B --> B5["collect_efficiency_ratios()"]
    B --> B6["collect_all_ratios()"]
    
    C --> C1["get_gross_margin()"]
    C --> C2["get_return_on_equity()"]
    C --> C3["get_price_earnings_ratio()"]
    C --> C4["get_debt_to_equity_ratio()"]
    C --> C5["50+ individual ratio functions"]
```
Sources: [examples/Finance Toolkit - 3. Ratios Module.ipynb:99-130]()

### Collecting All Ratios
The most comprehensive analysis uses `collect_all_ratios()` to retrieve all available ratios at once. This returns a multi-indexed DataFrame with all profitability, liquidity, solvency, valuation, and efficiency ratios for each company and time period [examples/Finance Toolkit - 3. Ratios Module.ipynb:132-152]().

### Period and Growth Customization
Ratios support extensive customization for period aggregation and growth calculations, including trailing twelve-month (TTM) data and custom lag periods [examples/Finance Toolkit - 3. Ratios Module.ipynb:99-119]().

## Models Module Advanced Usage

The Models module implements financial valuation and scoring models including DuPont analysis, DCF, WACC, and financial health scores like Altman Z-Score and Piotroski F-Score [examples/Finance Toolkit - 4. Models Module.ipynb:99-100]().

### Model Categories

```mermaid
flowchart TD
    A["Toolkit.models"] --> B["Decomposition Models"]
    A --> C["Valuation Models"]
    A --> D["Scoring Models"]
    
    B --> B1["get_dupont_analysis()"]
    B --> B2["get_extended_dupont_analysis()"]
    
    C --> C1["get_enterprise_value_breakdown()"]
    C --> C2["get_weighted_average_cost_of_capital()"]
    C --> C3["get_intrinsic_valuation()"]
    C --> C4["get_sustainable_growth_rate()"]
    
    D --> D1["get_altman_z_score()"]
    D --> D2["get_piotroski_score()"]
```
Sources: [examples/Finance Toolkit - 4. Models Module.ipynb:100-129]()

### Extended DuPont Analysis
The Extended DuPont Analysis breaks down Return on Equity (ROE) into five components: Tax Burden, Interest Burden, Operating Profit Margin, Asset Turnover, and Equity Multiplier [examples/Finance Toolkit - 4. Models Module.ipynb:130-145]().

## Options Module Advanced Usage

The Options module provides pricing models (Black-Scholes, Binomial), 18+ Greeks, and implied volatility extraction [examples/Finance Toolkit - 5. Options Module.ipynb:98-98]().

### Options Pricing and Greeks

```mermaid
flowchart TD
    A["Toolkit.options"] --> B["Pricing Models"]
    A --> C["Greeks Calculations"]
    A --> D["Volatility Analysis"]
    
    B --> B1["get_black_scholes_model()"]
    B --> B2["get_binomial_model()"]
    
    C --> C1["get_first_order_greeks()"]
    C --> C2["get_second_order_greeks()"]
    C --> C3["get_third_order_greeks()"]
    C --> C4["collect_all_greeks()"]
    
    D --> D1["get_implied_volatility()"]
```
Sources: [examples/Finance Toolkit - 5. Options Module.ipynb:124-132]()

### Greeks Tiers
The module calculates Greeks across three orders:
*   **First Order**: Delta, Vega, Theta, Rho.
*   **Second Order**: Gamma, Vanna, Charm, Vomma, etc.
*   **Third Order**: Color, Speed, Ultima, Zomma, etc. [examples/Finance Toolkit - 5. Options Module.ipynb:158-176]()

## Performance Module Advanced Usage

The Performance module calculates risk-adjusted metrics and factor models, including the Fama-French 5-factor model [examples/Finance Toolkit - 8. Performance Module.ipynb:99-127]().

### Factor and Return Analysis

```mermaid
flowchart TD
    A["Toolkit.performance"] --> B["Return Metrics"]
    A --> C["Risk-Adjusted Ratios"]
    A --> D["Factor Models"]
    
    B --> B1["get_alpha()"]
    B --> B2["get_beta()"]
    B --> B3["get_capital_asset_pricing_model()"]
    
    C --> C1["get_sharpe_ratio()"]
    C --> C2["get_sortino_ratio()"]
    C --> C3["get_treynor_ratio()"]
    
    D --> D1["get_fama_french_model()"]
    D --> D2["get_factor_asset_correlations()"]
```
Sources: [examples/Finance Toolkit - 8. Performance Module.ipynb:99-127]()

## Risk Module Advanced Usage

The Risk module provides downside risk measures and volatility forecasting. It supports multiple distribution assumptions for Value at Risk (VaR), including Gaussian, Student-t, and Laplace [examples/Finance Toolkit - 7. Risk Module.ipynb:122-143]().

### Risk Metrics

```mermaid
flowchart TD
    A["Toolkit.risk"] --> B["Value at Risk"]
    A --> C["Volatility Models"]
    A --> D["Drawdown Analysis"]
    
    B --> B1["get_value_at_risk()"]
    B --> B2["get_conditional_value_at_risk()"]
    B --> B3["get_entropic_value_at_risk()"]
    
    C --> C1["get_garch()"]
    C --> C2["get_exponential_weighted_moving_average()"]
    
    D --> D1["get_maximum_drawdown()"]
    D --> D2["get_ulcer_index()"]
```
Sources: [examples/Finance Toolkit - 7. Risk Module.ipynb:103-118]()

## Technicals Module Advanced Usage

The Technicals module provides 40+ indicators. It allows for bulk collection via `collect_all_indicators()` and supports complex indicators like the Ichimoku Cloud [examples/Finance Toolkit - 6. Technicals Module.ipynb:124-145]().

### Indicator Organization

```mermaid
flowchart TD
    A["Toolkit.technicals"] --> B["Momentum"]
    A --> C["Overlap"]
    A --> D["Volatility"]
    A --> E["Volume/Breadth"]
    
    B --> B1["get_relative_strength_index()"]
    B --> B2["get_moving_average_convergence_divergence()"]
    
    C --> C1["get_moving_average()"]
    C --> C2["get_ichimoku_cloud()"]
    
    D --> D1["get_bollinger_bands()"]
    D --> D2["get_average_true_range()"]
```
Sources: [examples/Finance Toolkit - 6. Technicals Module.ipynb:124-132]()

## Econometrics Module Advanced Usage

The Econometrics module (requiring `financetoolkit[econometrics]`) provides regression and time-series methods. It is used to investigate relationships between tickers, such as Apple's dependency on suppliers versus peers using OLS regression [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-68]().

### Econometrics Methods

```mermaid
flowchart TD
    A["Toolkit.econometrics"] --> B["Regression"]
    A --> C["Time Series"]
    A --> D["Causal Inference"]
    
    B --> B1["get_ols_regression()"]
    B --> B2["get_fama_macbeth_regression()"]
    
    C --> C1["get_unit_root_test()"]
    C --> C2["get_granger_causality()"]
    
    D --> D1["get_difference_in_differences()"]
```
Sources: [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-60]()

## Cross-Module Integration

The toolkit's architecture enables efficient cross-module analysis by sharing cached data. For example, `models.get_weighted_average_cost_of_capital()` automatically retrieves Beta from the `performance` module [examples/Finance Toolkit - 4. Models Module.ipynb:100-129]().

```mermaid
flowchart LR
    A["Toolkit"] --> B["_historical_data cache"]
    A --> C["_financial_statements cache"]
    
    B --> D["Risk"]
    B --> E["Performance"]
    B --> F["Technicals"]
    
    C --> G["Ratios"]
    C --> H["Models"]
    
    E -- "Beta" --> H
```
Sources: [examples/Finance Toolkit - 0. README Examples.ipynb:143-176]()

Sources:
- [README.md:20-22]()
- [examples/Finance Toolkit - 0. README Examples.ipynb:143-176]()
- [examples/Finance Toolkit - 1. Getting Started.ipynb:67-67]()
- [examples/Finance Toolkit - 3. Ratios Module.ipynb:99-152]()
- [examples/Finance Toolkit - 4. Models Module.ipynb:99-145]()
- [examples/Finance Toolkit - 5. Options Module.ipynb:98-176]()
- [examples/Finance Toolkit - 6. Technicals Module.ipynb:124-145]()
- [examples/Finance Toolkit - 7. Risk Module.ipynb:103-143]()
- [examples/Finance Toolkit - 8. Performance Module.ipynb:99-127]()
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb:60-68]()

---

# Page: External Data Integration

# External Data Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Finance Toolkit - Using External Datasets.ipynb](examples/Finance Toolkit - Using External Datasets.ipynb)
- [examples/external_datasets/GOOGL_balance.csv](examples/external_datasets/GOOGL_balance.csv)
- [examples/external_datasets/GOOGL_cash.csv](examples/external_datasets/GOOGL_cash.csv)
- [examples/external_datasets/GOOGL_income.csv](examples/external_datasets/GOOGL_income.csv)
- [examples/external_datasets/README.md](examples/external_datasets/README.md)
- [examples/external_datasets/TSLA_balance.csv](examples/external_datasets/TSLA_balance.csv)
- [examples/external_datasets/TSLA_cash.csv](examples/external_datasets/TSLA_cash.csv)
- [examples/external_datasets/TSLA_income.csv](examples/external_datasets/TSLA_income.csv)
- [examples/external_datasets/balance.csv](examples/external_datasets/balance.csv)
- [examples/external_datasets/cash.csv](examples/external_datasets/cash.csv)
- [examples/external_datasets/income.csv](examples/external_datasets/income.csv)

</details>



## Purpose and Scope

The FinanceToolkit is designed with a modular architecture that allows it to function as a standalone calculation engine, independent of its built-in data acquisition pipeline. This enables technical users to integrate data from any external source—such as OpenBB, Finance Database, local CSV files, or proprietary APIs—into the toolkit's analytical modules.

This page documents the implementation details for injecting custom datasets into the `Toolkit` controller and calling specific analytical functions directly.

---

## Integration Patterns

The toolkit supports three distinct patterns for external data integration, ranging from high-level controller management to low-level functional calls.

### 1. Custom DataFrame Injection
Users can initialize the `Toolkit` class by providing their own DataFrames via specific parameters. This allows the toolkit to use its internal `NormalizationModel` and `CacheModel` logic on external data.

**Key Parameters for Injection:**
*   `custom_historical_data`: For OHLCV and price-related metrics [examples/Finance Toolkit - Using External Datasets.ipynb:10-10]().
*   `custom_income_statement`: For profitability and valuation ratios [examples/Finance Toolkit - Using External Datasets.ipynb:10-10]().
*   `custom_balance_sheet_statement`: For liquidity and solvency metrics.
*   `custom_cash_flow_statement`: For cash flow analysis.

### 2. Direct Function Calls
Every analytical function (e.g., in `ratios`, `performance`, `risk`) is accessible as a standalone utility. This bypasses the `Toolkit` class entirely, requiring the user to provide raw pandas Series or DataFrames as arguments.

### 3. Ticker Discovery Integration
Using the `Discovery` module or the `financedatabase` library to generate ticker lists which are then passed to the `Toolkit` for automated fetching from supported providers (FMP/Yahoo Finance).

---

## Data Flow: External to Internal

The following diagram illustrates how external data is transformed and mapped to the internal `Toolkit` structure.

### Data Injection Pipeline

```mermaid
graph TD
    subgraph ExternalSources ["External Data Sources"]
        OBB["OpenBB Platform"]
        FinDB["Finance Database"]
        CSV["Local CSV/Excel"]
        YF["yfinance (External)"]
    end

    subgraph DataPrep ["Data Preparation (User Side)"]
        RawDF["pd.DataFrame"]
        Map["Column Mapping / Normalization"]
    end

    subgraph ToolkitEntities ["Toolkit Controller (financetoolkit.Toolkit)"]
        Init["Toolkit.__init__"]
        Norm["NormalizationModel"]
        Cache["CacheModel"]
    end

    subgraph AnalysisModules ["Analytical Modules"]
        Ratios["toolkit.ratios"]
        Models["toolkit.models"]
        Perf["toolkit.performance"]
    end

    OBB --> RawDF
    FinDB --> RawDF
    CSV --> RawDF
    YF --> RawDF

    RawDF --> Map
    Map --> Init
    
    Init -- "custom_income_statement" --> Norm
    Init -- "custom_historical_data" --> Norm
    
    Norm --> Cache
    Cache --> Ratios
    Cache --> Models
    Cache --> Perf
```

**Sources**: [examples/Finance Toolkit - Using External Datasets.ipynb:10-10](), [examples/external_datasets/README.md:1-1]().

---

## Implementation Details: Financial Statement Normalization

When using external fundamental data, the toolkit relies on a mapping system to identify line items across different providers. The `examples/external_datasets/` directory contains templates for this mapping.

### Mapping Schema
The toolkit expects specific naming conventions for fundamental data to calculate ratios correctly. If an external source uses different names (e.g., "Revenue" vs "Total Revenue"), a normalization file is used.

| Internal Key | Example Mapping (Generic) | Source File |
| :--- | :--- | :--- |
| `TotalRevenue` | Revenue | [examples/external_datasets/income.csv:2-2]() |
| `NetIncome` | Net Income | [examples/external_datasets/income.csv:27-27]() |
| `TotalAssets` | Total Assets | [examples/external_datasets/balance.csv:2-2]() |
| `FreeCashFlow` | Free Cash Flow | [examples/external_datasets/cash.csv:52-52]() |

### Code Example: Loading External CSVs
The toolkit can ingest data directly from CSVs formatted with dates as columns and line items as rows.

```python
import pandas as pd
from financetoolkit import Toolkit

# Load custom data
income = pd.read_csv('GOOGL_income.csv', index_col=0)
balance = pd.read_csv('GOOGL_balance.csv', index_col=0)
cash = pd.read_csv('GOOGL_cash.csv', index_col=0)

# Initialize Toolkit with custom fundamental data
toolkit = Toolkit(
    tickers=['GOOGL'],
    custom_income_statement=income,
    custom_balance_sheet_statement=balance,
    custom_cash_flow_statement=cash
)
```
**Sources**: [examples/Finance Toolkit - Using External Datasets.ipynb:27-30](), [examples/external_datasets/GOOGL_income.csv:1-48]().

---

## External Data Structures

### Historical Data Format
External price data must follow a MultiIndex structure if multiple tickers are used, or a standard DatetimeIndex for a single ticker.

**Required Columns:**
*   `Open`, `High`, `Low`, `Close`, `Adj Close`, `Volume` [examples/external_datasets/README.md:1-1]().

### Fundamental Data Format
Data should be structured with line items as the index and dates (ISO 8601 format) as columns.

**Example Structure (Income Statement):**
| | 2024-12-31 | 2023-12-31 |
| :--- | :--- | :--- |
| **EBITDA** | 1.539e+10 | 1.479e+10 |
| **InterestExpense** | 3.500e+08 | 1.560e+08 |

**Sources**: [examples/external_datasets/TSLA_income.csv:1-15](), [examples/external_datasets/GOOGL_balance.csv:1-10]().

---

## Technical Mapping Diagram

This diagram bridges the natural language concepts of "External Data" to the specific code entities in the `FinanceToolkit`.

```mermaid
graph LR
    subgraph NaturalLanguage ["Natural Language Space"]
        Source["External API / CSV"]
        MapFiles["Normalization Mappings"]
        Analysis["Financial Analysis"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        TK["class Toolkit"]
        CustomParam["custom_historical_data"]
        NormCSV["income.csv / balance.csv"]
        RatioMod["class Ratios"]
        PerfMod["class Performance"]
    end

    Source -- "injected into" --> CustomParam
    CustomParam -- "member of" --> TK
    MapFiles -- "represented by" --> NormCSV
    NormCSV -- "used by" --> TK
    TK -- "exposes" --> RatioMod
    TK -- "exposes" --> PerfMod
    Analysis -- "performed by" --> RatioMod
```

**Sources**: [examples/Finance Toolkit - Using External Datasets.ipynb:10-10](), [examples/external_datasets/income.csv:1-36](), [examples/external_datasets/balance.csv:1-74]().

---

## Integration with OpenBB and Finance Database

### OpenBB Integration
OpenBB data (via `.to_df()`) can be passed directly into the toolkit. The toolkit's `NormalizationModel` handles the alignment of OpenBB's standardized fundamental outputs to the toolkit's internal requirements.

### Finance Database Integration
The `financedatabase` library is typically used to filter for tickers based on sector, industry, or country. Once a list is generated, it is passed to the `Toolkit` for data retrieval or analysis of custom-loaded data for that specific cohort.

**Sources**: [examples/Finance Toolkit - Using External Datasets.ipynb:10-10](), [examples/external_datasets/README.md:1-1]().

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [medium.pdf](medium.pdf)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the FinanceToolkit development infrastructure, contribution workflow, and code quality standards. The FinanceToolkit supports multiple package managers (`poetry`, `uv`, `pip`), uses `hatchling` as its build backend, and enforces quality standards through pre-commit hooks and GitHub Actions CI/CD workflows.

This page is divided into four sub-sections:
- **[Development Setup](#16.1)**: Environment setup, pre-commit hooks, and linting tools.
- **[Testing Infrastructure](#16.2)**: Pytest framework, test data management, and API mocking.
- **[Package Management and CI/CD](#16.3)**: Multi-tool support, build system, and GitHub workflows.
- **[Project Structure and Architecture](#16.4)**: Controller-model pattern and module organization.

For end-user installation and usage, see [Installation and Setup](#1.1) and [Overview](#1).

## Package Manager Support

The FinanceToolkit supports multiple package management workflows, providing flexibility for different development environments.

**Package Management Options**

```mermaid
graph TB
    subgraph "Package Managers"
        Poetry["poetry.lock<br/>Poetry workflow"]
        UV["uv.lock<br/>UV workflow"]
        Pip["requirements.txt<br/>pip workflow"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>Project metadata<br/>Dependencies<br/>Tool configs"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>Build backend"]
        Wheel["wheel packages"]
        SDist["source distributions"]
    end
    
    PyProject --> Poetry
    PyProject --> UV
    PyProject --> Pip
    
    PyProject --> Hatchling
    Hatchling --> Wheel
    Hatchling --> SDist
    
    Poetry -.-> DevEnv["Development Environment"]
    UV -.-> DevEnv
    Pip -.-> DevEnv
```

| Package Manager | Installation Command | Lock File | Use Case |
|----------------|---------------------|-----------|----------|
| **Poetry** | `poetry install` | `poetry.lock` | Traditional dependency resolution |
| **UV** | `uv sync` | `uv.lock` | Fast alternative, current CI/CD standard |
| **pip** | `pip install -e .` | `requirements.txt` | Simple setup for lightweight environments |

The project uses `hatchling` as its build backend, configured in `pyproject.toml` [pyproject.toml:109-111](). Dependencies are split between core requirements and optional extras like `econometrics` and `mcp` [pyproject.toml:44-70]().

Sources: [pyproject.toml:103-111](), [uv.lock:1-17]()

## Development Dependencies

The FinanceToolkit defines a comprehensive `dev` dependency group for contributors, managed via `uv` or `poetry`.

**Key Development Tools**

| Category | Tool | Purpose |
|-----------|---------|---------|
| **Testing** | `pytest`, `pytest-cov`, `pytest-recording` | Core testing and coverage [pyproject.toml:82-88]() |
| **Formatting** | `black[jupyter]` | Code formatting for `.py` and `.ipynb` [pyproject.toml:84]() |
| **Linting** | `ruff` | Fast linting and import sorting [pyproject.toml:92]() |
| **Quality** | `codespell` | Spell checking across the codebase [pyproject.toml:85]() |
| **Notebooks** | `ipykernel`, `jupyter`, `nbconvert` | Example development and testing [pyproject.toml:83,97-98]() |

The `uv` package manager is configured to use the `dev` group by default [pyproject.toml:103-104]().

Sources: [pyproject.toml:81-101]()

## Code Quality Pipeline

The FinanceToolkit enforces strict code quality through `pyproject.toml` configurations and pre-commit hooks.

**Quality Tools and Configuration**

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        Black["black<br/>Auto-format code"]
        Ruff["ruff<br/>Fast linting"]
        Codespell["codespell<br/>Spell check"]
    end
    
    subgraph "CI/CD Workflows"
        UnitTests["unit_tests.yml<br/>pytest execution"]
        Linting["linting.yml<br/>General linting"]
    end
    
    subgraph "pyproject.toml"
        RuffConfig["tool.ruff<br/>Line length: 122<br/>Select rules: E,W,F,Q,S,UP,I,PD,SIM,PLC,PLE,PLR,PLW"]
        BlackConfig["tool.black<br/>Target: py313"]
        SpellConfig["tool.codespell<br/>Ignore words list"]
    end
    
    Black --> BlackConfig
    Ruff --> RuffConfig
    Codespell --> SpellConfig
    
    Linting --> UnitTests
```

**Tool Configurations**

| Section | Key Configuration | Line Reference |
|---------|------------------|----------------|
| `[tool.ruff]` | `line-length = 122`, Selects: E, W, F, Q, S, UP, I, PD, SIM, PLC, PLE, PLR, PLW | [pyproject.toml:125-142]() |
| `[tool.black]` | `target-version = ["py313"]` | [pyproject.toml:121-123]() |
| `[tool.codespell]` | `ignore-words-list = 'te,hsi,amplitud,nam,tha,plaform,ine,daa,pring,pezier,trough,zar'` | [pyproject.toml:179-181]() |

The `ruff` linter ignores specific rules to accommodate financial modeling complexities, such as `S107` (eval/exec risks) which is required for custom ratio functionality [pyproject.toml:144-158]().

Sources: [pyproject.toml:121-182](), [.pre-commit-config.yaml:1-42]()

## CI/CD Workflows

The FinanceToolkit uses GitHub Actions for continuous integration, testing across multiple Python versions.

**Workflow Details**

| Workflow | File | Python Versions | Key Commands |
|----------|------|----------------|--------------|
| **Unit Tests** | `unit_tests.yml` | 3.11, 3.12, 3.13, 3.14 | `uv sync --extra mcp`, `uv run pytest` |
| **General Linting** | `linting.yml` | 3.13 | `black --check`, `ruff check`, `codespell` |

The `unit_tests.yml` workflow uses a matrix strategy to ensure compatibility across Python 3.11 to 3.14 [ .github/workflows/unit_tests.yml:12-16](). It utilizes `uv` for fast dependency synchronization [ .github/workflows/unit_tests.yml:25-29]().

Sources: [.github/workflows/unit_tests.yml:1-32](), [.github/workflows/linting.yml:1-41]()

## Contribution Workflow

The FinanceToolkit follows a standard Model-Controller architecture. Contributors should identify where their changes fit within this structure.

**End-to-End Contribution Flow**

```mermaid
graph TB
    subgraph "Local Development"
        Fork["Fork Repository"]
        Clone["git clone"]
        Install["uv sync"]
        Branch["git checkout -b feature/contribution"]
        Code["Write Code (Model/Controller)"]
        PreCommit["Pre-commit Hooks"]
        LocalTest["uv run pytest"]
        Push["git push origin feature/contribution"]
    end
    
    subgraph "GitHub CI/CD"
        PR["Create Pull Request"]
        UnitTests["unit_tests.yml<br/>Py 3.11-3.14"]
        Linting["linting.yml<br/>black/ruff/codespell"]
    end
    
    Fork --> Clone
    Clone --> Install
    Install --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Push
    Push --> PR
    PR --> UnitTests
    PR --> Linting
```

**Architectural Guidance for Contributors**
- **_controller modules**: Orchestrate data flow (e.g., `Toolkit` class) [CONTRIBUTING.md:14]().
- **_model modules**: Handle data acquisition and raw calculations (e.g., `profitability_model.py`) [CONTRIBUTING.md:15]().
- **Separation of Concerns**: Models should work independently of controllers to maintain flexibility [CONTRIBUTING.md:37]().

Sources: [CONTRIBUTING.md:10-50](), [.github/workflows/unit_tests.yml:1-32]()

## Build System and Distribution

The FinanceToolkit uses `hatchling` as its build backend, producing both wheel and source distributions.

| Configuration | Value | Reference |
|--------------|-------|---------|
| Build Backend | `hatchling.build` | [pyproject.toml:111]() |
| Included Files | `financetoolkit/**` | [pyproject.toml:118]() |
| Version | `2.2.0` | [pyproject.toml:3]() |

The build process respects `.gitignore`, excluding artifacts like `cached/`, `__pycache__/`, and local environment folders while ensuring normalization CSVs and example datasets are preserved [ .gitignore:1-199]().

For details on setting up your environment, see **[Development Setup](#16.1)**.
For details on the testing suite, see **[Testing Infrastructure](#16.2)**.
For details on the build process, see **[Package Management and CI/CD](#16.3)**.
For details on the code organization, see **[Project Structure and Architecture](#16.4)**.

Sources: [pyproject.toml:1-120](), [.gitignore:1-198]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [medium.pdf](medium.pdf)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document explains how to configure a local development environment for contributing to the FinanceToolkit. It covers installation of development dependencies, configuration of pre-commit hooks, linting tools, and code quality standards.

---

## Prerequisites and Python Version Support

The FinanceToolkit requires Python 3.11 or higher, with support extending through Python 3.15. The project enforces this constraint in [pyproject.toml:43]() with `requires-python = ">=3.11, <3.16"`.

| Python Version | Support Status |
|----------------|----------------|
| 3.11 | ✓ Supported |
| 3.12 | ✓ Supported |
| 3.13 | ✓ Supported (CI Default) |
| 3.14 | ✓ Supported |
| 3.15 | ✓ Supported |

The GitHub Actions CI pipeline tests across versions 3.11 through 3.14 [.github/workflows/unit_tests.yml:16]().

**Core Runtime Dependencies:**
- `pandas>=3.0` - Core data manipulation [pyproject.toml:45]()
- `scikit-learn>=1.6` - Machine learning utilities [pyproject.toml:46]()
- `requests>=2.32` - HTTP client [pyproject.toml:47]()
- `yfinance` - Yahoo Finance data retrieval [pyproject.toml:48]()
- `pyyaml>=6.0` - Configuration and Portfolio management [pyproject.toml:53]()

Sources: [pyproject.toml:18-22](), [pyproject.toml:43-54]()

---

## Development Environment Setup

### Option 1: Using UV (Recommended)

The project natively supports `uv`, a high-performance Python package manager. The configuration in [pyproject.toml:103-104]() specifies that `dev` dependencies are installed by default.

```bash
# Install uv
pip install uv

# Clone the repository
git clone https://github.com/JerBouma/FinanceToolkit.git
cd FinanceToolkit

# Install dependencies and setup virtual environment
uv sync --extra mcp
```

### Option 2: Using Pip

For a minimal setup without specialized managers:

```bash
# Install runtime dependencies and extras
pip install -e ".[mcp,econometrics]"

# Install development group manually
pip install pytest>=8.3 black[jupyter]>=26.3.1 ruff>=0.13.2 codespell>=2.4
```

**Development Dependency Groups:**

| Tool | Purpose | Version |
|------|---------|---------|
| `pytest` | Test framework | >=8.3 [pyproject.toml:82]() |
| `black[jupyter]` | Code formatter | >=26.3.1 [pyproject.toml:84]() |
| `ruff` | Fast linter | >=0.13.2 [pyproject.toml:92]() |
| `codespell` | Spell checker | >=2.4 [pyproject.toml:85]() |
| `pytest-recording` | API mocking | >=0.13 [pyproject.toml:87]() |

Sources: [pyproject.toml:80-101]()

---

## Pre-Commit Hook Configuration

Pre-commit hooks enforce quality standards locally before code is committed to the repository.

### Hook Pipeline Architecture

The pipeline executes a sequence of checks defined in [.pre-commit-config.yaml]().

```mermaid
graph TD
    Commit["git commit"] --> YAML["check-yaml<br/>Validate YAML syntax"]
    YAML --> EOF["end-of-file-fixer<br/>Ensure newline at EOF"]
    EOF --> Trailing["trailing-whitespace<br/>Remove trailing spaces"]
    Trailing --> Merge["check-merge-conflict<br/>Detect conflict markers"]
    Merge --> Key["detect-private-key<br/>Security check"]
    Key --> Black["black<br/>Format Python code"]
    Black --> Ruff["ruff<br/>Lint with auto-fix"]
    Ruff --> Codespell["codespell<br/>Check spelling"]
    Codespell --> Success{All<br/>Passed?}
    Success -->|Yes| Allow["Commit Allowed"]
    Success -->|No| Block["Commit Blocked<br/>Fix issues and retry"]
```

### Hook Definitions

1.  **Standard Hooks**: Includes `check-yaml`, `end-of-file-fixer` (excluding markdown/svg), and `detect-private-key` [.pre-commit-config.yaml:2-11]().
2.  **Black**: Formats Python code using `pyproject.toml` configuration [.pre-commit-config.yaml:14-20]().
3.  **Ruff**: Executes `ruff check` with auto-fix capabilities [.pre-commit-config.yaml:23-29]().
4.  **Codespell**: Checks for common typos, explicitly using the `pyproject.toml` configuration [.pre-commit-config.yaml:32-42]().

Sources: [.pre-commit-config.yaml:1-42]()

---

## Code Quality Standards

### Ruff Configuration

Ruff serves as the primary linting engine. The project uses a generous **122-character** line length [pyproject.toml:126]().

**Enabled Rules [pyproject.toml:127-142]():**
- `E`/`W`: pycodestyle errors and warnings.
- `F`: Pyflakes (logic errors).
- `S`: Bandit (security checks).
- `I`: Isort (import organization).
- `PD`: Pandas-specific linting.
- `PL`: Pylint-style complexity checks.

**Explicitly Ignored Rules [pyproject.toml:144-158]():**
- `S107`: Allows `eval()`/`exec()` (necessary for custom ratio formulas).
- `PLR0913`: Allows functions with many arguments (common in financial modeling).
- `S101`: Allows `assert` statements (used extensively in tests).

### Black Configuration

Black is configured to target Python 3.13 [pyproject.toml:123](). It handles both standard `.py` files and Jupyter notebooks (`[jupyter]` extra).

### Codespell Configuration

To avoid false positives on financial tickers and technical jargon, the project maintains an ignore list including `hsi`, `zar`, `amplitud`, and `pezier` [pyproject.toml:180]().

Sources: [pyproject.toml:121-182]()

---

## CI/CD Quality Gates

The project utilizes GitHub Actions to ensure code quality across environments.

### Workflow Integration

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request<br/>(open, sync, edit)"]
        Push["Push to<br/>main/develop"]
    end
    
    subgraph "Unit Tests Job"
        UT1["Setup Python 3.11-3.14"]
        UT2["Install uv"]
        UT3["uv sync --extra mcp"]
        UT4["uv run pytest"]
        
        UT1 --> UT2 --> UT3 --> UT4
    end
    
    subgraph "Linting Job"
        L1["Setup Python 3.13"]
        L2["Install uv"]
        L3["uv sync"]
        L4["black --check"]
        L5["ruff check"]
        L6["codespell"]
        
        L1 --> L2 --> L3 --> L4 --> L5 --> L6
    end
    
    PR --> UT1
    PR --> L1
    Push --> UT1
    Push --> L1
```

**1. General Linting**: Runs Black, Ruff, and Codespell on Python 3.13 [.github/workflows/linting.yml:12-33](). It also includes a Markdown linting step using Docker [.github/workflows/linting.yml:34-41]().

**2. Unit Tests**: Executes the test suite across a matrix of Python versions (3.11, 3.12, 3.13, 3.14) using `uv` for dependency management [.github/workflows/unit_tests.yml:12-32]().

Sources: [.github/workflows/unit_tests.yml:1-32](), [.github/workflows/linting.yml:1-41]()

---

## Contribution Workflow

1.  **Environment**: Initialize using `uv sync --extra mcp` [pyproject.toml:103-104]().
2.  **Hooks**: Install pre-commit hooks via `pre-commit install` [.pre-commit-config.yaml:1]().
3.  **Implementation**: Follow the MVC pattern. Place calculation logic in `_model.py` files and orchestration in `_controller.py` files [CONTRIBUTING.md:12-15]().
4.  **Verification**:
    *   Run formatter: `uv run black .`
    *   Run linter: `uv run ruff check . --fix`
    *   Run tests: `uv run pytest` [.github/workflows/unit_tests.yml:32]()

Sources: [CONTRIBUTING.md:10-50](), [pyproject.toml:72-75]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [medium.pdf](medium.pdf)
- [tests/cache/test_cache_resilience.py](tests/cache/test_cache_resilience.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixedincome/test_fixedincome_controller.py](tests/fixedincome/test_fixedincome_controller.py)
- [tests/test_recorder.py](tests/test_recorder.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the FinanceToolkit codebase, including the testing framework, test data management, API mocking strategies, and continuous integration setup. The testing system ensures reliability across 150+ financial functions while managing external API dependencies and data validation.

For information about development setup and pre-commit hooks, see [Development Setup](16.1). For CI/CD pipeline configuration and package management, see [Package Management and CI/CD](16.3).

---

## Testing Framework Overview

The FinanceToolkit uses **pytest** as its primary testing framework with several specialized plugins to handle financial data validation and API interaction testing.

### Core Testing Dependencies

The testing infrastructure relies on several specialized tools to manage timeouts and API recording.

| Package | Purpose |
|---------|---------|
| `pytest` | Core testing framework |
| `pytest-recording` | API response recording/replay (VCR.py integration) |
| `pytest-timeout` | Enforcement of test execution limits (e.g., 60s in CI) [[.github/workflows/unit_tests.yml:32]()] |

### pytest Configuration

The toolkit uses a custom recording infrastructure defined in `tests/conftest.py` to handle the comparison of financial DataFrames and series, which often suffer from floating-point drift across different operating systems and BLAS/LAPACK implementations [[tests/conftest.py:19-26]()].

**Sources:** [[.github/workflows/unit_tests.yml:31-32]()], [[tests/conftest.py:1-26]()]

---

## Test Data Management Strategy

The testing infrastructure employs a dual-format approach for managing test data: **pickle files** for input datasets and **CSV files** for expected outputs.

### Input Data Format: Pickle and CSV Files
Test input data is stored in the `tests/datasets/` directory. While historical data is often stored as pickles to preserve types, specific normalization files and example datasets are stored as CSVs and Excel files [[.gitignore:10-21]()].

### Output Data Format: CSV Comparison Logic
Expected test outputs are stored as CSV files. Because financial calculations involve complex floating-point operations, the `Record` class in `tests/conftest.py` implements specialized comparison logic to allow for "drift" in the last decimal places.

```mermaid
graph TB
    subgraph "Data Comparison Flow"
        Captured["Captured Result (Live)"]
        Recorded["Recorded CSV (Stored)"]
        
        Compare["Record._csv_strings_approx_equal"]
        
        NumCheck["Record._numbers_approx_equal"]
        FloatCheck["math.isclose (rel_tol=1e-5)"]
        
        Captured --> Compare
        Recorded --> Compare
        Compare --> NumCheck
        NumCheck --> FloatCheck
    end
```

### Numerical Tolerance Implementation
The toolkit handles floating-point noise through `Record._numbers_approx_equal`, which uses a relative tolerance of `1e-5` for CSV comparisons [[tests/conftest.py:85-97]()]. This is specifically designed to handle iterative solvers like GARCH or ARIMA that might land on slightly different optima depending on the platform [[tests/conftest.py:93-97]()].

**Sources:** [[tests/conftest.py:51-115]()], [[tests/test_recorder.py:16-31]()], [[.gitignore:10-21]()]

---

## API Mocking and Recording

The toolkit uses a custom `LiveRecorder` and `Record` system to manage API interactions and result verification.

### The Recorder Fixture
Tests use a `recorder` fixture that wraps the capture logic. For example, in fixed income testing:

```python
def test_collect_bond_statistics(recorder, fixedincome_module):
    recorder.capture(fixedincome_module.collect_bond_statistics())
```
*Source: [[tests/fixedincome/test_fixedincome_controller.py:23-24]()*

### Implementation of Capture Logic
The `Record.extract_string` method handles the conversion of various data types into a format suitable for comparison [[tests/conftest.py:141-156]()]:
- **DataFrames/Series**: Converted to CSV with `utf-8` encoding and `\n` line terminators [[tests/conftest.py:144-149]()].
- **JSON Types**: Converted using `json.dumps` [[tests/conftest.py:150-151]()].
- **Strings**: Compared directly [[tests/conftest.py:142-143]()].

**Sources:** [[tests/conftest.py:141-156]()], [[tests/fixedincome/test_fixedincome_controller.py:12-24]()]

---

## Cache Resilience Testing

A critical part of the infrastructure is ensuring that the caching layer (SQLite-based) does not break the toolkit if the environment is restricted.

### Resilience Scenarios
Tests in `tests/cache/test_cache_resilience.py` verify that:
1. **Corrupt Databases**: If a cache file is not a valid SQLite DB, the toolkit continues without caching rather than crashing [[tests/cache/test_cache_resilience.py:31-44]()].
2. **Read-Only Environments**: If the cache directory is not writable (e.g., `chmod 0o500`), the system degrades gracefully [[tests/cache/test_cache_resilience.py:76-87]()].
3. **Concurrent Access**: Multiple threads writing to the cache simultaneously do not cause corruption [[tests/cache/test_cache_resilience.py:137-161]()].

```mermaid
graph LR
    subgraph "Cache Logic Space (financetoolkit/cache/)"
        Controller["cache_controller.Cache"]
        Store["Cache.store()"]
        Plan["Cache.plan()"]
    end

    subgraph "Test Entity Space (tests/cache/)"
        ResilienceTest["test_cache_resilience.py"]
        CorruptTest["test_a_corrupt_database_does_not_break_the_caller"]
        ThreadTest["test_concurrent_writers_do_not_corrupt_the_cache"]
        
        ResilienceTest --> CorruptTest
        ResilienceTest --> ThreadTest
        CorruptTest -- calls --> Controller
        ThreadTest -- calls --> Store
    end
```

**Sources:** [[tests/cache/test_cache_resilience.py:31-161]()]

---

## Continuous Integration (CI)

The project uses GitHub Actions to enforce testing and quality standards across multiple Python versions.

### Unit Testing Workflow
The `unit_tests.yml` workflow runs on every pull request and push to `main` or `develop` [[.github/workflows/unit_tests.yml:3-10]()].
- **Python Matrix**: Tests run on Python 3.11, 3.12, 3.13, and 3.14 [[.github/workflows/unit_tests.yml:16]()].
- **Tooling**: Uses `uv` for fast dependency synchronization [[.github/workflows/unit_tests.yml:25-29]()].
- **Execution**: Runs `pytest` with a 60-second timeout per test [[.github/workflows/unit_tests.yml:32]()].

### Linting and Quality Control
The `linting.yml` workflow ensures code style consistency [[.github/workflows/linting.yml:1-32]()]:
- **Black**: Code formatting check [[.github/workflows/linting.yml:30]()].
- **Ruff**: Linting and code smell detection [[.github/workflows/linting.yml:31]()].
- **Codespell**: Spelling verification across the codebase [[.github/workflows/linting.yml:32]()].
- **Markdown Link Check**: Validates links in documentation using a dedicated Docker action [[.github/workflows/linting.yml:34-41]()].

**Sources:** [[.github/workflows/unit_tests.yml:1-32]()], [[.github/workflows/linting.yml:1-41]()]

---

## Summary of Testing Utilities

| Function/Class | File | Description |
|--- |--- |--- |
| `Record._csv_strings_approx_equal` | `tests/conftest.py` | Core logic for comparing CSV outputs with float tolerance [[tests/conftest.py:117-138]()]. |
| `Record._numbers_approx_equal` | `tests/conftest.py` | Compares two numeric strings allowing for drift in the last stored digit [[tests/conftest.py:85-114]()]. |
| `cache_controller.Cache` | `financetoolkit/cache/` | The target of resilience tests; handles SQLite storage [[tests/cache/test_cache_resilience.py:10-11]()]. |
| `uv run pytest` | `.github/workflows/unit_tests.yml` | The command used in CI to execute the suite [[.github/workflows/unit_tests.yml:32]()]. |

**Sources:** [[tests/conftest.py:85-138]()], [[tests/cache/test_cache_resilience.py:10-11]()], [[.github/workflows/unit_tests.yml:32]()]

---

# Page: Package Management and CI/CD

# Package Management and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [medium.pdf](medium.pdf)

</details>



## Purpose and Scope

This document describes the package management infrastructure and CI/CD pipelines for the FinanceToolkit project. It covers the multi-tool package management approach supporting Poetry, UV, and pip, the Hatchling build system configuration, GitHub Actions workflows for testing and linting, Docker deployment for the MCP server, and the automated release process to PyPI.

For information about development environment setup and pre-commit hooks, see [Development Setup](#16.1). For testing infrastructure and test data management, see [Testing Infrastructure](#16.2).

---

## Package Management Architecture

FinanceToolkit supports three package management tools to accommodate different developer preferences and workflows. The configuration is centralized in `pyproject.toml` following PEP 621 standards.

### Package Manager Support Matrix

| Tool | Lock File | Use Case | Installation Command |
|------|-----------|----------|---------------------|
| **Poetry** | `poetry.lock` | Traditional Python packaging, comprehensive dependency resolution | `poetry install` |
| **UV** | `uv.lock` | Fast Rust-based package manager, modern alternative | `uv sync` |
| **pip** | `requirements.txt` | Simple installation, CI/CD environments | `pip install -e .` |

The project metadata and dependencies are defined once in `pyproject.toml`, and each tool can consume this configuration directly.

### Dependency Configuration

```mermaid
graph TB
    subgraph "pyproject.toml"
        ProjectMeta["[project]<br/>name, version, description<br/>authors, license, readme"]
        CoreDeps["[dependencies]<br/>pandas>=2.2<br/>scikit-learn>=1.6<br/>requests>=2.32<br/>yfinance<br/>openpyxl>=3.1<br/>tqdm>=4.67"]
        DevDeps["[dependency-groups]<br/>dev group<br/>pytest, pylint, black<br/>ruff, mypy, codespell<br/>pytest-cov, pytest-recording"]
        OptionalDeps["[project.optional-dependencies]<br/>mcp = ['mcp>=1.2.0', 'fastmcp>=0.4.1']"]
    end
    
    subgraph "Build System"
        BuildReq["[build-system]<br/>requires=['hatchling']<br/>build-backend='hatchling.build'"]
        HatchWheel["[tool.hatch.build.targets.wheel]<br/>packages=['financetoolkit']"]
    end
    
    subgraph "Tool Integrations"
        UV["[tool.uv]<br/>default-groups=['dev']"]
        Ruff["[tool.ruff]<br/>line-length=122<br/>lint.select/ignore"]
        Pylint["[tool.pylint]<br/>max-line-length=122<br/>disable rules"]
    end
    
    ProjectMeta --> Poetry["poetry install"]
    ProjectMeta --> UVTool["uv sync"]
    ProjectMeta --> Pip["pip install"]
    
    CoreDeps --> Poetry
    CoreDeps --> UVTool
    CoreDeps --> Pip
    
    DevDeps --> Poetry
    DevDeps --> UVTool
    
    OptionalDeps --> UVTool
    
    BuildReq --> Poetry
    BuildReq --> UVTool
    BuildReq --> Pip
```

**Sources:** [pyproject.toml:1-127]()

### Core and Optional Dependencies

The project requires Python 3.10-3.14 and maintains minimal core dependencies [pyproject.toml:42-50]():

- **pandas>=2.2**: DataFrame operations and time series analysis.
- **scikit-learn>=1.6**: Statistical models and machine learning utilities.
- **requests>=2.32**: HTTP client for API calls.
- **yfinance**: Yahoo Finance data provider.
- **openpyxl>=3.1**: Excel file support for Portfolio module.
- **tqdm>=4.67**: Progress bars for data fetching operations.

**Optional MCP Support:** [pyproject.toml:132-136]()
The Model Context Protocol (MCP) server functionality is optional and can be installed via the `mcp` extra:
- `mcp>=1.2.0`
- `fastmcp>=0.4.1`
- `uvicorn>=0.34.0`
- `starlette>=0.45.0`

### Development Dependencies

Development dependencies are organized as a dependency group [pyproject.toml:52-67](), automatically installed by UV via `default-groups = ["dev"]` [pyproject.toml:69-70]():

| Category | Tools | Purpose |
|----------|-------|---------|
| **Testing** | `pytest>=8.3`, `pytest-mock>=3.14`, `pytest-recording>=0.13`, `pytest-cov>=6.1`, `pytest-timeout>=2.3` | Test execution, mocking, API recording, coverage analysis |
| **Linting** | `black[jupyter]>=25.1`, `ruff>=0.11`, `pylint>=3.3`, `codespell>=2.4` | Code formatting, linting, spell checking |
| **Type Checking** | `mypy>=1.15`, `types-pyyaml>=6.0`, `types-requests>=2.32` | Static type analysis and stub files |

---

## Build System: Hatchling

The project uses **Hatchling** as its PEP 517 build backend [pyproject.toml:72-74](). Hatchling automatically discovers the `financetoolkit` package.

### Build Configuration

The wheel target explicitly includes the `financetoolkit` package [pyproject.toml:76-77](), while the source distribution includes all Python files and relevant documentation [pyproject.toml:79-82]().

### Building Packages

```bash
# Using UV (Recommended)
uv build

# Using Poetry
poetry build
```

All commands produce wheel (`.whl`) and source distribution (`.tar.gz`) artifacts in the `dist/` directory.

---

## CI/CD Pipeline Architecture

The project employs two GitHub Actions workflows to enforce code quality across multiple Python versions (3.11 through 3.14).

### Unit Tests Workflow

The unit tests workflow [.github/workflows/unit_tests.yml:1-32]() ensures functionality remains operational across supported Python versions.

**Workflow Configuration:**
- **Name:** `Run Unit Tests`
- **Triggers:** Pull requests (opened, synchronize, edited), pushes to `main`/`develop` [.github/workflows/unit_tests.yml:3-9]()
- **Matrix:** `python-version: ["3.11", "3.12", "3.13", "3.14"]` [.github/workflows/unit_tests.yml:16]()

**Execution Flow:**
1. **Setup:** Uses `astral-sh/setup-uv@v5` for high-speed dependency resolution [.github/workflows/unit_tests.yml:25-26]().
2. **Install:** `uv sync --extra mcp` installs core, dev, and optional MCP dependencies [.github/workflows/unit_tests.yml:29]().
3. **Test:** `uv run pytest --timeout=60` executes the suite with a 60-second timeout per test [.github/workflows/unit_tests.yml:32]().

### Linting Workflow

The linting workflow [.github/workflows/linting.yml:1-41]() enforces code style and quality standards.

**Jobs:**
1. **Code Linting:** Uses Python 3.13 to run `black`, `ruff`, and `codespell` [.github/workflows/linting.yml:19-32]().
2. **Markdown Linting:** Uses a Docker container `avtodev/markdown-lint:v1` to validate documentation [.github/workflows/linting.yml:34-41]().

**Sources:** [.github/workflows/unit_tests.yml:1-32](), [.github/workflows/linting.yml:1-41]()

---

## Docker Deployment

FinanceToolkit provides a `Dockerfile` and `docker-compose.yml` specifically for deploying the MCP (Model Context Protocol) server.

### Container Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        PythonBase["python:3.12-slim"]
        UVInstall["pip install uv"]
        UVSync["uv sync --extra mcp --no-dev"]
        MCPRun["CMD: uv run financetoolkit-mcp"]
    end
    
    subgraph "Environment"
        EnvVar["MCP_TRANSPORT=streamable-http<br/>MCP_PORT=8000"]
        Secret["FT_MCP_SECRET_KEY"]
    end
    
    subgraph "Persistence"
        Volume["ft_cache -> /root/.config/financetoolkit"]
    end
    
    PythonBase --> UVInstall
    UVInstall --> UVSync
    UVSync --> MCPRun
    EnvVar --> MCPRun
    Secret --> MCPRun
    Volume -.-> MCPRun
```

**Sources:** [Dockerfile:1-27](), [docker-compose.yml:1-28]()

### Deployment Configuration
- **Base Image:** `python:3.12-slim` [Dockerfile:7]()
- **Healthcheck:** Validates the `/health` endpoint every 30 seconds using `urllib.request` [Dockerfile:24-25](), [docker-compose.yml:20-25]().
- **Volumes:** Persists financial data cache in `ft_cache` to avoid redundant API calls across container restarts [docker-compose.yml:18-19]().
- **Transport:** Defaults to `streamable-http` for the MCP server [Dockerfile:18]().

---

## Release Process

The release process leverages the build system and package management tools to distribute new versions to PyPI.

### Version Management

Version numbers follow semantic versioning and are declared in `pyproject.toml` [pyproject.toml:3]().

### Build and Publish Workflow

```mermaid
graph LR
    subgraph "Step 1: Preparation"
        Ver["Update version in pyproject.toml"]
        Tag["git tag vX.X.X"]
    end
    
    subgraph "Step 2: Build"
        UVBuild["uv build"]
        Dist["dist/*.whl & dist/*.tar.gz"]
    end
    
    subgraph "Step 3: CI/CD"
        GHA["GitHub Actions Tests<br/>Python 3.11-3.14"]
    end
    
    subgraph "Step 4: Publish"
        PyPI["uv publish / poetry publish"]
    end
    
    Ver --> Tag
    Tag --> UVBuild
    UVBuild --> Dist
    Dist --> GHA
    GHA --> PyPI
```

**Sources:** [pyproject.toml:1-127](), [.github/workflows/unit_tests.yml:1-32]()

### Package Metadata

The published package includes comprehensive metadata [pyproject.toml:1-41]():
- **License:** MIT [pyproject.toml:5]()
- **Keywords:** `finance`, `investing`, `ratios`, `options`, `technical-analysis`, `mcp`, `econometrics` [pyproject.toml:23-41]().
- **Classifiers:** `Development Status :: 5 - Production/Stable`, `Intended Audience :: Financial and Insurance Industry` [pyproject.toml:13-16]().

---

## Summary of Quality Gates

| Tool | Trigger | Purpose |
|------|---------|---------|
| **Pytest** | PR/Push | Functional correctness across Python 3.11-3.14 [.github/workflows/unit_tests.yml:32]() |
| **Black** | PR/Push | Code formatting check [.github/workflows/linting.yml:30]() |
| **Ruff** | PR/Push | Linting and import sorting [.github/workflows/linting.yml:31]() |
| **Codespell** | PR/Push | Typo detection in source and docs [.github/workflows/linting.yml:32]() |
| **Markdown-lint** | PR/Push | Documentation link and format check [.github/workflows/linting.yml:41]() |
| **Docker Healthcheck** | Runtime | Server availability monitoring [Dockerfile:24-25]() |

**Sources:** [pyproject.toml:1-127](), [.github/workflows/unit_tests.yml:1-32](), [.github/workflows/linting.yml:1-41](), [Dockerfile:1-27]()

---

# Page: Project Structure and Architecture

# Project Structure and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/cache/__init__.py](financetoolkit/cache/__init__.py)
- [financetoolkit/cache/cache_controller.py](financetoolkit/cache/cache_controller.py)
- [financetoolkit/cache/coverage_model.py](financetoolkit/cache/coverage_model.py)
- [financetoolkit/cache/frame_model.py](financetoolkit/cache/frame_model.py)
- [financetoolkit/cache/policy_model.py](financetoolkit/cache/policy_model.py)
- [financetoolkit/cache/request_model.py](financetoolkit/cache/request_model.py)
- [financetoolkit/cache/serialization_model.py](financetoolkit/cache/serialization_model.py)
- [financetoolkit/cache/sqlite_model.py](financetoolkit/cache/sqlite_model.py)
- [financetoolkit/cache/ticker_model.py](financetoolkit/cache/ticker_model.py)
- [financetoolkit/mcp_server/inspection_controller.py](financetoolkit/mcp_server/inspection_controller.py)
- [financetoolkit/utilities/dataframe_model.py](financetoolkit/utilities/dataframe_model.py)
- [financetoolkit/utilities/error_model.py](financetoolkit/utilities/error_model.py)
- [financetoolkit/utilities/logger_model.py](financetoolkit/utilities/logger_model.py)
- [financetoolkit/utilities/statistics_model.py](financetoolkit/utilities/statistics_model.py)
- [tests/cache/test_cache_controller.py](tests/cache/test_cache_controller.py)
- [tests/cache/test_cache_removal.py](tests/cache/test_cache_removal.py)
- [tests/cache/test_historical_caching.py](tests/cache/test_historical_caching.py)
- [tests/cache/test_other_sources_caching.py](tests/cache/test_other_sources_caching.py)
- [tests/csv/test_toolkit_controller/test_toolkit_balance.csv](tests/csv/test_toolkit_controller/test_toolkit_balance.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_1.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv](tests/csv/test_toolkit_controller/test_toolkit_balance_2.csv)
- [tests/csv/test_toolkit_controller/test_toolkit_models_1.csv](tests/csv/test_toolkit_controller/test_toolkit_models_1.csv)

</details>



This document describes the organizational structure and architectural patterns used in the FinanceToolkit codebase. It explains the Controller-Model pattern, the module hierarchy, the helper and utility layers, and the design rationale behind the separation of concerns.

## Architectural Pattern: Controller-Model Separation

The FinanceToolkit follows a simplified Model-View-Controller (MVC) pattern, specifically implementing only the Controller and Model layers. This pattern enforces a clear separation between orchestration logic (Controllers) and data processing/calculation logic (Models).

### Controller-Model Pattern

```mermaid
graph TB
    User["User"]
    
    subgraph "Controller Layer"
        TC["Toolkit<br/>(toolkit_controller.py)"]
        RC["Ratios<br/>(ratios_controller.py)"]
        MC["Models<br/>(models_controller.py)"]
        OC["Options<br/>(options_controller.py)"]
        PC["Performance<br/>(performance_controller.py)"]
        RKC["Risk<br/>(risk_controller.py)"]
        TCC["Technicals<br/>(technicals_controller.py)"]
        EC["Economics<br/>(economics_controller.py)"]
        FIC["FixedIncome<br/>(fixedincome_controller.py)"]
        POC["Portfolio<br/>(portfolio_controller.py)"]
    end
    
    subgraph "Model Layer"
        FM["fundamentals_model.py"]
        HM["historical_model.py"]
        FMPM["fmp_model.py"]
        YFM["yfinance_model.py"]
        NM["normalization_model.py"]
        PM["profitability_model.py"]
        LM["liquidity_model.py"]
        SM["solvency_model.py"]
        EM["efficiency_model.py"]
        VM["valuation_model.py"]
    end
    
    User --> TC
    TC --> RC
    TC --> MC
    TC --> OC
    TC --> PC
    TC --> RKC
    TC --> TCC
    
    TC --> FM
    TC --> HM
    TC --> NM
    
    RC --> PM
    RC --> LM
    RC --> SM
    RC --> EM
    RC --> VM
    
    FM --> FMPM
    FM --> YFM
    HM --> FMPM
    HM --> YFM
```

**Sources:** [financetoolkit/toolkit_controller.py:1-100](), [CONTRIBUTING.md:10-50]()

### Responsibilities

**Controller Layer** ([financetoolkit/toolkit_controller.py:70-564]()):
- Initialize with user parameters (tickers, dates, API keys).
- Orchestrate data collection from multiple sources.
- Manage caching and state via `Cache` and `SQLiteBackend` ([financetoolkit/cache/cache_controller.py:206-250](), [financetoolkit/cache/sqlite_model.py:77-100]()).
- Expose properties that lazily initialize specialized controllers.
- Handle user-facing configuration and settings.

**Model Layer** (various `*_model.py` files):
- Implement pure calculation functions.
- Perform data transformations and normalizations ([financetoolkit/utilities/statistics_model.py:80-150]()).
- Execute API calls and data retrieval.
- Apply mathematical formulas and financial metrics.
- Operate independently without controller dependencies.

## Directory Structure

The project follows a hierarchical module structure where each major functional area has its own directory:

```mermaid
graph TB
    Root["financetoolkit/"]
    
    Root --> TC["toolkit_controller.py"]
    Root --> Helpers["helpers.py"]
    Root --> Fund["fundamentals_model.py"]
    Root --> Hist["historical_model.py"]
    Root --> Norm["normalization_model.py"]
    Root --> FMP["fmp_model.py"]
    Root --> YF["yfinance_model.py"]
    Root --> Curr["currencies_model.py"]
    
    Root --> RatiosDir["ratios/"]
    Root --> ModelsDir["models/"]
    Root --> OptionsDir["options/"]
    Root --> PerfDir["performance/"]
    Root --> RiskDir["risk/"]
    Root --> TechDir["technicals/"]
    Root --> EconDir["economics/"]
    Root --> FixedDir["fixedincome/"]
    Root --> PortDir["portfolio/"]
    Root --> UtilDir["utilities/"]
    Root --> NormDir["normalization/"]
    Root --> CacheDir["cache/"]
    
    RatiosDir --> RC["ratios_controller.py"]
    RatiosDir --> RM["profitability_model.py<br/>liquidity_model.py<br/>solvency_model.py<br/>efficiency_model.py<br/>valuation_model.py"]
    
    CacheDir --> CC["cache_controller.py"]
    CacheDir --> SQL["sqlite_model.py"]
    
    UtilDir --> Stats["statistics_model.py"]
    UtilDir --> Logger["logger_model.py"]
    UtilDir --> Error["error_model.py"]
```

**Sources:** [financetoolkit/toolkit_controller.py:1-50](), [CONTRIBUTING.md:10-40]()

## Utilities Layer

The `utilities/` directory contains infrastructure modules for cross-cutting concerns:

| Module | Purpose | Key Entities |
|--------|---------|---------------|
| `statistics_model.py` | Shared post-processing for every metric | `finalize_dataset()`, `calculate_growth()` |
| `logger_model.py` | Centralized logging setup | `setup_logger()`, `get_logger()` |
| `error_model.py` | Error handling and API error detection | `handle_errors` decorator, `check_for_error_messages()` |
| `dataframe_model.py` | DataFrame manipulation | `combine_dataframes()`, `filter_columns()` |

### Error Handling
The `handle_errors` decorator ([financetoolkit/utilities/error_model.py:64-166]()) is applied to metric calculations to prevent a single missing line item from aborting an entire analysis. It distinguishes between data gaps (logged as errors, returning an empty Series) and code defects (`AttributeError`, `TypeError`), which are always raised. Strict error handling can be enabled via the `FINANCETOOLKIT_STRICT_ERRORS` environment variable ([financetoolkit/utilities/error_model.py:17-37]()).

### Statistics and Normalization
The `finalize_dataset` function ([financetoolkit/utilities/statistics_model.py:80-171]()) provides shared post-processing, including rolling windows, trailing sums, growth conversion, and Z-score standardization. This ensures consistent parameter handling (period, growth, lag, rounding) across all modules.

**Sources:** [financetoolkit/utilities/error_model.py:64-166](), [financetoolkit/utilities/statistics_model.py:80-171]()

## Caching Architecture

The toolkit implements an incremental, per-entity cache using a SQLite backend to store data retrieved from external sources.

### Cache Components

```mermaid
graph TB
    subgraph "Cache Management"
        CC["cache_controller.py<br/>Cache Class"]
        CP["policy_model.py<br/>CachePolicy"]
        SM["serialization_model.py<br/>Pickle + Zlib"]
    end
    
    subgraph "Storage Layer"
        SQL["sqlite_model.py<br/>SQLiteBackend"]
        DB["financetoolkit_cache.db"]
    end
    
    CC --> CP
    CC --> SM
    CC --> SQL
    SQL --> DB
```

**Key Features:**
- **SQLite Backend**: Uses `PRAGMA journal_mode=WAL` for thread-safe concurrent access ([financetoolkit/cache/sqlite_model.py:84-86]()).
- **Freshness Policies**: Different datasets have specific `ttl_seconds` and `revision_days` ([financetoolkit/cache/policy_model.py:22-108]()). For example, historical data re-requests the last 7 days to account for splits/dividends ([financetoolkit/cache/policy_model.py:56-59]()).
- **Deterministic Keys**: Cache keys are SHA256 digests of source, dataset, and shape-altering parameters, excluding date ranges to allow incremental fetching ([financetoolkit/cache/serialization_model.py:130-160]()).
- **Serialization**: DataFrames are compressed using `zlib` and serialized with `pickle` to preserve `MultiIndex` and `PeriodIndex` structures ([financetoolkit/cache/serialization_model.py:13-37]()).

**Sources:** [financetoolkit/cache/cache_controller.py:206-250](), [financetoolkit/cache/sqlite_model.py:77-163](), [financetoolkit/cache/policy_model.py:54-108](), [financetoolkit/cache/serialization_model.py:130-160]()

## MCP Server Architecture

The Model Context Protocol (MCP) server exposes the toolkit's capabilities to AI agents through a dynamic registration pipeline.

### Tool Registration and Execution

```mermaid
graph TB
    subgraph "Startup (Inspection)"
        CI["ControllerInspector<br/>inspection_controller.py"]
        TR["ToolRegistry"]
    end
    
    subgraph "Runtime (Execution)"
        TP["ToolkitProvider"]
        FMCP["FastMCP Server"]
    end
    
    CI --> TR
    TR --> FMCP
    FMCP --> TP
```

**Inspection Logic:**
The `ControllerInspector` ([financetoolkit/mcp_server/inspection_controller.py:22-32]()) uses Python's `inspect` module to discover `get_` methods and build tool signatures. It handles decorator unwrapping to reach original source implementations for parameter extraction ([financetoolkit/mcp_server/inspection_controller.py:80-128]()).

**Sources:** [financetoolkit/mcp_server/inspection_controller.py:1-165]()

## Design Rationale

### Separation of Concerns
Controllers manage state and orchestration, while Models implement pure calculations. This allows Models to be used standalone with custom DataFrames without initializing the full `Toolkit` class.

### Transparency and Verifiability
Metrics are implemented in plain Python, avoiding "black box" logic. Shared utilities like `finalize_dataset` ensure that transformations like growth and standardization are applied consistently.

### Multi-Source Resilience
The acquisition pipeline prioritize sources (e.g., FMP) but falls back to alternatives (e.g., Yahoo Finance) if data is missing or rate limits are reached, logged via the centralized `logger_model` ([financetoolkit/utilities/logger_model.py:1-58]()).

**Sources:** [financetoolkit/utilities/statistics_model.py:98-150](), [financetoolkit/utilities/error_model.py:64-99](), [financetoolkit/cache/cache_controller.py:206-215]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/Finance Toolkit - 12. Econometrics Module.ipynb](examples/Finance Toolkit - 12. Econometrics Module.ipynb)
- [financetoolkit/currencies_model.py](financetoolkit/currencies_model.py)
- [financetoolkit/economics/economics_controller.py](financetoolkit/economics/economics_controller.py)
- [financetoolkit/economics/fred_model.py](financetoolkit/economics/fred_model.py)
- [financetoolkit/economics/gmdb_model.py](financetoolkit/economics/gmdb_model.py)
- [financetoolkit/economics/oecd_model.py](financetoolkit/economics/oecd_model.py)
- [financetoolkit/fixedincome/bond_model.py](financetoolkit/fixedincome/bond_model.py)
- [financetoolkit/fixedincome/ecb_model.py](financetoolkit/fixedincome/ecb_model.py)
- [financetoolkit/fixedincome/euribor_model.py](financetoolkit/fixedincome/euribor_model.py)
- [financetoolkit/fixedincome/fed_model.py](financetoolkit/fixedincome/fed_model.py)
- [financetoolkit/fixedincome/fixedincome_controller.py](financetoolkit/fixedincome/fixedincome_controller.py)
- [financetoolkit/fixedincome/helpers.py](financetoolkit/fixedincome/helpers.py)
- [financetoolkit/fmp_model.py](financetoolkit/fmp_model.py)
- [financetoolkit/fundamentals_model.py](financetoolkit/fundamentals_model.py)
- [financetoolkit/helpers.py](financetoolkit/helpers.py)
- [financetoolkit/historical_model.py](financetoolkit/historical_model.py)
- [financetoolkit/mcp_server/__main__.py](financetoolkit/mcp_server/__main__.py)
- [financetoolkit/mcp_server/auth_model.py](financetoolkit/mcp_server/auth_model.py)
- [financetoolkit/mcp_server/coercion_model.py](financetoolkit/mcp_server/coercion_model.py)
- [financetoolkit/mcp_server/config.yaml](financetoolkit/mcp_server/config.yaml)
- [financetoolkit/mcp_server/formatting_model.py](financetoolkit/mcp_server/formatting_model.py)
- [financetoolkit/mcp_server/mcp_controller.py](financetoolkit/mcp_server/mcp_controller.py)
- [financetoolkit/mcp_server/provider_model.py](financetoolkit/mcp_server/provider_model.py)
- [financetoolkit/mcp_server/registry_controller.py](financetoolkit/mcp_server/registry_controller.py)
- [financetoolkit/mcp_server/setup_model.py](financetoolkit/mcp_server/setup_model.py)
- [financetoolkit/mcp_server/tools_model.py](financetoolkit/mcp_server/tools_model.py)
- [financetoolkit/models/models_controller.py](financetoolkit/models/models_controller.py)
- [financetoolkit/normalization_model.py](financetoolkit/normalization_model.py)
- [financetoolkit/options/binomial_trees_model.py](financetoolkit/options/binomial_trees_model.py)
- [financetoolkit/options/black_scholes_model.py](financetoolkit/options/black_scholes_model.py)
- [financetoolkit/options/exotics_model.py](financetoolkit/options/exotics_model.py)
- [financetoolkit/options/greeks_model.py](financetoolkit/options/greeks_model.py)
- [financetoolkit/options/options_controller.py](financetoolkit/options/options_controller.py)
- [financetoolkit/options/svi_model.py](financetoolkit/options/svi_model.py)
- [financetoolkit/performance/performance_controller.py](financetoolkit/performance/performance_controller.py)
- [financetoolkit/ratios/ratios_controller.py](financetoolkit/ratios/ratios_controller.py)
- [financetoolkit/risk/cvar_model.py](financetoolkit/risk/cvar_model.py)
- [financetoolkit/risk/evar_model.py](financetoolkit/risk/evar_model.py)
- [financetoolkit/risk/garch_model.py](financetoolkit/risk/garch_model.py)
- [financetoolkit/risk/helpers.py](financetoolkit/risk/helpers.py)
- [financetoolkit/risk/risk_controller.py](financetoolkit/risk/risk_controller.py)
- [financetoolkit/risk/risk_model.py](financetoolkit/risk/risk_model.py)
- [financetoolkit/risk/var_model.py](financetoolkit/risk/var_model.py)
- [financetoolkit/toolkit_controller.py](financetoolkit/toolkit_controller.py)
- [financetoolkit/yfinance_model.py](financetoolkit/yfinance_model.py)
- [pyproject.toml](pyproject.toml)
- [tests/economics/test_economics_controller.py](tests/economics/test_economics_controller.py)
- [tests/mcp_server/test_mcp_oauth.py](tests/mcp_server/test_mcp_oauth.py)
- [tests/options/csv/test_options_controller/test_get_barrier_option_1.csv](tests/options/csv/test_options_controller/test_get_barrier_option_1.csv)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain-specific jargon, and codebase-specific concepts used within the **FinanceToolkit**. It serves as a reference for engineers to map financial theory to specific code implementations.

## Core System Terms

### Toolkit Controller
The central orchestration class (`Toolkit`) that manages data acquisition, normalization, and provides access to specialized analysis modules (Ratios, Models, Risk, etc.). It acts as the primary entry point for users.
*   **Implementation**: [financetoolkit/toolkit_controller.py:80-116]()
*   **Role**: Manages API keys, date ranges, and ticker lists while lazy-loading sub-controllers.

### Lazy Loading
A design pattern used to defer the initialization of heavy sub-modules until they are explicitly accessed (e.g., `toolkit.ratios`). This minimizes memory overhead and unnecessary API calls.
*   **Implementation**: [financetoolkit/toolkit_controller.py:43-52]()

### Period Aggregation
The process of converting high-frequency data (daily) into lower-frequency buckets (weekly, monthly, quarterly, yearly). The toolkit uses a standard `period` parameter across most methods.
*   **Logic**: [financetoolkit/historical_model.py:39-42]()
*   **Translation**: [financetoolkit/utilities/statistics_model.py:18-20]()

---

## Data Acquisition Jargon

### FMP (Financial Modeling Prep)
The primary data provider for fundamental data (financial statements), analyst estimates, and real-time quotes.
*   **Integration**: [financetoolkit/fmp_model.py:24-36]()
*   **Fallback**: If FMP data is unavailable or the API key is missing, the system falls back to Yahoo Finance [financetoolkit/toolkit_controller.py:130-134]().

### FRED (Federal Reserve Economic Data)
The source for US-specific economic indicators and fixed income data, specifically ICE BofA bond indices.
*   **Controller Integration**: [financetoolkit/economics/economics_controller.py:20-22]()
*   **Key Requirement**: Requires a `fred_api_key` [financetoolkit/economics/economics_controller.py:137-152]().

### GMDB (Global Macro Database)
A comprehensive dataset for global macroeconomic indicators used as an alternative to OECD data.
*   **Implementation**: [financetoolkit/economics/gmdb_model.py:128-132]()

### Truncated Response Handling
A mechanism in the historical data pipeline that detects if a provider returned less data than requested (common in free API tiers) and attempts to fill gaps using secondary sources.
*   **Logic**: `_covers_requested_range` [financetoolkit/historical_model.py:106-171]()

---

## Analysis & Modeling Concepts

### The "Collect vs Get" Pattern
*   **`get_` methods**: Return a specific individual metric (e.g., `get_return_on_equity`).
*   **`collect_` methods**: Return a DataFrame containing a logical group of metrics (e.g., `collect_profitability_ratios`).
*   **Exclusion**: `collect_` methods are typically skipped by the MCP server to avoid redundant LLM context [financetoolkit/mcp_server/config.yaml:80-100]().

### Growth & Lag
Standardized parameters for calculating period-over-period changes. `growth=True` calculates the percentage change, while `lag` determines the distance between compared periods.
*   **Implementation**: [financetoolkit/utilities/statistics_model.py:56-56]()
*   **Usage**: [financetoolkit/ratios/ratios_controller.py:25-29]()

### Within-Period Calculations
Calculations performed on higher-frequency data (like daily) to derive a single metric for a lower-frequency period (like yearly). Example: Annual volatility derived from daily returns.
*   **Logic**: [financetoolkit/risk/helpers.py:24-24]()
*   **Controller usage**: [financetoolkit/performance/performance_controller.py:146-150]()

---

## MCP Server Terms

### Router Pattern
A mechanism that consolidates 500+ granular toolkit functions into ~22 "Master Tools" for AI agents. It uses an `indicator` string to route calls to the correct internal method.
*   **Controller**: [financetoolkit/mcp_server/registry_controller.py:1-7]()

### Coercion Model
The layer that converts string-based inputs from LLMs (e.g., "true", "2023-01-01") into Python-native types (bool, datetime) required by the toolkit.
*   **Implementation**: [financetoolkit/mcp_server/coercion_model.py:23-27]()

---

## System Mapping Diagrams

### Data Flow: Natural Language to Code Entity
This diagram illustrates how a user request for a financial ratio flows through the system components.

| Natural Language | Code Entity | File Reference |
| :--- | :--- | :--- |
| "Analyze Apple's Margins" | `Toolkit(["AAPL"])` | [financetoolkit/toolkit_controller.py:80]() |
| "Profitability Ratios" | `Ratios` class | [financetoolkit/ratios/ratios_controller.py:39]() |
| "Gross Margin" | `get_gross_margin` | [financetoolkit/ratios/profitability_model.py:18]() |

```mermaid
graph TD
    User["User Request: 'Get AAPL ROE'"] --> T["Toolkit Instance"]
    T -- "Lazy Load" --> R["Ratios Controller"]
    R -- "Invoke" --> RM["profitability_model.py"]
    RM -- "Fetch Data" --> H["Historical Data / Statements"]
    H -- "Source" --> FMP["FMP API"]
    H -- "Source" --> YF["Yahoo Finance"]
    
    subgraph "Code Entity Space"
        T["class Toolkit (toolkit_controller.py)"]
        R["class Ratios (ratios_controller.py)"]
        RM["get_return_on_equity()"]
    end
```
**Sources**: [financetoolkit/toolkit_controller.py:80-116](), [financetoolkit/ratios/ratios_controller.py:39-45](), [financetoolkit/historical_model.py:173-183]()

### MCP Router Logic: LLM to Toolkit
This diagram shows how the MCP Server bridges the gap between an AI Agent and the underlying toolkit methods.

```mermaid
graph LR
    LLM["LLM Agent"] -- "Call: get_profitability_ratios(indicator='get_roe')" --> MCP["MCP Server (FastMCP)"]
    MCP -- "Dispatch" --> RC["RegistryController"]
    RC -- "Validate & Coerce" --> CM["CoercionModel"]
    CM -- "Route" --> TP["ToolkitProvider"]
    TP -- "Execute" --> T["Toolkit.ratios.get_return_on_equity()"]
    
    subgraph "MCP Entity Space"
        RC["registry_controller.py"]
        CM["coercion_model.py"]
        TP["provider_model.py"]
    end
```
**Sources**: [financetoolkit/mcp_server/registry_controller.py:4-7](), [financetoolkit/mcp_server/coercion_model.py:23-27](), [financetoolkit/mcp_server/provider_model.py:30-30]()

---

## Domain Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VaR** | Value at Risk | Risk assessment of potential loss [financetoolkit/risk/var_model.py:22]() |
| **CVaR** | Conditional Value at Risk | Expected loss exceeding VaR [financetoolkit/risk/cvar_model.py:16]() |
| **EVaR** | Entropic Value at Risk | Upper bound for VaR and CVaR [financetoolkit/risk/evar_model.py:17]() |
| **DCF** | Discounted Cash Flow | Valuation model based on future cash flows [financetoolkit/models/models_controller.py:43]() |
| **WACC** | Weighted Average Cost of Capital | Firm's cost of financing [financetoolkit/mcp_server/registry_controller.py:109]() |
| **OHLC** | Open, High, Low, Close | Standard price data format [financetoolkit/historical_model.py:173]() |
| **TTM** | Trailing Twelve Months | Handled via the `trailing=4` parameter on quarterly data [financetoolkit/mcp_server/registry_controller.py:79-83]() |

**Sources**: [financetoolkit/risk/risk_controller.py:12-23](), [financetoolkit/mcp_server/registry_controller.py:49-119](), [financetoolkit/historical_model.py:32-40]()