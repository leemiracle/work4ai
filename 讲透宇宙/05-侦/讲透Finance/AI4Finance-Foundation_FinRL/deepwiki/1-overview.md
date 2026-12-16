<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/faq.rst](docs/source/faq.rst)
- [docs/source/finrl_meta/Benchmark.rst](docs/source/finrl_meta/Benchmark.rst)
- [docs/source/finrl_meta/Data_layer.rst](docs/source/finrl_meta/Data_layer.rst)
- [docs/source/finrl_meta/Environment_layer.rst](docs/source/finrl_meta/Environment_layer.rst)
- [docs/source/finrl_meta/background.rst](docs/source/finrl_meta/background.rst)
- [docs/source/finrl_meta/overview.rst](docs/source/finrl_meta/overview.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/reference/publication.md](docs/source/reference/publication.md)
- [docs/source/reference/publication.rst](docs/source/reference/publication.rst)
- [docs/source/reference/reference.md](docs/source/reference/reference.md)
- [docs/source/start/first_glance.rst](docs/source/start/first_glance.rst)
- [docs/source/start/introduction.rst](docs/source/start/introduction.rst)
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



FinRL is **the first open-source framework for financial reinforcement learning**, providing a comprehensive platform for developing, testing, and deploying Deep Reinforcement Learning (DRL) trading strategies in quantitative finance. The framework implements a modular three-layer architecture that separates market environments, DRL agents, and trading applications, enabling practitioners to automate trading across multiple asset classes and market conditions.

FinRL addresses the key challenges in applying DRL to finance by providing market environments that incorporate realistic trading frictions, standardized interfaces to multiple DRL libraries, and a systematic training-testing-trading pipeline that bridges the simulation-to-reality gap.

## Overall System Architecture

FinRL implements a comprehensive ecosystem with multiple interconnected components:

**FinRL System Architecture**
```mermaid
graph TB
    subgraph "FinRL Core Framework"
        MAIN["finrl/main.py<br/>Entry Point & Mode Dispatch"]
        CONFIG["finrl/config.py<br/>System Configuration"]
        CORE["FinRL Core Library"]
    end
    
    subgraph "Three-Layer Architecture"
        DATA["Data Layer<br/>Data Processors & Sources"]
        ENV["Environment Layer<br/>Trading Environments"]
        AGENT["Agent Layer<br/>DRL Algorithms"]
    end
    
    subgraph "DRL Integration"
        ELEGANT["ElegantRL"]
        SB3["Stable Baselines 3"]
        RLLIB["Ray RLlib"]
    end
    
    subgraph "Data Sources"
        YAHOO["Yahoo Finance"]
        ALPACA["Alpaca API"]
        WRDS["WRDS"]
        SINOPAC["Sinopac"]
        TUSHARE["Tushare"]
    end
    
    subgraph "Trading Environments"
        STOCK_ENV["StockTradingEnv"]
        PORTFOLIO_ENV["PortfolioEnv"]
        CRYPTO_ENV["CryptoEnv"]
        PAPER_TRADING["PaperTradingAlpaca"]
    end
    
    subgraph "Applications & Workflows"
        TRAIN["train.py"]
        TEST["test.py"]
        TRADE["trade.py"]
        APPLICATIONS["Stock Trading Applications"]
    end

    MAIN --> TRAIN
    MAIN --> TEST  
    MAIN --> TRADE
    CONFIG --> MAIN
    
    DATA --> ENV
    ENV --> AGENT
    
    DATA --> YAHOO
    DATA --> ALPACA
    DATA --> WRDS
    DATA --> SINOPAC
    DATA --> TUSHARE
    
    AGENT --> ELEGANT
    AGENT --> SB3
    AGENT --> RLLIB
    
    ENV --> STOCK_ENV
    ENV --> PORTFOLIO_ENV
    ENV --> CRYPTO_ENV
    ENV --> PAPER_TRADING
    
    TRAIN --> APPLICATIONS
    TEST --> APPLICATIONS
    TRADE --> APPLICATIONS
    
    CORE --> DATA
    CORE --> ENV
    CORE --> AGENT
```

Sources: [README.md:68-124](), [finrl/main.py](), [finrl/config.py]()

## Three-Layer Architecture

FinRL follows a layered structure that separates data processing, environment simulation, and agent algorithms:

**Three-Layer Architecture Detail**
```mermaid
graph TB
    subgraph "Applications Layer"
        subgraph "finrl/applications/"
            STOCK_TRADING["stock_trading/<br/>• stock_trading.py<br/>• rolling_window.py<br/>• ensemble_strategy.py"]
            PORTFOLIO["portfolio_allocation/"]
            CRYPTO["cryptocurrency_trading/"]
            HFT["high_frequency_trading/"]
        end
    end
    
    subgraph "Agents Layer"
        subgraph "finrl/agents/"
            SB3_AGENTS["stablebaselines3/<br/>• DRLAgent<br/>• models.py"]
            ERL_AGENTS["elegantrl/<br/>• AgentPPO<br/>• AgentSAC<br/>• AgentDDPG"]
            RLLIB_AGENTS["rllib/<br/>• RLlib integrations"]
        end
    end
    
    subgraph "Meta Layer (Environments & Data)"
        subgraph "finrl/meta/"
            ENV_STOCK["env_stock_trading/<br/>• StockTradingEnv<br/>• env_stocktrading.py"]
            ENV_PORTFOLIO["env_portfolio_allocation/"]
            ENV_CRYPTO["env_cryptocurrency_trading/"]
            DATA_PROC["data_processors/<br/>• YahooDownloader<br/>• AlpacaProcessor"]
            PREPROC["preprocessor/<br/>• FeatureEngineer<br/>• data_split"]
        end
    end
    
    STOCK_TRADING --> SB3_AGENTS
    PORTFOLIO --> ERL_AGENTS
    CRYPTO --> RLLIB_AGENTS
    
    SB3_AGENTS --> ENV_STOCK
    ERL_AGENTS --> ENV_PORTFOLIO
    RLLIB_AGENTS --> ENV_CRYPTO
    
    ENV_STOCK --> DATA_PROC
    ENV_PORTFOLIO --> DATA_PROC
    ENV_CRYPTO --> PREPROC
```

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Applications** | End-to-end trading strategies | `stock_trading.py`, `ensemble_stock_trading.py` |
| **Agents** | DRL algorithm implementations | `DRLAgent`, `models.py`, ElegantRL integrations |
| **Meta** | Market environments and data | `StockTradingEnv`, `YahooDownloader`, `FeatureEngineer` |

Sources: [README.md:79-112](), [docs/source/finrl_meta/overview.rst:9-18]()

## Design Principles

FinRL follows key design principles that ensure modularity, scalability, and practical deployment:

| Principle | Description | Implementation |
|-----------|-------------|----------------|
| **Plug-and-Play (PnP)** | Modular components handle different markets | Separate environments for T0 vs T+1 markets, unified `DRLAgent` interface |
| **Completeness** | Universal support for multiple markets and data sources | `YahooDownloader`, `AlpacaProcessor`, `WrdsProcessor` APIs |
| **Parameter Flexibility** | Avoid hard-coded parameters | Configurable through `finrl/config.py` and `env_kwargs` |
| **Sim-Real Gap Closure** | Training-testing-trading pipeline | `train.py` → `test.py` → `trade.py` workflow |
| **Efficient Data Sampling** | Accelerated data processing | Multi-processing support, vectorized environments |
| **Transparency** | Virtual environment invisible to upper layers | OpenAI Gym-style interfaces in `StockTradingEnv` |
| **Extensibility** | Inheritance-based design | Easy addition via `data_processors`, new environment classes |

### DataOps Paradigm

FinRL implements a DataOps approach for continuous data pipeline management:

1. **Task Planning**: Stock trading, portfolio allocation, cryptocurrency trading
2. **Data Processing**: Automated data accessing, cleaning, and feature engineering via `FeatureEngineer`
3. **Training-Testing-Trading**: DRL agent participation through standardized pipeline
4. **Performance Monitoring**: Comparison with baseline strategies using `backtest_stats`

Sources: [docs/source/start/introduction.rst:10-18](), [docs/source/finrl_meta/overview.rst:20-34]()

## Train-Test-Trade Pipeline

FinRL implements a systematic three-stage workflow that addresses information leakage and ensures realistic performance evaluation:

**Train-Test-Trade Workflow**
```mermaid
graph LR
    subgraph "Data Processing Stage"
        DS["Data Sources<br/>Yahoo, Alpaca, etc."]
        DP["Data Processors<br/>YahooDownloader, etc."]
        FE["Feature Engineering<br/>Technical Indicators, VIX"]
        SPLIT["Data Split<br/>train/test/trade periods"]
    end
    
    subgraph "Training Stage"
        ENV_TRAIN["StockTradingEnv<br/>Training Mode"]
        DRL_TRAIN["DRL Agent Training<br/>PPO, SAC, etc."]
        MODEL["Trained Model<br/>Saved to disk"]
    end
    
    subgraph "Testing Stage"
        ENV_TEST["StockTradingEnv<br/>Testing Mode"]
        DRL_TEST["DRL Agent Prediction<br/>Backtesting"]
        METRICS["Performance Metrics<br/>Sharpe, Returns, etc."]
    end
    
    subgraph "Trading Stage"
        ENV_TRADE["Live Environment<br/>Paper/Live Trading"]
        DRL_TRADE["DRL Agent Execution<br/>Real-time decisions"]
        ORDERS["Order Execution<br/>Alpaca API"]
    end
    
    DS --> DP
    DP --> FE
    FE --> SPLIT
    
    SPLIT --> ENV_TRAIN
    ENV_TRAIN --> DRL_TRAIN
    DRL_TRAIN --> MODEL
    
    MODEL --> DRL_TEST
    SPLIT --> ENV_TEST
    ENV_TEST --> DRL_TEST
    DRL_TEST --> METRICS
    
    MODEL --> DRL_TRADE
    ENV_TRADE --> DRL_TRADE
    DRL_TRADE --> ORDERS
```

### Pipeline Implementation

The pipeline is controlled through `finrl/main.py` with three operational modes:

```python
# Training mode - develops DRL models
python main.py --mode=train

# Testing mode - backtests on historical data  
python main.py --mode=test

# Trading mode - deploys in live/paper trading
python main.py --mode=trade
```

### Key Pipeline Benefits

- **Information Leakage Prevention**: Strict temporal separation between training/testing/trading periods
- **Standardized Evaluation**: Consistent performance metrics across different algorithms
- **Seamless Deployment**: Direct transition from backtesting to live trading

Sources: [docs/source/finrl_meta/overview.rst:36-46](), [finrl/applications/stock_trading/stock_trading.py:28-331]()

## DRL Agent Ecosystem

FinRL provides a unified interface to multiple DRL libraries through the `DRLAgent` framework:

**DRL Agent Integration**
```mermaid
graph TD
    subgraph "DRL Library Abstraction Layer"
        DRLAGENT["DRLAgent Interface<br/>Unified API"]
        ENSEMBLE["DRLEnsembleAgent<br/>Multi-model strategy"]
    end
    
    subgraph "ElegantRL Integration"
        ERL_AGENT["ElegantRL DRLAgent"]
        ERL_ALGOS["AgentPPO, AgentSAC<br/>AgentDDPG, AgentTD3"]
        ERL_CONFIG["ElegantRL Config"]
    end
    
    subgraph "Stable Baselines 3 Integration"
        SB3_AGENT["SB3 DRLAgent"]
        SB3_ALGOS["PPO, SAC, A2C<br/>DDPG, TD3"]
        SB3_MODELS["SB3 Model Loading"]
    end
    
    subgraph "RLlib Integration"
        RLLIB_AGENT["RLlib DRLAgent"]
        RLLIB_ALGOS["PPOTrainer<br/>Various Trainers"]
        RLLIB_CONFIG["RLlib Config"]
    end
    
    subgraph "Common Environment Interface"
        STOCK_ENV["StockTradingEnv<br/>OpenAI Gym Style"]
        PORTFOLIO_ENV["PortfolioOptimizationEnv"]
        MULTI_ENV["Multiple Environment Types"]
    end
    
    DRLAGENT --> ERL_AGENT
    DRLAGENT --> SB3_AGENT
    DRLAGENT --> RLLIB_AGENT
    
    ERL_AGENT --> ERL_ALGOS
    ERL_AGENT --> ERL_CONFIG
    
    SB3_AGENT --> SB3_ALGOS
    SB3_AGENT --> SB3_MODELS
    
    RLLIB_AGENT --> RLLIB_ALGOS
    RLLIB_AGENT --> RLLIB_CONFIG
    
    ERL_ALGOS --> STOCK_ENV
    SB3_ALGOS --> STOCK_ENV
    RLLIB_ALGOS --> STOCK_ENV
    
    STOCK_ENV --> PORTFOLIO_ENV
    STOCK_ENV --> MULTI_ENV
    
    ENSEMBLE --> ERL_AGENT
    ENSEMBLE --> SB3_AGENT
    ENSEMBLE --> RLLIB_AGENT
```

### Supported DRL Algorithms

| Library | Algorithms | Key Features |
|---------|------------|--------------|
| **Stable Baselines3** | A2C, PPO, SAC, TD3, DDPG | Mature implementations, extensive documentation |
| **ElegantRL** | AgentPPO, AgentSAC, AgentDDPG | High performance, GPU acceleration |
| **RLlib** | PPOTrainer, various trainers | Distributed training, Ray integration |

### Usage Example

```python
from finrl.agents.stablebaselines3.models import DRLAgent

# Initialize agent with environment
agent = DRLAgent(env=env_train)

# Get specific model with hyperparameters
model_ppo = agent.get_model("ppo", model_kwargs=PPO_PARAMS)

# Train the model
trained_ppo = agent.train_model(model=model_ppo, total_timesteps=50000)

# Make predictions
result, actions = DRLAgent.DRL_prediction(model=trained_ppo, environment=env_trade)
```

Sources: [finrl/agents/stablebaselines3/models.py](), [finrl/applications/stock_trading/stock_trading.py:107-117](), [docs/source/faq.rst:107-109]()

## Data Sources and Market Coverage

FinRL supports comprehensive data access across multiple markets and asset classes:

| Data Source | Coverage | Frequency | Key Features |
|-------------|----------|-----------|--------------|
| **Yahoo Finance** | Global stocks, ETFs | 1min-1day | Free, via `YahooDownloader` |
| **Alpaca** | US stocks, ETFs | 1min | Real-time, paper trading via `AlpacaProcessor` |
| **WRDS** | US securities | 1ms | Institutional research, high-frequency data |
| **Sinopac** | Taiwan securities | 1min | Asian markets via `SinopacDownloader` |
| **Tushare** | Chinese securities | 1min | A-share market data |
| **Binance/CCXT** | Cryptocurrencies | 1s-1day | Digital asset trading |

### Supported Trading Environments

**Market Environment Types**
```mermaid
graph TB
    subgraph "Trading Environments"
        subgraph "Stock Trading"
            STOCK_STD["StockTradingEnv<br/>Standard trading"]
            STOCK_CASH["StockTradingEnvCashpenalty<br/>Cash management penalties"]
            STOCK_STOP["StockTradingEnvStopLoss<br/>Risk management"]
        end
        
        subgraph "Portfolio & Asset Allocation"
            PORTFOLIO["PortfolioEnv<br/>Allocation optimization"]
            CRYPTO["CryptoEnv<br/>Cryptocurrency trading"]
        end
        
        subgraph "Live Trading"
            PAPER["PaperTradingAlpaca<br/>Simulated live trading"]
            LIVE_TRADE["Live Trading APIs"]
        end
    end
    
    subgraph "Environment Features"
        STATE["State Space<br/>Market data + indicators"]
        ACTION["Action Space<br/>Buy/Sell/Hold decisions"]
        REWARD["Reward Function<br/>Portfolio value changes"]
        FRICTION["Market Frictions<br/>Transaction costs, slippage"]
    end
    
    STOCK_STD --> STATE
    PORTFOLIO --> ACTION
    CRYPTO --> REWARD
    PAPER --> FRICTION
```

### Performance Evaluation Metrics

FinRL provides comprehensive backtesting through `backtest_stats` function:

- **Returns**: Cumulative, annualized, daily returns
- **Risk Metrics**: Sharpe ratio, Calmar ratio, maximum drawdown
- **Volatility**: Annualized volatility, daily volatility
- **Benchmark Comparison**: S&P 500, Dow Jones, Buy-and-Hold strategies

Sources: [README.md:126-184](), [finrl/meta/preprocessor/yahoodownloader.py](), [docs/source/faq.rst:55-61]()

## Entry Point and Configuration

The framework provides a unified entry point through `main.py` with configurable execution modes:

```python
# Training mode
python main.py --mode=train

# Testing/backtesting mode  
python main.py --mode=test

# Live/paper trading mode
python main.py --mode=trade
```

Configuration parameters are managed through [finrl/config.py]() and [finrl/config_tickers.py](), including data directories, API credentials, model parameters, and trading dates.

Sources: [docs/source/start/quick_start.rst:6-149]()

## Research Foundation

FinRL is backed by extensive academic research with publications in top-tier conferences including NeurIPS, ICAIF, and ICML. The framework has been cited in numerous academic papers and serves as a benchmark platform for quantitative finance research. Key contributions include ensemble trading strategies, portfolio management techniques, and multi-agent reinforcement learning approaches.

Sources: [docs/source/reference/publication.rst:1-54](), [docs/source/start/introduction.rst:22-30]()

---

