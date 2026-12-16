<!-- source: DeepWiki mcp.deepwiki.com · repo FinMind/FinMind · page 1 Overview · fetched 2026-11-12 -->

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

