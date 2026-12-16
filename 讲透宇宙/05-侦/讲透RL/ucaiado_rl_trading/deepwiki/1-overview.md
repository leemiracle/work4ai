<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · page 1 Overview · fetched 2026-12-07 -->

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

