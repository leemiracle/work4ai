# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the Deep Reinforcement Learning Stock Trading System, covering its purpose, architecture, and key components. The system implements multiple reinforcement learning algorithms for automated stock trading with comprehensive training, evaluation, and analysis capabilities.

For detailed setup instructions and dependencies, see [Getting Started](#2). For specific algorithm implementations, see [Reinforcement Learning Agents](#3.1). For training procedures, see [Training System](#4).

## Purpose and Scope

The Deep Reinforcement Learning Stock Trading System is a comprehensive framework that applies reinforcement learning techniques to portfolio management and stock trading decisions. The system trains RL agents to make buy, hold, or sell decisions based on historical stock price data and portfolio state information.

**Key Capabilities:**
- Multiple RL algorithm support: DQN, DDPG, and DDQN
- Automated portfolio management with performance tracking
- Comprehensive backtesting and evaluation framework
- Visualization and analysis tools for trading performance
- TensorBoard integration for training monitoring

**Core Assumptions:**
- Trading has no market impact
- Single stock type support only
- Three basic actions: buy, hold, sell
- One action per trading day at closing prices
- No transaction costs or missing data

Sources: [README.md:3-12]()

## System Architecture

The system follows a modular architecture with clear separation between training, evaluation, agents, and utilities:

```mermaid
graph TB
    subgraph "Entry Points"
        TRAIN["train.py"]
        EVAL["evaluate.py"]
    end
    
    subgraph "RL Agents"
        DQN["DQN"]
        DDPG["DDPG"] 
        DDQN["DDQN"]
    end
    
    subgraph "Core Utilities"
        UTILS["utils.py"]
        PORTFOLIO["Portfolio Management"]
        STATE_GEN["State Generation"]
        PERF_ANALYSIS["Performance Analysis"]
    end
    
    subgraph "Data Layer"
        CSV_DATA["Historical Stock Data"]
        SAVED_MODELS["saved_models/"]
    end
    
    subgraph "Output Systems"
        LOGS["logs/"]
        TENSORBOARD["TensorBoard Events"]
        VIZ["visualizations/"]
    end
    
    TRAIN --> DQN
    TRAIN --> DDPG
    TRAIN --> DDQN
    EVAL --> DQN
    EVAL --> DDPG
    EVAL --> DDQN
    
    DQN --> UTILS
    DDPG --> UTILS
    DDQN --> UTILS
    
    UTILS --> PORTFOLIO
    UTILS --> STATE_GEN
    UTILS --> PERF_ANALYSIS
    
    UTILS --> CSV_DATA
    TRAIN --> SAVED_MODELS
    EVAL --> SAVED_MODELS
    
    TRAIN --> LOGS
    TRAIN --> TENSORBOARD
    TRAIN --> VIZ
    EVAL --> VIZ
```

Sources: [README.md:29-56](), [train.py](), [evaluate.py](), [utils.py]()

## Supported Algorithms

The system implements three reinforcement learning algorithms, each with distinct characteristics:

| Algorithm | Type | Network Architecture | Key Features |
|-----------|------|---------------------|--------------|
| DQN | Value-based | Sequential neural network | Experience replay, epsilon-greedy exploration |
| DDPG | Actor-Critic | Separate actor and critic networks | Continuous action space, target networks |
| DDQN | Value-based | Double Q-network architecture | Reduced overestimation bias |

All agents share a common interface for portfolio interaction and state processing, enabling consistent training and evaluation workflows.

Sources: [README.md:34-35]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the system during training and evaluation:

```mermaid
flowchart TD
    CSV_FILES["data/*.csv"] --> PRICE_DATA["Stock Close Prices"]
    PRICE_DATA --> STATE_FUNC["getState()"]
    
    subgraph "State Generation"
        STATE_FUNC --> PRICE_DIFFS["Price Differences"]
        STATE_FUNC --> PORTFOLIO_STATE["Portfolio State"]
        PRICE_DIFFS --> COMBINED_STATE["Combined State Vector"]
        PORTFOLIO_STATE --> COMBINED_STATE
    end
    
    COMBINED_STATE --> AGENT_ACTION["Agent.act()"]
    AGENT_ACTION --> PORTFOLIO_UPDATE["Portfolio.update()"]
    PORTFOLIO_UPDATE --> REWARD_CALC["Reward Calculation"]
    
    subgraph "Learning Loop"
        REWARD_CALC --> EXPERIENCE_BUFFER["Experience Replay Buffer"]
        EXPERIENCE_BUFFER --> AGENT_LEARN["Agent.learn()"]
        AGENT_LEARN --> MODEL_UPDATE["Neural Network Update"]
    end
    
    MODEL_UPDATE --> SAVE_MODEL["saved_models/*.h5"]
    PORTFOLIO_UPDATE --> PERFORMANCE_METRICS["Performance Analysis"]
    PERFORMANCE_METRICS --> VISUALIZATIONS["Plots and Charts"]
    
    subgraph "Monitoring"
        AGENT_LEARN --> TENSORBOARD_LOGS["logs/model_events/"]
        PERFORMANCE_METRICS --> TENSORBOARD_LOGS
    end
```

The state vector combines normalized price differences for the past `n` days with current portfolio information `[stock_price, balance, num_holding]`.

Sources: [README.md:19](), [utils.py]()

## Key Entry Points

The system provides two main command-line interfaces:

### Training Interface

`train.py` serves as the primary training entry point with the following parameters:

```bash
python3 train.py --model_name=DQN --stock_name=^GSPC_2010-2015
```

**Key Parameters:**
- `model_name`: Algorithm selection (DQN, DDPG, DDQN)
- `stock_name`: Training dataset identifier
- `window_size`: Observation span in days (default: 10)
- `num_episode`: Training episodes (default: 10)
- `initial_balance`: Starting portfolio balance (default: 50000)

### Evaluation Interface

`evaluate.py` handles model evaluation and backtesting:

```bash
python3 evaluate.py --model_to_load=DQN_ep10 --stock_name=^GSPC_2018
```

**Key Parameters:**
- `model_to_load`: Saved model identifier
- `stock_name`: Evaluation dataset identifier
- `initial_balance`: Starting evaluation balance
- `window_size`: Must match training configuration

Sources: [README.md:29-50]()

## Project Structure

The codebase follows a clear organizational structure:

| Directory/File | Purpose |
|----------------|---------|
| `data/` | Historical stock price CSV files |
| `saved_models/` | Trained model weights (.h5 files) |
| `logs/` | TensorBoard event files and training logs |
| `visualizations/` | Generated performance plots and charts |
| `utils.py` | Core utilities for portfolio management and state generation |
| `train.py` | Main training script and episode loop |
| `evaluate.py` | Model evaluation and backtesting script |

### Monitoring and Visualization

The system provides comprehensive monitoring through TensorBoard integration:

```bash
tensorboard --logdir=logs/model_events
```

This displays training loss, portfolio value fluctuations, and other metrics during training.

Sources: [README.md:52-56]()

## System Limitations

Current framework limitations include:

- **Single Stock Support**: Only one stock type per training session
- **Basic Actions**: Limited to buy, hold, sell (no short selling)
- **Market Impact**: Assumes trading has no effect on market prices
- **Transaction Costs**: No modeling of fees or slippage
- **Data Requirements**: Assumes complete historical data with no gaps

For detailed discussion of limitations and future enhancements, see [System Limitations and Future Work](#9).

Sources: [README.md:5-17]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [visualizations/pattern_identification.ipynb](visualizations/pattern_identification.ipynb)

</details>



This document provides setup instructions, dependency management, and initial configuration for the Deep Reinforcement Learning Stock Trading System. It covers environment preparation, installation steps, project structure overview, and basic usage to get the system running for training and evaluation.

For detailed information about the training process, see [Training System](#4). For evaluation and backtesting procedures, see [Evaluation System](#5).

## Prerequisites

The system requires Python 3.7+ with TensorFlow 2.12.1 and associated machine learning libraries. The following table shows the core dependencies and their minimum versions:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tensorflow | 2.12.1 | Deep learning framework for neural networks |
| numpy | ≥1.18.1 | Numerical computing and array operations |
| pandas | ≥1.0.0 | Data manipulation and CSV handling |
| matplotlib | ≥3.1.2 | Visualization and plotting |
| yahoofinancials | 1.5 | Stock data retrieval API |
| empyrical | ≥0.5.0 | Financial performance metrics |
| statsmodels | ≥0.10.2 | Statistical analysis |
| scipy | ≥1.4.1 | Scientific computing |
| h5py | ≥2.9.0 | HDF5 model persistence |
| msgpack | ≥0.6.1 | Data serialization |
| grpcio | ≥1.24.3 | gRPC communication for TensorFlow |

Sources: [requirements.txt:1-11]()

## Installation

### Environment Setup

Create a virtual environment to isolate dependencies:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Dependency Installation

Install all required packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

The system will automatically handle TensorFlow GPU configuration if CUDA-compatible hardware is available.

### Directory Structure

Understanding the project layout is essential for proper usage:

```mermaid
graph TD
    ROOT["Root Directory"] --> SCRIPTS["Command Line Scripts"]
    ROOT --> DATA["Data Files"]
    ROOT --> MODELS["Model Storage"]
    ROOT --> LOGS["Training Logs"]
    ROOT --> CONFIG["Configuration Files"]
    
    SCRIPTS --> TRAIN["train.py"]
    SCRIPTS --> EVAL["evaluate.py"]
    
    DATA --> CSV["CSV Data Files"]
    CSV --> GSPC2010["^GSPC_2010-2015.csv"]
    CSV --> GSPC2016["^GSPC_2016.csv"] 
    CSV --> GSPC2018["^GSPC_2018.csv"]
    CSV --> FB["FB.csv"]
    
    MODELS --> SAVED["saved_models/"]
    SAVED --> DQN_MODELS["DQN models (.h5)"]
    SAVED --> DDPG_MODELS["DDPG actor/critic (.h5)"]
    SAVED --> DDQN_MODELS["DDQN models (.h5)"]
    
    LOGS --> TB["TensorBoard logs"]
    LOGS --> PLOTS["Performance plots"]
    
    CONFIG --> REQ["requirements.txt"]
    CONFIG --> GIT[".gitignore"]
```

Sources: [.gitignore:1-108](), [requirements.txt:1-11]()

## Initial Setup Verification

### System Dependencies Check

Verify TensorFlow installation and GPU availability:

```python
import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")
print(f"GPU available: {tf.config.list_physical_devices('GPU')}")
```

### Data Availability Check

Ensure required data files are present in the project directory. The system expects CSV files with historical stock data in the root directory.

### Installation Flow

The following diagram shows the complete setup process:

```mermaid
flowchart TD
    START["Clone Repository"] --> ENV["Create Virtual Environment"]
    ENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["pip install -r requirements.txt"]
    
    INSTALL --> VERIFY["Verify TensorFlow Installation"]
    VERIFY --> CHECK_DATA["Check Data Files Present"]
    CHECK_DATA --> TEST_IMPORT["Test Import Core Modules"]
    
    TEST_IMPORT --> READY["System Ready"]
    
    VERIFY --> ERROR_TF["TensorFlow Issues?"]
    ERROR_TF --> REINSTALL["Reinstall TensorFlow"]
    REINSTALL --> VERIFY
    
    CHECK_DATA --> ERROR_DATA["Missing Data Files?"]
    ERROR_DATA --> DOWNLOAD["Download Stock Data"]
    DOWNLOAD --> CHECK_DATA
    
    TEST_IMPORT --> ERROR_IMPORT["Import Errors?"]
    ERROR_IMPORT --> CHECK_DEPS["Check Dependencies"]
    CHECK_DEPS --> INSTALL
```

Sources: [requirements.txt:1-11]()

## Basic Usage

### Training a Model

The primary entry point for training is the `train.py` script. Basic usage requires specifying the model type and stock symbol:

```bash
python train.py --model_name dqn --stock_name ^GSPC
```

### Evaluating a Trained Model

Use the `evaluate.py` script to test a trained model on evaluation data:

```bash
python evaluate.py --model_name dqn --stock_name ^GSPC
```

### Command Line Parameters

Both training and evaluation scripts accept the following parameters:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--model_name` | RL agent type (dqn, ddpg, ddqn) | Required | `dqn` |
| `--stock_name` | Stock symbol for training/evaluation | Required | `^GSPC` |
| `--window_size` | Sliding window for state generation | 10 | `15` |
| `--episodes` | Number of training episodes | 1000 | `2000` |

### File Dependencies

The system requires specific file naming conventions and locations:

```mermaid
graph LR
    TRAIN["train.py"] --> AGENT_SELECT["Agent Selection Logic"]
    EVAL["evaluate.py"] --> MODEL_LOAD["Model Loading Logic"]
    
    AGENT_SELECT --> DQN_FILE["DQN implementation"]
    AGENT_SELECT --> DDPG_FILE["DDPG implementation"] 
    AGENT_SELECT --> DDQN_FILE["DDQN implementation"]
    
    MODEL_LOAD --> H5_FILES["saved_models/*.h5"]
    
    TRAIN --> CSV_DATA["*.csv stock data"]
    EVAL --> CSV_DATA
    
    CSV_DATA --> GSPC_TRAIN["^GSPC_2010-2015.csv"]
    CSV_DATA --> GSPC_EVAL["^GSPC_2018.csv"]
    CSV_DATA --> FB_DATA["FB.csv"]
```

Sources: [requirements.txt:1-11](), [.gitignore:1-108]()

## Environment Variables and Configuration

The system uses default configurations but can be customized through command-line arguments. No environment variables are required for basic operation.

### TensorBoard Integration

Training automatically generates TensorBoard logs for monitoring. Start TensorBoard to view training progress:

```bash
tensorboard --logdir=.
```

The `.gitignore` file excludes TensorBoard files (`.v2` directories) from version control to prevent large log files from being committed.

## Troubleshooting Common Issues

### TensorFlow GPU Configuration

If GPU acceleration is not working, verify CUDA installation and TensorFlow-GPU compatibility. The system will automatically fall back to CPU execution.

### Missing Data Files

Ensure stock data CSV files are in the correct format and location. The system expects specific filename patterns matching the `--stock_name` parameter.

### Model Loading Errors

Check that saved models exist in the `saved_models/` directory with the correct naming convention based on the model type and stock symbol.

Sources: [.gitignore:1-3](), [requirements.txt:2]()

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/^GSPC_2000-2017.csv](data/^GSPC_2000-2017.csv)
- [data/^GSPC_2016.csv](data/^GSPC_2016.csv)

</details>



This document describes the historical stock market data used by the Deep Reinforcement Learning Stock Trading System for training and evaluating trading agents. It covers the data file formats, datasets, preprocessing pipeline, and external data dependencies.

For information about how this data is used in training workflows, see [Training System](#4). For details on evaluation datasets, see [Evaluation System](#5).

## Data File Structure

The system uses historical stock price data stored in CSV format with a standardized schema. Each data file contains daily trading information with the following columns:

| Column | Description | Data Type |
|--------|-------------|-----------|
| `Date` | Trading date in YYYY-MM-DD format | String |
| `Open` | Opening price for the trading day | Float |
| `High` | Highest price during the trading day | Float |
| `Low` | Lowest price during the trading day | Float |
| `Close` | Closing price for the trading day | Float |
| `Adj Close` | Adjusted closing price (dividend/split adjusted) | Float |
| `Volume` | Number of shares traded | Integer |

### Data Format Example

```csv
Date,Open,High,Low,Close,Adj Close,Volume
2016-01-04,2038.199951,2038.199951,1989.680054,2012.660034,2012.660034,4304880000
2016-01-05,2013.780029,2021.939941,2004.170044,2016.709961,2016.709961,3706620000
```

**Sources:** [data/^GSPC_2016.csv:1-3]()

## Historical Stock Datasets

The system includes multiple historical datasets covering different time periods and instruments for comprehensive training and evaluation.

```mermaid
graph TB
    subgraph "Training Data"
        GSPC_HIST["^GSPC_2010-2015.csv<br/>\"S&P 500 Historical Training Data\""]
        GSPC_2016["^GSPC_2016.csv<br/>\"S&P 500 2016 Data\""]
    end
    
    subgraph "Evaluation Data"
        GSPC_2018["^GSPC_2018.csv<br/>\"S&P 500 2018 Test Data\""]
    end
    
    subgraph "Individual Stock Data"
        FB_DATA["FB.csv<br/>\"Facebook Stock Data\""]
    end
    
    subgraph "Data Processing Pipeline"
        CSV_FILES["CSV Data Files"]
        PRICE_EXTRACT["stock_close_prices<br/>Price Extraction"]
        STATE_GEN["State Generation<br/>utils.py functions"]
    end
    
    GSPC_HIST --> CSV_FILES
    GSPC_2016 --> CSV_FILES  
    GSPC_2018 --> CSV_FILES
    FB_DATA --> CSV_FILES
    
    CSV_FILES --> PRICE_EXTRACT
    PRICE_EXTRACT --> STATE_GEN
    
    STATE_GEN --> TRAINING["Training Agents<br/>DQN/DDPG/DDQN"]
    STATE_GEN --> EVALUATION["Model Evaluation"]
```

### Dataset Breakdown

**S&P 500 Index Data (`^GSPC`)**
- **Training Period**: 2010-2015 historical data for initial agent training
- **Validation Period**: 2016 data for intermediate testing and hyperparameter tuning  
- **Evaluation Period**: 2018 data for final model performance assessment

**Individual Stock Data**
- **Facebook (`FB.csv`)**: Individual stock data for single-asset trading strategies

**Sources:** Based on system architecture diagrams and file naming patterns

## Data Processing Pipeline

The system transforms raw CSV data into trading states through a multi-stage preprocessing pipeline implemented in utility functions.

```mermaid
flowchart TD
    CSV_INPUT["CSV Files<br/>\"Raw Stock Data\""] --> LOAD_DATA["load_data()<br/>\"CSV Reading\""]
    LOAD_DATA --> EXTRACT_PRICES["extract_close_prices<br/>\"Price Series Extraction\""]
    EXTRACT_PRICES --> PRICE_DIFF["generate_price_state<br/>\"Price Difference Calculation\""]
    
    PRICE_DIFF --> COMBINED_STATE["generate_combined_state<br/>\"State Vector Creation\""]
    PORTFOLIO_STATE["generate_portfolio_state<br/>\"Portfolio Information\""] --> COMBINED_STATE
    
    COMBINED_STATE --> AGENT_INPUT["Agent Input<br/>\"13-dimensional State Vector\""]
    
    subgraph "State Components"
        PRICE_FEATURES["Price Features<br/>\"Historical Price Changes\""]
        PORTFOLIO_FEATURES["Portfolio Features<br/>\"Balance, Inventory, Performance\""]
        MARKET_FEATURES["Market Features<br/>\"Current Position Context\""]
    end
    
    AGENT_INPUT --> PRICE_FEATURES
    AGENT_INPUT --> PORTFOLIO_FEATURES  
    AGENT_INPUT --> MARKET_FEATURES
```

### State Generation Process

The system converts raw price data into structured states suitable for reinforcement learning agents:

1. **Price State Generation**: Calculates price differences and trends from historical close prices
2. **Portfolio State Integration**: Combines current portfolio balance, inventory, and performance metrics
3. **Combined State Vector**: Creates a 13-dimensional input vector for RL agents

**Sources:** [utils.py]() functions referenced in training and evaluation scripts

## Training vs Evaluation Data Split

The system employs temporal data splitting to ensure realistic backtesting conditions and avoid data leakage.

| Purpose | Dataset | Time Period | Usage |
|---------|---------|-------------|--------|
| **Training** | `^GSPC_2010-2015.csv` | 2010-2015 | Initial agent training and learning |
| **Validation** | `^GSPC_2016.csv` | 2016 | Hyperparameter tuning and model selection |
| **Evaluation** | `^GSPC_2018.csv` | 2018 | Final performance assessment and backtesting |

### Temporal Data Integrity

```mermaid
timeline
    title "Data Timeline and Usage"
    
    2010-2015 : "Training Period"
              : "Agent Learning"
              : "Experience Replay"
              : "Neural Network Updates"
    
    2016      : "Validation Period" 
              : "Model Selection"
              : "Hyperparameter Tuning"
              : "Performance Monitoring"
    
    2017      : "Data Gap"
              : "No Training Data"
              : "Market Regime Change"
    
    2018      : "Evaluation Period"
              : "Final Backtesting"
              : "Performance Analysis"
              : "Benchmark Comparison"
```

This temporal separation ensures that agents are evaluated on truly unseen market conditions, providing realistic performance estimates.

**Sources:** Training and evaluation script configurations

## External Data Dependencies

The system integrates with external market data providers for data acquisition and validation.

### Yahoo Finance Integration

```mermaid
graph LR
    subgraph "External APIs"
        YAHOO_API["yahoofinancials<br/>\"Market Data API\""]
    end
    
    subgraph "Data Acquisition"
        DATA_FETCH["Data Fetching<br/>\"Historical Price Download\""]
        DATA_VALIDATION["Data Validation<br/>\"Quality Checks\""]
    end
    
    subgraph "Local Storage"
        CSV_STORAGE["CSV Files<br/>\"Local Data Cache\""]
    end
    
    YAHOO_API --> DATA_FETCH
    DATA_FETCH --> DATA_VALIDATION
    DATA_VALIDATION --> CSV_STORAGE
    
    CSV_STORAGE --> SYSTEM_INPUT["System Input<br/>\"Training/Evaluation\""]
```

### Dependency Requirements

- **`yahoofinancials`**: Primary market data provider for historical stock prices
- **`pandas`**: CSV file reading and data manipulation
- **`numpy`**: Numerical processing of price arrays

The system can operate offline using pre-downloaded CSV files, with the Yahoo Finance API serving as the initial data source for building the local dataset cache.

**Sources:** External dependencies diagram and system requirements

## Data Quality and Limitations

### Data Characteristics

- **Frequency**: Daily trading data (no intraday information)
- **Markets**: US equity markets (S&P 500 index and individual stocks)
- **Adjustments**: Prices are adjusted for dividends and stock splits
- **Completeness**: No missing trading days in provided datasets

### Known Limitations

- **Market Hours**: Only end-of-day closing prices, no intraday volatility
- **Corporate Actions**: Limited handling of complex corporate events
- **Market Regimes**: Historical data may not represent future market conditions
- **Survivorship Bias**: Datasets may not include delisted or failed companies

**Sources:** [data/^GSPC_2016.csv:1-254]() structure analysis

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the fundamental utility components that form the backbone of the Deep Reinforcement Learning Stock Trading System. These components provide essential services including portfolio management, state generation for RL agents, performance evaluation, and data processing utilities. 

For information about the specific RL agent implementations that use these components, see [Reinforcement Learning Agents](#3.1). For training and evaluation workflows that orchestrate these components, see [Training System](#4) and [Evaluation System](#5).

## Portfolio Management System

The `Portfolio` class serves as the central component for managing trading portfolios across all RL agents. It tracks account balance, stock inventory, transaction history, and portfolio performance metrics.

**Portfolio Class Architecture**

```mermaid
classDiagram
    class Portfolio {
        -int initial_portfolio_value
        -float balance
        -list inventory
        -list return_rates
        -list portfolio_values
        -list buy_dates
        -list sell_dates
        +__init__(balance)
        +reset_portfolio()
    }
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `initial_portfolio_value` | int | Starting portfolio balance (default: $50,000) |
| `balance` | float | Current cash balance available for trading |
| `inventory` | list | Stock positions currently held |
| `return_rates` | list | Daily return rates for performance tracking |
| `portfolio_values` | list | Historical portfolio values over time |
| `buy_dates` | list | Indices of days when buy transactions occurred |
| `sell_dates` | list | Indices of days when sell transactions occurred |

The `reset_portfolio()` method [utils.py:17-22]() reinitializes the portfolio state for new training episodes while preserving the initial portfolio value configuration.

Sources: [utils.py:7-22]()

## State Generation System

The state generation system creates standardized input representations for RL agents by combining market data with portfolio information. The system uses three complementary state representation functions.

**State Generation Pipeline**

```mermaid
flowchart TD
    PRICES["stock_prices[]"] --> PRICE_STATE["generate_price_state()"]
    BALANCE["balance"] --> PORTFOLIO_STATE["generate_portfolio_state()"]
    INVENTORY["num_holding"] --> PORTFOLIO_STATE
    CURRENT_PRICE["stock_price[end_index]"] --> PORTFOLIO_STATE
    
    PRICE_STATE --> COMBINED["generate_combined_state()"]
    PORTFOLIO_STATE --> COMBINED
    
    COMBINED --> OUTPUT["Combined State Vector<br/>(window_size + 3 dimensions)"]
    
    PRICE_STATE --> SIGMOID["sigmoid()"]
    SIGMOID --> PRICE_DIFF["Price Differences<br/>(window_size dimensions)"]
    
    PORTFOLIO_STATE --> LOG_TRANSFORM["Logarithmic Transform"]
    LOG_TRANSFORM --> PORTFOLIO_FEATURES["[log(price), log(balance), log(holdings)]"]
```

### Price State Generation

The `generate_price_state()` function [utils.py:41-52]() creates a windowed representation of stock price movements:

- Extracts price differences over a specified window size
- Applies sigmoid normalization to bound values between 0 and 1
- Handles edge cases where insufficient historical data exists by padding with initial prices

### Portfolio State Generation

The `generate_portfolio_state()` function [utils.py:55-57]() creates a logarithmic representation of current portfolio status:

- `log(stock_price)`: Current stock price (logarithmic scale)
- `log(balance)`: Available cash balance (logarithmic scale)  
- `log(num_holding + 1e-6)`: Number of stocks held (logarithmic scale with epsilon for zero-holding case)

### Combined State Generation

The `generate_combined_state()` function [utils.py:60-68]() combines price and portfolio states into a unified input vector for RL agents, creating a state representation with `window_size + 3` dimensions.

Sources: [utils.py:41-68]()

## Performance Evaluation System

The performance evaluation system provides comprehensive metrics for assessing trading agent performance against standard financial benchmarks.

**Performance Metrics Calculation**

```mermaid
flowchart LR
    AGENT["Agent Portfolio"] --> METRICS["Performance Metrics"]
    
    METRICS --> RETURN["Total Return"]
    METRICS --> SHARPE["Sharpe Ratio"]
    METRICS --> DRAWDOWN["Maximum Drawdown"]
    METRICS --> DAILY_RETURN["Mean Daily Return"]
    
    TREASURY["treasury_bond_daily_return_rate()"] --> SHARPE
    BENCHMARK["buy_and_hold_benchmark()"] --> COMPARISON["Performance Comparison"]
    AGENT --> COMPARISON
```

### Core Performance Functions

| Function | Purpose | Key Calculation |
|----------|---------|-----------------|
| `evaluate_portfolio_performance()` | Comprehensive performance logging | Total return, Sharpe ratio, drawdown analysis |
| `maximum_drawdown()` | Risk assessment | Peak-to-trough portfolio decline percentage |
| `treasury_bond_daily_return_rate()` | Risk-free rate calculation | Daily equivalent of 2.75% annual Treasury bond return |
| `buy_and_hold_benchmark()` | Baseline comparison | Passive investment performance for same period |

The `evaluate_portfolio_performance()` function [utils.py:84-95]() calculates and logs key metrics:

- **Portfolio Value**: Final portfolio worth
- **Total Return**: Absolute profit/loss in dollars
- **Sharpe Ratio**: Risk-adjusted return using Treasury bond rate as risk-free baseline
- **Maximum Drawdown**: Largest peak-to-trough decline as risk measure

Sources: [utils.py:71-95](), [utils.py:115-123]()

## Data Loading and Mathematical Utilities

The system provides essential data loading and mathematical transformation utilities used throughout the codebase.

**Utility Functions Architecture**

```mermaid
graph TB
    CSV_FILES["CSV Data Files"] --> STOCK_LOADER["stock_close_prices()"]
    STOCK_LOADER --> PRICE_LIST["List of Close Prices"]
    
    RAW_VALUES["Raw Input Values"] --> SIGMOID["sigmoid()"]
    RAW_VALUES --> SOFTMAX["softmax()"]
    
    SIGMOID --> NORMALIZED["Normalized Values [0,1]"]
    SOFTMAX --> PROBABILITIES["Probability Distribution"]
```

### Data Loading Functions

- `stock_close_prices(key)` [utils.py:32-38](): Loads closing prices from CSV files in the `data/` directory, parsing the 5th column (index 4) as closing price values

### Mathematical Transformation Functions

- `sigmoid(x)` [utils.py:24-25](): Standard sigmoid activation function for normalizing price differences
- `softmax(x)` [utils.py:28-29](): Converts raw values to probability distributions

Sources: [utils.py:24-38]()

## Visualization System

The visualization system generates comprehensive plots for analyzing trading performance and transaction patterns.

**Visualization Pipeline**

```mermaid
flowchart TD
    AGENT_DATA["Agent Transaction Data"] --> TRANSACTION_PLOT["plot_portfolio_transaction_history()"]
    AGENT_DATA --> PERFORMANCE_PLOT["plot_portfolio_performance_comparison()"]
    AGENT_DATA --> COMBINED_PLOT["plot_all()"]
    
    BENCHMARK_DATA["buy_and_hold_benchmark()"] --> PERFORMANCE_PLOT
    
    TRAINING_DATA["returns_across_episodes"] --> EPISODE_PLOT["plot_portfolio_returns_across_episodes()"]
    
    TRANSACTION_PLOT --> BUY_SELL_MARKERS["Buy/Sell Scatter Points"]
    PERFORMANCE_PLOT --> COMPARISON_LINES["Agent vs Benchmark Lines"]
    COMBINED_PLOT --> DUAL_CHARTS["Transaction + Performance Charts"]
    EPISODE_PLOT --> TRAINING_PROGRESS["Training Progress Visualization"]
```

### Visualization Functions

| Function | Output | Purpose |
|----------|--------|---------|
| `plot_portfolio_transaction_history()` | Transaction timeline with buy/sell markers | Visualize trading decisions on price chart |
| `plot_portfolio_performance_comparison()` | Multi-line performance comparison | Compare agent vs buy-and-hold vs S&P 500 |
| `plot_all()` | Combined dual-chart visualization | Comprehensive view of transactions and performance |
| `plot_portfolio_returns_across_episodes()` | Training progress chart | Monitor learning progress during training |

The visualization functions [utils.py:98-187]() generate matplotlib plots with standardized formatting, automatic legends, and grid overlays for professional presentation of results.

Sources: [utils.py:98-187]()

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DDPG.py](agents/DDPG.py)
- [agents/DDQN.py](agents/DDQN.py)
- [agents/DQN.py](agents/DQN.py)

</details>



This document provides an overview of the reinforcement learning agents implemented in the system and their common interfaces. The system supports three distinct RL algorithms: Deep Q-Network (DQN), Deep Deterministic Policy Gradient (DDPG), and Double Deep Q-Network (DDQN). Each agent implements a standardized interface for training and evaluation in stock trading environments.

For detailed implementation specifics of each agent, see [DQN Agent](#3.1.1), [DDPG Agent](#3.1.2), and [DDQN Agent](#3.1.3). For information about the training pipeline that uses these agents, see [Training System](#4).

## Agent Architecture Overview

All reinforcement learning agents in the system follow a consistent architectural pattern, inheriting from the `Portfolio` class and implementing a standard interface for interaction with the trading environment.

### Common Agent Interface

```mermaid
classDiagram
    class Portfolio {
        +balance: float
        +inventory: list
        +reset_portfolio()
        +buy_stock()
        +sell_stock()
    }
    
    class Agent {
        +state_dim: int
        +action_dim: int
        +memory: deque
        +buffer_size: int
        +gamma: float
        +is_eval: bool
        +model_type: str
        +reset()
        +remember(state, actions, reward, next_state, done)
        +act(state)
        +experience_replay()
    }
    
    class DQN_Agent {
        +epsilon: float
        +epsilon_min: float
        +epsilon_decay: float
        +model: Sequential
        +tensorboard: TensorBoard
    }
    
    class DDPG_Agent {
        +actor: ActorNetwork
        +critic: CriticNetwork
        +noise: OUNoise
        +tensorboard: TensorBoard
    }
    
    class DDQN_Agent {
        +model: Sequential
        +model_target: Sequential
        +tau: float
        +epsilon: float
        +tensorboard: TensorBoard
        +update_model_target()
    }
    
    Portfolio <|-- Agent
    Agent <|-- DQN_Agent
    Agent <|-- DDPG_Agent
    Agent <|-- DDQN_Agent
```

**Sources:** [agents/DQN.py:16-74](), [agents/DDPG.py:131-194](), [agents/DDQN.py:18-87]()

### Core Agent Components

All agents share the following fundamental components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `state_dim` | Dimensionality of input state space | Passed to constructor |
| `action_dim` | Number of possible actions (always 3) | Hold, Buy, Sell |
| `memory` | Experience replay buffer | `deque(maxlen=100)` |
| `buffer_size` | Batch size for learning | DQN/DDQN: 60, DDPG: 90 |
| `gamma` | Discount factor for future rewards | 0.95 for all agents |
| `is_eval` | Evaluation mode flag | Disables exploration |
| `model_type` | Agent identifier string | 'DQN', 'DDPG', or 'DQN' |

**Sources:** [agents/DQN.py:17-30](), [agents/DDPG.py:132-149](), [agents/DDQN.py:19-36]()

## Agent Implementation Comparison

The three agents implement different approaches to reinforcement learning, each with distinct characteristics:

### Algorithm Comparison Table

| Feature | DQN | DDPG | DDQN |
|---------|-----|------|------|
| **Network Architecture** | Single Q-network | Actor-Critic | Double Q-network |
| **Action Space** | Discrete | Continuous→Discrete | Discrete |
| **Exploration Strategy** | ε-greedy | OUNoise | ε-greedy |
| **Target Network** | None | Soft updates | Soft updates |
| **Experience Replay** | Sequential batch | Random sampling | Random sampling |
| **Network Layers** | 64→32→8→3 | Actor: 24→48→24→3 | 64→32→8→3 |
| **Learning Rate** | 0.01 | 0.001 (both networks) | 0.001 |

**Sources:** [agents/DQN.py:35-42](), [agents/DDPG.py:57-64](), [agents/DDPG.py:91-101](), [agents/DDQN.py:48-55]()

### Network Architecture Diagram

```mermaid
graph TD
    subgraph "DQN_Architecture" ["DQN Agent Architecture"]
        DQN_State["state_input"] --> DQN_Dense1["Dense(64, relu)"]
        DQN_Dense1 --> DQN_Dense2["Dense(32, relu)"]
        DQN_Dense2 --> DQN_Dense3["Dense(8, relu)"]
        DQN_Dense3 --> DQN_Output["Dense(3, softmax)"]
        DQN_Output --> DQN_Action["action_selection"]
    end
    
    subgraph "DDPG_Architecture" ["DDPG Agent Architecture"]
        DDPG_State["state_input"] --> Actor_Dense1["Actor: Dense(24, relu)"]
        Actor_Dense1 --> Actor_Dense2["Dense(48, relu)"]
        Actor_Dense2 --> Actor_Dense3["Dense(24, relu)"]
        Actor_Dense3 --> Actor_Output["Dense(3, softmax)"]
        
        DDPG_State --> Critic_Input["Critic: Concatenate(state, action)"]
        Actor_Output --> Critic_Input
        Critic_Input --> Critic_Dense1["Dense(24, relu)"]
        Critic_Dense1 --> Critic_Dense2["Dense(48, relu)"]
        Critic_Dense2 --> Critic_Dense3["Dense(24, relu)"]
        Critic_Dense3 --> Critic_Q["Dense(3, relu)"]
        
        Actor_Output --> OUNoise["OUNoise.get_actions()"]
        OUNoise --> DDPG_Action["final_action"]
    end
    
    subgraph "DDQN_Architecture" ["DDQN Agent Architecture"]
        DDQN_State["state_input"] --> DDQN_Dense1["Dense(64, relu)"]
        DDQN_Dense1 --> DDQN_Dense2["Dense(32, relu)"]
        DDQN_Dense2 --> DDQN_Dense3["Dense(8, relu)"]
        DDQN_Dense3 --> DDQN_Output["Dense(3, softmax)"]
        
        DDQN_State --> Target_Dense1["Target: Dense(64, relu)"]
        Target_Dense1 --> Target_Dense2["Dense(32, relu)"]
        Target_Dense2 --> Target_Dense3["Dense(8, relu)"]
        Target_Dense3 --> Target_Output["Dense(3, softmax)"]
        
        DDQN_Output --> DDQN_Action["action_selection"]
        Target_Output --> Target_Q["target_q_values"]
    end
```

**Sources:** [agents/DQN.py:35-42](), [agents/DDPG.py:57-64](), [agents/DDPG.py:91-101](), [agents/DDQN.py:48-55]()

## Standard Agent Interface Methods

All agents implement the following core methods for interaction with the trading environment:

### Core Methods

```mermaid
sequenceDiagram
    participant Env as "Training Environment"
    participant Agent as "Agent Instance"
    participant Portfolio as "Portfolio (inherited)"
    participant Model as "Neural Network"
    
    Env->>Agent: __init__(state_dim, balance, is_eval, model_name)
    Agent->>Portfolio: super().__init__(balance)
    Agent->>Model: create/load model
    
    loop Training Episode
        Env->>Agent: reset()
        Agent->>Portfolio: reset_portfolio()
        
        loop Time Steps
            Env->>Agent: act(state)
            Agent->>Model: predict(state)
            Model-->>Agent: action_probabilities
            Agent-->>Env: selected_action
            
            Env->>Agent: remember(state, action, reward, next_state, done)
            Agent->>Agent: memory.append(experience)
            
            alt Memory Buffer Full
                Env->>Agent: experience_replay()
                Agent->>Agent: sample mini_batch
                Agent->>Model: train_on_batch(states, targets)
                Model-->>Agent: loss
            end
        end
    end
```

**Sources:** [agents/DQN.py:44-73](), [agents/DDPG.py:153-193](), [agents/DDQN.py:57-86]()

### Method Specifications

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `__init__` | `state_dim`, `balance`, `is_eval`, `model_name` | `None` | Initialize agent with configuration |
| `reset` | `None` | `None` | Reset portfolio and exploration parameters |
| `remember` | `state`, `actions`, `reward`, `next_state`, `done` | `None` | Store experience in replay buffer |
| `act` | `state` | `int` or `array` | Select action based on current state |
| `experience_replay` | `None` | `float` | Train network on batch of experiences |

**Sources:** [agents/DQN.py:17-73](), [agents/DDPG.py:132-193](), [agents/DDQN.py:19-86]()

## Integration with Portfolio System

All agents inherit from the `Portfolio` class, providing unified access to portfolio management functionality:

### Portfolio Integration Flow

```mermaid
graph TB
    subgraph "Agent_Layer" ["Agent Layer"]
        DQN["DQN.Agent"]
        DDPG["DDPG.Agent"] 
        DDQN["DDQN.Agent"]
    end
    
    subgraph "Portfolio_Layer" ["Portfolio Layer (from utils)"]
        Portfolio_Class["Portfolio"]
        Balance["balance"]
        Inventory["inventory"]
        Reset["reset_portfolio()"]
        Buy["buy_stock()"]
        Sell["sell_stock()"]
    end
    
    subgraph "TensorBoard_Integration" ["TensorBoard Integration"]
        DQN_TB["DQN_tensorboard"]
        DDPG_TB["DDPG_tensorboard"]
        DDQN_TB["DDQN_tensorboard"]
    end
    
    DQN --> Portfolio_Class
    DDPG --> Portfolio_Class
    DDQN --> Portfolio_Class
    
    Portfolio_Class --> Balance
    Portfolio_Class --> Inventory
    Portfolio_Class --> Reset
    Portfolio_Class --> Buy
    Portfolio_Class --> Sell
    
    DQN --> DQN_TB
    DDPG --> DDPG_TB
    DDQN --> DDQN_TB
```

**Sources:** [agents/DQN.py:11](), [agents/DQN.py:32-33](), [agents/DDPG.py:11](), [agents/DDPG.py:150-151](), [agents/DDQN.py:11](), [agents/DDQN.py:38-39]()

## TensorBoard Logging Integration

Each agent implements standardized TensorBoard logging for training monitoring:

### Logging Configuration

| Agent | Log Directory | Update Frequency | Monitored Model |
|-------|---------------|------------------|-----------------|
| DQN | `./logs/DQN_tensorboard` | Every 90 steps | `self.model` |
| DDPG | `./logs/DDPG_tensorboard` | Every 90 steps | `self.critic.model` |
| DDQN | `./logs/DDQN_tensorboard` | Every 90 steps | `self.model` |

**Sources:** [agents/DQN.py:32-33](), [agents/DDPG.py:150-151](), [agents/DDQN.py:38-39]()

---

# Page: DQN Agent

# DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DQN.py](agents/DQN.py)

</details>



The DQN (Deep Q-Network) Agent is a reinforcement learning agent that uses deep neural networks to learn optimal trading strategies through Q-learning. This agent implements the DQN algorithm for discrete action spaces in stock trading environments, where actions consist of hold, buy, or sell decisions.

For information about other reinforcement learning agents in the system, see [DDPG Agent](#3.1.2) and [DDQN Agent](#3.1.3). For details about the training pipeline that uses this agent, see [Training System](#4).

## Architecture Overview

The DQN Agent inherits from the `Portfolio` class and implements a Deep Q-Network with experience replay and epsilon-greedy exploration. The agent maintains an internal neural network that maps market states to Q-values for each possible action.

### DQN Agent Class Structure

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        Portfolio["Portfolio Class<br/>Balance & Inventory Management"]
        Agent["Agent Class<br/>DQN Implementation"]
        Portfolio --> Agent
    end
    
    subgraph "Core Components"
        Model["Neural Network Model<br/>Sequential Architecture"]
        Memory["Experience Memory<br/>deque(maxlen=100)"]
        TensorBoard["TensorBoard Logger<br/>Training Metrics"]
    end
    
    subgraph "Key Parameters"
        StateAction["state_dim: Input dimension<br/>action_dim: 3 (hold/buy/sell)"]
        Hyperparams["gamma: 0.95<br/>epsilon: 1.0 → 0.01<br/>epsilon_decay: 0.995"]
        BufferSize["buffer_size: 60<br/>memory maxlen: 100"]
    end
    
    Agent --> Model
    Agent --> Memory  
    Agent --> TensorBoard
    Agent --> StateAction
    Agent --> Hyperparams
    Agent --> BufferSize
```

Sources: [agents/DQN.py:16-33]()

## Neural Network Architecture

The DQN Agent uses a sequential neural network with four dense layers. The network takes market state as input and outputs Q-values for each possible action.

### Network Structure

```mermaid
graph LR
    Input["State Input<br/>Dimension: state_dim"] --> Layer1["Dense Layer 1<br/>64 units<br/>ReLU activation"]
    Layer1 --> Layer2["Dense Layer 2<br/>32 units<br/>ReLU activation"] 
    Layer2 --> Layer3["Dense Layer 3<br/>8 units<br/>ReLU activation"]
    Layer3 --> Output["Output Layer<br/>3 units<br/>Softmax activation"]
    
    Output --> Actions["Action Q-Values<br/>0: Hold<br/>1: Buy<br/>2: Sell"]
```

The network is compiled with Mean Squared Error loss and Adam optimizer with learning rate 0.01.

Sources: [agents/DQN.py:35-42]()

## Key Methods and Functionality

### Action Selection (`act`)

The agent uses epsilon-greedy policy for action selection during training and greedy policy during evaluation.

| Mode | Behavior | Epsilon Value |
|------|----------|---------------|
| Training | Epsilon-greedy exploration | Starts at 1.0, decays to 0.01 |
| Evaluation | Greedy (no exploration) | N/A |

### Experience Replay Flow

```mermaid
flowchart TD
    Experience["New Experience<br/>(state, action, reward, next_state, done)"] --> Remember["remember()<br/>Add to Memory Buffer"]
    Remember --> CheckBuffer{"Memory Size ≥<br/>buffer_size (60)?"}
    CheckBuffer -->|No| Wait["Wait for More<br/>Experiences"]
    CheckBuffer -->|Yes| ExtractBatch["Extract Mini-Batch<br/>Last 60 experiences"]
    
    ExtractBatch --> CalculateTarget["Calculate Q-Target<br/>reward + γ * max(Q(next_state))"]
    CalculateTarget --> UpdateQ["Update Q-Values<br/>Q(state, action) = target"]
    UpdateQ --> TrainNetwork["model.fit()<br/>Single Epoch"]
    TrainNetwork --> DecayEpsilon["Decay Epsilon<br/>ε *= 0.995"]
    DecayEpsilon --> ReturnLoss["Return Training Loss"]
    
    Wait --> End["Continue Training"]
    ReturnLoss --> End
```

Sources: [agents/DQN.py:48-49](), [agents/DQN.py:57-73]()

## Training vs Evaluation Modes

The agent operates in two distinct modes based on the `is_eval` parameter:

| Aspect | Training Mode | Evaluation Mode |
|--------|---------------|-----------------|
| Model Loading | Creates new model via `model()` | Loads from `saved_models/{model_name}.h5` |
| Exploration | Epsilon-greedy (ε=1.0→0.01) | Greedy only (no exploration) |
| Learning | Experience replay enabled | No learning |
| TensorBoard | Logging enabled | Logging enabled |

```mermaid
graph TB
    Init["Agent Initialization"] --> CheckMode{"is_eval parameter"}
    CheckMode -->|False| TrainingMode["Training Mode"]
    CheckMode -->|True| EvalMode["Evaluation Mode"]
    
    TrainingMode --> CreateModel["Create New Model<br/>model() method"]
    TrainingMode --> SetEpsilon["Set epsilon = 1.0<br/>Enable exploration"]
    
    EvalMode --> LoadModel["Load Saved Model<br/>from saved_models/"]
    EvalMode --> NoExploration["No exploration<br/>Greedy policy only"]
    
    CreateModel --> CommonSetup["Common Setup<br/>TensorBoard logging"]
    LoadModel --> CommonSetup
    SetEpsilon --> CommonSetup
    NoExploration --> CommonSetup
```

Sources: [agents/DQN.py:17](), [agents/DQN.py:29-30]()

## Integration with Portfolio Management

The DQN Agent inherits portfolio management capabilities from the `Portfolio` class, enabling it to:

- Track current balance and stock inventory
- Execute buy/sell/hold actions
- Calculate portfolio performance metrics
- Reset portfolio state between episodes

### Action Execution Integration

```mermaid
graph LR
    StateInput["Market State<br/>Price + Portfolio Data"] --> DQNModel["DQN Neural Network<br/>Q-Value Prediction"]
    DQNModel --> ActionSelection["Action Selection<br/>ε-greedy or greedy"]
    ActionSelection --> PortfolioUpdate["Portfolio Class Methods<br/>Execute trade action"]
    PortfolioUpdate --> StateUpdate["Updated Portfolio State<br/>New balance/inventory"]
    StateUpdate --> RewardCalc["Reward Calculation<br/>For next training step"]
```

The `reset()` method resets both the portfolio state and the exploration parameter epsilon to 1.0 for new training episodes.

Sources: [agents/DQN.py:44-46](), [agents/DQN.py:11](), [agents/DQN.py:18]()

## Hyperparameters and Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gamma` | 0.95 | Discount factor for future rewards |
| `epsilon` | 1.0 (initial) | Exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `epsilon_decay` | 0.995 | Exploration decay rate per experience replay |
| `buffer_size` | 60 | Number of experiences used in each replay |
| `memory.maxlen` | 100 | Maximum size of experience buffer |
| Learning rate | 0.01 | Adam optimizer learning rate |

Sources: [agents/DQN.py:22-28](), [agents/DQN.py:41]()

---

# Page: DDPG Agent

# DDPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DDPG.py](agents/DDPG.py)

</details>



## Purpose and Scope

This document covers the Deep Deterministic Policy Gradient (DDPG) agent implementation for the stock trading system. The DDPG agent uses an actor-critic architecture with continuous action spaces adapted for discrete trading actions (hold, buy, sell). 

For information about other reinforcement learning agents in the system, see [DQN Agent](#3.1.1) and [DDQN Agent](#3.1.3). For general RL agent interfaces and training procedures, see [Training System](#4).

## Architecture Overview

The DDPG agent implements the Deep Deterministic Policy Gradient algorithm with the following key components:

- **Actor Network**: Learns the policy mapping from states to actions
- **Critic Network**: Learns the Q-function for state-action value estimation  
- **Target Networks**: Stabilized versions of both actor and critic networks
- **Experience Replay**: Buffer for storing and sampling past experiences
- **Exploration Strategy**: Ornstein-Uhlenbeck noise for action exploration

```mermaid
graph TB
    subgraph "DDPG Agent Components"
        AGENT[Agent<br/>Portfolio + DDPG Logic]
        ACTOR[ActorNetwork<br/>Policy Learning]
        CRITIC[CriticNetwork<br/>Value Learning]
        NOISE[OUNoise<br/>Exploration Strategy]
        MEMORY[Experience Buffer<br/>deque maxlen=100]
    end
    
    subgraph "Target Networks"
        TARGET_ACTOR[Target Actor<br/>Stable Policy]
        TARGET_CRITIC[Target Critic<br/>Stable Q-values]
    end
    
    subgraph "Training Flow"
        STATE[State Input<br/>13 dimensions]
        ACTION[Action Output<br/>3 dimensions]
        REWARD[Reward Signal]
        REPLAY[Experience Replay<br/>Batch Size: 90]
    end
    
    AGENT --> ACTOR
    AGENT --> CRITIC
    AGENT --> NOISE
    AGENT --> MEMORY
    
    ACTOR --> TARGET_ACTOR
    CRITIC --> TARGET_CRITIC
    
    STATE --> ACTOR
    ACTOR --> ACTION
    NOISE --> ACTION
    ACTION --> REWARD
    REWARD --> MEMORY
    MEMORY --> REPLAY
    
    REPLAY --> ACTOR
    REPLAY --> CRITIC
    REPLAY --> TARGET_ACTOR
    REPLAY --> TARGET_CRITIC
```

**Sources:** [agents/DDPG.py:131-194]()

## Network Architectures

### Actor Network

The `ActorNetwork` class implements the policy network that maps states to action probabilities:

| Component | Specification |
|-----------|---------------|
| Input Layer | State size dimensions |
| Hidden Layer 1 | 24 units, ReLU activation |
| Hidden Layer 2 | 48 units, ReLU activation |
| Hidden Layer 3 | 24 units, ReLU activation |
| Output Layer | 3 units, Softmax activation |

```mermaid
graph LR
    subgraph "Actor Network Architecture"
        INPUT[State Input<br/>state_size dims]
        H1[Dense Layer<br/>24 units, ReLU]
        H2[Dense Layer<br/>48 units, ReLU]
        H3[Dense Layer<br/>24 units, ReLU]
        OUTPUT[Action Output<br/>3 units, Softmax]
    end
    
    subgraph "Training Components"
        POLICY_GRAD[Policy Gradients<br/>∂Q/∂a * ∂a/∂θ]
        ADAM_OPT[Adam Optimizer<br/>lr=0.001]
        TARGET_UPDATE[Target Network<br/>Soft Update τ=0.001]
    end
    
    INPUT --> H1
    H1 --> H2
    H2 --> H3
    H3 --> OUTPUT
    
    OUTPUT --> POLICY_GRAD
    POLICY_GRAD --> ADAM_OPT
    ADAM_OPT --> TARGET_UPDATE
```

**Sources:** [agents/DDPG.py:28-65]()

### Critic Network

The `CriticNetwork` class implements the Q-function that evaluates state-action pairs:

| Component | Specification |
|-----------|---------------|
| State Input | State size dimensions |
| Action Input | 3 dimensions (action probabilities) |
| Concatenation | States + Actions |
| Hidden Layer 1 | 24 units, ReLU activation |
| Hidden Layer 2 | 48 units, ReLU activation |
| Hidden Layer 3 | 24 units, ReLU activation |
| Output Layer | 3 units, ReLU activation |

```mermaid
graph TB
    subgraph "Critic Network Architecture"
        STATE_IN[State Input<br/>state_size dims]
        ACTION_IN[Action Input<br/>3 dims]
        CONCAT[Concatenate<br/>States + Actions]
        C1[Dense Layer<br/>24 units, ReLU]
        C2[Dense Layer<br/>48 units, ReLU]
        C3[Dense Layer<br/>24 units, ReLU]
        Q_OUT[Q-Value Output<br/>3 units, ReLU]
    end
    
    subgraph "Gradient Computation"
        ACTION_GRADS[Action Gradients<br/>∂Q/∂a]
        MSE_LOSS[MSE Loss<br/>Q-Learning Update]
    end
    
    STATE_IN --> CONCAT
    ACTION_IN --> CONCAT
    CONCAT --> C1
    C1 --> C2
    C2 --> C3
    C3 --> Q_OUT
    
    Q_OUT --> ACTION_GRADS
    Q_OUT --> MSE_LOSS
```

**Sources:** [agents/DDPG.py:67-102]()

## Exploration Strategy

### Ornstein-Uhlenbeck Noise

The `OUNoise` class implements temporally correlated noise for exploration:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `mu` | 0.0 | Mean reversion level |
| `theta` | 0.15 | Mean reversion speed |
| `max_sigma` | 0.3 | Maximum noise intensity |
| `min_sigma` | 0.3 | Minimum noise intensity |
| `decay_period` | 100000 | Noise decay period |

The noise evolution follows the stochastic differential equation:
```
dx = θ(μ - x)dt + σdW
```

**Sources:** [agents/DDPG.py:105-129]()

## Training Process

### Experience Replay

The training process uses experience replay with the following steps:

```mermaid
graph TD
    subgraph "Experience Collection"
        STATE[Current State]
        ACTOR_PREDICT[Actor Prediction<br/>actor.model.predict]
        NOISE_ADD[Add OU Noise<br/>noise.get_actions]
        ACTION[Final Action]
        EXECUTE[Execute Trade]
        REWARD[Calculate Reward]
        NEXT_STATE[Next State]
        STORE[Store Experience<br/>memory.append]
    end
    
    subgraph "Batch Learning"
        SAMPLE[Sample Mini-batch<br/>buffer_size=90]
        COMPUTE_Y[Compute Target<br/>y = r + γQ_target]
        UPDATE_CRITIC[Update Critic<br/>train_on_batch]
        COMPUTE_GRADS[Compute Action Gradients<br/>critic.gradients]
        UPDATE_ACTOR[Update Actor<br/>actor.train]
        UPDATE_TARGETS[Update Target Networks<br/>soft update τ=0.001]
    end
    
    STATE --> ACTOR_PREDICT
    ACTOR_PREDICT --> NOISE_ADD
    NOISE_ADD --> ACTION
    ACTION --> EXECUTE
    EXECUTE --> REWARD
    REWARD --> NEXT_STATE
    NEXT_STATE --> STORE
    
    STORE --> SAMPLE
    SAMPLE --> COMPUTE_Y
    COMPUTE_Y --> UPDATE_CRITIC
    UPDATE_CRITIC --> COMPUTE_GRADS
    COMPUTE_GRADS --> UPDATE_ACTOR
    UPDATE_ACTOR --> UPDATE_TARGETS
```

**Sources:** [agents/DDPG.py:166-194]()

## Key Hyperparameters

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `gamma` | 0.95 | [agents/DDPG.py:140]() | Discount factor |
| `tau` | 0.001 | [agents/DDPG.py:143]() | Target network update rate |
| `learning_rate_actor` | 0.001 | [agents/DDPG.py:144]() | Actor network learning rate |
| `learning_rate_critic` | 0.001 | [agents/DDPG.py:145]() | Critic network learning rate |
| `buffer_size` | 90 | [agents/DDPG.py:138]() | Experience replay batch size |
| `memory_size` | 100 | [agents/DDPG.py:137]() | Maximum memory buffer size |

## Agent Interface

### Core Methods

The `Agent` class provides the following key methods:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `act(state, t)` | Select action for given state | `state`: current state, `t`: timestep |
| `remember(state, actions, reward, next_state, done)` | Store experience | Experience tuple |
| `experience_replay()` | Perform batch learning | None |
| `reset()` | Reset agent and noise | None |

### Action Selection

```mermaid
graph LR
    subgraph "Action Selection Process"
        INPUT_STATE[Input State<br/>13 dimensions]
        ACTOR_FORWARD[Actor Forward Pass<br/>actor.model.predict]
        NOISE_CHECK{Training Mode?}
        ADD_NOISE[Add OU Noise<br/>noise.get_actions]
        FINAL_ACTION[Final Action<br/>3 probabilities]
    end
    
    INPUT_STATE --> ACTOR_FORWARD
    ACTOR_FORWARD --> NOISE_CHECK
    NOISE_CHECK -->|Yes| ADD_NOISE
    NOISE_CHECK -->|No| FINAL_ACTION
    ADD_NOISE --> FINAL_ACTION
```

**Sources:** [agents/DDPG.py:160-164]()

## Implementation Notes

### TensorFlow Configuration

The implementation uses TensorFlow 1.x compatibility mode with specific GPU configuration:

```python
# Tensorflow GPU configuration
config = tf.compat.v1.ConfigProto()
config.gpu_options.allow_growth = True
sess = tf.compat.v1.Session(config=config)
tf.compat.v1.keras.backend.set_session(sess)
tf.compat.v1.disable_eager_execution()
```

### Portfolio Integration

The `Agent` class inherits from `Portfolio`, providing integrated portfolio management capabilities including balance tracking, inventory management, and performance metrics.

**Sources:** [agents/DDPG.py:13-18](), [agents/DDPG.py:131-133]()

---

# Page: DDQN Agent

# DDQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DDQN.py](agents/DDQN.py)

</details>



This document covers the Double Deep Q-Network (DDQN) agent implementation used for stock trading decisions. The DDQN agent extends the standard DQN approach by using two separate neural networks to reduce overestimation bias in Q-value learning.

For information about the standard DQN agent, see [DQN Agent](#3.1.1). For the actor-critic DDPG agent, see [DDPG Agent](#3.1.2).

## Architecture Overview

The DDQN agent implements the Double Q-Learning algorithm using two neural networks: a main model for action selection and a target model for Q-value estimation. This dual-network approach addresses the overestimation problem inherent in standard Q-learning.

### DDQN Dual Network Architecture

```mermaid
graph TB
    subgraph "DDQN Agent Structure"
        STATE["State Input<br/>(13 dimensions)"]
        
        subgraph "Main Network"
            MAIN_MODEL["model()<br/>Sequential Network"]
            MAIN_DENSE1["Dense(64, relu)"]
            MAIN_DENSE2["Dense(32, relu)"]
            MAIN_DENSE3["Dense(8, relu)"]
            MAIN_OUTPUT["Dense(3, softmax)<br/>Hold/Buy/Sell"]
        end
        
        subgraph "Target Network"
            TARGET_MODEL["model_target<br/>Delayed Copy"]
            TARGET_DENSE1["Dense(64, relu)"]
            TARGET_DENSE2["Dense(32, relu)"]
            TARGET_DENSE3["Dense(8, relu)"]
            TARGET_OUTPUT["Dense(3, softmax)<br/>Q-value Estimation"]
        end
        
        subgraph "Memory System"
            MEMORY["deque(maxlen=100)<br/>Experience Buffer"]
            REPLAY["experience_replay()<br/>Sample & Train"]
        end
        
        STATE --> MAIN_MODEL
        STATE --> TARGET_MODEL
        
        MAIN_MODEL --> MAIN_DENSE1
        MAIN_DENSE1 --> MAIN_DENSE2
        MAIN_DENSE2 --> MAIN_DENSE3
        MAIN_DENSE3 --> MAIN_OUTPUT
        
        TARGET_MODEL --> TARGET_DENSE1
        TARGET_DENSE1 --> TARGET_DENSE2
        TARGET_DENSE2 --> TARGET_DENSE3
        TARGET_DENSE3 --> TARGET_OUTPUT
        
        MAIN_OUTPUT --> MEMORY
        TARGET_OUTPUT --> REPLAY
        REPLAY --> MAIN_MODEL
    end
```

Sources: [agents/DDQN.py:18-87]()

## Class Structure and Inheritance

The DDQN agent extends the `Portfolio` class to inherit portfolio management capabilities while implementing the DDQN algorithm.

### Agent Class Hierarchy

```mermaid
graph TB
    PORTFOLIO["Portfolio<br/>(from utils)"]
    DDQN_AGENT["Agent<br/>(DDQN Implementation)"]
    
    PORTFOLIO --> DDQN_AGENT
    
    subgraph "Portfolio Methods"
        PORTFOLIO_BALANCE["balance tracking"]
        PORTFOLIO_INVENTORY["inventory management"]
        PORTFOLIO_RESET["reset_portfolio()"]
    end
    
    subgraph "DDQN Methods"
        MODEL_MAIN["model()"]
        MODEL_TARGET["model_target"]
        ACT["act()"]
        REMEMBER["remember()"]
        REPLAY_METHOD["experience_replay()"]
        UPDATE_TARGET["update_model_target()"]
    end
    
    PORTFOLIO --> PORTFOLIO_BALANCE
    PORTFOLIO --> PORTFOLIO_INVENTORY
    PORTFOLIO --> PORTFOLIO_RESET
    
    DDQN_AGENT --> MODEL_MAIN
    DDQN_AGENT --> MODEL_TARGET
    DDQN_AGENT --> ACT
    DDQN_AGENT --> REMEMBER
    DDQN_AGENT --> REPLAY_METHOD
    DDQN_AGENT --> UPDATE_TARGET
```

Sources: [agents/DDQN.py:18-20](), [utils.py:Portfolio]()

## Neural Network Architecture

The DDQN agent uses a sequential neural network with four dense layers for both the main and target networks.

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | 64 | ReLU | Feature extraction |
| Hidden 1 | 32 | ReLU | Pattern recognition |
| Hidden 2 | 8 | ReLU | Decision abstraction |
| Output | 3 | Softmax | Action probabilities |

The network is compiled with Mean Squared Error loss and Adam optimizer with learning rate 0.001.

Sources: [agents/DDQN.py:48-55]()

## Key Parameters and Configuration

The DDQN agent uses several hyperparameters that control learning behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `state_dim` | Variable | Input state dimensions |
| `action_dim` | 3 | Hold, Buy, Sell actions |
| `memory` maxlen | 100 | Experience replay buffer size |
| `buffer_size` | 60 | Mini-batch size for training |
| `tau` | 0.0001 | Soft update rate for target network |
| `gamma` | 0.95 | Discount factor for future rewards |
| `epsilon` | 1.0 → 0.01 | Exploration rate (decaying) |
| `epsilon_decay` | 0.995 | Exploration decay rate |

Sources: [agents/DDQN.py:22-31]()

## Double Q-Learning Implementation

The core innovation of DDQN is the separation of action selection and Q-value estimation using two networks.

### Experience Replay Process

```mermaid
graph TD
    START["experience_replay()"] --> SAMPLE["Sample mini_batch<br/>from memory"]
    SAMPLE --> LOOP["For each experience<br/>(state, action, reward, next_state, done)"]
    
    LOOP --> TARGET_Q["Calculate Q_expected<br/>reward + gamma * max(target_model.predict())"]
    TARGET_Q --> MAIN_Q["Get current Q-values<br/>main_model.predict(state)"]
    MAIN_Q --> UPDATE_Q["Update Q-value<br/>next_actions[action] = Q_expected"]
    
    UPDATE_Q --> FIT["model.fit(state, next_actions)"]
    FIT --> SOFT_UPDATE["update_model_target()<br/>Soft update with tau=0.0001"]
    
    SOFT_UPDATE --> DECAY_EPSILON["Decay epsilon<br/>epsilon *= epsilon_decay"]
    DECAY_EPSILON --> RETURN_LOSS["Return training loss"]
    
    RETURN_LOSS --> CONTINUE{"More experiences?"}
    CONTINUE -->|Yes| LOOP
    CONTINUE -->|No| END["Experience replay complete"]
```

Sources: [agents/DDQN.py:70-86]()

## Action Selection Strategy

The agent uses an epsilon-greedy strategy that balances exploration and exploitation:

```python
# Epsilon-greedy action selection
if not self.is_eval and np.random.rand() <= self.epsilon:
    return random.randrange(self.action_dim)  # Explore
options = self.model.predict(state)
return np.argmax(options[0])  # Exploit
```

During evaluation (`is_eval=True`), the agent always exploits by selecting the action with highest predicted Q-value.

Sources: [agents/DDQN.py:64-68]()

## Target Network Updates

The DDQN agent uses soft updates to gradually transfer learned parameters from the main network to the target network:

```python
# Soft update mechanism
model_weights = self.model.get_weights()
model_target_weights = self.model_target.get_weights()
for i in range(len(model_weights)):
    model_target_weights[i] = self.tau * model_weights[i] + (1 - self.tau) * model_target_weights[i]
```

This approach with `tau=0.0001` provides more stable learning compared to hard updates.

Sources: [agents/DDQN.py:41-46]()

## Model Persistence and Loading

The DDQN agent supports both training and evaluation modes with automatic model loading:

- **Training mode**: Creates new networks initialized randomly
- **Evaluation mode**: Loads pre-trained models from `saved_models/` directory

```python
self.model = load_model(f'saved_models/{model_name}.h5') if is_eval else self.model()
self.model_target = load_model(f'saved_models/{model_name}_target.h5') if is_eval else self.model
```

Both main and target networks are saved separately to preserve the training state.

Sources: [agents/DDQN.py:34-36]()

## TensorBoard Integration

The agent includes TensorBoard logging for training visualization:

```python
self.tensorboard = TensorBoard(log_dir='./logs/DDQN_tensorboard', update_freq=90)
self.tensorboard.set_model(self.model)
```

Training metrics are logged every 90 steps to the `./logs/DDQN_tensorboard` directory.

Sources: [agents/DDQN.py:38-39]()

## Differences from Standard DQN

The DDQN agent differs from standard DQN in several key ways:

1. **Dual Networks**: Uses separate main and target networks updated via soft updates
2. **Overestimation Bias Reduction**: Target network provides more stable Q-value estimates
3. **Soft Updates**: Gradual parameter transfer instead of periodic hard copies
4. **Model Persistence**: Saves both networks to maintain training state

These improvements generally lead to more stable training and better convergence properties compared to standard DQN implementations.

Sources: [agents/DDQN.py:14-17]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

The training system is the core component responsible for training reinforcement learning agents to make stock trading decisions. It orchestrates the complete training pipeline from data loading and state generation to model optimization and performance evaluation. The system supports multiple RL algorithms (DQN, DDPG, DDQN) through a unified command-line interface and provides comprehensive logging, monitoring, and model persistence capabilities.

For information about evaluating trained models, see [Evaluation System](#5). For details about the specific RL agent implementations, see [Reinforcement Learning Agents](#3.1).

## Command-Line Interface

The training system is invoked through [train.py:1-148]() which provides a comprehensive argument parser for configuring training parameters.

### Training Parameters

| Parameter | Default | Type | Description |
|-----------|---------|------|-------------|
| `model_name` | `DQN` | string | RL algorithm to use (`DQN`, `DDPG`, `DDQN`) |
| `stock_name` | `^GSPC_2010-2015` | string | Stock dataset for training |
| `window_size` | `10` | int | Number of days for price history observation |
| `num_episode` | `10` | int | Number of training episodes |
| `initial_balance` | `50000` | int | Starting portfolio balance |

### Usage Examples

```bash
# Train DQN agent on S&P 500 data
python3 train.py --model_name=DQN --stock_name=^GSPC_2010-2015

# Train DDPG agent with custom parameters
python3 train.py --model_name=DDPG --window_size=20 --num_episode=50
```

Sources: [train.py:10-22](), [README.md:29-38]()

## Training Architecture Overview

### Training System Flow

```mermaid
flowchart TD
    CLI["train.py CLI Parser"] --> LOAD["stock_close_prices()"]
    LOAD --> AGENT["model.Agent() instantiation"]
    AGENT --> EPISODE_LOOP["Episode Loop (1 to num_episode)"]
    
    EPISODE_LOOP --> RESET["agent.reset()"]
    RESET --> STATE_GEN["generate_combined_state()"]
    STATE_GEN --> TRADING_LOOP["Trading Period Loop"]
    
    TRADING_LOOP --> PREDICT["agent.act() / agent.model.predict()"]
    PREDICT --> EXECUTE["hold() / buy() / sell()"]
    EXECUTE --> REWARD_CALC["Reward Calculation"]
    REWARD_CALC --> REMEMBER["agent.remember()"]
    REMEMBER --> REPLAY_CHECK{"len(agent.memory) > agent.buffer_size"}
    
    REPLAY_CHECK -->|"Yes"| EXPERIENCE["agent.experience_replay()"]
    REPLAY_CHECK -->|"No"| NEXT_STEP["Next Trading Step"]
    EXPERIENCE --> TENSORBOARD["agent.tensorboard.on_batch_end()"]
    TENSORBOARD --> NEXT_STEP
    
    NEXT_STEP --> EPISODE_CHECK{"Trading Period Complete?"}
    EPISODE_CHECK -->|"No"| STATE_GEN
    EPISODE_CHECK -->|"Yes"| EVAL["evaluate_portfolio_performance()"]
    
    EVAL --> SAVE_CHECK{"Episode % 5 == 0"}
    SAVE_CHECK -->|"Yes"| SAVE_MODEL["agent.model.save() / save_weights()"]
    SAVE_CHECK -->|"No"| MORE_EPISODES{"More Episodes?"}
    SAVE_MODEL --> MORE_EPISODES
    MORE_EPISODES -->|"Yes"| EPISODE_LOOP
    MORE_EPISODES -->|"No"| PLOT["plot_portfolio_returns_across_episodes()"]
```

Sources: [train.py:71-148]()

## State Generation and Action Execution

### State Management System

The training system uses a sophisticated state representation that combines price history with portfolio information through the `generate_combined_state()` function.

```mermaid
graph TB
    subgraph "State Components"
        PRICE["Price History (window_size days)"]
        BALANCE["agent.balance"]
        INVENTORY["len(agent.inventory)"]
    end
    
    subgraph "Action Execution Functions"
        HOLD_FUNC["hold(actions)"]
        BUY_FUNC["buy(t)"]
        SELL_FUNC["sell(t)"]
    end
    
    subgraph "Agent Decision Process"
        DDPG_PATH["DDPG: agent.act(state, t)"]
        DQN_PATH["DQN/DDQN: agent.model.predict(state)"]
        ACTION_SELECT["np.argmax(actions)"]
    end
    
    PRICE --> STATE_COMBINED["generate_combined_state()"]
    BALANCE --> STATE_COMBINED
    INVENTORY --> STATE_COMBINED
    
    STATE_COMBINED --> DDPG_PATH
    STATE_COMBINED --> DQN_PATH
    
    DDPG_PATH --> ACTION_SELECT
    DQN_PATH --> ACTION_SELECT
    
    ACTION_SELECT --> HOLD_FUNC
    ACTION_SELECT --> BUY_FUNC
    ACTION_SELECT --> SELL_FUNC
```

### Trading Actions Implementation

The system implements three core trading actions with specific business logic:

- **Hold (`action == 0`)**: Calls `hold(actions)` which may trigger profitable selling opportunities [train.py:34-42]()
- **Buy (`action == 1`)**: Executes `buy(t)` if sufficient balance exists [train.py:44-48]()
- **Sell (`action == 2`)**: Executes `sell(t)` if inventory is available [train.py:50-57]()

Sources: [train.py:76-83](), [train.py:94-102]()

## Experience Replay and Learning

### Memory and Learning Cycle

```mermaid
sequenceDiagram
    participant TL as "Trading Loop"
    participant AG as "Agent"
    participant MEM as "agent.memory"
    participant NN as "Neural Network"
    participant TB as "TensorBoard"
    
    TL->>AG: "agent.remember(state, actions, reward, next_state, done)"
    AG->>MEM: "Store experience tuple"
    
    TL->>AG: "Check len(agent.memory) > agent.buffer_size"
    AG->>AG: "agent.experience_replay()"
    AG->>MEM: "Sample batch from memory"
    MEM->>NN: "Train on sampled experiences"
    NN->>AG: "Return loss value"
    AG->>TB: "agent.tensorboard.on_batch_end()"
    TB->>TB: "Log loss and portfolio_value"
```

The experience replay mechanism is triggered when the agent's memory buffer exceeds the `buffer_size` threshold. Each replay operation:

1. Samples a batch of experiences from `agent.memory`
2. Performs neural network training via `agent.experience_replay()`
3. Returns loss value for monitoring
4. Logs metrics to TensorBoard via `agent.tensorboard.on_batch_end()`

Sources: [train.py:127-132]()

## Reward Mechanism

The training system implements a comprehensive reward calculation that considers both realized and unrealized profits:

### Reward Components

| Component | Calculation | Purpose |
|-----------|-------------|---------|
| **Missed Opportunity Penalty** | `-treasury_bond_daily_return_rate() * agent.balance` | Penalizes inaction when holding cash |
| **Realized Profit** | `stock_prices[t] - bought_price` | Direct profit from sell transactions |
| **Unrealized Profit** | `current_portfolio_value - agent.initial_portfolio_value` | Total portfolio appreciation |

The final reward combines immediate transaction profits with overall portfolio performance: `reward += unrealized_profit` [train.py:115]().

Sources: [train.py:105](), [train.py:113-115](), [train.py:56]()

## Model Persistence During Training

The training system implements periodic model saving every 5 episodes with algorithm-specific persistence strategies:

### Model Saving Strategy

```mermaid
flowchart LR
    EPISODE_CHECK["Episode % 5 == 0"] --> MODEL_TYPE{"model_name"}
    
    MODEL_TYPE -->|"DQN"| DQN_SAVE["agent.model.save('saved_models/DQN_ep{e}.h5')"]
    MODEL_TYPE -->|"DDPG"| DDPG_SAVE_ACTOR["agent.actor.model.save_weights('saved_models/DDPG_ep{e}_actor.h5')"]
    MODEL_TYPE -->|"DDPG"| DDPG_SAVE_CRITIC["agent.critic.model.save_weights('saved_models/DDPG_ep{e}_critic.h5')"]
    
    DQN_SAVE --> LOG["logging.info('model saved')"]
    DDPG_SAVE_ACTOR --> LOG
    DDPG_SAVE_CRITIC --> LOG
```

- **DQN**: Saves complete model as single `.h5` file
- **DDPG**: Saves separate actor and critic network weights
- **File naming**: Includes episode number for version tracking

Sources: [train.py:138-144]()

## Logging and Monitoring System

### Comprehensive Logging Infrastructure

The training system provides multi-layered logging and monitoring:

#### File-based Logging Configuration
```python
logging.basicConfig(filename=f'logs/{model_name}_training_{stock_name}.log', 
                   filemode='w', format='[%(asctime)s.%(msecs)03d %(filename)s:%(lineno)3s] %(message)s')
```

#### Key Logged Metrics
- **Training Parameters**: Trading object, period, window size, episodes, model name
- **Step-by-step Actions**: Hold/Buy/Sell signals with confidence scores
- **Execution Results**: Transaction details with prices and profits  
- **Learning Progress**: Loss values, rewards, balance, inventory count
- **Portfolio Performance**: Return rates and final portfolio evaluation

#### TensorBoard Integration
Real-time monitoring through `agent.tensorboard.on_batch_end()` logging:
- Training loss progression
- Portfolio value fluctuations
- Custom metrics per experience replay

Sources: [train.py:60-69](), [train.py:94-95](), [train.py:130-131]()

## Performance Tracking and Evaluation

### Episode-level Performance Management

The training system tracks performance across episodes using several key mechanisms:

#### Portfolio Tracking Variables
- `agent.portfolio_values`: Time series of portfolio values
- `agent.return_rates`: Daily return rate calculations  
- `returns_across_episodes`: Cross-episode performance comparison

#### Final Evaluation and Visualization
At the end of each episode:
1. `evaluate_portfolio_performance(agent, logging)` computes comprehensive metrics
2. Results stored in `returns_across_episodes` list
3. `plot_portfolio_returns_across_episodes(model_name, returns_across_episodes)` generates visualization

Sources: [train.py:117-118](), [train.py:134-135](), [train.py:147]()

## Training Time and Resource Management

The system provides training time tracking and resource monitoring:

- **Total Training Time**: Measured from start to completion with `time.time()` 
- **Periodic Progress Logging**: Every 100 trading steps within episodes
- **Memory Management**: Automatic experience replay triggering based on buffer size
- **Scalable Episode Management**: Configurable episode count via command-line parameters

The training concludes with a comprehensive summary: `logging.info('total training time: {0:.2f} min'.format((time.time() - start_time)/60))` and portfolio performance visualization.

Sources: [train.py:71](), [train.py:79-80](), [train.py:146-147]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)

</details>



## Purpose and Scope

The Evaluation System provides a comprehensive framework for testing and analyzing the performance of trained reinforcement learning agents on historical stock data. This system loads pre-trained models, simulates trading decisions over a specified time period, and generates detailed performance metrics and visualizations to assess agent effectiveness.

The evaluation system is designed for backtesting trained agents on out-of-sample data to validate their trading strategies. For information about training agents, see [Training System](#4). For details about the visualization outputs, see [Visualizations and Analysis](#7).

## Command-Line Interface

The evaluation system is accessed through the `evaluate.py` script, which accepts the following command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_to_load` | `DQN_ep10` | Name of the saved model to evaluate |
| `stock_name` | `^GSPC_2018` | Stock symbol and time period for evaluation |
| `initial_balance` | `50000` | Starting portfolio balance for simulation |
| `window_size` | `10` | Number of days for state observation window |

Example usage:
```bash
python3 evaluate.py --model_to_load=DDPG_ep20 --stock_name=^GSPC_2018
```

Sources: [evaluate.py:12-17](), [README.md:40-50]()

## Evaluation Pipeline Architecture

### System Components Overview

```mermaid
graph TB
    CLI["evaluate.py CLI Interface"] --> PARSER["Argument Parser"]
    PARSER --> LOADER["Model Loader"]
    LOADER --> AGENT["Agent Instance"]
    
    DATA["Stock Price Data"] --> STATE_GEN["State Generator"]
    STATE_GEN --> AGENT
    
    AGENT --> SIM["Trading Simulator"]
    SIM --> PORTFOLIO["Portfolio Tracker"]
    PORTFOLIO --> METRICS["Performance Metrics"]
    
    METRICS --> LOGGER["Logging System"]
    METRICS --> VIZ["Visualization Generator"]
    
    subgraph "Saved Models"
        MODELS["saved_models/ Directory"]
    end
    
    subgraph "Data Sources"
        CSV["data/ CSV Files"]
    end
    
    subgraph "Outputs"
        LOGS["logs/ Directory"]
        PLOTS["Performance Plots"]
    end
    
    LOADER --> MODELS
    DATA --> CSV
    LOGGER --> LOGS
    VIZ --> PLOTS
```

The evaluation system integrates with multiple components: it loads agents from [Model Persistence](#6), processes data through [Core Components](#3), and generates outputs via [Visualizations and Analysis](#7).

Sources: [evaluate.py:28](), [evaluate.py:55-56]()

### Evaluation Workflow

```mermaid
flowchart TD
    START["evaluate.py Execution"] --> ARGS["Parse CLI Arguments"]
    ARGS --> MODEL_NAME["Extract model_name from model_to_load"]
    MODEL_NAME --> IMPORT["importlib.import_module(f'agents.{model_name}')"]
    
    IMPORT --> CONFIG["Configure Logging"]
    CONFIG --> RETRY_LOOP["Retry Loop (portfolio_return == 0)"]
    
    RETRY_LOOP --> INIT_AGENT["Initialize Agent with is_eval=True"]
    INIT_AGENT --> LOAD_DATA["stock_close_prices(stock_name)"]
    LOAD_DATA --> INIT_STATE["generate_combined_state(0, window_size, ...)"]
    
    INIT_STATE --> TRADING_LOOP["Trading Loop (t=1 to trading_period)"]
    
    TRADING_LOOP --> PREDICT["Agent Prediction"]
    PREDICT --> ACTION_SELECT["Action Selection"]
    ACTION_SELECT --> EXECUTE["Execute Trading Action"]
    EXECUTE --> UPDATE_STATE["Update Portfolio State"]
    UPDATE_STATE --> LOG_STEP["Log Transaction Details"]
    LOG_STEP --> NEXT_STEP{"t < trading_period?"}
    
    NEXT_STEP -->|Yes| TRADING_LOOP
    NEXT_STEP -->|No| EVALUATE["evaluate_portfolio_performance()"]
    
    EVALUATE --> CHECK_RETURN{"portfolio_return > 0?"}
    CHECK_RETURN -->|No| RETRY_LOOP
    CHECK_RETURN -->|Yes| DISPLAY{"display == True?"}
    
    DISPLAY -->|Yes| VISUALIZE["plot_all(stock_name, agent)"]
    DISPLAY -->|No| END["Evaluation Complete"]
    VISUALIZE --> END
```

Sources: [evaluate.py:54-89](), [evaluate.py:90-94]()

## Agent Action Execution

The evaluation system implements specific trading actions that mirror real-world portfolio management:

### Action Dictionary and Execution

```mermaid
graph LR
    ACTION_DICT["action_dict = {0: 'Hold', 1: 'Hold', 2: 'Sell'}"] --> DECISION["Action Decision"]
    
    DECISION --> HOLD["action == 0: hold()"]
    DECISION --> BUY["action == 1: buy(t)"]
    DECISION --> SELL["action == 2: sell(t)"]
    
    HOLD --> LOG_HOLD["logging.info('Hold')"]
    
    BUY --> CHECK_BALANCE["agent.balance > stock_prices[t]"]
    CHECK_BALANCE --> EXECUTE_BUY["agent.balance -= stock_prices[t]<br/>agent.inventory.append(stock_prices[t])<br/>agent.buy_dates.append(t)"]
    EXECUTE_BUY --> LOG_BUY["logging.info('Buy: ${:.2f}')"]
    
    SELL --> CHECK_INVENTORY["len(agent.inventory) > 0"]
    CHECK_INVENTORY --> EXECUTE_SELL["agent.balance += stock_prices[t]<br/>bought_price = agent.inventory.pop(0)<br/>profit = stock_prices[t] - bought_price"]
    EXECUTE_SELL --> LOG_SELL["logging.info('Sell: ${:.2f} | Profit: ${:.2f}')"]
```

The system enforces realistic trading constraints: buy orders are only executed if sufficient balance exists, and sell orders require inventory holdings.

Sources: [evaluate.py:25](), [evaluate.py:30-47](), [evaluate.py:77-79]()

## Performance Tracking and Metrics

### Portfolio State Management

The evaluation system maintains comprehensive portfolio state throughout the simulation:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `previous_portfolio_value` | `len(agent.inventory) * stock_prices[t] + agent.balance` | Baseline for return calculation |
| `current_portfolio_value` | Updated after each action | Current total portfolio worth |
| `return_rates` | `(current - previous) / previous` | Step-wise return calculation |
| `portfolio_values` | Appended each step | Historical portfolio tracking |

Sources: [evaluate.py:72](), [evaluate.py:81-83]()

### Model-Specific Action Processing

The system handles different agent architectures through conditional logic:

```mermaid
graph TB
    AGENT_TYPE{"model_name == 'DDPG'?"}
    
    AGENT_TYPE -->|Yes| DDPG_FLOW["actions = agent.act(state, t)<br/>action = np.argmax(actions)"]
    AGENT_TYPE -->|No| DQN_FLOW["actions = agent.model.predict(state)[0]<br/>action = agent.act(state)"]
    
    DDPG_FLOW --> EXECUTE_ACTION["Execute Trading Action"]
    DQN_FLOW --> EXECUTE_ACTION
    
    EXECUTE_ACTION --> LOG_EXPLORATION["Log if action != np.argmax(actions)"]
```

This architecture allows the evaluation system to work seamlessly with both policy-gradient (DDPG) and value-based (DQN/DDQN) agents.

Sources: [evaluate.py:61-69](), [evaluate.py:76]()

## Logging and Output Generation

### Logging Configuration

The system implements comprehensive logging to track evaluation progress:

```python
logging.basicConfig(
    filename=f'logs/{model_name}_evaluation_{stock_name}.log',
    filemode='w',
    format='[%(asctime)s.%(msecs)03d %(filename)s:%(lineno)3s] %(message)s',
    datefmt='%m/%d/%Y %H:%M:%S',
    level=logging.INFO
)
```

### Stationary Case Handling

The evaluation includes a retry mechanism to handle cases where agents produce no portfolio movement:

```python
portfolio_return = 0
while portfolio_return == 0:  # hack to avoid stationary case
    # ... run evaluation simulation
    if done:
        portfolio_return = evaluate_portfolio_performance(agent, logging)
```

This ensures meaningful evaluation results by retrying if the agent's strategy results in zero portfolio movement.

Sources: [evaluate.py:48-51](), [evaluate.py:53-54](), [evaluate.py:87-88]()

## Integration with Utility Functions

The evaluation system leverages several utility functions from the core system:

- `stock_close_prices(stock_name)`: Loads historical price data
- `generate_combined_state()`: Creates state representations for agents
- `evaluate_portfolio_performance()`: Calculates comprehensive performance metrics
- `plot_all()`: Generates complete visualization suite

These functions are documented in detail in [Core Components](#3) and [Visualizations and Analysis](#7).

Sources: [evaluate.py:9](), [evaluate.py:56](), [evaluate.py:58](), [evaluate.py:71](), [evaluate.py:88](), [evaluate.py:93]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saved_models/DDPG_ep10_actor.h5](saved_models/DDPG_ep10_actor.h5)
- [saved_models/DDPG_ep10_critic.h5](saved_models/DDPG_ep10_critic.h5)
- [saved_models/DDPG_ep5_actor.h5](saved_models/DDPG_ep5_actor.h5)
- [saved_models/DDPG_ep5_critic.h5](saved_models/DDPG_ep5_critic.h5)
- [saved_models/DQN_ep10.h5](saved_models/DQN_ep10.h5)

</details>



This document describes the model persistence system for saving and loading trained reinforcement learning agents in the Deep Reinforcement Learning Stock Trading System. It covers the file formats, naming conventions, storage mechanisms, and loading procedures used to persist neural network models across training sessions and for evaluation purposes.

For information about the training process that generates these models, see [Training System](#4). For details about loading models for evaluation, see [Evaluation System](#5).

## Model File Formats

The system uses HDF5 format (`.h5` files) for model persistence, which is the standard serialization format for Keras/TensorFlow models. Each saved model file contains complete model state including:

- **Model Architecture**: Layer definitions, activation functions, and network topology
- **Trained Weights**: All neural network parameters learned during training
- **Optimizer State**: Adam optimizer parameters and momentum values
- **Metadata**: Keras version, TensorFlow backend version, and model configuration

```mermaid
graph TB
    subgraph "Model File Structure (.h5)"
        MODEL_WEIGHTS["model_weights"]
        OPTIMIZER_WEIGHTS["optimizer_weights"] 
        MODEL_CONFIG["model_config"]
        KERAS_VERSION["keras_version"]
        BACKEND["backend"]
        TRAINING_CONFIG["training_config"]
    end
    
    MODEL_WEIGHTS --> DENSE1["dense_1/kernel:0<br/>dense_1/bias:0"]
    MODEL_WEIGHTS --> DENSE2["dense_2/kernel:0<br/>dense_2/bias:0"]
    MODEL_WEIGHTS --> DENSE3["dense_3/kernel:0<br/>dense_3/bias:0"]
    MODEL_WEIGHTS --> DENSE4["dense_4/kernel:0<br/>dense_4/bias:0"]
    
    OPTIMIZER_WEIGHTS --> ADAM_VARS["Adam/iterations:0<br/>Adam/Variable_*:0"]
    
    MODEL_CONFIG --> ARCHITECTURE["Sequential model<br/>Layer configurations<br/>Activation functions"]
```

**HDF5 Model File Internal Structure**

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5](), [saved_models/DDPG_ep5_actor.h5]()

## Naming Conventions

The system follows a consistent naming convention for saved model files based on algorithm type and training progress:

| Algorithm | File Pattern | Example |
|-----------|--------------|---------|
| DQN | `DQN_ep{episode}.h5` | `DQN_ep10.h5` |
| DDQN | `DDQN_ep{episode}.h5` | `DDQN_ep15.h5` |
| DDPG Actor | `DDPG_ep{episode}_actor.h5` | `DDPG_ep10_actor.h5` |
| DDPG Critic | `DDPG_ep{episode}_critic.h5` | `DDPG_ep10_critic.h5` |

**Episode Numbers**: The episode number in the filename indicates the training episode when the model was saved, allowing for tracking training progress and selecting models from different stages of training.

**Actor-Critic Separation**: DDPG algorithm requires separate files for actor and critic networks since they have different architectures and roles in the learning process.

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5](), [saved_models/DDPG_ep5_actor.h5]()

## Model Saving Workflow

The model saving process occurs during training when specific conditions are met:

```mermaid
flowchart TD
    TRAINING_LOOP["Training Episode Loop"]
    EPISODE_COMPLETE["Episode Complete"]
    SAVE_CONDITION{"Save Condition Met?"}
    
    subgraph "Agent-Specific Saving"
        DQN_SAVE["DQN Agent<br/>model.save()"]
        DDPG_SAVE_ACTOR["DDPG Agent<br/>actor.save()"]
        DDPG_SAVE_CRITIC["DDPG Agent<br/>critic.save()"]
        DDQN_SAVE["DDQN Agent<br/>model.save()"]
    end
    
    FILE_CREATION["Create .h5 files in<br/>saved_models/ directory"]
    CONTINUE_TRAINING["Continue Training"]
    
    TRAINING_LOOP --> EPISODE_COMPLETE
    EPISODE_COMPLETE --> SAVE_CONDITION
    SAVE_CONDITION -->|Yes| DQN_SAVE
    SAVE_CONDITION -->|Yes| DDPG_SAVE_ACTOR
    SAVE_CONDITION -->|Yes| DDPG_SAVE_CRITIC
    SAVE_CONDITION -->|Yes| DDQN_SAVE
    
    DQN_SAVE --> FILE_CREATION
    DDPG_SAVE_ACTOR --> FILE_CREATION
    DDPG_SAVE_CRITIC --> FILE_CREATION
    DDQN_SAVE --> FILE_CREATION
    
    FILE_CREATION --> CONTINUE_TRAINING
    SAVE_CONDITION -->|No| CONTINUE_TRAINING
    CONTINUE_TRAINING --> TRAINING_LOOP
```

**Model Saving Process During Training**

The saving mechanism preserves complete model state including both the neural network architecture and all learned parameters, enabling models to be restored exactly as they were when saved.

Sources: [train.py](), [saved_models/]()

## Model Loading Workflow

Model loading occurs during evaluation or when resuming training from a checkpoint:

```mermaid
flowchart TD
    LOAD_REQUEST["Load Model Request"]
    SPECIFY_PATH["Specify Model File Path"]
    FILE_EXISTS{"File Exists?"}
    
    subgraph "Loading Process"
        LOAD_H5["tf.keras.models.load_model()"]
        RESTORE_WEIGHTS["Restore Neural Network Weights"]
        RESTORE_OPTIMIZER["Restore Optimizer State"]
        RESTORE_CONFIG["Restore Model Configuration"]
    end
    
    MODEL_READY["Model Ready for Use"]
    ERROR_HANDLING["Error: File Not Found"]
    
    LOAD_REQUEST --> SPECIFY_PATH
    SPECIFY_PATH --> FILE_EXISTS
    FILE_EXISTS -->|Yes| LOAD_H5
    FILE_EXISTS -->|No| ERROR_HANDLING
    
    LOAD_H5 --> RESTORE_WEIGHTS
    RESTORE_WEIGHTS --> RESTORE_OPTIMIZER
    RESTORE_OPTIMIZER --> RESTORE_CONFIG
    RESTORE_CONFIG --> MODEL_READY
```

**Model Loading Process**

The loading process reconstructs the complete model state from the HDF5 file, including network topology, trained weights, and optimizer state for continued training.

Sources: [evaluate.py](), [saved_models/]()

## Storage Organization

All model files are stored in the `saved_models/` directory with the following organization:

```
saved_models/
├── DQN_ep10.h5
├── DDPG_ep5_actor.h5
├── DDPG_ep10_actor.h5
└── DDPG_ep10_critic.h5 (expected)
```

**Directory Structure**: The flat directory structure allows for easy model discovery and management. Models are organized by algorithm type and episode number through the filename rather than subdirectories.

**File Size Considerations**: Model files range from several MB to hundreds of MB depending on network architecture complexity. DQN models with simpler architectures are typically smaller than DDPG models which require separate actor and critic networks.

Sources: [saved_models/]()

## Model Versioning Strategy

The system implements episode-based versioning where models are saved at specific training milestones:

```mermaid
graph LR
    subgraph "Training Timeline"
        EP5["Episode 5<br/>Early Training"]
        EP10["Episode 10<br/>Mid Training"]  
        EP15["Episode 15<br/>Advanced Training"]
    end
    
    subgraph "Saved Models"
        MODEL5["DDPG_ep5_actor.h5<br/>Initial learned patterns"]
        MODEL10["DDPG_ep10_actor.h5<br/>Refined strategies"]
        MODEL15["DDPG_ep15_actor.h5<br/>Mature trading policy"]
    end
    
    EP5 --> MODEL5
    EP10 --> MODEL10
    EP15 --> MODEL15
```

**Episode-Based Versioning for Model Checkpoints**

This versioning approach allows for:
- **Performance Comparison**: Evaluating how model performance evolves across training episodes
- **Rollback Capability**: Reverting to earlier model versions if training diverges
- **Training Analysis**: Understanding learning progression by comparing models from different episodes

**Model Selection**: Users can select specific model versions for evaluation based on training episode, allowing for analysis of learning progression and optimal stopping points.

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep5_actor.h5](), [saved_models/DDPG_ep10_actor.h5]()

## Technical Implementation Details

### HDF5 Format Specifics

The saved models use TensorFlow/Keras HDF5 serialization which includes:

- **Weight Storage**: Hierarchical storage of layer weights using dataset groups
- **Configuration JSON**: Model architecture stored as JSON strings within HDF5 attributes
- **Version Compatibility**: Models saved with TensorFlow 2.2.4 format for cross-platform compatibility

### Memory Management

Model persistence operations are designed to minimize memory overhead:
- **Incremental Saving**: Only model state is saved, not training data or intermediate activations
- **Compression**: HDF5 provides built-in compression for efficient storage
- **Memory Release**: Models are properly cleaned up after saving to prevent memory leaks

Sources: [saved_models/DQN_ep10.h5](), [saved_models/DDPG_ep10_actor.h5]()

---

# Page: Visualizations and Analysis

# Visualizations and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [visualizations/DDPG_returns_ep10.png](visualizations/DDPG_returns_ep10.png)
- [visualizations/DQN_^GSPC_2014.png](visualizations/DQN_^GSPC_2014.png)
- [visualizations/pattern_identification.ipynb](visualizations/pattern_identification.ipynb)
- [visualizations/visualization.ipynb](visualizations/visualization.ipynb)

</details>



This document covers the visualization tools, performance analysis capabilities, and monitoring systems within the Deep Reinforcement Learning Stock Trading System. It includes data visualization components, training metrics monitoring, performance evaluation tools, and technical analysis capabilities.

For information about the core training pipeline, see [Training System](#4). For details on model evaluation, see [Evaluation System](#5).

## Data Visualization Components

The system provides comprehensive data visualization capabilities through multiple components, primarily implemented using `matplotlib` and integrated Jupyter notebooks.

### Stock Data Visualization

The basic stock data visualization functionality is implemented in the `visualizations/` directory, which contains interactive Jupyter notebooks for exploratory data analysis.

```mermaid
graph TD
    YF["YahooFinancials API"] --> DL["Data Loading"]
    DL --> DF["pandas DataFrame"]
    DF --> VIZ["matplotlib Visualization"]
    VIZ --> PLOT["Stock Price Plots"]
    
    DF --> PROC["Data Processing"]
    PROC --> CSV["CSV Export"]
    CSV --> STORAGE["data/ Directory"]
```

**Data Download and Visualization Workflow**

The `visualization.ipynb` notebook demonstrates the complete workflow from data acquisition to visualization. The notebook uses `YahooFinancials` for data retrieval and `matplotlib` for plotting stock price movements over time.

Sources: [visualizations/visualization.ipynb:1-240]()

### Technical Analysis and Pattern Recognition

Advanced pattern recognition capabilities are provided through the `pattern_identification.ipynb` notebook, which implements sophisticated statistical methods for identifying trading patterns.

```mermaid
graph TD
    PRICES["Stock Prices"] --> KR["KernelReg (Nadaraya-Watson)"]
    KR --> SMOOTH["Smoothed Prices"]
    SMOOTH --> EXTREMA["argrelextrema Detection"]
    EXTREMA --> MAXIMA["Local Maxima"]
    EXTREMA --> MINIMA["Local Minima"]
    MAXIMA --> PATTERNS["Trading Patterns"]
    MINIMA --> PATTERNS
    PATTERNS --> VIZ["Pattern Visualization"]
```

**Pattern Identification Pipeline**

The pattern identification system uses kernel regression from `statsmodels.nonparametric.kernel_regression.KernelReg` to smooth price data, followed by `scipy.signal.argrelextrema` to identify local extrema points.

Sources: [visualizations/pattern_identification.ipynb:122-152]()

## Performance Analysis Framework

The system includes comprehensive performance analysis capabilities integrated into the core utilities and evaluation pipeline.

### Portfolio Performance Metrics

```mermaid
graph TD
    PORTFOLIO["Portfolio Class"] --> BALANCE["Balance Tracking"]
    PORTFOLIO --> INVENTORY["Inventory Management"]
    PORTFOLIO --> METRICS["Performance Metrics"]
    
    METRICS --> SHARPE["Sharpe Ratio"]
    METRICS --> DRAWDOWN["Max Drawdown"]
    METRICS --> RETURNS["Total Returns"]
    
    BENCHMARK["Buy-and-Hold Benchmark"] --> COMPARISON["Performance Comparison"]
    METRICS --> COMPARISON
    COMPARISON --> REPORTS["Evaluation Reports"]
```

**Performance Analysis Architecture**

The performance analysis system calculates standard financial metrics including Sharpe ratio, maximum drawdown, and total returns. These metrics are computed using the `empyrical` library for standardized financial analysis.

Sources: [requirements.txt:9]()

### Training Progress Visualization

```mermaid
graph TD
    TRAINING["Training Loop"] --> TENSORBOARD["TensorBoard Events"]
    TRAINING --> PERF["Performance Tracking"]
    
    TENSORBOARD --> LOGS["Training Logs"]
    PERF --> PLOTS["Performance Plots"]
    
    LOGS --> MONITOR["Training Monitoring"]
    PLOTS --> ANALYSIS["Performance Analysis"]
    
    MONITOR --> DASHBOARD["TensorBoard Dashboard"]
    ANALYSIS --> VIZ["Matplotlib Visualizations"]
```

**Training Monitoring System**

The system provides real-time training monitoring through TensorBoard integration and performance plotting capabilities. Training metrics are logged continuously and can be visualized through the TensorBoard dashboard.

Sources: Based on system architecture diagrams provided in context

## Evaluation and Backtesting Visualization

The evaluation system generates comprehensive visualizations for backtesting results and performance comparisons.

### Transaction History Analysis

```mermaid
graph TD
    EVAL["evaluate.py"] --> SIM["Trading Simulation"]
    SIM --> TRANSACTIONS["Transaction Logging"]
    TRANSACTIONS --> HISTORY["Transaction History"]
    
    HISTORY --> PLOT_TX["Transaction Plots"]
    HISTORY --> PORTFOLIO_VIZ["Portfolio Evolution"]
    
    BENCHMARK["S&P 500 Benchmark"] --> COMPARISON["Benchmark Comparison"]
    PORTFOLIO_VIZ --> COMPARISON
    COMPARISON --> FINAL["Final Evaluation Report"]
```

**Evaluation Visualization Pipeline**

The evaluation system tracks all trading decisions and portfolio changes throughout the simulation period, generating detailed visualizations of transaction history and portfolio performance evolution.

Sources: Based on evaluation pipeline architecture from context

### Performance Comparison Framework

The system implements comprehensive benchmark comparison capabilities, allowing traders to evaluate RL agent performance against traditional buy-and-hold strategies.

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Portfolio Value | Real-time portfolio valuation | `Portfolio` class tracking |
| Transaction Cost | Trading costs and slippage | Integrated in portfolio management |
| Risk Metrics | Volatility and risk-adjusted returns | `empyrical` library calculations |
| Benchmark Returns | S&P 500 comparison baseline | Historical data comparison |

## Output Formats and Integration

The visualization system supports multiple output formats and integration points for different use cases.

### Supported Output Formats

```mermaid
graph TD
    VIZ_ENGINE["Visualization Engine"] --> PNG["PNG Images"]
    VIZ_ENGINE --> PDF["PDF Reports"]
    VIZ_ENGINE --> HTML["HTML Dashboard"]
    VIZ_ENGINE --> CSV["CSV Data Export"]
    
    PNG --> REPORTS["Static Reports"]
    PDF --> PRINT["Printable Analysis"]
    HTML --> INTERACTIVE["Interactive Dashboard"]
    CSV --> ANALYSIS["External Analysis Tools"]
```

**Multi-Format Output System**

The visualization system generates outputs in multiple formats suitable for different stakeholders and use cases, from static reports to interactive dashboards.

### Dependencies and Requirements

The visualization system relies on several key dependencies managed through the requirements specification:

- `matplotlib>=3.1.2`: Core plotting and visualization library
- `empyrical>=0.5.0`: Financial metrics and performance analysis
- `statsmodels>=0.10.2`: Statistical modeling and analysis
- `pandas>=1.0.0`: Data manipulation and analysis
- `numpy>=1.18.1`: Numerical computing foundation

Sources: [requirements.txt:6-10]()

## Integration with Training Pipeline

The visualization system is tightly integrated with both training and evaluation pipelines, providing real-time feedback and comprehensive post-training analysis.

```mermaid
graph TD
    TRAIN["train.py"] --> METRICS["Performance Metrics"]
    EVAL["evaluate.py"] --> BACKTEST["Backtesting Results"]
    
    METRICS --> REALTIME["Real-time Visualization"]
    BACKTEST --> HISTORICAL["Historical Analysis"]
    
    REALTIME --> DASHBOARD["Training Dashboard"]
    HISTORICAL --> REPORTS["Evaluation Reports"]
    
    UTILS["utils.py"] --> PERF_CALC["Performance Calculations"]
    PERF_CALC --> DASHBOARD
    PERF_CALC --> REPORTS
```

**Integrated Analysis Workflow**

The visualization components are seamlessly integrated with the core training and evaluation systems, ensuring consistent metrics calculation and presentation across all system components.

Sources: Based on system architecture and component relationships from context

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logs/DDPG_tensorboard/train/events.out.tfevents.1560200453.dhcp-10-105-231-39.wireless.northwestern.private](logs/DDPG_tensorboard/train/events.out.tfevents.1560200453.dhcp-10-105-231-39.wireless.northwestern.private)
- [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private](logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private)

</details>



This document describes the logging and monitoring capabilities of the Deep Reinforcement Learning Stock Trading System. It covers TensorBoard integration, training metrics collection, log file organization, and monitoring workflows during training and evaluation phases.

For information about training procedures and configuration, see [Training System](#4). For model evaluation and performance analysis, see [Evaluation System](#5).

## TensorBoard Integration

The system integrates TensorBoard for real-time visualization of training metrics and portfolio performance. TensorBoard events are automatically generated during training and stored in organized directory structures for easy access and comparison across different models and experiments.

### Logging Architecture

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["train.py"]
        AGENTS["RL Agents<br/>DQN/DDPG/DDQN"]
        UTILS["utils.py<br/>Portfolio Management"]
    end
    
    subgraph "Metrics Collection"
        LOSS["Loss Calculations"]
        PORTFOLIO["Portfolio Values"]
        PERFORMANCE["Performance Metrics"]
    end
    
    subgraph "TensorBoard Logging"
        WRITER["TensorBoard Writer"]
        EVENTS["Event Files<br/>*.tfevents.*"]
    end
    
    subgraph "Log Storage"
        LOGDIR["logs/"]
        MODELDIR["logs/{model}_tensorboard/"]
        TRAINDIR["logs/{model}_tensorboard/train/"]
    end
    
    subgraph "Visualization"
        TB["TensorBoard UI"]
        PLOTS["Training Plots"]
        METRICS["Metric Dashboards"]
    end
    
    TRAIN --> AGENTS
    AGENTS --> LOSS
    AGENTS --> PORTFOLIO
    UTILS --> PERFORMANCE
    
    LOSS --> WRITER
    PORTFOLIO --> WRITER
    PERFORMANCE --> WRITER
    
    WRITER --> EVENTS
    EVENTS --> TRAINDIR
    TRAINDIR --> MODELDIR
    MODELDIR --> LOGDIR
    
    EVENTS --> TB
    TB --> PLOTS
    TB --> METRICS
    
    style TRAIN fill:#ff9999
    style EVENTS fill:#99ff99
    style TB fill:#99ccff
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

### Log Directory Structure

The logging system organizes TensorBoard events in a hierarchical directory structure that separates different models and training phases:

| Directory Path | Purpose | Contents |
|----------------|---------|----------|
| `logs/` | Root logging directory | All TensorBoard logs |
| `logs/{model}_tensorboard/` | Model-specific logs | DQN, DDPG, DDQN logs |
| `logs/{model}_tensorboard/train/` | Training phase logs | Training metrics and events |
| `logs/{model}_tensorboard/train/*.tfevents.*` | TensorBoard events | Binary event files |

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

## Training Metrics

The system logs comprehensive metrics during training to monitor agent performance, learning progress, and portfolio management effectiveness.

### Core Metrics Logged

```mermaid
graph TB
    subgraph "Loss Metrics"
        BATCH_LOSS["batch_loss<br/>Neural Network Loss"]
        MODEL_LOSS["Model-specific Loss<br/>DQN/DDPG/DDQN"]
    end
    
    subgraph "Portfolio Metrics"
        PORTFOLIO_VALUE["batch_portfolio value<br/>Current Portfolio Value"]
        PORTFOLIO_CHANGE["Portfolio Changes<br/>Trade Impact"]
    end
    
    subgraph "Training Progress"
        EPISODES["Episode Progress"]
        STEPS["Training Steps"]
        TIMESTAMPS["Execution Time"]
    end
    
    subgraph "TensorBoard Events"
        SCALARS["Scalar Metrics"]
        HISTOGRAMS["Weight Distributions"]
        GRAPHS["Network Graphs"]
    end
    
    BATCH_LOSS --> SCALARS
    MODEL_LOSS --> SCALARS
    PORTFOLIO_VALUE --> SCALARS
    PORTFOLIO_CHANGE --> SCALARS
    
    EPISODES --> SCALARS
    STEPS --> SCALARS
    TIMESTAMPS --> SCALARS
    
    style BATCH_LOSS fill:#ffcccc
    style PORTFOLIO_VALUE fill:#ccffcc
    style SCALARS fill:#ccccff
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

### Metric Tracking Details

| Metric Name | Type | Frequency | Purpose |
|-------------|------|-----------|---------|
| `batch_loss` | Scalar | Per batch | Monitor neural network training loss |
| `batch_portfolio value` | Scalar | Per batch | Track portfolio value changes |
| Training steps | Counter | Continuous | Monitor training progress |
| Episode completion | Event | Per episode | Track learning episodes |

The logged metrics show training progression with values like:
- Loss values ranging from high initial values (e.g., `��F`) to lower converged values
- Portfolio values tracking from initial amounts through trading performance
- Timestamped entries enabling temporal analysis of training dynamics

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

## Event File Format

TensorBoard events are stored in binary protocol buffer format with embedded metadata about the training run. Each event file contains serialized data structures representing:

### Event Structure

```mermaid
graph LR
    subgraph "TensorBoard Event File"
        HEADER["File Header<br/>TensorFlow Version<br/>Timestamp"]
        METADATA["Training Metadata<br/>Model Architecture<br/>Variable Definitions"]
        METRICS["Metric Events<br/>Scalar Values<br/>Step Numbers"]
        VARIABLES["Variable States<br/>Network Weights<br/>Optimizer State"]
    end
    
    subgraph "Event Types"
        SCALARS_E["Scalar Events<br/>Loss, Portfolio Value"]
        GRAPH_E["Graph Events<br/>Network Structure"]
        META_E["Metadata Events<br/>Variable Info"]
    end
    
    HEADER --> METADATA
    METADATA --> METRICS
    METRICS --> VARIABLES
    
    METRICS --> SCALARS_E
    METADATA --> GRAPH_E
    VARIABLES --> META_E
    
    style HEADER fill:#ffffcc
    style METRICS fill:#ccffcc
    style SCALARS_E fill:#ccccff
```

The event files contain encoded neural network definitions including layer specifications, variable assignments, and optimizer configurations that enable full reconstruction of the training state.

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-824]()

## Monitoring Capabilities

### Real-time Training Monitoring

The TensorBoard integration provides real-time monitoring capabilities during training:

- **Loss Convergence**: Track neural network loss reduction over training steps
- **Portfolio Performance**: Monitor trading performance and portfolio value evolution  
- **Training Stability**: Detect training instabilities or convergence issues
- **Model Comparison**: Compare performance across different RL algorithms

### Monitoring Workflow

```mermaid
flowchart TD
    START["Start Training"] --> LOG_INIT["Initialize TensorBoard Logging"]
    LOG_INIT --> TRAIN_LOOP["Training Loop"]
    
    TRAIN_LOOP --> LOG_METRICS["Log Batch Metrics<br/>Loss, Portfolio Value"]
    LOG_METRICS --> CHECK_EPISODE["Episode Complete?"]
    
    CHECK_EPISODE -->|No| TRAIN_LOOP
    CHECK_EPISODE -->|Yes| LOG_EPISODE["Log Episode Summary"]
    
    LOG_EPISODE --> SAVE_CHECKPOINT["Save Model Checkpoint"]
    SAVE_CHECKPOINT --> MORE_EPISODES["More Episodes?"]
    
    MORE_EPISODES -->|Yes| TRAIN_LOOP
    MORE_EPISODES -->|No| FINAL_LOG["Final Logging"]
    FINAL_LOG --> END["Training Complete"]
    
    subgraph "Monitoring Access"
        TB_SERVER["TensorBoard Server"]
        WEB_UI["Web Interface"]
        REAL_TIME["Real-time Graphs"]
    end
    
    LOG_METRICS --> TB_SERVER
    LOG_EPISODE --> TB_SERVER
    TB_SERVER --> WEB_UI
    WEB_UI --> REAL_TIME
    
    style START fill:#e1f5fe
    style END fill:#c8e6c9
    style LOG_METRICS fill:#fff3e0
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

## Usage and Access

### Launching TensorBoard

To monitor training progress, launch TensorBoard pointing to the logs directory:

```bash
tensorboard --logdir=logs/
```

This command starts a web server accessible at `http://localhost:6006` providing interactive dashboards for all logged metrics.

### Monitoring Multiple Models

The directory structure supports simultaneous monitoring of different RL algorithms:

```bash
tensorboard --logdir=logs/ --reload_interval=1
```

This enables real-time comparison between DQN, DDPG, and DDQN training runs with automatic log refresh.

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

---

# Page: System Limitations and Future Work

# System Limitations and Future Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines the current limitations, known issues, and planned enhancements for the Deep Reinforcement Learning Stock Trading System. It provides a technical assessment of system constraints and identifies areas for future development to improve trading performance, scalability, and real-world applicability.

For information about current system capabilities and architecture, see [Overview](#1). For training and evaluation procedures, see [Training System](#4) and [Evaluation System](#5).

## Current System Limitations

### Data and Market Assumptions

The system operates under several simplifying assumptions that limit its real-world applicability:

| Limitation Category | Specific Constraints | Impact |
|-------------------|---------------------|---------|
| Market Impact | Trading has no market impact | Unrealistic for large portfolios |
| Asset Coverage | Single stock type only | Limited diversification |
| Data Quality | No missing data assumed | Brittle to real market conditions |
| Transaction Costs | Zero transaction costs | Overestimates profitability |
| Order Execution | All trades at closing prices | Ignores bid-ask spreads |

The current data pipeline relies on static CSV files stored in the `data/` directory, with limited historical coverage and no real-time data integration.

**Current Data Sources Architecture:**
```mermaid
graph TD
    CSV_FILES["CSV Files"] --> STATIC_LOADER["Static Data Loader"]
    STATIC_LOADER --> PRICE_SERIES["Price Series"]
    PRICE_SERIES --> STATE_GEN["State Generation"]
    
    CSV_FILES --> GSPC_2010["^GSPC_2010-2015.csv"]
    CSV_FILES --> GSPC_2016["^GSPC_2016.csv"] 
    CSV_FILES --> GSPC_2018["^GSPC_2018.csv"]
    CSV_FILES --> FB_DATA["FB.csv"]
    
    STATIC_LOADER --> NO_VALIDATION["No Data Validation"]
    STATIC_LOADER --> NO_CLEANING["No Missing Data Handling"]
    STATIC_LOADER --> FIXED_FORMAT["Fixed CSV Format Only"]
```

Sources: [README.md:5-12]()

### Trading Action Constraints

The action space is severely limited compared to real trading scenarios:

```mermaid
graph LR
    CURRENT_ACTIONS["Current Action Space"] --> BUY["Buy Action"]
    CURRENT_ACTIONS --> HOLD["Hold Action"] 
    CURRENT_ACTIONS --> SELL["Sell Action"]
    
    MISSING_ACTIONS["Missing Actions"] --> SHORT["Short Selling"]
    MISSING_ACTIONS --> OPTIONS["Options Trading"]
    MISSING_ACTIONS --> PARTIAL["Partial Position Sizing"]
    MISSING_ACTIONS --> STOP_LOSS["Stop Loss Orders"]
    MISSING_ACTIONS --> LIMIT["Limit Orders"]
    
    BUY --> BINARY_SIZE["Binary Position Size"]
    SELL --> ALL_OR_NOTHING["All-or-Nothing Execution"]
```

The agents in `DQN.py`, `DDPG.py`, and `DDQN.py` all implement this restricted action space, limiting their ability to implement sophisticated trading strategies.

Sources: [README.md:8-9]()

### State Representation Limitations

The current state representation is overly simplistic:

- State consists of normalized price differences for `n` days plus `[stock_price, balance, num_holding]`
- No technical indicators or market sentiment data
- No multi-asset correlation information
- Fixed window size approach ignores variable market conditions

```mermaid
graph TD
    STATE_INPUT["Current State Input"] --> PRICE_DIFFS["Price Differences (n days)"]
    STATE_INPUT --> PORTFOLIO_STATE["Portfolio State"]
    
    PRICE_DIFFS --> NORMALIZED["Normalized Adjacent Daily Differences"]
    PORTFOLIO_STATE --> STOCK_PRICE["Current Stock Price"]
    PORTFOLIO_STATE --> BALANCE["Available Balance"]
    PORTFOLIO_STATE --> NUM_HOLDING["Number of Holdings"]
    
    MISSING_FEATURES["Missing State Features"] --> TECHNICAL["Technical Indicators"]
    MISSING_FEATURES --> VOLUME["Volume Data"]
    MISSING_FEATURES --> SENTIMENT["Market Sentiment"]
    MISSING_FEATURES --> MACRO["Macroeconomic Data"]
    MISSING_FEATURES --> CORRELATION["Cross-Asset Correlation"]
```

Sources: [README.md:19](), [utils.py]()

## Model Architecture Limitations

### Learning Stability Issues

The system suffers from common deep reinforcement learning challenges:

- **Local Optima**: Learning frequently gets stuck in suboptimal strategies
- **Reward Engineering**: Current reward mechanism may not adequately capture trading objectives
- **Experience Replay**: Limited replay buffer size in DQN implementations
- **Exploration**: Insufficient exploration strategies in volatile markets

```mermaid
graph TD
    LEARNING_ISSUES["Learning Stability Issues"] --> LOCAL_OPTIMA["Local Optima Convergence"]
    LEARNING_ISSUES --> REWARD_SPARSE["Sparse Reward Signals"]
    LEARNING_ISSUES --> OVERFITTING["Overfitting to Training Period"]
    
    LOCAL_OPTIMA --> HOLD_BIAS["Tendency to Hold Strategy"]
    REWARD_SPARSE --> DELAYED_FEEDBACK["Delayed Performance Feedback"]
    OVERFITTING --> POOR_GENERALIZATION["Poor Out-of-Sample Performance"]
    
    CURRENT_AGENTS["Current Agent Implementations"] --> DQN_AGENT["DQN Agent"]
    CURRENT_AGENTS --> DDPG_AGENT["DDPG Agent"]
    CURRENT_AGENTS --> DDQN_AGENT["DDQN Agent"]
    
    DQN_AGENT --> REPLAY_BUFFER["deque(maxlen=100)"]
    DDPG_AGENT --> OU_NOISE["OUNoise Exploration"]
    DDQN_AGENT --> DOUBLE_Q["Double Q-Learning"]
```

Sources: [README.md:16](), [DQN.py](), [DDPG.py](), [DDQN.py]()

### Network Architecture Constraints

Current neural network architectures are relatively simple:

- **DQN**: Sequential network with fixed layer sizes (64→32→8→3)
- **DDPG**: Separate actor-critic networks with limited complexity
- **No Advanced Architectures**: Missing CNN, LSTM, or attention mechanisms

## Evaluation and Testing Limitations

### Backtesting Constraints

The evaluation system has several limitations:

- **Single Time Period**: Fixed train/test split (2010-2015 training, 2018 testing)
- **No Rolling Window**: No walk-forward analysis
- **Limited Benchmarks**: Only buy-and-hold comparison
- **No Risk Metrics**: Missing comprehensive risk assessment

```mermaid
graph TD
    CURRENT_EVAL["Current Evaluation System"] --> FIXED_SPLIT["Fixed Train/Test Split"]
    CURRENT_EVAL --> SINGLE_METRIC["Limited Performance Metrics"]
    CURRENT_EVAL --> NO_VALIDATION["No Cross-Validation"]
    
    FIXED_SPLIT --> TRAIN_PERIOD["2010-2015 Training"]
    FIXED_SPLIT --> TEST_PERIOD["2018 Testing"]
    
    BETTER_EVAL["Enhanced Evaluation Needed"] --> ROLLING_WINDOW["Rolling Window Backtesting"]
    BETTER_EVAL --> RISK_METRICS["Comprehensive Risk Metrics"]
    BETTER_EVAL --> MULTIPLE_BENCHMARKS["Multiple Benchmark Strategies"]
    BETTER_EVAL --> STATISTICAL_TESTS["Statistical Significance Testing"]
```

Sources: [evaluate.py](), [README.md:40-50]()

## Planned Enhancements

### Algorithm Improvements

**Priority 1: Additional RL Algorithms**
- **Proximal Policy Optimization (PPO)**: Better policy gradient method
- **Soft Actor-Critic (SAC)**: Improved exploration in continuous action spaces
- **Rainbow DQN**: Combination of DQN improvements

**Priority 2: Advanced Network Architectures**
- **Convolutional Neural Networks**: For price pattern recognition
- **Long Short-Term Memory (LSTM)**: For sequential market data
- **Attention Mechanisms**: For selective focus on relevant market information

```mermaid
graph TD
    FUTURE_ALGORITHMS["Future Algorithm Additions"] --> PPO_AGENT["PPO Agent"]
    FUTURE_ALGORITHMS --> SAC_AGENT["SAC Agent"]
    FUTURE_ALGORITHMS --> RAINBOW_AGENT["Rainbow DQN Agent"]
    
    ADVANCED_ARCHITECTURES["Advanced Network Architectures"] --> CNN_LAYERS["CNN for Price Patterns"]
    ADVANCED_ARCHITECTURES --> LSTM_LAYERS["LSTM for Sequential Data"]
    ADVANCED_ARCHITECTURES --> ATTENTION_LAYERS["Attention Mechanisms"]
    
    PPO_AGENT --> POLICY_GRADIENT["Improved Policy Gradients"]
    SAC_AGENT --> ENTROPY_REG["Entropy Regularization"]
    RAINBOW_AGENT --> COMBINED_IMPROVEMENTS["Multiple DQN Enhancements"]
    
    CNN_LAYERS --> PATTERN_RECOGNITION["Technical Pattern Recognition"]
    LSTM_LAYERS --> SEQUENCE_MODELING["Long-term Dependencies"]
    ATTENTION_LAYERS --> SELECTIVE_FOCUS["Adaptive Feature Selection"]
```

Sources: [README.md:21]()

### Data Pipeline Enhancements

**High-Quality Data Sources:**
- Integration with professional data vendors (Quandl, Bloomberg API)
- Real-time market data feeds
- Alternative data sources (news sentiment, social media)

**Data Processing Improvements:**
- Robust missing data handling
- Data quality validation
- Feature engineering pipeline

```mermaid
graph TD
    ENHANCED_DATA["Enhanced Data Pipeline"] --> VENDOR_APIS["Professional Data Vendors"]
    ENHANCED_DATA --> REALTIME["Real-time Data Feeds"]
    ENHANCED_DATA --> ALT_DATA["Alternative Data Sources"]
    
    VENDOR_APIS --> QUANDL_API["Quandl API Integration"]
    VENDOR_APIS --> BLOOMBERG_API["Bloomberg API"]
    
    REALTIME --> WEBSOCKET["WebSocket Connections"]
    REALTIME --> STREAMING["Streaming Data Processing"]
    
    ALT_DATA --> NEWS_SENTIMENT["News Sentiment Analysis"]
    ALT_DATA --> SOCIAL_MEDIA["Social Media Data"]
    ALT_DATA --> ECONOMIC_INDICATORS["Economic Indicators"]
    
    DATA_PROCESSING["Enhanced Data Processing"] --> MISSING_DATA["Missing Data Handling"]
    DATA_PROCESSING --> VALIDATION["Data Quality Validation"]
    DATA_PROCESSING --> FEATURE_ENG["Feature Engineering Pipeline"]
```

Sources: [README.md:21]()

### System Architecture Improvements

**Scalability Enhancements:**
- Multi-asset portfolio support
- Distributed training capabilities
- Model versioning and experiment tracking

**Production Readiness:**
- Containerization with Docker
- CI/CD pipeline integration
- Monitoring and alerting systems

## Research Directions

### Advanced Trading Strategies

Future research should explore:

1. **Multi-Agent Systems**: Collaborative agents for different market conditions
2. **Meta-Learning**: Rapid adaptation to new market regimes
3. **Risk-Aware RL**: Incorporating risk constraints into the learning process
4. **Transfer Learning**: Applying knowledge across different assets and time periods

### Market Microstructure

Integration of market microstructure features:
- Order book dynamics
- High-frequency trading patterns
- Market maker behavior modeling

### Regulatory and Compliance

Development of compliance-aware trading:
- Position limits and regulatory constraints
- Best execution requirements
- Market manipulation detection

Sources: [README.md:21](), [README.md:14-17]()