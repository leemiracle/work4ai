<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 7 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/.readthdocs.yaml](docs/.readthdocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/start/installation.rst](docs/source/start/installation.rst)
- [finrl/agents/elegantrl/models.py](finrl/agents/elegantrl/models.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the installation procedures, dependency management, and environment setup for the FinRL framework across different platforms. It provides step-by-step instructions for setting up FinRL for development, testing, and production use.

For information about system configuration after installation, see [Configuration](#8). For development environment setup including PyCharm and multi-repository workflows, see [Development Environment Setup](#9.1).

## Installation Overview

The FinRL installation process involves three main components: system dependencies, Python environment setup, and FinRL package installation. The framework supports multiple installation methods depending on your use case.

```mermaid
graph TB
    subgraph "System Prerequisites"
        SYS_DEPS["System Dependencies<br/>cmake, openmpi, swig"]
        PYTHON["Python Environment<br/>≥3.7, Anaconda recommended"]
        PLATFORM["Platform Setup<br/>macOS, Ubuntu, Windows"]
    end
    
    subgraph "Installation Methods"
        PIP_DEV["Development Install<br/>pip install git+https://..."]
        PIP_LOCAL["Local Install<br/>pip install ."]
        SETUP_PY["setup.py"]
    end
    
    subgraph "Dependencies Resolution"
        REQ_TXT["requirements.txt"]
        CORE_DEPS["Core Dependencies<br/>numpy, pandas, gymnasium"]
        DRL_DEPS["DRL Libraries<br/>elegantrl, stable-baselines3"]
        DATA_DEPS["Data Sources<br/>yfinance, alpaca-py, wrds"]
        OPTIONAL["Optional Dependencies<br/>TA-lib, box2d"]
    end
    
    subgraph "Verification"
        IMPORT_TEST["Import Test<br/>import finrl"]
        NOTEBOOK_TEST["Notebook Test<br/>FinRL-Tutorials"]
        EXAMPLE_RUN["Example Script<br/>Stock_NeurIPS2018.py"]
    end
    
    PLATFORM --> SYS_DEPS
    PYTHON --> PIP_DEV
    PYTHON --> PIP_LOCAL
    
    SETUP_PY --> REQ_TXT
    REQ_TXT --> CORE_DEPS
    REQ_TXT --> DRL_DEPS
    REQ_TXT --> DATA_DEPS
    REQ_TXT --> OPTIONAL
    
    PIP_DEV --> IMPORT_TEST
    PIP_LOCAL --> IMPORT_TEST
    IMPORT_TEST --> NOTEBOOK_TEST
    NOTEBOOK_TEST --> EXAMPLE_RUN
```

Sources: [requirements.txt:1-58](), [setup.py:6-51](), [docs/source/start/installation.rst:1-236]()

## Platform-Specific Requirements

### System Dependencies by Platform

| Platform | Required Packages | Installation Command |
|----------|------------------|---------------------|
| macOS | cmake, openmpi, swig | `brew install cmake openmpi swig` |
| Ubuntu/Debian | cmake, libopenmpi-dev, python3-dev, zlib1g-dev, libgl1-mesa-glx, swig | `sudo apt-get install cmake libopenmpi-dev python3-dev zlib1g-dev libgl1-mesa-glx swig` |
| Windows | Visual Studio Build Tools | Manual installation required |

### Python Version Compatibility

The FinRL framework supports Python versions 3.7 through 3.12 as specified in the setup configuration:

```mermaid
graph LR
    subgraph "Supported Python Versions"
        PY37["Python 3.7<br/>Minimum required"]
        PY38["Python 3.8"]
        PY39["Python 3.9"] 
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12<br/>Latest supported"]
    end
    
    subgraph "Implementation Support"
        CPYTHON["CPython<br/>Primary implementation"]
        PYPY["PyPy<br/>Alternative implementation"]
    end
    
    PY37 --> CPYTHON
    PY38 --> CPYTHON
    PY39 --> CPYTHON
    PY310 --> CPYTHON
    PY311 --> CPYTHON
    PY312 --> CPYTHON
    
    PY37 --> PYPY
    PY38 --> PYPY
```

Sources: [setup.py:39-46](), [setup.py:50]()

## Core Installation Methods

### Development Installation (Recommended)

For active development and access to the latest features:

```bash
pip install git+https://github.com/AI4Finance-Foundation/FinRL.git
```

This method installs directly from the GitHub repository and is recommended for users who want the most up-to-date version.

### Local Installation

For local development when you have cloned the repository:

```bash
git clone https://github.com/AI4Finance-Foundation/FinRL.git
cd FinRL
pip install .
```

The local installation uses the `setup.py` configuration which automatically reads dependencies from `requirements.txt`.

Sources: [setup.py:6-18](), [docs/source/start/installation.rst:55-60](), [docs/source/start/installation.rst:115-120]()

## Dependency Management

### Core Dependencies Structure

```mermaid
graph TB
    subgraph "Data Processing Dependencies"
        NUMPY["numpy>=1.17.3<br/>Numerical computing"]
        PANDAS["pandas>=1.1.5<br/>Data manipulation"]
        PANDAS_CAL["pandas_market_calendars<br/>Trading calendars"]
        STOCKSTATS["stockstats>=0.4.0<br/>Technical indicators"]
    end
    
    subgraph "Machine Learning Dependencies"
        SKLEARN["scikit-learn>=0.21.0<br/>Classical ML algorithms"]
        SCIPY["scipy<br/>Scientific computing"]
        STABLE_B3["stable-baselines3[extra]<br/>DRL algorithms"]
        ELEGANTRL["elegantrl<br/>DRL library"]
        RAY["ray[default], ray[tune]<br/>Distributed computing"]
    end
    
    subgraph "Trading API Dependencies"
        ALPACA_PY["alpaca-py<br/>Modern Alpaca API"]
        ALPACA_TRADE["alpaca_trade_api>=2.1.0<br/>Legacy Alpaca API"]
        YFINANCE["yfinance<br/>Yahoo Finance data"]
        CCXT["ccxt>=1.66.32<br/>Cryptocurrency exchanges"]
        WRDS["wrds<br/>Academic financial data"]
        JQDATA["jqdatasdk<br/>Chinese market data"]
    end
    
    subgraph "Environment Dependencies"
        GYMNASIUM["gymnasium<br/>RL environment interface"]
        BOX2D["box2d (optional)<br/>Physics simulation"]
    end
    
    subgraph "Development Dependencies"
        PYTEST["pytest<br/>Testing framework"]
        PRE_COMMIT["pre-commit<br/>Code quality hooks"]
        SPHINX["sphinx, sphinx_rtd_theme<br/>Documentation"]
    end
```

Sources: [requirements.txt:1-58]()

### Special Installation Requirements

#### TA-lib Installation

TA-lib requires special installation procedures due to its C dependencies:

```bash
# macOS
brew install ta-lib
pip install TA-lib

# Ubuntu
sudo apt-get install libta-lib-dev
pip install TA-lib

# Conda (recommended for all platforms)
conda install -c conda-forge ta-lib
```

#### Box2D Installation (Optional)

For physics-based trading simulations:

```bash
# Standard installation
pip install box2d-py

# If encountering RAND_LIMIT_swigconstant errors
pip install box2d box2d-kengz
```

Sources: [requirements.txt:48](), [docs/source/start/installation.rst:62-78]()

## Package Configuration

### Setup.py Configuration Details

The package configuration in `setup.py` defines key metadata and installation behavior:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Package Name | "FinRL" | PyPI package identifier |
| Version | "0.3.8" | Current release version |
| Python Requirement | ">=3.7" | Minimum Python version |
| License | "MIT" | Open source license |
| Author | "AI4Finance Foundation" | Package maintainer |

### Pre-commit Hooks Configuration

The framework includes automated code quality checks through pre-commit hooks:

```mermaid
graph LR
    subgraph "Pre-commit Pipeline"
        COMMIT["Git Commit"]
        HOOKS["Pre-commit Hooks"]
        CHECKS["Quality Checks"]
        SUCCESS["Commit Success"]
        FAILURE["Commit Blocked"]
    end
    
    subgraph "Enabled Checks"
        DOC_CHECK["check-docstring-first"]
        YAML_CHECK["check-yaml"]
        EOF_FIX["end-of-file-fixer"]
        REQ_FIX["requirements-txt-fixer"]
        TRAIL_FIX["trailing-whitespace"]
        IMPORTS["reorder-python-imports"]
        PYUPGRADE["pyupgrade --py37-plus"]
        BLACK["black code formatting"]
        FLAKE8["flake8 linting"]
    end
    
    COMMIT --> HOOKS
    HOOKS --> CHECKS
    CHECKS --> DOC_CHECK
    CHECKS --> YAML_CHECK
    CHECKS --> EOF_FIX
    CHECKS --> REQ_FIX
    CHECKS --> TRAIL_FIX
    CHECKS --> IMPORTS
    CHECKS --> PYUPGRADE
    CHECKS --> BLACK
    CHECKS --> FLAKE8
    
    CHECKS --> SUCCESS
    CHECKS --> FAILURE
```

Sources: [setup.py:20-51](), [.pre-commit-config.yaml:1-31]()

## Installation Verification

### Import Test

After installation, verify the setup by importing core FinRL modules:

```python
import finrl
from finrl.config import INDICATORS
from finrl.meta.env_stock_trading.env_stocktrading import StockTradingEnv
```

### Running Example Scripts

Test the installation using the provided example script:

```bash
python Stock_NeurIPS2018.py
```

This script validates the complete FinRL pipeline including data downloading, environment setup, and agent training.

### Tutorial Notebooks

Clone and run the FinRL-Tutorials repository to verify full functionality:

```bash
git clone https://github.com/AI4Finance-Foundation/FinRL-Tutorials.git
cd FinRL-Tutorials
jupyter notebook
```

Sources: [docs/source/start/installation.rst:167-172](), [docs/source/start/installation.rst:227-235]()

## Common Installation Issues

### Known Compatibility Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| zipline conflicts | zipline package conflicts with FinRL | `pip uninstall zipline` before installation |
| TA-lib compilation errors | Missing C dependencies | Use conda installation method |
| Box2D RAND_LIMIT errors | Incompatible Box2D version | Install `box2d-kengz` instead |
| China access issues | Network restrictions for Yahoo Finance | Use VPN for data source access |

### Dependency Conflicts

The framework manages dependency conflicts through careful version pinning in `requirements.txt`. Key version constraints include:

- `importlib-metadata>=6.0,<=8.5.0` for compatibility
- `setuptools>=65.5.0` for modern packaging support
- `wheel>=0.33.6` for efficient installation

Sources: [requirements.txt:8](), [requirements.txt:37](), [requirements.txt:52](), [docs/source/start/installation.rst:145-148](), [docs/source/start/installation.rst:173-184]()

---

