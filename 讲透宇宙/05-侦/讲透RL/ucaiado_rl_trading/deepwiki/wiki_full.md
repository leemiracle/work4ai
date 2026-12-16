# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book_sim.gif](book_sim.gif)
- [data/original/.gitignore](data/original/.gitignore)

</details>



This document provides a comprehensive overview of the rl_trading repository, a reinforcement learning framework designed for developing algorithmic trading strategies in Brazilian financial markets, particularly interest rate futures. The system combines order book simulation, reinforcement learning algorithms, and market microstructure analysis to train agents that can make trading decisions directly from high-frequency market data.

For detailed setup instructions, see [Quick Start](#1.1). For architectural deep-dives, see [System Architecture](#1.2). For specific component documentation, refer to [market_sim Package](#2) and [market_gym Package](#3).

## System Purpose and Capabilities

The rl_trading framework serves as a research and development platform for algorithmic trading strategies using reinforcement learning. The system processes real historical order book data from the Brazilian BVMF/B3 exchange and creates a realistic simulation environment where learning agents can develop trading policies through trial and error.

Key capabilities include:
- **Order Book Simulation**: Reconstructs historical limit order book dynamics from exchange data
- **Reinforcement Learning**: Implements Q-learning with tile coding function approximation
- **Brazilian Market Focus**: Specialized for DI1 interest rate futures contracts
- **Multiple Agent Types**: Supports various trading algorithms from random baseline to sophisticated learning agents
- **Risk Management**: Integrated position limits and hedging mechanisms
- **Real-time Visualization**: Order book rendering and performance monitoring

Sources: [README.md:1-45]()

## High-Level System Architecture

The system follows a layered architecture with clear separation between application logic, framework components, and data processing:

### System Components Overview

```mermaid
graph TB
    subgraph "Application Layer"
        MSA["market_sim.agent<br/>CLI Entry Point"]
        RUN["market_sim.run.Run<br/>Simulation Orchestrator"]
        AGENTS["market_sim._agents<br/>Agent Implementations"]
    end
    
    subgraph "Framework Layer (market_gym)"
        CORE["market_gym.core<br/>Env, Agent, RewardWrapper"]
        ENVS["market_gym.envs<br/>Environment System"]
        LOB["market_gym.lob<br/>Order Book Engine"]
        UTILS["market_gym.utils<br/>Utilities"]
    end
    
    subgraph "Environment Implementations"
        YIELD["market_gym.envs.YieldCrvEnv<br/>Interest Rate Trading"]
        STOCK["market_gym.envs.StcknOptEnv<br/>Stock & Options"]
    end
    
    subgraph "Data Processing"
        PREPROCESS["Preprocessing Scripts<br/>BVMF Data Cleaning"]
        PARSER["market_gym.lob.LineParser<br/>Order Book Parsing"]
    end
    
    subgraph "External Data Sources"
        BVMF["BVMF/B3 Exchange Files<br/>Order Books & Settlements"]
    end
    
    MSA --> RUN
    RUN --> AGENTS
    RUN --> CORE
    CORE --> ENVS
    ENVS --> YIELD
    ENVS --> STOCK
    ENVS --> LOB
    LOB --> PARSER
    BVMF --> PREPROCESS
    PREPROCESS --> PARSER
```

Sources: [README.md:24-30]()

## Core Framework Components

The system is built around several key classes that provide the foundation for market simulation and agent learning:

| Component | File Location | Primary Classes | Purpose |
|-----------|---------------|----------------|---------|
| **Core Framework** | `market_gym/core.py` | `Env`, `Agent`, `RewardWrapper` | Base classes for environments and agents |
| **Environment System** | `market_gym/envs/` | `YieldCrvEnv`, `Simulator` | Trading environment implementations |
| **Order Book Engine** | `market_gym/lob/` | `BvmfFileMatching`, `LimitOrderBook` | Order book reconstruction and matching |
| **Application Layer** | `market_sim/` | `Run`, `BasicAgent`, `QLearningAgent` | High-level simulation control and agent implementations |

### Agent Learning Architecture

```mermaid
graph TB
    subgraph "Agent Hierarchy"
        BASIC["market_sim._agents.BasicAgent<br/>Base Trading Logic"]
        QL["market_sim._agents.QLearningAgent<br/>Reinforcement Learning"]
        RANDOM["market_sim._agents.RandomAgent<br/>Baseline Agent"]
    end
    
    subgraph "Learning Components"
        VF["ValueFunction<br/>Q-table Approximation"]
        TILE["TileCoding<br/>Function Approximation"]
        POLICY["ε-greedy Policy<br/>Exploration Strategy"]
    end
    
    subgraph "Market Interface"
        STATE["Market State<br/>OFI, Prices, Spreads"]
        ACTIONS["Trading Actions<br/>BEST_BID, BEST_OFFER"]
        REWARDS["Reward Functions<br/>PnL, OFI-based"]
    end
    
    BASIC --> QL
    BASIC --> RANDOM
    QL --> VF
    VF --> TILE
    QL --> POLICY
    STATE --> QL
    QL --> ACTIONS
    ACTIONS --> REWARDS
    REWARDS --> QL
```

Sources: [README.md:5-9]()

## Data Processing Pipeline

The system processes raw BVMF exchange data through a multi-stage pipeline to create clean, simulation-ready order book data:

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Raw Exchange Data"
        OFER["OFER_CPA_BMF_*.zip<br/>OFER_VDA_BMF_*.zip<br/>Order Book Messages"]
        AJUSTES["ajustes.tsv<br/>Settlement Prices"]
        CONFIG["config.txt, du.txt<br/>Market Configuration"]
    end
    
    subgraph "Preprocessing Layer"
        EXTRACT["extract_data()<br/>Parse & Filter Messages"]
        CLEAN["market_gym.lob.LimitOrderBook<br/>Data Cleaning & Validation"]
        PARSER["market_gym.lob.LineParser<br/>Message Processing"]
    end
    
    subgraph "Processed Data"
        TEMP["data/temp/<br/>Intermediate Files"]
        FINAL["data/preprocessed/<br/>Simulation-Ready Data"]
    end
    
    subgraph "Runtime Components"
        MATCHING["market_gym.lob.BvmfFileMatching<br/>Order Matching Engine"]
        ENV["Environment State<br/>Order Books, Prices, OFI"]
    end
    
    OFER --> EXTRACT
    AJUSTES --> EXTRACT
    CONFIG --> EXTRACT
    EXTRACT --> PARSER
    PARSER --> CLEAN
    CLEAN --> TEMP
    TEMP --> FINAL
    FINAL --> MATCHING
    MATCHING --> ENV
```

Sources: [README.md:33-34]()

## Usage and Entry Points

The primary interface to the system is through the command-line module `market_sim.agent`, which provides a unified entry point for running different types of trading simulations:

```bash
python -m market_sim.agent [-h] [-t] [-d] [-s] [-m] <OPTION>
```

Key parameters:
- `<OPTION>`: Agent type (QLearning, Random, etc.)
- `-t`: Number of trials per simulation
- `-d`: Date of market data file
- `-m`: Month of the simulation period  
- `-s`: Number of sessions per trial

The system generates comprehensive log files for post-simulation analysis and supports real-time visualization of order book dynamics and agent performance.

## Research Context

This framework was developed as part of a quantitative finance dissertation at FGV University, focusing on developing interest rate trading strategies using reinforcement learning and tile coding function approximation. The approach makes no assumptions about market dynamics, instead learning directly from historical high-frequency order book data.

The architecture draws inspiration from Udacity's smartcab project and OpenAI's Gym framework, adapting these concepts for financial market simulation and algorithmic trading research.

Sources: [README.md:5-9](), [README.md:24-30](), [README.md:37-41]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book_sim.gif](book_sim.gif)
- [data/original/.gitignore](data/original/.gitignore)
- [market_sim/agent.py](market_sim/agent.py)

</details>



This page provides a step-by-step guide to running your first reinforcement learning trading simulation using the rl_trading framework. It covers basic setup, data requirements, and execution of trading agents on Brazilian interest rate futures markets.

For detailed information about the system architecture, see [System Architecture](#1.2). For comprehensive documentation of agent implementations, see [Agent Framework](#2.2).

## Prerequisites

The framework requires Python 2.7 and specific dependencies as outlined in the installation requirements:

| Library | Purpose |
|---------|---------|
| Bintrees | Red-black tree implementation for order book management |
| Matplotlib | Visualization and plotting |
| NumPy | Numerical computations |
| Pandas | Data manipulation and analysis |
| Seaborn | Statistical data visualization |
| BeautifulSoup | HTML/XML parsing for data processing |

Sources: [README.md:13-20]()

## Data Setup

Before running simulations, you need preprocessed market data in the correct directory structure:

```mermaid
graph TD
    A["data/"] --> B["preprocessed/"]
    B --> C["YYYYMMDD/"]
    C --> D["YYYYMMDD_instrument_contract_new.zip"]
    
    E["Example:"] --> F["data/preprocessed/20170201/"]
    F --> G["20170201_DI1F21_DI1F19_new.zip"]
```

**Data Directory Structure**

The framework expects data files organized by date, with each trading day containing zipped order book data for specific instrument combinations.

Sources: [README.md:33-34](), [market_sim/agent.py:110-141]()

## Running Your First Simulation

### Basic Command Structure

The main entry point uses the `market_sim.agent` module with the following syntax:

```bash
python -m market_sim.agent <AGENT_TYPE> [OPTIONS]
```

### Command Flow Diagram

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Run as "Run Class"
    participant Env as "Environment"
    participant Agent as "Trading Agent"
    participant Sim as "Simulator"
    
    CLI->>Run: "python -m market_sim.agent qlearning"
    Run->>Run: "parse arguments via argparse"
    Run->>Env: "set_environment() creates YieldCrvEnv"
    Run->>Agent: "set_agent() creates QLearningAgent"
    Run->>Sim: "Simulator(env, display=False)"
    Sim->>Sim: "run(n_trials, n_sessions)"
    Sim->>CLI: "simulation results and logs"
```

**Core Simulation Components**

Sources: [market_sim/agent.py:616-706](), [market_sim/agent.py:172-285]()

### Example Commands

#### 1. Q-Learning Agent (Single Trial)
```bash
python -m market_sim.agent qlearning -t 1 -d 20170201
```

This runs a `QLearningAgent` for one trial using data from February 1st, 2017.

#### 2. Random Agent with Visualization
```bash
python -m market_sim.agent random -t 5 -viz
```

This runs a `RandomAgent` for 5 trials with real-time order book visualization enabled.

#### 3. Multiple Sessions
```bash
python -m market_sim.agent qlearning -t 10 -s 5 -m 201702
```

This runs 10 trials across 5 different trading sessions from February 2017 data.

### Command Line Arguments

| Flag | Long Form | Description | Default |
|------|-----------|-------------|---------|
| `-t` | `--trials` | Number of trials per session | 1 |
| `-d` | `--date` | Specific date (YYYYMMDD format) | None |
| `-s` | `--sessions` | Number of sessions per trial | 1 |
| `-m` | `--month` | Month of data to use (YYYYMM) | 201702 |
| `-viz` | `--visualization` | Enable real-time LOB visualization | False |
| `-v` | `--version` | Agent version number | None |
| `-i` | `--instr` | Primary instrument to trade | DI1F21 |

Sources: [market_sim/agent.py:637-659]()

## Agent Types and Environment Setup

### Available Agent Types

```mermaid
graph TB
    subgraph "Agent Types"
        QL["qlearning<br/>QLearningAgent"]
        RND["random<br/>RandomAgent"] 
        DQ["domino_q<br/>Domino QLearningAgent"]
        DR["domino_rand<br/>Domino RandomAgent"]
    end
    
    subgraph "Environment Setup"
        ENV["YieldCrvEnv"]
        INSTR["Instruments: DI1F19, DI1F21, DI1F23"]
        HEDGE["Hedging Strategy"]
        REWARD["Reward Function"]
    end
    
    subgraph "Risk Management"
        POS["Position Limits"]
        GAIN["f_gain: 100000"]
        LOSS["f_loss: -100000"]
    end
    
    QL --> ENV
    RND --> ENV
    ENV --> INSTR
    ENV --> REWARD
    ENV --> POS
    POS --> GAIN
    POS --> LOSS
```

**Agent-Environment Configuration**

Sources: [market_sim/agent.py:163-170](), [market_sim/agent.py:398-562](), [market_sim/agent.py:673-685]()

### Environment Configuration Process

The `Run.set_environment()` method configures the trading environment with these key steps:

1. **NextStopTime Setup**: Creates time synchronization for order books using `matching_engine.NextStopTime`
2. **Settlement Data**: Loads Brazilian market settlement prices using `di_utilities.Settlements`  
3. **Duration Calculation**: Computes time-to-expiration for each contract using `di_utilities.calulateDI1expirationDays`
4. **Environment Creation**: Instantiates `YieldCrvEnv` via `make('YieldCurve')`

Sources: [market_sim/agent.py:287-371]()

## Understanding Simulation Output

### Log Files and Results

Simulations generate several types of output:

| Output Type | Location | Description |
|-------------|----------|-------------|
| Agent Logs | Generated automatically | Trading decisions and state transitions |
| Q-table Data | `data/qtables/` | Learned value functions for Q-learning agents |
| Performance Metrics | Console output | PnL, duration, reward statistics |
| Domino Stats | `dominostats.json` | Specialized metrics for Domino platform |

### Key Performance Metrics

The framework tracks several performance indicators:

- **final_pnl**: Profit and loss per trial
- **final_duration**: Portfolio duration exposure 
- **final_reward**: Cumulative reward earned
- **avg_pnl**: Average PnL across trials
- **avg_duration**: Average duration exposure

Sources: [market_sim/agent.py:268-284]()

## File Structure Overview

```mermaid
graph TD
    subgraph "Core Framework"
        MS["market_sim/agent.py<br/>Main Entry Point"]
        MGE["market_gym/envs/<br/>Environment System"]
        MGA["market_gym/Agent<br/>Base Agent Class"]
    end
    
    subgraph "Agent Implementations"
        QL["_agents/QLearningAgent"]
        RND["_agents/RandomAgent"] 
        BASIC["_agents/BasicAgent"]
    end
    
    subgraph "Data Processing"
        DATA["data/preprocessed/<br/>Market Data"]
        LOB["market_gym/lob/<br/>Order Book Processing"]
    end
    
    MS --> MGE
    MS --> QL
    MS --> RND
    QL --> BASIC
    RND --> BASIC
    BASIC --> MGA
    MGE --> LOB
    DATA --> LOB
```

**Framework Structure**

Sources: [market_sim/agent.py:25-34]()

## Next Steps

After successfully running your first simulation:

1. **Explore Different Agents**: Try various agent types and versions using the `-v` flag
2. **Configure Rewards**: Learn about reward function options in [Environment System](#3.2)
3. **Analyze Results**: Use the visualization tools documented in [Visualization](#3.4.1)
4. **Optimize Parameters**: Understand agent parameters in [Agent Framework](#2.2)
5. **Process New Data**: Learn data preprocessing in [Data Processing Scripts](#3.5)

For production deployment and advanced configuration, see [Development and Deployment](#5).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book_sim.gif](book_sim.gif)
- [data/original/.gitignore](data/original/.gitignore)
- [market_gym/README.md](market_gym/README.md)
- [market_sim/README.md](market_sim/README.md)

</details>



This document describes the overall architecture of the rl_trading system, showing how the main application layer (`market_sim`), core framework (`market_gym`), and data processing components interact to create a reinforcement learning environment for Brazilian interest rate trading. For information about running simulations, see [Quick Start](#1.1). For detailed framework documentation, see [market_gym Package](#3).

## Overall System Architecture

The rl_trading system follows a layered architecture with clear separation between the application interface, core framework, and data processing components:

### High-Level System Components

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["market_sim.agent CLI Entry Point"]
        Run["Run Class"]
        MSA["market_sim._agents Agent Implementations"]
    end
    
    subgraph "Core Framework (market_gym)"
        CORE["market_gym.core Base Classes"]
        ENVS["market_gym.envs Environment System"]
        LOB["market_gym.lob Order Book Processing"]
        UTILS["market_gym.utils Utilities"]
    end
    
    subgraph "Environment Implementations"
        YIELD["YieldCrvEnv Interest Rate Trading"]
        STOCK["StcknOptEnv Stock & Options"]
    end
    
    subgraph "Data Pipeline"
        PREPROCESS["Preprocessing Scripts"]
        PARSER["Data Parser & Cleaner"]
        BVMF["BVMF/B3 Exchange Data"]
    end
    
    CLI --> Run
    Run --> MSA
    Run --> ENVS
    MSA --> CORE
    
    CORE --> ENVS
    ENVS --> YIELD
    ENVS --> STOCK
    ENVS --> LOB
    
    BVMF --> PREPROCESS
    PREPROCESS --> PARSER
    PARSER --> LOB
    
    UTILS --> ENVS
```

Sources: [README.md:23-30](), [market_gym/README.md:1-13](), [market_sim/README.md:1-16]()

## Core Framework Architecture

The `market_gym` package provides the foundational classes and systems for market simulation:

### Framework Class Hierarchy

```mermaid
graph TD
    subgraph "Core Classes (market_gym.core)"
        Env["Env Base Environment"]
        Agent["Agent Base Agent"]
        RewardWrapper["RewardWrapper Reward Processing"]
    end
    
    subgraph "Environment System (market_gym.envs)"
        make["make() Factory Function"]
        IMPLEMENTED_ENVS["IMPLEMENTED_ENVS Registry"]
        Simulator["Simulator Orchestration"]
        RewardFunc["RewardFunc Multiple Types"]
    end
    
    subgraph "LOB System (market_gym.lob)"
        BvmfFileMatching["BvmfFileMatching Order Engine"]
        LineParser["LineParser Data Processing"]
        LimitOrderBook["LimitOrderBook Cleaning"]
    end
    
    subgraph "Agent Implementations (market_sim._agents)"
        BasicAgent["BasicAgent Base Trading Logic"]
        QLearningAgent["QLearningAgent Reinforcement Learning"]
        RandomAgent["RandomAgent Baseline"]
    end
    
    Env --> Agent
    Env --> RewardWrapper
    make --> IMPLEMENTED_ENVS
    IMPLEMENTED_ENVS --> Env
    Simulator --> Env
    
    Env --> BvmfFileMatching
    BvmfFileMatching --> LineParser
    LimitOrderBook --> LineParser
    
    BasicAgent --> Agent
    QLearningAgent --> BasicAgent
    RandomAgent --> BasicAgent
```

Sources: [market_gym/README.md:11-24](), [market_sim/README.md:18-23]()

## Data Processing Pipeline

The system processes raw Brazilian market data through a multi-stage pipeline:

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Raw Data Sources"
        OFER_CPA["OFER_CPA_BMF_*.zip Exchange Files"]
        OFER_VDA["OFER_VDA_BMF_*.zip Exchange Files"]
        SETTLEMENT["ajustes.tsv Settlement Data"]
        CONFIG["config.txt Market Config"]
    end
    
    subgraph "Preprocessing Layer"
        extract_data["extract_data() Parse & Filter"]
        LimitOrderBook_Clean["LimitOrderBook Data Cleaning"]
        LineParser_Process["LineParser Row Processing"]
    end
    
    subgraph "Processed Data Storage"
        temp_dir["data/temp/ Temporary Processing"]
        preprocessed_dir["data/preprocessed/ Ready for Simulation"]
        original_dir["data/original/ Raw Files"]
    end
    
    subgraph "Runtime Processing"
        BvmfFileMatching_Engine["BvmfFileMatching Order Matching"]
        Environment_State["Environment Market State"]
        Agent_Observations["Agent Market Observations"]
    end
    
    OFER_CPA --> extract_data
    OFER_VDA --> extract_data
    extract_data --> LineParser_Process
    LineParser_Process --> LimitOrderBook_Clean
    LimitOrderBook_Clean --> temp_dir
    temp_dir --> preprocessed_dir
    
    SETTLEMENT --> Environment_State
    CONFIG --> Environment_State
    
    preprocessed_dir --> BvmfFileMatching_Engine
    BvmfFileMatching_Engine --> Environment_State
    Environment_State --> Agent_Observations
```

Sources: [README.md:33-34](), [data/original/.gitignore:1-5]()

## Simulation Execution Flow

The system orchestrates reinforcement learning through a structured simulation process:

### Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "market_sim.agent CLI"
    participant Run as "Run Class"
    participant Env as "Environment (YieldCrvEnv/StcknOptEnv)"
    participant Agent as "Learning Agent"
    participant Simulator as "Simulator"
    participant Data as "Preprocessed Market Data"
    
    User->>CLI: "python -m market_sim.agent [options]"
    CLI->>Run: "Parse arguments & initialize"
    Run->>Env: "set_environment() Create environment"
    Run->>Agent: "set_agent() Create learning agent"
    Run->>Simulator: "Create Simulator(env)"
    
    loop "For each trial/session"
        Simulator->>Env: "reset()"
        Env->>Agent: "reset() Initialize agent"
        Env->>Data: "Load order book data"
        
        loop "Simulation timesteps"
            Simulator->>Env: "step()"
            Env->>Agent: "sense() Provide market state"
            Agent->>Agent: "choose_an_action() Select trading action"
            Agent->>Env: "Execute action via act()"
            Env->>Agent: "Calculate & return reward"
            Agent->>Agent: "apply_policy() Update learning"
        end
        
        Env->>Env: "log_trial() Save results"
    end
    
    Simulator->>Agent: "Save final state and logs"
```

Sources: [README.md:23-30](), [market_gym/README.md:18-24](), [market_sim/README.md:70-80]()

## Agent Learning Architecture

The reinforcement learning component integrates multiple specialized systems:

### Learning System Components

```mermaid
graph TB
    subgraph "Agent Framework"
        BasicAgent_Base["BasicAgent Base Trading Logic"]
        QLearningAgent_RL["QLearningAgent Q-Learning Implementation"]
        RandomAgent_Baseline["RandomAgent Random Baseline"]
        RiskModel["RiskModel Position Management"]
    end
    
    subgraph "Learning Components"
        ValueFunction["ValueFunction Q-table Approximation"]
        TileCoding["Tile Coding Function Approximation"]
        Policy["Policy ε-greedy Exploration"]
    end
    
    subgraph "Market Interface"
        MarketState["Market State OFI, Prices, Spreads"]
        TradingActions["Trading Actions BEST_BID, BEST_OFFER"]
        RewardFunctions["Reward Functions PnL, OFI-based"]
    end
    
    subgraph "Risk Management"
        need_to_hedge["need_to_hedge() Position Check"]
        hedge_position["hedge_position() Risk Mitigation"]
        PositionLimits["Position Limits Stop Loss/Gain"]
    end
    
    BasicAgent_Base --> QLearningAgent_RL
    BasicAgent_Base --> RandomAgent_Baseline
    QLearningAgent_RL --> ValueFunction
    ValueFunction --> TileCoding
    QLearningAgent_RL --> Policy
    QLearningAgent_RL --> RiskModel
    
    MarketState --> QLearningAgent_RL
    QLearningAgent_RL --> TradingActions
    TradingActions --> RewardFunctions
    RewardFunctions --> QLearningAgent_RL
    
    RiskModel --> need_to_hedge
    RiskModel --> hedge_position
    RiskModel --> PositionLimits
```

Sources: [market_sim/README.md:82-95](), [market_gym/README.md:18-24]()

## Key Architectural Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Factory Pattern** | `make()` function in `envs` | Environment creation and registration |
| **Template Method** | `Env.step()`, `Agent.act()` | Consistent simulation interface |
| **Strategy Pattern** | `RewardFunc` implementations | Pluggable reward calculation |
| **Observer Pattern** | `set_primary_agent()` | Environment-agent communication |
| **Command Pattern** | CLI argument processing in `Run` | Configurable simulation execution |

## System Dependencies

The architecture relies on several key external dependencies and internal coupling patterns:

- **External Libraries**: `bintrees` for order book structure, `numpy`/`pandas` for data processing
- **Data Dependencies**: Brazilian BVMF exchange format compliance
- **Internal Coupling**: `market_sim` depends on `market_gym`, environments depend on LOB processing
- **File System**: Structured data directories for preprocessing pipeline

Sources: [README.md:12-21](), [market_gym/README.md:5-6]()

---

# Page: market_sim Package

# market_sim Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_sim/README.md](market_sim/README.md)
- [market_sim/agent.py](market_sim/agent.py)

</details>



This document covers the `market_sim` package, which serves as the main application layer for orchestrating reinforcement learning trading simulations. The package provides the primary user interface, manages simulation execution, and integrates agent implementations with the market_gym framework.

For information about the underlying framework components, see [market_gym Package](#3). For details on running your first simulation, see [Quick Start](#1.1).

## Overview

The `market_sim` package acts as the application layer that sits above the `market_gym` core framework. It provides a command-line interface, simulation orchestration through the `Run` class, and a standardized framework for implementing trading agents. The package is specifically designed for Brazilian interest rate futures (DI1 contracts) trading simulations.

## Package Structure

```mermaid
graph TB
    subgraph "market_sim Package"
        AGENT["agent.py<br/>Main Entry Point & CLI"]
        RUN["Run Class<br/>Simulation Orchestrator"]
        
        subgraph "_agents/"
            INIT["__init__.py"]
            FRWK["agent_frwk.py<br/>BasicAgent"]
            QL["qlearning_agent.py<br/>QLearningAgent"]
            RAND["random_agent.py<br/>RandomAgent"]
            RISK["risk_model.py<br/>RiskModel"]
            TESTS["dissertation_tests.py<br/>Agent Variants"]
        end
    end
    
    subgraph "market_gym Framework"
        CORE["Core Classes<br/>Env, Agent, Simulator"]
        ENVS["Environment System<br/>YieldCrvEnv"]
        LOB["LOB Processing<br/>BvmfFileMatching"]
    end
    
    subgraph "Data & Config"
        DATA["Preprocessed Data<br/>Order Books"]
        CONFIG["Configuration<br/>NORMALIZERS, OFI_DICT"]
    end
    
    AGENT --> RUN
    RUN --> FRWK
    RUN --> QL
    RUN --> RAND
    FRWK --> RISK
    
    RUN --> CORE
    CORE --> ENVS
    ENVS --> LOB
    
    RUN --> DATA
    RUN --> CONFIG
    
    style AGENT fill:#ffcccc
    style RUN fill:#ccffcc
    style FRWK fill:#ccccff
```

**Sources:** [market_sim/agent.py:1-706](), [market_sim/README.md:1-96]()

## Run Class - Simulation Orchestrator

The `Run` class serves as the central orchestrator for trading simulations. It manages environment setup, agent configuration, and simulation execution through a standardized interface.

### Core Workflow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Run as "Run Class"
    participant Env as "Environment Factory"
    participant Agent as "Agent Factory"
    participant Sim as "Simulator"
    
    CLI->>Run: "__init__() & run()"
    Run->>Run: "Parse arguments"
    Run->>Env: "set_environment()"
    Env->>Env: "Configure YieldCrvEnv"
    Run->>Agent: "set_agent()"
    Agent->>Agent: "Create agent instance"
    Run->>Sim: "Create Simulator(env)"
    Sim->>Sim: "Execute simulation trials"
    Sim->>Run: "Return results"
```

### Key Methods

The `Run` class provides several key methods for simulation management:

- **`run(s_option, **argv)`** - Main execution method that orchestrates the entire simulation process [market_sim/agent.py:172-285]()
- **`set_environment(n_trials, s_main_instr, i_month, n_sessions=1)`** - Creates and configures the trading environment [market_sim/agent.py:287-371]()
- **`set_agent(s_option, e)`** - Instantiates the appropriate agent based on the selected option [market_sim/agent.py:373-389]()
- **`set_experiments_options()`** - Defines available agent types and their corresponding factory methods [market_sim/agent.py:163-170]()

### Available Data Configuration

The `Run` class maintains a dictionary of available trading sessions organized by month:

```python
d_available_data = {
    201702: ['20170201', '20170202', ...],
    201703: ['20170301', '20170302', ...],
    # Additional months
}
```

**Sources:** [market_sim/agent.py:106-171](), [market_sim/agent.py:172-285]()

## Agent Framework

The `market_sim` package provides a structured framework for implementing trading agents through the `_agents` directory. All agents inherit from the `BasicAgent` class, which extends the core `market_gym.Agent` interface.

### Agent Hierarchy

```mermaid
graph TB
    subgraph "market_gym Core"
        BASE["Agent<br/>(Base Class)"]
    end
    
    subgraph "market_sim Framework"
        BASIC["BasicAgent<br/>Core Trading Logic"]
        
        subgraph "Concrete Implementations"
            QL["QLearningAgent<br/>Reinforcement Learning"]
            RAND["RandomAgent<br/>Baseline"]
            
            subgraph "Research Variants"
                QL1["QLearningAgent1-38<br/>Parameter Studies"]
            end
        end
        
        subgraph "Support Components"
            RISK["RiskModel<br/>Position Management"]
            VF["ValueFunction<br/>Q-table Approximation"]
        end
    end
    
    BASE --> BASIC
    BASIC --> QL
    BASIC --> RAND
    BASIC --> QL1
    
    QL --> RISK
    QL --> VF
    
    style BASIC fill:#ffcccc
    style QL fill:#ccffcc
    style RISK fill:#ccccff
```

### Agent Factory Methods

The `Run` class provides factory methods for different agent types:

- **`_qlearning(e, f_aux, s_valfunc=None, i_version=None)`** - Creates Q-learning agents with configurable parameters [market_sim/agent.py:398-562]()
- **`_random(e, f_aux, s_valfunc=None, i_version=None)`** - Creates random baseline agents [market_sim/agent.py:564-603]()
- **`_domino_q(e, f_aux, s_valfunc=None, i_version=None)`** - Domino platform Q-learning variant [market_sim/agent.py:605-608]()
- **`_domino_rand(e, f_aux, s_valfunc=None, i_version=None)`** - Domino platform random agent variant [market_sim/agent.py:610-613]()

**Sources:** [market_sim/agent.py:398-613](), [market_sim/README.md:18-96]()

## Configuration and Normalization

The package includes comprehensive configuration for Brazilian interest rate futures trading:

### State Normalization

The `NORMALIZERS` dictionary defines bounds and scaling functions for market state variables:

```python
NORMALIZERS = {
    'position': {'MIN': -50., 'MAX': 50.},
    'duration': {'MIN': -20., 'MAX': 20.},
    'ofi_new': {'MIN': -1., 'MAX': 1., 'FUN': scale_ofi},
    'spread_longo': {'MIN': 1., 'MAX': 5.},
    # Additional normalizers...
}
```

### Order Flow Imbalance (OFI) Scaling

The system includes sophisticated OFI scaling based on empirical cumulative distribution functions:

- **`OFI_SCALE`** - Loaded from pickled ECDF data files [market_sim/agent.py:40-41]()
- **`scale_ofi(f_val, s_cmm)`** - Applies commodity-specific OFI scaling [market_sim/agent.py:44-53]()
- **`OFI_DICT`** - Instrument-specific OFI scaling parameters [market_sim/agent.py:77-78]()

### Value Function Management

Pre-trained value functions are managed through the `VALUE_FUNCS` dictionary, organized by contract and date:

```python
VALUE_FUNCS = {
    'F21': {
        '20170215': 'sim_Thu_May__4_113121_2017_valuefun_100',
        '20170221': 'sim_Mon_May__8_041745_2017_valuefun_100',
        'PARAM': {'GAIN': 5000., 'LOSS': -5000.}
    }
    # Additional contracts...
}
```

**Sources:** [market_sim/agent.py:40-92](), [market_sim/agent.py:55-75]()

## Command Line Interface

The package provides a comprehensive command-line interface through `argparse`:

### Available Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `agent` | Agent type (qlearning, random, etc.) | Required |
| `-t, --trials` | Number of trials per session | 1 |
| `-d, --date` | Specific date (YYYYMMDD format) | None |
| `-s, --sessions` | Number of different sessions | 1 |
| `-v, --version` | Agent version for parameter studies | None |
| `-vf, --valfunc` | Use pre-trained value function | False |
| `-kl, --keeplrn` | Continue learning with value function | False |
| `-i, --instr` | Main instrument to trade | DI1F21 |
| `-m, --month` | Data month for multi-session runs | 201702 |
| `-viz, --visualization` | Enable order book visualization | False |

### Usage Examples

```bash
# Basic Q-learning simulation
python -m market_sim.agent qlearning -t 10

# Multi-session random agent with visualization
python -m market_sim.agent random -s 5 -viz

# Testing with pre-trained value function
python -m market_sim.agent qlearning -vf -d 20170215
```

**Sources:** [market_sim/agent.py:616-706](), [market_sim/agent.py:634-660]()

---

# Page: Running Simulations

# Running Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_sim/agent.py](market_sim/agent.py)

</details>



This document explains how to execute trading simulations using the `market_sim.agent` module, which serves as the primary command-line interface for running reinforcement learning agents on Brazilian interest rate futures data. The system orchestrates the creation of environments, agents, and simulation parameters through the `Run` class and associated command-line tools.

For information about the underlying environment implementations, see [3.2.2](#3.2.2). For details on agent frameworks and implementations, see [2.2](#2.2).

## Command-Line Interface

The simulation system is accessed through the `market_sim.agent` module using Python's `-m` flag. The entry point provides a comprehensive argument parser that configures simulation parameters.

### Basic Usage

```bash
python -m market_sim.agent qlearning -t 10 -d 20170215 -s 1
python -m market_sim.agent random -t 5 -viz
```

### Available Agent Types

The system supports several agent types defined in the experiments dictionary:

| Agent Type | Description | Implementation |
|------------|-------------|----------------|
| `qlearning` | Q-Learning reinforcement learning agent | `QLearningAgent` |
| `random` | Random action baseline agent | `RandomAgent` |
| `domino_q` | Q-Learning variant for Domino platform | `QLearningAgent` |
| `domino_rand` | Random agent for Domino platform | `RandomAgent` |

**Command-Line Arguments:**

| Flag | Long Form | Type | Description |
|------|-----------|------|-------------|
| `-t` | `--trials` | int | Number of trials to perform on the same file |
| `-d` | `--date` | str | Specific date (format YYYYMMDD) |
| `-s` | `--sessions` | int | Number of different sessions per trial |
| `-v` | `--version` | int | Agent version for testing variations |
| `-vf` | `--valfunc` | flag | Use value function from previous day |
| `-kl` | `--keeplrn` | flag | Continue learning with previous value function |
| `-i` | `--instr` | str | Main instrument to trade (default: DI1F21) |
| `-m` | `--month` | int | Month of data to use (format YYYYMM) |
| `-viz` | `--visualization` | flag | Enable real-time order book rendering |

Sources: [market_sim/agent.py:617-705]()

## Simulation Workflow

The simulation execution follows a structured workflow managed by the `Run` class:

### Run Class Architecture

```mermaid
graph TD
    CLI["Command Line Interface<br/>argparse"] --> Run["Run Class<br/>market_sim.agent.py"]
    Run --> SetEnv["set_environment()<br/>Lines 287-371"]
    Run --> SetAgent["set_agent()<br/>Lines 373-389"]
    SetEnv --> MakeEnv["make('YieldCurve')<br/>market_gym.envs"]
    SetAgent --> ExpDict["d_experiments<br/>Lines 163-170"]
    ExpDict --> QLearn["_qlearning()<br/>Lines 398-562"]
    ExpDict --> Random["_random()<br/>Lines 564-603"]
    MakeEnv --> YieldEnv["YieldCrvEnv<br/>Environment Instance"]
    QLearn --> QLAgent["QLearningAgent<br/>_agents module"]
    Random --> RandAgent["RandomAgent<br/>_agents module"]
    YieldEnv --> Simulator["Simulator<br/>market_gym.envs"]
    QLAgent --> Simulator
    RandAgent --> Simulator
    Simulator --> Execute["sim.run()<br/>Simulation Execution"]
```

Sources: [market_sim/agent.py:106-285](), [market_sim/agent.py:287-371](), [market_sim/agent.py:373-389]()

### Simulation Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "argparse<br/>Lines 617-705"
    participant Run as "Run Class<br/>Lines 106-285"
    participant Env as "YieldCrvEnv<br/>Environment"
    participant Agent as "QLearningAgent<br/>or RandomAgent"
    participant Sim as "Simulator<br/>market_gym.envs"

    User->>CLI: "python -m market_sim.agent qlearning -t 10"
    CLI->>Run: "obj_to_run.run(args.agent, **kwargs)"
    Run->>Run: "set_environment()<br/>Lines 287-371"
    Run->>Run: "set_agent()<br/>Lines 373-389"
    Run->>Env: "make('YieldCurve')<br/>Line 363"
    Run->>Agent: "e.create_agent(obj_agent)<br/>Lines 539-551"
    Run->>Sim: "Simulator(e, display=b_render)<br/>Lines 241-244"
    
    alt Q-Learning Agent
        Sim->>Sim: "sim.run(n_trials, f_tolerance=0.05)<br/>Lines 265-266"
    else Other Agents
        Sim->>Sim: "sim.run(n_trials, n_sessions)<br/>Line 257"
    end
    
    Sim->>Run: "Return trained agent"
    Run->>User: "Simulation complete"
```

Sources: [market_sim/agent.py:172-285](), [market_sim/agent.py:241-266]()

## Environment Configuration

The `set_environment` method configures the trading environment with Brazilian interest rate futures data and market parameters.

### Data Sources and Instruments

The system uses preprocessed BVMF (B3) exchange data with the following instrument mappings:

| Main Instrument | Hedge Instrument | Contract Pair |
|----------------|------------------|---------------|
| `DI1F21` | `DI1F19` | Medium-term rates |
| `DI1F19` | `DI1F21` | Short-term rates |
| `DI1F23` | `DI1F21` | Long-term rates |

### Environment Setup Process

```mermaid
graph TD
    SetEnv["set_environment()<br/>Lines 287-371"] --> DataAvail["d_available_data<br/>Lines 110-141"]
    DataAvail --> FileList["l_files generation<br/>Lines 307-340"]
    SetEnv --> DIUtil["di_utilities.Settlements<br/>Line 304"]
    DIUtil --> PUCalc["Settlement Price Calculation<br/>Lines 317-321"]
    PUCalc --> DUCalc["Duration Calculation<br/>Lines 315-316"]
    FileList --> MakeEnv["make('YieldCurve')<br/>Line 363"]
    DUCalc --> MakeEnv
    PUCalc --> MakeEnv
    MakeEnv --> YieldEnv["YieldCrvEnv Instance<br/>Lines 364-370"]
```

### Available Data Periods

The system includes predefined data availability for specific months:

- **201612**: December 2016 (16 trading days)
- **201701**: January 2017 (20 trading days)  
- **201702**: February 2017 (18 trading days)
- **201703**: March 2017 (21 trading days)
- **201611**: November 2016 (16 trading days)

Sources: [market_sim/agent.py:110-141](), [market_sim/agent.py:287-371]()

## Agent Configuration

The `set_agent` method instantiates the appropriate agent type with environment-specific parameters.

### Q-Learning Agent Configuration

```mermaid
graph TD
    SetAgent["set_agent()<br/>Lines 373-389"] --> ExpLookup["d_experiments lookup<br/>Lines 379-384"]
    ExpLookup --> QLConfig["_qlearning()<br/>Lines 398-562"]
    QLConfig --> RewardFunc["set_reward_function('ofi_pnl_new')<br/>Line 404"]
    QLConfig --> LogFile["set_log_file()<br/>Lines 405-425"]
    QLConfig --> Normalizers["NORMALIZERS dict<br/>Lines 55-75"]
    QLConfig --> OFIScale["OFI_DICT scaling<br/>Lines 77-78"]
    QLConfig --> CreateAgent["e.create_agent(QLearningAgent)<br/>Lines 539-551"]
    CreateAgent --> AgentParams["Agent Parameters<br/>f_gamma=0.5, f_alpha=0.5"]
```

### Key Agent Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `f_gamma` | 0.5 | Discount factor for future rewards |
| `f_alpha` | 0.5 | Learning rate |
| `f_min_time` | 0.01 | Minimum time between actions (seconds) |
| `s_decay_fun` | 'linear' | Exploration decay function |
| `b_hedging` | True | Enable position hedging |
| `f_ttoupdate` | 30.0 | Time to update policy |

### Normalization Configuration

The system uses the `NORMALIZERS` dictionary to scale state variables:

```python
# Position normalization: -50 to +50 contracts
'position': {'MIN': -50., 'MAX': 50.}

# Order flow imbalance with custom scaling function
'ofi_new': {'MIN': -1., 'MAX': 1., 'FUN': scale_ofi}

# Spread measurements in ticks
'spread_longo': {'MIN': 1., 'MAX': 5.}
'spread_curto': {'MIN': 1., 'MAX': 5.}
```

Sources: [market_sim/agent.py:398-562](), [market_sim/agent.py:55-75]()

## Simulation Types and Variations

### Q-Learning Variations

The system supports multiple Q-Learning agent versions through the `-v` flag, enabling systematic testing of hyperparameters:

| Version | Modification | Lines |
|---------|--------------|--------|
| 14-18 | Alpha values: 0.1, 0.3, 0.5, 0.7, 0.9 | 456-469 |
| 19-23 | Gamma values: 0.1, 0.3, 0.5, 0.7, 0.9 | 470-484 |
| 24-26 | Decay functions: linear, tpower, trig | 485-493 |
| 28-30 | Reward functions: ofi_new, pnl_greedy, ofi_pnl_new | 497-504 |
| 31-38 | State variable ablation studies | 505-536 |

### Domino Platform Integration

The system includes specialized variants for the Domino data science platform:

```mermaid
graph TD
    DominoCheck["'domino' in s_option<br/>Line 267"] --> RecordStats["Record diagnostic statistics<br/>Lines 268-284"]
    RecordStats --> PNLCalc["Calculate average PnL<br/>Lines 272-276"]
    RecordStats --> DurationCalc["Calculate average duration<br/>Lines 275-276"]
    RecordStats --> JSONOutput["dominostats.json output<br/>Lines 278-284"]
    JSONOutput --> DominoMetrics["Agent name, trials, avg_pnl, last_pnL"]
```

Sources: [market_sim/agent.py:427-536](), [market_sim/agent.py:267-284]()

## Data Requirements and File Structure

The simulation system expects preprocessed data files in a specific directory structure:

### Expected File Format

```
data/preprocessed/{date}/{date}_{instrument1}_{instrument2}_new.zip
```

Example:
```
data/preprocessed/20170215/20170215_DI1F21_DI1F19_new.zip
```

### Market Data Dependencies

The system requires several types of market data:

1. **Order Book Data**: Preprocessed BVMF files containing limit order book snapshots
2. **Settlement Data**: Brazilian market settlement prices (`ajustes.tsv`)
3. **Market Calendar**: Trading day information for duration calculations
4. **Configuration Files**: Market parameters and instrument specifications

Sources: [market_sim/agent.py:306-340](), [market_sim/agent.py:363-370]()

## Output and Logging

The simulation system generates several types of output:

### Log Files

Log files are automatically named based on agent type and date:
- Q-Learning: `qlearn_{date}`
- Random: `random_{main_instr}{hedge_instr}_{date}`
- Versioned: `qlearn{version}_{date}`

### Performance Metrics

For Domino platform integration, the system outputs `dominostats.json` containing:
- Agent name and type
- Number of trials executed
- Average portfolio duration
- Average and final PnL
- Final reward value

### Q-Table Persistence

Trained Q-Learning agents automatically save their value functions for later use with the `-vf` flag.

Sources: [market_sim/agent.py:405-425](), [market_sim/agent.py:278-284](), [market_sim/agent.py:552-560]()

---

# Page: Agent Framework

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_sim/README.md](market_sim/README.md)
- [market_sim/_agents/agent_frwk.py](market_sim/_agents/agent_frwk.py)
- [market_sim/_agents/agent_rl.py](market_sim/_agents/agent_rl.py)

</details>



This document describes the agent implementation framework within the `market_sim` package. The framework provides a structured approach for creating trading agents that can learn and adapt in Brazilian interest rate futures markets. It includes base classes, learning implementations, and utilities for risk management and order execution.

For information about the core environment framework that agents interact with, see [Core Classes](#3.1). For details on running simulations with these agents, see [Running Simulations](#2.1).

## Purpose and Scope

The Agent Framework in `market_sim/_agents/` provides:
- Base agent classes with trading logic and risk management
- Reinforcement learning implementations using Q-learning with tile coding
- Benchmark agents for performance comparison
- Extensible architecture for creating custom trading strategies
- Integration with the `market_gym` environment system

## Agent Architecture Overview

```mermaid
classDiagram
    class Agent {
        <<market_gym.core>>
        +env: Environment
        +i_id: int
        +state: dict
        +reset()
        +update()
    }
    
    class BasicAgent {
        +position: dict
        +order_size: int
        +max_pos: float
        +risk_model: RiskModel
        +get_intern_state()
        +take_action()
        +translate_action()
        +choose_an_action()
        +apply_policy()
        +additional_actions_when_exec()
    }
    
    class QLearningAgent {
        +value_function: ValueFunction
        +f_gamma: float
        +f_alpha: float
        +f_epsilon: float
        +features_names: list
        +d_normalizers: dict
        +choose_an_action()
        +apply_policy()
        +get_epsilon_k()
        +bound_values()
    }
    
    class RandomAgent {
        +s_agent_name: "RandomAgent"
        +choose_an_action()
        +apply_policy()
    }
    
    class ValueFunction {
        +hashTable: IHT
        +weights: ndarray
        +stepSize: float
        +numOfTilings: int
        +getActiveTiles()
        +value()
        +learn()
    }
    
    class RiskModel {
        +portfolio_duration()
        +should_hedge_open_position()
        +can_open_position()
        +get_instruments_to_hedge()
    }
    
    Agent <|-- BasicAgent
    BasicAgent <|-- QLearningAgent
    QLearningAgent <|-- RandomAgent
    BasicAgent --> RiskModel
    QLearningAgent --> ValueFunction
```

**Sources:** [market_sim/_agents/agent_frwk.py:39-902](), [market_sim/_agents/agent_rl.py:190-847](), [market_gym/core.py]()

## BasicAgent Framework

The `BasicAgent` class in [market_sim/_agents/agent_frwk.py:39]() provides the foundational trading framework that all other agents inherit from. It implements core trading logic, order management, and risk controls.

### Core Trading Actions

The agent supports several predefined trading actions:

| Action | Description | Usage |
|--------|-------------|--------|
| `None` | No action | Stay passive |
| `BEST_BID` | Place limit order at best bid | Buy-side liquidity provision |
| `BEST_OFFER` | Place limit order at best offer | Sell-side liquidity provision |
| `BEST_BOTH` | Place orders on both sides | Market making |
| `BUY` | Market buy order | Aggressive buying |
| `SELL` | Market sell order | Aggressive selling |

**Sources:** [market_sim/_agents/agent_frwk.py:46-52]()

### Key Methods

The `BasicAgent` provides several key methods that can be overridden by subclasses:

- **`get_intern_state(inputs, state)`** [line 349]: Converts environment observations into agent's internal state representation
- **`choose_an_action(t_state, valid_actions)`** [line 512]: Selects an action based on the agent's policy (random by default)
- **`apply_policy(state, action, reward)`** [line 472]: Updates the agent's policy based on experience
- **`translate_action(t_state, s_action)`** [line 412]: Converts high-level actions into market orders
- **`additional_actions_when_exec(s_instr, s_side, msg)`** [line 201]: Handles post-execution logic like trade logging

**Sources:** [market_sim/_agents/agent_frwk.py:349-520]()

### Position and Risk Management

The agent maintains detailed position tracking and integrates with a risk management system:

```mermaid
graph TB
    subgraph "Position Tracking"
        A["position[instrument]"] --> B["{'qAsk': float, 'Ask': float, 'qBid': float, 'Bid': float}"]
        C["d_order_tree[instrument]"] --> D["{'BID': FastRBTree, 'ASK': FastRBTree}"]
        E["d_order_map[instrument]"] --> F["Order ID mappings"]
    end
    
    subgraph "Risk Controls"
        G["max_pos: 40.0"] --> H["Position limits"]
        I["orders_lim: 6"] --> J["Order count limits"]
        K["risk_model: RiskModel"] --> L["Duration management"]
        M["b_need_hedge: bool"] --> N["Hedging triggers"]
    end
    
    subgraph "Order Management"
        O["translate_action()"] --> P["Generate order messages"]
        Q["could_include_new()"] --> R["Cancel excess orders"]
        S["msgs_due_hedge()"] --> T["Hedging orders"]
    end
```

**Sources:** [market_sim/_agents/agent_frwk.py:75-93](), [market_sim/_agents/agent_frwk.py:130-159](), [market_sim/_agents/agent_frwk.py:522-605]()

## QLearningAgent Implementation

The `QLearningAgent` class in [market_sim/_agents/agent_rl.py:190]() implements reinforcement learning using Q-learning with linear function approximation via tile coding.

### Value Function Architecture

```mermaid
graph LR
    subgraph "State Features"
        A["position"] --> E["Feature Vector"]
        B["ofi_new"] --> E
        C["ratio_longo"] --> E
        D["spread_longo"] --> E
    end
    
    subgraph "Tile Coding"
        E --> F["tile_coding.tiles()"]
        F --> G["Active Tiles Indices"]
        G --> H["hashTable: IHT"]
    end
    
    subgraph "Value Function"
        H --> I["weights[activeTiles]"]
        I --> J["Q(s,a) = Σ weights[tiles]"]
        J --> K["Action Selection"]
    end
    
    subgraph "Learning Update"
        L["TD Target"] --> M["δ = α(target - Q(s,a))"]
        M --> N["weights[tile] += δ"]
    end
```

**Sources:** [market_sim/_agents/agent_rl.py:59-183](), [market_sim/_agents/agent_rl.py:270-273]()

### Feature Engineering

The agent uses six key features for state representation:

| Feature | Description | Normalization |
|---------|-------------|---------------|
| `position` | Current net position in main instrument | Bounded by position limits |
| `ofi_new` | Order Flow Imbalance delta | Scaled using `d_ofi_scale` |
| `ratio_longo` | Bid ratio for long-term instrument | Min-max normalization |
| `ratio_curto` | Bid ratio for short-term instrument | Min-max normalization |
| `spread_longo` | Spread for long-term instrument | Min-max normalization |
| `rel_price` | Relative price position | Min-max normalization |

**Sources:** [market_sim/_agents/agent_rl.py:270-273](), [market_sim/_agents/agent_rl.py:423-476]()

### Learning Algorithm

The Q-learning update follows the standard temporal difference learning:

1. **Action Selection:** ε-greedy policy with decaying exploration [line 521]
2. **TD Target:** `r + γ * max_a' Q(s', a')` [line 569]
3. **Weight Update:** `weights[tiles] += α * (target - Q(s,a))` [line 575]

**Sources:** [market_sim/_agents/agent_rl.py:521-586]()

### Exploration Strategies

The agent supports multiple exploration decay functions:

- **Linear:** `ε = max(0, 1 - t/95)` for 100 trials
- **Power:** `ε = 0.9333^t` for 50 trials  
- **Trigonometric:** `ε = cos(0.03457 * t)` for 50 trials

**Sources:** [market_sim/_agents/agent_rl.py:502-519]()

## RandomAgent Benchmark

The `RandomAgent` class [line 791] provides a baseline for performance comparison by selecting actions uniformly at random from valid actions, without any learning.

**Sources:** [market_sim/_agents/agent_rl.py:791-847]()

## Creating Custom Agents

To create a new agent, follow the pattern outlined in [market_sim/README.md:5-96]():

### 1. Implementation Structure
```
_agents/
    __init__.py
    agent_frwk.py
    your_agent.py
    risk_model.py
```

### 2. Agent Class Requirements

Your custom agent should inherit from `BasicAgent` and override key methods:

- **`choose_an_action(d_state, valid_actions)`:** Implement your decision logic
- **`apply_policy(state, action, reward)`:** Update your agent's internal model
- **`get_intern_state(inputs, state)`:** Define your state representation
- **`reset_additional_variables(testing)`:** Initialize agent-specific variables

### 3. Integration with Run System

Add your agent to the experiment options in the main `agent.py` script:

1. Import your agent class
2. Add method to `Run.set_experiments_options()`
3. Implement `Run._youragent()` method with configuration

**Sources:** [market_sim/README.md:25-70]()

## Integration with Environment

The agent framework integrates tightly with the `market_gym` environment system through several key interfaces:

### Update Cycle
```mermaid
sequenceDiagram
    participant E as "Environment"
    participant A as "Agent"
    participant R as "RiskModel"
    participant V as "ValueFunction"
    
    E->>A: "update(msg_env)"
    A->>E: "sense(self)"
    A->>A: "get_intern_state()"
    A->>A: "take_action()"
    A->>A: "choose_an_action()"
    A->>V: "value(state, action)"
    A->>E: "act(agent, message)"
    A->>A: "apply_policy()"
    A->>V: "learn(state, action, target)"
    A->>R: "should_hedge_position()"
```

**Sources:** [market_sim/_agents/agent_frwk.py:220-347](), [market_sim/_agents/agent_rl.py:542-586]()

The framework provides a comprehensive foundation for implementing sophisticated trading agents with learning capabilities, risk management, and seamless environment integration.

---

# Page: market_gym Package

# market_gym Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/README.md](market_gym/README.md)
- [market_gym/__init__.py](market_gym/__init__.py)
- [market_gym/lob/__init__.py](market_gym/lob/__init__.py)

</details>



## Purpose and Scope

The `market_gym` package provides the core framework for reinforcement learning in financial market environments. It implements the fundamental abstractions needed for market simulation, including environment classes, agent interfaces, and order book processing capabilities. The package is specifically designed for Brazilian interest rate markets but can be adapted to other Brazilian financial markets.

For information about the main application layer that uses this framework, see [market_sim Package](#2). For details on data processing and configuration, see [Data and Configuration](#4).

## Package Architecture

The `market_gym` package follows a modular architecture with distinct subsystems for different aspects of market simulation:

### Package Structure

```mermaid
graph TB
    subgraph "market_gym Package"
        CORE["core.py<br/>Base Classes"]
        INIT["__init__.py<br/>Main Exports"]
        VERSION["version.py<br/>Version Info"]
        CONFIG["config.py<br/>Configuration"]
    end
    
    subgraph "envs Subsystem"
        ENV_INIT["envs/__init__.py"]
        YIELD_ENV["YieldCrvEnv"]
        STOCK_ENV["StcknOptEnv"] 
        REWARD_FUNC["RewardFunc"]
        SIMULATOR["Simulator"]
    end
    
    subgraph "lob Subsystem"
        LOB_INIT["lob/__init__.py"]
        MATCHING["BvmfFileMatching"]
        PARSER["LineParser"]
        BOOK["LimitOrderBook"]
    end
    
    subgraph "utils Subsystem"
        RENDER["book_rendering.py"]
        DI_UTILS["di_utilities.py"]
        EDA["eda.py"]
    end
    
    subgraph "scripts Subsystem"
        PREPROCESS["Preprocessing Scripts"]
        DATA_CLEAN["Data Cleaning Tools"]
    end
    
    CORE --> ENV_INIT
    CORE --> LOB_INIT
    INIT --> CORE
    ENV_INIT --> YIELD_ENV
    ENV_INIT --> STOCK_ENV
    ENV_INIT --> REWARD_FUNC
    ENV_INIT --> SIMULATOR
    LOB_INIT --> MATCHING
    
    classDef coreModule fill:#e1f5fe
    classDef envModule fill:#f3e5f5
    classDef lobModule fill:#e8f5e8
    classDef utilModule fill:#fff3e0
    
    class CORE,INIT,VERSION,CONFIG coreModule
    class ENV_INIT,YIELD_ENV,STOCK_ENV,REWARD_FUNC,SIMULATOR envModule
    class LOB_INIT,MATCHING,PARSER,BOOK lobModule
    class RENDER,DI_UTILS,EDA,PREPROCESS,DATA_CLEAN utilModule
```

Sources: [market_gym/README.md:1-28](), [market_gym/__init__.py:11-14](), [market_gym/lob/__init__.py:11]()

## Core Framework Classes

The package exports three fundamental classes that form the foundation of the market simulation framework:

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class Env {
        +step()
        +reset(testing, carry_pos)
        +sense(agent)
        +create_agent(agent_class, args, kwargs)
        +set_primary_agent(agent)
        +log_trial()
    }
    
    class Agent {
        +act()
        +sense()
        +reset()
        +need_to_hedge()
        +hedge_position()
    }
    
    class RewardWrapper {
        +calculate_reward()
        +wrap_environment()
    }
    
    class YieldCrvEnv {
        +sense(agent)
        +log_trial()
        +_update_agent_state()
    }
    
    class QLearningAgent {
        +apply_policy()
        +choose_action()
        +update_value_function()
    }
    
    class BvmfFileMatching {
        +process_order_book()
        +match_orders()
        +get_current_state()
    }
    
    Env <|-- YieldCrvEnv
    Agent <|-- QLearningAgent
    Env --> Agent : manages
    Env --> RewardWrapper : uses
    Env --> BvmfFileMatching : contains
```

Sources: [market_gym/README.md:11-24](), [market_gym/__init__.py:12-14]()

### Core Class Responsibilities

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Env` | Base environment for market simulation | `step()`, `reset()`, `sense()`, `set_primary_agent()` |
| `Agent` | Base agent interface for trading algorithms | `act()`, `sense()`, `reset()`, `need_to_hedge()` |
| `RewardWrapper` | Reward calculation and environment wrapping | `calculate_reward()`, `wrap_environment()` |

The `Env` class serves as the core orchestrator, managing the order book simulation, agent interactions, and state updates. As noted in the documentation, the `step()` method performs multiple critical tasks: updating order books, controlling trading start/stop times, updating agent states including PnL calculations, and managing position hedging.

Sources: [market_gym/README.md:15-24]()

## Package Integration

The `market_gym` package integrates with the larger system through well-defined interfaces:

### System Integration Flow

```mermaid
sequenceDiagram
    participant MS as "market_sim.agent"
    participant CORE as "market_gym.core"
    participant ENV as "market_gym.envs" 
    participant LOB as "market_gym.lob"
    participant UTILS as "market_gym.utils"
    
    MS->>CORE: Import Env, Agent, RewardWrapper
    MS->>ENV: Create environment instance
    ENV->>CORE: Inherit from Env base class
    ENV->>LOB: Initialize BvmfFileMatching
    LOB->>UTILS: Use utility functions
    ENV->>CORE: Set primary agent
    CORE->>ENV: Execute simulation steps
    ENV->>LOB: Process order book data
    LOB->>ENV: Return market state
    ENV->>CORE: Update agent observations
```

Sources: [market_gym/__init__.py:11-14](), [market_gym/README.md:1-28]()

## Subsystem Overview

The `market_gym` package contains several specialized subsystems, each documented in detail in their respective sections:

### Environment System
The `envs` subsystem provides concrete implementations of trading environments, reward functions, and simulation orchestration. For detailed documentation, see [Environment System](#3.2).

### Limit Order Book Processing  
The `lob` subsystem handles order book reconstruction, order matching, and market data parsing from BVMF files. For detailed documentation, see [Limit Order Book Processing](#3.3).

### Utilities
The `utils` subsystem provides visualization tools, Brazilian market calculations, and helper functions. For detailed documentation, see [Utilities](#3.4).

### Data Processing Scripts
The `scripts` subsystem contains preprocessing and data cleaning tools for preparing BVMF market data. For detailed documentation, see [Data Processing Scripts](#3.5).

## Configuration and Debug Control

The package includes a configuration system that controls environment behavior, debug output, and simulation parameters. Key configuration aspects include:

- Trading start and stop times
- Debug message verbosity levels  
- Log output frequency
- Market-specific parameters

The `DEBUG` flag is enabled by default with additional flags to control output verbosity, allowing users to adjust the amount of logging information displayed during simulation runs.

Sources: [market_gym/README.md:7-10]()

---

# Page: Core Classes

# Core Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/README.md](market_gym/README.md)
- [market_gym/core.py](market_gym/core.py)

</details>



This document covers the fundamental classes in the `market_gym` package that form the basis of the reinforcement learning trading framework. These classes provide the core abstractions for environments, agents, and reward calculation that all other components build upon.

For information about specific environment implementations, see [Environment System](#3.2). For details about the simulation orchestration, see [Simulator](#3.2.1).

## Overview

The core classes implement the standard reinforcement learning paradigm with three primary components:

- **Environment (`Env`)**: Manages the trading simulation, order book state, and agent interactions
- **Agent (`Agent`)**: Base class defining the interface for all trading agents  
- **Reward System (`RewardWrapper`)**: Handles reward calculation and policy evaluation

These classes follow the OpenAI Gym-style interface adapted for financial market simulation.

## Class Hierarchy

```mermaid
classDiagram
    class Env {
        +l_instrument: list
        +s_main_intrument: str
        +agent_states: OrderedDict
        +order_matching: BvmfFileMatching
        +reward_fun: RewardWrapper
        +reset(testing, carry_pos)
        +step()
        +sense(agent)
        +act(agent, action)
        +get_reward(state, agent)
        +create_agent(agent_class)
        +set_primary_agent(agent)
    }
    
    class Agent {
        +env: Env
        +i_id: int
        +position: dict
        +d_order_tree: dict
        +d_order_map: dict
        +state: object
        +done: bool
        +reset(testing)
        +act(msg)
        +update(msg)
        +take_action(state, msg_env)
        +apply_policy(state, action, reward)
        +should_update()
        +need_to_hedge()
    }
    
    class RewardWrapper {
        +s_type: str
        +implemented: list
        +log_info: dict
        +set_func(s_type)
        +get_reward(env, state, agent, pnl, inputs)
        +is_valid(s_type)
        +reset()
    }
    
    class ZombieAgent {
        +update(msg_env)
    }
    
    Env --> Agent : "manages"
    Env --> RewardWrapper : "uses"
    Agent <|-- ZombieAgent : "inherits"
    Env --> ZombieAgent : "creates dummy agents"
```

Sources: [market_gym/core.py:40-844]()

## Environment Class (`Env`)

The `Env` class serves as the central coordinator for trading simulations, managing the limit order book, agent states, and reward calculation.

### Key Responsibilities

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| **State Management** | Tracks agent positions, PnL, and market state | `agent_states`, `update_agent_state()` |
| **Order Book Interface** | Interfaces with matching engine for market data | `order_matching`, `get_order_book()` |
| **Agent Lifecycle** | Creates, resets, and manages agent instances | `create_agent()`, `set_primary_agent()` |
| **Simulation Control** | Controls trading session timing and termination | `step()`, `reset()`, `done` |
| **Reward Calculation** | Evaluates agent performance | `get_reward()`, `reward_fun` |

### Core Simulation Loop

```mermaid
sequenceDiagram
    participant Env
    participant Agent
    participant "Order Matching" as OM
    participant RewardWrapper as RW

    Env->>Env: "reset()"
    Env->>Agent: "reset()"
    
    loop "Each simulation step"
        Env->>OM: "next()"
        OM-->>Env: "market updates"
        Env->>Agent: "should_update()"
        Agent-->>Env: "true/false"
        
        alt "Agent should update"
            Env->>Agent: "sense() -> state"
            Agent->>Agent: "take_action(state)"
            Agent-->>Env: "action"
            Env->>Env: "act(agent, action)"
            Env->>RW: "get_reward()"
            RW-->>Env: "reward"
            Agent->>Agent: "apply_policy(state, action, reward)"
        end
        
        Env->>Env: "check market close"
        alt "Market closed"
            Env->>Env: "done = True"
        end
    end
```

Sources: [market_gym/core.py:40-462](), [market_gym/core.py:279-328]()

### Key Attributes

The environment maintains several critical data structures:

- **`agent_states`**: `OrderedDict` tracking each agent's position, PnL, and market status
- **`order_matching`**: `BvmfFileMatching` instance providing historical market data replay
- **`l_instrument`**: List of financial instruments being simulated
- **`s_main_intrument`**: Primary trading instrument for the simulation

Sources: [market_gym/core.py:72-128]()

## Agent Class (`Agent`)

The `Agent` class provides the base interface for all trading agents in the system, handling position tracking, order management, and trade execution.

### Agent State Management

```mermaid
graph TD
    subgraph "Agent Internal State"
        Position["position: dict<br/>Per-instrument positions"]
        OrderTree["d_order_tree: dict<br/>Active orders by price"]
        OrderMap["d_order_map: dict<br/>Order tracking by ID"]
        Trades["d_trades: dict<br/>Execution history"]
    end
    
    subgraph "Agent Interface Methods"
        Reset["reset(testing)"]
        Act["act(msg)"]
        Update["update(msg)"]
        TakeAction["take_action(state, msg)"]
        ApplyPolicy["apply_policy(state, action, reward)"]
    end
    
    subgraph "Environment Integration"
        ShouldUpdate["should_update()"]
        NeedHedge["need_to_hedge()"]
        GetState["get_state()"]
    end
    
    Reset --> Position
    Reset --> OrderTree
    Reset --> OrderMap
    Act --> Position
    Act --> OrderTree
    Update --> TakeAction
    TakeAction --> ApplyPolicy
```

Sources: [market_gym/core.py:548-804]()

### Position Tracking Structure

Each agent maintains positions across multiple instruments using a standardized format:

```python
# Example position structure
position[instrument] = {
    'qBid': 0.0,    # Quantity bought
    'Bid': 0.0,     # Volume bought (price * quantity)
    'qAsk': 0.0,    # Quantity sold
    'Ask': 0.0      # Volume sold (price * quantity)
}
```

The net position is calculated as `qBid - qAsk` for each instrument.

Sources: [market_gym/core.py:577-581](), [market_gym/core.py:633-637]()

### Order Management

Agents track active orders using two complementary data structures:

- **`d_order_tree`**: `FastRBTree` for price-based order lookup and matching
- **`d_order_map`**: Dictionary for order ID-based tracking and cancellation

Sources: [market_gym/core.py:586-587](), [market_gym/core.py:672-691]()

## Reward System (`RewardWrapper`)

The `RewardWrapper` class provides a flexible framework for implementing different reward functions to evaluate agent performance.

### Reward Function Architecture

```mermaid
graph LR
    subgraph "RewardWrapper Interface"
        SetFunc["set_func(s_type)"]
        GetReward["get_reward(env, state, agent, pnl, inputs)"]
        IsValid["is_valid(s_type)"]
    end
    
    subgraph "Implemented Reward Types"
        PnL["_pnl()<br/>Profit/Loss based"]
    end
    
    subgraph "Reward Calculation Context"
        EnvState["Environment State"]
        AgentPos["Agent Position"]
        MarketData["Market Inputs"]
        Performance["PnL Calculation"]
    end
    
    SetFunc --> PnL
    GetReward --> PnL
    PnL --> EnvState
    PnL --> AgentPos
    PnL --> MarketData
    PnL --> Performance
```

Sources: [market_gym/core.py:464-546]()

### Available Reward Functions

| Function Type | Implementation | Description |
|---------------|----------------|-------------|
| **PnL** | `_pnl()` | Returns change in profit/loss from previous step |

The framework is designed to support additional reward functions through the `implemented` list and corresponding method implementations.

Sources: [market_gym/core.py:469](), [market_gym/core.py:531-545]()

## ZombieAgent Implementation

The `ZombieAgent` class provides a minimal agent implementation that responds to order matching events without implementing trading logic. This agent is used internally by the environment to handle historical market data replay.

### Purpose and Usage

- **Dummy Agent**: Represents historical market participants whose orders are replayed from data files
- **Performance Optimization**: Minimal implementation to speed up simulation by avoiding unnecessary calculations
- **Environment Integration**: Automatically created by the environment during initialization

Sources: [market_gym/core.py:806-844](), [market_gym/core.py:86-90]()

## Integration with Market Data

The core classes integrate with the order book processing system through the `BvmfFileMatching` component:

```mermaid
graph TB
    subgraph "Core Classes"
        Env["Env"]
        Agent["Agent"]
        RewardWrapper["RewardWrapper"]
    end
    
    subgraph "Market Data Integration"
        BvmfMatching["BvmfFileMatching"]
        OrderBook["LimitOrderBook"]
        HistoricalData["Historical BVMF Files"]
    end
    
    subgraph "Data Flow"
        MarketUpdates["Market State Updates"]
        AgentActions["Agent Trading Actions"]
        PositionUpdates["Position Updates"]
        RewardCalc["Reward Calculation"]
    end
    
    Env --> BvmfMatching
    BvmfMatching --> OrderBook
    OrderBook --> HistoricalData
    
    BvmfMatching --> MarketUpdates
    MarketUpdates --> Agent
    Agent --> AgentActions
    AgentActions --> PositionUpdates
    PositionUpdates --> RewardCalc
    RewardCalc --> RewardWrapper
```

Sources: [market_gym/core.py:99-104](), [market_gym/core.py:23]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/README.md](market_gym/envs/README.md)
- [market_gym/envs/__init__.py](market_gym/envs/__init__.py)
- [market_gym/envs/registration.py](market_gym/envs/registration.py)
- [market_gym/envs/reward_funcs.py](market_gym/envs/reward_funcs.py)

</details>



## Purpose and Scope

The Environment System provides the core orchestration framework for reinforcement learning simulations in the market trading domain. This system handles environment creation, reward calculation, and simulation execution for trading agents operating on Brazilian financial market data.

The system encompasses environment registration, reward function management, and simulation orchestration. For information about specific environment implementations, see [Interest Rate Environment](#3.2.2) and [Stock and Option Environment](#3.2.3). For details about the underlying order book processing, see [Limit Order Book Processing](#3.3).

## Environment Registration System

The registration system implements a factory pattern that allows environments to be instantiated using string identifiers, providing a clean interface for environment creation and management.

### Registration Architecture

```mermaid
graph TD
    subgraph "Registration Factory Pattern"
        MAKE["make()"]
        IMPL_ENVS["IMPLEMENTED_ENVS"]
        NOT_FOUND["NotFoundEnvException"]
    end
    
    subgraph "Available Environments"
        YIELD_CRV["YieldCrvEnv"]
        STOCK_OPT["StcknOptEnv"]
    end
    
    subgraph "Client Code"
        CLIENT["Client Application"]
        ENV_INSTANCE["Environment Instance"]
    end
    
    CLIENT --> MAKE
    MAKE --> IMPL_ENVS
    IMPL_ENVS --> YIELD_CRV
    IMPL_ENVS --> STOCK_OPT
    MAKE --> ENV_INSTANCE
    MAKE --> NOT_FOUND
    
    YIELD_CRV --> ENV_INSTANCE
    STOCK_OPT --> ENV_INSTANCE
```

The `make()` function serves as the primary entry point for environment creation. It accepts a string identifier and returns the corresponding environment class from the `IMPLEMENTED_ENVS` dictionary.

| Environment Key | Class | Purpose |
|-----------------|-------|---------|
| 'YieldCurve' | `YieldCrvEnv` | Brazilian interest rate futures trading |
| 'StockAndOption' | `StcknOptEnv` | Stock and option trading simulations |

Sources: [market_gym/envs/registration.py:19-20](), [market_gym/envs/registration.py:35-46]()

## Reward Function Framework

The reward system provides multiple strategies for evaluating agent performance, implemented through the `RewardFunc` class which wraps different reward calculation methods.

### Reward Function Architecture

```mermaid
graph TD
    subgraph "RewardFunc Class"
        RF_BASE["RewardFunc(RewardWrapper)"]
        IMPLEMENTED["implemented = ['pnl', 'ofi', ...]"]
        SET_FUNC["set_func()"]
        RESET["reset()"]
    end
    
    subgraph "Reward Methods"
        PNL["_pnl()"]
        OFI["_ofi()"]
        PNL_POS["_pnl_pos()"]
        OFI_PNL["_ofi_pnl()"]
        OFI_ONLY["_ofi_only()"]
        PNL_GREEDY["_pnl_greedy()"]
        OFI_NEW["_ofi_new()"]
        OFI_PNL_NEW["_ofi_pnl_new()"]
    end
    
    subgraph "Reward Inputs"
        ENV["Environment e"]
        AGENT["Agent a"]
        STATE["State s"]
        PNL_VAL["PnL pnl"]
        INPUTS["Inputs inputs"]
    end
    
    SET_FUNC --> PNL
    SET_FUNC --> OFI
    SET_FUNC --> PNL_POS
    SET_FUNC --> OFI_PNL
    SET_FUNC --> OFI_ONLY
    SET_FUNC --> PNL_GREEDY
    SET_FUNC --> OFI_NEW
    SET_FUNC --> OFI_PNL_NEW
    
    ENV --> PNL
    AGENT --> PNL
    STATE --> PNL
    PNL_VAL --> PNL
    INPUTS --> PNL
```

### Available Reward Functions

| Reward Type | Description | Key Features |
|-------------|-------------|--------------|
| `pnl` | Profit and Loss based | Basic PnL calculation marked to mid-price |
| `ofi` | Order Flow Imbalance | Monetized OFI with position weighting |
| `pnl_pos` | PnL with position penalty | PnL minus position and duration penalties |
| `ofi_pnl` | Combined OFI and PnL | Additive combination of OFI and PnL rewards |
| `ofi_only` | Pure OFI strategy | OFI-based rewards with bet validation |
| `pnl_greedy` | Greedy PnL optimization | PnL calculation with transaction costs |
| `ofi_new` | Enhanced OFI | Scaled OFI with action-specific rewards |
| `ofi_pnl_new` | Enhanced combined | OFI_new with PnL component |

Sources: [market_gym/envs/reward_funcs.py:26-27](), [market_gym/envs/reward_funcs.py:51-78]()

## Simulation Orchestration

The `Simulator` class orchestrates the execution of trading simulations, managing the interaction between environments and agents across multiple trials and sessions.

### Simulation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Simulator
    participant Environment
    participant Agent
    participant RewardFunc
    participant OrderMatching
    
    Client->>Simulator: "run(n_trials, n_sessions)"
    
    loop "for each trial"
        Simulator->>Environment: "reset()"
        Environment->>Agent: "reset()"
        Environment->>RewardFunc: "reset()"
        
        loop "simulation timesteps"
            Simulator->>Environment: "step()"
            Environment->>OrderMatching: "process_market_data()"
            Environment->>Agent: "sense()"
            Agent->>Agent: "choose_action()"
            Agent->>Environment: "act()"
            Environment->>RewardFunc: "get_reward()"
            RewardFunc->>Agent: "reward_value"
            Agent->>Agent: "apply_policy()"
        end
        
        Environment->>Environment: "log_trial()"
    end
```

### Key Simulation Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `run()` | Execute multiple trials and sessions | Simulator class |
| `step()` | Single simulation timestep | Environment base |
| `sense()` | Provide market state to agent | Environment base |
| `log_trial()` | Save trial results to JSON | Environment base |
| `print_when_paused()` | Debug information on Ctrl+C | Simulator class |

Sources: [market_gym/envs/README.md:30-31](), [market_gym/envs/README.md:36](), [market_gym/envs/README.md:81-86]()

## Integration with System Components

The Environment System serves as the central orchestration layer, integrating with multiple system components to provide a complete simulation framework.

### Component Integration

```mermaid
graph TB
    subgraph "Environment System Core"
        MAKE_FUNC["make()"]
        REWARD_FUNC["RewardFunc"]
        SIMULATOR["Simulator"]
        ENV_BASE["Environment Base"]
    end
    
    subgraph "Data Sources"
        BVMF_DATA["BVMF Market Data"]
        SETTLEMENT["Settlement Prices"]
        CONFIG_DATA["Market Configuration"]
    end
    
    subgraph "Environment Implementations"
        YIELD_ENV["YieldCrvEnv"]
        STOCK_ENV["StcknOptEnv"]
    end
    
    subgraph "Agent Framework"
        BASIC_AGENT["BasicAgent"]
        QL_AGENT["QLearningAgent"]
        RANDOM_AGENT["RandomAgent"]
    end
    
    subgraph "Order Book System"
        MATCHING_ENGINE["BvmfFileMatching"]
        LOB_PARSER["LineParser"]
        BOOK_CLEAN["LimitOrderBook"]
    end
    
    subgraph "Application Layer"
        MARKET_SIM["market_sim.agent"]
        RUN_CLASS["Run Class"]
    end
    
    MARKET_SIM --> RUN_CLASS
    RUN_CLASS --> MAKE_FUNC
    MAKE_FUNC --> YIELD_ENV
    MAKE_FUNC --> STOCK_ENV
    
    YIELD_ENV --> ENV_BASE
    STOCK_ENV --> ENV_BASE
    ENV_BASE --> REWARD_FUNC
    ENV_BASE --> MATCHING_ENGINE
    
    SIMULATOR --> ENV_BASE
    ENV_BASE --> BASIC_AGENT
    ENV_BASE --> QL_AGENT
    ENV_BASE --> RANDOM_AGENT
    
    BVMF_DATA --> MATCHING_ENGINE
    SETTLEMENT --> ENV_BASE
    CONFIG_DATA --> ENV_BASE
    
    MATCHING_ENGINE --> LOB_PARSER
    LOB_PARSER --> BOOK_CLEAN
```

### Environment State Management

The environment system maintains comprehensive state information including:

- **Market State**: Order book data, prices, spreads, order flow imbalance
- **Agent State**: Positions, PnL, disclosed positions, order history
- **Simulation State**: Current time, trial progress, episode counters
- **Reward State**: Accumulated rewards, logging information, performance metrics

### Configuration and Extensibility

The system supports easy extension through:

1. **New Environments**: Add entries to `IMPLEMENTED_ENVS` dictionary
2. **Custom Rewards**: Implement new methods in `RewardFunc` class
3. **Environment Parameters**: Pass configuration through environment constructors
4. **Simulation Controls**: Configure trials, sessions, and update delays

Sources: [market_gym/envs/README.md:3-4](), [market_gym/envs/README.md:41-79](), [market_gym/envs/__init__.py:11-13]()

---

# Page: Simulator

# Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/simulator.py](market_gym/envs/simulator.py)

</details>



This document covers the `Simulator` class that orchestrates the execution of reinforcement learning trading simulations. The Simulator manages the training and testing phases of agents within market environments, coordinates timing and visualization, and handles data persistence.

For information about the underlying environments that the Simulator orchestrates, see [Interest Rate Environment](#3.2.2) and [Stock and Option Environment](#3.2.3). For details about the core framework classes, see [Core Classes](#3.1).

## Overview

The `Simulator` class serves as the primary orchestration layer for running reinforcement learning experiments in market environments. It manages multiple training trials and sessions, coordinates the transition between training and testing phases, and provides real-time visualization capabilities.

The Simulator operates by repeatedly resetting environments, stepping through market data, and allowing agents to learn and act within the simulated trading environment. It automatically manages the progression from exploration-based learning to exploitation-based testing.

**Sources:** [market_gym/envs/simulator.py:76-101]()

## Class Structure and Initialization

The `Simulator` class is initialized with an environment object and optional configuration parameters for timing and visualization:

```mermaid
graph TD
    Simulator["Simulator"] --> env["env: Environment"]
    Simulator --> quit["quit: bool"]
    Simulator --> timing["Timing Attributes"]
    Simulator --> rendering["Rendering Function"]
    
    timing --> start_time["start_time: float"]
    timing --> current_time["current_time: float"] 
    timing --> last_updated["last_updated: float"]
    timing --> update_delay["update_delay: float"]
    
    rendering --> func_render["func_render()"]
    func_render --> render_env["_render_env()"]
    func_render --> render_not["_render_not()"]
    
    env --> primary_agent["primary_agent"]
    env --> order_matching["order_matching"]
    env --> done["done: bool"]
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | Environment | The market environment to simulate |
| `update_delay` | float | Seconds between visualization updates |
| `display` | bool | Whether to enable real-time rendering |

**Sources:** [market_gym/envs/simulator.py:80-101]()

## Simulation Execution Flow

The core simulation logic is implemented in the `run()` method, which manages nested loops for trials and sessions:

```mermaid
sequenceDiagram
    participant Sim as "Simulator"
    participant Env as "Environment"
    participant Agent as "primary_agent"
    participant Matching as "order_matching"
    
    Sim->>Env: "reset(testing, carry_pos)"
    Sim->>Env: "step() # first step"
    
    loop "Simulation Loop"
        Sim->>Matching: "f_time = order_matching.f_time"
        Sim->>Env: "step()"
        
        alt "Time for rendering"
            Sim->>Sim: "func_render()"
        end
        
        alt "StopIteration"
            Sim->>Sim: "quit = True"
        alt "KeyboardInterrupt"
            Sim->>Sim: "print_when_paused()"
        end
        
        alt "quit or env.done"
            break
        end
    end
    
    Sim->>Env: "log_trial()"
    Sim->>Agent: "save_q_table()"
```

The execution flow consists of:
- **Trial Loop**: Multiple iterations over the same data files for learning
- **Session Loop**: Processing different data files within each trial  
- **Step Loop**: Individual market data updates and agent actions
- **Rendering**: Periodic visualization updates based on `update_delay`

**Sources:** [market_gym/envs/simulator.py:102-176]()

## Training and Testing Phase Management

The Simulator automatically transitions between training and testing phases based on the agent's exploration parameter:

```mermaid
graph TD
    start["Start Simulation"] --> check_learning["primary_agent.learning?"]
    check_learning -->|"Yes"| check_epsilon["f_epsilon <= f_tolerance?"]
    check_learning -->|"No"| run_session["Run Session"]
    
    check_epsilon -->|"Yes"| set_testing["b_testing = True"]
    check_epsilon -->|"No"| continue_training["Continue Training"]
    
    set_testing --> log_test["Log: Starting test session"]
    continue_training --> run_session
    log_test --> run_session
    
    run_session --> reset_env["env.reset(testing=b_testing)"]
    reset_env --> step_loop["Step Through Market Data"]
    step_loop --> log_trial["env.log_trial()"]
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `n_trials` | int | 1 | Number of iterations over the same files |
| `n_sessions` | int | 1 | Number of different files to process |
| `f_tolerance` | float | 0.05 | Epsilon threshold for switching to testing |
| `b_testing` | bool | False | Force testing mode from start |

**Sources:** [market_gym/envs/simulator.py:112-127]()

## Timing and State Management

The Simulator maintains precise timing control for both simulation progression and visualization updates:

```mermaid
graph LR
    subgraph "Timing Control"
        start_time["start_time"] --> current_time["current_time"]
        current_time --> last_updated["last_updated"] 
        last_updated --> update_delay["update_delay"]
    end
    
    subgraph "Time Sources"
        wall_clock["time.time()"] --> start_time
        market_time["order_matching.f_time"] --> current_time
    end
    
    subgraph "Control Logic"
        time_step["f_time_step = current_time - last_updated"]
        time_step --> render_check["f_time_step >= update_delay?"]
        render_check -->|"Yes"| func_render["func_render()"]
        func_render --> update_last["last_updated = current_time"]
    end
```

The timing system uses market time from the order matching engine rather than wall clock time, ensuring consistent simulation behavior regardless of processing speed.

**Sources:** [market_gym/envs/simulator.py:132-149]()

## Data Persistence and Logging

The Simulator coordinates data persistence through helper functions that save agent learning progress and simulation logs:

```mermaid
graph TD
    subgraph "Persistence Functions"
        save_q_table["save_q_table(env, trial)"]
        save_log_info["save_log_info(env, trial)"]
    end
    
    subgraph "Data Sources"
        agent["env.primary_agent"]
        value_function["agent.value_function"]
        log_info["agent.log_info"]
    end
    
    subgraph "Output Files"
        qtable_file["log/qtables/{name}_valuefun_{trial}.dat"]
        loginfo_file["log/loginfo/{name}_loginfo_{trial}.pklz"]
    end
    
    save_q_table --> value_function
    save_q_table --> qtable_file
    save_log_info --> log_info  
    save_log_info --> loginfo_file
    
    agent --> value_function
    agent --> log_info
```

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `save_q_table()` | Saves agent's Q-table/value function | Pickle (.dat) |
| `save_log_info()` | Saves detailed simulation logs | Compressed pickle (.pklz) |

**Sources:** [market_gym/envs/simulator.py:29-70]()

## Error Handling and Interruption Support

The Simulator provides robust error handling and interactive debugging capabilities during simulation execution:

```mermaid
graph TD
    step_execution["env.step()"] --> exception_check{"Exception?"}
    
    exception_check -->|"StopIteration"| quit_true["quit = True"]
    exception_check -->|"KeyboardInterrupt"| print_info["print_when_paused()"]
    exception_check -->|"Other"| log_error["Log unexpected error"]
    exception_check -->|"None"| continue_sim["Continue simulation"]
    
    print_info --> user_prompt["Ask: Should quit trial?"]
    user_prompt -->|"y"| quit_true
    user_prompt -->|"n"| continue_sim
    
    quit_true --> cleanup["env.log_trial()"]
    log_error --> raise_exception["raise"]
    continue_sim --> step_execution
```

The interruption handler displays comprehensive debugging information including:
- Current PnL and position duration
- Recent trades by instrument and side
- Current open positions (disclosed and undisclosed)
- Best bid/ask prices in agent order trees
- Complete order book state for all instruments

**Sources:** [market_gym/envs/simulator.py:150-224]()

## Integration with Visualization

The Simulator supports optional real-time visualization through a configurable rendering system:

| Display Mode | Function | Behavior |
|--------------|----------|----------|
| Enabled | `_render_env()` | Calls `env.render()` periodically |
| Disabled | `_render_not()` | No rendering overhead |

The rendering frequency is controlled by the `update_delay` parameter, allowing balance between visualization quality and simulation performance.

**Sources:** [market_gym/envs/simulator.py:97-235]()

---

# Page: Interest Rate Environment

# Interest Rate Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/interest_rate/__init__.py](market_gym/envs/interest_rate/__init__.py)
- [market_gym/envs/interest_rate/environment.py](market_gym/envs/interest_rate/environment.py)

</details>



This page documents the `YieldCrvEnv` class and related components that implement the interest rate futures trading environment within the market_gym framework. This environment specifically handles Brazilian DI1 (Depósito Interfinanceiro) interest rate futures contracts, providing market simulation capabilities for reinforcement learning agents.

For general environment concepts and the base `Env` class, see [Core Classes](#3.1). For the broader environment system architecture, see [Environment System](#3.2).

## Purpose and Architecture

The `YieldCrvEnv` class extends the base `Env` class to create a specialized environment for yield curve trading using Brazilian interest rate futures. It manages multiple instruments simultaneously, handles complex position management across the yield curve, and provides market-specific state representations and reward calculations.

```mermaid
graph TD
    subgraph "Environment Layer"
        YieldCrvEnv["YieldCrvEnv<br/>Main Interest Rate Environment"]
        BaseEnv["Env<br/>Base Environment Class"]
    end
    
    subgraph "Market Data Layer"
        FileMatching["BvmfFileMatching<br/>Order Book Processing"]
        OrderBooks["Order Book Objects<br/>Per Instrument"]
        PriceData["Settlement Prices<br/>l_pu, l_price_adj"]
    end
    
    subgraph "Agent Interface"
        StateRep["sense()<br/>Market State Representation"]
        RewardCalc["_update_agent_pnl()<br/>PnL & Reward Calculation"]
        PositionMgmt["_carry_position()<br/>Position Management"]
    end
    
    subgraph "Configuration Data"
        Instruments["l_instrument<br/>Contract Names"]
        Maturity["l_du<br/>Days to Maturity"]
        IQR["d_iqr<br/>Size Normalization"]
    end
    
    YieldCrvEnv --> BaseEnv
    YieldCrvEnv --> FileMatching
    FileMatching --> OrderBooks
    YieldCrvEnv --> StateRep
    YieldCrvEnv --> RewardCalc
    YieldCrvEnv --> PositionMgmt
    
    Instruments --> YieldCrvEnv
    Maturity --> YieldCrvEnv
    PriceData --> YieldCrvEnv
    IQR --> StateRep
    
    OrderBooks --> StateRep
    StateRep --> RewardCalc
```

Sources: [market_gym/envs/interest_rate/environment.py:65-97]()

## Initialization and Configuration

The `YieldCrvEnv` constructor accepts several key parameters that define the trading universe and market characteristics:

| Parameter | Type | Description |
|-----------|------|-------------|
| `l_fname` | list | Container zip files for simulation data |
| `l_instrument` | list | List of instrument symbols (e.g., 'DI1F19', 'DI1F21') |
| `s_main_intrument` | string | Primary trading instrument |
| `l_du` | list of lists | Days to maturity for each contract |
| `l_pu` | list | Settlement prices for position valuation |
| `l_price_adj` | list | Settlement rates for price adjustments |

The environment also sets up interquartile range (IQR) values for size normalization via the `set_iqr_of_size()` method, which provides market-specific scaling factors for order quantities.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Constructor["YieldCrvEnv.__init__()"]
        SuperInit["super().__init__()"]
        RewardSetup["reward_fun.set_func('pnl')"]
        IQRSetup["set_iqr_of_size()"]
    end
    
    Constructor --> SuperInit
    Constructor --> RewardSetup
    Constructor --> IQRSetup
    
    subgraph "Default IQR Values"
        IQRDict["d_iqr = {<br/>'DI1F25': 283.75,<br/>'DI1F20': 800.,<br/>'DI1F21': 995.,<br/>...}"]
    end
    
    IQRSetup --> IQRDict
```

Sources: [market_gym/envs/interest_rate/environment.py:70-111]()

## Market State Representation

The `sense()` method provides agents with a comprehensive view of the market state across all instruments in the yield curve. The state includes both raw market data and derived features calculated from order book statistics.

### State Components

The environment state returned by `sense()` contains the following key components:

| Component | Description | Data Type |
|-----------|-------------|-----------|
| `midPrice` | Mid prices for all instruments | dict[str, float] |
| `TOB` | Top of book (best bid/ask prices and quantities) | dict[str, dict] |
| `spread` | Bid-ask spreads in basis points | dict[str, float] |
| `OFI` | Order Flow Imbalance for each instrument | dict[str, float] |
| `dOFI` | Delta Order Flow Imbalance | dict[str, float] |
| `size` | Normalized order sizes | dict[str, dict] |
| `ratio` | Bid-ask quantity ratios | dict[str, dict] |
| `HighLow` | High-low price ranges | dict[str, float] |
| `deltaMid2` | Mid price changes | dict[str, float] |
| `agentOrders` | Agent's current best bid/ask prices | dict |

```mermaid
graph TD
    subgraph "Order Book Data Flow"
        OrderBook["Order Book Objects<br/>per Instrument"]
        BookStats["book_aux.stats<br/>Statistical Calculations"]
        Features["Market Features<br/>OFI, High/Low, Price Changes"]
    end
    
    subgraph "State Calculation"
        MidPrice["f_mid_aux = (best_ask + best_bid) / 2"]
        Spread["f_spread = (best_ask - best_bid) * 100"]
        SizeNorm["f_size = quantity / d_iqr[instrument]"]
        Ratio["f_ratio = (bid_qty - ask_qty) / (bid_qty + ask_qty)"]
    end
    
    subgraph "sense() Output"
        StateDict["Dictionary with:<br/>- midPrice<br/>- TOB<br/>- OFI<br/>- spread<br/>- size<br/>- ratio"]
    end
    
    OrderBook --> BookStats
    BookStats --> Features
    OrderBook --> MidPrice
    OrderBook --> Spread
    OrderBook --> SizeNorm
    OrderBook --> Ratio
    
    Features --> StateDict
    MidPrice --> StateDict
    Spread --> StateDict
    SizeNorm --> StateDict
    Ratio --> StateDict
```

Sources: [market_gym/envs/interest_rate/environment.py:193-280]()

## Position Management and PnL Calculation

The environment handles complex position management across multiple interest rate instruments with different maturities. The `_update_agent_pnl()` method calculates mark-to-market PnL using present value calculations specific to interest rate futures.

### PnL Calculation Formula

For each instrument, the PnL calculation follows these steps:

1. **Convert rates to present values**: `PV = 10^5 * (1 + rate/100)^(-days_to_maturity/252)`
2. **Calculate position PnL**: Sum of (quantity × present_value) for all positions  
3. **Apply transaction costs**: Subtract 0.80 per contract traded
4. **Mark-to-market**: Use settlement prices or current mid prices for valuation

```mermaid
graph TD
    subgraph "PnL Components"
        BidPnL["Bid Position PnL<br/>f_pu_bid * qBid"]
        AskPnL["Ask Position PnL<br/>f_pu_ask * qAsk"]
        PosPnL["Net Position PnL<br/>-Position * f_pu_mid"]
        Costs["Transaction Costs<br/>-f_qty * 0.80"]
    end
    
    subgraph "Present Value Calculation"
        RateConv["Rate → PV Conversion<br/>10^5 * (1+rate/100)^(-du/252)"]
        Settlement["Settlement Prices<br/>l_pu (if closing)"]
        MidPrice["Current Mid Price<br/>sense['midPrice']"]
    end
    
    subgraph "Final PnL"
        TotalPnL["state['Pnl'] = <br/>BidPnL - AskPnL + PosPnL - Costs"]
    end
    
    RateConv --> BidPnL
    RateConv --> AskPnL
    Settlement --> PosPnL
    MidPrice --> PosPnL
    
    BidPnL --> TotalPnL
    AskPnL --> TotalPnL
    PosPnL --> TotalPnL
    Costs --> TotalPnL
```

Sources: [market_gym/envs/interest_rate/environment.py:154-191]()

## Position Carrying and Session Management

The `_carry_position()` method handles position transitions between trading sessions, allowing agents to maintain positions across multiple episodes. This is crucial for multi-day strategies in interest rate markets.

The method calculates net positions for each instrument and prepares position data for the next episode:

```mermaid
graph LR
    subgraph "Position Calculation"
        CurrentPos["f_pos = qBid - qAsk"]
        InitialPos["+ d_initial_pos[instrument]['Q']"]
        NetPos["Net Position per Instrument"]
    end
    
    subgraph "Position Carrying"
        CarryCheck["if carry_pos and f_pos != 0"]
        PosDict["d_pos[instrument] = {<br/>'Q': f_pos,<br/>'P': f_price_adj}"]
        StateReset["Reset agent_states to zero"]
    end
    
    CurrentPos --> InitialPos
    InitialPos --> NetPos
    NetPos --> CarryCheck
    CarryCheck --> PosDict
    CarryCheck --> StateReset
```

Sources: [market_gym/envs/interest_rate/environment.py:112-143]()

## Trial Logging and Performance Tracking

The `log_trial()` method provides comprehensive logging of trading performance, including PnL statistics, position details, and learning parameters. The logging system tracks both training and testing phases with detailed metrics.

### Logged Metrics

| Metric Category | Components |
|----------------|------------|
| **PnL Statistics** | Final PnL, min/max PnL, Maximum Drawdown (MDD), first PnL |
| **Duration Stats** | Last, maximum, minimum, and average durations |
| **Trading Activity** | Total traded quantity, buy/sell breakdown |
| **Risk Metrics** | Position limits, spread settings, minimum time constraints |
| **Learning Params** | Alpha, gamma, epsilon, reward function, decay function |

The system outputs trial results to JSON files with structured data for analysis:

```mermaid
graph TD
    subgraph "Performance Calculation"
        PnLHist["d_info['pnl_hist']<br/>Historical PnL Values"]
        FilterOutliers["filterout_outliers()<br/>Remove Extreme Values"]
        MDDCalc["Maximum Drawdown<br/>max(running_max - current)"]
        Percentiles["Q1, Q3, Median<br/>PnL Percentiles"]
    end
    
    subgraph "Output Generation"
        JSONStruct["OrderedDict Structure"]
        FileWrite["results_{date}.json<br/>Append Mode"]
        TrialData["Environment Trial Storage<br/>d_trial_data"]
    end
    
    subgraph "Logged Elements"
        BasicInfo["Agent, File_Date, Reward, PnL"]
        TradeInfo["Position, Trades, Total_Traded"]
        LearningInfo["parameters: alpha, gamma, epsilon"]
        RiskInfo["Risk_Model, spread, min_time"]
    end
    
    PnLHist --> FilterOutliers
    FilterOutliers --> MDDCalc
    FilterOutliers --> Percentiles
    
    MDDCalc --> JSONStruct
    Percentiles --> JSONStruct
    BasicInfo --> JSONStruct
    TradeInfo --> JSONStruct
    LearningInfo --> JSONStruct
    RiskInfo --> JSONStruct
    
    JSONStruct --> FileWrite
    JSONStruct --> TrialData
```

Sources: [market_gym/envs/interest_rate/environment.py:282-411]()

## Integration with Order Matching System

The `YieldCrvEnv` integrates with the `BvmfFileMatching` system to process real market data from Brazilian futures exchange (B3/BVMF). The environment accesses order book objects through `self.order_matching.get_order_book_obj(s_instr)` to retrieve current market state for each instrument.

The integration provides:
- Real-time order book updates
- Trade execution simulation
- Market statistics calculation (OFI, price changes, volatility metrics)
- Historical data replay capabilities

Sources: [market_gym/envs/interest_rate/environment.py:18-23](), [market_gym/envs/interest_rate/environment.py:217-252]()

---

# Page: Stock and Option Environment

# Stock and Option Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/stockn_option/__init__.py](market_gym/envs/stockn_option/__init__.py)
- [market_gym/envs/stockn_option/environment.py](market_gym/envs/stockn_option/environment.py)

</details>



This document covers the `StcknOptEnv` environment implementation for stock and option trading simulations within the market_gym framework. This environment provides agents with market state information and facilitates trading interactions for equity and derivative instruments.

For information about the interest rate trading environment, see [Interest Rate Environment](#3.2.2). For the broader environment system architecture, see [Environment System](#3.2).

## Overview

The `StcknOptEnv` class implements a trading environment specifically designed for stock and option markets. It extends the base `Env` class and provides market state sensing, agent state management, and performance logging capabilities for equity trading simulations.

```mermaid
graph TB
    Env["Env<br/>(Base Class)"]
    StcknOptEnv["StcknOptEnv<br/>(Stock & Option Environment)"]
    RewardFunc["RewardFunc<br/>(PnL-based rewards)"]
    BvmfFileMatching["BvmfFileMatching<br/>(Order matching engine)"]
    
    Env --> StcknOptEnv
    StcknOptEnv --> RewardFunc
    StcknOptEnv --> BvmfFileMatching
    
    StcknOptEnv --> sense["sense()<br/>(Market state)"]
    StcknOptEnv --> reset_agent_state["_reset_agent_state()<br/>(Initialize agent)"]
    StcknOptEnv --> update_agent_pnl["_update_agent_pnl()<br/>(Update P&L)"]
    StcknOptEnv --> log_trial["log_trial()<br/>(Performance logging)"]
```

Sources: [market_gym/envs/stockn_option/environment.py:65-95]()

## Environment Initialization

The `StcknOptEnv` constructor accepts the same parameters as the base environment class but configures itself specifically for stock and option trading.

| Parameter | Type | Description |
|-----------|------|-------------|
| `l_fname` | list | Container zip files for simulation data |
| `l_instrument` | list | List of instruments to be simulated |
| `NextStopTime` | NextStopTime | Synchronization object for market books |
| `s_main_intrument` | string | Primary instrument being traded |
| `i_idx` | integer | Starting file index (optional) |
| `s_log_fname` | string | Log file name (optional) |

The environment automatically configures a PnL-based reward function upon initialization:

```python
self.reward_fun = RewardFunc()
self.reward_fun.set_func('pnl')
self.s_rwd_fun = 'pnl'
```

Sources: [market_gym/envs/stockn_option/environment.py:70-95]()

## Market State Representation

The `sense` method provides comprehensive market state information to agents. This method constructs a detailed view of the current market conditions across all instruments.

```mermaid
graph LR
    agent["Agent"]
    sense["sense()"]
    
    subgraph "Market Data Sources"
        order_book["Order Book<br/>(BvmfFileMatching)"]
        book_stats["Book Statistics<br/>(OFI, Delta OFI, etc.)"]
    end
    
    subgraph "Market State Components"
        mid_prices["Mid Prices<br/>(d_mid)"]
        spreads["Spreads<br/>(d_spread)"]
        tob["Top of Book<br/>(d_book)"]
        ofi["Order Flow Imbalance<br/>(d_ofi)"]
        delta_ofi["Delta OFI<br/>(d_delta_ofi)"]
        ratios["Bid/Ask Ratios<br/>(d_ratio)"]
        sizes["Order Sizes<br/>(d_size)"]
        agent_orders["Agent Orders<br/>(d_best_prices)"]
    end
    
    agent --> sense
    sense --> order_book
    sense --> book_stats
    
    order_book --> mid_prices
    order_book --> spreads
    order_book --> tob
    book_stats --> ofi
    book_stats --> delta_ofi
    order_book --> ratios
    order_book --> sizes
    agent --> agent_orders
```

Sources: [market_gym/envs/stockn_option/environment.py:116-203]()

### Market State Dictionary Structure

The `sense` method returns a comprehensive dictionary containing:

| Key | Description | Data Type |
|-----|-------------|-----------|
| `midPrice` | Mid prices for all instruments | dict |
| `spread` | Bid-ask spreads in basis points | dict |
| `TOB` | Top of book (best bid/ask prices and quantities) | dict |
| `OFI` | Order flow imbalance statistics | dict |
| `dOFI` | Delta order flow imbalance | dict |
| `ratio` | Bid-ask quantity ratios | dict |
| `size` | Order sizes at best prices | dict |
| `agentOrders` | Agent's current best bid/ask prices | dict |
| `HighLow` | High-low price statistics | dict |
| `deltaMid2` | Mid-price changes | dict |

Sources: [market_gym/envs/stockn_option/environment.py:184-202]()

## Agent State Management

The environment maintains state information for each agent, including position tracking and performance metrics.

### Agent State Reset

The `_reset_agent_state` method initializes default values for agent state tracking:

```python
d_rtn = {'Pnl': 0., 'OFI_Pnl': 0., 'Rwrd_Pnl': 0., 'Agent': agent,
         'best_bid': False, 'best_offer': False}
```

### PnL Updates

The `_update_agent_pnl` method is designed to update agent profit and loss calculations, though the current implementation returns a placeholder value of 0.

Sources: [market_gym/envs/stockn_option/environment.py:96-114]()

## Performance Logging and Analytics

The `log_trial` method provides comprehensive performance tracking and analytics for completed trading sessions.

```mermaid
graph TD
    log_trial["log_trial()"]
    
    subgraph "Performance Metrics"
        pnl_stats["PnL Statistics<br/>(min, max, MDD, percentiles)"]
        duration_stats["Duration Statistics<br/>(min, max, avg)"]
        position_data["Position Data<br/>(trades, quantities)"]
        reward_data["Reward Tracking<br/>(total reward)"]
    end
    
    subgraph "Data Processing"
        filter_outliers["filterout_outliers()<br/>(Remove outlier data points)"]
        mdd_calc["MDD Calculation<br/>(Maximum drawdown)"]
        trade_adjustment["Trade Adjustment<br/>(Exclude initial positions)"]
    end
    
    subgraph "Output"
        json_log["JSON Log File<br/>(results_*.json)"]
        trial_data["Trial Data<br/>(Environment storage)"]
    end
    
    log_trial --> pnl_stats
    log_trial --> duration_stats
    log_trial --> position_data
    log_trial --> reward_data
    
    pnl_stats --> filter_outliers
    filter_outliers --> mdd_calc
    position_data --> trade_adjustment
    
    mdd_calc --> json_log
    trade_adjustment --> json_log
    log_trial --> trial_data
```

Sources: [market_gym/envs/stockn_option/environment.py:205-334]()

### Logged Performance Metrics

The environment tracks and logs the following key performance indicators:

| Metric Category | Specific Metrics |
|-----------------|------------------|
| **PnL Analysis** | Final PnL, minimum, maximum, maximum drawdown, first value |
| **Duration Statistics** | Last duration, maximum, minimum, average |
| **Position Tracking** | Current positions, total trades by instrument |
| **Risk Metrics** | Risk model parameters, spread settings |
| **Learning Parameters** | Alpha, gamma, epsilon, reward function, decay function |

### Data Filtering

The environment uses the `filterout_outliers` function to clean performance data by grouping values by minute intervals, helping to reduce noise in performance analytics.

Sources: [market_gym/envs/stockn_option/environment.py:37-58](), [market_gym/envs/stockn_option/environment.py:225-250]()

## Integration with Market Infrastructure

The `StcknOptEnv` integrates seamlessly with the broader market_gym infrastructure:

- **Order Matching**: Uses `BvmfFileMatching` for realistic order execution
- **Reward Calculation**: Leverages `RewardFunc` for flexible reward schemes  
- **Base Functionality**: Inherits core environment capabilities from `Env`
- **Agent Interface**: Provides standardized market sensing and state management

The environment is registered and accessible through the standard market_gym environment factory system.

Sources: [market_gym/envs/stockn_option/__init__.py:11](), [market_gym/envs/stockn_option/environment.py:18-23]()

---

# Page: Limit Order Book Processing

# Limit Order Book Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/__init__.py](market_gym/__init__.py)
- [market_gym/lob/README.md](market_gym/lob/README.md)
- [market_gym/lob/__init__.py](market_gym/lob/__init__.py)
- [market_gym/lob/parser_data.py](market_gym/lob/parser_data.py)

</details>



This document covers the limit order book (LOB) processing system within the market_gym framework. The LOB system is responsible for parsing Brazilian market data files from BM&FBovespa (B3), reconstructing order books, and providing order matching functionality for trading simulations.

For information about the broader environment system that uses this LOB data, see [Environment System](#3.2). For details about data preprocessing scripts, see [Data Processing Scripts](#3.5).

## System Overview

The LOB processing system handles the complete pipeline from raw market data files to reconstructed limit order books that can be used by trading environments. The system is designed specifically for Brazilian derivatives markets and processes compressed data files containing order book updates and trade information.

```mermaid
graph TB
    subgraph "Raw Market Data"
        BVMF_ZIP["OFER_CPA_BMF_*.zip<br/>(Buy Orders)"]
        BVMF_VDA["OFER_VDA_BMF_*.zip<br/>(Sell Orders)"]
        TRADE_ZIP["Trade Files<br/>(NEG format)"]
    end
    
    subgraph "LOB Processing System"
        PARSER["LineParser<br/>Row-level parsing"]
        EXTRACTOR["extract_data()<br/>Data extraction"]
        MATCHER["BvmfFileMatching<br/>Order matching engine"]
    end
    
    subgraph "Processed Output"
        INSTR_FILES["Instrument-specific<br/>ZIP files"]
        CLEAN_DATA["Cleaned order book<br/>data"]
        LOB_STATE["Reconstructed<br/>limit order books"]
    end
    
    subgraph "Trading Environment"
        ENV_STATE["Environment state<br/>OFI, prices, spreads"]
        AGENT_OBS["Agent observations"]
    end
    
    BVMF_ZIP --> PARSER
    BVMF_VDA --> PARSER
    TRADE_ZIP --> PARSER
    
    PARSER --> EXTRACTOR
    EXTRACTOR --> INSTR_FILES
    INSTR_FILES --> MATCHER
    MATCHER --> LOB_STATE
    LOB_STATE --> ENV_STATE
    ENV_STATE --> AGENT_OBS
```

Sources: [market_gym/lob/parser_data.py:1-404](), [market_gym/lob/__init__.py:1-12](), [market_gym/lob/README.md:1-5]()

## Data Parsing Architecture

The parsing system is built around the `LineParser` class, which handles different types of market data files and applies appropriate layouts to parse the raw data strings.

### LineParser Class Structure

```mermaid
classDiagram
    class LineParser {
        +s_file_type: string
        +d_valid_values: dict
        +d_order_status: dict
        +d_aggressor: dict
        +d_side: dict
        +func_parse: function
        +last_identification: string
        +i_fileds_count: int
        +l_fields: list
        +__init__(s_file_type)
        +split_string(s_row)
        +parse_header(l_data)
        +parse_detail_book(l_data)
        +parse_detail_trade(l_data)
        +__call__(s_row)
    }
    
    class NoMappedException {
        +Exception for unmapped row lengths
    }
    
    class NoValidTypeException {
        +Exception for invalid file types
    }
    
    LineParser --> NoMappedException
    LineParser --> NoValidTypeException
```

The `LineParser` supports three file types:
- **BID**: Buy order data (`OFER_CPA_BMF` files)
- **ASK**: Sell order data (`OFER_VDA_BMF` files)  
- **TRADE**: Trade execution data (`NEG` files)

Sources: [market_gym/lob/parser_data.py:192-232](), [market_gym/lob/parser_data.py:24-38]()

### Data Field Mappings

The parser includes comprehensive mappings for Brazilian market data fields:

| Field Category | Mapping Dictionary | Purpose |
|---|---|---|
| Execution Types | `d_valid_values` | Order lifecycle events (New, Update, Cancel, etc.) |
| Order Status | `d_order_status` | Current order state (New, Filled, Canceled, etc.) |
| Order Side | `d_side` | Buy/Sell classification |
| Aggressor Flag | `d_aggressor` | Liquidity provision classification |
| Trade Indicators | `d_trade_indicator` | Trade vs. cancellation classification |

Sources: [market_gym/lob/parser_data.py:205-225]()

## Order Book Reconstruction Process

The system reconstructs limit order books using binary tree structures to maintain price-time priority for each instrument.

### Data Processing Flow

```mermaid
sequenceDiagram
    participant ZIP as "Compressed<br/>Market Data"
    participant PARSER as "LineParser"
    participant EXTRACTOR as "extract_data()"
    participant MATCHER as "BvmfFileMatching"
    participant BOOK as "LimitOrderBook"
    
    ZIP->>PARSER: "Raw data rows"
    PARSER->>PARSER: "split_string()"
    PARSER->>PARSER: "Identify row type<br/>(RH/MSG/RT)"
    
    alt Header Row (RH)
        PARSER->>PARSER: "parse_header()"
    else Message Row (MSG)
        PARSER->>PARSER: "parse_detail_book()<br/>or parse_detail_trade()"
    else Trailer Row (RT)
        PARSER->>PARSER: "End of file processing"
    end
    
    PARSER->>EXTRACTOR: "Parsed data dict"
    EXTRACTOR->>EXTRACTOR: "Filter by instrument"
    EXTRACTOR->>EXTRACTOR: "Sort by time priority"
    EXTRACTOR->>MATCHER: "Cleaned data files"
    MATCHER->>BOOK: "Reconstructed book state"
```

Sources: [market_gym/lob/parser_data.py:386-403](), [market_gym/lob/parser_data.py:108-189]()

## Core Processing Components

### Data Extraction Pipeline

The `extract_data()` function implements the main data processing pipeline:

```mermaid
flowchart TD
    START["extract_data(s_date, s_fname, s_type, l_instr)"]
    INIT["Initialize instrument files<br/>and parser"]
    READ["Read from ZIP archive"]
    PARSE["Parse each row with<br/>LineParser"]
    
    CLASSIFY{{"Row Type?"}}
    MSG["MSG: Order/Trade data<br/>Filter by instrument"]
    RH["RH: Header data<br/>Add to all files"]
    RT["RT: Trailer data<br/>Close files"]
    
    SORT["Sort data by:<br/>time, sequence, priority"]
    ZIP_OUT["Create instrument-specific<br/>ZIP files"]
    CLEANUP["Remove temporary files"]
    
    START --> INIT
    INIT --> READ
    READ --> PARSE
    PARSE --> CLASSIFY
    
    CLASSIFY -->|"Header"| RH
    CLASSIFY -->|"Message"| MSG
    CLASSIFY -->|"Trailer"| RT
    
    MSG --> SORT
    RH --> SORT
    RT --> SORT
    SORT --> ZIP_OUT
    ZIP_OUT --> CLEANUP
```

Sources: [market_gym/lob/parser_data.py:108-189]()

### Order Book Data Fields

The parsed order book data includes comprehensive order information:

| Field | Type | Description |
|---|---|---|
| `session_date` | string | Trading session date |
| `instrumento_symbol` | string | Instrument identifier |
| `order_side` | string | "Buy Order" or "Sell Order" |
| `seq_order_number` | string | Sequential order identifier |
| `execution_type` | string | Order lifecycle event |
| `priority_seconds` | float | Time-based priority for matching |
| `order_price` | float | Order price level |
| `total_qty_order` | int | Remaining order quantity |
| `order_status` | string | Current order state |
| `member` | int | Trading member identifier |

Sources: [market_gym/lob/parser_data.py:318-384]()

## Integration with Trading Environment

The LOB processing system provides the foundation for market simulation environments by:

1. **Historical Replay**: Reconstructing exact market conditions from archived data
2. **Order Matching**: Providing realistic trade execution through `BvmfFileMatching`
3. **State Representation**: Converting raw order flow into environment states
4. **Performance Metrics**: Enabling calculation of market microstructure indicators

The processed data flows into environment classes like `YieldCrvEnv` which use the reconstructed order books to provide realistic trading simulations for reinforcement learning agents.

Sources: [market_gym/lob/__init__.py:11](), [market_gym/lob/README.md:1-5]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/utils/README.md](market_gym/utils/README.md)

</details>



This document provides an overview of the utility modules in the `market_gym.utils` package that support the core trading framework with specialized functions for data analysis, visualization, and Brazilian market calculations.

For detailed documentation of the visualization system, see [Visualization](#3.4.1). For comprehensive coverage of Brazilian interest rate market utilities, see [Brazilian Market Utilities](#3.4.2).

## Purpose and Scope

The utilities package provides supporting functionality for the market simulation framework, including:

- Brazilian interest rate market calculations and data retrieval
- Data visualization and exploratory data analysis tools  
- Microstructure statistics and data structures
- Helper functions used across the framework

These utilities are designed to be imported and used by other components in the system rather than serving as standalone applications.

## Utility Modules Overview

The `market_gym.utils` package contains several specialized modules that provide domain-specific functionality:

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `di_utilities.py` | Brazilian interest rate market calculations | Working days calculation, settlement price retrieval, DI1 contract utilities |
| `eda.py` | Exploratory data analysis and visualization | Result visualization functions, data analysis helpers |
| `microstruct_stats.py` | Microstructure data handling | Data structures for microstructure information |

## System Integration

```mermaid
graph TD
    subgraph "Core Framework"
        ENV["Env Classes"]
        SIM["Simulator"]
        AGENT["Agent Classes"]
    end
    
    subgraph "market_gym.utils"
        DI["di_utilities.py"]
        EDA["eda.py"] 
        MICRO["microstruct_stats.py"]
    end
    
    subgraph "External Data Sources"
        BVMF["BVMF Website"]
        MARKET["Market Data Files"]
    end
    
    ENV --> DI
    SIM --> EDA
    AGENT --> EDA
    
    DI --> BVMF
    MICRO --> MARKET
    
    DI --> ENV
    EDA --> SIM
    MICRO --> ENV
```

Sources: [market_gym/utils/README.md:1-28]()

## Brazilian Market Utilities

The `di_utilities.py` module provides specialized functions for working with Brazilian interest rate markets, particularly DI1 futures contracts. Key capabilities include:

- **Expiration Calculations**: Computing days to expiration for DI1 contracts
- **Settlement Data**: Retrieving settlement prices from BVMF website
- **Working Days**: Brazilian market calendar calculations

Example usage pattern for DI1 expiration calculations:

```python
from market_gym.utils import di_utilities

# Calculate expiration days for DI1 contracts
for contract in ['DI1N18', 'DI1N19', 'DI1F20']:
    days, exp_date, ref_date = di_utilities.calculateDI1expirationDays(
        contract, s_today='01/05/2017'
    )
```

Sources: [market_gym/utils/README.md:5-27]()

## Data Analysis and Visualization

The `eda.py` module contains functions for analyzing simulation results and visualizing market data:

- **Result Visualization**: Functions to display trading performance metrics
- **Data Analysis**: Tools for exploring market microstructure data
- **Statistical Helpers**: Supporting functions for data analysis workflows

Note that some functions in this module may be deprecated and require updates for current system compatibility.

Sources: [market_gym/utils/README.md:6]()

## Microstructure Statistics

The `microstruct_stats.py` module implements data structures for handling market microstructure information:

- **Data Structures**: Classes for organizing microstructure data
- **Statistical Calculations**: Functions for computing market microstructure metrics
- **Integration**: Uses classes from `utils.py` for additional functionality

This module supports the order book processing and market state representation used by the trading environments.

Sources: [market_gym/utils/README.md:7]()

## Usage Patterns

```mermaid
graph LR
    subgraph "Import Pattern"
        IMPORT["from market_gym.utils import module"]
    end
    
    subgraph "Utility Functions"
        CALC["Calculation Functions"]
        VIZ["Visualization Functions"]
        DATA["Data Structures"]
    end
    
    subgraph "Core System"
        ENV_USE["Environment Classes"]
        SIM_USE["Simulation Logic"]
        AGENT_USE["Agent Implementation"]
    end
    
    IMPORT --> CALC
    IMPORT --> VIZ
    IMPORT --> DATA
    
    CALC --> ENV_USE
    VIZ --> SIM_USE
    DATA --> AGENT_USE
```

The utilities are typically imported directly into the modules that need them, providing specialized functionality without requiring users to understand implementation details. The Brazilian market utilities are particularly important for environments trading DI1 contracts, while visualization utilities support result analysis and debugging.

Sources: [market_gym/utils/README.md:1-28]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/utils/book_rendering.py](market_gym/utils/book_rendering.py)

</details>



This document covers the real-time visualization system provided by the `book_rendering` module within the market_gym utilities package. The visualization system renders live order book data and agent performance metrics during trading simulations, enabling real-time monitoring of market conditions and agent behavior.

For information about other utility modules, see [Brazilian Market Utilities](#3.4.2). For details about the overall market_gym framework that this visualization system supports, see [Core Classes](#3.1).

## Visualization Architecture

The visualization system is built around matplotlib and provides a dynamic dashboard for monitoring trading simulations in real-time.

```mermaid
graph TB
    subgraph "Visualization System"
        INIT["img_init()"]
        UPDATE["img_update()"]
        STYLES["Text Styles"]
    end
    
    subgraph "Display Components"
        TIME["Time Display"]
        SUMMARY["Agent Summary Panel"]
        BOOKS["Order Book Panels"]
    end
    
    subgraph "Data Sources"
        ENV["Environment (e)"]
        AGENT["Agent (a)"]
        MATCHING["order_matching"]
        BOOK_DATA["Order Book Data"]
    end
    
    subgraph "Matplotlib Framework"
        FIG["Figure"]
        SUBPLOTS["subplot2grid()"]
        TEXT_OBJECTS["Text Objects"]
        AXES["Axes"]
    end
    
    INIT --> TIME
    INIT --> SUMMARY  
    INIT --> BOOKS
    
    UPDATE --> TIME
    UPDATE --> SUMMARY
    UPDATE --> BOOKS
    
    ENV --> INIT
    ENV --> UPDATE
    AGENT --> UPDATE
    
    MATCHING --> TIME
    BOOK_DATA --> BOOKS
    
    INIT --> FIG
    UPDATE --> TEXT_OBJECTS
    
    STYLES --> TEXT_OBJECTS
```

Sources: [market_gym/utils/book_rendering.py:1-174]()

## Real-time Update Flow

The visualization system follows a two-phase approach: initialization and continuous updates during simulation.

```mermaid
sequenceDiagram
    participant SIM as "Simulator"
    participant ENV as "Environment (e)"
    participant AGENT as "Agent (a)"
    participant VIZ as "book_rendering"
    participant PLT as "matplotlib"
    
    SIM->>PLT: Create figure
    SIM->>VIZ: img_init(fig, e)
    VIZ->>ENV: get_order_book() for each instrument
    VIZ->>PLT: Create subplot2grid layout
    VIZ->>PLT: Initialize text objects
    VIZ-->>SIM: Return d_obj (display objects)
    
    loop "Simulation Steps"
        SIM->>ENV: step()
        ENV->>AGENT: Market update
        SIM->>VIZ: img_update(d_obj, e, a)
        VIZ->>ENV: get_order_book() current data
        VIZ->>AGENT: Read performance metrics
        VIZ->>PLT: Update text content
        VIZ->>PLT: Highlight agent orders
        PLT->>SIM: Refresh display
    end
```

Sources: [market_gym/utils/book_rendering.py:28-116](), [market_gym/utils/book_rendering.py:119-174]()

## Key Components

### Initialization Function

The `img_init()` function sets up the visualization layout and creates the initial display structure:

| Component | Function | Location |
|-----------|----------|----------|
| Time Display | Shows current simulation time | Top center panel |
| Agent Summary | PnL, position, and trading metrics | Top right panel |
| Order Books | Live order book data for each instrument | Grid layout below |

The function dynamically calculates the grid layout based on the number of instruments being traded, using `subplot2grid()` to create a responsive dashboard layout.

**Key Parameters:**
- `fig`: matplotlib figure object
- `e`: Environment instance containing market data
- Returns: `d_obj` dictionary containing all display objects for updates

Sources: [market_gym/utils/book_rendering.py:28-116]()

### Update Function

The `img_update()` function refreshes the display with current market and agent data:

```mermaid
graph LR
    subgraph "Agent Data Extraction"
        PNL["agent_states[a]['Pnl']"]
        POS["agent_states[a][s_main_intrument]['Position']"]
        TRADES["qAsk + qBid totals"]
        DELTA["a.f_delta_pnl"]
        ORDERS["a.d_order_tree prices"]
    end
    
    subgraph "Market Data Extraction"
        TIME_DATA["e.order_matching.s_time"]
        BOOK_DATA["e.get_order_book() for each instrument"]
        MAIN_INSTR["e.s_main_intrument"]
    end
    
    subgraph "Display Updates"
        TIME_UPDATE["Update time display"]
        SUMMARY_UPDATE["Update PnL and position"]
        BOOK_UPDATE["Update order book displays"]
        HIGHLIGHT["Highlight agent orders"]
    end
    
    PNL --> SUMMARY_UPDATE
    POS --> SUMMARY_UPDATE
    TRADES --> SUMMARY_UPDATE
    DELTA --> SUMMARY_UPDATE
    
    TIME_DATA --> TIME_UPDATE
    BOOK_DATA --> BOOK_UPDATE
    ORDERS --> HIGHLIGHT
    MAIN_INSTR --> HIGHLIGHT
```

Sources: [market_gym/utils/book_rendering.py:119-174]()

### Text Styling System

The module defines several text style dictionaries for consistent formatting:

- `text_style`: Standard text formatting for order book data
- `header_style`: Bold formatting for column headers
- `time_style`: Large, centered formatting for time display
- `info_style`: Left-aligned formatting for agent metrics

Sources: [market_gym/utils/book_rendering.py:14-26]()

## Integration with Environment and Agent

### Environment Integration

The visualization system integrates with the Environment class through several key methods:

- `e.l_instrument`: List of trading instruments to display
- `e.get_order_book(s_cmm, True)`: Retrieves current order book data
- `e.order_matching.s_time`: Current simulation time
- `e.s_main_intrument`: Primary trading instrument identifier
- `e.agent_states[a]`: Agent performance data stored in environment

### Agent Integration

Agent-specific data is accessed for performance monitoring:

- `a.f_delta_pnl`: Current position PnL
- `a.d_order_tree[instrument]['ASK/BID'].keys()`: Agent's active order prices

The system highlights agent orders in the order book display by applying gray background styling to prices where the agent has active orders.

Sources: [market_gym/utils/book_rendering.py:122-140](), [market_gym/utils/book_rendering.py:155-169]()

## Display Layout and Metrics

### Order Book Display Format

Each order book panel shows a standardized 5-level view:

| Column | Content | Format |
|--------|---------|--------|
| qBid | Bid quantities | `{:0,.0f}` (comma-separated integers) |
| Bid | Bid prices | `{:0.02f}` (2 decimal places) |
| Ask | Ask prices | `{:0.02f}` (2 decimal places) |
| qAsk | Ask quantities | `{:0,.0f}` (comma-separated integers) |

### Agent Summary Metrics

The summary panel displays:

- **PnL**: Total profit and loss in Brazilian Reais (`R$ {:.01f}`)
- **Position**: Current position on main instrument (`{:.0f}`)
- **PnL on Position**: Position-specific PnL (`{:.01f}`)
- **Total Traded**: Sum of bid and ask quantities (`{:.0f}`)

### Visual Indicators

Agent orders are highlighted with gray background (`facecolor='gray', alpha=0.5`) to distinguish them from market orders, providing immediate visual feedback on agent placement in the order book.

Sources: [market_gym/utils/book_rendering.py:81-86](), [market_gym/utils/book_rendering.py:96-111](), [market_gym/utils/book_rendering.py:141-144](), [market_gym/utils/book_rendering.py:155-169]()

---

# Page: Brazilian Market Utilities

# Brazilian Market Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/utils/di_utilities.py](market_gym/utils/di_utilities.py)

</details>



This document covers the Brazilian market-specific utilities provided by the `di_utilities` module, which implements functions and classes for working with Brazilian DI1 (Depósito Interbancário) interest rate futures contracts. These utilities handle market calendar calculations, contract expiration logic, and settlement price retrieval from the Brazilian exchange (B3/BVMF).

For information about other utility modules like visualization, see [Visualization](#3.4.1). For details about how these utilities integrate with trading environments, see [Interest Rate Environment](#3.2.2).

## Overview

The `di_utilities` module provides three main categories of functionality:

- **Market Calendar Operations**: Working day calculations using Brazilian business day calendars
- **Contract Mathematics**: DI1 futures contract expiration and pricing calculations  
- **Data Management**: Settlement price retrieval and caching from B3 exchange website

```mermaid
graph TB
    subgraph "Brazilian Market Utilities"
        WD["WorkingDays()"]
        CALC["calulateDI1expirationDays()"]
        PARAM["get_param_to_env()"]
        SETTLE["Settlements class"]
    end
    
    subgraph "Data Sources"
        DU_FILE["data/misc/du.txt"]
        CONFIG_FILE["data/misc/config.txt"] 
        AJUSTES_FILE["data/misc/ajustes.tsv"]
        B3_WEB["B3 Exchange Website"]
    end
    
    subgraph "Environment Integration"
        YIELD_ENV["YieldCrvEnv"]
        ENV_SETUP["Environment Parameter Setup"]
    end
    
    WD --> DU_FILE
    CALC --> CONFIG_FILE
    CALC --> DU_FILE
    PARAM --> SETTLE
    PARAM --> CALC
    SETTLE --> AJUSTES_FILE
    SETTLE --> B3_WEB
    
    PARAM --> ENV_SETUP
    ENV_SETUP --> YIELD_ENV
```

Sources: [market_gym/utils/di_utilities.py:1-324]()

## Market Calendar System

The working days calculation system uses Brazilian market calendar data to compute business days between dates, which is essential for interest rate calculations in the Brazilian market.

### Core Calendar Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `WorkingDays()` | Calculate business days between two dates | `s_start`, `s_end`, `df_du`, `b_returnDF` |
| `truncate()` | Round financial values to specified decimal places | `f`, `n` |

```mermaid
graph LR
    subgraph "Calendar Data Loading"
        DU_TXT["du.txt"] --> DF_DU["DF_DU DataFrame"]
        CONFIG_TXT["config.txt"] --> DF_CONFIG["DF_CONFIG DataFrame"]
    end
    
    subgraph "Working Days Calculation"
        START_DATE["Start Date"] --> WD_FUNC["WorkingDays()"]
        END_DATE["End Date"] --> WD_FUNC
        DF_DU --> WD_FUNC
        WD_FUNC --> BUS_DAYS["Business Days Count"]
        WD_FUNC --> DATE_RANGE["Date Range DataFrame"]
    end
    
    subgraph "Date Processing"
        STR_INPUT["String Dates<br/>dd/mm/yyyy"] --> DATE_CONV["Date Conversion"]
        TS_INPUT["Timestamp Objects"] --> DATE_CONV
        DATE_CONV --> WD_FUNC
    end
```

The `WorkingDays()` function handles multiple input formats and can return either a count of business days or a DataFrame containing all valid dates in the range [market_gym/utils/di_utilities.py:34-69]().

Sources: [market_gym/utils/di_utilities.py:21-28](), [market_gym/utils/di_utilities.py:34-69](), [market_gym/utils/di_utilities.py:72-78]()

## DI1 Contract Calculations

The module provides specialized functions for calculating DI1 futures contract parameters, which are central to Brazilian interest rate trading.

### Contract Expiration Logic

The `calulateDI1expirationDays()` function extracts contract information from instrument names and calculates days to expiration:

```mermaid
graph TB
    subgraph "Contract Name Parsing"
        INSTRUMENT["DI1 Instrument Name<br/>e.g., 'DI1F18'"] --> YEAR_EXTRACT["Extract Year: 4:7 + 2000"]
        INSTRUMENT --> MONTH_EXTRACT["Extract Month Code: 3:4"]
        MONTH_EXTRACT --> CONFIG_LOOKUP["Config Lookup<br/>DI_VENC mapping"]
    end
    
    subgraph "Expiration Calculation"
        YEAR_EXTRACT --> EXP_DATE["Expiration Date<br/>datetime(year, month, 1)"]
        CONFIG_LOOKUP --> EXP_DATE
        TODAY_DATE["Today Date"] --> WD_CALC["WorkingDays()"]
        EXP_DATE --> WD_CALC
        WD_CALC --> DAYS_TO_EXP["Days to Expiration"]
    end
    
    subgraph "Return Values"
        DAYS_TO_EXP --> RTN_DU["i_du: Working Days"]
        EXP_DATE --> RTN_VENC["ts_venc: Expiration Date"]
        TODAY_DATE --> RTN_TODAY["ts_today: Today Date"]
    end
```

The function supports both current date calculation and historical date specification [market_gym/utils/di_utilities.py:85-112]().

### Environment Parameter Generation

The `get_param_to_env()` function integrates contract calculations with settlement data to provide complete parameter sets for trading environments:

```mermaid
flowchart LR
    subgraph "Input Processing"
        DATE_STR["Date String<br/>AAAAMMDD"] --> DATE_CONV["Date Conversion<br/>dd/mm/yyyy"]
        INSTRUMENTS["Instrument List"] --> LOOP_PROC["Loop Processing"]
    end
    
    subgraph "Per-Instrument Calculation"
        LOOP_PROC --> EXP_CALC["calulateDI1expirationDays()"]
        LOOP_PROC --> SETTLE_DATA["Settlements.getData()"]
        EXP_CALC --> DU_LIST["Days to Maturity"]
        SETTLE_DATA --> PU_CURRENT["Current PU"]
        SETTLE_DATA --> PRICE_ADJ["Adjusted Price<br/>Interest Rate"]
    end
    
    subgraph "Output Lists"
        DU_LIST --> L_DU["l_du: [[days...]]"]
        PU_CURRENT --> L_PU["l_pu: [[prices...]]"]
        PRICE_ADJ --> L_PRICE_ADJ["l_price_adj: [[rates...]]"]
    end
```

This function provides the standardized interface between market data and the YieldCrvEnv environment [market_gym/utils/di_utilities.py:115-143]().

Sources: [market_gym/utils/di_utilities.py:85-112](), [market_gym/utils/di_utilities.py:115-143]()

## Settlement Data Management

The `Settlements` class provides comprehensive management of DI1 contract settlement prices, including data retrieval, caching, and web scraping capabilities.

### Settlements Class Architecture

```mermaid
graph TB
    subgraph "Settlements Class"
        INIT["__init__()"] --> LOAD_LOCAL["Load Local Data<br/>ajustes.tsv"]
        INIT --> WEB_CONFIG["Web URL Configuration"]
        
        GET_DATA["getData()"] --> CHECK_CACHE["Check Local Cache"]
        CHECK_CACHE --> WEB_FETCH["_getFromWeb()"]
        CHECK_CACHE --> RETURN_DATA["Return DataFrame"]
        
        GET_SETTLE["getSettlements()"] --> MULTI_CMM["Multiple Commodities"]
        MULTI_CMM --> PU_ANT["PU_Anterior DataFrame"]
        MULTI_CMM --> PU_ATUAL["PU_Atual DataFrame"]
        
        WEB_FETCH --> PARSE_HTML["Parse B3 HTML"]
        PARSE_HTML --> UPDATE_CACHE["Update Local Cache"]
        UPDATE_CACHE --> SAVE_TSV["Save ajustes.tsv"]
    end
    
    subgraph "Data Storage Structure"
        D_SETTLE["d_settlements<br/>{cmm: {date: {PU_Anterior, PU_Atual}}}"]
        TSV_FILE["ajustes.tsv<br/>Persistent Storage"]
    end
    
    LOAD_LOCAL --> D_SETTLE
    UPDATE_CACHE --> D_SETTLE
    SAVE_TSV --> TSV_FILE
```

### Data Retrieval Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `getData()` | Get settlement data for single commodity | `s_cmm`, `s_start`, `s_end`, `b_notInclude` | DataFrame with PU_Anterior, PU_Atual |
| `getSettlements()` | Get settlement data for multiple commodities | `l_cmm`, `s_start`, `s_end` | Two DataFrames (anterior, atual) |
| `_getFromWeb()` | Scrape settlement data from B3 website | `s_date`, `s_filter` | Dictionary of settlement data |

The class implements intelligent caching, only fetching new data when local cache misses occur [market_gym/utils/di_utilities.py:146-323]().

### Web Scraping Process

```mermaid
sequenceDiagram
    participant Client as "getData()"
    participant Cache as "Local Cache"
    participant Web as "_getFromWeb()"
    participant B3 as "B3 Website"
    participant File as "ajustes.tsv"
    
    Client->>Cache: Check for date/commodity
    alt Cache Hit
        Cache->>Client: Return cached data
    else Cache Miss
        Client->>Web: Request settlement data
        Web->>B3: HTTP GET request
        B3->>Web: HTML response
        Web->>Web: Parse table with BeautifulSoup
        Web->>Cache: Store parsed data
        Cache->>File: Update persistent storage
        Web->>Client: Return settlement data
    end
```

The web scraping targets the B3 exchange settlements page and parses HTML tables to extract current and previous settlement prices [market_gym/utils/di_utilities.py:274-323]().

Sources: [market_gym/utils/di_utilities.py:146-175](), [market_gym/utils/di_utilities.py:176-243](), [market_gym/utils/di_utilities.py:245-272](), [market_gym/utils/di_utilities.py:274-323]()

## Data File Structure

The module relies on several configuration and data files that define Brazilian market parameters:

| File | Purpose | Format | Usage |
|------|---------|--------|-------|
| `data/misc/du.txt` | Brazilian business day calendar | Tab-separated, DATE column | Working day calculations |
| `data/misc/config.txt` | DI1 contract configuration | Tab-separated, TIPO/ITEM/VALOR | Month code mapping |
| `data/misc/ajustes.tsv` | Cached settlement prices | Tab-separated, multiple columns | Settlement data storage |

### Configuration File Usage

The `config.txt` file provides mappings between DI1 contract month codes and numeric months, enabling the contract name parsing logic [market_gym/utils/di_utilities.py:106-108]().

The global variables `DF_DU` and `DF_CONFIG` are loaded at module import time and used throughout the utility functions [market_gym/utils/di_utilities.py:21-27]().

Sources: [market_gym/utils/di_utilities.py:21-27](), [market_gym/utils/di_utilities.py:156](), [market_gym/utils/di_utilities.py:161-164]()

## Integration with Trading System

These utilities integrate with the broader trading system through the YieldCrvEnv environment, providing the market-specific calculations needed for Brazilian interest rate futures trading.

```mermaid
graph LR
    subgraph "di_utilities Module"
        GET_PARAM["get_param_to_env()"]
        SETTLEMENTS["Settlements class"]
        WD_FUNC["WorkingDays()"]
        DI1_CALC["calulateDI1expirationDays()"]
    end
    
    subgraph "Environment System"
        YIELD_ENV["YieldCrvEnv"]
        ENV_INIT["Environment Initialization"]
        REWARD_CALC["Reward Calculation"]
    end
    
    subgraph "Market Data Flow"
        HIST_DATA["Historical Settlement Data"]
        CONTRACT_PARAMS["Contract Parameters"]
        TRADING_STATE["Trading State"]
    end
    
    GET_PARAM --> ENV_INIT
    SETTLEMENTS --> HIST_DATA
    DI1_CALC --> CONTRACT_PARAMS
    WD_FUNC --> CONTRACT_PARAMS
    
    ENV_INIT --> YIELD_ENV
    HIST_DATA --> YIELD_ENV
    CONTRACT_PARAMS --> YIELD_ENV
    YIELD_ENV --> TRADING_STATE
```

The module serves as the bridge between raw Brazilian market data and the standardized environment interface expected by the reinforcement learning framework.

Sources: [market_gym/utils/di_utilities.py:115-143]()

---

# Page: Data Processing Scripts

# Data Processing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/scripts/README.md](market_gym/scripts/README.md)
- [market_gym/scripts/book_cleaner.py](market_gym/scripts/book_cleaner.py)
- [market_gym/scripts/preprocess.py](market_gym/scripts/preprocess.py)

</details>



This document covers the data processing scripts within the `market_gym.scripts` module that are responsible for preprocessing and cleaning raw Brazilian market data from BVMF/B3 exchange files. These scripts transform raw order book data into a clean format suitable for use in trading simulations.

For information about the limit order book processing system used during simulation runtime, see [Limit Order Book Processing](#3.3). For details about the overall market_gym package structure, see [market_gym Package](#3).

## Purpose and Scope

The data processing scripts handle the complex task of cleaning and validating order book data from Brazilian exchanges. The scripts identify and remove invalid orders, detect price crossings, and prepare standardized datasets for reinforcement learning experiments. The main components include:

- **Preprocessing pipeline** for extracting and cleaning raw exchange data
- **Order book reconstruction** classes for validating order sequences  
- **Data validation** logic to identify problematic orders and price crossings

## Processing Pipeline Overview

The data processing pipeline transforms raw BVMF exchange files through multiple stages of cleaning and validation:

```mermaid
graph TB
    subgraph "Raw Data Sources"
        OFER_CPA["OFER_CPA_BMF_*.zip<br/>Bid Order Files"]
        OFER_VDA["OFER_VDA_BMF_*.zip<br/>Ask Order Files"] 
        OFER_OPCOES["OFER_*_OPCOES_*.zip<br/>Options Files"]
        OFER_VISTA["OFER_*_*.zip<br/>Stock Files"]
    end
    
    subgraph "Extraction Phase"
        EXTRACT["parser_data.extract_data()<br/>Extract by Instrument"]
        TEMP_FILES["data/temp/{date}/<br/>{instrument}_{SIDE}.zip"]
    end
    
    subgraph "Cleaning Phase"
        BOOK_CLEANER["LimitOrderBook<br/>Validate Orders"]
        BLACKLIST["Invalid Order Detection<br/>d_wrongbid, d_wrongask"]
        WARNING["Price Crossing Detection<br/>d_warningbid, d_warningask"]
    end
    
    subgraph "Output Phase"
        CLEANED_FILES["data/temp/{date}/<br/>{instrument}_{SIDE}_new.zip"]
        FINAL_CHECK["Final Validation<br/>Check Crossing Prices"]
        PROCESSED["data/preprocessed/<br/>Ready for Simulation"]
    end
    
    OFER_CPA --> EXTRACT
    OFER_VDA --> EXTRACT
    OFER_OPCOES --> EXTRACT
    OFER_VISTA --> EXTRACT
    
    EXTRACT --> TEMP_FILES
    TEMP_FILES --> BOOK_CLEANER
    
    BOOK_CLEANER --> BLACKLIST
    BOOK_CLEANER --> WARNING
    BLACKLIST --> CLEANED_FILES
    WARNING --> CLEANED_FILES
    
    CLEANED_FILES --> FINAL_CHECK
    FINAL_CHECK --> PROCESSED
```

Sources: [market_gym/scripts/preprocess.py:47-95](), [market_gym/scripts/preprocess.py:309-356]()

## Main Preprocessing Script

The main entry point for data processing is the `preprocess.py` script, which orchestrates the entire cleaning pipeline:

### Command Line Interface

The script accepts several parameters to control processing behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `date` | Date in YYYYMMDD format | Required |
| `--secrun` | Whether this is a second cleaning run | `True` |
| `--filetype` | File type: BMF, VISTA, or OPCOES | BMF |

### Processing Functions

The script provides two main processing functions:

```mermaid
graph TD
    subgraph "process_files()"
        PF_EXTRACT["Extract data from ZIP files<br/>parser_data.extract_data()"]
        PF_CLEAN["Initial cleaning pass<br/>cleaning_files()"]
    end
    
    subgraph "cleaning_files()"
        CF_BOOKS["Create LimitOrderBook instances<br/>book_cleaner.LimitOrderBook"]
        CF_VALIDATE["Validate order sequences<br/>Check for invalid trades"]
        CF_FILTER["Filter out invalid orders<br/>Create cleaned ZIP files"]
        CF_RECHECK["Second validation pass<br/>Check price crossings"]
    end
    
    PF_EXTRACT --> PF_CLEAN
    PF_CLEAN --> CF_BOOKS
    CF_BOOKS --> CF_VALIDATE
    CF_VALIDATE --> CF_FILTER
    CF_FILTER --> CF_RECHECK
```

### Instrument Configuration

The script processes different instrument sets based on file type:

- **BMF**: Interest rate futures like `DI1F18`, `DI1N18`, `DI1F19`, etc.
- **VISTA**: Stock instruments like `PETR4`, `VALE5`
- **OPCOES**: Option contracts like `PETRQ34`, `PETRE34`, etc.

Sources: [market_gym/scripts/preprocess.py:47-95](), [market_gym/scripts/preprocess.py:337-346](), [market_gym/scripts/preprocess.py:97-307]()

## Order Book Cleaning Classes

The `book_cleaner.py` module contains the core classes responsible for reconstructing and validating order books:

### Class Hierarchy

```mermaid
graph TD
    subgraph "Core Order Management"
        ORDER["Order<br/>Single order representation"]
        PRICE_LEVEL["PriceLevel<br/>Orders at same price<br/>FastRBTree storage"]
    end
    
    subgraph "Book Side Management"
        BOOK_SIDE["BookSide<br/>Base class for bid/ask"]
        BID_SIDE["BidSide<br/>Bid order management"]
        ASK_SIDE["AskSide<br/>Ask order management"]
    end
    
    subgraph "Full Book Management"
        LOB["LimitOrderBook<br/>Coordinates both sides<br/>Validation logic"]
    end
    
    ORDER --> PRICE_LEVEL
    PRICE_LEVEL --> BOOK_SIDE
    BOOK_SIDE --> BID_SIDE
    BOOK_SIDE --> ASK_SIDE
    BID_SIDE --> LOB
    ASK_SIDE --> LOB
```

### Order and PriceLevel Classes

The `Order` class represents individual orders with validation and comparison methods:

- Stores original message data in `d_msg` dictionary
- Calculates remaining quantity after trades
- Provides equality comparison based on order ID
- Supports hash table operations for fast lookups

The `PriceLevel` class manages multiple orders at the same price using a `FastRBTree`:

- Maintains total quantity at the price level
- Handles order additions, deletions, and modifications
- Validates price consistency across operations

### BookSide Classes

The `BookSide` base class provides core functionality for processing one side of the order book:

- Parses incoming order messages using `LineParser`
- Maintains order mapping in `d_order_map` dictionary
- Handles order lifecycle: New, Replaced, Partially Filled, Canceled, Expired, Filled
- Tracks last traded price for each side

The `BidSide` and `AskSide` subclasses implement side-specific price sorting:

- **BidSide**: Returns highest prices first (`nlargest()`)
- **AskSide**: Returns lowest prices first (`nsmallest()`)

Sources: [market_gym/scripts/book_cleaner.py:56-125](), [market_gym/scripts/book_cleaner.py:126-231](), [market_gym/scripts/book_cleaner.py:233-472]()

## Order Validation Logic

The `LimitOrderBook` class implements sophisticated validation logic to identify problematic orders:

### Validation Categories

```mermaid
graph TB
    subgraph "Invalid Order Detection"
        PASSIVE_TRADE["Passive Trade Validation<br/>mount_blacklist_when_passive()"]
        ACTIVE_TRADE["Active Trade Validation<br/>mount_blacklist_when_active()"]
        WRONG_BID["d_wrongbid<br/>Invalid bid orders"]
        WRONG_ASK["d_wrongask<br/>Invalid ask orders"]
    end
    
    subgraph "Price Crossing Detection"
        CROSS_CHECK["mount_crossed_prices_list()<br/>Detect price crossings"]
        WARNING_BID["d_warningbid<br/>Crossing bid orders"]
        WARNING_ASK["d_warningask<br/>Crossing ask orders"]
    end
    
    subgraph "Validation Triggers"
        TRADE_MSG["Trade Messages<br/>Check against book state"]
        NEW_MSG["New/Replaced Orders<br/>Check price validity"]
    end
    
    TRADE_MSG --> PASSIVE_TRADE
    TRADE_MSG --> ACTIVE_TRADE
    PASSIVE_TRADE --> WRONG_BID
    PASSIVE_TRADE --> WRONG_ASK
    ACTIVE_TRADE --> WRONG_BID
    ACTIVE_TRADE --> WRONG_ASK
    
    NEW_MSG --> CROSS_CHECK
    CROSS_CHECK --> WARNING_BID
    CROSS_CHECK --> WARNING_ASK
```

### Blacklist Generation

The system maintains dictionaries tracking problematic orders:

- **`d_wrongbid`/`d_wrongask`**: Orders that should have been executed but weren't
- **`d_warningbid`/`d_warningask`**: Orders that cause price crossings

These blacklists are used during the filtering phase to remove invalid orders from the final dataset.

Sources: [market_gym/scripts/book_cleaner.py:815-875](), [market_gym/scripts/book_cleaner.py:876-948](), [market_gym/scripts/book_cleaner.py:782-813]()

## Data Flow and File Structure

### Directory Structure

The processing pipeline uses a specific directory structure:

```
data/
├── original/              # Raw BVMF ZIP files
│   ├── OFER_CPA_BMF_*.zip
│   └── OFER_VDA_BMF_*.zip
├── temp/{date}/           # Intermediate processing
│   ├── {instrument}_BID.zip
│   ├── {instrument}_ASK.zip
│   ├── {instrument}_BID_new.zip
│   └── {instrument}_ASK_new.zip
└── preprocessed/          # Final cleaned data
```

### Processing Stages

The data flows through multiple cleaning iterations:

1. **Initial extraction**: Raw files → instrument-specific files
2. **First cleaning pass**: Identify invalid orders using `LimitOrderBook` 
3. **Filtering**: Remove blacklisted orders, create `_new.zip` files
4. **Second validation**: Re-validate cleaned data for price crossings
5. **Final output**: Prepare data for simulation use

### Performance Monitoring

The script tracks processing statistics:

- Total file sizes processed (in MB)
- Number of lines processed vs. filtered out
- Order book validation statistics (crossings, invalid orders)
- Processing time for each phase

Sources: [market_gym/scripts/preprocess.py:185-230](), [market_gym/scripts/preprocess.py:67-84](), [market_gym/scripts/README.md:1-8]()

---

# Page: Data and Configuration

# Data and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/misc/ajustes.tsv](data/misc/ajustes.tsv)
- [data/misc/config.txt](data/misc/config.txt)
- [data/misc/du.txt](data/misc/du.txt)

</details>



This document covers the data files, configuration parameters, and file formats used by the rl_trading system. This includes market data formats, configuration files, and the data processing pipeline for Brazilian interest rate futures trading.

For information about the preprocessing scripts that transform raw BVMF data, see [Data Processing Scripts](#3.5). For details about how environments consume this data during simulation, see [Interest Rate Environment](#3.2.2).

## Data Sources and Formats

The system processes multiple types of data files to support Brazilian interest rate futures trading simulations:

### Settlement Price Data

Settlement prices are stored in tab-separated value format and provide daily price adjustments for DI1 futures contracts.

**File Format: `data/misc/ajustes.tsv`**

| Column | Description | Example |
|--------|-------------|---------|
| `CMM` | Contract code (instrument + expiry) | `DI1F17`, `DI1G18` |
| `DATA` | Date in DD/MM/YYYY format | `02/01/2017` |
| `PU_ANTERIOR` | Previous settlement price | `99999.98` |
| `PU_ATUAL` | Current settlement price | `100000.0` |

The contract codes follow the pattern `DI1{MONTH}{YEAR}` where month letters map to expiration months as defined in the configuration.

```mermaid
graph LR
    subgraph "Settlement Data Flow"
        TSV["ajustes.tsv<br/>Settlement Prices"]
        DI_UTILS["di_utilities.py<br/>Price Calculations"]
        ENV["YieldCrvEnv<br/>Environment State"]
    end
    
    TSV --> DI_UTILS
    DI_UTILS --> ENV
    
    subgraph "Data Structure"
        CONTRACTS["Contract Codes<br/>DI1F17, DI1G18, etc."]
        PRICES["Settlement Prices<br/>PU_ANTERIOR → PU_ATUAL"]
        DATES["Trading Dates<br/>DD/MM/YYYY"]
    end
    
    TSV --> CONTRACTS
    TSV --> PRICES  
    TSV --> DATES
```

Sources: [data/misc/ajustes.tsv:1-708]()

### Market Configuration

Market-specific parameters are defined in a configuration file that maps instrument types, expiration codes, and trading parameters.

**File Format: `data/misc/config.txt`**

The configuration uses a three-column format with `ITEM`, `TIPO` (type), and `VALOR` (value):

| Configuration Type | Purpose | Examples |
|-------------------|---------|----------|
| `MULT` | Price multipliers by instrument | `DI1: 1`, `WIN: 0.2`, `DOL: 50` |
| `DI_VENC` | Month letter to month number mapping | `F: 1`, `G: 2`, `H: 3` |
| `LOTE` | Lot sizes by instrument | `DI1: 1`, `IND: 5`, `DOL: 5` |
| `IND_VENC` | Index expiration mappings | `G: 2`, `J: 4`, `M: 6` |

```mermaid
graph TD
    subgraph "Configuration Structure"
        CONFIG["config.txt"]
        
        MULT["Multipliers<br/>MULT type"]
        VENC["Expiration Mapping<br/>DI_VENC type"]
        LOTE["Lot Sizes<br/>LOTE type"]
        IND["Index Expiration<br/>IND_VENC type"]
    end
    
    CONFIG --> MULT
    CONFIG --> VENC
    CONFIG --> LOTE
    CONFIG --> IND
    
    subgraph "Usage in Code"
        DI_CALC["di_utilities.py<br/>Contract Calculations"]
        MATCHING["BvmfFileMatching<br/>Order Processing"]
        PARSER["LineParser<br/>Data Parsing"]
    end
    
    MULT --> DI_CALC
    VENC --> DI_CALC
    LOTE --> MATCHING
    MULT --> PARSER
```

Sources: [data/misc/config.txt:1-30]()

## Data Processing Pipeline

The system transforms raw BVMF exchange files into processed data suitable for simulation through a multi-stage pipeline:

```mermaid
flowchart TD
    subgraph "Raw Data Input"
        BVMF_ZIP["OFER_CPA_BMF_*.zip<br/>OFER_VDA_BMF_*.zip<br/>Raw BVMF Files"]
        SETTLEMENT["ajustes.tsv<br/>Settlement Prices"]
        CONFIG_FILE["config.txt<br/>Market Configuration"]
    end
    
    subgraph "Preprocessing Stage"
        EXTRACT["extract_data()<br/>Decompress & Filter"]
        CLEAN["LimitOrderBook<br/>Data Cleaning"]
        PARSER_STAGE["LineParser<br/>Row Processing"]
    end
    
    subgraph "Processed Output"
        TEMP_DATA["data/temp/<br/>Temporary Files"]
        PROCESSED["data/preprocessed/<br/>Clean Order Books"]
        INSTRUMENT_FILES["Instrument-specific<br/>ZIP Files"]
    end
    
    subgraph "Simulation Runtime"
        FILE_MATCHING["BvmfFileMatching<br/>Order Matching Engine"]
        ENV_STATE["Environment State<br/>Order Books & Prices"]
    end
    
    BVMF_ZIP --> EXTRACT
    SETTLEMENT --> CLEAN
    CONFIG_FILE --> PARSER_STAGE
    
    EXTRACT --> PARSER_STAGE
    PARSER_STAGE --> CLEAN
    CLEAN --> TEMP_DATA
    TEMP_DATA --> PROCESSED
    PROCESSED --> INSTRUMENT_FILES
    
    INSTRUMENT_FILES --> FILE_MATCHING
    SETTLEMENT --> FILE_MATCHING
    CONFIG_FILE --> FILE_MATCHING
    FILE_MATCHING --> ENV_STATE
```

Sources: [market_gym/lob/matching.py](), [market_gym/lob/parser.py](), [market_gym/utils/di_utilities.py]()

## File Organization Structure

The data directory is organized to support the preprocessing pipeline and simulation runtime:

```mermaid
graph TD
    subgraph "Data Directory Structure"
        DATA_ROOT["data/"]
        
        MISC["misc/<br/>Configuration Files"]
        TEMP["temp/<br/>Temporary Processing"]
        PREPROCESSED["preprocessed/<br/>Ready for Simulation"]
        RAW["(raw BVMF files)"]
    end
    
    DATA_ROOT --> MISC
    DATA_ROOT --> TEMP  
    DATA_ROOT --> PREPROCESSED
    DATA_ROOT --> RAW
    
    subgraph "File Types"
        TSV_FILES["*.tsv<br/>Settlement Data"]
        CONFIG_FILES["config.txt<br/>Market Parameters"]
        ZIP_PROCESSED["*.zip<br/>Processed Order Books"]
        TEMP_FILES["Intermediate<br/>Processing Files"]
    end
    
    MISC --> TSV_FILES
    MISC --> CONFIG_FILES
    PREPROCESSED --> ZIP_PROCESSED
    TEMP --> TEMP_FILES
    
    subgraph "Code Access Patterns"
        DI_UTILS_ACCESS["di_utilities.py<br/>Reads config.txt & ajustes.tsv"]
        MATCHING_ACCESS["BvmfFileMatching<br/>Reads preprocessed ZIPs"]
        PREPROCESSING["Preprocessing Scripts<br/>Write to temp/ & preprocessed/"]
    end
    
    TSV_FILES --> DI_UTILS_ACCESS
    CONFIG_FILES --> DI_UTILS_ACCESS
    ZIP_PROCESSED --> MATCHING_ACCESS
    TEMP_FILES --> PREPROCESSING
```

Sources: [market_gym/utils/di_utilities.py](), [market_gym/lob/matching.py]()

## Configuration Parameters Reference

### Contract Code Mapping

The system uses letter codes to represent expiration months for futures contracts:

| Letter Code | Month Number | Month Name |
|-------------|--------------|------------|
| `F` | 1 | January |
| `G` | 2 | February |
| `H` | 3 | March |
| `J` | 4 | April |
| `K` | 5 | May |
| `M` | 6 | June |
| `N` | 7 | July |
| `Q` | 8 | August |
| `U` | 9 | September |
| `V` | 10 | October |
| `X` | 11 | November |
| `Z` | 12 | December |

### Instrument Multipliers

Price multipliers are applied to normalize different instrument types:

| Instrument | Multiplier | Purpose |
|------------|------------|---------|
| `DI1` | 1 | Interest rate futures (base unit) |
| `WIN` | 0.2 | Mini Ibovespa futures |
| `IND` | 1 | Full Ibovespa futures |
| `DOL` | 50 | USD futures |
| `WDO` | 10 | Mini USD futures |

### Lot Size Configuration

Trading lot sizes vary by instrument type:

| Instrument | Lot Size | Description |
|------------|----------|-------------|
| `DI1` | 1 | Single contract trading |
| `IND` | 5 | Index futures lot |
| `DOL` | 5 | USD futures lot |
| `WIN` | 1 | Mini contracts |
| `WDO` | 1 | Mini USD contracts |

Sources: [data/misc/config.txt:1-30]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.md](LICENSE.md)
- [NOTES.md](NOTES.md)
- [contributors.txt](contributors.txt)
- [requirements.txt](requirements.txt)

</details>



This document covers the development environment setup, dependency management, and deployment considerations for the rl_trading reinforcement learning trading system. It includes specific guidance for Domino Data Lab integration, which is used for parallelized execution of trading simulations.

For information about running simulations, see [Running Simulations](#2.1). For details about the core framework architecture, see [market_gym Package](#3).

## Development Environment Setup

The rl_trading system is designed as a Python package with minimal external dependencies and specific integration points for cloud-based execution platforms.

### Dependencies

The system has a minimal dependency footprint, requiring only essential packages for data structure operations:

| Package | Version | Purpose |
|---------|---------|---------|
| bintrees | 2.0.2 | Binary tree data structures for order book management |

The lightweight dependency structure allows for easy deployment across different environments and reduces potential version conflicts.

**Sources:** [requirements.txt:1]()

### Directory Structure and File Management

The development environment includes specific file management patterns designed for both local development and cloud deployment:

```mermaid
graph TB
    subgraph "Local Development"
        SRC["Source Code"]
        DATA["data/"]
        TEMP["data/temp/"]
        PREPROC["data/preprocessed/"]
    end
    
    subgraph "Version Control (.gitignore)"
        IGNORED["Ignored Files"]
        PYCACHE["__pycache__/"]
        BIGDATA["*.big-data"]
        DATAFILES["datafiles/"]
    end
    
    subgraph "Domino Integration"
        DOMINOBLOBS[".domino/blobs/"]
        DOMINOREPO[".domino/repo/"]
        RESULTS["results/"]
        STATS["dominostats.json"]
    end
    
    SRC --> IGNORED
    DATA --> IGNORED
    TEMP --> PREPROC
    DOMINOBLOBS --> IGNORED
    DOMINOREPO --> IGNORED
    RESULTS --> IGNORED
    
    classDef ignored fill:#ffcccc,stroke:#ff0000
    classDef domino fill:#ccffcc,stroke:#00ff00
    classDef local fill:#ccccff,stroke:#0000ff
    
    class IGNORED,PYCACHE,BIGDATA,DATAFILES,DOMINOBLOBS,DOMINOREPO,RESULTS,STATS ignored
    class SRC,DATA,TEMP,PREPROC local
```

**Directory Management Patterns:**

- **Source Code**: Core Python packages (`market_sim`, `market_gym`) are tracked in version control
- **Data Directories**: Large data files are excluded from version control but preserved locally
- **Domino Integration**: Cloud platform files are automatically ignored to prevent sync conflicts

**Sources:** [.gitignore:1-120]()

## Domino Data Lab Integration

The system is specifically designed for deployment on Domino Data Lab, a cloud-based data science platform that enables parallelized execution of trading simulations.

### File Synchronization Workflow

```mermaid
sequenceDiagram
    participant DEV as "Local Development"
    participant GIT as "Git Repository"
    participant DOMINO as "Domino Data Lab"
    participant EXEC as "Execution Environment"
    
    DEV->>GIT: "Commit source code changes"
    GIT->>DOMINO: "Sync repository"
    DOMINO->>DOMINO: "Create execution snapshot"
    DOMINO->>EXEC: "Launch parallel simulations"
    EXEC->>DOMINO: "Generate results"
    DOMINO->>DEV: "Sync results (with -theirs suffix)"
    
    Note over DOMINO,DEV: "Conflicting files get '-theirs.' suffix"
    DEV->>DEV: "Clean up sync artifacts"
```

**Sync Artifact Management:**

When Domino syncs execution results back to the local environment, conflicting files receive a `-theirs.` suffix. The recommended cleanup procedure is:

```bash
find . -name "*-theirs.*" -type f -delete
```

This command removes all Domino-generated file conflicts, preserving the local development state.

**Sources:** [NOTES.md:1-7]()

### Domino Configuration Patterns

The `.gitignore` configuration includes specific patterns for Domino integration:

| Pattern | Purpose |
|---------|---------|
| `.domino/blobs/` | Binary data storage |
| `.domino/repo/` | Repository snapshots |
| `.dominoignore` | Domino-specific ignore rules |
| `.dominoresults` | Execution results metadata |
| `dominostats.json` | Performance statistics |
| `results/` | Simulation output directory |

**Sources:** [.gitignore:18-30]()

## Development Workflow

### Local Development Setup

```mermaid
graph LR
    subgraph "Development Environment"
        CLONE["git clone repository"]
        DEPS["pip install -r requirements.txt"]
        DATA_PREP["Prepare market data"]
        CONFIG["Configure simulation parameters"]
    end
    
    subgraph "Testing"
        LOCAL_TEST["python -m market_sim.agent"]
        VALIDATE["Validate results"]
        DEBUG["Debug issues"]
    end
    
    subgraph "Cloud Deployment"
        COMMIT["git commit changes"]
        SYNC["Sync to Domino"]
        PARALLEL["Launch parallel runs"]
        RESULTS["Collect results"]
    end
    
    CLONE --> DEPS
    DEPS --> DATA_PREP
    DATA_PREP --> CONFIG
    CONFIG --> LOCAL_TEST
    LOCAL_TEST --> VALIDATE
    VALIDATE --> DEBUG
    DEBUG --> LOCAL_TEST
    VALIDATE --> COMMIT
    COMMIT --> SYNC
    SYNC --> PARALLEL
    PARALLEL --> RESULTS
```

**Development Steps:**

1. **Environment Setup**: Clone repository and install minimal dependencies
2. **Data Preparation**: Use preprocessing scripts to prepare market data files
3. **Local Testing**: Run simulations locally using `market_sim.agent` entry point
4. **Cloud Deployment**: Commit changes and sync to Domino for parallel execution

**Sources:** [requirements.txt:1](), [NOTES.md:1-7]()

### File Management Best Practices

```mermaid
graph TD
    subgraph "Tracked Files"
        SOURCE["Python source code"]
        CONFIG["Configuration files"]
        DOCS["Documentation"]
        TESTS["Test scripts"]
    end
    
    subgraph "Ignored Files"
        COMPILED["Compiled Python (__pycache__)"]
        DATA_BIG["Large data files (*.big-data)"]
        DOMINO_FILES["Domino artifacts"]
        BUILD["Build artifacts"]
        LOGS["Log files (*.log)"]
    end
    
    SOURCE --> COMPILED
    CONFIG --> BUILD
    DATA_BIG --> DOMINO_FILES
    DOCS --> BUILD
    
    classDef tracked fill:#ccffcc
    classDef ignored fill:#ffcccc
    
    class SOURCE,CONFIG,DOCS,TESTS tracked
    class COMPILED,DATA_BIG,DOMINO_FILES,BUILD,LOGS ignored
```

The version control strategy separates source code (tracked) from generated artifacts and large data files (ignored), enabling efficient development while supporting cloud-based data processing.

**Sources:** [.gitignore:1-120]()

## Deployment Considerations

### Platform Requirements

The system is designed for deployment across multiple environments:

- **Local Development**: Standard Python environment with minimal dependencies
- **Domino Data Lab**: Cloud-based parallel execution platform
- **Production**: Configurable for various cloud or on-premises deployments

### Scalability Architecture

```mermaid
graph TB
    subgraph "Single Instance Execution"
        SINGLE_SIM["market_sim.agent"]
        SINGLE_ENV["YieldCrvEnv/StcknOptEnv"]
        SINGLE_AGENT["QLearningAgent"]
    end
    
    subgraph "Parallel Execution (Domino)"
        PARALLEL_SIM1["Simulation Instance 1"]
        PARALLEL_SIM2["Simulation Instance 2"]
        PARALLEL_SIMN["Simulation Instance N"]
        AGGREGATOR["Results Aggregation"]
    end
    
    subgraph "Data Management"
        SHARED_DATA["Shared Market Data"]
        INDIVIDUAL_RESULTS["Individual Results"]
        COMBINED_ANALYSIS["Combined Analysis"]
    end
    
    SINGLE_SIM --> PARALLEL_SIM1
    SINGLE_SIM --> PARALLEL_SIM2
    SINGLE_SIM --> PARALLEL_SIMN
    
    SHARED_DATA --> PARALLEL_SIM1
    SHARED_DATA --> PARALLEL_SIM2
    SHARED_DATA --> PARALLEL_SIMN
    
    PARALLEL_SIM1 --> AGGREGATOR
    PARALLEL_SIM2 --> AGGREGATOR
    PARALLEL_SIMN --> AGGREGATOR
    
    AGGREGATOR --> INDIVIDUAL_RESULTS
    INDIVIDUAL_RESULTS --> COMBINED_ANALYSIS
```

The architecture supports horizontal scaling through independent simulation instances that share common market data but generate separate result sets for statistical analysis.

**Sources:** [NOTES.md:4]()

### Licensing

The project is released under the Apache License 2.0, allowing for both commercial and non-commercial use with attribution requirements.

| License Component | Requirement |
|-------------------|-------------|
| Usage | Permitted for any purpose |
| Modification | Permitted with change documentation |
| Distribution | Must include license and copyright notice |
| Attribution | Copyright © 2017 Uirá Caiado de Castro |

**Sources:** [LICENSE.md:1-202](), [contributors.txt:1-2]()

## Troubleshooting

### Common Domino Issues

**File Sync Conflicts**: When Domino creates snapshots and syncs results, duplicate files with `-theirs.` suffix may appear. Use the cleanup command provided in the development notes.

**Large File Management**: The `.gitignore` configuration excludes large data files to prevent repository bloat. Ensure data files are properly staged in designated directories.

**Dependency Isolation**: The minimal dependency structure reduces conflicts, but ensure `bintrees==2.0.2` is available in the execution environment.

**Sources:** [NOTES.md:1-7](), [.gitignore:18-30](), [requirements.txt:1]()