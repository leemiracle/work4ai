<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 3 Getting Started · fetched 2026-11-12 -->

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

