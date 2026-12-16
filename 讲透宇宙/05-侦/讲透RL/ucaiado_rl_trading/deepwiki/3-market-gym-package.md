<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · page 3 market_gym Package · fetched 2026-12-07 -->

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

