<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document introduces the crypto-rl repository, a toolkit for applying deep reinforcement learning (DRL) to cryptocurrency trading. The system provides a comprehensive framework for recording market data, processing it into features, and training DRL agents to trade effectively in cryptocurrency markets.

## Purpose

The crypto-rl repository is designed to serve as a research toolkit with three primary functions:

1. **Record** limit order book and trade tick data from cryptocurrency exchanges (Coinbase Pro and Bitfinex)
2. **Replay** historical market data to extract features for training agents
3. **Train** reinforcement learning agents to develop cryptocurrency trading strategies

The project is focused on research applications and does not support live trading at exchanges.

Sources: [README.md:15-22]()

## System Architecture

The crypto-rl system consists of four main subsystems that work together to enable reinforcement learning for cryptocurrency trading:

```mermaid
graph TD
    subgraph "Data Collection"
        Recorder["recorder.py<br>(Data Recording)"]
        Exchanges["Cryptocurrency<br>Exchanges"]
        ArcticDB["Arctic Tickstore<br>(MongoDB)"]
    end
    
    subgraph "Data Processing"
        Simulator["Simulator<br>(Feature Extraction)"]
        Features["CSV Feature Files"]
    end
    
    subgraph "Trading Environment"
        GymTrading["gym_trading<br>Environments"]
        TradingEnvs["MarketMaker &<br>TrendFollowing Environments"]
        Broker["Broker<br>(Order Management)"]
        Indicators["Technical<br>Indicators"]
    end
    
    subgraph "Reinforcement Learning"
        Agent["DQN Agent"]
        Experiment["experiment.py<br>(Training/Testing)"]
        Weights["Model Weights"]
    end
    
    Exchanges --> Recorder
    Recorder --> ArcticDB
    ArcticDB --> Simulator
    Simulator --> Features
    Features --> GymTrading
    GymTrading --> TradingEnvs
    Broker --> GymTrading
    Indicators --> GymTrading
    GymTrading --> Experiment
    Experiment --> Agent
    Agent --> Weights
    Agent --> GymTrading
```

Sources: [README.md:24](), [README.md:57-79]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the system, from collection to training:

```mermaid
flowchart LR
    subgraph "1. Data Recording"
        RC["recorder.py"]
        CB["Coinbase API"]
        BF["Bitfinex API"]
        CB --> RC
        BF --> RC
        RC --> DB["Arctic Tickstore"]
    end
    
    subgraph "2. Feature Extraction"
        SM["Simulator"]
        DB --> SM
        SM --> Features["CSV Files"]
    end
    
    subgraph "3. Environment Setup"
        DP["DataPipeline"]
        Features --> DP
        DP --> Env["Trading Environment"]
    end
    
    subgraph "4. Agent Training"
        Env --> Agent["DQN Agent"]
        Agent --> Env
        Agent --> Weights["Model Weights"]
    end
    
    subgraph "5. Evaluation"
        EXP["experiment.py"]
        Env --> EXP
        Agent --> EXP
        EXP --> Results["Performance Metrics"]
    end
```

Sources: [README.md:15-22](), [README.md:57-79]()

## Key Components

The repository is organized into several key modules:

| Module | Description | Location |
|--------|-------------|----------|
| **Data Recorder** | Tools to connect to exchanges, download, and store limit order book data | `data_recorder/` |
| **Gym Trading** | Extended OpenAI Gym environments for cryptocurrency trading | `gym_trading/` |
| **Indicators** | Technical indicators optimized for O(1) time complexity | `indicators/` |
| **Agent** | Reinforcement learning algorithm implementations | `agent/` |
| **Experiment** | Entry point for running reinforcement learning experiments | `experiment.py` |
| **Recorder** | Entry point for recording market data | `recorder.py` |

Sources: [README.md:57-79]()

## Trading Environments and Agent Interaction

Crypto-rl implements custom OpenAI Gym environments that facilitate the interaction between trading agents and simulated markets:

```mermaid
sequenceDiagram
    participant Agent as "DQN Agent"
    participant Env as "Trading Environment"
    participant Broker as "Broker"
    participant LOB as "Limit Order Book"
    
    Note over Agent,LOB: Training Loop
    
    Agent->>Env: action (buy/sell/hold)
    Env->>Broker: map_action_to_broker(action)
    Broker->>LOB: Place order
    LOB->>Broker: Order execution
    Broker->>Broker: Update positions & PnL
    Broker->>Env: Return execution results
    Env->>Env: Calculate reward
    Env->>Agent: observation, reward, done, info
    Agent->>Agent: Update Q-network
    
    Note over Agent,LOB: Process repeats
```

Sources: [README.md:82-89]()

## Technical Features

The system implements several advanced technical features:

1. **Full Limit Order Book Recording**: Captures detailed market microstructure data
2. **Stationary LOB Features**: Implements techniques from research literature to ensure stationarity
3. **POMDP Environment**: Models trading as a Partially Observable Markov Decision Process
4. **Technical Indicators**: Custom implementation of common trading indicators
5. **DQN Agent**: Deep Q-Network implementation for training trading strategies

Sources: [README.md:82-94]()

## Scope and Limitations

It's important to understand what crypto-rl does and doesn't do:

- **Research Focus**: The toolkit is designed for research purposes only
- **No Live Trading**: There is no capability for executing trades on live exchanges
- **Paper Reproduction**: The system can be used to reproduce results from published research papers

Sources: [README.md:27-29]()

## Getting Started

For detailed installation and setup instructions, see [Installation & Setup](#1.1).

To learn about the organization of the codebase and its main packages, see [Project Structure](#1.2).

For a more detailed understanding of the system architecture, see [System Architecture](#2).

To understand how data flows through the system, see [Data Flow](#2.1).

Sources: [README.md:97-120]()

## Dependencies

The project requires several dependencies, including:

- Arctic (MongoDB-based time-series database)
- Keras and Keras-RL (for deep reinforcement learning)
- TensorFlow (for neural network implementation)
- OpenAI Gym (for reinforcement learning environments)
- Various data processing libraries (pandas, numpy, etc.)

See the requirements.txt file for a complete list of dependencies.

Sources: [README.md:32-54](), [requirements.txt:1-16]()

---

