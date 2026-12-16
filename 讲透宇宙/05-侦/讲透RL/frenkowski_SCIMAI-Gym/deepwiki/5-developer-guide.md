<!-- source: DeepWiki mcp.deepwiki.com · repo frenkowski/SCIMAI-Gym · page 5 Developer Guide · fetched 2026-12-07 -->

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

