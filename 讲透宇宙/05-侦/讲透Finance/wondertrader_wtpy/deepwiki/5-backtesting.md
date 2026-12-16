<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 5 Backtesting · fetched 2026-11-12 -->

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/cta_fut_bt/runBT.py](demos/cta_fut_bt/runBT.py)
- [demos/test_btsnooper/testBtSnopper.py](demos/test_btsnooper/testBtSnopper.py)
- [demos/test_datahelper/testDtHelper.py](demos/test_datahelper/testDtHelper.py)
- [demos/test_hotpicker/testHots.py](demos/test_hotpicker/testHots.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



This page provides a comprehensive guide to the backtesting capabilities of the wtpy (WonderTrader Python Framework). Backtesting is a critical component that allows users to test trading strategies against historical market data to evaluate their performance before deploying them in real trading environments. For information about live trading, see [Engine Layer](#3.1), and for strategy development, see [Strategy Development](#4).

## 1. Overview of Backtesting in wtpy

The wtpy backtesting system provides a robust framework for simulating trading strategies against historical market data. It supports multiple strategy types including CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), and SEL (Stock Selection) strategies. The system offers high-performance backtesting through its C++ core while providing a user-friendly Python interface.

Key features of the wtpy backtesting system include:
- Support for multiple strategy types
- High-performance data handling
- Realistic transaction simulation with customizable slippage
- Comprehensive performance analysis
- Step-by-step execution mode for debugging
- Multi-timeframe data support
- Tick-level or bar-level backtesting

Sources: [wtpy/WtBtEngine.py:22-47](), [demos/cta_fut_bt/runBT.py:29-40]()

## 2. Backtesting Architecture

The backtesting system in wtpy follows a layered architecture that integrates Python interfaces with high-performance C++ components. This design enables efficient backtesting while maintaining ease of use.

```mermaid
graph TD
    User["User Application"] --> |"uses"| WtBtEngine["WtBtEngine"]
    WtBtEngine --> |"wraps"| WtBtWrapper["WtBtWrapper"]
    WtBtWrapper --> |"communicates with"| CPPCore["C++ Core (WtBtPorter)"]
    
    WtBtEngine --> |"creates"| Context["Strategy Context<br/>(CtaContext/HftContext/SelContext)"]
    Context --> |"executes"| Strategy["User Strategy<br/>(BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy)"]
    
    WtBtEngine --> |"configures"| DataStorage["Data Storage<br/>(CSV/Binary)"]
    CPPCore --> |"reads from"| DataStorage
    
    WtBtEngine --> |"outputs to"| ResultsDir["Outputs Directory"]
    ResultsDir --> |"analyzed by"| Analyst["WtBtAnalyst"]
```

This architecture enables:
1. **Clear Separation of Concerns**: Python handles user interfaces and strategy logic, while C++ handles performance-critical operations
2. **High Performance**: Core backtesting operations run in optimized C++ code
3. **Flexibility**: Users can implement strategies in Python while benefiting from C++ performance

Sources: [wtpy/WtBtEngine.py:22-47](), [wtpy/wrapper/WtBtWrapper.py:14-30]()

## 3. Key Components

### 3.1 WtBtEngine

`WtBtEngine` is the central control class for backtesting in wtpy. It coordinates all aspects of the backtesting process:

- Initializing the backtesting environment
- Loading and managing configuration
- Managing data and strategies
- Controlling the backtesting process
- Providing access to product, contract, and session information

```mermaid
classDiagram
    class WtBtEngine {
        +init(folder, cfgfile)
        +configBacktest(stime, etime)
        +configBTStorage(mode, path)
        +set_cta_strategy(strategy)
        +set_hft_strategy(strategy)
        +set_sel_strategy(strategy)
        +run_backtest(bAsync, bNeedDump)
        +cta_step(remark)
        +stop_backtest()
        +release_backtest()
    }
    
    class BaseCtaStrategy {
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
    }
    
    class CtaContext {
        +stra_get_bars(stdCode, period, count)
        +stra_get_ticks(stdCode, count)
        +stra_enter_long(stdCode, qty)
        +stra_exit_long(stdCode, qty)
        +stra_set_position(stdCode, qty)
    }
    
    WtBtEngine --> CtaContext: creates
    BaseCtaStrategy --> CtaContext: uses
```

The `WtBtEngine` is a singleton class that manages the entire backtesting process. It initializes the C++ environment, loads configuration, and provides the interface for strategy execution.

Sources: [wtpy/WtBtEngine.py:22-472]()

### 3.2 WtBtWrapper

`WtBtWrapper` is the interface between the Python layer and the C++ core. It wraps the C++ functions and provides Python-friendly methods. Key functionalities include:

- Loading historical data
- Executing strategy calculations
- Processing order operations
- Managing callbacks between C++ and Python

The wrapper handles all the low-level communication with the C++ libraries, including memory management and data conversion.

Sources: [wtpy/wrapper/WtBtWrapper.py:14-991]()

### 3.3 Strategy Contexts

Strategy contexts provide the execution environment for strategies during backtesting. There are three types of contexts:

1. **CtaContext**: For CTA (Commodity Trading Advisor) strategies
2. **HftContext**: For HFT (High-Frequency Trading) strategies
3. **SelContext**: For SEL (Stock Selection) strategies

Each context type provides specialized methods for its strategy type. For example, CtaContext includes methods for position management and market data access tailored for CTA strategies.

```mermaid
graph TD
    subgraph "Strategy Contexts"
        CtaContext["CtaContext<br/>(CTA Strategies)"]
        HftContext["HftContext<br/>(HFT Strategies)"]
        SelContext["SelContext<br/>(SEL Strategies)"]
    end
    
    subgraph "Strategy Base Classes"
        BaseCtaStrategy["BaseCtaStrategy"]
        BaseHftStrategy["BaseHftStrategy"]
        BaseSelStrategy["BaseSelStrategy"]
    end
    
    subgraph "Engine & Wrapper"
        WtBtEngine["WtBtEngine"]
        WtBtWrapper["WtBtWrapper"]
    end
    
    BaseCtaStrategy --> CtaContext: "implements callbacks for"
    BaseHftStrategy --> HftContext: "implements callbacks for"
    BaseSelStrategy --> SelContext: "implements callbacks for"
    
    WtBtEngine --> CtaContext: "creates"
    WtBtEngine --> HftContext: "creates"
    WtBtEngine --> SelContext: "creates"
    
    CtaContext --> WtBtWrapper: "calls methods on"
    HftContext --> WtBtWrapper: "calls methods on"
    SelContext --> WtBtWrapper: "calls methods on"
```

Sources: [wtpy/CtaContext.py:8-567](), [wtpy/HftContext.py:6-380](), [wtpy/SelContext.py:5-339]()

### 3.4 Strategy Base Classes

The backtesting system supports three types of strategy base classes:

1. **BaseCtaStrategy**: Base class for CTA strategies
2. **BaseHftStrategy**: Base class for HFT strategies
3. **BaseSelStrategy**: Base class for SEL strategies

These base classes define the callback interfaces that strategies must implement, such as `on_init()`, `on_tick()`, `on_bar()`, and `on_calculate()`.

User strategies inherit from these base classes and implement the required methods to define their trading logic.

Sources: [wtpy/StrategyDefs.py:3-341]()

## 4. Backtesting Data Flow

The data flow in the backtesting system involves several steps from configuration to results analysis:

```mermaid
flowchart LR
    subgraph "Configuration"
        Config["Config Files"]
        DataSrc["Historical Data"]
    end
    
    subgraph "Backtesting Engine"
        BTEngine["WtBtEngine"]
        Wrapper["WtBtWrapper"]
        Core["C++ Core"]
        DataProc["Data Processing"]
    end
    
    subgraph "Strategy Execution"
        Context["Strategy Context"]
        Strategy["User Strategy"]
        Orders["Order Simulation"]
    end
    
    subgraph "Results"
        Output["Output Data"]
        Analysis["Performance Analysis"]
    end
    
    Config --> BTEngine
    DataSrc --> DataProc
    BTEngine --> Wrapper
    Wrapper --> Core
    Core --> DataProc
    DataProc --> Context
    Context --> Strategy
    Strategy --> Orders
    Orders --> Output
    Output --> Analysis
```

1. **Configuration**: The system loads configuration settings and historical data
2. **Data Processing**: Historical data is processed and fed to strategies
3. **Strategy Execution**: Strategies receive market data and generate trading signals
4. **Order Simulation**: The engine simulates order execution with configurable slippage
5. **Results**: Trading results are recorded and can be analyzed with built-in or external tools

Sources: [wtpy/WtBtEngine.py:155-202](), [wtpy/wrapper/WtBtWrapper.py:346-361]()

## 5. Setting Up a Backtest

### 5.1 Environment Configuration

To set up a backtest, you first need to create and configure a `WtBtEngine` instance:

```python
from wtpy import WtBtEngine, EngineType

# Create engine for CTA strategies
engine = WtBtEngine(EngineType.ET_CTA)

# Initialize with basic configuration
engine.init(folder='./common/', cfgfile="configbt.yaml")

# Configure backtest time range (format: YYYYMMDDHHNN)
engine.configBacktest(201909100930, 201912011500)

# Configure data storage
engine.configBTStorage(mode="csv", path="./storage/")

# Apply configuration
engine.commitBTConfig()
```

The initialization process loads several configuration files:
- Main configuration file (configbt.yaml/json)
- Contract definitions
- Session templates
- Holiday calendars
- Product information

Sources: [wtpy/WtBtEngine.py:149-202](), [demos/cta_fut_bt/runBT.py:29-40]()

### 5.2 Strategy Setup

After configuring the environment, you need to initialize and add your strategy:

```python
from MyStrategy import MyCtaStrategy

# Create strategy instance
strategy = MyCtaStrategy(name='my_strategy', code="CFFEX.IF.HOT", period="m5")

# Add strategy to engine with optional parameters
engine.set_cta_strategy(strategy, 
                       slippage=1,           # Slippage points
                       isRatioSlp=False,     # Whether slippage is ratio-based
                       hook=False,           # Whether to enable step control
                       persistData=True)     # Whether to persist backtest data
```

Different strategy types require different setup methods:
- `set_cta_strategy()` for CTA strategies
- `set_hft_strategy()` for HFT strategies
- `set_sel_strategy()` for SEL strategies

Sources: [wtpy/WtBtEngine.py:371-407](), [demos/cta_fut_bt/runBT.py:52-65]()

## 6. Running a Backtest

### 6.1 Standard Execution

The most straightforward way to run a backtest is:

```python
# Run backtest synchronously
engine.run_backtest(bAsync=False)

# After backtest completes, release resources
engine.release_backtest()
```

The `run_backtest()` method executes the backtest from the configured start time to the end time, processing all data and strategy callbacks in sequence.

Sources: [wtpy/WtBtEngine.py:410-421](), [demos/cta_fut_bt/runBT.py:67-68]()

### 6.2 Step Execution

For debugging purposes, you can run a backtest in step-by-step mode:

```python
# Start backtest in async mode
engine.run_backtest(bAsync=True)

# Execute one step at a time
while engine.cta_step("step explanation"):
    # Do something after each step if needed
    pass

# Stop and release
engine.stop_backtest()
engine.release_backtest()
```

Step execution allows you to control the backtest progress and examine the strategy state at each step.

Sources: [wtpy/WtBtEngine.py:422-429](), [wtpy/wrapper/WtBtWrapper.py:732-738]()

### 6.3 Backtest Events

During backtest execution, several events trigger corresponding callbacks in your strategy:

1. **Initialization**: `on_init()` is called when the backtest starts
2. **Session Events**: `on_session_begin()` and `on_session_end()` are called at the beginning and end of each trading day
3. **Market Data Events**: `on_tick()` and `on_bar()` are called when new market data arrives
4. **Calculation Events**: `on_calculate()` is called when the main bar period closes
5. **Backtest End**: `on_backtest_end()` is called when the backtest completes

These events allow your strategy to react to market data and manage trading decisions.

Sources: [wtpy/WtBtEngine.py:448-466](), [wtpy/wrapper/WtBtWrapper.py:107-150]()

## 7. Data Management in Backtesting

### 7.1 Data Storage Configuration

The backtesting system supports multiple data storage modes:

```python
# CSV storage mode
engine.configBTStorage(mode="csv", path="./storage/")

# WonderTrader binary storage mode
engine.configBTStorage(mode="wtp", path="./wtpdata/")

# Custom storage configuration
storage_cfg = {
    "path": "./data/",
    "type": "custom",
    "module": "MyDataModule"
}
engine.configBTStorage(mode="custom", storage=storage_cfg)
```

The most common storage modes are:
- `csv`: Simple CSV files, easier for beginners
- `wtp`: WonderTrader binary format, better performance for large datasets

Sources: [wtpy/WtBtEngine.py:192-205]()

### 7.2 Data Access in Strategies

Within a strategy, you can access historical data through the context object:

```python
def on_init(self, context):
    # Prepare and load historical bars
    context.stra_prepare_bars(stdCode="CFFEX.IF.HOT", period="m5", count=50)
    
    # Get bars for analysis
    bars = context.stra_get_bars(stdCode="CFFEX.IF.HOT", period="m5", count=20)
    
    # Access individual values
    closes = bars.closes    # Numpy array of close prices
    highs = bars.highs      # Numpy array of high prices
    volumes = bars.volumes  # Numpy array of volumes
```

The backtesting system provides efficient numpy-based data structures for market data:
- `WtNpKline`: For bar/candle data
- `WtNpTicks`: For tick data

Sources: [wtpy/CtaContext.py:246-292](), [wtpy/WtDataDefs.py:36-138]()

### 7.3 Extended Data Loaders

For custom data sources, you can implement an extended data loader:

```python
from wtpy.ExtModuleDefs import BaseExtDataLoader

class MyDataLoader(BaseExtDataLoader):
    def load_raw_his_bars(self, stdCode, period, callback):
        # Implement custom loading logic
        pass
        
    def load_final_his_bars(self, stdCode, period, callback):
        # Implement custom loading logic
        pass

# Register the loader with the engine
loader = MyDataLoader()
engine.set_extended_data_loader(loader)
```

Extended data loaders allow integration with custom data sources beyond the standard CSV and binary formats.

Sources: [wtpy/WtBtEngine.py:264-277](), [wtpy/wrapper/WtBtWrapper.py:467-476]()

## 8. Backtest Analysis

### 8.1 Built-in Analysis Tools

The wtpy framework includes a built-in backtest analysis tool called `WtBtAnalyst`:

```python
from wtpy.apps import WtBtAnalyst

# Create analyst instance
analyst = WtBtAnalyst()

# Add strategy to analyze
analyst.add_strategy("strategy_name", 
                    folder="./outputs_bt/", 
                    init_capital=500000, 
                    rf=0.02,  # Risk-free rate 
                    annual_trading_days=240)

# Run analysis
analyst.run_new()
```

The analyst generates performance metrics such as:
- Total returns and annualized returns
- Maximum drawdown
- Sharpe ratio
- Win rate and profit/loss ratio
- Monthly/yearly performance breakdown

Sources: [demos/cta_fut_bt/runBT.py:71-76]()

### 8.2 External Analysis Integration

You can also export backtest results for analysis with external tools like `pyfolio`:

```python
import pyfolio as pf
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

# Read backtest results
df = pd.read_csv("./outputs_bt/strategy_name/funds.csv")
df['date'] = df['date'].apply(lambda x: datetime.strptime(str(x), '%Y%m%d'))
df = df.set_index(df["date"])

# Convert to returns
initial_capital = 500000
equity = df['dynbalance'] + initial_capital
returns = equity.pct_change().fillna(0).tz_localize('UTC')

# Analyze with pyfolio
pf.create_full_tear_sheet(returns)
plt.show()
```

This flexibility allows you to leverage specialized financial analysis libraries for advanced performance evaluation.

Sources: [demos/cta_fut_bt/runBT.py:8-27](), [demos/cta_fut_bt/runBT.py:78-79]()

## 9. Advanced Features

### 9.1 Web-based Backtesting Monitor

The `WtBtSnooper` provides a web-based monitoring tool for backtest analysis:

```python
from wtpy.monitor import WtBtSnooper
from wtpy import WtDtServo

# Set up data service
dtServo = WtDtServo()
dtServo.setBasefiles(folder="./common/")
dtServo.setStorage(path='./storage/')

# Create and run snooper
snooper = WtBtSnooper(dtServo)
snooper.run_as_server(port=8081, host="0.0.0.0")
```

After starting the server, you can access the web interface at `http://localhost:8081/backtest/backtest.html`.

Sources: [demos/test_btsnooper/testBtSnopper.py:1-19]()

### 9.2 Hot Contract Selection

For futures trading, wtpy includes tools for managing hot contracts (most actively traded contracts):

```python
from wtpy.apps import WtHotPicker, WtCacheMonExchg

# Set up exchange data cache
cacher = WtCacheMonExchg()  

# Create hot contract picker
picker = WtHotPicker(hotFile="hots.json", secFile="seconds.json")
picker.set_cacher(cacher)

# Rebuild hot contract rules
picker.execute_rebuild(start_date, end_date)
```

Hot contract rules help maintain continuous contracts for backtesting futures strategies.

Sources: [demos/test_hotpicker/testHots.py:17-35]()

## 10. Conclusion

The wtpy backtesting system provides a powerful environment for testing and analyzing trading strategies. Its hybrid Python/C++ architecture offers both performance and usability, making it suitable for various strategy types and complexities.

Key advantages of the wtpy backtesting system include:
- High performance through C++ core components
- Flexibility through Python strategy implementation
- Comprehensive configuration options
- Rich data access capabilities
- Detailed performance analysis
- Debugging tools like step execution

By following the setup and configuration guidelines outlined in this document, users can effectively implement, test, and optimize their trading strategies using the wtpy framework.

---

