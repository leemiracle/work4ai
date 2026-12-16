<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 6 Applications · fetched 2026-11-13 -->

# Applications Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finrl/applications/stock_trading/ensemble_stock_trading.py](finrl/applications/stock_trading/ensemble_stock_trading.py)
- [finrl/applications/stock_trading/fundamental_stock_trading.py](finrl/applications/stock_trading/fundamental_stock_trading.py)
- [finrl/applications/stock_trading/stock_trading.py](finrl/applications/stock_trading/stock_trading.py)
- [finrl/applications/stock_trading/stock_trading_rolling_window.py](finrl/applications/stock_trading/stock_trading_rolling_window.py)
- [finrl/config_tickers.py](finrl/config_tickers.py)
- [finrl/meta/data_processors/func.py](finrl/meta/data_processors/func.py)
- [finrl/meta/preprocessor/example_of_shioaji_api.py](finrl/meta/preprocessor/example_of_shioaji_api.py)
- [finrl/meta/preprocessor/ibkrdownloader.py](finrl/meta/preprocessor/ibkrdownloader.py)
- [finrl/meta/preprocessor/shioajidownloader.py](finrl/meta/preprocessor/shioajidownloader.py)

</details>



## Purpose and Scope

The Applications Layer represents the top-level layer in FinRL's three-layer architecture, containing specific trading strategies and complete end-to-end applications for financial reinforcement learning. This layer implements concrete trading scenarios such as stock trading, portfolio allocation, cryptocurrency trading, and ensemble strategies. Each application integrates data processing, agent training, and trading execution into cohesive workflows.

For information about the underlying DRL algorithms, see [Agents Layer](#2.2). For details about market simulation environments, see [Market Environments Layer](#2.3).

## Applications Layer Architecture

```mermaid
graph TB
    subgraph "Applications Layer"
        ST["stock_trading()"]
        STR["stock_trading_rolling_window()"]
        FST["fundamental_stock_trading()"]
        EST["ensemble_trading()"]
        PA["Portfolio Allocation"]
        CT["Cryptocurrency Trading"]
        HFT["High Frequency Trading"]
        IL["Imitation Learning"]
    end
    
    subgraph "Core Components Used"
        YD["YahooDownloader"]
        FE["FeatureEngineer"]
        STE["StockTradingEnv"]
        DRL["DRLAgent"]
        BS["backtest_stats()"]
        PR["plot_return()"]
    end
    
    subgraph "Configuration"
        CONF["config.py"]
        TICK["config_tickers.py"]
        IND["INDICATORS"]
    end
    
    ST --> YD
    ST --> FE
    ST --> STE
    ST --> DRL
    ST --> BS
    ST --> PR
    
    STR --> YD
    STR --> STE
    STR --> DRL
    
    FST --> YD
    FST --> FE
    FST --> STE
    
    EST --> YD
    EST --> FE
    EST --> STE
    
    ST --> CONF
    ST --> TICK
    ST --> IND
```

**Sources:** [finrl/applications/stock_trading/stock_trading.py:1-331](), [finrl/applications/stock_trading/stock_trading_rolling_window.py:1-450](), [finrl/applications/stock_trading/fundamental_stock_trading.py:1-700](), [finrl/applications/stock_trading/ensemble_stock_trading.py:1-183](), [README.md:79-124]()

## Application Categories

### Stock Trading Applications

The stock trading applications form the core of FinRL's applications layer, providing different approaches to automated stock trading.

| Application | File | Description |
|-------------|------|-------------|
| Basic Stock Trading | `stock_trading.py` | Standard DRL-based stock trading with multiple algorithms |
| Rolling Window Trading | `stock_trading_rolling_window.py` | Time-windowed retraining strategy |
| Fundamental Trading | `fundamental_stock_trading.py` | Incorporates fundamental analysis ratios |
| Ensemble Trading | `ensemble_stock_trading.py` | Multi-agent ensemble strategy |

### Standard Stock Trading Workflow

```mermaid
sequenceDiagram
    participant App as "stock_trading()"
    participant YD as "YahooDownloader"
    participant FE as "FeatureEngineer"
    participant STE as "StockTradingEnv"
    participant DRL as "DRLAgent"
    participant Plot as "plot_return()"
    
    App->>YD: "fetch_data()"
    YD-->>App: "Raw OHLCV data"
    
    App->>FE: "preprocess_data()"
    FE-->>App: "Processed data with indicators"
    
    App->>STE: "StockTradingEnv(df=train_data)"
    STE-->>App: "Training environment"
    
    App->>DRL: "get_model('a2c'|'ppo'|'sac'|'ddpg'|'td3')"
    DRL-->>App: "Initialized model"
    
    App->>DRL: "train_model()"
    DRL-->>App: "Trained model"
    
    App->>DRL: "DRL_prediction()"
    DRL-->>App: "Trading results"
    
    App->>Plot: "plot_return()"
    Plot-->>App: "Performance visualization"
```

**Sources:** [finrl/applications/stock_trading/stock_trading.py:28-304]()

## Key Application Functions

### stock_trading()

The primary stock trading application implements a complete train-test-trade pipeline with support for multiple DRL algorithms.

```python
def stock_trading(
    train_start_date: str,
    train_end_date: str,
    trade_start_date: str,
    trade_end_date: str,
    if_using_a2c: bool = True,
    if_using_ddpg: bool = True,
    if_using_ppo: bool = True,
    if_using_sac: bool = True,
    if_using_td3: bool = True,
):
```

Key features:
- Multi-algorithm support (A2C, DDPG, PPO, SAC, TD3)
- Configurable date ranges for training and trading
- Automated data processing and feature engineering
- Performance comparison against market benchmarks
- Results visualization and statistics

**Sources:** [finrl/applications/stock_trading/stock_trading.py:28-40]()

### Rolling Window Strategy

The rolling window application implements a time-series cross-validation approach where models are retrained periodically on sliding windows of data.

Key components:
- `calc_train_trade_starts_ends_if_rolling()` - Calculates training/trading periods
- `calc_train_trade_data()` - Extracts data for each window
- Dynamic rebalancing with updated initial amounts

**Sources:** [finrl/applications/stock_trading/stock_trading_rolling_window.py:31-44](), [finrl/meta/data_processors/func.py:91-147]()

### Environment Configuration

All applications use standardized environment configuration:

```python
env_kwargs = {
    "hmax": 100,
    "initial_amount": 1000000,
    "num_stock_shares": num_stock_shares,
    "buy_cost_pct": buy_cost_list,
    "sell_cost_pct": sell_cost_list,
    "state_space": state_space,
    "stock_dim": stock_dimension,
    "tech_indicator_list": INDICATORS,
    "action_space": stock_dimension,
    "reward_scaling": 1e-4,
}
```

**Sources:** [finrl/applications/stock_trading/stock_trading.py:89-100]()

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        DOW["DOW_30_TICKER"]
        YF["Yahoo Finance"]
    end
    
    subgraph "Data Processing Pipeline"
        YDL["YahooDownloader.fetch_data()"]
        FEP["FeatureEngineer.preprocess_data()"]
        DS["data_split()"]
    end
    
    subgraph "Feature Engineering"
        TI["Technical Indicators"]
        VIX["VIX Integration"]
        TURB["Turbulence Index"]
    end
    
    subgraph "Environment Setup"
        TD["train_data"]
        TRD["trade_data"]
        STE1["StockTradingEnv(train)"]
        STE2["StockTradingEnv(trade)"]
    end
    
    subgraph "Model Training & Prediction"
        MT["model.train()"]
        MP["DRL_prediction()"]
    end
    
    DOW --> YDL
    YF --> YDL
    YDL --> FEP
    FEP --> TI
    FEP --> VIX
    FEP --> TURB
    TI --> DS
    VIX --> DS
    TURB --> DS
    DS --> TD
    DS --> TRD
    TD --> STE1
    TRD --> STE2
    STE1 --> MT
    STE2 --> MP
```

**Sources:** [finrl/applications/stock_trading/stock_trading.py:47-104](), [finrl/config_tickers.py:7-38]()

## Algorithm Integration

Applications support multiple DRL algorithms through standardized interfaces:

| Algorithm | Parameters | Use Case |
|-----------|------------|----------|
| A2C | Default parameters | Fast training baseline |
| PPO | `n_steps=2048, ent_coef=0.01, learning_rate=0.00025, batch_size=128` | Stable policy optimization |
| SAC | `batch_size=128, buffer_size=100000, learning_rate=0.0001` | Continuous action spaces |
| DDPG | Default parameters | Deterministic policies |
| TD3 | `batch_size=100, buffer_size=1000000, learning_rate=0.001` | Twin delayed DDPG |

**Sources:** [finrl/applications/stock_trading/stock_trading.py:107-179]()

## Performance Analysis and Visualization

Applications include comprehensive performance analysis capabilities:

### Backtesting Framework

```mermaid
graph LR
    subgraph "Performance Metrics"
        BS["backtest_stats()"]
        GB["get_baseline()"]
        PR["plot_return()"]
    end
    
    subgraph "Comparison Benchmarks"
        DJI["^DJI (Dow Jones)"]
        SPY["^GSPC (S&P 500)"]
        NDX["^NDX (NASDAQ)"]
    end
    
    subgraph "Outputs"
        CSV["result.csv"]
        PNG["performance plots"]
        STATS["performance statistics"]
    end
    
    BS --> STATS
    GB --> DJI
    GB --> SPY
    GB --> NDX
    PR --> PNG
    STATS --> CSV
```

**Sources:** [finrl/applications/stock_trading/stock_trading.py:241-302]()

### Output Management

Applications provide configurable output options:
- `if_store_actions` - Save trading actions to CSV
- `if_store_result` - Save performance results
- Automated plot generation with date formatting
- Statistical analysis including Sharpe ratio, returns, and volatility

**Sources:** [finrl/applications/stock_trading/stock_trading.py:233-302]()

## Configuration and Extensibility

### Ticker Configuration

Applications use predefined ticker lists from `config_tickers.py`:
- `DOW_30_TICKER` - Dow Jones 30 constituents
- `NAS_100_TICKER` - NASDAQ 100 constituents  
- `SP_500_TICKER` - S&P 500 constituents
- International market tickers (HSI, SSE, CAC, DAX, etc.)

**Sources:** [finrl/config_tickers.py:7-1432]()

### Technical Indicators

Standard technical indicators used across applications:
- `INDICATORS` from config including MACD, RSI, Bollinger Bands
- VIX integration for market volatility
- Turbulence index for risk assessment

**Sources:** [finrl/applications/stock_trading/stock_trading.py:50-56]()

---

