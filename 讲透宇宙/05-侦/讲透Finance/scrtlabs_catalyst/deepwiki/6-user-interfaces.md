<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 6 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [catalyst/__main__.py](catalyst/__main__.py)
- [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb](catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb)
- [catalyst/exchange/live_graph_clock.py](catalyst/exchange/live_graph_clock.py)
- [catalyst/exchange/simple_clock.py](catalyst/exchange/simple_clock.py)
- [catalyst/exchange/utils/live_chart_utils.py](catalyst/exchange/utils/live_chart_utils.py)
- [catalyst/exchange/utils/serialization_utils.py](catalyst/exchange/utils/serialization_utils.py)
- [catalyst/utils/cli.py](catalyst/utils/cli.py)
- [catalyst/utils/run_algo.py](catalyst/utils/run_algo.py)
- [docs/source/beginner-tutorial.rst](docs/source/beginner-tutorial.rst)
- [docs/source/development-guidelines.rst](docs/source/development-guidelines.rst)
- [docs/source/example-algos.rst](docs/source/example-algos.rst)
- [docs/source/features.rst](docs/source/features.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intervals.rst](docs/source/intervals.rst)
- [docs/source/live-trading.rst](docs/source/live-trading.rst)
- [docs/source/utilities.rst](docs/source/utilities.rst)
- [docs/source/videos.rst](docs/source/videos.rst)

</details>



This document describes the various interfaces through which users can interact with the Catalyst algorithmic trading platform. Catalyst provides multiple interfaces to accommodate different workflow preferences, from command-line operations to interactive programming environments. For information about the underlying trading algorithm framework, see [Core Architecture](#2) and [Trading Algorithm Framework](#2.1).

## Overview of User Interfaces

Catalyst offers three primary interfaces for users to interact with the platform:

1. Command Line Interface (CLI) - For running algorithms from the terminal
2. Python API - For programmatic interaction and integration with other Python code
3. Jupyter Notebook Integration - For interactive development and analysis

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        PythonAPI["Python API"]
        Jupyter["Jupyter Notebook\nIntegration"]
    end

    subgraph "User Code"
        UserAlgo["User Algorithm\n(initialize/handle_data)"]
    end

    subgraph "Core Framework"
        TradingAlgo["TradingAlgorithm"]
        RunAlgo["_run() / run_algorithm()"]
    end

    CLI -->|"catalyst run"| RunAlgo
    PythonAPI -->|"run_algorithm()"| RunAlgo
    Jupyter -->|"%%catalyst magic"| RunAlgo
    
    UserAlgo --> CLI
    UserAlgo --> PythonAPI
    UserAlgo --> Jupyter
    
    RunAlgo --> TradingAlgo
```

Sources: [catalyst/__main__.py:1-186](), [catalyst/utils/run_algo.py:75-644](), [docs/source/beginner-tutorial.rst:1-154]()

## Command Line Interface (CLI)

The Catalyst CLI provides command-line access to all major Catalyst functions, including backtesting, live trading, data ingestion, and maintenance operations.

### CLI Structure

The CLI is built using the Click library and is organized into a hierarchical command structure:

```mermaid
graph TD
    Main["catalyst"]
    Run["run\nBacktest an algorithm"]
    Live["live\nRun live trading"]
    RemoteRun["remote-run\nBacktest on cloud"]
    RemoteStatus["remote-status\nGet status of remote backtest"]
    IngestExchange["ingest-exchange\nDownload exchange data"]
    CleanAlgo["clean-algo\nClean algorithm state"]
    CleanExchange["clean-exchange\nClean exchange data"]
    Ingest["ingest\nIngest data bundle"]
    Clean["clean\nClean bundles"]
    Bundles["bundles\nList available bundles"]
    Marketplace["marketplace\nAccess data marketplace"]

    Main --> Run
    Main --> Live
    Main --> RemoteRun
    Main --> RemoteStatus
    Main --> IngestExchange
    Main --> CleanAlgo
    Main --> CleanExchange
    Main --> Ingest
    Main --> Clean
    Main --> Bundles
    Main --> Marketplace

    subgraph "Marketplace Commands"
        Marketplace --> MPList["ls\nList datasets"]
        Marketplace --> MPSubscribe["subscribe\nSubscribe to dataset"]
        Marketplace --> MPIngest["ingest\nIngest dataset"]
        Marketplace --> MPClean["clean\nRemove dataset"]
        Marketplace --> MPRegister["register\nRegister new dataset"]
        Marketplace --> MPWithdraw["withdraw\nWithdraw funds"]
        Marketplace --> MPPublish["publish\nPublish data"]
    end
```

Sources: [catalyst/__main__.py:27-1183]()

### Key Commands

#### Running a Backtest

```bash
catalyst run -f algo_file.py -x exchange_name -s start_date -e end_date -c quote_currency --capital-base amount
```

Important parameters:
- `-f/--algofile`: Path to algorithm file
- `-x/--exchange-name`: Name of the exchange (e.g., bitfinex, poloniex)
- `-s/--start` and `-e/--end`: Start and end dates for backtesting
- `-c/--quote-currency`: The base currency for calculations
- `--capital-base`: Starting capital for the simulation
- `-o/--output`: Output file for performance data

Sources: [catalyst/__main__.py:114-304](), [docs/source/beginner-tutorial.rst:217-267]()

#### Live Trading

```bash
catalyst live -f algo_file.py -x exchange_name -c quote_currency --capital-base amount
```

Additional parameters for live trading:
- `-n/--algo-namespace`: Label for the algorithm (required for live trading)
- `--simulate-orders/--no-simulate-orders`: Enable/disable paper trading
- `--live-graph/--no-live-graph`: Display live performance graph
- `--auth-aliases`: Specify custom authentication file names

Sources: [catalyst/__main__.py:340-518](), [docs/source/live-trading.rst:142-186]()

#### Data Management

```bash
catalyst ingest-exchange -x exchange_name -i symbol -f data_frequency
```

Data management parameters:
- `-x/--exchange-name`: Exchange to ingest data from
- `-i/--include-symbols`: Symbols to ingest
- `-f/--data-frequency`: Data frequency (daily, minute)
- `-s/--start` and `-e/--end`: Date range for ingestion

Sources: [catalyst/__main__.py:765-859](), [docs/source/beginner-tutorial.rst:91-146]()

### Common Patterns

The CLI is designed for running complete workflows from data ingestion to algorithm execution. A typical workflow might look like:

1. Ingest required data:
   ```bash
   catalyst ingest-exchange -x bitfinex -i btc_usd
   ```

2. Run a backtest:
   ```bash
   catalyst run -f my_algo.py -x bitfinex -s 2017-1-1 -e 2017-12-31 -c usd --capital-base 10000
   ```

3. Clean up when done:
   ```bash
   catalyst clean-exchange -x bitfinex
   ```

Sources: [docs/source/beginner-tutorial.rst:155-265](), [catalyst/__main__.py:861-905]()

## Python API

For programmatic interaction with Catalyst, the platform provides a Python API centered around the `run_algorithm()` function. This allows for executing trading algorithms from within Python scripts or applications.

### Key API Functions

#### Running an Algorithm

```python
from catalyst.utils.run_algo import run_algorithm

result = run_algorithm(
    initialize=initialize_function,
    handle_data=handle_data_function,
    before_trading_start=before_trading_start_function,
    analyze=analyze_function,
    start=start_date,
    end=end_date,
    capital_base=10000,
    exchange_name='bitfinex',
    quote_currency='usd',
    data_frequency='daily',
    live=False,  # Set to True for live trading
    simulate_orders=True,  # Paper trading when live=True
    # Many other parameters available
)
```

The `run_algorithm()` function accepts the following key parameters:
- Trading logic functions: `initialize`, `handle_data`, `before_trading_start`, `analyze`
- Simulation parameters: `start`, `end`, `capital_base`
- Exchange configuration: `exchange_name`, `quote_currency`
- Execution mode: `live`, `simulate_orders`

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/beginner-tutorial.rst:582-606]()

### Integration Patterns

The Python API enables integration with broader Python applications and data processing pipelines. A common pattern is:

1. Define trading algorithm functions (initialize, handle_data, etc.)
2. Set up configuration parameters
3. Call run_algorithm() with these parameters
4. Process the returned performance DataFrame

Example:
```python
import pandas as pd
from catalyst.api import order, record, symbol
from catalyst.utils.run_algo import run_algorithm

def initialize(context):
    context.asset = symbol('btc_usd')

def handle_data(context, data):
    order(context.asset, 1)
    record(btc=data.current(context.asset, 'price'))

def analyze(context, results):
    # Analyze and visualize results
    print(results.head())

# Run the algorithm
results = run_algorithm(
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    start=pd.Timestamp('2017-1-1', tz='UTC'),
    end=pd.Timestamp('2017-12-31', tz='UTC'),
    exchange_name='bitfinex',
    quote_currency='usd',
    capital_base=10000
)
```

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/utilities.rst:55-97]()

## Jupyter Notebook Integration

Catalyst integrates with Jupyter Notebooks via IPython magic commands, offering an interactive environment for developing and testing trading strategies.

### Setup and Configuration

To use Catalyst in a Jupyter Notebook:

1. Import the Catalyst extension:
   ```python
   %load_ext catalyst
   ```

2. Use the `%%catalyst` magic command to run Catalyst code in a cell:
   ```python
   %%catalyst --start 2017-1-1 --end 2017-12-31 -x bitfinex -c usd --capital-base 10000
   
   def initialize(context):
       context.asset = symbol('btc_usd')
   
   def handle_data(context, data):
       # Your strategy logic here
       pass
   ```

Sources: [catalyst/__main__.py:307-339](), [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb:1-50](), [docs/source/beginner-tutorial.rst:656-690]()

### Magic Command Options

The `%%catalyst` magic supports the same options as the CLI's `run` command:

- `--start` and `--end`: Simulation period
- `-x/--exchange-name`: Exchange to use
- `-c/--quote-currency`: Quote currency
- `--capital-base`: Starting capital
- `--data-frequency`: Data frequency (daily, minute)

Sources: [catalyst/__main__.py:307-339](), [docs/source/beginner-tutorial.rst:656-690]()

### Interactive Visualization

The Jupyter integration enables interactive visualization of algorithm results. Common patterns include:

1. Use matplotlib for visualization within analyze():
   ```python
   def analyze(context, perf):
       import matplotlib.pyplot as plt
       
       fig, axes = plt.subplots(2, 1, figsize=(12, 8))
       perf.portfolio_value.plot(ax=axes[0])
       axes[0].set_ylabel('Portfolio Value')
       perf.btc.plot(ax=axes[1])
       axes[1].set_ylabel('BTC Price')
       plt.show()
   ```

2. Use `%matplotlib inline` to display plots directly in the notebook:
   ```python
   %matplotlib inline
   ```

Sources: [docs/source/beginner-tutorial.rst:507-517](), [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb:15-35]()

## Live Trading Visualization

For live trading, Catalyst provides visualization tools to monitor algorithm performance in real-time.

### Live Graph System

```mermaid
graph TD
    subgraph "Live Trading Interface"
        LiveTrade["catalyst live command\nor run_algorithm(live=True)"]
        LiveGraph["Live Graph\n(--live-graph flag)"]
    end
    
    subgraph "Graph Components"
        PerfGraph["Performance Graph"]
        ExposureGraph["Exposure Graph"]
        CustomSignals["Custom Signals Graph"]
    end
    
    subgraph "Implementation"
        LiveGraphClock["LiveGraphClock"]
        SimpleClock["SimpleClock"]
        ChartUtils["live_chart_utils"]
    end
    
    LiveTrade --> |"live_graph=True"| LiveGraph
    LiveGraph --> PerfGraph
    LiveGraph --> ExposureGraph
    LiveGraph --> CustomSignals
    
    LiveGraph --> LiveGraphClock
    LiveTrade --> |"live_graph=False"| SimpleClock
    
    LiveGraphClock --> ChartUtils
    PerfGraph --> ChartUtils
    ExposureGraph --> ChartUtils
    CustomSignals --> ChartUtils
```

Sources: [catalyst/exchange/live_graph_clock.py:1-97](), [catalyst/exchange/simple_clock.py:1-81](), [catalyst/exchange/utils/live_chart_utils.py:1-132]()

### Enabling Live Graphs

Live graphs can be enabled through:

1. CLI: Use the `--live-graph` flag:
   ```bash
   catalyst live -f my_algo.py -x bitfinex -c usd --capital-base 10000 -n my_algo --live-graph
   ```

2. Python API: Set the `live_graph` parameter to `True`:
   ```python
   run_algorithm(
       # Other parameters...
       live=True,
       live_graph=True
   )
   ```

Sources: [catalyst/__main__.py:418-424](), [catalyst/utils/run_algo.py:522-526]()

### Graph Components

The live visualization system provides three main types of graphs:

1. **Performance Graph**: Shows the algorithm's P&L over time
2. **Exposure Graph**: Displays the portfolio exposure to different assets
3. **Custom Signals**: Visualizes user-defined signals recorded via the `record()` function

Users can record custom values in `handle_data()` that will appear in the live graph:

```python
def handle_data(context, data):
    # Record custom values for live graph
    record(
        price=data.current(context.asset, 'price'),
        moving_average=calculate_ma(context, data),
        signal_line=calculate_signal(context, data)
    )
```

Sources: [catalyst/exchange/utils/live_chart_utils.py:45-132](), [docs/source/beginner-tutorial.rst:80-87]()

### Implementation Details

The live graph system uses:

1. **LiveGraphClock**: A custom clock that integrates with matplotlib to display interactive charts while still executing the trading algorithm
2. **Chart Utilities**: Functions that format and draw the performance, exposure, and custom signal charts
3. **Matplotlib Integration**: Uses matplotlib's interactive mode to update charts in real-time

The system works by:
1. Running the algorithm using the LiveGraphClock instead of SimpleClock when live_graph=True
2. After each algorithm step, updating the charts with new performance data
3. Using matplotlib's pause() function to allow UI interaction while running the algorithm

Sources: [catalyst/exchange/live_graph_clock.py:16-97](), [catalyst/exchange/utils/live_chart_utils.py:10-132]()

## Interface Comparison

| Feature | Command Line Interface | Python API | Jupyter Notebook |
|---------|------------------------|------------|------------------|
| **Primary Use Case** | Quick execution from terminal | Integration with Python code | Interactive development |
| **Entry Point** | `catalyst` command | `run_algorithm()` function | `%%catalyst` magic |
| **Configuration** | Command line arguments | Function parameters | Magic command arguments |
| **Visualization** | Output file or live graph | Custom in analyze() | Interactive in notebook |
| **Execution Flow** | Linear, terminal-based | Programmatic, returns results | Interactive, cell-based |
| **Data Access** | Via catalyst commands | Via Python functions | Via magic commands |
| **Best For** | Production use, scripting | Integration, custom applications | Prototyping, analysis |

Sources: [docs/source/beginner-tutorial.rst:159-190](), [catalyst/utils/run_algo.py:425-644](), [catalyst/__main__.py:27-113]()

## Command Reference

### CLI Commands

| Command | Description | Key Options |
|---------|-------------|------------|
| `catalyst run` | Run a backtest | `-f` (algorithm file), `-s`/`-e` (start/end), `-x` (exchange) |
| `catalyst live` | Run live trading | `-f`, `-x`, `-n` (namespace), `--live-graph` |
| `catalyst ingest-exchange` | Download exchange data | `-x`, `-i` (symbols), `-f` (frequency) |
| `catalyst clean-algo` | Clean algorithm state | `-n` (algorithm namespace) |
| `catalyst clean-exchange` | Remove exchange data | `-x`, `-f` (frequency) |
| `catalyst marketplace` | Access data marketplace | Various subcommands (ls, subscribe, etc.) |

Sources: [catalyst/__main__.py:114-1180](), [docs/source/live-trading.rst:142-204]()

### Python API Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `run_algorithm()` | Execute a trading algorithm | trading functions, exchange settings, simulation parameters |
| `catalyst.api` functions | Trading operations | order(), record(), symbol(), etc. |

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/beginner-tutorial.rst:58-68]()

---

