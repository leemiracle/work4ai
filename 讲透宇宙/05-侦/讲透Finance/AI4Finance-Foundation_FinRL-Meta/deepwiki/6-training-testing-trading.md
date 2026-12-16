<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL-Meta · page 6 Training, Testing & Trading · fetched 2026-11-12 -->

# Training, Testing & Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.py](test.py)
- [trade.py](trade.py)
- [train.py](train.py)

</details>



This document provides a comprehensive overview of the training, testing, and trading pipeline in FinRL-Meta. It explains the workflow for training reinforcement learning agents, testing their performance through backtesting, and deploying them in paper trading environments. For information about the supported RL algorithms and models, see [Algorithms & Models](#5.2). For implementation details of trading environments, see [Environment Layer](#4).

## Pipeline Overview

The FinRL-Meta framework implements a complete pipeline for financial reinforcement learning from model training to actual trading deployment. This pipeline consists of three main stages:

```mermaid
flowchart LR
    subgraph "FinRL-Meta Pipeline"
        direction LR
        Train["Training"]
        Test["Testing/Backtesting"]
        Trade["Trading"]
        
        Train -->|"Trained Model"| Test
        Test -->|"Validated Model"| Trade
    end
    
    subgraph "Implementation Files"
        TrainPy["train.py"]
        TestPy["test.py"]
        TradePy["trade.py"]
        
        TrainPy -.-> Train
        TestPy -.-> Test
        TradePy -.-> Trade
    end
```

Sources: [train.py](), [test.py](), [trade.py]()

## Training Pipeline

The training pipeline allows users to train deep reinforcement learning agents using three different libraries: ElegantRL, RLlib, and Stable-Baselines3. The system provides a unified interface through the `train()` function while accommodating the specific requirements of each library.

### Training Function

The main training functionality is encapsulated in the `train()` function, which takes the following key parameters:

- `drl_lib`: The DRL library to use (elegantrl, rllib, or stable_baselines3)
- `env_train`: The training environment
- `model_name`: The name of the model to train
- Additional keyword arguments specific to each library

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        Start["Train Function Call"] -->|"train()"| LibraryCheck{"DRL Library?"}
        
        LibraryCheck -->|"elegantrl"| ERL["Initialize ElegantRL Agent"]
        LibraryCheck -->|"rllib"| RLlib["Initialize RLlib Agent"]
        LibraryCheck -->|"stable_baselines3"| SB3["Initialize SB3 Agent"]
        
        ERL --> GetModelERL["Get Model"]
        RLlib --> GetModelRLlib["Get Model & Config"]
        SB3 --> GetModelSB3["Get Model"]
        
        GetModelERL --> TrainERL["Train Model"]
        GetModelRLlib --> TrainRLlib["Train Model"]
        GetModelSB3 --> TrainSB3["Train Model"]
        
        TrainERL & TrainRLlib & TrainSB3 --> SaveModel["Save Trained Model"]
        
        SaveModel --> End["Return Trained Model"]
    end
```

Sources: [train.py:6-58]()

### Library-Specific Training

Each DRL library has slightly different approaches to training:

#### ElegantRL Training
```python
# ElegantRL training specifics
agent = DRLAgent_erl(env=env_train)
model = agent.get_model(model_name, model_kwargs=erl_params)
trained_model = agent.train_model(model=model, cwd=cwd, total_timesteps=break_step)
```

#### RLlib Training
```python
# RLlib training specifics
agent_rllib = DRLAgent_rllib(env=env_train)
model, model_config = agent_rllib.get_model(model_name)
model_config["lr"] = rllib_params["lr"]  # learning_rate
model_config["train_batch_size"] = rllib_params["train_batch_size"]
model_config["gamma"] = rllib_params["gamma"]
trained_model = agent_rllib.train_model(
    model=model,
    model_name=model_name,
    model_config=model_config,
    total_episodes=total_episodes,
)
```

#### Stable-Baselines3 Training
```python
# Stable-Baselines3 training specifics
agent = DRLAgent_sb3(env=env_train)
model = agent.get_model(model_name, model_kwargs=agent_params)
trained_model = agent.train_model(
    model=model, tb_log_name=model_name, total_timesteps=total_timesteps
)
```

Sources: [train.py:10-55]()

### Training Parameters by Library

Each library requires specific parameters:

| Library | Key Parameters | Notes |
|---------|----------------|-------|
| ElegantRL | `break_step` | Total training steps (default: 1e6) |
|  | `erl_params` | Model-specific parameters |
| RLlib | `total_episodes` | Total training episodes (default: 100) |
|  | `rllib_params` | Contains lr, train_batch_size, gamma |
| Stable-Baselines3 | `total_timesteps` | Total training steps (default: 1e6) |
|  | `agent_params` | Model-specific parameters |

All libraries save the trained model to a specified directory (`cwd`), defaulting to "./{model_name}".

Sources: [train.py:10-55]()

## Testing Pipeline

After training, models are tested to evaluate their performance. The testing pipeline is implemented in the `test()` function, which loads the trained model and runs it on a test environment.

### Testing Function

The `test()` function works with models from all three supported libraries:

```mermaid
flowchart TD
    subgraph "Testing Pipeline"
        direction TB
        Start["Test Function Call"] -->|"test()"| LibraryCheck{"DRL Library?"}
        
        LibraryCheck -->|"elegantrl"| LoadERL["Load ElegantRL Model"]
        LibraryCheck -->|"rllib"| LoadRLlib["Load RLlib Model"]
        LibraryCheck -->|"stable_baselines3"| LoadSB3["Load SB3 Model"]
        
        LoadERL --> PredictERL["Run Prediction\nDRLAgent_erl.DRL_prediction()"]
        LoadRLlib --> PredictRLlib["Run Prediction\nDRLAgent_rllib.DRL_prediction()"]
        LoadSB3 --> PredictSB3["Run Prediction\nDRLAgent_sb3.DRL_prediction_load_from_file()"]
        
        PredictERL & PredictRLlib & PredictSB3 --> Results["Return episode_total_assets"]
    end
```

Sources: [test.py:7-40]()

### Library-Specific Testing

Each DRL library has its own prediction method:

#### ElegantRL Testing
```python
episode_total_assets = DRLAgent_erl.DRL_prediction(
    model_name=model_name,
    cwd=cwd,
    net_dimension=net_dimension,
    environment=env,
)
```

#### RLlib Testing
```python
episode_total_assets = DRLAgent_rllib.DRL_prediction(
    model_name=model_name,
    env=env,
    agent_path=cwd,
)
```

#### Stable-Baselines3 Testing
```python
episode_total_assets = DRLAgent_sb3.DRL_prediction_load_from_file(
    model_name=model_name, environment=env, cwd=cwd
)
```

The testing function returns `episode_total_assets`, which represents the performance of the model over the test period.

Sources: [test.py:12-37]()

## Trading Pipeline

The trading pipeline provides two modes of operation: backtesting and paper trading. This is implemented in the `trade()` function.

### Trading Function

The `trade()` function manages both backtesting and actual trading deployment:

```mermaid
flowchart TD
    subgraph "Trading Pipeline"
        direction TB
        Start["Trade Function Call"] -->|"trade()"| ModeCheck{"Trade Mode?"}
        
        ModeCheck -->|"backtesting"| Backtest["Call test() function"]
        ModeCheck -->|"paper_trading"| PaperTrade["Initialize AlpacaPaperTrading"]
        
        Backtest --> BacktestResults["Return Testing Results"]
        PaperTrade --> RunTrading["Run Paper Trading"]
    end
```

Sources: [trade.py:8-76]()

### Backtesting Mode

In backtesting mode, the `trade()` function simply calls the `test()` function, passing through all the relevant parameters. This allows for historical performance evaluation using the same testing mechanism.

```python
test(
    start_date,
    end_date,
    ticker_list,
    data_source,
    time_interval,
    technical_indicator_list,
    drl_lib,
    env,
    model_name,
    if_vix=True,
    **kwargs
)
```

Sources: [trade.py:25-39]()

### Paper Trading Mode

In paper trading mode, the function initializes an `AlpacaPaperTrading` environment with the trained model and runs it to interact with the Alpaca trading API:

```python
AlpacaPaperTrading(
    ticker_list,
    time_interval,
    drl_lib,
    model_name,
    cwd,
    net_dim,
    state_dim,
    action_dim,
    API_KEY,
    API_SECRET,
    API_BASE_URL,
    technical_indicator_list,
    turbulence_thresh=30,
    max_stock=1e2,
    latency=None,
)
# run paper trading
AlpacaPaperTrading.run()
```

The paper trading mode requires additional parameters:
- API credentials for Alpaca (API_KEY, API_SECRET, API_BASE_URL)
- Model dimensions (net_dim, state_dim, action_dim)
- Trading parameters (turbulence_thresh, max_stock, latency)

Sources: [trade.py:41-71]()

## End-to-End Workflow

The complete training, testing, and trading workflow in FinRL-Meta follows a sequential process:

```mermaid
sequenceDiagram
    participant User
    participant DataProcessor as "Data Processor"
    participant Train as "train.py"
    participant Test as "test.py"
    participant Trade as "trade.py"
    participant Alpaca as "Alpaca API"
    
    User->>DataProcessor: Process financial data
    DataProcessor->>User: Return processed data
    
    User->>Train: Configure and call train() function
    Train->>Train: Select DRL library
    Train->>Train: Initialize agent & train model
    Train->>User: Return trained model
    
    User->>Test: Call test() function with trained model
    Test->>Test: Load model and run predictions
    Test->>User: Return performance metrics
    
    alt Deploy for Paper Trading
        User->>Trade: Call trade() with mode="paper_trading"
        Trade->>Alpaca: Initialize connection with API credentials
        Trade->>Alpaca: Execute trades based on model predictions
        Alpaca->>User: Trading performance
    else Run Backtesting
        User->>Trade: Call trade() with mode="backtesting"
        Trade->>Test: Call test() function
        Test->>User: Return backtesting results
    end
```

Sources: [train.py](), [test.py](), [trade.py]()

## Integration with FinRL-Meta Framework

The training, testing, and trading pipeline integrates with other components of the FinRL-Meta framework:

```mermaid
flowchart TD
    subgraph "FinRL-Meta Framework"
        direction TB
        DataLayer["Data Layer"]
        EnvLayer["Environment Layer"]
        AgentLayer["Agent Layer"]
        
        TrainTestTrade["Training, Testing & Trading Pipeline"]
        
        DataLayer -->|"Processed Data"| EnvLayer
        EnvLayer -->|"Trading Environment"| TrainTestTrade
        AgentLayer -->|"RL Agent Implementations"| TrainTestTrade
        
        TrainTestTrade -->|"Trained Agents"| Deployment["Deployment"]
    end
    
    subgraph "Code Implementation"
        DataProc["Data Processors"]
        Environments["Environment Classes"]
        Agents["DRL Agent Classes"]
        
        TrainPy["train.py"]
        TestPy["test.py"]
        TradePy["trade.py"]
        
        DataProc -.-> DataLayer
        Environments -.-> EnvLayer
        Agents -.-> AgentLayer
        
        TrainPy & TestPy & TradePy -.-> TrainTestTrade
    end
```

Sources: [train.py](), [test.py](), [trade.py]()

## Best Practices and Usage Tips

1. **Model Selection**: Choose the appropriate DRL library based on your familiarity and requirements:
   - ElegantRL: Optimized for performance with PyTorch
   - RLlib: Scales well for distributed training
   - Stable-Baselines3: User-friendly with good documentation

2. **Hyperparameter Tuning**: Adjust library-specific parameters for optimal performance:
   - Learning rate
   - Batch size
   - Discount factor (gamma)
   - Network dimensions

3. **Testing Before Deployment**: Always thoroughly test models using backtesting before deploying to paper trading.

4. **API Security**: When using paper trading, ensure API credentials are stored securely and not committed to source control.

5. **Resource Management**: Training DRL models can be computationally intensive; consider:
   - Using GPU acceleration where available
   - Adjusting batch sizes based on available memory
   - Starting with smaller networks and training durations for prototyping

Sources: [train.py](), [test.py](), [trade.py]()

---

