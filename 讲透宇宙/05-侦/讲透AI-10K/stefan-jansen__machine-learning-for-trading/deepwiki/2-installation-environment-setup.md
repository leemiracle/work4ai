<!-- source: DeepWiki mcp.deepwiki.com · repo stefan-jansen/machine-learning-for-trading · page 2 Installation & Environment Setup · fetched 2026-11-19 -->

# Installation & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/create_stooq_data.ipynb](data/create_stooq_data.ipynb)
- [installation/linux/ml4t.txt](installation/linux/ml4t.txt)
- [installation/linux/ml4t.yml](installation/linux/ml4t.yml)
- [installation/macosx/ml4t.txt](installation/macosx/ml4t.txt)
- [installation/macosx/ml4t.yml](installation/macosx/ml4t.yml)
- [installation/ml4t-base.yml](installation/ml4t-base.yml)

</details>



This document provides detailed instructions for setting up the required environment to run the Machine Learning for Trading (ML4T) codebase. It covers Python environment setup, dependency installation, and initial data configuration. For information about specific data sources and acquisition methods, see [Data Acquisition & Processing](#3).

## Environment Overview

The ML4T environment requires numerous specialized libraries for financial data processing, machine learning, visualization, and algorithmic trading. The setup is managed through Conda environments to ensure reproducibility across different operating systems.

### Environment Architecture

```mermaid
flowchart TD
    A["Base Environment<br>ml4t-base.yml"] --> B["OS-Specific Environment"]
    B --> C1["Linux Environment<br>linux/ml4t.yml"]
    B --> C2["macOS Environment<br>macosx/ml4t.yml"]
    
    subgraph "Core Components"
        D1["Data Processing<br>pandas/numpy/pyarrow"]
        D2["ML Libraries<br>scikit-learn/tensorflow/pytorch"]
        D3["Trading Libraries<br>zipline-reloaded/backtrader"]
        D4["Visualization<br>matplotlib/plotly/seaborn"]
    end
    
    C1 & C2 --> D1 & D2 & D3 & D4
    
    D1 & D2 & D3 & D4 --> E["Development Environment<br>Jupyter/ipywidgets"]
    E --> F["ML4T Workflows"]
```

Sources: [installation/ml4t-base.yml:1-98](), [installation/linux/ml4t.yml:1-522](), [installation/macosx/ml4t.yml:1-502]()

## Installation Requirements

Before installing the ML4T environment, ensure you have:

1. A system with at least 8GB of RAM (16GB+ recommended)
2. At least 5GB of free disk space
3. Anaconda or Miniconda installed

## Setting up the Conda Environment

### Base Environment Setup

The project uses a comprehensive environment defined in the base configuration file which contains all required dependencies.

```mermaid
flowchart LR
    A["ml4t-base.yml"] --> B["Create Conda Environment"]
    B --> C["Install Core Libraries"]
    C --> D["Install OS-Specific Libraries"]
    D --> E["Install Pip Dependencies"]
    E --> F["Verify Installation"]
    
    subgraph "Major Dependencies"
        G1["Data: pandas/numpy"]
        G2["ML: tensorflow/pytorch"]
        G3["Trading: zipline-reloaded"]
        G4["Viz: matplotlib/plotly"]
    end
    
    C --> G1 & G2 & G3 & G4
```

Sources: [installation/ml4t-base.yml:1-98]()

### Installation Steps

1. **Clone the repository**

   ```bash
   git clone https://github.com/stefan-jansen/machine-learning-for-trading.git
   cd machine-learning-for-trading
   ```

2. **Create the environment from the appropriate file**

   For **Linux**:
   ```bash
   conda env create -f installation/linux/ml4t.yml
   ```

   For **macOS**:
   ```bash
   conda env create -f installation/macosx/ml4t.yml
   ```

   If you encounter issues with the full environment files, try the base environment:
   ```bash
   conda env create -f installation/ml4t-base.yml
   ```

3. **Activate the environment**

   ```bash
   conda activate ml4t
   ```

4. **Verify installation**

   ```bash
   python -c "import pandas, numpy, tensorflow, zipline"
   ```

Sources: [installation/ml4t-base.yml:1-98](), [installation/linux/ml4t.yml:1-522](), [installation/macosx/ml4t.yml:1-502]()

## Key Dependencies

The ML4T environment includes over 90 packages organized into several functional categories:

| Category | Key Libraries | Purpose |
|----------|--------------|---------|
| Data Processing | pandas, numpy, pyarrow | Core data manipulation and analysis |
| Machine Learning | scikit-learn, tensorflow, pytorch, xgboost, catboost, lightgbm | ML model development |
| Bayesian Modeling | pymc3, arviz | Probabilistic programming and Bayesian inference |
| Trading-specific | zipline-reloaded, backtrader, alphalens-reloaded, pyfolio-reloaded, ta-lib | Backtesting and strategy evaluation |
| Visualization | matplotlib, plotly, bokeh, seaborn | Data visualization and chart creation |
| NLP | nltk, spacy, gensim | Text processing for alternative data |
| Development | jupyter, ipywidgets | Interactive development and visualization |

### Dependency Relationships

```mermaid
graph TD
    A["ML4T Environment"] --> B["Core Data Processing"]
    A --> C["Machine Learning"]
    A --> D["Trading & Backtesting"]
    A --> E["Visualization"]
    
    subgraph "Core Data Processing"
        B1["pandas<1.3<br>Data manipulation"]
        B2["numpy<br>Numerical computing"]
        B3["pyarrow<br>Columnar data"]
        B4["pytables<br>HDF5 storage"]
    end
    
    subgraph "Trading & Backtesting"
        D1["zipline-reloaded<br>Event-driven backtesting"]
        D2["backtrader<br>Backtesting framework"]
        D3["alphalens-reloaded<br>Alpha factor analysis"]
        D4["pyfolio-reloaded<br>Portfolio analysis"]
        D5["ta-lib<br>Technical indicators"]
    end
    
    subgraph "Machine Learning"
        C1["scikit-learn<br>ML algorithms"]
        C2["tensorflow<br>Deep learning"]
        C3["pytorch<br>Deep learning"]
        C4["xgboost/lightgbm/catboost<br>Gradient boosting"]
        C5["pymc3<br>Bayesian modeling"]
    end
    
    B1 & B2 -- "Provides data to" --> C
    B1 & B2 -- "Provides data to" --> D
    C -- "Generates signals" --> D
    D & C -- "Output visualized by" --> E
```

Sources: [installation/ml4t-base.yml:13-92]()

## Data Initialization

After setting up the environment, you'll need to prepare the financial data used in various examples. The repository uses various data sources, including STOOQ stock and ETF price data.

### Data Setup Process

```mermaid
flowchart TD
    A["get_stooq_prices_and_tickers()"] --> B["Download Price Data"]
    B --> C["Process and Clean Data"]
    C --> D["Store in HDF5 Format"]
    
    subgraph "Data Sources"
        E1["US Stocks & ETFs"]
        E2["Japan Stocks"]
    end
    
    E1 & E2 --> B
    
    D --> F["assets.h5<br>Central Data Store"]
    
    G1["Chapter 9<br>Time Series Models"] --> F
    G2["Chapter 11<br>Decision Trees/Random Forests"] --> F
    
    style F stroke-width:2px
```

Sources: [data/create_stooq_data.ipynb:311-1305]()

### Downloading STOOQ Data

The repository includes a notebook to download financial market data from STOOQ for backtesting purposes:

1. Navigate to the data directory: `cd data`
2. Run the Jupyter notebook: `jupyter notebook create_stooq_data.ipynb`

> **Note**: As of December 2020, STOOQ requires CAPTCHA verification for downloads. You may need to manually download data from their website: https://stooq.com/db/h/

The data workflow:
1. Downloads price data for selected markets and asset classes
2. Processes and cleans the data
3. Stores it in HDF5 format (`assets.h5`) for efficient access

Sources: [data/create_stooq_data.ipynb:95-105](), [data/create_stooq_data.ipynb:140-182](), [data/create_stooq_data.ipynb:311-1305]()

## Common Troubleshooting Issues

### Dependency Conflicts

If you encounter dependency conflicts during installation:

1. Try creating the environment with `--no-deps` flag and then manually install compatible versions:
   ```bash
   conda env create --no-deps -f installation/ml4t-base.yml
   conda activate ml4t
   conda install pandas=1.2.5 numpy=1.20.3
   ```

2. Check for conflicting packages and try removing/reinstalling them:
   ```bash
   conda remove package_name --force
   conda install package_name=version
   ```

### TA-Lib Installation Issues

TA-Lib often causes installation problems:

1. **Linux**: Install system dependencies first:
   ```bash
   sudo apt-get install build-essential
   sudo apt-get install libta-lib-dev
   ```

2. **macOS**: Install with Homebrew:
   ```bash
   brew install ta-lib
   ```

3. If Conda installation fails, try pip:
   ```bash
   pip install TA-Lib
   ```

### HDF5/PyTables Issues

If you encounter problems with HDF5 or PyTables:

1. Install HDF5 system libraries:
   ```bash
   # Linux
   sudo apt-get install libhdf5-dev
   
   # macOS
   brew install hdf5
   ```

2. Reinstall PyTables:
   ```bash
   pip uninstall tables
   pip install tables
   ```

## Environment Verification

To verify that your environment is correctly set up:

1. Activate the environment:
   ```bash
   conda activate ml4t
   ```

2. Start Jupyter and run a simple notebook:
   ```bash
   jupyter notebook
   ```

3. Create a new notebook and test importing key libraries:
   ```python
   import pandas as pd
   import numpy as np
   import matplotlib.pyplot as plt
   import tensorflow as tf
   import torch
   import zipline
   ```

If all imports succeed without errors, your environment is properly configured.

## Environment Components Overview

The ML4T environment integrates numerous specialized components to support the machine learning for trading workflow:

```mermaid
graph TD
    A["ML4T Environment"] --> B["Data Acquisition"]
    A --> C["Data Processing"]
    A --> D["Model Development"]
    A --> E["Backtesting"]
    A --> F["Evaluation"]
    
    subgraph "Data Acquisition"
        B1["pandas-datareader<br>Market data APIs"]
        B2["yfinance<br>Yahoo Finance data"]
        B3["quandl<br>Financial datasets"]
        B4["requests/beautifulsoup4<br>Web scraping"]
    end
    
    subgraph "Data Processing"
        C1["pandas<br>Data manipulation"]
        C2["numpy<br>Numerical operations"]
        C3["ta-lib<br>Technical indicators"]
        C4["scipy<br>Scientific computing"]
    end
    
    subgraph "Model Development"
        D1["scikit-learn<br>Classical ML"]
        D2["tensorflow/pytorch<br>Deep learning"]
        D3["xgboost/lightgbm/catboost<br>Gradient boosting"]
        D4["pymc3<br>Bayesian modeling"]
        D5["arch<br>Time series models"]
    end
    
    subgraph "Backtesting"
        E1["zipline-reloaded<br>Event-driven backtesting"]
        E2["backtrader<br>Strategy testing"]
        E3["trading-calendars<br>Exchange schedules"]
    end
    
    subgraph "Evaluation"
        F1["alphalens-reloaded<br>Factor analysis"]
        F2["pyfolio-reloaded<br>Portfolio performance"]
        F3["matplotlib/seaborn<br>Visualization"]
    end
    
    B --> C --> D --> E --> F
```

Sources: [installation/ml4t-base.yml:13-97]()

This comprehensive environment enables the complete machine learning for trading workflow, from data acquisition to strategy evaluation, with specialized tools for each stage of the process.

---

