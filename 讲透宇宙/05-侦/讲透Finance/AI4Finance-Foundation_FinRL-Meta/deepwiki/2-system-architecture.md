<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL-Meta · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Aarons_portfolio_optimization_example.ipynb](examples/Aarons_portfolio_optimization_example.ipynb)
- [examples/run_markowitz_portfolio_optimization.py](examples/run_markowitz_portfolio_optimization.py)
- [examples/run_rl_portfolio_optimization.py](examples/run_rl_portfolio_optimization.py)
- [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py](meta/env_portfolio_allocation/env_portfolio_yahoofinance.py)
- [requirements.txt](requirements.txt)

</details>



This document outlines the system architecture of FinRL-Meta, providing a comprehensive view of its components, their interactions, and the workflow from data processing to trading strategy execution. For implementation details of specific components, please refer to relevant pages such as [Data Processing](#3), [Environment Layer](#4), and [Agent Layer](#5).

## Core Architecture Overview

FinRL-Meta employs a three-layer architecture that separates concerns and promotes modularity while enabling seamless interaction between components. This design allows researchers and practitioners to focus on specific aspects of financial reinforcement learning without dealing with the complexity of the entire system.

```mermaid
classDiagram
    class "DataLayer" {
        +process_data()
        +feature_engineering()
        +cache_data()
    }
    
    class "EnvironmentLayer" {
        +reset()
        +step(action)
        +get_state()
        +calculate_reward()
    }
    
    class "AgentLayer" {
        +train_model()
        +predict_action()
        +evaluate_performance()
    }
    
    DataLayer --> EnvironmentLayer : provides processed data
    EnvironmentLayer --> AgentLayer : provides state & reward
    AgentLayer --> EnvironmentLayer : provides actions
```

Sources: [README.md:62-64](), [examples/run_rl_portfolio_optimization.py:42-56]()

### Data Layer

The data layer is responsible for acquiring, processing, and feature engineering financial data from various sources. It abstracts away the complexities of handling different data formats and APIs, providing a unified interface for the environment layer.

Key components:
- `DataProcessor`: Coordinates data acquisition and preprocessing
- Data source connectors: Interface with external data providers
- Feature engineering: Calculates technical indicators and risk metrics

### Environment Layer

The environment layer simulates market dynamics and provides a gym-compatible interface for reinforcement learning agents. It defines the state space, action space, and reward function for the trading task.

Key components:
- `StockPortfolioEnv`: Implements OpenAI Gym interface for portfolio allocation
- State representation: Converts market data into a format suitable for RL agents
- Reward calculation: Defines the optimization objective (e.g., returns, Sharpe ratio)

### Agent Layer

The agent layer implements various reinforcement learning algorithms that learn trading strategies by interacting with the environment. It abstracts away the details of different RL libraries, providing a unified interface for training and testing.

Key components:
- `DRLAgent`: Provides a common interface to different RL algorithms
- Model management: Handles saving, loading, and inference with trained models
- Performance evaluation: Calculates trading metrics and visualizes results

## Component Interaction

The following diagram illustrates how data flows through the system components and how different components interact during the training, testing, and trading phases:

```mermaid
sequenceDiagram
    participant "DataProcessor" as DP
    participant "StockPortfolioEnv" as Env
    participant "DRLAgent" as Agent
    participant "Trading API" as API
    
    Note over DP: Data Acquisition
    DP->>DP: run(ticker_list, technical_indicator_list)
    Note over DP: Returns price_array, tech_array, turbulence_array
    
    Note over Env: Environment Creation
    DP->>Env: Initialize with processed data
    
    Note over Agent: Agent Creation
    Agent->>Agent: Initialize with model parameters
    
    Note over Agent, Env: Training Phase
    loop Training
        Agent->>Env: action = predict(state)
        Env->>Env: step(action)
        Env->>Agent: new_state, reward, done
        Agent->>Agent: Update policy
    end
    
    Note over Agent, Env: Testing Phase
    loop Testing/Evaluation
        Agent->>Env: action = predict(state)
        Env->>Env: step(action)
        Env->>Agent: new_state, reward, done
    end
    
    Note over Agent, API: Trading Phase
    loop Trading
        API->>Agent: market_data
        Agent->>Agent: action = predict(market_data)
        Agent->>API: Execute action
    end
```

Sources: [examples/run_rl_portfolio_optimization.py:95-118](), [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:138-217]()

## Code Implementation Structure

The following diagram maps the conceptual architecture to actual code entities, illustrating how the abstract layers are implemented in the codebase:

```mermaid
graph TD
    subgraph "Data Layer"
        DataProcessor["DataProcessor class<br/>meta/data_processor.py"]
        YahooFinance["YahooFinance connector<br/>meta/data_processors/yahoofinance.py"]
        Alpaca["AlpacaProcessor<br/>meta/data_processors/alpaca.py"]
        DataProcessor --> YahooFinance & Alpaca
    end
    
    subgraph "Environment Layer"
        StockPortfolioEnv["StockPortfolioEnv class<br/>meta/env_portfolio_allocation/env_portfolio_yahoofinance.py"]
        StockTradingEnv["StockTradingEnv class<br/>meta/env_stock_trading/"]
        
        DataProcessor --> StockPortfolioEnv & StockTradingEnv
    end
    
    subgraph "Agent Layer"
        DRLAgent["DRLAgent class<br/>agents/stablebaselines3_models.py"]
        RLlibModels["RLlib integration"]
        ElegantRLModels["ElegantRL integration"]
        SB3Models["Stable-Baselines3 integration"]
        
        DRLAgent --> RLlibModels & ElegantRLModels & SB3Models
        StockPortfolioEnv & StockTradingEnv --> DRLAgent
    end
```

Sources: [examples/run_rl_portfolio_optimization.py:6-12](), [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:16-62]()

## Data Processing Workflow

The data processing workflow involves acquiring data from external sources, preprocessing it, adding technical indicators, and preparing it for use in the trading environment:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        dp["DataProcessor.run()"]
        dp --> |downloads| raw["Raw Market Data"]
    end
    
    subgraph "Data Processing"
        raw --> clean["Clean & Format Data"]
        clean --> tech["Add Technical Indicators<br/>(MACD, RSI, Bollinger, etc.)"]
        tech --> risk["Calculate Risk Metrics<br/>(Turbulence, VIX)"]
        risk --> arrays["Convert to Arrays<br/>(price_array, tech_array, turbulence_array)"]
    end
    
    subgraph "Environment Preparation"
        arrays --> state["Create Initial State"]
        state --> env["Initialize StockPortfolioEnv"]
    end
```

Sources: [examples/run_rl_portfolio_optimization.py:50-56](), [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:240-251]()

## Training-Testing-Trading Pipeline

FinRL-Meta follows a standardized pipeline for developing and deploying trading strategies:

```mermaid
graph TB
    subgraph "Training"
        TrData["Historical Training Data"]
        TrEnv["Training Environment"]
        TrAgent["RL Agent"]
        TrModel["Trained Model"]
        
        TrData --> TrEnv
        TrEnv --> TrAgent
        TrAgent --> TrModel
    end
    
    subgraph "Testing"
        TeData["Out-of-Sample Test Data"]
        TeEnv["Testing Environment"]
        TeAgent["Trained RL Agent"]
        Perf["Performance Metrics"]
        
        TeData --> TeEnv
        TrModel --> TeAgent
        TeAgent --> TeEnv
        TeEnv --> Perf
    end
    
    subgraph "Trading"
        Live["Live Market Data"]
        PaperTr["Paper Trading"]
        RealTr["Real Trading (optional)"]
        
        TrModel --> PaperTr & RealTr
        Live --> PaperTr & RealTr
    end
    
    TrModel --> TeAgent
```

Sources: [README.md:117-126](), [examples/run_rl_portfolio_optimization.py:101-119]()

## Portfolio Optimization Implementation Example

FinRL-Meta includes implementations for both traditional portfolio optimization methods (Markowitz) and RL-based approaches. The following diagram illustrates the workflow for portfolio optimization:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        load["Load and Process Stock Data"]
        cov["Calculate Covariance Matrix"]
        load --> cov
    end
    
    subgraph "Markowitz Approach"
        markowitz["MarkowitzAgent.act()"]
        cvxpy["Solve Quadratic Program<br/>with CVXPY"]
        markowitz --> cvxpy
        cvxpy --> weights["Portfolio Weights"]
    end
    
    subgraph "RL Approach"
        env["StockPortfolioEnv"]
        drl["DRLAgent (A2C, PPO, etc.)"]
        env <--> drl
        drl --> rlweights["Portfolio Weights"]
    end
    
    cov --> markowitz
    cov --> env
```

Sources: [examples/run_markowitz_portfolio_optimization.py:31-111](), [examples/run_rl_portfolio_optimization.py:86-110]()

## Environment Implementation

The trading environment implements OpenAI Gym interface and manages state representation, action execution, and reward calculation:

```mermaid
classDiagram
    class StockPortfolioEnv {
        +df: DataFrame
        +stock_dim: int
        +hmax: int
        +initial_amount: int
        +transaction_cost_pct: float
        +action_space: Space
        +observation_space: Space
        +reset()
        +step(action)
        +get_state_and_info_from_day(day)
        +render()
        +softmax_normalization(actions)
        +save_asset_memory()
        +save_action_memory()
    }
    
    class DRLAgent {
        +env: gym.Env
        +get_model(model_name, model_kwargs)
        +train_model(model, tb_log_name, total_timesteps)
        +DRL_prediction(model, environment)
    }
    
    StockPortfolioEnv <-- DRLAgent : interacts with
```

Sources: [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:16-63](), [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:138-217]()

## Library Integration

FinRL-Meta is designed to work with different reinforcement learning libraries, providing a unified interface:

| RL Library | Description | Integration Method |
|------------|-------------|-------------------|
| ElegantRL | Lightweight, efficient DRL implementation | Direct API calls |
| Stable-Baselines3 | Improved DRL algorithms based on OpenAI Baselines | Via DRLAgent wrapper |
| RLlib | Scalable RL library with distributed training | Via Ray framework |

Sources: [README.md:110-114]()

## Extension Points

FinRL-Meta is designed for extensibility in several key areas:

1. **Data Sources**: Add new data connectors in the data processors directory
2. **Environments**: Create specialized environments for different market types
3. **Agent Algorithms**: Integrate new RL algorithms or optimization approaches
4. **Feature Engineering**: Implement custom technical indicators and risk metrics
5. **Trading Strategies**: Build custom reward functions and action spaces

Sources: [README.md:52-60]()

## Training and Evaluation Process

The following table outlines the training and evaluation process implemented in FinRL-Meta:

| Phase | Key Functions | Purpose |
|-------|--------------|---------|
| Data Preparation | `DataProcessor.run()` | Process market data and create features |
| Environment Creation | `StockPortfolioEnv.__init__()` | Initialize trading environment |
| Agent Initialization | `DRLAgent.get_model()` | Create RL agent with specified algorithm |
| Training | `DRLAgent.train_model()` | Train agent on historical data |
| Testing | `DRLAgent.DRL_prediction()` | Evaluate agent on out-of-sample data |
| Performance Analysis | `save_asset_memory()`, `save_action_memory()` | Calculate performance metrics |

Sources: [examples/run_rl_portfolio_optimization.py:95-119](), [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py:262-283]()

## Summary

The FinRL-Meta architecture is designed around three core layers—data, environment, and agent—that work together to enable data-driven financial reinforcement learning. The modular design allows for easy extension and customization, while the standardized training-testing-trading pipeline ensures rigorous evaluation of trading strategies. By abstracting away the complexities of data processing and reinforcement learning algorithms, FinRL-Meta enables researchers and practitioners to focus on developing and testing innovative trading strategies.

Sources: [README.md:62-64](), [README.md:117-126]()

---

