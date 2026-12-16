<!-- source: DeepWiki mcp.deepwiki.com · repo frenkowski/SCIMAI-Gym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)
- [README.md](README.md)

</details>



## Purpose and Scope

SCIMAI-Gym is a research platform for supply chain optimization that combines deep reinforcement learning (DRL) with traditional operations research methods. The system provides a comprehensive environment for comparing modern DRL algorithms against established baseline approaches in two-echelon supply chain management scenarios.

This document covers the overall system architecture, core components, and research methodology. For detailed information about specific optimization methods, see [Optimization Methods](#3). For implementation details and usage instructions, see [Developer Guide](#5).

## System Architecture

SCIMAI-Gym implements a modular architecture centered around a configurable supply chain simulation environment with multiple optimization approaches:

```mermaid
graph TB
    subgraph "Core Environment"
        SCE["SupplyChainEnvironment"]
        State["State"]
        Action["Action"]
        SC["SupplyChain (Gym Wrapper)"]
    end
    
    subgraph "Traditional Methods"
        Oracle["Oracle Policy"]
        SQPolicy["SQPolicy (s,Q-policy)"]
        AxOpt["Ax Bayesian Optimization"]
    end
    
    subgraph "Deep RL Methods"
        A3C["A3C Algorithm"]
        PPO["PPO Algorithm"] 
        VPG["VPG Algorithm"]
        RayTune["Ray Tune Integration"]
    end
    
    subgraph "Research Interface"
        ECML["ECML-PKDD_SCIMAI-Gym.ipynb"]
        IJPE["IJPE_SCIMAI-Gym.ipynb"]
    end
    
    subgraph "Analysis & Results"
        Viz["Visualization Methods"]
        Metrics["Performance Metrics"]
        Archive["Result Archives"]
    end
    
    SCE --> State
    SCE --> Action
    SCE --> SC
    
    SC --> A3C
    SC --> PPO
    SC --> VPG
    
    SQPolicy --> AxOpt
    A3C --> RayTune
    PPO --> RayTune
    VPG --> RayTune
    
    ECML --> SCE
    ECML --> Oracle
    ECML --> SQPolicy
    ECML --> A3C
    ECML --> PPO
    ECML --> VPG
    
    IJPE --> SCE
    IJPE --> Oracle
    IJPE --> SQPolicy
    
    Oracle --> Viz
    AxOpt --> Viz
    RayTune --> Viz
    
    Viz --> Metrics
    Metrics --> Archive
```

Sources: [README.md:66-197](), [ECML-PKDD_SCIMAI-Gym.ipynb:467-1067](), [IJPE_SCIMAI-Gym.ipynb:551-1411]()

## Core Components

### Supply Chain Environment

The `SupplyChainEnvironment` class implements a divergent two-echelon supply chain simulation with configurable parameters:

```mermaid
graph LR
    Factory["Factory<br/>SupplyChainEnvironment.factory_stocks"]
    WH1["Warehouse 1<br/>distr_warehouses_stocks[0]"]
    WH2["Warehouse 2<br/>distr_warehouses_stocks[1]"]
    WHN["Warehouse N<br/>distr_warehouses_stocks[N-1]"]
    
    Factory -->|"shipped_stocks"| WH1
    Factory -->|"shipped_stocks"| WH2 
    Factory -->|"shipped_stocks"| WHN
    
    WH1 -->|"demands"| Customer1["Customers"]
    WH2 -->|"demands"| Customer2["Customers"]
    WHN -->|"demands"| CustomerN["Customers"]
```

Key environment parameters include:
- `product_types_num`: Number of product types
- `distr_warehouses_num`: Number of distribution warehouses  
- `T`: Episode length (time steps)
- `storage_capacities`: Capacity constraints for each location
- `storage_costs`, `transportation_costs`, `penalty_costs`: Cost structure
- `d_max`, `d_var`: Demand generation parameters

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:627-898](), [IJPE_SCIMAI-Gym.ipynb:735-1221]()

### State and Action Spaces

The system uses structured state and action representations:

```mermaid
graph TB
    subgraph "State Class"
        FS["factory_stocks<br/>np.array[product_types_num]"]
        DWS["distr_warehouses_stocks<br/>np.array[warehouses, products]"]
        DH["demand_history<br/>collections.deque"]
        LT["lead_times<br/>collections.deque"]
        T["t (time step)<br/>int"]
    end
    
    subgraph "Action Class"
        PL["production_level<br/>np.array[product_types_num]"]
        SS["shipped_stocks<br/>np.array[warehouses, products]"]
    end
    
    State --> Action
```

The `State.to_array()` method flattens all state components into a single observation vector for RL algorithms, while the `Action` class structures production and shipping decisions.

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:496-601](), [IJPE_SCIMAI-Gym.ipynb:583-716]()

## Research Methodology

### Optimization Approaches

SCIMAI-Gym implements three categories of optimization methods:

1. **Oracle Policy**: Perfect information baseline that knows future demands
2. **Traditional Methods**: `SQPolicy` with Ax Bayesian optimization  
3. **Deep Reinforcement Learning**: A3C, PPO, VPG with Ray Tune hyperparameter optimization

```mermaid
flowchart TD
    Env["SupplyChainEnvironment"]
    
    Oracle["simulate_oracle()"]
    SQ["SQPolicy.select_action()"]
    AxOpt["optimize_Ax()"]
    
    A3C["a3c.A3CTrainer"]
    PPO["ppo.PPOTrainer"] 
    VPG["pg.PGTrainer"]
    RayOpt["tune.run()"]
    
    Env --> Oracle
    Env --> SQ
    SQ --> AxOpt
    
    Env --> A3C
    Env --> PPO
    Env --> VPG
    A3C --> RayOpt
    PPO --> RayOpt
    VPG --> RayOpt
    
    Oracle --> Results["Performance Analysis"]
    AxOpt --> Results
    RayOpt --> Results
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:1366-1540](), [ECML-PKDD_SCIMAI-Gym.ipynb:2117-2483](), [README.md:115-197]()

### Performance Evaluation

The system provides comprehensive evaluation through:

- `simulate_oracle()`: Theoretical upper bound calculation
- `simulate()`: Episode-based policy evaluation  
- `calculate_cum_profit()`: Cumulative profit metrics
- `visualize_transitions()`: Detailed state/action trajectory analysis
- `visualize_cum_profit()`: Statistical performance comparison

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:1989-2057](), [IJPE_SCIMAI-Gym.ipynb:2054-2154]()

## Implementation Variants

The codebase contains two primary notebook implementations targeting different research venues:

| Implementation | Target Venue | Key Features |
|---|---|---|
| `ECML-PKDD_SCIMAI-Gym.ipynb` | ECML-PKDD 2023 | Simplified environment, focus on DRL comparison |
| `IJPE_SCIMAI-Gym.ipynb` | IJPE 2024 | Extended environment with lead times, OR-Tools integration |

The IJPE version includes additional features:
- `lead_times_len`: Transportation delays
- OR-Tools MIP solver integration
- Gurobi optimization support
- Enhanced demand generation models (`probabilistic`, `negbinomial`, `stochastic`)

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:14-18](), [IJPE_SCIMAI-Gym.ipynb:16-20](), [IJPE_SCIMAI-Gym.ipynb:754-856]()

## Research Impact

SCIMAI-Gym has produced peer-reviewed research validating DRL approaches for supply chain optimization:

- **IJPE 2024**: "Combining deep reinforcement learning and multi-stage stochastic programming to address the supply chain inventory management problem"
- **ECML-PKDD 2023**: "Comparing Deep Reinforcement Learning Algorithms in Two-Echelon Supply Chains"

The platform enables reproducible research through systematic result archiving and comprehensive baseline comparisons across multiple supply chain configurations (1P1W, 1P3W, 2P2W scenarios).

Sources: [README.md:19-46](), [Paper_Results/ directories structure referenced in README.md:176-186]()

---

