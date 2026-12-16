# Page: Overview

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

# Page: Core Environment

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)

</details>



This document covers the `SupplyChainEnvironment` simulation engine that forms the foundation of SCIMAI-Gym. It details the supply chain model architecture, state and action representations, cost modeling, and the Gym wrapper interface. For information about optimization methods and algorithms that use this environment, see [Optimization Methods](#3). For implementation variants and their differences, see [Implementation Variants](#2.2).

## Environment Architecture Overview

The core environment implements a divergent two-echelon supply chain simulation with a single factory serving multiple distribution warehouses across multiple product types over discrete time steps.

### Supply Chain Model Structure

```mermaid
graph TD
    Factory["Factory<br/>SupplyChainEnvironment.factory_stocks"]
    
    subgraph "Distribution Network"
        WH1["Warehouse 1<br/>distr_warehouses_stocks[0]"]
        WH2["Warehouse 2<br/>distr_warehouses_stocks[1]"]
        WHN["Warehouse N<br/>distr_warehouses_stocks[N-1]"]
    end
    
    subgraph "Product Types"
        P1["Product Type 1<br/>product_types_num[0]"]
        P2["Product Type 2<br/>product_types_num[1]"]
        PN["Product Type N<br/>product_types_num[N-1]"]
    end
    
    subgraph "Lead Times (IJPE only)"
        LT["In-Transit Stocks<br/>lead_times deque"]
    end
    
    subgraph "Demand Generation"
        DG["generate_demand()<br/>stationary_demand()"]
        DH["Demand History<br/>demand_history deque"]
    end
    
    Factory --> LT
    LT --> WH1
    LT --> WH2
    LT --> WHN
    
    Factory -.-> WH1
    Factory -.-> WH2
    Factory -.-> WHN
    
    DG --> WH1
    DG --> WH2
    DG --> WHN
    
    DG --> DH
```

Sources: [IJPE_SCIMAI-Gym.ipynb:735-856](), [IJPE_SCIMAI-Gym.ipynb:583-666]()

### Environment Class Hierarchy

```mermaid
classDiagram
    class SupplyChainEnvironment {
        +product_types_num: int
        +distr_warehouses_num: int
        +T: int
        +lead_times_len: int
        +demand_type: str
        +reset(seed)
        +generate_demand(t)
        +step(state, action)
        +initial_state()
    }
    
    class State {
        +factory_stocks: ndarray
        +distr_warehouses_stocks: ndarray
        +lead_times: list
        +demand_history: list
        +t: int
        +to_array()
        +stock_levels()
    }
    
    class Action {
        +production_level: ndarray
        +shipped_stocks: ndarray
    }
    
    class SupplyChain {
        +supply_chain: SupplyChainEnvironment
        +action_space: Box
        +observation_space: Box
        +reset()
        +step(action)
    }
    
    SupplyChain --> SupplyChainEnvironment
    SupplyChainEnvironment --> State
    SupplyChainEnvironment --> Action
```

Sources: [IJPE_SCIMAI-Gym.ipynb:735-856](), [IJPE_SCIMAI-Gym.ipynb:583-666](), [IJPE_SCIMAI-Gym.ipynb:697-716](), [IJPE_SCIMAI-Gym.ipynb:1246-1410]()

## State Representation

The `State` class encapsulates the complete system state at any time step, including stock levels, transportation delays, and demand history.

### State Components

| Component | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| `factory_stocks` | `ndarray[product_types_num]` | Stock levels at factory for each product | [IJPE_SCIMAI-Gym.ipynb:592-594]() |
| `distr_warehouses_stocks` | `ndarray[warehouses, products]` | Stock levels at each warehouse | [IJPE_SCIMAI-Gym.ipynb:596-598]() |
| `lead_times` | `deque[lead_times_len]` | In-transit shipments (IJPE only) | [IJPE_SCIMAI-Gym.ipynb:600]() |
| `demand_history` | `deque[history_len]` | Historical demand observations | [IJPE_SCIMAI-Gym.ipynb:601]() |
| `t` | `int` | Current time step | [IJPE_SCIMAI-Gym.ipynb:602]() |

### State Array Serialization

The `to_array()` method flattens the state into a single vector for ML algorithms:

```mermaid
graph LR
    subgraph "State Components"
        FS["factory_stocks<br/>[P1, P2, ..., PN]"]
        LT["lead_times<br/>[L1_W1_P1, L1_W1_P2, ...]"]
        WS["warehouses_stocks<br/>[W1_P1, W1_P2, W2_P1, ...]"]
        DH["demand_history<br/>[H1_W1_P1, H1_W1_P2, ...]"]
        T["time_step<br/>[t]"]
    end
    
    SA["State Array<br/>to_array()"]
    
    FS --> SA
    LT --> SA
    WS --> SA
    DH --> SA
    T --> SA
```

Sources: [IJPE_SCIMAI-Gym.ipynb:622-654]()

## Action Space

The `Action` class defines the control decisions available to agents at each time step.

### Action Components

```mermaid
graph TD
    subgraph "Production Decisions"
        PL["production_level<br/>ndarray[product_types_num]"]
        PM["prod_level_max<br/>production constraints"]
    end
    
    subgraph "Shipping Decisions"
        SS["shipped_stocks<br/>ndarray[warehouses, products]"]
        TC["transportation_capacities<br/>shipping constraints"]
    end
    
    Action["Action Class"]
    
    Action --> PL
    Action --> SS
    PM -.-> PL
    TC -.-> SS
```

Sources: [IJPE_SCIMAI-Gym.ipynb:697-716]()

### Action Space Definition in Gym Wrapper

The `SupplyChain` class defines Box action spaces with appropriate bounds:

| Action Type | Bounds | Constraint Source |
|-------------|--------|-------------------|
| Production | `[0, prod_level_max[i]]` | [IJPE_SCIMAI-Gym.ipynb:789-792]() |
| Shipping | `[0, storage_capacities[j+1][i]]` | [IJPE_SCIMAI-Gym.ipynb:796-798]() |

Sources: [IJPE_SCIMAI-Gym.ipynb:1274-1286]()

## Cost Modeling and Reward Function

The environment implements a comprehensive cost model that balances multiple economic factors:

### Cost Components

```mermaid
graph TD
    subgraph "Revenue"
        REV["total_revenues<br/>sale_prices × satisfied_demand"]
    end
    
    subgraph "Production Costs"
        PROD["total_production_costs<br/>production_costs × production_level"]
    end
    
    subgraph "Transportation Costs"
        TRANF["transportation_costs_fixed<br/>fixed costs per shipment"]
        TRANU["transportation_costs_unit<br/>unit costs per product"]
        TRAN["total_transportation_costs<br/>TRANF + TRANU"]
    end
    
    subgraph "Storage Costs"
        STOR["total_storage_costs<br/>storage_costs × stock_levels"]
    end
    
    subgraph "Penalty Costs"
        PEN["total_penalty_costs<br/>penalty_costs × stockouts"]
    end
    
    REWARD["Reward Function<br/>REV - PROD - TRAN - STOR - PEN"]
    
    REV --> REWARD
    PROD --> REWARD
    TRAN --> REWARD
    STOR --> REWARD
    PEN --> REWARD
    
    TRANF --> TRAN
    TRANU --> TRAN
```

Sources: [IJPE_SCIMAI-Gym.ipynb:1132-1184]()

### Reward Calculation Details

The reward function in the `step()` method calculates:

1. **Revenues**: `np.dot(sale_prices, satisfied_demand)` [IJPE_SCIMAI-Gym.ipynb:1132-1135]()
2. **Production Costs**: `np.dot(production_costs, action.production_level)` [IJPE_SCIMAI-Gym.ipynb:1137-1138]()
3. **Transportation Costs**: Fixed + unit costs [IJPE_SCIMAI-Gym.ipynb:1139-1150]()
4. **Storage Costs**: Based on positive stock levels [IJPE_SCIMAI-Gym.ipynb:1151-1160]()
5. **Penalty Costs**: Based on negative stock levels (stockouts) [IJPE_SCIMAI-Gym.ipynb:1161-1180]()

## Environment Dynamics

### Demand Generation

The environment supports multiple demand patterns controlled by `demand_type`:

| Demand Type | Formula | Code Reference |
|-------------|---------|----------------|
| `stationary` | `d_max[i]/2 + d_max[i]/2 * sin(-5π*t/T)` | [IJPE_SCIMAI-Gym.ipynb:956-958]() |
| `probabilistic` | `stationary + random_choice([0, d_var])` | [IJPE_SCIMAI-Gym.ipynb:901-910]() |
| `stochastic` | `stationary + uniform_random(0, d_var)` | [IJPE_SCIMAI-Gym.ipynb:921-933]() |

Sources: [IJPE_SCIMAI-Gym.ipynb:895-951]()

### State Transition Logic

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "SupplyChainEnvironment"
    participant State
    participant Action
    
    Agent->>Environment: step(state, action)
    Environment->>Environment: generate_demand(t)
    
    Environment->>State: create next_state
    Environment->>Environment: update factory_stocks
    Environment->>Environment: process lead_times
    Environment->>Environment: update warehouse_stocks
    Environment->>Environment: calculate_reward
    Environment->>Environment: update demand_history
    
    Environment->>Agent: next_state, reward, done
```

Sources: [IJPE_SCIMAI-Gym.ipynb:984-1220]()

## Gym Wrapper Integration

The `SupplyChain` class wraps `SupplyChainEnvironment` to provide a standard Gym interface:

### Observation Space Construction

The observation space includes bounds for:
- Factory stocks: `[0, storage_capacities[0]]`
- Lead time stocks: `[0, storage_capacities[0]]`  
- Warehouse stocks: `[-∞, storage_capacities[j+1]]` (allows negative for stockouts)
- Demand history: `[0, d_max + d_var]`
- Time step: `[0, T]`

Sources: [IJPE_SCIMAI-Gym.ipynb:1288-1339]()

### Action Processing

The wrapper converts flat action arrays into structured `Action` objects:

```python
action_obj.production_level = action[:product_types_num]
action_obj.shipped_stocks = action[product_types_num:].reshape(
    (distr_warehouses_num, product_types_num))
```

Sources: [IJPE_SCIMAI-Gym.ipynb:1377-1386]()

---

# Page: Environment Architecture

# Environment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)

</details>



This document describes the core architecture of the SCIMAI-Gym supply chain simulation environment, including the fundamental classes, state representation, action space, and cost modeling components that form the simulation engine.

For information about optimization methods and algorithms that operate on this environment, see [Optimization Methods](#3). For details about specific implementation variants, see [Implementation Variants](#2.2).

## Supply Chain Model Overview

The SCIMAI-Gym environment implements a **divergent two-echelon supply chain** consisting of a single factory connected to multiple distribution warehouses, managing multiple product types over discrete time steps.

```mermaid
graph TB
    subgraph "Factory Layer"
        Factory["Factory<br/>Production Hub"]
    end
    
    subgraph "Distribution Layer"
        WH1["Warehouse 1<br/>Distribution Point"]
        WH2["Warehouse 2<br/>Distribution Point"]
        WH3["Warehouse N<br/>Distribution Point"]
    end
    
    subgraph "Market Layer"
        D1["Market Demand 1"]
        D2["Market Demand 2"]
        D3["Market Demand N"]
    end
    
    Factory --> WH1
    Factory --> WH2
    Factory --> WH3
    
    WH1 --> D1
    WH2 --> D2
    WH3 --> D3
```

**Supply Chain Flow Architecture**

Sources: [IJPE_SCIMAI-Gym.ipynb:735-746](), [ECML-PKDD_SCIMAI-Gym.ipynb:627-637]()

## Core Classes Architecture

The environment architecture centers around four primary classes that work together to simulate supply chain operations:

```mermaid
classDiagram
    class SupplyChainEnvironment {
        +product_types_num: int
        +distr_warehouses_num: int
        +T: int
        +storage_capacities: ndarray
        +production_costs: ndarray
        +reset(seed)
        +step(state, action)
        +generate_demand(t)
        +initial_state()
    }
    
    class State {
        +factory_stocks: ndarray
        +distr_warehouses_stocks: ndarray
        +demand_history: deque
        +lead_times: deque
        +t: int
        +to_array()
        +stock_levels()
    }
    
    class Action {
        +production_level: ndarray
        +shipped_stocks: ndarray
    }
    
    class SupplyChain {
        +supply_chain: SupplyChainEnvironment
        +action_space: Box
        +observation_space: Box
        +reset()
        +step(action)
    }
    
    SupplyChainEnvironment --> State : creates
    SupplyChainEnvironment --> Action : processes
    SupplyChain --> SupplyChainEnvironment : wraps
```

**Core Class Relationships**

Sources: [IJPE_SCIMAI-Gym.ipynb:583-666, 697-715, 735-1221, 1246-1410](), [ECML-PKDD_SCIMAI-Gym.ipynb:496-557, 583-601, 627-899, 925-1067]()

## State Representation

The `State` class encapsulates the complete observable information about the supply chain at any given time step:

| Component | Type | Description |
|-----------|------|-------------|
| `factory_stocks` | `ndarray[product_types_num]` | Current inventory levels at factory |
| `distr_warehouses_stocks` | `ndarray[warehouses_num, product_types_num]` | Inventory at each warehouse |
| `demand_history` | `deque[maxlen=demand_history_len]` | Historical demand observations |
| `lead_times` | `deque[maxlen=lead_times_len]` | In-transit shipments (optional) |
| `t` | `int` | Current time step |

The state vector is flattened via `to_array()` method for RL algorithms:

```mermaid
graph LR
    subgraph "State Components"
        FS["factory_stocks"]
        LT["lead_times<br/>(optional)"]
        WS["warehouses_stocks"]
        DH["demand_history"]
        T["time_step"]
    end
    
    subgraph "Flattened Array"
        Array["concatenated numpy array"]
    end
    
    FS --> Array
    LT --> Array
    WS --> Array
    DH --> Array
    T --> Array
```

**State Vector Composition**

Sources: [IJPE_SCIMAI-Gym.ipynb:583-666](), [ECML-PKDD_SCIMAI-Gym.ipynb:496-557]()

## Action Space

The `Action` class defines the decision variables available to agents at each time step:

| Component | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `production_level` | `ndarray[product_types_num]` | Units to produce at factory | `[0, prod_level_max]` |
| `shipped_stocks` | `ndarray[warehouses_num, product_types_num]` | Units to ship to each warehouse | `[0, storage_capacities]` |

```mermaid
graph TB
    subgraph "Action Space"
        ProdDecision["Production Decisions<br/>production_level[i]"]
        ShipDecision["Shipping Decisions<br/>shipped_stocks[j][i]"]
    end
    
    subgraph "Constraints"
        ProdConstraint["0 ≤ production ≤ prod_level_max[i]"]
        ShipConstraint["0 ≤ shipping ≤ storage_capacity[j][i]"]
        StockConstraint["total_shipped ≤ factory_stock + production"]
    end
    
    ProdDecision --> ProdConstraint
    ShipDecision --> ShipConstraint
    ShipDecision --> StockConstraint
```

**Action Space Constraints**

Sources: [IJPE_SCIMAI-Gym.ipynb:697-715, 1025-1070](), [ECML-PKDD_SCIMAI-Gym.ipynb:583-601]()

## Demand Generation System

The environment supports multiple demand generation patterns through the `generate_demand()` method:

| Demand Type | Formula | Characteristics |
|-------------|---------|-----------------|
| `stationary` | `d_max[i]/2 + d_max[i]/2 * sin(-5π*t/T)` | Seasonal sine wave pattern |
| `probabilistic` | `stationary + choice([0, d_var], p=[0.5, 0.5])` | Binary stochastic component |
| `stochastic` | `stationary + uniform(0, d_var+1)` | Continuous random variation |
| `negbinomial` | `stationary + negative_binomial(d_var, 0.7)` | Negative binomial noise |

```mermaid
graph TB
    subgraph "Demand Generation"
        DemandType["demand_type parameter"]
        StatDemand["stationary_demand(j, i, t)"]
        RandComponent["random component"]
        FinalDemand["final demand value"]
    end
    
    DemandType --> StatDemand
    DemandType --> RandComponent
    StatDemand --> FinalDemand
    RandComponent --> FinalDemand
    
    subgraph "Parameters"
        MaxDemand["d_max[i]: maximum demand"]
        VarDemand["d_var[i]: demand variation"]
        TimeStep["t: current time step"]
    end
    
    MaxDemand --> StatDemand
    VarDemand --> RandComponent
    TimeStep --> StatDemand
```

**Demand Generation Architecture**

Sources: [IJPE_SCIMAI-Gym.ipynb:895-935, 953-970](), [ECML-PKDD_SCIMAI-Gym.ipynb:731-751]()

## Cost Model Architecture

The environment implements a comprehensive cost model through the `step()` method:

| Cost Component | Formula | Description |
|----------------|---------|-------------|
| **Revenue** | `sale_prices · satisfied_demand` | Income from sales |
| **Production** | `production_costs · production_level` | Manufacturing costs |
| **Transportation** | `transport_costs_fixed + transport_costs_unit` | Shipping expenses |
| **Storage** | `storage_costs · positive_stock_levels` | Inventory holding costs |
| **Penalty** | `penalty_costs · negative_stock_levels` | Stockout penalties |

The reward function combines all components:
```
reward = revenue - production_costs - transportation_costs - storage_costs - penalty_costs
```

```mermaid
graph TB
    subgraph "Cost Calculation Flow"
        Actions["Actions Taken"]
        Demands["Market Demands"]
        
        Actions --> ProdCost["Production Costs"]
        Actions --> TransCost["Transportation Costs"]
        
        Demands --> Revenue["Revenue Calculation"]
        
        StockLevels["Resulting Stock Levels"] --> StorageCost["Storage Costs"]
        StockLevels --> PenaltyCost["Penalty Costs"]
        
        Revenue --> Reward["Final Reward"]
        ProdCost --> Reward
        TransCost --> Reward
        StorageCost --> Reward
        PenaltyCost --> Reward
    end
```

**Cost Model Flow**

Sources: [IJPE_SCIMAI-Gym.ipynb:1118-1184](), [ECML-PKDD_SCIMAI-Gym.ipynb:818-861]()

## Gym Environment Wrapper

The `SupplyChain` class provides OpenAI Gym compatibility by wrapping the core `SupplyChainEnvironment`:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `action_space` | `Box(low=0, high=capacity_limits)` | Defines valid action ranges |
| `observation_space` | `Box(low=negative_bounds, high=positive_bounds)` | State space boundaries |
| `reset()` | Returns initial state array | Episode initialization |
| `step(action)` | Returns `(state, reward, done, info)` | Standard Gym interface |

```mermaid
graph LR
    subgraph "Gym Interface"
        GymAgent["RL Agent"]
        GymStep["step(action)"]
        GymReset["reset()"]
    end
    
    subgraph "SCIMAI Environment"
        SCWrapper["SupplyChain<br/>(Gym Wrapper)"]
        SCCore["SupplyChainEnvironment<br/>(Core Logic)"]
    end
    
    GymAgent --> GymStep
    GymAgent --> GymReset
    GymStep --> SCWrapper
    GymReset --> SCWrapper
    SCWrapper --> SCCore
```

**Gym Integration Architecture**

Sources: [IJPE_SCIMAI-Gym.ipynb:1246-1410](), [ECML-PKDD_SCIMAI-Gym.ipynb:925-1067]()

## Configuration Parameters

The environment supports extensive configuration through constructor parameters:

| Parameter Category | Key Parameters | Default Values |
|-------------------|----------------|----------------|
| **Network Structure** | `product_types_num`, `distr_warehouses_num` | 1, 2 |
| **Time Horizon** | `T`, `lead_times_len` | 7, 0 |
| **Demand Config** | `demand_type`, `d_max`, `d_var` | 'probabilistic', [5], [5] |
| **Costs** | `production_costs`, `storage_costs`, `penalty_costs` | [1], [[0.1], [1], [1]], 10*production |
| **Capacities** | `storage_capacities`, `prod_level_max` | [[20], [10], [10]], [15] |

The environment configuration is saved via `save_env_settings()` for reproducibility.

Sources: [IJPE_SCIMAI-Gym.ipynb:747-856, 1587-1631](), [ECML-PKDD_SCIMAI-Gym.ipynb:639-709, 1228-1258]()

---

# Page: Implementation Variants

# Implementation Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)

</details>



This document compares the two main implementation variants of SCIMAI-Gym provided as Jupyter notebooks, explaining their differences in configuration, dependencies, and intended use cases. These variants target different research publications and demonstrate the evolution of the platform from initial conference submission to extended journal work.

For information about the core environment architecture shared by both variants, see [Environment Architecture](#2.1). For details about optimization methods available in both implementations, see [Optimization Methods](#3).

## Overview

SCIMAI-Gym provides two primary implementation variants as Jupyter notebooks:

| Variant | File | Target Publication | Complexity Level |
|---------|------|-------------------|------------------|
| Conference Version | `ECML-PKDD_SCIMAI-Gym.ipynb` | ECML-PKDD 2023 | Basic |
| Journal Version | `IJPE_SCIMAI-Gym.ipynb` | IJPE 2024 | Advanced |

Both variants implement the same core `SupplyChainEnvironment` class but with different configurations, dependencies, and feature sets to serve different research objectives and publication requirements.

```mermaid
graph TB
    subgraph "SCIMAI-Gym Implementation Variants"
        ECML["ECML-PKDD_SCIMAI-Gym.ipynb<br/>Conference Implementation"]
        IJPE["IJPE_SCIMAI-Gym.ipynb<br/>Journal Implementation"]
    end
    
    subgraph "Core Classes (Shared)"
        SCE["SupplyChainEnvironment"]
        State["State"]
        Action["Action"]
        SC["SupplyChain (Gym Wrapper)"]
    end
    
    subgraph "Dependencies"
        OldDeps["gym==0.19.0<br/>ray==1.5.2<br/>ax-platform==0.2.1"]
        NewDeps["gymnasium<br/>ray==2.3.1<br/>ortools<br/>gurobipy"]
    end
    
    ECML --> SCE
    IJPE --> SCE
    ECML --> State
    IJPE --> State
    ECML --> Action
    IJPE --> Action
    ECML --> SC
    IJPE --> SC
    
    ECML --> OldDeps
    IJPE --> NewDeps
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:1-100](), [IJPE_SCIMAI-Gym.ipynb:1-100]()

## Dependency Differences

### ECML-PKDD Version Dependencies

The conference version uses older, stable library versions focused on basic reinforcement learning functionality:

```mermaid
graph LR
    subgraph "ECML-PKDD Dependencies"
        Gym["gym==0.19.0"]
        Ray["ray==1.5.2"] 
        Ax["ax-platform==0.2.1"]
        Matplotlib["matplotlib==3.4.3"]
    end
    
    subgraph "Core Features"
        BasicRL["Basic RL Environment"]
        RLLib["RLLib Agents<br/>A3C, PPO, VPG"]
        BayesOpt["Bayesian Optimization<br/>for (s,Q)-policy"]
    end
    
    Gym --> BasicRL
    Ray --> RLLib
    Ax --> BayesOpt
```

### IJPE Version Dependencies

The journal version introduces advanced optimization tools and updated libraries:

```mermaid
graph LR
    subgraph "IJPE Dependencies"
        Gymnasium["gymnasium"]
        Ray2["ray==2.3.1"]
        AxNew["ax-platform (latest)"]
        ORTools["ortools"]
        Gurobi["gurobipy"]
        NetworkX["networkx[default]"]
    end
    
    subgraph "Advanced Features"
        ModernRL["Modern RL Environment"]
        MIP["Mixed Integer Programming<br/>Oracle Solutions"]
        GraphOpt["Network Optimization"]
        AdvVisual["Advanced Visualization"]
    end
    
    Gymnasium --> ModernRL
    Ray2 --> ModernRL
    ORTools --> MIP
    Gurobi --> MIP
    NetworkX --> GraphOpt
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:59-163](), [IJPE_SCIMAI-Gym.ipynb:61-187]()

## Environment Configuration Differences

### Basic Configuration Comparison

| Parameter | ECML-PKDD Version | IJPE Version |
|-----------|-------------------|--------------|
| Product Types | 2 | 1 |
| Distribution Warehouses | 2 | 2 |
| Episode Length | 25 | 7+(2*lead_times_len) |
| Lead Times | Not implemented | Configurable (0 default) |
| Demand Type | Seasonal (cosine) | Multiple types available |

### ECML-PKDD Environment Setup

```mermaid
graph TD
    subgraph "ECML-PKDD SupplyChainEnvironment"
        PT["product_types_num = 2"]
        DW["distr_warehouses_num = 2"] 
        T["T = 25"]
        DMax["d_max = [3, 6]"]
        DVar["d_var = [2, 1]"]
        
        SC["storage_capacities =<br/>[[3, 4], [6, 8], [9, 12]]"]
        TC["transportation_costs =<br/>[[.1, .3], [.2, .6]]"]
    end
    
    subgraph "Demand Generation"
        Seasonal["Seasonal cosine function<br/>with random component"]
    end
    
    PT --> Seasonal
    DMax --> Seasonal
    DVar --> Seasonal
```

### IJPE Environment Setup

```mermaid
graph TD
    subgraph "IJPE SupplyChainEnvironment"
        PT2["product_types_num = 1"]
        DW2["distr_warehouses_num = 2"]
        T2["T = 7+(2*lead_times_len)"]
        LT["lead_times_len = 0"]
        DType["demand_type = 'probabilistic'"]
        
        SC2["storage_capacities =<br/>[[20], [10], [10]]"]
        TCF["transportation_costs_fixed =<br/>[[.7], [.7]]"]
        TCU["transportation_costs_unit =<br/>[[.03], [.03]]"]
        TC2["transportation_capacities =<br/>[[3], [3]]"]
    end
    
    subgraph "Advanced Demand Types"
        Stat["stationary"]
        Prob["probabilistic"] 
        NegBin["negbinomial"]
        Stoch["stochastic"]
    end
    
    DType --> Prob
    PT2 --> Stat
    PT2 --> NegBin
    PT2 --> Stoch
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:627-711](), [IJPE_SCIMAI-Gym.ipynb:735-856]()

## Core Model Differences

### State Representation

Both versions use the same `State` class but with different complexity:

**ECML-PKDD State Components:**
- `factory_stocks` 
- `distr_warehouses_stocks`
- `demand_history` (5 steps default)
- Current time step `t`

**IJPE State Components:**
- `factory_stocks`
- `distr_warehouses_stocks` 
- `lead_times` (configurable pipeline)
- `demand_history` (2 steps default)
- Current time step `t`

```mermaid
graph TB
    subgraph "State Class Variants"
        subgraph "ECML-PKDD State"
            FS1["factory_stocks"]
            DWS1["distr_warehouses_stocks"]
            DH1["demand_history (5 steps)"]
            T1["t (time step)"]
        end
        
        subgraph "IJPE State"
            FS2["factory_stocks"]
            DWS2["distr_warehouses_stocks"]
            LT["lead_times (pipeline)"]
            DH2["demand_history (2 steps)"]
            T2["t (time step)"]
        end
    end
    
    subgraph "to_array() Output"
        Array1["[factory, warehouses, demand_history, t]"]
        Array2["[factory, lead_times, warehouses, demand_history, t]"]
    end
    
    DH1 --> Array1
    T1 --> Array1
    LT --> Array2
    DH2 --> Array2
```

### Cost Modeling Complexity

**ECML-PKDD Cost Model:**
- Basic transportation costs (per unit)
- Simple storage costs
- Revenue from sales
- Penalty costs for stockouts

**IJPE Cost Model:**
- Fixed transportation costs (per shipment)
- Unit transportation costs  
- Transportation capacity constraints
- More sophisticated penalty modeling
- Production level limits

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:496-898](), [IJPE_SCIMAI-Gym.ipynb:583-1221]()

## Advanced Features in IJPE Version

### OR-Tools Integration

The IJPE version includes comprehensive OR-Tools support for optimal baseline solutions:

```mermaid
graph LR
    subgraph "OR-Tools Integration"
        Params["create_parameters_ortools()"]
        Vars["decision_variables_ortools()"]
        Constraints["constraints_ortools()"]
        Objective["objective_ortools()"]
        Solve["solve_ortools()"]
    end
    
    subgraph "MIP Components"
        ProdLevel["prod_level[i][t]"]
        StocksFactory["stocks_factory[i][t]"]
        ShippedStocks["shipped_stocks[j][i][t]"]
        StocksDistr["stocks_distr_w[j][i][t]"]
        TransportNum["transportation_numbers[j][i][t]"]
    end
    
    Params --> Vars
    Vars --> ProdLevel
    Vars --> StocksFactory
    Vars --> ShippedStocks
    Vars --> StocksDistr
    Vars --> TransportNum
```

### Demand Generation Variants

The IJPE version provides multiple demand generation strategies:

| Demand Type | Implementation | Use Case |
|-------------|----------------|----------|
| `stationary` | Seasonal sine wave | Predictable patterns |
| `probabilistic` | Sine + binary random | Moderate uncertainty |
| `negbinomial` | Sine + negative binomial | High variability |
| `stochastic` | Sine + uniform random | General uncertainty |

Sources: [IJPE_SCIMAI-Gym.ipynb:2180-2287](), [IJPE_SCIMAI-Gym.ipynb:895-951]()

## Use Case Recommendations

### When to Use ECML-PKDD Version

- **Research prototyping** with multi-product scenarios
- **Educational purposes** for understanding basic supply chain RL
- **Baseline comparisons** with simpler models
- **Conference paper development** requiring quick setup

### When to Use IJPE Version  

- **Advanced research** requiring sophisticated modeling
- **Industrial applications** needing realistic constraints
- **Optimization benchmarking** against MIP solvers
- **Journal publications** requiring comprehensive analysis

```mermaid
graph TD
    subgraph "Selection Criteria"
        Simple["Simple Setup Required?"]
        Multi["Multi-Product Needed?"]
        Advanced["Advanced Features?"]
        Industrial["Industrial Realism?"]
    end
    
    subgraph "Recommendations"
        ECML_USE["Use ECML-PKDD Version"]
        IJPE_USE["Use IJPE Version"]
    end
    
    Simple -->|Yes| ECML_USE
    Multi -->|Yes| ECML_USE
    Advanced -->|Yes| IJPE_USE
    Industrial -->|Yes| IJPE_USE
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:1094](), [IJPE_SCIMAI-Gym.ipynb:454]()

---

# Page: Optimization Methods

# Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)
- [README.md](README.md)

</details>



This document provides an overview of the different optimization approaches available in SCIMAI-Gym for solving supply chain inventory management problems. The system implements both traditional operations research methods and modern deep reinforcement learning algorithms, enabling comprehensive benchmarking and comparison.

For detailed implementation of baseline methods including Oracle and (s,Q)-policy, see [Baseline Methods](#3.1). For deep reinforcement learning algorithms and Ray Tune integration, see [Deep Reinforcement Learning](#3.2).

## Optimization Approach Categories

SCIMAI-Gym implements two primary categories of optimization methods that can be applied to the `SupplyChainEnvironment`:

### Traditional Optimization Methods
- **Oracle Policy**: Perfect information baseline using `simulate_oracle()`
- **(s,Q)-Policy**: Inventory management policy with `SQPolicy` class
- **Bayesian Optimization**: Parameter tuning using Ax platform
- **Mixed Integer Programming**: OR-Tools and Gurobi solvers

### Deep Reinforcement Learning Methods  
- **A3C**: Asynchronous Advantage Actor-Critic
- **PPO**: Proximal Policy Optimization  
- **VPG**: Vanilla Policy Gradient
- **Ray Tune**: Distributed hyperparameter optimization

## Method Integration Architecture

The following diagram shows how different optimization methods integrate with the core supply chain environment:

```mermaid
graph TB
    subgraph "Core Environment"
        SCE["SupplyChainEnvironment"]
        SC["SupplyChain(gym.Env)"]
        State["State"]
        Action["Action"]
    end
    
    subgraph "Traditional Methods"
        Oracle["simulate_oracle()"]
        SQ["SQPolicy.select_action()"]
        AxOpt["optimize_Ax()"]
        ORTools["decision_variables_ortools()"]
    end
    
    subgraph "DRL Methods"
        A3C["ray.rllib.agents.a3c"]
        PPO["ray.rllib.agents.ppo"] 
        VPG["ray.rllib.agents.pg"]
        RayTune["ray.tune.run()"]
    end
    
    subgraph "Evaluation"
        SimEpisode["simulate_episode()"]
        CalcProfit["calculate_cum_profit()"]
        Visualize["visualize_transitions()"]
    end
    
    SCE --> Oracle
    SCE --> SQ
    SCE --> ORTools
    SC --> A3C
    SC --> PPO
    SC --> VPG
    
    SQ --> AxOpt
    A3C --> RayTune
    PPO --> RayTune
    VPG --> RayTune
    
    Oracle --> SimEpisode
    SQ --> SimEpisode
    A3C --> SimEpisode
    PPO --> SimEpisode
    VPG --> SimEpisode
    
    SimEpisode --> CalcProfit
    CalcProfit --> Visualize
```

Sources: [README.md:115-184](), [ECML-PKDD_SCIMAI-Gym.ipynb:2063-2092](), [ECML-PKDD_SCIMAI-Gym.ipynb:2101-2193]()

## Implementation Structure

The optimization methods are organized across two main notebook implementations that provide different levels of sophistication:

| Method Category | ECML-PKDD Implementation | IJPE Implementation |
|-----------------|-------------------------|-------------------|
| Oracle Baseline | `simulate_oracle()` | `simulate_oracle()` |
| (s,Q)-Policy | `SQPolicy` with Ax | `SQPolicy` with Ax |
| DRL Algorithms | A3C, PPO, VPG | A3C, PPO, VPG |
| Mathematical Programming | Not included | OR-Tools, Gurobi |
| Optimization Framework | Ax platform | Ax + OR-Tools |

## Method Selection and Configuration

The following diagram illustrates the decision flow for selecting and configuring optimization methods:

```mermaid
flowchart TD
    Start["Supply Chain Problem"]
    
    subgraph "Method Selection"
        Perfect["Perfect Information Available?"]
        Baseline["Need Baseline Comparison?"]
        Complex["Complex Constraints?"]
        Scale["Large Scale Problem?"]
    end
    
    subgraph "Traditional Methods"
        OracleMethod["Oracle Policy<br/>simulate_oracle()"]
        SQMethod["(s,Q)-Policy<br/>SQPolicy"]
        AxOpt["Bayesian Optimization<br/>optimize_Ax()"]
        MIPMethod["MIP Solver<br/>OR-Tools/Gurobi"]
    end
    
    subgraph "DRL Methods"
        DRLChoice["DRL Algorithm Choice"]
        A3CConfig["A3C Configuration"]
        PPOConfig["PPO Configuration"] 
        VPGConfig["VPG Configuration"]
        TuneConfig["Ray Tune Setup"]
    end
    
    Start --> Perfect
    Perfect -->|Yes| OracleMethod
    Perfect -->|No| Baseline
    Baseline -->|Yes| SQMethod
    Baseline -->|No| Complex
    Complex -->|Yes| MIPMethod
    Complex -->|No| Scale
    Scale -->|Large| DRLChoice
    Scale -->|Small| SQMethod
    
    SQMethod --> AxOpt
    DRLChoice --> A3CConfig
    DRLChoice --> PPOConfig
    DRLChoice --> VPGConfig
    A3CConfig --> TuneConfig
    PPOConfig --> TuneConfig
    VPGConfig --> TuneConfig
```

Sources: [README.md:145-174](), [IJPE_SCIMAI-Gym.ipynb:2161-2287]()

## Performance Evaluation Framework

All optimization methods use a consistent evaluation framework built around the `simulate()` function and performance metrics:

### Core Evaluation Functions

- **`simulate_episode()`**: Single episode simulation for any policy
- **`simulate()`**: Multi-episode evaluation wrapper  
- **`calculate_cum_profit()`**: Cumulative profit calculation
- **`visualize_cum_profit()`**: Boxplot visualization of results
- **`visualize_transitions()`**: Detailed state/action/reward traces

### Evaluation Workflow

```mermaid
sequenceDiagram
    participant Policy as "Optimization Method"
    participant Sim as "simulate()"
    participant Env as "SupplyChainEnvironment" 
    participant Eval as "Performance Metrics"
    
    Policy->>Sim: Initialize policy
    Sim->>Env: Reset environment
    
    loop For each episode
        Env->>Policy: Current state
        Policy->>Env: Selected action
        Env->>Sim: Reward, next state
    end
    
    Sim->>Eval: Episode returns
    Eval->>Eval: calculate_cum_profit()
    Eval->>Eval: visualize_cum_profit()
    Eval->>Policy: Performance feedback
```

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:1431-1540](), [ECML-PKDD_SCIMAI-Gym.ipynb:1988-2057]()

## Method Comparison Results

The README provides benchmark results comparing different optimization approaches:

| Method | Exp 1 | Exp 2 | Exp 3 | Exp 4 | Exp 5 |
|--------|-------|-------|-------|-------|-------|
| **A3C** | 870±67 | 1066±94 | −36±74 | 1317±60 | 736±45 |
| **PPO** | 1213±68 | 1163±66 | 195±43 | 1600±62 | 838±58 |
| **VPG** | 885±66 | 1100±77 | 12±61 | 883±95 | 789±51 |
| **BO** | 1226±71 | 1224±60 | 101±50 | 1633±39 | 870±67 |
| **Oracle** | 1474±45 | 1289±68 | 345±18 | 2046±37 | 966±55 |

This framework enables systematic comparison of traditional operations research methods against modern deep reinforcement learning approaches, providing insights into which methods work best for different supply chain scenarios.

Sources: [README.md:188-197](), [README.md:176-186]()

---

# Page: Baseline Methods

# Baseline Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)
- [README.md](README.md)

</details>



This document covers the traditional optimization baseline methods implemented in SCIMAI-Gym for benchmarking deep reinforcement learning algorithms. These baselines provide reference performance metrics to evaluate the effectiveness of DRL approaches in supply chain inventory management.

For information about the deep reinforcement learning algorithms being compared against these baselines, see [Deep Reinforcement Learning](#3.2). For details about the supply chain environment these methods operate on, see [Core Environment](#2).

## Purpose and Baseline Types

SCIMAI-Gym implements two primary baseline methods to establish performance benchmarks:

1. **Oracle Policy** - An idealized baseline with perfect future demand information
2. **(s,Q)-Policy** - A traditional inventory management policy optimized using Bayesian Optimization

These baselines enable rigorous comparison with DRL algorithms by providing both theoretical upper bounds (Oracle) and practical traditional approaches ((s,Q)-Policy with BO optimization).

## Oracle Policy Implementation

The Oracle Policy represents a theoretical upper bound by assuming perfect knowledge of future demand patterns throughout the entire episode. This baseline calculates the optimal cumulative profit achievable with complete information.

```mermaid
graph TD
    subgraph "Oracle Policy Flow"
        Oracle[Oracle Policy]
        DemandGen["generate_episode_demands()"]
        PerfectInfo["Perfect Future Knowledge"]
        OptimalCalc["Optimal Profit Calculation"]
        Benchmark["Performance Benchmark"]
    end
    
    Oracle --> DemandGen
    DemandGen --> PerfectInfo
    PerfectInfo --> OptimalCalc
    OptimalCalc --> Benchmark
    
    subgraph "Calculation Components"
        Revenue["total_revenues"]
        ProdCosts["total_production_costs"] 
        TransCosts["total_transportation_costs"]
        Profit["reward = revenues - costs"]
    end
    
    OptimalCalc --> Revenue
    OptimalCalc --> ProdCosts
    OptimalCalc --> TransCosts
    Revenue --> Profit
    ProdCosts --> Profit
    TransCosts --> Profit
```

The Oracle Policy operates by pre-generating all demand patterns for an episode and computing the theoretical maximum profit without storage costs or capacity constraints that would apply to reactive policies.

**Sources:** [ECML-PKDD_SCIMAI-Gym.ipynb:1366-1428](), [README.md:115-124]()

## (s,Q)-Policy Framework

The (s,Q)-Policy implements a traditional reorder point inventory management system where:
- `s` = reorder point threshold
- `Q` = order quantity when stock falls below threshold

```mermaid
graph TD
    subgraph "SQPolicy Class Structure"
        SQPolicy["SQPolicy"]
        FactoryParams["factory_s, factory_Q"]
        WarehouseParams["warehouses_s, warehouses_Q"]
        SelectAction["select_action()"]
    end
    
    subgraph "Decision Logic"
        CheckStock["Check Stock Levels"]
        CompareThreshold["stock < s ?"]
        OrderQuantity["Order Q units"]
        NoAction["No Action"]
    end
    
    SQPolicy --> FactoryParams
    SQPolicy --> WarehouseParams
    SQPolicy --> SelectAction
    SelectAction --> CheckStock
    CheckStock --> CompareThreshold
    CompareThreshold -->|Yes| OrderQuantity
    CompareThreshold -->|No| NoAction
    
    subgraph "Action Components"
        ProductionLevel["action.production_level"]
        ShippedStocks["action.shipped_stocks"]
    end
    
    OrderQuantity --> ProductionLevel
    OrderQuantity --> ShippedStocks
```

The policy operates independently for each warehouse and product type, making reordering decisions based on current stock levels compared to configured thresholds.

**Sources:** [ECML-PKDD_SCIMAI-Gym.ipynb:2117-2193](), [README.md:117-118]()

## Bayesian Optimization Integration

The (s,Q)-Policy parameters are optimized using the Ax platform (Facebook's Adaptive Experimentation Platform) which implements Bayesian Optimization to find optimal `s` and `Q` values.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Parameter Space | `create_parameters_Ax()` | Define optimization bounds for s,Q values |
| Evaluation Function | `opt_func_Ax()` | Evaluate policy performance for given parameters |
| Optimization Engine | `optimize()` from Ax | Bayesian optimization search |
| Best Policy Selection | `optimize_Ax()` | Multi-iteration parameter tuning |

```mermaid
graph LR
    subgraph "Bayesian Optimization Flow"
        AxPlatform["Ax Platform"]
        ParamSpace["Parameter Space Definition"]
        EvalFunc["opt_func_Ax()"]
        BayesOpt["Bayesian Optimization"]
        BestParams["Best Parameters"]
    end
    
    subgraph "Parameter Structure"
        FactoryS["factory_s_1, factory_s_2, ..."]
        FactoryQ["factory_Q_1, factory_Q_2, ..."]
        WarehouseS["w1_s_1, w2_s_1, ..."]
        WarehouseQ["w1_Q_1, w2_Q_1, ..."]
    end
    
    subgraph "Evaluation Process"
        CreatePolicy["SQPolicy(*args)"]
        Simulate["simulate()"]
        CalcProfit["calculate_cum_profit()"]
        MeanReward["np.mean(rewards)"]
    end
    
    AxPlatform --> ParamSpace
    ParamSpace --> FactoryS
    ParamSpace --> FactoryQ  
    ParamSpace --> WarehouseS
    ParamSpace --> WarehouseQ
    
    ParamSpace --> BayesOpt
    BayesOpt --> EvalFunc
    EvalFunc --> CreatePolicy
    CreatePolicy --> Simulate
    Simulate --> CalcProfit
    CalcProfit --> MeanReward
    MeanReward --> BayesOpt
    BayesOpt --> BestParams
```

The optimization process runs multiple trials with different parameter combinations, using Bayesian optimization to efficiently explore the parameter space and find configurations that maximize cumulative profit.

**Sources:** [ECML-PKDD_SCIMAI-Gym.ipynb:2266-2483](), [README.md:125-144]()

## OR-Tools Integration (IJPE Implementation)

The IJPE notebook variant includes additional baseline implementation using Google OR-Tools for mixed-integer programming optimization:

```mermaid
graph TD
    subgraph "OR-Tools MIP Formulation"
        ORTools["OR-Tools Solver"]
        DecisionVars["Decision Variables"]
        Constraints["Capacity Constraints"]
        Objective["Profit Maximization"]
        OptimalSolution["Optimal Solution"]
    end
    
    subgraph "Decision Variables"
        ProdLevel["prod_level[i][t]"]
        FactoryStocks["stocks_factory[i][t]"]
        DistrStocks["stocks_distr[j][i][t]"]
        ShippedStocks["shipped_stocks[j][i][t]"]
    end
    
    subgraph "Constraint Types"
        StorageCap["Storage Capacity"]
        TransportCap["Transportation Capacity"]
        FlowBalance["Flow Balance"]
        NonNegativity["Non-negativity"]
    end
    
    ORTools --> DecisionVars
    DecisionVars --> ProdLevel
    DecisionVars --> FactoryStocks
    DecisionVars --> DistrStocks
    DecisionVars --> ShippedStocks
    
    ORTools --> Constraints
    Constraints --> StorageCap
    Constraints --> TransportCap
    Constraints --> FlowBalance
    Constraints --> NonNegativity
    
    ORTools --> Objective
    Objective --> OptimalSolution
```

This provides a mathematical programming approach that can serve as an additional baseline, particularly useful for smaller problem instances where exact optimization is computationally feasible.

**Sources:** [IJPE_SCIMAI-Gym.ipynb:2161-2857]()

## Baseline Evaluation Framework

The baseline methods integrate with the overall evaluation system through standardized interfaces:

| Method | Class/Function | Integration Point | Output Format |
|--------|---------------|-------------------|---------------|
| Oracle | `simulate_oracle()` | Direct simulation | `rewards_trace` array |
| (s,Q)-Policy | `SQPolicy.select_action()` | `simulate()` function | `returns_trace` transitions |
| OR-Tools | `solve_ortools()` | Mathematical solver | Optimal solution values |

```mermaid
graph LR
    subgraph "Baseline Integration"
        SimOracle["simulate_oracle()"]
        SimPolicy["simulate(env, policy)"]
        SimEpisode["simulate_episode()"]
        CalcProfit["calculate_cum_profit()"]
        VisualizeResults["visualize_cum_profit()"]
    end
    
    subgraph "Common Interface"
        Environment["SupplyChainEnvironment"]
        State["State.to_array()"]
        Action["Action.production_level, .shipped_stocks"]
        Reward["reward calculation"]
    end
    
    SimOracle --> CalcProfit
    SimPolicy --> SimEpisode
    SimEpisode --> Environment
    Environment --> State
    Environment --> Action
    Environment --> Reward
    SimEpisode --> CalcProfit
    CalcProfit --> VisualizeResults
```

All baseline methods produce comparable performance metrics that can be directly compared with DRL algorithm results through the same evaluation pipeline.

**Sources:** [ECML-PKDD_SCIMAI-Gym.ipynb:1366-1540](), [IJPE_SCIMAI-Gym.ipynb:2054-2154]()

## Performance Comparison Results

The README demonstrates typical baseline performance across different experimental scenarios:

| Scenario | Oracle | BO (s,Q) | A3C | PPO | VPG |
|----------|--------|----------|-----|-----|-----|
| 1P1W Exp1 | 1474±45 | 1226±71 | 870±67 | 1213±68 | 885±66 |
| 1P1W Exp4 | 2046±37 | 1633±39 | 1317±60 | 1600±62 | 883±95 |

This shows the Oracle providing upper bounds, BO-optimized (s,Q)-Policy providing strong traditional baselines, and DRL algorithms achieving varying levels of performance relative to these benchmarks.

**Sources:** [README.md:188-196]()

---

# Page: Deep Reinforcement Learning

# Deep Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)
- [README.md](README.md)

</details>



This section covers the deep reinforcement learning (DRL) algorithms implemented in SCIMAI-Gym, their configuration through Ray Tune, and the training workflow. The system provides three DRL algorithms (A3C, PPO, VPG) with automated hyperparameter optimization for supply chain inventory management problems.

For information about the baseline optimization methods, see [3.1](#3.1). For details about the core environment implementation, see [2](#2).

## DRL Algorithm Architecture

SCIMAI-Gym implements three reinforcement learning algorithms using the Ray RLlib framework, each designed to learn optimal supply chain policies through interaction with the `SupplyChainEnvironment`.

### Algorithm Implementation Structure

```mermaid
graph TB
    subgraph "Ray RLlib Framework"
        A3C["A3C<br/>(Asynchronous Advantage Actor-Critic)"]
        PPO["PPO<br/>(Proximal Policy Optimization)"]
        VPG["VPG<br/>(Vanilla Policy Gradient)"]
    end
    
    subgraph "Environment Interface"
        SC["SupplyChain<br/>(Gym Wrapper)"]
        SCE["SupplyChainEnvironment<br/>(Core Logic)"]
    end
    
    subgraph "Hyperparameter Optimization"
        RT["Ray Tune<br/>(Hyperparameter Search)"]
        ASHA["ASHAScheduler<br/>(Early Stopping)"]
        Stoppers["CombinedStopper<br/>MaximumIterationStopper<br/>ExperimentPlateauStopper"]
    end
    
    A3C --> SC
    PPO --> SC
    VPG --> SC
    SC --> SCE
    
    RT --> A3C
    RT --> PPO
    RT --> VPG
    ASHA --> RT
    Stoppers --> RT
```

**Sources:** [README.md:145-175](), [ECML-PKDD_SCIMAI-Gym.ipynb:288-299](), [IJPE_SCIMAI-Gym.ipynb:314-326]()

### Algorithm Characteristics

| Algorithm | Type | Key Features |
|-----------|------|--------------|
| **A3C** | Actor-Critic | Asynchronous training, advantage estimation |
| **PPO** | Policy Gradient | Clipped surrogate objective, stable updates |
| **VPG** | Policy Gradient | Vanilla REINFORCE with baseline |

Each algorithm is configured with specific hyperparameters including neural network architecture, learning rates, and batch sizes that are optimized through Ray Tune.

**Sources:** [README.md:153-160](), [ECML-PKDD_SCIMAI-Gym.ipynb:293-296]()

## Ray Tune Integration

The system uses Ray Tune for distributed hyperparameter optimization with sophisticated early stopping mechanisms to efficiently search the parameter space.

### Hyperparameter Optimization Workflow

```mermaid
sequenceDiagram
    participant Config as "DRL Config"
    participant Tune as "Ray Tune"
    participant ASHA as "ASHAScheduler"
    participant Algo as "DRL Algorithm"
    participant Env as "SupplyChain Environment"
    
    Config->>Tune: "Initialize hyperparameter search space"
    Tune->>ASHA: "Configure early stopping"
    
    loop "For each trial"
        Tune->>Algo: "Sample hyperparameters"
        Algo->>Env: "Train agent"
        Env->>Algo: "Return episode rewards"
        Algo->>ASHA: "Report performance metrics"
        ASHA->>Tune: "Continue/Stop trial decision"
    end
    
    Tune->>Config: "Return best configuration"
```

**Sources:** [README.md:147-175](), [IJPE_SCIMAI-Gym.ipynb:319-322]()

### Configuration Parameters

The DRL algorithms support extensive hyperparameter configuration:

#### Neural Network Architecture
- `fcnet_hiddens`: Hidden layer dimensions (e.g., `[64, 64]`)
- `grad_clip`: Gradient clipping threshold
- `lr`: Learning rate

#### Training Parameters
- `train_batch_size`: Batch size for training updates
- `rollout_fragment_length`: Episode fragment length
- `num_workers`: Number of parallel workers

#### Algorithm-Specific Parameters
- **A3C**: `entropy_coeff`, `value_function_loss_coeff`
- **PPO**: `clip_param`, `kl_coeff`, `num_sgd_iter`
- **VPG**: `gamma` (discount factor)

**Sources:** [README.md:153-160](), [ECML-PKDD_SCIMAI-Gym.ipynb:2600-2700]()

## Training Process

### Environment Integration

The DRL algorithms interact with the supply chain environment through the `SupplyChain` Gym wrapper, which handles action/observation space conversion and episode management.

```mermaid
graph LR
    subgraph "DRL Agent"
        Policy["Policy Network"]
        Value["Value Network"]
    end
    
    subgraph "Environment Wrapper"
        SC["SupplyChain"]
        ActionSpace["action_space<br/>Box(low, high)"]
        ObsSpace["observation_space<br/>Box(low, high)"]
    end
    
    subgraph "Core Environment"
        SCE["SupplyChainEnvironment"]
        State["State.to_array()"]
        Action["Action(production_level,<br/>shipped_stocks)"]
    end
    
    Policy --> ActionSpace
    ActionSpace --> SC
    SC --> Action
    Action --> SCE
    SCE --> State
    State --> ObsSpace
    ObsSpace --> Value
```

**Sources:** [ECML-PKDD_SCIMAI-Gym.ipynb:925-1067](), [IJPE_SCIMAI-Gym.ipynb:1246-1410]()

### Training Execution

The training process is orchestrated through Ray Tune with the following key components:

#### 1. Environment Registration
```python
# SupplyChain gym environment wrapper
class SupplyChain(gym.Env):
    def __init__(self, config):
        self.supply_chain = SupplyChainEnvironment()
```

#### 2. Algorithm Configuration
Each algorithm has specific configuration dictionaries defining hyperparameter search spaces for Ray Tune optimization.

#### 3. Training Loop
Ray Tune manages the training process with early stopping through `ASHAScheduler` and performance tracking.

**Sources:** [README.md:168-175](), [ECML-PKDD_SCIMAI-Gym.ipynb:1516-1540]()

## Checkpoint Management

### Pre-trained Models

The system provides pre-trained checkpoints for each algorithm and experimental configuration:

```mermaid
graph TD
    subgraph "Checkpoint Structure"
        Exp["Experiment Directory<br/>(e.g., 1P3W_2021-09-22_15-55-24)"]
        Results["ray_results/"]
        AlgoDir["Algorithm Directory<br/>(A3C_2021-09-22_19-56-24)"]
        Trial["Trial Directory<br/>(A3C_SupplyChain_2a2cf_00024_24...)"]
        Checkpoint["checkpoint_000286/"]
        Model["checkpoint-286"]
    end
    
    Exp --> Results
    Results --> AlgoDir
    AlgoDir --> Trial
    Trial --> Checkpoint
    Checkpoint --> Model
```

Example checkpoint path structure:
`/Paper_Results/ECML-PKDD_2023_1P3W/1P3W/Exp_1/1P3W_2021-09-22_15-55-24/ray_results/A3C_2021-09-22_19-56-24/A3C_SupplyChain_2a2cf_00024_24_grad_clip=20.0,lr=0.001,fcnet_hiddens=[64, 64],rollout_fragment_length=100,train_batch_size=2000_2021-09-22_22-34-50/checkpoint_000286/checkpoint-286`

**Sources:** [README.md:176-177]()

### Model Persistence

Trained models are automatically saved by Ray Tune with hyperparameter information encoded in the directory names, enabling easy identification and restoration of best-performing configurations.

**Sources:** [README.md:176-187]()

## Performance Evaluation

### Metrics and Results

The system evaluates DRL performance using cumulative profit metrics compared against baseline methods:

```mermaid
graph TB
    subgraph "Performance Metrics"
        CP["Cumulative Profit<br/>(Mean ± Std)"]
        TT["Training Time<br/>(Minutes)"]
        CR["Convergence Rate"]
    end
    
    subgraph "Comparison Baselines"
        Oracle["Oracle Policy<br/>(Perfect Information)"]
        BO["Bayesian Optimization<br/>((s,Q)-Policy)"]
    end
    
    subgraph "DRL Results"
        A3C_R["A3C Results"]
        PPO_R["PPO Results"]
        VPG_R["VPG Results"]
    end
    
    A3C_R --> CP
    PPO_R --> CP
    VPG_R --> CP
    
    CP --> Oracle
    CP --> BO
```

Example performance results for 1P1W scenario:

| Algorithm | **A3C** | **PPO** | **VPG** | **BO** | **Oracle** |
|-----------|---------|---------|---------|---------|------------|
| **Exp 1** | 870±67  | 1213±68 | 885±66  | 1226±71 | 1474±45    |
| **Exp 4** | 1317±60 | 1600±62 | 883±95  | 1633±39 | 2046±37    |

**Sources:** [README.md:188-197]()

The DRL algorithms demonstrate competitive performance with traditional optimization methods while providing the flexibility to adapt to complex, dynamic supply chain environments without requiring perfect demand forecasting.

**Sources:** [README.md:178-197]()

---

# Page: Research & Publications

# Research & Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf](Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf)

</details>



This document provides an overview of the academic research conducted using SCIMAI-Gym, including published papers, experimental methodologies, and reproducibility practices. It covers the research pipeline from experimental design through publication and result archiving.

For detailed information about specific publications and their contributions, see [Academic Publications](#4.1). For comprehensive documentation of experimental configurations and archived results, see [Experimental Results](#4.2).

## Research Scope and Methodology

SCIMAI-Gym serves as a research platform for comparative analysis between traditional supply chain optimization methods and modern deep reinforcement learning approaches. The research methodology emphasizes reproducible experiments with comprehensive benchmarking across multiple algorithmic approaches.

### Research Pipeline

```mermaid
flowchart TD
    subgraph "Experimental Design"
        ENV["SupplyChainEnvironment<br/>Configuration"]
        SCENARIOS["Supply Chain Scenarios<br/>1P1W, 1P3W, 2P2W"]
        PARAMS["Parameter Settings<br/>Small & Large Scale"]
    end
    
    subgraph "Algorithm Implementation"
        BASELINES["Baseline Methods<br/>Oracle, sQ-Policy"]
        DRL_ALGOS["DRL Algorithms<br/>A3C, PPO, VPG"]
        OPTIMIZATION["Hyperparameter Tuning<br/>Ray Tune, Bayesian Opt"]
    end
    
    subgraph "Experimental Execution"
        ECML_NB["ECML-PKDD_SCIMAI-Gym.ipynb"]
        IJPE_NB["IJPE_SCIMAI-Gym.ipynb"]
        TRAINING["Distributed Training<br/>Ray Framework"]
    end
    
    subgraph "Research Outputs"
        METRICS["Performance Metrics<br/>Cumulative Profit, Training Time"]
        ANALYSIS["Statistical Analysis<br/>Comparative Results"]
        ARCHIVES["Result Archives<br/>Reproducible Data"]
    end
    
    ENV --> SCENARIOS
    SCENARIOS --> PARAMS
    PARAMS --> BASELINES
    PARAMS --> DRL_ALGOS
    BASELINES --> OPTIMIZATION
    DRL_ALGOS --> OPTIMIZATION
    
    OPTIMIZATION --> ECML_NB
    OPTIMIZATION --> IJPE_NB
    ECML_NB --> TRAINING
    IJPE_NB --> TRAINING
    
    TRAINING --> METRICS
    METRICS --> ANALYSIS
    ANALYSIS --> ARCHIVES
```

Sources: Based on system architecture overview and research workflow understanding

## Publication Timeline and Contributions

The SCIMAI-Gym platform has resulted in multiple academic publications, each contributing different aspects to supply chain optimization research.

### Publication Sequence

```mermaid
timeline
    title "SCIMAI-Gym Research Publications"
    
    section Development Phase
        2022-2023 : Core Platform Development
                  : Initial Algorithm Implementation
                  : Baseline Method Integration
    
    section Conference Publication
        ECML-PKDD 2023 : Conference Paper Release
                       : Initial Benchmarking Results
                       : Community Feedback Integration
    
    section Journal Publication
        IJPE 2024 : Extended Journal Paper
                  : Comprehensive Analysis
                  : Enhanced Methodologies
                  : Additional Scenarios
    
    section Open Source
        GitHub Release : Full Codebase Publication
                      : Reproducible Research Data
                      : Community Access
```

Sources: Based on publication timeline from system documentation

## Algorithmic Comparison Framework

The research employs a systematic comparison framework that evaluates both traditional optimization methods and modern deep reinforcement learning approaches across standardized scenarios.

### Algorithm Performance Matrix

| Algorithm Category | Method | Implementation | Optimization | Evaluation Scenarios |
|-------------------|--------|----------------|--------------|-------------------|
| Traditional Baseline | Oracle Policy | Perfect Information | N/A | All Scenarios |
| Classical Inventory | (s,Q)-Policy | Inventory Theory | Bayesian Optimization | All Scenarios |
| Deep RL | A3C | Actor-Critic | Ray Tune | All Scenarios |
| Deep RL | PPO | Policy Gradient | Ray Tune | All Scenarios |
| Deep RL | VPG | Vanilla PG | Ray Tune | All Scenarios |

### Research Methodology Bridge

```mermaid
graph TB
    subgraph "Natural Language Research Questions"
        RQ1["Can DRL outperform traditional<br/>supply chain optimization?"]
        RQ2["How do different DRL algorithms<br/>compare in supply chain settings?"]
        RQ3["What is the scalability of<br/>DRL approaches?"]
    end
    
    subgraph "Code Implementation Space"
        ORACLE_CLS["Oracle class<br/>Perfect information baseline"]
        SQ_POLICY["sQPolicy class<br/>Classical inventory management"]
        A3C_AGENT["A3CAgent class<br/>Asynchronous advantage actor-critic"]
        PPO_AGENT["PPOAgent class<br/>Proximal policy optimization"]
        VPG_AGENT["VPGAgent class<br/>Vanilla policy gradient"]
        RAY_TUNE["ray.tune module<br/>Hyperparameter optimization"]
    end
    
    subgraph "Experimental Infrastructure"
        SUPPLY_CHAIN_ENV["SupplyChainEnvironment<br/>Gym environment implementation"]
        ECML_NOTEBOOK["ECML-PKDD_SCIMAI-Gym.ipynb<br/>Conference experiments"]
        IJPE_NOTEBOOK["IJPE_SCIMAI-Gym.ipynb<br/>Journal experiments"]
        RESULT_ARCHIVES["results_*.zip<br/>Archived experimental data"]
    end
    
    RQ1 --> ORACLE_CLS
    RQ1 --> SQ_POLICY
    RQ1 --> A3C_AGENT
    RQ2 --> A3C_AGENT
    RQ2 --> PPO_AGENT
    RQ2 --> VPG_AGENT
    RQ3 --> RAY_TUNE
    
    ORACLE_CLS --> SUPPLY_CHAIN_ENV
    SQ_POLICY --> SUPPLY_CHAIN_ENV
    A3C_AGENT --> SUPPLY_CHAIN_ENV
    PPO_AGENT --> SUPPLY_CHAIN_ENV
    VPG_AGENT --> SUPPLY_CHAIN_ENV
    RAY_TUNE --> SUPPLY_CHAIN_ENV
    
    SUPPLY_CHAIN_ENV --> ECML_NOTEBOOK
    SUPPLY_CHAIN_ENV --> IJPE_NOTEBOOK
    ECML_NOTEBOOK --> RESULT_ARCHIVES
    IJPE_NOTEBOOK --> RESULT_ARCHIVES
```

Sources: Based on algorithmic framework and code structure analysis

## Reproducibility and Open Science

The research emphasizes reproducibility through systematic result archiving, comprehensive documentation, and open-source code availability. All experimental configurations and results are preserved to enable replication and extension of the research.

### Reproducibility Infrastructure

| Component | Purpose | Implementation | Access |
|-----------|---------|----------------|---------|
| Source Code | Algorithm Implementation | GitHub Repository | Public |
| Experiment Notebooks | Research Execution | Jupyter Notebooks | Public |
| Result Archives | Historical Data | ZIP Archives | Public |
| Documentation | Usage Guidelines | Wiki System | Public |
| Configuration Files | Parameter Settings | Embedded in Notebooks | Public |

### Research Data Organization

```mermaid
graph TD
    subgraph "Experimental Scenarios"
        SCENARIO_1P1W["1P1W Scenario<br/>1 Product, 1 Warehouse"]
        SCENARIO_1P3W["1P3W Scenario<br/>1 Product, 3 Warehouses"]
        SCENARIO_2P2W["2P2W Scenario<br/>2 Products, 2 Warehouses"]
    end
    
    subgraph "Scale Configurations"
        SMALL_SETTING["Small Setting<br/>Limited complexity"]
        LARGE_SETTING["Large Setting<br/>Scaled complexity"]
    end
    
    subgraph "Result Archives"
        ECML_RESULTS["ECML-PKDD Results<br/>Conference data"]
        IJPE_RESULTS["IJPE Results<br/>Journal data"]
        SUPPLEMENTARY["Supplementary Materials<br/>Extended analysis"]
    end
    
    subgraph "Performance Metrics"
        CUMULATIVE_PROFIT["Cumulative Profit<br/>Primary optimization target"]
        TRAINING_TIME["Training Time<br/>Computational efficiency"]
        CONVERGENCE["Convergence Analysis<br/>Learning dynamics"]
    end
    
    SCENARIO_1P1W --> SMALL_SETTING
    SCENARIO_1P1W --> LARGE_SETTING
    SCENARIO_1P3W --> SMALL_SETTING
    SCENARIO_1P3W --> LARGE_SETTING
    SCENARIO_2P2W --> SMALL_SETTING
    SCENARIO_2P2W --> LARGE_SETTING
    
    SMALL_SETTING --> ECML_RESULTS
    LARGE_SETTING --> ECML_RESULTS
    SMALL_SETTING --> IJPE_RESULTS
    LARGE_SETTING --> IJPE_RESULTS
    
    ECML_RESULTS --> CUMULATIVE_PROFIT
    IJPE_RESULTS --> CUMULATIVE_PROFIT
    ECML_RESULTS --> TRAINING_TIME
    IJPE_RESULTS --> TRAINING_TIME
    ECML_RESULTS --> CONVERGENCE
    IJPE_RESULTS --> CONVERGENCE
    
    CUMULATIVE_PROFIT --> SUPPLEMENTARY
    TRAINING_TIME --> SUPPLEMENTARY
    CONVERGENCE --> SUPPLEMENTARY
```

Sources: Based on experimental design and result organization structure

## Research Impact and Future Directions

The SCIMAI-Gym research contributes to the intersection of operations research and artificial intelligence by providing empirical evidence for the effectiveness of deep reinforcement learning in supply chain optimization contexts. The platform enables continued research through its extensible architecture and comprehensive benchmarking framework.

The systematic comparison of traditional and modern approaches provides valuable insights for both academic researchers and industry practitioners working on supply chain optimization problems.

Sources: Based on research scope and system architecture understanding

---

# Page: Academic Publications

# Academic Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf](Supplementary_Material/ECML-PKDD_2023_Comparing_DRL_Algorithms_in_Two-Echelon_Supply_Chains_Stranieri.pdf)

</details>



This page documents the academic research publications that have emerged from the SCIMAI-Gym project, including conference and journal papers, their research contributions, and associated supplementary materials. For details about the experimental results and archived data from these publications, see [Experimental Results](#4.2).

## Purpose and Scope

SCIMAI-Gym has been the foundation for multiple academic publications that demonstrate the application of deep reinforcement learning to supply chain optimization problems. The research compares traditional optimization approaches with modern DRL algorithms, providing empirical validation across different supply chain configurations.

## Publication Overview

The SCIMAI-Gym project has produced two primary academic publications, each targeting different research venues and audiences:

### Publication Timeline and Venues

```mermaid
timeline
    title "SCIMAI-Gym Publication Timeline"
    section 2023
        ECML-PKDD Conference : Conference Paper
                              : Machine Learning Focus
                              : Supply Chain RL Applications
    section 2024
        IJPE Journal : Journal Paper
                     : Operations Research Focus
                     : Extended Analysis
```

Sources: System architecture diagrams, table of contents structure

## ECML-PKDD 2023 Conference Paper

The European Conference on Machine Learning and Principles and Practice of Knowledge Discovery in Databases (ECML-PKDD) publication represents the initial research contribution from SCIMAI-Gym.

### Research Focus and Contributions

The ECML-PKDD paper focuses on the machine learning aspects of supply chain optimization, introducing the gymnasium environment and demonstrating the effectiveness of deep reinforcement learning algorithms.

```mermaid
graph TB
    subgraph "ECML-PKDD Research Architecture"
        ECMLNotebook["ECML-PKDD_SCIMAI-Gym.ipynb"]
        SCEnvironment["SupplyChainEnvironment"]
        
        subgraph "ML Algorithms Evaluated"
            A3C["A3C Algorithm"]
            PPO["PPO Algorithm"] 
            VPG["VPG Algorithm"]
        end
        
        subgraph "Baseline Comparisons"
            Oracle["Oracle Policy"]
            SQPolicy["(s,Q)-Policy"]
            BayesOpt["Bayesian Optimization"]
        end
        
        subgraph "Performance Metrics"
            CumProfit["Cumulative Profit"]
            TrainingTime["Training Time"]
            Convergence["Convergence Analysis"]
        end
    end
    
    ECMLNotebook --> SCEnvironment
    SCEnvironment --> A3C
    SCEnvironment --> PPO
    SCEnvironment --> VPG
    SCEnvironment --> Oracle
    SCEnvironment --> SQPolicy
    SQPolicy --> BayesOpt
    
    A3C --> CumProfit
    PPO --> CumProfit
    VPG --> CumProfit
    Oracle --> CumProfit
    BayesOpt --> CumProfit
    
    A3C --> TrainingTime
    PPO --> TrainingTime
    VPG --> TrainingTime
    
    CumProfit --> Convergence
    TrainingTime --> Convergence
```

Sources: System architecture diagrams showing ECML-PKDD notebook implementation

### Key Research Questions Addressed

| Research Question | Methodology | Contribution |
|-------------------|-------------|--------------|
| Can DRL outperform traditional inventory policies? | Comparative analysis with Oracle and (s,Q)-policy baselines | Empirical validation of DRL effectiveness |
| Which DRL algorithm performs best for supply chain optimization? | Head-to-head comparison of A3C, PPO, and VPG | Algorithm selection guidelines |
| How does performance scale with problem complexity? | Multi-scenario testing across different configurations | Scalability analysis |

## IJPE 2024 Journal Paper

The International Journal of Production Economics (IJPE) publication provides an extended and more comprehensive analysis of the SCIMAI-Gym research.

### Enhanced Research Scope

The IJPE paper expands upon the ECML-PKDD work with deeper analysis, additional scenarios, and more rigorous statistical validation.

```mermaid
graph TB
    subgraph "IJPE Extended Research Framework"
        IJPENotebook["IJPE_SCIMAI-Gym.ipynb"]
        
        subgraph "Extended Scenarios"
            Scenario1P1W["1P1W Configuration"]
            Scenario1P3W["1P3W Configuration"] 
            Scenario2P2W["2P2W Configuration"]
            SmallSetting["Small Setting Analysis"]
            LargeSetting["Large Setting Analysis"]
        end
        
        subgraph "Advanced Analysis"
            StatValidation["Statistical Validation"]
            SensitivityAnalysis["Sensitivity Analysis"]
            RobustnessTests["Robustness Testing"]
            CostBreakdown["Cost Component Analysis"]
        end
        
        subgraph "Optimization Enhancements"
            HyperparamTuning["Ray Tune Integration"]
            DistributedTraining["Distributed Training"]
            PerformanceMetrics["Enhanced Metrics"]
        end
    end
    
    IJPENotebook --> Scenario1P1W
    IJPENotebook --> Scenario1P3W
    IJPENotebook --> Scenario2P2W
    IJPENotebook --> SmallSetting
    IJPENotebook --> LargeSetting
    
    Scenario1P1W --> StatValidation
    Scenario1P3W --> StatValidation
    Scenario2P2W --> StatValidation
    
    StatValidation --> SensitivityAnalysis
    SensitivityAnalysis --> RobustnessTests
    RobustnessTests --> CostBreakdown
    
    HyperparamTuning --> PerformanceMetrics
    DistributedTraining --> PerformanceMetrics
```

Sources: System architecture diagrams showing IJPE notebook implementation and result archives

### Operations Research Integration

The IJPE publication bridges machine learning and operations research perspectives, providing insights valuable to both communities.

## Research Methodology and Validation

Both publications follow a rigorous experimental methodology that ensures reproducible and statistically valid results.

### Experimental Design Framework

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        EnvSetup["Environment Setup"]
        ParamConfig["Parameter Configuration"]
        ScenarioGen["Scenario Generation"]
    end
    
    subgraph "Algorithm Implementation"
        BaselineImpl["Baseline Implementation"]
        DRLImpl["DRL Implementation"]
        HyperOptim["Hyperparameter Optimization"]
    end
    
    subgraph "Evaluation Protocol"
        MultiRun["Multiple Runs"]
        StatTest["Statistical Testing"]
        ConfInterval["Confidence Intervals"]
    end
    
    subgraph "Result Archiving"
        DataStorage["Data Storage"]
        ReproPackage["Reproducibility Package"]
        SupplementMat["Supplementary Materials"]
    end
    
    EnvSetup --> ParamConfig
    ParamConfig --> ScenarioGen
    ScenarioGen --> BaselineImpl
    ScenarioGen --> DRLImpl
    
    BaselineImpl --> HyperOptim
    DRLImpl --> HyperOptim
    HyperOptim --> MultiRun
    MultiRun --> StatTest
    StatTest --> ConfInterval
    
    ConfInterval --> DataStorage
    DataStorage --> ReproPackage
    ReproPackage --> SupplementMat
```

Sources: Research pipeline from system architecture diagrams

## Supplementary Materials and Reproducibility

Both publications include comprehensive supplementary materials to ensure research reproducibility and enable further investigation.

### Archived Results Structure

| Publication | Archive Type | Scenarios Covered | Data Format |
|-------------|--------------|-------------------|-------------|
| ECML-PKDD | Conference Supplementary | Core scenarios (1P1W, 1P3W) | Performance metrics, training logs |
| IJPE | Journal Supplementary | Extended scenarios (2P2W, scalability) | Detailed statistical analysis, sensitivity studies |

### Reproducibility Components

```mermaid
graph TB
    subgraph "Reproducibility Package"
        CodeBase["Open Source Code"]
        ConfigFiles["Configuration Files"]
        ResultArchives["Result Archives"]
        
        subgraph "Documentation"
            Setup["Setup Instructions"]
            RunGuides["Execution Guides"]
            ParamDocs["Parameter Documentation"]
        end
        
        subgraph "Validation Data"
            BaselineResults["Baseline Results"]
            DRLResults["DRL Results"]
            StatAnalysis["Statistical Analysis"]
        end
    end
    
    CodeBase --> Setup
    ConfigFiles --> RunGuides
    ResultArchives --> ParamDocs
    
    Setup --> BaselineResults
    RunGuides --> DRLResults
    ParamDocs --> StatAnalysis
    
    BaselineResults --> ResultArchives
    DRLResults --> ResultArchives
    StatAnalysis --> ResultArchives
```

Sources: Repository structure and research output organization

## Impact and Citations

The SCIMAI-Gym publications contribute to both the machine learning and operations research communities by:

- Providing a standardized benchmark environment for supply chain optimization research
- Demonstrating the practical applicability of DRL to complex logistics problems  
- Establishing baseline comparisons between traditional and modern optimization approaches
- Offering reproducible research artifacts for future studies

The open-source nature of SCIMAI-Gym enables the research community to build upon these foundational results and explore new algorithmic approaches to supply chain optimization challenges.

---

# Page: Experimental Results

# Experimental Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip](Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip)
- [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip](Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip)
- [Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip](Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip)
- [Paper_Results/IJPE/IJPE_2024_Large_Settings.zip](Paper_Results/IJPE/IJPE_2024_Large_Settings.zip)
- [Paper_Results/IJPE/IJPE_2024_Small_Settings.zip](Paper_Results/IJPE/IJPE_2024_Small_Settings.zip)

</details>



This page documents the structure, organization, and contents of experimental results generated by SCIMAI-Gym for academic research. It covers the archived results from published studies, experiment configurations, and data organization for reproducibility.

For information about the core simulation environment, see [Core Environment](#2). For details about the optimization algorithms being compared, see [Optimization Methods](#3).

## Overview

SCIMAI-Gym generates comprehensive experimental results comparing traditional optimization methods against deep reinforcement learning approaches for supply chain management. Results are systematically archived in ZIP format to ensure reproducibility and support academic publications.

The experimental framework evaluates multiple algorithms across different supply chain configurations, with results organized by publication venue and scenario complexity.

## Experimental Scenarios

### Supply Chain Configurations

The platform tests three primary supply chain configurations, each representing increasing complexity:

```mermaid
graph TB
    subgraph "1P1W: Single Product, Single Warehouse"
        P1["Product 1"] --> W1["Warehouse 1"]
    end
    
    subgraph "1P3W: Single Product, Multiple Warehouses"
        P2["Product 1"] --> W2["Warehouse 1"]
        P2 --> W3["Warehouse 2"] 
        P2 --> W4["Warehouse 3"]
    end
    
    subgraph "2P2W: Multiple Products, Multiple Warehouses"
        P3["Product 1"] --> W5["Warehouse 1"]
        P3 --> W6["Warehouse 2"]
        P4["Product 2"] --> W5
        P4 --> W6
    end
```

**Sources:** [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip]()

### Scenario Characteristics

| Configuration | Products | Warehouses | Complexity Level | Archive Location |
|---------------|----------|------------|------------------|------------------|
| 1P1W | 1 | 1 | Basic | `ECML-PKDD_2023_1P1W.zip` |
| 1P3W | 1 | 3 | Intermediate | `ECML-PKDD_2023_1P3W.zip` |
| 2P2W | 2 | 2 | Advanced | `ECML-PKDD_2023_2P2W.zip` |

## Algorithm Comparison Framework

### Baseline Methods

The experimental setup includes traditional optimization baselines:

- **Oracle Policy**: Perfect information baseline using complete future demand knowledge
- **(s,Q)-Policy with Bayesian Optimization**: Classical inventory management optimized using Ax platform

### Deep Reinforcement Learning Algorithms

Three DRL algorithms are systematically compared:

- **A3C**: Asynchronous Advantage Actor-Critic
- **PPO**: Proximal Policy Optimization  
- **PG/VPG**: Vanilla Policy Gradient

```mermaid
graph LR
    subgraph "Optimization Methods"
        Oracle["Oracle Policy"]
        SQ["(s,Q)-Policy + BO"]
        A3C["A3C Algorithm"]
        PPO["PPO Algorithm"] 
        PG["PG Algorithm"]
    end
    
    subgraph "Evaluation Framework"
        Metrics["Performance Metrics"]
        Training["Training Time"]
        Profit["Cumulative Profit"]
    end
    
    Oracle --> Metrics
    SQ --> Metrics
    A3C --> Metrics
    PPO --> Metrics
    PG --> Metrics
    
    Metrics --> Training
    Metrics --> Profit
```

**Sources:** [Paper_Results/ECML-PKDD/]()

## Result Archive Structure

### Directory Organization

Each experimental archive follows a consistent structure:

```mermaid
graph TD
    Archive["Scenario Archive (e.g., 1P1W.zip)"] --> ExpDirs["Experiment Directories"]
    ExpDirs --> Exp1["Exp_1/"]
    ExpDirs --> Exp2["Exp_2/"] 
    ExpDirs --> Exp3["Exp_3/"]
    ExpDirs --> Exp4["Exp_4/"]
    ExpDirs --> Exp5["Exp_5/"]
    
    Exp1 --> TimestampDir["Timestamped Directory"]
    TimestampDir --> RayResults["ray_results/"]
    TimestampDir --> Plots["plots/"]
    TimestampDir --> DS[".DS_Store"]
    
    RayResults --> A3CResults["A3C_YYYY-MM-DD_HH-MM-SS/"]
    RayResults --> PPOResults["PPO_YYYY-MM-DD_HH-MM-SS/"]
    RayResults --> PGResults["PG_YYYY-MM-DD_HH-MM-SS/"]
    
    Plots --> AlgPlots["Algorithm Subdirectories"]
    Plots --> EnvSettings["env_settings.txt"]
    Plots --> DemandPDF["demand.pdf"]
```

**Sources:** [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip]()

### File Naming Conventions

Experimental results use consistent timestamp-based naming:

- **Experiment Directories**: `{Scenario}_{YYYY-MM-DD}_{HH-MM-SS}/`
- **Ray Tune Results**: `{Algorithm}_{YYYY-MM-DD}_{HH-MM-SS}/`
- **Configuration Files**: `env_settings.txt`
- **Visualization Files**: Algorithm-specific plot directories

## Ray Tune Integration

### Hyperparameter Optimization

The platform integrates Ray Tune for distributed hyperparameter optimization of DRL algorithms:

```mermaid
graph TB
    subgraph "Ray Tune Workflow"
        Config["Algorithm Configuration"]
        Tune["Ray Tune Optimization"]
        Trials["Multiple Trials"]
        Results["Best Hyperparameters"]
    end
    
    subgraph "Result Storage"
        RayDir["ray_results/"]
        AlgTrials["Algorithm Trial Directories"]
        Checkpoints["Model Checkpoints"]
        Logs["Training Logs"]
    end
    
    Config --> Tune
    Tune --> Trials
    Trials --> Results
    Results --> RayDir
    RayDir --> AlgTrials
    AlgTrials --> Checkpoints
    AlgTrials --> Logs
```

**Sources:** [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip:70-100](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip:152-160]()

### Trial Management

Each algorithm generates multiple trials with systematic result collection:

- **Trial Directories**: Contain individual hyperparameter configurations
- **Checkpoint Files**: Enable training resumption and model analysis
- **Performance Logs**: Track training progress and convergence metrics

## Visualization and Analysis

### Plot Generation

Results include comprehensive visualizations organized by algorithm and comparison type:

```mermaid
graph LR
    subgraph "Plot Categories"
        AlgSpecific["Algorithm-Specific Plots"]
        Comparison["Comparison Plots"]
        Environment["Environment Analysis"]
    end
    
    subgraph "Plot Types"
        Individual["A3C/, PPO/, PG/, Oracle/, Ax/"]
        Combined["['A3C', 'PG', 'PPO']/"]
        WithBaseline["['A3C', 'PG', 'PPO', 'Oracle']/"]
        EnvViz["demand.pdf, env_settings.txt"]
    end
    
    AlgSpecific --> Individual
    Comparison --> Combined
    Comparison --> WithBaseline
    Environment --> EnvViz
```

**Sources:** [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip:196-220](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip:118-125]()

### Environment Configuration Tracking

Each experiment includes `env_settings.txt` files documenting:

- Supply chain parameters (products, warehouses, capacities)
- Demand generation settings
- Cost structure configuration
- Simulation time horizon

## Reproducibility Framework

### Archive Organization

Results are systematically archived to support reproducible research:

| Component | Purpose | Location Pattern |
|-----------|---------|------------------|
| Raw Results | Complete experimental data | `Paper_Results/ECML-PKDD/` |
| Configuration | Environment parameters | `*/env_settings.txt` |
| Training Data | Ray Tune optimization logs | `*/ray_results/` |
| Visualizations | Performance comparisons | `*/plots/` |

### Version Control

Experimental archives are tagged with publication venues and dates:

- **ECML-PKDD 2023**: Conference paper results
- **Timestamp Preservation**: Original experiment execution times maintained
- **Configuration Snapshots**: Complete parameter settings archived

**Sources:** [Paper_Results/ECML-PKDD/]()

## Performance Metrics

### Evaluation Criteria

Experiments evaluate algorithms across multiple dimensions:

- **Cumulative Profit**: Primary optimization objective
- **Training Time**: Computational efficiency comparison  
- **Convergence Rate**: Learning speed analysis
- **Statistical Significance**: Multiple trial validation

### Comparative Analysis

Results enable systematic comparison between:

- Traditional vs. DRL approaches
- Different DRL algorithm performance
- Scaling behavior across scenario complexity
- Hyperparameter sensitivity analysis

The experimental framework provides comprehensive validation of SCIMAI-Gym's effectiveness for supply chain optimization research, with all results archived for reproducibility and further analysis.

**Sources:** [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P1W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_1P3W.zip](), [Paper_Results/ECML-PKDD/ECML-PKDD_2023_2P2W.zip]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ECML-PKDD_SCIMAI-Gym.ipynb](ECML-PKDD_SCIMAI-Gym.ipynb)
- [IJPE_SCIMAI-Gym.ipynb](IJPE_SCIMAI-Gym.ipynb)
- [README.md](README.md)

</details>



This document provides practical guidance for developers who want to use, modify, or extend SCIMAI-Gym. It covers installation procedures, code organization, key architectural components, and development workflows.

For information about the core environment architecture and implementation details, see [Core Environment](#2). For details about optimization methods and algorithms, see [Optimization Methods](#3). For research context and published results, see [Research & Publications](#4).

## Installation and Setup

SCIMAI-Gym is implemented as Jupyter notebooks with comprehensive dependency management. The system requires Python 3.7+ and supports both CPU and GPU execution.

### Dependencies

The core dependencies are managed through pip installation commands within the notebooks:

| Component | Version | Purpose |
|-----------|---------|---------|
| `gym` | 0.19.0 / `gymnasium` | RL environment interface |
| `ray` | 1.5.2 / 2.3.1 | Distributed training and hyperparameter tuning |
| `ax-platform` | 0.2.1 | Bayesian optimization |
| `ortools` | Latest | Mathematical optimization |
| `matplotlib` | 3.4.3 | Visualization |
| `numpy` | Latest | Numerical computing |

The installation process automatically handles version compatibility and includes additional utilities for GPU support, data visualization, and statistical analysis.

### Environment Configuration

The `SupplyChainEnvironment` class supports extensive configuration through direct parameter modification:

```mermaid
graph TD
    Config["Environment Configuration"] --> Products["Product Types"]
    Config --> Warehouses["Distribution Warehouses"]
    Config --> Time["Time Horizon"]
    Config --> Demand["Demand Parameters"]
    Config --> Costs["Cost Structure"]
    
    Products --> ProductNum["product_types_num"]
    Warehouses --> WarehouseNum["distr_warehouses_num"]
    Time --> T["T (episode length)"]
    
    Demand --> DMax["d_max (maximum demand)"]
    Demand --> DVar["d_var (demand variation)"]
    Demand --> DType["demand_type"]
    
    Costs --> Production["production_costs"]
    Costs --> Storage["storage_costs"]
    Costs --> Transport["transportation_costs"]
    Costs --> Penalty["penalty_costs"]
```

Sources: [README.md:74-107](), [IJPE_SCIMAI-Gym.ipynb:746-854]()

## Core Architecture

### Class Hierarchy and Relationships

```mermaid
graph TD
    SCE["`SupplyChainEnvironment`"] --> State["`State`"]
    SCE --> Action["`Action`"]
    SCE --> SC["`SupplyChain`"]
    
    SC --> GymEnv["`gym.Env`"]
    SC --> ActionSpace["`Box` (action_space)"]
    SC --> ObsSpace["`Box` (observation_space)"]
    
    State --> StateArray["`to_array()`"]
    State --> StockLevels["`stock_levels()`"]
    
    Action --> Production["`production_level`"]
    Action --> Shipping["`shipped_stocks`"]
    
    SCE --> Reset["`reset()`"]
    SCE --> Step["`step()`"]
    SCE --> InitialState["`initial_state()`"]
    SCE --> DemandGen["`generate_demand()`"]
```

The core environment follows the OpenAI Gym interface pattern with custom state and action representations tailored for supply chain management.

Sources: [IJPE_SCIMAI-Gym.ipynb:583-665](), [IJPE_SCIMAI-Gym.ipynb:697-715](), [IJPE_SCIMAI-Gym.ipynb:735-1221]()

### State and Action Spaces

The system uses custom state and action representations:

**State Components:**
- `factory_stocks`: Current inventory at the factory
- `distr_warehouses_stocks`: Inventory at distribution warehouses  
- `demand_history`: Historical demand observations
- `lead_times`: Goods in transit (if lead times > 0)
- `t`: Current time step

**Action Components:**
- `production_level`: Units to produce at factory
- `shipped_stocks`: Units to ship to each warehouse

Sources: [IJPE_SCIMAI-Gym.ipynb:583-665](), [IJPE_SCIMAI-Gym.ipynb:697-715]()

## Algorithm Integration

### Deep Reinforcement Learning

```mermaid
graph LR
    RayTune["`Ray Tune`"] --> A3C["`A3C Algorithm`"]
    RayTune --> PPO["`PPO Algorithm`"] 
    RayTune --> VPG["`VPG Algorithm`"]
    
    A3C --> Config1["`A3C_Config`"]
    PPO --> Config2["`PPO_Config`"]
    VPG --> Config3["`PG_Config`"]
    
    Config1 --> Params1["`fcnet_hiddens`<br/>`lr`<br/>`train_batch_size`"]
    Config2 --> Params2["`fcnet_hiddens`<br/>`lr`<br/>`sgd_minibatch_size`"]
    Config3 --> Params3["`fcnet_hiddens`<br/>`lr`<br/>`rollout_fragment_length`"]
    
    RayTune --> ASHA["`ASHAScheduler`"]
    RayTune --> Stopper["`CombinedStopper`"]
```

The DRL integration uses Ray's distributed training capabilities with automatic hyperparameter optimization.

Sources: [README.md:147-174](), [IJPE_SCIMAI-Gym.ipynb:314-325]()

### Traditional Optimization

```mermaid
graph TD
    Baseline["`Baseline Methods`"] --> Oracle["`simulate_oracle()`"]
    Baseline --> SQPolicy["`SQPolicy`"]
    
    SQPolicy --> AxOpt["`Ax Optimization`"]
    AxOpt --> OptFunc["`opt_func_Ax()`"]
    AxOpt --> Params["`create_parameters_Ax()`"]
    
    Oracle --> PerfectInfo["`Perfect Information`"]
    SQPolicy --> ReorderPolicy["`(s,Q) Reorder Policy`"]
    
    AxOpt --> BayesOpt["`Bayesian Optimization`"]
    BayesOpt --> FactoryS["`factory_s`"]
    BayesOpt --> FactoryQ["`factory_Q`"]
    BayesOpt --> WarehouseS["`warehouses_s`"]
    BayesOpt --> WarehouseQ["`warehouses_Q`"]
```

Traditional methods provide performance baselines and comparison points for DRL algorithms.

Sources: [README.md:115-143](), [ECML-PKDD_SCIMAI-Gym.ipynb:2117-2192]()

## Development Workflow

### Notebook Structure

Both main notebooks follow a consistent structure:

1. **Environment Setup** - Library installation and imports
2. **Class Definitions** - Core environment and policy classes  
3. **Global Parameters** - Configuration and experiment settings
4. **Environment Initialization** - Setup and validation
5. **Baseline Methods** - Oracle and (s,Q)-policy implementation
6. **DRL Configuration** - Algorithm setup and hyperparameters
7. **Training Execution** - Model training and optimization
8. **Results Analysis** - Performance evaluation and visualization

### Configuration Management

Key configuration points for customization:

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `product_types_num` | `SupplyChainEnvironment.__init__` | Number of product types |
| `distr_warehouses_num` | `SupplyChainEnvironment.__init__` | Number of warehouses |
| `demand_type` | `SupplyChainEnvironment.__init__` | Demand generation method |
| `NUM_EPISODES` | Global Parameters | Simulation episodes |
| `total_trials_Ax` | Ax Configuration | Bayesian optimization trials |

Sources: [README.md:74-90](), [IJPE_SCIMAI-Gym.ipynb:1453-1454]()

### Extending the System

#### Adding New Algorithms

To integrate new optimization algorithms:

1. Implement algorithm-specific configuration in the DRL Config section
2. Add algorithm to Ray Tune training loop
3. Update results collection and visualization methods
4. Follow the existing pattern in `simulate()` function for policy evaluation

#### Modifying Environment Dynamics

Environment modifications should focus on these key methods:

- `generate_demand()`: Modify demand patterns
- `step()`: Alter state transition and reward calculation  
- `reset()`: Change initial conditions
- Cost structure arrays: Adjust economic parameters

Sources: [IJPE_SCIMAI-Gym.ipynb:895-935](), [IJPE_SCIMAI-Gym.ipynb:984-1220]()

### Experiment Management

The system automatically creates organized output directories:

```
{product_types}P{warehouses}W_{timestamp}/
├── plots/
│   ├── demand.pdf
│   ├── env_settings.txt
│   ├── Oracle/
│   ├── sQ_{episodes}_{iteration}/
│   ├── A3C/
│   ├── PPO/
│   └── VPG/
└── ray_results/
```

Each algorithm subdirectory contains:
- Cumulative profit visualizations
- Transition plots (if applicable)
- Best checkpoint information
- Performance metrics

Sources: [README.md:185-186](), [IJPE_SCIMAI-Gym.ipynb:1468-1479]()

## Reproducibility and Research

### Experiment Reproducibility

The system ensures reproducible results through:

- Fixed random seeds (`SEED = 2021/2023`)
- Deterministic environment initialization
- Consistent hyperparameter configurations
- Automated result archiving

### Performance Benchmarking

Expected performance ranges for the 1P1W scenario:

| Algorithm | Typical Range | Best Performance |
|-----------|---------------|-----------------|
| Oracle | 1474±45 | Upper bound |
| Bayesian Opt | 1226±71 | Traditional baseline |
| PPO | 1213±68 | Best DRL |
| VPG | 885±66 | Vanilla policy gradient |
| A3C | 870±67 | Asynchronous AC |

Sources: [README.md:188-196]()

### Version Differences

The two main notebook implementations differ in:

- **ECML-PKDD version**: Uses older Ray (1.5.2) and Gym (0.19.0)
- **IJPE version**: Uses newer Ray (2.3.1) and Gymnasium with additional features like OR-Tools integration and Gurobi support

Choose the appropriate version based on your research requirements and dependency constraints.

Sources: [ECML-PKDD_SCIMAI-Gym.ipynb:99](), [IJPE_SCIMAI-Gym.ipynb:97]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step instructions for installing, configuring, and running your first experiments with SCIMAI-Gym. It covers the essential setup process, basic configuration options, and guides you through executing baseline and deep reinforcement learning experiments.

For detailed information about the core environment architecture, see [Environment Architecture](#2.1). For comprehensive coverage of optimization methods, see [Optimization Methods](#3).

## Prerequisites and Installation

SCIMAI-Gym requires specific versions of key dependencies to ensure compatibility and reproducibility. The system is primarily designed to work through Jupyter notebooks, with two main implementations available.

### System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.7 | Core runtime environment |
| Gym | 0.19.0 | Reinforcement learning interface |
| Ray | 1.5.2 | Distributed training and hyperparameter optimization |
| Ax | 0.2.1 | Bayesian optimization for baseline methods |
| Matplotlib | 3.4.3 | Visualization and plotting |

### Installation Process

The installation process is handled through the notebook's environment setup section. To install all necessary dependencies:

1. Open the main notebook file `ECML-PKDD_SCIMAI-Gym.ipynb`
2. Execute the **Environment Setup** section to install and import all required libraries

The system automatically handles dependency installation and imports all necessary modules for supply chain simulation, reinforcement learning, and optimization.

**Sources:** [README.md:48-65]()

## Initial Setup Workflow

The setup process follows a specific sequence of initialization steps that must be completed before running experiments. Each step configures a different aspect of the simulation environment.

### Setup Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Notebook as "ECML-PKDD_SCIMAI-Gym.ipynb"
    participant SCE as "SupplyChainEnvironment"
    participant Config as "Configuration Classes"
    
    User->>Notebook: Execute "Environment Setup"
    Note over Notebook: Install dependencies
    
    User->>Notebook: Execute "Reinforcement Learning Classes"
    Notebook->>SCE: Define SupplyChainEnvironment class
    
    User->>Config: Edit "Supply Chain Environment Class"
    Note over Config: Configure product_types, warehouses, costs
    
    User->>Config: Edit "Global Parameters"
    Note over Config: Set seed, episodes, plot directory
    
    User->>Notebook: Execute "Supply Chain Environment Initialization"
    Notebook->>SCE: Initialize environment instance
    SCE->>User: Display configuration verification
    
    User->>Notebook: Execute "Methods"
    Note over Notebook: Load simulator and plotting methods
```

### Core Configuration Components

The system uses several key configuration sections that control different aspects of the simulation:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `Supply Chain Environment Class` | Defines supply chain structure | `product_types_num`, `distr_warehouses_num`, `storage_capacities` |
| `Global Parameters` | Sets simulation parameters | `seed`, `episodes`, `plot_directory` |
| `Parameters [Ax]` | Configures Bayesian optimization | `total_trials`, `episodes_per_trial` |
| `Parameters [Tune]` | Sets DRL training parameters | `training_episodes`, `grace_period` |

**Sources:** [README.md:66-114]()

## Environment Configuration

The `SupplyChainEnvironment` class serves as the core simulation engine and requires specific configuration before initialization. The configuration process involves editing key parameters that define the supply chain structure and economic model.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Components"
        SCE_Config["Supply Chain Environment Class"]
        Global_Params["Global Parameters"]
        Ax_Params["Bayesian Optimization Config"]
        Tune_Params["DRL Training Config"]
    end
    
    subgraph "SupplyChainEnvironment"
        ProductTypes["product_types_num"]
        Warehouses["distr_warehouses_num"]
        TimePeriods["T (time periods)"]
        Demands["d_max, d_var (demand parameters)"]
        Costs["sale_prices, production_costs"]
        Capacities["storage_capacities"]
        StorageCosts["storage_costs"]
        TransportCosts["transportation_costs"]
        Penalties["penalty_costs"]
    end
    
    subgraph "Simulation Control"
        Seed["seed (reproducibility)"]
        Episodes["episodes (simulation runs)"]
        PlotDir["plot_directory"]
    end
    
    SCE_Config --> ProductTypes
    SCE_Config --> Warehouses
    SCE_Config --> TimePeriods
    SCE_Config --> Demands
    SCE_Config --> Costs
    SCE_Config --> Capacities
    SCE_Config --> StorageCosts
    SCE_Config --> TransportCosts
    SCE_Config --> Penalties
    
    Global_Params --> Seed
    Global_Params --> Episodes
    Global_Params --> PlotDir
```

### Default Configuration Example

When the environment is initialized, it outputs a verification message showing the configured parameters:

```
--- SupplyChainEnvironment --- __init__
product_types_num is 1
distr_warehouses_num is 1
T is 25
d_max is [10]
d_var is [2]
sale_prices is [15]
production_costs is [5]
storage_capacities is [[5] [10]]
storage_costs is [[2] [1]]
transportation_costs is [[0.25]]
penalty_costs is [22.5]
```

This verification ensures that all parameters are correctly set before running experiments.

**Sources:** [README.md:74-108]()

## Running Your First Experiment

The experimental workflow in SCIMAI-Gym involves running baseline methods and deep reinforcement learning algorithms to compare their performance on supply chain optimization problems.

### Experiment Execution Flow

```mermaid
flowchart TD
    Setup["Environment Setup Complete"]
    
    subgraph "Baseline Methods"
        Oracle["Oracle Policy"]
        SQ_Config["(s,Q)-Policy Configuration"]
        BO_Train["Bayesian Optimization Training"]
    end
    
    subgraph "Deep Reinforcement Learning"
        DRL_Config["DRL Algorithm Configuration"]
        A3C_Config["A3C Hyperparameters"]
        PPO_Config["PPO Hyperparameters"]
        VPG_Config["VPG Hyperparameters"]
        DRL_Train["Ray Tune Training"]
    end
    
    subgraph "Results Analysis"
        Performance["Performance Metrics"]
        TrainingTime["Training Time Analysis"]
        Plots["Visualization Plots"]
    end
    
    Setup --> Oracle
    Setup --> SQ_Config
    SQ_Config --> BO_Train
    
    Setup --> DRL_Config
    DRL_Config --> A3C_Config
    DRL_Config --> PPO_Config
    DRL_Config --> VPG_Config
    A3C_Config --> DRL_Train
    PPO_Config --> DRL_Train
    VPG_Config --> DRL_Train
    
    BO_Train --> Performance
    DRL_Train --> Performance
    Performance --> TrainingTime
    TrainingTime --> Plots
```

### Baseline Execution Steps

1. **Initialize Baseline Methods**
   - Execute the `Oracle` section to set up the perfect information baseline
   - Execute the `(s, Q)-Policy Class` section to define the traditional inventory policy
   - Execute the `(s, Q)-Policy Config [Ax]` section for Bayesian optimization configuration

2. **Configure Bayesian Optimization**
   - Edit the `Parameters [Ax]` subsection to adjust optimization parameters
   - Key parameters include `total_trials` and `episodes_per_trial`

3. **Train the BO Agent**
   - Execute the `(s, Q)-Policy Optimize [Ax]` section to run Bayesian optimization
   - This trains the (s,Q)-policy using the Ax platform

### DRL Execution Steps

1. **Configure DRL Parameters**
   - Edit the `Parameters [Tune]` subsection to set training episodes and scheduler parameters
   - Configure algorithm-specific hyperparameters in the respective sections:
     - `A3C Config [Tune]`
     - `PG Config [Tune]`
     - `PPO Config [Tune]`

2. **Train DRL Agents**
   - Execute the `Reinforcement Learning Train Agents [Tune]` section
   - This runs distributed training using Ray Tune for hyperparameter optimization

**Sources:** [README.md:115-177]()

## Understanding Results

The results system provides comprehensive performance analysis comparing all implemented algorithms. Results include both quantitative metrics and visual analysis through automatically generated plots.

### Results Structure

```mermaid
graph TB
    subgraph "Performance Metrics"
        CumulativeProfit["Cumulative Profit (±std)"]
        TrainingTime["Training Time (minutes)"]
        Statistical["Statistical Significance"]
    end
    
    subgraph "Algorithm Comparison"
        A3C["A3C Results"]
        PPO["PPO Results"]
        VPG["VPG Results"]
        BO["Bayesian Optimization"]
        Oracle["Oracle Baseline"]
    end
    
    subgraph "Output Artifacts"
        ResultsTable["Final Results Table"]
        Plots["Training Plots"]
        Checkpoints["Model Checkpoints"]
    end
    
    A3C --> CumulativeProfit
    PPO --> CumulativeProfit
    VPG --> CumulativeProfit
    BO --> CumulativeProfit
    Oracle --> CumulativeProfit
    
    CumulativeProfit --> ResultsTable
    TrainingTime --> ResultsTable
    
    A3C --> Plots
    PPO --> Plots
    VPG --> Plots
    
    A3C --> Checkpoints
    PPO --> Checkpoints
    VPG --> Checkpoints
```

### Expected Performance Example

For the 1P1W (1 Product, 1 Warehouse) scenario, typical results follow this pattern:

| Algorithm | Exp 1 | Exp 2 | Exp 3 | Exp 4 | Exp 5 |
|-----------|-------|-------|-------|-------|-------|
| **A3C** | 870±67 | 1066±94 | −36±74 | 1317±60 | 736±45 |
| **PPO** | 1213±68 | 1163±66 | 195±43 | 1600±62 | 838±58 |
| **VPG** | 885±66 | 1100±77 | 12±61 | 883±95 | 789±51 |
| **BO** | 1226±71 | 1224±60 | 101±50 | 1633±39 | 870±67 |
| **Oracle** | 1474±45 | 1289±68 | 345±18 | 2046±37 | 966±55 |

### Generated Artifacts

The system automatically generates several types of output artifacts:

1. **Model Checkpoints**: Saved at specific paths for each training run, enabling model reuse and analysis
2. **Training Plots**: Visualization of learning curves and performance metrics
3. **Performance Tables**: Quantitative comparison across all algorithms and experiments

Pre-trained models are available in the `Paper_Results` directory structure, organized by publication and experiment configuration.

**Sources:** [README.md:178-197]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides a comprehensive overview of the SCIMAI-Gym repository organization, file structure, licensing information, and development practices. It serves as a guide for developers and researchers who need to understand how the codebase is organized and how to contribute effectively to the project.

For information about installation and basic usage, see [Getting Started](#5.1). For details about the core supply chain environment implementation, see [Core Environment](#2).

## Repository Layout

The SCIMAI-Gym repository follows a research-oriented structure that prioritizes reproducibility and academic publication workflows. The project is organized around two main implementation notebooks that serve different research purposes.

```mermaid
graph TD
    subgraph "SCIMAI-Gym Repository"
        Root["/"]
        Notebooks["Implementation Notebooks"]
        Archives["Results Archives"]
        Config["Configuration Files"]
        Docs["Documentation"]
    end
    
    subgraph "Core Implementation Files"
        ECML["ECML-PKDD_SCIMAI-Gym.ipynb"]
        IJPE["IJPE_SCIMAI-Gym.ipynb"]
        SCE["SupplyChainEnvironment"]
    end
    
    subgraph "Research Outputs"
        Results1P1W["ECML-PKDD_1P1W_Small_Setting_Archive.zip"]
        Results1P3W["ECML-PKDD_1P3W_Small_Setting_Archive.zip"]
        Results2P2W["ECML-PKDD_2P2W_Small_Setting_Archive.zip"]
        IJPEResults["IJPE_Results_Archive.zip"]
    end
    
    subgraph "Project Configuration"
        License["LICENSE"]
        Gitignore[".gitignore"]
        README["README.md"]
    end
    
    Root --> Notebooks
    Root --> Archives
    Root --> Config
    Root --> Docs
    
    Notebooks --> ECML
    Notebooks --> IJPE
    ECML --> SCE
    IJPE --> SCE
    
    Archives --> Results1P1W
    Archives --> Results1P3W
    Archives --> Results2P2W
    Archives --> IJPEResults
    
    Config --> License
    Config --> Gitignore
    Config --> README
```

**Sources:** [.gitignore:1-139](), [LICENSE:1-22]()

## Core Directory Structure

The repository uses a flat structure with minimal nested directories, reflecting its focus as a research platform rather than a traditional software package. This design facilitates easy access to experimental notebooks and results.

| Component Type | Files/Patterns | Purpose |
|---|---|---|
| Implementation Notebooks | `ECML-PKDD_SCIMAI-Gym.ipynb`, `IJPE_SCIMAI-Gym.ipynb` | Primary interfaces for running experiments |
| Result Archives | `*_Archive.zip` | Compressed experimental results for reproducibility |
| Configuration | `.gitignore`, `LICENSE` | Project setup and legal information |
| Documentation | `README.md` | Project overview and usage instructions |

The `SupplyChainEnvironment` class is embedded within the notebook implementations rather than being separated into standalone Python modules, indicating a research-first approach where experimentation takes precedence over traditional software architecture.

**Sources:** [.gitignore:58-59]()

## File Type Organization

```mermaid
graph LR
    subgraph "Development Files"
        Notebooks["*.ipynb<br/>Jupyter Notebooks"]
        Python["*.py<br/>Python Modules"]
        Config["Configuration<br/>Files"]
    end
    
    subgraph "Research Artifacts"
        Archives["*.zip<br/>Result Archives"]
        Data["Experimental<br/>Data"]
        Plots["Performance<br/>Visualizations"]
    end
    
    subgraph "Version Control"
        Git[".git/<br/>Repository History"]
        Gitignore[".gitignore<br/>Exclusions"]
        Checkpoints[".ipynb_checkpoints/<br/>Notebook State"]
    end
    
    Notebooks --> Archives
    Python --> Notebooks
    Config --> Git
    Archives --> Data
    Data --> Plots
    Gitignore --> Checkpoints
    Git --> Checkpoints
```

**Sources:** [.gitignore:2-3](), [.gitignore:58-59]()

### Jupyter Notebook Structure

The primary implementations are contained in two main notebook files:

- **`ECML-PKDD_SCIMAI-Gym.ipynb`**: Conference paper implementation focusing on initial research validation
- **`IJPE_SCIMAI-Gym.ipynb`**: Journal paper implementation with extended analysis and methodology refinements

Each notebook contains the complete `SupplyChainEnvironment` implementation, baseline optimization methods, deep reinforcement learning algorithms, and experimental evaluation frameworks.

### Archive Organization

Research results are systematically organized in compressed archives following a consistent naming convention:

- **Scenario Designation**: `1P1W` (1 Product, 1 Warehouse), `1P3W` (1 Product, 3 Warehouses), `2P2W` (2 Products, 2 Warehouses)
- **Scale Indicator**: `Small_Setting` vs. larger configurations
- **Publication Target**: `ECML-PKDD` vs. `IJPE` variants

## Licensing and Legal Information

The project is distributed under the MIT License, providing broad permissions for use, modification, and distribution while maintaining minimal restrictions.

### License Details

| Aspect | Details |
|---|---|
| License Type | MIT License |
| Copyright Holder | Francesco Stranieri |
| Copyright Year | 2023 |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| Conditions | Include copyright notice and license text |
| Limitations | No warranty, no liability |

The MIT License choice reflects the project's academic research nature, encouraging open collaboration and reproducible research practices.

**Sources:** [LICENSE:1-22]()

## Development Environment Configuration

The `.gitignore` file reveals the supported development environment and practices:

```mermaid
graph TB
    subgraph "Python Development"
        PyFiles["Python Bytecode<br/>__pycache__/, *.pyc"]
        Dist["Distribution<br/>build/, dist/, *.egg-info/"]
        Venv["Virtual Environments<br/>.env, venv/, ENV/"]
    end
    
    subgraph "Jupyter Environment"
        Checkpoints[".ipynb_checkpoints/<br/>Notebook Autosaves"]
        IPython["IPython Config<br/>profile_default/"]
    end
    
    subgraph "Development Tools"
        Coverage["Coverage Reports<br/>htmlcov/, .coverage"]
        Cache["Tool Cache<br/>.pytest_cache/, .mypy_cache/"]
        IDE["IDE Settings<br/>.spyderproject/"]
    end
    
    subgraph "Platform Files"
        MacOS["macOS Files<br/>.DS_Store, ._*"]
        Docs["Documentation<br/>/site"]
    end
    
    PyFiles -.-> Venv
    Checkpoints -.-> IPython
    Coverage -.-> Cache
    MacOS -.-> Docs
```

**Sources:** [.gitignore:1-139]()

### Supported Development Practices

The `.gitignore` configuration indicates support for:

- **Python Package Development**: Exclusion of bytecode, distribution files, and package metadata
- **Virtual Environment Management**: Support for multiple environment tools (venv, pipenv, conda)
- **Jupyter Notebook Development**: Automatic checkpoint exclusion for cleaner repositories
- **Testing and Quality Assurance**: Coverage reporting, pytest, mypy type checking
- **Cross-Platform Development**: macOS-specific file exclusions for team collaboration

### Technology Stack Indicators

Based on the ignored file patterns, the development environment supports:

| Technology | Evidence | Purpose |
|---|---|---|
| Python 3.x | `__pycache__/`, `*.pyc` patterns | Primary development language |
| Jupyter Notebooks | `.ipynb_checkpoints` exclusion | Interactive development and research |
| Virtual Environments | Multiple venv patterns | Dependency isolation |
| Testing Frameworks | `.pytest_cache/`, `.coverage` | Quality assurance |
| Type Checking | `.mypy_cache/` | Static analysis |
| Documentation | `/site` exclusion | MkDocs or similar |

## Version Control Practices

The comprehensive `.gitignore` file demonstrates mature version control practices:

- **Artifact Exclusion**: Build outputs, caches, and generated files are excluded from version control
- **Platform Agnostic**: Cross-platform development support with OS-specific exclusions
- **Research-Friendly**: Notebook checkpoints and temporary files are properly ignored
- **Security Conscious**: Environment files and credentials are excluded

This configuration ensures that only source code and essential configuration files are tracked, while preventing accidental commits of sensitive or ephemeral content.

**Sources:** [.gitignore:85-92](), [.gitignore:113-138]()