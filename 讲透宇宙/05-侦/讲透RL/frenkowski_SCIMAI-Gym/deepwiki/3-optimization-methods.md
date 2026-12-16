<!-- source: DeepWiki mcp.deepwiki.com · repo frenkowski/SCIMAI-Gym · page 3 Optimization Methods · fetched 2026-12-07 -->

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

