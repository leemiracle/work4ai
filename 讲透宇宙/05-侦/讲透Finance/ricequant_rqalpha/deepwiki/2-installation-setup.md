<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 2 Installation & Setup · fetched 2026-11-12 -->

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

