# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



RQAlpha is a quantitative trading framework that provides an integrated environment for algorithmic trading strategy development, backtesting, and deployment. Developed by Ricequant, it covers the complete workflow from data acquisition and strategy development to execution and performance analysis.

**仅限非商业使用。商业使用需联系 public@ricequant.com 获取授权。**

## Purpose and Capabilities

RQAlpha serves as a production-grade algorithmic trading platform with the following core capabilities:

| Capability | Description |
|------------|-------------|
| **Strategy Development** | Python-based strategy framework with约定函数 pattern (`init`, `handle_bar`, `handle_tick`, etc.) |
| **Backtesting Engine** | Event-driven backtesting with日线/分钟线/Tick级别回测 support via [rqalpha/core/executor.py:1-100]() |
| **Data Management** | Unified data access through `DataProxy` with bundle-based storage (HDF5) |
| **Order Execution** | Simulation and signal modes with `SimulationBroker` and pluggable matchers |
| **Portfolio Management** | Three-tier hierarchy: `Portfolio` → `Account` → `Position` |
| **Risk Management** | Pre-trade validation through frontend validators (cash, position, order style) |
| **Performance Analysis** | Built-in `sys_analyser` mod for metrics calculation and report generation |
| **Extensibility** | Mod system (`AbstractMod` interface) for custom functionality |

The framework is designed for flexibility: the same strategy code can run in backtest, paper trading, or live trading environments by adjusting configuration without code changes.

Sources: [rqalpha/main.py:1-337](), [README.rst:32-52](), [rqalpha/__init__.py:18-221]()

## Architectural Philosophy

RQAlpha follows several key design principles:

### Event-Driven Architecture
The system uses `EventBus` ([rqalpha/core/events.py]()) as the central pub/sub mechanism. Components communicate through events (`EVENT.BEFORE_TRADING`, `EVENT.BAR`, `EVENT.TRADE`, etc.) rather than direct coupling. Strategy code subscribes to events via约定函数 (e.g., `handle_bar` subscribes to `BAR` events).

### Environment Singleton Pattern
`Environment` ([rqalpha/environment.py]()) acts as a service locator and dependency injection container. All core components register with `Environment` during startup (`env.set_broker()`, `env.set_data_proxy()`, etc.) and are accessible throughout execution.

### Three-Tier Configuration
Configuration merges three layers with increasing priority: defaults (`config.yml`) → user config (`~/.rqalpha/config.yml`) → CLI arguments. Strategy code can specify `__config__` dict for strategy-specific overrides. See [rqalpha/utils/config.py:118-186]().

### Mod-Based Extension
The `ModHandler` ([rqalpha/mod/__init__.py]()) manages lifecycle (`start_up`, `tear_down`) for both system and custom mods. Mods can inject components via extension points: `set_broker`, `add_frontend_validator`, `export_as_api`, etc. This enables clean separation between core framework and domain-specific logic.

### Pluggable Components
Key components implement abstract interfaces (`AbstractBroker`, `AbstractMatcher`, `AbstractTransactionCostDecider`) allowing custom implementations. The `@instype_singledispatch` decorator enables instrument-type-specific implementations of trading APIs.

Sources: [rqalpha/main.py:133-252](), [rqalpha/environment.py:1-200](), [rqalpha/mod/__init__.py:1-100](), [rqalpha/utils/config.py:74-186]()

## System Architecture

### Overall System Architecture

The following diagram shows RQAlpha's layered architecture with three main tiers: User Interface, Core Orchestration, and Domain Layers.

**Overall System Architecture and Component Relationships**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>rqalpha run/mod/download-bundle"]
        Strategy["User Strategy Code<br/>init/handle_bar/before_trading"]
        IPython["IPython Integration<br/>Jupyter Notebooks"]
    end
    
    subgraph "Core Orchestration Layer"
        Main["main.run<br/>Execution Orchestrator"]
        Env["Environment Singleton<br/>Component Registry & State"]
        EventBus["Event Bus<br/>Pub/Sub System"]
        Executor["Executor<br/>Strategy Loop Driver"]
    end
    
    subgraph "Data Layer"
        DataProxy["DataProxy<br/>Unified Data Access"]
        DataSource["BaseDataSource<br/>Data Provider"]
        Bundle["Data Bundle<br/>HDF5 Files"]
        RQDatac["RQDatac API<br/>Real-time Updates"]
    end
    
    subgraph "Trading Layer"
        APIs["Trading APIs<br/>order_shares/order_target_portfolio"]
        Broker["SimulationBroker<br/>Order Management"]
        Matcher["Matcher<br/>Order Execution Engine"]
        TxCost["TransactionCostDecider<br/>Fee Calculation"]
    end
    
    subgraph "Account Layer"
        Portfolio["Portfolio<br/>Multi-Account Container"]
        Account["Account<br/>Cash & Positions"]
        Position["Position<br/>Holdings & P&L"]
    end
    
    subgraph "Mod System"
        ModLoader["Mod Loader<br/>Plugin Manager"]
        SysAccounts["sys_accounts<br/>Account Models"]
        SysSimulation["sys_simulation<br/>Matching Engine"]
        SysAnalyser["sys_analyser<br/>Performance Metrics"]
        SysRisk["sys_risk<br/>Risk Control"]
    end
    
    CLI --> Main
    Strategy --> Main
    IPython --> Main
    
    Main --> Env
    Main --> EventBus
    Main --> Executor
    Main --> ModLoader
    
    Env --> DataProxy
    Env --> Broker
    Env --> Portfolio
    Env --> ModLoader
    
    DataProxy --> DataSource
    DataSource --> Bundle
    DataSource -.optional.-> RQDatac
    
    Strategy --> APIs
    APIs --> SysAccounts
    SysAccounts --> Broker
    Broker --> Matcher
    Broker --> Account
    Matcher --> TxCost
    
    Portfolio --> Account
    Account --> Position
    
    ModLoader --> SysAccounts
    ModLoader --> SysSimulation
    ModLoader --> SysAnalyser
    ModLoader --> SysRisk
    
    SysSimulation --> Broker
    SysSimulation --> Matcher
    
    EventBus -.events.-> Strategy
    EventBus -.events.-> Account
    EventBus -.events.-> SysAnalyser
```

**Analysis**: The architecture separates concerns into distinct layers. The **User Interface Layer** provides three entry points: CLI (via `rqalpha/cmds/`), direct strategy code with约定函数, and IPython magic commands. The **Core Orchestration Layer** features `main.run()` as the execution orchestrator, `Environment` as a singleton service locator, `EventBus` for pub/sub coordination, and `Executor` driving the main loop. The **Domain Layers** handle specific responsibilities: Data (via `DataProxy` → `BaseDataSource` → bundle/RQDatac), Trading (APIs route through `sys_accounts` to `SimulationBroker` and `Matcher`), and Account (three-tier `Portfolio`/`Account`/`Position` hierarchy). The **Mod System** enables dynamic extension, with system mods providing core functionality (account models, simulation, analysis, risk) and custom mods extending behavior without core modifications.

Sources: [rqalpha/main.py:133-252](), [rqalpha/environment.py:1-200](), [rqalpha/__main__.py:17-27](), [rqalpha/mod/__init__.py:1-150]()

### Core Components

The following table maps architectural concepts to concrete code entities:

| Component | Code Entity | Location | Role |
|-----------|-------------|----------|------|
| Execution Orchestrator | `main.run()` | [rqalpha/main.py:133-252]() | Entry point; initializes Environment, ModHandler, DataProxy; drives lifecycle |
| Service Locator | `Environment` | [rqalpha/environment.py]() | Singleton holding references to broker, data_proxy, portfolio, event_bus, mod_dict |
| Pub/Sub System | `EventBus` | [rqalpha/core/events.py]() | Publishes events (`EVENT.BAR`, `EVENT.TRADE`, etc.); strategies subscribe via约定函数 |
| Strategy Container | `Strategy` | [rqalpha/core/strategy.py]() | Wraps user-defined functions; calls `init()`, `handle_bar()`, etc. in response to events |
| Loop Driver | `Executor` | [rqalpha/core/executor.py]() | Iterates over event source; publishes `BEFORE_TRADING`, `BAR`, `AFTER_TRADING`, `SETTLEMENT` |
| Strategy Loader | `FileStrategyLoader`, `SourceCodeStrategyLoader` | [rqalpha/core/strategy_loader.py:23-49]() | Loads strategy code from file/string/functions; compiles and injects APIs into scope |
| Plugin Manager | `ModHandler` | [rqalpha/mod/__init__.py]() | Loads enabled mods; calls `start_up()` for initialization, `tear_down()` for cleanup |

Sources: [rqalpha/main.py:67-252](), [rqalpha/environment.py:1-200](), [rqalpha/core/strategy_loader.py:23-49](), [rqalpha/mod/__init__.py:1-150]()

## Execution Flow

The following sequence diagram illustrates the complete lifecycle from CLI invocation through strategy execution to result generation.

**Strategy Execution Lifecycle Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI / main.run"]
    participant ModLoader
    participant Env["Environment"]
    participant DataSource
    participant EventBus
    participant Strategy
    participant Executor
    participant Broker
    
    User->>CLI: rqalpha run -f strategy.py
    CLI->>CLI: parse_config (config.yml + CLI args)
    CLI->>Env: Environment(config)
    CLI->>ModLoader: load enabled mods
    ModLoader->>Env: register components (broker, validators, etc)
    CLI->>DataSource: initialize & register
    DataSource->>DataSource: load instruments from bundle
    
    CLI->>EventBus: publish POST_SYSTEM_INIT
    CLI->>Strategy: load strategy code
    CLI->>Strategy: inject APIs (order_shares, history_bars)
    CLI->>Strategy: call init(context)
    
    CLI->>EventBus: publish BEFORE_STRATEGY_RUN
    
    loop For each trading day/bar/tick
        EventBus->>Strategy: BEFORE_TRADING
        Strategy->>DataSource: history_bars() / get_price()
        
        loop Bar/Tick events
            Executor->>EventBus: BAR/TICK event
            EventBus->>Strategy: handle_bar(context, bar_dict)
            Strategy->>Broker: order_shares() / order_target_value()
            Broker->>Broker: validate order (risk checks)
            Broker->>EventBus: ORDER_PENDING_NEW
            Broker->>Broker: freeze cash
            Broker->>Broker: match order (simulation)
            Broker->>EventBus: TRADE
            EventBus->>Broker: update positions
        end
        
        EventBus->>Strategy: AFTER_TRADING
        EventBus->>Broker: SETTLEMENT
        Broker->>Broker: calculate P&L, management fees
    end
    
    CLI->>EventBus: publish POST_STRATEGY_RUN
    CLI->>ModLoader: tear_down all mods
    ModLoader->>ModLoader: sys_analyser generates reports
    CLI->>User: return results (pkl/plots/csv)
```

**Analysis**: The lifecycle begins with CLI parsing configuration (3-tier merge: defaults → config.yml → CLI args), then initializes `Environment` as the central registry. `ModLoader` activates enabled mods which inject components (broker, validators, cost calculators). `DataSource` loads instruments from the bundle. The system publishes `POST_SYSTEM_INIT`, loads strategy code with injected APIs, calls `init(context)`, then publishes `BEFORE_STRATEGY_RUN`. The `Executor` drives the main loop: for each trading period, `BEFORE_TRADING` fires, then `BAR`/`TICK` events trigger `handle_bar()` where strategies query data and place orders. Orders flow through validation, cash freezing, matching, and trade generation. `AFTER_TRADING` and `SETTLEMENT` handle cleanup and P&L. Finally, `POST_STRATEGY_RUN` triggers, mods tear down (sys_analyser generates reports), and results return.

Sources: [rqalpha/main.py:133-252](), [rqalpha/core/executor.py:1-100](), [rqalpha/mod/__init__.py:1-150]()

## Module System (Mods)

RQAlpha's Mod system enables clean extension without modifying core code. Mods implement the `AbstractMod` interface with `start_up()` and `tear_down()` lifecycle hooks.

**Mod System Extension Architecture**

```mermaid
graph TB
    subgraph "Core Framework"
        Main["main.run"]
        Env["Environment"]
        ModHandler["ModHandler<br/>Mod Orchestrator"]
    end
    
    subgraph "Mod Lifecycle"
        LoadMod["load_mod<br/>Import & Instantiate"]
        StartUp["start_up<br/>Component Registration"]
        TearDown["tear_down<br/>Cleanup & Reports"]
    end
    
    subgraph "Extension Points"
        SetBroker["set_broker"]
        SetDataSource["set_data_source"]
        AddValidator["add_frontend_validator"]
        SetTxCost["set_transaction_cost_decider"]
        ExportAPI["export_as_api<br/>Inject Strategy APIs"]
        SetAccountModel["set_account_model"]
        SetSmartOrder["set_smart_order"]
    end
    
    subgraph "System Mods"
        SysAccounts["sys_accounts<br/>Account Models & APIs"]
        SysSimulation["sys_simulation<br/>Broker & Matcher"]
        SysAnalyser["sys_analyser<br/>Performance Metrics"]
        SysRisk["sys_risk<br/>Validators"]
        SysTxCost["sys_transaction_cost<br/>Fee Calculators"]
        SysScheduler["sys_scheduler<br/>Timer Functions"]
    end
    
    subgraph "Custom Mod Example"
        CustomMod["CustomMod<br/>User Extension"]
        CustomLogic["Custom Logic:<br/>- Custom data source<br/>- Custom broker<br/>- Custom validators<br/>- Injected APIs"]
    end
    
    Main --> ModHandler
    ModHandler --> LoadMod
    LoadMod --> SysAccounts
    LoadMod --> SysSimulation
    LoadMod --> SysAnalyser
    LoadMod --> SysRisk
    LoadMod --> SysTxCost
    LoadMod --> SysScheduler
    LoadMod --> CustomMod
    
    LoadMod --> StartUp
    StartUp --> SetBroker
    StartUp --> SetDataSource
    StartUp --> AddValidator
    StartUp --> SetTxCost
    StartUp --> ExportAPI
    StartUp --> SetAccountModel
    StartUp --> SetSmartOrder
    
    SetBroker --> Env
    SetDataSource --> Env
    AddValidator --> Env
    SetTxCost --> Env
    ExportAPI --> Env
    SetAccountModel --> Env
    SetSmartOrder --> Env
    
    SysAccounts --> ExportAPI
    SysAccounts --> SetAccountModel
    SysSimulation --> SetBroker
    SysAnalyser --> TearDown
    SysRisk --> AddValidator
    SysTxCost --> SetTxCost
    CustomMod --> CustomLogic
    
    Config["config.yml<br/>mod.*.enabled"] -.controls.-> LoadMod
    CLI["rqalpha mod list/enable/disable"] -.modifies.-> Config
```

**Analysis**: The Mod System enables extension without core modification. `ModHandler` orchestrates the lifecycle: `load_mod` imports and instantiates mods based on `config.yml`, then calls `start_up` where mods register components. Extension points include: `set_broker` (SimulationBroker), `set_data_source` (BaseDataSource), `add_frontend_validator` (risk checks), `set_transaction_cost_decider` (fee calculators), `export_as_api` (inject strategy APIs), `set_account_model` (custom account types), and `set_smart_order` (intelligent order routing). System Mods provide core functionality: `sys_accounts` (account models + trading APIs), `sys_simulation` (broker + matcher), `sys_analyser` (performance metrics + reports), `sys_risk` (validators), `sys_transaction_cost` (fee calculation), `sys_scheduler` (timers). Custom Mods can replace any component (data source, broker) or inject new APIs. The CLI provides mod management commands (`list`/`enable`/`disable`) that modify `config.yml`. This plugin architecture separates concerns and allows users to customize behavior by enabling/disabling mods or creating custom extensions.

### System Mods Overview

| Mod | Location | Key Functions |
|-----|----------|---------------|
| `sys_accounts` | [rqalpha/mod/rqalpha_mod_sys_accounts/]() | Provides account models (`StockAccount`, `FutureAccount`), position models (`StockPosition`, `FuturePosition`), and trading APIs (`order_shares`, `buy_open`, etc.) |
| `sys_simulation` | [rqalpha/mod/rqalpha_mod_sys_simulation/]() | Registers `SimulationBroker` for order management and `SimulationEventSource` for bar/tick events; configures matchers |
| `sys_analyser` | [rqalpha/mod/rqalpha_mod_sys_analyser/]() | Collects portfolio snapshots, calculates risk metrics (Sharpe, max_drawdown), generates reports (CSV, Excel, plots) |
| `sys_risk` | [rqalpha/mod/rqalpha_mod_sys_risk/]() | Adds frontend validators: `CashValidator`, `PositionValidator`, `OrderStyleValidator` |
| `sys_transaction_cost` | [rqalpha/mod/rqalpha_mod_sys_transaction_cost/]() | Implements `StockTransactionCostDecider` and `FutureTransactionCostDecider` for commission and tax calculation |
| `sys_scheduler` | [rqalpha/mod/rqalpha_mod_sys_scheduler/]() | Provides `scheduler.run_daily()`, `scheduler.run_weekly()` for timed callbacks |

Sources: [README.rst:90-100](), [rqalpha/main.py:137-147](), [rqalpha/mod/__init__.py:1-150]()

## Data Management

RQAlpha's data system provides a layered architecture for data access, from high-level strategy APIs down to storage backends.

**Data Flow and Bundle Management**

```mermaid
graph TB
    subgraph "Data Acquisition"
        RQDatacSrc["RQDatac Service<br/>Real-time Market Data"]
        BundleGen["Bundle Generation<br/>gen_instruments/gen_trading_dates"]
        Tasks["Parallel Tasks<br/>GenerateDayBarTask/DividendBundle"]
    end
    
    subgraph "Data Storage"
        Bundle["Bundle Directory<br/>~/.rqalpha/bundle/"]
        InstrumentsPk["instruments.pk<br/>Instrument Metadata"]
        StocksH5["stocks.h5<br/>Daily Bars"]
        FuturesH5["futures.h5<br/>Futures Data"]
        DividendsH5["dividends.h5<br/>Corporate Actions"]
        TradingDatesNpy["trading_dates.npy<br/>Calendar"]
    end
    
    subgraph "Storage Layer (storages.py)"
        DayBarStore["DayBarStore<br/>Bar Data Reader"]
        DividendStore["DividendStore<br/>Dividend Reader"]
        InstrumentStore["load_instruments_from_pkl<br/>Instrument Loader"]
        CalendarStore["ExchangeTradingCalendarStore<br/>Calendar Reader"]
    end
    
    subgraph "Data Source Layer"
        BaseDataSource["BaseDataSource<br/>Data Facade"]
        Cache["LRU Caches<br/>_all_day_bars_of<br/>_filtered_day_bars"]
    end
    
    subgraph "Access Layer"
        DataProxy["DataProxy<br/>+ TradingDatesMixin"]
        Methods["Methods:<br/>history_bars<br/>get_bar<br/>get_dividend<br/>get_instruments<br/>get_trading_dates"]
    end
    
    subgraph "Strategy Layer"
        Strategy["User Strategy<br/>history_bars/instruments APIs"]
    end
    
    RQDatacSrc -->|fetch| BundleGen
    BundleGen -->|parallel execution| Tasks
    Tasks -->|write| InstrumentsPk
    Tasks -->|write| StocksH5
    Tasks -->|write| FuturesH5
    Tasks -->|write| DividendsH5
    Tasks -->|write| TradingDatesNpy
    
    InstrumentsPk --> InstrumentStore
    StocksH5 --> DayBarStore
    FuturesH5 --> DayBarStore
    DividendsH5 --> DividendStore
    TradingDatesNpy --> CalendarStore
    
    InstrumentStore --> BaseDataSource
    DayBarStore --> BaseDataSource
    DividendStore --> BaseDataSource
    CalendarStore --> BaseDataSource
    
    BaseDataSource --> Cache
    Cache --> DataProxy
    BaseDataSource --> DataProxy
    
    DataProxy --> Methods
    Methods --> Strategy
    
    User["CLI: download-bundle/update-bundle"] -.triggers.-> BundleGen
```

**Analysis**: Data flows from RQDatac (or manual bundle generation) through parallel tasks into HDF5/pickle files stored in `~/.rqalpha/bundle/`. The Storage Layer provides low-level readers (`DayBarStore`, `DividendStore`, etc.) that load from these files. `BaseDataSource` acts as a facade, registering stores and providing unified access with LRU caching (`_all_day_bars_of`, `_filtered_day_bars`). `DataProxy` inherits `TradingDatesMixin` for calendar operations and exposes high-level methods (`history_bars`, `get_bar`, `get_instruments`). Strategies call these methods without knowing the underlying storage format. The bundle can be updated via CLI commands (`download-bundle`, `update-bundle`) which trigger the generation pipeline.

### Key Data APIs

Strategy code accesses data through the following APIs injected by `DataProxy`:

| API Function | Description | Example |
|--------------|-------------|---------|
| `history_bars(order_book_id, bar_count, frequency, fields)` | Get historical bars | `history_bars("000001.XSHE", 20, "1d", "close")` |
| `get_bar(order_book_id, frequency)` | Get current bar | `get_bar("000001.XSHE", "1d")` |
| `instruments(order_book_id)` | Get instrument metadata | `instruments("000001.XSHE")` |
| `all_instruments(type)` | Get all instruments of type | `all_instruments("CS")` |
| `get_trading_dates(start_date, end_date)` | Get trading calendar | `get_trading_dates("2020-01-01", "2020-12-31")` |
| `current_snapshot(order_book_id)` | Get real-time snapshot | `current_snapshot("000001.XSHE")` |

Sources: [rqalpha/main.py:149-156](), [rqalpha/data/base_data_source.py:1-200](), [rqalpha/data/data_proxy.py:1-300]()

## Portfolio and Account System

The portfolio system uses a three-tier hierarchy with event-driven state management.

**Portfolio/Account/Position State Management**

```mermaid
graph TB
    subgraph "Portfolio Level"
        Portfolio["Portfolio<br/>unit_net_value<br/>total_value<br/>daily_pnl"]
        Units["_units & _static_unit_net_value<br/>For deposit/withdraw tracking"]
    end
    
    subgraph "Account Level"
        StockAccount["Stock Account<br/>_total_cash<br/>_frozen_cash<br/>_cash_liabilities"]
        FutureAccount["Future Account<br/>margin aggregation<br/>mark-to-market"]
        BondAccount["Bond Account<br/>custom account type"]
    end
    
    subgraph "Position Level"
        StockPos["StockPosition<br/>_quantity<br/>_avg_price<br/>_non_closable<br/>_dividend_receivable"]
        FuturePos["FuturePosition<br/>old_quantity<br/>today_quantity<br/>margin calculation"]
        PositionQueue["PositionQueue<br/>FIFO trade batches<br/>closable tracking"]
    end
    
    subgraph "Event-Driven Updates"
        PreTrading["PRE_BEFORE_TRADING<br/>Process dividends/splits<br/>Reset daily counters"]
        Trading["TRADE<br/>Update quantity<br/>Update avg_price<br/>Freeze/unfreeze cash"]
        Settlement["SETTLEMENT<br/>Mark-to-market<br/>Management fees<br/>Forced liquidation"]
        PostSettlement["POST_SETTLEMENT<br/>Clear cached properties"]
    end
    
    subgraph "P&L Components"
        PositionPnL["position_pnl<br/>Old quantity × ΔPrice"]
        TradingPnL["trading_pnl<br/>New trades × ΔPrice"]
        TxCost["transaction_cost<br/>Cumulative fees"]
        DailyPnL["daily_pnl<br/>Sum of components"]
    end
    
    Portfolio --> StockAccount
    Portfolio --> FutureAccount
    Portfolio --> BondAccount
    Portfolio --> Units
    
    StockAccount --> StockPos
    FutureAccount --> FuturePos
    
    StockPos --> PositionQueue
    FuturePos --> PositionQueue
    
    EventBus["Event Bus"] --> PreTrading
    EventBus --> Trading
    EventBus --> Settlement
    EventBus --> PostSettlement
    
    PreTrading -->|before_trading| StockPos
    PreTrading -->|before_trading| FuturePos
    Trading -->|apply_trade| StockPos
    Trading -->|apply_trade| FuturePos
    Settlement -->|settlement| StockAccount
    Settlement -->|settlement| FutureAccount
    PostSettlement -->|post_settlement| FuturePos
    
    StockPos --> PositionPnL
    StockPos --> TradingPnL
    StockPos --> TxCost
    FuturePos --> PositionPnL
    FuturePos --> TradingPnL
    
    PositionPnL --> DailyPnL
    TradingPnL --> DailyPnL
    TxCost --> DailyPnL
    
    DailyPnL --> StockAccount
    DailyPnL --> FutureAccount
    StockAccount --> Portfolio
    FutureAccount --> Portfolio
```

**Analysis**: The Portfolio/Account/Position hierarchy manages financial state with clear separation of responsibilities. `Portfolio` (top level) calculates `unit_net_value` and `total_value`, tracking deposit/withdraw via `_units` and `_static_unit_net_value`. Accounts (middle level) manage cash (`_total_cash`, `_frozen_cash`, `_cash_liabilities` for financing) and aggregate positions. `StockAccount` handles T+1 restrictions; `FutureAccount` aggregates margin and performs mark-to-market. Positions (bottom level) track holdings for single instruments with direction (LONG/SHORT). `StockPosition` manages dividends (`_dividend_receivable` queue), splits, and T+1 closability (`_non_closable`). `FuturePosition` separates `old_quantity` from `today_quantity` for close_today operations and calculates margin dynamically. `PositionQueue` uses FIFO to track trade batches for accurate closable calculation. The system is event-driven: `PRE_BEFORE_TRADING` processes dividends/splits and resets daily counters; `TRADE` updates quantities and cash; `SETTLEMENT` performs mark-to-market, deducts fees, and checks forced liquidation; `POST_SETTLEMENT` clears caches. P&L has three components: `position_pnl` (overnight position × price change), `trading_pnl` (intraday trades × price change), `transaction_cost` (fees), aggregated into `daily_pnl` that flows up through Account to Portfolio.

Sources: [rqalpha/main.py:168-173](), [rqalpha/portfolio/__init__.py:1-100](), [CHANGELOG.rst:420-570]()

## Entry Points and Usage Modes

RQAlpha provides multiple entry points for different use cases:

### 1. Command Line Interface

The primary entry point is via CLI, implemented in [rqalpha/cmds/]() and [rqalpha/__main__.py:20-27]():

```bash
# Basic backtest
rqalpha run -f strategy.py -s 2020-01-01 -e 2020-12-31 --account stock 100000

# With additional options
rqalpha run -f strategy.py --account stock 100000 \
    --benchmark 000300.XSHG --plot --progress -o result.pkl

# Mod management
rqalpha mod list
rqalpha mod enable sys_analyser
rqalpha mod disable sys_progress

# Bundle management
rqalpha download-bundle
rqalpha update-bundle
```

### 2. Python API - Programmatic Execution

The Python API provides three strategy loading methods implemented in [rqalpha/__init__.py:66-210]():

| Function | Strategy Input | Use Case |
|----------|---------------|----------|
| `run_file(strategy_file_path, config)` | File path | Standard workflow; loads from `.py` file |
| `run_code(code, config)` | String | Dynamic code generation; useful for parameter optimization |
| `run_func(init=..., handle_bar=..., config=...)` | Function references | Programmatic strategy composition; useful for testing |

**Example: run_file**
```python
from rqalpha import run_file

config = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {"stock": 100000}
    }
}
result = run_file("strategy.py", config=config)
```

**Example: run_func**
```python
from rqalpha import run_func

def init(context):
    context.s1 = "000001.XSHE"
    
def handle_bar(context, bar_dict):
    order_shares(context.s1, 100)

config = {"base": {"accounts": {"stock": 100000}}}
result = run_func(config=config, init=init, handle_bar=handle_bar)
```

### 3. IPython/Jupyter Integration

RQAlpha provides IPython magic commands via [rqalpha/__init__.py:36-64]():

```python
# Load the extension
%load_ext rqalpha

# Run strategy in cell
%%rqalpha -s 20200101 -e 20201231 --account stock 100000

def init(context):
    context.s1 = "000001.XSHE"
    
def handle_bar(context, bar_dict):
    order_shares(context.s1, 100)
```

Results are automatically stored in `results` and `report` variables after execution.

Sources: [rqalpha/__init__.py:36-210](), [rqalpha/__main__.py:17-27](), [rqalpha/cmds/]()

## Configuration System

RQAlpha implements a five-tier configuration system with increasing precedence, implemented in [rqalpha/utils/config.py:118-186]():

### Configuration Merge Order

```
1. Default Config (rqalpha/config.yml)
   ↓ (merged by deep_update)
2. User Config (~/.rqalpha/config.yml)
   ↓ (merged by deep_update)
3. Project Config (./config.yml)
   ↓ (merged by deep_update)
4. Strategy __config__ dict (in strategy file)
   ↓ (merged by deep_update)
5. CLI Arguments (--account, --start-date, etc.)
```

Higher layers override lower layers. The final configuration is converted to `RqAttrDict` for attribute-style access (`config.base.start_date`).

### Key Configuration Sections

| Section | Location | Key Parameters | Description |
|---------|----------|----------------|-------------|
| `base` | [rqalpha/config.yml:8-50]() | `start_date`, `end_date`, `accounts`, `frequency`, `benchmark` | Core backtest parameters |
| `mod` | [rqalpha/mod_config.yml]() | `mod.sys_accounts.enabled`, `mod.sys_simulation.matching_type` | Mod enable/disable and configuration |
| `extra` | [rqalpha/config.yml:52-64]() | `log_level`, `context_vars`, `enable_profiler` | Logging, debugging, and advanced features |

### Example: Strategy-Level Configuration

Strategy files can define `__config__` to specify settings:

```python
def init(context):
    context.s1 = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.s1, 100)

__config__ = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {"stock": 100000},
        "benchmark": "000300.XSHG"
    },
    "mod": {
        "sys_analyser": {
            "enabled": True,
            "plot": True
        }
    }
}
```

This allows self-contained strategy files that can be run with just `rqalpha run -f strategy.py`.

### Configuration Parsing

The `parse_config()` function ([rqalpha/utils/config.py:118-186]()) performs:
1. Load and merge all config layers
2. Parse `accounts` dict (e.g., `{"stock": 100000}`)
3. Convert date strings to `datetime.date` objects
4. Parse `run_type` string to `RUN_TYPE` enum
5. Parse `persist_mode` string to `PERSIST_MODE` enum
6. Set `data_bundle_path` default to `~/.rqalpha/bundle` if not specified
7. Parse `future_info` for custom commission rates

Sources: [rqalpha/config.yml:1-65](), [rqalpha/utils/config.py:74-279]()

## Conclusion

RQAlpha provides a complete framework for algorithmic trading that can be used for strategy research, backtesting, and live trading. Its modular architecture makes it highly extensible while maintaining a consistent interface across different execution environments.

For more detailed information about specific components, please refer to the relevant sections in this wiki.

- To learn about the core architecture in more detail, see [Core Architecture](#1.1)
- For historical information about the system's development, see [System Evolution](#1.2)
- For installation instructions, see [Installation & Setup](#2)
- For API reference, see [Trading API](#3)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



This document provides a detailed explanation of RQAlpha's core architectural components, their interactions, and the design patterns that enable its extensibility. RQAlpha uses a three-tier, event-driven architecture that cleanly separates concerns between user interface, core orchestration, and domain-specific functionality.

## Architectural Overview

RQAlpha follows a **three-tier architecture** with clear separation between interface, orchestration, and domain layers. The system is built around several key design patterns: **Environment as Service Locator**, **Event-Driven Communication**, and **Plugin-Based Extension via Mods**.

### Three-Tier Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>rqalpha run/mod/download-bundle"]
        Strategy["User Strategy Code<br/>init/handle_bar/before_trading"]
        IPython["IPython Integration<br/>run_file/run_code/run_func"]
    end
    
    subgraph "Core Orchestration Layer"
        Main["main.run()<br/>Execution Orchestrator"]
        Env["Environment<br/>Service Locator Singleton"]
        EventBus["EventBus<br/>Pub/Sub Communication"]
        Executor["Executor<br/>Strategy Loop Driver"]
    end
    
    subgraph "Domain Layers"
        DataProxy["DataProxy<br/>Unified Data Access"]
        Broker["SimulationBroker<br/>Order Management"]
        Portfolio["Portfolio<br/>Multi-Account Container"]
        ModLoader["ModHandler<br/>Plugin Manager"]
    end
    
    CLI --> Main
    Strategy --> Main
    IPython --> Main
    
    Main --> Env
    Main --> EventBus
    Main --> Executor
    Main --> ModLoader
    
    Env --> DataProxy
    Env --> Broker
    Env --> Portfolio
    Env --> ModLoader
    
    EventBus -.events.-> Strategy
    EventBus -.events.-> Broker
    
    style Main fill:#e1f5ff,stroke:#333,stroke-width:4px
    style Env fill:#f9f,stroke:#333,stroke-width:3px
```

**User Interface Layer**: Entry points including CLI commands ([rqalpha/__main__.py:20-27]()), strategy code execution, and IPython integration ([rqalpha/__init__.py:36-63]()).

**Core Orchestration Layer**: Central execution engine ([rqalpha/main.py:133-252]()) that coordinates between Environment singleton, EventBus pub/sub system, and Executor loop driver.

**Domain Layers**: Specialized components for data access, trading execution, portfolio management, and plugin loading.

Sources: [rqalpha/main.py:133-252](), [rqalpha/__main__.py:20-27](), [rqalpha/__init__.py:36-63](), [rqalpha/environment.py:41-226]()

## Key Components

### Environment: Service Locator Singleton

The `Environment` class ([rqalpha/environment.py:41-226]()) implements the **Service Locator pattern** as a singleton, providing centralized access to all system components. It acts as the dependency injection container and maintains global state including current time (`calendar_dt`, `trading_dt`).

**Key Responsibilities**:
- **Component Registry**: Stores references to `data_proxy`, `broker`, `portfolio`, `event_bus`, `strategy_loader`, and mod instances
- **Time Management**: Maintains `calendar_dt` and `trading_dt` for the current execution context
- **Validator Management**: Manages frontend validators for order validation
- **Transaction Cost**: Provides transaction cost deciders for different instrument types
- **Global State**: Holds `global_vars` for cross-function state sharing and `_universe` for subscribed securities

**Environment as Service Locator Diagram**:

```mermaid
graph TD
    Main["main.run()"] -->|"creates"| Env["Environment Singleton"]
    
    subgraph "Environment._env (class variable)"
        Env -->|"set_data_proxy()"| DataProxy["data_proxy: DataProxy"]
        Env -->|"set_broker()"| Broker["broker: AbstractBroker"]
        Env -->|"set_portfolio()"| Portfolio["portfolio: Portfolio"]
        Env -->|"set_strategy_loader()"| StrategyLoader["strategy_loader: AbstractStrategyLoader"]
        Env -->|"property"| EventBus["event_bus: EventBus"]
        Env -->|"set_event_source()"| EventSource["event_source: AbstractEventSource"]
        Env -->|"property"| ModDict["mod_dict: Dict[str, AbstractMod]"]
        Env -->|"property"| Calendar["calendar_dt: datetime"]
        Env -->|"property"| Trading["trading_dt: datetime"]
    end
    
    Strategy["User Strategy"] -->|"Environment.get_instance()"| Env
    API["Trading APIs"] -->|"Environment.get_instance()"| Env
    Mods["Mods"] -->|"Environment.get_instance()"| Env
```

**Creation and Access**:
```python
# Created once in main.run
env = Environment(config, init_rqdatac(...))  # [rqalpha/main.py:134]()

# Accessed globally as singleton
env = Environment.get_instance()  # [rqalpha/environment.py:80-87]()
```

**Component Registration**:
```python
env.set_data_proxy(DataProxy(env.data_source, env.price_board))  # [rqalpha/main.py:154]()
env.set_portfolio(Portfolio(...))  # [rqalpha/main.py:170-172]()
env.set_broker(broker)  # called by sys_simulation mod
```

Sources: [rqalpha/environment.py:41-226](), [rqalpha/main.py:134](), [rqalpha/main.py:154](), [rqalpha/main.py:170-172]()

### EventBus: Pub/Sub Communication

The `EventBus` class provides a **publish-subscribe pattern** for loose coupling between components. It allows components to communicate without direct dependencies by publishing events and subscribing to event types.

**Event Publishing and Subscription**:

```mermaid
graph LR
    subgraph "Event Publishers"
        Main["main.run()"]
        Executor["Executor"]
        Broker["Broker"]
    end
    
    EventBus["EventBus<br/>event_bus"]
    
    subgraph "Event Subscribers"
        Strategy["Strategy<br/>(init/handle_bar/etc)"]
        Account["Account<br/>(settlement logic)"]
        Analyser["sys_analyser<br/>(performance tracking)"]
        Position["Position<br/>(P&L calculation)"]
    end
    
    Main -->|"POST_SYSTEM_INIT"| EventBus
    Main -->|"BEFORE_STRATEGY_RUN"| EventBus
    Executor -->|"BEFORE_TRADING"| EventBus
    Executor -->|"BAR/TICK"| EventBus
    Executor -->|"AFTER_TRADING"| EventBus
    Broker -->|"ORDER_PENDING_NEW"| EventBus
    Broker -->|"TRADE"| EventBus
    
    EventBus -->|"events"| Strategy
    EventBus -->|"events"| Account
    EventBus -->|"events"| Analyser
    EventBus -->|"events"| Position
```

**Key Events** (from `EVENT` enum):
- **Lifecycle**: `POST_SYSTEM_INIT`, `BEFORE_STRATEGY_RUN`, `POST_STRATEGY_RUN`
- **Trading Loop**: `BEFORE_TRADING`, `BAR`, `TICK`, `AFTER_TRADING`, `SETTLEMENT`
- **Order Flow**: `ORDER_PENDING_NEW`, `ORDER_CREATION_REJECT`, `ORDER_CANCELLATION_REJECT`, `TRADE`

**Usage Pattern**:
```python
# Publishing events
env.event_bus.publish_event(Event(EVENT.POST_SYSTEM_INIT))  # [rqalpha/main.py:174]()

# Subscribing to events (done internally by Strategy class)
env.event_bus.add_listener(EVENT.BAR, self._handle_bar)  # [rqalpha/core/strategy.py:58-67]()
```

Sources: [rqalpha/core/events.py:1-100](), [rqalpha/main.py:174](), [rqalpha/main.py:191](), [rqalpha/core/strategy.py:58-67]()

### Strategy Loader: Multiple Input Sources

The Strategy Loader abstracts strategy code loading from different sources. It implements the **Strategy pattern** to support three input methods: file path, source code string, or pre-defined functions.

**Strategy Loader Hierarchy**:

```mermaid
classDiagram
    class AbstractStrategyLoader {
        <<interface>>
        +load(scope) dict
    }
    
    class FileStrategyLoader {
        -_strategy_file_path: str
        +load(scope) dict
    }
    
    class SourceCodeStrategyLoader {
        -_code: str
        +load(scope) dict
    }
    
    class UserFuncStrategyLoader {
        -_user_funcs: dict
        +load(scope) dict
    }
    
    AbstractStrategyLoader <|-- FileStrategyLoader
    AbstractStrategyLoader <|-- SourceCodeStrategyLoader
    AbstractStrategyLoader <|-- UserFuncStrategyLoader
```

**Initialization Logic**:
```python
# Selection based on input parameters [rqalpha/main.py:98-104]()
if source_code is not None:
    return SourceCodeStrategyLoader(source_code)
elif user_funcs is not None:
    return UserFuncStrategyLoader(user_funcs)
else:
    return FileStrategyLoader(config.base.strategy_file)
```

**Scope Injection**: Each loader returns a `scope` dict containing strategy functions (`init`, `handle_bar`, etc.) merged with injected APIs from `get_strategy_apis()` ([rqalpha/main.py:107-109]()).

Sources: [rqalpha/interface.py:184-202](), [rqalpha/core/strategy_loader.py:23-49](), [rqalpha/main.py:98-109](), [rqalpha/main.py:176-179]()

### Executor: Strategy Loop Driver

The `Executor` ([rqalpha/core/executor.py:26-99]()) drives the main event loop, processing events from the `event_source` and publishing them to the `event_bus`. It orchestrates the sequence: `BEFORE_TRADING` → multiple `BAR`/`TICK` → `AFTER_TRADING` → `SETTLEMENT` for each trading day.

**Execution Loop Flow**:

```mermaid
sequenceDiagram
    participant Main as main.run()
    participant Executor as Executor
    participant EventSource as event_source
    participant EventBus as event_bus
    participant Strategy as Strategy
    
    Main->>Executor: executor.run(bar_dict)
    
    loop For each (calendar_dt, trading_dt, event_type) from event_source
        Executor->>Executor: env.update_time(calendar_dt, trading_dt)
        
        alt event_type == EVENT.BEFORE_TRADING
            Executor->>EventBus: publish(BEFORE_TRADING)
            EventBus->>Strategy: before_trading(context)
        else event_type == EVENT.BAR
            Executor->>EventBus: publish(BAR, bar_dict)
            EventBus->>Strategy: handle_bar(context, bar_dict)
        else event_type == EVENT.TICK
            Executor->>EventBus: publish(TICK, tick)
            EventBus->>Strategy: handle_tick(context, tick)
        else event_type == EVENT.AFTER_TRADING
            Executor->>EventBus: publish(AFTER_TRADING)
            EventBus->>Strategy: after_trading(context)
        else event_type == EVENT.SETTLEMENT
            Executor->>EventBus: publish(SETTLEMENT)
        end
    end
    
    Executor->>Main: return
```

**Event Source**: The `event_source` (typically `SimulationEventSource` for backtesting) is a generator that yields `(calendar_dt, trading_dt, event_type)` tuples ([rqalpha/main.py:167]()).

**Time Management**: For each event, `Executor` calls `env.update_time()` to maintain `calendar_dt` and `trading_dt` ([rqalpha/environment.py:199-202]()).

Sources: [rqalpha/core/executor.py:26-99](), [rqalpha/main.py:185-222](), [rqalpha/environment.py:199-202]()

### Strategy and StrategyContext

The `Strategy` class ([rqalpha/core/strategy.py:33-121]()) wraps user-defined strategy functions and registers them with the `EventBus`. The `StrategyContext` object ([rqalpha/core/strategy_context.py:33-82]()) is passed to strategy functions, providing access to portfolio, current time, and other runtime information.

**Strategy Component Interaction**:

```mermaid
graph TD
    Loader["StrategyLoader"] -->|"load(scope)"| Scope["scope dict with<br/>init/handle_bar/etc"]
    Scope --> Strategy["Strategy(event_bus, scope, ucontext)"]
    
    Strategy -->|"stores"| Functions["_init<br/>_handle_bar<br/>_handle_tick<br/>_before_trading<br/>_after_trading<br/>_open_auction"]
    
    Strategy -->|"registers with"| EventBus["event_bus"]
    
    Strategy -->|"passes to functions"| StrategyContext["StrategyContext (context)"]
    
    StrategyContext -->|"provides access"| Portfolio["context.portfolio"]
    StrategyContext -->|"provides access"| Now["context.now"]
    StrategyContext -->|"provides access"| RunInfo["context.run_info"]
    StrategyContext -->|"provides access"| Config["context.config"]
```

**Strategy Lifecycle**:
1. **Loading**: `StrategyLoader.load(scope)` returns scope dict with strategy functions ([rqalpha/main.py:179]())
2. **Wrapping**: `Strategy(event_bus, scope, ucontext)` stores function references ([rqalpha/main.py:188]())
3. **Registration**: Strategy constructor registers event listeners ([rqalpha/core/strategy.py:58-67]())
4. **Initialization**: `user_strategy.init()` calls user's `init(context)` ([rqalpha/main.py:201-203]())
5. **Execution**: EventBus triggers registered callbacks during execution loop

**StrategyContext Properties**:
- `context.portfolio`: Current portfolio state
- `context.now`: Current `trading_dt` as property
- `context.run_info`: Backtest configuration details (start_date, end_date, etc.)
- `context.config`: Full configuration object
- `context.universe`: List of subscribed securities

Sources: [rqalpha/core/strategy.py:33-121](), [rqalpha/core/strategy_context.py:33-82](), [rqalpha/main.py:176-203]()

## Complete Execution Flow

The following sequence diagram shows the complete lifecycle from CLI invocation to results output, including configuration parsing, component initialization, mod loading, strategy execution, and teardown.

**Full System Execution Sequence**:

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI/main.run()
    participant Config as parse_config()
    participant Env as Environment
    participant ModHandler as ModHandler
    participant DataSource as BaseDataSource
    participant EventBus as event_bus
    participant Strategy as Strategy
    participant Executor as Executor
    participant Broker as Broker
    
    User->>CLI: rqalpha run -f strategy.py
    CLI->>Config: parse_config(config.yml + CLI args)
    Config-->>CLI: merged config
    
    CLI->>Env: Environment(config)
    CLI->>ModHandler: ModHandler.set_env(env)
    CLI->>ModHandler: mod_handler.start_up()
    ModHandler->>Env: register components (broker, validators, etc)
    
    CLI->>DataSource: BaseDataSource(config.base)
    DataSource->>DataSource: load instruments from bundle
    CLI->>Env: env.set_data_source(data_source)
    CLI->>Env: env.set_data_proxy(DataProxy(...))
    
    CLI->>EventBus: publish(POST_SYSTEM_INIT)
    
    CLI->>Strategy: load strategy code
    CLI->>Strategy: inject APIs (order_shares, history_bars)
    CLI->>Strategy: strategy.init(context)
    
    CLI->>EventBus: publish(BEFORE_STRATEGY_RUN)
    
    loop For each trading day/bar/tick
        Executor->>EventBus: publish(BEFORE_TRADING)
        EventBus->>Strategy: before_trading(context)
        
        Executor->>EventBus: publish(BAR/TICK)
        EventBus->>Strategy: handle_bar(context, bar_dict)
        Strategy->>DataSource: history_bars() / get_price()
        Strategy->>Broker: order_shares() / order_target_value()
        Broker->>Broker: validate order (risk checks)
        Broker->>EventBus: publish(ORDER_PENDING_NEW)
        Broker->>Broker: match order (simulation)
        Broker->>EventBus: publish(TRADE)
        EventBus->>Broker: update positions
        
        Executor->>EventBus: publish(AFTER_TRADING)
        Executor->>EventBus: publish(SETTLEMENT)
        Broker->>Broker: calculate P&L, management fees
    end
    
    CLI->>EventBus: publish(POST_STRATEGY_RUN)
    CLI->>ModHandler: mod_handler.tear_down()
    ModHandler->>ModHandler: sys_analyser generates reports
    CLI->>User: return results (pkl/plots/csv)
```

**Configuration Parsing**: Three-tier merge of defaults → config.yml → CLI args ([rqalpha/utils/config.py:118-186]())

**Mod Loading**: `ModHandler.start_up()` activates enabled mods which inject components via extension points ([rqalpha/main.py:146-147]())

**Data Initialization**: `BaseDataSource` loads instruments and trading calendar from bundle ([rqalpha/main.py:149-150]())

**Strategy Execution**: `Executor.run()` drives the main loop ([rqalpha/main.py:221-222]())

Sources: [rqalpha/main.py:133-252](), [rqalpha/utils/config.py:118-186](), [rqalpha/core/executor.py:26-99]()

## DataProxy: Unified Data Access

The `DataProxy` class ([rqalpha/data/data_proxy.py:40-349]()) provides a unified, high-level interface for accessing market data. It inherits from `TradingDatesMixin` for calendar operations and wraps a `BaseDataSource` for actual data retrieval.

**Data Access Architecture**:

```mermaid
graph TB
    Strategy["User Strategy"] -->|"history_bars()<br/>instruments()<br/>current_snapshot()"| DataProxy["DataProxy"]
    
    DataProxy -->|"delegates to"| DataSource["BaseDataSource"]
    DataProxy -->|"inherits from"| TradingDatesMixin["TradingDatesMixin<br/>(calendar operations)"]
    
    DataSource -->|"uses"| DayBarStore["DayBarStore<br/>(HDF5 reader)"]
    DataSource -->|"uses"| InstrumentStore["InstrumentStore<br/>(pickle loader)"]
    DataSource -->|"uses"| DividendStore["DividendStore<br/>(HDF5 reader)"]
    
    DayBarStore --> Bundle["~/.rqalpha/bundle/<br/>stocks.h5<br/>futures.h5"]
    InstrumentStore --> InstrumentsPk["instruments.pk"]
    DividendStore --> DividendsH5["dividends.h5"]
    
    DataProxy -->|"caches results"| LRU["LRU Cache<br/>_get_prev_close<br/>_get_settlement<br/>instrument"]
```

**Key Methods**:
- `history_bars(order_book_id, bar_count, frequency, fields, dt)`: Get historical bar data ([rqalpha/data/data_proxy.py:206-223]())
- `instrument(sym_or_id)`: Get instrument object with LRU caching ([rqalpha/data/data_proxy.py:297-299]())
- `get_bar(order_book_id, dt, frequency)`: Get single bar data ([rqalpha/data/data_proxy.py:169-176]())
- `get_trading_dates(start_date, end_date)`: Get trading calendar range ([rqalpha/data/trading_dates_mixin.py:44-51]())
- `get_dividend(order_book_id)`: Get dividend information ([rqalpha/data/data_proxy.py:74-97]())

**Caching Strategy**: DataProxy uses `@lru_cache` decorators extensively to cache frequently accessed data like previous close prices, settlement prices, and instrument objects ([rqalpha/data/data_proxy.py:120-128](), [rqalpha/data/data_proxy.py:297-306]()).

**TradingDatesMixin**: Provides calendar utilities like `get_previous_trading_date()`, `get_next_trading_date()`, `is_trading_date()` ([rqalpha/data/trading_dates_mixin.py:34-120]()).

Sources: [rqalpha/data/data_proxy.py:40-349](), [rqalpha/data/trading_dates_mixin.py:34-120](), [rqalpha/main.py:154]()

## Mod System: Plugin Architecture

The Mod System enables extension without core modification through a plugin architecture. `ModHandler` ([rqalpha/mod/__init__.py:29-99]()) orchestrates mod lifecycle: loading, startup with component registration, and teardown.

**Mod Lifecycle and Extension Points**:

```mermaid
graph TB
    subgraph "Mod Orchestration"
        Main["main.run()"] --> ModHandler["ModHandler"]
        ModHandler -->|"1. load_mod()"| LoadPhase["Import & Instantiate"]
        ModHandler -->|"2. start_up()"| StartPhase["Component Registration"]
        ModHandler -->|"3. tear_down()"| TearPhase["Cleanup & Reports"]
    end
    
    subgraph "Extension Points"
        StartPhase --> SetBroker["env.set_broker()"]
        StartPhase --> SetDataSource["env.set_data_source()"]
        StartPhase --> AddValidator["env.add_frontend_validator()"]
        StartPhase --> SetTxCost["env.set_transaction_cost_decider()"]
        StartPhase --> ExportAPI["export_as_api()<br/>(inject strategy APIs)"]
        StartPhase --> SetAccountModel["set_account_model()"]
    end
    
    subgraph "System Mods"
        SysAccounts["sys_accounts<br/>(account models + APIs)"]
        SysSimulation["sys_simulation<br/>(broker + matcher)"]
        SysAnalyser["sys_analyser<br/>(performance metrics)"]
        SysRisk["sys_risk<br/>(validators)"]
        SysTxCost["sys_transaction_cost<br/>(fee calculators)"]
        SysScheduler["sys_scheduler<br/>(timers)"]
    end
    
    SetBroker --> SysSimulation
    ExportAPI --> SysAccounts
    AddValidator --> SysRisk
    SetTxCost --> SysTxCost
    TearPhase --> SysAnalyser
    
    Config["config.yml<br/>mod.*.enabled"] -.controls.-> LoadPhase
```

**Extension Points**:
- `env.set_broker(broker)`: Replace order execution engine
- `env.set_data_source(data_source)`: Replace data provider
- `env.add_frontend_validator(validator)`: Add order validation logic
- `env.set_transaction_cost_decider(decider)`: Customize fee calculation
- `export_as_api()`: Inject new trading APIs into strategy namespace ([rqalpha/api/__init__.py:1-50]())
- `set_account_model()`: Register custom account types

**System Mods**:

| Mod | Purpose | Key Components |
|-----|---------|----------------|
| sys_accounts | Account models and trading APIs | `StockAccount`, `FutureAccount`, API implementations |
| sys_simulation | Backtesting infrastructure | `SimulationBroker`, `DefaultMatcher`, `SimulationEventSource` |
| sys_analyser | Performance analytics | Metric calculation, report generation, plot storage |
| sys_risk | Risk management | `CashValidator`, `PositionValidator`, order validation |
| sys_transaction_cost | Fee calculation | Commission and tax calculators by instrument type |
| sys_scheduler | Scheduled execution | Timer functions for periodic strategy logic |

**Mod Configuration**: Mods are enabled/disabled via `config.yml` with `mod.{mod_name}.enabled` flag. CLI provides `rqalpha mod list/enable/disable` commands.

Sources: [rqalpha/mod/__init__.py:29-99](), [rqalpha/main.py:137-147](), [rqalpha/interface.py:626-649]()

## Portfolio/Account/Position Hierarchy

RQAlpha models financial state through a three-tier hierarchy: `Portfolio` → `Account` → `Position`. This design supports multi-account trading (e.g., simultaneous stock and futures accounts) with proper separation of concerns.

**Hierarchy and Event-Driven Updates**:

```mermaid
graph TB
    Portfolio["Portfolio<br/>(top level)"] -->|"contains"| StockAccount["StockAccount"]
    Portfolio -->|"contains"| FutureAccount["FutureAccount"]
    
    StockAccount -->|"_frozen_cash<br/>_total_cash"| StockCash["Cash Management"]
    FutureAccount -->|"margin calculation"| FutureCash["Margin Management"]
    
    StockAccount -->|"positions dict"| StockPos["StockPosition"]
    FutureAccount -->|"positions dict"| FuturePos["FuturePosition"]
    
    StockPos -->|"_quantity<br/>_avg_price<br/>_non_closable"| StockDetails["T+1 & Dividends"]
    FuturePos -->|"old_quantity<br/>today_quantity"| FutureDetails["Close Today Logic"]
    
    EventBus["EventBus"] -.PRE_BEFORE_TRADING.-> StockPos
    EventBus -.TRADE.-> StockPos
    EventBus -.SETTLEMENT.-> StockAccount
    EventBus -.POST_SETTLEMENT.-> FuturePos
    
    StockPos -->|"position_pnl<br/>trading_pnl<br/>transaction_cost"| PnL["Daily P&L"]
    FuturePos --> PnL
    PnL --> StockAccount
    PnL --> FutureAccount
    StockAccount --> Portfolio
    FutureAccount --> Portfolio
```

**Portfolio** ([rqalpha/portfolio/__init__.py]()): Top-level container calculating `unit_net_value`, `total_value`, aggregating multiple accounts. Tracks deposit/withdraw via `_units` and `_static_unit_net_value`.

**Account Types**:
- `StockAccount`: Manages cash (`_total_cash`, `_frozen_cash`, `_cash_liabilities` for margin trading), enforces T+1 restrictions
- `FutureAccount`: Aggregates margin requirements, performs mark-to-market settlement

**Position Classes**:
- `StockPosition`: Tracks `_quantity`, `_avg_price`, `_non_closable` (T+1), `_dividend_receivable` queue. Uses `PositionQueue` for FIFO trade batch tracking.
- `FuturePosition`: Separates `old_quantity` from `today_quantity` for `close_today` operations, calculates margin dynamically.

**Event-Driven Updates**:
- `PRE_BEFORE_TRADING`: Process dividends/splits, reset daily counters
- `TRADE`: Update quantities and cash via `apply_trade()`
- `SETTLEMENT`: Mark-to-market, deduct fees, check forced liquidation
- `POST_SETTLEMENT`: Clear cached properties

**P&L Components**:
- `position_pnl`: Overnight position × price change
- `trading_pnl`: Intraday trades × price change  
- `transaction_cost`: Cumulative fees
- `daily_pnl`: Sum of above components, flows up to Portfolio

Sources: [rqalpha/portfolio/](directory), [rqalpha/model/portfolio.py](), [rqalpha/portfolio/account.py](), [rqalpha/model/position.py]()

## Persistence System

RQAlpha includes a persistence system that enables saving and restoring the state of the strategy execution. This is particularly useful for live trading, where you need to resume after interruptions.

The `PersistHelper` manages the persistence of key components:

- User context (strategy variables)
- Global variables
- Universe (subscribed securities)
- Portfolio and positions
- Executor state

```mermaid
graph TD
    PersistHelper["PersistHelper"] --> register["register(key, obj)"]
    PersistHelper --> persist["persist()"]
    PersistHelper --> restore["restore()"]
    
    register --> Objects["Registered Objects"]
    Objects --> UserContext["User Context"]
    Objects --> GlobalVars["Global Variables"]
    Objects --> Universe["Universe"]
    Objects --> Portfolio["Portfolio"]
    Objects --> Executor["Executor"]
    
    persist --> PersistProvider["Persist Provider"]
    restore --> PersistProvider
```

The persistence system can operate in different modes:
- `REAL_TIME`: Persist state continuously during execution
- `ON_NORMAL_EXIT`: Persist only on normal exit
- `ON_CRASH`: Persist on crash or exception

Sources: [rqalpha/utils/persisit_helper.py:23-79](), [rqalpha/main.py:193-223]()

## Configuration System

RQAlpha uses a **five-tier hierarchical configuration merge** that allows fine-grained control while maintaining sensible defaults. Configuration precedence (highest to lowest): CLI args → strategy `__config__` → project config.yml → user config.yml → defaults.

**Configuration Merge Flow**:

```mermaid
graph LR
    Defaults["1. Default Config<br/>(rqalpha/config.yml)"] --> User["2. User Config<br/>(~/.rqalpha/config.yml)"]
    User --> Project["3. Project Config<br/>(./config.yml)"]
    Project --> Strategy["4. Strategy __config__<br/>(in strategy file)"]
    Strategy --> CLI["5. CLI Arguments<br/>(-f, -s, -e, --account)"]
    
    CLI --> Final["Final Merged Config<br/>(RqAttrDict)"]
```

**Configuration Parsing** ([rqalpha/utils/config.py:118-186]()):
```python
def parse_config(config_args, config_path=None, ...):
    conf = default_config()  # Load from rqalpha/config.yml
    deep_update(user_config(), conf)  # Merge ~/.rqalpha/config.yml
    deep_update(project_config(), conf)  # Merge ./config.yml
    if config_path:
        deep_update(load_yaml(config_path), conf)  # Merge specified config
    deep_update(code_config(conf, source_code), conf)  # Merge __config__ from strategy
    # Apply CLI arguments last (highest priority)
    ...
```

**Key Configuration Sections**:
- `base`: Core settings (start_date, end_date, frequency, accounts, data_bundle_path)
- `extra`: Logging and debugging (log_level, context_vars, enable_profiler)
- `mod`: Mod-specific configuration (mod.sys_analyser.enabled, mod.sys_risk.enabled, etc.)

**Whitelist Mechanism**: Only sections in `config.yml`'s `whitelist` field can be overridden from strategy `__config__` ([rqalpha/utils/config.py:134-135]()), preventing accidental misuse.

Sources: [rqalpha/utils/config.py:118-186](), [rqalpha/config.yml:1-65](), [rqalpha/main.py:133-143]()

## Persistence and State Management

RQAlpha supports **stateful execution** through the `PersistHelper` class ([rqalpha/utils/persisit_helper.py:23-79]()), enabling pause/resume for paper trading and crash recovery.

**Persistence Architecture**:

```mermaid
graph TD
    PersistHelper["PersistHelper"] -->|"registers"| Objects["Persistable Objects"]
    
    Objects --> UserContext["user_context<br/>(StrategyContext)"]
    Objects --> GlobalVars["global_vars<br/>(Environment.global_vars)"]
    Objects --> Universe["universe<br/>(StrategyUniverse)"]
    Objects --> Portfolio["portfolio<br/>(Portfolio)"]
    Objects --> Executor["executor<br/>(Executor)"]
    Objects --> EventSource["event_source*<br/>(if Persistable)"]
    Objects --> Broker["broker*<br/>(if Persistable)"]
    Objects --> Mods["mod_*<br/>(if Persistable)"]
    
    PersistHelper -->|"uses"| PersistProvider["AbstractPersistProvider"]
    PersistProvider -->|"store(key, value)"| Storage["Storage Backend"]
    PersistProvider -->|"load(key)"| Storage
    
    EventBus["EventBus"] -.BEFORE_SYSTEM_RESTORED.-> PersistHelper
    EventBus -.POST_SYSTEM_RESTORED.-> PersistHelper
```

**Persistence Modes** (from `config.base.persist_mode`):
- `PERSIST_MODE.REAL_TIME`: Continuously save state during execution
- `PERSIST_MODE.ON_NORMAL_EXIT`: Save only on successful completion
- `PERSIST_MODE.ON_CRASH`: Save only when exception occurs

**Persistable Interface**: Objects must implement `get_state()` and `set_state(state)` methods ([rqalpha/interface.py:694-717]()).

**Restoration Flow** ([rqalpha/main.py:205-217]()):
1. Strategy `init()` executes normally (with log capture)
2. `BEFORE_SYSTEM_RESTORED` event published
3. `persist_helper.restore()` loads saved state
4. If state restored successfully, discard `init()` logs; otherwise replay them
5. `POST_SYSTEM_RESTORED` event published

Sources: [rqalpha/utils/persisit_helper.py:23-79](), [rqalpha/main.py:74-95](), [rqalpha/main.py:199-217](), [rqalpha/interface.py:694-717]()

## Summary

RQAlpha's core architecture provides a robust foundation for algorithmic trading with:

- An event-driven design that clearly separates concerns
- A modular system for easy extension and customization
- A flexible data access layer that can work with various data sources
- A comprehensive strategy execution environment
- A persistence mechanism for stateful execution

This architecture makes it suitable for both backtesting and live trading applications, with minimal code changes required when moving between the two.

---

# Page: System Evolution

# System Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



This page documents the historical evolution of the RQAlpha algorithmic trading framework across its major versions. It provides insights into how the system architecture, features, and APIs have changed over time. For information about the current system architecture, see [Core Architecture](#1.1).

## Version Timeline

The following timeline shows the progression of RQAlpha through its major versions, highlighting key milestones in its development.

```mermaid
timeline
    title RQAlpha Version History
    section 2.x Series
        2.0.0 : Initial architecture, redefined Portfolio/Account structure
        2.2.0 : Updated data source using original data + adjustment factors
    section 3.x Series
        3.0.0 : Major account & position system overhaul, event-driven architecture
        3.2.0 : Market support extension (added CN, HK markets)
        3.4.0 : Dynamic futures margin calculation
    section 4.x Series
        4.0.0 : RQDatac integration, Python 3 only, HDF5 data bundle
        4.8.0 : Performance improvements, reworked order & portfolio interfaces
        4.16.0 : Enhanced data bundle tools, improved reporting
    section 5.x Series
        5.0.0 : pandas 2.0 support, Algorithm orders (VWAP, TWAP)
        5.3.0 : Enhanced reporting, extended API functionality
```

Sources: [CHANGELOG.rst:1-160]()</br> [setup.cfg:6-9]()

## Architectural Evolution

RQAlpha's architecture has evolved significantly since its inception. Major structural changes have been implemented to improve extensibility, performance, and support for different trading scenarios.

### Core Component Evolution

```mermaid
graph TD
    subgraph "RQAlpha 2.x (2016-2017)"
        V2Core["Core Engine"] --> V2Mod["Basic Mod System"]
        V2Core --> V2Event["Simple Event System"]
        V2Core --> V2Acc["Coupled Account System"]
        V2Core --> V2Data["bcolz Data Storage"]
    end

    subgraph "RQAlpha 3.x (2017-2019)"
        V3Core["Enhanced Core"] --> V3Mod["Expanded Mod System"]
        V3Core --> V3Event["Event Bus Architecture"]
        V3Core --> V3Acc["AbstractAccount Interface"]
        V3Core --> V3Data["Improved Data Management"]
    end

    subgraph "RQAlpha 4.x (2019-2022)"
        V4Core["Refined Core"] --> V4Mod["Decoupled Mod System"]
        V4Core --> V4Event["Comprehensive Event Bus"]
        V4Core --> V4Acc["Flexible Position Model"]
        V4Core --> V4Data["HDF5 Data Storage"]
        V4Core --> V4Ext["RQDatac Integration"]
    end

    subgraph "RQAlpha 5.x (2022-Present)"
        V5Core["Modern Core"] --> V5Mod["Advanced Mod System"]
        V5Core --> V5Event["Mature Event System"]
        V5Core --> V5Acc["Multi-asset Account System"]
        V5Core --> V5Data["Integrated Data System"]
        V5Core --> V5Algo["Algorithm Order Support"]
    end

    V2Core --> V3Core --> V4Core --> V5Core
```

Sources: [CHANGELOG.rst:350-404]() [CHANGELOG.rst:606-694]()

### Module System Transformation

The module system has undergone significant changes to support better extensibility and customization.

```mermaid
classDiagram
    class AbstractMod {
        +start_up(env, mod_config)
        +tear_down(code, exception)
    }
    
    class ModHandler {
        +register_mod(name, mod_config)
        +start_up_mods()
        +tear_down_mods()
    }
    
    class Environment {
        +set_account_model(account_type, model)
        +get_account_model(account_type)
        +set_position_model(account_type, model)
        +get_position_model(account_type)
        +set_smart_order(account_type, func)
    }
    
    AbstractMod <|-- SysAccountsMod
    AbstractMod <|-- SysAnalyserMod
    AbstractMod <|-- SysRiskMod
    AbstractMod <|-- SysSimulationMod
    
    ModHandler --> AbstractMod: manages
    Environment --> ModHandler: contains
```

Sources: [CHANGELOG.rst:817-866]()

## Feature Progression

The following diagram illustrates how key features were gradually added to RQAlpha over successive versions.

```mermaid
graph TD
    F1["Basic Backtesting (2.0)"] --> F2["Modular Architecture (2.2)"]
    F2 --> F3["Event-Driven System (3.0)"]
    F3 --> F4["Multi-Market Support (3.2)"]
    F4 --> F5["Dynamic Position Management (3.4)"]
    F5 --> F6["RQDatac Integration (4.0)"]
    F6 --> F7["Open Auction Function (4.0)"]
    F7 --> F8["Execution Context Improvement (4.1)"]
    F8 --> F9["Instant Trading History (4.8)"]
    F9 --> F10["Position Tracking Enhancement (4.14)"]
    F10 --> F11["Algorithm Orders (5.0)"]
    F11 --> F12["Extended Financial Metrics (5.2)"]
```

Sources: [CHANGELOG.rst:55-59]() [CHANGELOG.rst:363-386]() [CHANGELOG.rst:719-739]()

### Significant Feature Additions By Version

| Version | Feature Addition | Description |
|---------|------------------|-------------|
| 5.0.0 | Algorithm Orders | Added VWAP and TWAP order types |
| 4.16.0 | Bundle Checking | Added check-bundle command for daily bundle verification |
| 4.14.0 | Advanced Risk Metrics | Added UlcerIndex and UlcerPerformanceIndex |
| 4.11.0 | Financing Support | Added financing capabilities for stocks and ETFs |
| 4.10.0 | Tick Backtest Enhancement | Improved tick backtest with volume restrictions |
| 4.3.0 | Open Auction Bar | Added ability to get bars during open auction |
| 4.0.0 | Open Auction Function | Added open_auction function for orders at market open |
| 3.4.0 | Position Liquidation | Added automatic position liquidation when account value ≤ 0 |
| 3.2.0 | Market Identification | Added market parameter to identify trading target markets |
| 3.0.0 | Account Model Abstraction | Added AbstractAccount and AbstractPosition interfaces |

Sources: [CHANGELOG.rst:55-59]() [CHANGELOG.rst:74-85]() [CHANGELOG.rst:102-113]() [CHANGELOG.rst:126-141]() [CHANGELOG.rst:147-153]() [CHANGELOG.rst:240-246]() [CHANGELOG.rst:363-386]()

## API Evolution

The RQAlpha API has evolved considerably to support more sophisticated trading strategies and workflows.

```mermaid
graph TD
    subgraph "API 2.x"
        API2_1["Basic Trading API"]
        API2_2["Simple Configuration"]
        API2_3["Limited Data Access"]
    end
    
    subgraph "API 3.x"
        API3_1["Enhanced Trading API"]
        API3_2["Mod-specific Parameters"]
        API3_3["Extended Data Access"]
        API3_4["Event Subscription"]
    end
    
    subgraph "API 4.x"
        API4_1["Open Auction API"]
        API4_2["Extended API Functions"]
        API4_3["Order Target Portfolio"]
        API4_4["RQDatac API Access"]
    end
    
    subgraph "API 5.x"
        API5_1["Algorithm Order API"]
        API5_2["Futures API Enhancements"]
        API5_3["Position Access Refinements"]
    end
    
    API2_1 --> API3_1 --> API4_1 --> API5_1
    API2_2 --> API3_2 --> API4_2 --> API5_2
    API2_3 --> API3_3 --> API4_3 --> API5_3
    API3_4 --> API4_4
```

Sources: [CHANGELOG.rst:369-373]() [CHANGELOG.rst:911-936]()

### Key API Changes

| Version | API Change | Description |
|---------|------------|-------------|
| 5.0.0 | Algorithm Order APIs | Added VWAP and TWAP order types |
| 4.14.0 | Report Enhancements | Added excess return and weekly metrics |
| 4.11.0 | Finance and Repay | Added APIs for financing stocks and ETFs |
| 4.8.0 | Position API Overhaul | Simplified position interface with `get_position` and `get_positions` |
| 4.2.1 | IPython Magic | Added `%rqalpha` magic for running in IPython |
| 4.0.0 | Open Auction API | Added `open_auction` function |
| 4.0.0 | Extended API | Added ability to use extended data APIs |
| 3.1.0 | Symbol API | Added `symbol(order_book_id)` for getting contract names |
| 3.0.0 | Event Subscription | Added `subscribe_event` for event callbacks |
| 2.2.2 | Order/Order_to API | High-level order functions added |

Sources: [CHANGELOG.rst:55-59]() [CHANGELOG.rst:101-102]() [CHANGELOG.rst:137-138]() [CHANGELOG.rst:169-181]() [CHANGELOG.rst:343-373]() [CHANGELOG.rst:878-882]() [CHANGELOG.rst:997-1014]()

## Version Compatibility Changes

As RQAlpha has evolved, its compatibility with different Python versions and dependencies has changed.

```mermaid
graph TD
    P2["Python 2.7"] --- V2["RQAlpha 2.x"]
    P2 --- V3["RQAlpha 3.x"]
    P3["Python 3.x"] --- V2
    P3 --- V3
    P3 --- V4["RQAlpha 4.x"]
    P3 --- V5["RQAlpha 5.x"]
    
    PD18["pandas <= 0.20"] --- V2
    PD18 --- V3
    PD1X["pandas < 2.0"] --- V4
    PD2X["pandas >= 2.0"] --- V5
    
    DBC["bcolz Data Format"] --- V2
    DBC --- V3
    DHD["HDF5 Data Format"] --- V4
    DHD --- V5
```

Sources: [CHANGELOG.rst:55-59]() [CHANGELOG.rst:383-384]() [CHANGELOG.rst:498-499]()

### Key Compatibility Changes

| Version | Change | Impact |
|---------|--------|--------|
| 5.0.0 | Support for pandas 2.0 | Required update for newer pandas versions |
| 4.16.2 | Limited pandas version to < 2.0.0 | Compatibility constraint |
| 4.0.0 | Dropped Python 2.7 support | Python 3.x required |
| 4.0.0 | Data bundle format changed to HDF5 | Required data bundle regeneration |
| 3.3.2 | Dropped Python 3.4 support | Minimum Python version increased |
| 3.1.2 | iPython dependency adjusted to v5.3.0 for Python 2.x | Workaround for compatibility |

Sources: [CHANGELOG.rst:53-59]() [CHANGELOG.rst:62-66]() [CHANGELOG.rst:383-384]() [CHANGELOG.rst:498-499]()

## Major Version Transitions

### 2.x to 3.x Transition

The transition from 2.x to 3.x marked a fundamental shift in how accounts and positions were handled:

- Introduced `AbstractAccount` and `AbstractPosition` interfaces
- Changed from using Enum types to string identifiers for account types
- Environment gained new methods for registering account and position models
- Moved account models to the `rqalpha_mod_sys_accounts` module

Sources: [CHANGELOG.rst:719-739]() [CHANGELOG.rst:817-867]()

### 3.x to 4.x Transition

The 4.x series brought significant changes to data handling and API extensions:

- Enhanced integration with RQDatac for data access
- Added open auction functionality via `open_auction` function
- Switched from bcolz to HDF5 for data storage
- Dropped Python 2.7 support
- Restructured position objects to represent single direction holdings
- Removed `BenchmarkProvider` interface
- Simplified the API for fetching positions

Sources: [CHANGELOG.rst:359-404]()

### 4.x to 5.x Transition

The 5.x series introduced improvements in algorithm order handling and modern data framework support:

- Added support for pandas 2.0
- Introduced algorithm orders (VWAP and TWAP)
- Enhanced settlement price handling for futures
- Improved trade P&L calculation
- Refined reporting metrics and visualization

Sources: [CHANGELOG.rst:53-59]()

## Timeline of Notable Changes

| Year | Version | Major Changes |
|------|---------|---------------|
| 2016-2017 | 2.0.0 | Initial architecture with portfolio, account, and position relationship definitions |
| 2017 | 3.0.0 | Overhauled account system with abstraction interfaces |
| 2019 | 4.0.0 | Data bundle format to HDF5, Python 3 only, enhanced RQDatac integration |
| 2022 | 5.0.0 | pandas 2.0 support, algorithm order types |
| 2023 | 5.2.0 | Extended financial metrics, improved position tracking |
| 2023 | 5.3.0 | Strategy parameter configuration for log files, market data corrections |

Sources: [CHANGELOG.rst:18-85]() [CHANGELOG.rst:359-404]() [CHANGELOG.rst:719-739]() [setup.cfg:6-9]()

## Version Control and Release Management

RQAlpha uses a tagging system for releases, utilizing semantic versioning principles. The project employs the Versioneer tool to manage version numbers.

```mermaid
flowchart LR
    Git --> |"tag: release/x.y.z"| Versioneer
    Versioneer --> |"generates"| VersionInfo
    VersionInfo --> |"incorporated into"| Package
    Package --> |"distributed via"| PyPI
```

The version information is maintained in:
- [setup.cfg:6-9]() - Defines the current version
- [rqalpha/_version.py]() - Generated by Versioneer based on git tags

Sources: [versioneer.py:43-93]() [setup.cfg:6-16]() [.gitattributes:1]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and setting up RQAlpha, a comprehensive algorithmic trading framework for backtesting and live trading. You'll learn how to install the core package, set up the required environment, download data bundles, and configure the system for your trading strategies.

## System Requirements

RQAlpha is compatible with Python 3.6 and above. Based on the package specifications, the following Python versions are officially supported:

- Python 3.6
- Python 3.7
- Python 3.8
- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12

Sources: [setup.py:77-88]()

### Dependencies

RQAlpha relies on several key libraries for its functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | < 2.0.0 | Numerical computations |
| pandas | >= 1.0.5 | Data analysis and manipulation |
| matplotlib | >= 3.1.0 | Plotting and visualization |
| python-dateutil | Any | Date parsing and manipulation |
| logbook | Any | Logging |
| click | >= 7.0.0 | Command-line interface |
| PyYAML | Any | Configuration file handling |
| rqrisk | >= 1.0.6 | Risk calculation |
| h5py | Any | HDF5 data file handling |
| Other | Various | Additional utilities |

For the complete list of dependencies, refer to the setup.py file.

Sources: [setup.py:18-36](), [requirements.txt:1-17]()

## Installation Process

```mermaid
flowchart TB
    Start["Start Installation"] --> VirtualEnv["Create Virtual Environment (Recommended)"]
    VirtualEnv --> ChooseMethod["Choose Installation Method"]
    ChooseMethod --> PipInstall["Standard pip Install: pip install rqalpha"]
    ChooseMethod --> MirrorInstall["Install with Mirror: pip install -i https://pypi.douban.com/simple rqalpha"]
    PipInstall --> Verify["Verify Installation: rqalpha version"]
    MirrorInstall --> Verify
    Verify --> DownloadData["Download Data Bundle: rqalpha download-bundle"]
    DownloadData --> GenerateConfig["Generate Config: rqalpha generate-config"]
    GenerateConfig --> Ready["RQAlpha Ready"]
```

Sources: [docs/source/intro/install.rst:22-32](), [docs/source/intro/install.rst:35-44](), [docs/source/intro/install.rst:76-87]()

### Standard Installation

The simplest way to install RQAlpha is using pip:

```bash
pip install rqalpha
```

If you experience slow download speeds, you can use a mirror:

```bash
pip install -i https://pypi.douban.com/simple rqalpha
```

To verify if the installation was successful:

```bash
rqalpha version
```

Sources: [docs/source/intro/install.rst:22-32]()

### Recommended: Installation with Virtual Environment

It's strongly recommended to install RQAlpha within a virtual environment to avoid dependency conflicts with other packages.

#### Using Conda (Anaconda/Miniconda)

```bash
# Create a conda environment for RQAlpha
conda create --name rqalpha python=3.6

# Activate the environment
# For Linux/Mac
source activate rqalpha
# For Windows
activate rqalpha

# Install RQAlpha
pip install rqalpha

# When finished, deactivate the environment
# For Linux/Mac
source deactivate rqalpha
# For Windows
deactivate rqalpha
```

Sources: [docs/source/intro/detail_install.rst:81-112]()

## Data Bundle Setup

RQAlpha requires historical data for backtesting. The framework provides a command to download the necessary data bundle:

```bash
rqalpha download-bundle
```

By default, the data bundle is stored in `~/.rqalpha/`. If you want to specify a custom path:

```bash
rqalpha download-bundle -d /path/to/custom/bundle
```

When running RQAlpha with a custom bundle path, you need to specify the path:

```bash
rqalpha run -d /path/to/custom/bundle ...
```

Sources: [docs/source/intro/install.rst:35-59]()

```mermaid
flowchart LR
    Command["rqalpha download-bundle"] --> Bundle[".rqalpha/bundle/"]
    Bundle --> Calendar["Trading Calendar Data"]
    Bundle --> Instruments["Stock/Future Instrument Data"]
    Bundle --> DayBars["Daily Price Bars"]
    Bundle --> Dividends["Dividend Data"]
    
    UpdateCommand["rqalpha update-bundle\n(requires RQData)"] -.-> Bundle
    
    CustomPath["download-bundle -d /custom/path"] --> CustomBundle["/custom/path/bundle/"]
    CustomBundle --> CustomCalendar["Trading Calendar Data"]
    CustomBundle --> CustomInstruments["Stock/Future Instrument Data"]
    CustomBundle --> CustomDayBars["Daily Price Bars"]
    CustomBundle --> CustomDividends["Dividend Data"]
```

Sources: [docs/source/intro/install.rst:35-73](), [README.rst:105-112]()

### Updating Data Bundle

For users with RQData access, the data bundle can be updated daily after market hours:

```bash
rqalpha update-bundle
```

This requires installing the RQDatac package and configuring your license. For more information, see the RQData documentation.

Sources: [docs/source/intro/install.rst:62-73](), [README.rst:105-112]()

## Configuration Setup

RQAlpha uses a YAML configuration file. If you run RQAlpha without specifying a config file, it will create a default one at `~/.rqalpha/config.yml`.

To generate a configuration file explicitly:

```bash
rqalpha generate-config
```

The configuration file controls various aspects of the backtesting and trading environment, including:

- Data source paths
- Account types and initial capital
- Trading costs
- Execution model
- Output formats

Sources: [docs/source/intro/install.rst:76-86]()

## System Architecture Overview

After installation, the following components work together in the RQAlpha ecosystem:

```mermaid
graph TD
    CLI["Command Line Interface\n(rqalpha command)"] --> MainEngine["Main Engine"]
    
    subgraph "Core Components"
        MainEngine --> DataProxy["Data Proxy"]
        MainEngine --> EventBus["Event Bus"]
        MainEngine --> ModHandler["Mod Handler"]
        DataProxy --> DataBundle["Data Bundle\n(~/.rqalpha/bundle/)"]
        DataBundle --> LocalData["Local Data Files\n(bars, instruments, etc.)"]
        DataBundle -.-> RQData["RQData Service\n(optional)"]
    end
    
    subgraph "User Components"
        Strategy["User Strategy\n(.py file)"] --> MainEngine
        Config["Configuration\n(config.yml)"] --> MainEngine
    end
    
    subgraph "System Mods"
        ModHandler --> SysAccounts["sys_accounts"]
        ModHandler --> SysAnalyser["sys_analyser"]
        ModHandler --> SysRisk["sys_risk"]
        ModHandler --> SysSimulation["sys_simulation"]
        ModHandler --> SysScheduler["sys_scheduler"]
        ModHandler --> SysProgress["sys_progress"]
        ModHandler --> SysTransactionCost["sys_transaction_cost"]
    end
    
    MainEngine --> OutputResults["Output Results\n(plots, reports, etc.)"]
```

Sources: [docs/source/index.rst:62-74](), [README.rst:88-101]()

## Mod Management

RQAlpha uses a modular system for extending functionality. You can manage mods with the following commands:

```bash
# List all installed mods and their status
rqalpha mod list

# Enable a specific mod
rqalpha mod enable mod_name

# Disable a specific mod
rqalpha mod disable mod_name
```

The system comes with several built-in mods:

| Mod Name | Description |
|----------|-------------|
| sys_accounts | API implementation for stock and futures trading, position models |
| sys_analyser | Records trades, portfolio status, and generates risk metrics |
| sys_progress | Shows backtest progress in console |
| sys_risk | Pre-trade risk management |
| sys_scheduler | Timer functionality to execute logic at specific intervals |
| sys_simulation | Matching engine and event source for backtesting |
| sys_transaction_cost | Transaction cost calculation |

Sources: [README.rst:77-101](), [docs/source/index.rst:48-74]()

## Troubleshooting Common Issues

### Performance Analysis Tools

If you need to use performance analysis capabilities, install with the profiler extra:

```bash
pip install rqalpha[profiler]
```

On Windows, you might need to download and install `line_profiler` separately from http://www.lfd.uci.edu/~gohlke/pythonlibs/#line_profiler.

Sources: [docs/source/intro/install.rst:90-101]()

### Matplotlib Issues

1. If you see `RuntimeError: Python is not installed as a framework`, create a file at `~/.matplotlib/matplotlibrc` with the content:
   ```
   backend: TkAgg
   ```

2. For no plot output in Python 3.6, use the same solution as above.

3. For Chinese font support on Mac OS, follow the instructions in the documentation to install the necessary fonts.

Sources: [docs/source/intro/install.rst:104-113](), [docs/source/intro/install.rst:133-173]()

### Data Bundle Issues on Mac OS

If you encounter issues with `download-bundle` on Mac OS, you might need to adjust file permissions or access hidden files. See the documentation for specific Mac OS troubleshooting.

Sources: [docs/source/intro/install.rst:120-131]()

## Next Steps

After completing the installation and setup process, you can refer to the following resources to start developing your trading strategies:

- [10-Minute Tutorial](#3) for a quick introduction to strategy development
- [Trading API](#3) for the complete API reference
- [Example Strategies](#1.2) for sample strategies

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



This page provides a quick start guide for writing your first RQAlpha strategy, running backtests, and interpreting results. By the end of this guide, you will understand the basic structure of a trading strategy, how to execute it, and how to analyze the output.

For detailed information about installation and data bundle setup, see [Installation & Setup](#2). For comprehensive API documentation, see [Trading API](#5). For advanced configuration options, see [Configuration System](#4).

---

## Prerequisites

Before proceeding, ensure you have:

1. **Installed RQAlpha**: `pip install rqalpha`
2. **Downloaded data bundle**: `rqalpha download-bundle`
3. **Verified installation**: `rqalpha version`

The data bundle is stored by default in `~/.rqalpha/bundle/` and contains daily historical data for Chinese stocks, indices, funds, and futures.

**Sources:** [rqalpha/config.yml:9-10](), [README.rst:39-55](), [docs/source/intro/install.rst:22-60]()

---

## Strategy Structure and Lifecycle

### Basic Strategy Anatomy

A RQAlpha strategy consists of **约定函数 (conventional functions)** that serve as entry points for the framework. The minimum viable strategy requires implementing `init()` and `handle_bar()`:

```mermaid
graph TB
    StrategyFile["Strategy File<br/>(e.g., my_strategy.py)"]
    Init["init(context)<br/>Called once at startup"]
    BeforeTrading["before_trading(context)<br/>Called daily before market open"]
    HandleBar["handle_bar(context, bar_dict)<br/>Called on each bar/tick"]
    AfterTrading["after_trading(context)<br/>Called daily after market close"]
    
    StrategyFile --> Init
    StrategyFile --> BeforeTrading
    StrategyFile --> HandleBar
    StrategyFile --> AfterTrading
    
    Init -->|"Initialize variables<br/>Set context attributes"| Context["context.s1 = '000001.XSHE'<br/>context.counter = 0"]
    HandleBar -->|"Access current data"| BarDict["bar_dict[order_book_id]<br/>→ BarObject"]
    HandleBar -->|"Place orders"| TradingAPI["order_shares()<br/>order_target_value()"]
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HandleBar fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Conventional Functions:**

| Function | Signature | Purpose | Frequency |
|----------|-----------|---------|-----------|
| `init` | `init(context)` | Initialize strategy state, subscribe to instruments | Once at startup |
| `before_trading` | `before_trading(context)` | Pre-market logic, update parameters | Daily before open |
| `handle_bar` | `handle_bar(context, bar_dict)` | Main trading logic triggered by data updates | Per bar/tick |
| `after_trading` | `after_trading(context)` | Post-market analysis, cleanup | Daily after close |

**Sources:** [docs/source/intro/tutorial.rst:66-96](), [rqalpha/core/strategy.py:1-50]()

### Execution Lifecycle

```mermaid
sequenceDiagram
    participant CLI as rqalpha run
    participant Main as main.run()
    participant Env as Environment
    participant Loader as StrategyLoader
    participant Strategy as Strategy
    participant Executor as Executor
    
    CLI->>Main: parse config & call run()
    Main->>Env: Environment(config)
    Main->>Loader: FileStrategyLoader(strategy_file)
    Main->>Loader: load(scope)
    Loader->>Loader: compile_strategy()
    Loader-->>Main: return scope with user functions
    
    Main->>Strategy: Strategy(event_bus, scope, context)
    Main->>Strategy: init(context)
    Note over Strategy: User's init() executes once
    
    Main->>Executor: Executor(env)
    Main->>Executor: run(bar_dict)
    
    loop Each Trading Day
        Executor->>Strategy: before_trading(context)
        loop Each Bar/Tick
            Executor->>Strategy: handle_bar(context, bar_dict)
            Strategy->>Strategy: Place orders via order_shares(), etc.
        end
        Executor->>Strategy: after_trading(context)
    end
    
    Executor-->>Main: Backtest complete
    Main->>Main: Generate results (pkl/plots)
    Main-->>CLI: Return result_dict
```

**Key Classes:**
- **`FileStrategyLoader`** [rqalpha/core/strategy_loader.py:23-31](): Loads strategy from `.py` file
- **`Strategy`** [rqalpha/core/strategy.py](): Wraps user functions and manages execution context
- **`Executor`** [rqalpha/core/executor.py](): Drives the main event loop (bar-by-bar or tick-by-tick)
- **`Environment`** [rqalpha/environment.py](): Central registry for all components (broker, data_proxy, portfolio)

**Sources:** [rqalpha/main.py:133-249](), [rqalpha/core/strategy_loader.py:23-31]()

---

## Writing Your First Strategy

### Example: Simple Buy-and-Hold Strategy

```python
# File: buy_and_hold.py

def init(context):
    # Initialize strategy variables in context
    context.s1 = "000001.XSHE"  # Ping An Bank
    logger.info("Strategy initialized for {}".format(context.s1))

def handle_bar(context, bar_dict):
    # Get current bar data
    bar = bar_dict[context.s1]
    
    # Get current position
    position = context.portfolio.positions[context.s1]
    
    # Buy if we have no position
    if position.quantity == 0:
        # Calculate shares we can buy with all cash
        cash = context.portfolio.cash
        shares = cash / bar.close
        order_shares(context.s1, shares)
        logger.info("Bought {} shares at {}".format(shares, bar.close))
```

### Understanding Key Objects

**`context` Object:**
The `context` object is a `StrategyContext` instance that persists across function calls. You can store any strategy-specific variables here:

```python
context.s1 = "000001.XSHE"       # Store order_book_id
context.counter = 0              # Store counters
context.my_data = []             # Store lists
```

**`bar_dict` Object:**
The `bar_dict` is a `BarMap` dictionary-like object mapping `order_book_id` to `BarObject`:

```python
bar = bar_dict["000001.XSHE"]
print(bar.close)       # Closing price
print(bar.open)        # Opening price
print(bar.high)        # High price
print(bar.low)         # Low price
print(bar.volume)      # Volume
```

**`context.portfolio` Object:**
Access account and position information:

```python
context.portfolio.cash              # Available cash
context.portfolio.total_value       # Total portfolio value
context.portfolio.positions         # Dictionary of positions
context.portfolio.positions[order_book_id].quantity  # Position size
```

**Sources:** [docs/source/intro/tutorial.rst:73-96](), [rqalpha/core/strategy_context.py]()

---

## Running a Backtest

### CLI Command Structure

```mermaid
graph LR
    CLI["rqalpha run"]
    
    Required["Required Parameters"]
    Optional["Optional Parameters"]
    
    CLI --> Required
    CLI --> Optional
    
    Required --> File["-f/--strategy-file<br/>Path to strategy.py"]
    Required --> Start["-s/--start-date<br/>YYYY-MM-DD"]
    Required --> End["-e/--end-date<br/>YYYY-MM-DD"]
    Required --> Account["--account<br/>TYPE CAPITAL"]
    
    Optional --> Plot["--plot<br/>Generate plots"]
    Optional --> Output["-o/--output-file<br/>Save results to .pkl"]
    Optional --> Progress["--progress<br/>Show progress bar"]
    Optional --> Benchmark["--benchmark<br/>Benchmark symbol"]
    Optional --> Config["-c/--config<br/>Config file path"]
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:3px
```

### Example Commands

**Basic backtest with stock account:**
```bash
rqalpha run \
    -f ./buy_and_hold.py \
    -s 2016-06-01 \
    -e 2016-12-01 \
    --account stock 100000
```

**With visualization and output file:**
```bash
rqalpha run \
    -f ./buy_and_hold.py \
    -s 2016-06-01 \
    -e 2016-12-01 \
    --account stock 100000 \
    --benchmark 000300.XSHG \
    --plot \
    --progress \
    -o result.pkl
```

**Multiple accounts (stock + future):**
```bash
rqalpha run \
    -f ./multi_asset_strategy.py \
    -s 2016-06-01 \
    -e 2016-12-01 \
    --account stock 100000 \
    --account future 100000
```

### Configuration Hierarchy

```mermaid
graph TB
    Final["Final Configuration"]
    
    Default["Default Config<br/>rqalpha/config.yml"]
    User["User Config<br/>~/.rqalpha/config.yml"]
    Project["Project Config<br/>./config.yml"]
    Code["Strategy __config__<br/>In .py file"]
    CLI["CLI Arguments<br/>--start-date, etc."]
    
    Default --> Merge1["deep_update()"]
    User --> Merge1
    Merge1 --> Merge2["deep_update()"]
    Project --> Merge2
    Merge2 --> Merge3["deep_update()"]
    Code --> Merge3
    Merge3 --> Merge4["Override"]
    CLI --> Merge4
    Merge4 --> Final
    
    style Final fill:#f9f9f9,stroke:#333,stroke-width:3px
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Priority:** CLI Arguments > Strategy `__config__` > Project config.yml > User config.yml > Default config.yml

**Sources:** [rqalpha/utils/config.py:118-186](), [docs/source/intro/tutorial.rst:14-43]()

### Execution Flow from Command to Results

```mermaid
graph TB
    Command["$ rqalpha run -f strategy.py ..."]
    EntryPoint["__main__.entry_point()"]
    ParseConfig["parse_config()<br/>Merge configs"]
    MainRun["main.run(config)"]
    
    InitPhase["Initialization Phase"]
    EnvSetup["Environment(config)"]
    ModStart["mod_handler.start_up()"]
    DataSource["set_data_source(BaseDataSource)"]
    DataProxy["set_data_proxy(DataProxy)"]
    
    LoadStrategy["Load Strategy"]
    CreateScope["create_base_scope()"]
    InjectAPIs["Inject Trading APIs"]
    CompileStrategy["compile_strategy()"]
    CallInit["user_strategy.init()"]
    
    ExecutionPhase["Execution Phase"]
    CreateExecutor["Executor(env)"]
    RunLoop["executor.run(bar_dict)"]
    
    TearDown["Teardown Phase"]
    ModTearDown["mod_handler.tear_down()"]
    GenerateReport["sys_analyser: generate reports"]
    ReturnResults["Return result_dict"]
    
    Command --> EntryPoint
    EntryPoint --> ParseConfig
    ParseConfig --> MainRun
    
    MainRun --> InitPhase
    InitPhase --> EnvSetup
    EnvSetup --> ModStart
    ModStart --> DataSource
    DataSource --> DataProxy
    
    DataProxy --> LoadStrategy
    LoadStrategy --> CreateScope
    CreateScope --> InjectAPIs
    InjectAPIs --> CompileStrategy
    CompileStrategy --> CallInit
    
    CallInit --> ExecutionPhase
    ExecutionPhase --> CreateExecutor
    CreateExecutor --> RunLoop
    
    RunLoop --> TearDown
    TearDown --> ModTearDown
    ModTearDown --> GenerateReport
    GenerateReport --> ReturnResults
    
    style Command fill:#f9f9f9,stroke:#333,stroke-width:3px
    style MainRun fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RunLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Steps:**
1. **`entry_point()`** [rqalpha/__main__.py:20-23](): CLI entry
2. **`parse_config()`** [rqalpha/utils/config.py:118-186](): Merge configuration from multiple sources
3. **`main.run()`** [rqalpha/main.py:133-249](): Core orchestration function
4. **`Environment(config)`** [rqalpha/environment.py](): Initialize singleton environment
5. **`mod_handler.start_up()`** [rqalpha/mod/__init__.py](): Activate enabled mods
6. **`BaseDataSource`** [rqalpha/data/base_data_source.py](): Load instruments and data stores
7. **`compile_strategy()`** [rqalpha/utils/strategy_loader_help.py](): Compile user code
8. **`executor.run()`** [rqalpha/core/executor.py](): Drive main event loop
9. **`mod_handler.tear_down()`** [rqalpha/mod/__init__.py](): Generate reports and cleanup

**Sources:** [rqalpha/__main__.py:20-27](), [rqalpha/main.py:133-249](), [rqalpha/utils/config.py:118-186]()

---

## Understanding the Results

### Output Formats

When you run a backtest, RQAlpha can generate several types of output:

| Output Type | CLI Flag | Format | Contents |
|-------------|----------|--------|----------|
| Console Summary | (default) | Text | Key metrics printed to stdout |
| Pickle File | `-o result.pkl` | Binary | Complete result dictionary |
| Plot | `--plot` | Image | Portfolio value vs benchmark chart |
| Report | `--report result.html` | HTML | Comprehensive analysis report |

### Result Dictionary Structure

```python
import pickle

# Load results from pickle file
result_dict = pickle.load(open("result.pkl", "rb"))

result_dict.keys()
# dict_keys(['summary', 'total_portfolios', 'stock_portfolios', 
#            'benchmark_portfolios', 'stock_positions', 'trades', 'plots'])
```

**Result Dictionary Schema:**

```mermaid
graph TB
    ResultDict["result_dict"]
    
    Summary["summary<br/>(dict)"]
    TotalPort["total_portfolios<br/>(DataFrame)"]
    StockPort["stock_portfolios<br/>(DataFrame)"]
    BenchPort["benchmark_portfolios<br/>(DataFrame)"]
    StockPos["stock_positions<br/>(DataFrame)"]
    FuturePos["future_positions<br/>(DataFrame)"]
    Trades["trades<br/>(DataFrame)"]
    Plots["plots<br/>(dict)"]
    
    ResultDict --> Summary
    ResultDict --> TotalPort
    ResultDict --> StockPort
    ResultDict --> BenchPort
    ResultDict --> StockPos
    ResultDict --> FuturePos
    ResultDict --> Trades
    ResultDict --> Plots
    
    Summary --> Metrics["Key Metrics:<br/>alpha, beta, sharpe<br/>total_returns, max_drawdown<br/>annualized_returns"]
    
    TotalPort --> PortCols["Columns:<br/>date, portfolio_value<br/>daily_pnl, daily_returns<br/>cash, market_value"]
    
    StockPos --> PosCols["Columns:<br/>order_book_id, quantity<br/>market_value, pnl<br/>average_cost"]
    
    Trades --> TradeCols["Columns:<br/>datetime, order_book_id<br/>side, price, amount<br/>commission"]
```

### Key Metrics Explained

**From `result_dict['summary']`:**

| Metric | Description | Formula |
|--------|-------------|---------|
| `total_returns` | Total return percentage | `(final_value - initial_value) / initial_value` |
| `annualized_returns` | Annualized return | `(1 + total_returns) ^ (252 / trading_days) - 1` |
| `sharpe` | Sharpe ratio | `mean(daily_returns) / std(daily_returns) * sqrt(252)` |
| `max_drawdown` | Maximum drawdown | `max(peak_value - current_value) / peak_value` |
| `alpha` | Jensen's alpha | Return above expected (vs benchmark) |
| `beta` | Portfolio beta | Sensitivity to benchmark movements |
| `volatility` | Annualized volatility | `std(daily_returns) * sqrt(252)` |

**Example: Accessing Results**

```python
import pandas as pd

result_dict = pd.read_pickle('result.pkl')

# Summary metrics
print("Total Return: {:.2%}".format(result_dict['summary']['total_returns']))
print("Sharpe Ratio: {:.2f}".format(result_dict['summary']['sharpe']))
print("Max Drawdown: {:.2%}".format(result_dict['summary']['max_drawdown']))

# Portfolio time series
portfolio_df = result_dict['total_portfolios']
print(portfolio_df[['portfolio_value', 'daily_returns']].tail())

# Position history
positions_df = result_dict['stock_positions']
print(positions_df[['order_book_id', 'quantity', 'market_value']].tail())

# Trade log
trades_df = result_dict['trades']
print(trades_df[['datetime', 'order_book_id', 'side', 'price', 'amount']].head())
```

**Sources:** [docs/source/intro/overview.rst:89-202](), [docs/source/intro/tutorial.rst:39-57]()

---

## Common Patterns and Best Practices

### Pattern 1: Using Historical Data

```python
def handle_bar(context, bar_dict):
    # Get historical bars for moving average calculation
    prices = history_bars(context.s1, 20, '1d', 'close')
    
    # Calculate moving average
    ma_20 = prices.mean()
    
    # Compare with current price
    current_price = bar_dict[context.s1].close
    if current_price > ma_20:
        # Buy signal
        order_target_percent(context.s1, 1.0)  # 100% of portfolio
```

### Pattern 2: Accessing Portfolio State

```python
def handle_bar(context, bar_dict):
    # Check if we have a position
    position = context.portfolio.positions.get(context.s1)
    
    if position is None or position.quantity == 0:
        # No position, consider buying
        cash = context.portfolio.cash
        order_value(context.s1, cash * 0.5)  # Invest 50% of cash
    else:
        # Have position, check P&L
        if position.pnl / position.market_value < -0.05:  # -5% loss
            # Stop loss
            order_target_value(context.s1, 0)
```

### Pattern 3: Strategy Configuration

```python
def init(context):
    # Read parameters from config
    context.short_period = context.config.extra.context_vars.get('short_period', 20)
    context.long_period = context.config.extra.context_vars.get('long_period', 120)

# At end of file
__config__ = {
    "base": {
        "start_date": "2016-01-01",
        "end_date": "2016-12-31",
        "frequency": "1d",
        "accounts": {
            "stock": 100000
        }
    },
    "extra": {
        "context_vars": {
            "short_period": 20,
            "long_period": 120
        }
    }
}
```

**Sources:** [docs/source/intro/tutorial.rst:124-247](), [rqalpha/utils/config.py:90-108]()

---

## Next Steps

Now that you understand the basics, explore these topics:

1. **[Trading API](#5)**: Learn about `order_shares()`, `order_target_portfolio()`, `history_bars()`, and other trading functions
2. **[Stock Trading API](#5.1)**: Stock-specific order functions and cash management
3. **[Futures Trading API](#5.2)**: Futures-specific functions like `buy_open()`, `sell_close()`
4. **[Data Query API](#5.3)**: Access instruments, trading dates, and market snapshots
5. **[Configuration System](#4)**: Advanced configuration, mod management, and parameter optimization
6. **[Account & Portfolio System](#7)**: Understand position management and P&L calculation
7. **[Performance Analysis](#9)**: Generate detailed performance reports and custom metrics
8. **[Mod System](#10)**: Extend RQAlpha with custom functionality

**Common Use Cases:**

- **Multi-asset strategies**: Use both `--account stock` and `--account future` flags
- **Minute-level backtests**: Set `frequency: "1m"` in config (requires minute data bundle)
- **Custom data sources**: Implement `AbstractDataSource` interface (see [Data Management](#6))
- **Risk management**: Enable `sys_risk` mod for pre-trade validation
- **Live trading**: Change `run_type: "p"` for paper trading or `"r"` for live trading

**Sources:** [README.rst:54-76](), [docs/source/index.rst:123-177]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



## Purpose and Scope

The Configuration System provides a flexible, hierarchical mechanism for controlling RQAlpha's behavior through multiple configuration sources. It handles the loading, merging, parsing, and validation of configuration parameters that control all aspects of strategy execution, from data paths and trading periods to mod settings and logging levels.

This document covers configuration file structure, precedence rules, and the loading process. For information about running strategies with different configurations, see [Getting Started](#3). For mod-specific configuration, see [Mod System](#10).

---

## Configuration Architecture Overview

The Configuration System implements a multi-tier merge strategy where configuration parameters can be specified at multiple levels, with each level overriding the previous one.

**Configuration Flow Through RQAlpha**

```mermaid
graph TB
    DefaultConfig["default_config()<br/>rqalpha/config.yml"]
    UserConfig["user_config()<br/>~/.rqalpha/config.yml"]
    ProjectConfig["project_config()<br/>./config.yml"]
    StrategyConfig["code_config()<br/>__config__ in strategy"]
    CLIArgs["CLI Arguments<br/>--start-date, --account, etc"]
    
    ParseConfig["parse_config()<br/>utils/config.py:118"]
    RqAttrDict["RqAttrDict<br/>Configuration Object"]
    MainRun["main.run()<br/>Uses config throughout"]
    
    DefaultConfig --> ParseConfig
    UserConfig --> ParseConfig
    ProjectConfig --> ParseConfig
    StrategyConfig --> ParseConfig
    CLIArgs --> ParseConfig
    
    ParseConfig --> RqAttrDict
    RqAttrDict --> MainRun
    
    MainRun --> Environment["Environment(config)"]
    MainRun --> DataProxy["DataProxy uses config.base"]
    MainRun --> ModHandler["ModHandler uses config.mod"]
    MainRun --> Portfolio["Portfolio uses config.base.accounts"]
    
    style ParseConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RqAttrDict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/utils/config.py:118-186](), [rqalpha/main.py:133-174]()

---

## Configuration Sources and Precedence

Configuration parameters are merged from five sources in strict precedence order, where later sources override earlier ones:

| Priority | Source | Location | Description |
|----------|--------|----------|-------------|
| 1 (Lowest) | **Default Config** | `rqalpha/config.yml` | Built-in defaults shipped with RQAlpha |
| 2 | **User Config** | `~/.rqalpha/config.yml` | User-wide settings |
| 3 | **Project Config** | `./config.yml` | Project-specific settings in current directory |
| 4 | **Strategy Config** | `__config__` variable in strategy file | Strategy-embedded configuration |
| 5 (Highest) | **CLI Arguments** | Command-line flags | Runtime parameters |

**Configuration Merge Process Diagram**

```mermaid
graph LR
    A["1. default_config()"] --> B["2. deep_update(user_config())"]
    B --> C["3. deep_update(project_config())"]
    C --> D["4. deep_update(code_config())"]
    D --> E["5. deep_update(CLI args)"]
    E --> F["RqAttrDict(final_config)"]
    
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Implementation Details

The merge is performed by `parse_config()` which uses `deep_update()` to recursively merge dictionaries:

```
parse_config() flow:
1. Load default_config() from rqalpha/config.yml
2. deep_update() with user_config() from ~/.rqalpha/config.yml
3. deep_update() with project_config() from ./config.yml
4. deep_update() with code_config() from strategy's __config__
5. deep_update() with CLI arguments (transformed from click options)
6. Parse and validate types (dates, enums, nested objects)
7. Return RqAttrDict instance
```

**Sources:** [rqalpha/utils/config.py:118-186](), [rqalpha/utils/dict_func.py]()

---

## Configuration File Structure

Configuration files use YAML format and are organized into namespaced sections. The primary sections are `base`, `extra`, and `mod`.

### Base Section

The `base` section contains core execution parameters:

```yaml
base:
  # Data and Strategy
  data_bundle_path: ~/.rqalpha/bundle
  strategy_file: strategy.py
  source_code: ~
  
  # Trading Period
  start_date: 2015-06-01
  end_date: 2050-01-01
  frequency: 1d  # '1d' or '1m'
  
  # Execution Mode
  run_type: b  # 'b'=backtest, 'p'=paper, 'r'=live
  
  # Accounts (key = account type, value = starting cash)
  accounts:
    stock: 100000
    future: ~
  
  # Initial Positions
  init_positions: {}  # {order_book_id: quantity}
  
  # Risk Management
  margin_multiplier: 1
  forced_liquidation: true
  
  # Persistence
  persist: false
  persist_mode: real_time  # 'real_time', 'on_crash', 'on_normal_exit'
  
  # Trading Behavior
  round_price: false
  
  # Custom Parameters
  future_info: {}  # Custom commission rates per underlying symbol
  custom_trading_days_a_year: ~
  
  # Advanced
  futures_time_series_trading_parameters: false
  auto_update_bundle: false
  auto_update_bundle_path: ~
```

### Extra Section

The `extra` section configures logging and runtime behavior:

```yaml
extra:
  log_level: info  # 'verbose', 'info', 'warning', 'error'
  log_file: ~
  logger: []  # [[logger_name, level], ...]
  
  context_vars: ~  # JSON or dict to inject into context
  enable_profiler: false
  is_hold: false
  locale: ~
```

### Mod Section

The `mod` section enables/disables mods and sets mod-specific configuration. Each mod has its own namespace:

```yaml
mod:
  sys_accounts:
    enabled: true
    # ... mod-specific config
  
  sys_simulation:
    enabled: true
    matching_type: current_bar
    slippage: 0
    
  sys_analyser:
    enabled: true
    plot: false
    output_file: ~
```

**Sources:** [rqalpha/config.yml:1-65](), [rqalpha/utils/config.py:74-79]()

---

## Strategy-Level Configuration

Strategies can embed configuration directly in the strategy file using the `__config__` variable. This is useful for strategy-specific parameters or for creating self-contained strategies.

### Whitelist Mechanism

Only configuration sections listed in the `whitelist` can be overridden by strategy `__config__`:

```yaml
# In config.yml
whitelist: [base, extra, validator, mod]
```

This prevents strategies from accidentally modifying system-critical settings.

### Example Strategy with __config__

```python
# strategy.py
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)

# Strategy-level configuration
__config__ = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {
            "stock": 100000
        }
    },
    "extra": {
        "log_level": "verbose"
    },
    "mod": {
        "sys_analyser": {
            "enabled": True,
            "plot": True
        }
    }
}
```

### code_config() Implementation

The `code_config()` function extracts `__config__` from strategy source code:

```
code_config() process:
1. Read strategy file or use provided source_code
2. Compile source code with exec() in isolated scope
3. Extract __config__ variable from scope
4. Validate against whitelist
5. Return configuration dict for merging
```

**Sources:** [rqalpha/utils/config.py:90-108](), [rqalpha/utils/config.py:133-135]()

---

## CLI Configuration

Command-line arguments provide the highest-precedence configuration mechanism. They use a double-underscore notation to specify nested configuration keys.

### CLI to Config Mapping

CLI arguments use the pattern `--section__key` which maps to `config['section']['key']`:

```bash
# Examples of CLI argument mapping
--base__start_date 2020-01-01        → config.base.start_date
--base__accounts stock 100000        → config.base.accounts.stock
--extra__log_level verbose           → config.extra.log_level
--mod__sys_analyser__plot            → config.mod.sys_analyser.plot
```

### Common CLI Arguments

```bash
# Core execution parameters
rqalpha run \
  -f strategy.py \                    # --base__strategy_file
  -s 2020-01-01 \                     # --base__start_date
  -e 2020-12-31 \                     # --base__end_date
  --account stock 100000 \            # --base__accounts
  -bm 000300.XSHG \                   # Benchmark (stored in config)
  --frequency 1d \                    # --base__frequency
  -d ~/.rqalpha/bundle \              # --base__data_bundle_path
  
  # Output and analysis
  -o result.pkl \                     # Output file
  --plot \                            # --mod__sys_analyser__plot
  --progress \                        # --mod__sys_progress__enabled
  
  # Logging
  --log-level verbose \               # --extra__log_level
  
  # Configuration override
  -c custom_config.yml \              # Load custom config file
  --mod-config sys_analyser.plot true # Dynamic mod config
```

### CLI Argument Processing

```mermaid
graph TB
    Click["Click Commands<br/>@click.option decorators"]
    ArgDict["config_args dict<br/>flat key__key format"]
    Transform["Transform Process"]
    NestedDict["Nested config dict"]
    
    Click --> ArgDict
    ArgDict --> Transform
    
    Transform --> KeySplit["Split keys on '__'"]
    KeySplit --> CreateNested["Create nested structure"]
    CreateNested --> NestedDict
    
    NestedDict --> ParseConfig["parse_config()"]
    
    style Transform fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The transformation happens in `parse_config()` with click_type=True:

```python
# CLI argument: --base__start_date 2020-01-01
# Becomes: config_args['base__start_date'] = '2020-01-01'

# Transform to nested structure:
key_path = 'base__start_date'.split('__')  # ['base', 'start_date']
sub_dict = conf
for p in key_path[:-1]:
    if p not in sub_dict:
        sub_dict[p] = {}
    sub_dict = sub_dict[p]
sub_dict[key_path[-1]] = value
```

**Sources:** [rqalpha/utils/config.py:142-158](), [rqalpha/cmds/run.py]()

---

## Configuration Loading Process

The complete configuration loading and initialization process follows a specific sequence in `main.run()`.

**Configuration Loading Sequence Diagram**

```mermaid
sequenceDiagram
    participant CLI as CLI Entry Point
    participant ParseConfig as parse_config()
    participant MainRun as main.run()
    participant Env as Environment
    participant ModHandler as ModHandler
    
    CLI->>ParseConfig: Call with CLI args
    ParseConfig->>ParseConfig: Load default_config()
    ParseConfig->>ParseConfig: Merge user_config()
    ParseConfig->>ParseConfig: Merge project_config()
    ParseConfig->>ParseConfig: Merge code_config()
    ParseConfig->>ParseConfig: Merge CLI args
    ParseConfig->>ParseConfig: Parse types & validate
    ParseConfig-->>CLI: Return RqAttrDict
    
    CLI->>MainRun: run(config)
    MainRun->>MainRun: set_loggers(config)
    MainRun->>Env: Environment(config)
    MainRun->>ModHandler: ModHandler()
    ModHandler->>ModHandler: Read config.mod.*
    ModHandler->>Env: Register mod components
    MainRun->>MainRun: Initialize data_source
    MainRun->>MainRun: Initialize portfolio
    MainRun->>MainRun: Execute strategy
```

**Sources:** [rqalpha/main.py:133-252](), [rqalpha/utils/config.py:118-186]()

### Step-by-Step Loading Process

1. **parse_config() Entry** [rqalpha/utils/config.py:118]()
   - Receives config_args dict from CLI or programmatic call
   - Initializes with default_config()

2. **Multi-Tier Merge** [rqalpha/utils/config.py:119-123]()
   ```python
   conf = default_config()
   deep_update(user_config(), conf)
   deep_update(project_config(), conf)
   if config_path is not None:
       deep_update(load_yaml(config_path), conf)
   ```

3. **Strategy Config Extraction** [rqalpha/utils/config.py:132-135]()
   ```python
   for k, v in code_config(conf, source_code).items():
       if k in conf['whitelist']:
           deep_update(v, conf[k])
   ```

4. **CLI Argument Application** [rqalpha/utils/config.py:142-158]()
   - Transform flat keys to nested structure
   - Override all previous values

5. **Type Parsing** [rqalpha/utils/config.py:164-177]()
   ```python
   config.base.start_date = pd.Timestamp(config.base.start_date).date()
   config.base.run_type = parse_run_type(config.base.run_type)
   config.base.accounts = parse_accounts(config.base.accounts)
   config.base.persist_mode = parse_persist_mode(config.base.persist_mode)
   ```

6. **RqAttrDict Conversion** [rqalpha/utils/config.py:160]()
   - Convert dict to RqAttrDict for dot-notation access
   - `config.base.start_date` instead of `config['base']['start_date']`

**Sources:** [rqalpha/utils/config.py:118-186]()

---

## Configuration Type Parsing and Validation

After merging all configuration sources, `parse_config()` performs type conversion and validation to ensure configuration values are in the correct format for internal use.

### Type Parsers

**Date Parsing**
```python
# Input: string or datetime
# Output: date object
config.base.start_date = pd.Timestamp(config.base.start_date).date()
config.base.end_date = pd.Timestamp(config.base.end_date).date()
```

**Run Type Parsing** [rqalpha/utils/config.py:255-265]()
```python
# Input: 'b', 'p', or 'r'
# Output: RUN_TYPE enum
parse_run_type(rt_str):
    mapping = {
        "b": RUN_TYPE.BACKTEST,
        "p": RUN_TYPE.PAPER_TRADING,
        "r": RUN_TYPE.LIVE_TRADING,
    }
    return mapping[rt_str]
```

**Accounts Parsing** [rqalpha/utils/config.py:219-233]()
```python
# Input: {account_type: starting_cash} or [(account_type, starting_cash), ...]
# Output: {ACCOUNT_TYPE: float}
parse_accounts(accounts):
    # Convert tuple format to dict
    # Uppercase account types
    # Convert cash to float
    # Return {STOCK: 100000.0, FUTURE: 50000.0}
```

**Init Positions Parsing** [rqalpha/utils/config.py:236-252]()
```python
# Input: "000001.XSHE:1000,IF1701:-1" or [(order_book_id, quantity), ...]
# Output: [(order_book_id, float_quantity), ...]
parse_init_positions(positions):
    # Parse comma-separated format
    # Convert quantities to float
    # Validate format
```

**Persist Mode Parsing** [rqalpha/utils/config.py:268-278]()
```python
# Input: 'real_time', 'on_crash', 'on_normal_exit'
# Output: PERSIST_MODE enum
parse_persist_mode(persist_mode):
    mapping = {
        "real_time": PERSIST_MODE.REAL_TIME,
        "on_crash": PERSIST_MODE.ON_CRASH,
        "on_normal_exit": PERSIST_MODE.ON_NORMAL_EXIT,
    }
    return mapping[persist_mode]
```

**Future Info Parsing** [rqalpha/utils/config.py:189-216]()
```python
# Input: {underlying_symbol: {field: value}}
# Output: Validated and typed future info dict
# Handles: commission_type, open_commission_ratio, close_commission_ratio
```

**Sources:** [rqalpha/utils/config.py:164-178](), [rqalpha/utils/config.py:189-278]()

---

## Mod Configuration

Mods have their own configuration namespace under `config.mod.<mod_name>`. Mod configuration can be specified through any of the standard configuration sources.

### Mod Config Structure

```yaml
mod:
  # System mods
  sys_accounts:
    enabled: true
    financing_rate: 0.0
    
  sys_simulation:
    enabled: true
    matching_type: current_bar
    slippage: 0
    commission_multiplier: 1
    
  sys_analyser:
    enabled: true
    plot: false
    output_file: ~
    report_save_path: ~
    
  sys_risk:
    enabled: true
    # Risk validators configuration
    
  # Custom mods
  custom_mod:
    enabled: true
    lib: path.to.custom_mod  # Only needed if not installed via pip
    custom_param: value
```

### Mod Config Access

Mods receive their configuration in the `start_up()` method:

```python
class CustomMod(AbstractMod):
    def start_up(self, env, mod_config):
        # mod_config contains config.mod.custom_mod
        custom_param = mod_config.custom_param
        if mod_config.enabled:
            # Initialize mod
```

### Dynamic Mod Configuration via CLI

The `--mod-config` CLI option allows dynamic mod configuration:

```bash
# Set mod config at runtime
rqalpha run -f strategy.py \
  --mod-config sys_analyser.plot true \
  --mod-config sys_simulation.slippage 0.01
```

This is processed in `parse_config()`:

```python
mod_configs = config_args.pop('mod_configs', [])
for k, v in mod_configs:
    key = 'mod__{}'.format(k.replace('.', '__'))
    config_args[key] = mod_config_value_parse(v)
```

**Sources:** [rqalpha/utils/config.py:137-140](), [rqalpha/mod_config.yml](), [rqalpha/mod/utils.py]()

---

## Accessing Configuration in Code

Once configuration is loaded and passed to `main.run()`, it becomes available throughout the system in multiple ways.

### Environment Access

The `Environment` singleton holds the configuration and makes it accessible globally:

```python
from rqalpha.environment import Environment

env = Environment.get_instance()
config = env.config

# Access nested config
start_date = config.base.start_date
log_level = config.extra.log_level
accounts = config.base.accounts
```

### Strategy Context Access

Strategies can access configuration through `context.config`:

```python
def init(context):
    # Access strategy file path
    strategy_file = context.config.base.strategy_file
    
    # Access custom parameters
    if hasattr(context.config.base, 'custom_param'):
        param = context.config.base.custom_param
    
    # Check run type
    if context.config.base.run_type == RUN_TYPE.BACKTEST:
        # Backtest-specific logic
```

### RqAttrDict Features

Configuration is stored in `RqAttrDict` which provides both dict-like and attribute-like access:

```python
# Both work:
value1 = config['base']['start_date']
value2 = config.base.start_date

# Conversion
config_dict = config.convert_to_dict()  # Convert back to plain dict

# Update
config.base.start_date = new_date
```

**Configuration Access Patterns**

```mermaid
graph TB
    Config["RqAttrDict config"]
    
    Config --> Env["Environment.config<br/>Global singleton access"]
    Config --> Context["context.config<br/>Strategy access"]
    Config --> Mods["mod_config<br/>Passed to start_up()"]
    Config --> Components["Direct config parameter<br/>DataSource, Portfolio, etc."]
    
    Env --> EnvUsage["env.config.base.data_bundle_path"]
    Context --> ContextUsage["context.config.base.strategy_file"]
    Mods --> ModUsage["mod_config.custom_param"]
    Components --> CompUsage["Portfolio(config.base.accounts)"]
    
    style Config fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/environment.py](), [rqalpha/utils/__init__.py](), [rqalpha/main.py:134-173]()

---

## Configuration Validation and Error Handling

The configuration system includes validation at multiple stages to catch errors early.

### Validation Points

1. **Type Parsing** - Converts and validates string inputs to appropriate types
2. **Account Validation** - Ensures account types are valid and have positive starting cash
3. **Date Validation** - Ensures start_date < end_date and dates are valid
4. **Enum Validation** - Validates enum-type fields (run_type, persist_mode)
5. **Whitelist Check** - Ensures strategy __config__ only modifies whitelisted sections
6. **Path Validation** - Validates file paths exist when necessary

### Error Examples

```python
# Invalid run type
config.base.run_type = "x"
# RuntimeError: unknown run type: x

# Invalid date range
config.base.start_date = "2020-12-31"
config.base.end_date = "2020-01-01"
# Later caught when trading_calendar is empty

# Invalid account format
config.base.init_positions = "invalid_format"
# RuntimeError: invalid init position invalid_format, should be in format 'order_book_id:quantity'
```

### Configuration Debugging

The configuration is logged at debug level during initialization:

```python
# main.py
system_log.debug("\n" + pformat(config.convert_to_dict()))
```

This outputs the complete merged configuration for debugging purposes.

**Sources:** [rqalpha/utils/config.py:189-278](), [rqalpha/main.py:143]()

---

## Programmatic Configuration

RQAlpha can be invoked programmatically with configuration provided as Python dicts, bypassing the CLI entirely.

### Using run_file()

```python
from rqalpha import run_file

config = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {
            "stock": 100000
        }
    },
    "extra": {
        "log_level": "info"
    }
}

result = run_file("strategy.py", config=config)
```

### Using run_code()

```python
from rqalpha import run_code

strategy_code = """
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)
"""

config = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {"stock": 100000}
    }
}

result = run_code(strategy_code, config=config)
```

### Using run_func()

```python
from rqalpha import run_func

def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)

result = run_func(
    init=init,
    handle_bar=handle_bar,
    config={
        "base": {
            "start_date": "2020-01-01",
            "end_date": "2020-12-31",
            "accounts": {"stock": 100000}
        }
    }
)
```

All three methods internally call `parse_config()` and `main.run()` with the appropriate parameters.

**Sources:** [rqalpha/__init__.py:66-210]()

---

## Summary

The RQAlpha Configuration System provides a flexible, hierarchical approach to configuration management:

- **Five-tier merge hierarchy** ensures proper precedence: defaults < user < project < strategy < CLI
- **YAML-based configuration files** organized into `base`, `extra`, and `mod` namespaces
- **Strategy-level __config__** allows self-contained strategies with embedded configuration
- **CLI arguments** provide the highest precedence for runtime overrides
- **Type parsing and validation** ensures configuration correctness before execution
- **RqAttrDict** provides convenient dot-notation access throughout the codebase
- **Programmatic access** supports both CLI and Python API usage patterns

The configuration flows from `parse_config()` into `Environment` where it becomes globally accessible to all system components including mods, data sources, brokers, and strategies.

**Key Configuration Files:**
- [rqalpha/config.yml:1-65]() - Default configuration template
- [rqalpha/utils/config.py:118-186]() - parse_config() implementation
- [rqalpha/main.py:133-144]() - Configuration usage in main execution

---

# Page: Trading API

# Trading API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/apis/api_abstract.py](rqalpha/apis/api_abstract.py)
- [rqalpha/apis/api_base.py](rqalpha/apis/api_base.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)

</details>



The Trading API provides the primary interface for strategy developers to place orders and manage positions in RQAlpha. This page provides an overview of the trading API architecture, dispatch mechanisms, and validation patterns. For detailed function documentation, see:

- [Stock Trading API](#5.1) - Stock-specific order functions
- [Futures Trading API](#5.2) - Futures-specific order functions  
- [Data Query API](#5.3) - Market data query functions

## API Architecture Overview

The Trading API uses a unified interface with instrument-type dispatch. Strategy code calls generic functions like `order_shares()`, which are automatically routed to type-specific implementations based on the instrument being traded.

**Trading API Architecture**

```mermaid
graph TB
    Strategy["Strategy Code<br/>order_shares('000001.XSHE', 100)"]
    
    subgraph "API Layer (api_abstract.py)"
        AbstractAPI["@instype_singledispatch<br/>order_shares()"]
        Dispatcher["Dispatch by<br/>INSTRUMENT_TYPE"]
    end
    
    subgraph "Type-Specific Implementations"
        StockImpl["stock_order_shares()<br/>api_stock.py"]
        FutureImpl["future_order()<br/>api_future.py"]
    end
    
    subgraph "Validation & Submission"
        Validator["@apply_rules<br/>verify_that()"]
        Submit["_submit_order()"]
        Env["Environment.submit_order()"]
    end
    
    Strategy --> AbstractAPI
    AbstractAPI --> Dispatcher
    Dispatcher -->|"INSTRUMENT_TYPE.CS/ETF/LOF"| StockImpl
    Dispatcher -->|"INSTRUMENT_TYPE.FUTURE"| FutureImpl
    StockImpl --> Validator
    FutureImpl --> Validator
    Validator --> Submit
    Submit --> Env
```

Sources:
- [rqalpha/apis/api_abstract.py:44-82]()
- [rqalpha/utils/functools.py:44-70]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-202]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-177]()

## Order Execution Flow

When you call a trading API function, it follows a specific flow through validation, order creation, and execution:

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant API as "Trading API"
    participant Validator as "API Validator"
    participant Env as "Environment"
    participant Broker as "Broker"
    participant Portfolio as "Portfolio"

    User->>API: order_shares("000001.XSHE", 100)
    API->>Validator: Validate instrument and parameters
    Validator-->>API: Validation result
    
    alt Validation fails
        API-->>User: Return error
    else Validation succeeds
        API->>API: Create Order object
        API->>Env: submit_order(order)
        Env->>Env: can_submit_order(order)
        
        alt Order is valid
            Env->>Broker: submit_order(order)
            Broker->>Portfolio: Update positions and cash
            Env-->>User: Return order object
        else Order is invalid
            Env->>Env: order_creation_failed()
            Env-->>User: Return None
        end
    end
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:99-126]()
- [rqalpha/environment.py:121-143]()
- [rqalpha/environment.py:204-218]()
- [rqalpha/utils/arg_checker.py:385-455]()

## Single Dispatch Mechanism

RQAlpha uses `@instype_singledispatch` to route API calls to instrument-specific implementations based on the instrument type. This pattern is defined in [rqalpha/utils/functools.py:44-70]().

**Dispatch Flow for order_shares**

```mermaid
graph TB
    Call["order_shares('000001.XSHE', 100)"]
    
    subgraph "Dispatch Logic"
        CheckType["Determine instrument type<br/>from order_book_id"]
        Route["Route to registered implementation"]
    end
    
    subgraph "Type Registry"
        StockTypes["INST_TYPE_IN_STOCK_ACCOUNT<br/>CS, ETF, LOF, INDX, etc."]
        FutureTypes["INSTRUMENT_TYPE.FUTURE"]
    end
    
    subgraph "Implementations"
        StockFunc["stock_order_shares()<br/>@register(INST_TYPE_IN_STOCK_ACCOUNT)"]
        FutureFunc["future_order()<br/>@register(INSTRUMENT_TYPE.FUTURE)"]
    end
    
    Call --> CheckType
    CheckType --> Route
    Route --> StockTypes
    Route --> FutureTypes
    StockTypes --> StockFunc
    FutureTypes --> FutureFunc
```

### Registration Pattern

Type-specific implementations register themselves using the `@register` decorator:

```python
# In api_abstract.py - define generic function
@instype_singledispatch
def order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    raise NotImplementedError

# In api_stock.py - register stock implementation
@order_shares.register(INST_TYPE_IN_STOCK_ACCOUNT)
def stock_order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    # Stock-specific implementation
    ...

# In api_future.py - register futures implementation  
@order.register(INSTRUMENT_TYPE.FUTURE)
def future_order(order_book_id, quantity, price_or_style=None, price=None, style=None):
    # Futures-specific implementation
    ...
```

The `INST_TYPE_IN_STOCK_ACCOUNT` constant includes multiple instrument types: `CS` (common stock), `ETF`, `LOF`, `INDX`, `CONVERTIBLE`, etc.

Sources:
- [rqalpha/utils/functools.py:44-70]()
- [rqalpha/apis/api_abstract.py:56-82]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-202]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-177]()
- [rqalpha/utils/__init__.py:30-31]()

## Argument Validation with apply_rules

All trading APIs use the `@apply_rules` decorator to validate arguments before execution. This provides consistent error handling and validation across all API functions.

**Validation Architecture**

```mermaid
graph TB
    APICall["API Function Call"]
    
    subgraph "Decorator Stack"
        ExportAPI["@export_as_api"]
        EnforcePhase["@ExecutionContext.enforce_phase"]
        ApplyRules["@apply_rules"]
    end
    
    subgraph "Validation Rules"
        PreCheck["Pre-check rules<br/>(before execution)"]
        PostCheck["Post-check rules<br/>(after error)"]
    end
    
    subgraph "Rule Types"
        InstCheck["verify_that('id_or_ins')<br/>.is_valid_instrument()"]
        NumCheck["verify_that('amount')<br/>.is_number()"]
        RangeCheck["verify_that('percent')<br/>.is_greater_than(0)"]
    end
    
    Execute["Execute Function"]
    Error["Handle Error"]
    Return["Return Result"]
    
    APICall --> ExportAPI
    ExportAPI --> EnforcePhase
    EnforcePhase --> ApplyRules
    ApplyRules --> PreCheck
    PreCheck --> InstCheck
    PreCheck --> NumCheck
    PreCheck --> RangeCheck
    InstCheck -->|"Valid"| Execute
    NumCheck -->|"Valid"| Execute
    RangeCheck -->|"Valid"| Execute
    InstCheck -->|"Invalid"| Error
    NumCheck -->|"Invalid"| Error
    RangeCheck -->|"Invalid"| Error
    Execute -->|"Success"| Return
    Execute -->|"Exception"| PostCheck
    PostCheck --> Error
```

### Validation Example

The `order_shares` function demonstrates the validation pattern:

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.SCHEDULED,
    EXECUTION_PHASE.GLOBAL
)
@apply_rules(
    verify_that('amount').is_number(),
    *common_rules
)
@instype_singledispatch
def order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None):
    raise NotImplementedError
```

The `common_rules` include validation for deprecated parameters and price/style types:

```python
common_rules = (
    verify_that('price', pre_check=True)
        .deprecated("please use price_or_style instead.")
        .is_greater_than(0),
    verify_that('style', pre_check=True)
        .deprecated("please use price_or_style instead.")
        .is_instance_of((*ALL_ORDER_STYPES, type(None))),
    verify_that("price_or_style", pre_check=True)
        .is_instance_of((int, float, type(None), tuple, *ALL_ORDER_STYPES)),
)
```

### ArgumentChecker Methods

The `verify_that()` function returns an `ArgumentChecker` object with chainable validation methods:

| Method | Description |
|--------|-------------|
| `.is_instance_of(types)` | Validates type |
| `.is_number()` | Validates numeric value |
| `.is_greater_than(n)` | Validates range |
| `.is_valid_instrument()` | Validates instrument exists |
| `.is_valid_stock()` | Validates stock instrument |
| `.is_valid_future()` | Validates futures instrument |
| `.is_in(values)` | Validates value in set |
| `.deprecated(hint)` | Marks parameter as deprecated |

Sources:
- [rqalpha/utils/arg_checker.py:41-376]()
- [rqalpha/utils/arg_checker.py:442-455]()
- [rqalpha/apis/api_abstract.py:29-35]()
- [rqalpha/apis/api_abstract.py:52-82]()

## Core Trading Functions

RQAlpha provides a unified set of trading functions that work across instrument types through the dispatch mechanism described above. These functions fall into several categories:

### Order Placement Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `order_shares` | Order by number of shares/contracts | [Stock API](#5.1), [Futures API](#5.2) |
| `order_lots` | Order by lot size (stocks only) | [Stock API](#5.1) |
| `order_value` | Order by cash amount | [Stock API](#5.1) |
| `order_percent` | Order as percentage of portfolio | [Stock API](#5.1) |

### Position Adjustment Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `order_target_value` | Adjust to target position value | [Stock API](#5.1) |
| `order_target_percent` | Adjust to target percentage | [Stock API](#5.1) |
| `order_target_portfolio` | Adjust multiple positions | [Stock API](#5.1) |
| `order` | Smart order function | [Stock API](#5.1), [Futures API](#5.2) |
| `order_to` | Order to target quantity | [Stock API](#5.1), [Futures API](#5.2) |

### Futures-Specific Functions

| Function | Description | Detailed Documentation |
|----------|-------------|----------------------|
| `buy_open` | Open long position | [Futures API](#5.2) |
| `buy_close` | Close short position | [Futures API](#5.2) |
| `sell_open` | Open short position | [Futures API](#5.2) |
| `sell_close` | Close long position | [Futures API](#5.2) |

For detailed function signatures, parameters, and examples, see the respective sub-pages.

Sources:
- [rqalpha/apis/api_abstract.py:44-466]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-296]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-205]()

## Order Placement Patterns

### Basic Order Placement

The simplest pattern is to place an order using default market order execution:

```python
# Buy 100 shares at market price
order_shares('000001.XSHE', 100)

# Sell 100 shares at market price  
order_shares('000001.XSHE', -100)
```

### Target-Based Rebalancing

Target functions adjust positions to reach a desired state:

```python
# Adjust position to exactly ¥10,000 worth
order_target_value('000001.XSHE', 10000)

# Adjust position to 15% of portfolio
order_target_percent('000001.XSHE', 0.15)

# Rebalance entire portfolio in one call
order_target_portfolio({
    '000001.XSHE': 0.3,  # 30% of portfolio
    '000002.XSHE': 0.2,  # 20% of portfolio
    # Other positions will be closed
})
```

### Smart Order Logic (Futures)

The `order()` function for futures implements smart logic to close opposing positions before opening new ones:

```python
# Current state: SHORT 2 contracts
order('RB1710', 5)  # Result: Close 2 SHORT, then open 5 LONG

# Current state: LONG 3 contracts  
order('RB1710', -5)  # Result: Close 3 LONG, then open 5 SHORT
```

**Futures Smart Order Flow**

```mermaid
graph TB
    OrderCall["order('RB1710', quantity)"]
    
    CheckSign{"quantity > 0?"}
    
    subgraph "Positive Quantity (Long)"
        CloseShort["Close SHORT positions<br/>old_quantity first<br/>then today_quantity"]
        OpenLong["Open LONG positions<br/>remaining quantity"]
    end
    
    subgraph "Negative Quantity (Short)"
        CloseLong["Close LONG positions<br/>old_quantity first<br/>then today_quantity"]
        OpenShort["Open SHORT positions<br/>remaining quantity"]
    end
    
    OrderCall --> CheckSign
    CheckSign -->|"Yes"| CloseShort
    CloseShort --> OpenLong
    CheckSign -->|"No"| CloseLong
    CloseLong --> OpenShort
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:134-171]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:217-239]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:305-454]()

## Order Styles and Pricing

Orders can be placed with different execution styles controlled via the `price_or_style` parameter:

### Order Style Types

| Order Style | Description | Usage |
|-------------|-------------|-------|
| `MarketOrder()` | Execute at market price | Default when `price_or_style=None` |
| `LimitOrder(price)` | Execute at or better than price | `price_or_style=LimitOrder(10.5)` |
| `VWAPOrder(start, end)` | VWAP between times | `price_or_style=VWAPOrder(931, 945)` |
| `TWAPOrder(start, end)` | TWAP between times | `price_or_style=TWAPOrder(931, 945)` |

### Price Specification Shortcuts

The `price_or_style` parameter accepts multiple formats for convenience:

```python
# These are equivalent (limit order at ¥10)
order_shares('000001.XSHE', 100, price_or_style=10)
order_shares('000001.XSHE', 100, price_or_style=LimitOrder(10))

# Market order (default)
order_shares('000001.XSHE', 100)
order_shares('000001.XSHE', 100, price_or_style=MarketOrder())

# Algorithm orders
order_shares('000001.XSHE', 100, price_or_style=VWAPOrder(931, 945))
```

### Separate Open/Close Prices

Some functions accept tuples for different open and close prices:

```python
# Use ¥15 for opening, ¥14 for closing positions
order_target_value('000001.XSHE', 10000, price_or_style=(15, 14))

# Apply to portfolio rebalancing
order_target_portfolio({
    '000001.XSHE': 0.1,
    '000002.XSHE': 0.15
}, {
    '000001.XSHE': (15, 14),  # (open_price, close_price)
    '000002.XSHE': (27, 26)
})
```

Sources:
- [rqalpha/apis/api_abstract.py:28-41]()
- [rqalpha/apis/api_base.py:81-114]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:94-103]()
- [rqalpha/model/order.py:28-85]()

## Error Handling

When API calls fail validation or execution, RQAlpha follows a consistent error handling pattern:

### Validation Failure Flow

```mermaid
graph TB
    Call["API Call"]
    
    subgraph "Pre-Execution Validation"
        PhaseCheck["Execution Phase Check"]
        ArgCheck["Argument Validation<br/>(@apply_rules)"]
    end
    
    subgraph "Order Creation"
        CreateOrder["Create Order Object"]
        SubmitCheck["Environment.can_submit_order()"]
    end
    
    subgraph "Broker Validation"
        BrokerCheck["Broker Validation<br/>(cash, position, etc.)"]
        FrontendValidators["Frontend Validators<br/>CashValidator, etc."]
    end
    
    Success["Order Submitted"]
    
    Fail1["RQInvalidArgument<br/>Exception"]
    Fail2["order_creation_failed()<br/>Returns None"]
    Fail3["ORDER_CREATION_REJECT<br/>Event"]
    
    Call --> PhaseCheck
    PhaseCheck -->|"Invalid Phase"| Fail1
    PhaseCheck -->|"Valid"| ArgCheck
    ArgCheck -->|"Invalid Args"| Fail1
    ArgCheck -->|"Valid"| CreateOrder
    CreateOrder --> SubmitCheck
    SubmitCheck -->|"Can't Submit"| Fail2
    SubmitCheck -->|"OK"| BrokerCheck
    BrokerCheck --> FrontendValidators
    FrontendValidators -->|"Rejected"| Fail3
    FrontendValidators -->|"Accepted"| Success
```

### Common Failure Scenarios

| Failure Type | Cause | Result |
|--------------|-------|--------|
| Phase check | Called in wrong execution phase | `RQInvalidArgument` exception |
| Argument validation | Invalid instrument, negative price, etc. | `RQInvalidArgument` exception |
| Market data missing | No price data available | `order_creation_failed()`, returns `None` |
| Insufficient cash | Not enough cash for buy order | `ORDER_CREATION_REJECT` event, returns `None` |
| Insufficient position | Not enough shares to sell | `ORDER_CREATION_REJECT` event, returns `None` |

### Handling Failures in Strategy

Always check return values from order functions:

```python
def handle_bar(context, bar_dict):
    # Attempt to place order
    order = order_shares('000001.XSHE', 100)
    
    # Check if order was successfully created
    if order is None:
        logger.warning("Order creation failed")
        return
    
    # Check order status
    if order.status == ORDER_STATUS.REJECTED:
        logger.warning(f"Order rejected: {order.reject_reason}")
```

Sources:
- [rqalpha/core/execution_context.py:48-72]()
- [rqalpha/utils/arg_checker.py:411-439]()
- [rqalpha/environment.py:204-218]()
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:180-205]()

## Simple Example

Here's a minimal example demonstrating the trading API:

```python
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    # Get historical prices
    prices = history_bars(context.stock, 20, '1d', 'close')
    
    # Simple logic: buy if price increased
    if prices[-1] > prices[-2]:
        # Use 10% of portfolio to buy
        order_percent(context.stock, 0.1)
    
    # Sell if price decreased and we have position
    elif get_position(context.stock).quantity > 0:
        # Sell to close position
        order_target_percent(context.stock, 0)
```

For complete strategy examples, see [Getting Started](#3) and [Strategy Examples](#3.1).

## Best Practices

### Order Placement

1. **Use target functions for position management**:
   - `order_target_value` and `order_target_percent` are safer than `order_value` and `order_percent` because they account for existing positions

2. **Handle order failures**:
   ```python
   order = order_shares('000001.XSHE', 100)
   if order is None:
       # Order failed, take alternative action
       logger.warning("Order failed, trying alternative...")
   ```

3. **Batch portfolio adjustments**:
   - Use `order_target_portfolio` to efficiently adjust multiple positions at once instead of calling individual functions in a loop

### Performance Considerations

1. **Minimize API calls**:
   - Cache data and results where possible
   - Use batch operations like `order_target_portfolio` instead of multiple individual orders

2. **Use appropriate order styles**:
   - Use `MarketOrder` for immediacy when price is not critical
   - Use `LimitOrder` to control execution price

3. **Consider transaction costs**:
   - Always account for commissions, taxes and slippage in your strategy logic
   - Test with realistic transaction cost settings

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:387-389]()
- [tests/api_tests/test_api_stock.py:144-183]()

---

# Page: Stock Trading API

# Stock Trading API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/apis/api_abstract.py](rqalpha/apis/api_abstract.py)
- [rqalpha/apis/api_base.py](rqalpha/apis/api_base.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)

</details>



The Stock Trading API in RQAlpha provides a comprehensive set of functions for placing stock orders, managing positions, and accessing stock-related information. This document details the available API functions for stock trading operations, their parameters, and usage examples.

For futures trading functionality, see [Futures Trading API](#3.2).

## Overview

The Stock Trading API is implemented in the `sys_accounts` mod at [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py]() and provides stock-specific implementations for the abstract trading APIs defined in [rqalpha/apis/api_abstract.py](). The API uses Python's `singledispatch` mechanism to route function calls based on instrument type, allowing the same function names to have different implementations for stocks versus futures.

Stock-specific implementations are registered using the `@cast_singledispatch` decorator pattern, which registers handlers for instruments matching `INST_TYPE_IN_STOCK_ACCOUNT` (CS, ETF, LOF, INDX, CONVERTIBLE). The API integrates with the Environment singleton, DataProxy for market data, Portfolio/Account hierarchy for position management, and SimulationBroker for order execution.

**Stock Trading API Architecture**

```mermaid
graph TB
    subgraph "api_abstract.py - Base Definitions"
        AbstractOrderShares["@instype_singledispatch<br/>order_shares()"]
        AbstractOrderValue["@instype_singledispatch<br/>order_value()"]
        AbstractOrderPercent["@instype_singledispatch<br/>order_percent()"]
        AbstractOrderTargetValue["@instype_singledispatch<br/>order_target_value()"]
        AbstractOrderTargetPercent["@instype_singledispatch<br/>order_target_percent()"]
        AbstractOrder["@instype_singledispatch<br/>order()"]
        AbstractOrderTo["@instype_singledispatch<br/>order_to()"]
    end
    
    subgraph "api_stock.py - Stock Implementations"
        StockOrderShares["stock_order_shares()<br/>@cast_singledispatch.register"]
        StockOrderValue["stock_order_value()<br/>@cast_singledispatch.register"]
        StockOrderPercent["stock_order_percent()<br/>@cast_singledispatch.register"]
        StockOrderTargetValue["stock_order_target_value()<br/>@cast_singledispatch.register"]
        StockOrderTargetPercent["stock_order_target_percent()<br/>@cast_singledispatch.register"]
        StockOrder["stock_order()<br/>@cast_singledispatch.register"]
        StockOrderTo["stock_order_to()<br/>@cast_singledispatch.register"]
        
        OrderLots["@export_as_api<br/>order_lots()"]
        OrderTargetPortfolio["@export_as_api<br/>order_target_portfolio()"]
    end
    
    subgraph "api_stock.py - Helper Functions"
        GetAccountPosIns["_get_account_position_ins()"]
        OrderSharesHelper["_order_shares()"]
        OrderValueHelper["_order_value()"]
        SubmitOrder["_submit_order()"]
        RoundOrderQuantity["_round_order_quantity()"]
        EstimateTxCost["_estimate_transaction_cost()"]
    end
    
    subgraph "api_stock.py - Info Functions"
        IsSuspended["@export_as_api<br/>is_suspended()"]
        IsStStock["@export_as_api<br/>is_st_stock()"]
        Industry["@export_as_api<br/>industry()"]
        Sector["@export_as_api<br/>sector()"]
        GetDividend["@export_as_api<br/>get_dividend()"]
    end
    
    AbstractOrderShares --> StockOrderShares
    AbstractOrderValue --> StockOrderValue
    AbstractOrderPercent --> StockOrderPercent
    AbstractOrderTargetValue --> StockOrderTargetValue
    AbstractOrderTargetPercent --> StockOrderTargetPercent
    AbstractOrder --> StockOrder
    AbstractOrderTo --> StockOrderTo
    
    StockOrderShares --> GetAccountPosIns
    StockOrderShares --> OrderSharesHelper
    StockOrderValue --> GetAccountPosIns
    StockOrderValue --> OrderValueHelper
    StockOrderPercent --> GetAccountPosIns
    StockOrderPercent --> OrderValueHelper
    StockOrderTargetValue --> GetAccountPosIns
    StockOrderTargetValue --> SubmitOrder
    StockOrderTargetValue --> OrderValueHelper
    
    OrderSharesHelper --> SubmitOrder
    OrderValueHelper --> OrderSharesHelper
    OrderValueHelper --> EstimateTxCost
    SubmitOrder --> RoundOrderQuantity
    
    OrderLots --> GetAccountPosIns
    OrderLots --> OrderSharesHelper
    
    OrderTargetPortfolio --> RoundOrderQuantity
    OrderTargetPortfolio --> EstimateTxCost
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:1-775](), [rqalpha/apis/api_abstract.py:26-466](), [rqalpha/utils/functools.py]()

## API Routing and Dispatching

Stock trading APIs use the `@instype_singledispatch` decorator from [rqalpha/utils/functools.py]() to enable instrument-type-based routing. The abstract functions defined in [rqalpha/apis/api_abstract.py]() serve as base definitions decorated with `@instype_singledispatch`, while stock-specific implementations in [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py]() register handlers using `@cast_singledispatch(abstract_func).register(INST_TYPE_IN_STOCK_ACCOUNT)`.

This pattern allows `order_shares('000001.XSHE', 100)` (stock) and `order_shares('RB2101', 1)` (future) to dispatch to different implementations based on the instrument type, determined by looking up the instrument via `Environment.get_instance().get_instrument()`.

**API Dispatch and Execution Flow**

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant Dispatcher as "@instype_singledispatch<br/>order_shares()"
    participant ArgChecker as "@apply_rules<br/>ArgumentChecker"
    participant StockImpl as "stock_order_shares()"
    participant GetAcctPos as "_get_account_position_ins()"
    participant OrderShares as "_order_shares()"
    participant SubmitOrder as "_submit_order()"
    participant RoundQuantity as "_round_order_quantity()"
    participant Environment as "Environment.get_instance()"
    participant DataProxy as "env.data_proxy"
    participant Broker as "env.broker"
    
    Strategy->>Dispatcher: order_shares('000001.XSHE', 2000)
    Dispatcher->>ArgChecker: verify_that('id_or_ins').is_valid_stock()
    ArgChecker->>Environment: get_instrument('000001.XSHE')
    Environment-->>ArgChecker: Instrument(type=CS)
    ArgChecker->>StockImpl: Route to stock_order_shares()
    StockImpl->>GetAcctPos: _get_account_position_ins(ins)
    GetAcctPos->>Environment: portfolio.accounts[STOCK]
    GetAcctPos-->>StockImpl: account, position, ins
    StockImpl->>OrderShares: _order_shares(ins, 2000, style, ...)
    OrderShares->>SubmitOrder: _submit_order(ins, 2000, SIDE.BUY, ...)
    SubmitOrder->>DataProxy: get_last_price(order_book_id)
    DataProxy-->>SubmitOrder: price
    SubmitOrder->>RoundQuantity: _round_order_quantity(ins, 2000)
    RoundQuantity-->>SubmitOrder: 2000 (rounded to round_lot)
    SubmitOrder->>Environment: Order.__from_create__(...)
    SubmitOrder->>Environment: submit_order(order)
    Environment->>Broker: submit_order(order)
    Broker-->>Strategy: Order object
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-202](), [rqalpha/apis/api_abstract.py:56-82](), [rqalpha/utils/arg_checker.py:377-455]()

## Argument Validation System

All stock trading API functions use the `@apply_rules` decorator from [rqalpha/utils/arg_checker.py]() for argument validation. Rules are specified using the `verify_that(arg_name)` builder pattern:

```python
@apply_rules(
    verify_that('id_or_ins').is_valid_stock(),
    verify_that('amount').is_number(),
    *common_rules
)
```

The `common_rules` tuple defined in [rqalpha/apis/api_abstract.py:29-35]() includes deprecation warnings for `price` and `style` parameters and type checking for `price_or_style`. The `ArgumentChecker` class performs validation in two phases:
- **Pre-check**: Validates arguments before function execution (e.g., type checking)
- **Post-check**: Validates arguments after exceptions, helping identify incorrect arguments as the root cause

When validation fails, `RQInvalidArgument` exceptions are raised with localized error messages via `gettext`.

Sources: [rqalpha/utils/arg_checker.py:41-455](), [rqalpha/apis/api_abstract.py:29-35](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:271-297]()

## Helper Functions

Stock trading API implementations rely on several internal helper functions in [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py]():

| Function | Location | Purpose |
|----------|----------|---------|
| `_get_account_position_ins()` | Lines 67-76 | Retrieves stock account, position, and instrument for a given order_book_id |
| `_round_order_quantity()` | Lines 79-92 | Rounds order quantity to valid round lots based on board type (KSH: 200 min, BJS: 100 min, default: round_lot) |
| `_get_order_style_price()` | Lines 94-103 | Extracts price from OrderStyle (limit price for LimitOrder, last price for MarketOrder, algo price for ALGO_ORDER_STYLES) |
| `_submit_order()` | Lines 106-133 | Creates and submits Order object, handles validation, cash checking, and auto_switch_order_value logic |
| `_order_shares()` | Lines 136-138 | Wrapper that determines SIDE and POSITION_EFFECT based on amount sign, calls _submit_order |
| `_estimate_transaction_cost()` | Lines 141-148 | Calculates estimated transaction costs using Environment.calc_transaction_cost() |
| `_order_value()` | Lines 151-192 | Converts cash amount to share quantity, iteratively adjusts for transaction costs until within budget |

**_order_value() Iterative Cash Fitting Algorithm**

The `_order_value()` function implements an iterative algorithm to fit order quantity within available cash while accounting for transaction costs:

1. Calculate initial quantity: `amount = int(cash_amount / (price * exchange_rate))`
2. Round to valid round_lot: `amount = _round_order_quantity(ins, amount)`
3. While `amount > 0`:
   - Estimate transaction cost: `expected_transaction_cost = _estimate_transaction_cost(env, ins, amount, price)`
   - Check if within budget: `if amount * price * exchange_rate + expected_transaction_cost <= cash_amount: break`
   - Reduce by one round_lot: `amount -= round_lot`
4. If final `amount == 0` and `zero_amount_as_exception`, raise order creation failed

This ensures the order does not exceed available cash after accounting for fees.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:67-192]()

## Order Functions

### Basic Order Functions

| Function | Implementation | Description |
|----------|----------------|-------------|
| `order_shares` | `stock_order_shares()` at line 195 | Orders by share count, positive for buy, negative for sell |
| `order_lots` | `order_lots()` at line 272 | Orders by lots (multiples of `ins.round_lot`), calls `_order_shares(ins, amount * int(ins.round_lot), ...)` |
| `order_value` | `stock_order_value()` at line 205 | Orders by cash amount, calls `_order_value()` with iterative cash fitting |
| `order_percent` | `stock_order_percent()` at line 211 | Orders by portfolio percentage, calculates `account.total_value * percent` then calls `_order_value()` |
| `order` | `stock_order()` at line 243 | Wraps `stock_order_shares()`, returns list containing single order |

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-260]()

### Target Position Functions

| Function | Implementation | Description |
|----------|----------------|-------------|
| `order_target_value` | `stock_order_target_value()` at line 217 | Calculates delta: `cash_amount - position.market_value`, calls `_order_value()` with delta |
| `order_target_percent` | `stock_order_target_percent()` at line 230 | Calculates delta: `account.total_value * percent - position.market_value`, calls `_order_value()` with delta |
| `order_to` | `stock_order_to()` at line 251 | Calculates delta: `quantity - position.quantity`, calls `stock_order_shares()` with delta |
| `order_target_portfolio` | `order_target_portfolio()` at line 313 | Batch rebalance to target weights, closes non-target positions, then opens/adjusts remaining positions |

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:217-260](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:313-454]()

## Detailed Function Documentation

### order_shares

```python
order_shares(id_or_ins, amount, price_or_style=None, price=None, style=None)
```

Orders a specific number of shares. Positive `amount` means buy, negative means sell.

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `amount`: Number of shares (positive for buy, negative for sell)
  - `price_or_style`: Order price (for limit orders) or style object

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Buy 2000 shares of stock '000001.XSHE' at market price
  order_shares('000001.XSHE', 2000)
  
  # Sell 1000 shares of stock '000001.XSHE' with limit price of 10
  order_shares('000001.XSHE', -1000, price_or_style=10)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:170-177](), [rqalpha/apis/api_abstract.py:57-81]()

### order_lots

```python
order_lots(id_or_ins, amount, price_or_style=None, price=None, style=None)
```

Orders by number of lots (where 1 lot = 100 shares for Chinese A-shares).

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `amount`: Number of lots (positive for buy, negative for sell)
  - `price_or_style`: Order price or style object

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Buy 20 lots (2000 shares) of stock '000001.XSHE' at market price
  order_lots('000001.XSHE', 20)
  
  # Buy 10 lots with limit price of 10
  order_lots('000001.XSHE', 10, price_or_style=10)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:238-272]()

### order_value

```python
order_value(id_or_ins, cash_amount, price_or_style=None, price=None, style=None)
```

Orders stocks worth a specific monetary value. Positive `cash_amount` means buy, negative means sell.

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `cash_amount`: Monetary value to trade (including fees for buy orders)
  - `price_or_style`: Order price or style object

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Buy stocks worth 10000 of '000001.XSHE' at market price
  order_value('000001.XSHE', 10000)
  
  # Sell stocks worth 5000 with limit price of 10
  order_value('000001.XSHE', -5000, price_or_style=10)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:180-183](), [rqalpha/apis/api_abstract.py:98-122]()

### order_percent

```python
order_percent(id_or_ins, percent, price_or_style=None, price=None, style=None)
```

Orders stocks worth a percentage of the portfolio value. Positive `percent` means buy, negative means sell.

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `percent`: Percentage of portfolio value (e.g., 0.5 for 50%)
  - `price_or_style`: Order price or style object

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Buy stocks worth 50% of portfolio value
  order_percent('000001.XSHE', 0.5)
  
  # Sell stocks worth 20% of portfolio value with limit price of 10
  order_percent('000001.XSHE', -0.2, price_or_style=10)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:186-189](), [rqalpha/apis/api_abstract.py:138-162]()

### order_target_value

```python
order_target_value(id_or_ins, cash_amount, price_or_style=None, price=None, style=None)
```

Adjusts position to reach a target value. If `cash_amount` is 0, all shares are sold.

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `cash_amount`: Target position value
  - `price_or_style`: Order price or style object (can be tuple of (open_price, close_price))

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Adjust position to worth 10000
  order_target_value('000001.XSHE', 10000)
  
  # Sell all shares (set target to 0)
  order_target_value('000001.XSHE', 0)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:192-202](), [rqalpha/apis/api_abstract.py:178-201]()

### order_target_percent

```python
order_target_percent(id_or_ins, percent, price_or_style=None, price=None, style=None)
```

Adjusts position to reach a target percentage of portfolio value. If `percent` is 0, all shares are sold.

- **Parameters:**
  - `id_or_ins`: Stock ID or Instrument object
  - `percent`: Target percentage of portfolio value (e.g., 0.2 for 20%)
  - `price_or_style`: Order price or style object (can be tuple of (open_price, close_price))

- **Returns:** Order object if successful, None otherwise

- **Example:**
  ```python
  # Adjust position to 20% of portfolio value
  order_target_percent('000001.XSHE', 0.2)
  
  # Sell all shares of this stock
  order_target_percent('000001.XSHE', 0)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:206-215](), [rqalpha/apis/api_abstract.py:218-250]()

### order_target_portfolio

```python
order_target_portfolio(target_portfolio, price_or_styles=dict({}))
```

Defined at [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:313-454](), this function performs batch portfolio rebalancing to target weights. Implementation details:

- **Parameters:**
  - `target_portfolio`: Dict[str, float] mapping order_book_ids to target weights (0.0-1.0)
  - `price_or_styles`: Dict[str, TUPLE_PRICE_OR_STYLE_TYPE] for per-instrument pricing, supports tuples for (open_price, close_price)

- **Returns:** List[Order]

- **Validation (lines 357-388):**
  - Converts keys to Instrument objects via `assure_instrument()`
  - Checks instrument types are in `ORDER_TARGET_PORTFOLIO_SUPPORTED_INS_TYPES` (CS, ETF, LOF, INDX, CONVERTIBLE)
  - Validates `total_percent <= 1`
  - Retrieves last prices and constructs target dict

- **Execution Algorithm:**

1. **Close non-target positions (lines 392-400):** Creates MarketOrder SELL orders for all current positions not in `target_portfolio`

2. **Estimate transaction costs (lines 403-410):** If `total_percent == 1`, pre-calculate transaction costs for all target positions and reduce `account_value` by this amount to reserve cash for fees

3. **Generate close orders (lines 414-437):** For positions with `delta_quantity < 0`, create SELL orders with `close_style`, append to `close_orders` list

4. **Generate open orders (lines 439-452):** For positions with `delta_quantity > 0`, estimate cost and fit within `estimate_cash` (cash remaining after close orders execute), append to `open_orders` list

5. **Submit orders (line 454):** Submit all orders via `chain(close_orders, open_orders)` to ensure sells execute before buys

**Order Prioritization Strategy**

```mermaid
graph LR
    A["Current Positions"] --> B["Close non-target<br/>(lines 396-400)"]
    B --> C["Calculate deltas<br/>(line 423)"]
    C --> D{"delta < 0?"}
    D -->|Yes| E["Generate close_orders<br/>(lines 426-437)"]
    D -->|No| F["Add to waiting_to_buy<br/>(line 430)"]
    E --> G["Estimate cash after closes<br/>(line 439)"]
    F --> G
    G --> H["Generate open_orders<br/>within estimate_cash<br/>(lines 440-452)"]
    H --> I["Submit chain(close_orders,<br/>open_orders)<br/>(line 454)"]
```

This ordering ensures sufficient cash is available for buy orders by executing sells first.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:313-454]()

## Information Functions

The Stock Trading API also provides functions to access information about stocks.

### is_suspended

```python
is_suspended(order_book_id, count=1)
```

Checks if a stock is suspended from trading.

- **Parameters:**
  - `order_book_id`: Stock ID
  - `count`: Number of historical data points to check

- **Returns:** Boolean or DataFrame with suspension information

- **Example:**
  ```python
  # Check if stock is currently suspended
  if is_suspended('000001.XSHE'):
      print("Stock is suspended today")
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:433-453]()

### is_st_stock

```python
is_st_stock(order_book_id, count=1)
```

Checks if a stock is an ST stock (Special Treatment, indicating high risk).

- **Parameters:**
  - `order_book_id`: Stock ID
  - `count`: Number of historical data points to check

- **Returns:** Boolean or DataFrame with ST status information

- **Example:**
  ```python
  # Check if stock is currently an ST stock
  if is_st_stock('000001.XSHE'):
      print("Stock is ST, higher risk")
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:465-477]()

### industry

```python
industry(code)
```

Gets a list of stocks belonging to a specified industry.

- **Parameters:**
  - `code`: Industry code (e.g., 'A01' for Agriculture) or IndustryCodeItem

- **Returns:** List of stock IDs belonging to the industry

- **Example:**
  ```python
  # Get stocks in the Agriculture industry
  agriculture_stocks = industry('A01')
  print(agriculture_stocks)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:481-612]()

### sector

```python
sector(code)
```

Gets a list of stocks belonging to a specified sector.

- **Parameters:**
  - `code`: Sector code (e.g., 'Energy', 'Financials') or SectorCodeItem

- **Returns:** List of stock IDs belonging to the sector

- **Example:**
  ```python
  # Get stocks in the Energy sector
  energy_stocks = sector('Energy')
  print(energy_stocks)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:616-670]()

### get_dividend

```python
get_dividend(order_book_id, start_date)
```

Gets dividend information for a stock from the specified start date to one day before the strategy's current date.

- **Parameters:**
  - `order_book_id`: Stock ID
  - `start_date`: Start date for dividend information

- **Returns:** Array with dividend information

- **Example:**
  ```python
  # Get dividend information for a stock from Jan 1, 2019
  dividends = get_dividend('000001.XSHE', '20190101')
  print(dividends)
  ```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:674-732]()

## Order Style Types

When placing orders, you can specify the order style to control how the order is executed. RQAlpha provides several order style types:

| Order Style | Description |
|-------------|-------------|
| `MarketOrder()` | Market order (default if no style specified) |
| `LimitOrder(price)` | Limit order at specified price |
| `VWAPOrder(start_time, end_time)` | VWAP order executed between start and end times |
| `TWAPOrder(start_time, end_time)` | TWAP order executed between start and end times |

You can pass these as the `price_or_style` parameter in order functions.

Sources: [rqalpha/apis/api_abstract.py:22-47]()

## Integration with RQAlpha System

The Stock Trading API functions interact with various components of the RQAlpha system, as illustrated in the following diagram:

```mermaid
graph TD
    Strategy["User Strategy"]
    API["Stock Trading API"]
    StrategyContext["Strategy Context"]
    Account["Stock Account"]
    Portfolio["Portfolio"]
    DataProxy["Data Proxy"]
    Broker["Broker"]
    Environment["Environment"]
    
    Strategy --> API
    API --> StrategyContext
    API --> Environment
    
    Environment --> DataProxy
    Environment --> Portfolio
    Environment --> Broker
    
    Portfolio --> Account
    Account --> Position["Positions"]
    
    API -- "1. Prepare order" --> OrderCreation["Order Creation"]
    OrderCreation -- "2. Validate" --> Environment
    Environment -- "3. Submit" --> Broker
    Broker -- "4. Execute" --> Account
    Account -- "5. Update" --> Position
```

Sources: [rqalpha/environment.py:121-125](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:99-126]()

## Order Quantity Rounding

The `_round_order_quantity()` function at [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:79-92]() implements board-specific rounding logic:

| Board Type | Condition | Rounding Logic |
|------------|-----------|----------------|
| KSH (科创板) | `ins.type == "CS" and ins.board_type == "KSH"` | Minimum 200 shares, no rounding above minimum (allows 201, 202, etc.) |
| BJS (北交所) | `ins.type == "CS" and ins.board_type == "BJS"` | Minimum 100 shares, no rounding above minimum (allows 101, 102, etc.) |
| Default | All others | Round to multiples of `ins.round_lot` using `method(quantity / round_lot) * round_lot` |

The `method` parameter defaults to `int` (floor rounding) but can be set to `round` for nearest rounding (used in `order_target_portfolio` at line 424).

**Rounding Applied in Order Flow**

Rounding occurs at multiple points:
- **Line 118 in _submit_order():** Rounds amount unless it matches current position exactly (for margin trading edge cases)
- **Line 177 in _order_value():** Rounds initial quantity calculated from cash amount
- **Line 182 in _order_value():** Reduces by `round_lot` in iterative cash fitting loop
- **Line 424 in order_target_portfolio():** Rounds delta quantity using `method=round` for minimal deviation

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:79-92](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:106-192]()

## Transaction Cost Handling

The `_estimate_transaction_cost()` function at [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:141-148]() calculates estimated fees by:

1. Determining SIDE and POSITION_EFFECT from `delta_quantity` sign
2. Constructing `TransactionCostArgs(ins, price, abs(delta_quantity), side, position_effect)`
3. Calling `Environment.get_instance().calc_transaction_cost()` which invokes the registered `TransactionCostDecider` (typically from `sys_transaction_cost` mod)
4. Returning `total` from the result

This estimate is used in:
- **_order_value() at lines 179-182:** Iteratively reduces order quantity until `amount * price * exchange_rate + expected_transaction_cost <= cash_amount`
- **order_target_portfolio() at lines 405-410:** Pre-calculates total transaction costs when `total_percent == 1` to reserve cash
- **order_target_portfolio() at line 441:** Per-order cost estimation for cash fitting in open orders

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:141-148](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:151-192](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:405-447]()

## Configuration: auto_switch_order_value

When `config.mod.sys_accounts.auto_switch_order_value` is enabled, the `_submit_order()` function at [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:126-132]() implements fallback logic for insufficient cash:

```python
if side == SIDE.BUY and auto_switch_order_value:
    account, position, ins = _get_account_position_ins(ins)
    if validate_cash(env, order, account.available_cash_for(ins)):
        user_system_log.warn(_(
            "insufficient cash, use all remaining cash({}) to create order"
        ).format(account.cash))
        return _order_value(account, position, ins, account.cash, style)
```

This logic:
1. Checks if order is a BUY and feature is enabled (read from config at line 196)
2. Validates if current order would fail cash validation via `validate_cash()` from [rqalpha/mod/rqalpha_mod_sys_risk/validators/cash_validator.py]()
3. If validation fails, logs warning and recursively calls `_order_value()` with `account.cash` (all available cash)
4. The recursive `_order_value()` call performs iterative cash fitting to determine maximum affordable quantity

This prevents order failures due to insufficient cash while maximizing order size within budget.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:126-132](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:195-201]()

## Conclusion

The Stock Trading API provides a powerful and flexible interface for implementing stock trading strategies in RQAlpha. With a variety of order functions and information access methods, it enables the creation of sophisticated trading algorithms for the Chinese stock market.

---

# Page: Futures Trading API

# Futures Trading API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/apis/api_abstract.py](rqalpha/apis/api_abstract.py)
- [rqalpha/apis/api_base.py](rqalpha/apis/api_base.py)
- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



## Purpose and Scope

This page documents the futures-specific trading API in RQAlpha. These functions handle the complexities of futures trading including position direction (long/short), position effects (open/close/close_today), and intelligent order routing that automatically manages position adjustments.

For stock-specific trading functions, see [Stock Trading API](#5.1). For general order placement and data query APIs, see [Trading API](#5) and [Data Query API](#5.3).

---

## Futures Trading Concepts

Futures trading in RQAlpha requires explicit specification of:

| Concept | Values | Description |
|---------|--------|-------------|
| **Side** | `SIDE.BUY`, `SIDE.SELL` | Buy or sell direction |
| **Position Effect** | `POSITION_EFFECT.OPEN`, `POSITION_EFFECT.CLOSE`, `POSITION_EFFECT.CLOSE_TODAY` | Whether opening new position or closing existing |
| **Position Direction** | `POSITION_DIRECTION.LONG`, `POSITION_DIRECTION.SHORT` | Long (多) or short (空) position |

**Position Logic:**
- **BUY + OPEN** → Opens LONG position
- **SELL + CLOSE** → Closes LONG position
- **SELL + OPEN** → Opens SHORT position  
- **BUY + CLOSE** → Closes SHORT position

**Close vs Close Today:**
- `POSITION_EFFECT.CLOSE` → Closes old positions (昨仓) first
- `POSITION_EFFECT.CLOSE_TODAY` → Closes today's positions (今仓) only
- Some exchanges have different fee structures for close_today vs close

Sources: [rqalpha/const.py:116-137](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:1-40]()

---

## API Function Hierarchy

```mermaid
graph TB
    subgraph "Abstract API Definitions (api_abstract.py)"
        AbstractBuyOpen["@instype_singledispatch<br/>buy_open()"]
        AbstractSellOpen["@instype_singledispatch<br/>sell_open()"]
        AbstractBuyClose["@instype_singledispatch<br/>buy_close()"]
        AbstractSellClose["@instype_singledispatch<br/>sell_close()"]
        AbstractOrder["@instype_singledispatch<br/>order()"]
        AbstractOrderTo["@instype_singledispatch<br/>order_to()"]
    end
    
    subgraph "Futures Implementation (api_future.py)"
        FutureBuyOpen["future_buy_open()<br/>SIDE.BUY + POSITION_EFFECT.OPEN"]
        FutureSellOpen["future_sell_open()<br/>SIDE.SELL + POSITION_EFFECT.OPEN"]
        FutureBuyClose["future_buy_close()<br/>SIDE.BUY + POSITION_EFFECT.CLOSE"]
        FutureSellClose["future_sell_close()<br/>SIDE.SELL + POSITION_EFFECT.CLOSE"]
        FutureOrder["future_order()<br/>Smart order with auto-close"]
        FutureOrderTo["future_order_to()<br/>Smart order to target"]
    end
    
    subgraph "Core Implementation"
        SubmitOrder["_submit_order()<br/>Validates & creates Order objects"]
        OrderFunc["_order()<br/>Smart order logic"]
    end
    
    subgraph "Order Creation"
        OrderCreate["Order.__from_create__()"]
        Broker["env.broker.submit_order()"]
    end
    
    AbstractBuyOpen -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureBuyOpen
    AbstractSellOpen -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureSellOpen
    AbstractBuyClose -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureBuyClose
    AbstractSellClose -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureSellClose
    AbstractOrder -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureOrder
    AbstractOrderTo -->|".register(INSTRUMENT_TYPE.FUTURE)"| FutureOrderTo
    
    FutureBuyOpen --> SubmitOrder
    FutureSellOpen --> SubmitOrder
    FutureBuyClose --> SubmitOrder
    FutureSellClose --> SubmitOrder
    FutureOrder --> OrderFunc
    FutureOrderTo --> OrderFunc
    
    OrderFunc --> SubmitOrder
    SubmitOrder --> OrderCreate
    OrderCreate --> Broker
```

**Dispatcher Pattern:** The `@instype_singledispatch` decorator routes API calls to instrument-specific implementations based on `INSTRUMENT_TYPE`. When a user calls `buy_open('RB2105', 2)`, the dispatcher detects it's a `FUTURE` type and routes to `future_buy_open()`.

Sources: [rqalpha/apis/api_abstract.py:267-388](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-205](), [rqalpha/utils/functools.py:instype_singledispatch]()

---

## Basic Order Functions

### buy_open / sell_open

Open new long or short positions.

**Function Signatures:**
```python
@export_as_api
buy_open(id_or_ins, amount, price_or_style=None, price=None, style=None)
# Opens LONG position: SIDE.BUY + POSITION_EFFECT.OPEN

@export_as_api  
sell_open(id_or_ins, amount, price_or_style=None, price=None, style=None)
# Opens SHORT position: SIDE.SELL + POSITION_EFFECT.OPEN
```

**Parameters:**
- `id_or_ins`: Order book ID (e.g., `'RB2105'`) or `Instrument` object
- `amount`: Number of contracts (must be ≥ 0)
- `price_or_style`: Price for limit order, or `OrderStyle` object (`MarketOrder`, `LimitOrder`, `TWAPOrder`, `VWAPOrder`)

**Examples:**
```python
# Open 2 long contracts at market price
buy_open('RB2105', 2)

# Open 3 short contracts at limit price 3500
sell_open('AG1607', 3, price_or_style=3500)

# Open with TWAP order
buy_open('IF2103', 1, price_or_style=TWAPOrder(931, 945))
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:186-199](), [rqalpha/apis/api_abstract.py:267-284](), [rqalpha/apis/api_abstract.py:334-352]()

### buy_close / sell_close

Close existing short or long positions.

**Function Signatures:**
```python
@export_as_api
buy_close(id_or_ins, amount, price_or_style=None, price=None, style=None, close_today=False)
# Closes SHORT position: SIDE.BUY + POSITION_EFFECT.CLOSE[_TODAY]

@export_as_api
sell_close(id_or_ins, amount, price_or_style=None, price=None, style=None, close_today=False)  
# Closes LONG position: SIDE.SELL + POSITION_EFFECT.CLOSE[_TODAY]
```

**Parameters:**
- `close_today`: If `True`, uses `POSITION_EFFECT.CLOSE_TODAY` to close only today's positions. If `False` (default), uses `POSITION_EFFECT.CLOSE` which intelligently splits between old and today positions.

**Examples:**
```python
# Close 2 long contracts at market price
sell_close('IF1603', 2)

# Close today's short position only
buy_close('RB2105', 1, close_today=True)

# Close with limit order
sell_close('AG1607', 3, price_or_style=3100)
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:191-205](), [rqalpha/apis/api_abstract.py:300-318](), [rqalpha/apis/api_abstract.py:368-388]()

---

## Smart Order Functions

### order()

Intelligent position adjustment that automatically closes opposite positions before opening new ones.

**Function Signature:**
```python
@export_as_api
order(order_book_id, quantity, price_or_style=None, price=None, style=None)
# Returns: List[Order]
```

**Behavior:**
- If `quantity > 0`: Close all SHORT positions first, then open LONG positions
- If `quantity < 0`: Close all LONG positions first, then open SHORT positions
- Automatically handles old_quantity vs today_quantity splitting
- Returns list of orders (may generate multiple orders for close + open)

**Example:**
```python
# Current position: 0
order('RB1710', 2)  # Opens BUY 2 → Result: LONG 2

# Current position: LONG 2  
order('RB1710', -3)  # Closes LONG 2, Opens SELL 1 → Result: SHORT 1
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-177](), [rqalpha/apis/api_abstract.py:391-427]()

### order_to()

Adjust position to a target quantity, intelligently closing and opening as needed.

**Function Signature:**
```python
@export_as_api
order_to(order_book_id, quantity, price_or_style=None, price=None, style=None)
# Returns: List[Order]
```

**Behavior:**
- If `quantity > 0`: Close all SHORT, open LONG to reach target
- If `quantity < 0`: Close all LONG, open SHORT to reach target
- Calculates delta: `quantity - (long_position.quantity - short_position.quantity)`

**Example:**
```python
# Current position: 0
order_to('RB1710', 2)  # Opens BUY 2 → Result: LONG 2

# Current position: LONG 2
order_to('RB1710', -1)  # Closes LONG 2, Opens SELL 1 → Result: SHORT 1
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:180-183](), [rqalpha/apis/api_abstract.py:430-465]()

---

## Order Submission Pipeline with Position Effect Handling

```mermaid
sequenceDiagram
    participant User as "Strategy Code"
    participant API as "API Functions<br/>(buy_open/sell_close/order)"
    participant Submit as "_submit_order()"
    participant Validate as "Validation Logic"
    participant Split as "Order Splitting Logic"
    participant Env as "Environment"
    participant Broker as "Broker"
    
    User->>API: sell_close('RB2105', 5, close_today=False)
    API->>Submit: _submit_order(ins, 5, SELL, CLOSE, style)
    
    Submit->>Env: get_last_price(order_book_id)
    Env-->>Submit: price
    
    alt position_effect == CLOSE_TODAY
        Submit->>Validate: Check position.today_closable >= amount
        alt today_closable < amount
            Validate->>Env: order_creation_failed()
            Validate-->>User: Return []
        else
            Validate->>Split: Create single CLOSE_TODAY order
        end
    else position_effect == CLOSE
        Submit->>Validate: Check position.quantity >= amount
        alt quantity < amount
            Validate->>Env: order_creation_failed()
            Validate-->>User: Return []
        else
            Split->>Split: old_quantity = position.old_quantity
            Split->>Split: today_quantity = position.today_quantity
            
            alt amount > old_quantity
                Split->>Split: Order 1: CLOSE old_quantity
                Split->>Split: Order 2: CLOSE_TODAY (amount - old_quantity)
            else
                Split->>Split: Order 1: CLOSE amount
            end
        end
    else position_effect == OPEN
        Submit->>Split: Create single OPEN order
    end
    
    loop For each order
        Split->>Env: can_submit_order(order)
        alt Can submit
            Env->>Broker: submit_order(order)
        end
    end
    
    Submit-->>User: Return Order or List[Order]
```

**Key Validation Points:**
1. **Market Data Check:** Validates `is_valid_price(price)` before order creation [64-68]()
2. **Close Today Validation:** Amount must not exceed `position.today_closable` [74-81]()
3. **Close Validation:** Amount must not exceed total `position.quantity` [86-91]()
4. **Order Splitting:** When closing more than `old_quantity`, creates two orders: one for old positions (CLOSE), one for today positions (CLOSE_TODAY) [92-104]()

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:43-131]()

---

## Smart Order Logic Flow

The `_order()` function implements intelligent position adjustment by closing opposite positions before opening new ones.

```mermaid
graph TB
    Start["_order(order_book_id, quantity, style, target)"]
    GetPos["Get long_position & short_position"]
    Target{"target == True<br/>(order_to)"}
    CalcDelta["quantity -= (long_qty - short_qty)"]
    CheckSign{"quantity > 0"}
    
    subgraph "Positive Quantity (Buy)"
        CloseShort["position_to_be_closed = short_position<br/>side = SIDE.BUY"]
        CloseOld1["old_to_be_closed = old_quantity<br/>today_to_be_closed = today_quantity"]
        CheckOld1{"old_to_be_closed > 0"}
        SubmitCloseOld1["_submit_order(min(qty, old), BUY, CLOSE)"]
        ReduceQty1["quantity -= old_to_be_closed"]
        CheckQty1{"quantity > 0"}
        CheckToday1{"today_to_be_closed > 0"}
        SubmitCloseToday1["_submit_order(min(qty, today), BUY, CLOSE_TODAY)"]
        ReduceQty2["quantity -= today_to_be_closed"]
        CheckQty2{"quantity > 0"}
        SubmitOpen1["_submit_order(quantity, BUY, OPEN)"]
    end
    
    subgraph "Negative Quantity (Sell)"
        CloseLong["position_to_be_closed = long_position<br/>side = SIDE.SELL<br/>quantity *= -1"]
        CloseOld2["old_to_be_closed = old_quantity<br/>today_to_be_closed = today_quantity"]
        CheckOld2{"old_to_be_closed > 0"}
        SubmitCloseOld2["_submit_order(min(qty, old), SELL, CLOSE)"]
        ReduceQty3["quantity -= old_to_be_closed"]
        CheckQty3{"quantity > 0"}
        CheckToday2{"today_to_be_closed > 0"}
        SubmitCloseToday2["_submit_order(min(qty, today), SELL, CLOSE_TODAY)"]
        ReduceQty4["quantity -= today_to_be_closed"]
        CheckQty4{"quantity > 0"}
        SubmitOpen2["_submit_order(quantity, SELL, OPEN)"]
    end
    
    ReturnOrders["Return List[Order]"]
    
    Start --> GetPos
    GetPos --> Target
    Target -->|Yes| CalcDelta
    Target -->|No| CheckSign
    CalcDelta --> CheckSign
    
    CheckSign -->|"> 0"| CloseShort
    CloseShort --> CloseOld1
    CloseOld1 --> CheckOld1
    CheckOld1 -->|Yes| SubmitCloseOld1
    CheckOld1 -->|No| CheckQty1
    SubmitCloseOld1 --> ReduceQty1
    ReduceQty1 --> CheckQty1
    CheckQty1 -->|Yes| CheckToday1
    CheckQty1 -->|No| ReturnOrders
    CheckToday1 -->|Yes| SubmitCloseToday1
    CheckToday1 -->|No| CheckQty2
    SubmitCloseToday1 --> ReduceQty2
    ReduceQty2 --> CheckQty2
    CheckQty2 -->|Yes| SubmitOpen1
    CheckQty2 -->|No| ReturnOrders
    SubmitOpen1 --> ReturnOrders
    
    CheckSign -->|"< 0"| CloseLong
    CloseLong --> CloseOld2
    CloseOld2 --> CheckOld2
    CheckOld2 -->|Yes| SubmitCloseOld2
    CheckOld2 -->|No| CheckQty3
    SubmitCloseOld2 --> ReduceQty3
    ReduceQty3 --> CheckQty3
    CheckQty3 -->|Yes| CheckToday2
    CheckQty3 -->|No| ReturnOrders
    CheckToday2 -->|Yes| SubmitCloseToday2
    CheckToday2 -->|No| CheckQty4
    SubmitCloseToday2 --> ReduceQty4
    ReduceQty4 --> CheckQty4
    CheckQty4 -->|Yes| SubmitOpen2
    CheckQty4 -->|No| ReturnOrders
    SubmitOpen2 --> ReturnOrders
```

**Priority Order:**
1. Close old positions (昨仓) with `POSITION_EFFECT.CLOSE`
2. Close today positions (今仓) with `POSITION_EFFECT.CLOSE_TODAY`  
3. Open new positions with `POSITION_EFFECT.OPEN`

This ensures proper fee calculation and compliance with exchange rules.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:134-171]()

---

## Position Effect Handling Details

### Close Today Validation

When `position_effect == POSITION_EFFECT.CLOSE_TODAY`:

```python
# From _submit_order() [74-84]
direction = POSITION_DIRECTION.LONG if side == SIDE.SELL else POSITION_DIRECTION.SHORT
position = env.portfolio.get_position(order_book_id, direction)

if amount > position.today_closable:
    reason = _("close today amount {amount} is larger than today closable quantity {quantity}")
    env.order_creation_failed(order_book_id=order_book_id, reason=reason)
    return []
    
orders.append(Order.__from_create__(
    order_book_id, amount, side, style, POSITION_EFFECT.CLOSE_TODAY
))
```

**Validation:** Ensures the close_today amount does not exceed `position.today_closable`, which accounts for already-pending close_today orders.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:71-84]()

### Close Position Splitting

When `position_effect == POSITION_EFFECT.CLOSE`:

```python
# From _submit_order() [86-104]
quantity, old_quantity = position.quantity, position.old_quantity

if amount > quantity:
    # Insufficient position
    env.order_creation_failed(...)
    return []
    
if amount > old_quantity:
    if old_quantity != 0:
        # Close old positions first
        orders.append(Order.__from_create__(
            order_book_id, old_quantity, side, style, POSITION_EFFECT.CLOSE
        ))
    # Close remaining today positions
    orders.append(Order.__from_create__(
        order_book_id, amount - old_quantity, side, style, POSITION_EFFECT.CLOSE_TODAY
    ))
else:
    # Close only old positions
    orders.append(Order.__from_create__(
        order_book_id, amount, side, style, POSITION_EFFECT.CLOSE
    ))
```

**Splitting Logic:**

| Scenario | old_quantity | today_quantity | amount | Orders Generated |
|----------|--------------|----------------|--------|------------------|
| Close only old | 5 | 3 | 3 | 1 order: CLOSE(3) |
| Close all old + some today | 5 | 3 | 7 | 2 orders: CLOSE(5), CLOSE_TODAY(2) |
| Close all | 5 | 3 | 8 | 2 orders: CLOSE(5), CLOSE_TODAY(3) |

When multiple orders are generated, a warning is logged to inform the user [110-119]().

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:85-119]()

---

## Order Lifecycle and Submission

### Order Creation and Submission

```mermaid
graph LR
    subgraph "Order Creation"
        CreateOrder["Order.__from_create__(<br/>order_book_id, amount, side,<br/>style, position_effect)"]
    end
    
    subgraph "Environment Checks"
        CanSubmit["env.can_submit_order(order)<br/>Runs frontend validators"]
        Validators["Validators:<br/>- CashValidator<br/>- PositionValidator<br/>- RiskValidator"]
    end
    
    subgraph "Broker Submission"
        BrokerSubmit["env.broker.submit_order(order)"]
        Freeze["Freeze margin/cash"]
        Queue["Add to _open_orders queue"]
    end
    
    subgraph "Event Bus"
        OrderEvent["EVENT.ORDER_PENDING_NEW"]
    end
    
    CreateOrder --> CanSubmit
    CanSubmit --> Validators
    Validators -->|Pass| BrokerSubmit
    Validators -->|Fail| Reject["Order rejected"]
    BrokerSubmit --> Freeze
    Freeze --> Queue
    Queue --> OrderEvent
```

**Validation Sequence:**
1. **Market Data:** Validates price is available [64-68]()
2. **Main Contract Check:** Rejects 88/99 contracts in paper trading [58-62]()
3. **Amount Check:** Rejects zero-amount orders [49-54]()
4. **Limit Price Check:** Validates limit price is not NaN [55-56]()
5. **Frontend Validators:** Cash, position, risk checks via `env.can_submit_order()` [122]()

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:43-131](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:121-125]()

---

## Helper Functions

### get_future_contracts()

Retrieve available future contracts for a given underlying symbol.

**Function Signature:**
```python
@export_as_api
@apply_rules(verify_that('underlying_symbol').is_instance_of(str))
def get_future_contracts(underlying_symbol):
    # type: (str) -> List[str]
    """
    Returns list of tradeable contracts for the underlying symbol,
    sorted by expiry month (earliest first).
    """
```

**Parameters:**
- `underlying_symbol`: Futures product code (e.g., `'IF'` for CSI 300 index futures, `'RB'` for rebar)

**Returns:** List of order_book_ids sorted by expiry date. The first element is the near-month contract.

**Example:**
```python
# Get available IF contracts on 2016-12-01
contracts = get_future_contracts('IF')
# Returns: ['IF1612', 'IF1701', 'IF1703', 'IF1706']

# Near-month contract
near_month = contracts[0]  # 'IF1612'
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:208-232]()

---

## Order Style Support

All futures trading functions support the same order styles as stock trading:

| Order Style | Usage | Description |
|-------------|-------|-------------|
| `MarketOrder()` | Default (when `price_or_style=None`) | Execute at current market price |
| `LimitOrder(price)` | `price_or_style=3500` or `LimitOrder(3500)` | Execute at specified price or better |
| `TWAPOrder(start, end)` | `TWAPOrder(931, 945)` | Time-weighted average price between start and end time |
| `VWAPOrder(start, end)` | `VWAPOrder(931, 1130)` | Volume-weighted average price between start and end time |

**Example:**
```python
# Market order
buy_open('RB2105', 2)

# Limit order (two equivalent ways)
buy_open('RB2105', 2, price_or_style=3500)
buy_open('RB2105', 2, price_or_style=LimitOrder(3500))

# Algo order
sell_close('IF2103', 1, price_or_style=VWAPOrder(931, 1130))
```

Sources: [rqalpha/apis/api_abstract.py:29-35](), [rqalpha/apis/api_base.py:81-97](), [rqalpha/model/order.py:OrderStyle]()

---

## Complete API Reference Table

| Function | Side | Position Effect | Smart Logic | Returns |
|----------|------|-----------------|-------------|---------|
| `buy_open(id, amt, style)` | BUY | OPEN | No | Order or None |
| `sell_open(id, amt, style)` | SELL | OPEN | No | Order or None |
| `buy_close(id, amt, style, close_today)` | BUY | CLOSE[_TODAY] | No | Order or List[Order] |
| `sell_close(id, amt, style, close_today)` | SELL | CLOSE[_TODAY] | No | Order or List[Order] |
| `order(id, qty, style)` | Auto | Auto | Yes (close opposite first) | List[Order] |
| `order_to(id, qty, style)` | Auto | Auto | Yes (to target position) | List[Order] |

**Smart Logic:** `order()` and `order_to()` automatically close opposite positions before opening new ones, and handle old_quantity vs today_quantity splitting.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:186-205](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:174-183]()

---

## Integration with Position Management

The futures API integrates with the position management system:

```mermaid
graph TB
    subgraph "API Layer"
        API["Futures Trading APIs"]
    end
    
    subgraph "Account & Position"
        FutureAccount["FutureAccount"]
        LongPos["FuturePosition<br/>POSITION_DIRECTION.LONG<br/>- old_quantity<br/>- today_quantity<br/>- today_closable"]
        ShortPos["FuturePosition<br/>POSITION_DIRECTION.SHORT<br/>- old_quantity<br/>- today_quantity<br/>- today_closable"]
    end
    
    subgraph "Order Submission"
        Submit["_submit_order()"]
        Validate["Validate closable quantity"]
        Split["Split CLOSE orders"]
    end
    
    subgraph "Execution"
        Broker["Broker"]
        Matcher["Matcher"]
        Trade["Trade"]
    end
    
    API --> Submit
    Submit --> FutureAccount
    FutureAccount --> LongPos
    FutureAccount --> ShortPos
    
    Submit --> Validate
    Validate --> LongPos
    Validate --> ShortPos
    
    Validate --> Split
    Split --> Broker
    Broker --> Matcher
    Matcher --> Trade
    
    Trade --> LongPos
    Trade --> ShortPos
```

**Position Properties Used:**
- `position.quantity` - Total position quantity
- `position.old_quantity` - Position from previous trading days (昨仓)
- `position.today_quantity` - Position opened today (今仓)
- `position.today_closable` - Closable today quantity (accounts for pending orders)

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:71-104](), [rqalpha/portfolio/position.py:FuturePosition]()

---

## Error Handling

Common error scenarios and their handling:

| Error Condition | Detection Point | Action |
|----------------|-----------------|--------|
| Zero amount | `_submit_order()` [49-54]() | Call `env.order_creation_failed()`, return None |
| NaN limit price | `_submit_order()` [55-56]() | Raise `RQInvalidArgument` |
| No market data | `_submit_order()` [64-68]() | Call `env.order_creation_failed()`, return None |
| Main/Index contracts in PT | `_submit_order()` [58-62]() | Raise `RQInvalidArgument` |
| Insufficient today_closable | `_submit_order()` [75-81]() | Call `env.order_creation_failed()`, return [] |
| Insufficient quantity | `_submit_order()` [87-91]() | Call `env.order_creation_failed()`, return [] |
| Frontend validation fails | `env.can_submit_order()` [122]() | Validation error, order not submitted |

**Error Reporting:**
All errors are logged and reported through `Environment.order_creation_failed()`, which triggers `EVENT.ORDER_CREATION_FAILED` and logs the reason for debugging.

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py:43-131]()

---

# Page: Data Query API

# Data Query API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/apis/api_abstract.py](rqalpha/apis/api_abstract.py)
- [rqalpha/apis/api_base.py](rqalpha/apis/api_base.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_future.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py](rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



The Data Query API provides core market data access functions that enable strategies to retrieve historical prices, instrument information, trading calendars, and market snapshots. These functions form the foundation of data access in RQAlpha, allowing strategies to query market data stored in the local bundle or provided through custom data sources.

For information about trading functions, see [Trading API](#5), and for data storage and bundle management, see [Data Management](#6).

## Overview

The Data Query API is implemented primarily in [rqalpha/apis/api_base.py]() and accessed through the DataProxy layer ([rqalpha/data/data_proxy.py]()). Key functions allow strategies to:

- Retrieve historical bar and tick data
- Query current market snapshots
- Access instrument metadata
- Navigate trading calendars
- Obtain corporate action information

**Data Query API Architecture**

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["User Strategy"]
    end
    
    subgraph "API Layer"
        HistoryBars["history_bars()"]
        CurrentSnapshot["current_snapshot()"]
        Instruments["instruments()"]
        GetTradingDates["get_trading_dates()"]
        GetDividend["get_dividend()"]
        OtherAPIs["Other Query APIs"]
    end
    
    subgraph "Data Access Layer"
        DataProxy["DataProxy"]
        TradingDatesMixin["TradingDatesMixin"]
    end
    
    subgraph "Data Source Layer"
        BaseDataSource["BaseDataSource"]
        DayBarStore["DayBarStore"]
        InstrumentStore["InstrumentStore"]
        CalendarStore["CalendarStore"]
    end
    
    subgraph "Storage Layer"
        Bundle["Data Bundle<br/>HDF5 Files"]
    end
    
    Strategy --> HistoryBars
    Strategy --> CurrentSnapshot
    Strategy --> Instruments
    Strategy --> GetTradingDates
    Strategy --> GetDividend
    Strategy --> OtherAPIs
    
    HistoryBars --> DataProxy
    CurrentSnapshot --> DataProxy
    Instruments --> DataProxy
    GetTradingDates --> TradingDatesMixin
    GetDividend --> DataProxy
    OtherAPIs --> DataProxy
    
    DataProxy --> BaseDataSource
    DataProxy --> TradingDatesMixin
    TradingDatesMixin --> BaseDataSource
    
    BaseDataSource --> DayBarStore
    BaseDataSource --> InstrumentStore
    BaseDataSource --> CalendarStore
    
    DayBarStore --> Bundle
    InstrumentStore --> Bundle
    CalendarStore --> Bundle
```

Sources: [rqalpha/apis/api_base.py:405-523](), [rqalpha/data/data_proxy.py:40-48](), [rqalpha/data/trading_dates_mixin.py:34-51]()

## DataProxy Architecture

The DataProxy ([rqalpha/data/data_proxy.py:40-48]()) serves as the unified interface between strategy APIs and underlying data sources. It inherits from TradingDatesMixin to provide calendar operations and delegates data retrieval to the registered BaseDataSource.

**DataProxy Components**

```mermaid
graph LR
    subgraph "DataProxy Class"
        DP["DataProxy"]
        TDM["TradingDatesMixin"]
    end
    
    subgraph "Core Components"
        DS["_data_source<br/>BaseDataSource"]
        PB["_price_board<br/>AbstractPriceBoard"]
        TC["_trading_calendars<br/>Dict[CALENDAR_TYPE, DatetimeIndex]"]
    end
    
    subgraph "Key Methods"
        HB["history_bars()"]
        GB["get_bar()"]
        CS["current_snapshot()"]
        INS["instruments()"]
        AI["all_instruments()"]
        GTD["get_trading_dates()"]
    end
    
    DP --> DS
    DP --> PB
    DP --> TDM
    TDM --> TC
    
    HB --> DS
    GB --> DS
    CS --> DS
    INS --> DS
    AI --> DS
    GTD --> TC
```

The DataProxy uses an `__getattr__` method ([rqalpha/data/data_proxy.py:46-47]()) to automatically delegate unknown attribute access to the underlying data source, providing seamless access to data source methods.

Sources: [rqalpha/data/data_proxy.py:40-48](), [rqalpha/data/trading_dates_mixin.py:34-42]()

## Market Data Query Functions

### history_bars

The `history_bars` function ([rqalpha/apis/api_base.py:405-523]()) retrieves historical bar data for a specified instrument. It is one of the most frequently used data query functions in strategies.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED,
)
@apply_rules(
    verify_that("order_book_id", pre_check=True).is_listed_instrument(),
    verify_that("bar_count").is_instance_of(int).is_greater_than(0),
    verify_that("frequency", pre_check=True).is_valid_frequency(),
    verify_that("fields").are_valid_fields(names.VALID_HISTORY_FIELDS, ignore_none=True),
    verify_that("skip_suspended").is_instance_of(bool),
    verify_that("include_now").is_instance_of(bool),
    verify_that("adjust_type").is_in({"pre", "none", "post"}),
)
def history_bars(
    order_book_id,
    bar_count,
    frequency,
    fields=None,
    skip_suspended=True,
    include_now=False,
    adjust_type="pre",
):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Contract code (e.g., '000001.XSHE') |
| bar_count | int | Number of bars to retrieve |
| frequency | str | Frequency: '1d' (daily), '1m' (minute), '1w' (weekly) |
| fields | str or List[str] | Fields to return: 'datetime', 'open', 'high', 'low', 'close', 'volume', 'total_turnover', 'open_interest', etc. |
| skip_suspended | bool | Whether to skip suspended trading days |
| include_now | bool | Whether to include current bar |
| adjust_type | str | Adjustment type: 'pre' (forward), 'post' (backward), 'none' |

**Return Value**

Returns a numpy structured array with the requested fields.

**Execution Flow**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant API as history_bars API
    participant EC as ExecutionContext
    participant ENV as Environment
    participant DP as DataProxy
    participant DS as BaseDataSource
    
    S->>API: history_bars(order_book_id, bar_count, ...)
    API->>EC: Check execution phase
    EC-->>API: Phase OK
    API->>API: Validate parameters
    API->>API: Adjust frequency and include_now based on phase
    API->>ENV: Get environment instance
    ENV-->>API: Environment
    API->>DP: history_bars(order_book_id, bar_count, ...)
    DP->>DP: instrument_not_none(order_book_id)
    DP->>DS: history_bars(instrument, ...)
    DS->>DS: Load from DayBarStore/MinuteBarStore
    DS-->>DP: numpy.ndarray
    DP-->>API: numpy.ndarray
    API-->>S: numpy.ndarray
```

Sources: [rqalpha/apis/api_base.py:405-523](), [rqalpha/data/data_proxy.py:206-223]()

### current_snapshot

The `current_snapshot` function ([rqalpha/apis/api_base.py:551-602]()) retrieves the current market snapshot, providing real-time or simulated tick-level data.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(verify_that('order_book_id', pre_check=True).is_valid_instrument())
def current_snapshot(order_book_id):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Contract code |

**Return Value**

Returns a TickObject containing snapshot fields:
- `datetime`: Timestamp
- `open`, `high`, `low`, `last`: Prices
- `volume`: Trading volume
- `total_turnover`: Total turnover
- `prev_close`: Previous close price
- `limit_up`, `limit_down`: Price limits
- `open_interest`: Open interest (futures only)
- `prev_settlement`: Previous settlement (futures only)

**Implementation Details**

The DataProxy implementation ([rqalpha/data/data_proxy.py:229-253]()) handles two cases:
1. Daily frequency (`'1d'`): Constructs snapshot from bar data
2. Intraday frequency: Delegates to data source's `current_snapshot` method

Sources: [rqalpha/apis/api_base.py:551-602](), [rqalpha/data/data_proxy.py:229-253]()

### history_ticks

The `history_ticks` function ([rqalpha/apis/api_base.py:531-548]()) retrieves historical tick data for tick-level strategies.

**Function Signature**

```python
@export_as_api
@apply_rules(
    verify_that("order_book_id", pre_check=True).is_listed_instrument(),
    verify_that('count').is_instance_of(int).is_greater_than(0)
)
def history_ticks(order_book_id, count):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Contract code |
| count | int | Number of ticks to retrieve |

**Return Value**

Returns a list of TickObject instances.

**Restrictions**

This function raises a RuntimeError if called in day bar backtest mode, as tick data is only available for tick-level strategies.

Sources: [rqalpha/apis/api_base.py:531-548](), [rqalpha/data/data_proxy.py:225-227]()

## Instrument Query Functions

### instruments

The `instruments` function ([rqalpha/apis/api_base.py:605-664]()) retrieves detailed information about one or more instruments.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(verify_that('id_or_symbols', pre_check=True).are_valid_instruments())
def instruments(id_or_symbols):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| id_or_symbols | str or List[str] | Order book ID(s) or symbol(s) |

**Return Value**

- Single instrument: Returns an Instrument object or None
- Multiple instruments: Returns a list of Instrument objects

**Instrument Object Properties**

The Instrument class provides comprehensive metadata:

| Property | Description |
|----------|-------------|
| order_book_id | Contract code |
| symbol | Display symbol |
| type | Instrument type (CS, ETF, Future, etc.) |
| listed_date | Listing date |
| de_listed_date | Delisting date |
| round_lot | Trading unit (e.g., 100 for stocks) |
| tick_size | Minimum price movement |
| board_type | Board type (e.g., "KSH", "BJS") |
| sector_code | Sector classification |
| industry_code | Industry classification |

Sources: [rqalpha/apis/api_base.py:605-664](), [rqalpha/data/data_proxy.py:311-316]()

### all_instruments

The `all_instruments` function ([rqalpha/apis/api_base.py:667-738]()) retrieves all instruments of specified types that are tradable on a given date.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(verify_that('date').is_valid_date(ignore_none=True))
def all_instruments(type='CS', date=None):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| type | str or List[str] | Instrument type(s): 'CS', 'ETF', 'LOF', 'Future', 'INDX', etc. |
| date | str/date/datetime | Query date (default: strategy current date) |

**Return Value**

Returns a list of Instrument objects matching the criteria.

**Common Instrument Types**

| Type | Description |
|------|-------------|
| CS | Common Stock |
| ETF | Exchange Traded Fund |
| LOF | Listed Open-ended Fund |
| INDX | Index |
| Future | Futures contract |
| Option | Options contract |

Sources: [rqalpha/apis/api_base.py:667-738](), [rqalpha/data/data_proxy.py:288-295]()

## Trading Calendar Functions

The Trading Calendar functions are provided through the TradingDatesMixin class ([rqalpha/data/trading_dates_mixin.py:34-120]()) and accessed via DataProxy or directly through API functions.

### get_trading_dates

The `get_trading_dates` function ([rqalpha/apis/api_base.py:741-786]()) retrieves trading dates within a specified range.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(
    verify_that('start_date').is_valid_date(ignore_none=False),
    verify_that('end_date').is_valid_date(ignore_none=False)
)
def get_trading_dates(start_date, end_date, market='CN'):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| start_date | str/date/datetime | Start date |
| end_date | str/date/datetime | End date |
| market | str | Market: 'CN' (default), 'HK', etc. |

**Return Value**

Returns a pandas DatetimeIndex of trading dates.

**Trading Calendar Types**

```mermaid
graph TD
    TC["Trading Calendars"]
    TC --> CN["CN_STOCK<br/>A-Share Market"]
    TC --> HK["HK_STOCK<br/>Hong Kong Market"]
    TC --> SB["SOUTHBOUND<br/>Southbound Trading"]
    
    CN --> CNDates["A-Share Trading Days"]
    HK --> HKDates["HKEX Trading Days"]
    SB --> SBDates["Stock Connect Trading Days"]
```

Sources: [rqalpha/apis/api_base.py:741-786](), [rqalpha/data/trading_dates_mixin.py:44-51]()

### get_previous_trading_date

The `get_previous_trading_date` function ([rqalpha/apis/api_base.py:789-823]()) retrieves the previous trading date before a given date.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(verify_that('date').is_valid_date(ignore_none=False))
def get_previous_trading_date(date, n=1, market='CN'):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| date | str/date/datetime | Reference date |
| n | int | Number of trading days to go back |
| market | str | Market identifier |

**Return Value**

Returns a pandas Timestamp representing the previous trading date.

Sources: [rqalpha/apis/api_base.py:789-823](), [rqalpha/data/trading_dates_mixin.py:53-60]()

### get_next_trading_date

The `get_next_trading_date` function ([rqalpha/apis/api_base.py:826-860]()) retrieves the next trading date after a given date.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED
)
@apply_rules(verify_that('date').is_valid_date(ignore_none=False))
def get_next_trading_date(date, n=1, market='CN'):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| date | str/date/datetime | Reference date |
| n | int | Number of trading days to go forward |
| market | str | Market identifier |

**Return Value**

Returns a pandas Timestamp representing the next trading date.

Sources: [rqalpha/apis/api_base.py:826-860](), [rqalpha/data/trading_dates_mixin.py:62-69]()

## Corporate Action Functions

### get_dividend

The `get_dividend` function ([rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:703-757]()) retrieves dividend information for a stock.

**Function Signature**

```python
@export_as_api
@apply_rules(
    verify_that("order_book_id").is_valid_instrument(),
    verify_that("start_date").is_valid_date(ignore_none=False),
)
def get_dividend(order_book_id, start_date):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Stock code |
| start_date | str/date/datetime | Start date (must be earlier than current date) |

**Return Value**

Returns a numpy structured array with dividend records containing:

| Field | Description |
|-------|-------------|
| announcement_date | Dividend announcement date (YYYYMMDD) |
| book_closure_date | Record date (YYYYMMDD) |
| dividend_cash_before_tax | Pre-tax dividend amount |
| ex_dividend_date | Ex-dividend date (YYYYMMDD) |
| payable_date | Dividend payment date (YYYYMMDD) |
| round_lot | Minimum dividend unit (e.g., 10 = per 10 shares) |

**Data Flow**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant API as get_dividend
    participant ENV as Environment
    participant DP as DataProxy
    participant DS as BaseDataSource
    
    S->>API: get_dividend(order_book_id, start_date)
    API->>API: Validate start_date < trading_dt
    API->>ENV: Get environment
    ENV-->>API: Environment
    API->>DP: get_dividend(order_book_id)
    DP->>DP: instrument_not_none(order_book_id)
    DP->>DS: get_dividend(instrument)
    DS->>DS: Load from DividendStore
    DS-->>DP: numpy.ndarray
    DP-->>API: numpy.ndarray
    API->>API: Filter by date range [start_date, trading_dt-1]
    API-->>S: Filtered numpy.ndarray
```

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:703-757](), [rqalpha/data/data_proxy.py:74-97](), [rqalpha/interface.py:320-352]()

### get_split

The DataProxy's `get_split` method ([rqalpha/data/data_proxy.py:99-118]()) retrieves stock split information.

**Return Value**

Returns a numpy structured array with split records containing:

| Field | Description |
|-------|-------------|
| ex_date | Ex-split date (YYYYMMDDHHMMSS) |
| split_factor | Split ratio (e.g., 1.5 = 2-for-3 split, 2.0 = 1-for-2 split) |

Sources: [rqalpha/data/data_proxy.py:99-118](), [rqalpha/interface.py:354-384]()

## Stock Information Functions

### is_suspended

The `is_suspended` function ([rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:467-478]()) checks if a stock is suspended from trading.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(EXECUTION_PHASE.ON_INIT,
                                EXECUTION_PHASE.BEFORE_TRADING,
                                EXECUTION_PHASE.OPEN_AUCTION,
                                EXECUTION_PHASE.ON_BAR,
                                EXECUTION_PHASE.ON_TICK,
                                EXECUTION_PHASE.AFTER_TRADING,
                                EXECUTION_PHASE.SCHEDULED)
@apply_rules(verify_that('order_book_id').is_valid_instrument(),
             verify_that('count').is_greater_than(0))
def is_suspended(order_book_id, count=1):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Stock code |
| count | int | Number of days to check (default: 1) |

**Return Value**

- count=1: Returns bool (True if suspended)
- count>1: Returns pandas DataFrame with suspension status for each date

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:467-478](), [rqalpha/data/data_proxy.py:266-272]()

### is_st_stock

The `is_st_stock` function ([rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:490-502]()) checks if a stock is designated as Special Treatment (ST).

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(EXECUTION_PHASE.ON_INIT,
                                EXECUTION_PHASE.BEFORE_TRADING,
                                EXECUTION_PHASE.OPEN_AUCTION,
                                EXECUTION_PHASE.ON_BAR,
                                EXECUTION_PHASE.ON_TICK,
                                EXECUTION_PHASE.AFTER_TRADING,
                                EXECUTION_PHASE.SCHEDULED)
@apply_rules(verify_that('order_book_id').is_valid_instrument())
def is_st_stock(order_book_id, count=1):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| order_book_id | str | Stock code |
| count | int | Number of days to check (default: 1) |

**Return Value**

- count=1: Returns bool (True if ST stock)
- count>1: Returns pandas DataFrame with ST status for each date

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:490-502](), [rqalpha/data/data_proxy.py:274-279]()

### industry

The `industry` function ([rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:516-637]()) retrieves all stocks belonging to a specified industry.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED,
)
@apply_rules(verify_that("code").is_instance_of((str, IndustryCodeItem)))
def industry(code):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| code | str or IndustryCodeItem | Industry code (e.g., 'A01' for agriculture) or industry_code constant |

**Return Value**

Returns a list of order_book_ids belonging to the specified industry.

**Industry Classification**

Uses China's National Bureau of Statistics industry classification system. Examples:
- A01: Agriculture
- B06: Coal mining
- C27: Pharmaceutical manufacturing
- J66: Monetary financial services

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:516-637]()

### sector

The `sector` function ([rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:651-695]()) retrieves all stocks belonging to a specified sector.

**Function Signature**

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,
    EXECUTION_PHASE.BEFORE_TRADING,
    EXECUTION_PHASE.OPEN_AUCTION,
    EXECUTION_PHASE.ON_BAR,
    EXECUTION_PHASE.ON_TICK,
    EXECUTION_PHASE.AFTER_TRADING,
    EXECUTION_PHASE.SCHEDULED,
)
@apply_rules(verify_that("code").is_instance_of((str, SectorCodeItem)))
def sector(code):
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| code | str or SectorCodeItem | Sector name (English/Chinese) or sector_code constant |

**Return Value**

Returns a list of order_book_ids belonging to the specified sector.

**Sector Classification**

Uses MSCI Global Industry Classification Standard (GICS):
- Energy (能源)
- Materials (原材料)
- ConsumerDiscretionary (非必需消费品)
- ConsumerStaples (必需消费品)
- HealthCare (医疗保健)
- Financials (金融)
- InformationTechnology (信息技术)
- TelecommunicationServices (电信服务)
- Utilities (公共服务)
- Industrials (工业)

Sources: [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:651-695]()

## Data Access Patterns

### Caching Strategy

The DataProxy implements LRU caching ([rqalpha/utils/functools.py:lru_cache]()) for frequently accessed data to improve performance:

**Cached Methods**

```mermaid
graph TD
    subgraph "DataProxy Cached Methods"
        PC["_get_prev_close()<br/>Cache size: 10240"]
        PS["_get_prev_settlement()<br/>Cache size: 10240"]
        S["_get_settlement()<br/>Cache size: 10240"]
        GB["get_bar()<br/>Cache size: 512"]
        I["instrument()<br/>Cache size: 2048"]
        IN["instrument_not_none()<br/>Cache size: 2048"]
    end
    
    subgraph "TradingDatesMixin Cached Methods"
        GPT["get_previous_trading_date()<br/>Cache size: 64"]
        GNT["get_next_trading_date()<br/>Cache size: 64"]
        GFT["_get_future_trading_date()<br/>Cache size: 512"]
    end
```

Sources: [rqalpha/data/data_proxy.py:120-148](), [rqalpha/data/trading_dates_mixin.py:53-112]()

### Adjustment Types

Historical bar data can be adjusted for corporate actions:

| Adjustment Type | Description |
|-----------------|-------------|
| 'pre' | Forward adjustment (default) - adjusts historical prices based on current price |
| 'post' | Backward adjustment - adjusts current price based on historical reference |
| 'none' | No adjustment - raw prices |

The adjustment is applied by BaseDataSource when retrieving historical bars ([rqalpha/interface.py:436-484]()).

### Date Handling

The system converts between different date formats:

```mermaid
graph LR
    subgraph "Input Formats"
        STR["String<br/>'2020-01-01'"]
        DT["datetime.date"]
        DTTM["datetime.datetime"]
        TS["pandas.Timestamp"]
    end
    
    subgraph "Internal Format"
        INT["Integer<br/>20200101000000"]
    end
    
    subgraph "Output Formats"
        PDDT["pandas.DatetimeIndex"]
        PDTS["pandas.Timestamp"]
    end
    
    STR --> INT
    DT --> INT
    DTTM --> INT
    TS --> INT
    
    INT --> PDDT
    INT --> PDTS
```

Date conversion functions are in [rqalpha/utils/datetime_func.py:29-99]().

Sources: [rqalpha/utils/datetime_func.py:29-99](), [rqalpha/data/trading_dates_mixin.py:30-31]()

## Common Usage Patterns

### Querying Historical Data in init

```python
def init(context):
    # Query 100 days of historical data for technical analysis
    prices = history_bars('000001.XSHE', 100, '1d', 'close')
    context.ma20 = prices[-20:].mean()
    context.ma60 = prices[-60:].mean()
    
    # Get all tradable stocks
    context.stocks = [i.order_book_id for i in all_instruments('CS')]
```

### Querying Current Snapshot in handle_bar

```python
def handle_bar(context, bar_dict):
    # Get current market snapshot
    snapshot = current_snapshot('000001.XSHE')
    
    # Check price limits
    if snapshot.last >= snapshot.limit_up * 0.99:
        # Near limit up, avoid buying
        return
```

### Using Trading Calendar Functions

```python
def before_trading(context):
    # Get all trading dates in current month
    today = context.now.date()
    month_start = today.replace(day=1)
    month_end = get_next_trading_date(month_start, n=20)
    
    trading_dates = get_trading_dates(month_start, month_end)
    
    # Check if today is first trading day of month
    if trading_dates[0] == today:
        # Monthly rebalancing logic
        pass
```

### Filtering Stocks by Industry

```python
def init(context):
    # Get all pharmaceutical stocks
    pharma_stocks = industry('C27')
    
    # Get all financial sector stocks
    financial_stocks = sector('Financials')
    
    # Filter out ST stocks
    context.universe = [
        stock for stock in pharma_stocks 
        if not is_st_stock(stock)
    ]
```

### Handling Corporate Actions

```python
def before_trading(context):
    # Check for upcoming dividends
    for stock in context.portfolio.positions:
        dividends = get_dividend(stock, start_date='2020-01-01')
        
        if dividends is not None and len(dividends) > 0:
            # Log dividend information
            for div in dividends:
                logger.info(f"{stock}: Ex-date {div['ex_dividend_date']}, "
                          f"Amount {div['dividend_cash_before_tax']}")
```

Sources: [rqalpha/apis/api_base.py:405-523](), [rqalpha/apis/api_base.py:605-738](), [rqalpha/mod/rqalpha_mod_sys_accounts/api/api_stock.py:467-757]()

### Execution Phase Restrictions

Data query functions have execution phase restrictions to ensure data consistency and prevent look-ahead bias:

**Phase Restrictions Table**

| Function | ON_INIT | BEFORE_TRADING | ON_BAR | ON_TICK | AFTER_TRADING | SCHEDULED |
|----------|---------|----------------|--------|---------|---------------|-----------|
| history_bars | ❌ | ✓ | ✓ | ✓ | ✓ | ✓ |
| current_snapshot | ❌ | ❌ | ✓ | ✓ | ❌ | ✓ |
| instruments | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| get_trading_dates | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| is_suspended | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Key restrictions:
- `history_bars` cannot be called in `init` to prevent loading excessive data during initialization
- `current_snapshot` can only be called during trading hours (`ON_BAR`, `ON_TICK`, `SCHEDULED`)

Sources: [rqalpha/apis/api_base.py:386-403](), [rqalpha/apis/api_base.py:552-560]()

## Common Usage Patterns

The Extended Data API functions are commonly used in the following ways:

1. In the `init` function to initialize data and parameters:
   ```python
   def init(context):
       # Get historical price data for analysis
       prices = get_price('000001.XSHE', start_date='2015-01-01', end_date='2015-12-31')
       # Calculate indicators based on historical data
       context.ma50 = prices['close'].mean()
   ```

2. In the `before_trading` function to update market information:
   ```python
   def before_trading(context):
       # Get current index composition
       context.components = index_components('000300.XSHG')
   ```

3. In `scheduled` functions for periodic analysis:
   ```python
   @scheduled_function(date_rule=date_rules.month_start())
   def monthly_analysis(context, bar_dict):
       # Get margin trading information
       margins = get_securities_margin(context.stocks, count=20)
       # Make trading decisions based on margin data
   ```

Sources: [docs/source/intro/examples.rst:18-51](), [docs/source/intro/examples.rst:63-109]()

## Error Handling

The Extended Data API functions include robust error handling for common issues:

1. RQDatac availability check:
   ```python
   class DummyRQDatac:
       def __call__(self, *args, **kwargs):
           raise RuntimeError('rqdatac is not available, extension apis will not function properly')
   ```

2. Date validation:
   ```python
   if end_date < start_date:
       raise RQInvalidArgument('in get_price, start_date {} > end_date {}'.format(start_date, end_date))
   ```

3. Parameter validation using the `apply_rules` decorator:
   ```python
   @apply_rules(verify_that('count').is_instance_of(int).is_greater_than(0))
   ```

Sources: [rqalpha/apis/api_rqdatac.py:38-53](), [rqalpha/apis/api_rqdatac.py:410-413](), [rqalpha/apis/api_rqdatac.py:669-670]()

## Summary

The Extended Data API expands RQAlpha's capabilities by providing access to a wide range of financial and market data. These functions require the RQDatac service to be installed and configured properly. By understanding the API structure, function usage patterns, and return value types, users can effectively leverage these functions to enhance their trading strategies with rich data insights.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/data/base_data_source/data_source.py](rqalpha/data/base_data_source/data_source.py)
- [rqalpha/data/base_data_source/storages.py](rqalpha/data/base_data_source/storages.py)
- [rqalpha/data/bundle.py](rqalpha/data/bundle.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/model/instrument.py](rqalpha/model/instrument.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [setup.cfg](setup.cfg)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

This document describes RQAlpha's data management architecture, covering how market data is acquired, stored, and accessed during strategy execution. It explains the bundle system, data source abstraction layer, and caching mechanisms that enable efficient backtesting and simulation.

For detailed information on specific subsystems:
- Bundle generation and update processes: see [Data Bundle System](#6.1)
- Data access patterns and caching strategies: see [Data Proxy & Access](#6.2)
- Trading calendar utilities: see [Trading Calendar System](#6.3)

## Architecture Overview

RQAlpha's data management system follows a layered architecture that separates data acquisition, storage, and access:

```mermaid
graph TB
    subgraph "Data Acquisition"
        RQDatac[RQDatac API]
        BundleGen["bundle.py<br/>Bundle Generation"]
        CLI["CLI Commands<br/>download-bundle<br/>update-bundle"]
    end
    
    subgraph "Storage Layer"
        Bundle[("~/.rqalpha/bundle/<br/>HDF5 & Pickle Files")]
        InstrumentsPk["instruments.pk"]
        StocksH5["stocks.h5"]
        FuturesH5["futures.h5"]
        DividendsH5["dividends.h5"]
        TradingDatesNpy["trading_dates.npy"]
    end
    
    subgraph "Data Source Layer"
        Storages["storages.py<br/>DayBarStore<br/>DividendStore<br/>InstrumentStore"]
        BaseDataSource["data_source.py<br/>BaseDataSource"]
        Cache["LRU Caches<br/>_all_day_bars_of<br/>_filtered_day_bars"]
    end
    
    subgraph "Access Layer"
        DataProxy["data_proxy.py<br/>DataProxy"]
        TradingDatesMixin["trading_dates_mixin.py<br/>TradingDatesMixin"]
    end
    
    subgraph "Consumer Layer"
        Strategy["User Strategy<br/>history_bars()<br/>instruments()"]
        Environment["Environment<br/>Global State"]
    end
    
    CLI --> BundleGen
    RQDatac --> BundleGen
    BundleGen --> Bundle
    
    Bundle --> InstrumentsPk
    Bundle --> StocksH5
    Bundle --> FuturesH5
    Bundle --> DividendsH5
    Bundle --> TradingDatesNpy
    
    InstrumentsPk --> Storages
    StocksH5 --> Storages
    FuturesH5 --> Storages
    DividendsH5 --> Storages
    TradingDatesNpy --> Storages
    
    Storages --> BaseDataSource
    BaseDataSource --> Cache
    Cache --> DataProxy
    TradingDatesMixin --> DataProxy
    
    DataProxy --> Strategy
    DataProxy --> Environment
    
    style Bundle fill:#f9f9f9
    style BaseDataSource fill:#e1f5ff
    style DataProxy fill:#ffe1f5
```

**Diagram: Data Management Architecture Layers**

Sources: [rqalpha/data/bundle.py:1-635](), [rqalpha/data/data_proxy.py:1-349](), [rqalpha/data/base_data_source/data_source.py:1-600](), [rqalpha/data/base_data_source/storages.py:1-313]()

## Data Flow Pipeline

The following diagram illustrates how data flows from acquisition to strategy consumption:

```mermaid
graph LR
    subgraph "Acquisition Phase"
        A1["rqdatac.all_instruments()"]
        A2["rqdatac.get_price()"]
        A3["rqdatac.get_dividend()"]
    end
    
    subgraph "Generation Phase"
        B1["GenerateDayBarTask"]
        B2["GenerateDividendBundle"]
        B3["gen_instruments()"]
        B4["gen_trading_dates()"]
    end
    
    subgraph "Storage Phase"
        C1["h5py.File.create_dataset()"]
        C2["pickle.dump()"]
        C3["np.save()"]
    end
    
    subgraph "Load Phase"
        D1["DayBarStore.get_bars()"]
        D2["DividendStore.get_dividend()"]
        D3["load_instruments_from_pkl()"]
        D4["ExchangeTradingCalendarStore"]
    end
    
    subgraph "Cache Phase"
        E1["@lru_cache<br/>_all_day_bars_of()"]
        E2["@lru_cache<br/>_filtered_day_bars()"]
    end
    
    subgraph "Access Phase"
        F1["DataProxy.history_bars()"]
        F2["DataProxy.instruments()"]
        F3["DataProxy.get_dividend()"]
    end
    
    A1 --> B3
    A2 --> B1
    A3 --> B2
    
    B1 --> C1
    B2 --> C1
    B3 --> C2
    B4 --> C3
    
    C1 --> D1
    C1 --> D2
    C2 --> D3
    C3 --> D4
    
    D1 --> E1
    E1 --> E2
    
    E1 --> F1
    D3 --> F2
    D2 --> F3
```

**Diagram: Data Flow from Acquisition to Access**

Sources: [rqalpha/data/bundle.py:43-519](), [rqalpha/data/base_data_source/storages.py:199-313](), [rqalpha/data/base_data_source/data_source.py:217-367]()

## Data Source Abstraction

The `AbstractDataSource` interface defines the contract for data providers, allowing custom implementations while maintaining compatibility:

```mermaid
classDiagram
    class AbstractDataSource {
        <<interface>>
        +get_instruments(id_or_syms, types) Iterable~Instrument~
        +get_trading_calendars() Dict
        +get_dividend(instrument) ndarray
        +get_split(instrument) ndarray
        +get_bar(instrument, dt, frequency) ndarray
        +history_bars(instrument, bar_count, frequency, fields, dt) ndarray
        +history_ticks(instrument, count, dt) List~TickObject~
        +current_snapshot(instrument, frequency, dt) TickObject
        +is_suspended(order_book_id, dates) List~bool~
        +is_st_stock(order_book_id, dates) List~bool~
    }
    
    class BaseDataSource {
        -_id_instrument_map: Dict
        -_sym_instrument_map: Dict
        -_grouped_instruments: DefaultDict
        -_day_bar_stores: Dict
        -_dividend_stores: Dict
        -_calendar_stores: Dict
        +register_day_bar_store(type, store, market)
        +register_instruments(instruments)
        +register_dividend_store(type, store, market)
        +register_calendar_store(type, store)
        +get_dividend(instrument) ndarray
        +history_bars(...) ndarray
        +get_bar(instrument, dt, frequency) ndarray
    }
    
    class DayBarStore {
        -_path: str
        +get_bars(order_book_id) ndarray
        +get_date_range(order_book_id) Tuple
    }
    
    class DividendStore {
        -_path: str
        +get_dividend(order_book_id) ndarray
    }
    
    class ExchangeTradingCalendarStore {
        -_f: str
        +get_trading_calendar() DatetimeIndex
    }
    
    AbstractDataSource <|.. BaseDataSource
    BaseDataSource --> DayBarStore: uses
    BaseDataSource --> DividendStore: uses
    BaseDataSource --> ExchangeTradingCalendarStore: uses
```

**Diagram: Data Source Class Hierarchy**

Sources: [rqalpha/interface.py:286-584](), [rqalpha/data/base_data_source/data_source.py:88-367](), [rqalpha/data/base_data_source/storages.py:57-313]()

## Storage Layer Implementation

RQAlpha uses specialized storage classes for different data types:

| Storage Class | File Format | Data Type | Key Methods |
|---------------|-------------|-----------|-------------|
| `DayBarStore` | HDF5 (.h5) | Daily bars (OHLCV) | `get_bars(order_book_id)` |
| `FutureDayBarStore` | HDF5 (.h5) | Futures bars + open_interest | `get_bars(order_book_id)` |
| `DividendStore` | HDF5 (.h5) | Dividend records | `get_dividend(order_book_id)` |
| `SimpleFactorStore` | HDF5 (.h5) | Split factors, ex-cum factors | `get_factors(order_book_id)` |
| `YieldCurveStore` | HDF5 (.h5) | Treasury yield curves | `get_yield_curve(start, end, tenor)` |
| `InstrumentStore` | Pickle (.pk) | Instrument metadata | `load_instruments_from_pkl()` |
| `ExchangeTradingCalendarStore` | NumPy (.npy) | Trading dates | `get_trading_calendar()` |
| `DateSet` | HDF5 (.h5) | Suspended/ST days | `contains(order_book_id, dates)` |
| `FutureInfoStore` | JSON (.json) | Futures contract params | `get_future_info(obid, symbol)` |
| `ShareTransformationStore` | JSON (.json) | Stock transformations | `get_share_transformation(obid)` |

Sources: [rqalpha/data/base_data_source/storages.py:199-313]()

## BaseDataSource Registration Pattern

`BaseDataSource` uses a registration pattern to associate instrument types with their storage implementations:

```mermaid
graph TB
    subgraph "BaseDataSource.__init__()"
        Init["Load Configuration"]
        Init --> RegInst["register_instruments()"]
        Init --> RegDayBar["register_day_bar_store()"]
        Init --> RegDiv["register_dividend_store()"]
        Init --> RegCal["register_calendar_store()"]
    end
    
    subgraph "Registration Dictionaries"
        InstMap["_id_instrument_map<br/>_sym_instrument_map<br/>_grouped_instruments"]
        DayBarMap["_day_bar_stores<br/>(INSTRUMENT_TYPE, MARKET) -> Store"]
        DivMap["_dividend_stores<br/>(INSTRUMENT_TYPE, MARKET) -> Store"]
        CalMap["_calendar_stores<br/>TRADING_CALENDAR_TYPE -> Store"]
    end
    
    subgraph "Default Registrations"
        D1["CS -> DayBarStore(stocks.h5)"]
        D2["INDX -> DayBarStore(indexes.h5)"]
        D3["FUTURE -> FutureDayBarStore(futures.h5)"]
        D4["ETF/LOF/REITs -> DayBarStore(funds.h5)"]
        D5["CS/ETF/LOF -> DividendStore(dividends.h5)"]
        D6["CN_STOCK -> ExchangeTradingCalendarStore"]
    end
    
    RegInst --> InstMap
    RegDayBar --> DayBarMap
    RegDiv --> DivMap
    RegCal --> CalMap
    
    DayBarMap --> D1
    DayBarMap --> D2
    DayBarMap --> D3
    DayBarMap --> D4
    DivMap --> D5
    CalMap --> D6
```

**Diagram: BaseDataSource Registration Mechanism**

Sources: [rqalpha/data/base_data_source/data_source.py:94-148]()

## Caching Strategy

`BaseDataSource` employs LRU caching to optimize repeated data access:

```python
# Core caching methods in BaseDataSource
@lru_cache(None)
def _all_day_bars_of(self, instrument):
    """Cache all bars for an instrument (no size limit)"""
    return self._day_bar_stores[instrument.type, instrument.market].get_bars(instrument.order_book_id)

@lru_cache(None)
def _filtered_day_bars(self, instrument):
    """Cache filtered bars (volume > 0) for an instrument"""
    bars = self._all_day_bars_of(instrument)
    return bars[bars['volume'] > 0]

@lru_cache(2048)
def get_dividend(self, instrument):
    """Cache dividend data (max 2048 instruments)"""
    dividend_store = self._dividend_stores[instrument.type, instrument.market]
    return dividend_store.get_dividend(instrument.order_book_id)
```

**Cache Hierarchy:**

```mermaid
graph TB
    Strategy["Strategy calls<br/>history_bars()"]
    
    DP["DataProxy.history_bars()"]
    
    BDS["BaseDataSource.history_bars()"]
    
    Cache1["@lru_cache(None)<br/>_all_day_bars_of()"]
    Cache2["@lru_cache(None)<br/>_filtered_day_bars()"]
    
    Store["DayBarStore.get_bars()"]
    
    H5["HDF5 File I/O"]
    
    Strategy --> DP
    DP --> BDS
    BDS --> Cache1
    BDS --> Cache2
    Cache1 --> Store
    Cache2 --> Cache1
    Store --> H5
    
    Cache1 -."|Unlimited size<br/>Never evicted".-> Cache1
    Cache2 -."|Unlimited size<br/>Never evicted".-> Cache2
```

**Diagram: Data Access Caching Hierarchy**

Sources: [rqalpha/data/base_data_source/data_source.py:217-367]()

## DataProxy Facade

`DataProxy` provides a simplified interface for strategy code, delegating to `BaseDataSource` and adding convenience methods:

```mermaid
graph LR
    subgraph "Strategy APIs"
        S1["history_bars()"]
        S2["instruments()"]
        S3["get_dividend()"]
        S4["is_suspended()"]
        S5["get_bar()"]
    end
    
    subgraph "DataProxy Methods"
        DP1["DataProxy.history_bars()"]
        DP2["DataProxy.instruments()"]
        DP3["DataProxy.get_dividend()"]
        DP4["DataProxy.is_suspended()"]
        DP5["DataProxy.get_bar()"]
    end
    
    subgraph "BaseDataSource Methods"
        BDS1["BaseDataSource.history_bars()"]
        BDS2["BaseDataSource.get_instruments()"]
        BDS3["BaseDataSource.get_dividend()"]
        BDS4["BaseDataSource.is_suspended()"]
        BDS5["BaseDataSource.get_bar()"]
    end
    
    subgraph "Additional Processing"
        A1["Adjustment<br/>(adjust_type='pre')"]
        A2["Instrument lookup<br/>(order_book_id)"]
        A3["Date conversion"]
    end
    
    S1 --> DP1
    S2 --> DP2
    S3 --> DP3
    S4 --> DP4
    S5 --> DP5
    
    DP1 --> A1
    DP1 --> A2
    A1 --> BDS1
    A2 --> BDS2
    
    DP2 --> BDS2
    DP3 --> A2
    A2 --> BDS3
    DP4 --> A3
    A3 --> BDS4
    DP5 --> BDS5
```

**Diagram: DataProxy Method Delegation**

Sources: [rqalpha/data/data_proxy.py:40-349]()

## Data Adjustment

RQAlpha supports three adjustment types for historical bars:

| Adjustment Type | Description | Use Case |
|-----------------|-------------|----------|
| `'pre'` | Forward adjustment from `adjust_orig` date | Standard backtesting (default) |
| `'post'` | Backward adjustment from current date | Comparing with real historical prices |
| `'none'` | No adjustment applied | Futures, indices, raw price analysis |

The adjustment logic uses ex-cumulative factors stored in `ex_cum_factor.h5`:

```python
# Adjustment process
def adjust_bars(bars, ex_cum_factor, fields, adjust_type, adjust_orig):
    """
    Apply adjustment factors to historical bars
    
    bars: numpy structured array of bar data
    ex_cum_factor: cumulative adjustment factors from BaseDataSource.get_ex_cum_factor()
    fields: fields to adjust (e.g., 'open', 'close', 'high', 'low')
    adjust_type: 'pre', 'post', or 'none'
    adjust_orig: datetime for forward adjustment origin
    """
```

Sources: [rqalpha/data/base_data_source/adjust.py](), [rqalpha/data/base_data_source/data_source.py:270-367]()

## Data Types and Formats

### Bar Data Structure

```python
# Default DTYPE for daily bars (stocks, ETF, LOF, indices)
DEFAULT_DTYPE = np.dtype([
    ('datetime', np.uint64),      # Format: YYYYMMDDHHMMSS
    ('open', np.float64),
    ('close', np.float64),
    ('high', np.float64),
    ('low', np.float64),
    ('volume', np.float64),
])

# Futures bar DTYPE (extends DEFAULT_DTYPE)
FUTURE_DTYPE = np.dtype([
    ('datetime', np.uint64),
    ('open', np.float64),
    ('close', np.float64),
    ('high', np.float64),
    ('low', np.float64),
    ('volume', np.float64),
    ('open_interest', np.float64),  # Additional field for futures
])
```

Sources: [rqalpha/data/base_data_source/storages.py:199-232]()

### Dividend Data Structure

```python
# Dividend DTYPE
DIVIDEND_DTYPE = [
    ('book_closure_date', '<i8'),        # 股权登记日 YYYYMMDD
    ('announcement_date', '<i8'),        # 公告日 YYYYMMDD  
    ('dividend_cash_before_tax', '<f8'), # 税前现金分红
    ('ex_dividend_date', '<i8'),         # 除权除息日 YYYYMMDD
    ('payable_date', '<i8'),             # 派息日 YYYYMMDD
    ('round_lot', '<f8'),                # 分红单位 (每N股派发)
]
```

Sources: [rqalpha/interface.py:320-351](), [rqalpha/data/bundle.py:84-111]()

### Instrument Metadata

Instruments are stored as pickled dictionaries with the following key fields:

| Field | Description | Example |
|-------|-------------|---------|
| `order_book_id` | Unique identifier | "000001.XSHE" |
| `symbol` | Display name | "平安银行" |
| `type` | Instrument type | "CS", "Future", "ETF" |
| `listed_date` | Listing date | datetime(2016, 1, 4) |
| `de_listed_date` | Delisting date | datetime(2999, 12, 31) |
| `exchange` | Exchange code | "XSHE", "XSHG", "CFFEX" |
| `contract_multiplier` | Futures multiplier | 300.0 |
| `underlying_symbol` | Futures underlying | "IF" |
| `market_tplus` | T+N settlement | 1 |

Sources: [rqalpha/model/instrument.py:36-494](), [rqalpha/data/bundle.py:43-48]()

## Trading Calendar Management

The `TradingDatesMixin` provides calendar operations for `DataProxy`:

```mermaid
graph TB
    subgraph "TradingDatesMixin Methods"
        M1["get_trading_calendar(type)"]
        M2["get_trading_dates(start, end, type)"]
        M3["get_previous_trading_date(date, n, type)"]
        M4["get_next_trading_date(date, n, type)"]
        M5["is_trading_date(date, type)"]
        M6["count_trading_dates(start, end, type)"]
        M7["get_future_trading_date(dt)"]
    end
    
    subgraph "Calendar Storage"
        Store["ExchangeTradingCalendarStore"]
        NPY["trading_dates.npy"]
    end
    
    subgraph "Cache"
        Cache1["@lru_cache(64)<br/>get_previous_trading_date()"]
        Cache2["@lru_cache(64)<br/>get_next_trading_date()"]
        Cache3["@lru_cache(512)<br/>_get_future_trading_date()"]
    end
    
    M1 --> Store
    Store --> NPY
    
    M3 --> Cache1
    M4 --> Cache2
    M7 --> Cache3
    
    Cache1 --> M1
    Cache2 --> M1
    Cache3 --> M1
```

**Diagram: Trading Calendar Access Pattern**

Sources: [rqalpha/data/trading_dates_mixin.py:34-120]()

### Calendar Types

RQAlpha supports multiple trading calendar types:

```python
class TRADING_CALENDAR_TYPE:
    CN_STOCK = "CN_STOCK"           # China A-share market
    HK_STOCK = "HK_STOCK"           # Hong Kong stock market  
    SOUTHBOUND = "SOUTHBOUND"       # Southbound trading calendar
```

Each calendar type can be registered independently with its own trading dates array.

Sources: [rqalpha/const.py](), [rqalpha/data/trading_dates_mixin.py:39-42]()

## Automatic Update Bundle

For real-time data updates during strategy execution, RQAlpha provides `AutomaticUpdateBundle`:

```mermaid
sequenceDiagram
    participant Strategy
    participant AutoBundle as AutomaticUpdateBundle
    participant Lock as FileLock
    participant H5 as HDF5 File
    participant RQDatac
    
    Strategy->>AutoBundle: get_data(instrument, dt)
    AutoBundle->>AutoBundle: Check if instrument in updated list
    
    alt Not Yet Updated
        AutoBundle->>Lock: acquire(file.lock)
        AutoBundle->>H5: Check last_date in file
        
        alt Data is Stale
            AutoBundle->>RQDatac: fetch new data via API
            RQDatac-->>AutoBundle: return DataFrame
            AutoBundle->>H5: append new data
        end
        
        AutoBundle->>Lock: release()
        AutoBundle->>AutoBundle: Mark as updated
    end
    
    AutoBundle->>H5: Read data for (instrument, dt)
    AutoBundle-->>Strategy: Return ndarray
```

**Diagram: Automatic Update Bundle Flow**

The `AutomaticUpdateBundle` class automatically updates missing data during strategy execution:

```python
class AutomaticUpdateBundle:
    def __init__(self, path, filename, api, fields, end_date, start_date=START_DATE):
        """
        path: Directory to store the bundle
        filename: HDF5 filename (e.g., "open_auction_volume.h5")
        api: Callable to fetch data (e.g., rqdatac.get_open_auction_info)
        fields: List of fields to fetch
        end_date: End date for data range
        """
    
    def get_data(self, instrument, dt):
        """
        Get data for instrument at date dt, auto-updating if missing
        Returns: numpy.ndarray or None
        """
    
    @lru_cache(128)
    def _get_data_all_time(self, instrument):
        """Cached access to all historical data for instrument"""
    
    def _auto_update_task(self, instrument):
        """Update bundle with missing data using FileLock for concurrency"""
```

Sources: [rqalpha/data/bundle.py:537-635]()

## Bundle Generation Pipeline

The bundle generation process uses parallel task execution:

```mermaid
graph TB
    subgraph "CLI Command"
        CMD["rqalpha download-bundle<br/>rqalpha update-bundle"]
    end
    
    subgraph "Task Gathering"
        Gather["gather_tasks()"]
        T1["GenerateDayBarTask (stocks)"]
        T2["GenerateDayBarTask (indexes)"]
        T3["GenerateDayBarTask (futures)"]
        T4["GenerateDayBarTask (funds)"]
        T5["GenerateFileTask (instruments)"]
        T6["GenerateFileTask (trading_dates)"]
        T7["GenerateFileTask (GenerateDividendBundle)"]
        T8["GenerateFileTask (GenerateSplitBundle)"]
        T9["GenerateFileTask (GenerateExFactorBundle)"]
    end
    
    subgraph "Parallel Execution"
        Pool["ProgressedProcessPoolExecutor"]
        Worker1["Process 1"]
        Worker2["Process 2"]
        Worker3["Process N"]
    end
    
    subgraph "Data Sources"
        RQ1["rqdatac.get_price()"]
        RQ2["rqdatac.all_instruments()"]
        RQ3["rqdatac.get_dividend()"]
        RQ4["rqdatac.get_split()"]
        RQ5["rqdatac.get_ex_factor()"]
    end
    
    CMD --> Gather
    
    Gather --> T1
    Gather --> T2
    Gather --> T3
    Gather --> T4
    Gather --> T5
    Gather --> T6
    Gather --> T7
    Gather --> T8
    Gather --> T9
    
    T1 --> Pool
    T2 --> Pool
    T3 --> Pool
    T4 --> Pool
    T5 --> Pool
    T6 --> Pool
    T7 --> Pool
    T8 --> Pool
    T9 --> Pool
    
    Pool --> Worker1
    Pool --> Worker2
    Pool --> Worker3
    
    Worker1 --> RQ1
    Worker2 --> RQ2
    Worker3 --> RQ3
    Worker1 --> RQ4
    Worker2 --> RQ5
```

**Diagram: Bundle Generation Task Execution**

Sources: [rqalpha/data/bundle.py:489-534]()

## Key Classes and Methods Reference

### BaseDataSource
- **Location:** [rqalpha/data/base_data_source/data_source.py:88-420]()
- **Key Methods:**
  - `register_day_bar_store(instrument_type, store, market)` - Register bar data storage
  - `register_instruments(instruments)` - Register instrument metadata
  - `history_bars(instrument, bar_count, frequency, fields, dt, ...)` - Fetch historical bars
  - `get_bar(instrument, dt, frequency)` - Get single bar
  - `get_dividend(instrument)` - Get dividend history

### DataProxy
- **Location:** [rqalpha/data/data_proxy.py:40-349]()
- **Key Methods:**
  - `history_bars(order_book_id, bar_count, frequency, field, dt, ...)` - Strategy-facing bar access
  - `instruments(sym_or_ids)` - Get instrument(s) by ID or symbol
  - `get_dividend(order_book_id)` - Get dividend data
  - `is_suspended(order_book_id, dt, count)` - Check suspension status
  - `get_bar(order_book_id, dt, frequency)` - Get bar wrapped in BarObject

### Storage Classes
- **DayBarStore:** [rqalpha/data/base_data_source/storages.py:199-228]()
- **DividendStore:** [rqalpha/data/base_data_source/storages.py:234-244]()
- **ExchangeTradingCalendarStore:** [rqalpha/data/base_data_source/storages.py:57-64]()
- **FutureInfoStore:** [rqalpha/data/base_data_source/storages.py:66-126]()

### Bundle Generation
- **GenerateDayBarTask:** [rqalpha/data/bundle.py:370-398]()
- **GenerateDividendBundle:** [rqalpha/data/bundle.py:84-111]()
- **UpdateDayBarTask:** [rqalpha/data/bundle.py:400-473]()
- **update_bundle():** [rqalpha/data/bundle.py:532-534]()

### TradingDatesMixin
- **Location:** [rqalpha/data/trading_dates_mixin.py:34-120]()
- **Key Methods:**
  - `get_trading_calendar(trading_calendar_type)` - Get DatetimeIndex of trading dates
  - `get_previous_trading_date(date, n, type)` - Navigate trading calendar backwards
  - `get_next_trading_date(date, n, type)` - Navigate trading calendar forwards
  - `is_trading_date(date, type)` - Check if date is trading day

Sources: [rqalpha/data/bundle.py:1-635](), [rqalpha/data/data_proxy.py:1-349](), [rqalpha/data/base_data_source/data_source.py:1-600](), [rqalpha/data/base_data_source/storages.py:1-313](), [rqalpha/data/trading_dates_mixin.py:1-120]()

---

# Page: Data Bundle System

# Data Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/data/base_data_source/data_source.py](rqalpha/data/base_data_source/data_source.py)
- [rqalpha/data/base_data_source/storages.py](rqalpha/data/base_data_source/storages.py)
- [rqalpha/data/bundle.py](rqalpha/data/bundle.py)
- [rqalpha/model/instrument.py](rqalpha/model/instrument.py)
- [setup.cfg](setup.cfg)

</details>



The RQAlpha Data Bundle System manages the historical market data required for backtesting and strategy execution. It provides mechanisms for creating, downloading, updating, and accessing structured financial data in an efficient manner. This document covers the core concepts and components of the data bundle system, as well as how to manage and access data through it.

For information about how data is accessed through the API during strategy execution, see [Data Proxy Interface](#4.2).

## Overview

The Data Bundle System serves as the storage and management infrastructure for historical financial data in RQAlpha. It creates standardized data packages (bundles) containing various types of financial data such as price bars, instruments information, dividends, and fundamental data. The system handles data format conversions, persistence, and efficient retrieval for strategy backtesting.

```mermaid
flowchart TB
    subgraph "External Data Sources"
        RQDatac["RQData Client"]
        MonthlyBundle["Monthly Pre-built Bundles"]
    end

    subgraph "Data Bundle System"
        BundleCmd["Bundle CLI Commands"]
        BundleCore["Bundle Core Functions"]
        LocalStorage["Local Bundle Storage"]
    end

    subgraph "RQAlpha Backtesting System"
        DataProxy["DataProxy"]
        Strategy["User Strategy"]
        Executor["Execution System"]
    end

    RQDatac --> |"create/update"| BundleCore
    MonthlyBundle --> |"download"| BundleCmd
    BundleCmd --> BundleCore
    BundleCore --> LocalStorage
    LocalStorage --> DataProxy
    DataProxy --> Strategy
    Strategy --> Executor
```

Sources: [rqalpha/data/bundle.py:1-570](), [rqalpha/cmds/bundle.py:1-204]()

## Bundle Structure and Components

The data bundle consists of multiple files, each storing specific types of financial data. These files are organized in a directory (default: `~/.rqalpha/bundle/`) and use various storage formats (HDF5, JSON, pickle, numpy array) for different data types.

### Bundle File Structure

| File | Format | Description |
|------|--------|-------------|
| `instruments.pk` | Pickle | All instrument definitions |
| `trading_dates.npy` | NumPy | Trading calendar dates |
| `yield_curve.h5` | HDF5 | Interest rate yield curves |
| `st_stock_days.h5` | HDF5 | Days when stocks have ST status |
| `suspended_days.h5` | HDF5 | Days when trading was suspended |
| `dividends.h5` | HDF5 | Dividend payment information |
| `split_factor.h5` | HDF5 | Stock split factors |
| `ex_cum_factor.h5` | HDF5 | Cumulative ex-dividend factors |
| `share_transformation.json` | JSON | Share transformation records |
| `future_info.json` | JSON | Futures contract specifications |
| `stocks.h5` | HDF5 | Daily bar data for stocks |
| `indexes.h5` | HDF5 | Daily bar data for indices |
| `futures.h5` | HDF5 | Daily bar data for futures |
| `funds.h5` | HDF5 | Daily bar data for funds |

```mermaid
flowchart TB
    subgraph "Data Bundle Hierarchy"
        Bundle["Bundle Directory"]
        
        Bundle --> MetaFiles["Metadata Files"]
        Bundle --> BarFiles["Bar Data Files"]
        
        subgraph "MetaFiles"
            Instruments["instruments.pk"]
            TradingDates["trading_dates.npy"]
            YieldCurve["yield_curve.h5"]
            STDays["st_stock_days.h5"]
            SuspendedDays["suspended_days.h5"] 
            Dividends["dividends.h5"]
            SplitFactor["split_factor.h5"]
            ExCumFactor["ex_cum_factor.h5"]
            ShareTransformation["share_transformation.json"]
            FutureInfo["future_info.json"]
        end
        
        subgraph "BarFiles"
            Stocks["stocks.h5"]
            Indexes["indexes.h5"]
            Futures["futures.h5"]
            Funds["funds.h5"]
        end
    end
```

Sources: [rqalpha/data/base_data_source/data_source.py:67-130](), [rqalpha/data/bundle.py:39-146]()

## Bundle Data Generation

The bundle system generates different types of data for various financial instruments. Each data type has its own generation function that fetches data from RQData service and processes it into the appropriate format for storage.

### Data Generation Functions

```mermaid
flowchart TB
    subgraph "Bundle Generation Functions"
        genInstruments["gen_instruments()"]
        genYieldCurve["gen_yield_curve()"]
        genTradingDates["gen_trading_dates()"]
        genSTDays["gen_st_days()"]
        genSuspendedDays["gen_suspended_days()"]
        genDividends["gen_dividends()"]
        genSplits["gen_splits()"]
        genExFactor["gen_ex_factor()"]
        genShareTransformation["gen_share_transformation()"]
        genFutureInfo["gen_future_info()"]
        genDayBars["DayBarTask Classes"]
    end

    subgraph "Data Sources"
        RQDataAPI["RQData API"]
    end

    subgraph "Storage"
        HDF5["HDF5 Files"]
        JSON["JSON Files"]
        Pickle["Pickle Files"]
        NPY["Numpy Files"]
    end

    RQDataAPI --> genInstruments
    RQDataAPI --> genYieldCurve
    RQDataAPI --> genTradingDates
    RQDataAPI --> genSTDays
    RQDataAPI --> genSuspendedDays
    RQDataAPI --> genDividends
    RQDataAPI --> genSplits
    RQDataAPI --> genExFactor
    RQDataAPI --> genShareTransformation
    RQDataAPI --> genFutureInfo
    RQDataAPI --> genDayBars

    genInstruments --> Pickle
    genYieldCurve --> HDF5
    genTradingDates --> NPY
    genSTDays --> HDF5
    genSuspendedDays --> HDF5
    genDividends --> HDF5
    genSplits --> HDF5
    genExFactor --> HDF5
    genShareTransformation --> JSON
    genFutureInfo --> JSON
    genDayBars --> HDF5
```

Sources: [rqalpha/data/bundle.py:43-146](), [rqalpha/data/bundle.py:282-419]()

## Bundle Management

RQAlpha provides several CLI commands for managing data bundles through the `rqalpha` command-line tool.

### Command-Line Bundle Management

| Command | Description |
|---------|-------------|
| `rqalpha create-bundle` | Creates a new data bundle using RQData service |
| `rqalpha update-bundle` | Updates an existing bundle with latest data |
| `rqalpha download-bundle` | Downloads a pre-built monthly bundle |
| `rqalpha check-bundle` | Checks bundle integrity |

```mermaid
sequenceDiagram
    participant User
    participant CLI as Bundle CLI
    participant Core as Bundle Core
    participant RQData
    participant Storage

    alt Create Bundle
        User->>CLI: rqalpha create-bundle
        CLI->>RQData: Initialize connection
        CLI->>Core: Call update_bundle() with create=True
        Core->>RQData: Fetch all data
        Core->>Storage: Write all files
        Storage->>User: Complete notification
    else Update Bundle
        User->>CLI: rqalpha update-bundle
        CLI->>RQData: Initialize connection
        CLI->>Core: Call update_bundle() with create=False
        Core->>RQData: Fetch new data
        Core->>Storage: Update existing files
        Storage->>User: Complete notification
    else Download Bundle
        User->>CLI: rqalpha download-bundle
        CLI->>+CLI: Get latest bundle URL
        CLI->>+Storage: Download bundle
        Storage->>+Storage: Extract bundle
        Storage->>User: Complete notification
    else Check Bundle
        User->>CLI: rqalpha check-bundle
        CLI->>Storage: Verify file integrity
        Storage->>User: Status report
    end
```

Sources: [rqalpha/cmds/bundle.py:35-204]()

## Bundle Update Process

The bundle update process fetches data from RQData and updates local files using parallel processing for improved performance.

```mermaid
flowchart TB
    subgraph "update_bundle Function"
        Init["Initialize environment"]
        DefineArgs["Define day bar arguments"]
        ProcessPool["Create process pool"]
        GenFiles["Submit file generation tasks"]
        GenBars["Submit bar data tasks"]
        Wait["Wait for completion"]
    end

    subgraph "Parallel Processing"
        Workers["Worker Processes"]
        ProgressBar["Progress Tracking"]
    end

    subgraph "Data Generation"
        FileGenerators["File generator functions"]
        BarGenerators["Bar data generators"]
    end

    Init --> DefineArgs
    DefineArgs --> ProcessPool
    ProcessPool --> GenFiles
    GenFiles --> GenBars
    GenFiles --> Workers
    GenBars --> Workers
    Workers --> FileGenerators
    Workers --> BarGenerators
    Workers --> ProgressBar
    ProgressBar --> Wait
```

Sources: [rqalpha/data/bundle.py:435-468](), [rqalpha/utils/concurrent.py:1-112]()

## Automatic Update Mechanism

The `AutomaticUpdateBundle` class provides functionality to automatically update specific data during strategy execution, optimizing for on-demand data access.

```mermaid
classDiagram
    class AutomaticUpdateBundle {
        -_file: str
        -_api: Callable
        -_fields: List[str]
        -_start_date: date
        -_end_date: date
        -_file_lock: FileLock
        +get_data(instrument, dt)
        -_get_data_all_time(instrument)
        -_auto_update_task(instrument)
        -_get_array(instrument, start_date)
    }

    class FileLock {
        +acquire()
        +release()
    }

    class H5File {
        +create_dataset()
        +close()
    }

    AutomaticUpdateBundle --> FileLock : uses
    AutomaticUpdateBundle --> H5File : reads/writes
```

Sources: [rqalpha/data/bundle.py:471-569]()

## Data Access Through BaseDataSource

The `BaseDataSource` class provides the interface for accessing bundle data during strategy execution. It initializes various data stores and implements methods for retrieval.

```mermaid
classDiagram
    class BaseDataSource {
        -_day_bars: Dict
        -_instruments_stores: Dict
        -_dividends: Dict
        -_calendar_providers: Dict
        -_yield_curve: YieldCurveStore
        -_split_factors: Dict
        -_ex_cum_factor: SimpleFactorStore
        -_share_transformation: ShareTransformationStore
        -_suspend_days: List
        -_st_stock_days: DateSet
        +register_instruments_store()
        +get_dividend()
        +history_bars()
        +get_bar()
        +is_suspended()
        +is_st_stock()
    }

    class AbstractDataSource {
        <<interface>>
    }

    class DayBarStore {
        +get_bars()
        +get_date_range()
    }

    class InstrumentStore {
        +get_instruments()
    }

    class DividendStore {
        +get_dividend()
    }

    BaseDataSource --|> AbstractDataSource : implements
    BaseDataSource --> DayBarStore : uses
    BaseDataSource --> InstrumentStore : uses
    BaseDataSource --> DividendStore : uses
```

Sources: [rqalpha/data/base_data_source/data_source.py:67-230](), [rqalpha/data/base_data_source/storages.py:45-328]()

## Storage Classes

The data bundle system uses specialized storage classes for different types of data. These classes provide consistent interfaces for data access.

```mermaid
classDiagram
    class AbstractDayBarStore {
        <<interface>>
        +get_bars()
        +get_date_range()
    }

    class AbstractInstrumentStore {
        <<interface>>
        +instrument_type
        +all_id_and_syms
        +get_instruments()
    }

    class AbstractDividendStore {
        <<interface>>
        +get_dividend()
    }

    class AbstractCalendarStore {
        <<interface>>
        +get_trading_calendar()
    }

    class AbstractDateSet {
        <<interface>>
        +contains()
    }

    class DayBarStore {
        +get_bars()
        +get_date_range()
    }

    class FutureDayBarStore {
        +get_bars()
        +get_date_range()
    }

    class InstrumentStore {
        +get_instruments()
    }

    class DividendStore {
        +get_dividend()
    }

    class DateSet {
        +contains()
    }

    DayBarStore --|> AbstractDayBarStore : implements
    FutureDayBarStore --|> DayBarStore : extends
    InstrumentStore --|> AbstractInstrumentStore : implements
    DividendStore --|> AbstractDividendStore : implements
    DateSet --|> AbstractDateSet : implements
```

Sources: [rqalpha/data/base_data_source/storage_interface.py:1-84](), [rqalpha/data/base_data_source/storages.py:45-328]()

## Performance Considerations

The data bundle system incorporates several performance optimizations:

1. **Parallel Processing**: Uses `ProgressedProcessPoolExecutor` to parallelize data generation tasks
2. **LRU Caching**: Frequently used methods like `get_dividend()` and `_get_data_all_time()` use LRU caching to avoid redundant calculations
3. **Incremental Updates**: The `UpdateDayBarTask` class only updates data that has changed since the last update
4. **File Locking**: Uses `FileLock` to prevent concurrent file access issues during automatic updates
5. **Progress Tracking**: Implements progress bars to track long-running operations

Sources: [rqalpha/data/bundle.py:282-468](), [rqalpha/utils/concurrent.py:13-112]()

## Conclusion

The RQAlpha Data Bundle System provides a robust infrastructure for managing and accessing financial market data used in strategy backtesting. Through its modular design and efficient storage mechanisms, it enables both scheduled updates through CLI commands and on-demand automatic updates during strategy execution.

For specific information about how to access data in your strategies using the RQAlpha API, see [Trading API](#3) and [Extended Data API](#3.3).

---

# Page: Data Proxy & Access

# Data Proxy Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/data/base_data_source/data_source.py](rqalpha/data/base_data_source/data_source.py)
- [rqalpha/data/base_data_source/storages.py](rqalpha/data/base_data_source/storages.py)
- [rqalpha/data/bundle.py](rqalpha/data/bundle.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/model/instrument.py](rqalpha/model/instrument.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [setup.cfg](setup.cfg)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



The Data Proxy Interface is a central component in RQAlpha's data access architecture that serves as a unified access point for various types of market data. It abstracts away the complexities of data retrieval, providing trading strategies with a clean, consistent API for accessing historical data, instrument information, and market events regardless of the underlying data source.

This page documents the `DataProxy` class and its interaction with the data source abstraction. For information about the Data Bundle System that manages the historical market data files, see [Data Bundle System](#4.1).

## Architecture Overview

The `DataProxy` serves as an intermediary between trading strategies and data sources, providing a consistent interface for accessing market data while hiding the underlying implementation details of different data sources.

```mermaid
graph TD
    subgraph "Strategy Layer"
        StrategyCode["User Strategy Code"]
    end
    
    subgraph "Data Access Layer"
        DataAPI["Data API"]
        DataProxy["DataProxy"]
        PriceBoard["AbstractPriceBoard"]
    end
    
    subgraph "Data Source Layer"
        AbstractDataSource["AbstractDataSource"]
        LocalDataSource["Local Data Source"]
        RQDataSource["RQData Service"]
        CustomDataSource["Custom Data Source"]
    end
    
    StrategyCode --> DataAPI
    DataAPI --> DataProxy
    DataProxy --> AbstractDataSource
    AbstractDataSource --> LocalDataSource
    AbstractDataSource --> RQDataSource
    AbstractDataSource --> CustomDataSource
    DataProxy --> PriceBoard
```

Sources: [rqalpha/data/data_proxy.py:39-49]()

## Class Hierarchy and Relationships

The `DataProxy` class is built upon the `AbstractDataSource` interface and works with the `AbstractPriceBoard` to provide a comprehensive data access solution.

```mermaid
classDiagram
    class TradingDatesMixin {
        +get_trading_dates(start_date, end_date)
        +is_trading_date(dt)
        +get_previous_trading_date(dt)
        +get_next_trading_date(dt)
    }
    
    class AbstractDataSource {
        <<interface>>
        +get_instruments(id_or_syms, types)
        +get_trading_calendars()
        +get_yield_curve(start_date, end_date, tenor)
        +get_dividend(instrument)
        +get_split(instrument)
        +get_bar(instrument, dt, frequency)
        +history_bars(instrument, bar_count, frequency, fields, dt)
        +current_snapshot(instrument, frequency, dt)
    }
    
    class AbstractPriceBoard {
        <<interface>>
        +get_last_price(order_book_id)
        +get_limit_up(order_book_id)
        +get_limit_down(order_book_id)
    }
    
    class DataProxy {
        -_data_source: AbstractDataSource
        -_price_board: AbstractPriceBoard
        +get_trading_minutes_for(order_book_id, dt)
        +get_yield_curve(start_date, end_date, tenor)
        +get_risk_free_rate(start_date, end_date)
        +get_dividend(order_book_id)
        +get_split(order_book_id)
        +get_bar(order_book_id, dt, frequency)
        +history_bars(order_book_id, bar_count, frequency, field, dt)
        +current_snapshot(order_book_id, frequency, dt)
        +instruments(sym_or_ids)
    }
    
    TradingDatesMixin <|-- DataProxy
    DataProxy o-- AbstractDataSource
    DataProxy o-- AbstractPriceBoard
```

Sources: [rqalpha/data/data_proxy.py:39-49](), [rqalpha/interface.py:236-243](), [rqalpha/interface.py:281-513]()

## Key Features and Functionality

### Initialization

The `DataProxy` is initialized with a data source and a price board:

```python
def __init__(self, data_source, price_board):
    # type: (AbstractDataSource, AbstractPriceBoard) -> None
    self._data_source = data_source
    self._price_board = price_board
    try:
        trading_calendars = data_source.get_trading_calendars()
    except NotImplementedError:
        # forward compatible
        trading_calendars = {TRADING_CALENDAR_TYPE.EXCHANGE: data_source.get_trading_calendar()}
    TradingDatesMixin.__init__(self, trading_calendars)
```

Sources: [rqalpha/data/data_proxy.py:40-49]()

### Market Data Access

The `DataProxy` provides various methods to access market data:

#### Bar Data

```python
def get_bar(self, order_book_id: str, dt: date, frequency: str = '1d') -> BarObject:
    instrument = self.instruments(order_book_id)
    if dt is None:
        return BarObject(instrument, NANDict, dt)
    bar = self._data_source.get_bar(instrument, dt, frequency)
    if bar:
        return BarObject(instrument, bar)
    return BarObject(instrument, NANDict, dt)
```

Sources: [rqalpha/data/data_proxy.py:167-175]()

#### Historical Bars

```python
def history_bars(self, order_book_id, bar_count, frequency, field, dt,
                skip_suspended=True, include_now=False,
                adjust_type='pre', adjust_orig=None):
    instrument = self.instruments(order_book_id)
    if adjust_orig is None:
        adjust_orig = dt
    return self._data_source.history_bars(instrument, bar_count, frequency, field, dt,
                                          skip_suspended=skip_suspended, include_now=include_now,
                                          adjust_type=adjust_type, adjust_orig=adjust_orig)
```

Sources: [rqalpha/data/data_proxy.py:205-213]()

#### Current Market Snapshot

```python
def current_snapshot(self, order_book_id, frequency, dt):
    # Implementation details
    # Returns a market snapshot with price, volume, etc.
```

Sources: [rqalpha/data/data_proxy.py:219-243]()

### Instrument Information

The `DataProxy` provides methods to access instrument information:

```python
def instrument(self, sym_or_id):
    return next(iter(self._data_source.get_instruments(id_or_syms=[sym_or_id])), None)

def instruments(self, sym_or_ids):
    # type: (StrOrIter) -> Union[None, Instrument, List[Instrument]]
    if isinstance(sym_or_ids, str):
        return next(iter(self._data_source.get_instruments(id_or_syms=[sym_or_ids])), None)
    else:
        return list(self._data_source.get_instruments(id_or_syms=sym_or_ids))

def all_instruments(self, types, dt=None):
    # type: (List[INSTRUMENT_TYPE], Optional[datetime]) -> List[Instrument]
    li = []
    for i in self._data_source.get_instruments(types=types):
        if dt is None or i.listing_at(dt):
            li.append(i)
    return li
```

Sources: [rqalpha/data/data_proxy.py:278-296]()

### Dividend and Split Information

```python
def get_dividend(self, order_book_id):
    instrument = self.instruments(order_book_id)
    return self._data_source.get_dividend(instrument)

def get_split(self, order_book_id):
    instrument = self.instruments(order_book_id)
    return self._data_source.get_split(instrument)

def get_dividend_by_book_date(self, order_book_id, date):
    # Implementation for getting dividends by book closure date
```

Sources: [rqalpha/data/data_proxy.py:79-106]()

### Trading Status Checks

```python
def is_suspended(self, order_book_id, dt, count=1):
    # type: (str, DateLike, int) -> Union[Sequence[bool], bool]
    if count == 1:
        return self._data_source.is_suspended(order_book_id, [dt])[0]

    trading_dates = self.get_n_trading_dates_until(dt, count)
    return self._data_source.is_suspended(order_book_id, trading_dates)

def is_st_stock(self, order_book_id, dt, count=1):
    if count == 1:
        return self._data_source.is_st_stock(order_book_id, [dt])[0]

    trading_dates = self.get_n_trading_dates_until(dt, count)
    return self._data_source.is_st_stock(order_book_id, trading_dates)
```

Sources: [rqalpha/data/data_proxy.py:256-269]()

## Data Flow Sequence

The following diagram illustrates how data flows from data sources through the DataProxy to the strategy code:

```mermaid
sequenceDiagram
    participant Strategy as "Strategy Code"
    participant DP as "DataProxy"
    participant DS as "AbstractDataSource"
    participant PB as "AbstractPriceBoard"
    
    Strategy->>DP: history_bars(order_book_id, ...)
    DP->>DP: instruments(order_book_id)
    DP->>DS: history_bars(instrument, ...)
    DS-->>DP: bar data
    DP-->>Strategy: bar data
    
    Strategy->>DP: current_snapshot(order_book_id, ...)
    DP->>DP: instruments(order_book_id)
    DP->>DS: current_snapshot(instrument, ...)
    DS-->>DP: snapshot data
    DP-->>Strategy: snapshot data
    
    Strategy->>DP: get_last_price(order_book_id)
    DP->>PB: get_last_price(order_book_id)
    PB-->>DP: price
    DP-->>Strategy: price
```

Sources: [rqalpha/data/data_proxy.py:205-213](), [rqalpha/data/data_proxy.py:219-243](), [rqalpha/data/data_proxy.py:274-276]()

## Common Usage Patterns

### Accessing Historical Data

The most common usage of the DataProxy is to access historical data for analysis and decision-making in trading strategies:

```python
# Get daily bar data for the past 10 days
bars = data_proxy.history_bars('000001.XSHE', 10, '1d', ['close', 'volume'], current_date)

# Get minute bar data for the past 30 minutes
minute_bars = data_proxy.history_bars('IF1912', 30, '1m', 'close', current_datetime)
```

### Instrument Information Lookup

DataProxy provides convenient methods to access instrument information:

```python
# Get a single instrument
stock = data_proxy.instrument('000001.XSHE')

# Get multiple instruments
futures = data_proxy.instruments(['IF1912', 'IC1912'])

# Get all stock instruments
all_stocks = data_proxy.all_instruments([INSTRUMENT_TYPE.CS], current_date)
```

### Market Status Checks

DataProxy allows checking market status for instruments:

```python
# Check if a stock is suspended
is_suspended = data_proxy.is_suspended('000001.XSHE', current_date)

# Check if a stock is ST (Special Treatment)
is_st = data_proxy.is_st_stock('000001.XSHE', current_date)
```

## Implementation Details

### Method Delegation

The `DataProxy` implements `__getattr__` to delegate method calls to the underlying data source when a method is not explicitly implemented in the `DataProxy` class:

```python
def __getattr__(self, item):
    return getattr(self._data_source, item)
```

Sources: [rqalpha/data/data_proxy.py:51-52]()

### Performance Optimization

The `DataProxy` uses the `lru_cache` decorator to cache the results of frequently called methods to improve performance:

```python
@lru_cache(10240)
def _get_prev_close(self, order_book_id, dt):
    # Implementation
```

Sources: [rqalpha/data/data_proxy.py:120-131](), [rqalpha/data/data_proxy.py:133-140](), [rqalpha/data/data_proxy.py:142-147](), [rqalpha/data/data_proxy.py:167-175](), [rqalpha/data/data_proxy.py:287-289]()

## Relationship with AbstractDataSource

The `DataProxy` relies on the `AbstractDataSource` interface to access the actual data. The following table outlines the key methods of the `AbstractDataSource` interface that are used by `DataProxy`:

| Method | Description |
|--------|-------------|
| `get_instruments` | Retrieves instrument objects based on IDs, symbols, or types |
| `get_trading_calendars` | Gets trading calendars for different markets |
| `get_bar` | Gets bar data for a specific instrument and time |
| `history_bars` | Gets historical bar data |
| `current_snapshot` | Gets current market snapshot |
| `get_dividend` | Gets dividend information for an instrument |
| `get_split` | Gets split information for an instrument |
| `is_suspended` | Checks if an instrument is suspended on given dates |
| `is_st_stock` | Checks if a stock is under special treatment on given dates |

Sources: [rqalpha/interface.py:281-513]()

## Summary

The Data Proxy Interface is a critical component in RQAlpha's architecture that provides a unified interface for accessing market data. It abstracts away the complexities of data retrieval from different sources and provides a clean, consistent API for trading strategies to use. By understanding and utilizing the capabilities of the Data Proxy, you can effectively access and analyze market data in your trading strategies.

---

# Page: Trading Calendar System

# Trading Calendar System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

The Trading Calendar System manages trading date calendars for multiple markets and provides utilities for navigating and querying trading dates. This system handles the complexity of different market calendars (mainland China stocks, Hong Kong stocks, southbound trading, interbank markets) and special cases like futures night trading sessions.

For information about how data is loaded and stored, see [Data Bundle System](#6.1). For information about the broader data access layer, see [Data Proxy & Access](#6.2).

---

## Overview

The trading calendar system is built around the `TradingDatesMixin` class, which provides a unified interface for calendar operations across multiple markets. It supports four distinct trading calendar types and integrates with the data source layer to load pre-generated trading date calendars from the data bundle.

**System Components**

```mermaid
graph TB
    TCTYPES["TRADING_CALENDAR_TYPE Enum<br/>CN_STOCK, HK_STOCK, SOUTHBOUND, INTER_BANK"]
    
    AbstractDS["AbstractDataSource<br/>get_trading_calendars()"]
    
    Mixin["TradingDatesMixin<br/>Calendar Operations"]
    
    DataProxy["DataProxy<br/>Inherits TradingDatesMixin"]
    
    APIs["Public Calendar APIs<br/>get_trading_dates()<br/>get_previous_trading_date()<br/>is_trading_date()"]
    
    Strategy["User Strategy Code<br/>Queries Trading Dates"]
    
    TCTYPES --> Mixin
    AbstractDS -->|loads calendars| Mixin
    Mixin --> DataProxy
    DataProxy --> APIs
    APIs --> Strategy
    
    Cache["@lru_cache(64)<br/>Performance Optimization"]
    Mixin -.caches results.-> Cache
```

Sources: [rqalpha/data/trading_dates_mixin.py:34-120](), [rqalpha/data/data_proxy.py:40-44](), [rqalpha/const.py:210-217](), [rqalpha/interface.py:301-306]()

---

## Trading Calendar Types

RQAlpha supports four distinct trading calendar types, each representing a different market's trading schedule:

**TRADING_CALENDAR_TYPE Enumeration**

| Calendar Type | Value | Description |
|--------------|-------|-------------|
| `CN_STOCK` | "CN_STOCK" | Mainland China stock markets (Shanghai/Shenzhen) |
| `HK_STOCK` | "HK_STOCK" | Hong Kong stock market |
| `SOUTHBOUND` | "SOUTHBOUND" | Southbound trading (mainland investors trading HK stocks) |
| `INTER_BANK` | "INTERBANK" | Interbank market calendar |

The `CN_STOCK` calendar is used as the default throughout the system. For backward compatibility, `TRADING_CALENDAR_TYPE.EXCHANGE` is aliased to `TRADING_CALENDAR_TYPE.CN_STOCK`.

Sources: [rqalpha/const.py:210-217]()

---

## TradingDatesMixin Class

The `TradingDatesMixin` class is the core component that provides all trading calendar operations. It is designed as a mixin to be inherited by classes that need calendar functionality.

### Initialization and Calendar Loading

```mermaid
sequenceDiagram
    participant Client
    participant Mixin as TradingDatesMixin
    participant DataSource as AbstractDataSource
    participant Cache as _trading_calendars
    
    Client->>Mixin: __init__(data_source)
    Mixin->>Mixin: Store data_source reference
    Mixin->>Mixin: Initialize _trading_calendars = None
    
    Client->>Mixin: get_trading_calendar(CN_STOCK)
    
    alt First Call (Cache Miss)
        Mixin->>DataSource: get_trading_calendars()
        DataSource-->>Mixin: Dict[TRADING_CALENDAR_TYPE, DatetimeIndex]
        Mixin->>Cache: Store all calendars
    end
    
    Mixin->>Cache: Retrieve CN_STOCK calendar
    Mixin-->>Client: pd.DatetimeIndex
    
    Client->>Mixin: get_trading_calendar(HK_STOCK)
    Mixin->>Cache: Retrieve HK_STOCK calendar
    Mixin-->>Client: pd.DatetimeIndex
```

Sources: [rqalpha/data/trading_dates_mixin.py:34-42]()

The mixin initializes with an `AbstractDataSource` reference and lazy-loads trading calendars on first access. All calendar types are loaded together and cached in `_trading_calendars` dictionary.

### Core Calendar Query Methods

The `TradingDatesMixin` provides several methods for querying trading dates:

**Date Range Queries**

```python
# Get trading dates in a range
get_trading_dates(start_date, end_date, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: pd.DatetimeIndex of trading dates in [start_date, end_date]

# Count trading dates between two dates
count_trading_dates(start_date, end_date, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: int count of trading dates
```

Sources: [rqalpha/data/trading_dates_mixin.py:44-51](), [rqalpha/data/trading_dates_mixin.py:91-95]()

**Date Navigation**

```python
# Get previous trading date(s)
get_previous_trading_date(date, n=1, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: pd.Timestamp n trading dates before date

# Get next trading date(s)
get_next_trading_date(date, n=1, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: pd.Timestamp n trading dates after date

# Get last n trading dates up to dt
get_n_trading_dates_until(dt, n, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: pd.DatetimeIndex of up to n trading dates ending at dt
```

Sources: [rqalpha/data/trading_dates_mixin.py:53-70](), [rqalpha/data/trading_dates_mixin.py:83-89]()

**Date Validation**

```python
# Check if a date is a trading date
is_trading_date(date, trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK)
# Returns: bool
```

Sources: [rqalpha/data/trading_dates_mixin.py:71-74]()

### Implementation Details

**Method: get_trading_dates**

```mermaid
graph LR
    Input["Input:<br/>start_date, end_date<br/>trading_calendar_type"]
    
    ToTimestamp["_to_timestamp()<br/>Normalize to midnight"]
    
    GetCalendar["get_trading_calendar()<br/>Load calendar"]
    
    SearchLeft["searchsorted(start_date)<br/>Find left boundary"]
    
    SearchRight["searchsorted(end_date, side='right')<br/>Find right boundary"]
    
    Slice["trading_dates[left:right]<br/>Extract range"]
    
    Output["Output:<br/>pd.DatetimeIndex"]
    
    Input --> ToTimestamp
    ToTimestamp --> GetCalendar
    GetCalendar --> SearchLeft
    SearchLeft --> SearchRight
    SearchRight --> Slice
    Slice --> Output
```

Sources: [rqalpha/data/trading_dates_mixin.py:44-51]()

The implementation uses `pandas.DatetimeIndex.searchsorted()` for efficient binary search on the sorted trading dates index. All dates are normalized to midnight (00:00:00) for consistent comparison.

**Method: get_previous_trading_date**

This method uses LRU caching with a cache size of 64 entries to optimize repeated queries:

```mermaid
graph TB
    Input["Input: date, n=1<br/>trading_calendar_type"]
    
    Cache{"@lru_cache(64)<br/>Check Cache"}
    
    ToTimestamp["_to_timestamp(date)<br/>Normalize to midnight"]
    
    GetCalendar["get_trading_calendar()<br/>Load calendar"]
    
    SearchPos["pos = searchsorted(date)<br/>Find position"]
    
    CheckBound{"pos >= n?"}
    
    ReturnNth["Return<br/>trading_dates[pos - n]"]
    
    ReturnFirst["Return<br/>trading_dates[0]"]
    
    Input --> Cache
    Cache -->|miss| ToTimestamp
    ToTimestamp --> GetCalendar
    GetCalendar --> SearchPos
    SearchPos --> CheckBound
    CheckBound -->|yes| ReturnNth
    CheckBound -->|no| ReturnFirst
```

Sources: [rqalpha/data/trading_dates_mixin.py:53-60]()

The method finds the position of the input date in the trading calendar, then returns the date `n` positions earlier. If there aren't enough previous dates, it returns the first trading date in the calendar.

### Futures Trading Date Logic

For futures markets, RQAlpha implements special logic to handle night trading sessions. Futures can trade from evening through the next morning, spanning two calendar days but belonging to a single trading day.

**Futures Trading Day Rules**

```mermaid
graph TB
    Start["Calendar DateTime"]
    
    Subtract["dt1 = dt - 4 hours<br/>Shift back 4 hours"]
    
    ExtractDate["td = dt1.date()<br/>Extract date portion"]
    
    SearchCal["Search in CN_STOCK calendar<br/>Validate trading date"]
    
    CheckHour{"dt1.hour >= 16?<br/>(After 4pm)"}
    
    NextDay["Return next trading date<br/>trading_dates[pos + 1]"]
    
    SameDay["Return current trading date<br/>td"]
    
    Start --> Subtract
    Subtract --> ExtractDate
    ExtractDate --> SearchCal
    SearchCal --> CheckHour
    CheckHour -->|yes| NextDay
    CheckHour -->|no| SameDay
```

Sources: [rqalpha/data/trading_dates_mixin.py:97-111]()

**Logic Explanation:**

1. **4-Hour Offset**: Subtract 4 hours from the calendar datetime to normalize night sessions
   - This handles the morning hours (00:00-04:00) which belong to the previous day's night session
   
2. **Trading Day Boundary at 4pm**: Times after 4pm (16:00) are considered part of the next trading day
   - This accounts for the evening opening of night trading sessions (typically around 8pm)
   - The 4pm boundary provides a buffer zone between day and night sessions

3. **Validation**: The method raises `RuntimeError` if the calculated date is not a valid trading date

**Example Timeline:**

| Calendar DateTime | dt1 (after -4h) | dt1.hour | Trading Date |
|------------------|-----------------|----------|--------------|
| 2023-12-27 21:00 | 2023-12-27 17:00 | 17 | 2023-12-28 |
| 2023-12-28 02:00 | 2023-12-27 22:00 | 22 | 2023-12-28 |
| 2023-12-28 09:00 | 2023-12-28 05:00 | 5 | 2023-12-28 |
| 2023-12-28 15:00 | 2023-12-28 11:00 | 11 | 2023-12-28 |

**Batch Processing**

For performance, the system also provides `batch_get_trading_date()` which processes arrays of datetimes:

```python
def batch_get_trading_date(self, dt_index: pd.DatetimeIndex):
    dt = dt_index - datetime.timedelta(hours=4)
    trading_dates = self.get_trading_calendar(TRADING_CALENDAR_TYPE.CN_STOCK)
    pos = trading_dates.searchsorted(dt.date) + np.where(dt.hour >= 16, 1, 0)
    return trading_dates[pos]
```

Sources: [rqalpha/data/trading_dates_mixin.py:113-119]()

This method applies the same logic vectorized across all elements in a `DatetimeIndex`, using NumPy for efficient computation.

---

## Integration with DataProxy

`DataProxy` inherits from `TradingDatesMixin` to expose trading calendar functionality to the rest of the system:

**DataProxy Inheritance Structure**

```mermaid
classDiagram
    class AbstractDataSource {
        <<interface>>
        +get_trading_calendars() Dict
        +get_instruments() Iterable
        +history_bars() ndarray
    }
    
    class TradingDatesMixin {
        -_data_source: AbstractDataSource
        -_trading_calendars: Dict
        +get_trading_calendar() DatetimeIndex
        +get_trading_dates() DatetimeIndex
        +get_previous_trading_date() Timestamp
        +get_next_trading_date() Timestamp
        +is_trading_date() bool
        +get_future_trading_date() Timestamp
    }
    
    class DataProxy {
        -_data_source: AbstractDataSource
        -_price_board: AbstractPriceBoard
        +get_bar() BarObject
        +history_bars() ndarray
        +get_dividend() ndarray
        +instruments() Instrument
    }
    
    AbstractDataSource <|.. BaseDataSource
    TradingDatesMixin o-- AbstractDataSource
    DataProxy --|> TradingDatesMixin
    DataProxy o-- AbstractDataSource
```

Sources: [rqalpha/data/data_proxy.py:40-44](), [rqalpha/data/trading_dates_mixin.py:34-38]()

**Initialization Flow**

```python
class DataProxy(TradingDatesMixin):
    def __init__(self, data_source: AbstractDataSource, price_board: AbstractPriceBoard):
        self._data_source = data_source
        self._price_board = price_board
        TradingDatesMixin.__init__(self, data_source)  # Initialize mixin with data source
```

The `DataProxy` passes the same `data_source` instance to `TradingDatesMixin`, ensuring calendar queries use the same data source as other data operations.

**Access Pattern in Strategy Code**

```mermaid
sequenceDiagram
    participant Strategy as User Strategy
    participant Env as Environment
    participant Proxy as DataProxy
    participant Mixin as TradingDatesMixin
    participant DS as DataSource
    
    Strategy->>Env: Access trading dates
    Env->>Proxy: data_proxy.get_trading_dates()
    Note over Proxy: Inherited from TradingDatesMixin
    Proxy->>Mixin: Execute mixin method
    Mixin->>DS: get_trading_calendars()
    DS-->>Mixin: Calendar data
    Mixin-->>Proxy: DatetimeIndex
    Proxy-->>Env: DatetimeIndex
    Env-->>Strategy: Trading dates
```

Sources: [rqalpha/data/data_proxy.py:40-44](), [rqalpha/environment.py:44-45]()

---

## Date and Time Utility Functions

The trading calendar system works with several date/time utility functions for converting between different representations:

**Conversion Functions**

```mermaid
graph LR
    subgraph "Date Representations"
        Date["datetime.date<br/>datetime.datetime"]
        DateInt["Date Integer<br/>YYYYMMDD<br/>e.g., 20231227"]
        DTInt["DateTime Integer<br/>YYYYMMDDHHMMSS<br/>e.g., 20231227143000"]
        Timestamp["pd.Timestamp<br/>Pandas timestamp"]
    end
    
    subgraph "Utility Functions"
        ToTimestamp["_to_timestamp()<br/>Normalizes to midnight"]
        ConvertDateToInt["convert_date_to_int()<br/>date → YYYYMMDD000000"]
        ConvertIntToDate["convert_int_to_date()<br/>YYYYMMDD → date"]
        ConvertIntToDateTime["convert_int_to_datetime()<br/>YYYYMMDDHHMMSS → datetime"]
    end
    
    Date --> ToTimestamp
    Date --> ConvertDateToInt
    DateInt --> ConvertIntToDate
    DTInt --> ConvertIntToDateTime
    ToTimestamp --> Timestamp
```

Sources: [rqalpha/data/trading_dates_mixin.py:30-31](), [rqalpha/utils/datetime_func.py:29-68]()

**_to_timestamp Function**

This internal function is critical for consistent date comparison in the trading calendar system:

```python
def _to_timestamp(d: Union[datetime.date, str, int, float]) -> pd.Timestamp:
    return pd.Timestamp(d).replace(hour=0, minute=0, second=0, microsecond=0)
```

It accepts various input formats (date, string, numeric) and always returns a `pd.Timestamp` normalized to midnight. This ensures that calendar operations using `searchsorted()` work correctly regardless of input time components.

Sources: [rqalpha/data/trading_dates_mixin.py:30-31]()

**Date Integer Format**

RQAlpha uses integer representations for efficient storage and comparison:

- **Date integers**: `YYYYMMDD` format (e.g., `20231227`)
- **DateTime integers**: `YYYYMMDDHHMMSS` format (e.g., `20231227143000`)

These formats enable fast comparisons and sorting while maintaining readability.

Sources: [rqalpha/utils/datetime_func.py:29-43]()

---

## Usage Examples

### Basic Trading Date Queries

```python
from rqalpha.environment import Environment
from rqalpha.const import TRADING_CALENDAR_TYPE

env = Environment.get_instance()
data_proxy = env.data_proxy

# Get all trading dates in 2023
trading_dates = data_proxy.get_trading_dates(
    start_date="2023-01-01",
    end_date="2023-12-31",
    trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK
)

# Get previous trading date
prev_date = data_proxy.get_previous_trading_date(
    date="2023-12-28",
    n=1
)

# Check if date is trading day
is_trading = data_proxy.is_trading_date(
    date="2023-12-28",
    trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK
)

# Get next 5 trading dates
next_dates = [
    data_proxy.get_next_trading_date("2023-12-28", n=i)
    for i in range(1, 6)
]
```

Sources: [rqalpha/data/trading_dates_mixin.py:44-74](), [rqalpha/data/data_proxy.py:40-44]()

### Hong Kong Stock Calendar

```python
# Query HK stock trading calendar
hk_dates = data_proxy.get_trading_dates(
    start_date="2023-01-01",
    end_date="2023-12-31",
    trading_calendar_type=TRADING_CALENDAR_TYPE.HK_STOCK
)

# Different markets may have different holidays
cn_is_trading = data_proxy.is_trading_date(
    date="2023-10-01",  # China National Day
    trading_calendar_type=TRADING_CALENDAR_TYPE.CN_STOCK
)

hk_is_trading = data_proxy.is_trading_date(
    date="2023-10-01",
    trading_calendar_type=TRADING_CALENDAR_TYPE.HK_STOCK
)
```

Sources: [rqalpha/const.py:210-214](), [rqalpha/data/trading_dates_mixin.py:39-74]()

### Futures Trading Date Calculation

```python
# For futures with night trading
# Evening session at 9pm belongs to next trading day
futures_date = data_proxy.get_future_trading_date(
    dt=datetime.datetime(2023, 12, 27, 21, 0)  # 9pm on Dec 27
)
# Returns: 2023-12-28 (next trading day)

# Morning session at 2am still belongs to same trading day
futures_date = data_proxy.get_future_trading_date(
    dt=datetime.datetime(2023, 12, 28, 2, 0)  # 2am on Dec 28
)
# Returns: 2023-12-28 (accounting for night session)
```

Sources: [rqalpha/data/trading_dates_mixin.py:76-111]()

---

## Performance Considerations

The trading calendar system employs several optimization strategies:

**LRU Caching**

Key methods use `@lru_cache` decorator for memoization:

| Method | Cache Size | Purpose |
|--------|------------|---------|
| `get_previous_trading_date` | 64 | Cache recent date lookups |
| `get_next_trading_date` | 64 | Cache forward date navigation |
| `_get_future_trading_date` | 512 | Cache futures date calculations |
| `_convert_int_to_date` | None (unlimited) | Cache date object conversions |
| `convert_int_to_datetime` | 20480 | Cache datetime conversions |

Sources: [rqalpha/data/trading_dates_mixin.py:53-98](), [rqalpha/utils/datetime_func.py:53-68]()

**Lazy Loading**

The `_trading_calendars` dictionary is `None` until first access. When `get_trading_calendar()` is first called, all calendar types are loaded at once and cached for subsequent queries.

Sources: [rqalpha/data/trading_dates_mixin.py:39-42]()

**Binary Search**

All date range queries use `pandas.DatetimeIndex.searchsorted()`, which performs binary search on the sorted trading dates array. This provides O(log n) lookup performance.

Sources: [rqalpha/data/trading_dates_mixin.py:49-50](), [rqalpha/data/trading_dates_mixin.py:56-57]()

**Batch Processing**

The `batch_get_trading_date()` method uses vectorized NumPy operations to process arrays of datetimes efficiently, avoiding Python loops.

Sources: [rqalpha/data/trading_dates_mixin.py:113-119]()

---

## Calendar Data Storage

Trading calendars are loaded from the data bundle via `AbstractDataSource.get_trading_calendars()`. The data source is expected to return a dictionary mapping calendar types to `pandas.DatetimeIndex` objects:

```python
def get_trading_calendars(self) -> Dict[TRADING_CALENDAR_TYPE, pandas.DatetimeIndex]:
    """
    Return all supported trading calendars as DatetimeIndex objects
    """
    # Typically loaded from bundle/trading_dates.npy or similar storage
    return {
        TRADING_CALENDAR_TYPE.CN_STOCK: cn_stock_dates,
        TRADING_CALENDAR_TYPE.HK_STOCK: hk_stock_dates,
        TRADING_CALENDAR_TYPE.SOUTHBOUND: southbound_dates,
        TRADING_CALENDAR_TYPE.INTER_BANK: interbank_dates,
    }
```

Sources: [rqalpha/interface.py:301-306](), [rqalpha/data/trading_dates_mixin.py:39-42]()

For details on how trading date data is generated and stored in the bundle, see [Data Bundle System](#6.1).

---

## Testing Considerations

The test suite includes `AutomaticUpdateBundleTestCase` which demonstrates how `TradingDatesMixin` integrates with data sources:

```python
from rqalpha.data.trading_dates_mixin import TradingDatesMixin

# Attach mixin methods to data source
trading_dates_mixin = TradingDatesMixin(self.base_data_source)
self.base_data_source.batch_get_trading_date = trading_dates_mixin.batch_get_trading_date
self.base_data_source.get_next_trading_date = trading_dates_mixin.get_next_trading_date
```

This pattern allows data source implementations to leverage the mixin's functionality without directly inheriting from it.

Sources: [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py:39-41]()

---

# Page: Account & Portfolio System

# Account & Portfolio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py](rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py)
- [rqalpha/portfolio/__init__.py](rqalpha/portfolio/__init__.py)
- [rqalpha/portfolio/account.py](rqalpha/portfolio/account.py)
- [rqalpha/portfolio/position.py](rqalpha/portfolio/position.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



This page describes the account and portfolio system in RQAlpha, which manages positions, cash, and the overall financial state of trading strategies. For position-specific details, see [Position Management](#5.1).

## Overview

The Account & Portfolio System is the financial core of RQAlpha, tracking all financial aspects of a strategy including cash management, position tracking, profit and loss calculation, and transaction costs. It provides a hierarchical structure where a strategy's Portfolio contains multiple Accounts (e.g., stock account, futures account), each of which contains Positions in various instruments.

```mermaid
graph TD
    subgraph "Account & Portfolio System"
        Portfolio["Portfolio"]
        StockAccount["StockAccount"]
        FutureAccount["FutureAccount"]
        StockPositions["Stock Positions"]
        FuturePositions["Future Positions"]
        
        Portfolio -->|contains| StockAccount
        Portfolio -->|contains| FutureAccount
        StockAccount -->|holds| StockPositions
        FutureAccount -->|holds| FuturePositions
    end
    
    Strategy -->|uses| Portfolio
    
    subgraph "Order Execution System"
        Broker
        Orders
    end
    
    Portfolio <-->|interacts with| Broker
    Orders -->|affect| StockPositions
    Orders -->|affect| FuturePositions
```

Sources: [rqalpha/portfolio/__init__.py:43-158](). [rqalpha/portfolio/account.py:46-536]()

## Class Hierarchy and Relationships

The Account & Portfolio System consists of several main classes that work together to track financial state:

```mermaid
classDiagram
    class Portfolio {
        +Dict accounts
        +float total_value
        +float market_value
        +float cash
        +float unit_net_value
        +Dict positions
        +get_position()
        +get_account()
        +deposit_withdraw()
        +finance_repay()
    }
    
    class Account {
        +str type
        +Dict positions
        +float frozen_cash
        +float cash
        +float margin
        +float total_value
        +float daily_pnl
        +apply_trade()
        +settlement()
        +get_position()
    }
    
    class Position {
        +str order_book_id
        +POSITION_DIRECTION direction
        +int quantity
        +float avg_price
        +float market_value
        +float pnl
        +float transaction_cost
        +apply_trade()
        +settlement()
    }
    
    class StockPosition {
        +float dividend_receivable
        +int closable
        +handle_dividend()
        +handle_split()
    }
    
    class FuturePosition {
        +int today_quantity
        +int old_quantity
        +float margin_rate
        +float margin
        +post_settlement()
    }
    
    class PositionProxy {
        +get long position
        +get short position
    }
    
    Portfolio "1" *-- "many" Account
    Account "1" *-- "many" Position
    Position <|-- StockPosition
    Position <|-- FuturePosition
    Position <-- PositionProxy
```

Sources: [rqalpha/portfolio/__init__.py:43-158](). [rqalpha/portfolio/account.py:46-536](). [rqalpha/portfolio/position.py:56-147](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-185](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:217-262]()

## Portfolio

The Portfolio class represents the collection of all accounts in a strategy. It manages the overall financial state and provides access to individual accounts and positions.

### Key Properties

| Property | Description | Type |
|----------|-------------|------|
| accounts | Collection of accounts by account type | Dict[str, Account] |
| stock_account | Convenience property for accessing stock account | Account |
| future_account | Convenience property for accessing future account | Account |
| total_value | Total portfolio value (across all accounts) | float |
| cash | Total available cash (across all accounts) | float |
| market_value | Total market value of positions (across all accounts) | float |
| frozen_cash | Total frozen cash for pending orders (across all accounts) | float |
| positions | Collection of all positions (across all accounts) | MixedPositions |
| daily_pnl | Daily profit and loss | float |
| unit_net_value | Portfolio unit net value (for performance tracking) | float |
| daily_returns | Daily return percentage | float |
| total_returns | Total cumulative return percentage | float |
| annualized_returns | Annualized return percentage | float |

### Key Methods

| Method | Description |
|--------|-------------|
| get_position(order_book_id, direction) | Get a position by order book ID and direction |
| get_account(order_book_id) | Get the account for a specific instrument |
| deposit_withdraw(account_type, amount) | Deposit or withdraw cash from an account |
| finance_repay(amount, account_type) | Finance or repay cash (with liability impact) |

Sources: [rqalpha/portfolio/__init__.py:43-293]()

## Account

The Account class represents a specific type of trading account (e.g., stock, futures) and manages positions, cash, and financial calculations for that account type.

### Account Types

RQAlpha supports different account types, with the main ones being:

- Stock Account: For trading stocks, ETFs, and other equity instruments
- Future Account: For trading futures contracts

### Account Properties

| Property | Description | Type |
|----------|-------------|------|
| type | Account type (STOCK, FUTURE) | str |
| positions | Positions held by this account | PositionProxyDict |
| frozen_cash | Cash frozen for pending orders | float |
| cash | Available cash | float |
| market_value | Total market value of positions | float |
| margin | Total margin requirement (for futures) | float |
| total_value | Total account value (cash + position value - liabilities) | float |
| cash_liabilities | Current cash liabilities | float |
| daily_pnl | Daily profit and loss | float |
| position_pnl | Profit and loss from holding positions overnight | float |
| trading_pnl | Profit and loss from intraday trading | float |

### Key Methods

| Method | Description |
|--------|-------------|
| apply_trade(trade) | Apply a trade to the account, updating positions and cash |
| get_position(order_book_id, direction) | Get a position by order book ID and direction |
| settlement(trading_date) | Perform end-of-day settlement |
| before_trading(trading_date) | Prepare account for start of trading day |
| deposit_withdraw(amount, receiving_days) | Deposit or withdraw cash |
| finance_repay(amount) | Finance or repay cash (with liability impact) |

Sources: [rqalpha/portfolio/account.py:46-536]()

## Position Management

Positions are managed through a class hierarchy that handles different types of instruments. The base Position class provides common functionality, while specialized classes like StockPosition and FuturePosition handle instrument-specific behavior.

### Position Types

1. **StockPosition**: For stock and equity instruments
   - Handles dividends, splits, and other corporate actions
   - Tracks sellable quantities (T+1 trading restrictions)

2. **FuturePosition**: For futures contracts
   - Tracks today and yesterday positions separately
   - Handles margin calculations
   - Supports close_today operations

3. **PositionProxy**: Provides a unified interface to access long and short positions for an instrument

Sources: [rqalpha/portfolio/position.py:56-147](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-185](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:217-262]()

## Trade Processing Flow

The following diagram illustrates how trades are processed within the Account & Portfolio System:

```mermaid
sequenceDiagram
    participant Order as Order System
    participant Account as Account
    participant Position as Position
    participant Portfolio as Portfolio
    
    Order->>Account: apply_trade(trade)
    Account->>Position: apply_trade(trade)
    Position-->>Account: Return cash change
    Note over Position: Update quantity, avg_price, etc.
    Account-->>Portfolio: Update account values
    
    Note over Account,Position: At end of trading day
    
    Account->>Position: settlement(trading_date)
    Position-->>Account: Return settlement adjustments
    Note over Position: Handle corporate actions, settlement prices
    Account-->>Portfolio: Update portfolio performance metrics
```

Sources: [rqalpha/portfolio/account.py:386-406](). [rqalpha/portfolio/position.py:223-245]()

## Financial Operations

### Cash Management

The Account & Portfolio System supports various cash operations:

| Operation | Description | Method |
|-----------|-------------|--------|
| Deposit | Add cash to an account | deposit_withdraw(positive_amount) |
| Withdraw | Remove cash from an account | deposit_withdraw(negative_amount) |
| Finance | Borrow cash, increasing liabilities | finance_repay(positive_amount) |
| Repay | Repay borrowed cash, reducing liabilities | finance_repay(negative_amount) |

### Corporate Actions

Stock positions handle various corporate actions:

1. **Dividends**: Cash dividends are received after the ex-dividend date
   - Can optionally be reinvested automatically
   
2. **Stock Splits**: Position quantity and average price are adjusted accordingly

3. **Share Transformations**: When a stock is delisted and exchanged for another instrument

Sources: [rqalpha/portfolio/account.py:503-535](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:159-179](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:205-214]()

## Settlement Process

The settlement process occurs at the end of each trading day:

```mermaid
flowchart TD
    A["Settlement starts"] --> B["Update positions for corporate actions"]
    B --> C["Calculate position PnL"]
    C --> D["Update account values"]
    D --> E["Handle management fees"]
    E --> F["Check for forced liquidation"]
    F --> G["Post-settlement procedures"]
    G --> H["Settlement completed"]
    
    subgraph "Position Settlement"
        B
        C
    end
    
    subgraph "Account Settlement"
        D
        E
        F
    end
    
    subgraph "Post Settlement"
        G
    end
```

During settlement:

1. Positions are updated for corporate actions
2. PnL is calculated
3. Cash is updated
4. Account and portfolio values are recalculated
5. Management fees are applied
6. Forced liquidation occurs if total value <= 0

Sources: [rqalpha/portfolio/account.py:334-368](). [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:118-153]()

## Performance Tracking

The Portfolio class maintains several metrics for performance tracking:

| Metric | Description |
|--------|-------------|
| unit_net_value | Current portfolio value per unit |
| static_unit_net_value | Portfolio value per unit at previous day close |
| daily_returns | Daily return percentage |
| total_returns | Total cumulative return percentage |
| annualized_returns | Annualized return percentage |

These metrics are updated during the settlement process and provide a basis for strategy performance evaluation.

Sources: [rqalpha/portfolio/__init__.py:153-197]()

---

# Page: Portfolio & Account Structure

# Portfolio & Account Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py](rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py)
- [rqalpha/portfolio/__init__.py](rqalpha/portfolio/__init__.py)
- [rqalpha/portfolio/account.py](rqalpha/portfolio/account.py)
- [rqalpha/portfolio/position.py](rqalpha/portfolio/position.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



## Purpose and Scope

This page documents the `Portfolio` and `Account` classes, which form the top two tiers of RQAlpha's three-tier financial state management system. The Portfolio aggregates multiple Accounts, tracks net asset value and deposit/withdrawal operations, while each Account manages cash flows, frozen cash, liabilities, and positions for a specific instrument type.

For information about Position-level holdings and P&L calculations, see [Position Management](#7.2). For instrument metadata and types, see [Financial Instruments](#7.3).

**Sources:** [rqalpha/portfolio/__init__.py:43-328](), [rqalpha/portfolio/account.py:47-559]()

---

## Three-Tier Hierarchy Overview

RQAlpha organizes financial state into three levels with clear separation of responsibilities:

```mermaid
graph TB
    Portfolio["Portfolio<br/>(rqalpha/portfolio/__init__.py)"]
    StockAccount["Stock Account<br/>(Account instance)"]
    FutureAccount["Future Account<br/>(Account instance)"]
    BondAccount["Bond Account<br/>(Account instance)"]
    
    StockPos1["Position<br/>000001.XSHE LONG"]
    StockPos2["Position<br/>600000.XSHG LONG"]
    FuturePos1["Position<br/>IF2312 LONG"]
    FuturePos2["Position<br/>IF2312 SHORT"]
    
    Portfolio -->|"accounts['STOCK']"| StockAccount
    Portfolio -->|"accounts['FUTURE']"| FutureAccount
    Portfolio -->|"accounts['BOND']"| BondAccount
    
    StockAccount -->|"_positions[order_book_id][direction]"| StockPos1
    StockAccount --> StockPos2
    FutureAccount --> FuturePos1
    FutureAccount --> FuturePos2
    
    Portfolio -.->|"aggregates"| TotalValue["total_value<br/>unit_net_value<br/>daily_pnl"]
    StockAccount -.->|"manages"| CashFlow["_total_cash<br/>_frozen_cash<br/>_cash_liabilities"]
    StockPos1 -.->|"tracks"| Holdings["_quantity<br/>_avg_price<br/>trading_pnl"]
```

**Responsibility Separation:**

| Level | Class | Responsibility |
|-------|-------|----------------|
| **Portfolio** | `Portfolio` | Aggregates all accounts; tracks unit net value and deposit/withdrawal via `_units` and `_static_unit_net_value` |
| **Account** | `Account` | Manages cash (`_total_cash`, `_frozen_cash`, `_cash_liabilities`); aggregates positions for one instrument type |
| **Position** | `Position` (see [7.2](#7.2)) | Tracks holdings for single instrument + direction; calculates P&L |

**Sources:** [rqalpha/portfolio/__init__.py:43-49](), [rqalpha/portfolio/account.py:47-82]()

---

## Portfolio Class

The `Portfolio` class serves as the top-level container for all accounts in a strategy. It calculates aggregate metrics and manages deposit/withdrawal operations.

### Core Structure

```mermaid
classDiagram
    class Portfolio {
        -Dict~str,Account~ _accounts
        -float _units
        -float _static_unit_net_value
        -Environment _env
        
        +Dict~str,Account~ accounts
        +float total_value
        +float unit_net_value
        +float daily_pnl
        +float daily_returns
        +float total_returns
        
        +get_account(order_book_id) Account
        +get_position(order_book_id, direction) Position
        +deposit_withdraw(account_type, amount, receiving_days)
        +finance_repay(amount, account_type)
    }
    
    class Account {
        +str type
        +float total_value
        +float daily_pnl
        +float cash
        +float frozen_cash
    }
    
    Portfolio "1" *-- "1..*" Account
```

**Sources:** [rqalpha/portfolio/__init__.py:43-82]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `total_value` | `float` | Sum of all account `total_value`. Total portfolio equity. |
| `unit_net_value` | `float` | `total_value / _units`. Real-time NAV per unit. |
| `static_unit_net_value` | `float` | Yesterday's `unit_net_value`. Updated at PRE_BEFORE_TRADING. |
| `daily_pnl` | `float` | Sum of all account `daily_pnl`. Today's profit/loss. |
| `daily_returns` | `float` | `unit_net_value / static_unit_net_value - 1`. Today's return rate. |
| `total_returns` | `float` | `unit_net_value - 1`. Cumulative return since start. |
| `annualized_returns` | `float` | Annualized cumulative return based on trading days. |

**Sources:** [rqalpha/portfolio/__init__.py:152-200]()

### Units and Deposit/Withdraw Mechanism

The Portfolio uses **units** to track deposits and withdrawals without affecting performance metrics:

```mermaid
graph LR
    Init["Initial State<br/>total_value=100,000<br/>units=100,000<br/>unit_net_value=1.0"]
    
    Trade["After Trading<br/>total_value=105,000<br/>units=100,000<br/>unit_net_value=1.05"]
    
    Deposit["After Deposit +10,000<br/>total_value=115,000<br/>units=109,523.81<br/>unit_net_value=1.05"]
    
    Init -->|"Trading (+5%)"| Trade
    Trade -->|"deposit_withdraw(10000)"| Deposit
    
    Note1["units unchanged<br/>unit_net_value reflects performance"]
    Note2["units adjusted to maintain unit_net_value<br/>new_units = total_value / unit_net_value"]
    
    Trade -.-> Note1
    Deposit -.-> Note2
```

**Implementation:**

[rqalpha/portfolio/__init__.py:276-287]() implements `deposit_withdraw`:

```python
def deposit_withdraw(self, account_type, amount, receiving_days=0):
    # Deposit: cash increases, units increase, total_value increases, unit_net_value unchanged
    # Withdraw: cash decreases, units decrease, total_value decreases, unit_net_value unchanged
    unit_net_value = self.unit_net_value
    self._accounts[account_type].deposit_withdraw(amount, receiving_days)
    _units = self.total_value / unit_net_value  # Recalculate units to preserve NAV
    self._units = _units
```

**Sources:** [rqalpha/portfolio/__init__.py:51-62](), [rqalpha/portfolio/__init__.py:276-287]()

### Multi-Account Initialization

The Portfolio initializes accounts based on `starting_cash` and `init_positions`:

[rqalpha/portfolio/__init__.py:64-81]() shows the initialization logic:
1. Create account arguments from `starting_cash` dictionary (e.g., `{"STOCK": 100000, "FUTURE": 50000}`)
2. Distribute `init_positions` to appropriate accounts based on instrument type
3. Instantiate `Account` objects with their respective cash and positions

**Sources:** [rqalpha/portfolio/__init__.py:51-81]()

---

## Account Class

The `Account` class manages cash flows, positions, and financial state for a single account type (STOCK, FUTURE, or BOND).

### Core Structure

```mermaid
classDiagram
    class Account {
        -str _type
        -Environment _env
        -float _total_cash
        -float _frozen_cash
        -float _cash_liabilities
        -Dict _positions
        -Set _backward_trade_set
        -List _pending_deposit_withdraw
        
        +str type
        +float cash
        +float frozen_cash
        +float total_cash
        +float total_value
        +float daily_pnl
        +float position_pnl
        +float trading_pnl
        +float transaction_cost
        +float cash_liabilities
        +float margin
        
        +get_position(order_book_id, direction) Position
        +get_positions() Iterable~Position~
        +apply_trade(trade, order)
        +deposit_withdraw(amount, receiving_days)
        +finance_repay(amount)
    }
    
    class Position {
        +int quantity
        +float avg_price
        +float trading_pnl
        +float position_pnl
    }
    
    Account "1" *-- "*" Position : "_positions"
```

**Sources:** [rqalpha/portfolio/account.py:47-109]()

### Cash Management Properties

The Account maintains multiple cash-related properties with precise meanings:

| Property | Formula | Description |
|----------|---------|-------------|
| `_total_cash` | Internal state | Total cash including margin. Base cash amount. |
| `frozen_cash` | `_frozen_cash` | Cash reserved for pending orders. Not available for trading. |
| `margin` | Sum of position margins | For futures: cash locked in margin. For stocks: 0. |
| `cash` | `_total_cash - margin - frozen_cash` | **Available cash** for new orders. |
| `total_cash` | `_total_cash - margin` | Total cash excluding margin (for compatibility). |
| `cash_liabilities` | `_cash_liabilities` | Outstanding financing debt (融资). |
| `cash_liabilities_interest` | `_cash_liabilities * financing_rate / 365` | Daily interest on debt. |

**Sources:** [rqalpha/portfolio/account.py:72-255]()

### Cash Flow Diagram

```mermaid
graph TB
    TotalCash["_total_cash<br/>(Base Cash)"]
    
    Margin["margin<br/>(Futures Margin)"]
    FrozenCash["_frozen_cash<br/>(Pending Orders)"]
    Cash["cash<br/>(Available)"]
    
    Liabilities["_cash_liabilities<br/>(Financing Debt)"]
    Interest["cash_liabilities_interest<br/>(Daily Interest)"]
    
    TotalCash -->|"minus"| Margin
    TotalCash -->|"minus"| FrozenCash
    TotalCash -->|"result"| Cash
    
    Liabilities -->|"accrues"| Interest
    
    OrderPending["ORDER_PENDING_NEW<br/>_frozen_cash += order.init_frozen_cash"]
    OrderFilled["TRADE<br/>_frozen_cash -= filled_portion"]
    OrderCancelled["ORDER_CANCELLATION<br/>_frozen_cash -= order.init_frozen_cash"]
    
    OrderPending -.->|"freezes"| FrozenCash
    OrderFilled -.->|"unfreezes"| FrozenCash
    OrderCancelled -.->|"unfreezes"| FrozenCash
    
    Settlement["SETTLEMENT<br/>_cash_liabilities += interest"]
    Settlement -.->|"increases"| Liabilities
```

**Sources:** [rqalpha/portfolio/account.py:209-255](), [rqalpha/portfolio/account.py:390-404]()

### Account Types

RQAlpha supports three default account types defined in `DEFAULT_ACCOUNT_TYPE`:

| Account Type | Constant | Instrument Types | Key Characteristics |
|-------------|----------|------------------|---------------------|
| **STOCK** | `DEFAULT_ACCOUNT_TYPE.STOCK` | CS, ETF, LOF, INDX, PUBLIC_FUND, REITs | T+1 restrictions; supports financing (`_cash_liabilities`) |
| **FUTURE** | `DEFAULT_ACCOUNT_TYPE.FUTURE` | FUTURE | Margin-based; mark-to-market settlement; supports LONG/SHORT |
| **BOND** | `DEFAULT_ACCOUNT_TYPE.BOND` | BOND, CONVERTIBLE, REPO | Custom account type for fixed income |

**Instrument-to-Account Mapping:**

[rqalpha/portfolio/__init__.py:108-114]() shows how instruments map to accounts:
```python
@classmethod
def get_account_type(cls, order_book_id):
    instrument = Environment.get_instance().data_proxy.instrument_not_none(order_book_id)
    return instrument.account_type  # Set by instrument metadata
```

**Sources:** [rqalpha/const.py:68-80](), [rqalpha/utils/__init__.py:134-141]()

### Management Fees

Accounts support configurable management fees calculated during settlement:

[rqalpha/portfolio/account.py:82-84](), [rqalpha/portfolio/account.py:490-518]():

```python
# Default calculator: fee = total_value * rate
self._management_fee_calculator_func = lambda account, rate: account.total_value * rate

def register_management_fee_calculator(self, calculator):
    """Set custom management fee calculation logic"""
    self._management_fee_calculator_func = calculator
    
def set_management_fee_rate(self, rate):
    """Set management fee rate"""
    self._management_fee_rate = rate
```

Fees are deducted during `SETTLEMENT` event: [rqalpha/portfolio/account.py:364-366]()

**Sources:** [rqalpha/portfolio/account.py:82-84](), [rqalpha/portfolio/account.py:490-525]()

---

## Financing and Liabilities

Stock accounts support **financing** (融资) through the `_cash_liabilities` mechanism:

### Financing Operations

| Operation | Method | Effect |
|-----------|--------|--------|
| **Borrow** (融资) | `finance_repay(positive_amount)` | `_cash_liabilities += amount`<br/>`_total_cash += amount` |
| **Repay** (还款) | `finance_repay(negative_amount)` | `_cash_liabilities -= amount`<br/>`_total_cash -= amount` |
| **Daily Interest** | Automatic at SETTLEMENT | `_cash_liabilities += cash_liabilities_interest` |

**Implementation:**

[rqalpha/portfolio/account.py:537-558]() implements `finance_repay`:

```python
def finance_repay(self, amount):
    if self.type == DEFAULT_ACCOUNT_TYPE.STOCK:
        if amount > 0:
            # Financing: borrow cash
            self._cash_liabilities += amount
            self._total_cash += amount
        elif amount < 0:
            # Repayment: repay cash
            amount *= -1
            excess = min(0, self._cash_liabilities - amount)  # Prevent over-repayment
            self._cash_liabilities = max(0, self._cash_liabilities - amount)
            self._total_cash -= amount + excess
```

**Interest Accrual:**

[rqalpha/portfolio/account.py:350-352]() shows daily interest accrual:
```python
# In _on_settlement event handler
if self._cash_liabilities > 0:
    self._cash_liabilities += self.cash_liabilities_interest  # Compound daily
```

**Total Value Calculation:**

Liabilities reduce the account's net worth:

[rqalpha/portfolio/account.py:297-304]():
```python
@property
def total_value(self) -> float:
    total_value = self._total_cash + self.position_equity - self.cash_liabilities - self.cash_liabilities_interest
    if self._pending_deposit_withdraw:
        total_value += sum(amount for _, amount in self._pending_deposit_withdraw)
    return total_value
```

**Sources:** [rqalpha/portfolio/account.py:242-255](), [rqalpha/portfolio/account.py:537-558]()

---

## Deposit and Withdrawal Operations

Both Portfolio and Account support deposit/withdrawal with optional delayed receiving:

### Delayed Receiving Mechanism

The `receiving_days` parameter allows cash to arrive on a future trading date:

```mermaid
sequenceDiagram
    participant User
    participant Portfolio
    participant Account
    participant Queue as _pending_deposit_withdraw
    
    User->>Portfolio: deposit_withdraw("STOCK", 10000, receiving_days=2)
    Portfolio->>Account: deposit_withdraw(10000, receiving_days=2)
    Account->>Queue: append((future_date, 10000))
    Note over Queue: Cash not yet available
    
    loop Each Trading Day
        Account->>Account: PRE_BEFORE_TRADING event
        Account->>Queue: Check if any due
        alt Cash due today
            Queue->>Account: _total_cash += 10000
            Note over Account: Cash now available
        end
    end
```

**Implementation:**

[rqalpha/portfolio/account.py:526-535]():
```python
def deposit_withdraw(self, amount: float, receiving_days: int = 0):
    if (amount < 0) and (self.cash < amount * -1):
        raise ValueError(_('insufficient cash'))
    if receiving_days >= 1:
        receiving_date = self._env.data_proxy.get_next_trading_date(
            self._env.trading_dt.date(), n=receiving_days
        )
        self._pending_deposit_withdraw.append((receiving_date, amount))
        self._pending_deposit_withdraw.sort(key=lambda i: i[0])
    else:
        self._total_cash += amount  # Immediate
```

**Processing during PRE_BEFORE_TRADING:**

[rqalpha/portfolio/account.py:341-344]():
```python
trading_date = self._env.trading_dt.date()
while self._pending_deposit_withdraw and self._pending_deposit_withdraw[0][0].date() <= trading_date:
    _, amount = self._pending_deposit_withdraw.pop(0)
    self._total_cash += amount
```

**Sources:** [rqalpha/portfolio/account.py:78](), [rqalpha/portfolio/account.py:341-344](), [rqalpha/portfolio/account.py:526-535]()

---

## Event-Driven Updates

Accounts update their state in response to lifecycle events. The event flow follows the sequence documented in [8.3](#8.3):

### Event Handlers Table

| Event | Handler Method | Key Operations |
|-------|----------------|----------------|
| **PRE_BEFORE_TRADING** | `_on_before_trading` | • Process pending deposits/withdrawals<br/>• Process dividends/splits (delegates to positions)<br/>• Accrue financing interest<br/>• Delete empty positions |
| **ORDER_PENDING_NEW** | `_on_order_pending_new` | • Calculate and set `order.init_frozen_cash`<br/>• `_frozen_cash += order.init_frozen_cash` |
| **ORDER_CANCELLATION_PASS** | `_on_order_unsolicited_update` | • `_frozen_cash -= order.init_frozen_cash` |
| **TRADE** | `apply_trade` | • Delegate to position `apply_trade`<br/>• Update `_total_cash` based on position's return<br/>• Unfreeze proportional `_frozen_cash` |
| **SETTLEMENT** | `_on_settlement` | • Delegate to position `settlement` (mark-to-market)<br/>• Calculate and deduct management fees<br/>• Check for forced liquidation (if `total_value <= 0`) |
| **POST_SETTLEMENT** | `_post_settlement` | • Clear cached properties on FuturePosition |
| **BAR** | `_on_bar` | • Update position `last_price` from latest bar |
| **TICK** | `_on_tick` | • Update position `last_price` from tick |

**Sources:** [rqalpha/portfolio/account.py:110-124](), [rqalpha/portfolio/account.py:336-389]()

### Event Registration

[rqalpha/portfolio/account.py:110-124]() shows how Account registers event listeners:

```python
def register_event(self):
    event_bus = self._env.event_bus
    event_bus.add_listener(EVENT.TRADE, lambda e: self.apply_trade(e.trade, e.order) if e.account == self else None)
    event_bus.add_listener(EVENT.ORDER_PENDING_NEW, self._on_order_pending_new)
    event_bus.add_listener(EVENT.ORDER_UNSOLICITED_UPDATE, self._on_order_unsolicited_update)
    event_bus.add_listener(EVENT.ORDER_CANCELLATION_PASS, self._on_order_unsolicited_update)
    event_bus.add_listener(EVENT.PRE_BEFORE_TRADING, self._on_before_trading)
    event_bus.add_listener(EVENT.SETTLEMENT, self._on_settlement)
    event_bus.add_listener(EVENT.POST_SETTLEMENT, self._post_settlement)
    event_bus.prepend_listener(EVENT.BAR, self._on_bar)
    event_bus.prepend_listener(EVENT.TICK, self._on_tick)
```

Note: `prepend_listener` ensures price updates happen **before** other handlers that may depend on current prices.

**Sources:** [rqalpha/portfolio/account.py:110-124]()

### Frozen Cash Flow During Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Available: Initial cash state
    
    Available --> Frozen: ORDER_PENDING_NEW<br/>frozen_cash += init_frozen_cash
    
    Frozen --> PartialUnfrozen: TRADE (partial fill)<br/>frozen_cash -= filled_portion
    PartialUnfrozen --> Available: TRADE (complete)<br/>frozen_cash -= remaining
    
    Frozen --> Available: ORDER_CANCELLATION_PASS<br/>frozen_cash -= init_frozen_cash
    
    Available --> Available: apply_trade<br/>total_cash -= trade_value
```

**Sources:** [rqalpha/portfolio/account.py:390-404](), [rqalpha/portfolio/account.py:406-426]()

### Settlement and Forced Liquidation

During `SETTLEMENT`, the account performs several critical operations:

[rqalpha/portfolio/account.py:354-378]():

1. **Position Settlement:** Delegates to each position's `settlement()` method for mark-to-market (futures) or de-listing checks (stocks)
2. **Management Fees:** Calculates and deducts fees based on `_management_fee_rate`
3. **Forced Liquidation Check:** If `total_value <= 0` and `forced_liquidation` is enabled:
   - Clear all positions
   - Set `_total_cash = 0`
   - Log warning

**Sources:** [rqalpha/portfolio/account.py:354-378]()

---

## P&L Aggregation

The Portfolio and Account aggregate P&L from positions using a consistent calculation model:

### P&L Components

```mermaid
graph TB
    subgraph Position Level
        PositionPnL["position_pnl<br/>(old_quantity × ΔPrice)"]
        TradingPnL["trading_pnl<br/>(new_quantity × ΔPrice)"]
        TxCost["transaction_cost<br/>(cumulative fees)"]
    end
    
    subgraph Account Level
        AccountPnL["account.daily_pnl"]
        AccountPositionPnL["sum of position_pnl"]
        AccountTradingPnL["sum of trading_pnl"]
        AccountTxCost["sum of transaction_cost"]
        AccountInterest["cash_liabilities_interest"]
    end
    
    subgraph Portfolio Level
        PortfolioPnL["portfolio.daily_pnl"]
        AccountSum["sum of account.daily_pnl"]
    end
    
    PositionPnL --> AccountPositionPnL
    TradingPnL --> AccountTradingPnL
    TxCost --> AccountTxCost
    
    AccountPositionPnL --> AccountPnL
    AccountTradingPnL --> AccountPnL
    AccountTxCost --> AccountPnL
    AccountInterest --> AccountPnL
    
    AccountPnL --> AccountSum
    AccountSum --> PortfolioPnL
```

**Account Daily P&L Formula:**

[rqalpha/portfolio/account.py:280-286]():
```python
@property
def daily_pnl(self):
    return self.trading_pnl + self.position_pnl - self.transaction_cost - self.cash_liabilities_interest
```

Where:
- `position_pnl = sum(p.position_pnl for p in positions)` - Overnight position gain/loss
- `trading_pnl = sum(p.trading_pnl for p in positions)` - Intraday trade gain/loss
- `transaction_cost = sum(p.transaction_cost for p in positions)` - Cumulative fees
- `cash_liabilities_interest` - Daily financing interest

**Portfolio Daily P&L:**

[rqalpha/portfolio/__init__.py:168-173]():
```python
@property
def daily_pnl(self):
    return sum(account.daily_pnl for account in six.itervalues(self._accounts))
```

**Sources:** [rqalpha/portfolio/account.py:280-329](), [rqalpha/portfolio/__init__.py:168-173]()

---

## State Persistence

Both Portfolio and Account support state serialization for persistence and fast-forward operations:

### State Structure

**Portfolio State:**

[rqalpha/portfolio/__init__.py:83-98]():
```python
{
    'static_unit_net_value': float,
    'units': float,
    'accounts': {
        'STOCK': {...account_state...},
        'FUTURE': {...account_state...}
    }
}
```

**Account State:**

[rqalpha/portfolio/account.py:126-137]():
```python
{
    'positions': {
        'order_book_id': {
            POSITION_DIRECTION.LONG: {...position_state...},
            POSITION_DIRECTION.SHORT: {...position_state...}
        }
    },
    'frozen_cash': float,
    'total_cash': float,
    'backward_trade_set': [exec_id1, exec_id2, ...]
}
```

### Fast Forward

The `fast_forward` method efficiently replays trades without re-executing full simulation:

[rqalpha/portfolio/account.py:153-172]():

```python
def fast_forward(self, orders=None, trades=None):
    if trades:
        close_trades = []
        # Process OPEN trades first
        for trade in trades:
            if trade.exec_id in self._backward_trade_set:
                continue  # Already applied
            if trade.position_effect == POSITION_EFFECT.OPEN:
                self.apply_trade(trade)
            else:
                close_trades.append(trade)
        # Process CLOSE trades after
        for trade in close_trades:
            self.apply_trade(trade)
    
    # Recalculate frozen cash from open orders
    if orders:
        self._frozen_cash = sum(...)
```

**Why Separate OPEN and CLOSE?** To ensure positions exist before attempting to close them. The `_backward_trade_set` prevents duplicate application of trades.

**Sources:** [rqalpha/portfolio/account.py:126-172]()

---

## Code Entity Reference

### Key Classes and Methods

**Portfolio ([rqalpha/portfolio/__init__.py]()):**
- `Portfolio.__init__(starting_cash, init_positions, financing_rate, env)` [51-62]()
- `Portfolio.get_account(order_book_id)` [113-114]()
- `Portfolio.deposit_withdraw(account_type, amount, receiving_days)` [276-287]()
- `Portfolio.unit_net_value` property [152-159]()
- `Portfolio.daily_pnl` property [168-173]()

**Account ([rqalpha/portfolio/account.py]()):**
- `Account.__init__(account_type, total_cash, init_positions, financing_rate, env)` [60-98]()
- `Account.register_event()` [110-124]()
- `Account.apply_trade(trade, order)` [406-426]()
- `Account._on_before_trading(event)` [336-352]()
- `Account._on_settlement(event)` [354-378]()
- `Account.cash` property [217-223]()
- `Account.total_value` property [297-304]()
- `Account.daily_pnl` property [280-286]()
- `Account.deposit_withdraw(amount, receiving_days)` [526-535]()
- `Account.finance_repay(amount)` [537-558]()

**Constants ([rqalpha/const.py]()):**
- `DEFAULT_ACCOUNT_TYPE` enum [68-80]()
- `POSITION_DIRECTION` enum [134-136]()
- `POSITION_EFFECT` enum [125-130]()

**Sources:** [rqalpha/portfolio/__init__.py:1-328](), [rqalpha/portfolio/account.py:1-559](), [rqalpha/const.py:68-136]()

---

# Page: Position Management

# Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py](rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py)
- [rqalpha/portfolio/__init__.py](rqalpha/portfolio/__init__.py)
- [rqalpha/portfolio/account.py](rqalpha/portfolio/account.py)
- [rqalpha/portfolio/position.py](rqalpha/portfolio/position.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



The Position Management system in RQAlpha handles tracking and managing financial instrument holdings within trading accounts. This module is responsible for maintaining accurate position states, calculating position values and profit/loss metrics, and handling various market events such as trades, dividends, and stock splits.

For portfolio-level management which aggregates multiple accounts, see page [5](#5). For information about financial instruments, see page [5.2](#5.2).

## Architecture Overview

The Position Management system follows a hierarchical structure that maps to how positions are organized in real trading scenarios:

```mermaid
classDiagram
    class Portfolio {
        +accounts: Dict
        +get_position(order_book_id, direction)
        +get_positions()
        +positions: MixedPositions
    }
    
    class Account {
        +_positions: Dict
        +get_position(order_book_id, direction)
        +get_positions()
        +apply_trade(trade)
        +_get_or_create_pos(order_book_id, direction)
    }
    
    class Position {
        +order_book_id: str
        +direction: POSITION_DIRECTION
        +quantity: int
        +apply_trade(trade)
        +settlement(trading_date)
        +before_trading(trading_date)
    }
    
    class StockPosition {
        +dividend_receivable: float
        +closable: int
        +handle_dividend()
        +handle_split()
    }
    
    class FuturePosition {
        +margin: float
        +old_quantity: int
        +today_quantity: int
        +contract_multiplier: float
    }
    
    class PositionProxy {
        +order_book_id: str
        +market_value: float
    }
    
    Portfolio "1" *-- "many" Account
    Account "1" *-- "many" Position
    Position <|-- StockPosition
    Position <|-- FuturePosition
    PositionProxy o-- Position
```

Sources: 
- [rqalpha/portfolio/position.py:56-265]()
- [rqalpha/portfolio/account.py:46-502]()
- [rqalpha/portfolio/__init__.py:43-324]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-592]()

## Position Class System

The Position class hierarchy in RQAlpha is designed to handle different types of financial instruments with their specific behaviors:

```mermaid
classDiagram
    class AbstractPosition {
        <<interface>>
    }
    
    class Position {
        +order_book_id: str
        +direction: POSITION_DIRECTION
        +quantity: int
        +avg_price: float
        +last_price: float
        +market_value: float
        +trading_pnl: float
        +position_pnl: float
        +pnl: float
        +equity: float
        +closable: int
        +apply_trade(trade)
        +settlement(trading_date)
        +before_trading(trading_date)
        +update_last_price(price)
    }
    
    class StockPosition {
        +dividend_receivable: float
        +closable: int
        +_non_closable: int
        +t_plus_enabled: bool
        +_handle_dividend_book_closure()
        +_handle_dividend_payable()
        +_handle_split()
    }
    
    class FuturePosition {
        +margin: float
        +old_quantity: int
        +today_quantity: int
        +contract_multiplier: float
        +calc_close_today_amount()
        +post_settlement()
    }
    
    class PositionProxy {
        +order_book_id: str
        +market_value: float
        +type: str
    }
    
    class StockPositionProxy {
        +quantity: int
        +sellable: int
        +avg_price: float
        +value_percent: float
    }
    
    class FuturePositionProxy {
        +buy_quantity: int
        +sell_quantity: int
        +buy_margin: float
        +sell_margin: float
    }
    
    AbstractPosition <|.. Position
    Position <|-- StockPosition
    Position <|-- FuturePosition
    AbstractPosition <|.. PositionProxy
    PositionProxy <|-- StockPositionProxy
    PositionProxy <|-- FuturePositionProxy
```

Sources: 
- [rqalpha/portfolio/position.py:56-265]() 
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-592]()

### Base Position Class

The `Position` class is the foundation of the position system, providing common functionality for all position types. It maintains essential position data and implements common position operations:

```
Position
├── Properties
│   ├── order_book_id: Instrument identifier
│   ├── direction: LONG or SHORT
│   ├── quantity: Total position size
│   ├── avg_price: Average acquisition price
│   ├── last_price: Most recent market price
│   ├── market_value: Current position value
│   ├── trading_pnl: Profit/loss from today's trades
│   ├── position_pnl: Profit/loss from previous position
│   └── closable: Quantity that can be closed
├── Methods
│   ├── apply_trade(trade): Update position with a new trade
│   ├── settlement(trading_date): End-of-day settlement
│   ├── before_trading(trading_date): Start-of-day preparation
│   └── update_last_price(price): Update with new market price
```

Sources:
- [rqalpha/portfolio/position.py:94-266]()

### Specialized Position Classes

RQAlpha provides specialized position classes for different types of financial instruments:

#### StockPosition

The `StockPosition` class extends the base `Position` class with stock-specific behavior:

```
StockPosition
├── Properties
│   ├── dividend_receivable: Pending dividends
│   ├── closable: Quantity that can be sold (T+1 rules)
│   └── _non_closable: Quantity locked by T+1 rules
├── Methods
│   ├── _handle_dividend_book_closure(): Process dividend announcements
│   ├── _handle_dividend_payable(): Process dividend payments
│   └── _handle_split(): Process stock splits
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:40-215]()

#### FuturePosition

The `FuturePosition` class extends the base `Position` class with futures-specific behavior:

```
FuturePosition
├── Properties
│   ├── margin: Required margin
│   ├── margin_rate: Current margin rate
│   ├── contract_multiplier: Contract size multiplier
│   ├── old_quantity: Position size from previous days
│   └── today_quantity: Position size from today
├── Methods
│   ├── calc_close_today_amount(): Calculate amount closable today
│   └── post_settlement(): Post-settlement processing
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:217-335]()

## Position Proxies

Position proxies provide a unified interface to access position information regardless of the position direction:

```
PositionProxy
├── StockPositionProxy
│   ├── quantity: Total position size
│   ├── sellable: Quantity that can be sold
│   └── avg_price: Average price
└── FuturePositionProxy
    ├── buy_quantity: Long position size
    ├── sell_quantity: Short position size
    ├── buy_margin: Margin for long positions
    ├── sell_margin: Margin for short positions
    └── margin: Total margin
```

This abstraction simplifies position access from the strategy level, allowing strategies to query position information without handling direction-specific logic.

Sources:
- [rqalpha/portfolio/position.py:266-404]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:337-592]()

## Position Lifecycle

Positions in RQAlpha go through a well-defined lifecycle managed by the event system:

```mermaid
sequenceDiagram
    participant EventBus
    participant Account
    participant Position
    
    EventBus->>Account: EVENT.PRE_BEFORE_TRADING
    Account->>Position: before_trading(trading_date)
    Note over Position: Reset daily values<br>_old_quantity = _quantity<br>_trade_cost = 0
    
    alt Stock position
        Position->>Position: _handle_dividend_book_closure()
        Position->>Position: _handle_dividend_payable()
        Position->>Position: _handle_split()
    end
    
    EventBus->>Account: EVENT.TRADE
    Account->>Position: apply_trade(trade)
    Note over Position: Update quantity, avg_price<br>Calculate transaction cost
    
    EventBus->>Account: EVENT.TICK/BAR
    Account->>Position: update_last_price(price)
    
    EventBus->>Account: EVENT.SETTLEMENT
    Account->>Position: settlement(trading_date)
    Note over Position: Final daily calculations
    
    alt Stock position & Instrument delisted
        Position->>Position: Process transformation or return cash
    end
    
    EventBus->>Account: EVENT.POST_SETTLEMENT
    alt Future position
        Account->>Position: post_settlement()
    end
```

Sources:
- [rqalpha/portfolio/account.py:97-369]()
- [rqalpha/portfolio/position.py:213-250]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:97-335]()

### Position Creation

Positions are created on demand when an instrument is first traded:

```mermaid
flowchart TD
    A["Account.apply_trade(trade)"] --> B["_get_or_create_pos(order_book_id, direction)"]
    B --> C{"Position exists?"}
    C -->|"Yes"| D["Return existing position"]
    C -->|"No"| E["Create new Position"]
    E --> F["Position(order_book_id, direction)"]
    F --> G["Determine position subclass based on instrument type"]
    G --> H["Return new position"]
```

Sources:
- [rqalpha/portfolio/account.py:415-441]()
- [rqalpha/portfolio/position.py:64-73]()

### Trade Application

When a trade is executed, the position is updated through the `apply_trade` method:

```mermaid
flowchart TD
    A["Position.apply_trade(trade)"] --> B{"trade.position_effect"}
    B -->|"OPEN"| C["Increase quantity<br>Update avg_price<br>Add transaction cost"]
    B -->|"CLOSE/CLOSE_TODAY"| D["Decrease quantity<br>Calculate realized P&L"]
    C --> E["Return cash flow change"]
    D --> E
```

Sources:
- [rqalpha/portfolio/position.py:223-246]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:280-293]()

## Special Case Handling

### Dividend Processing

Dividend processing in stock positions happens in two phases:

1. **Dividend Announcement (Book Closure)**: When a dividend is announced, the average price is adjusted and dividend receivable is recorded.

2. **Dividend Payment**: When the dividend is paid, the cash is received or reinvested.

```mermaid
flowchart TD
    A["StockPosition.before_trading()"] --> B["_handle_dividend_book_closure()"]
    B --> C{"Dividend announced?"}
    C -->|"No"| D["Continue"]
    C -->|"Yes"| E["Adjust avg_price<br>Record dividend_receivable"]
    
    F["StockPosition.before_trading()"] --> G["_handle_dividend_payable()"]
    G --> H{"Dividend payment date?"}
    H -->|"No"| I["Continue"]
    H -->|"Yes"| J{"Dividend reinvestment?"}
    J -->|"No"| K["Return cash<br>Clear dividend_receivable"]
    J -->|"Yes"| L["Buy shares with dividend<br>Clear dividend_receivable"]
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:159-203]()

### Stock Split Handling

Stock splits adjust the position's quantity and prices:

```mermaid
flowchart TD
    A["StockPosition.before_trading()"] --> B["_handle_split()"]
    B --> C{"Split announced?"}
    C -->|"No"| D["Continue"]
    C -->|"Yes"| E["Adjust avg_price<br>Adjust last_price<br>Multiply quantity by ratio"]
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:205-215]()

### Delisting Handling

When an instrument is delisted, the position is either transformed or liquidated:

```mermaid
flowchart TD
    A["StockPosition.settlement()"] --> B{"Instrument delisted?"}
    B -->|"No"| C["Normal settlement"]
    B -->|"Yes"| D{"Share transformation?"}
    D -->|"Yes"| E["Apply transformation<br>Create position in successor"]
    D -->|"No"| F["Return market value as cash<br>Clear position"]
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:118-153]()

## Position Calculations

Positions maintain various metrics that are calculated based on current market data:

| Metric | Description | Formula |
|--------|-------------|---------|
| `market_value` | Current position value | `quantity * last_price` |
| `trading_pnl` | Profit/loss from today's trades | `(quantity - old_quantity) * last_price - trade_cost` |
| `position_pnl` | Profit/loss from previous position | `old_quantity * (last_price - prev_close)` |
| `pnl` | Total unrealized profit/loss | `quantity * (last_price - avg_price)` |
| `equity` | Total value including receivables | `market_value + dividend_receivable` (stocks) |

For futures, these metrics are multiplied by the contract multiplier.

Sources:
- [rqalpha/portfolio/position.py:119-150]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:242-272]()

## Position API

RQAlpha provides API functions to access position information in strategies:

### Getting Positions

```python
# Get a specific position
position = get_position("000001.XSHE", POSITION_DIRECTION.LONG)

# Get all positions
positions = get_positions()
```

Sources:
- [rqalpha/apis/api_base.py:4739-4786]()

### Position Properties

When accessing positions, the strategy can query various properties:

For stocks:
```python
position = get_position("000001.XSHE")
print(position.quantity)  # Total quantity
print(position.sellable)  # Quantity that can be sold
print(position.avg_price)  # Average price
print(position.market_value)  # Current value
```

For futures:
```python
position = get_position("IF1912")
print(position.buy_quantity)  # Long position quantity
print(position.sell_quantity)  # Short position quantity
print(position.buy_margin)  # Margin for long positions
print(position.sell_margin)  # Margin for short positions
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:337-592]()

## T+1 Trading Rules

For stock positions in China A-share market, RQAlpha implements T+1 trading rules, where stocks purchased today cannot be sold until the next trading day:

```mermaid
flowchart TD
    A["StockPosition.apply_trade(trade)"] --> B{"position_effect == OPEN?"}
    B -->|"Yes"| C{"T+1 enabled?"}
    C -->|"Yes"| D["_non_closable += trade.last_quantity"]
    C -->|"No"| E["No action needed"]
    
    F["StockPosition.closable property"] --> G{"T+1 enabled?"}
    G -->|"Yes"| H["return quantity - non_closable - open_orders"]
    G -->|"No"| I["return quantity - open_orders"]
```

Sources:
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:74-80]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py:110-116]()

## Integration with Account and Portfolio

The Position Management system is tightly integrated with the Account and Portfolio systems:

```mermaid
flowchart TD
    A["Portfolio"] --> B["Account (STOCK)"]
    A --> C["Account (FUTURE)"]
    B --> D["StockPosition 1"]
    B --> E["StockPosition 2"]
    C --> F["FuturePosition 1"]
    C --> G["FuturePosition 2"]
    
    H["Strategy API"] --> I["get_position()"]
    I --> J["Portfolio.get_position()"]
    J --> K["Account.get_position()"]
    K --> L["Return Position or create if needed"]
    
    M["Trade execution"] --> N["Account.apply_trade()"]
    N --> O["Position.apply_trade()"]
    O --> P["Update position state"]
```

The Position Management system provides:
1. Position tracking for different instrument types
2. Calculation of position values and P&L metrics
3. Handling of corporate actions (dividends, splits)
4. Support for market rules (T+1 trading)
5. API for strategies to access position information

Sources:
- [rqalpha/portfolio/__init__.py:98-105]()
- [rqalpha/portfolio/account.py:172-182]()
- [rqalpha/portfolio/account.py:386-406]()

## Conclusion

Position Management is a core component of the RQAlpha trading system, maintaining accurate position states and providing position information to strategies. It handles the complexities of different instrument types, market rules, and corporate actions, enabling strategies to focus on trading logic without worrying about the underlying position management details.

Sources:
- [rqalpha/portfolio/position.py]()
- [rqalpha/portfolio/account.py]()
- [rqalpha/mod/rqalpha_mod_sys_accounts/position_model.py]()

---

# Page: Financial Instruments

# Financial Instruments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/data/base_data_source/data_source.py](rqalpha/data/base_data_source/data_source.py)
- [rqalpha/data/base_data_source/storages.py](rqalpha/data/base_data_source/storages.py)
- [rqalpha/data/bundle.py](rqalpha/data/bundle.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/model/instrument.py](rqalpha/model/instrument.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [setup.cfg](setup.cfg)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

This document describes RQAlpha's instrument system, which models financial securities across multiple markets and asset classes. It covers the `Instrument` class structure, instrument type enumeration, multi-market support, data loading from bundles, and access patterns via `DataProxy`.

For information about instrument-specific trading APIs, see [Stock Trading API](#5.1) and [Futures Trading API](#5.2). For data bundle generation and management, see [Data Bundle System](#6.1).

---

## Instrument Model

### Core Instrument Class

The `Instrument` class ([rqalpha/model/instrument.py:36-494]()) serves as the universal representation for all tradable securities. It encapsulates metadata, trading parameters, and market-specific attributes for stocks, futures, bonds, funds, and other instrument types.

**Key Universal Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `order_book_id` | `str` | Unique identifier (e.g., "000001.XSHE", "IF2401") |
| `symbol` | `str` | Human-readable name (e.g., "平安银行", "沪深1005") |
| `type` | `INSTRUMENT_TYPE` | Instrument classification (CS, FUTURE, ETF, etc.) |
| `exchange` | `EXCHANGE` | Trading venue (XSHE, XSHG, SHFE, etc.) |
| `market` | `MARKET` | Market region (CN, HK) |
| `listed_date` | `datetime` | Listing date |
| `de_listed_date` | `datetime` | Delisting/maturity date |
| `round_lot` | `int` | Minimum trading unit (100 for A-shares, 1 for futures) |
| `market_tplus` | `int` | Settlement cycle (T+1 for A-shares, 0 for futures) |

**Lifecycle Methods:**

```python
# Check if instrument is currently trading
instrument.listing  # bool - listed and not delisted at Environment.trading_dt
instrument.listing_at(dt)  # bool - trading status at specific datetime

# Check listing status
instrument.listed  # bool - already listed
instrument.listed_at(dt)  # bool - listed at specific datetime

# Check delisting status
instrument.de_listed  # bool - already delisted
instrument.de_listed_at(dt)  # bool - delisted at specific datetime
```

Sources: [rqalpha/model/instrument.py:36-346]()

---

### Type-Specific Properties

#### Stock-Specific Properties

Instruments with `type` in `[CS, ETF, LOF, INDX, PUBLIC_FUND, REITs]` support additional metadata:

| Property | Description |
|----------|-------------|
| `sector_code` | GICS sector code (global standard) |
| `sector_code_name` | Localized sector name |
| `industry_code` | Industry classification code |
| `industry_name` | Industry name |
| `concept_names` | Concept stock tags (e.g., "铁路基建", "基金重仓") |
| `board_type` | Board classification: "MainBoard", "GEM", "KSH", "BJS" |
| `status` | Trading status: "Active", "Delisted", "TemporarySuspended", "PreIPO", "FailIPO" |
| `special_type` | Special treatment: "Normal", "ST", "StarST", "PT", "Other" |

Sources: [rqalpha/model/instrument.py:136-231]()

#### Futures-Specific Properties

Instruments with `type == INSTRUMENT_TYPE.FUTURE` include:

| Property | Description |
|----------|-------------|
| `contract_multiplier` | Contract size (e.g., 300.0 for CSI300 futures) |
| `underlying_symbol` | Underlying asset code (e.g., "IF" for CSI300) |
| `underlying_order_book_id` | Underlying asset order_book_id (for index futures) |
| `maturity_date` | Contract expiration date |
| `settlement_method` | "CashSettlementRequired" or "PhysicalSettlementRequired" |

Futures margin calculations ([rqalpha/model/instrument.py:459-470]()):
- `get_long_margin_ratio(dt)` - Long position margin rate
- `get_short_margin_ratio(dt)` - Short position margin rate
- Tick size retrieved via `FutureInfoStore.get_tick_size()`

Continuous contracts are identified by patterns like `IF88`, `IF888`, `IF99` ([rqalpha/model/instrument.py:489-493]()).

Sources: [rqalpha/model/instrument.py:234-287](), [rqalpha/model/instrument.py:489-493]()

---

### Trading Hours and Market Microstructure

```mermaid
graph LR
    Instrument["Instrument"]
    TradingHours["trading_hours<br/>(List[TimeRange])"]
    CallAuction["during_call_auction(dt)<br/>Check if in auction period"]
    ContAuction["during_continuous_auction(time)<br/>Check if in trading period"]
    
    Instrument --> TradingHours
    TradingHours --> CallAuction
    TradingHours --> ContAuction
    
    StockPeriod["Stock: 09:31-11:30, 13:01-15:00<br/>Call Auction: <09:30, >=14:57"]
    FuturePeriod["Futures: Variable by contract<br/>Night trading: <=04:00 or >=19:00<br/>Call Auction: 5 min before open"]
    
    TradingHours -.stocks.-> StockPeriod
    TradingHours -.futures.-> FuturePeriod
```

The `trading_hours` property ([rqalpha/model/instrument.py:352-371]()) parses trading period strings (format: `"09:31-11:30,13:01-15:00"`) into `TimeRange` objects. Night trading is detected by `trade_at_night` property ([rqalpha/model/instrument.py:392-393]()).

Sources: [rqalpha/model/instrument.py:347-427]()

---

## Instrument Type Enumeration

### INSTRUMENT_TYPE Hierarchy

```mermaid
graph TB
    INSTRUMENT_TYPE["INSTRUMENT_TYPE<br/>(CustomEnum)"]
    
    Equity["Equity Instruments"]
    CS["CS - Common Stock"]
    ETF["ETF - Exchange Traded Fund"]
    LOF["LOF - Listed Open-end Fund"]
    INDX["INDX - Index"]
    
    Derivatives["Derivatives"]
    FUTURE["FUTURE - Futures"]
    OPTION["OPTION - Options"]
    FutureArbitrage["FutureArbitrage"]
    
    FixedIncome["Fixed Income"]
    BOND["BOND - Bond"]
    CONVERTIBLE["CONVERTIBLE - Convertible Bond"]
    REPO["REPO - Repurchase"]
    
    Funds["Fund Products"]
    PUBLIC_FUND["PUBLIC_FUND - Public Fund"]
    FUND["FUND - Fund"]
    
    Other["Other"]
    SPOT["SPOT - Spot"]
    REITs["REITs - Real Estate Investment Trusts"]
    
    INSTRUMENT_TYPE --> Equity
    INSTRUMENT_TYPE --> Derivatives
    INSTRUMENT_TYPE --> FixedIncome
    INSTRUMENT_TYPE --> Funds
    INSTRUMENT_TYPE --> Other
    
    Equity --> CS
    Equity --> ETF
    Equity --> LOF
    Equity --> INDX
    
    Derivatives --> FUTURE
    Derivatives --> OPTION
    Derivatives --> FutureArbitrage
    
    FixedIncome --> BOND
    FixedIncome --> CONVERTIBLE
    FixedIncome --> REPO
    
    Funds --> PUBLIC_FUND
    Funds --> FUND
    
    Other --> SPOT
    Other --> REITs
```

The `INSTRUMENT_TYPE` enum ([rqalpha/const.py:147-162]()) classifies all supported instrument types. This enumeration is used throughout the system for type-specific logic routing.

Sources: [rqalpha/const.py:147-162]()

---

### Account Type Mapping

Instruments map to account types for portfolio management:

```mermaid
graph LR
    StockAccount["DEFAULT_ACCOUNT_TYPE.STOCK"]
    FutureAccount["DEFAULT_ACCOUNT_TYPE.FUTURE"]
    BondAccount["DEFAULT_ACCOUNT_TYPE.BOND"]
    
    CS["CS"]
    ETF["ETF"]
    LOF["LOF"]
    INDX["INDX"]
    PUBLIC_FUND["PUBLIC_FUND"]
    REITs["REITs"]
    
    FUTURE["FUTURE"]
    
    BOND["BOND"]
    
    CS --> StockAccount
    ETF --> StockAccount
    LOF --> StockAccount
    INDX --> StockAccount
    PUBLIC_FUND --> StockAccount
    REITs --> StockAccount
    
    FUTURE --> FutureAccount
    
    BOND --> BondAccount
```

The `account_type` property ([rqalpha/model/instrument.py:312-318]()) and `INST_TYPE_IN_STOCK_ACCOUNT` constant ([rqalpha/utils/__init__.py:134-141]()) define this mapping. This determines which `Account` class manages positions for a given instrument.

Sources: [rqalpha/model/instrument.py:312-318](), [rqalpha/utils/__init__.py:134-141]()

---

## Multi-Market Support

### Market and Exchange Enumerations

```mermaid
graph TB
    MARKET["MARKET Enum"]
    CN["CN - Mainland China"]
    HK["HK - Hong Kong"]
    
    MARKET --> CN
    MARKET --> HK
    
    EXCHANGE["EXCHANGE Enum"]
    XSHE["XSHE - Shenzhen Stock Exchange"]
    XSHG["XSHG - Shanghai Stock Exchange"]
    BJSE["BJSE - Beijing Stock Exchange"]
    
    SHFE["SHFE - Shanghai Futures Exchange"]
    DCE["DCE - Dalian Commodity Exchange"]
    CZCE["CZCE - Zhengzhou Commodity Exchange"]
    CFFEX["CFFEX - China Financial Futures Exchange"]
    INE["INE - Shanghai International Energy Exchange"]
    SGEX["SGEX - Singapore Exchange"]
    
    EXCHANGE --> XSHE
    EXCHANGE --> XSHG
    EXCHANGE --> BJSE
    EXCHANGE --> SHFE
    EXCHANGE --> DCE
    EXCHANGE --> CZCE
    EXCHANGE --> CFFEX
    EXCHANGE --> INE
    EXCHANGE --> SGEX
    
    CN -.stocks.-> XSHE
    CN -.stocks.-> XSHG
    CN -.stocks.-> BJSE
    CN -.futures.-> SHFE
    CN -.futures.-> DCE
    CN -.futures.-> CZCE
    CN -.futures.-> CFFEX
    CN -.futures.-> INE
```

The `MARKET` enum ([rqalpha/const.py:219-221]()) and `EXCHANGE` enum ([rqalpha/const.py:197-207]()) provide multi-market support. Each `Instrument` instance carries a `market` attribute ([rqalpha/model/instrument.py:67]()) used for exchange rate calculations ([rqalpha/model/instrument.py:472-476]()).

Sources: [rqalpha/const.py:197-207](), [rqalpha/const.py:219-221](), [rqalpha/model/instrument.py:53-67]()

---

## Instrument Loading and Storage

### Bundle Generation and Loading Pipeline

```mermaid
graph TB
    subgraph "Bundle Generation (CLI)"
        GenCmd["rqalpha download-bundle"]
        GenInstruments["gen_instruments(d)<br/>rqalpha/data/bundle.py:43"]
        RQDatac["rqdatac.all_instruments()<br/>rqdatac.instruments(stocks)"]
        PickleFile["instruments.pk<br/>(pickle format)"]
    end
    
    subgraph "Loading Phase"
        LoadFunc["load_instruments_from_pkl<br/>storages.py:128"]
        FutureInfoStore["FutureInfoStore<br/>future_info.json"]
        InstrumentList["List[Instrument]"]
    end
    
    subgraph "Registration Phase"
        BaseDataSource["BaseDataSource.__init__<br/>data_source.py:126"]
        RegisterInstruments["register_instruments<br/>data_source.py:152"]
        IdMap["_id_instrument_map<br/>Dict[str, Instrument]"]
        SymMap["_sym_instrument_map<br/>Dict[str, Instrument]"]
        GroupedMap["_grouped_instruments<br/>DefaultDict[INSTRUMENT_TYPE, List]"]
    end
    
    GenCmd --> GenInstruments
    GenInstruments --> RQDatac
    RQDatac --> PickleFile
    
    PickleFile --> LoadFunc
    FutureInfoStore --> LoadFunc
    LoadFunc --> InstrumentList
    
    InstrumentList --> BaseDataSource
    BaseDataSource --> RegisterInstruments
    RegisterInstruments --> IdMap
    RegisterInstruments --> SymMap
    RegisterInstruments --> GroupedMap
```

**Generation Flow:**

1. **Bundle Generation** ([rqalpha/data/bundle.py:43-47]()): 
   - `gen_instruments()` fetches all instruments via `rqdatac.all_instruments()` and `rqdatac.instruments()`
   - Serializes instrument dictionaries to `instruments.pk` using pickle protocol 2
   
2. **Loading** ([rqalpha/data/base_data_source/storages.py:128-146]()): 
   - `load_instruments_from_pkl()` deserializes the pickle file
   - Creates `Instrument` objects with `FutureInfoStore` for futures tick size lookup
   - Filters out unsupported types (logs warning for unknown types)
   
3. **Registration** ([rqalpha/data/base_data_source/data_source.py:152-156]()):
   - `BaseDataSource.register_instruments()` populates three internal mappings:
     - `_id_instrument_map`: order_book_id → Instrument
     - `_sym_instrument_map`: symbol → Instrument  
     - `_grouped_instruments`: INSTRUMENT_TYPE → List[Instrument]

Sources: [rqalpha/data/bundle.py:43-47](), [rqalpha/data/base_data_source/storages.py:128-146](), [rqalpha/data/base_data_source/data_source.py:94-127](), [rqalpha/data/base_data_source/data_source.py:152-156]()

---

### Futures-Specific Data: FutureInfoStore

```mermaid
graph LR
    FutureInfoJson["future_info.json<br/>Generated by gen_future_info"]
    CustomConfig["config.base.future_info<br/>User overrides"]
    
    FutureInfoStore["FutureInfoStore<br/>storages.py:66"]
    
    GetFutureInfo["get_future_info(order_book_id, underlying_symbol)<br/>Returns FuturesTradingParameters"]
    GetTickSize["get_tick_size(instrument)<br/>Returns float"]
    
    FuturesTradingParameters["FuturesTradingParameters (NamedTuple)<br/>- close_commission_ratio<br/>- close_commission_today_ratio<br/>- commission_type<br/>- open_commission_ratio<br/>- long_margin_ratio<br/>- short_margin_ratio"]
    
    FutureInfoJson --> FutureInfoStore
    CustomConfig --> FutureInfoStore
    
    FutureInfoStore --> GetFutureInfo
    FutureInfoStore --> GetTickSize
    
    GetFutureInfo --> FuturesTradingParameters
```

The `FutureInfoStore` ([rqalpha/data/base_data_source/storages.py:66-126]()) loads futures trading parameters from `future_info.json`, merging with custom overrides from configuration. It provides:

- **Trading Parameters** ([rqalpha/data/base_data_source/storages.py:45-55]()): Commission rates, commission types (by volume/by money), and margin ratios
- **Tick Size**: Minimum price movement for each futures contract

These parameters are accessed during order cost calculation and position margin computation.

Sources: [rqalpha/data/base_data_source/storages.py:45-126](), [rqalpha/data/bundle.py:188-327]()

---

## Accessing Instruments

### DataProxy Access Methods

```mermaid
graph TB
    DataProxy["DataProxy<br/>data_proxy.py:40"]
    
    subgraph "Single Instrument Lookup"
        Instrument["instrument(sym_or_id)<br/>Returns Optional[Instrument]<br/>Cached (2048)"]
        InstrumentNotNone["instrument_not_none(sym_or_id)<br/>Raises LookupError if not found<br/>Cached (2048)"]
    end
    
    subgraph "Multiple Instrument Lookup"
        Instruments["instruments(sym_or_ids)<br/>Returns Union[None, Instrument, List[Instrument]]"]
        MultiInstruments["multi_instruments(order_book_ids)<br/>Returns Dict[str, Instrument]"]
        AllInstruments["all_instruments(types, dt=None)<br/>Returns List[Instrument]<br/>Filters by type and listing status"]
    end
    
    subgraph "Futures-Specific"
        GetFutureContracts["get_future_contracts(underlying, date)<br/>Returns List[str]<br/>Example: underlying='IF' → ['IF2401', 'IF2402', ...]"]
    end
    
    DataProxy --> Instrument
    DataProxy --> InstrumentNotNone
    DataProxy --> Instruments
    DataProxy --> MultiInstruments
    DataProxy --> AllInstruments
    DataProxy --> GetFutureContracts
    
    BaseDataSource["BaseDataSource.get_instruments<br/>data_source.py:190"]
    
    Instrument --> BaseDataSource
    InstrumentNotNone --> BaseDataSource
    Instruments --> BaseDataSource
    MultiInstruments --> BaseDataSource
    AllInstruments --> BaseDataSource
```

**Method Descriptions:**

| Method | Signature | Behavior | Cache |
|--------|-----------|----------|-------|
| `instrument` | `(sym_or_id: str) -> Optional[Instrument]` | Returns None if not found | LRU(2048) |
| `instrument_not_none` | `(sym_or_id: str) -> Instrument` | Raises `LookupError` if not found | LRU(2048) |
| `instruments` | `(sym_or_ids: StrOrIter) -> Union[None, Instrument, List]` | Returns single instrument or list, None if not found | No |
| `multi_instruments` | `(order_book_ids: Iterable[str]) -> Dict[str, Instrument]` | Batch lookup, returns mapping | No |
| `all_instruments` | `(types: List[INSTRUMENT_TYPE], dt: Optional[datetime]) -> List[Instrument]` | Filters by type and listing date | No |
| `get_future_contracts` | `(underlying: str, date: DateLike) -> List[str]` | Returns all contracts for underlying (excludes continuous contracts) | No |

**Usage Patterns:**

```python
# Single lookup (cached)
ins = data_proxy.instrument("000001.XSHE")
ins = data_proxy.instrument("平安银行")  # By symbol

# Guaranteed lookup (raises exception if not found)
ins = data_proxy.instrument_not_none("000001.XSHE")

# Multiple lookup
ins_list = data_proxy.instruments(["000001.XSHE", "600000.XSHG"])

# Batch lookup with mapping
ins_dict = data_proxy.multi_instruments(["000001.XSHE", "600000.XSHG"])
# Returns: {"000001.XSHE": Instrument(...), "600000.XSHG": Instrument(...)}

# Filter by type and date
stocks = data_proxy.all_instruments([INSTRUMENT_TYPE.CS], dt=datetime(2024, 1, 1))

# Get all contracts for underlying
contracts = data_proxy.get_future_contracts("IF", date(2024, 1, 15))
# Returns: ["IF2401", "IF2402", "IF2403", "IF2406", ...] (excludes IF88, IF888)
```

Sources: [rqalpha/data/data_proxy.py:288-322]()

---

### BaseDataSource Internal Structure

```mermaid
graph TB
    GetInstruments["BaseDataSource.get_instruments<br/>data_source.py:190"]
    
    IdOrSyms["id_or_syms: Optional[Iterable[str]]"]
    Types["types: Optional[Iterable[INSTRUMENT_TYPE]]"]
    
    IdOrSymMap["_id_or_sym_instrument_map<br/>ChainMap(_id_instrument_map, _sym_instrument_map)"]
    GroupedInstruments["_grouped_instruments<br/>DefaultDict[INSTRUMENT_TYPE, List[Instrument]]"]
    
    GetInstruments --> IdOrSyms
    GetInstruments --> Types
    
    IdOrSyms --> IdOrSymMap
    Types --> GroupedInstruments
    
    IdInstrumentMap["_id_instrument_map<br/>Dict[str, Instrument]<br/>order_book_id lookup"]
    SymInstrumentMap["_sym_instrument_map<br/>Dict[str, Instrument]<br/>symbol lookup"]
    
    IdOrSymMap --> IdInstrumentMap
    IdOrSymMap --> SymInstrumentMap
```

The `BaseDataSource` ([rqalpha/data/base_data_source/data_source.py:88-199]()) maintains three internal data structures:

1. **`_id_instrument_map`**: Direct lookup by `order_book_id`
2. **`_sym_instrument_map`**: Direct lookup by `symbol`
3. **`_grouped_instruments`**: Type-grouped storage for bulk queries

These are unified via `_id_or_sym_instrument_map` (a `ChainMap`) for efficient dual-key lookup. The `get_instruments()` method ([rqalpha/data/base_data_source/data_source.py:190-199]()) supports two lookup modes:

- **By ID/Symbol**: Iterates `id_or_syms`, yields from `_id_or_sym_instrument_map`
- **By Type**: Iterates instrument types, yields all instruments of each type from `_grouped_instruments`

Sources: [rqalpha/data/base_data_source/data_source.py:88-199]()

---

## Instrument Lifecycle and Validation

### Listing Status Check Flow

```mermaid
graph TB
    Property["Property Call<br/>instrument.listing<br/>instrument.listed<br/>instrument.de_listed"]
    
    EnvTradingDt["Environment.get_instance().trading_dt"]
    
    ListingAt["listing_at(dt)<br/>Returns: listed_at(dt) and not de_listed_at(dt)"]
    ListedAt["listed_at(dt)<br/>Returns: listed_date <= dt"]
    DeListedAt["de_listed_at(dt)<br/>Futures: dt.date() > de_listed_date.date()<br/>Others: dt >= de_listed_date"]
    
    Property --> EnvTradingDt
    EnvTradingDt --> ListingAt
    EnvTradingDt --> ListedAt
    EnvTradingDt --> DeListedAt
    
    ListingAt --> ListedAt
    ListingAt --> DeListedAt
```

**Lifecycle Methods:**

- **`listing`** ([rqalpha/model/instrument.py:289-295]()): Check if instrument is currently trading (convenience property using `Environment.trading_dt`)
- **`listing_at(dt)`** ([rqalpha/model/instrument.py:320-326]()): Check if trading at specific datetime
- **`listed_at(dt)`** ([rqalpha/model/instrument.py:328-334]()): Check if already listed at datetime
- **`de_listed_at(dt)`** ([rqalpha/model/instrument.py:336-345]()): Check if already delisted at datetime (futures use date comparison, others use datetime)

**Special Date Handling:**

- Default delisted date is `2999-12-31` for active instruments ([rqalpha/model/instrument.py:37]())
- Continuous futures contracts have `listed_date = 1990-01-01` ([rqalpha/data/base_data_source/storages.py:135]())
- Date parsing handles `'0000-00-00'` and `None` as special values ([rqalpha/model/instrument.py:40-49]())

**Utility Methods:**

```python
# Days since IPO (returns -1 if delisted or not yet listed)
instrument.days_from_listed()  # [rqalpha/model/instrument.py:428-437]()

# Days until maturity (futures only, -1 for continuous contracts or delisted)
instrument.days_to_expire()  # [rqalpha/model/instrument.py:439-445]()
```

Sources: [rqalpha/model/instrument.py:289-445]()

---

## Summary Table: Key Classes and Methods

| Component | Location | Primary Responsibility |
|-----------|----------|------------------------|
| `Instrument` | [rqalpha/model/instrument.py:36]() | Core instrument model with metadata and type-specific properties |
| `INSTRUMENT_TYPE` | [rqalpha/const.py:147]() | Enumeration of all supported instrument types |
| `MARKET` | [rqalpha/const.py:219]() | Market region enumeration (CN, HK) |
| `EXCHANGE` | [rqalpha/const.py:197]() | Exchange enumeration (XSHE, XSHG, SHFE, etc.) |
| `FutureInfoStore` | [rqalpha/data/base_data_source/storages.py:66]() | Futures trading parameters and tick sizes |
| `load_instruments_from_pkl` | [rqalpha/data/base_data_source/storages.py:128]() | Deserializes instruments from bundle |
| `BaseDataSource.register_instruments` | [rqalpha/data/base_data_source/data_source.py:152]() | Populates internal instrument mappings |
| `BaseDataSource.get_instruments` | [rqalpha/data/base_data_source/data_source.py:190]() | Retrieves instruments by ID/symbol or type |
| `DataProxy.instrument` | [rqalpha/data/data_proxy.py:298]() | Cached single instrument lookup |
| `DataProxy.all_instruments` | [rqalpha/data/data_proxy.py:288]() | Type-filtered instrument list with date check |
| `DataProxy.get_future_contracts` | [rqalpha/data/data_proxy.py:318]() | Lists all contracts for futures underlying symbol |

---

## Related Systems

- **Data Bundle Generation**: See [Data Bundle System](#6.1) for instrument data acquisition and storage format
- **Trading APIs**: See [Stock Trading API](#5.1) and [Futures Trading API](#5.2) for instrument-specific order placement
- **Account Management**: See [Portfolio & Account Structure](#7.1) for how instruments map to account types
- **Trading Calendar**: See [Trading Calendar System](#6.3) for instrument-specific trading schedules

---

# Page: Order Execution & Simulation

# Order Execution & Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py](rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py](rqalpha/mod/rqalpha_mod_sys_simulation/mod.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



This document details RQAlpha's order execution and simulation system, which is responsible for processing trading orders and simulating market behavior during backtesting. The system handles order matching, price determination, slippage, and volume limitations to provide realistic simulation of market mechanics.

This page focuses on the execution engine and simulation mechanisms. For information about order creation and portfolio management, see [Account & Portfolio System](#5), and for performance analysis of trades, see [Performance Analysis](#7).

## System Overview

The order execution system in RQAlpha is primarily implemented as a mod (module) called `rqalpha_mod_sys_simulation`. This system is responsible for:

1. Simulating market behavior during backtests
2. Processing orders based on configurable matching rules
3. Applying realistic constraints like slippage and volume limitations
4. Generating trade events based on matched orders

The system supports different backtest frequencies (tick, 1m, 1d) and offers various matching methods to simulate different market conditions.

```mermaid
flowchart TD
    subgraph "Strategy Layer"
        Strategy["User Strategy"]
    end

    subgraph "Order Processing"
        Broker["Simulation Broker"]
        Matchers["Order Matchers"]
        SlippageModel["Slippage Model"]
    end

    subgraph "Event System"
        EventSource["Simulation Event Source"]
        EventBus["Event Bus"]
    end

    Strategy -->|"submit_order()"| Broker
    EventSource -->|"publishes events"| EventBus
    EventBus -->|"triggers"| Broker
    Broker -->|"routes to"| Matchers
    Matchers -->|"applies"| SlippageModel
    Matchers -->|"publishes TRADE events"| EventBus
    EventBus -->|"notifies"| Strategy
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py]()

## Broker Implementation

RQAlpha provides two types of brokers for simulation:

1. **SimulationBroker**: Fully simulates order execution with matching, slippage, etc.
2. **SignalBroker**: Simplified broker that converts orders directly to trades (skips matching)

### SimulationBroker

The `SimulationBroker` is the primary broker for backtesting. It:

- Manages pending orders
- Routes orders to appropriate matchers based on instrument type
- Processes events like ticks and bars to trigger matching
- Handles order cancellations

```mermaid
classDiagram
    class AbstractBroker {
        <<interface>>
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
    }
    
    class SimulationBroker {
        -_open_orders: List
        -_open_auction_orders: List
        -_matchers: Dict
        -_match_immediately: bool
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
        +before_trading()
        +after_trading()
        +on_bar(event)
        +on_tick(event)
        -_match()
    }
    
    class SignalBroker {
        +submit_order(order)
        +cancel_order(order)
        +get_open_orders()
        -_match()
    }
    
    AbstractBroker <|-- SimulationBroker
    AbstractBroker <|-- SignalBroker
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:36-186](), [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:35-129]()

When an order is submitted, the broker:

1. Validates the order
2. Adds it to open orders
3. Publishes an order creation event
4. Triggers matching immediately if configured to do so

The broker handles different types of orders based on the execution phase:
- Normal orders are added to `_open_orders`
- Open auction orders are added to `_open_auction_orders`
- Exercise orders are added to `_open_exercise_orders`

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:105-122]()

## Order Matching

The matching process is handled by different matcher implementations:

1. **DefaultBarMatcher**: Used for daily and minute bar data
2. **DefaultTickMatcher**: Used for tick data
3. **CounterPartyOfferMatcher**: Specialized matcher that simulates order book matching

### Matching Flow

The order matching process follows these general steps:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker as SimulationBroker
    participant Matcher as OrderMatcher
    participant EventBus
    participant Account

    Strategy->>Broker: submit_order(order)
    Broker->>EventBus: publish(ORDER_PENDING_NEW)
    Broker->>Broker: add to open_orders
    Broker->>EventBus: publish(ORDER_CREATION_PASS)
    
    alt match_immediately
        Broker->>Matcher: match(account, order)
        Matcher->>Matcher: determine_price()
        Matcher->>Matcher: apply_constraints()
        Matcher->>Account: calculate_commission()
        Matcher->>Order: fill(trade)
        Matcher->>EventBus: publish(TRADE)
    end
    
    EventBus->>Broker: BAR or TICK event
    Broker->>Matcher: update(event)
    Broker->>Matcher: match(account, order)
    Matcher->>Matcher: determine_price()
    Matcher->>Matcher: apply_constraints()
    Matcher->>Account: calculate_commission()
    Matcher->>Order: fill(trade)
    Matcher->>EventBus: publish(TRADE)
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:42-244](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:245-501]()

### Matching Types

RQAlpha supports multiple matching types to simulate different market conditions:

| Matching Type | Description | Applicable Frequencies |
|---------------|-------------|------------------------|
| `current_bar` | Uses current bar's closing price | Daily, Minute |
| `next_bar` | Uses next bar's opening price | Minute |
| `vwap` | Uses volume-weighted average price | Daily, Minute |
| `last` | Uses latest tick price | Tick |
| `best_own` | Uses best price on own side (bid for buy, ask for sell) | Tick |
| `best_counterparty` | Uses best price on counterparty side (ask for buy, bid for sell) | Tick |
| `counterparty_offer` | Progressive matching through order book levels | Tick |

The matching type is set in the configuration and determines the price at which orders are matched:

```mermaid
flowchart TD
    subgraph "Bar-based Matching"
        CB["current_bar"]
        NB["next_bar"]
        VWAP["vwap"]
    end

    subgraph "Tick-based Matching"
        LAST["last"]
        BO["best_own"]
        BC["best_counterparty"]
        CO["counterparty_offer"]
    end

    MT["Matching Type"] --> CB
    MT --> NB
    MT --> VWAP
    MT --> LAST
    MT --> BO
    MT --> BC
    MT --> CO

    CB -->|"Uses"| CurrentClose["Current Bar Close Price"]
    NB -->|"Uses"| NextOpen["Next Bar Open Price"]
    VWAP -->|"Uses"| VWAPCalc["Bar Turnover / Volume"]
    LAST -->|"Uses"| LastPrice["Latest Tick Price"]
    BO -->|"Uses"| BestOwn["Bid for Buy, Ask for Sell"]
    BC -->|"Uses"| BestCounter["Ask for Buy, Bid for Sell"]
    CO -->|"Uses"| MultiLevel["Level-by-Level Order Book"]
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-47](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:82-110]()

## Matching Constraints

The simulation applies various constraints to make the backtest more realistic:

### Price Limits

When enabled (`price_limit: True`), orders won't be filled if:
- For limit buy orders: the matching price is at or above the upper price limit
- For limit sell orders: the matching price is at or below the lower price limit
- For market orders: if the price hits the limit, the order is rejected

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:143-161](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:373-410]()

### Volume Limits

When enabled (`volume_limit: True`), orders are constrained by the trading volume:
- Each bar/tick has a maximum tradable volume (`volume_percent` of total volume)
- Orders exceeding this limit are partially filled or rejected (for market orders)
- This simulates the limited liquidity in real markets

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:170-192](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:412-452]()

### Liquidity Constraint

For tick-based backtesting, the `liquidity_limit` option prevents matching when there's no counterparty liquidity available:
- Buy orders can't be filled if there are no ask prices
- Sell orders can't be filled if there are no bid prices

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:379-383](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:398-410]()

### Inactive Security Constraint

When enabled (`inactive_limit: True`), orders for securities with no volume in the current bar will be canceled or not filled:

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:163-168]()

## Slippage Simulation

Slippage models simulate the price difference between expected execution price and actual fill price:

```mermaid
flowchart TD
    subgraph "Slippage Models"
        PRS["PriceRatioSlippage"]
        TSS["TickSizeSlippage"]
        Custom["Custom Slippage Model"]
    end

    SM["SlippageDecider"] --> PRS
    SM --> TSS
    SM --> Custom

    PRS -->|"Adjusts price by percentage"| Price
    TSS -->|"Adjusts price by tick count"| Price
    Custom -->|"Custom logic"| Price

    Price -->|"Affects"| Trade
```

The slippage setting affects how much the execution price deviates from the theoretical price:
- `PriceRatioSlippage`: Adjusts price by a percentage
- `TickSizeSlippage`: Adjusts price by a number of ticks
- Custom models can be implemented and configured

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:37-43](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:198](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:362]()

## Event-Driven Simulation

The order execution system is driven by the event system:

```mermaid
sequenceDiagram
    participant EventSource as SimulationEventSource
    participant EventBus
    participant Broker as SimulationBroker
    participant Matcher
    participant Strategy

    EventSource->>EventBus: BEFORE_TRADING
    EventBus->>Broker: BEFORE_TRADING
    Broker->>Strategy: before_trading()
    
    EventSource->>EventBus: BAR/TICK
    EventBus->>Broker: BAR/TICK
    Broker->>Matcher: update(event)
    Broker->>Matcher: match()
    Matcher->>EventBus: TRADE
    EventBus->>Strategy: handle_bar()/handle_tick()
    
    EventSource->>EventBus: AFTER_TRADING
    EventBus->>Broker: AFTER_TRADING
    Broker->>Broker: clear open orders
    Broker->>Strategy: after_trading()
```

### Event Source

The `SimulationEventSource` generates trading events based on the backtest configuration:
- For daily data: BEFORE_TRADING, OPEN_AUCTION, BAR, AFTER_TRADING events for each day
- For minute data: BEFORE_TRADING, OPEN_AUCTION, BAR (for each minute), AFTER_TRADING
- For tick data: BEFORE_TRADING, TICK (for each tick), AFTER_TRADING

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:29-202]()

### Event Processing

1. The broker subscribes to relevant events (BEFORE_TRADING, BAR, TICK, AFTER_TRADING)
2. When these events occur, the broker updates matchers and triggers matching
3. Events like TRADE are published when orders are filled
4. The broker cleans up orders at appropriate times (e.g., after trading)

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:55-62](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:138-182]()

## Configuration Options

The order execution and simulation system is highly configurable:

| Option | Description | Default |
|--------|-------------|---------|
| `signal` | Skip matching and convert orders directly to trades | False |
| `matching_type` | Method used for price matching | Depends on frequency |
| `price_limit` | Enforce price limits for orders | True |
| `liquidity_limit` | Prevent matching when no liquidity | False |
| `volume_limit` | Limit order size based on volume | True |
| `volume_percent` | Percentage of volume available for orders | 0.25 |
| `slippage_model` | Model used for slippage calculation | "PriceRatioSlippage" |
| `slippage` | Amount of slippage to apply | 0 |
| `inactive_limit` | Prevent trading when no volume | True |

These options can be set in the configuration file or via command-line arguments:

```
rqalpha run -f strategy.py --signal True --matching-type current_bar --slippage 0.001
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-47](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:62-111]()

## Signal Mode

RQAlpha provides a simplified "signal mode" for backtesting, which bypasses the matching process:

- When `signal: True` is set, the `SignalBroker` is used instead of `SimulationBroker`
- Orders are immediately converted to trades without going through matching
- Still applies slippage and price limit checks
- Useful for strategies that focus on signals rather than execution details

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:35-129](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:65-68]()

## System Architecture and Components

The following diagram shows the relationships between key components in the order execution system:

```mermaid
classDiagram
    class Environment {
        +broker
        +event_bus
        +price_board
        +set_broker()
        +set_event_source()
    }
    
    class AbstractBroker {
        <<interface>>
        +submit_order()
        +cancel_order()
        +get_open_orders()
    }
    
    class SimulationBroker {
        -_matchers
        -_open_orders
        +register_matcher()
        +on_bar()
        +on_tick()
        -_match()
    }
    
    class AbstractMatcher {
        <<interface>>
        +match()
        +update()
    }
    
    class DefaultBarMatcher {
        -_slippage_decider
        -_turnover
        -_volume_percent
        +match()
        +update()
    }
    
    class DefaultTickMatcher {
        -_slippage_decider
        -_turnover
        -_volume_percent
        +match()
        +update()
    }
    
    class CounterPartyOfferMatcher {
        -_a_volume
        -_b_volume
        -_a_price
        -_b_price
        +match()
        +update()
    }
    
    class SimulationEventSource {
        +events()
        -_get_trading_minutes()
    }
    
    Environment "1" --> "1" AbstractBroker
    AbstractBroker <|-- SimulationBroker
    AbstractMatcher <|-- DefaultBarMatcher
    AbstractMatcher <|-- DefaultTickMatcher
    DefaultTickMatcher <|-- CounterPartyOfferMatcher
    SimulationBroker "1" --> "*" AbstractMatcher
    Environment "1" --> "1" SimulationEventSource
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:36-186](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:33-664](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:29-202]()

## Order Execution Flow

The complete order execution flow is illustrated below:

```mermaid
flowchart TD
    subgraph "Order Creation"
        Strategy["User Strategy"] -->|"submit_order()"| Broker["SimulationBroker"]
        Broker -->|"validate"| Order["Order"]
        Broker -->|"publish"| CreationEvent["ORDER_CREATION_PASS Event"]
    end

    subgraph "Order Matching"
        EventBus["Event Bus"] -->|"BAR/TICK event"| Broker
        Broker -->|"match()"| Matcher["Appropriate Matcher"]
        Matcher -->|"get_deal_price()"| Price["Determine Price"]
        Price -->|"based on"| MatchingType["Matching Type"]
        Matcher -->|"apply"| Constraints["Constraints"]
        Constraints -->|"check"| PriceLimit["Price Limits"]
        Constraints -->|"check"| VolumeLimit["Volume Limits"]
        Constraints -->|"check"| InactiveLimit["Inactive Security"]
        Constraints -->|"check"| LiquidityLimit["Liquidity Limit"]
        Matcher -->|"apply"| Slippage["Slippage Model"]
        Matcher -->|"create"| Trade["Trade"]
        Matcher -->|"fill"| Order
        Matcher -->|"publish"| TradeEvent["TRADE Event"]
    end

    subgraph "Order Cleanup"
        EventBus -->|"AFTER_TRADING"| Broker
        Broker -->|"clear"| OpenOrders["Open Orders"]
    end

    Order -->|"status update"| EventBus
    TradeEvent -->|"notify"| Strategy
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:105-122](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:107-227](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:321-495]()

## Conclusion

The order execution and simulation system in RQAlpha provides a flexible and realistic way to simulate trading in backtests. By configuring the matching type, slippage, and various constraints, users can create simulations that closely match real-world trading conditions.

For more detailed information about specific components:
- See [Simulation Broker](#6.1) for details on the broker implementation
- See [Event System](#6.2) for more about the event-driven architecture

---

# Page: Simulation Broker

# Simulation Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py](rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py](rqalpha/mod/rqalpha_mod_sys_simulation/mod.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



## Purpose and Scope

The Simulation Broker is responsible for managing the order lifecycle in backtesting mode, including order submission, queuing, cancellation, matching delegation, and state persistence. This page documents `SimulationBroker` and `SignalBroker` classes, their order management strategies, and integration with the matching engine.

For details about the matching algorithms themselves, see [Order Matching Engine](#8.2). For event-driven architecture, see [Event System](#8.3). For order placement APIs, see [Trading API](#5).

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:1-187](), [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:1-127]()

---

## Broker Implementations

RQAlpha provides two broker implementations for backtesting:

| Broker Class | Mode | Order Queuing | Matching Strategy | Use Case |
|--------------|------|---------------|-------------------|----------|
| `SimulationBroker` | Standard | Yes, with order queues | Delegates to matcher based on `matching_type` | Realistic simulation with market microstructure |
| `SignalBroker` | Signal | No, immediate execution | Always fills at calculated price | Signal generation without execution details |

**Configuration:** Set `mod.sys_simulation.signal = True` to enable `SignalBroker`, otherwise `SimulationBroker` is used by default.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-48](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:65-68]()

---

## SimulationBroker Architecture

```mermaid
graph TB
    subgraph "SimulationBroker Core"
        Broker["SimulationBroker<br/>rqalpha/mod/.../simulation_broker.py"]
        OpenOrders["_open_orders: List[Tuple[Account, Order]]<br/>Regular trading orders"]
        AuctionOrders["_open_auction_orders: List[Tuple[Account, Order]]<br/>Open auction orders"]
        ExerciseOrders["_open_exercise_orders: List[Tuple[Account, Order]]<br/>Option exercise orders"]
    end
    
    subgraph "Matcher Registry"
        MatcherCache["_matchers: Dict[INSTRUMENT_TYPE, AbstractMatcher]<br/>Cached by instrument type"]
        GetMatcher["_get_matcher(order_book_id)<br/>LRU cached lookup"]
        BarMatcher["DefaultBarMatcher"]
        TickMatcher["DefaultTickMatcher"]
        CounterParty["CounterPartyOfferMatcher"]
    end
    
    subgraph "Event Handlers"
        BeforeTrading["before_trading()<br/>EVENT.BEFORE_TRADING"]
        OnBar["on_bar()<br/>EVENT.BAR"]
        OnTick["on_tick()<br/>EVENT.TICK"]
        AfterTrading["after_trading()<br/>EVENT.AFTER_TRADING"]
        PreSettlement["pre_settlement()<br/>EVENT.PRE_SETTLEMENT"]
    end
    
    subgraph "Order Operations"
        Submit["submit_order(order)"]
        Cancel["cancel_order(order)"]
        Match["_match(order_book_id=None)"]
        GetOpen["get_open_orders(order_book_id=None)"]
    end
    
    subgraph "State Persistence"
        GetState["get_state()<br/>Serialize to JSON"]
        SetState["set_state(state)<br/>Deserialize from JSON"]
    end
    
    Submit --> OpenOrders
    Submit --> AuctionOrders
    Submit --> ExerciseOrders
    
    OpenOrders --> Match
    AuctionOrders --> Match
    Match --> GetMatcher
    GetMatcher --> MatcherCache
    MatcherCache --> BarMatcher
    MatcherCache --> TickMatcher
    MatcherCache --> CounterParty
    
    BeforeTrading --> OpenOrders
    OnBar --> Match
    OnTick --> Match
    AfterTrading --> OpenOrders
    PreSettlement --> ExerciseOrders
    
    GetState --> OpenOrders
    GetState --> AuctionOrders
    SetState --> OpenOrders
    SetState --> AuctionOrders
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:36-187]()

---

## Order Lifecycle and State Management

### Order Submission Flow

```mermaid
sequenceDiagram
    participant API as "Trading API"
    participant Broker as "SimulationBroker"
    participant EventBus as "EventBus"
    participant Queue as "Order Queue"
    participant Matcher as "Matcher"
    
    API->>Broker: submit_order(order)
    Broker->>Broker: _check_subscribe(order)
    Broker->>EventBus: EVENT.ORDER_PENDING_NEW
    
    alt Order is final (rejected/cancelled)
        Broker-->>API: return
    else Order is EXERCISE
        Broker->>Queue: _open_exercise_orders.append()
    else In OPEN_AUCTION phase
        Broker->>Queue: _open_auction_orders.append()
    else Regular trading
        Broker->>Queue: _open_orders.append()
    end
    
    Broker->>Broker: order.active()
    Broker->>EventBus: EVENT.ORDER_CREATION_PASS
    
    alt _match_immediately == True
        Broker->>Matcher: _match()
        Matcher->>Matcher: matcher.match(account, order, open_auction)
    end
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:105-123]()

### Order Queues

The broker maintains three separate queues for different order types:

**`_open_orders`:** Regular trading orders submitted during normal trading hours. These are matched on BAR/TICK events according to the configured `matching_type`.

**`_open_auction_orders`:** Orders submitted during the `EXECUTION_PHASE.OPEN_AUCTION` phase. These are matched separately with `open_auction=True` flag, typically using opening prices.

**`_open_exercise_orders`:** Option exercise orders with `POSITION_EFFECT.EXERCISE`. These are matched during `PRE_SETTLEMENT` phase.

Each queue stores tuples of `(Account, Order)` to associate orders with their originating accounts.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:45-47](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:115-118]()

### Matching Modes

The broker supports two matching timing modes based on `matching_type` configuration:

**Immediate Matching:** When `matching_type` is `CURRENT_BAR_CLOSE` or `VWAP`, the `_match_immediately` flag is set to `True`. Orders are matched immediately after submission without waiting for the next event.

```python
self._match_immediately = mod_config.matching_type in [
    MATCHING_TYPE.CURRENT_BAR_CLOSE, 
    MATCHING_TYPE.VWAP
]
```

**Deferred Matching:** For `NEXT_BAR_OPEN` and tick-based matching types (`NEXT_TICK_LAST`, `NEXT_TICK_BEST_OWN`, `NEXT_TICK_BEST_COUNTERPARTY`, `COUNTERPARTY_OFFER`), orders are queued and matched on subsequent BAR/TICK events.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:43-44](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:121-122]()

---

## Event-Driven Order Processing

### Event Handler Responsibilities

| Event | Handler | Action |
|-------|---------|--------|
| `EVENT.BEFORE_TRADING` | `before_trading()` | Reactivate all pending orders and publish `ORDER_CREATION_PASS` |
| `EVENT.BAR` | `on_bar()` | Update all matchers, then invoke `_match()` for all queued orders |
| `EVENT.TICK` | `on_tick()` | Update matcher for specific `order_book_id`, then match orders for that instrument |
| `EVENT.AFTER_TRADING` | `after_trading()` | Reject all unfilled orders with "Market close" reason, clear `_open_orders` |
| `EVENT.PRE_SETTLEMENT` | `pre_settlement()` | Match and clear all exercise orders |

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:56-63](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:138-178]()

### Matching Logic

The `_match()` method processes queued orders:

```mermaid
graph TB
    Start["_match(order_book_id=None)"] --> Filter["Filter: not final AND<br/>matches order_book_id if specified"]
    Filter --> OpenLoop["For each (account, order) in _open_orders"]
    Filter --> AuctionLoop["For each (account, order) in _open_auction_orders"]
    
    OpenLoop --> GetMatcher1["_get_matcher(order.order_book_id)"]
    GetMatcher1 --> Match1["matcher.match(account, order, open_auction=False)"]
    
    AuctionLoop --> GetMatcher2["_get_matcher(order.order_book_id)"]
    GetMatcher2 --> Match2["matcher.match(account, order, open_auction=True)"]
    
    Match1 --> Collect["Collect final orders<br/>(FILLED/REJECTED/CANCELLED)"]
    Match2 --> Collect
    
    Collect --> Separate["Separate final from non-final"]
    Separate --> ClearAuction["Clear _open_auction_orders"]
    Separate --> UpdateOpen["Update _open_orders<br/>(non-final only)"]
    
    UpdateOpen --> PublishEvents["For final orders:<br/>Publish ORDER_UNSOLICITED_UPDATE"]
```

**Key Implementation Details:**

1. **Partial Matching:** Orders can be partially filled across multiple matching attempts. The matcher updates `order.unfilled_quantity` after each fill.

2. **Auction Clearing:** `_open_auction_orders` is always cleared after matching, moving unfilled orders to `_open_orders` for regular trading.

3. **Selective Matching:** When `order_book_id` is specified (tick mode), only orders for that instrument are matched, improving performance.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:168-182]()

---

## Matcher Selection and Registration

### Matcher Lookup Strategy

The broker uses a cached lookup mechanism to select the appropriate matcher for each order:

```python
@lru_cache(1024)
def _get_matcher(self, order_book_id):
    instrument_type = self._env.data_proxy.instrument(order_book_id).type
    try:
        return self._matchers[instrument_type]
    except KeyError:
        if self._env.config.base.frequency == "tick":
            return self._matchers.setdefault(
                instrument_type, DefaultTickMatcher(self._env, self._mod_config)
            )
        else:
            return self._matchers.setdefault(
                instrument_type, DefaultBarMatcher(self._env, self._mod_config)
            )
```

**Matching Type to Matcher Mapping:**

| Frequency | Default Matcher | Alternative |
|-----------|----------------|-------------|
| `"1d"` or `"1m"` | `DefaultBarMatcher` | - |
| `"tick"` | `DefaultTickMatcher` | `CounterPartyOfferMatcher` (if `matching_type == COUNTERPARTY_OFFER`) |

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:65-76](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:51-53]()

### Custom Matcher Registration

The broker provides `register_matcher()` for custom matcher implementations:

```python
def register_matcher(self, instrument_type, matcher):
    # type: (INSTRUMENT_TYPE, AbstractMatcher) -> None
    self._matchers[instrument_type] = matcher
```

This allows mods or advanced users to override matching behavior for specific instrument types without modifying the broker.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:77-79]()

---

## Order Cancellation

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant Broker as "SimulationBroker"
    participant EventBus as "EventBus"
    participant Queue as "_open_orders"
    
    User->>Broker: cancel_order(order)
    Broker->>Broker: account = get_account(order_book_id)
    Broker->>EventBus: EVENT.ORDER_PENDING_CANCEL
    Broker->>Broker: order.mark_cancelled("cancelled by user")
    Broker->>EventBus: EVENT.ORDER_CANCELLATION_PASS
    
    Broker->>Queue: _open_orders.remove((account, order))
    
    Note over Broker,Queue: If order not in queue,<br/>ValueError is caught and ignored
```

**Important Notes:**

- Only orders in `_open_orders` can be cancelled. Auction and exercise orders cannot be cancelled once submitted.
- The broker publishes both `ORDER_PENDING_CANCEL` and `ORDER_CANCELLATION_PASS` events for tracking.
- If the order is not found in the queue (already filled/rejected), the `ValueError` is silently caught.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:124-137]()

---

## State Persistence

The `SimulationBroker` implements the `Persistable` interface for strategy state recovery:

### Serialization

```python
def get_state(self):
    return jsonpickle.dumps({
        'open_orders': [o.get_state() for account, o in self._open_orders],
        "open_auction_orders": [o.get_state() for account, o in self._open_auction_orders],
    }).encode('utf-8')
```

**What is Persisted:**
- All pending orders in `_open_orders`
- All pending orders in `_open_auction_orders`
- Each order's complete state (via `Order.get_state()`)

**Not Persisted:**
- Exercise orders (assumed to be processed immediately)
- Matcher internal state (reconstructed on load)

### Deserialization

```python
def set_state(self, state):
    def _account_order_from_state(order_state):
        o = Order()
        o.set_state(order_state)
        account = self._env.get_account(o.order_book_id)
        return account, o
    
    value = jsonpickle.loads(state.decode('utf-8'))
    self._open_orders = [_account_order_from_state(v) for v in value["open_orders"]]
    self._open_auction_orders = [_account_order_from_state(v) for v in value.get("open_auction_orders", [])]
```

The broker reconstructs the `(Account, Order)` tuples by looking up the account from the environment based on each order's `order_book_id`.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:88-104]()

---

## SignalBroker: Simplified Execution

`SignalBroker` provides a streamlined alternative for signal-based strategies that don't require realistic order execution simulation:

### Key Differences from SimulationBroker

| Feature | SimulationBroker | SignalBroker |
|---------|------------------|--------------|
| Order Queuing | Yes, multiple queues | No queuing |
| Matching Delay | Configurable (immediate/deferred) | Immediate |
| Partial Fills | Supported | Always full fill |
| Order Cancellation | Supported | Not supported |
| Volume Limits | Enforced | Not enforced |
| Price Limits | Enforced | Enforced |

### SignalBroker Execution Flow

```mermaid
sequenceDiagram
    participant API as "Trading API"
    participant Broker as "SignalBroker"
    participant PriceBoard as "PriceBoard"
    participant Slippage as "SlippageDecider"
    participant EventBus as "EventBus"
    
    API->>Broker: submit_order(order)
    Broker->>EventBus: EVENT.ORDER_PENDING_NEW
    
    alt Order already final
        Broker-->>API: return
    end
    
    Broker->>Broker: order.active()
    Broker->>EventBus: EVENT.ORDER_CREATION_PASS
    
    Broker->>PriceBoard: get_last_price(order_book_id)
    
    alt Invalid price or listed date
        Broker->>Broker: order.mark_rejected(reason)
        Broker->>EventBus: EVENT.ORDER_UNSOLICITED_UPDATE
        Broker-->>API: return
    end
    
    alt LIMIT order
        Broker->>Broker: deal_price = order.frozen_price
    else ALGO order
        Broker->>Broker: deal_price = get_algo_bar()
    else MARKET order
        Broker->>Broker: deal_price = last_price
    end
    
    alt price_limit enabled AND at limit
        Broker->>Broker: order.mark_rejected("limit_up/down")
        Broker->>EventBus: EVENT.ORDER_UNSOLICITED_UPDATE
        Broker-->>API: return
    end
    
    Broker->>Slippage: get_trade_price(order, deal_price)
    Broker->>Broker: Create Trade (full quantity)
    Broker->>Broker: order.fill(trade)
    Broker->>EventBus: EVENT.TRADE
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:35-127]()

### Signal Mode Use Cases

**When to use SignalBroker:**
- Generating trading signals without execution modeling
- Rapid strategy prototyping
- Alpha research where execution details are secondary
- Strategies designed for delegation to external execution systems

**When to use SimulationBroker:**
- Realistic backtesting with market microstructure
- Strategies sensitive to execution quality
- Performance attribution including slippage and market impact
- Testing execution algorithms

**Configuration:**

```yaml
mod:
  sys_simulation:
    signal: true  # Enable SignalBroker
```

Or via CLI:

```bash
rqalpha run -f strategy.py --signal
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:20-21](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:64-70]()

---

## Configuration Reference

The simulation broker behavior is controlled via `mod.sys_simulation` configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `signal` | bool | `False` | Enable `SignalBroker` instead of `SimulationBroker` |
| `matching_type` | str | `None` | Matching strategy: `"current_bar"`, `"next_bar"`, `"vwap"`, `"last"`, `"best_own"`, `"best_counterparty"`, `"counterparty_offer"` |
| `price_limit` | bool | `True` | Reject orders at limit up/down prices |
| `liquidity_limit` | bool | `False` | Reject orders when orderbook has no liquidity (tick mode only) |
| `volume_limit` | bool | `True` | Limit fills to percentage of market volume |
| `volume_percent` | float | `0.25` | Max fill as fraction of bar/tick volume |
| `slippage_model` | str | `"PriceRatioSlippage"` | Slippage model class |
| `slippage` | float | `0` | Slippage parameter value |
| `inactive_limit` | bool | `True` | Reject orders when bar volume is zero (bar mode only) |
| `management_fee` | list | `[]` | Daily account management fees: `[("STOCK", 0.0001), ...]` |

**Matching Type Auto-Selection:**

When `matching_type = None`, the broker selects a default based on frequency:
- `"1d"` or `"1m"`: `CURRENT_BAR_CLOSE`
- `"tick"`: `NEXT_TICK_LAST`

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-48](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:83-110]()

---

## Integration with Environment

The broker is registered with the `Environment` singleton during mod initialization:

```python
class SimulationMod(AbstractMod):
    def start_up(self, env, mod_config):
        # ... validation and configuration ...
        
        if mod_config.signal:
            env.set_broker(SignalBroker(env, mod_config))
        else:
            env.set_broker(SimulationBroker(env, mod_config))
        
        event_source = SimulationEventSource(env)
        env.set_event_source(event_source)
```

The broker is accessed throughout the system via:

```python
broker = Environment.get_instance().broker
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:34-74]()

---

## Order Validation Flow

Before orders reach the broker, they pass through frontend validators registered by various mods:

```mermaid
graph LR
    API["Trading API"] --> Validators["Frontend Validators"]
    Validators --> OrderStyle["OrderStyleValidator"]
    Validators --> Cash["CashValidator"]
    Validators --> Position["PositionValidator"]
    Validators --> Custom["Custom Validators"]
    
    OrderStyle --> Broker["Broker.submit_order()"]
    Cash --> Broker
    Position --> Broker
    Custom --> Broker
    
    Broker --> Queue["Order Queues"]
```

The `SimulationMod` automatically registers `OrderStyleValidator` to ensure order styles are compatible with the configured frequency:

```python
from .validator import OrderStyleValidator
env.add_frontend_validator(OrderStyleValidator(env.config.base.frequency))
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:76-77]()

---

## Open Orders Query

The broker provides `get_open_orders()` for querying pending orders:

```python
def get_open_orders(self, order_book_id=None):
    if order_book_id is None:
        return [order for account, order in chain(self._open_orders, self._open_auction_orders)]
    else:
        return [order for account, order in chain(self._open_orders, self._open_auction_orders) 
                if order.order_book_id == order_book_id]
```

**Behavior:**
- Returns a list of `Order` objects (without account information)
- Combines both `_open_orders` and `_open_auction_orders`
- Excludes `_open_exercise_orders` (assumed to be processed immediately)
- If `order_book_id` is specified, filters to that instrument only

**Usage in Strategies:**

```python
# Get all open orders
open_orders = get_open_orders()

# Get open orders for specific instrument
open_orders_aapl = get_open_orders('000001.XSHE')
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:81-86]()

---

## Summary

The Simulation Broker system provides two execution modes:

1. **SimulationBroker**: Full-featured simulation with order queuing, configurable matching timing, partial fills, and realistic market constraints. Suitable for production-grade backtesting.

2. **SignalBroker**: Simplified execution model for signal generation, with immediate full fills and no order management overhead. Suitable for alpha research and rapid prototyping.

Both brokers integrate with the matcher system (documented in [Order Matching Engine](#8.2)) for price determination and constraint enforcement, and participate in the event-driven architecture (documented in [Event System](#8.3)) for coordinated order lifecycle management.

**Key Design Patterns:**

- **Strategy Pattern**: Multiple broker implementations (`SimulationBroker`, `SignalBroker`) behind `AbstractBroker` interface
- **Factory Pattern**: Matcher selection via `_get_matcher()` with lazy instantiation
- **Observer Pattern**: Event-driven lifecycle hooks (`BEFORE_TRADING`, `BAR`, `TICK`, etc.)
- **State Pattern**: Order state transitions managed through `Order` class methods
- **Memento Pattern**: State persistence via `get_state()`/`set_state()` for crash recovery

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:1-187](), [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py:1-127](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:1-121]()

---

# Page: Order Matching Engine

# Order Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py](rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py](rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py](rqalpha/mod/rqalpha_mod_sys_simulation/mod.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/signal_broker.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py](rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)

</details>



## Purpose and Scope

This document details the order matching engine implementations in RQAlpha's simulation system. It covers the matching algorithms, constraints, and slippage models that determine how orders are converted into trades during backtesting.

For information about order lifecycle management and broker implementations, see [Simulation Broker](#8.1). For event-driven architecture and event types, see [Event System](#8.3). For trading API functions that create orders, see [Trading API](#5).

## Overview

The order matching engine is responsible for simulating realistic order execution during backtesting. When the broker receives orders from the strategy, it queues them and delegates matching to the appropriate `Matcher` implementation based on instrument type and configuration.

```mermaid
graph TB
    subgraph "Broker Layer"
        Broker["SimulationBroker"]
        OrderQueue["Order Queues<br/>_open_orders<br/>_open_auction_orders"]
    end
    
    subgraph "Matcher Selection"
        GetMatcher["_get_matcher(order_book_id)"]
        MatcherRegistry["_matchers<br/>Dict[INSTRUMENT_TYPE, AbstractMatcher]"]
    end
    
    subgraph "Matcher Implementations"
        BarMatcher["DefaultBarMatcher<br/>Bar-based matching"]
        TickMatcher["DefaultTickMatcher<br/>Tick-based matching"]
        CounterpartyMatcher["CounterPartyOfferMatcher<br/>Order book matching"]
    end
    
    subgraph "Matching Components"
        DealPriceDecider["Deal Price Decider<br/>CURRENT_BAR_CLOSE<br/>VWAP<br/>NEXT_BAR_OPEN<br/>NEXT_TICK_LAST<br/>etc."]
        Constraints["Constraints<br/>price_limit<br/>volume_limit<br/>inactive_limit<br/>liquidity_limit"]
        Slippage["SlippageDecider<br/>PriceRatioSlippage<br/>TickSizeSlippage"]
    end
    
    subgraph "Output"
        Trade["Trade Object<br/>price<br/>amount<br/>close_today_amount"]
        Events["Event Bus<br/>EVENT.TRADE"]
    end
    
    Broker --> OrderQueue
    OrderQueue -->|"match(account, order, open_auction)"| GetMatcher
    GetMatcher --> MatcherRegistry
    MatcherRegistry -->|frequency='tick'| TickMatcher
    MatcherRegistry -->|frequency='1m'/'1d'| BarMatcher
    MatcherRegistry -->|COUNTERPARTY_OFFER| CounterpartyMatcher
    
    BarMatcher --> DealPriceDecider
    TickMatcher --> DealPriceDecider
    CounterpartyMatcher --> DealPriceDecider
    
    DealPriceDecider --> Constraints
    Constraints --> Slippage
    Slippage --> Trade
    Trade --> Events
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:48-55](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:65-79]()

## Matching Strategies

RQAlpha supports multiple matching strategies through the `MATCHING_TYPE` enumeration. The appropriate strategy is selected based on backtest frequency (bar vs tick) and user configuration.

| Matching Type | Frequency | Description | Deal Price |
|--------------|-----------|-------------|------------|
| `CURRENT_BAR_CLOSE` | Bar (1d/1m) | Match at current bar's close price | `bar.close` |
| `VWAP` | Bar (1d/1m) | Match at volume-weighted average price | `bar.total_turnover / bar.volume / contract_multiplier` |
| `NEXT_BAR_OPEN` | Bar (1m only) | Match at next bar's open price | `bar.open` |
| `NEXT_TICK_LAST` | Tick | Match at last price | `tick.last` |
| `NEXT_TICK_BEST_OWN` | Tick | Match at own best price (bid for buy, ask for sell) | `tick.b1` or `tick.a1` |
| `NEXT_TICK_BEST_COUNTERPARTY` | Tick | Match at counterparty best price | `tick.a1` for buy, `tick.b1` for sell |
| `COUNTERPARTY_OFFER` | Tick | Match against order book levels progressively | Order book prices |

**Sources:** [rqalpha/const.py:83-91](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:68-74](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:272-283]()

## Matcher Implementations

### AbstractMatcher Interface

All matchers implement the `AbstractMatcher` interface, which defines two core methods:

```python
class AbstractMatcher:
    def match(self, account, order, open_auction):
        # type: (Account, Order, bool) -> None
        raise NotImplementedError

    def update(self, event):
        raise NotImplementedError
```

- `match(account, order, open_auction)`: Attempts to match an order, creating trades if conditions are met
- `update(event)`: Updates matcher state when market data events occur (BAR/TICK)

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:48-54]()

### DefaultBarMatcher

`DefaultBarMatcher` handles order matching for bar-based backtesting (daily and minute frequencies). It supports three deal price deciders selected via `matching_type` configuration.

```mermaid
graph TB
    Match["match(account, order, open_auction)"]
    
    subgraph "1. Determine Deal Price"
        GetDealPrice["_get_deal_price(order, open_auction)"]
        CurrentBar["CURRENT_BAR_CLOSE:<br/>bar.close"]
        Vwap["VWAP:<br/>bar.total_turnover / bar.volume"]
        NextBar["NEXT_BAR_OPEN:<br/>bar.open"]
        OpenAuction["open_auction=True:<br/>_open_auction_deal_price_decider"]
    end
    
    subgraph "2. Validate Deal Price"
        ValidPrice["is_valid_price(deal_price)"]
        ListedDate["Check listed_date"]
        RejectNoData["Reject if no data"]
    end
    
    subgraph "3. Apply Constraints"
        LimitOrder["ORDER_TYPE.LIMIT:<br/>Check price vs deal_price"]
        PriceLimit["price_limit:<br/>Check limit_up/limit_down"]
        InactiveLimit["inactive_limit:<br/>Reject if bar.volume == 0"]
        VolumeLimit["volume_limit:<br/>Limit fill to volume_percent"]
    end
    
    subgraph "4. Calculate Fill"
        CalcFill["fill = min(unfilled_quantity, volume_limit)"]
        CalcCloseToday["calc_close_today_amount"]
        ApplySlippage["_slippage_decider.get_trade_price"]
    end
    
    subgraph "5. Create Trade"
        CreateTrade["Trade.__from_create__"]
        OrderFill["order.fill(trade)"]
        PublishEvent["publish_event(EVENT.TRADE)"]
    end
    
    Match --> GetDealPrice
    GetDealPrice --> CurrentBar
    GetDealPrice --> Vwap
    GetDealPrice --> NextBar
    GetDealPrice --> OpenAuction
    
    CurrentBar --> ValidPrice
    Vwap --> ValidPrice
    NextBar --> ValidPrice
    OpenAuction --> ValidPrice
    
    ValidPrice -->|Invalid| ListedDate
    ValidPrice -->|Valid| LimitOrder
    ListedDate --> RejectNoData
    
    LimitOrder --> PriceLimit
    PriceLimit --> InactiveLimit
    InactiveLimit --> VolumeLimit
    
    VolumeLimit --> CalcFill
    CalcFill --> CalcCloseToday
    CalcCloseToday --> ApplySlippage
    
    ApplySlippage --> CreateTrade
    CreateTrade --> OrderFill
    OrderFill --> PublishEvent
```

**Key Features:**

- **Deal Price Deciders** ([matcher.py:68-97]()):
  - `_current_bar_close_decider`: Uses `bar.close`
  - `_vwap_decider`: Calculates `bar.total_turnover / bar.volume / contract_multiplier`
  - `_next_bar_open_decider`: Uses `bar.open`
  - `_open_auction_deal_price_decider`: Uses open auction bar's open price

- **Volume Tracking** ([matcher.py:60-61]()): 
  - `_turnover` dict tracks cumulative matched volume per instrument within each bar
  - Reset via `update()` method when new bar arrives

- **Market Order Cancellation** ([matcher.py:232-242]()): 
  - If market order cannot be fully filled due to volume limit, remaining quantity is cancelled

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:57-246]()

### DefaultTickMatcher

`DefaultTickMatcher` handles tick-based backtesting with more granular price discovery and liquidity constraints.

```mermaid
graph TB
    Match["match(account, order, open_auction)"]
    
    subgraph "State Management"
        LastTick["_last_tick<br/>Dict[str, TickObject]"]
        CurTick["_cur_tick<br/>Dict[str, TickObject]"]
        GetLastTick["_get_last_tick(order_book_id)<br/>Handles missing ticks"]
    end
    
    subgraph "Deal Price Selection"
        CallAuction["During call_auction:<br/>tick.last"]
        NextTickLast["NEXT_TICK_LAST:<br/>tick.last"]
        BestOwn["NEXT_TICK_BEST_OWN:<br/>tick.b1 (buy) or tick.a1 (sell)"]
        BestCounterparty["NEXT_TICK_BEST_COUNTERPARTY:<br/>tick.a1 (buy) or tick.b1 (sell)"]
    end
    
    subgraph "Tick-Specific Constraints"
        LiquidityLimit["liquidity_limit:<br/>Check tick.a1/b1 != 0"]
        VolumeCalc["volume = cur_tick.volume - last_tick.volume"]
        VolumeLimitTick["volume_limit:<br/>round(volume * volume_percent)"]
    end
    
    subgraph "Trade Creation"
        ApplySlippage["Slippage applied<br/>(except during call_auction)"]
        CreateTrade["Trade.__from_create__"]
        UpdateTurnover["_turnover[order_book_id] += fill"]
    end
    
    Match --> CurTick
    CurTick -->|"instrument.during_call_auction"| CallAuction
    CurTick -->|"Regular trading"| NextTickLast
    CurTick --> BestOwn
    CurTick --> BestCounterparty
    
    CallAuction --> LiquidityLimit
    NextTickLast --> LiquidityLimit
    BestOwn --> LiquidityLimit
    BestCounterparty --> LiquidityLimit
    
    LiquidityLimit --> GetLastTick
    GetLastTick --> VolumeCalc
    VolumeCalc --> VolumeLimitTick
    
    VolumeLimitTick --> ApplySlippage
    ApplySlippage --> CreateTrade
    CreateTrade --> UpdateTurnover
```

**Key Features:**

- **Tick State Management** ([matcher.py:264-268]()):
  - Maintains `_last_tick` and `_cur_tick` dictionaries
  - `_get_last_tick()` retrieves previous tick, handling missing data by querying history

- **Call Auction Handling** ([matcher.py:338-342]()):
  - During call auction periods (determined by `instrument.during_call_auction()`), always uses `tick.last` price
  - Automatically enables volume limit for call auction matching

- **Volume Calculation** ([matcher.py:413-417]()):
  - Calculates incremental volume: `cur_tick.volume - last_tick.volume`
  - For first tick of day, uses `cur_tick.volume` directly

- **Liquidity Constraint** ([matcher.py:380-405]()):
  - `liquidity_limit=True` checks if counterparty has offers (`tick.a1` or `tick.b1`)
  - Rejects orders when no liquidity exists on the counterparty side

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:248-494]()

### CounterPartyOfferMatcher

`CounterPartyOfferMatcher` extends `DefaultTickMatcher` to provide level-by-level order book matching, simulating progressive consumption of order book levels.

```mermaid
graph TB
    Match["match(account, order, open_auction)"]
    
    subgraph "Order Book State"
        PreTick["_pre_tick listener:<br/>Extract tick.asks/bids"]
        AVol["_a_volume[order_book_id]<br/>Ask volumes by level"]
        BVol["_b_volume[order_book_id]<br/>Bid volumes by level"]
        APrice["_a_price[order_book_id]<br/>Ask prices by level"]
        BPrice["_b_price[order_book_id]<br/>Bid prices by level"]
    end
    
    subgraph "Level Selection"
        PopVolume["_pop_volume_and_price(order)<br/>Remove exhausted levels"]
        SelectLevel["BUY: use _a_volume[0]/_a_price[0]<br/>SELL: use _b_volume[0]/_b_price[0]"]
    end
    
    subgraph "Progressive Matching"
        CalcFill["fill = min(unfilled_quantity, volume_limit, level_volume)"]
        UpdateLevel["Decrement level volume:<br/>_a_volume[0] -= fill"]
        Recursive["if unfilled_quantity > 0:<br/>match(account, order, open_auction)"]
    end
    
    subgraph "Trade Creation"
        CreateTrade["Trade at matching_price<br/>(no slippage)"]
        PublishEvent["publish_event(EVENT.TRADE)"]
    end
    
    Match --> PopVolume
    PopVolume --> PreTick
    PreTick --> AVol
    PreTick --> BVol
    PreTick --> APrice
    PreTick --> BPrice
    
    AVol --> SelectLevel
    BVol --> SelectLevel
    APrice --> SelectLevel
    BPrice --> SelectLevel
    
    SelectLevel --> CalcFill
    CalcFill --> UpdateLevel
    UpdateLevel --> CreateTrade
    CreateTrade --> PublishEvent
    
    PublishEvent --> Recursive
```

**Key Features:**

- **Order Book Tracking** ([matcher.py:648-654]()):
  - Listens to `EVENT.TICK` via `_pre_tick()` to extract ask/bid volumes and prices
  - Maintains lists of prices and volumes for each level

- **Level-by-Level Matching** ([matcher.py:520-540]()):
  - For buy orders, consumes ask levels starting from best ask
  - For sell orders, consumes bid levels starting from best bid
  - Uses actual order book prices (no slippage applied)

- **Progressive Consumption** ([matcher.py:618-633]()):
  - Decrements volume at current level after each fill
  - Recursively calls `match()` to consume next level if order remains unfilled
  - `_pop_volume_and_price()` removes exhausted levels (volume == 0)

- **Market Order Handling** ([matcher.py:625-631]()):
  - Market orders fill at counterparty best price
  - Remaining unfilled quantity is cancelled after consuming available levels

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:496-655]()

## Matching Constraints

The matching engine enforces multiple constraints to simulate realistic market conditions. These constraints are configured via `mod_config` and can be selectively enabled/disabled.

### Price Limit Constraint

The `price_limit` constraint prevents matching when prices reach limit up/down thresholds, simulating trading halts at price limits.

| Configuration | Description | Behavior |
|--------------|-------------|----------|
| `price_limit=True` | Enable constraint | LIMIT orders don't match if price hits limit; MARKET orders rejected with reason |
| `price_limit=False` | Disable constraint | All orders match regardless of limit prices |

**Implementation:**

```mermaid
graph LR
    Check["_price_reaches_limit(order_book_id, side, deal_price, price_board)"]
    GetLimit["SIDE.BUY: price_board.get_limit_up()<br/>SIDE.SELL: price_board.get_limit_down()"]
    Compare["math.isclose(deal_price, limit_price)<br/>or deal_price >= limit_price (BUY)<br/>or deal_price <= limit_price (SELL)"]
    
    LimitOrder["ORDER_TYPE.LIMIT:<br/>Return (no fill)"]
    MarketOrder["ORDER_TYPE.MARKET:<br/>Reject with reason"]
    
    Check --> GetLimit
    GetLimit --> Compare
    Compare -->|Limit hit| LimitOrder
    Compare -->|Limit hit| MarketOrder
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:37-45](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:150-166](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:371-392]()

### Volume Limit Constraint

The `volume_limit` constraint prevents matching more than a percentage of the bar/tick's market volume, simulating market impact.

**Configuration:**
- `volume_limit=True`: Enable constraint
- `volume_percent=0.25`: Default 25% of market volume per bar/tick

**Bar Matching Logic** ([matcher.py:175-196]()):

```python
volume = bar.volume
volume_limit = round(volume * self._volume_percent) - self._turnover[order_book_id]
volume_limit = (volume_limit // instrument.round_lot) * instrument.round_lot
fill = min(order.unfilled_quantity, volume_limit)
```

**Tick Matching Logic** ([matcher.py:413-443]()):

```python
volume = cur_tick.volume - last_tick.volume  # Incremental volume
volume_limit = round(volume * self._volume_percent) - self._turnover[order_book_id]
volume_limit = (volume_limit // instrument.round_lot) * instrument.round_lot
fill = min(order.unfilled_quantity, volume_limit)
```

**Key Details:**
- Volume is rounded down to `instrument.round_lot` (typically 100 shares for stocks)
- `_turnover` accumulates matched volume within the current bar/tick
- Market orders are cancelled if remaining quantity exceeds volume limit

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:175-196](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:407-446]()

### Inactive Limit Constraint

The `inactive_limit` constraint prevents matching when the bar has zero volume, indicating no market activity.

**Configuration:**
- `inactive_limit=True`: Reject orders when `bar.volume == 0`
- `inactive_limit=False`: Allow matching even with zero volume

**Implementation:**

```python
if self._inactive_limit:
    bar_volume = self._get_bar_volume(order, open_auction=open_auction)
    if bar_volume == 0:
        reason = _(u"Order Cancelled: {order_book_id} bar no volume")
        order.mark_cancelled(reason)
        return
```

**Use Case:** Prevents unrealistic fills for illiquid instruments or suspended securities.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:168-173]()

### Liquidity Limit Constraint

The `liquidity_limit` constraint (tick mode only) prevents matching when the counterparty order book side is empty.

**Configuration:**
- `liquidity_limit=True`: Check for counterparty liquidity
- `liquidity_limit=False`: Ignore liquidity constraints

**Implementation:**

```python
if self._liquidity_limit:
    if order.side == SIDE.BUY and price_board.get_a1(order_book_id) == 0:
        # No asks available
        return  # or reject if market order
    if order.side == SIDE.SELL and price_board.get_b1(order_book_id) == 0:
        # No bids available
        return  # or reject if market order
```

**Use Case:** Simulates inability to trade when counterparty has no orders (e.g., during circuit breakers, trading halts).

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:380-405]()

## Slippage Models

Slippage adjusts the execution price to account for market impact. RQAlpha provides two built-in slippage models configured via `SlippageDecider`.

### Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `slippage_model` | Model class name | `"PriceRatioSlippage"` or `"TickSizeSlippage"` |
| `slippage` | Slippage value (ratio or ticks) | `0.001` (0.1% slippage) or `2` (2 ticks) |

### PriceRatioSlippage

Adjusts price by a percentage ratio:

```python
# Buy orders: pay higher price
trade_price = deal_price * (1 + slippage_rate)

# Sell orders: receive lower price
trade_price = deal_price * (1 - slippage_rate)
```

**Example:** With `slippage=0.001` (0.1%) and `deal_price=100`:
- Buy: `trade_price = 100 * 1.001 = 100.10`
- Sell: `trade_price = 100 * 0.999 = 99.90`

### TickSizeSlippage

Adjusts price by a number of tick sizes:

```python
tick_size = instrument.tick_size

# Buy orders: pay higher price
trade_price = deal_price + (tick_size * slippage_ticks)

# Sell orders: receive lower price
trade_price = deal_price - (tick_size * slippage_ticks)
```

**Example:** With `slippage=2` ticks, `tick_size=0.01`, and `deal_price=100`:
- Buy: `trade_price = 100 + (0.01 * 2) = 100.02`
- Sell: `trade_price = 100 - (0.01 * 2) = 99.98`

### Application in Matching

Slippage is applied after deal price determination but before trade creation:

```python
# In DefaultBarMatcher
if open_auction:
    price = deal_price  # No slippage during auction
else:
    price = self._slippage_decider.get_trade_price(order, deal_price)

trade = Trade.__from_create__(
    order_id=order.order_id,
    price=price,  # Slippage-adjusted price
    amount=fill,
    # ...
)
```

**Important:** When slippage is non-zero, the matcher validates that the account still has sufficient cash after slippage adjustment ([matcher.py:216-225]()):

```python
if order.position_effect == POSITION_EFFECT.OPEN and self._slippage_decider.decider.rate != 0:
    cost_money = instrument.calc_cash_occupation(price, order.quantity, ...)
    cost_money += trade.transaction_cost
    if cost_money > account.cash + order.init_frozen_cash:
        order.mark_rejected("Not enough money after slippage")
        return
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:31](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:200-225](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:364-368]()

## Trade Creation and Event Flow

After successful matching, the matcher creates a `Trade` object and publishes it via the event bus.

```mermaid
sequenceDiagram
    participant Matcher
    participant Account
    participant Order
    participant Trade
    participant EventBus
    participant Position
    
    Matcher->>Matcher: Determine fill amount
    Matcher->>Account: calc_close_today_amount()
    Account-->>Matcher: close_today_amount
    
    Matcher->>Matcher: Apply slippage
    
    Matcher->>Trade: __from_create__(order_id, price, amount, ...)
    Trade-->>Matcher: trade object
    
    Matcher->>Order: fill(trade)
    Note over Order: Update filled_quantity<br/>Update status
    
    Matcher->>Matcher: Update _turnover[order_book_id]
    
    Matcher->>EventBus: publish_event(EVENT.TRADE)
    Note over EventBus: Event contains:<br/>account, trade, order
    
    EventBus->>Account: Handle TRADE event
    Account->>Account: Unfreeze cash
    Account->>Position: apply_trade()
    Position->>Position: Update quantity<br/>Update avg_price
```

### Trade Object Fields

| Field | Description | Source |
|-------|-------------|--------|
| `order_id` | ID of the parent order | `order.order_id` |
| `price` | Execution price (after slippage) | `deal_price + slippage` |
| `amount` | Filled quantity | `min(unfilled_quantity, volume_limit)` |
| `side` | BUY or SELL | `order.side` |
| `position_effect` | OPEN, CLOSE, CLOSE_TODAY | `order.position_effect` |
| `order_book_id` | Instrument identifier | `order.order_book_id` |
| `frozen_price` | Price used for cash freezing | `order.frozen_price` |
| `close_today_amount` | Portion that closes today's position | From `account.calc_close_today_amount()` |

### Event Publishing

The `EVENT.TRADE` event is published with three attributes:

```python
self._env.event_bus.publish_event(Event(
    EVENT.TRADE, 
    account=account,  # Account that owns the order
    trade=trade,      # Trade object
    order=order       # Order object (may be partially filled)
))
```

Listeners (typically Account and Position objects) handle this event to update financial state. See [Portfolio & Account Structure](#7.1) and [Position Management](#7.2) for details on how trades update account state.

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:205-230](), [rqalpha/mod/rqalpha_mod_sys_simulation/matcher.py:451-476]()

## Configuration Reference

The matching engine is configured via the `sys_simulation` mod configuration. Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `signal` | bool | `False` | Enable signal mode (bypasses matching) |
| `matching_type` | str | `None` | Matching strategy (auto-selected if `None`) |
| `price_limit` | bool | `True` | Enable price limit constraint |
| `liquidity_limit` | bool | `False` | Enable liquidity constraint (tick mode) |
| `volume_limit` | bool | `True` | Enable volume limit constraint |
| `volume_percent` | float | `0.25` | Max volume as % of market volume |
| `inactive_limit` | bool | `True` | Reject orders on zero-volume bars |
| `slippage_model` | str | `"PriceRatioSlippage"` | Slippage model class name |
| `slippage` | float | `0` | Slippage value (ratio or ticks) |

### CLI Options

Matching configuration can be overridden via CLI:

```bash
# Set matching type
rqalpha run -f strategy.py --matching-type vwap

# Set slippage
rqalpha run -f strategy.py --slippage 0.001 --slippage-model PriceRatioSlippage

# Disable inactive limit
rqalpha run -f strategy.py --inactive-limit false
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-48](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:64-111](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:39-63]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py](rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py)
- [rqalpha/model/tick.py](rqalpha/model/tick.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

The Event System is RQAlpha's core mechanism for driving strategy execution through time. It implements a publish-subscribe pattern where an event source generates time-based events (BEFORE_TRADING, BAR, TICK, SETTLEMENT, etc.) that trigger strategy callbacks and system state transitions. This page documents the event generation pipeline, event types, and the EventBus coordination layer.

For information about order lifecycle events (ORDER_PENDING_NEW, TRADE), see [Simulation Broker](#8.1). For strategy callbacks (init, handle_bar, before_trading), see [Getting Started](#3).

---

## Event Source Architecture

### AbstractEventSource Interface

The event source is the heart of RQAlpha's time-based execution model. The system queries it for events, which drive the entire backtest/simulation loop.

**Interface Definition:**

[rqalpha/interface.py:205-234]()

```python
class AbstractEventSource(with_metaclass(abc.ABCMeta)):
    """
    事件源接口。RQAlpha 从此对象中获取事件，驱动整个事件循环。
    
    在扩展模块中，可以通过调用 ``env.set_event_source`` 来替换默认的事件源。
    """
    @abc.abstractmethod
    def events(self, start_date, end_date, frequency):
        """
        扩展 EventSource 必须实现 events 函数。
        
        events 是一个 event generator, 在相应事件的时候需要以如下格式来传递事件
        
        yield trading_datetime, calendar_datetime, EventEnum
        
        其中 trading_datetime 为基于交易日的 datetime, 
        calendar_datetime 为基于自然日的 datetime (因为夜盘的存在，交易日和自然日未必相同)
        """
        raise NotImplementedError
```

The `events()` method returns a generator that yields `(trading_dt, calendar_dt, EVENT)` tuples. The distinction between `trading_dt` and `calendar_dt` handles futures night trading sessions where the calendar date differs from the trading date.

**Sources:** [rqalpha/interface.py:205-234]()

---

### SimulationEventSource Implementation

The default implementation for backtesting and simulation is `SimulationEventSource`, which generates events based on trading calendars and configured frequency.

```mermaid
graph TB
    Env["Environment<br/>env.event_source"]
    SES["SimulationEventSource<br/>_config, _env"]
    EventGen["events() Generator<br/>Yields Event tuples"]
    
    TradingCal["TradingDatesMixin<br/>get_trading_dates()"]
    Universe["StrategyUniverse<br/>_env.get_universe()"]
    
    DailyPath["Daily Events<br/>1d frequency"]
    MinutePath["Minute Events<br/>1m frequency"]
    TickPath["Tick Events<br/>tick frequency"]
    
    DailyGen["_generate_daily_events()<br/>BEFORE_TRADING → BAR → AFTER_TRADING"]
    MinuteGen["_get_trading_minutes()<br/>Stock + Future minutes"]
    TickGen["get_merge_ticks()<br/>Merged tick stream"]
    
    Env --> SES
    SES --> EventGen
    EventGen --> TradingCal
    EventGen --> Universe
    
    EventGen -->|"frequency == '1d'"| DailyPath
    EventGen -->|"frequency == '1m'"| MinutePath
    EventGen -->|"frequency == 'tick'"| TickPath
    
    DailyPath --> DailyGen
    MinutePath --> MinuteGen
    TickPath --> TickGen
    
    DailyGen --> YieldEvents["Yield Event objects"]
    MinuteGen --> YieldEvents
    TickGen --> YieldEvents
```

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `_env` | Reference to Environment singleton for data access |
| `_config` | Configuration object (accounts, frequency, start/end dates) |
| `_universe_changed` | Flag set when universe is modified via subscribe() |
| `_get_day_bar_dt` | Lambda returning 15:00 for daily bar timestamp |
| `_get_after_trading_dt` | Lambda returning 15:30 for AFTER_TRADING timestamp |

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:29-42]()

---

## Event Types and Lifecycle

RQAlpha defines a sequence of events that occur during each trading period. The EventBus publishes these events, and various system components subscribe to handle state transitions.

### Core Event Sequence

```mermaid
sequenceDiagram
    participant ES as SimulationEventSource
    participant EB as EventBus
    participant Strat as Strategy Callbacks
    participant Broker as SimulationBroker
    participant Acct as Account/Position
    
    ES->>EB: POST_SYSTEM_INIT
    Note over EB: System initialized
    
    ES->>EB: BEFORE_STRATEGY_RUN
    Note over EB: Before backtest starts
    
    loop Each Trading Day
        ES->>EB: PRE_BEFORE_TRADING
        Note over Acct: Process dividends/splits
        
        ES->>EB: BEFORE_TRADING
        EB->>Strat: before_trading(context)
        
        ES->>EB: OPEN_AUCTION
        Note over Broker: Match open auction orders
        
        alt frequency == '1d'
            ES->>EB: BAR (15:00)
            EB->>Strat: handle_bar(context, bar_dict)
        else frequency == '1m'
            loop Each trading minute
                ES->>EB: BAR (09:31, 09:32, ...)
                EB->>Strat: handle_bar(context, bar_dict)
            end
        else frequency == 'tick'
            loop Each tick
                ES->>EB: TICK
                EB->>Strat: handle_tick(context, tick)
            end
        end
        
        ES->>EB: AFTER_TRADING
        EB->>Strat: after_trading(context)
        
        ES->>EB: SETTLEMENT
        Note over Broker: Mark-to-market, fees
        Note over Acct: Calculate daily P&L
        
        ES->>EB: POST_SETTLEMENT
        Note over Acct: Clear cached properties
    end
    
    ES->>EB: POST_STRATEGY_RUN
    Note over EB: Backtest complete
```

### Event Type Reference

| Event | Firing Time | Purpose |
|-------|-------------|---------|
| `POST_SYSTEM_INIT` | After system initialization | Mods perform setup |
| `BEFORE_STRATEGY_RUN` | Before backtest loop starts | Final pre-run setup |
| `PRE_BEFORE_TRADING` | ~08:30, before market opens | Process corporate actions (dividends, splits) |
| `BEFORE_TRADING` | ~09:00 (stocks) or ~20:30 (futures night) | Strategy `before_trading()` callback |
| `OPEN_AUCTION` | ~09:25 (call auction) | Match open auction orders |
| `BAR` | Depends on frequency | Strategy `handle_bar()` callback with bar data |
| `TICK` | Each tick timestamp | Strategy `handle_tick()` callback with tick data |
| `AFTER_TRADING` | ~15:30 | Strategy `after_trading()` callback |
| `SETTLEMENT` | After AFTER_TRADING | Mark-to-market, calculate P&L, apply fees |
| `POST_SETTLEMENT` | After SETTLEMENT | Clear daily caches |
| `POST_STRATEGY_RUN` | After backtest completes | Generate reports |

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:90-202](), [rqalpha/const.py:44-53]()

---

## Event Generation by Frequency

SimulationEventSource generates different event sequences based on the configured `frequency` parameter.

### Daily Frequency (1d)

For daily backtests, one BAR event fires per trading day at 15:00.

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:92-104]()

```python
if frequency == "1d":
    for day in trading_dates:
        date = day.to_pydatetime()
        dt_before_trading = date.replace(hour=0, minute=0)
        dt_bar = self._get_day_bar_dt(date)  # 15:00
        dt_after_trading = self._get_after_trading_dt(date)  # 15:30
        
        yield Event(EVENT.BEFORE_TRADING, calendar_dt=dt_before_trading, 
                    trading_dt=dt_before_trading)
        yield Event(EVENT.OPEN_AUCTION, calendar_dt=dt_before_trading, 
                    trading_dt=dt_before_trading)
        yield Event(EVENT.BAR, calendar_dt=dt_bar, trading_dt=dt_bar)
        yield Event(EVENT.AFTER_TRADING, calendar_dt=dt_after_trading, 
                    trading_dt=dt_after_trading)
```

**Timing:**
- `BEFORE_TRADING`: 00:00
- `OPEN_AUCTION`: 00:00
- `BAR`: 15:00
- `AFTER_TRADING`: 15:30

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:92-104]()

---

### Minute Frequency (1m)

For minute backtests, BAR events fire at each trading minute. The system handles both stock trading hours (09:31-11:30, 13:01-15:00) and futures trading hours (including night sessions).

```mermaid
graph TB
    GetMinutes["_get_trading_minutes(date)<br/>Merge stock + future minutes"]
    
    StockMin["_get_stock_trading_minutes()<br/>09:31-11:30, 13:01-15:00"]
    FutureMin["_get_future_trading_minutes()<br/>Query data_proxy per instrument"]
    
    MinuteLoop["Loop through sorted minutes"]
    UniverseCheck{"Universe<br/>changed?"}
    
    YieldBar["Yield BAR event<br/>at each minute"]
    ReloadUniverse["Reload minutes<br/>for new universe"]
    
    GetMinutes --> StockMin
    GetMinutes --> FutureMin
    StockMin --> MinuteLoop
    FutureMin --> MinuteLoop
    
    MinuteLoop --> UniverseCheck
    UniverseCheck -->|No| YieldBar
    YieldBar --> MinuteLoop
    
    UniverseCheck -->|Yes| ReloadUniverse
    ReloadUniverse --> MinuteLoop
```

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:52-88]()

**Stock Trading Minutes:** Fixed schedule from 09:31 to 15:00 with lunch break.

**Futures Trading Minutes:** Instrument-specific, obtained via `data_proxy.get_trading_minutes_for()`. Includes night sessions (e.g., 21:00-23:00).

**Universe Change Handling:** When `subscribe()` is called mid-backtest, `_universe_changed` flag is set, causing the minute generator to reload the trading minutes to include new instruments [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:139-143]().

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:52-88](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:105-150]()

---

### Tick Frequency

For tick-level backtests, TICK events fire for every market tick across all subscribed instruments.

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:151-200]()

```python
elif frequency == "tick":
    data_proxy = self._env.data_proxy
    for day in trading_dates:
        date = day.to_pydatetime()
        last_tick = None
        last_dt = None
        dt_before_day_trading = date.replace(hour=8, minute=30)
        
        while True:
            for tick in data_proxy.get_merge_ticks(self._get_universe(), date, last_dt):
                calendar_dt = tick.datetime
                
                if calendar_dt < dt_before_day_trading:
                    trading_dt = calendar_dt.replace(year=date.year, month=date.month, day=date.day)
                else:
                    trading_dt = calendar_dt
                
                if last_tick is None:
                    last_tick = tick
                    # Emit BEFORE_TRADING before first tick
                    yield Event(EVENT.BEFORE_TRADING, ...)
                
                if self._universe_changed:
                    self._universe_changed = False
                    break
                
                last_dt = calendar_dt
                yield Event(EVENT.TICK, calendar_dt=calendar_dt, 
                           trading_dt=trading_dt, tick=tick)
            else:
                break
        
        dt = self._get_after_trading_dt(date)
        yield Event(EVENT.AFTER_TRADING, calendar_dt=dt, trading_dt=dt)
```

**Key Features:**
- Ticks from multiple instruments are merged via `data_proxy.get_merge_ticks()`
- BEFORE_TRADING fires before the first tick (15 minutes prior for stocks, 30 minutes for futures)
- `last_dt` parameter ensures incremental tick loading on universe changes
- Each TICK event includes the `TickObject` in its payload

**Sources:** [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:151-200]()

---

## TickObject Structure

The `TickObject` class represents a single market tick snapshot. It wraps a dictionary of tick data and provides property-based access.

```mermaid
classDiagram
    class TickObject {
        -Instrument _instrument
        -dict _tick_dict
        
        +order_book_id: str
        +datetime: datetime
        +open: float
        +high: float
        +low: float
        +last: float
        +prev_close: float
        +volume: float
        +total_turnover: float
        +open_interest: float
        +prev_settlement: float
        +asks: list
        +ask_vols: list
        +bids: list
        +bid_vols: list
        +limit_up: float
        +limit_down: float
        +isnan: bool
    }
    
    TickObject --> Instrument
```

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `order_book_id` | str | Instrument identifier (e.g., "000001.XSHE") |
| `datetime` | datetime | Tick timestamp (converted from int or ms format) |
| `last` | float | Latest traded price |
| `open` | float | Opening price for the day |
| `high` | float | Highest price up to current tick |
| `low` | float | Lowest price up to current tick |
| `prev_close` | float | Previous day's closing price |
| `volume` | float | Cumulative volume for the day |
| `total_turnover` | float | Cumulative turnover (amount) for the day |

### Futures-Specific Properties

| Property | Type | Description |
|----------|------|-------------|
| `open_interest` | float | Current open interest (futures/options) |
| `prev_settlement` | float | Previous day's settlement price |

### Order Book Properties

| Property | Type | Description |
|----------|------|-------------|
| `asks` | list[float] | Ask prices [ask1, ask2, ask3, ask4, ask5] |
| `ask_vols` | list[float] | Ask volumes corresponding to ask prices |
| `bids` | list[float] | Bid prices [bid1, bid2, bid3, bid4, bid5] |
| `bid_vols` | list[float] | Bid volumes corresponding to bid prices |
| `limit_up` | float | Daily upper price limit |
| `limit_down` | float | Daily lower price limit |

### Datetime Conversion

[rqalpha/model/tick.py:42-57]()

The `datetime` property handles multiple timestamp formats:
- Integer format (YYYYMMDDHHMMSS): Converted via `convert_int_to_datetime()`
- Millisecond integer format: Converted via `convert_ms_int_to_datetime()`
- Already a datetime object: Returned as-is

**Sources:** [rqalpha/model/tick.py:25-216](), [rqalpha/utils/datetime_func.py:60-74]()

---

## EventBus Pub/Sub System

The EventBus implements a publish-subscribe pattern allowing loose coupling between system components.

```mermaid
graph TB
    subgraph "Event Publishers"
        ES["SimulationEventSource"]
        Broker["SimulationBroker"]
        API["Trading APIs"]
    end
    
    subgraph "EventBus"
        EB["EventBus<br/>event_bus.publish_event()"]
        Listeners["Registered Listeners<br/>add_listener()"]
    end
    
    subgraph "Event Subscribers"
        Strategy["Strategy Callbacks<br/>handle_bar/before_trading"]
        Account["Account<br/>apply_trade()"]
        Position["Position<br/>before_trading()"]
        Analyser["sys_analyser<br/>Record metrics"]
        RiskMgmt["sys_risk<br/>Validate trades"]
    end
    
    ES -->|"BAR, TICK,<br/>BEFORE_TRADING"| EB
    Broker -->|"ORDER_PENDING_NEW,<br/>TRADE"| EB
    API -->|"ORDER_CREATION_REJECT"| EB
    
    EB --> Listeners
    
    Listeners -->|"EVENT.BAR"| Strategy
    Listeners -->|"EVENT.TRADE"| Account
    Listeners -->|"EVENT.TRADE"| Position
    Listeners -->|"EVENT.*"| Analyser
    Listeners -->|"EVENT.ORDER_*"| RiskMgmt
```

### Event Registration

Components register event handlers via `env.event_bus.add_listener()`:

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:35]()

```python
self._env.event_bus.add_listener(EVENT.POST_UNIVERSE_CHANGED, self._on_universe_changed)
```

### Event Publishing

Events are published throughout the system:

**From Environment:**

[rqalpha/environment.py:151-157]()

```python
def order_creation_failed(self, order_book_id, reason):
    user_system_log.warn(reason)
    self.event_bus.publish_event(Event(EVENT.ORDER_CREATION_REJECT, 
                                       order_book_id=order_book_id, 
                                       reason=reason))
```

**From SimulationEventSource:**

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:101-104]()

```python
yield Event(EVENT.BEFORE_TRADING, calendar_dt=dt_before_trading, 
            trading_dt=dt_before_trading)
yield Event(EVENT.OPEN_AUCTION, calendar_dt=dt_before_trading, 
            trading_dt=dt_before_trading)
yield Event(EVENT.BAR, calendar_dt=dt_bar, trading_dt=dt_bar)
yield Event(EVENT.AFTER_TRADING, calendar_dt=dt_after_trading, 
            trading_dt=dt_after_trading)
```

### Event Payload

Events carry contextual data:
- `calendar_dt`: Natural calendar datetime
- `trading_dt`: Trading datetime (differs for night sessions)
- `tick`: TickObject for TICK events
- `order_book_id`: Instrument identifier for order events
- `reason`: Rejection reason for order rejection events

**Sources:** [rqalpha/environment.py:24-25](), [rqalpha/environment.py:151-157](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:35](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:101-104]()

---

## Event Flow in Strategy Execution

The following diagram shows how events drive strategy execution from system initialization through teardown.

```mermaid
sequenceDiagram
    participant Main as main.run()
    participant ModLoader
    participant ES as SimulationEventSource
    participant Executor
    participant EB as EventBus
    participant Strategy
    participant Broker
    
    Main->>ModLoader: load_mod() all enabled mods
    Main->>EB: publish(POST_SYSTEM_INIT)
    Main->>Strategy: load strategy, call init()
    Main->>EB: publish(BEFORE_STRATEGY_RUN)
    
    Main->>ES: events(start_date, end_date, frequency)
    
    loop For each event from generator
        ES->>Executor: yield Event(...)
        Executor->>EB: publish_event(event)
        
        alt EVENT.BEFORE_TRADING
            EB->>Strategy: before_trading(context)
        else EVENT.OPEN_AUCTION
            EB->>Broker: match_open_auction_orders()
        else EVENT.BAR
            EB->>Strategy: handle_bar(context, bar_dict)
            Strategy->>Broker: order_shares() / order_target_value()
            Broker->>EB: publish(ORDER_PENDING_NEW)
            Broker->>Broker: match_order()
            Broker->>EB: publish(TRADE)
        else EVENT.TICK
            EB->>Strategy: handle_tick(context, tick)
        else EVENT.AFTER_TRADING
            EB->>Strategy: after_trading(context)
        else EVENT.SETTLEMENT
            EB->>Broker: settlement()
            EB->>Account: settlement()
        end
    end
    
    Main->>EB: publish(POST_STRATEGY_RUN)
    Main->>ModLoader: tear_down() all mods
```

### Integration with Environment Time

The Environment tracks current time based on events:

[rqalpha/environment.py:199-202]()

```python
def update_time(self, calendar_dt, trading_dt):
    # type: (datetime, datetime) -> None
    self.calendar_dt = calendar_dt
    self.trading_dt = trading_dt
```

This allows components to query current time via `Environment.get_instance().calendar_dt` or `Environment.get_instance().trading_dt`.

### Universe Change Handling

When strategies call `subscribe()` to add instruments mid-backtest, the event source must reload trading minutes/ticks:

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:40-41]()

```python
def _on_universe_changed(self, _):
    self._universe_changed = True
```

[rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:139-143]()

```python
if self._universe_changed:
    self._universe_changed = False
    last_dt = calendar_dt
    exit_loop = False
    break
```

This causes the event generator to exit the inner loop, requery `_get_universe()`, recalculate trading minutes, and resume from `last_dt`.

**Sources:** [rqalpha/environment.py:199-202](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:40-41](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:139-143](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_event_source.py:189-191]()

---

## Extension via Custom Event Sources

The `AbstractEventSource` interface allows custom event sources for non-standard execution modes (e.g., real-time trading, alternative data frequencies).

To implement a custom event source:

1. Subclass `AbstractEventSource`
2. Implement `events(start_date, end_date, frequency)` generator
3. Register via `env.set_event_source(custom_source)` in a mod's `start_up()` method

Custom sources must:
- Yield events in chronological order
- Distinguish `trading_dt` vs `calendar_dt` for night sessions
- Include appropriate event payloads (tick objects, etc.)
- Handle the full event sequence (BEFORE_TRADING → BAR/TICK → AFTER_TRADING → SETTLEMENT)

**Sources:** [rqalpha/interface.py:205-234](), [rqalpha/environment.py:116-117]()

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [messages.pot](messages.pot)
- [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py](rqalpha/mod/rqalpha_mod_sys_analyser/mod.py)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po)

</details>



The Performance Analysis system in RQAlpha provides comprehensive tools for evaluating and analyzing the performance of trading strategies. This page documents the architecture, metrics, data flow, and typical usage of the performance analysis components. The system is primarily implemented as a mod (`sys_analyser`) that collects, calculates, and visualizes various performance metrics during and after strategy execution.

For information about order execution and simulation that drives the performance data, see [Order Execution & Simulation](#6).

## Core Architecture

The performance analysis system is built around the `AnalyserMod` class, which integrates with RQAlpha's event-driven architecture to collect trading data throughout the lifecycle of a strategy's execution. The system calculates standard financial performance metrics and provides visualization capabilities for results assessment.

```mermaid
graph TD
    subgraph "Performance Analysis System"
        AM["AnalyserMod"] --> DC["Data Collection"]
        AM --> MCalc["Metrics Calculation"]
        AM --> Rep["Reporting"]
        
        DC --> |"Collects"| Orders["Orders"]
        DC --> |"Collects"| Trades["Trades"]
        DC --> |"Collects"| Portfolio["Portfolio Values"]
        DC --> |"Collects"| Returns["Daily Returns"]
        DC --> |"Collects"| Benchmark["Benchmark Data"]
        
        MCalc --> BasicM["Basic Metrics"]
        MCalc --> RiskM["Risk Metrics"]
        MCalc --> RelativeM["Relative Performance"]
        
        Rep --> Plot["Plot Generation"]
        Rep --> Pickle["Pickle Output"]
        Rep --> Report["Report Generation"]
    end
    
    EventBus["EventBus"] --> |"Events"| AM
    
    Main["Main Engine"] --> EventBus
    Main --> |"Initialize"| AM
    
    AM --> |"Output"| Results["Analysis Results"]
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:54-569]()

## Data Collection Process

The performance analysis system collects data through event listeners that record information at different stages of strategy execution. This event-driven approach allows for real-time monitoring and historical analysis.

```mermaid
sequenceDiagram
    participant EventBus
    participant AnalyserMod
    participant Portfolio
    participant DataStructures
    
    EventBus->>AnalyserMod: POST_SYSTEM_INIT
    AnalyserMod->>EventBus: Subscribe to events
    
    EventBus->>AnalyserMod: BEFORE_STRATEGY_RUN
    AnalyserMod->>DataStructures: Generate benchmark data
    
    loop Strategy Execution
        EventBus->>AnalyserMod: TRADE event
        AnalyserMod->>DataStructures: Collect trade
        
        EventBus->>AnalyserMod: ORDER_CREATION_PASS
        AnalyserMod->>DataStructures: Collect order
        
        EventBus->>AnalyserMod: POST_SETTLEMENT
        AnalyserMod->>Portfolio: Get portfolio data
        AnalyserMod->>DataStructures: Collect daily performance
    end
    
    EventBus->>AnalyserMod: System EXIT
    AnalyserMod->>AnalyserMod: Calculate performance metrics
    AnalyserMod->>AnalyserMod: Generate reports/plots
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:177-206]()

## Key Performance Metrics

The system calculates and provides a comprehensive set of performance metrics to evaluate trading strategies:

| Category | Metrics | Description |
|----------|---------|-------------|
| Return Metrics | Total Returns, Annualized Returns, Unit Net Value | Measures of absolute performance |
| Risk Metrics | Volatility, Max Drawdown, Downside Risk | Measures of risk and variability |
| Risk-Adjusted | Sharpe Ratio, Sortino Ratio, Information Ratio | Metrics that balance returns against risk |
| Benchmark Relative | Alpha, Beta, Excess Returns, Tracking Error | Performance relative to benchmark |
| Trading Metrics | Win Rate, Profit-Loss Ratio, Turnover | Metrics related to trading activity |
| Time-Period Specific | Weekly/Monthly Metrics | Performance analysis across different time frames |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:354-492](), [rqalpha/mod/rqalpha_mod_sys_analyser/plot/consts.py:103-143]()

### Core Performance Metrics Calculation

The system calculates core performance metrics using the `Risk` class from `rqrisk`. This calculation process is triggered at the end of strategy execution.

```mermaid
graph TD
    subgraph "Performance Metrics Calculation"
        DR["Daily Returns"] --> Risk["Risk Class"]
        BDR["Benchmark Daily Returns"] --> Risk
        RFR["Risk-Free Rate"] --> Risk
        
        Risk --> |"Calculate"| BasicM["Basic Metrics"]
        Risk --> |"Calculate"| RiskM["Risk Metrics"]
        Risk --> |"Calculate"| BenchM["Benchmark Relative"]
        
        BasicM --> TR["Total Returns"]
        BasicM --> AR["Annualized Returns"]
        
        RiskM --> VOL["Volatility"]
        RiskM --> MD["Max Drawdown"]
        RiskM --> MDD["Max Drawdown Duration"]
        RiskM --> DSR["Downside Risk"]
        
        BenchM --> ALPHA["Alpha"]
        BenchM --> BETA["Beta"]
        BenchM --> EXRET["Excess Returns"]
        BenchM --> IR["Information Ratio"]
        
        TR --> UNV["Unit Net Value"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:359-407]()

## Report and Visualization Generation

After calculating performance metrics, the system can generate reports and visualizations to help analyze strategy performance. The output formats include pickle files, plot images, and data frames.

```mermaid
graph TD
    subgraph "Report and Visualization Generation"
        PerfData["Performance Data"] --> Formats["Output Formats"]
        
        Formats --> Pickle["Pickle File Output"]
        Formats --> PDF["Report PDF"]
        Formats --> Plots["Visual Plots"]
        
        Pickle --> DataAnalysis["Further Data Analysis"]
        PDF --> Documentation["Performance Documentation"]
        Plots --> VisualInspection["Visual Analysis"]
        
        PerfData --> |"Extract"| TimeFrames["Time Frames"]
        TimeFrames --> DailyData["Daily Data"]
        TimeFrames --> WeeklyData["Weekly Data"]
        TimeFrames --> MonthlyData["Monthly Data"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:513-567]()

## Benchmark Comparison

A key feature of the performance analysis system is the ability to compare strategy performance against a benchmark. The system supports both single benchmarks and weighted benchmark portfolios.

```mermaid
graph TD
    subgraph "Benchmark Comparison System"
        BConfig["Benchmark Configuration"] --> BParse["Parse Benchmark"]
        BParse --> BType["Benchmark Type"]
        
        BType --> Single["Single Instrument"]
        BType --> Weighted["Weighted Portfolio"]
        
        Single --> BData["Benchmark Data"]
        Weighted --> BPortfolio["Benchmark Portfolio"]
        
        BData --> BReturns["Benchmark Returns"]
        BPortfolio --> BReturns
        
        BReturns --> ExcessMetrics["Excess Performance Metrics"]
        Strategy["Strategy Returns"] --> ExcessMetrics
        
        ExcessMetrics --> ER["Excess Returns"]
        ExcessMetrics --> EAR["Excess Annual Returns"]
        ExcessMetrics --> EMD["Excess Drawdown"]
        ExcessMetrics --> ES["Excess Sharpe"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:211-246](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:122-149]()

## Data Structures

The performance analysis system stores collected data in several key data structures:

### Internal Data Structures

| Data Structure | Purpose | Content |
|----------------|---------|---------|
| `_orders` | Store order information | List of orders placed during execution |
| `_trades` | Store trade information | List of executed trades |
| `_total_portfolios` | Store portfolio snapshots | Daily portfolio values and metrics |
| `_total_benchmark_portfolios` | Store benchmark data | Daily benchmark values |
| `_sub_accounts` | Store account-specific data | Per-account performance data |
| `_positions` | Store position data | Position information across time |
| `_daily_pnl` | Store daily P&L | Daily profit/loss values |
| `_benchmark_daily_returns` | Store benchmark returns | Daily benchmark return values |
| `_portfolio_daily_returns` | Store strategy returns | Daily strategy return values |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:60-73]()

### Output Data Structure

The system generates a comprehensive output structure containing all performance data:

```mermaid
graph TD
    subgraph "Performance Analysis Result Structure"
        Results["result_dict"] --> Summary["summary"]
        Results --> Trades["trades"]
        Results --> Portfolio["portfolio"]
        Results --> BenchP["benchmark_portfolio"]
        Results --> Accounts["*_account"]
        Results --> Positions["*_positions"]
        Results --> PosWeight["positions_weight"]
        Results --> YearlyRates["yearly_risk_free_rates"]
        Results --> Plots["plots"]
        
        Summary --> BasicM["Basic Metrics"]
        Summary --> RiskM["Risk Metrics"]
        Summary --> RelM["Relative Metrics"]
        Summary --> TimeM["Time Period Metrics"]
        
        Trades --> TradeInfo["Trade Details"]
        
        Portfolio --> PortValues["Portfolio Values"]
        Portfolio --> PortReturns["Portfolio Returns"]
        
        BenchP --> BenchValues["Benchmark Values"]
        BenchP --> BenchReturns["Benchmark Returns"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:430-548]()

## Usage and Configuration

The performance analysis system is configurable through the RQAlpha configuration system. Key configuration options include:

| Option | Description |
|--------|-------------|
| `record` | Whether to record performance data |
| `plot` | Whether to generate performance plots |
| `output_file` | Path to save performance data in pickle format |
| `plot_save_file` | Path to save performance plots |
| `report_save_path` | Path to save performance report |
| `benchmark` | Benchmark specification for performance comparison |
| `plot_config.weekly_indicators` | Whether to show weekly indicators in plots |
| `plot_config.open_close_points` | Whether to show open/close points in plots |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:98-118]()

## Integration with Event System

The performance analysis system integrates with RQAlpha's event system to collect data during strategy execution. This event-driven approach allows for real-time monitoring and analytics.

```mermaid
graph TD
    subgraph "Event-Based Data Collection"
        ESys["Event System"] --> Events["Events"]
        
        Events --> PSI["POST_SYSTEM_INIT"]
        Events --> BSR["BEFORE_STRATEGY_RUN"]
        Events --> TRADE["TRADE"]
        Events --> ORDER["ORDER_CREATION_PASS"]
        Events --> PS["POST_SETTLEMENT"]
        
        PSI --> |"Subscribe to events"| Init["Initialize Collection"]
        BSR --> |"Generate benchmark data"| BData["Benchmark Setup"]
        TRADE --> |"Collect trade info"| TCol["Trade Collection"]
        ORDER --> |"Collect order info"| OCol["Order Collection"]
        PS --> |"Collect daily data"| DCol["Daily Collection"]
        
        DCol --> PData["Portfolio Data"]
        DCol --> AccData["Account Data"]
        DCol --> PosData["Position Data"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:177-206]()

## Performance Metrics Visualization

The system provides visualization capabilities to help analyze strategy performance, implemented through the plot module. The plots include returns comparison, drawdown analysis, and various performance indicators.

```mermaid
graph TD
    subgraph "Performance Visualization System"
        PData["Performance Data"] --> Plot["Plot Module"]
        
        Plot --> RetPlot["Returns Plot"]
        Plot --> DDPlot["Drawdown Plot"]
        Plot --> MetricsTable["Metrics Tables"]
        
        RetPlot --> StratRet["Strategy Returns"]
        RetPlot --> BenchRet["Benchmark Returns"]
        RetPlot --> ExcessRet["Excess Returns"]
        
        DDPlot --> MaxDD["Max Drawdown"]
        DDPlot --> DDDuration["Drawdown Duration"]
        
        MetricsTable --> BasicIndicators["Basic Indicators"]
        MetricsTable --> RiskIndicators["Risk Indicators"]
        MetricsTable --> RelativeIndicators["Relative Indicators"]
        
        Plot --> |"Output"| PlotOut["Plot Output"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:559-567](), [rqalpha/mod/rqalpha_mod_sys_analyser/plot/consts.py:60-185]()

## Conclusion

The Performance Analysis system in RQAlpha provides a comprehensive framework for evaluating trading strategies. It collects detailed performance data, calculates a wide range of metrics, and offers visualization tools to help users understand strategy behavior and effectiveness. The system integrates seamlessly with the event-driven architecture of RQAlpha, making it a core component of the backtesting and trading simulation process.

By using this system, traders and researchers can gain valuable insights into strategy performance, risk characteristics, and areas for improvement, ultimately leading to more informed trading decisions.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [messages.pot](messages.pot)
- [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py](rqalpha/mod/rqalpha_mod_sys_analyser/mod.py)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po)

</details>



## Purpose and Scope

This page documents the performance metrics calculated by RQAlpha's performance analysis system. It explains how trading strategy performance is evaluated, which metrics are available, how they are calculated, and how they can be interpreted. For information about report generation based on these metrics, see [Report Generation](#7.2).

## Overview of Performance Metrics

RQAlpha provides comprehensive performance analysis capabilities through the `sys_analyser` module. This module calculates a wide range of performance metrics that help quantify trading strategy performance across multiple dimensions: returns, risk, benchmark comparison, and time-based analysis.

```mermaid
flowchart TD
    A["Strategy Execution"] --> B["Event Collection"]
    B -- "Trades" --> C["Performance Analysis"]
    B -- "Orders" --> C
    B -- "Portfolio Values" --> C
    C --> D1["Returns Metrics"]
    C --> D2["Risk Metrics"]
    C --> D3["Benchmark-Relative Metrics"]
    C --> D4["Time-based Metrics"]
    D1 --> E["Performance Report"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F1["Visualization"]
    E --> F2["Report File"]
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:52-150]()

## Core Performance Calculation Architecture

The `sys_analyser` module is a core component of RQAlpha's performance evaluation system. The module collects all execution data (trades, orders, portfolio values) and calculates performance metrics using the `rqrisk` library.

```mermaid
classDiagram
    class AnalyserMod {
        -_orders
        -_trades
        -_total_portfolios
        -_benchmark_daily_returns
        -_portfolio_daily_returns
        +start_up()
        +tear_down()
        +_collect_daily()
        +_collect_trade()
        +_collect_order()
        +generate_benchmark_daily_returns_and_portfolio()
    }
    
    class Risk {
        +alpha
        +beta
        +sharpe
        +sortino
        +information_ratio
        +annual_volatility
        +max_drawdown
        +win_rate
        +excess_sharpe
    }
    
    AnalyserMod -- Risk : uses
    
    class PlotStore {
        +plot()
        +get_plots()
    }
    
    AnalyserMod -- PlotStore : uses
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:54-97](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:358-372]()

## Key Performance Metrics

RQAlpha calculates and reports a comprehensive set of performance metrics. Below are the main categories and explanations of each metric.

### Returns-Based Metrics

| Metric | Description | Translation |
|--------|-------------|-------------|
| `total_returns` | Total strategy returns over the backtest period | 策略收益率 |
| `annualized_returns` | Strategy returns annualized based on backtest duration | 策略年化收益率 |
| `benchmark_total_returns` | Total benchmark returns over the same period | 基准收益率 |
| `benchmark_annualized_returns` | Benchmark returns annualized | 基准年化收益率 |
| `excess_returns` | Geometric difference between strategy and benchmark returns | 超额收益率（几何） |
| `excess_annual_returns` | Annualized excess returns | 年化超额收益率（几何） |
| `excess_cum_returns` | Arithmetic difference between strategy and benchmark returns | 超额收益率（算术） |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:389-407](), [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po:520-536]()

### Risk-Adjusted Metrics

| Metric | Description | Translation |
|--------|-------------|-------------|
| `alpha` | Jensen's alpha, measuring returns beyond what would be predicted by market movements | 阿尔法 |
| `beta` | Sensitivity to market movements | 贝塔 |
| `sharpe` | Sharpe ratio, measures risk-adjusted returns using standard deviation | 夏普率 |
| `sortino` | Similar to Sharpe but only penalizes downside volatility | 索提诺比率 |
| `information_ratio` | Measures excess returns per unit of tracking risk | 信息比率 |
| `volatility` | Annualized standard deviation of returns | 波动率 |
| `downside_risk` | Measure of downside volatility | 下行风险 |
| `var` | Value at Risk | - |
| `tracking_error` | Standard deviation of the difference between strategy and benchmark returns | 跟踪误差 |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:358-372](), [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po:530-547]()

### Drawdown and Win/Loss Metrics

| Metric | Description | Translation |
|--------|-------------|-------------|
| `max_drawdown` | Maximum peak-to-trough decline in portfolio value | 最大回撤 |
| `max_drawdown_duration` | Longest duration of a drawdown period | 最长回撤持续期 |
| `win_rate` | Percentage of profitable trading periods | 胜率 |
| `profit_loss_rate` | Ratio of average profit to average loss | 盈亏比 |
| `excess_win_rate` | Win rate relative to benchmark | 超额胜率 |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:384-387](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:422-427](), [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po:502-508]()

### Time-Frame Specific Metrics

RQAlpha calculates many metrics at different time scales:

- **Daily metrics**: Based on day-to-day portfolio changes
- **Weekly metrics**: Based on week-to-week portfolio changes
- **Monthly metrics**: Based on month-to-month portfolio changes

Common time-specific metrics include:

| Prefix | Examples | Purpose |
|--------|----------|---------|
| `weekly_` | `weekly_sharpe`, `weekly_volatility` | Evaluate performance stability over weeks |
| `monthly_` | `monthly_sharpe`, `monthly_volatility` | Evaluate performance stability over months |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:470-492](), [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po:609-634]()

## Metric Calculation Process

The metrics calculation process follows these steps:

```mermaid
sequenceDiagram
    participant Strategy
    participant EventBus
    participant AnalyserMod
    participant Risk
    participant Report

    Strategy->>EventBus: Generate trades/orders
    EventBus->>AnalyserMod: Collect events
    Note over AnalyserMod: Store trade data
    Note over AnalyserMod: Store portfolio values
    Note over AnalyserMod: Calculate daily returns
    AnalyserMod->>Risk: Calculate risk metrics
    Note over Risk: Process returns data
    Note over Risk: Calculate risk statistics
    Risk->>AnalyserMod: Return risk metrics
    AnalyserMod->>Report: Generate performance report
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:177-207](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:325-369]()

## Performance Metrics Data Collection

The `AnalyserMod` class collects various data points throughout strategy execution:

1. **Trade collection**: Each executed trade is recorded using `_collect_trade()`
2. **Order collection**: Each created order is recorded using `_collect_order()`
3. **Daily portfolio snapshots**: Portfolio state is recorded after each trading day using `_collect_daily()`
4. **Benchmark data**: Benchmark price data is collected for comparison

This data is then used to calculate performance metrics at the end of strategy execution.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:183-206]()

## Risk Metrics Calculation Details

Most risk metrics are calculated using the external `rqrisk` package. The module creates a `Risk` object that calculates various risk metrics based on:

1. Strategy returns series
2. Benchmark returns series (if provided)
3. Risk-free rate

```python
risk = Risk(
    np.array(self._portfolio_daily_returns), 
    np.array(self._benchmark_daily_returns), 
    risk_free_rate
)
```

This object calculates the key risk metrics using financial mathematics formulas specific to each metric.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:357-372]()

## Weekly and Monthly Metrics

RQAlpha resamples daily data to calculate weekly and monthly metrics, providing a different perspective on strategy performance:

```python
# Weekly metrics calculation
weekly_returns = (weekly_nav / weekly_nav.shift(1).fillna(1)).fillna(0) - 1
weekly_risk = Risk(weekly_returns, weekly_b_returns, risk_free_rate, WEEKLY)

# Monthly metrics calculation
monthly_returns = (monthly_nav / monthly_nav.shift(1).fillna(1)).fillna(0) - 1
monthly_risk = Risk(monthly_returns, monthly_b_returns, risk_free_rate, MONTHLY)
```

These metrics help identify if a strategy performs differently at different time scales.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:416-492]()

## Drawdown Analysis

Drawdown metrics provide important insights into the risk and potential loss of a strategy. RQAlpha calculates:

1. **Maximum drawdown**: The largest percentage drop from peak to trough
2. **Maximum drawdown duration**: The longest time period of drawdown

The max drawdown duration is tracked using the `IndexRange` class which stores:
- Start date of the drawdown
- End date of the drawdown
- Duration in days

```python
# Calculate maximum drawdown duration
max_ddd = _max_ddd(total_portfolios.unit_net_value.values, total_portfolios.index)
summary["max_drawdown_duration"] = max_ddd
summary.update({
    "max_drawdown_duration_start_date": str(max_ddd.start_date),
    "max_drawdown_duration_end_date": str(max_ddd.end_date),
    "max_drawdown_duration_days": (max_ddd.end_date - max_ddd.start_date).days,
})
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:422-428]()

## Position Weight Analysis

RQAlpha analyzes position weights to understand portfolio composition and concentration:

```python
positions_weight_df = pd.concat(df_list).dropna()
positions_weight_df["total_value"] = positions_weight_df.groupby(by="date")["market_value"].sum()
positions_weight_df["weight"] = positions_weight_df["market_value"] / positions_weight_df["total_value"]
positions_weight_df = positions_weight_df.groupby(by="date")["weight"].describe()
```

This analysis provides statistics on position concentration, helping identify potential over-concentration risks.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:538-547]()

## Interpreting Performance Metrics

When evaluating strategy performance, consider multiple metrics together:

1. **Returns metrics**: Evaluate absolute performance
2. **Risk-adjusted metrics**: Understand performance relative to risk taken
3. **Benchmark-relative metrics**: Assess value-add over passive investment
4. **Drawdown metrics**: Understand worst-case scenarios

A strong strategy generally shows:
- Positive excess returns (over benchmark)
- Higher Sharpe/Sortino ratios
- Manageable drawdowns
- Favorable win rates and profit/loss ratios

However, the appropriate metrics depend on the specific strategy objectives and risk tolerance.

## Output and Visualization

Performance metrics can be accessed through:

1. **Generated reports**: Written to the specified report file
2. **Visualization**: Plot functions for visual analysis
3. **API access**: Direct access to calculated metrics

```python
# Report generation
if self._mod_config.report_save_path:
    from .report import generate_report
    generate_report(result_dict, self._mod_config.report_save_path)

# Visualization
if _plot or self._mod_config.plot_save_file:
    from .plot import plot_result
    plot_result(
        result_dict, self._mod_config.plot, self._mod_config.plot_save_file,
        plot_config.weekly_indicators, plot_config.open_close_points, _plot_template_cls
    )
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:554-567]()

## Key Performance Metrics Class Structure

```mermaid
classDiagram
    class Summary {
        +strategy_name
        +start_date
        +end_date
        +alpha
        +beta
        +sharpe
        +sortino
        +information_ratio
        +volatility
        +max_drawdown
        +max_drawdown_duration
        +win_rate
        +total_returns
        +annualized_returns
    }

    class TimeBasedMetrics {
        +weekly_metrics
        +monthly_metrics
    }

    class BenchmarkMetrics {
        +benchmark_total_returns
        +benchmark_annualized_returns
        +excess_returns
        +tracking_error
    }

    Summary -- TimeBasedMetrics
    Summary -- BenchmarkMetrics
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:339-399]()

## Performance Metrics Configuration

Performance metrics calculation can be configured through the `sys_analyser` module configuration:

| Parameter | Description |
|-----------|-------------|
| `benchmark` | Specify benchmark for relative metrics calculation |
| `plot` | Enable/disable performance plots |
| `output_file` | Path to output performance data |
| `report_save_path` | Path to save performance report |
| `plot_config` | Configuration for performance plots |

For example, to compare your strategy against a different benchmark:

```python
config = {
    "mod": {
        "sys_analyser": {
            "enabled": True,
            "benchmark": "000300.XSHG",  # Set benchmark to CSI 300
            "plot": True,
            "output_file": "result.pkl",
            "report_save_path": "report.pdf"
        }
    }
}
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:98-119]()

## Conclusion

RQAlpha's performance metrics system provides comprehensive analysis tools for evaluating trading strategies. By calculating a diverse set of metrics across different time frames and relative to benchmarks, it enables users to gain deep insights into strategy behavior, risk characteristics, and overall performance.

Understanding these metrics is crucial for strategy development, optimization, and comparison. By considering multiple metrics together rather than focusing on a single measure, users can develop a more holistic view of strategy performance.

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [messages.pot](messages.pot)
- [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py](rqalpha/mod/rqalpha_mod_sys_analyser/mod.py)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po)

</details>



This document explains how RQAlpha generates performance analysis reports after strategy execution. The report generation system processes the collected trading data, calculates performance metrics, and produces detailed Excel reports to evaluate strategy performance. For information about the performance metrics calculations, see [Performance Metrics](#7.1).

## Overview

The report generation system is part of the `sys_analyser` module in RQAlpha and is responsible for:

1. Aggregating trading data collected during strategy execution
2. Computing performance metrics and statistics
3. Generating Excel reports with performance summaries, yearly and monthly analyses
4. Supporting internationalization (currently Chinese and English)

## Report Generation Process

The report generation process follows a consistent flow, automatically triggered at the end of strategy execution.

```mermaid
flowchart TD
    subgraph "Data Collection Phase"
        StrategyExecution["Strategy Execution"] --> EventCollection["Event Collection"]
        EventCollection --> |"Trades, Orders,\nPortfolio values"| DataStorage["Data Storage"]
    end
    
    subgraph "Analysis Phase"
        TearDown["tear_down method\n(triggered on strategy completion)"] --> MetricsCalculation["Performance Metrics Calculation"]
        MetricsCalculation --> ResultDict["Result Dictionary Creation"]
    end
    
    subgraph "Report Generation Phase"
        ResultDict --> ReportGeneration["generate_report function"]
        ReportGeneration --> TemplateSystem["Excel Template System"]
        TemplateSystem --> OutputFiles["Excel Report Files"]
    end
    
    DataStorage --> TearDown
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:241-569](), [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:161-193]()

## Components and Architecture

The report generation functionality is divided into several key components:

```mermaid
classDiagram
    class AnalyserMod {
        -_total_portfolios
        -_trades
        -_orders
        -_benchmark_daily_returns
        -_portfolio_daily_returns
        +tear_down()
    }
    
    class report {
        +generate_report()
        -_yearly_indicators()
        -_monthly_returns()
        -_monthly_geometric_excess_returns()
        -_pressure_test()
    }
    
    class excel_template {
        +ExcelTemplate
        +SheetSchema
        +SingleCellSchema
        +VerticalSeriesSchema
        +SummaryTemplate
        +generate_xlsx_reports()
    }
    
    AnalyserMod --> report: uses
    report --> excel_template: uses
    excel_template --> "Excel Files": creates
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:54-86](), [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:43-158](), [rqalpha/mod/rqalpha_mod_sys_analyser/report/excel_template.py:18-95]()

### AnalyserMod

`AnalyserMod` is the main module that collects trading data during strategy execution. It subscribes to various events (trades, orders, settlements) and stores the data for later analysis. Key methods:

- `_collect_trade`: Records trade events
- `_collect_order`: Records order events 
- `_collect_daily`: Records daily portfolio state
- `tear_down`: Processes collected data and initiates report generation

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:183-206](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:325-569]()

### Report Generator

The report generation is handled by the `generate_report` function in `report.py`. This function:

1. Creates the output directory
2. Processes the result data to calculate performance metrics
3. Calls Excel report generation functions
4. Saves the reports to the specified path

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:161-193]()

### Excel Template System

The Excel template system provides a flexible way to generate Excel reports using pre-defined templates:

```mermaid
flowchart TD
    TemplateFile["Template Excel Files\n(in templates directory)"] --> TemplateLoading["Template Loading"]
    TemplateLoading --> SchemaCreation["Schema Creation"]
    Data["Performance Data"] --> DataMapping["Data Mapping"]
    SchemaCreation --> DataMapping
    DataMapping --> OutputGeneration["Output File Generation"]
    OutputGeneration --> FinalReports["Final Excel Reports"]
```

Key components:
- `ExcelTemplate`: Base class for Excel templates
- `SheetSchema`: Handles mapping between data and Excel cells
- `SingleCellSchema`: For single cell data
- `VerticalSeriesSchema`: For series data arranged vertically
- `SummaryTemplate`: Main template for summary reports

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/excel_template.py:44-59](), [rqalpha/mod/rqalpha_mod_sys_analyser/report/excel_template.py:18-43](), [rqalpha/mod/rqalpha_mod_sys_analyser/report/excel_template.py:79-88]()

## Report Content

The generated reports include several sheets with detailed performance analysis:

### 1. Overview (概览)

Contains basic information about the strategy and key performance metrics:

| Metric | Description |
|--------|-------------|
| Strategy Name | Name of the strategy |
| Start/End Date | Backtest period |
| Total Returns | Overall strategy returns |
| Annualized Returns | Annualized performance |
| Alpha | Risk-adjusted excess return |
| Beta | Correlation with benchmark |
| Sharpe | Risk-adjusted return |
| Max Drawdown | Maximum decline from peak |
| Volatility | Return volatility |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:339-407]()

### 2. Yearly Indicators (年度指标)

Detailed performance metrics calculated for each year of the strategy:

| Metric | Description |
|--------|-------------|
| Returns | Yearly returns |
| Benchmark Returns | Benchmark yearly returns |
| Excess Returns | Strategy minus benchmark returns |
| Sharpe Ratio | Risk-adjusted return |
| Information Ratio | Risk-adjusted excess return |
| Max Drawdown | Maximum decline within year |
| Alpha/Beta | Risk metrics vs benchmark |
| Volatility | Return volatility |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:47-93]()

### 3. Monthly Returns (月度收益)

Shows strategy returns for each month and calculates yearly cumulative returns:

| Month | Jan | Feb | ... | Dec | Cumulative |
|-------|-----|-----|-----|-----|------------|
| 2020  | 1.2%| 0.5%| ... | 2.1%| 15.6%      |
| 2021  | 0.8%| 1.3%| ... | 1.5%| 12.4%      |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:96-102]()

### 4. Excess Returns (月度超额收益)

Similar to monthly returns but shows excess returns compared to the benchmark.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:105-115]()

### 5. Position Weights (个股权重)

Statistics about position weights in the portfolio, including count, mean, median, and percentiles.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:538-546]()

### 6. Stress Tests (压力测试)

Performance analysis during specific market stress periods:

| Period | Start Date | End Date | Returns | Max Drawdown | Sharpe |
|--------|------------|----------|---------|--------------|--------|
| 公募基金抱团 | 2020-10-09 | 2021-03-01 | 5.6% | -8.3% | 1.2 |
| 行业风格切换 | 2021-09-01 | 2021-12-31 | -2.3% | -12.1% | -0.5 |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/report/report.py:123-158]()

## Enabling Report Generation

Report generation is enabled through the `sys_analyser` module configuration. The key configuration option is `report_save_path`, which specifies where to save the generated reports.

Example configuration:

```python
config = {
    "mod": {
        "sys_analyser": {
            "enabled": True,
            "report_save_path": "./reports/"
        }
    }
}
```

When the `report_save_path` is specified, RQAlpha will automatically generate reports at the end of strategy execution.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:554-557]()

## Internationalization Support

The report generation system supports internationalization through the use of translation files. Currently, it supports English and Chinese (Simplified).

The translation system uses gettext and Babel for translation management:

```mermaid
flowchart LR
    Code["Python Code\nwith _() function"] --> Extraction["Babel Extraction"]
    Extraction --> POTFile["POT Template File"]
    POTFile --> POFiles["PO Translation Files\n(zh_Hans_CN)"]
    POFiles --> Compilation["Babel Compilation"]
    Compilation --> MOFiles["MO Binary Files"]
    MOFiles --> Runtime["Runtime Translation"]
```

Translation files are stored in:
- Template: `messages.pot`
- Chinese (Simplified): `rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po`

Sources: [babel.cfg:1-11](), [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po:405-447]()

## Summary

The report generation system in RQAlpha provides comprehensive performance analysis for trading strategies. It automatically processes trading data, calculates metrics, and generates Excel reports with detailed analysis. The system uses a flexible template-based approach and supports internationalization.

By analyzing these reports, users can gain valuable insights into their strategy's performance, risk characteristics, and how it compares to benchmarks across different time periods and market conditions.

---

# Page: Mod System

# Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



The Mod System is a key component of RQAlpha's architecture that provides a modular and extensible framework for customizing the trading engine's behavior. It allows users to easily enable, disable, or configure various modules (mods) to tailor the system to their specific requirements. This page explains how the mod system works, its architecture, and how to create custom mods.

## Overview

RQAlpha's Mod System provides a flexible plugin architecture that enables:

1. Separation of core functionality into modular components
2. Addition of new features without modifying core code
3. Configuration of system behavior through enabling/disabling specific mods
4. Creation of custom mods for specialized functionality

The mod system serves as an extension mechanism for aspects like simulation rules, account handling, risk management, and performance analysis.

```mermaid
graph TD
    Environment["Environment"] -->|contains| ModHandler["ModHandler"]
    Environment -->|contains| EventBus["EventBus"]
    ModHandler -->|loads and manages| ModDict["mod_dict Dictionary"]
    ModDict -->|system mods| SysMods["System Mods"]
    ModDict -->|custom mods| CustomMods["Custom Mods"]
    
    SysMods --> SysAccounts["sys_accounts"]
    SysMods --> SysAnalyser["sys_analyser"]
    SysMods --> SysProgress["sys_progress"]
    SysMods --> SysRisk["sys_risk"]
    SysMods --> SysSimulation["sys_simulation"]
    SysMods --> SysTransactionCost["sys_transaction_cost"]
    SysMods --> SysScheduler["sys_scheduler"]
    
    AbstractMod["AbstractMod Interface"] -.->|implements| ModImplementation["Mod Implementations"]
    ModImplementation -->|includes| SysMods
    ModImplementation -->|includes| CustomMods
    
    Mods["Mods"] -->|subscribe to| EventBus
    EventBus -->|publishes events to| Mods
```

Sources: [rqalpha/mod/__init__.py:1-98](), [rqalpha/environment.py:1-219]()

## ModHandler

The ModHandler is the central component of the Mod System, responsible for loading, initializing, and managing all mods throughout the RQAlpha lifecycle.

### Key Functions

1. **Loading Mods**: Reads the enabled mods from configuration and loads them
2. **Initialization**: Initializes each mod with the environment and its configuration
3. **Startup**: Calls the `start_up` method of each mod to prepare it for execution
4. **Teardown**: Calls the `tear_down` method of each mod when RQAlpha execution ends

```mermaid
sequenceDiagram
    participant Main as "RQAlpha Main"
    participant Env as "Environment"
    participant MH as "ModHandler"
    participant MM as "Mod Module"
    participant MI as "Mod Instance"
    
    Main->>Env: create environment
    Env->>MH: set_env(environment)
    
    loop For each enabled mod in config
        MH->>MH: Get mod configuration
        alt If lib specified in config
            MH->>MM: import_mod(lib)
        else If mod in SYSTEM_MOD_LIST
            MH->>MM: import_mod("rqalpha.mod.rqalpha_mod_" + mod_name)
        else
            MH->>MM: import_mod("rqalpha_mod_" + mod_name)
        end
        MM-->>MH: module
        MH->>MM: load_mod()
        MM-->>MH: mod instance
        MH->>MH: Store mod instance in _mod_dict
    end
    
    MH->>Env: Set mod_dict
    
    Main->>MH: start_up()
    loop For each mod in priority order
        MH->>MI: start_up(env, mod_config)
    end
    
    Note over Main, MI: RQAlpha running...
    
    Main->>MH: tear_down(*args)
    loop For each mod in reverse order
        MH->>MI: tear_down(*args)
        MI-->>MH: result
    end
```

Sources: [rqalpha/mod/__init__.py:29-88]()

## System Mods

RQAlpha comes with a set of built-in mods that provide essential functionality. These are known as "system mods" and are defined in the `SYSTEM_MOD_LIST` in the mod package.

| Mod Name | Purpose |
|----------|---------|
| `sys_accounts` | Manages different account types (stock, future) and their positions |
| `sys_analyser` | Analyzes strategy performance and generates reports |
| `sys_progress` | Displays progress information during execution |
| `sys_risk` | Implements risk management rules |
| `sys_simulation` | Simulates orders execution in backtest |
| `sys_transaction_cost` | Calculates transaction costs (commissions, slippage, etc.) |
| `sys_scheduler` | Schedules functions to run at specific times |

For instance, the `sys_simulation` mod provides simulation capabilities for backtesting, including features like:
- Order matching logic
- Price limits
- Volume limits
- Slippage modeling

Sources: [rqalpha/mod/__init__.py:90-98](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:1-111](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:1-121]()

## Mod Configuration

Mods are configured through the RQAlpha configuration system. Each mod has its own section in the config, with parameters that control its behavior.

### Configuration Structure

Mod configurations are stored under the `mod` section in the RQAlpha config. Each mod has its own subsection with an `enabled` flag and mod-specific parameters.

```mermaid
graph TD
    Config["RQAlpha Config"] -->|contains| ModConfig["mod Configuration"]
    ModConfig -->|contains| ModEntries["Mod Entries"]
    ModEntries -->|example| SysSimulation["sys_simulation"]
    ModEntries -->|example| SysAccounts["sys_accounts"]
    ModEntries -->|example| CustomMod["custom_mod"]
    
    SysSimulation -->|has attributes| SimAttrs["Attributes"]
    SimAttrs -->|enabled| SimEnabled["enabled: True/False"]
    SimAttrs -->|matching_type| SimMatching["matching_type: 'current_bar'"]
    SimAttrs -->|other| SimOther["Other attributes"]
    
    SysAccounts -->|has attributes| AccAttrs["Attributes"]
    AccAttrs -->|enabled| AccEnabled["enabled: True/False"]
    AccAttrs -->|other| AccOther["Other attributes"]
    
    CustomMod -->|has attributes| CustomAttrs["Attributes"]
    CustomAttrs -->|enabled| CustomEnabled["enabled: True/False"]
    CustomAttrs -->|lib| CustomLib["lib: 'custom_module_path'"]
    CustomAttrs -->|other| CustomOther["Other attributes"]
```

For example, the `sys_simulation` mod has configuration options like:

```python
__config__ = {
    "signal": False,                   # Enable signal mode
    "matching_type": None,             # How orders are matched
    "price_limit": True,               # Enable price limits
    "liquidity_limit": False,          # Limit for low liquidity
    "volume_limit": True,              # Limit order volume
    "volume_percent": 0.25,            # Max volume percent
    "slippage_model": "PriceRatioSlippage",  # Slippage model
    "slippage": 0,                     # Slippage value
    # ... other settings
}
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-48](), [rqalpha/mod/__init__.py:29-68]()

### Command Line Integration

Mods can expose parameters to the command line interface for easier configuration. For example, the `sys_simulation` mod adds options like:

- `--signal`: Enable signal mode
- `--slippage`: Set slippage value
- `--slippage-model`: Set slippage model
- `--matching-type`: Set matching type

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:60-111]()

## Creating Custom Mods

Users can create their own mods to extend RQAlpha's functionality. 

### Structure of a Custom Mod

A custom mod consists of at least three components:

1. **Configuration Dictionary**: Defines the mod's parameters and default values
2. **Mod Class**: Implements the `AbstractMod` interface
3. **`load_mod()` Function**: Returns an instance of the mod class

```mermaid
graph TD
    AbstractMod["AbstractMod Interface"] -.->|implements| CustomMod["Custom Mod Class"]
    
    subgraph "Interface Methods"
        StartUp["start_up(env, config)"]
        TearDown["tear_down(*args)"]
    end
    
    CustomMod -->|implements| InterfaceMethods["Interface Methods"]
    
    Config["__config__ Dictionary"] -->|defines| ModConfig["Mod Configuration"]
    CustomMod -->|accesses| ModConfig
    
    LoadMod["load_mod() Function"] -->|returns| CustomMod
    
    EventBus["env.event_bus"] -.->|provides| Events["Events"]
    CustomMod -->|subscribes to| Events
    Events -->|EVENT.BAR| BarEvent["Bar Event"]
    Events -->|EVENT.TICK| TickEvent["Tick Event"]
    Events -->|EVENT.BEFORE_TRADING| BTEvent["Before Trading Event"]
    Events -->|EVENT.AFTER_TRADING| ATEvent["After Trading Event"]
    Events -->|other| OtherEvents["Other Events"]
```

### Implementing a Custom Mod

Here's how to implement a basic custom mod:

1. Create a `__config__` dictionary with your mod's parameters
2. Implement a class that inherits from `AbstractMod`
3. Implement the `start_up` and `tear_down` methods
4. Create a `load_mod` function that returns an instance of your mod class

### Event Integration

Mods can integrate with RQAlpha's event system to respond to various events:

```python
# Example of event subscription in a mod
def start_up(self, env, mod_config):
    self._env = env
    # Subscribe to events
    self._env.event_bus.add_listener(EVENT.BAR, self.on_bar)
    self._env.event_bus.add_listener(EVENT.TICK, self.on_tick)
    self._env.event_bus.add_listener(EVENT.BEFORE_TRADING, self.before_trading)
    self._env.event_bus.add_listener(EVENT.AFTER_TRADING, self.after_trading)
```

The most commonly used events include:
- `EVENT.BAR`: Triggered for each new bar
- `EVENT.TICK`: Triggered for each new tick
- `EVENT.BEFORE_TRADING`: Triggered before trading starts
- `EVENT.AFTER_TRADING`: Triggered after trading ends
- `EVENT.ORDER`: Triggered when an order is created
- `EVENT.TRADE`: Triggered when a trade occurs

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:30-122](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:59-69]()

## Integration Examples

Examining system mods provides good examples of how mods integrate with RQAlpha:

### Broker Registration Example

The `sys_simulation` mod registers custom brokers based on configuration:

```python
def start_up(self, env, mod_config):
    # ... initialization code ...
    
    if mod_config.signal:
        env.set_broker(SignalBroker(env, mod_config))
    else:
        env.set_broker(SimulationBroker(env, mod_config))
        
    event_source = SimulationEventSource(env)
    env.set_event_source(event_source)
    
    # ... additional setup ...
```

### Event Handler Example

The `SimulationBroker` in the `sys_simulation` mod subscribes to events to implement backtesting logic:

```python
def __init__(self, env, mod_config):
    # ... initialization ...
    
    # Subscribe to events
    self._env.event_bus.add_listener(EVENT.BEFORE_TRADING, self.before_trading)
    self._env.event_bus.add_listener(EVENT.BAR, self.on_bar)
    self._env.event_bus.add_listener(EVENT.TICK, self.on_tick)
    self._env.event_bus.add_listener(EVENT.AFTER_TRADING, self.after_trading)
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:65-68](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:56-63]()

## Mod Priority

Mods are loaded in order of their priority, which is specified in the mod configuration:

```python
self._mod_list.sort(key=lambda item: getattr(item[1], "priority", 100))
```

This allows mods to have dependencies on other mods, ensuring they are initialized in the correct order.

Sources: [rqalpha/mod/__init__.py:66]()

## Conclusion

The Mod System is a powerful feature of RQAlpha that provides extensibility and customization. By understanding how mods work, users can:

1. Configure existing system mods to adjust behavior
2. Create custom mods to add new functionality
3. Integrate with RQAlpha's event system to respond to trading events

This modular architecture allows RQAlpha to be tailored to a wide range of trading strategies and requirements.

For information on specific system mods and their capabilities, see the dedicated pages in this wiki for each mod.

---

# Page: System Mods

# System Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



This page documents the built-in system mods that ship with RQAlpha. System mods provide core functionality including account management, simulation, analytics, risk controls, transaction costs, and scheduling. For information about the mod system architecture and creating custom mods, see [Mod System](#10) and [Creating Custom Mods](#10.2).

## Overview

System mods are pre-installed plugins that implement essential backtest and trading functionality. They are enabled by default and work together to provide a complete trading system. Each system mod focuses on a specific domain:

| Mod Name | Purpose | Key Components |
|----------|---------|----------------|
| `sys_accounts` | Account models and trading APIs | Account types, Position models, Order APIs |
| `sys_simulation` | Simulation engine | SimulationBroker, Matchers, EventSource |
| `sys_analyser` | Performance analytics | Metrics calculation, Report generation |
| `sys_risk` | Risk management | Pre-trade validators, Position limits |
| `sys_transaction_cost` | Transaction costs | Commission calculators, Tax models |
| `sys_scheduler` | Scheduled execution | Timer functions, Periodic tasks |
| `sys_progress` | Progress tracking | Console output of backtest progress |

System mods are loaded during the initialization phase via `ModHandler` and register their components with the `Environment` singleton.

Sources: [rqalpha/main.py:137-147](), [README.rst:88-100](), [docs/source/index.rst:62-74]()

## System Mod Architecture

The following diagram illustrates how system mods integrate with the core RQAlpha framework and each other:

```mermaid
graph TB
    subgraph "Initialization"
        Main["main.run"]
        ModHandler["ModHandler"]
        Env["Environment"]
    end
    
    subgraph "System Mods Layer"
        SysAccounts["sys_accounts<br/>Account Models & APIs"]
        SysSimulation["sys_simulation<br/>Broker & Matcher"]
        SysAnalyser["sys_analyser<br/>Metrics Collector"]
        SysRisk["sys_risk<br/>Validators"]
        SysTxCost["sys_transaction_cost<br/>Fee Calculators"]
        SysScheduler["sys_scheduler<br/>Timers"]
        SysProgress["sys_progress<br/>Progress Bar"]
    end
    
    subgraph "Extension Points"
        SetBroker["env.set_broker()"]
        AddValidator["env.add_frontend_validator()"]
        SetTxCost["env.set_transaction_cost_decider()"]
        ExportAPI["export_as_api()"]
        SetAccountModel["env.set_account_model()"]
    end
    
    subgraph "Core Components"
        Broker["Broker"]
        Portfolio["Portfolio"]
        EventBus["EventBus"]
        DataProxy["DataProxy"]
    end
    
    Main --> ModHandler
    ModHandler --> SysAccounts
    ModHandler --> SysSimulation
    ModHandler --> SysAnalyser
    ModHandler --> SysRisk
    ModHandler --> SysTxCost
    ModHandler --> SysScheduler
    ModHandler --> SysProgress
    
    SysAccounts --> ExportAPI
    SysAccounts --> SetAccountModel
    SysSimulation --> SetBroker
    SysRisk --> AddValidator
    SysTxCost --> SetTxCost
    
    SetBroker --> Broker
    SetAccountModel --> Portfolio
    AddValidator --> Broker
    SetTxCost --> Broker
    ExportAPI --> Env
    
    SysAnalyser --> EventBus
    SysScheduler --> EventBus
```

**Initialization Flow:**

1. `ModHandler.start_up()` iterates through enabled mods in `mod_config.yml`
2. Each mod's `start_up(env, mod_config)` method registers components with `Environment`
3. Mods use extension points like `set_broker()`, `add_frontend_validator()`, `export_as_api()`
4. Core components (`Broker`, `Portfolio`, `EventBus`) are configured by system mods
5. Strategy execution begins with all system mod functionality available

Sources: [rqalpha/main.py:137-147](), [rqalpha/main.py:166-172]()

## sys_accounts Mod

**Purpose:** Provides account models, position tracking, and trading API implementations for stocks and futures.

### Key Responsibilities

- **Account Models**: Implements `StockAccount`, `FutureAccount` with cash management and position tracking
- **Position Models**: Implements `StockPosition`, `FuturePosition` with P&L calculation and FIFO queues
- **Trading APIs**: Provides order placement functions (`order_shares`, `buy_open`, etc.)
- **Smart Order Routing**: Handles complex order logic like futures close_today vs close

### Registration During start_up()

```mermaid
graph LR
    SysAccounts["sys_accounts.start_up()"]
    
    SetAccountModel["env.set_account_model()"]
    SetPositionModel["env.set_position_model()"]
    ExportAPI["export_as_api()"]
    SetSmartOrder["env.set_smart_order()"]
    
    SysAccounts --> SetAccountModel
    SysAccounts --> SetPositionModel
    SysAccounts --> ExportAPI
    SysAccounts --> SetSmartOrder
    
    SetAccountModel --> StockAccount["StockAccount"]
    SetAccountModel --> FutureAccount["FutureAccount"]
    
    SetPositionModel --> StockPosition["StockPosition"]
    SetPositionModel --> FuturePosition["FuturePosition"]
    
    ExportAPI --> OrderShares["order_shares()"]
    ExportAPI --> BuyOpen["buy_open()"]
    ExportAPI --> OrderTargetPortfolio["order_target_portfolio()"]
```

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cash_matching_multiplier` | float | 1.0 | Multiplier for cash requirement validation |
| `validate_stock_position` | bool | true | Enable stock position validation |
| `validate_future_position` | bool | true | Enable futures position validation |
| `financing_rate` | float | 0.0 | Annual financing interest rate for margin trading |
| `financing_stocks_restriction_enabled` | bool | false | Restrict financing to specific stock pool |
| `dividend_tax_rate` | float | 0.0 | Fixed dividend tax rate |

**Configuration Reference:** The mod reads from `config.mod.sys_accounts.*` and provides configuration to components like `Portfolio`.

Sources: [rqalpha/main.py:171](), [CHANGELOG.rst:10](), [CHANGELOG.rst:474]()

## sys_simulation Mod

**Purpose:** Provides the simulation engine including order matching, broker simulation, and event generation.

### Key Components

- **SimulationBroker**: Manages order lifecycle, maintains order queues, coordinates matching
- **SignalBroker**: Alternative broker for signal-only mode without actual order execution
- **Matchers**: Implements matching algorithms (bar-based, tick-based, counterparty)
- **SimulationEventSource**: Generates BAR/TICK/SETTLEMENT events from data

### Matching Strategies

```mermaid
graph TB
    Broker["SimulationBroker"]
    
    BarMatcher["DefaultBarMatcher<br/>Uses bar OHLC"]
    TickMatcher["DefaultTickMatcher<br/>Uses tick prices"]
    CounterPartyMatcher["CounterPartyOfferMatcher<br/>Uses order book depth"]
    
    Constraints["Matching Constraints"]
    PriceLimit["price_limit<br/>Checks limit up/down"]
    VolumeLimit["volume_limit<br/>Limits by bar volume"]
    LiquidityLimit["liquidity_limit<br/>Slippage adjustments"]
    InactiveLimit["inactive_limit<br/>Rejects on zero volume"]
    
    Broker --> BarMatcher
    Broker --> TickMatcher
    Broker --> CounterPartyMatcher
    
    BarMatcher --> Constraints
    TickMatcher --> Constraints
    CounterPartyMatcher --> Constraints
    
    Constraints --> PriceLimit
    Constraints --> VolumeLimit
    Constraints --> LiquidityLimit
    Constraints --> InactiveLimit
```

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `matching_type` | str | None | Matching algorithm: `current_bar`, `next_bar`, `last`, `best_own`, `best_counterparty`, `counterparty_offer` |
| `volume_limit` | bool | true | Enable volume-based fill limits |
| `volume_percent` | float | 0.25 | Maximum percentage of bar volume to fill |
| `price_limit` | bool | true | Reject orders outside limit up/down |
| `liquidity_limit` | bool | false | Apply liquidity-based slippage |
| `inactive_limit` | bool | false | Reject orders on bars with zero volume |
| `submit_order_price_check` | bool | true | Validate order prices before submission |

**Broker Selection**: The mod calls `env.set_broker()` with either `SimulationBroker` or `SignalBroker` based on configuration.

Sources: [CHANGELOG.rst:392-393](), [CHANGELOG.rst:242-245]()

## sys_analyser Mod

**Purpose:** Collects trading data throughout execution and generates performance analytics and reports.

### Data Collection

The mod subscribes to events to collect data at each stage:

- **PRE_BEFORE_TRADING**: Records daily starting state
- **TRADE**: Captures all trade executions
- **POST_SETTLEMENT**: Records end-of-day portfolio state
- **POST_STRATEGY_RUN**: Generates final reports

### Output Formats

```mermaid
graph LR
    Analyser["AnalyserMod"]
    
    Collectors["Data Collectors"]
    TradeCollector["Trade Collector"]
    PortfolioCollector["Portfolio Collector"]
    PositionCollector["Position Collector"]
    
    Outputs["Report Outputs"]
    Pickle["results.pkl<br/>Dict with DataFrames"]
    CSV["trades.csv<br/>portfolios.csv<br/>positions.csv"]
    Excel["summary.xlsx<br/>Multiple sheets"]
    Plot["matplotlib plots<br/>Equity curves"]
    
    Analyser --> Collectors
    Collectors --> TradeCollector
    Collectors --> PortfolioCollector
    Collectors --> PositionCollector
    
    Collectors --> Outputs
    Outputs --> Pickle
    Outputs --> CSV
    Outputs --> Excel
    Outputs --> Plot
```

### Performance Metrics Calculated

The mod uses the `rqrisk` library to calculate:

- Returns: total_returns, annualized_returns
- Risk: volatility, max_drawdown, downside_risk
- Risk-adjusted: sharpe, sortino, information_ratio
- Benchmark-relative: alpha, beta, tracking_error
- Advanced: calmar, ulcer_index, win_rate, profit_loss_ratio

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `record` | bool | true | Enable data recording |
| `output_file` | str | None | Path to save results.pkl |
| `plot` | bool | false | Generate matplotlib plots |
| `plot_save_file` | str | None | Path to save plot image |
| `report_save_path` | str | None | Directory for CSV/Excel reports |
| `plot_config` | dict | {} | Customize plot appearance |

**Report Generation**: The mod's `tear_down()` method processes collected data and generates all configured output formats.

Sources: [CHANGELOG.rst:94-95](), [CHANGELOG.rst:273-274]()

## sys_risk Mod

**Purpose:** Implements pre-trade risk controls by validating orders before submission to the broker.

### Validator Chain

```mermaid
graph TB
    OrderAPI["Trading API<br/>order_shares/buy_open"]
    
    RiskMod["sys_risk Mod"]
    
    Validators["Frontend Validators"]
    CashValidator["CashValidator<br/>Check sufficient cash"]
    PositionValidator["PositionValidator<br/>Check position limits"]
    OrderSizeValidator["OrderSizeValidator<br/>Validate order size"]
    SelfTradeValidator["SelfTradeValidator<br/>Prevent self-trading"]
    
    Broker["env.broker.submit_order()"]
    
    OrderAPI --> RiskMod
    RiskMod --> Validators
    
    Validators --> CashValidator
    Validators --> PositionValidator
    Validators --> OrderSizeValidator
    Validators --> SelfTradeValidator
    
    Validators -->|Pass| Broker
    Validators -->|Reject| RejectedOrder["Order Rejected"]
```

### Validator Implementations

**CashValidator**: Verifies account has sufficient cash for the order, accounting for:
- Frozen cash from existing pending orders
- Estimated transaction costs
- Margin requirements for futures

**PositionValidator**: Checks position constraints:
- Stock: Cannot sell more than available position (accounting for T+1)
- Futures: Validates sufficient contracts available for closing positions

**OrderSizeValidator**: Validates order quantity:
- Stock: Must be in round lots (100 shares) except for final sell-out
- Futures: Must be integer number of contracts

**SelfTradeValidator**: Prevents orders that could self-match with existing pending orders on the opposite side.

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | bool | true | Enable risk validation |
| `validate_cash` | bool | true | Enable cash validation |
| `validate_position` | bool | true | Enable position validation |
| `validate_order_size` | bool | true | Enable order size validation |

**Registration**: The mod calls `env.add_frontend_validator()` for each enabled validator during `start_up()`.

Sources: [CHANGELOG.rst:586-587]()

## sys_transaction_cost Mod

**Purpose:** Calculates transaction costs including commissions and taxes for different instrument types and markets.

### Cost Calculation Architecture

```mermaid
graph TB
    Trade["Trade Object"]
    
    TxCostDecider["TransactionCostDecider"]
    
    StockDecider["StockTransactionCostDecider"]
    FutureDecider["FutureTransactionCostDecider"]
    
    StockCosts["Stock Costs"]
    Commission["Commission<br/>commission_multiplier * rate"]
    Tax["Tax<br/>Stamp duty on sells"]
    MinCommission["Minimum Commission<br/>stock_min_commission"]
    
    FutureCosts["Future Costs"]
    OpenCommission["Open Commission<br/>By volume or money"]
    CloseCommission["Close Commission<br/>Different for today"]
    NoTax["No Tax"]
    
    Trade --> TxCostDecider
    TxCostDecider --> StockDecider
    TxCostDecider --> FutureDecider
    
    StockDecider --> StockCosts
    StockCosts --> Commission
    StockCosts --> Tax
    StockCosts --> MinCommission
    
    FutureDecider --> FutureCosts
    FutureCosts --> OpenCommission
    FutureCosts --> CloseCommission
    FutureCosts --> NoTax
```

### Stock Transaction Costs

**Commission Calculation:**
```
commission = max(
    trade_value * commission_rate * commission_multiplier,
    stock_min_commission
)
```

**Tax (Stamp Duty):**
```
tax = trade_value * tax_rate * tax_multiplier  (only on sells)
```

### Futures Transaction Costs

Futures use different commission structures:
- **BY_MONEY**: Commission = contract_value * commission_rate
- **BY_VOLUME**: Commission = contract_quantity * commission_per_contract

Different rates apply for:
- Open positions: `open_commission_ratio`
- Close positions (yesterday): `close_commission_ratio`  
- Close positions (today): `close_commission_today_ratio`

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `commission_multiplier` | float | 1.0 | Multiplier for stock commission |
| `stock_min_commission` | float | 5.0 | Minimum commission per stock trade (CNY) |
| `stock_commission_rate` | float | 0.0003 | Stock commission rate (0.03%) |
| `tax_multiplier` | float | 1.0 | Multiplier for stamp duty |
| `stock_tax_rate` | float | 0.0005 | Stamp duty rate (0.05%) |
| `cn_futures_info` | dict | {} | Per-contract commission rates for futures |

**Integration**: The mod calls `env.set_transaction_cost_decider()` to register cost calculators during `start_up()`.

Sources: [CHANGELOG.rst:393-394](), [CHANGELOG.rst:740-741]()

## sys_scheduler Mod

**Purpose:** Provides timer-based execution allowing strategies to run logic at specific times or intervals.

### Scheduler Architecture

```mermaid
graph TB
    Scheduler["Scheduler"]
    
    TimerTypes["Timer Types"]
    MarketOpen["Market Open<br/>run_daily(time='09:31')"]
    MarketClose["Market Close<br/>run_daily(time='14:55')"]
    DailyTimer["Daily<br/>run_daily(time)"]
    WeeklyTimer["Weekly<br/>run_weekly(weekday, time)"]
    MonthlyTimer["Monthly<br/>run_monthly(tradingday, time)"]
    
    EventTrigger["Event-Based Triggering"]
    BeforeTrading["BEFORE_TRADING Event"]
    BarEvent["BAR Event"]
    
    UserFunction["User Function<br/>Callback execution"]
    
    Scheduler --> TimerTypes
    TimerTypes --> MarketOpen
    TimerTypes --> MarketClose
    TimerTypes --> DailyTimer
    TimerTypes --> WeeklyTimer
    TimerTypes --> MonthlyTimer
    
    TimerTypes --> EventTrigger
    EventTrigger --> BeforeTrading
    EventTrigger --> BarEvent
    
    EventTrigger --> UserFunction
```

### Timer Registration

Strategies register scheduled functions via exported APIs:

```python
# Example usage in strategy
def init(context):
    # Run at market open daily
    scheduler.run_daily(my_function, time_rule=market_open())
    
    # Run at specific time
    scheduler.run_daily(my_function, time_rule=time_rule(hour=10, minute=30))
    
    # Run weekly on Monday
    scheduler.run_weekly(my_function, weekday=1, time_rule=market_open())
```

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | bool | true | Enable scheduler functionality |

**API Exports**: The mod exports `run_daily`, `run_weekly`, `run_monthly` and time rule helpers via `export_as_api()`.

Sources: [README.rst:97]()

## sys_progress Mod

**Purpose:** Displays backtest progress in the console with a progress bar and percentage completion.

### Progress Display

```
Backtest Progress: 45.2% [==============>              ] 2016-03-15 / 2016-12-31
```

The mod calculates progress based on:
- Current trading date vs total date range
- Number of bars processed vs total bars
- Updates on each BAR/TICK event

### Implementation

The mod subscribes to trading events and updates a console progress bar showing:
- Percentage complete
- Current date being processed
- Visual progress indicator

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | bool | true | Show progress bar |

**Minimal Overhead**: The progress display has negligible performance impact as it only updates on discrete events.

Sources: [README.rst:95]()

## Mod Configuration and Management

### Configuration File Structure

System mods are configured in `mod_config.yml` (separate from main `config.yml`):

```yaml
sys_accounts:
  enabled: true
  financing_rate: 0.0
  validate_stock_position: true
  validate_future_position: true

sys_simulation:
  enabled: true
  matching_type: null
  volume_limit: true
  volume_percent: 0.25

sys_analyser:
  enabled: true
  record: true
  output_file: null
  plot: false

sys_risk:
  enabled: true
  validate_cash: true

sys_transaction_cost:
  enabled: true
  commission_multiplier: 1.0
  
sys_scheduler:
  enabled: true

sys_progress:
  enabled: true
```

### CLI Management Commands

```bash
# List all mods and their status
$ rqalpha mod list

# Enable a mod
$ rqalpha mod enable sys_analyser

# Disable a mod
$ rqalpha mod disable sys_progress
```

These commands modify `~/.rqalpha/mod_config.yml`.

Sources: [rqalpha/utils/config.py:55-61](), [README.rst:78-86]()

## Mod Initialization Order

System mods are initialized in the order they appear in `mod_config.yml`. The lifecycle is:

```mermaid
sequenceDiagram
    participant Main as main.run()
    participant ModHandler
    participant Env as Environment
    participant SysMod as System Mod
    participant Broker
    participant Portfolio
    
    Main->>ModHandler: ModHandler()
    Main->>ModHandler: set_env(env)
    Main->>ModHandler: start_up()
    
    loop For each enabled mod
        ModHandler->>SysMod: load mod from config
        ModHandler->>SysMod: start_up(env, mod_config)
        
        alt sys_simulation
            SysMod->>Env: set_broker(SimulationBroker)
            Env->>Broker: Register broker
        else sys_accounts
            SysMod->>Env: set_account_model()
            SysMod->>Env: export_as_api()
        else sys_risk
            SysMod->>Env: add_frontend_validator()
        end
    end
    
    Note over Main,Portfolio: Strategy execution...
    
    Main->>ModHandler: tear_down(exit_code)
    
    loop For each mod (reverse order)
        ModHandler->>SysMod: tear_down(code, exception)
        
        alt sys_analyser
            SysMod->>SysMod: Generate reports
            SysMod->>Main: Return results dict
        end
    end
```

**Key Points:**
1. Mods with dependencies should be ordered appropriately (e.g., `sys_accounts` before `sys_simulation`)
2. Each mod's `start_up()` receives `env` and `mod_config`
3. Mods register components that are used during strategy execution
4. `tear_down()` is called in reverse order, allowing cleanup and final processing
5. Only `sys_analyser` returns results from `tear_down()`

Sources: [rqalpha/main.py:137-148](), [rqalpha/main.py:223-232](), [rqalpha/main.py:244-249]()

---

# Page: Creating Custom Mods

# Creating Custom Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

This document provides a step-by-step guide for creating custom mods to extend RQAlpha's functionality. A mod (module) is a plugin that can inject custom components, override default behavior, or add new APIs to the trading system. For an overview of the mod system architecture and built-in system mods, see [Mod System](#10) and [System Mods](#10.1).

This guide covers:
- Implementing the `AbstractMod` interface
- Using extension points to inject custom components
- Registering and configuring custom mods
- Creating custom APIs, brokers, validators, and data sources

---

## AbstractMod Interface

All mods must implement the `AbstractMod` interface, which defines two lifecycle methods that RQAlpha calls during execution.

### Required Methods

| Method | Purpose | Called When |
|--------|---------|-------------|
| `start_up(env, mod_config)` | Initialize mod and register components | System initialization, before strategy loads |
| `tear_down(code, exception)` | Clean up resources and finalize operations | System shutdown, after strategy completes |

**Interface Definition:**

```python
class AbstractMod(metaclass=abc.ABCMeta):
    @abc.abstractmethod
    def start_up(self, env, mod_config):
        # env: Environment singleton - provides access to all system components
        # mod_config: RqAttrDict - configuration parameters for this mod
        raise NotImplementedError

    def tear_down(self, code, exception=None):
        # code: EXIT_CODE enum - reason for shutdown
        # exception: Optional exception that caused shutdown
        raise NotImplementedError
```

### Parameters

**`start_up` Parameters:**
- **`env`**: The `Environment` singleton instance providing access to:
  - `env.config` - System configuration
  - `env.event_bus` - Event publication/subscription
  - `env.data_proxy` - Data access layer
  - Extension methods like `env.set_broker()`, `env.add_frontend_validator()`, etc.
- **`mod_config`**: Configuration dictionary for this specific mod (from `config.yml` or CLI)

**`tear_down` Parameters:**
- **`code`**: Exit code constant from `const.EXIT_CODE` (e.g., `EXIT_SUCCESS`, `EXIT_USER_ERROR`)
- **`exception`**: The exception object if system exited due to error, otherwise `None`

**Sources:** [rqalpha/interface.py:626-650](), [rqalpha/environment.py:41-226]()

---

## Mod Structure and Discovery

### Naming Convention

Mods follow a standard naming pattern for automatic discovery:

```
rqalpha_mod_<mod_name>
```

For example:
- `rqalpha_mod_sys_accounts` - System accounts mod
- `rqalpha_mod_sys_simulation` - Simulation broker mod
- `rqalpha_mod_my_custom` - Your custom mod

### File Structure

A minimal mod requires:

```
rqalpha_mod_my_custom/
├── __init__.py          # Contains load_mod() function
└── mod.py              # Contains mod implementation class
```

**Required Function in `__init__.py`:**

```python
def load_mod():
    from .mod import MyCustomMod
    return MyCustomMod()
```

### Mod Loading Process

```mermaid
sequenceDiagram
    participant Main as main.run()
    participant ModHandler
    participant Config as config.yml/CLI
    participant ModModule as Mod Module
    participant Env as Environment

    Main->>ModHandler: Create ModHandler()
    Main->>ModHandler: set_env(env)
    Main->>ModHandler: start_up()
    
    ModHandler->>Config: Read enabled mods
    Config-->>ModHandler: mod list with config
    
    loop For each enabled mod
        ModHandler->>ModModule: Import and call load_mod()
        ModModule-->>ModHandler: Return mod instance
        ModHandler->>ModModule: Call mod.start_up(env, mod_config)
        ModModule->>Env: Register components via extension points
    end
    
    Note over Main: Strategy executes...
    
    Main->>ModHandler: tear_down(code, exception)
    
    loop For each mod in reverse order
        ModHandler->>ModModule: Call mod.tear_down(code, exception)
    end
```

**Sources:** [rqalpha/main.py:137-147](), [rqalpha/mod/__init__.py]()

---

## Extension Points

The `Environment` class provides multiple extension points that mods can use to inject custom behavior. These methods are called during the `start_up` phase.

### Core Component Extension Points

| Extension Point | Purpose | Method Signature |
|----------------|---------|------------------|
| `set_broker` | Replace order execution broker | `env.set_broker(broker: AbstractBroker)` |
| `set_data_source` | Replace data provider | `env.set_data_source(data_source: AbstractDataSource)` |
| `set_event_source` | Replace event generator | `env.set_event_source(event_source: AbstractEventSource)` |
| `set_persist_provider` | Replace persistence layer | `env.set_persist_provider(provider: AbstractPersistProvider)` |
| `set_price_board` | Replace price board | `env.set_price_board(price_board: AbstractPriceBoard)` |

### Enhancement Extension Points

| Extension Point | Purpose | Method Signature |
|----------------|---------|------------------|
| `add_frontend_validator` | Add order validation | `env.add_frontend_validator(validator, instrument_type=None)` |
| `set_transaction_cost_decider` | Set fee calculator | `env.set_transaction_cost_decider(instrument_type, decider, market)` |
| `export_as_api` | Inject custom API function | Decorator: `@export_as_api` |

### Extension Points Architecture

```mermaid
graph TB
    subgraph "Environment Extension Points"
        Env[Environment Singleton]
        
        Env -->|set_broker| BrokerSlot[broker: AbstractBroker]
        Env -->|set_data_source| DataSourceSlot[data_source: AbstractDataSource]
        Env -->|set_event_source| EventSourceSlot[event_source: AbstractEventSource]
        Env -->|add_frontend_validator| ValidatorList[_frontend_validators: List]
        Env -->|set_transaction_cost_decider| TxCostMap[_transaction_cost_deciders: Dict]
        Env -->|set_price_board| PriceBoardSlot[price_board: AbstractPriceBoard]
    end
    
    subgraph "Custom Mod Implementation"
        CustomMod[CustomMod.start_up]
        
        CustomMod -->|Creates| CustomBroker[CustomBroker]
        CustomMod -->|Creates| CustomValidator[CustomValidator]
        CustomMod -->|Creates| CustomAPI[Custom API Functions]
    end
    
    CustomBroker -->|Injected via| BrokerSlot
    CustomValidator -->|Injected via| ValidatorList
    CustomAPI -->|Injected via| Env
    
    style Env fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CustomMod fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/environment.py:89-226](), [rqalpha/interface.py]()

---

## Step-by-Step Guide: Creating a Simple Mod

This example creates a mod that logs additional information during trading.

### Step 1: Create Mod Directory Structure

```
rqalpha_mod_logging_demo/
├── __init__.py
└── mod.py
```

### Step 2: Implement `load_mod()` Function

**File: `rqalpha_mod_logging_demo/__init__.py`**

```python
from rqalpha.interface import AbstractMod

# Module configuration with defaults
__config__ = {
    "enabled": False,
    "log_prefix": "[TRADING]"
}

def load_mod():
    """Entry point called by ModHandler"""
    from .mod import LoggingDemoMod
    return LoggingDemoMod()
```

### Step 3: Implement AbstractMod

**File: `rqalpha_mod_logging_demo/mod.py`**

```python
from rqalpha.interface import AbstractMod
from rqalpha.core.events import EVENT

class LoggingDemoMod(AbstractMod):
    def __init__(self):
        self._log_prefix = None
        self._env = None
    
    def start_up(self, env, mod_config):
        """Initialize and register event listeners"""
        self._env = env
        self._log_prefix = mod_config.log_prefix
        
        # Subscribe to events
        env.event_bus.add_listener(EVENT.POST_BAR, self._on_bar)
        env.event_bus.add_listener(EVENT.TRADE, self._on_trade)
    
    def tear_down(self, code, exception=None):
        """Clean up on shutdown"""
        if exception:
            self._env.system_log.error(
                f"{self._log_prefix} System exited with exception: {exception}"
            )
        else:
            self._env.system_log.info(
                f"{self._log_prefix} Trading session completed successfully"
            )
    
    def _on_bar(self, event):
        """Called after each bar"""
        dt = self._env.calendar_dt
        self._env.system_log.info(
            f"{self._log_prefix} Bar processed at {dt}"
        )
    
    def _on_trade(self, event):
        """Called when trades execute"""
        trade = event.trade
        self._env.system_log.info(
            f"{self._log_prefix} Trade: {trade.order_book_id} "
            f"{trade.side} {trade.last_quantity}@{trade.last_price}"
        )
```

### Step 4: Configure and Enable Mod

**In `config.yml`:**

```yaml
mod:
  logging_demo:
    enabled: true
    lib: "rqalpha_mod_logging_demo"  # Path if not pip-installed
    log_prefix: "[CUSTOM_LOG]"
```

**Or via CLI:**

```bash
rqalpha run -f strategy.py --mod-config logging_demo.enabled=true \
    --mod-config logging_demo.log_prefix="[DEMO]"
```

**Sources:** [docs/source/development/data_source.rst:150-199](), [rqalpha/mod/utils.py]()

---

## Advanced Example: Injecting Custom APIs

Mods can extend the strategy API by injecting custom functions using the `@export_as_api` decorator.

### Custom API Mod Implementation

```mermaid
graph TB
    subgraph "Mod Initialization"
        ModInit[CustomAPIMod.__init__]
        InjectAPI[_inject_api method]
        
        ModInit -->|Calls| InjectAPI
    end
    
    subgraph "API Definition"
        ExportDeco["@export_as_api decorator"]
        EnforceDeco["@ExecutionContext.enforce_phase"]
        CustomFunc["Custom API Function"]
        
        ExportDeco -->|Wraps| CustomFunc
        EnforceDeco -->|Restricts execution phase| CustomFunc
    end
    
    subgraph "Strategy Usage"
        Strategy["Strategy Code"]
        APICall["get_custom_data()"]
        
        Strategy -->|Calls| APICall
        APICall -->|Resolves to| CustomFunc
    end
    
    InjectAPI -->|Registers| ExportDeco
    
    style ModInit fill:#e1f5ff,stroke:#333,stroke-width:2px
    style CustomFunc fill:#bfb,stroke:#333,stroke-width:2px
```

**Example Implementation:**

```python
from rqalpha.interface import AbstractMod
from rqalpha.api import export_as_api
from rqalpha.core.execution_context import ExecutionContext
from rqalpha.const import EXECUTION_PHASE

class CustomAPIMod(AbstractMod):
    def __init__(self):
        self._data_cache = {}
        # IMPORTANT: Inject APIs in __init__, not start_up
        self._inject_api()
    
    def start_up(self, env, mod_config):
        self._env = env
        # Perform initialization that requires env
        self._load_custom_data(mod_config.data_path)
    
    def tear_down(self, code, exception=None):
        self._data_cache.clear()
    
    def _inject_api(self):
        """Define and inject custom API functions"""
        
        @export_as_api
        @ExecutionContext.enforce_phase(
            EXECUTION_PHASE.ON_INIT,
            EXECUTION_PHASE.BEFORE_TRADING,
            EXECUTION_PHASE.ON_BAR,
            EXECUTION_PHASE.AFTER_TRADING
        )
        def get_custom_indicator(order_book_id, indicator_name):
            """
            Get custom indicator value for instrument
            
            :param str order_book_id: Instrument identifier
            :param str indicator_name: Indicator name
            :return: float
            """
            key = f"{order_book_id}_{indicator_name}"
            return self._data_cache.get(key, 0.0)
        
        @export_as_api
        @ExecutionContext.enforce_phase(EXECUTION_PHASE.ON_INIT)
        def register_custom_indicator(order_book_id, indicator_name, value):
            """
            Register custom indicator value (only in init)
            """
            key = f"{order_book_id}_{indicator_name}"
            self._data_cache[key] = value
    
    def _load_custom_data(self, data_path):
        # Load data from external source
        pass
```

**Usage in Strategy:**

```python
def init(context):
    # Register custom data
    register_custom_indicator("000001.XSHE", "momentum", 0.85)
    
def handle_bar(context, bar_dict):
    # Access custom data
    momentum = get_custom_indicator("000001.XSHE", "momentum")
    if momentum > 0.8:
        order_shares("000001.XSHE", 1000)
```

**Key Points:**
- Call `_inject_api()` in `__init__`, not `start_up` (APIs must be registered before strategy loads)
- Use `@export_as_api` to make functions available in strategy scope
- Use `@ExecutionContext.enforce_phase` to restrict when API can be called
- Access `self` to maintain state across API calls

**Sources:** [docs/source/development/data_source.rst:150-247](), [rqalpha/api/__init__.py]()

---

## Advanced Example: Custom Validator

Validators perform pre-submission checks on orders. This example shows a mod that adds custom risk validation.

### Custom Validator Implementation

```python
from rqalpha.interface import AbstractMod, AbstractFrontendValidator
from rqalpha.const import INSTRUMENT_TYPE

class CustomRiskValidator(AbstractFrontendValidator):
    def __init__(self, max_order_value):
        self._max_order_value = max_order_value
    
    def validate_submission(self, order, account=None):
        """
        Validate order before submission
        
        :return: Error message string if invalid, None if valid
        """
        estimated_value = order.quantity * order.frozen_price
        
        if estimated_value > self._max_order_value:
            return (
                f"Order value {estimated_value:.2f} exceeds "
                f"maximum allowed {self._max_order_value:.2f}"
            )
        
        return None  # Valid
    
    def validate_cancellation(self, order, account=None):
        """
        Validate order cancellation
        
        :return: Error message string if invalid, None if valid
        """
        return None  # Always allow cancellation

class RiskControlMod(AbstractMod):
    def start_up(self, env, mod_config):
        # Create validator
        validator = CustomRiskValidator(
            max_order_value=mod_config.max_order_value
        )
        
        # Register validator for all stocks
        env.add_frontend_validator(validator, INSTRUMENT_TYPE.CS)
        
        env.system_log.info(
            f"Risk control enabled: max_order_value={mod_config.max_order_value}"
        )
    
    def tear_down(self, code, exception=None):
        pass
```

**Configuration:**

```yaml
mod:
  risk_control:
    enabled: true
    lib: "rqalpha_mod_risk_control"
    max_order_value: 100000
```

**Validator Execution Flow:**

```mermaid
sequenceDiagram
    participant Strategy
    participant API as Trading API
    participant Env as Environment
    participant Validator as CustomRiskValidator
    participant Broker

    Strategy->>API: order_shares("000001.XSHE", 1000)
    API->>API: Create Order object
    API->>Env: can_submit_order(order)
    
    Env->>Env: Get validators for instrument type
    
    loop For each validator
        Env->>Validator: validate_submission(order, account)
        Validator->>Validator: Check max_order_value
        alt Invalid
            Validator-->>Env: Return error message
            Env->>Env: order_creation_failed(reason)
            Env-->>Strategy: Publish ORDER_CREATION_REJECT event
        else Valid
            Validator-->>Env: Return None
        end
    end
    
    alt All validators passed
        Env->>Broker: submit_order(order)
    end
```

**Sources:** [rqalpha/interface.py:719-742](), [rqalpha/environment.py:122-158]()

---

## Advanced Example: Custom Data Source

Mods can replace the default data source to integrate custom or third-party data providers.

### Custom Data Source Structure

```python
from rqalpha.interface import AbstractMod, AbstractDataSource
from rqalpha.data.base_data_source import BaseDataSource

class CustomDataSource(BaseDataSource):
    """
    Custom data source inheriting from BaseDataSource
    Override only the methods you need to customize
    """
    
    def __init__(self, path, custom_api_client):
        super(CustomDataSource, self).__init__(path)
        self._api_client = custom_api_client
    
    def get_bar(self, instrument, dt, frequency):
        """
        Override bar data retrieval
        
        :param instrument: Instrument object
        :param dt: datetime
        :param frequency: '1d' or '1m'
        :return: numpy record or None
        """
        if frequency == '1d':
            # Fetch from custom API
            data = self._api_client.get_daily_bar(
                instrument.order_book_id, dt
            )
            return self._convert_to_bar_record(data)
        else:
            # Fall back to default implementation
            return super(CustomDataSource, self).get_bar(
                instrument, dt, frequency
            )
    
    def history_bars(self, instrument, bar_count, frequency, 
                     fields, dt, skip_suspended=True, 
                     include_now=False, adjust_type='pre', 
                     adjust_orig=None):
        """
        Override historical data retrieval
        """
        # Custom implementation using _api_client
        data = self._api_client.get_history(
            instrument.order_book_id, 
            bar_count, 
            dt
        )
        return self._convert_to_bar_array(data, fields)
    
    def _convert_to_bar_record(self, data):
        """Helper to convert API data to expected format"""
        import numpy as np
        # Convert dict to numpy record with expected dtype
        # ...
        pass

class CustomDataMod(AbstractMod):
    def __init__(self):
        self._api_client = None
    
    def start_up(self, env, mod_config):
        from custom_api import APIClient
        
        # Initialize custom API client
        self._api_client = APIClient(
            api_key=mod_config.api_key,
            endpoint=mod_config.endpoint
        )
        
        # Create custom data source
        custom_data_source = CustomDataSource(
            path=env.config.base.data_bundle_path,
            custom_api_client=self._api_client
        )
        
        # Replace default data source
        env.set_data_source(custom_data_source)
        
        env.system_log.info("Custom data source enabled")
    
    def tear_down(self, code, exception=None):
        if self._api_client:
            self._api_client.close()
```

**Data Source Extension Points:**

```mermaid
graph TB
    subgraph "BaseDataSource (Default)"
        Base[BaseDataSource]
        Base --> GetBar[get_bar]
        Base --> HistBars[history_bars]
        Base --> GetDiv[get_dividend]
        Base --> GetSplit[get_split]
        Base --> GetInst[get_instruments]
    end
    
    subgraph "CustomDataSource (Override)"
        Custom[CustomDataSource extends BaseDataSource]
        Custom --> CustomBar["get_bar<br/>(Custom Implementation)"]
        Custom --> CustomHist["history_bars<br/>(Custom Implementation)"]
        Custom --> InheritDiv["get_dividend<br/>(Inherited)"]
        Custom --> InheritSplit["get_split<br/>(Inherited)"]
        Custom --> InheritInst["get_instruments<br/>(Inherited)"]
    end
    
    subgraph "External Data"
        API[Custom API Client]
        DB[Database]
        Files[CSV Files]
    end
    
    CustomBar --> API
    CustomHist --> DB
    
    subgraph "Environment Integration"
        Env[Environment]
        DataProxy[DataProxy]
    end
    
    Custom -->|set_data_source| Env
    Env --> DataProxy
    
    style Custom fill:#e1f5ff,stroke:#333,stroke-width:2px
    style API fill:#bfb,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/data/base_data_source.py](), [rqalpha/interface.py:286-585](), [docs/source/development/data_source.rst:256-399]()

---

## Configuration and Management

### Configuration via config.yml

Mods are configured in the `mod` section of `config.yml`:

```yaml
mod:
  # System mod (built-in)
  sys_accounts:
    enabled: true
    # ... mod-specific config
  
  # Custom mod (installed via pip)
  my_custom_mod:
    enabled: true
    # lib parameter not needed if installed as package
    custom_param: "value"
  
  # Custom mod (local development)
  my_local_mod:
    enabled: true
    lib: "/path/to/rqalpha_mod_my_local_mod"
    custom_param: "value"
```

### Configuration via CLI

```bash
# Enable/disable mods
rqalpha run -f strategy.py \
    --mod-config my_custom_mod.enabled=true \
    --mod-config my_custom_mod.custom_param="value"

# List installed mods
rqalpha mod list

# Enable a mod (updates config.yml)
rqalpha mod enable my_custom_mod

# Disable a mod (updates config.yml)
rqalpha mod disable my_custom_mod
```

### Configuration Precedence

```mermaid
graph LR
    Default["Default Config<br/>(in mod __config__)"] --> User["User Config<br/>(~/.rqalpha/config.yml)"]
    User --> Project["Project Config<br/>(./config.yml)"]
    Project --> CLI["CLI Arguments<br/>(--mod-config)"]
    CLI --> Final["Final Configuration"]
    
    style Default fill:#f9f9f9,stroke:#333
    style CLI fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Final fill:#bfb,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/utils/config.py:1-279](), [rqalpha/mod/utils.py]()

---

## Mod Lifecycle and Execution Order

### Complete Mod Lifecycle

```mermaid
graph TB
    subgraph "System Initialization"
        Start[main.run called]
        CreateEnv[Create Environment]
        CreateHandler[Create ModHandler]
        SetEnv[ModHandler.set_env]
    end
    
    subgraph "Mod Loading Phase"
        ReadConfig[Read config.yml]
        LoadMods[For each enabled mod]
        ImportMod[Import mod module]
        CallLoad[Call load_mod function]
        GetInstance[Get mod instance]
    end
    
    subgraph "Mod Startup Phase"
        CallStartup[Call mod.start_up]
        RegisterComponents[Mod registers components]
        InjectAPIs[Mod injects APIs]
        SubscribeEvents[Mod subscribes to events]
    end
    
    subgraph "Strategy Execution"
        LoadStrategy[Load strategy code]
        RunStrategy[Execute strategy]
        EventLoop[Event loop runs]
    end
    
    subgraph "Mod Teardown Phase"
        Shutdown[System shutdown triggered]
        CallTeardown[For each mod in reverse order]
        ModCleanup[Call mod.tear_down]
        GenerateReports[Mods generate reports]
        ReleaseResources[Release resources]
    end
    
    Start --> CreateEnv
    CreateEnv --> CreateHandler
    CreateHandler --> SetEnv
    SetEnv --> ReadConfig
    
    ReadConfig --> LoadMods
    LoadMods --> ImportMod
    ImportMod --> CallLoad
    CallLoad --> GetInstance
    
    GetInstance --> CallStartup
    CallStartup --> RegisterComponents
    RegisterComponents --> InjectAPIs
    InjectAPIs --> SubscribeEvents
    
    SubscribeEvents --> LoadStrategy
    LoadStrategy --> RunStrategy
    RunStrategy --> EventLoop
    
    EventLoop --> Shutdown
    Shutdown --> CallTeardown
    CallTeardown --> ModCleanup
    ModCleanup --> GenerateReports
    GenerateReports --> ReleaseResources
    
    style CallStartup fill:#e1f5ff,stroke:#333,stroke-width:2px
    style RegisterComponents fill:#bfb,stroke:#333,stroke-width:2px
    style CallTeardown fill:#fbb,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/main.py:133-252](), [rqalpha/mod/__init__.py]()

---

## Best Practices

### 1. API Injection Timing

- **DO**: Inject APIs in `__init__` method
- **DON'T**: Inject APIs in `start_up` (too late, strategy already loading)

```python
# CORRECT
class MyMod(AbstractMod):
    def __init__(self):
        self._inject_api()  # ✓ Called early enough
    
    def _inject_api(self):
        @export_as_api
        def my_function():
            pass

# WRONG
class MyMod(AbstractMod):
    def start_up(self, env, mod_config):
        self._inject_api()  # ✗ Too late
```

### 2. Execution Phase Restrictions

Use `@ExecutionContext.enforce_phase` to prevent APIs from being called at inappropriate times:

```python
@export_as_api
@ExecutionContext.enforce_phase(
    EXECUTION_PHASE.ON_INIT,      # Allow in init()
    EXECUTION_PHASE.BEFORE_TRADING,  # Allow in before_trading()
    EXECUTION_PHASE.ON_BAR         # Allow in handle_bar()
)
def safe_api_call():
    pass
```

### 3. Error Handling

Implement robust error handling in both `start_up` and `tear_down`:

```python
def start_up(self, env, mod_config):
    try:
        self._initialize_resources(mod_config)
    except Exception as e:
        env.system_log.error(f"Failed to initialize mod: {e}")
        raise

def tear_down(self, code, exception=None):
    try:
        self._cleanup_resources()
    except Exception as e:
        # Log but don't re-raise during teardown
        if hasattr(self, '_env'):
            self._env.system_log.warning(f"Cleanup error: {e}")
```

### 4. Resource Management

Clean up resources properly in `tear_down`:

```python
def tear_down(self, code, exception=None):
    # Close database connections
    if hasattr(self, '_db_connection') and self._db_connection:
        self._db_connection.close()
    
    # Clear caches
    if hasattr(self, '_cache'):
        self._cache.clear()
    
    # Stop background threads
    if hasattr(self, '_worker_thread'):
        self._worker_thread.stop()
        self._worker_thread.join()
```

### 5. Configuration Validation

Validate configuration in `start_up`:

```python
def start_up(self, env, mod_config):
    required_fields = ['api_key', 'endpoint']
    for field in required_fields:
        if not hasattr(mod_config, field):
            raise ValueError(f"Required config field missing: {field}")
    
    if mod_config.max_value <= 0:
        raise ValueError("max_value must be positive")
```

**Sources:** [docs/source/development/data_source.rst:150-247](), [rqalpha/examples/extend_api/]()

---

## Complete Example: Multi-Feature Mod

This comprehensive example demonstrates a mod that combines multiple extension points:

```python
"""
rqalpha_mod_comprehensive_demo
Demonstrates broker, validator, API injection, and analytics
"""
from rqalpha.interface import (
    AbstractMod, AbstractBroker, AbstractFrontendValidator
)
from rqalpha.api import export_as_api
from rqalpha.core.execution_context import ExecutionContext
from rqalpha.const import EXECUTION_PHASE, SIDE, ORDER_STATUS
from rqalpha.core.events import EVENT

__config__ = {
    "enabled": False,
    "enable_custom_broker": False,
    "enable_risk_check": True,
    "max_position_pct": 0.3,
    "analytics_output": "analytics.csv"
}

class CustomBroker(AbstractBroker):
    """Example custom broker with special order routing"""
    
    def __init__(self, env, original_broker):
        self._env = env
        self._original_broker = original_broker
    
    def submit_order(self, order):
        # Add custom pre-processing
        self._env.system_log.info(f"Custom routing for {order.order_book_id}")
        # Delegate to original broker
        return self._original_broker.submit_order(order)
    
    def cancel_order(self, order):
        return self._original_broker.cancel_order(order)
    
    def get_open_orders(self, order_book_id=None):
        return self._original_broker.get_open_orders(order_book_id)

class PositionLimitValidator(AbstractFrontendValidator):
    """Validates that position doesn't exceed max percentage"""
    
    def __init__(self, env, max_position_pct):
        self._env = env
        self._max_position_pct = max_position_pct
    
    def validate_submission(self, order, account=None):
        if account and order.side == SIDE.BUY:
            portfolio_value = self._env.portfolio.total_value
            current_position_value = 0
            
            if order.order_book_id in account.positions:
                pos = account.positions[order.order_book_id]
                current_position_value = pos.market_value
            
            estimated_new_value = (
                current_position_value + 
                order.quantity * order.frozen_price
            )
            position_pct = estimated_new_value / portfolio_value
            
            if position_pct > self._max_position_pct:
                return (
                    f"Position would be {position_pct:.1%} of portfolio, "
                    f"exceeds limit of {self._max_position_pct:.1%}"
                )
        return None
    
    def validate_cancellation(self, order, account=None):
        return None

class ComprehensiveDemoMod(AbstractMod):
    def __init__(self):
        self._analytics_data = []
        self._inject_api()
    
    def start_up(self, env, mod_config):
        self._env = env
        self._mod_config = mod_config
        
        # 1. Replace broker if enabled
        if mod_config.enable_custom_broker:
            original_broker = env.broker
            custom_broker = CustomBroker(env, original_broker)
            env.set_broker(custom_broker)
            env.system_log.info("Custom broker enabled")
        
        # 2. Add risk validator if enabled
        if mod_config.enable_risk_check:
            validator = PositionLimitValidator(
                env, mod_config.max_position_pct
            )
            env.add_frontend_validator(validator)
            env.system_log.info(
                f"Position limit validator enabled: "
                f"{mod_config.max_position_pct:.1%}"
            )
        
        # 3. Subscribe to events for analytics
        env.event_bus.add_listener(EVENT.TRADE, self._on_trade)
        env.event_bus.add_listener(EVENT.POST_SETTLEMENT, self._on_settlement)
    
    def tear_down(self, code, exception=None):
        # Write analytics to file
        if self._analytics_data:
            self._write_analytics(self._mod_config.analytics_output)
            self._env.system_log.info(
                f"Analytics written to {self._mod_config.analytics_output}"
            )
    
    def _inject_api(self):
        """Inject custom analytics APIs"""
        
        @export_as_api
        @ExecutionContext.enforce_phase(
            EXECUTION_PHASE.ON_BAR,
            EXECUTION_PHASE.AFTER_TRADING
        )
        def get_portfolio_concentration():
            """Get Herfindahl index of portfolio concentration"""
            env = self._env
            portfolio = env.portfolio
            total_value = portfolio.total_value
            
            if total_value == 0:
                return 0.0
            
            concentration = sum(
                (pos.market_value / total_value) ** 2
                for account in portfolio.accounts.values()
                for pos in account.positions.values()
                if pos.quantity > 0
            )
            return concentration
        
        @export_as_api
        @ExecutionContext.enforce_phase(EXECUTION_PHASE.ON_BAR)
        def get_custom_metric(metric_name):
            """Get custom recorded metric"""
            for record in self._analytics_data:
                if record['metric'] == metric_name:
                    return record['value']
            return None
    
    def _on_trade(self, event):
        """Record trade analytics"""
        trade = event.trade
        self._analytics_data.append({
            'datetime': self._env.trading_dt,
            'type': 'trade',
            'metric': 'trade_value',
            'value': trade.last_quantity * trade.last_price
        })
    
    def _on_settlement(self, event):
        """Record daily settlement analytics"""
        portfolio = self._env.portfolio
        self._analytics_data.append({
            'datetime': self._env.trading_dt,
            'type': 'settlement',
            'metric': 'portfolio_value',
            'value': portfolio.total_value
        })
    
    def _write_analytics(self, output_path):
        """Write analytics to CSV"""
        import pandas as pd
        df = pd.DataFrame(self._analytics_data)
        df.to_csv(output_path, index=False)

def load_mod():
    return ComprehensiveDemoMod()
```

**Usage in Strategy:**

```python
def init(context):
    logger.info("Strategy initialized")

def handle_bar(context, bar_dict):
    # Use custom API
    concentration = get_portfolio_concentration()
    
    if concentration < 0.25:  # Portfolio not too concentrated
        order_target_percent("000001.XSHE", 0.2)
    
    logger.info(f"Portfolio concentration: {concentration:.2f}")
```

**Configuration:**

```yaml
mod:
  comprehensive_demo:
    enabled: true
    lib: "rqalpha_mod_comprehensive_demo"
    enable_custom_broker: true
    enable_risk_check: true
    max_position_pct: 0.3
    analytics_output: "./output/analytics.csv"
```

**Sources:** [rqalpha/mod/rqalpha_mod_sys_accounts/](), [rqalpha/mod/rqalpha_mod_sys_risk/](), [rqalpha/mod/rqalpha_mod_sys_analyser/]()

---

# Page: Constants & Enumerations

# Constants & Enumerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rqalpha/const.py](rqalpha/const.py)
- [rqalpha/utils/__init__.py](rqalpha/utils/__init__.py)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)

</details>



## Overview

This page documents the constants and enumerations defined in [rqalpha/const.py]() that serve as standardized identifiers throughout RQAlpha. All enumerations inherit from `CustomEnum`, which extends Python's `Enum` with bidirectional lookup and string compatibility.

These constants are used for:
- Order and position state representation (`ORDER_STATUS`, `POSITION_EFFECT`)
- Instrument and account classification (`INSTRUMENT_TYPE`, `DEFAULT_ACCOUNT_TYPE`)
- Execution flow control (`EXECUTION_PHASE`, `RUN_TYPE`)
- Argument validation in trading APIs (see [rqalpha/utils/arg_checker.py]())

For trading API usage, see page 5. For account types, see page 7.

## CustomEnum Implementation

RQAlpha implements `CustomEnum` in [rqalpha/const.py:37-41]() to extend Python's standard `Enum` with bidirectional lookup and string compatibility.

```mermaid
classDiagram
    class EnumMeta {
        <<Python builtin>>
    }
    class Enum {
        <<Python builtin>>
    }
    class str {
        <<Python builtin>>
    }
    class CustomEnumMeta {
        +__new__(metacls, cls, bases, classdict)
        +__contains__(cls, member)
        +__getitem__(self, item)
        +_member_reverse_map: dict
    }
    class CustomEnum {
        +__repr__()
    }
    class ORDER_STATUS {
        +PENDING_NEW
        +ACTIVE
        +FILLED
        +REJECTED
        +PENDING_CANCEL
        +CANCELLED
    }
    
    EnumMeta <|-- CustomEnumMeta
    Enum <|-- CustomEnum
    str <|-- CustomEnum
    CustomEnumMeta -- CustomEnum : metaclass
    CustomEnum <|-- ORDER_STATUS : example
```

**CustomEnum Class Hierarchy and Example Usage**

Sources: [rqalpha/const.py:18-41](), [rqalpha/const.py:106-112]()

### CustomEnumMeta Metaclass

Defined in [rqalpha/const.py:21-34](). Creates `_member_reverse_map` dictionary for value-to-member lookups:

```python
# __new__ method builds reverse map
enum_class._member_reverse_map = {v.value: v for v in enum_class.__members__.values()}
```

Key behaviors:
- `__contains__`: Checks both `__members__` (name lookup) and `_member_reverse_map` (value lookup)
- `__getitem__`: Falls back to `_member_reverse_map` if name lookup fails

This enables:
```python
ORDER_STATUS.FILLED                    # Access by name
ORDER_STATUS["FILLED"]                 # Same as above
"FILLED" in ORDER_STATUS               # True (name lookup)
```

### CustomEnum Base Class

Defined in [rqalpha/const.py:37-41](). Inherits from `str` and `Enum`:

```python
class CustomEnum(str, Enum, metaclass=CustomEnumMeta):
    def __repr__(self):
        return "%s.%s" % (self.__class__.__name__, self._name_)
```

The `str` inheritance allows enum values to be used directly in string contexts without explicit conversion.

Sources: [rqalpha/const.py:37-41]()

## Enumeration Categories

All enumerations are defined in [rqalpha/const.py](). They are organized into three categories:

```mermaid
graph TB
    subgraph SystemFlow["System Flow Control"]
        EXECUTION_PHASE["EXECUTION_PHASE<br/>(lines 44-53)"]
        RUN_TYPE["RUN_TYPE<br/>(lines 57-64)"]
        PERSIST_MODE["PERSIST_MODE<br/>(lines 165-168)"]
        EXIT_CODE["EXIT_CODE<br/>(lines 178-181)"]
        EXC_TYPE["EXC_TYPE<br/>(lines 140-143)"]
    end
    
    subgraph TradingElements["Trading & Order Management"]
        ORDER_TYPE["ORDER_TYPE<br/>(lines 94-97)"]
        ORDER_STATUS["ORDER_STATUS<br/>(lines 106-112)"]
        SIDE["SIDE<br/>(lines 116-122)"]
        POSITION_EFFECT["POSITION_EFFECT<br/>(lines 125-130)"]
        POSITION_DIRECTION["POSITION_DIRECTION<br/>(lines 134-136)"]
        MATCHING_TYPE["MATCHING_TYPE<br/>(lines 83-90)"]
        COMMISSION_TYPE["COMMISSION_TYPE<br/>(lines 172-174)"]
        ALGO["ALGO<br/>(lines 100-102)"]
    end
    
    subgraph MarketStructure["Market & Instrument Types"]
        DEFAULT_ACCOUNT_TYPE["DEFAULT_ACCOUNT_TYPE<br/>(lines 68-79)"]
        INSTRUMENT_TYPE["INSTRUMENT_TYPE<br/>(lines 147-161)"]
        EXCHANGE["EXCHANGE<br/>(lines 197-206)"]
        TRADING_CALENDAR_TYPE["TRADING_CALENDAR_TYPE<br/>(lines 210-214)"]
        MARKET["MARKET<br/>(lines 219-221)"]
        HEDGE_TYPE["HEDGE_TYPE<br/>(lines 185-188)"]
    end
```

**Enumeration Categories with Source Line Numbers**

Sources: [rqalpha/const.py:44-221]()

## System Flow Control Enumerations

### EXECUTION_PHASE

Defined in [rqalpha/const.py:44-53](). Tracks the current execution phase of the strategy lifecycle:

| Value | String Representation | Usage Context |
|-------|----------------------|---------------|
| `GLOBAL` | "[全局]" | Global execution context |
| `ON_INIT` | "[程序初始化]" | During `init(context)` callback |
| `BEFORE_TRADING` | "[日内交易前]" | During `before_trading(context)` callback |
| `OPEN_AUCTION` | "[集合竞价]" | Open auction period |
| `ON_BAR` | "[盘中 handle_bar 函数]" | During `handle_bar(context, bar_dict)` callback |
| `ON_TICK` | "[盘中 handle_tick 函数]" | During `handle_tick(context, tick)` callback |
| `AFTER_TRADING` | "[日内交易后]" | During `after_trading(context)` callback |
| `FINALIZED` | "[程序结束]" | Strategy teardown phase |
| `SCHEDULED` | "[scheduler函数内]" | During scheduled function execution |

Used by Environment to track execution state and validate API calls at appropriate times.

Sources: [rqalpha/const.py:44-53]()

### RUN_TYPE

Defined in [rqalpha/const.py:57-64](). Specifies the operation mode:

| Value | Purpose |
|-------|---------|
| `BACKTEST` | Historical data simulation |
| `PAPER_TRADING` | Simulated trading with real-time data |
| `LIVE_TRADING` | Live trading with real broker |

Note: Line 58 includes a TODO comment suggesting this may be deprecated in favor of mod-based mode control.

Sources: [rqalpha/const.py:57-64]()

### DEFAULT_ACCOUNT_TYPE

Defined in [rqalpha/const.py:68-79](). Specifies standard account types:

| Value | Trading Instruments | Notes |
|-------|-------------------|-------|
| `STOCK` | Stocks, ETFs, LOFs, Funds | Unified account for XSHE/XSHG exchanges |
| `FUTURE` | Futures contracts | Chinese futures markets |
| `BOND` | Bonds, repos, convertibles | Bond trading account |

Comment in [rqalpha/const.py:70-72]() notes these represent Chinese trading accounts and do not distinguish between exchanges (e.g., XSHE vs XSHG both use STOCK account type).

Used by `account_type_str2enum()` in [rqalpha/utils/__init__.py:130-131]() for string conversion.

Sources: [rqalpha/const.py:68-79](), [rqalpha/utils/__init__.py:130-131]()

## Trading & Order Management Enumerations

### ORDER_TYPE

Defined in [rqalpha/const.py:94-97](). Specifies order execution type:

| Value | Usage |
|-------|-------|
| `MARKET` | Execute at market price immediately |
| `LIMIT` | Execute at specified limit price or better |
| `ALGO` | Execute using algorithmic strategy (TWAP/VWAP) |

Sources: [rqalpha/const.py:94-97]()

### ALGO

Defined in [rqalpha/const.py:100-102](). Specifies algorithmic order execution strategy:

| Value | Algorithm |
|-------|-----------|
| `TWAP` | Time-Weighted Average Price |
| `VWAP` | Volume-Weighted Average Price |

Used when `ORDER_TYPE.ALGO` is specified.

Sources: [rqalpha/const.py:100-102]()

### ORDER_STATUS

Defined in [rqalpha/const.py:106-112](). Tracks order lifecycle state:

| Value | State Description | Transitions From |
|-------|------------------|------------------|
| `PENDING_NEW` | Awaiting broker submission | (initial state) |
| `ACTIVE` | Accepted by broker, partially filled or unfilled | `PENDING_NEW` |
| `FILLED` | Completely filled | `ACTIVE` |
| `REJECTED` | Rejected by broker or validation | `PENDING_NEW` |
| `PENDING_CANCEL` | Cancellation request submitted | `ACTIVE` |
| `CANCELLED` | Successfully cancelled | `PENDING_CANCEL` |

Updated by SimulationBroker in order processing pipeline (see page 8.1).

Sources: [rqalpha/const.py:106-112]()

### SIDE

Defined in [rqalpha/const.py:116-122](). Specifies order direction:

| Value | Usage |
|-------|-------|
| `BUY` | Buy order for stocks/futures |
| `SELL` | Sell order for stocks/futures |
| `FINANCING` | Repo financing (正回购) |
| `MARGIN` | Reverse repo (逆回购) |
| `CONVERT_STOCK` | Convertible bond to stock conversion |

Used in conjunction with `POSITION_EFFECT` to determine `POSITION_DIRECTION` via `get_position_direction()` in [rqalpha/utils/__init__.py:196-206]().

Sources: [rqalpha/const.py:116-122](), [rqalpha/utils/__init__.py:196-206]()

### POSITION_EFFECT

Defined in [rqalpha/const.py:125-130](). Specifies how order affects positions (primarily for futures):

| Value | Effect |
|-------|--------|
| `OPEN` | Open new position |
| `CLOSE` | Close existing position (any) |
| `CLOSE_TODAY` | Close position opened today |
| `EXERCISE` | Exercise option position |
| `MATCH` | Match/offset existing positions |

Critical for futures trading where positions have direction. Used by smart order routing logic (see page 5.2).

Sources: [rqalpha/const.py:125-130]()

### POSITION_DIRECTION

Defined in [rqalpha/const.py:134-136](). Specifies position direction:

| Value | Direction |
|-------|-----------|
| `LONG` | Long position (buy to open, sell to close) |
| `SHORT` | Short position (sell to open, buy to close) |

Calculated by `get_position_direction(side, position_effect)` in [rqalpha/utils/__init__.py:196-206]():
- `BUY` + `OPEN` → `LONG`
- `SELL` + `OPEN` → `SHORT`
- `SELL` + `CLOSE` → `LONG`
- `BUY` + `CLOSE` → `SHORT`
- `None` position_effect → `LONG` (stocks default)

Sources: [rqalpha/const.py:134-136](), [rqalpha/utils/__init__.py:196-206]()

### MATCHING_TYPE

Defined in [rqalpha/const.py:83-90](). Configures order matching strategy in simulation:

| Value | Matching Logic | Use Case |
|-------|---------------|----------|
| `CURRENT_BAR_CLOSE` | Match at current bar close price | Default bar matching |
| `VWAP` | Match at volume-weighted average price | Reduce price impact |
| `COUNTERPARTY_OFFER` | Match at bid (sell) / ask (buy) | Conservative fill |
| `NEXT_BAR_OPEN` | Match at next bar open price | Avoid look-ahead bias |
| `NEXT_TICK_LAST` | Match at next tick's last price | Tick-level simulation |
| `NEXT_TICK_BEST_OWN` | Match at next tick's best own price | Best possible fill |
| `NEXT_TICK_BEST_COUNTERPARTY` | Match at next tick's best counterparty price | Immediate execution simulation |

Used by matcher implementations in sys_simulation mod (see page 8.2).

Sources: [rqalpha/const.py:83-90]()

### COMMISSION_TYPE

Defined in [rqalpha/const.py:172-174](). Specifies commission calculation method:

| Value | Calculation Basis |
|-------|------------------|
| `BY_MONEY` | Percentage of transaction value |
| `BY_VOLUME` | Fixed amount per share/contract |

Used by transaction cost deciders in sys_transaction_cost mod (see page 10.1).

Sources: [rqalpha/const.py:172-174]()

## Market & Instrument Type Enumerations

### INSTRUMENT_TYPE

Defined in [rqalpha/const.py:147-161](). Classifies financial instruments:

| Value | Instrument Type | Account Type |
|-------|----------------|--------------|
| `CS` | Common Stock | `STOCK` |
| `ETF` | Exchange-Traded Fund | `STOCK` |
| `LOF` | Listed Open-Ended Fund | `STOCK` |
| `INDX` | Index | `STOCK` |
| `PUBLIC_FUND` | Public Fund | `STOCK` |
| `REITs` | Real Estate Investment Trusts | `STOCK` |
| `FUTURE` | Futures Contract | `FUTURE` |
| `FutureArbitrage` | Futures Arbitrage Combination | `FUTURE` |
| `OPTION` | Options Contract | (varies) |
| `BOND` | Bond | `BOND` |
| `CONVERTIBLE` | Convertible Bond | `BOND` |
| `REPO` | Repurchase Agreement | `BOND` |
| `FUND` | Fund | (generic) |
| `SPOT` | Spot Commodity | (varies) |

The constant `INST_TYPE_IN_STOCK_ACCOUNT` in [rqalpha/utils/__init__.py:134-141]() lists types valid for stock accounts:
```python
INST_TYPE_IN_STOCK_ACCOUNT = [
    INSTRUMENT_TYPE.CS,
    INSTRUMENT_TYPE.ETF,
    INSTRUMENT_TYPE.LOF,
    INSTRUMENT_TYPE.INDX,
    INSTRUMENT_TYPE.PUBLIC_FUND,
    INSTRUMENT_TYPE.REITs
]
```

Used extensively by ArgumentChecker validation methods in [rqalpha/utils/arg_checker.py]() (e.g., `is_valid_instrument()`, `is_valid_stock()`, `is_valid_future()`).

Sources: [rqalpha/const.py:147-161](), [rqalpha/utils/__init__.py:134-141](), [rqalpha/utils/arg_checker.py:86-130]()

### EXCHANGE

Defined in [rqalpha/const.py:197-206](). Identifies trading exchanges:

| Value | Exchange Name | Market Type |
|-------|--------------|-------------|
| `XSHE` | Shenzhen Stock Exchange | Stocks |
| `XSHG` | Shanghai Stock Exchange | Stocks |
| `BJSE` | Beijing Stock Exchange | Stocks |
| `SHFE` | Shanghai Futures Exchange | Futures |
| `INE` | Shanghai International Energy Exchange | Futures |
| `DCE` | Dalian Commodity Exchange | Futures |
| `CZCE` | Zhengzhou Commodity Exchange | Futures |
| `CFFEX` | China Financial Futures Exchange | Financial Futures |
| `SGEX` | Singapore Exchange | International |

Stored in Instrument model's `exchange` field (see page 7.3).

Sources: [rqalpha/const.py:197-206]()

### TRADING_CALENDAR_TYPE

Defined in [rqalpha/const.py:210-217](). Specifies trading calendar types for different markets:

| Value | Calendar Type | Usage |
|-------|--------------|-------|
| `CN_STOCK` | Mainland China stocks | XSHE, XSHG, BJSE |
| `HK_STOCK` | Hong Kong stocks | HKEX |
| `SOUTHBOUND` | Southbound Stock Connect | Shanghai/Shenzhen-HK Connect |
| `INTER_BANK` | Interbank market | Bond repos |
| `EXCHANGE` | Alias for `CN_STOCK` | Backward compatibility (line 217) |

Used by ExchangeTradingCalendarStore and TradingDatesMixin (see page 6.3).

Sources: [rqalpha/const.py:210-217]()

### MARKET

Defined in [rqalpha/const.py:219-221](). Specifies market regions:

| Value | Market |
|-------|--------|
| `CN` | Mainland China |
| `HK` | Hong Kong |

Sources: [rqalpha/const.py:219-221]()

### HEDGE_TYPE

Defined in [rqalpha/const.py:185-188](). Specifies futures position purpose:

| Value | Chinese | Purpose |
|-------|---------|---------|
| `HEDGE` | "hedge" | Hedging existing positions |
| `SPECULATION` | "speculation" | Speculative trading |
| `ARBITRAGE` | "arbitrage" | Arbitrage trading |

Used in futures trading to declare position intent for regulatory reporting.

Sources: [rqalpha/const.py:185-188]()

## Additional Enumerations and Constants

### EXC_TYPE

Defined in [rqalpha/const.py:140-143](). Classifies exception origin:

| Value | Origin |
|-------|--------|
| `USER_EXC` | User strategy code |
| `SYSTEM_EXC` | RQAlpha system code |
| `NOTSET` | Not yet classified |

Set by `create_custom_exception()` in [rqalpha/utils/__init__.py:97-127]() based on traceback analysis.

Sources: [rqalpha/const.py:140-143](), [rqalpha/utils/__init__.py:97-127]()

### EXIT_CODE

Defined in [rqalpha/const.py:178-181](). Specifies system exit status:

| Value | Meaning |
|-------|---------|
| `EXIT_SUCCESS` | Normal completion |
| `EXIT_USER_ERROR` | User strategy error |
| `EXIT_INTERNAL_ERROR` | System error |

Used by main.run() to determine process exit code.

Sources: [rqalpha/const.py:178-181]()

### PERSIST_MODE

Defined in [rqalpha/const.py:165-168](). Controls state persistence timing:

| Value | Persistence Strategy |
|-------|---------------------|
| `ON_CRASH` | Save state only on abnormal termination |
| `REAL_TIME` | Continuously save state during execution |
| `ON_NORMAL_EXIT` | Save state only on normal completion |

Configures when portfolio/position state is written to disk.

Sources: [rqalpha/const.py:165-168]()

### DAYS_CNT

Defined in [rqalpha/const.py:192-194](). Day count constants for calculations:

| Constant | Value | Usage |
|----------|-------|-------|
| `DAYS_A_YEAR` | 365 | Calendar days per year |
| `TRADING_DAYS_A_YEAR` | 252 | Trading days per year in China markets |

Used for annualization in risk metric calculations (see page 9.1).

Sources: [rqalpha/const.py:192-194]()

## Usage of Constants in the System

```mermaid
sequenceDiagram
    participant "Strategy" as S
    participant "Trading API" as API
    participant "Order" as O
    participant "Position" as P
    participant "Broker" as B
    
    S->>API: place_order(side=SIDE.BUY)
    API->>O: create_order(...)
    Note over O: order.side = SIDE.BUY
    Note over O: order.status = ORDER_STATUS.PENDING_NEW
    O->>B: submit_order(order)
    B->>O: update_order_status(ORDER_STATUS.ACTIVE)
    B->>O: update_order_status(ORDER_STATUS.FILLED)
    B->>P: apply_trade(...)
    Note over P: position.direction = get_position_direction(side, position_effect)
```

**Diagram: Enumerations in Order Flow**

Sources: [rqalpha/utils/__init__.py:130-205]()

Constants and enumerations are used extensively throughout the RQAlpha system to represent states, types, and configuration settings. Here are some examples of their usage:

1. **Account Type Conversion**: The utility function `account_type_str2enum` converts string account types to the corresponding enumeration value.

   ```python
   def account_type_str2enum(type_str):
       return DEFAULT_ACCOUNT_TYPE[type_str]
   ```

   Sources: [rqalpha/utils/__init__.py:130-131]()

2. **Position Direction Determination**: The `get_position_direction` function determines the position direction based on the order side and position effect.

   ```python
   def get_position_direction(side, position_effect):
       # Determine position direction based on side and position_effect
       # ...
       return POSITION_DIRECTION.LONG or POSITION_DIRECTION.SHORT
   ```

   Sources: [rqalpha/utils/__init__.py:195-205]()

3. **Instrument Type Lists**: The system defines lists of instrument types for specific account types.

   ```python
   INST_TYPE_IN_STOCK_ACCOUNT = [
       INSTRUMENT_TYPE.CS,
       INSTRUMENT_TYPE.ETF,
       INSTRUMENT_TYPE.LOF,
       INSTRUMENT_TYPE.INDX,
       INSTRUMENT_TYPE.PUBLIC_FUND
   ]
   ```

   Sources: [rqalpha/utils/__init__.py:134-140]()

4. **Exception Handling**: The `create_custom_exception` function sets the error type based on where the exception occurred.

   ```python
   if filename == strategy_filename:
       error.error_type = EXC_TYPE.USER_EXC
   ```

   Sources: [rqalpha/utils/__init__.py:97-127]()

## Best Practices for Using Constants

1. **Use Enum Values Directly**: Always use the enumeration values directly rather than their string representations to benefit from compiler/linter checks.

   ```python
   # Correct
   order.side = SIDE.BUY
   
   # Not recommended
   order.side = "BUY"
   ```

2. **Membership Testing**: Use the `in` operator to check if a value is a valid enum member.

   ```python
   if side in SIDE:
       # Valid side
       pass
   ```

3. **Default Values**: Provide default values when declaring parameters that use enumerations.

   ```python
   def some_function(side=SIDE.BUY, order_type=ORDER_TYPE.LIMIT):
       # Function body
       pass
   ```

## Conclusion

Constants and enumerations in RQAlpha provide a standardized way to represent the various states, types, and configurations within the trading system. Understanding these values is essential for both using the system effectively and extending it with custom functionality.

The custom enumeration implementation extends Python's standard enumerations with additional features, making them more flexible and easier to use in a trading system context.

---

# Page: Testing & Development

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)
- [setup.py](setup.py)

</details>



This document covers the testing infrastructure, CI/CD pipeline, argument validation system, and development practices for the RQAlpha codebase. It includes information on running tests, managing dependencies, and understanding the argument checking framework that validates API calls throughout the system.

For information about creating custom mods and extending functionality, see [Creating Custom Mods](#10.2). For details on the Trading API that uses the argument validation system, see [Trading API](#5).

---

## CI/CD Pipeline

RQAlpha uses GitHub Actions for continuous integration, testing across multiple Python versions (3.7-3.13) on each push and pull request. The legacy Travis CI configuration is maintained for reference but no longer actively used.

### GitHub Actions Workflow

The primary test workflow is defined in [.github/workflows/test.yml:1-84]() and executes the following pipeline:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        Trigger["Trigger: push/pull_request"]
        Matrix["Python Version Matrix<br/>3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13"]
        
        subgraph "Setup Phase"
            Checkout["actions/checkout@v4<br/>Clone repository"]
            SetupPython["actions/setup-python@v5<br/>Install Python version"]
            Cache["actions/cache@v4<br/>Cache: pip, .local, ta-lib"]
        end
        
        subgraph "Dependency Installation"
            InstallPip["pip install -U pip<br/>pip install build"]
            NumpyCheck{"Python < 3.12?"}
            NumpyOld["pip install 'numpy<2.0.0'<br/>pip install TA-Lib==0.4.38"]
            NumpyNew["pip install 'numpy>=2.0.0'<br/>pip install 'TA-Lib>=0.6.5'"]
            TestDeps["pip install pytest<br/>pip install coveralls<br/>pip install setuptools<br/>pip install ipython==5.3.0"]
            InstallPkg["pip install --prefer-binary ."]
            DownloadBundle["rqalpha download-bundle"]
        end
        
        subgraph "Test Execution"
            RunTests["python -m pytest"]
            CheckBundle["ls -al ~/.rqalpha/<br/>ls -al ~/.rqalpha/bundle/"]
        end
        
        subgraph "Coverage Reporting"
            UploadCov["coveralls --service=github<br/>COVERALLS_FLAG_NAME<br/>COVERALLS_PARALLEL=true"]
            FinishCov["coveralls --finish<br/>After all matrix jobs complete"]
        end
    end
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> SetupPython
    SetupPython --> Cache
    Cache --> InstallPip
    InstallPip --> NumpyCheck
    NumpyCheck -->|Yes| NumpyOld
    NumpyCheck -->|No| NumpyNew
    NumpyOld --> TestDeps
    NumpyNew --> TestDeps
    TestDeps --> InstallPkg
    InstallPkg --> DownloadBundle
    DownloadBundle --> RunTests
    RunTests --> CheckBundle
    CheckBundle --> UploadCov
    UploadCov --> FinishCov
    
    style Matrix fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RunTests fill:#e1f5ff,stroke:#333,stroke-width:2px
    style UploadCov fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Python Version Matrix** | Tests run on Python 3.7-3.13 | [.github/workflows/test.yml:9]() |
| **Dependency Caching** | Caches `~/.cache/pip`, `~/.local`, `/usr/local/lib/ta-lib` | [.github/workflows/test.yml:19-26]() |
| **Numpy Version Logic** | `<2.0.0` for Python ≤3.11, `≥2.0.0` for Python ≥3.12 | [.github/workflows/test.yml:41-46]() |
| **TA-Lib Versions** | 0.4.38 for old numpy, ≥0.6.5 for new numpy | [.github/workflows/test.yml:43-46]() |
| **Bundle Management** | Downloads bundle before tests, cached between runs | [.github/workflows/test.yml:55]() |
| **Coverage Tracking** | Parallel coverage upload with final aggregation | [.github/workflows/test.yml:61-83]() |

**Sources:** [.github/workflows/test.yml:1-84]()

### Legacy Travis CI Configuration

The Travis CI configuration is maintained in [.travis.yml:1-47]() but is no longer the primary CI system. It demonstrates the previous approach:

- Tested Python 3.6, 3.7, 3.8 on Ubuntu Trusty/Xenial
- Manual TA-Lib compilation from source ([.travis.yml:18-26]())
- Bundle caching in `$HOME/.rqalpha/bundle` ([.travis.yml:42-44]())
- Coverage reporting to coveralls.io ([.travis.yml:45-46]())

The key difference from GitHub Actions is that Travis CI compiled TA-Lib from source, while GitHub Actions uses pre-built wheels from a private PyPI repository.

**Sources:** [.travis.yml:1-47]()

---

## Test Execution

### Running Tests Locally

To run tests in a local development environment:

```bash
# Install dependencies
pip install -U pip
pip install pytest coveralls

# Install RQAlpha in editable mode
pip install -e .

# Download the data bundle (required for tests)
rqalpha download-bundle

# Run all tests
python -m pytest

# Run with coverage
coverage run --source=rqalpha -m pytest
coverage report
```

### Test Infrastructure

The test infrastructure relies on:

1. **Data Bundle Requirement**: Tests require a valid data bundle in `~/.rqalpha/bundle/`. The GitHub Actions workflow downloads this automatically ([.github/workflows/test.yml:55]()).

2. **Bundle Caching**: The bundle directory is cached across CI runs to avoid repeated downloads ([.github/workflows/test.yml:22-25]()).

3. **Test Discovery**: Tests are discovered and executed by pytest. The repository contains test files (referenced in historical test execution but not shown in provided files).

4. **Coverage Reporting**: Coverage data is collected and reported to coveralls.io with parallel aggregation across multiple Python versions ([.github/workflows/test.yml:61-69]()).

**Sources:** [.github/workflows/test.yml:54-60](), [.travis.yml:37-46]()

---

## Dependency Management

### Runtime Dependencies

Core dependencies are defined in [setup.py:18-38]() and [requirements.txt:1-19]():

| Category | Packages | Purpose |
|----------|----------|---------|
| **Numerical** | numpy, pandas, h5py | Data processing, storage |
| **Date/Time** | python-dateutil, six | Date handling, Python 2/3 compatibility |
| **CLI** | click ≥7.0, tabulate | Command-line interface |
| **Serialization** | jsonpickle, simplejson, PyYAML | Configuration and state persistence |
| **Logging** | logbook | Structured logging |
| **Analysis** | rqrisk ≥1.0.6, matplotlib ≥3.1.0 | Performance metrics, plotting |
| **Excel** | openpyxl | Report generation |
| **Utilities** | methodtools, filelock, typing-extensions | Caching, concurrency, type hints |

**Sources:** [setup.py:18-38](), [requirements.txt:1-19]()

### Python Version-Specific Dependencies

RQAlpha handles version-specific dependencies through conditional installation:

```mermaid
graph TB
    subgraph "Python Version Decision Tree"
        Version{"Python Version"}
        
        subgraph "Python ≤ 3.11"
            Numpy1["numpy < 2.0.0"]
            TALib1["TA-Lib == 0.4.38"]
        end
        
        subgraph "Python ≥ 3.12"
            Numpy2["numpy >= 2.0.0"]
            TALib2["TA-Lib >= 0.6.5"]
        end
        
        subgraph "Python ≤ 3.7"
            TypingExt["typing-extensions < 4.8.0"]
        end
        
        subgraph "Python 2.7 (Legacy)"
            Enum34["enum34"]
            FastCache["fastcache"]
            FuncSigs["funcsigs"]
            BackportsTF["backports.tempfile"]
        end
    end
    
    Version -->|"≤ 3.11"| Numpy1
    Version -->|"≥ 3.12"| Numpy2
    Numpy1 --> TALib1
    Numpy2 --> TALib2
    Version -->|"≤ 3.7"| TypingExt
    Version -->|"2.7"| Enum34
    Enum34 --> FastCache
    FastCache --> FuncSigs
    FuncSigs --> BackportsTF
    
    style Version fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Numpy1 fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Numpy2 fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Numpy Version Handling:**

The setup.py file uses environment markers to install the correct numpy version ([setup.py:20-21]()):

```python
'numpy < 2.0.0 ; python_version <= "3.11"',
'numpy >=2.0.0 ; python_version >= "3.12"',
```

This is necessary because numpy 2.0 dropped support for Python <3.9 and changed its API, while Python 3.12+ requires numpy 2.0 for proper compatibility.

**Sources:** [setup.py:18-46](), [.github/workflows/test.yml:39-47]()

### TA-Lib Installation

TA-Lib (Technical Analysis Library) is an optional dependency that requires special handling:

**In setup.py** ([setup.py:67-69]()):
```python
extras_require={
    'profiler': ["line_profiler"],
},
```

TA-Lib is not listed as a required dependency because it requires a native C library installation and is used primarily for technical indicators, which may not be needed by all users.

**In CI/CD:**

1. **GitHub Actions**: Uses pre-built wheels from a private PyPI repository:
   - Python ≤3.11: `pip install TA-Lib==0.4.38 -i https://rquser:Ricequant8@pypi2.ricequant.com/simple/`
   - Python ≥3.12: `pip install "TA-Lib>=0.6.5" -i https://rquser:Ricequant8@pypi2.ricequant.com/simple/`

2. **Legacy Travis CI**: Compiled from source:
   ```bash
   wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
   tar -xzvf ta-lib-0.4.0-src.tar.gz
   cd ta-lib
   ./configure --prefix=/usr
   make
   sudo make install
   ```

**Sources:** [.github/workflows/test.yml:29-46](), [.travis.yml:18-26](), [setup.py:67-69]()

---

## Argument Validation System

RQAlpha implements a comprehensive argument validation framework in [rqalpha/utils/arg_checker.py:1-456]() that validates function arguments before and after execution, providing clear error messages for invalid inputs.

### Architecture Overview

```mermaid
graph TB
    subgraph "API Function Layer"
        API["Trading API Function<br/>e.g., order_shares, history_bars"]
        Decorator["@apply_rules decorator"]
    end
    
    subgraph "Validation Framework"
        ApiChecker["ApiArgumentsChecker<br/>Orchestrates validation"]
        PreCheck["Pre-Check Rules<br/>Validate before execution"]
        PostCheck["Post-Check Rules<br/>Validate on exception"]
        
        subgraph "Rule Definitions"
            ArgChecker["ArgumentChecker<br/>Defines validation rules"]
            Rules["Validation Rules:<br/>- is_instance_of<br/>- is_valid_instrument<br/>- is_number<br/>- is_in<br/>- is_greater_than<br/>- are_valid_fields"]
        end
    end
    
    subgraph "Execution Flow"
        CallArgs["inspect.getcallargs<br/>Extract function arguments"]
        PreExec["Execute pre-check rules"]
        FuncExec["Execute function"]
        Exception{"Exception<br/>raised?"}
        PostExec["Execute post-check rules"]
        Return["Return result"]
        RaiseError["Raise RQInvalidArgument"]
    end
    
    API --> Decorator
    Decorator --> ApiChecker
    ApiChecker --> PreCheck
    ApiChecker --> PostCheck
    PreCheck --> ArgChecker
    PostCheck --> ArgChecker
    ArgChecker --> Rules
    
    ApiChecker --> CallArgs
    CallArgs --> PreExec
    PreExec --> FuncExec
    FuncExec --> Exception
    Exception -->|No| Return
    Exception -->|Yes| PostExec
    PostExec --> RaiseError
    
    style ApiChecker fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ArgChecker fill:#e1f5ff,stroke:#333,stroke-width:2px
    style RaiseError fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/utils/arg_checker.py:41-456]()

### ArgumentChecker Class

The `ArgumentChecker` class ([rqalpha/utils/arg_checker.py:41-375]()) provides a fluent interface for building validation rules:

```mermaid
classDiagram
    class ArgumentChecker {
        -_arg_name: str
        -_pre_check: bool
        -_rules: list
        +is_instance_of(types)
        +is_valid_instrument(valid_types)
        +is_listed_instrument()
        +is_valid_stock()
        +is_valid_future()
        +is_number()
        +is_in(valid_values)
        +are_valid_fields(valid_fields)
        +is_valid_date()
        +is_greater_than(low)
        +is_less_than(high)
        +is_valid_interval()
        +is_valid_frequency()
        +verify(func_name, call_args)
    }
    
    class ApiArgumentsChecker {
        -_rules: OrderedDict
        +pre_check_rules
        +post_check_rules
        +check(func, args, kwargs)
    }
    
    class RQInvalidArgument {
        <<exception>>
    }
    
    ArgumentChecker --> RQInvalidArgument : raises
    ApiArgumentsChecker --> ArgumentChecker : contains
```

**Key Methods:**

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `is_instance_of(types)` | Check type matches | `.is_instance_of((int, float))` |
| `is_valid_instrument(types)` | Validate instrument or order_book_id | `.is_valid_instrument([INSTRUMENT_TYPE.CS])` |
| `is_number()` | Ensure numeric value | `.is_number()` |
| `is_in(values)` | Check value in set | `.is_in(['DAY', 'LIMIT'])` |
| `is_greater_than(low)` | Validate range | `.is_greater_than(0)` |
| `are_valid_fields(fields)` | Validate field names | `.are_valid_fields(['open', 'close'])` |
| `deprecated(hint)` | Warn on deprecated params | `.deprecated("use new_param instead")` |

**Sources:** [rqalpha/utils/arg_checker.py:41-375]()

### Validation Rules Catalog

The following validation rules are implemented:

| Rule Method | Validation Logic | Error Type |
|-------------|-----------------|------------|
| `is_instance_of(types)` | `isinstance(value, types)` | RQInvalidArgument |
| `is_valid_instrument()` | Check if string/Instrument exists in Environment | RQInvalidArgument |
| `is_listed_instrument()` | Check `instrument.listed == True` | RQInvalidArgument |
| `is_valid_stock()` | Check `instrument.type in INST_TYPE_IN_STOCK_ACCOUNT` | RQInvalidArgument |
| `is_valid_future()` | Check `instrument.type == INSTRUMENT_TYPE.FUTURE` | RQInvalidArgument |
| `is_number()` | `float(value)` succeeds | RQInvalidArgument |
| `is_in(valid_values)` | `value in valid_values` | RQInvalidArgument |
| `are_valid_fields(fields)` | Check field names against valid set | RQInvalidArgument |
| `is_valid_date()` | Parse as date/datetime | RQInvalidArgument |
| `is_greater_than(low)` | `value > low` | RQInvalidArgument |
| `is_less_than(high)` | `value < high` | RQInvalidArgument |
| `is_greater_or_equal_than(low)` | `value >= low` | RQInvalidArgument |
| `is_less_or_equal_than(high)` | `value <= high` | RQInvalidArgument |
| `is_valid_interval()` | Format: '1d', '3m', '4q', '2y' | RQInvalidArgument |
| `is_valid_frequency()` | Format: '1m', '5m', '1d', '1w' | RQInvalidArgument |
| `is_valid_quarter()` | Format: '2012q3' | RQInvalidArgument |

**Sources:** [rqalpha/utils/arg_checker.py:47-360]()

### Integration with API Functions

The `apply_rules` decorator ([rqalpha/utils/arg_checker.py:442-456]()) integrates validation with API functions:

```python
@apply_rules(
    verify_that('order_book_id').is_valid_instrument(),
    verify_that('amount').is_number().is_greater_than(0),
    verify_that('style').is_instance_of((MarketOrder, LimitOrder))
)
def order_shares(order_book_id, amount, price=None, style=None):
    # Function implementation
    pass
```

**Validation Flow:**

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant Wrapper as "@apply_rules wrapper"
    participant ApiChecker as "ApiArgumentsChecker"
    participant PreCheck as "Pre-Check Rules"
    participant Func as "API Function"
    participant PostCheck as "Post-Check Rules"
    
    User->>Wrapper: order_shares('000001.XSHE', 100)
    Wrapper->>ApiChecker: check(func, args, kwargs)
    ApiChecker->>ApiChecker: get_call_args() via inspect
    
    ApiChecker->>PreCheck: Verify each pre_check rule
    PreCheck->>PreCheck: is_valid_instrument('000001.XSHE')
    PreCheck->>PreCheck: is_number(100)
    
    alt Pre-check fails
        PreCheck-->>User: Raise RQInvalidArgument
    end
    
    PreCheck->>Func: Execute function
    
    alt Function raises exception
        Func->>PostCheck: Verify post_check rules
        PostCheck->>PostCheck: Attempt validation
        alt Post-check identifies invalid arg
            PostCheck-->>User: Raise RQInvalidArgument with tb
        else System error
            PostCheck-->>User: Raise original exception
        end
    else Success
        Func-->>User: Return result
    end
```

**Pre-Check vs Post-Check:**

- **Pre-Check Rules** (`pre_check=True`): Validated before function execution, providing fast-fail behavior for obviously invalid arguments.
- **Post-Check Rules** (`pre_check=False`, default): Only validated if the function raises an exception, helping diagnose whether the error was due to invalid arguments or a system issue.

**Sources:** [rqalpha/utils/arg_checker.py:377-456]()

### Error Message Generation

The validation system generates detailed, localized error messages:

```python
# Example from is_valid_instrument
raise RQInvalidArgument(
    _(u"function {}: invalid {} argument, expected a {}, got {} (type: {})")
    .format(func_name, self._arg_name, instrument_info, value, type(value))
)
```

Error messages include:
- Function name where validation failed
- Argument name being validated
- Expected type/value
- Actual value provided
- Actual type of the value

The `_()` function provides internationalization support for error messages ([rqalpha/utils/arg_checker.py:32]()).

**Sources:** [rqalpha/utils/arg_checker.py:48-74]()

### Example Usage in Trading APIs

Example validation from stock trading API:

```python
verify_that('order_book_id').is_valid_stock()
verify_that('amount').is_number().is_greater_than(0)
verify_that('price').is_number().is_greater_than(0)
```

Example validation from data query API:

```python
verify_that('order_book_ids').are_valid_instruments()
verify_that('fields').are_valid_fields(['open', 'close', 'high', 'low', 'volume'])
verify_that('frequency').is_valid_frequency()
```

This system ensures that invalid arguments are caught early with clear error messages, improving the developer experience and reducing debugging time.

**Sources:** [rqalpha/utils/arg_checker.py:86-220]()

---

## Development Setup

### Package Configuration

RQAlpha uses setuptools for package management with the following structure:

**Entry Point** ([setup.py:71-75]()):
```python
entry_points={
    "console_scripts": [
        "rqalpha = rqalpha.__main__:entry_point"
    ]
}
```

This creates the `rqalpha` command-line tool that invokes the `entry_point` function in `rqalpha/__main__.py`.

**Package Data** ([setup.py:58-64]()):
```python
package_data={
    'rqalpha': ['*.yml',
                'examples/*.*', 'examples/data_source/*.*', 'examples/extend_api/*.*',
                'resource/*.*', 'utils/translations/zh_Hans_CN/LC_MESSAGES/*',
                "mod/rqalpha_mod_sys_analyser/report/templates/*.xlsx",
                ],
}
```

Included non-Python files:
- Configuration templates (`*.yml`)
- Example strategies and mods
- Translation files for i18n
- Excel templates for report generation

**Sources:** [setup.py:48-89]()

### Python Version Support

RQAlpha supports Python 3.6-3.13 ([setup.py:76-89]()):

```python
classifiers=[
    'Programming Language :: Python',
    'Operating System :: OS Independent',
    'Programming Language :: Python :: 3.6',
    'Programming Language :: Python :: 3.7',
    'Programming Language :: Python :: 3.8',
    'Programming Language :: Python :: 3.9',
    'Programming Language :: Python :: 3.10',
    'Programming Language :: Python :: 3.11',
    'Programming Language :: Python :: 3.12',
    'Programming Language :: Python :: 3.13',
],
python_requires=">=3.6"
```

**Sources:** [setup.py:76-89]()

### Version Management

RQAlpha uses `versioneer` for automatic version management from git tags ([setup.py:16-51]()):

```python
import versioneer

setup(
    name='rqalpha',
    version=versioneer.get_version(),
    cmdclass=versioneer.get_cmdclass(),
    ...
)
```

This eliminates the need to manually update version numbers in the codebase.

**Sources:** [setup.py:16-51]()

### Development Artifacts

The `.gitignore` file excludes development artifacts ([.gitignore:1-25]()):

| Pattern | Purpose |
|---------|---------|
| `/*.egg-info`, `dist/`, `build/` | Build artifacts |
| `.cache/`, `__pycache__`, `*.pyc` | Python cache files |
| `*.c`, `*.so` | Compiled extensions |
| `*.pk`, `*.h5`, `*.bcolz` | Data files |
| `bundle/`, `persist/` | Runtime data directories |
| `.coverage`, `rqalpha_test_coverage_report/` | Test coverage data |
| `.tox`, `.env` | Testing/virtual environment |
| `.idea`, `.vscode` | IDE configuration |

**Sources:** [.gitignore:1-25]()

---

## Best Practices

### For Contributors

1. **Test Before Submitting**: Run the full test suite locally with `python -m pytest` before submitting pull requests.

2. **Check Python Version Compatibility**: If adding dependencies, ensure they work across Python 3.7-3.13 and add appropriate version constraints.

3. **Use Argument Validation**: When adding new API functions, apply `@apply_rules` decorators with appropriate validation rules from `ArgumentChecker`.

4. **Maintain Bundle Compatibility**: If modifying data structures, ensure backward compatibility with existing bundles or provide migration tools.

5. **Update Tests**: Add test coverage for new features and ensure existing tests pass.

### For Mod Developers

1. **Validate Arguments**: Use the `apply_rules` decorator when exposing APIs through mods (see [Creating Custom Mods](#10.2)).

2. **Test with Multiple Python Versions**: If distributing mods, test with at least Python 3.7 and 3.11/3.12 to ensure numpy 1.x and 2.x compatibility.

3. **Document Dependencies**: Clearly specify any additional dependencies required by your mod.

### For Strategy Developers

1. **Understand Error Messages**: The argument validation system provides detailed error messages. Read them carefully to identify issues with API calls.

2. **Check Instrument Validity**: Many validation errors occur from invalid order_book_ids. Use the instruments API to verify symbols exist.

3. **Review API Documentation**: Refer to the Trading API sections ([Stock Trading API](#5.1), [Futures Trading API](#5.2)) for valid argument types and ranges.