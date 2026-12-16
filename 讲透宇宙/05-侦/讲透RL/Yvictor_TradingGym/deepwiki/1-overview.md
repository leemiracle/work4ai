<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trading_env/__init__.py](trading_env/__init__.py)

</details>



This document provides an introduction to TradingGym, a reinforcement learning framework for trading simulation and backtesting. It covers the system's purpose, high-level architecture, and core concepts that form the foundation for using and understanding the framework.

For detailed installation instructions, see [Installation](#2.1). For hands-on examples and tutorials, see [Getting Started](#2) and [Examples and Use Cases](#8).

## What is TradingGym

TradingGym is a Python toolkit designed for training and backtesting reinforcement learning algorithms in financial trading environments. Inspired by OpenAI Gym, it provides a standardized interface for creating trading simulations where agents can learn to make buy, sell, or hold decisions based on market data.

The framework supports both training scenarios for developing trading algorithms and backtesting scenarios for evaluating their performance on historical data. Originally designed for tick-level market data, it also accommodates OHLC (Open, High, Low, Close) data formats.

Sources: [README.md:1-7]()

## System Architecture Overview

TradingGym follows a factory pattern architecture with an environment registry system that manages different trading environment implementations. The system is built around a central `make()` function that serves as the primary entry point for creating trading environments.

### Factory Pattern and Environment Registry

```mermaid
graph TB
    subgraph "Public Interface"
        make["trading_env.make()"]
        available_envs["available_envs()"]
    end
    
    subgraph "Environment Registry"
        registry["available_envs_module"]
        registry --> training_v0["training_v0"]
        registry --> training_v1["training_v1"] 
        registry --> backtest_v0["backtest_v0"]
        registry --> backtest_v1["backtest_v1"]
    end
    
    subgraph "Environment Creation"
        validation["Parameter Validation"]
        instantiation["Environment Instantiation"]
    end
    
    subgraph "Data Requirements"
        dataframe["pandas DataFrame"]
        serial_number["serial_number column"]
        deal_col["deal_col_name column"]
        features["feature_names columns"]
    end
    
    make --> validation
    make --> registry
    available_envs --> registry
    validation --> instantiation
    instantiation --> training_v1
    instantiation --> backtest_v1
    
    dataframe --> validation
    serial_number --> validation
    deal_col --> validation
    features --> validation
```

The `make()` function in [trading_env/__init__.py:8-26]() serves as the environment factory, accepting an `env_id` parameter to specify which environment type to create and validating all required parameters before instantiation.

Sources: [trading_env/__init__.py:1-27]()

### Core Environment Interface

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make"
    participant Environment as "Trading Environment"
    participant Agent
    
    User->>Factory: "make(env_id, obs_data_len, df, ...)"
    Factory->>Factory: "Validate parameters"
    Factory->>Environment: "Instantiate environment"
    Factory-->>User: "Return environment instance"
    
    User->>Environment: "reset()"
    Environment-->>User: "initial observation"
    
    loop Training/Trading Loop
        User->>Agent: "Get action for observation"
        Agent-->>User: "action (0=hold, 1=buy, 2=sell)"
        User->>Environment: "step(action)"
        Environment->>Environment: "Process action & update state"
        Environment-->>User: "(observation, reward, done, info)"
        
        opt Visualization
            User->>Environment: "render()"
        end
    end
```

All trading environments implement the standard reinforcement learning interface with `reset()`, `step()`, and `render()` methods, following the OpenAI Gym convention.

Sources: [README.md:32-45](), [trading_env/__init__.py:8-26]()

## Core Concepts

### Environment Types

TradingGym provides two main categories of environments:

| Environment Type | Purpose | Key Features |
|------------------|---------|--------------|
| **Training Environments** | Algorithm development and training | Episode-based learning, configurable observation windows |
| **Backtesting Environments** | Performance evaluation on historical data | Sequential data processing, transaction tracking |

The current implementations include `training_v0`, `training_v1`, `backtest_v0`, and `backtest_v1`, with version 1 environments being the recommended implementations.

### Action Space

All environments use a discrete action space with three possible actions:

- **Action 0**: Hold (do nothing)
- **Action 1**: Buy/Long (purchase one share)  
- **Action 2**: Sell/Short (sell one share)

### Data Requirements

Trading environments require market data as a pandas DataFrame with specific mandatory columns:

- `serial_number`: Identifies trading day boundaries for episode segmentation
- `deal_col_name` (configurable): Price column used for profit/loss calculations
- `feature_names` (configurable): Columns used as input features for observations

Sources: [trading_env/__init__.py:14-17](), [README.md:58-64]()

### Key Parameters

The `make()` function accepts several critical parameters that configure the trading environment:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `env_id` | Specifies environment type | `'training_v1'`, `'backtest_v1'` |
| `obs_data_len` | Length of observation window | `256` |
| `step_len` | Rolling window step size | `128` |
| `df` | Market data DataFrame | Historical price/volume data |
| `fee` | Transaction fee per trade | `0.1` |
| `max_position` | Maximum position size | `5` |
| `deal_col_name` | Price column for P&L calculation | `'Price'` |
| `feature_names` | Input feature columns | `['Price', 'Volume']` |

Sources: [trading_env/__init__.py:8-11](), [README.md:47-64]()

## Data Flow and Processing

```mermaid
flowchart TD
    subgraph "Data Input"
        raw_data["Historical Market Data"]
        dataframe["pandas DataFrame"]
    end
    
    subgraph "Environment Factory"
        make_func["trading_env.make()"]
        validation["Parameter Validation"]
        env_selection["Environment Selection"]
    end
    
    subgraph "Environment Processing"
        obs_window["Observation Window"]
        feature_extraction["Feature Extraction"]
        state_management["State Management"]
    end
    
    subgraph "Agent Interface"
        observations["Observations"]
        actions["Actions (0,1,2)"]
        rewards["Rewards"]
        info["Transaction Info"]
    end
    
    raw_data --> dataframe
    dataframe --> make_func
    make_func --> validation
    validation --> env_selection
    env_selection --> obs_window
    obs_window --> feature_extraction
    feature_extraction --> state_management
    
    state_management --> observations
    observations --> actions
    actions --> state_management
    state_management --> rewards
    state_management --> info
```

The system processes historical market data through configurable observation windows and feature extraction pipelines, providing structured observations to reinforcement learning agents while tracking positions, rewards, and transaction details.

Sources: [README.md:47-64](), [trading_env/__init__.py:8-26]()

## Integration with External Systems

TradingGym is designed to integrate with:

- **Machine Learning Frameworks**: Compatible with TensorFlow, PyTorch, and other RL libraries
- **Data Sources**: Supports HDF5 files, CSV files, and pandas DataFrames
- **Visualization Tools**: Built-in matplotlib rendering for trade visualization
- **Backtesting Workflows**: Seamless transition from training to backtesting environments

The modular architecture allows for easy extension to support additional data sources, environment types, and integration patterns.

Sources: [README.md:1-337]()

---

