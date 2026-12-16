<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 8 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)

</details>



## Purpose and Scope

This page provides a comprehensive reference guide to the TradeMaster API architecture, detailing the interfaces and components available for programmatic interaction with the platform. This documentation covers the core APIs for environments, trainers, market dynamics modeling, and data processing that power TradeMaster's quantitative trading capabilities.

For information about how to use these APIs in practice, see the [Tutorials and Examples](#7) section. For information about the training workflow, see [Training and Evaluation Workflow](#6).

## API Architecture Overview

The TradeMaster API is organized into four primary component categories, each serving a distinct role in the reinforcement learning-based trading pipeline:

```mermaid
graph TB
    subgraph "TradeMaster API Architecture"
        A["DataProcessor APIs"] --> B["Environment APIs"]
        B --> C["Trainer APIs"]
        D["Market Dynamics APIs"] --> B
        D --> E["Evaluation Utilities"]
        C --> E
    end
    
    subgraph "Key Interfaces"
        F["DatasetBuilder"]
        G["EnvironmentBuilder"]
        H["AgentBuilder"]
        I["TrainerBuilder"]
        J["DynamicLabeler"]
        K["Worker"]
    end
    
    A --- F
    B --- G
    C --- H
    C --- I
    D --- J
    D --- K
```

Sources: 
- docs/source/introduction.md
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md

## Environment APIs

The Environment APIs provide interfaces for different trading simulation environments, each tailored to specific quantitative trading tasks. These environments implement reinforcement learning interfaces for state representation, action processing, reward calculation, and transition dynamics.

### Base Environment Interface

All trading environments inherit from a common base environment class that implements core functionality:

```mermaid
classDiagram
    class "BaseEnvironment" {
        +reset(): State
        +step(Action): State, Reward, Done, Info
        +close()
        +render()
        +get_observation_space(): Space
        +get_action_space(): Space
    }
    
    "BaseEnvironment" <|-- "PortfolioManagementEnv"
    "BaseEnvironment" <|-- "AlgorithmicTradingEnv"
    "BaseEnvironment" <|-- "OrderExecutionEnv"
    "BaseEnvironment" <|-- "HighFrequencyTradingEnv"
    
    "PortfolioManagementEnv" <|-- "EIIEEnv"
    "PortfolioManagementEnv" <|-- "SARLEnv"
    "PortfolioManagementEnv" <|-- "DeepTraderEnv"
    "PortfolioManagementEnv" <|-- "InvestorImitatorEnv"
    
    "AlgorithmicTradingEnv" <|-- "DeepScalperEnv"
    "AlgorithmicTradingEnv" <|-- "DQNEnv"
    
    "OrderExecutionEnv" <|-- "ETEOEnv"
    "OrderExecutionEnv" <|-- "PDEnv"
    
    "HighFrequencyTradingEnv" <|-- "DDQNEnv"
```

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md 
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md
- docs/source/tutorial/tutorial5.md
- docs/source/tutorial/tutorial6.md

### Portfolio Management Environment

Portfolio management environments simulate the allocation of capital across multiple assets. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes portfolio reallocation | `action`: Portfolio weights | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

The portfolio management environments include specialized implementations for algorithms like EIIE, SARL, DeepTrader, and InvestorImitator.

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md

### Algorithmic Trading Environment

Algorithmic trading environments focus on trading a single asset with discrete actions. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes trading action (buy/sell/hold) | `action`: Trading decision | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

Key implementations include DeepScalper and DQN-based environments.

Sources:
- docs/source/tutorial/tutorial2.md

### Order Execution Environment

Order execution environments focus on optimizing the execution of large orders to minimize market impact. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes an order slice | `action`: Order size to execute | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

Implementations include ETEO and PD environments.

Sources:
- docs/source/tutorial/tutorial5.md

### High Frequency Trading Environment

High frequency trading environments simulate ultra-fast trading with considerations for order execution at microsecond timescales. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes a high-frequency trading action | `action`: Trading decision | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

The main implementation is the DDQN environment.

Sources:
- docs/source/tutorial/tutorial6.md

## Trainer APIs

Trainer APIs orchestrate the training and evaluation of trading agents, managing the interaction between the agent and environment.

### Base Trainer Interface

```mermaid
classDiagram
    class "BaseTrainer" {
        +train(): TrainingResults
        +test(): TestResults
        +save_model(path)
        +load_model(path)
        +evaluate(): Metrics
    }
    
    "BaseTrainer" <|-- "PortfolioManagementTrainer"
    "BaseTrainer" <|-- "AlgorithmicTradingTrainer"
    "BaseTrainer" <|-- "OrderExecutionTrainer"
    "BaseTrainer" <|-- "HighFrequencyTradingTrainer"
    
    "PortfolioManagementTrainer" <|-- "EIIETrainer"
    "PortfolioManagementTrainer" <|-- "SARLTrainer"
    "PortfolioManagementTrainer" <|-- "DeepTraderTrainer"
    "PortfolioManagementTrainer" <|-- "InvestorImitatorTrainer"
    "PortfolioManagementTrainer" <|-- "PPOTrainer"
    
    "AlgorithmicTradingTrainer" <|-- "DeepScalperTrainer"
    "AlgorithmicTradingTrainer" <|-- "DQNTrainer"
    
    "OrderExecutionTrainer" <|-- "ETEOTrainer"
    "OrderExecutionTrainer" <|-- "PDTrainer"
    
    "HighFrequencyTradingTrainer" <|-- "DDQNTrainer"
```

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md
- docs/source/tutorial/tutorial5.md
- docs/source/tutorial/tutorial6.md
- docs/source/tutorial/tutorial7.md

### Training Process APIs

The training process in TradeMaster follows a builder pattern, where different components are constructed based on configuration. Key APIs include:

| Builder | Description | Key Methods |
|---------|-------------|------------|
| `DatasetBuilder` | Constructs dataset objects | `build_dataset(config)` |
| `EnvironmentBuilder` | Constructs environment objects | `build_env(config, mode)` |
| `AgentBuilder` | Constructs agent objects | `build_agent(config, env)` |
| `TrainerBuilder` | Constructs trainer objects | `build_trainer(config, env, agent)` |
| `NetworkBuilder` | Constructs neural network models | `build_network(config)` |
| `OptimizerBuilder` | Constructs optimizer objects | `build_optimizer(config, parameters)` |
| `LossBuilder` | Constructs loss function objects | `build_loss(config)` |

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial7.md

### Auto-Tuning APIs

TradeMaster provides APIs for automatic hyperparameter tuning using Optuna:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `objective(trial)` | Objective function for optimization | `trial`: Optuna trial object | Performance metric |
| `tune_hyperparameters(config)` | Run hyperparameter tuning | `config`: Configuration with parameter ranges | Best parameters |

Sources:
- docs/source/tutorial/tutorial7.md

## Market Dynamics APIs

Market Dynamics APIs provide interfaces for analyzing and labeling market data based on different dynamics patterns.

```mermaid
graph TD
    subgraph "Market Dynamics API Components"
        A["Worker"] --> B["Dynamic_labeler"]
        A --> C["Market_dynamics_label_generator"]
        B --> D["Slope_based_labeling"]
        B --> E["Quantile_based_labeling"]
        B --> F["DTW_based_labeling"]
        
        G["Evaluation_utils"] --> H["Performance_metrics"]
        G --> I["Visualization_tools"]
        I --> J["Radar_plots"]
        I --> K["Dynamics_visualizations"]
    end
```

Sources:
- docs/source/introduction.md

### Worker and Dynamic Labeler APIs

The Worker and Dynamic Labeler classes are central to market dynamics modeling:

| Class | Description | Key Methods |
|-------|-------------|------------|
| `Worker` | Processes time-series market data to extract parameters | `process_data(data)`, `extract_parameters(data)` |
| `Dynamic_labeler` | Labels market states based on different algorithms | `label_data(data, method)` |
| `Slope_based_labeling` | Labels based on price slope | `label(data, window_size)` |
| `Quantile_based_labeling` | Labels based on return quantiles | `label(data, quantiles)` |
| `DTW_based_labeling` | Labels using Dynamic Time Warping | `label(data, templates)` |

Sources:
- docs/source/introduction.md

## Data Processing APIs

The Data Processing APIs provide interfaces for collecting, preprocessing, and engineering features from financial data.

```mermaid
graph TD
    subgraph "Data Processing API Components"
        A["DataCollection"] --> B["YahooFinanceAPI"]
        A --> C["BinanceAPI"]
        A --> D["KaggleAPI"]
        
        E["DataPreprocessing"] --> F["FeatureEngineering"]
        E --> G["MissingValueImputation"]
        
        F --> H["TechnicalIndicatorProcessor"]
        G --> I["CSDIImputer"]
    end
```

Sources:
- docs/source/introduction.md

### Data Collection APIs

| API | Description | Key Methods |
|-----|-------------|------------|
| `YahooFinanceAPI` | Collects data from Yahoo Finance | `download_data(ticker, start_date, end_date)` |
| `BinanceAPI` | Collects cryptocurrency data from Binance | `download_data(symbol, interval, start_time, end_time)` |
| `KaggleAPI` | Interfaces with Kaggle datasets | `download_dataset(dataset_name)` |

Sources:
- docs/source/introduction.md

### Feature Engineering APIs

| API | Description | Key Methods |
|-----|-------------|------------|
| `TechnicalIndicatorProcessor` | Computes technical indicators | `add_indicators(data, indicators)` |
| `CSDIImputer` | Imputes missing values using CSDI technique | `impute(data)` |

Sources:
- docs/source/introduction.md

## Utility APIs

### Configuration System

The configuration system in TradeMaster uses a hierarchical structure to define parameters for experiments:

| Component | Description | Key Fields |
|-----------|-------------|------------|
| `ConfigManager` | Manages configuration loading and validation | `load_config(path)`, `validate_config(config)` |
| `EnvConfig` | Environment configuration | `task`, `dataset`, `environment parameters` |
| `AgentConfig` | Agent configuration | `algorithm`, `network`, `learning parameters` |
| `TrainerConfig` | Trainer configuration | `episodes`, `batch_size`, `validation_frequency` |

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial7.md

### Evaluation Metrics APIs

TradeMaster provides APIs for calculating and visualizing trading performance metrics:

| API | Description | Key Methods |
|-----|-------------|------------|
| `PerformanceMetrics` | Calculates trading performance metrics | `calculate_returns(portfolio_values)`, `calculate_sharpe(returns)`, `calculate_max_drawdown(portfolio_values)` |
| `VisualizationTools` | Visualizes performance and market dynamics | `plot_portfolio_value(portfolio_values)`, `plot_returns(returns)`, `plot_radar(metrics)` |

Sources:
- docs/source/introduction.md

## Integration with External Libraries

TradeMaster integrates with several external libraries for reinforcement learning algorithms:

| Integration | Description | Algorithms |
|-------------|-------------|------------|
| `RayIntegration` | Integration with Ray RLlib | PPO, A2C, Rainbow, SAC, DDPG, DQN, PG, TD3 |
| `PyTorchIntegration` | Custom PyTorch implementations | EIIE, SARL, DeepTrader, InvestorImitator, DeepScalper, OPD, ETTO |
| `OptunaIntegration` | Integration with Optuna for hyperparameter tuning | All algorithms |

Sources:
- docs/source/introduction.md
- docs/source/tutorial/tutorial7.md

---

