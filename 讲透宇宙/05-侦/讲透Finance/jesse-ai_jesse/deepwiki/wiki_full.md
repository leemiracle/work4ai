# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/indicators/cvi.py](jesse/indicators/cvi.py)
- [jesse/indicators/ema.py](jesse/indicators/ema.py)
- [jesse/indicators/linearreg_angle.py](jesse/indicators/linearreg_angle.py)
- [jesse/indicators/linearreg_intercept.py](jesse/indicators/linearreg_intercept.py)
- [jesse/indicators/linearreg_slope.py](jesse/indicators/linearreg_slope.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



## Purpose and Scope

This document provides a technical guide for installing Jesse, managing its dependencies, and configuring the environment for various execution modes. It details the internal configuration architecture, the setup of external infrastructure (PostgreSQL, Redis), and the automated installation of the Python Language Server (LSP).

---

## System Requirements and Installation

Jesse is a Python-based framework requiring a modern environment to support its high-performance trading operations.

| Requirement | Specification |
|-------------|---------------|
| Python Version | >= 3.10 |
| Operating System | OS Independent (Linux, macOS, Windows) |
| Architecture | x86_64, arm64 (Apple Silicon), aarch64 |
| Database | PostgreSQL (via `psycopg2-binary`) |
| Cache/PubSub | Redis (via `redis` and `aioredis`) |

**Sources:** [setup.py:37-42](), [requirements.txt:7,19-20]()

### Installation Methods

#### Standard Installation
The framework is installed via `pip`. The `setup.py` script defines the `jesse` command as a console entry point.

```bash
pip install jesse
```

**Sources:** [setup.py:33-36]()

#### Docker Environment
A `Dockerfile` is provided for containerized environments, utilizing `python:3.11-slim-bullseye` as the base image. It installs system-level dependencies like `build-essential` and `libssl-dev` before installing the Python package in editable mode.

**Sources:** [Dockerfile:1-23]()

---

## Dependency Architecture

Jesse relies on a diverse set of libraries for data science, optimization, and real-time communication.

```mermaid
graph TD
    subgraph "Core Execution"
        [jesse-rust]
        [numpy]
        [pandas]
        [arrow]
    end

    subgraph "Infrastructure"
        [peewee] --> [PostgreSQL]
        [redis] --> [PubSub/Cache]
        [aioredis] --> [Async_Ops]
    end

    subgraph "Web & API"
        [fastapi]
        [uvicorn]
        [websockets]
    end

    subgraph "AI & Optimization"
        [optuna]
        [ray]
        [mcp]
    end

    subgraph "LSP_Service"
        [jesse/services/lsp.py]
    end

    "CLI: jesse" --> "Core Execution"
    "CLI: jesse" --> "Infrastructure"
    "CLI: jesse" --> "Web & API"
    "CLI: jesse" --> "LSP_Service"
```

### Key Dependencies
*   **Performance**: `jesse-rust==1.1.0` provides high-speed computational components. [requirements.txt:34]()
*   **Optimization**: `optuna~=4.2.0` for hyperparameter tuning and `ray` for distributed execution. [requirements.txt:29-30]()
*   **Real-time**: `fastapi` and `uvicorn` power the dashboard API, while `websockets` and `aioredis` handle live data streams. [requirements.txt:19-23]()
*   **AI Integration**: `mcp==1.26.0` (Model Context Protocol) enables AI agents to interface with the framework. [requirements.txt:35]()

**Sources:** [requirements.txt:1-40]()

---

## Environment Configuration

Jesse uses a centralized configuration system that combines default values, environment variables, and project-specific settings.

### Environment Variables (`.env`)
The `jesse/services/env.py` module manages the loading of sensitive data and environment-specific flags.

*   **Project Detection**: The framework checks for a `.env` file within the local project directory. If missing, it terminates to prevent execution in an uninitialized environment. [jesse/services/env.py:26-46]()
*   **Unit Testing**: When `jh.is_unit_testing()` is true, the framework injects default mock values for PostgreSQL and Redis. [jesse/services/env.py:11-25]()

### Configuration Flow
The configuration is stored in a `config` dictionary and can be modified via `set_config()`.

| Section | Key Entities | Role |
|---------|--------------|------|
| `app` | `trading_mode`, `considering_timeframes` | Manages runtime state and active symbols. |
| `env` | `exchanges`, `logging`, `optimization` | Persistent environment settings (API keys, DB). |

**Sources:** [jesse/config.py:8-100](), [jesse/services/env.py:9-31]()

---

## Python Language Server (LSP) Setup

Jesse includes a dedicated service to manage a Python Language Server, which provides code intelligence for strategy development within the dashboard.

### Automated Lifecycle
The `jesse/services/lsp.py` module handles the detection, download, and installation of the LSP binary based on the host platform.

1.  **Platform Detection**: `_get_platform_package_name()` identifies the OS (Darwin, Linux, Windows) and architecture (x64, arm64). [jesse/services/lsp.py:19-46]()
2.  **Version Management**: It compares the local version stored in `jesse/lsp/VERSION` against the latest release on GitHub. [jesse/services/lsp.py:57-103]()
3.  **Installation**: `install_lsp_server()` downloads the appropriate archive, extracts it to the `JESSE_DIR/lsp` directory, and prepares the `start.sh` or `start.bat` script. [jesse/services/lsp.py:132-210]()

**Sources:** [jesse/services/lsp.py:11-210]()

---

## State and Storage Initialization

Upon startup, Jesse initializes internal state containers, specifically for market data.

### Candle Storage Setup
The `CandlesState` class manages the multi-timeframe storage using `DynamicNumpyArray`.

```mermaid
sequenceDiagram
    participant CLI as "jesse CLI"
    participant CS as "CandlesState"
    participant R as "router"
    participant DNA as "DynamicNumpyArray"

    CLI->>CS: init_storage(bucket_size=1000)
    CS->>R: Get all_formatted_routes
    loop For each route
        CS->>DNA: Create 1m storage (bucket_size, 6)
        loop For each considering_timeframe
            CS->>DNA: Create TF storage (total_bigger_timeframe, 6)
        end
    end
```

*   **Memory Allocation**: The storage for 1-minute candles is initialized with the specified `bucket_size`. Higher timeframes are allocated proportionally based on their ratio to the 1-minute timeframe. [jesse/store/state_candles.py:29-42]()
*   **Data Structure**: Each candle is stored as a row of 6 values (timestamp, open, close, high, low, volume) in a `DynamicNumpyArray`. [jesse/store/state_candles.py:35,41]()

**Sources:** [jesse/store/state_candles.py:10-42]()

---

## Static Assets and Dashboard Setup

Jesse includes a pre-built Nuxt.js frontend located in `jesse/static/`.

*   **Entry Points**: The dashboard is served via `index.html`, with fallbacks for `200.html` and `404.html`. [jesse/static/index.html:1](), [jesse/static/200.html:1](), [jesse/static/404.html:1]()
*   **Asset Loading**: The frontend uses module preloading for optimized performance, loading core scripts from the `_nuxt/` directory. [jesse/static/index.html:3-4]()
*   **Color Mode**: A script in the header manages the "dark" vs "light" theme preference, persisting it in `localStorage`. [jesse/static/index.html:98]()

**Sources:** [jesse/static/index.html:1-98]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document explains the fundamental building blocks of Jesse's trading framework: **Routes**, **Strategies**, **Positions**, and **Orders**. These four concepts form the foundation of all trading operations in Jesse and must be understood before developing strategies or running backtests.

**Scope**: This page provides an overview of these core concepts and their relationships. For detailed documentation on specific aspects, see:
- Routes configuration and management: [Routes and Router System](#3.1)
- Strategy development and lifecycle: [Strategy Lifecycle](#3.2)
- Position state and calculations: [Position Management](#3.3)
- Order types and execution: [Order Management](#3.4)

## The Four Core Concepts

Jesse's trading architecture is built around four primary abstractions that work together to execute trading logic:

| Concept | Purpose | Key Class | Manages |
|---------|---------|-----------|---------|
| **Route** | Defines what to trade | `Route` | Exchange-symbol-timeframe-strategy mappings |
| **Strategy** | Implements trading logic | `Strategy` | Entry/exit signals and order submission |
| **Position** | Tracks open trades | `Position` | Quantity, PNL, entry/exit prices |
| **Order** | Represents trade requests | `Order` | Order types, execution, lifecycle |

Sources: [jesse/models/Route.py:1-20](), [jesse/models/Position.py:6-22](), [jesse/models/Order.py:12-40]()

## Conceptual Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        [Route] --> ["Route<br/>jesse/models/Route.py"]
    end
    
    subgraph "Logic Layer"
        [Strategy] --> ["Strategy<br/>jesse/strategies/Strategy.py"]
    end
    
    subgraph "State Layer"
        [Position] --> ["Position<br/>jesse/models/Position.py"]
        [Order] --> ["Order<br/>jesse/models/Order.py"]
    end
    
    subgraph "Execution Layer"
        [order_service] --> ["order_service<br/>jesse/services/order_service.py"]
        [position_service] --> ["position_service<br/>jesse/services/position_service.py"]
    end
    
    [Route] -->|"defines"| [Strategy]
    [Strategy] -->|"reads"| [Position]
    [Strategy] -->|"submits via"| [order_service]
    [order_service] -->|"manages"| [Order]
    [Order] -->|"updates via position_service"| [Position]
    [Position] -->|"informs"| [Strategy]
```

**Diagram: Core Concepts Relationship Flow**

This diagram illustrates the data flow from configuration (Route) through logic (Strategy) to state management (Position/Order). Services act as the functional interface between strategy decisions and model updates.

Sources: [jesse/routes/__init__.py:108-108](), [jesse/services/order_service.py:15-47](), [jesse/services/position_service.py:145-174]()

## Routes: Trading Configuration

A **Route** defines a single trading configuration by specifying:

- **Exchange**: Where to trade (e.g., `Binance`, `Sandbox`)
- **Symbol**: What asset pair to trade (e.g., `BTC-USDT`)
- **Timeframe**: Candle timeframe for strategy execution (e.g., `5m`, `1h`)
- **Strategy**: Which strategy class to use

### Router System Components

```mermaid
graph LR
    [RouterClass] --> ["RouterClass<br/>jesse/routes/__init__.py"]
    
    [RouterClass] -->|"contains"| [routes_list] --> ["routes: List[Route]"]
    [RouterClass] -->|"contains"| [data_routes_list] --> ["data_routes: List[Route]"]
    
    [routes_list] -->|"trading routes"| [Route1] --> ["Route<br/>exchange='Sandbox'<br/>symbol='BTC-USDT'<br/>strategy='MyStrategy'"]
    
    [data_routes_list] -->|"data-only routes"| [DataRoute1] --> ["Route<br/>exchange='Binance'<br/>symbol='ETH-USDT'<br/>strategy=None"]
```

**Diagram: Router and Route Structure**

The `router` singleton (an instance of `RouterClass`) manages all routes. Trading routes execute strategies, while data routes provide additional market data.

Sources: [jesse/routes/__init__.py:9-12](), [jesse/routes/__init__.py:108-113]()

## Strategies: Trading Logic

A **Strategy** is a Python class that extends the `Strategy` base class. It interacts with the `Position` and `Order` models to execute trades.

### Strategy State and Properties

Each strategy instance has access to critical state through properties:

| Property | Type | Description |
|----------|------|-------------|
| `self.position` | `Position` | Current position for the route's symbol [jesse/models/Position.py:6]() |
| `self.orders` | `List[Order]` | List of orders for the route [jesse/models/Order.py:12]() |
| `self.price` | `float` | Current market price (latest candle close) |

Sources: [jesse/models/Position.py:22](), [jesse/store/state_orders.py:64-66]()

## Positions: Trade State Management

A **Position** represents the current state of a trade for a specific exchange-symbol pair. It tracks whether the trade is long, short, or closed.

### Position Properties

| Property | Type | Description | Formula / Source |
|----------|------|-------------|------------------|
| `qty` | `float` | Quantity (+ for long, - for short) | [jesse/models/Position.py:11]() |
| `entry_price` | `float` | Average entry price | [jesse/models/Position.py:8]() |
| `pnl` | `float` | Unrealized profit/loss | [jesse/models/Position.py:146-163]() |
| `type` | `str` | `'long'`, `'short'`, or `'close'` | [jesse/models/Position.py:77-88]() |
| `is_open` | `bool` | True if position is long or short | [jesse/models/Position.py:166-172]() |

Sources: [jesse/models/Position.py:6-22](), [jesse/models/Position.py:146-163]()

### Position State Transitions

The `position_service` handles mutating the state of a position based on executed orders.

```mermaid
stateDiagram-v2
    [*] --> Closed: qty = 0
    Closed --> Long: _mutating_open(qty > 0)
    Closed --> Short: _mutating_open(qty < 0)
    
    Long --> Long: _mutating_increase / _mutating_reduce
    Short --> Short: _mutating_increase / _mutating_reduce
    
    Long --> Closed: _mutating_close
    Short --> Closed: _mutating_close
```

Sources: [jesse/services/position_service.py:31-115](), [tests/test_position.py:67-83]()

## Orders: Execution Requests

An **Order** is a persistent model representing a request to the exchange.

### Order Statuses
Orders transition through several states defined in `order_statuses`:
- `ACTIVE`: Submitted and waiting for execution [jesse/models/Order.py:61-63]()
- `EXECUTED`: Fully filled [jesse/models/Order.py:87-89]()
- `PARTIALLY_FILLED`: Partially filled [jesse/models/Order.py:95-97]()
- `CANCELED`: Canceled by user or exchange [jesse/models/Order.py:57-59]()
- `QUEUED`: Waiting for submission (live mode) [jesse/models/Order.py:72-80]()

### Order Execution Flow
The `order_service` manages the lifecycle of an order:
1. `create_order()`: Instantiates and stores the order [jesse/services/order_service.py:15-47]().
2. `execute_order()`: Marks an order as filled and triggers position updates [jesse/services/order_service.py:50-99]().
3. `cancel_order()`: Marks an order as canceled [jesse/services/order_service.py:139-161]().

Sources: [jesse/models/Order.py:12-40](), [jesse/services/order_service.py:1-138]()

## State Storage: The Store Singleton

All instances of `Position` and `Order` are managed within the `store` singleton, specifically inside `PositionsState` and `OrdersState`.

| State Object | File | Purpose |
|--------------|------|---------|
| `store.positions` | `jesse/store/state_positions.py` | Stores current `Position` for each route |
| `store.orders` | `jesse/store/state_orders.py` | Stores `Order` history and active orders |

Sources: [jesse/store/state_orders.py:9-15](), [jesse/services/position_service.py:14-19]()

## Interaction Summary

1. **Router** initializes routes and assigns strategies [jesse/routes/__init__.py:18-23]().
2. **Strategy** logic determines a trade is needed and requests orders.
3. **Order Service** creates `Order` objects and adds them to `OrdersState` [jesse/services/order_service.py:37]().
4. Upon execution, **Order Service** calls `position_service.on_executed_order()` [jesse/services/order_service.py:98]().
5. **Position Service** updates the `Position` model's `qty` and `entry_price` [jesse/services/position_service.py:117-139]().
6. The updated **Position** is reflected back in the **Strategy** for the next candle.

For details, see:
- [Routes and Router System](#3.1)
- [Strategy Lifecycle](#3.2)
- [Position Management](#3.3)
- [Order Management](#3.4)

---

# Page: Routes and Router System

# Routes and Router System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/models/Route.py](jesse/models/Route.py)
- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document explains the routing system that defines which trading pairs, timeframes, and strategies are active during execution. Routes are the fundamental configuration mechanism that connects exchanges, symbols, timeframes, and strategies into executable trading sessions. For information about strategy implementation details, see [Strategy Lifecycle](#3.2). For details on how positions and orders are managed per route, see [Position Management](#3.3) and [Order Management](#3.4).

**Sources:** [jesse/routes/__init__.py:1-100]()

---

## Overview

A **route** in Jesse defines a single trading configuration consisting of four components:
- **Exchange**: Which exchange to trade on (e.g., `'Binance Futures'`, `'Bitfinex'`)
- **Symbol**: Which trading pair (e.g., `'BTC-USDT'`, `'ETH-USD'`)
- **Timeframe**: The candle timeframe for strategy execution (e.g., `'1m'`, `'5m'`, `'1h'`)
- **Strategy**: Which strategy class to execute

Routes are managed by the `RouterClass` singleton accessible via `jesse.routes.router`. The router maintains two collections:
1. **Trading routes** (`routes`): Active strategies that can open/close positions. [jesse/routes/__init__.py:11]()
2. **Data routes** (`data_routes`): Additional market data without trading. [jesse/routes/__init__.py:12]()

**Sources:** [jesse/routes/__init__.py:9-18](), [jesse/store/__init__.py:13-23]()

---

## Route Structure and Data Model

### The Route Model

Routes are represented by the `Route` model object.

```mermaid
classDiagram
    class Route {
        +str exchange
        +str symbol
        +str timeframe
        +str strategy_name
        +Strategy strategy
        +str dna
    }
    
    class RouterClass {
        +List~Route~ routes
        +List~Route~ data_routes
        +initiate(routes, data_routes)
        +set_routes(routes)
        +set_data_routes(routes)
        +formatted_routes
        +formatted_data_routes
    }
    
    RouterClass "1" --> "*" Route : manages trading routes
    RouterClass "1" --> "*" Route : manages data routes
```

**Route Creation Pattern:**
The `Route` object is initialized with exchange, symbol, timeframe, strategy name, and DNA. [jesse/models/Route.py:2-8]()

**Sources:** [jesse/routes/__init__.py:81-113](), [jesse/models/Route.py:1-16]()

### Route Configuration Format

Routes are configured as a list of dictionaries:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `exchange` | `str` | Yes | Exchange name from `jesse.enums.exchanges` |
| `symbol` | `str` | Yes | Trading pair in `BASE-QUOTE` format |
| `timeframe` | `str` | Yes | Candle timeframe from `jesse.enums.timeframes` |
| `strategy` | `str` | Yes | Strategy name (string) |

**Example Configuration:**

```python
routes = [
    {
        'exchange': 'Binance Spot',
        'symbol': 'BTC-USDT',
        'timeframe': '5m',
        'strategy': 'MyStrategy'
    }
]
```

**Sources:** [jesse/routes/__init__.py:86-108](), [tests/test_router.py:10-13]()

---

## The RouterClass Singleton

### Class Architecture

```mermaid
graph TB
    subgraph "RouterClass Singleton Instance"
        router["router<br/>(jesse.routes.router)"]
    end
    
    subgraph "State Storage"
        routes["routes: List[Route]<br/>Active trading routes"]
        data_routes["data_routes: List[Route]<br/>Additional data routes"]
    end
    
    subgraph "Methods"
        initiate["initiate(routes, data_routes)<br/>Main entry point"]
        set_routes["set_routes(routes)<br/>Validate and set trading routes"]
        set_data_routes["set_data_routes(routes)<br/>Set data-only routes"]
        _reset["_reset()<br/>Clear all routes"]
    end
    
    subgraph "Properties"
        formatted_routes["formatted_routes<br/>Trading routes as dicts"]
        formatted_data_routes["formatted_data_routes<br/>Data routes as dicts"]
        all_formatted_routes["all_formatted_routes<br/>Combined formatted routes"]
    end
    
    router --> routes
    router --> data_routes
    
    router --> initiate
    router --> set_routes
    router --> set_data_routes
    router --> _reset
    
    router --> formatted_routes
    router --> formatted_data_routes
    router --> all_formatted_routes
```

**Sources:** [jesse/routes/__init__.py:9-159]()

### Key Methods

#### `initiate(routes, data_routes=None)`

Main entry point for configuring the router. This method:
1. Calls `set_routes(routes)` to configure trading routes. [jesse/routes/__init__.py:22]()
2. Calls `set_data_routes(data_routes)` for additional data. [jesse/routes/__init__.py:23]()
3. Validates routes for duplicates and consistent quote currencies. [jesse/routes/__init__.py:27-49]()
4. Populates the `config['app']` dictionary with lists of exchanges, symbols, and timeframes. [jesse/routes/__init__.py:72-79]()

**Sources:** [jesse/routes/__init__.py:18-80]()

#### `set_routes(routes)`

Validates and installs trading routes:
- Calls `_reset()` to clear existing routes. [jesse/routes/__init__.py:82]()
- Validates strategy file existence for string strategy names. [jesse/routes/__init__.py:88-106]()
- Creates `Route` objects and appends to `self.routes`. [jesse/routes/__init__.py:108]()

**Sources:** [jesse/routes/__init__.py:81-108]()

#### `set_data_routes(routes)`

Configures additional market data routes that don't execute strategies. It creates `Route` objects with `strategy_name=None`. [jesse/routes/__init__.py:113]()

**Sources:** [jesse/routes/__init__.py:110-113]()

### Properties

#### `formatted_routes`

Returns trading routes as a list of dictionaries, mapping internal `Route` objects to the standard route format. [jesse/routes/__init__.py:116-129]()

#### `formatted_data_routes`

Returns data-only routes without the strategy field. [jesse/routes/__init__.py:132-141]()

#### `all_formatted_routes`

Concatenates `formatted_routes + formatted_data_routes` for a complete route list. [jesse/routes/__init__.py:144-145]()

---

## Trading Routes vs Data Routes

### Conceptual Distinction

```mermaid
graph LR
    subgraph "Trading Routes"
        TR1["Route 1<br/>Binance BTC-USDT 5m<br/>Strategy: TrendFollow"]
        TR2["Route 2<br/>Binance ETH-USDT 15m<br/>Strategy: MeanRevert"]
    end
    
    subgraph "Data Routes"
        DR1["Data Route 1<br/>Binance BTC-USDT 1m<br/>No Strategy"]
        DR2["Data Route 2<br/>Binance LINK-USDT 5m<br/>No Strategy"]
    end
    
    subgraph "Capabilities"
        C1["Can open/close positions"]
        C2["Execute strategy logic"]
        C3["Submit orders"]
    end
    
    subgraph "Data Only"
        D1["Provide candle data"]
        D2["Calculate indicators"]
        D3["Read-only access"]
    end
    
    TR1 --> C1
    TR1 --> C2
    TR1 --> C3
    TR2 --> C1
    TR2 --> C2
    TR2 --> C3
    
    DR1 --> D1
    DR1 --> D2
    DR1 --> D3
    DR2 --> D1
    DR2 --> D2
    DR2 --> D3
```

**Trading Routes:**
- Execute a strategy instance. [jesse/routes/__init__.py:108]()
- Can open and close positions.
- Submit orders to exchanges.
- Generate trades and metrics.
- Must be unique per exchange-symbol pair. [jesse/routes/__init__.py:29-41]()

**Data Routes:**
- Provide additional market data. [jesse/routes/__init__.py:113]()
- Used for indicator calculations across symbols/timeframes.
- Cannot execute trades (no strategy assigned).
- Multiple data routes can reference the same exchange-symbol with different timeframes.

**Sources:** [jesse/routes/__init__.py:11-41](), [jesse/routes/__init__.py:110-113]()

---

## Route Initialization and Validation

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant router as "router<br/>(RouterClass)"
    participant set_routes as "set_routes()"
    participant config as "config"
    
    User->>router: initiate(routes, data_routes)
    router->>set_routes: set_routes(routes)
    
    set_routes->>set_routes: _reset()
    set_routes->>set_routes: Validate strategy files exist
    
    alt Strategy file not found
        set_routes-->>User: raise InvalidRoutes
    end
    
    set_routes->>set_routes: Create Route objects
    set_routes-->>router: routes list populated
    
    router->>router: set_data_routes(data_routes)
    
    router->>router: Validate no duplicate exchange-symbol
    
    alt Duplicate found
        router-->>User: raise InvalidRoutes
    end
    
    router->>router: Validate same quote asset
    
    alt Different quote assets
        router-->>User: raise InvalidRoutes
    end
    
    router->>config: Set considering_candles
    router->>config: Set considering_exchanges
    router->>config: Set considering_symbols
    router->>config: Set considering_timeframes
    router->>config: Set trading_exchanges
    router->>config: Set trading_symbols
    router->>config: Set trading_timeframes
    
    router-->>User: Initialization complete
```

**Sources:** [jesse/routes/__init__.py:18-80]()

### Validation Rules

#### 1. Strategy File Existence

When a strategy is provided as a string, the router validates that the strategy directory and `__init__.py` file exist. [jesse/routes/__init__.py:88-106]()

**Sources:** [jesse/routes/__init__.py:88-106]()

#### 2. No Duplicate Exchange-Symbol Pairs

Each `(exchange, symbol)` combination can appear only once in trading routes. [jesse/routes/__init__.py:29-41]()

**Sources:** [jesse/routes/__init__.py:29-41]()

#### 3. Consistent Quote Asset

All trading routes must use the same quote currency. This is required for correct performance metric calculations. [jesse/routes/__init__.py:45-48]()

**Sources:** [jesse/routes/__init__.py:45-48]()

---

## Configuration Mapping

The `initiate()` method populates the `config['app']` dictionary based on the provided routes. This acts as the global registry for the framework's data loaders and execution loops. [jesse/routes/__init__.py:72-79]()

| Config Key | Type | Description |
|------------|------|-------------|
| `considering_candles` | `tuple` | All `(exchange, symbol)` pairs requiring data. [jesse/routes/__init__.py:72]() |
| `considering_exchanges` | `tuple` | Unique list of all exchanges used. [jesse/routes/__init__.py:73]() |
| `considering_symbols` | `tuple` | Unique list of all symbols used. [jesse/routes/__init__.py:75]() |
| `considering_timeframes` | `tuple` | Unique list of all timeframes (including `'1m'`). [jesse/routes/__init__.py:76]() |
| `trading_exchanges` | `tuple` | Exchanges where strategies are active. [jesse/routes/__init__.py:77]() |
| `trading_symbols` | `tuple` | Symbols where strategies are active. [jesse/routes/__init__.py:78]() |
| `trading_timeframes` | `tuple` | Timeframes where strategies are active. [jesse/routes/__init__.py:79]() |

**Sources:** [jesse/routes/__init__.py:50-80]()

---

## Helper Functions and Utilities

### Route-Related Helpers

```mermaid
graph LR
    subgraph "jesse.helpers"
        app_currency["app_currency()<br/>Get settlement currency"]
        quote_asset["quote_asset(symbol)<br/>Extract quote currency"]
        base_asset["base_asset(symbol)<br/>Extract base currency"]
    end
    
    subgraph "Usage Context"
        metrics["Metrics calculation"]
        validation["Route validation"]
    end
    
    app_currency --> metrics
    quote_asset --> validation
    base_asset --> validation
```

**Sources:** [jesse/helpers.py:26-32](), [jesse/helpers.py:45-46](), [jesse/helpers.py:141-142]()

#### `app_currency()`

Returns the settlement currency for the application based on the first trading route. It checks the `exchange_info` for a `settlement_currency` or defaults to the quote asset of the symbol. [jesse/helpers.py:26-32]()

**Sources:** [jesse/helpers.py:26-32]()

#### `quote_asset(symbol)` / `base_asset(symbol)`

Extracts assets from the dash-separated symbol (e.g., `BTC-USDT`). [jesse/helpers.py:45-46](), [jesse/helpers.py:141-142]()

**Sources:** [jesse/helpers.py:45-46](), [jesse/helpers.py:141-142]()

---

## Integration with Store

When routes are configured, the `store` (a `StoreClass` singleton) is typically reset to ensure that the internal state objects like `CandlesState`, `PositionsState`, and `OrdersState` are synchronized with the new route configuration. [jesse/store/__init__.py:29-40]()

```python
from jesse.routes import router
from jesse.store import store

router.initiate(trading_routes, data_routes)
store.reset()
```

**Sources:** [jesse/store/__init__.py:29-42](), [tests/test_router.py:19-22]()

---

# Page: Strategy Lifecycle

# Strategy Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/TestMetrics1/__init__.py](jesse/strategies/TestMetrics1/__init__.py)
- [jesse/strategies/TestOrderValueProperty/__init__.py](jesse/strategies/TestOrderValueProperty/__init__.py)
- [jesse/strategies/TestOrdersAreSortedBeforeExecution/__init__.py](jesse/strategies/TestOrdersAreSortedBeforeExecution/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_completed_trade.py](tests/test_completed_trade.py)
- [tests/test_conflicting_orders.py](tests/test_conflicting_orders.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_order.py](tests/test_order.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)
- [tests/test_state_candle.py](tests/test_state_candle.py)

</details>



The `Strategy` class is the central engine of the Jesse framework. It is an abstract base class (`ABC`) that defines the execution flow, state management, and interaction with the broker for every trading strategy.

## Strategy Class Architecture

Every user-defined strategy must inherit from the `Strategy` class. Upon initialization, it generates a unique ID and sets up the necessary components for trading, including the `Broker` and `Position` objects.

```mermaid
classDiagram
    class "Strategy" {
        +id: str
        +name: str
        +symbol: str
        +exchange: str
        +timeframe: str
        +vars: dict
        +position: Position
        +broker: Broker
        +buy: tuple
        +sell: tuple
        +stop_loss: tuple
        +take_profit: tuple
        +_execute()
        +_check()
        +before()
        +after()
        +should_long() bool
        +should_short() bool
        +go_long()
        +go_short()
    }
    class "Broker" {
        +buy_at()
        +sell_at()
        +reduce_position_at()
        +cancel_all_orders()
    }
    class "Position" {
        +qty: float
        +entry_price: float
        +type: str
        +is_open: bool
    }
    Strategy --> Broker : uses
    Strategy --> Position : manages
```
Sources: [jesse/strategies/Strategy.py:25-81](), [jesse/services/broker.py:10-15]()

### Core Attributes
- **Trading Variables**: `buy`, `sell`, `stop_loss`, and `take_profit` are used to communicate intended orders to the framework. Jesse compares these against internal "shadow" variables (e.g., `_buy`) to detect changes and automate order submission/cancellation. [jesse/strategies/Strategy.py:49-56]()
- **State Tracking**: `vars` is a dictionary provided for users to store custom state across candles. [jesse/strategies/Strategy.py:40]()
- **ML Integration**: Built-in methods like `record_features()` and `record_label()` allow strategies to gather data for machine learning models. [jesse/strategies/Strategy.py:93-132]()

## Execution Flow (_check and _execute)

The lifecycle is driven by the `_check()` method, which is called on every new candle update. This method orchestrates the sequence of user hooks and internal state updates.

```mermaid
flowchart TD
    Start["New Candle Update"] --> Before["before() Hook"]
    Before --> CheckFilters{"Filters Pass?"}
    
    CheckFilters -- No --> After["after() Hook"]
    CheckFilters -- Yes --> PosState{"Position State"}
    
    PosState -- Closed --> EntrySignals{"should_long() or\nshould_short()?"}
    PosState -- Open --> UpdatePos["update_position()"]
    
    EntrySignals -- Long --> GoLong["go_long()"]
    EntrySignals -- Short --> GoShort["go_short()"]
    EntrySignals -- None --> After
    
    GoLong --> ProcessOrders["_process_orders()"]
    GoShort --> ProcessOrders
    UpdatePos --> ProcessOrders
    
    ProcessOrders --> After
    After --> End["End Lifecycle"]
```
Sources: [jesse/strategies/Strategy.py:742-821](), [jesse/strategies/Strategy.py:481-505]()

### Execution Sequence
1. **`before()`**: Executed at the very beginning of every candle. Ideal for updating custom indicators or variables. [jesse/strategies/Strategy.py:570-571]()
2. **Filter Validation**: If `filters()` are defined, they are checked. If any filter returns `False`, entry signals are ignored. [jesse/strategies/Strategy.py:481-505]()
3. **Decision Logic**:
    - If no position is open: `should_long()` and `should_short()` are evaluated. If true, `go_long()` or `go_short()` is called to set order variables. [jesse/strategies/Strategy.py:760-785]()
    - If a position is open: `update_position()` is called, allowing the strategy to adjust stops, take profits, or add/reduce the position. [jesse/strategies/Strategy.py:814-819]()
4. **`after()`**: Executed at the end of the lifecycle, after orders have been processed. [jesse/strategies/Strategy.py:579-580]()

## Order and Position Callbacks

Jesse provides several "hooks" or callbacks that trigger automatically when the state of a trade or order changes.

### Position Callbacks
These methods allow strategies to react to execution results:
- **`on_open_position(order)`**: Called when a new position is opened. [jesse/strategies/Strategy.py:588-589]()
- **`on_increased_position(order)`**: Called when adding to an existing position. [jesse/strategies/Strategy.py:597-598]()
- **`on_reduced_position(order)`**: Called when partially closing a position. [jesse/strategies/Strategy.py:606-607]()
- **`on_close_position(order, closed_trade)`**: Called when a position is fully closed. [jesse/strategies/Strategy.py:616-617]()

### Order Callbacks
- **`on_cancel(order)`**: Triggered when an order is cancelled. [jesse/strategies/Strategy.py:633-634]()
- **`on_reduced_count` / `on_increased_count`**: Internal counters track how many times a position was modified. [jesse/strategies/Strategy.py:42-43]()

## Broker Interface

The `Broker` class acts as the bridge between the `Strategy` and the `API`. It validates quantities and prices before routing orders to the exchange drivers.

| Method | Description | Source |
|--------|-------------|--------|
| `buy_at(qty, price)` | Submits a limit buy order. | [jesse/services/broker.py:63-76]() |
| `sell_at_market(qty)` | Submits a market sell order. | [jesse/services/broker.py:24-34]() |
| `reduce_position_at(qty, price, current_price)` | Intelligently chooses between LIMIT, MARKET, or STOP based on price relative to current market. | [jesse/services/broker.py:78-131]() |
| `cancel_all_orders()` | Cancels all active orders for the symbol. | [jesse/services/broker.py:157-158]() |

## Data Flow: Strategy to API

This diagram illustrates how a command in the Strategy space translates into a system-level API call.

```mermaid
sequenceDiagram
    participant S as Strategy (User Code)
    participant B as Broker (Service)
    participant A as API (Service)
    participant D as Sandbox/Live Driver
    
    S->>S: sets self.buy = (10, 50000)
    S->>B: _process_orders() calls broker.buy_at(10, 50000)
    B->>B: _validate_qty(10)
    B->>A: limit_order(exchange, symbol, 10, 50000, 'buy')
    A->>D: drivers[exchange].limit_order(...)
```
Sources: [jesse/strategies/Strategy.py:346-390](), [jesse/services/broker.py:63-76](), [jesse/services/api.py:48-60]()

## Summary of Lifecycle Methods

| Method | Role | Implementation |
|--------|------|----------------|
| `should_long()` | Entry Signal | Required |
| `go_long()` | Entry Execution | Required |
| `should_short()` | Entry Signal | Optional |
| `go_short()` | Entry Execution | Optional |
| `update_position()` | Exit/Management | Optional |
| `before()` | Pre-process | Optional |
| `after()` | Post-process | Optional |
| `filters()` | Entry Constraints | Optional |

Sources: [jesse/strategies/Strategy.py:507-568]()

---

# Page: Position Management

# Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/services/closed_trade_service.py](jesse/services/closed_trade_service.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestCannotSpendMoreThanAvailableBalance/__init__.py](jesse/strategies/TestCannotSpendMoreThanAvailableBalance/__init__.py)
- [jesse/strategies/TestCapitalPropertyRaisesNotImplementedError/__init__.py](jesse/strategies/TestCapitalPropertyRaisesNotImplementedError/__init__.py)
- [jesse/strategies/TestFuturesExchangeAvailableMargin/__init__.py](jesse/strategies/TestFuturesExchangeAvailableMargin/__init__.py)
- [jesse/strategies/TestLiquidationInIsolatedModeForLongTrade/__init__.py](jesse/strategies/TestLiquidationInIsolatedModeForLongTrade/__init__.py)
- [jesse/strategies/TestLiquidationInIsolatedModeForShortTrade/__init__.py](jesse/strategies/TestLiquidationInIsolatedModeForShortTrade/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/strategies/TestPortfolioValue/__init__.py](jesse/strategies/TestPortfolioValue/__init__.py)
- [jesse/strategies/TestPositions/__init__.py](jesse/strategies/TestPositions/__init__.py)
- [jesse/strategies/TestReduceOnlyMarketOrders/__init__.py](jesse/strategies/TestReduceOnlyMarketOrders/__init__.py)
- [jesse/strategies/TestWalletBalance/__init__.py](jesse/strategies/TestWalletBalance/__init__.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)

</details>



Position management in Jesse is a critical system that tracks, updates, and manages trading positions throughout their lifecycle. This document details how positions are represented, their states, and how they interact with orders and strategies.

## Overview of Position Management

Jesse's position management system allows traders to track current positions, calculate profits/losses, manage risk parameters, and modify positions in response to market conditions. The system is built around the `Position` class, which maintains the state of each position, and integrates closely with the `Strategy` and `Order` classes.

```mermaid
flowchart TD
    A["Strategy"] --> |"manages"| B["Position"]
    C["Order"] --> |"affects"| B
    B --> |"updates"| D["PnL & Metrics"]
    B --> |"informs"| E["Risk Management"]
    B --> |"triggers"| F["Strategy Events"]
    
    subgraph "Position States"
        G["Open Position"]
        H["Close Position"]
        I["Increased Position"]
        J["Reduced Position"]
    end

    B --- "Position States"
```

Sources: [jesse/models/Position.py:6-262](), [jesse/services/position_service.py:145-210]()

## Position Class

The `Position` class is the central component that represents and tracks a position for a specific exchange and symbol pair. It maintains essential attributes like entry price, quantity, and current market price.

```mermaid
classDiagram
    class Position {
        +id: str
        +exchange_name: str
        +symbol: str
        +entry_price: float
        +exit_price: float
        +current_price: float
        +qty: float
        +previous_qty: float
        +opened_at: int
        +closed_at: int
        +is_open: bool
        +is_close: bool
        +is_long: bool
        +is_short: bool
        +value: float
        +pnl: float
        +roi: float
        +liquidation_price: float
    }
```

Sources: [jesse/models/Position.py:6-262]()

### Position Initialization

When a position is created via `position_service.create_position`, it is initially in a closed state with zero quantity. During initialization, it is associated with an exchange instance from the `Store`.

```python
# Position initialization via service
p = position_service.create_position('Binance', 'BTC-USDT', {
    'current_price': 50000,
    'qty': 0
})
```

Sources: [jesse/services/position_service.py:21-28](), [jesse/models/Position.py:24-30]()

### Key Position Properties

The `Position` class provides several properties to determine position state and metrics:

| Property | Description |
|----------|-------------|
| `type` | Returns 'long', 'short', or 'close' based on `qty` and `_min_qty` |
| `value` | Current value of the open position in the quote currency (`abs(current_price * qty)`) |
| `pnl` | Profit/Loss calculated as the difference between current value and cost |
| `roi` | Return on Investment in percentage (`pnl / total_cost * 100`) |
| `is_open` | Returns `True` if `type` is 'long' or 'short' |
| `is_close` | Returns `True` if `type` is 'close' |
| `leverage` | Current leverage (returns 1 for spot; strategy leverage for futures) |
| `liquidation_price` | Price at which the position gets liquidated (isolated margin) |

Sources: [jesse/models/Position.py:77-232]()

## Position Lifecycle

Positions go through several state transitions. These transitions are managed by the `position_service` through mutating functions that update the `Position` object's internal state.

```mermaid
stateDiagram-v2
    [*] --> Closed: initialize_positions_state()
    Closed --> Open: _mutating_open()
    Open --> Open: _mutating_increase()
    Open --> Open: _mutating_reduce()
    Open --> Closed: _mutating_close()
    Closed --> [*]
```

Sources: [jesse/services/position_service.py:31-140]()

### Opening a Position

A position is opened when an order is executed and the current position quantity is zero. The `_mutating_open` function sets the `entry_price` and `opened_at` timestamp.

```python
def _mutating_open(position: Position, qty: float, price: float) -> None:
    position.entry_price = price
    position.exit_price = None
    if position._can_mutate_qty:
        _update_qty(position, qty, operation='set')
    position.opened_at = jh.now_to_timestamp()
    _open(position)
```

Sources: [jesse/services/position_service.py:102-115]()

### Modifying a Position

Positions are modified through two primary operations:

1.  **Increasing Position Size**: Recalculates the average `entry_price` using `jh.estimate_average_price`.
2.  **Reducing Position Size**: Decreases the quantity. In futures mode, this also realizes PNL via `position.exchange.add_realized_pnl`.

Sources: [jesse/services/position_service.py:61-100]()

### Closing a Position

A position is closed when its quantity is reduced to zero. `_mutating_close` sets the `exit_price`, updates `closed_at`, and resets the `entry_price` to `None`.

Sources: [jesse/services/position_service.py:31-55]()

## Position Management Logic

The lifecycle of a position is driven by the execution of orders. The `position_service.on_executed_order` function acts as the primary router for state changes.

```mermaid
flowchart TD
    A["order_service.execute_order()"] --> B["position_service.on_executed_order()"]
    B --> C{Current Position Qty?}
    C -->|0| D["_mutating_open()"]
    C -->|Non-Zero| E{Order Side vs Position?}
    E -->|Same Side| F["_mutating_increase()"]
    E -->|Opposite Side| G{Full or Partial?}
    G -->|Partial| H["_mutating_reduce()"]
    G -->|Full| I["_mutating_close()"]
    
    D --> J["closed_trade_service.open_trade()"]
    I --> K["closed_trade_service.close_trade()"]
```

Sources: [jesse/services/order_service.py:96-98](), [jesse/services/position_service.py:145-210](), [jesse/services/closed_trade_service.py:65-91]()

### Detection Logic in Backtesting

In backtesting, the logic determines the transition by comparing the current quantity with the order quantity:

*   **Open**: `position.qty == 0` [jesse/services/position_service.py:185]()
*   **Close**: `sum_floats(position.qty, qty) == 0` [jesse/services/position_service.py:189]()
*   **Increase**: `position.qty * qty > 0` [jesse/services/position_service.py:192]()
*   **Reduce**: `position.qty * qty < 0` [jesse/services/position_service.py:195]()

## PNL Calculations

Jesse calculates both Unrealized and Realized PNL.

### Unrealized PNL
The `Position.pnl` property calculates floating profit based on the difference between the `value` (current price * quantity) and the cost (entry price * quantity).

```python
# jesse/models/Position.py:161-163
diff = self.value - abs(self.entry_price * self.qty)
return -diff if self.type == 'short' else diff
```

### Realized PNL
Realized PNL is calculated when a position is reduced or closed. The `closed_trade_service` handles the transition of a position into a `ClosedTrade` model, where final PNL (including fees) is stored.

Sources: [jesse/models/Position.py:146-164](), [jesse/services/closed_trade_service.py:91-121](), [jesse/models/ClosedTrade.py:110-120]()

## Leverage and Risk Parameters

### Liquidation Price (Isolated Mode)
For futures trading in isolated mode, the liquidation price is calculated based on the entry price and the initial margin rate ($1 / leverage$).

*   **Long**: $EntryPrice \times (1 - InitialMarginRate + 0.004)$
*   **Short**: $EntryPrice \times (1 + InitialMarginRate - 0.004)$

Sources: [jesse/models/Position.py:223-229]()

### Bankruptcy Price
The bankruptcy price is the theoretical price where the position's margin is entirely depleted ($PNL = -Margin$).

Sources: [jesse/models/Position.py:239-245]()

## Position State Storage

Positions are stored in the `PositionsState` within the global `Store`. Each trading pair (Exchange-Symbol) has its own `Position` object initialized at the start of the session.

```python
# jesse/services/position_service.py:14-18
def initialize_positions_state() -> None:
    for exchange in config['app']['trading_exchanges']:
        for symbol in config['app']['trading_symbols']:
            key: str = f'{exchange}-{symbol}'
            store.positions.storage[key] = create_position(exchange, symbol)
```

Sources: [jesse/services/position_service.py:14-19](), [jesse/store/state_positions.py]() (referenced via store.positions)

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/closed_trade_controller.py](jesse/controllers/closed_trade_controller.py)
- [jesse/controllers/order_controller.py](jesse/controllers/order_controller.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/repositories/closed_trade_repository.py](jesse/repositories/closed_trade_repository.py)
- [jesse/repositories/order_repository.py](jesse/repositories/order_repository.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Test29/__init__.py](jesse/strategies/Test29/__init__.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestBalanceAndFeeReductionWorksCorrectlyInSpotModeInBothBuyAndSellOrders/__init__.py](jesse/strategies/TestBalanceAndFeeReductionWorksCorrectlyInSpotModeInBothBuyAndSellOrders/__init__.py)
- [jesse/strategies/TestBalancesAreHandledCorrectlyForCancellingOrdersInSpot/__init__.py](jesse/strategies/TestBalancesAreHandledCorrectlyForCancellingOrdersInSpot/__init__.py)
- [jesse/strategies/TestCanSubmitStopLossOrderWithSizeEqualToCurrentPositionQty/__init__.py](jesse/strategies/TestCanSubmitStopLossOrderWithSizeEqualToCurrentPositionQty/__init__.py)
- [jesse/strategies/TestCanSubmitStopLossOrderWithSizeLessThanCurrentPositionQty/__init__.py](jesse/strategies/TestCanSubmitStopLossOrderWithSizeLessThanCurrentPositionQty/__init__.py)
- [jesse/strategies/TestCanSubmitTakeProfitAndStopLossAtSameTimeInSpot/__init__.py](jesse/strategies/TestCanSubmitTakeProfitAndStopLossAtSameTimeInSpot/__init__.py)
- [jesse/strategies/TestCanSubmitTakeProfitOrderWithSizeEqualToCurrentPositionQty/__init__.py](jesse/strategies/TestCanSubmitTakeProfitOrderWithSizeEqualToCurrentPositionQty/__init__.py)
- [jesse/strategies/TestCanSubmitTakeProfitOrderWithSizeLessThanCurrentPositionQty/__init__.py](jesse/strategies/TestCanSubmitTakeProfitOrderWithSizeLessThanCurrentPositionQty/__init__.py)
- [jesse/strategies/TestClosedTradeAfterExitingTrade/__init__.py](jesse/strategies/TestClosedTradeAfterExitingTrade/__init__.py)
- [jesse/strategies/TestMarketOrderForLowPriceDifference/__init__.py](jesse/strategies/TestMarketOrderForLowPriceDifference/__init__.py)
- [jesse/strategies/TestOrderIsStopLossProperty/__init__.py](jesse/strategies/TestOrderIsStopLossProperty/__init__.py)
- [jesse/strategies/TestOrderIsTakeProfitProperty/__init__.py](jesse/strategies/TestOrderIsTakeProfitProperty/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/strategies/TestStopOrderShouldConsiderExecutedTakeProfitOrdersInSpot/__init__.py](jesse/strategies/TestStopOrderShouldConsiderExecutedTakeProfitOrdersInSpot/__init__.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)

</details>



The Order Management system in Jesse is responsible for creating, submitting, executing, and tracking trading orders across both backtesting and live trading modes. This component serves as the bridge between trading strategies and exchanges, handling the lifecycle of orders from creation to completion.

For information about how positions are tracked and managed, see [Position Management](3.3).

## Order Model

The foundation of the Order Management system is the `Order` class which represents individual trading orders. In Jesse, `Order` is a database model that inherits from Peewee's `Model`, allowing for persistence in live trading and paper trading modes.

```mermaid
classDiagram
    class Order {
        +UUID id
        +str exchange_id
        +str symbol
        +str exchange
        +str side
        +str type
        +float qty
        +float filled_qty
        +float price
        +str status
        +bool reduce_only
        +int created_at
        +int executed_at
        +is_active() bool
        +is_canceled() bool
        +is_executed() bool
        +is_partially_filled() bool
        +is_queued() bool
        +remaining_qty() float
    }
    class OrderRepository {
        +create(order_data) Order
        +update(order) None
        +store_or_update(order) None
    }
    Order -- OrderRepository : "Persisted by"
```

The `Order` class maintains various properties to track its state and meta-information:

| Property | Description |
|----------|-------------|
| `id` | Unique UUID identifier generated by Jesse [jesse/models/Order.py:14]() |
| `exchange_id` | ID assigned by the exchange (used in live trading) [jesse/models/Order.py:19]() |
| `trade_id` | Links the order to a specific `ClosedTrade` [jesse/models/Order.py:15]() |
| `side` | "buy" or "sell" [jesse/models/Order.py:24]() |
| `type` | "MARKET", "LIMIT", etc. [jesse/models/Order.py:25]() |
| `status` | Current state (ACTIVE, QUEUED, EXECUTED, etc.) [jesse/models/Order.py:30]() |
| `submitted_via` | Source of order (e.g., STOP_LOSS, TAKE_PROFIT) [jesse/models/Order.py:37]() |
| `jesse_submitted` | Boolean indicating if Jesse (vs exchange UI) created it [jesse/models/Order.py:36]() |

Sources: [jesse/models/Order.py:12-40](), [jesse/repositories/order_repository.py:14-57]()

## Order Lifecycle and State Transitions

Orders progress through a defined set of states managed by the `order_service`.

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: "create_order()"
    ACTIVE --> QUEUED: "queue_order() (Live mode)"
    QUEUED --> ACTIVE: "resubmit_order()"
    ACTIVE --> EXECUTED: "execute_order()"
    ACTIVE --> PARTIALLY_FILLED: "execute_order_partially()"
    PARTIALLY_FILLED --> EXECUTED: "Remaining filled"
    ACTIVE --> CANCELED: "cancel_order()"
    PARTIALLY_FILLED --> CANCELED: "Remaining canceled"
    EXECUTED --> [*]
    CANCELED --> [*]

    note right of QUEUED
        Used in live mode when price 
        is too far from market
    end note
```

### State Definitions
- **ACTIVE**: The order is open and waiting for fill [jesse/models/Order.py:61-62]().
- **QUEUED**: Specific to live trading; the strategy has submitted it, but the exchange driver is waiting for better price conditions before sending it to the API [jesse/models/Order.py:72-80]().
- **PARTIALLY_FILLED**: The order has been partially executed. `filled_qty` reflects the executed amount [jesse/models/Order.py:95-96]().
- **EXECUTED**: The order is fully filled. This triggers position updates and trade accounting [jesse/models/Order.py:87-88]().

Sources: [jesse/models/Order.py:56-100](), [jesse/services/order_service.py:50-103](), [jesse/services/order_service.py:163-186]()

## Order Execution Flow

When an order is executed (either in simulation or live via exchange websocket), `order_service.execute_order()` orchestrates the update across the system.

```mermaid
sequenceDiagram
    participant OS as order_service
    participant O as Order Entity
    participant CTS as closed_trade_service
    participant EX as ExchangeState
    participant PS as position_service
    participant P as Position Entity

    OS->>O: Update status to EXECUTED
    OS->>O: Set executed_at and fee
    OS->>CTS: add_executed_order(order)
    Note over CTS: Add to buy_orders/sell_orders DynamicNumpyArrays
    OS->>EX: on_order_execution(order)
    OS->>PS: on_executed_order(position, order)
    PS->>P: _mutating_increase/reduce/open/close()
```

### Key Execution Logic
1. **Fee Calculation**: In backtesting, fees are calculated based on the exchange configuration [jesse/services/order_service.py:74-78]().
2. **Trade Accounting**: Executed orders are passed to `closed_trade_service`, which updates the `buy_orders` and `sell_orders` arrays in the `ClosedTrade` model [jesse/services/order_service.py:91](), [jesse/models/ClosedTrade.py:50-51]().
3. **Position Mutation**: The `position_service` determines if the order opens, increases, reduces, or closes a position and updates the `Position` model's `qty` and `entry_price` [jesse/services/position_service.py:145-200]().

Sources: [jesse/services/order_service.py:50-99](), [jesse/services/position_service.py:145-174](), [jesse/models/ClosedTrade.py:159-200]()

## State Management (`OrdersState`)

The `OrdersState` object (found in `store.orders`) maintains the in-memory representation of orders during a session.

- **`storage`**: A dictionary where keys are `{exchange}-{symbol}` and values are lists of all orders (active and inactive) [jesse/store/state_orders.py:14]().
- **`active_storage`**: A subset containing only active orders for faster lookup [jesse/store/state_orders.py:15]().
- **`to_execute`**: A list used in backtesting/simulation to store market orders that should be executed at the next possible opportunity [jesse/store/state_orders.py:12]().

Sources: [jesse/store/state_orders.py:9-16](), [jesse/store/state_orders.py:33-50]()

## Database Persistence

Jesse uses the `order_repository` to synchronize the in-memory state with the database. This is critical for live trading and session recovery.

- **`create()`**: Inserts a new order record [jesse/repositories/order_repository.py:14-57]().
- **`update()`**: Updates an existing order's status, filled quantity, and execution time [jesse/repositories/order_repository.py:67-122]().
- **`store_or_update()`**: A helper that checks for an existing `exchange_id` or `id` before deciding to insert or update [jesse/repositories/order_repository.py:124-197]().

Sources: [jesse/repositories/order_repository.py:1-197](), [jesse/models/Order.py:41-46]()

## Integration with Closed Trades

Orders are the building blocks of a `ClosedTrade`. A trade is considered complete when a position is opened and subsequently closed.

```mermaid
graph LR
    subgraph "Trade Entity Space"
        CT[ClosedTrade Model]
        O1[Order 1: Entry]
        O2[Order 2: Exit]
    end

    CT -->|has many| O1
    CT -->|has many| O2
    O1 -->|linked via| TID[trade_id]
    O2 -->|linked via| TID
```

- **`populate_order_arrays()`**: When loading a trade from the database, Jesse reconstructs the `buy_orders` and `sell_orders` arrays from the associated `Order` records [jesse/repositories/closed_trade_repository.py:19-40]().
- **PNL Calculation**: `ClosedTrade` calculates its PNL by iterating through its orders and subtracting the sum of `order.fee` [jesse/models/ClosedTrade.py:102-120]().

Sources: [jesse/models/ClosedTrade.py:102-120](), [jesse/repositories/closed_trade_repository.py:19-40](), [jesse/models/Order.py:15]()

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)

</details>



This page provides a comprehensive guide to developing trading strategies in Jesse. It covers the core `Strategy` base class, its lifecycle, required and optional methods, and how strategies interact with the trading system. For specific topics: creating and managing strategies via CLI/API, see [Creating and Managing Strategies](#4.1); for technical indicators usage, see [Technical Indicators](#4.2); for detailed order submission methods, see [Broker Interface and Order Submission](#4.3).

---

## Strategy Base Class

All trading strategies in Jesse must inherit from the `Strategy` abstract base class. This class provides the framework for defining entry/exit logic, managing positions, and interacting with market data.

**Class Definition**: `jesse.strategies.Strategy` [jesse/strategies/Strategy.py:25]()

The Strategy class is initialized with core attributes and provides access to:
- Current and historical price data (`candles`, `current_candle`, `price`)
- Position information (`position`, `is_long`, `is_short`, `is_close`)
- Order management (`buy`, `sell`, `stop_loss`, `take_profit`)
- Broker interface for submitting orders (`broker`)
- Technical indicators (`jesse.indicators`)
- Market context (`exchange`, `symbol`, `timeframe`)
- Machine Learning data recording (`record_features`, `record_label`) [jesse/strategies/Strategy.py:93-135]()

Sources: [jesse/strategies/Strategy.py:25-135]()

---

## Required vs Optional Methods

### Required Methods

Every strategy must implement these abstract methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `should_long()` | `bool` | Determines if the strategy should open a long position |
| `go_long()` | `None` | Defines the entry orders for a long position by setting `self.buy` |

### Optional Methods

| Method | Return Type | Purpose | Default Behavior |
|--------|-------------|---------|------------------|
| `should_short()` | `bool` | Determines if the strategy should open a short position | Returns `False` |
| `go_short()` | `None` | Defines the entry orders for a short position | Does nothing |
| `should_cancel_entry()` | `bool` | Whether to cancel pending entry orders | Returns `True` |
| `before()` | `None` | Executes before strategy logic on each candle | Does nothing |
| `after()` | `None` | Executes after strategy logic on each candle | Does nothing |
| `update_position()` | `None` | Updates stop-loss/take-profit while position is open | Does nothing |
| `on_open_position(order)` | `None` | Callback when position opens | Does nothing |
| `on_close_position(order)` | `None` | Callback when position closes | Does nothing |
| `on_increased_position(order)` | `None` | Callback when position size increases | Does nothing |
| `on_reduced_position(order)` | `None` | Callback when position size reduces | Does nothing |
| `on_cancel()` | `None` | Callback when entry orders are cancelled | Does nothing |
| `filters()` | `list` | Returns list of filter functions to validate entries | Returns `[]` |
| `hyperparameters()` | `list` | Defines optimizable parameters | Returns `[]` |
| `terminate()` | `None` | Cleanup logic at backtest end | Does nothing |

Sources: [jesse/strategies/Strategy.py:6-20](), [jesse/services/strategy_handler/ExampleStrategy/__init__.py:6-19]()

---

## Strategy Lifecycle

The strategy execution follows a well-defined lifecycle on each new candle:

```mermaid
flowchart TD
    NewCandle["New Candle Received"]
    Before["before() method"]
    CheckPosition{"Position Open?"}
    
    UpdatePos["update_position() method"]
    DetectMod["_detect_and_handle_entry_and_exit_modifications()"]
    
    CheckClose{"Position Closed?"}
    ShouldCancel{"should_cancel_entry()?"}
    CancelOrders["Cancel Entry Orders"]
    OnCancel["on_cancel() callback"]
    
    CheckEntry{"Has Entry Orders?"}
    ShouldLong["should_long()"]
    ShouldShort["should_short()"]
    
    ExecLong["_execute_long()"]
    GoLong["go_long() method"]
    PrepBuy["Prepare buy orders"]
    ExecFilters["Execute filters()"]
    SubmitBuy["Submit buy orders"]
    
    ExecShort["_execute_short()"]
    GoShort["go_short() method"]
    PrepSell["Prepare sell orders"]
    SubmitSell["Submit sell orders"]
    
    After["after() method"]
    Done["Done"]
    
    NewCandle --> Before
    Before --> CheckPosition
    
    CheckPosition -->|Yes| UpdatePos
    UpdatePos --> DetectMod
    DetectMod --> After
    
    CheckPosition -->|No| CheckClose
    CheckClose -->|Has Entry Orders| ShouldCancel
    CheckClose -->|No Entry Orders| CheckEntry
    
    ShouldCancel -->|True| CancelOrders
    CancelOrders --> OnCancel
    OnCancel --> CheckEntry
    ShouldCancel -->|False| After
    
    CheckEntry -->|No| ShouldLong
    CheckEntry -->|Yes| After
    
    ShouldLong -->|True| ExecLong
    ShouldLong -->|False| ShouldShort
    
    ExecLong --> GoLong
    GoLong --> PrepBuy
    PrepBuy --> ExecFilters
    ExecFilters -->|Pass| SubmitBuy
    ExecFilters -->|Fail| After
    SubmitBuy --> After
    
    ShouldShort -->|True| ExecShort
    ShouldShort -->|False| After
    
    ExecShort --> GoShort
    GoShort --> PrepSell
    PrepSell --> ExecFilters
    SubmitSell --> After
    
    After --> Done
```

**Key Execution Points**:

1. **Before Phase**: The `before()` method executes first, allowing pre-processing or indicator calculations.
2. **Position Management**: If position is open, `update_position()` is called to modify stop-loss/take-profit.
3. **Entry Cancellation**: If position is closed but entry orders exist, `should_cancel_entry()` determines whether to cancel them.
4. **Entry Signal Detection**: If no position and no entry orders, `should_long()` and `should_short()` are checked.
5. **Order Definition**: If entry signal fires, `go_long()` or `go_short()` defines the orders via `self.buy` or `self.sell`.
6. **Filter Validation**: The `filters()` list is executed; any filter returning `False` prevents order submission.
7. **Order Submission**: Valid orders are submitted to the broker.
8. **After Phase**: The `after()` method executes last for any cleanup or logging.

Sources: [jesse/strategies/Strategy.py:76-81](), [jesse/services/strategy_handler/ExampleStrategy/__init__.py:6-19]()

---

## Order Definition Format

### Entry Orders

When defining entry orders in `go_long()` or `go_short()`, set `self.buy` or `self.sell` to one of these formats:

**Single Order**:
```python
self.buy = (quantity, price)  # Tuple of (qty, price)
```

**Multiple Orders**:
```python
self.buy = [
    (quantity1, price1),
    (quantity2, price2),
    (quantity3, price3)
]
```

**Order Type Determination** (automatic by `Broker`):
- If `price ≈ current_price`: MARKET order [jesse/services/broker.py:97-105]()
- If `price > current_price` (for buy) or `price < current_price` (for sell): STOP order [jesse/services/broker.py:120-129]()
- If `price < current_price` (for buy) or `price > current_price` (for sell): LIMIT order [jesse/services/broker.py:108-117]()

### Exit Orders

Stop-loss and take-profit can be defined in `go_long()`/`go_short()` (futures only) or `on_open_position()`:

```python
def go_long(self):
    self.buy = 1, self.price
    self.stop_loss = 1, self.price * 0.98  # 2% stop loss
    self.take_profit = 1, self.price * 1.05  # 5% take profit
```

**Multiple Exit Points**:
```python
self.take_profit = [
    (0.5, self.price * 1.03),  # Take 50% profit at 3%
    (0.5, self.price * 1.06)   # Take remaining 50% at 6%
]
```

Sources: [jesse/strategies/Strategy.py:49-56](), [jesse/services/broker.py:78-131]()

---

## Creating a New Strategy

### File Structure

Strategies are organized in the `strategies/` directory, with each strategy in its own subdirectory:

```
strategies/
├── MyStrategy/
│   └── __init__.py
├── AnotherStrategy/
│   └── __init__.py
└── ExampleStrategy/
    └── __init__.py
```

### Template Strategy

The framework provides an `ExampleStrategy` template [jesse/services/strategy_handler/ExampleStrategy/__init__.py:1-20]().

### Strategy Generation and Management

Jesse provides several ways to manage strategies via the `strategy_controller`:

| Operation | Endpoint | Internal Service |
|-----------|----------|------------------|
| **Create** | `POST /strategy/make` | `strategy_handler.generate(name)` [jesse/services/strategy_handler/__init__.py:6]() |
| **Get All** | `GET /strategy/all` | `strategy_handler.get_strategies()` [jesse/services/strategy_handler/__init__.py:39]() |
| **Save** | `POST /strategy/save` | `strategy_handler.save_strategy(name, content)` [jesse/services/strategy_handler/__init__.py:76]() |
| **Delete** | `POST /strategy/delete` | `strategy_handler.delete_strategy(name)` [jesse/services/strategy_handler/__init__.py:162]() |
| **Import** | `POST /strategy/import` | `strategy_handler.import_strategy(name, code)` [jesse/services/strategy_handler/__init__.py:119]() |

The `import_strategy` function handles sanitization of strategy names, removing non-alphanumeric characters to ensure valid directory paths [jesse/services/strategy_handler/__init__.py:122-128]().

Sources: [jesse/controllers/strategy_controller.py:22-103](), [jesse/services/strategy_handler/__init__.py:1-183]()

---

## Machine Learning Integration

The `Strategy` class includes built-in methods for gathering data for Machine Learning models:

- **`record_features(features_dict)`**: Records independent variables (e.g., RSI, MACD) for the current candle [jesse/strategies/Strategy.py:93-112]().
- **`record_label(name, value)`**: Records the target variable (e.g., trade profit) and associates it with the previously recorded features [jesse/strategies/Strategy.py:114-132]().
- **`export_ml_data(directory)`**: Exports all recorded data points to a CSV file in an `ml_data` subdirectory [jesse/strategies/Strategy.py:136-162]().

Sources: [jesse/strategies/Strategy.py:93-162]()

---

## Broker Interface and Order Submission

Strategies interact with the exchange through a `Broker` instance. The `Broker` translates high-level strategy intents into specific order types.

```mermaid
graph TD
    subgraph "Strategy Logic"
        S["Strategy Instance"]
    end
    
    subgraph "Broker Service"
        B["Broker Class"]
        B_Buy["buy_at()"]
        B_Sell["sell_at()"]
        B_Reduce["reduce_position_at()"]
    end
    
    subgraph "API Driver Space"
        API["API Class"]
        D_Mkt["market_order()"]
        D_Lim["limit_order()"]
        D_Stp["stop_order()"]
    end

    S -->|qty, price| B_Buy
    S -->|qty, price| B_Reduce
    
    B_Buy -->|sides.BUY| API
    B_Reduce -->|reduce_only=True| API
    
    API --> D_Mkt
    API --> D_Lim
    API --> D_Stp
```

**Key Broker Methods**:
- `buy_at(qty, price)`: Submits a limit buy order [jesse/services/broker.py:63]().
- `sell_at(qty, price)`: Submits a limit sell order [jesse/services/broker.py:36]().
- `reduce_position_at(qty, price, current_price)`: Intelligently selects between MARKET, LIMIT, or STOP orders to reduce an existing position [jesse/services/broker.py:78]().
- `cancel_all_orders()`: Cancels all active orders for the symbol [jesse/services/broker.py:157]().

Sources: [jesse/services/broker.py:10-162](), [jesse/services/api.py:34-88]()

---

## Testing Strategies

Jesse provides comprehensive utilities for testing strategy behavior:

- **`single_route_backtest`**: Runs a backtest for a single strategy on a specific trend (up/down) [jesse/testing_utils.py:62-87]().
- **`two_routes_backtest`**: Tests interactions between two different strategies/symbols [jesse/testing_utils.py:90-108]().
- **`test_broker.py`**: Validates order execution, fee calculations, and margin management [tests/test_broker.py:82-203]().

Sources: [jesse/testing_utils.py:1-135](), [tests/test_broker.py:1-203]()

---

# Page: Creating and Managing Strategies

# Creating and Managing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)

</details>



## Purpose and Scope

This document covers the strategy creation and management system in Jesse, including how to create new strategies from templates, perform CRUD operations via the API, and import strategies from the jesse.trade marketplace. For information about the strategy execution lifecycle and callback methods, see [Strategy Lifecycle](#3.2). For details on how strategies submit orders and interact with the broker, see [Broker Interface and Order Submission](#4.3).

---

## Strategy File Structure

Strategies in Jesse are organized as Python packages within the `strategies/` directory at the project root. Each strategy is a subdirectory containing an `__init__.py` file that defines a class inheriting from `jesse.strategies.Strategy`.

### Directory Layout

```
project-root/
├── strategies/
│   ├── MyStrategy/
│   │   ├── __init__.py
│   │   └── reports/
│   ├── AnotherStrategy/
│   │   ├── __init__.py
│   │   └── reports/
│   └── ImportedStrategy/
│       ├── __init__.py
│       └── reports/
```

Each strategy's `__init__.py` must define a class that inherits from `Strategy` [jesse/strategies/Strategy.py:25-28]() and implements the required logic for trading.

**Sources:** [jesse/services/strategy_handler/__init__.py:6-32](), [jesse/services/strategy_handler/ExampleStrategy/__init__.py:1-20]()

---

## Strategy Template

### ExampleStrategy Template

Jesse provides a minimal template strategy that serves as the starting point for all new strategies. This template is located at `jesse/services/strategy_handler/ExampleStrategy/` and contains the basic structure required for a valid strategy.

```python
from jesse.strategies import Strategy
import jesse.indicators as ta
from jesse import utils


class ExampleStrategy(Strategy):
    def should_long(self) -> bool:
        return False

    def should_short(self) -> bool:
        # For futures trading only
        return False
        
    def go_long(self):
        pass

    def go_short(self):
        # For futures trading only
        pass
```

The template includes:
- Import statements for `Strategy` base class, technical indicators (`ta`), and utilities.
- Required method implementations: `should_long`, `should_short`, `go_long`, and `go_short`.

**Sources:** [jesse/services/strategy_handler/ExampleStrategy/__init__.py:1-20]()

---

## Creating New Strategies

### Strategy Generation Flow

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant API as "strategy_controller.make_strategy"
    participant Auth as "authenticator.is_valid_token"
    participant Handler as "strategy_handler.generate"
    participant FS as "os/shutil"
    participant Template as "ExampleStrategy"

    Client->>API: POST /strategy/make {name}
    API->>Auth: Check Authorization Header
    Auth-->>API: valid
    API->>Handler: generate(name)
    Handler->>FS: os.path.isdir(path)
    
    alt Strategy Already Exists
        FS-->>Handler: exists=True
        Handler-->>API: 409 Conflict Error
        API-->>Client: {"status":"error", "message":"..."}
    else New Strategy
        FS-->>Handler: exists=False
        Handler->>FS: shutil.copytree(ExampleStrategy, path)
        Handler->>FS: open(__init__.py, "rt")
        Handler->>Handler: data.replace('ExampleStrategy', name)
        Handler->>FS: open(__init__.py, "wt")
        Handler->>FS: os.makedirs(reports, exist_ok=True)
        Handler-->>API: 200 Success {"status":"success", "message":path}
        API-->>Client: Success response
    end
```

**Sources:** [jesse/controllers/strategy_controller.py:22-31](), [jesse/services/strategy_handler/__init__.py:6-36]()

### Strategy Generation Process

The `strategy_handler.generate()` function creates a new strategy by:

1. **Validation**: Checks if a strategy with the given name already exists at `strategies/{name}`. If it does, returns a 409 Conflict error [jesse/services/strategy_handler/__init__.py:9-15]().
2. **Template Copying**: Uses `shutil.copytree()` to copy the entire `ExampleStrategy` directory to `strategies/{name}` [jesse/services/strategy_handler/__init__.py:20]().
3. **Name Replacement**: Reads the `__init__.py` file, replaces all occurrences of `'ExampleStrategy'` with the provided name, and writes it back [jesse/services/strategy_handler/__init__.py:23-27]().
4. **Artifact Creation**: Creates a `reports` folder inside the strategy directory [jesse/services/strategy_handler/__init__.py:30]().

**Sources:** [jesse/services/strategy_handler/__init__.py:6-36](), [jesse/controllers/strategy_controller.py:22-31]()

---

## Managing Strategies via API

### Strategy Management Architecture

```mermaid
graph TB
    subgraph "strategy_controller.py (FastAPI)"
        MakeEP["/strategy/make<br/>POST"]
        AllEP["/strategy/all<br/>GET"]
        GetEP["/strategy/get<br/>POST"]
        SaveEP["/strategy/save<br/>POST"]
        ForkEP["/strategy/fork<br/>POST"]
        DeleteEP["/strategy/delete<br/>POST"]
    end
    
    subgraph "auth.py"
        Auth["is_valid_token()"]
    end
    
    subgraph "strategy_handler/__init__.py"
        Generate["generate(name)"]
        GetStrategies["get_strategies()"]
        GetStrategy["get_strategy(name)"]
        SaveStrategy["save_strategy(name, content)"]
        ForkStrategy["fork_strategy(new_name, content)"]
        DeleteStrategy["delete_strategy(name)"]
    end
    
    subgraph "Local Storage"
        StrategiesDir["/strategies/"]
        StrategyFile["/strategies/{name}/__init__.py"]
    end
    
    MakeEP --> Auth
    AllEP --> Auth
    GetEP --> Auth
    SaveEP --> Auth
    ForkEP --> Auth
    DeleteEP --> Auth
    
    Auth --> Generate
    Auth --> GetStrategies
    Auth --> GetStrategy
    Auth --> SaveStrategy
    Auth --> ForkStrategy
    Auth --> DeleteStrategy
    
    Generate --> StrategiesDir
    GetStrategies --> StrategiesDir
    GetStrategy --> StrategyFile
    SaveStrategy --> StrategyFile
    ForkStrategy --> StrategyFile
    DeleteStrategy --> StrategiesDir
```

**Sources:** [jesse/controllers/strategy_controller.py:19-104](), [jesse/services/strategy_handler/__init__.py:1-184]()

### CRUD Operations

| Operation | Endpoint | Handler Function | Description |
|-----------|----------|------------------|-------------|
| Create | `/strategy/make` | `generate(name)` | Creates new strategy from template [jesse/services/strategy_handler/__init__.py:6]() |
| List | `/strategy/all` | `get_strategies()` | Lists all strategy directories [jesse/services/strategy_handler/__init__.py:39]() |
| Read | `/strategy/get` | `get_strategy(name)` | Retrieves strategy code [jesse/services/strategy_handler/__init__.py:57]() |
| Update | `/strategy/save` | `save_strategy(name, content)` | Saves modified strategy code [jesse/services/strategy_handler/__init__.py:76]() |
| Fork | `/strategy/fork` | `fork_strategy(new_name, content)` | Copies strategy with new name/class [jesse/services/strategy_handler/__init__.py:95]() |
| Delete | `/strategy/delete` | `delete_strategy(name)` | Removes strategy directory and reports [jesse/services/strategy_handler/__init__.py:162]() |

### Forking Strategies

The `fork_strategy()` function creates a new strategy based on existing code but modifies the class name to match the new strategy name using regex [jesse/services/strategy_handler/__init__.py:106]().

**Sources:** [jesse/services/strategy_handler/__init__.py:95-116]()

---

## Importing Strategies from jesse.trade

### jesse.trade Integration Architecture

Jesse interacts with the `jesse.trade` platform to browse and import strategies. This requires a `LICENSE_API_TOKEN` in the `.env` file [jesse/controllers/auth_controller.py:59-65]().

```mermaid
graph TB
    subgraph "Jesse Dashboard"
        Browser["Strategy Marketplace UI"]
    end
    
    subgraph "Local Controller (strategy_controller.py)"
        Index["/strategy/index"]
        JTGet["/strategy/jesse-trade/{slug}"]
        JTImport["/strategy/import"]
    end
    
    subgraph "External API (jesse.trade)"
        JTAPI["JESSE_API2_URL"]
        JTSearch["/strategies"]
        JTDetails["/strategies/{slug}"]
    end

    Browser --> Index
    Browser --> JTGet
    Browser --> JTImport
    
    Index -->|requests.get| JTSearch
    JTGet -->|requests.get| JTDetails
    JTImport -->|requests.get| JTDetails
    JTImport -->|Local Save| ImportHandler["strategy_handler.import_strategy"]
```

**Sources:** [jesse/controllers/strategy_controller.py:106-307](), [jesse/controllers/auth_controller.py:51-90]()

### Import Implementation Details

The `import_strategy()` function performs the following steps:
1. **Sanitization**: Removes non-alphanumeric characters (except `_` and `-`) from the name to create a valid folder name [jesse/services/strategy_handler/__init__.py:124-128]().
2. **Directory Creation**: Creates the directory at `strategies/{sanitized_name}` [jesse/services/strategy_handler/__init__.py:148]().
3. **Persistence**: Writes the provided code into `__init__.py` [jesse/services/strategy_handler/__init__.py:151-152]().

**Sources:** [jesse/services/strategy_handler/__init__.py:119-160]()

---

## Authentication with jesse.trade

To access marketplace features, the local Jesse instance must exchange its license token for a session bearer token.

1. **Endpoint**: `/auth/jesse-trade-token` [jesse/controllers/auth_controller.py:51]().
2. **Action**: Sends `license_api_token` to `JESSE_API2_URL/auth/exchange-token` [jesse/controllers/auth_controller.py:68-72]().
3. **Usage**: The resulting `access_token` is used as a `Bearer` token in the `Authorization` header for marketplace requests [jesse/controllers/strategy_controller.py:124]().

**Sources:** [jesse/controllers/auth_controller.py:51-90](), [jesse/controllers/strategy_controller.py:113-137]()

---

## Machine Learning Data Export

Strategies inheriting from `Strategy` can record features and labels for ML training [jesse/strategies/Strategy.py:93-134]().

- **`record_features(features_dict)`**: Stores input variables [jesse/strategies/Strategy.py:93]().
- **`record_label(name, value)`**: Stores target variables and closes the data point [jesse/strategies/Strategy.py:114]().
- **`export_ml_data()`**: Generates a CSV file in the strategy's `ml_data` subdirectory containing all recorded points [jesse/strategies/Strategy.py:136-177]().

**Sources:** [jesse/strategies/Strategy.py:93-177]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/indicators/__init__.py](jesse/indicators/__init__.py)
- [jesse/indicators/adosc.py](jesse/indicators/adosc.py)
- [jesse/indicators/adx.py](jesse/indicators/adx.py)
- [jesse/indicators/alligator.py](jesse/indicators/alligator.py)
- [jesse/indicators/alma.py](jesse/indicators/alma.py)
- [jesse/indicators/apo.py](jesse/indicators/apo.py)
- [jesse/indicators/atr.py](jesse/indicators/atr.py)
- [jesse/indicators/bollinger_bands.py](jesse/indicators/bollinger_bands.py)
- [jesse/indicators/bollinger_bands_width.py](jesse/indicators/bollinger_bands_width.py)
- [jesse/indicators/cg.py](jesse/indicators/cg.py)
- [jesse/indicators/chande.py](jesse/indicators/chande.py)
- [jesse/indicators/chop.py](jesse/indicators/chop.py)
- [jesse/indicators/correlation_cycle.py](jesse/indicators/correlation_cycle.py)
- [jesse/indicators/cwma.py](jesse/indicators/cwma.py)
- [jesse/indicators/edcf.py](jesse/indicators/edcf.py)
- [jesse/indicators/epma.py](jesse/indicators/epma.py)
- [jesse/indicators/gatorosc.py](jesse/indicators/gatorosc.py)
- [jesse/indicators/hma.py](jesse/indicators/hma.py)
- [jesse/indicators/hurst_exponent.py](jesse/indicators/hurst_exponent.py)
- [jesse/indicators/ichimoku_cloud.py](jesse/indicators/ichimoku_cloud.py)
- [jesse/indicators/jsa.py](jesse/indicators/jsa.py)
- [jesse/indicators/keltner.py](jesse/indicators/keltner.py)
- [jesse/indicators/ma.py](jesse/indicators/ma.py)
- [jesse/indicators/maaq.py](jesse/indicators/maaq.py)
- [jesse/indicators/macd.py](jesse/indicators/macd.py)
- [jesse/indicators/nma.py](jesse/indicators/nma.py)
- [jesse/indicators/ppo.py](jesse/indicators/ppo.py)
- [jesse/indicators/pwma.py](jesse/indicators/pwma.py)
- [jesse/indicators/reflex.py](jesse/indicators/reflex.py)
- [jesse/indicators/rsx.py](jesse/indicators/rsx.py)
- [jesse/indicators/stiffness.py](jesse/indicators/stiffness.py)
- [jesse/indicators/supertrend.py](jesse/indicators/supertrend.py)
- [jesse/indicators/support_resistance_with_break.py](jesse/indicators/support_resistance_with_break.py)
- [jesse/indicators/swma.py](jesse/indicators/swma.py)
- [jesse/indicators/trendflex.py](jesse/indicators/trendflex.py)
- [jesse/indicators/ttm_squeeze.py](jesse/indicators/ttm_squeeze.py)
- [jesse/indicators/vidya.py](jesse/indicators/vidya.py)
- [jesse/indicators/voss.py](jesse/indicators/voss.py)
- [jesse/indicators/vpwma.py](jesse/indicators/vpwma.py)
- [jesse/indicators/waddah_attr_explosion.py](jesse/indicators/waddah_attr_explosion.py)
- [jesse/indicators/wilders.py](jesse/indicators/wilders.py)
- [jesse/indicators/zscore.py](jesse/indicators/zscore.py)
- [tests/test_indicators.py](tests/test_indicators.py)

</details>



## Purpose and Scope

This document covers Jesse's technical indicator system, which provides over 200 pre-built technical analysis functions for use in trading strategies. Indicators process historical price/volume data (candles) and return calculated values like moving averages, oscillators, volatility measures, and trend indicators. These indicators are optimized for backtesting performance using Rust and Numba and integrate seamlessly with the Strategy execution layer.

For information about using indicators within strategy logic, see [Strategy Lifecycle](#3.2). For data structures that feed indicators, see [Candle State and Multi-Timeframe System](#5.1).

## System Architecture

The indicator system follows a modular design where each indicator is an independent function that accepts numpy arrays and returns either scalar values or arrays depending on the `sequential` parameter. The system has three performance tiers: pure Python implementations, Numba-accelerated functions, and Rust-optimized implementations for critical indicators via the `jesse_rust` module.

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["Strategy.go_long() / go_short()"]
    end
    
    subgraph "Indicator API Layer"
        IndicatorModule["jesse.indicators module<br/>(jesse/indicators/__init__.py)"]
        MetaIndicator["ma() - Meta Indicator<br/>(jesse/indicators/ma.py)<br/>40 moving average types"]
    end
    
    subgraph "Implementation Tiers"
        PythonImpl["Pure Python Indicators<br/>stiffness, beta, mean_ad"]
        NumbaImpl["Numba-Accelerated<br/>maaq, nma, epma, rma"]
        RustImpl["Rust-Optimized (jesse_rust)<br/>atr, supertrend, bollinger_bands, keltner"]
    end
    
    subgraph "Helper Functions"
        SliceCandles["slice_candles()<br/>jesse/helpers.py"]
        GetSource["get_candle_source()<br/>jesse/helpers.py"]
    end
    
    subgraph "External Dependencies"
        JesseRust["jesse_rust Python module<br/>Rust FFI bindings"]
        Numba["numba @njit decorator<br/>JIT compilation"]
        NumPy["numpy arrays<br/>Core data structure"]
    end
    
    subgraph "Data Source"
        CandleStore["CandlesState<br/>DynamicNumpyArray<br/>OHLCV data"]
    end
    
    Strategy --> IndicatorModule
    Strategy --> MetaIndicator
    
    IndicatorModule --> PythonImpl
    IndicatorModule --> NumbaImpl
    IndicatorModule --> RustImpl
    
    MetaIndicator --> PythonImpl
    MetaIndicator --> NumbaImpl
    
    PythonImpl --> SliceCandles
    NumbaImpl --> SliceCandles
    RustImpl --> SliceCandles
    
    PythonImpl --> GetSource
    NumbaImpl --> GetSource
    RustImpl --> GetSource
    
    NumbaImpl --> Numba
    RustImpl --> JesseRust
    
    SliceCandles --> NumPy
    GetSource --> NumPy
    
    CandleStore --> Strategy
    
    style RustImpl stroke-dasharray: 5 5
```

**Sources:** [jesse/indicators/__init__.py:1-175](), [jesse/indicators/ma.py:1-60](), [jesse/indicators/bollinger_bands.py:11-17](), [jesse/indicators/supertrend.py:1-15]()

## Core Design Patterns

### Sequential vs Non-Sequential Modes

All indicators support two execution modes controlled by the `sequential` parameter:

| Mode | `sequential` Value | Return Type | Use Case |
|------|-------------------|-------------|----------|
| **Single Value** | `False` (default) | `float` or named tuple | Current indicator value for immediate decisions in `should_long`/`should_short` |
| **Sequential** | `True` | `np.ndarray` or named tuple of arrays | Full historical series for plotting or indicators that require historical series as input |

**Example from tests:**

```python
# Single value mode - returns last value only
single = ta.atr(candles)  # Returns: float

# Sequential mode - returns entire array
seq = ta.atr(candles, sequential=True)  # Returns: np.ndarray of length == len(candles)
assert seq[-1] == single
```

**Sources:** [tests/test_indicators.py:142-151](), [jesse/indicators/atr.py:7-21](), [jesse/indicators/supertrend.py:8-14]()

### Source Type Flexibility

Most indicators accept a `source_type` parameter to specify which price component to analyze. The `get_candle_source()` helper extracts the appropriate price series.

| Source Type | Description |
|-------------|-------------|
| `"close"` | Closing price (default) |
| `"open"` | Opening price |
| `"high"` | High price |
| `"low"` | Low price |
| `"hl2"` | (High + Low) / 2 |
| `"hlc3"` | (High + Low + Close) / 3 |
| `"ohlc4"` | (Open + High + Low + Close) / 4 |

**Sources:** [jesse/indicators/ma.py:8-17](), [jesse/indicators/bollinger_bands.py:40-49](), [jesse/indicators/alligator.py:8-19]()

### Named Tuple Returns

Indicators with multiple outputs return `namedtuple` objects for clean access:

```mermaid
graph LR
    subgraph "Single Value Returns"
        ATR["atr()"] --> Float1["float"]
    end
    
    subgraph "Named Tuple Returns"
        BB["bollinger_bands()"] --> BBTuple["BollingerBands(upperband, middleband, lowerband)"]
        AG["alligator()"] --> AGTuple["AG(jaw, teeth, lips)"]
        ST["supertrend()"] --> STTuple["SuperTrend(trend, changed)"]
        KC["keltner()"] --> KCTuple["KeltnerChannel(upperband, middleband, lowerband)"]
    end
```

**Definitions:**
- `BollingerBands`: [jesse/indicators/bollinger_bands.py:19]()
- `AG` (Alligator): [jesse/indicators/alligator.py:6]()
- `SuperTrend`: [jesse/indicators/supertrend.py:6]()
- `KeltnerChannel`: [jesse/indicators/keltner.py:7]()

**Sources:** [jesse/indicators/bollinger_bands.py:19-84](), [jesse/indicators/alligator.py:6-27](), [jesse/indicators/keltner.py:7-28]()

## The MA Meta-Indicator System

The `ma()` function in `jesse/indicators/ma.py` provides unified access to 40 different moving average implementations through a single interface using the `matype` integer parameter.

### Complete MA Type Reference (Partial)

| matype | Name | Implementation File |
|--------|------|---------------------|
| 0 | SMA | `jesse/indicators/sma.py` |
| 1 | EMA | `jesse/indicators/ema.py` |
| 2 | WMA | `jesse/indicators/wma.py` |
| 6 | KAMA | `jesse/indicators/kama.py` |
| 10 | HMA | `jesse/indicators/hma.py` |
| 20 | JMA | `jesse/indicators/jma.py` |
| 24 | VWMA | `jesse/indicators/vwma.py` (Requires Volume) |
| 27 | ALMA | `jesse/indicators/alma.py` |
| 29 | VWAP | `jesse/indicators/vwap.py` (Requires Volume) |
| 39 | EPMA | `jesse/indicators/epma.py` |

**Sources:** [jesse/indicators/ma.py:21-60](), [jesse/indicators/ma.py:64-180]()

## Performance Optimization Layers

### Rust Optimization (`jesse_rust`)
Critical indicators delegate to high-performance Rust binaries. For example, `bollinger_bands` attempts to use `bb_rust` for standard SMA-based calculations but falls back to Python for complex `matype` or `devtype` configurations.

```python
# From jesse/indicators/bollinger_bands.py
if bb_rust is not None and matype == 0 and devtype == 0:
    upperbands, middlebands, lowerbands = bb_rust(source.astype(np.float64), period, devup, devdn)
else:
    # Fallback to Python/NumPy logic
    upperbands, middlebands, lowerbands = _bollinger_bands_fallback(...)
```

**Sources:** [jesse/indicators/bollinger_bands.py:11-15](), [jesse/indicators/bollinger_bands.py:70-79](), [jesse/indicators/supertrend.py:11](), [jesse/indicators/alligator.py:22]()

### Numba and NumPy Vectorization
Indicators not yet ported to Rust use Numba JIT or NumPy vectorization. For instance, `stiffness` uses a combination of `sma`, `ema`, and `stddev` with custom loop logic in `_count_price_exceed_series`.

**Sources:** [jesse/indicators/stiffness.py:12-36](), [jesse/indicators/hurst_exponent.py:25-39]()

## Indicator Categories and Usage

### Usage in Strategies

```python
import jesse.indicators as ta
from jesse.strategies import Strategy

class MyStrategy(Strategy):
    def should_long(self):
        # 1. Using a standard indicator
        rsi = ta.rsi(self.candles, period=14)
        
        # 2. Using a named tuple return
        bb = ta.bollinger_bands(self.candles, period=20)
        
        # 3. Using the meta-MA indicator
        fast_ma = ta.ma(self.candles, period=10, matype=1) # EMA
        
        return rsi < 30 and self.close > bb.lowerband
```

### Statistical Indicators
Jesse includes advanced statistical tools like the `hurst_exponent` which supports multiple calculation methods (R/S, DMA, DSOD).

**Sources:** [jesse/indicators/hurst_exponent.py:7-22](), [jesse/indicators/zscore.py:1-26]()

### Specialized Filters
John F. Ehlers' filters are extensively represented:
- `voss`: Voss Predictive Filter [jesse/indicators/voss.py:8-15]()
- `correlation_cycle`: Market State and Angle [jesse/indicators/correlation_cycle.py:8-15]()
- `reflex` and `trendflex`: [jesse/indicators/ma.py:40-41]()

## Array Handling and Edge Cases

### 1D Array Support
Many indicators detect if they are receiving a full OHLCV candle array or a simple 1D price series:

```python
if len(candles.shape) == 1:
    source = candles
else:
    candles = slice_candles(candles, sequential)
    source = get_candle_source(candles, source_type=source_type)
```

**Sources:** [jesse/indicators/bollinger_bands.py:64-69](), [jesse/indicators/stiffness.py:27-31](), [jesse/indicators/hurst_exponent.py:9-13]()

### Restricted Indicators
Indicators like `vwma` and `vwap` require volume data and will raise a `ValueError` if passed a 1D price array instead of full candles.

**Sources:** [jesse/indicators/ma.py:128-129](), [jesse/indicators/ma.py:146-147]()

## Complete List of Indicators

Jesse provides over 170 unique indicator functions. The primary entry point for all indicators is the `jesse/indicators/__init__.py` file, which exports them for use as `jesse.indicators.<name>`.

**Sources:** [jesse/indicators/__init__.py:1-175]()

---

# Page: Broker Interface and Order Submission

# Broker Interface and Order Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/exchanges/exchange.py](jesse/exchanges/exchange.py)
- [jesse/exchanges/sandbox/Sandbox.py](jesse/exchanges/sandbox/Sandbox.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/validators.py](jesse/services/validators.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)

</details>



## Purpose and Scope

This document explains the Broker service that provides the primary interface for strategies to submit and manage orders. The Broker abstracts order submission complexities including order type selection, quantity validation, and exchange routing. It serves as the bridge between strategy logic and the exchange API layer.

For information about the Position lifecycle and PNL calculations, see [Position Management](#3.3). For details on Order models and status states, see [Order Management](#3.4). For exchange configuration and margin calculations, see [Exchange Models and Margin Calculations](#6.2).

## Broker Service Architecture

The Broker class is instantiated per strategy and maintains references to the associated position, exchange, symbol, and timeframe. It provides a clean API for order submission without requiring strategies to directly interact with exchange drivers or handle order routing logic.

### System Flow: Strategy to Exchange

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["Strategy Instance<br/>jesse/strategies/Strategy.py"]
    end
    
    subgraph "Broker Service Layer"
        Broker["Broker<br/>jesse/services/broker.py"]
        Position["Position Object<br/>jesse/models/Position.py"]
    end
    
    subgraph "API Layer"
        API["API Service<br/>jesse/services/api.py"]
    end
    
    subgraph "Driver Layer"
        Sandbox["Sandbox Driver<br/>jesse/exchanges/sandbox/Sandbox.py"]
        LiveDriver["Live Exchange Driver<br/>jesse/exchanges/drivers/"]
    end
    
    subgraph "Exchange Model Layer"
        FuturesExchange["FuturesExchange<br/>jesse/models/FuturesExchange.py"]
        SpotExchange["SpotExchange<br/>jesse/models/SpotExchange.py"]
    end
    
    subgraph "State Layer"
        OrdersState["OrdersState<br/>jesse/store/state_orders.py"]
        Store["Store Singleton<br/>jesse/store/__init__.py"]
    end
    
    Strategy -->|"buy_at_market()<br/>sell_at()<br/>reduce_position_at()"| Broker
    Broker -->|references| Position
    Broker -->|"market_order()<br/>limit_order()<br/>stop_order()"| API
    
    API -->|backtesting| Sandbox
    API -->|live trading| LiveDriver
    
    Sandbox -->|"on_order_submission()"| FuturesExchange
    Sandbox -->|"on_order_submission()"| SpotExchange
    LiveDriver -->|"on_order_submission()"| FuturesExchange
    LiveDriver -->|"on_order_submission()"| SpotExchange
    
    FuturesExchange -->|validates margin| Store
    SpotExchange -->|validates balance| Store
    Store --> OrdersState
```

**Sources:** [jesse/services/broker.py:10-17](), [jesse/services/api.py:9-14](), [jesse/strategies/Strategy.py:80-81]()

The Broker is initialized with four key parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `position` | Position | Reference to the strategy's position object for current price and state |
| `exchange` | str | Exchange name for routing orders |
| `symbol` | str | Trading pair symbol |
| `timeframe` | str | Strategy timeframe (for context) |

**Sources:** [jesse/services/broker.py:11-17]()

## Order Submission Methods

The Broker provides primary order submission methods that strategies use to interact with the market. Every method validates that the quantity is not zero via `_validate_qty()`.

**Sources:** [jesse/services/broker.py:20-22]()

### Market Orders

Market orders execute immediately at the current market price.

**`buy_at_market(qty: float) -> Order`**

Submits a market buy order. The quantity is converted to absolute value and the current price is taken from `self.position.current_price`.

**Sources:** [jesse/services/broker.py:51-61]()

**`sell_at_market(qty: float) -> Order`**

Submits a market sell order. Follows the same pattern as buy orders.

**Sources:** [jesse/services/broker.py:24-34]()

### Limit Orders

Limit orders execute only when the market price reaches the specified price level.

**`buy_at(qty: float, price: float) -> Order`**

Submits a limit buy order at the specified price. Validates that price is non-negative.

**Sources:** [jesse/services/broker.py:63-76]()

**`sell_at(qty: float, price: float) -> Order`**

Submits a limit sell order at the specified price.

**Sources:** [jesse/services/broker.py:36-49]()

### Stop Orders for Position Entry

**`start_profit_at(side: str, qty: float, price: float) -> Order`**

Submits a stop order to enter a position when price moves in a specific direction.

Validation rules:
- For buy orders: `price` must be > `self.position.current_price`
- For sell orders: `price` must be < `self.position.current_price`

**Sources:** [jesse/services/broker.py:133-155]()

## Reduce Position Logic

The `reduce_position_at()` method implements intelligent order type selection (Market, Limit, or Stop) based on the relationship between the target price and current price. This is mandatory for stop-loss and take-profit logic.

### Decision Tree for reduce_position_at

```mermaid
graph TD
    Start["reduce_position_at(qty, price, current_price)"]
    ValidatePosition{"Position<br/>is open?"}
    CheckPriceNear{"jh.is_price_near(price, current_price)<br/>(within 0.01%)?"}
    CheckLongTP{"Long position AND<br/>price > current_price?"}
    CheckLongSL{"Long position AND<br/>price < current_price?"}
    CheckShortTP{"Short position AND<br/>price < current_price?"}
    CheckShortSL{"Short position AND<br/>price > current_price?"}
    
    MarketOrder["api.market_order()<br/>reduce_only=True"]
    LimitOrder["api.limit_order()<br/>reduce_only=True"]
    StopOrder["api.stop_order()<br/>reduce_only=True"]
    Error["OrderNotAllowed<br/>Exception"]
    
    Start --> ValidatePosition
    ValidatePosition -->|closed| Error
    ValidatePosition -->|open| CheckPriceNear
    CheckPriceNear -->|yes| MarketOrder
    CheckPriceNear -->|no| CheckLongTP
    CheckLongTP -->|yes| LimitOrder
    CheckLongTP -->|no| CheckLongSL
    CheckLongSL -->|yes| StopOrder
    CheckLongSL -->|no| CheckShortTP
    CheckShortTP -->|yes| LimitOrder
    CheckShortTP -->|no| CheckShortSL
    CheckShortSL -->|yes| StopOrder
    CheckShortSL -->|no| Error
```

**Sources:** [jesse/services/broker.py:78-131]()

### Order Type Selection Rules

| Position Type | Price vs Current | Resulting Order Type | Logic |
|---------------|------------------|----------------------|-------|
| Long | price ≈ current_price | MARKET | Immediate exit |
| Long | price > current_price | LIMIT | Take profit (selling higher) |
| Long | price < current_price | STOP | Stop loss (selling lower) |
| Short | price ≈ current_price | MARKET | Immediate exit |
| Short | price < current_price | LIMIT | Take profit (buying lower) |
| Short | price > current_price | STOP | Stop loss (buying higher) |

**Sources:** [jesse/services/broker.py:96-131]()

## Order Lifecycle Through API Layer

Orders flow from the Broker through the `API` singleton to exchange drivers.

```mermaid
sequenceDiagram
    participant Strategy as Strategy (Strategy.py)
    participant Broker as Broker (broker.py)
    participant API as API Service (api.py)
    participant Driver as Sandbox Driver (Sandbox.py)
    participant OS as order_service (order_service.py)
    
    Strategy->>Broker: buy_at(qty, price)
    Broker->>Broker: _validate_qty(qty)
    Broker->>API: limit_order(exchange, symbol, qty, price, side, reduce_only=False)
    API->>Driver: limit_order(symbol, qty, price, side, reduce_only)
    Driver->>OS: create_order(order_data)
    OS-->>Driver: Order Object
    Driver-->>API: Order Object
    API-->>Broker: Order Object
    Broker-->>Strategy: Order Object
```

**Sources:** [jesse/services/broker.py:63-76](), [jesse/services/api.py:53-60](), [jesse/exchanges/sandbox/Sandbox.py:27-37]()

## Order Cancellation

The Broker provides two methods for order management:

### Cancel All Orders

**`cancel_all_orders() -> bool`**

Cancels all active orders for the specific exchange and symbol assigned to the strategy. In backtesting (Sandbox), this retrieves active orders from the store and calls `order_service.cancel_order()`.

**Sources:** [jesse/services/broker.py:157-158](), [jesse/exchanges/sandbox/Sandbox.py:51-62]()

### Cancel Specific Order

**`cancel_order(order_id: str) -> bool`**

Cancels a specific order by its unique identifier.

**Sources:** [jesse/services/broker.py:160-161](), [jesse/exchanges/sandbox/Sandbox.py:64-66]()

## Strategy Integration

The `Strategy` base class initializes a `Broker` instance in its `__init__` method (or during route installation). Strategies interact with this via `self.broker`.

### Example: Submission and Tracking

```python
# Inside a strategy class
def go_long(self):
    # Submitting a limit order
    self.broker.buy_at(10, 50000)

def on_reduced_position(self):
    # Logic after a reduce_position_at order is filled
    pass
```

**Sources:** [jesse/strategies/Strategy.py:81](), [tests/test_broker.py:46](), [tests/test_parent_strategy.py:135-174]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/models/Candle.py](jesse/models/Candle.py)
- [jesse/models/Log.py](jesse/models/Log.py)
- [jesse/models/Option.py](jesse/models/Option.py)
- [jesse/models/Orderbook.py](jesse/models/Orderbook.py)
- [jesse/models/Ticker.py](jesse/models/Ticker.py)
- [jesse/models/Trade.py](jesse/models/Trade.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents Jesse's data management architecture, covering how the framework handles market data (OHLCV candles), persistence to PostgreSQL, in-memory storage structures, and multi-timeframe generation. It provides an overview of the complete data lifecycle from import to storage to access by strategies.

For details on the internal candle state system and timeframe generation logic, see [Candle State and Multi-Timeframe System](#5.1). For the complete import process and exchange drivers, see [Importing Historical Data](#5.2). For database schema details and persistence patterns, see [Database Models and Persistence](#5.3).

---

## Data Architecture Overview

Jesse's data management system operates across three distinct layers:

1.  **Persistent Layer**: PostgreSQL database storing historical candles, orders, trades, and logs.
2.  **In-Memory Layer**: `CandlesState` with `DynamicNumpyArray` storage for fast access during backtests and live trading.
3.  **Exchange Layer**: Real-time data streams (live mode) or batch imports (backtest mode).

Data flows from exchanges through import drivers to the database, then loads into memory for strategy execution. The system automatically generates higher timeframes (5m, 15m, 1h, etc.) from 1-minute base candles.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Exchange Layer"
        Exchanges["Exchange APIs<br/>(Binance, Bybit, etc.)"]
        Drivers["CandleExchange Drivers<br/>fetch() methods"]
    end
    
    subgraph "Import Layer"
        ImportMode["import_candles_mode.run()<br/>jesse/modes/import_candles_mode"]
        FillAbsent["_fill_absent_candles()<br/>Handle missing data"]
        StoreBatch["store_candles_list()<br/>Batch insert to DB"]
    end
    
    subgraph "Persistent Layer"
        PG[("PostgresqlExtDatabase<br/>Candle table<br/>jesse/services/db.py")]
        FetchDB["fetch_candles_from_db()<br/>jesse/models/Candle.py"]
    end
    
    subgraph "In-Memory Layer"
        CandlesState["CandlesState<br/>jesse/store/state_candles.py"]
        Storage["storage: dict[str, DynamicNumpyArray]<br/>keyed by exchange-symbol-timeframe"]
        AddCandle["add_candle()<br/>Append to numpy arrays"]
    end
    
    Exchanges --> Drivers
    Drivers --> ImportMode
    ImportMode --> FillAbsent
    FillAbsent --> StoreBatch
    StoreBatch --> PG
    
    PG --> FetchDB
    FetchDB --> CandlesState
    CandlesState --> Storage
    Storage --> AddCandle
```

Sources: [jesse/store/state_candles.py:10-41](), [jesse/modes/import_candles_mode/__init__.py:50-101](), [jesse/services/db.py:7-55]()

---

## Data Models and Database Schema

Jesse uses Peewee ORM with PostgreSQL for persistence. All models inherit from `peewee.Model` and define indexes for query optimization.

### Core Data Models

| Model | File | Purpose |
| :--- | :--- | :--- |
| `Candle` | `jesse/models/Candle.py` | OHLCV candlestick data (timestamp, open, close, high, low, volume). |
| `Order` | `jesse/models/Order.py` | Order lifecycle tracking (side, type, qty, price, status). |
| `Trade` | `jesse/models/Trade.py` | Individual trade ticks for research and analysis. |
| `Ticker` | `jesse/models/Ticker.py` | 24h ticker snapshots. |
| `Log` | `jesse/models/Log.py` | Session logs including info and error types. |
| `Orderbook` | `jesse/models/Orderbook.py` | L2/L3 order book snapshots. |

### Database Connection Management

The `Database` class in `jesse/services/db.py` manages the connection lifecycle using `PostgresqlExtDatabase`.

```mermaid
classDiagram
    class Database {
        +PostgresqlExtDatabase db
        +open_connection()
        +close_connection()
        +is_open() bool
    }
    class Candle {
        +timestamp BigInt
        +open Float
        +close Float
        +exchange String
        +symbol String
    }
    Database --> Candle : Persists
```

**Connection Parameters** [jesse/services/db.py:34-49]():
*   Uses `ENV_VALUES` for `POSTGRES_NAME`, `POSTGRES_HOST`, etc.
*   Keepalive settings: `keepalives_idle: 60`, `keepalives_interval: 10`, `keepalives_count: 5`.

Sources: [jesse/services/db.py:7-55](), [jesse/models/Candle.py:1-20](), [jesse/models/Order.py:1-20]()

---

## In-Memory Candle Storage

### CandlesState and DynamicNumpyArray

The `CandlesState` class manages in-memory candles using a dictionary of `DynamicNumpyArray` objects. This allows for fast O(1) access to candle data during strategy execution.

*   **Initialization**: `init_storage()` allocates arrays for the 1m timeframe and all timeframes defined in `config['app']['considering_timeframes']` [jesse/store/state_candles.py:29-42]().
*   **Storage Keys**: Keys are generated using `jh.key(exchange, symbol, timeframe)` [jesse/store/state_candles.py:22-22]().
*   **Bucket Size**: Default allocation is 1000 candles, but it scales based on the timeframe to ensure sufficient history [jesse/store/state_candles.py:40-41]().

Sources: [jesse/store/state_candles.py:10-42](), [jesse/libs/DynamicNumpyArray.py:1-20]()

---

## Historical Data Import

The `import_candles_mode` handles the retrieval of historical data from exchanges.

1.  **Driver Selection**: It selects a `CandleExchange` driver (e.g., Binance, Bybit) based on the exchange name [jesse/modes/import_candles_mode/__init__.py:103-106]().
2.  **Validation**: Validates that the `start_date` is in the past [jesse/modes/import_candles_mode/__init__.py:86-90]().
3.  **Deduplication**: Before fetching, it checks the database to see if candles for the period already exist to avoid redundant API calls [jesse/modes/import_candles_mode/__init__.py:124-130]().
4.  **Gap Filling**: If candles are missing, it uses `_fill_absent_candles()` to ensure a continuous timeline, which is critical for backtesting accuracy.
5.  **Backup Exchanges**: If the primary exchange lacks data, it can fallback to a `backup_exchange` if defined in the driver [jesse/modes/import_candles_mode/__init__.py:160-163]().

Sources: [jesse/modes/import_candles_mode/__init__.py:50-163](), [jesse/modes/import_candles_mode/drivers/interface.py:1-20]()

---

## Process Management and Persistence

During long-running data operations (like imports or backtests), Jesse uses a `ProcessManager` to track active tasks.

*   **Redis Tracking**: Active processes are tracked in Redis using `active-processes` keys [jesse/services/multiprocessing.py:53-53]().
*   **Progress Reporting**: Import progress is persisted to Redis so the dashboard or AI agents can monitor the `current_date` reached [jesse/modes/import_candles_mode/__init__.py:29-47]().
*   **Termination**: Processes can be cancelled via `cancel_process()`, which removes the client ID from the active set [jesse/services/multiprocessing.py:95-96]().

Sources: [jesse/services/multiprocessing.py:43-148](), [jesse/services/redis.py:73-77](), [jesse/modes/import_candles_mode/__init__.py:25-47]()

---

# Page: Candle State and Multi-Timeframe System

# Candle State and Multi-Timeframe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/factories/__init__.py](jesse/factories/__init__.py)
- [jesse/factories/candle_factory.py](jesse/factories/candle_factory.py)
- [jesse/libs/dynamic_numpy_array/__init__.py](jesse/libs/dynamic_numpy_array/__init__.py)
- [jesse/modes/import_candles_mode/drivers/interface.py](jesse/modes/import_candles_mode/drivers/interface.py)
- [jesse/research/candles.py](jesse/research/candles.py)
- [jesse/services/candle_service.py](jesse/services/candle_service.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_dynamic_numpy_array.py](tests/test_dynamic_numpy_array.py)
- [tests/test_research.py](tests/test_research.py)

</details>



## Purpose and Scope

This document explains the `CandlesState` architecture and Jesse's multi-timeframe candle management system. The system stores OHLCV (Open, High, Low, Close, Volume) data in memory using optimized data structures, automatically generates larger timeframes from 1-minute candles, and manages the complete candle lifecycle.

For importing historical candle data from exchanges, see [Importing Historical Data](5.2). For database schema and persistence models, see [Database Models and Persistence](5.3).

---

## Overview

The `CandlesState` class serves as the central in-memory storage system for all market data in Jesse. It uses `DynamicNumpyArray` for efficient numerical operations and automatically maintains multiple timeframes from a single source of 1-minute candles.

**Sources:** [jesse/store/state_candles.py:10-15]()

---

## Storage Architecture

### CandlesState Class Structure

```mermaid
graph TB
    CandlesState["CandlesState"]
    Storage["storage: dict"]
    InitiatedPairs["initiated_pairs: dict"]
    AreAllInitiated["are_all_initiated: bool"]
    
    CandlesState --> Storage
    CandlesState --> InitiatedPairs
    CandlesState --> AreAllInitiated
    
    Storage --> Key1["'Binance-BTCUSDT-1m'"]
    Storage --> Key2["'Binance-BTCUSDT-5m'"]
    
    Key1 --> DNA1["DynamicNumpyArray<br/>(1000, 6)"]
    Key2 --> DNA2["DynamicNumpyArray<br/>(201, 6)"]
    
    DNA1 --> Data1["[timestamp, open, close,<br/>high, low, volume]"]
```

**Diagram: CandlesState storage structure showing dictionary-based organization with DynamicNumpyArray objects**

The storage system uses these key attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `storage` | `dict` | Maps exchange-symbol-timeframe keys (generated via `jh.key`) to `DynamicNumpyArray` objects [jesse/store/state_candles.py:12](). |
| `initiated_pairs` | `dict` | Tracks which exchange-symbol pairs have completed initial data loading [jesse/store/state_candles.py:14](). |
| `are_all_initiated` | `bool` | Flag indicating all candles are loaded across all routes [jesse/store/state_candles.py:13](). |

**Sources:** [jesse/store/state_candles.py:10-28]()

### DynamicNumpyArray Storage

The `DynamicNumpyArray` is a custom wrapper around NumPy arrays designed for trading data. It expands memory geometrically to ensure that append operations remain $O(1)$ on average.

| Feature | Implementation Detail |
|---------|-----------------------|
| **Geometric Growth** | Doubles capacity when full to avoid $O(N^2)$ linear growth [jesse/libs/dynamic_numpy_array/__init__.py:75-81](). |
| **Memory Management** | Can drop a percentage of beginning values to free memory via `drop_at` [jesse/libs/dynamic_numpy_array/__init__.py:84-92](). |
| **Slicing** | Implements `__getitem__` to support standard NumPy-like slicing [jesse/libs/dynamic_numpy_array/__init__.py:27-44](). |

**Sources:** [jesse/libs/dynamic_numpy_array/__init__.py:6-153](), [tests/test_dynamic_numpy_array.py:126-154]()

---

## Initialization and Setup

### Storage Initialization

The `init_storage()` method creates `DynamicNumpyArray` objects for all configured routes. It reserves space for 1-minute candles and calculates proportional sizes for larger timeframes.

```mermaid
graph LR
    Router["router.all_formatted_routes"]
    Router --> Init1["Initialize '1m' storage<br/>bucket_size rows"]
    Router --> Init2["Loop config['app']['considering_timeframes']"]
    
    Init2 --> Calc["Calc size: (bucket_size / timeframe_minutes) + 1"]
    Calc --> Storage2["storage[key] = DynamicNumpyArray"]
```

**Diagram: Storage initialization flow showing bucket size calculation for different timeframes**

For bigger timeframes, Jesse reserves one extra slot for the "forming" (incomplete) candle [jesse/store/state_candles.py:39-41]().

**Sources:** [jesse/store/state_candles.py:29-42]()

---

## Multi-Timeframe System

### Forming Candle Logic

Forming candles are incomplete candles for the current timeframe period. Jesse calculates how many 1-minute candles currently contribute to a higher timeframe candle using `forming_estimation()`.

```python
# jesse/store/state_candles.py:44-50
def forming_estimation(self, exchange: str, symbol: str, timeframe: str) -> tuple:
    long_key = jh.key(exchange, symbol, timeframe)
    short_key = jh.key(exchange, symbol, '1m')
    required_1m_to_complete_count = jh.timeframe_to_one_minutes(timeframe)
    current_1m_count = len(self.get_storage(exchange, symbol, '1m'))
    dif = current_1m_count % required_1m_to_complete_count
    return dif, long_key, short_key
```

**Sources:** [jesse/store/state_candles.py:44-50]()

### Candle Generation from 1m Data

Jesse provides utilities to synthesize higher timeframe candles from 1-minute primitives. This ensures data consistency across the platform.

```mermaid
graph TD
    Input["1m Candles Array"]
    Func["generate_candle_from_one_minutes()"]
    
    Input --> Func
    Func --> TS["Timestamp: candles[0][0]"]
    Func --> O["Open: candles[0][1]"]
    Func --> C["Close: candles[-1][2]"]
    Func --> H["High: candles[:, 3].max()"]
    Func --> L["Low: candles[:, 4].min()"]
    Func --> V["Volume: candles[:, 5].sum()"]
```

**Diagram: Logic for synthesizing a higher timeframe candle from 1-minute data**

**Sources:** [jesse/services/candle_service.py:16-36]()

---

## Candle Lifecycle and Operations

### Warmup Candle Injection

Before a strategy starts, "warmup" candles are injected into the store to populate technical indicators.

1. **1m Injection:** 1-minute candles are added in batch via `batch_add_candle` [jesse/services/candle_service.py:181]().
2. **TF Generation:** The system loops through all `considering_timeframes` and generates the corresponding higher timeframe candles [jesse/services/candle_service.py:184-206]().

**Sources:** [jesse/services/candle_service.py:173-206]()

### Research and Analysis Tools

The `jesse.research` module provides a high-level API for interacting with the candle system in notebooks or scripts.

| Function | Purpose |
|----------|---------|
| `get_candles()` | Fetches candles from DB with optional warmup and caching [jesse/research/candles.py:8-23](). |
| `store_candles()` | Validates and stores 1m candles into the database [jesse/research/candles.py:26-66](). |
| `fake_candle()` | Factory method for generating mock candle data for testing [jesse/research/candles.py:69-73](). |

**Sources:** [jesse/research/candles.py:8-89]()

---

## Candle Properties and Utilities

Jesse includes several helper functions to analyze candle properties:

- **Direction:** `is_bullish()` (close >= open) and `is_bearish()` (close < open) [jesse/services/candle_service.py:69-74]().
- **Price Inclusion:** `candle_includes_price()` checks if a price point is within the High-Low range [jesse/services/candle_service.py:77-78]().
- **Splitting:** `split_candle()` can divide a single candle into two parts based on a specific price point, used for precise order execution simulation [jesse/services/candle_service.py:81-171]().

**Sources:** [jesse/services/candle_service.py:69-171]()

---

## Summary Table: System Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `CandlesState` | [jesse/store/state_candles.py:10]() | Manages in-memory storage for all routes. |
| `DynamicNumpyArray` | [jesse/libs/dynamic_numpy_array/__init__.py:6]() | Efficient, geometrically-growing array structure. |
| `CandleExchange` | [jesse/modes/import_candles_mode/drivers/interface.py:6]() | Abstract interface for fetching candles from exchanges. |
| `generate_candle_from_one_minutes` | [jesse/services/candle_service.py:16]() | Core logic for multi-timeframe synthesis. |
| `store_candles` | [jesse/research/candles.py:26]() | Research utility for bulk database persistence. |

**Sources:** [jesse/store/state_candles.py:10-50](), [jesse/libs/dynamic_numpy_array/__init__.py:6-153](), [jesse/services/candle_service.py:16-206](), [jesse/research/candles.py:8-89]()

---

# Page: Importing Historical Data

# Importing Historical Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/enums/__init__.py](jesse/enums/__init__.py)
- [jesse/indicators/settings.jsonc](jesse/indicators/settings.jsonc)
- [jesse/info.py](jesse/info.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexOmniPerpetual.py](jesse/modes/import_candles_mode/drivers/Apex/ApexOmniPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetual.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Apex/__init__.py](jesse/modes/import_candles_mode/drivers/Apex/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Apex/apex_pro_utils.py](jesse/modes/import_candles_mode/drivers/Apex/apex_pro_utils.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFutures.py](jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFutures.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFuturesTestnet.py](jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFuturesTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceSpot.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceSpot.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceUSSpot.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceUSSpot.py)
- [jesse/modes/import_candles_mode/drivers/Binance/__init__.py](jesse/modes/import_candles_mode/drivers/Binance/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitSpotTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitSpotTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDCPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDCPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetual.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/__init__.py](jesse/modes/import_candles_mode/drivers/Bybit/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetual.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualMain.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualMain.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/__init__.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/hyperliquid_utils.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/hyperliquid_utils.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/__init__.py](jesse/modes/import_candles_mode/drivers/Lighter/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py](jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py)
- [jesse/modes/import_candles_mode/drivers/__init__.py](jesse/modes/import_candles_mode/drivers/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)

</details>



## Purpose and Scope

The Candle Import System is responsible for fetching historical market data (OHLCV candles) from cryptocurrency exchanges and storing them in the PostgreSQL database for use in backtesting and analysis. This system handles batch data retrieval, gap filling, rate limiting, and progress tracking across multiple exchanges through a unified driver architecture.

For information about how imported candles are stored and accessed in-memory during strategy execution, see [Candle State and Multi-Timeframe System](#5.1). For database schema details, see [Database Models and Persistence](#5.3).

---

## System Architecture

The Candle Import System consists of four primary components: the import orchestrator, exchange driver layer, data processing pipeline, and persistence layer. The system is designed to run as an isolated process managed by the `ProcessManager` for non-blocking execution.

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Command<br/>jesse import-candles"]
        Dashboard["Web Dashboard<br/>Import UI"]
        ResearchAPI["research.import_candles()"]
    end
    
    subgraph "Import Orchestrator"
        RunFunc["run() function<br/>modes/import_candles_mode/__init__.py"]
        ProgressTracker["Progressbar<br/>Progress Calculation"]
        StatusChecker["Timeloop Status Checker<br/>Process Cancellation"]
    end
    
    subgraph "Exchange Driver Layer"
        DriverRegistry["drivers dict<br/>Exchange → Driver Class"]
        CandleExchange["CandleExchange Interface<br/>fetch(), get_starting_time()"]
        BinanceDriver["BinanceSpot<br/>BinancePerpetualFutures"]
        BybitDriver["BybitUSDTPerpetual<br/>BybitSpot"]
        OtherDrivers["15+ Other Drivers"]
    end
    
    subgraph "Data Processing"
        FillAbsent["_fill_absent_candles()<br/>Synthetic Candle Generation"]
        BackupFetch["_get_candles_from_backup_exchange()<br/>Fallback Data Source"]
        ValidateCandles["Timestamp Validation<br/>Gap Detection"]
    end
    
    subgraph "Persistence Layer"
        StoreCandlesList["store_candles_list()"]
        CandleModel["Candle Model<br/>Peewee ORM"]
        PostgreSQL["PostgreSQL<br/>Candles Table"]
    end
    
    subgraph "Communication"
        Redis["Redis Pub/Sub<br/>Progress Updates"]
        WebSocket["WebSocket Manager<br/>Frontend Updates"]
    end
    
    CLI --> RunFunc
    Dashboard --> RunFunc
    ResearchAPI --> RunFunc
    
    RunFunc --> ProgressTracker
    RunFunc --> StatusChecker
    RunFunc --> DriverRegistry
    
    DriverRegistry --> CandleExchange
    CandleExchange --> BinanceDriver
    CandleExchange --> BybitDriver
    CandleExchange --> OtherDrivers
    
    BinanceDriver --> FillAbsent
    BybitDriver --> FillAbsent
    OtherDrivers --> FillAbsent
    
    FillAbsent --> BackupFetch
    FillAbsent --> ValidateCandles
    
    ValidateCandles --> StoreCandlesList
    BackupFetch --> StoreCandlesList
    
    StoreCandlesList --> CandleModel
    CandleModel --> PostgreSQL
    
    ProgressTracker --> Redis
    RunFunc --> Redis
    Redis --> WebSocket
    
    StatusChecker -.Cancellation Check.-> Redis
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:50-217](), [jesse/modes/import_candles_mode/drivers/__init__.py:24-51]()

---

## Import Process Flow

The import process operates in a loop, fetching candles in batches based on each driver's `count` property (typically 200-1000 candles per request). The process includes duplicate detection, gap filling, and incremental progress updates.

### Execution Loop

```mermaid
graph TD
    Start["Start Import<br/>run(client_id, exchange, symbol, start_date)"]
    ValidateDate["Validate Start Date<br/>Must be before today"]
    InitDriver["Initialize Driver<br/>drivers[exchange]()"]
    CalcLoop["Calculate Loop Length<br/>days_count * 1440 / driver.count"]
    
    LoopStart["For Each Batch<br/>i in range(candles_count)"]
    CalcWindow["Calculate Time Window<br/>temp_start_timestamp<br/>temp_end_timestamp"]
    CheckFuture["Check Future?<br/>temp_start > now"]
    
    CheckExists["Query Database<br/>Candle.select().where().count()"]
    AlreadyExists{"Already Exists?<br/>count == driver.count"}
    
    SkipBatch["Skip Batch<br/>skipped_minutes += driver.count"]
    
    FetchMarket["Fetch from Market<br/>driver.fetch(symbol, temp_start)"]
    ValidateResponse["Validate Response<br/>Check timestamp alignment"]
    
    MissingData{"Missing Data?"}
    GetStartTime["Get First Available<br/>driver.get_starting_time()"]
    CheckBackup{"Has Backup<br/>Exchange?"}
    
    UseBackup["Fetch from Backup<br/>_get_candles_from_backup_exchange()"]
    Recursive["Recursive Import<br/>From first_existing_timestamp"]
    
    FillGaps["Fill Gaps<br/>_fill_absent_candles()"]
    StoreDB["Store in Database<br/>store_candles_list()"]
    
    UpdateProgress["Update Progress<br/>progressbar.update()"]
    PublishRedis["Publish to Redis<br/>sync_publish('progressbar')"]
    Sleep["Sleep<br/>time.sleep(driver.sleep_time)"]
    
    NextBatch["Increment Timestamp<br/>start_date.shift(minutes=driver.count)"]
    
    LoopEnd{"More<br/>Batches?"}
    Success["Publish Success<br/>sync_publish('alert')"]
    End["End"]
    
    Start --> ValidateDate
    ValidateDate --> InitDriver
    InitDriver --> CalcLoop
    CalcLoop --> LoopStart
    
    LoopStart --> CalcWindow
    CalcWindow --> CheckFuture
    CheckFuture -->|Yes| Success
    CheckFuture -->|No| CheckExists
    
    CheckExists --> AlreadyExists
    AlreadyExists -->|Yes| SkipBatch
    AlreadyExists -->|No| FetchMarket
    
    SkipBatch --> UpdateProgress
    
    FetchMarket --> ValidateResponse
    ValidateResponse --> MissingData
    
    MissingData -->|No| FillGaps
    MissingData -->|Yes| GetStartTime
    
    GetStartTime --> CheckBackup
    CheckBackup -->|Yes| UseBackup
    CheckBackup -->|No| Recursive
    
    UseBackup --> FillGaps
    Recursive --> End
    
    FillGaps --> StoreDB
    StoreDB --> UpdateProgress
    
    UpdateProgress --> PublishRedis
    PublishRedis --> Sleep
    Sleep --> NextBatch
    NextBatch --> LoopEnd
    
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| Success
    Success --> End
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:50-217]()

---

## Exchange Driver System

Exchange drivers implement the `CandleExchange` interface and handle exchange-specific API communication, rate limiting, and data formatting.

### Driver Registration

Drivers are mapped to exchange enums in `jesse/modes/import_candles_mode/drivers/__init__.py`. The system supports a wide range of spot and futures exchanges.

| Category | Drivers (Partial List) |
|----------|------------------------|
| **Perpetual Futures** | `BinancePerpetualFutures`, `BybitUSDTPerpetual`, `ApexOmniPerpetual`, `HyperliquidPerpetual`, `LighterPerpetual` |
| **Spot** | `BinanceSpot`, `BybitSpot`, `BitfinexSpot`, `CoinbaseSpot`, `GateSpot` |

**Sources:** [jesse/modes/import_candles_mode/drivers/__init__.py:24-47](), [jesse/enums/__init__.py:66-96]()

### Implementation Example: Binance Driver

The `BinanceMain` driver implements core logic for both Spot and Futures by managing REST endpoints and response validation.

- **Rate Limiting**: Configured at 2 requests per second [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:21]().
- **Batch Size**: Fetches 1000 candles per request [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:20]().
- **Request Management**: Uses `requests.Session` with a retry strategy for 5xx errors [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:27-34]().

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:11-35]()

---

## Candle Fetching and Validation

The import system fetches candles in batches and validates the response before processing. The validation checks ensure temporal continuity and detect exchange maintenance or invalid symbols.

### Response Validation

The system validates that fetched candles start at the requested timestamp with a tolerance of 100 minutes to avoid importing "earliest available" data when the requested range doesn't exist yet.

```python
# jesse/modes/import_candles_mode/__init__.py
time_diff = int((candles[0]['timestamp'] - temp_start_timestamp) / 1000) if len(candles) else 0
if not len(candles) or time_diff < 0 or time_diff > 60*100:
    first_existing_timestamp = driver.get_starting_time(symbol)
    # ... handle missing data logic
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:145-147]()

---

## Gap Filling and Backup Exchanges

When data is missing, Jesse uses two primary strategies: synthetic gap filling and backup exchange fallback.

### Synthetic Candle Generation

The `_fill_absent_candles` function synthesizes candles for missing minutes to maintain a continuous 1m timeline required for backtesting.

- **Before first real candle**: OHLC values all equal the first real candle's open [jesse/modes/import_candles_mode/__init__.py:371-378]().
- **After first real candle**: OHLC values all equal the previous candle's close price, with 0 volume [jesse/modes/import_candles_mode/__init__.py:361-368]().

### Backup Exchange Fallback

Drivers can define a `backup_exchange_class`. If the primary exchange lacks data for a period, Jesse attempts to fetch from the backup.

- **Apex Pro/Omni**: Uses `BinanceSpot` as backup [jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py:13]().
- **Bybit**: Uses `BinanceSpot` as backup [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:15]().
- **Lighter**: Uses `BinancePerpetualFutures` as backup [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:28]().

**Sources:** [jesse/modes/import_candles_mode/__init__.py:219-333](), [jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py:11-13]()

---

## Database Persistence

Candles are persisted to the `Candle` table using the Peewee ORM. The system uses batch inserts with conflict resolution to handle duplicate imports efficiently.

### storage logic

The `store_candles_list` function performs idempotent batch inserts:

```python
# jesse/modes/import_candles_mode/__init__.py
def store_candles_list(candles: List[Dict]) -> None:
    from jesse.models import Candle
    # ... validation
    Candle.insert_many(candles).on_conflict_ignore().execute()
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:392-397]()

---

## Progress Tracking and Redis Integration

The import system provides real-time progress feedback through the `Progressbar` class and Redis pub/sub.

### Progress Reporting

Progress is reported to the dashboard via Redis. When skipping existing candles, updates are throttled to every 100 batches to save resources.

- **Progress Key**: `{APP_PORT}|candle-import-progress|{client_id}` [jesse/modes/import_candles_mode/__init__.py:26]().
- **Persistence**: Progress (percent, ETA, current date) is stored in Redis with a 24-hour TTL [jesse/modes/import_candles_mode/__init__.py:37-45]().

**Sources:** [jesse/modes/import_candles_mode/__init__.py:25-47, 111-112]()

---

## Process Management and Cancellation

Import operations run in isolated processes managed by the `ProcessManager` to prevent blocking the main application thread.

### Cooperative Termination

Worker processes check their status every second. If the `client_id` is removed from the `active-processes` Redis set (via dashboard cancellation), the process raises a `Termination` exception.

```python
# jesse/modes/import_candles_mode/__init__.py
@status_checker.job(interval=timedelta(seconds=1))
def handle_time():
    if is_process_active(client_id) is False:
        raise exceptions.Termination
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:72-75](), [jesse/services/multiprocessing.py:95-96](), [jesse/services/redis.py:73-77]()

---

# Page: Database Models and Persistence

# Database Models and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/closed_trade_controller.py](jesse/controllers/closed_trade_controller.py)
- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/controllers/order_controller.py](jesse/controllers/order_controller.py)
- [jesse/models/Candle.py](jesse/models/Candle.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/Log.py](jesse/models/Log.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/Option.py](jesse/models/Option.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Orderbook.py](jesse/models/Orderbook.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/models/Ticker.py](jesse/models/Ticker.py)
- [jesse/models/Trade.py](jesse/models/Trade.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/repositories/closed_trade_repository.py](jesse/repositories/closed_trade_repository.py)
- [jesse/repositories/order_repository.py](jesse/repositories/order_repository.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)

</details>



This page documents the database models used for persistent storage in Jesse, their schemas, relationships, and persistence patterns. The system uses PostgreSQL with the Peewee ORM for all persistent data storage including historical candles, orders, trades, logs, and session data.

For information about in-memory state management during strategy execution, see [State Management](). For details on importing historical candle data from exchanges, see [5.2. Importing Historical Data]().

---

## Database Architecture Overview

Jesse uses PostgreSQL as its persistent storage layer, accessed through the Peewee ORM [jesse/models/Order.py:1-5](). The database stores both historical market data (candles) and operational data (orders, trades, logs, sessions).

### System Persistence Architecture

```mermaid
graph TB
    subgraph "Core Trading Models"
        Candle["Candle<br/>OHLCV Data<br/>exchange-symbol-timeframe-timestamp"]
        Order["Order<br/>Order Records<br/>session_id-trade_id"]
        ClosedTrade["ClosedTrade<br/>Completed Trades<br/>session_id"]
    end
    
    subgraph "Monitoring Models"
        Log["Log<br/>System Logs<br/>session_id-type-timestamp"]
        LiveEquitySnapshot["LiveEquitySnapshot<br/>Portfolio Snapshots"]
    end
    
    subgraph "Live Data Models"
        Ticker["Ticker<br/>24h Ticker Data"]
        Trade["Trade<br/>Individual Ticks"]
        Orderbook["Orderbook<br/>Order Book Snapshots"]
    end
    
    subgraph "Session Models"
        OptimizationSession["OptimizationSession<br/>Optimization Runs"]
        MonteCarloSession["MonteCarloSession<br/>Monte Carlo Runs"]
        ExchangeApiKeys["ExchangeApiKeys<br/>API Credentials"]
        SignificanceTestSession["SignificanceTestSession<br/>Significance Tests"]
    end
    
    subgraph "Database Layer"
        PostgreSQL[("PostgreSQL<br/>database.db<br/>jesse.services.db")]
    end
    
    subgraph "ORM Layer"
        Peewee["Peewee ORM<br/>playhouse.postgres_ext"]
        Migrator["Migrator<br/>playhouse.migrate<br/>PostgresqlMigrator"]
    end
    
    Candle --> Peewee
    Order --> Peewee
    ClosedTrade --> Peewee
    Log --> Peewee
    LiveEquitySnapshot --> Peewee
    Ticker --> Peewee
    Trade --> Peewee
    Orderbook --> Peewee
    OptimizationSession --> Peewee
    MonteCarloSession --> Peewee
    ExchangeApiKeys --> Peewee
    SignificanceTestSession --> Peewee
    
    Peewee --> PostgreSQL
    Migrator --> PostgreSQL
```

**Sources:** [jesse/models/__init__.py:1-20](), [jesse/services/migrator.py:1-38](), [jesse/models/Order.py:1-12]()

---

## Model Base Pattern

All database models in Jesse follow a consistent pattern using Peewee ORM with PostgreSQL-specific extensions. Each model defines its schema, indexes, and metadata in a standardized way.

### Common Model Structure

Every model includes:
- **UUID Primary Key**: Models use `UUIDField(primary_key=True)` or `peewee.UUIDField` for the `id` field [jesse/models/Order.py:14](), [jesse/models/ClosedTrade.py:19]().
- **Timestamps**: Stored as `BigIntegerField` in milliseconds [jesse/models/Order.py:31-34]().
- **Meta Class**: Defines the database connection and composite indexes [jesse/models/Order.py:41-45]().
- **Custom Constructor**: Handles attribute assignment from dictionaries [jesse/models/Order.py:47-54](), [jesse/models/ClosedTrade.py:40-47]().

**Sources:** [jesse/models/Order.py:12-54](), [jesse/models/ClosedTrade.py:16-53]()

---

## Core Trading Models

### Order Model

The `Order` model tracks all orders submitted during backtesting and live trading. Each order record captures its lifecycle from submission through execution or cancellation.

#### Schema Definition

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUIDField | Jesse-generated order ID [jesse/models/Order.py:14]() |
| `trade_id` | UUIDField | Associated trade ID [jesse/models/Order.py:15]() |
| `session_id` | UUIDField | Session identifier [jesse/models/Order.py:16]() |
| `exchange_id` | CharField | Exchange-assigned order ID (live only) [jesse/models/Order.py:19]() |
| `vars` | JSONField | Exchange-specific metadata [jesse/models/Order.py:21]() |
| `symbol` | CharField | Trading pair [jesse/models/Order.py:22]() |
| `exchange` | CharField | Exchange name [jesse/models/Order.py:23]() |
| `side` | CharField | 'buy' or 'sell' [jesse/models/Order.py:24]() |
| `type` | CharField | Order type (MARKET, LIMIT, etc.) [jesse/models/Order.py:25]() |
| `reduce_only` | BooleanField | Position reduction flag [jesse/models/Order.py:26]() |
| `qty` | FloatField | Order quantity [jesse/models/Order.py:27]() |
| `filled_qty` | FloatField | Filled quantity [jesse/models/Order.py:28]() |
| `price` | FloatField | Limit/stop price [jesse/models/Order.py:29]() |
| `status` | CharField | ACTIVE, EXECUTED, CANCELED, etc. [jesse/models/Order.py:30]() |
| `created_at` | BigIntegerField | Submission timestamp [jesse/models/Order.py:31]() |
| `executed_at` | BigIntegerField | Execution timestamp [jesse/models/Order.py:33]() |
| `fee` | FloatField | Transaction fee [jesse/models/Order.py:39]() |

#### Order Lifecycle and Status

Orders transition through states defined in `jesse.enums.order_statuses` [jesse/models/Order.py:4]().

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: create_order()
    ACTIVE --> QUEUED: queue_order() (Live distance check)
    QUEUED --> ACTIVE: resubmit_order()
    ACTIVE --> PARTIALLY_FILLED: execute_order_partially()
    ACTIVE --> EXECUTED: execute_order()
    PARTIALLY_FILLED --> EXECUTED: Full fill
    ACTIVE --> CANCELED: cancel_order()
    PARTIALLY_FILLED --> CANCELED: cancel_order()
    EXECUTED --> [*]
    CANCELED --> [*]
```

**Sources:** [jesse/models/Order.py:12-130](), [jesse/services/order_service.py:15-187]()

---

### ClosedTrade Model

A `ClosedTrade` represents a completed trading cycle (opening and closing a position). It links multiple `Order` records together via `trade_id`.

#### Computed Properties
Unlike the Order model which is mostly a data container, `ClosedTrade` provides heavy logic for performance metrics:
- **PNL**: Calculated as `qty * (exit_price - entry_price)` minus fees [jesse/models/ClosedTrade.py:110-119]().
- **ROI**: Calculated as `pnl / total_cost * 100` [jesse/models/ClosedTrade.py:129-134]().
- **Entry/Exit Price**: Volume-weighted average price calculated from the underlying `buy_orders` and `sell_orders` [jesse/models/ClosedTrade.py:168-199]().

**Sources:** [jesse/models/ClosedTrade.py:16-204](), [jesse/repositories/closed_trade_repository.py:19-40]()

---

## Position Persistence

While `Position` is a model class, it is primarily used for **in-memory state management** during a session [jesse/models/Position.py:6-22](). It tracks real-time data like `mark_price`, `liquidation_price`, and unrealized `pnl` [jesse/models/Position.py:32-163]().

Persistence of position data usually occurs indirectly through the `ClosedTrade` and `Order` records that document the changes to that position.

**Sources:** [jesse/models/Position.py:6-262]()

---

## Data Persistence Patterns

Jesse uses Repository and Service layers to manage the flow of data between the in-memory `Store` and the PostgreSQL database.

### Persistence Flow (Live Trading)

```mermaid
sequenceDiagram
    participant Strategy
    participant OrderService as jesse.services.order_service
    participant OrderRepo as jesse.repositories.order_repository
    participant DB as PostgreSQL
    participant Store as jesse.store.orders

    Strategy->>OrderService: create_order(attributes)
    OrderService->>Store: add_order(order)
    OrderService->>OrderRepo: store_or_update(order)
    OrderRepo->>DB: Order.insert(**d).execute()
    
    Note over Strategy,DB: Upon Execution
    
    OrderService->>OrderRepo: update(order)
    OrderRepo->>DB: Order.update(status='executed')...
```

### Key Persistence Functions

- **`order_repository.store_or_update(order)`**: Checks if an order exists by `exchange_id` or `id` and either updates the existing record or inserts a new one [jesse/repositories/order_repository.py:124-190]().
- **`closed_trade_repository.populate_order_arrays(trade)`**: Reconstructs a trade's internal numpy arrays by querying the `Order` table for all executed orders matching the `trade_id` [jesse/repositories/closed_trade_repository.py:19-40]().
- **`order_service.execute_order(order)`**: Updates the order status to `EXECUTED`, calculates fees (for backtesting), and triggers database updates via repository [jesse/services/order_service.py:50-98]().

**Sources:** [jesse/repositories/order_repository.py:124-190](), [jesse/repositories/closed_trade_repository.py:19-40](), [jesse/services/order_service.py:15-98]()

---

## Migration System

Jesse manages schema evolution through a custom migration runner [jesse/services/migrator.py:6-38]().

### Migration Process
1. **Connection**: Opens a database connection [jesse/services/migrator.py:16]().
2. **Table Checks**: Iterates through core tables (`candle`, `closedtrade`, `order`, etc.) [jesse/services/migrator.py:21-32]().
3. **Action Execution**: Applies `ADD`, `DROP`, `RENAME`, or `MODIFY_TYPE` actions [jesse/services/migrator.py:10-13]().
4. **Initialization**: Calls `create_tables(..., safe=True)` to ensure any missing tables are created [jesse/services/migrator.py:36]().

### Example: Order Table Migrations
The migrator ensures the `order` table has modern fields like `jesse_submitted`, `submitted_via`, and `fee`, adding them if they are missing from older installations [jesse/services/migrator.py:85-94]().

**Sources:** [jesse/services/migrator.py:1-163]()

---

## Exchange API Keys Persistence

API keys are stored in the `ExchangeApiKeys` table [jesse/models/ExchangeApiKeys.py:9-16]().

- **Storage**: Keys are created with a unique name and associated with a specific exchange [jesse/modes/exchange_api_keys.py:70-80]().
- **Additional Fields**: Complex exchange-specific requirements (like sub-account IDs or passphrases) are stored as a JSON-encoded string in `additional_fields` [jesse/models/ExchangeApiKeys.py:15](), [jesse/models/ExchangeApiKeys.py:32-33]().

**Sources:** [jesse/models/ExchangeApiKeys.py:9-33](), [jesse/modes/exchange_api_keys.py:35-100]()

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/enums/__init__.py](jesse/enums/__init__.py)
- [jesse/exceptions/__init__.py](jesse/exceptions/__init__.py)
- [jesse/info.py](jesse/info.py)
- [jesse/models/Exchange.py](jesse/models/Exchange.py)
- [jesse/models/FuturesExchange.py](jesse/models/FuturesExchange.py)
- [jesse/models/SpotExchange.py](jesse/models/SpotExchange.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/__init__.py](jesse/modes/import_candles_mode/drivers/Lighter/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py](jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py)
- [jesse/modes/import_candles_mode/drivers/__init__.py](jesse/modes/import_candles_mode/drivers/__init__.py)
- [jesse/modes/utils.py](jesse/modes/utils.py)
- [jesse/store/state_exchanges.py](jesse/store/state_exchanges.py)
- [jesse/store/state_positions.py](jesse/store/state_positions.py)
- [tests/test_exchange.py](tests/test_exchange.py)

</details>



Jesse provides an exchange abstraction layer that enables trading strategies to work across multiple cryptocurrency exchanges without modification. This abstraction handles the complexities of different exchange APIs, trading mechanisms (spot vs. futures), and data formats through a unified interface.

The exchange integration system consists of three main components:
1. **Exchange Models** — Abstract representations of exchanges that manage balance, margin, and order state.
2. **Exchange Drivers** — Exchange-specific implementations for data fetching and order execution.
3. **Exchange Configuration** — Static metadata defining capabilities, fees, and supported timeframes.

This page provides a high-level overview of the exchange abstraction layer. For detailed implementation information, see:
- [Exchange Configuration](#6.1) — Structure of `exchange_info`, supported exchanges, and fees.
- [Exchange Models and Margin Calculations](#6.2) — `FuturesExchange` and `SpotExchange` implementations.
- [Exchange Drivers](#6.3) — Driver pattern, `CandleExchange` interface, and specific exchange implementations.

## Exchange Abstraction Architecture

Jesse's exchange architecture separates exchange-specific logic from strategy logic, allowing strategies to be exchange-agnostic.

### Exchange Class Hierarchy

The exchange abstraction is built on an abstract base class with two concrete implementations:

```mermaid
classDiagram
    class Exchange {
        <<Abstract>>
        +name: str
        +starting_balance: float
        +fee_rate: float
        +type: str
        +assets: dict
        +starting_assets: dict
        +available_assets: dict
        +wallet_balance()*
        +available_margin()*
        +on_order_submission(order)*
        +on_order_execution(order)*
        +on_order_cancellation(order)*
    }
    
    class SpotExchange {
        +stop_orders_sum: dict
        +limit_orders_sum: dict
        +wallet_balance()
        +available_margin()
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    class FuturesExchange {
        +futures_leverage_mode: str
        +futures_leverage: int
        +_available_margin: float
        +_wallet_balance: float
        +wallet_balance()
        +available_margin()
        +charge_fee(amount)
        +add_realized_pnl(realized_pnl)
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    Exchange <|-- SpotExchange
    Exchange <|-- FuturesExchange
```

**Diagram: Exchange Model Class Hierarchy**

Sources: [jesse/models/Exchange.py:9-75](), [jesse/models/SpotExchange.py:10-147](), [jesse/models/FuturesExchange.py:13-185]()

The `Exchange` abstract base class at [jesse/models/Exchange.py:9-75]() defines the interface that all exchange implementations must provide. It declares abstract methods for:
- `wallet_balance()` — Returns the total account balance.
- `available_margin()` — Returns the available balance for new orders.
- `on_order_submission(order)` — Handles order submission state changes.
- `on_order_execution(order)` — Handles order execution state changes.
- `on_order_cancellation(order)` — Handles order cancellation state changes.

### Exchange Initialization Flow

Exchange instances are created during system startup based on the configuration:

```mermaid
flowchart TD
    Config["config['env']['exchanges']"]
    ExchangesState["ExchangesState.get_exchange(name)"]
    GetType["get_exchange_type(name)"]
    CheckType{"exchange_type?"}
    CreateSpot["SpotExchange(name, balance, fee)"]
    CreateFutures["FuturesExchange(name, balance, fee, mode, leverage)"]
    Store["store.exchanges.storage[name]"]
    
    Config --> ExchangesState
    ExchangesState --> GetType
    GetType --> CheckType
    CheckType -->|"'spot'"| CreateSpot
    CheckType -->|"'futures'"| CreateFutures
    CreateSpot --> Store
    CreateFutures --> Store
```

**Diagram: Exchange Instance Creation Process**

Sources: [jesse/store/state_exchanges.py:5-18](), [jesse/modes/utils.py:49-59]()

The `ExchangesState` class at [jesse/store/state_exchanges.py:5-18]() manages the lifecycle of exchange models. The `get_exchange_type()` helper at [jesse/modes/utils.py:49-59]() determines whether an exchange should use spot or futures logic based on `exchange_info` or user configuration.

## Spot vs. Futures Exchanges

Jesse supports both spot and futures exchanges, which have fundamentally different trading mechanics and balance management.

### Key Differences

| Aspect | Spot Exchange | Futures Exchange |
|--------|---------------|------------------|
| **Implementation** | `SpotExchange` | `FuturesExchange` |
| **Asset Ownership** | Direct ownership of assets | Contract-based (derivatives) |
| **Leverage** | No leverage (1x) | Configurable leverage (e.g., 10x, 20x) |
| **Balance Calculation** | Simple asset balance | Margin-based with PnL adjustments |
| **Order Validation** | Must own sufficient base/quote asset | Must have sufficient margin |
| **Settlement** | Immediate asset exchange | Mark-to-market settlement |
| **PnL Realization** | Realized on asset sale | Realized on position close |

Sources: [jesse/models/SpotExchange.py:10-147](), [jesse/models/FuturesExchange.py:13-185]()

For details on margin logic, see [Exchange Models and Margin Calculations](#6.2).

## Supported Exchanges and Configuration

Jesse supports a wide range of exchanges defined in `jesse/info.py`. Each entry in `exchange_info` specifies the capabilities of the exchange.

### Supported Exchanges (Selection)

| Exchange Name | Type | Backtesting | Live Trading | Fee |
|---------------|------|-------------|--------------|-----|
| `BINANCE_SPOT` | spot | True | True | 0.001 |
| `BINANCE_PERPETUAL_FUTURES` | futures | True | True | 0.0004 |
| `BYBIT_USDT_PERPETUAL` | futures | True | True | 0.00055 |
| `BYBIT_SPOT` | spot | True | True | 0.001 |
| `BITFINEX_SPOT` | spot | True | False | 0.002 |
| `HYPERLIQUID_PERPETUAL` | futures | True | True | 0.0001 |

Sources: [jesse/info.py:38-428](), [jesse/enums/__init__.py:66-96]()

### Exchange Timeframes

Each exchange has a list of supported timeframes. For example:
- **Binance**: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1D [jesse/info.py:16-17]()
- **Bybit**: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1D [jesse/info.py:14-15]()
- **Coinbase**: 1m, 5m, 15m, 1h, 6h, 1D [jesse/info.py:18-19]()

For details on configuration, see [Exchange Configuration](#6.1).

## Exchange Drivers System

Jesse uses a driver pattern to interface with external APIs. Drivers are primarily used for importing historical data and managing real-time candle updates.

```mermaid
graph TD
    A["Driver Registry"] -->|maps exchange to| B["Exchange-specific Drivers"]
    B -->|implements| C["CandleExchange Interface"]
    
    B --> D["Binance Drivers"]
    B --> E["Bybit Drivers"]
    B --> F["Lighter Drivers"]
    B --> G["Apex Drivers"]
    
    H["import_candles_mode"] -->|uses| A
    I["Live Session"] -->|uses| B
```

**Diagram: Exchange Driver Architecture**

Sources: [jesse/modes/import_candles_mode/drivers/__init__.py:24-47](), [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:10-21]()

Each driver (e.g., `LighterMain`) inherits from `CandleExchange` and implements:
- `get_available_symbols()`: Fetches list of tradable pairs [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:43-56]()
- `get_starting_time()`: Finds the oldest available candle [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:58-77]()
- `fetch()`: Retrieves a batch of candles [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:79-114]()

For details on drivers, see [Exchange Drivers](#6.3).

## Order Management and State

The Exchange models act as the source of truth for balances and order state during execution.

### Order Lifecycle Hooks

When an `Order` changes status, the corresponding exchange model is notified:
- `on_order_submission(order)`: Validates balance/margin before allowing the order. [jesse/models/FuturesExchange.py:106-129]()
- `on_order_execution(order)`: Adjusts assets and charges fees. [jesse/models/SpotExchange.py:75-106]()
- `on_order_cancellation(order)`: Reverses balance reservations. [jesse/models/FuturesExchange.py:149-166]()

### Error Handling

The system raises specific exceptions for exchange-related failures:
- `InsufficientMargin`: Raised by `FuturesExchange` when leverage-adjusted order size exceeds available capital. [jesse/exceptions/__init__.py:82-83]()
- `InsufficientBalance`: Raised by `SpotExchange` when the wallet lacks the required asset. [jesse/exceptions/__init__.py:86-87]()
- `ExchangeInMaintenance`: Raised during live trading if the API is unavailable. [jesse/exceptions/__init__.py:43-44]()

Sources: [jesse/exceptions/__init__.py:1-112]()

---

# Page: Exchange Configuration

# Exchange Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/enums/__init__.py](jesse/enums/__init__.py)
- [jesse/info.py](jesse/info.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/__init__.py](jesse/modes/import_candles_mode/drivers/Lighter/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py](jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py)
- [jesse/modes/import_candles_mode/drivers/__init__.py](jesse/modes/import_candles_mode/drivers/__init__.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)

</details>



## Purpose and Scope

This document describes the exchange configuration system in Jesse, which defines the capabilities, fees, timeframes, and trading modes supported by each cryptocurrency exchange. The configuration is centralized in the `exchange_info` structure and serves as the single source of truth for exchange metadata throughout the framework.

For information about exchange models and margin calculations, see [6.2 Exchange Models and Margin Calculations](). For details on exchange drivers that fetch historical data and execute live trades, see [6.3 Exchange Drivers]().

## Overview

Exchange configuration in Jesse is primarily defined in [jesse/info.py](). This file contains:
- The `exchange_info` dictionary mapping exchange names to their metadata.
- Timeframe constants for each supported exchange.
- Logic to determine Jesse's internally supported timeframes for candle generation.

The configuration system allows Jesse to validate routes, determine capabilities, calculate fees, and manage API keys for live trading.

Sources: [jesse/info.py:1-1250](), [jesse/enums/__init__.py:66-96]()

## Exchange Information Structure

The `exchange_info` dictionary is the central registry for all exchange metadata. Each exchange is keyed by its name from the `exchanges` enum and contains a standardized configuration object.

### Configuration Schema

```mermaid
graph TB
    subgraph "jesse/info.py: exchange_info Dictionary"
        ExchangeKey["Exchange Name<br/>(from jesse/enums/exchanges)"]
    end
    
    subgraph "Exchange Configuration Object"
        Name["name: str<br/>Exchange identifier"]
        URL["url: str<br/>Exchange website"]
        Fee["fee: float<br/>Default trading fee"]
        Type["type: str<br/>'futures' or 'spot'"]
        Settlement["settlement_currency: str<br/>USDT, USDC, etc.<br/>(futures only)"]
        LevModes["supported_leverage_modes: list<br/>['cross', 'isolated']"]
        Timeframes["supported_timeframes: list<br/>Available candle intervals"]
        Modes["modes: dict<br/>backtesting: bool<br/>live_trading: bool"]
        Plan["required_live_plan: str<br/>'free' or 'premium'"]
    end
    
    ExchangeKey --> Name
    ExchangeKey --> URL
    ExchangeKey --> Fee
    ExchangeKey --> Type
    ExchangeKey --> Settlement
    ExchangeKey --> LevModes
    ExchangeKey --> Timeframes
    ExchangeKey --> Modes
    ExchangeKey --> Plan
```

**Diagram: Exchange Configuration Schema**

Sources: [jesse/info.py:38-436]()

### Example Configuration: Lighter Perpetual

Lighter is an example of a decentralized exchange integration that supports specific timeframes and requires a premium plan for live trading.

```python
# jesse/info.py:417-431
exchanges_enums.LIGHTER_PERPETUAL: {
    "name": exchanges_enums.LIGHTER_PERPETUAL,
    "url": "https://lighter.xyz",
    "fee": 0.0001,
    "type": "futures",
    "supported_leverage_modes": ["cross"],
    "supported_timeframes": LIGHTER_TIMEFRAMES,
    "modes": {
        "backtesting": False,
        "live_trading": True,
    },
    "required_live_plan": "premium",
}
```

Sources: [jesse/info.py:417-431](), [jesse/info.py:35-36]()

## Supported Exchanges

Jesse supports multiple exchanges across futures and spot markets. Exchange names are defined as constants in the `exchanges` dataclass within the enums module.

### Exchange Name Enumeration

```mermaid
graph LR
    subgraph "jesse/enums/__init__.py: exchanges"
        ExchangesEnum["@dataclass<br/>exchanges"]
    end
    
    subgraph "Futures Exchanges"
        BinanceFutures["BINANCE_PERPETUAL_FUTURES"]
        BybitUSDT["BYBIT_USDT_PERPETUAL"]
        BybitUSDC["BYBIT_USDC_PERPETUAL"]
        ApexOmni["APEX_OMNI_PERPETUAL"]
        Hyperliquid["HYPERLIQUID_PERPETUAL"]
        Lighter["LIGHTER_PERPETUAL"]
        Dydx["DYDX_PERPETUAL"]
    end
    
    subgraph "Spot Exchanges"
        BinanceSpot["BINANCE_SPOT"]
        BybitSpot["BYBIT_SPOT"]
        Coinbase["COINBASE_SPOT"]
        Bitfinex["BITFINEX_SPOT"]
        GateSpot["GATE_SPOT"]
    end
    
    subgraph "Testnets"
        BinanceTest["BINANCE_PERPETUAL_FUTURES_TESTNET"]
        BybitTest["BYBIT_USDT_PERPETUAL_TESTNET"]
        LighterTest["LIGHTER_PERPETUAL_TESTNET"]
    end
    
    ExchangesEnum --> BinanceFutures
    ExchangesEnum --> BybitUSDT
    ExchangesEnum --> BybitUSDC
    ExchangesEnum --> ApexOmni
    ExchangesEnum --> Hyperliquid
    ExchangesEnum --> Lighter
    ExchangesEnum --> BinanceSpot
    ExchangesEnum --> BybitSpot
    ExchangesEnum --> Coinbase
    ExchangesEnum --> Bitfinex
    ExchangesEnum --> BinanceTest
    ExchangesEnum --> BybitTest
    ExchangesEnum --> LighterTest
```

**Diagram: Exchange Name Constants**

Sources: [jesse/enums/__init__.py:66-96]()

## Timeframe Configuration

Each exchange supports a specific set of timeframes for historical data and live trading. Jesse defines these lists to validate strategy configurations.

### Timeframe Constants

| Exchange Group | Supported Timeframes (Examples) | Source |
| :--- | :--- | :--- |
| **Binance** | 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1D | [jesse/info.py:16-17]() |
| **Bybit** | 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1D | [jesse/info.py:14-15]() |
| **Lighter** | 1m, 5m, 15m, 30m, 1h, 4h, 12h, 1D | [jesse/info.py:35-36]() |
| **Hyperliquid** | 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1D | [jesse/info.py:30-31]() |

Sources: [jesse/info.py:14-36](), [jesse/enums/__init__.py:27-45]()

## Exchange API Key Management

For live trading, Jesse persists exchange API credentials in the database using the `ExchangeApiKeys` model.

### API Key Persistence

The `ExchangeApiKeys` model stores the necessary credentials to authenticate with exchange APIs. It includes support for additional fields (like passphrase or subaccount IDs) via a JSON-encoded text field.

```python
# jesse/models/ExchangeApiKeys.py:9-16
class ExchangeApiKeys(peewee.Model):
    id = peewee.UUIDField(primary_key=True)
    exchange_name = peewee.CharField()
    name = peewee.CharField(unique=True)
    api_key = peewee.CharField()
    api_secret = peewee.CharField()
    additional_fields = peewee.TextField() # Stores JSON
    created_at = peewee.DateTimeField()
```

### Key Management Functions

The system provides utility functions to manage these keys through the web interface or API:

- `get_exchange_api_keys()`: Fetches all stored keys from the database. [jesse/modes/exchange_api_keys.py:9-32]()
- `store_exchange_api_keys()`: Validates and creates a new key record. [jesse/modes/exchange_api_keys.py:35-100]()
- `delete_exchange_api_keys()`: Removes a key record by ID. [jesse/modes/exchange_api_keys.py:103-124]()

Sources: [jesse/models/ExchangeApiKeys.py:9-38](), [jesse/modes/exchange_api_keys.py:9-124]()

## Live Trading Integration

When starting a live session, the `live_controller` uses the exchange configuration to initialize the trading environment.

```mermaid
sequenceDiagram
    participant UI as Web Dashboard
    participant LC as live_controller.py
    participant LSR as live_session_repository
    participant PM as process_manager
    participant LM as jesse_live.live_mode

    UI->>LC: POST /live (exchange, api_key_id, routes)
    LC->>LSR: store_live_session(status=STARTING)
    LC->>PM: add_task(live_mode.run, exchange, api_key_id)
    PM->>LM: run(session_id, exchange, config)
```

**Diagram: Live Session Initialization**

In this flow, the `exchange` parameter must match a valid key in `exchange_info`. The `api_key_id` refers to a record in the `ExchangeApiKeys` table.

Sources: [jesse/controllers/live_controller.py:27-72](), [jesse/modes/exchange_api_keys.py:45-49]()

## Database Migrations for Exchange Data

Jesse uses a migration system to ensure the database schema stays in sync with exchange-related models. The `migrator` handles updates to tables like `candle`, `order`, and `exchange_api_keys`.

- **`_candle` migration**: Ensures indexes exist for `exchange`, `symbol`, `timeframe`, and `timestamp`. [jesse/services/migrator.py:41-50]()
- **`_order` migration**: Adds fields like `order_exist_in_exchange` and `fee` to track live execution details. [jesse/services/migrator.py:85-98]()
- **`_exchange_api_keys` migration**: Manages the schema for API key storage. [jesse/services/migrator.py:125-130]()

Sources: [jesse/services/migrator.py:1-160]()

---

# Page: Exchange Models and Margin Calculations

# Exchange Models and Margin Calculations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/exceptions/__init__.py](jesse/exceptions/__init__.py)
- [jesse/models/Exchange.py](jesse/models/Exchange.py)
- [jesse/models/FuturesExchange.py](jesse/models/FuturesExchange.py)
- [jesse/models/SpotExchange.py](jesse/models/SpotExchange.py)
- [jesse/modes/utils.py](jesse/modes/utils.py)
- [jesse/services/strategy_service.py](jesse/services/strategy_service.py)
- [jesse/store/state_exchanges.py](jesse/store/state_exchanges.py)
- [jesse/store/state_positions.py](jesse/store/state_positions.py)
- [jesse/strategies/TestProperBalanceHanldingInSpotAfterOrderCancellation/__init__.py](jesse/strategies/TestProperBalanceHanldingInSpotAfterOrderCancellation/__init__.py)
- [tests/test_exchange.py](tests/test_exchange.py)
- [tests/test_state_exchanges.py](tests/test_state_exchanges.py)

</details>



This page documents the exchange model architecture in Jesse, specifically the `Exchange` abstract base class and its two implementations: `FuturesExchange` and `SpotExchange`. These classes manage account balances, calculate available margin, validate orders against balance constraints, and handle fee deductions. For information about exchange configuration and capabilities, see [Exchange Configuration](#6.1). For details on how these models integrate with exchange drivers, see [Exchange Drivers](#6.3).

## Exchange Model Architecture

Jesse uses an abstract base class `Exchange` with two concrete implementations that model different trading modes:

| Class | File | Trading Mode | Balance Model |
|-------|------|--------------|---------------|
| `Exchange` | [jesse/models/Exchange.py:9-75]() | Abstract base | Defines interface |
| `FuturesExchange` | [jesse/models/FuturesExchange.py:13-177]() | Futures/derivatives | Single settlement currency with leverage |
| `SpotExchange` | [jesse/models/SpotExchange.py:10-147]() | Spot/cash | Multiple assets (base + quote) |

The exchange instances are created and stored in `ExchangesState` during initialization based on the configured exchange type.

```mermaid
classDiagram
    class Exchange {
        <<abstract>>
        +dict assets
        +dict starting_assets
        +dict available_assets
        +float fee_rate
        +dict buy_orders
        +dict sell_orders
        +str settlement_currency
        +wallet_balance()* float
        +available_margin()* float
        +on_order_submission(order)*
        +on_order_execution(order)*
        +on_order_cancellation(order)*
    }
    
    class FuturesExchange {
        -float _available_margin
        -float _wallet_balance
        -float _started_balance
        +str futures_leverage_mode
        +int futures_leverage
        +wallet_balance() float
        +available_margin() float
        +charge_fee(amount)
        +add_realized_pnl(pnl)
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    class SpotExchange {
        -float _started_balance
        +dict stop_orders_sum
        +dict limit_orders_sum
        +wallet_balance() float
        +available_margin() float
        +on_order_submission(order)
        +on_order_execution(order)
        +on_order_cancellation(order)
        +update_from_stream(data)
    }
    
    class ExchangesState {
        +dict storage
        +get_exchange(name)
        +trading_exchange
    }
    
    Exchange <|-- FuturesExchange
    Exchange <|-- SpotExchange
    ExchangesState --> Exchange
```

**Sources:** [jesse/models/Exchange.py:9-75](), [jesse/models/FuturesExchange.py:13-35](), [jesse/models/SpotExchange.py:10-20](), [jesse/store/state_exchanges.py:5-18]()

## FuturesExchange Model

The `FuturesExchange` class models perpetual futures and derivatives trading where:
- All positions are margined in a single settlement currency (typically USDT) [jesse/models/FuturesExchange.py:25-26]().
- Leverage multiplies buying power [jesse/models/FuturesExchange.py:115]().
- Unrealized PNL affects available margin [jesse/models/FuturesExchange.py:70]().
- Positions can be long or short without owning the underlying asset.

### Initialization

The constructor accepts leverage configuration and initializes internal state for live trading and backtesting [jesse/models/FuturesExchange.py:14-34]():

```python
FuturesExchange(
    name: str,
    starting_balance: float,
    fee_rate: float,
    futures_leverage_mode: str,  # 'cross' or 'isolated'
    futures_leverage: int         # e.g., 1, 2, 5, 10, 20
)
```

**Sources:** [jesse/models/FuturesExchange.py:14-34]()

### Balance Properties

The futures exchange maintains three key balance metrics with different behavior in live trading vs backtesting:

| Property | Live Trading | Backtesting/Paper Trading |
|----------|-------------|---------------------------|
| `wallet_balance` | Returns `_wallet_balance` [jesse/models/FuturesExchange.py:46]() | Returns `assets[settlement_currency]` [jesse/models/FuturesExchange.py:48]() |
| `available_margin` | Returns `_available_margin` [jesse/models/FuturesExchange.py:53]() | Calculated dynamically [jesse/models/FuturesExchange.py:56-83]() |
| `started_balance` | Returns `_started_balance` [jesse/models/FuturesExchange.py:39]() | Returns `starting_assets[jh.app_currency()]` [jesse/models/FuturesExchange.py:41]() |

**Sources:** [jesse/models/FuturesExchange.py:36-83]()

### Available Margin Calculation

The `available_margin` property determines how much capital can be used for new positions.

```mermaid
graph TB
    Start["available_margin calculation"]
    WalletBal["margin = wallet_balance"]
    InitSpent["total_spent = 0"]
    
    LoopStart["For each asset (except settlement)"]
    GetPosition["Get position from store.positions.get_position"]
    
    CheckOpen{"Position.is_open?"}
    AddCost["total_spent += position.total_cost"]
    SubtractPNL["total_spent -= position.pnl"]
    
    GetOrders["Get buy_orders and sell_orders"]
    CalcOrdersSum["sum_buy = (qty * price).sum()<br/>sum_sell = (qty * price).sum()"]
    AddOrders["total_spent += max(abs(sum_buy), abs(sum_sell)) / futures_leverage"]
    
    NextAsset["Next asset"]
    LoopEnd{"More assets?"}
    
    FinalCalc["margin -= total_spent"]
    Return["Return margin"]
    
    Start --> WalletBal
    WalletBal --> InitSpent
    InitSpent --> LoopStart
    LoopStart --> GetPosition
    GetPosition --> CheckOpen
    CheckOpen -->|Yes| AddCost
    AddCost --> SubtractPNL
    SubtractPNL --> GetOrders
    CheckOpen -->|No| GetOrders
    GetOrders --> CalcOrdersSum
    CalcOrdersSum --> AddOrders
    AddOrders --> NextAsset
    NextAsset --> LoopEnd
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| FinalCalc
    FinalCalc --> Return
```

**Key components of the calculation:**

1. **Start with wallet balance** - The total settlement currency balance [jesse/models/FuturesExchange.py:56]().
2. **Subtract open position costs** - For each open position, add `total_cost` and subtract unrealized `pnl` [jesse/models/FuturesExchange.py:68-70]().
3. **Subtract reserved capital for orders** - Calculate the maximum of buy orders sum and sell orders sum for that asset, divided by leverage [jesse/models/FuturesExchange.py:73-78]().
4. **Return remaining margin** - The final amount available for new positions [jesse/models/FuturesExchange.py:81-83]().

**Sources:** [jesse/models/FuturesExchange.py:51-83]()

### Order Validation with Leverage

When an order is submitted via `on_order_submission()`, the futures exchange validates that sufficient margin is available [jesse/models/FuturesExchange.py:113-120]().

The validation logic:

1. **Skip in live trading** - Real exchanges handle validation [jesse/models/FuturesExchange.py:107-108]().
2. **Check `reduce_only`** - Validation is skipped for reduce-only orders [jesse/models/FuturesExchange.py:113]().
3. **Calculate effective order size** - `abs(order.qty * order.price) / self.futures_leverage` [jesse/models/FuturesExchange.py:115]().
4. **Check against available margin** - If effective size exceeds `available_margin`, raise `InsufficientMargin` [jesse/models/FuturesExchange.py:117-120]().
5. **Update tracking arrays** - Add order to `buy_orders` or `sell_orders` DynamicNumpyArrays [jesse/models/FuturesExchange.py:125-128]().

**Sources:** [jesse/models/FuturesExchange.py:106-129](), [jesse/exceptions/__init__.py:82-83]()

### Fee and PNL Management

The futures exchange provides methods to manage fees and realized PNL:

**`charge_fee(amount)`** - Deducts trading fees from the settlement currency balance [jesse/models/FuturesExchange.py:85-95]():
```python
fee_amount = abs(amount) * self.fee_rate
self.assets[self.settlement_currency] -= fee_amount
```

**`add_realized_pnl(realized_pnl)`** - Adds or subtracts realized profit/loss when a position closes [jesse/models/FuturesExchange.py:97-104]():
```python
self.assets[self.settlement_currency] += realized_pnl
```

**Sources:** [jesse/models/FuturesExchange.py:85-104]()

### Live Trading Updates

The `update_from_stream(data)` method updates exchange state from WebSocket data in live trading mode [jesse/models/FuturesExchange.py:167-176]():

```python
self._available_margin = data['available_margin']
self._wallet_balance = data['wallet_balance']
if self._started_balance == 0:
    self._started_balance = self._wallet_balance
```

**Sources:** [jesse/models/FuturesExchange.py:167-176]()

## SpotExchange Model

The `SpotExchange` class models traditional spot/cash trading where assets are bought and sold directly without leverage [jesse/models/SpotExchange.py:10-12]().

### Initialization

The constructor initializes tracking for asset balances and pending order sums [jesse/models/SpotExchange.py:11-16]().

### Order Validation

The `on_order_submission()` method validates that sufficient assets exist for the order type:

**BUY order validation** [jesse/models/SpotExchange.py:49-56]():
- Deducts `abs(order.qty) * order.price` from the settlement currency balance.
- Raises `InsufficientBalance` if the balance would drop below zero.

**SELL order validation** [jesse/models/SpotExchange.py:58-73]():
- Tracks cumulative sell amount including existing limit/stop orders for that symbol.
- Validates that the total selling amount does not exceed the `base_asset` balance.
- Raises `InsufficientBalance` if validation fails.

**Sources:** [jesse/models/SpotExchange.py:36-74](), [jesse/exceptions/__init__.py:86-87]()

### Order Execution

The `on_order_execution()` method updates asset balances when orders execute [jesse/models/SpotExchange.py:75-106]():

**For BUY orders:**
- Increases the base asset balance by `abs(order.qty) * (1 - self.fee_rate)` [jesse/models/SpotExchange.py:90]().

**For SELL orders:**
- Increases the settlement currency balance by `(order_qty * order.price) * (1 - self.fee_rate)` [jesse/models/SpotExchange.py:101-103]().
- Decreases the base asset balance by the order quantity [jesse/models/SpotExchange.py:105]().

**Sources:** [jesse/models/SpotExchange.py:75-106]()

## Portfolio Balance Tracking

The system tracks the daily portfolio balance for performance analysis via `save_daily_portfolio_balance()` in `jesse/modes/utils.py`.

```mermaid
graph TD
    Start["save_daily_portfolio_balance()"]
    GetExchange["Get exchange from store.exchanges"]
    CheckType{"exchange.type?"}
    
    FuturesPath["Futures Path"]
    F_Bal["total = assets[app_currency]"]
    F_PNL["Add PNL of all open positions"]
    
    SpotPath["Spot Path"]
    S_Val["total = position.strategy.portfolio_value"]
    
    StoreBal["store.app.daily_balance.append(total)"]
    
    Start --> GetExchange
    GetExchange --> CheckType
    CheckType -->|futures| FuturesPath
    FuturesPath --> F_Bal
    F_Bal --> F_PNL
    F_PNL --> StoreBal
    
    CheckType -->|spot| SpotPath
    SpotPath --> S_Val
    S_Val --> StoreBal
```

- **Futures**: Balance is calculated as the wallet balance plus the unrealized PNL of all open positions [jesse/modes/utils.py:30-35]().
- **Spot**: Balance is retrieved from the strategy's `portfolio_value` [jesse/modes/utils.py:37-41]().

**Sources:** [jesse/modes/utils.py:6-46]()

## Exchange State Management

The `ExchangesState` class manages the lifecycle of exchange instances within the Jesse `Store`.

- `get_exchange(name)`: Retrieves an exchange instance by its name [jesse/store/state_exchanges.py:9-13]().
- `trading_exchange`: A property that returns the primary exchange defined in the first route [jesse/store/state_exchanges.py:15-17]().

**Sources:** [jesse/store/state_exchanges.py:5-18]()

## Exception Handling

The exchange models use specific exceptions to signal validation failures:

- `InsufficientMargin`: Raised by `FuturesExchange` when an order exceeds available margin [jesse/exceptions/__init__.py:82-83]().
- `InsufficientBalance`: Raised by `SpotExchange` when an order exceeds available asset balances [jesse/exceptions/__init__.py:86-87]().

**Sources:** [jesse/exceptions/__init__.py:82-87]()

---

# Page: Exchange Drivers

# Exchange Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/enums/__init__.py](jesse/enums/__init__.py)
- [jesse/indicators/settings.jsonc](jesse/indicators/settings.jsonc)
- [jesse/info.py](jesse/info.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexOmniPerpetual.py](jesse/modes/import_candles_mode/drivers/Apex/ApexOmniPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetual.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Apex/ApexProPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Apex/__init__.py](jesse/modes/import_candles_mode/drivers/Apex/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Apex/apex_pro_utils.py](jesse/modes/import_candles_mode/drivers/Apex/apex_pro_utils.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFutures.py](jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFutures.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFuturesTestnet.py](jesse/modes/import_candles_mode/drivers/Binance/BinancePerpetualFuturesTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceSpot.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceSpot.py)
- [jesse/modes/import_candles_mode/drivers/Binance/BinanceUSSpot.py](jesse/modes/import_candles_mode/drivers/Binance/BinanceUSSpot.py)
- [jesse/modes/import_candles_mode/drivers/Binance/__init__.py](jesse/modes/import_candles_mode/drivers/Binance/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Bitfinex/BitfinexSpot.py](jesse/modes/import_candles_mode/drivers/Bitfinex/BitfinexSpot.py)
- [jesse/modes/import_candles_mode/drivers/Bitfinex/__init__.py](jesse/modes/import_candles_mode/drivers/Bitfinex/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Bitfinex/bitfinex_utils.py](jesse/modes/import_candles_mode/drivers/Bitfinex/bitfinex_utils.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitSpotTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitSpotTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDCPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDCPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetual.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Bybit/BybitUSDTPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Bybit/__init__.py](jesse/modes/import_candles_mode/drivers/Bybit/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Coinbase/CoinbaseSpot.py](jesse/modes/import_candles_mode/drivers/Coinbase/CoinbaseSpot.py)
- [jesse/modes/import_candles_mode/drivers/Coinbase/__init__.py](jesse/modes/import_candles_mode/drivers/Coinbase/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Coinbase/coinbase_utils.py](jesse/modes/import_candles_mode/drivers/Coinbase/coinbase_utils.py)
- [jesse/modes/import_candles_mode/drivers/Gate/GateUSDTMain.py](jesse/modes/import_candles_mode/drivers/Gate/GateUSDTMain.py)
- [jesse/modes/import_candles_mode/drivers/Gate/GateUSDTPerpetual.py](jesse/modes/import_candles_mode/drivers/Gate/GateUSDTPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetual.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualMain.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualMain.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/__init__.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Hyperliquid/hyperliquid_utils.py](jesse/modes/import_candles_mode/drivers/Hyperliquid/hyperliquid_utils.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetual.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py](jesse/modes/import_candles_mode/drivers/Lighter/LighterPerpetualTestnet.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/__init__.py](jesse/modes/import_candles_mode/drivers/Lighter/__init__.py)
- [jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py](jesse/modes/import_candles_mode/drivers/Lighter/lighter_utils.py)
- [jesse/modes/import_candles_mode/drivers/__init__.py](jesse/modes/import_candles_mode/drivers/__init__.py)

</details>



## Purpose and Scope

Exchange Drivers are exchange-specific implementations that interface with external API endpoints to fetch historical candle data during import operations. Each driver translates between Jesse's internal candle format and the unique API response structure of a particular exchange. This page documents the driver architecture, registration system, implementation patterns, and exchange-specific details.

For information about how drivers are used in the import process, see [Importing Historical Data](#5.2). For details about exchange models used during strategy execution, see [Exchange Models and Margin Calculations](#6.2). For the broader context of exchange integration, see [Exchange Integration](#6).

## Driver Architecture

### Base Interface

All exchange drivers inherit from the `CandleExchange` abstract base class, which defines the contract that each driver must implement. This interface ensures consistency across different API implementations.

```mermaid
classDiagram
    class CandleExchange {
        <<interface>>
        +name: str
        +count: int
        +rate_limit_per_second: int
        +backup_exchange_class: CandleExchange
        +get_starting_time(symbol: str) int
        +fetch(symbol: str, start_timestamp: int, timeframe: str) list
        +get_available_symbols() list
        +validate_response(response) void
    }
    
    class BinanceMain {
        +endpoint: str
        +session: Session
        +get_starting_time(symbol: str) int
        +fetch(symbol: str, start_timestamp: int, timeframe: str) list
        +get_available_symbols() list
    }
    
    class BybitMain {
        +endpoint: str
        +category: str
        +get_starting_time(symbol: str) int
        +fetch(symbol: str, start_timestamp: int, timeframe: str) list
    }
    
    class BinanceSpot {
        +__init__()
    }
    
    class BybitUSDTPerpetual {
        +__init__()
    }
    
    CandleExchange <|-- BinanceMain
    CandleExchange <|-- BybitMain
    BinanceMain <|-- BinanceSpot
    BybitMain <|-- BybitUSDTPerpetual
```

**Sources:** [jesse/modes/import_candles_mode/drivers/interface.py:1-40](), [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:11-136](), [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:11-86]()

### Core Driver Properties

Each driver instance is initialized via its constructor with properties that govern its behavior during imports:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `str` | Exchange identifier from `exchanges` enum. |
| `count` | `int` | Number of candles to fetch per API request (e.g., Binance: 1000, Bybit: 200). |
| `rate_limit_per_second` | `int` | Maximum API requests allowed per second to avoid bans. |
| `backup_exchange_class` | `Type` | Fallback driver class when primary exchange has missing data. |

For example, `BybitMain` uses `BinanceSpot` as a backup to fill gaps in historical data [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:13-15]().

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:18-23](), [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:11-15]()

### Required Methods

#### get_starting_time()

Returns the earliest available timestamp (in milliseconds) for a given symbol. This is often implemented by fetching the oldest possible weekly or daily candles to find the listing date.

```python
# Implementation in BinanceMain
def get_starting_time(self, symbol: str) -> int:
    dashless_symbol = jh.dashless_symbol(symbol)
    payload = {'interval': '1w', 'symbol': dashless_symbol, 'limit': 1000}
    response = self._make_request(self.endpoint + self._prefix_address + 'klines', params=payload)
    # ... returns second day timestamp to ensure full 1m coverage
```

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:61-82](), [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:30-45]()

#### fetch()

Fetches a batch of candles starting from a specified timestamp. The driver is responsible for converting the exchange's specific JSON structure into Jesse's standard dictionary format.

```python
# Standard Candle Dictionary Format
{
    'id': str,              # Unique UUID
    'exchange': str,        # e.g., 'Binance Spot'
    'symbol': str,          # e.g., 'BTC-USDT'
    'timeframe': str,       # e.g., '1m'
    'timestamp': int,       # Open time in ms
    'open': float,
    'close': float,
    'high': float,
    'low': float,
    'volume': float
}
```

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:84-116](), [jesse/modes/import_candles_mode/drivers/Bitfinex/BitfinexSpot.py:70-106]()

#### get_available_symbols()

Queries the exchange's `exchangeInfo` or `instruments` endpoint to return a list of all symbols available for trading. Symbols are normalized to Jesse's dashed format (e.g., `BTC-USDT`) using `jh.dashy_symbol()` [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:125]().

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:118-125](), [jesse/modes/import_candles_mode/drivers/Coinbase/CoinbaseSpot.py:73-82]()

## Driver Registry

The driver registry maps exchange enum strings to their respective implementation classes. This allows the system to dynamically load the correct driver based on user configuration.

```mermaid
graph LR
    subgraph "Registry: jesse/modes/import_candles_mode/drivers/__init__.py"
        DRV["drivers = {...}"]
    end
    
    subgraph "Enums: jesse/enums/__init__.py"
        E_BS["BINANCE_SPOT"]
        E_BUSDT["BYBIT_USDT_PERPETUAL"]
        E_CS["COINBASE_SPOT"]
    end
    
    subgraph "Entities: Code Space"
        C_BS["BinanceSpot"]
        C_BUSDT["BybitUSDTPerpetual"]
        C_CS["CoinbaseSpot"]
    end
    
    E_BS --> DRV
    E_BUSDT --> DRV
    E_CS --> DRV
    
    DRV --> C_BS
    DRV --> C_BUSDT
    DRV --> C_CS
```

The registry is defined in `jesse/modes/import_candles_mode/drivers/__init__.py` [jesse/modes/import_candles_mode/drivers/__init__.py:24-47]().

**Sources:** [jesse/modes/import_candles_mode/drivers/__init__.py:1-51](), [jesse/enums/__init__.py:66-96]()

## Implementation Patterns

### Request Management and Retries

Most drivers implement a robust `_make_request` method using `requests.Session` with `urllib3` retry strategies to handle network instability and rate limits.

- **Binance**: Uses a session with a `Retry` strategy for status codes 500, 502, 503, 504 [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:27-34]().
- **Bitfinex**: Implements manual exponential backoff with jitter [jesse/modes/import_candles_mode/drivers/Bitfinex/BitfinexSpot.py:26-37]().
- **Bybit**: Configures a session with `pool_maxsize=100` for high-concurrency performance [jesse/modes/import_candles_mode/drivers/Bybit/BybitMain.py:21-28]().

### Timeframe Translation

Since every exchange uses different strings for intervals (e.g., Jesse uses `1h`, Binance uses `1h`, Bitfinex uses `1h`, but Apex might use `60`), each driver folder contains a utility file (e.g., `binance_utils.py`, `bybit_utils.py`) to perform these translations.

| Exchange | 1 Minute | 1 Day | Utility Function |
|----------|----------|-------|------------------|
| Binance | `'1m'` | `'1d'` | `timeframe_to_interval` |
| Bitfinex | `'1m'` | `'1D'` | `timeframe_to_interval` |
| Apex | `'1'` | `'D'` | `timeframe_to_interval` |
| Lighter | `'1m'` | `'1d'` | `timeframe_to_resolution` |

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:5](), [jesse/modes/import_candles_mode/drivers/Bitfinex/BitfinexSpot.py:9](), [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:7]()

### Geographic Restrictions (HTTP 451)

The `BinanceMain` driver explicitly handles `HTTP 451` errors, which indicate geographic restrictions. It raises a descriptive exception suggesting the use of a VPN [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:45-50]().

**Sources:** [jesse/modes/import_candles_mode/drivers/Binance/BinanceMain.py:44-50]()

## Exchange Metadata (exchange_info)

The `jesse/info.py` file contains the `exchange_info` dictionary, which stores non-driver metadata required for the framework to interact with the exchange.

| Key | Description |
|-----|-------------|
| `fee` | The default trading fee for the exchange [jesse/info.py:43](). |
| `type` | Either `'futures'` or `'spot'` [jesse/info.py:44](). |
| `settlement_currency` | The currency used for PNL (e.g., `'USDT'`, `'USDC'`) [jesse/info.py:45](). |
| `supported_timeframes` | List of timeframes the exchange API natively supports [jesse/info.py:47](). |
| `modes` | Boolean flags for `backtesting` and `live_trading` support [jesse/info.py:49-50](). |

**Sources:** [jesse/info.py:38-150]()

## Available Drivers

Jesse includes drivers for major centralized and decentralized exchanges:

- **Binance**: Spot, US Spot, and Perpetual Futures (including Testnet).
- **Bybit**: Spot, USDT Perpetual, and USDC Perpetual (including Testnets).
- **Apex**: Omni and Pro Perpetual markets [jesse/modes/import_candles_mode/drivers/Apex/ApexProMain.py:9-13]().
- **Hyperliquid**: Perpetual futures with support for `allPerpMetas` to discover symbols [jesse/modes/import_candles_mode/drivers/Hyperliquid/HyperliquidPerpetualMain.py:75-96]().
- **Lighter**: Perpetual futures on Layer 2, restricted to a ~130-day rolling window of history [jesse/modes/import_candles_mode/drivers/Lighter/LighterMain.py:14-21]().
- **Gate.io**: Spot and USDT Perpetual markets.
- **Coinbase**: Spot market (Note: uses manual hardcoded starting times for major assets like BTC/ETH/LTC due to API limitations) [jesse/modes/import_candles_mode/drivers/Coinbase/CoinbaseSpot.py:19-34]().

**Sources:** [jesse/modes/import_candles_mode/drivers/__init__.py:24-47](), [jesse/info.py:14-36]()

---

# Page: Execution Modes

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/monte_carlo_controller.py](jesse/controllers/monte_carlo_controller.py)
- [jesse/controllers/significance_test_controller.py](jesse/controllers/significance_test_controller.py)
- [jesse/mcp/resources/significance_test.md](jesse/mcp/resources/significance_test.md)
- [jesse/models/MonteCarloSession.py](jesse/models/MonteCarloSession.py)
- [jesse/models/SignificanceTestSession.py](jesse/models/SignificanceTestSession.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/modes/monte_carlo_mode/MonteCarloRunner.py](jesse/modes/monte_carlo_mode/MonteCarloRunner.py)
- [jesse/modes/monte_carlo_mode/__init__.py](jesse/modes/monte_carlo_mode/__init__.py)
- [jesse/modes/optimize_mode/Optimize.py](jesse/modes/optimize_mode/Optimize.py)
- [jesse/modes/optimize_mode/__init__.py](jesse/modes/optimize_mode/__init__.py)
- [jesse/modes/optimize_mode/fitness.py](jesse/modes/optimize_mode/fitness.py)
- [jesse/modes/significance_test_mode/SignificanceTestRunner.py](jesse/modes/significance_test_mode/SignificanceTestRunner.py)
- [jesse/modes/significance_test_mode/__init__.py](jesse/modes/significance_test_mode/__init__.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/research/monte_carlo/common.py](jesse/research/monte_carlo/common.py)
- [jesse/research/optimize/__init__.py](jesse/research/optimize/__init__.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



## Purpose and Scope

Execution modes are the primary operational contexts in which Jesse runs trading strategies. Each mode serves a distinct purpose in the trading workflow: backtesting validates strategies against historical data, optimization searches for optimal hyperparameters, Monte Carlo analysis assesses strategy robustness, live trading executes strategies in real-time, and import mode fetches historical market data.

This document covers the architecture, data flow, and implementation details of each execution mode. For information about strategy development within these modes, see [Strategy Development](#4). For data management specifics, see [Data Management](#5). For metrics and analysis output, see [Metrics and Analysis](#8).

## Execution Mode Architecture

Jesse implements five distinct execution modes, each with dedicated entry points and processing pipelines. The modes share common infrastructure (store, router, config) but differ in their simulation logic, parallelization strategy, and output generation.

### Mode Overview

| Mode | Primary Purpose | Parallelization | Output Type |
|------|----------------|-----------------|-------------|
| Backtest | Historical strategy validation | Single process | Metrics, equity curve, trades |
| Optimization | Hyperparameter search | Ray distributed (multi-core) | Best trials, objective curve |
| Monte Carlo | Robustness validation | Ray distributed (multi-core) | Confidence intervals, scenarios |
| Live Trading | Real-time execution | Single process | Live positions, orders |
| Import Candles | Historical data acquisition | Single process | Database persistence |

### Mode Entry Points and Controllers

```mermaid
graph TB
    subgraph "API Layer"
        BacktestAPI["POST /backtest<br/>backtest_controller.py"]
        OptimizeAPI["POST /optimization<br/>optimization_controller.py"]
        MonteCarloAPI["POST /monte-carlo<br/>monte_carlo_controller.py"]
        LiveAPI["POST /live<br/>live_controller.py"]
        ImportAPI["POST /import-candles<br/>candles_controller.py"]
    end
    
    subgraph "Mode Entry Functions"
        BacktestRun["backtest_mode.run()<br/>modes/backtest_mode.py:32-49"]
        OptimizeRun["optimize_mode.run()<br/>modes/optimize_mode/__init__.py:14-28"]
        MonteCarloRun["monte_carlo_mode.run()<br/>modes/monte_carlo_mode/__init__.py"]
        LiveRun["live_mode.run()<br/>jesse_live plugin"]
        ImportRun["import_candles_mode.run()<br/>modes/import_candles_mode.py"]
    end
    
    subgraph "Core Execution"
        Simulator["simulator()<br/>backtest_mode.py:458-462"]
        Optimizer["Optimizer.run()<br/>Optimize.py:501-657"]
        MCRunner["MonteCarloRunner.run()<br/>MonteCarloRunner.py:106-158"]
        LiveExchange["Live Exchange Driver<br/>jesse_live"]
    end
    
    subgraph "Process Manager"
        ProcessMgr["process_manager.add_task()<br/>multiprocessing.py"]
    end
    
    BacktestAPI --> ProcessMgr
    OptimizeAPI --> ProcessMgr
    MonteCarloAPI --> ProcessMgr
    LiveAPI --> ProcessMgr
    ImportAPI --> ProcessMgr
    
    ProcessMgr --> BacktestRun
    ProcessMgr --> OptimizeRun
    ProcessMgr --> MonteCarloRun
    ProcessMgr --> LiveRun
    ProcessMgr --> ImportRun
    
    BacktestRun --> Simulator
    OptimizeRun --> Optimizer
    MonteCarloRun --> MCRunner
    LiveRun --> LiveExchange
```

**Sources:** [jesse/modes/backtest_mode.py:32-49](), [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/controllers/monte_carlo_controller.py:77-94](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:106-158]()

## Backtest Mode

Backtest mode simulates strategy execution against historical data, providing metrics and visualizations to evaluate strategy performance. It operates in two sub-modes: **step mode** (minute-by-minute simulation) and **fast mode** (batch processing).

### Backtest Execution Flow

```mermaid
graph TB
    Start["run()<br/>backtest_mode.py:32"]
    
    Config["set_config(user_config)<br/>backtest_mode.py:102"]
    Router["router.initiate(routes, data_routes)<br/>backtest_mode.py:110"]
    StoreInit["store.candles.init_storage(5000)<br/>backtest_mode.py:118"]
    
    LoadCandles["load_candles()<br/>backtest_mode.py:137"]
    Warmup["_handle_warmup_candles()<br/>backtest_mode.py:141"]
    
    ModeCheck{"fast_mode?"}
    
    StepSim["_step_simulator()<br/>backtest_mode.py:465"]
    SkipSim["_skip_simulator()<br/>backtest_mode.py:874"]
    
    LoopStart["for i in range(length)"]
    ExecStrategy["r.strategy._execute()<br/>backtest_mode.py:547"]
    ExecOrders["_execute_market_orders()<br/>backtest_mode.py:558"]
    
    GenerateOutputs["_generate_outputs()<br/>backtest_mode.py:844"]
    
    Start --> Config
    Config --> Router
    Router --> StoreInit
    StoreInit --> LoadCandles
    LoadCandles --> Warmup
    Warmup --> ModeCheck
    
    ModeCheck -->|"fast_mode=False"| StepSim
    ModeCheck -->|"fast_mode=True"| SkipSim
    
    StepSim --> LoopStart
    LoopStart --> ExecStrategy
    ExecStrategy --> ExecOrders
    ExecOrders --> GenerateOutputs
```

**Sources:** [jesse/modes/backtest_mode.py:32-170](), [jesse/modes/backtest_mode.py:458-462]()

### Isolated Backtest Function

For research and optimization, Jesse provides `research.backtest()`, an isolated pure function that can be used in multiprocessing environments. It resets store and config state after execution, enabling multiple sequential backtests without interference.

**Sources:** [jesse/research/backtest.py:15-84](), [jesse/research/backtest.py:87-172]()

## Optimization Mode

Optimization mode searches for optimal strategy hyperparameters using distributed parallel backtesting with Ray and Optuna. It divides data into training and testing periods to prevent overfitting.

### Optimization Architecture

```mermaid
graph TB
    subgraph "Initialization"
        OptimizeRun["optimize_mode.run()<br/>__init__.py:14"]
        LoadCandles["_get_training_and_testing_candles()<br/>__init__.py:149"]
        CreateOptimizer["Optimizer()<br/>Optimize.py:86"]
    end
    
    subgraph "Ray Distributed Execution"
        RayInit["ray.init(num_cpus)<br/>Optimize.py:154"]
        RayEval["@ray.remote<br/>ray_evaluate_trial()<br/>Optimize.py:23"]
    end
    
    subgraph "Trial Evaluation"
        Fitness["get_fitness()<br/>fitness.py:23"]
        TrainingBT["isolated_backtest()<br/>training_candles"]
        TestingBT["isolated_backtest()<br/>testing_candles"]
    end
    
    OptimizeRun --> LoadCandles
    LoadCandles --> CreateOptimizer
    CreateOptimizer --> RayInit
    RayInit --> RayEval
    RayEval --> Fitness
    Fitness --> TrainingBT
    TrainingBT --> TestingBT
```

**Sources:** [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/modes/optimize_mode/Optimize.py:86-178](), [jesse/modes/optimize_mode/fitness.py:23-110]()

### Fitness Scoring

The fitness score is calculated based on a configurable objective function (default: Sharpe ratio). Normalization ranges are defined in `fitness.py` to provide a consistent score between 0 and 1.

| Objective | File Reference |
|-----------|----------------|
| Sharpe | [jesse/modes/optimize_mode/fitness.py:52]() |
| Calmar | [jesse/modes/optimize_mode/fitness.py:55]() |
| Sortino | [jesse/modes/optimize_mode/fitness.py:58]() |

**Sources:** [jesse/modes/optimize_mode/fitness.py:46-77]()

## Monte Carlo Mode

Monte Carlo mode validates strategy robustness by running simulations. It supports **trade-order shuffling** (shuffling PNLs of original trades) and **candle resampling** (running backtests on synthetic data).

### Monte Carlo Architecture

```mermaid
graph TB
    subgraph "Mode Entry"
        MCRun["monte_carlo_mode.run()<br/>controllers/monte_carlo_controller.py:78"]
        CreateRunner["MonteCarloRunner()<br/>MonteCarloRunner.py:33"]
    end
    
    subgraph "Simulations"
        MCTrades["monte_carlo_trades()<br/>monte_carlo_trades.py"]
        MCCandles["monte_carlo_candles()<br/>monte_carlo_candles.py"]
    end
    
    MCRun --> CreateRunner
    CreateRunner --> MCTrades
    CreateRunner --> MCCandles
```

**Sources:** [jesse/controllers/monte_carlo_controller.py:78-94](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:115-124]()

## Significance Testing

Significance testing evaluates if a strategy's performance is statistically significant compared to random chance. It generates synthetic "random" trade sets and compares their performance to the observed strategy performance.

### Significance Test Runner

```mermaid
graph TB
    Runner["SignificanceTestRunner<br/>SignificanceTestRunner.py:18"]
    RuleTest["rule_significance_test()<br/>SignificanceTestRunner.py:149"]
    PlotTest["plot_significance_test()<br/>SignificanceTestRunner.py:170"]
    
    Runner --> RuleTest
    RuleTest --> PlotTest
```

**Sources:** [jesse/modes/significance_test_mode/SignificanceTestRunner.py:18-58](), [jesse/modes/significance_test_mode/SignificanceTestRunner.py:101-193]()

## Process Management

All execution modes are managed as background tasks. The `ProcessManager` handles lifecycle events, while a `Timeloop` job inside each mode checks for termination requests from the user.

```python
# Periodic termination check in backtest_mode.py:54-57
@status_checker.job(interval=timedelta(seconds=1))
def handle_time():
    if is_process_active(client_id) is False:
        raise exceptions.Termination
```

**Sources:** [jesse/modes/backtest_mode.py:54-57](), [jesse/modes/optimize_mode/Optimize.py:168-175](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:92-100]()

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/backtest_controller.py](jesse/controllers/backtest_controller.py)
- [jesse/controllers/optimization_controller.py](jesse/controllers/optimization_controller.py)
- [jesse/models/BacktestSession.py](jesse/models/BacktestSession.py)
- [jesse/models/LiveSession.py](jesse/models/LiveSession.py)
- [jesse/models/OptimizationSession.py](jesse/models/OptimizationSession.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/repositories/live_session_repository.py](jesse/repositories/live_session_repository.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/transformers.py](jesse/services/transformers.py)
- [tests/test_chart_data_serialization.py](tests/test_chart_data_serialization.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



Backtesting in Jesse simulates trading strategies against historical market data. The system executes strategies minute-by-minute through historical candles, processing orders, updating positions, and calculating performance metrics.

## Overview

The backtesting system is implemented in the `backtest_mode` module and integrates with the router, store, strategy execution, and metrics services. It supports both interactive (UI-based) and programmatic (research-based) execution modes.

**Entry Points:**
- `backtest_mode.run()` - Main entry point from API/CLI [jesse/modes/backtest_mode.py:32-71]()
- `research.backtest()` - Isolated backtest function for research/optimization [jesse/research/backtest.py:15-33]()

**System Architecture**

```mermaid
graph TB
    API["/backtest API<br/>backtest_controller.py"] --> run["backtest_mode.run()"]
    Research["research.backtest()"] --> isolated["_isolated_backtest()"]
    
    run --> execute["_execute_backtest()"]
    isolated --> simulator
    execute --> simulator["simulator()<br/>fast_mode flag"]
    
    simulator --> step["_step_simulator()<br/>minute-by-minute"]
    simulator --> skip["_skip_simulator()<br/>batch processing"]
    
    step --> loop["Simulation Loop"]
    skip --> loop
    
    loop --> candles["store.candles<br/>add_candle()"]
    loop --> strategy["strategy._execute()"]
    loop --> orders["_execute_market_orders()"]
    loop --> positions["Position updates"]
    
    loop --> output["_generate_outputs()"]
    output --> metrics["report.portfolio_metrics()"]
    output --> trades["report.trades()"]
    output --> equity["charts.equity_curve()"]
    output --> exports["store_logs()<br/>JSON/CSV/TV"]
```

Sources: [jesse/modes/backtest_mode.py:32-71](), [jesse/research/backtest.py:5-73](), [jesse/controllers/backtest_controller.py]()

## Execution Flow

**Backtest Initialization Sequence**

```mermaid
sequenceDiagram
    participant API as "API/CLI"
    participant run as "backtest_mode.run()"
    participant exec as "_execute_backtest()"
    participant router as "router.initiate()"
    participant load as "load_candles()"
    participant warmup as "_handle_warmup_candles()"
    participant sim as "simulator()"
    
    API->>run: start_date, finish_date, routes
    run->>exec: config, routes, dates
    exec->>router: routes, data_routes
    exec->>load: start_date, finish_date
    load-->>exec: warmup_candles, trading_candles
    exec->>warmup: inject to store
    warmup->>sim: candles, fast_mode
    sim-->>exec: result dict
    exec->>exec: _generate_outputs()
    exec-->>API: metrics, trades, equity_curve
```

The `run()` function [jesse/modes/backtest_mode.py:32-71]() serves as the entry point, setting up configuration and calling `_execute_backtest()` [jesse/modes/backtest_mode.py:75-200](). The execution function handles:

1. Route initialization via `router.initiate()` [jesse/modes/backtest_mode.py:110]()
2. Candle loading via `load_candles()` [jesse/modes/backtest_mode.py:136-141]()
3. Warmup candle injection via `_handle_warmup_candles()` [jesse/modes/backtest_mode.py:141]()
4. Simulation via `simulator()` [jesse/modes/backtest_mode.py:161-170]()
5. Result generation via `_generate_outputs()` [jesse/modes/backtest_mode.py:844-872]()

Sources: [jesse/modes/backtest_mode.py:32-200]()

## Candle Loading and Warmup

**Candle Loading Process**

The `load_candles()` function [jesse/modes/backtest_mode.py:378-421]() retrieves historical data from the database:

```python
warmup_candles, trading_candles = load_candles(
    jh.date_to_timestamp(start_date),
    jh.date_to_timestamp(finish_date)
)
```

**Process:**
1. Calculates warmup period based on `env.data.warmup_candles_num` (default 210) and max timeframe [jesse/modes/backtest_mode.py:380-381]()
2. Fetches candles via `get_candles()` from database with caching enabled [jesse/modes/backtest_mode.py:383-387]()
3. Validates that candles cover the requested date range [jesse/modes/backtest_mode.py:399-406]()
4. Returns separate warmup and trading candle dictionaries [jesse/modes/backtest_mode.py:419-420]()

**Warmup Candles**

Warmup candles initialize technical indicators before trading begins. The `_handle_warmup_candles()` function [jesse/modes/backtest_mode.py:424-456]() injects warmup candles into the store via `inject_warmup_candles_to_store()` [jesse/modes/backtest_mode.py:444-448]().

**Missing Candle Handling**

If required candles are missing, the system:
1. Publishes a `missing_candles` message to WebSocket [jesse/modes/backtest_mode.py:359-367]()
2. Raises `exceptions.CandlesNotFound` with details [jesse/modes/backtest_mode.py:142]()
3. Frontend displays option to import missing data [jesse/modes/backtest_mode.py:142-145]()

**Candle Validation:**
- First trading candle must cover `start_date` [jesse/modes/backtest_mode.py:401-402]()
- Last trading candle must cover `finish_date` [jesse/modes/backtest_mode.py:405-406]()
- Warmup candles must exist for the warmup period [jesse/modes/backtest_mode.py:436-441]()

Sources: [jesse/modes/backtest_mode.py:136-145](), [jesse/modes/backtest_mode.py:359-367](), [jesse/modes/backtest_mode.py:378-456]()

## Simulator Loop

The `simulator()` function [jesse/modes/backtest_mode.py:458-462]() dispatches to either `_step_simulator()` or `_skip_simulator()` based on the `fast_mode` flag.

### Step Simulator (Standard Mode)

The `_step_simulator()` function [jesse/modes/backtest_mode.py:465-593]() processes candles minute-by-minute for accurate simulation:

**Initialization:**
```python
length = _simulation_minutes_length(candles)  # Total 1m candles
_prepare_times_before_simulation(candles)      # Set store.app.time
_prepare_routes(hyperparameters, ...)          # Initialize strategies
```

**Main Loop [jesse/modes/backtest_mode.py:498-563]():**

```mermaid
graph TD
    start["Loop: i = 0 to length"] --> time["Update store.app.time<br/>= candles[i][0] + 60_000"]
    
    time --> add["For each exchange-symbol:"]
    add --> candle["store.candles.add_candle()<br/>with_execution=False"]
    candle --> sim["_simulate_price_change_effect()<br/>split candles, execute orders"]
    
    sim --> gen["Generate larger timeframes<br/>if (i+1) % count == 0"]
    gen --> exec["Execute strategies<br/>r.strategy._execute()"]
    exec --> update["store.orders.update_active_orders()"]
    update --> market["_execute_market_orders()"]
    
    market --> daily["if i % 1440 == 0:<br/>save_daily_portfolio_balance()"]
    daily --> progress["Update progressbar<br/>sync_publish('progressbar')"]
    progress --> next["i++"]
    next --> start
    
    market --> term["After loop:<br/>strategy._terminate()"]
```

**Key Operations:**

1.  **Time Update:** Sets `store.app.time` to candle timestamp + 60s [jesse/modes/backtest_mode.py:500]()
2.  **Candle Addition:** Adds 1m candle to store without immediate execution [jesse/modes/backtest_mode.py:512-513]()
3.  **Price Simulation:** `_simulate_price_change_effect()` splits candles at order prices [jesse/modes/backtest_mode.py:519]()
4.  **Timeframe Generation:** Uses `generate_candle_from_one_minutes()` for larger timeframes [jesse/modes/backtest_mode.py:531-537]()
5.  **Strategy Execution:** Calls `strategy._execute()` at appropriate intervals [jesse/modes/backtest_mode.py:543-553]()
6.  **Order Updates:** Updates active orders and executes market orders [jesse/modes/backtest_mode.py:555-558]()

**Price Simulation Details:**

The `_simulate_price_change_effect()` function [jesse/modes/backtest_mode.py:754-808]() provides realistic order execution:

```mermaid
graph TD
    start["_simulate_price_change_effect()"] --> get["Get executing orders<br/>_get_executing_orders()"]
    get --> sort["Sort by execution priority<br/>_sort_execution_orders()"]
    
    sort --> loop["While orders exist:"]
    loop --> check["candle_includes_price(candle, order.price)"]
    
    check -->|Yes| split["split_candle()<br/>at order price"]
    split --> partial["Store partial candle<br/>_update_all_routes_a_partial_candle()"]
    partial --> execute["order.execute()"]
    execute --> refresh["Get new executing orders"]
    refresh --> loop
    
    check -->|No| store["store.candles.add_candle()<br/>real_candle"]
    store --> liq["_check_for_liquidations()"]
```

This approach ensures orders execute at precise prices rather than candle close prices.

Sources: [jesse/modes/backtest_mode.py:465-593](), [jesse/modes/backtest_mode.py:754-808]()

### Skip Simulator (Fast Mode)

The `_skip_simulator()` function [jesse/modes/backtest_mode.py:874-1062]() optimizes performance by processing multiple candles per iteration:

**Key Differences:**
1.  Calculates `candles_step = _calculate_minimum_candle_step()` based on smallest timeframe [jesse/modes/backtest_mode.py:902]()
2.  Loops with `range(0, length, candles_step)` instead of `range(length)` [jesse/modes/backtest_mode.py:905]()
3.  Calls `_simulate_new_candles()` to process batch of candles [jesse/modes/backtest_mode.py:908]()
4.  Uses `_execute_routes()` to execute strategies in batch [jesse/modes/backtest_mode.py:913]()

Fast mode trades accuracy for speed, making it suitable for optimization where relative performance matters more than absolute precision.

Sources: [jesse/modes/backtest_mode.py:874-1062]()

## Strategy Preparation

The `_prepare_routes()` function [jesse/modes/backtest_mode.py:615-685]() initializes strategy instances for simulation:

**Process:**
1.  **Load Strategy Class:** Retrieves class via `jh.get_strategy_class(r.strategy_name)` [jesse/modes/backtest_mode.py:626]()
2.  **Instantiate:** Creates strategy object `r.strategy = StrategyClass()` [jesse/modes/backtest_mode.py:632]()
3.  **Set Attributes:** Assigns name, exchange, symbol, timeframe [jesse/modes/backtest_mode.py:641-644]()
4.  **Process DNA:** Converts DNA string to hyperparameters via `jh.dna_to_hp()` [jesse/modes/backtest_mode.py:649-651]()
5.  **Inject Hyperparameters:** Sets `r.strategy.hp` if provided [jesse/modes/backtest_mode.py:654-655]()
6.  **Initialize Objects:** Calls `r.strategy._init_objects()` [jesse/modes/backtest_mode.py:659]()
7.  **Link Position:** Associates strategy with position via `selectors.get_position()` [jesse/modes/backtest_mode.py:671]()

**Candles Pipeline:**

If `with_candles_pipeline=True` (default), the function creates pipeline objects for Monte Carlo simulations:
-   Uses `r.strategy.candles_pipeline()` by default [jesse/modes/backtest_mode.py:667]()
-   Or uses provided `candles_pipeline_class` with kwargs [jesse/modes/backtest_mode.py:664]()

Sources: [jesse/modes/backtest_mode.py:615-685]()

## Order Execution and Liquidation

**Order Execution Logic:**

The `_simulate_price_change_effect()` function [jesse/modes/backtest_mode.py:754-808]() handles realistic order execution:

1.  **Get Executing Orders:** Calls `_get_executing_orders()` to find orders ready for execution [jesse/modes/backtest_mode.py:758]()
2.  **Sort Orders:** If multiple orders, sorts by priority using `_sort_execution_orders()` [jesse/modes/backtest_mode.py:761]()
3.  **Check Price Inclusion:** Uses `candle_includes_price(candle, order.price)` [jesse/modes/backtest_mode.py:774]()
4.  **Split Candle:** Calls `split_candle()` to divide candle at order price [jesse/modes/backtest_mode.py:775]()
5.  **Update Position:** Sets `position.current_price` to execution price [jesse/modes/backtest_mode.py:779]()
6.  **Execute Order:** Calls `order.execute()` [jesse/modes/backtest_mode.py:783]()

**Liquidation Checking:**

The `_check_for_liquidations()` function [jesse/modes/backtest_mode.py:810-842]() monitors for liquidation events:

```python
if candle_includes_price(candle, p.liquidation_price):
    # Create liquidation order at bankruptcy_price
    order = Order({
        'type': order_types.MARKET,
        'reduce_only': True,
        'qty': jh.prepare_qty(p.qty, closing_side),
        'price': p.bankruptcy_price
    })
    store.orders.add_order(order)
    store.app.total_liquidations += 1
    order.execute()
```

Liquidations occur when price reaches `position.liquidation_price` and execute at `position.bankruptcy_price`.

Sources: [jesse/modes/backtest_mode.py:754-842]()

## Result Generation

The `_generate_outputs()` function [jesse/modes/backtest_mode.py:844-872]() compiles backtest results:

**Generated Outputs:**

| Output | Function | Description |
|--------|----------|-------------|
| `hyperparameters` | `stats.hyperparameters()` | Strategy HP values used |
| `metrics` | `report.portfolio_metrics()` | Performance statistics |
| `trades` | `report.trades()` | List of executed trades |
| `equity_curve` | `charts.equity_curve()` | Portfolio value over time |
| `json` | `store_logs()` | Trade data in JSON format |
| `tradingview` | `store_logs()` | Pine Script for TradingView |
| `csv` | `store_logs()` | Trade data in CSV format |
| `logs` | Session log file | Debug logs if enabled |

**Frontend Data Preparation:**

For UI sessions, additional data is formatted [jesse/modes/backtest_mode.py:217-258]():

-   `_get_formatted_candles_for_frontend()` - Candle data for charts [jesse/modes/backtest_mode.py:265-290]()
-   `_get_formatted_orders_for_frontend()` - Order execution markers [jesse/modes/backtest_mode.py:293-302]()
-   `_get_add_line_to_candle_chart()` - Strategy-added chart lines [jesse/modes/backtest_mode.py:305-314]()
-   `_get_add_extra_line_chart()` - Additional indicator charts [jesse/modes/backtest_mode.py:317-326]()

The `clean_infinite_values()` and `clean_nan_values()` helper functions [jesse/helpers.py]() are applied to chart data to ensure JSON compliance, converting `NaN`, `Infinity`, and `-Infinity` values to `None` before serialization [tests/test_chart_data_serialization.py:50-58]().

**Database Storage:**

Results are stored in `BacktestSession` table via `update_backtest_session_results()` [jesse/modes/backtest_mode.py:248-258]() including:
-   Performance metrics [jesse/models/BacktestSession.py:33]()
-   Equity curve data [jesse/models/BacktestSession.py:34]()
-   Trade list [jesse/models/BacktestSession.py:35]()
-   Chart data (if requested) [jesse/models/BacktestSession.py:37]()
-   Strategy source code [jesse/models/BacktestSession.py:43]()
-   Execution duration [jesse/models/BacktestSession.py:51]()

Sources: [jesse/modes/backtest_mode.py:217-258](), [jesse/modes/backtest_mode.py:265-350](), [jesse/modes/backtest_mode.py:844-872](), [jesse/models/BacktestSession.py:33-51](), [tests/test_chart_data_serialization.py:50-58]()

## Integration Points

**API Controller:**

The `backtest_controller.py` handles HTTP requests:
-   `POST /backtest` - Starts new backtest via `process_manager.add_task()` [jesse/controllers/backtest_controller.py:29-56]()
-   Returns `session_id` for tracking progress [jesse/controllers/backtest_controller.py:58-61]()
-   WebSocket publishes real-time updates via `sync_publish()` [jesse/modes/backtest_mode.py:147-156]()

Sources: [jesse/controllers/backtest_controller.py](), [jesse/modes/backtest_mode.py:147-156]()

**Research Module:**

The `research.backtest()` function [jesse/research/backtest.py:15-33]() provides isolated execution:

```python
result = research.backtest(
    config={
        'starting_balance': 10_000,
        'fee': 0.001,
        'type': 'futures',
        'futures_leverage': 3,
        'futures_leverage_mode': 'cross',
        'exchange': 'Binance',
        'warm_up_candles': 210
    },
    routes=[{'exchange': '...', 'strategy': 'MyStrategy', ...}],
    data_routes=[],
    candles={'Binance-BTC-USDT': {...}},
    fast_mode=False
)
```

**Key Features:**
-   Pure function with no side effects [jesse/research/backtest.py:34-38]()
-   Resets `store` and `config` after execution [jesse/research/backtest.py:114-115]()
-   Accepts strategy as string or class object [tests/test_isolated_backtest.py:8-129]()
-   Used by optimization mode for parallel backtesting

Sources: [jesse/research/backtest.py:5-228](), [tests/test_isolated_backtest.py:8-129]()

**Optimization Integration:**

The `optimize_mode` uses backtest via `fitness.py`:

```python
training_metrics = isolated_backtest(
    inputs,
    routes,
    data_routes,
    candles=training_candles,
    warmup_candles=training_warmup_candles,
    hyperparameters=hp,
    fast_mode=fast_mode
)['metrics']
```

The `ray_evaluate_trial()` function [jesse/modes/optimize_mode/Optimize.py:23-76]() runs backtests in parallel across CPU cores, calculating fitness scores from backtest metrics.

Sources: [jesse/modes/optimize_mode/fitness.py:23-126](), [jesse/modes/optimize_mode/Optimize.py:23-76]()

## Integration with Research and Optimization

The backtesting system is designed to work seamlessly with other Jesse components:

### Research Module

The `research.backtest()` function [jesse/research/backtest.py:15-33]() provides an isolated backtesting environment perfect for:

1.  Research purposes
2.  Strategy development
3.  Parameter testing
4.  Integration with external tools

This function is a pure function with no side effects, making it ideal for parallel processing.

```python
result = research.backtest(
    config,           # Configuration dictionary
    routes,           # Strategy routes
    data_routes,      # Additional data routes
    candles,          # Historical candle data
    warmup_candles,   # Optional warmup candles
    # Additional optional parameters
)
```

Sources: [jesse/research/backtest.py:5-69]()

### Optimization System

The backtesting system integrates with the optimization system to:

1.  Evaluate strategy performance with different parameters
2.  Calculate fitness scores for the genetic algorithm
3.  Split data into training and testing sets for validation
4.  Enable parallel backtesting across multiple CPU cores

```mermaid
graph TD
    A["Optimization System"] --> B["Generate Parameters"]
    B --> C["Run Backtest"]
    C --> D["Calculate Fitness"]
    D --> E["Select Best Parameters"]
    E --> B
    
    subgraph "Backtest System"
        C
        F["Training Data"]
        G["Testing Data"]
        H["Performance Metrics"]
    end
    
    F --> C
    C --> H
    H --> D
    E --> G
    G --> I["Validate Results"]
```

Sources: [jesse/modes/optimize_mode/__init__.py:15-102](), [jesse/modes/optimize_mode/fitness.py:27-137]()

## Fast Mode for Performance

For scenarios requiring faster execution (such as optimization), the backtest system offers a "fast mode":

1.  Uses `_skip_simulator()` [jesse/modes/backtest_mode.py:874-1062]() instead of `_step_simulator()` [jesse/modes/backtest_mode.py:465-593]()
2.  Processes multiple candles at once rather than step-by-step [jesse/modes/backtest_mode.py:905-908]()
3.  Applies the same logic but with optimized execution flow
4.  Maintains accuracy while significantly reducing execution time

This mode is particularly useful when running thousands of backtests during optimization.

Sources: [jesse/modes/backtest_mode.py:169](), [jesse/modes/backtest_mode.py:465-593](), [jesse/modes/backtest_mode.py:874-1062]()

## Error Handling and Validation

The backtesting system includes robust error handling:

1.  **Route Validation**: Ensures routes are properly configured via `validate_routes(router)` [jesse/modes/backtest_mode.py:114]()
2.  **Missing Data Detection**: Identifies and reports missing candle data, raising `exceptions.CandlesNotFound` or `exceptions.CandleNotFoundInDatabase` [jesse/modes/backtest_mode.py:142-145]()
3.  **Strategy Validation**: Verifies strategies implement required methods (implicitly handled during strategy execution)
4.  **Exception Handling**: Gracefully handles errors during simulation, including `exceptions.RouteNotFound` which can trigger a retry with added data routes [jesse/modes/backtest_mode.py:171-197]()

When an error occurs, the system provides informative error messages to help debug the issue.

Sources: [jesse/modes/backtest_mode.py:114](), [jesse/modes/backtest_mode.py:142-145](), [jesse/modes/backtest_mode.py:171-197]()

## Performance Considerations

To maximize backtest speed and accuracy, the system employs several techniques:

1.  **Candle Storage**: Efficient storage of candle data using `store.candles.init_storage()` [jesse/modes/backtest_mode.py:116]()
2.  **Progress Tracking**: Real-time progress updates with time estimates via `Progressbar` and `sync_publish('progressbar')` [jesse/modes/backtest_mode.py:560-561]()
3.  **Optimized Execution**: Efficient order execution simulation through `_simulate_price_change_effect()` [jesse/modes/backtest_mode.py:754-808]()
4.  **Memory Management**: Careful memory usage during long simulations (e.g., `store.reset()` [jesse/modes/backtest_mode.py:111]())
5.  **Fast Mode**: Option to use faster simulation method for optimization via `_skip_simulator()` [jesse/modes/backtest_mode.py:874-1062]()

For large backtests or optimization runs, the system is designed to balance accuracy with performance.

Sources: [jesse/modes/backtest_mode.py:111](), [jesse/modes/backtest_mode.py:116](), [jesse/modes/backtest_mode.py:560-561](), [jesse/modes/backtest_mode.py:754-808](), [jesse/modes/backtest_mode.py:874-1062]()

## Conclusion

The backtesting system is a core component of Jesse, providing a robust environment for testing and validating trading strategies. Its accurate price simulation, flexible configuration, and detailed reporting make it a powerful tool for strategy development and optimization.

The system is designed to work seamlessly with other Jesse components, particularly the optimization system, enabling advanced strategy development workflows.

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/backtest_controller.py](jesse/controllers/backtest_controller.py)
- [jesse/controllers/optimization_controller.py](jesse/controllers/optimization_controller.py)
- [jesse/models/BacktestSession.py](jesse/models/BacktestSession.py)
- [jesse/models/LiveSession.py](jesse/models/LiveSession.py)
- [jesse/models/OptimizationSession.py](jesse/models/OptimizationSession.py)
- [jesse/modes/optimize_mode/Optimize.py](jesse/modes/optimize_mode/Optimize.py)
- [jesse/modes/optimize_mode/__init__.py](jesse/modes/optimize_mode/__init__.py)
- [jesse/modes/optimize_mode/fitness.py](jesse/modes/optimize_mode/fitness.py)
- [jesse/repositories/live_session_repository.py](jesse/repositories/live_session_repository.py)
- [jesse/research/__init__.py](jesse/research/__init__.py)
- [jesse/research/ml.py](jesse/research/ml.py)
- [jesse/research/monte_carlo/monte_carlo_candles.py](jesse/research/monte_carlo/monte_carlo_candles.py)
- [jesse/research/monte_carlo/monte_carlo_trades.py](jesse/research/monte_carlo/monte_carlo_trades.py)
- [jesse/research/rule_significance_testing/__init__.py](jesse/research/rule_significance_testing/__init__.py)
- [jesse/research/rule_significance_testing/bootstrap.py](jesse/research/rule_significance_testing/bootstrap.py)
- [jesse/research/rule_significance_testing/common.py](jesse/research/rule_significance_testing/common.py)
- [jesse/research/rule_significance_testing/plots.py](jesse/research/rule_significance_testing/plots.py)
- [jesse/research/rule_significance_testing/rule_significance.py](jesse/research/rule_significance_testing/rule_significance.py)
- [jesse/research/rule_significance_testing/simulator.py](jesse/research/rule_significance_testing/simulator.py)
- [jesse/services/transformers.py](jesse/services/transformers.py)
- [tests/test_chart_data_serialization.py](tests/test_chart_data_serialization.py)

</details>



## Purpose and Scope

The Optimization System is Jesse's hyperparameter tuning engine that uses genetic algorithms via Optuna and distributed computing via Ray to search for optimal strategy parameters. It evaluates strategy configurations across training and testing periods, calculates fitness scores based on performance metrics, and persists session state for resumption.

For information about backtesting individual strategy configurations, see [Backtesting](#7.1). For performance metrics calculation, see [Performance Metrics](#8.1).

---

## System Architecture Overview

The optimization system operates as a long-running background process managed by the `ProcessManager`. It uses Ray for parallel trial evaluation, Optuna for hyperparameter search space management, and Redis pub/sub for real-time progress updates to the web dashboard.

### High-Level Component Interaction

```mermaid
graph TB
    API["optimization_controller.py<br/>/optimization endpoint"]
    PM["ProcessManager<br/>Multiprocess Worker"]
    OptMode["optimize_mode/__init__.py<br/>run()"]
    Optimizer["Optimize.py<br/>Optimizer class"]
    Ray["Ray Cluster<br/>Distributed Workers"]
    Fitness["fitness.py<br/>get_fitness()"]
    IsolatedBT["research/backtest.py<br/>_isolated_backtest()"]
    Optuna["Optuna Study<br/>SQLite Storage"]
    SessionDB["OptimizationSession<br/>PostgreSQL"]
    Redis["Redis Pub/Sub<br/>Progress Updates"]
    
    API --> PM
    PM --> OptMode
    OptMode --> Optimizer
    Optimizer --> Ray
    Ray --> Fitness
    Fitness --> IsolatedBT
    Optimizer --> Optuna
    Optimizer --> SessionDB
    Optimizer --> Redis
    Optuna -. "Load Previous Trials" .-> Optimizer
    SessionDB -. "Resume Session" .-> Optimizer
```

**Sources:** [jesse/controllers/optimization_controller.py:20-68](), [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/modes/optimize_mode/Optimize.py:86-178]()

---

## Optimization Workflow

The workflow begins with an HTTP POST request that spawns a subprocess. The subprocess initializes Ray, loads historical candles for both training and testing periods, and then iterates through trial evaluations.

### Execution Sequence

```mermaid
sequenceDiagram
    participant Client as "Web Dashboard"
    participant API as "optimization_controller"
    participant PM as "ProcessManager"
    participant OptMode as "optimize_mode.run()"
    participant Opt as "Optimizer"
    participant Ray as "Ray Workers"
    participant DB as "OptimizationSession"
    participant Redis as "Redis"
    
    Client->>API: POST /optimization
    API->>PM: add_task(run_optimization)
    API-->>Client: 202 Accepted
    PM->>OptMode: run() in subprocess
    OptMode->>OptMode: load_candles() training+testing
    OptMode->>DB: store_optimization_session()
    OptMode->>Opt: Optimizer.__init__()
    Opt->>Opt: Load previous trials from DB
    Opt->>Ray: ray.init(num_cpus=cpu_cores)
    
    loop For each trial
        Opt->>Ray: ray_evaluate_trial.remote()
        Ray->>Ray: get_fitness(hp)
        Ray->>Ray: isolated_backtest(training)
        Ray->>Ray: isolated_backtest(testing)
        Ray-->>Opt: Return score, metrics
        Opt->>Opt: _process_trial_result()
        Opt->>DB: update_optimization_session_trials()
        Opt->>Redis: sync_publish('progressbar')
    end
    
    Opt->>DB: update_optimization_session_status('finished')
    Opt->>Ray: ray.shutdown()
```

**Sources:** [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/modes/optimize_mode/Optimize.py:498-636](), [jesse/controllers/optimization_controller.py:19-68]()

---

## Core Components

### Optimizer Class

The `Optimizer` class in `jesse/modes/optimize_mode/Optimize.py` orchestrates the entire optimization process.

#### Initialization and Configuration
1. **Hyperparameter Loading**: Retrieves the strategy's search space via `strategy_class.hyperparameters(None)` [jesse/modes/optimize_mode/Optimize.py:102-104]().
2. **Optuna Storage**: Creates a persistent SQLite database at `./storage/temp/optuna/optuna_study.db` to manage the optimization study [jesse/modes/optimize_mode/Optimize.py:111-114]().
3. **Ray Setup**: Initializes the Ray cluster with specified `cpu_cores`. It validates that the core count is within system limits [jesse/modes/optimize_mode/Optimize.py:127-131]().
4. **Trial Count**: Calculates the total number of trials based on the solution length (number of hyperparameters) and the `env.optimization.trials` setting [jesse/modes/optimize_mode/Optimize.py:133]().

#### Trial Management
The main loop maintains a pool of active Ray workers (default: `cpu_cores * 2`) and continuously submits new trials as workers complete [jesse/modes/optimize_mode/Optimize.py:518-535]().

**Sources:** [jesse/modes/optimize_mode/Optimize.py:86-178](), [jesse/modes/optimize_mode/Optimize.py:498-636]()

### Ray Remote Function
The `ray_evaluate_trial` function executes in isolated Ray workers to prevent state leakage [jesse/modes/optimize_mode/Optimize.py:24-81]().

```mermaid
graph LR
    RayFunction["ray_evaluate_trial.remote()"]
    GetFitness["get_fitness()"]
    TrainBT["isolated_backtest(training)"]
    TestBT["isolated_backtest(testing)"]
    Score["Calculate Score"]
    Return["Return result dict"]
    
    RayFunction --> GetFitness
    GetFitness --> TrainBT
    GetFitness --> TestBT
    TrainBT --> Score
    TestBT --> Score
    Score --> Return
```

**Sources:** [jesse/modes/optimize_mode/Optimize.py:24-81](), [jesse/modes/optimize_mode/fitness.py:23-110]()

---

## Fitness Function

The fitness calculation determines the "score" of a trial, which Optuna uses to navigate the hyperparameter space.

### Score Calculation
The fitness score combines the risk-adjusted return (e.g., Sharpe Ratio) with a trade count penalty to ensure statistical significance.

1. **Total Effect Rate**: Normalizes the number of trades. More trades (up to `optimal_total`) increase the score [jesse/modes/optimize_mode/fitness.py:47-48]().
   ```python
   total_effect_rate = log10(training_metrics['total']) / log10(optimal_total)
   total_effect_rate = min(total_effect_rate, 1)
   ```
2. **Ratio Normalization**: Normalizes the chosen objective function (Sharpe, Calmar, etc.) into a standard range for the genetic algorithm [jesse/modes/optimize_mode/fitness.py:52-77]().

| Objective Function | Metric | Range |
| :--- | :--- | :--- |
| `sharpe` | Sharpe Ratio | [-0.5, 5] |
| `calmar` | Calmar Ratio | [-0.5, 30] |
| `sortino` | Sortino Ratio | [-0.5, 15] |
| `serenity` | Serenity Index | [-0.5, 15] |

**Sources:** [jesse/modes/optimize_mode/fitness.py:45-110]()

---

## Session Management and Persistence

The `OptimizationSession` model manages the lifecycle and state of optimization tasks in PostgreSQL.

### Database Schema and Transitions
The session tracks progress (`completed_trials`), results (`best_trials`), and UI state [jesse/models/OptimizationSession.py:23-51]().

| Field | Description |
| :--- | :--- |
| `status` | `running`, `paused`, `finished`, `stopped`, or `terminated` |
| `best_trials` | JSON storage for top-performing hyperparameter sets |
| `state` | JSON blob used to restore the frontend dashboard state |
| `strategy_codes` | Snapshot of the strategy code at session start |

### Resumption Logic
Jesse can resume interrupted sessions by loading existing trials from the Optuna SQLite database and the `OptimizationSession` record [jesse/modes/optimize_mode/Optimize.py:180-230]().

**Sources:** [jesse/models/OptimizationSession.py:23-51](), [jesse/modes/optimize_mode/__init__.py:83-104]()

---

## Data Flow and Redis Integration

Optimization progress is broadcast in real-time to the dashboard via Redis Pub/Sub.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Dashboard"]
        OptRun["Optimization Process"]
    end

    subgraph "Code Entity Space"
        Optimizer["Optimize.py:Optimizer"]
        Redis["Redis:sync_publish"]
        DB["OptimizationSession.py:update_optimization_session_trials"]
        Transformer["transformers.py:get_optimization_session"]
    end

    OptRun --> Optimizer
    Optimizer --> Redis
    Optimizer --> DB
    DB --> Transformer
    Transformer --> User
```

**Sources:** [jesse/modes/optimize_mode/Optimize.py:353-488](), [jesse/services/transformers.py:78-94]()

### Real-time Events
- **progressbar**: Sends completion percentage and estimated time remaining [jesse/modes/optimize_mode/Optimize.py:353-356]().
- **best_candidates**: Updates the list of top 20 trials currently found [jesse/modes/optimize_mode/Optimize.py:413-456]().
- **objective_curve**: Periodically sends data points to render the fitness improvement chart [jesse/modes/optimize_mode/Optimize.py:457-488]().

---

## Performance and Distribution

### Ray Cluster
Jesse initializes a local Ray cluster to distribute backtest execution across multiple CPU cores [jesse/modes/optimize_mode/Optimize.py:154-162](). Ray automatically handles the serialization of strategy objects and market data (ObjectRefs) to worker processes [jesse/modes/optimize_mode/Optimize.py:39-44]().

### Termination Check
To prevent orphaned processes, the `Optimizer` runs a background `Timeloop` job that checks if the parent process is still active via `is_process_active(client_id)` [jesse/modes/optimize_mode/Optimize.py:167-175]().

**Sources:** [jesse/modes/optimize_mode/Optimize.py:154-175](), [jesse/modes/optimize_mode/Optimize.py:39-44]()

---

# Page: Monte Carlo Validation

# Monte Carlo Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [AGENTS.md](AGENTS.md)
- [jesse/candle_pipelines/__init__.py](jesse/candle_pipelines/__init__.py)
- [jesse/candle_pipelines/base_candles.py](jesse/candle_pipelines/base_candles.py)
- [jesse/candle_pipelines/gaussian_noise.py](jesse/candle_pipelines/gaussian_noise.py)
- [jesse/candle_pipelines/gaussian_resampler.py](jesse/candle_pipelines/gaussian_resampler.py)
- [jesse/candle_pipelines/moving_block_bootstrap.py](jesse/candle_pipelines/moving_block_bootstrap.py)
- [jesse/controllers/monte_carlo_controller.py](jesse/controllers/monte_carlo_controller.py)
- [jesse/models/MonteCarloSession.py](jesse/models/MonteCarloSession.py)
- [jesse/modes/monte_carlo_mode/MonteCarloRunner.py](jesse/modes/monte_carlo_mode/MonteCarloRunner.py)
- [jesse/modes/monte_carlo_mode/__init__.py](jesse/modes/monte_carlo_mode/__init__.py)
- [jesse/research/__init__.py](jesse/research/__init__.py)
- [jesse/research/ml.py](jesse/research/ml.py)
- [jesse/research/monte_carlo/__init__.py](jesse/research/monte_carlo/__init__.py)
- [jesse/research/monte_carlo/common.py](jesse/research/monte_carlo/common.py)
- [jesse/research/monte_carlo/monte_carlo_candles.py](jesse/research/monte_carlo/monte_carlo_candles.py)
- [jesse/research/monte_carlo/monte_carlo_trades.py](jesse/research/monte_carlo/monte_carlo_trades.py)
- [jesse/research/optimize/__init__.py](jesse/research/optimize/__init__.py)
- [jesse/research/rule_significance_testing/__init__.py](jesse/research/rule_significance_testing/__init__.py)
- [jesse/research/rule_significance_testing/bootstrap.py](jesse/research/rule_significance_testing/bootstrap.py)
- [jesse/research/rule_significance_testing/common.py](jesse/research/rule_significance_testing/common.py)
- [jesse/research/rule_significance_testing/plots.py](jesse/research/rule_significance_testing/plots.py)
- [jesse/research/rule_significance_testing/rule_significance.py](jesse/research/rule_significance_testing/rule_significance.py)
- [jesse/research/rule_significance_testing/simulator.py](jesse/research/rule_significance_testing/simulator.py)

</details>



## Purpose and Scope

Monte Carlo Validation provides two methods for testing strategy robustness through parallel simulations: **trade-order shuffling** and **candles resampling**. The system runs hundreds of scenarios with randomized variations to generate statistical confidence intervals and determine if strategy performance is due to skill or luck.

This page documents the Monte Carlo validation system architecture, execution flow, and statistical analysis. For standard backtesting without validation, see [Backtesting (7.1)](). For hyperparameter optimization, see [Optimization (7.2)]().

Sources: [jesse/research/monte_carlo/__init__.py:1-7](), [jesse/research/monte_carlo/common.py:1-26]()

---

## Monte Carlo Types

The framework implements two distinct validation approaches, each testing different aspects of strategy robustness.

### Trade-Order Shuffle

The trade-order shuffle tests whether strategy performance depends on the specific sequence of trades. It shuffles completed trades from an original backtest and reconstructs equity curves with different trade timings while keeping the same individual trade outcomes.

**Key characteristics:**
- Preserves individual trade PNL values.
- Randomizes trade sequence order via `random.shuffle()` [jesse/research/monte_carlo/monte_carlo_trades.py:110-110]().
- Fast execution (no re-backtesting required).
- Tests sensitivity to trade timing.

**Metrics analyzed:**
- `total_return` - Portfolio return percentage.
- `max_drawdown` - Maximum peak-to-trough decline.
- `sharpe_ratio` - Risk-adjusted return.
- `calmar_ratio` - Return divided by max drawdown.

**Implementation:** The `monte_carlo_trades()` function runs the original backtest once, extracts trades, then launches Ray workers that shuffle trades and reconstruct equity curves using `_ray_run_scenario_monte_carlo.remote()` [jesse/research/monte_carlo/monte_carlo_trades.py:96-127]().

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:130-173](), [jesse/research/monte_carlo/monte_carlo_trades.py:109-117]()

### Candles Resampling

The candles resampling tests strategy robustness by applying statistical transformations to historical candles before running full backtests. This validates whether the strategy adapts to different market conditions.

**Pipeline types:**

| Pipeline | Method | Parameters |
|----------|--------|------------|
| `GaussianNoiseCandlesPipeline` | Adds Gaussian noise to OHLC values | `close_sigma`, `high_sigma`, `low_sigma` |
| `MovingBlockBootstrapCandlesPipeline` | Resamples candle blocks | `batch_size` (default: 10080 = 7 days) |

**Metrics analyzed:**
- `net_profit_percentage` - Total profit as percentage.
- `max_drawdown` - Maximum drawdown.
- `sharpe_ratio` - Risk-adjusted return.
- `win_rate` - Percentage of winning trades.
- `total` - Number of trades.
- `annual_return` - Annualized return.
- `calmar_ratio` - Return/drawdown ratio.

**Implementation:** The `monte_carlo_candles()` function runs full backtests for each scenario using `_ray_run_scenario_monte_carlo_candles.remote()` [jesse/research/monte_carlo/monte_carlo_candles.py:50-100](), applying the pipeline transformation before strategy execution.

Sources: [jesse/research/monte_carlo/monte_carlo_candles.py:103-146](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:12-17]()

---

## Database Architecture

Monte Carlo sessions use a hierarchical database structure with one parent and up to two child sessions, managed via `peewee` models [jesse/models/MonteCarloSession.py:29-196]().

```mermaid
erDiagram
    "MonteCarloSession" ||--o| "MonteCarloTradesSession" : "has"
    "MonteCarloSession" ||--o| "MonteCarloCandlesSession" : "has"
    
    "MonteCarloSession" {
        uuid id PK
        varchar status
        text state
        varchar title
        text description
        text strategy_codes
        bigint created_at
        bigint updated_at
    }
    
    "MonteCarloTradesSession" {
        uuid id PK
        uuid monte_carlo_session_id FK
        int num_scenarios
        int completed_scenarios
        varchar status
        text results
        text logs
        text exception
        text traceback
        bigint created_at
        bigint updated_at
    }
    
    "MonteCarloCandlesSession" {
        uuid id PK
        uuid monte_carlo_session_id FK
        int num_scenarios
        int completed_scenarios
        varchar status
        varchar pipeline_type
        text pipeline_params
        text results
        text logs
        text exception
        text traceback
        bigint created_at
        bigint updated_at
    }
```

**Session lifecycle states:**
- `running` - Simulation in progress.
- `finished` - Completed successfully.
- `stopped` - Error or user cancellation.
- `terminated` - Explicitly terminated by user.

**Key database functions:**
- `store_monte_carlo_session()` - Creates parent session [jesse/models/MonteCarloSession.py:231-242]().
- `store_trades_session()` - Creates trades child session [jesse/models/MonteCarloSession.py:351-362]().
- `store_candles_session()` - Creates candles child session [jesse/models/MonteCarloSession.py:397-413]().
- `update_trades_session_progress()` - Updates completion count and results [jesse/models/MonteCarloSession.py:379-395]().
- `update_candles_session_progress()` - Updates completion count and results [jesse/models/MonteCarloSession.py:430-447]().
- `store_session_exception()` - Stores error details [jesse/models/MonteCarloSession.py:449-461]().

Sources: [jesse/models/MonteCarloSession.py:29-166](), [jesse/models/MonteCarloSession.py:231-461]()

---

## Execution Flow

The Monte Carlo system orchestrates parallel scenario execution using Ray, progress tracking via Redis/WebSocket, and result persistence to PostgreSQL.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant API as "monte_carlo_controller"
    participant PM as "ProcessManager"
    participant Runner as "MonteCarloRunner"
    participant Ray as "Ray Workers"
    participant DB as "PostgreSQL"
    participant Redis as "Redis Pub/Sub"
    
    Client->>API: POST /monte-carlo
    API->>API: jh.validate_cwd()
    API->>DB: store_monte_carlo_session()
    API->>PM: add_task(run_monte_carlo)
    API-->>Client: 202 Accepted
    
    PM->>Runner: run()
    Runner->>Ray: ray.init(num_cpus)
    Runner->>DB: store_trades_session()
    Runner->>Redis: sync_publish('general_info')
    
    alt Run Trades Simulation
        Runner->>Runner: _run_trades_simulation()
        Runner->>Ray: monte_carlo_trades()
        loop For each scenario
            Ray->>Ray: _ray_run_scenario_monte_carlo
            Ray-->>Runner: scenario result
            Runner->>Redis: sync_publish('trades_progressbar')
        end
        Runner->>DB: update_trades_session_progress()
        Runner->>Redis: sync_publish('monte_carlo_trades_results')
    end
    
    alt Run Candles Simulation
        Runner->>Runner: _run_candles_simulation()
        Runner->>DB: store_candles_session()
        Runner->>Ray: monte_carlo_candles()
        loop For each scenario
            Ray->>Ray: _ray_run_scenario_monte_carlo_candles
            Ray-->>Runner: scenario result
            Runner->>Redis: sync_publish('candles_progressbar')
        end
        Runner->>DB: update_candles_session_progress()
        Runner->>Redis: sync_publish('monte_carlo_candles_results')
    end
    
    Runner->>DB: update_monte_carlo_session_status('finished')
    Runner->>Redis: sync_publish('alert', success)
    Runner->>Ray: ray.shutdown()
```

**Initialization Phase:**
1. `monte_carlo_controller` validates request parameters [jesse/controllers/monte_carlo_controller.py:42-56]().
2. Creates `MonteCarloSession` record via `store_monte_carlo_session` [jesse/modes/monte_carlo_mode/__init__.py:91-96]().
3. `ProcessManager` spawns task for `run_monte_carlo` [jesse/controllers/monte_carlo_controller.py:77-94]().
4. `MonteCarloRunner` initializes Ray [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:76-85]().

**Execution Phase:**
1. If `run_trades` enabled, calls `_run_trades_simulation()` [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:115-118]().
2. If `run_candles` enabled, calls `_run_candles_simulation()` [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:121-124]().
3. Ray workers execute scenarios in parallel [jesse/research/monte_carlo/monte_carlo_trades.py:191-193]().

Sources: [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:106-162](), [jesse/controllers/monte_carlo_controller.py:34-99]()

---

## Statistical Analysis

### Confidence Interval Calculation

The system compares the original backtest against the sampling distribution generated by simulations [jesse/research/monte_carlo/monte_carlo_trades.py:363-365]().

```mermaid
graph TB
    Original["Original Backtest"] --> Extract["Extract Metrics"]
    Scenarios["Monte Carlo Scenarios"] --> Aggregate["Aggregate Metrics"]
    
    Extract --> Compare["Compare Original vs Simulations"]
    Aggregate --> Compare
    
    Compare --> Percentiles["Calculate Percentiles<br/>5th, 25th, 50th, 75th, 95th"]
    Compare --> CI["Confidence Intervals<br/>90%, 95%"]
    Compare --> PValue["P-Value Calculation"]
    
    Analysis["Confidence Analysis"] --> Significance["Significance Tests<br/>α = 0.05, α = 0.01"]
```

**Constants defined in `common.py` [jesse/research/monte_carlo/common.py:14-23]():**

| Constant | Value | Purpose |
|----------|-------|---------|
| `CONFIDENCE_PERCENTILES['low']` | 5 | 90% CI lower bound |
| `CONFIDENCE_PERCENTILES['high']` | 95 | 90% CI upper bound |
| `ALPHA_5_PERCENT` | 0.05 | 5% significance level |
| `ALPHA_1_PERCENT` | 0.01 | 1% significance level |

Sources: [jesse/research/monte_carlo/common.py:14-23](), [jesse/research/monte_carlo/monte_carlo_trades.py:363-445]()

### Interpretation Generation

The interpretation logic assigns rankings based on where the original result sits within the simulation distribution [jesse/research/monte_carlo/monte_carlo_trades.py:448-480]().

**Ranking logic:**
- `>= 95th percentile` → "top 5%"
- `>= 50th percentile` → "above median"
- `< 25th percentile` → "bottom 25%"

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:448-480](), [jesse/research/monte_carlo/monte_carlo_candles.py:277-327]()

---

## API Integration

The `monte_carlo_controller` exposes RESTful endpoints for session management [jesse/controllers/monte_carlo_controller.py:31-31]().

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/monte-carlo` | POST | Start a simulation [jesse/controllers/monte_carlo_controller.py:34-35]() |
| `/monte-carlo/cancel` | POST | Request termination [jesse/controllers/monte_carlo_controller.py:102-103]() |
| `/monte-carlo/terminate` | POST | Force stop session [jesse/controllers/monte_carlo_controller.py:118-119]() |
| `/monte-carlo/sessions` | POST | List historical sessions [jesse/controllers/monte_carlo_controller.py:183-184]() |

Sources: [jesse/controllers/monte_carlo_controller.py:1-202]()

---

## Error Handling and Termination

The `MonteCarloRunner` uses a `Timeloop` to check for termination requests every second [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:92-100]().

**Cooperative Termination:**
1. `check_for_termination` calls `is_process_active(client_id)` [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:94-94]().
2. If inactive, raises `exceptions.Termination` [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:98-98]().
3. The `run()` method catches the exception and updates DB status to `stopped` [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:135-138]().

Sources: [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:87-100](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:135-158]()

---

# Page: Live Trading

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)
- [jesse/store/state_logs.py](jesse/store/state_logs.py)
- [jesse/store/state_orderbook.py](jesse/store/state_orderbook.py)
- [jesse/store/state_tickers.py](jesse/store/state_tickers.py)
- [jesse/store/state_trades.py](jesse/store/state_trades.py)

</details>



## Overview

Live Trading mode enables the Jesse framework to execute strategies in real-time on cryptocurrency exchanges. This mode transitions the system from historical simulation to processing live market data via WebSockets and submitting actual orders through REST APIs.

Live trading supports two distinct execution paths:
- **Paper Trading**: Executes strategies using real-time market data but simulates order execution locally, allowing for risk-free validation in live conditions.
- **Live Trading**: Executes actual orders with real capital on supported exchanges.

The live trading functionality is architected as an extension to the core Jesse framework, primarily driven by the `jesse-live` plugin.

Sources: [jesse/controllers/live_controller.py:37-72](), [jesse/services/general_info.py:19-33]()

---

## System Architecture and Data Flow

The live trading architecture bridges the core strategy logic with external exchange connectivity. It relies on a multi-layered data flow where market data enters via WebSockets and execution commands exit via REST.

### Entity Relationship and Data Flow

```mermaid
graph TB
    subgraph "External World"
        ExchangeAPI["Exchange API<br/>(Binance, Bybit, etc.)"]
    end

    subgraph "Jesse Live Process"
        direction TB
        LiveMode["live_mode.run()<br/>Entry Point"]
        
        subgraph "Drivers & Connectivity"
            WS["WebSocket Driver<br/>Stream Manager"]
            REST["REST Driver<br/>Order Submitter"]
        end

        subgraph "State Management"
            Store["Store Singleton<br/>jesse.store.store"]
            CandlesState["CandlesState<br/>Real-time OHLCV"]
            TickersState["TickersState<br/>Price Updates"]
            ExchangesState["ExchangesState<br/>Balance/Margin"]
        end

        subgraph "Execution Engine"
            Strategy["Strategy._execute()<br/>User Logic"]
            Broker["Broker Service<br/>Order Validation"]
        end
    end

    subgraph "Persistence & Logging"
        DB[("PostgreSQL<br/>LiveSession/Order/Log")]
        Redis["Redis Pub/Sub<br/>Real-time Dashboard"]
    end

    ExchangeAPI -- "WebSocket Streams" --> WS
    WS -- "add_candle()" --> CandlesState
    WS -- "add_ticker()" --> TickersState
    WS -- "update_from_stream()" --> ExchangesState
    
    CandlesState -- "Trigger" --> Strategy
    Strategy -- "submit_order()" --> Broker
    Broker -- "api.order()" --> REST
    REST -- "HTTP POST" --> ExchangeAPI

    LiveMode -- "store_log_into_db()" --> DB
    LiveMode -- "sync_publish()" --> Redis
```

**Code Entity Mapping**

| System Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Session Controller** | `live_controller.py` | FastAPI routes for managing live sessions [jesse/controllers/live_controller.py:24-72]() |
| **Execution Entry** | `live_mode.run()` | The main loop and initialization for a live session [jesse/controllers/live_controller.py:58-69]() |
| **Price Tracking** | `TickersState` | Manages real-time price updates in a `DynamicNumpyArray` [jesse/store/state_tickers.py:11-19]() |
| **API Credentials** | `ExchangeApiKeys` | Peewee model for encrypted storage of API keys [jesse/models/ExchangeApiKeys.py:9-16]() |
| **Logging Service** | `jesse.services.logger` | Handles file logging, DB persistence, and Redis publishing for live events [jesse/services/logger.py:51-81]() |

Sources: [jesse/store/state_tickers.py:11-19](), [jesse/controllers/live_controller.py:24-72](), [jesse/services/logger.py:51-81]()

---

## Live Session Management

Live sessions are initiated through the `LiveController`. When a session starts, it is assigned a unique ID and its configuration is persisted in the database.

### Startup Sequence

1. **Authentication**: The system validates the user's license and access token via `jesse.services.auth` [jesse/controllers/live_controller.py:32-33]().
2. **Session Persistence**: A record is created in the `LiveSession` table with status `STARTING` [jesse/controllers/live_controller.py:39-55]().
3. **Task Delegation**: The `process_manager` spawns a new task executing `live_mode.run()` with the provided exchange credentials and routes [jesse/controllers/live_controller.py:58-69]().

### Configuration and API Keys

API keys are managed through the `ExchangeApiKeys` model. Jesse stores the `api_key`, `api_secret`, and any `additional_fields` (like passphrases for specific exchanges) as encrypted text [jesse/models/ExchangeApiKeys.py:9-15]().

Sources: [jesse/controllers/live_controller.py:32-69](), [jesse/models/ExchangeApiKeys.py:9-15](), [jesse/modes/exchange_api_keys.py:35-80]()

---

## Real-time Data Handling

In live mode, data ingestion shifts from database queries to continuous streams.

### Ticker and Price Synchronization

The `TickersState` class maintains a `DynamicNumpyArray` for each route. It stores recent price updates and ensures data is processed at a maximum frequency of once per second to optimize performance.

```mermaid
graph LR
    WS[("WebSocket Stream")] --> Add["TickersState.add_ticker()"]
    Add --> Check{"Time Delta >= 1s?"}
    Check -- "Yes" --> Store["DynamicNumpyArray.append()"]
    Check -- "No" --> Drop["Discard Update"]
    Store --> Access["Strategy.price"]
```

Sources: [jesse/store/state_tickers.py:15-27]()

### Live Logging and Notifications

Jesse provides a robust logging system for live trading that simultaneously writes to:
1. **Local Files**: `storage/logs/live-mode/{session_id}.txt` [jesse/services/logger.py:21-34]().
2. **Database**: The `Log` model for historical auditing [jesse/services/logger.py:76-78]().
3. **Redis**: Publishing to `info_log` or `error_log` channels for the web dashboard [jesse/services/logger.py:68-71]().
4. **External Services**: Telegram, Discord, or Slack via the `notifier` service [jesse/services/notifier.py:9-38]().

Sources: [jesse/services/logger.py:21-78](), [jesse/services/notifier.py:9-38]()

---

## Risk Management and Safety

Live trading includes several layers of safety to protect capital:

### Notification System

The `notifier` service runs a constant loop in a separate thread, checking a `MSG_QUEUE` every 0.5 seconds to dispatch alerts about errors or order fills [jesse/services/notifier.py:9-24](). It supports:
- **Telegram**: Via Bot API [jesse/services/notifier.py:70-88]().
- **Discord**: Via Webhooks [jesse/services/notifier.py:90-105]().
- **Slack**: Via Webhooks [jesse/services/notifier.py:107-126]().

### Exception Reporting

If a critical error occurs during live trading, Jesse can automatically package the session logs and traceback to send to the support team for debugging, provided the user enables this feature [jesse/services/jesse_trade.py:29-51]().

Sources: [jesse/services/notifier.py:9-53](), [jesse/services/jesse_trade.py:29-51]()

---

## Database Migrations for Live Mode

To ensure the database schema supports live trading features (such as tracking exchange IDs on orders or session modes), the `migrator` service manages updates to the PostgreSQL schema.

| Table | Live-Specific Fields | Purpose |
| :--- | :--- | :--- |
| `Order` | `jesse_submitted`, `submitted_via`, `order_exist_in_exchange` | Tracks if an order was generated by Jesse or manually on the exchange [jesse/services/migrator.py:85-93](). |
| `ClosedTrade` | `session_id`, `session_mode` | Links trades to specific live or paper trading sessions [jesse/services/migrator.py:61-70](). |
| `LiveEquitySnapshot` | `equity`, `timestamp` | Used for plotting the equity curve in the dashboard [jesse/services/migrator.py:35-36](). |

Sources: [jesse/services/migrator.py:35-93]()

---

# Page: Metrics and Analysis

# Metrics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/candles_controller.py](jesse/controllers/candles_controller.py)
- [jesse/mcp/tools/candles.py](jesse/mcp/tools/candles.py)
- [jesse/mcp/tools/config.py](jesse/mcp/tools/config.py)
- [jesse/mcp/tools/services/candles.py](jesse/mcp/tools/services/candles.py)
- [jesse/mcp/tools/services/indicator.py](jesse/mcp/tools/services/indicator.py)
- [jesse/mcp/tools/strategy.py](jesse/mcp/tools/strategy.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/repositories/candle_repository.py](jesse/repositories/candle_repository.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/file.py](jesse/services/file.py)
- [jesse/services/metrics.py](jesse/services/metrics.py)
- [jesse/services/tradingview.py](jesse/services/tradingview.py)
- [tests/test_config_safety.py](tests/test_config_safety.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



## Purpose and Scope

This document provides an overview of the metrics calculation and performance analysis system in Jesse. After backtests or optimization trials complete, Jesse calculates 45+ performance metrics from completed trades and daily balance data. This page covers the metrics calculation pipeline, data flow, and integration with other systems.

For detailed documentation on specific areas, see the child pages:
- [Performance Metrics](#8.1) — Detailed explanation of ratios (Sharpe, Sortino, Calmar), drawdown analysis, and win/loss statistics.
- [Statistics and Advanced Analysis](#8.2) — Advanced statistical functions, Monte Carlo confidence intervals, and portfolio analytics.
- [Charts, Visualization, and Export](#8.3) — Equity curve generation, chart data formats, and export options (JSON, CSV, TradingView).

## System Overview

The metrics system operates as a post-processing layer that transforms raw trading data (completed trades, daily balance) into statistical performance measures. It executes after backtest completion, during optimization fitness evaluation, and for live trading summary reports.

```mermaid
graph TB
    subgraph "Input Data Sources"
        CompletedTrades["store.completed_trades<br/>(List of ClosedTrade)"]
        DailyBalance["store.app.daily_balance<br/>(List of floats)"]
        ExchangeState["store.exchanges<br/>(Starting/Current Balance)"]
        AppState["store.app<br/>(timestamps, open trades)"]
    end
    
    subgraph "Metrics Calculation Engine"
        TradesFunc["metrics.trades()<br/>Main Calculation Function"]
        DataFrame["pandas DataFrame<br/>Trade Analysis"]
        ReturnsSeries["pandas Series<br/>Daily Returns"]
    end
    
    subgraph "Metric Categories"
        TradeStats["Trade Statistics<br/>win_rate, expectancy, streaks"]
        RiskMetrics["Risk Metrics<br/>sharpe, sortino, calmar"]
        DrawdownMetrics["Drawdown Analysis<br/>max_drawdown, ulcer_index"]
        ReturnMetrics["Return Metrics<br/>CAGR, net_profit_percentage"]
    end
    
    subgraph "Output"
        MetricsDict["Dictionary<br/>45+ key-value pairs"]
    end
    
    CompletedTrades --> TradesFunc
    DailyBalance --> TradesFunc
    ExchangeState --> TradesFunc
    AppState --> TradesFunc
    
    TradesFunc --> DataFrame
    TradesFunc --> ReturnsSeries
    
    DataFrame --> TradeStats
    ReturnsSeries --> RiskMetrics
    ReturnsSeries --> DrawdownMetrics
    ReturnsSeries --> ReturnMetrics
    
    TradeStats --> MetricsDict
    RiskMetrics --> MetricsDict
    DrawdownMetrics --> MetricsDict
    ReturnMetrics --> MetricsDict
```

**Metrics System Data Flow**

The system consumes data from the global `store` object, processes it through pandas DataFrames and Series, and produces a dictionary of metrics. The `trades()` function serves as the central orchestrator, delegating to specialized calculation functions for each metric category.

Sources: [jesse/services/metrics.py:257-382]()

## Metrics Calculation Pipeline

### Main Entry Point: `trades()` Function

The `trades()` function at [jesse/services/metrics.py:257-382]() is the primary interface for metrics calculation. It accepts `trades_list`, `daily_balance`, and a `final` flag to determine the scope of calculation.

The calculation proceeds in phases:
1. **Data Preparation**: Transforms raw `ClosedTrade` objects into a pandas DataFrame [jesse/services/metrics.py:268]().
2. **Trade Analysis**: Computes basic statistics like win rate, net profit, and streaks using vectorized NumPy operations [jesse/services/metrics.py:270-313]().
3. **Risk Analysis**: Calculates mathematical models such as the Sharpe Ratio [jesse/services/metrics.py:67-83](), Sortino Ratio [jesse/services/metrics.py:86-107](), and Calmar Ratio [jesse/services/metrics.py:120-153]().
4. **Output Assembly**: Converts all values to safe types using the `safe_convert()` helper [jesse/services/metrics.py:324-332]().

For a full list of available indicators and their formulas, see [Performance Metrics](#8.1).

Sources: [jesse/services/metrics.py:257-382](), [jesse/services/metrics.py:67-153]()

## Visualization and Charts

Jesse provides automated visualization capabilities to help developers understand strategy behavior beyond raw numbers.

### Equity Curves
The system generates time-series data for portfolio value. The primary equity curve uses `store.app.daily_balance` [jesse/services/charts.py:185](). If requested, benchmark curves are generated for each trading route to compare strategy performance against a buy-and-hold approach [jesse/services/charts.py:170-190]().

### Automated Chart Generation
The internal function `_plot_backtest_charts()` generates seven distinct PNG images for completed backtests [jesse/services/charts.py:170-180]():
- `equity_curve`
- `cumulative_returns`
- `drawdown` and `underwater`
- `monthly_heatmap` and `monthly_distribution`
- `trade_pnl`

For details on chart configuration and visual themes, see [Charts, Visualization, and Export](#8.3).

Sources: [jesse/services/charts.py:17-18](), [jesse/services/charts.py:170-190]()

## Data Export Capabilities

Jesse supports exporting trading results into several formats for external analysis or record-keeping. These are managed by the `store_logs()` function [jesse/services/file.py:13-61]().

| Format | Purpose | File Path Pattern |
|--------|---------|-------------------|
| **JSON** | Machine-readable full trade data | `storage/json/{session_id}.json` |
| **CSV** | Spreadsheet-compatible trade logs | `storage/csv/{session_id}.csv` |
| **TradingView** | Pine Script v4 for chart overlay | `storage/trading-view-pine-editor/{session_id}.txt` |

The TradingView export is particularly useful for visual debugging, as it generates Pine Script that can be pasted into the TradingView Pine Editor to see backtest entries and exits directly on exchange charts [jesse/services/tradingview.py:7-30]().

For detailed export schemas, see [Charts, Visualization, and Export](#8.3).

Sources: [jesse/services/file.py:13-61](), [jesse/services/tradingview.py:7-30]()

## Integration with Research and AI

The metrics system is designed to be highly modular, allowing it to be used in isolated environments such as Jupyter notebooks or AI training loops via `jesse.research.backtest()` [jesse/research/backtest.py:15-84]().

```mermaid
graph LR
    subgraph "Execution Contexts"
        BT_Mode["Backtest Mode<br/>(Dashboard/CLI)"]
        Research["Research Module<br/>(Notebooks/Scripts)"]
        Opt_Mode["Optimization Mode<br/>(Optuna/Ray)"]
    end

    subgraph "Core Metrics Engine"
        Metrics["jesse.services.metrics"]
        Charts["jesse.services.charts"]
    end

    BT_Mode --> Metrics
    Research --> Metrics
    Opt_Mode --> Metrics
    
    BT_Mode --> Charts
    Research --> Charts
```

**Metrics Engine Usage Contexts**

In optimization mode, specific metrics like the Sharpe or Calmar ratio are extracted from the metrics dictionary to serve as the "fitness score" for the genetic algorithm or hyperparameter search.

Sources: [jesse/research/backtest.py:15-84](), [jesse/modes/backtest_mode.py:147-157]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/controllers/candles_controller.py](jesse/controllers/candles_controller.py)
- [jesse/mcp/tools/candles.py](jesse/mcp/tools/candles.py)
- [jesse/mcp/tools/config.py](jesse/mcp/tools/config.py)
- [jesse/mcp/tools/services/candles.py](jesse/mcp/tools/services/candles.py)
- [jesse/mcp/tools/services/indicator.py](jesse/mcp/tools/services/indicator.py)
- [jesse/mcp/tools/strategy.py](jesse/mcp/tools/strategy.py)
- [jesse/repositories/candle_repository.py](jesse/repositories/candle_repository.py)
- [jesse/services/metrics.py](jesse/services/metrics.py)
- [jesse/services/report.py](jesse/services/report.py)
- [jesse/strategies/TestMetrics1/__init__.py](jesse/strategies/TestMetrics1/__init__.py)
- [jesse/strategies/TestOrderValueProperty/__init__.py](jesse/strategies/TestOrderValueProperty/__init__.py)
- [jesse/strategies/TestOrdersAreSortedBeforeExecution/__init__.py](jesse/strategies/TestOrdersAreSortedBeforeExecution/__init__.py)
- [tests/test_completed_trade.py](tests/test_completed_trade.py)
- [tests/test_config_safety.py](tests/test_config_safety.py)
- [tests/test_conflicting_orders.py](tests/test_conflicting_orders.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_order.py](tests/test_order.py)
- [tests/test_state_candle.py](tests/test_state_candle.py)

</details>



## Purpose and Scope

This page documents Jesse's comprehensive performance metrics system that calculates 45+ statistical indicators to evaluate trading strategy performance. The metrics system processes completed trades and daily balance data to compute risk-adjusted returns, drawdown statistics, trade distribution metrics, and advanced portfolio analytics.

For information about Monte Carlo statistical validation, see [Statistics and Advanced Analysis](#8.2). For equity curve visualization and data export formats, see [Charts, Visualization, and Export](#8.3). For the trade execution lifecycle that generates the data these metrics analyze, see [Order Management](#3.4).

---

## Metrics System Architecture

The performance metrics system is implemented primarily in [jesse/services/metrics.py:1-405]() and integrates with the global state management system to access trade history and balance data.

### System Flow Diagram

Title: Performance Metrics Calculation Flow
```mermaid
graph TB
    subgraph "Data Sources"
        CompletedTrades["store.closed_trades.trades<br/>List[ClosedTrade]"]
        DailyBalance["store.app.daily_balance<br/>List[float]"]
        StartTime["store.app.starting_time"]
        ExchangeState["store.exchanges.storage<br/>Balance Information"]
    end
    
    subgraph "Metrics Service<br/>jesse/services/metrics.py"
        TradesFunc["trades()<br/>Primary Metrics Function"]
        CandlesInfo["candles_info()<br/>Dataset Metadata"]
        Routes["routes()<br/>Route Information"]
    end
    
    subgraph "Ratio Calculators"
        SharpeCalc["sharpe_ratio()<br/>Risk-Adjusted Return"]
        SortinoCalc["sortino_ratio()<br/>Downside Risk Ratio"]
        CalmarCalc["calmar_ratio()<br/>CAGR / Max DD"]
        OmegaCalc["omega_ratio()<br/>Probability Ratio"]
        SerenityCalc["serenity_index()<br/>Composite Score"]
    end
    
    subgraph "Risk Metrics"
        MaxDD["max_drawdown()<br/>Peak-to-Trough Loss"]
        CAGR["cagr()<br/>Annualized Return"]
        CVaR["conditional_value_at_risk()<br/>Expected Shortfall"]
        UlcerIdx["ulcer_index()<br/>Downside Volatility"]
        MaxUnderwater["calculate_max_underwater_period()<br/>Recovery Time"]
    end
    
    subgraph "Helper Functions"
        PrepReturns["_prepare_returns()<br/>Data Preprocessing"]
        AutocorrPen["autocorr_penalty()<br/>Serial Correlation"]
        DrawdownSeries["to_drawdown_series()<br/>DD Calculation"]
        SafeConvert["safe_convert()<br/>Type Handling"]
    end
    
    CompletedTrades --> TradesFunc
    DailyBalance --> TradesFunc
    StartTime --> TradesFunc
    ExchangeState --> TradesFunc
    
    TradesFunc --> PrepReturns
    PrepReturns --> SharpeCalc
    PrepReturns --> SortinoCalc
    PrepReturns --> CalmarCalc
    PrepReturns --> OmegaCalc
    PrepReturns --> SerenityCalc
    
    PrepReturns --> MaxDD
    PrepReturns --> CAGR
    PrepReturns --> CVaR
    PrepReturns --> UlcerIdx
    DailyBalance --> MaxUnderwater
    
    SharpeCalc --> AutocorrPen
    SortinoCalc --> AutocorrPen
    SerenityCalc --> UlcerIdx
    SerenityCalc --> CVaR
    CalmarCalc --> MaxDD
    CalmarCalc --> CAGR
    UlcerIdx --> DrawdownSeries
    MaxDD --> DrawdownSeries
    
    TradesFunc --> SafeConvert
    
    CandlesInfo --> TradesFunc
    Routes --> TradesFunc
```

**Sources:** [jesse/services/metrics.py:1-405](), [jesse/services/report.py:140-144](), [jesse/store/__init__.py]()

---

## Metric Categories

Jesse's performance metrics are organized into four primary categories, each serving a distinct analytical purpose.

### Category Overview

| Category | Purpose | Key Metrics | Calculation Basis |
|----------|---------|-------------|-------------------|
| **Trade-Based** | Analyze individual trade outcomes | Win Rate, Expectancy, Average Win/Loss | `ClosedTrade` objects |
| **Return-Based** | Measure portfolio growth | Net Profit %, CAGR, Annual Return | Daily balance array |
| **Risk-Adjusted** | Evaluate return per unit risk | Sharpe, Sortino, Calmar, Omega | Daily returns with volatility |
| **Drawdown** | Quantify downside exposure | Max Drawdown, Ulcer Index, CVaR | Cumulative return series |

**Sources:** [jesse/services/metrics.py:257-383]()

---

## Trade-Based Metrics

Trade-based metrics analyze the distribution and characteristics of completed trades. The primary entry point for these calculations is the `trades()` function in `jesse/services/metrics.py`.

### Code-to-Logic Mapping

Title: Trade Statistics Logic Association
```mermaid
graph LR
    subgraph "Input Entity"
        CT["ClosedTrade Object<br/>jesse.models.ClosedTrade"]
    end
    
    subgraph "Metrics Code Entities"
        TR_FUNC["metrics.trades()<br/>jesse/services/metrics.py:257"]
        STREAK_CALC["Streak Logic<br/>jesse/services/metrics.py:276-286"]
        P_METRIC["portfolio_metrics()<br/>jesse/services/report.py:140"]
    end
    
    subgraph "Computed Results"
        WR["win_rate"]
        EXP["expectancy"]
        HP["average_holding_period"]
        STK["winning_streak"]
    end
    
    CT --> TR_FUNC
    TR_FUNC --> WR
    TR_FUNC --> HP
    TR_FUNC --> STREAK_CALC
    STREAK_CALC --> STK
    P_METRIC --> TR_FUNC
```

**Key Metrics:**

- **Win Rate** (`win_rate`): Percentage of profitable trades [jesse/services/metrics.py:291-293]().
- **Average Win/Loss** (`average_win`, `average_loss`): Mean PNL for winning and losing trades respectively [jesse/services/metrics.py:301-302]().
- **Expectancy** (`expectancy`): The expected profit per trade based on historical performance [jesse/services/metrics.py:304-306]().
- **Holding Period** (`average_holding_period`): Mean duration in seconds from entry to exit [jesse/services/metrics.py:309]().

**Sources:** [jesse/services/metrics.py:257-383](), [jesse/models/closed_trade.py]()

### Streak Analysis

Jesse calculates winning and losing streaks using a vectorized numpy approach to determine the maximum consecutive sequence of similar outcomes [jesse/services/metrics.py:276-286]().

- **Winning Streak**: Maximum number of consecutive profitable trades [jesse/services/metrics.py:285-286]().
- **Losing Streak**: Maximum number of consecutive unprofitable trades [jesse/services/metrics.py:282-283]().

---

## Return-Based Metrics

Return-based metrics measure portfolio growth over time using the daily balance array stored in `store.app.daily_balance`.

### CAGR and Net Profit

| Metric | Formula / Source | Description |
|--------|---------|-------------|
| `net_profit` | `df['PNL'].sum()` | Total profit/loss in absolute terms [jesse/services/metrics.py:299](). |
| `net_profit_percentage` | `(net_profit / starting_balance) * 100` | Return as percentage [jesse/services/metrics.py:300](). |
| `cagr` | [jesse/services/metrics.py:201-227]() | Compound Annual Growth Rate using a 365-day period. |

The `cagr` function handles edge cases where years might be zero and clips ratios to prevent overflow in power calculations [jesse/services/metrics.py:215-225]().

---

## Risk-Adjusted Metrics

Risk-adjusted metrics normalize returns by volatility or downside risk to enable cross-strategy comparison.

### Sharpe Ratio
Calculated at [jesse/services/metrics.py:67-83](), it measures excess return per unit of total volatility.
- **Formula**: `returns.mean() / returns.std()` annualized by `sqrt(365)`.
- **Smart Sharpe**: Applies an autocorrelation penalty using `autocorr_penalty()` [jesse/services/metrics.py:74-75]().

### Sortino Ratio
Calculated at [jesse/services/metrics.py:86-107](), it focuses on downside risk.
- **Logic**: Only penalizes returns that fall below zero [jesse/services/metrics.py:92]().

### Calmar Ratio
The Calmar ratio at [jesse/services/metrics.py:120-153]() compares the CAGR to the maximum drawdown.
- **Calculation**: `cagr_ratio / max_dd` [jesse/services/metrics.py:150]().

### Omega Ratio
The Omega ratio at [jesse/services/metrics.py:230-249]() determines the ratio of gains to losses relative to a target threshold.

---

## Drawdown and Recovery Metrics

### Maximum Drawdown
Calculated at [jesse/services/metrics.py:156-164](), this metric identifies the largest peak-to-trough decline in portfolio value.

### Maximum Underwater Period
This unique metric calculates the longest duration (in days) the portfolio stayed below a previous peak balance [jesse/services/metrics.py:167-198]().

```python
# Implementation logic in jesse/services/metrics.py:182-198
for i in range(1, len(daily_balance)):
    if current_balance >= current_peak:
        current_peak = current_balance
        peak_date_index = i
    else:
        days_underwater = i - peak_date_index
        if days_underwater > max_period:
            max_period = days_underwater
```

**Sources:** [jesse/services/metrics.py:156-198]()

---

## Supporting Logic

### Metadata Functions

The system provides metadata about the backtest or live session:
- **`candles_info()`**: Returns duration, exchange type, and leverage settings [jesse/services/metrics.py:13-41]().
- **`routes()`**: Summarizes the exchange, symbol, and strategy used for each route [jesse/services/metrics.py:44-50]().

### Return Preparation
The `_prepare_returns()` helper function standardizes data by adjusting for the risk-free rate and converting DataFrames to Series [jesse/services/metrics.py:53-64]().

### Type Safety
The `safe_convert()` function ensures all metrics are correctly formatted as floats or integers, handling `NaN` and pandas Series objects gracefully before they are returned to the reporting service or dashboard [jesse/services/metrics.py:324-333]().

**Sources:** [jesse/services/metrics.py:13-333]()

---

# Page: Statistics and Advanced Analysis

# Statistics and Advanced Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/significance_test_controller.py](jesse/controllers/significance_test_controller.py)
- [jesse/mcp/resources/significance_test.md](jesse/mcp/resources/significance_test.md)
- [jesse/models/SignificanceTestSession.py](jesse/models/SignificanceTestSession.py)
- [jesse/modes/significance_test_mode/SignificanceTestRunner.py](jesse/modes/significance_test_mode/SignificanceTestRunner.py)
- [jesse/modes/significance_test_mode/__init__.py](jesse/modes/significance_test_mode/__init__.py)
- [jesse/research/__init__.py](jesse/research/__init__.py)
- [jesse/research/ml.py](jesse/research/ml.py)
- [jesse/research/monte_carlo/__init__.py](jesse/research/monte_carlo/__init__.py)
- [jesse/research/monte_carlo/monte_carlo_candles.py](jesse/research/monte_carlo/monte_carlo_candles.py)
- [jesse/research/monte_carlo/monte_carlo_trades.py](jesse/research/monte_carlo/monte_carlo_trades.py)
- [jesse/research/rule_significance_testing/__init__.py](jesse/research/rule_significance_testing/__init__.py)
- [jesse/research/rule_significance_testing/bootstrap.py](jesse/research/rule_significance_testing/bootstrap.py)
- [jesse/research/rule_significance_testing/common.py](jesse/research/rule_significance_testing/common.py)
- [jesse/research/rule_significance_testing/plots.py](jesse/research/rule_significance_testing/plots.py)
- [jesse/research/rule_significance_testing/rule_significance.py](jesse/research/rule_significance_testing/rule_significance.py)
- [jesse/research/rule_significance_testing/simulator.py](jesse/research/rule_significance_testing/simulator.py)

</details>



This page documents Jesse's advanced statistical analysis capabilities, primarily focused on Monte Carlo simulations and rule significance testing. These tools help assess whether a strategy's performance is statistically significant or could be attributed to chance, and how sensitive the strategy is to variations in trade timing or market conditions.

---

## Monte Carlo Simulation Overview

Jesse provides two distinct Monte Carlo simulation methods for strategy validation:

| Simulation Type | Purpose | Method | Key Question |
|----------------|---------|--------|--------------|
| **Trade-Order Shuffle** | Tests sensitivity to trade timing | Randomly reorders executed trades | Would the strategy still perform well if trades occurred in a different order? |
| **Candles Resampling** | Tests sensitivity to market conditions | Adds noise or resamples candle data | Would the strategy still work under slightly different market paths? |

Both methods run hundreds or thousands of parallel scenarios using Ray distributed computing and calculate statistical confidence intervals to determine if the original backtest results are statistically significant.

Sources: [jesse/research/monte_carlo/__init__.py:1-37](), [jesse/research/monte_carlo/monte_carlo_trades.py:130-144]()

---

## Monte Carlo Trade-Order Shuffle

### Purpose and Methodology

The trade-order shuffle Monte Carlo tests whether a strategy's performance is sensitive to the temporal order of trades. It takes the trades from an original backtest and randomly shuffles their sequence while maintaining their individual PNL values, then reconstructs the equity curve.

**Key Principle**: If a strategy's performance metrics (Sharpe, max drawdown, etc.) remain consistent across thousands of randomly shuffled trade orders, it suggests the strategy has genuine edge rather than being dependent on lucky trade timing.

```mermaid
graph TB
    Original["Original Backtest<br/>Executed Strategy"]
    ExtractTrades["Extract Completed Trades<br/>List of {PNL, entry, exit...}"]
    Scenario1["Scenario 1<br/>Shuffle trades randomly<br/>(seed=42+0)"]
    Scenario2["Scenario 2<br/>Shuffle trades randomly<br/>(seed=42+1)"]
    ScenarioN["Scenario N<br/>Shuffle trades randomly<br/>(seed=42+N)"]
    
    Reconstruct1["Reconstruct Equity Curve<br/>Distribute trades over time"]
    Reconstruct2["Reconstruct Equity Curve<br/>Distribute trades over time"]
    ReconstructN["Reconstruct Equity Curve<br/>Distribute trades over time"]
    
    Metrics1["Calculate Metrics<br/>{total_return, max_drawdown,<br/>sharpe_ratio, calmar_ratio}"]
    Metrics2["Calculate Metrics<br/>{total_return, max_drawdown,<br/>sharpe_ratio, calmar_ratio}"]
    MetricsN["Calculate Metrics<br/>{total_return, max_drawdown,<br/>sharpe_ratio, calmar_ratio}"]
    
    Confidence["Confidence Interval Analysis<br/>Percentiles: 5th, 25th, 50th, 75th, 95th<br/>p-value calculation<br/>Statistical significance test"]
    
    Original --> ExtractTrades
    ExtractTrades --> Scenario1
    ExtractTrades --> Scenario2
    ExtractTrades --> ScenarioN
    
    Scenario1 --> Reconstruct1
    Scenario2 --> Reconstruct2
    ScenarioN --> ReconstructN
    
    Reconstruct1 --> Metrics1
    Reconstruct2 --> Metrics2
    ReconstructN --> MetricsN
    
    Metrics1 --> Confidence
    Metrics2 --> Confidence
    MetricsN --> Confidence
```

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:96-127](), [jesse/research/monte_carlo/monte_carlo_trades.py:175-205]()

### Core Functions

#### `monte_carlo_trades()`
Main entry point for trade-order shuffle Monte Carlo simulations. It initializes Ray and dispatches parallel scenario runs.

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:130-173]()

#### `_ray_run_scenario_monte_carlo()`
Ray remote function that executes a single trade-shuffle scenario. It uses `random.shuffle()` on the trade list and calls `_reconstruct_equity_curve_from_trades()`.

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:96-127]()

---

## Rule Significance Testing

Rule Significance Testing evaluates whether a strategy's predictive power (entry signals) is statistically superior to random chance. Unlike Monte Carlo which shuffles completed trades, this mode tests the raw signals produced by the strategy's `should_long()` and `should_short()` methods.

### Process Flow

```mermaid
graph TD
    ST_Controller["significance_test_controller.py"]
    ST_Mode["significance_test_mode/run()"]
    ST_Runner["SignificanceTestRunner"]
    Research_ST["rule_significance_test()"]
    
    Phase1["Phase 1: Signal Collection<br/>run_signal_only_backtest()"]
    Phase2["Phase 2: Bootstrap Simulation<br/>run_bootstrap_test()"]
    
    ST_Controller -- "Add Task" --> ST_Mode
    ST_Mode -- "Execute" --> ST_Runner
    ST_Runner -- "Call" --> Research_ST
    Research_ST --> Phase1
    Research_ST --> Phase2
    Phase2 -- "Plot" --> PlotST["plot_significance_test()"]
```

Sources: [jesse/research/rule_significance_testing/rule_significance.py:40-52](), [jesse/modes/significance_test_mode/SignificanceTestRunner.py:18-57]()

### Methodology
1.  **Signal Collection**: A sequential backtest is run where no orders are placed. Instead, the strategy's entry signals (+1, -1, 0) are recorded at every bar.
2.  **Detrending**: The market's mean log-return is subtracted from the actual log-returns to ensure the test measures the rule's edge, not just market trend.
3.  **Bootstrap Resampling**: The detrended returns are zero-centered (enforcing the null hypothesis $H_0$ that the rule has no edge) and resampled with replacement $N$ times to build a sampling distribution.
4.  **P-Value**: Calculated as the fraction of simulated means that are greater than or equal to the observed mean of the rule.

Sources: [jesse/research/rule_significance_testing/rule_significance.py:1-23](), [jesse/research/rule_significance_testing/bootstrap.py:1-14]()

### Visualizing Significance
The `plot_significance_test()` function generates a histogram of simulated means. The "rejection region" is shaded to visualize the p-value.

Sources: [jesse/research/rule_significance_testing/plots.py:57-82]()

---

## Machine Learning Utilities

Jesse provides a research API for gathering training data and training models directly from strategy executions.

### `gather_ml_data()`
Runs a backtest and collects features and labels recorded by the strategy using `record_features()` and `record_label()`. The data is typically exported to a CSV file in the strategy's `ml_data` directory.

Sources: [jesse/research/ml.py:52-95]()

### `train_model()`
Accepts data collected from a strategy and trains a scikit-learn compatible estimator. It supports three tasks:
*   `binary`: Classification (e.g., will price go up?).
*   `multiclass`: Multiple states (e.g., Triple Barrier Method labels).
*   `regression`: Continuous values (e.g., expected return).

Sources: [jesse/research/ml.py:141-190]()

---

## Data Structures and Models

### `SignificanceTestSession`
A database model that persists the state and results of significance tests, including the path to the generated chart and the strategy code used.

| Field | Description |
|-------|-------------|
| `id` | Unique UUID for the session |
| `status` | `running`, `finished`, `stopped`, `draft` |
| `results` | JSON string containing observed mean, p-value, etc. |
| `chart_path` | Path to the generated Matplotlib PNG |

Sources: [jesse/models/SignificanceTestSession.py:11-25]()

### `MonteCarloTradesReturn`
The typed dictionary structure returned by the trades Monte Carlo simulation.

```python
class MonteCarloTradesReturn(TypedDict):
    original: Dict[str, Any]
    scenarios: List[MonteCarloTradeScenarioResult]
    confidence_analysis: ConfidenceAnalysis
    num_scenarios: int
    total_requested: int
```

Sources: [jesse/research/monte_carlo/monte_carlo_trades.py:88-94]()

---

## System Integration

The `SignificanceTestRunner` integrates with Jesse's process management and Redis pub/sub system to provide real-time updates to the dashboard.

```mermaid
graph LR
    subgraph "Process Space"
        Runner["SignificanceTestRunner"]
        TimeLoop["Timeloop (Termination Check)"]
    end
    
    subgraph "Communication"
        Redis["Redis sync_publish()"]
    end
    
    subgraph "Persistence"
        DB["SignificanceTestSession Model"]
    end
    
    Runner -- "Progress" --> Redis
    Runner -- "Final Result" --> DB
    TimeLoop -- "Check Active" --> Redis
```

Sources: [jesse/modes/significance_test_mode/SignificanceTestRunner.py:44-57](), [jesse/modes/significance_test_mode/SignificanceTestRunner.py:119-141]()

---

# Page: Charts, Visualization, and Export

# Charts, Visualization, and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/backtest_controller.py](jesse/controllers/backtest_controller.py)
- [jesse/controllers/optimization_controller.py](jesse/controllers/optimization_controller.py)
- [jesse/models/BacktestSession.py](jesse/models/BacktestSession.py)
- [jesse/models/LiveSession.py](jesse/models/LiveSession.py)
- [jesse/models/OptimizationSession.py](jesse/models/OptimizationSession.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/repositories/live_session_repository.py](jesse/repositories/live_session_repository.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/file.py](jesse/services/file.py)
- [jesse/services/tradingview.py](jesse/services/tradingview.py)
- [jesse/services/transformers.py](jesse/services/transformers.py)
- [tests/test_chart_data_serialization.py](tests/test_chart_data_serialization.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



## Purpose and Scope

This document describes the chart generation, visualization, and data export systems within Jesse. It covers equity curve generation, benchmark comparison, chart data formatting, and export to multiple formats including JSON, CSV, and TradingView Pine Script. The system provides both visual PNG reports for automated analysis and structured data for frontend dashboard rendering.

## Overview

Jesse's visualization system generates time-series charts from backtest results. The primary chart type is the **equity curve**, which displays portfolio balance over time. The system supports multiple equity curves simultaneously for benchmark comparison and generates specialized diagnostic charts such as drawdown and monthly heatmaps.

**Key Components:**

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `charts.py` | [jesse/services/charts.py:1-215]() | Core service for Matplotlib PNG generation and JSON data structures. |
| `file.py` | [jesse/services/file.py:13-61]() | Manages file system operations for CSV, JSON, and log exports. |
| `tradingview.py` | [jesse/services/tradingview.py:7-31]() | Generates TradingView Pine Editor compatible strategy logs. |
| `backtest_controller.py` | [jesse/controllers/backtest_controller.py:64-89]() | FastAPI endpoints for serving generated chart images. |

Sources: [jesse/services/charts.py:1-20](), [jesse/services/file.py:13-19](), [jesse/services/tradingview.py:7-13]()

## Chart Generation Architecture

```mermaid
graph TB
    subgraph "Execution Layer"
        BacktestMode["backtest_mode.py"]
        Simulator["simulator()"]
    end
    
    subgraph "Data Storage"
        StoreApp["store.app.daily_balance"]
        StoreClosed["store.closed_trades"]
    end
    
    subgraph "Visualization Service - charts.py"
        PlotBacktest["_plot_backtest_charts()"]
        EquityCurveJSON["equity_curve()"]
        ThemeConfig["_THEMES"]
    end
    
    subgraph "Output Formats"
        PNGFiles["PNG Images (storage/backtest-charts/)"]
        JSONData["JSON Data Structures"]
        PineScript["Pine Script (storage/trading-view-pine-editor/)"]
    end
    
    Simulator --> StoreApp
    Simulator --> StoreClosed
    BacktestMode --> PlotBacktest
    BacktestMode --> EquityCurveJSON
    
    PlotBacktest --> PNGFiles
    EquityCurveJSON --> JSONData
    BacktestMode --> PineScript
    
    style BacktestMode fill:#f9f9f9
    style PlotBacktest fill:#f9f9f9
    style PNGFiles fill:#f9f9f9
```

**Diagram: Visualization Data Flow**

The visualization pipeline begins during backtest simulation where `daily_balance` is recorded. Upon completion, `backtest_mode.py` invokes the `charts` service to generate either raw JSON data for the dashboard or static PNG images for reports.

Sources: [jesse/modes/backtest_mode.py:158-170](), [jesse/services/charts.py:170-185]()

## Backtest Image Generation

Jesse uses Matplotlib with the `Agg` backend to generate high-quality PNG charts for backtest analysis. These are typically stored in `storage/backtest-charts/`.

### Supported Chart Types
The system generates a standard set of seven charts defined in `BACKTEST_CHART_NAMES`:
- `equity_curve`: Absolute portfolio value over time.
- `cumulative_returns`: Percentage returns.
- `drawdown`: Peak-to-trough decline percentage.
- `underwater`: Visualization of time spent in drawdown.
- `monthly_heatmap`: Grid of returns by year and month.
- `monthly_distribution`: Histogram of monthly performance.
- `trade_pnl`: Distribution of individual trade profits/losses.

Sources: [jesse/services/charts.py:17-18](), [jesse/controllers/backtest_controller.py:61]()

### Theming System
Jesse supports 'light' and 'dark' themes for generated images, controlled by the `_THEMES` dictionary. This ensures consistency with the Web Dashboard's UI.

| Theme Attribute | Description |
|-----------------|-------------|
| `fig_facecolor` | Background color of the entire figure. |
| `portfolio_line`| Color used for the strategy equity curve (Default: `#818CF8`). |
| `positive_bar`  | Color for profitable months/trades (Default: `#22c55e`). |
| `negative_bar`  | Color for losing months/trades (Default: `tomato` / `#ef4444`). |

Sources: [jesse/services/charts.py:20-61]()

### Implementation Detail: `_plot_backtest_charts`
This function is responsible for the heavy lifting of image generation. It creates separate Matplotlib figures, applies the theme via `_apply_chart_theme`, and saves them to the file system.

```python
def _plot_backtest_charts(session_id: str, charts_folder: str, theme: str = 'light', benchmark: bool = False) -> None:
    t = _THEMES.get(theme, _THEMES['light'])
    os.makedirs(charts_folder, exist_ok=True)
    # ... logic for each chart type ...
    fig.savefig(os.path.join(charts_folder, f'{session_id}_equity_curve.png'))
```

Sources: [jesse/services/charts.py:170-196]()

## Export System

Jesse provides three primary export formats for backtest results: JSON, CSV, and TradingView Pine Script.

### JSON and CSV Export
The `store_logs` function in `jesse/services/file.py` handles the serialization of trade data. It iterates through `store.closed_trades.trades` and converts each trade to a dictionary using `t.to_json`.

- **JSON**: Saves the full `trades_json` object including timeframes and nested order data [jesse/services/file.py:27-38]().
- **CSV**: Flattens the trade objects into rows. The keys of the first trade are used as CSV headers [jesse/services/file.py:45-59]().

### TradingView Integration
The `tradingview_logs` function generates Pine Script code that allows users to overlay Jesse's backtest trades directly onto TradingView charts.

```python
def tradingview_logs(study_name: str) -> str:
    # ... setup strategy header ...
    for i, t in enumerate(store.closed_trades.trades[::-1][:]):
        for j, o in enumerate(t.orders):
            # Logic to handle orders that don't land exactly on candle close
            if j == len(t.orders) - 1:
                tv_text += f'strategy.close("{i}", when = {when})\n'
            else:
                tv_text += f'strategy.order("{i}", {1 if t.type == "long" else 0}, {abs(o.qty)}, {o.price}, when = {when})\n'
```

Sources: [jesse/services/tradingview.py:7-24]()

## Data Sanitization for Visualization

A critical part of the visualization pipeline is ensuring data is JSON-compliant before sending it to the frontend. Strategies may produce `NaN` or `Infinity` values (e.g., during indicator warmup or division by zero), which are not valid in standard JSON.

### Sanitization Logic
The system uses helper functions to clean data before it reaches the API controllers:
- `jh.clean_nan_values()`: Replaces `NaN` with `None` (JSON `null`).
- `jh.clean_infinite_values()`: Replaces `inf` and `-inf` with `None`.

These are applied in the `backtest_session_by_id` controller to prevent serialization errors [jesse/controllers/backtest_controller.py:183-184]().

Sources: [tests/test_chart_data_serialization.py:49-70]()

## API and Resource Access

Charts and logs are exposed via the FastAPI backend to be consumed by the dashboard or external tools.

```mermaid
graph LR
    subgraph "API Endpoints"
        ChartsImg["/backtest/sessions/{id}/charts-image"]
        DownloadLog["/backtest/download-log/{id}"]
        GetLogs["/backtest/logs/{id}"]
    end
    
    subgraph "Storage Layer"
        PNGStorage["storage/backtest-charts/*.png"]
        LogStorage["storage/logs/backtest-mode/*.txt"]
    end
    
    ChartsImg --> PNGStorage
    DownloadLog --> LogStorage
    GetLogs --> LogStorage
```

**Diagram: Visualization Resource Access**

### Serving Images
The `get_charts_image` endpoint serves the PNG files generated by the `charts` service. It validates the requested chart name against the allowed list before returning a `FileResponse` [jesse/controllers/backtest_controller.py:64-88]().

### Log Retrieval
Logs can be retrieved either as a direct file download (`download_backtest_log_handler`) or as raw text content for display in the dashboard UI (`get_logs`) [jesse/controllers/backtest_controller.py:107-138]().

Sources: [jesse/controllers/backtest_controller.py:64-138]()

---

# Page: Web Dashboard and API

# Web Dashboard and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/__init__.py](jesse/__init__.py)
- [jesse/controllers/file_controller.py](jesse/controllers/file_controller.py)
- [jesse/controllers/notification_controller.py](jesse/controllers/notification_controller.py)
- [jesse/controllers/system_controller.py](jesse/controllers/system_controller.py)
- [jesse/modes/data_provider.py](jesse/modes/data_provider.py)
- [jesse/services/web.py](jesse/services/web.py)
- [jesse/static/_nuxt/-GAgPltI.js](jesse/static/_nuxt/-GAgPltI.js)
- [jesse/static/_nuxt/2Hw4931b.js](jesse/static/_nuxt/2Hw4931b.js)
- [jesse/static/_nuxt/4Mf7C0D3.js](jesse/static/_nuxt/4Mf7C0D3.js)
- [jesse/static/_nuxt/4OucEjoo.js](jesse/static/_nuxt/4OucEjoo.js)
- [jesse/static/_nuxt/5zVuxQ1w.js](jesse/static/_nuxt/5zVuxQ1w.js)
- [jesse/static/_nuxt/B-LnxVnd.js](jesse/static/_nuxt/B-LnxVnd.js)
- [jesse/static/_nuxt/B39W0dQi.js](jesse/static/_nuxt/B39W0dQi.js)
- [jesse/static/_nuxt/B3S91Nkh.js](jesse/static/_nuxt/B3S91Nkh.js)
- [jesse/static/_nuxt/B5HUNpoA.js](jesse/static/_nuxt/B5HUNpoA.js)

</details>



The Jesse trading framework provides a comprehensive web interface and REST API for interacting with the system. This document details the high-level architecture, the organization of API endpoints, and the real-time communication mechanisms. The web dashboard enables users to manage strategies, execute backtests, perform optimizations, and monitor live trades through a modern graphical interface.

## System Architecture

The Jesse web system is built on a decoupled architecture consisting of a **FastAPI** backend and a **Nuxt.js** frontend. The backend acts as a coordinator, managing long-running worker processes and providing a unified interface to the database and Redis-based real-time messaging.

### API and Process Coordination

```mermaid
graph TD
    subgraph "Frontend Space"
        Browser["Web Browser (Nuxt.js)"]
    end

    subgraph "API & Controller Space"
        fastapi_app["fastapi_app (FastAPI)"]
        auth["auth.py (Auth Service)"]
        Controllers["Controllers (Backtest, Live, etc.)"]
    end

    subgraph "Execution Space"
        PM["process_manager.py"]
        Worker["Worker Processes (Backtest/Live)"]
    end

    subgraph "Persistence & Messaging"
        DB[("PostgreSQL (database)")]
        Redis["Redis (Pub/Sub)"]
    end

    Browser -- "HTTP REST" --> fastapi_app
    Browser -- "WebSockets" --> Controllers
    fastapi_app -- "Validate" --> auth
    Controllers -- "Start/Stop" --> PM
    PM -- "Spawn" --> Worker
    Worker -- "Persist Results" --> DB
    Worker -- "Stream Progress" --> Redis
    Redis -- "Forward" --> Controllers
    Controllers -- "Push" --> Browser
```

Sources: [jesse/services/web.py:8-20](), [jesse/__init__.py:6-10](), [jesse/__init__.py:63-80](), [jesse/controllers/system_controller.py:10-12]()

## Frontend Architecture

The web dashboard is a Single Page Application (SPA) built with **Nuxt.js**. It is pre-compiled into static assets located in the `jesse/static` directory and served by FastAPI. The frontend features a responsive design, multi-theme support (light/dark modes), and integrated editors like Monaco for strategy development.

For details, see [Frontend Architecture](#9.1).

### Static Asset Serving
The dashboard is mounted at the root URL of the FastAPI application.
```python
# jesse/__init__.py
fastapi_app.mount("/", StaticFiles(directory=f"{JESSE_DIR}/static"), name="static")
```
Sources: [jesse/__init__.py:31-33](), [jesse/__init__.py:93-93]()

## API Endpoints and Controllers

Jesse organizes its API into functional controllers, each handling a specific domain of the framework. These controllers use **Pydantic** models to validate incoming JSON requests and return structured responses.

### Key Controller Domains

| Controller | Purpose | Key Code Entity |
|------------|---------|-----------------|
| **Backtest** | Execute and manage backtesting sessions | `backtest_router` |
| **Optimization** | Hyperparameter search management | `optimization_router` |
| **Strategy** | CRUD operations for strategy files | `strategy_router` |
| **Candles** | Data import and candle management | `candles_router` |
| **System** | CPU/RAM stats and general info | `system_router` |
| **Auth** | Password verification and token generation | `auth_router` |

For details, see [API Endpoints and Controllers](#9.2).

### Request Validation
The API uses strict typing for all incoming payloads to ensure system stability.
```python
class BacktestRequestJson(BaseModel):
    id: str
    exchange: str
    routes: List[Dict[str, str]]
    # ... other fields
```
Sources: [jesse/services/web.py:23-38](), [jesse/__init__.py:43-60]()

## WebSocket and Real-time Communication

Because trading operations like backtesting and live trading are long-running, Jesse uses WebSockets to stream real-time updates. This prevents the browser from timing out on standard HTTP requests and provides a highly responsive UI.

### Real-time Data Flow

```mermaid
graph LR
    subgraph "Backend Entities"
        Worker["Worker Process"]
        Redis["Redis Channel"]
        WSC["websocket_controller.py"]
    end

    subgraph "Frontend Entities"
        WS_Client["WebSocket Client"]
        Store["Nuxt Store"]
    end

    Worker -- "jh.publish_to_redis()" --> Redis
    Redis -- "Subscription" --> WSC
    WSC -- "JSON Message" --> WS_Client
    WS_Client -- "Update State" --> Store
```

For details, see [WebSocket and Real-time Communication](#9.3).

Sources: [jesse/controllers/websocket_controller.py:1-20](), [jesse/services/web.py:68-70]()

## System Information and Monitoring

The API provides endpoints to monitor the health of the Jesse instance, including hardware utilization and worker activity. This is primarily handled by the `system_controller.py`.

### Monitoring Metrics
- **CPU/RAM:** logical core count and percentage usage via `psutil`.
- **Worker Status:** List of active subprocesses managed by the `process_manager`.
- **User Activity:** Historical counts of backtests, optimizations, and live sessions.

Sources: [jesse/controllers/system_controller.py:122-147](), [jesse/controllers/system_controller.py:150-187]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/__init__.py](jesse/__init__.py)
- [jesse/controllers/file_controller.py](jesse/controllers/file_controller.py)
- [jesse/controllers/notification_controller.py](jesse/controllers/notification_controller.py)
- [jesse/controllers/system_controller.py](jesse/controllers/system_controller.py)
- [jesse/modes/data_provider.py](jesse/modes/data_provider.py)
- [jesse/services/web.py](jesse/services/web.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/_nuxt/-GAgPltI.js](jesse/static/_nuxt/-GAgPltI.js)
- [jesse/static/_nuxt/2Hw4931b.js](jesse/static/_nuxt/2Hw4931b.js)
- [jesse/static/_nuxt/4Mf7C0D3.js](jesse/static/_nuxt/4Mf7C0D3.js)
- [jesse/static/_nuxt/4OucEjoo.js](jesse/static/_nuxt/4OucEjoo.js)
- [jesse/static/_nuxt/5zVuxQ1w.js](jesse/static/_nuxt/5zVuxQ1w.js)
- [jesse/static/_nuxt/B-LnxVnd.js](jesse/static/_nuxt/B-LnxVnd.js)
- [jesse/static/_nuxt/B39W0dQi.js](jesse/static/_nuxt/B39W0dQi.js)
- [jesse/static/_nuxt/B3S91Nkh.js](jesse/static/_nuxt/B3S91Nkh.js)
- [jesse/static/_nuxt/B5HUNpoA.js](jesse/static/_nuxt/B5HUNpoA.js)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the frontend architecture of Jesse's web dashboard, a Nuxt.js-based Single Page Application (SPA) that provides a modern web interface for managing trading strategies, running backtests, and monitoring live trading. The frontend is pre-built as static HTML/JavaScript/CSS and served by FastAPI from the `jesse/static/` directory [jesse/__init__.py:31-33]().

For information about the backend API endpoints that the frontend consumes, see [API Endpoints and Controllers](9.2). For details on WebSocket-based real-time communication, see [WebSocket and Real-time Communication](9.3).

---

## Framework and Technology Stack

Jesse's frontend is built using **Nuxt.js**, a Vue.js meta-framework that provides:

- **Server-Side Rendering (SSR)** and Static Site Generation (SSG) capabilities.
- **File-based routing** for automatic route creation.
- **Build optimization** including code splitting and tree shaking.

The application uses **Static Site Generation** mode, meaning the entire application is pre-rendered to static HTML files during the build process. The generated files are placed in `jesse/static/` and served directly by the FastAPI application using `StaticFiles` [jesse/__init__.py:93]().

**Key Technologies:**

| Technology | Purpose |
|------------|---------|
| Nuxt.js 3.x | Vue.js meta-framework |
| Vue.js 3.x | Reactive UI framework |
| Vite | Build tool and dev server |
| FastAPI | Backend server serving static assets [jesse/__init__.py:6]() |
| Pydantic | Data validation for API requests [jesse/services/web.py:5]() |

**Sources:** [jesse/static/index.html:1-4](), [jesse/__init__.py:91-93](), [jesse/services/web.py:8-20]()

---

## Build Output Structure

The build process generates HTML entry points and a directory of optimized assets. The static directory is mounted at the root of the FastAPI application [jesse/__init__.py:93]().

```mermaid
graph TB
    subgraph "FastAPI Server [fastapi_app]"
        IndexRoute["GET / [index]"]
        StaticMount["StaticFiles Mount [/]"]
    end
    
    subgraph "jesse/static/ Directory"
        Index["index.html<br/>(Main entry)"]
        Page200["200.html<br/>(SPA fallback)"]
        Page404["404.html<br/>(404 fallback)"]
        NuxtDir["_nuxt/<br/>(Asset directory)"]
    end
    
    subgraph "_nuxt/ Assets"
        EntryCSS["entry.DZ1VJD8l.css<br/>(Main stylesheet)"]
        EntryJS["B5HUNpoA.js<br/>(Main JS bundle)"]
        Chunks["JS chunks<br/>(e.g., BzdBqhZe.js)"]
        Images["Images<br/>(logo-light.CS4l4ePq.png)"]
    end
    
    IndexRoute --> Index
    StaticMount --> NuxtDir
    NuxtDir --> EntryCSS
    NuxtDir --> EntryJS
    NuxtDir --> Chunks
    NuxtDir --> Images
```

**HTML Entry Points:**

- **`index.html`**: Primary entry point served at `/` [jesse/__init__.py:31-33]().
- **`200.html`**: Fallback for SPA routing [jesse/static/200.html:1]().
- **`404.html`**: Error page for missing routes [jesse/static/404.html:1]().

**Sources:** [jesse/__init__.py:31-33](), [jesse/__init__.py:93](), [jesse/static/index.html:1-4](), [jesse/static/200.html:1-4](), [jesse/static/404.html:1-4]()

---

## Asset Loading Strategy

The frontend employs an optimized asset loading strategy using HTML link preloading hints to minimize perceived load time:

### Asset Loading Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as index.html
    participant CSS as entry.DZ1VJD8l.css
    participant MainJS as B5HUNpoA.js
    participant Chunks as _nuxt/*.js
    
    Browser->>HTML: Request /
    HTML-->>Browser: Return HTML + Preload Links
    
    Note over Browser: Parse <head>
    
    par Load Critical Assets
        Browser->>CSS: link rel='stylesheet'
        Browser->>MainJS: link rel='modulepreload'
    end
    
    Note over Browser: Execute Inline Color Script
    
    par Prefetch Background Assets
        Browser->>Chunks: link rel='prefetch'
    end
    
    CSS-->>Browser: Styles Applied
    MainJS-->>Browser: Vue Application Hydrates
```

### Loading Techniques

**Critical Assets (Immediate Load):**
- `<link rel="stylesheet">` at [jesse/static/index.html:3]() - Blocks rendering until CSS loads.
- `<link rel="modulepreload">` at [jesse/static/index.html:4]() - Preloads main JS bundle with high priority.
- Inline `<script>` for color mode at [jesse/static/index.html:98]() - Executes immediately to prevent flash.

**Prefetched Assets (Background Load):**
- `<link rel="prefetch" as="script">` for numerous JavaScript chunks at [jesse/static/index.html:7-93]().
- `<link rel="prefetch" as="image">` for logos at [jesse/static/index.html:5-6]().
- `<link rel="prefetch" as="style">` for error page styles at [jesse/static/index.html:94,96]().

**Sources:** [jesse/static/index.html:3-98]()

---

## Color Mode Management

Jesse implements a dark/light mode system that executes before the main application loads to prevent "flash of unstyled content" (FOUC).

### Color Mode Flow

```mermaid
graph TB
    PageLoad["Page Load"]
    InlineScript["Inline Script Executes [jesse/static/index.html:98]"]
    CheckStorage["Check localStorage ['nuxt-color-mode']"]
    
    HasPref{"Has Preference?"}
    IsSystem{"Preference = 'system'?"}
    DetectSystem["Detect prefers-color-scheme"]
    UsePref["Use Stored Preference"]
    
    ApplyClass["Add class to html tag ['dark' or 'light']"]
    ExposeAPI["Set window.__NUXT_COLOR_MODE__"]
    
    PageLoad --> InlineScript
    InlineScript --> CheckStorage
    CheckStorage --> HasPref
    
    HasPref -->|No| IsSystem
    HasPref -->|Yes| IsSystem
    IsSystem -->|Yes| DetectSystem
    IsSystem -->|No| UsePref
    DetectSystem --> ApplyClass
    UsePref --> ApplyClass
    
    ApplyClass --> ExposeAPI
```

### Implementation Details

**Storage Key:** `nuxt-color-mode` in `localStorage` [jesse/static/index.html:98]().

**Supported Values:**
- `"dark"` - Force dark mode.
- `"light"` - Force light mode.
- `"system"` - Follow OS/browser preference.

The script adds either `"dark"` or `"light"` class to `document.documentElement` (`<html>` tag), allowing CSS rules to react immediately [jesse/static/index.html:98]().

**Sources:** [jesse/static/index.html:98]()

---

## Data Flow: Frontend to API

The frontend interacts with the backend via Pydantic-validated JSON payloads. Controllers in the backend receive these requests to perform trading operations.

```mermaid
graph LR
    subgraph "Frontend [Vue/Nuxt]"
        UI["User Interface"]
        Request["JSON Payload"]
    end
    
    subgraph "Backend [FastAPI Controllers]"
        BT_Ctrl["backtest_router"]
        OPT_Ctrl["optimization_router"]
        LIVE_Ctrl["live_router"]
    end
    
    subgraph "Data Models [jesse/services/web.py]"
        BT_Model["BacktestRequestJson"]
        OPT_Model["OptimizationRequestJson"]
        LIVE_Model["LiveRequestJson"]
    end
    
    UI --> Request
    Request --> BT_Model
    Request --> OPT_Model
    Request --> LIVE_Model
    
    BT_Model --> BT_Ctrl
    OPT_Model --> OPT_Ctrl
    LIVE_Model --> LIVE_Ctrl
```

### Key Request Schemas

The frontend sends structured data defined in `jesse/services/web.py`:

- **BacktestRequestJson**: Includes exchange, routes, and date ranges [jesse/services/web.py:23-38]().
- **OptimizationRequestJson**: Includes training/testing dates and CPU core counts [jesse/services/web.py:41-55]().
- **LiveRequestJson**: Includes API keys and paper trading mode toggle [jesse/services/web.py:72-81]().

**Sources:** [jesse/services/web.py:23-81](), [jesse/__init__.py:63-80]()

---

## Backend Asset Serving

The FastAPI application acts as the web server for the pre-built Nuxt application.

### Configuration and Mounting

1. **Root Redirect**: The root URL `/` is explicitly routed to serve `index.html` [jesse/__init__.py:31-33]().
2. **Static Mounting**: The entire `static` directory is mounted at `/` using `StaticFiles` [jesse/__init__.py:93]().
3. **CORS Middleware**: The application allows cross-origin requests from all origins `*` to facilitate local development and API access [jesse/services/web.py:10-20]().

### System Information Endpoint

The frontend retrieves system status (CPU, RAM, version) via the `system_info` endpoint in `system_controller.py` [jesse/controllers/system_controller.py:122-147](). This allows the dashboard to display real-time resource usage of the machine running Jesse.

**Sources:** [jesse/__init__.py:31-33](), [jesse/__init__.py:93](), [jesse/services/web.py:10-20](), [jesse/controllers/system_controller.py:122-147]()

---

## Asset Build and Hashing

Jesse uses content-based hashing for all assets to enable aggressive caching and automatic cache invalidation.

| Asset Type | Example Filename | File Path Reference |
|------------|------------------|---------------------|
| Main JS Bundle | `B5HUNpoA.js` | [jesse/static/index.html:4]() |
| CSS Entry | `entry.DZ1VJD8l.css` | [jesse/static/index.html:3]() |
| Logo (Light) | `logo-light.CS4l4ePq.png` | [jesse/static/index.html:5]() |
| Logo (Dark) | `logo-dark.tKoQPl1k.svg` | [jesse/static/index.html:6]() |

**Sources:** [jesse/static/index.html:3-6]()

---

# Page: API Endpoints and Controllers

# API Endpoints and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/__init__.py](jesse/__init__.py)
- [jesse/controllers/__init__.py](jesse/controllers/__init__.py)
- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/backtest_controller.py](jesse/controllers/backtest_controller.py)
- [jesse/controllers/exchange_controller.py](jesse/controllers/exchange_controller.py)
- [jesse/controllers/file_controller.py](jesse/controllers/file_controller.py)
- [jesse/controllers/notification_controller.py](jesse/controllers/notification_controller.py)
- [jesse/controllers/optimization_controller.py](jesse/controllers/optimization_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/controllers/system_controller.py](jesse/controllers/system_controller.py)
- [jesse/models/BacktestSession.py](jesse/models/BacktestSession.py)
- [jesse/models/LiveSession.py](jesse/models/LiveSession.py)
- [jesse/models/OptimizationSession.py](jesse/models/OptimizationSession.py)
- [jesse/modes/data_provider.py](jesse/modes/data_provider.py)
- [jesse/repositories/live_session_repository.py](jesse/repositories/live_session_repository.py)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/services/transformers.py](jesse/services/transformers.py)
- [jesse/services/web.py](jesse/services/web.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [tests/test_chart_data_serialization.py](tests/test_chart_data_serialization.py)

</details>



This document covers the Jesse REST API architecture, including the FastAPI application setup, authentication system, and the domain-specific controllers that manage trading operations. The API serves as the primary interface for the web dashboard, coordinating strategy execution, historical data management, and performance analysis.

---

## FastAPI Application Setup

The FastAPI application is initialized as a singleton and configured with CORS middleware to allow cross-origin requests from the Nuxt.js dashboard.

### Application Initialization

The application instance is created in `jesse/services/web.py` and routers are included in the package entry point.

```mermaid
graph TB
    subgraph "jesse/services/web.py"
        FastAPIApp["fastapi_app = FastAPI()"]
        CORSMiddleware["CORSMiddleware<br/>allow_origins: *"]
        Models["Pydantic BaseModels<br/>BacktestRequestJson<br/>OptimizationRequestJson<br/>etc."]
    end
    
    subgraph "jesse/__init__.py"
        ImportApp["from jesse.services.web import fastapi_app"]
        RegisterRouters["fastapi_app.include_router()<br/>optimization_router<br/>backtest_router<br/>strategy_router<br/>etc."]
        MountStatic["fastapi_app.mount('/', StaticFiles)"]
    end
    
    FastAPIApp --> CORSMiddleware
    ImportApp --> RegisterRouters
    RegisterRouters --> MountStatic
```

**Sources:** [jesse/services/web.py:8-20](), [jesse/__init__.py:6-81]()

### Request Validation Models

Jesse utilizes Pydantic `BaseModel` classes to enforce strict typing on incoming JSON payloads.

| Model Class | Key Fields | Purpose |
|-------------|------------|---------|
| `BacktestRequestJson` | `id`, `exchange`, `routes`, `start_date`, `finish_date` | Parameters for starting a backtest session. |
| `OptimizationRequestJson` | `exchange`, `optimal_total`, `cpu_cores`, `training_start_date` | Parameters for hyperparameter search. |
| `SaveStrategyRequestJson` | `name`, `content` | Strategy source code persistence. |
| `StoreExchangeApiKeyRequestJson` | `exchange`, `api_key`, `api_secret` | Secure storage of exchange credentials. |

**Sources:** [jesse/services/web.py:23-257]()

---

## Authentication System

Jesse implements a token-based authentication system. The `PASSWORD` defined in the environment is hashed using SHA256 and compared against the `authorization` header provided by the client.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Dashboard"
    participant Controller as "API Controller"
    participant Auth as "jesse.services.auth"
    participant Env as "ENV_VALUES['PASSWORD']"

    Client->>Controller: Request with Header 'authorization'
    Controller->>Auth: is_valid_token(token)
    Auth->>Env: sha256(PASSWORD)
    Env-->>Auth: local_hash
    Auth-->>Controller: True / False
    alt is False
        Controller-->>Client: 401 Unauthorized
    else is True
        Controller->>Controller: Execute Logic
    end
```

**Sources:** [jesse/services/auth.py:1-46](), [jesse/controllers/strategy_controller.py:27-28]()

---

## Core Controllers

### Strategy Controller
Manages the lifecycle of trading strategies, including creation from templates, source code editing, and importing from the jesse.trade ecosystem.

*   **POST `/strategy/make`**: Generates a new strategy directory by copying `ExampleStrategy` [jesse/services/strategy_handler/__init__.py:6-36]().
*   **POST `/strategy/save`**: Persists modified strategy code to the filesystem [jesse/services/strategy_handler/__init__.py:76-92]().
*   **GET `/strategy/index`**: Proxies requests to `JESSE_API2_URL` to browse community strategies [jesse/controllers/strategy_controller.py:106-150]().

**Sources:** [jesse/controllers/strategy_controller.py:19-103](), [jesse/services/strategy_handler/__init__.py:1-184]()

### Backtest Controller
Coordinates historical simulations. It utilizes the `process_manager` to spawn independent worker processes for simulation execution.

*   **POST `/backtest`**: Initiates a backtest task via `process_manager.add_task(run_backtest, ...)` [jesse/controllers/backtest_controller.py:28-58]().
*   **GET `/backtest/sessions/{id}`**: Retrieves session results and performance metrics from the `BacktestSession` model [jesse/controllers/backtest_controller.py:167-188]().
*   **GET `/backtest/sessions/{id}/charts-image`**: Serves generated PNG charts (equity curve, drawdown, etc.) from `storage/backtest-charts` [jesse/controllers/backtest_controller.py:64-88]().

**Sources:** [jesse/controllers/backtest_controller.py:25-200](), [jesse/modes/backtest_mode.py:19-19]()

### Optimization Controller
Handles hyperparameter optimization sessions using Optuna or Ray.

*   **POST `/optimization`**: Validates routes and project state before spawning `run_optimization` [jesse/controllers/optimization_controller.py:20-68]().
*   **POST `/optimization/sessions/{id}`**: Returns detailed trial data. Uses `get_optimization_session_for_load_more` to transform database records into UI-ready JSON [jesse/controllers/optimization_controller.py:166-187]().
*   **POST `/optimization/update-state`**: Allows the frontend to persist UI state (filters, active tabs) into the `OptimizationSession.state` field [jesse/controllers/optimization_controller.py:190-201]().

**Sources:** [jesse/controllers/optimization_controller.py:17-201](), [jesse/models/OptimizationSession.py:23-51](), [jesse/services/transformers.py:97-176]()

---

## Data and File Controllers

### Candles Controller
Provides endpoints for managing historical candle data stored in the database.

*   **POST `/candles/get`**: Retrieves candles for a specific symbol/timeframe. If `generate_candles_from_1m` is enabled, it fetches 1m data and aggregates it on-the-fly using `candle_service.generate_candle_from_one_minutes` [jesse/modes/data_provider.py:18-85]().

### File Controller
Handles the export and import of sensitive data and logs.

*   **GET `/download/{mode}/{file_type}/{session_id}`**: Serves log files or CSV exports using `data_provider.download_file` [jesse/controllers/file_controller.py:12-21]().
*   **POST `/import-api-keys`**: Processes CSV text to securely store exchange credentials [jesse/controllers/file_controller.py:44-74]().

**Sources:** [jesse/modes/data_provider.py:18-181](), [jesse/controllers/file_controller.py:9-123]()

---

## Data Transformation and Persistence

Controllers rely on **Transformers** to convert complex database models into sanitized JSON dictionaries for the API.

```mermaid
graph LR
    DB["PostgreSQL / SQLite"]
    Model["OptimizationSession<br/>BacktestSession"]
    Transformer["jesse.services.transformers"]
    JSON["API JSON Response"]

    DB --> Model
    Model --> Transformer
    Transformer -->|"get_optimization_session()"| JSON
    Transformer -->|"get_backtest_session()"| JSON
```

The `transformers.py` module masks sensitive data (API keys) and handles special numeric values like `Infinity` or `NaN` which are not valid in standard JSON [jesse/services/transformers.py:18-119]().

**Sources:** [jesse/services/transformers.py:1-180](), [jesse/models/OptimizationSession.py:159-236]()

---

# Page: WebSocket and Real-time Communication

# WebSocket and Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



This page documents Jesse's WebSocket architecture for real-time communication between the backend execution modes and the frontend web dashboard. The system uses WebSocket connections combined with Redis pub/sub to broadcast execution progress, metrics, and status updates to connected clients.

For information about the web dashboard frontend, see [9.1 Frontend Architecture](). For API endpoint documentation, see [9.2 API Endpoints and Controllers]().

---

## Overview

Jesse implements a real-time communication system that allows the web dashboard to receive live updates during long-running operations like backtesting, optimization, Monte Carlo simulations, and live trading. The architecture consists of three main components:

1.  **WebSocket Server** - FastAPI WebSocket endpoint that maintains persistent connections with clients.
2.  **WebSocket Manager** (`ws_manager`) - Manages active connections and message broadcasting.
3.  **Redis Pub/Sub** - Acts as the message bus between execution processes and WebSocket connections.

This design enables multiple execution processes (running via multiprocessing) to publish updates that are broadcast to all connected dashboard clients in real-time.

**Sources:** [jesse/services/redis.py:31-48](), [jesse/services/multiprocessing.py:43-83]()

---

## WebSocket Architecture and Data Flow

The following diagram illustrates how messages flow from an execution process (like a candle import or backtest) through Redis to the connected clients.

### System Communication Diagram

```mermaid
graph TB
    subgraph "Execution Layer"
        Process["Process (jesse.services.multiprocessing.Process)"]
        Import["Import Mode (jesse.modes.import_candles_mode)"]
        Logger["Logger (jesse.services.logger)"]
    end
    
    subgraph "Messaging Layer (Redis)"
        SyncPub["sync_publish()"]
        RedisBus["Redis Pub/Sub Channel<br/>'{PORT}:channel:1'"]
    end
    
    subgraph "Communication Layer (FastAPI)"
        WSManager["ws_manager (jesse.services.ws_manager)"]
        WSEndpoint["WebSocket Endpoint (/ws)"]
    end

    subgraph "Clients"
        Dashboard["Web Dashboard"]
        MCP["MCP Server"]
    end

    Process -->|calls| SyncPub
    Import -->|calls| SyncPub
    Logger -->|calls| SyncPub
    
    SyncPub -->|JSON Publish| RedisBus
    RedisBus -->|Subscribe| WSManager
    WSManager -->|Broadcast| WSEndpoint
    WSEndpoint -->|Push| Dashboard
    WSEndpoint -->|Push| MCP
```

**Sources:** [jesse/services/redis.py:31-48](), [jesse/services/logger.py:68-70](), [jesse/services/multiprocessing.py:21-35](), [jesse/modes/import_candles_mode/__init__.py:169-172]()

---

## Redis Pub/Sub Integration

### Channel Pattern
Redis channels follow a strict naming convention to allow multiple Jesse instances to coexist on the same Redis server:
`{ENV_VALUES['APP_PORT']}:channel:1`

**Sources:** [jesse/services/redis.py:42-42]()

### Publishing Messages
The `sync_publish` function is the primary interface for sending real-time data. It wraps messages in a standard envelope containing the process ID and event name.

| Parameter | Type | Description |
|-----------|------|-------------|
| `event` | `str` | The event name (e.g., `info_log`, `progressbar`) |
| `msg` | `any` | The payload to be serialized to JSON |
| `compression` | `bool` | If True, uses Gzip + Base64 encoding |

**Sources:** [jesse/services/redis.py:31-52]()

### Implementation Details
When `sync_publish` is called, it constructs a JSON object:
```json
{
    "id": 12345,
    "event": "backtest.progressbar",
    "is_compressed": false,
    "data": { ... }
}
```
The `event` is automatically prefixed with the current `jh.app_mode()`.

**Sources:** [jesse/services/redis.py:42-47]()

---

## Real-time Progress Updates

Jesse uses Redis to track and report progress for long-running tasks. This is particularly evident in the candle import mode.

### Candle Import Progress
During a candle import, progress is persisted to Redis so it can be queried by the REST API or the MCP server, while also being published via WebSocket for the dashboard.

- **Redis Key:** `{PORT}|candle-import-progress|{client_id}`
- **TTL:** 86,400 seconds (24 hours)
- **Fields:** `current`, `estimated_remaining_seconds`, `current_date`

**Sources:** [jesse/modes/import_candles_mode/__init__.py:25-47]()

### Process Monitoring
The `is_process_active` function checks a Redis Set (`{PORT}|active-processes`) to determine if a specific `client_id` is still authorized to run. This allows the system to terminate processes immediately if a user cancels them from the dashboard.

**Sources:** [jesse/services/redis.py:73-78](), [jesse/services/multiprocessing.py:95-97]()

---

## Logging and Notifications

The `Logger` service acts as a real-time publisher for system events.

### Log Broadcasting
When `logger.info()` or `logger.error()` is called in live mode, the message is published to Redis:
- **Info Logs:** Published to the `info_log` event.
- **Error Logs:** Published to the `error_log` event.

**Sources:** [jesse/services/logger.py:68-70](), [jesse/services/logger.py:104-106]()

### External Notifications
Jesse includes a `notifier` loop that monitors a `MSG_QUEUE`. This loop runs in a separate thread and sends messages to external services like Telegram, Discord, or Slack based on the user's configuration.

```mermaid
sequenceDiagram
    participant Logger as "logger.info()"
    participant Queue as "MSG_QUEUE"
    participant Loop as "notifier.start_notifier_loop()"
    participant Driver as "Notification Driver"

    Logger->>Queue: append({'type': 'info', 'content': msg})
    loop Every 0.5 Seconds
        Loop->>Queue: pop(0)
        Loop->>Driver: _telegram() / _discord() / _slack()
    end
```

**Sources:** [jesse/services/notifier.py:9-53](), [jesse/services/logger.py:80-81]()

---

## Error and Termination Handling

Real-time communication is critical for reporting failures. When a process encounters an unhandled exception, it uses `sync_publish` to notify the frontend before terminating.

### Exception Reporting
The `register_custom_exception_handler` function catches thread-level exceptions and publishes an `exception` event containing the error message and a full traceback.

**Sources:** [jesse/services/failure.py:11-48]()

### Unexpected Termination
If a session is forced to close, the `terminate_session` function publishes an `unexpectedTermination` event.

**Sources:** [jesse/services/failure.py:51-59]()

---

## Message Formats

### Standard Envelope
Every message sent over the WebSocket follows this structure (serialized via `NpEncoder` to handle NumPy types):

| Key | Description |
|-----|-------------|
| `id` | The PID of the process that generated the message. |
| `event` | Formatted as `{mode}.{event_name}` (e.g., `live.info_log`). |
| `is_compressed` | Boolean flag for Gzip compression. |
| `data` | The actual payload (JSON object or Base64 string). |

**Sources:** [jesse/services/redis.py:42-47](), [jesse/libs/custom_json/__init__.py:5-16]()

### Common Event Payloads

| Event | Data Structure |
|-------|----------------|
| `info_log` | `{'id': str, 'session_id': str, 'timestamp': int, 'message': str}` |
| `exception` | `{'error': str, 'traceback': str}` |
| `candle-import-progress` | `{'current': float, 'estimated_remaining_seconds': int, 'current_date': str}` |
| `termination` | `{}` (Empty object indicating process end) |

**Sources:** [jesse/services/logger.py:58-64](), [jesse/services/failure.py:42-45](), [jesse/modes/import_candles_mode/__init__.py:38-43]()

---

# Page: MCP Server and AI Integration

# MCP Server and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/mcp/agent_rules.md](jesse/mcp/agent_rules.md)
- [jesse/mcp/manager.py](jesse/mcp/manager.py)
- [jesse/mcp/mcp_config.py](jesse/mcp/mcp_config.py)
- [jesse/mcp/resources/__init__.py](jesse/mcp/resources/__init__.py)
- [jesse/mcp/resources/backtest_management.md](jesse/mcp/resources/backtest_management.md)
- [jesse/mcp/resources/candle.md](jesse/mcp/resources/candle.md)
- [jesse/mcp/resources/indicator.md](jesse/mcp/resources/indicator.md)
- [jesse/mcp/resources/monte_carlo.md](jesse/mcp/resources/monte_carlo.md)
- [jesse/mcp/resources/strategy.md](jesse/mcp/resources/strategy.md)
- [jesse/mcp/resources/strategy_examples.md](jesse/mcp/resources/strategy_examples.md)
- [jesse/mcp/resources/utilities.md](jesse/mcp/resources/utilities.md)
- [jesse/mcp/server.py](jesse/mcp/server.py)
- [jesse/mcp/test.py](jesse/mcp/test.py)
- [jesse/mcp/tools/__init__.py](jesse/mcp/tools/__init__.py)
- [jesse/mcp/tools/backtest.py](jesse/mcp/tools/backtest.py)
- [jesse/mcp/tools/general.py](jesse/mcp/tools/general.py)
- [jesse/mcp/tools/indicator.py](jesse/mcp/tools/indicator.py)
- [jesse/mcp/tools/monte_carlo.py](jesse/mcp/tools/monte_carlo.py)
- [jesse/mcp/tools/optimization.py](jesse/mcp/tools/optimization.py)
- [jesse/mcp/tools/services/__init__.py](jesse/mcp/tools/services/__init__.py)
- [jesse/mcp/tools/services/backtest.py](jesse/mcp/tools/services/backtest.py)
- [jesse/mcp/tools/services/monte_carlo.py](jesse/mcp/tools/services/monte_carlo.py)
- [jesse/mcp/tools/services/optimization.py](jesse/mcp/tools/services/optimization.py)
- [jesse/mcp/tools/services/significance_test.py](jesse/mcp/tools/services/significance_test.py)
- [jesse/mcp/tools/significance_test.py](jesse/mcp/tools/significance_test.py)

</details>



The Model Context Protocol (MCP) server in Jesse acts as a bridge between the Jesse trading framework and AI agents (such as Cursor, Claude Desktop, or custom LLM implementations). It exposes Jesse's internal capabilities—strategy management, backtesting, data importing, and statistical analysis—as standardized tools and resources that an AI can consume to autonomously develop and validate trading strategies.

## Overview

Jesse's MCP implementation allows AI agents to operate as "deterministic strategy engineers." Instead of the agent simply writing code in a text editor, the MCP server provides a controlled environment where the agent can execute backtests, read real performance metrics, and iterate on strategy logic based on empirical data [jesse/mcp/agent_rules.md:1-22]().

The integration consists of three primary layers:
1.  **The MCP Server:** A `FastMCP` instance that handles the protocol lifecycle and communication [jesse/mcp/server.py:56-57]().
2.  **MCP Tools:** Functional endpoints that allow the AI to "do" things, such as `run_backtest` or `import_candles` [jesse/mcp/tools/backtest.py:143-162]().
3.  **MCP Resources:** Documentation and context providers that teach the AI about Jesse's API, strategy structure, and available indicators [jesse/mcp/resources/strategy.md:1-10]().

### AI Integration Architecture

The following diagram illustrates how the MCP server bridges the gap between the AI's natural language reasoning and the Jesse codebase entities.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Agent)"
        A["'Run a backtest on BTC'" ]
        B["'Add an EMA cross filter'"]
        C["'Is this strategy robust?'"]
    end

    subgraph "MCP Bridge"
        A --> T1["run_backtest()"]
        B --> T2["edit_strategy()"]
        C --> T3["run_monte_carlo()"]
    end

    subgraph "Code Entity Space (Jesse Core)"
        T1 --> C1["jesse.modes.backtest_mode"]
        T2 --> C2["jesse.services.strategy_manager"]
        T3 --> C3["jesse.modes.monte_carlo_mode"]
        
        C1 --> D["PostgreSQL / Candle Table"]
        C2 --> E["strategies/MyStrategy/__init__.py"]
    end
```
Sources: [jesse/mcp/agent_rules.md:25-31](), [jesse/mcp/tools/__init__.py:54-80](), [jesse/mcp/server.py:58-64]()

## MCP Server Architecture

The MCP server is built using the `FastMCP` framework and runs as a standalone subprocess managed by Jesse's CLI [jesse/mcp/manager.py:40-53](). It communicates with the main Jesse application via a REST API and WebSockets, typically running on port `9002` by default [jesse/mcp/mcp_config.py:15-17]().

Key architectural components include:
*   **Lifecycle Management:** The `manager.py` module handles starting, monitoring, and gracefully terminating the server process [jesse/mcp/manager.py:5-15]().
*   **Configuration:** The server requires a `PASSWORD` from the `.env` file for secure communication with the Jesse API [jesse/mcp/manager.py:76-80]().
*   **Agent Rules:** A specialized set of instructions (`agent_rules.md`) that defines the boundaries for AI behavior, emphasizing the use of MCP tools over direct file manipulation [jesse/mcp/agent_rules.md:6-9]().

For details, see [MCP Server Architecture](#10.1).

## MCP Tools and Resources

The power of the AI integration lies in the extensive library of tools and resources exposed to the agent. These are categorized to cover the entire strategy development lifecycle.

### Tools Category
Tools are Python functions decorated with `@mcp.tool()` that the AI can invoke.
*   **Backtest Management:** Tools like `create_backtest_draft`, `run_backtest`, and `get_backtest_session` allow the AI to manage the full simulation workflow [jesse/mcp/tools/backtest.py:40-162]().
*   **Strategy CRUD:** Tools for reading, creating, and modifying strategy files within the `strategies/` directory [jesse/mcp/tools/strategy.py:1-20]().
*   **Data & Indicators:** Tools to `import_candles` and `list_indicators` to ensure the environment is prepared for testing [jesse/mcp/tools/candles.py:1-10](), [jesse/mcp/tools/indicator.py:1-15]().
*   **Validation:** Advanced tools for `run_significance_test` and `run_monte_carlo` to check for over-fitting and robustness [jesse/mcp/tools/significance_test.py:1-20](), [jesse/mcp/tools/monte_carlo.py:41-126]().

### Resources Category
Resources are URI-addressable snippets (e.g., `jesse://strategy`) that provide the AI with technical documentation and examples [jesse/mcp/agent_rules.md:47-64]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "AI Client (e.g. Cursor)"
        direction TB
        UI["User Prompt"]
        Agent["AI Agent"]
    end

    subgraph "jesse.mcp.server"
        direction TB
        FMCP["FastMCP Instance"]
        RegT["register_tools()"]
        RegR["register_resources()"]
    end

    subgraph "Jesse Services"
        direction TB
        API["jesse.services.web"]
        Strat["jesse.services.strategy"]
        DB["Database Models"]
    end

    Agent <-->|"JSON-RPC (HTTP)"| FMCP
    FMCP --> RegT
    FMCP --> RegR
    RegT --> API
    RegT --> Strat
    API --> DB
```
Sources: [jesse/mcp/server.py:55-64](), [jesse/mcp/tools/services/backtest.py:1-25](), [jesse/mcp/mcp_config.py:48-55]()

For details, see [MCP Tools and Resources](#10.2).

## Dashboard Integration

Every session created by the MCP server (Backtest, Monte Carlo, etc.) is assigned a unique UUID and is viewable in the Jesse Web Dashboard. The MCP server provides the AI with clickable URLs formatted as `http://127.0.0.1:9000/#/backtest/<session_id>` so the user can inspect visual charts and equity curves that are too complex for text-based AI responses [jesse/mcp/mcp_config.py:30-55]().

Sources: [jesse/mcp/mcp_config.py:23-27](), [jesse/mcp/agent_rules.md:132-135]()

---

# Page: MCP Server Architecture

# MCP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [conftest.py](conftest.py)
- [jesse/cli.py](jesse/cli.py)
- [jesse/indicators/devstop.py](jesse/indicators/devstop.py)
- [jesse/indicators/rvi.py](jesse/indicators/rvi.py)
- [jesse/mcp/__init__.py](jesse/mcp/__init__.py)
- [jesse/mcp/agent_rules.md](jesse/mcp/agent_rules.md)
- [jesse/mcp/agent_rules.py](jesse/mcp/agent_rules.py)
- [jesse/mcp/manager.py](jesse/mcp/manager.py)
- [jesse/mcp/resources/__init__.py](jesse/mcp/resources/__init__.py)
- [jesse/mcp/resources/backtest_management.md](jesse/mcp/resources/backtest_management.md)
- [jesse/mcp/resources/candle.md](jesse/mcp/resources/candle.md)
- [jesse/mcp/resources/indicator.md](jesse/mcp/resources/indicator.md)
- [jesse/mcp/resources/strategy.md](jesse/mcp/resources/strategy.md)
- [jesse/mcp/resources/strategy_examples.md](jesse/mcp/resources/strategy_examples.md)
- [jesse/mcp/resources/utilities.md](jesse/mcp/resources/utilities.md)
- [jesse/mcp/server.py](jesse/mcp/server.py)
- [jesse/mcp/test.py](jesse/mcp/test.py)
- [jesse/mcp/tools/general.py](jesse/mcp/tools/general.py)

</details>



The Jesse MCP (Model Context Protocol) server provides a standardized interface for AI agents (such as Claude or Cursor) to interact with the Jesse trading framework. It enables agents to programmatically create strategies, execute backtests, manage candle data, and perform advanced statistical analysis through a set of structured tools and resources.

## Lifecycle and Startup

The MCP server operates as a managed subprocess of the main Jesse application. Its lifecycle is governed by a manager that handles configuration, process monitoring, and graceful termination.

### Server Startup Flow
When the Jesse application is started via the CLI command `jesse run`, the `run_mcp_server` function is invoked [jesse/cli.py:148-154]().

1.  **Configuration Initialization**: The manager reads `MCP_PORT` (default `9002`) and `PASSWORD` from the `.env` file via `ENV_VALUES` [jesse/mcp/manager.py:67-79]().
2.  **Process Creation**: A subprocess is spawned using `subprocess.Popen`, executing the module `jesse.mcp.server` [jesse/mcp/manager.py:88-101]().
3.  **Argument Passing**: The manager passes critical connectivity details to the subprocess via CLI flags: `--port`, `--api_url`, and `--password` [jesse/mcp/server.py:42-46]().
4.  **Verification**: The manager waits 0.2 seconds and polls the process to ensure it hasn't exited immediately due to port conflicts or configuration errors [jesse/mcp/manager.py:106-112]().

### Termination
The server implements graceful shutdown through signal handlers for `SIGINT` and `SIGTERM` [jesse/mcp/manager.py:128-129](). Upon receiving these signals, the `terminate_mcp_server` function attempts to terminate the process cleanly, falling back to a force-kill if it does not exit within 5 seconds [jesse/mcp/manager.py:135-161]().

### MCP System Component Diagram

The following diagram illustrates the relationship between the CLI, the Manager, and the MCP Server subprocess.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **CLI Entry** | `jesse.cli:run` | Initiates the entire stack. |
| **Process Manager** | `jesse.mcp.manager:run_mcp_server` | Manages the subprocess lifecycle. |
| **MCP Server** | `jesse.mcp.server:run` | The `FastMCP` instance handling protocol requests. |
| **Configuration** | `jesse.mcp.mcp_config` | Shared state for ports and URLs. |

```mermaid
graph TD
    subgraph "Main Process"
        CLI["jesse.cli:run()"] --> Manager["jesse.mcp.manager:run_mcp_server()"]
        Manager --> Env["jesse.services.env:ENV_VALUES"]
    end

    subgraph "Subprocess"
        Server["jesse.mcp.server:run()"]
        FastMCP["FastMCP Instance"]
        Tools["jesse.mcp.tools:register_tools()"]
        Resources["jesse.mcp.resources:register_resources()"]
        
        Server --> FastMCP
        FastMCP --> Tools
        FastMCP --> Resources
    end

    Manager -- "subprocess.Popen(['python', '-m', 'jesse.mcp.server', ...])" --> Server
    FastMCP -- "streamable-http" --> Client["AI Agent (e.g. Cursor)"]
```
**Sources:** [jesse/cli.py:148-154](), [jesse/mcp/manager.py:40-103](), [jesse/mcp/server.py:19-79]()

## FastMCP Integration

Jesse utilizes the `FastMCP` framework to implement the Model Context Protocol. The server is configured to use the `streamable-http` transport [jesse/mcp/server.py:70]().

### Configuration Parameters
The server relies on several key configuration variables synchronized between the manager and the server subprocess:
*   `MCP_PORT`: The port the MCP server listens on (default: `9002`) [jesse/mcp/manager.py:71]().
*   `JESSE_API_URL`: The URL of the main Jesse Dashboard/API (e.g., `http://localhost:9000`), used by MCP tools to trigger actions like backtests [jesse/mcp/manager.py:65]().
*   `JESSE_PASSWORD`: Required for authenticating requests from the MCP server to the Jesse HTTP API [jesse/mcp/manager.py:77-79]().

### Registration of Capabilities
The `jesse.mcp.server` module acts as the registry for all AI-facing capabilities:
1.  **Resources**: Static or dynamic documentation and reference data registered via `register_resources(mcp)` [jesse/mcp/server.py:59-60]().
2.  **Tools**: Executable functions that perform actions (e.g., `run_backtest`) registered via `register_tools(mcp)` [jesse/mcp/server.py:63-64]().

**Sources:** [jesse/mcp/server.py:48-65](), [jesse/mcp/manager.py:62-82]()

## Agent Rules and AI Behavior

To ensure the AI operates safely and effectively within the Jesse ecosystem, the framework enforces a set of "Agent Rules."

### Rules Synchronization
When Jesse starts, it automatically syncs a canonical rules file (`jesse/mcp/agent_rules.md`) to the user's project directory as `AGENTS.md`, `CLAUDE.md`, or `mcp-rules.md` [jesse/mcp/agent_rules.py:21-22](). This is handled by `sync_agent_rules()` [jesse/mcp/agent_rules.py:44-56]().

### Key AI Constraints
The rules defined in `agent_rules.md` govern the agent's behavior:
*   **Deterministic Engineering**: The agent is instructed to act as a strategy engineer, not a general coder [jesse/mcp/agent_rules.md:4]().
*   **Tool Exclusivity**: Agents must use MCP tools for all actions and are prohibited from direct file system modifications or CLI commands [jesse/mcp/agent_rules.md:6-8]().
*   **Smart Orders**: Agents are instructed to use Jesse's smart-order mechanism (setting `self.buy` or `self.sell`) rather than hand-picking order types [jesse/mcp/agent_rules.md:98]().
*   **Risk Management**: Agents are required to use sizing utilities like `size_to_qty` and `risk_to_qty` instead of hardcoding quantities [jesse/mcp/agent_rules.md:107]().

**Sources:** [jesse/mcp/agent_rules.py:44-90](), [jesse/mcp/agent_rules.md:1-134](), [jesse/cli.py:81-90]()

## Data Flow: From AI Tool to Jesse Core

The MCP server acts as a bridge. When an AI agent calls a tool like `run_backtest`, the following data flow occurs:

1.  **AI Request**: The agent sends a JSON-RPC request to the MCP server.
2.  **Tool Execution**: The MCP tool (e.g., in `jesse/mcp/tools/backtest.py`) receives the request.
3.  **API Call**: The tool uses `JESSE_API_URL` and `JESSE_PASSWORD` to make an authenticated HTTP request to the Jesse Web API [jesse/mcp/resources/backtest_management.md:155-162]().
4.  **Core Processing**: The Jesse Web API (running in the main process) receives the command and triggers the relevant service (e.g., the `backtest_mode`).
5.  **Response**: The result is sent back through the API to the MCP tool, which then formats it for the AI agent.

### Code Entity Mapping Diagram

This diagram maps the natural language concepts of "Running a Backtest" to the specific code entities involved in the MCP implementation.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (Client)"
    participant MCP as "jesse.mcp.server (FastMCP)"
    participant Tool as "jesse.mcp.tools.backtest:run_backtest"
    participant WebAPI as "jesse.services.web:fastapi_app"
    participant Core as "jesse.modes.backtest_mode"

    Note over Agent, Core: Process: Strategy Validation & Execution
    Agent->>MCP: Call tool: "run_backtest(session_id)"
    MCP->>Tool: Invoke function
    Tool->>WebAPI: HTTP POST /run-backtest (Auth: JESSE_PASSWORD)
    WebAPI->>Core: Trigger Backtest Execution
    Core-->>WebAPI: Return Metrics/Results
    WebAPI-->>Tool: HTTP Response (JSON)
    Tool-->>MCP: Return formatted string/JSON
    MCP-->>Agent: Final Tool Output
```
**Sources:** [jesse/mcp/server.py:56-70](), [jesse/mcp/resources/backtest_management.md:138-162](), [jesse/mcp/manager.py:65-79]()

---

# Page: MCP Tools and Resources

# MCP Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/candles_controller.py](jesse/controllers/candles_controller.py)
- [jesse/mcp/agent_rules.md](jesse/mcp/agent_rules.md)
- [jesse/mcp/mcp_config.py](jesse/mcp/mcp_config.py)
- [jesse/mcp/resources/backtest_management.md](jesse/mcp/resources/backtest_management.md)
- [jesse/mcp/resources/candle.md](jesse/mcp/resources/candle.md)
- [jesse/mcp/resources/indicator.md](jesse/mcp/resources/indicator.md)
- [jesse/mcp/resources/monte_carlo.md](jesse/mcp/resources/monte_carlo.md)
- [jesse/mcp/resources/strategy.md](jesse/mcp/resources/strategy.md)
- [jesse/mcp/resources/strategy_examples.md](jesse/mcp/resources/strategy_examples.md)
- [jesse/mcp/resources/utilities.md](jesse/mcp/resources/utilities.md)
- [jesse/mcp/tools/__init__.py](jesse/mcp/tools/__init__.py)
- [jesse/mcp/tools/backtest.py](jesse/mcp/tools/backtest.py)
- [jesse/mcp/tools/candles.py](jesse/mcp/tools/candles.py)
- [jesse/mcp/tools/config.py](jesse/mcp/tools/config.py)
- [jesse/mcp/tools/indicator.py](jesse/mcp/tools/indicator.py)
- [jesse/mcp/tools/monte_carlo.py](jesse/mcp/tools/monte_carlo.py)
- [jesse/mcp/tools/optimization.py](jesse/mcp/tools/optimization.py)
- [jesse/mcp/tools/services/__init__.py](jesse/mcp/tools/services/__init__.py)
- [jesse/mcp/tools/services/backtest.py](jesse/mcp/tools/services/backtest.py)
- [jesse/mcp/tools/services/candles.py](jesse/mcp/tools/services/candles.py)
- [jesse/mcp/tools/services/indicator.py](jesse/mcp/tools/services/indicator.py)
- [jesse/mcp/tools/services/monte_carlo.py](jesse/mcp/tools/services/monte_carlo.py)
- [jesse/mcp/tools/services/optimization.py](jesse/mcp/tools/services/optimization.py)
- [jesse/mcp/tools/services/significance_test.py](jesse/mcp/tools/services/significance_test.py)
- [jesse/mcp/tools/significance_test.py](jesse/mcp/tools/significance_test.py)
- [jesse/mcp/tools/strategy.py](jesse/mcp/tools/strategy.py)
- [jesse/repositories/candle_repository.py](jesse/repositories/candle_repository.py)
- [jesse/services/metrics.py](jesse/services/metrics.py)
- [tests/test_config_safety.py](tests/test_config_safety.py)

</details>



The Model Context Protocol (MCP) server enables AI agents to interact with the Jesse framework as deterministic strategy engineers. This page documents the specific tools and resources available to these agents for managing backtests, importing data, accessing technical indicators, and performing advanced statistical validation.

## MCP Tool Architecture

Jesse's MCP tools are organized into domain-specific modules that interface with the framework's internal controllers and services. The architecture follows a "service-wrapper" pattern where MCP tools call underlying service functions that handle API communication and data validation.

### System Data Flow: Agent to Framework

The following diagram illustrates how an AI agent uses MCP tools to interact with the Jesse core system and the Web Dashboard.

**Agent-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["Agent Hypothesis"] --> B["Tool Call: run_backtest"]
    end

    subgraph "MCP Tool Layer (jesse/mcp/tools/)"
        B --> C["backtest.py: run_backtest()"]
        C --> D["services/backtest.py: run_backtest_service()"]
    end

    subgraph "Jesse Core Space (Code Entities)"
        D --> E["backtest_controller.py"]
        E --> F["backtest_mode.run()"]
        F --> G["Store (AppState)"]
        G --> H["PostgreSQL (BacktestSession)"]
    end

    subgraph "User Interface"
        H --> I["Nuxt Dashboard"]
        I --> J["View Equity Curve / Trades"]
    end
```
Sources: [jesse/mcp/tools/backtest.py:17-28](), [jesse/mcp/tools/services/backtest.py:1-26](), [jesse/mcp/mcp_config.py:30-55]()

## Backtest Management Tools

Backtest management follows a "Draft-Run-Poll" workflow. Agents first create a draft configuration, which is persisted in the database, and then execute it.

| Tool | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `create_backtest_draft` | Initializes a session with exchange, routes, and dates. | `exchange`, `routes`, `start_date`, `finish_date` |
| `update_backtest_draft` | Modifies an existing draft's state (e.g., changing timeframes). | `backtest_id`, `state` (JSON) |
| `run_backtest` | Executes the simulation for a specific session ID. | `session_id`, `timeout_seconds` |
| `get_backtest_session` | Retrieves full results, metrics, and trade logs. | `session_id` |
| `update_backtest_notes` | Attaches strategy snapshots and AI rationale to a session. | `title`, `description`, `strategy_codes` |

### Backtest Session State Management
The `update_backtest_draft` tool requires a complete state object containing `form` and `results` sections [jesse/mcp/tools/backtest.py:144-152](). Agents must retrieve the current state via `get_backtest_session`, merge their changes, and push the updated state back [jesse/mcp/resources/backtest_management.md:71-75]().

Sources: [jesse/mcp/tools/backtest.py:40-141](), [jesse/mcp/tools/services/backtest.py:189-207](), [jesse/mcp/resources/backtest_management.md:3-90]()

## Candle Data Management Tools

The candle tools allow agents to ensure historical data is available before running backtests. Jesse uses a "fire-and-poll" pattern for imports because fetching years of 1-minute data is a long-running process.

**Candle Import Sequence**
```mermaid
sequenceDiagram
    participant Agent
    participant MCP as MCP:import_candles
    participant API as candles_controller:import_candles
    participant PM as ProcessManager
    participant DB as PostgreSQL

    Agent->>MCP: import_candles(exchange, symbol, date)
    MCP->>API: POST /candles/import
    API->>PM: add_task(import_candles_mode.run)
    API-->>Agent: 202 Accepted (import_id)
    
    loop Polling
        Agent->>MCP: get_candle_import_status(import_id)
        MCP->>API: POST /candles/import-status
        API-->>Agent: {"status": "running", "progress": 45%}
    end
    
    PM->>DB: Save Candles
    PM-->>Agent: Finished
```
Sources: [jesse/controllers/candles_controller.py:14-34](), [jesse/mcp/tools/candles.py:45-127](), [jesse/mcp/tools/services/candles.py:19-41]()

## Strategy and Indicator Tools

Agents manage strategy files and discover available technical indicators through dedicated MCP tools.

### Strategy CRUD
The `strategy.py` tools allow for creating and reading strategy files.
- `create_strategy`: Generates a new strategy directory and `__init__.py` from a template.
- `get_strategy_source`: Reads the current Python code of a strategy for analysis.
- `edit_strategy`: Performs controlled modifications to strategy logic.

### Technical Indicators
To prevent hallucination of indicator names or parameters, agents are required to use a specific discovery workflow:
1. `list_indicators`: Returns a list of all 200+ supported indicators [jesse/mcp/tools/indicator.py:34-40]().
2. `get_indicator_details`: Provides the exact signature, default values, and expected inputs for a specific indicator [jesse/mcp/tools/indicator.py:55-65]().

Sources: [jesse/mcp/tools/strategy.py:1-50](), [jesse/mcp/tools/indicator.py:1-70](), [jesse/mcp/agent_rules.md:89-91]()

## Advanced Validation Tools

Jesse provides tools for statistical robustness testing that go beyond simple backtesting.

### Monte Carlo Simulation
The `monte_carlo.py` tools allow agents to run simulations that resample either trade sequences or candle data.
- **Trade Resampling**: Shuffles the order of executed trades to see if the strategy relies on a specific sequence of wins/losses [jesse/mcp/tools/monte_carlo.py:78-80]().
- **Candle Resampling**: Uses `moving_block_bootstrap` to create synthetic price series and re-run the strategy [jesse/mcp/tools/monte_carlo.py:81-83]().
- **Fast Mode**: A robust resampling-and-replay path that avoids simulator overhead on synthetic data [jesse/mcp/tools/monte_carlo.py:84-91]().

### Rule Significance Testing
The `significance_test.py` tools help agents determine if a strategy's entry rules are statistically better than random entries. It compares the strategy's performance against thousands of random entry iterations.

Sources: [jesse/mcp/tools/monte_carlo.py:42-126](), [jesse/mcp/tools/significance_test.py:1-50](), [jesse/mcp/resources/monte_carlo.md:1-63]()

## MCP Resources (Documentation)

Resources are static or dynamic documentation files provided by the MCP server to give the agent "on-the-fly" knowledge about the framework.

| Resource URI | Content Description |
| :--- | :--- |
| `jesse://strategy` | Lifecycle methods (`go_long`, `on_open_position`) and execution logic [jesse/mcp/agent_rules.md:53](). |
| `jesse://indicator` | Guide for discovering and using indicators via `list_indicators` [jesse/mcp/agent_rules.md:55](). |
| `jesse://position_risk` | Sizing utilities like `size_to_qty` and `risk_to_qty` [jesse/mcp/agent_rules.md:56](). |
| `jesse://backtest_metrics` | Reference for interpreting Sharpe, Sortino, and Calmar ratios [jesse/mcp/agent_rules.md:59](). |
| `jesse://backtest_management` | **Critical**: Solutions to common strategy development pitfalls [jesse/mcp/agent_rules.md:65](). |

Sources: [jesse/mcp/agent_rules.md:47-65](), [jesse/mcp/resources/backtest_management.md:1-100]()

## Performance Metrics Calculation

Metrics returned by MCP tools are calculated in `jesse/services/metrics.py`. These functions are used to populate the `metrics` object in backtest and Monte Carlo sessions.

- **Sharpe Ratio**: Annualized risk-adjusted return using a 365-period standard [jesse/services/metrics.py:67-83]().
- **Calmar Ratio**: CAGR divided by Maximum Drawdown [jesse/services/metrics.py:120-153]().
- **Max Underwater Period**: The longest duration (in days) the strategy spent in a drawdown before recovering to a new peak [jesse/services/metrics.py:167-198]().

Sources: [jesse/services/metrics.py:67-200]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)
- [jesse/store/state_logs.py](jesse/store/state_logs.py)
- [jesse/store/state_orderbook.py](jesse/store/state_orderbook.py)
- [jesse/store/state_tickers.py](jesse/store/state_tickers.py)
- [jesse/store/state_trades.py](jesse/store/state_trades.py)

</details>



This document describes Jesse's centralized state management architecture, including the `Store` singleton, individual state objects, the `Router` system, and the global configuration dictionary. State management is responsible for maintaining the current state of all trading operations, market data, and system configuration during execution.

For information about how strategies interact with state during execution, see [Strategy Lifecycle](#3.2). For details on how positions and orders are managed within state, see [Position Management](#3.3) and [Order Management](#3.4).

---

## Overview of State Architecture

Jesse implements a singleton-based state management pattern where all application state is accessible through a single `store` object. This design ensures consistent state across all execution modes (backtesting, optimization, live trading) and provides a centralized location for state queries and mutations.

The state management system consists of four main components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `store` | Central singleton aggregating all state objects | [jesse/store/__init__.py:42]() |
| State Objects | Specialized managers for different data types | [jesse/store/state_*.py]() |
| `router` | Manages routes and strategy assignments | [jesse/routes/__init__.py:9-159]() |
| `config` | Global configuration dictionary | [jesse/config.py]() |

```mermaid
graph TB
    subgraph "Store Singleton"
        Store["store<br/>(StoreClass instance)"]
    end
    
    subgraph "State Objects"
        AppState["store.app<br/>(AppState)"]
        CandlesState["store.candles<br/>(CandlesState)"]
        ExchangesState["store.exchanges<br/>(ExchangesState)"]
        PositionsState["store.positions<br/>(PositionsState)"]
        OrdersState["store.orders<br/>(OrdersState)"]
        ClosedTrades["store.closed_trades<br/>(ClosedTrades)"]
        LogsState["store.logs<br/>(LogsState)"]
        TickersState["store.tickers<br/>(TickersState)"]
        TradesState["store.trades<br/>(TradesState)"]
        OrderbookState["store.orderbooks<br/>(OrderbookState)"]
    end
    
    subgraph "Global Singletons"
        Router["router<br/>(RouterClass)"]
        Config["config<br/>(dict)"]
    end
    
    subgraph "Access Patterns"
        Strategies["Strategy Instances"]
        Services["Service Functions"]
        Helpers["Helper Functions"]
    end
    
    Store --> AppState
    Store --> CandlesState
    Store --> ExchangesState
    Store --> PositionsState
    Store --> OrdersState
    Store --> ClosedTrades
    Store --> LogsState
    Store --> TickersState
    Store --> TradesState
    Store --> OrderbookState
    
    Strategies -.reads.-> Store
    Services -.reads.-> Store
    Helpers -.reads.-> Store
    
    Strategies -.reads.-> Router
    Services -.reads.-> Router
    
    Strategies -.reads.-> Config
    Services -.reads.-> Config
```

**Sources:** [jesse/store/__init__.py:13-42](), [jesse/routes/__init__.py:9-159](), [jesse/config.py:3-3]()

---

## The Store Singleton

The `store` object is a singleton instance of `StoreClass` that aggregates ten specialized state objects. It is instantiated once at module import and remains accessible throughout the application's lifetime.

### StoreClass Structure

```mermaid
classDiagram
    class StoreClass {
        +AppState app
        +OrdersState orders
        +ClosedTrades closed_trades
        +LogsState logs
        +ExchangesState exchanges
        +CandlesState candles
        +PositionsState positions
        +TickersState tickers
        +TradesState trades
        +OrderbookState orderbooks
        +dict vars
        +reset()
    }
    
    class AppState {
        +int time
        +str session_id
        +list daily_balance
        +int starting_time
        +ExchangeApiKeys exchange_api_key
    }
    
    class CandlesState {
        +dict storage
        +dict initiated_pairs
    }
    
    class ExchangesState {
        +dict storage
    }
    
    class PositionsState {
        +dict storage
    }
    
    class OrdersState {
        +dict storage
    }
    
    class ClosedTrades {
        +list trades
    }
    
    StoreClass --> AppState
    StoreClass --> CandlesState
    StoreClass --> ExchangesState
    StoreClass --> PositionsState
    StoreClass --> OrdersState
    StoreClass --> ClosedTrades
```

**Sources:** [jesse/store/__init__.py:13-42]()

### Store Initialization and Reset

The store's `reset()` method reinitializes all state objects. This method is typically called at the beginning of each execution mode (backtest, optimization, live trading) to ensure a clean slate.

While the store handles the data, the `router.initiate()` method is responsible for validating routes before they are used to populate state. The router performs several critical validations:

1. **Duplicate Route Detection**: Ensures each exchange-symbol pair is traded only once [jesse/routes/__init__.py:29-41]().
2. **Quote Asset Consistency**: Verifies all trading routes use the same quote currency [jesse/routes/__init__.py:45-48]().
3. **Considering Sets**: Builds sets of all exchanges, symbols, and timeframes to update the global `config` [jesse/routes/__init__.py:72-79]().

| Validation | Purpose | Error Type |
|------------|---------|------------|
| Exchange-symbol uniqueness | Prevent conflicting strategy assignments | `exceptions.InvalidRoutes` |
| Quote asset uniformity | Enable accurate performance metrics | `exceptions.InvalidRoutes` |
| Timeframe inclusion | Ensure 1m candles always available | None (auto-added) |

**Sources:** [jesse/store/__init__.py:29-40](), [jesse/routes/__init__.py:18-80]()

---

## State Objects

For details, see [State Objects](#11.2).

### AppState
`AppState` maintains application-level metadata including simulation time, session identification, and portfolio balance tracking. It also stores API keys for live trading [jesse/store/state_app.py:6-23]().

### CandlesState
`CandlesState` manages OHLCV candle data. It uses `DynamicNumpyArray` for efficient storage and supports automatic timeframe generation [jesse/store/state_candles.py]().

### ExchangesState
`ExchangesState` stores exchange model instances that manage balance, margin calculations, and order validation [jesse/store/state_exchanges.py]().

### PositionsState
`PositionsState` maintains `Position` objects for each exchange-symbol combination, tracking entry price, quantity, and PNL [jesse/store/state_positions.py]().

### OrdersState
`OrdersState` manages active orders. Orders transition from this state to `ClosedTrades` once executed or cancelled [jesse/store/state_orders.py]().

### Tickers, Trades, and Orderbooks
These objects manage real-time market data streams primarily used in live trading:
- **TickersState**: Stores 24h price data [jesse/store/state_tickers.py:11-13]().
- **TradesState**: Aggregates individual trade ticks into 1-second chunks [jesse/store/state_trades.py:9-12]().
- **OrderbookState**: Maintains bid/ask snapshots [jesse/store/state_orderbook.py:8-11]().

**Sources:** [jesse/store/__init__.py:1-10](), [jesse/store/state_app.py:6-23]()

---

## Router System

For details, see [Store Architecture](#11.1).

The `router` singleton (instance of `RouterClass`) manages the mapping between exchange-symbol-timeframe combinations and strategy assignments [jesse/routes/__init__.py:9-11]().

```mermaid
graph TB
    subgraph "Router Structure"
        Router["router<br/>(RouterClass instance)"]
        Routes["routes: List[Route]"]
        DataRoutes["data_routes: List[Route]"]
    end
    
    subgraph "Route Object"
        Route["Route"]
        Exchange["exchange: str"]
        Symbol["symbol: str"]
        Timeframe["timeframe: str"]
        Strategy["strategy: str | class"]
    end
    
    Router --> Routes
    Router --> DataRoutes
    Routes --> Route
    DataRoutes --> Route
```

**Sources:** [jesse/routes/__init__.py:9-159](), [jesse/models/Route.py]()

---

## Configuration System

The global `config` dictionary provides centralized configuration management. It is divided into `env` (user-configurable) and `app` (runtime-managed) sections.

### Configuration Management

| Function | Purpose |
|----------|---------|
| `set_config()` | Updates configuration for a specific execution mode [jesse/config.py]() |
| `reset_config()` | Restores configuration to defaults [jesse/config.py]() |
| `jh.get_config()` | Safely retrieves config values with dot-notation [jesse/helpers.py:342-365]() |

**Sources:** [jesse/config.py](), [jesse/helpers.py:342-365]()

---

## State Lifecycle

### Initialization Sequence

1. **Route Initiation**: `router.initiate()` validates the user's routes [jesse/routes/__init__.py:18]().
2. **Store Reset**: `store.reset()` clears all previous state and creates new state object instances [jesse/store/__init__.py:29]().
3. **Storage Allocation**: Specialized states like `TickersState` and `OrderbookState` call `init_storage()` to allocate memory based on the initiated routes [jesse/store/state_tickers.py:15-19](), [jesse/store/state_orderbook.py:13-22]().

### State Isolation
Each execution mode (Backtest, Optimization, Live) calls `store.reset()`. This is critical in Optimization mode where multiple backtests run in sequence; isolation ensures that PNL or positions from Trial A do not affect Trial B [jesse/store/__init__.py:29-40]().

**Sources:** [jesse/store/__init__.py:29-40](), [jesse/routes/__init__.py:18-80](), [jesse/store/state_tickers.py:15-19]()

---

# Page: Store Architecture

# Store Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



## Purpose and Scope

The Store is Jesse's central state management system, implemented as a singleton that maintains all application state across execution modes. It aggregates specialized state objects and provides lifecycle management through initialization and reset operations. This page documents the Store singleton pattern, initialization flow, reset logic, and route installation process.

For details on individual state objects (AppState, CandlesState, ExchangesState, etc.), see [State Objects](11.2).

## The Store Singleton Pattern

Jesse implements a singleton pattern to ensure a single, globally-accessible store instance exists throughout the application lifecycle. The architecture consists of the `StoreClass` definition and its module-level instantiation.

**StoreClass Definition and Singleton Instance**

```mermaid
classDiagram
    class StoreClass {
        +AppState app
        +OrdersState orders
        +ClosedTrades closed_trades
        +LogsState logs
        +ExchangesState exchanges
        +CandlesState candles
        +PositionsState positions
        +TickersState tickers
        +TradesState trades
        +OrderbookState orderbooks
        +dict vars
        +__init__()
        +reset()
    }
    
    class store {
        <<singleton>>
    }
    
    store --|> StoreClass : instance of
    
    note for StoreClass "Defined in jesse/store/__init__.py:13-42"
    note for store "Created at module level:\nstore = StoreClass()"
```

Sources: [jesse/store/__init__.py:13-42]()

The `StoreClass` is instantiated once at module import time, creating the `store` singleton [jesse/store/__init__.py:42](). This single instance is imported and used throughout the codebase via `from jesse.store import store`.

**Key Characteristics:**

| Aspect | Implementation |
|--------|----------------|
| **Creation** | Module-level instantiation: `store = StoreClass()` at [jesse/store/__init__.py:42]() |
| **Access Pattern** | Direct import from `jesse.store` |
| **Lifecycle** | Exists for entire application runtime; state reset via `store.reset()` |
| **Scope** | Global singleton accessible from all modules |

Sources: [jesse/store/__init__.py:13-42]()

## State Object Composition

The Store aggregates ten specialized state managers, each responsible for a distinct domain of application state. These are initialized as class attributes [jesse/store/__init__.py:14-23]():

```mermaid
graph TB
    Store["store<br/>(StoreClass singleton)"]
    
    Store --> AppState["app<br/>(AppState)"]
    Store --> OrdersState["orders<br/>(OrdersState)"]
    Store --> ClosedTrades["closed_trades<br/>(ClosedTrades)"]
    Store --> LogsState["logs<br/>(LogsState)"]
    Store --> ExchangesState["exchanges<br/>(ExchangesState)"]
    Store --> CandlesState["candles<br/>(CandlesState)"]
    Store --> PositionsState["positions<br/>(PositionsState)"]
    Store --> TickersState["tickers<br/>(TickersState)"]
    Store --> TradesState["trades<br/>(TradesState)"]
    Store --> OrderbookState["orderbooks<br/>(OrderbookState)"]
    Store --> Vars["vars<br/>(dict)"]
    
    note1["State objects defined at<br/>jesse/store/__init__.py:14-23"]
    note2["vars dict initialized in<br/>__init__ method"]
```

Sources: [jesse/store/__init__.py:14-27]()

**State Object Summary:**

| State Object | Purpose | Details Page |
|--------------|---------|--------------|
| `app` | Application-level state (time, session_id, API keys) | [jesse/store/state_app.py:6-42]() |
| `orders` | Active orders management | [jesse/store/__init__.py:15]() |
| `closed_trades` | Executed and finished trades | [jesse/store/__init__.py:16]() |
| `logs` | Application logs (info/error) | [jesse/store/__init__.py:17]() |
| `exchanges` | Exchange instances and balances | [jesse/store/__init__.py:18]() |
| `candles` | OHLCV data storage | [jesse/store/__init__.py:19]() |
| `positions` | Position objects per exchange-symbol | [jesse/store/__init__.py:20]() |
| `tickers` | 24h ticker data | [jesse/store/__init__.py:21]() |
| `trades` | Recent trade ticks | [jesse/store/__init__.py:22]() |
| `orderbooks` | Order book snapshots | [jesse/store/__init__.py:23]() |
| `vars` | Generic key-value storage dictionary | [jesse/store/__init__.py:27]() |

The `vars` attribute provides a generic dictionary for storing arbitrary key-value pairs, typically used by strategies via the `self.shared_vars` property [jesse/store/__init__.py:27]().

Sources: [jesse/store/__init__.py:14-27]()

## Initialization and Reset Logic

The Store provides a `reset()` method that reinitializes all state objects, effectively clearing application state while maintaining the singleton instance. This is critical for running multiple backtests or optimization trials in sequence.

**Reset Method Implementation:**

The `reset()` method is defined at [jesse/store/__init__.py:29-39]():

```python
def reset(self) -> None:
    self.app = AppState()
    self.orders = OrdersState()
    self.closed_trades = ClosedTrades()
    self.logs = LogsState()
    self.exchanges = ExchangesState()
    self.candles = CandlesState()
    self.positions = PositionsState()
    self.tickers = TickersState()
    self.trades = TradesState()
    self.orderbooks = OrderbookState()
```

**Typical Reset Scenarios:**

1. **Router Initialization**: The `RouterClass` manages its own internal route reset via `_reset()` [jesse/routes/__init__.py:14-16]().
2. **Between Backtests**: Called before starting a new simulation to ensure no leakage from previous runs.
3. **Optimization Trials**: Used to clear state between different parameter sets.

Sources: [jesse/store/__init__.py:29-39](), [jesse/routes/__init__.py:14-16]()

## Route Installation and Validation

While the Store holds the state, the `RouterClass` is responsible for installing and validating the routes that define what data the Store will manage. This happens in the `initiate()` method of the router [jesse/routes/__init__.py:18-80]().

**Router Initialization Flow**

```mermaid
flowchart TD
    Start["router.initiate(routes, data_routes)"]
    
    Start --> SetRoutes["set_routes(routes)"]
    SetRoutes --> ValidateStrategy["Check strategy file existence"]
    
    SetRoutes --> SetData["set_data_routes(data_routes)"]
    
    SetData --> ValidateDuplicates["Validate: No duplicate<br/>exchange-symbol pairs"]
    ValidateDuplicates -->|Duplicate found| Error1["Raise InvalidRoutes"]
    
    ValidateDuplicates -->|No duplicates| ValidateQuote["Validate: All routes have<br/>same quote asset"]
    ValidateQuote -->|Different quotes| Error2["Raise InvalidRoutes"]
    
    ValidateQuote -->|Same quote| UpdateConfig["Update config['app']:<br/>- considering_candles<br/>- considering_exchanges<br/>- considering_symbols<br/>- considering_timeframes<br/>- trading_*"]
    
    UpdateConfig --> End["Return"]
    
    style Error1 fill:#f9f,stroke:#333,stroke-width:2px
    style Error2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [jesse/routes/__init__.py:18-80]()

**Validation Rules:**

| Validation | Rule | Source |
|------------|------|--------|
| **Strategy Existence** | Strategy folder and `__init__.py` must exist | [jesse/routes/__init__.py:88-106]() |
| **Unique Trading Pairs** | Each exchange-symbol pair can be traded only once | [jesse/routes/__init__.py:29-41]() |
| **Uniform Quote Asset** | All trading routes must share the same quote asset for metrics | [jesse/routes/__init__.py:45-48]() |

**Configuration Updates:**

The router populates `config['app']` with tuples derived from the routes. These values are used by the Store's state objects (like `CandlesState`) to allocate memory and manage data streams [jesse/routes/__init__.py:72-79]().

| Config Key | Description |
|------------|-------------|
| `considering_candles` | All (exchange, symbol) pairs (trading + data) |
| `considering_timeframes` | All required timeframes (always includes '1m') |
| `trading_symbols` | Symbols with an active strategy |

Sources: [jesse/routes/__init__.py:72-79]()

## Store Interaction with Services

The Store acts as the data hub for various services. For example, the `logger` service directly interacts with `store.logs` and `store.app` to record events and associate them with the current session [jesse/services/logger.py:56-66]().

```mermaid
graph LR
    subgraph "Services"
        Logger["logger.py"]
        Notifier["notifier.py"]
    end
    
    subgraph "Store Singleton"
        S_Logs["store.logs"]
        S_App["store.app"]
    end
    
    Logger -->|"append info/error"| S_Logs
    Logger -->|"read session_id"| S_App
    Notifier -->|"read notifications_api_key"| S_App
```

Sources: [jesse/services/logger.py:56-66](), [jesse/services/notifier.py:27]()

**Common Access Patterns:**

| Component | Interaction | Source |
|-----------|-------------|--------|
| **Logger** | Appends logs to `store.logs.info` and `store.logs.errors` | [jesse/services/logger.py:66, 107]() |
| **Notifier** | Retrieves API keys from `store.app.notifications_api_key` | [jesse/services/notifier.py:27]() |
| **Router** | Resets routes and updates global app configuration | [jesse/routes/__init__.py:14-16]() |
| **AppState** | Manages session ID and API key persistence | [jesse/store/state_app.py:25-42]() |

Sources: [jesse/services/logger.py:66, 107](), [jesse/services/notifier.py:27](), [jesse/store/state_app.py:25-42]()

---

# Page: State Objects

# State Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/exceptions/__init__.py](jesse/exceptions/__init__.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Exchange.py](jesse/models/Exchange.py)
- [jesse/models/FuturesExchange.py](jesse/models/FuturesExchange.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/models/SpotExchange.py](jesse/models/SpotExchange.py)
- [jesse/modes/utils.py](jesse/modes/utils.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/static/200.html](jesse/static/200.html)
- [jesse/static/404.html](jesse/static/404.html)
- [jesse/static/index.html](jesse/static/index.html)
- [jesse/store/state_candles.py](jesse/store/state_candles.py)
- [jesse/store/state_exchanges.py](jesse/store/state_exchanges.py)
- [jesse/store/state_logs.py](jesse/store/state_logs.py)
- [jesse/store/state_orderbook.py](jesse/store/state_orderbook.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/store/state_positions.py](jesse/store/state_positions.py)
- [jesse/store/state_tickers.py](jesse/store/state_tickers.py)
- [jesse/store/state_trades.py](jesse/store/state_trades.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/version.py](jesse/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_exchange.py](tests/test_exchange.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)

</details>



## Purpose and Scope

This document describes the individual state objects that compose Jesse's state management system. Each state object encapsulates a specific domain of application state (candles, positions, orders, etc.) and provides methods for reading and updating that state. For information about the Store singleton that aggregates these objects, see [Store Architecture](#11.1).

State objects provide the central repository for all runtime data in Jesse. Strategies, exchange models, and services interact with state objects to access market data, track positions, manage orders, and coordinate execution across all system components.

**Sources:** [jesse/store/state_candles.py:10-12](), [jesse/store/state_orders.py:9-15](), [jesse/models/FuturesExchange.py:13-34]()

---

## State Object Architecture

The following diagram shows how state objects are organized within the Store singleton and the types of data each manages:

Title: State Object Organization
```mermaid
graph TB
    Store["Store (Singleton)"]
    
    subgraph "Application State"
        AppState["app: AppState"]
    end
    
    subgraph "Market Data State"
        CandlesState["candles: CandlesState"]
        TickersState["tickers: TickersState"]
        TradesState["trades: TradesState"]
        OrderbookState["orderbooks: OrderbookState"]
    end
    
    subgraph "Trading State"
        PositionsState["positions: PositionsState"]
        OrdersState["orders: OrdersState"]
        CompletedTrades["completed_trades: ClosedTrades"]
    end
    
    subgraph "Infrastructure State"
        ExchangesState["exchanges: ExchangesState"]
        LogsState["logs: LogsState"]
    end
    
    Store --> AppState
    Store --> CandlesState
    Store --> TickersState
    Store --> TradesState
    Store --> OrderbookState
    Store --> PositionsState
    Store --> OrdersState
    Store --> CompletedTrades
    Store --> ExchangesState
    Store --> LogsState
    
    CandlesState -. "DynamicNumpyArray (exchange-symbol-tf)" .-> CandlesState
    PositionsState -. "Position objects (exchange-symbol)" .-> PositionsState
    OrdersState -. "Order objects (exchange-symbol)" .-> OrdersState
    ExchangesState -. "FuturesExchange / SpotExchange" .-> ExchangesState
```

**Sources:** [jesse/store/state_candles.py:12-14](), [jesse/store/state_orders.py:14-15](), [jesse/models/FuturesExchange.py:13-22]()

---

## State Object Overview

| State Object | Module | Purpose |
|-------------|--------|---------|
| `app` | `state_app.py` | Application-level metadata including time, session ID, and portfolio balance |
| `candles` | `state_candles.py` | OHLCV candle data organized by exchange-symbol-timeframe |
| `exchanges` | `state_exchanges.py` | Exchange model instances with balances and configuration |
| `positions` | `state_positions.py` | Active position objects tracked by exchange-symbol |
| `orders` | `state_orders.py` | Active order objects organized by exchange-symbol |
| `completed_trades` | `state_completed_trades.py` | History of closed trades with full trade details |
| `logs` | `state_logs.py` | Information and error logs from strategy execution |
| `tickers` | `state_tickers.py` | 24-hour ticker data from exchanges |
| `trades` | `state_trades.py` | Recent trade tick stream data |
| `orderbooks` | `state_orderbook.py` | Order book snapshots for supported exchanges |

**Sources:** [jesse/store/state_candles.py:10-12](), [jesse/store/state_orders.py:9-15](), [jesse/store/state_exchanges.py:1-20]()

---

## CandlesState

### Purpose

`CandlesState` manages all OHLCV (Open, High, Low, Close, Volume) candle data. It uses `DynamicNumpyArray` for efficient storage and provides automatic timeframe generation.

### Key Concepts

- **Storage Structure**: A dictionary `storage` keyed by a string generated via `jh.key(exchange, symbol, timeframe)` [jesse/store/state_candles.py:12-22]().
- **DynamicNumpyArray**: Used to store candle data as a 2D numpy array with 6 columns (timestamp, open, close, high, low, volume) [jesse/store/state_candles.py:35-41]().
- **Timeframe Initialization**: Automatically reserves space for the 1m base timeframe and all timeframes defined in `config['app']['considering_timeframes']` [jesse/store/state_candles.py:29-42]().

### Key Methods

| Method | Description |
|--------|-------------|
| `init_storage(bucket_size)` | Initializes `DynamicNumpyArray` for all routes and considering timeframes [jesse/store/state_candles.py:29-42](). |
| `get_storage(exchange, symbol, timeframe)` | Retrieves the storage array for a specific pair/timeframe; raises `RouteNotFound` if missing [jesse/store/state_candles.py:21-27](). |
| `forming_estimation(...)` | Calculates how many 1m candles are needed to complete a candle for a larger timeframe [jesse/store/state_candles.py:44-50](). |

**Sources:** [jesse/store/state_candles.py:10-51](), [jesse/exceptions/__init__.py:33-37]()

---

## ExchangesState

### Purpose

`ExchangesState` holds instances of exchange models (`FuturesExchange` or `SpotExchange`) for each active exchange.

### Exchange Model Properties

The `FuturesExchange` class inherits from `Exchange` and manages margin-specific logic:
- `available_margin`: Calculated by subtracting the total cost of open positions and orders (adjusted for leverage) from the wallet balance [jesse/models/FuturesExchange.py:51-83]().
- `wallet_balance`: Returns the current balance of the settlement currency [jesse/models/FuturesExchange.py:44-49]().
- `charge_fee(amount)`: Deducts trading fees from the asset balance (simulated in backtests) [jesse/models/FuturesExchange.py:85-96]().

### Live Trading Updates

In live trading, the exchange state is updated via `update_from_stream(data)`, which synchronizes `available_margin` and `wallet_balance` with real-time data from the exchange WebSocket [jesse/models/FuturesExchange.py:167-178]().

**Sources:** [jesse/models/FuturesExchange.py:13-178](), [jesse/models/Exchange.py:1-50]()

---

## PositionsState

### Purpose

`PositionsState` manages active `Position` objects. Each `Position` instance tracks the current state of a trading pair.

### Position Properties

The `Position` class provides dynamic properties for risk management:
- `pnl`: Calculated as the difference between current value and entry value, adjusted for side (long/short) [jesse/models/Position.py:146-164]().
- `roi`: Return on Investment percentage based on `total_cost` [jesse/models/Position.py:100-108]().
- `liquidation_price`: For isolated margin, calculated using entry price and initial margin rate [jesse/models/Position.py:209-233]().
- `is_long` / `is_short`: Determined by whether `qty` is positive or negative relative to `_min_qty` [jesse/models/Position.py:183-200]().

**Sources:** [jesse/models/Position.py:6-262]()

---

## OrdersState

### Purpose

`OrdersState` tracks orders that are either active, queued, or recently filled.

### Organization

- `storage`: All orders for an exchange-symbol pair [jesse/store/state_orders.py:14]().
- `active_storage`: Only orders that are currently active or partially filled [jesse/store/state_orders.py:15]().

### Key Methods

| Method | Description |
|--------|-------------|
| `add_order(order)` | Adds an order to memory. In live mode, it prevents duplicates by checking `id` and `exchange_id` [jesse/store/state_orders.py:33-50](). |
| `get_order_by_id(...)` | Finds an order using either the Jesse UUID or the exchange-provided ID [jesse/store/state_orders.py:99-110](). |
| `count_all_active_orders()` | Iterates through all pairs to count orders with `is_active` status [jesse/store/state_orders.py:80-89](). |

**Sources:** [jesse/store/state_orders.py:9-110](), [jesse/models/Order.py:12-140]()

---

## State Synchronization

The following diagram bridges the Strategy's natural language intent to the code entities within the State objects.

Title: Strategy to State Mapping
```mermaid
graph LR
    subgraph "Natural Language Intent"
        NL1["Check if I have BTC"]
        NL2["How much can I spend?"]
        NL3["What is my current PNL?"]
        NL4["Is my order filled?"]
    end

    subgraph "Code Entity Space"
        CE1["store.positions.get_position('Binance', 'BTC-USDT')"]
        CE2["store.exchanges.storage['Binance'].available_margin"]
        CE3["Position.pnl"]
        CE4["Order.status == order_statuses.EXECUTED"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    
    CE1 --- Position["Position Class<br/>jesse/models/Position.py"]
    CE2 --- FuturesExchange["FuturesExchange Class<br/>jesse/models/FuturesExchange.py"]
    CE4 --- Order["Order Class<br/>jesse/models/Order.py"]
```

**Sources:** [jesse/models/Position.py:146](), [jesse/models/FuturesExchange.py:51](), [jesse/models/Order.py:87](), [jesse/store/state_orders.py:64]()

---

## Data Flow: Order Execution

When an order is executed, multiple state objects are updated to maintain consistency.

Title: Order Execution State Flow
```mermaid
flowchart TD
    subgraph "Order Execution Event"
        E["Exchange Driver / Simulator"]
    end

    subgraph "State Updates"
        O["OrdersState<br/>(state_orders.py)"]
        P["PositionsState<br/>(state_positions.py)"]
        EX["ExchangesState<br/>(state_exchanges.py)"]
    end

    E -->|1. Update Status| O
    E -->|2. Update Qty/Entry| P
    E -->|3. Add Realized PNL / Fees| EX

    O -->|Method| add_order["add_order()"]
    P -->|Property| pnl["Position.pnl"]
    EX -->|Method| add_pnl["add_realized_pnl()"]
```

**Sources:** [jesse/models/FuturesExchange.py:97-104](), [jesse/models/FuturesExchange.py:130-148](), [jesse/store/state_orders.py:33-50](), [jesse/models/Position.py:146-164]()

---

# Page: Services and Utilities

# Services and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/helpers.py](jesse/helpers.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/cache.py](jesse/services/cache.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/services/report.py](jesse/services/report.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides a high-level overview of the utility services, helper functions, reporting mechanisms, caching system, and process management within the Jesse trading framework. These components are crucial for the framework's operation, enabling efficient data handling, robust reporting, and scalable execution.

## Overview of Services and Utilities

The services and utilities in Jesse are designed to support various aspects of the trading framework, from low-level helper functions to complex multiprocessing management. They ensure that strategies can operate effectively, data is managed efficiently, and the application can scale and recover from failures.

```mermaid
graph TD
    A["Jesse Application"] --> B["Services and Utilities"]

    subgraph "Services and Utilities"
        B1["Helper Functions (jesse/helpers.py)"]
        B2["Reporting Services (jesse/services/report.py)"]
        B3["Caching System (jesse/services/cache.py)"]
        B4["Process Management (jesse/services/multiprocessing.py)"]
    end

    B1 --> C1["Time/Date Utilities"]
    B1 --> C2["Trading Math"]
    B1 --> C3["Symbol Handling"]
    B1 --> C4["App State Detection"]

    B2 --> D1["Live Trade Status"]
    B2 --> D2["Portfolio Metrics"]
    B2 --> D3["Trades & Orders"]
    B2 --> D4["Logs & Watchlists"]

    B3 --> E1["Data Persistence (Pickle)"]
    B3 --> E2["Expiration Logic"]
    B3 --> E3["Performance Optimization (lru_cache)"]

    B4 --> F1["Multiprocessing (mp.Process)"]
    B4 --> F2["Process Lifecycle Management"]
    B4 --> F3["Redis-based Tracking"]
    B4 --> F4["Cooperative Termination"]

    C1 & C2 & C3 & C4 & D1 & D2 & D3 & D4 & E1 & E2 & E3 & F1 & F2 & F3 & F4 --> G["Core Jesse Functionality"]
```
Sources: [jesse/helpers.py:1-1163](), [jesse/services/report.py:1-218](), [jesse/services/cache.py:1-119](), [jesse/services/multiprocessing.py:1-149]()

## Helper Functions

The `jesse/helpers.py` module contains a collection of general-purpose helper functions that are used throughout the Jesse framework. These functions cover a wide range of functionalities, including time and date conversions, trading-related mathematical calculations, string manipulations for symbols, application mode detection, and various data processing utilities. They aim to simplify common tasks and ensure consistency across the codebase.

For details on specific helper functions like `app_currency()`, `app_mode()`, `get_candle_source()`, and `estimate_PNL()`, see [Helper Functions](#12.1).

Sources: [jesse/helpers.py:1-1163]()

## Reporting Services

The `jesse/services/report.py` module provides functions for generating various reports and retrieving real-time data about the trading session. These services are essential for monitoring live trades, analyzing backtest results, and providing data to the web dashboard. They allow access to information about open positions, historical trades, current candle data, performance metrics, and application logs.

For a detailed explanation of functions for retrieving positions, candles, trades, metrics, watch lists, and logs, see [Reporting Services](#12.2).

Sources: [jesse/services/report.py:1-218]()

## Caching System

Jesse implements a caching system, primarily managed by the `Cache` class in `jesse/services/cache.py`, to improve performance by storing frequently accessed data. This system uses pickle for serialization and file-based storage, with mechanisms for setting expiration times and flushing cached data. It also leverages `functools.lru_cache` for method-level caching.

For an in-depth look at the `Cache` class, pickle-based storage, expiration logic, and performance optimizations, see [Caching System](#12.3).

Sources: [jesse/services/cache.py:1-119]()

## Process Management

The `jesse/services/multiprocessing.py` module handles the creation and management of multiple processes within the Jesse framework, especially critical for parallel execution in optimization and Monte Carlo modes. The `ProcessManager` class orchestrates the lifecycle of these processes, tracks their status using Redis, and ensures cooperative termination. This system is built upon Python's `multiprocessing` module, configured to use the 'spawn' start method for better compatibility across different operating systems.

For a comprehensive understanding of the `ProcessManager`, multiprocessing, process lifecycle, Redis-based tracking, and cooperative termination, see [Process Management](#12.4).

Sources: [jesse/services/multiprocessing.py:1-149]()

---

# Page: Helper Functions

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/constants.py](jesse/constants.py)
- [jesse/helpers.py](jesse/helpers.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document covers the helper and utility functions provided by Jesse's `jesse/helpers.py` and `jesse/utils.py` modules. These functions provide common operations used throughout the framework including mode detection, symbol parsing, time conversions, PNL calculations, formatting, and array manipulations. 

For information about higher-level services like reporting and caching, see [Reporting Services](12.2) and [Caching System](12.3). For configuration management, see [Configuration System](13.1).

**Sources:** [jesse/helpers.py:1-1260](), [jesse/utils.py:1-368]()

---

## Helper Function Categories

The helper functions are organized into several functional categories. The `helpers.py` module contains over 100 utility functions while `utils.py` provides specialized trading and mathematical utilities.

```mermaid
graph TB
    subgraph "jesse/helpers.py"
        ModeDetection["Mode Detection<br/>app_mode, is_backtesting,<br/>is_live, is_optimizing"]
        SymbolOps["Symbol Operations<br/>base_asset, quote_asset,<br/>dashless_symbol, dashy_symbol"]
        TimeOps["Time Operations<br/>now, timestamp_to_arrow,<br/>date_to_timestamp"]
        PNL["PNL Calculations<br/>estimate_PNL, estimate_PNL_percentage,<br/>estimate_average_price"]
        Formatting["Formatting<br/>format_price, format_currency,<br/>color, style"]
        Config["Configuration<br/>get_config, get_strategy_class,<br/>app_currency"]
        ArrayOps["Array Operations<br/>np_shift, np_ffill,<br/>same_length"]
        Debug["Debugging<br/>dump, debug, dd,<br/>terminal_debug"]
        Conversion["Conversions<br/>prepare_qty, side_to_type,<br/>type_to_side, opposite_side"]
        Utility["Utility<br/>generate_unique_id,<br/>file_exists, key"]
    end
    
    subgraph "jesse/utils.py"
        RiskMgmt["Risk Management<br/>risk_to_qty, size_to_qty,<br/>limit_stop_loss"]
        TechnicalAnalysis["Technical Analysis<br/>crossed, strictly_increasing,<br/>streaks, signal_line"]
        Statistics["Statistics<br/>z_score, kelly_criterion,<br/>are_cointegrated"]
        TimeframeOps["Timeframe Utils<br/>anchor_timeframe,<br/>timeframe_to_one_minutes"]
        MathOps["Math Operations<br/>sum_floats, subtract_floats,<br/>prices_to_returns"]
    end
```

**Sources:** [jesse/helpers.py:1-1260](), [jesse/utils.py:1-368]()

---

## Mode Detection Functions

Mode detection functions determine the current execution context, allowing code to behave differently in backtesting, optimization, live trading, or testing environments.

### Core Mode Functions

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `app_mode()` | `str` | Returns current trading mode from config [jesse/helpers.py:36-38]() |
| `is_backtesting()` | `bool` | True if mode is 'backtest' [jesse/helpers.py:441-443]() |
| `is_live()` | `bool` | True if livetrading or paper trading [jesse/helpers.py:446-448]() |
| `is_livetrading()` | `bool` | True if mode is 'livetrade' [jesse/helpers.py:451-453]() |
| `is_paper_trading()` | `bool` | True if mode is 'papertrade' [jesse/helpers.py:456-458]() |
| `is_optimizing()` | `bool` | True if mode is 'optimize' [jesse/helpers.py:461-463]() |
| `is_importing_candles()` | `bool` | True if mode is 'candles' [jesse/helpers.py:466-468]() |
| `is_unit_testing()` | `bool` | True if running pytest or test runner [jesse/helpers.py:481-483]() |
| `is_debugging()` | `bool` | True if debug_mode is enabled [jesse/helpers.py:486-490]() |

The `app_mode()` function retrieves the mode from `config['app']['trading_mode']` with `lru_cache` for performance [jesse/helpers.py:35-38]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMode["Execution Mode"]
        IsRealMoney["Is Live Trading?"]
    end

    subgraph "Code Entity Space"
        ConfigValue["config['app']['trading_mode']"]
        AppModeFunc["jh.app_mode()"]
        IsLiveFunc["jh.is_live()"]
        IsBacktestFunc["jh.is_backtesting()"]
    end

    UserMode --> ConfigValue
    ConfigValue --> AppModeFunc
    AppModeFunc --> IsLiveFunc
    AppModeFunc --> IsBacktestFunc
    IsRealMoney --> IsLiveFunc
```

**Sources:** [jesse/helpers.py:26-39](), [jesse/helpers.py:441-499](), [jesse/helpers.py:814-815]()

---

## Symbol and Currency Functions

Symbol manipulation functions parse and convert trading pair formats, extracting base and quote assets from symbol strings.

### Symbol Format Conversions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `base_asset(symbol)` | `'BTC-USDT'` | `'BTC'` | Extracts base asset [jesse/helpers.py:45-46]() |
| `quote_asset(symbol)` | `'BTC-USDT'` | `'USDT'` | Extracts quote asset [jesse/helpers.py:672-673]() |
| `dashless_symbol(symbol)` | `'BTC-USDT'` | `'BTCUSDT'` | Removes dash [jesse/helpers.py:101-102]() |
| `dashy_symbol(symbol)` | `'BTCUSDT'` | `'BTC-USDT'` | Adds dash intelligently [jesse/helpers.py:105-126]() |
| `underline_to_dashy_symbol(symbol)` | `'BTC_USDT'` | `'BTC-USDT'` | Converts underscore to dash [jesse/helpers.py:129-130]() |

The `dashy_symbol()` function uses intelligent parsing to add dashes to dashless symbols. It checks common suffixes like `UST`, `FDUSD`, `EUR`, `GBP`, etc., before falling back to USD-based parsing [jesse/helpers.py:114-126]().

### Application Currency

The `app_currency()` function determines the settlement currency by checking the first route's exchange info for a `settlement_currency` key. If not found, it falls back to the quote asset of the first route's symbol [jesse/helpers.py:26-32]().

**Sources:** [jesse/helpers.py:26-32](), [jesse/helpers.py:45-46](), [jesse/helpers.py:101-143](), [jesse/helpers.py:672-677]()

---

## Time and Date Functions

Time functions handle conversions between timestamps, Arrow objects, and human-readable formats. Jesse uses millisecond timestamps internally.

| Function | Input Type | Output Type | Purpose |
|----------|-----------|-------------|---------|
| `now(force_fresh)` | `bool` | `int` | Current time in milliseconds [jesse/helpers.py:533-537]() |
| `arrow_to_timestamp(arrow_time)` | `Arrow` | `int` | Arrow to millisecond timestamp [jesse/helpers.py:41-42]() |
| `timestamp_to_arrow(timestamp)` | `int` | `Arrow` | Timestamp to Arrow object [jesse/helpers.py:885-886]() |
| `date_to_timestamp(date)` | `str` | `int` | Date string to timestamp [jesse/helpers.py:155-162]() |

The `now()` function provides time-aware timestamps. In backtesting or optimization, it returns `store.app.time` (simulated time). In live trading, it returns actual UTC time [jesse/helpers.py:533-537]().

**Sources:** [jesse/helpers.py:41-42](), [jesse/helpers.py:145-162](), [jesse/helpers.py:533-555](), [jesse/helpers.py:885-913]()

---

## PNL and Position Estimation

**`estimate_PNL(qty, entry_price, exit_price, trade_type, trading_fee=0)`** [jesse/helpers.py:224-233]()
Calculates profit or loss for a trade, including fee subtraction for both entry and exit.

**`estimate_PNL_percentage(qty, entry_price, exit_price, trade_type)`** [jesse/helpers.py:236-243]()
Returns PNL as a percentage of the entry position size.

**`estimate_average_price(order_qty, order_price, current_qty, current_entry_price)`** [jesse/helpers.py:206-221]()
Calculates the new weighted average entry price when adding to an existing position.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Profit["Profit/Loss Calculation"]
        AvgPrice["New Entry Price"]
    end

    subgraph "Code Entity Space"
        PNLFunc["jh.estimate_PNL()"]
        PNLPercFunc["jh.estimate_PNL_percentage()"]
        AvgPriceFunc["jh.estimate_average_price()"]
    end

    Profit --> PNLFunc
    Profit --> PNLPercFunc
    AvgPrice --> AvgPriceFunc
```

**Sources:** [jesse/helpers.py:206-243]()

---

## Configuration and Indicators

**`get_config(keys, default=None)`** [jesse/helpers.py:342-365]()
Retrieves nested configuration values using dot-separated paths. It checks for environment variable overrides first (e.g., `env.logging.order_submission` checks `ENV_LOGGING_ORDER_SUBMISSION`).

**`get_candle_source(candles, source_type)`** [jesse/helpers.py:410-424]()
Extracts specific data from a candle array (OHLCV) based on the `CANDLE_SOURCE_MAPPING` [jesse/constants.py:4-13](). Supported sources include `open`, `close`, `high`, `low`, `volume`, `hl2`, `hlc3`, and `ohlc4`.

**Sources:** [jesse/helpers.py:342-365](), [jesse/helpers.py:410-424](), [jesse/constants.py:4-13]()

---

## Array and Math Utilities

**`np_shift(arr, num, fill_value=0)`** [jesse/helpers.py:575-587]()
Shifts NumPy array elements. Positive `num` shifts right, negative shifts left.

**`crossed(series1, series2, direction, sequential)`** [jesse/utils.py:43-88]()
Detects when `series1` crosses `series2`. Can detect `above`, `below`, or any cross.

**`risk_to_qty(capital, risk_per_capital, entry_price, stop_loss_price, precision, fee_rate)`** [jesse/utils.py:147-166]()
Calculates trade quantity based on the amount of capital at risk.

**`sum_floats(float1, float2)`** / **`subtract_floats(float1, float2)`** [jesse/utils.py:211-232]()
Performs arithmetic using `jesse_rust` to avoid Python floating-point rounding issues [jesse/utils.py:220](), [jesse/utils.py:231]().

**Sources:** [jesse/helpers.py:575-587](), [jesse/utils.py:43-88](), [jesse/utils.py:147-166](), [jesse/utils.py:211-232]()

---

## Rounding and Precision

**`round_qty_for_live_mode(roundable_qty, precision)`** [jesse/helpers.py:730-757]()
Rounds quantity down to specified precision. If the result is 0, it returns the minimum possible value based on precision.

**`round_price_for_live_mode(price, precision)`** [jesse/helpers.py:719-727]()
Rounds price to specified decimal places for exchange submission.

**`floor_with_precision(num, precision=0)`** [jesse/helpers.py:260-262]()
Floors a number to a specific number of decimal places.

**Sources:** [jesse/helpers.py:260-262](), [jesse/helpers.py:719-757]()

---

# Page: Reporting Services

# Reporting Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/services/report.py](jesse/services/report.py)

</details>



The Reporting Services module provides a collection of read-only functions that retrieve and format data from the Store for consumption by the web dashboard, REST API endpoints, and real-time WebSocket updates. These services aggregate data from multiple state objects (positions, candles, orders, trades, logs) and transform them into structured dictionaries and lists suitable for JSON serialization and frontend display.

## Overview

The reporting services are implemented in [jesse/services/report.py](). All functions in this module are stateless and operate by reading from the global `store` singleton and `router` objects. They do not modify any state and are safe to call repeatedly without side effects.

**Core Reporting Functions:**

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `positions()` | `list[dict]` | Current positions across all routes |
| `candles()` | `dict` | Current candle data keyed by exchange-symbol-timeframe |
| `livetrade()` | `dict` | Comprehensive live trading session statistics |
| `portfolio_metrics()` | `dict \| None` | Performance metrics (Sharpe, Sortino, etc.) |
| `trades()` | `list[dict]` | Completed trades with order details |
| `info()` | `list[list]` | Recent info log messages (last 5) |
| `watch_list()` | `dict[str, list[tuple]]` | Watch lists per route |
| `errors()` | `list[list]` | Recent error log messages (last 5) |
| `orders()` | `list[dict]` | Active orders across all routes |

Sources: [jesse/services/report.py:1-215]()

## System Architecture

```mermaid
graph TB
    subgraph "Web/API Layer"
        API["FastAPI Controllers"]
        WebSocket["WebSocket Manager"]
    end
    
    subgraph "Reporting Services Module"
        ReportService["jesse/services/report.py"]
        PositionsFunc["positions()"]
        CandlesFunc["candles()"]
        LivetradeFunc["livetrade()"]
        MetricsFunc["portfolio_metrics()"]
        TradesFunc["trades()"]
        WatchListFunc["watch_list()"]
        InfoFunc["info()"]
        ErrorsFunc["errors()"]
        OrdersFunc["orders()"]
        
        ReportService --> PositionsFunc
        ReportService --> CandlesFunc
        ReportService --> LivetradeFunc
        ReportService --> MetricsFunc
        ReportService --> TradesFunc
        ReportService --> WatchListFunc
        ReportService --> InfoFunc
        ReportService --> ErrorsFunc
        ReportService --> OrdersFunc
    end
    
    subgraph "Data Sources"
        Store["jesse.store.store singleton"]
        Router["jesse.routes.router singleton"]
        AppState["store.app"]
        CandlesState["store.candles"]
        PositionsState["store.positions"]
        OrdersState["store.orders"]
        TradesState["store.closed_trades"]
        LogsState["store.logs"]
        ExchangesState["store.exchanges"]
        
        Store --> AppState
        Store --> CandlesState
        Store --> PositionsState
        Store --> OrdersState
        Store --> TradesState
        Store --> LogsState
        Store --> ExchangesState
    end
    
    subgraph "Metrics Service"
        StatsService["jesse.services.metrics.trades()"]
    end
    
    API --> PositionsFunc
    API --> CandlesFunc
    API --> LivetradeFunc
    API --> MetricsFunc
    API --> TradesFunc
    API --> WatchListFunc
    WebSocket --> LivetradeFunc
    WebSocket --> PositionsFunc
    
    PositionsFunc -.reads.-> Router
    PositionsFunc -.reads.-> PositionsState
    CandlesFunc -.reads.-> Router
    CandlesFunc -.reads.-> CandlesState
    LivetradeFunc -.reads.-> ExchangesState
    LivetradeFunc -.reads.-> TradesState
    LivetradeFunc -.reads.-> AppState
    LivetradeFunc -.reads.-> Router
    LivetradeFunc -.reads.-> OrdersState
    LivetradeFunc -.reads.-> PositionsState
    LivetradeFunc -.reads.-> LogsState
    MetricsFunc --> StatsService
    MetricsFunc -.reads.-> TradesState
    MetricsFunc -.reads.-> AppState
    TradesFunc -.reads.-> TradesState
    WatchListFunc -.reads.-> Router
    WatchListFunc -.reads.-> CandlesState
    InfoFunc -.reads.-> LogsState
    ErrorsFunc -.reads.-> LogsState
    OrdersFunc -.reads.-> Router
    OrdersFunc -.reads.-> OrdersState
```

**Diagram: Reporting Services Architecture**

This diagram shows how reporting functions serve as a read-only interface between the web/API layer and the underlying state objects. Each reporting function queries specific state objects and transforms the data into structured formats suitable for JSON serialization.

Sources: [jesse/services/report.py:17-238]()

## Position Reporting

The `positions()` function retrieves current position data for all active trading routes.

### Implementation Details

The function iterates through all routes in `router.routes`, extracts position data from each strategy's `position` attribute, and formats it into a list of dictionaries. Each position dictionary contains comprehensive information including currency, position type, strategy name, symbol, leverage, entry price, current price, PNL, and more.

**Returned Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `currency` | `str` | Application currency from `jh.app_currency()` |
| `type` | `str` | Position type ('long', 'short', or 'close') |
| `strategy_name` | `str` | Name of the strategy holding the position |
| `symbol` | `str` | Trading pair symbol |
| `leverage` | `int` | Position leverage |
| `opened_at` | `int` | Timestamp when position was opened |
| `qty` | `float` | Position quantity |
| `value` | `float` | Position value in quote currency |
| `entry` | `float` | Entry price (None if closed) |
| `current_price` | `float` | Current market price |
| `liquidation_price` | `float` | Liquidation price (futures only) |
| `pnl` | `float` | Unrealized profit/loss |
| `pnl_perc` | `float` | Unrealized PNL percentage |

Sources: [jesse/services/report.py:17-40]()

## Candle Reporting

The `candles()` function retrieves the current candle for each active route, providing the most recent OHLCV data.

### Implementation Details

The function builds a list of candle keys from `router.routes`, then queries `candle_service.get_current_candle()` for each exchange-symbol-timeframe combination. The returned dictionary is keyed by the route key (generated via `jh.key(exchange, symbol, timeframe)`).

**Candle Data Structure:**

```python
{
    "Binance-BTCUSDT-1m": {
        "time": 1234567890,      # Unix timestamp in seconds
        "open": 50000.0,
        "close": 50100.0,
        "high": 50200.0,
        "low": 49900.0,
        "volume": 123.45
    }
}
```

### Error Handling

The function returns an empty dictionary `{}` if:
- Any strategy is not yet initialized (`e.strategy is None`) [jesse/services/report.py:49-50]()
- An `IndexError` occurs (candles not yet loaded) [jesse/services/report.py:70-71]()

Sources: [jesse/services/report.py:43-75]()

## Live Trading Session Reporting

The `livetrade()` function provides comprehensive statistics about the current live trading session, including balance information, trade counts, PNL, and exchange configuration.

### Session Metrics

The function aggregates data from multiple sources to provide a complete session snapshot:

**Exchange Information:**
- Starting balance (from `store.exchanges.storage[e].started_balance`) [jesse/services/report.py:86]()
- Current wallet balance (from `store.exchanges.storage[e].wallet_balance`) [jesse/services/report.py:87]()
- Exchange name [jesse/services/report.py:88]()
- Leverage and leverage type (futures only) [jesse/services/report.py:89-91]()
- Available margin (futures only) [jesse/services/report.py:92]()

**Trading Statistics:**
- Total trades count (`total`)
- Winning trades count (`winning_trades`)
- Losing trades count (`losing_trades`)
- Total PNL (in currency) [jesse/services/report.py:102]()
- PNL percentage (relative to starting balance) [jesse/services/report.py:103]()

### Trade Analysis

If completed trades exist in `store.closed_trades.trades`, the function uses pandas DataFrame operations to calculate trade statistics [jesse/services/report.py:97-103]().

Sources: [jesse/services/report.py:78-137]()

## Portfolio Metrics Reporting

The `portfolio_metrics()` function delegates to the `metrics.trades()` service to calculate comprehensive performance indicators.

```python
def portfolio_metrics() -> Union[dict, None]:
    if store.closed_trades.count == 0:
        return None

    return stats.trades(store.closed_trades.trades, store.app.daily_balance)
```

The function returns `None` if no trades have been completed. Otherwise, it calls `stats.trades()` with the closed trades list and daily balance array.

Sources: [jesse/services/report.py:140-144]()

## Trade Reporting

The `trades()` function returns the complete list of closed trades with full order details.

```python
def trades() -> List[dict]:
    if store.closed_trades.count == 0:
        return []
    return [t.to_dict_with_orders for t in store.closed_trades.trades]
```

Each trade dictionary includes the complete order history via the `to_dict_with_orders` property.

Sources: [jesse/services/report.py:147-150]()

## Watch List Reporting

The `watch_list()` function retrieves custom watch list data from each strategy's `watch_list()` method, allowing strategies to expose arbitrary monitoring data to the dashboard.

### Implementation Details

The function returns a dictionary keyed by route key (exchange-symbol-timeframe), with each value being a list of tuples converted to strings [jesse/services/report.py:192-198]().

### Error Handling

- If `watch_list()` throws an exception, it returns a formatted traceback in the watch list itself to assist debugging [jesse/services/report.py:182-189]().
- Validates that each watch list item is a tuple with exactly 2 values [jesse/services/report.py:193-194]().

Sources: [jesse/services/report.py:165-200]()

## Log Reporting

Two functions provide access to recent log messages: `info()` for informational logs and `errors()` for error logs.

Both functions follow the same pattern:
1. Retrieve logs from `store.logs.info` or `store.logs.errors`.
2. Reverse the list (`[::-1]`) to get the most recent first.
3. Take the last 5 entries (`[0:5]`).
4. Format each log as `[timestamp, message]`, truncating long messages to 70 characters.

Sources: [jesse/services/report.py:153-162](), [jesse/services/report.py:203-212]()

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Web Dashboard/API Client"
    participant API as "FastAPI Controller"
    participant Report as "jesse/services/report.py"
    participant Router as "jesse.routes.router"
    participant Strategy as "Strategy Instance"
    participant Position as "Position Object"
    
    Client->>API: GET /api/positions
    API->>Report: positions()
    
    loop "For each route in router.routes"
        Report->>Router: Get route
        Router-->>Report: route object
        Report->>Strategy: route.strategy.position
        Strategy-->>Report: position data
        Report->>Report: Format to dictionary
    end
    
    Report-->>API: List of position dicts
    API-->>Client: JSON response
```

**Diagram: Reporting Function Data Flow**

This sequence diagram illustrates how a reporting function retrieves data from the Router and Strategy objects, formats it, and returns it to the API layer for client consumption.

Sources: [jesse/services/report.py:17-40]()

## Performance Considerations

### Computational Complexity

Most reporting functions have O(n) complexity where n is the number of routes or trades:
- `positions()`: O(routes) [jesse/services/report.py:20]()
- `candles()`: O(routes) [jesse/services/report.py:48]()
- `livetrade()`: O(closed_trades) when creating DataFrame [jesse/services/report.py:98]()

### Pandas Usage
The module suppresses pandas warnings [jesse/services/report.py:14]() since pandas is used briefly for data aggregation within the `livetrade()` function.

Sources: [jesse/services/report.py:1-238]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/services/cache.py](jesse/services/cache.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document describes Jesse's caching infrastructure built around the `Cache` class. It covers pickle-based storage implementation, expiration logic, caching patterns used throughout the framework, and performance optimizations enabled by caching.

For database models and persistence, see [5.3 Database Models and Persistence](). For configuration management, see [13.1 Configuration System]().

---

## Cache Service Architecture

The Cache service provides a file-based caching layer using Python's `pickle` module for serialization. The implementation stores cached data as individual pickle files, with metadata tracked in a central database file.

### Cache Class Structure

The `Cache` class in [jesse/services/cache.py:10-115]() implements a key-value store with expiration support using pickle serialization.

**Cache Service Architecture**

```mermaid
graph TB
    subgraph CacheClass["Cache Class (jesse/services/cache.py)"]
        Init["Cache.__init__(path)"]
        Driver["self.driver = 'pickle'"]
        DB["self.db = dict"]
    end
    
    subgraph CoreMethods["Core Methods"]
        SetValue["set_value(key, data, expire_seconds)"]
        GetValue["get_value(key)"]
        Flush["flush()"]
        UpdateDB["_update_db()"]
    end
    
    subgraph Storage["Pickle Storage (storage/temp/)"]
        MetadataFile["cache_database.pickle"]
        DataFiles["{key}.pickle"]
    end
    
    subgraph Decorator["Method Caching"]
        CachedDec["@cached decorator"]
        LRUCache["functools.lru_cache"]
    end
    
    Init --> Driver
    Init --> DB
    Init --> MetadataFile
    
    SetValue --> UpdateDB
    GetValue --> UpdateDB
    Flush --> UpdateDB
    
    UpdateDB --> MetadataFile
    SetValue --> DataFiles
    GetValue --> DataFiles
    Flush --> DataFiles
    
    CachedDec --> LRUCache
```

**Sources:** [jesse/services/cache.py:10-131]()

### Cache Initialization

The `Cache.__init__()` method initializes the cache system by loading or creating the metadata database from disk if it exists [jesse/services/cache.py:11-30]():

| Step | Operation | File Location |
|------|-----------|---------------|
| 1. Directory creation | `os.makedirs(path, exist_ok=True)` | `storage/temp/` |
| 2. Database loading | `pickle.load(f)` from `cache_database.pickle` | `storage/temp/cache_database.pickle` |
| 3. Error recovery | Initialize empty dict on `EOFError` or corruption | N/A |

The database dictionary structure stores metadata for each cached key [jesse/services/cache.py:38-42]():

```python
self.db[key] = {
    'expire_seconds': expire_seconds, # TTL configuration
    'expire_at': expire_at,           # Unix timestamp
    'path': data_path,                # Path to data pickle file
}
```

**Sources:** [jesse/services/cache.py:11-42]()

---

## Cache Operations

### Storing Values

The `Cache.set_value()` method stores data with configurable expiration [jesse/services/cache.py:31-47]():

**set_value() Flow**

```mermaid
graph LR
    Input["set_value(key, data, expire_seconds)"]
    CheckDriver{self.driver == None?}
    Return["return"]
    CalcExpiry["Calculate expire_at<br/>time() + expire_seconds"]
    UpdateMeta["Update self.db[key] metadata"]
    PersistDB["Call _update_db()"]
    SerializeData["pickle.dump(data, f)"]
    WriteFile["Write to storage/temp/{key}.pickle"]
    
    Input --> CheckDriver
    CheckDriver -->|Yes| Return
    CheckDriver -->|No| CalcExpiry
    CalcExpiry --> UpdateMeta
    UpdateMeta --> PersistDB
    PersistDB --> SerializeData
    SerializeData --> WriteFile
```

**Sources:** [jesse/services/cache.py:31-47]()

### Retrieving Values

The `Cache.get_value()` method implements automatic expiration checks, cache renewal, and error recovery [jesse/services/cache.py:49-92]():

**get_value() Expiration and Renewal Logic**

```mermaid
graph TB
    Start["get_value(key)"]
    CheckDriver{self.driver == None?}
    RaiseError["raise ValueError"]
    CheckExists{key in self.db?}
    GetItem["item = self.db[key]"]
    CheckExpired{item['expire_at'] is not None<br/>and time() > item['expire_at']?}
    CheckFile{os.path.exists(item['path'])?}
    RenewExpiry["item['expire_at'] = time() + item['expire_seconds']<br/>_update_db()"]
    LoadFile["pickle.load(f)"]
    RemoveExpired["os.remove(item['path'])<br/>del self.db[key]<br/>_update_db()"]
    RemoveMissing["del self.db[key]<br/>_update_db()"]
    ReturnFalse["return False"]
    ReturnData["return cache_value"]
    HandleError["EOFError/UnpicklingError:<br/>os.remove(item['path'])<br/>del self.db[key]<br/>_update_db()"]
    
    Start --> CheckDriver
    CheckDriver -->|Yes| RaiseError
    CheckDriver -->|No| CheckExists
    CheckExists -->|No| ReturnFalse
    CheckExists -->|Yes| GetItem
    GetItem --> CheckExpired
    CheckExpired -->|Yes| RemoveExpired
    RemoveExpired --> ReturnFalse
    CheckExpired -->|No| CheckFile
    CheckFile -->|No| RemoveMissing
    RemoveMissing --> ReturnFalse
    CheckFile -->|Yes| RenewExpiry
    RenewExpiry --> LoadFile
    LoadFile -->|Success| ReturnData
    LoadFile -->|Error| HandleError
    HandleError --> ReturnFalse
```

**Sources:** [jesse/services/cache.py:49-92]()

### Cache Invalidation

The `Cache.flush()` method clears all cached data and metadata [jesse/services/cache.py:99-115]():

| Step | Operation | Implementation | Error Handling |
|------|-----------|----------------|----------------|
| 1 | Check driver | `if self.driver is None: return` | Early return if disabled |
| 2 | Enumerate keys | `keys_to_remove = list(self.db.keys())` | Creates list to avoid modification during iteration |
| 3 | Delete files | `os.remove(item['path'])` in loop | Catches `FileNotFoundError` |
| 4 | Clear metadata | `del self.db[key]` for each key | N/A |
| 5 | Persist changes | `self._update_db()` | Updates `cache_database.pickle` |

**Sources:** [jesse/services/cache.py:99-115]()

---

## Caching Patterns

### LRU Cache Decorator

Jesse provides a `@cached` decorator for instance method caching using `functools.lru_cache` [jesse/services/cache.py:122-130]():

**@cached Decorator Pattern**

```mermaid
graph TB
    Method["Instance method with @cached decorator"]
    CallMethod["Method called with args"]
    CheckDict{"method in<br/>self._cached_methods?"}
    CreateLRU["cached_method = lru_cache()(method)<br/>self._cached_methods[method] = cached_method"]
    GetLRU["cached_method = self._cached_methods.get(method)"]
    CallCached["return cached_method(self, *args, **kwargs)"]
    
    Method --> CallMethod
    CallMethod --> CheckDict
    CheckDict -->|No| CreateLRU
    CheckDict -->|Yes| GetLRU
    CreateLRU --> CallCached
    GetLRU --> CallCached
```

The decorator implementation:
- Wraps instance methods to provide per-instance LRU caching [jesse/services/cache.py:123-130]().
- Maintains `self._cached_methods` dictionary storing wrapped methods [jesse/services/cache.py:124]().
- Lazily creates `lru_cache()` wrapper on first method call [jesse/services/cache.py:126]().

**Sources:** [jesse/services/cache.py:122-130]()

### Helper Function Caching

The `jesse/helpers.py` file uses `functools.lru_cache` for performance-critical lookups:
- `app_mode()`: Caches the current trading mode from config [jesse/helpers.py:35-38]().

**Sources:** [jesse/helpers.py:35-38]()

---

## Performance Optimizations

### Cache Performance Characteristics

| Operation | Time Complexity | Storage Type | Notes |
|-----------|----------------|--------------|-------|
| `set_value()` | O(1) + pickle serialization | Disk (pickle file) | Includes metadata update [jesse/services/cache.py:31-47]() |
| `get_value()` | O(1) + pickle deserialization | Memory after load | LRU renewal on access [jesse/services/cache.py:75-78]() |
| `flush()` | O(n) where n = cache size | Disk deletion | Iterates all cached keys [jesse/services/cache.py:104-112]() |
| `_update_db()` | O(1) + pickle serialization | Disk (metadata file) | Single file write [jesse/services/cache.py:94-97]() |

**Sources:** [jesse/services/cache.py:31-115]()

### Memory vs Disk Trade-off

The pickle-based cache uses disk storage rather than memory to:
1. **Persist across restarts**: Cache survives application restarts [jesse/services/cache.py:20-23]().
2. **Enable garbage collection**: OS can manage memory while data resides in `storage/temp/` [jesse/services/cache.py:118]().
3. **Serialization Efficiency**: Uses `pickle.HIGHEST_PROTOCOL` for faster serialization/deserialization [jesse/services/cache.py:47]().

---

## Configuration and Storage

### Cache Driver Configuration

The cache driver is typically configured via environment settings. The `Cache` class defaults to `'pickle'` but can be disabled if the driver is set to `None` [jesse/services/cache.py:13-15]().

### Storage Location

The global cache instance is initialized with path `"storage/temp/"` [jesse/services/cache.py:118]():

```python
cache = Cache("storage/temp/")
```

This creates the following file structure:
- `storage/temp/cache_database.pickle`: Metadata dictionary [jesse/services/cache.py:96-97]().
- `storage/temp/{key}.pickle`: Individual data payloads [jesse/services/cache.py:37-47]().

**Sources:** [jesse/services/cache.py:11-118]()

---

## Cache Maintenance and Error Handling

### Automatic Error Recovery

The `Cache` class handles several error conditions automatically:

| Error Condition | Detection | Recovery Action | Trigger |
|----------------|-----------|-----------------|---------|
| Expired cache | `time() > item['expire_at']` | Delete file + remove metadata | `get_value()` [jesse/services/cache.py:59-66]() |
| Missing file | `not os.path.exists(item['path'])` | Remove metadata entry | `get_value()` [jesse/services/cache.py:69-72]() |
| Corrupted pickle | `EOFError`, `UnpicklingError` | Delete file + remove metadata | `get_value()` [jesse/services/cache.py:79-90]() |
| Broken database | Exception during `pickle.load()` | Initialize empty dict | `__init__()` [jesse/services/cache.py:22-26]() |

**Sources:** [jesse/services/cache.py:20-90]()

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/progressbar.py](jesse/services/progressbar.py)
- [jesse/services/redis.py](jesse/services/redis.py)

</details>



## Purpose and Scope

Process Management in Jesse handles the creation, tracking, and termination of long-running operations that execute in separate processes. This system enables Jesse to run resource-intensive tasks like backtesting, hyperparameter optimization, Monte Carlo simulations, and historical data imports without blocking the main API server.

The system provides:
- **Multiprocessing coordination** for CPU-intensive operations using a "spawn" strategy.
- **Redis-based process tracking** for inter-process communication and state persistence.
- **Cooperative termination** allowing users to cancel long-running tasks safely.
- **Exception handling** that propagates errors to the frontend via Redis Pub/Sub.
- **Background cleanup** of finished processes to prevent resource leaks.

Sources: [jesse/services/multiprocessing.py:1-148](), [jesse/services/redis.py:1-78]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "FastAPI Application"
        Controller["API Controller<br/>(backtest, optimize, import_candles)"]
    end
    
    subgraph "Process Management Layer"
        PM["ProcessManager<br/>jesse/services/multiprocessing.py"]
        ProcessClass["Process<br/>(extends mp.Process)"]
        CleanupThread["Cleanup Thread<br/>_cleanup_finished_workers()"]
    end
    
    subgraph "Redis State Store"
        ActiveSet["Redis Set<br/>'{APP_PORT}|active-processes'"]
        PubSub["Redis Pub/Sub<br/>'{APP_PORT}:channel:1'"]
        ImportStatus["Redis Key<br/>'{APP_PORT}|candle-import-progress|{id}'"]
    end
    
    subgraph "Worker Process"
        WorkerFunc["Worker Function<br/>(run, backtest_mode, etc.)"]
        Timeloop["Timeloop<br/>Status Checker"]
        ExceptionHandler["Exception Handler<br/>register_custom_exception_handler()"]
    end
    
    subgraph "Frontend"
        WS["WebSocket Client"]
        UI["Dashboard UI"]
    end
    
    Controller -->|"add_task(function, client_id, ...)"| PM
    PM -->|"Process.start()"| ProcessClass
    ProcessClass -->|"executes"| WorkerFunc
    PM -->|"sadd(client_id)"| ActiveSet
    
    WorkerFunc -->|"sync_publish(event, data)"| PubSub
    WorkerFunc -->|"_store_import_progress()"| ImportStatus
    PubSub -->|"subscribe"| WS
    WS -->|"updates"| UI
    
    Timeloop -->|"is_process_active(client_id)"| ActiveSet
    Timeloop -->|"if False: raise Termination"| WorkerFunc
    
    WorkerFunc -->|"on exception"| ExceptionHandler
    ExceptionHandler -->|"sync_publish('exception')"| PubSub
    
    UI -->|"cancel request"| Controller
    Controller -->|"cancel_process(client_id)"| PM
    PM -->|"srem(client_id)"| ActiveSet
    
    CleanupThread -->|"monitors"| ProcessClass
    CleanupThread -->|"joins & closes"| ProcessClass
    
    PM -.->|"manages"| ProcessClass
    PM -.->|"background thread"| CleanupThread
```

**Process Management Architecture**: The `ProcessManager` singleton orchestrates worker processes. Controllers call `add_task()` to spawn a new `Process` instance. The manager tracks active processes in a Redis set keyed by `{APP_PORT}|active-processes`. Within each worker (such as `import_candles_mode.run`), a `Timeloop` periodically checks if the `client_id` still exists in the active set—if not, it raises a `Termination` exception. Workers publish progress via Redis pub/sub and may persist specific status data (like candle import progress) directly to Redis keys.

Sources: [jesse/services/multiprocessing.py:43-148](), [jesse/services/redis.py:31-78](), [jesse/modes/import_candles_mode/__init__.py:25-78]()

---

## ProcessManager Class

The `ProcessManager` class is a singleton that manages all worker processes. It maintains internal mappings between process IDs and client IDs and provides methods for lifecycle management.

### Initialization and State

```mermaid
graph TB
    PM["ProcessManager<br/>jesse/services/multiprocessing.py"]
    Workers["_workers: List[Process]<br/>(active Process instances)"]
    PidMap["_pid_to_client_id_map: dict<br/>(prefixed_pid → prefixed_client_id)"]
    ClientMap["client_id_to_pid_to_map: dict<br/>(prefixed_client_id → prefixed_pid)"]
    RedisKey["_active_workers_key<br/>'{APP_PORT}|active-processes'"]
    Thread["_cleanup_thread<br/>(daemon thread)"]
    
    PM --> Workers
    PM --> PidMap
    PM --> ClientMap
    PM --> RedisKey
    PM --> Thread
    
    Thread -.->|"continuously cleans"| Workers
```

The `ProcessManager` initializes with:
- `_workers`: List of active `Process` objects [jesse/services/multiprocessing.py:45]().
- `_pid_to_client_id_map`: Mapping between PIDs and client IDs [jesse/services/multiprocessing.py:46]().
- `_active_workers_key`: Redis key for the set of active client IDs [jesse/services/multiprocessing.py:53]().
- `_cleanup_thread`: Background daemon thread that cleans up finished workers [jesse/services/multiprocessing.py:54-55]().

Sources: [jesse/services/multiprocessing.py:43-56]()

### Core Methods

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `add_task()` | `function, *args` | Spawns a new worker process executing `function`. First arg must be `client_id`. [jesse/services/multiprocessing.py:75-83]() |
| `cancel_process()` | `client_id` | Removes `client_id` from Redis active set, signaling worker to terminate. [jesse/services/multiprocessing.py:95-96]() |
| `get_client_id()` | `pid` | Retrieves client_id for a given PID. [jesse/services/multiprocessing.py:85-90]() |
| `get_pid()` | `client_id` | Retrieves PID for a given client_id. [jesse/services/multiprocessing.py:92-93]() |
| `flush()` | None | Terminates all workers, force-kills if needed, and resets state. [jesse/services/multiprocessing.py:98-115]() |
| `active_workers` | Property | Returns set of active client IDs from Redis. [jesse/services/multiprocessing.py:140-145]() |

Sources: [jesse/services/multiprocessing.py:75-145]()

---

## Process Class

The `Process` class extends `mp.Process` to provide custom exception handling.

### Exception Handling Wrapper

```mermaid
graph TB
    ProcessRun["Process.run()<br/>jesse/services/multiprocessing.py"]
    Try["try:<br/>mp.Process.run()"]
    Catch["except Exception as e"]
    CheckTermination{"e.__name__ == 'Termination'?"}
    PublishTermination["sync_publish('termination', {})"]
    TerminateApp["jh.terminate_app()"]
    PublishException["sync_publish('exception', {<br/>error, traceback})"]
    TerminateSession["terminate_session()"]
    
    ProcessRun --> Try
    Try --> Catch
    Catch --> CheckTermination
    CheckTermination -->|"Yes"| PublishTermination
    PublishTermination --> TerminateApp
    CheckTermination -->|"No"| PublishException
    PublishException --> TerminateSession
```

The `run()` method wraps the standard execution:
- If a `Termination` exception is caught, it publishes a 'termination' event and calls `jh.terminate_app()` [jesse/services/multiprocessing.py:25-27]().
- For other exceptions, it publishes the error and traceback via `sync_publish()` and calls `terminate_session()` [jesse/services/multiprocessing.py:29-40]().

Sources: [jesse/services/multiprocessing.py:17-41]()

---

## Process Lifecycle

### Cooperative Termination

The termination mechanism is cooperative. Workers periodically check their status in Redis:
1. Frontend/Controller calls `cancel_process(client_id)` which performs `srem` on the active set [jesse/services/multiprocessing.py:95-96]().
2. The worker process, often using a `Timeloop` job, calls `is_process_active(client_id)` [jesse/services/redis.py:73-77]().
3. If `is_process_active()` returns `False`, the worker raises `exceptions.Termination` [jesse/modes/import_candles_mode/__init__.py:74-75]().
4. The `Process.run()` wrapper catches this and exits cleanly [jesse/services/multiprocessing.py:25-27]().

Sources: [jesse/services/multiprocessing.py:95-96](), [jesse/services/redis.py:73-77](), [jesse/modes/import_candles_mode/__init__.py:70-75]()

### Background Cleanup

The `_cleanup_finished_workers()` method runs every 5 seconds [jesse/services/multiprocessing.py:138]():
1. It iterates through `_workers`.
2. For processes where `is_alive()` is `False`, it calls `join()` and `close()` [jesse/services/multiprocessing.py:126-127]().
3. It removes the process from the internal list and removes the `client_id` from the Redis active set [jesse/services/multiprocessing.py:128-132]().

Sources: [jesse/services/multiprocessing.py:117-138]()

### Force Termination (Flush)

When `flush()` is called:
1. It calls `w.terminate()` for every worker [jesse/services/multiprocessing.py:102]().
2. It waits up to 3 seconds for graceful exit [jesse/services/multiprocessing.py:104]().
3. If still alive, it uses `os.kill(w.pid, signal.SIGKILL)` [jesse/services/multiprocessing.py:109]().

Sources: [jesse/services/multiprocessing.py:98-115]()

---

## Redis Integration

### Process State Tracking

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| Active Set | `_active_workers_key` | Redis Set storing active `client_id` strings. [jesse/services/multiprocessing.py:53]() |
| Status Check | `is_process_active()` | Checks if a `client_id` exists in the active set. [jesse/services/redis.py:73-77]() |
| Event Publishing | `sync_publish()` | Publishes JSON-encoded events to `{APP_PORT}:channel:1`. [jesse/services/redis.py:31-52]() |
| Import Progress | `_store_import_progress()` | Persists specific progress metadata for candle imports. [jesse/modes/import_candles_mode/__init__.py:29-48]() |

### Data Flow for Candle Import Progress

```mermaid
sequenceDiagram
    participant Worker as import_candles_mode.run
    participant PB as Progressbar
    participant Redis as sync_redis
    
    Worker->>PB: update()
    Worker->>Worker: _store_import_progress(client_id, current, eta, date)
    Worker->>Redis: set(key, json_data, ex=86400)
    Note over Redis: Key: {PORT}|candle-import-progress|{client_id}
```

In `import_candles_mode`, progress is persisted using `_store_import_progress()` which writes to a Redis key with a 24-hour TTL [jesse/modes/import_candles_mode/__init__.py:29-48](). This allows other services (like MCP or Dashboard) to fetch detailed progress (percent, ETA, current date) via the `candle_import_progress_key` [jesse/modes/import_candles_mode/__init__.py:25-26]().

Sources: [jesse/modes/import_candles_mode/__init__.py:25-48](), [jesse/services/redis.py:1-78]()

---

## Implementation Details

### Start Method
Jesse explicitly sets the multiprocessing start method to `'spawn'` [jesse/services/multiprocessing.py:14](). This ensures a fresh resources environment for each process, avoiding shared state issues with database connections and file descriptors.

### Exception Handler Registration
Worker processes call `register_custom_exception_handler()` [jesse/services/failure.py:11-48](). This function:
- Sets `threading.excepthook` to catch exceptions in sub-threads [jesse/services/failure.py:48]().
- Publishes exceptions to Redis so the frontend can display them [jesse/services/failure.py:42-45]().
- Updates the live session status in the database if applicable [jesse/services/failure.py:32-38]().

Sources: [jesse/services/multiprocessing.py:14](), [jesse/services/failure.py:11-59]()

### Progress Tracking
The `Progressbar` class [jesse/services/progressbar.py:6-54]() calculates:
- `current`: Percentage completion [jesse/services/progressbar.py:30-33]().
- `estimated_remaining_seconds`: ETA based on moving average execution times [jesse/services/progressbar.py:46-50]().

Sources: [jesse/services/progressbar.py:6-54]()

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/services/report.py](jesse/services/report.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



## Purpose and Scope

This page documents the core infrastructure services that support the Jesse trading framework. These services manage configuration, logging, database persistence, and real-time communication via Redis. They provide a unified foundation for all execution modes including backtesting, optimization, and live trading.

For detailed information about specific infrastructure subsystems, see:
- **[Configuration System](#13.1)** — Structure of `config.py`, `ENV_VALUES`, and runtime configuration management.
- **[Logging and Notifications](#13.2)** — Multi-mode logging, file storage, and external notification drivers (Telegram, Discord, Slack).
- **[Database and Migrations](#13.3)** — PostgreSQL connection management and the automated schema migration system.
- **[Redis Integration](#13.4)** — Pub/Sub messaging, process tracking, and real-time communication patterns.

---

## Infrastructure Architecture

Jesse's infrastructure is built on a set of singleton services and utility modules that coordinate data flow between the core trading engine, the database, and external interfaces like the Web Dashboard or AI agents.

### System Component Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Environment (.env)"]
        Logs["System Logs"]
        MarketData["Historical Candles"]
        RealTime["Real-time Updates"]
    end

    subgraph "Code Entity Space"
        ENV["ENV_VALUES<br/>jesse/services/env.py"]
        ConfigDict["config singleton<br/>jesse/config.py"]
        Logger["Logger Service<br/>jesse/services/logger.py"]
        DB["Database Class<br/>jesse/services/db.py"]
        Redis["sync_redis / async_redis<br/>jesse/services/redis.py"]
        Migrator["Migrator Service<br/>jesse/services/migrator.py"]
    end

    UserConfig --> ENV
    ENV --> ConfigDict
    ENV --> DB
    ENV --> Redis
    Logs --> Logger
    MarketData --> DB
    RealTime --> Redis
    DB --> Migrator
```
**Diagram: Infrastructure Component Mapping**

Sources: [jesse/config.py:8-103](), [jesse/services/db.py:7-55](), [jesse/services/redis.py:12-28](), [jesse/services/logger.py:8-34]()

---

## Configuration System

The configuration service manages a global `config` dictionary [jesse/config.py:8]() that dictates framework behavior. It is initialized from default values and `ENV_VALUES` [jesse/services/env.py](), then refined at runtime based on the execution mode.

| Component | Role | Source |
|-----------|------|--------|
| `config` | Global dictionary holding strategy, exchange, and app settings | [jesse/config.py:8-103]() |
| `set_config()` | Updates the global config based on dashboard or CLI input | [jesse/config.py:116-172]() |
| `reset_config()`| Restores configuration to its initial state using `backup_config` | [jesse/config.py:173-178]() |

For details, see [Configuration System](#13.1).

---

## Logging and Notifications

Jesse implements a multi-channel logging system that handles standard information, errors, and raw exchange communications. In live mode, logs are persisted to the database and broadcast via Redis.

### Logging Flow

```mermaid
graph LR
    subgraph "Input"
        Info["logger.info()"]
        Error["logger.error()"]
        Exc["report_exception()"]
    end

    subgraph "Processing"
        Store["store.logs"]
        Pub["sync_publish()"]
    end

    subgraph "Output"
        File["storage/logs/*.txt"]
        RChannel["Redis Channel"]
        DBLog["Log Model (PostgreSQL)"]
        Notify["notifier.notify()"]
    end

    Info --> Store
    Info --> File
    Info --> Pub
    Pub --> RChannel
    Error --> Notify
    Error --> DBLog
    Exc --> DBLog
```
**Diagram: Log Data Flow**

Sources: [jesse/services/logger.py:51-81](), [jesse/services/logger.py:84-117](), [jesse/services/notifier.py:56-68]()

The **Notification Service** [jesse/services/notifier.py:9-53]() runs a background loop using `Timeloop` to process a `MSG_QUEUE`. It supports Telegram, Discord, and Slack drivers [jesse/services/notifier.py:70-126]().

For details, see [Logging and Notifications](#13.2).

---

## Database and Migrations

Jesse uses PostgreSQL for persisting historical candles, trades, logs, and session metadata. The `Database` class [jesse/services/db.py:7-55]() manages connection pooling with specific keepalive options to maintain stability.

### Persistence Management
- **Connection**: Managed via `playhouse.postgres_ext.PostgresqlExtDatabase` [jesse/services/db.py:1-49]().
- **Migrations**: The `migrator.py` service [jesse/services/migrator.py:6-38]() automatically checks for schema updates and applies changes to tables like `candle`, `closedtrade`, and `order`.
- **Models**: High-level models (e.g., `Candle`, `Order`, `Log`) are mapped to database tables via Peewee ORM [jesse/services/migrator.py:35-36]().

For details, see [Database and Migrations](#13.3).

---

## Redis Integration

Redis serves as the central nervous system for inter-process communication (IPC) and real-time state broadcasting.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| **Pub/Sub** | `sync_publish()` / `async_publish()` | Broadcasts events (logs, price updates, metrics) to the dashboard [jesse/services/redis.py:31-70](). |
| **Process Tracking** | `is_process_active()` | Monitors the lifecycle of workers using Redis sets [jesse/services/redis.py:73-77](). |
| **Process Manager** | `ProcessManager` | Coordinates multiprocessing workers and tracks them via `active-processes` key [jesse/services/multiprocessing.py:43-148](). |
| **Import Status** | `_store_import_progress()` | Persists candle import progress for real-time reporting [jesse/modes/import_candles_mode/__init__.py:29-47](). |

For details, see [Redis Integration](#13.4).

---

## Reporting and System Info

The `report.py` service [jesse/services/report.py:1-238]() acts as an aggregator, pulling data from the `store` and `router` to generate snapshots of the system state.

- **`positions()`**: Aggregates open position data across all routes [jesse/services/report.py:17-40]().
- **`livetrade()`**: Provides a high-level summary of the current live session, including PNL and balance [jesse/services/report.py:78-137]().
- **`get_general_info()`**: Collects system-level data such as Jesse version, Python version, and CPU cores for the dashboard [jesse/services/general_info.py:8-131]().

Sources: [jesse/services/report.py:1-238](), [jesse/services/general_info.py:8-131]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [jesse/config.py](jesse/config.py)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [jesse/services/report.py](jesse/services/report.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



## Purpose and Scope

The Configuration System manages all runtime settings and environment variables for the Jesse trading framework. It provides a centralized configuration dictionary (`config`) and environment variables (`ENV_VALUES`) that control behavior across all execution modes, exchange integrations, and system services.

For information about specific mode configurations (backtest, live, optimize), see [Execution Modes](#7). For exchange-specific settings, see [Exchange Configuration](#6.1).

---

## Configuration Architecture

The configuration system consists of two primary components that work together to provide settings throughout the application:

Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env File<br/>Database, Redis, API tokens"]
        ExchangeInfo["exchange_info<br/>jesse/info.py<br/>Exchange metadata"]
        RuntimeSettings["Runtime Settings<br/>From CLI/API calls"]
    end
    
    subgraph "Configuration Objects"
        ENV_VALUES["ENV_VALUES dict<br/>jesse/services/env.py<br/>Environment variables"]
        ConfigDict["config dict<br/>jesse/config.py<br/>Global configuration"]
        BackupConfig["backup_config<br/>Immutable copy"]
    end
    
    subgraph "Configuration Functions"
        SetConfig["set_config(conf)<br/>Update config by mode"]
        ResetConfig["reset_config()<br/>Restore from backup"]
        GetConfig["jh.get_config(path, default)<br/>Access nested values"]
    end
    
    subgraph "Consumers"
        Strategies["Strategy Instances"]
        Services["Services<br/>Cache, Logger, Metrics"]
        Modes["Execution Modes<br/>Backtest, Live, Optimize"]
        Exchanges["Exchange Models"]
    end
    
    EnvFile -->|"load_dotenv()"| ENV_VALUES
    ExchangeInfo -->|"Module init"| ConfigDict
    RuntimeSettings --> SetConfig
    
    SetConfig --> ConfigDict
    ResetConfig --> BackupConfig
    BackupConfig -.->|"Restore"| ConfigDict
    
    ConfigDict --> GetConfig
    ENV_VALUES --> Services
    ENV_VALUES --> Modes
    
    GetConfig --> Strategies
    GetConfig --> Services
    GetConfig --> Modes
    ConfigDict --> Exchanges
```

**Sources:** [jesse/config.py:1-179](), [jesse/services/env.py:1-53]()

---

## The config Dictionary

The global `config` dictionary defined in `jesse/config.py` is the primary configuration store, organized into two main sections: `env` for user-configurable environment settings and `app` for runtime application state.

### Structure and Sections

| Section | Purpose | Mutability | Example Keys |
|---------|---------|-----------|--------------|
| `config['env']` | User environment settings | Modified by `set_config()` | `exchanges`, `logging`, `optimization`, `data` |
| `config['app']` | Runtime application state | Modified throughout execution | `trading_mode`, `debug_mode`, `considering_symbols` |

### The 'env' Section

The `env` section contains primary subsections for infrastructure and simulation parameters:

**Caching Configuration:**
```python
'caching': {
    'driver': 'pickle'
}
```

**Logging Configuration:**
Controls the verbosity of the framework during execution.
```python
'logging': {
    'strategy_execution': True,
    'order_submission': True,
    'order_cancellation': True,
    'order_execution': True,
    'position_opened': True,
    'position_increased': True,
    'position_reduced': True,
    'position_closed': True,
    'shorter_period_candles': False,
    'trading_candles': True,
    'balance_update': True,
    'exchange_ws_reconnection': True
}
```

**Exchange Configuration:**
Initialized with defaults and metadata from `exchange_info`.
```python
'exchanges': {
    exchanges.SANDBOX: {
        'fee': 0,
        'type': 'futures',
        'futures_leverage_mode': 'cross',
        'futures_leverage': 1,
        'balance': 10_000,
    },
}
```

**Optimization Configuration:**
Settings for the Optuna-based hyperparameter search.
```python
'optimization': {
    'objective_function': 'sharpe',
    'trials': 200,
    'best_candidates_count': 20,
}
```

**Data Configuration:**
```python
'data': {
    'warmup_candles_num': 240,
    'generate_candles_from_1m': False,
    'persistency': True,
}
```

**Sources:** [jesse/config.py:8-70]()

### The 'app' Section

The `app` section stores runtime state and registration of active trading components:

```python
'app': {
    'considering_symbols': [],
    'trading_symbols': [],
    'considering_timeframes': [],
    'trading_timeframes': [],
    'considering_exchanges': [],
    'trading_exchanges': [],
    'considering_candles': [],
    'live_drivers': {},
    'trading_mode': '',
    'debug_mode': False,
    'is_unit_testing': False,
}
```

**Sources:** [jesse/config.py:72-102]()

### Initialization Process

The config dictionary is initialized through a multi-step process at module load time:

Title: Configuration Initialization Flow
```mermaid
sequenceDiagram
    participant Module as "jesse/config.py"
    participant ExchangeInfo as "exchange_info"
    participant Config as "config dict"
    participant Backup as "backup_config"
    
    Note over Module: Module import begins
    Module->>Config: Create with default values
    Note over Config: env and app sections populated
    
    Module->>ExchangeInfo: Read exchange metadata
    loop For each exchange in exchange_info
        ExchangeInfo->>Config: Add to config['env']['exchanges']
        Note over Config: Set fee, type, leverage defaults
    end
    
    Module->>Backup: Create copy of config
    Note over Backup: Immutable snapshot for reset_config()
    
    Note over Module: Module ready for import
```

**Sources:** [jesse/config.py:105-179]()

---

## Environment Variables (ENV_VALUES)

The `ENV_VALUES` dictionary in `jesse/services/env.py` contains environment-specific settings loaded from the `.env` file, primarily used for infrastructure configuration (PostgreSQL, Redis) and API ports.

### Loading Process

Title: Environment Variable Loading Logic
```mermaid
graph LR
    DotEnvFile[".env File"]
    LoadDotenv["load_dotenv()"]
    DotenvValues["dotenv_values()"]
    ENV_VALUES["ENV_VALUES dict"]
    Validation["Validation Logic"]
    
    DotEnvFile -->|"Unit Testing"| TestDefaults["Hardcoded Test Values"]
    DotEnvFile -->|"Jesse Project"| LoadDotenv
    LoadDotenv --> DotenvValues
    DotenvValues --> ENV_VALUES
    TestDefaults --> ENV_VALUES
    ENV_VALUES --> Validation
    Validation -->|"Missing .env"| Error1["jh.error() & os._exit(1)"]
    Validation -->|"Empty PASSWORD"| Error2["EnvironmentError"]
```

**Sources:** [jesse/services/env.py:9-50]()

### Required Environment Variables

| Variable | Purpose | Default/Example | Required |
|----------|---------|---------------|----------|
| `POSTGRES_HOST` | Database server address | `127.0.0.1` | Yes |
| `POSTGRES_NAME` | Database name | `jesse_db` | Yes |
| `POSTGRES_PORT` | Database port | `5432` | Yes |
| `POSTGRES_USERNAME` | Database username | `jesse_user` | Yes |
| `POSTGRES_PASSWORD` | Database password | `password` | Yes |
| `REDIS_HOST` | Redis server address | `localhost` | Yes |
| `REDIS_PORT` | Redis port | `6379` | Yes |
| `REDIS_DB` | Redis database number | `0` | Yes |
| `PASSWORD` | Application password | User-defined | Yes |
| `APP_PORT` | Web server port | `3000` | Yes |
| `LSP_PORT` | Language server port | `9001` | No |
| `MCP_PORT` | Model Context Protocol port | `9002` | No |
| `IS_DEV_ENV` | Development mode flag | `TRUE` | No |

**Sources:** [jesse/services/env.py:11-25]()

---

## Configuration Functions

### set_config(conf: dict)

The `set_config()` function updates the global `config` dictionary based on the execution mode and user-provided configuration. It handles different requirements for Optimization, Backtesting, and Live trading.

Title: set_config Implementation Flow
```mermaid
graph TB
    SetConfigCall["set_config(conf)"]
    CheckMode{"Execution Mode?"}
    
    SetConfigCall --> CheckMode
    
    CheckMode -->|"jh.is_optimizing()"| OptimizeSettings["Set optimization settings<br/>objective_function<br/>warmup_candles_num<br/>trials<br/>best_candidates_count"]
    
    CheckMode -->|"Backtest or Live"| BacktestLiveSettings["Set common settings<br/>warmup_candles_num<br/>logging config<br/>exchange configs"]
    
    BacktestLiveSettings --> LiveCheck{"jh.is_live()?"}
    LiveCheck -->|"Yes"| LiveSettings["Set live-specific<br/>notifications<br/>persistency<br/>generate_candles_from_1m"]
    LiveCheck -->|"No"| Done
    
    OptimizeSettings --> Done["Config updated"]
    LiveSettings --> Done
    
    Done --> SetIdentifier["Set config['env']['identifier'] = 'main'"]
```

**Backtest and Live Mode Exchange Logic:**
When configuring exchanges, `set_config` handles a fallback for exchange names to support both dashboard payloads and direct dictionary-keyed configs from scripted callers.
```python
for key, e in conf['exchanges'].items():
    name = e.get('name') or key
    if not jh.is_live() and e['type']:
        exchange_type = e['type']
    else:
        exchange_type = get_exchange_type(name)
    config['env']['exchanges'][name] = {
        'fee': float(e['fee']),
        'type': exchange_type,
        'balance': float(e['balance'])
    }
```

**Sources:** [jesse/config.py:116-171]()

### reset_config()

Restores the global `config` dictionary to its initial state from the `backup_config` snapshot. This is essential for maintaining clean state between multiple backtests or optimization trials.

```python
def reset_config() -> None:
    global config
    config = backup_config.copy()
```

**Sources:** [jesse/config.py:173-175]()

---

## Language Server (LSP) Configuration

The system also manages configuration for the Python Language Server used in the strategy editor. This is exposed via the `lsp_controller.py`.

### LSP Configuration Discovery
The `get_lsp_config` endpoint retrieves the WebSocket port from `ENV_VALUES` or defaults to `9001`. It also checks platform compatibility for features like formatting.

```python
@router.get("")
def get_lsp_config(authorization: Optional[str] = Header(None))->JSONResponse:
    # ... auth check ...
    from jesse.services.env import ENV_VALUES
    isFormattingAvailable = get_os() != 'windows'
    
    return JSONResponse(
        {'ws_port': ENV_VALUES['LSP_PORT'] if 'LSP_PORT' in ENV_VALUES else LSP_DEFAULT_PORT,
         'ws_path':'/lsp',
         'is_formatting_available': isFormattingAvailable}, status_code=200)
```

**Sources:** [jesse/controllers/lsp_controller.py:10-24](), [jesse/services/lsp.py:11]()

---

## Configuration Validation and Persistence

### Environment Validation
The system performs strict validation on startup in `jesse/services/env.py`. If the `.env` file is missing, the application terminates with a descriptive error message directing the user to run `jesse make-project`.

**Sources:** [jesse/services/env.py:33-49]()

### Config in Reporting
The configuration is often referenced in reporting services to describe the current session's parameters, such as debug mode or paper trading status.

```python
def livetrade():
    # ...
    return {
        # ...
        'debug_mode': str(config['app']['debug_mode']),
        'paper_mode': str(jh.is_paper_trading()),
        # ...
    }
```

**Sources:** [jesse/services/report.py:78-137]()

---

# Page: Logging and Notifications

# Logging and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



## Purpose and Scope

This document describes Jesse's logging and notification infrastructure, which provides multi-channel logging across different execution modes and real-time notifications to external services. The logging system writes to files, stores logs in the database during live trading, and publishes events via Redis for WebSocket delivery to the dashboard. The notification system sends alerts to Telegram, Discord, and Slack through a queue-based architecture.

For information about Redis pub/sub integration and WebSocket communication, see [WebSocket and Real-time Communication](#9.3). For configuration of notification settings, see [Configuration System](#13.1).

---

## System Architecture Overview

The logging and notification system consists of two primary services that work together to provide comprehensive monitoring and alerting capabilities across all operational modes.

Title: Logging and Notification Data Flow
```mermaid
graph TB
    subgraph "Application Layer"
        Strategy["Strategy Execution"]
        Broker["Broker Service"]
        Exchange["Exchange Drivers"]
        Modes["Execution Modes<br/>(Backtest/Live/Optimize)"]
    end
    
    subgraph "Logger Service"
        LoggerAPI["logger.info()<br/>logger.error()"]
        LoggerDict["LOGGERS Dict<br/>logging.Logger instances"]
        LogFile["File Handlers<br/>storage/logs/"]
        LogStore["store.logs.info<br/>store.logs.errors"]
    end
    
    subgraph "Notifier Service"
        NotifyAPI["notify()"]
        MsgQueue["MSG_QUEUE<br/>List"]
        Timeloop["Timeloop Worker<br/>0.5s interval"]
        Drivers["Notification Drivers"]
    end
    
    subgraph "Storage & Communication"
        Redis["Redis sync_publish()<br/>info_log, error_log channels"]
        DB["PostgreSQL<br/>store_log_into_db()"]
        NotifKeys["NotificationApiKeys<br/>Credentials"]
    end
    
    subgraph "External Services"
        Telegram["Telegram Bot API"]
        Discord["Discord Webhook"]
        Slack["Slack Webhook"]
        Custom["Custom Webhooks"]
    end
    
    Strategy --> LoggerAPI
    Broker --> LoggerAPI
    Exchange --> LoggerAPI
    Modes --> LoggerAPI
    
    LoggerAPI --> LoggerDict
    LoggerDict --> LogFile
    LoggerAPI --> LogStore
    LoggerAPI --> Redis
    LoggerAPI --> DB
    LoggerAPI --> NotifyAPI
    
    NotifyAPI --> MsgQueue
    MsgQueue --> Timeloop
    Timeloop --> NotifKeys
    NotifKeys --> Drivers
    
    Drivers --> Telegram
    Drivers --> Discord
    Drivers --> Slack
    Drivers --> Custom
```

**Sources:** [jesse/services/logger.py:1-118](), [jesse/services/notifier.py:1-150]()

---

## Logger Service Architecture

The logger service is implemented in [jesse/services/logger.py]() and provides mode-aware logging with multiple destinations based on the execution context.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `LOGGERS` | `dict` | Registry of Python `logging.Logger` instances keyed by name [jesse/services/logger.py:8]() |
| `_init_main_logger()` | Function | Initializes mode-specific logger with file handler [jesse/services/logger.py:11]() |
| `info()` | Function | Logs informational messages [jesse/services/logger.py:51]() |
| `error()` | Function | Logs errors with automatic notification [jesse/services/logger.py:84]() |
| `log_exchange_message()` | Function | Logs raw exchange API messages (live mode) [jesse/services/logger.py:119]() |
| `log_optimize_mode()` | Function | Logs optimization trial progress with Ray worker detection [jesse/services/logger.py:142]() |

### Logger Initialization Flow

Title: Logger Service Initialization (Code Entity Mapping)
```mermaid
graph TD
    Start["logger.info() or logger.error()"]
    CheckLogger{"jh.app_mode() in<br/>LOGGERS dict?"}
    CheckMode{"Mode requires logger?<br/>(live or debug backtest)"}
    InitLogger["_init_main_logger()"]
    MakeDirs["jh.make_directory():<br/>live-mode/<br/>backtest-mode/<br/>optimize-mode/"]
    GetMode["Determine Filename:<br/>jh.is_live() → live-mode<br/>jh.is_backtesting() → backtest-mode"]
    CreateLogger["logging.getLogger(jh.app_mode())<br/>logging.FileHandler(filename)"]
    AddToDict["LOGGERS[jh.app_mode()] = new_logger"]
    Log["logger.info(msg)"]
    
    Start --> CheckLogger
    CheckLogger -->|No| CheckMode
    CheckLogger -->|Yes| Log
    CheckMode -->|Yes| InitLogger
    CheckMode -->|No| Log
    InitLogger --> MakeDirs
    MakeDirs --> GetMode
    GetMode --> CreateLogger
    CreateLogger --> AddToDict
    AddToDict --> Log
```

**Sources:** [jesse/services/logger.py:11-35](), [jesse/services/logger.py:51-54]()

### Log Storage Locations

The logger writes to different destinations based on execution mode and message severity:

| Destination | Condition | Format |
|-------------|-----------|--------|
| **File System** | Mode-specific [jesse/services/logger.py:20-29]() | `storage/logs/{mode}/{session_id}.txt` |
| **In-Memory Store** | All modes [jesse/services/logger.py:66]() | `store.logs.info` or `store.logs.errors` |
| **Redis Pub/Sub** | Live or debug backtest [jesse/services/logger.py:69]() | Channels: `info_log`, `error_log` |
| **PostgreSQL** | Live mode only [jesse/services/logger.py:78]() | `Log` table via `store_log_into_db()` |

**Sources:** [jesse/services/logger.py:11-35](), [jesse/services/logger.py:51-82](), [jesse/services/logger.py:84-118]()

---

## Log Message Processing

### Info Log Flow

The `info()` function at [jesse/services/logger.py:51-82]() creates a structured log dictionary and distributes it to the store, Redis, and local files.

```python
log_dict = {
    'id': log_id,
    'session_id': store.app.session_id,
    'timestamp': jh.now_to_timestamp(),
    'message': msg
}
```

**Sources:** [jesse/services/logger.py:58-64]()

### Error Log Flow

Error logging at [jesse/services/logger.py:84-118]() follows a similar pattern but with enhanced notification behavior:

1. Error logs are also logged as info logs via `info(msg)` [jesse/services/logger.py:89]().
2. In live mode, errors automatically trigger notifications if `env.notifications.events.errors` is enabled [jesse/services/logger.py:102]().
3. Error messages are prefixed with `ERROR:\n` in notifications [jesse/services/logger.py:103]().
4. Redis pub/sub uses the `error_log` channel [jesse/services/logger.py:105]().

**Sources:** [jesse/services/logger.py:84-118]()

---

## Notification Service Architecture

The notifier service at [jesse/services/notifier.py]() implements an asynchronous queue-based notification system using the `Timeloop` library.

### Queue-Based Architecture

Title: Notifier Service Queue and Drivers
```mermaid
graph LR
    subgraph "Producer"
        Logger["logger.error()"]
        NotifyFunc["notify(msg, webhook)"]
    end
    
    subgraph "Queue System"
        MsgQueue["MSG_QUEUE<br/>List[dict]"]
        Format["_format_msg()<br/>Escape underscores"]
        Length["Truncate to<br/>2000 chars"]
    end
    
    subgraph "Consumer"
        Timeloop["Timeloop @tl.job<br/>0.5s interval"]
        Pop["MSG_QUEUE.pop(0)"]
        GetKeys["get_notification_api_key()"]
        Route["Route by driver type"]
    end
    
    subgraph "Drivers"
        Telegram["_telegram()"]
        Discord["_discord()"]
        Slack["_slack()"]
        Custom["_custom_channel_notification()"]
    end
    
    Logger --> NotifyFunc
    NotifyFunc --> Format
    Format --> Length
    Length --> MsgQueue
    
    MsgQueue --> Timeloop
    Timeloop --> Pop
    Pop --> GetKeys
    GetKeys --> Route
    
    Route --> Telegram
    Route --> Discord
    Route --> Slack
    Route --> Custom
```

**Sources:** [jesse/services/notifier.py:6-67](), [jesse/services/notifier.py:9-53]()

### Notification Flow Control

The `start_notifier_loop()` function at [jesse/services/notifier.py:9-53]() creates a Timeloop job that polls `MSG_QUEUE` every 0.5 seconds. It retrieves keys via `get_notification_api_key()` [jesse/services/notifier.py:27]() and routes to specific drivers.

**Sources:** [jesse/services/notifier.py:9-53]()

---

## Supported Notification Channels

### Telegram Integration
The `_telegram()` function [jesse/services/notifier.py:70-88]() sends messages via the Telegram Bot API using `requests.get`. It requires `bot_token` and `chat_id`.

### Discord Integration
The `_discord()` function [jesse/services/notifier.py:90-104]() uses Discord webhooks via `requests.post`.

### Slack Integration
The `_slack()` function [jesse/services/notifier.py:107-126]() sends a JSON payload to Slack webhooks.

### Custom Webhook Support
The `_custom_channel_notification()` function [jesse/services/notifier.py:128-138]() automatically detects the driver (Slack or Discord) based on the URL prefix.

**Sources:** [jesse/services/notifier.py:70-138]()

---

## specialized Logging Modes

### Optimization and Monte Carlo
Both `log_optimize_mode()` [jesse/services/logger.py:142]() and `log_monte_carlo()` [jesse/services/logger.py:183]() handle multi-processing awareness. They detect if they are running inside a **Ray worker process** [jesse/services/logger.py:151-161]() and avoid creating redundant file loggers that would conflict with the main process.

### Raw Exchange Logging
`log_exchange_message()` [jesse/services/logger.py:119-139]() creates a separate log file specifically for raw API communication, useful for debugging driver issues.

**Sources:** [jesse/services/logger.py:119-204]()

---

## Reporting and Exception Management

Jesse provides a mechanism to report exceptions and attach logs to the central Jesse API.

### Exception Reporting Flow
The `report_exception()` function in [jesse/services/jesse_trade.py:29-88]() performs the following:
1. Identifies the log path based on the execution mode [jesse/services/jesse_trade.py:36-44]().
2. Attaches the log file and exchange log if `attach_logs` is true [jesse/services/jesse_trade.py:47-51]().
3. Gathers system info (OS, Python version, Jesse version) [jesse/services/jesse_trade.py:58-64]().
4. Sends a POST request to `JESSE_API_URL + '/exception'` with the traceback and files [jesse/services/jesse_trade.py:75-80]().

**Sources:** [jesse/services/jesse_trade.py:29-88]()

---

## Configuration and State

Notification settings are managed through the `AppState` [jesse/store/state_app.py:6]().
- `set_notifications_api_key(id)`: Loads the `NotificationApiKeys` model from the database [jesse/store/state_app.py:34-42]().
- `env.notifications.enabled`: Global toggle checked by drivers [jesse/services/notifier.py:73]().

**Sources:** [jesse/store/state_app.py:23-42](), [jesse/services/notifier.py:73-74]()

---

# Page: Database and Migrations

# Database and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/config_controller.py](jesse/controllers/config_controller.py)
- [jesse/controllers/live_controller.py](jesse/controllers/live_controller.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/models/ExchangeApiKeys.py](jesse/models/ExchangeApiKeys.py)
- [jesse/models/NotificationApiKeys.py](jesse/models/NotificationApiKeys.py)
- [jesse/models/__init__.py](jesse/models/__init__.py)
- [jesse/modes/exchange_api_keys.py](jesse/modes/exchange_api_keys.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/modes/notification_api_keys.py](jesse/modes/notification_api_keys.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/migrator.py](jesse/services/migrator.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)

</details>



## Purpose and Scope

This document explains Jesse's database infrastructure, including PostgreSQL connection management, schema migration system, and data persistence patterns. It covers the `Database` class that manages connections, the `Migrator` service that handles schema changes, and the patterns used to store candles and other trading data.

For information about specific database models and their schemas, see [Database Models and Persistence](#5.3). For details on how candles are imported and stored, see [Importing Historical Data](#5.2).

---

## Database Connection Architecture

Jesse uses PostgreSQL as its persistent storage layer, managed through a singleton `Database` class that provides connection lifecycle management with automatic keepalive configuration.

### Database Service Overview

```mermaid
graph TB
    subgraph "Database Service"
        DatabaseClass["Database<br/>jesse/services/db.py"]
        DBInstance["database singleton<br/>line 55"]
    end
    
    subgraph "Connection Configuration"
        ENVValues["ENV_VALUES<br/>POSTGRES_* vars"]
        Keepalives["Connection Options<br/>keepalives settings"]
    end
    
    subgraph "Connection State"
        OpenConn["open_connection()<br/>line 26-52"]
        CloseConn["close_connection()<br/>line 21-24"]
        IsOpen["is_open()<br/>line 16-19"]
        IsClosed["is_closed()<br/>line 11-14"]
    end
    
    subgraph "PostgreSQL Database"
        PGDatabase[("PostgresqlExtDatabase<br/>playhouse.postgres_ext")]
    end
    
    subgraph "Consumers"
        ImportMode["import_candles_mode<br/>line 65-66"]
        Migrator["migrator.run()<br/>line 16"]
        Models["Database Models<br/>Candle, Order, etc."]
    end
    
    ENVValues --> OpenConn
    Keepalives --> OpenConn
    OpenConn --> PGDatabase
    PGDatabase --> IsOpen
    PGDatabase --> IsClosed
    PGDatabase --> CloseConn
    
    DatabaseClass --> DBInstance
    DBInstance --> OpenConn
    DBInstance --> CloseConn
    
    ImportMode --> DBInstance
    Migrator --> DBInstance
    Models --> PGDatabase
```

**Sources:** [jesse/services/db.py:1-56](), [jesse/modes/import_candles_mode/__init__.py:65-66]()

### Connection Management

The `Database` class in [jesse/services/db.py:7-55]() provides a wrapper around `PostgresqlExtDatabase` from the Peewee ORM library. It maintains a single database connection instance stored in `self.db`.

| Method | Purpose | Returns |
|--------|---------|---------|
| `open_connection()` | Establishes PostgreSQL connection with keepalive settings | None |
| `close_connection()` | Closes the connection and sets `self.db` to None | None |
| `is_open()` | Checks if connection exists and is not closed | bool |
| `is_closed()` | Checks if connection is None or closed | bool |

### PostgreSQL Configuration

The connection is configured via environment variables loaded from the `.env` file. The required variables are:

| Variable | Purpose | Example |
|----------|---------|---------|
| `POSTGRES_NAME` | Database name | `jesse_db` |
| `POSTGRES_USERNAME` | Database user | `jesse_user` |
| `POSTGRES_PASSWORD` | Database password | `password123` |
| `POSTGRES_HOST` | Database host | `localhost` |
| `POSTGRES_PORT` | Database port | `5432` |
| `POSTGRES_SSLMODE` | SSL mode (optional) | `disable` or `require` |

**Sources:** [jesse/services/db.py:41-49]()

### Keepalive Configuration

Jesse configures PostgreSQL connection keepalives to maintain long-lived connections and detect broken connections:

```python
options = {
    "keepalives": 1,              # Enable TCP keepalives
    "keepalives_idle": 60,        # Wait 60s before sending first keepalive
    "keepalives_interval": 10,    # Send keepalive every 10s
    "keepalives_count": 5         # Close after 5 failed keepalives
}
```

This configuration means that if a connection is idle for 60 seconds, PostgreSQL will send a keepalive probe every 10 seconds. If 5 consecutive probes fail (50 seconds), the connection is considered dead and will be closed.

**Sources:** [jesse/services/db.py:34-39]()

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Mode as "Execution Mode<br/>(import/backtest)"
    participant DB as "database singleton"
    participant PG as "PostgresqlExtDatabase"
    participant Postgres as "PostgreSQL Server"
    
    Mode->>DB: open_connection()
    DB->>DB: Check if db is None
    alt db is None
        DB->>PG: Create PostgresqlExtDatabase
        Note over DB,PG: With ENV_VALUES config<br/>and keepalive options
        PG->>Postgres: Connect
        Postgres-->>PG: Connection established
        DB->>DB: self.db = connection
    else db exists
        DB->>Mode: Return (already connected)
    end
    
    Mode->>DB: Perform database operations
    DB->>PG: Query/Insert/Update
    PG->>Postgres: Execute SQL
    Postgres-->>PG: Results
    PG-->>DB: Results
    
    Mode->>DB: close_connection()
    DB->>PG: close()
    PG->>Postgres: Close connection
    DB->>DB: self.db = None
```

**Sources:** [jesse/services/db.py:21-52](), [jesse/modes/import_candles_mode/__init__.py:65-66]()

---

## Migration System

Jesse's migration system automatically manages database schema changes across versions. It uses Peewee's `playhouse.migrate` module to add fields, modify types, create indexes, and perform other schema operations.

### Migrator Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        MigratorRun["migrator.run()<br/>jesse/services/migrator.py:6"]
    end
    
    subgraph "Migration Actions"
        MigrationEnum["migration_actions<br/>jesse/enums/__init__.py"]
        Actions["ADD, DROP, RENAME,<br/>MODIFY_TYPE, ALLOW_NULL,<br/>DENY_NULL, ADD_INDEX,<br/>DROP_INDEX"]
    end
    
    subgraph "Table Migrations"
        Candle["_candle(migrator)<br/>line 41-51"]
        ClosedTrade["_closed_trade(migrator)<br/>line 61-75"]
        Order["_order(migrator)<br/>line 85-99"]
        OptimizationSession["_optimization_session(migrator)<br/>line 133-143"]
        MonteCarloSession["_monte_carlo_session(migrator)<br/>line 145-153"]
        OtherTables["_completed_trade, _log,<br/>_orderbook, _ticker,<br/>_trade, _exchange_api_keys"]
    end
    
    subgraph "Migration Execution"
        Migrate["_migrate(migrator, fields, columns, table)<br/>line 163-230"]
        PostgresMigrator["PostgresqlMigrator<br/>playhouse.migrate"]
    end
    
    subgraph "Database"
        Tables[("PostgreSQL Tables<br/>candle, order, etc.")]
        CreateTables["db.create_tables()<br/>line 36"]
    end
    
    MigratorRun --> MigrationEnum
    MigratorRun --> PostgresMigrator
    MigratorRun --> Candle
    MigratorRun --> ClosedTrade
    MigratorRun --> Order
    MigratorRun --> OptimizationSession
    MigratorRun --> MonteCarloSession
    MigratorRun --> OtherTables
    
    Candle --> Migrate
    ClosedTrade --> Migrate
    Order --> Migrate
    OptimizationSession --> Migrate
    MonteCarloSession --> Migrate
    OtherTables --> Migrate
    
    Migrate --> PostgresMigrator
    PostgresMigrator --> Tables
    
    MigratorRun --> CreateTables
    CreateTables --> Tables
```

**Sources:** [jesse/services/migrator.py:1-230]()

### Migration Actions

The migration system supports several types of schema modifications defined in the `migration_actions` enum:

| Action | Purpose | Required Fields |
|--------|---------|----------------|
| `ADD` | Add a new column | `name`, `type` |
| `DROP` | Remove an existing column | `name` |
| `RENAME` | Rename a column | `name`, `old_name` |
| `MODIFY_TYPE` | Change column data type | `name`, `type` |
| `ALLOW_NULL` | Make column nullable | `name`, `type` |
| `DENY_NULL` | Make column not nullable | `name`, `type` |
| `ADD_INDEX` | Create a new index | `indexes` (tuple), `is_unique` |
| `DROP_INDEX` | Remove an existing index | `indexes` (tuple) |

**Sources:** [jesse/services/migrator.py:10-13](), [jesse/services/migrator.py:164-165]()

### How Migrations Work

The migration system executes in this sequence:

1. **Open Database Connection** - [jesse/services/migrator.py:16]()
2. **Create PostgresqlMigrator** - [jesse/services/migrator.py:19]()
3. **Run Table Migrations** - Each table function defines its migration fields [jesse/services/migrator.py:21-32]()
4. **Create Initial Tables** - Ensures base tables exist using `safe=True` [jesse/services/migrator.py:35-36]()
5. **Close Database Connection** - [jesse/services/migrator.py:38]()

**Sources:** [jesse/services/migrator.py:6-40]()

### Example: Candle Table Migration

The candle table migration demonstrates adding a field and managing indexes:

```python
def _candle(migrator):
    fields = [
        {'action': migration_actions.ADD, 'name': 'timeframe', 'type': CharField(index=False, null=True)},
        {'action': migration_actions.DROP_INDEX, 'indexes': ('exchange', 'symbol', 'timestamp')},
        {'action': migration_actions.ADD_INDEX, 'indexes': ('exchange', 'symbol', 'timeframe', 'timestamp'), 'is_unique': True},
    ]

    if 'candle' in database.db.get_tables():
        candle_columns = database.db.get_columns('candle')
        _migrate(migrator, fields, candle_columns, 'candle')
```

This migration:
1. Adds a `timeframe` column to support multiple timeframes beyond just 1m.
2. Drops the old 3-column unique index.
3. Creates a new 4-column unique index that includes timeframe.

**Sources:** [jesse/services/migrator.py:41-51]()

### Index Management

Indexes are managed through special `ADD_INDEX` and `DROP_INDEX` actions. The system constructs index names by concatenating the table name with column names:

```python
indexes: list = database.db.get_indexes(table)
to_migrate_indexes: list = field['indexes']
to_migrate_indexes_str = f'{table}_'
for t in to_migrate_indexes:
    to_migrate_indexes_str += f'{t}_'
to_migrate_indexes_str = to_migrate_indexes_str[:-1]
```

The system checks if an index already exists before attempting to add it, and only drops indexes that currently exist.

**Sources:** [jesse/services/migrator.py:165-177]()

---

## Database Models and Tables

Jesse creates and migrates several database tables to store different types of trading data. Each table is defined as a Peewee model class.

### Core Tables

| Table Name | Model Class | Purpose | Migrated By |
|------------|-------------|---------|-------------|
| `candle` | `Candle` | OHLCV candlestick data | `_candle()` |
| `closedtrade` | `ClosedTrade` | Completed trades with session IDs | `_closed_trade()` |
| `order` | `Order` | Order records and statuses | `_order()` |
| `log` | `Log` | System logs | `_log()` |
| `optimizationsession` | `OptimizationSession` | Optimization run metadata | `_optimization_session()` |
| `montecarlosession` | `MonteCarloSession` | Monte Carlo run metadata | `_monte_carlo_session()` |
| `exchange_api_keys` | `ExchangeApiKeys` | Exchange API credentials | `_exchange_api_keys()` |
| `significancetestsession`| `SignificanceTestSession`| Significance testing metadata | `_significance_test_session()`|

**Sources:** [jesse/services/migrator.py:21-36](), [jesse/models/__init__.py:1-20]()

### Exchange API Keys Persistence

The `ExchangeApiKeys` model handles sensitive exchange credentials. It is automatically created if the database is open:

```python
class ExchangeApiKeys(peewee.Model):
    id = peewee.UUIDField(primary_key=True)
    exchange_name = peewee.CharField()
    name = peewee.CharField(unique=True)
    api_key = peewee.CharField()
    api_secret = peewee.CharField()
    additional_fields = peewee.TextField()
    created_at = peewee.DateTimeField()
```

The `additional_fields` column stores JSON-encoded strings for exchange-specific requirements like Passphrases or Sub-account names.

**Sources:** [jesse/models/ExchangeApiKeys.py:9-38](), [jesse/modes/exchange_api_keys.py:35-80]()

---

## Data Storage Patterns

### Connection Management in Import Mode

The `import_candles_mode` demonstrates the standard pattern for opening connections before execution:

```python
def run(...):
    # ... validation logic ...
    
    # open database connection
    from jesse.services.db import database
    database.open_connection()
    
    # ... import logic ...
```

**Sources:** [jesse/modes/import_candles_mode/__init__.py:50-67]()

### Conflict Prevention in Candle Imports

To optimize performance, Jesse checks for existing data before fetching from drivers:

```python
# prevent duplicates calls to boost performance
count = Candle.select().where(
    Candle.exchange == exchange,
    Candle.symbol == symbol,
    Candle.timeframe == '1m' or Candle.timeframe.is_null(),
    Candle.timestamp.between(temp_start_timestamp, temp_end_timestamp)
).count()
already_exists = count == driver.count
```

If `already_exists` is true, the system skips the network request and increments the `skipped_minutes` counter.

**Sources:** [jesse/modes/import_candles_mode/__init__.py:123-133]()

### Database Service Initialization

The database service is initialized as a singleton at module import time:

```python
database = Database()
```

This singleton pattern ensures:
1. Only one database connection pool exists per process.
2. All modules share the same connection instance via `from jesse.services.db import database`.
3. Connection state can be checked globally via `database.is_open()`.

**Sources:** [jesse/services/db.py:55](), [jesse/models/ExchangeApiKeys.py:3-7]()

---

# Page: Redis Integration

# Redis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)

</details>



## Purpose and Scope

This document explains how Jesse integrates Redis for inter-process communication and process lifecycle management. Redis serves two critical functions: (1) a pub/sub message broker for real-time updates between worker processes and the WebSocket server, and (2) a shared state store for tracking active processes across the application.

For information about the WebSocket server that consumes these Redis messages, see [WebSocket and Real-time Communication](#9.3). For details on how processes are spawned and managed, see [Process Management](#12.4).

Sources: [jesse/services/redis.py:1-78](), [jesse/services/multiprocessing.py:1-143]()

---

## Redis Clients and Initialization

Jesse maintains two Redis client instances to support different execution contexts:

| Client | Library | Type | Usage Context |
|--------|---------|------|---------------|
| `async_redis` | `aioredis` | Async | FastAPI endpoints, WebSocket handlers |
| `sync_redis` | `redis` | Synchronous | Worker processes, blocking operations |

Both clients are initialized at module import time if Jesse detects a valid project environment. The initialization checks `jh.is_jesse_project()` and excludes notebook environments via `jh.is_notebook()`.

Sources: [jesse/services/redis.py:22-28]()

### Initialization Flow

```mermaid
graph TB
    ModuleImport["Module Import<br/>jesse/services/redis.py"]
    EnvCheck{"is_jesse_project() &&<br/>!is_notebook()"}
    InitAsync["init_redis()<br/>aioredis.create_redis_pool()"]
    InitSync["sync_redis_lib.Redis()"]
    Clients["async_redis = pool<br/>sync_redis = client"]
    Skip["async_redis = None<br/>sync_redis = None"]
    
    ModuleImport --> EnvCheck
    EnvCheck -->|"True"| InitAsync
    EnvCheck -->|"False"| Skip
    InitAsync --> InitSync
    InitSync --> Clients
    
    style ModuleImport fill:#f9f9f9
    style Clients fill:#f9f9f9
```

**Diagram: Redis Client Initialization at Module Import**

The `init_redis()` function creates an asynchronous connection pool with configuration from `ENV_VALUES`:

- **Host:** `ENV_VALUES['REDIS_HOST']`
- **Port:** `ENV_VALUES['REDIS_PORT']`
- **Password:** `ENV_VALUES['REDIS_PASSWORD']` (optional)
- **Database:** `ENV_VALUES.get('REDIS_DB', 0)`

Sources: [jesse/services/redis.py:12-17]()

---

## Pub/Sub Messaging Architecture

Jesse uses Redis pub/sub for broadcasting events from worker processes to the web dashboard. All messages are published to a single channel namespaced by the application port to support multiple Jesse instances on the same Redis server.

### Channel Naming Convention

**Channel Format:** `{APP_PORT}:channel:1`

Example: If `APP_PORT=9000`, the channel is `9000:channel:1`

Sources: [jesse/services/redis.py:42-48](), [jesse/services/redis.py:64-70]()

### Publishing Functions

#### sync_publish()

Publishes messages synchronously from worker processes. This is the primary method used throughout the codebase for sending real-time updates.

```mermaid
graph LR
    Process["Worker Process"]
    Function["sync_publish(event, msg)"]
    Compress{"compression=True?"}
    Gzip["jh.gzip_compress(msg)"]
    Encode["base64.b64encode()"]
    Format["Format JSON:<br/>{id, event, is_compressed, data}"]
    Publish["sync_redis.publish(channel)"]
    Error["Log error<br/>Continue execution"]
    
    Process --> Function
    Function --> Compress
    Compress -->|"Yes"| Gzip
    Compress -->|"No"| Format
    Gzip --> Encode
    Encode --> Format
    Format --> Publish
    Publish -->|"Exception"| Error
    
    style Function fill:#f9f9f9
    style Publish fill:#f9f9f9
```

**Diagram: sync_publish() Message Flow with Optional Compression**

Sources: [jesse/services/redis.py:31-52]()

#### async_publish()

Asynchronous variant for use in FastAPI endpoints and async contexts. Follows the same message format as `sync_publish()`.

Sources: [jesse/services/redis.py:54-70]()

### Safety Mechanisms

Both publishing functions include protective measures:

1. **Unit Test Guard:** Raises `EnvironmentError` if called during testing to prevent test pollution [jesse/services/redis.py:32-33](), [jesse/services/redis.py:55-56]()
2. **Exception Handling:** `sync_publish()` catches and logs Redis publish errors without crashing the worker, allowing operations to continue even if Redis is temporarily unavailable [jesse/services/redis.py:49-51]()

Sources: [jesse/services/redis.py:32-33](), [jesse/services/redis.py:49-51](), [jesse/services/redis.py:55-56]()

---

## Message Format and Protocol

### Standard Message Structure

All Redis messages follow a consistent JSON envelope:

```json
{
  "id": 12345,
  "event": "backtest.progressbar",
  "is_compressed": false,
  "data": { }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Process ID (PID) of the publishing worker |
| `event` | string | Event name prefixed with execution mode (e.g., `backtest.`, `optimize.`) |
| `is_compressed` | bool | Whether `data` is gzip-compressed and base64-encoded |
| `data` | any | Event payload (object, string, etc.) |

Sources: [jesse/services/redis.py:42-48]()

### Event Naming Convention

Events are prefixed with the current execution mode using `jh.app_mode()`:

- `backtest.progressbar`
- `optimize.alert`
- `import_candles.exception`
- `live.position_update`

Sources: [jesse/services/redis.py:44]()

### Message Compression

For large payloads, compression can be enabled:

1. Payload is compressed with `jh.gzip_compress()` [jesse/services/redis.py:35]()
2. Compressed bytes are base64-encoded to ensure JSON compatibility [jesse/services/redis.py:37-38]()
3. `is_compressed` flag is set to `true` [jesse/services/redis.py:45]()

The receiving WebSocket server must decompress and decode these messages appropriately.

Sources: [jesse/services/redis.py:35-38](), [jesse/services/redis.py:45]()

---

## Process Tracking with Redis Sets

### Active Processes Set

Jesse tracks all running worker processes in a Redis set with the key format:

**Key:** `{APP_PORT}|active-processes`

Example: `9000|active-processes`

This set contains `client_id` strings for all active processes. Each `client_id` is a unique identifier generated by the frontend when initiating an operation (backtest, optimization, etc.).

Sources: [jesse/services/multiprocessing.py:53](), [jesse/services/multiprocessing.py:73]()

### Process Lifecycle Management

```mermaid
sequenceDiagram
    participant API as "API Endpoint"
    participant PM as "ProcessManager"
    participant Redis as "Redis Set"
    participant Worker as "Worker Process"
    participant Timeloop as "Timeloop Checker"
    
    Note over API,Timeloop: Process Start
    API->>PM: "add_task(function, client_id, ...)"
    PM->>Worker: "Process.start()"
    PM->>Redis: "SADD {port}|active-processes client_id"
    
    Note over API,Timeloop: Process Monitoring
    Worker->>Timeloop: "Start timeloop (every 1s)"
    loop Every Second
        Timeloop->>Redis: "is_process_active(client_id)"
        Redis-->>Timeloop: "SISMEMBER check"
        alt Process Cancelled
            Timeloop->>Worker: "raise Termination"
        end
    end
    
    Note over API,Timeloop: Process Cancellation
    API->>PM: "cancel_process(client_id)"
    PM->>Redis: "SREM {port}|active-processes client_id"
    Timeloop->>Worker: "Detect cancellation, terminate"
```

**Diagram: Process Lifecycle and Cooperative Termination via Redis**

Sources: [jesse/services/multiprocessing.py:72-83](), [jesse/services/redis.py:73-77](), [jesse/modes/import_candles_mode/__init__.py:42-50]()

### ProcessManager Redis Operations

The `ProcessManager` class performs these Redis operations:

| Operation | Method | Redis Command | Purpose |
|-----------|--------|---------------|---------|
| Add process | `_add_process()` | `SADD` | Register new worker as active |
| Cancel process | `cancel_process()` | `SREM` | Remove from active set (triggers termination) |
| Check active | `active_workers` | `SMEMBERS` | List all active process client_ids |
| Reset | `_reset()` | `DELETE` | Clear all processes on shutdown |

Sources: [jesse/services/multiprocessing.py:72-74](), [jesse/services/multiprocessing.py:95-96](), [jesse/services/multiprocessing.py:132-137](), [jesse/services/multiprocessing.py:57-62]()

### Cooperative Termination Pattern

Workers use `is_process_active()` to check if they should continue executing. This function queries Redis:

```python
def is_process_active(client_id: str) -> bool:
    return sync_redis.sismember(f"{ENV_VALUES['APP_PORT']}|active-processes", client_id)
```

Workers typically check this in a `Timeloop` that runs every second. If the function returns `False`, the worker raises a `Termination` exception to exit gracefully.

Sources: [jesse/services/redis.py:73-77](), [jesse/modes/import_candles_mode/__init__.py:45-48]()

---

## Integration Points

### Integration with Process Management

The `ProcessManager` uses Redis as its source of truth for process state. Key integration points:

```mermaid
graph TB
    subgraph "ProcessManager State"
        Workers["_workers: List[Process]<br/>In-memory process objects"]
        PidMap["_pid_to_client_id_map<br/>Local PID mapping"]
    end
    
    subgraph "Redis State"
        ActiveSet["Set: {port}|active-processes<br/>client_id strings"]
    end
    
    subgraph "Operations"
        AddTask["add_task()<br/>Creates process"]
        Cancel["cancel_process()<br/>Signals termination"]
        Flush["flush()<br/>Cleanup all"]
    end
    
    AddTask -->|"w.start()"| Workers
    AddTask -->|"SADD"| ActiveSet
    AddTask -->|"Store mapping"| PidMap
    
    Cancel -->|"SREM"| ActiveSet
    
    Flush -->|"Terminate all"| Workers
    Flush -->|"DELETE key"| ActiveSet
    Flush -->|"Clear"| PidMap
    
    style ActiveSet fill:#f9f9f9
    style Workers fill:#f9f9f9
```

**Diagram: ProcessManager Redis Integration for State Management**

Sources: [jesse/services/multiprocessing.py:43-143]()

### Integration with Import Candles Mode

The `import_candles_mode` demonstrates typical Redis usage in worker processes:

1. **Progress Updates:** Published using `_store_import_progress()` [jesse/modes/import_candles_mode/__init__.py:29-47]()
2. **Alerts:** Success/error messages published as `sync_publish('alert', {...})` [jesse/modes/import_candles_mode/__init__.py:170]()
3. **Status Checking:** Timeloop checks `is_process_active()` every second to detect cancellation [jesse/modes/import_candles_mode/__init__.py:45-48]()
4. **Throttled Updates:** For existing candles, frontend updates are throttled (only every 100 iterations) to reduce Redis load [jesse/modes/import_candles_mode/__init__.py:110-112]()

Sources: [jesse/modes/import_candles_mode/__init__.py:29-47](), [jesse/modes/import_candles_mode/__init__.py:45-48](), [jesse/modes/import_candles_mode/__init__.py:110-112](), [jesse/modes/import_candles_mode/__init__.py:170]()

### Integration with Exception Handling

The `failure.py` service uses Redis to broadcast exceptions to the dashboard:

```mermaid
graph LR
    Thread["Worker Thread"]
    Exception["Exception Raised"]
    Handler["threading.excepthook"]
    CheckType{"Exception Type"}
    Termination["sync_publish('termination')"]
    Error["sync_publish('exception', {...})"]
    Terminate["terminate_session()"]
    
    Thread --> Exception
    Exception --> Handler
    Handler --> CheckType
    CheckType -->|"Termination"| Termination
    CheckType -->|"Other"| Error
    Termination --> Terminate
    Error --> Terminate
    
    style Exception fill:#f9f9f9
    style Error fill:#f9f9f9
```

**Diagram: Exception Broadcasting via Redis Pub/Sub**

Published events include:
- `exception`: Contains error message and traceback [jesse/services/failure.py:42-45]()
- `termination`: Clean shutdown signal [jesse/services/failure.py:18]()
- `unexpectedTermination`: Unhandled exception occurred [jesse/services/failure.py:52-55]()

Sources: [jesse/services/failure.py:8-43](), [jesse/services/failure.py:18](), [jesse/services/failure.py:42-45](), [jesse/services/failure.py:52-55]()

### Integration with Logging

The `logger.py` service uses `sync_publish` to send log messages in live mode:

- `info_log`: For general information messages [jesse/services/logger.py:69]()
- `error_log`: For error messages [jesse/services/logger.py:105]()
- `log`: Used for optimization and Monte Carlo mode logs [jesse/services/logger.py:176](), [jesse/services/logger.py:237]()

Sources: [jesse/services/logger.py:69](), [jesse/services/logger.py:105](), [jesse/services/logger.py:176](), [jesse/services/logger.py:237]()

### Integration with WebSocket Server

While the WebSocket server implementation is not in the provided files, based on the architecture diagrams, the flow is:

1. WebSocket handler subscribes to `{APP_PORT}:channel:1` on Redis
2. Worker processes publish events via `sync_publish()`
3. WebSocket server receives messages from Redis subscription
4. WebSocket server broadcasts to connected browser clients

Sources: [jesse/services/redis.py:31-70]()

---

## Configuration

Redis connection parameters are loaded from environment variables via `ENV_VALUES`:

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `REDIS_HOST` | Redis server hostname | (required) |
| `REDIS_PORT` | Redis server port | (required) |
| `REDIS_PASSWORD` | Authentication password | `None` (no auth) |
| `REDIS_DB` | Database number | `0` |
| `APP_PORT` | Application port for namespacing | (required) |

All Redis keys and channels are namespaced with `APP_PORT` to allow multiple Jesse instances on the same Redis server without conflicts.

Sources: [jesse/services/redis.py:14-16](), [jesse/services/redis.py:25-27](), [jesse/services/env.py]() (referenced), [jesse/services/multiprocessing.py:49-53]()

---

## Key Redis Data Structures

### Sets

- **Key:** `{APP_PORT}|active-processes`
- **Members:** Client ID strings (e.g., `"abc123-def456"`)
- **Purpose:** Track which worker processes are currently active

Sources: [jesse/services/multiprocessing.py:53]()

### Pub/Sub Channels

- **Channel:** `{APP_PORT}:channel:1`
- **Messages:** JSON-encoded event messages
- **Subscribers:** WebSocket server process
- **Publishers:** Worker processes (backtest, optimize, import_candles, etc.)

Sources: [jesse/services/redis.py:42](), [jesse/services/redis.py:64]()

---

## Error Handling and Resilience

### Publish Failures

The `sync_publish()` function wraps Redis publish operations in a try-except block. If Redis is unavailable, the error is logged but execution continues. This prevents Redis outages from crashing worker processes.

**Trade-off:** Progress updates and real-time feedback may be lost, but the core operation (backtest, import, etc.) continues to completion.

Sources: [jesse/services/redis.py:49-51]()

### Connection Failures

If Redis is unavailable during initialization, both `async_redis` and `sync_redis` remain `None`. Code that uses Redis must handle this gracefully or check `jh.is_jesse_project()` beforehand.

Sources: [jesse/services/redis.py:20-28]()

### Unit Testing Protection

Both publishing functions check `jh.is_unit_testing()` and raise `EnvironmentError` if called during tests. This prevents test suites from requiring a live Redis instance and avoids test pollution from published messages.

Sources: [jesse/services/redis.py:32-33](), [jesse/services/redis.py:55-56]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/indicators/cvi.py](jesse/indicators/cvi.py)
- [jesse/indicators/ema.py](jesse/indicators/ema.py)
- [jesse/indicators/linearreg_angle.py](jesse/indicators/linearreg_angle.py)
- [jesse/indicators/linearreg_intercept.py](jesse/indicators/linearreg_intercept.py)
- [jesse/indicators/linearreg_slope.py](jesse/indicators/linearreg_slope.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



This section documents the auxiliary systems that support strategy development, environment consistency, and code quality. Jesse provides a specialized Language Server for IDE integration, a comprehensive API for strategy lifecycle management, and a robust CI/CD pipeline to ensure stability across multiple platforms.

## Python Language Server (LSP)

Jesse includes a built-in manager for the Python Language Server (LSP), which provides IDE-like features (autocompletion, diagnostics, formatting) specifically tailored for strategy development. The system automatically detects the host platform and architecture to download the correct binary from the [jesse-ai/python-language-server](https://github.com/jesse-ai/python-language-server) repository.

**LSP Management Architecture:**

```mermaid
graph TD
    "LSP_Manager[jesse/services/lsp.py]" --> "Detect[platform.system]"
    "LSP_Manager[jesse/services/lsp.py]" --> "VersionCheck[_get_lsp_version]"
    "VersionCheck[_get_lsp_version]" --> "GitHub[LSP_RELEASE_URL]"
    "GitHub[LSP_RELEASE_URL]" -- "New Version Available" --> "Updater[install_lsp_server]"
    "Updater[install_lsp_server]" --> "Binary[jesse/lsp/]"
    
    "LSP_Controller[jesse/controllers/lsp_controller.py]" --> "Config[get_lsp_config]"
    "Config[get_lsp_config]" -- "Returns" --> "JSON[Port/Path/Formatting]"
```

The LSP runs on a default port of `9001` [jesse/services/lsp.py:11]() and its configuration is exposed via the `lsp-config` endpoint [jesse/controllers/lsp_controller.py:8-11]().

For details, see [Python Language Server](#14.1).

Sources: [jesse/services/lsp.py:11-46](), [jesse/controllers/lsp_controller.py:8-24]()

## Strategy Management API

The Strategy Management system provides a RESTful interface for the full lifecycle of a trading strategy. This includes generating new strategies from a standard template, saving modifications, forking existing code, and importing curated strategies directly from the `jesse.trade` platform.

**Strategy Lifecycle Flow:**

```mermaid
graph LR
    "API[jesse/controllers/strategy_controller.py]" --> "Handler[jesse/services/strategy_handler/__init__.py]"
    "Handler[jesse/services/strategy_handler/__init__.py]" --> "Template[ExampleStrategy]"
    "Template[ExampleStrategy]" -- "generate()" --> "NewStrat[strategies/{name}/__init__.py]"
    "Handler[jesse/services/strategy_handler/__init__.py]" -- "save_strategy()" --> "FS[File System]"
    "API[jesse/controllers/strategy_controller.py]" -- "index_jesse_trade_strategies()" --> "Remote[JESSE_API2_URL]"
```

Key operations:
- **Generation**: Creates a new directory structure based on `ExampleStrategy` [jesse/services/strategy_handler/__init__.py:6-36]().
- **Persistence**: Strategies are stored as Python packages within the `strategies/` directory [jesse/services/strategy_handler/__init__.py:76-92]().
- **Remote Integration**: Users can browse and download strategies from the central Jesse repository [jesse/controllers/strategy_controller.py:106-150]().

For details, see [Strategy Management API](#14.2).

Sources: [jesse/controllers/strategy_controller.py:22-104](), [jesse/services/strategy_handler/__init__.py:6-184]()

## Testing and CI/CD

Jesse maintains high code quality through a rigorous automated testing suite and a multi-platform CI/CD pipeline. The framework is tested against a matrix of Python versions (3.10 through 3.13) and operating systems (Linux, macOS, Windows).

### Continuous Integration Workflow
The primary workflow, defined in `.github/workflows/python-package.yml`, performs the following steps on every push to `master`:
1. **Matrix Setup**: Spawns runners for `ubuntu-latest`, `macos-latest`, and `windows-latest` [python-package.yml:21-29]().
2. **Dependency Installation**: Upgrades `pip` and installs requirements, including the Jesse package in editable mode [python-package.yml:46-51]().
3. **Execution**: Runs the full test suite using `pytest` [python-package.yml:57]().

### Dockerized Environment
A `Dockerfile` is provided to ensure a consistent environment for both development and testing. It supports a `TEST_BUILD` argument to toggle the inclusion of testing tools like `pytest-cov` [Dockerfile:1-31]().

For details, see [Testing and CI/CD](#14.3).

Sources: [.github/workflows/python-package.yml:19-58](), [Dockerfile:1-31](), [jesse/services/env.py:11-25]()

---

# Page: Python Language Server

# Python Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [jesse/controllers/lsp_controller.py](jesse/controllers/lsp_controller.py)
- [jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so](jesse/modes/import_candles_mode/drivers/Apex/omni_files/libzklink_sdk.so)
- [jesse/services/env.py](jesse/services/env.py)
- [jesse/services/lsp.py](jesse/services/lsp.py)
- [tests/test_lsp.py](tests/test_lsp.py)

</details>



## Purpose and Scope

This document explains the Python Language Server (LSP) integration in Jesse, which provides code intelligence features for strategy development. The LSP runs as a separate process that communicates via WebSocket to deliver IDE features like auto-completion, type checking, go-to-definition, and code formatting within Jesse's web-based strategy editor.

For information about creating and managing strategy files, see [Strategy Management API](#14.2). For details about the strategy execution lifecycle, see [Strategy Lifecycle](#3.2).

## Overview

Jesse integrates a standalone Python Language Server that provides real-time code analysis and IDE features for strategy development. The LSP is distributed as platform-specific binaries and is automatically downloaded, installed, and updated when Jesse starts. It communicates with the web frontend via WebSocket on a configurable port (default: 9001).

**Sources:** [jesse/services/lsp.py:1-356]()

### Key Features

| Feature | Description | Platform Support |
|---------|-------------|------------------|
| Auto-completion | Context-aware code suggestions | All platforms |
| Type checking | Real-time type validation | All platforms |
| Go-to-definition | Navigate to symbol definitions | All platforms |
| Hover documentation | Show documentation on hover | All platforms |
| Code formatting | Format code using Black | Linux, macOS only |
| Diagnostics | Display errors and warnings | All platforms |

**Sources:** [jesse/controllers/lsp_controller.py:11-24]()

## Architecture

### Component Interaction

```mermaid
graph TB
    subgraph "Jesse Web Application"
        FastAPI["FastAPI Server"]
        LSPController["LSP_Controller<br/>/lsp-config endpoint"]
    end
    
    subgraph "LSP Process Space"
        LSPBinary["LSP Binary<br/>start.sh/start.bat"]
        LSPServer["Python LSP Server<br/>WebSocket ws://localhost:9001/lsp"]
    end
    
    subgraph "Frontend Space"
        WebIDE["Web IDE<br/>Strategy Editor"]
        Monaco["Monaco Editor<br/>LSP Client"]
    end
    
    subgraph "Code Entity Space"
        EnvFile["ENV_VALUES<br/>LSP_PORT"]
        LspDir["JESSE_DIR/lsp/<br/>Binary + VERSION file"]
        Store["Store Singleton"]
    end
    
    subgraph "External"
        GitHub["GitHub Releases<br/>jesse-ai/python-language-server"]
    end
    
    FastAPI --> LSPController
    LSPController --> EnvFile
    LSPController --> WebIDE
    
    WebIDE --> Monaco
    Monaco <-->|"WebSocket"| LSPServer
    
    LSPBinary --> LSPServer
    
    FastAPI -->|"install_lsp_server()"| GitHub
    GitHub -->|"Download binary"| LspDir
    
    FastAPI -->|"run_lsp_server()"| LSPBinary
    LSPBinary --> LspDir
    
    EnvFile -.->|"LSP_PORT config"| LSPServer
```

**Sources:** [jesse/services/lsp.py:10-14](), [jesse/controllers/lsp_controller.py:1-24](), [jesse/services/env.py:23]()

## Installation and Update Lifecycle

### Installation Flow

The LSP installation occurs automatically during Jesse startup through the `install_lsp_server()` function. The process follows these steps:

```mermaid
flowchart TD
    Start["Jesse Startup"]
    CheckExists{"LSP directory<br/>exists?"}
    CheckUpdate{"is_lsp_update_available()"}
    CheckScript{"start.sh/bat<br/>exists?"}
    DeleteDir["shutil.rmtree(target_dir)"]
    DetectPlatform["_get_platform_package_name()"]
    FetchRelease["Fetch Latest Release<br/>LSP_RELEASE_URL"]
    Download["Download Binary<br/>requests.get(download_url)"]
    Extract["Extract Archive<br/>to target_dir"]
    SaveVersion["_save_lsp_version()"]
    Complete["LSP Ready"]
    
    Start --> CheckExists
    CheckExists -->|Yes| CheckUpdate
    CheckExists -->|No| DetectPlatform
    
    CheckUpdate -->|True| DeleteDir
    CheckUpdate -->|False| CheckScript
    DeleteDir --> DetectPlatform
    
    CheckScript -->|No| DeleteDir
    CheckScript -->|Yes| Complete
    
    DetectPlatform --> FetchRelease
    FetchRelease --> Download
    Download --> Extract
    Extract --> SaveVersion
    SaveVersion --> Complete
```

**Sources:** [jesse/services/lsp.py:132-261]()

### Platform Detection

The `_get_platform_package_name()` function determines the appropriate binary package based on the operating system and architecture:

| Platform | Architecture | Package Name |
|----------|-------------|--------------|
| macOS | x86_64/AMD64 | `darwin-x64.tar.gz` |
| macOS | ARM64/M1/M2 | `darwin-arm64.tar.gz` |
| Linux | x86_64/AMD64 | `linux-x64.tar.gz` |
| Linux | ARM64 | `linux-arm64.tar.gz` |
| Windows | x86_64 | `win32-x64.zip` |

**Sources:** [jesse/services/lsp.py:19-46]()

### Version Management

The LSP maintains version tracking to enable automatic updates:

```mermaid
sequenceDiagram
    participant Startup as Jesse Startup
    participant Install as install_lsp_server()
    participant Check as is_lsp_update_available()
    participant GitHub as LSP_RELEASE_URL
    participant FS as JESSE_DIR/lsp/VERSION
    
    Startup->>Install: Initialize LSP
    Install->>Check: Check for updates
    Check->>FS: _get_lsp_version()
    FS-->>Check: Current version (e.g., "1.2.3")
    Check->>GitHub: GET requests.get()
    GitHub-->>Check: tag_name
    Check->>Check: _compare_versions()
    
    alt Update Available
        Check-->>Install: True
        Install->>FS: shutil.rmtree()
        Install->>GitHub: Download new version
        GitHub-->>Install: Binary archive
        Install->>FS: _save_lsp_version()
    else No Update
        Check-->>Install: False
    end
```

**Sources:** [jesse/services/lsp.py:48-130]()

### Version Comparison Logic

The `_compare_versions()` function performs semantic version comparison:

- Splits version strings into numeric components (e.g., "1.2.3" → `[1, 2, 3]`) via `normalize_version()`. [jesse/services/lsp.py:80-88]()
- Pads shorter versions with zeros for comparison. [jesse/services/lsp.py:93-95]()
- Returns -1, 0, or 1 for less than, equal, or greater than comparisons. [jesse/services/lsp.py:97-103]()

**Sources:** [jesse/services/lsp.py:69-103](), [tests/test_lsp.py:6-38]()

## Running the LSP Server

### Process Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotRunning
    NotRunning --> Installing: install_lsp_server()
    Installing --> Ready: Installation complete
    Ready --> Running: run_lsp_server()
    Running --> Ready: terminate_lsp_server()
    Ready --> [*]
    
    note right of Running
        LSP_PROCESS != None
        subprocess.Popen running
    end note
    
    note right of Ready
        JESSE_DIR/lsp/ exists
        start.sh/bat exists
    end note
```

**Sources:** [jesse/services/lsp.py:264-356]()

### Starting the LSP Server

The `run_lsp_server()` function launches the LSP as a subprocess with the following configuration:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `--port` | `ENV_VALUES['LSP_PORT']` or `LSP_DEFAULT_PORT` | WebSocket listen port |
| `--bot-root` | `os.getcwd()` | Jesse project directory |
| `--jesse-root` | `os.path.dirname(JESSE_DIR)` | Jesse framework installation path |

**Process Execution:**
- Uses `subprocess.Popen()` to start `start.sh` (Linux/macOS) or `start.bat` (Windows). [jesse/services/lsp.py:314-321]()
- Redirects stdout/stderr to `/dev/null` (or `NUL` on Windows) to suppress LSP output. [jesse/services/lsp.py:315-316]()
- Stores process handle in global `LSP_PROCESS` variable. [jesse/services/lsp.py:321]()
- Verifies process is still running after a short sleep. [jesse/services/lsp.py:323-333]()

**Sources:** [jesse/services/lsp.py:264-333]()

### Termination

The `terminate_lsp_server()` function implements graceful shutdown:

1. **Attempt graceful termination:** Calls `LSP_PROCESS.terminate()`. [jesse/services/lsp.py:344]()
2. **Wait with timeout:** Waits up to 5 seconds for process to exit. [jesse/services/lsp.py:347]()
3. **Force kill if necessary:** Calls `LSP_PROCESS.kill()` if timeout expires. [jesse/services/lsp.py:350]()
4. **Clean up:** Sets `LSP_PROCESS = None`. [jesse/services/lsp.py:356]()

**Sources:** [jesse/services/lsp.py:335-356]()

## Configuration

### Environment Variables

The LSP port is configured in the `.env` file via the `ENV_VALUES` dictionary:

```ini
LSP_PORT=9001
```

If `LSP_PORT` is not defined, the system uses `LSP_DEFAULT_PORT` (9001). [jesse/services/lsp.py:11](), [jesse/controllers/lsp_controller.py:22]()

**Sources:** [jesse/services/lsp.py:10-11](), [jesse/services/env.py:23](), [jesse/controllers/lsp_controller.py:22]()

### Configuration Endpoint

The frontend retrieves LSP configuration via the `get_lsp_config` function in `lsp_controller.py`:

**Request:**
`GET /lsp-config`

**Response Logic:**
- Checks if formatting is available: `isFormattingAvailable = get_os() != 'windows'`. [jesse/controllers/lsp_controller.py:19]()
- Returns JSON with `ws_port`, `ws_path`, and `is_formatting_available`. [jesse/controllers/lsp_controller.py:21-24]()

**Sources:** [jesse/controllers/lsp_controller.py:8-24]()

## File Structure

### LSP Directory Layout

After installation, the LSP directory structure within `JESSE_DIR` is:

```
jesse/
└── lsp/
    ├── start.sh          # Linux/macOS startup script
    ├── start.bat         # Windows startup script
    ├── VERSION           # Installed version (e.g., "1.2.3")
    └── [extracted binaries]
```

**Note:** The `jesse/lsp/` directory is excluded from version control via `.gitignore`. [/.gitignore:150-151]()

**Sources:** [jesse/services/lsp.py:138-141](), [/.gitignore:150-152]()

### VERSION File Management

The VERSION file tracks the installed LSP version:

- **Write:** `_save_lsp_version(lsp_version)` writes version string after installation. [jesse/services/lsp.py:48-55]()
- **Read:** `_get_lsp_version()` reads version for update checks. [jesse/services/lsp.py:57-67]()
- **Location:** `os.path.join(JESSE_DIR, 'lsp', 'VERSION')`. [jesse/services/lsp.py:53]()

**Sources:** [jesse/services/lsp.py:48-67]()

## Platform Support and Limitations

### Supported Platforms

| Operating System | Architecture | Status |
|------------------|--------------|--------|
| macOS | x86_64 / ARM64 | ✓ Supported |
| Linux | x64 / ARM64 | ✓ Supported |
| Windows | x64 | ⚠ Supported (No Formatting) |

**Sources:** [jesse/services/lsp.py:19-46](), [jesse/controllers/lsp_controller.py:19]()

### Windows Limitations

Code formatting via the LSP is not available on Windows platforms. The `is_formatting_available` flag is explicitly set to `False` when `get_os() == 'windows'`. [jesse/controllers/lsp_controller.py:19]()

**Sources:** [jesse/controllers/lsp_controller.py:17-19]()

## Global State

### Module-Level Variables

The `jesse/services/lsp.py` module maintains the following global state:

| Variable | Type | Purpose |
|----------|------|---------|
| `LSP_DEFAULT_PORT` | `int` | Default port 9001. [jesse/services/lsp.py:11]() |
| `LSP_PROCESS` | `Popen` | Handle for the running LSP subprocess. [jesse/services/lsp.py:14]() |
| `LSP_RELEASE_URL` | `str` | GitHub API URL for updates. [jesse/services/lsp.py:17]() |

**Sources:** [jesse/services/lsp.py:10-17]()

---

# Page: Strategy Management API

# Strategy Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)

</details>



## Purpose and Scope

The Strategy Management API provides REST endpoints for creating, reading, updating, and deleting trading strategies in a Jesse project. It serves as the programmatic interface for strategy development operations, enabling web-based strategy editors and automated tools to manage strategies without direct filesystem manipulation.

This page documents the API endpoints, request/response formats, and integration with the jesse.trade marketplace. For information about the Python Language Server that provides code intelligence features for strategy development, see [Python Language Server](#14.1). For details on strategy structure and lifecycle, see [Strategy Lifecycle](#3.2). For creating and managing strategies via CLI, see [Creating and Managing Strategies](#4.1).

---

## Architecture Overview

The Strategy Management API follows a three-layer architecture: controller endpoints, service handlers, and filesystem operations. External integration with jesse.trade marketplace enables strategy browsing and importing.

```mermaid
graph TB
    subgraph "API Layer"
        StrategyController["StrategyController<br/>strategy_controller.py"]
        AuthController["AuthController<br/>auth_controller.py"]
    end
    
    subgraph "Service Layer"
        StrategyHandler["strategy_handler<br/>__init__.py"]
        Authenticator["authenticator<br/>auth.py"]
    end
    
    subgraph "Filesystem"
        StrategiesDir["strategies/<br/>directory"]
        StrategyFolders["Strategy Folders<br/>{name}/__init__.py"]
        ExampleTemplate["ExampleStrategy<br/>template"]
    end
    
    subgraph "External Services"
        JesseTrade["jesse.trade API<br/>JESSE_API2_URL"]
        TokenExchange["Token Exchange<br/>/auth/exchange-token"]
        StrategyIndex["Strategy Index<br/>/strategies"]
    end
    
    StrategyController --> Authenticator
    StrategyController --> StrategyHandler
    StrategyController --> JesseTrade
    
    AuthController --> TokenExchange
    
    StrategyHandler --> StrategiesDir
    StrategyHandler --> ExampleTemplate
    StrategiesDir --> StrategyFolders
```

**Diagram: Strategy Management API Architecture**

The controller layer exposes REST endpoints via FastAPI, validates authentication tokens, and delegates to service handlers. The service layer implements business logic for strategy operations and interacts with the filesystem. External integration with jesse.trade enables browsing and importing strategies.

Sources: [jesse/controllers/strategy_controller.py:1-19](), [jesse/services/strategy_handler/__init__.py:1-32](), [jesse/controllers/auth_controller.py:1-12]()

---

## API Endpoints

The Strategy Management API exposes the following REST endpoints through the FastAPI router with prefix `/strategy`:

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/strategy/make` | POST | Create new strategy from template | Required |
| `/strategy/all` | GET | List all strategies in project | Required |
| `/strategy/get` | POST | Get strategy source code | Required |
| `/strategy/save` | POST | Save strategy source code | Required |
| `/strategy/fork` | POST | Fork strategy under a new name | Required |
| `/strategy/delete` | POST | Delete strategy | Required |
| `/strategy/index` | GET | Browse jesse.trade strategies | Required |
| `/strategy/periods` | GET | Get available trading periods | Required |
| `/strategy/jesse-trade/{slug}` | GET | Get strategy from jesse.trade | Required |
| `/strategy/import` | POST | Import strategy code | Required |

All endpoints require authentication via the `Authorization` header.

Sources: [jesse/controllers/strategy_controller.py:19-114]()

---

## Local Strategy Management

Local strategy management provides CRUD operations for strategies stored in the `strategies/` directory of a Jesse project.

### Strategy Creation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Controller as "strategy_controller.py<br/>make_strategy()"
    participant Auth as "auth.py<br/>is_valid_token()"
    participant Handler as "strategy_handler<br/>generate()"
    participant FS as "Filesystem<br/>strategies/{name}/"
    
    Client->>Controller: POST /strategy/make {name}
    Controller->>Auth: is_valid_token(authorization)
    
    alt Valid Token
        Controller->>Handler: generate(name)
        Handler->>FS: Copy ExampleStrategy template
        Handler->>FS: Replace class name in __init__.py
        Handler->>FS: Create /reports folder
        Handler-->>Controller: JSONResponse success
        Controller-->>Client: 200 OK
    else Invalid Token
        Controller-->>Client: 401 Unauthorized
    end
```

**Diagram: Strategy Creation Sequence**

The `make_strategy` endpoint creates a new strategy by copying the `ExampleStrategy` template and performing a text replacement to substitute the strategy class name. It also creates a `reports` subdirectory within the strategy folder.

Sources: [jesse/controllers/strategy_controller.py:22-31](), [jesse/services/strategy_handler/__init__.py:6-36]()

### Request and Response Formats

#### Create Strategy
**Request:** `POST /strategy/make`
**JSON:** `{"name": "MyStrategy"}`
The handler uses `shutil.copytree` to clone the template and `os.makedirs` to create the reports folder.
Sources: [jesse/services/strategy_handler/__init__.py:6-36]()

#### List Strategies
**Request:** `GET /strategy/all`
Returns a list of directory names within the `strategies/` path.
Sources: [jesse/services/strategy_handler/__init__.py:39-54]()

#### Get Strategy Content
**Request:** `POST /strategy/get`
**JSON:** `{"name": "MyStrategy"}`
Reads the content of `strategies/{name}/__init__.py`.
Sources: [jesse/services/strategy_handler/__init__.py:57-73]()

#### Save Strategy Content
**Request:** `POST /strategy/save`
**JSON:** `{"name": "MyStrategy", "content": "..."}`
Writes the provided content to `strategies/{name}/__init__.py`.
Sources: [jesse/services/strategy_handler/__init__.py:76-92]()

#### Fork Strategy
**Request:** `POST /strategy/fork`
**JSON:** `{"new_name": "MyNewStrategy", "content": "..."}`
Creates a new strategy directory and uses `re.sub(r'(?m)^class\s+(\w+)\b', ...)` to rename the class within the provided content.
Sources: [jesse/services/strategy_handler/__init__.py:95-116]()

#### Delete Strategy
**Request:** `POST /strategy/delete`
**JSON:** `{"name": "MyStrategy"}`
Removes the strategy directory and its `reports` subfolder using `shutil.rmtree`.
Sources: [jesse/services/strategy_handler/__init__.py:162-183]()

---

## Jesse.trade Integration

The API integrates with the jesse.trade marketplace using the `JESSE_API2_URL` base.

### Token Exchange
To access marketplace strategies, users must exchange their `LICENSE_API_TOKEN` for a bearer token via the `auth_controller.py`.

**Request:** `POST /auth/jesse-trade-token`
The server sends the `LICENSE_API_TOKEN` to `JESSE_API2_URL/auth/exchange-token` and returns an `access_token`.
Sources: [jesse/controllers/auth_controller.py:51-90]()

### Importing Strategies
The import process allows pulling code directly into the project.

```mermaid
graph LR
    Client["Client Request"] --> Controller["strategy_controller.py<br/>import_strategy"]
    Controller --> JT["jesse.trade API<br/>/strategies/{slug}"]
    JT --> Code["Strategy Code"]
    Code --> Handler["strategy_handler.py<br/>import_strategy"]
    Handler --> Sanitize["Name Sanitization"]
    Sanitize --> FS["Write to<br/>strategies/{name}/__init__.py"]
```

**Diagram: Strategy Import Logic**

The `import_strategy` handler sanitizes names by removing non-alphanumeric characters and replacing them with underscores using `re.sub(r'[^a-zA-Z0-9_-]', '_', name)`.
Sources: [jesse/services/strategy_handler/__init__.py:119-159](), [jesse/controllers/strategy_controller.py:245-306]()

---

## Strategy Template System

New strategies are derived from the `ExampleStrategy` template.

**Template Location:** `jesse/services/strategy_handler/ExampleStrategy/__init__.py`

The template defines a class inheriting from `Strategy` with default stubs for:
- `should_long()` / `should_short()`
- `go_long()` / `go_short()`

Sources: [jesse/services/strategy_handler/ExampleStrategy/__init__.py:1-20]()

---

## Authentication and Token Management

Jesse uses a simple token-based authentication system derived from a password defined in the environment.

1. **Password to Token:** The `auth.py` service converts the `PASSWORD` from `ENV_VALUES` into a SHA-256 hex digest.
2. **Validation:** Every strategy request checks the `Authorization` header against this hash using `authenticator.is_valid_token(authorization)`.
3. **Unauthorized:** If the token does not match, the API returns a 401 response via `authenticator.unauthorized_response()`.

Sources: [jesse/services/auth.py:1-25](), [jesse/controllers/strategy_controller.py:27-28]()

---

## Request Schema Definitions

The API uses specific JSON request models for validation:

| Model | File | Purpose |
|-------|------|---------|
| `NewStrategyRequestJson` | `jesse/services/web/__init__.py` | `name` |
| `SaveStrategyRequestJson` | `jesse/services/web/__init__.py` | `name`, `content` |
| `ForkStrategyRequestJson` | `jesse/services/web/__init__.py` | `new_name`, `content` |
| `LoginRequestJson` | `jesse/services/web/__init__.py` | `password` |

Sources: [jesse/controllers/strategy_controller.py:8-15](), [jesse/controllers/auth_controller.py:8]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.claude/skills/jesse-strategy-tests/SKILL.md](.claude/skills/jesse-strategy-tests/SKILL.md)
- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [Dockerfile](Dockerfile)
- [jesse/indicators/cvi.py](jesse/indicators/cvi.py)
- [jesse/indicators/ema.py](jesse/indicators/ema.py)
- [jesse/indicators/linearreg_angle.py](jesse/indicators/linearreg_angle.py)
- [jesse/indicators/linearreg_intercept.py](jesse/indicators/linearreg_intercept.py)
- [jesse/indicators/linearreg_slope.py](jesse/indicators/linearreg_slope.py)

</details>



## Purpose and Scope

This page documents Jesse's testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline. It covers the test suite organization, GitHub Actions workflow configuration, matrix testing strategy across multiple platforms and Python versions, dependency management, and deployment processes.

For information about the Python Language Server used during development, see [Configuration System](#13.1). For strategy management and deployment, see [Logging and Notifications](#13.2).

---

## Test Suite Organization

Jesse uses **pytest** as its primary testing framework. The test suite is executed automatically on every push to the `master` branch and on all pull requests.

The test execution is configured to run via the GitHub Actions workflow, which installs pytest as a dependency and executes all tests in the repository:

```bash
pip install pytest
pytest
```

**Test Discovery**: pytest automatically discovers test files following the `test_*.py` or `*_test.py` naming convention throughout the codebase.

**Test Structure**: Tests are organized to validate:
- Core trading logic (strategies, positions, orders)
- Exchange integrations and drivers
- Data management (candles, timeframes)
- Metrics and analysis calculations
- State management operations
- API endpoints and controllers

Sources: [.github/workflows/python-package.yml:58-62]()

---

## GitHub Actions CI/CD Workflow

### Workflow Configuration

The CI/CD pipeline is defined in the GitHub Actions workflow file at [.github/workflows/python-package.yml:1-63](). The workflow is triggered on:

| Trigger Event | Branches |
|--------------|----------|
| `push` | `master` |
| `pull_request` | `master` |

**Concurrency Control**: The workflow implements concurrency management to optimize resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This ensures that when new commits are pushed to the same branch, previous workflow runs are cancelled automatically, preventing redundant test executions.

Sources: [.github/workflows/python-package.yml:6-14]()

---

### CI/CD Pipeline Flow

```mermaid
graph TB
    Trigger["GitHub Trigger<br/>(push or pull_request on master)"]
    Checkout["Checkout Action<br/>actions/checkout@v4"]
    PythonSetup["Set up Python<br/>actions/setup-python@v6<br/>Matrix: Python 3.10-3.13"]
    
    subgraph "Dependency Installation"
        Ensurepip["python -m ensurepip --upgrade"]
        UpgradePip["python -m pip install --upgrade pip"]
        SetupTools["python -m pip install setuptools wheel"]
        Requirements["if [ -f requirements.txt ]; then pip install -r requirements.txt; fi"]
        LocalInstall["pip install -e . -U<br/>(editable install)"]
    end
    
    subgraph "Test Execution"
        PytestEnv["env: PYTEST_DISABLE_PLUGIN_AUTOLOAD: 1"]
        RunTests["python -m pytest"]
    end
    
    Result{"All Tests Pass?"}
    Success["Build Success<br/>Green Check"]
    Failure["Build Failure<br/>Red X"]
    
    Trigger --> Checkout
    Checkout --> PythonSetup
    PythonSetup --> Ensurepip
    Ensurepip --> UpgradePip
    UpgradePip --> SetupTools
    SetupTools --> Requirements
    Requirements --> LocalInstall
    LocalInstall --> PytestEnv
    PytestEnv --> RunTests
    RunTests --> Result
    Result -->|Yes| Success
    Result -->|No| Failure
```

**Workflow Steps**:

1.  **Checkout**: Uses `actions/checkout@v4` to clone the repository [.github/workflows/python-package.yml:37-38]().
2.  **Python Setup**: Uses `actions/setup-python@v6` to configure the Python environment, including caching pip dependencies [.github/workflows/python-package.yml:39-43]().
3.  **Dependencies**: Installs system dependencies and Python packages [.github/workflows/python-package.yml:44-51]().
4.  **Tests**: Executes the test suite using `pytest` [.github/workflows/python-package.yml:52-57]().

Sources: [.github/workflows/python-package.yml:34-62]()

---

### CodeQL Analysis Workflow

In addition to the main Python package workflow, Jesse also utilizes a CodeQL analysis workflow for security vulnerability scanning. This workflow is defined in [.github/workflows/codeql-analysis.yml:1-82]().

```mermaid
graph TD
    TriggerCodeQL["GitHub Trigger<br/>(push/PR to master, schedule)"]
    CheckoutRepo["Checkout repository<br/>actions/checkout@v2"]
    CachePip["Cache pip<br/>actions/cache@v2"]
    InstallDepsCodeQL["Install dependencies<br/>(pip install -r requirements.txt)"]
    InitializeCodeQL["Initialize CodeQL<br/>github/codeql-action/init@v1<br/>Language: Python"]
    Autobuild["Autobuild<br/>github/codeql-action/autobuild@v1"]
    PerformAnalysis["Perform CodeQL Analysis<br/>github/codeql-action/analyze@v1"]

    TriggerCodeQL --> CheckoutRepo
    CheckoutRepo --> CachePip
    CachePip --> InstallDepsCodeQL
    InstallDepsCodeQL --> InitializeCodeQL
    InitializeCodeQL --> Autobuild
    Autobuild --> PerformAnalysis
```

This workflow runs on `ubuntu-latest` and focuses on Python code. It initializes CodeQL tools, attempts an autobuild (though less relevant for Python), and then performs the security analysis.

Sources: [.github/workflows/codeql-analysis.yml:1-82]()

---

## Matrix Testing Strategy

Jesse employs a **matrix testing strategy** to ensure compatibility across multiple operating systems and Python versions. This approach runs the same test suite in parallel across different environment combinations.

### Matrix Configuration

```mermaid
graph LR
    subgraph "Operating Systems"
        UbuntuLatest["ubuntu-latest<br/>(Linux x86_64)"]
        UbuntuARM["ubuntu-24.04-arm<br/>(Linux aarch64)"]
        MacOSLatest["macos-latest<br/>(Apple Silicon arm64)"]
        WindowsLatest["windows-latest<br/>(Windows x86_64)"]
    end
    
    subgraph "Python Versions"
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
    end
    
    subgraph "Test Matrix (Jobs)"
        Job1["ubuntu-latest + Python 3.10"]
        Job2["ubuntu-latest + Python 3.11"]
        Job3["ubuntu-latest + Python 3.12"]
        Job4["ubuntu-latest + Python 3.13"]
        Job5["ubuntu-24.04-arm + Python 3.10"]
        Job6["ubuntu-24.04-arm + Python 3.11"]
        Job7["ubuntu-24.04-arm + Python 3.12"]
        Job8["ubuntu-24.04-arm + Python 3.13"]
        Job9["macos-latest + Python 3.10"]
        Job10["macos-latest + Python 3.11"]
        Job11["macos-latest + Python 3.12"]
        Job12["macos-latest + Python 3.13"]
        Job13["windows-latest + Python 3.10"]
        Job14["windows-latest + Python 3.11"]
        Job15["windows-latest + Python 3.12"]
        Job16["windows-latest + Python 3.13 (Excluded)"]
    end
    
    UbuntuLatest -.-> Job1 & Job2 & Job3 & Job4
    UbuntuARM -.-> Job5 & Job6 & Job7 & Job8
    MacOSLatest -.-> Job9 & Job10 & Job11 & Job12
    WindowsLatest -.-> Job13 & Job14 & Job15 & Job16
    
    Py310 -.-> Job1 & Job5 & Job9 & Job13
    Py311 -.-> Job2 & Job6 & Job10 & Job14
    Py312 -.-> Job3 & Job7 & Job11 & Job15
    Py313 -.-> Job4 & Job8 & Job12 & Job16
```

### Matrix Definition

| Configuration | Values |
|---------------|--------|
| **Operating Systems** | `ubuntu-latest` (Linux x86_64), `ubuntu-24.04-arm` (Linux aarch64), `macos-latest` (Apple Silicon arm64), `windows-latest` (Windows x86_64) |
| **Python Versions** | `3.10`, `3.11`, `3.12`, `3.13` |
| **Excluded Combinations** | `windows-latest` with `Python 3.13` (due to `ray` dependency limitations) |
| **Total Jobs** | 15 (4 OS × 4 Python versions - 1 excluded) |

The `exclude` directive is used to skip specific combinations, such as `windows-latest` with `Python 3.13`, because the `ray` library does not yet provide a wheel for this combination [.github/workflows/python-package.yml:31-34]().

Sources: [.github/workflows/python-package.yml:21-34]()

---

## Dependency Management

### Installation Sequence

The dependency installation follows a specific sequence to ensure proper environment setup:

```mermaid
sequenceDiagram
    participant Runner as "GitHub Actions Runner"
    participant Pip as "pip Package Manager"
    participant Cache as "Dependency Cache"
    participant Repo as "Local Repository"
    
    Note over Runner,Repo: Dependency Installation Phase
    
    Runner->>Pip: python -m ensurepip --upgrade
    Note right of Pip: Ensure pip is installed
    
    Runner->>Pip: python -m pip install --upgrade pip
    Note right of Pip: Upgrade to latest pip
    
    Runner->>Pip: python -m pip install setuptools wheel
    Note right of Pip: Install build dependencies
    
    Runner->>Repo: Check for requirements.txt
    alt requirements.txt exists
        Runner->>Pip: pip install -r requirements.txt
        Note right of Pip: Install from requirements.txt
    end
    
    Runner->>Pip: pip install -e . -U
    Note right of Pip: Editable install of Jesse<br/>with upgrade flag
```

### Core Dependencies

**Essential Packages**:
- `ensurepip`: Ensures pip is available in the Python environment [.github/workflows/python-package.yml:46]().
- `setuptools` and `wheel`: Build system dependencies [.github/workflows/python-package.yml:48]().
- Packages listed in `requirements.txt`: Core Jesse dependencies [.github/workflows/python-package.yml:49]().
- `pytest`: Testing framework [.github/workflows/python-package.yml:56]().

**Editable Installation**: Jesse is installed in editable mode with the upgrade flag:

```bash
pip install -e . -U
```

This allows the tests to run against the current codebase without requiring a full package build and installation [.github/workflows/python-package.yml:50]().

Sources: [.github/workflows/python-package.yml:44-51]()

---

## Caching Strategy

### Cache Configuration

Jesse implements pip dependency caching to significantly reduce CI/CD pipeline execution time by avoiding redundant package downloads and installations.

**Cache Key Structure**:
```
${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
```

**Components**:
- `runner.os`: Operating system identifier (Linux, macOS, Windows)
- `pip`: Cache namespace
- `hashFiles('**/requirements.txt')`: SHA hash of `requirements.txt` contents

**Cache Behavior**:
The `actions/setup-python` action automatically handles pip caching when `cache: pip` is specified [.github/workflows/python-package.yml:43]().

| Scenario | Behavior |
|----------|----------|
| **First Run** | Downloads all dependencies, stores in cache |
| **Subsequent Runs (no changes)** | Restores full cache, skips downloads |
| **`requirements.txt` Modified** | Cache invalidates, new dependencies downloaded and cached |
| **Different OS** | No cache hit, fresh installation |

The cache is scoped per operating system and per requirements file hash, ensuring that incompatible dependencies are never reused across platforms.

Sources: [.github/workflows/python-package.yml:41-43]()

---

## Test Execution

### pytest Invocation

Tests are executed with a simple pytest command that relies on pytest's automatic test discovery:

```bash
python -m pytest
```

**Test Discovery Rules**:
- Searches for `test_*.py` and `*_test.py` files
- Discovers test functions prefixed with `test_`
- Discovers test classes prefixed with `Test`

**Environment Variable**: The `PYTEST_DISABLE_PLUGIN_AUTOLOAD` environment variable is set to `1` during test execution [.github/workflows/python-package.yml:54](). This can prevent unexpected plugin behavior or conflicts in CI environments.

### Shell Configuration

All commands in the workflow use `bash` as the shell, ensuring consistent behavior across Linux, macOS, and Windows runners:

```yaml
shell: bash
```

Sources: [.github/workflows/python-package.yml:52-57]()

### Test Execution Flow

```mermaid
graph TB
    Start["pytest Command Invoked<br/>(python -m pytest)"]
    Discovery["Test Discovery<br/>Scan for test_*.py files"]
    Collection["Test Collection<br/>Build test node tree"]
    Setup["Test Setup<br/>Fixtures and initialization"]
    Execution["Test Execution<br/>Run test functions"]
    Teardown["Test Teardown<br/>Cleanup"]
    Report["Generate Test Report"]
    Exit{"All Tests Pass?"}
    ExitCode0["Exit Code 0<br/>Success"]
    ExitCode1["Exit Code 1<br/>Failure"]
    
    Start --> Discovery
    Discovery --> Collection
    Collection --> Setup
    Setup --> Execution
    Execution --> Teardown
    Teardown --> Report
    Report --> Exit
    Exit -->|Yes| ExitCode0
    Exit -->|No| ExitCode1
```

**Exit Codes**:
- `0`: All tests passed, workflow marked as successful
- `1`: One or more tests failed, workflow marked as failed

Sources: [.github/workflows/python-package.yml:52-57]()

---

## Strategy-Driven Test Pattern

Jesse employs a specific pattern for testing strategy-related behavior, where assertions are placed within the strategy's lifecycle hooks rather than directly in the test function. This pattern is documented in [.claude/skills/jesse-strategy-tests/SKILL.md:1-185]().

### The Pattern

1.  **The Test Function**: A minimal test function in `tests/test_parent_strategy.py` that simply calls `single_route_backtest('StrategyName')`.
    ```python
    # Example from .claude/skills/jesse-strategy-tests/SKILL.md:17-19
    def test_on_close_position():
        single_route_backtest('TestOnClosePosition')
    ```
2.  **The Strategy**: A dedicated test strategy class (e.g., `TestOnClosePosition`) located in `jesse/strategies/TestOnClosePosition/__init__.py`. The class name, directory name, and the string passed to `single_route_backtest` must match. Assertions are placed within the strategy's lifecycle hooks (e.g., `on_close_position`, `before`, `after`).
    ```python
    # Example from .claude/skills/jesse-strategy-tests/SKILL.md:25-50
    class TestOnClosePosition(Strategy):
        def should_long(self):
            return self.price == 10

        def go_long(self):
            if self.price == 10:
                self.buy = 1, self.price

        def on_open_position(self, order):
            self.take_profit = 1, 12  # close the position at 12

        def on_close_position(self, order, closed_trade) -> None:
            assert closed_trade.exit_price == 12
            assert closed_trade.entry_price == 10
            assert closed_trade.qty == 1
            assert closed_trade.type == "long"
            assert closed_trade.timeframe == self.timeframe
            assert closed_trade.exchange == self.exchange
            assert closed_trade.symbol == self.symbol
    ```

### How Price Moves in Backtests

`single_route_backtest('Name')` defaults to a futures trading environment with leverage 1, fee 0, 1m timeframe, and an "up-trend" of 100 candles. The close prices for these candles are `1, 2, 3, ..., 99`. This allows strategies to trigger actions based on `self.price` moving sequentially [.claude/skills/jesse-strategy-tests/SKILL.md:56-62]().

Parameters for `single_route_backtest` include:
- `strategy_name`
- `is_futures_trading`
- `leverage`
- `leverage_mode`
- `trend` (`'up'` or `'down'`)
- `fee`
- `candles_count`
- `timeframe`

For multi-route scenarios, `two_routes_backtest()` or `two_data_routes_backtest()` from `jesse.testing_utils` can be used [.claude/skills/jesse-strategy-tests/SKILL.md:70-83]().

### Asserting Engine/Exchange State

Assertions about engine or exchange state (e.g., balances) can be made within `before()` or `after()` lifecycle hooks, gated by `self.price` or `self.index`. The `store` singleton provides access to internal objects like `store.exchanges`, `store.positions`, `store.orders`, and `store.closed_trades` [.claude/skills/jesse-strategy-tests/SKILL.md:87-137]().

### Multi-Route Tests

`two_routes_backtest(name1, name2)` allows testing cross-route behavior. In such tests, strategies might not trade but instead observe and assert conditions. `self.index` can be used to gate assertions based on the candle index [.claude/skills/jesse-strategy-tests/SKILL.md:141-179]().

### Lifecycle Hooks for Assertions

Assertions are placed in the hook that observes the behavior being tested:

| Hook | Signature | Fires when |
|---|---|---|
| `should_long` / `should_short` | `(self) -> bool` | Deciding whether to enter |
| `go_long` / `go_short` | `(self)` | Placing entry orders |
| `on_open_position` | `(self, order)` | Position is opened |
| `on_close_position` | `(self, order, closed_trade)` | Position is closed |
| `on_route_open_position` | `(self, route, order)` | Any route opens a position |
| `on_route_close_position` | `(self, route, order, closed_trade)` | Any route closes a position |
| `on_order_submission` | `(self, order)` | Order is submitted to exchange |
| `on_order_cancellation` | `(self, order)` | Order is cancelled |
| `on_order_fill` | `(self, order)` | Order is filled |
| `before` | `(self)` | Before each candle |
| `after` | `(self)` | After each candle |

Sources: [.claude/skills/jesse-strategy-tests/SKILL.md:184-185]()

---

## Docker Integration for Testing

Jesse provides Docker configurations that support testing within a containerized environment. The `Dockerfile` at [Dockerfile:1-32]() includes stages specifically for running tests.

```mermaid
graph TD
    A[python:3.11-slim-bullseye] --> B{jesse_basic_env}
    B --> C[Install git, build-essential, libssl-dev]
    C --> D[pip install Cython numpy]
    D --> E[Copy requirements.txt]
    E --> F[pip install -r requirements.txt]
    F --> G[Copy .]
    G --> H[pip install -e .]

    H --> I{jesse_with_test_0}
    H --> J{jesse_with_test_1}

    I --> K[WORKDIR /home]
    J --> L[pip install codecov pytest-cov]
    L --> M[ENTRYPOINT pytest --cov=./]

    K --> N{jesse_final}
    M --> N

    subgraph Docker Build Stages
        B -- "Base Environment" --> H
        H -- "Test Stage 0 (No Test Tools)" --> I
        H -- "Test Stage 1 (With Test Tools)" --> J
        N -- "Final Image Selection" --> N
    end
```

The `Dockerfile` defines multiple build stages:
-   `jesse_basic_env`: Sets up the core Python environment, installs system dependencies, `Cython`, `numpy`, and project requirements, then installs Jesse in editable mode [Dockerfile:2-22]().
-   `jesse_with_test_0`: A stage for a basic environment without test tools [Dockerfile:24-25]().
-   `jesse_with_test_1`: This stage installs `codecov` and `pytest-cov` and sets the `ENTRYPOINT` to run `pytest --cov=./` [Dockerfile:27-29]().
-   `jesse_final`: Selects between `jesse_with_test_0` or `jesse_with_test_1` based on the `TEST_BUILD` ARG [Dockerfile:31-32]().

This setup allows for building a Docker image specifically configured to run tests and generate coverage reports, which can be integrated into CI pipelines or used for local development.

Sources: [Dockerfile:1-32]()

---

## Continuous Integration Benefits

### Platform Compatibility Validation

The matrix testing strategy ensures that Jesse works correctly across:

**Operating Systems**:
- Linux (Ubuntu x86_64, aarch64) - Primary deployment target for production servers
- macOS (Apple Silicon arm64) - Common development environment
- Windows (x86_64) - Desktop development environment (with specific exclusions)

**Python Versions**:
- Python 3.10 - Baseline support
- Python 3.11 - Modern features
- Python 3.12 - Latest stable
- Python 3.13 - Newest release (with specific exclusions)

### Early Issue Detection

The CI pipeline catches issues before they reach production:

| Issue Type | Detection Method |
|------------|------------------|
| **Import Errors** | Fail during package installation |
| **Syntax Errors** | Fail during test collection |
| **Logic Errors** | Fail during test execution |
| **Platform-Specific Bugs** | Fail on specific OS in matrix |
| **Version Compatibility** | Fail on specific Python version |
| **Security Vulnerabilities** | Detected by CodeQL analysis |

### Workflow Optimization

**Concurrency Management**: Prevents redundant test runs when multiple commits are pushed rapidly to the same branch [.github/workflows/python-package.yml:13-14]().

**Caching**: Reduces average build time by leveraging pip dependency caching [.github/workflows/python-package.yml:41-43]().

**Parallel Execution**: Matrix jobs run in parallel, providing fast feedback across all platform combinations [.github/workflows/python-package.yml:20-34]().

Sources: [.github/workflows/python-package.yml:1-63](), [.github/workflows/codeql-analysis.yml:1-82]()

---

## Testing Best Practices

### Running Tests Locally

Developers can run the same tests locally before pushing:

```bash
# Install pytest
pip install pytest

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_specific.py

# Run with coverage
pytest --cov=jesse
```

### Test Organization Recommendations

While specific test files are not provided in the sources, the pytest framework expects:

-   Test files in a `tests/` directory or scattered throughout the codebase
-   Test functions that are isolated and repeatable
-   Use of fixtures for common setup/teardown
-   Appropriate use of markers for categorizing tests

### Adding New Tests

When adding new functionality to Jesse:

1.  Create corresponding test files following `test_*.py` naming.
2.  Write test functions that validate the new functionality. For strategy-related behavior, follow the strategy-driven test pattern described above, placing assertions in strategy lifecycle hooks [.claude/skills/jesse-strategy-tests/SKILL.md:1-185]().
3.  Ensure tests pass locally with `pytest`.
4.  Push to a branch and create a pull request.
5.  Verify that all matrix jobs pass in GitHub Actions.

Sources: [.github/workflows/python-package.yml:58-62](), [.claude/skills/jesse-strategy-tests/SKILL.md:1-185]()

---

## Summary

Jesse's CI/CD infrastructure provides:

| Component | Implementation |
|-----------|----------------|
| **Testing Framework** | pytest with automatic discovery |
| **CI Platform** | GitHub Actions |
| **OS Support** | Ubuntu (x86_64, aarch64), macOS (arm64), Windows (x86_64) |
| **Python Support** | 3.10, 3.11, 3.12, 3.13 |
| **Matrix Jobs** | 15 parallel jobs (4 OS × 4 Python versions - 1 excluded) |
| **Caching** | pip dependency caching via `actions/setup-python` |
| **Concurrency** | Automatic cancellation of redundant runs |
| **Execution** | Triggered on push/PR to master branch |
| **Security Analysis** | CodeQL workflow for vulnerability scanning |
| **Docker Support** | Multi-stage Dockerfile for test environment setup |

This robust testing infrastructure ensures that Jesse maintains high quality and compatibility across multiple platforms and Python versions, providing developers with fast feedback and preventing regressions from reaching production.

Sources: [.github/workflows/python-package.yml:1-63](), [.github/workflows/codeql-analysis.yml:1-82](), [Dockerfile:1-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/mcp/manager.py](jesse/mcp/manager.py)
- [jesse/mcp/resources/__init__.py](jesse/mcp/resources/__init__.py)
- [jesse/mcp/server.py](jesse/mcp/server.py)
- [jesse/mcp/test.py](jesse/mcp/test.py)
- [jesse/mcp/tools/general.py](jesse/mcp/tools/general.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Jesse trading framework.

## Core Domain Terms

### Strategy
The central logic component where trading rules are defined. Every strategy must inherit from the `Strategy` base class [jesse/strategies/Strategy.py:25-29](). It manages its own state, including indicators, current position, and order variables like `buy`, `sell`, `stop_loss`, and `take_profit` [jesse/strategies/Strategy.py:49-56]().

### Position
Represents the current holding of a specific asset on an exchange. It tracks `qty`, `entry_price`, and `current_price` [jesse/models/Position.py:6-12](). A position can be in one of three states: `long`, `short`, or `close` [jesse/models/Position.py:77-88]().
*   **Implementation:** Managed by the `Position` class [jesse/models/Position.py:6]().
*   **PNL Calculation:** Calculated as the difference between current value and entry cost, adjusted for side (long/short) [jesse/models/Position.py:146-163]().

### Order
An instruction sent to an exchange to buy or sell an asset. Orders have statuses such as `ACTIVE`, `EXECUTED`, `CANCELED`, `PARTIALLY_FILLED`, and `QUEUED` [jesse/models/Order.py:30]().
*   **Types:** Supported types include `MARKET`, `LIMIT`, and `STOP` [jesse/enums.py]().
*   **Persistence:** Orders are stored in the database via the `Order` model [jesse/models/Order.py:12]().

### Route
A configuration mapping a specific `exchange`, `symbol`, and `timeframe` to a `Strategy` [jesse/research/backtest.py:50-51](). The `router` system initializes these mappings to direct candle data to the correct strategy instances [jesse/modes/backtest_mode.py:110]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DNA** | A string representation of strategy hyperparameters used in optimization. | [jesse/helpers.py:165-195]() |
| **HP** | Hyperparameters. Configuration variables for a strategy that can be tuned. | [jesse/strategies/Strategy.py:36]() |
| **PNL** | Profit and Loss. Can be absolute or percentage-based. | [jesse/helpers.py:224-244]() |
| **ROI** | Return on Investment. | [jesse/models/Position.py:100-108]() |
| **MCP** | Model Context Protocol. A server enabling AI agents to interact with Jesse. | [jesse/mcp/server.py]() |

---

## System Architecture Diagrams

### From Natural Language to Code Entities: Execution
The following diagram maps high-level concepts to the specific classes and functions that handle execution in Jesse.

Title: Execution Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Backtesting Process"]
        B["Trading Logic"]
        C["Order Execution"]
    end

    subgraph "Code Entity Space"
        A --> D["jesse.modes.backtest_mode.simulator"]
        B --> E["jesse.strategies.Strategy"]
        C --> F["jesse.services.broker.Broker"]
        
        D -- "iterates candles" --> E
        E -- "submits orders via" --> F
        F -- "updates" --> G["jesse.models.Order"]
    end
```
Sources: [jesse/modes/backtest_mode.py:158-170](), [jesse/strategies/Strategy.py:25](), [jesse/services/broker.py]()

### From Natural Language to Code Entities: State Management
This diagram shows how the conceptual "System State" is represented by concrete code objects in the Jesse `store`.

Title: State Representation Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        State["System State"]
        Balance["Wallet Balance"]
        ActiveOrders["Open Orders"]
        MarketData["Price History"]
    end

    subgraph "Code Entity Space"
        State --> Store["jesse.store.store"]
        Balance --> AppState["store.app"]
        ActiveOrders --> OrdersState["jesse.store.state_orders.OrdersState"]
        MarketData --> CandlesState["store.candles"]
        
        OrdersState -- "contains" --> OrderModel["jesse.models.Order"]
    end
```
Sources: [jesse/store/state_orders.py:9](), [jesse/modes/backtest_mode.py:112-124](), [jesse/models/Order.py:12]()

---

## Key Calculations

### PNL Estimation
The framework provides helper functions to estimate PNL before a trade is finalized.
*   **Absolute PNL:** `(qty * (exit_price - entry_price))` for longs, reversed for shorts, minus fees [jesse/helpers.py:224-233]().
*   **Entry Price Averaging:** When increasing a position, the new entry price is calculated as:
    `((abs(order_qty) * order_price) + (abs(current_qty) * current_entry_price)) / (abs(order_qty) + abs(current_qty))` [jesse/helpers.py:206-221]().

### Risk Management
Jesse includes utilities for calculating position sizes based on risk.
*   **Risk to Size:** Determines the capital to allocate based on a percentage of total capital and the distance to the stop loss [jesse/utils.py:169-185]().
*   **Size to Qty:** Converts the allocated capital (size) into the asset quantity (qty) based on current price and exchange fees [jesse/utils.py:188-208]().

---

## Metrics & Reporting

Jesse generates a variety of performance metrics after a backtest session:
*   **Daily Balance:** Tracked in `store.app.daily_balance` to compute equity curves [jesse/services/charts.py:185]().
*   **Drawdown:** Calculated as the percentage drop from the equity peak [jesse/services/charts.py:64-74]().
*   **Charts:** The `charts` service generates visual reports including equity curves, drawdown maps, and monthly return heatmaps using `matplotlib` [jesse/services/charts.py:17-61]().

Sources: [jesse/strategies/Strategy.py](), [jesse/models/Position.py](), [jesse/models/Order.py](), [jesse/helpers.py](), [jesse/utils.py](), [jesse/modes/backtest_mode.py](), [jesse/services/charts.py](), [jesse/store/state_orders.py]()