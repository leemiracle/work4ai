# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer_guide/contributing.rst](docs/source/developer_guide/contributing.rst)
- [docs/source/developer_guide/file_architecture.rst](docs/source/developer_guide/file_architecture.rst)
- [docs/source/finrl_meta/Benchmark.rst](docs/source/finrl_meta/Benchmark.rst)
- [docs/source/finrl_meta/Data_layer.rst](docs/source/finrl_meta/Data_layer.rst)
- [docs/source/finrl_meta/Environment_layer.rst](docs/source/finrl_meta/Environment_layer.rst)
- [docs/source/finrl_meta/background.rst](docs/source/finrl_meta/background.rst)
- [docs/source/finrl_meta/overview.rst](docs/source/finrl_meta/overview.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/start/quick_start.rst](docs/source/start/quick_start.rst)
- [finrl/README.md](finrl/README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of FinRL's system architecture, focusing on its three-layer design pattern and modular structure. It explains how the framework organizes components across data processing, trading environments, and reinforcement learning agents to create a unified platform for financial reinforcement learning research and applications.

For detailed information about specific components, see [Data Layer](#2), [Environment Layer](#3), and [Agent Layer](#4). For the operational workflow, see [Train-Test-Trade Pipeline](#5).

## Three-Layer Architecture Overview

FinRL follows a layered architecture pattern that separates concerns into three distinct layers, each with well-defined responsibilities and interfaces.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Data Layer"
        DataProcessor["DataProcessor"]
        YahooDownloader["YahooDownloader"]
        AlpacaProcessor["AlpacaProcessor"] 
        WrdsProcessor["WrdsProcessor"]
        TushareDownloader["TushareDownloader"]
        FeatureEngineering["Feature Engineering<br/>(Technical Indicators)"]
    end
    
    subgraph "Environment Layer"
        StockTradingEnv["StockTradingEnv"]
        PortfolioEnv["PortfolioEnv"] 
        CryptoEnv["CryptoEnv"]
        PaperTradingEnv["PaperTradingAlpaca"]
        OpenAIGym["OpenAI Gym Interface"]
    end
    
    subgraph "Agent Layer"
        DRLAgent["DRLAgent"]
        ElegantRLAgent["ElegantRL Agents"]
        StableBaselines3["Stable Baselines 3"]
        RLlibAgent["RLlib Agents"]
        EnsembleAgent["DRLEnsembleAgent"]
    end
    
    subgraph "Core Pipeline"
        MainPy["main.py"]
        TrainPy["train.py"]
        TestPy["test.py"] 
        TradePy["trade.py"]
        ConfigPy["config.py"]
    end
    
    DataProcessor --> StockTradingEnv
    YahooDownloader --> DataProcessor
    AlpacaProcessor --> DataProcessor
    WrdsProcessor --> DataProcessor
    TushareDownloader --> DataProcessor
    FeatureEngineering --> StockTradingEnv
    
    StockTradingEnv --> DRLAgent
    PortfolioEnv --> DRLAgent
    CryptoEnv --> DRLAgent
    PaperTradingEnv --> DRLAgent
    OpenAIGym --> StockTradingEnv
    
    DRLAgent --> ElegantRLAgent
    DRLAgent --> StableBaselines3
    DRLAgent --> RLlibAgent
    EnsembleAgent --> ElegantRLAgent
    EnsembleAgent --> StableBaselines3
    EnsembleAgent --> RLlibAgent
    
    MainPy --> TrainPy
    MainPy --> TestPy
    MainPy --> TradePy
    ConfigPy --> MainPy
    
    TrainPy --> DRLAgent
    TestPy --> DRLAgent
    TradePy --> DRLAgent
```

Sources: [docs/source/finrl_meta/overview.rst:15-18](), [finrl/README.md:1-35]()

### Layer Responsibilities

| Layer | Purpose | Key Components | Interface |
|-------|---------|----------------|-----------|
| **Data Layer** | Data acquisition, cleaning, feature engineering | `DataProcessor`, data downloaders, technical indicators | Unified data processing API |
| **Environment Layer** | Market simulation, trading logic | `StockTradingEnv`, specialized environments | OpenAI Gym interface |
| **Agent Layer** | DRL algorithms, model training/inference | `DRLAgent`, library integrations | Unified agent interface |

## File Structure Mapping

The codebase organization directly reflects the three-layer architecture through its folder structure.

### Directory Structure Diagram

```mermaid
graph TB
    subgraph "finrl/"
        MainFiles["main.py<br/>train.py<br/>test.py<br/>trade.py<br/>config.py"]
        
        subgraph "applications/"
            StockTradingApp["stock_trading/"]
            PortfolioApp["portfolio_allocation/"]
            CryptoApp["cryptocurrency_trading/"]
            HFTApp["high_frequency_trading/"]
        end
        
        subgraph "agents/ (Agent Layer)"
            ElegantRLDir["elegantrl/"]
            StableBaselines3Dir["stablebaseline3/"]
            RLlibDir["rllib/"]
        end
        
        subgraph "meta/ (Data + Environment Layers)"
            DataProcessors["data_processors/"]
            EnvStock["env_stock_trading/"]
            EnvPortfolio["env_portfolio_allocation/"]
            EnvCrypto["env_cryptocurrency_trading/"]
            Preprocessor["preprocessor/"]
            DataProcessorPy["data_processor.py"]
            MetaConfig["finrl_meta_config.py"]
        end
    end
    
    MainFiles --> StockTradingApp
    MainFiles --> PortfolioApp
    MainFiles --> CryptoApp
    MainFiles --> HFTApp
    
    MainFiles --> ElegantRLDir
    MainFiles --> StableBaselines3Dir
    MainFiles --> RLlibDir
    
    DataProcessors --> EnvStock
    DataProcessors --> EnvPortfolio
    DataProcessors --> EnvCrypto
    Preprocessor --> DataProcessors
    DataProcessorPy --> DataProcessors
    MetaConfig --> DataProcessors
    
    ElegantRLDir --> EnvStock
    StableBaselines3Dir --> EnvStock
    RLlibDir --> EnvStock
```

Sources: [finrl/README.md:8-35](), [docs/source/developer_guide/file_architecture.rst:9-36]()

## Design Principles

### 1. Modularity and Transparency

The layered structure enables modular development where each layer has clear responsibilities and interfaces. Components within each layer can be replaced or extended without affecting other layers.

**Key Implementation:**
- Data processors implement unified interfaces in [finrl/meta/data_processor.py]()
- Environments follow OpenAI Gym standards
- Agents use standardized training/testing APIs

### 2. Plug-and-Play Architecture

Different DRL libraries can be seamlessly integrated through the unified `DRLAgent` interface, allowing fair comparison of algorithms on the same environments.

**Supported Libraries:**
- ElegantRL: [finrl/agents/elegantrl/]()
- Stable Baselines 3: [finrl/agents/stablebaseline3/]()  
- RLlib: [finrl/agents/rllib/]()

### 3. DataOps Paradigm

Automated data engineering pipeline supporting continuous data processing and feature engineering.

```mermaid
graph LR
    TaskPlanning["Task Planning<br/>(Stock Trading, Portfolio)"]
    DataProcessing["Data Processing<br/>(Cleaning, Features)"]
    TrainTestTrade["Training-Testing-Trading<br/>(DRL Pipeline)"]
    Monitoring["Performance Monitoring<br/>(Baseline Comparison)"]
    
    TaskPlanning --> DataProcessing
    DataProcessing --> TrainTestTrade
    TrainTestTrade --> Monitoring
    Monitoring --> TaskPlanning
```

### 4. Training-Testing-Trading Pipeline

Standardized workflow prevents information leakage and enables fair algorithm comparison through temporal data separation.

**Pipeline Implementation:**
- Training: [finrl/train.py]()
- Testing/Backtesting: [finrl/test.py]()
- Live/Paper Trading: [finrl/trade.py]()
- Entry Point: [finrl/main.py]() with mode dispatch

Sources: [docs/source/finrl_meta/overview.rst:20-51](), [docs/source/start/quick_start.rst:40-138]()

## Core Components and Interfaces

### Entry Point and Mode Dispatch

The [finrl/main.py]() file serves as the central entry point, supporting three operational modes through command-line arguments:

| Mode | Function | Purpose |
|------|----------|---------|
| `--mode=train` | Calls `train()` | Model training on historical data |
| `--mode=test` | Calls `test()` | Backtesting and model evaluation |
| `--mode=trade` | Calls `trade()` | Paper/live trading execution |

### Configuration Management

System-wide configuration is managed through [finrl/config.py](), providing centralized parameter management for:
- Data source settings
- Model hyperparameters  
- Trading parameters
- API credentials
- File paths and directories

### Environment Interface

All trading environments implement the OpenAI Gym interface with standardized methods:
- `reset()`: Initialize environment state
- `step()`: Execute trading action
- `render()`: Visualize environment state

**Key Environment Classes:**
- `StockTradingEnv`: Base stock trading environment
- `PortfolioEnv`: Portfolio optimization environment  
- `CryptoEnv`: Cryptocurrency trading environment
- `PaperTradingAlpaca`: Live trading integration

Sources: [finrl/README.md:1-35](), [docs/source/start/quick_start.rst:60-138]()

---

# Page: Design Principles

# Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document outlines the core design principles that guide FinRL's architecture and implementation. These principles establish the framework's modularity, extensibility, and practical applicability to quantitative finance applications.

For information about the overall system architecture, see [System Architecture](#1.1). For details about the data processing pipeline, see [Data Layer](#2). For environment implementations, see [Environment Layer](#3). For agent implementations, see [Agent Layer](#4).

## Purpose and Scope

FinRL follows a set of carefully designed principles that enable it to serve as a comprehensive framework for financial reinforcement learning. These principles address key challenges in financial AI: market diversity, data complexity, simulation-to-reality gaps, and the need for reproducible research. The design emphasizes modularity, transparency, and practical deployment capabilities.

## Core Design Principles

### Design Principles Overview

```mermaid
graph TB
    subgraph "Core Design Principles"
        PNP["Plug-and-Play (PnP)"]
        UNIVERSAL["Completeness & Universal"]
        NOHARD["Avoid Hard-coded Parameters"]
        SIMREAL["Close Sim-Real Gap"]
        EFFICIENT["Efficient Data Sampling"]
        TRANSPARENT["Transparency"]
        FLEXIBLE["Flexibility & Extensibility"]
    end
    
    subgraph "Code Implementation"
        PNP --> DRLAGENT["DRLAgent Interface"]
        PNP --> ENV_FACTORY["Environment Factory"]
        
        UNIVERSAL --> DATA_PROC["DataProcessor Classes"]
        UNIVERSAL --> MULTI_SOURCE["Multiple Data Sources"]
        
        NOHARD --> CONFIG["config.py"]
        NOHARD --> ENV_KWARGS["env_kwargs"]
        
        SIMREAL --> TTT_PIPELINE["train.py, test.py, trade.py"]
        SIMREAL --> PAPER_TRADING["PaperTradingAlpaca"]
        
        EFFICIENT --> VECTOR_ENV["Vector Environment"]
        EFFICIENT --> MULTIPROCESS["Multiprocessing Support"]
        
        TRANSPARENT --> GYM_INTERFACE["OpenAI Gym Interface"]
        TRANSPARENT --> STANDARD_API["Standardized APIs"]
        
        FLEXIBLE --> INHERITANCE["Class Inheritance"]
        FLEXIBLE --> CUSTOMIZATION["Custom Components"]
    end
```

**Sources:** [docs/source/start/introduction.rst:10-18](), [docs/source/finrl_meta/overview.rst:9-52]()

### 1. Plug-and-Play (PnP) Architecture

The PnP principle enables modular component swapping without affecting other system parts. This is implemented through standardized interfaces and factory patterns.

| Component | Interface | Implementation Classes |
|-----------|-----------|----------------------|
| DRL Agents | `DRLAgent` | `ElegantRLAgent`, `SB3Agent`, `RLlibAgent` |
| Data Sources | `DataProcessor` | `YahooFinanceProcessor`, `AlpacaProcessor`, `WrdsProcessor` |
| Environments | OpenAI Gym | `StockTradingEnv`, `PortfolioEnv`, `CryptoEnv` |

**Key Implementation:** The `DRLAgent` class provides a unified interface for different reinforcement learning libraries, allowing users to switch between ElegantRL, Stable Baselines 3, and RLlib without changing their training code.

**Sources:** [docs/source/start/introduction.rst:12](), [docs/source/finrl_meta/overview.rst:48-52]()

### 2. Completeness and Universal Design

FinRL supports multiple markets, data sources, and trading scenarios through extensible processor classes and unified data formats.

```mermaid
graph LR
    subgraph "Data Sources"
        YAHOO["YahooFinanceProcessor"]
        ALPACA["AlpacaProcessor"] 
        WRDS["WrdsProcessor"]
        TUSHARE["TushareDownloader"]
        SINOPAC["SinopacProcessor"]
    end
    
    subgraph "Unified Interface"
        DATAPROC["DataProcessor"]
        UNIFIED_FORMAT["Standardized DataFrame"]
    end
    
    subgraph "Market Support"
        US_STOCKS["US Stocks"]
        CRYPTO["Cryptocurrency"]
        CHINA_A["China A-Share"]
        TAIWAN["Taiwan Market"]
    end
    
    YAHOO --> DATAPROC
    ALPACA --> DATAPROC
    WRDS --> DATAPROC
    TUSHARE --> DATAPROC
    SINOPAC --> DATAPROC
    
    DATAPROC --> UNIFIED_FORMAT
    
    UNIFIED_FORMAT --> US_STOCKS
    UNIFIED_FORMAT --> CRYPTO
    UNIFIED_FORMAT --> CHINA_A
    UNIFIED_FORMAT --> TAIWAN
```

**Sources:** [docs/source/start/introduction.rst:13](), [docs/source/finrl_meta/Data_layer.rst:14-21]()

### 3. Avoiding Hard-coded Parameters

Configuration management is centralized in `config.py` and environment-specific parameters are passed through `env_kwargs` dictionaries, ensuring flexibility and reproducibility.

**Key Features:**
- Environment parameters through `env_kwargs`
- Algorithm hyperparameters via configuration objects
- Market-specific settings in processor classes
- User-configurable technical indicators

**Sources:** [docs/source/start/introduction.rst:14]()

### 4. Training-Testing-Trading Pipeline

The pipeline principle addresses the simulation-to-reality gap by separating training, validation, and deployment phases with distinct data periods.

```mermaid
graph LR
    subgraph "Data Preparation"
        RAW_DATA["Raw Market Data"]
        DATA_SPLIT["Data Split by Time"]
        TRAIN_DATA["Training Period"]
        TEST_DATA["Testing Period"] 
        TRADE_DATA["Trading Period"]
    end
    
    subgraph "Training Phase"
        TRAIN_ENV["Training Environment"]
        MODEL_TRAIN["Model Training"]
        SAVED_MODEL["Saved Model"]
    end
    
    subgraph "Testing Phase"
        TEST_ENV["Testing Environment"]
        BACKTEST["Backtesting"]
        PERFORMANCE["Performance Metrics"]
    end
    
    subgraph "Trading Phase"
        PAPER_ENV["Paper Trading Environment"]
        LIVE_ENV["Live Trading Environment"]
        REAL_ORDERS["Real Orders"]
    end
    
    RAW_DATA --> DATA_SPLIT
    DATA_SPLIT --> TRAIN_DATA
    DATA_SPLIT --> TEST_DATA
    DATA_SPLIT --> TRADE_DATA
    
    TRAIN_DATA --> TRAIN_ENV
    TRAIN_ENV --> MODEL_TRAIN
    MODEL_TRAIN --> SAVED_MODEL
    
    SAVED_MODEL --> TEST_ENV
    TEST_DATA --> TEST_ENV
    TEST_ENV --> BACKTEST
    BACKTEST --> PERFORMANCE
    
    SAVED_MODEL --> PAPER_ENV
    SAVED_MODEL --> LIVE_ENV
    TRADE_DATA --> PAPER_ENV
    TRADE_DATA --> LIVE_ENV
    PAPER_ENV --> REAL_ORDERS
    LIVE_ENV --> REAL_ORDERS
```

**Key Implementation Files:**
- Training: [finrl/main.py]() with mode='train'
- Testing: [finrl/main.py]() with mode='test'  
- Trading: [finrl/main.py]() with mode='trade'

**Sources:** [docs/source/start/introduction.rst:15](), [docs/source/finrl_meta/overview.rst:36-47]()

### 5. Efficient Data Sampling

Multi-processing and GPU acceleration are leveraged to reduce training time, particularly important for financial time series data.

**Implementation Features:**
- Vector environments for parallel training
- CUDA core utilization for environment simulation
- Optimized data loading and preprocessing
- Replay buffer management for efficient sampling

**Sources:** [docs/source/start/introduction.rst:16](), [docs/source/finrl_meta/Environment_layer.rst:17-21]()

### 6. Transparency

The framework provides invisible virtualization where upper layers don't need to know implementation details of lower layers.

**Implementation:**
- OpenAI Gym-style environment interface
- Standardized observation and action spaces
- Clear separation between data, environment, and agent layers
- Consistent API across different components

**Sources:** [docs/source/start/introduction.rst:17](), [docs/source/finrl_meta/overview.rst:15-18]()

### 7. Flexibility and Extensibility

Object-oriented design with inheritance enables easy customization and extension of framework components.

**Extension Points:**
- Custom environment classes inheriting from base environments
- Custom data processors implementing the `DataProcessor` interface  
- Custom reward functions and action spaces
- Custom DRL algorithms through agent interfaces

**Sources:** [docs/source/start/introduction.rst:18]()

## Three-Layer Architecture Implementation

FinRL implements a layered architecture that embodies the design principles through clear separation of concerns.

```mermaid
graph TB
    subgraph "Agent Layer"
        DRLAGENT["DRLAgent"]
        ERL["ElegantRLAgent"]
        SB3["SB3Agent"] 
        RLLIB["RLlibAgent"]
        ENSEMBLE["DRLEnsembleAgent"]
    end
    
    subgraph "Environment Layer"
        STOCK_ENV["StockTradingEnv"]
        PORTFOLIO_ENV["PortfolioEnv"]
        CRYPTO_ENV["CryptoEnv"]
        PAPER_TRADING["PaperTradingAlpaca"]
        CASH_PENALTY["StockTradingEnvCashpenalty"]
    end
    
    subgraph "Data Layer"
        YAHOO_PROC["YahooFinanceProcessor"]
        ALPACA_PROC["AlpacaProcessor"]
        WRDS_PROC["WrdsProcessor"]
        FEATURE_ENG["Feature Engineering"]
        TECH_INDICATORS["Technical Indicators"]
    end
    
    DRLAGENT --> ERL
    DRLAGENT --> SB3
    DRLAGENT --> RLLIB
    DRLAGENT --> ENSEMBLE
    
    ERL --> STOCK_ENV
    SB3 --> STOCK_ENV
    RLLIB --> STOCK_ENV
    
    STOCK_ENV --> PORTFOLIO_ENV
    STOCK_ENV --> CRYPTO_ENV
    STOCK_ENV --> PAPER_TRADING
    STOCK_ENV --> CASH_PENALTY
    
    STOCK_ENV --> YAHOO_PROC
    PORTFOLIO_ENV --> ALPACA_PROC
    CRYPTO_ENV --> WRDS_PROC
    
    YAHOO_PROC --> FEATURE_ENG
    ALPACA_PROC --> TECH_INDICATORS
    WRDS_PROC --> FEATURE_ENG
```

**Layer Responsibilities:**

| Layer | Purpose | Key Classes |
|-------|---------|-------------|
| Data Layer | Data acquisition, processing, feature engineering | `YahooFinanceProcessor`, `AlpacaProcessor`, `FeatureEngineer` |
| Environment Layer | Market simulation, state/action/reward definition | `StockTradingEnv`, `PortfolioEnv`, `CryptoEnv` |
| Agent Layer | DRL algorithm implementation and training | `DRLAgent`, `ElegantRLAgent`, `SB3Agent` |

**Sources:** [docs/source/finrl_meta/overview.rst:9-18]()

## DataOps Paradigm

The DataOps paradigm implementation automates the data engineering pipeline for continuous market data processing.

**Pipeline Stages:**
1. **Task Planning**: Define trading objectives and market selection
2. **Data Processing**: Automated data acquisition, cleaning, and feature engineering  
3. **Training-Testing-Trading**: DRL agent development and deployment
4. **Performance Monitoring**: Continuous evaluation against baseline strategies

**Automation Features:**
- Automatic data cleaning for NaN handling
- Feature engineering pipeline with technical indicators
- Continuous data updating for live trading
- Performance tracking and comparison metrics

**Sources:** [docs/source/finrl_meta/overview.rst:20-35]()

## Market Friction Modeling

FinRL incorporates realistic market constraints to reduce the simulation-to-reality gap.

**Implemented Frictions:**
- Transaction costs (configurable percentage of trade value)
- Cash management penalties 
- Portfolio balance constraints (non-negative balance)
- Market volatility controls (VIX-based risk management)
- Slippage modeling

**Key Environment Variants:**
- `StockTradingEnvCashpenalty`: Penalizes cash holding
- `StockTradingEnvStopLoss`: Implements stop-loss mechanisms
- Risk controls through turbulence indicators

**Sources:** [docs/source/finrl_meta/Environment_layer.rst:8-16]()

## Configuration and Deployment

The framework supports multiple deployment modes through centralized configuration management.

**Entry Point Structure:**
```mermaid
graph LR
    MAIN["main.py"]
    CONFIG["config.py"]
    
    MAIN --> TRAIN_MODE["mode='train'"]
    MAIN --> TEST_MODE["mode='test'"]
    MAIN --> TRADE_MODE["mode='trade'"]
    
    CONFIG --> ENV_CONFIG["Environment Configuration"]
    CONFIG --> AGENT_CONFIG["Agent Configuration"] 
    CONFIG --> DATA_CONFIG["Data Configuration"]
    
    TRAIN_MODE --> ENV_CONFIG
    TEST_MODE --> ENV_CONFIG  
    TRADE_MODE --> ENV_CONFIG
```

**Configuration Hierarchy:**
- System-level configuration in [finrl/config.py]()
- Environment-specific parameters via `env_kwargs`
- Algorithm hyperparameters through agent configuration objects
- Market-specific settings in data processor classes

**Sources:** [docs/source/start/introduction.rst:15]()

---

# Page: Data Layer

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/FinRL_PaperTrading_Demo_refactored.py](examples/FinRL_PaperTrading_Demo_refactored.py)
- [examples/Stock_NeurIPS2018_1_Data.ipynb](examples/Stock_NeurIPS2018_1_Data.ipynb)
- [finrl/agents/stablebaselines3/models.py](finrl/agents/stablebaselines3/models.py)
- [finrl/meta/data_processor.py](finrl/meta/data_processor.py)
- [finrl/meta/data_processors/processor_alpaca.py](finrl/meta/data_processors/processor_alpaca.py)
- [finrl/meta/data_processors/processor_sinopac.py](finrl/meta/data_processors/processor_sinopac.py)
- [finrl/meta/data_processors/processor_wrds.py](finrl/meta/data_processors/processor_wrds.py)
- [finrl/meta/data_processors/processor_yahoofinance.py](finrl/meta/data_processors/processor_yahoofinance.py)
- [finrl/meta/paper_trading/common.py](finrl/meta/paper_trading/common.py)
- [finrl/meta/preprocessor/tusharedownloader.py](finrl/meta/preprocessor/tusharedownloader.py)
- [finrl/meta/preprocessor/yahoodownloader.py](finrl/meta/preprocessor/yahoodownloader.py)
- [unit_tests/preprocessors/test_yahoodownloader.py](unit_tests/preprocessors/test_yahoodownloader.py)

</details>



The Data Layer is the foundational component of FinRL's three-layer architecture, responsible for data acquisition, processing, and feature engineering. It provides a unified interface for accessing multiple financial data providers and converting raw market data into ML-ready formats that feed into the Environment Layer.

The Data Layer encompasses three main components:
- **Data Acquisition**: Interfaces to external financial data sources and APIs
- **Data Processing**: Cleaning, validation, and standardization of raw market data  
- **Feature Engineering**: Technical indicators, turbulence calculation, and array conversion

For information about how the Data Layer integrates with the broader system, see [System Architecture](1.1). For environment-specific data handling, see [Environment Layer](3).

## Supported Data Sources

FinRL supports multiple financial data providers through dedicated processor classes:

| Data Source | Processor Class | Primary Use Case | Market Coverage |
|-------------|-----------------|------------------|-----------------|
| Yahoo Finance | `YahooFinanceProcessor` | Historical stock data | Global markets |
| Alpaca | `AlpacaProcessor` | US stock data and trading | US equities |
| WRDS | `WrdsProcessor` | High-frequency tick data | US equities |
| Sinopac | `SinopacProcessor` | Taiwan market data | Taiwan stocks |
| Tushare | `TushareDownloader` | Chinese market data | China A-shares |

## Data Processor Architecture

The data processing system uses a factory pattern with `DataProcessor` as the unified interface for integrated processors, plus standalone processors for specialized markets:

**DataProcessor Factory Pattern**
```mermaid
graph TB
    subgraph "Client_Code"
        CLIENT["Client Application"]
    end
    
    subgraph "Factory_Layer"
        DP["DataProcessor"]
        INIT["__init__(data_source)"]
    end
    
    subgraph "Integrated_Processors"
        YFP["YahooFinanceProcessor"]
        AP["AlpacaProcessor"]  
        WP["WrdsProcessor"]
    end
    
    subgraph "External_APIs"
        YF["yfinance API"]
        ALPACA["alpaca.data API"]
        WRDS["wrds.Connection()"]
    end
    
    CLIENT --> DP
    DP --> INIT
    INIT -->|"data_source='yahoofinance'"| YFP
    INIT -->|"data_source='alpaca'"| AP
    INIT -->|"data_source='wrds'"| WP
    
    YFP --> YF
    AP --> ALPACA
    WP --> WRDS
```

**Standalone Processors**
```mermaid
graph TB
    subgraph "Direct_Usage"
        CLIENT2["Client Application"]
    end
    
    subgraph "Standalone_Processors"
        SP["SinopacProcessor"]
        TD["TushareDownloader"]
        YD["YahooDownloader"]
    end
    
    subgraph "External_APIs"
        SINO["shioaji.Shioaji()"]
        TS["tushare.get_hist_data()"]
        YF2["yfinance.download()"]
    end
    
    CLIENT2 --> SP
    CLIENT2 --> TD
    CLIENT2 --> YD
    SP --> SINO
    TD --> TS
    YD --> YF2
```

**Sources:** [finrl/meta/data_processor.py:13-32](), [finrl/meta/data_processors/processor_sinopac.py:14-29](), [finrl/meta/preprocessor/tusharedownloader.py:12-46](), [finrl/meta/preprocessor/yahoodownloader.py:11-35]()

## Data Processing Pipeline

Each data processor implements a standard pipeline for transforming raw market data into ML-ready formats:

```mermaid
graph LR
    subgraph "Raw Data Acquisition"
        API["External API"]
        DOWN["download_data()"]
    end
    
    subgraph "Data Cleaning"
        CLEAN["clean_data()"]
        FILL["Fill missing values"]
        ALIGN["Align timestamps"]
    end
    
    subgraph "Feature Engineering"
        TECH["add_technical_indicator()"]
        TURB["add_turbulence()"]
        VIX["add_vix()"]
    end
    
    subgraph "Array Conversion"
        ARRAY["df_to_array()"]
        PRICE["price_array"]
        TECH_ARR["tech_array"]
        TURB_ARR["turbulence_array"]
    end
    
    API --> DOWN
    DOWN --> CLEAN
    CLEAN --> FILL
    FILL --> ALIGN
    ALIGN --> TECH
    TECH --> TURB
    TURB --> VIX
    VIX --> ARRAY
    ARRAY --> PRICE
    ARRAY --> TECH_ARR
    ARRAY --> TURB_ARR
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:222-272](), [finrl/meta/data_processors/processor_alpaca.py:41-134](), [finrl/meta/data_processors/processor_wrds.py:20-100]()

## Yahoo Finance Integration

The `YahooFinanceProcessor` provides comprehensive Yahoo Finance data access:

### Core Methods

- `download_data()` - Fetches historical OHLCV data using yfinance
- `clean_data()` - Handles missing values and timestamp alignment
- `add_technical_indicator()` - Calculates technical indicators using stockstats
- `add_turbulence()` - Computes market turbulence index
- `add_vix()` - Integrates VIX volatility data
- `fetch_latest_data()` - Gets real-time market data

### Time Interval Support

The processor supports multiple time intervals with automatic conversion:

```python
# Supported intervals: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
time_interval = processor.convert_interval("1Min")  # converts to "1m"
```

### Web Scraping Capability

The `YahooFinanceProcessor` includes advanced web scraping using Selenium for cases where the yfinance API is insufficient:

```python
# Web scraping methods for historical data
df = processor.scrap_data(stock_names, start_date, end_date)
period1 = processor.date_to_unix(start_date)
df = processor.fetch_stock_data(stock_name, period1, period2)
```

The scraping implementation uses Chrome WebDriver with headless mode and handles popups automatically. Data is extracted using BeautifulSoup and converted to the standard OHLCV format.

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:157-178](), [finrl/meta/data_processors/processor_yahoofinance.py:71-155](), [finrl/meta/data_processors/processor_yahoofinance.py:182-220]()

## Alpaca Integration

The `AlpacaProcessor` provides US equity data and trading capabilities:

### Authentication Setup

```python
processor = AlpacaProcessor(
    API_KEY="your_key",
    API_SECRET="your_secret", 
    API_BASE_URL="https://paper-api.alpaca.markets"
)
```

### Concurrent Data Fetching

The `AlpacaProcessor` uses `ThreadPoolExecutor` for efficient multi-ticker data retrieval:

```python
# Concurrent fetching with thread pool  
with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(self._fetch_data_for_ticker, ticker, start_date, end_date, time_interval)
              for ticker in ticker_list]
```

### Real-time Data Support

The processor includes methods for live trading data using the Alpaca `StockHistoricalDataClient`:

- `fetch_latest_data()` - Gets most recent market data with configurable limit
- `clean_individual_ticker()` - Processes individual ticker data streams  
- `_fetch_data_for_ticker()` - Core data fetching method using `StockBarsRequest`

**Sources:** [finrl/meta/data_processors/processor_alpaca.py:20-28](), [finrl/meta/data_processors/processor_alpaca.py:64-76](), [finrl/meta/data_processors/processor_alpaca.py:411-534](), [finrl/meta/data_processors/processor_alpaca.py:30-39]()

## WRDS High-Frequency Data

The `WrdsProcessor` handles high-frequency tick data from WRDS:

### Database Connection

```python
processor = WrdsProcessor(if_offline=False)
# Establishes wrds.Connection() to WRDS database
```

### Tick Data Processing  

The `WrdsProcessor` converts raw tick data to OHLCV format using pandas resampling:

```python
# Preprocessing tick data to OHLCV
dataset = processor.preprocess_to_ohlcv(dataset, time_interval="60S")
# Uses resample().ohlc() for price data and .agg({"size": "sum"}) for volume
```

### Data Filtering

Supports filtering by share volume and trading hours with SQL queries:

```python
# Filter trades by minimum share volume and trading hours
data = processor.download_data(filter_shares=100)
# SQL: "where time_m between '9:30:00' and '16:00:00' and size > %(num_shares)s"
```

**Sources:** [finrl/meta/data_processors/processor_wrds.py:15-19](), [finrl/meta/data_processors/processor_wrds.py:102-132](), [finrl/meta/data_processors/processor_wrds.py:44-66](), [finrl/meta/data_processors/processor_wrds.py:52-60]()

## Technical Indicator Integration

All processors support technical indicator calculation through consistent interfaces:

### Common Technical Indicators

- `macd` - Moving Average Convergence Divergence
- `boll_ub`, `boll_lb` - Bollinger Bands
- `rsi_30` - Relative Strength Index
- `close_30_sma`, `close_60_sma` - Simple Moving Averages
- `dx_30` - Directional Movement Index

### Implementation Pattern

```python
# Standard technical indicator addition across processors
df = processor.add_technical_indicator(df, tech_indicator_list)
```

**Library Usage by Processor:**
- `YahooFinanceProcessor`, `AlpacaProcessor`, `WrdsProcessor`: Use `stockstats.StockDataFrame` 
- `SinopacProcessor`: Uses `talib.abstract` for all available TA-Lib indicators
- `YahooDownloader`: Standalone, no technical indicators

**Example SinopacProcessor Pattern:**
```python
# Uses all available TA-Lib functions
tech_indicator_list = talib.get_functions()
indicator_function = getattr(talib.abstract, indicator)
result = indicator_function(df)
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:376-411](), [finrl/meta/data_processors/processor_alpaca.py:222-286](), [finrl/meta/data_processors/processor_sinopac.py:91-143](), [finrl/meta/data_processors/processor_sinopac.py:94-127]()

## Turbulence Index Calculation

The turbulence index measures market instability and is calculated consistently across processors:

### Calculation Method

```python
def calculate_turbulence(self, data, time_period=252):
    # Creates price pivot table
    df_price_pivot = data.pivot(index="timestamp", columns="tic", values="close")
    # Calculates returns
    df_price_pivot = df_price_pivot.pct_change()
    # Computes turbulence using covariance matrix
    turbulence_temp = current_temp.values.dot(np.linalg.pinv(cov_temp)).dot(current_temp.values.T)
```

### Usage in Risk Management

The turbulence index is used for:
- Market volatility assessment
- Risk threshold determination
- Trading strategy adjustment

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:433-481](), [finrl/meta/data_processors/processor_alpaca.py:314-363](), [finrl/meta/data_processors/processor_wrds.py:247-293]()

## Data Array Conversion

The final step converts processed DataFrames to numpy arrays for ML model consumption:

### Array Output Structure

```python
def df_to_array(self, df, tech_indicator_list, if_vix):
    # Returns three arrays:
    # 1. price_array: Close prices for all tickers
    # 2. tech_array: Technical indicators for all tickers  
    # 3. turbulence_array: VIX or turbulence values
    return price_array, tech_array, turbulence_array
```

### Array Stacking

Data is horizontally stacked by ticker to create unified feature matrices:

```python
# Stack data across tickers
price_array = np.hstack([price_array, df[df.tic == tic][["close"]].values])
tech_array = np.hstack([tech_array, df[df.tic == tic][tech_indicator_list].values])
```

**Sources:** [finrl/meta/data_processors/processor_yahoofinance.py:497-520](), [finrl/meta/data_processors/processor_alpaca.py:377-398](), [finrl/meta/data_processor.py:78-87]()

## Configuration and Usage

### DataProcessor Factory Usage

```python
# Initialize processor for specific data source
processor = DataProcessor(
    data_source="alpaca",
    API_KEY="your_key",
    API_SECRET="your_secret", 
    API_BASE_URL="https://paper-api.alpaca.markets"
)

# Standard workflow - all methods delegate to underlying processor
df = processor.download_data(ticker_list, start_date, end_date, time_interval)
df = processor.clean_data(df)
df = processor.add_technical_indicator(df, tech_indicator_list)
df = processor.add_turbulence(df)
df = processor.add_vix(df)
price_array, tech_array, turbulence_array = processor.df_to_array(df, if_vix=True)
```

### Standalone Processor Usage

```python
# Direct usage for specialized markets
downloader = YahooDownloader(start_date, end_date, ticker_list)
df = downloader.fetch_data(proxy=None, auto_adjust=False)

# Or for Taiwan market
processor = SinopacProcessor(API_KEY=key, API_SECRET=secret)
df = processor.download_data()
```

### Error Handling

The processors include comprehensive error handling for API failures, missing data, and network issues:

```python
try:
    data = self.db.raw_sql(query, params=parm)
    if_empty = False
except BaseException:
    print("Data for date: " + date + " error") 
    if_empty = True
```

**Sources:** [finrl/meta/data_processor.py:13-87](), [finrl/meta/data_processors/processor_wrds.py:63-66](), [finrl/meta/data_processors/processor_yahoofinance.py:166-173]()

---

# Page: Data Processors

# Data Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [finrl/meta/data_processor.py](finrl/meta/data_processor.py)
- [finrl/meta/data_processors/processor_alpaca.py](finrl/meta/data_processors/processor_alpaca.py)
- [finrl/meta/data_processors/processor_sinopac.py](finrl/meta/data_processors/processor_sinopac.py)
- [finrl/meta/data_processors/processor_wrds.py](finrl/meta/data_processors/processor_wrds.py)
- [finrl/meta/data_processors/processor_yahoofinance.py](finrl/meta/data_processors/processor_yahoofinance.py)
- [finrl/meta/paper_trading/common.py](finrl/meta/paper_trading/common.py)
- [finrl/meta/preprocessor/tusharedownloader.py](finrl/meta/preprocessor/tusharedownloader.py)

</details>



Data Processors form the foundational data layer of FinRL, providing unified interfaces for acquiring, cleaning, and preprocessing financial market data from multiple sources. These components handle the complete data pipeline from raw market data retrieval to feature-engineered datasets ready for DRL training and trading.

For information about the overall FinRL architecture, see [Three-Layer Architecture](#2). For trading environment integration, see [Market Environments Layer](#2.3). For feature engineering utilities, see [Configuration](#6).

## Architecture Overview

FinRL implements a facade pattern for data processing, providing a unified interface that abstracts different data source implementations. The system supports multiple financial data providers and handles the complete data transformation pipeline.

### Data Processor Facade Pattern

```mermaid
graph TB
    subgraph "Client Code"
        ENV["StockTradingEnv"]
        AGENT["DRLAgent"]
        APP["Trading Applications"]
    end
    
    subgraph "Facade Layer"
        DP["DataProcessor"]
    end
    
    subgraph "Integrated Processors"
        YFP["YahooFinanceProcessor"]
        AP["AlpacaProcessor"] 
        WP["WrdsProcessor"]
    end
    
    subgraph "Standalone Processors"
        SP["SinopacProcessor"]
        TD["TushareDownloader"]
    end
    
    subgraph "External APIs"
        YF["Yahoo Finance API"]
        ALP["Alpaca Trading API"]
        WRDS["WRDS Database"]
        SIN["Sinopac/Shioaji API"]
        TUSH["Tushare API"]
    end
    
    ENV --> DP
    AGENT --> DP
    APP --> DP
    
    DP --> YFP
    DP --> AP
    DP --> WP
    
    APP -.-> SP
    APP -.-> TD
    
    YFP --> YF
    AP --> ALP
    WP --> WRDS
    SP --> SIN
    TD --> TUSH
```

Sources: [finrl/meta/data_processor.py:13-88](), [finrl/meta/data_processors/processor_yahoofinance.py:35-645](), [finrl/meta/data_processors/processor_alpaca.py:20-535](), [finrl/meta/data_processors/processor_sinopac.py:14-325](), [finrl/meta/preprocessor/tusharedownloader.py:12-109]()

### Core Data Processor Classes

| Class | Purpose | Data Source | Integration Status |
|-------|---------|-------------|-------------------|
| `DataProcessor` | Unified facade interface | Multiple sources | Main facade |
| `YahooFinanceProcessor` | Yahoo Finance data integration | Yahoo Finance API | Integrated |
| `AlpacaProcessor` | Alpaca trading platform integration | Alpaca Markets API | Integrated |
| `WrdsProcessor` | Academic research data | WRDS Database | Integrated |
| `SinopacProcessor` | Asian market data | Sinopac API | Standalone |
| `TushareDownloader` | Chinese market data | Tushare API | Standalone |

**Note**: Only Yahoo Finance, Alpaca, and WRDS processors are integrated into the main `DataProcessor` facade. Sinopac and Tushare processors are standalone implementations.

Sources: [finrl/meta/data_processor.py:13-32](), [finrl/meta/data_processors/processor_yahoofinance.py:35-41](), [finrl/meta/data_processors/processor_alpaca.py:20-28](), [finrl/meta/data_processors/processor_sinopac.py:14-29](), [finrl/meta/preprocessor/tusharedownloader.py:12-46]()

## Data Processing Workflow

The data processing pipeline consists of five main stages: download, cleaning, feature engineering, format conversion, and integration with trading environments.

### Complete Data Pipeline

```mermaid
graph LR
    subgraph "Data Acquisition"
        API["External APIs"]
        DL["download_data()"]
    end
    
    subgraph "Data Cleaning" 
        CD["clean_data()"]
        FILL["Fill Missing Values"]
        ALIGN["Time Alignment"]
    end
    
    subgraph "Feature Engineering"
        TI["add_technical_indicator()"]
        TURB["add_turbulence()"]
        VIX["add_vix()"]
    end
    
    subgraph "Format Conversion"
        DF2A["df_to_array()"]
        PRICE["price_array"]
        TECH["tech_array"] 
        TURBARRAY["turbulence_array"]
    end
    
    subgraph "Environment Integration"
        ENV["StockTradingEnv"]
        STATE["State Representation"]
    end
    
    API --> DL
    DL --> CD
    CD --> FILL
    FILL --> ALIGN
    ALIGN --> TI
    TI --> TURB
    TURB --> VIX
    VIX --> DF2A
    DF2A --> PRICE
    DF2A --> TECH
    DF2A --> TURBARRAY
    PRICE --> ENV
    TECH --> ENV
    TURBARRAY --> ENV
    ENV --> STATE
```

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:222-273](), [finrl/meta/data_processors/processor_yahoofinance.py:274-375](), [finrl/meta/data_processors/processor_yahoofinance.py:376-412]()

### Data Download Methods

Each processor implements data acquisition with source-specific parameters and handling:

**Integrated Processors:**
- **YahooFinanceProcessor**: `download_data()` uses `yfinance` library with interval conversion and proxy support
- **AlpacaProcessor**: `download_data()` integrates with Alpaca's `StockHistoricalDataClient` using `ThreadPoolExecutor` for concurrent fetching
- **WrdsProcessor**: `download_data()` connects to WRDS database with SQL queries for high-frequency tick data

**Standalone Processors:**
- **SinopacProcessor**: `download_data()` uses Shioaji API for Taiwan market data via `SinopacDownloader`
- **TushareDownloader**: `fetch_data()` uses `tushare` library for Chinese market historical data

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:222-273](), [finrl/meta/data_processors/processor_alpaca.py:41-134](), [finrl/meta/data_processors/processor_wrds.py:20-101](), [finrl/meta/data_processors/processor_sinopac.py:31-41](), [finrl/meta/preprocessor/tusharedownloader.py:48-97]()

### Data Cleaning Implementation

The cleaning process standardizes data across different sources and handles missing values:

```mermaid
graph TB
    subgraph "Input Validation"
        RAW["Raw Downloaded Data"]
        CHECK["Validate Ticker Coverage"]
    end
    
    subgraph "Time Series Generation"
        TRADING["get_trading_days()"]
        TIMES["Generate Full Time Index"]
    end
    
    subgraph "Missing Data Handling"
        NAN1["Handle Start Date NaN"]
        FFILL["Forward Fill Missing Values"]
        ZERO["Zero Volume for Missing Data"]
    end
    
    subgraph "Output Standardization"
        RESET["Reset Index"]
        RENAME["Standardize Column Names"]
        SORT["Sort by timestamp, tic"]
    end
    
    RAW --> CHECK
    CHECK --> TRADING
    TRADING --> TIMES
    TIMES --> NAN1
    NAN1 --> FFILL
    FFILL --> ZERO
    ZERO --> RESET
    RESET --> RENAME
    RENAME --> SORT
```

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:274-375](), [finrl/meta/data_processors/processor_alpaca.py:180-221](), [finrl/meta/data_processors/processor_wrds.py:134-202]()

## Technical Indicators and Feature Engineering

FinRL processors integrate with `stockstats` library to calculate technical indicators and implement custom risk metrics for market analysis.

### Technical Indicator Pipeline

Most processors use `stockstats` library, while `SinopacProcessor` uses TA-Lib for technical indicators:

**StockStats Implementation (Yahoo, Alpaca, WRDS):**

```mermaid
graph LR
    subgraph "Indicator Calculation"
        DF["Input DataFrame"]
        SDF["Sdf.retype()"]
        TICKERS["unique_ticker"]
    end
    
    subgraph "Per-Ticker Processing"
        LOOP["For each ticker"]
        CALC["stock[indicator]"]
        TEMP["temp_indicator DataFrame"]
    end
    
    subgraph "Data Integration"
        MERGE["df.merge()"]
        FINAL["Final DataFrame"]
    end
    
    DF --> SDF
    SDF --> TICKERS
    TICKERS --> LOOP
    LOOP --> CALC
    CALC --> TEMP
    TEMP --> MERGE
    MERGE --> FINAL
```

**TA-Lib Implementation (Sinopac):**
- Uses `talib.get_functions()` to get all available indicators
- Applies `talib.abstract` functions directly to DataFrame columns
- Handles both single Series and multi-column DataFrame results

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:376-412](), [finrl/meta/data_processors/processor_alpaca.py:222-287](), [finrl/meta/data_processors/processor_sinopac.py:91-143]()

### Turbulence Index Calculation

The turbulence index measures market stress using portfolio theory metrics:

- **Calculation Method**: Uses rolling covariance matrix and Mahalanobis distance
- **Time Period**: Default 252-day rolling window (one trading year)
- **Implementation**: `calculate_turbulence()` and `add_turbulence()` methods

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:433-496](), [finrl/meta/data_processors/processor_alpaca.py:314-376]()

### VIX Integration

VIX (Volatility Index) integration provides market volatility context:

- **Data Source**: VIXY ETF as VIX proxy
- **Integration**: Merged on timestamp for consistent time series
- **Usage**: Risk assessment and position sizing

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:413-432](), [finrl/meta/data_processors/processor_alpaca.py:288-313]()

## Real-time Data Capabilities

Several processors support real-time and latest data fetching for live trading scenarios.

### Latest Data Fetching

The `fetch_latest_data()` method provides recent market data for live decision making:

```mermaid
graph TB
    subgraph "Data Retrieval"
        API["fetch_latest_data()"]
        LIMIT["limit parameter"]
        INTERVAL["time_interval"]
    end
    
    subgraph "Processing Pipeline"
        CLEAN["Data Cleaning"]
        TECH["Technical Indicators"]
        VIX["VIX Integration"]
    end
    
    subgraph "Output Arrays"
        PRICE["latest_price"]
        TECHARRAY["latest_tech"] 
        TURB["latest_turb"]
    end
    
    API --> LIMIT
    LIMIT --> INTERVAL
    INTERVAL --> CLEAN
    CLEAN --> TECH
    TECH --> VIX
    VIX --> PRICE
    VIX --> TECHARRAY
    VIX --> TURB
```

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:531-645](), [finrl/meta/data_processors/processor_alpaca.py:411-535]()

## Integration with FinRL Components

Data processors integrate with FinRL components through standardized array outputs and configuration patterns.

### Environment Integration Points

```mermaid
graph TB
    subgraph "Data Processing Output"
        PRICE["price_array"]
        TECH["tech_array"]
        TURB["turbulence_array"]
    end
    
    subgraph "Environment Configuration"
        CONFIG["env_config"]
        ENVCLASS["StockTradingEnv"]
        STATE["state_dim"]
    end
    
    subgraph "DRL Training Pipeline"
        AGENT["DRLAgent"]
        TRAIN["train_model()"]
        PRED["DRL_prediction()"]
    end
    
    PRICE --> CONFIG
    TECH --> CONFIG
    TURB --> CONFIG
    CONFIG --> ENVCLASS
    ENVCLASS --> STATE
    STATE --> AGENT
    AGENT --> TRAIN
    TRAIN --> PRED
```

### DataProcessor Facade Integration

The `DataProcessor` class provides a unified interface for all integrated processors:

```python
# Example usage pattern
dp = DataProcessor(data_source="yahoofinance")
data = dp.download_data(ticker_list, start_date, end_date, time_interval)
data = dp.clean_data(data)
data = dp.add_technical_indicator(data, tech_indicator_list)
price_array, tech_array, turbulence_array = dp.df_to_array(data, if_vix)
```

Sources: [finrl/meta/data_processors/processor_yahoofinance.py:497-521](), [finrl/meta/data_processor.py:38-88](), [finrl/meta/paper_trading/common.py:694-743]()

### Configuration and Extensibility

The `DataProcessor` facade supports runtime configuration and easy extension:

- **Data Source Selection**: Runtime selection via `data_source` parameter
- **API Configuration**: Credential management through kwargs
- **Technical Indicators**: Configurable indicator lists
- **Custom Processors**: Easy addition of new data sources

Sources: [finrl/meta/data_processor.py:14-37](), [examples/FinRL_PaperTrading_Demo_refactored.py:80-97]()

---

# Page: Data Downloaders and Preprocessors

# Data Downloaders and Preprocessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/FinRL_PaperTrading_Demo_refactored.py](examples/FinRL_PaperTrading_Demo_refactored.py)
- [examples/Stock_NeurIPS2018_1_Data.ipynb](examples/Stock_NeurIPS2018_1_Data.ipynb)
- [finrl/agents/stablebaselines3/models.py](finrl/agents/stablebaselines3/models.py)
- [finrl/meta/preprocessor/yahoodownloader.py](finrl/meta/preprocessor/yahoodownloader.py)
- [unit_tests/preprocessors/test_yahoodownloader.py](unit_tests/preprocessors/test_yahoodownloader.py)

</details>



This document covers the data acquisition and preprocessing components in FinRL that transform raw market data into structured features suitable for deep reinforcement learning. These components form the foundation of the Data Layer, handling everything from initial data download to feature engineering and data splitting.

For information about other data processors like Alpaca, WRDS, and international market sources, see [Data Processors](#2.1). For details about how preprocessed data flows into trading environments, see [Environment Layer](#3).

## Overview

The data downloaders and preprocessors provide a standardized pipeline for acquiring financial data and converting it into the format required by FinRL's trading environments. The system handles data from various sources, applies technical indicators, manages risk metrics, and splits data appropriately for machine learning workflows.

```mermaid
graph TD
    subgraph "Data Download"
        YD["YahooDownloader"]
        YF["yfinance library"]
        API["Yahoo Finance API"]
    end
    
    subgraph "Data Processing"
        FE["FeatureEngineer"]
        TECH["Technical Indicators"]
        VIX["VIX Integration"]
        TURB["Turbulence Index"]
    end
    
    subgraph "Data Organization"
        DS["data_split()"]
        TRAIN["Training Data"]
        TEST["Testing Data"]
        TRADE["Trading Data"]
    end
    
    subgraph "Output Format"
        DF["Standardized DataFrame"]
        COLS["date, open, high, low, close, volume, tic, day"]
        INDICATORS_OUT["Technical Indicator Columns"]
    end
    
    API --> YF
    YF --> YD
    YD --> FE
    FE --> TECH
    FE --> VIX
    FE --> TURB
    TECH --> DS
    VIX --> DS
    TURB --> DS
    DS --> TRAIN
    DS --> TEST
    DS --> TRADE
    TRAIN --> DF
    TEST --> DF
    TRADE --> DF
    DF --> COLS
    DF --> INDICATORS_OUT
```

Sources: [finrl/meta/preprocessor/yahoodownloader.py:1-123](), [examples/Stock_NeurIPS2018_1_Data.ipynb:45-55]()

## YahooDownloader

The `YahooDownloader` class serves as the primary interface for acquiring historical market data from Yahoo Finance. It provides a standardized way to download OHLCV (Open, High, Low, Close, Volume) data for multiple tickers over specified date ranges.

### Core Functionality

The `YahooDownloader` class implements the following key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(start_date, end_date, ticker_list)` | Initialize downloader with date range and tickers | None |
| `fetch_data(proxy=None, auto_adjust=False)` | Download and standardize market data | `pd.DataFrame` |
| `_adjust_prices(data_df)` | Apply price adjustments using adjusted close | `pd.DataFrame` |
| `select_equal_rows_stock(df)` | Filter tickers with sufficient data points | `pd.DataFrame` |

```mermaid
graph LR
    subgraph "YahooDownloader Methods"
        INIT["__init__()"]
        FETCH["fetch_data()"]
        ADJUST["_adjust_prices()"]
        SELECT["select_equal_rows_stock()"]
    end
    
    subgraph "Data Flow"
        PARAMS["start_date, end_date, ticker_list"]
        YFINANCE["yf.download()"]
        RAW["Raw OHLCV Data"]
        STANDARDIZED["Standardized DataFrame"]
        ADJUSTED["Price-Adjusted Data"]
        FILTERED["Filtered Dataset"]
    end
    
    PARAMS --> INIT
    INIT --> FETCH
    FETCH --> YFINANCE
    YFINANCE --> RAW
    RAW --> STANDARDIZED
    STANDARDIZED --> ADJUST
    ADJUST --> ADJUSTED
    ADJUSTED --> SELECT
    SELECT --> FILTERED
```

Sources: [finrl/meta/preprocessor/yahoodownloader.py:31-123]()

### Data Standardization Process

The `fetch_data()` method performs several critical data standardization steps:

1. **Column Standardization**: Maps Yahoo Finance column names to FinRL conventions
2. **Price Adjustment**: Uses adjusted close prices to account for stock splits and dividends  
3. **Date Processing**: Converts dates to string format and adds day-of-week information
4. **Data Cleaning**: Removes missing values and resets indices
5. **Sorting**: Orders data by date and ticker for consistent processing

The standardized output format includes these columns:

```python
# Standard output columns from YahooDownloader
columns = ["date", "open", "high", "low", "close", "volume", "tic", "day"]
```

Key transformations applied:

- `Date` → `date` (string format: "YYYY-MM-DD")
- `Adj Close` → Used for price adjustments, then dropped
- `Close` → `close` (adjusted using adj close ratio)
- Day of week added as `day` (0=Monday, 4=Friday)
- Ticker symbol stored as `tic`

Sources: [finrl/meta/preprocessor/yahoodownloader.py:71-102](), [finrl/meta/preprocessor/yahoodownloader.py:104-111]()

## Feature Engineering

The `FeatureEngineer` class transforms raw OHLCV data into a comprehensive feature set suitable for machine learning models. This includes technical indicators, volatility measures, and risk metrics.

### Technical Indicators Integration

FinRL supports a wide range of technical indicators through the `INDICATORS` configuration:

```mermaid
graph TD
    subgraph "FeatureEngineer Configuration"
        FE_INIT["FeatureEngineer(use_technical_indicator=True, tech_indicator_list=INDICATORS, use_vix=True, use_turbulence=True)"]
    end
    
    subgraph "Technical Indicators"
        MACD["MACD - Moving Average Convergence Divergence"]
        BOLL["Bollinger Bands - boll_ub, boll_lb"]
        RSI["RSI - Relative Strength Index"]
        CCI["CCI - Commodity Channel Index"]
        DX["DX - Directional Movement Index"]
        SMA["SMA - Simple Moving Averages"]
    end
    
    subgraph "Risk Indicators"
        VIX_IND["VIX - Volatility Index"]
        TURB_IND["Turbulence Index"]
    end
    
    subgraph "Output Features"
        TECH_COLS["Technical Indicator Columns"]
        RISK_COLS["Risk Metric Columns"]
        COMBINED["Enhanced Feature DataFrame"]
    end
    
    FE_INIT --> MACD
    FE_INIT --> BOLL
    FE_INIT --> RSI
    FE_INIT --> CCI
    FE_INIT --> DX
    FE_INIT --> SMA
    FE_INIT --> VIX_IND
    FE_INIT --> TURB_IND
    
    MACD --> TECH_COLS
    BOLL --> TECH_COLS
    RSI --> TECH_COLS
    CCI --> TECH_COLS
    DX --> TECH_COLS
    SMA --> TECH_COLS
    
    VIX_IND --> RISK_COLS
    TURB_IND --> RISK_COLS
    
    TECH_COLS --> COMBINED
    RISK_COLS --> COMBINED
```

Sources: [examples/Stock_NeurIPS2018_1_Data.ipynb:970-976](), [finrl/config.py]() (INDICATORS reference)

### Feature Engineering Pipeline

The feature engineering process follows this sequence:

1. **Technical Indicator Calculation**: Computes indicators like MACD, RSI, Bollinger Bands
2. **VIX Integration**: Adds volatility index data from Yahoo Finance  
3. **Turbulence Index**: Calculates market turbulence metrics for risk assessment
4. **Data Completion**: Handles missing values and ensures data consistency

Example of the complete feature engineering workflow:

```python
# From the example notebook
fe = FeatureEngineer(use_technical_indicator=True,
                     tech_indicator_list = INDICATORS,
                     use_vix=True,
                     use_turbulence=True,
                     user_defined_feature = False)

processed = fe.preprocess_data(df_raw)
```

The resulting DataFrame includes the original OHLCV data plus additional feature columns for each technical indicator, creating a rich feature space for DRL training.

Sources: [examples/Stock_NeurIPS2018_1_Data.ipynb:970-976](), [examples/Stock_NeurIPS2018_1_Data.ipynb:1241-1261]()

## Data Splitting Functionality

The `data_split()` function provides temporal data partitioning essential for time series machine learning. It enables proper separation of training, validation, and testing periods while maintaining chronological order.

### Data Split Implementation

```mermaid
graph LR
    subgraph "Input Data"
        FULL_DF["Full Processed DataFrame"]
        START_DATE["start_date parameter"]
        END_DATE["end_date parameter"]
    end
    
    subgraph "data_split() Function"
        FILTER["Date Range Filtering"]
        SUBSET["DataFrame Subsetting"]
    end
    
    subgraph "Output Splits"
        TRAIN_DATA["Training Dataset"]
        TEST_DATA["Testing Dataset"] 
        TRADE_DATA["Trading Dataset"]
    end
    
    subgraph "Usage Patterns"
        TEMPORAL["Temporal Validation"]
        ROLLING["Rolling Window"]
        ENSEMBLE["Ensemble Training"]
    end
    
    FULL_DF --> FILTER
    START_DATE --> FILTER
    END_DATE --> FILTER
    FILTER --> SUBSET
    SUBSET --> TRAIN_DATA
    SUBSET --> TEST_DATA
    SUBSET --> TRADE_DATA
    
    TRAIN_DATA --> TEMPORAL
    TEST_DATA --> TEMPORAL
    TRAIN_DATA --> ROLLING
    TRAIN_DATA --> ENSEMBLE
```

Sources: [finrl/meta/preprocessor/preprocessors.py]() (data_split function), [examples/Stock_NeurIPS2018_1_Data.ipynb:1311-1314]()

### Integration with DRL Training

The data splitting functionality integrates closely with FinRL's training pipeline:

| Split Type | Purpose | Usage in FinRL |
|------------|---------|----------------|
| Training Data | Model training | Used by DRL agents during learning phase |
| Validation Data | Hyperparameter tuning | Used in ensemble strategies for model selection |
| Testing Data | Performance evaluation | Backtesting trained models |
| Trading Data | Live deployment | Paper trading and live trading execution |

The `DRLEnsembleAgent` class demonstrates advanced usage of data splitting for rolling window validation and model retraining:

```python
# Example from ensemble agent
train = data_split(self.df, 
                   start=self.train_period[0],
                   end=self.unique_trade_date[i - self.rebalance_window - self.validation_window])

validation = data_split(self.df,
                        start=self.unique_trade_date[i - self.rebalance_window - self.validation_window],
                        end=self.unique_trade_date[i - self.rebalance_window])
```

Sources: [finrl/agents/stablebaselines3/models.py:572-604](), [finrl/agents/stablebaselines3/models.py:598-604]()

## Integration with FinRL Pipeline

The data downloaders and preprocessors integrate seamlessly with FinRL's broader train-test-trade pipeline, providing the foundation for all downstream components.

### System Integration Flow

```mermaid
graph TB
    subgraph "Data Layer Components"
        YDD["YahooDownloader.fetch_data()"]
        FEP["FeatureEngineer.preprocess_data()"]
        DS["data_split()"]
    end
    
    subgraph "Environment Layer"
        STE["StockTradingEnv"]
        ENV_INIT["Environment Initialization"]
        STATE_SPACE["State Space Construction"]
    end
    
    subgraph "Agent Layer"
        DRL_AGENT["DRLAgent"]
        TRAINING["Model Training"]
        PREDICTION["Model Prediction"]
    end
    
    subgraph "Trading Pipeline"
        PAPER_TRADE["Paper Trading"]
        LIVE_TRADE["Live Trading"]
        BACKTEST["Backtesting"]
    end
    
    YDD --> FEP
    FEP --> DS
    DS --> ENV_INIT
    ENV_INIT --> STE
    STE --> STATE_SPACE
    STATE_SPACE --> DRL_AGENT
    DRL_AGENT --> TRAINING
    DRL_AGENT --> PREDICTION
    TRAINING --> BACKTEST
    PREDICTION --> PAPER_TRADE
    PREDICTION --> LIVE_TRADE
```

Sources: [finrl/agents/stablebaselines3/models.py:22](), [examples/FinRL_PaperTrading_Demo_refactored.py:80-97]()

### Data Format Requirements

The preprocessed data must meet specific format requirements for compatibility with FinRL environments:

- **Chronological Ordering**: Data sorted by date, then ticker
- **Complete Time Series**: No missing dates within the specified range  
- **Standardized Columns**: Consistent naming convention across all data sources
- **Numeric Features**: All indicators and prices in float format
- **Categorical Labels**: Ticker symbols and date strings properly formatted

### Environment Construction

Trading environments consume the preprocessed data to construct state spaces and manage trading simulations:

```python
# Environment initialization with preprocessed data
env = StockTradingEnv(
    df=processed_data,  # Output from data preprocessing pipeline
    stock_dim=len(ticker_list),
    hmax=100,
    initial_amount=1000000,
    # ... other parameters
)
```

The environment uses the preprocessed data to:
- Initialize state space dimensions based on available features
- Provide price and volume data for trading decisions
- Calculate rewards based on portfolio performance
- Manage technical indicators for agent observation space

Sources: [finrl/agents/stablebaselines3/models.py:360-380](), [finrl/meta/env_stock_trading/env_stocktrading.py]() (environment initialization)

---

# Page: Environment Layer

# Environment Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Stock_NeurIPS2018_2_Train.ipynb](examples/Stock_NeurIPS2018_2_Train.ipynb)
- [examples/Stock_NeurIPS2018_3_Backtest.ipynb](examples/Stock_NeurIPS2018_3_Backtest.ipynb)
- [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py](finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py)
- [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py](finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py)
- [finrl/meta/env_portfolio_allocation/env_portfolio.py](finrl/meta/env_portfolio_allocation/env_portfolio.py)
- [finrl/meta/env_stock_trading/env_nas100_wrds.py](finrl/meta/env_stock_trading/env_nas100_wrds.py)
- [finrl/meta/env_stock_trading/env_stock_papertrading.py](finrl/meta/env_stock_trading/env_stock_papertrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading.py](finrl/meta/env_stock_trading/env_stocktrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py](finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py)
- [finrl/meta/env_stock_trading/env_stocktrading_np.py](finrl/meta/env_stock_trading/env_stocktrading_np.py)
- [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py](finrl/meta/env_stock_trading/env_stocktrading_stoploss.py)
- [finrl/meta/paper_trading/alpaca.py](finrl/meta/paper_trading/alpaca.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



The Environment Layer provides standardized trading simulations that implement the OpenAI Gym interface, enabling DRL agents to learn and execute trading strategies across different asset classes and market conditions. This layer serves as the bridge between market data and DRL agents, handling state representation, action execution, and reward calculation.

For information about DRL agent integration, see page 4 (Agent Layer). The Environment Layer consists of two main categories: the core `StockTradingEnv` covered in section 3.1, and specialized environments for portfolio optimization, cryptocurrency trading, and paper trading covered in section 3.2.

## Environment Architecture

The Environment Layer implements multiple specialized environments that follow the standard Gym interface pattern. Each environment simulates different trading scenarios and asset classes, organized into two main categories.

### Environment Class Hierarchy

```mermaid
graph TB
    subgraph "Core StockTradingEnv (Section 3.1)"
        STE["StockTradingEnv<br/>env_stocktrading.py"]
        STEN["StockTradingEnv<br/>env_stocktrading_np.py"]
        STEC["StockTradingEnvCashpenalty<br/>env_stocktrading_cashpenalty.py"] 
        STES["StockTradingEnvStopLoss<br/>env_stocktrading_stoploss.py"]
    end
    
    subgraph "Specialized Environments (Section 3.2)"
        SPE["StockPortfolioEnv<br/>env_portfolio.py"]
        APT["AlpacaPaperTrading<br/>env_stock_papertrading.py"]
        BTE["BitcoinEnv<br/>env_btc_ccxt.py"]
        MCE["CryptoEnv<br/>env_multiple_crypto.py"]
        STEN100["StockEnvNAS100<br/>env_nas100_wrds.py"]
    end
    
    subgraph "OpenAI Gym Interface"
        RESET["reset()"]
        STEP["step(actions)"]
        RENDER["render()"]
        SPACES["action_space<br/>observation_space"]
    end
    
    STE --> RESET
    STE --> STEP
    STE --> RENDER
    STE --> SPACES
    SPE --> RESET
    BTE --> RESET
    MCE --> RESET
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:19-568](), [finrl/meta/env_portfolio_allocation/env_portfolio.py:15-250](), [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py:6-175](), [finrl/meta/env_stock_trading/env_stocktrading_np.py:8-175]()

## Core Environment Interface

All trading environments implement the standard Gym interface with three primary methods that handle the agent-environment interaction loop.

### State-Action-Reward Cycle

```mermaid
graph LR
    STATE["State Vector<br/>[cash, prices, holdings, indicators]"]
    ACTION["Action Vector<br/>[buy/sell decisions]"]
    REWARD["Reward<br/>portfolio_change * scaling"]
    
    STATE --> ACTION
    ACTION --> REWARD
    REWARD --> STATE
    
    subgraph "Environment Methods"
        RESET_METHOD["reset()<br/>Initialize state"]
        STEP_METHOD["step(actions)<br/>Execute trades"]
        GET_STATE["_get_state()<br/>Build observation"]
    end
    
    RESET_METHOD --> STATE
    STEP_METHOD --> ACTION
    STEP_METHOD --> REWARD
    GET_STATE --> STATE
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:369-408](), [finrl/meta/env_stock_trading/env_stocktrading.py:231-367]()

### Common Environment Parameters

All trading environments share a common set of initialization parameters that define the market simulation:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `df` | pd.DataFrame | Market data with OHLCV and indicators | Historical stock data |
| `stock_dim` | int | Number of assets to trade | 30 (for DJIA) |
| `initial_amount` | int | Starting cash balance | 1,000,000 |
| `hmax` | int | Maximum shares per trade | 100 |
| `buy_cost_pct` | list[float] | Transaction costs for buying | [0.001] * stock_dim |
| `sell_cost_pct` | list[float] | Transaction costs for selling | [0.001] * stock_dim |
| `tech_indicator_list` | list[str] | Technical indicators to include | ['macd', 'rsi', 'cci'] |
| `turbulence_threshold` | float | Risk control parameter | 70 |
| `reward_scaling` | float | Reward normalization factor | 1e-4 |

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:35-58]()

## State Representation

The state space provides agents with comprehensive market information including portfolio status, price data, and technical indicators.

### State Vector Composition

```mermaid
graph TD
    STATE["State Vector"]
    
    subgraph "Portfolio Information"
        CASH["Cash Balance<br/>state[0]"]
        HOLDINGS["Share Holdings<br/>state[stock_dim+1:2*stock_dim+1]"]
    end
    
    subgraph "Market Data"
        PRICES["Current Prices<br/>state[1:stock_dim+1]"]
        TECH["Technical Indicators<br/>state[2*stock_dim+1:]"]
    end
    
    STATE --> CASH
    STATE --> HOLDINGS
    STATE --> PRICES
    STATE --> TECH
    
    TECH --> MACD["MACD"]
    TECH --> RSI["RSI"] 
    TECH --> CCI["CCI"]
    TECH --> TURBULENCE["Turbulence Index"]
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:413-466](), [finrl/meta/env_stock_trading/env_stocktrading.py:468-493]()

## Action Space and Execution

The action space defines how agents can interact with the market through buy, sell, and hold decisions.

### Action Processing Pipeline

```mermaid
graph TB
    RAW_ACTIONS["Raw Actions<br/>[-1, 1] range"]
    SCALED_ACTIONS["Scaled Actions<br/>actions * hmax"]
    SORTED_ACTIONS["Sorted Actions<br/>argsort(actions)"]
    
    subgraph "Action Execution"
        SELL_ACTIONS["Sell Actions<br/>actions < 0"]
        BUY_ACTIONS["Buy Actions<br/>actions > 0"]
    end
    
    subgraph "Trade Execution Methods"
        SELL_STOCK["_sell_stock(index, action)"]
        BUY_STOCK["_buy_stock(index, action)"]
    end
    
    subgraph "State Updates"
        UPDATE_CASH["Update Cash Balance"]
        UPDATE_HOLDINGS["Update Holdings"]
        UPDATE_COSTS["Update Transaction Costs"]
    end
    
    RAW_ACTIONS --> SCALED_ACTIONS
    SCALED_ACTIONS --> SORTED_ACTIONS
    SORTED_ACTIONS --> SELL_ACTIONS
    SORTED_ACTIONS --> BUY_ACTIONS
    
    SELL_ACTIONS --> SELL_STOCK
    BUY_ACTIONS --> BUY_STOCK
    
    SELL_STOCK --> UPDATE_CASH
    SELL_STOCK --> UPDATE_HOLDINGS
    BUY_STOCK --> UPDATE_CASH
    BUY_STOCK --> UPDATE_HOLDINGS
    
    UPDATE_CASH --> UPDATE_COSTS
    UPDATE_HOLDINGS --> UPDATE_COSTS
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:314-341](), [finrl/meta/env_stock_trading/env_stocktrading.py:113-180](), [finrl/meta/env_stock_trading/env_stocktrading.py:182-224]()

## Environment Categories

The Environment Layer provides two main categories of trading environments, each designed for specific use cases and trading strategies.

### StockTradingEnv and Variants (Section 3.1)

The core `StockTradingEnv` class provides the foundation for stock trading simulations with multiple specialized variants:

| Environment | File | Specialization |
|-------------|------|----------------|
| `StockTradingEnv` | env_stocktrading.py | Standard stock trading with full features |
| `StockTradingEnv` | env_stocktrading_np.py | NumPy-optimized for performance |
| `StockTradingEnvCashpenalty` | env_stocktrading_cashpenalty.py | Penalizes low cash reserves |
| `StockTradingEnvStopLoss` | env_stocktrading_stoploss.py | Implements stop-loss mechanisms |

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:19](), [finrl/meta/env_stock_trading/env_stocktrading_np.py:8](), [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py:19](), [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py:19]()

### Specialized Trading Environments (Section 3.2)

```mermaid
graph TD
    subgraph "Portfolio Optimization"
        SPE["StockPortfolioEnv<br/>Weight-based allocation"]
    end
    
    subgraph "Cryptocurrency Trading"
        BTC["BitcoinEnv<br/>Single BTC trading"]
        MULTI["CryptoEnv<br/>Multiple cryptocurrencies"]
    end
    
    subgraph "Paper Trading"
        APT["AlpacaPaperTrading<br/>Live market integration"]
        PST["PaperTradingAlpaca<br/>Real-time execution"]
    end
    
    subgraph "Market-Specific"
        NAS100["StockEnvNAS100<br/>NASDAQ-100 focused"]
    end
    
    SPE --> WEIGHTS["Portfolio weights as actions"]
    BTC --> SINGLE["Single asset focus"]
    MULTI --> MULTIPLE["Multi-asset crypto"]
    APT --> LIVE["Live API integration"]
    NAS100 --> SPECIFIC["Market-specific optimizations"]
```

**Sources:** [finrl/meta/env_portfolio_allocation/env_portfolio.py:15-250](), [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py:6-175](), [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py:6-122](), [finrl/meta/paper_trading/alpaca.py:19-423](), [finrl/meta/env_stock_trading/env_nas100_wrds.py:14-191]()

## Risk Management Features

Trading environments incorporate various risk management mechanisms to ensure realistic trading constraints.

### Turbulence-Based Risk Control

```mermaid
graph TD
    TURBULENCE["Turbulence Index<br/>Market volatility measure"]
    THRESHOLD["turbulence_threshold<br/>Risk tolerance"]
    
    DECISION{"turbulence >= threshold?"}
    
    NORMAL_TRADING["Normal Trading<br/>Execute buy/sell actions"]
    LIQUIDATION["Liquidation Mode<br/>Sell all positions"]
    
    TURBULENCE --> DECISION
    THRESHOLD --> DECISION
    
    DECISION -->|No| NORMAL_TRADING
    DECISION -->|Yes| LIQUIDATION
    
    NORMAL_TRADING --> BUY_STOCK["_buy_stock()"]
    NORMAL_TRADING --> SELL_STOCK["_sell_stock()"]
    LIQUIDATION --> FORCE_SELL["Force sell all holdings"]
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:149-178](), [finrl/meta/env_stock_trading/env_stocktrading.py:318-320]()

### Transaction Cost Implementation

All environments implement realistic transaction costs that affect both trades and rewards:

- **Buy costs**: `price * shares * (1 + buy_cost_pct)`
- **Sell costs**: `price * shares * (1 - sell_cost_pct)`
- **Cost tracking**: Accumulated in `self.cost` for performance analysis

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:196-207](), [finrl/meta/env_stock_trading/env_stocktrading.py:126-139]()

## Integration with Data Layer

Market environments receive processed data from the data layer and provide standardized interfaces for agent training and evaluation.

### Data Flow Integration

```mermaid
graph LR
    subgraph "Data Layer"
        PROCESSOR["DataProcessor<br/>Yahoo/Alpaca/WRDS"]
        FEATURES["FeatureEngineer<br/>Technical indicators"]
    end
    
    subgraph "Environment Layer"
        ENV_INIT["Environment Initialization<br/>df, indicators, config"]
        STATE_BUILD["State Construction<br/>_initiate_state()"]
    end
    
    subgraph "Agent Layer"
        AGENT["DRLAgent<br/>PPO/SAC/DDPG"]
        TRAINING["Training Loop<br/>reset/step/reward"]
    end
    
    PROCESSOR --> ENV_INIT
    FEATURES --> ENV_INIT
    ENV_INIT --> STATE_BUILD
    STATE_BUILD --> AGENT
    AGENT --> TRAINING
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading.py:75-87](), [examples/Stock_NeurIPS2018_2_Train.ipynb:216-218]()

---

# Page: StockTradingEnv

# StockTradingEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Stock_NeurIPS2018_2_Train.ipynb](examples/Stock_NeurIPS2018_2_Train.ipynb)
- [examples/Stock_NeurIPS2018_3_Backtest.ipynb](examples/Stock_NeurIPS2018_3_Backtest.ipynb)
- [finrl/meta/env_stock_trading/env_stock_papertrading.py](finrl/meta/env_stock_trading/env_stock_papertrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading.py](finrl/meta/env_stock_trading/env_stocktrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading_np.py](finrl/meta/env_stock_trading/env_stocktrading_np.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the core `StockTradingEnv` class, which provides a standard OpenAI Gym-style environment for stock trading simulations in FinRL. This environment serves as the primary interface between DRL algorithms and market data, enabling agents to learn trading strategies through reinforcement learning.

For specialized trading environments like portfolio optimization and cryptocurrency trading, see [Specialized Trading Environments](#3.2).

## Overview

`StockTradingEnv` is a gymnasium-compatible environment that simulates multi-asset stock trading with realistic market features including transaction costs, turbulence-based risk management, and technical indicators. The environment transforms historical market data into a format suitable for reinforcement learning training and testing.

```mermaid
graph TB
    subgraph "StockTradingEnv Architecture"
        DATA["Market Data<br/>(df: DataFrame)"] --> ENV["StockTradingEnv"]
        ENV --> AGENT["DRL Agent"]
        AGENT --> ACTION["Actions<br/>(buy/sell/hold)"]
        ACTION --> ENV
        ENV --> STATE["State<br/>(cash + prices + holdings + indicators)"]
        STATE --> AGENT
        ENV --> REWARD["Reward<br/>(portfolio value change)"]
        REWARD --> AGENT
    end
    
    subgraph "Core Methods"
        INIT["__init__()"]
        STEP["step()"]
        RESET["reset()"]
        BUY["_buy_stock()"]
        SELL["_sell_stock()"]
    end
    
    ENV -.-> INIT
    ENV -.-> STEP
    ENV -.-> RESET
    STEP -.-> BUY
    STEP -.-> SELL
```

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:19-568]()

## State Space Design

The environment maintains a comprehensive state representation that includes market information and portfolio status:

```mermaid
graph LR
    subgraph "State Vector Components"
        CASH["Cash Balance<br/>state[0]"]
        PRICES["Stock Prices<br/>state[1:stock_dim+1]"]
        HOLDINGS["Stock Holdings<br/>state[stock_dim+1:2*stock_dim+1]"]
        TECH["Technical Indicators<br/>state[2*stock_dim+1:]"]
    end
    
    subgraph "State Construction"
        INITIATE["_initiate_state()"]
        UPDATE["_update_state()"]
    end
    
    CASH --> STATE["Complete State Vector"]
    PRICES --> STATE
    HOLDINGS --> STATE
    TECH --> STATE
    
    STATE --> INITIATE
    STATE --> UPDATE
```

The state space dimension is calculated as: `1 + 2 * stock_dim + len(tech_indicator_list) * stock_dim`

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:68-74](), [finrl/meta/env_stock_trading/env_stocktrading.py:413-466](), [finrl/meta/env_stock_trading/env_stocktrading.py:468-493]()

## Action Execution Flow

The environment processes actions through a sophisticated pipeline that handles market constraints and risk management:

```mermaid
graph TD
    ACTION_INPUT["Action Input<br/>(continuous values [-1,1])"] --> SCALE["Scale Actions<br/>actions * hmax"]
    SCALE --> CONVERT["Convert to Integer<br/>actions.astype(int)"]
    CONVERT --> TURBULENCE_CHECK{"Turbulence Check<br/>turbulence >= threshold?"}
    
    TURBULENCE_CHECK -->|Yes| LIQUIDATE["Force Liquidation<br/>actions = [-hmax] * stock_dim"]
    TURBULENCE_CHECK -->|No| SORT["Sort Actions<br/>argsort_actions = np.argsort(actions)"]
    
    LIQUIDATE --> SELL_EXECUTION
    SORT --> SELL_INDEX["Get Sell Indices<br/>actions < 0"]
    SORT --> BUY_INDEX["Get Buy Indices<br/>actions > 0"]
    
    SELL_INDEX --> SELL_EXECUTION["Execute Sells<br/>_sell_stock()"]
    BUY_INDEX --> BUY_EXECUTION["Execute Buys<br/>_buy_stock()"]
    
    SELL_EXECUTION --> UPDATE_STATE["Update Portfolio State"]
    BUY_EXECUTION --> UPDATE_STATE
```

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:314-341](), [finrl/meta/env_stock_trading/env_stocktrading.py:113-180](), [finrl/meta/env_stock_trading/env_stocktrading.py:182-224]()

## Core Components

### State Representation

| Component | Description | State Indices |
|-----------|-------------|---------------|
| Cash Balance | Available cash for trading | `state[0]` |
| Stock Prices | Current market prices | `state[1:stock_dim+1]` |
| Stock Holdings | Number of shares owned | `state[stock_dim+1:2*stock_dim+1]` |
| Technical Indicators | MACD, RSI, CCI, DX | `state[2*stock_dim+1:]` |

### Action Space

The action space is a continuous Box space with shape `(stock_dim,)` and range `[-1, 1]`. Actions are scaled by `hmax` parameter to determine the number of shares to trade.

- **Positive values**: Buy orders
- **Negative values**: Sell orders  
- **Zero**: Hold position

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:71]()

### Reward Function

The reward is calculated as the change in total portfolio value between time steps:

```
reward = (end_total_asset - begin_total_asset) * reward_scaling
```

Where `total_asset = cash + sum(stock_prices * stock_holdings)`

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:360-362]()

## Key Features

### Transaction Costs
The environment models realistic trading costs through `buy_cost_pct` and `sell_cost_pct` parameters, which are applied to all buy and sell transactions respectively.

### Turbulence-Based Risk Management
When market turbulence exceeds the `turbulence_threshold`, the environment automatically liquidates all positions to protect against extreme market conditions.

### Technical Indicators Integration
The environment seamlessly integrates technical indicators from the `tech_indicator_list` into the state space, enabling agents to make decisions based on technical analysis signals.

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:27-30](), [finrl/meta/env_stock_trading/env_stocktrading.py:149-176](), [finrl/meta/env_stock_trading/env_stocktrading.py:47]()

## Implementation Variants

### Standard Implementation
The primary implementation in [finrl/meta/env_stock_trading/env_stocktrading.py]() provides full compatibility with OpenAI Gym and Stable Baselines3.

### NumPy-Optimized Version  
An alternative implementation in [finrl/meta/env_stock_trading/env_stocktrading_np.py]() offers improved performance through NumPy vectorization and simplified state management.

| Feature | Standard | NumPy-Optimized |
|---------|----------|-----------------|
| State Management | DataFrame-based | Array-based |
| Performance | Standard | Optimized |
| Compatibility | Full Gym | ElegantRL focused |
| Memory Usage | Higher | Lower |

Sources: [finrl/meta/env_stock_trading/env_stocktrading.py:1-568](), [finrl/meta/env_stock_trading/env_stocktrading_np.py:1-175]()

## Usage Patterns

### Environment Construction
```python
env_kwargs = {
    "hmax": 100,
    "initial_amount": 1000000,
    "buy_cost_pct": [0.001] * stock_dimension,
    "sell_cost_pct": [0.001] * stock_dimension,
    "state_space": state_space,
    "stock_dim": stock_dimension,
    "tech_indicator_list": INDICATORS,
    "action_space": stock_dimension,
    "reward_scaling": 1e-4
}

env = StockTradingEnv(df=data, **env_kwargs)
```

### Integration with DRL Libraries
The environment provides compatibility layers for major DRL libraries through the `get_sb_env()` method for Stable Baselines3 integration.

Sources: [examples/Stock_NeurIPS2018_2_Train.ipynb:194-210](), [finrl/meta/env_stock_trading/env_stocktrading.py:564-567]()

---

# Page: Specialized Trading Environments

# Specialized Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/FinRL_PortfolioOptimizationEnv_Demo.ipynb](examples/FinRL_PortfolioOptimizationEnv_Demo.ipynb)
- [finrl/agents/portfolio_optimization/README.md](finrl/agents/portfolio_optimization/README.md)
- [finrl/agents/portfolio_optimization/__init__.py](finrl/agents/portfolio_optimization/__init__.py)
- [finrl/agents/portfolio_optimization/algorithms.py](finrl/agents/portfolio_optimization/algorithms.py)
- [finrl/agents/portfolio_optimization/architectures.py](finrl/agents/portfolio_optimization/architectures.py)
- [finrl/agents/portfolio_optimization/models.py](finrl/agents/portfolio_optimization/models.py)
- [finrl/agents/portfolio_optimization/utils.py](finrl/agents/portfolio_optimization/utils.py)
- [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py](finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py)
- [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py](finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py)
- [finrl/meta/env_portfolio_allocation/env_portfolio.py](finrl/meta/env_portfolio_allocation/env_portfolio.py)
- [finrl/meta/env_portfolio_optimization/README.md](finrl/meta/env_portfolio_optimization/README.md)
- [finrl/meta/env_portfolio_optimization/__init__.py](finrl/meta/env_portfolio_optimization/__init__.py)
- [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py](finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py)
- [finrl/meta/env_stock_trading/env_nas100_wrds.py](finrl/meta/env_stock_trading/env_nas100_wrds.py)
- [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py](finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py)
- [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py](finrl/meta/env_stock_trading/env_stocktrading_stoploss.py)
- [finrl/meta/paper_trading/alpaca.py](finrl/meta/paper_trading/alpaca.py)
- [finrl/meta/preprocessor/preprocessors.py](finrl/meta/preprocessor/preprocessors.py)
- [unit_tests/preprocessors/test_groupby_scaler.py](unit_tests/preprocessors/test_groupby_scaler.py)

</details>



This document covers FinRL's specialized trading environments that extend beyond the core `StockTradingEnv` to support specific trading scenarios, asset classes, and risk management strategies. These environments implement domain-specific features such as portfolio optimization, cryptocurrency trading, paper trading integration, and advanced risk controls.

For information about the core stock trading environment, see [StockTradingEnv](#3.1). For details about the overall environment architecture and design principles, see [Environment Layer](#3).

## Portfolio Optimization Environment

The `PortfolioOptimizationEnv` provides a gym-compatible environment specifically designed for portfolio allocation problems where agents learn to determine optimal portfolio weights across multiple assets.

```mermaid
graph TB
    subgraph "Portfolio Optimization System"
        POE["PortfolioOptimizationEnv"]
        AGENTS["Portfolio Optimization Agents"]
        ARCHS["Neural Architectures"]
    end
    
    subgraph "Data Input"
        DF["DataFrame<br/>time, tic, features"]
        NORM["Data Normalization<br/>GroupByScaler"]
    end
    
    subgraph "Agent Architectures"
        EIIE["EIIE<br/>Ensemble Independent Evaluators"]
        EI3["EI3<br/>Inception Architecture"]
        GPM["GPM<br/>Graph Portfolio Management"]
    end
    
    subgraph "Training Algorithm"
        PG["PolicyGradient"]
        REPLAY["ReplayBuffer"]
        PVM["Portfolio Vector Memory"]
    end
    
    DF --> NORM
    NORM --> POE
    POE --> AGENTS
    AGENTS --> ARCHS
    
    ARCHS --> EIIE
    ARCHS --> EI3
    ARCHS --> GPM
    
    AGENTS --> PG
    PG --> REPLAY
    PG --> PVM
```

### Core Implementation

The `PortfolioOptimizationEnv` class implements a continuous portfolio rebalancing environment where actions represent portfolio weights and observations contain market time series data.

**Key Features:**
- **Action Space**: `Box(low=0, high=1, shape=(n+1,))` representing portfolio weights for n assets plus cash
- **Observation Space**: 3D array `(features, assets, time_window)` or Dict with state and last action
- **Reward Function**: `log(portfolio_value_t / portfolio_value_{t-1})`
- **Commission Models**: Transaction Remainder Factor (TRF) and Weights Vector Modifier (WVM)

**State Management:**
The environment maintains portfolio state through time windows and supports both Box and Dict observation spaces depending on the `return_last_action` parameter.

**Portfolio Vector Memory (PVM):**
The system uses a specialized memory structure to track portfolio weights across time steps, enabling architectures that depend on previous allocation decisions.

Sources: [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py:31-658](), [finrl/agents/portfolio_optimization/utils.py:11-37]()

### Specialized Neural Architectures

FinRL provides three research-backed neural architectures specifically designed for portfolio optimization:

```mermaid
graph LR
    subgraph "EIIE Architecture"
        INPUT1["Input<br/>(f,n,t)"]
        CONV1["Conv2D Layers"]
        CONCAT1["Concatenate with<br/>Last Portfolio Weights"]
        SOFTMAX1["Softmax Output<br/>(n+1,)"]
    end
    
    subgraph "EI3 Architecture"  
        INPUT2["Input<br/>(f,n,t)"]
        SHORT["Short-term<br/>Conv (k=3)"]
        MID["Medium-term<br/>Conv (k=21)"]
        LONG["Long-term<br/>MaxPool"]
        COMBINE["Feature Fusion"]
        SOFTMAX2["Softmax Output<br/>(n+1,)"]
    end
    
    subgraph "GPM Architecture"
        INPUT3["Input<br/>(f,n,t)"]
        TEMP["Temporal Features<br/>Short/Mid/Long"]
        GRAPH["Graph Convolution<br/>RGCN Layers"]
        SELECT["Node Selection"]
        SOFTMAX3["Softmax Output<br/>(n+1,)"]
    end
    
    INPUT1 --> CONV1 --> CONCAT1 --> SOFTMAX1
    INPUT2 --> SHORT
    INPUT2 --> MID  
    INPUT2 --> LONG
    SHORT --> COMBINE
    MID --> COMBINE
    LONG --> COMBINE
    COMBINE --> SOFTMAX2
    
    INPUT3 --> TEMP --> GRAPH --> SELECT --> SOFTMAX3
```

**EIIE (Ensemble of Identical Independent Evaluators):**
- Implements convolutional layers over time series data
- Incorporates last portfolio weights as input features
- Designed for basic portfolio optimization tasks

**EI3 (Ensemble of Identical Independent Inception):**
- Multi-scale temporal feature extraction with different kernel sizes
- Captures short-term (k=3), medium-term (k=21), and long-term patterns
- Enhanced feature fusion for better temporal modeling

**GPM (Graph-based Portfolio Management):**
- Integrates graph neural networks with temporal convolutions
- Models relationships between assets through graph structure
- Supports arbitrary node selection for portfolio construction

Sources: [finrl/agents/portfolio_optimization/architectures.py:13-530]()

### Training Algorithm

The portfolio optimization system uses a specialized Policy Gradient algorithm tailored for financial environments:

```mermaid
graph TD
    INIT["Initialize Policy Network<br/>ReplayBuffer, PVM"]
    EPISODE["Start Episode"]
    RESET["Reset Environment<br/>Reset PVM"]
    
    STEP["Environment Step"]
    ACTION["Generate Action<br/>policy(obs, last_action)"]
    BUFFER["Store Experience<br/>(obs, last_action, price_var, trf_mu)"]
    
    CHECK["Buffer Full?"]
    GRADIENT["Gradient Ascent<br/>Maximize Portfolio Value"]
    UPDATE["Update Policy"]
    
    DONE["Episode Done?"]
    FINAL["Final Gradient Update"]
    
    INIT --> EPISODE
    EPISODE --> RESET
    RESET --> STEP
    STEP --> ACTION
    ACTION --> BUFFER
    BUFFER --> CHECK
    CHECK -->|Yes| GRADIENT
    CHECK -->|No| STEP
    GRADIENT --> UPDATE
    UPDATE --> STEP
    STEP --> DONE
    DONE -->|No| STEP
    DONE -->|Yes| FINAL
    FINAL --> EPISODE
```

**Key Algorithm Features:**
- **Sequential Batch Processing**: Samples sequential experiences rather than random batches
- **Portfolio Value Objective**: Maximizes `log(sum(portfolio_weights * price_variations * transaction_factors))`
- **Online Learning**: Supports online policy updates during testing phases
- **Experience Replay**: Uses custom replay buffer for financial time series

Sources: [finrl/agents/portfolio_optimization/algorithms.py:18-259](), [finrl/agents/portfolio_optimization/models.py:13-109]()

## Cryptocurrency Trading Environments

FinRL provides specialized environments for cryptocurrency trading with support for both single-asset and multi-asset scenarios.

### Bitcoin Environment

The `BitcoinEnv` implements a focused Bitcoin trading environment with specialized state normalization and reward scaling:

**Key Features:**
- **Single Asset Focus**: Optimized for Bitcoin-only trading strategies
- **Custom State Normalization**: Technical indicators scaled by powers of 2 for numerical stability
- **Gamma Reward System**: Implements discounted cumulative rewards with gamma factor
- **Data Segmentation**: Built-in train/test/trade data splitting

**State Representation:**
```
[account*2^-18, price*2^-15, tech_indicators*2^-X, stocks*2^-4]
```

Sources: [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py:6-221]()

### Multi-Cryptocurrency Environment  

The `CryptoEnv` extends cryptocurrency trading to multiple digital assets with normalized action spaces:

```mermaid
graph TB
    subgraph "CryptoEnv Architecture"
        CONFIG["Config Dictionary<br/>price_array, tech_array"]
        NORMALIZER["Action Normalizer<br/>Asset-specific scaling"]
        STATE["State Vector<br/>cash + stocks + tech_history"]
        ACTIONS["Action Processing<br/>Buy/Sell decisions"]
    end
    
    subgraph "Multi-Asset Management"
        CASH["Cash Balance"]
        STOCKS["Stock Holdings<br/>per cryptocurrency"]
        PRICES["Current Prices<br/>all cryptocurrencies"]
        COSTS["Transaction Costs<br/>buy_cost_pct, sell_cost_pct"]
    end
    
    CONFIG --> NORMALIZER
    CONFIG --> STATE
    STATE --> ACTIONS
    ACTIONS --> CASH
    ACTIONS --> STOCKS
    PRICES --> ACTIONS
    COSTS --> ACTIONS
```

**Dynamic Action Normalization:**
The environment automatically generates action normalizers based on asset price magnitudes to handle the wide range of cryptocurrency values.

Sources: [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py:6-122]()

## Paper Trading Environment

The `PaperTradingAlpaca` class bridges trained RL models with live market data through the Alpaca trading API, enabling real-time paper trading and live deployment.

```mermaid
graph TB
    subgraph "Paper Trading System"
        MODEL["Trained DRL Model<br/>PPO/SAC/etc"]
        ALPACA_API["Alpaca Trading API<br/>Paper/Live Account"]
        DATA_PROCESSOR["AlpacaProcessor<br/>Real-time data"]
        ORDER_SYSTEM["Order Management<br/>Threading support"]
    end
    
    subgraph "Model Integration"
        ELEGANTRL["ElegantRL Models"]
        SB3["Stable Baselines3"]
        RLLIB["Ray RLlib"]
    end
    
    subgraph "Trading Logic"
        STATE["Get Market State"]
        PREDICT["Model Prediction"] 
        TURBULENCE["Turbulence Check"]
        ORDERS["Submit Orders"]
        MONITOR["Monitor Positions"]
    end
    
    MODEL --> ELEGANTRL
    MODEL --> SB3
    MODEL --> RLLIB
    
    ELEGANTRL --> STATE
    SB3 --> STATE
    RLLIB --> STATE
    
    STATE --> DATA_PROCESSOR
    DATA_PROCESSOR --> ALPACA_API
    
    STATE --> PREDICT
    PREDICT --> TURBULENCE
    TURBULENCE --> ORDERS
    ORDERS --> ORDER_SYSTEM
    ORDER_SYSTEM --> ALPACA_API
    ALPACA_API --> MONITOR
```

### Key Components

**Model Loading Support:**
- **ElegantRL**: Loads actor networks from `.pth` files
- **Stable Baselines3**: Uses model checkpoints with `.load()` 
- **Ray RLlib**: Restores trainer states from checkpoint directories

**Real-time Data Processing:**
The system uses `AlpacaProcessor` to fetch live market data including prices, technical indicators, and turbulence metrics.

**Order Management:**
- **Threading**: Concurrent order execution to minimize latency
- **Position Monitoring**: Real-time tracking of holdings and cash
- **Risk Controls**: Turbulence-based position liquidation

**Market Schedule Integration:**
The environment automatically handles market open/close times and schedules trading activities accordingly.

Sources: [finrl/meta/paper_trading/alpaca.py:19-423]()

## Specialized Stock Trading Environments

FinRL includes enhanced stock trading environments with advanced risk management features beyond the basic `StockTradingEnv`.

### Cash Penalty Environment

The `StockTradingEnvCashpenalty` implements liquidity management by penalizing agents that fail to maintain sufficient cash reserves:

**Reward Function:**
```
reward = (total_assets - cash_penalty - initial_cash) / initial_cash / days_elapsed
cash_penalty = max(0, total_assets * cash_penalty_proportion - cash)
```

**Key Features:**
- **Liquidity Constraints**: Enforces minimum cash reserve requirements
- **Patient Mode**: Option to skip trades when insufficient cash vs. terminating episode
- **Cash Proportion Tracking**: Monitors cash-to-total-assets ratio

Sources: [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py:19-372]()

### Stop Loss Environment

The `StockTradingEnvStopLoss` adds sophisticated risk management with stop-loss controls and profit/loss ratio constraints:

```mermaid
graph TB
    subgraph "Risk Management System"
        STOPLOSS["Stop Loss Threshold<br/>stoploss_penalty parameter"]
        PROFIT_RATIO["Profit/Loss Ratio<br/>Expected return multiple"]
        AVG_BUY["Average Buy Price<br/>Tracking per asset"]
        PENALTY_CALC["Penalty Calculation"]
    end
    
    subgraph "Reward Components"
        BASE["Base Portfolio Value"]
        CASH_PEN["Cash Penalty"]
        STOP_PEN["Stop Loss Penalty"]
        PROFIT_PEN["Low Profit Penalty"]
        BONUS["Profit Bonus"]
    end
    
    subgraph "Position Management"
        FORCE_SELL["Force Sell<br/>Stop loss triggered"]
        PROFIT_CHECK["Profit Target<br/>Validation"]
        HOLD_TRACK["Holdings Tracking<br/>Per asset basis"]
    end
    
    STOPLOSS --> PENALTY_CALC
    PROFIT_RATIO --> PENALTY_CALC
    AVG_BUY --> PENALTY_CALC
    
    PENALTY_CALC --> CASH_PEN
    PENALTY_CALC --> STOP_PEN
    PENALTY_CALC --> PROFIT_PEN
    
    BASE --> BONUS
    CASH_PEN --> FORCE_SELL
    STOP_PEN --> FORCE_SELL
    PROFIT_PEN --> PROFIT_CHECK
    
    FORCE_SELL --> HOLD_TRACK
    PROFIT_CHECK --> HOLD_TRACK
```

**Advanced Reward Structure:**
```
total_penalty = cash_penalty + stop_loss_penalty + low_profit_penalty
additional_reward = positive_profit_bonus
reward = (total_assets + additional_reward - total_penalty - initial_cash) / initial_cash / days_elapsed
```

**Risk Control Features:**
- **Automatic Stop Loss**: Forces position closure when price < threshold * avg_buy_price
- **Profit Target Enforcement**: Penalizes sales below expected profit/loss ratio
- **Position-specific Tracking**: Maintains average buy prices per asset

Sources: [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py:19-447]()

## Portfolio Allocation Environment

The `StockPortfolioEnv` implements a covariance-based portfolio optimization approach using Modern Portfolio Theory principles:

```mermaid
graph TB
    subgraph "Portfolio Theory Integration"
        COV_MATRIX["Covariance Matrix<br/>Risk modeling"]
        TECH_INDICATORS["Technical Indicators<br/>Signal generation"]
        WEIGHTS["Portfolio Weights<br/>Softmax normalized"]
        RETURNS["Portfolio Returns<br/>Weighted asset returns"]
    end
    
    subgraph "State Representation"
        COV_STATE["Covariance State<br/>(n x n matrix)"]
        TECH_STATE["Technical State<br/>Indicator values"]
        COMBINED["Combined State<br/>Concatenated features"]
    end
    
    subgraph "Risk Management"
        CORRELATION["Asset Correlations"]
        DIVERSIFICATION["Diversification Metrics"]
        VOLATILITY["Portfolio Volatility"]
        SHARPE["Sharpe Ratio Tracking"]
    end
    
    COV_MATRIX --> COV_STATE
    TECH_INDICATORS --> TECH_STATE
    COV_STATE --> COMBINED
    TECH_STATE --> COMBINED
    
    COMBINED --> WEIGHTS
    WEIGHTS --> RETURNS
    
    COV_MATRIX --> CORRELATION
    CORRELATION --> DIVERSIFICATION
    DIVERSIFICATION --> VOLATILITY
    VOLATILITY --> SHARPE
```

**Key Differences from Other Environments:**
- **Covariance-based State**: Incorporates asset correlation matrices directly in state space
- **Modern Portfolio Theory**: Implements classical portfolio optimization principles
- **Risk-Return Optimization**: Balances expected returns against portfolio variance
- **Rebalancing Focus**: Emphasizes portfolio weight decisions rather than individual trades

**State Space Structure:**
```
state = [covariance_matrix, technical_indicators_per_asset]
shape = (n + len(tech_indicators), n)
```

Sources: [finrl/meta/env_portfolio_allocation/env_portfolio.py:15-268]()

---

# Page: Agent Layer

# Agent Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/.readthdocs.yaml](docs/.readthdocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [finrl/agents/elegantrl/models.py](finrl/agents/elegantrl/models.py)
- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



The Agent Layer provides a unified interface for Deep Reinforcement Learning (DRL) algorithms and manages the integration with multiple DRL libraries. This layer abstracts the complexity of different DRL frameworks and provides consistent APIs for model training, testing, and prediction across ElegantRL, Stable Baselines 3, and Ray RLlib implementations.

For information about trading environments that agents interact with, see [Environment Layer](#3). For details about the complete training workflow, see [Train-Test-Trade Pipeline](#5).

## Unified DRL Agent Interface

The Agent Layer implements a common interface pattern across different DRL libraries, enabling seamless switching between frameworks without changing the higher-level application code. Each library implementation provides the same core functionality through standardized method signatures.

```mermaid
graph TB
    subgraph "Agent Layer Interface"
        UNIFIED["Unified DRL Agent Interface"]
        GET_MODEL["get_model()"]
        TRAIN_MODEL["train_model()"]
        DRL_PREDICTION["DRL_prediction()"]
    end
    
    subgraph "Library Implementations"
        ERL_AGENT["finrl.agents.elegantrl.models.DRLAgent"]
        SB3_AGENT["finrl.agents.stablebaselines3.models.DRLAgent"]
        RLLIB_AGENT["finrl.agents.rllib.models.DRLAgent"]
    end
    
    subgraph "Training Workflow"
        TRAIN_PY["finrl.train.py"]
        TEST_PY["finrl.test.py"]
        TRADE_PY["finrl.trade.py"]
    end
    
    UNIFIED --> GET_MODEL
    UNIFIED --> TRAIN_MODEL
    UNIFIED --> DRL_PREDICTION
    
    GET_MODEL --> ERL_AGENT
    GET_MODEL --> SB3_AGENT
    GET_MODEL --> RLLIB_AGENT
    
    TRAIN_MODEL --> ERL_AGENT
    TRAIN_MODEL --> SB3_AGENT
    TRAIN_MODEL --> RLLIB_AGENT
    
    DRL_PREDICTION --> ERL_AGENT
    DRL_PREDICTION --> SB3_AGENT
    DRL_PREDICTION --> RLLIB_AGENT
    
    TRAIN_PY --> UNIFIED
    TEST_PY --> UNIFIED
    TRADE_PY --> UNIFIED
```

**Sources:** [finrl/train.py:16-101](), [finrl/test.py:11-81](), [finrl/agents/elegantrl/models.py:29-170]()

## Supported Algorithms and Libraries

The Agent Layer supports multiple DRL algorithms across three major libraries, categorized by their learning paradigms:

| Algorithm | ElegantRL | Stable Baselines 3 | RLlib | Category |
|-----------|-----------|-------------------|-------|----------|
| PPO | ✓ | ✓ | ✓ | On-Policy |
| SAC | ✓ | ✓ | ✓ | Off-Policy |
| DDPG | ✓ | ✓ | ✓ | Off-Policy |
| TD3 | ✓ | ✓ | ✓ | Off-Policy |
| A2C | ✓ | ✓ | ✓ | On-Policy |

```mermaid
graph TD
    subgraph "Algorithm Categories"
        ON_POLICY["ON_POLICY_MODELS"]
        OFF_POLICY["OFF_POLICY_MODELS"]
    end
    
    subgraph "ElegantRL Algorithms"
        ERL_PPO["AgentPPO"]
        ERL_SAC["AgentSAC"]
        ERL_DDPG["AgentDDPG"]
        ERL_TD3["AgentTD3"]
        ERL_A2C["AgentA2C"]
    end
    
    subgraph "Model Configuration"
        MODELS_DICT["MODELS = {'ppo': AgentPPO, 'sac': AgentSAC, ...}"]
        ERL_PARAMS["ERL_PARAMS"]
        CONFIG_CLASS["elegantrl.train.config.Config"]
    end
    
    ON_POLICY --> ERL_PPO
    ON_POLICY --> ERL_A2C
    OFF_POLICY --> ERL_SAC
    OFF_POLICY --> ERL_DDPG
    OFF_POLICY --> ERL_TD3
    
    MODELS_DICT --> ERL_PPO
    MODELS_DICT --> ERL_SAC
    MODELS_DICT --> ERL_DDPG
    MODELS_DICT --> ERL_TD3
    MODELS_DICT --> ERL_A2C
    
    ERL_PARAMS --> CONFIG_CLASS
```

**Sources:** [finrl/agents/elegantrl/models.py:12-26](), [requirements.txt:4](), [requirements.txt:25-26](), [requirements.txt:44]()

## Agent Lifecycle Management

The Agent Layer manages the complete lifecycle of DRL models through three primary phases: model initialization, training, and prediction. Each phase is handled through specific methods that maintain consistency across different library implementations.

### Model Initialization

The `get_model()` method initializes DRL agents with environment-specific configurations and algorithm parameters. It calculates state and action dimensions based on the trading environment setup.

```mermaid
graph LR
    subgraph "Model Initialization Flow"
        ENV_CONFIG["env_config = {'price_array': price_array, 'tech_array': tech_array, 'turbulence_array': turbulence_array, 'if_train': True}"]
        STATE_DIM["state_dim = 1 + 2 + 3 * stock_dim + tech_array.shape[1]"]
        ACTION_DIM["action_dim = stock_dim"]
        ENV_ARGS["env_args = {'env_name': 'StockEnv', 'config': env_config, 'state_dim': state_dim, 'action_dim': action_dim, 'if_discrete': False, 'max_step': price_array.shape[0] - 1}"]
        MODEL_CONFIG["Config(agent_class=agent, env_class=env, env_args=env_args)"]
    end
    
    ENV_CONFIG --> STATE_DIM
    STATE_DIM --> ACTION_DIM
    ACTION_DIM --> ENV_ARGS
    ENV_ARGS --> MODEL_CONFIG
```

### Training Process

The `train_model()` method orchestrates the training process with library-specific configurations and hyperparameters.

### Prediction and Testing

The `DRL_prediction()` method loads trained models and executes trading decisions in test environments, returning episode performance metrics.

**Sources:** [finrl/agents/elegantrl/models.py:52-102](), [finrl/agents/elegantrl/models.py:104-108](), [finrl/agents/elegantrl/models.py:109-170]()

## Library-Specific Integration Patterns

### ElegantRL Integration

The ElegantRL implementation uses the `elegantrl.train.config.Config` class for model configuration and `elegantrl.train.run.train_agent` for training execution.

Key configuration parameters:
- `break_step`: Training termination condition
- `net_dims`: Neural network dimensions (default: 128, 64)
- `gamma`: Discount factor for future rewards
- `learning_rate`: Optimizer learning rate
- `repeat_times`: Network update repetitions

### Stable Baselines 3 Integration

The Stable Baselines 3 implementation provides direct integration with SB3's model classes and training utilities, supporting TensorBoard logging and model persistence.

### RLlib Integration

The RLlib implementation leverages Ray's distributed training capabilities with configurable training parameters including batch sizes, learning rates, and episode limits.

**Sources:** [finrl/train.py:48-62](), [finrl/train.py:86-98](), [finrl/train.py:63-85]()

## Environment Interface Integration

The Agent Layer interfaces with the Environment Layer through standardized environment configurations and state/action space definitions. Agents receive market data arrays and technical indicators from the data processing pipeline.

```mermaid
graph TB
    subgraph "Data Inputs"
        PRICE_ARRAY["price_array"]
        TECH_ARRAY["tech_array"] 
        TURBULENCE_ARRAY["turbulence_array"]
    end
    
    subgraph "Agent Configuration"
        ENV_CONFIG["env_config"]
        STATE_DIM_CALC["state_dim = 1 + 2 + 3*stock_dim + tech_array.shape[1]"]
        ACTION_DIM_CALC["action_dim = stock_dim"]
    end
    
    subgraph "Environment Integration"
        ENV_INSTANCE["env_instance = env(config=env_config)"]
        AGENT_INIT["agent = DRLAgent(env=env_instance)"]
        MODEL_GET["model = agent.get_model(model_name, model_kwargs)"]
    end
    
    PRICE_ARRAY --> ENV_CONFIG
    TECH_ARRAY --> ENV_CONFIG
    TECH_ARRAY --> STATE_DIM_CALC
    TURBULENCE_ARRAY --> ENV_CONFIG
    PRICE_ARRAY --> ACTION_DIM_CALC
    
    ENV_CONFIG --> ENV_INSTANCE
    STATE_DIM_CALC --> AGENT_INIT
    ACTION_DIM_CALC --> AGENT_INIT
    ENV_INSTANCE --> AGENT_INIT
    AGENT_INIT --> MODEL_GET
```

**Sources:** [finrl/train.py:37-43](), [finrl/agents/elegantrl/models.py:68-78](), [finrl/test.py:37-43]()

---

# Page: DRLAgent Framework

# DRLAgent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/.readthdocs.yaml](docs/.readthdocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [finrl/agents/elegantrl/models.py](finrl/agents/elegantrl/models.py)
- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The DRLAgent Framework provides a unified interface for integrating multiple deep reinforcement learning libraries within FinRL. This framework abstracts the complexity of different DRL libraries (ElegantRL, Stable Baselines 3, and RLlib) behind a common API, enabling users to train, test, and deploy trading strategies without being locked into a specific DRL implementation.

This document covers the DRLAgent interface design, supported algorithms, and library-specific implementations. For information about portfolio optimization agents and specialized architectures, see [Portfolio Optimization](#4.2). For the overall train-test-trade workflow, see [Train-Test-Trade Pipeline](#5).

## Framework Architecture

The DRLAgent Framework implements a plugin-based architecture where each supported DRL library has its own DRLAgent implementation that conforms to a common interface pattern.

### Library Integration Overview

```mermaid
graph TD
    subgraph "Unified DRLAgent Interface"
        API["Common DRLAgent API"]
        METHODS["get_model()<br/>train_model()<br/>DRL_prediction()"]
    end
    
    subgraph "ElegantRL Integration"
        ERL_AGENT["DRLAgent_erl"]
        ERL_MODELS["AgentPPO<br/>AgentSAC<br/>AgentDDPG<br/>AgentTD3<br/>AgentA2C"]
        ERL_CONFIG["Config<br/>train_agent()"]
    end
    
    subgraph "Stable Baselines 3 Integration"
        SB3_AGENT["DRLAgent_sb3"]
        SB3_MODELS["PPO<br/>SAC<br/>A2C<br/>DDPG<br/>TD3"]
        SB3_METHODS["get_model()<br/>train_model()<br/>DRL_prediction_load_from_file()"]
    end
    
    subgraph "RLlib Integration"
        RLLIB_AGENT["DRLAgent_rllib"]
        RLLIB_MODELS["PPOTrainer<br/>Various Trainers"]
        RLLIB_CONFIG["model_config<br/>train_batch_size<br/>lr<br/>gamma"]
    end
    
    API --> ERL_AGENT
    API --> SB3_AGENT
    API --> RLLIB_AGENT
    
    ERL_AGENT --> ERL_MODELS
    ERL_AGENT --> ERL_CONFIG
    
    SB3_AGENT --> SB3_MODELS
    SB3_AGENT --> SB3_METHODS
    
    RLLIB_AGENT --> RLLIB_MODELS
    RLLIB_AGENT --> RLLIB_CONFIG
    
    METHODS --> ERL_AGENT
    METHODS --> SB3_AGENT
    METHODS --> RLLIB_AGENT
```

**Sources:** [finrl/train.py:48-100](), [finrl/test.py:50-80](), [finrl/agents/elegantrl/models.py:29-169]()

### Training Workflow Integration

```mermaid
graph LR
    subgraph "Data Preparation"
        ENV_CONFIG["env_config<br/>price_array<br/>tech_array<br/>turbulence_array"]
        ENV_INSTANCE["env_instance<br/>StockTradingEnv"]
    end
    
    subgraph "Library Selection"
        DRL_LIB["drl_lib parameter<br/>'elegantrl'<br/>'stable_baselines3'<br/>'rllib'"]
    end
    
    subgraph "Agent Instantiation"
        AGENT_ERL["DRLAgent_erl(env, price_array,<br/>tech_array, turbulence_array)"]
        AGENT_SB3["DRLAgent_sb3(env_instance)"]
        AGENT_RLLIB["DRLAgent_rllib(env, price_array,<br/>tech_array, turbulence_array)"]
    end
    
    subgraph "Model Training"
        GET_MODEL["get_model(model_name, model_kwargs)"]
        TRAIN_MODEL["train_model(model, cwd, total_timesteps)"]
        SAVE_MODEL["model.save(cwd)"]
    end
    
    ENV_CONFIG --> ENV_INSTANCE
    DRL_LIB --> AGENT_ERL
    DRL_LIB --> AGENT_SB3
    DRL_LIB --> AGENT_RLLIB
    
    AGENT_ERL --> GET_MODEL
    AGENT_SB3 --> GET_MODEL
    AGENT_RLLIB --> GET_MODEL
    
    GET_MODEL --> TRAIN_MODEL
    TRAIN_MODEL --> SAVE_MODEL
```

**Sources:** [finrl/train.py:16-101]()

## ElegantRL Implementation

The ElegantRL DRLAgent implementation provides the most comprehensive example of the framework's design patterns.

### Supported Algorithms

| Algorithm | Class | Policy Type | Description |
|-----------|-------|-------------|-------------|
| `ddpg` | `AgentDDPG` | Off-policy | Deep Deterministic Policy Gradient |
| `td3` | `AgentTD3` | Off-policy | Twin Delayed Deep Deterministic Policy Gradient |
| `sac` | `AgentSAC` | Off-policy | Soft Actor-Critic |
| `ppo` | `AgentPPO` | On-policy | Proximal Policy Optimization |
| `a2c` | `AgentA2C` | On-policy | Advantage Actor-Critic |

**Sources:** [finrl/agents/elegantrl/models.py:12-21]()

### Agent Configuration

The ElegantRL DRLAgent uses a configuration-based approach for model setup:

```mermaid
graph TD
    subgraph "Agent Initialization"
        CONSTRUCTOR["DRLAgent(env, price_array,<br/>tech_array, turbulence_array)"]
        ARRAYS["Store data arrays<br/>Calculate dimensions"]
    end
    
    subgraph "Model Configuration"
        ENV_CONFIG["env_config<br/>if_train: True"]
        STATE_DIM["state_dim = 1 + 2 + 3*stock_dim<br/>+ tech_array.shape[1]"]
        ACTION_DIM["action_dim = stock_dim"]
        ENV_ARGS["env_args<br/>env_name: 'StockEnv'<br/>max_step: price_array.shape[0]-1"]
    end
    
    subgraph "ElegantRL Config"
        CONFIG_OBJ["Config(agent_class, env_class, env_args)"]
        MODEL_PARAMS["break_step: 2e5<br/>net_dims: (128, 64)<br/>gamma: 0.985<br/>learning_rate: 1e-4<br/>repeat_times: 16"]
    end
    
    CONSTRUCTOR --> ARRAYS
    ARRAYS --> ENV_CONFIG
    ENV_CONFIG --> STATE_DIM
    STATE_DIM --> ACTION_DIM
    ACTION_DIM --> ENV_ARGS
    ENV_ARGS --> CONFIG_OBJ
    CONFIG_OBJ --> MODEL_PARAMS
```

**Sources:** [finrl/agents/elegantrl/models.py:46-102]()

### Training and Prediction Methods

The ElegantRL implementation provides three key methods:

#### `get_model(model_name, model_kwargs)`
- Creates ElegantRL `Config` object with specified agent class
- Configures environment arguments and hyperparameters
- Sets policy type (off-policy vs on-policy) based on algorithm

#### `train_model(model, cwd, total_timesteps)`
- Sets working directory and training steps
- Calls ElegantRL's `train_agent()` function
- Saves trained model to specified path

#### `DRL_prediction(model_name, cwd, net_dimension, environment, env_args)`
- Static method for model inference
- Loads trained actor network from `{cwd}/act.pth`
- Runs episode and returns total asset values

**Sources:** [finrl/agents/elegantrl/models.py:52-169]()

## Multi-Library Support Pattern

The framework implements consistent patterns across all three supported DRL libraries:

### Import Pattern

```mermaid
graph TD
    subgraph "Conditional Imports in train.py"
        DRL_LIB_CHECK["if drl_lib == 'elegantrl'"]
        ERL_IMPORT["from finrl.agents.elegantrl.models<br/>import DRLAgent as DRLAgent_erl"]
        
        SB3_CHECK["elif drl_lib == 'stable_baselines3'"]
        SB3_IMPORT["from finrl.agents.stablebaselines3.models<br/>import DRLAgent as DRLAgent_sb3"]
        
        RLLIB_CHECK["elif drl_lib == 'rllib'"]
        RLLIB_IMPORT["from finrl.agents.rllib.models<br/>import DRLAgent as DRLAgent_rllib"]
    end
    
    DRL_LIB_CHECK --> ERL_IMPORT
    SB3_CHECK --> SB3_IMPORT
    RLLIB_CHECK --> RLLIB_IMPORT
```

**Sources:** [finrl/train.py:48-100](), [finrl/test.py:50-80]()

### Parameter Configuration

Each DRL library accepts different parameter structures:

| Library | Parameter Source | Key Parameters |
|---------|------------------|----------------|
| ElegantRL | `erl_params` | `learning_rate`, `eval_times`, `gamma` |
| Stable Baselines 3 | `agent_params` | Algorithm-specific parameters |
| RLlib | `rllib_params` | `lr`, `train_batch_size`, `gamma` |

**Sources:** [finrl/train.py:52-100]()

### Model Saving Patterns

- **ElegantRL**: Automatic saving during training to `{cwd}/act.pth`
- **Stable Baselines 3**: Explicit `trained_model.save(cwd)` call
- **RLlib**: Custom save method `trained_model.save(cwd)`

**Sources:** [finrl/train.py:60-98]()

## State and Action Space Configuration

The framework automatically calculates state and action dimensions based on market data:

### Dimension Calculation

```python
stock_dim = price_array.shape[1]  # Number of stocks
state_dim = 1 + 2 + 3 * stock_dim + tech_array.shape[1]
action_dim = stock_dim
```

### State Space Components

| Component | Size | Description |
|-----------|------|-------------|
| Cash amount | 1 | Current cash balance |
| Previous action | 2 | Last portfolio change |
| Stock holdings | `stock_dim` | Current stock positions |
| Stock prices | `stock_dim` | Current market prices |
| Stock MACD | `stock_dim` | Technical indicator values |
| Technical indicators | `tech_array.shape[1]` | Additional technical features |

**Sources:** [finrl/agents/elegantrl/models.py:68-70](), [finrl/agents/elegantrl/models.py:115-117]()

## Dependencies and Requirements

The framework requires the following DRL libraries:

| Library | Requirement | Purpose |
|---------|-------------|---------|
| `elegantrl` | Core dependency | High-performance DRL algorithms |
| `stable-baselines3[extra]` | Extra features included | Standard DRL library with extras |
| `ray[default]` | Default Ray installation | RLlib support |
| `ray[tune]` | Hyperparameter tuning | Advanced RLlib features |

**Sources:** [requirements.txt:4](), [requirements.txt:44](), [requirements.txt:25-26]()

## Error Handling and Validation

The framework implements several validation mechanisms:

### Library Validation
```python
if drl_lib not in ["elegantrl", "stable_baselines3", "rllib"]:
    raise ValueError("DRL library input is NOT supported. Please check.")
```

### Model Validation
```python
if model_name not in MODELS:
    raise NotImplementedError("NotImplementedError")
```

### Parameter Validation
```python
try:
    # Parameter reading logic
except BaseException:
    raise ValueError("Fail to read arguments, please check 'model_kwargs' input.")
```

**Sources:** [finrl/train.py:100](), [finrl/agents/elegantrl/models.py:65-66](), [finrl/agents/elegantrl/models.py:98-101]()

---

# Page: Portfolio Optimization

# Portfolio Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/FinRL_PortfolioOptimizationEnv_Demo.ipynb](examples/FinRL_PortfolioOptimizationEnv_Demo.ipynb)
- [finrl/agents/portfolio_optimization/README.md](finrl/agents/portfolio_optimization/README.md)
- [finrl/agents/portfolio_optimization/__init__.py](finrl/agents/portfolio_optimization/__init__.py)
- [finrl/agents/portfolio_optimization/algorithms.py](finrl/agents/portfolio_optimization/algorithms.py)
- [finrl/agents/portfolio_optimization/architectures.py](finrl/agents/portfolio_optimization/architectures.py)
- [finrl/agents/portfolio_optimization/models.py](finrl/agents/portfolio_optimization/models.py)
- [finrl/agents/portfolio_optimization/utils.py](finrl/agents/portfolio_optimization/utils.py)
- [finrl/meta/env_portfolio_optimization/README.md](finrl/meta/env_portfolio_optimization/README.md)
- [finrl/meta/env_portfolio_optimization/__init__.py](finrl/meta/env_portfolio_optimization/__init__.py)
- [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py](finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py)
- [finrl/meta/preprocessor/preprocessors.py](finrl/meta/preprocessor/preprocessors.py)
- [unit_tests/preprocessors/test_groupby_scaler.py](unit_tests/preprocessors/test_groupby_scaler.py)

</details>



This section covers FinRL's specialized portfolio optimization system, which implements deep reinforcement learning agents for dynamic portfolio weight allocation and rebalancing. The system provides dedicated neural network architectures, training algorithms, and environments specifically designed for the portfolio management problem.

For general DRL agent functionality across different problem types, see [DRLAgent Framework](#4.1). For trading environments focused on individual stock actions, see [Specialized Trading Environments](#3.2).

## System Overview

The portfolio optimization system consists of specialized components that work together to solve the portfolio weight allocation problem using deep reinforcement learning:

```mermaid
graph TD
    subgraph "Portfolio Optimization Environment"
        POE["PortfolioOptimizationEnv"]
        DATA["Market Data<br/>DataFrame"]
        STATE["State: (features, stocks, time_window)"]
        ACTION["Action: Portfolio Weights Vector"]
    end
    
    subgraph "Neural Network Architectures"
        EIIE["EIIE<br/>Ensemble of Identical Independent Evaluators"]
        EI3["EI3<br/>Ensemble of Identical Independent Inception"]
        GPM["GPM<br/>Graph-based Portfolio Management"]
    end
    
    subgraph "Training System"
        PG["PolicyGradient Algorithm"]
        PVM["PVM<br/>Portfolio Vector Memory"]
        BUFFER["ReplayBuffer"]
        DATASET["RLDataset"]
    end
    
    subgraph "Agent Interface"
        DRLAGENT["DRLAgent"]
        MODELS["MODELS dict"]
    end
    
    DATA --> POE
    POE --> STATE
    STATE --> EIIE
    STATE --> EI3
    STATE --> GPM
    
    EIIE --> ACTION
    EI3 --> ACTION
    GPM --> ACTION
    
    ACTION --> POE
    
    PG --> PVM
    PG --> BUFFER
    BUFFER --> DATASET
    
    EIIE --> PG
    EI3 --> PG
    GPM --> PG
    
    DRLAGENT --> MODELS
    MODELS --> PG
```

Sources: [finrl/agents/portfolio_optimization/architectures.py:13-530](), [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py:31-658](), [finrl/agents/portfolio_optimization/algorithms.py:18-259](), [finrl/agents/portfolio_optimization/models.py:13-109]()

## Portfolio Optimization Environment

The `PortfolioOptimizationEnv` provides a specialized gym environment for portfolio management where agents learn to allocate portfolio weights across multiple assets:

```mermaid
graph LR
    subgraph "Environment State"
        DF["Input DataFrame<br/>date, tic, features"]
        NORM["Data Normalization<br/>normalize_df parameter"]
        WINDOW["Time Window<br/>time_window parameter"]
        OBS["Observation Space<br/>(features, stocks, time_window)"]
    end
    
    subgraph "Action Processing"
        WEIGHTS["Portfolio Weights<br/>[cash, stock1, stock2, ...]"]
        SOFTMAX["Softmax Normalization<br/>_softmax_normalization()"]
        COMMISSION["Commission Fee Models<br/>trf, wvm"]
    end
    
    subgraph "Portfolio Simulation"
        PV["Portfolio Value<br/>_portfolio_value"]
        VARIATION["Price Variation<br/>_price_variation"]
        REWARD["Log Return Reward<br/>ln(V_t / V_{t-1})"]
    end
    
    DF --> NORM
    NORM --> WINDOW
    WINDOW --> OBS
    
    WEIGHTS --> SOFTMAX
    SOFTMAX --> COMMISSION
    COMMISSION --> PV
    
    PV --> VARIATION
    VARIATION --> REWARD
```

Key environment features:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `return_last_action` | Include previous action in observation | `False` |
| `normalize_df` | Data normalization method | `"by_previous_time"` |
| `comission_fee_model` | Fee calculation model | `"trf"` |
| `time_window` | Lookback period for observations | `1` |
| `features` | Market data features to include | `["close", "high", "low"]` |

Sources: [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py:73-196](), [finrl/meta/env_portfolio_optimization/env_portfolio_optimization.py:200-369]()

## Neural Network Architectures

The system implements three specialized architectures for portfolio optimization:

### EIIE Architecture

The `EIIE` (Ensemble of Identical Independent Evaluators) architecture uses convolutional layers to process time series data:

```mermaid
graph TD
    INPUT["Input<br/>(batch, features, stocks, time_window)"]
    CONV1["Conv2d Layer 1<br/>kernel=(1, k_size)"]
    RELU1["ReLU Activation"]
    CONV2["Conv2d Layer 2<br/>kernel=(1, n_size)"]
    RELU2["ReLU Activation"]
    CONCAT["Concatenate<br/>with last_action"]
    FINAL["Final Conv2d<br/>kernel=(1, 1)"]
    SOFTMAX["Softmax Output<br/>Portfolio Weights"]
    
    INPUT --> CONV1
    CONV1 --> RELU1
    RELU1 --> CONV2
    CONV2 --> RELU2
    RELU2 --> CONCAT
    CONCAT --> FINAL
    FINAL --> SOFTMAX
```

### EI3 Architecture  

The `EI3` (Ensemble of Identical Independent Inception) architecture processes multiple temporal scales:

```mermaid
graph TD
    INPUT["Input<br/>(batch, features, stocks, time_window)"]
    
    subgraph "Multi-Scale Processing"
        SHORT["Short Term<br/>Conv2d k_short=3"]
        MEDIUM["Medium Term<br/>Conv2d k_medium=21"] 
        LONG["Long Term<br/>MaxPool2d"]
    end
    
    CONCAT_TEMP["Concatenate<br/>Temporal Features"]
    CONCAT_ACTION["Concatenate<br/>with last_action"]
    FINAL_CONV["Final Conv2d<br/>Output Layer"]
    SOFTMAX["Softmax<br/>Portfolio Weights"]
    
    INPUT --> SHORT
    INPUT --> MEDIUM
    INPUT --> LONG
    
    SHORT --> CONCAT_TEMP
    MEDIUM --> CONCAT_TEMP
    LONG --> CONCAT_TEMP
    
    CONCAT_TEMP --> CONCAT_ACTION
    CONCAT_ACTION --> FINAL_CONV
    FINAL_CONV --> SOFTMAX
```

### GPM Architecture

The `GPM` (Graph-based Portfolio Management) architecture incorporates graph neural networks:

```mermaid
graph TD
    INPUT["Input<br/>(batch, features, stocks, time_window)"]
    
    subgraph "Temporal Processing"
        SHORT_G["Short Term Conv2d"]
        MEDIUM_G["Medium Term Conv2d"]
        LONG_G["Long Term MaxPool2d"]
    end
    
    subgraph "Graph Processing"
        GRAPH_BATCH["_create_graph_batch()"]
        EDGE_TYPE["_create_edge_type_for_batch()"]
        RGCN["RGCNConv Layers<br/>graph_layers parameter"]
        DENSE_BATCH["to_dense_batch()"]
    end
    
    CONCAT_FEATURES["Concatenate<br/>Temporal + Graph Features"]
    SELECT["Index Select<br/>nodes_to_select"]
    FINAL_CONV_G["Final Conv2d"]
    SOFTMAX_G["Softmax<br/>with temperature"]
    
    INPUT --> SHORT_G
    INPUT --> MEDIUM_G
    INPUT --> LONG_G
    
    SHORT_G --> GRAPH_BATCH
    MEDIUM_G --> GRAPH_BATCH
    LONG_G --> GRAPH_BATCH
    
    GRAPH_BATCH --> EDGE_TYPE
    EDGE_TYPE --> RGCN
    RGCN --> DENSE_BATCH
    
    DENSE_BATCH --> CONCAT_FEATURES
    CONCAT_FEATURES --> SELECT
    SELECT --> FINAL_CONV_G
    FINAL_CONV_G --> SOFTMAX_G
```

Sources: [finrl/agents/portfolio_optimization/architectures.py:13-131](), [finrl/agents/portfolio_optimization/architectures.py:133-275](), [finrl/agents/portfolio_optimization/architectures.py:277-530]()

## Training Algorithm

The `PolicyGradient` algorithm implements a specialized training procedure for portfolio optimization:

```mermaid
graph TD
    subgraph "Training Loop"
        RESET["env.reset()<br/>pvm.reset()"]
        ACTION_GEN["Generate Action<br/>policy(obs, last_action)"]
        NOISE["apply_portfolio_noise()<br/>action_noise parameter"]
        STEP["env.step(action)"]
        BUFFER_ADD["buffer.append(experience)"]
        GRADIENT["_gradient_ascent()"]
    end
    
    subgraph "Gradient Ascent"
        DATALOADER["DataLoader<br/>batch from buffer"]
        MU["policy.mu()<br/>portfolio distribution"]
        LOSS["Policy Loss<br/>-log(sum(mu * price_variation * trf_mu))"]
        BACKPROP["loss.backward()<br/>optimizer.step()"]
    end
    
    subgraph "Memory Management"
        PVM_CLASS["PVM<br/>Portfolio Vector Memory"]
        REPLAY["ReplayBuffer<br/>Experience Storage"]
        DATASET["RLDataset<br/>Iterable Dataset"]
    end
    
    RESET --> ACTION_GEN
    ACTION_GEN --> NOISE
    NOISE --> STEP
    STEP --> BUFFER_ADD
    BUFFER_ADD --> GRADIENT
    
    GRADIENT --> DATALOADER
    DATALOADER --> MU
    MU --> LOSS
    LOSS --> BACKPROP
    
    PVM_CLASS --> ACTION_GEN
    REPLAY --> GRADIENT
    DATASET --> DATALOADER
```

Key algorithm parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `batch_size` | Training batch size | `100` |
| `lr` | Learning rate | `1e-3` |
| `action_noise` | Exploration noise (0-1) | `0` |
| `online_training_period` | Testing update frequency | `10` |

Sources: [finrl/agents/portfolio_optimization/algorithms.py:34-138](), [finrl/agents/portfolio_optimization/algorithms.py:172-221](), [finrl/agents/portfolio_optimization/algorithms.py:223-259]()

## Utility Components

The system includes specialized utility classes for portfolio management:

### Portfolio Vector Memory (PVM)

The `PVM` class manages historical portfolio allocations:

```mermaid
graph LR
    subgraph "PVM Operation"
        INIT["__init__()<br/>capacity, portfolio_size"]
        RESET["reset()<br/>Initialize with cash allocation"]
        RETRIEVE["retrieve()<br/>Get last action"]
        ADD["add()<br/>Store new action"]
    end
    
    subgraph "Memory Structure"
        MEMORY["self.memory<br/>List of portfolio vectors"]
        INDEX["self.index<br/>Circular buffer index"]
        CASH["Initial: [1, 0, 0, ..., 0]<br/>All money in cash"]
    end
    
    INIT --> RESET
    RESET --> MEMORY
    MEMORY --> RETRIEVE
    RETRIEVE --> ADD
    ADD --> INDEX
```

### Replay Buffer and Dataset

The training system uses specialized data handling:

```mermaid
graph TD
    subgraph "Experience Management"
        EXP["Experience Tuple<br/>(obs, last_action, price_variation, trf_mu)"]
        BUFFER["ReplayBuffer<br/>deque(maxlen=capacity)"]
        SAMPLE["sample()<br/>Return all and clear"]
    end
    
    subgraph "PyTorch Integration"
        DATASET["RLDataset<br/>IterableDataset"]
        DATALOADER["DataLoader<br/>batch_size, shuffle=False"]
        ITER["__iter__()<br/>yield from buffer.sample()"]
    end
    
    EXP --> BUFFER
    BUFFER --> SAMPLE
    SAMPLE --> DATASET
    DATASET --> ITER
    ITER --> DATALOADER
```

Sources: [finrl/agents/portfolio_optimization/utils.py:11-38](), [finrl/agents/portfolio_optimization/utils.py:39-75](), [finrl/agents/portfolio_optimization/utils.py:77-97]()

## Integration and Usage

The `DRLAgent` class provides a unified interface for portfolio optimization models:

```mermaid
graph TD
    subgraph "Agent Interface"
        AGENT_INIT["DRLAgent(env)"]
        GET_MODEL["get_model()<br/>model_name, model_kwargs, policy_kwargs"]
        TRAIN_MODEL["train_model()<br/>static method"]
        VALIDATION["DRL_validation()<br/>static method"]
    end
    
    subgraph "Model Registry"
        MODELS_DICT["MODELS = {'pg': PolicyGradient}"]
        POLICY_SELECT["Policy Selection<br/>EIIE, EI3, GPM"]
    end
    
    subgraph "Configuration"
        MODEL_KWARGS["model_kwargs<br/>lr, batch_size, action_noise"]
        POLICY_KWARGS["policy_kwargs<br/>k_size, conv_features, device"]
        DEVICE["Device Management<br/>cpu/cuda"]
    end
    
    AGENT_INIT --> GET_MODEL
    GET_MODEL --> MODELS_DICT
    MODELS_DICT --> POLICY_SELECT
    
    MODEL_KWARGS --> GET_MODEL
    POLICY_KWARGS --> GET_MODEL
    DEVICE --> GET_MODEL
    
    GET_MODEL --> TRAIN_MODEL
    TRAIN_MODEL --> VALIDATION
```

Example usage workflow:

```python
# Environment setup
env = PortfolioOptimizationEnv(df, initial_amount=100000)

# Agent configuration  
agent = DRLAgent(env)
model = agent.get_model("pg", 
    model_kwargs={"lr": 0.01, "policy": EIIE},
    policy_kwargs={"k_size": 3})

# Training and validation
DRLAgent.train_model(model, episodes=100)
DRLAgent.DRL_validation(model, test_env)
```

Sources: [finrl/agents/portfolio_optimization/models.py:13-68](), [finrl/agents/portfolio_optimization/models.py:69-109](), [examples/FinRL_PortfolioOptimizationEnv_Demo.ipynb:124-135]()

---

# Page: Train-Test-Trade Pipeline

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

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)

</details>



## Purpose and Scope

This document describes the training process in the FinRL framework, which enables users to train deep reinforcement learning (DRL) agents on financial market data. The training process is the first phase of the train-test-trade pipeline and involves data preparation, environment setup, agent configuration, and model training execution.

For information about testing trained models, see [Testing and Backtesting](#4.2). For details about configuration parameters, see [Configuration](#6).

## Training Pipeline Overview

The training process follows a structured pipeline implemented in the `train()` function that transforms raw market data into trained DRL models. The pipeline consists of data processing, environment setup, agent configuration, and model training execution.

**Core Training Pipeline Architecture**
```mermaid
graph TB
    subgraph "Data Processing Stage"
        DP["DataProcessor(data_source, **kwargs)"] --> DOWNLOAD["dp.download_data()"]
        DOWNLOAD --> CLEAN["dp.clean_data()"]
        CLEAN --> TECH["dp.add_technical_indicator()"]
        TECH --> VIX["dp.add_vix()"]
        VIX --> ARRAYS["dp.df_to_array()"]
        ARRAYS --> PA["price_array"]
        ARRAYS --> TA["tech_array"]
        ARRAYS --> TUA["turbulence_array"]
    end
    
    subgraph "Environment Configuration"
        PA --> ENV_CONFIG["env_config"]
        TA --> ENV_CONFIG
        TUA --> ENV_CONFIG
        TRAIN_FLAG["if_train: True"] --> ENV_CONFIG
        ENV_CONFIG --> ENV_INSTANCE["env_instance = env(config=env_config)"]
    end
    
    subgraph "Agent Training"
        ENV_INSTANCE --> DRL_LIB_CHECK["if drl_lib == ..."]
        DRL_LIB_CHECK --> ERL_AGENT["DRLAgent_erl"]
        DRL_LIB_CHECK --> RLLIB_AGENT["DRLAgent_rllib"]
        DRL_LIB_CHECK --> SB3_AGENT["DRLAgent_sb3"]
        ERL_AGENT --> ERL_TRAIN["agent.train_model()"]
        RLLIB_AGENT --> RLLIB_TRAIN["agent_rllib.train_model()"]
        SB3_AGENT --> SB3_TRAIN["agent.train_model()"]
    end
    
    subgraph "Model Persistence"
        ERL_TRAIN --> TRAINED_MODEL["trained_model"]
        RLLIB_TRAIN --> TRAINED_MODEL
        SB3_TRAIN --> TRAINED_MODEL
        TRAINED_MODEL --> SAVE["trained_model.save(cwd)"]
    end
```

Sources: [finrl/train.py:16-101]()

## Training Components

### Core Training Function

The main training functionality is implemented in the `train()` function in [finrl/train.py](), which orchestrates the entire training pipeline from data processing to model persistence.

**train() Function Parameters and Flow**
```mermaid
graph TB
    subgraph "Function Signature"
        TRAIN_FUNC["train()"] --> START_DATE["start_date"]
        TRAIN_FUNC --> END_DATE["end_date"]
        TRAIN_FUNC --> TICKER_LIST["ticker_list"]
        TRAIN_FUNC --> DATA_SOURCE["data_source"]
        TRAIN_FUNC --> TIME_INTERVAL["time_interval"]
        TRAIN_FUNC --> TECH_INDICATORS["technical_indicator_list"]
        TRAIN_FUNC --> DRL_LIB["drl_lib"]
        TRAIN_FUNC --> ENV["env"]
        TRAIN_FUNC --> MODEL_NAME["model_name"]
        TRAIN_FUNC --> IF_VIX["if_vix=True"]
        TRAIN_FUNC --> KWARGS["**kwargs"]
    end
    
    subgraph "Execution Flow"
        START_DATE --> DP_INIT["DataProcessor(data_source, **kwargs)"]
        DP_INIT --> DOWNLOAD["dp.download_data(ticker_list, start_date, end_date, time_interval)"]
        DOWNLOAD --> CLEAN["dp.clean_data(data)"]
        CLEAN --> ADD_TECH["dp.add_technical_indicator(data, technical_indicator_list)"]
        ADD_TECH --> VIX_CHECK["if if_vix: dp.add_vix(data)"]
        VIX_CHECK --> DF_TO_ARRAY["dp.df_to_array(data, if_vix)"]
        DF_TO_ARRAY --> ENV_CONFIG["env_config = {...}"]
        ENV_CONFIG --> ENV_INSTANCE["env_instance = env(config=env_config)"]
    end
```

**DRL Library Branch Selection**
```mermaid
graph TB
    subgraph "Library Selection Logic"
        CWD["cwd = kwargs.get('cwd', './' + str(model_name))"] --> DRL_CHECK["if drl_lib == ..."]
        DRL_CHECK --> ERL_BRANCH["'elegantrl'"]
        DRL_CHECK --> RLLIB_BRANCH["'rllib'"]
        DRL_CHECK --> SB3_BRANCH["'stable_baselines3'"]
        DRL_CHECK --> ERROR["ValueError"]
        
        ERL_BRANCH --> ERL_IMPORT["from finrl.agents.elegantrl.models import DRLAgent as DRLAgent_erl"]
        RLLIB_BRANCH --> RLLIB_IMPORT["from finrl.agents.rllib.models import DRLAgent as DRLAgent_rllib"]
        SB3_BRANCH --> SB3_IMPORT["from finrl.agents.stablebaselines3.models import DRLAgent as DRLAgent_sb3"]
    end
```

Sources: [finrl/train.py:16-101]()

### Data Processing Pipeline

The training process begins with comprehensive data processing that transforms raw market data into format suitable for DRL training.

| Processing Step | Function | Purpose |
|---|---|---|
| Data Download | `dp.download_data()` | Fetch market data from specified source |
| Data Cleaning | `dp.clean_data()` | Remove inconsistencies and handle missing values |
| Technical Indicators | `dp.add_technical_indicator()` | Add technical analysis indicators |
| VIX Integration | `dp.add_vix()` | Add volatility index for market turbulence |
| Array Conversion | `dp.df_to_array()` | Convert DataFrame to numpy arrays |

Sources: [finrl/train.py:30-36]()

### Environment Configuration

The processed data arrays are packaged into an environment configuration dictionary that initializes the trading environment for training.

**Environment Configuration Structure**
```mermaid
graph TD
    subgraph "Data Arrays"
        DF_TO_ARRAY["dp.df_to_array(data, if_vix)"] --> PA["price_array"]
        DF_TO_ARRAY --> TA["tech_array"]
        DF_TO_ARRAY --> TUA["turbulence_array"]
    end
    
    subgraph "Environment Config Dictionary"
        PA --> ENV_CONFIG["env_config"]
        TA --> ENV_CONFIG
        TUA --> ENV_CONFIG
        TRAIN_FLAG["'if_train': True"] --> ENV_CONFIG
        ENV_CONFIG --> ENV_FIELDS["{'price_array': price_array,<br/>'tech_array': tech_array,<br/>'turbulence_array': turbulence_array,<br/>'if_train': True}"]
    end
    
    subgraph "Environment Instantiation"
        ENV_FIELDS --> ENV_INSTANCE["env_instance = env(config=env_config)"]
    end
```

The `env_config` dictionary provides the trading environment with historical price data, technical indicators, turbulence measurements, and the training mode flag.

Sources: [finrl/train.py:37-43]()

## DRL Library Integration

FinRL supports multiple DRL libraries, each with its own training workflow and configuration.

### ElegantRL Training

```mermaid
graph TB
    subgraph "ElegantRL Training Flow"
        ERL_AGENT["DRLAgent_erl"] --> GET_MODEL["get_model()"]
        GET_MODEL --> ERL_PARAMS["erl_params"]
        ERL_PARAMS --> MODEL["model"]
        MODEL --> TRAIN_MODEL["train_model()"]
        TRAIN_MODEL --> BREAK_STEP["break_step"]
        BREAK_STEP --> CWD["cwd"]
        CWD --> TRAINED_MODEL["trained_model"]
    end
```

**Key Parameters:**
- `break_step`: Total training timesteps
- `erl_params`: ElegantRL-specific parameters from config
- `cwd`: Current working directory for model saving

Sources: [finrl/train.py:48-62]()

### RLlib Training

```mermaid
graph TB
    subgraph "RLlib Training Flow"
        RLLIB_AGENT["DRLAgent_rllib"] --> GET_MODEL_RLLIB["get_model()"]
        GET_MODEL_RLLIB --> MODEL_CONFIG["model_config"]
        MODEL_CONFIG --> RLLIB_PARAMS["rllib_params"]
        RLLIB_PARAMS --> TRAIN_MODEL_RLLIB["train_model()"]
        TRAIN_MODEL_RLLIB --> TOTAL_EPISODES["total_episodes"]
        TOTAL_EPISODES --> SAVE_MODEL["save()"]
    end
```

**Key Parameters:**
- `total_episodes`: Number of training episodes
- `rllib_params`: RLlib-specific parameters (lr, train_batch_size, gamma)
- Model configuration includes learning rate, batch size, and gamma

Sources: [finrl/train.py:63-85]()

### Stable Baselines3 Training

```mermaid
graph TB
    subgraph "Stable Baselines3 Training Flow"
        SB3_AGENT["DRLAgent_sb3"] --> GET_MODEL_SB3["get_model()"]
        GET_MODEL_SB3 --> AGENT_PARAMS["agent_params"]
        AGENT_PARAMS --> MODEL_SB3["model"]
        MODEL_SB3 --> TRAIN_MODEL_SB3["train_model()"]
        TRAIN_MODEL_SB3 --> TOTAL_TIMESTEPS["total_timesteps"]
        TOTAL_TIMESTEPS --> TB_LOG["tb_log_name"]
        TB_LOG --> SAVE_SB3["save()"]
    end
```

**Key Parameters:**
- `total_timesteps`: Total training timesteps
- `agent_params`: Algorithm-specific parameters
- `tb_log_name`: TensorBoard logging name

Sources: [finrl/train.py:86-98]()

## Configuration and Parameters

### Algorithm-Specific Parameter Configuration

The training process uses predefined parameter configurations for different DRL algorithms, imported from the config module. These parameters are passed through `kwargs` to the respective agent implementations.

**Parameter Configuration Sources**
```mermaid
graph TB
    subgraph "Config Imports"
        CONFIG_MODULE["finrl.config"] --> ERL_PARAMS["ERL_PARAMS"]
        CONFIG_MODULE --> RLLIB_PARAMS["RLlib_PARAMS"]
        CONFIG_MODULE --> SAC_PARAMS["SAC_PARAMS"]
        CONFIG_MODULE --> INDICATORS["INDICATORS"]
        CONFIG_MODULE --> TRAIN_DATES["TRAIN_START_DATE, TRAIN_END_DATE"]
    end
    
    subgraph "Parameter Usage"
        ERL_PARAMS --> ERL_KWARGS["erl_params=ERL_PARAMS"]
        RLLIB_PARAMS --> RLLIB_KWARGS["rllib_params=RLlib_PARAMS"]
        SAC_PARAMS --> SB3_KWARGS["agent_params=SAC_PARAMS"]
        INDICATORS --> TECH_LIST["technical_indicator_list=INDICATORS"]
    end
    
    subgraph "Training Function Parameters"
        ERL_KWARGS --> TRAIN_CALL["train(..., erl_params=ERL_PARAMS, ...)"]
        RLLIB_KWARGS --> TRAIN_CALL
        SB3_KWARGS --> TRAIN_CALL
        TECH_LIST --> TRAIN_CALL
    end
```

**Parameter Extraction and Usage**
```mermaid
graph TB
    subgraph "ElegantRL Parameters"
        ERL_GET["kwargs.get('erl_params')"] --> ERL_MODEL["agent.get_model(model_name, model_kwargs=erl_params)"]
        BREAK_STEP["kwargs.get('break_step', 1e6)"] --> ERL_TRAIN["agent.train_model(model=model, cwd=cwd, total_timesteps=break_step)"]
    end
    
    subgraph "RLlib Parameters"
        RLLIB_GET["kwargs.get('rllib_params')"] --> RLLIB_CONFIG["model_config['lr'] = rllib_params['lr']<br/>model_config['train_batch_size'] = rllib_params['train_batch_size']<br/>model_config['gamma'] = rllib_params['gamma']"]
        TOTAL_EPISODES["kwargs.get('total_episodes', 100)"] --> RLLIB_TRAIN["agent_rllib.train_model(..., total_episodes=total_episodes)"]
    end
    
    subgraph "Stable Baselines3 Parameters"
        SB3_GET["kwargs.get('agent_params')"] --> SB3_MODEL["agent.get_model(model_name, model_kwargs=agent_params)"]
        TOTAL_TIMESTEPS["kwargs.get('total_timesteps', 1e6)"] --> SB3_TRAIN["agent.train_model(model=model, tb_log_name=model_name, total_timesteps=total_timesteps)"]
    end
```

| Parameter | Default Value | Usage | Library |
|---|---|---|---|
| `break_step` | `1e6` | Total training timesteps | ElegantRL |
| `total_episodes` | `100` | Number of training episodes | RLlib |
| `total_timesteps` | `1e6` | Total training timesteps | Stable Baselines3 |
| `net_dimension` | `2**7` | Neural network dimension | ElegantRL |
| `cwd` | `"./" + str(model_name)` | Model save directory | All libraries |

Sources: [finrl/train.py:3-9](), [finrl/train.py:46-98]()

### Training Date Configuration

Default training periods are configured in the system configuration, with applications often overriding these with their own date ranges:

**System Default Dates:**
```python
TRAIN_START_DATE = "2014-01-06"
TRAIN_END_DATE = "2020-07-31"
```

**Application-Specific Date Examples:**
```python
# From stock_trading.py example
train_start_date = "2009-01-01"
train_end_date = "2022-09-01"
trade_start_date = "2022-09-01"
trade_end_date = "2023-11-01"

# From rolling window example
train_start_date = "2009-01-01"
train_end_date = "2022-07-01"
rolling_window_length = 22  # trading days
```

Sources: [finrl/config.py:10-11](), [finrl/applications/stock_trading/stock_trading.py:306-309](), [finrl/applications/stock_trading/stock_trading_rolling_window.py:424-428]()

## Training Execution Flow

### Direct Function Execution

The primary way to execute training is through the `train()` function, either programmatically or through the demonstration code provided in [finrl/train.py]().

**Complete Training Execution Flow**
```mermaid
graph TB
    subgraph "Main Execution Block"
        MAIN_CHECK["if __name__ == '__main__':"] --> ENV_INIT["env = StockTradingEnv"]
        ENV_INIT --> KWARGS_INIT["kwargs = {}"]
        KWARGS_INIT --> TRAIN_CALL["train(...)"]
    end
    
    subgraph "Training Function Call"
        TRAIN_CALL --> PARAM_SET["Parameter Configuration"]
        PARAM_SET --> START_DATE_SET["start_date=TRAIN_START_DATE"]
        PARAM_SET --> END_DATE_SET["end_date=TRAIN_END_DATE"]
        PARAM_SET --> TICKER_SET["ticker_list=DOW_30_TICKER"]
        PARAM_SET --> DATA_SRC_SET["data_source='yahoofinance'"]
        PARAM_SET --> INTERVAL_SET["time_interval='1D'"]
        PARAM_SET --> TECH_SET["technical_indicator_list=INDICATORS"]
        PARAM_SET --> LIB_SET["drl_lib='elegantrl'"]
        PARAM_SET --> MODEL_SET["model_name='ppo'"]
        PARAM_SET --> CWD_SET["cwd='./test_ppo'"]
        PARAM_SET --> ERL_SET["erl_params=ERL_PARAMS"]
        PARAM_SET --> BREAK_SET["break_step=1e5"]
    end
```

**Alternative Library Demonstrations**
```mermaid
graph TB
    subgraph "Demo Configurations"
        ERL_DEMO["ElegantRL Demo (Active)"] --> ERL_CONFIG["drl_lib='elegantrl'<br/>model_name='ppo'<br/>erl_params=ERL_PARAMS<br/>break_step=1e5"]
        RLLIB_DEMO["RLlib Demo (Commented)"] --> RLLIB_CONFIG["drl_lib='rllib'<br/>model_name='ppo'<br/>rllib_params=RLlib_PARAMS<br/>total_episodes=30"]
        SB3_DEMO["Stable Baselines3 Demo (Commented)"] --> SB3_CONFIG["drl_lib='stable_baselines3'<br/>model_name='sac'<br/>agent_params=SAC_PARAMS<br/>total_timesteps=1e4"]
    end
```

### Training Parameters Configuration

The demonstration shows a complete parameter configuration for training:

```python
train(
    start_date=TRAIN_START_DATE,
    end_date=TRAIN_END_DATE,
    ticker_list=DOW_30_TICKER,
    data_source="yahoofinance",
    time_interval="1D",
    technical_indicator_list=INDICATORS,
    drl_lib="elegantrl",
    env=env,
    model_name="ppo",
    cwd="./test_ppo",
    erl_params=ERL_PARAMS,
    break_step=1e5,
    kwargs=kwargs,
)
```

### Library-Specific Execution Patterns

Each DRL library follows a distinct execution pattern within the `train()` function:

**ElegantRL Execution Pattern**
```mermaid
graph TB
    subgraph "ElegantRL Training Flow"
        ERL_CHECK["if drl_lib == 'elegantrl':"] --> ERL_IMPORT["from finrl.agents.elegantrl.models import DRLAgent as DRLAgent_erl"]
        ERL_IMPORT --> ERL_PARAMS_GET["break_step = kwargs.get('break_step', 1e6)<br/>erl_params = kwargs.get('erl_params')"]
        ERL_PARAMS_GET --> ERL_AGENT_CREATE["agent = DRLAgent_erl(env=env, price_array=price_array,<br/>tech_array=tech_array, turbulence_array=turbulence_array)"]
        ERL_AGENT_CREATE --> ERL_MODEL_GET["model = agent.get_model(model_name, model_kwargs=erl_params)"]
        ERL_MODEL_GET --> ERL_TRAIN["trained_model = agent.train_model(model=model, cwd=cwd, total_timesteps=break_step)"]
    end
```

**RLlib Execution Pattern**
```mermaid
graph TB
    subgraph "RLlib Training Flow"
        RLLIB_CHECK["elif drl_lib == 'rllib':"] --> RLLIB_IMPORT["from finrl.agents.rllib.models import DRLAgent as DRLAgent_rllib"]
        RLLIB_IMPORT --> RLLIB_PARAMS_GET["total_episodes = kwargs.get('total_episodes', 100)<br/>rllib_params = kwargs.get('rllib_params')"]
        RLLIB_PARAMS_GET --> RLLIB_AGENT_CREATE["agent_rllib = DRLAgent_rllib(env=env, price_array=price_array,<br/>tech_array=tech_array, turbulence_array=turbulence_array)"]
        RLLIB_AGENT_CREATE --> RLLIB_MODEL_GET["model, model_config = agent_rllib.get_model(model_name)"]
        RLLIB_MODEL_GET --> RLLIB_CONFIG_UPDATE["model_config['lr'] = rllib_params['lr']<br/>model_config['train_batch_size'] = rllib_params['train_batch_size']<br/>model_config['gamma'] = rllib_params['gamma']"]
        RLLIB_CONFIG_UPDATE --> RLLIB_TRAIN["trained_model = agent_rllib.train_model(model=model, model_name=model_name,<br/>model_config=model_config, total_episodes=total_episodes)"]
        RLLIB_TRAIN --> RLLIB_SAVE["trained_model.save(cwd)"]
    end
```

**Stable Baselines3 Execution Pattern**
```mermaid
graph TB
    subgraph "Stable Baselines3 Training Flow"
        SB3_CHECK["elif drl_lib == 'stable_baselines3':"] --> SB3_IMPORT["from finrl.agents.stablebaselines3.models import DRLAgent as DRLAgent_sb3"]
        SB3_IMPORT --> SB3_PARAMS_GET["total_timesteps = kwargs.get('total_timesteps', 1e6)<br/>agent_params = kwargs.get('agent_params')"]
        SB3_PARAMS_GET --> SB3_AGENT_CREATE["agent = DRLAgent_sb3(env=env_instance)"]
        SB3_AGENT_CREATE --> SB3_MODEL_GET["model = agent.get_model(model_name, model_kwargs=agent_params)"]
        SB3_MODEL_GET --> SB3_TRAIN["trained_model = agent.train_model(model=model, tb_log_name=model_name, total_timesteps=total_timesteps)"]
        SB3_TRAIN --> SB3_PRINT["print('Training is finished!')"]
        SB3_PRINT --> SB3_SAVE["trained_model.save(cwd)"]
        SB3_SAVE --> SB3_PRINT_SAVE["print('Trained model is saved in ' + str(cwd))"]
    end
```

Sources: [finrl/train.py:103-161]()

## Model Output and Persistence

### Model Saving

Trained models are saved using different mechanisms depending on the DRL library:

- **ElegantRL**: Models are saved automatically during training
- **RLlib**: Uses `trained_model.save(cwd)` 
- **Stable Baselines3**: Uses `trained_model.save(cwd)` with console feedback

### Output Locations

| Component | Default Directory | Configuration |
|---|---|---|
| Trained Models | `trained_models/` | `TRAINED_MODEL_DIR` |
| Training Logs | `tensorboard_log/` | `TENSORBOARD_LOG_DIR` |
| Results | `results/` | `RESULTS_DIR` |
| Datasets | `datasets/` | `DATA_SAVE_DIR` |

Sources: [finrl/config.py:4-7](), [finrl/train.py:96-98]()

---

# Page: Testing and Backtesting

# Testing and Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Stock_NeurIPS2018_2_Train.ipynb](examples/Stock_NeurIPS2018_2_Train.ipynb)
- [examples/Stock_NeurIPS2018_3_Backtest.ipynb](examples/Stock_NeurIPS2018_3_Backtest.ipynb)
- [finrl/meta/env_stock_trading/env_stock_papertrading.py](finrl/meta/env_stock_trading/env_stock_papertrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading.py](finrl/meta/env_stock_trading/env_stocktrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading_np.py](finrl/meta/env_stock_trading/env_stocktrading_np.py)
- [finrl/plot.py](finrl/plot.py)
- [finrl/test.py](finrl/test.py)
- [finrl/trade.py](finrl/trade.py)
- [finrl/train.py](finrl/train.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the testing and backtesting functionality in FinRL, which enables evaluation of trained DRL agents on historical data and live market simulation. The testing system supports multiple DRL libraries and provides comprehensive performance analysis tools for validating trading strategies.

For information about training agents, see [Training Process](#5.1). For live trading deployment, see [Paper Trading](#5.3).

## Purpose and Scope

The FinRL testing and backtesting system serves three primary functions:

1. **Historical Backtesting**: Evaluate trained models on out-of-sample historical data
2. **Performance Analysis**: Generate comprehensive metrics and visualizations 
3. **Paper Trading Simulation**: Test strategies in simulated live market conditions

The system supports agents trained with ElegantRL, Stable Baselines 3, and RLlib libraries, providing a unified interface for model evaluation across different DRL frameworks.

## Testing Workflow Overview

```mermaid
graph TB
    subgraph "Data Preparation"
        DP["DataProcessor"] --> DATA["Historical Data"]
        DATA --> ARRAYS["price_array, tech_array, turbulence_array"]
    end
    
    subgraph "Environment Setup"
        ARRAYS --> ENV_CONFIG["env_config"]
        ENV_CONFIG --> TEST_ENV["Testing Environment"]
    end
    
    subgraph "Model Loading & Prediction"
        TRAINED_MODEL["Trained Model"] --> AGENT_PRED["Agent.DRL_prediction()"]
        TEST_ENV --> AGENT_PRED
        AGENT_PRED --> RESULTS["episode_total_assets"]
    end
    
    subgraph "Performance Analysis"
        RESULTS --> PLOT["backtest_plot()"]
        RESULTS --> STATS["backtest_stats()"]
        PLOT --> CHARTS["Performance Charts"]
        STATS --> METRICS["Financial Metrics"]
    end
    
    TEST_FUNC["test()"] --> DP
    TEST_FUNC --> TRAINED_MODEL
    CHARTS --> OUTPUT["Backtesting Results"]
    METRICS --> OUTPUT
```

**Testing Workflow Architecture**

Sources: [finrl/test.py:11-81](), [finrl/plot.py:38-47](), [finrl/plot.py:50-74]()

## Core Testing Components

```mermaid
graph TB
    subgraph "Entry Points"
        TEST_PY["test() - finrl/test.py"]
        TRADE_PY["trade() - finrl/trade.py"]
    end
    
    subgraph "DRL Agent Prediction Methods"
        ERL_PRED["DRLAgent_erl.DRL_prediction()"]
        SB3_PRED["DRLAgent_sb3.DRL_prediction_load_from_file()"]
        RLLIB_PRED["DRLAgent_rllib.DRL_prediction()"]
    end
    
    subgraph "Testing Environments"
        STOCK_ENV["StockTradingEnv"]
        PAPER_ENV["AlpacaPaperTrading"]
    end
    
    subgraph "Performance Analysis"
        BACKTEST_STATS["backtest_stats()"]
        BACKTEST_PLOT["backtest_plot()"]
        GET_DAILY_RETURN["get_daily_return()"]
    end
    
    TEST_PY --> ERL_PRED
    TEST_PY --> SB3_PRED
    TEST_PY --> RLLIB_PRED
    
    TRADE_PY --> TEST_PY
    TRADE_PY --> PAPER_ENV
    
    ERL_PRED --> STOCK_ENV
    SB3_PRED --> STOCK_ENV
    RLLIB_PRED --> STOCK_ENV
    
    ERL_PRED --> BACKTEST_STATS
    SB3_PRED --> BACKTEST_PLOT
    RLLIB_PRED --> GET_DAILY_RETURN
```

**Core Testing Components and Code Entities**

Sources: [finrl/test.py:50-81](), [finrl/trade.py:7-79](), [finrl/plot.py:20-47]()

## Backtesting Process

The backtesting process is implemented through the `test()` function which handles data preparation, environment setup, and model evaluation for different DRL libraries.

### Data Processing Pipeline

The testing pipeline begins with data processing using the same components as training:

```python
# Data fetching and preprocessing
dp = DataProcessor(data_source, **kwargs)
data = dp.download_data(ticker_list, start_date, end_date, time_interval)
data = dp.clean_data(data)
data = dp.add_technical_indicator(data, technical_indicator_list)
if if_vix:
    data = dp.add_vix(data)
price_array, tech_array, turbulence_array = dp.df_to_array(data, if_vix)
```

Sources: [finrl/test.py:28-35]()

### Environment Configuration

The testing environment is configured with `if_train=False` to ensure deterministic evaluation:

| Parameter | Purpose | Testing Value |
|-----------|---------|---------------|
| `price_array` | Historical price data | Processed test period data |
| `tech_array` | Technical indicators | Computed indicators for test period |
| `turbulence_array` | Market turbulence data | VIX or computed turbulence |
| `if_train` | Training/testing mode flag | `False` for deterministic testing |

Sources: [finrl/test.py:37-43]()

### DRL Library-Specific Prediction

#### ElegantRL Testing
```python
episode_total_assets = DRLAgent_erl.DRL_prediction(
    model_name=model_name,
    cwd=cwd,
    net_dimension=net_dimension,
    environment=env_instance,
)
```

#### Stable Baselines 3 Testing  
```python
episode_total_assets = DRLAgent_sb3.DRL_prediction_load_from_file(
    model_name=model_name, 
    environment=env_instance, 
    cwd=cwd
)
```

#### RLlib Testing
```python
episode_total_assets = DRLAgent_rllib.DRL_prediction(
    model_name=model_name,
    env=env,
    price_array=price_array,
    tech_array=tech_array,
    turbulence_array=turbulence_array,
    agent_path=cwd,
)
```

Sources: [finrl/test.py:53-78]()

## Performance Analysis

The testing system provides comprehensive performance analysis through multiple functions in `finrl/plot.py`.

### Financial Metrics Calculation

```mermaid
graph LR
    ACCOUNT_VALUE["account_value DataFrame"] --> GET_DAILY_RETURN["get_daily_return()"]
    GET_DAILY_RETURN --> DAILY_RETURNS["daily_return Series"]
    DAILY_RETURNS --> PERF_STATS["timeseries.perf_stats()"]
    PERF_STATS --> METRICS["Financial Metrics"]
    
    METRICS --> SHARPE["Sharpe Ratio"]
    METRICS --> MAX_DD["Max Drawdown"]
    METRICS --> ANNUAL_RETURN["Annual Return"]
    METRICS --> VOLATILITY["Volatility"]
```

**Performance Metrics Calculation Flow**

The `backtest_stats()` function computes key financial metrics:

```python
def backtest_stats(account_value, value_col_name="account_value"):
    dr_test = get_daily_return(account_value, value_col_name=value_col_name)
    perf_stats_all = timeseries.perf_stats(
        returns=dr_test,
        positions=None,
        transactions=None,
        turnover_denom="AGB",
    )
    return perf_stats_all
```

Sources: [finrl/plot.py:38-47]()

### Visualization and Comparison

The `backtest_plot()` function generates comprehensive performance visualizations including:

- **Cumulative Returns**: Portfolio value over time
- **Benchmark Comparison**: Against market indices (e.g., DJIA)
- **Risk Metrics**: Drawdown analysis and volatility
- **Transaction Analysis**: Buy/sell signal visualization

```python
def backtest_plot(account_value, baseline_start, baseline_end, baseline_ticker="^DJI"):
    # Get strategy returns
    test_returns = get_daily_return(df, value_col_name=value_col_name)
    
    # Get baseline returns  
    baseline_df = get_baseline(ticker=baseline_ticker, start=baseline_start, end=baseline_end)
    baseline_returns = get_daily_return(baseline_df, value_col_name="close")
    
    # Generate comprehensive tearsheet
    pyfolio.create_full_tear_sheet(returns=test_returns, benchmark_rets=baseline_returns)
```

Sources: [finrl/plot.py:50-74]()

## Paper Trading Mode

The testing system supports paper trading simulation through the `trade()` function when `trade_mode="paper_trading"`.

### Paper Trading Architecture

```mermaid
graph TB
    subgraph "Paper Trading Components"
        ALPACA_API["Alpaca API"]
        PAPER_TRADING["AlpacaPaperTrading"]
        STATE_PROCESSOR["AlpacaProcessor"]
    end
    
    subgraph "Real-time Data Flow"
        LIVE_DATA["Live Market Data"] --> STATE_PROCESSOR
        STATE_PROCESSOR --> CURRENT_STATE["Current State"]
        CURRENT_STATE --> DRL_AGENT["DRL Agent"]
        DRL_AGENT --> ACTIONS["Trading Actions"]
        ACTIONS --> ALPACA_API
    end
    
    subgraph "Market Interface"
        ALPACA_API --> ORDER_EXECUTION["Order Execution"]
        ORDER_EXECUTION --> PORTFOLIO_UPDATE["Portfolio Update"]
        PORTFOLIO_UPDATE --> CURRENT_STATE
    end
    
    PAPER_TRADING --> STATE_PROCESSOR
    PAPER_TRADING --> DRL_AGENT
    PAPER_TRADING --> ALPACA_API
```

**Paper Trading System Architecture**

The paper trading implementation provides:

- **Real-time Data Processing**: Live market data fetching and state construction
- **Action Execution**: Converting DRL agent outputs to market orders  
- **Portfolio Tracking**: Real-time portfolio value and position monitoring
- **Risk Management**: Turbulence-based position liquidation

Sources: [finrl/trade.py:40-72](), [finrl/meta/env_stock_trading/env_stock_papertrading.py:16-383]()

### Paper Trading Configuration

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `API_KEY` | Alpaca API authentication | Required |
| `API_SECRET` | Alpaca API secret | Required |  
| `API_BASE_URL` | Alpaca API endpoint | Paper trading URL |
| `turbulence_thresh` | Risk management threshold | 30 |
| `max_stock` | Maximum position size | 100 |
| `latency` | Trading latency simulation | None |

Sources: [finrl/trade.py:17-50]()

## Testing Environments

The testing system uses specialized environment configurations optimized for evaluation.

### Environment Comparison

| Environment | Use Case | Key Features |
|-------------|----------|--------------|
| `StockTradingEnv` | Historical backtesting | Deterministic replay, full market simulation |
| `StockTradingEnvNp` | High-performance testing | NumPy optimization, faster execution |
| `AlpacaPaperTrading` | Live simulation | Real-time data, actual API integration |

### Testing Environment Setup

```python
env_config = {
    "price_array": price_array,
    "tech_array": tech_array, 
    "turbulence_array": turbulence_array,
    "if_train": False,  # Critical for deterministic testing
}
env_instance = env(config=env_config)
```

The `if_train=False` parameter ensures:
- **Deterministic Behavior**: No random initialization of portfolios
- **Consistent Results**: Reproducible backtesting outcomes
- **Fair Evaluation**: Same starting conditions across different models

Sources: [finrl/test.py:37-43](), [finrl/meta/env_stock_trading/env_stocktrading.py:369-408](), [finrl/meta/env_stock_trading/env_stocktrading_np.py:80-106]()

---

# Page: Paper Trading

# Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py](finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py)
- [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py](finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py)
- [finrl/meta/env_portfolio_allocation/env_portfolio.py](finrl/meta/env_portfolio_allocation/env_portfolio.py)
- [finrl/meta/env_stock_trading/env_nas100_wrds.py](finrl/meta/env_stock_trading/env_nas100_wrds.py)
- [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py](finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py)
- [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py](finrl/meta/env_stock_trading/env_stocktrading_stoploss.py)
- [finrl/meta/paper_trading/alpaca.py](finrl/meta/paper_trading/alpaca.py)

</details>



This document covers the paper trading system in FinRL, which enables live and simulated trading using real market APIs. The paper trading functionality bridges trained reinforcement learning models with actual market execution through broker APIs, primarily Alpaca. For information about model training, see [Training Process](#5.1). For backtesting procedures, see [Testing and Backtesting](#5.2).

## Overview

The paper trading system provides a production-ready interface for deploying trained DRL agents in live market conditions. It supports real-time data processing, automated order execution, and risk management features while maintaining compatibility with multiple DRL libraries.

```mermaid
graph TD
    subgraph "Paper Trading System"
        PTA["PaperTradingAlpaca<br/>Main Trading Engine"]
        STATE["get_state()<br/>Real-time Market Data"]
        TRADE["trade()<br/>Decision Making"]
        ORDER["submitOrder()<br/>Order Execution"]
    end
    
    subgraph "External APIs"
        ALPACA["Alpaca API<br/>alpaca_trade_api.REST"]
        MARKET["Market Data<br/>Real-time Prices"]
    end
    
    subgraph "DRL Models"
        ELEGANT["ElegantRL Model<br/>actor.pth"]
        SB3["Stable Baselines 3<br/>PPO.load()"]
        RLLIB["RLlib Trainer<br/>PPOTrainer"]
    end
    
    PTA --> STATE
    STATE --> TRADE
    TRADE --> ORDER
    ORDER --> ALPACA
    
    ALPACA --> MARKET
    
    ELEGANT --> TRADE
    SB3 --> TRADE
    RLLIB --> TRADE
    
    STATE --> ALPACA
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:19-101]()

## Architecture Components

The paper trading system centers around the `PaperTradingAlpaca` class, which orchestrates model loading, market data processing, and order execution.

### Core Components

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Trading Engine | `PaperTradingAlpaca` | Main coordinator for paper trading operations |
| Model Loading | `__init__` method | Loads and initializes DRL models from different libraries |
| Market Interface | `AlpacaProcessor` | Fetches real-time market data and technical indicators |
| Decision Engine | `trade()` | Processes market state and generates trading decisions |
| Order Management | `submitOrder()` | Executes buy/sell orders through Alpaca API |

```mermaid
graph TB
    subgraph "PaperTradingAlpaca Class Structure"
        INIT["__init__()<br/>Model Loading & API Connection"]
        RUN["run()<br/>Main Trading Loop"]
        TRADE_METHOD["trade()<br/>Generate Actions"]
        GET_STATE["get_state()<br/>Market Data Processing"]
        SUBMIT["submitOrder()<br/>Order Execution"]
        AWAIT["awaitMarketOpen()<br/>Market Schedule Management"]
    end
    
    subgraph "Supporting Classes"
        AP["AlpacaProcessor<br/>Data Processing"]
        AGENT_PPO["AgentPPO<br/>ElegantRL Agent"]
        STOCK_ENV["StockEnvEmpty<br/>RLlib Environment"]
    end
    
    INIT --> RUN
    RUN --> AWAIT
    RUN --> TRADE_METHOD
    TRADE_METHOD --> GET_STATE
    TRADE_METHOD --> SUBMIT
    
    GET_STATE --> AP
    INIT --> AGENT_PPO
    INIT --> STOCK_ENV
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:19-392]()

## DRL Library Integration

The paper trading system supports three major DRL libraries through a unified interface pattern, enabling seamless deployment of models trained with different frameworks.

### Model Loading Strategy

```mermaid
graph LR
    subgraph "DRL Library Detection"
        INIT_PARAMS["drl_lib parameter<br/>agent parameter"]
        LIB_CHECK{"Library Type"}
    end
    
    subgraph "ElegantRL Path"
        ERL_AGENT["AgentPPO<br/>from common import"]
        ERL_LOAD["torch.load(actor.pth)<br/>state_dict loading"]
        ERL_ACT["self.act = actor<br/>inference method"]
    end
    
    subgraph "Stable Baselines 3 Path"
        SB3_LOAD["PPO.load(cwd)<br/>model loading"]
        SB3_MODEL["self.model<br/>prediction interface"]
    end
    
    subgraph "RLlib Path"
        RLLIB_CONFIG["ppo.DEFAULT_CONFIG<br/>configuration setup"]
        RLLIB_TRAINER["PPOTrainer<br/>trainer initialization"]
        RLLIB_RESTORE["trainer.restore(cwd)<br/>checkpoint loading"]
    end
    
    INIT_PARAMS --> LIB_CHECK
    LIB_CHECK -->|"elegantrl"| ERL_AGENT
    LIB_CHECK -->|"stable_baselines3"| SB3_LOAD
    LIB_CHECK -->|"rllib"| RLLIB_CONFIG
    
    ERL_AGENT --> ERL_LOAD --> ERL_ACT
    SB3_LOAD --> SB3_MODEL
    RLLIB_CONFIG --> RLLIB_TRAINER --> RLLIB_RESTORE
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:40-93]()

### Inference Implementation

The system normalizes inference across different DRL libraries during the trading decision process:

| Library | Inference Method | Implementation |
|---------|-----------------|----------------|
| ElegantRL | `self.act(s_tensor)` | PyTorch tensor processing with device handling |
| Stable Baselines 3 | `self.model.predict(state)[0]` | Direct model prediction |
| RLlib | `self.agent.compute_single_action(state)` | Ray RLlib action computation |

**Sources:** [finrl/meta/paper_trading/alpaca.py:215-231]()

## Trading Workflow

The paper trading system operates through a continuous loop that manages market hours, processes real-time data, and executes trading decisions.

### Main Trading Loop

```mermaid
graph TD
    START["run() - Start Trading"]
    CANCEL["Cancel Open Orders<br/>alpaca.list_orders()"]
    WAIT["awaitMarketOpen()<br/>Wait for Market"]
    
    subgraph "Trading Session"
        CLOCK["Check Market Clock<br/>alpaca.get_clock()"]
        TIME_CHECK{"Time to Close < 2min?"}
        CLOSE_POSITIONS["Close All Positions<br/>Liquidation Strategy"]
        NORMAL_TRADE["trade()<br/>Normal Trading"]
        SLEEP["time.sleep(time_interval)<br/>Wait for Next Iteration"]
    end
    
    START --> CANCEL
    CANCEL --> WAIT
    WAIT --> CLOCK
    CLOCK --> TIME_CHECK
    TIME_CHECK -->|Yes| CLOSE_POSITIONS
    TIME_CHECK -->|No| NORMAL_TRADE
    CLOSE_POSITIONS --> SLEEP
    NORMAL_TRADE --> SLEEP
    SLEEP --> CLOCK
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:147-197]()

### Trading Decision Process

```mermaid
graph TB
    subgraph "State Processing"
        GET_STATE["get_state()<br/>Market Data Retrieval"]
        ALPACA_PROC["AlpacaProcessor.fetch_latest_data()<br/>Price, Tech, Turbulence"]
        STATE_BUILD["State Vector Construction<br/>Cash, Turbulence, Prices, Holdings"]
    end
    
    subgraph "Decision Making"
        MODEL_PRED["Model Prediction<br/>Library-specific inference"]
        ACTION_SCALE["Action Scaling<br/>action * max_stock"]
        TURB_CHECK{"Turbulence Check<br/>turbulence_bool"}
    end
    
    subgraph "Order Execution"
        SELL_ORDERS["Process Sell Orders<br/>action < -min_action"]
        BUY_ORDERS["Process Buy Orders<br/>action > min_action"]
        LIQUIDATE["Liquidate All<br/>Turbulence Response"]
        SUBMIT_ORDER["submitOrder()<br/>Threading"]
    end
    
    GET_STATE --> ALPACA_PROC
    ALPACA_PROC --> STATE_BUILD
    STATE_BUILD --> MODEL_PRED
    MODEL_PRED --> ACTION_SCALE
    ACTION_SCALE --> TURB_CHECK
    
    TURB_CHECK -->|"Normal"| SELL_ORDERS
    TURB_CHECK -->|"High Turbulence"| LIQUIDATE
    SELL_ORDERS --> BUY_ORDERS
    BUY_ORDERS --> SUBMIT_ORDER
    LIQUIDATE --> SUBMIT_ORDER
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:212-301]()

## State Management

The system constructs market state vectors by combining real-time market data with portfolio information and technical indicators.

### State Vector Components

The `get_state()` method builds a comprehensive state representation:

```mermaid
graph LR
    subgraph "Data Sources"
        ALPACA_API["Alpaca API<br/>Real-time Data"]
        POSITIONS["Current Positions<br/>alpaca.list_positions()"]
        ACCOUNT["Account Info<br/>alpaca.get_account()"]
    end
    
    subgraph "State Components"
        CASH_NORM["Cash Amount<br/>* 2^-12 normalization"]
        TURB_SIG["Turbulence Signal<br/>sigmoid_sign() transformation"]
        TURB_BOOL["Turbulence Boolean<br/>threshold comparison"]
        PRICE_SCALE["Price Data<br/>* 2^-6 scaling"]
        STOCK_SCALE["Stock Holdings<br/>* 2^-6 scaling"]
        STOCK_CD["Stock Cooldown<br/>stocks_cd tracking"]
        TECH_NORM["Technical Indicators<br/>* 2^-7 normalization"]
    end
    
    STATE_VECTOR["Final State Vector<br/>np.hstack() concatenation"]
    
    ALPACA_API --> CASH_NORM
    ALPACA_API --> TURB_SIG
    ALPACA_API --> TURB_BOOL
    ALPACA_API --> PRICE_SCALE
    POSITIONS --> STOCK_SCALE
    ALPACA_API --> TECH_NORM
    
    CASH_NORM --> STATE_VECTOR
    TURB_SIG --> STATE_VECTOR
    TURB_BOOL --> STATE_VECTOR
    PRICE_SCALE --> STATE_VECTOR
    STOCK_SCALE --> STATE_VECTOR
    STOCK_CD --> STATE_VECTOR
    TECH_NORM --> STATE_VECTOR
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:302-345]()

### Data Normalization

The system applies specific normalization factors to ensure numerical stability:

| Component | Normalization Factor | Purpose |
|-----------|---------------------|---------|
| Cash Amount | `2^-12` | Scale large monetary values |
| Turbulence | `2^-5` | Normalize turbulence indicator |
| Prices | `2^-6` | Scale price data |
| Stock Holdings | `2^-6` | Normalize position sizes |
| Technical Indicators | `2^-7` | Scale technical indicators |

**Sources:** [finrl/meta/paper_trading/alpaca.py:329-341]()

## Order Execution

The system implements threaded order execution to handle multiple simultaneous trades efficiently while maintaining proper cash and position management.

### Order Processing Logic

```mermaid
graph TD
    subgraph "Action Processing"
        ACTIONS["Raw Actions<br/>from Model"]
        MIN_ACTION["Minimum Action<br/>min_action = 10"]
        SELL_FILTER["Sell Filter<br/>action < -min_action"]
        BUY_FILTER["Buy Filter<br/>action > min_action"]
    end
    
    subgraph "Sell Orders"
        SELL_CALC["Calculate Sell Quantity<br/>min(stocks[i], -action[i])"]
        SELL_THREAD["Threading<br/>tSubmitOrder.start()"]
        SELL_SUBMIT["submitOrder(qty, symbol, 'sell')"]
    end
    
    subgraph "Buy Orders"
        CASH_CHECK["Cash Validation<br/>self.cash availability"]
        BUY_CALC["Calculate Buy Quantity<br/>min(cash//price[i], action[i])"]
        BUY_THREAD["Threading<br/>tSubmitOrder.start()"]
        BUY_SUBMIT["submitOrder(qty, symbol, 'buy')"]
    end
    
    subgraph "Order Validation"
        QTY_CHECK{"qty > 0?"}
        API_CALL["alpaca.submit_order()<br/>Market Order"]
        SUCCESS_LOG["Order Confirmation"]
        ERROR_LOG["Order Failure"]
    end
    
    ACTIONS --> MIN_ACTION
    MIN_ACTION --> SELL_FILTER
    MIN_ACTION --> BUY_FILTER
    
    SELL_FILTER --> SELL_CALC
    SELL_CALC --> SELL_THREAD
    SELL_THREAD --> SELL_SUBMIT
    
    BUY_FILTER --> CASH_CHECK
    CASH_CHECK --> BUY_CALC
    BUY_CALC --> BUY_THREAD
    BUY_THREAD --> BUY_SUBMIT
    
    SELL_SUBMIT --> QTY_CHECK
    BUY_SUBMIT --> QTY_CHECK
    QTY_CHECK -->|Yes| API_CALL
    QTY_CHECK -->|No| SUCCESS_LOG
    API_CALL --> SUCCESS_LOG
    API_CALL --> ERROR_LOG
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:234-301](), [finrl/meta/paper_trading/alpaca.py:347-384]()

### Risk Management Features

The system implements several risk management mechanisms:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Turbulence Protection | Liquidate all positions when `turbulence >= turbulence_thresh` | Market volatility protection |
| Market Close Protection | Force close positions 2 minutes before market close | Ensure order execution |
| Cash Management | Validate available cash before buy orders | Prevent overdraft |
| Position Limits | Respect current holdings for sell orders | Prevent short selling |

**Sources:** [finrl/meta/paper_trading/alpaca.py:165-186](), [finrl/meta/paper_trading/alpaca.py:281-300]()

## Configuration and Setup

The paper trading system requires configuration of API credentials, trading parameters, and model specifications.

### Initialization Parameters

```mermaid
graph TB
    subgraph "Required Parameters"
        TICKER["ticker_list<br/>Asset Universe"]
        INTERVAL["time_interval<br/>Trading Frequency"]
        DRL_LIB["drl_lib<br/>Library Selection"]
        AGENT_TYPE["agent<br/>Algorithm Type"]
        MODEL_PATH["cwd<br/>Model Directory"]
    end
    
    subgraph "API Configuration"
        API_KEY["API_KEY<br/>Alpaca Authentication"]
        API_SECRET["API_SECRET<br/>Alpaca Secret"]
        API_BASE["API_BASE_URL<br/>Paper/Live URL"]
    end
    
    subgraph "Trading Parameters"
        TURB_THRESH["turbulence_thresh<br/>Risk Threshold"]
        MAX_STOCK["max_stock<br/>Position Limits"]
        TECH_INDICATORS["tech_indicator_list<br/>Technical Features"]
    end
    
    subgraph "Model Specifications"
        NET_DIM["net_dim<br/>Network Dimensions"]
        STATE_DIM["state_dim<br/>State Space Size"]
        ACTION_DIM["action_dim<br/>Action Space Size"]
    end
    
    INIT_CALL["PaperTradingAlpaca.__init__()"]
    
    TICKER --> INIT_CALL
    INTERVAL --> INIT_CALL
    DRL_LIB --> INIT_CALL
    AGENT_TYPE --> INIT_CALL
    MODEL_PATH --> INIT_CALL
    API_KEY --> INIT_CALL
    API_SECRET --> INIT_CALL
    API_BASE --> INIT_CALL
    TURB_THRESH --> INIT_CALL
    MAX_STOCK --> INIT_CALL
    TECH_INDICATORS --> INIT_CALL
    NET_DIM --> INIT_CALL
    STATE_DIM --> INIT_CALL
    ACTION_DIM --> INIT_CALL
```

**Sources:** [finrl/meta/paper_trading/alpaca.py:20-37]()

### Time Interval Configuration

The system supports multiple trading frequencies with automatic conversion to seconds:

| Time Interval | Seconds | Use Case |
|---------------|---------|----------|
| `"1s"` | 1 | High-frequency trading |
| `"5s"` | 5 | Ultra-short term |
| `"1Min"` | 60 | Short-term trading |
| `"5Min"` | 300 | Medium-term trading |
| `"15Min"` | 900 | Longer-term decisions |

**Sources:** [finrl/meta/paper_trading/alpaca.py:104-115]()

---

# Page: Applications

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

# Page: Stock Trading Applications

# Stock Trading Applications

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



This page documents the pre-built stock trading applications in FinRL that demonstrate various trading strategies and methodologies using deep reinforcement learning. These applications serve as concrete implementations of the train-test-trade pipeline, showcasing different approaches to automated stock trading.

For information about the underlying environments and agents used by these applications, see [Environment Layer](#3) and [Agent Layer](#4). For details about the training pipeline, see [Train-Test-Trade Pipeline](#5).

## Application Types Overview

FinRL provides four main types of stock trading applications, each implementing different trading strategies and methodologies:

| Application Type | File | Key Features | Use Case |
|------------------|------|-------------|----------|
| Basic Stock Trading | `stock_trading.py` | Single training period, multiple DRL algorithms | Standard backtesting scenarios |
| Rolling Window Trading | `stock_trading_rolling_window.py` | Continuous retraining, adaptive learning | Dynamic market conditions |
| Ensemble Trading | `ensemble_stock_trading.py` | Multiple algorithm combination, rebalancing | Risk diversification |
| Fundamental Analysis Trading | `fundamental_stock_trading.py` | Financial ratios integration, fundamental indicators | Value-based trading strategies |

Sources: [finrl/applications/stock_trading/stock_trading.py:1-331](), [finrl/applications/stock_trading/stock_trading_rolling_window.py:1-450](), [finrl/applications/stock_trading/ensemble_stock_trading.py:1-183](), [finrl/applications/stock_trading/fundamental_stock_trading.py:1-899]()

## Architecture Integration

### Stock Trading Applications in FinRL Framework

```mermaid
graph TB
    subgraph "Data Layer"
        YD["YahooDownloader"]
        FE["FeatureEngineer"] 
        DS["data_split"]
        TICKER["DOW_30_TICKER"]
    end
    
    subgraph "Environment Layer"
        STE["StockTradingEnv"]
        ENV_CONFIG["env_kwargs"]
    end
    
    subgraph "Agent Layer"
        DRLAGENT["DRLAgent"]
        ENSEMBLE["DRLEnsembleAgent"]
        A2C["A2C Model"]
        PPO["PPO Model"]
        DDPG["DDPG Model"]
        SAC["SAC Model"]
        TD3["TD3 Model"]
    end
    
    subgraph "Stock Trading Applications"
        BASIC["stock_trading()"]
        ROLLING["stock_trading_rolling_window()"]
        ENS["ensemble_agent.run_ensemble_strategy()"]
        FUND["fundamental_stock_trading.main()"]
    end
    
    subgraph "Results & Analysis"
        BACKTEST["backtest_stats()"]
        PLOT["plot_return()"]
        BASELINE["get_baseline()"]
    end
    
    YD --> FE
    FE --> DS
    TICKER --> YD
    DS --> STE
    ENV_CONFIG --> STE
    STE --> DRLAGENT
    STE --> ENSEMBLE
    DRLAGENT --> A2C
    DRLAGENT --> PPO
    DRLAGENT --> DDPG
    DRLAGENT --> SAC
    DRLAGENT --> TD3
    
    BASIC --> DRLAGENT
    ROLLING --> DRLAGENT
    ENS --> ENSEMBLE
    FUND --> STE
    
    BASIC --> BACKTEST
    ROLLING --> BACKTEST
    ENS --> BACKTEST
    FUND --> BACKTEST
    
    BACKTEST --> PLOT
    BASELINE --> PLOT
```

Sources: [finrl/applications/stock_trading/stock_trading.py:8-23](), [finrl/meta/env_stock_trading/env_stocktrading.py:17](), [finrl/agents/stablebaselines3/models.py:9]()

## Basic Stock Trading Application

The basic stock trading application implements a straightforward train-test-trade workflow using multiple DRL algorithms with a single training period.

### Core Workflow

```mermaid
graph LR
    subgraph "Data Preparation"
        START["train_start_date<br/>train_end_date<br/>trade_start_date<br/>trade_end_date"]
        FETCH["YahooDownloader.fetch_data()"]
        FEATURE["FeatureEngineer.preprocess_data()"]
        SPLIT["data_split()"]
    end
    
    subgraph "Environment Setup"
        ENV_KWARGS["env_kwargs<br/>{hmax: 100<br/>initial_amount: 1000000<br/>buy_cost_pct: 0.001<br/>sell_cost_pct: 0.001}"]
        TRAIN_ENV["StockTradingEnv(train_data)"]
        TRADE_ENV["StockTradingEnv(trade_data)"]
    end
    
    subgraph "Model Training"
        A2C_TRAIN["A2C Training<br/>50000 timesteps"]
        PPO_TRAIN["PPO Training<br/>50000 timesteps"] 
        DDPG_TRAIN["DDPG Training<br/>50000 timesteps"]
        SAC_TRAIN["SAC Training<br/>50000 timesteps"]
        TD3_TRAIN["TD3 Training<br/>50000 timesteps"]
    end
    
    subgraph "Trading & Results"
        PREDICT["DRLAgent.DRL_prediction()"]
        RESULTS["result_a2c, result_ppo, etc."]
        ACTIONS["actions_a2c, actions_ppo, etc."]
        ANALYSIS["backtest_stats()<br/>plot_return()"]
    end
    
    START --> FETCH
    FETCH --> FEATURE
    FEATURE --> SPLIT
    SPLIT --> ENV_KWARGS
    ENV_KWARGS --> TRAIN_ENV
    ENV_KWARGS --> TRADE_ENV
    
    TRAIN_ENV --> A2C_TRAIN
    TRAIN_ENV --> PPO_TRAIN
    TRAIN_ENV --> DDPG_TRAIN
    TRAIN_ENV --> SAC_TRAIN
    TRAIN_ENV --> TD3_TRAIN
    
    A2C_TRAIN --> PREDICT
    PPO_TRAIN --> PREDICT
    DDPG_TRAIN --> PREDICT
    SAC_TRAIN --> PREDICT
    TD3_TRAIN --> PREDICT
    
    TRADE_ENV --> PREDICT
    PREDICT --> RESULTS
    PREDICT --> ACTIONS
    RESULTS --> ANALYSIS
```

### Key Components

The `stock_trading()` function accepts multiple configuration parameters:

- **Date Parameters**: `train_start_date`, `train_end_date`, `trade_start_date`, `trade_end_date`
- **Algorithm Flags**: `if_using_a2c`, `if_using_ddpg`, `if_using_ppo`, `if_using_sac`, `if_using_td3`
- **Output Controls**: `if_store_actions`, `if_store_result`

The application uses predefined hyperparameters for each algorithm:

```python
PPO_PARAMS = {
    "n_steps": 2048,
    "ent_coef": 0.01,
    "learning_rate": 0.00025,
    "batch_size": 128,
}

SAC_PARAMS = {
    "batch_size": 128,
    "buffer_size": 100000,
    "learning_rate": 0.0001,
    "learning_starts": 100,
    "ent_coef": "auto_0.1",
}
```

Sources: [finrl/applications/stock_trading/stock_trading.py:28-40](), [finrl/applications/stock_trading/stock_trading.py:133-156](), [finrl/applications/stock_trading/stock_trading.py:149-167]()

## Rolling Window Stock Trading Application

The rolling window application implements continuous model retraining with overlapping time windows, enabling adaptation to changing market conditions.

### Rolling Window Mechanism

```mermaid
graph TB
    subgraph "Time Window Calculation"
        INIT_DATES["init_train_dates<br/>init_trade_dates"]
        CALC_WINDOWS["calc_train_trade_starts_ends_if_rolling()"]
        WINDOWS["train_starts[]<br/>train_ends[]<br/>trade_starts[]<br/>trade_ends[]"]
    end
    
    subgraph "Iterative Training Loop"
        LOOP_START["for i in range(len(train_starts))"]
        CALC_DATA["calc_train_trade_data()"]
        TRAIN_DATA["train_data[i]"]
        TRADE_DATA["trade_data[i]"]
    end
    
    subgraph "Dynamic Environment Update"
        UPDATE_AMOUNT["if len(result) >= 1:<br/>env_kwargs['initial_amount'] = result[algo].iloc[-1]"]
        NEW_ENV["StockTradingEnv(updated_env_kwargs)"]
        RETRAIN["agent.train_model()"]
    end
    
    subgraph "Accumulative Results"
        PREDICT_I["DRL_prediction(model, env)"]
        MERGE_ACTIONS["pd.concat([actions, actions_i])"]
        MERGE_RESULTS["pd.concat([result, result_i])"]
    end
    
    INIT_DATES --> CALC_WINDOWS
    CALC_WINDOWS --> WINDOWS
    WINDOWS --> LOOP_START
    LOOP_START --> CALC_DATA
    CALC_DATA --> TRAIN_DATA
    CALC_DATA --> TRADE_DATA
    
    TRAIN_DATA --> UPDATE_AMOUNT
    UPDATE_AMOUNT --> NEW_ENV
    NEW_ENV --> RETRAIN
    
    RETRAIN --> PREDICT_I
    TRADE_DATA --> PREDICT_I
    PREDICT_I --> MERGE_ACTIONS
    PREDICT_I --> MERGE_RESULTS
    
    MERGE_RESULTS --> LOOP_START
```

### Rolling Window Configuration

The rolling window system uses `rolling_window_length` to determine the size of each trading period:

- **Window Calculation**: `calc_train_trade_starts_ends_if_rolling()` splits the total period into overlapping windows
- **Dynamic Capital**: Each iteration uses the final portfolio value from the previous period as initial capital
- **Continuous Learning**: Models are retrained for each window using the most recent data

Sources: [finrl/applications/stock_trading/stock_trading_rolling_window.py:31-43](), [finrl/meta/data_processors/func.py:91-120](), [finrl/applications/stock_trading/stock_trading_rolling_window.py:143-157]()

## Ensemble Stock Trading Application

The ensemble application combines multiple DRL algorithms using the `DRLEnsembleAgent` to create a diversified trading strategy.

### Ensemble Architecture

```mermaid
graph TB
    subgraph "Ensemble Configuration"
        REBALANCE["rebalance_window = 63"]
        VALIDATION["validation_window = 63"] 
        PERIODS["train_period<br/>val_test_period"]
    end
    
    subgraph "Algorithm Configurations"
        A2C_KWARGS["A2C_model_kwargs<br/>{n_steps: 5<br/>ent_coef: 0.005<br/>learning_rate: 0.0007}"]
        PPO_KWARGS["PPO_model_kwargs<br/>{ent_coef: 0.01<br/>n_steps: 2048<br/>learning_rate: 0.00025}"]
        DDPG_KWARGS["DDPG_model_kwargs<br/>{buffer_size: 10000<br/>learning_rate: 0.0005<br/>batch_size: 64}"]
    end
    
    subgraph "Ensemble Agent"
        ENSEMBLE_AGENT["DRLEnsembleAgent()"]
        RUN_STRATEGY["run_ensemble_strategy()"]
        TIMESTEPS["timesteps_dict<br/>{a2c: 10000<br/>ppo: 10000<br/>ddpg: 10000}"]
    end
    
    subgraph "Results Processing"
        ACCOUNT_VALUES["account_value_trade_ensemble_*.csv"]
        SHARPE_CALC["Sharpe Ratio Calculation"]
        BACKTEST["backtest_stats()"]
    end
    
    REBALANCE --> ENSEMBLE_AGENT
    VALIDATION --> ENSEMBLE_AGENT
    PERIODS --> ENSEMBLE_AGENT
    
    A2C_KWARGS --> RUN_STRATEGY
    PPO_KWARGS --> RUN_STRATEGY
    DDPG_KWARGS --> RUN_STRATEGY
    TIMESTEPS --> RUN_STRATEGY
    
    ENSEMBLE_AGENT --> RUN_STRATEGY
    RUN_STRATEGY --> ACCOUNT_VALUES
    ACCOUNT_VALUES --> SHARPE_CALC
    ACCOUNT_VALUES --> BACKTEST
```

### Ensemble Strategy Details

The ensemble approach provides several advantages:

- **Risk Diversification**: Combines multiple algorithms to reduce single-model risk
- **Periodic Rebalancing**: Models are retrained every `rebalance_window` days (63 trading days)
- **Validation Period**: Each model is validated for `validation_window` days before trading
- **Performance Aggregation**: Results from all models are combined for final performance metrics

Sources: [finrl/applications/stock_trading/ensemble_stock_trading.py:91-101](), [finrl/applications/stock_trading/ensemble_stock_trading.py:103-119](), [finrl/agents/stablebaselines3/models.py:20]()

## Fundamental Analysis Stock Trading Application

The fundamental analysis application integrates financial ratios and fundamental indicators alongside technical analysis for enhanced trading decisions.

### Fundamental Data Integration

```mermaid
graph TB
    subgraph "Market Data"
        YAHOO["YahooDownloader<br/>OHLCV Data"]
        DATES["Date Range<br/>2009-2021"]
    end
    
    subgraph "Fundamental Data"
        FUND_URL["GitHub Raw CSV<br/>dow_30_fundamental_wrds.csv"]
        FUND_ITEMS["Financial Items<br/>[oiadpq, revtq, niq, atq, teqq...]"]
        RENAME["Column Renaming<br/>oiadpq -> op_inc_q<br/>revtq -> rev_q"]
    end
    
    subgraph "Financial Ratios Calculation"
        PROFITABILITY["Profitability Ratios<br/>OPM, NPM, ROA, ROE"]
        LIQUIDITY["Liquidity Ratios<br/>cur_ratio, quick_ratio, cash_ratio"]
        EFFICIENCY["Efficiency Ratios<br/>inv_turnover, acc_rec_turnover, acc_pay_turnover"]
        LEVERAGE["Leverage Ratios<br/>debt_ratio, debt_to_equity"]
        VALUATION["Valuation Ratios<br/>PE, PB, Div_yield"]
    end
    
    subgraph "Data Processing"
        MERGE["pd.merge(df, final_ratios)"]
        BACKFILL["processed_full.bfill()"]
        CLEAN["fillna(0), replace(inf, 0)"]
    end
    
    subgraph "Custom Environment"
        CUSTOM_ENV["Custom StockTradingEnv<br/>Extended State Space"]
        ENHANCED_STATE["state = [balance, prices, holdings, ratios...]"]
    end
    
    YAHOO --> MERGE
    FUND_URL --> FUND_ITEMS
    FUND_ITEMS --> RENAME
    RENAME --> PROFITABILITY
    RENAME --> LIQUIDITY  
    RENAME --> EFFICIENCY
    RENAME --> LEVERAGE
    
    PROFITABILITY --> MERGE
    LIQUIDITY --> MERGE
    EFFICIENCY --> MERGE
    LEVERAGE --> MERGE
    
    MERGE --> BACKFILL
    BACKFILL --> VALUATION
    VALUATION --> CLEAN
    CLEAN --> CUSTOM_ENV
    CUSTOM_ENV --> ENHANCED_STATE
```

### Financial Ratios Implementation

The fundamental analysis application calculates comprehensive financial ratios:

**Profitability Ratios**:
- Operating Margin (OPM): `sum(op_inc_q[i-3:i]) / sum(rev_q[i-3:i])`
- Net Profit Margin (NPM): `sum(net_inc_q[i-3:i]) / sum(rev_q[i-3:i])`
- Return on Assets (ROA): `sum(net_inc_q[i-3:i]) / tot_assets[i]`
- Return on Equity (ROE): `sum(net_inc_q[i-3:i]) / sh_equity[i]`

**Valuation Ratios**:
- Price-to-Earnings (PE): `close / EPS`
- Price-to-Book (PB): `close / BPS`
- Dividend Yield: `DPS / close`

Sources: [finrl/applications/stock_trading/fundamental_stock_trading.py:64-96](), [finrl/applications/stock_trading/fundamental_stock_trading.py:129-178](), [finrl/applications/stock_trading/fundamental_stock_trading.py:308-318]()

## Configuration and Customization

### Common Configuration Parameters

All stock trading applications share common configuration elements:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `initial_amount` | 1,000,000 | Starting portfolio value |
| `hmax` | 100 | Maximum shares per transaction |
| `buy_cost_pct` | 0.001 | Transaction cost for buying (0.1%) |
| `sell_cost_pct` | 0.001 | Transaction cost for selling (0.1%) |
| `reward_scaling` | 1e-4 | Reward scaling factor |
| `turbulence_threshold` | 70 | Risk management threshold |

### Technical Indicators

The applications use technical indicators defined in `INDICATORS` configuration:

```python
INDICATORS = [
    'macd', 'boll_ub', 'boll_lb', 'rsi_30', 'dx_30', 
    'close_30_sma', 'close_60_sma'
]
```

### Ticker Lists

Applications support various predefined ticker lists from `config_tickers.py`:

- `DOW_30_TICKER`: Dow Jones 30 constituents
- `SP_500_TICKER`: S&P 500 constituents  
- `NASDAQ_100_TICKER`: NASDAQ 100 constituents

Sources: [finrl/applications/stock_trading/stock_trading.py:88-100](), [finrl/config.py:11](), [finrl/config_tickers.py:7-38]()

## Performance Analysis and Results

### Results Storage and Analysis

```mermaid
graph LR
    subgraph "Trading Results"
        RESULTS["result_a2c, result_ppo<br/>result_ddpg, result_sac, result_td3"]
        ACTIONS["actions_a2c, actions_ppo<br/>actions_ddpg, actions_sac, actions_td3"]
    end
    
    subgraph "Baseline Comparison"
        DJI["get_baseline('^DJI')"]
        NORMALIZE["Normalize to initial_amount"]
    end
    
    subgraph "Performance Metrics"
        BACKTEST_STATS["backtest_stats()<br/>Sharpe Ratio<br/>Max Drawdown<br/>Annual Return"]
        PLOT_RETURN["plot_return()<br/>Cumulative Return Plot"]
    end
    
    subgraph "Output Files"
        CSV_RESULTS["result.csv"]
        CSV_ACTIONS["actions_*.csv"]
        PNG_PLOT["stock_trading.png"]
    end
    
    RESULTS --> BACKTEST_STATS
    ACTIONS --> CSV_ACTIONS
    DJI --> NORMALIZE
    NORMALIZE --> BACKTEST_STATS
    BACKTEST_STATS --> PLOT_RETURN
    RESULTS --> CSV_RESULTS
    PLOT_RETURN --> PNG_PLOT
```

### Performance Comparison

The applications automatically generate performance comparisons against market benchmarks:

- **Dow Jones Industrial Average (^DJI)**: Primary benchmark for DOW_30_TICKER
- **Sharpe Ratio**: Risk-adjusted return metric
- **Maximum Drawdown**: Largest portfolio decline
- **Annual Return**: Annualized portfolio growth

Each application saves detailed results including:
- Portfolio value progression over time
- Individual algorithm performance
- Trading actions (buy/sell decisions)
- Performance statistics and plots

Sources: [finrl/applications/stock_trading/stock_trading.py:240-302](), [finrl/plot.py:21-26](), [finrl/applications/stock_trading/stock_trading.py:282-285]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.66.32](1.66.32)
- [examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb](examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb)
- [examples/FinRL_PaperTrading_Demo.ipynb](examples/FinRL_PaperTrading_Demo.ipynb)
- [examples/Stock_NeurIPS2018_SB3.ipynb](examples/Stock_NeurIPS2018_SB3.ipynb)
- [finrl/applications/Stock_NeurIPS2018/README.md](finrl/applications/Stock_NeurIPS2018/README.md)
- [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_1_Data.ipynb](finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_1_Data.ipynb)
- [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_2_Train.ipynb](finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_2_Train.ipynb)
- [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_3_Backtest.ipynb](finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_3_Backtest.ipynb)
- [finrl/applications/imitation_learning/README.md](finrl/applications/imitation_learning/README.md)
- [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py](finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py)
- [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py](finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py)
- [finrl/meta/env_portfolio_allocation/env_portfolio.py](finrl/meta/env_portfolio_allocation/env_portfolio.py)
- [finrl/meta/env_stock_trading/env_nas100_wrds.py](finrl/meta/env_stock_trading/env_nas100_wrds.py)
- [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py](finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py)
- [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py](finrl/meta/env_stock_trading/env_stocktrading_stoploss.py)
- [finrl/meta/paper_trading/alpaca.py](finrl/meta/paper_trading/alpaca.py)

</details>



This document provides comprehensive coverage of the practical examples and tutorials available in FinRL, demonstrating how to implement deep reinforcement learning strategies for financial trading. The examples range from basic stock trading tutorials to advanced ensemble strategies and paper trading implementations.

For information about the core framework architecture, see [System Architecture](#1.1). For details about specific environment implementations, see [Environment Layer](#3). For agent training procedures, see [Training Process](#5.1).

## Purpose and Scope

The FinRL examples and tutorials serve multiple purposes:

- **Educational**: Step-by-step tutorials demonstrating the complete train-test-trade pipeline
- **Practical**: Ready-to-use implementations for common trading scenarios
- **Research**: Advanced applications showcasing cutting-edge DRL techniques
- **Integration**: Real-world examples including paper trading and live market connections

## Tutorial Categories and Structure

### Core Tutorial Workflow

```mermaid
graph TB
    subgraph "Tutorial Pipeline"
        DATA["Data Acquisition<br/>YahooDownloader<br/>AlpacaProcessor"]
        PREP["Data Preprocessing<br/>FeatureEngineer<br/>Technical Indicators"]
        ENV["Environment Setup<br/>StockTradingEnv<br/>Portfolio/Crypto Envs"]
        TRAIN["Agent Training<br/>DRLAgent<br/>SB3/ElegantRL/RLlib"]
        TEST["Backtesting<br/>DRL_prediction<br/>Performance Metrics"]
        DEPLOY["Deployment<br/>PaperTradingAlpaca<br/>Live Trading"]
    end
    
    subgraph "Example Notebooks"
        BASIC["Stock_NeurIPS2018_SB3.ipynb<br/>Basic Tutorial"]
        PAPER["FinRL_PaperTrading_Demo.ipynb<br/>Live Trading"]
        ENSEMBLE["FinRL_Ensemble_StockTrading<br/>Advanced Strategies"]
    end
    
    DATA --> PREP
    PREP --> ENV
    ENV --> TRAIN
    TRAIN --> TEST
    TEST --> DEPLOY
    
    BASIC --> DATA
    PAPER --> DEPLOY
    ENSEMBLE --> TRAIN
```

**Sources:** [examples/Stock_NeurIPS2018_SB3.ipynb:1-100](), [examples/FinRL_PaperTrading_Demo.ipynb:1-50](), [examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb:1-50]()

## Primary Tutorial Notebooks

### Stock NeurIPS2018 Tutorial Series

The flagship tutorial series demonstrates the complete workflow for stock trading using DRL, reproducing the methodology from the NeurIPS 2018 paper.

| Component | File | Purpose |
|-----------|------|---------|
| Data Processing | `Stock_NeurIPS2018_1_Data.ipynb` | Data acquisition and preprocessing |
| Model Training | `Stock_NeurIPS2018_2_Train.ipynb` | Environment setup and agent training |
| Backtesting | `Stock_NeurIPS2018_3_Backtest.ipynb` | Performance evaluation and comparison |

**Key Features:**
- Uses `YahooDownloader` for data acquisition
- Implements `FeatureEngineer` for technical indicators
- Demonstrates `StockTradingEnv` environment setup
- Shows `DRLAgent` training with multiple algorithms (A2C, PPO, DDPG, TD3, SAC)

```mermaid
graph LR
    subgraph "NeurIPS2018 Tutorial Flow"
        YD["YahooDownloader"]
        FE["FeatureEngineer"]
        STE["StockTradingEnv"]
        DRL["DRLAgent"]
        PRED["DRL_prediction"]
    end
    
    subgraph "Data Flow"
        OHLCV["OHLCV Data"]
        TECH["Technical Indicators"]
        STATE["Environment State"]
        ACTION["Trading Actions"]
        REWARD["Portfolio Returns"]
    end
    
    YD --> OHLCV
    OHLCV --> FE
    FE --> TECH
    TECH --> STE
    STE --> STATE
    STATE --> DRL
    DRL --> ACTION
    ACTION --> REWARD
    
    STE --> PRED
```

**Sources:** [finrl/applications/Stock_NeurIPS2018/README.md:1-28](), [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_2_Train.ipynb:1-150](), [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_3_Backtest.ipynb:1-200]()

### Stable Baselines 3 Integration Tutorial

The main tutorial showcases integration with Stable Baselines 3 library for multiple stock trading.

**Tutorial Structure:**
1. **Environment Setup** - Installing dependencies and importing FinRL components
2. **Data Processing** - Using `YahooFinanceProcessor.scrap_data()` for data acquisition
3. **Feature Engineering** - Technical indicators using `INDICATORS` configuration
4. **Environment Creation** - `StockTradingEnv` with customizable parameters
5. **Agent Training** - DRL training with various algorithms
6. **Backtesting** - Performance evaluation and visualization

```mermaid
graph TB
    subgraph "SB3 Tutorial Components"
        YFP["YahooFinanceProcessor"]
        FE["FeatureEngineer"]
        DS["data_split"]
        STE["StockTradingEnv"]
        DRLA["DRLAgent"]
        SB3["Stable Baselines 3"]
    end
    
    subgraph "Configuration"
        TICKERS["DOW_30_TICKER"]
        INDICATORS["INDICATORS"]
        DATES["TRAIN_START_DATE<br/>TRAIN_END_DATE<br/>TRADE_START_DATE"]
    end
    
    TICKERS --> YFP
    YFP --> FE
    INDICATORS --> FE
    FE --> DS
    DATES --> DS
    DS --> STE
    STE --> DRLA
    DRLA --> SB3
```

**Sources:** [examples/Stock_NeurIPS2018_SB3.ipynb:18-100](), [examples/Stock_NeurIPS2018_SB3.ipynb:523-577](), [examples/Stock_NeurIPS2018_SB3.ipynb:634-677]()

### Paper Trading Integration

The paper trading tutorial demonstrates real-world deployment using Alpaca's paper trading API.

**Key Components:**
- `PaperTradingAlpaca` class for live trading integration
- `AlpacaProcessor` for real-time data processing
- `AgentPPO` implementation for trading decisions
- Real-time market data handling and order execution

```mermaid
graph TB
    subgraph "Paper Trading Architecture"
        API["Alpaca API<br/>API_KEY, API_SECRET"]
        PTA["PaperTradingAlpaca"]
        AP["AlpacaProcessor"]
        APPO["AgentPPO"]
        ENV["StockEnvEmpty"]
    end
    
    subgraph "Trading Operations"
        DATA["fetch_latest_data"]
        STATE["get_state"]
        ACTION["compute_action"]
        ORDER["submitOrder"]
    end
    
    API --> PTA
    PTA --> AP
    PTA --> APPO
    AP --> DATA
    DATA --> STATE
    STATE --> ACTION
    ACTION --> ORDER
    
    ENV --> APPO
```

**Sources:** [examples/FinRL_PaperTrading_Demo.ipynb:63-66](), [finrl/meta/paper_trading/alpaca.py:19-100](), [finrl/meta/paper_trading/alpaca.py:302-346]()

## Environment-Specific Examples

### Cryptocurrency Trading

The cryptocurrency trading examples demonstrate DRL application to crypto markets using CCXT integration.

**Implementation Details:**
- `BitcoinEnv` for single cryptocurrency trading
- `CryptoEnv` for multiple cryptocurrency portfolios
- Real-time price feeds and technical indicators
- Transaction fee modeling and portfolio optimization

```mermaid
graph LR
    subgraph "Crypto Trading Environments"
        BE["BitcoinEnv"]
        CE["CryptoEnv"]
        CCXT["CCXT Integration"]
    end
    
    subgraph "Features"
        PRICE["price_array"]
        TECH["tech_array"]
        FEES["transaction_fee_percent"]
        NORM["action_normalizer"]
    end
    
    CCXT --> BE
    CCXT --> CE
    PRICE --> BE
    TECH --> BE
    FEES --> BE
    NORM --> CE
```

**Sources:** [finrl/meta/env_cryptocurrency_trading/env_btc_ccxt.py:6-50](), [finrl/meta/env_cryptocurrency_trading/env_multiple_crypto.py:6-48]()

### Portfolio Optimization

Portfolio allocation examples showcase modern portfolio theory integration with DRL.

**Key Features:**
- `StockPortfolioEnv` for portfolio weight optimization
- Covariance matrix integration for risk modeling
- Softmax normalization for portfolio weights
- Technical indicator integration for allocation decisions

```mermaid
graph TB
    subgraph "Portfolio Environment"
        SPE["StockPortfolioEnv"]
        COV["covariance_matrix"]
        WEIGHTS["portfolio_weights"]
        SOFT["softmax_normalization"]
    end
    
    subgraph "State Components"
        TECH["technical_indicators"]
        RETURNS["portfolio_returns"]
        ASSETS["asset_memory"]
    end
    
    COV --> SPE
    TECH --> SPE
    SPE --> WEIGHTS
    WEIGHTS --> SOFT
    SOFT --> RETURNS
    RETURNS --> ASSETS
```

**Sources:** [finrl/meta/env_portfolio_allocation/env_portfolio.py:15-125](), [finrl/meta/env_portfolio_allocation/env_portfolio.py:167-201]()

## Advanced Applications

### Ensemble Trading Strategies

The ensemble tutorial demonstrates advanced multi-agent strategies for improved performance.

**Ensemble Components:**
- Multiple DRL algorithms (PPO, A2C, DDPG)
- Model combination strategies
- Performance aggregation techniques
- Risk-adjusted returns optimization

### Specialized Trading Environments

| Environment | Purpose | Key Features |
|-------------|---------|--------------|
| `StockTradingEnvCashpenalty` | Cash management | Liquidity penalties, cash reserves |
| `StockTradingEnvStopLoss` | Risk management | Stop-loss mechanisms, profit/loss ratios |
| `StockEnvNAS100` | Large-scale trading | NAS100 constituents, turbulence handling |

```mermaid
graph TB
    subgraph "Specialized Environments"
        CASH["StockTradingEnvCashpenalty"]
        STOP["StockTradingEnvStopLoss"]
        NAS["StockEnvNAS100"]
    end
    
    subgraph "Risk Management Features"
        PENALTY["cash_penalty_proportion"]
        STOPLOSS["stoploss_penalty"]
        TURBULENCE["turbulence_threshold"]
    end
    
    CASH --> PENALTY
    STOP --> STOPLOSS
    NAS --> TURBULENCE
```

**Sources:** [finrl/meta/env_stock_trading/env_stocktrading_cashpenalty.py:19-101](), [finrl/meta/env_stock_trading/env_stocktrading_stoploss.py:19-109](), [finrl/meta/env_stock_trading/env_nas100_wrds.py:14-92]()

### Imitation Learning Framework

The imitation learning application provides a multi-stage approach for learning from expert traders.

**Framework Structure:**
1. **Stock Selection** - Identify stocks favored by retail investors
2. **Weight Initialization** - Construct action space from MVO and retail preferences  
3. **Imitation Sandbox** - Progressive model complexity testing

```mermaid
graph LR
    subgraph "Imitation Learning Pipeline"
        SELECTION["Stock Selection<br/>Retail Investor Analysis"]
        WEIGHTS["Weight Initialization<br/>MVO + Retail Preferences"]
        SANDBOX["Imitation Sandbox<br/>Regression Models"]
    end
    
    subgraph "Model Progression"
        LINEAR["Linear Models"]
        TREES["Tree Models"]
        NEURAL["Neural Networks"]
    end
    
    SELECTION --> WEIGHTS
    WEIGHTS --> SANDBOX
    SANDBOX --> LINEAR
    LINEAR --> TREES
    TREES --> NEURAL
```

**Sources:** [finrl/applications/imitation_learning/README.md:1-24]()

## Getting Started Guide

### Installation and Setup

```python
# Install FinRL and dependencies
!pip install swig wrds pyportfolioopt
!pip install git+https://github.com/AI4Finance-Foundation/FinRL.git
```

### Basic Usage Pattern

```python
# Import core components
from finrl.meta.preprocessor.yahoodownloader import YahooDownloader
from finrl.meta.env_stock_trading.env_stocktrading import StockTradingEnv
from finrl.agents.stablebaselines3.models import DRLAgent
from finrl.config import INDICATORS

# Data acquisition and preprocessing
df = YahooDownloader(start_date, end_date, ticker_list).fetch_data()
processed_df = FeatureEngineer(tech_indicator_list=INDICATORS).preprocess_data(df)

# Environment setup and training
env = StockTradingEnv(df=train_data, **env_kwargs)
agent = DRLAgent(env=env)
model = agent.get_model(model_name="ppo")
trained_model = agent.train_model(model, total_timesteps=100000)

# Backtesting
trade_env = StockTradingEnv(df=trade_data, **env_kwargs)
results = DRLAgent.DRL_prediction(model=trained_model, environment=trade_env)
```

**Sources:** [examples/Stock_NeurIPS2018_SB3.ipynb:296-318](), [examples/Stock_NeurIPS2018_SB3.ipynb:523-577](), [finrl/applications/Stock_NeurIPS2018/Stock_NeurIPS2018_2_Train.ipynb:67-78]()

---

# Page: Installation and Setup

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/start/installation.rst](docs/source/start/installation.rst)

</details>



This document provides comprehensive installation instructions for FinRL across different operating systems and environments. It covers the step-by-step process for setting up FinRL, including prerequisite dependencies, platform-specific configurations, and verification procedures.

For information about dependency management and Poetry configuration, see [Dependencies and Package Management](#7.2). For development environment setup, see [Development Environment Setup](#9.1).

## Installation Overview

FinRL requires a specific set of dependencies and follows a standardized installation workflow across platforms. The installation process involves setting up Python environment management, system dependencies, and the FinRL package itself.

```mermaid
graph TD
    START["Start Installation"]
    CHECK_OS["Determine Operating System"]
    
    subgraph "Platform Setup"
        ANACONDA["Install Anaconda/Miniconda"]
        SYS_DEPS["Install System Dependencies"]
        PYTHON_ENV["Setup Python Environment"]
    end
    
    subgraph "FinRL Installation"
        CLONE["Clone FinRL Repository"]
        PIP_INSTALL["pip install git+https://github.com/AI4Finance-Foundation/FinRL.git"]
        OPT_DEPS["Install Optional Dependencies"]
    end
    
    subgraph "Verification"
        TEST_IMPORT["Test FinRL Import"]
        RUN_TUTORIAL["Run Tutorial Notebooks"]
        JUPYTER["Launch Jupyter Notebook"]
    end
    
    START --> CHECK_OS
    CHECK_OS --> ANACONDA
    ANACONDA --> SYS_DEPS
    SYS_DEPS --> PYTHON_ENV
    PYTHON_ENV --> CLONE
    CLONE --> PIP_INSTALL
    PIP_INSTALL --> OPT_DEPS
    OPT_DEPS --> TEST_IMPORT
    TEST_IMPORT --> RUN_TUTORIAL
    RUN_TUTORIAL --> JUPYTER
```

Sources: [docs/source/start/installation.rst:1-236]()

## Platform-Specific Installation

### macOS Installation

The macOS installation process requires Homebrew for system package management and Anaconda for Python environment management.

| Step | Component | Command | Purpose |
|------|-----------|---------|---------|
| 1 | Anaconda | Download from anaconda.com | Python environment management |
| 2 | Homebrew | `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` | System package manager |
| 3 | OpenAI Dependencies | `brew install cmake openmpi` | Required for RL libraries |
| 4 | FinRL | `pip install git+https://github.com/AI4Finance-Foundation/FinRL.git` | Main package installation |
| 5 | Box2D (Optional) | `brew install swig && pip install box2d-py` | Physics simulation dependency |

**Python Path Verification:**
After Anaconda installation, verify the Python interpreter path:
```bash
which python
# Expected output: /Users/your_user_name/opt/anaconda3/bin/python
```

Sources: [docs/source/start/installation.rst:7-94]()

### Ubuntu/Linux Installation

Ubuntu installation follows a similar pattern but uses `apt-get` for system dependencies.

```bash
# Step 1: Install system dependencies
sudo apt-get update && sudo apt-get install cmake libopenmpi-dev python3-dev zlib1g-dev libgl1-mesa-glx swig

# Step 2: Install FinRL
pip install git+https://github.com/AI4Finance-Foundation/FinRL.git

# Step 3: Clone tutorials
git clone https://github.com/AI4Finance-Foundation/FinRL.git
```

Sources: [docs/source/start/installation.rst:96-140]()

### Windows 10 Installation

Windows installation has two approaches: native Windows installation and WSL (Windows Subsystem for Linux).

#### Native Windows Installation

```bash
# Step 1: Clone repository
git clone https://github.com/AI4Finance-Foundation/FinRL.git

# Step 2: Install from local source
cd FinRL
pip install .

# Step 3: Test installation
python Stock_NeurIPS2018.py
```

#### Windows WSL Installation

For WSL installation, follow the Ubuntu installation steps after setting up Ubuntu on Windows 10.

**Prerequisites:**
- Python version >= 3.7
- Remove zipline if previously installed: `pip remove zipline`
- VPN may be required for YahooFinance access in China

Sources: [docs/source/start/installation.rst:141-235]()

## Dependency Architecture

FinRL's dependency structure involves multiple layers of requirements, from system-level packages to Python-specific libraries.

```mermaid
graph TB
    subgraph "System Dependencies"
        CMAKE["cmake"]
        OPENMPI["openmpi/libopenmpi-dev"]
        SWIG["swig"]
        ZLIB["zlib1g-dev"]
        OPENGL["libgl1-mesa-glx"]
    end
    
    subgraph "Python Environment"
        ANACONDA["Anaconda/Miniconda"]
        PYTHON37["Python >= 3.7"]
        PIP["pip package manager"]
    end
    
    subgraph "Core FinRL Package"
        FINRL_REPO["git+https://github.com/AI4Finance-Foundation/FinRL.git"]
        FINRL_LOCAL["pip install . (local)"]
    end
    
    subgraph "Optional Dependencies"
        BOX2D["box2d-py"]
        BOX2D_KENGZ["box2d-kengz"]
        ZIPLINE["zipline (conflict - must remove)"]
    end
    
    subgraph "Tutorial Resources"
        FINRL_TUTORIALS["FinRL-Tutorials Repository"]
        JUPYTER["Jupyter Notebook"]
        STOCK_NEURIPS["Stock_NeurIPS2018.py"]
    end
    
    CMAKE --> FINRL_REPO
    OPENMPI --> FINRL_REPO
    SWIG --> BOX2D
    ANACONDA --> PYTHON37
    PYTHON37 --> PIP
    PIP --> FINRL_REPO
    PIP --> FINRL_LOCAL
    FINRL_REPO --> BOX2D
    FINRL_REPO --> FINRL_TUTORIALS
    FINRL_TUTORIALS --> JUPYTER
    FINRL_LOCAL --> STOCK_NEURIPS
    
    ZIPLINE -.->|"CONFLICT"| FINRL_REPO
```

Sources: [docs/source/start/installation.rst:43-78, 104-125, 155-172]()

## Installation Verification

After completing the installation process, verify that FinRL is properly installed and functional.

### Import Testing

Test basic FinRL functionality by importing core modules:
```python
import finrl
from finrl.config import config
from finrl.main import main
```

### Tutorial Execution

Clone and run the FinRL-Tutorials repository:
```bash
git clone https://github.com/AI4Finance-Foundation/FinRL-Tutorials.git
cd FinRL-Tutorials
jupyter notebook
```

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Box2D AttributeError | `AttributeError: module '_Box2D' has no attribute 'RAND_LIMIT_swigconstant'` | `pip install box2d box2d-kengz` |
| Zipline Conflicts | Package conflicts during installation | `pip remove zipline` before installing FinRL |
| YahooFinance Access | `No data found for this date range` | Use VPN if accessing from China |
| Python Path Issues | Wrong Python interpreter | Verify Anaconda installation and PATH configuration |

Sources: [docs/source/start/installation.rst:73-78, 147, 173-184]()

## Installation Modes

FinRL supports different installation approaches depending on use case:

| Installation Mode | Command | Use Case |
|-------------------|---------|-----------|
| Development (Git) | `pip install git+https://github.com/AI4Finance-Foundation/FinRL.git` | Latest development version |
| Local Development | `pip install .` | Local development from cloned repository |
| Tutorial Access | `git clone https://github.com/AI4Finance-Foundation/FinRL-Tutorials.git` | Learning and experimentation |

The development version installation is recommended as FinRL is actively maintained and updated frequently.

Sources: [docs/source/start/installation.rst:55-60, 116-121, 155-161, 214-219]()

---

# Page: Dependencies and Package Management

# Dependencies and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/.readthdocs.yaml](docs/.readthdocs.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [examples/Stock_NeurIPS2018_2_Train.ipynb](examples/Stock_NeurIPS2018_2_Train.ipynb)
- [examples/Stock_NeurIPS2018_3_Backtest.ipynb](examples/Stock_NeurIPS2018_3_Backtest.ipynb)
- [finrl/agents/elegantrl/models.py](finrl/agents/elegantrl/models.py)
- [finrl/meta/env_stock_trading/env_stock_papertrading.py](finrl/meta/env_stock_trading/env_stock_papertrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading.py](finrl/meta/env_stock_trading/env_stocktrading.py)
- [finrl/meta/env_stock_trading/env_stocktrading_np.py](finrl/meta/env_stock_trading/env_stocktrading_np.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the dependency management system used in the FinRL framework, including package requirements, installation methods, and version control mechanisms. It explains how FinRL manages its numerous dependencies across data processing, machine learning, trading APIs, and development tools.

For information about the actual installation process, see [Installation Guide](#7.1). For configuration settings after installation, see [Configuration Files](#8.2).

## Dependency Management Architecture

FinRL employs a dual dependency management approach, supporting both traditional pip-based installation and modern Poetry-based development workflows. This hybrid approach ensures compatibility across different deployment scenarios while providing robust dependency resolution for development.

### Dependency Management Flow

```mermaid
graph TB
    subgraph "Source Files"
        PYPROJECT["pyproject.toml<br/>Poetry Configuration"]
        REQUIREMENTS["requirements.txt<br/>Pip Requirements"]
        SETUP["setup.py<br/>Setuptools Configuration"]
    end
    
    subgraph "Lock Files"
        POETRY_LOCK["poetry.lock<br/>Pinned Versions"]
    end
    
    subgraph "Installation Methods"
        PIP_INSTALL["pip install<br/>Standard Installation"]
        POETRY_INSTALL["poetry install<br/>Development Installation"]
        SETUP_INSTALL["python setup.py install<br/>Direct Installation"]
    end
    
    subgraph "Package Managers"
        PIP["pip"]
        POETRY["poetry"]
        CONDA["conda"]
    end
    
    PYPROJECT --> POETRY_INSTALL
    REQUIREMENTS --> PIP_INSTALL
    SETUP --> SETUP_INSTALL
    POETRY_LOCK --> POETRY_INSTALL
    
    PIP_INSTALL --> PIP
    POETRY_INSTALL --> POETRY
    SETUP_INSTALL --> PIP
    
    SETUP -.-> REQUIREMENTS
    PYPROJECT -.-> POETRY_LOCK
```

Sources: [pyproject.toml:1-59](), [requirements.txt:1-58](), [setup.py:1-52](), [poetry.lock:1-50]()

## Core Dependencies

FinRL's dependencies are organized into several functional categories, each serving specific aspects of the financial reinforcement learning pipeline.

### Dependency Categories

```mermaid
graph TB
    subgraph "Data Sources & APIs"
        YFINANCE["yfinance<br/>Yahoo Finance Data"]
        ALPACA_PY["alpaca-py<br/>Modern Alpaca API"]
        ALPACA_API["alpaca_trade_api<br/>Legacy Alpaca API"]
        CCXT["ccxt<br/>Cryptocurrency Exchanges"]
        WRDS["wrds<br/>Academic Financial Data"]
        JQDATA["jqdatasdk<br/>Chinese Market Data"]
    end
    
    subgraph "Deep Learning & RL"
        SB3["stable-baselines3[extra]<br/>RL Algorithms"]
        ELEGANTRL["elegantrl<br/>High-Performance RL"]
        RAY["ray[default,tune]<br/>Distributed Computing"]
        TORCH["torch<br/>Deep Learning Backend"]
    end
    
    subgraph "Data Processing"
        PANDAS["pandas>=1.1.5<br/>Data Manipulation"]
        NUMPY["numpy>=1.17.3<br/>Numerical Computing"]
        SKLEARN["scikit-learn>=0.21.0<br/>Machine Learning"]
        TALIB["TA-lib<br/>Technical Analysis"]
        STOCKSTATS["stockstats>=0.4.0<br/>Stock Statistics"]
        CALENDARS["pandas_market_calendars<br/>Trading Calendars"]
    end
    
    subgraph "Environment & Simulation"
        GYMNASIUM["gymnasium<br/>RL Environment Interface"]
        PYFOLIO["pyfolio-reloaded<br/>Portfolio Analysis"]
        SCIPY["scipy<br/>Scientific Computing"]
    end
    
    subgraph "Visualization & Documentation"
        MATPLOTLIB["matplotlib<br/>Plotting"]
        SPHINX["sphinx<br/>Documentation"]
        SPHINX_THEME["sphinx_rtd_theme<br/>Documentation Theme"]
    end
    
    subgraph "Development Tools"
        PYTEST["pytest<br/>Testing Framework"]
        PRE_COMMIT["pre-commit<br/>Code Quality"]
        SELENIUM["selenium<br/>Web Automation"]
        WEBDRIVER["webdriver-manager<br/>Browser Drivers"]
    end
```

Sources: [requirements.txt:1-58](), [pyproject.toml:29-46]()

### Critical Dependencies with Version Constraints

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `python` | `>=3.7` | Minimum Python version |
| `numpy` | `>=1.17.3` | Core numerical operations |
| `pandas` | `>=1.1.5` | Data manipulation |
| `scikit-learn` | `>=0.21.0` | Machine learning utilities |
| `stable-baselines3` | `>=2.0.0a5[extra]` | RL algorithms |
| `setuptools` | `>=65.5.0` | Package building |
| `importlib-metadata` | `>=6.0,<=8.5.0` | Metadata access |
| `wheel` | `>=0.33.6` | Package distribution |

Sources: [pyproject.toml:30-46](), [requirements.txt:8-52](), [setup.py:50]()

## Installation Methods

FinRL supports multiple installation approaches to accommodate different user needs and deployment scenarios.

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Sources"
        GITHUB["GitHub Repository<br/>git+https://github.com/..."]
        PYPI["PyPI Package<br/>pip install finrl"]
        LOCAL["Local Development<br/>poetry install"]
    end
    
    subgraph "Installation Commands"
        PIP_GIT["pip install git+https://github.com/AI4Finance-Foundation/FinRL.git"]
        PIP_LOCAL["pip install -e ."]
        POETRY_DEV["poetry install"]
        SETUP_PY["python setup.py install"]
    end
    
    subgraph "Dependency Resolution"
        REQ_PARSING["Requirements Parsing<br/>setup.py:6-18"]
        VERSION_CHECK["Version Compatibility<br/>setup.py:50"]
        DEP_INSTALL["Dependency Installation"]
    end
    
    subgraph "Package Management"
        PIP_MANAGER["pip"]
        POETRY_MANAGER["poetry"]
        CONDA_MANAGER["conda"]
    end
    
    GITHUB --> PIP_GIT
    LOCAL --> PIP_LOCAL
    LOCAL --> POETRY_DEV
    LOCAL --> SETUP_PY
    
    PIP_GIT --> REQ_PARSING
    PIP_LOCAL --> REQ_PARSING
    SETUP_PY --> REQ_PARSING
    POETRY_DEV --> VERSION_CHECK
    
    REQ_PARSING --> DEP_INSTALL
    VERSION_CHECK --> DEP_INSTALL
    
    DEP_INSTALL --> PIP_MANAGER
    DEP_INSTALL --> POETRY_MANAGER
    DEP_INSTALL --> CONDA_MANAGER
```

Sources: [setup.py:6-18](), [pyproject.toml:29-46](), [examples/Stock_NeurIPS2018_2_Train.ipynb:34-35]()

### Setup.py Dependency Resolution

The `setup.py` file implements dynamic dependency loading from `requirements.txt`:

```python
# Read requirements.txt, ignore comments
try:
    REQUIRES = list()
    f = open("requirements.txt", "rb")
    for line in f.read().decode("utf-8").split("\n"):
        line = line.strip()
        if "#" in line:
            line = line[: line.find("#")].strip()
        if line:
            REQUIRES.append(line)
except FileNotFoundError:
    print("'requirements.txt' not found!")
    REQUIRES = list()
```

Sources: [setup.py:6-18]()

## Development Dependencies

Development dependencies are managed separately through Poetry's development groups and pre-commit hooks.

### Development Tools Configuration

```mermaid
graph LR
    subgraph "Code Quality"
        BLACK["black^24<br/>Code Formatting"]
        ISORT["isort^5<br/>Import Sorting"]
        FLAKE8["flake8<br/>Linting"]
        MYPY["mypy^1<br/>Type Checking"]
    end
    
    subgraph "Testing"
        PYTEST_DEV["pytest<br/>Testing Framework"]
        JUPYTER["jupyter^1<br/>Notebook Development"]
    end
    
    subgraph "Type Annotations"
        PANDAS_STUBS["pandas-stubs^2<br/>Pandas Type Stubs"]
    end
    
    subgraph "Pre-commit Hooks"
        PRE_COMMIT_CONFIG[".pre-commit-config.yaml"]
        HOOK_CHECK["check-docstring-first"]
        HOOK_YAML["check-yaml"]
        HOOK_TRAILING["trailing-whitespace"]
        HOOK_REORDER["reorder-python-imports"]
        HOOK_PYUPGRADE["pyupgrade"]
        HOOK_BLACK["black"]
        HOOK_FLAKE8["flake8"]
    end
    
    PRE_COMMIT_CONFIG --> HOOK_CHECK
    PRE_COMMIT_CONFIG --> HOOK_YAML
    PRE_COMMIT_CONFIG --> HOOK_TRAILING
    PRE_COMMIT_CONFIG --> HOOK_REORDER
    PRE_COMMIT_CONFIG --> HOOK_PYUPGRADE
    PRE_COMMIT_CONFIG --> HOOK_BLACK
    PRE_COMMIT_CONFIG --> HOOK_FLAKE8
```

Sources: [pyproject.toml:49-55](), [.pre-commit-config.yaml:1-31](), [requirements.txt:20]()

### Pre-commit Configuration

The pre-commit system ensures code quality through automated hooks:

- **Code formatting**: `black` with line length 127
- **Import organization**: `reorder-python-imports` with Python 3.7+ features
- **Code modernization**: `pyupgrade` for Python 3.7+ syntax
- **Linting**: `flake8` with specific ignore rules
- **File validation**: YAML syntax, trailing whitespace, docstring placement

Sources: [.pre-commit-config.yaml:4-31](), [setup.cfg:1-7]()

## Version Management and Lock Files

FinRL uses Poetry's lock file mechanism to ensure reproducible builds and dependency resolution.

### Lock File Management

```mermaid
graph TB
    subgraph "Version Sources"
        PYPROJECT_VER["pyproject.toml<br/>version = '0.3.8'"]
        SETUP_VER["setup.py<br/>version='0.3.8'"]
    end
    
    subgraph "Dependency Resolution"
        POETRY_RESOLVE["poetry lock<br/>Dependency Resolution"]
        VERSION_CONSTRAINTS["Version Constraints<br/>^, >=, <="]
    end
    
    subgraph "Lock File Contents"
        PACKAGE_HASHES["Package Hashes<br/>SHA256 Verification"]
        EXACT_VERSIONS["Exact Versions<br/>pinned.version.number"]
        DEP_TREE["Dependency Tree<br/>Transitive Dependencies"]
    end
    
    subgraph "Installation Verification"
        HASH_CHECK["Hash Verification"]
        VERSION_CHECK_LOCK["Version Compatibility"]
        DEP_CONFLICT["Conflict Resolution"]
    end
    
    PYPROJECT_VER --> POETRY_RESOLVE
    VERSION_CONSTRAINTS --> POETRY_RESOLVE
    
    POETRY_RESOLVE --> PACKAGE_HASHES
    POETRY_RESOLVE --> EXACT_VERSIONS
    POETRY_RESOLVE --> DEP_TREE
    
    PACKAGE_HASHES --> HASH_CHECK
    EXACT_VERSIONS --> VERSION_CHECK_LOCK
    DEP_TREE --> DEP_CONFLICT
```

Sources: [poetry.lock:1-50](), [pyproject.toml:3](), [setup.py:22]()

### Package Metadata and Classification

The project metadata defines compatibility and classification:

```python
python_requires=">=3.7"
classifiers=[
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.7",
    "Programming Language :: Python :: 3.8", 
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11", 
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: Implementation :: CPython",
    "Programming Language :: Python :: Implementation :: PyPy",
]
```

Sources: [setup.py:33-47](), [pyproject.toml:10-24]()

## Special Installation Considerations

### TA-Lib Installation

The `TA-lib` package requires special installation procedures due to its C dependencies:

```bash
# Install via conda (recommended)
conda install -c conda-forge ta-lib
```

This dependency is critical for technical analysis features in FinRL's data processing pipeline.

Sources: [requirements.txt:48]()

### ElegantRL Git Dependency

ElegantRL is installed directly from its GitHub repository to ensure the latest compatibility:

```toml
elegantrl = {git="https://github.com/AI4Finance-Foundation/ElegantRL.git#egg=elegantrl"}
```

This approach allows FinRL to use the most recent ElegantRL features and bug fixes.

Sources: [pyproject.toml:31]()

### Platform-Specific Dependencies

Some dependencies have platform-specific considerations:
- `swig` - Required for building certain C extensions
- `wheel` - Essential for binary package distribution
- Browser drivers via `webdriver-manager` for web scraping functionality

Sources: [requirements.txt:46](), [requirements.txt:52](), [pyproject.toml:44]()

---

# Page: Configuration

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

# Page: Main Entry Point

# Main Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/__main__.py](finrl/__main__.py)
- [finrl/config.py](finrl/config.py)
- [finrl/config_private.py](finrl/config_private.py)
- [finrl/main.py](finrl/main.py)

</details>



This document covers the main entry point for the FinRL framework, specifically the command-line interface and mode dispatch system that orchestrates the train-test-trade pipeline. The main entry point provides a unified interface for executing different operational modes of the framework.

For detailed information about the individual workflows (training, testing, trading), see the [Train-Test-Trade Pipeline](#5). For system configuration details, see [Configuration Files](#8.2).

## Overview

The FinRL framework provides a centralized entry point through the `main.py` module that serves as the primary interface for users to interact with the system. This entry point implements a mode-based dispatch system that routes execution to different operational workflows based on command-line arguments.

**Main Entry Point Architecture**

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["Command Line Interface<br/>python main.py --mode=X"]
        MODULE["Python Module<br/>python -m finrl"]
    end
    
    subgraph "Core Dispatch System"
        MAIN["main()<br/>finrl/main.py:51"]
        PARSER["build_parser()<br/>finrl/main.py:33"]
        DIRS["check_and_make_directories()<br/>finrl/main.py:45"]
    end
    
    subgraph "Mode Dispatch"
        TRAIN_MODE["Train Mode<br/>options.mode == 'train'"]
        TEST_MODE["Test Mode<br/>options.mode == 'test'"]
        TRADE_MODE["Trade Mode<br/>options.mode == 'trade'"]
    end
    
    subgraph "Workflow Modules"
        TRAIN_MODULE["finrl.train<br/>Training Pipeline"]
        TEST_MODULE["finrl.test<br/>Testing/Backtesting"]
        TRADE_MODULE["finrl.trade<br/>Live/Paper Trading"]
    end
    
    CLI --> MAIN
    MODULE --> MAIN
    MAIN --> PARSER
    MAIN --> DIRS
    PARSER --> TRAIN_MODE
    PARSER --> TEST_MODE
    PARSER --> TRADE_MODE
    
    TRAIN_MODE --> TRAIN_MODULE
    TEST_MODE --> TEST_MODULE
    TRADE_MODE --> TRADE_MODULE
```

Sources: [finrl/main.py:1-149](), [finrl/__main__.py:1-7]()

## Command-Line Interface

The main entry point accepts a single required parameter that determines the operational mode. The argument parser is implemented using Python's `ArgumentParser` class.

**Command-Line Arguments**

| Argument | Values | Default | Description |
|----------|--------|---------|-------------|
| `--mode` | `train`, `test`, `trade` | `train` | Operational mode for the framework |

**Usage Examples**

```bash
# Training mode (default)
python main.py --mode=train

# Testing/backtesting mode  
python main.py --mode=test

# Live/paper trading mode
python main.py --mode=trade

# Alternative module execution
python -m finrl
```

The argument parser is constructed in the `build_parser()` function, which creates an `ArgumentParser` instance with a single mode argument that accepts the three operational modes.

Sources: [finrl/main.py:33-42]()

## Directory Setup and Configuration

Before executing any operational mode, the main entry point ensures that required directories exist on the filesystem. This initialization process creates the necessary directory structure for data storage, model persistence, logging, and results.

**Directory Initialization Process**

```mermaid
graph LR
    subgraph "Configuration Constants"
        DATA_SAVE_DIR["DATA_SAVE_DIR<br/>'datasets'"]
        TRAINED_MODEL_DIR["TRAINED_MODEL_DIR<br/>'trained_models'"]
        TENSORBOARD_LOG_DIR["TENSORBOARD_LOG_DIR<br/>'tensorboard_log'"]
        RESULTS_DIR["RESULTS_DIR<br/>'results'"]
    end
    
    subgraph "Directory Creation"
        CHECK_DIRS["check_and_make_directories()<br/>finrl/main.py:45"]
        OS_MAKEDIRS["os.makedirs()<br/>Create if not exists"]
    end
    
    DATA_SAVE_DIR --> CHECK_DIRS
    TRAINED_MODEL_DIR --> CHECK_DIRS
    TENSORBOARD_LOG_DIR --> CHECK_DIRS
    RESULTS_DIR --> CHECK_DIRS
    
    CHECK_DIRS --> OS_MAKEDIRS
```

**Required Directories**

| Directory | Purpose | Source Configuration |
|-----------|---------|---------------------|
| `datasets` | Raw and processed data storage | `DATA_SAVE_DIR` |
| `trained_models` | Saved model checkpoints | `TRAINED_MODEL_DIR` |
| `tensorboard_log` | Training logs and metrics | `TENSORBOARD_LOG_DIR` |
| `results` | Backtesting and analysis results | `RESULTS_DIR` |

The directory creation logic iterates through the list of required directories and creates them if they don't exist using `os.makedirs()`.

Sources: [finrl/main.py:45-49](), [finrl/main.py:54-56](), [finrl/config.py:4-7]()

## Mode Dispatch System

The core functionality of the main entry point is implemented through a mode dispatch system that routes execution to appropriate workflow modules based on the selected operational mode. Each mode imports its respective module dynamically and calls it with predefined configuration parameters.

**Mode Dispatch Flow**

```mermaid
graph TD
    subgraph "Mode Detection"
        OPTIONS["options.mode<br/>Parsed from arguments"]
    end
    
    subgraph "Train Mode Dispatch"
        TRAIN_CHECK["options.mode == 'train'<br/>finrl/main.py:58"]
        TRAIN_IMPORT["from finrl import train<br/>finrl/main.py:59"]
        TRAIN_CALL["train()<br/>finrl/main.py:67-81"]
    end
    
    subgraph "Test Mode Dispatch"
        TEST_CHECK["options.mode == 'test'<br/>finrl/main.py:82"]
        TEST_IMPORT["from finrl import test<br/>finrl/main.py:83"]
        TEST_CALL["test()<br/>finrl/main.py:91-104"]
    end
    
    subgraph "Trade Mode Dispatch"
        TRADE_CHECK["options.mode == 'trade'<br/>finrl/main.py:105"]
        TRADE_IMPORT["from finrl import trade<br/>finrl/main.py:106"]
        TRADE_CALL["trade()<br/>finrl/main.py:116-137"]
    end
    
    OPTIONS --> TRAIN_CHECK
    OPTIONS --> TEST_CHECK
    OPTIONS --> TRADE_CHECK
    
    TRAIN_CHECK --> TRAIN_IMPORT
    TRAIN_IMPORT --> TRAIN_CALL
    
    TEST_CHECK --> TEST_IMPORT
    TEST_IMPORT --> TEST_CALL
    
    TRADE_CHECK --> TRADE_IMPORT
    TRADE_IMPORT --> TRADE_CALL
```

### Train Mode Configuration

When `--mode=train` is specified, the system configures and executes a training workflow using ElegantRL as the default DRL library with PPO algorithm.

**Default Training Parameters**

| Parameter | Value | Source |
|-----------|-------|--------|
| `start_date` | `TRAIN_START_DATE` | `config.py` |
| `end_date` | `TRAIN_END_DATE` | `config.py` |
| `ticker_list` | `DOW_30_TICKER` | `config_tickers.py` |
| `data_source` | `"yahoofinance"` | Hard-coded |
| `time_interval` | `"1D"` | Hard-coded |
| `drl_lib` | `"elegantrl"` | Hard-coded |
| `model_name` | `"ppo"` | Hard-coded |
| `env` | `StockTradingEnv` | Imported class |

### Test Mode Configuration

Test mode executes backtesting using the same configuration as training but with different date ranges for out-of-sample evaluation.

**Test Mode Specific Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `start_date` | `TEST_START_DATE` | Begin backtest period |
| `end_date` | `TEST_END_DATE` | End backtest period |
| `cwd` | `"./test_ppo"` | Model checkpoint directory |
| `net_dimension` | `512` | Neural network dimension |

### Trade Mode Configuration

Trade mode requires additional API credentials for live or paper trading integration with Alpaca.

**Trade Mode Requirements**

```mermaid
graph LR
    subgraph "API Credentials"
        CONFIG_PRIVATE["config_private.py<br/>finrl/main.py:109"]
        ALPACA_KEY["ALPACA_API_KEY<br/>Required credential"]
        ALPACA_SECRET["ALPACA_API_SECRET<br/>Required credential"]
    end
    
    subgraph "Trade Configuration"
        TRADE_PARAMS["Trade Parameters<br/>finrl/main.py:116-137"]
        STATE_DIM["state_dim<br/>Market observation space"]
        ACTION_DIM["action_dim<br/>Trading action space"]
    end
    
    CONFIG_PRIVATE --> ALPACA_KEY
    CONFIG_PRIVATE --> ALPACA_SECRET
    ALPACA_KEY --> TRADE_PARAMS
    ALPACA_SECRET --> TRADE_PARAMS
    TRADE_PARAMS --> STATE_DIM
    TRADE_PARAMS --> ACTION_DIM
```

**Trade Mode Specific Parameters**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `trade_mode` | `"paper_trading"` | Paper trading mode |
| `if_vix` | `True` | Include VIX turbulence indicator |
| `state_dim` | `len(DOW_30_TICKER) * (len(INDICATORS) + 3) + 3` | Observation space dimension |
| `action_dim` | `len(DOW_30_TICKER)` | Action space dimension |

Sources: [finrl/main.py:58-137](), [finrl/config.py:10-17](), [finrl/config.py:21-30](), [finrl/config.py:50-59]()

## Configuration Integration

The main entry point integrates with the configuration system by importing constants from `finrl.config` and `finrl.config_tickers`. This provides centralized configuration management across all operational modes.

**Configuration Dependencies**

```mermaid
graph TD
    subgraph "Configuration Files"
        CONFIG["finrl/config.py<br/>System configuration"]
        CONFIG_TICKERS["finrl/config_tickers.py<br/>Ticker lists"]
        CONFIG_PRIVATE["finrl/config_private.py<br/>API credentials"]
    end
    
    subgraph "Imported Constants"
        DATES["Date Constants<br/>TRAIN_START_DATE, etc."]
        PARAMS["Model Parameters<br/>ERL_PARAMS, INDICATORS"]
        DIRS["Directory Paths<br/>DATA_SAVE_DIR, etc."]
        TICKERS["Ticker Lists<br/>DOW_30_TICKER"]
        API["API Configuration<br/>ALPACA_API_BASE_URL"]
    end
    
    subgraph "Main Entry Point"
        MAIN_PY["finrl/main.py<br/>Uses all constants"]
    end
    
    CONFIG --> DATES
    CONFIG --> PARAMS
    CONFIG --> DIRS
    CONFIG --> API
    CONFIG_TICKERS --> TICKERS
    
    DATES --> MAIN_PY
    PARAMS --> MAIN_PY
    DIRS --> MAIN_PY
    TICKERS --> MAIN_PY
    API --> MAIN_PY
    CONFIG_PRIVATE --> MAIN_PY
```

The configuration integration allows for easy modification of system behavior through centralized configuration files without modifying the main entry point code.

Sources: [finrl/main.py:7-20](), [finrl/config.py:1-77](), [finrl/config_private.py:1-5]()

## Error Handling

The main entry point implements basic error handling for invalid modes and missing API credentials.

**Error Conditions**

| Error Type | Condition | Exception |
|------------|-----------|-----------|
| Invalid Mode | Mode not in `[train, test, trade]` | `ValueError: "Wrong mode."` |
| Missing Credentials | Trade mode without `config_private.py` | `FileNotFoundError` |

The trade mode specifically checks for the existence of API credentials and raises a descriptive error message if the private configuration file is not found.

Sources: [finrl/main.py:108-113](), [finrl/main.py:138-139]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrl/__main__.py](finrl/__main__.py)
- [finrl/config.py](finrl/config.py)
- [finrl/config_private.py](finrl/config_private.py)
- [finrl/main.py](finrl/main.py)

</details>



This document covers FinRL's configuration system, including the main configuration file, private configuration handling, and how configuration parameters are used throughout the system. 

For information about the main entry point that uses these configurations, see [Main Entry Point](#8.1). For details about installation and environment setup, see [Installation Guide](#7.1).

## Purpose and Scope

FinRL uses a centralized configuration system to manage system parameters, file paths, model hyperparameters, API credentials, and operational settings. The configuration system consists of two main files: a public configuration file with default settings and a private configuration file for sensitive credentials.

## Configuration File Structure

The FinRL configuration system is organized around two primary configuration files that work together to provide both public defaults and private credentials management.

```mermaid
graph TB
    subgraph "Configuration Files"
        CONFIG["finrl/config.py<br/>Main Configuration"]
        PRIVATE["finrl/config_private.py<br/>Private Credentials"]
        TICKERS["finrl/config_tickers.py<br/>Ticker Lists"]
    end
    
    subgraph "Configuration Categories"
        DIRS["Directory Paths<br/>DATA_SAVE_DIR, TRAINED_MODEL_DIR"]
        DATES["Date Ranges<br/>TRAIN_START_DATE, TEST_END_DATE"]
        INDICATORS_CONFIG["Technical Indicators<br/>INDICATORS list"]
        MODEL_PARAMS["Model Parameters<br/>PPO_PARAMS, SAC_PARAMS"]
        TIMEZONES["Time Zones<br/>TIME_ZONE_SHANGHAI, TIME_ZONE_USEASTERN"]
        API_CONFIG["API Configuration<br/>ALPACA_API_BASE_URL"]
    end
    
    subgraph "Main Entry Point"
        MAIN["finrl/main.py<br/>Imports and Uses Config"]
    end
    
    CONFIG --> DIRS
    CONFIG --> DATES
    CONFIG --> INDICATORS_CONFIG
    CONFIG --> MODEL_PARAMS
    CONFIG --> TIMEZONES
    CONFIG --> API_CONFIG
    
    PRIVATE --> API_CONFIG
    
    MAIN --> CONFIG
    MAIN --> PRIVATE
    MAIN --> TICKERS
```

**Configuration File Structure and Usage**

Sources: [finrl/config.py:1-77](), [finrl/config_private.py:1-5](), [finrl/main.py:7-20]()

## Main Configuration File (config.py)

The primary configuration file `finrl/config.py` contains all public system parameters organized into several categories:

### Directory Configuration

Directory paths for data storage, model persistence, and logging are defined as constants:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `DATA_SAVE_DIR` | "datasets" | Raw and processed data storage |
| `TRAINED_MODEL_DIR` | "trained_models" | Saved model checkpoints |
| `TENSORBOARD_LOG_DIR` | "tensorboard_log" | Training logs and metrics |
| `RESULTS_DIR` | "results" | Output results and analysis |

Sources: [finrl/config.py:4-7]()

### Date Range Configuration

Training, testing, and trading periods are configured with specific date ranges:

| Parameter | Default Value | Usage Mode |
|-----------|---------------|------------|
| `TRAIN_START_DATE` | "2014-01-06" | Training data start |
| `TRAIN_END_DATE` | "2020-07-31" | Training data end |
| `TEST_START_DATE` | "2020-08-01" | Backtesting start |
| `TEST_END_DATE` | "2021-10-01" | Backtesting end |
| `TRADE_START_DATE` | "2021-11-01" | Live trading start |
| `TRADE_END_DATE` | "2021-12-01" | Live trading end |

Sources: [finrl/config.py:9-17]()

### Technical Indicators Configuration

The `INDICATORS` list defines which technical indicators are computed during data preprocessing:

```python
INDICATORS = [
    "macd",
    "boll_ub", 
    "boll_lb",
    "rsi_30",
    "cci_30", 
    "dx_30",
    "close_30_sma",
    "close_60_sma",
]
```

Sources: [finrl/config.py:19-30]()

### Model Hyperparameters

Hyperparameter dictionaries are defined for each supported DRL algorithm:

| Algorithm | Key Parameters |
|-----------|----------------|
| `A2C_PARAMS` | n_steps, ent_coef, learning_rate |
| `PPO_PARAMS` | n_steps, ent_coef, learning_rate, batch_size |
| `DDPG_PARAMS` | batch_size, buffer_size, learning_rate |
| `TD3_PARAMS` | batch_size, buffer_size, learning_rate |
| `SAC_PARAMS` | batch_size, buffer_size, learning_rate, learning_starts, ent_coef |
| `ERL_PARAMS` | learning_rate, batch_size, gamma, seed, net_dimension |
| `RLlib_PARAMS` | lr, train_batch_size, gamma |

Sources: [finrl/config.py:33-61]()

### Time Zone Configuration

Multiple time zone constants support different market regions:

| Time Zone | Constant | Markets |
|-----------|----------|---------|
| Asia/Shanghai | `TIME_ZONE_SHANGHAI` | Hang Seng HSI, SSE, CSI |
| US/Eastern | `TIME_ZONE_USEASTERN` | Dow, Nasdaq, SP |
| Europe/Paris | `TIME_ZONE_PARIS` | CAC |
| Europe/Berlin | `TIME_ZONE_BERLIN` | DAX, TECDAX, MDAX, SDAX |
| Asia/Jakarta | `TIME_ZONE_JAKARTA` | LQ45 |

Sources: [finrl/config.py:63-70]()

### API Configuration

Default API endpoints and placeholder credentials:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `ALPACA_API_KEY` | "xxx" | Alpaca trading API key |
| `ALPACA_API_SECRET` | "xxx" | Alpaca trading API secret |
| `ALPACA_API_BASE_URL` | "https://paper-api.alpaca.markets" | Alpaca paper trading endpoint |
| `BINANCE_BASE_URL` | "https://data.binance.vision/" | Binance data API endpoint |

Sources: [finrl/config.py:72-77]()

## Private Configuration (config_private.py)

The `finrl/config_private.py` file contains sensitive credentials that should not be committed to version control:

```python
ALPACA_API_KEY = "xxx"
ALPACA_API_SECRET = "xxx"
```

This file overrides the placeholder values in the main config file with actual API credentials for live trading operations.

Sources: [finrl/config_private.py:1-5]()

## Configuration Usage Flow

The configuration system flows from the configuration files through the main entry point to the train-test-trade pipeline:

```mermaid
graph LR
    subgraph "Configuration Sources"
        CONFIG_PY["config.py<br/>Public Parameters"]
        CONFIG_PRIVATE["config_private.py<br/>API Credentials"]
        CONFIG_TICKERS["config_tickers.py<br/>DOW_30_TICKER"]
    end
    
    subgraph "Main Entry Point"
        MAIN_PY["main.py<br/>Imports Configuration"]
        PARSER["ArgumentParser<br/>mode selection"]
        CHECK_DIRS["check_and_make_directories()"]
    end
    
    subgraph "Operational Modes"
        TRAIN_MODE["Train Mode<br/>Uses TRAIN_START_DATE, ERL_PARAMS"]
        TEST_MODE["Test Mode<br/>Uses TEST_START_DATE, model params"]
        TRADE_MODE["Trade Mode<br/>Uses ALPACA_API_KEY, TRADE_START_DATE"]
    end
    
    CONFIG_PY --> MAIN_PY
    CONFIG_PRIVATE --> MAIN_PY
    CONFIG_TICKERS --> MAIN_PY
    
    MAIN_PY --> PARSER
    MAIN_PY --> CHECK_DIRS
    
    PARSER --> TRAIN_MODE
    PARSER --> TEST_MODE
    PARSER --> TRADE_MODE
    
    CHECK_DIRS --> TRAIN_MODE
    CHECK_DIRS --> TEST_MODE
    CHECK_DIRS --> TRADE_MODE
```

**Configuration Import and Usage in Main Entry Point**

Sources: [finrl/main.py:7-20](), [finrl/main.py:51-82](), [finrl/main.py:108-113]()

## Configuration Usage in Main Entry Point

The `finrl/main.py` file imports and uses configuration parameters extensively across all operational modes:

### Directory Management

The main entry point automatically creates required directories using configuration values:

```python
check_and_make_directories([
    DATA_SAVE_DIR, 
    TRAINED_MODEL_DIR, 
    TENSORBOARD_LOG_DIR, 
    RESULTS_DIR
])
```

Sources: [finrl/main.py:54-56]()

### Training Mode Configuration

Training mode uses configuration parameters for dates, model settings, and technical indicators:

- Date ranges: `TRAIN_START_DATE`, `TRAIN_END_DATE`
- Technical indicators: `INDICATORS`
- Model parameters: `ERL_PARAMS`
- Ticker list: `DOW_30_TICKER`

Sources: [finrl/main.py:68-81]()

### Testing Mode Configuration

Testing mode inherits training configuration but uses different date ranges:

- Date ranges: `TEST_START_DATE`, `TEST_END_DATE`
- Same model parameters and indicators as training

Sources: [finrl/main.py:92-104]()

### Trading Mode Configuration

Trading mode requires private API credentials and uses live trading dates:

- Date ranges: `TRADE_START_DATE`, `TRADE_END_DATE`
- API credentials: `ALPACA_API_KEY`, `ALPACA_API_SECRET` (from config_private.py)
- API endpoint: `ALPACA_API_BASE_URL`

The trading mode includes error handling for missing private credentials:

```python
try:
    from finrl.config_private import ALPACA_API_KEY, ALPACA_API_SECRET
except ImportError:
    raise FileNotFoundError(
        "Please set your own ALPACA_API_KEY and ALPACA_API_SECRET in config_private.py"
    )
```

Sources: [finrl/main.py:108-113](), [finrl/main.py:116-137]()

## Configuration Best Practices

### Private Credential Management

1. Never commit `config_private.py` to version control
2. Create `config_private.py` with actual API credentials before running trade mode
3. Use placeholder values ("xxx") in the main config file
4. The system provides clear error messages when private credentials are missing

### Configuration Customization

1. Modify date ranges in `config.py` for different data periods
2. Adjust model hyperparameters for different algorithms
3. Add or remove technical indicators from the `INDICATORS` list
4. Configure appropriate time zones for target markets

Sources: [finrl/config.py:1-77](), [finrl/config_private.py:1-5](), [finrl/main.py:108-113]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/bin/build_container.sh](docker/bin/build_container.sh)
- [docker/bin/start_notebook.sh](docker/bin/start_notebook.sh)
- [docker/bin/test.sh](docker/bin/test.sh)
- [docs/source/developer_guide/development_setup.rst](docs/source/developer_guide/development_setup.rst)

</details>



This document provides comprehensive guidance for developers contributing to the FinRL framework. It covers development environment setup, testing infrastructure, CI/CD workflows, and the contribution process from initial setup through pull request submission.

For installation instructions for end users, see [Installation and Setup](#7). For specific development environment setup details, see [Development Environment Setup](#9.1). For testing and CI/CD procedures, see [Testing and CI/CD](#9.2).

## Purpose and Scope

This guide is intended for developers who want to:
- Contribute code to the FinRL framework
- Set up a development environment for FinRL and related repositories  
- Understand the testing infrastructure and CI/CD pipelines
- Follow the branching strategy and contribution workflow
- Submit pull requests following project conventions
- Maintain code quality standards through automated testing

The guide covers development workflows for the core FinRL repository as well as related repositories including ElegantRL and FinRL-Meta, with emphasis on the containerized testing infrastructure and automated validation processes.

## Development Environment Setup

### Multi-Repository Development Structure

FinRL development involves working with multiple interconnected repositories that must be configured to work together seamlessly.

**Repository Dependencies and Setup Flow**
```mermaid
graph TD
    GitHub[GitHub Repositories]
    Local[Local Development Environment]
    
    subgraph "GitHub Forks"
        FinRLFork["FinRL Fork<br/>(your_username/FinRL)"]
        ElegantRLFork["ElegantRL Fork<br/>(your_username/ElegantRL)"]
        FinRLMetaFork["FinRL-Meta Fork<br/>(your_username/FinRL-Meta)"]
    end
    
    subgraph "Local Clone Structure"
        LocalDir["~/ai4finance/"]
        FinRLLocal["~/ai4finance/FinRL/"]
        ElegantRLLocal["~/ai4finance/ElegantRL/"]
        FinRLMetaLocal["~/ai4finance/FinRL-Meta/"]
    end
    
    subgraph "Development Tools"
        Conda["Conda Environment<br/>(ai4finance)"]
        PyCharm["PyCharm IDE<br/>with Sources Root Config"]
        Dependencies["pip install -r requirements.txt"]
    end
    
    GitHub --> FinRLFork
    GitHub --> ElegantRLFork
    GitHub --> FinRLMetaFork
    
    FinRLFork --> FinRLLocal
    ElegantRLFork --> ElegantRLLocal
    FinRLMetaFork --> FinRLMetaLocal
    
    LocalDir --> FinRLLocal
    LocalDir --> ElegantRLLocal
    LocalDir --> FinRLMetaLocal
    
    FinRLLocal --> Conda
    ElegantRLLocal --> Conda
    FinRLMetaLocal --> Conda
    
    Conda --> PyCharm
    Conda --> Dependencies
```

Sources: [docs/source/developer_guide/development_setup.rst:12-34]()

### Step-by-Step Environment Configuration

#### 1. Prerequisites Installation

| Software | Purpose | Version Requirements |
|----------|---------|---------------------|
| Anaconda | Python environment management | Latest stable |
| PyCharm | IDE for development | Community or Professional |
| Git | Version control | Latest stable |

#### 2. Repository Forking and Cloning

The development setup requires forking three repositories and cloning them into a unified directory structure:

```bash
mkdir ~/ai4finance
cd ~/ai4finance
git clone https://github.com/[your_github_username]/FinRL.git
git clone https://github.com/[your_github_username]/ElegantRL.git
git clone https://github.com/[your_github_username]/FinRL-Meta.git
```

Sources: [docs/source/developer_guide/development_setup.rst:28-34]()

#### 3. Conda Environment Creation

```bash
cd ~/ai4finance
conda create --name ai4finance python=3.8
conda activate ai4finance
cd FinRL
pip install -r requirements.txt
```

Sources: [docs/source/developer_guide/development_setup.rst:40-47]()

#### 4. PyCharm IDE Configuration

The IDE must be configured to recognize all three repositories as source roots for proper code navigation and debugging:

**PyCharm Sources Root Configuration**
```mermaid
graph LR
    PyCharm["PyCharm Project"]
    
    subgraph "Sources Root Directories"
        FinRLSrc["FinRL/<br/>Mark as Sources Root"]
        ElegantRLSrc["ElegantRL/<br/>Mark as Sources Root"]
        FinRLMetaSrc["FinRL-Meta/<br/>Mark as Sources Root"]
    end
    
    subgraph "Configuration Steps"
        Interpreter["Set Interpreter:<br/>ai4finance conda env"]
        Terminal["Terminal Access:<br/>ai4finance environment"]
        Dependencies["Install Missing:<br/>pip install packages"]
    end
    
    PyCharm --> FinRLSrc
    PyCharm --> ElegantRLSrc
    PyCharm --> FinRLMetaSrc
    
    PyCharm --> Interpreter
    PyCharm --> Terminal
    PyCharm --> Dependencies
```

Sources: [docs/source/developer_guide/development_setup.rst:55-71]()

## Repository Workflow and Branching Strategy

### Git Branch Structure

FinRL implements a multi-tier branching strategy designed to maintain code stability while enabling continuous development:

**Branch Hierarchy and Workflow**
```mermaid
graph TB
    subgraph "Branch Hierarchy"
        Master["master<br/>(Production Release)"]
        Staging["staging<br/>(Integration Branch)"]
        Feature["feature/branch_xxx<br/>(Development Branches)"]
    end
    
    subgraph "Developer Workflow"
        DevFork["Developer Fork"]
        LocalBranch["Local Feature Branch"]
        PR["Pull Request to staging"]
        Review["Code Review Process"]
        Merge["Merge to staging"]
    end
    
    subgraph "Release Process"
        Test["Testing on staging"]
        Validation["Validation Process"]
        Release["Release to master"]
        Schedule["2-4 Week Cycle"]
    end
    
    Feature --> Staging
    Staging --> Master
    
    DevFork --> LocalBranch
    LocalBranch --> PR
    PR --> Review
    Review --> Merge
    Merge --> Staging
    
    Staging --> Test
    Test --> Validation
    Validation --> Release
    Release --> Master
    Master --> Schedule
```

Sources: [docs/source/developer_guide/development_setup.rst:83-111]()

### Branch Creation and Development Process

#### Creating Development Branches

All development work must be performed on feature branches created from the `staging` branch:

```bash
cd ~/ai4finance/FinRL
git checkout staging
git pull origin staging
git checkout -b feature/branch_xxx
```

**Important**: Never create branches directly from `master` or push directly to `staging` or `master` branches.

Sources: [docs/source/developer_guide/development_setup.rst:75-86]()

#### Repository-Specific Commits

Each commit must be isolated to a single repository to maintain clean version control:

| Requirement | Description |
|-------------|-------------|
| Single Repository | Each commit covers only one repository (FinRL, ElegantRL, or FinRL-Meta) |
| Targeted Pushes | Use PyCharm's repository selection during push operations |
| Clean History | Avoid commits spanning multiple repositories |

Sources: [docs/source/developer_guide/development_setup.rst:92-98]()

## Code Contribution Process

### Pull Request Submission Workflow

**PR Submission and Review Process**
```mermaid
graph TD
    subgraph "Development Phase"
        LocalWork["Local Development<br/>feature/branch_xxx"]
        Commits["Create Commits<br/>(single repository only)"]
        Testing["Local Testing<br/>and Validation"]
    end
    
    subgraph "Submission Phase"
        Push["git push origin<br/>feature/branch_xxx"]
        CreatePR["Create Pull Request<br/>to staging branch"]
        PRTemplate["Follow PR Template<br/>and Guidelines"]
    end
    
    subgraph "Review Phase"
        CodeReview["Code Review<br/>by Maintainers"]
        Feedback["Address Feedback<br/>and Comments"]
        Approval["PR Approval<br/>and Merge"]
    end
    
    subgraph "Integration Phase"
        StagingMerge["Merge to staging"]
        ContinuousTest["Continuous Testing<br/>on staging"]
        MasterMerge["Manager Merge<br/>staging to master"]
    end
    
    LocalWork --> Commits
    Commits --> Testing
    Testing --> Push
    Push --> CreatePR
    CreatePR --> PRTemplate
    
    PRTemplate --> CodeReview
    CodeReview --> Feedback
    Feedback --> Approval
    Approval --> StagingMerge
    
    StagingMerge --> ContinuousTest
    ContinuousTest --> MasterMerge
```

Sources: [docs/source/developer_guide/development_setup.rst:89-111]()

### Pull Request Requirements

#### Target Branch Selection

| Action | Target Branch | Rationale |
|--------|---------------|-----------|
| Feature PRs | `staging` | Integration testing and validation |
| Bug Fixes | `staging` | Consistent review process |
| Documentation | `staging` | Maintain documentation currency |
| **Never** | `master` | Reserved for stable releases |

#### PR Submission Checklist

- [ ] Branch created from latest `staging`
- [ ] Commits isolated to single repository
- [ ] Local testing completed
- [ ] Code follows project standards
- [ ] Documentation updated if necessary
- [ ] PR targets `staging` branch

Sources: [docs/source/developer_guide/development_setup.rst:103-106]()

## Release Management

### Staging to Master Workflow

The promotion from `staging` to `master` follows a controlled release process managed by repository maintainers:

**Release Cycle and Validation**
```mermaid
graph LR
    subgraph "Staging Validation"
        StagingTest["Comprehensive Testing<br/>on staging branch"]
        StabilityCheck["Stability Verification<br/>over time"]
        FeatureValidation["Feature Validation<br/>and Integration Tests"]
    end
    
    subgraph "Release Preparation"
        LocalValidation["Manager Downloads<br/>master branch locally"]
        MergePrep["Prepare Merge<br/>staging to master"]
        RiskAssessment["Risk Assessment<br/>and Validation"]
    end
    
    subgraph "Release Execution"
        MasterMerge["Merge staging<br/>to master"]
        TagRelease["Tag Release<br/>Version"]
        Documentation["Update Release<br/>Documentation"]
    end
    
    StagingTest --> StabilityCheck
    StabilityCheck --> FeatureValidation
    FeatureValidation --> LocalValidation
    
    LocalValidation --> MergePrep
    MergePrep --> RiskAssessment
    RiskAssessment --> MasterMerge
    
    MasterMerge --> TagRelease
    TagRelease --> Documentation
```

### Release Schedule

| Phase | Duration | Responsibility |
|-------|----------|----------------|
| Development | Continuous | Contributors |
| Staging Integration | Ongoing | Automated + Review |
| Stability Testing | 2-4 weeks | Maintainers |
| Master Release | Scheduled | Repository Managers |

Sources: [docs/source/developer_guide/development_setup.rst:108-111]()

## Development Best Practices

### Code Organization Standards

When working with the FinRL codebase, developers should follow established patterns for code organization and component integration.

### Testing Requirements

Before submitting pull requests, ensure:

1. **Local Testing**: All modified code runs without errors in your local environment
2. **Integration Testing**: Changes work correctly with existing components
3. **Dependency Verification**: All required packages are properly specified
4. **Documentation Updates**: Code changes are reflected in documentation

### IDE Configuration Standards

| Configuration | Requirement | Purpose |
|---------------|-------------|---------|
| Python Interpreter | `ai4finance` conda environment | Consistent dependency management |
| Sources Root | All three repositories marked | Proper code navigation and imports |
| Terminal Environment | `ai4finance` active | Consistent command execution |
| Package Installation | Complete requirements.txt | All dependencies available |

Sources: [docs/source/developer_guide/development_setup.rst:55-71]()

This development guide ensures consistent, high-quality contributions to the FinRL framework while maintaining the stability and reliability of the codebase through proper workflow management and testing procedures.

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer_guide/development_setup.rst](docs/source/developer_guide/development_setup.rst)

</details>



## Purpose and Scope

This document provides comprehensive instructions for setting up a development environment for contributing to FinRL and its related repositories. It covers the multi-repository workflow involving FinRL, ElegantRL, and FinRL-Meta, along with the necessary tools and configurations for effective development using PyCharm, Conda, and Git.

For general installation instructions for end users, see [Installation Guide](#7.1). For testing and CI/CD procedures, see [Testing and CI/CD](#9.2).

## Development Workflow Overview

The FinRL development environment follows a multi-repository architecture where three main repositories work together to provide the complete financial reinforcement learning framework.

**Multi-Repository Development Workflow**
```mermaid
graph TB
    subgraph "Development Setup"
        DEV["Developer Machine"]
        PYCHARM["PyCharm IDE"]
        CONDA["Conda Environment<br/>ai4finance"]
    end
    
    subgraph "Forked Repositories"
        FINRL_FORK["github.com/[username]/FinRL<br/>Main Framework"]
        ELEGANT_FORK["github.com/[username]/ElegantRL<br/>DRL Library"]
        META_FORK["github.com/[username]/FinRL-Meta<br/>Metadata & Utils"]
    end
    
    subgraph "Local Development"
        LOCAL_DIR["~/ai4finance/"]
        FINRL_LOCAL["FinRL/<br/>Sources Root"]
        ELEGANT_LOCAL["ElegantRL/<br/>Sources Root"]
        META_LOCAL["FinRL-Meta/<br/>Sources Root"]
    end
    
    subgraph "Upstream Repositories"
        FINRL_UP["AI4Finance-Foundation/FinRL<br/>staging → master"]
        ELEGANT_UP["AI4Finance-Foundation/ElegantRL<br/>staging → master"]
        META_UP["AI4Finance-Foundation/FinRL-Meta<br/>staging → master"]
    end
    
    DEV --> PYCHARM
    DEV --> CONDA
    
    FINRL_FORK --> FINRL_LOCAL
    ELEGANT_FORK --> ELEGANT_LOCAL
    META_FORK --> META_LOCAL
    
    FINRL_LOCAL --> LOCAL_DIR
    ELEGANT_LOCAL --> LOCAL_DIR
    META_LOCAL --> LOCAL_DIR
    
    PYCHARM --> LOCAL_DIR
    CONDA --> LOCAL_DIR
    
    FINRL_FORK --> FINRL_UP
    ELEGANT_FORK --> ELEGANT_UP
    META_FORK --> META_UP
```

Sources: [docs/source/developer_guide/development_setup.rst:7-23]()

## Software Prerequisites

The development environment requires specific software tools to support the multi-repository workflow and Python development.

| Software | Purpose | Edition Notes |
|----------|---------|---------------|
| **Anaconda** | Python environment management | Required for conda environments |
| **PyCharm** | Integrated Development Environment | Community Edition (free) or Professional Edition (Jupyter support) |
| **Git** | Version control | Required for multi-repository workflow |

### PyCharm Edition Considerations

- **Community Edition**: Free version with all essential features except Jupyter notebook support
- **Professional Edition**: Full-featured version with Jupyter notebook support
- **Workaround**: Copy notebook cells into `.py` files when using Community Edition

Sources: [docs/source/developer_guide/development_setup.rst:12-15]()

## Repository Setup

The FinRL ecosystem consists of three interconnected repositories that must be forked and cloned for development.

**Repository Architecture and Dependencies**
```mermaid
graph LR
    subgraph "AI4Finance-Foundation Repositories"
        FINRL_ORIG["FinRL<br/>Main Framework<br/>finrl/"]
        ELEGANT_ORIG["ElegantRL<br/>DRL Algorithms<br/>elegantrl/"]
        META_ORIG["FinRL-Meta<br/>Metadata Utils<br/>finrl_meta/"]
    end
    
    subgraph "Fork Process"
        FORK_STEP["GitHub Fork Action"]
    end
    
    subgraph "Your GitHub Account"
        FINRL_FORK["[username]/FinRL"]
        ELEGANT_FORK["[username]/ElegantRL"]
        META_FORK["[username]/FinRL-Meta"]
    end
    
    subgraph "Local Clone Structure"
        AI4FINANCE_DIR["~/ai4finance/"]
        FINRL_CLONE["FinRL/"]
        ELEGANT_CLONE["ElegantRL/"]
        META_CLONE["FinRL-Meta/"]
    end
    
    FINRL_ORIG --> FORK_STEP
    ELEGANT_ORIG --> FORK_STEP
    META_ORIG --> FORK_STEP
    
    FORK_STEP --> FINRL_FORK
    FORK_STEP --> ELEGANT_FORK
    FORK_STEP --> META_FORK
    
    FINRL_FORK --> FINRL_CLONE
    ELEGANT_FORK --> ELEGANT_CLONE
    META_FORK --> META_CLONE
    
    FINRL_CLONE --> AI4FINANCE_DIR
    ELEGANT_CLONE --> AI4FINANCE_DIR
    META_CLONE --> AI4FINANCE_DIR
```

### Fork Repositories

Fork the following repositories to your GitHub account:
- `https://github.com/AI4Finance-Foundation/FinRL`
- `https://github.com/AI4Finance-Foundation/ElegantRL`
- `https://github.com/AI4Finance-Foundation/FinRL-Meta`

### Clone Repositories Locally

```bash
mkdir ~/ai4finance
cd ~/ai4finance
git clone https://github.com/[your_github_username]/FinRL.git
git clone https://github.com/[your_github_username]/ElegantRL.git
git clone https://github.com/[your_github_username]/FinRL-Meta.git
```

Sources: [docs/source/developer_guide/development_setup.rst:17-34]()

## Environment Configuration

### Conda Environment Setup

Create and configure a dedicated conda environment for FinRL development:

```bash
cd ~/ai4finance
conda create --name ai4finance python=3.8
conda activate ai4finance

cd FinRL
pip install -r requirements.txt
```

### ElegantRL Dependencies

Install ElegantRL dependencies either through `requirements.txt` or by manually installing core packages from `ElegantRL/setup.py`:
- `gym`
- `matplotlib` 
- `numpy`
- `pybullet`
- `torch`
- `opencv-python`
- `box2d-py`

Sources: [docs/source/developer_guide/development_setup.rst:37-49]()

## PyCharm Project Configuration

### Project Setup

1. **Launch PyCharm**
2. **Open Project**: File > Open > [ai4finance project folder]
3. **Configure Interpreter**: Set interpreter to the `ai4finance` conda environment via the status bar

### Sources Root Configuration

Configure each repository as a Sources Root in PyCharm's project structure:

```
~/ai4finance/
├── FinRL/           → Mark as Sources Root
├── ElegantRL/       → Mark as Sources Root
└── FinRL-Meta/      → Mark as Sources Root
```

This configuration enables:
- Cross-repository imports
- Unified debugging across repositories
- Integrated development workflow

### Verification

Verify the setup by checking:
- Terminal shows `(ai4finance)` environment
- Python interpreter points to conda environment
- All three directories marked as Sources Root

Sources: [docs/source/developer_guide/development_setup.rst:52-71]()

## Development Workflow

### Branch Management Strategy

The FinRL repositories use a structured branching strategy:

| Branch | Purpose | Access |
|--------|---------|--------|
| `master` | Stable production code | Read-only for developers |
| `staging` | Development integration | Target for pull requests |
| `branch_xxx` | Feature development | Developer working branches |

### Creating Feature Branches

Always create feature branches from `staging`, not `master`:

```bash
cd ~/ai4finance/FinRL
git checkout staging
git checkout -b branch_xxx
```

Where `branch_xxx` follows your naming convention for the feature being developed.

### Development Rules

1. **Single Repository Commits**: Each commit should only affect one repository (FinRL, ElegantRL, or FinRL-Meta)
2. **Staging Target**: All pull requests target the `staging` branch, never `master`
3. **Feature Isolation**: Develop each feature in a separate branch

Sources: [docs/source/developer_guide/development_setup.rst:73-86]()

## Pull Request and Merge Process

### Creating Pull Requests

**Pull Request Workflow**
```mermaid
graph TB
    subgraph "Development Phase"
        FEATURE["Feature Branch<br/>branch_xxx"]
        COMMIT["Single-Repo Commits"]
        PUSH["Git Push to Fork"]
    end
    
    subgraph "Integration Phase"
        PR["Pull Request<br/>→ staging branch"]
        REVIEW["Code Review"]
        STAGING["staging branch"]
    end
    
    subgraph "Release Phase"
        TEST["Integration Testing<br/>2-4 weeks"]
        MASTER["master branch<br/>Stable Release"]
    end
    
    FEATURE --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW --> STAGING
    STAGING --> TEST
    TEST --> MASTER
```

### Repository Selection

When pushing through PyCharm:
1. PyCharm will prompt for repository selection
2. Choose the appropriate repository (FinRL, ElegantRL, or FinRL-Meta)
3. Ensure commits are repository-specific

### Merge Process

1. **Developer**: Submit PR to `staging` branch
2. **Maintainers**: Review and test integration
3. **Managers**: Merge `staging` to `master` every 2-4 weeks after stability verification

Sources: [docs/source/developer_guide/development_setup.rst:89-111]()

## Configuration Files and Dependencies

### Key Configuration Files

The development setup interacts with several configuration files:

| File | Repository | Purpose |
|------|------------|---------|
| `requirements.txt` | FinRL | Python dependencies |
| `setup.py` | ElegantRL | Package installation and dependencies |
| `.gitignore` | All repos | Version control exclusions |
| `pyproject.toml` | FinRL | Build system configuration |

### Environment Variables

Ensure proper environment activation:
- Conda environment: `ai4finance`
- Python version: 3.8
- PyCharm interpreter: Points to conda environment

### Missing Packages

After initial setup, you may encounter missing packages when running `.py` files. Install them as needed:

```bash
pip install [missing_package_name]
```

Sources: [docs/source/developer_guide/development_setup.rst:71-72]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/bin/build_container.sh](docker/bin/build_container.sh)
- [docker/bin/start_notebook.sh](docker/bin/start_notebook.sh)
- [docker/bin/test.sh](docker/bin/test.sh)

</details>



This document covers the automated testing infrastructure, continuous integration workflows, and containerization setup for the FinRL framework. It explains how the project maintains code quality through automated testing, uses Docker for consistent environments, and implements CI/CD pipelines for reliable deployments.

For information about development environment setup, see [Development Environment Setup](#9.1). For general configuration and entry points, see [Configuration](#8).

## Overview

FinRL implements a comprehensive testing and CI/CD infrastructure that includes:

- **GitHub Actions CI/CD pipeline** for automated testing
- **Docker containerization** for consistent development and testing environments  
- **pytest framework** for comprehensive test coverage
- **Scheduled testing** to catch environment drift and dependency issues

The infrastructure ensures code quality, enables reproducible builds, and provides consistent environments across development, testing, and deployment phases.

## GitHub Actions CI/CD Pipeline

The project uses GitHub Actions to automate testing through a scheduled workflow that runs daily to catch issues early and ensure continuous code quality.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        CRON[Scheduled Trigger<br/>"0 6 * * *"]
        CHECKOUT[Checkout Code<br/>"actions/checkout@v2"]
        BUILD[Build Container<br/>"docker/bin/build_container.sh"]
        TEST[Run Tests<br/>"docker/bin/test.sh"]
    end
    
    subgraph "Docker Environment"
        DOCKERFILE[Dockerfile<br/>"docker/Dockerfile"]
        CONTAINER[FinRL Container<br/>"finrl:latest"]
        PYTEST[pytest Execution<br/>"python3 -m pytest . -v"]
    end
    
    subgraph "Test Execution"
        DISCOVER[Test Discovery]
        RUNNER[Test Runner]
        RESULTS[Test Results]
    end
    
    CRON --> CHECKOUT
    CHECKOUT --> BUILD
    BUILD --> DOCKERFILE
    DOCKERFILE --> CONTAINER
    BUILD --> TEST
    TEST --> CONTAINER
    CONTAINER --> PYTEST
    PYTEST --> DISCOVER
    DISCOVER --> RUNNER
    RUNNER --> RESULTS
```

The workflow is defined in [.github/workflows/test.yml:1-20]() and implements the following stages:

1. **Scheduled Trigger**: Runs daily at 6 AM UTC via cron schedule
2. **Code Checkout**: Uses `actions/checkout@v2` to fetch the latest code
3. **Container Build**: Executes the Docker build process
4. **Test Execution**: Runs comprehensive pytest suite in containerized environment

**Key Configuration:**
- **Schedule**: Daily execution prevents environment drift
- **Ubuntu Runner**: Uses `ubuntu-latest` for consistent Linux environment
- **Docker Integration**: Ensures tests run in production-like container

Sources: [.github/workflows/test.yml:1-20]()

## Docker Containerization

The project uses Docker to provide consistent, reproducible environments for development, testing, and deployment. The containerization strategy is built on the stable-baselines3-zoo base image.

### Container Architecture

```mermaid
graph TB
    subgraph "Base Image Layer"
        SB3[stablebaselines/rl-baselines3-zoo<br/>"Base DRL Environment"]
    end
    
    subgraph "FinRL Application Layer"
        WORKDIR["/src"<br/>"Working Directory"]
        REQUIREMENTS[requirements.txt<br/>"Python Dependencies"]
        JUPYTER[JupyterLab<br/>"Interactive Environment"]
        TINI[Tini Process Manager<br/>"v0.6.0"]
        FINRL_CODE[FinRL Codebase<br/>"COPY . ."]
    end
    
    subgraph "Runtime Configuration"
        ENTRYPOINT["/usr/bin/tini"<br/>"Process Manager"]
        CMD[jupyter lab<br/>"Default Command"]
        PORTS[Port 8888<br/>"Notebook Access"]
    end
    
    SB3 --> WORKDIR
    WORKDIR --> REQUIREMENTS
    REQUIREMENTS --> JUPYTER
    JUPYTER --> TINI
    TINI --> FINRL_CODE
    FINRL_CODE --> ENTRYPOINT
    ENTRYPOINT --> CMD
    CMD --> PORTS
```

**Container Components:**

- **Base Image**: `stablebaselines/rl-baselines3-zoo` provides DRL dependencies
- **Dependencies**: Installed via `requirements.txt` with force reinstall flag
- **JupyterLab**: Added for interactive development and testing
- **Tini**: Process manager prevents kernel crashes in Jupyter
- **Application Code**: Copied into container for isolated execution

**Key Features:**
- **Jupyter Integration**: Default command starts JupyterLab server
- **Security**: Disabled authentication for development convenience
- **Process Management**: Tini handles process reaping and signal forwarding

Sources: [docker/Dockerfile:1-22]()

## Docker Build and Execution Scripts

The project provides shell scripts to standardize Docker operations and simplify container management.

### Build and Test Pipeline

```mermaid
graph LR
    subgraph "Build Process"
        BUILD_SCRIPT[build_container.sh<br/>"docker build -f docker/Dockerfile -t finrl ."]
        DOCKERFILE_BUILD[Docker Build Process]
        FINRL_IMAGE[finrl:latest<br/>"Tagged Container"]
    end
    
    subgraph "Test Execution"
        TEST_SCRIPT[test.sh<br/>"docker run --rm finrl python3 -m pytest . -v"]
        PYTEST_RUN[pytest Execution]
        TEST_RESULTS[Test Output]
    end
    
    subgraph "Development Environment"
        NOTEBOOK_SCRIPT[start_notebook.sh<br/>"docker run -it --rm -p 8887:8888 finrl"]
        JUPYTER_SERVER[JupyterLab Server]
        DEV_ACCESS[Development Access<br/>"localhost:8887"]
    end
    
    BUILD_SCRIPT --> DOCKERFILE_BUILD
    DOCKERFILE_BUILD --> FINRL_IMAGE
    FINRL_IMAGE --> TEST_SCRIPT
    TEST_SCRIPT --> PYTEST_RUN
    PYTEST_RUN --> TEST_RESULTS
    
    FINRL_IMAGE --> NOTEBOOK_SCRIPT
    NOTEBOOK_SCRIPT --> JUPYTER_SERVER
    JUPYTER_SERVER --> DEV_ACCESS
```

**Script Functions:**

| Script | Purpose | Command | Options |
|--------|---------|---------|---------|
| `build_container.sh` | Build Docker image | `docker build -f docker/Dockerfile -t finrl .` | Tags image as `finrl` |
| `test.sh` | Run test suite | `docker run --rm finrl python3 -m pytest . -v` | Removes container after execution |
| `start_notebook.sh` | Start development environment | `docker run -it --rm -p 8887:8888 finrl` | Maps port 8887 to host |

**Container Execution Patterns:**
- **Ephemeral Containers**: `--rm` flag ensures cleanup after execution
- **Port Mapping**: Development containers expose JupyterLab on port 8887
- **Interactive Mode**: `-it` flags enable interactive terminal access

Sources: [docker/bin/build_container.sh:1-3](), [docker/bin/test.sh:1-3](), [docker/bin/start_notebook.sh:1-3]()

## Testing Framework

The project uses pytest as the primary testing framework, executed within Docker containers to ensure consistent test environments across different systems.

### Test Execution Architecture

```mermaid
graph TB
    subgraph "Test Discovery Phase"
        PYTEST[pytest Command<br/>"python3 -m pytest . -v"]
        DISCOVERY[Test Discovery<br/>"Scan for test_*.py files"]
        COLLECTION[Test Collection<br/>"Collect test functions"]
    end
    
    subgraph "Test Execution Phase"
        SETUP[Test Setup<br/>"Fixtures and initialization"]
        EXECUTION[Test Execution<br/>"Run individual tests"]
        TEARDOWN[Test Teardown<br/>"Cleanup resources"]
    end
    
    subgraph "Reporting Phase"
        VERBOSE[Verbose Output<br/>"-v flag"]
        RESULTS[Test Results<br/>"Pass/Fail status"]
        LOGS[Execution Logs<br/>"Detailed output"]
    end
    
    PYTEST --> DISCOVERY
    DISCOVERY --> COLLECTION
    COLLECTION --> SETUP
    SETUP --> EXECUTION
    EXECUTION --> TEARDOWN
    TEARDOWN --> VERBOSE
    VERBOSE --> RESULTS
    RESULTS --> LOGS
```

**Testing Configuration:**
- **Test Discovery**: Automatic discovery of `test_*.py` files throughout codebase
- **Verbose Mode**: `-v` flag provides detailed test execution output
- **Container Isolation**: Tests run in isolated Docker environment
- **Module Execution**: `python3 -m pytest` ensures proper module loading

**Test Environment Benefits:**
- **Reproducibility**: Docker ensures consistent test environment
- **Isolation**: Container prevents test pollution from host system
- **Dependency Management**: Container includes all required dependencies
- **CI/CD Integration**: Same environment used in automated and manual testing

Sources: [docker/bin/test.sh:1-3]()

## Local Development Integration

The testing and CI/CD infrastructure integrates with local development workflows through standardized scripts and development environment configuration.

### Development Environment Configuration

```mermaid
graph LR
    subgraph "VSCode Integration"
        VSCODE_CONFIG[.vscode/settings.json<br/>"makefile.extensionOutputFolder"]
        MAKEFILE_SUPPORT[Makefile Extension Support]
    end
    
    subgraph "Docker Development Workflow"
        LOCAL_BUILD[Local Container Build<br/>"bash docker/bin/build_container.sh"]
        LOCAL_TEST[Local Test Execution<br/>"bash docker/bin/test.sh"]
        LOCAL_DEV[Local Development<br/>"bash docker/bin/start_notebook.sh"]
    end
    
    subgraph "CI/CD Consistency"
        SAME_SCRIPTS[Same Scripts<br/>"Used in GitHub Actions"]
        CONSISTENT_ENV[Consistent Environment<br/>"Local matches CI"]
    end
    
    VSCODE_CONFIG --> MAKEFILE_SUPPORT
    LOCAL_BUILD --> LOCAL_TEST
    LOCAL_TEST --> LOCAL_DEV
    LOCAL_BUILD --> SAME_SCRIPTS
    LOCAL_TEST --> SAME_SCRIPTS
    SAME_SCRIPTS --> CONSISTENT_ENV
```

**Development Workflow:**

1. **Build**: Use `docker/bin/build_container.sh` to create local development image
2. **Test**: Run `docker/bin/test.sh` to execute test suite locally
3. **Develop**: Start `docker/bin/start_notebook.sh` for interactive development
4. **Consistency**: Same scripts used in CI/CD ensure environment parity

**IDE Integration:**
- **VSCode Configuration**: Supports makefile extensions and output folders
- **Container Development**: Docker provides consistent development environment
- **Port Forwarding**: Development containers accessible on `localhost:8887`

The local development setup ensures developers can reproduce CI/CD environments locally, reducing the feedback loop between development and automated testing.

Sources: [.vscode/settings.json:1-3](), [docker/bin/build_container.sh:1-3](), [docker/bin/test.sh:1-3](), [docker/bin/start_notebook.sh:1-3]()

---

# Page: Documentation Infrastructure

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document covers the documentation generation and build infrastructure for the FinRL framework. The documentation system is built using Sphinx and configured to automatically generate API documentation from source code, support multiple output formats, and provide a professional web-based interface for users and developers.

For information about development environment setup and contribution guidelines, see [Development Guide](#9). For installation and setup procedures, see [Installation and Setup](#7).

## Documentation Build System Overview

The FinRL documentation infrastructure is centered around Sphinx, a powerful documentation generator that creates comprehensive documentation from reStructuredText files and Python docstrings. The system automatically extracts API documentation from the codebase and combines it with manually written documentation to create a unified documentation website.

```mermaid
graph TB
    subgraph "Source Files"
        RST["RST Files<br/>docs/source/*.rst"]
        DOCSTRINGS["Python Docstrings<br/>finrl/**/*.py"]
        MARKDOWN["Markdown Files<br/>*.md"]
        STATIC["Static Assets<br/>docs/source/_static/"]
        TEMPLATES["Templates<br/>docs/source/_templates/"]
    end
    
    subgraph "Sphinx Build Process"
        CONF["conf.py<br/>Sphinx Configuration"]
        AUTODOC["sphinx.ext.autodoc<br/>API Documentation Extraction"]
        RECOMMONMARK["recommonmark<br/>Markdown Processing"]
        RTDTHEME["sphinx_rtd_theme<br/>Theme Engine"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation<br/>_build/html/"]
        LATEX["LaTeX Output<br/>_build/latex/"]
        EPUB["EPUB Output<br/>_build/epub/"]
        HTMLHELP["HTML Help<br/>_build/htmlhelp/"]
    end
    
    RST --> CONF
    DOCSTRINGS --> AUTODOC
    MARKDOWN --> RECOMMONMARK
    STATIC --> CONF
    TEMPLATES --> CONF
    
    CONF --> HTML
    AUTODOC --> HTML
    RECOMMONMARK --> HTML
    RTDTHEME --> HTML
    
    CONF --> LATEX
    CONF --> EPUB
    CONF --> HTMLHELP
```

Sources: [docs/source/conf.py:1-206]()

## Sphinx Configuration Architecture

The documentation system is configured through the main Sphinx configuration file, which defines project metadata, extensions, theme settings, and output configurations.

### Core Configuration Components

The Sphinx configuration is structured into several key sections:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| Project Information | Defines project metadata | `project`, `copyright`, `author`, `release` |
| Path Setup | Configures Python path for autodoc | `sys.path.insert()` calls |
| Extensions | Enables Sphinx features | `autodoc`, `viewcode`, `githubpages` |
| Theme Configuration | Sets appearance and layout | `sphinx_rtd_theme`, logo, theme options |
| Output Formats | Defines multiple output targets | HTML, LaTeX, EPUB, HTMLHelp |

```mermaid
graph LR
    subgraph "conf.py Structure"
        PATHS["Path Setup<br/>sys.path configuration"]
        PROJECT["Project Information<br/>project = 'FinRL'<br/>release = '0.3.1'"]
        EXTENSIONS["Extensions List<br/>sphinx.ext.autodoc<br/>sphinx.ext.viewcode<br/>recommonmark"]
        THEME["Theme Configuration<br/>html_theme = 'sphinx_rtd_theme'<br/>html_logo configuration"]
        AUTODOC["Autodoc Configuration<br/>autodoc_mock_imports"]
        OUTPUT["Output Configuration<br/>latex_documents<br/>epub_title<br/>htmlhelp_basename"]
    end
    
    PATHS --> PROJECT
    PROJECT --> EXTENSIONS
    EXTENSIONS --> AUTODOC
    AUTODOC --> THEME
    THEME --> OUTPUT
```

Sources: [docs/source/conf.py:19-21](), [docs/source/conf.py:25-32](), [docs/source/conf.py:44-52](), [docs/source/conf.py:100-106]()

### Extension Configuration

The documentation system uses several Sphinx extensions to provide advanced functionality:

**Core Sphinx Extensions:**
- `sphinx.ext.autodoc`: Automatically generates API documentation from docstrings
- `sphinx.ext.doctest`: Supports executable code examples in documentation  
- `sphinx.ext.viewcode`: Adds source code links to API documentation
- `sphinx.ext.githubpages`: Enables GitHub Pages deployment
- `sphinx.ext.autosectionlabel`: Automatic section labeling for cross-references

**Third-party Extensions:**
- `recommonmark`: Enables Markdown file support alongside reStructuredText

```mermaid
graph TD
    subgraph "Autodoc System"
        FINRL_SRC["FinRL Source Code<br/>finrl/**/*.py"]
        DOCSTRINGS["Python Docstrings<br/>Class & Function Documentation"]
        MOCK_IMPORTS["Mock Imports<br/>gym, matplotlib, numpy<br/>pybullet, torch, opencv-python"]
        API_DOCS["Generated API Documentation<br/>Automatic class/function pages"]
    end
    
    subgraph "Content Processing"
        RST_PARSER["reStructuredText Parser<br/>sphinx.parsers.rst"]
        MD_PARSER["Markdown Parser<br/>recommonmark"]
        VIEWCODE["Source Code Linking<br/>sphinx.ext.viewcode"]
        DOCTEST["Code Example Testing<br/>sphinx.ext.doctest"]
    end
    
    FINRL_SRC --> DOCSTRINGS
    DOCSTRINGS --> API_DOCS
    MOCK_IMPORTS --> API_DOCS
    
    API_DOCS --> RST_PARSER
    RST_PARSER --> VIEWCODE
    MD_PARSER --> RST_PARSER
    RST_PARSER --> DOCTEST
```

Sources: [docs/source/conf.py:44-52](), [docs/source/conf.py:54-61]()

## Theme and Presentation Configuration

The documentation uses the Read the Docs theme (`sphinx_rtd_theme`) to provide a professional, responsive interface optimized for technical documentation.

### Theme Settings

The theme configuration includes:

- **Logo Integration**: Custom FinRL logo displayed in the navigation bar
- **Version Display**: Version information is hidden to maintain clean appearance  
- **Responsive Design**: Mobile-friendly layout with collapsible navigation
- **Search Integration**: Built-in search functionality across all documentation

**Key Theme Configuration:**
```python
html_theme = "sphinx_rtd_theme"
html_logo = "./image/logo_transparent_background.png"
html_theme_options = {
    "logo_only": True,
    "display_version": False,
}
```

Sources: [docs/source/conf.py:100-106](), [docs/source/conf.py:118]()

## Output Format Configuration

The Sphinx build system is configured to generate documentation in multiple formats to serve different use cases:

### HTML Documentation
- **Primary Format**: Interactive web documentation with navigation, search, and cross-references
- **Static Files**: CSS, JavaScript, and image assets served from `_static` directory
- **Templates**: Custom HTML templates from `_templates` directory

### LaTeX and PDF Output  
- **Academic Format**: Professional typeset documentation suitable for printing
- **Configuration**: Paper size, font settings, and document class options
- **Output**: Generates both LaTeX source and compiled PDF documents

### EPUB Format
- **E-book Output**: Packaged documentation for e-reader devices
- **Metadata**: Dublin Core bibliographic information
- **Exclusions**: Search functionality excluded from EPUB output

### HTML Help Format
- **Windows Integration**: CHM files for Windows Help system
- **Base Name**: Configured as `FinRLdoc` for help file generation

```mermaid
graph LR
    subgraph "Build Targets"
        SPHINX_BUILD["sphinx-build command"]
        HTML_TARGET["HTML Output<br/>Interactive web docs<br/>_build/html/"]
        LATEX_TARGET["LaTeX Output<br/>Academic format<br/>_build/latex/FinRL.tex"]
        EPUB_TARGET["EPUB Output<br/>E-book format<br/>_build/epub/"]
        HELP_TARGET["HTML Help<br/>Windows CHM<br/>_build/htmlhelp/FinRLdoc"]
    end
    
    SPHINX_BUILD --> HTML_TARGET
    SPHINX_BUILD --> LATEX_TARGET  
    SPHINX_BUILD --> EPUB_TARGET
    SPHINX_BUILD --> HELP_TARGET
    
    HTML_TARGET -.-> "Web deployment"
    LATEX_TARGET -.-> "PDF generation"
    EPUB_TARGET -.-> "E-reader distribution"
    HELP_TARGET -.-> "Windows integration"
```

Sources: [docs/source/conf.py:134](), [docs/source/conf.py:157-159](), [docs/source/conf.py:174-184](), [docs/source/conf.py:190-202]()

## Documentation Standards and Best Practices

### File Organization
- **Source Directory**: All documentation source files located in `docs/source/`
- **Master Document**: Main table of contents defined in `index.rst`
- **Static Assets**: Images, CSS, and JavaScript files in `_static/` directory
- **Templates**: Custom HTML templates in `_templates/` directory

### Content Format Support
- **Primary Format**: reStructuredText (`.rst`) for structured documentation
- **Markdown Support**: Limited Markdown support through `recommonmark` extension
- **Code Documentation**: Automatic extraction from Python docstrings using `autodoc`

### Dependency Management
The documentation build system uses mock imports to handle external dependencies that may not be available in the build environment, including scientific computing libraries like `numpy`, `matplotlib`, and machine learning frameworks like `torch`.

Sources: [docs/source/conf.py:67](), [docs/source/conf.py:73](), [docs/source/conf.py:76](), [docs/source/conf.py:54-61]()