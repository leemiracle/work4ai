<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 1 Overview · fetched 2026-11-13 -->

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

