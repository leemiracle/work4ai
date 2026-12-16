<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 8 Configuration · fetched 2026-11-13 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/__main__.py](finrl/__main__.py)
- [finrl/config.py](finrl/config.py)
- [finrl/config_private.py](finrl/config_private.py)
- [finrl/main.py](finrl/main.py)

</details>



This document covers FinRL's system configuration architecture, including the main entry point interface, configuration files, and operational parameters. The configuration system provides centralized management of system settings, model parameters, and operational modes through a command-line interface and structured configuration files.

For information about installation and environment setup, see [Installation and Setup](#7). For details about the training-testing-trading workflow that these configurations enable, see [Train-Test-Trade Pipeline](#5).

## Main Entry Point System

FinRL provides a unified command-line interface through `main.py` that serves as the primary entry point for all system operations. The interface supports three operational modes: training, testing, and trading.

### Command-Line Interface Architecture

```mermaid
graph TD
    CLI["python main.py --mode=MODE"]
    
    subgraph "Argument Processing"
        PARSER["build_parser()"]
        ARGS["ArgumentParser"]
        MODE_ARG["--mode argument"]
    end
    
    subgraph "Directory Management"
        CHECK["check_and_make_directories()"]
        DATA_DIR["DATA_SAVE_DIR"]
        MODEL_DIR["TRAINED_MODEL_DIR"] 
        LOG_DIR["TENSORBOARD_LOG_DIR"]
        RESULTS_DIR["RESULTS_DIR"]
    end
    
    subgraph "Mode Dispatch"
        TRAIN_MODE["mode == 'train'"]
        TEST_MODE["mode == 'test'"]
        TRADE_MODE["mode == 'trade'"]
    end
    
    subgraph "Function Imports"
        TRAIN_FUNC["from finrl import train"]
        TEST_FUNC["from finrl import test"]
        TRADE_FUNC["from finrl import trade"]
    end
    
    CLI --> PARSER
    PARSER --> ARGS
    ARGS --> MODE_ARG
    MODE_ARG --> CHECK
    
    CHECK --> DATA_DIR
    CHECK --> MODEL_DIR
    CHECK --> LOG_DIR
    CHECK --> RESULTS_DIR
    
    CHECK --> TRAIN_MODE
    CHECK --> TEST_MODE
    CHECK --> TRADE_MODE
    
    TRAIN_MODE --> TRAIN_FUNC
    TEST_MODE --> TEST_FUNC
    TRADE_MODE --> TRADE_FUNC
```

Sources: [finrl/main.py:33-56](), [finrl/main.py:58-82](), [finrl/main.py:82-104](), [finrl/main.py:105-137]()

The main entry point system implements several key functions:

| Function | Purpose | File Location |
|----------|---------|---------------|
| `build_parser()` | Creates ArgumentParser with mode selection | [finrl/main.py:33-42]() |
| `check_and_make_directories()` | Ensures required directories exist | [finrl/main.py:45-48]() |
| `main()` | Primary dispatch logic for different modes | [finrl/main.py:51-140]() |

### Operational Modes

The system supports three distinct operational modes, each with specific configuration requirements:

#### Training Mode
When `--mode=train` is specified, the system:
- Imports the training function from `finrl.train`
- Configures `StockTradingEnv` as the environment
- Uses ElegantRL library with PPO algorithm by default
- Applies training date range from configuration

#### Testing Mode  
When `--mode=test` is specified, the system:
- Imports the testing function from `finrl.test`
- Uses the same environment and model configuration as training
- Applies testing date range for backtesting evaluation
- Returns account value performance metrics

#### Trading Mode
When `--mode=trade` is specified, the system:
- Requires private API credentials from `config_private.py`
- Enables paper trading mode with Alpaca integration
- Includes VIX volatility indicator processing
- Calculates state and action dimensions dynamically

Sources: [finrl/main.py:58-81](), [finrl/main.py:82-104](), [finrl/main.py:105-137]()

## Configuration File Structure

FinRL's configuration system is organized into multiple files that handle different aspects of system configuration.

### Core Configuration (`config.py`)

```mermaid
graph TB
    subgraph "Directory Configuration"
        DATA_SAVE["DATA_SAVE_DIR = 'datasets'"]
        TRAINED_MODEL["TRAINED_MODEL_DIR = 'trained_models'"]
        TENSORBOARD["TENSORBOARD_LOG_DIR = 'tensorboard_log'"]
        RESULTS["RESULTS_DIR = 'results'"]
    end
    
    subgraph "Date Range Configuration"
        TRAIN_DATES["TRAIN_START_DATE = '2014-01-06'<br/>TRAIN_END_DATE = '2020-07-31'"]
        TEST_DATES["TEST_START_DATE = '2020-08-01'<br/>TEST_END_DATE = '2021-10-01'"]
        TRADE_DATES["TRADE_START_DATE = '2021-11-01'<br/>TRADE_END_DATE = '2021-12-01'"]
    end
    
    subgraph "Technical Indicators"
        INDICATORS["INDICATORS = [<br/>'macd', 'boll_ub', 'boll_lb',<br/>'rsi_30', 'cci_30', 'dx_30',<br/>'close_30_sma', 'close_60_sma']"]
    end
    
    subgraph "Model Parameters"
        A2C["A2C_PARAMS"]
        PPO["PPO_PARAMS"]
        DDPG["DDPG_PARAMS"]
        TD3["TD3_PARAMS"]
        SAC["SAC_PARAMS"]
        ERL["ERL_PARAMS"]
        RLLIB["RLlib_PARAMS"]
    end
    
    subgraph "Market Configuration"
        TIMEZONES["TIME_ZONE_SHANGHAI<br/>TIME_ZONE_USEASTERN<br/>TIME_ZONE_PARIS<br/>TIME_ZONE_BERLIN<br/>TIME_ZONE_JAKARTA"]
        API_ENDPOINTS["ALPACA_API_BASE_URL<br/>BINANCE_BASE_URL"]
    end
```

Sources: [finrl/config.py:1-77]()

### Directory and Path Management

The configuration system defines standard directory structures for different types of data:

| Directory Constant | Default Value | Purpose |
|-------------------|---------------|---------|
| `DATA_SAVE_DIR` | `"datasets"` | Downloaded and processed market data |
| `TRAINED_MODEL_DIR` | `"trained_models"` | Saved model checkpoints and weights |
| `TENSORBOARD_LOG_DIR` | `"tensorboard_log"` | Training metrics and visualization logs |
| `RESULTS_DIR` | `"results"` | Test results and performance analysis |

### Date Range Configuration

The system uses standardized date ranges that separate training, testing, and trading phases:

```mermaid
timeline
    title "Default Date Configuration Timeline"
    
    section Training Phase
        2014-01-06 : TRAIN_START_DATE
        2020-07-31 : TRAIN_END_DATE
        
    section Testing Phase  
        2020-08-01 : TEST_START_DATE
        2021-10-01 : TEST_END_DATE
        
    section Trading Phase
        2021-11-01 : TRADE_START_DATE
        2021-12-01 : TRADE_END_DATE
```

Sources: [finrl/config.py:9-17]()

### Model Hyperparameters

The configuration includes predefined hyperparameter sets for different DRL algorithms:

| Algorithm | Key Parameters | Configuration Constant |
|-----------|----------------|----------------------|
| A2C | `n_steps=5`, `ent_coef=0.01`, `learning_rate=0.0007` | `A2C_PARAMS` |
| PPO | `n_steps=2048`, `batch_size=64`, `learning_rate=0.00025` | `PPO_PARAMS` |
| DDPG | `batch_size=128`, `buffer_size=50000`, `learning_rate=0.001` | `DDPG_PARAMS` |
| TD3 | `batch_size=100`, `buffer_size=1000000`, `learning_rate=0.001` | `TD3_PARAMS` |
| SAC | `batch_size=64`, `buffer_size=100000`, `ent_coef=auto_0.1` | `SAC_PARAMS` |
| ElegantRL | `learning_rate=3e-5`, `gamma=0.985`, `net_dimension=512` | `ERL_PARAMS` |
| RLlib | `lr=5e-5`, `train_batch_size=500`, `gamma=0.99` | `RLlib_PARAMS` |

Sources: [finrl/config.py:34-61]()

## Environment and Operational Parameters

### Technical Indicators Configuration

The system uses a predefined set of technical indicators based on the `stockstats` library:

```python
INDICATORS = [
    "macd",        # Moving Average Convergence Divergence
    "boll_ub",     # Bollinger Upper Band
    "boll_lb",     # Bollinger Lower Band
    "rsi_30",      # 30-period Relative Strength Index
    "cci_30",      # 30-period Commodity Channel Index
    "dx_30",       # 30-period Directional Movement Index
    "close_30_sma", # 30-period Simple Moving Average
    "close_60_sma", # 60-period Simple Moving Average
]
```

Sources: [finrl/config.py:21-30]()

### Time Zone and Market Configuration

The configuration supports multiple international markets through timezone definitions:

| Market | Time Zone Constant | Description |
|--------|-------------------|-------------|
| Asian Markets | `TIME_ZONE_SHANGHAI` | Hang Seng HSI, SSE, CSI |
| US Markets | `TIME_ZONE_USEASTERN` | Dow, Nasdaq, S&P 500 |
| European Markets | `TIME_ZONE_PARIS`, `TIME_ZONE_BERLIN` | CAC, DAX, TECDAX |
| Other Markets | `TIME_ZONE_JAKARTA` | LQ45 |

Sources: [finrl/config.py:63-70]()

### API and Data Source Configuration

The system includes configuration for external data sources and trading APIs:

| Service | Configuration | Default Value |
|---------|---------------|---------------|
| Alpaca Paper Trading | `ALPACA_API_BASE_URL` | `"https://paper-api.alpaca.markets"` |
| Binance Data | `BINANCE_BASE_URL` | `"https://data.binance.vision/"` |
| Alpaca API Keys | `ALPACA_API_KEY`, `ALPACA_API_SECRET` | `"xxx"` (placeholder) |

Sources: [finrl/config.py:73-77]()

## Security and Private Configuration

### Private API Key Management

The system separates sensitive configuration into `config_private.py` to prevent accidental exposure of API credentials:

```mermaid
graph LR
    subgraph "Public Configuration"
        CONFIG["config.py"]
        PLACEHOLDER["ALPACA_API_KEY = 'xxx'"]
    end
    
    subgraph "Private Configuration"
        PRIVATE["config_private.py"]
        REAL_KEYS["ALPACA_API_KEY = 'actual_key'<br/>ALPACA_API_SECRET = 'actual_secret'"]
    end
    
    subgraph "Runtime Import"
        MAIN["main.py"]
        IMPORT_CHECK["try:<br/>    from config_private import keys<br/>except ImportError:<br/>    raise FileNotFoundError"]
    end
    
    CONFIG --> PLACEHOLDER
    PRIVATE --> REAL_KEYS
    MAIN --> IMPORT_CHECK
    IMPORT_CHECK --> PRIVATE
```

Sources: [finrl/config_private.py:1-5](), [finrl/main.py:108-113]()

The trading mode specifically requires private API credentials and will raise a `FileNotFoundError` if `config_private.py` is not properly configured with actual API keys.

### Module Entry Point

The system provides a Python module entry point through `__main__.py` that allows execution via `python -m finrl`:

```python
from finrl.main import main

if __name__ == "__main__":
    raise SystemExit(main())
```

Sources: [finrl/__main__.py:1-6]()

This enables both direct script execution (`python main.py --mode=train`) and module execution (`python -m finrl --mode=train`) with identical functionality.

---

