# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose

This document details the step-by-step process for installing and configuring the Crypto-RL toolkit. It focuses on setting up the environment necessary for recording cryptocurrency market data, processing historical data, and training reinforcement learning agents. For information about the overall project architecture, see [System Architecture](#2).

## Prerequisites

Before installing Crypto-RL, ensure you have the following prerequisites:

1. **Operating System**: Ubuntu 18+ (recommended)
2. **Python**: Python 3.6+ installed
3. **MongoDB**: Installed and running (required for Arctic Tickstore)
4. **Git**: For cloning the repository

Sources: [README.md:227-229]()

## Installation Process

### Installation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment"]
    B --> C["Activate Virtual Environment"]
    C --> D["Install Core Dependencies"]
    D --> E["Install Arctic Database"]
    E --> F["Install Keras-RL Dependencies"]
    F --> G["Install Crypto-RL Package"]
```

### Step 1: Clone the Repository

```bash
git clone https://github.com/sadighian/crypto-rl.git
cd crypto-rl
```

Sources: [README.md:101-103]()

### Step 2: Create and Activate a Virtual Environment

```bash
python3 -m venv ./venv
source venv/bin/activate
```

Sources: [README.md:106-109]()

### Step 3: Install Machine Learning Dependencies

The DQN agent requires TensorFlow and Keras-RL, which must be installed separately:

```bash
pip3 install Keras==2.2.4 Keras-Applications==1.0.7 Keras-Preprocessing==1.0.9 keras-rl==0.4.2
pip3 install tensorboard==1.13.1 tensorflow-estimator==1.13.0 tensorflow-gpu==1.13.1
```

Sources: [README.md:112-113]()

### Step 4: Install Arctic Database

Arctic is a high-performance timeseries database built on MongoDB:

```bash
pip3 install git+https://github.com/manahl/arctic.git
```

Sources: [README.md:116]()

### Step 5: Install the Crypto-RL Package

Install the project in development mode:

```bash
pip3 install -e .
```

This command executes `setup.py`, which installs all the required dependencies listed in `requirements.txt` and makes the project modules available for import.

Sources: [README.md:119](), [setup.py:13-20]()

## System Dependency Structure

```mermaid
graph TD
    subgraph "Core Dependencies"
        numpy["numpy"]
        pandas["pandas"]
        matplotlib["matplotlib"]
        sklearn["scikit-learn"]
        gym["gym"]
        sortedcontainers["sortedcontainers"]
    end
    
    subgraph "Database"
        pymongo["pymongo"]
        arctic["Arctic"]
    end
    
    subgraph "Deep Learning"
        tf["tensorflow-gpu 1.13.1"]
        keras["Keras 2.2.4"]
        kerasrl["keras-rl 0.4.2"]
    end
    
    subgraph "Networking"
        requests["requests"]
        websockets["websockets"]
    end
    
    subgraph "Project Modules"
        recorder["recorder.py"]
        data_recorder["data_recorder/"]
        gym_trading["gym_trading/"]
        agent["agent/"]
        indicators["indicators/"]
        experiment["experiment.py"]
    end
    
    numpy --> data_recorder
    numpy --> gym_trading
    numpy --> agent
    numpy --> indicators
    
    pandas --> data_recorder
    pandas --> gym_trading
    
    gym --> gym_trading
    
    pymongo --> data_recorder
    arctic --> data_recorder
    
    tf --> agent
    keras --> agent
    kerasrl --> agent
    
    requests --> data_recorder
    websockets --> recorder
    websockets --> data_recorder
    
    sortedcontainers --> data_recorder
```

Sources: [requirements.txt:1-16](), [README.md:32-54](), [setup.py:13-20]()

## Configuration

After installing Crypto-RL, you need to configure it for your specific use case.

### Configuring Data Recording

Edit the `configurations.py` file to define the cryptocurrencies you want to record from exchanges:

```python
# Example configuration
SNAPSHOT_RATE = 5  # Take snapshots every 5 seconds
BASKET = [('BTC-USD', 'tBTCUSD'),  # (Coinbase format, Bitfinex format)
         ('ETH-USD', 'tETHUSD'),
         ('LTC-USD', 'tLTCUSD')]
RECORD_DATA = True
```

Key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| SNAPSHOT_RATE | Frequency of order book snapshots (seconds) | 5 |
| BASKET | Trading pairs to record [(Coinbase, Bitfinex), ...] | Multiple pairs |
| RECORD_DATA | Whether to record data to database | True |

Sources: [README.md:124-136]()

### Configuring Experiments

When running experiments with the DQN agent, you can adjust parameters through command line arguments:

```bash
python3 experiment.py --window_size=50 --weights=False --fitting_file=your_data_file.csv.zip
```

Key experiment parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| --window_size | Observation window size for agent | 50 |
| --weights | Whether to load existing weights | False |
| --fitting_file | CSV file with training data | Required |

Sources: [README.md:180-183]()

## Verification

To verify your installation is working correctly, follow these steps:

### 1. Test Data Recording

Start recording data from exchanges:

```bash
python3 recorder.py
```

This connects to Coinbase and Bitfinex and records limit order book data to your MongoDB database.

Sources: [README.md:142-144]()

### 2. Test Data Replay and Feature Extraction

After recording data, export the features necessary for training:

```bash
python3 data_recorder/tests/test_extract_features.py
```

This will generate a compressed CSV file in the `data_recorder/database/data_exports/` directory.

Sources: [README.md:166-168]()

### 3. Test Agent Training

Finally, test agent training using the exported data:

```bash
python3 experiment.py --window_size=50 --weights=False --fitting_file=data_recorder/database/data_exports/your_data_file.csv.zip
```

Replace `your_data_file.csv.zip` with your actual exported data file.

Sources: [README.md:180-183]()

## Data Flow After Installation

The following diagram illustrates how data flows through the system components after installation:

```mermaid
flowchart LR
    subgraph "1. Data Collection"
        Exchange["Cryptocurrency Exchanges"]
        Recorder["recorder.py"]
        MongoDB["Arctic Tickstore (MongoDB)"]
    end
    
    subgraph "2. Feature Extraction"
        Simulator["data_recorder/simulator.py"]
        FeatureCSV["CSV Feature Files"]
    end
    
    subgraph "3. Training Environment"
        GymEnv["gym_trading Environments"]
        Agent["DQN Agent"]
    end
    
    Exchange --> Recorder
    Recorder --> MongoDB
    MongoDB --> Simulator
    Simulator --> FeatureCSV
    FeatureCSV --> GymEnv
    GymEnv <--> Agent
```

Sources: [README.md:15-23]()

## Troubleshooting

If you encounter issues during installation or setup:

1. **MongoDB Connection Issues**
   - Verify MongoDB is running: `sudo systemctl status mongodb`
   - Check MongoDB connection: `mongo --eval "db.version()"`

2. **Package Installation Failures**
   - Ensure you're in the virtual environment
   - Update pip: `pip install --upgrade pip`
   - Install packages individually to isolate failures

3. **Import Errors**
   - Check if the package was installed correctly: `pip list | grep crypto-rl`
   - Verify that all dependencies are installed: `pip freeze`

4. **Data Recording Issues**
   - Check your internet connection
   - Verify exchange API endpoints are accessible

Sources: [README.md:225-229]()

## Next Steps

After completing installation and setup, you can:

- Learn about the [Data Recording](#3) system
- Explore the [Trading Environments](#4) available
- Understand the [Reinforcement Learning Agents](#6) implementation
- Set up your own [Experiments](#7)

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document outlines the organization of the Crypto-RL codebase, describing the main directories, packages, and key files. It provides a map of the project's architecture to help developers understand where specific functionality resides. For a broader conceptual overview of how these components work together, see [System Architecture](#2).

Sources: [README.md:57-79]()

## Directory Structure

The Crypto-RL project is organized into several core packages and key files:

```mermaid
graph TD
    Root["crypto-rl/"]
    Agent["agent/"]
    DataRecorder["data_recorder/"]
    GymTrading["gym_trading/"]
    Indicators["indicators/"]
    DesignPatterns["design-patterns/"]
    Venv["venv/"]
    Experiment["experiment.py"]
    Recorder["recorder.py"]
    Config["configurations.py"]
    Requirements["requirements.txt"]
    Setup["setup.py"]
    
    Root --> Agent
    Root --> DataRecorder
    Root --> GymTrading
    Root --> Indicators
    Root --> DesignPatterns
    Root --> Venv
    Root --> Experiment
    Root --> Recorder
    Root --> Config
    Root --> Requirements
    Root --> Setup
```

Sources: [README.md:57-79](), [setup.py:13-20]()

## Core Packages

Crypto-RL consists of four main packages, each handling a specific aspect of the reinforcement learning system for cryptocurrency trading:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `agent/` | RL algorithm implementations | DQN Agent |
| `data_recorder/` | Tools for LOB data | Recorder, Database, Simulator |
| `gym_trading/` | Extended OpenAI Gym environments | Base Environment, Market Maker, Trend Following |
| `indicators/` | O(1) technical indicators | Indicator base class, RSI, TnS |

Sources: [README.md:57-79](), [setup.py:13-20]()

## Package Details

### Agent Package

The `agent` package contains reinforcement learning algorithm implementations, such as the DQN (Deep Q-Network) agent referenced in the experiment file. The agent components interact with the gym environments to learn trading strategies.

```mermaid
classDiagram
    class DQNAgent {
        -env
        -model
        -weights_path
        +create_model()
        +start()
    }
    
    note for DQNAgent "Main agent class that interacts with trading environments"
```

Sources: [README.md:61-62](), [.gitignore:13-16]()

### Data Recorder Package

The `data_recorder` package provides tools to connect to cryptocurrency exchanges, download and store limit order book (LOB) data, and later retrieve and process this data.

```mermaid
graph TD
    Recorder["Recorder"] --> Exchange["Exchange Connections"]
    Recorder --> ArcticStore["Arctic Tickstore (MongoDB)"]
    ArcticStore --> Simulator["Simulator"]
    Simulator --> Features["CSV Feature Files"]
    
    subgraph "data_recorder package"
        Recorder
        Exchange
        ArcticStore
        Simulator
        Features
    end
```

Sources: [README.md:63-64]()

### Gym Trading Package

The `gym_trading` package extends OpenAI's Gym framework to create environments specific to cryptocurrency trading. It includes environments for different trading strategies and utilities for managing orders, positions, and visualizations.

```mermaid
graph TD
    subgraph "gym_trading package"
        subgraph "envs/"
            BaseEnv["BaseEnvironment"]
            MarketMaker["MarketMaker"]
            TrendFollowing["TrendFollowing"]
            BaseEnv --> MarketMaker
            BaseEnv --> TrendFollowing
        end
        
        subgraph "utils/"
            Broker["Broker"]
            Position["Position"]
            Order["Order"]
            Render["render_env.py"]
            Plot["plot_history.py"]
            Reward["reward.py"]
            Stats["statistics.py"]
            DataPipeline["data_pipeline.py"]
        end
        
        BaseEnv --> Broker
        Broker --> Position
        Position --> Order
    end
```

Sources: [gym_trading/README.md:1-27](), [gym_trading/envs/README.md:1-47]()

### Indicators Package

The `indicators` package implements technical indicators used for feature engineering in trading strategies. These indicators are implemented with O(1) time complexity for efficiency.

```mermaid
classDiagram
    class Indicator {
        <<abstract>>
        +step()
        +calculate()
        +value()
    }
    
    class RSI {
        +step(price)
        +calculate()
    }
    
    class TnS {
        +step(buys, sells)
        +calculate()
    }
    
    Indicator <|-- RSI
    Indicator <|-- TnS
```

Sources: [README.md:67-68]()

## Entry Points

The project has two main entry points:

1. **recorder.py** - Entry point for starting the data recording process that captures limit order book data from cryptocurrency exchanges.
2. **experiment.py** - Entry point for running reinforcement learning experiments, including agent training and evaluation.

Sources: [README.md:73-75]()

## Configuration and Setup

- **configurations.py** - Contains constants used throughout the project, such as exchange settings and data recording parameters.
- **requirements.txt** - Lists the project dependencies.
- **setup.py** - Installation script that installs the extended gym environment and other packages.

Sources: [README.md:75-78](), [requirements.txt:1-16](), [setup.py:1-20]()

## System Components Interaction

The following diagram illustrates how the various components of the system interact with each other during the typical workflow of data collection, processing, and agent training:

```mermaid
flowchart LR
    subgraph "Data Collection"
        Recorder["recorder.py"]
        DB[(Arctic Tickstore)]
        Exchanges["Cryptocurrency Exchanges"]
        Exchanges --> Recorder
        Recorder --> DB
    end
    
    subgraph "Data Processing"
        Simulator["Simulator"]
        Features["CSV Feature Files"]
        DB --> Simulator
        Simulator --> Features
    end
    
    subgraph "Learning Environment"
        DataPipeline["data_pipeline.py"]
        TradingEnv["BaseEnvironment"]
        MarketMaker["MarketMaker"]
        TrendFollowing["TrendFollowing"]
        Broker["Broker"]
        
        Features --> DataPipeline
        DataPipeline --> TradingEnv
        TradingEnv --> MarketMaker
        TradingEnv --> TrendFollowing
        TradingEnv --> Broker
    end
    
    subgraph "Agent Training"
        Agent["DQNAgent"]
        Experiment["experiment.py"]
        Weights["Model Weights"]
        
        TradingEnv --> Experiment
        Experiment --> Agent
        Agent --> Weights
        Agent --> TradingEnv
    end
```

Sources: [README.md:57-79](), [gym_trading/README.md:1-27](), [gym_trading/envs/README.md:1-47]()

## Implementation Patterns

Different branches of the project implement different patterns for persisting data:

- **FULL branch** - Foundation for a fully automated trading system with parallel processing, persisting streaming tick data into an Arctic Tick Store.
- **LIGHT WEIGHT branch** - More efficient data recording with all websocket connections made from a single process.
- **ORDER BOOK SNAPSHOT branch** - Takes snapshots of the limit order book at intervals instead of recording streaming ticks.
- **MONGO INTEGRATION branch** - Uses standard MongoDB instead of Arctic for benchmarking purposes.

Sources: [README.md:201-222]()

---

# Page: System Architecture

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

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_recorder/connector_components/price_level.py](data_recorder/connector_components/price_level.py)
- [data_recorder/database/README.md](data_recorder/database/README.md)
- [data_recorder/database/simulator.py](data_recorder/database/simulator.py)
- [data_recorder/database/viz.py](data_recorder/database/viz.py)
- [indicators/__init__.py](indicators/__init__.py)
- [recorder.py](recorder.py)

</details>



## Purpose and Scope

This document describes the complete data flow within the crypto-rl system, from initial data collection at cryptocurrency exchanges through to agent training. It covers how market data is recorded, stored, processed, and ultimately used for training reinforcement learning agents. For information about the overall system architecture, see [System Architecture](#2).

## Data Flow Overview

The crypto-rl system follows a pipeline architecture where data flows through several distinct stages:

```mermaid
flowchart LR
    subgraph "1. Data Recording"
        RC["recorder.py<br>Recorder"]
        CB["CoinbaseClient"]
        BF["BitfinexClient"]
        CB --> RC
        BF --> RC
        RC --> DB[(Arctic<br>Tickstore)]
    end
    
    subgraph "2. Feature Extraction"
        SM["simulator.py<br>Simulator"]
        DB --> SM
        SM --> Features[("CSV Files<br>Features")]
    end
    
    subgraph "3. Environment Setup"
        Features --> Env["gym_trading<br>Environments"]
    end
    
    subgraph "4. Agent Training"
        Env --> Agent["agent/dqn.py<br>DQN Agent"]
        Agent --> Env
        Agent --> Weights[("Model<br>Weights")]
    end
    
    subgraph "5. Evaluation"
        EXP["experiment.py"]
        Env --> EXP
        Agent --> EXP
        EXP --> Results[("Performance<br>Metrics")]
    end
```

Sources: [README.md:16-22](), [recorder.py:12-46](), [data_recorder/database/simulator.py:60-139]()

## 1. Data Recording

The data recording process is the first stage of the data flow pipeline, responsible for capturing limit order book (LOB) data from cryptocurrency exchanges.

### 1.1 Recording Process

```mermaid
sequenceDiagram
    participant RP as "Recorder Process"
    participant CB as "CoinbaseClient"
    participant BF as "BitfinexClient"
    participant CBLOB as "CoinbaseOrderBook"
    participant BFLOB as "BitfinexOrderBook"
    participant DB as "Arctic Tickstore"
    
    Note over RP,DB: Starting Recording
    
    RP->>CB: start()
    RP->>BF: start()
    
    RP->>RP: timer_worker()
    
    CB->>CBLOB: subscribe()
    BF->>BFLOB: subscribe()
    
    loop Every SNAPSHOT_RATE seconds
        RP->>CB: Check if book warmed up
        RP->>BF: Check if book warmed up
        
        alt Both books warmed up
            CBLOB->>CBLOB: render_book()
            BFLOB->>BFLOB: render_book()
            CBLOB->>DB: new_tick()
            BFLOB->>DB: new_tick()
        end
    end
```

Sources: [recorder.py:28-113]()

The recording process follows these steps:

1. The `main()` function in [recorder.py:116-121]() creates a `Recorder` instance for each pair of instruments defined in the `BASKET` configuration.

2. Each `Recorder` process initializes clients for both Coinbase and Bitfinex exchanges:
   ```python
   self.workers[coinbase] = CoinbaseClient(sym=coinbase)
   self.workers[bitfinex] = BitfinexClient(sym=bitfinex)
   ```

3. The clients connect to their respective exchanges asynchronously using websockets and begin receiving market data.

4. Every `SNAPSHOT_RATE` seconds (defined in configurations.py), the `timer_worker` method is called to capture snapshots of the limit order books:
   ```python
   if coinbaseClient.book.done_warming_up & bitfinexClient.book.done_warming_up:
       _ = coinbaseClient.book.render_book()
       _ = bitfinexClient.book.render_book()
   ```

5. The `render_book()` method returns the current state of the LOB, which is then stored in the database through the `new_tick()` method.

Sources: [recorder.py:28-114]()

### 1.2 Data Structure

The data recorded from the exchanges includes:

| Data Type | Description | Source |
|-----------|-------------|--------|
| Limit Orders | Orders with specific price and quantity | Exchange websocket feeds |
| Market Orders | Orders executed at market price | Exchange websocket feeds |
| Cancellations | Removed limit orders | Exchange websocket feeds |
| Trades | Executed transactions | Exchange websocket feeds |

The recorded data captures the complete state of the limit order book at each timestamp, including order flow metrics that track the volume of limit orders, market orders, and cancellations.

Each price level in the limit order book is managed by the `PriceLevel` class, which tracks various order flow metrics:

```mermaid
classDiagram
    class PriceLevel {
        +float _price
        +float _quantity
        +int _count
        +float _notional
        +float _limit_notional
        +float _market_notional
        +float _cancel_notional
        +add_quantity()
        +remove_quantity()
        +add_limit()
        +add_market()
        +add_cancel()
        +clear_trackers()
    }
```

Sources: [data_recorder/connector_components/price_level.py:1-205]()

## 2. Data Storage and Retrieval

### 2.1 Database Architecture

The system uses Arctic, a high-performance DataFrame database built on MongoDB, for storing the tick data:

```mermaid
flowchart TD
    Recorder["recorder.py<br>Recorder"] -->|"new_tick()"| DB["Database"]
    DB -->|"store_data()"| Arctic[(Arctic<br>Tickstore)]
    Arctic -->|"get_tick_history(query)"| Simulator["simulator.py<br>Simulator"]
```

Sources: [data_recorder/database/README.md:1-24]()

### 2.2 Data Retrieval Process

To extract historical data from the database for feature engineering:

1. A query is defined specifying the cryptocurrency pair(s) and date range:
   ```python
   query = {
       'ccy': ['BTC-USD', 'tBTCUSD'],
       'start_date': 20190406,
       'end_date': 20190407
   }
   ```

2. The `Simulator` class retrieves the data using the `get_orderbook_snapshot_history()` method:
   ```python
   tick_history = self.db.get_tick_history(query=query)
   ```

3. The method processes the raw tick data and reconstructs the limit order book state at regular intervals defined by `SNAPSHOT_RATE_IN_MICROSECONDS`.

Sources: [data_recorder/database/simulator.py:139-283](), [data_recorder/database/README.md:25-52]()

## 3. Feature Extraction

The feature extraction process transforms raw tick data into a format suitable for reinforcement learning.

### 3.1 Simulation Process

```mermaid
flowchart TD
    Query[("Query Parameters<br>ccy, date range")]
    DB[(Arctic<br>Tickstore)]
    Simulator["simulator.py<br>Simulator"]
    OrderBook["OrderBook<br>CoinbaseOrderBook/BitfinexOrderBook"]
    Features[("CSV Files<br>Features")]
    
    Query --> Simulator
    DB -->|"get_tick_history()"| Simulator
    Simulator -->|"get_orderbook_from_symbol()"| OrderBook
    Simulator -->|"loop through ticks"| OrderBook
    OrderBook -->|"new_tick()"| OrderBook
    OrderBook -->|"render_book()"| Simulator
    Simulator -->|"export_to_csv()"| Features
```

Sources: [data_recorder/database/simulator.py:139-309]()

The feature extraction follows these steps:

1. The `Simulator.extract_features()` method is called with a query specifying the cryptocurrency and date range.

2. The simulator retrieves historical tick data using `get_tick_history()`.

3. For each tick in the history:
   - The order book is updated with `new_tick()`
   - At regular intervals (based on `SNAPSHOT_RATE_IN_MICROSECONDS`), a snapshot of the order book is taken using `render_book()`
   - The snapshot contains features derived from the current state of the limit order book

4. The features are collected into a DataFrame and exported to compressed CSV files:
   ```python
   self.export_to_csv(
       tmp, filename='{}_{}'.format(query['ccy'][0], date), compress=True)
   ```

Sources: [data_recorder/database/simulator.py:285-308]()

### 3.2 Feature Set

The feature set includes various metrics derived from the limit order book:

| Feature Type | Description | Examples |
|--------------|-------------|----------|
| Price Levels | Distances of bid/ask levels from midpoint | bid_distance_0, ask_distance_1 |
| Order Volume | Quantity at each price level | bid_quantity_0, ask_quantity_1 |
| Order Flow | Tracking of limit/market/cancel orders | bid_limit_notional_0, ask_cancel_notional_0 |
| Midpoint Price | Current midpoint price | midpoint |
| Transaction Indicators | Buy/sell transaction markers | buys, sells |

Sources: [data_recorder/database/viz.py:7-186]()

## 4. Data Pipeline to Environment

After feature extraction, the data is structured for use in the reinforcement learning environment:

```mermaid
sequenceDiagram
    participant CSV as "CSV Feature Files"
    participant DP as "DataPipeline"
    participant ENV as "Trading Environment"
    participant IND as "Indicators"
    participant BRK as "Broker"
    
    Note over CSV,BRK: Environment Setup
    
    ENV->>CSV: Load features
    CSV->>DP: Read data
    DP->>ENV: Provide observations
    
    ENV->>IND: Initialize indicators
    ENV->>BRK: Initialize broker
    
    Note over CSV,BRK: Training Loop
    
    loop For each step
        DP->>ENV: Next observation
        ENV->>IND: Update indicators
        ENV->>BRK: Update state
    end
```

Sources: [indicators/__init__.py:1-4]()

The extracted feature data is used to create observations for the reinforcement learning environment:

1. The CSV feature files are loaded and processed by a data pipeline.
2. The trading environment (derived from OpenAI Gym) uses this data to create observations.
3. Technical indicators (like RSI, TnS) are updated based on the new data.
4. The broker system is updated with the latest market state.

## 5. Agent-Environment Interaction

The final stage of the data flow involves the interaction between the reinforcement learning agent and the trading environment:

```mermaid
flowchart TD
    Features[("CSV Files<br>Features")]
    Environment["gym_trading<br>Environment"]
    Agent["agent/dqn.py<br>DQN Agent"]
    Broker["Broker"]
    
    Features -->|"Load data"| Environment
    Environment -->|"observation"| Agent
    Agent -->|"action"| Environment
    Environment -->|"map_action_to_broker()"| Broker
    Broker -->|"execute_order()"| Broker
    Broker -->|"result"| Environment
    Environment -->|"reward"| Agent
```

Sources: [README.md:85-88]()

This interaction follows these steps:

1. The environment loads feature data from the CSV files generated by the simulator.
2. The environment provides an observation to the agent.
3. The agent selects an action based on the observation.
4. The environment maps the action to a broker command using `map_action_to_broker()`.
5. The broker executes the order and updates its state.
6. The environment calculates a reward based on the result.
7. The agent receives the reward and updates its policy.

## Summary

The data flow in the crypto-rl system encompasses a complete pipeline from raw market data collection to agent training:

1. **Data Recording**: The `Recorder` class connects to cryptocurrency exchanges and records limit order book data.
2. **Data Storage**: The recorded data is stored in an Arctic Tickstore database.
3. **Feature Extraction**: The `Simulator` class retrieves historical data and extracts features.
4. **Feature Export**: The features are exported to compressed CSV files.
5. **Environment Setup**: The trading environments use these features as input.
6. **Agent Training**: The agent interacts with the environment to learn trading strategies.

This pipeline ensures that the reinforcement learning agent has access to high-quality, properly processed market data for effective training.

---

# Page: Data Recording

# Data Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_recorder/bitfinex_connector/bitfinex_orderbook.py](data_recorder/bitfinex_connector/bitfinex_orderbook.py)
- [data_recorder/coinbase_connector/coinbase_orderbook.py](data_recorder/coinbase_connector/coinbase_orderbook.py)
- [data_recorder/connector_components/orderbook.py](data_recorder/connector_components/orderbook.py)
- [data_recorder/connector_components/price_level.py](data_recorder/connector_components/price_level.py)
- [data_recorder/database/database.py](data_recorder/database/database.py)
- [data_recorder/database/viz.py](data_recorder/database/viz.py)
- [data_recorder/tests/test_simulator.py](data_recorder/tests/test_simulator.py)
- [gym_trading/utils/position.py](gym_trading/utils/position.py)
- [recorder.py](recorder.py)

</details>



## Purpose and Scope

The Data Recording system in the crypto-rl repository is responsible for capturing, processing, and storing cryptocurrency market data. It connects to cryptocurrency exchanges (Coinbase Pro and Bitfinex), subscribes to their data feeds, records full limit order book (LOB) and trade tick data, and stores this information in an Arctic Tickstore database (MongoDB) for later use in training reinforcement learning agents.

This page focuses specifically on the data collection and storage aspects of the system. For information about replaying historical data and feature extraction, see [Simulator](#3.3).

Sources: [README.md:16-22]()

## System Architecture

The Data Recording system consists of several interconnected components that work together to collect and store market data from cryptocurrency exchanges.

### Component Overview

```mermaid
graph TD
    subgraph "Data Recording System"
        Recorder["Recorder Class"]
        CB["CoinbaseClient"]
        BF["BitfinexClient"]
        CBLOB["CoinbaseOrderBook"]
        BFLOB["BitfinexOrderBook"]
        DB["Database / Arctic"]
        Timer["Timer Worker"]
    end
    
    Recorder --> CB
    Recorder --> BF
    CB --> CBLOB
    BF --> BFLOB
    CBLOB --> DB
    BFLOB --> DB
    Recorder --> Timer
    Timer --> CBLOB
    Timer --> BFLOB
    
    subgraph "External Systems"
        CoinbasePro["Coinbase Pro API"]
        Bitfinex["Bitfinex API"]
    end
    
    CoinbasePro --> CB
    Bitfinex --> BF
```

The core components are:

1. **Recorder**: The main class responsible for initiating connections to exchanges and managing the overall recording process
2. **Exchange Clients**: CoinbaseClient and BitfinexClient that establish WebSocket connections to their respective exchanges
3. **Order Books**: CoinbaseOrderBook and BitfinexOrderBook that process incoming market data and maintain the state of the limit order book
4. **Database**: Handles connection to Arctic Tickstore and stores the market data
5. **Timer Worker**: A recurring timer that triggers snapshots of the order book at regular intervals

Sources: [recorder.py:12-47](), [data_recorder/connector_components/orderbook.py:14-39]()

## Data Recording Process

The data recording process follows a specific flow from connection establishment to data storage:

```mermaid
sequenceDiagram
    participant Recorder
    participant ExchangeClient
    participant OrderBook
    participant Database
    participant Exchange
    
    Recorder->>ExchangeClient: Initialize connection
    ExchangeClient->>OrderBook: Create order book
    OrderBook->>Database: Initialize database connection
    ExchangeClient->>Exchange: Subscribe to market data
    Exchange-->>ExchangeClient: Initial book snapshot
    ExchangeClient-->>OrderBook: Load book snapshot
    
    loop For each market data message
        Exchange-->>ExchangeClient: WebSocket message
        ExchangeClient-->>OrderBook: new_tick(msg)
        OrderBook->>OrderBook: Process and update book
        OrderBook->>Database: Store tick data
    end
    
    loop Every N seconds (SNAPSHOT_RATE)
        Recorder->>OrderBook: Timer worker trigger
        OrderBook->>OrderBook: render_book()
        Note over OrderBook: Snapshot of current LOB state
    end
```

### Initialization

1. The main entry point [recorder.py]() creates one `Recorder` instance for each currency pair defined in the `BASKET` configuration
2. Each `Recorder` initializes clients for Coinbase and Bitfinex
3. A timer is started that triggers at regular intervals (defined by `SNAPSHOT_RATE`)
4. Exchange clients establish WebSocket connections and subscribe to market data feeds

Sources: [recorder.py:12-47](), [recorder.py:116-121]()

### Market Data Processing

1. Incoming WebSocket messages from exchanges are processed by the respective exchange client
2. Messages are parsed and passed to the order book through the `new_tick()` method
3. The order book updates its internal state based on the message type:
   - For order additions, modifications, or cancellations, the order book is updated accordingly
   - For trades, the trade trackers record the notional value of the trade
4. Each message is also stored in the database

Sources: [data_recorder/coinbase_connector/coinbase_orderbook.py:98-209](), [data_recorder/bitfinex_connector/bitfinex_orderbook.py:15-138]()

### Regular Snapshots

The Timer Worker runs every N seconds (defined by `SNAPSHOT_RATE` in configurations.py) and performs the following tasks:

1. Checks if both order books (Coinbase and Bitfinex) have finished warming up
2. If both are ready, calls the `render_book()` method on each order book
3. `render_book()` captures the current state of the limit order book and produces a feature set that includes:
   - Midpoint price
   - Spread
   - Buy and sell trade notional values
   - Bid and ask price levels and volumes

This snapshot process allows for capturing the state of the order book at regular intervals, which can later be used for feature extraction and agent training.

Sources: [recorder.py:69-113](), [data_recorder/connector_components/orderbook.py:69-95]()

## Limit Order Book Structure

The Limit Order Book is a key data structure that tracks all open orders in the market. The system maintains separate order books for each exchange and currency pair.

```mermaid
graph TD
    subgraph "OrderBook Structure"
        MainBook["OrderBook Class"]
        Bids["Bids"]
        Asks["Asks"]
        BuyTracker["Buy Tracker"]
        SellTracker["Sell Tracker"]
    end
    
    MainBook --> Bids
    MainBook --> Asks
    MainBook --> BuyTracker
    MainBook --> SellTracker
    
    subgraph "Price Levels"
        PL1["PriceLevel 1"]
        PL2["PriceLevel 2"]
        PL3["PriceLevel n"]
    end
    
    Bids --> PL1
    Bids --> PL2
    Bids --> PL3
    
    subgraph "Price Level Attributes"
        Price["Price"]
        Quantity["Quantity"]
        Notional["Notional Value"]
        OrderFlow["Order Flow Metrics"]
    end
    
    PL1 --> Price
    PL1 --> Quantity
    PL1 --> Notional
    PL1 --> OrderFlow
```

### Order Book Components

1. **Bids and Asks**: Two separate collections of price levels for buy and sell orders
2. **Trade Trackers**: Track the total notional value of buy and sell trades
3. **Price Levels**: Each price level represents a price point in the order book and contains:
   - Price: The price of the level
   - Quantity: Total volume available at this price
   - Notional Value: Total value (price × quantity)
   - Order Flow Metrics: Counters for limit orders, market orders, and cancellations

Sources: [data_recorder/connector_components/orderbook.py:14-151](), [data_recorder/connector_components/price_level.py:1-204]()

## Database Storage

The system uses Arctic, a high-performance time series database built on MongoDB, to store the recorded market data.

```mermaid
graph TD
    subgraph "Database System"
        DB["Database Class"]
        Arctic["Arctic Tickstore"]
        BatchBuffer["Batch Buffer"]
    end
    
    DB --> Arctic
    DB --> BatchBuffer
    BatchBuffer --> Arctic
    
    subgraph "Data Records"
        Orders["Order Messages"]
        Trades["Trade Messages"]
        BookUpdates["Book Updates"]
        Snapshots["Book Snapshots"]
    end
    
    Orders --> BatchBuffer
    Trades --> BatchBuffer
    BookUpdates --> BatchBuffer
    Snapshots --> BatchBuffer
```

### Data Storage Process

1. The `Database` class initializes a connection to Arctic upon instantiation
2. Each incoming tick is passed to the `new_tick()` method
3. Ticks are accumulated in a list until `BATCH_SIZE` ticks are collected
4. The batch is then written to the Arctic Tickstore
5. The storage is organized by currency symbol

The stored data includes various types of messages:
- Order additions, modifications, and cancellations
- Trade executions
- Book snapshots and updates

Sources: [data_recorder/database/database.py:15-67]()

### Data Retrieval

The database also provides methods for retrieving historical data for replay or analysis:

1. `get_tick_history()`: Retrieves ticks for a specified currency and date range
2. `_query_arctic()`: Internal method that performs the actual query to Arctic

These methods are used by the [Simulator](#3.3) to replay historical data for feature extraction and agent training.

Sources: [data_recorder/database/database.py:68-135]()

## Configuration and Usage

### Configuration Options

The data recording system can be configured through the `configurations.py` file, which includes:

- `BASKET`: List of cryptocurrency pairs to record, with format `[(Coinbase_Instrument_Name, Bitfinex_Instrument_Name), ...]`
- `SNAPSHOT_RATE`: How often to take snapshots of the order book (in seconds)
- `RECORD_DATA`: Boolean flag to enable/disable data recording
- `BATCH_SIZE`: Number of ticks to accumulate before writing to the database

Example configuration:
```python
SNAPSHOT_RATE = 5  # Every 5 seconds
BASKET = [('BTC-USD', 'tBTCUSD'),
         ('ETH-USD', 'tETHUSD'),
         ('LTC-USD', 'tLTCUSD')]
RECORD_DATA = True
BATCH_SIZE = 1000
```

Sources: [README.md:124-136]()

### Starting the Recorder

To start recording data:

1. Ensure MongoDB and Arctic are installed and running
2. Configure the currency pairs in `configurations.py`
3. Run the recorder script:
   ```
   python recorder.py
   ```

The system will establish connections to the exchanges, begin recording market data, and store it in the Arctic Tickstore. It will continue running until manually stopped.

Sources: [README.md:142-144](), [recorder.py:116-128]()

## Extracting Features from Recorded Data

After data has been recorded, it can be processed to extract features for training reinforcement learning agents. This is done using the [Simulator](#3.3), which:

1. Queries the Arctic database for historical data
2. Replays the data to reconstruct the limit order book at each point in time
3. Extracts stationary features from the order book
4. Exports these features to compressed CSV files

Example of how to extract features from recorded data:
```python
from data_recorder.database.simulator import Simulator

sim = Simulator()
query = {
    'ccy': ['BTC-USD'],  # Parameter must be a list
    'start_date': 20190101,  # Parameter format for dates (YYYYMMDD)
    'end_date': 20190102,
}
sim.extract_features(query)
```

Sources: [data_recorder/tests/test_simulator.py:53-71]()

---

# Page: Recorder

# Recorder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_recorder/connector_components/price_level.py](data_recorder/connector_components/price_level.py)
- [data_recorder/database/viz.py](data_recorder/database/viz.py)
- [recorder.py](recorder.py)

</details>



## Purpose and Scope

The Recorder is a critical component in the crypto-rl system that connects to cryptocurrency exchanges and captures real-time market data. It serves as the first stage in the data flow pipeline, recording full limit order book (LOB) and trade tick data from Coinbase Pro and Bitfinex exchanges, which is then stored in an Arctic Tickstore database for later use.

This page details the architecture and functionality of the Recorder component, including how it connects to exchanges, captures market data, and prepares it for storage. For information about how this data is stored in the database, see [Database](#3.2). For details on how the stored data is replayed and processed, see [Simulator](#3.3).

Sources: [README.md:15-22](), [recorder.py:1-11]()

## System Architecture

The Recorder is designed as a multi-process application that connects to cryptocurrency exchanges and captures market data at regular intervals.

### Component Overview

```mermaid
flowchart TD
    subgraph "Recorder System"
        RC["Recorder"]
        TW["Timer Worker"]
        LOB["Limit Order Books"]
    end
    
    subgraph "Exchange Connectors"
        CBC["CoinbaseClient"]
        BFC["BitfinexClient"]
    end
    
    subgraph "External Systems"
        CB["Coinbase Exchange API"]
        BF["Bitfinex Exchange API"]
        DB[(Arctic Tickstore<br>MongoDB)]
    end
    
    RC -- "creates" --> CBC
    RC -- "creates" --> BFC
    RC -- "schedules" --> TW
    
    CBC -- "builds" --> LOB
    BFC -- "builds" --> LOB
    
    TW -- "snapshots" --> LOB
    
    CBC -- "connects to" --> CB
    BFC -- "connects to" --> BF
    
    TW -- "stores data" --> DB
```

The Recorder system consists of:
1. **Recorder Process**: Initializes exchange connections and manages data collection
2. **Exchange Clients**: Connect to specific exchanges (Coinbase and Bitfinex)
3. **Timer Worker**: Scheduled task that captures snapshots at regular intervals
4. **Limit Order Books**: In-memory representations of exchange order books

Sources: [recorder.py:12-28](), [README.md:57-70]()

### Process Architecture

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant RP as Recorder Process
    participant CB as CoinbaseClient
    participant BF as BitfinexClient
    participant TW as Timer Worker
    participant DB as Arctic Tickstore

    Main->>Main: Load configuration
    Main->>RP: Create and start Recorder for each symbol pair
    RP->>CB: Create and start client
    RP->>BF: Create and start client
    RP->>TW: Schedule timer (every SNAPSHOT_RATE seconds)
    
    loop For each exchange
        RP->>CB: Subscribe to market data
        RP->>BF: Subscribe to market data
    end
    
    loop Every SNAPSHOT_RATE seconds
        TW->>CB: Check if book is warmed up
        TW->>BF: Check if book is warmed up
        
        alt Both books warmed up
            TW->>CB: Render book
            TW->>BF: Render book
            TW->>DB: Store snapshot data
        else Only one book warmed up
            TW->>TW: Render available book only
        else Neither book warmed up
            TW->>TW: Log warming up message
        end
    end
```

This diagram illustrates how the Recorder process orchestrates data collection:
1. The main process creates Recorder instances for each symbol pair
2. Each Recorder creates clients for both exchanges
3. The Timer Worker runs at regular intervals to capture snapshots
4. Snapshots are only taken once the order books are properly initialized ("warmed up")

Sources: [recorder.py:28-68](), [recorder.py:69-113]()

## Implementation Details

### Recorder Class

The `Recorder` class is implemented as a subclass of `Process` from the Python `multiprocessing` module, allowing it to run as a separate process for each symbol pair.

```mermaid
classDiagram
    class Process {
        +run()
        +start()
        +join()
    }
    
    class Recorder {
        -symbols
        -timer_frequency
        -workers
        -current_time
        -daemon
        +__init__(symbols)
        +run()
        +timer_worker(coinbaseClient, bitfinexClient)
    }
    
    class CoinbaseClient {
        +book
        +sym
        +start()
        +subscribe()
    }
    
    class BitfinexClient {
        +book
        +sym
        +start()
        +subscribe()
    }
    
    Process <|-- Recorder
    Recorder o-- CoinbaseClient
    Recorder o-- BitfinexClient
```

The Recorder class has these key components:
- Constructor initializes with a symbols parameter representing cryptocurrency pairs
- `run()` method establishes connections to exchanges and sets up the timer
- `timer_worker()` method is called at regular intervals to capture snapshots

Sources: [recorder.py:12-27](), [recorder.py:28-67]()

### Data Capture Process

The Recorder captures data as follows:

1. **Initialization**: When started, the Recorder creates clients for both Coinbase and Bitfinex
2. **Connection**: Clients connect to exchange APIs and subscribe to market data
3. **Order Book Building**: Clients build in-memory limit order books from streaming data
4. **Snapshot Mechanism**: Timer Worker periodically (every `SNAPSHOT_RATE` seconds) captures the current state of the order books
5. **Storage**: The snapshot data is stored in the Arctic Tickstore database

The `timer_worker` method waits until both order books are "warmed up" (fully initialized) before taking snapshots. It also includes a placeholder where a trading model could be inserted for live trading.

Sources: [recorder.py:69-113](), [README.md:122-144]()

## Limit Order Book Structure

The Recorder builds and maintains limit order books for each exchange. These order books track not only prices and quantities but also order flow metrics.

```mermaid
classDiagram
    class PriceLevel {
        -_price
        -_quantity
        -_count
        -_notional
        -_limit_count
        -_limit_quantity
        -_limit_notional
        -_market_count
        -_market_quantity
        -_market_notional
        -_cancel_count
        -_cancel_quantity
        -_cancel_notional
        +price()
        +quantity()
        +notional()
        +limit_notional()
        +market_notional()
        +cancel_notional()
        +add_quantity()
        +remove_quantity()
        +clear_trackers()
    }
```

Each price level in the limit order book tracks:
- Core attributes (price, quantity, count, notional value)
- Order flow metrics (limit orders, market orders, cancellations)

When a snapshot is taken, these metrics provide a comprehensive view of the order book's state and recent activity.

Sources: [data_recorder/connector_components/price_level.py:1-205]()

## Visualization Capabilities

The Recorder system includes visualization capabilities for displaying limit order book data:

1. **LOB Level Visualization**: Displays limit order book levels relative to the midpoint price
2. **Transaction Visualization**: Shows buy and sell transactions overlaid on the price chart
3. **Order Flow Visualization**: Displays order flow imbalance metrics

These visualizations help understand the market data captured by the Recorder.

Sources: [data_recorder/database/viz.py:7-186]()

## Configuration

The Recorder is configured through parameters in `configurations.py`:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `SNAPSHOT_RATE` | Frequency of order book snapshots (seconds) | `5` (every 5 seconds) |
| `BASKET` | List of symbol pairs to record `[(Coinbase_Symbol, Bitfinex_Symbol),...]` | `[('BTC-USD', 'tBTCUSD'), ('ETH-USD', 'tETHUSD')]` |
| `RECORD_DATA` | Boolean flag to enable/disable data recording | `True` |

To configure the Recorder, edit these parameters before starting.

Sources: [README.md:124-137]()

## Usage

### Starting the Recorder

To start the Recorder:

1. Ensure MongoDB is running
2. Configure the symbol pairs and snapshot rate in `configurations.py`
3. Run the recorder:

```
python3 recorder.py
```

This will start a separate Recorder process for each symbol pair in the `BASKET` configuration.

Sources: [README.md:122-144](), [recorder.py:116-128]()

### Recording Flow

```mermaid
flowchart LR
    CFG["configurations.py<br>BASKET, SNAPSHOT_RATE"]
    REC["recorder.py<br>main()"]
    RP["Recorder Process<br>for each pair"]
    EXC["Exchange APIs<br>Coinbase & Bitfinex"]
    LOB["Limit Order Books<br>building in memory"]
    TW["Timer Worker<br>every SNAPSHOT_RATE seconds"]
    DB[(Arctic Tickstore<br>MongoDB)]
    
    CFG --> REC
    REC --> RP
    RP --> EXC
    EXC --> LOB
    RP --> TW
    TW --> LOB
    TW --> DB
```

The recording flow follows these steps:
1. Configuration defines which pairs to record and how often
2. Main process creates Recorder instances for each pair
3. Recorder connects to exchanges and builds order books
4. Timer Worker captures snapshots at regular intervals
5. Data is stored in the Arctic Tickstore database

Sources: [recorder.py:116-128](), [README.md:97-120]()

## Integration Points

The Recorder serves as the first stage in the data flow pipeline. The data captured by the Recorder is:

1. Stored in the Arctic Tickstore database
2. Later replayed by the Simulator component to extract features
3. Used to train reinforcement learning agents

The Recorder is designed to be extensible, with a placeholder in the `timer_worker` method where a trading model could be inserted for live trading.

Sources: [recorder.py:85-98](), [README.md:17-22]()

---

# Page: Database

# Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_recorder/bitfinex_connector/bitfinex_orderbook.py](data_recorder/bitfinex_connector/bitfinex_orderbook.py)
- [data_recorder/coinbase_connector/coinbase_orderbook.py](data_recorder/coinbase_connector/coinbase_orderbook.py)
- [data_recorder/connector_components/orderbook.py](data_recorder/connector_components/orderbook.py)
- [data_recorder/database/README.md](data_recorder/database/README.md)
- [data_recorder/database/database.py](data_recorder/database/database.py)
- [data_recorder/database/simulator.py](data_recorder/database/simulator.py)
- [data_recorder/tests/test_simulator.py](data_recorder/tests/test_simulator.py)
- [gym_trading/utils/position.py](gym_trading/utils/position.py)
- [indicators/__init__.py](indicators/__init__.py)

</details>



The Database system in crypto-rl serves as the data persistence layer for limit order book (LOB) data. It provides mechanisms for storing, querying, and replaying cryptocurrency market data from various exchanges. The system is built on MongoDB with Arctic Tickstore to efficiently store and retrieve time-series tick data, which is essential for training reinforcement learning agents with historical market information.

For information about recording live data from exchanges, see [Recorder](#3.1). For information about preparing data for feature extraction, see [Simulator](#3.3).

## 1. Database Architecture

The Database subsystem consists of the following primary components:

```mermaid
flowchart TB
    subgraph "Database Subsystem"
        DB["Database Class<br>- Handles persistence<br>- Manages connections<br>- Query interface"]
        Arctic[(Arctic Tickstore<br>MongoDB)]
        
        DB <--> Arctic
    end
    
    subgraph "Data Sources"
        CB[Coinbase Connector]
        BF[Bitfinex Connector]
    end
    
    subgraph "Data Processing"
        SIM["Simulator<br>- Replays historical data<br>- Generates LOB snapshots<br>- Exports to CSV"]
    end
    
    CB --> DB
    BF --> DB
    Arctic --> SIM
    SIM --> CSV[(CSV Feature Files)]
    
    classDef main stroke-width:2px;
    class DB,Arctic,SIM main;
```

The Database class serves as an interface to Arctic Tickstore (MongoDB), handling operations such as:
- Creating database connections
- Managing data batching
- Recording ticks from exchanges
- Querying historical data

Sources: [data_recorder/database/database.py](), [data_recorder/database/simulator.py]()

## 2. Database Class

The `Database` class provides the core functionality for data persistence and retrieval:

```mermaid
classDiagram
    class Database {
        +counter: int
        +data: list
        +tz: timezone
        +sym: str
        +exchange: str
        +recording: bool
        +db: Arctic
        +collection: TickStore
        +init_db_connection()
        +new_tick(msg: dict)
        +_query_arctic(ccy, start_date, end_date)
        +get_tick_history(query: dict)
    }
```

### 2.1 Key Methods

- **`init_db_connection()`**: Establishes connection to Arctic (MongoDB)
- **`new_tick(msg: dict)`**: Records an incoming market data tick
- **`get_tick_history(query: dict)`**: Retrieves historical tick data based on query parameters

### 2.2 Connection Management

The Database class initiates a connection to MongoDB upon instantiation:

```python
def init_db_connection(self) -> None:
    try:
        self.db = Arctic(MONGO_ENDPOINT)
        self.db.initialize_library(ARCTIC_NAME, lib_type=TICK_STORE)
        self.collection = self.db[ARCTIC_NAME]
    except PyMongoError as e:
        LOGGER.warn("Database.PyMongoError() --> {}".format(e))
```

Sources: [data_recorder/database/database.py:31-44]()

### 2.3 Data Recording

The Database employs batch processing for efficient data storage:

```python
def new_tick(self, msg: dict) -> None:
    if self.recording is False:
        return

    self.counter += 1
    msg['index'] = dt.now(tz=self.tz)
    msg['system_time'] = str(msg['index'])
    self.data.append(msg)
    if self.counter % BATCH_SIZE == 0:
        self.collection.write(self.sym, self.data)
        self.counter = 0
        self.data.clear()
```

When `BATCH_SIZE` messages are accumulated, they're written to Arctic in a single operation to minimize database overhead.

Sources: [data_recorder/database/database.py:45-66]()

## 3. Arctic Tickstore Integration

Arctic is a high-performance timeseries database built on MongoDB. The crypto-rl system uses Arctic's TickStore library type, which is specifically designed for storing and retrieving market tick data.

### 3.1 Data Query Process

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant DB as "Database Class"
    participant Arctic as "Arctic Tickstore"
    
    Client->>DB: get_tick_history(query)
    DB->>Arctic: read(symbol, date_range)
    Arctic-->>DB: cursor (DataFrame)
    
    Note over DB: Filter for LOB starting point
    
    DB->>DB: Find first 'load_book' message
    DB->>DB: Filter data from that point
    
    DB-->>Client: Filtered tick history
```

The `get_tick_history` method queries Arctic Tickstore and processes the results:

```python
def get_tick_history(self, query: dict) -> Union[pd.DataFrame, None]:
    assert self.recording is False, "RECORD_DATA must be set to FALSE to replay data"
    cursor = self._query_arctic(**query)
    if cursor is None:
        LOGGER.info('Nothing returned from Arctic for the query: %s' % str(query))
        return
    return cursor
```

The underlying `_query_arctic` method handles the specific query construction:

```python
def _query_arctic(self, ccy: str, start_date: int, end_date: int):
    cursor = self.collection.read(symbol=ccy,
                                 date_range=DateRange(start_date, end_date))
    # Filter ticks for appropriate starting point
    dates = np.unique(cursor.loc[cursor.type == 'load_book'].index.date)
    start_index = cursor.loc[((cursor.index.date == dates[0]) &
                             (cursor.type == 'load_book'))].index[-1]
    cursor = cursor.loc[cursor.index >= start_index]
    return cursor
```

Sources: [data_recorder/database/database.py:68-135]()

## 4. Simulator Class

The `Simulator` class works in conjunction with the `Database` class to replay historical data and extract features for reinforcement learning:

```mermaid
classDiagram
    class Simulator {
        +db: Database
        +__init__()
        +export_to_csv(data, filename, compress)
        +get_orderbook_snapshot_history(query)
        +extract_features(query)
        +get_ema_labels(features_list, ema_list, include_system_time)
    }
    
    class Database {
        +get_tick_history(query)
    }
    
    Simulator --> Database: uses
```

### 4.1 Key Methods

- **`get_orderbook_snapshot_history(query: dict)`**: Replays historical data and generates LOB snapshots
- **`extract_features(query: dict)`**: Creates and exports LOB data to CSV files
- **`export_to_csv(data: pd.DataFrame, filename: str, compress: bool)`**: Exports data to CSV, with optional compression

### 4.2 OrderBook Snapshot Generation

The `get_orderbook_snapshot_history` method is a core component of the Simulator, responsible for:

1. Querying historical data from the database
2. Reconstructing limit order books from tick data
3. Creating snapshots at regular intervals (controlled by `SNAPSHOT_RATE_IN_MICROSECONDS`)
4. Generating features for reinforcement learning

The snapshot process:

```mermaid
flowchart TD
    A["Query Historical Ticks"] --> B["Initialize OrderBook"]
    B --> C["Process Each Tick"]
    C --> D["Update OrderBook State"]
    D --> E{"Time for Snapshot?"}
    E -->|Yes| F["Create LOB Snapshot"]
    E -->|No| C
    F --> C
    C --> G["Export to DataFrame"]
```

Sources: [data_recorder/database/simulator.py:139-283]()

### 4.3 Feature Extraction

The `extract_features` method processes historical data and exports it as CSV files:

```python
def extract_features(self, query: dict) -> None:
    order_book_data = self.get_orderbook_snapshot_history(query=query)
    if order_book_data is not None:
        dates = order_book_data['system_time'].dt.date.unique()
        for date in dates[:]:
            tmp = order_book_data.loc[order_book_data['system_time'].dt.date == date]
            self.export_to_csv(
                tmp, filename='{}_{}'.format(query['ccy'][0], date), compress=True)
```

This method:
1. Retrieves order book snapshots using `get_orderbook_snapshot_history`
2. Splits the data by date
3. Exports each day's data to a separate CSV file

Sources: [data_recorder/database/simulator.py:285-308]()

## 5. Integration with Order Book Classes

The Database subsystem integrates with exchange-specific order book implementations:

```mermaid
classDiagram
    class OrderBook {
        <<abstract>>
        +db: Database
        +new_tick(msg: dict)
        +render_book() 
    }
    
    class CoinbaseOrderBook {
        +load_book()
        +new_tick(msg: dict)
    }
    
    class BitfinexOrderBook {
        +_load_book(book)
        +new_tick(msg: dict)
    }
    
    class Database {
        +new_tick(msg: dict)
    }
    
    OrderBook <|-- CoinbaseOrderBook
    OrderBook <|-- BitfinexOrderBook
    OrderBook --> Database
```

Each `OrderBook` instance maintains a `Database` instance to store ticks:

```python
def __init__(self, sym: str, exchange: str):
    self.db = Database(sym=sym, exchange=exchange)
    self.db.init_db_connection()
```

The `OrderBook` classes call `db.new_tick()` to record new data:

```python
def new_tick(self, msg: dict):
    # Process the tick
    # ...
    
    # Store the tick in the database
    self.db.new_tick(msg)
```

Sources: [data_recorder/connector_components/orderbook.py:14-150](), [data_recorder/bitfinex_connector/bitfinex_orderbook.py](), [data_recorder/coinbase_connector/coinbase_orderbook.py]()

## 6. Data Format and Structure

### 6.1 Tick Data Format

Tick data is stored as JSON-like documents with exchange-specific fields and common fields:

| Field | Description |
|-------|-------------|
| `type` | Message type (e.g., 'load_book', 'update', 'match') |
| `product_id` | Instrument identifier (e.g., 'BTC-USD') |
| `price` | Price level |
| `size` | Order/trade size |
| `side` | 'buy' or 'sell' |
| `sequence` | Message sequence number (exchange-specific) |
| `order_id` | Unique order identifier |
| `system_time` | Timestamp when tick was recorded |

### 6.2 Order Book Snapshot Format

Order book snapshots contain features derived from the limit order book:

| Feature Type | Description |
|--------------|-------------|
| `midpoint` | Mid-price between best bid and best ask |
| `spread` | Difference between best ask and best bid |
| `buys` | Notional value of buy trades since last snapshot |
| `sells` | Notional value of sell trades since last snapshot |
| `bids_distance_X` | Relative price distance of bid level X from midpoint |
| `bids_notional_X` | Notional value at bid level X |
| `asks_distance_X` | Relative price distance of ask level X from midpoint |
| `asks_notional_X` | Notional value at ask level X |

Sources: [data_recorder/connector_components/orderbook.py:69-96](), [data_recorder/connector_components/orderbook.py:97-123]()

## 7. Usage Examples

### 7.1 Querying Historical Data

```python
# Create Simulator instance
sim = Simulator()

# Define query parameters
query = {
    'ccy': ['BTC-USD'],  # Currency pair
    'start_date': 20190101,  # Format: YYYYMMDD
    'end_date': 20190102
}

# Get tick history
tick_history = sim.db.get_tick_history(query=query)
```

### 7.2 Generating Order Book Snapshots

```python
# Create Simulator instance
sim = Simulator()

# Define query parameters
query = {
    'ccy': ['ETH-USD'],
    'start_date': 20190101,
    'end_date': 20190102
}

# Generate orderbook snapshots
orderbook_snapshots = sim.get_orderbook_snapshot_history(query=query)
```

### 7.3 Exporting Data for Training

```python
# Create Simulator instance
sim = Simulator()

# Define query parameters
query = {
    'ccy': ['LTC-USD'],
    'start_date': 20190101,
    'end_date': 20190105
}

# Extract features and export to CSV
sim.extract_features(query)
```

Sources: [data_recorder/tests/test_simulator.py:7-82]()

## 8. Summary

The Database subsystem in crypto-rl provides a robust infrastructure for:

1. Recording and storing market data from cryptocurrency exchanges
2. Querying historical data for analysis and simulation
3. Reconstructing order books from tick data
4. Generating feature snapshots for reinforcement learning

The combination of MongoDB and Arctic Tickstore provides an efficient storage solution for time-series market data, while the Simulator class offers powerful tools for data preprocessing and feature extraction.

Sources: [data_recorder/database/database.py](), [data_recorder/database/simulator.py](), [data_recorder/database/README.md]()

---

# Page: Simulator

# Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_recorder/database/README.md](data_recorder/database/README.md)
- [data_recorder/database/simulator.py](data_recorder/database/simulator.py)
- [indicators/__init__.py](indicators/__init__.py)

</details>



The Simulator module is responsible for replaying historical cryptocurrency market data and generating features for reinforcement learning training. It transforms raw tick data stored in the Arctic Tickstore database into structured limit order book (LOB) snapshots at regular time intervals. These snapshots provide the foundation for training reinforcement learning agents within the trading environments. For information about data recording from exchanges, see [Recorder](#3.1), and for details on how the data is stored, see [Database](#3.2).

## 1. Purpose and Role in the System

The Simulator serves as the critical bridge between raw market data and the feature-rich datasets required for training trading agents. Its main responsibilities include:

1. Retrieving historical tick data from the Arctic Tickstore
2. Reconstructing limit order books from historical ticks
3. Generating evenly-spaced snapshots of order book states
4. Extracting features for reinforcement learning
5. Exporting processed data to compressed CSV files

```mermaid
flowchart LR
    subgraph "Data Collection"
        Rec["Recorder"]
        Exch[("Cryptocurrency\nExchanges")]
        Arc[(Arctic Tickstore)]
    end
    
    subgraph "Data Processing"
        Sim["Simulator"]
        Feat[("CSV Feature Files")]
    end
    
    subgraph "Learning Environment"
        Env["Trading Environments"]
        Agent["RL Agents"]
    end
    
    Exch --> Rec
    Rec --> Arc
    Arc --> Sim
    Sim --> Feat
    Feat --> Env
    Env --> Agent
    Agent --> Env
```

Sources: [data_recorder/database/simulator.py:60-309]()

## 2. Architecture and Components

The Simulator is implemented as a class in `simulator.py` with methods for retrieving, processing, and exporting order book data.

```mermaid
classDiagram
    class Simulator {
        -db: Database
        +__init__()
        +get_orderbook_snapshot_history(query)
        +extract_features(query)
        +export_to_csv(data, filename, compress)
        -_get_microsecond_delta(new_tick_time, last_snapshot_time)
    }
    
    class Database {
        +init_db_connection()
        +get_tick_history(query)
    }
    
    class OrderBook {
        +new_tick(msg)
        +render_book()
        +render_lob_feature_names()
    }
    
    Simulator --> Database : uses
    Simulator --> OrderBook : creates and updates
```

Sources: [data_recorder/database/simulator.py:60-71](), [data_recorder/database/simulator.py:139-283](), [data_recorder/database/simulator.py:285-308]()

## 3. Core Functionality

### 3.1 Data Retrieval Process

The Simulator retrieves historical tick data through these steps:

1. Initializes a connection to the Arctic Tickstore database
2. Submits a query with parameters for symbol and date range
3. Receives a pandas DataFrame containing tick history
4. Processes this data to reconstruct and sample the limit order book

```mermaid
sequenceDiagram
    participant Client
    participant Simulator
    participant Database
    participant OrderBook
    
    Client->>Simulator: extract_features(query)
    Simulator->>Database: init_db_connection()
    Simulator->>Database: get_tick_history(query)
    Database-->>Simulator: tick_history (DataFrame)
    Simulator->>OrderBook: create order book instance
    
    loop For each tick in history
        Simulator->>OrderBook: new_tick(tick)
        OrderBook-->>OrderBook: update internal state
        
        alt Time to take snapshot
            Simulator->>OrderBook: render_book()
            OrderBook-->>Simulator: order book snapshot
            Simulator->>Simulator: store snapshot
        end
    end
    
    Simulator->>Client: processed data (CSV)
```

Sources: [data_recorder/database/simulator.py:139-153](), [data_recorder/database/simulator.py:285-308]()

### 3.2 Order Book Reconstruction

The Simulator rebuilds the limit order book state by processing tick data chronologically:

1. Creates an appropriate order book object based on the exchange and symbol
2. Processes each tick sequentially to update the order book state
3. Captures snapshots of the order book at regular intervals (defined by `SNAPSHOT_RATE_IN_MICROSECONDS`)
4. Stores these snapshots for later feature extraction

The key part of this process happens in the `get_orderbook_snapshot_history` method, which:
- Initializes an appropriate order book instance for the requested instrument
- Processes ticks sequentially to maintain the current state of the order book
- Determines when to take snapshots based on the configured time interval
- Extracts and stores the relevant features from each snapshot

Sources: [data_recorder/database/simulator.py:139-283]()

### 3.3 Feature Extraction

The Simulator creates a consistent feature set from the order book snapshots, including:

1. Order book price levels (bids and asks at various depths)
2. Order quantities at each price level
3. Spreads and mid-prices
4. Timestamps for each snapshot

These features can be further processed for use in reinforcement learning, including:

- Calculating exponential moving averages (EMAs) of features
- Normalizing feature values
- Creating derived indicators

```mermaid
flowchart TD
    subgraph "Raw Tick Data"
        Ticks["Exchange Ticks"]
    end
    
    subgraph "Order Book Reconstruction"
        OB["Order Book State"]
        Snap["Regular Snapshots"]
    end
    
    subgraph "Feature Extraction"
        Raw["Raw Features"]
        Derived["Derived Features"]
    end
    
    subgraph "Output"
        CSV["CSV Files"]
        EMA["EMA Features"]
    end
    
    Ticks --> OB
    OB --> Snap
    Snap --> Raw
    Raw --> Derived
    Raw --> CSV
    Derived --> CSV
    CSV --> EMA
```

Sources: [data_recorder/database/simulator.py:72-116](), [data_recorder/database/simulator.py:269-283]()

## 4. Using the Simulator

### 4.1 Creating and Exporting Order Book Snapshots

To use the Simulator to extract features from historical data:

```python
# Create a query for BTC-USD from April 6-7, 2019
query = {
    'ccy': ['BTC-USD'],
    'start_date': 20190406,
    'end_date': 20190407
}

# Initialize the simulator and extract features
sim = Simulator()
sim.extract_features(query)
```

This will:
1. Retrieve the historical ticks for BTC-USD
2. Reconstruct the order book and take snapshots at regular intervals
3. Export the features to a compressed CSV file named `BTC-USD_2019-04-06.csv.xz`

Sources: [data_recorder/database/README.md:29-52]()

### 4.2 Configuration Parameters

The Simulator's behavior is controlled by several key parameters:

| Parameter | Description | Configuration |
|-----------|-------------|---------------|
| `SNAPSHOT_RATE_IN_MICROSECONDS` | Time interval between order book snapshots | Defined in configurations.py |
| `DATA_PATH` | Directory where CSV files are stored | Defined in configurations.py |
| `compress` | Whether to compress exported CSV files with xz | Default: True |

Sources: [data_recorder/database/simulator.py:10-15](), [data_recorder/database/simulator.py:73-95]()

## 5. Integration with Other Components

### 5.1 Data Flow Pipeline

```mermaid
flowchart LR
    subgraph "Data Sources"
        CB["Coinbase API"]
        BF["Bitfinex API"]
    end
    
    subgraph "Recording System"
        Rec["recorder.py"]
        DB[(Arctic Tickstore)]
    end
    
    subgraph "Processing System"
        Sim["simulator.py"]
        Feat[("Feature CSV Files")]
    end
    
    subgraph "Trading System"
        DP["Data Pipeline"]
        Env["Trading Environments"]
        IND["Indicators"]
    end
    
    CB --> Rec
    BF --> Rec
    Rec --> DB
    DB --> Sim
    Sim --> Feat
    Feat --> DP
    DP --> Env
    IND --> Env
```

Sources: [data_recorder/database/simulator.py:10-13](), [indicators/__init__.py:1-4]()

### 5.2 Support for Multiple Exchanges and Symbols

The Simulator supports processing data from multiple cryptocurrency exchanges and trading pairs:

| Exchange | Supported Symbols |
|----------|-------------------|
| Coinbase | BTC-USD, ETH-USD, LTC-USD |
| Bitfinex | tBTCUSD, tETHUSD, tLTCUSD |
| BitMEX   | XBTUSD, XETUSD |

The `get_orderbook_from_symbol` function automatically determines the appropriate order book class (Coinbase or Bitfinex) based on the symbol provided in the query.

Sources: [data_recorder/database/simulator.py:18-57]()

## 6. Technical Details

### 6.1 Snapshot Generation Logic

The Simulator generates order book snapshots based on a fixed time interval rather than on every tick. This is important because:

1. Tick data arrives at irregular intervals
2. Training data needs consistent time steps
3. The volume of raw tick data is too large for efficient processing

The snapshot generation logic works as follows:
1. For each incoming tick, calculate the time delta from the last snapshot
2. If the delta exceeds the configured snapshot interval, take one or more snapshots
3. When multiple snapshots are needed, they are spaced evenly across the time gap

The relevant code is in the `get_orderbook_snapshot_history` method, particularly the section handling time differentials and snapshot calculation.

Sources: [data_recorder/database/simulator.py:118-138](), [data_recorder/database/simulator.py:234-262]()

### 6.2 Data Export and Compression

To manage the large volume of data efficiently, the Simulator exports data to compressed CSV files:

1. Data is organized by symbol and date (e.g., `BTC-USD_2019-04-06.csv.xz`)
2. The default compression is xz, which provides good compression ratios
3. The export process splits data by date to keep file sizes manageable

The `export_to_csv` static method handles this process, including logging the export time and number of rows exported.

Sources: [data_recorder/database/simulator.py:72-95]()

## 7. Summary

The Simulator is a crucial component in the crypto-rl data pipeline, transforming raw exchange data into feature-rich datasets suitable for reinforcement learning. It bridges the gap between data collection and agent training, enabling the development of sophisticated trading strategies through consistent, well-structured market data features.

---

# Page: Trading Environments

# Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/__init__.py](gym_trading/__init__.py)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)

</details>



## Purpose and Scope

This document details the OpenAI Gym trading environments implemented in the crypto-rl codebase. These environments enable reinforcement learning agents to interact with simulated cryptocurrency markets, learning trading strategies through trial and error. The environments handle state representation, action execution, and reward calculation within a standardized framework.

For information about the broker system that manages orders and positions, see [Broker System](#4.4). For details on how agents interact with these environments, see [Reinforcement Learning Agents](#6).

Sources: [gym_trading/envs/README.md:4-7](), [gym_trading/README.md:5-7]()

## Environment Architecture Overview

The trading environments in crypto-rl extend OpenAI's Gym framework, providing a standardized interface for reinforcement learning agents to interact with simulated cryptocurrency markets. These environments follow the Partially Observable Markov Decision Process (POMDP) paradigm, where agents receive observations, take actions, and receive rewards based on their trading performance.

```mermaid
classDiagram
    class "BaseEnvironment" {
        +reset()
        +step(action)
        +render()
        +map_action_to_broker()
        +calculate_reward(reward_type)
        +_load_and_process_data()
    }
    
    class "MarketMaker" {
        +map_action_to_broker(action)
        +_create_position_features()
        +id = "market-maker-v0"
    }
    
    class "TrendFollowing" {
        +map_action_to_broker(action)
        +_create_position_features()
        +id = "trend-following-v0"
    }
    
    "BaseEnvironment" <|-- "MarketMaker"
    "BaseEnvironment" <|-- "TrendFollowing"
```

**Environment Class Hierarchy**

Sources: [gym_trading/envs/README.md:9-15](), [gym_trading/__init__.py:1-18]()

### Base Environment

The base environment (`base_env.py`) serves as the foundation for all trading environments. It implements common functionality required by all trading environments:

1. Data loading and pre-processing
2. Integration with the broker system
3. Common attributes and methods required by the OpenAI Gym interface
4. Various reward calculation methods
5. Observation space normalization

The base environment handles market data observation, action execution through the broker, and reward calculation based on trading performance.

Sources: [gym_trading/envs/README.md:10-32]()

### Environment Registration

The environments are registered with OpenAI Gym to enable standardized creation using Gym's `gym.make()` API:

```mermaid
graph TD
    subgraph "Environment Registration"
        A["gym.envs.registration.register()"]
        B["TrendFollowing Environment<br>ID: trend-following-v0"]
        C["MarketMaker Environment<br>ID: market-maker-v0"]
        
        A --> B
        A --> C
    end
```

**Environment Registration Process**

Sources: [gym_trading/__init__.py:6-18]()

## Environment Types

The codebase implements two specialized trading environments, each designed for a specific trading strategy:

### Market Maker Environment

The Market Maker environment (`market_maker.py`) is designed for training agents that use **limit orders** to trade cryptocurrencies. In market making strategies, the agent attempts to profit from the bid-ask spread by placing limit orders on both sides of the market.

Key features:
- Focused on limit order placement
- Rewards based on realized PnL in FIFO order
- Handles partial executions by using average execution price for PnL calculations

Sources: [gym_trading/envs/README.md:41-47](), [gym_trading/README.md:12-13]()

### Trend Following Environment

The Trend Following environment (`trend_following.py`) is designed for training agents that use **market orders** to trade cryptocurrencies. In trend following strategies, the agent attempts to identify directional price movements ("price jumps") and profit from them.

Key features:
- Focused on market order execution
- Rewards based on realized PnL using the current midpoint price
- Designed to identify and capitalize on directional price movements

Sources: [gym_trading/envs/README.md:34-39](), [gym_trading/README.md:10-11]()

## Agent-Environment Interaction

The following diagram illustrates how reinforcement learning agents interact with the trading environments:

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    participant "Broker" as B
    
    Note over A,B: Initialization
    A->>E: reset()
    E->>A: initial_observation
    
    Note over A,B: Trading Loop
    loop Each step
        A->>E: step(action)
        E->>E: map_action_to_broker(action)
        E->>B: Execute order
        B->>B: Process order
        B->>E: Execution results
        E->>E: calculate_reward()
        E->>E: generate_next_observation()
        E->>A: observation, reward, done, info
    end
```

**Agent-Environment Interaction Flow**

Sources: [gym_trading/envs/README.md:4-7]()

## Key Components

### Observation Space

The observation space represents the state of the market and the agent's position. Features are normalized using z-score normalization, with outliers above +/-10 clipped to ensure numerical stability.

The observation space includes:
- Market data features (price, volume, etc.)
- Position features (current inventory, etc.)
- Technical indicators (if configured)

Sources: [gym_trading/envs/README.md:28-29]()

### Action Space

The action space differs between the environments:

- **Market Maker**: Actions typically represent different limit order placement strategies
- **Trend Following**: Actions typically represent market order decisions (buy, sell, or hold)

### Reward Functions

The environments support multiple reward function types:

1. **'default'**: Inventory count × change in midpoint price returns
2. **'default_with_fills'**: Default reward + closed trade PnL
3. **'realized_pnl'**: Change in realized PnL between time steps
4. **'differential_sharpe_ratio'**: Based on the differential Sharpe ratio
5. **'asymmetrical'**: Extended default reward with additional rewards for favorable executions
6. **'trade_completion'**: Rewards generated per completed round-trip trade

Sources: [gym_trading/envs/README.md:15-27]()

### Environment-Broker Integration

The trading environments interact with the broker system to execute trades and manage positions:

```mermaid
graph TD
    subgraph "Trading Environment"
        EO["map_action_to_broker()"]
        ER["calculate_reward()"]
    end
    
    subgraph "Broker System"
        BO["broker.add(order)"]
        BR["broker.remove(order)"]
        BP["broker.get_unrealized_pnl()"]
        BF["broker.flatten_inventory()"]
        PO["position.add(order)"]
        PR["position.remove(order)"]
    end
    
    EO --> BO
    ER --> BP
    BO --> PO
    BR --> PR
```

**Environment-Broker Interaction**

Sources: [gym_trading/envs/README.md:29-32](), [gym_trading/README.md:17-19]()

## Environment Usage Flow

The following diagram illustrates the complete workflow of using the trading environments within the crypto-rl system:

```mermaid
graph LR
    subgraph "Data Pipeline"
        DP["DataPipeline"]
        FE["Feature CSV Files"]
    end
    
    subgraph "Environment Setup"
        BE["BaseEnvironment"]
        MM["MarketMaker"]
        TF["TrendFollowing"]
    end
    
    subgraph "Agent Interaction"
        AG["DQN Agent"]
        RST["env.reset()"]
        STP["env.step(action)"]
        RWD["env.calculate_reward()"]
    end
    
    subgraph "Broker System"
        BK["Broker"]
        POS["Position"]
    end
    
    FE --> DP
    DP --> BE
    BE --> MM
    BE --> TF
    MM --> RST
    TF --> RST
    RST --> AG
    AG --> STP
    STP --> RWD
    STP --> BK
    BK --> POS
    RWD --> AG
```

**Complete Environment Usage Flow**

Sources: [gym_trading/README.md:8-13]()

## Summary

The trading environments in crypto-rl provide a standardized interface for reinforcement learning agents to learn trading strategies in cryptocurrency markets. The two specialized environments—Market Maker and Trend Following—are designed for different trading approaches, with the former focused on limit orders and the latter on market orders. These environments handle observation generation, action execution through the broker system, and reward calculation based on trading performance.

By extending the OpenAI Gym framework, these environments enable seamless integration with various reinforcement learning algorithms and frameworks, providing a flexible platform for developing and testing cryptocurrency trading strategies.

Sources: [gym_trading/envs/README.md:1-47](), [gym_trading/README.md:1-19]()

---

# Page: Base Environment

# Base Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)
- [gym_trading/envs/base_environment.py](gym_trading/envs/base_environment.py)
- [gym_trading/envs/trend_following.py](gym_trading/envs/trend_following.py)
- [gym_trading/tests/test_trend_following.py](gym_trading/tests/test_trend_following.py)
- [gym_trading/utils/data_pipeline.py](gym_trading/utils/data_pipeline.py)
- [gym_trading/utils/plot_history.py](gym_trading/utils/plot_history.py)

</details>



## Purpose and Overview

The Base Environment (`BaseEnvironment`) serves as the foundation for all trading environments in the crypto-rl system. It is an abstract class that implements OpenAI Gym's `Env` interface, providing the core functionality for simulating cryptocurrency trading environments. Trading-specific environments like Market Maker and Trend Following inherit from this base class and customize it for different trading strategies.

This page covers the architecture, functionality, and implementation details of the `BaseEnvironment` class. For specific trading environment implementations, see [Market Maker Environment](#4.2) and [Trend Following Environment](#4.3).

Sources: [gym_trading/envs/base_environment.py:23-571](), [gym_trading/envs/README.md:1-33]()

## Class Architecture

```mermaid
classDiagram
    class Env {
        <<OpenAI Gym Interface>>
        +reset()
        +step(action)
        +render()
        +seed()
    }
    
    class ABC {
        <<Abstract Base Class>>
    }
    
    class BaseEnvironment {
        +__init__(symbol, fitting_file, testing_file, etc)
        +reset()
        +step(action)
        +render()
        +seed()
        +map_action_to_broker() abstract
        +_create_position_features() abstract
        +_get_step_reward()
        -_get_observation()
        -_get_step_observation()
        -_get_nbbo()
        -_process_data()
    }
    
    class TrendFollowing {
        +map_action_to_broker(action)
        +_create_position_features()
    }
    
    class MarketMaker {
        +map_action_to_broker(action)
        +_create_position_features()
    }
    
    Env <|-- BaseEnvironment
    ABC <|-- BaseEnvironment
    BaseEnvironment <|-- TrendFollowing
    BaseEnvironment <|-- MarketMaker
```

Sources: [gym_trading/envs/base_environment.py:23-31](), [gym_trading/envs/trend_following.py:10-14]()

The `BaseEnvironment` implements all mandatory methods required by OpenAI Gym:
- `reset()`: Resets the environment to an initial state
- `step(action)`: Executes an action and returns observation, reward, done flag, and info
- `render()`: Visualizes the environment state
- `seed()`: Sets the random seed for reproducibility

It also defines two abstract methods that must be implemented by subclasses:
- `map_action_to_broker()`: Translates agent actions into broker commands
- `_create_position_features()`: Creates features related to agent's inventory

Sources: [gym_trading/envs/base_environment.py:168-185]()

## Environment Components and Data Flow

```mermaid
flowchart TD
    subgraph "BaseEnvironment"
        Init["__init__()"]
        DataPipeline["DataPipeline"]
        Broker["Broker"]
        IndicatorManager["IndicatorManager"]
        RewardCalculator["_get_step_reward()"]
        ObservationBuilder["_get_observation()"]
        Step["step(action)"]
        Reset["reset()"]
    end

    subgraph "External Components"
        Agent["RL Agent"]
        CsvFiles["CSV Data Files"]
        Visualizer["Visualizer"]
    end

    CsvFiles --> DataPipeline
    DataPipeline --> Init
    Init --> IndicatorManager
    Init --> Broker
    
    Agent -- "action" --> Step
    Step -- "observation, reward, done, info" --> Agent
    
    Step --> Broker
    Step --> RewardCalculator
    Step --> ObservationBuilder
    
    Reset --> DataPipeline
    Reset --> Broker
    Reset --> IndicatorManager
    
    Step --> Visualizer
    Reset --> Visualizer
```

Sources: [gym_trading/envs/base_environment.py:26-163](), [gym_trading/envs/base_environment.py:260-362]()

The `BaseEnvironment` integrates several key components:

1. **DataPipeline**: Handles loading and preprocessing of historical trading data
2. **Broker**: Manages orders, positions, and calculates PnL 
3. **IndicatorManager**: Maintains and updates technical indicators
4. **Visualization Tools**: Provides rendering capabilities for debugging and analysis

During initialization, the environment:
- Loads historical data from CSV files via `DataPipeline`
- Sets up the broker with position limits
- Initializes technical indicators like RSI and TnS (Trade and Sales)
- Configures the reward function based on the specified reward type

Sources: [gym_trading/envs/base_environment.py:26-163]()

## Data Loading and Preprocessing

The `BaseEnvironment` uses the `DataPipeline` class to load and preprocess trading data:

1. It loads data from two CSV files:
   - `fitting_file`: Data from a prior trading day (T-1) used to fit scalers
   - `testing_file`: Data from the current trading day (T) used for the actual environment

2. The data pipeline returns three datasets:
   - `_midpoint_prices`: Raw midpoint prices used for reference
   - `_raw_data`: Unprocessed limit order book data 
   - `_normalized_data`: Z-score normalized data with log price changes

3. It also extracts best bid and ask prices to create the NBBO (National Best Bid and Offer)

Sources: [gym_trading/envs/base_environment.py:112-159](), [gym_trading/utils/data_pipeline.py:168-242]()

## Observation Space

The observation space consists of multiple components combined into a single vector:

| Component | Description | Source |
|-----------|-------------|--------|
| Market Data | Normalized limit order book data | `_normalized_data` |
| Technical Indicators | RSI and TnS at different time windows | `self.tns` and `self.rsi` |
| Position Features | Inventory count, realized & unrealized PnL | `_create_position_features()` |
| Action Features | One-hot encoding of the previous action | `_create_action_features()` |
| Reward | Previous step's reward | `self.step_reward` |

The observation is constructed in `_get_step_observation()` and stored in a buffer to provide a window of historical observations.

Observations are normalized using z-scoring, and outliers beyond +/-10 are clipped to ensure numerical stability.

Sources: [gym_trading/envs/base_environment.py:513-546](), [gym_trading/envs/README.md:28-32]()

## Action Processing and Execution

The `BaseEnvironment` doesn't define the action space itself but provides the infrastructure for processing actions. Specific action spaces are defined in subclasses like `TrendFollowing` and `MarketMaker`.

When an action is received in the `step()` method:

1. The environment calls `map_action_to_broker()` (implemented by subclasses)
2. The broker processes the action and returns any PnL realized and penalties incurred
3. The reward is calculated based on the action results and the chosen reward type

This abstraction allows different trading environments to implement various trading strategies while reusing the same core environment logic.

Sources: [gym_trading/envs/base_environment.py:260-315](), [gym_trading/envs/base_environment.py:168-176]()

## Reward System

The `BaseEnvironment` supports multiple reward functions, selected via the `reward_type` parameter:

```mermaid
graph TD
    subgraph "Reward Functions"
        default["default: inventory × midpoint_change"]
        default_fills["default_with_fills: default + closed trade PnL"]
        realized["realized_pnl: change in realized PnL"]
        dsr["differential_sharpe_ratio: risk-adjusted returns"]
        asym["asymmetrical: extended default with penalties"]
        trade_comp["trade_completion: rewards for completed trades"]
    end
    
    BaseEnv["BaseEnvironment._get_step_reward()"] --> default
    BaseEnv --> default_fills
    BaseEnv --> realized
    BaseEnv --> dsr
    BaseEnv --> asym
    BaseEnv --> trade_comp
```

Sources: [gym_trading/envs/base_environment.py:187-258](), [gym_trading/envs/README.md:15-27]()

The reward calculation in `_get_step_reward()` method considers:
- PnL realized from closed positions
- Changes in midpoint price affecting inventory value
- Penalties for invalid actions
- Rewards for successful order executions (when applicable)

The reward function choice significantly impacts agent behavior. For example:
- `default` encourages speculation based on price movements
- `realized_pnl` focuses only on closed positions
- `trade_completion` rewards completing round-trip trades

Sources: [gym_trading/envs/base_environment.py:187-258]()

## Environment Loop

The `step()` method implements the core environment loop:

1. Updates market data for the current time step
2. Gets the current NBBO (best bid and ask)
3. Updates technical indicators with new market data
4. Processes any limit orders that may be filled based on market conditions
5. Executes the agent's action via `map_action_to_broker()`
6. Calculates the reward using `_get_step_reward()`
7. Constructs the new observation
8. Updates visualization data for later analysis
9. Checks if the episode is done

The `step()` method supports `action_repeats`, which allows an action to be repeated for multiple time steps, reducing the frequency of agent decisions.

Sources: [gym_trading/envs/base_environment.py:260-362]()

## Reset and Episode Management

The `reset()` method prepares the environment for a new episode:

1. Sets the starting point in the data (random for training, fixed for testing)
2. Resets the broker, data buffer, indicators, and visualization tools
3. Initializes the environment by stepping through the first `window_size` steps
4. Returns the initial observation

During reset, the environment also prints episode statistics if there was any trading activity in the previous episode.

Sources: [gym_trading/envs/base_environment.py:364-428]()

## Visualization and Analysis

The `BaseEnvironment` includes comprehensive visualization tools:

1. Real-time rendering via `render()` method, which displays the midpoint price chart
2. Episode history plotting via `plot_trade_history()`, showing:
   - Midpoint prices with trade executions
   - Inventory count over time
   - Realized PnL over time
3. Observation space visualization via `plot_observation_history()`

These tools help with debugging and analyzing agent behavior.

Sources: [gym_trading/envs/base_environment.py:430-570](), [gym_trading/utils/plot_history.py:96-197]()

## Implementation Example

To understand how the `BaseEnvironment` is extended, let's look at a simplified class hierarchy with the `TrendFollowing` environment:

```mermaid
classDiagram
    class BaseEnvironment {
        +reset()
        +step(action)
        +map_action_to_broker() abstract
        +_create_position_features() abstract
    }
    
    class TrendFollowing {
        +map_action_to_broker(action)
        +_create_position_features()
    }
    
    BaseEnvironment <|-- TrendFollowing
    
    note for TrendFollowing "Market Order Strategy"
```

The `TrendFollowing` environment implements:
- `map_action_to_broker()`: Translates actions (0=hold, 1=buy, 2=sell) into market orders
- `_create_position_features()`: Creates features reflecting the agent's current inventory and PnL

Sources: [gym_trading/envs/trend_following.py:10-114]()

## Usage in the System

The `BaseEnvironment` serves as the foundation for creating RL trading environments in the crypto-rl system. It's designed to be extended for different trading strategies and is used by the reinforcement learning agents to learn optimal trading behaviors.

A typical usage flow:
1. Create a specific environment (e.g., `TrendFollowing` or `MarketMaker`)
2. Pass the environment to a reinforcement learning agent
3. The agent interacts with the environment via the standard Gym interface
4. The environment provides observations and rewards based on market data and agent actions

Sources: [gym_trading/tests/test_trend_following.py:11-33]()

---

# Page: Market Maker Environment

# Market Maker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_trading/envs/market_maker.py](gym_trading/envs/market_maker.py)
- [gym_trading/tests/test_market_maker.py](gym_trading/tests/test_market_maker.py)

</details>



## Overview

The Market Maker Environment is a reinforcement learning environment designed for training agents to perform automated market making in cryptocurrency markets. It specializes in strategies that involve placing limit orders at specific price levels in the limit order book (LOB). Unlike the [Trend Following Environment](#4.3), which focuses on market orders and directional trading, this environment emphasizes providing liquidity through simultaneously maintaining buy and sell orders.

The environment follows the OpenAI Gym interface, making it compatible with standard reinforcement learning algorithms and frameworks.

Sources: [gym_trading/envs/market_maker.py:10-43]()

## Architecture and Implementation

The `MarketMaker` class extends the `BaseEnvironment` class, inheriting common trading environment functionality while implementing market-making-specific behaviors.

```mermaid
classDiagram
    class BaseEnvironment {
        +reset()
        +step(action)
        +render()
        +map_action_to_broker() abstract
    }
    
    class MarketMaker {
        +id: "market-maker-v0"
        +description: "Environment where limit orders are tethered to LOB price levels"
        +actions: numpy.array (17 actions)
        +map_action_to_broker(action)
        +_create_position_features()
        +_create_order_at_level(level, side)
    }
    
    class Broker {
        +add(order)
        +remove(order)
        +flatten_inventory()
        +realized_pnl
        +get_unrealized_pnl()
    }
    
    class LimitOrder {
        +ccy
        +side
        +price
        +step
        +queue_ahead
    }
    
    BaseEnvironment <|-- MarketMaker
    MarketMaker --> Broker: uses
    MarketMaker --> LimitOrder: creates
```

**MarketMaker Class Structure**

The environment has a discrete action space with 17 possible actions and an observation space containing market data and position features. The observation includes normalized values to keep them within a standardized range (-10 to 10).

Sources: [gym_trading/envs/market_maker.py:10-43]()

## Action Space

The Market Maker environment defines 17 distinct actions that an agent can take:

1. **Action 0**: Do nothing (with a small penalty for inaction)
2. **Actions 1-15**: Place pair of limit orders (one buy, one sell) at different price levels
3. **Action 16**: Flatten inventory (close all positions)

The action space is implemented as a discrete space with 17 possible values (0-16).

```mermaid
graph TD
    subgraph "MarketMaker_Action_Space"
        A0["Action 0<br>Do Nothing"]
        A16["Action 16<br>Flatten Inventory"]
        
        subgraph "Order_Pair_Actions"
            A1["Action 1<br>Buy L0, Sell L4"]
            A2["Action 2<br>Buy L0, Sell L9"]
            A3["Action 3<br>Buy L0, Sell L14"]
            A4["Action 4<br>Buy L4, Sell L0"]
            A5["Action 5<br>Buy L4, Sell L4"]
            A6["Action 6<br>Buy L4, Sell L9"]
            A7["Action 7<br>Buy L4, Sell L14"]
            A8["Action 8<br>Buy L9, Sell L0"]
            A9["Action 9<br>Buy L9, Sell L4"]
            A10["Action 10<br>Buy L9, Sell L9"]
            A11["Action 11<br>Buy L9, Sell L14"]
            A12["Action 12<br>Buy L14, Sell L0"]
            A13["Action 13<br>Buy L14, Sell L4"]
            A14["Action 14<br>Buy L14, Sell L9"]
            A15["Action 15<br>Buy L14, Sell L14"]
        end
    end
    
    L["Level (L) Numbers<br>Distance from Best Bid/Ask"]
    L --> L0["L0: Best bid/ask"]
    L --> L4["L4: 4 levels away"]
    L --> L9["L9: 9 levels away"]
    L --> L14["L14: 14 levels away"]
```

When the agent selects an action, it's processed by the `map_action_to_broker` method, which translates the action into specific limit orders at price levels in the order book.

Sources: [gym_trading/envs/market_maker.py:45-123]()

## Order Creation Process

The `_create_order_at_level` method handles the creation of orders at specified price levels:

```mermaid
sequenceDiagram
    participant Agent
    participant MarketMaker
    participant BrokerSystem
    
    Agent->>MarketMaker: Select action
    MarketMaker->>MarketMaker: map_action_to_broker(action)
    
    alt Action 0
        MarketMaker-->>MarketMaker: Do nothing (small penalty)
    else Actions 1-15
        MarketMaker->>MarketMaker: _create_order_at_level(level_buy, "long")
        MarketMaker->>MarketMaker: _create_order_at_level(level_sell, "short")
        MarketMaker->>MarketMaker: Get price data from LOB
        MarketMaker->>MarketMaker: Calculate price level
        MarketMaker->>MarketMaker: Create LimitOrder object
        MarketMaker->>BrokerSystem: broker.add(order)
        BrokerSystem-->>MarketMaker: Order acceptance status
        MarketMaker-->>MarketMaker: Apply reward/penalty
    else Action 16
        MarketMaker->>BrokerSystem: broker.flatten_inventory()
        BrokerSystem-->>MarketMaker: PnL from closing positions
    end
    
    MarketMaker-->>Agent: Return action_penalty, pnl
```

The method:
1. Determines the appropriate price index based on order side
2. Retrieves the price at the specified level from the limit order book
3. Converts the price from a percentage to an absolute value
4. Creates a `LimitOrder` object with the calculated parameters
5. Attempts to add the order via the broker system
6. Returns a reward or penalty based on whether the order was accepted

Sources: [gym_trading/envs/market_maker.py:141-174]()

## Observation Space

The observation space combines market data features and position-related features:

| Feature Type | Description |
|--------------|-------------|
| Market Data | Limit order book data (normalized) |
| Position Features | Inventory, PnL, order distances, etc. |
| Action History | One-hot encoding of previous action |
| Reward | Previous reward received |

The position features are created by the `_create_position_features` method and include:

1. Net inventory count (normalized by max position)
2. Realized PnL (scaled)
3. Unrealized PnL (scaled)
4. Long order distance to midpoint
5. Short order distance to midpoint
6. Queue-ahead features (bid/ask completion ratios)

```mermaid
graph TD
    subgraph "MarketMaker_Observation_Space"
        subgraph "Market_Data"
            LOB["Limit Order Book Data<br>(Normalized)"]
        end
        
        subgraph "Position_Features"
            NI["Net Inventory<br>(normalized)"]
            RP["Realized PnL<br>(scaled)"]
            UP["Unrealized PnL<br>(scaled)"]
            LD["Long Distance<br>to Midpoint"]
            SD["Short Distance<br>to Midpoint"]
            QF["Queue-ahead<br>Features"]
        end
        
        subgraph "Action_History"
            AH["Previous Action<br>(one-hot encoded)"]
        end
        
        subgraph "Reward"
            PR["Previous Reward"]
        end
    end
```

The observation is normalized to keep values between -10 and 10, making it suitable for neural network input.

Sources: [gym_trading/envs/market_maker.py:125-139](), [gym_trading/envs/market_maker.py:25-35]()

## Integration with the Broker System

The Market Maker environment interacts with the Broker system to:
1. Place and manage limit orders
2. Track inventory and positions
3. Calculate realized and unrealized PnL
4. Flatten inventory (close all positions)

When an order is created, it's passed to the Broker using the `add` method. The Broker validates the order and returns whether it was accepted. Orders that would exceed position limits are rejected.

```mermaid
graph TD
    subgraph "MarketMaker_Broker_Integration"
        MM["MarketMaker<br>Environment"]
        BR["Broker"]
        POS["Position"]
        
        MM -->|"add(order)"| BR
        MM -->|"flatten_inventory()"| BR
        MM -->|"get_unrealized_pnl()"| BR
        BR -->|"manages"| POS
        BR -->|"returns position_features"| MM
    end
```

The Broker system tracks both filled and open orders, calculating various metrics like PnL and order distances that are used as features in the observation space.

Sources: [gym_trading/envs/market_maker.py:45-123](), [gym_trading/envs/market_maker.py:125-139]()

## Usage Example

The Market Maker environment can be created and used like any OpenAI Gym environment:

```python
import gym
import gym_trading

# Create the environment
config = {
    'id': 'market-maker-v0',
    'symbol': 'LTC-USD',
    'fitting_file': 'demo_LTC-USD_20190926.csv.xz',
    'testing_file': 'demo_LTC-USD_20190926.csv.xz',
    'max_position': 10,
    'window_size': 5,
    'seed': 1,
    'action_repeats': 5,
    'training': False,
    'format_3d': True,
    'reward_type': 'default',
    'ema_alpha': None,
}

env = gym.make(**config)

# Run the environment loop
observation = env.reset()
done = False

while not done:
    action = env.action_space.sample()  # Random action, replace with agent decision
    observation, reward, done, info = env.step(action)
```

This environment is designed to be used with reinforcement learning agents, particularly those that can handle discrete action spaces such as DQN agents.

Sources: [gym_trading/tests/test_market_maker.py:9-32]()

## Summary

The Market Maker Environment provides a specialized reinforcement learning environment for training agents to execute market making strategies in cryptocurrency markets. It features:

1. A discrete action space for placing pairs of limit orders at various price levels
2. An observation space that includes both market data and position features
3. Integration with a Broker system for order management and execution
4. Rewards based on successful order placement and resulting PnL

This environment is particularly useful for developing trading strategies that aim to profit from the bid-ask spread while managing inventory risk.

---

# Page: Trend Following Environment

# Trend Following Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)
- [gym_trading/envs/base_environment.py](gym_trading/envs/base_environment.py)
- [gym_trading/envs/trend_following.py](gym_trading/envs/trend_following.py)
- [gym_trading/tests/test_trend_following.py](gym_trading/tests/test_trend_following.py)
- [gym_trading/utils/data_pipeline.py](gym_trading/utils/data_pipeline.py)
- [gym_trading/utils/plot_history.py](gym_trading/utils/plot_history.py)

</details>



The Trend Following Environment is a specialized OpenAI Gym environment designed for training reinforcement learning agents to identify directional price movements in cryptocurrency markets using **market orders** only. Unlike the [Market Maker Environment](#4.2) which focuses on limit orders, this environment is designed specifically for capturing price "jumps" with immediate market execution.

## Environment Overview

The `TrendFollowing` class extends the `BaseEnvironment` abstract class, implementing a trading simulation environment focused on market order execution. This environment is designed to enable agents to learn when to take long or short positions to profit from price movements.

```mermaid
classDiagram
    class BaseEnvironment {
        +reset()
        +step(action)
        +render()
        +map_action_to_broker() abstract
        +_create_position_features() abstract
    }
    
    class TrendFollowing {
        +map_action_to_broker(action)
        +_create_position_features()
        +actions = np.eye(3)
        +action_space = Discrete(3)
    }
    
    class Broker {
        +add(order)
        +remove(order)
        +flatten_inventory()
        +realized_pnl
        +get_unrealized_pnl()
    }
    
    BaseEnvironment <|-- TrendFollowing
    BaseEnvironment --> Broker
```

Sources: [gym_trading/envs/trend_following.py:10-42](). [gym_trading/envs/base_environment.py:23-187]()

## Action Space

The Trend Following Environment has a simple discrete action space with three possible actions:

| Action | Description |
|--------|-------------|
| 0 | Hold/Do Nothing |
| 1 | Buy (Market Order) |
| 2 | Sell (Market Order) |

When the agent selects action 1 (Buy) or 2 (Sell), the environment places a market order at the current best ask or bid price, respectively.

Sources: [gym_trading/envs/trend_following.py:22-29]()

## Action Execution Flow

The following diagram shows how agent actions are mapped to broker operations through the `map_action_to_broker` method:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant TF as "TrendFollowing"
    participant Broker as "Broker"
    
    Agent->>TF: step(action)
    TF->>TF: map_action_to_broker(action)
    
    alt action == 0: Hold
        TF->>TF: Add encouragement reward
    else action == 1: Buy
        TF->>TF: Deduct transaction fee if enabled
        alt has short positions
            TF->>Broker: remove(MarketOrder(side='short'))
            Broker-->>TF: Return PnL from closing position
        else no short positions
            TF->>Broker: add(MarketOrder(side='long'))
            alt order accepted
                Broker-->>TF: Return success
            else position limit reached
                Broker-->>TF: Return failure
                TF->>TF: Apply negative encouragement
            end
        end
    else action == 2: Sell
        TF->>TF: Deduct transaction fee if enabled
        alt has long positions
            TF->>Broker: remove(MarketOrder(side='long'))
            Broker-->>TF: Return PnL from closing position
        else no long positions
            TF->>Broker: add(MarketOrder(side='short'))
            alt order accepted
                Broker-->>TF: Return success
            else position limit reached
                Broker-->>TF: Return failure
                TF->>TF: Apply negative encouragement
            end
        end
    end
    
    TF->>Agent: Return observation, reward, done, info
```

Sources: [gym_trading/envs/trend_following.py:43-101]()

## Position Management

The Trend Following Environment handles position management through the broker system:

1. When buying (action 1):
   - If the agent has existing short positions, they are closed (netted out)
   - Otherwise, a new long position is added (if below position limit)

2. When selling (action 2):
   - If the agent has existing long positions, they are closed (netted out)
   - Otherwise, a new short position is added (if below position limit)

3. Position tracking:
   - Net inventory count (long - short positions)
   - Realized PnL from closed trades
   - Unrealized PnL based on current market prices

Sources: [gym_trading/envs/trend_following.py:43-101]()

## Observation Space

The observation space combines multiple feature sets processed over a window of time steps:

```mermaid
graph TD
    ObsSpace["Observation Space"]
    
    MarketData["Market Data<br>- Normalized midpoint price changes<br>- Order book levels<br>- Trade volumes"]
    Indicators["Technical Indicators<br>- RSI at multiple timeframes<br>- Trade & Sales imbalances"]
    Position["Position Features<br>- Normalized inventory count<br>- Realized PnL<br>- Unrealized PnL"]
    Action["Previous Action<br>- One-hot encoded"]
    Reward["Previous Step Reward"]
    
    ObsSpace --> MarketData
    ObsSpace --> Indicators
    ObsSpace --> Position
    ObsSpace --> Action
    ObsSpace --> Reward
```

The position features are calculated by the `_create_position_features` method, which normalizes:
- Current inventory count (divided by max position)
- Realized PnL (scaled to percentage)
- Unrealized PnL (scaled to percentage)

Sources: [gym_trading/envs/trend_following.py:103-113](), [gym_trading/envs/base_environment.py:513-546]()

## Reward Function

The environment supports multiple reward calculation methods which can be selected through the `reward_type` parameter:

| Reward Type | Description |
|-------------|-------------|
| 'default' | Inventory count * change in midpoint price returns |
| 'default_with_fills' | Default + closed trade PnL |
| 'realized_pnl' | Change in realized PnL between time steps |
| 'differential_sharpe_ratio' | Reward based on incremental Sharpe ratio |
| 'asymmetrical' | Extended default with reward for executions above/below midpoint |
| 'trade_completion' | Reward generated for completed round-trip trades |

Rewards are calculated after each action and its resulting market impact, taking into account:
- PnL from any filled orders
- Penalties for invalid actions
- Changes in position value due to price movements

Sources: [gym_trading/envs/base_environment.py:187-258]()

## Data Pipeline

The environment uses a `DataPipeline` to load, preprocess, and normalize market data:

```mermaid
flowchart LR
    CSV["CSV Files<br>(LOB Data)"] --> DP["DataPipeline"]
    DP --> LDP["Load Environment Data"]
    LDP --> MD["Midpoint Prices<br>(Raw)"]
    LDP --> RD["Raw Data<br>(LOB Snapshots)"]
    LDP --> ND["Normalized Data<br>(Z-scored Features)"]
    
    subgraph "Preprocessing Steps"
        PS1["Log diff of midpoint prices"]
        PS2["Decompose order flow information"]
        PS3["Apply EMA smoothing"]
        PS4["Z-score normalization"]
        PS5["Add order imbalances"]
    end
    
    ND --> Env["TrendFollowing Environment"]
```

The pipeline:
1. Imports raw limit order book data
2. Takes the log difference of midpoint prices
3. Decomposes order flow information
4. Applies optional EMA smoothing
5. Normalizes data using z-scores
6. Calculates order imbalances
7. Provides the processed data to the environment

Sources: [gym_trading/utils/data_pipeline.py:168-242]()

## Usage Example

This environment is used with the `DQN` agent implemented in the crypto-rl repository:

```python
import gym
import gym_trading

# Create the Trend Following environment
env = gym.make(
    id='trend-following-v0',
    symbol='LTC-USD',
    fitting_file='demo_LTC-USD_20190926.csv.xz',
    testing_file='demo_LTC-USD_20190926.csv.xz',
    max_position=10,
    window_size=5,
    seed=1,
    action_repeats=5,
    training=False,
    format_3d=True,
    reward_type='default'
)

observation = env.reset()

# Run the environment loop
done = False
while not done:
    action = env.action_space.sample()  # Replace with agent action selection
    observation, reward, done, info = env.step(action)

# Visualize results
env.plot_trade_history("trend_following_results")
env.plot_observation_history("trend_following_obs")
```

Sources: [gym_trading/tests/test_trend_following.py:12-33]()

## Environment Parameters

The `TrendFollowing` environment accepts the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| symbol | Currency pair to trade (e.g., 'LTC-USD') | - |
| fitting_file | Data file for fitting the scaler (previous day) | - |
| testing_file | Data file for trading simulation (current day) | - |
| max_position | Maximum allowed position size | 10 |
| window_size | Number of time steps in observation window | 100 |
| seed | Random seed for reproducibility | 1 |
| action_repeats | Number of steps to take after each action | 5 |
| training | If TRUE, randomize starting point | TRUE |
| format_3d | If TRUE, reshape observation for Conv networks | FALSE |
| reward_type | Method for calculating rewards | 'default' |
| transaction_fee | Whether to include fees in PnL | TRUE |
| ema_alpha | Decay factor for EMA smoothing | From config |

Sources: [gym_trading/envs/base_environment.py:26-68]()

## Visualization

The environment includes visualization capabilities to analyze trading performance:

1. `plot_trade_history()`: Displays three charts:
   - Midpoint prices with buy/sell executions
   - Inventory count over time
   - Realized PnL over time

2. `plot_observation_history()`: Shows the observation space as a heatmap

These visualizations help with understanding the agent's behavior and the environment dynamics during backtesting.

Sources: [gym_trading/utils/plot_history.py:96-198]()

---

# Page: Broker System

# Broker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [gym_trading/tests/test_broker.py](gym_trading/tests/test_broker.py)
- [gym_trading/utils/broker.py](gym_trading/utils/broker.py)

</details>



## Purpose and Scope

The Broker System is a core component of the crypto-rl framework that manages orders, positions, and calculates profit and loss (PnL) for trading agents. It serves as the intermediary between the trading environments and the simulated limit order book, ensuring proper execution of trading decisions and maintaining an accurate record of inventory and performance metrics.

This document covers the implementation details, architecture, and functionality of the Broker System. For information about the Trading Environments that use the Broker, see [Trading Environments](#4) and its sub-pages.

Sources: [gym_trading/utils/broker.py:11-303]()

## System Architecture

The Broker System consists of several interconnected components that work together to manage trading positions and orders:

```mermaid
classDiagram
    class Broker {
        +long_inventory: Position
        +short_inventory: Position
        +transaction_fee: bool
        +reset()
        +add(order)
        +remove(order)
        +flatten_inventory(bid_price, ask_price)
        +get_unrealized_pnl(bid_price, ask_price)
        +realized_pnl
        +step_limit_order_pnl(bid_price, ask_price, buy_volume, sell_volume, step)
    }
    
    class Position {
        +side: str
        +max_position: int
        +transaction_fee: bool
        +order: Order
        +position_count: int
        +add(order)
        +remove(netting_order)
        +step(bid_price, ask_price, buy_volume, sell_volume, step)
    }
    
    class Order {
        <<abstract>>
        +ccy: str
        +side: str
        +price: float
        +step: int
    }
    
    class MarketOrder {
        +DEFAULT_SIZE: float
    }
    
    class LimitOrder {
        +queue_ahead: float
        +executed: float
        +DEFAULT_SIZE: float
    }
    
    Broker "1" *-- "1" Position : long_inventory
    Broker "1" *-- "1" Position : short_inventory
    Position "1" o-- "0..n" Order : manages
    Order <|-- MarketOrder
    Order <|-- LimitOrder
```

The **Broker** class is the central component that:
1. Manages separate inventories for long and short positions
2. Processes order additions and removals
3. Calculates PnL metrics
4. Handles limit order execution logic

Sources: [gym_trading/utils/broker.py:11-34]()

## Broker Components

### Broker Class

The main class that coordinates all trading operations and inventory management. It maintains separate inventories for long and short positions, and provides methods for order management and PnL calculation.

Key attributes:
- `long_inventory`: Position object that tracks long positions
- `short_inventory`: Position object that tracks short positions
- `transaction_fee`: Boolean flag that determines whether trades incur fees

Key methods:
- `add(order)`: Adds a new order to the appropriate inventory
- `remove(order)`: Removes a position from inventory and returns realized PnL
- `flatten_inventory(bid_price, ask_price)`: Closes all open positions
- `get_unrealized_pnl(bid_price, ask_price)`: Calculates current unrealized profits
- `step_limit_order_pnl(...)`: Updates positions and PnL for limit orders every time step

Sources: [gym_trading/utils/broker.py:11-104](), [gym_trading/utils/broker.py:158-228]()

### Position Management

The Broker maintains separate inventories for long and short positions. Each position type is managed by a Position object that:

1. Tracks the number of open positions
2. Handles adding new positions
3. Manages removing (closing) positions
4. Calculates PnL for its positions

```mermaid
flowchart TD
    subgraph "Broker System"
        Broker["Broker"]
        LongInventory["Long Inventory<br>(Position)"]
        ShortInventory["Short Inventory<br>(Position)"]
        
        Broker --> LongInventory
        Broker --> ShortInventory
        
        subgraph "Order Types"
            MarketOrder["MarketOrder"]
            LimitOrder["LimitOrder"]
        end
        
        LongInventory --> MarketOrder
        LongInventory --> LimitOrder
        ShortInventory --> MarketOrder
        ShortInventory --> LimitOrder
    end
    
    subgraph "Trading Environment"
        Environment["Trading Environment"]
        Environment -- "Actions" --> Broker
        Broker -- "Position Info, PnL" --> Environment
    end
```

Sources: [gym_trading/utils/broker.py:26-32](), [gym_trading/utils/broker.py:46-77]()

## Core Functionality

### Order Processing

The Broker handles two types of orders:

1. **Market Orders**: Executed immediately at the current market price
2. **Limit Orders**: Placed on the order book and executed when market conditions meet the specified price

The Broker provides specialized methods for processing each type:

- Market orders are processed via `add()` and `remove()` methods
- Limit orders are processed through the `step_limit_order_pnl()` method, which simulates the order book's step-by-step execution

Sources: [gym_trading/utils/broker.py:46-77](), [gym_trading/utils/broker.py:179-228]()

### Position Netting

A key feature of the Broker is its ability to automatically net (cancel out) opposing positions:

```mermaid
sequenceDiagram
    participant TE as "Trading Environment"
    participant B as "Broker"
    participant L as "Long Inventory"
    participant S as "Short Inventory"
    
    Note over TE,S: Step Execution with Netting Logic
    
    TE->>B: step_limit_order_pnl(bid, ask, volumes, step)
    B->>L: step(parameters)
    L-->>B: is_long_order_filled = True
    B->>S: step(parameters)
    S-->>B: is_short_order_filled = False
    
    Note over B: Long order filled, check for netting
    
    alt Long order filled & short inventory > 0
        B->>L: pop_position()
        L-->>B: new_position
        B->>S: remove(netting_order=new_position)
        S-->>B: pnl from netting
    else Short order filled & long inventory > 0
        B->>S: pop_position()
        S-->>B: new_position
        B->>L: remove(netting_order=new_position)
        L-->>B: pnl from netting
    end
    
    B-->>TE: pnl, is_long_order_filled, is_short_order_filled
```

When a new position is opened, the Broker checks if there are any opposing positions that can be netted (closed) against it, which helps maintain balanced inventory.

Sources: [gym_trading/utils/broker.py:204-226]()

### PnL Calculation

The Broker calculates several types of PnL metrics:

1. **Realized PnL**: Profit/loss from closed positions
2. **Unrealized PnL**: Theoretical profit/loss from open positions based on current market prices
3. **Total PnL**: Combined realized and unrealized PnL

These metrics are used by the Trading Environment to calculate rewards for reinforcement learning agents.

Sources: [gym_trading/utils/broker.py:79-121]()

## Feature Extraction for RL Agents

The Broker provides several methods for extracting features that can be used by reinforcement learning agents:

1. **Order Distance to Midpoint**: Calculates how far an open order is from the current market midpoint
2. **Queue Position Features**: Provides normalized metrics on the order's position in the limit order book queue
3. **Inventory Features**: Information about current long and short inventory counts

Example of queue ahead features calculation:

```python
def get_queues_ahead_features(self) -> tuple:
    buy_queue = short_queue = 0.
    
    if self.long_inventory.order:
        queue = self.long_inventory.order.queue_ahead
        executions = self.long_inventory.order.executed
        trade_size = self.long_inventory.order.DEFAULT_SIZE
        buy_queue = (executions - queue) / (queue + trade_size)
    
    if self.short_inventory.order:
        queue = self.short_inventory.order.queue_ahead
        executions = self.short_inventory.order.executed
        trade_size = self.short_inventory.order.DEFAULT_SIZE
        short_queue = (executions - queue) / (queue + trade_size)
    
    return buy_queue, short_queue
```

These features help the agent understand the current state of its orders and positions in the market.

Sources: [gym_trading/utils/broker.py:230-273]()

## Integration with Trading Environments

The Broker System is integrated with the Trading Environments through a well-defined interface:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "Trading Environment"
    participant Broker as "Broker System"
    participant LOB as "Limit Order Book Simulation"
    
    Agent->>Env: action
    Env->>Broker: map_action_to_broker(action)
    
    alt Market Order
        Broker->>Broker: add(MarketOrder)
        Note over Broker: Order executed immediately
    else Limit Order
        Broker->>Broker: add(LimitOrder)
        Note over Broker: Order placed in queue
    end
    
    loop Each environment step
        Env->>Broker: step_limit_order_pnl(bid, ask, volumes, step)
        Broker->>LOB: Process against order book data
        LOB-->>Broker: Execution results
        Broker-->>Env: PnL, order status
    end
    
    Env->>Env: Calculate reward using PnL
    Env->>Agent: observation, reward, done, info
```

The Trading Environment translates agent actions into order operations and then calls the appropriate Broker methods. The Broker executes these orders against simulated market data and returns the results, which the Environment uses to calculate rewards.

Sources: [gym_trading/utils/broker.py:179-228](), [gym_trading/tests/test_broker.py:107-125]()

## Statistics and Performance Tracking

The Broker System includes comprehensive statistics tracking to evaluate trading performance:

| Statistic | Description |
|-----------|-------------|
| `realized_pnl` | Total profit/loss from closed positions |
| `total_trade_count` | Number of executed trades |
| `net_inventory_count` | Current net position (long - short) |
| `net_inventory_exposure` | Notional exposure in the market |
| `average_trade_pnl` | Average profit per trade |

Additionally, detailed statistics are available for both long and short inventories:
- Number of market orders
- Number of orders placed
- Number of orders updated
- Number of orders executed

These statistics help evaluate the performance of trading strategies and can be used for agent training and evaluation.

Sources: [gym_trading/utils/broker.py:123-157](), [gym_trading/utils/broker.py:276-303]()

## Conclusion

The Broker System is a critical component of the crypto-rl framework that bridges the gap between trading decisions and market execution. It provides a realistic simulation of order management, position tracking, and PnL calculation, enabling reinforcement learning agents to learn effective trading strategies in a simulated environment before deploying to real markets.

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indicators/ema.py](indicators/ema.py)
- [indicators/indicator.py](indicators/indicator.py)
- [indicators/rsi.py](indicators/rsi.py)
- [indicators/tests/test_indicators.py](indicators/tests/test_indicators.py)
- [indicators/tns.py](indicators/tns.py)

</details>



Technical indicators are mathematical calculations based on historical price and volume data that help identify patterns and signals for trading decisions. In the crypto-rl system, indicators serve as feature extractors that transform raw market data into meaningful signals used by reinforcement learning agents to make trading decisions.

This document covers the technical indicator framework and implementations available in the crypto-rl system. For information about how these indicators are used within trading environments, see [Trading Environments](#4).

## Indicator Framework Architecture

The indicator system is built on a flexible, extendable architecture that allows for various technical indicators to be implemented consistently and efficiently.

### Diagram: Technical Indicators Class Hierarchy

```mermaid
classDiagram
    class Indicator {
        <<abstract>>
        +__init__(label, window, alpha)
        +reset() abstract
        +step(**kwargs) abstract
        +calculate(*args, **kwargs) abstract
        +value property
        +label property
        +raw_value property
        +safe_divide(nom, denom) static
    }
    
    class RSI {
        +__init__(**kwargs)
        +reset()
        +step(price)
        +calculate()
        -last_price
        -ups
        -downs
    }
    
    class TnS {
        +__init__(**kwargs)
        +reset()
        +step(buys, sells)
        +calculate()
        -ups
        -downs
    }
    
    class ExponentialMovingAverage {
        +__init__(alpha)
        +step(value)
        +reset()
        +value property
        -_value
    }
    
    class IndicatorManager {
        +__init__()
        +get_labels()
        +add(name_and_indicator)
        +delete(index)
        +pop(index)
        +step(**kwargs)
        +reset()
        +get_value()
        -indicators
    }
    
    Indicator <|-- RSI
    Indicator <|-- TnS
    Indicator o-- ExponentialMovingAverage : "uses"
    IndicatorManager o-- Indicator : "manages"
```

Sources: 
- [indicators/indicator.py:9-125]()
- [indicators/rsi.py:6-89]()
- [indicators/tns.py:4-54]()
- [indicators/ema.py:9-52]()

## Base Indicator Class

The `Indicator` abstract base class defines the common interface for all technical indicators. It handles indicator value calculation, optional EMA smoothing, and provides utility methods.

Key features:

- **Initialization parameters**:
  - `label`: Indicator name
  - `window`: Rolling window size for calculations
  - `alpha`: Optional EMA decay rate(s) for smoothing

- **Abstract methods**:
  - `reset()`: Clears indicator values
  - `step(**kwargs)`: Updates indicator with new data
  - `calculate()`: Calculates indicator value

- **Properties**:
  - `value`: Returns the current indicator value (optionally EMA-smoothed)
  - `raw_value`: Returns the raw indicator value (without EMA smoothing)
  - `label`: Returns the indicator's label with window size and alpha (if applicable)

Sources:
- [indicators/indicator.py:9-125]()

### Diagram: Indicator Data Flow

```mermaid
flowchart TD
    Raw["Raw Market Data"] --> RSI["RSI Indicator"]
    Raw --> TnS["TnS Indicator"]
    
    RSI --> |"raw values"| RawOut["Raw Indicator Values"]
    TnS --> |"raw values"| RawOut
    
    RSI --> |"optional"| EMA["Exponential Moving Average"]
    TnS --> |"optional"| EMA
    
    EMA --> Smoothed["Smoothed Indicator Values"]
    
    RawOut --> IM["IndicatorManager"]
    Smoothed --> IM
    
    IM --> Features["Feature Vector for RL Agent"]
```

Sources:
- [indicators/indicator.py:44-59]()
- [indicators/indicator.py:61-84]()
- [indicators/indicator.py:128-223]()

## Implemented Indicators

The system currently implements two specialized technical indicators:

### Relative Strength Index (RSI)

The RSI indicator measures price momentum by comparing the magnitude of recent gains to recent losses.

Key characteristics:

- **Range**: Scaled to [-1, 1] (unlike traditional [0, 100])
- **Window**: Configurable rolling window size
- **Operation**: Tracks price changes using separate accumulators for upward and downward movements
- **Smoothing**: Optional EMA smoothing

Implementation details:
```
step(price):
    1. Calculate price percent change
    2. Add to appropriate accumulator (ups or downs)
    3. Maintain rolling window by removing oldest value
    4. Calculate current RSI value
    
calculate():
    1. Compute mean_ups and mean_downs
    2. gain = mean_ups - mean_downs
    3. loss = mean_ups + mean_downs
    4. return gain/loss (scaled to [-1, 1])
```

Sources:
- [indicators/rsi.py:6-89]()

### Time and Sales Indicator (TnS)

The TnS indicator measures trade flow imbalance by comparing buy and sell transactions.

Key characteristics:
- **Purpose**: Quantifies buying vs. selling pressure
- **Range**: Normalized to [-1, 1]
- **Interpretation**: Positive values indicate net buying pressure, negative values indicate net selling pressure
- **Smoothing**: Optional EMA smoothing

Implementation details:
```
step(buys, sells):
    1. Add current buy/sell volumes to respective accumulators
    2. Maintain rolling window by removing oldest values
    3. Calculate current TnS value
    
calculate():
    1. gain = ups - downs
    2. loss = ups + downs
    3. return gain/loss (scaled to [-1, 1])
```

Sources:
- [indicators/tns.py:4-54]()

## Exponential Moving Average (EMA)

The EMA component provides smoothing functionality for indicator values, calculating a weighted moving average where more recent values have greater weight.

Key features:
- **Performance**: O(1) time complexity for updates
- **Configuration**: Adjustable alpha parameter (decay factor)
- **Formula**: `New_EMA = (1-α) × Current_Value + α × Previous_EMA`

### Diagram: EMA Smoothing Process

```mermaid
sequenceDiagram
    participant I as "Indicator"
    participant E as "ExponentialMovingAverage"
    
    I->>I: calculate() raw value
    I->>E: step(value=raw_value)
    E->>E: Apply EMA formula
    Note right of E: New_EMA = (1-α) × Current_Value + α × Previous_EMA
    I->>I: value property access
    I->>E: value property access
    E-->>I: Return smoothed value
```

Sources:
- [indicators/indicator.py:51-59]()
- [indicators/ema.py:24-36]()

Helper functions:
- `load_ema(alpha)`: Creates appropriate EMA instance(s) based on parameters
- `apply_ema_all_data(ema, data)`: Applies EMA to an entire dataset
- `reset_ema(ema)`: Resets EMA instance(s)

Sources:
- [indicators/ema.py:55-132]()

## Indicator Manager

The `IndicatorManager` class provides a utility for managing multiple indicators simultaneously. This is particularly useful when using indicators with different window sizes or configurations.

Key features:
- Add/remove indicators
- Get labels for all managed indicators
- Update all indicators with a single function call
- Reset all indicators
- Retrieve values from all indicators as a feature vector

Usage example:
```python
# Create manager and add indicators
manager = IndicatorManager()
manager.add(('rsi_10', RSI(window=10)))
manager.add(('rsi_20', RSI(window=20)))
manager.add(('tns_10', TnS(window=10)))

# Update all indicators with new data
manager.step(price=100.0, buys=5.0, sells=3.0)

# Get all indicator values as a list
feature_vector = manager.get_value()
```

Sources:
- [indicators/indicator.py:128-223]()
- [indicators/tests/test_indicators.py:63-79]()

## Example Indicator Behavior

The table below demonstrates the expected behavior of indicators under different market conditions:

| Market Condition | RSI Value | TnS Value | Interpretation |
|------------------|-----------|-----------|----------------|
| Strong uptrend   | Near +1   | N/A       | Strong buying momentum |
| Strong downtrend | Near -1   | N/A       | Strong selling momentum |
| Heavy buy volume | N/A       | Near +1   | More buys than sells |
| Heavy sell volume| N/A       | Near -1   | More sells than buys |
| Balanced market  | Near 0    | Near 0    | No clear direction |

Sources:
- [indicators/tests/test_indicators.py:14-61]()

## Integration with Trading Environments

Technical indicators serve as feature extractors for the trading environments. The indicators process raw market data to generate signals that are incorporated into the observation space for reinforcement learning agents.

Integration workflow:
1. Indicators are instantiated and added to an `IndicatorManager`
2. Trading environments call `manager.step()` with new market data
3. The environment calls `manager.get_value()` to retrieve current indicator values
4. These values become part of the observation vector provided to the agent

This allows agents to base trading decisions on technical signals rather than raw price data alone.

Sources:
- [indicators/tests/test_indicators.py:109-130]()

## Adding New Indicators

To add a new technical indicator:

1. Create a new class that inherits from `Indicator`
2. Implement the required abstract methods:
   - `reset()`
   - `step(**kwargs)`
   - `calculate()`
3. Add the new indicator to an `IndicatorManager` for use in trading environments

This modular design allows for easy extension of the indicator framework.

Sources:
- [indicators/indicator.py:9-125]()

## Technical Considerations

Important technical points about the indicator implementation:

1. Indicators require a warm-up period equal to their window size before producing meaningful values
2. All indicators are normalized to [-1, 1] range for consistent scaling
3. The system supports both raw indicator values and EMA-smoothed values
4. Indicators are designed for incremental updates to support real-time trading environments

Sources:
- [indicators/indicator.py:22-25]()
- [indicators/rsi.py:37-40]()
- [indicators/tns.py:34-36]()

---

# Page: Indicator Framework

# Indicator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indicators/ema.py](indicators/ema.py)
- [indicators/indicator.py](indicators/indicator.py)
- [indicators/rsi.py](indicators/rsi.py)
- [indicators/tests/test_indicators.py](indicators/tests/test_indicators.py)
- [indicators/tns.py](indicators/tns.py)

</details>



The Indicator Framework provides a standardized system for creating, managing, and applying technical indicators used in feature engineering for reinforcement learning trading strategies. This framework enables consistent calculation of technical market indicators with support for various time windows and smoothing methods.

Sources: [indicators/indicator.py:9-125](), [indicators/indicator.py:128-223]()

## 1. Framework Overview

The Indicator Framework implements a component-based architecture for technical indicators that:

- Provides a consistent interface for all market indicators
- Supports incremental updates with each market data step
- Enables configurable time windows for historical calculations
- Offers optional exponential moving average (EMA) smoothing
- Provides tools for managing multiple indicators together

Technical indicators in this framework are designed to output normalized values, typically in the range of [-1, 1], making them suitable as inputs for machine learning models.

Sources: [indicators/indicator.py:9-125](), [indicators/ema.py:9-52]()

## 2. Architecture

The framework is built around an abstract base class (`Indicator`) that defines the common interface, with concrete implementations for specific technical indicators (e.g., RSI, TnS). The `IndicatorManager` provides a container that handles collections of indicators together.

```mermaid
classDiagram
    class Indicator {
        <<abstract>>
        +window: int
        +_value: float
        +all_history_queue: deque
        +ema: ExponentialMovingAverage
        +reset()
        +step(**kwargs)
        +calculate() float
        +value property
        +label property
        +raw_value property
    }
    
    class IndicatorManager {
        +indicators: list
        +get_labels() list
        +add(name_and_indicator)
        +delete(index)
        +pop(index)
        +step(**kwargs)
        +reset()
        +get_value() list
    }
    
    class ExponentialMovingAverage {
        +alpha: float
        +_value: float
        +step(value)
        +reset()
        +value property
    }
    
    class RSI {
        +last_price: float
        +ups: float
        +downs: float
        +step(price)
        +calculate() float
    }
    
    class TnS {
        +ups: float
        +downs: float
        +step(buys, sells)
        +calculate() float
    }
    
    Indicator <|-- RSI
    Indicator <|-- TnS
    Indicator --> ExponentialMovingAverage
    IndicatorManager o-- Indicator
```

Sources: [indicators/indicator.py:9-125](), [indicators/indicator.py:128-223](), [indicators/ema.py:9-52](), [indicators/rsi.py:6-89](), [indicators/tns.py:4-54]()

## 3. Base Indicator Class

The `Indicator` abstract base class is the foundation of the framework, defining the interface all indicators must implement:

```mermaid
flowchart TB
    subgraph "Indicator Lifecycle"
        init["Initialize Indicator<br>with window size and alpha"]
        step["step(**kwargs)<br>Update with new data"]
        calc["calculate()<br>Compute indicator value"]
        get["value property<br>Get current value (raw or EMA)"]
        
        init --> step
        step --> calc
        calc --> step
        step --> get
    end
```

Key components of the `Indicator` class:

1. **Initialization**: Sets up the indicator with a specified window size and optional EMA smoothing.
2. **History Queue**: A `deque` with max length of `window` to store recent history.
3. **Updating**: The `step()` method updates the indicator with new market data.
4. **Calculation**: The `calculate()` method computes the indicator value at the current time step.
5. **Value Access**: Several properties to access calculated values (raw or smoothed).
6. **Reset**: Ability to clear history and reset state.

Sources: [indicators/indicator.py:9-125]()

### 3.1 Key Methods and Properties

The `Indicator` base class defines the following important methods and properties:

- **reset()**: Clears the history queue and resets internal values
- **step(**kwargs)**: Updates the indicator with new data
- **calculate()**: Computes the indicator value based on current state
- **value**: Property to get the current indicator value (potentially EMA-smoothed)
- **raw_value**: Property to get the unsmoothed indicator value
- **label**: Property to get a string identifier for the indicator (includes window and alpha if applicable)

Sources: [indicators/indicator.py:33-109]()

## 4. Indicator Manager

The `IndicatorManager` class provides a container for managing multiple indicators:

```mermaid
flowchart LR
    subgraph "Indicator Manager"
        add["add(name, indicator)"]
        step["step(**kwargs)"]
        get["get_value()"]
        
        add --> step
        step --> get
    end
    
    subgraph "Indicators"
        ind1["RSI (window=5)"]
        ind2["RSI (window=10)"]
        ind3["TnS (window=20)"]
    end
    
    add --> Indicators
    Indicators --> step
    get --> vals["List of all<br>indicator values"]
```

The manager is designed to:

1. Add, delete, and manage multiple indicators together
2. Update all indicators simultaneously with new market data
3. Retrieve all indicator values in a flat list
4. Reset all indicators at once
5. Get labels for all managed indicators

This is particularly useful for creating feature stacks with different window sizes or parameter combinations.

Sources: [indicators/indicator.py:128-223](), [indicators/tests/test_indicators.py:63-79](), [indicators/tests/test_indicators.py:109-131]()

## 5. EMA Smoothing

The framework provides optional exponential moving average (EMA) smoothing through the `ExponentialMovingAverage` class and helper functions:

```mermaid
flowchart TD
    subgraph "EMA Integration"
        ind["Indicator"]
        raw["Raw Value"]
        ema["ExponentialMovingAverage"]
        smoothed["Smoothed Value"]
        
        ind --> raw
        raw --> ema
        ema --> smoothed
        smoothed --> "indicator.value"
        raw --> "indicator.raw_value"
    end
```

Key features of EMA integration:

1. **Optional Smoothing**: Indicators can be configured with no smoothing (`alpha=None`), single alpha smoothing, or multiple alpha values.
2. **Alpha Configuration**: The decay factor (alpha) controls how much weight is given to historical values. Higher alpha values (closer to 1) result in slower-moving averages.
3. **Multiple EMAs**: A single indicator can produce multiple EMA-smoothed outputs with different decay rates.
4. **Transparency**: The raw values are always accessible via the `raw_value` property.

Sources: [indicators/ema.py:9-52](), [indicators/ema.py:55-73](), [indicators/indicator.py:11-27](), [indicators/indicator.py:70-109]()

## 6. Implemented Indicators

The framework includes two concrete indicator implementations:

### 6.1 RSI (Relative Strength Index)

The `RSI` class implements a modified Relative Strength Index that:

- Tracks price momentum over a specified window
- Outputs normalized values in the range [-1, 1] instead of the traditional [0, 100]
- Calculates the imbalance between upward and downward price movements
- Incrementally updates with each new price observation

```python
# Key RSI calculation
def calculate(self) -> float:
    mean_downs = abs(self.safe_divide(nom=self.downs, denom=self.window))
    mean_ups = self.safe_divide(nom=self.ups, denom=self.window)
    gain = mean_ups - mean_downs
    loss = mean_ups + mean_downs
    return self.safe_divide(nom=gain, denom=loss)
```

Sources: [indicators/rsi.py:6-89](), [indicators/tests/test_indicators.py:13-35]()

### 6.2 TnS (Time and Sales)

The `TnS` class implements a time and sales (trade flow) imbalance indicator that:

- Tracks the imbalance between buy and sell transaction volumes
- Outputs normalized values in the range [-1, 1]
- Takes buy and sell volumes as inputs for each step
- Calculates the ratio of net flow (buys-sells) to total flow (buys+sells)

```python
# Key TnS calculation
def calculate(self) -> float:
    gain = round(self.ups - self.downs, 6)
    loss = round(self.ups + self.downs, 6)
    return self.safe_divide(nom=gain, denom=loss)
```

Sources: [indicators/tns.py:4-54](), [indicators/tests/test_indicators.py:38-61]()

## 7. Usage in Trading Environments

The Indicator Framework is designed to be used with the trading environments in the reinforcement learning system:

```mermaid
flowchart LR
    subgraph "Market Data"
        price["Price Data"]
        volume["Volume Data"]
        trades["Trade Data"]
    end
    
    subgraph "Indicator Framework" 
        im["IndicatorManager"]
        rsi["RSI Indicators"]
        tns["TnS Indicators"]
    end
    
    subgraph "Trading Environment"
        env["BaseEnvironment"]
        obs["Observation Space"]
    end
    
    price --> rsi
    trades --> tns
    volume --> tns
    rsi --> im
    tns --> im
    im --> obs
    obs --> env
```

The indicator values are used to:

1. Create standardized feature inputs for the reinforcement learning agents
2. Provide market condition signals with bounded ranges (typically [-1, 1])
3. Capture different market dynamics across multiple timeframes
4. Enable technical analysis-based trading strategies

When integrating indicators into trading environments:
- Multiple indicators with different window sizes are typically combined
- Indicator outputs may be stacked with other features like position information
- Raw and EMA-smoothed versions can be used together to capture different time horizons

Sources: [indicators/indicator.py:128-223](), [indicators/tests/test_indicators.py:109-131]()

## 8. Extending the Framework

The framework is designed to be extensible, allowing the creation of custom technical indicators:

1. Create a new class that inherits from the `Indicator` base class
2. Implement the required methods (`reset()`, `step()`, `calculate()`)
3. Define the internal logic for your indicator
4. Add it to an `IndicatorManager` for use in trading environments

To create a custom indicator:
1. Define how market data should be processed in the `step()` method
2. Maintain any necessary state variables for your calculations
3. Implement the `calculate()` method to return a normalized value

Sources: [indicators/indicator.py:9-125](), [indicators/rsi.py:6-89](), [indicators/tns.py:4-54]()

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/dqn.py](agent/dqn.py)

</details>



## Purpose and Scope

This page documents the reinforcement learning agents implemented in the crypto-rl repository. These agents interact with the [Trading Environments](#4) to learn optimal trading strategies. The current implementation focuses on Deep Q-Network (DQN) agents with various enhancements. For information about the environments these agents interact with, see [Trading Environments](#4).

## Agent Architecture Overview

The reinforcement learning agents in crypto-rl are implemented by wrapping the Keras-RL API. The framework is designed to be extensible, with the current focus on DQN-based agents.

```mermaid
flowchart TD
    subgraph "Agent Implementation"
        DQNAgent["DQN Agent"]
        NN["Neural Networks"]
        Memory["Experience Replay"]
    end
    
    subgraph "Training Process"
        Training["Agent Training"]
        Checkpoint["Model Checkpoints"]
        Logging["Performance Logging"]
    end
    
    subgraph "Environment Interaction"
        Env["Gym Trading Environment"]
        Observations["State Observations"]
        Actions["Trading Actions"]
        Rewards["PnL Rewards"]
    end
    
    DQNAgent --> NN
    DQNAgent --> Memory
    DQNAgent --> Training
    Training --> Checkpoint
    Training --> Logging
    Env --> Observations
    Observations --> DQNAgent
    DQNAgent --> Actions
    Actions --> Env
    Env --> Rewards
    Rewards --> DQNAgent
```

Sources: [agent/dqn.py:13-76]()

## Agent Implementation

The primary agent implementation is the DQN (Deep Q-Network) agent, which includes several enhancements over the standard Q-learning approach. The `Agent` class in the repository serves as a wrapper around Keras-RL's DQNAgent, providing convenience methods for model creation, training, and testing.

```mermaid
classDiagram
    class Agent {
        +String name
        +env
        +model
        +memory
        +agent
        +neural_network_type
        +__init__(number_of_training_steps, gamma, load_weights, etc.)
        +create_model(name)
        +_create_cnn_model()
        +_create_mlp_model()
        +start()
    }
    
    class DQNAgent {
        +model
        +memory
        +enable_dueling_network
        +enable_double_dqn
        +fit()
        +test()
        +save_weights()
        +load_weights()
    }
    
    class SequentialMemory {
        +limit
        +window_length
    }
    
    Agent --> DQNAgent : uses
    Agent --> SequentialMemory : creates
```

Sources: [agent/dqn.py:13-76]()

### Key Features

The DQN implementation includes several advanced features that enhance learning efficiency and stability:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Dueling Architecture | Separates state value and action advantage estimation | Enabled via `enable_dueling_network=True` |
| Double Q-Learning | Uses separate networks for action selection and evaluation | Enabled via `enable_double_dqn=True` |
| Experience Replay | Stores and reuses past experiences to break correlations | Implemented with `SequentialMemory` |
| Target Network | Stabilizes learning by updating target values less frequently | Updated every 1000 steps |
| Epsilon-Greedy Exploration | Balances exploration and exploitation | Handled by Keras-RL |

Sources: [agent/dqn.py:59-69]()

## Neural Network Architectures

The agent supports two types of neural network architectures for function approximation: Convolutional Neural Network (CNN) and Multi-Layer Perceptron (MLP). Both networks take observations from the trading environment and output Q-values for each possible action.

### CNN Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(state observations)"] --> Conv1["Conv2D Layer\n5 filters, 10x1 kernel\nstride 5x1"]
    Conv1 --> Conv2["Conv2D Layer\n5 filters, 5x1 kernel\nstride 2x1"]
    Conv2 --> Conv3["Conv2D Layer\n5 filters, 4x1 kernel\nstride 2x1"]
    Conv3 --> Flatten["Flatten Layer"]
    Flatten --> Dense["Dense Layer\n256 units"]
    Dense --> Output["Output Layer\naction_space.n units"]
```

Sources: [agent/dqn.py:91-111]()

### MLP Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(state observations)"] --> Dense1["Dense Layer\n256 units"]
    Dense1 --> Dense2["Dense Layer\n256 units"]
    Dense2 --> Flatten["Flatten Layer"]
    Flatten --> Output["Output Layer\naction_space.n units"]
```

Sources: [agent/dqn.py:113-126]()

## Training and Testing Workflow

The agent's training and testing process is managed through the `start()` method, which handles both training and evaluation based on configuration.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Callbacks
    participant FileSystem
    
    Note over Agent: Initialize agent with parameters
    
    alt Load Weights
        Agent->>FileSystem: Load pre-trained weights
    end
    
    alt Training Mode
        Agent->>Callbacks: Setup checkpoints & logging
        Agent->>Environment: fit(environment, callbacks)
        loop For nb_steps
            Environment->>Agent: Provide observation
            Agent->>Agent: Select action (ε-greedy)
            Agent->>Environment: Take action
            Environment->>Agent: Return reward, next state
            Agent->>Agent: Store experience in memory
            Agent->>Agent: Sample batch from memory
            Agent->>Agent: Update Q-network
            
            alt Every target_model_update steps
                Agent->>Agent: Update target network
            end
            
            alt Every checkpoint interval
                Agent->>FileSystem: Save model checkpoint
            end
        end
        Agent->>FileSystem: Save final weights
    else Testing Mode
        Agent->>Environment: test(environment)
        loop For nb_episodes
            Environment->>Agent: Provide observation
            Agent->>Agent: Select best action
            Agent->>Environment: Take action
            Environment->>Agent: Return reward, next state
        end
    end
```

Sources: [agent/dqn.py:128-178]()

### Training Process

During training:
1. The agent interacts with the environment for the specified number of steps
2. Experiences are stored in the replay memory
3. The agent periodically samples batches from memory to update the Q-network
4. Model checkpoints are saved at regular intervals
5. Training logs are written to a JSON file
6. Final weights are saved upon completion

Sources: [agent/dqn.py:149-175]()

### Testing Process

During testing:
1. The agent loads pre-trained weights
2. It runs through a specified number of episodes
3. Actions are selected greedily (no exploration)
4. Results can be visualized if the `visualize` parameter is set to `True`

Sources: [agent/dqn.py:176-178]()

## Configuration Options

The `Agent` class accepts several parameters that allow for customization of the learning process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `number_of_training_steps` | Total number of steps for training | 1e5 |
| `gamma` | Discount factor for future rewards | 0.999 |
| `load_weights` | Whether to load pre-trained weights | False |
| `visualize` | Whether to visualize the environment | False |
| `dueling_network` | Use dueling network architecture | True |
| `double_dqn` | Use double DQN approach | True |
| `nn_type` | Neural network type ('mlp' or 'cnn') | 'mlp' |

Additional environment-specific parameters can be passed as keyword arguments to the constructor.

Sources: [agent/dqn.py:16-37]()

## Integration with Trading Environments

The agent is designed to work seamlessly with the Gym trading environments defined in the repository. The following diagram illustrates how the agent integrates with the trading environments:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Components"
        Agent["Agent Class\n(agent/dqn.py)"]
        DQNAgent["Keras-RL DQNAgent"]
        NNModels["Neural Network Models\n(CNN/MLP)"]
        Memory["Experience Replay\nSequentialMemory"]
    end
    
    subgraph "Trading Environment Components"
        GymEnv["Gym Trading Environment"]
        BaseEnv["BaseEnvironment"]
        MM["MarketMaker Environment"]
        TF["TrendFollowing Environment"]
        Broker["Broker System"]
    end
    
    subgraph "Training/Testing Flow"
        DataPipeline["Data Pipeline"]
        Features["Feature Extraction"]
        Rewards["Reward Calculation"]
        Actions["Action Mapping"]
    end
    
    Agent --> DQNAgent
    Agent --> NNModels
    Agent --> Memory
    DQNAgent --> GymEnv
    GymEnv --> BaseEnv
    BaseEnv --> MM
    BaseEnv --> TF
    MM --> Broker
    TF --> Broker
    GymEnv --> Features
    GymEnv --> Rewards
    Agent --> Actions
    Actions --> Broker
    DataPipeline --> Features
```

Sources: [agent/dqn.py:46-56](), [agent/dqn.py:166-178]()

## Usage Example

To create and train a DQN agent with the market maker environment:

1. Import the necessary modules
2. Create an agent instance with appropriate parameters
3. Call the `start()` method to begin training or testing

The agent will automatically handle the interaction with the environment, including:
- Converting observations to appropriate format for the neural network
- Selecting actions based on the learned policy
- Processing rewards and updating the Q-network
- Saving model checkpoints and weights

Sources: [agent/dqn.py:128-178]()

---

# Page: DQN Agent

# DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dqn.py](agent/dqn.py)

</details>



This document details the Deep Q-Network (DQN) agent implementation in the crypto-rl framework. The DQN agent is responsible for learning optimal trading strategies through interaction with the trading environments. For information about the broader reinforcement learning approach, see [Reinforcement Learning Agents](#6), and for details on experiment configuration and execution, see [Experimentation](#7).

## Purpose and Role

The DQN Agent serves as the decision-making entity within the reinforcement learning system. It receives observations from trading environments, selects actions using a neural network model, and learns from the rewards received after each action. The agent leverages deep Q-learning techniques to approximate the optimal action-value function.

```mermaid
flowchart LR
    subgraph "Trading Environment"
        Env["gym_trading Environment"]
        Broker["Broker System"]
        LOB["Limit Order Book"]
    end
    
    subgraph "DQN Agent"
        Model["Q-Network Model"]
        Memory["SequentialMemory"]
        PolicyModule["Policy Module"]
    end
    
    Env -- "Observation" --> Model
    Model -- "Q-Values" --> PolicyModule
    PolicyModule -- "Action (buy/sell/hold)" --> Env
    Env -- "Reward, Next Observation" --> DQN["DQN Algorithm"]
    DQN -- "Update Weights" --> Model
    Memory -- "Experience" --> DQN
    Broker <--> Env
    Broker <--> LOB
```

Sources: [agent/dqn.py:13-76](). This diagram illustrates the interaction between the DQN Agent and the Trading Environment.

## Implementation Details

The DQN agent implementation is based on Keras-RL, a popular reinforcement learning library that works with Keras, and includes advanced techniques like double DQN and dueling network architecture.

### Agent Class Structure

```mermaid
classDiagram
    class Agent {
        +name: str
        +env: gym.Env
        +model: Sequential
        +memory: SequentialMemory
        +agent: DQNAgent
        +__init__(number_of_training_steps, gamma, etc.)
        +create_model(name): Sequential
        +_create_cnn_model(): Sequential
        +_create_mlp_model(): Sequential
        +start(): None
    }
    
    class DQNAgent {
        +model: Model
        +target_model: Model
        +memory: SequentialMemory
        +policy: Policy
        +compile(optimizer, metrics)
        +fit(env, callbacks, nb_steps)
        +test(env, nb_episodes)
    }
    
    class SequentialMemory {
        +limit: int
        +window_length: int
        +append(observation, action, reward)
        +sample(batch_size): tuple
    }
    
    Agent --> DQNAgent : creates
    Agent --> SequentialMemory : creates
    DQNAgent --> SequentialMemory : uses
```

Sources: [agent/dqn.py:13-179]()

### Key Components

The `Agent` class in `agent/dqn.py` encapsulates:

1. **Neural Network Models**: The agent can use either a CNN or MLP architecture for Q-value approximation
2. **Experience Replay Memory**: A `SequentialMemory` buffer stores and samples experiences for learning
3. **DQN Algorithm**: Implements double DQN and dueling network architectures for improved learning
4. **Training and Testing Logic**: Methods to train the agent on environments and evaluate performance

## Neural Network Architectures

The DQN Agent supports two types of neural network architectures:

| Architecture | Description | Use Case |
|--------------|-------------|----------|
| MLP (Multi-Layer Perceptron) | A simple feedforward network with two hidden layers (256 units each) | For simpler feature spaces or when features lack spatial structure |
| CNN (Convolutional Neural Network) | Uses convolutional layers to extract patterns from input features | For structured features where spatial relationships are important |

Sources: [agent/dqn.py:78-126]()

### MLP Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(Observation Space)"] --> Dense1["Dense Layer\n(256 units, ReLU)"]
    Dense1 --> Dense2["Dense Layer\n(256 units, ReLU)"]
    Dense2 --> Flatten["Flatten Layer"]
    Flatten --> Output["Output Layer\n(Action Space, Softmax)"]
```

Sources: [agent/dqn.py:113-126]()

### CNN Architecture

```mermaid
flowchart LR
    Input["Input Layer\n(Observation Space)"] --> Conv1["Conv2D Layer\n(5 filters, 10x1 kernel)"]
    Conv1 --> Conv2["Conv2D Layer\n(5 filters, 5x1 kernel)"]
    Conv2 --> Conv3["Conv2D Layer\n(5 filters, 4x1 kernel)"]
    Conv3 --> Flatten["Flatten Layer"]
    Flatten --> Dense["Dense Layer\n(256 units, ReLU)"]
    Dense --> Output["Output Layer\n(Action Space, Softmax)"]
```

Sources: [agent/dqn.py:91-111]()

## Agent Configuration

The `Agent` class accepts a variety of parameters to customize its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `number_of_training_steps` | Number of steps to train the agent | 1e5 |
| `gamma` | Discount factor for future rewards | 0.999 |
| `load_weights` | Whether to load existing weights | False |
| `visualize` | Whether to visualize the environment during training/testing | False |
| `dueling_network` | Whether to use dueling network architecture | True |
| `double_dqn` | Whether to use double DQN for Q-value approximation | True |
| `nn_type` | Neural network type ('mlp' or 'cnn') | 'mlp' |

Sources: [agent/dqn.py:16-37]()

### Advanced DQN Features

The implementation includes several advanced features:

1. **Double DQN**: Uses two networks to reduce overestimation of Q-values
2. **Dueling Network**: Separates state value and action advantage estimation for better learning
3. **Experience Replay**: Stores and randomly samples past experiences to break correlations in the training data
4. **Target Network**: Periodically updated to stabilize learning

Sources: [agent/dqn.py:59-69]()

## Training and Testing Workflow

The agent's `start()` method serves as the entry point for both training and testing:

```mermaid
flowchart TB
    Start["Agent.start()"] --> CheckWeights{"Load Weights?"}
    CheckWeights -- "Yes" --> LoadWeights["Load Existing Weights"]
    CheckWeights -- "No" --> CheckMode
    LoadWeights --> CheckMode{"Training Mode?"}
    
    CheckMode -- "Yes" --> Setup["Set Up Callbacks:\n- ModelIntervalCheckpoint\n- FileLogger"]
    Setup --> Train["agent.fit()\n- Execute Training\n- Log Progress"]
    Train --> SaveWeights["Save Final Weights"]
    
    CheckMode -- "No" --> Test["agent.test()\n- Evaluate Agent\n- Log Results"]
    
    SaveWeights --> End
    Test --> End
```

Sources: [agent/dqn.py:128-178]()

### Training Process

During training:

1. The agent initializes with a warm-up period (500 steps)
2. Training runs for the specified number of steps
3. Model checkpoints are saved every 250,000 steps
4. Training logs are recorded every 100 steps
5. Final weights are saved upon completion

Sources: [agent/dqn.py:149-175]()

### Testing Process

When testing:

1. The agent loads pre-trained weights
2. It runs for a specified number of episodes (default: 2)
3. Performance metrics are logged and reported

Sources: [agent/dqn.py:176-178]()

## Integration with Trading Environments

The DQN Agent interfaces with trading environments through the OpenAI Gym interface. It:

1. Receives observations from the environment's observation space
2. Selects actions within the environment's action space
3. Processes rewards to update its policy
4. Continues this loop until training is complete or episodes end

```mermaid
sequenceDiagram
    participant Agent as DQN Agent
    participant Env as Trading Environment
    
    Agent->>Env: reset()
    Env->>Agent: initial observation
    
    loop Training/Testing Loop
        Agent->>Agent: Select action from policy
        Agent->>Env: step(action)
        Env->>Agent: observation, reward, done, info
        Agent->>Agent: Store experience in memory
        Agent->>Agent: Sample batch from memory
        Agent->>Agent: Update Q-network
        
        alt done == True
            Env->>Agent: Episode end
            Agent->>Env: reset()
            Env->>Agent: initial observation
        end
    end
```

Sources: [agent/dqn.py:166-178]()

## Practical Considerations

- The agent saves weights and logs in the `dqn_weights` directory, creating it if it doesn't exist
- Weight filenames include the environment name and neural network type for easy identification
- The learning rate is fixed at 3e-4, which is a commonly used value for Adam optimizer in DQN implementations
- The memory buffer is limited to 10,000 experiences, which represents the agent's recent history

Sources: [agent/dqn.py:53-70](), [agent/dqn.py:134-144]()

This implementation provides a flexible and robust DQN agent that can be applied to various trading strategies in the crypto-rl framework, with the ability to easily switch between different neural network architectures and algorithmic improvements.

---

# Page: Experimentation

# Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiment.py](experiment.py)

</details>



## Purpose

The Experimentation system in crypto-rl provides the framework for configuring, executing, and evaluating reinforcement learning experiments for cryptocurrency trading. This includes setting up the environment, configuring the agent parameters, training the model, and evaluating its performance.

For information about the reinforcement learning agents themselves, see [Reinforcement Learning Agents](#6).
For details on the trading environments used in experiments, see [Trading Environments](#4).

Sources: [experiment.py:1-113](), [README.md:73-79]()

## Experiment Configuration

The `experiment.py` file serves as the main entry point for running experiments. It provides a comprehensive set of command-line arguments to configure various aspects of the experiment:

### Command Line Arguments

The following table shows the key configuration parameters available when running experiments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| window_size | 100 | Number of time steps to include in each observation |
| max_position | 5 | Maximum number of positions that can be held in broker's inventory |
| fitting_file | demo_LTC-USD_20190926.csv.xz | Data set for fitting the z-score scaler (previous day) |
| testing_file | demo_LTC-USD_20190926.csv.xz | Data set for training the agent (current day) |
| symbol | LTC-USD | Name of currency pair or instrument |
| id | trend-following-v0 | Environment ID ('trend-following-v0' or 'market-maker-v0') |
| number_of_training_steps | 1e5 | Number of steps to train the agent |
| gamma | 0.99 | Discount factor for future rewards |
| seed | 1 | Random number seed for reproducibility |
| action_repeats | 5 | Number of steps to pass between agent actions |
| load_weights | False | Load saved weights if TRUE, otherwise start from scratch |
| visualize | False | Render environment on screen if TRUE |
| training | True | If TRUE agent learns, if FALSE agent is tested |
| reward_type | default | Method for calculating environment rewards (see Reward Types) |
| nn_type | cnn | Neural network architecture: 'cnn' or 'mlp' |
| dueling_network | True | Use Dueling architecture in DQN if TRUE |
| double_dqn | True | Use double DQN for Q-value estimation if TRUE |

Sources: [experiment.py:6-101]()

### Reward Types

The experiment system offers multiple reward formulations that significantly impact agent learning:

| Reward Type | Description |
|-------------|-------------|
| default | Inventory count * change in midpoint price returns |
| default_with_fills | Default reward + closed trade PnL |
| realized_pnl | Change in realized PnL between time steps |
| differential_sharpe_ratio | Implements the Differential Sharpe Ratio as described in academic literature |
| asymmetrical | Extended version of default with rewards for fills above/below midpoint |
| trade_completion | Reward generated per trade's round trip |

Sources: [experiment.py:65-88]()

## Experiment Execution Architecture

### Experiment Component Diagram
```mermaid
graph TD
    experiment["experiment.py"] -->|"creates"| Agent["agent.dqn.Agent"]
    experiment -->|"parses"| args["ArgumentParser"]
    Agent -->|"interacts with"| Environment["gym_trading Environment"]
    Environment -->|"uses"| Broker["Broker"]
    Environment -->|"processes"| Features["CSV Feature Files"]
    Agent -->|"trains"| Model["DQN Model"]
    Model -->|"saves"| Weights["Model Weights"]
```

Sources: [experiment.py:1-113](), [README.md:15-24]()

### Experiment Execution Flow
```mermaid
sequenceDiagram
    participant Main as "experiment.py:main()"
    participant Agent as "Agent"
    participant Start as "Agent.start()"
    participant Env as "Environment"
    participant Broker as "Broker"
    
    Main->>Agent: "create(kwargs)"
    Note over Main,Agent: "Creates agent with configuration from ArgumentParser"
    Main->>Start: "agent.start()"
    
    loop "Training Loop"
        Start->>Env: "reset()"
        Note over Start,Env: "Initialize environment with data"
        loop "Episode Loop"
            Start->>Start: "select_action(state)"
            Start->>Env: "step(action)"
            Env->>Broker: "map_action_to_broker(action)"
            Broker-->>Env: "execution_results"
            Env->>Env: "calculate_reward()"
            Env-->>Start: "next_state, reward, done, info"
            Start->>Agent: "update_model(state, action, reward, next_state)"
            
            alt "done == True"
                Start->>Env: "reset()"
            end
        end
    end
```

Sources: [experiment.py:104-112]()

## Training Workflow

The training workflow in crypto-rl involves these key steps:

1. **Data Preparation**:
   - Ensure feature data is available in the `data_recorder/database/data_exports/` folder
   - If not available, see [Data Recording](#3) for how to record and export data

2. **Experiment Configuration**:
   - Determine appropriate parameters for your experiment
   - Configure environment type, reward function, neural network architecture, etc.

3. **Experiment Execution**:
   - Run the experiment using the command line:
     ```bash
     python3 experiment.py --window_size=50 --load_weights=False --fitting_file=your_data.csv.xz
     ```

4. **Training Process**:
   - The `main()` function in `experiment.py` creates an Agent instance with specified parameters
   - The agent interacts with the environment through sequential observations, actions, and rewards
   - Training progress is logged for monitoring performance

5. **Result Analysis**:
   - Evaluate agent performance using metrics like PnL, Sharpe ratio, etc.
   - Model weights are saved for later use in testing or deployment

Sources: [experiment.py:104-112](), [README.md:170-183]()

## Implementation Details

The core implementation of the experimentation system is relatively compact:

```python
def main(kwargs):
    LOGGER.info(f'Experiment creating agent with kwargs: {kwargs}')
    agent = Agent(**kwargs)
    LOGGER.info(f'Agent created. {agent}')
    agent.start()
```

This function in `experiment.py` shows the simplicity of the experiment execution flow:
1. Log the experiment parameters
2. Create an agent with the specified parameters
3. Start the agent's training/testing process

The actual complexity lies in the Agent class and its interaction with the environment, which are covered in [Reinforcement Learning Agents](#6) and [Trading Environments](#4).

Sources: [experiment.py:104-112]()

## Command Line Examples

### Basic Training Example
```bash
python3 experiment.py --window_size=100 --id=trend-following-v0 --reward_type=default --training=True
```

### Training with Custom Neural Network Settings
```bash
python3 experiment.py --window_size=50 --nn_type=cnn --dueling_network=True --double_dqn=True
```

### Testing a Trained Agent
```bash
python3 experiment.py --load_weights=True --training=False --visualize=True
```

Sources: [README.md:180-183](), [experiment.py:1-112]()

## Integration with Overall System

### System Context Diagram
```mermaid
graph TD
    subgraph "Data Pipeline"
        DataRecording["Data Recording"] -->|"records to"| Database["Arctic Tickstore"]
        Database -->|"processed by"| Simulator["Simulator"]
        Simulator -->|"exports to"| CSVFiles["CSV Feature Files"]
    end
    
    subgraph "Experiment System"
        CSVFiles -->|"loaded by"| DataPipeline["DataPipeline"]
        DataPipeline -->|"feeds"| TradingEnv["Trading Environment"]
        ExperimentPy["experiment.py"] -->|"configures"| Agent["DQN Agent"]
        ExperimentPy -->|"configures"| TradingEnv
        Agent <-->|"interacts with"| TradingEnv
    end
    
    subgraph "Evaluation"
        Agent -->|"saves"| ModelWeights["Model Weights"]
        TradingEnv -->|"produces"| Metrics["Performance Metrics"]
    end
```

The experiment system serves as the integration point connecting all components of the crypto-rl framework. It configures both the agent and environment, initiates the training process, and manages the evaluation of results.

Sources: [README.md:15-24](), [experiment.py:1-113]()

---

# Page: Experiment Configuration

# Experiment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiment.py](experiment.py)

</details>



## Purpose and Scope

This document details the configuration options for running reinforcement learning experiments in the crypto-rl framework. It covers all available parameters for customizing trading environments, agent behavior, reward functions, and neural network architecture. For information about the actual training process and execution flow, see [Training Workflow](#7.2).

## Configuration Overview

The crypto-rl framework uses a command-line argument system to configure experiments. All configuration parameters are defined in the main experiment script with sensible defaults, allowing for quick setup while maintaining flexibility for customization.

```mermaid
flowchart TD
    subgraph "Experiment Configuration"
        direction LR
        CLI["Command Line Arguments"]
        CONFIG["Configuration Parameters"]
        AGENT["Agent Instance"]
        CLI --> CONFIG
        CONFIG --> AGENT
    end
    
    subgraph "System Components"
        ENV["Trading Environment"]
        NN["Neural Network"]
        REWARD["Reward Function"]
        DATA["Data Pipeline"]
    end
    
    AGENT --> ENV
    AGENT --> NN
    CONFIG --> ENV
    CONFIG --> NN
    CONFIG --> REWARD
    CONFIG --> DATA
    
    ENV --> REWARD
```

Sources: [experiment.py:6-101]()

## Command-Line Parameters

The experiment configuration is controlled through command-line arguments defined in `experiment.py`. Below is a comprehensive table of available parameters, their default values, and descriptions:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `window_size` | 100 | Number of time lags to include in the observation |
| `max_position` | 5 | Maximum number of positions that can be held in inventory |
| `fitting_file` | 'demo_LTC-USD_20190926.csv.xz' | Data set for fitting the z-score scaler (previous day) |
| `testing_file` | 'demo_LTC-USD_20190926.csv.xz' | Data set for training the agent (current day) |
| `symbol` | 'LTC-USD' | Name of currency pair or instrument |
| `id` | 'trend-following-v0' | Environment ID: 'trend-following-v0' or 'market-maker-v0' |
| `number_of_training_steps` | 1e5 | Number of steps to train the agent |
| `gamma` | 0.99 | Discount factor for future rewards |
| `seed` | 1 | Random number seed for reproducibility |
| `action_repeats` | 5 | Number of steps to skip between agent actions |
| `load_weights` | False | Load saved weights if True, otherwise start fresh |
| `visualize` | False | Render midpoint price on screen during execution |
| `training` | True | If True, agent learns; if False, agent is evaluated |
| `reward_type` | 'default' | Method for calculating environment rewards |
| `nn_type` | 'cnn' | Neural network architecture: 'cnn' or 'mlp' |
| `dueling_network` | True | Use dueling architecture in DQN if True |
| `double_dqn` | True | Use double DQN for Q-value estimation if True |

Sources: [experiment.py:6-101]()

## Configuration Categories

The parameters can be grouped into four main categories that affect different aspects of the experiment:

```mermaid
graph TD
    subgraph "Experiment Configuration"
        direction LR
        A["Data Configuration"] 
        B["Environment Configuration"]
        C["Agent Configuration"]
        D["Training Configuration"]
    end
    
    A --> |"fitting_file<br>testing_file<br>symbol<br>window_size"| DATA["Data Pipeline"]
    B --> |"id<br>max_position<br>reward_type"| ENV["Trading Environment"]
    C --> |"nn_type<br>dueling_network<br>double_dqn"| DQN["DQN Agent"]
    D --> |"number_of_training_steps<br>gamma<br>action_repeats<br>seed<br>training<br>load_weights"| TRAIN["Training Process"]
    
    DATA --> ENV
    ENV --> DQN
    DQN --> TRAIN
```

Sources: [experiment.py:6-101]()

### Data Configuration

These parameters control the data sources and preprocessing for the experiment:

- **fitting_file**: Specifies the dataset used for fitting normalization parameters (typically from a previous day). The default is `demo_LTC-USD_20190926.csv.xz`.
- **testing_file**: Specifies the dataset used for training or testing the agent (typically the current day). The default is also `demo_LTC-USD_20190926.csv.xz`.
- **symbol**: The cryptocurrency trading pair to be used, e.g., `LTC-USD`.
- **window_size**: The number of past time steps (lags) to include in each observation, defaulting to 100.

All data files are expected to be in compressed CSV format with features extracted from limit order book data.

Sources: [experiment.py:16-23](), [experiment.py:24-27](), [experiment.py:7-10]()

### Environment Configuration

These parameters define the trading environment the agent will interact with:

- **id**: Specifies which environment type to use. Options are:
  - `trend-following-v0`: Environment for market order-based trend following strategies
  - `market-maker-v0`: Environment for limit order-based market making strategies
- **max_position**: The maximum inventory size the broker can hold, defaulting to 5 positions.
- **reward_type**: Determines how rewards are calculated (detailed in the Reward Types section below).

Sources: [experiment.py:28-33](), [experiment.py:11-15](), [experiment.py:65-88]()

### Agent Configuration

These parameters configure the reinforcement learning agent:

- **nn_type**: Neural network architecture to use. Options are:
  - `cnn`: Convolutional Neural Network (default)
  - `mlp`: Multi-Layer Perceptron
- **dueling_network**: When `True` (default), uses a dueling network architecture which separates value and advantage estimation.
- **double_dqn**: When `True` (default), uses Double DQN which helps reduce overestimation of Q-values.

Sources: [experiment.py:89-100]()

### Training Configuration

These parameters control the training process:

- **number_of_training_steps**: Number of steps to train the agent (default: 100,000).
- **gamma**: Discount factor for future rewards (default: 0.99).
- **action_repeats**: Number of environment steps to skip between agent actions (default: 5).
- **seed**: Random seed for reproducibility (default: 1).
- **training**: When `True` (default), runs in training mode; when `False`, runs in evaluation mode.
- **load_weights**: When `True`, loads saved weights; when `False` (default), starts training from scratch.
- **visualize**: When `True`, renders the environment; when `False` (default), runs without visualization.

Sources: [experiment.py:34-64]()

## Reward Types

The `reward_type` parameter is particularly important as it defines how the agent is incentivized. The following reward functions are available:

| Reward Type | Description |
|-------------|-------------|
| `default` | inventory count × change in midpoint price returns |
| `default_with_fills` | default reward + closed trade PnL |
| `realized_pnl` | change in realized profit and loss between time steps |
| `differential_sharpe_ratio` | reward based on online Sharpe ratio calculation |
| `asymmetrical` | extended version of default with additional rewards for fills above/below midpoint and penalties for unrealized PnL |
| `trade_completion` | reward generated per trade's round trip |

The choice of reward function significantly impacts the trading strategy the agent will learn. For example:
- `default` encourages position-taking aligned with price movements
- `realized_pnl` focuses solely on actual profits
- `differential_sharpe_ratio` balances returns against risk
- `trade_completion` rewards successful round-trip trades regardless of intermediate fluctuations

Sources: [experiment.py:65-88]()

## Running an Experiment

Experiments are run through the `experiment.py` script, which parses the command-line arguments and initializes the agent with the specified configuration:

```mermaid
sequenceDiagram
    participant User
    participant Experiment as experiment.py
    participant Agent as DQN Agent
    participant Environment as Trading Environment
    
    User->>Experiment: python experiment.py [args]
    Experiment->>Experiment: Parse arguments
    Experiment->>Agent: Create Agent(**kwargs)
    Agent->>Environment: Create environment with config
    Experiment->>Agent: agent.start()
    Agent->>Environment: Interact for training/evaluation
    Environment->>Agent: observations, rewards
    Agent->>Agent: Update model (if training)
```

The experiment flow follows these steps:
1. Command-line arguments are parsed into a configuration dictionary
2. An agent is created with this configuration
3. The agent initializes its environment based on the configuration
4. The agent's `start()` method begins the training or evaluation process

Sources: [experiment.py:104-112]()

## Example Usage

To run an experiment with default settings:

```bash
python experiment.py
```

To customize the experiment, specify the desired parameters:

```bash
python experiment.py --id market-maker-v0 --window_size 50 --max_position 10 --reward_type realized_pnl --nn_type mlp --number_of_training_steps 500000
```

This command configures:
- A market-maker environment
- Observation window of 50 time steps
- Maximum position size of 10
- Realized PnL reward function
- MLP neural network architecture
- 500,000 training steps

Sources: [experiment.py:104-112]()

## Configuration Impact Diagram

This diagram illustrates how different configuration parameters impact specific components of the system:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        window["window_size"]
        maxpos["max_position"]
        fit["fitting_file"]
        test["testing_file"]
        sym["symbol"]
        envid["id"]
        steps["number_of_training_steps"]
        gammap["gamma"]
        seedp["seed"]
        repeat["action_repeats"]
        load["load_weights"]
        viz["visualize"]
        train["training"]
        reward["reward_type"]
        nn["nn_type"]
        duel["dueling_network"]
        double["double_dqn"]
    end
    
    subgraph "System Components"
        data["Data Pipeline"]
        obs["Observation Space"]
        broker["Broker"]
        env["Trading Environment"]
        rew["Reward Calculator"]
        model["Neural Network"]
        train_loop["Training Loop"]
    end
    
    fit --> data
    test --> data
    sym --> data
    
    window --> obs
    
    maxpos --> broker
    
    envid --> env
    
    reward --> rew
    
    nn --> model
    duel --> model
    double --> model
    
    steps --> train_loop
    gammap --> train_loop
    seedp --> train_loop
    repeat --> train_loop
    load --> train_loop
    viz --> train_loop
    train --> train_loop
```

Sources: [experiment.py:6-101]()

## Conclusion

The experiment configuration system in crypto-rl provides a flexible framework for customizing all aspects of the reinforcement learning trading system. By adjusting these parameters, researchers can explore different trading strategies, neural network architectures, and reward functions to optimize algorithmic trading performance.

For more information on how to execute the training workflow after configuring your experiment, see [Training Workflow](#7.2).

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/dqn.py](agent/dqn.py)
- [experiment.py](experiment.py)

</details>



## Purpose and Scope

This document describes the end-to-end workflow for training and evaluating reinforcement learning agents within the Crypto-RL system. It covers the process from data preparation through agent training to evaluation. For information about experiment configuration options, see [Experiment Configuration](#7.1).

## Overview

The training workflow in Crypto-RL follows a standard reinforcement learning approach where agents interact with trading environments to learn optimal strategies. The implementation uses Keras-RL with either CNN or MLP neural network architectures to learn trading policies through a DQN (Deep Q-Network) algorithm.

Sources: [experiment.py:103-112](), [agent/dqn.py:128-179]()

## Training Workflow Diagram

```mermaid
flowchart TD
    subgraph "1. Data Preparation"
        A1["CSV Feature Files"]
        A2["Fitting File<br>for Z-Score Standardization"]
        A3["Testing File<br>for Training/Testing"]
    end

    subgraph "2. Environment Setup"
        B1["Create Gym Environment<br>trend-following-v0 or market-maker-v0"]
        B2["Configure Parameters<br>window_size, max_position, etc."]
    end

    subgraph "3. Agent Creation"
        C1["Initialize DQN Agent"]
        C2["Create Neural Network<br>CNN or MLP"]
        C3["Configure Memory"]
    end

    subgraph "4. Training Process"
        D1["agent.fit()"]
        D2["Exploration/Exploitation"]
        D3["Q-Network Updates"]
        D4["Checkpoint Saving"]
    end

    subgraph "5. Evaluation"
        E1["agent.test()"]
        E2["Performance Metrics"]
    end

    A1 --> A2
    A1 --> A3
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C2
    C1 --> C3
    C2 --> D1
    C3 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> E1
    D3 --> E1
    E1 --> E2
```

Sources: [experiment.py:1-112](), [agent/dqn.py:1-179]()

## Entry Point: experiment.py

The training workflow begins with `experiment.py`, which serves as the entry point for running training experiments. This script:

1. Parses command-line arguments to configure the experiment
2. Creates an Agent instance with the specified parameters
3. Starts the agent training or testing process

```mermaid
sequenceDiagram
    participant User
    participant Experiment as "experiment.py"
    participant Agent as "Agent class"
    participant Env as "Gym Environment"
    participant DQN as "DQN Agent"
    
    User->>Experiment: Run with CLI arguments
    Experiment->>Agent: Create Agent(**kwargs)
    Agent->>Env: Create environment
    Agent->>Agent: Create model (CNN/MLP)
    Agent->>DQN: Initialize DQN Agent
    Experiment->>Agent: Start training/testing
    Agent->>DQN: Call fit() or test()
    DQN->>Env: Interact with environment
    DQN->>DQN: Update Q-network
    DQN->>Agent: Return results
    Agent->>Agent: Save model weights
```

Sources: [experiment.py:1-112](), [agent/dqn.py:128-179]()

## Training Configuration Options

The experiment can be configured with numerous parameters, which can be specified via command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| window_size | 100 | Number of lags to include in the observation |
| max_position | 5 | Maximum number of positions in inventory |
| fitting_file | demo_LTC-USD_20190926.csv.xz | File for Z-score standardization fitting |
| testing_file | demo_LTC-USD_20190926.csv.xz | File for training/testing the agent |
| symbol | LTC-USD | Currency pair or instrument |
| id | trend-following-v0 | Environment ID (trend-following-v0 or market-maker-v0) |
| number_of_training_steps | 1e5 | Steps to train the agent for |
| gamma | 0.99 | Discount factor for future rewards |
| action_repeats | 5 | Steps to take between actions |
| load_weights | False | Whether to load saved weights |
| visualize | False | Whether to render the environment |
| training | True | Training (True) or testing (False) mode |
| reward_type | default | Method for calculating rewards |
| nn_type | cnn | Neural network type (cnn or mlp) |
| dueling_network | True | Whether to use dueling network architecture |
| double_dqn | True | Whether to use double DQN |

Sources: [experiment.py:6-100]()

## Step 1: Data Preparation

Before training can begin, you need to have prepared data in the correct format:

1. Record limit order book data (see [Data Recording](#3))
2. Process the data to extract stationary features (see [Simulator](#3.3))
3. Export features to compressed CSV files in `data_recorder/database/data_exports/`

The training process requires two data files:
- **Fitting file**: Used to fit the Z-score standardization parameters (typically previous day's data)
- **Testing file**: Used for actual training or evaluation (typically current day's data)

Sources: [README.md:145-168]()

## Step 2: Agent Creation

The Agent is created in the `main()` function of `experiment.py`:

```mermaid
classDiagram
    class Agent {
        +__init__(number_of_training_steps, gamma, load_weights, visualize, dueling_network, double_dqn, nn_type, **kwargs)
        +create_model(name) : Sequential
        +_create_cnn_model() : Sequential
        +_create_mlp_model() : Sequential
        +start() : None
    }
    
    class DQNAgent {
        +fit(env, callbacks, nb_steps, log_interval, verbose, visualize)
        +test(env, nb_episodes, visualize)
        +save_weights(weights_filename)
        +load_weights(weights_filename)
    }
    
    class SequentialMemory {
        +limit
        +window_length
    }
    
    Agent --> DQNAgent : creates
    Agent --> SequentialMemory : creates
```

The Agent initialization process:
1. Creates a gym trading environment
2. Creates a neural network model (CNN or MLP)
3. Sets up a memory buffer (SequentialMemory)
4. Creates a DQNAgent with the model and memory
5. Compiles the agent with an optimizer and metrics

Sources: [agent/dqn.py:13-70]()

## Step 3: Model Architecture

The Agent class supports two types of neural networks:

### CNN Architecture
Used when `nn_type='cnn'`:
- Input shape: (memory_frame_stack, *observation_space.shape)
- Three convolutional layers with filter sizes (5, 5, 5)
- Kernel sizes (10×1, 5×1, 4×1) and strides (5×1, 2×1, 2×1)
- Flatten layer
- Dense layer with 256 units and ReLU activation
- Output layer with action_space.n units and softmax activation

### MLP Architecture
Used when `nn_type='mlp'`:
- Input shape: (memory_frame_stack, *observation_space.shape)
- Two dense layers with 256 units and ReLU activation
- Flatten layer
- Output layer with action_space.n units and softmax activation

Sources: [agent/dqn.py:78-126]()

## Step 4: Training Process

The training process is initiated by calling `Agent.start()`. If `training=True`, it:

1. Sets up output directories for model weights
2. Configures the weight filename based on environment and NN type
3. Loads existing weights if `load_weights=True`
4. Sets up callbacks for checkpointing and logging
5. Calls `agent.fit()` to start the training process
6. Saves the final weights after training

```mermaid
flowchart TD
    A["Agent.start()"]
    B["Setup output directory<br>./agent/dqn_weights/"]
    C["Configure weight filename<br>dqn_{env_name}_{nn_type}_weights.h5f"]
    D{"load_weights?"}
    E["Load existing weights"]
    F{"training?"}
    G["Setup callbacks<br>(ModelIntervalCheckpoint, FileLogger)"]
    H["agent.fit()<br>Train for number_of_training_steps"]
    I["Save final weights"]
    J["agent.test()<br>Test for nb_episodes=2"]
    
    A --> B
    B --> C
    C --> D
    D -- "Yes" --> E
    D -- "No" --> F
    E --> F
    F -- "Yes" --> G
    G --> H
    H --> I
    F -- "No" --> J
```

During training (`agent.fit()`), the agent:
1. Interacts with the environment by taking actions
2. Receives observations, rewards, and done signals
3. Updates its Q-network based on experiences
4. Periodically saves checkpoints and logs

Sources: [agent/dqn.py:128-176]()

## Step 5: Evaluation

If `training=False`, the agent enters evaluation mode and:
1. Loads the saved weights from the specified path
2. Calls `agent.test()` with `nb_episodes=2`
3. Records performance metrics for analysis

Evaluation is useful for testing a pre-trained agent's performance on new data or comparing different training strategies.

Sources: [agent/dqn.py:176-178]()

## Saving and Loading Models

Models are saved as HDF5 files in the `./agent/dqn_weights/` directory. The naming convention is:
```
dqn_{environment_name}_{neural_network_type}_weights.h5f
```

During training, checkpoint weights are saved periodically (every 250,000 steps) with the format:
```
dqn_{environment_name}_weights_{step}.h5f
```

A log file is also created with the format:
```
dqn_{environment_name}_log.json
```

To continue training from saved weights, set `load_weights=True` when running the experiment.

Sources: [agent/dqn.py:134-159]()

## Running a Training Experiment

To run a training experiment, execute `experiment.py` with the desired parameters:

```
python3 experiment.py --window_size=50 --weights=False --fitting_file=demo_LTC-USD_20190926.csv.xz --testing_file=demo_LTC-USD_20190926.csv.xz --symbol=LTC-USD --id=trend-following-v0 --number_of_training_steps=100000 --nn_type=cnn
```

This command will:
1. Create a trend-following environment for LTC-USD
2. Initialize a DQN agent with a CNN architecture
3. Train the agent for 100,000 steps
4. Save the trained weights to disk

For testing a pre-trained agent, set `--training=False` and `--load_weights=True`.

Sources: [README.md:178-184](), [experiment.py:1-112]()