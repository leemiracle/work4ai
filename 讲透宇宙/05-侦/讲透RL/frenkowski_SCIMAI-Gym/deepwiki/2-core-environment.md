<!-- source: DeepWiki mcp.deepwiki.com · repo frenkowski/SCIMAI-Gym · page 2 Core Environment · fetched 2026-12-07 -->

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

