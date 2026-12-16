<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the crypto-rl system architecture, explaining how the various components fit together to form a complete reinforcement learning (RL) framework for cryptocurrency trading. The architecture is designed to support the full lifecycle of an RL trading system, from data collection to agent evaluation.

For specific details on the data flow through the system, see [Data Flow](#2.1). For information about individual components such as the recording system, trading environments, or reinforcement learning agents, refer to their respective documentation sections ([Data Recording](#3), [Trading Environments](#4), and [Reinforcement Learning Agents](#6)).

## High-Level Architecture

The crypto-rl system consists of four primary subsystems that work together to implement reinforcement learning for cryptocurrency trading:

```mermaid
graph TD
    subgraph "Data Collection"
        Recorder["recorder.py<br>(Data Recording)"]
        Exchanges["Cryptocurrency<br>Exchanges"]
        ArcticDB["Arctic Tickstore<br>MongoDB"]
    end
    
    subgraph "Data Processing"
        Simulator["Simulator<br>(Feature Extraction)"]
        FeatureFiles["CSV Feature Files"]
    end
    
    subgraph "Learning Environment"
        GymTrading["gym_trading<br>Environments"]
        subgraph "Trading Environments"
            MM["MarketMakerEnv<br>market_maker.py"]
            TF["TrendFollowingEnv<br>trend_following.py"]
        end
        Indicators["Technical<br>Indicators"]
        Broker["Broker<br>broker.py"]
    end
    
    subgraph "Reinforcement Learning"
        Agent["DQN Agent<br>agent/dqn.py"]
        Experiment["experiment.py<br>(Training/Testing)"]
        Weights["Model Weights"]
    end
    
    Exchanges --> Recorder
    Recorder --> ArcticDB
    ArcticDB --> Simulator
    Simulator --> FeatureFiles
    FeatureFiles --> GymTrading
    GymTrading --> MM
    GymTrading --> TF
    Indicators --> GymTrading
    Broker --> GymTrading
    GymTrading --> Experiment
    Experiment --> Agent
    Agent --> Weights
    Agent --> GymTrading
```

Sources: [README.md:15-24](), [gym_trading/README.md:1-15]()

### 1. Data Collection Subsystem

The Data Collection subsystem is responsible for connecting to cryptocurrency exchanges (Coinbase Pro and Bitfinex), recording limit order book and trade tick data, and storing this data in an Arctic Tickstore database (MongoDB). The main component is `recorder.py`, which serves as the entry point for starting the data recording process.

### 2. Data Processing Subsystem

The Data Processing subsystem transforms the raw market data into feature sets suitable for training reinforcement learning agents. The Simulator replays historical data from the database and extracts stationary features, which are then saved as CSV files for the learning environments to use.

### 3. Learning Environment Subsystem

The Learning Environment subsystem provides trading environments for the reinforcement learning agents to interact with. It extends OpenAI's Gym framework to create environments that simulate cryptocurrency trading. The main components include:

- Base trading environment (`base_env.py`)
- Specialized environments for different trading strategies:
  - Market Maker environment (`market_maker.py`) for limit order trading
  - Trend Following environment (`trend_following.py`) for market order trading
- Broker system (`broker.py`) for order management and position tracking
- Technical indicators for feature engineering

### 4. Reinforcement Learning Subsystem

The Reinforcement Learning subsystem implements the agents that learn trading strategies by interacting with the environments. The main components include:

- DQN Agent (`agent/dqn.py`) - An implementation of Deep Q-Network
- Experiment module (`experiment.py`) - Entry point for running training and evaluation

Sources: [README.md:57-78]()

## Component Architecture

The following diagram illustrates the key classes and their relationships within the crypto-rl system:

```mermaid
classDiagram
    class BaseEnvironment {
        +reset()
        +step(action)
        +render()
        +map_action_to_broker() abstract
    }
    
    class MarketMakerEnv {
        +map_action_to_broker(action)
        +_create_position_features()
    }
    
    class TrendFollowingEnv {
        +map_action_to_broker(action)
        +_create_position_features()
    }
    
    class Broker {
        +add(order)
        +remove(order)
        +flatten_inventory()
        +realized_pnl
        +get_unrealized_pnl()
    }
    
    class Position {
        +add(order)
        +remove(order)
    }
    
    class DQNAgent {
        +__init__(env, **kwargs)
        +create_model()
        +start()
    }
    
    class Indicator {
        <<abstract>>
        +step()
        +calculate()
        +value()
    }
    
    class DataPipeline {
        +get_data()
        +preprocess_data()
    }
    
    BaseEnvironment <|-- MarketMakerEnv
    BaseEnvironment <|-- TrendFollowingEnv
    Broker o-- Position
    BaseEnvironment --> Broker
    BaseEnvironment --> DataPipeline
    Indicator <|-- "Concrete Indicators"
    BaseEnvironment --> Indicator
    DQNAgent --> BaseEnvironment
```

Sources: [gym_trading/README.md:8-24](), [gym_trading/envs/README.md:10-47]()

### Key Components Explained

#### BaseEnvironment
The `BaseEnvironment` class serves as the foundation for all trading environments. It implements the standard OpenAI Gym interface (reset, step, render) and provides common functionality such as data loading, broker interaction, and reward calculation. This abstract class defines the `map_action_to_broker()` method that must be implemented by subclasses.

#### Trading Environments
- **MarketMakerEnv**: Implements a trading environment for limit orders, aimed at market making strategies. It translates agent actions into limit orders placed at various price levels.
- **TrendFollowingEnv**: Implements a trading environment for market orders, aimed at trend following strategies. It translates agent actions into market orders to capitalize on price movements.

#### Broker System
The `Broker` class manages orders, executions, and positions. It calculates realized and unrealized PnL and maintains the agent's inventory. The `Position` class tracks individual positions and their associated orders.

#### Technical Indicators
The `Indicator` abstract class defines the interface for all technical indicators. Concrete indicator implementations calculate specific metrics that can be used as features for the trading environments.

#### Data Pipeline
The `DataPipeline` class handles loading and preprocessing trading data from CSV files exported by the Simulator. It converts raw data into normalized observations suitable for the agent.

#### DQN Agent
The `DQNAgent` class implements the Deep Q-Network algorithm. It creates a neural network model, interacts with the environment, and learns trading strategies through experience.

Sources: [gym_trading/envs/README.md:10-47]()

## Interaction Flow

The following sequence diagram illustrates how the different components interact during the training process:

```mermaid
sequenceDiagram
    participant "Experiment" as Exp
    participant "DQNAgent" as Agent
    participant "BaseEnvironment" as Env
    participant "Broker" as Broker
    participant "DataPipeline" as Data
    
    Exp->>Data: Load and preprocess data
    Data-->>Exp: Return preprocessed data
    Exp->>Env: Initialize with data
    Env->>Broker: Initialize
    Exp->>Agent: Create with environment
    
    loop Training iterations
        Exp->>Agent: Start training
        
        loop Episodes
            Agent->>Env: Reset environment
            Env->>Data: Get initial observation
            Data-->>Env: Return initial observation
            Env-->>Agent: Return initial observation
            
            loop Steps
                Agent->>Agent: Select action
                Agent->>Env: step(action)
                Env->>Broker: map_action_to_broker(action)
                Broker->>Broker: Process order
                Broker-->>Env: Return execution results
                Env->>Env: Calculate reward
                Env-->>Agent: Return (observation, reward, done, info)
                Agent->>Agent: Update Q-network
            end
        end
        
        Agent-->>Exp: Return training results
    end
```

Sources: [README.md:170-183](), [gym_trading/envs/README.md:10-47]()

## Data Structures

The system uses several key data structures to represent trading concepts:

### Order Structure
Orders represent instructions to buy or sell assets. They contain information such as:
- Symbol (e.g., 'BTC-USD')
- Side (buy or sell)
- Price (for limit orders)
- Quantity
- Order type (market or limit)

### Observation Space
The observation space consists of:
1. Limit order book features (normalized)
2. Technical indicator values
3. Position features (current inventory, unrealized PnL)

### Action Space
The action space depends on the environment:
- **MarketMakerEnv**: Actions represent placing limit orders at different price levels
- **TrendFollowingEnv**: Actions represent market orders (buy, sell, hold)

### Reward Structure
The system supports multiple reward functions:
1. Default: Inventory count * change in midpoint price returns
2. Default with fills: Default + closed trade PnL
3. Realized PnL: Change in realized PnL between time steps
4. Differential Sharpe ratio: Risk-adjusted returns
5. Asymmetrical: Enhanced default with additional rewards for favorable executions
6. Trade completion: Rewards for completing round-trip trades

Sources: [gym_trading/envs/README.md:15-27]()

## Configuration and Deployment

The system is configured through the `configurations.py` file, which defines constants such as:
- The cryptocurrency basket to trade
- Snapshot rate for data recording
- Database connection parameters

Deployment typically follows these steps:
1. Record data using `recorder.py`
2. Replay data and export features using the Simulator
3. Train agents using `experiment.py`

Sources: [README.md:97-145](), [README.md:170-183]()

## Integration Points

The system has several key integration points:
1. **Exchange APIs**: The Data Collection subsystem connects to Coinbase Pro and Bitfinex APIs
2. **Database**: Arctic Tickstore (MongoDB) stores the raw market data
3. **OpenAI Gym**: The trading environments extend the OpenAI Gym framework
4. **Keras-RL**: The DQN agent leverages the Keras-RL library for reinforcement learning

Sources: [README.md:31-54]()

---

