<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 5 Train-Test-Trade Pipeline · fetched 2026-11-19 -->

# Train-Test-Trade Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/__main__.py](finrl/__main__.py)
- [finrl/config.py](finrl/config.py)
- [finrl/config_private.py](finrl/config_private.py)
- [finrl/main.py](finrl/main.py)
- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)

</details>



## Purpose and Scope

This page documents the end-to-end workflow for training, testing, and deploying DRL-based trading strategies in FinRL. The train-test-trade pipeline implements a systematic approach to developing and validating trading algorithms, from initial model training through backtesting to live deployment.

For specific details about the training algorithms and DRL agent implementations, see [Agent Layer](#4). For information about data processing and environment setup, see [Data Layer](#2) and [Environment Layer](#3).

## Pipeline Overview

The train-test-trade pipeline consists of three sequential stages, each accessible through the main entry point with different operational modes. The pipeline supports multiple DRL libraries and provides a unified interface for model development and deployment.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main.py --mode"]
    end
    
    subgraph "Training Stage"
        TRAIN_FUNC["train()"]
        DP_TRAIN["DataProcessor"]
        ENV_TRAIN["StockTradingEnv(if_train=True)"]
        DRL_TRAIN["DRLAgent.train_model()"]
        MODEL_SAVE["Model Save to cwd"]
    end
    
    subgraph "Testing Stage"
        TEST_FUNC["test()"]
        DP_TEST["DataProcessor"]
        ENV_TEST["StockTradingEnv(if_train=False)"]
        DRL_PREDICT["DRLAgent.DRL_prediction()"]
        BACKTEST["Backtesting Results"]
    end
    
    subgraph "Trading Stage"
        TRADE_FUNC["trade()"]
        PAPER_TRADE["AlpacaPaperTrading"]
        BACKTEST_MODE["Backtesting Mode"]
        LIVE_TRADING["Live Trading Execution"]
    end
    
    MAIN -->|"--mode=train"| TRAIN_FUNC
    MAIN -->|"--mode=test"| TEST_FUNC
    MAIN -->|"--mode=trade"| TRADE_FUNC
    
    TRAIN_FUNC --> DP_TRAIN
    DP_TRAIN --> ENV_TRAIN
    ENV_TRAIN --> DRL_TRAIN
    DRL_TRAIN --> MODEL_SAVE
    
    TEST_FUNC --> DP_TEST
    DP_TEST --> ENV_TEST
    ENV_TEST --> DRL_PREDICT
    DRL_PREDICT --> BACKTEST
    
    TRADE_FUNC --> PAPER_TRADE
    TRADE_FUNC --> BACKTEST_MODE
    PAPER_TRADE --> LIVE_TRADING
    
    MODEL_SAVE -.->|"Model Loading"| DRL_PREDICT
```

Sources: [finrl/main.py:51-140](), [finrl/train.py:16-101](), [finrl/test.py:11-81](), [finrl/trade.py:7-78]()

## Training Process

The training stage processes market data, constructs trading environments, and trains DRL agents using one of three supported libraries: ElegantRL, Stable Baselines 3, or RLlib.

### Training Data Flow

```mermaid
graph LR
    subgraph "Data Processing"
        DOWNLOAD["dp.download_data()"]
        CLEAN["dp.clean_data()"]
        TECH["dp.add_technical_indicator()"]
        VIX["dp.add_vix()"]
        ARRAYS["dp.df_to_array()"]
    end
    
    subgraph "Environment Setup"
        CONFIG["env_config"]
        ENV_INSTANCE["env(config=env_config)"]
    end
    
    subgraph "DRL Training"
        AGENT["DRLAgent"]
        GET_MODEL["agent.get_model()"]
        TRAIN_MODEL["agent.train_model()"]
        SAVE_MODEL["trained_model.save()"]
    end
    
    DOWNLOAD --> CLEAN
    CLEAN --> TECH
    TECH --> VIX
    VIX --> ARRAYS
    
    ARRAYS -->|"price_array, tech_array, turbulence_array"| CONFIG
    CONFIG --> ENV_INSTANCE
    
    ENV_INSTANCE --> AGENT
    AGENT --> GET_MODEL
    GET_MODEL --> TRAIN_MODEL
    TRAIN_MODEL --> SAVE_MODEL
```

The training function in [finrl/train.py:16-101]() implements the following key steps:

| Step | Function | Purpose |
|------|----------|---------|
| Data Download | `dp.download_data()` | Fetch historical market data |
| Data Cleaning | `dp.clean_data()` | Handle missing values and format data |
| Feature Engineering | `dp.add_technical_indicator()` | Add technical indicators |
| Risk Indicators | `dp.add_vix()` | Add volatility index if enabled |
| Array Conversion | `dp.df_to_array()` | Convert to numpy arrays for training |

### DRL Library Integration

The training process supports three DRL libraries with conditional branching logic:

```mermaid
graph TD
    TRAIN_START["train() function"]
    DRL_CHECK{"drl_lib parameter"}
    
    ERL_BRANCH["ElegantRL Branch"]
    RLLIB_BRANCH["RLlib Branch"]
    SB3_BRANCH["Stable Baselines 3 Branch"]
    
    ERL_AGENT["DRLAgent_erl"]
    RLLIB_AGENT["DRLAgent_rllib"]
    SB3_AGENT["DRLAgent_sb3"]
    
    ERL_TRAIN["agent.train_model(total_timesteps=break_step)"]
    RLLIB_TRAIN["agent_rllib.train_model(total_episodes)"]
    SB3_TRAIN["agent.train_model(total_timesteps)"]
    
    TRAIN_START --> DRL_CHECK
    DRL_CHECK -->|"elegantrl"| ERL_BRANCH
    DRL_CHECK -->|"rllib"| RLLIB_BRANCH
    DRL_CHECK -->|"stable_baselines3"| SB3_BRANCH
    
    ERL_BRANCH --> ERL_AGENT
    RLLIB_BRANCH --> RLLIB_AGENT
    SB3_BRANCH --> SB3_AGENT
    
    ERL_AGENT --> ERL_TRAIN
    RLLIB_AGENT --> RLLIB_TRAIN
    SB3_AGENT --> SB3_TRAIN
```

Sources: [finrl/train.py:48-100]()

## Testing and Backtesting

The testing stage evaluates trained models using out-of-sample data to assess strategy performance before live deployment. The process loads saved models and runs them in a non-training environment configuration.

### Testing Environment Configuration

The key difference between training and testing environments is the `if_train` parameter:

| Configuration | Training | Testing |
|---------------|----------|---------|
| `if_train` | `True` | `False` |
| Data Period | `TRAIN_START_DATE` to `TRAIN_END_DATE` | `TEST_START_DATE` to `TEST_END_DATE` |
| Model Behavior | Learning/updating weights | Inference only |

### Model Loading and Prediction

```mermaid
graph LR
    subgraph "Model Loading"
        CWD["cwd parameter"]
        NET_DIM["net_dimension"]
        MODEL_NAME["model_name"]
    end
    
    subgraph "Environment Setup"
        TEST_ENV["StockTradingEnv(if_train=False)"]
        TEST_DATA["Test Period Data"]
    end
    
    subgraph "Prediction Methods"
        ERL_PRED["DRLAgent_erl.DRL_prediction()"]
        RLLIB_PRED["DRLAgent_rllib.DRL_prediction()"]
        SB3_PRED["DRLAgent_sb3.DRL_prediction_load_from_file()"]
    end
    
    subgraph "Results"
        ACCOUNT_VALUE["episode_total_assets"]
    end
    
    CWD --> ERL_PRED
    NET_DIM --> ERL_PRED
    MODEL_NAME --> ERL_PRED
    TEST_ENV --> ERL_PRED
    
    CWD --> RLLIB_PRED
    TEST_DATA --> RLLIB_PRED
    
    CWD --> SB3_PRED
    TEST_ENV --> SB3_PRED
    
    ERL_PRED --> ACCOUNT_VALUE
    RLLIB_PRED --> ACCOUNT_VALUE
    SB3_PRED --> ACCOUNT_VALUE
```

Each DRL library implements its own prediction method as shown in [finrl/test.py:50-80]():

- **ElegantRL**: `DRLAgent.DRL_prediction()` with model parameters
- **RLlib**: `DRLAgent.DRL_prediction()` with environment arrays
- **Stable Baselines 3**: `DRLAgent.DRL_prediction_load_from_file()` with environment instance

Sources: [finrl/test.py:11-81](), [finrl/config.py:13-17]()

## Trading and Deployment

The trading stage provides two operational modes: backtesting and paper trading. The mode selection determines whether to run historical simulations or execute live trades through the Alpaca API.

### Trading Mode Selection

```mermaid
graph TD
    TRADE_FUNC["trade() function"]
    MODE_CHECK{"trade_mode parameter"}
    
    BACKTEST_MODE["Backtesting Mode"]
    PAPER_MODE["Paper Trading Mode"]
    
    TEST_CALL["test() function call"]
    ALPACA_INIT["AlpacaPaperTrading initialization"]
    
    ALPACA_RUN["paper_trading.run()"]
    
    TRADE_FUNC --> MODE_CHECK
    MODE_CHECK -->|"backtesting"| BACKTEST_MODE
    MODE_CHECK -->|"paper_trading"| PAPER_MODE
    
    BACKTEST_MODE --> TEST_CALL
    PAPER_MODE --> ALPACA_INIT
    ALPACA_INIT --> ALPACA_RUN
```

### Paper Trading Configuration

Paper trading requires additional API credentials and operational parameters:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `API_KEY` | `finrl.config_private.ALPACA_API_KEY` | Alpaca authentication |
| `API_SECRET` | `finrl.config_private.ALPACA_API_SECRET` | Alpaca authentication |
| `API_BASE_URL` | `finrl.config.ALPACA_API_BASE_URL` | Paper trading endpoint |
| `state_dim` | Calculated from tickers and indicators | Environment state space |
| `action_dim` | Length of ticker list | Environment action space |

The paper trading implementation in [finrl/trade.py:52-72]() initializes `AlpacaPaperTrading` with the following configuration:

```python
paper_trading = AlpacaPaperTrading(
    ticker_list, time_interval, drl_lib, model_name, cwd, net_dim,
    state_dim, action_dim, API_KEY, API_SECRET, API_BASE_URL,
    technical_indicator_list, turbulence_thresh=30, max_stock=1e2
)
```

Sources: [finrl/trade.py:7-78](), [finrl/main.py:108-137]()

## Configuration and Parameters

The pipeline uses centralized configuration through `finrl.config` module, which defines date ranges, model parameters, and system directories.

### Date Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `TRAIN_START_DATE` | "2014-01-06" | Training period start |
| `TRAIN_END_DATE` | "2020-07-31" | Training period end |
| `TEST_START_DATE` | "2020-08-01" | Testing period start |
| `TEST_END_DATE` | "2021-10-01" | Testing period end |
| `TRADE_START_DATE` | "2021-11-01" | Trading period start |
| `TRADE_END_DATE` | "2021-12-01" | Trading period end |

### Directory Structure

The pipeline automatically creates required directories through `check_and_make_directories()`:

- `DATA_SAVE_DIR`: "datasets" - Raw and processed data storage
- `TRAINED_MODEL_DIR`: "trained_models" - Saved model files
- `TENSORBOARD_LOG_DIR`: "tensorboard_log" - Training logs
- `RESULTS_DIR`: "results" - Evaluation results and plots

### Model Parameters

Each DRL library has dedicated parameter sets defined in [finrl/config.py:34-61]():

```python
ERL_PARAMS = {
    "learning_rate": 3e-5, "batch_size": 2048, "gamma": 0.985,
    "net_dimension": 512, "target_step": 5000
}

SAC_PARAMS = {
    "batch_size": 64, "buffer_size": 100000, "learning_rate": 0.0001
}

RLlib_PARAMS = {
    "lr": 5e-5, "train_batch_size": 500, "gamma": 0.99
}
```

Sources: [finrl/config.py:1-77](), [finrl/main.py:54-56]()

## Command Line Interface

The pipeline provides a unified command-line interface through the main entry point, supporting three operational modes.

### Usage Examples

```bash
# Training mode
python main.py --mode=train

# Testing/backtesting mode  
python main.py --mode=test

# Paper trading mode
python main.py --mode=trade
```

The argument parser in [finrl/main.py:33-42]() defines the mode parameter with "train" as the default value. Each mode triggers a different execution path with pre-configured parameters for the DOW 30 stocks using Yahoo Finance data.

### Default Configuration

All three modes use consistent default parameters:

- **Ticker List**: `DOW_30_TICKER` (30 Dow Jones stocks)
- **Data Source**: "yahoofinance"
- **Time Interval**: "1D" (daily data)
- **Technical Indicators**: `INDICATORS` list from config
- **DRL Library**: "elegantrl" 
- **Model**: "ppo" (Proximal Policy Optimization)

Sources: [finrl/main.py:33-148](), [finrl/config_tickers.py]()

---

