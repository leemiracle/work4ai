# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/__init__.py](FinMind/__init__.py)
- [FinMind/utility/__init__.py](FinMind/utility/__init__.py)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)

</details>



## Purpose and Scope

FinMind is a Python library for financial data acquisition, quantitative strategy backtesting, and visualization. It provides programmatic access to over 50 financial datasets covering Taiwan and US markets, including stocks, futures, options, bonds, currencies, and commodities. The library automates data collection through a REST API and WebSocket connections, enables strategy backtesting with portfolio simulation, and generates interactive visualizations using pyecharts.

This document provides a system-level overview of FinMind's architecture, core components, and operational workflows. For detailed documentation of specific subsystems, see:
- Data access APIs and methods: [Data Access Layer](#2)
- Strategy development and backtesting: [Trading Strategies and Backtesting](#3)
- Chart generation: [Visualization Tools](#4)
- Installation and usage examples: [Installation and Quick Start](#1.1)

**Sources:** [README.md:33-65](), [setup.py:29-52]()

---

## System Architecture

FinMind is organized into four primary architectural layers that separate concerns and enable modular development:

### Four-Layer Architecture

```mermaid
graph TB
    subgraph Layer1["Data Acquisition Layer"]
        DataLoader["DataLoader<br/>50+ dataset methods<br/>taiwan_stock_daily()<br/>taiwan_futures_daily()"]
        FinMindApi["FinMindApi<br/>HTTP client base<br/>Authentication & versioning"]
        DataSubscriber["DataSubscriber<br/>WebSocket client<br/>Real-time tick data"]
        Crawlers["Web Crawlers<br/>GovernmentBondsCrawler<br/>CommoditiesCrawler"]
    end
    
    subgraph Layer2["Core Business Logic"]
        BackTest["BackTest<br/>Simulation engine<br/>add_strategy()<br/>simulate()"]
        Trader["Trader<br/>Portfolio state<br/>trader_fund<br/>hold_volume"]
        Strategy["Strategy base class<br/>create_trade_sign()<br/>Rule-based strategies"]
        PreBuilt["Pre-built strategies<br/>Bias, MACD, KD<br/>InstitutionalInvestorsFollower"]
    end
    
    subgraph Layer3["Visualization & Output"]
        Plotting["plotting module<br/>kline(), line()<br/>bar(), pie()"]
        Results["Results objects<br/>trade_detail<br/>final_stats<br/>compare_market"]
    end
    
    subgraph Layer4["Distribution Infrastructure"]
        Package["PyPI package<br/>pip install FinMind<br/>setup.py"]
        CI["GitHub Actions<br/>build.yml<br/>lint.yml<br/>publish.yml"]
    end
    
    FinMindApi -->|"inherits"| DataLoader
    DataLoader --> BackTest
    DataLoader --> Strategy
    DataSubscriber --> Strategy
    Crawlers --> DataLoader
    
    Strategy --> BackTest
    Trader --> BackTest
    BackTest --> Results
    
    DataLoader --> Plotting
    BackTest --> Plotting
    
    Package -->|"contains"| DataLoader
    Package -->|"contains"| BackTest
    Package -->|"contains"| Plotting
    CI -->|"builds & publishes"| Package
```

**Sources:** [README.md:35-65](), [FinMind/__init__.py:1-3]()

### Layer Responsibilities

| Layer | Primary Modules | Key Responsibilities |
|-------|----------------|---------------------|
| **Data Acquisition** | `FinMind.data.FinMindApi`<br/>`FinMind.data.DataLoader`<br/>`FinMind.data.DataSubscriber`<br/>`FinMind.crawler.*` | Authenticate with FinMind API<br/>Fetch historical data via REST<br/>Stream real-time data via WebSocket<br/>Scrape supplementary data from web sources<br/>Return pandas DataFrames |
| **Business Logic** | `FinMind.BackTest`<br/>`FinMind.strategies.Strategy`<br/>`FinMind.strategies.Bias`<br/>`FinMind.strategies.MACD` (and others) | Simulate trading strategies<br/>Manage portfolio state and transactions<br/>Calculate technical indicators<br/>Generate buy/sell signals<br/>Track profit/loss and performance metrics |
| **Visualization** | `FinMind.plotting.kline`<br/>`FinMind.plotting.line`<br/>`FinMind.plotting.bar`<br/>`FinMind.plotting.pie` | Generate interactive HTML charts<br/>Render OHLCV candlestick charts<br/>Overlay technical indicators and volume<br/>Display institutional investor data<br/>Output via pyecharts library |
| **Distribution** | `setup.py`<br/>`.github/workflows/*.yml`<br/>`Pipfile`, `Pipfile.lock`<br/>`requirements.txt` | Package for PyPI distribution<br/>CI/CD testing across Python 3.7-3.10<br/>Dependency management<br/>Automated publishing on git tag |

**Sources:** [README.md:1-148](), [setup.py:1-52]()

---

## Core Components and Code Entities

### Data Access Components

```mermaid
graph LR
    User["User Code"]
    
    subgraph DataAccess["FinMind.data module"]
        DL["DataLoader class<br/>taiwan_stock_daily()<br/>taiwan_stock_per_pbr()<br/>us_stock_price()"]
        API["FinMindApi class<br/>request_get()<br/>async_request_get()<br/>_compatible_api_version()"]
        DS["DataSubscriber class<br/>subscribe()<br/>callback functions"]
        Feature["DataLoader.feature<br/>add_kline_institutional_investors()<br/>add_kline_margin_purchase_short_sale()"]
    end
    
    subgraph External["External Services"]
        RestAPI["api.finmindtrade.com<br/>REST API v3/v4"]
        WS["WebSocket<br/>Real-time streams"]
        Web["Web Sources<br/>investing.com"]
    end
    
    User -->|"dl = DataLoader()"| DL
    User -->|"ds = DataSubscriber()"| DS
    DL -->|"inherits from"| API
    API -->|"HTTP requests"| RestAPI
    DS -->|"WebSocket connection"| WS
    DL -->|"returns"| DF["pandas.DataFrame"]
    Feature -->|"enriches"| DF
```

The `DataLoader` class [FinMind/data/__init__.py]() serves as the primary interface for data retrieval. It inherits from `FinMindApi` which handles HTTP authentication, request retries, and API version compatibility. Key methods include:

- `taiwan_stock_daily(stock_id, start_date, end_date)` - Daily OHLCV data
- `taiwan_stock_institutional_investors()` - Foreign/trust/dealer buy/sell
- `taiwan_futures_daily()` - Futures contract data
- `us_stock_price()` - US equity pricing
- 40+ additional dataset methods

The `DataSubscriber` class [FinMind/data/__init__.py]() provides WebSocket access for real-time tick data and bid/ask quotes.

**Sources:** [README.md:35-65](), [README.md:100-121]()

### Backtesting Components

```mermaid
graph TB
    UserStrategy["User Strategy Code"]
    
    subgraph BackTestEngine["FinMind.BackTest class"]
        Init["__init__()<br/>trader_fund<br/>fee, tax"]
        AddStrategy["add_strategy()<br/>Accepts Strategy instance"]
        Simulate["simulate()<br/>Daily simulation loop"]
        CalcMetrics["calculate metrics<br/>final_stats<br/>trade_detail<br/>compare_market"]
    end
    
    subgraph StrategyClasses["FinMind.strategies module"]
        BaseStrategy["Strategy base class<br/>create_trade_sign()"]
        RuleBased["Rule-based methods<br/>add_indicators()<br/>add_buy_rule()<br/>add_sell_rule()"]
        Bias["Bias class"]
        MACD["MACD class"]
        KD["KD class"]
        Institutional["InstitutionalInvestorsFollower"]
    end
    
    subgraph TraderState["Trader state machine"]
        PortfolioState["Portfolio state<br/>trader_fund<br/>hold_volume<br/>hold_cost"]
        BuyAction["buy() method<br/>Deduct funds<br/>Add holdings"]
        SellAction["sell() method<br/>Add funds<br/>Realize P&L"]
    end
    
    UserStrategy -->|"inherits"| BaseStrategy
    BaseStrategy --> Bias
    BaseStrategy --> MACD
    BaseStrategy --> KD
    BaseStrategy --> Institutional
    
    Bias --> AddStrategy
    MACD --> AddStrategy
    KD --> AddStrategy
    
    Init --> AddStrategy
    AddStrategy --> Simulate
    Simulate --> PortfolioState
    PortfolioState --> BuyAction
    PortfolioState --> SellAction
    BuyAction --> PortfolioState
    SellAction --> PortfolioState
    Simulate --> CalcMetrics
```

The `BackTest` class [FinMind/BackTest.py]() orchestrates strategy simulation. It accepts `Strategy` objects via `add_strategy()`, iterates through historical price data day-by-day in `simulate()`, and uses an internal `Trader` object to maintain portfolio state. 

Strategies can be defined by:
1. **Inheriting** from `Strategy` base class and implementing `create_trade_sign()`
2. **Using rule-based builders**: `add_indicators()`, `add_buy_rule()`, `add_sell_rule()`
3. **Selecting pre-built strategies**: `Bias`, `MACD`, `KD`, `InstitutionalInvestorsFollower`

**Sources:** [README.md:84]()

---

## Data Flow Architecture

### Request Flow: Historical Data Retrieval

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant FinMindApi
    participant APIv4["api.finmindtrade.com/api/v4"]
    participant Compat["_compatible_api_version()"]
    
    User->>DataLoader: taiwan_stock_daily("2330", "2023-01-01", "2023-12-31")
    DataLoader->>FinMindApi: request_get(dataset, params)
    FinMindApi->>Compat: Translate params for API version
    Compat->>APIv4: POST /taiwan_stock_daily_adj
    APIv4-->>FinMindApi: JSON response
    FinMindApi-->>DataLoader: Parse to DataFrame
    DataLoader-->>User: pd.DataFrame with columns: date, open, high, low, close, volume
```

The data retrieval process involves:
1. **Method call** on `DataLoader` instance with dataset parameters
2. **Version translation** via `_compatible_api_version()` for backward compatibility with API v3/v4
3. **HTTP request** through `request_get()` with retry logic and authentication headers
4. **Response parsing** to pandas DataFrame with schema validation
5. **Return** to user code

For bulk operations, `async_request_get()` enables concurrent fetching to reduce latency from O(N) to O(1) relative to number of requests.

**Sources:** [README.md:100-121]()

### Backtest Simulation Flow

```mermaid
flowchart TD
    Start["BackTest.simulate()"] --> LoadData["Load stock price data<br/>Load dividend data<br/>Load market benchmark"]
    LoadData --> Init["Initialize Trader<br/>trader_fund = initial capital<br/>hold_volume = 0<br/>hold_cost = 0"]
    Init --> Loop["For each trading day"]
    
    Loop --> CalcIndicators["Calculate technical indicators<br/>MA, KD, RSI, MACD, Bias"]
    CalcIndicators --> GenSignals["Strategy.create_trade_sign()<br/>Returns: -1 (sell), 0 (hold), 1 (buy)"]
    
    GenSignals --> CheckSignal{Signal?}
    CheckSignal -->|"signal > 0"| Buy["Trader.buy()<br/>trader_fund -= price * volume<br/>hold_volume += volume<br/>hold_cost = weighted avg"]
    CheckSignal -->|"signal < 0"| Sell["Trader.sell()<br/>trader_fund += price * volume<br/>hold_volume -= volume<br/>Realize profit"]
    CheckSignal -->|"signal = 0"| Hold["Update unrealized P&L<br/>No transaction"]
    
    Buy --> ProcessDiv["Process dividends<br/>if ex-dividend date"]
    Sell --> ProcessDiv
    Hold --> ProcessDiv
    
    ProcessDiv --> LogState["Log to trade_detail<br/>date, stock_id, price<br/>trader_fund, hold_volume<br/>realized/unrealized profit"]
    
    LogState --> MoreDays{More days?}
    MoreDays -->|Yes| Loop
    MoreDays -->|No| CalcStats["Calculate final_stats<br/>Annual return<br/>Sharpe ratio<br/>Max drawdown<br/>Win rate"]
    
    CalcStats --> Compare["Generate compare_market<br/>Strategy vs TAIEX benchmark"]
    Compare --> End["Return Results"]
```

The simulation operates as a finite state machine where the `Trader` object maintains portfolio state across trading days. Each day, the strategy generates a signal, the trader executes corresponding actions, and the system logs the updated portfolio state.

**Sources:** [README.md:84]()

---

## API Authentication and Rate Limits

FinMind API access requires optional token-based authentication for higher rate limits:

| Authentication Level | Rate Limit | Token Required |
|---------------------|------------|----------------|
| Anonymous | 300 requests/hour | No |
| Registered user | 600 requests/hour | Yes |

Tokens are obtained by registering at `finmindtrade.com`, verifying email, and retrieving the token from the user dashboard. The token is passed to the `DataLoader` constructor:

```python
from FinMind.data import DataLoader

dl = DataLoader()  # 300/hr limit
# OR
dl = DataLoader(token="YOUR_TOKEN")  # 600/hr limit
```

**Sources:** [README.md:143-147]()

---

## Package Distribution

FinMind is distributed via PyPI and installable with:

```bash
pip install FinMind
```

### Version Management

Version numbers are derived from Git tags during the CI/CD publish workflow. The `setup.py` file reads the `CI_COMMIT_TAG` environment variable to assign the package version.

[setup.py:6-7]():
```python
_version = os.environ.get("CI_COMMIT_TAG", "0.0.1.dev2")
```

### CI/CD Pipeline

The GitHub Actions workflows automate testing and publishing:

| Workflow File | Trigger | Python Versions | Actions |
|--------------|---------|----------------|---------|
| `build.yml` | Pull request | 3.7, 3.8, 3.9, 3.10 | pytest with coverage |
| `lint.yml` | Pull request | 3.8 | black --check formatting |
| `wheel_build_test.yml` | Pull request | 3.7 | pip wheel build test |
| `publish.yml` | Git tag push | 3.7 | Build wheel, upload to PyPI via twine |

The publish workflow uses PyPI token authentication stored in GitHub secrets and uploads the built distribution to the package repository.

**Sources:** [setup.py:1-52](), [Makefile:19-23]()

---

## Key Dependencies

FinMind requires the following core dependencies managed via `Pipfile`/`requirements.txt`:

- **pandas** - DataFrame data structure for all dataset returns
- **requests** - HTTP client for REST API communication
- **pyecharts** - Interactive chart rendering library
- **websocket-client** - WebSocket protocol for real-time data streams

Development dependencies include:
- **pytest** - Unit testing framework
- **black** - Code formatter (line length 80)
- **pipenv** - Virtual environment and dependency management

**Sources:** [README.md:27](), [Makefile:25-32]()

---

## Output Formats

All FinMind functions return data in consistent formats:

### DataLoader Methods
Returns `pandas.DataFrame` with columns specific to each dataset. Example for `taiwan_stock_daily()`:

```
   date      stock_id  open   high   low    close   volume
0  2023-01-01  2330    450.0  455.0  448.0  453.0  50000000
1  2023-01-02  2330    453.0  458.0  451.0  457.0  48000000
```

### BackTest Results
Returns three objects:
- **`trade_detail`**: DataFrame with daily portfolio state (date, price, trader_fund, hold_volume, realized_profit, unrealized_profit)
- **`final_stats`**: DataFrame with performance metrics (annual_return, sharpe_ratio, max_drawdown, win_rate)
- **`compare_market`**: DataFrame comparing strategy returns to market benchmark (TAIEX)

### Plotting Functions
Returns `pyecharts` chart objects that can be:
- Rendered to HTML files via `.render("output.html")`
- Displayed in Jupyter notebooks
- Exported as static images

**Sources:** [README.md:100-121]()

---

## System Constraints and Limitations

1. **API rate limits**: 300/hr anonymous, 600/hr authenticated
2. **Maintenance window**: Sundays 00:00-07:00 Taiwan time (no service)
3. **Data freshness**: Daily updates, typically available by 08:00 Taiwan time
4. **Historical coverage**: 
   - Taiwan stocks: Varies by dataset
   - US stocks: 2019-06-01 onwards (80M+ records)
   - Taiwan 5-second tick data: 2019-05-29 onwards (30M+ records)
5. **License**: Apache 2.0 - Educational and non-commercial use only

**Sources:** [README.md:69-73](), [README.md:138-147]()

---

## Architecture Patterns

FinMind implements several key design patterns:

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Inheritance** | `DataLoader` extends `FinMindApi` | Share HTTP client logic across data methods |
| **Strategy Pattern** | `Strategy` base class with `create_trade_sign()` | Enable pluggable trading strategies |
| **State Machine** | `Trader` object in `BackTest` | Maintain portfolio state across simulation |
| **Builder Pattern** | Rule-based strategy construction via `add_indicators()`, `add_buy_rule()` | Declarative strategy definition |
| **Adapter Pattern** | `_compatible_api_version()` parameter translation | Support multiple API versions |
| **Observer Pattern** | `DataSubscriber` WebSocket callbacks | React to real-time data streams |

**Sources:** [README.md:1-148]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides instructions for installing FinMind and getting started with basic usage patterns. It covers package installation, API token registration for increased rate limits, and fundamental workflows for retrieving financial data and generating visualizations. For detailed information about data access APIs, see [DataLoader and FinMindApi](#2.1). For comprehensive backtesting workflows, see [Backtesting Walkthrough](#6.1).

---

## System Requirements

FinMind requires Python 3.7 or higher and is tested across Python 3.7-3.10 in the CI/CD pipeline.

**Core Dependencies**:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pandas` | `>=1.1.5, <2.0.0` | DataFrame operations for financial data |
| `numpy` | `>=1.19.5, <2.0.0` | Numerical computations |
| `requests` | `>=2.23.0, <3.0.0` | HTTP client for API communication |
| `pydantic` | `>=1.6.1, <2.0.0` | Data validation and schema definitions |
| `ta` | `~=0.5.25` | Technical analysis indicators |
| `pyecharts` | `>=1.9.0, <2.0.0` | Interactive chart generation |
| `aiohttp` | `>=3.7.4.post0, <4.0.0` | Asynchronous HTTP requests |
| `lxml` | `>=4.6.3, <5.0.0` | XML/HTML parsing for web scraping |
| `loguru` | `>=0.5.3, <1.0.0` | Logging framework |

**Sources:** [Pipfile:6-22](), [requirements.txt:1-18]()

---

## Installation Methods

### Standard Installation

Install FinMind from PyPI using pip:

```bash
pip install FinMind
```

This installs the latest stable release. The package distribution is managed through [setup.py:28-52](), which defines package metadata, dependencies via [setup.py:14-25](), and version extraction from the `CI_COMMIT_TAG` environment variable [setup.py:7]().

**Sources:** [README.md:27-28](), [setup.py:1-52]()

### Development Installation

For contributors or users who want to modify the source code, clone the repository and install in editable mode:

```bash
git clone https://github.com/FinMind/FinMind.git
cd FinMind
pipenv install --dev
```

This installs the package in editable mode as specified in [Pipfile:19]() along with development dependencies including `pytest`, `pytest-mock`, `pytest-cov`, and `black` [Pipfile:25-28]().

**Sources:** [Pipfile:19](), [Pipfile:25-28]()

### Verification

Verify the installation by importing the package in Python:

```python
from FinMind.data import DataLoader

dl = DataLoader()
print("FinMind installed successfully")
```

**Sources:** [README.md:101-103]()

---

## Installation Workflow

```mermaid
graph TB
    subgraph "User Environment"
        USER["User Terminal"]
    end
    
    subgraph "Installation Method"
        PIP["pip install FinMind"]
        PIPENV["pipenv install<br/>--dev"]
    end
    
    subgraph "Package Source"
        PYPI["PyPI Repository<br/>finmind package"]
        GITHUB["GitHub Repository<br/>github.com/FinMind/FinMind"]
    end
    
    subgraph "Package Contents"
        SETUP["setup.py<br/>version from CI_COMMIT_TAG<br/>dependencies from requirements.txt"]
        REQ["requirements.txt<br/>pandas, numpy, requests<br/>pydantic, ta, pyecharts<br/>aiohttp, lxml, loguru"]
        PIPFILE["Pipfile<br/>main dependencies<br/>+ dev dependencies"]
    end
    
    subgraph "Installed Components"
        DL["FinMind.data.DataLoader"]
        BT["FinMind.BackTest"]
        PLT["FinMind.plotting"]
        STR["FinMind.strategies"]
    end
    
    USER -->|"Standard Install"| PIP
    USER -->|"Development Install"| PIPENV
    
    PIP --> PYPI
    PIPENV --> GITHUB
    
    PYPI --> SETUP
    GITHUB --> SETUP
    GITHUB --> PIPFILE
    
    SETUP --> REQ
    
    REQ --> DL
    REQ --> BT
    REQ --> PLT
    REQ --> STR
    
    PIPFILE --> DL
    PIPFILE --> BT
    PIPFILE --> PLT
    PIPFILE --> STR
```

**Sources:** [setup.py:1-52](), [Pipfile:1-32](), [requirements.txt:1-18]()

---

## API Token Registration

### Rate Limits

FinMind API enforces the following request limits:

| Authentication | Requests per Hour |
|----------------|------------------|
| Anonymous | 300 |
| With Token | 600 |

**Sources:** [README.md:143-147]()

### Obtaining a Token

1. Navigate to the [FinMind official website](https://finmindtrade.com/)
2. Register an account and verify your email address
3. Log in to the [account dashboard](https://finmindtrade.com/analysis/#/account/login)
4. Copy your API token from the dashboard

**Sources:** [README.md:145-147]()

### Using the Token

Pass the token as a parameter when calling `DataLoader` methods:

```python
from FinMind.data import DataLoader

dl = DataLoader()
df = dl.taiwan_stock_daily(
    stock_id='2330',
    start_date='2023-01-01',
    end_date='2023-12-31',
    token='YOUR_API_TOKEN_HERE'
)
```

The token parameter is processed by the underlying `FinMindApi` HTTP client, which manages authentication headers and API versioning.

**Sources:** [README.md:145-147]()

---

## Quick Start: Data Retrieval

### Basic Stock Price Data

The `DataLoader` class provides access to 50+ financial datasets. The following example retrieves Taiwan stock daily price data:

```python
from FinMind.data import DataLoader

# Initialize DataLoader
dl = DataLoader()

# Fetch Taiwan stock daily data
stock_data = dl.taiwan_stock_daily(
    stock_id='2609',  # Stock ID for 陽明海運
    start_date='2018-01-01',
    end_date='2021-06-26'
)

# Display data
print(stock_data.head())
```

**Output Format**: Returns a `pandas.DataFrame` with columns including `date`, `stock_id`, `Trading_Volume`, `Trading_money`, `open`, `max`, `min`, `close`, `spread`, `Trading_turnover`.

**Sources:** [README.md:101-107]()

### Quick Start Workflow: From Installation to First Chart

```mermaid
graph LR
    subgraph "Step 1: Install"
        INSTALL["pip install FinMind"]
    end
    
    subgraph "Step 2: Import"
        IMPORT["from FinMind.data import DataLoader<br/>from FinMind import plotting"]
    end
    
    subgraph "Step 3: Initialize"
        INIT["dl = DataLoader()"]
    end
    
    subgraph "Step 4: Fetch Data"
        FETCH["stock_data = dl.taiwan_stock_daily()<br/>stock_id='2609'<br/>start_date='2018-01-01'<br/>end_date='2021-06-26'"]
    end
    
    subgraph "Step 5: Enrich"
        FEATURE1["dl.feature.add_kline_institutional_investors()"]
        FEATURE2["dl.feature.add_kline_margin_purchase_short_sale()"]
    end
    
    subgraph "Step 6: Visualize"
        PLOT["plotting.kline(stock_data)"]
    end
    
    subgraph "Step 7: Output"
        HTML["Interactive HTML Chart"]
    end
    
    INSTALL --> IMPORT
    IMPORT --> INIT
    INIT --> FETCH
    FETCH --> FEATURE1
    FEATURE1 --> FEATURE2
    FEATURE2 --> PLOT
    PLOT --> HTML
```

**Sources:** [README.md:99-121]()

---

## Quick Start: Data Enrichment and Visualization

### Adding Institutional Investor Data

Enrich stock price data with institutional investor trading activity:

```python
# Add institutional investor data (foreign investors, investment trusts, dealers)
stock_data = dl.feature.add_kline_institutional_investors(stock_data)
```

This method from the `DataLoader.feature` module joins institutional investor buy/sell volumes to the stock price DataFrame.

**Sources:** [README.md:109-111]()

### Adding Margin Trading Data

Append margin purchase and short sale information:

```python
# Add margin trading data
stock_data = dl.feature.add_kline_margin_purchase_short_sale(stock_data)
```

**Sources:** [README.md:113-115]()

### Generating Interactive Charts

Create an interactive candlestick chart with all enriched data:

```python
from FinMind import plotting

# Generate kline chart with volume, institutional investors, and margin data
plotting.kline(stock_data)
```

The `plotting.kline()` function generates a multi-panel interactive chart using `pyecharts`, displaying:
- OHLC candlesticks with moving averages
- Volume bars with direction indicators (red for up, green for down)
- Institutional investor net positions
- Margin trading positions

The output is an HTML file that can be opened in a web browser.

**Sources:** [README.md:118-121](), [README.md:123]()

---

## Complete Quick Start Example

```mermaid
graph TB
    subgraph "Input Parameters"
        STOCK_ID["stock_id='2609'"]
        DATE_RANGE["start_date='2018-01-01'<br/>end_date='2021-06-26'"]
        TOKEN["token=Optional"]
    end
    
    subgraph "DataLoader.taiwan_stock_daily()"
        API_CALL["HTTP GET to<br/>api.finmindtrade.com"]
        VERSION["API version compatibility<br/>v3/v4 translation"]
        SESSION["requests.Session<br/>connection pooling<br/>auth headers"]
    end
    
    subgraph "DataFrame Processing"
        BASE_DF["Base DataFrame<br/>date, stock_id, open<br/>high, low, close<br/>volume, turnover"]
        INST_JOIN["Join institutional_investors<br/>ForeignInvestmentNetBuySell<br/>Investment_Trust_Net_Buy_Sell<br/>Dealer_self_Net_Buy_Sell"]
        MARGIN_JOIN["Join margin_purchase_short_sale<br/>MarginPurchaseBuy<br/>MarginPurchaseSell<br/>ShortSaleBuy<br/>ShortSaleSell"]
    end
    
    subgraph "Visualization Layer"
        KLINE["plotting.kline()"]
        ECHARTS["pyecharts Grid layout"]
        CANDLESTICK["Candlestick chart<br/>with MA lines"]
        VOLUME["Volume bar chart"]
        INST_CHART["Institutional investor<br/>line chart"]
        MARGIN_CHART["Margin trading<br/>line chart"]
    end
    
    subgraph "Output"
        HTML_FILE["Interactive HTML<br/>render.html"]
    end
    
    STOCK_ID --> API_CALL
    DATE_RANGE --> API_CALL
    TOKEN --> SESSION
    
    API_CALL --> VERSION
    VERSION --> SESSION
    SESSION --> BASE_DF
    
    BASE_DF --> INST_JOIN
    INST_JOIN --> MARGIN_JOIN
    
    MARGIN_JOIN --> KLINE
    
    KLINE --> ECHARTS
    ECHARTS --> CANDLESTICK
    ECHARTS --> VOLUME
    ECHARTS --> INST_CHART
    ECHARTS --> MARGIN_CHART
    
    CANDLESTICK --> HTML_FILE
    VOLUME --> HTML_FILE
    INST_CHART --> HTML_FILE
    MARGIN_CHART --> HTML_FILE
```

**Complete Code**:

```python
from FinMind.data import DataLoader
from FinMind import plotting

# Step 1: Initialize DataLoader
dl = DataLoader()

# Step 2: Fetch stock price data
stock_data = dl.taiwan_stock_daily(
    stock_id='2609',
    start_date='2018-01-01',
    end_date='2021-06-26'
)

# Step 3: Enrich with institutional investor data
stock_data = dl.feature.add_kline_institutional_investors(stock_data)

# Step 4: Enrich with margin trading data
stock_data = dl.feature.add_kline_margin_purchase_short_sale(stock_data)

# Step 5: Generate interactive chart
plotting.kline(stock_data)
```

**Sources:** [README.md:99-121]()

---

## Available Data Sources

After installation, `DataLoader` provides access to multiple dataset categories:

| Category | Example Methods | Data Coverage |
|----------|----------------|---------------|
| Taiwan Stock Technical | `taiwan_stock_daily()`, `taiwan_stock_tick()` | Daily OHLCV, tick-level trades |
| Taiwan Stock Fundamental | `taiwan_stock_balance_sheet()`, `taiwan_stock_financial_statement()` | Balance sheets, income statements, cash flows |
| Taiwan Stock Ownership | `taiwan_stock_institutional_investors()`, `taiwan_stock_margin_purchase_short_sale()` | Foreign/institutional holdings, margin data |
| Taiwan Futures/Options | `taiwan_futures_daily()`, `taiwan_option_daily()` | Derivatives pricing and volume |
| US Stock | `us_stock_price()` | Daily and minute-level US equity data |
| Economic Indicators | `us_treasury_yield()`, `gold_price()`, `oil_price()` | Bonds, commodities, FX rates |

The complete dataset catalog includes 50+ specialized methods. For detailed documentation of all available datasets, see [Dataset Catalog and Schemas](#2.3).

**Sources:** [README.md:35-65]()

---

## Common Installation Issues

### Missing Dependencies

If import errors occur, ensure all required dependencies are installed:

```bash
pip install pandas numpy requests pydantic ta lxml pyecharts aiohttp loguru
```

Alternatively, reinstall FinMind to trigger dependency resolution:

```bash
pip install --upgrade --force-reinstall FinMind
```

**Sources:** [requirements.txt:1-18]()

### Python Version Compatibility

FinMind requires Python 3.7+. Check your Python version:

```bash
python --version
```

If using Python 3.6 or earlier, upgrade to a supported version. The CI/CD pipeline tests compatibility across Python 3.7, 3.8, 3.9, and 3.10.

**Sources:** [Pipfile:31]()

---

## Next Steps

After installation and basic usage:

1. **Explore More Datasets**: Review the [Dataset Catalog and Schemas](#2.3) for comprehensive coverage of 50+ financial datasets including technical indicators, fundamentals, ownership data, and derivatives
2. **Real-time Data**: Learn about WebSocket-based streaming with [Real-time Data Subscription](#2.2) for live stock, futures, and options tick data
3. **Backtesting**: Create and test trading strategies using the [BackTest Engine](#3.1) with historical data
4. **Advanced Visualization**: Generate sophisticated multi-panel charts with [Kline Charts](#4.1)
5. **Data Analysis Examples**: Follow guided tutorials in [Data Analysis Examples](#6.2) for common analytical workflows

**Sources:** [README.md:1-148]()

---

# Page: Architecture and Key Concepts

# Architecture and Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/__init__.py](FinMind/__init__.py)
- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [FinMind/utility/__init__.py](FinMind/utility/__init__.py)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)

</details>



## Purpose and Scope

This document explains FinMind's high-level system architecture, core design principles, and fundamental terminology. It describes the four-layer architecture that separates data acquisition, business logic, visualization, and distribution concerns, and introduces the primary abstractions used throughout the codebase.

For installation instructions and quick start examples, see [Installation and Quick Start](#1.1). For detailed data access patterns, see [Data Access Layer](#2). For strategy backtesting, see [Trading Strategies and Backtesting](#3).

---

## System Overview

FinMind is a Python library providing access to 50+ Taiwan and US market datasets with integrated backtesting capabilities. The system is organized into four distinct architectural layers that promote separation of concerns and modularity.

**Sources:** [README.md:1-148](), [FinMind/__init__.py:1-3]()

---

## Four-Layer Architecture

The codebase follows a layered architecture pattern where each layer has a specific responsibility and communicates with adjacent layers through well-defined interfaces.

```mermaid
graph TB
    subgraph "Layer 1: Data Acquisition"
        FinMindApi["FinMindApi<br/>(HTTP client)"]
        DataLoader["DataLoader<br/>(50+ dataset methods)"]
        DataSubscriber["DataSubscriber<br/>(WebSocket client)"]
        Crawler["crawler module<br/>(web scraping)"]
    end
    
    subgraph "Layer 2: Core Business Logic"
        BackTest["BackTest<br/>(simulation engine)"]
        Trader["Trader<br/>(portfolio state)"]
        Strategy["Strategy base class<br/>(signal generation)"]
        StrategyImpls["Bias, MACD, KD, etc.<br/>(10+ implementations)"]
    end
    
    subgraph "Layer 3: Visualization"
        PlottingModule["plotting module"]
        KlineFunc["kline()"]
        LineFunc["line(), bar(), pie()"]
    end
    
    subgraph "Layer 4: Distribution"
        SetupPy["setup.py<br/>(package config)"]
        CI["GitHub Actions<br/>(CI/CD pipeline)"]
        PyPI["PyPI distribution"]
    end
    
    FinMindApi -.->|inherits| DataLoader
    DataLoader -->|provides data| BackTest
    DataLoader -->|provides data| Strategy
    DataSubscriber -->|real-time feeds| Strategy
    
    Strategy -->|generates signals| BackTest
    BackTest -->|manages| Trader
    
    DataLoader -->|price data| PlottingModule
    BackTest -->|results| PlottingModule
    
    SetupPy -->|defines| DataLoader
    SetupPy -->|defines| BackTest
    CI -->|builds & publishes| PyPI
```

**Layer Responsibilities:**

| Layer | Primary Classes | Responsibility |
|-------|----------------|----------------|
| **Data Acquisition** | `FinMindApi`, `DataLoader`, `DataSubscriber` | External API communication, data retrieval, WebSocket streaming |
| **Core Business Logic** | `BackTest`, `Trader`, `Strategy` | Trading strategy execution, portfolio simulation, signal generation |
| **Visualization** | `plotting.kline`, `plotting.line` | Chart generation using pyecharts, data presentation |
| **Distribution** | `setup.py`, GitHub Actions | Package building, testing, PyPI publishing |

**Sources:** [FinMind/data/data_loader.py:1-14](), [setup.py:1-52](), [README.md:24-92]()

---

## Core Concepts and Terminology

### Dataset

A `Dataset` is an enumeration representing a specific financial data type available through the FinMind API. Each dataset corresponds to a specific data schema and API endpoint.

```mermaid
graph LR
    Dataset["Dataset enum<br/>(schema.data.py)"]
    TaiwanStockPrice["TaiwanStockPrice"]
    TaiwanStockPER["TaiwanStockPER"]
    TaiwanFuturesDaily["TaiwanFuturesDaily"]
    USStockPrice["USStockPrice"]
    
    Dataset -->|defines| TaiwanStockPrice
    Dataset -->|defines| TaiwanStockPER
    Dataset -->|defines| TaiwanFuturesDaily
    Dataset -->|defines| USStockPrice
```

Datasets are categorized by:
- **Technical data**: Price, volume, tick data, PER/PBR
- **Fundamental data**: Balance sheets, income statements, cash flows
- **Chip data**: Institutional investor activity, margin trading, shareholding
- **Derivatives**: Futures and options daily/tick data
- **International**: US stock prices, exchange rates, bond yields

**Sources:** [FinMind/schema/data.py:1-163]()

### DataLoader

`DataLoader` is the primary interface for retrieving historical data. It inherits from `FinMindApi` and provides 50+ specialized methods, each corresponding to a specific dataset.

**Key Methods Pattern:**
```python
def taiwan_stock_daily(
    stock_id: str,
    start_date: str,
    end_date: str,
    timeout: int = None,
    use_async: bool = False,
    stock_id_list: typing.List[str] = None
) -> pd.DataFrame
```

Each method:
1. Accepts filtering parameters (id, date range)
2. Calls `self.get_data()` with appropriate `Dataset` enum
3. Returns a `pandas.DataFrame` with standardized columns

**Sources:** [FinMind/data/data_loader.py:9-106](), [tests/data/test_data_loader.py:119-189]()

### FinMindApi

`FinMindApi` is the low-level HTTP client that handles API communication, authentication, versioning, and request management.

**Core Responsibilities:**
- API token authentication via `login_by_token()`
- Version compatibility between v3 and v4 API formats
- Synchronous (`request_get`) and asynchronous (`async_request_get`) request handling
- Retry logic and connection pooling via `requests.Session`

**Sources:** [FinMind/data/data_loader.py:5-13](), [tests/data/test_data_loader.py:125-128]()

### Strategy

A `Strategy` defines trading logic that generates buy/sell/hold signals based on technical indicators and market data.

**Strategy Creation Patterns:**

1. **Rule-based**: Use `add_indicators()`, `add_buy_rule()`, `add_sell_rule()` with threshold conditions
2. **Custom**: Inherit `Strategy` base class and implement `create_trade_sign()` method
3. **Pre-built**: Use existing implementations (Bias, MACD, KD, InstitutionalFollower)

**Signal Convention:**
- `+1`: Buy signal
- `0`: Hold position
- `-1`: Sell signal

**Sources:** Referenced in overview diagrams, detailed in [Strategy Framework](#3.2)

### BackTest

`BackTest` is the simulation engine that executes strategies against historical data and calculates performance metrics.

**Simulation Flow:**
```mermaid
graph LR
    Init["Initialize<br/>capital, fees"]
    Indicators["Calculate<br/>technical indicators"]
    Signals["Generate<br/>trade signals"]
    Execute["Execute trades<br/>via Trader"]
    Results["Output results<br/>trade_detail, final_stats"]
    
    Init --> Indicators
    Indicators --> Signals
    Signals --> Execute
    Execute --> Results
```

**Key Outputs:**
- `trade_detail`: Transaction log with portfolio evolution
- `final_stats`: Annual return, Sharpe ratio, max drawdown
- `compare_market`: Strategy vs TAIEX benchmark performance

**Sources:** Referenced in overview diagrams, detailed in [BackTest Engine](#3.1)

### Trader

`Trader` is a state machine that maintains portfolio state during backtesting simulations.

**State Variables:**
- `trader_fund`: Available cash
- `hold_volume`: Current position size
- `hold_cost`: Average cost basis

**Actions:**
- Buy: Deduct funds, add holdings
- Sell: Add funds, realize profit/loss
- Hold: Update mark-to-market value

**Sources:** Referenced in overview diagrams, detailed in [BackTest Engine](#3.1)

---

## Data Flow Architecture

This diagram shows how data flows from external sources through the system components, including specific method names and class interactions.

```mermaid
graph TB
    subgraph "External Sources"
        API["api.finmindtrade.com"]
        Web["Web sources<br/>(bonds, commodities)"]
    end
    
    subgraph "API Client Layer"
        Session["requests.Session<br/>(connection pooling)"]
        RequestGet["request_get()<br/>(sync)"]
        AsyncRequest["async_request_get()<br/>(concurrent)"]
        CompatLayer["_compatible_api_version()<br/>_compatible_endpoints_param()"]
    end
    
    subgraph "DataLoader Methods"
        StockDaily["taiwan_stock_daily()"]
        StockTick["taiwan_stock_tick()"]
        StockFinancial["taiwan_stock_financial_statement()"]
        FuturesDaily["taiwan_futures_daily()"]
        USStock["us_stock_price()"]
    end
    
    subgraph "Feature Enhancement"
        AddKlineInstitutional["feature.add_kline_institutional_investors()"]
        AddKlineMargin["feature.add_kline_margin_purchase_short_sale()"]
    end
    
    subgraph "Consumers"
        BackTestEngine["BackTest.simulate()"]
        PlottingKline["plotting.kline()"]
        UserAnalysis["Direct user access"]
    end
    
    API --> CompatLayer
    Web --> Crawler
    CompatLayer --> Session
    Session --> RequestGet
    Session --> AsyncRequest
    
    RequestGet --> StockDaily
    RequestGet --> StockFinancial
    AsyncRequest --> StockTick
    AsyncRequest --> FuturesDaily
    
    StockDaily --> AddKlineInstitutional
    StockDaily --> AddKlineMargin
    
    StockDaily --> BackTestEngine
    StockDaily --> PlottingKline
    StockDaily --> UserAnalysis
    AddKlineInstitutional --> PlottingKline
```

**Data Flow Stages:**

1. **API Request**: User calls `DataLoader` method (e.g., `taiwan_stock_daily()`)
2. **Compatibility Layer**: Parameters translated between v3/v4 API formats
3. **HTTP Transport**: Request sent via `Session` (sync or async)
4. **Response Processing**: JSON parsed into `pandas.DataFrame`
5. **Feature Enhancement**: Optional technical indicators added
6. **Consumption**: Data used by backtesting, visualization, or analysis

**Performance Optimization:**
- Async requests reduce bulk fetch time from O(N) sequential to O(1) concurrent
- Connection pooling via `requests.Session` reduces overhead
- Feature methods lazily fetch additional data only when needed

**Sources:** [FinMind/data/data_loader.py:68-106](), [FinMind/data/data_loader.py:146-177]()

---

## API Versioning and Compatibility

FinMind maintains backward compatibility with API v3 while supporting the current v4 format. This is handled transparently by the compatibility layer.

```mermaid
graph TB
    UserCall["User: DataLoader.taiwan_stock_daily()<br/>stock_id='2330'"]
    CompatCheck["_compatible_api_version()<br/>Check API version"]
    V3Path["v3 format<br/>parameter structure"]
    V4Path["v4 format<br/>parameter structure"]
    ParamTranslate["_compatible_endpoints_param()<br/>Translate parameters"]
    APICall["HTTP GET request<br/>with translated params"]
    Response["JSON response<br/>parsed to DataFrame"]
    
    UserCall --> CompatCheck
    CompatCheck -->|v3| V3Path
    CompatCheck -->|v4| V4Path
    V3Path --> ParamTranslate
    V4Path --> ParamTranslate
    ParamTranslate --> APICall
    APICall --> Response
```

**Version Enum:**
```python
class Version(str, Enum):
    V4 = "v4"
    V3 = "v3"
```

**Sources:** [FinMind/schema/data.py:131-133]()

---

## Package Structure

The codebase is organized into Python subpackages, each containing related functionality.

| Package/Module | Primary Classes/Functions | Purpose |
|----------------|---------------------------|---------|
| `FinMind.data` | `DataLoader`, `FinMindApi`, `DataSubscriber` | Data acquisition and API communication |
| `FinMind.strategies` | `Strategy`, `BackTest`, `Trader`, strategy implementations | Trading strategy framework and backtesting |
| `FinMind.plotting` | `kline()`, `line()`, `bar()`, `pie()` | Chart generation with pyecharts |
| `FinMind.schema` | `Dataset`, `Version`, validation schemas | Data type definitions and validation |
| `FinMind.crawler` | Government bond/commodity crawlers | Web scraping for supplemental data |
| `FinMind.utility` | Helper functions | Shared utility code |

**Entry Point:**
```python
from FinMind import strategies, crawler, data, schema
from FinMind._version import __version__
```

**Sources:** [FinMind/__init__.py:1-3]()

---

## Authentication and Rate Limits

FinMind API uses token-based authentication with different rate limits for authenticated vs. anonymous users.

**Rate Limits:**
- **Anonymous**: 300 requests/hour
- **Authenticated** (with token): 600 requests/hour

**Authentication Flow:**
```python
# Initialize with token
dl = DataLoader(token="your_token_here")

# Token is automatically used in all requests
# via login_by_token() called in __init__
```

The token is obtained by:
1. Registering at https://finmindtrade.com/
2. Verifying email address
3. Logging in to retrieve token from account page

**Sources:** [README.md:143-147](), [FinMind/data/data_loader.py:10-12](), [tests/data/test_data_loader.py:10-16]()

---

## Data Interchange Format

All data methods return `pandas.DataFrame` objects with consistent column naming conventions.

**Column Naming Patterns:**
- **Dates**: `date` (string format "YYYY-MM-DD")
- **Identifiers**: `stock_id`, `futures_id`, `option_id`
- **Prices**: `open`, `high`, `low`, `close`
- **Volumes**: `Trading_Volume`, `volume`
- **Financial Metrics**: PascalCase (e.g., `MarginPurchaseBuy`, `ForeignInvestmentShares`)

**Example Output:**
```
         date stock_id  Trading_Volume  ...  close  spread  Trading_turnover
0  2020-03-10     2330        74869130  ...  307.0     1.5             30268
1  2020-03-11     2330        64923710  ...  302.0    -5.0             27176
```

This consistent format enables:
- Easy DataFrame merging across datasets
- Predictable column access in strategies
- Seamless integration with visualization functions

**Sources:** [tests/data/test_data_loader.py:30-56](), [FinMind/data/data_loader.py:84-95]()

---

## Distribution and Versioning

FinMind uses semantic versioning extracted from Git tags during the CI/CD process.

**Version Management:**
```python
# In setup.py
_version = os.environ.get("CI_COMMIT_TAG", "0.0.1.dev2")

setup(
    name="finmind",
    version=_version,
    # ...
)
```

**Release Process:**
1. Developer creates Git tag (e.g., `v1.2.3`)
2. GitHub Actions detects tag push
3. CI builds wheel with Python 3.7 (minimum supported)
4. Package published to PyPI via `twine upload`
5. Users install via `pip install FinMind`

**Supported Python Versions:**
- Matrix testing: Python 3.7, 3.8, 3.9, 3.10
- Minimum build version: Python 3.7

**Sources:** [setup.py:1-52](), [Makefile:19-23]()

---

## Testing Strategy

The codebase uses `pytest` for comprehensive integration testing with real API calls.

**Test Organization:**
```
tests/
├── data/
│   ├── test_data_loader.py      # 50+ dataset method tests
│   └── test_real_time_data_loader.py  # Snapshot/tick tests
└── (other test modules)
```

**Test Pattern:**
```python
def test_taiwan_stock_daily(data_loader):
    stock_price = data_loader.taiwan_stock_daily(
        "2330", "2018-01-01", "2021-03-06"
    )
    assert_data(
        stock_price,
        ["date", "stock_id", "Trading_Volume", ...]
    )
```

Tests verify:
- Correct column schema
- Non-empty DataFrame returned
- API authentication works
- Async request functionality

**Sources:** [tests/data/test_data_loader.py:1-210](), [tests/data/test_real_time_data_loader.py:1-172]()

---

## Extension Points

The architecture provides several extension points for customization:

1. **Custom Strategies**: Inherit `Strategy` base class and implement `create_trade_sign()`
2. **New Datasets**: Add enum to `Dataset` and method to `DataLoader`
3. **Additional Indicators**: Extend `DataLoader.feature` class
4. **Custom Visualizations**: Add functions to `plotting` module
5. **New Data Sources**: Create crawler classes in `FinMind.crawler`

**Example Custom Strategy:**
```python
class MyStrategy(Strategy):
    def create_trade_sign(self, stock_price: pd.DataFrame) -> pd.DataFrame:
        # Implement custom logic
        stock_price['signal'] = ...
        return stock_price
```

**Sources:** Referenced in overview diagrams, detailed in [Strategy Framework](#3.2)

---

# Page: Data Access Layer

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/data/finmind_api.py](FinMind/data/finmind_api.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [FinMind/utility/request.py](FinMind/utility/request.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_finmind_api.py](tests/data/test_finmind_api.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)
- [tests/utility/test_request.py](tests/utility/test_request.py)

</details>



The Data Access Layer provides comprehensive access to 50+ financial datasets covering Taiwan stocks, futures, options, US markets, and economic indicators. This layer abstracts HTTP communication, authentication, versioning, and data formatting, delivering data as pandas DataFrames. The architecture supports both historical data retrieval and real-time streaming, with synchronous and asynchronous request modes for efficient bulk operations.

## System Components

The Data Access Layer consists of four primary subsystems:

| Component | Purpose | Details |
|-----------|---------|---------|
| **DataLoader / FinMindApi** | Historical data retrieval via REST API | 50+ typed methods, sync/async support, authentication, versioning | See [DataLoader and FinMindApi](#2.1) |
| **DataSubscriber** | Real-time streaming via WebSocket | Tick-level and bid/ask data for stocks, futures, options | See [Real-time Data Subscription](#2.2) |
| **Dataset Catalog** | Schema definitions and enumeration | `Dataset` enum, field validation, data structures | See [Dataset Catalog and Schemas](#2.3) |
| **Data Crawlers** | Web scraping supplements | Government bonds, commodities data from non-API sources | See [Data Crawlers](#2.4) |

### Architecture Diagram: Data Access Layer Components

```mermaid
graph TB
    subgraph External["External Data Sources"]
        API["FinMind REST API<br/>api.finmindtrade.com/api"]
        WS["WebSocket Endpoints<br/>Real-time Feeds"]
        WEB["Web Sources<br/>Government Sites"]
    end
    
    subgraph DataAccess["Data Access Layer"]
        subgraph Historical["Historical Data (2.1)"]
            FMA["FinMindApi<br/>Base HTTP Client"]
            DL["DataLoader<br/>50+ Dataset Methods"]
            REQ["request_get()<br/>async_request_get()"]
        end
        
        subgraph Realtime["Real-time Data (2.2)"]
            DS["DataSubscriber<br/>WebSocket Client"]
        end
        
        subgraph Schema["Schema & Validation (2.3)"]
            ENUM["Dataset Enum<br/>129 Datasets"]
            VALID["Pydantic Schemas<br/>Field Validation"]
        end
        
        subgraph Crawl["Web Scraping (2.4)"]
            GB["GovBondsCrawler<br/>get_government_bonds_yield()"]
            COMM["CommoditiesCrawler<br/>get_crude_oil_prices()"]
        end
    end
    
    subgraph Output["Data Consumers"]
        BT["BackTest Engine"]
        STRAT["Strategy Classes"]
        USER["User Analysis"]
    end
    
    API -->|"HTTPS"| FMA
    API -->|"HTTPS"| REQ
    WS -->|"WSS"| DS
    WEB -->|"HTTP Scraping"| GB
    WEB -->|"HTTP Scraping"| COMM
    
    FMA -->|"inherits"| DL
    DL -->|"uses"| REQ
    DL -->|"references"| ENUM
    DS -->|"references"| ENUM
    GB -->|"scrapes"| VALID
    COMM -->|"scrapes"| VALID
    
    DL -->|"pd.DataFrame"| BT
    DL -->|"pd.DataFrame"| STRAT
    DL -->|"pd.DataFrame"| USER
    DS -->|"pd.DataFrame"| USER
    GB -->|"pd.DataFrame"| DL
    COMM -->|"pd.DataFrame"| DL
```

Sources:
- [FinMind/data/data_loader.py:9-13]()
- [FinMind/data/finmind_api.py:15-31]()
- [FinMind/schema/data.py:1-163]()
- [FinMind/utility/request.py:16-156]()

## Data Retrieval Patterns

The Data Access Layer supports three primary data retrieval patterns:

### Pattern 1: Synchronous Historical Data

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant FinMindApi
    participant request_get
    participant API["api.finmindtrade.com"]
    
    User->>DataLoader: "taiwan_stock_daily('2330', ...)"
    DataLoader->>FinMindApi: "get_data(Dataset.TaiwanStockPrice, ...)"
    FinMindApi->>FinMindApi: "_compatible_api_version()"
    FinMindApi->>request_get: "HTTP GET with params"
    request_get->>API: "HTTPS Request + Bearer Token"
    API-->>request_get: "JSON Response"
    request_get-->>FinMindApi: "response.json()"
    FinMindApi-->>DataLoader: "pd.DataFrame(data)"
    DataLoader-->>User: "pandas DataFrame"
```

Sources:
- [FinMind/data/data_loader.py:68-105]()
- [FinMind/data/finmind_api.py:118-175]()
- [FinMind/utility/request.py:16-65]()

### Pattern 2: Asynchronous Bulk Retrieval

For fetching data across multiple securities, asynchronous requests reduce total time from O(N) sequential requests to O(1) concurrent batch:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant FinMindApi
    participant async_request_get
    participant ThreadPool["ThreadPoolExecutor"]
    participant API["api.finmindtrade.com"]
    
    User->>DataLoader: "taiwan_stock_tick(stock_id_list=[...], use_async=True)"
    DataLoader->>FinMindApi: "_get_data_with_async(data_id_list=[...])"
    FinMindApi->>FinMindApi: "Build params_list for each stock_id"
    FinMindApi->>async_request_get: "params_list, max_concurrency"
    async_request_get->>ThreadPool: "Create asyncio.Semaphore(max_concurrency)"
    
    loop For each batch
        ThreadPool->>API: "Concurrent HTTP requests"
        API-->>ThreadPool: "JSON responses"
    end
    
    async_request_get-->>FinMindApi: "List[Response]"
    FinMindApi->>FinMindApi: "Combine all data into single list"
    FinMindApi-->>DataLoader: "pd.DataFrame(combined_data)"
    DataLoader-->>User: "pandas DataFrame"
```

Sources:
- [FinMind/data/finmind_api.py:177-218]()
- [FinMind/utility/request.py:93-156]()
- [tests/data/test_data_loader.py:735-769]()

### Pattern 3: Real-time WebSocket Streaming

Real-time tick data is delivered via WebSocket connections with callback-based processing (see [Real-time Data Subscription](#2.2) for details):

```mermaid
graph LR
    User["User Code"] -->|"subscribe()"| DataSubscriber
    DataSubscriber -->|"WSS Connect"| WS["WebSocket Server"]
    WS -->|"Tick Data Stream"| DataSubscriber
    DataSubscriber -->|"on_message callback"| Handler["User Handler Function"]
```

Sources:
- [FinMind/data/finmind_api.py:263-347]()

## Quick Start: Basic Usage

### Authentication and DataLoader Initialization

The `DataLoader` class provides the primary interface for historical data retrieval. Authentication uses API tokens stored in `Authorization: Bearer <token>` headers:

```python
from FinMind.data import DataLoader

# Initialize with token (recommended)
dl = DataLoader(token="YOUR_API_TOKEN")

# Check rate limits
print(f"Usage: {dl.api_usage}/{dl.api_usage_limit}")  # e.g., "45/600"
```

Sources:
- [FinMind/data/data_loader.py:10-13]()
- [FinMind/data/finmind_api.py:16-30, 71-87]()

### Retrieving Historical Data

All dataset methods return pandas DataFrames with typed columns documented in docstrings:

```python
# Taiwan stock price data
price_df = dl.taiwan_stock_daily(
    stock_id="2330",           # TSMC
    start_date="2023-01-01",
    end_date="2023-12-31"
)
# Returns: date, stock_id, Trading_Volume, open, max, min, close, spread, ...

# Institutional investor activity
inst_df = dl.taiwan_stock_institutional_investors(
    stock_id="2330",
    start_date="2023-01-01"
)
# Returns: date, stock_id, buy, sell, name (Foreign/Investment Trust/Dealer)

# Financial statements (supports quarterly notation)
financials_df = dl.taiwan_stock_financial_statement(
    stock_id="2330",
    start_date="2023-Q1",      # Quarterly format
    end_date="2023-Q4"
)
# Returns: date, stock_id, type, value, origin_name
```

Sources:
- [FinMind/data/data_loader.py:68-105, 390-422, 641-675]()
- [tests/data/test_data_loader.py:170-189, 321-326, 372-400]()

### Asynchronous Bulk Retrieval

For fetching data across multiple securities, enable `use_async=True` to parallelize requests:

```python
# Fetch tick data for multiple stocks concurrently
stock_id_list = ["2330", "2317", "2454", "0050", "0056"]
tick_df = dl.taiwan_stock_tick(
    stock_id_list=stock_id_list,
    date="2023-05-15",
    use_async=True  # Concurrent requests
)
# Significantly faster than sequential requests for large lists
```

Sources:
- [FinMind/data/data_loader.py:146-177]()
- [tests/data/test_data_loader.py:772-809]()

## Dataset Categories

The Data Access Layer provides 50+ dataset methods organized into logical categories. Each method corresponds to a `Dataset` enum value and returns a specific schema:

### Taiwan Stock Market Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_info()` | `TaiwanStockInfo` | Stock listing information | `stock_id`, `stock_name`, `industry_category`, `type` |
| `taiwan_stock_daily()` | `TaiwanStockPrice` | Daily OHLCV price data | `date`, `open`, `high`, `low`, `close`, `Trading_Volume` |
| `taiwan_stock_tick()` | `TaiwanStockPriceTick` | Intraday tick-level trades | `date`, `Time`, `deal_price`, `volume`, `TickType` |
| `taiwan_stock_per_pbr()` | `TaiwanStockPER` | Valuation ratios | `date`, `dividend_yield`, `PER`, `PBR` |

Sources:
- [FinMind/data/data_loader.py:15-29, 68-105, 146-177, 179-211]()
- [FinMind/schema/data.py:34, 15, 24, 14]()

### Institutional and Chip Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_institutional_investors()` | `TaiwanStockInstitutionalInvestorsBuySell` | Three major institutional investors | `date`, `buy`, `sell`, `name` (Foreign/Trust/Dealer) |
| `taiwan_stock_margin_purchase_short_sale()` | `TaiwanStockMarginPurchaseShortSale` | Margin trading activity | `MarginPurchaseBuy`, `ShortSaleSell`, `*TodayBalance` |
| `taiwan_stock_shareholding()` | `TaiwanStockShareholding` | Foreign ownership limits | `ForeignInvestmentShares`, `ForeignInvestmentSharesRatio` |

Sources:
- [FinMind/data/data_loader.py:390-422, 319-362, 447-487]()
- [FinMind/schema/data.py:7-9, 18, 13]()

### Financial Statements

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_stock_balance_sheet()` | `TaiwanStockBalanceSheet` | Assets and liabilities | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_financial_statement()` | `TaiwanStockFinancialStatements` | Income statement | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_cash_flows_statement()` | `TaiwanStockCashFlowsStatement` | Cash flow statement | `date`, `type`, `value`, `origin_name` |
| `taiwan_stock_month_revenue()` | `TaiwanStockMonthRevenue` | Monthly revenue | `revenue`, `revenue_month`, `revenue_year` |

Sources:
- [FinMind/data/data_loader.py:677-711, 641-675, 605-639, 803-851]()
- [FinMind/schema/data.py:5-6, 16-17]()

### Futures and Options

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `taiwan_futures_daily()` | `TaiwanFuturesDaily` | Daily futures prices | `future_id`, `contract_date`, `open`, `close`, `settlement_price` |
| `taiwan_option_daily()` | `TaiwanOptionDaily` | Daily options prices | `option_id`, `contract_date`, `strike_price`, `call_put` |
| `taiwan_futures_institutional_investors()` | `TaiwanFuturesInstitutionalInvestors` | Futures positions by institution | `long_deal_volume`, `short_deal_volume`, `*_open_interest_balance` |

Sources:
- [FinMind/data/data_loader.py:942-982, 984-1024, 1330-1371]()
- [FinMind/schema/data.py:28-29, 55]()

### US Stock Data

| Method | Dataset Enum | Description | Key Columns |
|--------|--------------|-------------|-------------|
| `us_stock_info()` | `USStockInfo` | US stock listings | `stock_id`, `stock_name`, `Country`, `MarketCap`, `Subsector` |
| `us_stock_price()` | `USStockPrice` | Daily US stock prices | `date`, `Open`, `High`, `Low`, `Close`, `Adj_Close`, `Volume` |

Sources:
- [FinMind/data/data_loader.py:1619-1627, 1629-1649]()
- [FinMind/schema/data.py:48, 32]()

### Economic Indicators

| Method | Dataset Enum | Description |
|--------|--------------|-------------|
| `taiwan_exchange_rate()` | `TaiwanExchangeRate` | TWD exchange rates |
| `exchange_rate()` | `ExchangeRate` | Global currency pairs |
| `gold_price()` | `GoldPrice` | Gold spot prices |
| `crude_oil_prices()` | `CrudeOilPrices` | Crude oil prices |
| `interest_rate()` | `InterestRate` | Central bank rates |

Sources:
- [FinMind/data/data_loader.py:1496-1594]()
- [FinMind/schema/data.py:20-23, 46-47]()

For a complete catalog with field schemas, see [Dataset Catalog and Schemas](#2.3).

## API Versioning and Compatibility

The FinMind API supports two versions (`v3` and `v4`) with parameter name differences. The `FinMindApi` class automatically translates parameters based on the configured version:

### Version Translation Logic

| v3 Parameter | v4 Parameter | Translation Function |
|--------------|--------------|----------------------|
| `date` | `start_date` | `_compatible_api_version()` |
| `stock_id` | `data_id` | `_compatible_api_version()` |

```python
# Internal translation example (automatic)
# User calls: dl.get_data(dataset="TaiwanStockPrice", data_id="2330", start_date="2023-01-01")

# If api_version == "v3":
#   Translated to: {"dataset": "...", "stock_id": "2330", "date": "2023-01-01"}
# If api_version == "v4":
#   Sent as: {"dataset": "...", "data_id": "2330", "start_date": "2023-01-01"}
```

The default version is `v4`. Users can change it via:

```python
dl = DataLoader(token="...")
dl.api_version = "v3"  # Switch to legacy version
```

Sources:
- [FinMind/data/finmind_api.py:21, 59-69, 89-108]()

## Request Management and Retry Logic

The underlying HTTP layer provides robust error handling and automatic retries:

### Synchronous Request Flow

The `request_get()` function in [FinMind/utility/request.py:16-65]() implements retry logic with exponential backoff:

```python
# Pseudo-code for request_get() behavior
for retry_times in range(1, max_retry_times + 1):
    try:
        response = session.get(url, params=params, timeout=timeout)
        if response.status_code == 504:
            time.sleep(retry_times * 0.1)  # Exponential backoff
        else:
            break  # Success
    except (ConnectionError, SSLError, ReadTimeout):
        time.sleep(retry_times * 0.1)  # Retry
```

Default: `max_retry_times=10`, `timeout=60` seconds.

Sources:
- [FinMind/utility/request.py:16-65]()

### Asynchronous Request Flow

The `async_request_get()` function manages concurrent requests with:
- **Semaphore-based concurrency control**: Limits simultaneous requests
- **Batch processing**: Processes `params_list` in chunks (default `batch_size=10`)
- **Auto-tuning**: Adjusts `max_concurrency` based on CPU count (`cpu_count * 2`)

```python
# Configuration for async requests
max_concurrency = max(1, os.cpu_count() * 2)  # Default: auto-tuned
semaphore = asyncio.Semaphore(max_concurrency)

# Progress tracking via tqdm
pbar = tqdm(total=len(params_list))
```

Sources:
- [FinMind/utility/request.py:93-156]()
- [tests/utility/test_request.py:9-44]()

## Data Flow to Consumers

Data retrieved from the Data Access Layer flows to three primary consumer types:

### Flow Diagram: From API to Analysis

```mermaid
graph LR
    subgraph "Data Access Layer"
        DL["DataLoader<br/>50+ Methods"]
        DS["DataSubscriber<br/>Real-time"]
    end
    
    subgraph "Data Consumers"
        BT["BackTest.simulate()<br/>Strategy Backtesting"]
        STRAT["Strategy.create_trade_sign()<br/>Signal Generation"]
        PLOT["plotting.kline()<br/>Visualization"]
        USER["User pd.DataFrame<br/>Analysis"]
    end
    
    DL -->|"Historical OHLCV"| BT
    DL -->|"Price + Indicators"| STRAT
    DL -->|"Price + Institutional"| PLOT
    DL -->|"Any Dataset"| USER
    DS -->|"Real-time Ticks"| STRAT
    DS -->|"Streaming Data"| USER
```

Sources:
- [FinMind/data/data_loader.py:9-13]()
- Diagram references from system overview

### Integration with Backtesting

The `BackTest` engine consumes DataLoader output directly:

```python
from FinMind.data import DataLoader
from FinMind.BackTest import BackTest

dl = DataLoader(token="...")

# Step 1: Fetch stock price data
stock_price = dl.taiwan_stock_daily(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2021-01-01"
)

# Step 2: Run backtest with strategy
obj = BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2021-01-01",
    trader_fund=500000,
    fee=0.001425,
)
obj.add_strategy(...)
obj.simulate(stock_price)  # Pass DataFrame directly

# Output: trade_detail, final_stats, compare_market
```

See [Trading Strategies and Backtesting](#3) for details.

Sources:
- [FinMind/data/data_loader.py:68-105]()
- Referenced from BackTest documentation

## Rate Limits and Best Practices

### API Usage Limits

The FinMind API enforces hourly rate limits based on account status:

| Account Type | Requests per Hour | Check Method |
|--------------|-------------------|--------------|
| Anonymous (no token) | 300 | N/A |
| Authenticated (with token) | 600 | `dl.api_usage` / `dl.api_usage_limit` |

Usage monitoring:

```python
print(f"Current usage: {dl.api_usage}/{dl.api_usage_limit}")
# Example output: "Current usage: 127/600"
```

Sources:
- [FinMind/data/finmind_api.py:32-56]()
- [tests/data/test_finmind_api.py:15-20]()

### Performance Optimization Guidelines

| Scenario | Recommendation | Rationale |
|----------|----------------|-----------|
| Single stock, short period | Use synchronous `use_async=False` (default) | Lower overhead for single request |
| Multiple stocks, any period | Use `use_async=True` with `stock_id_list` | Parallel requests reduce total time |
| Repeated analysis | Cache DataFrames locally (pickle/parquet) | Avoid redundant API calls |
| Large date ranges | Split into monthly chunks | Reduce response size and timeout risk |
| Tick data | Use `taiwan_stock_tick_snapshot()` for latest only | WebSocket for continuous streaming (see [Real-time Data Subscription](#2.2)) |

### Error Handling Patterns

```python
import pandas as pd

# Always check for empty DataFrames
df = dl.taiwan_stock_daily(stock_id="INVALID", start_date="2023-01-01")
if df.empty:
    print("No data returned - check stock_id and date range")

# Handle API errors with try/except
try:
    df = dl.taiwan_stock_daily(stock_id="2330", start_date="2023-01-01", timeout=30)
except Exception as e:
    print(f"API request failed: {e}")
```

Sources:
- [FinMind/utility/request.py:61-65]()
- [tests/data/test_data_loader.py:130-136]()

## Implementation Details

The Data Access Layer implementation consists of:

1. **FinMindApi Class**: Handles low-level API communication
   - Manages authentication tokens
   - Constructs API requests with proper parameters
   - Handles API version compatibility
   - Processes API responses into DataFrames

2. **DataLoader Class**: Provides domain-specific methods
   - Inherits from FinMindApi
   - Adds a large collection of specialized methods for different data types
   - Each method is properly documented with parameter and return value descriptions

3. **Dataset Enum**: Defines valid dataset identifiers
   - Used to specify which dataset to request from the API
   - Ensures consistency in dataset naming

Sources:
- [FinMind/data/finmind_api.py:18-304]()
- [FinMind/data/data_loader.py:9-1693]()
- [FinMind/schema/data.py:4-118]()

---

# Page: DataLoader and FinMindApi

# DataLoader and FinMindApi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/data/finmind_api.py](FinMind/data/finmind_api.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [FinMind/utility/request.py](FinMind/utility/request.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_finmind_api.py](tests/data/test_finmind_api.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)
- [tests/utility/test_request.py](tests/utility/test_request.py)

</details>



## Purpose and Scope

This document describes the data acquisition layer's core components: the `FinMindApi` HTTP client and the `DataLoader` class that provides 50+ dataset-specific methods. These classes form the foundation for retrieving financial data from the FinMind API at `https://api.finmindtrade.com`.

For information about available datasets and their schemas, see [Dataset Catalog and Schemas](#2.3). For real-time WebSocket data streaming, see [Real-time Data Subscription](#2.2).

---

## Architecture Overview

The data access layer uses an inheritance-based design where `DataLoader` extends `FinMindApi` to provide specialized dataset methods while inheriting HTTP client functionality.

```mermaid
graph TB
    User["User Code"]
    DL["DataLoader<br/>50+ dataset methods<br/>taiwan_stock_daily()<br/>taiwan_futures_daily()"]
    FMA["FinMindApi<br/>HTTP Client Base<br/>get_data()<br/>login_by_token()"]
    Session["requests.Session<br/>Connection pooling<br/>Auth headers"]
    ReqUtil["request_get()<br/>async_request_get()"]
    API["FinMind REST API<br/>api.finmindtrade.com"]
    
    User -->|"1. dl = DataLoader(token)"| DL
    User -->|"2. df = dl.taiwan_stock_daily()"| DL
    DL -->|"inherits from"| FMA
    DL -->|"3. calls get_data(Dataset.TaiwanStockPrice)"| FMA
    FMA -->|"4. uses"| Session
    FMA -->|"5. calls"| ReqUtil
    ReqUtil -->|"6. HTTP GET"| API
    API -->|"7. JSON response"| ReqUtil
    ReqUtil -->|"8. Response"| FMA
    FMA -->|"9. pd.DataFrame"| DL
    DL -->|"10. pd.DataFrame"| User
    
    style DL fill:#f9f9f9
    style FMA fill:#f9f9f9
```

**Sources:** [FinMind/data/data_loader.py:9-13](), [FinMind/data/finmind_api.py:15-30]()

---

## FinMindApi: HTTP Client Foundation

### Class Structure and Initialization

`FinMindApi` is the base HTTP client that manages authentication, API versioning, and request execution.

| Attribute | Type | Description |
|-----------|------|-------------|
| `__api_token` | str | Bearer token for authentication |
| `__api_url` | str | Base URL: `https://api.finmindtrade.com/api` |
| `__api_version` | str | API version (`v3` or `v4`), default `v4` |
| `__session` | requests.Session | HTTP session with connection pooling |
| `__device` | str | Client identifier: `"package"` |

```mermaid
graph LR
    Init["__init__(token)"]
    Session["requests.Session"]
    Headers["Authorization:<br/>Bearer token"]
    
    Init -->|"creates"| Session
    Init -->|"sets"| Headers
    Session -->|"includes"| Headers
    
    style Init fill:#f9f9f9
```

**Authentication Setup:**

[FinMind/data/finmind_api.py:16-30]() shows the initialization process:
1. Token is stored as `__api_token`
2. A `requests.Session` is created for connection pooling
3. If token is provided, Authorization header is set: `Bearer {token}`
4. Default API version is set to `v4`

**Login Method:**

[FinMind/data/finmind_api.py:71-87]() implements `login_by_token()`:
- Updates session headers with new token
- Validates token by calling `/v2/user_info`
- Returns `True` on success, raises exception on failure

**Rate Limit Properties:**

[FinMind/data/finmind_api.py:32-56]() provides properties to check API usage:
- `api_usage`: Current request count
- `api_usage_limit`: Maximum allowed requests (300 without token, 600 with token)

**Sources:** [FinMind/data/finmind_api.py:15-87](), [tests/data/test_finmind_api.py:9-20]()

---

### API Versioning and Compatibility

The API supports two versions (`v3` and `v4`) with different parameter naming conventions. `FinMindApi` automatically translates parameters.

```mermaid
graph TB
    UserParams["User Parameters<br/>stock_id, start_date"]
    CompatAPI["_compatible_api_version()"]
    CompatEndpoint["_compatible_endpoints_param()"]
    V3["v3 API<br/>date, stock_id"]
    V4["v4 API<br/>start_date, data_id"]
    
    UserParams --> CompatAPI
    CompatAPI -->|"if api_version=='v3'"| V3Convert["stock_id→stock_id<br/>start_date→date"]
    CompatAPI -->|"if api_version=='v4'"| V4Convert["date→start_date"]
    V3Convert --> CompatEndpoint
    V4Convert --> CompatEndpoint
    CompatEndpoint -->|"special datasets"| Special["TaiwanStockTradingDailyReport<br/>start_date→date"]
    CompatEndpoint --> Final["Final Parameters"]
    Special --> Final
    
    style CompatAPI fill:#f9f9f9
    style CompatEndpoint fill:#f9f9f9
```

**Parameter Translation Rules:**

[FinMind/data/finmind_api.py:89-98]() - `_compatible_api_version()`:
- **v3 → v4:** `start_date` becomes `date`, `data_id` becomes `stock_id`
- **v4 → v3:** `date` becomes `start_date`

[FinMind/data/finmind_api.py:100-107]() - `_compatible_endpoints_param()`:
- Special handling for `TaiwanStockTradingDailyReport` and `TaiwanStockWarrantTradingDailyReport`
- These endpoints use `date` instead of `start_date` regardless of API version

**URL Dispatching:**

[FinMind/data/finmind_api.py:109-116]() - `_dispatcher_url()`:

| Dataset | URL |
|---------|-----|
| `TaiwanStockTradingDailyReportSecIdAgg` | `/v4/taiwan_stock_trading_daily_report_secid_agg` |
| `TaiwanStockTradingDailyReport` | `/v4/taiwan_stock_trading_daily_report` |
| `TaiwanStockWarrantTradingDailyReport` | `/v4/taiwan_stock_warrant_trading_daily_report` |
| All others | `/v4/data` (generic endpoint) |

**Sources:** [FinMind/data/finmind_api.py:89-116]()

---

### Synchronous Request Execution

The `get_data()` method is the primary interface for fetching data synchronously.

```mermaid
graph TB
    GetData["get_data(dataset, data_id, start_date, end_date)"]
    BuildParams["Build params dict<br/>dataset, data_id, start_date<br/>end_date, user_id, password"]
    CompatAPI["_compatible_api_version()"]
    CompatEndpoint["_compatible_endpoints_param()"]
    Dispatcher["_dispatcher_url()"]
    RequestGet["request_get(session, url, params)"]
    Retry["Retry logic<br/>max_retry_times=10"]
    Response["JSON response"]
    DataFrame["pd.DataFrame(data)"]
    
    GetData --> BuildParams
    BuildParams --> CompatAPI
    CompatAPI --> CompatEndpoint
    CompatEndpoint --> Dispatcher
    Dispatcher --> RequestGet
    RequestGet --> Retry
    Retry -->|"status 504<br/>ConnectionError<br/>SSLError<br/>ReadTimeout"| Retry
    Retry --> Response
    Response --> DataFrame
    
    style GetData fill:#f9f9f9
    style RequestGet fill:#f9f9f9
```

**Method Signature:**

[FinMind/data/finmind_api.py:118-175]()
```python
def get_data(
    self,
    dataset: Dataset,
    data_id: str = "",
    securities_trader_id: str = "",
    stock_id: str = "",
    start_date: str = "",
    data_id_list: typing.List[str] = None,
    securities_trader_id_list: typing.List[str] = None,
    end_date: str = "",
    timeout: int = 60,
    use_async: bool = False,
    max_retry_times: int = 30,
) -> pd.DataFrame
```

**Parameters:**
- `dataset`: Dataset enum value (e.g., `Dataset.TaiwanStockPrice`)
- `data_id`: Primary identifier (stock_id, futures_id, etc.)
- `start_date` / `end_date`: Date range in format `YYYY-MM-DD`
- `timeout`: Request timeout in seconds
- `use_async`: Enable asynchronous batch requests
- `max_retry_times`: Maximum retry attempts

**Request Retry Logic:**

[FinMind/utility/request.py:16-65]() implements `request_get()`:
- Retries up to `max_retry_times` (default 10)
- Handles HTTP 504 Gateway Timeout
- Catches `ConnectionError`, `SSLError`, `ReadTimeout`, `ChunkedEncodingError`
- Exponential backoff: sleeps `retry_times * 0.1` seconds
- Raises exception if final status code is not 200

**Sources:** [FinMind/data/finmind_api.py:118-175](), [FinMind/utility/request.py:16-65](), [tests/data/test_data_loader.py:19-56]()

---

### Asynchronous Request Execution

For bulk data fetching across multiple identifiers, async mode reduces total execution time from O(N) sequential requests to O(1) parallel processing.

```mermaid
graph TB
    GetDataAsync["get_data(use_async=True, data_id_list)"]
    BuildParamsList["Build params list<br/>for each data_id"]
    AsyncReq["async_request_get()"]
    ThreadPool["ThreadPoolExecutor<br/>max_workers = cpu_count * 2"]
    Semaphore["asyncio.Semaphore<br/>max_concurrency"]
    Batch["Process in batches<br/>batch_size=10"]
    LoopRunGet["_loop_run_get()<br/>wraps request_get"]
    Merge["Merge all responses"]
    DataFrame["pd.DataFrame"]
    
    GetDataAsync --> BuildParamsList
    BuildParamsList --> AsyncReq
    AsyncReq --> ThreadPool
    AsyncReq --> Semaphore
    AsyncReq --> Batch
    Batch --> LoopRunGet
    LoopRunGet -->|"concurrent execution"| LoopRunGet
    LoopRunGet --> Merge
    Merge --> DataFrame
    
    style AsyncReq fill:#f9f9f9
```

**Async Implementation:**

[FinMind/data/finmind_api.py:177-218]() - `_get_data_with_async()`:
1. Creates parameter dictionary for each `data_id` in the list
2. Calls `async_request_get()` with the parameter list
3. Merges JSON responses from all requests
4. Returns combined DataFrame

[FinMind/utility/request.py:93-156]() - `async_request_get()`:
- **Auto-tuning:** Sets `max_concurrency = cpu_count * 2` by default
- **Batching:** Processes requests in batches of 10 to avoid overwhelming the event loop
- **Semaphore:** Limits concurrent tasks using `asyncio.Semaphore`
- **ThreadPoolExecutor:** Wraps synchronous `request_get()` to run in thread pool
- **Progress bar:** Uses `tqdm` to display progress

**Performance Characteristics:**

[tests/data/test_data_loader.py:735-770]() demonstrates async performance:
- Test fetches KBar data for 30 stocks on a single date
- Sequential requests would take ~30 * 2 seconds = 60 seconds
- Async mode completes in ~65 seconds (comment on line 767)
- Result contains 300+ records across multiple stock IDs

**Special Async Variants:**

[FinMind/data/finmind_api.py:220-261]() - `_get_data_with_async_with_securities_trader_id()`:
- Same async pattern but iterates over `securities_trader_id_list`
- Used for trading daily reports by broker

**Sources:** [FinMind/data/finmind_api.py:177-261](), [FinMind/utility/request.py:68-156](), [tests/data/test_data_loader.py:735-809]()

---

### Special Endpoint Methods

Three methods handle real-time snapshot data with simplified URLs.

**Method Signatures:**

[FinMind/data/finmind_api.py:263-347]()

| Method | Endpoint | Data Type |
|--------|----------|-----------|
| `get_taiwan_stock_tick_snapshot()` | `/v4/taiwan_stock_tick_snapshot` | Stock real-time quotes |
| `get_taiwan_futures_snapshot()` | `/v4/taiwan_futures_snapshot` | Futures real-time quotes |
| `get_taiwan_options_snapshot()` | `/v4/taiwan_options_snapshot` | Options real-time quotes |

These methods bypass the generic `/data` endpoint and use specialized URLs for snapshot data.

**Utility Methods:**

[FinMind/data/finmind_api.py:349-378]()

| Method | Purpose | Endpoint |
|--------|---------|----------|
| `get_datalist(dataset)` | Lists available IDs for a dataset | `/v4/datalist` |
| `translation(dataset)` | Maps Chinese column names to English | `/v4/translation` |

[tests/data/test_data_loader.py:59-116]() shows `get_datalist()` returning currency codes for `TaiwanExchangeRate` dataset and `translation()` mapping field names.

**Sources:** [FinMind/data/finmind_api.py:263-378](), [tests/data/test_data_loader.py:59-116]()

---

## DataLoader: Dataset-Specific Methods

`DataLoader` inherits from `FinMindApi` and provides 50+ convenience methods, each tailored to a specific dataset with appropriate parameter names and documentation.

### Class Structure

```mermaid
graph TB
    DL["DataLoader"]
    FMA["FinMindApi"]
    Feature["Feature class<br/>add_kline_institutional_investors()<br/>add_kline_margin_purchase_short_sale()"]
    
    DL -->|"inherits"| FMA
    DL -->|"self.feature = Feature(self)"| Feature
    
    Methods["50+ Dataset Methods"]
    taiwan_stock_daily["taiwan_stock_daily()"]
    taiwan_stock_tick["taiwan_stock_tick()"]
    taiwan_futures_daily["taiwan_futures_daily()"]
    taiwan_option_daily["taiwan_option_daily()"]
    taiwan_stock_balance_sheet["taiwan_stock_balance_sheet()"]
    us_stock_price["us_stock_price()"]
    
    DL --> Methods
    Methods --> taiwan_stock_daily
    Methods --> taiwan_stock_tick
    Methods --> taiwan_futures_daily
    Methods --> taiwan_option_daily
    Methods --> taiwan_stock_balance_sheet
    Methods --> us_stock_price
    
    style DL fill:#f9f9f9
```

[FinMind/data/data_loader.py:9-13]() - Constructor:
```python
class DataLoader(FinMindApi):
    def __init__(self, token: str = ""):
        super(DataLoader, self).__init__(token=token)
        self.login_by_token(api_token=token)
        self.feature = Feature(self)
```

The constructor:
1. Calls `FinMindApi.__init__()` to initialize HTTP client
2. Logs in with the provided token
3. Creates a `Feature` instance for data enrichment (documented separately)

**Sources:** [FinMind/data/data_loader.py:9-13]()

---

### Method Pattern and Structure

All dataset methods follow a consistent pattern:

```mermaid
graph LR
    Method["Dataset Method<br/>taiwan_stock_daily()"]
    Params["User-friendly parameters<br/>stock_id, start_date, end_date"]
    GetData["self.get_data()"]
    DatasetEnum["Dataset.TaiwanStockPrice"]
    ParamMap["Parameter mapping<br/>data_id=stock_id"]
    DataFrame["pd.DataFrame"]
    
    Method --> Params
    Params --> ParamMap
    ParamMap --> GetData
    GetData --> DatasetEnum
    GetData --> DataFrame
    
    style Method fill:#f9f9f9
```

**Example Method - taiwan_stock_daily:**

[FinMind/data/data_loader.py:68-105]()
```python
def taiwan_stock_daily(
    self,
    stock_id: str = "",
    start_date: str = "",
    end_date: str = "",
    timeout: int = None,
    use_async: bool = False,
    stock_id_list: typing.List[str] = None,
) -> pd.DataFrame:
    """get 台灣股價資料表
    :param stock_id (str): 股票代號("2330")
    :param start_date (str): 開始日期("2018-01-01")
    :param end_date (str): 結束日期("2021-03-06")
    :param timeout (int): timeout seconds, default None
    
    :return: 台灣股價資料表 TaiwanStockPrice
    :rtype pd.DataFrame
    :rtype column date (str): 日期
    :rtype column stock_id (str): 股票代碼
    :rtype column Trading_Volume (int): 成交量
    ...
    """
    stock_price = self.get_data(
        dataset=Dataset.TaiwanStockPrice,
        data_id=stock_id,
        start_date=start_date,
        end_date=end_date,
        timeout=timeout,
        use_async=use_async,
        data_id_list=stock_id_list,
    )
    return stock_price
```

**Method Responsibilities:**
1. Accept domain-specific parameters (`stock_id` instead of generic `data_id`)
2. Document return columns and data types in docstring
3. Map parameters to `get_data()` call with appropriate `Dataset` enum
4. Return DataFrame directly

**Sources:** [FinMind/data/data_loader.py:68-105]()

---

### Common Method Parameters

All dataset methods share a similar parameter structure:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `stock_id` / `futures_id` / `option_id` | str | Primary identifier | `"2330"`, `"TX"`, `"TXO"` |
| `start_date` | str | Start date (inclusive) | `"2020-01-01"` |
| `end_date` | str | End date (inclusive) | `"2020-12-31"` |
| `date` | str | Single date for tick data | `"2020-01-15"` |
| `timeout` | int | Request timeout (seconds) | `60` |
| `use_async` | bool | Enable async batch mode | `False` |
| `stock_id_list` / `*_id_list` | List[str] | IDs for async batch | `["2330", "2317"]` |

**Date Format Handling:**

Some methods accept flexible date formats:

[FinMind/data/data_loader.py:605-639]() - `taiwan_stock_cash_flows_statement()`:
- Accepts quarterly format: `"2021-Q1"` or date format: `"2021-03-31"`
- Uses `pd.Period().asfreq("D", "end")` to convert to end-of-quarter date

[FinMind/data/data_loader.py:803-851]() - `taiwan_stock_month_revenue()`:
- Accepts monthly format: `"2021-1M"` or date format: `"2021-02-01"`
- Adds one month using `pd.offsets.MonthEnd(1)` since January revenue is announced in February

**Sources:** [FinMind/data/data_loader.py:68-851]()

---

### Dataset Method Categories

The 50+ methods are organized by data type:

**Taiwan Stock Market - Price Data:**
- `taiwan_stock_info()` - Stock overview
- `taiwan_stock_daily()` - Daily OHLCV
- `taiwan_stock_daily_adj()` - Adjusted prices
- `taiwan_stock_tick()` - Tick-level transactions
- `taiwan_stock_per_pbr()` - Valuation ratios

**Taiwan Stock Market - Chip Data (Market Participants):**
- `taiwan_stock_institutional_investors()` - Foreign/domestic institutional flows
- `taiwan_stock_margin_purchase_short_sale()` - Margin trading
- `taiwan_stock_shareholding()` - Foreign ownership
- `taiwan_stock_securities_lending()` - Securities lending

**Taiwan Stock Market - Fundamental Data:**
- `taiwan_stock_balance_sheet()` - Balance sheet
- `taiwan_stock_financial_statement()` - Income statement
- `taiwan_stock_cash_flows_statement()` - Cash flow statement
- `taiwan_stock_month_revenue()` - Monthly revenue
- `taiwan_stock_dividend()` - Dividend policy

**Taiwan Derivatives:**
- `taiwan_futures_daily()` - Futures daily data
- `taiwan_option_daily()` - Options daily data
- `taiwan_futures_institutional_investors()` - Futures institutional positions
- `taiwan_option_institutional_investors()` - Options institutional positions

**US Stock Market:**
- `us_stock_info()` - US stock overview
- `us_stock_price()` - US daily prices

**Economic Indicators:**
- `exchange_rate()` - Currency exchange rates
- `interest_rate()` - Interest rates
- `government_bonds_yield()` - Government bond yields
- `crude_oil_prices()` - Oil prices

[FinMind/schema/data.py:4-129]() contains the complete `Dataset` enum with 100+ values.

**Sources:** [FinMind/data/data_loader.py:15-1765](), [FinMind/schema/data.py:4-129]()

---

### Async Usage Pattern

Methods support batch requests via `use_async=True` and `*_id_list` parameters.

```mermaid
graph TB
    User["User Code"]
    Method["taiwan_stock_daily(use_async=True,<br/>stock_id_list=['2330', '2317', '0050'])"]
    GetData["get_data(use_async=True,<br/>data_id_list)"]
    AsyncImpl["_get_data_with_async()"]
    ParamsList["Create params for each ID"]
    AsyncReq["async_request_get()"]
    Parallel["Parallel HTTP requests"]
    Merge["Merge responses"]
    DataFrame["Single DataFrame<br/>with all stock IDs"]
    
    User --> Method
    Method --> GetData
    GetData --> AsyncImpl
    AsyncImpl --> ParamsList
    ParamsList --> AsyncReq
    AsyncReq --> Parallel
    Parallel --> Merge
    Merge --> DataFrame
    DataFrame --> User
    
    style Method fill:#f9f9f9
    style AsyncReq fill:#f9f9f9
```

**Synchronous Example:**
```python
dl = DataLoader(token="...")
df1 = dl.taiwan_stock_daily("2330", "2020-01-01", "2020-12-31")
df2 = dl.taiwan_stock_daily("2317", "2020-01-01", "2020-12-31")
df3 = dl.taiwan_stock_daily("0050", "2020-01-01", "2020-12-31")
# Total time: ~6 seconds (3 sequential requests * ~2 seconds each)
```

**Asynchronous Example:**
```python
dl = DataLoader(token="...")
df = dl.taiwan_stock_daily(
    use_async=True,
    stock_id_list=["2330", "2317", "0050"],
    start_date="2020-01-01",
    end_date="2020-12-31"
)
# Total time: ~2 seconds (3 parallel requests)
# df contains all three stocks' data
```

[tests/data/test_data_loader.py:735-770]() demonstrates async performance with 30 stocks, showing significant speedup.

**Sources:** [FinMind/data/data_loader.py:68-105](), [tests/data/test_data_loader.py:735-770]()

---

## Request Flow Architecture

Complete flow from user code to API response:

```mermaid
graph TB
    User["User: dl.taiwan_stock_daily('2330', '2020-01-01')"]
    
    subgraph DataLoader
        Method["taiwan_stock_daily()"]
    end
    
    subgraph FinMindApi
        GetData["get_data()"]
        BuildParams["Build params dict"]
        CompatV["_compatible_api_version()"]
        CompatE["_compatible_endpoints_param()"]
        Dispatch["_dispatcher_url()"]
    end
    
    subgraph Request Utility
        ReqGet["request_get()"]
        Retry["Retry Loop<br/>max_retry_times=10"]
        Sleep["sleep(retry_times * 0.1)"]
    end
    
    subgraph Session
        HTTPGet["session.get()"]
    end
    
    API["FinMind API<br/>GET /api/v4/data<br/>?dataset=TaiwanStockPrice<br/>&data_id=2330<br/>&start_date=2020-01-01"]
    
    Response["JSON Response<br/>{status: 200, data: [...]}"]
    DF["pd.DataFrame(data)"]
    
    User --> Method
    Method -->|"Dataset.TaiwanStockPrice,<br/>data_id='2330',<br/>start_date='2020-01-01'"| GetData
    GetData --> BuildParams
    BuildParams --> CompatV
    CompatV --> CompatE
    CompatE --> Dispatch
    Dispatch --> ReqGet
    ReqGet --> Retry
    Retry --> HTTPGet
    HTTPGet -->|"ConnectionError<br/>SSLError<br/>504 Timeout"| Sleep
    Sleep --> Retry
    HTTPGet --> API
    API --> Response
    Response --> DF
    DF --> User
    
    style Method fill:#f9f9f9
    style GetData fill:#f9f9f9
    style ReqGet fill:#f9f9f9
```

**Sources:** [FinMind/data/data_loader.py:68-105](), [FinMind/data/finmind_api.py:118-175](), [FinMind/utility/request.py:16-65]()

---

## Error Handling and Resilience

### Retry Mechanisms

[FinMind/utility/request.py:16-65]() implements comprehensive retry logic:

**Retry Triggers:**
- HTTP 504 Gateway Timeout
- `requests.ConnectionError` - Network connectivity issues
- `ssl.SSLError` - SSL/TLS errors
- `requests.exceptions.ReadTimeout` - Server response timeout
- `requests.exceptions.ChunkedEncodingError` - Incomplete response

**Retry Strategy:**
- Default `max_retry_times = 10`
- Exponential backoff: `time.sleep(retry_times * 0.1)`
- On retry 1: sleep 0.1 seconds
- On retry 5: sleep 0.5 seconds
- On retry 10: sleep 1.0 seconds

**Final Error Handling:**
```python
if response and response.status_code != 200:
    raise Exception(
        f"Final response status: {response.status_code}, text: {response.text}"
    )
```

### Logging

[FinMind/data/finmind_api.py:11-12]() configures logger:
```python
logger.remove()
logger.add(sys.stderr, level="INFO")
```

[FinMind/data/finmind_api.py:153]() logs each request:
```python
logger.info(f"download {dataset}, data_id: {data_id}")
```

[FinMind/utility/request.py:38-60]() provides verbose retry logging when enabled.

**Sources:** [FinMind/utility/request.py:16-65](), [FinMind/data/finmind_api.py:11-12, 153]()

---

## Usage Examples

### Basic Synchronous Request

```python
from FinMind.data import DataLoader

# Initialize with API token
dl = DataLoader(token="your_token_here")

# Fetch Taiwan stock daily prices
df = dl.taiwan_stock_daily(
    stock_id="2330",           # TSMC
    start_date="2020-01-01",
    end_date="2020-12-31"
)

# Returns DataFrame with columns:
# date, stock_id, Trading_Volume, Trading_money, 
# open, max, min, close, spread, Trading_turnover
```

### Async Batch Request

```python
# Fetch multiple stocks concurrently
df = dl.taiwan_stock_daily(
    use_async=True,
    stock_id_list=["2330", "2317", "2454", "2412", "6505"],
    start_date="2020-01-01",
    end_date="2020-12-31"
)

# Single DataFrame containing all stocks
print(df["stock_id"].unique())  # ['2330', '2317', '2454', '2412', '6505']
```

### Check API Usage

```python
from FinMind.data import FinMindApi

api = FinMindApi(token="your_token_here")

# Check current usage
print(f"Used: {api.api_usage} / {api.api_usage_limit}")
# Output: Used: 150 / 600
```

### Handling Different Date Formats

```python
# Quarterly data
balance_sheet = dl.taiwan_stock_balance_sheet(
    stock_id="2330",
    start_date="2020-Q1",  # Quarter format
    end_date="2020-Q4"
)

# Monthly revenue (note: +1 month offset)
revenue = dl.taiwan_stock_month_revenue(
    stock_id="2330",
    start_date="2020-1M",  # Month format
    end_date="2020-12M"
)
```

**Sources:** [tests/data/test_data_loader.py:170-210, 372-459]()

---

## Performance Considerations

### Connection Pooling

[FinMind/data/finmind_api.py:24-30]() uses `requests.Session` for connection pooling:
- Maintains persistent HTTP connections
- Reduces TCP handshake overhead
- Reuses connections across multiple requests
- Headers (Authorization) set once and reused

### Async Concurrency Tuning

[FinMind/utility/request.py:107-112]() provides auto-tuning:
```python
if auto_tune:
    cpu_count = os.cpu_count() or 1
    max_concurrency = max_concurrency or max(1, cpu_count * 2)
else:
    max_concurrency = max_concurrency or 10
```

**Tuning Parameters:**
- `max_concurrency`: Maximum parallel tasks (default: `cpu_count * 2`)
- `batch_size`: Tasks per batch (default: 10)
- `auto_tune`: Enable automatic adjustment (default: `True`)

### Timeout Configuration

Default timeout is 60 seconds, adjustable per request:
```python
df = dl.taiwan_stock_daily(
    stock_id="2330",
    start_date="2020-01-01",
    timeout=30  # Override default 60 seconds
)
```

**Sources:** [FinMind/data/finmind_api.py:24-30](), [FinMind/utility/request.py:93-156]()

---

# Page: Real-time Data Subscription

# Real-time Data Subscription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/crawler/government_bonds.py](FinMind/crawler/government_bonds.py)
- [FinMind/data/data_subscriber.py](FinMind/data/data_subscriber.py)
- [FinMind/strategies/bias.py](FinMind/strategies/bias.py)
- [example/backtest.md](example/backtest.md)

</details>



This page documents the real-time data streaming capabilities provided by the `DataSubscriber` class, which enables WebSocket-based subscriptions to live tick data and bid/ask quotes for Taiwan stocks, futures, and options. This component is part of the Data Acquisition Layer and serves as an alternative to historical data retrieval when live market data is required for real-time trading strategies or monitoring.

For historical data retrieval using REST API methods, see [DataLoader and FinMindApi](#2.1). For a comprehensive listing of available datasets including real-time data schemas, see [Dataset Catalog and Schemas](#2.3).

## Overview

The `DataSubscriber` class establishes persistent WebSocket connections to the FinMind API's streaming endpoint at `wss://api.finmindtrade.com/api/v4/websocket/`. It manages multiple concurrent subscriptions using an asynchronous event loop running in a dedicated background thread, allowing callbacks to process incoming market data without blocking the main thread.

```mermaid
graph TB
    subgraph "User Application"
        APP["User Code<br/>main thread"]
        CB["Callback Functions<br/>cb(data)"]
    end
    
    subgraph "DataSubscriber Class"
        INIT["__init__()<br/>creates event loop"]
        SUB["subscribe()<br/>contract_id, contract_type, cb"]
        UNSUB["unsubscribe()<br/>contract_id, contract_type"]
        CLOSE["close()<br/>cancel all tasks"]
        LOOP["_loop: asyncio.AbstractEventLoop<br/>background thread"]
        TASKS["_subscripting_contract: dict<br/>contract_id + type -> Future"]
    end
    
    subgraph "WebSocket Layer"
        CONNECT["_connect_ws(url, cb)<br/>async coroutine"]
        SESSION["aiohttp.ClientSession<br/>ws_connect()"]
        WS["WebSocket Connection<br/>async message iterator"]
    end
    
    subgraph "FinMind API"
        WSS["wss://api.finmindtrade.com<br/>/api/v4/websocket/"]
        ENDPOINTS["Endpoints:<br/>taiwan_stock_price_tick<br/>taiwan_stock_price_bidask<br/>taiwan_futopt_price_tick"]
    end
    
    APP -->|"1. instantiate"| INIT
    APP -->|"2. subscribe()"| SUB
    APP -->|"3. provide callback"| CB
    
    INIT -->|"creates"| LOOP
    INIT -->|"initializes"| TASKS
    
    SUB -->|"schedules coroutine"| CONNECT
    SUB -->|"stores Future"| TASKS
    
    CONNECT -->|"creates"| SESSION
    SESSION -->|"connects to"| WS
    
    WS -->|"receives messages"| CONNECT
    CONNECT -->|"invokes"| CB
    
    WS -->|"connects to"| WSS
    WSS -->|"streams from"| ENDPOINTS
    
    UNSUB -->|"cancels Future"| TASKS
    CLOSE -->|"cancels all"| TASKS
    
    CB -->|"processes data"| APP
```

**Sources:** [FinMind/data/data_subscriber.py:1-117]()

## Supported Data Types

The `DataSubscriber` supports three distinct real-time data streams, categorized into stock market data and derivatives data. These are defined as enumerations that specify the API endpoint path.

| Category | Enum Class | Value | Description |
|----------|-----------|-------|-------------|
| Stock | `Stock.Tick` | `"taiwan_stock_price_tick"` | Trade-by-trade tick data including price, volume, and timestamp |
| Stock | `Stock.BidAsk` | `"taiwan_stock_price_bidask"` | Order book snapshots with best bid/ask prices and depths |
| Derivatives | `FutureAndOption.Tick` | `"taiwan_futopt_price_tick"` | Futures and options tick data |

```mermaid
graph LR
    subgraph "Stock Enum"
        ST["Stock(str, Enum)"]
        TICK1["Tick = 'taiwan_stock_price_tick'"]
        BIDASK["BidAsk = 'taiwan_stock_price_bidask'"]
    end
    
    subgraph "FutureAndOption Enum"
        FO["FutureAndOption(str, Enum)"]
        TICK2["Tick = 'taiwan_futopt_price_tick'"]
    end
    
    subgraph "WebSocket URL Construction"
        BASE["wss://api.finmindtrade.com<br/>/api/v4/websocket/"]
        PATH["/{contract_type.value}"]
        QUERY["?data_id={contract_id}"]
        URL["Final URL"]
    end
    
    ST --> TICK1
    ST --> BIDASK
    FO --> TICK2
    
    TICK1 -.->|"example"| PATH
    BIDASK -.->|"example"| PATH
    TICK2 -.->|"example"| PATH
    
    BASE --> URL
    PATH --> URL
    QUERY --> URL
    
    URL -.->|"e.g., ...websocket/taiwan_stock_price_tick?data_id=2330"| EXAMPLE["Connected WebSocket"]
```

**Sources:** [FinMind/data/data_subscriber.py:15-22]()

## WebSocket Connection Architecture

The `DataSubscriber` uses a multi-threaded asynchronous architecture to manage multiple WebSocket connections concurrently. Each subscription creates a separate coroutine scheduled on a shared event loop.

```mermaid
graph TB
    subgraph "Main Thread"
        USER["User calls subscribe()"]
        SYNC["synchronous API"]
    end
    
    subgraph "Background Thread (_event_thread)"
        LOOP["asyncio event loop<br/>_loop.run_forever()"]
        CORO1["_connect_ws()<br/>contract 2330 Tick"]
        CORO2["_connect_ws()<br/>contract 0050 BidAsk"]
        CORO3["_connect_ws()<br/>contract TXFA1 Tick"]
    end
    
    subgraph "Task Management"
        DICT["_subscripting_contract: dict<br/>key: contract_id + contract_type.value<br/>value: asyncio.Future"]
    end
    
    subgraph "aiohttp Connections"
        WS1["WebSocket 1<br/>Stock 2330"]
        WS2["WebSocket 2<br/>Stock 0050"]
        WS3["WebSocket 3<br/>Future TXFA1"]
    end
    
    USER -->|"subscribe()"| SYNC
    SYNC -->|"asyncio.run_coroutine_threadsafe()"| LOOP
    
    LOOP -->|"schedules"| CORO1
    LOOP -->|"schedules"| CORO2
    LOOP -->|"schedules"| CORO3
    
    CORO1 -->|"Future stored"| DICT
    CORO2 -->|"Future stored"| DICT
    CORO3 -->|"Future stored"| DICT
    
    CORO1 -->|"async with ws_connect()"| WS1
    CORO2 -->|"async with ws_connect()"| WS2
    CORO3 -->|"async with ws_connect()"| WS3
    
    WS1 -.->|"JSON messages"| CORO1
    WS2 -.->|"JSON messages"| CORO2
    WS3 -.->|"JSON messages"| CORO3
    
    CORO1 -->|"cb(data)"| USER
    CORO2 -->|"cb(data)"| USER
    CORO3 -->|"cb(data)"| USER
```

The initialization sequence [FinMind/data/data_subscriber.py:25-38]() establishes this architecture:

1. `__init__()` creates a new event loop via `asyncio.new_event_loop()`
2. A daemon thread is spawned to run `_start_background_loop()`, which calls `loop.run_forever()`
3. The main thread returns immediately while the event loop runs in the background
4. Subscriptions schedule coroutines on this loop using `asyncio.run_coroutine_threadsafe()`

**Sources:** [FinMind/data/data_subscriber.py:25-43]()

## Subscription Lifecycle

### Subscribing to Data Streams

The `subscribe()` method [FinMind/data/data_subscriber.py:63-88]() registers a new real-time data subscription:

**Method Signature:**
```python
def subscribe(
    self,
    contract_id: str,
    contract_type: typing.Union[Stock, FutureAndOption],
    cb=lambda message: print(message),
)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `contract_id` | `str` | Security identifier (e.g., `"2330"` for Taiwan Semiconductor, `"TXFA1"` for futures) |
| `contract_type` | `Stock` or `FutureAndOption` | Enum specifying data stream type |
| `cb` | `callable` | Callback function accepting a single `dict` parameter containing the message data |

**Behavior:**

1. Checks if subscription already exists using key `contract_id + contract_type.value` [FinMind/data/data_subscriber.py:74-78]()
2. Constructs WebSocket URL: `{base_url}/{contract_type.value}?data_id={contract_id}` [FinMind/data/data_subscriber.py:80]()
3. Schedules `_connect_ws()` coroutine on the background event loop [FinMind/data/data_subscriber.py:81-85]()
4. Stores the returned `Future` object in `_subscripting_contract` dictionary
5. Logs subscription success via `loguru.logger`

**Example Usage:**
```python
from FinMind.data import DataSubscriber, Stock, FutureAndOption

subscriber = DataSubscriber()

def handle_tick(data):
    print(f"Received tick: {data}")

# Subscribe to Taiwan Semiconductor (2330) tick data
subscriber.subscribe(
    contract_id="2330",
    contract_type=Stock.Tick,
    cb=handle_tick
)

# Subscribe to bid/ask data for 0050 ETF
subscriber.subscribe(
    contract_id="0050",
    contract_type=Stock.BidAsk,
    cb=lambda msg: print(msg)
)
```

**Sources:** [FinMind/data/data_subscriber.py:63-88]()

### Message Processing

The `_connect_ws()` coroutine [FinMind/data/data_subscriber.py:45-61]() handles the WebSocket connection lifecycle and message dispatching:

1. Creates an `aiohttp.ClientSession` bound to the event loop
2. Establishes WebSocket connection via `session.ws_connect(url)`
3. Iterates over incoming messages asynchronously
4. For `WSMsgType.TEXT` messages, parses JSON and invokes callback: `cb(data)` [FinMind/data/data_subscriber.py:50-52]()
5. Breaks loop on `WSMsgType.ERROR` or `WSMsgType.CLOSE` events
6. Ensures session cleanup in `finally` block

The callback receives a dictionary with the following structure (schema varies by `contract_type`):

**Stock.Tick Message Example:**
```python
{
    "stock_id": "2330",
    "date": "2023-10-15",
    "tick_time": "09:30:05.123456",
    "close": 525.0,
    "volume": 100,
    "tick_type": 1  # 1=buy, -1=sell, 0=neutral
}
```

**Sources:** [FinMind/data/data_subscriber.py:45-61]()

### Unsubscribing

The `unsubscribe()` method [FinMind/data/data_subscriber.py:90-110]() terminates a specific subscription:

```python
def unsubscribe(
    self,
    contract_id: str,
    contract_type: typing.Union[Stock, FutureAndOption],
)
```

**Process:**
1. Constructs subscription key: `contract_id + contract_type.value`
2. Retrieves the `Future` object from `_subscripting_contract`
3. Calls `task.cancel()` to stop the coroutine [FinMind/data/data_subscriber.py:102]()
4. Removes entry from tracking dictionary
5. Logs unsubscribe event or warning if subscription not found

**Sources:** [FinMind/data/data_subscriber.py:90-110]()

### Cleanup

The `close()` method [FinMind/data/data_subscriber.py:112-116]() terminates all active subscriptions:

```python
def close(self):
    for task in self._subscripting_contract.values():
        task.cancel()
    self._subscripting_contract = {}
    logger.info("DataSubscriber close")
```

This should be called before application shutdown to gracefully close all WebSocket connections.

**Sources:** [FinMind/data/data_subscriber.py:112-116]()

## Threading Model

The `DataSubscriber` employs a dedicated background thread to run the asyncio event loop, isolating asynchronous operations from the main application thread. This design allows synchronous user code to interact with asynchronous WebSocket connections.

```mermaid
sequenceDiagram
    participant User as "User Thread"
    participant DS as "DataSubscriber"
    participant BG as "Background Thread"
    participant Loop as "asyncio Event Loop"
    participant WS as "WebSocket Connection"
    
    User->>DS: __init__()
    DS->>Loop: asyncio.new_event_loop()
    DS->>BG: Thread(target=_start_background_loop)
    DS->>BG: thread.start()
    BG->>Loop: asyncio.set_event_loop(loop)
    BG->>Loop: loop.run_forever()
    Note over BG,Loop: Thread blocks here,<br/>event loop running
    DS-->>User: returns immediately
    
    User->>DS: subscribe(contract_id, type, cb)
    DS->>Loop: run_coroutine_threadsafe(_connect_ws)
    Loop->>WS: async with ws_connect(url)
    WS-->>Loop: connection established
    Loop-->>DS: Future object
    DS->>DS: store Future in _subscripting_contract
    DS-->>User: returns
    
    loop Message Reception
        WS->>Loop: async for msg in ws
        Loop->>Loop: cb(json.loads(msg.data))
        Note over Loop: Callback executes in<br/>background thread context
    end
    
    User->>DS: unsubscribe(contract_id, type)
    DS->>DS: retrieve Future
    DS->>Loop: task.cancel()
    Loop->>WS: close connection
    DS-->>User: returns
    
    User->>DS: close()
    DS->>DS: iterate _subscripting_contract
    loop All Subscriptions
        DS->>Loop: task.cancel()
    end
    DS-->>User: returns
```

**Thread Safety Considerations:**

- The `_event_thread` is spawned as a daemon [FinMind/data/data_subscriber.py:35](), meaning it terminates when the main thread exits
- `asyncio.run_coroutine_threadsafe()` [FinMind/data/data_subscriber.py:82]() provides thread-safe scheduling from the main thread to the event loop thread
- Callbacks execute in the background thread context, not the main thread
- User code in callbacks should be thread-safe or use appropriate synchronization mechanisms

**Sources:** [FinMind/data/data_subscriber.py:25-43](), [FinMind/data/data_subscriber.py:82-84]()

## Testing Mode

The `DataSubscriber` constructor accepts a `testing` parameter [FinMind/data/data_subscriber.py:25-30]():

```python
def __init__(self, testing: bool = False):
    wss_url = "wss://api.finmindtrade.com/api/v4/websocket/"
    self._ws_main_url = f"{wss_url}test/" if testing else wss_url
```

When `testing=True`, subscriptions connect to `wss://api.finmindtrade.com/api/v4/websocket/test/` endpoint, which may provide mock or sandbox data for development and testing purposes without consuming production rate limits or affecting real trading systems.

**Sources:** [FinMind/data/data_subscriber.py:25-30]()

## Error Handling

The `_connect_ws()` coroutine implements basic error handling [FinMind/data/data_subscriber.py:57-61]():

```python
except Exception as e:
    pass
    # logger.error(e)
finally:
    await session.close()
```

WebSocket disconnections, network errors, and exceptions are caught silently (logging is commented out). The coroutine terminates gracefully, and the session is cleaned up. Users should implement reconnection logic in their callbacks if continuous data streaming is critical.

Message type handling [FinMind/data/data_subscriber.py:53-56]() breaks the receive loop on:
- `aiohttp.WSMsgType.ERROR`: Protocol errors
- `aiohttp.WSMsgType.CLOSE`: Server-initiated or client-initiated close frames

**Sources:** [FinMind/data/data_subscriber.py:45-61]()

## Logging

The module uses `loguru` for structured logging [FinMind/data/data_subscriber.py:9-12]():

```python
from loguru import logger

logger.remove()
logger.add(sys.stderr, level="INFO")
```

Log events include:
- Subscription success: `"contract:{contract_id} {contract_type.name} subscribe success"` [FinMind/data/data_subscriber.py:86-88]()
- Duplicate subscription warning: `"contract:{contract_id} {contract_type.name} already subscribe"` [FinMind/data/data_subscriber.py:75-77]()
- Unsubscribe success: `"contract:{contract_id} {contract_type.name} unsubscribe success"` [FinMind/data/data_subscriber.py:104-106]()
- Unsubscribe warning: `"contract:{contract_id} {contract_type.name} are not subscribe"` [FinMind/data/data_subscriber.py:108-110]()
- Cleanup: `"DataSubscriber close"` [FinMind/data/data_subscriber.py:116]()

**Sources:** [FinMind/data/data_subscriber.py:9-12](), [FinMind/data/data_subscriber.py:75-116]()

## Complete Usage Example

Below is a complete example demonstrating subscription to multiple data streams with custom callback processing:

```python
import time
from FinMind.data import DataSubscriber, Stock, FutureAndOption

# Initialize subscriber
subscriber = DataSubscriber(testing=False)

# Define callbacks for different data types
def process_tick_data(message):
    print(f"[TICK] Stock: {message.get('stock_id')}, "
          f"Price: {message.get('close')}, "
          f"Volume: {message.get('volume')}")

def process_bidask_data(message):
    print(f"[BIDASK] Stock: {message.get('stock_id')}, "
          f"Bid: {message.get('bid_price')}, "
          f"Ask: {message.get('ask_price')}")

def process_futures_data(message):
    print(f"[FUTURES] Contract: {message.get('contract_id')}, "
          f"Price: {message.get('close')}")

# Subscribe to multiple contracts
subscriber.subscribe("2330", Stock.Tick, process_tick_data)
subscriber.subscribe("0050", Stock.BidAsk, process_bidask_data)
subscriber.subscribe("TXFA1", FutureAndOption.Tick, process_futures_data)

# Keep main thread alive to receive messages
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Shutting down...")

# Cleanup
subscriber.unsubscribe("2330", Stock.Tick)
subscriber.unsubscribe("0050", Stock.BidAsk)
subscriber.close()
```

**Sources:** [FinMind/data/data_subscriber.py:1-117]()

## Relationship to Other Components

The `DataSubscriber` integrates with FinMind's broader architecture:

- **DataLoader** [see 2.1](#2.1): Complementary component for historical data retrieval via REST API
- **Strategy Framework** [see 3.2](#3.2): Real-time callbacks can feed live data into trading strategies for signal generation
- **BackTest Engine** [see 3.1](#3.1): While backtesting uses historical data from `DataLoader`, the same strategies can be adapted to consume `DataSubscriber` streams for live trading

The WebSocket connections established by `DataSubscriber` do not support historical data queries; they only stream forward-looking market events from the subscription moment onward.

**Sources:** Overview diagrams and architecture context

---

# Page: Dataset Catalog and Schemas

# Dataset Catalog and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)

</details>



## Purpose and Scope

This document provides a comprehensive catalog of all datasets available through the FinMind API, their enumeration identifiers, schema specifications, and how they map to `DataLoader` methods. The catalog covers 50+ datasets organized into six major categories: technical analysis data, fundamental financial statements, institutional investor data (chip data), derivatives markets, international markets, and economic indicators.

For information about how to retrieve these datasets using the API client, see [DataLoader and FinMindApi](#2.1). For real-time data streaming, see [Real-time Data Subscription](#2.2).

---

## Dataset Enum Registry

All available datasets are registered in the `Dataset` enum, which serves as the canonical reference for dataset identifiers used throughout the FinMind system. This enum ensures type safety and provides autocompletion support when specifying datasets in API calls.

**Sources:** [FinMind/schema/data.py:1-129]()

```mermaid
graph TB
    subgraph "Dataset Enum Definition"
        ENUM["Dataset(str, Enum)<br/>FinMind/schema/data.py"]
    end
    
    subgraph "Dataset Categories"
        TECH["Technical Data<br/>TaiwanStockPrice<br/>TaiwanStockPriceTick<br/>TaiwanStockPER"]
        FUND["Fundamental Data<br/>TaiwanStockBalanceSheet<br/>TaiwanStockFinancialStatements<br/>TaiwanStockCashFlowsStatement"]
        CHIP["Chip Data<br/>TaiwanStockInstitutionalInvestorsBuySell<br/>TaiwanStockMarginPurchaseShortSale<br/>TaiwanStockShareholding"]
        DERIV["Derivatives<br/>TaiwanFuturesDaily<br/>TaiwanOptionDaily<br/>TaiwanFutOptTick"]
        INTL["International<br/>USStockPrice<br/>ExchangeRate<br/>EuropeStockInfo"]
        ECON["Economic Indicators<br/>InterestRate<br/>GoldPrice<br/>CrudeOilPrices"]
    end
    
    subgraph "DataLoader Methods"
        DL_METHODS["50+ Methods<br/>taiwan_stock_daily()<br/>taiwan_stock_balance_sheet()<br/>taiwan_futures_daily()"]
    end
    
    ENUM --> TECH
    ENUM --> FUND
    ENUM --> CHIP
    ENUM --> DERIV
    ENUM --> INTL
    ENUM --> ECON
    
    TECH --> DL_METHODS
    FUND --> DL_METHODS
    CHIP --> DL_METHODS
    DERIV --> DL_METHODS
    INTL --> DL_METHODS
    ECON --> DL_METHODS
```

**Sources:** [FinMind/schema/data.py:4-129](), [FinMind/data/data_loader.py:1-1400]()

---

## Taiwan Stock Technical Data

Technical datasets provide price, volume, and valuation metrics for Taiwan securities.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `TaiwanStockInfo` | `taiwan_stock_info()` | Stock listing information | `stock_id`, `stock_name`, `industry_category`, `type` |
| `TaiwanStockInfoWithWarrant` | `taiwan_stock_info_with_warrant()` | Stock info including warrants | `stock_id`, `stock_name`, `industry_category`, `type` |
| `TaiwanStockPrice` | `taiwan_stock_daily()` | Daily OHLCV price data | `date`, `stock_id`, `open`, `max`, `min`, `close`, `Trading_Volume` |
| `TaiwanStockPriceAdj` | `taiwan_stock_daily_adj()` | Adjusted price (forward adjustment) | `date`, `stock_id`, `open`, `max`, `min`, `close`, `Trading_Volume` |
| `TaiwanStockPriceTick` | `taiwan_stock_tick()` | Historical tick-level trades | `date`, `stock_id`, `deal_price`, `volume`, `Time`, `TickType` |
| `TaiwanStockPriceBidAsk` | `taiwan_stock_bid_ask()` | Bid/ask quotes (5 levels) | `date`, `stock_id`, `bid_price`, `bid_volume`, `ask_price`, `ask_volume` |
| `TaiwanStockTickSnapshot` | `taiwan_stock_tick_snapshot()` | Real-time market snapshot | `stock_id`, `open`, `high`, `low`, `close`, `volume`, `amount` |
| `TaiwanStockKBar` | `taiwan_stock_kbar()` | Intraday minute bars | `date`, `minute`, `stock_id`, `open`, `high`, `low`, `close`, `volume` |
| `TaiwanStockPER` | `taiwan_stock_per_pbr()` | Valuation ratios | `date`, `stock_id`, `dividend_yield`, `PER`, `PBR` |
| `TaiwanStockWeekPrice` | `taiwan_stock_weekly()` | Weekly aggregated price | `stock_id`, `yweek`, `open`, `max`, `min`, `close`, `trading_volume` |
| `TaiwanStockMonthPrice` | `taiwan_stock_monthly()` | Monthly aggregated price | `stock_id`, `ymonth`, `open`, `max`, `min`, `close`, `trading_volume` |
| `TaiwanStock10Year` | `taiwan_stock_10year()` | 10-year historical price | `date`, `stock_id`, `close` |
| `TaiwanStockMarketValue` | `taiwan_stock_market_value()` | Daily market capitalization | `date`, `stock_id`, `market_value` |
| `TaiwanStockMarketValueWeight` | `taiwan_stock_market_value_weight()` | Market cap weighting | `rank`, `stock_id`, `stock_name`, `weight_per`, `date`, `type` |

**Sources:** [FinMind/schema/data.py:15-24,34-35,80-85,100-101,115](), [FinMind/data/data_loader.py:15-106,107-144,146-177,179-211,853-886](), [tests/data/test_data_loader.py:139-210,660-715]()

---

## Taiwan Stock Fundamental Data

Fundamental datasets contain financial statements, dividends, and revenue data.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `TaiwanStockBalanceSheet` | `taiwan_stock_balance_sheet()` | Balance sheet statements | `date`, `stock_id`, `type`, `value`, `origin_name` |
| `TaiwanStockFinancialStatements` | `taiwan_stock_financial_statement()` | Income statements | `date`, `stock_id`, `type`, `value`, `origin_name` |
| `TaiwanStockCashFlowsStatement` | `taiwan_stock_cash_flows_statement()` | Cash flow statements | `date`, `stock_id`, `type`, `value`, `origin_name` |
| `TaiwanStockDividend` | `taiwan_stock_dividend()` | Dividend policy | `date`, `stock_id`, `year`, `CashEarningsDistribution`, `StockEarningsDistribution` |
| `TaiwanStockDividendResult` | `taiwan_stock_dividend_result()` | Ex-dividend results | `date`, `stock_id`, `before_price`, `after_price`, `stock_and_cache_dividend` |
| `TaiwanStockMonthRevenue` | `taiwan_stock_month_revenue()` | Monthly revenue reports | `date`, `stock_id`, `country`, `revenue`, `revenue_month`, `revenue_year` |

**Sources:** [FinMind/schema/data.py:5-6,16-17,40](), [FinMind/data/data_loader.py:605-711,713-801,803-851](), [tests/data/test_data_loader.py:372-510]()

---

## Taiwan Stock Chip Data (Institutional Investors)

Chip datasets track institutional investor trading activity, margin trading, and shareholding patterns.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `TaiwanStockInstitutionalInvestorsBuySell` | `taiwan_stock_institutional_investors()` | Individual stock institutional trading | `date`, `stock_id`, `buy`, `sell`, `name` |
| `TaiwanStockTotalInstitutionalInvestors` | `taiwan_stock_institutional_investors_total()` | Market-wide institutional trading | `date`, `buy`, `sell`, `name` |
| `TaiwanStockMarginPurchaseShortSale` | `taiwan_stock_margin_purchase_short_sale()` | Individual stock margin/short data | `date`, `stock_id`, `MarginPurchaseBuy`, `ShortSaleSell`, `MarginPurchaseTodayBalance` |
| `TaiwanStockTotalMarginPurchaseShortSale` | `taiwan_stock_margin_purchase_short_sale_total()` | Market-wide margin/short data | `date`, `name`, `TodayBalance`, `YesBalance`, `buy`, `sell` |
| `TaiwanDailyShortSaleBalances` | `taiwan_daily_short_sale_balances()` | Margin and SBL short balances | `date`, `stock_id`, `MarginShortSalesCurrentDayBalance`, `SBLShortSalesCurrentDayBalance` |
| `TaiwanStockShareholding` | `taiwan_stock_shareholding()` | Foreign investor holdings | `date`, `stock_id`, `ForeignInvestmentShares`, `ForeignInvestmentSharesRatio` |
| `TaiwanStockHoldingSharesPer` | `taiwan_stock_holding_shares_per()` | Shareholding distribution | `date`, `stock_id`, `HoldingSharesLevel`, `people`, `percent`, `unit` |
| `TaiwanStockSecuritiesLending` | `taiwan_stock_securities_lending()` | Securities lending transactions | `date`, `stock_id`, `transaction_type`, `volume`, `fee_rate`, `close` |
| `TaiwanStockGovernmentBankBuySell` | `taiwan_stock_government_bank_buy_sell()` | Eight major banks trading | `date`, `stock_id`, `buy_amount`, `sell_amount`, `bank_name` |
| `TaiwanSecuritiesTraderInfo` | `taiwan_securities_trader_info()` | Broker information | `securities_trader_id`, `securities_trader`, `date`, `address`, `phone` |
| `TaiwanStockTradingDailyReportSecIdAgg` | `taiwan_stock_trading_daily_report_secid_agg()` | Broker trading aggregated by stock | `date`, `stock_id`, `securities_trader_id`, `buy`, `sell` |
| `TaiwanStockTradingDailyReport` | `taiwan_stock_trading_daily_report()` | Detailed broker trading | `date`, `stock_id`, `securities_trader_id`, `branch`, `buy`, `sell` |

**Sources:** [FinMind/schema/data.py:7-13,18-19,36,39,41-42,77](), [FinMind/data/data_loader.py:49-66,291-317,319-362,364-388,390-445,447-522,524-559,561-603](), [tests/data/test_data_loader.py:156-168,255-268,276-318,321-352,355-369]()

---

## Taiwan Derivatives Markets

Derivatives datasets cover futures and options on Taiwan indices and individual stocks.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `TaiwanFutOptTickInfo` | `taiwan_futopt_tick_info()` | Futures/options contract info | `code`, `name`, `callput`, `date`, `listing_date`, `expire_price` |
| `TaiwanFutOptDailyInfo` | `taiwan_futopt_daily_info()` | Daily contract info | `code`, `type` |
| `TaiwanFutOptTick` | `taiwan_futopt_tick_realtime()` | Real-time futures/options ticks | `date`, `Time`, `Close`, `Volume`, `futopt_id`, `TickType` |
| `TaiwanFuturesDaily` | `taiwan_futures_daily()` | Daily futures OHLCV | `date`, `futures_id`, `contract_date`, `open`, `high`, `low`, `close`, `volume` |
| `TaiwanFuturesTick` | `taiwan_futures_tick()` | Historical futures ticks | `date`, `futures_id`, `deal_price`, `volume`, `Time`, `TickType` |
| `TaiwanFuturesSnapshot` | `taiwan_futures_snapshot()` | Real-time futures snapshot | `futures_id`, `open`, `high`, `low`, `close`, `volume`, `amount` |
| `TaiwanOptionDaily` | `taiwan_option_daily()` | Daily options OHLCV | `date`, `option_id`, `contract_date`, `strike_price`, `open`, `high`, `low`, `close` |
| `TaiwanOptionTick` | `taiwan_option_tick()` | Historical options ticks | `date`, `option_id`, `deal_price`, `volume`, `Time`, `TickType` |
| `TaiwanOptionsSnapshot` | `taiwan_options_snapshot()` | Real-time options snapshot | `options_id`, `open`, `high`, `low`, `close`, `volume`, `amount` |
| `TaiwanFuturesInstitutionalInvestors` | `taiwan_futures_institutional_investors()` | Futures institutional trading | `date`, `futures_id`, `institutional_investors`, `long_deal_volume`, `short_deal_volume` |
| `TaiwanOptionInstitutionalInvestors` | `taiwan_option_institutional_investors()` | Options institutional trading | `date`, `option_id`, `call_put`, `institutional_investors`, `long_deal_volume` |
| `TaiwanFuturesDealerTradingVolumeDaily` | `taiwan_futures_dealer_trading_volume_daily()` | Daily futures dealer volume | `date`, `futures_id`, `securities_trader_id`, `long_open_interest`, `short_open_interest` |
| `TaiwanOptionDealerTradingVolumeDaily` | `taiwan_option_dealer_trading_volume_daily()` | Daily options dealer volume | `date`, `option_id`, `securities_trader_id`, `long_open_interest`, `short_open_interest` |
| `TaiwanFuturesOpenInterestLargeTraders` | `taiwan_futures_open_interest_large_traders()` | Futures large trader positions | `date`, `futures_id`, `top5_dealer_long_oi`, `top5_dealer_short_oi` |
| `TaiwanOptionOpenInterestLargeTraders` | `taiwan_option_open_interest_large_traders()` | Options large trader positions | `date`, `option_id`, `top5_dealer_long_oi`, `top5_dealer_short_oi` |

**Sources:** [FinMind/schema/data.py:25-29,37-38,53,55-68,81-82,112-113](), [FinMind/data/data_loader.py:888-940,942-1051,1053-1146](), [tests/data/test_real_time_data_loader.py:116-171]()

---

## International Markets

International datasets provide access to US and European stock markets, as well as global commodity and currency data.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `USStockInfo` | `us_stock_info()` | US stock listings | `stock_id`, `stock_name`, `Country`, `IPOYear`, `MarketCap`, `Subsector` |
| `USStockPrice` | `us_stock_price()` | US daily stock prices | `date`, `stock_id`, `Adj_Close`, `Close`, `High`, `Low`, `Open`, `Volume` |
| `USStockPriceMinute` | `us_stock_price_minute()` | US minute-level prices | `date`, `minute`, `stock_id`, `open`, `high`, `low`, `close`, `volume` |
| `EuropeStockInfo` | `europe_stock_info()` | European stock listings | `stock_id`, `stock_name`, `country`, `industry` |
| `JapanStockInfo` | `japan_stock_info()` | Japanese stock listings | `stock_id`, `stock_name`, `industry` |
| `UKStockInfo` | `uk_stock_info()` | UK stock listings | `stock_id`, `stock_name`, `industry` |
| `ExchangeRate` | `exchange_rate()` | Global exchange rates | `date`, `currency`, `exrate` |
| `TaiwanExchangeRate` | `taiwan_exchange_rate()` | Taiwan bank exchange rates | `date`, `currency`, `bank`, `buy`, `sell` |

**Sources:** [FinMind/schema/data.py:22-23,32,44-49,70](), [FinMind/data/data_loader.py:1148-1217](), [tests/data/test_data_loader.py:836-868]()

---

## Economic Indicators

Economic indicator datasets provide macroeconomic data including interest rates, commodity prices, and government bonds.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `InterestRate` | `interest_rate()` | Central bank interest rates | `date`, `country`, `interest_rate` |
| `GovernmentBondsYield` | `government_bonds_yield()` | Government bond yields | `date`, `country`, `duration`, `rate` |
| `GoldPrice` | `gold_price()` | Gold spot prices | `date`, `gold_price` |
| `CrudeOilPrices` | `crude_oil_prices()` | Crude oil prices | `date`, `name`, `price` |
| `CnnFearGreedIndex` | `cnn_fear_greed_index()` | CNN Fear & Greed Index | `date`, `score`, `rating` |
| `TaiwanBusinessIndicator` | `taiwan_business_indicator()` | Taiwan economic indicators | `date`, `type`, `value` |

**Sources:** [FinMind/schema/data.py:20-21,46-47,69,116](), [FinMind/data/data_loader.py:1219-1289]()

---

## Additional Specialized Datasets

Additional datasets cover market microstructure, corporate actions, and regulatory data.

| Dataset Enum | DataLoader Method | Description | Key Columns |
|--------------|-------------------|-------------|-------------|
| `TaiwanStockStatisticsOfOrderBookAndTrade` | `taiwan_stock_book_and_trade()` | 5-second order book statistics | `Time`, `TotalBuyOrder`, `TotalBuyVolume`, `TotalDealOrder`, `date` |
| `TaiwanVariousIndicators5Seconds` | `tse()` | TAIEX 5-second index | `date`, `TAIEX` |
| `TaiwanStockDayTrading` | `taiwan_stock_day_trading()` | Day trading activity | `stock_id`, `date`, `BuyAfterSale`, `Volume`, `BuyAmount`, `SellAmount` |
| `TaiwanStockNews` | `taiwan_stock_news()` | Stock-related news articles | `date`, `stock_id`, `title`, `content`, `link` |
| `TaiwanStockTotalReturnIndex` | `taiwan_stock_total_return_index()` | Total return indices | `date`, `index_id`, `price` |
| `TaiwanStockCapitalReductionReferencePrice` | `taiwan_stock_capital_reduction_reference_price()` | Capital reduction prices | `date`, `stock_id`, `ClosingPriceonTheLastTradingDay`, `PostReductionReferencePrice` |
| `TaiwanStockDelisting` | `taiwan_stock_delisting()` | Delisted stocks | `date`, `stock_id`, `stock_name` |
| `TaiwanStockConvertibleBondInfo` | `taiwan_stock_convertible_bond_info()` | Convertible bond info | `cb_id`, `cb_name`, `InitialDateOfConversion`, `DueDateOfConversion` |
| `TaiwanStockConvertibleBondDaily` | `taiwan_stock_convertible_bond_daily()` | Daily CB prices | `date`, `cb_id`, `cb_name`, `close`, `volume` |
| `TaiwanStockMarginShortSaleSuspension` | `taiwan_stock_margin_short_sale_suspension()` | Margin/short suspension | `stock_id`, `date`, `end_date`, `reason` |
| `TaiwanTotalExchangeMarginMaintenance` | `taiwan_total_exchange_margin_maintenance()` | Total margin maintenance | `date`, `TotalExchangeMarginMaintenance` |

**Sources:** [FinMind/schema/data.py:30-31,50-54,71-99,102-128](), [FinMind/data/data_loader.py:213-254,256-289](), [tests/data/test_data_loader.py:220-268]()

---

## Dataset-to-DataLoader Method Mapping

The following diagram illustrates how `Dataset` enum values are passed to the `get_data()` method and how specialized `DataLoader` methods wrap this functionality with typed parameters and schema validation.

```mermaid
graph TB
    subgraph "Client Code"
        CLIENT["User Code"]
    end
    
    subgraph "DataLoader Methods Layer"
        TSD["taiwan_stock_daily()<br/>stock_id, start_date, end_date"]
        TSB["taiwan_stock_balance_sheet()<br/>stock_id, start_date, end_date"]
        TFD["taiwan_futures_daily()<br/>futures_id, start_date, end_date"]
        USS["us_stock_price()<br/>stock_id, start_date, end_date"]
    end
    
    subgraph "FinMindApi get_data() Method"
        GET_DATA["get_data(dataset, data_id,<br/>start_date, end_date)"]
    end
    
    subgraph "Dataset Enum Values"
        PRICE["Dataset.TaiwanStockPrice"]
        BALANCE["Dataset.TaiwanStockBalanceSheet"]
        FUTURES["Dataset.TaiwanFuturesDaily"]
        US["Dataset.USStockPrice"]
    end
    
    subgraph "API Response"
        DF["pandas.DataFrame<br/>with validated schema"]
    end
    
    CLIENT --> TSD
    CLIENT --> TSB
    CLIENT --> TFD
    CLIENT --> USS
    
    TSD --> PRICE
    TSB --> BALANCE
    TFD --> FUTURES
    USS --> US
    
    PRICE --> GET_DATA
    BALANCE --> GET_DATA
    FUTURES --> GET_DATA
    US --> GET_DATA
    
    GET_DATA --> DF
```

**Sources:** [FinMind/data/data_loader.py:9-14,68-105](), [FinMind/data/finmind_api.py:130-180]()

---

## Schema Validation and Column Specifications

Each dataset returns a `pandas.DataFrame` with a predefined schema. The test suite in `tests/data/test_data_loader.py` serves as the source of truth for expected column specifications. Schema validation occurs implicitly through the test assertions.

### Schema Validation Pattern

```mermaid
graph LR
    subgraph "API Response"
        JSON["JSON Response<br/>from API"]
    end
    
    subgraph "DataLoader Processing"
        PARSE["pd.DataFrame()<br/>JSON to DataFrame"]
        VALIDATE["Column Check<br/>assert_data()"]
    end
    
    subgraph "Schema Specifications"
        EXPECTED["Expected Columns List<br/>Per Dataset"]
        TESTS["Test Suite<br/>tests/data/test_data_loader.py"]
    end
    
    subgraph "User Code"
        USAGE["User Analysis<br/>Access by Column Name"]
    end
    
    JSON --> PARSE
    PARSE --> VALIDATE
    TESTS --> EXPECTED
    EXPECTED --> VALIDATE
    VALIDATE --> USAGE
```

**Sources:** [tests/data/test_data_loader.py:130-136,170-210]()

### Common Column Patterns

Across datasets, certain column naming conventions are consistently applied:

| Pattern | Description | Example Columns |
|---------|-------------|-----------------|
| Temporal | Date and time identifiers | `date`, `Time`, `minute`, `yweek`, `ymonth` |
| Identifiers | Security and entity IDs | `stock_id`, `futures_id`, `option_id`, `cb_id` |
| OHLCV | Price and volume data | `open`, `high`, `low`, `close`, `max`, `min`, `volume` |
| Financial | Trading metrics | `Trading_Volume`, `Trading_money`, `Trading_turnover`, `spread` |
| Institutional | Investor activity | `buy`, `sell`, `name`, `institutional_investors` |
| Margin | Leverage and short data | `MarginPurchaseBuy`, `ShortSaleSell`, `TodayBalance` |

**Sources:** [tests/data/test_data_loader.py:139-300]()

---

## Usage Example: Accessing Dataset Schemas

The `Dataset` enum provides type-safe access to dataset identifiers:

```python
from FinMind.data import DataLoader
from FinMind.schema.data import Dataset

dl = DataLoader()

# Using enum for type safety
df = dl.get_data(
    dataset=Dataset.TaiwanStockPrice,
    data_id="2330",
    start_date="2023-01-01",
    end_date="2023-12-31"
)

# Or using the convenience method
df = dl.taiwan_stock_daily(
    stock_id="2330",
    start_date="2023-01-01",
    end_date="2023-12-31"
)

# Expected columns: date, stock_id, Trading_Volume, Trading_money,
# open, max, min, close, spread, Trading_turnover
```

**Sources:** [FinMind/data/data_loader.py:68-105](), [FinMind/schema/data.py:15]()

---

## Version Compatibility and Translation

The schema system includes support for API version compatibility through the `Version` enum and field translation mappings via the `Translation` enum. These enums facilitate backward compatibility when the API schema evolves.

| Enum | Purpose | Values |
|------|---------|--------|
| `Version` | API version specification | `V3`, `V4` |
| `Translation` | Field name mapping | Dataset-specific translation tables |
| `DataList` | Available data list queries | `CrudeOilPrices`, `ExchangeRate`, etc. |

**Sources:** [FinMind/schema/data.py:131-163]()

---

# Page: Data Crawlers

# Data Crawlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/crawler/government_bonds.py](FinMind/crawler/government_bonds.py)
- [FinMind/data/data_subscriber.py](FinMind/data/data_subscriber.py)
- [FinMind/strategies/bias.py](FinMind/strategies/bias.py)

</details>



## Purpose and Scope

Data Crawlers are web scraping components that supplement FinMind's primary API data sources by collecting financial data from external websites. These crawlers provide access to datasets not available through the FinMind API, particularly government bond yields and commodities data from international markets.

For information about the primary data access methods, see [DataLoader and FinMindApi](#2.1). For real-time data streaming, see [Real-time Data Subscription](#2.2).

The crawler subsystem currently includes:
- **GovernmentBondsCrawler**: Scrapes bond yield data from investing.com for G8 countries and China
- **Commodities crawlers**: Additional scrapers for commodity price data

Sources: [FinMind/crawler/government_bonds.py:1-4]()

---

## Crawler Architecture

The crawler subsystem follows a base class pattern where all crawlers inherit from `BaseCrawler`, providing a consistent interface and shared utilities like user agent constants.

```mermaid
graph TB
    subgraph "External Data Sources"
        INVEST["investing.com<br/>Bond Yields"]
        OTHER["Other Web Sources<br/>Commodities Data"]
    end
    
    subgraph "Crawler Module (FinMind/crawler/)"
        BASE["BaseCrawler<br/>base.py<br/>USER_AGENT constant"]
        GOV["GovernmentBondsCrawler<br/>government_bonds.py<br/>Bond yield scraping"]
        COMM["Commodity Crawlers<br/>Additional scrapers"]
    end
    
    subgraph "HTTP & Parsing Libraries"
        REQ["requests library<br/>HTTP requests<br/>POST/GET methods"]
        LXML["lxml.etree<br/>HTML parsing<br/>XPath queries"]
    end
    
    subgraph "Data Pipeline"
        DF["pandas.DataFrame<br/>Structured output"]
        DL["DataLoader<br/>Integration point"]
    end
    
    INVEST -->|"HTTP GET/POST"| GOV
    OTHER -->|"HTTP requests"| COMM
    
    BASE -.->|"inherits"| GOV
    BASE -.->|"inherits"| COMM
    
    GOV -->|"uses"| REQ
    GOV -->|"uses"| LXML
    COMM -->|"uses"| REQ
    
    GOV -->|"returns"| DF
    COMM -->|"returns"| DF
    
    DF -->|"consumed by"| DL
    
    style BASE fill:#f9f9f9
    style GOV fill:#e8f4f8
    style DF fill:#fff8e1
```

**Diagram: Crawler Module Architecture**

The architecture consists of three main layers:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Data Sources** | investing.com, commodity sites | External websites providing financial data |
| **Crawler Logic** | `BaseCrawler`, `GovernmentBondsCrawler` | Web scraping implementation, data extraction |
| **HTTP & Parsing** | `requests`, `lxml.etree` | HTTP communication, HTML parsing with XPath |
| **Output** | `pandas.DataFrame` | Standardized tabular data format |

Sources: [FinMind/crawler/government_bonds.py:1-19]()

---

## GovernmentBondsCrawler

The `GovernmentBondsCrawler` class scrapes historical bond yield data from investing.com for major world economies.

### Class Overview

```mermaid
graph LR
    subgraph "GovernmentBondsCrawler Methods"
        INIT["GovernmentBondsCrawler"]
        CREATE["create_loop_list()<br/>Static method<br/>Returns list of bond IDs"]
        ENDDATE["get_end_date()<br/>Static method<br/>Returns yesterday's date"]
        CRAWL["crawler(loop)<br/>Instance method<br/>Scrapes bond data"]
    end
    
    subgraph "Internal Functions"
        COUNTRY["get_country_url()<br/>Scrapes available countries"]
        DATAID["get_data_id_name(url)<br/>Extracts bond IDs"]
        VALUE["get_value(template)<br/>Parses OHLC data"]
    end
    
    CREATE -->|"calls"| COUNTRY
    CREATE -->|"calls"| DATAID
    CRAWL -->|"calls"| VALUE
    CRAWL -->|"uses"| ENDDATE
    
    style CREATE fill:#e8f4f8
    style CRAWL fill:#e8f4f8
```

**Diagram: GovernmentBondsCrawler Class Structure**

Sources: [FinMind/crawler/government_bonds.py:21-208]()

### Data Sources and Coverage

The crawler targets government bonds from the following countries:

| Country | Selection Criteria |
|---------|-------------------|
| Russia | G8 member |
| USA | G8 member |
| Canada | G8 member |
| UK | G8 member |
| France | G8 member |
| Germany | G8 member |
| Italy | G8 member |
| Japan | G8 member |
| China | Additional coverage |

The country selection is implemented in the `get_country_url()` function at [FinMind/crawler/government_bonds.py:80-90](), which filters URLs based on a predefined `select` list.

Sources: [FinMind/crawler/government_bonds.py:1-4](), [FinMind/crawler/government_bonds.py:80-99]()

### Implementation Details

#### Step 1: Discovering Available Bonds

The `create_loop_list()` static method constructs a list of all available bonds to scrape:

```mermaid
sequenceDiagram
    participant CRAWL as create_loop_list()
    participant COUNTRY as get_country_url()
    participant DATAID as get_data_id_name()
    participant INVEST as investing.com
    
    CRAWL->>COUNTRY: Request country URLs
    COUNTRY->>INVEST: GET /rates-bonds/
    INVEST-->>COUNTRY: HTML with country options
    COUNTRY->>COUNTRY: Parse data-country-id attributes
    COUNTRY->>COUNTRY: Filter G8 + China countries
    COUNTRY-->>CRAWL: List of 9 country URLs
    
    loop For each country URL
        CRAWL->>DATAID: Extract bond IDs
        DATAID->>INVEST: GET country bond page
        INVEST-->>DATAID: HTML with bond listings
        DATAID->>DATAID: Parse data-id attributes
        DATAID->>DATAID: Parse data-name attributes
        DATAID-->>CRAWL: Bond IDs and names
    end
    
    CRAWL-->>CRAWL: Return loop_list [[id, name], ...]
```

**Diagram: Bond Discovery Sequence**

The discovery process involves:

1. **Country URL Discovery** [FinMind/crawler/government_bonds.py:51-99]():
   - Fetches the main bonds index page
   - Extracts `data-country-id` attributes using regex
   - Parses HTML with `lxml.etree`
   - Filters to G8 countries plus China
   - Constructs full URLs for each country

2. **Bond ID Extraction** [FinMind/crawler/government_bonds.py:24-49]():
   - Fetches each country's bond page
   - Extracts `data-id` attributes from bond listings
   - Uses XPath queries: `//span[@data-id={}]`
   - Collects both numeric IDs and human-readable names

Sources: [FinMind/crawler/government_bonds.py:23-110]()

#### Step 2: Scraping Historical Data

The `crawler(loop)` method fetches historical OHLC data for a specific bond:

```mermaid
graph TB
    INPUT["Input: loop = [bond_id, bond_name]"]
    
    subgraph "Request Construction"
        HEADER["Build header string<br/>'[name] Bond Yield Historical data'"]
        DATES["Set date range<br/>start: 01/01/1970<br/>end: yesterday"]
        FORM["Construct form_data<br/>curr_id, header, dates<br/>interval_sec: Daily"]
    end
    
    subgraph "HTTP Request"
        POST["POST to investing.com<br/>/instruments/HistoricalDataAjax"]
        HEADERS["HTTP headers<br/>Content-Type, User-Agent<br/>X-Requested-With"]
    end
    
    subgraph "Response Parsing"
        ETREE["Parse HTML with lxml.etree"]
        XPATH["XPath: //tr for table rows<br/>//th for column headers<br/>//td for cell data"]
        EXTRACT["get_value(template)<br/>Extract OHLC + change%"]
    end
    
    subgraph "Data Transformation"
        CLEAN["Clean column names<br/>Replace ' %' with 'Percent'<br/>Rename 'Date' to 'date'"]
        DF["Build pandas.DataFrame<br/>columns: date, Price, Open<br/>High, Low, ChangePercent"]
        META["Add metadata<br/>name: bond_name"]
        SORT["Sort by date<br/>Reset index"]
    end
    
    OUTPUT["Return DataFrame"]
    
    INPUT --> HEADER
    HEADER --> DATES
    DATES --> FORM
    FORM --> HEADERS
    HEADERS --> POST
    
    POST --> ETREE
    ETREE --> XPATH
    XPATH --> EXTRACT
    
    EXTRACT --> CLEAN
    CLEAN --> DF
    DF --> META
    META --> SORT
    
    SORT --> OUTPUT
    
    style INPUT fill:#e3f2fd
    style OUTPUT fill:#c8e6c9
```

**Diagram: Historical Data Scraping Flow**

Key implementation details:

**Date Handling** [FinMind/crawler/government_bonds.py:127-147]():
- The `get_value()` function converts Unix timestamps to dates
- Raw values are in `data-real-value` attributes
- Conversion: `datetime.date(1970, 1, 1) + timedelta(days=timestamp/60/60/24)`

**Data Extraction** [FinMind/crawler/government_bonds.py:136-146]():
```
For each table row template:
  - Extract timestamp from data-real-value
  - Parse float values: Price, Open, High, Low
  - Extract percentage change (remove % and , characters)
  - Return DataFrame row
```

**Batch Processing** [FinMind/crawler/government_bonds.py:194-198]():
- Iterates through table cells in groups of 6 (date + 5 values)
- Appends each row to accumulated DataFrame
- Handles missing data gracefully (returns empty DataFrame)

Sources: [FinMind/crawler/government_bonds.py:127-208]()

### Data Schema

The `GovernmentBondsCrawler.crawler()` method returns a DataFrame with the following schema:

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| `date` | string | Trade date in YYYY-MM-DD format | Converted from Unix timestamp |
| `Price` | float | Closing bond yield | Table cell index 1 |
| `Open` | float | Opening bond yield | Table cell index 2 |
| `High` | float | Highest bond yield | Table cell index 3 |
| `Low` | float | Lowest bond yield | Table cell index 4 |
| `ChangePercent` | float | Daily percentage change (as decimal) | Table cell index 5, parsed from "X.XX%" |
| `name` | string | Bond identifier (e.g., "Germany 3 Month") | Added from input parameter |

**Example output:**
```
    date        Price  Open  High  Low   ChangePercent  name
0   2020-01-02  -0.61  -0.60 -0.60 -0.62  0.0163        Germany 3 Month
1   2020-01-03  -0.63  -0.61 -0.61 -0.63 -0.0327        Germany 3 Month
```

Sources: [FinMind/crawler/government_bonds.py:136-206]()

### HTTP Request Details

The crawler uses specific HTTP headers to mimic browser requests and avoid detection:

**GET Requests** (for page discovery) [FinMind/crawler/government_bonds.py:26-35](), [FinMind/crawler/government_bonds.py:53-62]():
```
Accept: */* or text/html,application/xhtml+xml,...
Accept-Encoding: gzip, deflate, br
Accept-Language: zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7
Connection: keep-alive
Host: www.investing.com
User-Agent: USER_AGENT constant from BaseCrawler
X-Requested-With: XMLHttpRequest (for AJAX requests)
```

**POST Requests** (for historical data) [FinMind/crawler/government_bonds.py:168-180]():
```
Content-Type: application/x-www-form-urlencoded
Origin: https://www.investing.com
Referer: https://www.investing.com/rates-bonds/...
```

The `form_data` payload includes:
```
curr_id: Bond numeric ID
header: "[Name] Bond Yield Historical data"
st_date: "01/01/1970"
end_date: MM/DD/YYYY (yesterday)
interval_sec: "Daily"
sort_col: "date"
sort_ord: "DESC"
action: "historical_data"
```

Sources: [FinMind/crawler/government_bonds.py:157-184]()

---

## Integration with DataLoader

While the crawler modules exist as standalone components, they supplement the data available through the `DataLoader` class by providing datasets not exposed via the FinMind API. The integration pattern follows this flow:

```mermaid
graph TB
    subgraph "Data Access Entry Point"
        USER["User Application"]
        DL["DataLoader instance"]
    end
    
    subgraph "Primary Data Source"
        API["FinMind API<br/>api.finmindtrade.com<br/>50+ datasets"]
    end
    
    subgraph "Supplementary Data Source"
        CRAWLERS["Crawler Modules<br/>Web scraping"]
        GOV["GovernmentBondsCrawler"]
        COMM["Commodity Crawlers"]
    end
    
    subgraph "Data Processing"
        DF1["DataFrame<br/>API data"]
        DF2["DataFrame<br/>Scraped data"]
        MERGE["Data merging<br/>pd.concat / pd.merge"]
    end
    
    USER -->|"Primary: taiwan_stock_daily()"| DL
    DL -->|"HTTP GET"| API
    API -->|"returns"| DF1
    
    USER -->|"Supplementary: manual crawler usage"| GOV
    GOV -->|"HTTP scraping"| CRAWLERS
    CRAWLERS -->|"returns"| DF2
    
    DF1 --> MERGE
    DF2 --> MERGE
    MERGE -->|"Combined dataset"| USER
    
    style DL fill:#c8e6c9
    style CRAWLERS fill:#e8f4f8
    style MERGE fill:#fff8e1
```

**Diagram: Crawler Integration with DataLoader**

The crawlers operate independently from `DataLoader` but follow the same output convention (pandas DataFrames) to enable seamless integration. Users can:

1. Use `DataLoader` methods for API-based datasets
2. Instantiate and run crawlers directly for web-scraped data
3. Combine both data sources in their analysis pipelines

Sources: [FinMind/crawler/government_bonds.py:21]()

---

## Usage Examples

### Example 1: Scraping All Government Bonds

```python
from FinMind.crawler.government_bonds import GovernmentBondsCrawler

# Initialize crawler
crawler = GovernmentBondsCrawler()

# Get list of all available bonds
loop_list = crawler.create_loop_list()
# Returns: [['23681', 'Germany 3 Month'], ['23682', 'Germany 6 Month'], ...]

# Scrape data for each bond
all_bonds_data = []
for bond_id, bond_name in loop_list:
    print(f"Crawling {bond_name}...")
    df = crawler.crawler([bond_id, bond_name])
    if len(df) > 0:
        all_bonds_data.append(df)

# Combine all data
import pandas as pd
combined = pd.concat(all_bonds_data, ignore_index=True)
```

### Example 2: Scraping a Specific Bond

```python
from FinMind.crawler.government_bonds import GovernmentBondsCrawler

crawler = GovernmentBondsCrawler()

# Scrape US 10-Year Treasury data
# (bond_id would need to be discovered via create_loop_list first)
bond_data = crawler.crawler(['23705', 'U.S. 10Y'])

# Result DataFrame:
#     date        Price  Open  High  Low   ChangePercent  name
# 0   2020-01-02  1.88   1.91  1.91  1.88  -0.0159       U.S. 10Y
# 1   2020-01-03  1.84   1.88  1.88  1.83  -0.0213       U.S. 10Y
```

### Example 3: Filtering by Date Range

```python
from FinMind.crawler.government_bonds import GovernmentBondsCrawler
import pandas as pd

crawler = GovernmentBondsCrawler()
df = crawler.crawler(['23681', 'Germany 3 Month'])

# Filter to recent data
df['date'] = pd.to_datetime(df['date'])
recent_data = df[df['date'] >= '2023-01-01']

# Calculate statistics
avg_yield = recent_data['Price'].mean()
max_yield = recent_data['High'].max()
min_yield = recent_data['Low'].min()
```

Sources: [FinMind/crawler/government_bonds.py:21-208]()

---

## Error Handling and Limitations

### Current Error Handling

The `GovernmentBondsCrawler` implements basic error handling:

| Scenario | Handling | Location |
|----------|----------|----------|
| Empty data values | Returns empty DataFrame | [FinMind/crawler/government_bonds.py:140-141]() |
| Missing table data | Skips row, continues loop | [FinMind/crawler/government_bonds.py:197-198]() |
| Empty result set | Returns empty DataFrame, checked by caller | [FinMind/crawler/government_bonds.py:200-206]() |

### Known Limitations

1. **No HTTP error handling**: Network failures or HTTP errors are not explicitly caught
2. **Website structure dependency**: Relies on investing.com's current HTML structure; changes to the site will break the crawler
3. **Rate limiting**: No built-in rate limiting or request throttling
4. **Data validation**: No schema validation on scraped data
5. **Historical range**: Always requests full history from 1970, which may be inefficient for incremental updates

### Maintenance Considerations

Web scrapers require ongoing maintenance due to:
- Changes in target website HTML structure
- Changes in XPath selectors or attribute names
- Changes in URL patterns or API endpoints (even for AJAX calls)
- Anti-scraping measures implemented by the target site

Sources: [FinMind/crawler/government_bonds.py:127-208]()

---

## Technical Dependencies

The crawler module relies on the following external libraries:

| Library | Purpose | Key Usage |
|---------|---------|-----------|
| `requests` | HTTP client | GET/POST requests with custom headers |
| `lxml` | HTML parsing | XPath queries via `etree.HTML()` |
| `pandas` | Data structure | DataFrame construction and manipulation |
| `re` | Pattern matching | Extracting data-id and data-country-id attributes |
| `datetime` | Date handling | Unix timestamp conversion, date arithmetic |

**Base Crawler Import:**
```python
from FinMind.crawler.base import BaseCrawler, USER_AGENT
```

The `USER_AGENT` constant from `BaseCrawler` provides a browser user agent string to avoid detection as a bot.

Sources: [FinMind/crawler/government_bonds.py:6-18]()

---

# Page: Trading Strategies and Backtesting

# Trading Strategies and Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [example/backtest.md](example/backtest.md)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



## Overview

The FinMind backtesting system simulates trading strategies against historical stock price data and evaluates performance using standardized metrics. The system consists of three primary classes: `BackTest` (orchestrates simulation), `Trader` (maintains portfolio state), and `Strategy` (generates trading signals). This page documents the backtesting architecture, pre-built strategy implementations, and the process for creating custom strategies. Related information: data retrieval is covered in [Data Access Layer](#2), and result visualization in [Visualization Tools](#4).

Sources: [FinMind/strategies/base.py:196-791](), [example/backtest.md:1-20]()

## System Architecture

The backtesting system comprises three classes that implement a separation between portfolio management, signal generation, and simulation orchestration.

```mermaid
classDiagram
    class Trader {
        +stock_id: str
        +trader_fund: float
        +hold_volume: float
        +hold_cost: float
        +fee: float
        +tax: float
        +board_lot: int
        +UnrealizedProfit: float
        +RealizedProfit: float
        +EverytimeProfit: float
        +buy(trade_price, trade_lots)
        +sell(trade_price, trade_lots)
        +no_action(trade_price)
        +trade(signal, trade_price)
        -__compute_realtime_status()
        -__confirm_trade_lots()
    }

    class Strategy {
        <<abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +load_strategy_data()*
        +create_trade_sign(stock_price)* DataFrame
        +buy(trade_price, trade_lots)
        +sell(trade_price, trade_lots)
        +no_action(trade_price)
    }

    class BackTest {
        +stock_id: str
        +start_date: str
        +end_date: str
        +trader_fund: float
        +fee: float
        +tax: float
        +trader: Trader
        +strategy: Strategy
        +stock_price: DataFrame
        +buy_rule_list: List
        +sell_rule_list: List
        +add_strategy(strategy)
        +add_indicators(indicators_info_list)
        +add_buy_rule(buy_rule_list)
        +add_sell_rule(sell_rule_list)
        +simulate()
        +plot()
        +final_stats: Series
        +trade_detail: DataFrame
        +compare_market_stats: Series
        -_create_trade_sign()
        -__init_base_data()
        -__compute_final_stats()
        -__compute_compare_market()
    }

    class DataLoader {
        +get_data(dataset, data_id, start_date, end_date)
    }

    BackTest *-- Trader : "creates & manages"
    BackTest --> Strategy : "instantiates"
    BackTest --> DataLoader : "loads data from"
    Strategy --> Trader : "delegates trades to"
    Strategy --> DataLoader : "loads additional data"
```

**Diagram: Class Structure of Backtesting System**

### Trader Class

The `Trader` class maintains portfolio state and executes trade operations. Key responsibilities:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `trader_fund` | float | Available cash balance |
| `hold_volume` | float | Number of shares currently held |
| `hold_cost` | float | Average cost per share |
| `UnrealizedProfit` | float | Mark-to-market profit on open positions |
| `RealizedProfit` | float | Profit from closed positions |
| `EverytimeProfit` | float | Sum of realized and unrealized profit |
| `fee` | float | Trading commission rate (e.g., 0.001425) |
| `tax` | float | Trading tax rate (varies by asset type) |
| `board_lot` | int | Trading unit size (default 1000 shares) |

The `Trader` implements three trading actions:
- `buy(trade_price, trade_lots)`: Deducts funds, increases `hold_volume`, updates `hold_cost` [FinMind/strategies/base.py:59-75]()
- `sell(trade_price, trade_lots)`: Adds funds, decreases `hold_volume`, realizes profit [FinMind/strategies/base.py:78-96]()
- `no_action(trade_price)`: Updates mark-to-market values without trading [FinMind/strategies/base.py:98-100]()

The `trade(signal, trade_price)` method routes to the appropriate action based on signal polarity [FinMind/strategies/base.py:102-108]().

### Strategy Class

The `Strategy` base class defines the interface for signal generation. Subclasses must implement:
- `create_trade_sign(stock_price)`: Returns DataFrame with `signal` column containing {-1, 0, 1} values [FinMind/strategies/base.py:159-194]()

Optional methods:
- `load_strategy_data()`: Load supplementary datasets needed for strategy logic [FinMind/strategies/base.py:175-176]()

### BackTest Class

The `BackTest` class orchestrates the simulation workflow:

1. **Initialization**: Creates `Trader` instance, loads price and dividend data via `DataLoader` [FinMind/strategies/base.py:197-238]()
2. **Configuration**: Accepts strategy class or indicator/rule-based configuration [FinMind/strategies/base.py:240-241](), [FinMind/strategies/base.py:280-386]()
3. **Simulation**: Iterates through trading days, executing signals at each step [FinMind/strategies/base.py:520-574]()
4. **Metrics Calculation**: Computes performance statistics and market comparison [FinMind/strategies/base.py:613-693]()

Output properties:
- `trade_detail`: DataFrame with per-day portfolio state [FinMind/strategies/base.py:706-713]()
- `final_stats`: Series with aggregate metrics [FinMind/strategies/base.py:699-703]()
- `compare_market_detail`: DataFrame comparing cumulative returns [FinMind/strategies/base.py:716-723]()
- `compare_market_stats`: Series comparing annual returns [FinMind/strategies/base.py:726-730]()

Sources: [FinMind/strategies/base.py:36-157](), [FinMind/strategies/base.py:159-194](), [FinMind/strategies/base.py:196-791]()

## Simulation Execution Flow

The `simulate()` method executes the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant BackTest
    participant Strategy
    participant Trader
    participant DataLoader

    User->>BackTest: BackTest(stock_id, start_date, end_date, trader_fund, fee)
    BackTest->>DataLoader: get_data(Dataset.TaiwanStockPrice)
    DataLoader-->>BackTest: stock_price DataFrame
    BackTest->>DataLoader: get_data(Dataset.TaiwanStockDividend)
    DataLoader-->>BackTest: dividend data
    BackTest->>BackTest: merge dividend data into stock_price
    
    User->>BackTest: add_strategy(StrategyClass) or add_indicators()
    User->>BackTest: simulate()
    
    alt Custom Strategy Provided
        BackTest->>Strategy: StrategyClass(trader, stock_id, start_date, end_date, data_loader)
        Strategy->>Strategy: load_strategy_data()
        BackTest->>Strategy: create_trade_sign(stock_price, additional_dataset_obj)
        Strategy-->>BackTest: stock_price with 'signal' column
    else Rule-Based Strategy
        BackTest->>BackTest: _create_trade_sign() using buy_rule_list & sell_rule_list
        BackTest->>BackTest: add 'signal' column to stock_price
    end
    
    loop For each day i in stock_price
        BackTest->>BackTest: signal = stock_price[i-1]['signal']
        BackTest->>BackTest: __compute_div_income(cash_div, stock_div)
        BackTest->>Trader: trade(signal, stock_price[i]['open'])
        alt signal > 0
            Trader->>Trader: buy(trade_price, trade_lots)
        else signal < 0
            Trader->>Trader: sell(trade_price, trade_lots)
        else signal == 0
            Trader->>Trader: no_action(trade_price)
        end
        Trader->>Trader: __compute_realtime_status()
        Trader-->>BackTest: Updated trader state
        BackTest->>BackTest: Append to _trade_detail_dict_list
    end
    
    BackTest->>BackTest: __compute_final_stats()
    BackTest->>BackTest: __compute_compare_market()
    BackTest-->>User: Simulation complete
    User->>BackTest: final_stats, trade_detail, compare_market_stats
```

**Diagram: simulate() Method Execution Sequence**

Key implementation details:

1. **Signal Lag**: Signals generated on day `i-1` are executed at day `i`'s open price [FinMind/strategies/base.py:545-551](). This prevents look-ahead bias.

2. **Dividend Processing**: Cash and stock dividends are distributed before trade execution on ex-dividend dates [FinMind/strategies/base.py:552-555](). Stock dividend fractional shares are converted to cash [FinMind/strategies/base.py:577-611]().

3. **Order Validation**: `Trader.__confirm_trade_lots()` checks fund availability for buys and share availability for sells [FinMind/strategies/base.py:132-156]().

4. **Cost Accounting**: Each trade incurs a fee (minimum 20 NTD or fee% of trade value) and sell-side tax [FinMind/strategies/base.py:66-67](), [FinMind/strategies/base.py:85-86]().

Sources: [FinMind/strategies/base.py:520-574](), [FinMind/strategies/base.py:545-565](), [FinMind/strategies/base.py:577-611]()

## Basic Backtesting Usage

### Initialization Parameters

The `BackTest` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stock_id` | str | "" | Stock or ETF identifier (e.g., "0056", "2330") |
| `start_date` | str | "" | Backtest start date in "YYYY-MM-DD" format |
| `end_date` | str | "" | Backtest end date in "YYYY-MM-DD" format |
| `trader_fund` | float | 0 | Initial capital in the base currency |
| `fee` | float | 0.001425 | Trading commission rate (Taiwan default: 0.1425%) |
| `strategy` | Strategy | None | Strategy class (not instance) to use |
| `data_loader` | DataLoader | None | DataLoader instance (creates new if None) |
| `token` | str | "" | FinMind API token for DataLoader |

The constructor automatically determines the appropriate `tax` rate by querying the asset's underlying type [FinMind/strategies/base.py:214-215]().

### Example: Pre-built Strategy

```python
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)

bt.add_strategy(strategies.KdCrossOver)
bt.simulate()

# Access results
trade_detail = bt.trade_detail
final_stats = bt.final_stats
compare_market_stats = bt.compare_market_stats
```

The `add_strategy()` method accepts a class reference (not an instance). The `BackTest` instantiates the strategy during `simulate()` [FinMind/strategies/base.py:240-241]().

Sources: [FinMind/strategies/base.py:197-238](), [example/backtest.md:26-57]()

## Performance Metrics

### final_stats Output

The `final_stats` property returns a pandas Series with the following fields:

| Metric | Calculation | Description |
|--------|-------------|-------------|
| `MeanProfit` | `mean(EverytimeProfit)` | Average daily profit [FinMind/strategies/base.py:614-616]() |
| `MaxLoss` | `min(EverytimeProfit)` | Maximum drawdown in absolute value [FinMind/strategies/base.py:617-619]() |
| `FinalProfit` | `EverytimeProfit[-1]` | Terminal portfolio profit [FinMind/strategies/base.py:620-622]() |
| `MeanProfitPer` | `(MeanProfit / trader_fund) * 100` | Mean profit as percentage [FinMind/strategies/base.py:623-625]() |
| `FinalProfitPer` | `(FinalProfit / trader_fund) * 100` | Final return percentage [FinMind/strategies/base.py:626-628]() |
| `MaxLossPer` | `(MaxLoss / trader_fund) * 100` | Maximum loss percentage [FinMind/strategies/base.py:629-631]() |
| `AnnualReturnPer` | `period_return2annual_return(FinalProfitPer/100, years) * 100` | Annualized return [FinMind/strategies/base.py:632-639]() |
| `AnnualSharpRatio` | `calculate_sharp_ratio(mean_return, std_return)` | Sharpe ratio (annualized) [FinMind/strategies/base.py:640-648]() |

### trade_detail Output

The `trade_detail` property returns a DataFrame with per-day portfolio state:

| Column | Description |
|--------|-------------|
| `date` | Trading date |
| `stock_id` | Asset identifier |
| `trader_fund` | Available cash |
| `hold_volume` | Shares held |
| `hold_cost` | Average cost per share |
| `trade_price` | Open price on this date |
| `signal` | Signal that triggered today's trade |
| `UnrealizedProfit` | Mark-to-market P&L on open position |
| `RealizedProfit` | Cumulative profit from closed trades |
| `EverytimeProfit` | Total profit (realized + unrealized) |
| `EverytimeTotalProfit` | `trader_fund + EverytimeProfit` |
| `CashEarningsDistribution` | Cash dividend received |
| `StockEarningsDistribution` | Stock dividend received |

### compare_market_stats Output

Compares strategy performance against TAIEX (Taiwan Stock Exchange Index):

| Metric | Description |
|--------|-------------|
| `AnnualTaiexReturnPer` | TAIEX annualized return over backtest period [FinMind/strategies/base.py:687-693]() |
| `AnnualReturnPer` | Strategy annualized return (same as `final_stats.AnnualReturnPer`) |

The comparison uses log returns and cumulative daily return calculation [FinMind/strategies/base.py:653-685]().

Sources: [FinMind/strategies/base.py:613-648](), [FinMind/strategies/base.py:706-713](), [FinMind/strategies/base.py:653-693]()


## Pre-built Strategy Implementations

FinMind provides 10+ pre-built strategy classes in the `FinMind.strategies` module:

| Strategy Class | Signal Logic | Parameters | Test Reference |
|----------------|--------------|------------|----------------|
| `ContinueHolding` | Holds position continuously | None | [tests/strategies/test_strategies.py:35-94]() |
| `Bias` | Buy: BIAS < -7<br>Sell: BIAS > 8 | `ma_days=24` | [tests/strategies/test_strategies.py:391-441]() |
| `NaiveKd` | Buy: K < 20<br>Sell: K > 80 | `k_days=9` | [tests/strategies/test_strategies.py:444-479]() |
| `KdCrossOver` | Buy: K crosses above D<br>Sell: K crosses below D | `k_days=9` | [tests/strategies/test_strategies.py:614-648]() |
| `MacdCrossOver` | Buy: MACD crosses above signal<br>Sell: MACD crosses below signal | `fast=12, slow=26, signal=9` | [tests/strategies/test_strategies.py:1079-1113]() |
| `MaCrossOver` | Buy: Short MA crosses above Long MA<br>Sell: Short MA crosses below Long MA | `short_term=10, long_term=30` | [tests/strategies/test_strategies.py:1152-1171]() |
| `InstitutionalInvestorsFollower` | Buy: Institutional net selling<br>Sell: Institutional net buying | None | [tests/strategies/test_strategies.py:747-781]() |
| `ShortSaleMarginPurchaseRatio` | Buy: Ratio < 0.3 & inst. sell<br>Sell: Ratio > 0.3 & inst. buy | None | [tests/strategies/test_strategies.py:935-969]() |
| `MaxMinPeriodBias` | Buy: Price at period low<br>Sell: Price at period high | `period_days=120` | [tests/strategies/test_strategies.py:1240-1259]() |

Usage pattern for all pre-built strategies:
```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(strategies.KdCrossOver)  # Pass class, not instance
bt.simulate()
```

Sources: [tests/strategies/test_strategies.py:35-1326]()

## Custom Strategy Development

### Strategy Base Class Interface

Custom strategies must inherit from `Strategy` and implement the `create_trade_sign()` method:

```mermaid
classDiagram
    class Strategy {
        <<abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +__init__(trader, stock_id, start_date, end_date, data_loader)
        +load_strategy_data()*
        +create_trade_sign(stock_price, additional_dataset_obj)* DataFrame
    }
    
    class CustomStrategy {
        +create_trade_sign(stock_price, additional_dataset_obj) DataFrame
        +load_strategy_data()
    }
    
    Strategy <|-- CustomStrategy : "inherits"
```

**Diagram: Custom Strategy Inheritance Pattern**

### Implementation Requirements

The `create_trade_sign()` method must:

1. Accept `stock_price` DataFrame as input [FinMind/strategies/base.py:530-532]()
2. Add a `signal` column with values in {-1, 0, 1}
3. Return the modified DataFrame

Signal semantics:
- `signal = 1`: Buy one lot (1000 shares) at next day's open
- `signal = 0`: No action
- `signal = -1`: Sell one lot at next day's open

### Example: Dollar-Cost Averaging Strategy

```python
import pandas as pd
from FinMind.strategies.base import Strategy

class DollarCostAveraging(Strategy):
    """Buy one lot every N days."""
    
    buy_freq_day = 30
    
    def load_strategy_data(self):
        # Optional: Load supplementary data
        pass
    
    def create_trade_sign(
        self, 
        stock_price: pd.DataFrame, 
        additional_dataset_obj=None
    ) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price
```

Usage:
```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=DataLoader(),
)
bt.add_strategy(DollarCostAveraging)
bt.simulate()
```

### Accessing Additional Data

The `additional_dataset_obj` parameter provides access to the `BackTest` instance, allowing strategies to access attributes like:
- `additional_dataset_obj.stock_price`: Base price data
- Any datasets loaded via `_additional_dataset()` [FinMind/strategies/base.py:462-472]()

Sources: [FinMind/strategies/base.py:159-194](), [example/backtest.md:65-111]()

## Rule-Based Strategy Configuration

The `BackTest` class supports creating strategies without custom code by combining technical indicators with threshold rules.

```mermaid
graph TD
    BackTest["BackTest Object"]
    add_indicators["add_indicators(indicators_info_list)"]
    add_buy_rule["add_buy_rule(buy_rule_list)"]
    add_sell_rule["add_sell_rule(sell_rule_list)"]
    _create_trade_sign["_create_trade_sign()"]
    _create_buy_sign["_create_buy_sign()"]
    _create_sell_sign["_create_sell_sign()"]
    stock_price["stock_price DataFrame with 'signal' column"]
    
    BackTest --> add_indicators
    add_indicators --> add_buy_rule
    add_buy_rule --> add_sell_rule
    add_sell_rule --> simulate["simulate()"]
    
    simulate --> _create_trade_sign
    _create_trade_sign --> _create_buy_sign
    _create_trade_sign --> _create_sell_sign
    _create_buy_sign --> merge["Combine buy_sign + sell_sign"]
    _create_sell_sign --> merge
    merge --> stock_price
```

**Diagram: Rule-Based Strategy Construction Flow**

### Configuration Methods

| Method | Parameters | Purpose |
|--------|------------|---------|
| `add_indicators()` | `indicators_info_list: List[IndicatorsInfo]` | Compute technical indicators on `stock_price` [FinMind/strategies/base.py:280-318]() |
| `add_buy_rule()` | `buy_rule_list: List[AddBuySellRule]` | Define conditions for buy signals [FinMind/strategies/base.py:330-357]() |
| `add_sell_rule()` | `sell_rule_list: List[AddBuySellRule]` | Define conditions for sell signals [FinMind/strategies/base.py:359-386]() |

### Rule Evaluation Logic

Buy and sell rules are combined with AND logic:
- `buy_signal_0 AND buy_signal_1 AND ... → buy_sign = 1` [FinMind/strategies/base.py:421-424]()
- `sell_signal_0 AND sell_signal_1 AND ... → sell_sign = -1` [FinMind/strategies/base.py:443-446]()
- Final signal: `signal = buy_sign + sell_sign` [FinMind/strategies/base.py:455-459]()

### Example: BIAS Threshold Strategy

```python
from FinMind import strategies
from FinMind.schema.indicators import AddBuySellRule, Indicators, IndicatorsInfo
from FinMind.schema.rule import Rule

backtest = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    token="your_token",
)

# Step 1: Calculate BIAS indicator with 24-day MA
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

# Step 2: Buy when BIAS < -7
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,  # or "<"
            threshold=-7,
        )
    ]
)

# Step 3: Sell when BIAS > 8
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,  # or ">"
            threshold=8,
        )
    ]
)

backtest.simulate()
```

### Example: Multi-Condition Strategy

Combining institutional investor data with margin trading ratio:

```python
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.InstitutionalInvestorsOverBuy),
        IndicatorsInfo(name=Indicators.ShortSaleMarginPurchaseRatio),
    ]
)

# Buy when: (1) Institutions are net selling AND (2) Margin ratio < 0.3
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.InstitutionalInvestorsOverBuy,
            more_or_less_than="<",
            threshold=0,
        ),
        AddBuySellRule(
            indicators=Indicators.ShortSaleMarginPurchaseRatio,
            more_or_less_than="<",
            threshold=0.3,
        ),
    ]
)

# Sell when: (1) Institutions are net buying AND (2) Margin ratio > 0.3
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.InstitutionalInvestorsOverBuy,
            more_or_less_than=">",
            threshold=0,
        ),
        AddBuySellRule(
            indicators=Indicators.ShortSaleMarginPurchaseRatio,
            more_or_less_than=">",
            threshold=0.3,
        ),
    ]
)
```

Both conditions must be true for the signal to trigger [FinMind/strategies/base.py:421-424]().

Sources: [FinMind/strategies/base.py:280-386](), [FinMind/strategies/base.py:405-460](), [tests/strategies/test_strategies.py:323-389](), [tests/strategies/test_strategies.py:1008-1076]()

## Result Visualization

The `BackTest.plot()` method generates a matplotlib figure with two subplots:

**Top Panel**: Profit and position tracking
- `UnrealizedProfit` line (left y-axis)
- `RealizedProfit` line (left y-axis)
- `EverytimeProfit` line (left y-axis)
- `hold_volume` bar chart (right y-axis, semi-transparent)

**Bottom Panel**: Price tracking
- `trade_price` (open price) line
- `hold_cost` (average cost) line

Method signature:
```python
bt.plot(
    title: str = "Backtest Result",
    x_label: str = "Time",
    y_label: str = "Profit",
    grid: bool = True,
)
```

Implementation uses `matplotlib.pyplot` and `matplotlib.gridspec` [FinMind/strategies/base.py:732-791](). The method requires matplotlib to be installed separately.

Sources: [FinMind/strategies/base.py:732-791]()

## Trade Signals and Execution

When backtesting, the system follows this signal convention:

| Signal Value | Action |
|--------------|--------|
| 1 | Buy one lot at tomorrow's open price |
| -1 | Sell one lot at tomorrow's open price |
| 0 | No action |

The `Trader` class executes trades based on these signals, taking into account:
- Available funds
- Current positions
- Trading costs (fees and taxes)
- Position sizing

Sources: [FinMind/strategies/base.py:36-157](), [example/backtest.md:7-12]()

## Performance Considerations

When running backtests, consider the following:

1. **Look-ahead bias**: Ensure your strategy doesn't use future data that wouldn't have been available at the time of trading.
2. **Overfitting**: Be cautious about optimizing strategies too specifically to historical data.
3. **Transaction costs**: The backtesting system accounts for fees and taxes, which significantly impact real-world performance.
4. **Dividend adjustments**: The system handles stock and cash dividends appropriately.

Sources: [FinMind/strategies/base.py:577-611]()

---

# Page: BackTest Engine

# BackTest Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [example/backtest.md](example/backtest.md)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



## Purpose and Scope

The BackTest Engine is the core simulation component that executes trading strategies against historical data and calculates performance metrics. This document covers the `BackTest` class, the `Trader` portfolio state machine, the simulation loop mechanics, dividend handling, and performance metric calculations.

For information about defining strategies and signal generation logic, see [Strategy Framework](#3.2). For pre-built strategy implementations, see [Pre-built Strategies](#3.3). For detailed explanation of output metrics and benchmarking, see [Performance Metrics and Results](#3.4).

## System Architecture

The BackTest Engine consists of three primary components that work together to simulate trading activity:

```mermaid
graph TB
    subgraph "BackTest Engine"
        BT[BackTest<br/>Orchestration & Configuration]
        TR[Trader<br/>Portfolio State Machine]
        DL[DataLoader<br/>Market Data Provider]
    end
    
    subgraph "Input Data"
        PRICE[Stock Price OHLCV<br/>TaiwanStockPrice]
        DIV[Dividend Data<br/>TaiwanStockDividend]
        BENCH[Benchmark Data<br/>TAIEX]
    end
    
    subgraph "Strategy Layer"
        STRAT[Strategy Instance<br/>create_trade_sign]
        RULES[Rule-Based Logic<br/>add_indicators<br/>add_buy_rule<br/>add_sell_rule]
    end
    
    subgraph "Simulation Process"
        INIT[Initialize<br/>trader_fund, fee, tax]
        LOOP[Daily Loop<br/>Process Signals]
        DIVPROC[Dividend Processing<br/>__compute_div_income]
        TRADE[Execute Trade<br/>buy/sell/no_action]
    end
    
    subgraph "Output"
        TD[trade_detail<br/>Transaction Log]
        FS[final_stats<br/>Performance Metrics]
        CMD[compare_market_detail<br/>vs TAIEX]
        CMS[compare_market_stats<br/>Benchmark Comparison]
    end
    
    DL -->|loads| PRICE
    DL -->|loads| DIV
    DL -->|loads| BENCH
    
    BT -->|creates| TR
    BT -->|uses| DL
    
    PRICE -->|merged with| DIV
    PRICE -->|input to| STRAT
    PRICE -->|input to| RULES
    
    STRAT -->|generates signal| LOOP
    RULES -->|generates signal| LOOP
    
    INIT --> LOOP
    LOOP -->|for each day| DIVPROC
    DIVPROC --> TRADE
    TRADE -->|updates| TR
    TR -->|state| LOOP
    
    LOOP -->|generates| TD
    TD -->|calculates| FS
    TD -->|compares with| BENCH
    BENCH -->|generates| CMD
    CMD -->|generates| CMS
```

**Sources:** [FinMind/strategies/base.py:196-792]()

## BackTest Class Initialization

The `BackTest` class is initialized with configuration parameters that define the simulation environment:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stock_id` | str | "" | Stock/asset identifier (e.g., "0056", "2330") |
| `start_date` | str | "" | Backtest start date (YYYY-MM-DD format) |
| `end_date` | str | "" | Backtest end date (YYYY-MM-DD format) |
| `trader_fund` | float | 0 | Initial capital in currency units |
| `fee` | float | 0.001425 | Trading fee rate (default 0.1425%) |
| `strategy` | Strategy | None | Strategy class to use for signal generation |
| `data_loader` | DataLoader | None | DataLoader instance (auto-created if None) |
| `token` | str | "" | FinMind API token for data access |

The initialization process performs several automatic setup steps:

```mermaid
graph LR
    INIT[BackTest.__init__] --> DL[Create DataLoader<br/>if not provided]
    DL --> TAX[Determine Trading Tax<br/>get_asset_underlying_type<br/>get_underlying_trading_tax]
    TAX --> TRADER[Create Trader Instance<br/>hold_volume=0<br/>hold_cost=0]
    TRADER --> DATA[Load Base Data<br/>__init_base_data]
    DATA --> PRICE[Load Stock Price<br/>TaiwanStockPrice]
    DATA --> DIV[Load Dividend Data<br/>TaiwanStockDividend]
    DIV --> MERGE[Merge Dividend Dates<br/>CashExDividendTradingDate<br/>StockExDividendTradingDate]
    MERGE --> PERIOD[Calculate Trading Period<br/>days2years]
```

**Tax Rate Determination:** The engine automatically determines the appropriate tax rate based on the asset type. For most stocks, the tax rate is 0.003 (0.3%). For ETFs, it is 0.001 (0.1%). This is handled by `get_asset_underlying_type()` and `get_underlying_trading_tax()` utility functions.

**Dividend Data Merging:** Dividend information is merged into the stock price DataFrame using left joins on `stock_id` and `date`. Two columns are added: `CashEarningsDistribution` for cash dividends and `StockEarningsDistribution` for stock dividends. Missing values are filled with 0.

**Sources:** [FinMind/strategies/base.py:196-238](), [FinMind/strategies/base.py:474-519](), [FinMind/strategies/utils.py:1-117]()

## Trader Component

The `Trader` class is a finite state machine that maintains portfolio state and executes trading actions. It tracks:

- `trader_fund`: Available cash for trading
- `hold_volume`: Current position size in shares
- `hold_cost`: Average cost basis per share
- `UnrealizedProfit`: Mark-to-market profit on current holdings
- `RealizedProfit`: Cumulative profit from closed positions
- `EverytimeProfit`: Total profit (Realized + Unrealized)

### State Machine Operations

```mermaid
stateDiagram-v2
    [*] --> NoPosition: Initialize
    
    NoPosition --> Holding: buy()<br/>signal > 0
    Holding --> Holding: buy()<br/>signal > 0<br/>(add to position)
    Holding --> Holding: no_action()<br/>signal = 0<br/>(update MTM)
    Holding --> ReducedPosition: sell()<br/>signal < 0<br/>(partial)
    Holding --> NoPosition: sell()<br/>signal < 0<br/>(complete)
    
    ReducedPosition --> Holding: buy()<br/>signal > 0
    ReducedPosition --> ReducedPosition: sell()<br/>signal < 0
    ReducedPosition --> NoPosition: sell()<br/>signal < 0<br/>(complete)
    ReducedPosition --> ReducedPosition: no_action()<br/>signal = 0
    
    NoPosition --> NoPosition: no_action()<br/>signal = 0
    NoPosition --> NoPosition: sell()<br/>signal < 0<br/>(no holdings)
    NoPosition --> NoPosition: buy()<br/>signal > 0<br/>(insufficient funds)
```

### Buy Operation

The `buy()` method executes a purchase when `signal > 0`:

1. **Validation:** Confirms sufficient funds using `__have_enough_money()`
2. **Volume Calculation:** `trade_volume = trade_lots * board_lot` (board_lot defaults to 1000 shares)
3. **Fee Calculation:** `buy_fee = max(20.0, trade_price * trade_volume * fee)` (minimum NT$20)
4. **Cost Basis Update:** Weighted average of previous holdings and new purchase
5. **Fund Deduction:** `trader_fund -= (buy_price + buy_fee)`

**Formula for Updated Cost Basis:**
```
new_hold_cost = (old_hold_volume * old_hold_cost + buy_total_price) / new_hold_volume
```

**Sources:** [FinMind/strategies/base.py:59-76](), [FinMind/strategies/base.py:119-156]()

### Sell Operation

The `sell()` method executes a sale when `signal < 0`:

1. **Validation:** Confirms sufficient holdings using `__have_enough_volume()`
2. **Volume Calculation:** `trade_volume = abs(trade_lots) * board_lot`
3. **Fee and Tax Calculation:**
   - `sell_fee = max(20.0, trade_price * trade_volume * fee)`
   - `sell_tax = trade_price * trade_volume * tax`
4. **Realized Profit Update:** `RealizedProfit += sell_total_price - (hold_cost * trade_volume)`
5. **Fund Addition:** `trader_fund += (sell_price - sell_tax - sell_fee)`
6. **Volume Reduction:** `hold_volume -= trade_volume`

**Sources:** [FinMind/strategies/base.py:78-96]()

### Mark-to-Market Calculation

After every action (buy, sell, or no_action), the `__compute_realtime_status()` method updates unrealized profit:

```
UnrealizedProfit = (trade_price * hold_volume) 
                   - (hold_cost * hold_volume) 
                   - estimated_sell_fee 
                   - estimated_sell_tax

EverytimeProfit = RealizedProfit + UnrealizedProfit
```

This calculation assumes liquidating the entire position at the current price, accounting for exit fees and taxes.

**Sources:** [FinMind/strategies/base.py:110-117]()

## Signal Generation Methods

The BackTest engine supports two approaches for generating trading signals:

### Rule-Based Signal Generation

Rule-based strategies use the `add_indicators()`, `add_buy_rule()`, and `add_sell_rule()` methods to define trading logic declaratively:

```mermaid
graph TB
    INDICATORS[add_indicators<br/>IndicatorsInfo list] --> CALC[Calculate Indicators<br/>BIAS, KD, MACD, etc.]
    
    CALC --> BUY_RULES[add_buy_rule<br/>AddBuySellRule list]
    CALC --> SELL_RULES[add_sell_rule<br/>AddBuySellRule list]
    
    BUY_RULES --> BUY_SIGNS[Create Buy Signals<br/>buy_signal_0, buy_signal_1, ...]
    BUY_SIGNS --> BUY_COMBINE[Combine with AND<br/>buy_sign = all signals true]
    
    SELL_RULES --> SELL_SIGNS[Create Sell Signals<br/>sell_signal_0, sell_signal_1, ...]
    SELL_SIGNS --> SELL_COMBINE[Combine with AND<br/>sell_sign = all signals true * -1]
    
    BUY_COMBINE --> FINAL[Combine Buy & Sell<br/>signal = buy_sign + sell_sign]
    SELL_COMBINE --> FINAL
    
    FINAL --> CLIP[Clip to Range<br/>signal in {-1, 0, 1}]
```

**Rule Evaluation Logic:** Each rule compares an indicator value against a threshold using operators (`<`, `>`, `=`, `<=`, `>=`). Multiple rules for the same action (buy or sell) are combined using AND logic—all conditions must be true for the signal to trigger.

**Sources:** [FinMind/strategies/base.py:280-460]()

### Custom Strategy Signal Generation

Custom strategies inherit from the `Strategy` base class and implement `create_trade_sign()`:

```python
# Example structure (not actual code)
class CustomStrategy(Strategy):
    def create_trade_sign(self, stock_price: pd.DataFrame, 
                         additional_dataset_obj: BackTest) -> pd.DataFrame:
        # Custom logic to create stock_price['signal'] column
        # signal values: -1 (sell), 0 (hold), 1 (buy)
        return stock_price
```

The `simulate()` method detects which approach is used: if `self.strategy` is set, it instantiates the strategy and calls `create_trade_sign()`; otherwise, it uses `_create_trade_sign()` for rule-based logic.

**Sources:** [FinMind/strategies/base.py:520-537](), [FinMind/strategies/base.py:159-194]()

## Simulation Loop

The `simulate()` method executes the core backtesting logic by iterating through each trading day:

```mermaid
graph TD
    START[simulate] --> SIGNAL_GEN{Strategy<br/>Defined?}
    SIGNAL_GEN -->|Yes| CUSTOM[Call Strategy.create_trade_sign]
    SIGNAL_GEN -->|No| RULES[Call _create_trade_sign]
    
    CUSTOM --> VALIDATE[Validate 'signal' column exists]
    RULES --> VALIDATE
    
    VALIDATE --> SORT{Data<br/>Sorted?}
    SORT -->|No| SORT_DATA[Sort by index]
    SORT -->|Yes| LOOP_START
    SORT_DATA --> LOOP_START[Initialize Loop<br/>i = 0]
    
    LOOP_START --> LOOP{i < len<br/>stock_price?}
    LOOP -->|No| CALC_STATS[Calculate Statistics]
    LOOP -->|Yes| GET_SIGNAL[Get Signal from Previous Day<br/>signal = stock_price.loc[i-1, 'signal']<br/>or 0 if i=0]
    
    GET_SIGNAL --> GET_PRICE[Get Trade Price<br/>trade_price = stock_price.loc[i, 'open']]
    GET_PRICE --> GET_DIV[Get Dividend Data<br/>cash_div, stock_div]
    
    GET_DIV --> PROCESS_DIV[Process Dividends<br/>__compute_div_income]
    PROCESS_DIV --> EXECUTE[Execute Trade<br/>trader.trade signal, trade_price]
    
    EXECUTE --> RECORD[Record Trade Detail<br/>append to _trade_detail_dict_list]
    RECORD --> INCREMENT[i += 1]
    INCREMENT --> LOOP
    
    CALC_STATS --> FINAL_STATS[__compute_final_stats]
    FINAL_STATS --> COMPARE[__compute_compare_market]
    COMPARE --> END[Return]
```

**Key Implementation Details:**

1. **Signal Lag:** The signal from day `i-1` determines the action on day `i`. This prevents look-ahead bias.

2. **Trade Price:** Trades execute at the opening price (`open`) of day `i`, simulating realistic market entry.

3. **Execution Order:** For each day:
   - Load dividend data
   - Process dividends (updates `trader_fund` and `hold_volume`)
   - Execute trade based on signal
   - Record state snapshot

4. **State Recording:** Each iteration appends a dictionary to `_trade_detail_dict_list` containing:
   - All `Trader.__dict__` attributes
   - Current signal value
   - Dividend amounts

**Sources:** [FinMind/strategies/base.py:520-575]()

## Dividend Processing

The `__compute_div_income()` static method handles cash and stock dividend distributions:

### Cash Dividends

Cash dividends are directly added to `trader_fund`:
```
gain_cash = CashEarningsDistribution * hold_volume
trader_fund += gain_cash
RealizedProfit += gain_cash
```

### Stock Dividends

Stock dividends increase holdings but require fractional share handling:

1. **Calculate Stock Gain:** `gain_stock_div = StockEarningsDistribution * hold_volume / 10`
2. **Separate Fractional Shares:** `gain_stock_frac = gain_stock_div % 1`
3. **Integer Shares Added:** `hold_volume += floor(gain_stock_div)`
4. **Fractional Shares Converted to Cash:** `gain_cash += gain_stock_frac * 10`

**Cost Basis Adjustment:** The cost basis per share is recalculated to maintain the original total cost:
```
new_hold_cost = (origin_cost * hold_volume) / new_hold_volume
```

This ensures that dividend distributions do not artificially inflate unrealized profit calculations.

**Profit Accounting:** Dividend income is added to `RealizedProfit` to reflect actual cash received, even though it doesn't come from selling shares.

**Sources:** [FinMind/strategies/base.py:576-612]()

## Performance Metrics Calculation

After simulation completes, the `__compute_final_stats()` method calculates performance metrics:

| Metric | Formula | Description |
|--------|---------|-------------|
| `MeanProfit` | `mean(EverytimeProfit)` | Average total profit across all days |
| `MaxLoss` | `min(EverytimeProfit)` | Maximum drawdown in absolute terms |
| `FinalProfit` | `EverytimeProfit[-1]` | Total profit at simulation end |
| `MeanProfitPer` | `MeanProfit / trader_fund * 100` | Average profit percentage |
| `FinalProfitPer` | `FinalProfit / trader_fund * 100` | Final profit percentage |
| `MaxLossPer` | `MaxLoss / trader_fund * 100` | Maximum drawdown percentage |
| `AnnualReturnPer` | `period_return2annual_return(...)` | Annualized return percentage |
| `AnnualSharpRatio` | `calculate_sharp_ratio(...)` | Risk-adjusted return metric |

### Sharpe Ratio Calculation

The Sharpe ratio quantifies risk-adjusted returns:

1. **Calculate Time-Step Returns:**
```
time_step_returns = (EverytimeProfit[t] - EverytimeProfit[t-1]) 
                    / (EverytimeProfit[t-1] + trader_fund)
```

2. **Compute Mean and Standard Deviation:**
```
strategy_return = mean(time_step_returns)
strategy_std = std(time_step_returns)
```

3. **Annualize Sharpe Ratio:**
```
AnnualSharpRatio = (strategy_return / strategy_std) * sqrt(252)
```

The factor of 252 represents trading days per year.

**Sources:** [FinMind/strategies/base.py:613-649](), [FinMind/strategies/utils.py:1-117]()

## Market Comparison Calculation

The `__compute_compare_market()` method benchmarks strategy performance against TAIEX:

```mermaid
graph LR
    TRADE[trade_detail<br/>EverytimeTotalProfit] --> CUMRET[Calculate Cumulative Returns<br/>log returns & cumsum]
    
    TAIEX_LOAD[Load TAIEX Data<br/>TaiwanStockPrice<br/>stock_id=TAIEX] --> TAIEX_RET[Calculate TAIEX Returns<br/>log returns & cumsum]
    
    CUMRET --> MERGE[Merge on Date]
    TAIEX_RET --> MERGE
    
    MERGE --> DETAIL[compare_market_detail<br/>CumDailyReturn<br/>CumTaiExDailyReturn]
    
    DETAIL --> ANNUALIZE[Annualize Returns<br/>period_return2annual_return]
    
    ANNUALIZE --> STATS[compare_market_stats<br/>AnnualTaiexReturnPer<br/>AnnualReturnPer]
```

**Log Returns:** The engine uses logarithmic returns for both strategy and benchmark:
```
log_return[t] = ln(value[t]) - ln(value[t-1])
cumulative_return = sum(log_return)
```

This allows for easier comparison and accurate annualization.

**Sources:** [FinMind/strategies/base.py:650-697]()

## Output Properties

The BackTest class exposes four output properties that transform internal DataFrames using schema validation:

### trade_detail

Returns a DataFrame with each row representing one trading day, containing:

| Column | Type | Description |
|--------|------|-------------|
| `stock_id` | str | Stock identifier |
| `date` | str | Trading date |
| `trader_fund` | float | Available cash |
| `hold_volume` | int | Current position size |
| `hold_cost` | float | Average cost per share |
| `trade_price` | float | Trade execution price (open) |
| `UnrealizedProfit` | float | Mark-to-market profit |
| `RealizedProfit` | float | Realized profit |
| `EverytimeProfit` | float | Total profit |
| `EverytimeTotalProfit` | float | Total portfolio value |
| `signal` | int | Trading signal (-1, 0, 1) |
| `board_lot` | int | Shares per lot (typically 1000) |
| `CashEarningsDistribution` | float | Cash dividend received |
| `StockEarningsDistribution` | float | Stock dividend received |

**Sources:** [FinMind/strategies/base.py:706-713]()

### final_stats

Returns a pandas Series with performance summary:

```
{
    'MeanProfit': float,
    'MaxLoss': float,
    'FinalProfit': float,
    'MeanProfitPer': float,
    'FinalProfitPer': float,
    'MaxLossPer': float,
    'AnnualReturnPer': float,
    'AnnualSharpRatio': float
}
```

**Sources:** [FinMind/strategies/base.py:699-703]()

### compare_market_detail

Returns a DataFrame comparing strategy vs. TAIEX cumulative returns:

| Column | Type | Description |
|--------|------|-------------|
| `date` | str | Trading date |
| `EverytimeTotalProfit` | float | Strategy portfolio value |
| `CumDailyReturn` | float | Strategy cumulative log return |
| `CumTaiExDailyReturn` | float | TAIEX cumulative log return |

**Sources:** [FinMind/strategies/base.py:716-723]()

### compare_market_stats

Returns a pandas Series with annualized return comparison:

```
{
    'AnnualTaiexReturnPer': float,
    'AnnualReturnPer': float
}
```

**Sources:** [FinMind/strategies/base.py:726-730]()

## Usage Patterns

### Pattern 1: Using Pre-built Strategies

```python
# From example code (not actual file content)
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(strategies.KdCrossOver)
bt.simulate()

# Access results
trade_detail = bt.trade_detail
final_stats = bt.final_stats
compare_market_stats = bt.compare_market_stats
```

**Sources:** [example/backtest.md:22-57]()

### Pattern 2: Using Rule-Based Strategies

```python
# From example usage patterns in tests
backtest = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    token=FINMIND_API_TOKEN,
)

backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,
            threshold=-7,
        )
    ]
)

backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,
            threshold=8,
        )
    ]
)

backtest.simulate()
```

**Sources:** [tests/strategies/test_strategies.py:323-341]()

### Pattern 3: Custom Strategy Implementation

```python
# From example code (not actual file content)
class customer_strategy(Strategy):
    buy_freq_day = 30

    def create_trade_sign(self, stock_price: pd.DataFrame) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price

bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(customer_strategy)
bt.simulate()
```

**Sources:** [example/backtest.md:59-112]()

## Implementation Notes

### Board Lot Configuration

The `board_lot` parameter in the `Trader` class defaults to 1000, representing the standard trading unit for Taiwan stocks. This means:
- `signal = 1` buys 1000 shares
- `signal = -1` sells 1000 shares

This parameter is configurable in the `Trader` constructor but not exposed in the `BackTest` initialization.

**Sources:** [FinMind/strategies/base.py:36-54]()

### Fee and Tax Minimums

The engine enforces minimum fee requirements:
- **Minimum Trading Fee:** NT$20 per transaction
- **Fee Formula:** `max(20.0, trade_price * trade_volume * fee)`

This reflects real-world brokerage fee structures in Taiwan markets.

**Sources:** [FinMind/strategies/base.py:66-67](), [FinMind/strategies/base.py:85-86]()

### Data Validation

All output properties use schema validation via pydantic models defined in `FinMind.schema`:
- `TradeDetail` for `trade_detail`
- `FinalStats` for `final_stats`
- `CompareMarketDetail` for `compare_market_detail`
- `CompareMarketStats` for `compare_market_stats`

This ensures type safety and data consistency.

**Sources:** [FinMind/strategies/base.py:12-17](), [FinMind/strategies/base.py:699-730]()

### Index Sorting Warning

If the stock price DataFrame index is not sorted in ascending order, the simulation issues a warning and automatically sorts the data. This prevents temporal ordering errors during the simulation loop.

**Sources:** [FinMind/strategies/base.py:538-543]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/crawler/commodities.py](FinMind/crawler/commodities.py)
- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [FinMind/strategies/continue_holding.py](FinMind/strategies/continue_holding.py)
- [FinMind/strategies/institutional_investors_follower.py](FinMind/strategies/institutional_investors_follower.py)
- [FinMind/strategies/macd_crossover.py](FinMind/strategies/macd_crossover.py)
- [FinMind/strategies/max_min_period_bias.py](FinMind/strategies/max_min_period_bias.py)
- [FinMind/strategies/short_sale_margin_purchase_ratio.py](FinMind/strategies/short_sale_margin_purchase_ratio.py)
- [FinMind/strategies/utils.py](FinMind/strategies/utils.py)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



The Strategy Framework is the core component of FinMind that enables the design, implementation, and backtesting of trading strategies. This framework provides the necessary abstractions to create custom trading strategies and evaluate their performance against historical financial data.

For information about pre-built trading strategies that leverage this framework, see [Pre-built Strategies](#3.2).

## Core Components

The Strategy Framework consists of three primary components that work together to simulate trading activities:

```mermaid
classDiagram
    class Trader {
        +stock_id: str
        +trader_fund: float
        +hold_volume: float
        +hold_cost: float
        +buy(trade_price, trade_lots)
        +sell(trade_price, trade_lots)
        +trade(signal, trade_price)
    }

    class Strategy {
        <<Abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +load_strategy_data()
        +create_trade_sign(stock_price) DataFrame
        +trade(signal, trade_price)
    }

    class BackTest {
        +stock_id: str
        +start_date: str
        +end_date: str
        +trader_fund: float
        +trader: Trader
        +strategy: Strategy
        +add_strategy(strategy)
        +add_indicators(indicators_info_list)
        +add_buy_rule(buy_rule_list)
        +add_sell_rule(sell_rule_list)
        +simulate()
        +plot()
        +final_stats()
    }

    BackTest *-- Trader
    BackTest *-- Strategy
```

Sources: [FinMind/strategies/base.py:36-791]()

### Trader

The `Trader` class manages the trading mechanics and portfolio status. It:

- Tracks the available funds and asset holdings
- Executes buy and sell operations
- Calculates profits (both realized and unrealized)
- Manages trading constraints like available funds and holdings

```python
trader = Trader(
    stock_id="2330",      # Asset to trade
    trader_fund=500000,   # Initial capital
    hold_volume=0,        # Initial holdings
    hold_cost=0,          # Initial cost basis
    fee=0.001425,         # Trading fee
    tax=0.003             # Trading tax
)
```

Sources: [FinMind/strategies/base.py:36-157]()

### Strategy

The `Strategy` abstract class serves as a template for implementing trading strategies. It:

- Defines the interface for strategy implementation
- Provides access to market data via DataLoader
- Requires concrete implementations to define trading signals
- Delegates actual trading operations to a Trader instance

The key method that must be implemented by any strategy is `create_trade_sign()`, which generates trading signals (buy, sell, or hold) based on market data.

Sources: [FinMind/strategies/base.py:159-194]()

### BackTest

The `BackTest` class ties everything together for strategy evaluation. It:

- Initializes the testing environment with financial data
- Creates and configures a Trader instance
- Applies a Strategy to historical data
- Simulates trading based on strategy signals
- Calculates performance metrics
- Provides visualization tools for analysis

Sources: [FinMind/strategies/base.py:196-791]()

## Strategy Implementation Workflow

The following diagram illustrates the typical workflow for implementing and testing a trading strategy:

```mermaid
flowchart TD
    A["Extend Strategy class"] --> B["Implement create_trade_sign() method"]
    B --> C["Initialize BackTest with strategy"]
    C --> D["Load historical data"]
    D --> E["Simulate trading"]
    E --> F["Analyze performance"]
    F --> G["Visualize results"]
    
    subgraph "Strategy Implementation"
        A
        B
    end
    
    subgraph "BackTesting"
        C
        D
        E
    end
    
    subgraph "Performance Analysis"
        F
        G
    end
```

Sources: [FinMind/strategies/base.py:159-194](), [FinMind/strategies/base.py:520-575]()

## Creating Custom Strategies

To create a custom trading strategy, you need to extend the `Strategy` base class and implement the `create_trade_sign()` method.

### Strategy Base Class

The Strategy base class is defined as follows:

```python
class Strategy:
    def __init__(
        self,
        trader: Trader,
        stock_id: str,
        start_date: str,
        end_date: str,
        data_loader: DataLoader,
    ):
        self.trader = trader
        self.stock_id = stock_id
        self.start_date = start_date
        self.end_date = end_date
        self.data_loader = data_loader
        self.load_strategy_data()

    def load_strategy_data(self):
        pass  # Override to load strategy-specific data

    def create_trade_sign(self, stock_price: pd.DataFrame, **kwargs) -> pd.DataFrame:
        # Must be implemented by subclasses
        # Returns stock_price DataFrame with 'signal' column added
        pass
```

Sources: [FinMind/strategies/base.py:159-194]()

### Implementation Requirements

When implementing a custom strategy, you must:

1. Override the `create_trade_sign()` method to generate trading signals
2. Add a `signal` column to the input DataFrame with values:
   - `1` for buy signals
   - `-1` for sell signals
   - `0` for hold/no action

Optionally, you can override:
- `load_strategy_data()` to pre-load any specialized data needed by your strategy

### Example Strategy Implementation

Here's a simplified example of a strategy implementation (the BIAS strategy):

```python
class Bias(Strategy):
    """
    Strategy based on price deviation from moving average
    Buy when BIAS < -7% (price significantly below average)
    Sell when BIAS > 8% (price significantly above average)
    """
    
    def create_trade_sign(self, stock_price: pd.DataFrame, **kwargs) -> pd.DataFrame:
        # Calculate 24-day moving average
        stock_price["ma24"] = SMAIndicator(stock_price["close"], 24).sma_indicator()
        
        # Calculate bias (percent deviation from moving average)
        stock_price["bias"] = (
            (stock_price["close"] - stock_price["ma24"]) / stock_price["ma24"]
        ) * 100
        
        # Initialize signal column
        stock_price["signal"] = 0
        
        # Generate buy signals (BIAS < -7%)
        stock_price.loc[stock_price["bias"] < -7, "signal"] = 1
        
        # Generate sell signals (BIAS > 8%)
        stock_price.loc[stock_price["bias"] > 8, "signal"] = -1
        
        return stock_price
```

Sources: [FinMind/strategies/max_min_period_bias.py:1-62]()

## Using the BackTest System

The BackTest system provides a flexible way to evaluate trading strategies against historical data.

### BackTest Initialization

```python
backtest = BackTest(
    stock_id="2330",           # Asset to test
    start_date="2018-01-01",   # Backtest start date
    end_date="2019-01-01",     # Backtest end date
    trader_fund=500000,        # Initial capital
    fee=0.001425,              # Trading fee
    strategy=MyStrategy,       # Strategy class (not instance)
    data_loader=data_loader    # DataLoader instance
)
```

Sources: [FinMind/strategies/base.py:196-236]()

### Two Approaches to Strategy Configuration

The BackTest system supports two different approaches for configuring trading strategies:

1. **Class-based approach**: Provide a Strategy subclass directly to BackTest
2. **Rule-based approach**: Define indicators and trading rules explicitly

#### Class-based Approach

```python
# Initialize with a strategy class
backtest = BackTest(
    stock_id="2330",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000,
    strategy=MacdCrossOver
)

# Or add the strategy later
backtest = BackTest(...)
backtest.add_strategy(MacdCrossOver)
```

Sources: [FinMind/strategies/base.py:240-241](), [tests/strategies/test_strategies.py:37-49]()

#### Rule-based Approach

```python
# Initialize without a strategy class
backtest = BackTest(
    stock_id="2330",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000
)

# Add technical indicators
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

# Add buy rules
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,
            threshold=-7
        )
    ]
)

# Add sell rules
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,
            threshold=8
        )
    ]
)
```

Sources: [FinMind/strategies/base.py:280-386](), [tests/strategies/test_strategies.py:326-342]()

### Running Simulations and Analyzing Results

After configuring the BackTest object, you can run the simulation and analyze the results:

```python
# Run the simulation
backtest.simulate()

# Access performance metrics
final_stats = backtest.final_stats
trade_detail = backtest.trade_detail
compare_market = backtest.compare_market_stats

# Visualize results
backtest.plot()
```

Sources: [FinMind/strategies/base.py:520-791](), [tests/strategies/test_strategies.py:342-376]()

## Performance Metrics

The BackTest system calculates a range of performance metrics to evaluate trading strategies:

| Metric | Description |
|--------|-------------|
| `MeanProfit` | Average profit over the backtest period |
| `MaxLoss` | Maximum drawdown (largest loss) |
| `FinalProfit` | Final profit at the end of the simulation |
| `MeanProfitPer` | Mean profit as a percentage of initial capital |
| `FinalProfitPer` | Final profit as a percentage of initial capital |
| `MaxLossPer` | Maximum loss as a percentage of initial capital |
| `AnnualReturnPer` | Annualized return percentage |
| `AnnualSharpRatio` | Risk-adjusted return (Sharpe ratio) |

Additionally, the system compares the strategy's performance against market benchmarks (e.g., TAIEX index).

Sources: [FinMind/strategies/base.py:613-649](), [FinMind/strategies/base.py:653-693]()

## Integration with Data Access Layer

The Strategy Framework integrates with FinMind's Data Access Layer to retrieve historical financial data:

```mermaid
flowchart TD
    User("User")
    
    subgraph "Data Access Layer"
        DataLoader["DataLoader"]
        FinMindApi["FinMindApi"]
        Dataset["Dataset Enum"]
    end
    
    subgraph "Strategy Framework"
        BackTest["BackTest"]
        Strategy["Strategy"]
        Trader["Trader"]
    end
    
    User --> BackTest
    BackTest --> Strategy
    BackTest --> Trader
    BackTest --> DataLoader
    Strategy --> DataLoader
    DataLoader --> FinMindApi
    FinMindApi --> Dataset
```

Sources: [FinMind/strategies/base.py:196-236](), [FinMind/strategies/base.py:466-486]()

## Utility Functions

The Strategy Framework includes various utility functions to support strategy implementation and backtesting:

| Function | Description |
|----------|-------------|
| `get_asset_underlying_type` | Identifies the type of asset (e.g., stock, ETF) |
| `get_underlying_trading_tax` | Retrieves the appropriate trading tax rate |
| `calculate_datenbr` | Calculates the number of days between two dates |
| `calculate_sharp_ratio` | Computes the Sharpe ratio for risk-adjusted returns |
| `period_return2annual_return` | Converts period returns to annualized returns |
| `days2years` | Converts days to years for calculations |

Sources: [FinMind/strategies/utils.py:1-50]()

## Example Strategies

The FinMind package includes several pre-built strategies that implement the Strategy base class:

| Strategy | Description |
|----------|-------------|
| `ContinueHolding` | Simple buy-and-hold strategy with periodic purchases |
| `Bias` | Trading based on price deviation from moving average |
| `MacdCrossOver` | Trading based on MACD indicator crossovers |
| `KdCrossOver` | Trading based on KD stochastic oscillator crossovers |
| `InstitutionalInvestorsFollower` | Following institutional investor behavior |
| `ShortSaleMarginPurchaseRatio` | Trading based on short sale and margin purchase ratios |

For more details on these strategies, see [Pre-built Strategies](#3.2).

Sources: [FinMind/strategies/continue_holding.py:1-23](), [FinMind/strategies/institutional_investors_follower.py:1-86](), [FinMind/strategies/macd_crossover.py:1-47](), [FinMind/strategies/max_min_period_bias.py:1-62](), [FinMind/strategies/short_sale_margin_purchase_ratio.py:1-112]()

## Strategy Implementation Pattern

A typical pattern for implementing a trading strategy involves:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Strategy as "Custom Strategy"
    participant BackTest as "BackTest"
    participant DataLoader as "DataLoader"
    participant Trader as "Trader"
    
    User->>Strategy: Subclass Strategy
    User->>Strategy: Implement create_trade_sign()
    User->>BackTest: Initialize with Strategy class
    BackTest->>DataLoader: Get historical data
    BackTest->>Strategy: Instantiate with data
    BackTest->>Strategy: Call create_trade_sign()
    Strategy-->>BackTest: Return data with signal column
    
    loop For each trading day
        BackTest->>Trader: Trade(signal, price)
        Trader-->>BackTest: Update portfolio status
    end
    
    BackTest->>User: Return performance metrics
```

Sources: [FinMind/strategies/base.py:520-575]()

---

# Page: Pre-built Strategies

# Pre-built Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/crawler/commodities.py](FinMind/crawler/commodities.py)
- [FinMind/crawler/government_bonds.py](FinMind/crawler/government_bonds.py)
- [FinMind/data/data_subscriber.py](FinMind/data/data_subscriber.py)
- [FinMind/strategies/bias.py](FinMind/strategies/bias.py)
- [FinMind/strategies/continue_holding.py](FinMind/strategies/continue_holding.py)
- [FinMind/strategies/institutional_investors_follower.py](FinMind/strategies/institutional_investors_follower.py)
- [FinMind/strategies/macd_crossover.py](FinMind/strategies/macd_crossover.py)
- [FinMind/strategies/max_min_period_bias.py](FinMind/strategies/max_min_period_bias.py)
- [FinMind/strategies/short_sale_margin_purchase_ratio.py](FinMind/strategies/short_sale_margin_purchase_ratio.py)
- [FinMind/strategies/utils.py](FinMind/strategies/utils.py)

</details>



This document provides detailed information about the pre-built trading strategies included in the FinMind package. These ready-to-use strategies implement common trading techniques based on technical indicators and institutional investor behavior. They serve as both practical tools for backtesting trading ideas and as examples for implementing custom strategies.

For information about the base Strategy framework and how to create custom strategies, see [Strategy Framework](#3.1).

## Strategy Overview

FinMind includes several pre-built strategies that inherit from the base `Strategy` class. Each strategy implements the `create_trade_sign` method, which analyzes price data and generates trading signals.

### Strategy Hierarchy

```mermaid
classDiagram
    class Strategy {
        <<Abstract>>
        +trader: Trader
        +stock_id: str
        +start_date: str
        +end_date: str
        +data_loader: DataLoader
        +create_trade_sign(stock_price) DataFrame
    }
    
    class KdCrossOver {
        +k_days: int
        +create_trade_sign(stock_price)
    }
    
    class MaCrossOver {
        +ma_fast_days: int
        +ma_slow_days: int
        +create_trade_sign(stock_price)
    }
    
    class MacdCrossOver {
        +create_trade_sign(stock_price)
    }
    
    class MaxMinPeriodBias {
        +ma_days: int
        +last_k_days: int
        +bias_lower: float
        +bias_upper: float
        +create_trade_sign(stock_price)
    }
    
    class ShortSaleMarginPurchaseRatio {
        +ShortSaleMarginPurchaseTodayRatioThreshold: float
        +create_trade_sign(stock_price)
    }
    
    class InstitutionalInvestorsFollower {
        +n_days: int
        +create_trade_sign(stock_price)
    }
    
    class ContinueHolding {
        +buy_freq_day: int
        +create_trade_sign(stock_price)
    }
    
    Strategy <|-- KdCrossOver
    Strategy <|-- MaCrossOver
    Strategy <|-- MacdCrossOver
    Strategy <|-- MaxMinPeriodBias
    Strategy <|-- ShortSaleMarginPurchaseRatio
    Strategy <|-- InstitutionalInvestorsFollower
    Strategy <|-- ContinueHolding
```

Sources: [FinMind/strategies/kd_crossover.py:7-26](), [FinMind/strategies/ma_crossover.py:7-35](), [FinMind/strategies/macd_crossover.py:7-46](), [FinMind/strategies/max_min_period_bias.py:7-62](), [FinMind/strategies/short_sale_margin_purchase_ratio.py:9-111](), [FinMind/strategies/institutional_investors_follower.py:10-85](), [FinMind/strategies/continue_holding.py:7-22]()

## Strategy Categories

The pre-built strategies can be grouped into three main categories:

### Strategy Types and Integration

```mermaid
flowchart TD
    subgraph "Strategy Categories"
        Technical["Technical Indicator Strategies"]
        Institutional["Institutional Behavior Strategies"]
        Simple["Simple Strategies"]
    end
    
    subgraph "Technical Indicator Strategies"
        KD["KdCrossOver"]
        MA["MaCrossOver"]
        MACD["MacdCrossOver"]
        BIAS["MaxMinPeriodBias"]
    end
    
    subgraph "Institutional Behavior Strategies"
        SSMPR["ShortSaleMarginPurchaseRatio"]
        IIF["InstitutionalInvestorsFollower"]
    end
    
    subgraph "Simple Strategies"
        CH["ContinueHolding"]
    end
    
    Technical --- KD & MA & MACD & BIAS
    Institutional --- SSMPR & IIF
    Simple --- CH
    
    subgraph "BackTest System"
        BackTest["BackTest"]
        Simulation["Simulation"]
        Analysis["Analysis"]
    end
    
    BackTest --> KD & MA & MACD & BIAS & SSMPR & IIF & CH
    BackTest --> Simulation
    Simulation --> Analysis
```

Sources: [FinMind/strategies/kd_crossover.py](), [FinMind/strategies/ma_crossover.py](), [FinMind/strategies/macd_crossover.py](), [FinMind/strategies/max_min_period_bias.py](), [FinMind/strategies/short_sale_margin_purchase_ratio.py](), [FinMind/strategies/institutional_investors_follower.py](), [FinMind/strategies/continue_holding.py]()

## Technical Indicator Strategies

These strategies use technical indicators derived from price and volume data to generate trading signals.

### KD Crossover

The KD Crossover strategy is based on the Stochastic Oscillator (KD) indicator. It generates buy and sell signals when the K line crosses the D line.

**Strategy Logic:**
- When K line crosses above D line (golden cross): Buy signal
- When K line crosses below D line (death cross): Sell signal

**Parameters:**
- `k_days`: Number of days for calculating the KD indicator (default: 9)

**Implementation:**
```python
def create_trade_sign(self, stock_price: pd.DataFrame, **kwargs) -> pd.DataFrame:
    stock_price = add_kd_golden_death_cross_over_indicators(
        stock_price=stock_price, k_days=self.k_days
    )
    stock_price["signal"] = stock_price["KDGoldenDeathCrossOver"]
    stock_price = stock_price.drop(["KDGoldenDeathCrossOver"], axis=1)
    return stock_price
```

Sources: [FinMind/strategies/kd_crossover.py:7-26](), [FinMind/indicators/kd_crossover.py]()

### MA Crossover

The MA Crossover strategy generates signals based on the crossing of two moving averages with different periods.

**Strategy Logic:**
- When short-term MA crosses above long-term MA (golden cross): Buy signal
- When short-term MA crosses below long-term MA (death cross): Sell signal

**Parameters:**
- `ma_fast_days`: Days for calculating short-term MA (default: 10)
- `ma_slow_days`: Days for calculating long-term MA (default: 30)

**Implementation:**
```python
def create_trade_sign(self, stock_price: pd.DataFrame, **kwargs) -> pd.DataFrame:
    stock_price = add_ma_golden_death_cross_orver_indicators(
        stock_price=stock_price,
        ma_short_term_days=self.ma_fast_days,
        ma_long_term_days=self.ma_slow_days,
    )
    stock_price["signal"] = stock_price["MAGoldenDeathCrossOver"]
    stock_price = stock_price.drop(["MAGoldenDeathCrossOver"], axis=1)
    return stock_price
```

Sources: [FinMind/strategies/ma_crossover.py:7-35](), [FinMind/indicators/ma_cross_orver.py]()

### MACD Crossover

The MACD Crossover strategy uses the Moving Average Convergence Divergence indicator to identify potential trend changes.

**Strategy Logic:**
- When MACD line crosses above signal line (DIF > MACD): Buy signal
- When MACD line crosses below signal line (DIF < MACD): Sell signal

**Implementation:**
The strategy calculates:
- DIF (MACD line): Difference between fast and slow EMA
- MACD (signal line): EMA of DIF
- OSC (histogram): Difference between DIF and MACD
- When OSC changes from negative to positive: Buy
- When OSC changes from positive to negative: Sell

Sources: [FinMind/strategies/macd_crossover.py:7-46]()

### Maximum Minimum Period Bias

This strategy combines the BIAS indicator with a maximum/minimum price range check to generate trading signals.

**Strategy Logic:**
- Negative BIAS (price below MA) AND price greater than recent maximum: Buy signal
- Positive BIAS (price above MA) AND price less than recent minimum: Sell signal

**Parameters:**
- `ma_days`: Days for moving average calculation (default: 24)
- `last_k_days`: Number of days for min/max comparison (default: 5)
- `bias_lower`: Lower threshold for BIAS (default: -7)
- `bias_upper`: Upper threshold for BIAS (default: 8)

Sources: [FinMind/strategies/max_min_period_bias.py:7-62]()

## Institutional Behavior Strategies

These strategies analyze the behavior of institutional investors to generate trading signals.

### Short Sale Margin Purchase Ratio

This strategy uses the ratio of short sales to margin purchases, combined with institutional investor activity, to generate trading signals.

**Strategy Logic:**
- When short-margin ratio ≥ 30% AND institutional investors are net buyers: Sell
- When short-margin ratio < 30% AND institutional investors are net sellers: Buy

**Parameters:**
- `ShortSaleMarginPurchaseTodayRatioThreshold`: Threshold for the short-margin ratio (default: 0.3)

**Required Data:**
- Taiwan Stock Margin Purchase Short Sale
- Taiwan Stock Institutional Investors Buy/Sell

Sources: [FinMind/strategies/short_sale_margin_purchase_ratio.py:9-111]()

### Institutional Investors Follower

This strategy tracks abnormal patterns in institutional investor activity and generates signals to follow these patterns.

**Strategy Logic:**
- When institutional investors show abnormal buying patterns: Buy
- When institutional investors show abnormal selling patterns: Sell

**Parameters:**
- `n_days`: Window for detecting abnormal patterns (default: 10)

**Implementation Details:**
The strategy uses a peak detection algorithm to identify abnormal institutional investor activities by comparing current buying/selling with the average over a period.

Sources: [FinMind/strategies/institutional_investors_follower.py:10-85](), [FinMind/indicators/institutional_investors_follower.py:9-76]()

## Simple Strategies

### Continue Holding (Dollar Cost Averaging)

This strategy implements a dollar-cost averaging approach, buying at regular intervals.

**Strategy Logic:**
- Buy at regular intervals (every N days)
- Never sell (continue holding)

**Parameters:**
- `buy_freq_day`: Interval between purchases in days (default: 30)

Sources: [FinMind/strategies/continue_holding.py:7-22]()

## Strategy Usage Summary

The following table summarizes all pre-built strategies, their parameters, and signal generation logic:

| Strategy | Type | Key Parameters | Buy Signal | Sell Signal |
|----------|------|----------------|------------|-------------|
| KdCrossOver | Technical | k_days=9 | K crosses above D | K crosses below D |
| MaCrossOver | Technical | ma_fast_days=10, ma_slow_days=30 | Short MA crosses above Long MA | Short MA crosses below Long MA |
| MacdCrossOver | Technical | n_slow=26, n_fast=12, n_sign=9 | DIF crosses above MACD | DIF crosses below MACD |
| MaxMinPeriodBias | Technical | ma_days=24, last_k_days=5, bias_lower=-7, bias_upper=8 | BIAS < lower AND price > recent max | BIAS > upper AND price < recent min |
| ShortSaleMarginPurchaseRatio | Institutional | Threshold=0.3 | Ratio < 30% AND institutions sell | Ratio ≥ 30% AND institutions buy |
| InstitutionalInvestorsFollower | Institutional | n_days=10 | Abnormal institutional buying | Abnormal institutional selling |
| ContinueHolding | Simple | buy_freq_day=30 | Every 30 days | Never |

Sources: [FinMind/indicators/__init__.py:20-29](), [FinMind/schema/indicators.py:10-58]()

## Using Pre-built Strategies with BackTest

To use these pre-built strategies in a backtest, you can either:

1. Initialize the strategy directly and pass it to BackTest:

```python
from FinMind.strategies import KdCrossOver
from FinMind.strategies.base import BackTest, Trader

# Create strategy instance
trader = Trader(stock_id="2330", trader_fund=1000000.0)
strategy = KdCrossOver(
    trader=trader,
    stock_id="2330",
    start_date="2018-01-01",
    end_date="2019-01-01",
    data_loader=DataLoader()
)

# Create and run backtest
backtest = BackTest(
    stock_id="2330",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=1000000.0
)
backtest.add_strategy(strategy)
backtest.simulate()
```

2. Use the indicator-based approach with built-in indicators:

```python
from FinMind.strategies.base import BackTest
from FinMind.schema.indicators import Indicators

# Create backtest
backtest = BackTest(
    stock_id="2330",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=1000000.0
)

# Add KD indicator and rules
backtest.add_indicators([{"name": Indicators.KDGoldenDeathCrossOver, "formula_value": 9}])
backtest.add_buy_rule([{
    "indicators": Indicators.KDGoldenDeathCrossOver,
    "more_or_less_than": "=",
    "threshold": 1
}])
backtest.add_sell_rule([{
    "indicators": Indicators.KDGoldenDeathCrossOver,
    "more_or_less_than": "=",
    "threshold": -1
}])

backtest.simulate()
```

Sources: [tests/strategies/test_base.py:16-296]()

---

# Page: Performance Metrics and Results

# Performance Metrics and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/crawler/commodities.py](FinMind/crawler/commodities.py)
- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [FinMind/strategies/continue_holding.py](FinMind/strategies/continue_holding.py)
- [FinMind/strategies/institutional_investors_follower.py](FinMind/strategies/institutional_investors_follower.py)
- [FinMind/strategies/macd_crossover.py](FinMind/strategies/macd_crossover.py)
- [FinMind/strategies/max_min_period_bias.py](FinMind/strategies/max_min_period_bias.py)
- [FinMind/strategies/short_sale_margin_purchase_ratio.py](FinMind/strategies/short_sale_margin_purchase_ratio.py)
- [FinMind/strategies/utils.py](FinMind/strategies/utils.py)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



This document describes the performance metrics and result outputs generated by the FinMind backtesting system after strategy simulation. These metrics enable quantitative evaluation of trading strategy performance through transaction logs, statistical measures, and market benchmarking.

For information about the simulation process itself, see [BackTest Engine](#3.1). For details on strategy definition and signal generation, see [Strategy Framework](#3.2).

## Overview of Result Outputs

The `BackTest` class generates four primary output types after calling `simulate()`:

| Output Property | Type | Purpose |
|----------------|------|---------|
| `trade_detail` | `pd.DataFrame` | Transaction-level log of portfolio evolution |
| `final_stats` | `pd.Series` | Aggregate performance statistics |
| `compare_market_detail` | `pd.DataFrame` | Daily cumulative returns vs. market benchmark |
| `compare_market_stats` | `pd.Series` | Annualized performance comparison |

Each output is accessible as a property on the `BackTest` instance and is validated through Pydantic schemas defined in `FinMind.schema`.

```mermaid
graph TB
    subgraph "BackTest Simulation"
        SIM["simulate() method<br/>[base.py:520-574]"]
        LOOP["Daily Iteration Loop<br/>i = 0 to len(stock_price)"]
        TRADER["Trader.trade()<br/>Execute Buy/Sell/Hold"]
    end
    
    subgraph "Data Collection"
        DETAIL_LIST["_trade_detail_dict_list<br/>Append trader state each day"]
        PRICE_DATA["stock_price DataFrame<br/>With signals & dividends"]
    end
    
    subgraph "Computation Methods"
        COMPUTE_STATS["__compute_final_stats()<br/>[base.py:613-648]"]
        COMPUTE_CMP["__compute_compare_market()<br/>[base.py:653-696]"]
    end
    
    subgraph "Output Properties"
        TD["trade_detail<br/>TradeDetail schema<br/>[base.py:706-713]"]
        FS["final_stats<br/>FinalStats schema<br/>[base.py:699-703]"]
        CMD["compare_market_detail<br/>CompareMarketDetail<br/>[base.py:716-723]"]
        CMS["compare_market_stats<br/>CompareMarketStats<br/>[base.py:726-730]"]
    end
    
    SIM --> LOOP
    LOOP --> TRADER
    TRADER --> DETAIL_LIST
    PRICE_DATA --> LOOP
    
    DETAIL_LIST --> TD
    TD --> COMPUTE_STATS
    TD --> COMPUTE_CMP
    
    COMPUTE_STATS --> FS
    COMPUTE_CMP --> CMD
    COMPUTE_CMP --> CMS
    
    style COMPUTE_STATS fill:#f9f9f9
    style COMPUTE_CMP fill:#f9f9f9
```

**Result Generation Flow**

Sources: [FinMind/strategies/base.py:520-730]()

## Trade Detail Output

The `trade_detail` property returns a DataFrame containing the complete transaction history and portfolio state evolution throughout the backtest period.

### Schema and Fields

Each row represents one trading day with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `stock_id` | str | Security identifier |
| `date` | str | Trading date (YYYY-MM-DD) |
| `signal` | float | Trading signal from previous day (-1, 0, 1) |
| `trade_price` | float | Opening price used for execution |
| `trader_fund` | float | Available cash after trade |
| `hold_volume` | float | Current position size |
| `hold_cost` | float | Average cost per share |
| `UnrealizedProfit` | float | Mark-to-market P&L on holdings |
| `RealizedProfit` | float | Cumulative realized gains/losses |
| `EverytimeProfit` | float | Total profit (realized + unrealized) |
| `EverytimeTotalProfit` | float | Total portfolio value (cash + holdings) |
| `CashEarningsDistribution` | float | Cash dividend received on this date |
| `StockEarningsDistribution` | float | Stock dividend received on this date |

### Construction Process

The trade detail is built during the simulation loop:

```mermaid
graph LR
    subgraph "Each Trading Day i"
        SIGNAL["Get signal from<br/>stock_price[i-1]"]
        DIV["Process Dividends<br/>CashEarningsDistribution<br/>StockEarningsDistribution"]
        TRADE["trader.trade(signal, price)<br/>Update portfolio state"]
        SNAPSHOT["Capture trader.__dict__<br/>Append to list"]
    end
    
    SIGNAL --> DIV
    DIV --> TRADE
    TRADE --> SNAPSHOT
    
    subgraph "After Loop"
        DF["Convert list to DataFrame"]
        ADD_DATE["Add date column<br/>from stock_price"]
        CALC_TOTAL["EverytimeTotalProfit =<br/>trader_fund + EverytimeProfit"]
        VALIDATE["Apply TradeDetail schema"]
    end
    
    SNAPSHOT --> DF
    DF --> ADD_DATE
    ADD_DATE --> CALC_TOTAL
    CALC_TOTAL --> VALIDATE
```

**Trade Detail Construction Pipeline**

Sources: [FinMind/strategies/base.py:544-573]()

The simulation uses the previous day's signal to make today's trade decision, reflecting realistic trading where signals are generated after market close and executed at next day's open:

```python
# From base.py:546-556
signal = self.stock_price.loc[last_date_index, "signal"] if i != 0 else 0
trade_price = self.stock_price.loc[i, "open"]

# Process dividends before trading
cash_div = self.stock_price.loc[i, "CashEarningsDistribution"]
stock_div = self.stock_price.loc[i, "StockEarningsDistribution"]
self.__compute_div_income(self.trader, cash_div, stock_div)

# Execute trade
self.trader.trade(signal, trade_price)
```

### Dividend Processing

Dividends are processed before executing trades each day. The `__compute_div_income` method handles both cash and stock dividends:

- **Cash dividends**: Added to `trader_fund` and `RealizedProfit`
- **Stock dividends**: Fractional shares converted to cash, whole shares added to `hold_volume`
- **Cost basis**: Adjusted to prevent double-counting dividend income

Sources: [FinMind/strategies/base.py:576-611]()

### Example Output

From test validation showing the second day of a backtest:

```python
{
    "stock_id": "0056",
    "date": "2018-01-03",
    "signal": 1,                      # Buy signal executed
    "trade_price": 25.15,             # Execution price (open)
    "trader_fund": 474814.16125,      # Cash remaining after buy
    "hold_volume": 1000,              # Holding 1 lot (1000 shares)
    "hold_cost": 25.18583875,         # Average cost including fees
    "UnrealizedProfit": -96.8275,     # Current unrealized loss
    "RealizedProfit": 0.0,            # No positions closed yet
    "EverytimeProfit": -96.8275,      # Total P&L
    "EverytimeTotalProfit": 474717.33375,  # Portfolio value
    "CashEarningsDistribution": 0.0,
    "StockEarningsDistribution": 0.0
}
```

Sources: [tests/strategies/test_strategies.py:56-71]()

## Final Statistics

The `final_stats` property provides aggregate performance metrics calculated by `__compute_final_stats()` after simulation completion.

### Statistical Metrics

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `MeanProfit` | `np.mean(EverytimeProfit)` | Average daily total profit |
| `MaxLoss` | `np.min(EverytimeProfit)` | Worst drawdown point |
| `FinalProfit` | `EverytimeProfit[-1]` | Terminal profit value |
| `MeanProfitPer` | `(MeanProfit / trader_fund) * 100` | Average profit percentage |
| `FinalProfitPer` | `(FinalProfit / trader_fund) * 100` | Total return percentage |
| `MaxLossPer` | `(MaxLoss / trader_fund) * 100` | Maximum drawdown percentage |
| `AnnualReturnPer` | `period_return2annual_return(...)` | Annualized return |
| `AnnualSharpRatio` | `calculate_sharp_ratio(...)` | Risk-adjusted return |

### Calculation Flow

```mermaid
graph TB
    TD["trade_detail DataFrame"]
    
    subgraph "Profit Metrics"
        MEAN["MeanProfit<br/>np.mean(EverytimeProfit)"]
        MAX["MaxLoss<br/>np.min(EverytimeProfit)"]
        FINAL["FinalProfit<br/>EverytimeProfit[-1]"]
    end
    
    subgraph "Percentage Metrics"
        MEAN_PCT["MeanProfitPer<br/>(MeanProfit/fund)*100"]
        MAX_PCT["MaxLossPer<br/>(MaxLoss/fund)*100"]
        FINAL_PCT["FinalProfitPer<br/>(FinalProfit/fund)*100"]
    end
    
    subgraph "Annualized Metrics"
        PERIOD["_trade_period_years<br/>days2years(date_range)"]
        ANNUAL["AnnualReturnPer<br/>period_return2annual_return()"]
    end
    
    subgraph "Risk Metrics"
        RETURNS["time_step_returns<br/>(profit[t] - profit[t-1])/base"]
        SHARP["AnnualSharpRatio<br/>calculate_sharp_ratio()"]
    end
    
    TD --> MEAN
    TD --> MAX
    TD --> FINAL
    
    MEAN --> MEAN_PCT
    MAX --> MAX_PCT
    FINAL --> FINAL_PCT
    
    FINAL_PCT --> ANNUAL
    PERIOD --> ANNUAL
    
    TD --> RETURNS
    RETURNS --> SHARP
    
    style ANNUAL fill:#f9f9f9
    style SHARP fill:#f9f9f9
```

**Final Statistics Computation Pipeline**

Sources: [FinMind/strategies/base.py:613-648]()

### Sharpe Ratio Calculation

The Sharpe ratio measures risk-adjusted returns using daily time-step returns:

```python
# Calculate daily returns
time_step_returns = (
    self._trade_detail["EverytimeProfit"]
    - self._trade_detail["EverytimeProfit"].shift(1)
) / (self._trade_detail["EverytimeProfit"].shift(1) + self.trader_fund)

strategy_return = np.mean(time_step_returns)
strategy_std = np.std(time_step_returns)

# Annualize using sqrt(252) for daily data
self._final_stats["AnnualSharpRatio"] = calculate_sharp_ratio(
    strategy_return, strategy_std
)
```

The `calculate_sharp_ratio` utility function applies the standard formula:

```python
# From utils.py:30-36
def calculate_sharp_ratio(strategy_return: float, std: float) -> float:
    risk_free_rate = 0  # Assumed zero
    return (
        0 if std == 0
        else round(((strategy_return - risk_free_rate) / std) * np.sqrt(252), 2)
    )
```

Sources: [FinMind/strategies/base.py:640-648](), [FinMind/strategies/utils.py:30-36]()

### Annualized Return Calculation

Period returns are converted to annualized equivalents using compound growth:

```python
# From base.py:632-638
self._final_stats["AnnualReturnPer"] = round(
    period_return2annual_return(
        self._final_stats["FinalProfitPer"] / 100,
        self._trade_period_years,
    ) * 100,
    2,
)
```

The `period_return2annual_return` function applies the geometric mean:

```python
# From utils.py:39-46
def period_return2annual_return(
    period_return: float, period_years: float
) -> float:
    annual_return = round(
        ((period_return + 1) ** (1 / period_years) - 1),
        4,
    )
    return annual_return
```

Trading period years are calculated from date ranges:

```python
# From utils.py:49-50
def days2years(days: int) -> float:
    return days / 365
```

Sources: [FinMind/strategies/base.py:632-638](), [FinMind/strategies/utils.py:39-50]()

### Example Output

```python
{
    "MeanProfit": 599.12,           # Average daily profit
    "MaxLoss": -2313.45,            # Worst drawdown
    "FinalProfit": 1395.00,         # Terminal profit
    "MeanProfitPer": 0.12,          # 0.12% average return
    "FinalProfitPer": 0.28,         # 0.28% total return
    "MaxLossPer": -0.46,            # -0.46% max drawdown
    "AnnualReturnPer": 0.28,        # 0.28% annualized
    "AnnualSharpRatio": 0.15        # Risk-adjusted return
}
```

Sources: [tests/strategies/test_strategies.py:342-348]()

## Market Comparison Output

The backtesting system provides benchmarking against the TAIEX index to evaluate relative performance.

### Compare Market Detail

The `compare_market_detail` DataFrame tracks cumulative log returns for both the strategy and benchmark:

| Field | Description |
|-------|-------------|
| `date` | Trading date |
| `EverytimeTotalProfit` | Strategy portfolio value |
| `CumDailyReturn` | Strategy cumulative log return |
| `CumTaiExDailyReturn` | TAIEX cumulative log return |

### Calculation Process

```mermaid
graph TB
    subgraph "Strategy Returns"
        STRAT_VAL["EverytimeTotalProfit<br/>from trade_detail"]
        STRAT_LOG["log(value[t]) - log(value[t-1])"]
        STRAT_CUM["CumDailyReturn = cumsum()"]
    end
    
    subgraph "TAIEX Benchmark"
        FETCH["DataLoader.get_data()<br/>dataset=TaiwanStockPrice<br/>data_id=TAIEX"]
        TAIEX_CLOSE["TAIEX close prices"]
        TAIEX_LOG["log(close[t]) - log(close[t-1])"]
        TAIEX_CUM["CumTaiExDailyReturn = cumsum()"]
    end
    
    subgraph "Merge and Compare"
        MERGE["pd.merge(strategy, taiex, on=date)"]
        OUTPUT["compare_market_detail"]
    end
    
    STRAT_VAL --> STRAT_LOG
    STRAT_LOG --> STRAT_CUM
    
    FETCH --> TAIEX_CLOSE
    TAIEX_CLOSE --> TAIEX_LOG
    TAIEX_LOG --> TAIEX_CUM
    
    STRAT_CUM --> MERGE
    TAIEX_CUM --> MERGE
    MERGE --> OUTPUT
    
    style FETCH fill:#f9f9f9
    style MERGE fill:#f9f9f9
```

**Market Comparison Construction**

Sources: [FinMind/strategies/base.py:653-696]()

The implementation uses log returns for mathematical convenience:

```python
# Strategy returns
self._compare_market_detail["CumDailyReturn"] = (
    np.log(self._compare_market_detail["EverytimeTotalProfit"])
    - np.log(self._compare_market_detail["EverytimeTotalProfit"].shift(1))
).fillna(0)
self._compare_market_detail["CumDailyReturn"] = round(
    self._compare_market_detail["CumDailyReturn"].cumsum(), 5
)

# TAIEX benchmark
tai_ex = self.data_loader.get_data(
    dataset="TaiwanStockPrice",
    data_id="TAIEX",
    start_date=self.start_date,
    end_date=self.end_date,
)[["date", "close"]]

tai_ex["CumTaiExDailyReturn"] = (
    np.log(tai_ex["close"]) - np.log(tai_ex["close"].shift(1))
).fillna(0)
```

Sources: [FinMind/strategies/base.py:657-677]()

### Compare Market Stats

The `compare_market_stats` Series provides annualized summary comparison:

| Field | Description |
|-------|-------------|
| `AnnualTaiexReturnPer` | TAIEX annualized return percentage |
| `AnnualReturnPer` | Strategy annualized return percentage (from final_stats) |

The TAIEX annual return is calculated from cumulative log returns:

```python
self._compare_market_stats["AnnualTaiexReturnPer"] = (
    period_return2annual_return(
        self._compare_market_detail["CumTaiExDailyReturn"].values[-1],
        self._trade_period_years,
    ) * 100
)
```

Sources: [FinMind/strategies/base.py:686-696]()

### Example Output

Compare market detail showing final day:

```python
{
    "date": "2018-12-28",
    "CumDailyReturn": -0.61003,      # Strategy: -61% cumulative log return
    "CumTaiExDailyReturn": -0.0963   # TAIEX: -9.63% cumulative log return
}
```

Compare market stats:

```python
{
    "AnnualTaiexReturnPer": -9.6,    # TAIEX down 9.6% annualized
    "AnnualReturnPer": -1.35         # Strategy down 1.35% annualized (outperformed)
}
```

Sources: [tests/strategies/test_strategies.py:73-79]()

## Utility Functions

The `FinMind.strategies.utils` module provides calculation helpers for performance metrics.

### Date Calculations

```python
def calculate_datenbr(day1: str, day2: str) -> int:
    """Calculate number of days between two dates"""
    # From utils.py:21-27
    assert day1 <= day2, "day2 必須大於等於 day1"
    dis_day = datetime.datetime.strptime(
        day2, "%Y-%m-%d"
    ) - datetime.datetime.strptime(day1, "%Y-%m-%d")
    return int(dis_day.days)

def days2years(days: int) -> float:
    """Convert days to years using 365-day year"""
    # From utils.py:49-50
    return days / 365
```

Sources: [FinMind/strategies/utils.py:21-50]()

### Return Calculations

```python
def period_return2annual_return(
    period_return: float, period_years: float
) -> float:
    """Convert period return to annualized return using compound growth"""
    # Formula: (1 + return)^(1/years) - 1
    annual_return = round(
        ((period_return + 1) ** (1 / period_years) - 1), 4
    )
    return annual_return
```

Test examples:
- 20% return over 2 years → 9.54% annualized
- 50% return over 5 years → 8.45% annualized

Sources: [FinMind/strategies/utils.py:39-46](), [tests/strategies/test_utils.py:92-101]()

### Risk Calculations

```python
def calculate_sharp_ratio(strategy_return: float, std: float) -> float:
    """Calculate annualized Sharpe ratio from daily returns"""
    risk_free_rate = 0
    return (
        0 if std == 0
        else round(((strategy_return - risk_free_rate) / std) * np.sqrt(252), 2)
    )
```

The function:
- Assumes risk-free rate of 0
- Annualizes using √252 (trading days per year)
- Returns 0 if standard deviation is 0 (no volatility)

Test examples:
- Mean return 0.05, std 0.01 → Sharpe ratio 79.37
- Mean return 0.1, std 0.21 → Sharpe ratio 7.56

Sources: [FinMind/strategies/utils.py:30-36](), [tests/strategies/test_utils.py:80-89]()

### Tax and Fee Utilities

```python
def get_asset_underlying_type(stock_id: str, data_loader: DataLoader) -> str:
    """Fetch industry category for a stock"""
    taiwan_stock_info = data_loader.taiwan_stock_info()
    underlying_type = taiwan_stock_info[
        taiwan_stock_info["stock_id"] == stock_id
    ]["industry_category"].values[0]
    return underlying_type

def get_underlying_trading_tax(underlying_type: str) -> float:
    """Determine trading tax rate based on asset type"""
    mapping = {"ETF": 0.001, "上櫃指數股票型基金(ETF)": 0.001}
    return mapping.get(underlying_type, 0.003)  # Default 0.3% for stocks
```

ETFs have lower trading tax (0.1%) compared to regular stocks (0.3%).

Sources: [FinMind/strategies/utils.py:8-18](), [tests/strategies/test_utils.py:53-62]()

## Schema Validation

All output DataFrames and Series are validated using Pydantic schemas from `FinMind.schema` before being returned to users.

### Schema Classes

```mermaid
graph LR
    subgraph "Output Schemas"
        TD_SCHEMA["TradeDetail<br/>BaseModel"]
        FS_SCHEMA["FinalStats<br/>BaseModel"]
        CMD_SCHEMA["CompareMarketDetail<br/>BaseModel"]
        CMS_SCHEMA["CompareMarketStats<br/>BaseModel"]
    end
    
    subgraph "Property Accessors"
        TD_PROP["trade_detail property<br/>[base.py:706-713]"]
        FS_PROP["final_stats property<br/>[base.py:699-703]"]
        CMD_PROP["compare_market_detail<br/>[base.py:716-723]"]
        CMS_PROP["compare_market_stats<br/>[base.py:726-730]"]
    end
    
    TD_PROP --> TD_SCHEMA
    FS_PROP --> FS_SCHEMA
    CMD_PROP --> CMD_SCHEMA
    CMS_PROP --> CMS_SCHEMA
    
    TD_SCHEMA -.->|"validates fields<br/>data types"| TD_PROP
    FS_SCHEMA -.->|"validates fields<br/>data types"| FS_PROP
    CMD_SCHEMA -.->|"validates fields<br/>data types"| CMD_PROP
    CMS_SCHEMA -.->|"validates fields<br/>data types"| CMS_PROP
```

**Schema Validation Flow**

Sources: [FinMind/strategies/base.py:699-730]()

### Property Implementation

Each output property applies schema validation:

```python
@property
def final_stats(self) -> pd.Series:
    self._final_stats = pd.Series(
        FinalStats(**self._final_stats.to_dict()).dict()
    )
    return self._final_stats

@property
def trade_detail(self) -> pd.DataFrame:
    self._trade_detail = pd.DataFrame(
        [
            TradeDetail(**row_dict).dict()
            for row_dict in self._trade_detail.to_dict("records")
        ]
    )
    return self._trade_detail
```

This pattern:
1. Converts pandas data structures to dictionaries
2. Validates each record through Pydantic model
3. Converts back to pandas structure
4. Ensures type safety and field completeness

Sources: [FinMind/strategies/base.py:699-723]()

## Visualization Support

The `BackTest` class includes a `plot()` method for visual analysis of results using matplotlib:

```python
def plot(
    self,
    title: str = "Backtest Result",
    x_label: str = "Time",
    y_label: str = "Profit",
    grid: bool = True,
):
```

The method generates a multi-panel chart showing:
- **Upper panel**: Profit evolution (UnrealizedProfit, RealizedProfit, EverytimeProfit) with hold_volume overlay
- **Lower panel**: Price comparison (trade_price vs. hold_cost)

This provides quick visual insight into strategy performance and portfolio evolution over time.

Sources: [FinMind/strategies/base.py:732-791]()

## Performance Validation

Tests in `test_strategies.py` validate metric calculations across multiple strategy types:

### Verification Pattern

Each test validates internal consistency using the fundamental accounting identity:

```python
# From test assertions
last_status = obj.trade_detail[-1:].to_dict("r")[0]
assert (
    round(
        last_status["trader_fund"]
        + last_status["hold_volume"] * last_status["trade_price"] * (1 - 0.001 - 0.001425)
        - last_status["RealizedProfit"]
        - last_status["UnrealizedProfit"]
    )
    == trader_fund
)
```

This ensures:
- Initial capital = Final cash + Final holdings value - Total profit
- No capital is created or destroyed incorrectly
- Dividend processing doesn't double-count income

The validation appears in tests for:
- ContinueHolding strategy
- Bias strategy  
- NaiveKd strategy
- InstitutionalInvestorsFollower strategy
- ShortSaleMarginPurchaseRatio strategy

Sources: [tests/strategies/test_strategies.py:81-93](), [tests/strategies/test_strategies.py:428-441](), [tests/strategies/test_strategies.py:465-478](), [tests/strategies/test_strategies.py:767-780](), [tests/strategies/test_strategies.py:955-968]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/plotting/__init__.py](FinMind/plotting/__init__.py)
- [FinMind/plotting/bar.py](FinMind/plotting/bar.py)
- [FinMind/plotting/kline.py](FinMind/plotting/kline.py)
- [FinMind/plotting/line.py](FinMind/plotting/line.py)
- [FinMind/plotting/pie.py](FinMind/plotting/pie.py)
- [FinMind/schema/plot.py](FinMind/schema/plot.py)
- [tests/plotting/test_bar.py](tests/plotting/test_bar.py)
- [tests/plotting/test_kline.py](tests/plotting/test_kline.py)
- [tests/plotting/test_line.py](tests/plotting/test_line.py)
- [tests/plotting/test_pie.py](tests/plotting/test_pie.py)
- [tests/schema/__init__.py](tests/schema/__init__.py)
- [tests/schema/test_line.py](tests/schema/test_line.py)
- [tests/schema/test_pie.py](tests/schema/test_pie.py)
- [tests/schema/test_plot.py](tests/schema/test_plot.py)

</details>



## Purpose and Scope

The FinMind visualization module provides a set of tools for creating interactive financial charts from data retrieved through the FinMind data access layer or generated by trading strategies. This document covers the primary visualization components, their usage, and integration with other parts of the FinMind system.

The visualization module is designed to work seamlessly with pandas DataFrames and offers four primary chart types: candlestick (kline) charts for price data, and standard line, bar, and pie charts for various financial metrics. All charts are rendered as interactive HTML files that can be displayed in notebooks or saved for later use.

For information on trading strategies and backtesting that can utilize these visualization tools, see [Trading Strategies and Backtesting](#3).

## Visualization System Architecture

The visualization system is designed as a modular component that consumes data from other parts of the FinMind ecosystem and produces interactive charts.

```mermaid
graph TD
    subgraph "Data Sources"
        DataLoader["DataLoader"]
        BacktestResults["BackTest Results"]
        CustomData["Custom DataFrames"]
    end

    subgraph "Schema Layer"
        PlotSchema["Schema Validation<br>(Labels/Series)"]
    end

    subgraph "FinMind.plotting Module"
        KlineChart["kline(stock_data)"]
        BarChart["bar(labels, series)"]
        LineChart["line(labels, series)"]
        PieChart["pie(labels, series)"]
    end

    subgraph "Rendering & Display"
        HTMLOutput["HTML Files"]
        IPythonDisplay["IPython Display"]
    end

    DataLoader --> KlineChart
    BacktestResults --> KlineChart
    
    CustomData --> PlotSchema
    PlotSchema --> BarChart
    PlotSchema --> LineChart
    PlotSchema --> PieChart
    
    KlineChart --> HTMLOutput
    BarChart --> HTMLOutput
    LineChart --> HTMLOutput
    PieChart --> HTMLOutput
    
    HTMLOutput --> IPythonDisplay
```

Sources: [FinMind/plotting/__init__.py:1-5](), [FinMind/plotting/kline.py:377-402](), [FinMind/schema/plot.py:1-57]()

## Data Schema for Visualization

The visualization tools use standardized schema classes to validate input data:

```mermaid
classDiagram
    class Labels {
        +List[Union[str, int]] labels
        +validator()
    }
    
    class Series {
        +List[Union[int, float]] series
        +validator()
    }
    
    class convert_labels_series_schema {
        +function(labels, series)
        +Returns(Labels, Series)
    }
    
    Labels <-- convert_labels_series_schema
    Series <-- convert_labels_series_schema
```

The `Labels` class contains the x-axis or category labels, while the `Series` class holds the data points to be plotted. The `convert_labels_series_schema` function normalizes input data into these standard formats, accepting raw lists, pandas Series, or pre-validated schema objects.

Sources: [FinMind/schema/plot.py:1-57](), [tests/schema/test_plot.py:1-43]()

## Chart Types

### Kline (Candlestick) Charts

Kline charts are specialized visualizations for financial time series data, particularly for displaying stock price movements. They show opening, closing, high, and low prices along with trading volumes and can include additional indicators.

```mermaid
flowchart TD
    subgraph "Input"
        StockData["StockData DataFrame<br>(date, open, close, min, max, Trading_Volume)"]
    end

    subgraph "Data Processing"
        ProcessStockData["process_stock_data()"]
        FilterStockData["filter_stock_data()"]
        ColumnMapping["column_mapping()"]
        AddCategoryData["add_category_data()"]
        AddKlineVolume["add_kline_volume()"]
    end

    subgraph "Chart Generation"
        GenKlinePlot["gen_kline_plot()"]
        GenLinePlot["gen_line_plot()"]
        GenBarPlotList["gen_bar_plot_list()"]
        MergeCharts["overlap_kline_line"]
        GridChart["gen_grid_chart()"]
    end

    subgraph "Output"
        HTMLFile["HTML File"]
        DisplayChart["Display in Notebook"]
    end

    StockData --> ProcessStockData
    ProcessStockData --> FilterStockData
    FilterStockData --> ColumnMapping
    ColumnMapping --> AddCategoryData
    AddCategoryData --> AddKlineVolume
    
    ProcessStockData --> GenKlinePlot
    ProcessStockData --> GenLinePlot
    ProcessStockData --> GenBarPlotList
    
    GenKlinePlot --> MergeCharts
    GenLinePlot --> MergeCharts
    
    MergeCharts --> GridChart
    GenBarPlotList --> GridChart
    
    GridChart --> HTMLFile
    HTMLFile --> DisplayChart
```

#### Key Features

1. **Price Visualization**: Displays OHLC (Open, High, Low, Close) data as candlesticks
2. **Volume Indicators**: Shows trading volume as bars below the main chart
3. **Moving Averages**: Calculates and displays multiple moving averages (5, 10, 20, 60 days)
4. **Institutional Investor Data**: Can display foreign investor and investment trust activity
5. **Margin Trading Data**: Can show margin purchase and short sale information

#### Usage Example

```python
from FinMind.data import DataLoader
from FinMind import plotting

# Load data
data_loader = DataLoader()
data_loader.login(user_id, password)
stock_data = data_loader.taiwan_stock_daily_adj(
    stock_id="2330", 
    start_date="2020-01-01", 
    end_date="2020-12-31"
)

# Add institutional investor data (optional)
stock_data = data_loader.feature.add_kline_institutional_investors(stock_data)

# Create kline chart
plotting.kline(
    stock_data=stock_data,
    width="1000px",
    height="800px", 
    filename="my_kline_chart.html"
)
```

The `kline` function processes stock price data and builds a complex multi-panel chart using pyecharts.

Sources: [FinMind/plotting/kline.py:11-402](), [tests/plotting/test_kline.py:1-360]()

### Standard Chart Types

In addition to specialized kline charts, FinMind provides standard chart types for displaying financial metrics:

#### Line Charts

Line charts are used for visualizing trends over time. They're ideal for metrics like stock prices, revenue, or any time-series data.

```python
from FinMind import plotting
from FinMind.schema.plot import Labels, Series

# Create line chart
plotting.line(
    labels=["2021-01", "2021-02", "2021-03", "2021-04"],
    series=[100, 120, 115, 130],
    y_series_name="Revenue",
    y_axis_name="億",
    title="Monthly Revenue",
    filename="revenue_chart.html"
)
```

Sources: [FinMind/plotting/line.py:1-65](), [tests/schema/test_line.py:1-43]()

#### Bar Charts

Bar charts are useful for comparing discrete values across categories or time periods.

```python
from FinMind import plotting

# Create bar chart
plotting.bar(
    labels=["2021-Q1", "2021-Q2", "2021-Q3", "2021-Q4"],
    series=[250, 310, 290, 340],
    y_series_name="Quarterly Profit",
    title="Quarterly Profit Comparison",
    filename="profit_chart.html"
)
```

Sources: [FinMind/plotting/bar.py:1-66]()

#### Pie Charts

Pie charts display the proportion of different categories within a whole, such as asset allocation or market share.

```python
from FinMind import plotting

# Create pie chart
plotting.pie(
    labels=["Stocks", "Bonds", "Cash", "Real Estate"],
    series=[45, 30, 15, 10],
    title="Asset Allocation",
    series_name="Percentage",
    filename="asset_allocation.html"
)
```

Sources: [FinMind/plotting/pie.py:1-54](), [tests/schema/test_pie.py:1-39]()

## Implementation Details

### Common Structure

All chart types in FinMind follow a similar pattern:

1. **Input Validation**: Convert input data to standardized schema classes
2. **Chart Configuration**: Set up chart parameters using pyecharts options
3. **Rendering**: Generate HTML file with the interactive chart
4. **Display**: Show the chart in an IPython notebook environment

### Underlying Technology

The visualization module leverages several technologies:

| Component | Purpose |
|-----------|---------|
| pyecharts | Core charting library providing interactive visualization capabilities |
| pandas | Data manipulation and preparation |
| IPython.display | Display rendered charts in notebook environments |
| ta (Technical Analysis) | Calculate indicators like moving averages for kline charts |

### Integration with FinMind Components

The visualization tools are designed to work seamlessly with other FinMind components:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "DataLoader"
    participant Strategy as "Trading Strategy"
    participant BackTest as "BackTest"
    participant Visualization as "Visualization Tools"
    
    User->>DataLoader: Request historical data
    DataLoader->>User: Return DataFrame
    
    alt Direct Visualization
        User->>Visualization: Plot data (kline, line, bar, pie)
        Visualization->>User: Display chart
    else Strategy Visualization
        User->>Strategy: Create strategy with data
        User->>BackTest: Backtest strategy
        BackTest->>User: Return backtest results
        User->>Visualization: Visualize results
        Visualization->>User: Display performance charts
    end
```

Sources: [FinMind/plotting/__init__.py:1-5](), [tests/plotting/test_kline.py:14-32]()

## Example Workflow

A typical workflow using FinMind's visualization tools might include:

1. **Data Retrieval**: Use `DataLoader` to fetch historical financial data
2. **Data Processing**: Apply transformations or calculate metrics
3. **Visualization**: Create appropriate charts based on the analysis needs
4. **Interpretation**: Analyze the visualized data for insights
5. **Strategy Development**: Use insights to develop trading strategies
6. **Performance Visualization**: Visualize strategy performance metrics

The visualization tools provide a critical bridge between raw financial data and actionable insights, enabling users to identify patterns, trends, and anomalies that might not be apparent from tabular data alone.

---

# Page: Kline Charts

# Kline Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/plotting/__init__.py](FinMind/plotting/__init__.py)
- [FinMind/plotting/bar.py](FinMind/plotting/bar.py)
- [FinMind/plotting/kline.py](FinMind/plotting/kline.py)
- [FinMind/plotting/line.py](FinMind/plotting/line.py)
- [FinMind/plotting/pie.py](FinMind/plotting/pie.py)
- [FinMind/schema/plot.py](FinMind/schema/plot.py)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)
- [tests/plotting/test_bar.py](tests/plotting/test_bar.py)
- [tests/plotting/test_kline.py](tests/plotting/test_kline.py)
- [tests/plotting/test_line.py](tests/plotting/test_line.py)
- [tests/plotting/test_pie.py](tests/plotting/test_pie.py)
- [tests/schema/__init__.py](tests/schema/__init__.py)
- [tests/schema/test_line.py](tests/schema/test_line.py)
- [tests/schema/test_pie.py](tests/schema/test_pie.py)
- [tests/schema/test_plot.py](tests/schema/test_plot.py)

</details>



## Purpose and Scope

This document provides a detailed guide on using FinMind's Kline Charts functionality. Kline Charts (also known as candlestick charts) are a powerful visualization tool for analyzing financial time series data, particularly stock price movements. This guide covers how to create, customize, and enhance Kline charts using the FinMind library. For information about other visualization types available in FinMind, see [Other Visualization Types](#4.2).

## Overview

Kline charts in FinMind offer a comprehensive view of stock price movements with additional features such as:

- Traditional candlestick representation of price data (open, high, low, close)
- Volume indicators
- Moving averages
- Institutional investor activities
- Margin purchase and short sale data

The visualization system uses the pyecharts library to create interactive HTML-based charts.

Sources: [FinMind/plotting/kline.py:377-402]()

## Kline Chart Architecture

```mermaid
flowchart TD
    subgraph "Input"
        StockData["Stock DataFrame"]
    end

    subgraph "Data Processing"
        ProcessData["process_stock_data()"]
        FilterData["filter_stock_data()"]
        ColumnMapping["column_mapping()"]
        AddCategory["add_category_data()"]
        AddVolume["add_kline_volume()"]
        CreateDiffData["create_diff_data()"]
        
        ProcessData --> FilterData
        ProcessData --> ColumnMapping
        ProcessData --> AddCategory
        ProcessData --> AddVolume
        ProcessData --> CreateDiffData
    end

    subgraph "Chart Generation"
        KlinePlot["gen_kline_plot()"]
        LinePlot["gen_line_plot()"]
        BarPlotList["gen_bar_plot_list()"]
        GridChart["gen_grid_chart()"]
        
        KlinePlot --> Overlap
        LinePlot --> Overlap
        Overlap["overlap_kline_line"]
        Overlap --> GridChart
        BarPlotList --> GridChart
    end

    subgraph "Output"
        HTML["HTML File"]
        Display["IPython Display"]
    end
    
    StockData --> ProcessData
    ProcessData --> KlinePlot
    ProcessData --> LinePlot
    ProcessData --> BarPlotList
    GridChart --> HTML
    HTML --> Display
```

Sources: [FinMind/plotting/kline.py:86-102](), [FinMind/plotting/kline.py:377-402]()

## Data Requirements

To create a Kline chart, you need to provide a DataFrame with the following essential columns:

| Column | Description |
|--------|-------------|
| date | Trading date |
| open | Opening price |
| close | Closing price |
| min | Minimum price (low) |
| max | Maximum price (high) |
| Trading_Volume | Trading volume |

Optional columns for enhanced visualization:

| Column | Description |
|--------|-------------|
| Foreign_Investor_diff | Foreign investor net buy/sell volume |
| Investment_Trust_diff | Investment trust net buy/sell volume |
| Margin_Purchase_diff | Margin purchase net volume |
| Short_Sale_diff | Short sale net volume |

Sources: [FinMind/plotting/kline.py:11-29](), [tests/plotting/test_kline.py:34-205]()

## Data Flow and Transformation

```mermaid
flowchart LR
    subgraph "Source Data Format"
        A["DataFrame with:
        - date
        - open
        - close
        - min
        - max
        - Trading_Volume
        - etc."]
    end

    subgraph "Internal Data Structure"
        B["chart_data Dictionary:
        - categoryData: dates
        - values: OHLC + volume
        - volumes: volume with color
        - indicators: institutional investors"]
    end

    subgraph "Chart Components"
        C1["Kline Chart (OHLC)"]
        C2["Moving Averages (5, 10, 20, 60)"]
        C3["Volume Bars"]
        C4["Institutional Investor Bars"]
    end

    A --> |"process_stock_data()"| B
    B --> |"gen_kline_plot()"| C1
    B --> |"gen_line_plot()"| C2
    B --> |"gen_bar_plot_list()"| C3
    B --> |"gen_bar_plot_list()"| C4
```

Sources: [FinMind/plotting/kline.py:86-102](), [FinMind/plotting/kline.py:270-349]()

## Basic Usage

To create a basic Kline chart:

1. Load stock data using the DataLoader
2. Pass the data to the `kline()` function

Example:

```python
from FinMind import plotting
from FinMind.data import DataLoader

# Initialize data loader
data_loader = DataLoader()
data_loader.login(user_id, password)

# Get stock data
stock_data = data_loader.taiwan_stock_daily_adj(
    stock_id="2330",
    start_date="2021-01-01",
    end_date="2021-03-01"
)

# Create Kline chart
plotting.kline(stock_data)
```

Sources: [tests/plotting/test_kline.py:14-23]()

## Enhanced Kline Charts

You can enhance Kline charts with additional data on institutional investors and margin purchase/short sale information:

```python
# Add institutional investor data
stock_data = data_loader.feature.add_kline_institutional_investors(stock_data)

# Add margin purchase and short sale data
stock_data = data_loader.feature.add_kline_margin_purchase_short_sale(stock_data)

# Create enhanced Kline chart
plotting.kline(stock_data)
```

Sources: [tests/plotting/test_kline.py:24-31]()

## Internal Data Processing

When you pass stock data to the `kline()` function, the data goes through several transformation steps:

1. **Processing**: The `process_stock_data()` function converts the input DataFrame into a format suitable for chart rendering
2. **Column Mapping**: Columns are standardized (e.g., 'min' → 'low', 'max' → 'high')
3. **Data Preparation**: Several data structures are created:
   - `categoryData`: List of dates
   - `values`: OHLC values for each date
   - `volumes`: Trading volumes with color coding (red for up days, green for down days)
   - Various indicator data with color coding

Sources: [FinMind/plotting/kline.py:86-102](), [FinMind/plotting/kline.py:32-48]()

## Chart Components

A complete Kline chart consists of multiple components:

1. **Main Candlestick Chart**
   - Shows OHLC data with red/green color coding
   - Includes moving averages (5, 10, 20, 60 days)

2. **Volume Bar Chart**
   - Shows trading volume with color coding

3. **Additional Indicator Charts** (if data is provided)
   - Foreign investor trading activity
   - Investment trust trading activity
   - Margin purchase activity
   - Short sale activity

Sources: [FinMind/plotting/kline.py:105-129](), [FinMind/plotting/kline.py:270-349](), [FinMind/plotting/kline.py:352-374]()

## Customization Options

The `kline()` function accepts several parameters for customization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| stock_data | DataFrame | Required | Stock data with required columns |
| width | str | '1000px' | Chart width |
| height | str | '800px' | Chart height |
| filename | str | 'kline.html' | Output HTML filename |

Sources: [FinMind/plotting/kline.py:377-392]()

## Implementation Details

### Chart Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Kline as "kline()"
    participant Process as "process_stock_data()"
    participant KlinePlot as "gen_kline_plot()"
    participant LinePlot as "gen_line_plot()"
    participant BarPlot as "gen_bar_plot_list()"
    participant Grid as "gen_grid_chart()"
    participant Display as "IPython.display"

    User->>Kline: stock_data
    Kline->>Process: stock_data.copy()
    Process->>Kline: chart_data
    Kline->>KlinePlot: stock_data, chart_data
    KlinePlot->>Kline: kline_plot
    Kline->>LinePlot: stock_data, chart_data
    LinePlot->>Kline: line_plot
    Kline->>BarPlot: chart_data
    BarPlot->>Kline: bar_plot_list
    Kline->>Kline: overlap_kline_line = kline_plot.overlap(line_plot)
    Kline->>Grid: overlap_kline_line, width, height, bar_plot_list, filename
    Grid->>Grid: render(filename)
    Grid->>Kline: grid_chart
    Kline->>Display: HTML(filename=filename)
    Kline->>User: grid_chart
```

Sources: [FinMind/plotting/kline.py:377-402]()

### Volume Bar Coloring

Volume bars are colored based on price changes:
- Red (1): If closing price is higher than opening price
- Green (-1): If closing price is lower than opening price

This helps to visually correlate price movements with trading volume.

Sources: [FinMind/plotting/kline.py:72-83]()

## Example Output Structure

The final Kline chart consists of multiple subcharts arranged in a grid:

```mermaid
graph TD
    subgraph "Kline Chart Layout"
        A["Main Candlestick Chart with Moving Averages (50% height)"]
        B["Volume Chart (10% height)"]
        C["Foreign Investor Chart (10% height)"]
        D["Investment Trust Chart (10% height)"]
        E["Margin Purchase Chart (10% height)"]
        F["Short Sale Chart (10% height)"]
        G["Data Zoom Slider"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [FinMind/plotting/kline.py:193-208](), [FinMind/plotting/kline.py:215-254]()

## Technical Details

The implementation relies on several key libraries:
- **pyecharts**: For creating interactive charts
- **ta**: For calculating technical indicators like moving averages
- **IPython.display**: For displaying HTML output in Jupyter notebooks

The chart is rendered as an HTML file with JavaScript for interactivity, allowing users to:
- Zoom in/out
- View tooltips with detailed information
- Scroll through data

Sources: [FinMind/plotting/kline.py:1-9]()

## Conclusion

Kline charts in FinMind offer a comprehensive visualization solution for financial time series data. By following the guidelines in this document, you can create customized, interactive candlestick charts with various technical indicators and additional data points to enhance your financial analysis.

---

# Page: Line, Bar, and Pie Charts

# Line, Bar, and Pie Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/plotting/__init__.py](FinMind/plotting/__init__.py)
- [FinMind/plotting/bar.py](FinMind/plotting/bar.py)
- [FinMind/plotting/kline.py](FinMind/plotting/kline.py)
- [FinMind/plotting/line.py](FinMind/plotting/line.py)
- [FinMind/plotting/pie.py](FinMind/plotting/pie.py)
- [FinMind/schema/plot.py](FinMind/schema/plot.py)
- [tests/plotting/test_bar.py](tests/plotting/test_bar.py)
- [tests/plotting/test_kline.py](tests/plotting/test_kline.py)
- [tests/plotting/test_line.py](tests/plotting/test_line.py)
- [tests/plotting/test_pie.py](tests/plotting/test_pie.py)
- [tests/schema/__init__.py](tests/schema/__init__.py)
- [tests/schema/test_line.py](tests/schema/test_line.py)
- [tests/schema/test_pie.py](tests/schema/test_pie.py)
- [tests/schema/test_plot.py](tests/schema/test_plot.py)

</details>



## Purpose and Scope

This document describes FinMind's basic chart generation functions for creating interactive line, bar, and pie charts from tabular data. These functions provide a simplified interface to the pyecharts visualization library, accepting labeled data series and producing HTML-rendered charts with zoom controls, tooltips, and customizable styling.

For candlestick charts with OHLCV data and technical indicators, see [Kline Charts](#4.1). For the underlying data access methods that typically feed these charts, see [DataLoader and FinMindApi](#2.1).

**Sources:** [FinMind/plotting/__init__.py:1-5]()

---

## System Architecture

The line, bar, and pie chart system consists of three layers: input validation using pydantic schemas, chart configuration using pyecharts options, and HTML rendering with IPython display integration.

```mermaid
graph TB
    subgraph "Input Layer"
        USER_LABELS["User Input<br/>labels: List[str|int]<br/>or pd.Series"]
        USER_SERIES["User Input<br/>series: List[int|float]<br/>or pd.Series"]
    end
    
    subgraph "Validation Layer - FinMind/schema/plot.py"
        CONVERT["convert_labels_series_schema()"]
        LABELS_SCHEMA["Labels(BaseModel)<br/>pydantic validator"]
        SERIES_SCHEMA["Series(BaseModel)<br/>pydantic validator"]
    end
    
    subgraph "Chart Generation Layer"
        LINE_FUNC["line()<br/>FinMind/plotting/line.py"]
        BAR_FUNC["bar()<br/>FinMind/plotting/bar.py"]
        PIE_FUNC["pie()<br/>FinMind/plotting/pie.py"]
    end
    
    subgraph "Pyecharts Configuration"
        LINE_CHART["pyecharts.charts.Line<br/>opts.InitOpts<br/>opts.DataZoomOpts"]
        BAR_CHART["pyecharts.charts.Bar<br/>opts.ItemStyleOpts<br/>opts.TooltipOpts"]
        PIE_CHART["pyecharts.charts.Pie<br/>data_pair format<br/>opts.LegendOpts"]
    end
    
    subgraph "Output Layer"
        RENDER["chart.render(filename)<br/>Saves HTML file"]
        DISPLAY["display(HTML(filename))<br/>IPython.display"]
    end
    
    USER_LABELS --> CONVERT
    USER_SERIES --> CONVERT
    
    CONVERT --> LABELS_SCHEMA
    CONVERT --> SERIES_SCHEMA
    
    LABELS_SCHEMA --> LINE_FUNC
    SERIES_SCHEMA --> LINE_FUNC
    LABELS_SCHEMA --> BAR_FUNC
    SERIES_SCHEMA --> BAR_FUNC
    LABELS_SCHEMA --> PIE_FUNC
    SERIES_SCHEMA --> PIE_FUNC
    
    LINE_FUNC --> LINE_CHART
    BAR_FUNC --> BAR_CHART
    PIE_FUNC --> PIE_CHART
    
    LINE_CHART --> RENDER
    BAR_CHART --> RENDER
    PIE_CHART --> RENDER
    
    RENDER --> DISPLAY
```

**Data Flow:**
1. Users provide labels (x-axis categories) and series (y-axis values) as lists or pandas Series
2. `convert_labels_series_schema()` validates and converts inputs to `Labels` and `Series` pydantic models
3. Chart-specific functions (`line()`, `bar()`, `pie()`) configure pyecharts objects with provided parameters
4. Charts render to HTML files and display in Jupyter notebooks via IPython

**Sources:** [FinMind/schema/plot.py:39-56](), [FinMind/plotting/line.py:10-64](), [FinMind/plotting/bar.py:10-65](), [FinMind/plotting/pie.py:10-53]()

---

## Schema Validation

### Labels and Series Classes

The `Labels` and `Series` pydantic models enforce type constraints on input data before chart generation.

| Schema Class | File Location | Allowed Types | Validation Rule |
|--------------|---------------|---------------|-----------------|
| `Labels` | [FinMind/schema/plot.py:7-21]() | `List[str \| int]` | Each item must be string or integer |
| `Series` | [FinMind/schema/plot.py:23-36]() | `List[int \| float]` | Each item must be integer or float |

```mermaid
graph LR
    subgraph "Labels Validation"
        L_INPUT["Input:<br/>labels parameter"]
        L_VALIDATOR["@validator<br/>each_item=True"]
        L_CHECK{"isinstance(value, str)<br/>or isinstance(value, int)?"}
        L_PASS["Return value"]
        L_FAIL["Raise Exception:<br/>'type must be list[int]<br/>or list[str]'"]
        
        L_INPUT --> L_VALIDATOR
        L_VALIDATOR --> L_CHECK
        L_CHECK -->|"Yes"| L_PASS
        L_CHECK -->|"No"| L_FAIL
    end
    
    subgraph "Series Validation"
        S_INPUT["Input:<br/>series parameter"]
        S_VALIDATOR["@validator<br/>each_item=True"]
        S_CHECK{"isinstance(value, int)<br/>or isinstance(value, float)?"}
        S_PASS["Return value"]
        S_FAIL["Raise Exception:<br/>'type must be list[int]<br/>or list[float]'"]
        
        S_INPUT --> S_VALIDATOR
        S_VALIDATOR --> S_CHECK
        S_CHECK -->|"Yes"| S_PASS
        S_CHECK -->|"No"| S_FAIL
    end
```

**Validation Enforcement:** The pydantic `@validator` decorator with `each_item=True` checks every element in the list, ensuring homogeneous type conformance before chart generation proceeds.

**Sources:** [FinMind/schema/plot.py:7-36]()

---

### Schema Conversion Function

The `convert_labels_series_schema()` function provides a unified interface for accepting multiple input types and normalizing them to validated schema objects.

**Function Signature:**
```python
def convert_labels_series_schema(
    labels: Union[List[Union[str, int]], Labels],
    series: Union[List[Union[int, float]], Series],
) -> Tuple[Labels, Series]
```

**Conversion Logic:**

| Input Type | Handling | Code Reference |
|------------|----------|----------------|
| Already `Labels` or `Series` instance | Pass through unchanged | [FinMind/schema/plot.py:43-44](), [50-51]() |
| `pd.Series` | Convert to list via `.tolist()`, construct schema | [FinMind/schema/plot.py:45-46](), [52-53]() |
| Python `list` | Construct schema directly | [FinMind/schema/plot.py:47-48](), [54-55]() |

**Usage Pattern:** All three chart functions call this converter at the beginning to ensure consistent validation regardless of input format. This allows users to pass pandas Series directly from DataFrames without manual conversion.

**Sources:** [FinMind/schema/plot.py:39-56](), [tests/schema/test_plot.py:36-41]()

---

## Line Chart Function

The `line()` function creates time-series or sequential line charts with interactive zoom controls and tooltips.

### Function Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `labels` | `Union[List[Union[str, int]], Labels]` | Required | X-axis categories (dates, periods, etc.) |
| `series` | `Union[List[Union[int, float]], Series]` | Required | Y-axis values to plot |
| `y_series_name` | `str` | `""` | Legend label for the data series |
| `y_axis_name` | `str` | `"億"` | Y-axis unit label suffix |
| `yaxis_color` | `str` | `"#dca540"` | Line color (hex code) |
| `title` | `str` | `"title"` | Chart title text |
| `width` | `str` | `"800px"` | Chart width in pixels |
| `height` | `str` | `"600px"` | Chart height in pixels |
| `filename` | `str` | `"line.html"` | Output HTML filename |

**Sources:** [FinMind/plotting/line.py:10-20]()

### Pyecharts Configuration

The function configures a `pyecharts.charts.Line` object with the following options:

```mermaid
graph TB
    subgraph "Line Chart Configuration Flow"
        INIT["Line(opts.InitOpts)<br/>width, height"]
        XAXIS["add_xaxis(labels.labels)<br/>Set x-axis categories"]
        YAXIS["add_yaxis(series.series)<br/>Set y-values + color"]
        
        subgraph "Global Options"
            TITLE["TitleOpts(title)"]
            ZOOM["DataZoomOpts<br/>Type: slider + inside<br/>xaxis_index=[0]"]
            YOPTS["AxisOpts<br/>formatter with y_axis_name"]
            TOOLTIP["TooltipOpts<br/>trigger='axis'<br/>axis_pointer_type='cross'"]
        end
        
        subgraph "Series Options"
            MARKPOINT["MarkPointOpts()"]
        end
        
        RENDER_HTML["chart.render(filename)<br/>Generate HTML"]
        DISPLAY_IPY["display(HTML(filename))<br/>Show in notebook"]
    end
    
    INIT --> XAXIS --> YAXIS
    YAXIS --> TITLE
    YAXIS --> ZOOM
    YAXIS --> YOPTS
    YAXIS --> TOOLTIP
    YAXIS --> MARKPOINT
    MARKPOINT --> RENDER_HTML --> DISPLAY_IPY
```

**Key Features:**
- **Dual Zoom Controls:** Both slider (visible) and inside (scroll-based) zoom enabled on line 45-48
- **Axis Formatting:** Y-axis labels append the `y_axis_name` suffix (e.g., "100億") on line 50-53
- **Cross-hair Tooltip:** Shows precise values when hovering over the line on line 54-56
- **Mark Points:** Highlights min/max points automatically on line 59

**Sources:** [FinMind/plotting/line.py:35-64]()

### Usage Example from Tests

The test suite demonstrates a typical workflow with monthly revenue data:

```python
# Fetch monthly revenue data
df = data_loader.taiwan_stock_month_revenue(
    stock_id="2330", start_date="2018-01-01", end_date="2021-03-03"
)

# Prepare labels: format as "YYYY-MM" strings
df["labels"] = (
    df[["revenue_year", "revenue_month"]]
    .astype(str)
    .apply(lambda date: f"{date[0]}-{date[1]}M", axis=1)
)

# Prepare series: convert revenue to hundreds of millions
df["series"] = df["revenue"].map(lambda value: round(value * 1e-8, 2))

# Generate line chart
plotting.line(labels=df["labels"], series=df["series"])
```

**Validation Test:** The test suite includes a failure case where labels and series are swapped, demonstrating that the schema validation correctly raises an exception when numeric data appears in labels.

**Sources:** [tests/plotting/test_line.py:13-27](), [tests/plotting/test_line.py:30-44]()

---

## Bar Chart Function

The `bar()` function creates vertical bar charts with identical configuration to line charts, differing only in visual representation.

### Function Signature and Parameters

The `bar()` function accepts the same parameters as `line()` with identical defaults and types:

| Parameter | Type | Default | Notes |
|-----------|------|---------|-------|
| `labels` through `filename` | Same as `line()` | Same as `line()` | See [Line Chart Function](#line-chart-function) table |

**Implementation Similarity:** The bar chart implementation at [FinMind/plotting/bar.py:10-65]() is structurally identical to the line chart, with the only difference being the use of `pyecharts.charts.Bar` instead of `pyecharts.charts.Line`.

**Sources:** [FinMind/plotting/bar.py:10-20]()

### Configuration Differences

```mermaid
graph LR
    subgraph "Shared Configuration"
        INIT_OPTS["opts.InitOpts<br/>width, height"]
        DATAZOOM["DataZoomOpts<br/>slider + inside"]
        TOOLTIP["TooltipOpts<br/>axis, cross"]
        YAXIS_OPTS["AxisOpts<br/>formatter"]
    end
    
    subgraph "Bar-Specific"
        BAR_CHART["pyecharts.charts.Bar"]
        BAR_VISUAL["Vertical bars<br/>ItemStyleOpts(color)"]
    end
    
    subgraph "Line-Specific"
        LINE_CHART["pyecharts.charts.Line"]
        LINE_VISUAL["Connected line<br/>ItemStyleOpts(color)"]
    end
    
    INIT_OPTS --> BAR_CHART
    INIT_OPTS --> LINE_CHART
    
    BAR_CHART --> BAR_VISUAL
    LINE_CHART --> LINE_VISUAL
    
    DATAZOOM -.->|"Applied to both"| INIT_OPTS
    TOOLTIP -.->|"Applied to both"| INIT_OPTS
    YAXIS_OPTS -.->|"Applied to both"| INIT_OPTS
```

**Visual Representation:** While the configuration is identical, bars render as discrete vertical rectangles, making them more suitable for categorical comparisons rather than continuous trends.

**Sources:** [FinMind/plotting/bar.py:36-62]()

### Usage Example

The test demonstrates bar chart generation with the same monthly revenue dataset:

```python
df = data_loader.taiwan_stock_month_revenue(
    stock_id="1220", start_date="2015-1M", end_date="2020-1M"
)

df["labels"] = (
    df[["revenue_year", "revenue_month"]]
    .astype(str)
    .apply(lambda date: f"{date[0]}-{date[1]}M", axis=1)
)

df["series"] = df["revenue"].map(lambda value: round(value * 1e-8, 2))

assert plotting.bar(labels=df["labels"], series=df["series"])
```

**Test Coverage:** The test suite includes both success cases with properly structured data and failure cases with type mismatches, verifying schema validation behavior.

**Sources:** [tests/plotting/test_bar.py:13-27](), [tests/plotting/test_bar.py:30-44]()

---

## Pie Chart Function

The `pie()` function creates circular pie charts for displaying proportional data, with additional layout parameters for radius and positioning.

### Function Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `labels` | `Union[List[Union[str, int]], Labels]` | Required | Category names for pie slices |
| `series` | `Union[List[Union[int, float]], Series]` | Required | Values determining slice sizes |
| `title` | `str` | `"title"` | Chart title |
| `series_name` | `str` | `""` | Series name in tooltips |
| `width` | `str` | `"800px"` | Chart width |
| `height` | `str` | `"600px"` | Chart height |
| `radius` | `List[str]` | `["30%", "50%"]` | Inner and outer radius percentages (donut chart) |
| `pos_left` | `str` | `"legft"` | Legend horizontal position |
| `pos_top` | `str` | `"10%"` | Legend vertical position from top |
| `filename` | `str` | `"pie.html"` | Output HTML filename |

**Unique Parameters:** The `radius` parameter allows creating donut charts by specifying a non-zero inner radius. The default `["30%", "50%"]` creates a donut with 30% hollow center.

**Sources:** [FinMind/plotting/pie.py:10-21]()

### Data Pair Format

Pie charts use a different data structure than line and bar charts:

```mermaid
graph LR
    subgraph "Data Transformation"
        LABELS_LIST["labels.labels<br/>['Level1', 'Level2', 'Level3']"]
        SERIES_LIST["series.series<br/>[45.2, 30.8, 24.0]"]
        
        ZIP["zip(labels.labels,<br/>series.series)"]
        
        DATA_PAIR["data_pair<br/>[['Level1', 45.2],<br/>['Level2', 30.8],<br/>['Level3', 24.0]]"]
    end
    
    subgraph "Pyecharts Pie"
        PIE_ADD["Pie().add(<br/>series_name,<br/>data_pair,<br/>radius<br/>)"]
    end
    
    LABELS_LIST --> ZIP
    SERIES_LIST --> ZIP
    ZIP --> DATA_PAIR
    DATA_PAIR --> PIE_ADD
```

**Implementation:** Line 41 in [FinMind/plotting/pie.py:41]() creates the data pairs using list comprehension: `[list(z) for z in zip(labels.labels, series.series)]`

**Sources:** [FinMind/plotting/pie.py:37-50]()

### Legend Configuration

The pie chart configures a vertical legend on the left side:

| Option | Value | Purpose |
|--------|-------|---------|
| `pos_left` | `"legft"` (default parameter) | Horizontal position |
| `orient` | `"vertical"` | Vertical stacking of legend items |
| `pos_top` | `"10%"` | Offset from top |

**Sources:** [FinMind/plotting/pie.py:46-48]()

### Usage Example

The test demonstrates pie chart generation with stock holding distribution data:

```python
# Fetch shareholding distribution data
df = data_loader.taiwan_stock_holding_shares_per(
    stock_id="2330", start_date="2021-06-01", end_date="2021-07-03"
)

# Filter to latest date and remove total row
df = df[df["date"] == max(df["date"])]
df = df[df["HoldingSharesLevel"] != "total"]

# Prepare labels and series
df["labels"] = df["HoldingSharesLevel"]  # e.g., "1-999", "1000-5000"
df["series"] = df["percent"]              # Percentage values

plotting.pie(labels=df["labels"], series=df["series"])
```

**Data Characteristics:** Pie charts work best with categorical labels (shareholding levels) and percentage or proportion data that sums to a meaningful whole.

**Sources:** [tests/plotting/test_pie.py:13-25]()

---

## Common Workflow Pattern

The typical workflow for generating these charts follows a consistent pattern across all three chart types:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader
    participant DataFrame
    participant PlotSchema
    participant PlotFunc as "line() / bar() / pie()"
    participant Pyecharts
    participant IPython
    
    User->>DataLoader: fetch dataset method<br/>(e.g., taiwan_stock_month_revenue)
    DataLoader->>DataFrame: Return pd.DataFrame
    
    User->>DataFrame: Create 'labels' column<br/>(format dates, categories)
    User->>DataFrame: Create 'series' column<br/>(transform values, round)
    
    User->>PlotFunc: plotting.line/bar/pie(<br/>labels=df["labels"],<br/>series=df["series"]<br/>)
    
    PlotFunc->>PlotSchema: convert_labels_series_schema()
    PlotSchema->>PlotSchema: Validate types
    PlotSchema->>PlotFunc: Return Labels, Series objects
    
    PlotFunc->>Pyecharts: Configure chart options
    Pyecharts->>Pyecharts: render(filename)
    Pyecharts->>PlotFunc: Return chart object
    
    PlotFunc->>IPython: display(HTML(filename))
    IPython->>User: Show interactive chart
```

**Key Steps:**

1. **Data Retrieval:** Use `DataLoader` methods to fetch financial data as pandas DataFrame
2. **Column Preparation:** Create `labels` and `series` columns through DataFrame transformations
3. **Chart Generation:** Call plotting function with DataFrame columns
4. **Automatic Validation:** Schema validation occurs transparently
5. **HTML Output:** Chart renders to file and displays in notebook

**Sources:** [tests/plotting/test_line.py:13-27](), [tests/plotting/test_bar.py:13-27](), [tests/plotting/test_pie.py:13-25]()

---

## Output Format and Display

All three chart functions produce consistent output through a two-stage process:

### Rendering and Display Mechanism

```mermaid
graph TB
    subgraph "Chart Object Creation"
        CHART["Pyecharts Chart Object<br/>(Line/Bar/Pie)"]
    end
    
    subgraph "File Output"
        RENDER["chart.render(filename)<br/>Generate HTML file"]
        HTML_FILE["Output file<br/>(line.html, bar.html, pie.html)"]
    end
    
    subgraph "IPython Display"
        DISPLAY["display(HTML(filename))<br/>IPython.display.HTML"]
        JUPYTER["Rendered chart<br/>in Jupyter notebook"]
    end
    
    CHART --> RENDER
    RENDER --> HTML_FILE
    HTML_FILE --> DISPLAY
    DISPLAY --> JUPYTER
```

**File Persistence:** The HTML file is saved to disk at the specified `filename` parameter location, allowing charts to be viewed outside Jupyter environments by opening the file in a web browser.

**Interactive Features in HTML:**
- Zoom controls (slider and mouse wheel)
- Hover tooltips showing exact values
- Legend toggling to show/hide series
- Data export functionality
- Responsive layout adjusting to container size

**Sources:** [FinMind/plotting/line.py:62-64](), [FinMind/plotting/bar.py:63-65](), [FinMind/plotting/pie.py:51-53]()

---

## Integration with DataLoader

These plotting functions are designed to work seamlessly with `DataLoader` output:

| DataLoader Method | Typical Usage | Chart Type | Example |
|-------------------|---------------|------------|---------|
| `taiwan_stock_month_revenue()` | Monthly revenue trends | Line, Bar | See [tests/plotting/test_line.py:18-27]() |
| `taiwan_stock_holding_shares_per()` | Shareholder distribution | Pie | See [tests/plotting/test_pie.py:18-25]() |
| Other time-series methods | Any sequential data | Line, Bar | Any method returning date + value columns |

**Data Transformation Requirements:**

1. **Labels:** Convert source columns (dates, categories) to string or int format
2. **Series:** Extract numeric values, apply scaling if needed (e.g., `* 1e-8` for hundreds of millions)
3. **Pandas Integration:** Direct use of `df["column_name"]` as function arguments

**Sources:** [tests/plotting/test_line.py:18-26](), [tests/plotting/test_bar.py:18-26](), [tests/plotting/test_pie.py:18-24]()

---

## Error Handling and Validation

The schema validation system provides clear error messages when data types are incorrect:

### Validation Error Cases

| Error Scenario | Exception Message | Test Reference |
|----------------|-------------------|----------------|
| Numeric values in labels | "the type of labels must be list[int] or list[str]." | [tests/plotting/test_line.py:30-44]() |
| String values in series | "the type of series must be list[int] or list[float]." | [tests/plotting/test_bar.py:30-44]() |

**Test Pattern for Failure Cases:**

```python
# Intentionally swap labels and series (wrong types)
df["series"] = df[["revenue_year", "revenue_month"]].astype(str).apply(...)  # Strings
df["labels"] = df["revenue"].map(...)  # Floats

with pytest.raises(Exception):
    plotting.line(labels=df["labels"], series=df["series"])
```

**Validation Timing:** Errors are raised during the `convert_labels_series_schema()` call, before any chart rendering occurs, ensuring fast failure and clear error messages.

**Sources:** [FinMind/schema/plot.py:10-20](), [FinMind/schema/plot.py:26-36](), [tests/plotting/test_line.py:30-44]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test-wheel.yml](.github/workflows/test-wheel.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This guide provides technical information for developers contributing to the FinMind project. It covers local development environment setup, testing procedures, code quality standards, and the automated CI/CD pipeline that builds and publishes releases.

For installation and usage of FinMind as a library, see [Installation and Quick Start](#1.1). For details on specific development tasks, refer to the subsections: [Development Setup](#5.1), [CI/CD and Testing](#5.2), [Project Structure and Conventions](#5.3), and [Package Distribution](#5.4).

## Overview

FinMind uses a standardized development workflow centered on `pipenv` for dependency isolation, `pytest` for testing, `black` for code formatting, and GitHub Actions for continuous integration. All code contributions must pass automated checks including multi-version Python testing, code formatting validation, and wheel build verification before merging.

## Development Workflow

```mermaid
graph TB
    subgraph "Local Development Environment"
        CLONE["git clone<br/>FinMind/FinMind"]
        PIPENV_INSTALL["pipenv --python /usr/bin/python3<br/>pipenv sync<br/>pipenv sync -d"]
        CODE["Edit source code<br/>FinMind/*"]
        FORMAT["pipenv run black -l 80<br/>FinMind tests"]
        TEST["pipenv run pytest<br/>--cov=./ tests/"]
    end
    
    subgraph "Version Control"
        COMMIT["git commit"]
        PUSH["git push origin feature-branch"]
        PR["Create Pull Request<br/>to master"]
    end
    
    subgraph "GitHub Actions Triggers"
        PR_TRIGGER["on: pull_request<br/>branches: master"]
        TAG_TRIGGER["on: push tags"]
    end
    
    subgraph "Automated Checks"
        BUILD_JOB["build job<br/>python-package.yml<br/>matrix: 3.7-3.10"]
        LINT_JOB["lint job<br/>python-package.yml<br/>black --check"]
        WHEEL_JOB["build job<br/>test-wheel.yml<br/>pip wheel"]
    end
    
    subgraph "Merge and Release"
        MERGE["Merge to master"]
        TAG["git tag vX.Y.Z<br/>git push --tags"]
        PUBLISH["publish job<br/>python-publish.yml<br/>twine upload"]
    end
    
    CLONE --> PIPENV_INSTALL
    PIPENV_INSTALL --> CODE
    CODE --> FORMAT
    FORMAT --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> PR_TRIGGER
    PR_TRIGGER --> BUILD_JOB
    PR_TRIGGER --> LINT_JOB
    PR_TRIGGER --> WHEEL_JOB
    
    BUILD_JOB --> MERGE
    LINT_JOB --> MERGE
    WHEEL_JOB --> MERGE
    
    MERGE --> TAG
    TAG --> TAG_TRIGGER
    TAG_TRIGGER --> PUBLISH
```

**Sources**: [.github/workflows/python-package.yml:1-54](), [.github/workflows/python-publish.yml:1-40](), [.github/workflows/test-wheel.yml:1-32](), [Pipfile:1-32]()

## Dependency Management

The project uses `pipenv` for dependency isolation and reproducibility. Two primary dependency files exist:

| File | Purpose | Usage |
|------|---------|-------|
| `Pipfile` | Human-readable dependency specifications | Defines package requirements and version constraints |
| `Pipfile.lock` | Exact dependency resolution with hashes | Ensures reproducible builds across environments |
| `requirements.txt` | Alternative pip-compatible format | Fallback for environments without pipenv |

### Core Dependencies

The runtime dependencies are specified in the `[packages]` section:

- **pandas** `>=1.1.5, <2.0.0` - DataFrame operations
- **numpy** `>=1.19.5, <2.0.0` - Numerical computing
- **requests** `>=2.23.0, <3.0.0` - HTTP client for API calls
- **pydantic** `>=1.6.1, <2.0.0` - Data validation schemas
- **ta** `~=0.5.25, <1.0.0` - Technical analysis indicators
- **lxml** `>=4.6.3, <5.0.0` - XML/HTML parsing for crawlers
- **pyecharts** `>=1.9.0, <2.0.0` - Visualization library
- **aiohttp** `>=3.7.4.post0, <4.0.0` - Async HTTP client
- **loguru** `>=0.5.3, <1.0.0` - Logging framework

### Development Dependencies

The `[dev-packages]` section specifies development-only tools:

- **pytest** `==6.2.5` - Testing framework
- **pytest-mock** `==3.6.1` - Mock objects for testing
- **pytest-cov** `==3.0.0` - Coverage reporting
- **black** `==24.8.0` - Code formatter

**Sources**: [Pipfile:1-32](), [requirements.txt:1-18]()

## CI/CD Pipeline Architecture

```mermaid
graph LR
    subgraph "Pull Request Workflows"
        PR["Pull Request<br/>to master"]
        
        subgraph "python-package.yml"
            BUILD["build job<br/>runs-on: ubuntu-22.04"]
            BUILD_MATRIX["strategy.matrix<br/>python: 3.7,3.8,3.9,3.10"]
            BUILD_STEPS["pipenv sync<br/>pytest --cov"]
            BUILD_ENV["env.FINMIND_USER<br/>env.FINMIND_PASSWORD<br/>env.FINMIND_API_TOKEN"]
        end
        
        subgraph "python-package.yml"
            LINT["lint job<br/>runs-on: ubuntu-22.04"]
            LINT_PYTHON["python: 3.8"]
            LINT_STEP["black -l 80 --check<br/>FinMind tests"]
        end
        
        subgraph "test-wheel.yml"
            WHEEL["build job<br/>runs-on: ubuntu-22.04"]
            WHEEL_PYTHON["python: 3.7"]
            WHEEL_CMD["pip wheel ./ --no-deps<br/>-w wheelhouse/"]
        end
    end
    
    subgraph "Tag Push Workflow"
        TAG["git push --tags"]
        
        subgraph "python-publish.yml"
            PUBLISH["publish job<br/>runs-on: ubuntu-22.04"]
            PUBLISH_PYTHON["python: 3.7"]
            VERSION["CI_COMMIT_TAG<br/>from GITHUB_REF"]
            BUILD_WHEEL["pip wheel ./<br/>--no-deps -w wheelhouse/"]
            TWINE["twine upload<br/>wheelhouse/*.whl"]
            TWINE_ENV["TWINE_USERNAME: __token__<br/>TWINE_PASSWORD: secrets.PYPI_TOKEN"]
        end
    end
    
    PR --> BUILD
    BUILD --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_STEPS
    BUILD_STEPS -.uses.-> BUILD_ENV
    
    PR --> LINT
    LINT --> LINT_PYTHON
    LINT_PYTHON --> LINT_STEP
    
    PR --> WHEEL
    WHEEL --> WHEEL_PYTHON
    WHEEL_PYTHON --> WHEEL_CMD
    
    TAG --> PUBLISH
    PUBLISH --> PUBLISH_PYTHON
    PUBLISH_PYTHON --> VERSION
    VERSION --> BUILD_WHEEL
    BUILD_WHEEL --> TWINE
    TWINE -.uses.-> TWINE_ENV
```

**Sources**: [.github/workflows/python-package.yml:1-54](), [.github/workflows/python-publish.yml:1-40](), [.github/workflows/test-wheel.yml:1-32]()

## Testing Strategy

### Matrix Testing

The `build` job in `python-package.yml` runs tests across four Python versions to ensure compatibility:

| Python Version | Purpose |
|----------------|---------|
| 3.7 | Minimum supported version, used for wheel building |
| 3.8 | Primary development version, used for linting |
| 3.9 | Compatibility verification |
| 3.10 | Latest supported version |

### Test Execution

Tests are executed using `pytest` with coverage reporting enabled:

```bash
pipenv run pytest --cov-report term-missing --cov-config=.coveragerc --cov=./ tests/
```

The test suite requires API credentials stored as GitHub secrets (`FINMIND_USER`, `FINMIND_PASSWORD`, `FINMIND_API_TOKEN`) to perform integration tests against the FinMind API. A helper script `genenv.py` generates the environment configuration.

**Sources**: [.github/workflows/python-package.yml:32-39]()

## Code Quality Standards

### Formatting with Black

All Python code must be formatted with `black` using an 80-character line length limit. The `lint` job enforces this standard:

```bash
black -l 80 --check FinMind tests
```

The `--check` flag causes the job to fail if any files are not properly formatted. Developers should run `black -l 80 FinMind tests` locally before committing to automatically fix formatting issues.

**Sources**: [.github/workflows/python-package.yml:52-54](), [Pipfile:28]()

## Version Control and Ignored Files

The `.gitignore` file excludes standard Python artifacts and development files:

- Bytecode: `__pycache__/`, `*.pyc`, `*.pyo`
- Distribution: `build/`, `dist/`, `*.egg-info/`
- Testing: `.pytest_cache/`, `.coverage`, `htmlcov/`
- Virtual environments: `.env`, `venv/`, `ENV/`
- IDE settings: `.vscode`, `.idea*`

**Sources**: [.gitignore:1-111]()

## Build System Configuration

The `pyproject.toml` file specifies the build system using `setuptools`:

```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta:__legacy__"
```

This configuration is read by modern Python build tools (`pip`, `build`) to construct wheel distributions. The legacy backend is used for compatibility with the existing `setup.py` configuration.

**Sources**: [pyproject.toml:1-3]()

## License

The project is licensed under Apache License 2.0, which permits commercial use, modification, distribution, and patent use with minimal restrictions. Contributors must ensure their contributions comply with this license.

**Sources**: [LICENSE:1-202]()

## Quick Reference: Common Development Tasks

| Task | Command |
|------|---------|
| Install dependencies | `pipenv sync && pipenv sync -d` |
| Run tests | `pipenv run pytest --cov=./ tests/` |
| Format code | `pipenv run black -l 80 FinMind tests` |
| Check formatting | `pipenv run black -l 80 --check FinMind tests` |
| Build wheel locally | `CI_COMMIT_TAG=1.0.0 pip wheel ./ --no-deps -w wheelhouse/` |
| Activate shell | `pipenv shell` |

## Next Steps

For detailed information on specific development topics, refer to:

- **[Development Setup](#5.1)**: Installing pipenv, configuring the environment, running tests
- **[CI/CD and Testing](#5.2)**: GitHub Actions workflow details, secret management, deployment
- **[Project Structure and Conventions](#5.3)**: Package layout, module organization, naming conventions
- **[Package Distribution](#5.4)**: Version management, wheel building, PyPI publishing process

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test-wheel.yml](.github/workflows/test-wheel.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides instructions for setting up a local development environment for contributing to FinMind. It covers dependency installation using `pipenv`, running the test suite with `pytest`, code formatting with `black`, and environment configuration. For information about the CI/CD pipeline and automated testing, see [CI/CD and Testing](#5.2). For details on project organization and coding conventions, see [Project Structure and Conventions](#5.3).

---

## Prerequisites

FinMind supports Python 3.7 through 3.10, with primary development targeting Python 3.8. The CI pipeline validates compatibility across all supported versions.

| Requirement | Version/Details |
|------------|----------------|
| **Python** | 3.7, 3.8, 3.9, or 3.10 |
| **Operating System** | Linux (Ubuntu 22.04 in CI), macOS, Windows |
| **Package Manager** | `pipenv` for dependency isolation |
| **Git** | For cloning the repository |

**Sources:** [.github/workflows/python-package.yml:16](), [Pipfile:31]()

---

## Initial Environment Setup

### Clone the Repository

```bash
git clone https://github.com/FinMind/FinMind.git
cd FinMind
```

### Install pipenv

FinMind uses `pipenv` for dependency management and virtual environment isolation. Install it globally using `pip`:

```bash
python -m pip install --upgrade pip
pip3 install pipenv
```

### Initialize Virtual Environment

Create a virtual environment using your system Python installation:

```bash
pipenv --python /usr/bin/python3
```

This creates a virtual environment managed by `pipenv` and associates it with the project directory.

**Sources:** [.github/workflows/python-package.yml:24-27]()

---

## Dependency Management

### Development Setup Workflow

```mermaid
graph TB
    subgraph "Initial Setup"
        A["Clone Repository"]
        B["Install pipenv"]
        C["pipenv --python /usr/bin/python3"]
    end
    
    subgraph "Dependency Files"
        D["Pipfile<br/>[packages] section"]
        E["Pipfile<br/>[dev-packages] section"]
        F["Pipfile.lock<br/>Hash-locked versions"]
    end
    
    subgraph "Installation Commands"
        G["pipenv sync<br/>Install runtime deps"]
        H["pipenv sync -d<br/>Install dev deps"]
    end
    
    subgraph "Virtual Environment"
        I[".venv/<br/>Isolated Python environment"]
        J["Installed Packages:<br/>pandas, numpy, requests<br/>pytest, black, pytest-cov"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> G
    E --> H
    F --> G
    F --> H
    
    G --> I
    H --> I
    I --> J
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style J fill:#e8f5e9
```

**Sources:** [.github/workflows/python-package.yml:28-31](), [Pipfile:1-32]()

### Install Runtime Dependencies

Install all production dependencies defined in the `[packages]` section of `Pipfile`:

```bash
pipenv sync
```

This installs packages including:
- **Data Processing**: `pandas>=1.1.5`, `numpy>=1.19.5`
- **HTTP Client**: `requests>=2.23.0`, `aiohttp>=3.7.4.post0`
- **Data Validation**: `pydantic>=1.6.1`
- **Technical Analysis**: `ta~=0.5.25`
- **Visualization**: `pyecharts>=1.9.0`
- **Web Scraping**: `lxml>=4.6.3`
- **Utilities**: `loguru>=0.5.3`, `ipython>=7.16.1`, `tqdm`

The FinMind package itself is installed in editable mode (`-e .`) to allow local modifications without reinstallation.

**Sources:** [Pipfile:6-22]()

### Install Development Dependencies

Install testing and development tools defined in the `[dev-packages]` section:

```bash
pipenv sync -d
```

This adds:
- **Testing Framework**: `pytest==6.2.5`, `pytest-mock==3.6.1`, `pytest-cov==3.0.0`
- **Code Formatter**: `black==24.8.0`

**Sources:** [Pipfile:24-28](), [.github/workflows/python-package.yml:31]()

### Dependency Lock File

`Pipfile.lock` contains cryptographic hashes for all dependencies and their transitive dependencies, ensuring reproducible builds across environments. The lock file hash (`sha256:f806667a144a6ee3b9194fcf61b8089a28f5e6c1526dc7ad22acbf44b6171f40`) validates that dependencies haven't been tampered with.

**Sources:** [Pipfile.lock:1-10]()

---

## Running Tests

### Test Execution Workflow

```mermaid
graph LR
    subgraph "Prerequisites"
        A["Environment Variables<br/>FINMIND_USER<br/>FINMIND_PASSWORD<br/>FINMIND_API_TOKEN"]
        B["genenv.py<br/>Generate .env file"]
    end
    
    subgraph "Test Execution"
        C["pipenv run pytest"]
        D["--cov=./<br/>Measure code coverage"]
        E["--cov-report term-missing<br/>Show uncovered lines"]
        F["--cov-config=.coveragerc<br/>Coverage settings"]
    end
    
    subgraph "Test Suite"
        G["tests/ directory<br/>Unit & integration tests"]
    end
    
    subgraph "Output"
        H["Test Results<br/>Pass/Fail status"]
        I["Coverage Report<br/>% lines covered"]
        J["Missing Coverage<br/>Line numbers"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> I
    E --> J
    F --> I
    G --> H
```

**Sources:** [.github/workflows/python-package.yml:32-39]()

### Configure Test Environment

FinMind's integration tests require API credentials to access the FinMind API. Configure these via environment variables:

```bash
export FINMIND_USER="your_username"
export FINMIND_PASSWORD="your_password"
export FINMIND_API_TOKEN="your_api_token"
```

Alternatively, create a `.env` file in the project root (this file is ignored by `.gitignore`):

```
FINMIND_USER=your_username
FINMIND_PASSWORD=your_password
FINMIND_API_TOKEN=your_api_token
```

The `genenv.py` script can be used to generate this file from environment variables:

```bash
python genenv.py
```

**Sources:** [.github/workflows/python-package.yml:33-38](), [.gitignore:85]()

### Run Test Suite

Execute all tests with coverage reporting:

```bash
pipenv run pytest --cov-report term-missing --cov-config=.coveragerc --cov=./ tests/
```

**Command Breakdown:**

| Flag | Purpose |
|------|---------|
| `pipenv run` | Execute command within the virtual environment |
| `pytest` | Test runner framework |
| `--cov=./` | Measure coverage for the entire project |
| `--cov-report term-missing` | Display line numbers of uncovered code |
| `--cov-config=.coveragerc` | Use custom coverage configuration |
| `tests/` | Directory containing test modules |

**Sources:** [.github/workflows/python-package.yml:39]()

### Run Specific Tests

```bash
# Run tests in a specific file
pipenv run pytest tests/test_data.py

# Run a specific test function
pipenv run pytest tests/test_data.py::test_get_taiwan_stock_info

# Run tests matching a pattern
pipenv run pytest -k "test_taiwan"
```

---

## Code Formatting

FinMind enforces consistent code style using `black` with a line length limit of 80 characters. All code must pass formatting checks before being merged.

### Format Code Automatically

Run `black` to automatically reformat code:

```bash
pipenv run black -l 80 FinMind tests
```

This command formats all Python files in the `FinMind/` and `tests/` directories according to the project's style guide.

**Sources:** [.github/workflows/python-package.yml:54]()

### Check Formatting Without Modifying

Verify code formatting without making changes (useful in CI/CD):

```bash
pipenv run black -l 80 --check FinMind tests
```

This command exits with a non-zero status if any files require reformatting. The CI pipeline uses this command to enforce formatting standards.

**Sources:** [.github/workflows/python-package.yml:52-54]()

### Black Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `-l, --line-length` | `80` | Maximum characters per line |
| `--check` | N/A | Verify formatting without changes |
| Target directories | `FinMind tests` | Source code and test directories |
| Version | `24.8.0` | Black version (pinned) |

**Sources:** [Pipfile:28](), [.github/workflows/python-package.yml:51-54]()

---

## Common Development Workflows

### File and Directory Exclusions

The `.gitignore` file excludes build artifacts, test outputs, and environment-specific files from version control:

```mermaid
graph TB
    subgraph "Excluded from Git"
        A["Build Artifacts<br/>build/, dist/, *.egg-info/<br/>__pycache__/, *.pyc"]
        B["Test Outputs<br/>.pytest_cache/, .coverage<br/>htmlcov/"]
        C["Virtual Environments<br/>.venv/, venv/, ENV/"]
        D["IDE Settings<br/>.vscode/, .idea*"]
        E["Environment Files<br/>.env"]
    end
    
    subgraph "Tracked in Git"
        F["Source Code<br/>FinMind/"]
        G["Tests<br/>tests/"]
        H["Configuration<br/>Pipfile, Pipfile.lock<br/>setup.py, pyproject.toml"]
        I["CI/CD<br/>.github/workflows/"]
    end
```

**Key Exclusions:**
- **Python bytecode**: `__pycache__/`, `*.pyc`, `*.pyo`
- **Virtual environments**: `.venv/`, `venv/`, `ENV/`
- **Build outputs**: `build/`, `dist/`, `*.egg-info/`
- **Test artifacts**: `.pytest_cache/`, `.coverage`, `htmlcov/`
- **Environment files**: `.env` (contains secrets)
- **IDE configurations**: `.vscode/`, `.idea*/`

**Sources:** [.gitignore:1-111]()

### Editable Package Installation

The `finmind` package is installed in editable mode within the `pipenv` environment:

```toml
[packages]
finmind = {editable = true, path = "."}
```

This allows you to modify source code in `FinMind/` and immediately test changes without reinstalling the package. Changes to the Python modules are reflected in the virtual environment automatically.

**Sources:** [Pipfile:19]()

### Complete Development Setup Example

```bash
# 1. Clone and navigate to repository
git clone https://github.com/FinMind/FinMind.git
cd FinMind

# 2. Install pipenv
pip3 install pipenv

# 3. Create virtual environment
pipenv --python /usr/bin/python3

# 4. Install dependencies
pipenv sync       # Runtime dependencies
pipenv sync -d    # Development dependencies

# 5. Configure environment variables
export FINMIND_API_TOKEN="your_token"
python genenv.py

# 6. Run tests
pipenv run pytest --cov=./ tests/

# 7. Format code
pipenv run black -l 80 FinMind tests

# 8. Activate shell (optional, for interactive work)
pipenv shell
```

---

## Python Version Matrix

The CI pipeline validates compatibility across multiple Python versions using a matrix strategy:

| Python Version | Usage | CI Status |
|----------------|-------|-----------|
| **3.7** | Minimum supported version, wheel build target | ✓ Tested |
| **3.8** | Primary development version, lint target | ✓ Tested |
| **3.9** | Supported | ✓ Tested |
| **3.10** | Supported | ✓ Tested |

The `Pipfile` specifies Python 3.8 as the development target (`python_version = "3.8"`), but the package maintains compatibility with Python 3.7-3.10. When building wheels for distribution, Python 3.7 is used as the build environment to ensure compatibility with the minimum supported version.

**Sources:** [.github/workflows/python-package.yml:14-16](), [.github/workflows/python-publish.yml:16-17](), [Pipfile:31]()

---

## Alternative: requirements.txt

While `pipenv` is the recommended dependency management tool, a `requirements.txt` file is also maintained for environments that don't support `pipenv`:

```bash
pip install -r requirements.txt
```

Note that this file specifies minimum versions without the hash-locked guarantees of `Pipfile.lock`, so builds may be less reproducible.

**Sources:** [requirements.txt:1-18]()

---

## Build System Configuration

The project uses `setuptools` as its build backend, configured via `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta:__legacy__"
```

This configuration is used by the wheel building process (`pip wheel`) and defines the minimum requirements for building the package from source. The `__legacy__` backend ensures compatibility with the existing `setup.py` configuration.

**Sources:** [pyproject.toml:1-3]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test-wheel.yml](.github/workflows/test-wheel.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains FinMind's Continuous Integration and Continuous Deployment (CI/CD) infrastructure, which automates testing, code quality validation, and package distribution. The system uses GitHub Actions to run a comprehensive test suite across multiple Python versions, enforce code formatting standards, and publish releases to PyPI. For information about local development setup and environment configuration, see [Development Setup](#5.1). For details on package distribution configuration, see [Package Distribution](#5.4).

The CI/CD system consists of three primary workflows:
1. **Pull Request CI Pipeline** - Validates code changes through matrix testing and linting
2. **Wheel Build Testing** - Verifies package build integrity
3. **Release Publishing Pipeline** - Automates PyPI distribution on tag creation

---

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>to master branch"]
        TAG["Git Tag Push<br/>(version release)"]
    end
    
    subgraph "python-package.yml"
        BUILD_JOB["build Job<br/>Matrix: Python 3.7-3.10"]
        LINT_JOB["lint Job<br/>Python 3.8"]
        
        INSTALL_BUILD["Install Dependencies<br/>pipenv sync"]
        PYTEST["pytest --cov<br/>with API secrets"]
        
        INSTALL_LINT["Install Black 24.8.0"]
        BLACK_CHECK["black --check<br/>FinMind tests"]
    end
    
    subgraph "test-wheel.yml"
        WHEEL_JOB["build Job<br/>Python 3.7"]
        TEST_BUILD["pip wheel<br/>CI_COMMIT_TAG=1.1.1"]
    end
    
    subgraph "python-publish.yml"
        PUBLISH_JOB["build Job<br/>Python 3.7"]
        SET_ENV["Extract Tag<br/>CI_COMMIT_TAG"]
        BUILD_WHEEL["pip wheel<br/>--no-deps"]
        UPLOAD["twine upload<br/>to PyPI"]
    end
    
    subgraph "Quality Gates"
        ALL_PASS["All Tests Pass<br/>Code Formatted"]
        MERGE_READY["Ready for Merge"]
    end
    
    PR -->|triggers| BUILD_JOB
    PR -->|triggers| LINT_JOB
    PR -->|triggers| WHEEL_JOB
    
    BUILD_JOB --> INSTALL_BUILD
    INSTALL_BUILD --> PYTEST
    
    LINT_JOB --> INSTALL_LINT
    INSTALL_LINT --> BLACK_CHECK
    
    WHEEL_JOB --> TEST_BUILD
    
    PYTEST --> ALL_PASS
    BLACK_CHECK --> ALL_PASS
    TEST_BUILD --> ALL_PASS
    
    ALL_PASS --> MERGE_READY
    
    TAG -->|triggers| PUBLISH_JOB
    PUBLISH_JOB --> SET_ENV
    SET_ENV --> BUILD_WHEEL
    BUILD_WHEEL --> UPLOAD
```

**Sources:** [.github/workflows/python-package.yml:1-54](), [.github/workflows/test-wheel.yml:1-32](), [.github/workflows/python-publish.yml:1-40]()

---

## Pull Request CI Pipeline

The `python-package.yml` workflow validates all pull requests targeting the master branch. It runs two parallel jobs: a build job with matrix testing and a separate lint job.

### Build Job: Matrix Testing

The build job uses a matrix strategy to test across Python versions 3.7, 3.8, 3.9, and 3.10, ensuring broad compatibility:

| Configuration | Value |
|--------------|-------|
| Runner | `ubuntu-22.04` |
| Python Versions | `3.7`, `3.8`, `3.9`, `3.10` |
| Dependency Manager | `pipenv` |
| Test Framework | `pytest` |
| Coverage Tool | `pytest-cov` |

**Execution Steps:**

1. **Environment Setup** - Checkout code and configure Python version from matrix [.github/workflows/python-package.yml:18-22]()
2. **Dependency Installation** - Install `pipenv` and synchronize production and development dependencies [.github/workflows/python-package.yml:23-31]()
3. **Test Execution** - Run pytest with coverage reporting, using GitHub secrets for API authentication [.github/workflows/python-package.yml:32-39]()

The test step executes:
```bash
python genenv.py
pipenv run pytest --cov-report term-missing --cov-config=.coveragerc --cov=./ tests/
```

This generates coverage reports with line-by-line missing coverage details.

### Lint Job: Code Formatting Validation

The lint job runs independently on Python 3.8 to verify code formatting compliance:

**Execution Steps:**

1. **Black Installation** - Install specific version `black==24.8.0` [.github/workflows/python-package.yml:48-51]()
2. **Format Check** - Validate code formatting with 80-character line length [.github/workflows/python-package.yml:52-54]()

```bash
black -l 80 --check FinMind tests
```

The `--check` flag ensures the job fails if any files require reformatting, preventing unformatted code from being merged.

**Sources:** [.github/workflows/python-package.yml:1-54]()

---

## Wheel Build Testing

The `test-wheel.yml` workflow verifies that the package can be successfully built into a distributable wheel format. This runs on every pull request to catch build configuration issues before merging.

```mermaid
graph LR
    PR["Pull Request"] --> CHECKOUT["Checkout Code"]
    CHECKOUT --> PYTHON37["Setup Python 3.7"]
    PYTHON37 --> PIPENV["Install pipenv<br/>pipenv sync"]
    PIPENV --> WHEEL["Build Wheel<br/>CI_COMMIT_TAG=1.1.1<br/>pip wheel --no-deps"]
    WHEEL --> SUCCESS["Build Success"]
    
    WHEEL -.->|failure| BLOCK["Block PR Merge"]
```

The workflow uses a dummy version tag (`CI_COMMIT_TAG=1.1.1`) to test the build process without affecting actual version numbering. The `--no-deps` flag ensures only the FinMind package is built, excluding dependencies [.github/workflows/test-wheel.yml:30-31]().

| Configuration | Value |
|--------------|-------|
| Runner | `ubuntu-22.04` |
| Python Version | `3.7` (minimum supported) |
| Build Tool | `pip wheel` |
| Output Directory | `wheelhouse/` |

**Sources:** [.github/workflows/test-wheel.yml:1-32]()

---

## Release and Publishing Pipeline

The `python-publish.yml` workflow automates package distribution to PyPI when a Git tag is pushed. This implements a tag-based versioning strategy where the tag name becomes the package version.

### Version Management

```mermaid
graph LR
    DEV["Developer"] -->|git tag v1.2.3| TAG["Git Tag Created"]
    TAG -->|git push --tags| TRIGGER["Workflow Triggered"]
    TRIGGER --> EXTRACT["Extract Tag Name<br/>CI_COMMIT_TAG"]
    EXTRACT --> BUILD["Build Wheel<br/>setup.py reads CI_COMMIT_TAG"]
    BUILD --> UPLOAD["Upload to PyPI<br/>via twine"]
    UPLOAD --> PYPI["PyPI Repository<br/>pip install FinMind"]
```

### Publishing Steps

1. **Tag Extraction** - The workflow parses the Git tag from `GITHUB_REF` and exports it as `CI_COMMIT_TAG` [.github/workflows/python-publish.yml:31-32]():
   ```bash
   echo "CI_COMMIT_TAG=${GITHUB_REF#refs/*/}" >> $GITHUB_ENV
   ```

2. **Version Injection** - The `setup.py` script reads `CI_COMMIT_TAG` to set the package version [setup.py:6-7]():
   ```python
   _version = os.environ.get("CI_COMMIT_TAG", "0.0.1.dev2")
   ```

3. **Wheel Building** - Build a wheel with the tag version [.github/workflows/python-publish.yml:38]():
   ```bash
   CI_COMMIT_TAG=${GITHUB_REF#refs/*/} pip wheel ./ --no-deps -w wheelhouse/
   ```

4. **PyPI Upload** - Upload using `twine` with token authentication [.github/workflows/python-publish.yml:39]():
   ```bash
   twine upload wheelhouse/*.whl
   ```

### PyPI Authentication

The workflow uses a PyPI API token stored in GitHub Secrets for secure authentication:

| Environment Variable | Secret Source | Purpose |
|---------------------|---------------|---------|
| `TWINE_USERNAME` | Hardcoded `__token__` | PyPI token authentication mode |
| `TWINE_PASSWORD` | `secrets.PYPI_TOKEN` | PyPI API token |

[.github/workflows/python-publish.yml:34-36]()

**Sources:** [.github/workflows/python-publish.yml:1-40](), [setup.py:6-7]()

---

## Testing Strategy

### Test Execution Configuration

The test suite runs via pytest with coverage reporting enabled. The configuration uses a `.coveragerc` file to define coverage parameters and generates detailed reports showing missing lines.

**Test Invocation:**
```bash
pipenv run pytest --cov-report term-missing --cov-config=.coveragerc --cov=./ tests/
```

Key flags:
- `--cov-report term-missing` - Shows line numbers of uncovered code
- `--cov-config=.coveragerc` - Specifies coverage configuration file
- `--cov=./` - Measures coverage for all project code
- `tests/` - Test directory location

### Environment Setup Script

The `genenv.py` script is executed before tests to configure the test environment [.github/workflows/python-package.yml:38](). This script likely generates an environment configuration file using the GitHub secrets.

### Matrix Testing Coverage

```mermaid
graph TB
    subgraph "Python Version Matrix"
        P37["Python 3.7<br/>(Minimum)"]
        P38["Python 3.8"]
        P39["Python 3.9"]
        P310["Python 3.10<br/>(Current)"]
    end
    
    subgraph "Test Execution"
        TESTS["tests/ Directory<br/>pytest suite"]
    end
    
    subgraph "Code Paths Tested"
        DATA["FinMind/data/<br/>DataLoader, FinMindApi"]
        STRATEGY["FinMind/strategies/<br/>BackTest, Strategy"]
        PLOT["FinMind/plotting/<br/>Chart generation"]
        UTIL["FinMind/utility/<br/>Helper functions"]
    end
    
    P37 --> TESTS
    P38 --> TESTS
    P39 --> TESTS
    P310 --> TESTS
    
    TESTS --> DATA
    TESTS --> STRATEGY
    TESTS --> PLOT
    TESTS --> UTIL
```

This matrix strategy ensures that FinMind works consistently across Python versions from 3.7 (the minimum supported version used for releases) through 3.10.

**Sources:** [.github/workflows/python-package.yml:14-39]()

---

## Secret Management

The CI system requires access to the FinMind API for integration testing. Three GitHub secrets are configured:

| Secret Name | Usage | Workflow |
|-------------|-------|----------|
| `FINMIND_USER` | API username for authentication | `python-package.yml` |
| `FINMIND_PASSWORD` | API password for authentication | `python-package.yml` |
| `FINMIND_TOKEN` | API token for authenticated requests | `python-package.yml` |
| `PYPI_TOKEN` | PyPI upload authentication | `python-publish.yml` |

### API Secrets in Tests

The test job exposes these secrets as environment variables [.github/workflows/python-package.yml:33-36]():

```yaml
env:
  FINMIND_USER: ${{ secrets.FINMIND_USER }}
  FINMIND_PASSWORD: ${{ secrets.FINMIND_PASSWORD }}
  FINMIND_API_TOKEN: ${{ secrets.FINMIND_TOKEN }}
```

This allows integration tests to interact with the FinMind API service, validating actual API calls and data retrieval functionality rather than just unit testing with mocks.

**Sources:** [.github/workflows/python-package.yml:33-36](), [.github/workflows/python-publish.yml:34-36]()

---

## Code Quality Checks

### Black Code Formatter

FinMind enforces consistent code formatting using Black with a line length limit of 80 characters. The lint job validates formatting on every pull request.

**Configuration:**
- Black Version: `24.8.0` (pinned for consistency)
- Line Length: 80 characters
- Checked Paths: `FinMind` and `tests` directories

**Validation Command:**
```bash
black -l 80 --check FinMind tests
```

The `--check` flag makes Black return a non-zero exit code if any files would be reformatted, failing the CI job and preventing merge.

### Local Formatting

Developers can format code locally using the Makefile target [Makefile:31-32]():

```bash
make format
```

This runs:
```bash
black -l 80 FinMind tests
```

To check formatting without modifying files [Makefile:34-35]():

```bash
make format-check
```

**Sources:** [.github/workflows/python-package.yml:48-54](), [Makefile:31-35]()

---

## Local Development Commands

The `Makefile` provides convenience commands for CI-related tasks during local development:

### Testing and Coverage

```bash
# Format code (must pass before commit)
make format

# Check formatting without modifying files
make format-check
```

### Package Building

```bash
# Generate requirements.txt from Pipfile.lock
make req

# Build wheel package locally
make linux-wheel
```

### Manual Release Process

For manual releases (alternative to automated pipeline):

```bash
# Install build tools
make install-python-evn

# Build source distribution
make build-dist

# Upload to PyPI (requires credentials)
make upload-pypi
```

The `build-dist` target uses the `CI_COMMIT_TAG` environment variable to set the version [Makefile:19-20]():

```bash
CI_COMMIT_TAG=${CI_COMMIT_TAG} python3 setup.py sdist
```

**Sources:** [Makefile:1-39]()

---

## Deployment Badges and Status

The README displays CI/CD status badges that link to workflow results:

| Badge | Purpose | Source |
|-------|---------|--------|
| Travis CI | Legacy build status (historical) | [README.md:6]() |
| License | Apache 2.0 licensing | [README.md:7]() |
| Documentation | ReadTheDocs build status | [README.md:8]() |
| PyPI Version | Latest published version | [README.md:10]() |

These badges provide quick visibility into the project's build health and current version.

**Sources:** [README.md:6-11]()

---

## Summary: CI/CD Flow

```mermaid
graph TB
    DEV["Developer"] -->|commits| BRANCH["Feature Branch"]
    BRANCH -->|opens| PR["Pull Request"]
    
    PR -->|triggers| BUILD["Matrix Test Job<br/>Python 3.7-3.10<br/>pytest with coverage"]
    PR -->|triggers| LINT["Lint Job<br/>Python 3.8<br/>black --check"]
    PR -->|triggers| WHEEL["Wheel Build Test<br/>Python 3.7<br/>pip wheel"]
    
    BUILD --> PASS{All Pass?}
    LINT --> PASS
    WHEEL --> PASS
    
    PASS -->|yes| MERGE["Merge to Master"]
    PASS -->|no| FIX["Fix Issues"]
    FIX --> BRANCH
    
    MERGE --> MAIN["Master Branch"]
    
    DEV -->|git tag v1.2.3| TAG["Git Tag"]
    TAG -->|git push --tags| PUBLISH["Publish Workflow<br/>Python 3.7"]
    
    PUBLISH --> EXTRACT["Extract CI_COMMIT_TAG"]
    EXTRACT --> BUILD_PKG["Build Wheel<br/>with version"]
    BUILD_PKG --> TWINE["twine upload<br/>to PyPI"]
    TWINE --> PYPI["PyPI Registry<br/>pip install FinMind"]
```

This automated pipeline ensures:
1. **Quality Gates** - All code passes tests and formatting before merge
2. **Broad Compatibility** - Matrix testing validates Python 3.7-3.10 support
3. **Build Verification** - Wheel building is tested on every PR
4. **Automated Releases** - Tags trigger automatic PyPI publishing
5. **Version Management** - Git tags define package versions

**Sources:** [.github/workflows/python-package.yml:1-54](), [.github/workflows/test-wheel.yml:1-32](), [.github/workflows/python-publish.yml:1-40]()

---

# Page: Project Structure and Conventions

# Project Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FinMind/__init__.py](FinMind/__init__.py)
- [FinMind/utility/__init__.py](FinMind/utility/__init__.py)
- [LICENSE](LICENSE)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document describes the codebase organization, module structure, dependency management, and development conventions used in the FinMind project. It covers the physical layout of source files, the responsibilities of each package/module, and configuration file purposes.

For information about setting up a local development environment, see [Development Setup](#5.1). For details on the CI/CD pipeline and testing infrastructure, see [CI/CD and Testing](#5.2). For the package build and distribution process, see [Package Distribution](#5.4).

---

## Package Directory Structure

The FinMind codebase follows a standard Python package layout with the main source code organized under the `FinMind/` directory and supporting configuration files at the repository root.

### Root-Level Files

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "Source Code"
        FINMIND["FinMind/<br/>(package directory)"]
    end
    
    subgraph "Dependency Management"
        PIPFILE["Pipfile<br/>pipenv dependencies"]
        PIPLOCK["Pipfile.lock<br/>locked versions"]
        REQTXT["requirements.txt<br/>pip dependencies"]
    end
    
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>build system"]
        SETUP["setup.py<br/>package metadata"]
    end
    
    subgraph "Version Control"
        GITIGNORE[".gitignore<br/>VCS exclusions"]
        LICENSE["LICENSE<br/>Apache 2.0"]
    end
    
    subgraph "CI/CD"
        GITHUB[".github/<br/>workflows/"]
    end
    
    ROOT --> FINMIND
    ROOT --> PIPFILE
    ROOT --> PIPLOCK
    ROOT --> REQTXT
    ROOT --> PYPROJECT
    ROOT --> SETUP
    ROOT --> GITIGNORE
    ROOT --> LICENSE
    ROOT --> GITHUB
```

**Sources:** [Pipfile:1-32](), [requirements.txt:1-18](), [.gitignore:1-111](), [LICENSE:1-202](), [pyproject.toml:1-3]()

### FinMind Package Structure

The `FinMind/` directory contains the main package code organized into functional modules:

```mermaid
graph TB
    FINMIND["FinMind/__init__.py"]
    
    subgraph "Data Access Layer"
        DATA["data/<br/>DataLoader, FinMindApi<br/>DataSubscriber"]
    end
    
    subgraph "Business Logic"
        STRAT["strategies/<br/>BackTest, Trader<br/>Strategy implementations"]
    end
    
    subgraph "Visualization"
        PLOT["plotting/<br/>kline, line, bar, pie<br/>pyecharts integration"]
    end
    
    subgraph "Data Definition"
        SCHEMA["schema/<br/>Dataset enum<br/>Pydantic schemas"]
    end
    
    subgraph "Web Scraping"
        CRAWLER["crawler/<br/>GovernmentBonds<br/>Commodities"]
    end
    
    subgraph "Utilities"
        UTILITY["utility/<br/>Helper functions"]
    end
    
    subgraph "Version Info"
        VERSION["_version.py<br/>__version__"]
    end
    
    FINMIND --> DATA
    FINMIND --> STRAT
    FINMIND --> PLOT
    FINMIND --> SCHEMA
    FINMIND --> CRAWLER
    FINMIND --> UTILITY
    FINMIND --> VERSION
```

The main package initialization file imports the primary modules for public API exposure:

[FinMind/__init__.py:1-3]()

**Sources:** [FinMind/__init__.py:1-3](), [FinMind/utility/__init__.py:1]()

---

## Core Module Organization

### Module Responsibilities

Each module within the `FinMind/` package serves a specific purpose in the system architecture:

| Module | Primary Classes/Functions | Responsibility |
|--------|--------------------------|----------------|
| `data` | `DataLoader`, `FinMindApi`, `DataSubscriber` | API client for fetching financial data, WebSocket streaming |
| `strategies` | `BackTest`, `Trader`, `Strategy`, `Bias`, `MACD`, `KD` | Backtesting engine, portfolio management, strategy implementations |
| `plotting` | `kline()`, `line()`, `bar()`, `pie()` | Data visualization using pyecharts |
| `schema` | `Dataset`, `Labels`, `Series`, Pydantic models | Data validation and type definitions |
| `crawler` | `TaiwanGovernmentBondsSpider`, `CommodityCrawler` | Web scraping for supplementary data sources |
| `utility` | Helper functions | Common utilities shared across modules |

### Import Dependencies Between Modules

```mermaid
graph LR
    INIT["FinMind/__init__.py"]
    DATA["FinMind.data"]
    STRAT["FinMind.strategies"]
    PLOT["FinMind.plotting"]
    SCHEMA["FinMind.schema"]
    CRAWLER["FinMind.crawler"]
    
    INIT -->|"imports"| DATA
    INIT -->|"imports"| STRAT
    INIT -->|"imports"| SCHEMA
    INIT -->|"imports"| CRAWLER
    
    STRAT -->|"uses"| DATA
    PLOT -->|"uses"| SCHEMA
    DATA -->|"uses"| SCHEMA
```

The package exposes its main components through the `__init__.py` file, which imports the four primary modules: `strategies`, `crawler`, `data`, and `schema`.

**Sources:** [FinMind/__init__.py:1-3]()

---

## Dependency Management

FinMind uses dual dependency management systems to accommodate different user preferences and workflows.

### Pipfile (pipenv)

The `Pipfile` defines dependencies using the pipenv tool, which is the recommended approach for development. Dependencies are organized into two groups:

**Production Dependencies** (`[packages]`):

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pandas` | `>=1.1.5, <2.0.0` | DataFrame operations |
| `numpy` | `>=1.19.5, <2.0.0` | Numerical computing |
| `requests` | `>=2.23.0, <3.0.0` | HTTP client for API calls |
| `pydantic` | `>=1.6.1, <2.0.0` | Data validation |
| `ta` | `~=0.5.25, <1.0.0` | Technical analysis indicators |
| `lxml` | `>=4.6.3, <5.0.0` | XML/HTML parsing |
| `pyecharts` | `>=1.9.0, <2.0.0` | Chart generation |
| `aiohttp` | `>=3.7.4.post0, <4.0.0` | Async HTTP client |
| `loguru` | `>=0.5.3, <1.0.0` | Logging |
| `flask` | `>=2.0.2, <3.0.0` | Web server (if used) |

[Pipfile:6-22]()

**Development Dependencies** (`[dev-packages]`):

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | `==6.2.5` | Testing framework |
| `pytest-mock` | `==3.6.1` | Mocking support |
| `pytest-cov` | `==3.0.0` | Coverage reporting |
| `black` | `==24.8.0` | Code formatting |

[Pipfile:24-28]()

The `Pipfile` also specifies the Python version requirement:

[Pipfile:30-31]()

**Sources:** [Pipfile:1-32]()

### Pipfile.lock

The `Pipfile.lock` file is automatically generated by pipenv and contains exact dependency versions with cryptographic hashes for reproducible builds. This ensures that all developers and CI/CD environments use identical dependency versions.

Key metadata in the lock file:

[Pipfile.lock:2-16]()

The lock file contains hundreds of transitive dependencies with exact versions and SHA256 hashes for security verification.

**Sources:** [Pipfile.lock:1-50]()

### requirements.txt

For users who prefer pip over pipenv, a `requirements.txt` file is maintained with simplified version constraints:

[requirements.txt:1-18]()

This file specifies minimum versions without upper bounds for most packages (except `ta` which uses `~=` for compatibility pinning).

**Sources:** [requirements.txt:1-18]()

### Dependency Management Workflow

```mermaid
graph TB
    DEV["Developer"]
    PIPFILE["Pipfile"]
    PIPLOCK["Pipfile.lock"]
    REQTXT["requirements.txt"]
    
    subgraph "Development Installation"
        PIPENV["pipenv install"]
        PIPENVDEV["pipenv install --dev"]
    end
    
    subgraph "User Installation"
        PIP["pip install FinMind"]
        PIPREQ["pip install -r requirements.txt"]
    end
    
    subgraph "CI/CD"
        CI["GitHub Actions"]
    end
    
    DEV -->|"modifies"| PIPFILE
    PIPFILE -->|"pipenv lock"| PIPLOCK
    PIPFILE -.->|"manually sync"| REQTXT
    
    PIPFILE --> PIPENV
    PIPFILE --> PIPENVDEV
    REQTXT --> PIPREQ
    
    CI -->|"uses"| PIPFILE
    CI -->|"uses"| PIPLOCK
```

**Sources:** [Pipfile:1-32](), [Pipfile.lock:1-50](), [requirements.txt:1-18]()

---

## Configuration Files

### pyproject.toml

The `pyproject.toml` file defines the build system configuration according to PEP 518:

[pyproject.toml:1-3]()

This minimal configuration specifies that the package uses `setuptools` as the build backend with the legacy interface, which delegates to `setup.py` for package metadata.

**Sources:** [pyproject.toml:1-3]()

### setup.py

While not included in the provided files, the presence of `pyproject.toml` with `setuptools.build_meta:__legacy__` indicates that a `setup.py` file exists at the repository root. This file contains:

- Package metadata (name, version, description, author)
- Entry points and console scripts
- Package discovery configuration
- Long description from README

The version is typically extracted from the `CI_COMMIT_TAG` environment variable during the build process, as referenced in the CI/CD documentation ([CI/CD and Testing](#5.2)).

---

## Version Control Patterns

### .gitignore Configuration

The `.gitignore` file follows standard Python project conventions, excluding:

**Build Artifacts:**
```
build/
dist/
*.egg-info/
__pycache__/
*.py[cod]
```
[.gitignore:10-26]()

**Testing and Coverage:**
```
.pytest_cache/
.coverage
htmlcov/
```
[.gitignore:48](), [.gitignore:40-41]()

**Virtual Environments:**
```
.env
.venv
env/
venv/
ENV/
```
[.gitignore:84-91]()

**IDE-Specific Files:**
```
.vscode
.idea*
.spyderproject
```
[.gitignore:94](), [.gitignore:110](), [.gitignore:97]()

**Sources:** [.gitignore:1-111]()

### Version Tracking

The package version is stored in `FinMind/_version.py` and imported in the main `__init__.py`:

[FinMind/__init__.py:2]()

During the release process, the version is automatically determined from Git tags by the CI/CD system using the `CI_COMMIT_TAG` environment variable.

**Sources:** [FinMind/__init__.py:2]()

---

## Naming Conventions and Code Style

### Code Formatting

The project uses `black` for automatic code formatting with a line length of 80 characters:

```bash
black -l 80 FinMind/
```

This is enforced in CI/CD through a dedicated lint job that runs `black --check` to ensure all code is properly formatted before merging.

**Sources:** [Pipfile:28]()

### Module and Class Naming

From the package imports, the codebase follows Python naming conventions:

- **Packages/Modules:** Lowercase (e.g., `data`, `strategies`, `plotting`, `schema`, `crawler`)
- **Classes:** PascalCase (e.g., `DataLoader`, `FinMindApi`, `BackTest`, `Trader`, `Strategy`)
- **Functions:** snake_case (e.g., `taiwan_stock_daily()`, `create_trade_sign()`)
- **Constants:** UPPER_SNAKE_CASE (e.g., Dataset enum values)

**Sources:** [FinMind/__init__.py:1-3]()

---

## Licensing

The project is licensed under the Apache License 2.0, which allows:

- Commercial use
- Modification
- Distribution
- Patent use
- Private use

With requirements for:
- License and copyright notice inclusion
- State changes documentation

The full license text is available in the `LICENSE` file at the repository root.

**Sources:** [LICENSE:1-202]()

---

## Package Installation Modes

### Editable Development Installation

For local development, the package is installed in editable mode through pipenv:

[Pipfile:19]()

This allows developers to modify source files and see changes immediately without reinstalling.

### User Installation

End users install the package from PyPI:

```bash
pip install FinMind
```

This fetches the pre-built wheel distributed through the CI/CD pipeline, as described in [Package Distribution](#5.4).

**Sources:** [Pipfile:19]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)

</details>



This document explains the build and distribution process for the FinMind Python package, including package configuration, versioning, wheel building, and publishing to PyPI. For information about the CI/CD pipeline that automates these processes, see [CI/CD and Testing](#5.2). For details on project structure and dependencies, see [Project Structure and Conventions](#5.3).

## Overview

FinMind is distributed as a Python package available on PyPI, allowing users to install it via `pip install FinMind`. The distribution infrastructure automates version management, package building, and PyPI publication through a combination of `setup.py` configuration, Makefile targets, and GitHub Actions workflows.

---

## Package Configuration

The package is configured through `setup.py`, which defines metadata, dependencies, and build parameters.

**Package Metadata Configuration**

```mermaid
graph TB
    subgraph "setup.py Configuration"
        ENV[Environment Variables]
        SETUPPY[setup.py]
        REQTXT[requirements.txt]
        README[README.md]
        
        ENV -->|CI_COMMIT_TAG| VERSION[_version variable]
        VERSION -->|sets| SETUPPY
        REQTXT -->|_process_requirements| DEPS[install_requires]
        README -->|long_description| SETUPPY
        DEPS -->|included in| SETUPPY
        
        SETUPPY -->|defines| META[Package Metadata]
        META -->|name| PKG_NAME["'finmind'"]
        META -->|version| PKG_VER[from CI_COMMIT_TAG]
        META -->|description| DESC["'financial mining'"]
        META -->|author| AUTH["'linsam'"]
        META -->|packages| PKGS[find_packages]
    end
    
    SETUPPY -->|builds| DIST[Distribution Package]
```

**Sources:** [setup.py:1-52]()

The core package configuration is defined in `setup.py` with the following key components:

| Configuration Item | Value/Source | Description |
|-------------------|--------------|-------------|
| `name` | `"finmind"` | Package name on PyPI |
| `version` | `CI_COMMIT_TAG` env variable | Extracted from Git tags |
| `description` | `"financial mining"` | Short package description |
| `long_description` | `README.md` contents | Full documentation |
| `long_description_content_type` | `"text/markdown"` | README format |
| `author` | `"linsam"` | Package author |
| `author_email` | `"finmind.tw@gmail.com"` | Contact email |
| `url` | `"https://github.com/FinMind"` | Project homepage |
| `packages` | `find_packages(exclude=["*tests*"])` | Auto-discovered packages |
| `install_requires` | From `requirements.txt` | Runtime dependencies |

**Sources:** [setup.py:28-52]()

### Dependency Processing

The `_process_requirements()` function at [setup.py:14-25]() reads dependencies from `requirements.txt` and handles special cases like git+ssh packages. Standard packages are added to `install_requires`, while git repositories are installed directly via `pip install`.

**Sources:** [setup.py:14-25]()

---

## Version Management

**Version Assignment Flow**

```mermaid
graph LR
    subgraph "Version Source"
        TAG[Git Tag Push]
        ENV[CI Environment]
    end
    
    subgraph "setup.py Processing"
        GETENV["os.environ.get('CI_COMMIT_TAG')"]
        FALLBACK["Default: '0.0.1.dev2'"]
        VERSION[_version variable]
    end
    
    subgraph "Build Artifacts"
        WHEEL[Package Wheel]
        PYPI[PyPI Release]
    end
    
    TAG -->|sets| ENV
    ENV -->|CI_COMMIT_TAG| GETENV
    GETENV -->|if present| VERSION
    GETENV -->|if absent| FALLBACK
    FALLBACK -->|dev version| VERSION
    VERSION -->|embedded in| WHEEL
    WHEEL -->|uploaded to| PYPI
```

**Sources:** [setup.py:6-7](), [Makefile:20]()

Version management is handled through the `CI_COMMIT_TAG` environment variable:

```python
_version = os.environ.get("CI_COMMIT_TAG", "0.0.1.dev2")
```

**Version Assignment Logic:**

1. **Production Release:** When a Git tag is pushed, CI sets `CI_COMMIT_TAG` to the tag name (e.g., `"1.2.3"`)
2. **Development Build:** Without a tag, defaults to `"0.0.1.dev2"` for local development
3. **Build-time Injection:** The Makefile `build-dist` target passes the tag via environment variable

**Sources:** [setup.py:6-7](), [Makefile:20]()

---

## Build Process

**Package Build Pipeline**

```mermaid
graph TB
    subgraph "Source Files"
        SRC[Python Source Code]
        SETUP[setup.py]
        REQ[requirements.txt]
        README_SRC[README.md]
    end
    
    subgraph "Makefile Targets"
        INSTALL["install-python-evn<br/>installs setuptools, twine"]
        BUILD["build-dist<br/>python3 setup.py sdist"]
        WHEEL["linux-wheel<br/>pip wheel ./ -w wheelhouse/"]
    end
    
    subgraph "Build Artifacts"
        SDIST[Source Distribution<br/>dist/*.tar.gz]
        WHEEL_FILE[Wheel Distribution<br/>wheelhouse/*.whl]
    end
    
    subgraph "Publishing"
        UPLOAD["upload-pypi<br/>twine upload"]
        PYPI_REPO[PyPI Repository]
    end
    
    SRC --> SETUP
    REQ --> SETUP
    README_SRC --> SETUP
    
    INSTALL --> BUILD
    SETUP --> BUILD
    BUILD --> SDIST
    
    SETUP --> WHEEL
    WHEEL --> WHEEL_FILE
    
    SDIST --> UPLOAD
    UPLOAD --> PYPI_REPO
```

**Sources:** [Makefile:13-29]()

### Build Targets

The build process is orchestrated through Makefile targets:

| Target | Command | Purpose |
|--------|---------|---------|
| `install-python-evn` | Installs `python3-pip`, `setuptools`, `twine` | Sets up build environment |
| `build-dist` | `CI_COMMIT_TAG=${CI_COMMIT_TAG} python3 setup.py sdist` | Creates source distribution |
| `linux-wheel` | `pip wheel ./ -w wheelhouse/` | Builds wheel distribution |
| `upload-pypi` | `twine upload -u ${TWINE_USERNAME} -p ${TWINE_PASSWORD} dist/*` | Publishes to PyPI |

**Sources:** [Makefile:13-23](), [Makefile:28-29]()

### Build Environment Setup

The `install-python-evn` target at [Makefile:13-17]() prepares the build environment:

```makefile
install-python-evn:
	sudo apt-get update && \
	sudo apt-get install python3-pip -y && \
	pip3 install setuptools && \
	pip3 install twine
```

This ensures the necessary tools (`setuptools` for building, `twine` for uploading) are available.

**Sources:** [Makefile:13-17]()

### Source Distribution

The `build-dist` target at [Makefile:19-20]() creates a source distribution (`.tar.gz`):

```makefile
build-dist:
	CI_COMMIT_TAG=${CI_COMMIT_TAG} python3 setup.py sdist
```

This generates a compressed archive in the `dist/` directory containing the package source code.

**Sources:** [Makefile:19-20]()

### Wheel Building

The `linux-wheel` target at [Makefile:28-29]() creates a wheel distribution (`.whl`):

```makefile
linux-wheel:
	pip wheel ./ -w wheelhouse/
```

Wheels are binary distributions that install faster than source distributions and are the preferred format for Python package distribution.

**Sources:** [Makefile:28-29]()

---

## Publishing to PyPI

**PyPI Upload Process**

```mermaid
graph TB
    subgraph "Prerequisites"
        TAG[Git Tag<br/>e.g., v1.2.3]
        CREDS[Credentials]
        CREDS -->|environment vars| USERNAME[TWINE_USERNAME]
        CREDS -->|environment vars| PASSWORD[TWINE_PASSWORD]
    end
    
    subgraph "Build Artifacts"
        DIST[dist/ directory]
        DIST -->|contains| TARBALL[*.tar.gz]
        DIST -->|contains| WHEEL[*.whl]
    end
    
    subgraph "Upload Command"
        TWINE["twine upload<br/>-u ${TWINE_USERNAME}<br/>-p ${TWINE_PASSWORD}<br/>dist/*"]
    end
    
    subgraph "PyPI"
        REPO[PyPI Repository<br/>pypi.org]
        PACKAGE[finmind package]
        VERSION_ENTRY[Version Entry<br/>e.g., 1.2.3]
    end
    
    TAG -->|triggers| BUILD[Build Process]
    BUILD -->|creates| DIST
    
    USERNAME --> TWINE
    PASSWORD --> TWINE
    TARBALL --> TWINE
    WHEEL --> TWINE
    
    TWINE -->|uploads| REPO
    REPO -->|creates| VERSION_ENTRY
    VERSION_ENTRY -->|part of| PACKAGE
```

**Sources:** [Makefile:22-23]()

### Upload Target

The `upload-pypi` target at [Makefile:22-23]() handles PyPI publication:

```makefile
upload-pypi:
	twine upload -u ${TWINE_USERNAME} -p ${TWINE_PASSWORD} dist/*
```

**Upload Process:**

1. **Authentication:** Uses `TWINE_USERNAME` and `TWINE_PASSWORD` environment variables (typically set in CI)
2. **Package Selection:** Uploads all files from the `dist/` directory
3. **Publication:** `twine` handles the HTTP upload to PyPI's API
4. **Availability:** Once uploaded, the package becomes installable via `pip install FinMind`

**Sources:** [Makefile:22-23]()

### GitHub Actions Integration

The CI/CD pipeline (referenced in Diagram 5 from the overview) automates the publishing process:

1. Developer pushes a Git tag (e.g., `v1.2.3`)
2. GitHub Actions workflow triggers the `Publish` job
3. Job extracts version from `CI_COMMIT_TAG`
4. Runs `build-dist` to create distributions
5. Runs `upload-pypi` to publish to PyPI

**Sources:** Based on system overview context

---

## License and Legal

**License Structure**

| Component | Value | Location |
|-----------|-------|----------|
| License Type | Apache License 2.0 | [LICENSE:1-2]() |
| Copyright Holder | Project contributors | [LICENSE:189]() |
| Permissions | Reproduction, distribution, modification | [LICENSE:66-71]() |
| Conditions | License inclusion, state changes, retain notices | [LICENSE:92-104]() |
| Limitations | No warranty, limited liability | [LICENSE:143-163]() |

**Sources:** [LICENSE:1-201]()

### License Declaration

The package declares its Apache 2.0 license in multiple locations:

1. **LICENSE File:** Full license text at [LICENSE:1-201]()
2. **README.md:** License badge and link at [README.md:7](), user notice at [README.md:69-73]()
3. **Package Metadata:** Referenced in `setup.py` configuration

The Apache 2.0 license allows:
- **Commercial use:** The package can be used in commercial projects
- **Modification:** Users can modify the source code
- **Distribution:** Users can distribute the original or modified versions
- **Patent use:** Grants patent rights from contributors

**Sources:** [LICENSE:1-201](), [README.md:7](), [README.md:69-73]()

### User Notice

The README includes an important disclaimer at [README.md:73]():

> "本專案提供的所有內容均用於教育、非商業用途。資料僅供參考，使用者依本資料交易發生交易損失需自行負責，本專案不對資料內容錯誤、更新延誤或傳輸中斷負任何責任。"

This states the project is for educational, non-commercial purposes, and users are responsible for trading losses.

**Sources:** [README.md:73]()

---

## Distribution Channels

**Package Distribution Overview**

```mermaid
graph LR
    subgraph "Build Output"
        DIST[Distribution Artifacts]
    end
    
    subgraph "Primary Channel"
        PYPI[PyPI<br/>pypi.org/project/finmind]
        PIP["pip install FinMind"]
    end
    
    subgraph "Secondary Channels"
        GH_RELEASE[GitHub Releases<br/>github.com/FinMind/FinMind/releases]
        GH_PAGES[GitHub Pages<br/>finmind.github.io]
    end
    
    subgraph "Users"
        DEV[Developers]
        ANALYST[Data Analysts]
    end
    
    DIST -->|twine upload| PYPI
    DIST -->|manual upload| GH_RELEASE
    
    PYPI -->|pip install| DEV
    PYPI -->|pip install| ANALYST
    GH_RELEASE -->|download| DEV
    GH_PAGES -->|documentation| DEV
    GH_PAGES -->|documentation| ANALYST
```

**Sources:** [README.md:10](), [setup.py:48-51]()

### PyPI (Primary)

The primary distribution channel is the Python Package Index (PyPI):

- **Package Name:** `finmind` (lowercase, as specified in [setup.py:29]())
- **Installation Command:** `pip install FinMind`
- **Badge Display:** PyPI version badge shown in README at [README.md:10]()
- **Project URLs:** Documentation and source links defined at [setup.py:48-51]()

**Sources:** [setup.py:29](), [README.md:10](), [setup.py:48-51]()

### GitHub Releases (Secondary)

Git tags trigger GitHub Releases creation:

- **Tag Format:** Version numbers (e.g., `v1.2.3`)
- **Creation:** Automated via Makefile's `deploy-github-page` target at [Makefile:1-10]()
- **Contents:** Source archives and potentially wheel files

**Sources:** [Makefile:9-10]()

### GitHub Pages (Documentation)

Documentation is hosted at `finmind.github.io`:

- **Source:** GitHub repository at `https://github.com/FinMind/FinMind`
- **Link:** Documented in [setup.py:49]() and [README.md:30]()
- **Purpose:** User guides, API documentation, and examples

**Sources:** [setup.py:49](), [README.md:30]()

---

## Package Exclusions

The build process explicitly excludes certain directories and files:

**Version Control Exclusions**

The `.gitignore` file at [.gitignore:1-111]() defines patterns for files that should not be version controlled:

| Category | Patterns | Purpose |
|----------|----------|---------|
| Build artifacts | `build/`, `dist/`, `*.egg-info/` | Exclude generated files |
| Python bytecode | `__pycache__/`, `*.pyc` | Exclude compiled Python |
| Virtual environments | `venv/`, `env/`, `.venv/` | Exclude local environments |
| IDE settings | `.vscode`, `.idea*` | Exclude editor configurations |
| Test artifacts | `.pytest_cache/`, `.coverage` | Exclude test outputs |

**Sources:** [.gitignore:9-26](), [.gitignore:84-91]()

**Package Exclusions**

The `find_packages()` call at [setup.py:45]() excludes test directories:

```python
packages=find_packages(exclude=["*tests*"])
```

This ensures test code is not included in the distributed package, reducing package size.

**Sources:** [setup.py:45]()

---

## Summary

The FinMind package distribution system implements a streamlined workflow:

1. **Version Management:** Git tags drive version assignment via `CI_COMMIT_TAG`
2. **Build Configuration:** `setup.py` centralizes package metadata and dependencies
3. **Build Automation:** Makefile targets orchestrate environment setup, building, and publishing
4. **Distribution:** PyPI serves as the primary channel with GitHub as secondary
5. **Licensing:** Apache 2.0 license permits broad usage with appropriate notices

This architecture enables users to install FinMind with a simple `pip install FinMind` command while maintaining automated, reproducible releases.

**Sources:** [setup.py:1-52](), [Makefile:1-39](), [README.md:27]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/README.md](example/README.md)
- [example/backtest.md](example/backtest.md)

</details>



This document provides an overview of practical examples demonstrating common FinMind usage patterns. Examples are organized into two main categories: backtesting workflows and data analysis workflows. Each example demonstrates specific features using real code patterns from the FinMind ecosystem.

For step-by-step backtest tutorials with detailed explanations, see [Backtesting Walkthrough](#6.1). For data analysis and visualization examples, see [Data Analysis Examples](#6.2). For setting up a development environment to run these examples, see [Development Setup](#5.1).

## Example Organization

The example documentation is located in the `example/` directory and consists of tutorial markdown files demonstrating different FinMind capabilities. The examples cover the full workflow from data retrieval through strategy implementation to result interpretation.

```mermaid
graph TD
    subgraph "Example Documentation Structure"
        README["example/README.md<br/>Index of Tutorials"]
        BT["example/backtest.md<br/>Backtest Examples<br/>策略回測範例"]
        RT["example/real_time_data_subscription.md<br/>Real-time Subscription"]
    end
    
    subgraph "Core Components Demonstrated"
        DL["DataLoader<br/>Data Retrieval"]
        BTE["strategies.BackTest<br/>Simulation Engine"]
        STRAT["Strategy Classes<br/>KdCrossOver, custom"]
        SUB["DataSubscriber<br/>WebSocket Streaming"]
    end
    
    subgraph "Example Workflows"
        WF1["Pre-built Strategy<br/>Backtest"]
        WF2["Custom Strategy<br/>Backtest"]
        WF3["Real-time Data<br/>Streaming"]
    end
    
    README -->|links to| BT
    README -->|links to| RT
    
    BT -->|demonstrates| WF1
    BT -->|demonstrates| WF2
    RT -->|demonstrates| WF3
    
    WF1 -->|uses| DL
    WF1 -->|uses| BTE
    WF1 -->|uses| STRAT
    
    WF2 -->|uses| DL
    WF2 -->|uses| BTE
    WF2 -->|uses| STRAT
    
    WF3 -->|uses| SUB
```

**Diagram: Example Documentation Structure and Component Relationships**

The examples demonstrate three primary workflows: using pre-built strategies for backtesting, creating custom strategies, and subscribing to real-time data streams. Each workflow exercises different parts of the FinMind system.

Sources: [example/README.md:1-4](), [example/backtest.md:1-20]()

## Example Categories

### Backtesting Examples

The backtesting examples demonstrate how to simulate trading strategies against historical data using the `strategies.BackTest` engine. These examples cover both pre-built strategies and custom strategy implementations.

| Example Type | Description | Key Components | File Reference |
|-------------|-------------|----------------|----------------|
| Pre-built Strategy | Use existing strategies like `KdCrossOver`, `Bias`, `MacdCrossOver` | `strategies.BackTest`, `DataLoader` | [example/backtest.md:24-57]() |
| Custom Strategy | Implement custom logic by inheriting `Strategy` base class | `Strategy.create_trade_sign()`, signal generation | [example/backtest.md:59-112]() |

**Pre-built Strategy Pattern:**
```python
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
bt.add_strategy(strategies.KdCrossOver)
bt.simulate()
```

**Custom Strategy Pattern:**
```python
from FinMind.strategies.base import Strategy

class customer_strategy(Strategy):
    buy_freq_day = 30
    
    def create_trade_sign(self, stock_price: pd.DataFrame) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price
```

Sources: [example/backtest.md:26-112]()

### Real-time Data Examples

The real-time examples demonstrate WebSocket subscription patterns for streaming tick data, bid/ask spreads, and order book updates. These examples use the `DataSubscriber` class for asynchronous data reception.

| Data Type | Stream Endpoint | Callback Pattern |
|-----------|----------------|------------------|
| Stock Tick | `stock_tick` | Process individual trades |
| Stock Bid/Ask | `stock_bid_ask` | Track best bid/offer |
| Futures Tick | `futures_tick` | Futures trade flow |
| Options Tick | `options_tick` | Options activity |

Sources: [example/README.md:4]()

## Common Usage Patterns

### Data Loading Pattern

All examples follow a consistent data loading pattern using the `DataLoader` class:

```mermaid
graph LR
    subgraph "Data Loading Workflow"
        INIT["DataLoader()<br/>Initialize"]
        TOKEN["Optional:<br/>api_token parameter"]
        METHOD["Call dataset method<br/>taiwan_stock_daily()"]
        DF["Returns:<br/>pandas.DataFrame"]
    end
    
    INIT --> TOKEN
    TOKEN --> METHOD
    METHOD --> DF
```

**Diagram: Standard Data Loading Pattern**

The `DataLoader` is instantiated once and reused across multiple data retrieval calls. An optional API token increases rate limits from 300 to 600 requests per hour.

Sources: [example/backtest.md:28-30](), [example/backtest.md:84]()

### Signal Generation Pattern

All backtesting examples implement the signal generation pattern where strategies output integer signals that control trading actions:

```mermaid
graph TD
    subgraph "Signal Flow in Backtest"
        PRICE["stock_price DataFrame<br/>OHLCV data"]
        STRATEGY["Strategy.create_trade_sign()<br/>Custom Logic"]
        SIGNAL["signal column<br/>-1, 0, or 1"]
        ACTION["Trader.action<br/>Trade Execution"]
    end
    
    subgraph "Signal Meanings"
        NEG["-1: Sell 1 unit<br/>Execute at open price"]
        ZERO["0: Hold<br/>No action"]
        POS["1: Buy 1 unit<br/>Execute at open price"]
    end
    
    PRICE --> STRATEGY
    STRATEGY --> SIGNAL
    SIGNAL --> ACTION
    
    SIGNAL -.->|"value = -1"| NEG
    SIGNAL -.->|"value = 0"| ZERO
    SIGNAL -.->|"value = 1"| POS
```

**Diagram: Signal Generation and Execution Flow**

The signal value (-1, 0, 1) determines the next day's action. Execution occurs at the opening price of the following trading day. This one-day lag reflects realistic trading conditions where signals are calculated after market close.

Sources: [example/backtest.md:7-11](), [example/backtest.md:61](), [example/backtest.md:77-81]()

### Backtest Results Pattern

All backtests generate four standardized output structures:

```mermaid
graph TB
    subgraph "BackTest Instance"
        BT["bt = strategies.BackTest()"]
        SIM["bt.simulate()"]
    end
    
    subgraph "Output Properties"
        TD["bt.trade_detail<br/>Transaction-level log"]
        CMD["bt.compare_market_detail<br/>Strategy vs TAIEX returns"]
        FS["bt.final_stats<br/>Performance metrics"]
        CMS["bt.compare_market_stats<br/>Annualized comparison"]
    end
    
    subgraph "Metrics in final_stats"
        FPP["FinalProfitPer<br/>Total Return %"]
        ARP["AnnualReturnPer<br/>Annualized Return %"]
        ML["MaxLoss<br/>Maximum Drawdown $"]
        MLP["MaxLossPer<br/>Max Drawdown %"]
    end
    
    BT --> SIM
    SIM --> TD
    SIM --> CMD
    SIM --> FS
    SIM --> CMS
    
    FS --> FPP
    FS --> ARP
    FS --> ML
    FS --> MLP
```

**Diagram: Standard Backtest Output Structure**

Each output serves a specific analysis purpose:
- `trade_detail`: Daily portfolio state including positions and P&L
- `compare_market_detail`: Cumulative returns comparison over time
- `final_stats`: Aggregate performance metrics (Sharpe ratio, drawdowns)
- `compare_market_stats`: Strategy vs benchmark annualized returns

Sources: [example/backtest.md:13-18](), [example/backtest.md:46-56](), [example/backtest.md:101-111]()

## Typical Example Structure

All FinMind examples follow a consistent five-step structure:

| Step | Action | Code Pattern |
|------|--------|--------------|
| 1. Import | Load required modules | `from FinMind import strategies`<br/>`from FinMind.data import DataLoader` |
| 2. Initialize | Create data loader | `data_loader = DataLoader()` |
| 3. Configure | Set up backtest parameters | `bt = strategies.BackTest(stock_id="0056", ...)` |
| 4. Execute | Add strategy and run simulation | `bt.add_strategy(strategies.KdCrossOver)`<br/>`bt.simulate()` |
| 5. Analyze | Extract results | `trade_detail = bt.trade_detail`<br/>`final_stats = bt.final_stats` |

This pattern appears consistently across both pre-built and custom strategy examples, making it easy to adapt examples for different use cases.

Sources: [example/backtest.md:26-44](), [example/backtest.md:66-99]()

## Custom Strategy Requirements

When creating custom strategies, the implementation must satisfy specific interface requirements:

```mermaid
graph TD
    subgraph "Strategy Base Class Contract"
        BASE["Strategy (base class)<br/>FinMind/strategies/base.py"]
        METHOD["create_trade_sign()<br/>Abstract method"]
    end
    
    subgraph "Custom Implementation"
        CUSTOM["class customer_strategy(Strategy)"]
        IMPL["def create_trade_sign(self, stock_price)"]
        SIGNAL["Add 'signal' column to DataFrame"]
    end
    
    subgraph "Signal Requirements"
        INT["Integer values only"]
        RANGE["-1, 0, or 1"]
        ALIGN["Index-aligned with stock_price"]
    end
    
    BASE --> METHOD
    METHOD -.->|"must implement"| IMPL
    CUSTOM --> IMPL
    IMPL --> SIGNAL
    
    SIGNAL --> INT
    SIGNAL --> RANGE
    SIGNAL --> ALIGN
```

**Diagram: Custom Strategy Interface Requirements**

The custom strategy must:
1. Inherit from `Strategy` base class ([FinMind/strategies/base.py]())
2. Implement `create_trade_sign(stock_price: pd.DataFrame) -> pd.DataFrame` method
3. Add a `signal` column to the input DataFrame containing integer values (-1, 0, 1)
4. Return the modified DataFrame with the signal column properly aligned to the index

Sources: [example/backtest.md:59-82]()

## Example Parameter Reference

The following table shows common parameter configurations used across examples:

| Parameter | Type | Example Value | Purpose |
|-----------|------|---------------|---------|
| `stock_id` | str | `"0056"` | Target security identifier |
| `start_date` | str | `"2018-01-01"` | Backtest start date (YYYY-MM-DD) |
| `end_date` | str | `"2019-01-01"` | Backtest end date (YYYY-MM-DD) |
| `trader_fund` | float | `500000.0` | Initial capital in TWD |
| `fee` | float | `0.001425` | Transaction fee rate (0.1425%) |
| `tax` | float | `0.003` | Securities transaction tax (default 0.3%) |
| `data_loader` | DataLoader | `DataLoader()` | Data source instance |

The `fee` parameter of 0.001425 represents Taiwan's standard brokerage commission of 0.1425%. The default `tax` of 0.003 (0.3%) applies to stock sales in Taiwan markets.

Sources: [example/backtest.md:31-38](), [example/backtest.md:85-92]()

## Quick Reference Guide

Use this guide to identify which example to reference for your specific use case:

```mermaid
graph TD
    START["What do you want to do?"]
    
    Q1["Backtest or<br/>Real-time data?"]
    Q2["Pre-built or<br/>Custom strategy?"]
    Q3["What data type?"]
    
    BT_PRE["Use Pre-built Strategy Example<br/>example/backtest.md:24-57"]
    BT_CUS["Use Custom Strategy Example<br/>example/backtest.md:59-112"]
    RT_STOCK["Stock Subscription Example<br/>example/real_time_data_subscription.md"]
    RT_DERIV["Derivatives Subscription Example<br/>example/real_time_data_subscription.md"]
    
    START --> Q1
    Q1 -->|"Backtest"| Q2
    Q1 -->|"Real-time"| Q3
    
    Q2 -->|"Pre-built"| BT_PRE
    Q2 -->|"Custom"| BT_CUS
    
    Q3 -->|"Stock tick/bid_ask"| RT_STOCK
    Q3 -->|"Futures/Options"| RT_DERIV
```

**Diagram: Example Selection Decision Tree**

For comprehensive step-by-step walkthroughs with result interpretation, see [Backtesting Walkthrough](#6.1). For data retrieval, merging, and visualization workflows, see [Data Analysis Examples](#6.2).

Sources: [example/README.md:1-4](), [example/backtest.md:1-4]()

---

# Page: Backtesting Walkthrough

# Backtesting Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/strategies/base.py](FinMind/strategies/base.py)
- [example/README.md](example/README.md)
- [example/backtest.md](example/backtest.md)
- [tests/strategies/test_strategies.py](tests/strategies/test_strategies.py)
- [tests/strategies/test_utils.py](tests/strategies/test_utils.py)

</details>



## Purpose and Scope

This document provides a step-by-step tutorial for performing strategy backtests using FinMind. It demonstrates how to initialize a backtest, define trading strategies (both rule-based and custom), execute simulations, and interpret performance results. For details on the underlying BackTest engine architecture and Trader state machine, see [BackTest Engine](#3.1). For documentation of pre-built strategy implementations, see [Pre-built Strategies](#3.3).

---

## Backtesting Process Overview

The backtesting workflow consists of five stages: initialization, strategy definition, simulation execution, and results analysis. The following diagram illustrates how these components interact:

```mermaid
graph TB
    subgraph "Step 1: Initialize"
        INIT["BackTest()<br/>stock_id, dates<br/>trader_fund, fee"]
        DL["DataLoader<br/>taiwan_stock_daily()<br/>taiwan_stock_dividend()"]
    end
    
    subgraph "Step 2: Define Strategy"
        RULE["Rule-Based Path<br/>add_indicators()<br/>add_buy_rule()<br/>add_sell_rule()"]
        CUSTOM["Custom Path<br/>Inherit Strategy<br/>Implement create_trade_sign()"]
        PRESET["Pre-built Path<br/>strategies.Bias<br/>strategies.KdCrossOver"]
    end
    
    subgraph "Step 3: Run Simulation"
        SIM["simulate()<br/>Iterate trading days<br/>Execute trades"]
    end
    
    subgraph "Step 4: Analyze Results"
        TD["trade_detail<br/>Transaction log<br/>Portfolio evolution"]
        FS["final_stats<br/>Sharpe, Returns<br/>Max Drawdown"]
        CM["compare_market_detail<br/>Strategy vs TAIEX"]
    end
    
    INIT --> DL
    DL --> RULE
    DL --> CUSTOM
    DL --> PRESET
    RULE --> SIM
    CUSTOM --> SIM
    PRESET --> SIM
    SIM --> TD
    SIM --> FS
    SIM --> CM
    
    style INIT fill:#f9f9f9
    style SIM fill:#f9f9f9
    style TD fill:#f9f9f9
```

**Sources:** [FinMind/strategies/base.py:196-242](), [example/backtest.md:1-20]()

---

## Step 1: Initialize BackTest

The `BackTest` class requires five mandatory parameters and automatically loads stock price and dividend data:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `stock_id` | str | Stock identifier (e.g., "0056", "2330") | Required |
| `start_date` | str | Backtest start date (YYYY-MM-DD) | Required |
| `end_date` | str | Backtest end date (YYYY-MM-DD) | Required |
| `trader_fund` | float | Initial capital in TWD | Required |
| `fee` | float | Transaction fee rate | 0.001425 |
| `tax` | float | Trading tax rate (auto-determined by asset type) | Auto |

**Initialization Process:**

```mermaid
sequenceDiagram
    participant User
    participant BackTest
    participant DataLoader
    participant Trader
    
    User->>BackTest: BackTest(stock_id, dates, fund)
    BackTest->>DataLoader: get_data(TaiwanStockPrice)
    DataLoader-->>BackTest: stock_price DataFrame
    BackTest->>DataLoader: get_data(TaiwanStockDividend)
    DataLoader-->>BackTest: dividend DataFrame
    BackTest->>BackTest: __init_base_data()<br/>Merge price + dividends
    BackTest->>Trader: Initialize(fund, fee, tax)
    Trader-->>BackTest: Trader instance
    BackTest-->>User: BackTest instance ready
```

The initialization automatically:
1. Creates a `DataLoader` instance if not provided [FinMind/strategies/base.py:208]()
2. Determines asset type and sets appropriate tax rate [FinMind/strategies/base.py:214-215]()
3. Instantiates a `Trader` to manage portfolio state [FinMind/strategies/base.py:216-223]()
4. Fetches stock price and dividend data [FinMind/strategies/base.py:474-519]()
5. Merges dividend information into price data for simulation [FinMind/strategies/base.py:502-515]()

**Example initialization:**

```python
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)
```

**Sources:** [FinMind/strategies/base.py:196-236](), [example/backtest.md:26-38](), [tests/strategies/test_strategies.py:22-32]()

---

## Step 2A: Define Rule-Based Strategy

Rule-based strategies use technical indicators combined with threshold conditions. This approach requires three method calls: `add_indicators()`, `add_buy_rule()`, and `add_sell_rule()`.

### Indicator Addition

Indicators are added using `IndicatorsInfo` schema objects. Each indicator requires a `name` and optional `formula_value` parameter:

```mermaid
graph LR
    subgraph "Indicators Module"
        IND_MAP["INDICATORS_MAPPING<br/>KD: kd()<br/>BIAS: bias()<br/>MACD: macd()"]
    end
    
    subgraph "BackTest.add_indicators()"
        PARSE["_convert_indicators_schema2dict()<br/>Parse IndicatorsInfo"]
        FORMULA["_add_indicators_formula()<br/>Extract formula_value"]
        EXEC["Execute indicator function"]
    end
    
    subgraph "Output"
        COLS["stock_price columns<br/>+ K, D, RSV<br/>+ BIAS<br/>+ MACD, Signal"]
    end
    
    IND_MAP --> PARSE
    PARSE --> FORMULA
    FORMULA --> EXEC
    EXEC --> COLS
```

**Common indicators and parameters:**

| Indicator | IndicatorsParams | formula_value | Output Columns |
|-----------|------------------|---------------|----------------|
| BIAS | `ma_days` | Single int (e.g., 24) | `BIAS` |
| KD | `k_days` | Single int (e.g., 9) | `K`, `D`, `RSV` |
| MACD | `short_term`, `long_term`, `signal_days` | List [12, 26, 9] | `MACD`, `Signal` |

**Example:** Adding BIAS indicator with 24-day moving average

The indicator calculation flow is shown in [FinMind/strategies/base.py:280-317](). The `formula_value` is mapped to the appropriate parameter name using `IndicatorsParams` enum [FinMind/strategies/base.py:248-262]().

**Sources:** [FinMind/strategies/base.py:280-317](), [tests/strategies/test_strategies.py:333-340]()

### Rule Definition

Buy and sell rules are defined using `AddBuySellRule` schema with three components:

1. **indicators**: Column name from `stock_price` DataFrame (e.g., "BIAS", "K")
2. **more_or_less_than**: Comparison operator (`<`, `>`, `=`, or `Rule` enum)
3. **threshold**: Numeric threshold value

**Rule evaluation logic:**

```mermaid
graph TB
    subgraph "BackTest._create_buy_sign()"
        BR["buy_rule_list<br/>[rule1, rule2, ...]"]
        BS["Create buy_signal_0<br/>buy_signal_1<br/>..."]
        AND["AND Logic<br/>buy_sign = 1 if ALL<br/>buy_signal_i == 1"]
    end
    
    subgraph "BackTest._create_sell_sign()"
        SR["sell_rule_list<br/>[rule1, rule2, ...]"]
        SS["Create sell_signal_0<br/>sell_signal_1<br/>..."]
        AND2["AND Logic<br/>sell_sign = -1 if ALL<br/>sell_signal_i == 1"]
    end
    
    subgraph "BackTest._create_trade_sign()"
        COMBINE["signal = buy_sign + sell_sign<br/>Clamp to [-1, 0, 1]"]
    end
    
    BR --> BS
    BS --> AND
    SR --> SS
    SS --> AND2
    AND --> COMBINE
    AND2 --> COMBINE
```

**Multiple rules are combined with AND logic:** All buy rules must be satisfied for `buy_sign=1`, and all sell rules must be satisfied for `sell_sign=-1` [FinMind/strategies/base.py:405-449]().

**Example:** BIAS strategy with buy threshold -7 and sell threshold 8

```python
from FinMind.schema.indicators import AddBuySellRule, Indicators, IndicatorsInfo
from FinMind.schema.rule import Rule

backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,
            threshold=-7,
        )
    ]
)

backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,
            threshold=8,
        )
    ]
)
```

This creates a signal where `signal=1` when BIAS < -7 (buy), `signal=-1` when BIAS > 8 (sell), and `signal=0` otherwise.

**Sources:** [FinMind/strategies/base.py:330-386](), [FinMind/strategies/base.py:405-460](), [tests/strategies/test_strategies.py:251-340]()

---

## Step 2B: Define Custom Strategy

Custom strategies provide full control over signal generation by inheriting the `Strategy` base class and implementing the `create_trade_sign()` method.

### Strategy Class Structure

```mermaid
classDiagram
    class Strategy {
        +Trader trader
        +str stock_id
        +str start_date
        +str end_date
        +DataLoader data_loader
        +load_strategy_data()
        +create_trade_sign(stock_price) DataFrame
        +trade(signal, trade_price)
    }
    
    class CustomStrategy {
        +load_strategy_data()
        +create_trade_sign(stock_price) DataFrame
    }
    
    class BackTest {
        +add_strategy(strategy)
        +simulate()
    }
    
    Strategy <|-- CustomStrategy
    BackTest --> Strategy : uses
```

### Implementation Requirements

A custom strategy must:
1. Inherit from `Strategy` class [FinMind/strategies/base.py:159-194]()
2. Implement `create_trade_sign(stock_price, additional_dataset_obj)` method
3. Add a `signal` column to the `stock_price` DataFrame with values in {-1, 0, 1}
4. Optionally override `load_strategy_data()` to fetch additional datasets

**Signal value semantics:**
- `signal = 1`: Buy 1 lot (1000 shares) at next day's open price
- `signal = 0`: Hold current position, no action
- `signal = -1`: Sell 1 lot (1000 shares) at next day's open price

### Example: Custom 30-Day Buy Strategy

This strategy demonstrates a simple time-based purchasing pattern:

```python
import pandas as pd
from FinMind.strategies.base import Strategy

class customer_strategy(Strategy):
    '''
    Buy 1 lot every 30 days
    '''
    buy_freq_day = 30

    def create_trade_sign(self, stock_price: pd.DataFrame, 
                         additional_dataset_obj=None) -> pd.DataFrame:
        stock_price["signal"] = (
            stock_price.index % self.buy_freq_day == 0
        ).astype(int)
        return stock_price
```

The strategy is then attached to the `BackTest` instance:

```python
bt.add_strategy(customer_strategy)
```

During simulation, `BackTest` instantiates the strategy with required parameters [FinMind/strategies/base.py:521-532]() and calls `create_trade_sign()` to generate trading signals.

**Sources:** [FinMind/strategies/base.py:159-194](), [example/backtest.md:65-82](), [tests/strategies/test_strategies.py:35-46]()

---

## Step 2C: Use Pre-built Strategies

FinMind provides 10+ pre-built strategies that can be used directly. These strategies are already implemented custom `Strategy` subclasses.

**Available pre-built strategies:**

| Strategy Class | Description | Key Indicators |
|---------------|-------------|----------------|
| `ContinueHolding` | Buy on day 1, hold indefinitely | None |
| `Bias` | Buy when BIAS < -7, sell when > 8 | BIAS(24) |
| `NaiveKd` | Buy when K < 20, sell when K > 80 | KD(9) |
| `KdCrossOver` | Buy on golden cross, sell on death cross | KD(9) |
| `MacdCrossOver` | Buy/sell on MACD-Signal crossovers | MACD |
| `InstitutionalInvestorsFollower` | Follow institutional net buying | Institutional data |

**Example:** Using KdCrossOver strategy

```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    data_loader=data_loader,
)

bt.add_strategy(strategies.KdCrossOver)
```

The strategy can also be passed during initialization:

```python
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    strategy=strategies.KdCrossOver,
    data_loader=data_loader,
)
```

**Sources:** [example/backtest.md:24-57](), [tests/strategies/test_strategies.py:444-479]()

---

## Step 3: Run Simulation

The `simulate()` method executes the backtest by iterating through each trading day and executing trades based on signals.

### Simulation Flow

```mermaid
sequenceDiagram
    participant User
    participant BackTest
    participant Strategy
    participant Trader
    
    User->>BackTest: simulate()
    BackTest->>Strategy: create_trade_sign(stock_price)
    Strategy-->>BackTest: stock_price with signal column
    
    loop For each trading day i
        BackTest->>BackTest: Get signal from day i-1
        BackTest->>BackTest: Get trade_price (open) from day i
        BackTest->>BackTest: __compute_div_income()<br/>Process dividends
        BackTest->>Trader: trade(signal, trade_price)
        
        alt signal > 0
            Trader->>Trader: buy()
        else signal < 0
            Trader->>Trader: sell()
        else signal == 0
            Trader->>Trader: no_action()
        end
        
        Trader->>Trader: __compute_realtime_status()<br/>Update P&L
        Trader-->>BackTest: Updated portfolio state
        BackTest->>BackTest: Append to trade_detail
    end
    
    BackTest->>BackTest: __compute_final_stats()
    BackTest->>BackTest: __compute_compare_market()
    BackTest-->>User: Simulation complete
```

### Simulation Logic Details

1. **Signal Lag:** Signals calculated on day i-1 are executed at day i's open price [FinMind/strategies/base.py:546-550]()
2. **Dividend Processing:** Cash and stock dividends are distributed before trading [FinMind/strategies/base.py:552-555]()
3. **Trade Execution:** The `Trader.trade()` method routes to buy/sell/no_action [FinMind/strategies/base.py:102-108]()
4. **Lot Size:** Trades are executed in 1000-share lots (Taiwan board lot) [FinMind/strategies/base.py:54]()
5. **Fee Calculation:** Minimum fee is TWD 20 per transaction [FinMind/strategies/base.py:66]()

**Example execution:**

```python
bt.simulate()
```

After simulation completes, three result properties become available: `trade_detail`, `final_stats`, and `compare_market_detail`.

**Sources:** [FinMind/strategies/base.py:520-574](), [tests/strategies/test_strategies.py:46-50]()

---

## Step 4: Interpret Results

The backtest generates three output datasets that provide comprehensive performance analysis.

### 4.1 Transaction Log (trade_detail)

The `trade_detail` DataFrame contains a row for each trading day with portfolio state and transaction details:

**Key columns:**

| Column | Type | Description |
|--------|------|-------------|
| `date` | str | Trading date |
| `signal` | int | Trading signal executed (-1, 0, 1) |
| `trade_price` | float | Execution price (open) |
| `hold_volume` | int | Current shares held |
| `hold_cost` | float | Average cost per share |
| `trader_fund` | float | Available cash |
| `UnrealizedProfit` | float | Mark-to-market profit on holdings |
| `RealizedProfit` | float | Cumulative realized profit from closed positions |
| `EverytimeProfit` | float | Total profit (realized + unrealized) |
| `EverytimeTotalProfit` | float | Total portfolio value (fund + profit) |
| `CashEarningsDistribution` | float | Cash dividend received |
| `StockEarningsDistribution` | float | Stock dividend received |

**Access pattern:**

```python
trade_detail = bt.trade_detail
print(trade_detail.head())
```

The DataFrame is validated against the `TradeDetail` schema [FinMind/strategies/base.py:706-713]().

**Sources:** [FinMind/strategies/base.py:706-713](), [tests/strategies/test_strategies.py:56-72]()

### 4.2 Performance Statistics (final_stats)

The `final_stats` Series contains summary performance metrics:

**Metrics:**

| Metric | Description | Calculation |
|--------|-------------|-------------|
| `FinalProfit` | Total profit/loss in TWD | Last day's `EverytimeProfit` |
| `FinalProfitPer` | Total return percentage | `FinalProfit / trader_fund * 100` |
| `MeanProfit` | Average daily profit | `mean(EverytimeProfit)` |
| `MeanProfitPer` | Average return percentage | `MeanProfit / trader_fund * 100` |
| `MaxLoss` | Maximum drawdown in TWD | `min(EverytimeProfit)` |
| `MaxLossPer` | Maximum drawdown percentage | `MaxLoss / trader_fund * 100` |
| `AnnualReturnPer` | Annualized return | Compound annual growth rate |
| `AnnualSharpRatio` | Risk-adjusted return | `mean(returns) / std(returns) * sqrt(252)` |

**Calculation details:**

The annualized return converts period return to annual equivalent [FinMind/strategies/base.py:632-639]():

```
AnnualReturn = (1 + PeriodReturn) ^ (1 / Years) - 1
```

The Sharpe ratio uses daily returns with 252 trading days per year [FinMind/strategies/base.py:640-648]().

**Access pattern:**

```python
final_stats = bt.final_stats
print(f"Annual Return: {final_stats.AnnualReturnPer}%")
print(f"Sharpe Ratio: {final_stats.AnnualSharpRatio}")
```

**Sources:** [FinMind/strategies/base.py:613-649](), [FinMind/strategies/base.py:699-703](), [tests/strategies/test_strategies.py:48-55]()

### 4.3 Market Comparison (compare_market_detail & compare_market_stats)

The market comparison datasets benchmark strategy performance against the TAIEX index:

**compare_market_detail columns:**

| Column | Description |
|--------|-------------|
| `date` | Trading date |
| `EverytimeTotalProfit` | Strategy portfolio value |
| `CumDailyReturn` | Strategy cumulative log return |
| `CumTaiExDailyReturn` | TAIEX cumulative log return |

**compare_market_stats metrics:**

| Metric | Description |
|--------|-------------|
| `AnnualReturnPer` | Strategy annualized return (%) |
| `AnnualTaiexReturnPer` | TAIEX annualized return (%) |

The cumulative returns use log returns for numerical stability [FinMind/strategies/base.py:653-685]():

```
CumLogReturn = sum(log(price_t / price_t-1))
```

**Access pattern:**

```python
compare_market_detail = bt.compare_market_detail
compare_market_stats = bt.compare_market_stats

print(f"Strategy: {compare_market_stats.AnnualReturnPer}%")
print(f"TAIEX: {compare_market_stats.AnnualTaiexReturnPer}%")
```

**Sources:** [FinMind/strategies/base.py:650-697](), [tests/strategies/test_strategies.py:73-79]()

---

## Complete Examples

### Example 1: Rule-Based BIAS Strategy

This example demonstrates a complete rule-based backtest using the BIAS indicator:

```python
from FinMind import strategies
from FinMind.schema.indicators import AddBuySellRule, Indicators, IndicatorsInfo
from FinMind.schema.rule import Rule

# Initialize backtest
backtest = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    token="YOUR_API_TOKEN",
)

# Add BIAS indicator with 24-day moving average
backtest.add_indicators(
    indicators_info_list=[
        IndicatorsInfo(name=Indicators.BIAS, formula_value=24)
    ]
)

# Buy when BIAS < -7
backtest.add_buy_rule(
    buy_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.LessThan,
            threshold=-7,
        )
    ]
)

# Sell when BIAS > 8
backtest.add_sell_rule(
    sell_rule_list=[
        AddBuySellRule(
            indicators=Indicators.BIAS,
            more_or_less_than=Rule.MoreThan,
            threshold=8,
        )
    ]
)

# Run simulation
backtest.simulate()

# Access results
print("Final Statistics:")
print(backtest.final_stats)
print("\nMarket Comparison:")
print(backtest.compare_market_stats)
```

Expected output shows positive 0.28% return vs TAIEX's -9.6% [tests/strategies/test_strategies.py:342-374]().

**Sources:** [tests/strategies/test_strategies.py:323-389]()

### Example 2: Pre-built KdCrossOver Strategy

This example uses a pre-built strategy with minimal setup:

```python
from FinMind import strategies
from FinMind.data import DataLoader

data_loader = DataLoader()
data_loader.login_by_token("YOUR_API_TOKEN")

# Initialize with strategy
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    strategy=strategies.KdCrossOver,
    data_loader=data_loader,
)

# Run simulation
bt.simulate()

# Analyze results
trade_detail = bt.trade_detail
final_stats = bt.final_stats
compare_market_detail = bt.compare_market_detail
compare_market_stats = bt.compare_market_stats

print(f"Final Profit: {final_stats.FinalProfit}")
print(f"Annual Return: {final_stats.AnnualReturnPer}%")
print(f"Sharpe Ratio: {final_stats.AnnualSharpRatio}")
```

Expected output shows -0.1% return [tests/strategies/test_strategies.py:627-633]().

**Sources:** [example/backtest.md:24-57](), [tests/strategies/test_strategies.py:614-648]()

### Example 3: Custom Strategy with Additional Data

This example demonstrates a custom strategy that loads additional datasets:

```python
import pandas as pd
from FinMind.strategies.base import Strategy
from FinMind import strategies

class InstitutionalFollowerCustom(Strategy):
    '''
    Custom strategy that follows institutional investor net buying
    '''
    
    def load_strategy_data(self):
        # Load institutional investor data
        self.institutional_data = self.data_loader.get_data(
            dataset="TaiwanStockInstitutionalInvestors",
            data_id=self.stock_id,
            start_date=self.start_date,
            end_date=self.end_date,
        )
    
    def create_trade_sign(self, stock_price: pd.DataFrame, 
                         additional_dataset_obj=None) -> pd.DataFrame:
        # Merge institutional data
        stock_price = pd.merge(
            stock_price,
            self.institutional_data[["date", "buy", "sell"]],
            on="date",
            how="left"
        )
        
        # Calculate net buying
        stock_price["net_buy"] = stock_price["buy"] - stock_price["sell"]
        
        # Generate signals: buy if institutions are net buying, sell if net selling
        stock_price["signal"] = 0
        stock_price.loc[stock_price["net_buy"] > 0, "signal"] = 1
        stock_price.loc[stock_price["net_buy"] < 0, "signal"] = -1
        
        return stock_price

# Use custom strategy
bt = strategies.BackTest(
    stock_id="0056",
    start_date="2018-01-01",
    end_date="2019-01-01",
    trader_fund=500000.0,
    fee=0.001425,
    token="YOUR_API_TOKEN",
)

bt.add_strategy(InstitutionalFollowerCustom)
bt.simulate()

print(bt.final_stats)
```

The `load_strategy_data()` method is automatically called during simulation initialization [FinMind/strategies/base.py:529]().

**Sources:** [FinMind/strategies/base.py:159-194](), [example/backtest.md:65-112]()

---

## Validation and Debugging

### Profit Verification

The backtest includes internal consistency checks. The realized profit calculation ensures conservation of capital:

```
Initial Fund = Final Fund + Final Holdings Value - Realized Profit - Unrealized Profit
```

This verification appears in test cases [tests/strategies/test_strategies.py:83-93]() and validates that the profit accounting is correct.

### Data Sorting

The simulation automatically sorts data if not in chronological order [FinMind/strategies/base.py:538-543](), issuing a warning to ensure correct signal lag behavior.

### Signal Column Requirement

Custom strategies must create a `signal` column, or simulation will fail with an assertion error [FinMind/strategies/base.py:533-535]().

**Sources:** [FinMind/strategies/base.py:533-543](), [tests/strategies/test_strategies.py:83-93]()

---

# Page: Data Analysis Examples

# Data Analysis Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinMind/data/data_loader.py](FinMind/data/data_loader.py)
- [FinMind/schema/data.py](FinMind/schema/data.py)
- [Makefile](Makefile)
- [README.md](README.md)
- [example/README.md](example/README.md)
- [figure/FinMindBook.png](figure/FinMindBook.png)
- [figure/kbar_plotting.gif](figure/kbar_plotting.gif)
- [setup.py](setup.py)
- [tests/data/test_data_loader.py](tests/data/test_data_loader.py)
- [tests/data/test_real_time_data_loader.py](tests/data/test_real_time_data_loader.py)

</details>



## Purpose and Scope

This page demonstrates practical data analysis workflows using FinMind's data access layer. It covers common patterns for fetching financial data, combining multiple datasets, enriching data with technical indicators and institutional investor activity, and creating visualizations. These examples focus on exploratory data analysis and chart generation.

For information about backtesting trading strategies with the fetched data, see [Backtesting Walkthrough](#6.1). For comprehensive documentation of all available datasets, see [Dataset Catalog and Schemas](#2.3).

---

## Basic Data Fetching Workflow

The fundamental pattern for data analysis in FinMind begins with instantiating a `DataLoader` and calling dataset-specific methods. All methods return pandas DataFrames with standardized column schemas.

### Single Dataset Example

```mermaid
graph LR
    User["User Code"]
    DL["DataLoader()"]
    API["FinMindApi<br/>HTTP Client"]
    Server["api.finmindtrade.com"]
    DF["pandas.DataFrame<br/>Stock Price Data"]
    
    User -->|"1. Instantiate"| DL
    User -->|"2. taiwan_stock_daily()"| DL
    DL -->|"3. get_data()"| API
    API -->|"4. HTTP Request"| Server
    Server -->|"5. JSON Response"| API
    API -->|"6. Parse & Validate"| DF
    DF -->|"7. Return"| User
```

**Example: Fetching Taiwan Stock Daily Prices**

[FinMind/data/data_loader.py:68-105]() defines the `taiwan_stock_daily()` method which fetches OHLCV (Open, High, Low, Close, Volume) data:

```python
from FinMind.data import DataLoader

dl = DataLoader()
stock_data = dl.taiwan_stock_daily(
    stock_id='2330',  # TSMC
    start_date='2023-01-01',
    end_date='2023-12-31'
)
```

The returned DataFrame contains columns: `date`, `stock_id`, `Trading_Volume`, `Trading_money`, `open`, `max`, `min`, `close`, `spread`, `Trading_turnover` [FinMind/data/data_loader.py:84-94]().

Sources: [FinMind/data/data_loader.py:68-105](), [tests/data/test_data_loader.py:170-188]()

---

## Working with Multiple Datasets

Financial analysis often requires combining data from multiple sources. FinMind provides specialized methods for different data categories that can be merged using pandas operations.

### Common Dataset Categories

| Category | Example Methods | Key Columns for Merging |
|----------|----------------|-------------------------|
| **Price Data** | `taiwan_stock_daily()`, `taiwan_stock_per_pbr()` | `stock_id`, `date` |
| **Fundamental Data** | `taiwan_stock_financial_statement()`, `taiwan_stock_balance_sheet()`, `taiwan_stock_cash_flows_statement()` | `stock_id`, `date` |
| **Chip Data** | `taiwan_stock_institutional_investors()`, `taiwan_stock_margin_purchase_short_sale()` | `stock_id`, `date` |
| **Corporate Actions** | `taiwan_stock_dividend()`, `taiwan_stock_dividend_result()` | `stock_id`, `date` |
| **Market Structure** | `taiwan_stock_shareholding()`, `taiwan_stock_holding_shares_per()` | `stock_id`, `date` |

### Multi-Dataset Fetching and Merging

```mermaid
graph TB
    subgraph "Parallel Data Fetching"
        D1["taiwan_stock_daily()<br/>OHLCV Data"]
        D2["taiwan_stock_institutional_investors()<br/>3-Major Investors"]
        D3["taiwan_stock_margin_purchase_short_sale()<br/>Margin Trading"]
        D4["taiwan_stock_per_pbr()<br/>Valuation Metrics"]
    end
    
    subgraph "Data Combination"
        M1["pd.merge()<br/>on=['stock_id', 'date']"]
        M2["pd.merge()<br/>on=['stock_id', 'date']"]
        M3["pd.merge()<br/>on=['stock_id', 'date']"]
    end
    
    subgraph "Analysis-Ready Dataset"
        FINAL["Enriched DataFrame<br/>Price + Fundamentals + Chip"]
    end
    
    D1 --> M1
    D2 --> M1
    M1 --> M2
    D3 --> M2
    M2 --> M3
    D4 --> M3
    M3 --> FINAL
```

**Example: Combining Price, Institutional Investor, and Margin Data**

```python
from FinMind.data import DataLoader
import pandas as pd

dl = DataLoader()

# Fetch multiple datasets for the same stock and period
stock_id = '2330'
start_date = '2023-01-01'
end_date = '2023-12-31'

# Price data
price_df = dl.taiwan_stock_daily(stock_id, start_date, end_date)

# Institutional investor buy/sell data
institutional_df = dl.taiwan_stock_institutional_investors(
    stock_id, start_date, end_date
)

# Margin trading data
margin_df = dl.taiwan_stock_margin_purchase_short_sale(
    stock_id, start_date, end_date
)

# Valuation metrics
valuation_df = dl.taiwan_stock_per_pbr(stock_id, start_date, end_date)

# Merge datasets on common keys
merged_df = price_df.merge(
    institutional_df, on=['stock_id', 'date'], how='left'
).merge(
    margin_df, on=['stock_id', 'date'], how='left'
).merge(
    valuation_df, on=['stock_id', 'date'], how='left'
)
```

The `institutional_df` contains columns `buy`, `sell`, and `name` (investor type) [FinMind/data/data_loader.py:405-412](). The `margin_df` includes `MarginPurchaseBuy`, `MarginPurchaseSell`, `ShortSaleBuy`, `ShortSaleSell` and balance columns [FinMind/data/data_loader.py:334-351]().

Sources: [FinMind/data/data_loader.py:390-422](), [FinMind/data/data_loader.py:319-362](), [FinMind/data/data_loader.py:179-211](), [tests/data/test_data_loader.py:321-326]()

---

## Feature Enhancement with DataLoader.feature

The `DataLoader` class includes a `feature` attribute [FinMind/data/data_loader.py:13]() that provides methods to enrich stock price data with additional institutional investor and margin trading information. These methods automatically fetch supplementary data and join it with the base price DataFrame.

### Feature Enhancement Architecture

```mermaid
graph TB
    subgraph "Input"
        PRICE["Stock Price DataFrame<br/>date, stock_id, open, high,<br/>low, close, volume"]
    end
    
    subgraph "Feature Class Methods"
        FEAT["DataLoader.feature"]
        INST["add_kline_institutional_investors()"]
        MARGIN["add_kline_margin_purchase_short_sale()"]
    end
    
    subgraph "Internal Data Fetching"
        API1["taiwan_stock_institutional_investors()"]
        API2["taiwan_stock_margin_purchase_short_sale()"]
    end
    
    subgraph "Output"
        ENRICHED["Enriched DataFrame<br/>Original columns +<br/>Institutional net buy/sell +<br/>Margin purchase/short sale"]
    end
    
    PRICE --> INST
    PRICE --> MARGIN
    INST --> API1
    MARGIN --> API2
    API1 --> ENRICHED
    API2 --> ENRICHED
    INST --> ENRICHED
    MARGIN --> ENRICHED
    
    FEAT -.contains.- INST
    FEAT -.contains.- MARGIN
```

### Adding Institutional Investor Data

The `add_kline_institutional_investors()` method fetches three-major-investor (Foreign Investors, Investment Trust, Dealer) buy/sell data and calculates net positions:

```python
from FinMind.data import DataLoader

dl = DataLoader()

# Fetch base stock price data
stock_data = dl.taiwan_stock_daily(
    stock_id='2330',
    start_date='2023-01-01',
    end_date='2023-12-31'
)

# Enrich with institutional investor data
stock_data = dl.feature.add_kline_institutional_investors(stock_data)
```

This adds columns for each investor type's buy amount, sell amount, and net position (buy - sell), automatically pivoting the institutional investor data from long format to wide format.

Sources: [README.md:109-111](), [FinMind/data/data_loader.py:13]()

### Adding Margin Trading Data

The `add_kline_margin_purchase_short_sale()` method enriches price data with margin purchase (融資) and short sale (融券) statistics:

```python
# Continue from previous example
stock_data = dl.feature.add_kline_margin_purchase_short_sale(stock_data)
```

This appends columns including `MarginPurchaseBuy`, `MarginPurchaseSell`, `MarginPurchaseTodayBalance`, `ShortSaleBuy`, `ShortSaleSell`, `ShortSaleTodayBalance` and related fields [FinMind/data/data_loader.py:334-351]().

Sources: [README.md:113-115](), [FinMind/data/data_loader.py:319-362]()

### Complete Feature Enhancement Pipeline

```python
from FinMind.data import DataLoader

dl = DataLoader()

# Step 1: Fetch price data
stock_data = dl.taiwan_stock_daily(
    stock_id='2609',
    start_date='2018-01-01',
    end_date='2021-06-26'
)

# Step 2: Add institutional investor features
stock_data = dl.feature.add_kline_institutional_investors(stock_data)

# Step 3: Add margin trading features
stock_data = dl.feature.add_kline_margin_purchase_short_sale(stock_data)

# Result: DataFrame with price + institutional + margin data
# Ready for visualization or further analysis
```

This pattern appears in [README.md:100-115]() as the recommended workflow for comprehensive stock analysis.

Sources: [README.md:100-115]()

---

## Data Visualization

After fetching and enriching data, FinMind's `plotting` module provides functions to generate interactive charts using pyecharts. The visualization layer accepts pandas DataFrames and renders HTML output.

### Visualization Workflow

```mermaid
graph LR
    subgraph "Data Preparation"
        DL["DataLoader"]
        FEAT["feature enhancement"]
        DF["Enriched DataFrame"]
    end
    
    subgraph "Plotting Module"
        PLOT["from FinMind import plotting"]
        KLINE["plotting.kline()"]
        LINE["plotting.line()"]
        BAR["plotting.bar()"]
        PIE["plotting.pie()"]
    end
    
    subgraph "Output"
        HTML["Interactive HTML Chart<br/>pyecharts rendered"]
    end
    
    DL --> FEAT
    FEAT --> DF
    DF --> KLINE
    DF --> LINE
    DF --> BAR
    DF --> PIE
    KLINE --> HTML
    LINE --> HTML
    BAR --> HTML
    PIE --> HTML
    
    PLOT -.exports.- KLINE
    PLOT -.exports.- LINE
    PLOT -.exports.- BAR
    PLOT -.exports.- PIE
```

### Creating Kline (Candlestick) Charts

The `kline()` function generates multi-panel candlestick charts with optional overlays for institutional investor activity and margin trading data:

```python
from FinMind.data import DataLoader
from FinMind import plotting

dl = DataLoader()

# Fetch and enrich data
stock_data = dl.taiwan_stock_daily(
    stock_id='2609',
    start_date='2018-01-01',
    end_date='2021-06-26'
)
stock_data = dl.feature.add_kline_institutional_investors(stock_data)
stock_data = dl.feature.add_kline_margin_purchase_short_sale(stock_data)

# Generate interactive kline chart
plotting.kline(stock_data)
```

The `kline()` function automatically detects enriched columns and creates:
- **Top Panel**: Candlestick chart with OHLC data and moving averages
- **Middle Panel**: Trading volume bars with directional coloring
- **Additional Panels**: Institutional investor net positions (if data present)
- **Additional Panels**: Margin purchase/short sale balances (if data present)

This creates a comprehensive view combining technical price action, volume, and market participant behavior in a single interactive chart.

For detailed kline chart customization options, see [Kline Charts](#4.1).

Sources: [README.md:117-121](), [README.md:97-123]()

### Other Chart Types

The plotting module also provides `line()`, `bar()`, and `pie()` functions for additional visualization needs. These accept DataFrames with schema validation through `Labels` and `Series` classes.

For documentation of line, bar, and pie chart functions, see [Line, Bar, and Pie Charts](#4.2).

Sources: [README.md:95-128]()

---

## Performance Optimization with Async Fetching

When fetching data for multiple stocks, the `use_async=True` parameter enables concurrent HTTP requests, significantly reducing total fetch time from O(N) to approximately O(1).

### Async Fetching Architecture

```mermaid
graph TB
    subgraph "Sequential Fetching use_async=False"
        S1["Request Stock 1"] --> S2["Wait..."]
        S2 --> S3["Request Stock 2"] --> S4["Wait..."]
        S4 --> S5["Request Stock 3"] --> S6["Wait..."]
        S6 --> S7["Total Time: N requests"]
    end
    
    subgraph "Async Fetching use_async=True"
        A1["Request Stock 1"]
        A2["Request Stock 2"]
        A3["Request Stock 3"]
        A1 -.concurrent.- A2
        A2 -.concurrent.- A3
        A1 --> A4["Total Time: ~1 request"]
        A2 --> A4
        A3 --> A4
    end
```

### Batch Fetching with Stock ID Lists

Multiple `DataLoader` methods support `stock_id_list` or `futures_id_list` parameters combined with `use_async=True`:

```python
from FinMind.data import DataLoader
import datetime

dl = DataLoader()

# Define multiple stock IDs to fetch
stock_id_list = ['2330', '2317', '2454', '2881', '2882']

# Async fetch - all requests execute concurrently
start = datetime.datetime.now()
stock_data = dl.taiwan_stock_daily(
    stock_id_list=stock_id_list,
    start_date='2023-01-01',
    end_date='2023-12-31',
    use_async=True
)
cost = datetime.datetime.now() - start
print(f"Fetch time: {cost}")

# Result: Single DataFrame with data for all stocks
```

The test case [tests/data/test_data_loader.py:735-770]() demonstrates async fetching reducing fetch time for 30 stocks from over 60 seconds to approximately 1 second.

### Supported Async Methods

Methods supporting async batch operations include:
- `taiwan_stock_daily()` [FinMind/data/data_loader.py:68-105]()
- `taiwan_stock_tick()` [FinMind/data/data_loader.py:146-177]()
- `taiwan_futures_daily()` [FinMind/data/data_loader.py:942-985]()
- `taiwan_stock_institutional_investors()` [FinMind/data/data_loader.py:390-422]()
- `taiwan_stock_margin_purchase_short_sale()` [FinMind/data/data_loader.py:319-362]()
- And many others with `use_async` parameter

### Implementation Details

Async fetching is implemented in the underlying `FinMindApi` class through the `async_request_get()` method, which uses asynchronous HTTP clients to execute requests concurrently while respecting API rate limits.

Sources: [tests/data/test_data_loader.py:735-770](), [tests/data/test_data_loader.py:772-809](), [FinMind/data/data_loader.py:74-75](), [FinMind/data/data_loader.py:102-103]()

---

## Complete Analysis Example

This comprehensive example demonstrates fetching multiple datasets, feature enhancement, and visualization in a single workflow:

```python
from FinMind.data import DataLoader
from FinMind import plotting
import pandas as pd

# Initialize with API token for higher rate limits (600/hr vs 300/hr)
dl = DataLoader(token='YOUR_API_TOKEN')

# Step 1: Fetch stock info to get valid stock IDs
stock_info = dl.taiwan_stock_info()
# Filter for listed stocks only (excluding warrants, indices)
listed_stocks = stock_info[
    stock_info['type'].isin(['twse', 'tpex'])
]['stock_id'].tolist()[:10]

# Step 2: Batch fetch daily price data with async
price_data = dl.taiwan_stock_daily(
    stock_id_list=listed_stocks,
    start_date='2023-01-01',
    end_date='2023-12-31',
    use_async=True
)

# Step 3: Fetch fundamental data for analysis
financial_data = dl.taiwan_stock_financial_statement(
    stock_id_list=listed_stocks,
    start_date='2023-Q1',
    end_date='2023-Q4',
    use_async=True
)

# Step 4: Calculate returns and merge with fundamentals
price_data['daily_return'] = price_data.groupby('stock_id')['close'].pct_change()
merged = price_data.merge(
    financial_data,
    on=['stock_id', 'date'],
    how='left'
)

# Step 5: For detailed analysis of a specific stock, enrich with features
focus_stock = price_data[price_data['stock_id'] == '2330'].copy()
focus_stock = dl.feature.add_kline_institutional_investors(focus_stock)
focus_stock = dl.feature.add_kline_margin_purchase_short_sale(focus_stock)

# Step 6: Generate visualization
plotting.kline(focus_stock)
```

This pattern enables efficient large-scale data fetching, cross-sectional analysis, and detailed single-stock visualization.

Sources: [README.md:100-121](), [tests/data/test_data_loader.py:735-770](), [FinMind/data/data_loader.py:10-13]()