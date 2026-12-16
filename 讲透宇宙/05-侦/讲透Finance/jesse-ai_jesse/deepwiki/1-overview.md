<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/jesse-logo.png](assets/jesse-logo.png)
- [assets/screenshots/live-mode.jpg](assets/screenshots/live-mode.jpg)
- [assets/screenshots/optimize-mode.jpg](assets/screenshots/optimize-mode.jpg)
- [assets/screenshots/quantstats.png](assets/screenshots/quantstats.png)
- [assets/screenshots/strategy.jpg](assets/screenshots/strategy.jpg)
- [jesse/__init__.py](jesse/__init__.py)
- [jesse/controllers/file_controller.py](jesse/controllers/file_controller.py)
- [jesse/controllers/notification_controller.py](jesse/controllers/notification_controller.py)
- [jesse/controllers/system_controller.py](jesse/controllers/system_controller.py)
- [jesse/helpers.py](jesse/helpers.py)
- [jesse/modes/data_provider.py](jesse/modes/data_provider.py)
- [jesse/services/web.py](jesse/services/web.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/utils.py](jesse/utils.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

Jesse is a Python-based cryptocurrency trading framework designed for algorithmic trading strategy development, backtesting, optimization, and live trading. This framework provides a complete ecosystem for quantitative traders to develop, test, and deploy automated trading strategies across multiple cryptocurrency exchanges.

The project is structured as a Python package [setup.py:17-17]() and exposes a command-line interface (CLI) [setup.py:33-36]() and a web dashboard [jesse/__init__.py:31-33](). It aims to simplify the process of researching and defining trading strategies by providing high-level abstractions for orders, positions, and technical indicators.

**Sources:** [setup.py:1-47](), [jesse/__init__.py:1-94](), [README.md:21-51]()

---

## System Architecture

Jesse follows a multi-layered architecture with clear separation of concerns. The system is organized into eight primary layers that interact through well-defined interfaces.

### High-Level Layer Organization

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        WebUI["Nuxt.js Web Application<br/>jesse/static/index.html"]
        CLI["CLI Commands<br/>jesse/cli.py"]
    end
    
    subgraph "Layer 2: API & Controllers"
        FastAPI["FastAPI Application<br/>jesse/services/web.py"]
        Controllers["Controller Modules<br/>jesse/controllers/"]
        WebSocket["WebSocket Manager<br/>websocket_controller.py"]
    end
    
    subgraph "Layer 3: Execution Modes"
        BacktestMode["backtest_mode.py"]
        OptimizeMode["optimize_mode/"]
        LiveMode["Live Trading<br/>live_controller.py"]
        MonteCarloMode["monte_carlo_controller.py"]
        ImportMode["import_candles_mode.py"]
    end
    
    subgraph "Layer 4: Strategy Layer"
        Router["Router<br/>jesse/routes/__init__.py"]
        Strategies["Strategy Instances<br/>Strategy base class"]
        Broker["Broker Service<br/>jesse/services/broker.py"]
    end
    
    subgraph "Layer 5: Exchange Layer"
        ExchangeModels["FuturesExchange<br/>SpotExchange"]
        ExchangeDrivers["Exchange Drivers<br/>jesse/modes/import_candles_mode/drivers/"]
    end
    
    subgraph "Layer 6: State Management"
        Store["Store Singleton<br/>jesse/store/__init__.py"]
        CandlesState["CandlesState<br/>state_candles.py"]
        PositionsState["PositionsState"]
        OrdersState["OrdersState"]
    end
    
    subgraph "Layer 7: Services"
        Metrics["Metrics Service<br/>jesse/services/metrics.py"]
        Indicators["Technical Indicators<br/>jesse-rust"]
        Database["Database Service<br/>jesse/services/db.py"]
        Redis["Redis<br/>aioredis/redis-py"]
    end
    
    subgraph "Layer 8: Infrastructure"
        Config["Configuration<br/>jesse/config.py"]
        Logger["Logger Service"]
        ProcessManager["Process Manager<br/>jesse/services/process_manager.py"]
    end
    
    WebUI --> FastAPI
    CLI --> BacktestMode
    CLI --> OptimizeMode
    FastAPI --> Controllers
    Controllers --> BacktestMode
    Controllers --> OptimizeMode
    Controllers --> LiveMode
    Controllers --> MonteCarloMode
    Controllers --> ImportMode
    
    BacktestMode --> Router
    OptimizeMode --> Router
    LiveMode --> Router
    
    Router --> Strategies
    Strategies --> Broker
    Broker --> ExchangeModels
    
    Strategies --> Store
    Broker --> Store
    Store --> CandlesState
    Store --> PositionsState
    Store --> OrdersState
    
    BacktestMode --> Metrics
    OptimizeMode --> Metrics
    Strategies --> Indicators
    Store --> Database
    
    BacktestMode --> Config
    OptimizeMode --> Config
    Controllers --> ProcessManager
```

**Sources:** [jesse/__init__.py:43-88](), [jesse/services/web.py:8-22](), [jesse/store/state_candles.py:10-15](), [jesse/helpers.py:26-38]()

---

## Core Components

### Entry Points and Application Bootstrap

Jesse provides two primary entry points: a command-line interface and a web application server.

The **CLI** is defined in `jesse/cli.py` and registered in `setup.py` [setup.py:33-36](). The `fastapi_app` is the heart of the web interface, serving a Nuxt.js frontend from `jesse/static` [jesse/__init__.py:31-33]().

```mermaid
graph LR
    CLIEntry["jesse/__init__.py::cli"]
    FastAPIApp["jesse/services/web.py::fastapi_app"]
    Lifespan["jesse/__init__.py::lifespan"]
    DBConn["jesse/services/db.py::database"]
    LSP["jesse/services/lsp.py"]
    
    CLIEntry --> FastAPIApp
    FastAPIApp --> Lifespan
    Lifespan --> DBConn
    Lifespan --> LSP
    
    FastAPIApp --> RouterReg["Router Registration<br/>jesse/__init__.py:63-80"]
```

The bootstrap sequence manages the `lifespan` of the application, ensuring database connections are closed and the Language Server Protocol (LSP) is terminated upon shutdown [jesse/__init__.py:20-28]().

**Sources:** [jesse/__init__.py:10-80](), [jesse/services/web.py:8-12](), [setup.py:33-36]()

### State Management Architecture

Jesse uses a centralized **Store** singleton pattern that aggregates specialized state managers. A key component is `CandlesState`, which handles market data storage.

```mermaid
graph TB
    Store["jesse/store/__init__.py<br/>Store Singleton"]
    
    Store --> AppState["AppState"]
    Store --> CandlesState["CandlesState<br/>jesse/store/state_candles.py"]
    Store --> ExchangesState["ExchangesState"]
    Store --> PositionsState["PositionsState"]
    Store --> OrdersState["OrdersState"]
    
    CandlesState --> Storage["storage dict<br/>(key: exchange-symbol-timeframe)"]
    Storage --> DNA["DynamicNumpyArray<br/>jesse/libs/DynamicNumpyArray"]
```

`CandlesState` initializes storage for all routes, including a mandatory '1m' timeframe for every pair to facilitate higher timeframe generation [jesse/store/state_candles.py:29-41]().

**Sources:** [jesse/store/state_candles.py:10-41](), [jesse/helpers.py:22-24]()

---

## Execution Modes

Jesse supports several execution modes, coordinated via the `ProcessManager` and specialized controllers.

### Mode Comparison

| Mode | Purpose | Parallelization | Data Source |
|------|---------|----------------|-------------|
| **Import Candles** | Fetch historical OHLCV data | Single-threaded | Exchange APIs |
| **Backtest** | Simulate strategy on historical data | Single-threaded | PostgreSQL [jesse/modes/data_provider.py:45-47]() |
| **Optimize** | Find optimal hyperparameters | Ray distributed [requirements.txt:30]() | PostgreSQL |
| **Monte Carlo** | Validate strategy robustness | Joblib/Ray [requirements.txt:36]() | Backtest results |
| **Live Trading** | Execute real-time trades | Single-threaded | Exchange WebSocket |

**Sources:** [jesse/services/web.py:23-324](), [jesse/modes/data_provider.py:18-85](), [requirements.txt:29-38]()

### Data Flow for Backtesting

The backtesting mode retrieves data through the `data_provider.py` service, which interfaces with the database.

```mermaid
graph TB
    Request["BacktestRequestJson<br/>jesse/services/web.py"]
    DataProvider["jesse/modes/data_provider.py<br/>get_candles()"]
    Repo["candle_repository.py"]
    DB[("PostgreSQL<br/>Candle Table")]
    
    Request --> DataProvider
    DataProvider --> DBOpen["database.open_connection()"]
    DBOpen --> Repo
    Repo --> DB
    DB --> Candles["numpy.array"]
    Candles --> Generation["Timeframe Generation<br/>candle_service.py"]
```

During backtests, Jesse can generate larger timeframes from 1m candles stored in the database if `generate_candles_from_1m` is enabled [jesse/modes/data_provider.py:40-72]().

**Sources:** [jesse/modes/data_provider.py:18-74](), [jesse/services/web.py:23-39]()

---

## Key Features

### Strategy Development
Strategies are Python classes that inherit from a base `Strategy` class. They utilize `jesse.helpers` (jh) and `jesse.utils` for common operations like PNL estimation and risk management.

- **PNL Estimation:** `jh.estimate_PNL` [jesse/helpers.py:224-233]() and `jh.estimate_PNL_percentage` [jesse/helpers.py:236-244]().
- **Risk Management:** `utils.risk_to_qty` [jesse/utils.py:147-166]() and `utils.size_to_qty` [jesse/utils.py:188-208]().
- **Timeframe Anchoring:** `utils.anchor_timeframe` [jesse/utils.py:15-40]().

### Technical Indicators
Jesse integrates a high-performance indicator library. Many indicators are optimized using Rust via the `jesse-rust` package [requirements.txt:34]().

### Machine Learning Pipeline
Jesse includes a built-in ML pipeline for gathering data, training models (using `scikit-learn`), and deploying them within strategies [README.md:96-115]().

**Sources:** [jesse/helpers.py:224-244](), [jesse/utils.py:15-208](), [README.md:32-51]()

---

## Infrastructure

- **Web Server:** Built with FastAPI [jesse/services/web.py:8]().
- **Database:** Uses Peewee ORM with PostgreSQL [requirements.txt:6-7]().
- **Task Queue/Messaging:** Uses Redis for real-time communication and process tracking [requirements.txt:19-20]().
- **Frontend:** A compiled Nuxt.js application served as static files [jesse/__init__.py:93]().

**Sources:** [jesse/services/web.py:1-20](), [requirements.txt:1-40](), [jesse/__init__.py:1-94]()

---

