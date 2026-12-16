<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 2 Core Architecture · fetched 2026-11-12 -->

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

