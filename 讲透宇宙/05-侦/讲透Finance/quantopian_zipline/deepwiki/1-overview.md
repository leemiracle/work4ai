<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 1 Overview · fetched 2026-11-12 -->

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

