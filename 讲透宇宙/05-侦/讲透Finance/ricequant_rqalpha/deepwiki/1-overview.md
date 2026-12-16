<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 1 Overview · fetched 2026-11-12 -->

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

