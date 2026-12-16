# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/CNAME](docs/CNAME)
- [setup.py](setup.py)
- [zipline/__init__.py](zipline/__init__.py)

</details>



Zipline is an open-source, Pythonic algorithmic trading library developed by Quantopian Inc. It provides a robust framework for backtesting financial trading algorithms using historical market data. This page introduces the core concepts, architecture, and key features of Zipline.

## What is Zipline?

Zipline is a backtester for financial algorithms designed for quantitative researchers and traders. It simulates how trading strategies would have performed in past market conditions with realistic modeling of market mechanics, slippage, and transaction costs.

```mermaid
graph TD
    subgraph "Zipline Framework Components"
        TA["TradingAlgorithm"]
        DP["DataPortal"]
        Blotter["Blotter"]
        ASim["AlgorithmSimulator"]
        Pipeline["Pipeline API"]
        Assets["Asset System"]
    end
    
    subgraph "User Components"
        UserAlgo["User Algorithm"]
    end
    
    subgraph "External Data"
        MarketData["Market Data"]
    end
    
    UserAlgo -->|"extends"| TA
    TA -->|"uses"| DP
    TA -->|"manages"| Blotter
    ASim -->|"drives"| TA
    DP -->|"finds assets via"| Assets
    DP -->|"accesses"| MarketData
    TA -->|"executes"| Pipeline
```

Sources: [setup.py:265-271](setup.py:265-271), [zipline/__init__.py:79-90](zipline/__init__.py:79-90)

## Key Features

Zipline provides several key features that make it a powerful tool for algorithmic trading research:

| Feature | Description |
|---------|-------------|
| Pythonic API | Simple, intuitive API for defining trading algorithms |
| Realistic Simulation | Accurate modeling of trading costs, slippage, and market impact |
| Pipeline API | Cross-sectional computations over large universes of securities |
| Asset Management | Comprehensive system for managing different asset types |
| Performance Analytics | Built-in tracking of portfolio performance metrics |
| Data Integration | Flexible systems for integrating various data sources |

Sources: [setup.py:286-298](setup.py:286-298), [zipline/__init__.py:19-35](zipline/__init__.py:19-35)

## Code Structure and Core Components

Zipline's architecture is organized around several key components that work together to simulate trading algorithms:

```mermaid
classDiagram
    class TradingAlgorithm {
        +initialize()
        +handle_data()
        +before_trading_start()
    }
    
    class DataPortal {
        +get_spot_value()
        +get_history_window()
    }
    
    class Blotter {
        +order()
        +cancel_order()
    }
    
    class Portfolio {
        +cash
        +positions
        +starting_cash
    }
    
    class Pipeline {
        +Factor
        +Filter
        +Classifier
    }
    
    TradingAlgorithm --> DataPortal: uses
    TradingAlgorithm --> Blotter: manages orders via
    TradingAlgorithm --> Portfolio: tracks
    TradingAlgorithm --> Pipeline: executes
    
    DataPortal --> AssetFinder: resolves symbols via
    
    class AssetFinder {
        +lookup_symbol()
        +lookup_future_symbol()
    }
    
    class Asset {
        +Equity
        +Future
        +ContinuousFuture
    }
    
    AssetFinder --> Asset: manages
```

Sources: [zipline/__init__.py:33-36](zipline/__init__.py:33-36), [zipline/__init__.py:79-90](zipline/__init__.py:79-90)

## Getting Started

To use Zipline, you typically:

1. **Install** the library using pip or conda:
   ```
   pip install zipline
   ```
   or
   ```
   conda install -c quantopian zipline
   ```

2. **Define your trading algorithm** by implementing functions:
   - `initialize`: Set up your algorithm's state
   - `handle_data`: Logic that runs on each bar
   - `before_trading_start`: Pre-market analysis (often used with Pipeline)

3. **Run your algorithm** using the `run_algorithm` function:

```python
from zipline.api import order, record, symbol
from zipline.utils.run_algo import run_algorithm
import pandas as pd

def initialize(context):
    context.asset = symbol('AAPL')

def handle_data(context, data):
    order(context.asset, 10)
    record(AAPL=data.current(context.asset, 'price'))

results = run_algorithm(
    start=pd.Timestamp('2014-01-01', tz='utc'),
    end=pd.Timestamp('2018-01-01', tz='utc'),
    initialize=initialize,
    handle_data=handle_data,
    capital_base=100000
)
```

Sources: [zipline/__init__.py:29](zipline/__init__.py:29), [zipline/__init__.py:33-34](zipline/__init__.py:33-34)

## Simulation Process

The simulation lifecycle in Zipline follows a defined sequence:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TA as "TradingAlgorithm"
    participant DP as "DataPortal"
    participant Blotter as "Blotter"
    
    User->>TA: run_algorithm()
    Note over TA: initialize()
    
    loop Each Trading Day
        TA->>DP: Get pipeline data
        Note over TA: before_trading_start()
        
        loop Each Bar (e.g. minute)
            DP->>TA: Deliver bar data
            Note over TA: handle_data()
            TA->>Blotter: Place orders
            Blotter->>Blotter: Apply slippage model
            Blotter->>Blotter: Apply commission model
            Blotter->>TA: Return transactions
        end
        
        Note over TA: end_of_day()
    end
    
    TA->>User: Return performance results
```

Sources: [zipline/__init__.py:29](zipline/__init__.py:29), [zipline/__init__.py:33-34](zipline/__init__.py:33-34)

## Integration with Other Tools

Zipline is designed to work seamlessly with the Python data science ecosystem:

- **NumPy and pandas**: Core dependencies for data manipulation
- **matplotlib**: For visualization of results
- **trading_calendars**: For managing market calendars
- **Cython**: For performance-critical components

Sources: [setup.py:90-123](setup.py:90-123), [zipline/__init__.py:15-35](zipline/__init__.py:15-35)

## Further Information

For more detailed information on specific components of Zipline, refer to these related pages:

- [Core Architecture](#2) - High-level architecture and component interaction
- [TradingAlgorithm and Simulation Lifecycle](#2.1) - Details on algorithm execution
- [Pipeline API](#3) - Cross-sectional analysis capabilities
- [Execution System](#4) - Order processing and simulation

Sources: [zipline/__init__.py:79-90](zipline/__init__.py:79-90)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_algorithm.py](tests/test_algorithm.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_finance.py](tests/test_finance.py)
- [zipline/__main__.py](zipline/__main__.py)
- [zipline/algorithm.py](zipline/algorithm.py)
- [zipline/data/__init__.py](zipline/data/__init__.py)
- [zipline/data/benchmarks.py](zipline/data/benchmarks.py)
- [zipline/data/loader.py](zipline/data/loader.py)
- [zipline/examples/__init__.py](zipline/examples/__init__.py)
- [zipline/finance/metrics/metric.py](zipline/finance/metrics/metric.py)
- [zipline/finance/trading.py](zipline/finance/trading.py)
- [zipline/gens/tradesimulation.py](zipline/gens/tradesimulation.py)
- [zipline/protocol.py](zipline/protocol.py)
- [zipline/sources/benchmark_source.py](zipline/sources/benchmark_source.py)
- [zipline/test_algorithms.py](zipline/test_algorithms.py)
- [zipline/utils/run_algo.py](zipline/utils/run_algo.py)

</details>



This document describes the core architecture of Zipline, detailing the main components, their interactions, and the execution flow during simulation. For information on the Pipeline API, see [Pipeline API](#3), and for details on the Execution System, see [Execution System](#4).

## Overview

Zipline is a Pythonic algorithmic trading library that provides a framework for backtesting trading strategies. The core architecture consists of several key components that work together to simulate trading, manage data access, track portfolio performance, and enforce trading rules.

```mermaid
graph TD
    subgraph "User Layer"
        UA["User Algorithm"]
    end
    
    subgraph "Core Engine"
        TA["TradingAlgorithm"]
        AS["AlgorithmSimulator"]
        SP["SimulationParameters"]
        EC["EventManager"]
    end
    
    subgraph "Data Access"
        DP["DataPortal"]
        AF["AssetFinder"]
        BD["BarData"]
    end
    
    subgraph "Portfolio Tracking"
        PT["Portfolio"]
        AC["Account"]
        PS["Positions"]
    end
    
    subgraph "Execution"
        BL["Blotter"]
        SM["SlippageModel"]
        CM["CommissionModel"]
        TR["Transactions"]
    end
    
    UA -->|"extends"| TA
    TA -->|"uses"| DP
    TA -->|"initializes"| SP
    TA -->|"manages"| BL
    TA -->|"tracks"| PT
    TA -->|"tracks"| AC
    TA -->|"uses"| EC
    
    AS -->|"drives"| TA
    AS -->|"creates"| BD
    
    DP -->|"finds assets via"| AF
    
    BL -->|"applies"| SM
    BL -->|"applies"| CM
    BL -->|"creates"| TR
    
    PT -->|"contains"| PS
```

Sources: [zipline/algorithm.py:149-601](). [zipline/protocol.py:163-225](). [zipline/gens/tradesimulation.py:34-306]().

## Key Components

### TradingAlgorithm

The `TradingAlgorithm` class is the central component of Zipline. It serves as the base class for user-defined algorithms and coordinates the interaction between all other components. It handles initialization, data access, event processing, and performance tracking.

Key responsibilities:
- Initialize the simulation environment
- Manage the portfolio and account state
- Process trading events (via handle_data, before_trading_start)
- Execute trading logic and place orders
- Track performance metrics

The class provides a rich API for users to implement trading strategies through methods like `initialize`, `handle_data`, and `before_trading_start`.

### SimulationParameters

`SimulationParameters` holds the configuration for a simulation run, including:
- Start and end dates
- Trading calendar
- Capital base
- Data frequency
- Emission rate

This class ensures that simulation dates align with the trading calendar and provides access to essential simulation metadata.

```mermaid
classDiagram
    class SimulationParameters {
        +start_session: Timestamp
        +end_session: Timestamp
        +trading_calendar: TradingCalendar
        +capital_base: float
        +data_frequency: str
        +emission_rate: str
        +arena: str
        +first_open: Timestamp
        +last_close: Timestamp
        +sessions(): DatetimeIndex
        +create_new(start_session, end_session, data_frequency): SimulationParameters
    }
```

Sources: [zipline/finance/trading.py:28-173]().

### AlgorithmSimulator

`AlgorithmSimulator` drives the simulation process by:
- Generating trading events (session start/end, before trading, bar data)
- Orchestrating the order of operations
- Managing the clock that controls the progression of time
- Coordinating data access for the current point in time

It transforms the market events into a stream of performance packets that represent the algorithm's performance.

### DataPortal and BarData

The data access layer consists of two main components:
- `DataPortal`: Serves as the gateway to all market data, asset information, and adjustments
- `BarData`: Provides a view of the current market state that is exposed to the algorithm

These components abstract away the details of data retrieval, allowing algorithms to focus on trading logic rather than data management.

```mermaid
graph TD
    subgraph "Data Sources"
        DB["Data Bundles"]
        AD["Adjustments Data"]
    end
    
    subgraph "Data Access Layer"
        DP["DataPortal"]
        AF["AssetFinder"]
        ER["Equity Readers"]
        FR["Futures Readers"]
    end
    
    subgraph "Algorithm Interface"
        BD["BarData"]
        CA["current(asset, field)"]
        HI["history(assets, fields, bar_count, frequency)"]
    end
    
    DB -->|"data"| ER
    AD -->|"adjustments"| DP
    
    DP -->|"uses"| AF
    DP -->|"reads via"| ER
    DP -->|"reads via"| FR
    
    BD -->|"requests data from"| DP
    BD -->|"provides"| CA
    BD -->|"provides"| HI
```

Sources: [zipline/algorithm.py:254-276](). [zipline/_protocol.py:20-140]().

### Financial Objects

Zipline uses a set of immutable objects to track financial state:
- `Portfolio`: Tracks overall portfolio state including cash, positions, and performance metrics
- `Account`: Represents the trading account with metrics like leverage and buying power
- `Position`: Represents holdings of a specific asset
- `Order` and `Transaction`: Represent trading activity

These objects ensure consistent state tracking and provide a clean API for algorithms to access their current performance.

```mermaid
classDiagram
    Portfolio --> Position : contains
    class Portfolio {
        +cash: float
        +positions: dict[Asset, Position]
        +portfolio_value: float
        +pnl: float
        +returns: float
        +starting_cash: float
        +positions_value: float
        +positions_exposure: float
    }
    
    class Position {
        +asset: Asset
        +amount: int
        +cost_basis: float
        +last_sale_price: float
        +last_sale_date: Timestamp
    }
    
    class Account {
        +settled_cash: float
        +buying_power: float
        +equity_with_loan: float
        +total_positions_value: float
        +regt_margin: float
        +leverage: float
        +net_leverage: float
    }
```

Sources: [zipline/protocol.py:163-411]().

## Execution Flow

The execution flow in Zipline follows a specific pattern during simulation:

```mermaid
sequenceDiagram
    participant UA as User Algorithm
    participant TA as TradingAlgorithm
    participant AS as AlgorithmSimulator
    participant DP as DataPortal
    participant BL as Blotter
    
    UA->>TA: Extends
    
    Note over AS: Simulation starts
    
    AS->>TA: initialize()
    TA->>UA: Call user's initialize()
    
    loop Each Session
        AS->>TA: start_of_session
        
        AS->>TA: before_trading_start()
        TA->>UA: Call user's before_trading_start()
        TA->>DP: Get data for algorithms
        
        loop Each Bar
            AS->>TA: handle_data()
            TA->>UA: Call user's handle_data()
            UA->>TA: place orders
            TA->>BL: Submit orders
            BL->>BL: Apply slippage & commission
            BL->>TA: Return transactions
            TA->>TA: Update portfolio
        end
        
        AS->>TA: end_of_session
    end
    
    AS->>TA: analyze()
    TA->>UA: Call user's analyze()
```

Sources: [zipline/gens/tradesimulation.py:97-236](). [zipline/algorithm.py:430-462]().

## Event System

Zipline uses an event-driven architecture to manage the simulation lifecycle. The `EventManager` coordinates the execution of scheduled functions based on calendar rules:

1. Date rules (daily, weekly, monthly)
2. Time rules (market open, market close, specific times)

Users can register functions to be called at specific times during the simulation using the `schedule_function` API.

```mermaid
graph TD
    subgraph "Event Rules"
        DR["Date Rules"]
        TR["Time Rules"]
        CR["Combined Rules"]
    end
    
    subgraph "Event Management"
        EM["EventManager"]
        EV["Events"]
    end
    
    subgraph "User Interface"
        SF["schedule_function()"]
        CB["User Callbacks"]
    end
    
    DR -->|"combined with"| CR
    TR -->|"combined with"| CR
    
    SF -->|"registers"| EM
    CB -->|"registered as"| EV
    
    EM -->|"manages"| EV
    CR -->|"triggers"| EV
    EV -->|"executes"| CB
```

Sources: [zipline/algorithm.py:884-961](). [zipline/utils/events.py]().

## Running an Algorithm

Zipline provides a straightforward API for running algorithms:

1. Define algorithm functions (`initialize`, `handle_data`, etc.)
2. Configure simulation parameters (start/end dates, capital base, etc.)
3. Create a `TradingAlgorithm` instance
4. Call `run()` to execute the simulation

The `run_algorithm` function in `zipline.utils.run_algo` provides a simplified interface for this process.

```mermaid
graph TD
    subgraph "User Code"
        INI["initialize()"]
        HDL["handle_data()"]
        BTS["before_trading_start()"]
        ANL["analyze()"]
    end
    
    subgraph "Runtime"
        RA["run_algorithm()"]
        TAI["TradingAlgorithm instance"]
        RUN["run()"]
    end
    
    subgraph "Data"
        DB["Data Bundle"]
        DP["DataPortal"]
    end
    
    INI -->|"passed to"| RA
    HDL -->|"passed to"| RA
    BTS -->|"passed to"| RA
    ANL -->|"passed to"| RA
    
    RA -->|"creates"| TAI
    DB -->|"loaded by"| RA
    RA -->|"creates"| DP
    
    TAI -->|"calls"| RUN
    RUN -->|"returns"| PERF["Performance DataFrame"]
```

Sources: [zipline/utils/run_algo.py:296-410](). [zipline/__main__.py:148-321]().

## Benchmark Processing

Zipline includes functionality for comparing algorithm performance against a benchmark:

- `BenchmarkSource`: Provides benchmark returns for performance comparison
- `BenchmarkSpec`: Configures benchmark parameters including benchmark asset, returns file, or symbol

Benchmarks can be specified as an asset, a returns series, or disabled entirely.

Sources: [zipline/sources/benchmark_source.py:25-296](). [zipline/utils/run_algo.py:413-510]().

## Design Philosophy

Zipline follows several key design principles:

1. **Immutable financial objects**: Portfolio, Account, and Position objects cannot be modified directly to maintain integrity
2. **Separation of concerns**: Clear separation between data access, algorithm logic, and execution
3. **Event-driven architecture**: Algorithms respond to market events rather than actively polling data
4. **Extensibility**: Core components can be extended or replaced to customize behavior

These principles ensure that Zipline provides a robust and extensible platform for developing and testing trading strategies.

Sources: [zipline/protocol.py:24-47](). [zipline/algorithm.py:149-487]().

---

# Page: TradingAlgorithm and Simulation Lifecycle

# TradingAlgorithm and Simulation Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_algorithm.py](tests/test_algorithm.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_finance.py](tests/test_finance.py)
- [zipline/__main__.py](zipline/__main__.py)
- [zipline/algorithm.py](zipline/algorithm.py)
- [zipline/data/__init__.py](zipline/data/__init__.py)
- [zipline/data/benchmarks.py](zipline/data/benchmarks.py)
- [zipline/data/loader.py](zipline/data/loader.py)
- [zipline/examples/__init__.py](zipline/examples/__init__.py)
- [zipline/finance/metrics/metric.py](zipline/finance/metrics/metric.py)
- [zipline/gens/tradesimulation.py](zipline/gens/tradesimulation.py)
- [zipline/sources/benchmark_source.py](zipline/sources/benchmark_source.py)
- [zipline/test_algorithms.py](zipline/test_algorithms.py)
- [zipline/utils/run_algo.py](zipline/utils/run_algo.py)

</details>



This document describes the core components and lifecycle of the Zipline trading simulation system. It focuses on the `TradingAlgorithm` class which serves as the central control mechanism, and the `AlgorithmSimulator` which drives the simulation forward. For information about portfolio management and positions, see [Portfolio, Account, and Positions](#2.2). For information about data access, see [DataPortal and Data Access](#2.4).

## Core Components

The Zipline simulation system revolves around several key classes, with the `TradingAlgorithm` class serving as the central component that users extend to implement their trading strategies.

```mermaid
classDiagram
    class TradingAlgorithm {
        +portfolio
        +blotter
        +data_portal
        +initialize()
        +handle_data()
        +before_trading_start()
        +analyze()
        +run()
    }
    class AlgorithmSimulator {
        +transform()
        +get_simulation_dt()
    }
    class SimulationParameters {
        +start_session
        +end_session
        +capital_base
        +data_frequency
    }
    class DataPortal {
        +get_spot_value()
        +get_history_window()
    }
    class SimulationBlotter {
        +order()
        +get_transactions()
    }
    class MetricsTracker {
        +process_transaction()
        +process_order()
    }
    class EventManager {
        +add_event()
        +handle_data()
    }
    class BenchmarkSource {
        +get_value()
        +daily_returns()
    }
    
    TradingAlgorithm --> SimulationParameters : "uses"
    TradingAlgorithm --> DataPortal : "accesses data through"
    TradingAlgorithm --> SimulationBlotter : "places orders via"
    TradingAlgorithm --> MetricsTracker : "tracks performance with"
    TradingAlgorithm --> EventManager : "schedules events with"
    AlgorithmSimulator --> TradingAlgorithm : "drives"
    AlgorithmSimulator --> BenchmarkSource : "uses for benchmark"
```

Sources: [zipline/algorithm.py:150-487](), [zipline/gens/tradesimulation.py:34-95]()

## Algorithm Construction

The `TradingAlgorithm` class is instantiated with a variety of parameters that define the simulation environment:

```mermaid
flowchart TB
    subgraph "TradingAlgorithm Initialization"
        a1["Algorithm Creation"] --> a2["Load Data Portal"]
        a2 --> a3["Initialize Sim Parameters"]
        a3 --> a4["Initialize Engine"]
        a4 --> a5["Initialize Blotter"]
        a5 --> a6["Set Callbacks"]
    end
    
    subgraph "User-Defined Callbacks"
        b1["initialize(context)"]
        b2["handle_data(context, data)"]
        b3["before_trading_start(context, data)"]
        b4["analyze(context, results)"]
    end
    
    a6 -.-> b1
    a6 -.-> b2
    a6 -.-> b3
    a6 -.-> b4
    
    subgraph "Simulation Execution"
        c1["Run Method"] --> c2["Create Generator"]
        c2 --> c3["Iterate Through Events"]
        c3 --> c4["Process Results"]
        c4 --> c5["Call analyze()"]
    end
```

Sources: [zipline/algorithm.py:218-409](), [zipline/utils/run_algo.py:386-410]()

The constructor of `TradingAlgorithm` takes either:

1. Callback functions (`initialize`, `handle_data`, `before_trading_start`, `analyze`) directly
2. An algorithm script as a string, from which the callbacks are extracted

These callback functions will be invoked at appropriate times during the simulation.

## Simulation Lifecycle

The simulation lifecycle is driven by the `AlgorithmSimulator` class. It is created by the `TradingAlgorithm` and is responsible for generating events in chronological order and calling the appropriate methods of the algorithm.

```mermaid
sequenceDiagram
    participant User
    participant run_algorithm as run_algorithm API
    participant TradingAlgo as TradingAlgorithm
    participant AlgoSim as AlgorithmSimulator
    participant DataPortal
    participant Blotter
    
    User->>run_algorithm: run_algorithm(params)
    run_algorithm->>TradingAlgo: Create TradingAlgorithm
    TradingAlgo->>TradingAlgo: initialize simulation
    
    TradingAlgo->>AlgoSim: Create AlgorithmSimulator
    TradingAlgo->>AlgoSim: get_generator()
    
    loop For Each Day
        AlgoSim->>TradingAlgo: SESSION_START event
        TradingAlgo->>DataPortal: Fetch data
        
        AlgoSim->>TradingAlgo: BEFORE_TRADING_START_BAR event
        TradingAlgo->>TradingAlgo: before_trading_start()
        
        loop For Each Bar
            AlgoSim->>TradingAlgo: BAR event
            TradingAlgo->>DataPortal: Get current data
            TradingAlgo->>TradingAlgo: handle_data()
            TradingAlgo->>Blotter: Place orders
            Blotter-->>TradingAlgo: Return transactions
            AlgoSim->>TradingAlgo: MINUTE_END event (if minute data)
        end
        
        AlgoSim->>TradingAlgo: SESSION_END event
        TradingAlgo->>TradingAlgo: Validate account controls
        AlgoSim-->>TradingAlgo: Yield performance data
    end
    
    TradingAlgo->>TradingAlgo: analyze()
    TradingAlgo-->>run_algorithm: Return performance DataFrame
    run_algorithm-->>User: Return results
```

Sources: [zipline/algorithm.py:621-654](), [zipline/gens/tradesimulation.py:97-236]()

The simulation lifecycle consists of the following steps:

1. **Initialization**:
   - The `TradingAlgorithm` is constructed with simulation parameters, data sources, and callback functions
   - The algorithm's `initialize` method is called to set up the initial state

2. **Simulation Execution**:
   - The `AlgorithmSimulator` generates events in chronological order
   - For each day:
     - Session start event: The simulator performs start-of-day initialization
     - Before trading start event: The algorithm's `before_trading_start` method is called
     - Bar events: For each time bar (minute or day), the algorithm's `handle_data` method is called
     - Session end event: The simulator performs end-of-day cleanup and validation

3. **Finalization**:
   - After all events are processed, the algorithm's `analyze` method is called with the performance results
   - The final performance DataFrame is returned

## Key Event Types

The `AlgorithmSimulator` generates different types of events during the simulation:

| Event Type | Description | Action |
|------------|-------------|--------|
| `SESSION_START` | Start of a trading day | Initialize daily tracking variables |
| `BEFORE_TRADING_START_BAR` | Before market open | Call algorithm's `before_trading_start` method |
| `BAR` | A time bar (minute or day) | Call algorithm's `handle_data` method |
| `MINUTE_END` | End of a minute bar | Generate minute performance metrics |
| `SESSION_END` | End of a trading day | Generate daily performance metrics |

Sources: [zipline/gens/tradesimulation.py:203-236]()

## Algorithm Execution Context

Zipline provides a rich context for algorithm execution. The main interfaces available to algorithms are:

### Data Access

The `BarData` object is passed to `handle_data` and `before_trading_start` and provides access to current and historical market data:

```python
def handle_data(context, data):
    # Get current price
    current_price = data.current(symbol('AAPL'), 'price')
    
    # Get historical prices
    price_history = data.history(symbol('AAPL'), 'price', 10, '1d')
```

### Order Placement

Orders can be placed through the algorithm's API methods, which ultimately go through the `Blotter`:

```python
def handle_data(context, data):
    # Place an order for 100 shares
    order(symbol('AAPL'), 100)
    
    # Get open orders
    open_orders = get_open_orders()
```

### Portfolio State

The algorithm has access to its portfolio state through the `context.portfolio` object:

```python
def handle_data(context, data):
    # Check portfolio value
    portfolio_value = context.portfolio.portfolio_value
    
    # Check position
    if symbol('AAPL') in context.portfolio.positions:
        position = context.portfolio.positions[symbol('AAPL')]
        current_shares = position.amount
```

Sources: [zipline/algorithm.py:452-454](), [zipline/protocol.py]()

## Order Processing Flow

When an order is placed, it goes through several steps before it results in a transaction:

```mermaid
flowchart TD
    subgraph "Order Creation"
        a1["Algorithm calls order()"] --> a2["Create order object"]
        a2 --> a3["Add to blotter"]
    end
    
    subgraph "Order Processing"
        b1["Every bar"] --> b2["Check open orders"]
        b2 --> b3["Apply slippage model"]
        b3 --> b4["Apply volume constraints"]
        b4 --> b5["Generate transactions"]
    end
    
    subgraph "Trade Impact"
        c1["Process transactions"] --> c2["Update positions"]
        c2 --> c3["Calculate performance metrics"]
    end
    
    a3 --> b1
    b5 --> c1
```

Sources: [zipline/algorithm.py:117-139](), [zipline/gens/tradesimulation.py:114-144]()

## Performance Tracking

The `MetricsTracker` class is responsible for tracking the performance of the algorithm:

```mermaid
flowchart TD
    subgraph "Performance Tracking"
        a1["Process transactions"] --> a2["Update positions"]
        a2 --> a3["Calculate returns"]
        a3 --> a4["Update performance metrics"]
    end
    
    subgraph "Performance Metrics"
        b1["Returns"] 
        b2["Portfolio value"]
        b3["Benchmark comparison"]
        b4["Risk metrics"]
    end
    
    a4 --> b1
    a4 --> b2
    a4 --> b3
    a4 --> b4
```

Sources: [zipline/algorithm.py:571-572](), [zipline/finance/metrics/]()

## Running a Simulation

There are two main ways to run a Zipline simulation:

1. Using the command-line interface:

```
zipline run --algofile my_algorithm.py --start 2015-01-01 --end 2016-01-01
```

2. Using the Python API:

```python
from zipline.api import order, symbol
from zipline.utils.run_algo import run_algorithm
import pandas as pd

def initialize(context):
    pass

def handle_data(context, data):
    order(symbol('AAPL'), 10)

run_algorithm(
    start=pd.Timestamp('2015-01-01', tz='utc'),
    end=pd.Timestamp('2016-01-01', tz='utc'),
    initialize=initialize,
    handle_data=handle_data,
    capital_base=100000
)
```

Sources: [zipline/utils/run_algo.py:296-383](), [zipline/__main__.py:118-321]()

## Custom Algorithm Implementation

Users typically implement their trading strategies by defining the callback functions that are called during the simulation:

```python
def initialize(context):
    # Called once at the start of the simulation
    # Use this to set up any state or schedule any events
    context.asset = symbol('AAPL')
    
def before_trading_start(context, data):
    # Called before each trading day
    # Use this to prepare for the trading day, e.g., run a pipeline
    pass
    
def handle_data(context, data):
    # Called for each time bar (minute or day)
    # This is where most trading logic goes
    current_price = data.current(context.asset, 'price')
    if current_price > 150:
        order(context.asset, -10)
    elif current_price < 140:
        order(context.asset, 10)
    
def analyze(context, results):
    # Called at the end of the simulation with the performance results
    # Use this to analyze the results
    import matplotlib.pyplot as plt
    results.portfolio_value.plot()
    plt.show()
```

Sources: [zipline/test_algorithms.py:325-420](), [zipline/examples/]()

## Error Handling and Edge Cases

Zipline handles various error cases during simulation:

1. **Order Validation**: Orders are validated for various conditions (e.g., ordering a delisted asset)
2. **Account Controls**: Account controls can be set to limit leverage, position size, etc.
3. **Trading Controls**: Trading controls can be set to limit order size, order count, etc.

```python
# Adding an account control to limit leverage
context.account_controls = [MaxLeverage(1.5)]

# Adding a trading control to limit position size
context.trading_controls = [MaxPositionSize(asset=symbol('AAPL'), max_shares=1000)]
```

Sources: [zipline/algorithm.py:243-247](), [zipline/finance/controls.py]()

## Conclusion

The `TradingAlgorithm` and simulation lifecycle in Zipline provide a flexible framework for implementing and testing trading strategies. By understanding the key components and how they interact, you can more effectively develop and debug your trading algorithms.

---

# Page: Portfolio, Account, and Positions

# Portfolio, Account, and Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zipline/finance/trading.py](zipline/finance/trading.py)
- [zipline/protocol.py](zipline/protocol.py)

</details>



## Purpose and Scope

This document describes how Zipline tracks portfolio state during algorithm simulations, including positions, cash balances, and performance metrics. The portfolio system provides a read-only view of the current state of a simulated trading account, which algorithms can use to make decisions and track performance.

The portfolio system consists of three main components:
- **Portfolio**: Tracks overall portfolio value, cash, and positions
- **Account**: Provides additional accounting metrics like leverage and margin requirements
- **Positions**: Maintains information about current holdings for each asset

For information about order management and execution, see [Blotter and Order Management](#4.1).

## Overview of Portfolio Components

```mermaid
classDiagram
    class Portfolio {
        +float cash
        +float starting_cash
        +float portfolio_value
        +float positions_value
        +float positions_exposure
        +float pnl
        +float returns
        +float cash_flow
        +Positions positions
        +current_portfolio_weights()
    }
    
    class Account {
        +float settled_cash
        +float buying_power
        +float equity_with_loan
        +float total_positions_value
        +float total_positions_exposure
        +float initial_margin_requirement
        +float maintenance_margin_requirement
        +float leverage
        +float net_leverage
        +float net_liquidation
    }
    
    class Positions {
        +__missing__(key)
    }
    
    class Position {
        +Asset asset
        +int amount
        +float cost_basis
        +float last_sale_price
        +Timestamp last_sale_date
    }
    
    class InnerPosition {
        +Asset asset
        +int amount
        +float cost_basis
        +float last_sale_price
        +Timestamp last_sale_date
    }
    
    class MutableView {
        +__getattr__(attr)
        +__setattr__(attr, value)
    }
    
    Portfolio "1" --o "1" Positions : contains
    Positions "1" --o "*" Position : contains
    Position "1" --* "1" InnerPosition : wraps
    Portfolio --* MutableView : uses
    Account --* MutableView : uses
```

Sources: [zipline/protocol.py:163-246](), [zipline/protocol.py:248-305](), [zipline/protocol.py:308-365](), [zipline/protocol.py:396-410](), [zipline/protocol.py:24-46]()

## Immutability and State Management

A key characteristic of the Portfolio, Account, and Position classes is their immutability from the algorithm's perspective. While their internal state changes throughout the simulation, user algorithms cannot directly modify their attributes.

```mermaid
flowchart LR
    subgraph "User Algorithm"
        UA["User Code"]
    end
    
    subgraph "Zipline Core"
        TradingAlgorithm["TradingAlgorithm"]
        Blotter["Blotter"]
        MV["MutableView"]
    end
    
    subgraph "Portfolio State"
        Portfolio["Portfolio"]
        Account["Account"]
        Positions["Positions"]
    end
    
    UA -->|"read only access"| Portfolio
    UA -->|"read only access"| Account
    UA -->|"read only access"| Positions
    
    TradingAlgorithm -->|"updates via"| MV
    MV -->|"modifies"| Portfolio
    MV -->|"modifies"| Account
    Blotter -->|"updates positions"| Positions
```

Sources: [zipline/protocol.py:204-205](), [zipline/protocol.py:276-277](), [zipline/protocol.py:334-335]()

## The Portfolio Class

The Portfolio class represents the current state of a trading account, tracking portfolio value, cash, and positions.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| cash | float | Current cash balance |
| starting_cash | float | Initial cash balance at simulation start |
| portfolio_value | float | Total portfolio value (cash + positions value) |
| positions_value | float | Total market value of all held positions |
| positions_exposure | float | Total exposure from all held positions |
| pnl | float | Current profit and loss |
| returns | float | Current returns as a percentage |
| positions | Positions | Dictionary-like object of current positions |

### Portfolio Creation and Initialization

The Portfolio object is initialized with a starting date and capital base, which is used to set the initial cash balance and portfolio value.

```mermaid
sequenceDiagram
    participant SimParams as SimulationParameters
    participant TradingAlgorithm
    participant Portfolio
    
    SimParams->>SimParams: Set capital_base
    TradingAlgorithm->>Portfolio: Initialize with capital_base
    Portfolio->>Portfolio: Set starting_cash = capital_base
    Portfolio->>Portfolio: Set cash = capital_base
    Portfolio->>Portfolio: Set portfolio_value = capital_base
    Portfolio->>Portfolio: Initialize positions = Positions()
```

Sources: [zipline/protocol.py:187-197](), [zipline/finance/trading.py:28-36]()

### Portfolio Analysis Methods

The Portfolio class provides methods to analyze the current state of the portfolio:

- `current_portfolio_weights()`: Returns the weight of each position in the portfolio based on its market value relative to the total portfolio value.

Sources: [zipline/protocol.py:227-245]()

## The Account Class

The Account class provides more detailed accounting metrics that would typically be available from a brokerage account.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| settled_cash | float | Cash that has settled and is available for trading |
| buying_power | float | Amount available for trading (defaults to infinity) |
| equity_with_loan | float | Equity with loan value |
| total_positions_value | float | Total value of all positions |
| total_positions_exposure | float | Total exposure from all positions |
| initial_margin_requirement | float | Required initial margin |
| maintenance_margin_requirement | float | Required maintenance margin |
| leverage | float | Total leverage ratio |
| net_leverage | float | Net leverage ratio |
| net_liquidation | float | Net liquidation value |

Sources: [zipline/protocol.py:248-305]()

## Positions and Position Objects

The Position class represents a holding in a specific asset, while the Positions class is a dictionary-like collection of all current positions.

### Position Class

Each Position object is a read-only wrapper around an `InnerPosition` object, which contains the actual position data.

| Attribute | Type | Description |
|-----------|------|-------------|
| asset | Asset | The asset being held |
| amount | int | Number of shares or contracts (negative for short positions) |
| cost_basis | float | Average price paid per share/contract |
| last_sale_price | float | Most recent price for the asset |
| last_sale_date | Timestamp | Date/time of the most recent price update |

Sources: [zipline/protocol.py:308-365]()

### Positions Collection

The Positions class is a dictionary-like collection that maps assets to Position objects. It includes special handling to provide backward compatibility for algorithms that use integer SIDs instead of Asset objects.

```mermaid
flowchart LR
    subgraph "Positions Dict"
        Positions["Positions"]
    end
    
    subgraph "Position Objects"
        Position1["Position for Asset1"]
        Position2["Position for Asset2"]
        Position3["Position for Asset3"]
    end
    
    subgraph "InnerPosition Objects"
        InnerPos1["InnerPosition for Asset1"]
        InnerPos2["InnerPosition for Asset2"]
        InnerPos3["InnerPosition for Asset3"]
    end
    
    Positions -->|"Asset1"| Position1
    Positions -->|"Asset2"| Position2
    Positions -->|"Asset3"| Position3
    
    Position1 -->|"wraps"| InnerPos1
    Position2 -->|"wraps"| InnerPos2
    Position3 -->|"wraps"| InnerPos3
```

Sources: [zipline/protocol.py:396-410]()

## Portfolio State Updates During Simulation

During a simulation, the portfolio state is updated as orders are executed and market data changes:

```mermaid
sequenceDiagram
    participant Algorithm as TradingAlgorithm
    participant Blotter
    participant Metrics as PerformanceTracker
    participant Portfolio
    participant Positions
    participant Account
    
    Algorithm->>Blotter: Place order
    Blotter->>Blotter: Process order (slippage, commission)
    Blotter->>Blotter: Generate transaction
    Blotter->>Metrics: Record transaction
    Metrics->>Portfolio: Update cash (via MutableView)
    Metrics->>Positions: Update position
    Metrics->>Portfolio: Update positions_value
    Metrics->>Portfolio: Update portfolio_value
    Metrics->>Portfolio: Update pnl and returns
    Metrics->>Account: Update margin metrics
    Metrics->>Account: Update leverage metrics
```

Sources: [zipline/protocol.py:24-46]()

## Using Portfolio Information in Algorithms

User algorithms can access the portfolio state through the `context.portfolio` and `context.account` attributes. For example:

```python
def handle_data(context, data):
    # Access portfolio information
    current_cash = context.portfolio.cash
    portfolio_value = context.portfolio.portfolio_value
    
    # Check specific positions
    position = context.portfolio.positions[asset]
    shares_held = position.amount
    average_cost = position.cost_basis
    
    # Access account information
    leverage = context.account.leverage
    buying_power = context.account.buying_power
    
    # Make trading decisions based on portfolio state
    if context.portfolio.cash > 10000 and context.account.leverage < 1.5:
        # Place orders...
```

## System Implementation Details

### MutableView Mechanism

The Portfolio, Account, and Positions objects appear immutable to user algorithms but need to be updated internally by Zipline. This is accomplished through the `MutableView` class:

1. The actual Portfolio and Account objects are wrapped in a MutableView
2. The MutableView intercepts attribute access and redirects it to the wrapped object
3. User code receives direct references to the objects but attempts to modify them are blocked
4. Internal Zipline code can update the objects through the MutableView

Sources: [zipline/protocol.py:24-46](), [zipline/protocol.py:187-197](), [zipline/protocol.py:257-267]()

### Position Implementation

The Position class uses a clever design to maintain immutability while allowing internal updates:

1. The actual position data is stored in an InnerPosition object
2. The Position object visible to user code is a read-only wrapper
3. Zipline internally updates the InnerPosition
4. The Position wrapper reflects these updates but prevents direct modification

Sources: [zipline/protocol.py:308-335]()

### Deprecated Dictionary Access

For backward compatibility, the Portfolio, Account, and Position classes support dictionary-style access (e.g., `portfolio['cash']`), but this usage is deprecated in favor of attribute access (e.g., `portfolio.cash`).

Sources: [zipline/protocol.py:213-225](), [zipline/protocol.py:285-304](), [zipline/protocol.py:357-364]()

---

# Page: Asset System

# Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/example_data.tar.gz](tests/resources/example_data.tar.gz)
- [tests/test_assets.py](tests/test_assets.py)
- [zipline/assets/__init__.py](zipline/assets/__init__.py)
- [zipline/assets/_assets.pyx](zipline/assets/_assets.pyx)
- [zipline/assets/asset_db_migrations.py](zipline/assets/asset_db_migrations.py)
- [zipline/assets/asset_db_schema.py](zipline/assets/asset_db_schema.py)
- [zipline/assets/asset_writer.py](zipline/assets/asset_writer.py)
- [zipline/assets/assets.py](zipline/assets/assets.py)
- [zipline/assets/exchange_info.py](zipline/assets/exchange_info.py)
- [zipline/assets/futures.py](zipline/assets/futures.py)
- [zipline/assets/synthetic.py](zipline/assets/synthetic.py)
- [zipline/errors.py](zipline/errors.py)

</details>



The Asset System in Zipline provides the foundational infrastructure for representing financial instruments, such as equities and futures contracts. It is responsible for creating, storing, retrieving, and managing metadata for all tradable assets within the platform. This system ensures consistent and efficient access to asset information throughout the backtest lifecycle.

For information about accessing market data for assets, see [DataPortal and Data Access](#2.4).

## Overview

The Asset System centers around two key concepts:

1. **Asset representations**: Classes like `Asset`, `Equity`, and `Future` that model financial instruments
2. **Asset lookup**: The `AssetFinder` which serves as the central registry for resolving assets by various identifiers

```mermaid
graph TD
    subgraph "Asset System"
        Asset["Asset (Base Class)"] --> Equity["Equity"]
        Asset --> Future["Future"]
        Future --> CF["ContinuousFuture"]
        
        AF["AssetFinder"] --> |"resolves"| Asset
        AF --> |"reads from"| AssetDB["Asset Database"]
        
        AssetWriter["AssetDBWriter"] --> |"writes to"| AssetDB
        
        AF --> |"builds"| OwnershipMap["Symbol Ownership Maps"]
        AF --> |"uses"| EI["ExchangeInfo"]
    end
    
    subgraph "External Systems"
        DP["DataPortal"] --> |"uses"| AF
        Algo["TradingAlgorithm"] --> |"uses"| AF
        Blotter["Blotter"] --> |"uses"| AF
    end
```

Sources: [zipline/assets/assets.py:1-276](). [zipline/assets/_assets.pyx:1-45](). [zipline/assets/asset_writer.py:1-60]().

## Core Asset Classes

The Asset System defines a hierarchy of classes representing different types of financial instruments.

### Asset Base Class

The `Asset` class serves as the base class for all financial instruments in Zipline. It encapsulates the fundamental properties common to all assets:

```
Asset
├── sid: Integer identifier (unique)
├── symbol: Current ticker symbol
├── asset_name: Full name of the asset
├── exchange_info: ExchangeInfo object
├── start_date: First date the asset existed
├── end_date: Last date the asset existed
├── first_traded: First date the asset was traded
└── auto_close_date: Date for automatic position closure
```

Assets are uniquely identified by their `sid` (security identifier) and can be directly compared with integers:

```python
# Assets can be used as dictionary keys and compared directly with integers
asset = Asset(100, exchange_info=some_exchange)
assert asset == 100
assert int(asset) == 100
assert {asset: 'value'} == {100: 'value'}
```

Sources: [zipline/assets/_assets.pyx:42-227](). [tests/test_assets.py:306-426]().

### Equity Class

The `Equity` class represents stocks and shares of companies. It inherits all properties from `Asset` without adding additional fields.

Sources: [zipline/assets/_assets.pyx:264-302]().

### Future Class

The `Future` class represents futures contracts. It extends `Asset` with additional properties specific to futures:

```
Future (extends Asset)
├── [All Asset properties]
├── root_symbol: Base symbol for the futures contract
├── notice_date: Date when delivery notice is issued
└── expiration_date: Date when the contract expires
```

The `auto_close_date` for futures is typically set to the earlier of `notice_date` or `expiration_date` if both are specified.

Sources: [zipline/assets/_assets.pyx:305-404](). [tests/test_assets.py:428-518]().

### ContinuousFuture Class

The `ContinuousFuture` class represents a synthetic futures instrument that automatically rolls from one contract to the next according to a specific rule:

```
ContinuousFuture
├── sid: Synthetic security identifier
├── root_symbol: The underlying futures root
├── offset: Integer indicating which contract to use (0=nearest)  
├── roll_style: How to determine contract rolls ('volume', 'calendar')
└── adjustment_style: How to adjust prices across rolls ('add', 'div', None)
```

ContinuousFuture SIDs are encoded by packing the root symbol, offset, roll style, and adjustment style into a 64-bit integer.

Sources: [zipline/assets/assets.py:228-270]().

## Asset Finder

The `AssetFinder` is the central registry for assets and provides methods to lookup assets by different identifiers. It connects to an SQLite database containing asset metadata.

```mermaid
graph TD
    subgraph "Core Asset Finder Components"
        AF["AssetFinder"] --> |"maintains"| AssetCache["Asset Cache"]
        AF --> |"reads"| AssetDB[(Asset Database)]
        AF --> |"builds"| SymbolOwnership["Symbol Ownership Maps"]
        AF --> |"uses"| ExInfo["Exchange Info Map"]
    end
    
    subgraph "Lookup Methods"
        LookupSymbol["lookup_symbol()"] --> AF
        LookupSymbols["lookup_symbols()"] --> AF
        LookupFuture["lookup_future_symbol()"] --> AF
        LookupGeneric["lookup_generic()"] --> AF
        RetrieveAsset["retrieve_asset()"] --> AF
        RetrieveAll["retrieve_all()"] --> AF
    end
    
    subgraph "Asset Type Handling" 
        AF --> |"handles"| EquityLookup["Equity Lookups"]
        AF --> |"handles"| FutureLookup["Future Lookups"]
        AF --> |"handles"| CFLookup["ContinuousFuture Creation"]
    end
```

### Key Responsibilities

1. **Asset Lookup**: Find assets by symbol, SID, or other identifiers
2. **Symbol Resolution**: Handle cases where multiple assets used the same symbol at different times
3. **Asset Caching**: Maintain cache of frequently accessed assets for performance
4. **Type Routing**: Determine the appropriate asset type for a given SID

### Lookup Methods

The AssetFinder provides several methods for looking up assets:

- `lookup_symbol(symbol, as_of_date, fuzzy=False, country_code=None)`: Find an equity by symbol
- `lookup_symbols(symbols, as_of_date, fuzzy=False, country_code=None)`: Find multiple equities by symbol
- `lookup_future_symbol(symbol)`: Find a future contract by symbol
- `retrieve_asset(sid, default_none=False)`: Get any asset by SID
- `retrieve_all(sids, default_none=False)`: Get multiple assets by SID

Sources: [zipline/assets/assets.py:276-533](). [zipline/assets/assets.py:958-1026](). [zipline/assets/assets.py:1082-1113]().

### Symbol Resolution

One of the key challenges in financial data is that symbols can change over time (due to mergers, acquisitions, etc.) and can be reused for different companies. The `AssetFinder` handles this through the concept of "ownership periods":

```mermaid
flowchart LR
    subgraph "Symbol Lookup Process"
        direction TB
        Input["Symbol + Date"] --> Split["Split into Company/Share Class"]
        Split --> Lookup["Lookup in Ownership Map"]
        Lookup --> Filter["Filter by Date Range"]
        Filter --> Result["Return Matching Asset"]
    end
    
    subgraph "Ownership Periods"
        direction TB
        OP1["Company A owns ABC: 2010-2015"]
        OP2["Company B owns ABC: 2016-2020"]
        OP3["Company C owns ABC: 2021-Present"]
    end
    
    Input -.-> OP1
    Input -.-> OP2
    Input -.-> OP3
```

The ownership maps are built when the AssetFinder is initialized:

1. `symbol_ownership_map`: Maps (company_symbol, share_class_symbol) tuples to a list of ownership periods
2. `fuzzy_symbol_ownership_map`: Similar but allows for fuzzy matching of symbols with different delimiters (e.g., 'BRK.A' vs 'BRK_A')
3. `symbol_ownership_maps_by_country_code`: Separate maps for each country code

Sources: [zipline/assets/assets.py:329-390](). [zipline/assets/assets.py:745-880](). [tests/test_assets.py:632-743]().

## Asset Database Schema

The Asset System uses a SQLite database to store asset metadata. The database schema consists of several tables:

```mermaid
erDiagram
    exchanges ||--o{ equities : "lists"
    exchanges ||--o{ futures_contracts : "lists"
    exchanges ||--o{ futures_root_symbols : "contains"
    
    equities ||--o{ equity_symbol_mappings : "has"
    equities ||--o{ equity_supplementary_mappings : "has"
    
    futures_root_symbols ||--o{ futures_contracts : "has"
    
    asset_router ||--o{ equities : "routes to"
    asset_router ||--o{ futures_contracts : "routes to"
    
    exchanges {
        string exchange PK
        string canonical_name
        string country_code
    }
    
    equities {
        int sid PK
        string asset_name
        int start_date
        int end_date
        int first_traded
        int auto_close_date
        string exchange FK
    }
    
    equity_symbol_mappings {
        int id PK
        int sid FK
        string symbol
        string company_symbol
        string share_class_symbol
        int start_date
        int end_date
    }
    
    futures_contracts {
        int sid PK
        string symbol
        string root_symbol FK
        string asset_name
        int start_date
        int end_date
        int first_traded
        string exchange FK
        int notice_date
        int expiration_date
        int auto_close_date
        float multiplier
        float tick_size
    }
    
    futures_root_symbols {
        string root_symbol PK
        int root_symbol_id
        string sector
        string description
        string exchange FK
    }
    
    asset_router {
        int sid PK
        string asset_type
    }
    
    version_info {
        int id PK
        int version
    }
```

### Key Tables

1. **exchanges**: Information about trading venues
2. **equities**: Base information for equity assets
3. **equity_symbol_mappings**: Historical symbol mappings for equities
4. **futures_contracts**: Base information for futures contracts
5. **futures_root_symbols**: Information about futures root symbols
6. **asset_router**: Maps SIDs to asset types
7. **version_info**: Tracks the database schema version

The database uses integer timestamps (nanoseconds since epoch) for all date fields to avoid timezone issues.

Sources: [zipline/assets/asset_db_schema.py:1-201](). [zipline/assets/asset_writer.py:60-167]().

## Writing Assets to the Database

The `AssetDBWriter` provides functionality to write asset data to the database:

```mermaid
flowchart TD
    Input["Asset Data\n(DataFrame)"] --> Writer["AssetDBWriter"]
    Writer --> Validate["Validate Data"]
    Validate --> Format["Format Data"]
    Format --> WriteToDB["Write to Database"]
    
    subgraph "Data Validation"
        CheckSymbols["Check Symbol Uniqueness"]
        ValidateFields["Apply Default Values"]
        ConvertDates["Convert Timestamps"]
    end
    
    Validate --> CheckSymbols
    Validate --> ValidateFields
    Validate --> ConvertDates
```

The writer supports several methods:

1. `write()`: Writes assets with basic validation and formatting
2. `write_direct()`: Lower-level method for writing pre-formatted data

Data for each asset type is validated and default values are applied for missing fields.

Sources: [zipline/assets/asset_writer.py:442-669](). [zipline/assets/asset_writer.py:669-813]().

### Symbol Mapping Validation

One important aspect of the asset writing process is ensuring that symbol mappings don't create ambiguity. The `AssetDBWriter` checks that there are no cases where the same symbol refers to multiple assets simultaneously in the same country:

```python
# Example of ambiguous symbols that would be rejected
#   Symbol ABC maps to SID 1 from 2010-01-01 to 2015-01-01
#   Symbol ABC maps to SID 2 from 2014-01-01 to 2020-01-01
#   These would be rejected due to the overlap from 2014-2015
```

Sources: [zipline/assets/asset_writer.py:271-332]().

## Exchange Information

The `ExchangeInfo` class represents trading venues:

```
ExchangeInfo
├── name: Full name (e.g., "NEW YORK STOCK EXCHANGE")
├── canonical_name: Short name (e.g., "NYSE")
└── country_code: ISO country code (e.g., "US")
```

Each `ExchangeInfo` instance can provide access to the appropriate trading calendar for that exchange, which defines trading days and hours.

Sources: [zipline/assets/exchange_info.py:1-68]().

## Asset System Usage

The Asset System is primarily used in three ways:

1. **During Initialization**: Assets are loaded and indexed by the `AssetFinder`
2. **During Algorithm Execution**: Assets are looked up by symbol or SID
3. **For Data Access**: The `DataPortal` uses the `AssetFinder` to resolve assets for data loading

### Example Usage Patterns

```python
# Initialization
finder = AssetFinder('sqlite:///assets.db')

# Lookup by symbol with date
asset = finder.lookup_symbol('AAPL', as_of_date=pd.Timestamp('2015-01-01'))

# Lookup by SID
asset = finder.retrieve_asset(24)

# Lookup multiple assets
assets = finder.retrieve_all([24, 25, 26])

# Create a continuous future
cf = finder.create_continuous_future('CL', 0, 'calendar', None)
```

Sources: [zipline/assets/assets.py:464-542](). [tests/test_assets.py:520-605]().

## Conclusion

The Asset System forms a critical part of Zipline's infrastructure, providing consistent representation and lookup of financial instruments. Its design offers flexibility to handle the complexities of real-world assets, such as changing symbols, different asset types, and exchange-specific details.

---

# Page: DataPortal and Data Access

# DataPortal and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_api_shim.py](tests/test_api_shim.py)
- [tests/test_bar_data.py](tests/test_bar_data.py)
- [tests/test_data_portal.py](tests/test_data_portal.py)
- [tests/test_history.py](tests/test_history.py)
- [zipline/_protocol.pyx](zipline/_protocol.pyx)
- [zipline/data/data_portal.py](zipline/data/data_portal.py)
- [zipline/testing/__init__.py](zipline/testing/__init__.py)
- [zipline/testing/core.py](zipline/testing/core.py)
- [zipline/testing/fixtures.py](zipline/testing/fixtures.py)
- [zipline/utils/factory.py](zipline/utils/factory.py)

</details>



## Introduction

The DataPortal in Zipline serves as the central interface for accessing all market data during a simulation. It provides a unified API for retrieving asset prices, volumes, and other market data for both current and historical time points. This component handles various data frequencies (minute and daily), supports different asset types (equities, futures, continuous futures), and applies proper adjustments for corporate actions such as splits and dividends.

For information about the underlying data storage formats and readers, see [Data Management](#5). For details on how assets are represented and resolved, see the [Asset System](#2.3).

## Architecture Overview

DataPortal orchestrates multiple components to provide seamless data access to trading algorithms:

```mermaid
graph TD
    Algorithm["Trading Algorithm"]
    BarData["BarData Interface"]
    DataPortal["DataPortal"]
    
    subgraph "Data Readers"
        EquityDaily["Equity Daily Reader"]
        EquityMinute["Equity Minute Reader"]
        FutureDaily["Future Daily Reader"] 
        FutureMinute["Future Minute Reader"]
    end
    
    subgraph "Supporting Components"
        AssetFinder["AssetFinder"]
        Calendar["TradingCalendar"]
        AdjustmentReader["AdjustmentReader"]
        HistoryLoader["History Loaders"]
    end
    
    Algorithm -->|uses| BarData
    BarData -->|delegates to| DataPortal
    
    DataPortal -->|reads from| EquityDaily
    DataPortal -->|reads from| EquityMinute
    DataPortal -->|reads from| FutureDaily
    DataPortal -->|reads from| FutureMinute
    
    DataPortal -->|resolves assets with| AssetFinder
    DataPortal -->|uses| Calendar
    DataPortal -->|applies| AdjustmentReader
    DataPortal -->|loads history with| HistoryLoader
```

Sources:
- [zipline/data/data_portal.py:100-297](). The DataPortal class definition and initialization.
- [zipline/testing/fixtures.py:53-67](). How DataPortal is configured in tests.
- [zipline/_protocol.pyx:135-437](). The BarData interface that algorithms use.

## DataPortal Initialization and Configuration

The DataPortal is initialized with references to various readers and supporting components:

```python
DataPortal(
    asset_finder,              # Resolves assets from identifiers
    trading_calendar,          # Provides session/minute information
    first_trading_day,         # First day with data
    equity_daily_reader=None,  # Daily equity data
    equity_minute_reader=None, # Minute equity data
    future_daily_reader=None,  # Daily futures data
    future_minute_reader=None, # Minute futures data
    adjustment_reader=None,    # Corporate action data
    last_available_session=None, # Last session with data
    last_available_minute=None,  # Last minute with data
)
```

During initialization, DataPortal performs several key setup operations:
1. Aligns all readers with the trading calendar
2. Creates dispatch readers for different asset types
3. Sets up history loaders for efficient data access
4. Initializes roll finders for continuous futures

### Reader Alignment and Dispatching

DataPortal ensures that all data readers operate on the same trading calendar. If a reader uses a different calendar, it's wrapped with a reindexing reader:

```mermaid
graph TD
    DataPortal["DataPortal"]
    
    DispatchMinute["AssetDispatchMinuteBarReader"]
    DispatchDaily["AssetDispatchSessionBarReader"]
    
    DataPortal -->|minute requests| DispatchMinute
    DataPortal -->|daily requests| DispatchDaily
    
    DispatchMinute -->|Equity requests| EquityMinute["Equity Minute Reader"]
    DispatchMinute -->|Future requests| FutureMinute["Future Minute Reader"]
    DispatchMinute -->|ContinuousFuture requests| CFMinute["ContinuousFuture Minute Reader"]
    
    DispatchDaily -->|Equity requests| EquityDaily["Equity Daily Reader"]
    DispatchDaily -->|Future requests| FutureDaily["Future Daily Reader"]
    DispatchDaily -->|ContinuousFuture requests| CFDaily["ContinuousFuture Daily Reader"]
```

Sources:
- [zipline/data/data_portal.py:141-297](). DataPortal initialization.
- [zipline/data/data_portal.py:300-320](). Reader alignment method.

## Key Data Access Methods

### get_spot_value

The primary method for getting current values of assets:

```python
def get_spot_value(self, assets, field, dt, data_frequency):
    """
    Get value(s) for the given asset(s) at the given dt.
    
    Parameters:
    -----------
    assets : Asset or iterable of Assets
    field : {'open', 'high', 'low', 'close', 'volume', 'price', 'last_traded'}
    dt : pd.Timestamp
    data_frequency : {'minute', 'daily'}
    
    Returns:
    --------
    float, int, or pd.Timestamp, or Series/DataFrame of same
    """
```

This method returns the value of the specified field for the given assets at the specified timestamp. It returns scalar values for single assets and fields, or pandas Series/DataFrames for multiple assets or fields.

### get_history_window

Retrieves historical data windows:

```python
def get_history_window(self, assets, end_dt, bar_count, frequency, field, data_frequency):
    """
    Get historical data for the given assets.
    
    Parameters:
    -----------
    assets : list of Assets
    end_dt : pd.Timestamp
    bar_count : int
    frequency : {'1d', '1m'}
    field : str
    data_frequency : {'daily', 'minute'}
    
    Returns:
    --------
    pd.DataFrame with assets as columns and timestamps as index
    """
```

This method returns a window of historical data, with proper handling of corporate actions and calendar alignment.

### get_adjustments

Retrieves adjustment factors for corporate actions:

```python
def get_adjustments(self, assets, field, dt, perspective_dt):
    """
    Get adjustment ratios for the period between dt and perspective_dt.
    
    Parameters:
    -----------
    assets : list of Assets
    field : str
    dt : pd.Timestamp
    perspective_dt : pd.Timestamp
    
    Returns:
    --------
    list of adjustment ratios
    """
```

This method returns a list of adjustment ratios that should be applied to normalize data from `dt` to `perspective_dt`.

Sources:
- [zipline/data/data_portal.py:475-538](). get_spot_value method.
- [zipline/data/data_portal.py:787-901](). get_history_window method.
- [zipline/data/data_portal.py:575-638](). get_adjustments method.

## Data Access Implementation Details

### Spot Value Retrieval

For spot values, DataPortal:
1. Determines if the request is for daily or minute data
2. Routes to the appropriate method (_get_daily_spot_value or _get_minute_spot_value)
3. Handles missing data according to field-specific rules:
   - Price fields: NaN for missing values, forward-fill for 'price'
   - Volume: 0 for missing values
   - Last_traded: pd.NaT for missing values

### History Window Retrieval

For history windows, DataPortal:
1. Determines the calendar days/minutes to include
2. Either uses daily data directly or aggregates minute data if needed
3. Applies adjustments based on corporate actions
4. Constructs a DataFrame with assets as columns and timestamps as index

### Adjustment Application

DataPortal handles three types of corporate actions:
1. **Splits**: Affect both price (divided by ratio) and volume (multiplied by ratio)
2. **Mergers**: Affect price only
3. **Dividends**: Affect price only

Each adjustment type has its own dictionary cache for efficient lookups.

Sources:
- [zipline/data/data_portal.py:691-776](). Minute and daily spot value retrieval.
- [zipline/data/data_portal.py:818-879](). History window data retrieval.
- [zipline/data/data_portal.py:575-638](). Adjustment handling.

## BarData: The Algorithm Interface

Trading algorithms don't interact with DataPortal directly. Instead, they use the BarData interface:

```mermaid
graph TD
    Algorithm["Trading Algorithm"]
    HandleData["handle_data(context, data)"]
    BTS["before_trading_start(context, data)"]
    
    Algorithm -->|implements| HandleData
    Algorithm -->|implements| BTS
    
    HandleData -->|receives| BarData["BarData (data parameter)"]
    BTS -->|receives| BarData
    
    subgraph "BarData API Methods"
        Current["data.current(assets, fields)"]
        History["data.history(assets, fields, bar_count, frequency)"]
        CanTrade["data.can_trade(asset)"]
        IsStale["data.is_stale(asset)"]
    end
    
    BarData -->|provides| Current
    BarData -->|provides| History
    BarData -->|provides| CanTrade
    BarData -->|provides| IsStale
    
    Current -->|calls| DataPortalSpot["DataPortal.get_spot_value()"]
    History -->|calls| DataPortalHistory["DataPortal.get_history_window()"]
    CanTrade -->|checks| DataPortalLast["DataPortal.get_last_traded_dt()"]
    IsStale -->|uses| DataPortalLast
```

The BarData class provides methods that algorithms use to access data:

- `current(assets, fields)`: Gets current values
- `history(assets, fields, bar_count, frequency)`: Gets historical data
- `can_trade(asset)`: Checks if an asset can be traded
- `is_stale(asset)`: Checks if data for an asset is stale

BarData also handles non-market minutes by adjusting the timestamp to the previous market minute when needed.

Sources:
- [zipline/_protocol.pyx:135-546](). BarData class definition.
- [zipline/_protocol.pyx:258-436](). The current method.
- [tests/test_bar_data.py:44-108](). Testing BarData functionality.

## DataPortal Usage Examples

### Getting Current Data

```python
# Get the current price of an asset
price = data_portal.get_spot_value(asset, 'price', dt, 'minute')

# Get multiple fields for multiple assets
df = data_portal.get_spot_value([asset1, asset2], 
                                ['open', 'high', 'low', 'close'], 
                                dt, 'minute')
```

### Getting Historical Data

```python
# Get price history for an asset
history_df = data_portal.get_history_window(
    [asset],
    end_dt,
    5,          # bar_count
    '1d',       # frequency
    'price',
    'daily'
)

# Get volume history for multiple assets
volume_history = data_portal.get_history_window(
    [asset1, asset2],
    end_dt,
    10,         # bar_count
    '1m',       # frequency
    'volume',
    'minute'
)
```

### Working with Adjustments

```python
# Get adjustment ratios
ratios = data_portal.get_adjustments(
    asset,
    'price',
    start_dt,    # Base date
    end_dt       # Perspective date
)

# Get adjusted value
adjusted_value = data_portal.get_adjusted_value(
    asset,
    'price',
    dt,
    perspective_dt,
    'daily'
)
```

Sources:
- [tests/test_data_portal.py:236-420](). Examples of calling DataPortal methods.
- [tests/test_history.py:234-294](). Examples of history retrieval.

## Data Flow and Internal Components

DataPortal uses several internal components to efficiently handle data access:

```mermaid
graph TD
    DataPortal["DataPortal"]
    
    DataPortal -->|minute data| MinuteReader["_pricing_readers['minute']"]
    DataPortal -->|daily data| DailyReader["_pricing_readers['daily']"]
    
    DataPortal -->|minute history| MinuteHistoryLoader["_minute_history_loader"]
    DataPortal -->|daily history| DailyHistoryLoader["_history_loader"]
    
    MinuteHistoryLoader -->|loads data from| MinuteReader
    DailyHistoryLoader -->|loads data from| DailyReader
    
    DataPortal -->|aggregates minute to daily| DailyAggregator["_daily_aggregator"]
    
    MinuteReader -->|dispatches by asset type| AssetDispatchMinuteReader
    DailyReader -->|dispatches by asset type| AssetDispatchSessionReader
    
    AssetDispatchMinuteReader -->|for equities| EquityMinuteBarReader
    AssetDispatchMinuteReader -->|for futures| FutureMinuteBarReader
    AssetDispatchMinuteReader -->|for continuous futures| ContinuousFutureMinuteBarReader
    
    AssetDispatchSessionReader -->|for equities| EquityDailyBarReader
    AssetDispatchSessionReader -->|for futures| FutureDailyBarReader
    AssetDispatchSessionReader -->|for continuous futures| ContinuousFutureSessionBarReader
    
    ContinuousFutureMinuteBarReader -->|uses| RollFinders["_roll_finders"]
    ContinuousFutureSessionBarReader -->|uses| RollFinders
```

Sources:
- [zipline/data/data_portal.py:214-297](). Internal component configuration.
- [zipline/data/data_portal.py:396-398](). Reader retrieval method.

## Best Practices and Considerations

### Performance Optimization
- Request data for multiple assets at once when possible
- Use daily data instead of minute data when sufficient
- Be aware that history calls can be expensive, especially for large windows

### Data Handling Behavior
- DataPortal handles missing data differently by field:
  - Price fields (open, high, low, close): NaN
  - Price field with ffill: Forward-filled from last value
  - Volume: 0
  - Last_traded: Most recent timestamp or pd.NaT

### Data Frequency Considerations
- When requesting daily data while only minute data is available, DataPortal will aggregate
- When requesting minute data while only daily data is available, an error will occur

### Working with Adjustments
- History windows automatically apply adjustments
- Spot values require explicit adjustment via get_adjusted_value
- Be aware of the perspective date when working with adjustments

Sources:
- [tests/test_bar_data.py:126-170](). Examples of data behavior.
- [tests/test_data_portal.py:401-437](). Adjustment behavior testing.

## Summary

The DataPortal is Zipline's central component for accessing market data during simulations. It provides a clean interface for retrieving current and historical data, handling different asset types and data frequencies, and applying proper adjustments for corporate actions. While algorithms typically interact with the BarData interface rather than DataPortal directly, understanding how DataPortal works is essential for developing and optimizing trading strategies in Zipline.

Sources:
- [zipline/data/data_portal.py:100-140](). DataPortal class docstring and overview.
- [zipline/testing/fixtures.py:53-67](). DataPortal in testing context.

---

# Page: Pipeline API

# Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)
- [zipline/lib/rank.pyx](zipline/lib/rank.pyx)
- [zipline/pipeline/classifiers/classifier.py](zipline/pipeline/classifiers/classifier.py)
- [zipline/pipeline/engine.py](zipline/pipeline/engine.py)
- [zipline/pipeline/expression.py](zipline/pipeline/expression.py)
- [zipline/pipeline/factors/basic.py](zipline/pipeline/factors/basic.py)
- [zipline/pipeline/factors/factor.py](zipline/pipeline/factors/factor.py)
- [zipline/pipeline/filters/__init__.py](zipline/pipeline/filters/__init__.py)
- [zipline/pipeline/filters/filter.py](zipline/pipeline/filters/filter.py)
- [zipline/pipeline/filters/smoothing.py](zipline/pipeline/filters/smoothing.py)
- [zipline/pipeline/graph.py](zipline/pipeline/graph.py)
- [zipline/pipeline/mixins.py](zipline/pipeline/mixins.py)
- [zipline/pipeline/term.py](zipline/pipeline/term.py)

</details>



The Pipeline API is a powerful component of Zipline that enables cross-sectional computations over large universes of securities. It provides a declarative, composable framework for expressing complex transformations on financial data, allowing users to create sophisticated screening, ranking, and signal generation systems. For information about how Pipeline integrates with trading algorithms, see [Core Architecture](#2).

## Core Components

The Pipeline API revolves around three primary types of computational terms:

```mermaid
graph TD
    Term["Term (Abstract Base Class)"] --> ComputableTerm["ComputableTerm"]
    Term --> LoadableTerm["LoadableTerm"]
    ComputableTerm --> Factor["Factor"]
    ComputableTerm --> Filter["Filter"]
    ComputableTerm --> Classifier["Classifier"]
    LoadableTerm --> BoundColumn["BoundColumn"]
    Factor --> CustomFactor["CustomFactor"]
    Filter --> CustomFilter["CustomFilter"]
    Classifier --> CustomClassifier["CustomClassifier"]
```

- **Factor**: Computes numerical values (floating point) like moving averages, z-scores, or any numeric transformation.
- **Filter**: Produces boolean values (True/False) for screening assets based on conditions.
- **Classifier**: Generates categorical values (strings or integers) for grouping assets.
- **Pipeline**: A collection of these terms to compute, with optional screening criteria.

Sources: [zipline/pipeline/term.py:51-394](), [zipline/pipeline/factors/factor.py:461-531](), [zipline/pipeline/filters/filter.py:138-209](), [zipline/pipeline/classifiers/classifier.py:51-64]()

### The Pipeline Object

The `Pipeline` class represents a collection of computational terms and serves as the main interface for defining what data to compute:

```mermaid
graph TD
    columns["columns (dict)"] --> Pipeline
    screen["screen (Filter)"] --> Pipeline
    domain["domain (Domain)"] --> Pipeline
    Pipeline --> execution["Pipeline Execution"]
    execution --> results["DataFrame Results"]
```

A pipeline consists of:
- **columns**: A dictionary mapping column names to terms (Factors, Filters, Classifiers)
- **screen**: An optional Filter determining which assets to include
- **domain**: Optional specification of the data universe (e.g., US_EQUITIES)

Sources: [zipline/pipeline/engine.py:230-289]()

## Execution Flow

The Pipeline API execution involves several key steps:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Engine as SimplePipelineEngine
    participant Graph as TermGraph
    participant AssetFinder
    participant DataLoader
    
    User->>Pipeline: Create Pipeline(columns, screen)
    User->>Engine: run_pipeline(pipeline, start_date, end_date)
    Engine->>Pipeline: Convert to execution plan
    Pipeline->>Graph: Build dependency graph
    Engine->>AssetFinder: Get asset lifetimes
    Engine->>Engine: Populate initial workspace
    Engine->>Graph: Get execution order
    loop For each term in execution order
        Engine->>DataLoader: Load data if needed
        Engine->>Term: Compute term values
        Engine->>Engine: Update workspace
    end
    Engine->>User: Return results DataFrame
```

The execution proceeds through these phases:
1. **Domain Determination**: Establish which assets and dates to compute
2. **Graph Construction**: Build a dependency graph of all terms
3. **Asset Lifetimes**: Determine which assets exist on which dates
4. **Workspace Initialization**: Pre-compute certain values
5. **Execution Order**: Topologically sort terms for efficient computation
6. **Term Computation**: Calculate each term in the determined order
7. **Result Formatting**: Return a nicely formatted DataFrame with results

Sources: [zipline/pipeline/engine.py:395-452](), [zipline/pipeline/graph.py:26-101]()

## Factor API

Factors are the most versatile components in Pipeline, computing numerical values for each asset on each date.

### Operations and Composition

Factors support all standard arithmetic operations and comparisons:
- Arithmetic: `+`, `-`, `*`, `/`, etc.
- Comparisons: `>`, `<`, `==`, `!=`, etc. (produce Filters)
- Mathematical functions: `log()`, `exp()`, `sqrt()`, etc.

```mermaid
graph TD
    SMA5["SimpleMovingAverage(5)"] --> Sub["-"]
    SMA20["SimpleMovingAverage(20)"] --> Sub
    Sub --> Div["/"]
    SMA20 --> Div
    Div --> GT[">"]
    Num["0.05"] --> GT
    GT --> Screen["Pipeline.screen"]
```

This diagram shows how a factor computing percent difference between two moving averages becomes a screening condition when compared to a threshold.

Sources: [zipline/pipeline/factors/factor.py:140-242](), [zipline/pipeline/factors/factor.py:494-521]()

### Core Transformation Methods

| Method | Description |
|--------|-------------|
| `rank(method='ordinal')` | Compute the rank of each value relative to others |
| `zscore()` | Compute standardized values (subtract mean, divide by std) |
| `demean()` | Subtract the cross-sectional mean from each value |
| `winsorize(min_pct, max_pct)` | Clip extreme values to percentile boundaries |
| `top(N)` | Create a Filter for the top N assets by value |
| `bottom(N)` | Create a Filter for the bottom N assets by value |
| `percentile_between(min, max)` | Create a Filter for assets between percentiles |

All these methods accept optional `mask` and `groupby` parameters to operate on subsets of assets or within groups.

Sources: [zipline/pipeline/factors/factor.py:731-789](), [zipline/pipeline/factors/factor.py:664-729](), [zipline/pipeline/factors/factor.py:540-662](), [zipline/pipeline/factors/factor.py:990-1075]()

### Creating Custom Factors

Custom factors allow defining specialized computations:

```python
class RelativeStrength(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10
    
    def compute(self, today, assets, out, close):
        # Calculate relative strength ratio
        out[:] = close[-1] / close[0]
```

The `compute` method receives:
- `today`: The date being computed
- `assets`: The assets being computed
- `out`: Array to populate with results
- Additional parameters for each input

Sources: [zipline/pipeline/mixins.py:103-229](), [zipline/pipeline/factors/basic.py:38-58]()

## Filter API

Filters are boolean-valued terms primarily used for screening assets and constructing complex conditions.

### Logical Operations

Filters support logical operators:
- `&` (AND): Both conditions must be true
- `|` (OR): At least one condition must be true
- `~` (NOT): Inverts a condition

Sources: [zipline/pipeline/filters/filter.py:185-209]()

### Common Filter Types

| Filter | Description |
|--------|-------------|
| `NumExprFilter` | Filter from numeric expressions |
| `PercentileFilter` | Filter assets based on percentile values |
| `StaticAssets` | Filter for a specific set of assets |
| `AllPresent` | Filter for assets with complete data |
| `All` | Require condition true for all days in window |
| `Any` | Require condition true for any day in window |
| `AtLeastN` | Require condition true for at least N days |

Sources: [zipline/pipeline/filters/filter.py:322-348](), [zipline/pipeline/filters/filter.py:398-470](), [zipline/pipeline/filters/smoothing.py:10-51]()

## Classifier API

Classifiers produce categorical values that group assets into categories, useful for sector analysis, style categorization, and other grouping operations.

### Basic Operations

Classifiers support equality comparisons:
- `==` and `!=` (produce Filters)

String classifiers provide additional methods:
- `startswith(prefix)` 
- `endswith(suffix)`
- `has_substring(substring)`
- `matches(pattern)` (regex matching)

Sources: [zipline/pipeline/classifiers/classifier.py:68-204]()

### Creating Custom Classifiers

```python
class SectorClassifier(CustomClassifier):
    inputs = [DataSet.industry_code]
    window_length = 1
    
    def compute(self, today, assets, out, industry_codes):
        sector_map = {1: 'Tech', 2: 'Finance', 3: 'Healthcare'} 
        out[:] = np.vectorize(lambda x: sector_map.get(x, 'Other'))(industry_codes[-1])
```

Sources: [zipline/pipeline/classifiers/classifier.py:315-401]()

## Integration with Trading Algorithms

Using pipelines in trading algorithms:

```python
from zipline.api import attach_pipeline, pipeline_output

def initialize(context):
    pipe = Pipeline(
        columns={
            'sma10': SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10),
            'sma30': SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=30)
        },
        screen=SimpleMovingAverage(inputs=[USEquityPricing.volume], window_length=5) > 1000000
    )
    attach_pipeline(pipe, 'my_pipeline')

def before_trading_start(context, data):
    results = pipeline_output('my_pipeline')
    # Use results for trading decisions
```

Sources: [tests/pipeline/test_pipeline_algo.py:289-338]()

## Pipeline Engine

The `SimplePipelineEngine` is responsible for executing pipelines. It handles data loading, dependency resolution, and computation management. The engine follows these key principles:

1. **Memoization**: Terms with identical parameters are computed only once
2. **Dependency Resolution**: Terms are computed in topological order based on dependencies
3. **Efficient Memory Management**: Data is released once no longer needed
4. **Chunked Execution**: Large date ranges can be processed in manageable chunks

```mermaid
graph TD
    SimpleEngine["SimplePipelineEngine"] --"Creates"--> ExecPlan["ExecutionPlan"]
    SimpleEngine --"Resolves"--> Domain["Domain"]
    SimpleEngine --"Computes"--> RootMask["AssetExists Mask"]
    SimpleEngine --"Manages"--> Workspace["Computation Workspace"]
    ExecPlan --"Orders"--> Terms["Term Execution Order"]
    Terms --"Reads/Writes"--> Workspace
    RootMask --"Filters"--> Results["Final Results"]
```

Sources: [zipline/pipeline/engine.py:230-289](), [zipline/pipeline/engine.py:395-452]()

## Performance Considerations

Building efficient pipelines:

1. **Reuse Terms**: Define terms once and reuse them rather than recreating identical terms
2. **Apply Screens Early**: Use screens to reduce the computation universe when possible
3. **Use Built-in Methods**: Built-in methods like `rank()` and `zscore()` are optimized
4. **Manage Window Lengths**: Shorter window lengths require less data and computation
5. **Use Chunked Execution**: For long date ranges, use `run_chunked_pipeline` to process in manageable chunks

Sources: [zipline/pipeline/engine.py:290-356](), [zipline/pipeline/term.py:102-164]()

## Common Examples

### Moving Average Crossover

```python
sma5 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=5)
sma20 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=20)

# Create crossover signal
crossover = (sma5 > sma20) & (sma5.shift(1) <= sma20.shift(1))

pipe = Pipeline(
    columns={
        'sma5': sma5,
        'sma20': sma20,
        'crossover': crossover
    },
    screen=crossover
)
```

### Multi-Factor Ranking

```python
# Value factor (lower is better)
pe_ratio = Fundamentals.pe_ratio.latest

# Quality factor (higher is better)
roe = Fundamentals.roe.latest

# Combine factors with z-scoring
combined_score = roe.zscore() - pe_ratio.zscore()

pipe = Pipeline(
    columns={'combined_score': combined_score},
    screen=combined_score.percentile_between(90, 100)  # Top 10%
)
```

Sources: [zipline/pipeline/factors/basic.py:99-114](), [zipline/pipeline/factors/basic.py:160-172]()

## Conclusion

The Pipeline API provides a powerful framework for conducting cross-sectional analysis on large universes of securities. By composing Factors, Filters, and Classifiers, researchers can build sophisticated screening, ranking, and signal generation systems with a clean, declarative syntax. The API handles the complexities of data loading, dependency resolution, and computation scheduling, allowing users to focus on research logic rather than implementation details.

Sources: [zipline/pipeline/engine.py:7-57]()

---

# Page: Factors, Filters, and Classifiers

# Factors, Filters, and Classifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_technical.py](tests/pipeline/test_technical.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)
- [zipline/lib/rank.pyx](zipline/lib/rank.pyx)
- [zipline/pipeline/classifiers/classifier.py](zipline/pipeline/classifiers/classifier.py)
- [zipline/pipeline/expression.py](zipline/pipeline/expression.py)
- [zipline/pipeline/factors/__init__.py](zipline/pipeline/factors/__init__.py)
- [zipline/pipeline/factors/basic.py](zipline/pipeline/factors/basic.py)
- [zipline/pipeline/factors/factor.py](zipline/pipeline/factors/factor.py)
- [zipline/pipeline/factors/technical.py](zipline/pipeline/factors/technical.py)
- [zipline/pipeline/filters/__init__.py](zipline/pipeline/filters/__init__.py)
- [zipline/pipeline/filters/filter.py](zipline/pipeline/filters/filter.py)
- [zipline/pipeline/filters/smoothing.py](zipline/pipeline/filters/smoothing.py)
- [zipline/pipeline/mixins.py](zipline/pipeline/mixins.py)
- [zipline/pipeline/term.py](zipline/pipeline/term.py)
- [zipline/utils/math_utils.py](zipline/utils/math_utils.py)

</details>



## Introduction

This page provides a comprehensive overview of the core computational components of Zipline's Pipeline API: Factors, Filters, and Classifiers. These components form the foundation of Zipline's powerful cross-sectional computation engine, enabling users to express complex financial calculations over large universes of securities.

For information about how to combine these components into complete pipelines, see [Pipeline API](#3). For details on how pipeline data is organized into DataSets and Columns, see [DataSets and Columns](#3.2).

## Core Concepts

The Pipeline API provides three primary types of computational terms:

1. **Factors**: Produce numerical outputs (e.g., moving averages, volatility, or custom numerical computations)
2. **Filters**: Produce boolean outputs (e.g., asset screening criteria, comparison results)
3. **Classifiers**: Produce categorical outputs (e.g., sector classifications, quantile groupings)

All three of these components inherit from common base classes that provide shared functionality while specializing behavior based on their output type.

```mermaid
classDiagram
    Term <|-- ComputableTerm
    ComputableTerm <|-- Factor
    ComputableTerm <|-- Filter
    ComputableTerm <|-- Classifier
    Factor <|-- CustomFactor
    Filter <|-- CustomFilter
    Classifier <|-- CustomClassifier
    
    class Term {
        +window_safe: bool
        +ndim: int
        +dtype
        +domain
        +missing_value
    }
    
    class ComputableTerm {
        +inputs: tuple
        +window_length: int
        +mask
        +dependencies()
    }
    
    class Factor {
        +dtype: float64, datetime64[ns]
        +top()
        +bottom()
        +rank()
        +zscore()
        +demean()
    }
    
    class Filter {
        +dtype: bool
        +__and__()
        +__or__()
        +__invert__()
        +if_else()
    }
    
    class Classifier {
        +dtype: int64, categorical
        +eq()
        +startswith()
        +endswith()
        +element_of()
    }
    
    class CustomFactor {
        +compute()
    }
    
    class CustomFilter {
        +compute()
    }
    
    class CustomClassifier {
        +compute()
    }
```

Sources: [zipline/pipeline/term.py:51-102](). [zipline/pipeline/factors/factor.py:461-533](). [zipline/pipeline/filters/filter.py:138-207](). [zipline/pipeline/classifiers/classifier.py:51-132]().

## Factors

### What are Factors?

Factors are Pipeline expressions that compute numerical outputs. They are the most commonly-used Pipeline terms and represent the result of any computation producing numerical values (typically `float64` but also `datetime64[ns]`).

From the official docstring:

> Factors are the most commonly-used Pipeline term, representing the result of any computation producing a numerical result. Factors can be combined, both with other Factors and with scalar values, via any of the builtin mathematical operators (`+`, `-`, `*`, etc).

Sources: [zipline/pipeline/factors/factor.py:462-489]().

### Factor Operations

Factors support a rich set of operations, broadly categorized as:

1. **Arithmetic operations**: Combine factors with other factors or scalar values
2. **Comparison operations**: Convert factors to filters
3. **Normalization methods**: Transform raw values into normalized forms
4. **Ranking methods**: Compute ordered rankings of values
5. **Statistical methods**: Compute statistical measures on factor values

```mermaid
graph TD
    subgraph "Factor Creation"
        BuiltInFactor["Built-in Factor<br>(e.g., SMA, RSI)"]
        CustomFactor["Custom Factor<br>(user-defined)"]
        DataSetFactor["Factor from DataSet<br>(e.g., USEquityPricing.close)"]
    end
    
    subgraph "Factor Transformations"
        ArithmeticOps["Arithmetic Operations<br>(+, -, *, /, etc.)"]
        NormalizationMethods["Normalization Methods<br>(demean, zscore, winsorize)"]
        RankingMethods["Ranking Methods<br>(rank)"]
        StatisticalMethods["Statistical Methods<br>(mean, stddev, etc.)"]
    end
    
    subgraph "Cross-Type Operations"
        ToFilter["To Filter<br>(comparisons, top, bottom)"]
        ToClassifier["To Classifier<br>(quantiles)"]
    end
    
    BuiltInFactor --> ArithmeticOps
    CustomFactor --> ArithmeticOps
    DataSetFactor --> ArithmeticOps
    
    ArithmeticOps --> NormalizationMethods
    ArithmeticOps --> RankingMethods
    ArithmeticOps --> StatisticalMethods
    
    NormalizationMethods --> ToFilter
    RankingMethods --> ToFilter
    StatisticalMethods --> ToFilter
    
    RankingMethods --> ToClassifier
```

Sources: [zipline/pipeline/factors/factor.py:492-533](). [zipline/pipeline/factors/factor.py:540-1087]().

### Common Factor Methods

#### Ranking and Normalization

| Method | Description | Return Type |
|--------|-------------|-------------|
| `rank(method='ordinal', ascending=True, mask=None, groupby=None)` | Compute sorted ranks for each column | Factor |
| `demean(mask=None, groupby=None)` | Subtract row-wise mean from each value | Factor |
| `zscore(mask=None, groupby=None)` | Compute z-scores for each value | Factor |
| `winsorize(min_percentile, max_percentile, mask=None, groupby=None)` | Limit extreme values to percentile bounds | Factor |

#### Creating Filters

| Method | Description | Return Type |
|--------|-------------|-------------|
| `top(N, mask=None, groupby=None)` | Filter for the top N assets by value | Filter |
| `bottom(N, mask=None, groupby=None)` | Filter for the bottom N assets by value | Filter |
| `percentile_between(min_percentile, max_percentile, mask=None, groupby=None)` | Filter for assets within percentile range | Filter |
| Comparison operators (`<`, `<=`, `==`, `!=`, `>=`, `>`) | Compare factor values to a scalar or another factor | Filter |

#### Statistical Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `mean(mask=None)` | Compute row-wise mean | Factor (1D) |
| `stddev(mask=None)` | Compute row-wise standard deviation | Factor (1D) |
| `max(mask=None)` | Compute row-wise maximum | Factor (1D) |
| `min(mask=None)` | Compute row-wise minimum | Factor (1D) |

Sources: [zipline/pipeline/factors/factor.py:731-789](). [zipline/pipeline/factors/factor.py:540-726](). [zipline/pipeline/factors/factor.py:988-1052](). [zipline/pipeline/factors/factor.py:383-458]().

### Example Built-in Factors

Zipline comes with many built-in factors for common financial calculations:

| Factor | Description |
|--------|-------------|
| `SimpleMovingAverage` | Average of an input over a window |
| `VWAP` | Volume-Weighted Average Price |
| `Returns` | Percent change in price over a window |
| `RSI` | Relative Strength Index |
| `BollingerBands` | Upper, middle, and lower Bollinger bands |
| `AnnualizedVolatility` | Annualized standard deviation of returns |
| `MACD` | Moving Average Convergence/Divergence |

Sources: [zipline/pipeline/factors/technical.py:43-387](). [zipline/pipeline/factors/basic.py:38-587](). [zipline/pipeline/factors/__init__.py:1-86]().

## Filters

### What are Filters?

Filters are Pipeline expressions that compute boolean outputs. They are primarily used to select sets of assets that meet specific criteria and can be combined through logical operations.

From the official docstring:

> Filters are most commonly useful for describing sets of assets to include or exclude for some particular purpose. Many Pipeline API functions accept a `mask` argument, which can be supplied a Filter indicating that only values passing the Filter should be considered when performing the requested computation.

Sources: [zipline/pipeline/filters/filter.py:138-184]().

### Filter Operations

Filters support logical operations that make them powerful for asset selection:

```mermaid
graph TD
    subgraph "Filter Creation"
        FromFactor["From Factor<br>(comparison operators)"]
        BuiltInFilter["Built-in Filter<br>(e.g., StaticAssets)"]
        CustomFilter["Custom Filter<br>(user-defined)"]
    end
    
    subgraph "Filter Combinations"
        AND["Logical AND<br>(&)"]
        OR["Logical OR<br>(|)"]
        NOT["Logical NOT<br>(~)"]
    end
    
    subgraph "Filter Usage"
        AsMask["As Pipeline Mask"]
        InTernary["In Ternary Operations<br>(if_else)"]
        WithFactor["With Factor Methods<br>(e.g., zscore(mask=filter))"]
    end
    
    FromFactor --> AND
    BuiltInFilter --> AND
    CustomFilter --> AND
    
    FromFactor --> OR
    BuiltInFilter --> OR
    CustomFilter --> OR
    
    FromFactor --> NOT
    BuiltInFilter --> NOT
    CustomFilter --> NOT
    
    AND --> AsMask
    OR --> AsMask
    NOT --> AsMask
    
    AND --> InTernary
    OR --> InTernary
    NOT --> InTernary
    
    AND --> WithFactor
    OR --> WithFactor
    NOT --> WithFactor
```

Sources: [zipline/pipeline/filters/filter.py:61-111](). [zipline/pipeline/filters/filter.py:184-209]().

### Common Filter Methods

| Method/Operation | Description | Return Type |
|------------------|-------------|-------------|
| `&` (and) | Logical AND between two filters | Filter |
| `\|` (or) | Logical OR between two filters | Filter |
| `~` (not) | Logical NOT of a filter | Filter |
| `if_else(if_true, if_false)` | Select between two values based on filter | Factor/Filter/Classifier |

Sources: [zipline/pipeline/filters/filter.py:138-207](). [zipline/pipeline/filters/filter.py:222-320]().

### Example Built-in Filters

| Filter | Description |
|--------|-------------|
| `All` | Assets that pass a criterion every day in a window |
| `Any` | Assets that pass a criterion at least once in a window |
| `AtLeastN` | Assets that pass a criterion at least N days in a window |
| `StaticAssets` | Filter for a specific set of assets |
| `AllPresent` | Filter for assets with data available for all days in a window |

Sources: [zipline/pipeline/filters/smoothing.py:1-52](). [zipline/pipeline/filters/filter.py:600-681](). [zipline/pipeline/filters/__init__.py:1-36]().

## Classifiers

### What are Classifiers?

Classifiers are Pipeline expressions that compute categorical outputs. They are primarily used for grouping assets in operations that need to be performed separately on different categories of assets.

From the official docstring:

> Classifiers are most commonly useful for describing grouping keys for complex transformations on Factor outputs. For example, Factor.demean() and Factor.zscore() can be passed a Classifier in their `groupby` argument, indicating that means/standard deviations should be computed on assets for which the classifier produced the same label.

Sources: [zipline/pipeline/classifiers/classifier.py:51-60]().

### Classifier Operations

Classifiers serve specialized purposes related to categorization and grouping:

```mermaid
graph TD
    subgraph "Classifier Creation"
        BuiltInClassifier["Built-in Classifier<br>(e.g., Quantiles)"]
        CustomClassifier["Custom Classifier<br>(user-defined)"]
    end
    
    subgraph "Classifier Methods"
        EqualityFilter["Equality Methods<br>(eq, element_of)"]
        StringOps["String Operations<br>(startswith, endswith,<br>has_substring, matches)"]
        Relabeling["Relabeling<br>(relabel)"]
    end
    
    subgraph "Classifier Usage"
        InGroupby["In Factor Groupby Operations<br>(demean, zscore, etc.)"]
        AsInput["As Input to Custom Components"]
    end
    
    BuiltInClassifier --> EqualityFilter
    BuiltInClassifier --> StringOps
    BuiltInClassifier --> Relabeling
    
    CustomClassifier --> EqualityFilter
    CustomClassifier --> StringOps
    CustomClassifier --> Relabeling
    
    EqualityFilter --> InGroupby
    StringOps --> InGroupby
    Relabeling --> InGroupby
    
    EqualityFilter --> AsInput
    StringOps --> AsInput
    Relabeling --> AsInput
```

Sources: [zipline/pipeline/classifiers/classifier.py:51-413]().

### Common Classifier Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `eq(other)` | Create filter for values equal to `other` | Filter |
| `element_of(choices)` | Create filter for values in `choices` collection | Filter |
| `startswith(prefix)` | Create filter for string values starting with `prefix` | Filter |
| `endswith(suffix)` | Create filter for string values ending with `suffix` | Filter |
| `has_substring(substring)` | Create filter for string values containing `substring` | Filter |
| `matches(pattern)` | Create filter for string values matching regex `pattern` | Filter |
| `relabel(relabeler)` | Apply a function to transform labels | Classifier |

Sources: [zipline/pipeline/classifiers/classifier.py:68-247](). [zipline/pipeline/classifiers/classifier.py:230-365]().

## Creating Custom Components

When built-in components aren't sufficient, you can create custom implementations:

### Custom Factors

```python
class MyCustomFactor(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10
    
    def compute(self, today, assets, out, close):
        # Custom calculation logic
        out[:] = close.mean(axis=0)
```

### Custom Filters

```python
class MyCustomFilter(CustomFilter):
    inputs = [USEquityPricing.close, USEquityPricing.volume]
    window_length = 5
    
    def compute(self, today, assets, out, close, volume):
        # Custom boolean logic
        out[:] = (close[-1] > close[0]) & (volume[-1] > volume[0])
```

### Custom Classifiers

```python
class MyCustomClassifier(CustomClassifier):
    inputs = [USEquityPricing.close]
    window_length = 5
    
    def compute(self, today, assets, out, close):
        # Custom classification logic
        returns = (close[-1] - close[0]) / close[0]
        out[:] = (returns > 0).astype(int)  # 1 for gainers, 0 for others
```

Sources: [zipline/pipeline/mixins.py:103-223](). [zipline/pipeline/factors/factor.py:461-489](). [zipline/pipeline/filters/filter.py:484-551](). [zipline/pipeline/classifiers/classifier.py:366-413]().

## Common Patterns and Examples

### Creating and Combining Factors

```python
# Creating basic factors
sma50 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=50)
sma200 = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=200)

# Arithmetic operations
ratio = sma50 / sma200
difference = sma50 - sma200

# Creating filters from factors
golden_cross = sma50 > sma200
high_ratio = ratio > 1.05
```

### Chaining Factor Operations

```python
# Start with a base factor
base_factor = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=20)

# Apply normalization
normalized = base_factor.zscore()

# Rank and create a filter
top_stocks = normalized.top(50)
```

### Using Filters as Masks

```python
# Create base factors
vol = SimpleMovingAverage(inputs=[USEquityPricing.volume], window_length=30)
close = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10)

# Create filter for high volume stocks
high_volume = vol > 1000000

# Use as mask in another calculation
high_vol_close_zscore = close.zscore(mask=high_volume)
```

### Using Classifiers for Grouping

```python
# Create a factor
factor = SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10)

# Create a classifier (e.g., industry sector)
sector = SectorClassifier()

# Use classifier for grouped calculations
sector_relative = factor.demean(groupby=sector)
sector_ranked = factor.rank(groupby=sector)
```

## Summary

Factors, Filters, and Classifiers form the foundation of Zipline's Pipeline API, enabling sophisticated cross-sectional analysis of financial data. By understanding these core components and how they interact, you can build powerful strategies that efficiently process large amounts of financial data.

Factors compute numerical values and support mathematical operations. Filters compute boolean values and support logical operations. Classifiers compute categorical values and are primarily used for grouping. All three can be combined in various ways to express complex financial computations.

For more information on how to use these components within a complete Pipeline, see the [Pipeline API](#3) documentation.

Sources: [zipline/pipeline/factors/factor.py:461-1087](). [zipline/pipeline/filters/filter.py:138-320](). [zipline/pipeline/classifiers/classifier.py:51-413]().

---

# Page: DataSets and Columns

# DataSets and Columns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/test_column.py](tests/pipeline/test_column.py)
- [zipline/pipeline/data/dataset.py](zipline/pipeline/data/dataset.py)

</details>



## Purpose and Scope

This document explains the DataSet and Column abstractions in Zipline's Pipeline API, which form the foundation for organizing and accessing cross-sectional financial data. These classes enable Pipelines to work with structured data sources in a consistent way and serve as the building blocks upon which Factors, Filters, and Classifiers operate. For information about these computational terms, see [Factors, Filters, and Classifiers](#3.1).

## Overview

DataSets and Columns in Zipline provide a structured way to define and access financial data. In essence:
- A `DataSet` represents a table of data with assets as rows and dates as time axis
- A `Column` represents a single data field within that table
- Together they allow Pipeline algorithms to access cross-sectional data with a clean API

```mermaid
classDiagram
    class DataSet {
        domain
        columns
        specialize()
        unspecialize()
    }
    
    class Column {
        dtype
        missing_value
        metadata
        bind()
    }
    
    class BoundColumn {
        dataset
        name
        domain
        dtype
        missing_value
        latest
        fx()
    }
    
    DataSet *-- BoundColumn : contains
    Column --> BoundColumn : binds to
    
    note for DataSet "Base class for structured data tables"
    note for Column "Descriptor for data fields"
    note for BoundColumn "Concrete column bound to a DataSet"
```

Sources: [zipline/pipeline/data/dataset.py:39-76](), [zipline/pipeline/data/dataset.py:136-388](), [zipline/pipeline/data/dataset.py:552-671]()

## Column System

### Column Types and Hierarchy

Zipline implements a three-tier column system that handles the binding of abstract columns to concrete datasets:

1. `Column`: The base column definition, specifying data type and other metadata
2. `_BoundColumnDescr`: An intermediate descriptor that sits on DataSet classes
3. `BoundColumn`: The final concrete column bound to a specific DataSet

```mermaid
sequenceDiagram
    participant User as "User"
    participant DS as "DataSet class"
    participant Col as "Column"
    participant BCD as "_BoundColumnDescr"
    participant BC as "BoundColumn"
    
    User->>DS: Define Column as class attribute
    DS->>Col: Column creation with dtype and metadata
    Col->>BCD: bind(name)
    Note over BCD: Descriptor sits on DataSet class
    User->>DS: Access column attribute
    DS->>BCD: __get__ is called
    BCD->>BC: Create BoundColumn
    BC-->>User: Return usable pipeline term
```

Sources: [zipline/pipeline/data/dataset.py:39-76](), [zipline/pipeline/data/dataset.py:77-133](), [zipline/pipeline/data/dataset.py:136-388]()

### Column Creation and Configuration

A `Column` is created with various parameters that define its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| dtype | numpy.dtype | The data type of values in this column |
| missing_value | varies | Value to use when data is missing (default depends on dtype) |
| doc | str | Documentation for the column |
| metadata | dict | Additional metadata associated with the column |
| currency_aware | bool | Whether the column contains currency values (requires float64 dtype) |

When a `Column` is defined as a class attribute on a `DataSet` subclass, it is automatically bound to that dataset, creating a `BoundColumn` that can be used in pipeline expressions.

Sources: [zipline/pipeline/data/dataset.py:39-76]()

### BoundColumn Capabilities

`BoundColumn` objects serve as pipeline terms that can be included in computations. Key features include:

1. **Latest Access**: Each column provides a `.latest` property that returns the most recent known value for each asset.
2. **Currency Conversions**: Columns marked as `currency_aware` provide an `.fx()` method for currency conversion.
3. **Metadata**: Columns maintain metadata that can be useful for documentation and debugging.

```python
# Example of using .latest property
close_price = USEquityPricing.close.latest
high_prices = USEquityPricing.high.latest
```

Sources: [zipline/pipeline/data/dataset.py:136-388](), [tests/pipeline/test_column.py:46-88]()

## DataSet System

### DataSet Definition

A `DataSet` represents a collection of data columns related to a specific domain (like US equities). DataSets are defined as classes with:

1. Column attributes defining the available data fields
2. A domain specifying which market/calendar the data belongs to
3. Class methods for specialization to specific markets

```mermaid
flowchart TD
    subgraph "DataSet Definition"
        A["class MyDataSet(DataSet)"]
        B["Column Attributes"]
        C["Domain"]
        D["Metadata"]
    end
    
    subgraph "Runtime Access"
        E["Pipeline Creation"]
        F["Column Access"]
        G["Latest Values"]
        H["Computations"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> F
    F --> G
    G --> H
    E --> F
```

Sources: [zipline/pipeline/data/dataset.py:552-671]()

### DataSet Metaclass

DataSets use a metaclass (`DataSetMeta`) that handles:

1. Column discovery and binding during class creation
2. Domain specialization management
3. Tracking column collections

When a new DataSet subclass is created, the metaclass:
- Collects all column attributes 
- Binds each column to the dataset
- Creates descriptors that produce BoundColumn instances when accessed

Sources: [zipline/pipeline/data/dataset.py:390-549]()

### Domain Specialization

A key feature of DataSets is their ability to be specialized to specific market domains:

```python
# Generic dataset that can work in any market
class EquityPricing(DataSet):
    open = Column(float)
    high = Column(float)
    low = Column(float)
    close = Column(float)
    volume = Column(float)

# Specialized for US equities market
from zipline.pipeline.domain import US_EQUITIES
USEquityPricing = EquityPricing.specialize(US_EQUITIES)
```

This specialization allows the same dataset structure to be reused across different markets, while ensuring that each specialized version is tied to the appropriate market calendar and asset database.

Sources: [zipline/pipeline/data/dataset.py:442-486](), [zipline/pipeline/data/dataset.py:582-599]()

## DataSetFamily System

### Multi-dimensional Data

While standard DataSets are indexed by (asset, date), DataSetFamilies enable support for higher-dimensional data with additional coordinate axes:

```mermaid
classDiagram
    class DataSetFamily {
        extra_dims
        _SliceType
        slice()
    }
    
    class DataSetFamilySlice {
        extra_coords
    }
    
    class BoundColumn {
        dataset
        latest
    }
    
    DataSetFamily --> DataSetFamilySlice : creates via slice()
    DataSetFamilySlice *-- BoundColumn : contains
    
    note for DataSetFamily "Manages multi-dimensional data with extra_dims"
    note for DataSetFamilySlice "Concrete DataSet from a slice"
```

Sources: [zipline/pipeline/data/dataset.py:730-986]()

### Slicing Multi-dimensional Data

DataSetFamilies require slicing along additional dimensions before columns can be accessed:

```python
# Example of a multi-dimensional dataset
class StockAnalystEstimates(DataSetFamily):
    extra_dims = [
        ('analyst', {'analyst1', 'analyst2', 'analyst3'}),
        ('estimate_type', {'eps', 'revenue', 'growth'})
    ]
    
    estimate = Column(float)
    confidence = Column(float)

# Must slice before accessing columns
analyst1_eps = StockAnalystEstimates.slice(
    analyst='analyst1', 
    estimate_type='eps'
).estimate.latest
```

The `slice()` method returns a concrete DataSet with fixed values for the extra dimensions.

Sources: [zipline/pipeline/data/dataset.py:817-855](), [zipline/pipeline/data/dataset.py:957-985]()

## Currency-Aware Columns

Zipline provides special support for columns containing currency values:

1. Columns can be marked as `currency_aware=True` (must use float64 dtype)
2. Currency-aware columns provide an `.fx()` method for currency conversion
3. Conversions are tracked and applied during data loading

```python
# Define a currency-aware column
class Financials(DataSet):
    revenue = Column(float64_dtype, currency_aware=True)
    
# Convert to a different currency 
eur_revenue = Financials.revenue.fx('EUR')
```

Sources: [zipline/pipeline/data/dataset.py:46-61](), [zipline/pipeline/data/dataset.py:277-307]()

## Example: Creating a Custom DataSet

Here's a complete example showing how to define and use a custom DataSet:

```python
from zipline.pipeline.data import DataSet, Column
from zipline.pipeline.domain import US_EQUITIES
import numpy as np

class CompanyMetadata(DataSet):
    """Dataset containing company fundamentals and metadata."""
    # Use float for numerically meaningful data (even integers)
    shares_outstanding = Column(float)
    market_cap = Column(float, currency_aware=True)
    
    # Use object for string data
    sector = Column(object)
    
    # Integer columns require an explicit missing_value
    sector_code = Column(int, missing_value=-1)
    
    # Boolean columns use False as default missing_value
    is_primary_share = Column(bool)
    
    domain = US_EQUITIES  # Specialize to US market

# Use in a pipeline
from zipline.pipeline import Pipeline

def make_pipeline():
    return Pipeline(
        columns={
            'shares': CompanyMetadata.shares_outstanding.latest,
            'usd_market_cap': CompanyMetadata.market_cap.latest,
            'eur_market_cap': CompanyMetadata.market_cap.fx('EUR').latest,
            'sector': CompanyMetadata.sector.latest,
        }
    )
```

Sources: [zipline/pipeline/data/dataset.py:603-627]()

## Implementation Notes

### Descriptor Pattern

The column binding system makes heavy use of Python's descriptor protocol:

1. `Column` objects become `_BoundColumnDescr` descriptors when defined on a DataSet
2. When accessed, these descriptors create `BoundColumn` objects
3. This allows the same Column definition to produce different BoundColumns for different subclasses

Sources: [zipline/pipeline/data/dataset.py:77-133](), [zipline/pipeline/data/dataset.py:117-133]()

### Missing Value Handling

Columns require appropriate missing values based on their dtype:

| dtype | Default missing_value | Notes |
|-------|--------------|-------|
| float | NaN | Recommended for most numeric data |
| int | None (must be specified) | Requires explicit missing_value |
| bool | False | |
| object | None | Used for strings and categoricals |

This is enforced during column creation to ensure consistent behavior.

Sources: [zipline/pipeline/data/dataset.py:92-111]()

### Latest Term

The `.latest` property on BoundColumns is used so frequently that it deserves special explanation:

- It returns a Term that computes the most recent non-missing value for each asset
- The specific term type (Factor, Filter, or Classifier) depends on the column's dtype
- This is the primary way columns are used in pipeline expressions

Sources: [zipline/pipeline/data/dataset.py:354-369](), [tests/pipeline/test_column.py:70-88]()

---

# Page: Domain and Trading Calendars

# Domain and Trading Calendars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/trading-calendars/meta.yaml](conda/trading-calendars/meta.yaml)
- [tests/pipeline/test_domain.py](tests/pipeline/test_domain.py)
- [zipline/country.py](zipline/country.py)
- [zipline/pipeline/domain.py](zipline/pipeline/domain.py)

</details>



## Overview

In Zipline, domains define the time and asset scope for pipeline computations. A domain represents a set of labels for arrays computed by a Pipeline and consists of two key components:

1. A **trading calendar** that defines the dates for alignment of pipeline inputs and outputs
2. A **country code** that specifies the set of assets over which the pipeline computes

This document explains how domains and trading calendars work in Zipline, how they are implemented, and how to use them in your pipeline computations. For information about the Pipeline API in general, see [Pipeline API](#3).

## Domain Architecture

```mermaid
classDiagram
    class "IDomain" {
        <<interface>>
        +all_sessions()
        +country_code
        +data_query_cutoff_for_sessions(sessions)
        +roll_forward(dt)
    }
    
    class "Domain" {
        <<implements IDomain>>
    }
    
    class "GenericDomain" {
        +all_sessions()
        +country_code
        +data_query_cutoff_for_sessions(sessions)
        +__repr__()
    }
    
    class "EquityCalendarDomain" {
        +country_code
        -_data_query_offset
        +calendar
        +all_sessions()
        +data_query_cutoff_for_sessions(sessions)
        +__repr__()
    }
    
    class "EquitySessionDomain" {
        -_country_code
        -_sessions
        -_data_query_time
        -_data_query_date_offset
        +country_code
        +all_sessions()
        +data_query_cutoff_for_sessions(sessions)
    }
    
    IDomain <|.. Domain
    Domain <|-- GenericDomain
    Domain <|-- EquityCalendarDomain
    Domain <|-- EquitySessionDomain
```

Sources: [zipline/pipeline/domain.py:34-105](), [zipline/pipeline/domain.py:125-142](), [zipline/pipeline/domain.py:147-214](), [zipline/pipeline/domain.py:374-430]()

The diagram shows the core classes in the domain system. `IDomain` defines the interface, and `Domain` implements it. There are three main domain implementations:

1. `GenericDomain` - Special singleton used for generic DataSets and Columns
2. `EquityCalendarDomain` - Defines domains based on trading calendars for specific countries
3. `EquitySessionDomain` - Defines domains directly from a list of sessions (primarily for testing)

## Domain Implementations

### GenericDomain

`GenericDomain` is a special singleton class used to represent generic DataSets and Columns that aren't tied to a specific country or calendar. It's defined as the constant `GENERIC` and is used as the default domain when no specific domain is specified.

```python
# Singleton GENERIC domain
GENERIC = GenericDomain()
```

### EquityCalendarDomain

`EquityCalendarDomain` is the primary domain implementation for equity markets. It associates a country code with a specific trading calendar.

Parameters:
- `country_code` - ISO-3166 two-letter country code
- `calendar_name` - Name of the trading calendar (looked up via trading_calendar.get_calendar)
- `data_query_offset` - Offset from market open when data should no longer be available for a session

Sources: [zipline/pipeline/domain.py:147-214]()

### EquitySessionDomain

`EquitySessionDomain` is a domain implementation that takes an explicit list of sessions instead of using a calendar. It's primarily used for testing.

Parameters:
- `sessions` - A pandas DatetimeIndex of session labels
- `country_code` - ISO-3166 two-letter country code
- `data_query_time` - Time of day when data should no longer be considered available for a session
- `data_query_date_offset` - Number of days to add to the session label before applying the data_query_time

Sources: [zipline/pipeline/domain.py:374-430]()

## Built-in Domains

Zipline provides pre-defined domain instances for various global equity markets. These are created using `EquityCalendarDomain` with appropriate country codes and calendar names.

```mermaid
graph LR
    subgraph "Built-in Equity Domains"
        US["US_EQUITIES<br>CountryCode.UNITED_STATES<br>XNYS"]
        JP["JP_EQUITIES<br>CountryCode.JAPAN<br>XTKS"]
        UK["GB_EQUITIES<br>CountryCode.UNITED_KINGDOM<br>XLON"]
        EU["European Markets<br>(DE_EQUITIES, FR_EQUITIES, etc.)"]
        APAC["Asia-Pacific Markets<br>(HK_EQUITIES, SG_EQUITIES, etc.)"]
        LATAM["Latin American Markets<br>(BR_EQUITIES, MX_EQUITIES, etc.)"]
    end
    
    BUILT_IN["BUILT_IN_DOMAINS<br>List of all predefined domains"]
    
    US --> BUILT_IN
    JP --> BUILT_IN
    UK --> BUILT_IN
    EU --> BUILT_IN
    APAC --> BUILT_IN
    LATAM --> BUILT_IN
```

Sources: [zipline/pipeline/domain.py:217-260](), [zipline/pipeline/domain.py:262-307]()

The built-in domains cover major markets across different regions. For example:

| Region | Example Domains | Calendar Names |
|--------|----------------|---------------|
| North America | US_EQUITIES, CA_EQUITIES | XNYS, XTSE |
| Europe | GB_EQUITIES, DE_EQUITIES, FR_EQUITIES | XLON, XFRA, XPAR |
| Asia-Pacific | JP_EQUITIES, HK_EQUITIES, AU_EQUITIES | XTKS, XHKG, XASX |
| Latin America | BR_EQUITIES, MX_EQUITIES, CL_EQUITIES | BVMF, XMEX, XSGO |

The full list contains over 40 built-in domains covering global equity markets.

Sources: [zipline/pipeline/domain.py:217-260]()

## Trading Calendars

Trading calendars define when markets are open and closed. Zipline uses the `trading_calendars` package to access these calendars.

```mermaid
graph TD
    subgraph "Domain System"
        EquityCalendarDomain["EquityCalendarDomain"]
        EquitySessionDomain["EquitySessionDomain"]
    end
    
    subgraph "Trading Calendar System"
        get_calendar["trading_calendars.get_calendar()"]
        Calendar["TradingCalendar"]
        Sessions["all_sessions<br>pandas.DatetimeIndex"]
        Opens["opens<br>Market opening times"]
    end
    
    subgraph "Pipeline Execution"
        Pipeline["Pipeline"]
        Terms["Pipeline Terms"]
    end
    
    EquityCalendarDomain -->|"calendar_name"| get_calendar
    get_calendar -->|"creates"| Calendar
    Calendar -->|"provides"| Sessions
    Calendar -->|"provides"| Opens
    
    EquityCalendarDomain -->|"uses"| Sessions
    EquityCalendarDomain -->|"uses"| Opens
    
    Pipeline -->|"bound to"| EquityCalendarDomain
    Terms -->|"compute over"| Sessions
```

Sources: [zipline/pipeline/domain.py:185-211]()

### Calendar Access

Calendars are accessed through the `trading_calendars` package:

```python
from trading_calendars import get_calendar

# Get a specific calendar
calendar = get_calendar('XNYS')  # NYSE calendar
```

Each `EquityCalendarDomain` instance has a `calendar` property that lazily loads the appropriate trading calendar:

```python
@lazyval
def calendar(self):
    return get_calendar(self.calendar_name)
```

Sources: [zipline/pipeline/domain.py:189-191]()

### Calendar Integration

Domains use calendars for several purposes:

1. **Session Labels**: The `all_sessions()` method returns a DatetimeIndex of all trading sessions for the calendar
2. **Data Query Cutoff**: The `data_query_cutoff_for_sessions()` method calculates when data should no longer be available for a session
3. **Date Alignment**: The `roll_forward()` method aligns dates to the calendar

Sources: [zipline/pipeline/domain.py:193-211](), [zipline/pipeline/domain.py:76-102]()

## Domain Usage in Pipeline API

### Specifying Domains for Pipelines

When creating a Pipeline, you can specify a domain:

```python
from zipline.pipeline import Pipeline
from zipline.pipeline.domain import US_EQUITIES

# Create pipeline bound to US equity market
pipe = Pipeline(
    columns={
        'factor1': my_factor1,
        'factor2': my_factor2,
    },
    domain=US_EQUITIES
)
```

If no domain is specified, Zipline will attempt to infer the appropriate domain from the pipeline's terms.

Sources: [tests/pipeline/test_domain.py:106]()

### Domain Specialization

DataSets and Columns can be specialized to specific domains:

```python
# Generic dataset
class MyDataSet(DataSet):
    column1 = Column(dtype=float)
    column2 = Column(dtype=int)

# Specialize to US equities
USMyDataSet = MyDataSet.specialize(US_EQUITIES)
```

This is particularly useful when you need to use the same dataset structure with different data sources in different markets.

Sources: [tests/pipeline/test_domain.py:120-198]()

### Domain Inference

When working with multiple terms that might have different domains, Zipline uses the `infer_domain()` function to determine which domain to use. The rules are:

1. If all terms have domain `GENERIC`, use `GENERIC`
2. If there's exactly one non-generic domain, use that domain
3. If there are multiple non-generic domains, raise an `AmbiguousDomain` error

```mermaid
flowchart TD
    Start["infer_domain(terms)"] --> CollectDomains["Collect unique domains from terms"]
    CollectDomains --> Count["Count number of domains"]
    
    Count -->|"0 domains"| ReturnGeneric["Return GENERIC"]
    Count -->|"1 domain"| ReturnThat["Return that domain"]
    Count -->|"2+ domains"| CheckGeneric["Check if GENERIC is among domains"]
    
    CheckGeneric -->|"Yes, and only one other domain"| RemoveGeneric["Remove GENERIC and return remaining domain"]
    CheckGeneric -->|"Multiple non-GENERIC domains"| RaiseError["Raise AmbiguousDomain error"]
    
    ReturnGeneric --> End
    ReturnThat --> End
    RemoveGeneric --> End
    RaiseError --> End["End with error"]
```

Sources: [zipline/pipeline/domain.py:310-350]()

## Data Query Cutoff Time

One important aspect of domains is the "data query cutoff time" - the timestamp that determines when data should no longer be considered available for a given trading session.

For `EquityCalendarDomain`, this is calculated as:

```
data_query_cutoff = market_open + data_query_offset
```

By default, the `data_query_offset` is set to -45 minutes, meaning data must be available 45 minutes before market open to be included in the pipeline for that session.

Sources: [zipline/pipeline/domain.py:164-183](), [zipline/pipeline/domain.py:196-211]()

## Country Codes

Domains use ISO 3166 two-letter country codes to identify the countries of the assets over which pipelines should compute. The `CountryCode` class in `zipline/country.py` provides constants for commonly used country codes.

```python
from zipline.country import CountryCode

# Examples
US = CountryCode.UNITED_STATES  # 'US'
JP = CountryCode.JAPAN          # 'JP'
GB = CountryCode.UNITED_KINGDOM # 'GB'
```

Sources: [zipline/country.py:10-59]()

## Creating Custom Domains

If the built-in domains don't meet your needs, you can create custom domains:

### Custom EquityCalendarDomain

```python
from zipline.pipeline.domain import EquityCalendarDomain
from zipline.country import CountryCode
import numpy as np

# Create a custom domain for US equities with a different data query offset
CUSTOM_US_DOMAIN = EquityCalendarDomain(
    country_code=CountryCode.UNITED_STATES,
    calendar_name='XNYS',
    data_query_offset=-np.timedelta64(30, 'm')  # 30 minutes before market open
)
```

### Custom EquitySessionDomain

```python
from zipline.pipeline.domain import EquitySessionDomain
from zipline.country import CountryCode
import pandas as pd
import pytz

# Create a custom domain with specific sessions
custom_sessions = pd.DatetimeIndex([
    '2020-01-02', '2020-01-03', '2020-01-06', '2020-01-07'
], tz='UTC')

CUSTOM_SESSION_DOMAIN = EquitySessionDomain(
    sessions=custom_sessions,
    country_code=CountryCode.UNITED_STATES,
    data_query_time=pytz.timezone('US/Eastern').localize(
        datetime.time(8, 45)
    )
)
```

Sources: [zipline/pipeline/domain.py:147-183](), [zipline/pipeline/domain.py:374-430]()

## Conclusion

Domains are a critical part of Zipline's Pipeline API, defining both the time dimension (via trading calendars) and the asset dimension (via country codes) over which pipelines compute. Understanding domains is essential for creating pipelines that work correctly with data from different markets and time periods.

The built-in domains cover a wide range of global equity markets, but you can also create custom domains if needed.

---

# Page: Pipeline Engine and Execution

# Pipeline Engine and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [zipline/pipeline/engine.py](zipline/pipeline/engine.py)
- [zipline/pipeline/graph.py](zipline/pipeline/graph.py)

</details>



The Pipeline Engine is the computational core of Zipline's Pipeline API, responsible for efficiently executing complex cross-sectional computations over large universes of securities. This document explains how the Pipeline Engine converts a user-defined pipeline into executable steps, manages dependencies between terms, loads necessary data, and optimizes memory usage during execution. For information about the Pipeline API itself, see [Pipeline API](#3), and for details about specific Pipeline terms, see [Factors, Filters, and Classifiers](#3.1).

## Pipeline Execution Flow

At a high level, the Pipeline Engine follows a systematic process to execute pipelines:

```mermaid
flowchart TD
    A["Pipeline Definition"] --> B["Resolve Domain"]
    B --> C["Build Dependency Graph"]
    C --> D["Create Execution Plan"]
    D --> E["Compute Root Mask"]
    E --> F["Populate Initial Workspace"]
    F --> G["Determine Execution Order"]
    G --> H["Compute Terms"]
    H --> I["Format Results"]
```

This process efficiently manages memory and computational resources while ensuring correct execution of potentially complex computational graphs.

Sources: [zipline/pipeline/engine.py:7-57]()

## Key Components

### SimplePipelineEngine

The primary engine implementation is the `SimplePipelineEngine` class, which handles all aspects of pipeline execution.

```mermaid
classDiagram
    class PipelineEngine {
        <<abstract>>
        +run_pipeline(pipeline, start_date, end_date, hooks)
        +run_chunked_pipeline(pipeline, start_date, end_date, chunksize, hooks)
    }
    
    class SimplePipelineEngine {
        -_get_loader
        -_finder
        -_root_mask_term
        -_root_mask_dates_term
        -_populate_initial_workspace
        -_default_domain
        -_default_hooks
        +run_pipeline(pipeline, start_date, end_date, hooks)
        +run_chunked_pipeline(pipeline, start_date, end_date, chunksize, hooks)
        -_run_pipeline_impl(pipeline, start_date, end_date, hooks)
        -compute_chunk(graph, dates, sids, workspace, refcounts, execution_order, hooks)
        -_to_narrow(terms, data, mask, dates, assets)
    }
    
    PipelineEngine <|-- SimplePipelineEngine
```

The `SimplePipelineEngine` is initialized with:
- `get_loader`: A function that returns appropriate data loaders for terms
- `asset_finder`: An AssetFinder that determines which assets exist at which times
- `default_domain`: The default Domain to use when not specified by a pipeline
- `populate_initial_workspace`: A function to set up initial workspace data (optional)
- `default_hooks`: Hooks for instrumenting pipeline execution (optional)

Sources: [zipline/pipeline/engine.py:230-289]()

### ExecutionPlan and TermGraph

The dependency structure of a pipeline is represented by two key classes:

```mermaid
classDiagram
    class TermGraph {
        +graph: DiGraph
        +outputs
        +loadable_terms
        +execution_order(workspace, refcounts)
        +initial_refcounts(initial_terms)
        +decref_dependencies(term, refcounts)
    }
    
    class ExecutionPlan {
        +domain
        +extra_rows
        +offset
        +set_extra_rows(term, all_dates, start_date, end_date)
        +mask_and_dates_for_term(term, root_mask_term, workspace, all_dates)
    }
    
    TermGraph <|-- ExecutionPlan
```

- `TermGraph`: Represents the dependency relationships between terms in a pipeline
- `ExecutionPlan`: Extends TermGraph with metadata about how many extra rows of data are needed for each term

Sources: [zipline/pipeline/graph.py:26-518]()

## Detailed Execution Process

When you call `run_pipeline()`, the engine performs the following steps:

### 1. Domain Resolution

The engine first determines the domain of the pipeline, which defines the trading calendar and asset universe to use. If not explicitly specified in the pipeline, it uses the engine's default domain.

```python
domain = self.resolve_domain(pipeline)
```

Sources: [zipline/pipeline/engine.py:406]()

### 2. Execution Plan Creation

The engine creates an execution plan from the pipeline, which includes:
- Specializing generic LoadableTerms to the specific domain
- Determining how many extra rows of data are needed for each term
- Building a dependency graph to establish computation order

```python
plan = pipeline.to_execution_plan(
    domain, self._root_mask_term, start_date, end_date,
)
```

Sources: [zipline/pipeline/engine.py:408-410]()

### 3. Root Mask Computation

The engine computes the "lifetimes matrix" - a boolean matrix where each entry indicates whether an asset existed on a particular date. This serves as the basis for filtering which securities are included in the pipeline.

```mermaid
graph TD
    A["Find Sessions in Domain"] --> B["Get Asset Lifetimes"]
    B --> C["Filter to Assets That Existed"]
    C --> D["Return Lifetimes Matrix"]
```

Sources: [zipline/pipeline/engine.py:453-536]()

### 4. Workspace Initialization

The engine sets up an initial workspace containing:
- The root mask (asset lifetimes)
- Dates for the mask
- Any pre-computed terms provided by the `populate_initial_workspace` function

Sources: [zipline/pipeline/engine.py:417-426]()

### 5. Execution Order Determination

Using the dependency graph, the engine:
1. Calculates initial reference counts for each term
2. Determines a topological sort order that respects dependencies
3. Creates a list of terms to execute in order

```python
refcounts = plan.initial_refcounts(workspace)
execution_order = plan.execution_order(workspace, refcounts)
```

Sources: [zipline/pipeline/engine.py:428-429]()

### 6. Term Computation

The engine iterates through terms in execution order:

```mermaid
flowchart TD
    A["For Each Term in Execution Order"] --> B{"Is Term in Workspace?"}
    B -- "Yes" --> A
    B -- "No" --> C{"Is Term LoadableTerm?"}
    C -- "Yes" --> D["Get Appropriate Loader"]
    D --> E["Load Data via Loader"]
    E --> G["Add to Workspace"]
    C -- "No" --> F["Compute Term Using Inputs"]
    F --> G
    G --> H["Decrement Refcounts of Inputs"]
    H --> I["Remove Terms with Zero Refcount"]
    I --> A
```

Sources: [zipline/pipeline/engine.py:586-726]()

### 7. Result Formatting

Finally, the engine:
1. Extracts the computed outputs from the workspace
2. Removes extra rows that were only needed for computation
3. Applies the screen (if any) to filter results
4. Converts the results to a MultiIndex DataFrame format

Sources: [zipline/pipeline/engine.py:735-795]()

## Memory Management and Optimization

The Pipeline Engine employs several sophisticated strategies to minimize memory usage:

### Reference Counting

Each term in the pipeline has a reference count tracking how many other terms depend on it:
- Initially, a term's refcount equals its outdegree in the graph (plus one for output terms)
- When a term is computed, its inputs' refcounts are decremented
- When a term's refcount reaches zero, it's removed from the workspace

```python
# Extract refcounting logic
def decref_dependencies(self, term, refcounts):
    garbage = set()
    for parent, _ in self.graph.in_edges([term]):
        refcounts[parent] -= 1
        if refcounts[parent] == 0:
            garbage.add(parent)
    return garbage
```

Sources: [zipline/pipeline/graph.py:204-228]()

### Chunked Execution

For large date ranges, the engine can execute the pipeline in chunks to reduce peak memory usage:

```mermaid
sequenceDiagram
    participant User
    participant Engine as SimplePipelineEngine
    
    User->>Engine: run_chunked_pipeline(pipeline, start, end, chunksize)
    Engine->>Engine: compute_date_range_chunks(domain, start, end, chunksize)
    
    loop For each chunk (start_date, end_date)
        Engine->>Engine: run_pipeline_impl(pipeline, start_date, end_date)
    end
    
    Engine->>Engine: categorical_df_concat(chunks)
    Engine-->>User: return combined results
```

Sources: [zipline/pipeline/engine.py:290-356]()

### Batch Loading

The engine groups loadable terms by loader and required rows, allowing data loaders to fetch multiple columns in a single operation:

```python
# Group terms by loader and extra rows
def loader_group_key(term):
    loader = get_loader(term)
    extra_rows = graph.extra_rows[term]
    return loader, extra_rows

# Group terms to load together
will_be_loaded = graph.loadable_terms - viewkeys(workspace)
loader_groups = groupby(
    loader_group_key,
    (t for t in execution_order if t in will_be_loaded),
)
```

Sources: [zipline/pipeline/engine.py:650-663]()

### Input Pruning

When providing inputs to a term, the engine carefully trims the data to include only the rows needed by that specific term:

```python
def _inputs_for_term(term, workspace, graph, domain, refcounts):
    # For windowed computations
    if term.windowed:
        # Get data with appropriate window offsets
        adjusted_array.traverse(
            window_length=term.window_length,
            offset=offsets[term, input_],
            copy=refcounts[input_] > 1,
        )
    else:
        # For non-windowed computations, just get the necessary slice
        input_data = input_data[offset:]
```

Sources: [zipline/pipeline/engine.py:538-584]()

## Integration with Algorithms

The Pipeline Engine is typically used within a Zipline algorithm through the `attach_pipeline` and `pipeline_output` API functions. When running within an algorithm:

1. Pipelines are attached during the `initialize` method:
   ```python
   def initialize(context):
       attach_pipeline(Pipeline(), 'my_pipeline')
   ```

2. Results are accessed during `before_trading_start`:
   ```python
   def before_trading_start(context, data):
       results = pipeline_output('my_pipeline')
   ```

This integration ensures that all pipeline computations occur before market open on each trading day.

Sources: [tests/pipeline/test_pipeline_algo.py:229-282](), [tests/pipeline/test_pipeline_algo.py:747-790]()

## Testing the Pipeline Engine

The Pipeline Engine is extensively tested with several test cases:

```mermaid
classDiagram
    class BaseUSEquityPipelineTestCase {
        +run_graph(graph, initial_workspace, mask)
        +run_terms(terms, initial_workspace, mask)
        +check_terms(terms, expected, initial_workspace, mask, check)
    }
    
    class WithConstantInputs {
        +START_DATE
        +END_DATE
        +constants
        +loader
        +engine
    }
    
    class ConstantInputTestCase {
        +test_bad_dates()
        +test_fail_usefully_on_insufficient_data()
        +test_same_day_pipeline()
        +test_screen()
        +test_single_factor()
        +test_multiple_rolling_factors()
    }
    
    BaseUSEquityPipelineTestCase <|-- ConstantInputTestCase
    WithConstantInputs <|-- ConstantInputTestCase
```

These tests validate the engine's behavior with different input types, screen conditions, and temporal windows.

Sources: [tests/pipeline/test_engine.py:97-794](), [tests/pipeline/base.py:54-225]()

---

# Page: Data Integration with Blaze

# Data Integration with Blaze

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/test_blaze.py](tests/pipeline/test_blaze.py)
- [zipline/pipeline/loaders/blaze/_core.pyx](zipline/pipeline/loaders/blaze/_core.pyx)
- [zipline/pipeline/loaders/blaze/core.py](zipline/pipeline/loaders/blaze/core.py)

</details>



## Overview

This document details how to integrate external data sources with Zipline's Pipeline API using Blaze. The Blaze integration layer provides a powerful and flexible way to load data from arbitrary sources into Pipeline DataSets, allowing users to incorporate proprietary data or other custom data sources into their algorithmic trading strategies.

For information about the general Pipeline API, see [Pipeline API](#3), and for details about executing pipelines, see [Pipeline Engine and Execution](#3.4).

## What is Blaze?

Blaze is a library that provides a uniform interface to query data from various sources like CSV files, SQL databases, Pandas DataFrames, and more. The integration with Zipline allows this diverse data to be seamlessly incorporated into your Pipeline factors, filters, and classifiers.

```mermaid
graph TD
    subgraph "External Data Sources"
        CSV["CSV Files"]
        SQL["SQL Databases"]
        PD["Pandas DataFrames"]
        Other["Other Sources"]
    end
    
    subgraph "Blaze Layer"
        BlazeExpr["Blaze Expressions"]
    end
    
    subgraph "Zipline Pipeline API"
        FromBlaze["from_blaze()"]
        BlazeLoader["BlazeLoader"]
        DataSet["Pipeline DataSet"]
        Pipeline["Pipeline Computations"]
    end
    
    CSV --> BlazeExpr
    SQL --> BlazeExpr
    PD --> BlazeExpr
    Other --> BlazeExpr
    
    BlazeExpr --> FromBlaze
    FromBlaze --> DataSet
    BlazeLoader --> Pipeline
    DataSet --> Pipeline
```

Sources: [zipline/pipeline/loaders/blaze/core.py:1-137]()

## Data Format Requirements

The Blaze loader expects data in a tabular format with specific columns to properly integrate with Pipeline. These requirements ensure proper time indexing and asset identification.

### Required Column: asof_date

The `asof_date` column is mandatory and represents the date the data point refers to. This is the "effective date" of the data.

### Optional Column: timestamp

The `timestamp` column tells when the data became available to use. This helps prevent look-ahead bias by ensuring you only use data that would have been known at a given point in time. If not provided, `asof_date` is used instead.

### Optional Column: sid

If your data refers to specific assets, include a `sid` column with the security identifier that corresponds to the assets in your Zipline asset finder.

### Example Data Format

Here's what a properly formatted dataset might look like:

```
asof_date  | timestamp   | sid | value
-----------+-------------+-----+------
2014-01-06 | 2014-01-07  | 10  | 0
2014-01-06 | 2014-01-07  | 20  | 1
2014-01-07 | 2014-01-08  | 10  | 1
2014-01-07 | 2014-01-08  | 20  | 2
2014-01-08 | 2014-01-09  | 10  | 2
2014-01-08 | 2014-01-09  | 20  | 3
```

Sources: [zipline/pipeline/loaders/blaze/core.py:10-52]()

## Handling Adjustments and Restatements

One of the key features of the Pipeline API is handling data adjustments and restatements. The Blaze loader supports this through an optional `deltas` expression that contains restatements of the original data.

### Deltas Expression

The `deltas` expression should have the same shape as your baseline table but only includes rows that represent corrections to previously reported data.

For example, if your original data was:

```
asof_date  | value
-----------+------
2014-01-06 | 0
2014-01-07 | 1
2014-01-08 | 2
```

And later you learned that the value for 2014-01-06 was actually -1, and the value for 2014-01-08 was 3, your deltas would be:

```
asof_date  | timestamp   | value
-----------+-------------+------
2014-01-06 | 2014-01-09  | -1
2014-01-08 | 2014-01-10  | 3
```

This allows Pipeline to correctly incorporate these adjustments while maintaining point-in-time accuracy in backtests.

### Checkpoints for Optimization

For performance optimization, you can provide a `checkpoints` expression that contains downsampled data with novel deltas applied. This reduces the amount of data that needs to be searched when performing forward-fill operations.

```mermaid
graph TD
    subgraph "Data Components"
        Baseline["Baseline Data<br>(Primary values)"]
        Deltas["Deltas Data<br>(Corrections/Updates)"]
        Checkpoints["Checkpoints Data<br>(Performance Optimization)"]
    end
    
    subgraph "BlazeLoader Process"
        FromBlaze["from_blaze()"]
        Merge["Merge Data Streams"]
        ProcessAdj["Process Adjustments"]
        CreateArrays["Create Adjusted Arrays"]
    end
    
    subgraph "Pipeline Output"
        AdjustedArray["AdjustedArray<br>(With time-aware adjustments)"]
        Pipeline["Pipeline Computation"]
    end
    
    Baseline --> FromBlaze
    Deltas --> FromBlaze
    Checkpoints --> FromBlaze
    
    FromBlaze --> Merge
    Merge --> ProcessAdj
    ProcessAdj --> CreateArrays
    CreateArrays --> AdjustedArray
    AdjustedArray --> Pipeline
```

Sources: [zipline/pipeline/loaders/blaze/core.py:54-95](), [zipline/pipeline/loaders/blaze/core.py:967-1054]()

## Core Components

The Blaze integration is built around several key components that work together to transform Blaze expressions into Pipeline-compatible objects.

### `from_blaze` Function

This is the main entry point for converting Blaze expressions into Pipeline API objects. Depending on the input shape, it returns either a Pipeline DataSet or a BoundColumn.

```python
# Key parameters for from_blaze
from_blaze(expr,                       # The Blaze expression to convert
           deltas='auto',              # Adjustments data
           checkpoints='auto',         # Optimization checkpoints
           loader=None,                # Custom BlazeLoader instance
           missing_values=None,        # Missing value handlers
           domain=GENERIC)             # Domain for the dataset
```

### `BlazeLoader` Class

This class implements the `PipelineLoader` interface and handles loading data from Blaze expressions into the format required by Pipeline.

### `ExprData` Class

This class stores the Blaze expressions and associated metadata that define a dataset.

```mermaid
graph LR
    subgraph "Conversion Process"
        BlazeExpr["Blaze Expression"]
        FromBlaze["from_blaze()"]
        Dataset["Pipeline DataSet"]
        BoundCol["BoundColumn"]
    end
    
    subgraph "Registration"
        DS["DataSet"]
        BL["BlazeLoader"]
        RegDS["register_dataset()"]
        RegCol["register_column()"]
        ED["ExprData"]
    end
    
    subgraph "Loading"
        LoadAdj["load_adjusted_array()"]
        ArrImpl["array_for_column_impl()"]
        AdjArr["AdjustedArray"]
    end
    
    BlazeExpr --> FromBlaze
    FromBlaze --> |"Table shape"| Dataset
    FromBlaze --> |"Column shape"| BoundCol
    
    Dataset --> RegDS
    BoundCol --> RegCol
    RegDS --> ED
    RegCol --> ED
    
    ED --> LoadAdj
    LoadAdj --> ArrImpl
    ArrImpl --> AdjArr
```

Sources: [zipline/pipeline/loaders/blaze/core.py:533-716](), [zipline/pipeline/loaders/blaze/core.py:810-951]()

## Working with Blaze Expressions

To use Blaze expressions with Pipeline, you need to convert them using the `from_blaze` function. This section explains how to work with different types of expressions.

### Tabular Expressions

When you pass a tabular expression (one with multiple columns), `from_blaze` returns a DataSet with columns corresponding to the fields in your expression.

```python
# Example of using a tabular expression
expr = bz.data(df, name='example', dshape='var * {asof_date: datetime, value: float64, sid: int64}')
my_dataset = from_blaze(expr, loader=my_loader)

# Now you can access columns from the dataset
pipeline.add(my_dataset.value.latest, 'latest_value')
```

### Scalar Expressions

If you pass a field from a larger table (like `expr.value`), `from_blaze` returns a BoundColumn that you can use directly in your pipeline.

```python
# Example of using a scalar expression
value_column = from_blaze(expr.value, loader=my_loader)
pipeline.add(value_column.latest, 'latest_value')
```

### Managing Missing Values

By default, numeric columns use `NaN` as their missing value, but you can customize this with the `missing_values` parameter:

```python
# Specifying custom missing values
my_dataset = from_blaze(
    expr,
    missing_values={'int_value': 0, 'category': None},
    loader=my_loader
)
```

Sources: [zipline/pipeline/loaders/blaze/core.py:96-137](), [tests/pipeline/test_blaze.py:138-216]()

## Data Loading Process

The Blaze loader processes data in a specific sequence to ensure proper time indexing and adjustments. Understanding this process can help you structure your data effectively.

### 1. Time Alignment

The loader uses both `asof_date` and `timestamp` to align data properly with trading days:

- `asof_date` determines which day the data belongs to
- `timestamp` determines when the data is considered "known"

### 2. Forward Filling

Missing values are forward filled from the most recent known value, ensuring continuous data even when observations are sparse.

### 3. Adjustment Processing

When adjustments are provided through `deltas`, they're applied in timestamp order, updating historical values as needed.

```mermaid
sequenceDiagram
    participant User as User Code
    participant FB as from_blaze()
    participant BL as BlazeLoader
    participant AA as AdjustedArray
    participant PE as Pipeline Engine
    
    User->>FB: expr, deltas, checkpoints
    FB->>BL: register_dataset()
    
    Note over BL: Stores expressions for later use
    
    User->>PE: Run pipeline
    PE->>BL: load_adjusted_array()
    
    BL->>BL: Process baseline data
    BL->>BL: Process deltas if provided
    BL->>BL: Apply checkpoints if provided
    
    BL->>AA: Create adjusted arrays
    AA->>PE: Return time-aware data
    PE->>User: Pipeline results
```

Sources: [zipline/pipeline/loaders/blaze/core.py:936-1053](), [zipline/pipeline/loaders/blaze/_core.pyx:164-445]()

## Example: Using Blaze with Pandas DataFrames

Here's a complete example showing how to use Blaze to load data from a Pandas DataFrame into Pipeline:

```python
import pandas as pd
import blaze as bz
from zipline.pipeline import Pipeline
from zipline.pipeline.loaders.blaze import from_blaze

# Create sample data
df = pd.DataFrame({
    'asof_date': pd.date_range('2020-01-01', periods=5),
    'timestamp': pd.date_range('2020-01-02', periods=5),
    'sid': [1, 1, 1, 1, 1],
    'value': [100, 101, 102, 103, 104],
    'category': ['A', 'B', 'A', 'B', 'C']
})

# Convert to Blaze expression
expr = bz.data(df, name='data')

# Create Pipeline dataset
my_data = from_blaze(
    expr,
    loader=None,  # Uses global loader by default
    no_deltas_rule='ignore',
    no_checkpoints_rule='ignore'
)

# Use in a Pipeline
p = Pipeline()
p.add(my_data.value.latest, 'latest_value')
p.add(my_data.value.delta(), 'value_change')
```

Sources: [tests/pipeline/test_blaze.py:138-216](), [tests/pipeline/test_blaze.py:710-802]()

## Special Cases and Considerations

### Working with Macro Data

Macro data (data without a `sid` column) is treated as a special case and is broadcast to all assets in your pipeline.

### Categorical Data

Categorical data is supported through the object dtype, and missing values can be specified for categorical columns.

### Performance Considerations

- Using checkpoints can significantly improve performance for large datasets
- The Blaze loader processes data in a streaming fashion to minimize memory usage
- The `pool` parameter of BlazeLoader can be set to use multiprocessing for parallel data loading

Sources: [tests/pipeline/test_blaze.py:1099-1201]()

## Error Handling and Troubleshooting

Common errors when working with the Blaze loader:

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| `ValueError: no resources provided to compute expr` | Blaze expression has no data source | Provide resources parameter or use bound expression |
| `TypeError: expression was not tabular or array-like` | Expression has wrong dimensionality | Use expression with correct shape |
| `TypeError: The dataset must be a collection of records with at least an 'asof_date' field` | Missing required fields | Ensure data has required columns |
| `TypeError: baseline measure != deltas measure` | Schema mismatch | Make sure deltas have same fields as baseline |

Sources: [tests/pipeline/test_blaze.py:267-338](), [tests/pipeline/test_blaze.py:710-776]()

## Conclusion

The Blaze integration provides a flexible way to incorporate external data into Zipline's Pipeline API. By following the data format requirements and understanding how adjustments are processed, you can seamlessly work with data from various sources in your algorithmic trading strategies.

For more advanced usage, including custom domains and complex expressions, see the relevant test cases and the source code documentation.

---

# Page: Execution System

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/test_blotter.py](tests/test_blotter.py)
- [zipline/finance/commission.py](zipline/finance/commission.py)
- [zipline/finance/slippage.py](zipline/finance/slippage.py)

</details>



The Execution System in Zipline simulates how trading orders are executed in the market, modeling the real-world friction of trading such as price impact (slippage) and transaction costs (commissions). It forms a critical component for creating realistic backtests by ensuring that simulated trades accurately reflect the challenges of real market execution. For information about how orders are managed, see [Blotter and Order Management](#4.1).

## Overview

In any trading system, orders don't simply execute at the exact price you observe when making a decision. The Execution System models this reality by:

1. Determining realistic fill prices based on market conditions (slippage)
2. Calculating transaction costs for each trade (commissions)
3. Managing the state of orders as they progress through their lifecycle

```mermaid
flowchart TB
    subgraph "Order Creation"
        Algo["TradingAlgorithm"]
        Order["Order"]
    end

    subgraph "Execution System"
        Blotter["SimulationBlotter"]
        Slippage["SlippageModel"]
        Commission["CommissionModel"]
        Transaction["Transaction"]
    end

    subgraph "Market Data"
        BarData["BarData"]
    end

    Algo -->|"Creates orders"| Order
    Order -->|"Managed by"| Blotter
    Blotter -->|"Applies"| Slippage
    Blotter -->|"Applies"| Commission
    BarData -->|"Provides market context"| Slippage
    Slippage -->|"Produces"| Transaction
    Transaction -->|"Incurs"| Commission
```

Sources: [zipline/finance/slippage.py:83-215](), [zipline/finance/commission.py:33-73]()

## Order Execution Flow

When an algorithm submits an order, it doesn't immediately execute. Instead, it goes through a series of steps:

1. The algorithm creates an order through API calls
2. The order is placed in the blotter's open orders list
3. On each bar (e.g., minute), the blotter processes open orders:
   - Determines how much of the order can be filled based on market conditions
   - Calculates the fill price using slippage models
   - Creates transactions for the filled portion
   - Calculates commission costs using commission models
4. The resulting transactions are returned to update the algorithm's portfolio and positions

```mermaid
sequenceDiagram
    participant Algorithm as "TradingAlgorithm"
    participant Blotter as "SimulationBlotter"
    participant SlippageModel as "SlippageModel"
    participant CommissionModel as "CommissionModel"
    
    Algorithm->>Blotter: order(asset, amount, style)
    Note over Blotter: Adds order to open_orders
    
    loop For each bar
        Algorithm->>Blotter: get_transactions(bar_data)
        Blotter->>SlippageModel: simulate(bar_data, asset, orders)
        SlippageModel->>SlippageModel: process_order(data, order)
        SlippageModel-->>Blotter: Return execution price and volume
        
        Blotter->>Blotter: Create transaction
        Blotter->>CommissionModel: calculate(order, transaction)
        CommissionModel-->>Blotter: Return commission cost
        
        Blotter-->>Algorithm: Return transactions, commissions
    end
```

Sources: [tests/test_blotter.py:106-190](), [zipline/finance/slippage.py:164-211]()

## Slippage Models

Slippage models simulate the difference between the expected execution price and the actual fill price, which occurs due to market impact, bid-ask spread, and other factors.

### SlippageModel Hierarchy

Zipline provides several built-in slippage models for different simulation needs:

```mermaid
classDiagram
    class SlippageModel {
        <<abstract>>
        +allowed_asset_types
        +volume_for_bar
        +process_order()* 
        +simulate()
    }
    
    class NoSlippage {
        +process_order()
    }
    
    class EquitySlippageModel {
        +allowed_asset_types = (Equity)
    }
    
    class FutureSlippageModel {
        +allowed_asset_types = (Future)
    }
    
    class VolumeShareSlippage {
        +volume_limit
        +price_impact
        +process_order()
    }
    
    class FixedSlippage {
        +spread
        +process_order()
    }
    
    class FixedBasisPointsSlippage {
        +basis_points
        +volume_limit
        +process_order()
    }
    
    class MarketImpactBase {
        <<abstract>>
        +get_txn_volume()*
        +get_simulated_impact()*
        +process_order()
    }
    
    class VolatilityVolumeShare {
        +volume_limit
        +get_simulated_impact()
        +get_txn_volume()
    }
    
    SlippageModel <|-- NoSlippage
    SlippageModel <|-- EquitySlippageModel
    SlippageModel <|-- FutureSlippageModel
    SlippageModel <|-- VolumeShareSlippage
    SlippageModel <|-- FixedSlippage
    SlippageModel <|-- FixedBasisPointsSlippage
    SlippageModel <|-- MarketImpactBase
    MarketImpactBase <|-- VolatilityVolumeShare
```

Sources: [zipline/finance/slippage.py:83-567]()

### Key Slippage Models

#### VolumeShareSlippage
Models slippage as a quadratic function of the order size relative to market volume. Orders to buy will be filled at a price higher than the current price, while orders to sell will be filled at a price lower than the current price.

```
price_impact = price * volume_share^2 * price_impact_constant
```

Where `volume_share` is the percentage of bar volume being filled, capped by `volume_limit`.

#### FixedSlippage
Applies a fixed price difference from the current price for all orders.

#### FixedBasisPointsSlippage
Models slippage as a fixed percentage of price, with a volume limit.

#### VolatilityVolumeShare
Specifically for futures, models slippage based on market impact, which considers both market volatility and order size relative to volume.

Sources: [zipline/finance/slippage.py:247-290](), [zipline/finance/slippage.py:341-374](), [zipline/finance/slippage.py:602-676](), [zipline/finance/slippage.py:524-599]()

## Commission Models

Commission models calculate the transaction costs associated with executing trades. Different brokers and asset classes have different commission structures.

### CommissionModel Hierarchy

```mermaid
classDiagram
    class CommissionModel {
        <<abstract>>
        +allowed_asset_types
        +calculate()*
    }
    
    class NoCommission {
        +calculate()
    }
    
    class EquityCommissionModel {
        +allowed_asset_types = (Equity)
    }
    
    class FutureCommissionModel {
        +allowed_asset_types = (Future)
    }
    
    class PerShare {
        +cost_per_share
        +min_trade_cost
        +calculate()
    }
    
    class PerContract {
        +cost_per_contract
        +exchange_fee
        +min_trade_cost
        +calculate()
    }
    
    class PerTrade {
        +cost
        +calculate()
    }
    
    class PerFutureTrade {
        +cost_per_trade
    }
    
    class PerDollar {
        +cost_per_dollar
        +calculate()
    }
    
    CommissionModel <|-- NoCommission
    CommissionModel <|-- EquityCommissionModel
    CommissionModel <|-- FutureCommissionModel
    EquityCommissionModel <|-- PerShare
    EquityCommissionModel <|-- PerDollar
    FutureCommissionModel <|-- PerContract
    CommissionModel <|-- PerTrade
    PerContract <|-- PerFutureTrade
```

Sources: [zipline/finance/commission.py:33-382]()

### Key Commission Models

#### PerShare
Calculates commission based on the number of shares traded, with an optional minimum cost per trade.

#### PerTrade
Applies a fixed commission per trade, regardless of size.

#### PerContract
For futures, calculates commission based on the number of contracts traded, plus an exchange fee.

#### PerDollar
Calculates commission as a percentage of the total dollar value of the trade.

Sources: [zipline/finance/commission.py:144-187](), [zipline/finance/commission.py:280-319](), [zipline/finance/commission.py:190-277](), [zipline/finance/commission.py:355-382]()

## Blotter

The blotter is responsible for tracking orders and simulating their execution. It maintains the state of all orders and applies the appropriate slippage and commission models to generate transactions.

```mermaid
flowchart LR
    subgraph "Blotter"
        OpenOrders["open_orders (dict)"]
        OrdersDict["orders (dict)"]
        NewOrders["new_orders (list)"]
        SlippageModels["slippage_models (dict)"]
        CommissionModels["commission_models (dict)"]
    end
    
    subgraph "Order Management"
        Order["Order creation"]
        Cancel["Order cancellation"]
        Get["Get transactions"]
        Prune["Prune orders"]
    end
    
    Order -->|"Updates"| OpenOrders
    Order -->|"Updates"| OrdersDict
    Order -->|"Updates"| NewOrders
    Cancel -->|"Updates"| OpenOrders
    Cancel -->|"Updates"| OrdersDict
    Get -->|"Uses"| SlippageModels
    Get -->|"Uses"| CommissionModels
    Get -->|"Reads"| OpenOrders
    Prune -->|"Updates"| OpenOrders
```

Sources: [tests/test_blotter.py:110-190]()

### Order Processing

When the `get_transactions` method is called on the blotter, it:

1. Retrieves all open orders for each asset
2. Applies the appropriate slippage model based on asset type (equity or future)
3. Creates transactions for filled portions of orders
4. Calculates commissions for each transaction
5. Updates order state (filled amounts, commission paid)
6. Returns the created transactions, calculated commissions, and closed orders

This process happens on each bar during the simulation.

### Slippage and Commission Model Selection

The blotter maintains separate slippage and commission models for different asset types:

```python
# Default model mapping in SimulationBlotter
self.slippage_models = {
    Equity: VolumeShareSlippage(),
    Future: VolatilityVolumeShare(volume_limit=DEFAULT_FUTURE_VOLUME_SLIPPAGE_BAR_LIMIT)
}

self.commission_models = {
    Equity: PerShare(),
    Future: PerContract()
}
```

When processing an order, the blotter selects the appropriate model based on the asset type of the order.

Sources: [tests/test_blotter.py:365-412]()

## Custom Execution Models

Zipline allows users to create custom slippage and commission models by subclassing the base models.

### Creating a Custom Slippage Model

To create a custom slippage model, subclass `SlippageModel` and implement the `process_order` method:

```python
class MySlippageModel(SlippageModel):
    def process_order(self, data, order):
        # Custom logic to determine fill price and quantity
        # Return (price, amount) tuple
        return price, amount
```

### Creating a Custom Commission Model

To create a custom commission model, subclass `CommissionModel` and implement the `calculate` method:

```python
class MyCommissionModel(CommissionModel):
    def calculate(self, order, transaction):
        # Custom logic to calculate commission
        # Return commission amount as a float
        return commission_amount
```

Sources: [zipline/finance/slippage.py:83-162](), [zipline/finance/commission.py:33-73]()

## Asset-Type Compatibility

Both slippage and commission models specify which asset types they're compatible with through the `allowed_asset_types` class attribute:

```python
# Base model supports all asset types
SlippageModel.allowed_asset_types = (Equity, Future)

# Specialized models
EquitySlippageModel.allowed_asset_types = (Equity,)
FutureSlippageModel.allowed_asset_types = (Future,)
```

This ensures that appropriate models are used for each asset type.

Sources: [zipline/finance/slippage.py:114-116](), [zipline/finance/commission.py:46]()

## Conclusion

The Execution System in Zipline provides a realistic simulation of order execution by modeling slippage and commission costs. By understanding and configuring these components, users can create more accurate backtests that account for the practical limitations of real-world trading.

---

# Page: Blotter and Order Management

# Blotter and Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/test_blotter.py](tests/test_blotter.py)
- [zipline/finance/commission.py](zipline/finance/commission.py)
- [zipline/finance/slippage.py](zipline/finance/slippage.py)

</details>



## Purpose and Overview

The Blotter is a core component of Zipline's execution system that manages orders and their lifecycle during a trading simulation. It acts as an order management system, tracking order states, applying slippage and commission models, and generating transactions when orders are executed. This page explains the architecture and operation of the Blotter system, how orders are processed, and how it interacts with slippage and commission models.

For information about slippage and commission models specifically, see [Slippage and Commission Models](#4.2).

Sources: [tests/test_blotter.py:1-414]()

## Blotter Architecture

The Blotter is implemented primarily through the `SimulationBlotter` class, which handles the entire order management process. It maintains several key data structures:

- `open_orders`: A dictionary mapping assets to lists of open orders
- `orders`: A dictionary mapping order IDs to order objects
- `new_orders`: A list of newly created orders that haven't been processed yet
- `slippage_models`: A dictionary mapping asset types to slippage models
- `commission_models`: A dictionary mapping asset types to commission models

```mermaid
classDiagram
    class SimulationBlotter {
        +open_orders: dict
        +orders: dict
        +new_orders: list
        +slippage_models: dict
        +commission_models: dict
        +order(asset, amount, style)
        +batch_order(args_list)
        +cancel(order_id)
        +cancel_all_orders_for_asset(asset)
        +reject(order_id, reason)
        +hold(order_id, reason)
        +get_transactions(data)
        +prune_orders(closed_orders)
        +execute_cancel_policy(event)
    }
    
    class Order {
        +id: string
        +asset: Asset
        +amount: int
        +filled: int
        +status: enum
        +created: datetime
        +stop: float
        +limit: float
        +direction: int
        +commission: float
    }
    
    class SlippageModel {
        +process_order(data, order)
        +simulate(data, asset, orders)
    }
    
    class CommissionModel {
        +calculate(order, transaction)
    }
    
    SimulationBlotter "1" --> "*" Order: manages
    SimulationBlotter "1" --> "*" SlippageModel: uses
    SimulationBlotter "1" --> "*" CommissionModel: uses
```

Sources: [tests/test_blotter.py:20-125](), [tests/test_blotter.py:145-191]()

## Order Processing Flow

When the simulation runs, the Blotter's `get_transactions` method is called for each asset on each time step (bar). This method processes open orders and generates transactions based on the current market data.

```mermaid
sequenceDiagram
    participant Algo as "TradingAlgorithm"
    participant Blotter as "SimulationBlotter"
    participant SlipM as "SlippageModel"
    participant CommM as "CommissionModel"
    
    Algo->>Blotter: order(asset, amount, style)
    Note over Blotter: Creates new order
    Blotter-->>Algo: order_id
    
    Algo->>Blotter: get_transactions(bar_data)
    Blotter->>Blotter: Process each asset with open orders
    
    loop For each asset
        Blotter->>SlipM: simulate(bar_data, asset, orders)
        
        loop For each order for asset
            SlipM->>SlipM: process_order(data, order)
            SlipM-->>Blotter: execution_price, execution_volume
            
            alt Execution occurred
                Blotter->>Blotter: Create transaction
                Blotter->>CommM: calculate(order, transaction)
                CommM-->>Blotter: commission_cost
                Blotter->>Blotter: Apply commission to order
            end
        end
    end
    
    Blotter-->>Algo: transactions, commissions, closed_orders
```

The order processing flow follows these steps:

1. The algorithm creates an order through the Blotter.
2. During simulation, the Blotter processes orders for each asset:
   - The slippage model determines if an order can be executed, at what price, and what volume.
   - If an execution occurs, a transaction is created.
   - The commission model calculates the commission for the transaction.
   - The order's status is updated based on whether it was fully or partially filled.

Sources: [tests/test_blotter.py:190-259](), [zipline/finance/slippage.py:162-211]()

## Order Lifecycle and States

Orders in Zipline transition through various states from creation to completion.

```mermaid
stateDiagram-v2
    [*] --> OPEN: order() called
    OPEN --> HELD: hold()
    HELD --> OPEN: Execution occurs
    OPEN --> FILLED: Fully executed
    OPEN --> CANCELLED: cancel()
    OPEN --> REJECTED: reject()
    HELD --> CANCELLED: cancel()
    HELD --> REJECTED: reject()
    FILLED --> [*]
    CANCELLED --> [*]
    REJECTED --> [*]
```

Order states include:
- **OPEN**: The order is active and waiting to be filled.
- **HELD**: The order is temporarily held and won't be filled until it's released.
- **FILLED**: The order has been completely filled.
- **CANCELLED**: The order has been cancelled.
- **REJECTED**: The order has been rejected (e.g., for insufficient funds).

The Blotter provides methods to transition orders between these states:
- `order()`: Creates a new order in the OPEN state.
- `cancel()`: Cancels a specific order.
- `cancel_all_orders_for_asset()`: Cancels all orders for a given asset.
- `reject()`: Rejects an order with an optional reason.
- `hold()`: Puts an order on hold.

Sources: [tests/test_blotter.py:121-154](), [tests/test_blotter.py:155-191](), [tests/test_blotter.py:192-259]()

## Order Creation and Management

### Creating Orders

Orders can be created using the `order()` method, which takes an asset, an amount (positive for buys, negative for sells), and an optional order style (market, limit, stop, stop-limit):

```
order_id = blotter.order(asset, amount, style)
```

Multiple orders can be created at once using the `batch_order()` method, which takes a list of order argument tuples:

```
order_ids = blotter.batch_order([(asset1, amount1, style1), (asset2, amount2, style2), ...])
```

### Order Styles

Zipline supports several order styles that determine how an order is executed:

| Order Style | Description | Parameters |
|-------------|-------------|------------|
| MarketOrder | Executes at the current market price | None |
| LimitOrder | Executes at a price no worse than the specified limit price | limit_price |
| StopOrder | Activates when the price reaches the stop price | stop_price |
| StopLimitOrder | Activates at the stop price and then executes at a price no worse than the limit price | stop_price, limit_price |

Sources: [tests/test_blotter.py:106-119]()

### Managing Orders

The Blotter provides several methods for managing existing orders:

- `cancel(order_id)`: Cancels a specific order.
- `cancel_all_orders_for_asset(asset)`: Cancels all orders for a given asset.
- `reject(order_id, reason='')`: Rejects an order with an optional reason.
- `hold(order_id, reason='')`: Places an order on hold with an optional reason.
- `prune_orders(closed_orders)`: Removes closed orders from the open orders list.

Sources: [tests/test_blotter.py:121-154](), [tests/test_blotter.py:324-346]()

## Slippage Models

Slippage models simulate the impact of an order on the market price. The Blotter uses slippage models to determine the execution price and volume for each order. Different models can be used for different asset types (e.g., equities vs. futures).

```mermaid
classDiagram
    class SlippageModel {
        <<abstract>>
        +allowed_asset_types
        +volume_for_bar: int
        +process_order(data, order)*
        +simulate(data, asset, orders_for_asset)
    }
    
    class VolumeShareSlippage {
        +volume_limit: float
        +price_impact: float
        +process_order(data, order)
    }
    
    class FixedSlippage {
        +spread: float
        +process_order(data, order)
    }
    
    class FixedBasisPointsSlippage {
        +basis_points: float
        +volume_limit: float
        +process_order(data, order)
    }
    
    class NoSlippage {
        +process_order(data, order)
    }
    
    class VolatilityVolumeShare {
        +volume_limit: float
        +eta: dict
        +process_order(data, order)
        +get_simulated_impact()
        +get_txn_volume()
    }
    
    SlippageModel <|-- VolumeShareSlippage
    SlippageModel <|-- FixedSlippage
    SlippageModel <|-- FixedBasisPointsSlippage
    SlippageModel <|-- NoSlippage
    SlippageModel <|-- VolatilityVolumeShare
```

Each slippage model must implement the `process_order` method, which takes a bar data object and an order, and returns the execution price and volume.

Sources: [zipline/finance/slippage.py:83-162](), [zipline/finance/slippage.py:217-359](), [zipline/finance/slippage.py:377-522](), [zipline/finance/slippage.py:524-600](), [zipline/finance/slippage.py:602-677]()

## Commission Models

Commission models calculate the cost of executing a transaction. The Blotter applies commission models after generating transactions. Like slippage models, different commission models can be used for different asset types.

```mermaid
classDiagram
    class CommissionModel {
        <<abstract>>
        +allowed_asset_types
        +calculate(order, transaction)*
    }
    
    class PerShare {
        +cost_per_share: float
        +min_trade_cost: float
        +calculate(order, transaction)
    }
    
    class PerTrade {
        +cost: float
        +calculate(order, transaction)
    }
    
    class PerDollar {
        +cost_per_dollar: float
        +calculate(order, transaction)
    }
    
    class PerContract {
        +cost_per_contract: dict
        +exchange_fee: dict
        +min_trade_cost: float
        +calculate(order, transaction)
    }
    
    class PerFutureTrade {
        +cost_per_trade: dict
        +calculate(order, transaction)
    }
    
    class NoCommission {
        +calculate(order, transaction)
    }
    
    CommissionModel <|-- PerShare
    CommissionModel <|-- PerTrade
    CommissionModel <|-- PerDollar
    CommissionModel <|-- PerContract
    CommissionModel <|-- PerFutureTrade
    CommissionModel <|-- NoCommission
```

Each commission model must implement the `calculate` method, which takes an order and a transaction, and returns the commission cost.

Sources: [zipline/finance/commission.py:33-74](), [zipline/finance/commission.py:144-187](), [zipline/finance/commission.py:280-319](), [zipline/finance/commission.py:355-382](), [zipline/finance/commission.py:190-277]()

## Integration with Algorithm Simulation

The Blotter is a core component of the trading algorithm simulation process. The `TradingAlgorithm` creates a Blotter and uses it to manage orders during the simulation.

```mermaid
graph TD
    subgraph "Simulation Flow"
        TA["TradingAlgorithm"] -->|"initializes"| Blotter["SimulationBlotter"]
        TA -->|"calls order()"| Blotter
        TA -->|"calls get_transactions()"| Blotter
    end
    
    subgraph "Blotter Components"
        Blotter -->|"uses"| SM["SlippageModels"]
        Blotter -->|"uses"| CM["CommissionModels"]
        Blotter -->|"creates"| Txn["Transactions"]
        Blotter -->|"manages"| Orders["Orders"]
    end
    
    subgraph "Order Execution"
        Orders -->|"processed by"| SM
        SM -->|"generates"| Txn
        Txn -->|"processed by"| CM
    end
    
    subgraph "Results"
        Txn -->|"updates"| P["Portfolio"]
        CM -->|"updates"| Acc["Account"]
    end
    
    P -->|"tracked by"| TA
    Acc -->|"tracked by"| TA
```

During each simulation step:

1. The algorithm calls `order()` to create new orders.
2. The algorithm calls `get_transactions()` to process the orders.
3. The Blotter applies slippage models to determine which orders can be executed.
4. For executed orders, the Blotter creates transactions.
5. The Blotter applies commission models to calculate transaction costs.
6. The algorithm updates the portfolio and account based on the transactions and commissions.

Sources: [tests/test_blotter.py:190-259](), [tests/test_blotter.py:260-323]()

## Cancel Policies

The Blotter supports different cancel policies that determine when orders are automatically cancelled:

- `NeverCancel`: Orders are never automatically cancelled.
- `EODCancel`: Orders are cancelled at the end of the day.

Cancel policies are executed through the `execute_cancel_policy` method, which is called with an event type (BAR or SESSION_END).

Sources: [tests/test_blotter.py:155-191]()

## Summary

The Blotter is a central component of Zipline's execution system, responsible for managing orders throughout their lifecycle, from creation to execution or cancellation. It works closely with slippage and commission models to simulate realistic order execution and transaction costs. The Blotter provides a flexible framework for implementing different order types, execution models, and cancellation policies.

---

# Page: Slippage and Commission Models

# Slippage and Commission Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/test_blotter.py](tests/test_blotter.py)
- [zipline/finance/commission.py](zipline/finance/commission.py)
- [zipline/finance/slippage.py](zipline/finance/slippage.py)

</details>



This page documents the slippage and commission models in Zipline, which are used to simulate the price impact of trades and transaction costs in backtesting. Slippage models estimate how orders affect market prices, while commission models calculate the fees charged by brokers and exchanges. Together, they create more realistic backtesting by accounting for execution costs that would occur in real-world trading.

For information about how orders are managed before slippage and commission are applied, see [Blotter and Order Management](#4.1).

## Overview

In Zipline's backtesting engine, the execution process follows this flow:

```mermaid
sequenceDiagram
    participant Algorithm as "TradingAlgorithm"
    participant Blotter as "SimulationBlotter"
    participant SlippageModel
    participant Transaction
    participant CommissionModel
    participant Portfolio
    
    Algorithm->>Blotter: order(asset, amount, style)
    Blotter->>Blotter: add to open_orders
    
    Note over Blotter: During get_transactions
    Blotter->>SlippageModel: simulate(data, asset, orders)
    loop For each order
        SlippageModel->>SlippageModel: check_triggers(order)
        SlippageModel->>SlippageModel: process_order(data, order)
        SlippageModel-->>Blotter: return (price, volume)
        Blotter->>Transaction: create_transaction(order, price, volume)
        Blotter->>CommissionModel: calculate(order, transaction)
        CommissionModel-->>Blotter: return commission amount
    end
    
    Blotter-->>Algorithm: return transactions and commissions
    Algorithm->>Portfolio: update with transactions and commissions
```

Sources: [zipline/finance/slippage.py:164-212](), [zipline/finance/commission.py:48-72]()

## Slippage Models

Slippage models determine the execution price and quantity for orders based on market conditions. Each slippage model implements a different approach to estimating market impact.

### Class Hierarchy

```mermaid
graph TD
    SM["SlippageModel"]
    ESM["EquitySlippageModel"]
    FSM["FutureSlippageModel"]
    NS["NoSlippage"]
    VSS["VolumeShareSlippage"]
    FS["FixedSlippage"]
    MIB["MarketImpactBase"]
    VVS["VolatilityVolumeShare"]
    FBPS["FixedBasisPointsSlippage"]
    
    SM --> ESM
    SM --> FSM
    SM --> NS
    SM --> VSS
    SM --> FS
    SM --> MIB
    SM --> FBPS
    MIB --> VVS
```

Sources: [zipline/finance/slippage.py:83-116](), [zipline/finance/slippage.py:233-244]()

### Base Class: SlippageModel

The `SlippageModel` abstract base class defines the interface for all slippage models. It provides:

- The `simulate` method which processes orders and generates transactions
- Property tracking `volume_for_bar` to manage maximum volume per asset
- Abstract `process_order` method that concrete models must implement

Key methods:
- `process_order(data, order)`: Returns (execution_price, execution_volume)
- `simulate(data, asset, orders_for_asset)`: Processes orders and yields (order, transaction) pairs

Sources: [zipline/finance/slippage.py:83-212]()

### Available Slippage Models

#### NoSlippage

A simplified model where orders fill immediately and completely at the current close price. Primarily used for testing.

```python
# Usage
set_slippage(NoSlippage())
```

Sources: [zipline/finance/slippage.py:217-230]()

#### VolumeShareSlippage

Models slippage as a quadratic function of the percentage of bar volume, which is a common approach in academic literature.

For buy orders:
```
execution_price = price * (1 + price_impact * (volume_share ** 2))
```

For sell orders:
```
execution_price = price * (1 - price_impact * (volume_share ** 2))
```

Parameters:
- `volume_limit`: Maximum percentage of bar volume that can be filled (default: 0.025)
- `price_impact`: Scaling coefficient for price impact (default: 0.1)

Sources: [zipline/finance/slippage.py:247-340]()

#### FixedSlippage

Applies a constant spread to all trades regardless of size.

- Buy orders fill at: `close + (spread / 2)`
- Sell orders fill at: `close - (spread / 2)`

Parameters:
- `spread`: Size of the spread to apply (default: 0.0)

Sources: [zipline/finance/slippage.py:341-374]()

#### VolatilityVolumeShare

Specialized model for futures that accounts for volatility:

```
price_impact = price * (eta * volatility * sqrt(volume_traded / mean_volume)) / 10000
```

Where:
- `eta`: A constant that varies by root symbol
- `volatility`: 20-day annualized volatility
- `volume_traded / mean_volume`: Ratio of order volume to average daily volume

Parameters:
- `volume_limit`: Maximum percentage of bar volume that can be filled
- `eta`: Market impact constant (can be specific per future symbol)

Sources: [zipline/finance/slippage.py:524-599]()

#### FixedBasisPointsSlippage

Models slippage as a fixed percentage of price with volume constraints:

- Buy orders fill at: `price * (1 + basis_points * 0.0001)`
- Sell orders fill at: `price * (1 - basis_points * 0.0001)`

Parameters:
- `basis_points`: Number of basis points of slippage (default: 5)
- `volume_limit`: Maximum fraction of bar volume (default: 0.1)

Note: This is Zipline's default slippage model for equities.

Sources: [zipline/finance/slippage.py:602-676]()

## Commission Models

Commission models calculate transaction costs based on various fee structures used by brokers and exchanges.

### Class Hierarchy

```mermaid
graph TD
    CM["CommissionModel"]
    ECM["EquityCommissionModel"]
    FCM["FutureCommissionModel"]
    NC["NoCommission"]
    PS["PerShare"]
    PC["PerContract"]
    PT["PerTrade"]
    PFT["PerFutureTrade"]
    PD["PerDollar"]
    
    CM --> ECM
    CM --> FCM
    CM --> NC
    CM --> PT
    ECM --> PS
    ECM --> PD
    FCM --> PC
    PC --> PFT
```

Sources: [zipline/finance/commission.py:33-73](), [zipline/finance/commission.py:89-102]()

### Base Class: CommissionModel

The `CommissionModel` abstract base class defines the interface for all commission models, with a required `calculate` method to determine commission costs.

Key method:
- `calculate(order, transaction)`: Returns the commission amount for a transaction

Sources: [zipline/finance/commission.py:33-73]()

### Available Commission Models

#### NoCommission

A model that charges no fees. Primarily used for testing.

```python
# Usage
set_commission(NoCommission())
```

Sources: [zipline/finance/commission.py:76-86]()

#### PerShare

Calculates commission as a fixed cost per share with an optional minimum fee.

Parameters:
- `cost`: Amount per share (default: 0.001, i.e., 0.1 cents)
- `min_trade_cost`: Minimum commission per trade (default: 0.0)

Sources: [zipline/finance/commission.py:144-187]()

#### PerContract

Calculates commission for futures contracts with per-contract fees and exchange fees.

Parameters:
- `cost`: Amount per contract (float or dict mapping symbols to costs)
- `exchange_fee`: Flat fee per trade (float or dict mapping symbols to fees)
- `min_trade_cost`: Minimum commission per trade (default: 0.0)

Sources: [zipline/finance/commission.py:190-277]()

#### PerTrade

Charges a flat commission per trade regardless of size.

Parameters:
- `cost`: Flat amount per trade (default: 0.0)

Sources: [zipline/finance/commission.py:280-319]()

#### PerFutureTrade

Specialized version of PerTrade for futures contracts.

Parameters:
- `cost`: Flat amount per futures trade (default: 0.0)

Sources: [zipline/finance/commission.py:322-352]()

#### PerDollar

Calculates commission as a percentage of trade value.

Parameters:
- `cost`: Commission per dollar (default: 0.0015, i.e., 0.15%)

Sources: [zipline/finance/commission.py:355-382]()

## Integration in the Trading Simulation

Slippage and commission models are integrated into Zipline's simulation through the `SimulationBlotter` class, which applies the appropriate models during order execution.

### Setting Models in an Algorithm

Models can be set in the `initialize` method of your algorithm:

```python
def initialize(context):
    # Apply same models to all asset types
    set_slippage(VolumeShareSlippage(volume_limit=0.025, price_impact=0.1))
    set_commission(PerShare(cost=0.001, min_trade_cost=1.0))
    
    # Or set different models by asset type
    set_slippage(
        us_equities=VolumeShareSlippage(volume_limit=0.025, price_impact=0.1),
        us_futures=VolatilityVolumeShare(volume_limit=0.05)
    )
    set_commission(
        us_equities=PerShare(cost=0.001, min_trade_cost=1.0),
        us_futures=PerContract(cost=0.85, exchange_fee=0.3)
    )
```

Sources: [tests/test_blotter.py:379-412]()

### Default Models

If not explicitly set, Zipline uses these defaults:

- For equities:
  - Slippage: `FixedBasisPointsSlippage(basis_points=5, volume_limit=0.1)`
  - Commission: `PerShare(cost=0.001, min_trade_cost=0.0)`
  
- For futures:
  - Slippage: `VolatilityVolumeShare(volume_limit=0.05)`
  - Commission: `PerContract(cost=0.85, exchange_fee=0.3)`

## Example: Impact on Trading Costs

The following table demonstrates how different models affect the execution of a buy order for 1,000 shares of a stock trading at $50 with 100,000 shares of volume in the current bar:

| Model Combination | Execution Price | Fill Amount | Commission | Total Cost |
|-------------------|----------------|-------------|------------|------------|
| No slippage or commission | $50.00 | 1,000 | $0.00 | $50,000.00 |
| VolumeShareSlippage + PerShare | $50.01 | 1,000 | $1.00 | $50,011.00 |
| FixedSlippage(0.05) + PerTrade(5.0) | $50.025 | 1,000 | $5.00 | $50,030.00 |
| VolumeShareSlippage + PerDollar(0.0015) | $50.01 | 1,000 | $75.02 | $50,085.02 |

This example shows how slippage and commission models can significantly impact simulated trading costs and ultimately affect backtest performance.

Sources: [zipline/finance/slippage.py:247-340](), [zipline/finance/commission.py:144-187](), [zipline/finance/commission.py:280-319](), [zipline/finance/commission.py:355-382]()

## Creating Custom Models

To implement custom slippage or commission models, subclass the appropriate base class and implement the required methods:

```python
class MySlippageModel(SlippageModel):
    def process_order(self, data, order):
        # Custom implementation
        return execution_price, execution_volume

class MyCommissionModel(CommissionModel):
    def calculate(self, order, transaction):
        # Custom implementation
        return commission_amount
```

You can also create asset-specific models by subclassing `EquitySlippageModel`, `FutureSlippageModel`, `EquityCommissionModel`, or `FutureCommissionModel`.

Sources: [zipline/finance/slippage.py:83-116](), [zipline/finance/commission.py:33-73]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/test_adjustments.py](tests/data/test_adjustments.py)
- [tests/data/test_daily_bars.py](tests/data/test_daily_bars.py)
- [tests/data/test_hdf5_daily_bars.py](tests/data/test_hdf5_daily_bars.py)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/pipeline/test_us_equity_pricing_loader.py](tests/pipeline/test_us_equity_pricing_loader.py)
- [zipline/currency.py](zipline/currency.py)
- [zipline/data/_adjustments.pyx](zipline/data/_adjustments.pyx)
- [zipline/data/_equities.pyx](zipline/data/_equities.pyx)
- [zipline/data/_minute_bar_internal.pyx](zipline/data/_minute_bar_internal.pyx)
- [zipline/data/_resample.pyx](zipline/data/_resample.pyx)
- [zipline/data/adjustments.py](zipline/data/adjustments.py)
- [zipline/data/bar_reader.py](zipline/data/bar_reader.py)
- [zipline/data/bcolz_daily_bars.py](zipline/data/bcolz_daily_bars.py)
- [zipline/data/hdf5_daily_bars.py](zipline/data/hdf5_daily_bars.py)
- [zipline/data/in_memory_daily_bars.py](zipline/data/in_memory_daily_bars.py)
- [zipline/data/minute_bars.py](zipline/data/minute_bars.py)
- [zipline/data/resample.py](zipline/data/resample.py)
- [zipline/data/session_bars.py](zipline/data/session_bars.py)
- [zipline/pipeline/loaders/synthetic.py](zipline/pipeline/loaders/synthetic.py)

</details>



This page documents the data management infrastructure in Zipline, explaining how market data is stored, organized, accessed, and processed. The focus is on the various storage formats, data readers/writers, and mechanisms for handling price data, adjustments for corporate actions, and currency-aware operations.

For information about integrating data into the Pipeline API, see [Pipeline API](#3). For details about the execution systems that use this data, see [Execution System](#4).

## Overview of Data Management in Zipline

Zipline's data management system handles three main types of financial data:

1. **Price data (OHLCV)** at both minute and daily frequencies
2. **Corporate actions data** (splits, dividends, mergers)
3. **Asset metadata** with supporting information

The architecture emphasizes efficient storage and retrieval through specialized formats, properly adjusted historical prices, and support for multiple currencies and countries.

```mermaid
graph TD
    subgraph "Data Storage Formats"
        HDF5["HDF5 Daily Bars (.h5)"]
        Bcolz["BColz Minute Bars (.bcolz)"]
        SQLite["SQLite Adjustments DB"]
    end
    
    subgraph "Writer Classes"
        HDF5DailyBarWriter --> HDF5
        BcolzMinuteBarWriter --> Bcolz
        SQLiteAdjustmentWriter --> SQLite
    end
    
    subgraph "Reader Classes"
        HDF5 --> HDF5DailyBarReader
        HDF5 --> MultiCountryDailyBarReader
        Bcolz --> BcolzMinuteBarReader
        SQLite --> SQLiteAdjustmentReader
    end
    
    subgraph "Data Consumers"
        HDF5DailyBarReader --> TradingAlgorithm
        MultiCountryDailyBarReader --> TradingAlgorithm
        BcolzMinuteBarReader --> TradingAlgorithm
        SQLiteAdjustmentReader --> TradingAlgorithm
        
        HDF5DailyBarReader --> PipelineEngine
        BcolzMinuteBarReader --> PipelineEngine
        SQLiteAdjustmentReader --> PipelineEngine
    end
```

Sources: [zipline/data/hdf5_daily_bars.py:1-20](). [zipline/data/minute_bars.py:1-20](). [zipline/data/adjustments.py:1-20]().

## Storage Formats

### HDF5 Daily Bars

Daily bar data is stored in HDF5 format, organizing price information hierarchically by country:

```mermaid
graph TD
    HDF5File["HDF5 File (.h5)"]
    
    subgraph "Country US"
        US_Data["data/"]
        US_Index["index/"]
        US_Lifetimes["lifetimes/"]
        US_Currency["currency/"]
        
        US_Data_Open["open"] 
        US_Data_High["high"]
        US_Data_Low["low"] 
        US_Data_Close["close"]
        US_Data_Volume["volume"]
        
        US_Index_Sid["sid"]
        US_Index_Day["day"]
        
        US_Lifetimes_Start["start_date"]
        US_Lifetimes_End["end_date"]
        
        US_Currency_Code["code"]
    end
    
    HDF5File --> US["US/"]
    HDF5File --> CA["CA/"]
    
    US --> US_Data
    US --> US_Index
    US --> US_Lifetimes
    US --> US_Currency
    
    US_Data --> US_Data_Open
    US_Data --> US_Data_High
    US_Data --> US_Data_Low
    US_Data --> US_Data_Close
    US_Data --> US_Data_Volume
    
    US_Index --> US_Index_Sid
    US_Index --> US_Index_Day
    
    US_Lifetimes --> US_Lifetimes_Start
    US_Lifetimes --> US_Lifetimes_End
    
    US_Currency --> US_Currency_Code
```

Key features:
- OHLCV data stored as scaled uint32 values (using scaling factors for precision)
- Organized with a row per sid and column per session
- Indexed by both assets (sids) and days
- Tracks asset lifetimes (start/end dates)
- Stores currency code for each asset
- Multi-country support with separate groups for each country code

Sources: [zipline/data/hdf5_daily_bars.py:1-98](). [zipline/data/hdf5_daily_bars.py:150-170]().

### BColz Minute Bars

Minute-level price data uses BColz format for efficient compression and access:

```mermaid
graph TD
    RootDir["Root Directory"]
    
    Metadata["metadata.json"]
    subgraph "Asset Directory Structure"
        SidDir0["00/"]
        SidDir1["00/"]
        SidSubdir["00/000001.bcolz/"]
        
        Columns["Columns:"]
        Open["open"]
        High["high"]
        Low["low"]
        Close["close"]
        Volume["volume"]
    end
    
    RootDir --> Metadata
    RootDir --> SidDir0
    SidDir0 --> SidDir1
    SidDir1 --> SidSubdir
    SidSubdir --> Columns
    Columns --> Open
    Columns --> High
    Columns --> Low
    Columns --> Close
    Columns --> Volume
```

Key features:
- Separate bcolz directory for each asset (sid)
- Organized subdirectory structure for filesystem efficiency
- Columns for each OHLCV field
- Asset-specific scaling factors for price fields
- Metadata including:
  - Trading calendar information
  - Start/end session dates
  - Minutes per day
  - OHLC ratio (scaling factor)

Sources: [zipline/data/minute_bars.py:184-437](). [zipline/data/minute_bars.py:52-58]().

### SQLite Adjustments Database

Corporate actions are stored in a SQLite database with dedicated tables:

```mermaid
graph TD
    AdjustmentsDB["SQLite Adjustments DB"]
    
    AdjustmentsDB --> Splits["splits table<br/>sid, ratio, effective_date"]
    AdjustmentsDB --> Mergers["mergers table<br/>sid, ratio, effective_date"]
    AdjustmentsDB --> Dividends["dividends table<br/>sid, ratio, effective_date"]
    
    AdjustmentsDB --> DivPayouts["dividend_payouts table<br/>sid, ex_date, declared_date,<br/>record_date, pay_date, amount"]
    AdjustmentsDB --> StockDivPayouts["stock_dividend_payouts table<br/>sid, ex_date, declared_date,<br/>record_date, pay_date,<br/>payment_sid, ratio"]
```

Key features:
- Tables for splits, mergers, and dividends
- Additional tables for dividend and stock dividend payouts
- Dates stored as seconds since epoch
- Ratios for adjustments (e.g., split ratio, dividend amount)
- Support for querying by date ranges and assets

Sources: [zipline/data/adjustments.py:28-75](). [zipline/data/adjustments.py:87-140]().

## Core Interfaces

Zipline uses a set of abstract base classes to define interfaces for accessing data:

```mermaid
classDiagram
    class BarReader {
        <<abstract>>
        +data_frequency
        +load_raw_arrays()
        +last_available_dt
        +trading_calendar
        +first_trading_day
    }
    
    class MinuteBarReader {
        +data_frequency = "minute"
    }
    
    class SessionBarReader {
        +data_frequency = "session"
        +sessions
    }
    
    class CurrencyAwareSessionBarReader {
        +currency_codes(sids)
    }
    
    BarReader <|-- MinuteBarReader
    BarReader <|-- SessionBarReader
    SessionBarReader <|-- CurrencyAwareSessionBarReader
    
    CurrencyAwareSessionBarReader <|-- HDF5DailyBarReader
    CurrencyAwareSessionBarReader <|-- MultiCountryDailyBarReader
    CurrencyAwareSessionBarReader <|-- BcolzDailyBarReader
    
    MinuteBarReader <|-- BcolzMinuteBarReader
```

Key interfaces:
- **BarReader**: Base abstract class for all data readers
- **MinuteBarReader**: Interface for minute frequency data
- **SessionBarReader**: Interface for daily/session data
- **CurrencyAwareSessionBarReader**: Extends SessionBarReader to handle multiple currencies

Sources: [zipline/data/bar_reader.py:18-42](). [zipline/data/session_bars.py:19-58](). [zipline/data/minute_bars.py:67-71]().

## Reading and Writing Data

### Data Readers

Data readers provide consistent interfaces for accessing price and adjustment data:

```mermaid
graph TD
    subgraph "BarReaders"
        BcolzReader["BcolzMinuteBarReader"]
        HDF5Reader["HDF5DailyBarReader"]
        MultiReader["MultiCountryDailyBarReader"]
    end
    
    subgraph "Methods"
        LoadRawArrays["load_raw_arrays()"]
        GetValue["get_value()"]
        LastTraded["get_last_traded_dt()"]
        Currency["currency_codes()"]
    end
    
    BcolzReader --> LoadRawArrays
    BcolzReader --> GetValue
    BcolzReader --> LastTraded
    
    HDF5Reader --> LoadRawArrays
    HDF5Reader --> GetValue
    HDF5Reader --> LastTraded
    HDF5Reader --> Currency
    
    MultiReader --> LoadRawArrays
    MultiReader --> GetValue
    MultiReader --> LastTraded
    MultiReader --> Currency
    
    subgraph "AdjustmentReaders"
        SQLiteReader["SQLiteAdjustmentReader"]
    end
    
    subgraph "AdjustmentMethods"
        LoadAdj["load_adjustments()"]
        LoadPricing["load_pricing_adjustments()"]
        DividendsExDate["get_dividends_with_ex_date()"]
        StockDividends["get_stock_dividends_with_ex_date()"]
    end
    
    SQLiteReader --> LoadAdj
    SQLiteReader --> LoadPricing
    SQLiteReader --> DividendsExDate
    SQLiteReader --> StockDividends
```

Key features:
- Consistent interface for loading data arrays
- Methods for querying individual values by datetime and asset
- Support for finding the last traded date
- Currency code lookups for assets
- Adjustment readers provide methods for various adjustment types

Sources: [zipline/data/hdf5_daily_bars.py:493-769](). [zipline/data/minute_bars.py:493-883](). [zipline/data/adjustments.py:141-336]().

### Data Writers

Writer classes handle the conversion and storage of data into appropriate formats:

```mermaid
graph TD
    subgraph "Writers"
        BcolzWriter["BcolzMinuteBarWriter"]
        HDF5Writer["HDF5DailyBarWriter"]
        SQLiteWriter["SQLiteAdjustmentWriter"]
    end
    
    subgraph "Input Data"
        OHLCV_Data["OHLCV Data Frames"]
        AdjustmentData["Adjustment Data (splits, dividends, mergers)"]
    end
    
    OHLCV_Data --> BcolzWriter
    OHLCV_Data --> HDF5Writer
    AdjustmentData --> SQLiteWriter
    
    subgraph "Storage"
        BcolzFiles[".bcolz directories"]
        HDF5Files[".h5 files"]
        SQLiteDB["SQLite database"]
    end
    
    BcolzWriter --> BcolzFiles
    HDF5Writer --> HDF5Files
    SQLiteWriter --> SQLiteDB
```

Key operations:
- Validating input data
- Scaling floating-point values for efficient storage
- Writing data to appropriate file formats
- Creating necessary metadata
- Handling edge cases like empty data sets

Sources: [zipline/data/hdf5_daily_bars.py:214-336](). [zipline/data/minute_bars.py:353-446](). [zipline/data/adjustments.py:338-940]().

## Data Processing and Resampling

Zipline includes utilities for processing and resampling data between frequencies:

### Minute to Session Conversion

Methods for aggregating minute data to daily/session bars:

```mermaid
graph TD
    MinuteData["Minute Data"] --> Resampler["minute_to_session functions"]
    
    Resampler --> OpenFunc["_minute_to_session_open"]
    Resampler --> HighFunc["_minute_to_session_high"]
    Resampler --> LowFunc["_minute_to_session_low"]
    Resampler --> CloseFunc["_minute_to_session_close"]
    Resampler --> VolumeFunc["_minute_to_session_volume"]
    
    OpenFunc --> Daily["Daily OHLCV Data"]
    HighFunc --> Daily
    LowFunc --> Daily
    CloseFunc --> Daily
    VolumeFunc --> Daily
```

Key operations:
- First value of day for open
- Maximum value of day for high
- Minimum value of day for low
- Last value of day for close
- Sum of values for volume
- Handling of missing data

Sources: [zipline/data/resample.py:42-100](). [zipline/data/_resample.pyx:18-100]().

### Daily History Aggregator

The `DailyHistoryAggregator` provides on-the-fly aggregation of minute data to daily bars:

```mermaid
graph TD
    MinuteReader["MinuteBarReader"] --> DHA["DailyHistoryAggregator"]
    
    DHA --> Opens["opens(assets, dt)"]
    DHA --> Highs["highs(assets, dt)"]
    DHA --> Lows["lows(assets, dt)"]
    DHA --> Closes["closes(assets, dt)"]
    DHA --> Volumes["volumes(assets, dt)"]
    
    Opens --> History["Algorithm history() calls"]
    Highs --> History
    Lows --> History
    Closes --> History
    Volumes --> History
```

Key features:
- Aggregates minute data on-demand for history calls
- Maintains caching to avoid redundant calculations
- Implements OHLCV aggregation logic for each field
- Handles asset lifetimes and missing data
- Supports sliding window aggregation as simulation progresses

Sources: [zipline/data/resample.py:103-608]().

## Currency Awareness

Zipline supports assets denominated in different currencies:

```mermaid
graph TD
    Assets["Asset Data"] --> Currency["Currency Code (e.g., USD, CAD)"]
    
    Currency --> CurrencyReader["CurrencyAwareSessionBarReader"]
    
    CurrencyReader --> HDF5Reader["HDF5DailyBarReader"]
    CurrencyReader --> MultiReader["MultiCountryDailyBarReader"]
    
    HDF5Reader --> Algorithm["Trading Algorithm"]
    MultiReader --> Algorithm
```

Key features:
- Currency codes stored with assets
- Reader interfaces to access currency information
- Support for multiple countries with different currencies
- ISO-4217 currency representation

Sources: [zipline/data/hdf5_daily_bars.py:147-151](). [zipline/data/session_bars.py:38-58](). [zipline/currency.py:8-77]().

## Error Handling and Edge Cases

The data management system handles various error cases:

```mermaid
graph TD
    Request["Data Request"] --> Validation["Data Validation"]
    
    Validation -->|Valid| Data["Return Data"]
    Validation -->|Invalid| Errors["Error Cases"]
    
    Errors --> NoDataForSid["NoDataForSid"]
    Errors --> NoDataOnDate["NoDataOnDate"]
    Errors --> NoDataBeforeDate["NoDataBeforeDate"]
    Errors --> NoDataAfterDate["NoDataAfterDate"]
    Errors --> WindowLengthTooLong["WindowLengthTooLong"]
```

Common error cases:
- Requesting data for non-existent assets
- Attempting to access data before asset's start date
- Attempting to access data after asset's end date
- Requesting data for non-trading days
- Excessive window lengths for history calls

Sources: [zipline/data/bar_reader.py:18-36](). [zipline/data/hdf5_daily_bars.py:669-680]().

## Usage Patterns

Common usage patterns for the data management system:

### Reading Data for Backtesting

```python
# Creating a daily bar reader from an HDF5 file
reader = HDF5DailyBarReader.from_path('daily_bars.h5', 'US')

# Loading daily OHLCV data for a date range and assets
arrays = reader.load_raw_arrays(
    ['open', 'high', 'low', 'close', 'volume'],
    start_date,
    end_date,
    [1, 2, 3]  # Asset IDs
)

# Getting individual price values
close_price = reader.get_value(sid=1, dt=some_date, field='close')

# Getting last traded date for an asset
last_date = reader.get_last_traded_dt(asset, some_date)
```

### Handling Adjustments

```python
# Loading an adjustments database
adj_reader = SQLiteAdjustmentReader('adjustments.db')

# Getting adjustments for a date range
adjustments = adj_reader.load_adjustments(
    dates,
    assets,
    should_include_splits=True,
    should_include_mergers=True,
    should_include_dividends=True,
    adjustment_type='all'
)

# Getting dividends with a specific ex-date
dividends = adj_reader.get_dividends_with_ex_date(
    assets,
    ex_date,
    asset_finder
)
```

### Data Resampling

```python
# Converting minute data to session data
daily_frame = minute_frame_to_session_frame(minute_frame, calendar)

# Using DailyHistoryAggregator for on-the-fly aggregation
aggregator = DailyHistoryAggregator(
    market_opens,
    minute_reader,
    trading_calendar
)

# Getting daily close prices from minute data
daily_closes = aggregator.closes(assets, dt)
```

Sources: [zipline/data/hdf5_daily_bars.py:554-769](). [zipline/data/adjustments.py:142-205](). [zipline/data/resample.py:42-67]().

---

# Page: Bar Data Readers and Writers

# Bar Data Readers and Writers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/test_daily_bars.py](tests/data/test_daily_bars.py)
- [tests/data/test_hdf5_daily_bars.py](tests/data/test_hdf5_daily_bars.py)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [zipline/currency.py](zipline/currency.py)
- [zipline/data/_equities.pyx](zipline/data/_equities.pyx)
- [zipline/data/_minute_bar_internal.pyx](zipline/data/_minute_bar_internal.pyx)
- [zipline/data/_resample.pyx](zipline/data/_resample.pyx)
- [zipline/data/bar_reader.py](zipline/data/bar_reader.py)
- [zipline/data/bcolz_daily_bars.py](zipline/data/bcolz_daily_bars.py)
- [zipline/data/hdf5_daily_bars.py](zipline/data/hdf5_daily_bars.py)
- [zipline/data/minute_bars.py](zipline/data/minute_bars.py)
- [zipline/data/resample.py](zipline/data/resample.py)
- [zipline/data/session_bars.py](zipline/data/session_bars.py)
- [zipline/pipeline/loaders/synthetic.py](zipline/pipeline/loaders/synthetic.py)

</details>



This page documents Zipline's subsystem for reading and writing bar data (OHLCV: Open, High, Low, Close, Volume) at different frequencies. It covers the interfaces, implementations, and storage formats for both daily (session) and minute bar data. For information about data adjustments for corporate actions, see [Adjustments for Corporate Actions](#5.2).

## Overview

Bar data readers and writers provide standardized interfaces for accessing and persisting market data. Zipline supports multiple storage backends (HDF5 and Bcolz) and different data frequencies (daily/session and minute). The system also handles features like currency tracking, multi-country support, and efficient data retrieval.

```mermaid
graph TD
    subgraph "Abstract Interfaces"
        BarReader["BarReader<br/>(Abstract Base)"]
        SessionBarReader["SessionBarReader<br/>(Daily Data)"]
        MinuteBarReader["MinuteBarReader<br/>(Minute Data)"]
        CurrencyAwareSessionBarReader["CurrencyAwareSessionBarReader"]
        
        BarReader --> SessionBarReader
        BarReader --> MinuteBarReader
        SessionBarReader --> CurrencyAwareSessionBarReader
    end
    
    subgraph "Implementations"
        HDF5DailyBarReader["HDF5DailyBarReader"]
        MultiCountryDailyBarReader["MultiCountryDailyBarReader"]
        BcolzMinuteBarReader["BcolzMinuteBarReader"]
        BcolzDailyBarReader["BcolzDailyBarReader"]
        
        CurrencyAwareSessionBarReader --> HDF5DailyBarReader
        CurrencyAwareSessionBarReader --> MultiCountryDailyBarReader
        MinuteBarReader --> BcolzMinuteBarReader
        SessionBarReader --> BcolzDailyBarReader
    end
    
    subgraph "Writers"
        HDF5DailyBarWriter["HDF5DailyBarWriter"]
        BcolzMinuteBarWriter["BcolzMinuteBarWriter"]
        BcolzDailyBarWriter["BcolzDailyBarWriter"]
    end
```

Sources: [zipline/data/bar_reader.py:43-149](), [zipline/data/hdf5_daily_bars.py:493-852](), [zipline/data/minute_bars.py:67-71](), [zipline/data/session_bars.py:19-58]()

## Reader Interfaces

Bar readers in Zipline follow a common interface hierarchy, starting with the abstract `BarReader` base class.

### BarReader (Base Class)

The foundational interface for all bar data readers. It defines the core methods that any bar reader must implement:

- `load_raw_arrays`: Loads price data for multiple assets over a date range
- `get_value`: Retrieves a single value (e.g., "close") for a specific asset and date
- `get_last_traded_dt`: Finds the last trading time for an asset before a given date

Sources: [zipline/data/bar_reader.py:43-149]()

### SessionBarReader

Extends `BarReader` for daily/session-level data. The key differentiator is the `sessions` property that returns all available trading sessions.

Sources: [zipline/data/session_bars.py:19-36]()

### CurrencyAwareSessionBarReader

Extends `SessionBarReader` to add currency awareness. Adds the `currency_codes` method to retrieve the listing currency for each asset.

Sources: [zipline/data/session_bars.py:38-58]()

### MinuteBarReader

Specializes `BarReader` for minute-frequency data.

Sources: [zipline/data/minute_bars.py:67-71]()

## Reader Implementations

### HDF5DailyBarReader

Reads daily bar data from an HDF5 file format. Key features:

- Country-specific access via a country group in the HDF5 file
- Handles price scaling factors to store floats as integers efficiently
- Currency-aware (implements `currency_codes` method)

```python
# Example usage
reader = HDF5DailyBarReader.from_path('daily_bars.h5', 'US')
open_price = reader.get_value(asset_id, date, 'open')
```

Sources: [zipline/data/hdf5_daily_bars.py:493-817]()

### MultiCountryDailyBarReader

Wrapper around multiple `HDF5DailyBarReader` instances to provide access to data across different countries. It maintains a mapping from assets to their respective country readers.

Sources: [zipline/data/hdf5_daily_bars.py:852-1084]()

### BcolzMinuteBarReader

Reads minute bar data from Bcolz files. Features include:

- Efficient lookups via binary search
- Handles a large volume of minute data
- Calendar-aware to handle market opens/closes

Sources: [zipline/data/minute_bars.py]()

## Writer Implementations

### HDF5DailyBarWriter

Writes daily bar data to an HDF5 file with the following structure:

```mermaid
graph TD
    subgraph "HDF5 File Structure"
        root["HDF5 Root"]
        countries["Countries (US, CA, etc.)"]
        data["data/"]
        index["index/"]
        lifetimes["lifetimes/"]
        currency["currency/"]
        
        root --> countries
        countries --> data
        countries --> index
        countries --> lifetimes
        countries --> currency
        
        data --> open["open dataset"]
        data --> high["high dataset"]
        data --> low["low dataset"]
        data --> close["close dataset"]
        data --> volume["volume dataset"]
        
        index --> sid["sid dataset"]
        index --> day["day dataset"]
        
        lifetimes --> start_date["start_date dataset"]
        lifetimes --> end_date["end_date dataset"]
        
        currency --> code["code dataset"]
    end
```

Key features:
- Stores data for multiple countries
- Applies scaling factors to convert floats to uint32 for efficient storage
- Tracks asset lifetimes and currencies

Sources: [zipline/data/hdf5_daily_bars.py:214-452]()

### BcolzMinuteBarWriter

Writes minute bar data to Bcolz files with the following organization:

```mermaid
graph TD
    subgraph "Bcolz Minute Bar Structure"
        root["Root Directory"]
        metadata["metadata.json"]
        asset_dirs["Asset Directories (SID-based)"]
        asset_ctables["Asset CTables"]
        
        root --> metadata
        root --> asset_dirs
        asset_dirs --> asset_ctables
        
        asset_ctables --> open_col["open column"]
        asset_ctables --> high_col["high column"]
        asset_ctables --> low_col["low column"]
        asset_ctables --> close_col["close column"]
        asset_ctables --> volume_col["volume column"]
    end
```

Key features:
- Stores one Bcolz ctable per asset
- Organizes SIDs into subdirectories to limit directory size
- Stores metadata including calendar information
- Applies OHLC ratio to convert float prices to integers

Sources: [zipline/data/minute_bars.py:353-846]()

### BcolzDailyBarWriter

Writes daily bar data to Bcolz ctables. Similar to the minute writer but optimized for daily frequency.

Sources: [zipline/data/bcolz_daily_bars.py:117-452]()

## Data Formats

### HDF5 Daily Bar Format

The HDF5 daily bar format is organized by country, with each country having a group that contains four subgroups:

1. **`/data`**: 2D arrays with shape (sids, days) for each OHLCV field
2. **`/index`**: Contains sid and day indices to map array positions
3. **`/lifetimes`**: Contains start and end dates for each asset
4. **`/currency`**: Contains currency codes for each asset

Each price field is stored as a scaled uint32 to optimize storage (typically multiplied by 1000).

Sources: [zipline/data/hdf5_daily_bars.py:1-97]()

### Bcolz Minute Bar Format

The Bcolz minute bar format uses the following structure:

1. **Root directory**: Contains metadata and per-asset subdirectories
2. **Metadata file**: Includes calendar info, OHLC ratios, etc.
3. **Asset subdirectories**: Organized to limit directory size (`00/00/000001.bcolz`)
4. **Bcolz ctables**: One per asset, with columns for OHLCV fields

Features:
- The open, high, low, and close columns use a scaling factor (default 1000)
- Minutes are implicitly indexed from market open
- Padded with zeros/NaNs for missing data

Sources: [zipline/data/minute_bars.py:354-441]()

## Data Loading Process

```mermaid
sequenceDiagram
    participant Reader as "Bar Reader"
    participant Loader as "load_raw_arrays()"
    participant Internal as "_read_bcolz_data() or HDF5 read"
    
    Note over Reader, Internal: Reading process
    
    Reader->>Loader: load_raw_arrays(columns, start, end, assets)
    Loader->>Loader: Validate dates & assets
    Loader->>Loader: Compute date range indices
    Loader->>Internal: Read raw data from storage
    Internal->>Loader: Return scaled integer data
    Loader->>Loader: Convert integers to floats (if necessary)
    Loader->>Reader: Return arrays with shape (dates, assets)
```

Sources: [zipline/data/hdf5_daily_bars.py:554-620](), [zipline/data/_equities.pyx:146-238]()

## Integration with Data Portal

Bar readers are used by the DataPortal component to provide data to trading algorithms:

```mermaid
graph TD
    subgraph "Data Access Layer"
        DataPortal["DataPortal"]
        Readers["Bar Readers"]
        AssetFinder["AssetFinder"]
    end
    
    subgraph "Algorithm Execution"
        TradingAlgorithm["TradingAlgorithm"]
    end
    
    TradingAlgorithm -->|"requests data via"| DataPortal
    DataPortal -->|"uses"| Readers
    DataPortal -->|"resolves assets via"| AssetFinder
    
    Readers -->|"loads from"| Storage["Storage (HDF5/Bcolz)"]
```

Sources: [zipline/data/hdf5_daily_bars.py](), [zipline/data/minute_bars.py]()

## Resampling

Zipline provides utilities to convert between different data frequencies:

### Minute to Session Conversion

The `minute_to_session` function resamples minute data to session (daily) data using different aggregation rules for each field:
- `open`: First non-NaN value
- `high`: Maximum value
- `low`: Minimum value
- `close`: Last non-NaN value
- `volume`: Sum of all values

```python
# Example of converting from minute to session
session_frame = minute_frame_to_session_frame(minute_frame, calendar)
```

Sources: [zipline/data/resample.py:42-66](), [zipline/data/resample.py:69-100]()

### DailyHistoryAggregator

A special aggregator that computes daily metrics on-the-fly from minute data, used for historical lookbacks within a trading algorithm.

Sources: [zipline/data/resample.py:103-639]()

## Advanced Features

### Currency Support

The `CurrencyAwareSessionBarReader` interface adds currency code tracking to session bar readers. This allows algorithms to properly handle assets that trade in different currencies.

```python
# Getting currency codes for assets
currency_codes = bar_reader.currency_codes(sids)
```

Sources: [zipline/data/session_bars.py:38-58](), [zipline/data/hdf5_daily_bars.py:702-726]()

### Multi-Country Support

The `MultiCountryDailyBarReader` combines multiple country-specific readers into a single interface. It maintains a mapping from assets to countries and delegates queries to the appropriate underlying reader.

Sources: [zipline/data/hdf5_daily_bars.py:852-1084]()

### Error Handling

Bar readers provide specialized error classes to handle common issues:
- `NoDataForSid`: Asset doesn't exist in the data
- `NoDataOnDate`: No data available for the requested date
- `NoDataBeforeDate`: Request date is before asset's first trading day
- `NoDataAfterDate`: Request date is after asset's last trading day

Sources: [zipline/data/bar_reader.py:18-36]()

## Performance Considerations

Both HDF5 and Bcolz formats use optimization techniques to improve performance:

1. **Integer Storage**: Float values are scaled and stored as integers to reduce space
2. **Columnar Storage**: Data is organized in columns for efficient retrieval of specific fields
3. **Chunking**: Data is chunked to optimize read patterns (by date for HDF5, by asset for Bcolz)
4. **Compression**: Both formats support data compression to reduce disk space

Sources: [zipline/data/hdf5_daily_bars.py:165-170](), [zipline/data/minute_bars.py:426-438]()

---

# Page: Adjustments for Corporate Actions

# Adjustments for Corporate Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/test_adjustments.py](tests/data/test_adjustments.py)
- [tests/pipeline/test_us_equity_pricing_loader.py](tests/pipeline/test_us_equity_pricing_loader.py)
- [zipline/data/_adjustments.pyx](zipline/data/_adjustments.pyx)
- [zipline/data/adjustments.py](zipline/data/adjustments.py)
- [zipline/data/in_memory_daily_bars.py](zipline/data/in_memory_daily_bars.py)

</details>



## Overview

This page documents how Zipline handles adjustments for corporate actions such as stock splits, mergers, and dividends. These adjustments are critical for accurate backtesting because they account for historical changes in asset prices that don't reflect actual market performance.

The adjustment system ensures that algorithms see consistent price series even when stocks undergo corporate actions that would otherwise cause artificial price jumps or drops. For information about accessing the underlying bar data that these adjustments are applied to, see [Bar Data Readers and Writers](#5.1).

## Corporate Actions and Their Effects

Zipline handles three primary types of corporate actions:

| Action Type | Effect on Price | Effect on Volume | Adjustment Ratio |
|-------------|----------------|-----------------|------------------|
| **Splits** | Multiplied by ratio | Divided by ratio | Share factor |
| **Mergers** | Multiplied by ratio | No effect | Acquisition ratio |
| **Dividends** | Multiplied by ratio | No effect | 1.0 - (dividend_amount / previous_close) |

### Stock Splits

When a company splits its stock (e.g., 2-for-1 split), the share price is cut in half, but shareholders own twice as many shares. For historical data, we must adjust pre-split prices downward to maintain a consistent series.

### Mergers and Acquisitions

When a company is acquired, its shares are typically converted to the acquiring company's shares at some ratio. This requires price adjustments to historical data.

### Dividends

Cash dividends reduce a company's value by the dividend amount. On the ex-dividend date, the stock price typically drops by approximately the dividend amount. Adjustment ratios for dividends are calculated as `1.0 - (dividend_amount / previous_closing_price)`.

### Stock Dividends

Unlike cash dividends, stock dividends involve paying shareholders in additional shares of stock. Zipline tracks these separately as they have different tax implications and effects.

Sources: [zipline/data/adjustments.py:30-46](), [zipline/data/adjustments.py:456-504]()

## Adjustment System Architecture

```mermaid
flowchart TD
    subgraph "Adjustment Data Storage"
        SQLiteDB["SQLite Adjustment Database"]
        SQLiteDB --> |stores| SplitsTable["Splits Table"]
        SQLiteDB --> |stores| MergersTable["Mergers Table"]
        SQLiteDB --> |stores| DividendsTable["Dividends Table"]
        SQLiteDB --> |stores| DivPayoutsTable["Dividend Payouts Table"]
        SQLiteDB --> |stores| StockDivTable["Stock Dividend Payouts Table"]
    end

    subgraph "Adjustment Writers"
        AdjWriter["SQLiteAdjustmentWriter"]
        AdjWriter --> |writes| SQLiteDB
        BarReader["Equity Daily Bar Reader"] --> |provides price data for| AdjWriter
    end

    subgraph "Adjustment Readers"
        AdjReader["SQLiteAdjustmentReader"]
        SQLiteDB --> |read by| AdjReader
        AdjReader --> |produces| Adjustments["Adjustment Mappings"]
        Adjustments --> |contains| PriceAdj["Price Adjustments"]
        Adjustments --> |contains| VolumeAdj["Volume Adjustments"]
    end

    subgraph "Pipeline & Algorithm"
        DataPortal["DataPortal"] --> |uses| AdjReader
        PricingLoader["USEquityPricingLoader"] --> |uses| AdjReader
    end
```

The adjustment system in Zipline is built around SQLite database storage, with two primary components:

1. **SQLiteAdjustmentWriter**: Creates and populates the adjustment database.
2. **SQLiteAdjustmentReader**: Reads adjustments from the database for use during backtesting.

The database contains several tables:
- `splits`: Records stock splits
- `mergers`: Records company mergers
- `dividends`: Contains calculated dividend ratios
- `dividend_payouts`: Records dividend details
- `stock_dividend_payouts`: Records stock dividend details

Sources: [zipline/data/adjustments.py:29](), [zipline/data/adjustments.py:87-140](), [zipline/data/adjustments.py:338-703]()

## Adjustment Database Schema

The database tables store different information depending on the type of corporate action:

```mermaid
erDiagram
    "splits" {
        int effective_date "Seconds since epoch"
        float ratio "Split ratio"
        int sid "Asset ID"
    }
    "mergers" {
        int effective_date "Seconds since epoch"
        float ratio "Merger ratio"
        int sid "Asset ID"
    }
    "dividends" {
        int effective_date "Seconds since epoch"
        float ratio "Calculated ratio (1 - amount/price)"
        int sid "Asset ID"
    }
    "dividend_payouts" {
        int sid "Asset ID"
        int ex_date "Ex-dividend date"
        int declared_date "Announcement date"
        int record_date "Record date"
        int pay_date "Payment date"
        float amount "Dividend amount"
    }
    "stock_dividend_payouts" {
        int sid "Asset ID"
        int ex_date "Ex-dividend date"
        int declared_date "Announcement date"
        int record_date "Record date"
        int pay_date "Payment date"
        int payment_sid "Asset ID for payment stock"
        float ratio "Stock dividend ratio"
    }
```

Dates are stored as integer seconds since the Unix epoch for efficient storage and querying. The `ratio` field indicates how to adjust earlier prices to account for the corporate action.

Sources: [zipline/data/adjustments.py:49-74](), [zipline/data/adjustments.py:102-126]()

## Calculating Adjustment Ratios

### Split and Merger Ratios

For splits and mergers, the adjustment ratios are provided directly in the input data.

### Dividend Ratios

For cash dividends, Zipline calculates the adjustment ratio as:

```
ratio = 1.0 - (dividend_amount / price_before_ex_date)
```

This calculation requires access to the closing price on the day before the ex-dividend date, which is why the `SQLiteAdjustmentWriter` requires a daily bar reader to be passed during initialization.

```python
# Example from code:
previous_close = close[date_ix - 1, sids_ix]
amount = dividends.amount.values[mask]
ratio = 1.0 - amount / previous_close
```

Zipline validates these ratios and omits invalid adjustments when:
1. The dividend amount exceeds the stock price (resulting in a negative ratio)
2. The dividend amount equals the stock price (resulting in a zero ratio)
3. Price data is unavailable for the needed date

Sources: [zipline/data/adjustments.py:456-530](), [tests/data/test_adjustments.py:88-205]()

## Loading and Applying Adjustments

```mermaid
sequenceDiagram
    participant Pipeline as Pipeline/Algorithm
    participant Loader as USEquityPricingLoader
    participant AdjReader as SQLiteAdjustmentReader
    participant BarReader as Daily Bar Reader
    
    Pipeline->>Loader: load_adjusted_array(columns, dates, sids)
    Loader->>AdjReader: load_pricing_adjustments(columns, dates, sids)
    AdjReader->>AdjReader: load_adjustments(dates, sids, adjustment_type)
    
    alt Includes price adjustments
        AdjReader->>AdjReader: Query splits, mergers, dividends
    else Includes volume adjustments only
        AdjReader->>AdjReader: Query splits only
    end
    
    AdjReader-->>Loader: Return adjustment mappings
    Loader->>BarReader: Load raw price data
    Loader->>Loader: Apply adjustments to raw data
    Loader-->>Pipeline: Return adjusted array
```

The adjustment application process involves:

1. **Loading Adjustments**: The `SQLiteAdjustmentReader.load_adjustments()` method queries the SQLite database for relevant adjustments based on the requested date range and asset IDs.

2. **Filtering Adjustments**: Only adjustments with effective dates within the requested range are included.

3. **Creating Adjustment Objects**: For each adjustment, a `Float64Multiply` object is created that specifies:
   - The rows (dates) affected by the adjustment
   - The columns (assets) affected
   - The multiplication ratio to apply

4. **Applying to Historical Data**: Adjustments are applied retrospectively to all data points prior to the effective date. For example, if a 2:1 split occurs on January 15, all prices before January 15 are divided by 2.

Sources: [zipline/data/_adjustments.pyx:163-327](), [tests/pipeline/test_us_equity_pricing_loader.py:394-437](), [tests/pipeline/test_us_equity_pricing_loader.py:559-576]()

## Using Adjustment Data in Algorithms

Within a Zipline algorithm, adjustments are typically transparent to the user, as the DataPortal automatically applies them when providing historical data. However, you can access dividend information directly:

```python
# Example of accessing upcoming dividends in an algorithm
def before_trading_start(context, data):
    next_ex_date = data.current_dt.floor('1D')
    cash_dividends = data.fetcher_dividends_for_date(next_ex_date)
    stock_dividends = data.fetcher_stock_dividends_for_date(next_ex_date)
```

The `SQLiteAdjustmentReader` provides methods to directly access dividend information:
- `get_dividends_with_ex_date(assets, date, asset_finder)`
- `get_stock_dividends_with_ex_date(assets, date, asset_finder)`

These methods return dividend objects with information about the affected asset, amount, and payment date.

Sources: [zipline/data/adjustments.py:221-266]()

## Testing Adjustment Data

Zipline includes comprehensive tests for the adjustment system, including:

1. **Dividend Ratio Calculation Tests**: Verifies proper calculation of dividend adjustment ratios, including handling of edge cases.

2. **Adjustment Application Tests**: Ensures adjustments are correctly applied to historical data.

3. **Empty Data Tests**: Verifies the system handles missing data gracefully.

The test suite provides examples of how adjustments are expected to modify historical data and can be a valuable reference for understanding the system behavior.

Sources: [tests/data/test_adjustments.py:88-205](), [tests/pipeline/test_us_equity_pricing_loader.py:578-658]()

## Integration with the Pipeline API

When using Zipline's Pipeline API, adjustments are automatically applied to historical data. The `USEquityPricingLoader` uses the `SQLiteAdjustmentReader` to load and apply adjustments to raw pricing data before it's used in Pipeline computations.

This ensures that all factors, filters, and classifiers operate on properly adjusted data, providing consistent results regardless of corporate actions in the historical record.

Sources: [tests/pipeline/test_us_equity_pricing_loader.py:512-551](), [tests/pipeline/test_us_equity_pricing_loader.py:592-658]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.travis.yml](.travis.yml)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [ci/travis/overwrite_requirements.sh](ci/travis/overwrite_requirements.sh)
- [etc/conda_build_matrix.py](etc/conda_build_matrix.py)
- [etc/dev-install](etc/dev-install)
- [tests/data/test_dispatch_bar_reader.py](tests/data/test_dispatch_bar_reader.py)
- [tests/test_api_shim.py](tests/test_api_shim.py)
- [tests/test_bar_data.py](tests/test_bar_data.py)
- [tests/test_data_portal.py](tests/test_data_portal.py)
- [tests/test_history.py](tests/test_history.py)
- [zipline/_protocol.pyx](zipline/_protocol.pyx)
- [zipline/data/data_portal.py](zipline/data/data_portal.py)
- [zipline/testing/__init__.py](zipline/testing/__init__.py)
- [zipline/testing/core.py](zipline/testing/core.py)
- [zipline/testing/fixtures.py](zipline/testing/fixtures.py)

</details>



This page provides a comprehensive guide to developing and testing code within the Zipline codebase. It covers setting up a development environment, understanding the testing framework, running tests, and working with the continuous integration systems. For information about specific API components, see [Core Architecture](#2).

## Setting Up a Development Environment

Zipline uses a carefully managed dependency setup to ensure consistent behavior across environments. The development installation process is streamlined through a dedicated script.

### Development Installation

To set up a development environment, use the `etc/dev-install` script. This script:

1. Installs a specific version of pip and setuptools
2. Installs any external requirements specified in `EXTERNAL_REQUIREMENTS` environment variable
3. Installs build requirements from `etc/requirements_build.in` constrained by `etc/requirements_locked.txt`
4. Installs Zipline in development mode with all dependencies

```bash
./etc/dev-install
```

For specialized environments or CI systems, additional arguments can be passed to pip through this script:

```bash
./etc/dev-install --cache-dir=/path/to/cache
```

Sources: [etc/dev-install]()

### Dependency Management

Zipline manages dependencies using pinned requirement files:

- `etc/requirements_locked.txt` - Core dependencies with exact versions
- `etc/requirements_build.in` - Build dependencies
- `etc/requirements_blaze.in` - Additional requirements for Blaze integration

Dependency conflicts are carefully managed to ensure reproducible builds, with some packages requiring specific compilation flags:

```
# bcolz has to be compiled against our specific version of numpy:
# by default, it uses an incompatible pre-compiled binary.
python -m pip install --no-binary=bcolz -e .[all] -r etc/requirements_blaze.in -c etc/requirements_locked.txt $@
```

Sources: [etc/dev-install]()

## Testing Framework Architecture

Zipline has a sophisticated testing framework that extends Python's unittest framework with specialized fixtures for testing financial algorithms and data handling.

```mermaid
classDiagram
    class TestCase {
        +setUp()
        +tearDown()
    }
    class ZiplineTestCase {
        -_class_teardown_stack
        -_instance_teardown_stack
        +init_class_fixtures()
        +init_instance_fixtures()
        +enter_class_context()
        +enter_instance_context()
        +add_class_callback()
        +add_instance_callback()
    }
    class WithAssetFinder {
        +ASSET_FINDER_EQUITY_SIDS
        +ASSET_FINDER_EQUITY_SYMBOLS
        +asset_finder
        +make_equity_info()
        +make_futures_info()
    }
    class WithDataPortal {
        +data_portal
    }
    class WithTradingCalendars {
        +TRADING_CALENDAR_STRS
        +trading_calendar
        +trading_calendars
    }
    class WithTmpDir {
        +TMP_DIR_PATH
        +tmpdir
    }
    class WithBenchmarkReturns {
        +BENCHMARK_RETURNS
    }
    class CustomTestCase {
        +test_specific_behavior()
    }

    TestCase <|-- ZiplineTestCase
    ZiplineTestCase <|-- WithAssetFinder
    ZiplineTestCase <|-- WithTradingCalendars
    ZiplineTestCase <|-- WithTmpDir
    WithAssetFinder <|-- WithDataPortal
    WithTradingCalendars <|-- WithBenchmarkReturns
    ZiplineTestCase <|-- CustomTestCase
```

Sources: [zipline/testing/fixtures.py:102-256]()

### Base Test Case

The `ZiplineTestCase` class extends Python's unittest framework to provide robust setup and teardown of test fixtures, ensuring proper resource management even when exceptions occur.

Key features:
- Resource cleanup using `ExitStack` to ensure proper cleanup even during failures
- Separate class-level and instance-level fixtures
- Hooks for test classes to initialize their own fixtures
- Automatic attribute cleanup between tests

```python
# No need to override setUp or tearDown. Instead, implement these methods:
def init_class_fixtures(self):
    # Initialize class-level resources
    super(MyTestCase, self).init_class_fixtures()
    # Your class fixture initialization code

def init_instance_fixtures(self):
    # Initialize per-test resources
    super(MyTestCase, self).init_instance_fixtures()
    # Your instance fixture initialization code
```

Sources: [zipline/testing/fixtures.py:102-256](), [zipline/testing/fixtures.py:715-758]()

### Fixture Mixins

Zipline provides a rich set of mixin classes that can be combined to create test environments with specific capabilities:

```mermaid
graph TD
    subgraph "Core Test Infrastructure"
        ZTC["ZiplineTestCase"]
        WDD["WithDefaultDateBounds"]
        WL["WithLogger"]
    end

    subgraph "Asset System Fixtures"
        WAF["WithAssetFinder"]
        WTC["WithTradingCalendars"]
        WBR["WithBenchmarkReturns"]
        WSP["WithSimParams"]
        WTS["WithTradingSessions"]
    end

    subgraph "Data Fixtures"
        WEDBD["WithEquityDailyBarData"]
        WFDBD["WithFutureDailyBarData"]
        WBEDBS["WithBcolzEquityDailyBarReader"]
        WBEDBS["WithBcolzEquityDailyBarWriter"]
        WDP["WithDataPortal"]
    end

    subgraph "Storage Fixtures"
        WTD["WithTmpDir"]
        WITD["WithInstanceTmpDir"]
    end

    ZTC --> WDD
    ZTC --> WL
    WDD --> WAF
    WDD --> WTC
    WTC --> WBR
    WDD --> WSP
    WDD --> WTS
    WAF --> WEDBD
    WAF --> WFDBD
    WEDBD --> WBEDBS
    WTD --> WBEDBS
    WDP -.-> WBEDBS
    WDP -.-> WEDBD
    WDP -.-> WFDBD
```

Sources: [zipline/testing/fixtures.py:293-989]()

Key fixture mixins include:

1. **WithAssetFinder** - Provides an asset finder with equity and future data
2. **WithTradingCalendars** - Sets up trading calendars for different assets
3. **WithDataPortal** - Creates a data portal for accessing market data
4. **WithTmpDir** - Creates temporary directories for test data
5. **WithBenchmarkReturns** - Provides benchmark return data for performance testing

These mixins can be combined to create specialized test cases:

```python
class MyAlgorithmTestCase(WithDataPortal, WithBenchmarkReturns, ZiplineTestCase):
    # Your tests that need data access and benchmark returns
```

Sources: [zipline/testing/fixtures.py:339-466](), [zipline/testing/fixtures.py:500-557](), [zipline/testing/fixtures.py:715-758]()

### Data Utilities for Testing

Zipline provides helper functions for creating realistic test data:

| Function | Description |
|----------|-------------|
| `create_minute_bar_data` | Generate minute bar data for assets |
| `create_daily_bar_data` | Generate daily bar data for assets |
| `create_minute_df_for_asset` | Create DataFrame of minute data for a single asset |
| `create_daily_df_for_asset` | Create DataFrame of daily data for a single asset |
| `make_simple_equity_info` | Create basic equity metadata |
| `write_minute_data` | Write minute bar data to disk |
| `write_daily_data` | Write daily bar data to disk |

Sources: [zipline/testing/core.py:423-525](), [zipline/testing/core.py:527-599]()

## Writing Tests

### Test Case Lifecycle

The Zipline test framework follows a structured lifecycle for setting up and tearing down test fixtures:

```mermaid
sequenceDiagram
    participant TestRunner
    participant ZiplineTestCase
    participant Mixins
    participant TestCase

    TestRunner->>ZiplineTestCase: setUpClass()
    ZiplineTestCase->>Mixins: init_class_fixtures()
    Mixins->>ZiplineTestCase: enter_class_context()
    Note over ZiplineTestCase,Mixins: Class-level fixtures initialized
    
    loop For each test method
        TestRunner->>ZiplineTestCase: setUp()
        ZiplineTestCase->>Mixins: init_instance_fixtures()
        Mixins->>ZiplineTestCase: enter_instance_context()
        Note over ZiplineTestCase,Mixins: Instance-level fixtures initialized
        
        ZiplineTestCase->>TestCase: test_method()
        Note over TestCase: Test runs
        
        TestRunner->>ZiplineTestCase: tearDown()
        ZiplineTestCase->>ZiplineTestCase: _instance_teardown_stack.close()
        Note over ZiplineTestCase: Instance-level fixtures cleaned up
    end
    
    TestRunner->>ZiplineTestCase: tearDownClass()
    ZiplineTestCase->>ZiplineTestCase: _class_teardown_stack.close()
    Note over ZiplineTestCase: Class-level fixtures cleaned up
```

Sources: [zipline/testing/fixtures.py:122-171](), [zipline/testing/fixtures.py:203-232]()

### Example Test Case

Here's an example of a typical test case in Zipline:

```python
class TestMinuteBarData(WithCreateBarData,
                        WithBarDataChecks,
                        WithDataPortal,
                        ZiplineTestCase):
    START_DATE = pd.Timestamp('2016-01-05', tz='UTC')
    END_DATE = pd.Timestamp('2016-01-07', tz='UTC')
    ASSET_FINDER_EQUITY_SIDS = 1, 2, 3, 4, 5

    @classmethod
    def make_equity_minute_bar_data(cls):
        # Create test data
        for sid in (1, cls.SPLIT_ASSET_SID):
            yield sid, create_minute_df_for_asset(...)

    def test_current_session(self):
        # Get minutes for testing
        minutes = self.trading_calendar.minutes_for_session(self.START_DATE)
        
        # Test behavior
        for minute in minutes:
            bar_data = self.create_bardata(lambda: minute)
            self.assertEqual(
                self.trading_calendar.minute_to_session_label(minute),
                bar_data.current_session
            )
```

Sources: [tests/test_bar_data.py:108-160](), [tests/test_bar_data.py:209-247]()

### Testing Patterns

#### 1. Data Generation and Verification

Many tests verify data access and transformation by:
1. Creating realistic test data with helper functions
2. Accessing the data through the API under test
3. Verifying the returned values against expected results

```python
def test_history_in_initialize(self):
    algo_text = dedent(
        """\
        from zipline.api import history

        def initialize(context):
            history([1], 10, '1d', 'price')

        def handle_data(context, data):
            pass
        """
    )
    algo = self.make_algo(script=algo_text)
    with self.assertRaises(HistoryInInitialize):
        algo.run()
```

Sources: [tests/test_history.py:610-624]()

#### 2. Parameter Space Testing

For testing components with many configuration options, Zipline uses parameter space testing:

```python
@parameter_space(
    dtype_name=['float64', 'datetime64[ns]'],
    seed=[1, 2],
    domain=[GENERIC, US_EQUITIES]
)
def test_randomized_loader(self, dtype_name, seed, domain):
    dtype = np.dtype(dtype_name)
    loader = make_seeded_random_loader(
        constants={},
        seed=seed,
        domain=domain,
        columns=[TestingDataSet.column],
        dtype=dtype,
    )
    # Test with parameters
```

Sources: [zipline/testing/core.py:32-37]()

#### 3. Pipeline Tests

Testing the Pipeline API often involves creating a custom pipeline, running it, and verifying results:

```python
class SomeFactor(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10

def test_pipeline_factor(self):
    pipeline = Pipeline({
        'factor': SomeFactor(),
    }, domain=US_EQUITIES)
    
    result = self.run_pipeline(pipeline, start_date, end_date)
    expected = # ... calculate expected result
    assert_frame_equal(result, expected)
```

Sources: [zipline/testing/fixtures.py]()

## Continuous Integration

Zipline uses multiple CI systems to ensure quality across different platforms and Python versions.

### Travis CI (Linux/macOS)

Travis CI runs tests on Linux with multiple Python and Pandas versions:

```mermaid
flowchart TD
    push["Push to GitHub"] --> travis["Travis CI Triggered"]
    travis --> setup["Setup Environment:
    - Install Miniconda
    - Create test environment
    - Install dependencies"]
    setup --> build["Build conda packages"]
    build --> test["Run Tests:
    - Flake8 style checks
    - Nosetests with coverage"]
    test --> cov["Upload coverage to Coveralls"]
    test --> |Master branch only| upload["Upload to Anaconda.org"]
```

Travis tests multiple configurations:
- Python 2.7 with pandas 0.18.1
- Python 3.5 with pandas 0.18.1
- Python 3.5 with pandas 0.22.0
- Python 3.6 with pandas 0.22.0

Sources: [.travis.yml]()

### AppVeyor (Windows)

AppVeyor ensures compatibility with Windows environments:

```mermaid
flowchart TD
    push["Push to GitHub"] --> appveyor["AppVeyor CI Triggered"]
    appveyor --> setup["Setup Environment:
    - Install Miniconda
    - Create test environment
    - Install dependencies"]
    setup --> build["Build conda packages"]
    build --> test["Run Tests:
    - Flake8 style checks
    - Nosetests (subset)"]
    test --> |Master branch only| upload["Upload to Anaconda.org"]
```

AppVeyor tests similar configurations to Travis CI, but on Windows platforms.

Sources: [.appveyor.yml](), [ci/appveyor/install.ps1]()

### Conda Package Building

Both CI systems build conda packages for distribution:

```mermaid
flowchart TD
    subgraph "CI System"
        start["CI Script"] --> build["Build base dependencies"]
        build --> pkg["Build zipline package"]
        pkg --> test["Test installability"]
        test --> |Master branch only| upload["Upload to Anaconda.org"]
    end
    
    subgraph "Matrix Configurations"
        py27["Python 2.7 + pandas 0.18.1"]
        py35old["Python 3.5 + pandas 0.18.1"]
        py35new["Python 3.5 + pandas 0.22.0"]
        py36["Python 3.6 + pandas 0.22.0"]
    end
    
    start --> py27 & py35old & py35new & py36
```

The package building process:
1. Builds dependency packages with `conda build`
2. Builds the Zipline package
3. Tests installing the package in a new environment
4. Uploads to Anaconda.org (for master branch)

Sources: [.travis.yml:53-104](), [ci/make_conda_packages.py](), [.appveyor.yml:90-104]()

## Running Tests Locally

To run the test suite locally:

### Using Nose

```bash
# Run all tests
nosetests

# Run specific test file
nosetests tests/test_history.py

# Run specific test
nosetests tests/test_history.py:TestMinuteEquityHistoryTestCase.test_history_in_initialize
```

### Style Checks

```bash
# Run flake8 style checks
flake8 zipline tests
```

Sources: [.travis.yml:92-93]()

## Common Issues and Troubleshooting

### Test Isolation

Zipline tests are designed for isolation. Each test should clean up after itself, but failures can sometimes leave artifacts in the test environment. If you encounter unexplained test failures, try:

1. Removing any temporary directories created by tests
2. Ensuring that you're using the exact versions of dependencies specified in requirements files
3. Running tests in isolation with `nosetests path/to/test.py`

### Environment Inconsistencies

When working with multiple Python environments, ensure you're using the correct environment for both development and testing. Common issues include:

1. Using system packages instead of the environment-specific ones
2. Mixing pip and conda packages
3. Missing compiled extensions due to platform differences

### CI Failures

If CI fails but tests pass locally:

1. Check for platform-specific issues (Windows vs. Linux)
2. Verify dependency versions match CI configuration
3. Look for race conditions or timing-dependent tests

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_api_shim.py](tests/test_api_shim.py)
- [tests/test_bar_data.py](tests/test_bar_data.py)
- [tests/test_data_portal.py](tests/test_data_portal.py)
- [tests/test_history.py](tests/test_history.py)
- [zipline/_protocol.pyx](zipline/_protocol.pyx)
- [zipline/data/data_portal.py](zipline/data/data_portal.py)
- [zipline/testing/__init__.py](zipline/testing/__init__.py)
- [zipline/testing/core.py](zipline/testing/core.py)
- [zipline/testing/fixtures.py](zipline/testing/fixtures.py)

</details>



This page documents Zipline's robust testing framework, which provides tools and abstractions for testing algorithmic trading strategies, financial data handling, and other components of the Zipline system. This framework simplifies the creation of comprehensive tests by providing reusable components for setting up test environments with proper financial data, calendars, assets, and more.

For information about how continuous integration and deployment is set up for Zipline, see [Continuous Integration and Deployment](#6.2).

## Core Components

At the heart of Zipline's testing framework is the `ZiplineTestCase` class, which extends Python's standard `unittest.TestCase`. This base class is enhanced with specialized resource management capabilities and is complemented by a rich set of mixins that provide domain-specific testing functionality.

```mermaid
classDiagram
    class TestCase["unittest.TestCase"]
    class ZiplineTestCase {
        +init_class_fixtures()
        +init_instance_fixtures()
        +enter_class_context()
        +enter_instance_context()
        +add_class_callback()
        +add_instance_callback()
    }
    class WithAssetFinder {
        +asset_finder
        +make_equity_info()
        +make_futures_info()
        +make_exchanges_info()
    }
    class WithDataPortal {
        +data_portal
    }
    class WithTradingCalendars {
        +trading_calendar
        +trading_calendars
    }
    class WithDefaultDateBounds {
        +START_DATE
        +END_DATE
    }
    class ExampleTest {
        +test_method1()
        +test_method2()
    }
    
    TestCase <|-- ZiplineTestCase
    ZiplineTestCase <|-- ExampleTest
    WithAssetFinder <|-- ExampleTest
    WithDataPortal <|-- ExampleTest
    WithTradingCalendars <|-- ExampleTest
    WithDefaultDateBounds <|-- ExampleTest
```

### ZiplineTestCase

`ZiplineTestCase` enhances Python's standard `TestCase` with additional features:

- **Resource Management**: Automatically cleans up resources even if exceptions occur during setup
- **Context Management**: Provides utilities to safely enter and exit contexts
- **Fixture Lifecycle**: Standardizes the pattern for class and instance fixtures

Key methods:
- `init_class_fixtures()`: Called once for the class, sets up shared resources
- `init_instance_fixtures()`: Called for each test method, sets up per-test resources
- `enter_class_context()`: Safely enters a context manager for class-level resources
- `enter_instance_context()`: Safely enters a context manager for instance resources
- `add_class_callback()`: Registers a cleanup callback for class-level resources
- `add_instance_callback()`: Registers a cleanup callback for instance resources

Sources: [zipline/testing/fixtures.py:104-252]()

### Common Mixins

The testing framework provides a rich set of mixins that can be combined to create the exact test environment needed:

| Mixin | Purpose |
|-------|---------|
| `WithDefaultDateBounds` | Provides default start and end dates for tests |
| `WithLogger` | Adds logging capabilities to test cases |
| `WithAssetFinder` | Creates and manages an AssetFinder instance |
| `WithTradingCalendars` | Sets up trading calendars for different asset classes |
| `WithBenchmarkReturns` | Provides benchmark return data |
| `WithSimParams` | Sets up simulation parameters |
| `WithTradingSessions` | Creates trading sessions for test time periods |
| `WithTmpDir` | Creates a temporary directory for test files |
| `WithEquityDailyBarData` | Provides daily bar data for equities |
| `WithDataPortal` | Creates a DataPortal for accessing market data |

Sources: [zipline/testing/fixtures.py:294-472](), [zipline/testing/fixtures.py:499-736]()

## Fixture Lifecycle and Resource Management

The testing framework uses a carefully designed lifecycle to manage test resources, ensuring proper setup and cleanup even in error conditions.

```mermaid
sequenceDiagram
    participant Test as Test Runner
    participant Class as TestClass
    participant Instance as TestInstance
    
    Test->>Class: setUpClass()
    activate Class
    Class->>Class: _class_teardown_stack = ExitStack()
    Class->>Class: init_class_fixtures()
    
    loop For each test method
        Class->>Instance: setUp()
        activate Instance
        Instance->>Instance: _instance_teardown_stack = ExitStack()
        Instance->>Instance: init_instance_fixtures()
        Instance->>Test: test_method()
        Test-->>Instance: test result
        Instance->>Instance: tearDown()
        deactivate Instance
    end
    
    Class->>Class: tearDownClass()
    Class->>Class: _class_teardown_stack.close()
    deactivate Class
```

### Key Resource Management Patterns

1. **Context Stack**: Uses Python's `ExitStack` to safely manage resources
2. **Initialization Hooks**: Standardized `init_class_fixtures` and `init_instance_fixtures` methods
3. **Cleanup Guarantees**: Resources are cleaned up even if exceptions occur
4. **Explicit Resource Registration**: Resources must be registered with `enter_*_context` or `add_*_callback`

Example usage:

```python
def init_class_fixtures(cls):
    super(MyTestCase, cls).init_class_fixtures()
    # Register a directory for cleanup when the class is done
    cls.tempdir = cls.enter_class_context(tmp_dir())
    # Register a file for cleanup
    cls.enter_class_context(open('test_file.txt', 'w'))
```

Sources: [zipline/testing/fixtures.py:122-202]()

## Test Data Generation

The framework provides extensive utilities for generating synthetic test data, making it easy to create realistic market scenarios.

```mermaid
flowchart TD
    subgraph "Data Generation"
        CreateData["create_daily_bar_data()
        create_minute_bar_data()"]
        CreateAssets["make_simple_equity_info()"]
        CreateCalendars["trading_calendar.sessions_in_range()"]
    end
    
    subgraph "Data Storage"
        TempDir["tmp_dir()"]
        Writers["BcolzDailyBarWriter
        BcolzMinuteBarWriter"]
    end
    
    subgraph "Test Infrastructure"
        AssetFinder["AssetFinder"]
        DataPortal["DataPortal"]
        BarData["BarData"]
    end
    
    CreateData --> Writers
    CreateAssets --> AssetFinder
    CreateCalendars --> DataPortal
    Writers --> DataPortal
    AssetFinder --> DataPortal
    DataPortal --> BarData
```

### Data Creation Functions

- `create_minute_df_for_asset()`: Creates minute bar data for a single asset
- `create_daily_df_for_asset()`: Creates daily bar data for a single asset
- `make_simple_equity_info()`: Creates basic equity metadata
- `write_minute_data()`: Writes minute data to disk
- `write_daily_data()`: Writes daily data to disk

### Data Access Classes

- `MockDailyBarReader`: A simple reader for test data
- `FakeDataPortal`: Provides dummy implementations of DataPortal methods

Sources: [zipline/testing/core.py:423-500](), [zipline/testing/core.py:577-599]()

## Common Testing Patterns

Zipline's testing framework supports several common testing patterns for algorithmic trading.

### Testing Trading Algorithms

```mermaid
flowchart TD
    subgraph "Setup"
        TestCase["ZiplineTestCase 
        + WithMakeAlgo 
        + WithDataPortal"]
        -->|"creates"| Algo["TradingAlgorithm"]
        
        TestCase -->|"creates"| Data["Test Data"]
        Data -->|"feeds"| DataPortal["DataPortal"]
    end
    
    subgraph "Execution"
        Algo -->|"runs on"| DataPortal
        Algo -->|"produces"| Results["Trading Results"]
    end
    
    subgraph "Verification"
        Results -->|"verified by"| Assertions["Test Assertions"]
    end
```

Example pattern for testing an algorithm:

1. Create a test class with the needed mixins:
   ```python
   class TestMyAlgorithm(WithMakeAlgo, WithDataPortal, ZiplineTestCase):
       # ...
   ```

2. Set up the required test data and assets:
   ```python
   @classmethod
   def make_equity_info(cls):
       return make_simple_equity_info(...)
   ```

3. Create and run the algorithm:
   ```python
   def test_algorithm_behavior(self):
       algo = self.make_algo(script=my_algo_code)
       results = algo.run()
       # Assert on results
   ```

Sources: [tests/test_api_shim.py:186-194](), [zipline/testing/fixtures.py:1442-1486]()

### Testing Data Access

A common pattern is testing how algorithmic components interact with market data:

1. Create a test class with data mixins:
   ```python
   class TestDataAccess(WithEquityDailyBarData, WithDataPortal, ZiplineTestCase):
       # ...
   ```

2. Set up test data with specific characteristics:
   ```python
   @classmethod
   def make_equity_daily_bar_data(cls, country_code, sids):
       # Create data with specific patterns
   ```

3. Test access patterns:
   ```python
   def test_data_access(self):
       data = self.create_bardata(simulation_dt_func=lambda: test_dt)
       value = data.current(self.asset, 'price')
       self.assertEqual(expected_value, value)
   ```

Sources: [tests/test_bar_data.py:108-136](), [tests/test_data_portal.py:40-82]()

### Testing History Windows

Testing history windows requires careful setup of sequential data points:

```python
def test_history_window(self):
    data = self.create_bardata(lambda: test_dt)
    window = data.history(self.asset, 'close', 5, '1d')
    # Assert on window values
```

Sources: [tests/test_history.py:476-516]()

## Using Check Methods

The framework provides helpful check methods for validating test results:

- `check_arrays()`: Check that two arrays are equal
- `check_allclose()`: Check that two arrays are approximately equal
- `check_internal_consistency()`: Check data access consistency

Example:
```python
def test_data_values(self):
    # Create bardata and get values
    # ...
    check_arrays(expected, result)
```

Sources: [zipline/testing/core.py:369-405](), [tests/test_history.py:474-516]()

## Advanced Features

### Testing with Adjustments

The framework supports testing with splits, mergers, and dividends:

```python
@classmethod
def make_splits_data(cls):
    return pd.DataFrame([
        {
            'effective_date': str_to_seconds('2015-01-06'),
            'ratio': 0.5,
            'sid': cls.SPLIT_ASSET_SID,
        },
    ])
```

Sources: [tests/test_history.py:178-181](), [tests/test_bar_data.py:177-188]()

### Testing with Multiple Asset Types

Tests can work with multiple asset types (equities, futures) simultaneously:

```python
class TestMultiAssetTypes(
    WithEquityDailyBarData,
    WithFutureDailyBarData,
    ZiplineTestCase
):
    # Test methods
```

Sources: [zipline/testing/fixtures.py:761-988]()

## Best Practices

1. **Use Appropriate Mixins**: Combine only the mixins needed for your test
2. **Proper Resource Management**: Always register resources with `enter_*_context`
3. **Data Generation**: Use provided data generation functions instead of hard-coding values
4. **Test Independence**: Ensure tests don't depend on each other's state
5. **Override Only What's Needed**: Use the framework's defaults when possible

## Common Pitfalls

1. **Mixin Order**: Incorrect order can cause Method Resolution Order issues
2. **Resource Leaks**: Not using context managers can leak resources
3. **Date Handling**: Not accounting for trading calendars and timezones
4. **Data Consistency**: Not ensuring generated data makes logical sense

Sources: [zipline/testing/fixtures.py:87-116]()

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.travis.yml](.travis.yml)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [ci/travis/overwrite_requirements.sh](ci/travis/overwrite_requirements.sh)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [etc/conda_build_matrix.py](etc/conda_build_matrix.py)
- [etc/dev-install](etc/dev-install)
- [setup.py](setup.py)
- [tests/data/test_dispatch_bar_reader.py](tests/data/test_dispatch_bar_reader.py)
- [zipline/__init__.py](zipline/__init__.py)

</details>



This page documents the continuous integration and deployment (CI/CD) infrastructure used in the Zipline project. It explains how automated builds, tests, and package deployments are configured and executed across different platforms. For information about the testing framework itself, see [Testing Framework](#6.1).

## 1. Overview of CI/CD Infrastructure

Zipline employs a robust CI/CD system that ensures code quality and provides automated package distribution. The system automatically builds and tests code changes on multiple platforms with various Python, NumPy, and Pandas versions to ensure compatibility across different environments.

```mermaid
flowchart TD
    PR["Pull Request"] --> Travis["Travis CI\n(Linux)"]
    PR --> AppVeyor["AppVeyor\n(Windows)"]
    
    Travis --> Tests["Run Tests\n- flake8\n- nosetests"]
    AppVeyor --> Tests
    
    Tests -- "Pass" --> BuildPkg["Build Conda Packages"]
    Tests -- "Fail" --> FailBuild["Build Failure\nNotification"]
    
    BuildPkg --> CondCheck{{"On master branch\n& not a PR?"}}
    
    CondCheck -- "Yes" --> Upload["Upload to Anaconda Cloud\n(quantopian channel)"]
    CondCheck -- "No" --> End["End Build"]
    
    Upload --> End
```

Sources: [.travis.yml](), [.appveyor.yml](), [ci/make_conda_packages.py]()

## 2. CI Platforms

Zipline uses two primary CI platforms to ensure cross-platform compatibility:

### 2.1 Travis CI (Linux)

Travis CI handles Linux builds and is the primary CI platform. It:
- Runs builds for Python 2.7, 3.5, and 3.6
- Tests with different versions of NumPy and Pandas
- Runs style checks with flake8
- Executes the full test suite with code coverage reporting
- Builds and optionally uploads conda packages

Key configuration is defined in [.travis.yml:1-114](), which specifies the build matrix, environment setup, and test execution.

### 2.2 AppVeyor (Windows)

AppVeyor handles Windows builds to ensure Windows compatibility. It:
- Runs builds for Python 2.7, 3.5, and 3.6
- Uses a similar build matrix to Travis
- Includes MSVC compiler setup for C extensions
- Builds and optionally uploads Windows conda packages

The configuration is defined in [.appveyor.yml:1-121](), with additional Windows-specific environment setup scripts in [ci/appveyor/run_with_env.cmd]() and [ci/appveyor/install.ps1]().

Sources: [.travis.yml:1-114](), [.appveyor.yml:1-121](), [ci/appveyor/run_with_env.cmd](), [ci/appveyor/install.ps1]()

## 3. Build Matrix

Zipline tests across a matrix of Python versions and dependency combinations to ensure broad compatibility.

```mermaid
flowchart TD
    subgraph "Python Versions"
        Py27["Python 2.7"]
        Py35["Python 3.5"]
        Py36["Python 3.6"]
    end
    
    subgraph "Dependency Sets"
        OldDeps["OLD_PANDAS:\n- numpy 1.11.3\n- pandas 0.18.1\n- scipy 0.17.1"]
        NewDeps["NEW_PANDAS:\n- numpy 1.14.1\n- pandas 0.22.0\n- scipy 1.0.0\n- statsmodels 0.9.0\n- pandas-datareader 0.4.0\n- dask 0.17.1"]
    end
    
    Py27 --- OldDeps
    Py35 --- OldDeps
    Py35 --- NewDeps
    Py36 --- NewDeps
```

The build matrix is defined slightly differently between Travis CI and AppVeyor, but follows the same conceptual structure. The key exclusions are:
- Python 2.7 is not tested with newer Pandas/NumPy versions
- Python 3.6 is not tested with older Pandas/NumPy versions

Sources: [.travis.yml:7-28](), [.appveyor.yml:26-44](), [ci/travis/overwrite_requirements.sh]()

## 4. Package Building Process

The package building process creates conda packages for different combinations of Python and NumPy versions.

```mermaid
flowchart LR
    Setup["Setup Environment\n- Python Version\n- NumPy Version"] --> Prerequisites["Install Build Prerequisites\n- conda\n- conda-build\n- anaconda-client"]
    
    Prerequisites --> Build["Build Conda Packages\nfor each recipe in conda/"]
    
    Build --> PackageOutput["Generate Package Output Path"]
    
    PackageOutput --> TestInstall["Test Package Installation\nin Clean Environment"]
    
    TestInstall --> OutputCheck{{"Package Created\nSuccessfully?"}}
    
    OutputCheck -- "Yes" --> Deployment["Ready for Deployment"]
    OutputCheck -- "No" --> FailBuild["Build Failure"]
```

### 4.1 Conda Package Structure

The Conda package configuration is defined in [conda/zipline/meta.yaml](), which:
- Extracts version information from Git tags
- Sets up build dependencies from setup.py
- Defines runtime dependencies
- Configures test imports to verify package functionality

Sources: [conda/zipline/meta.yaml](), [.travis.yml:67-75](), [.appveyor.yml:95-98](), [ci/make_conda_packages.py]()

### 4.2 Version and Dependency Management

Zipline manages its versions and dependencies through several mechanisms:

1. Version is determined using `versioneer` in [setup.py:268-269]() and [zipline/__init__.py:52]()
2. Dependencies are extracted from requirements files in the `etc/` directory
3. CI scripts modify requirements for specific test combinations by:
   - Setting environment variables for key dependency versions
   - Updating the requirements files before installation

Sources: [setup.py:198-244](), [.travis.yml:45-54](), [.appveyor.yml:82-88](), [ci/travis/overwrite_requirements.sh]()

## 5. Deployment Process

Zipline automatically deploys conda packages to Anaconda Cloud under specific conditions.

```mermaid
flowchart TD
    Build["Successful Build"] --> DeployCheck{{"On master branch?\nNot a PR?\nHas auth token?"}}
    
    DeployCheck -- "Yes" --> Upload["Upload to Anaconda Cloud\nquantopian/label/ci"]
    DeployCheck -- "No" --> Skip["Skip Deployment"]
    
    Upload --> Availability["Package Available\nvia conda install -c quantopian/label/ci zipline"]
    
    Skip --> End["End Build"]
    Availability --> End
```

### 5.1 Deployment Conditions

Packages are only deployed to Anaconda Cloud when:
1. Building from the master branch
2. Not building a pull request
3. Authentication tokens are available

For security, authentication tokens are encrypted in the CI configuration and only decrypted for authorized builds.

Sources: [.travis.yml:67-75](), [.appveyor.yml:91-98](), [ci/make_conda_packages.py:63-80]()

### 5.2 Authentication and Security

Both Travis CI and AppVeyor use encrypted environment variables to store Anaconda Cloud authentication tokens:

- Travis CI uses a secure environment variable defined in [.travis.yml:18]()
- AppVeyor uses a secure variable defined in [.appveyor.yml:16-17]()

These tokens are only decrypted for builds on the master branch that are not pull requests, ensuring security of the deployment process.

Sources: [.travis.yml:9-18](), [.appveyor.yml:11-17]()

## 6. Development Workflow Integration

The CI/CD system integrates with the development workflow in several ways:

### 6.1 Pull Request Verification

For pull requests:
1. Both Travis CI and AppVeyor run all tests
2. Code style is checked with flake8
3. Test coverage is reported
4. Conda packages are built but not deployed
5. Build status is reported back to GitHub

### 6.2 Development Installation

The [etc/dev-install]() script provides a consistent way to install Zipline in development mode. This script:
1. Installs a specific version of pip
2. Installs build dependencies
3. Installs Zipline in development mode with all optional dependencies
4. Uses the same locked dependency versions as the CI system

The CI system uses this script to ensure the test environment matches what developers use locally.

```mermaid
flowchart TD
    PR["Create Pull Request"] --> CIBuild["CI Builds Triggered\n- Travis CI (Linux)\n- AppVeyor (Windows)"]
    
    CIBuild --> TestRun["Run Tests\n- flake8\n- nosetests with coverage"]
    
    TestRun --> BuildCheck{{"Tests Pass?"}}
    
    BuildCheck -- "Yes" --> PackageBuild["Build Conda Packages\n(not deployed)"]
    BuildCheck -- "No" --> FailNotify["Fail Notification\non GitHub"]
    
    PackageBuild --> Success["Success Notification\non GitHub"]
    
    Success --> MergePR["Merge to Master"]
    
    MergePR --> MasterBuild["Master Branch Build"]
    
    MasterBuild --> DeployPackages["Deploy Packages to\nAnaconda Cloud"]
```

Sources: [etc/dev-install](), [.travis.yml:87-93](), [.appveyor.yml:111-116]()

## 7. Troubleshooting CI/CD Issues

Common issues with the CI/CD system and how to address them:

### 7.1 Dependency Conflicts

If new dependencies are added or versions updated, they may conflict with existing pinned versions. To resolve:
1. Update the relevant requirements files in `etc/`
2. Test locally with the [etc/dev-install]() script
3. Check compatibility across the build matrix

### 7.2 Build Failures

For build failures:
1. Check the CI logs for specific error messages
2. Verify that tests pass in your local environment
3. Ensure platform-specific code is properly conditionally included (e.g., Windows-specific code)

### 7.3 Package Deployment Issues

If packages fail to deploy:
1. Verify the build is on the master branch and not a PR
2. Check that authentication tokens are properly configured
3. Ensure the package builds successfully before attempting deployment

Sources: [.travis.yml:86-104](), [.appveyor.yml:114-117](), [ci/make_conda_packages.py:25-62]()

## Summary

Zipline's CI/CD infrastructure ensures code quality and provides automated package distribution across different platforms and Python versions. The system builds and tests code changes on every pull request and automatically deploys packages to Anaconda Cloud when changes are merged to the master branch. This infrastructure supports the development workflow and helps maintain compatibility across different environments.