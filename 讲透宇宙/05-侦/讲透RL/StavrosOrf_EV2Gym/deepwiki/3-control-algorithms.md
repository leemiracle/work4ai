<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 3 Control Algorithms · fetched 2026-12-07 -->

# Control Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [evaluator.py](evaluator.py)

</details>



This page provides an overview of the different types of control algorithms supported by EV2Gym for managing electric vehicle charging operations. EV2Gym supports four main categories of algorithms: heuristic baselines, model predictive control (MPC), reinforcement learning (RL), and optimal solutions using mathematical programming.

For detailed implementation of each algorithm category, see: [Heuristic Baselines](#3.1), [Model Predictive Control](#3.2), [Reinforcement Learning](#3.3), and [Optimal Solutions](#3.4). For information about training and evaluating these algorithms, see [Training and Evaluation](#4).

## Algorithm Categories

EV2Gym organizes control algorithms into four distinct categories, each serving different research and practical applications:

| Category | Purpose | Characteristics | Examples |
|----------|---------|----------------|----------|
| **Heuristic Baselines** | Simple rule-based strategies | Fast execution, interpretable, baseline performance | `RoundRobin`, `ChargeAsFastAsPossible` |
| **Model Predictive Control** | Optimization-based control | Predictive horizon, constraint handling | `eMPC_V2G`, `OCMF_V2G` |
| **Reinforcement Learning** | Data-driven learning agents | Adaptive, model-free, continuous improvement | `PPO`, `SAC`, `DDPG` |
| **Optimal Solutions** | Mathematical programming | Global optimality, benchmark solutions | `V2GProfitMaxOracle`, `PowerTrackingErrorrMin` |

### Algorithm Taxonomy

```mermaid
graph TD
    ALGO["Control Algorithms"]
    
    HEUR["Heuristic Baselines<br/>ev2gym.baselines.heuristics"]
    MPC["Model Predictive Control<br/>ev2gym.baselines.mpc"]
    RL["Reinforcement Learning<br/>ev2gym.rl_agent + Stable Baselines3"]
    OPT["Optimal Solutions<br/>ev2gym.baselines.gurobi_models"]
    
    ALGO --> HEUR
    ALGO --> MPC  
    ALGO --> RL
    ALGO --> OPT
    
    RR["RoundRobin"]
    CAFP["ChargeAsFastAsPossible"] 
    CALP["ChargeAsLateAsPossible"]
    RAND["RandomAgent"]
    
    EMPC_V2G["eMPC_V2G"]
    EMPC_G2V["eMPC_G2V"]
    OCMF_V2G["OCMF_V2G"] 
    OCMF_G2V["OCMF_G2V"]
    
    PPO_ALG["PPO"]
    SAC_ALG["SAC"]
    DDPG_ALG["DDPG"]
    TD3_ALG["TD3"]
    A2C_ALG["A2C"]
    
    V2G_ORACLE["V2GProfitMaxOracle"]
    POWER_TRACK["PowerTrackingErrorrMin"]
    V2G_GB["V2GProfitMaxOracleGB"]
    
    HEUR --> RR
    HEUR --> CAFP
    HEUR --> CALP
    HEUR --> RAND
    
    MPC --> EMPC_V2G
    MPC --> EMPC_G2V
    MPC --> OCMF_V2G
    MPC --> OCMF_G2V
    
    RL --> PPO_ALG
    RL --> SAC_ALG 
    RL --> DDPG_ALG
    RL --> TD3_ALG
    RL --> A2C_ALG
    
    OPT --> V2G_ORACLE
    OPT --> POWER_TRACK
    OPT --> V2G_GB
```

*Sources: [README.md:267-295](), [evaluator.py:115-149]()*

## Algorithm Interface Architecture

All control algorithms in EV2Gym implement a common interface pattern that enables seamless integration with the simulation environment and evaluation framework.

```mermaid
graph TB
    subgraph "EV2Gym Environment Interface"
        ENV_API["EV2Gym Environment<br/>ev2gym_env.EV2Gym"]
        STEP["env.step(actions)"]
        RESET["env.reset()"]
        STATE["Environment State"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "Algorithm Interface Patterns"
        RL_PATTERN["RL Pattern<br/>model.predict(state)"]
        BASELINE_PATTERN["Baseline Pattern<br/>model.get_action(env)"]
    end
    
    subgraph "Concrete Algorithm Classes"
        subgraph "Heuristics"
            RR_CLASS["RoundRobin()"]
            CAFP_CLASS["ChargeAsFastAsPossible()"]
        end
        
        subgraph "MPC Controllers"
            EMPC_CLASS["eMPC_V2G(env, control_horizon)"]
            OCMF_CLASS["OCMF_V2G(env, control_horizon)"]
        end
        
        subgraph "RL Agents"  
            PPO_CLASS["PPO.load(model_path, env)"]
            SAC_CLASS["SAC.load(model_path, env)"]
        end
        
        subgraph "Optimal Solvers"
            ORACLE_CLASS["V2GProfitMaxOracle(env, replay_path)"]
            GUROBI_CLASS["PowerTrackingErrorrMin(env)"]
        end
    end
    
    RL_PATTERN --> PPO_CLASS
    RL_PATTERN --> SAC_CLASS
    
    BASELINE_PATTERN --> RR_CLASS
    BASELINE_PATTERN --> CAFP_CLASS
    BASELINE_PATTERN --> EMPC_CLASS
    BASELINE_PATTERN --> OCMF_CLASS
    BASELINE_PATTERN --> ORACLE_CLASS
    BASELINE_PATTERN --> GUROBI_CLASS
    
    Concrete Algorithm Classes --> ENV_API
    ENV_API --> STATE
    STATE --> Algorithm Interface Patterns
    Algorithm Interface Patterns --> STEP
    STEP --> REWARD
```

*Sources: [evaluator.py:179-262](), [README.md:42-44](), [README.md:64-76]()*

## Algorithm Execution Flow

The evaluation framework in EV2Gym provides a unified execution pattern for all algorithm types, enabling fair comparison and benchmarking.

```mermaid
flowchart TD
    START["Algorithm Evaluation Start"]
    LOAD_CONFIG["Load Configuration<br/>yaml.load(config_file)"]
    
    ALGO_TYPE{"Algorithm Type?"}
    
    RL_INIT["RL Agent Initialization<br/>algorithm.load(model_path, env)"]
    BASELINE_INIT["Baseline Initialization<br/>algorithm(env=env)"]
    MPC_INIT["MPC Initialization<br/>algorithm(env, control_horizon)"]
    
    SIM_LOOP["Simulation Loop<br/>for i in range(simulation_length)"]
    
    RL_ACTION["action = model.predict(state)"]
    BASELINE_ACTION["actions = model.get_action(env)"]
    
    ENV_STEP["new_state, reward, done = env.step(actions)"]
    COLLECT_STATS["Collect Performance Statistics"]
    
    DONE_CHECK{"done?"}
    SAVE_RESULTS["Save Results<br/>CSV, LaTeX, Plots"]
    
    START --> LOAD_CONFIG
    LOAD_CONFIG --> ALGO_TYPE
    
    ALGO_TYPE -->|"PPO, SAC, DDPG, etc."| RL_INIT
    ALGO_TYPE -->|"Heuristics, Oracle"| BASELINE_INIT  
    ALGO_TYPE -->|"eMPC, OCMF"| MPC_INIT
    
    RL_INIT --> SIM_LOOP
    BASELINE_INIT --> SIM_LOOP
    MPC_INIT --> SIM_LOOP
    
    SIM_LOOP --> RL_ACTION
    SIM_LOOP --> BASELINE_ACTION
    
    RL_ACTION --> ENV_STEP
    BASELINE_ACTION --> ENV_STEP
    
    ENV_STEP --> COLLECT_STATS
    COLLECT_STATS --> DONE_CHECK
    
    DONE_CHECK -->|"No"| SIM_LOOP
    DONE_CHECK -->|"Yes"| SAVE_RESULTS
```

*Sources: [evaluator.py:166-299](), [evaluator.py:248-262]()*

## Performance Metrics

EV2Gym collects comprehensive performance metrics for all algorithms to enable detailed analysis and comparison:

| Metric Category | Metrics | Purpose |
|-----------------|---------|---------|
| **Energy Management** | `total_energy_charged`, `total_energy_discharged` | Track energy flow |
| **Economic** | `total_profits`, `average_user_satisfaction` | Financial performance |
| **Grid Compliance** | `power_tracker_violation`, `tracking_error` | Grid stability |
| **System Performance** | `total_transformer_overload`, `battery_degradation` | Infrastructure impact |
| **Execution** | `time`, `total_reward` | Computational efficiency |

*Sources: [evaluator.py:267-287]()*

## Configuration Integration

Control algorithms integrate with EV2Gym's configuration system to support different scenarios and use cases:

```mermaid
graph LR
    CONFIG["YAML Configuration Files"]
    
    V2G_PROFIT["V2GProfitMax.yaml<br/>reward: profit_maximization<br/>state: V2G_profit_max"]
    PUBLIC_PST["PublicPST.yaml<br/>reward: SquaredTrackingErrorReward<br/>state: PublicPST"] 
    V2G_LOADS["V2GProfitPlusLoads.yaml<br/>reward: ProfitMax_TrPenalty_UserIncentives<br/>state: V2G_profit_max_loads"]
    
    ALGO_SELECT["Algorithm Selection<br/>evaluator.py algorithms list"]
    REWARD_FUNC["Reward Function Mapping<br/>Lines 74-91"]
    STATE_FUNC["State Function Mapping<br/>Lines 74-91"]
    
    CONFIG --> V2G_PROFIT
    CONFIG --> PUBLIC_PST
    CONFIG --> V2G_LOADS
    
    V2G_PROFIT --> REWARD_FUNC
    PUBLIC_PST --> REWARD_FUNC  
    V2G_LOADS --> REWARD_FUNC
    
    V2G_PROFIT --> STATE_FUNC
    PUBLIC_PST --> STATE_FUNC
    V2G_LOADS --> STATE_FUNC
    
    REWARD_FUNC --> ALGO_SELECT
    STATE_FUNC --> ALGO_SELECT
```

*Sources: [evaluator.py:74-91](), [README.md:287-291]()*

---

