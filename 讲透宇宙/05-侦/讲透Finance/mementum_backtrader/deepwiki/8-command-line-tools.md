<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 8 Command Line Tools · fetched 2026-11-12 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [backtrader/btrun/__init__.py](backtrader/btrun/__init__.py)
- [backtrader/btrun/btrun.py](backtrader/btrun/btrun.py)
- [backtrader/feeds/mt4csv.py](backtrader/feeds/mt4csv.py)
- [backtrader/plot/__init__.py](backtrader/plot/__init__.py)
- [setup.py](setup.py)
- [tools/bt-run.py](tools/bt-run.py)
- [tools/rewrite-data.py](tools/rewrite-data.py)
- [tools/yahoodownload.py](tools/yahoodownload.py)

</details>



Backtrader provides several command-line utilities that facilitate backtesting operations without requiring custom Python scripts. These tools enable users to run strategies, download market data, and convert between data formats using simple command-line parameters.

## Overview

Backtrader offers the following command-line tools:

1. **btrun** - The primary command-line interface for running backtrader strategies
2. **Yahoo Downloader** - A utility for downloading historical price data from Yahoo Finance
3. **Data Rewriter** - A tool for converting between different data formats

The command-line tools act as interfaces to the core Backtrader functionality, allowing users to access the framework's capabilities through terminal commands rather than writing Python code.

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        btrun["btrun / bt-run.py"]
        yahoo["yahoodownload.py"]
        rewrite["rewrite-data.py"]
    end
    
    subgraph "Core Engine"
        Cerebro["Cerebro Engine"]
        DataFeeds["Data Feeds"]
        Strategy["Strategy"]
        Analysis["Analyzers & Observers"]
    end
    
    btrun -->|"configures and runs"| Cerebro
    yahoo -->|"downloads to"| DataFiles["Data Files (.csv)"]
    DataFiles -->|"loaded by"| DataFeeds
    rewrite -->|"converts"| DataFiles
    
    Cerebro -->|"orchestrates"| DataFeeds
    Cerebro -->|"executes"| Strategy
    Cerebro -->|"applies"| Analysis
```

Sources: [setup.py:136-137](), [backtrader/btrun/btrun.py:72-169](), [tools/yahoodownload.py:1-244](), [tools/rewrite-data.py:1-183]()

## Main Command Line Tool: btrun

The `btrun` utility is Backtrader's main command-line interface. It enables users to run backtests by specifying strategies, data sources, and parameters directly from a terminal without writing Python code.

### Installation

When you install Backtrader, the `btrun` command is automatically available as a console script:

```bash
pip install backtrader
```

The tool can be invoked either as `btrun` or through the script `bt-run.py`.

Sources: [setup.py:136-139]()

### Architecture and Workflow

The `btrun` utility follows a specific workflow to configure and execute backtests:

```mermaid
sequenceDiagram
    participant User
    participant btrun
    participant Cerebro
    participant DataFeeds
    participant Strategy
    participant Analysis
    
    User->>btrun: Invoke with parameters
    btrun->>btrun: Parse arguments
    btrun->>Cerebro: Create instance
    btrun->>DataFeeds: Configure data sources
    btrun->>Cerebro: Add data feeds
    btrun->>Strategy: Load specified strategies
    btrun->>Cerebro: Add strategies
    btrun->>Analysis: Configure analyzers/observers
    btrun->>Cerebro: Add analyzers/observers
    btrun->>Cerebro: Run backtest
    btrun->>User: Display results/plot
```

Sources: [backtrader/btrun/btrun.py:72-169]()

### Command Line Arguments

The `btrun` utility provides numerous arguments to customize the backtesting process. Here are the key options:

#### Data Options

| Option | Description |
|--------|-------------|
| `--data`, `-d` | Data files to be added (required, can specify multiple) |
| `--format` | Data format (default: btcsv) |
| `--fromdate`, `-f` | Starting date in YYYY-MM-DD[THH:MM:SS] format |
| `--todate`, `-t` | Ending date in YYYY-MM-DD[THH:MM:SS] format |
| `--timeframe`, `-tf` | Data timeframe (e.g., days, minutes) |
| `--compression`, `-cp` | Data compression factor |

#### Strategy and Analysis Options

| Option | Description |
|--------|-------------|
| `--strategy`, `-st` | Strategy specification (module:name:kwargs) |
| `--signal`, `-sig` | Signal specification (module:signaltype:name:kwargs) |
| `--observer`, `-ob` | Observer specification (module:name:kwargs) |
| `--analyzer`, `-an` | Analyzer specification (module:name:kwargs) |
| `--indicator`, `-ind` | Indicator specification (module:name:kwargs) |

#### Output and Visualization

| Option | Description |
|--------|-------------|
| `--plot`, `-p` | Enable plotting with optional kwargs |
| `--pranalyzer` | Automatically print analyzers |
| `--ppranalyzer` | Pretty print analyzers |
| `--writer`, `-wr` | Add a system writer for output |

#### Broker Settings

| Option | Description |
|--------|-------------|
| `--cash`, `-cash` | Initial cash amount |
| `--commission`, `-comm` | Commission value |
| `--margin`, `-marg` | Margin value |
| `--mult`, `-mul` | Multiplier value |
| `--interest` | Credit interest rate |
| `--slip_perc` | Slippage percentage |
| `--slip_fixed` | Fixed slippage amount |

Sources: [backtrader/btrun/btrun.py:414-739]()

### Example Usage

Here's a basic example of using `btrun` to run a simple moving average crossover strategy:

```bash
btrun --data mydata.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000 --plot
```

This command will:
1. Load data from `mydata.csv`
2. Use the built-in SMA_CrossOver strategy with fast period=10 and slow period=30
3. Set initial cash to $10,000
4. Plot the results after execution

Sources: [backtrader/btrun/btrun.py:72-169]()

## Yahoo Finance Downloader

The Yahoo Finance Downloader (`yahoodownload.py`) is a standalone tool for downloading historical market data from Yahoo Finance.

### Architecture

```mermaid
flowchart TD
    CLI[CLI Arguments] -->|"Parse"| YahooDownload["YahooDownload Class"]
    YahooDownload -->|"Make web requests"| Yahoo["Yahoo Finance API"]
    Yahoo -->|"Retrieve data"| YahooDownload
    YahooDownload -->|"Process & format"| CSV["CSV Output File"]
```

Sources: [tools/yahoodownload.py:47-161]()

### Command Line Arguments

| Option | Description |
|--------|-------------|
| `--ticker` | Ticker symbol to be downloaded (required) |
| `--fromdate` | Starting date in YYYY-MM-DD format (required) |
| `--todate` | Ending date in YYYY-MM-DD format (required) |
| `--timeframe` | Data timeframe: d (day), w (week), m (month) |
| `--outfile` | Output file name (required) |
| `--reverse` | Reverse the order of downloaded data |

Sources: [tools/yahoodownload.py:163-185]()

### Example Usage

```bash
python yahoodownload.py --ticker AAPL --fromdate 2020-01-01 --todate 2023-01-01 --timeframe d --outfile AAPL.csv
```

This command downloads daily Apple stock data from January 1, 2020, to January 1, 2023, and saves it to AAPL.csv.

Sources: [tools/yahoodownload.py:188-243]()

## Data Rewriter

The Data Rewriter (`rewrite-data.py`) converts data from various formats to the Backtrader CSV format.

### Architecture

```mermaid
flowchart TD
    CLI[CLI Arguments] -->|"Parse"| Cerebro["Cerebro Instance"]
    SourceData["Source Data File"] -->|"Load with appropriate format"| DataFeed["Data Feed"]
    DataFeed -->|"Add to"| Cerebro
    Cerebro -->|"Run with RewriteStrategy"| RewriteStrategy["RewriteStrategy"]
    RewriteStrategy -->|"Process & convert"| OutputFile["Target CSV File"]
```

Sources: [tools/rewrite-data.py:50-95](), [tools/rewrite-data.py:96-139]()

### Command Line Arguments

| Option | Description |
|--------|-------------|
| `--format`, `-fmt` | Source data format |
| `--infile`, `-i` | Input file to be read (required) |
| `--outfile`, `-o` | Output file to write to |
| `--fromdate`, `-f` | Filter data starting from this date |
| `--todate`, `-t` | Filter data ending at this date |
| `--separator`, `-s` | Delimiter for output CSV (default: comma) |
| `--plot`, `-p` | Plot the read data with optional kwargs |

Sources: [tools/rewrite-data.py:141-178]()

### Example Usage

```bash
python rewrite-data.py --format yahoocsv --infile AAPL_yahoo.csv --outfile AAPL_bt.csv
```

This command converts Yahoo Finance CSV format data to Backtrader CSV format.

Sources: [tools/rewrite-data.py:96-139]()

## Integration with Backtrader Components

The command-line tools integrate with various Backtrader components, allowing access to most of the framework's functionality through the command line:

```mermaid
flowchart LR
    subgraph "Command Line Tools"
        btrun["btrun"]
        yahoo["yahoodownload.py"]
        rewrite["rewrite-data.py"]
    end
    
    subgraph "Data Feeds"
        CSV["BacktraderCSVData"]
        Yahoo["YahooFinanceData"]
        VC["VChartData"]
        MT4["MT4CSVData"]
        Sierra["SierraChartCSVData"]
    end
    
    subgraph "Core Components"
        Cerebro["Cerebro"]
        Strategy["Strategy Classes"]
        Indicators["Indicators"]
        Analyzers["Analyzers"]
        Observers["Observers"]
        Writer["Writers"]
    end
    
    btrun -->|"configures"| Cerebro
    btrun -->|"loads"| Strategy
    btrun -->|"selects"| Data Feeds
    btrun -->|"adds"| Indicators
    btrun -->|"adds"| Analyzers
    btrun -->|"adds"| Observers
    btrun -->|"adds"| Writer
    
    yahoo -->|"creates"| CSV
    rewrite -->|"converts to"| CSV
```

Sources: [backtrader/btrun/btrun.py:34-59](), [tools/rewrite-data.py:35-47]()

## Common Usage Patterns

### Running Pre-defined Strategies

```bash
btrun -d data.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000
```

### Running Custom Strategies

```bash
btrun -d data.csv --strategy mystrategy.py:MyStrategy:param1=10 --cash 10000
```

### Data Preprocessing Workflow

```bash
# 1. Download data
python yahoodownload.py --ticker AAPL --fromdate 2020-01-01 --todate 2023-01-01 --outfile AAPL_raw.csv

# 2. Convert to Backtrader format if needed
python rewrite-data.py --format yahoocsv --infile AAPL_raw.csv --outfile AAPL_bt.csv

# 3. Run backtest
btrun -d AAPL_bt.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000 --plot
```

Sources: [backtrader/btrun/btrun.py:72-169](), [tools/yahoodownload.py:188-243](), [tools/rewrite-data.py:96-139]()

## Advanced Options

### Data Resampling and Replay

`btrun` supports data resampling and replay through dedicated command-line options:

```bash
# Resample data to weekly timeframe
btrun -d data.csv --resample weeks:1 --strategy mystrategy.py

# Replay data in 5-minute intervals
btrun -d data.csv --replay minutes:5 --strategy mystrategy.py
```

Sources: [backtrader/btrun/btrun.py:87-109]()

### Multiple Data Feeds

```bash
btrun -d data1.csv -d data2.csv --strategy :MultiAssetStrategy --plot
```

Sources: [backtrader/btrun/btrun.py:204-242]()

### Custom Module Loading

The `btrun` tool can dynamically load Python modules to use custom strategies, indicators, or analyzers:

```bash
btrun -d data.csv --strategy /path/to/mystrategy.py:MyStrategy:param1=10
```

Sources: [backtrader/btrun/btrun.py:279-318](), [backtrader/btrun/btrun.py:322-371]()

## Conclusion

The Backtrader command-line tools provide a flexible interface to the Backtrader framework without requiring Python script development. These tools are particularly useful for quick tests, data preparation, and running predefined strategies with different parameters.

For more advanced backtesting needs requiring complex strategy logic, optimization, or custom indicators, direct Python programming with the Backtrader API offers greater flexibility. See [Core Architecture](#2) for deeper information on the Backtrader programming interface.

---

