<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · page 2 market_sim Package · fetched 2026-12-07 -->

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

