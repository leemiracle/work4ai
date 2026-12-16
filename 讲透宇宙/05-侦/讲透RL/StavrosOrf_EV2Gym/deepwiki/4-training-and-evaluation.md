<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 4 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ev2gym/scripts/create_eval_replays.py](ev2gym/scripts/create_eval_replays.py)
- [ev2gym/scripts/generate_trajectories.py](ev2gym/scripts/generate_trajectories.py)
- [evaluator.py](evaluator.py)
- [train_stable_baselines.py](train_stable_baselines.py)

</details>



## Purpose and Scope

This document covers the training and evaluation systems in EV2Gym, which enable users to train reinforcement learning agents and compare the performance of different control algorithms. The training system provides integration with Stable Baselines 3 for RL agent development, while the evaluation framework allows systematic comparison of heuristic baselines, model predictive control methods, optimal solutions, and trained RL agents.

For information about the core simulation environment, see [EV2Gym Environment](#2.1). For details about specific control algorithms, see [Control Algorithms](#3).

## Training System Architecture

The training system centers around Stable Baselines 3 integration and supports multiple RL algorithms with configurable reward functions and state representations.

### Training Process Flow

```mermaid
flowchart TD
    CONFIG["Configuration File<br/>(YAML)"] --> PARAMS["Parse Parameters<br/>algorithm, config_file, train_steps"]
    PARAMS --> REWARD_STATE["Select Functions<br/>reward_function, state_function"]
    
    REWARD_STATE --> ENV_REG["Register Gymnasium Environment<br/>gym.envs.register('evs-v0')"]
    ENV_REG --> ENV_CREATE["Create Environment<br/>gym.make('evs-v0')"]
    
    ENV_CREATE --> ALGO_INIT["Initialize Algorithm<br/>PPO, SAC, DDPG, etc."]
    ALGO_INIT --> CALLBACKS["Setup Callbacks<br/>WandbCallback, EvalCallback"]
    
    CALLBACKS --> TRAIN["Training Loop<br/>model.learn(total_timesteps)"]
    TRAIN --> SAVE["Save Model<br/>best_model.zip, last_model.zip"]
    
    SAVE --> TEST["Test Evaluation<br/>96*100 episodes"]
    TEST --> METRICS["Log Performance Metrics<br/>to Wandb"]
```

**Sources:** [train_stable_baselines.py:1-194]()

### Supported RL Algorithms

The training system supports multiple RL algorithms through Stable Baselines 3 integration:

| Algorithm | Class | Policy Type | Notes |
|-----------|-------|-------------|--------|
| PPO | `PPO` | `MlpPolicy` | Default stable algorithm |
| SAC | `SAC` | `MlpPolicy` | Off-policy actor-critic |
| DDPG | `DDPG` | `MlpPolicy` | Deterministic policy gradient |
| TD3 | `TD3` | `MlpPolicy` | Twin delayed DDPG |
| A2C | `A2C` | `MlpPolicy` | Advantage actor-critic |
| TQC | `TQC` | `MlpPolicy` | Truncated quantile critic |
| TRPO | `TRPO` | `MlpPolicy` | Trust region policy optimization |
| ARS | `ARS` | `MlpPolicy` | Augmented random search |
| RecurrentPPO | `RecurrentPPO` | `MlpLstmPolicy` | LSTM-based PPO |

**Sources:** [train_stable_baselines.py:89-124]()

### Configuration and State/Reward Functions

The training system automatically selects appropriate state and reward functions based on the configuration file:

```mermaid
graph TD
    CONFIG_FILE["Configuration File"] --> SCENARIO_CHECK["Scenario Detection"]
    
    SCENARIO_CHECK --> V2G_PROFIT["V2GProfitMax.yaml"]
    SCENARIO_CHECK --> PUBLIC_PST["PublicPST.yaml"] 
    SCENARIO_CHECK --> V2G_LOADS["V2GProfitPlusLoads.yaml"]
    
    V2G_PROFIT --> V2G_PROFIT_FUNCS["reward: profit_maximization<br/>state: V2G_profit_max"]
    PUBLIC_PST --> PST_FUNCS["reward: SquaredTrackingErrorReward<br/>state: PublicPST"]
    V2G_LOADS --> LOADS_FUNCS["reward: ProfitMax_TrPenalty_UserIncentives<br/>state: V2G_profit_max_loads"]
```

**Sources:** [train_stable_baselines.py:39-51]()

## Evaluation Framework

The evaluation system provides comprehensive algorithm comparison capabilities through the `evaluator.py` script, which supports multiple algorithm types and generates detailed performance analytics.

### Algorithm Comparison Pipeline

```mermaid
flowchart TD
    START["evaluator()"] --> LOAD_CONFIG["Load Configuration<br/>YAML + Arguments"]
    LOAD_CONFIG --> CHECK_REPLAYS["Check for Existing<br/>Replay Files"]
    
    CHECK_REPLAYS --> REPLAY_EXISTS{"Replays Exist?"}
    REPLAY_EXISTS -->|Yes| USE_EXISTING["Use Existing Replays"]
    REPLAY_EXISTS -->|No| GENERATE_NEW["Generate New Replays<br/>generate_replay()"]
    
    USE_EXISTING --> ALGO_LOOP["Algorithm Loop"]
    GENERATE_NEW --> ALGO_LOOP
    
    ALGO_LOOP --> ALGO_TYPE{"Algorithm Type?"}
    
    ALGO_TYPE -->|RL| RL_EVAL["RL Evaluation<br/>Stable Baselines 3"]
    ALGO_TYPE -->|Heuristic| HEUR_EVAL["Heuristic Evaluation<br/>ChargeAsFastAsPossible, etc."]
    ALGO_TYPE -->|MPC| MPC_EVAL["MPC Evaluation<br/>OCMF, eMPC variants"]
    ALGO_TYPE -->|Optimal| OPT_EVAL["Optimal Evaluation<br/>Gurobi solvers"]
    
    RL_EVAL --> COLLECT_STATS["Collect Statistics"]
    HEUR_EVAL --> COLLECT_STATS
    MPC_EVAL --> COLLECT_STATS
    OPT_EVAL --> COLLECT_STATS
    
    COLLECT_STATS --> SAVE_RESULTS["Save Results<br/>CSV, LaTeX, Plots"]
```

**Sources:** [evaluator.py:40-356]()

### Performance Metrics Collection

The evaluation framework tracks comprehensive performance metrics for each algorithm:

| Metric Category | Metrics | Purpose |
|----------------|---------|---------|
| Energy | `total_energy_charged`, `total_energy_discharged` | Energy flow analysis |
| Economics | `total_profits`, `average_user_satisfaction` | Economic performance |
| Grid | `power_tracker_violation`, `tracking_error` | Grid compliance |
| Infrastructure | `total_transformer_overload` | Equipment stress |
| Battery | `battery_degradation_calendar`, `battery_degradation_cycling` | Battery health |
| System | `total_ev_served`, `execution_time` | System efficiency |

**Sources:** [evaluator.py:267-287]()

### Algorithm Integration

```mermaid
graph TB
    EVALUATOR["evaluator.py"] --> ALGO_TYPES["Algorithm Types"]
    
    ALGO_TYPES --> HEURISTICS["Heuristic Algorithms"]
    ALGO_TYPES --> MPC_ALGOS["MPC Algorithms"] 
    ALGO_TYPES --> RL_ALGOS["RL Algorithms"]
    ALGO_TYPES --> OPTIMAL_ALGOS["Optimal Algorithms"]
    
    HEURISTICS --> CAFP["ChargeAsFastAsPossible"]
    HEURISTICS --> CALP["ChargeAsLateAsPossible"]
    HEURISTICS --> RR["RoundRobin"]
    
    MPC_ALGOS --> OCMF_V2G["OCMF_V2G"]
    MPC_ALGOS --> OCMF_G2V["OCMF_G2V"]
    MPC_ALGOS --> EMPC_V2G["eMPC_V2G"]
    MPC_ALGOS --> EMPC_G2V["eMPC_G2V"]
    
    RL_ALGOS --> PPO_MODEL["PPO Model"]
    RL_ALGOS --> SAC_MODEL["SAC Model"]
    RL_ALGOS --> OTHER_RL["DDPG, TD3, A2C, etc."]
    
    OPTIMAL_ALGOS --> GUROBI_TRACKING["PowerTrackingErrorrMin"]
    OPTIMAL_ALGOS --> GUROBI_PROFIT["V2GProfitMaxOracleGB"]
```

**Sources:** [evaluator.py:115-130](), [evaluator.py:179-244]()

## Data Generation and Replay System

### Trajectory Generation

The trajectory generation system creates training and evaluation datasets using different baseline policies.

```mermaid
flowchart TD
    TRAJ_START["generate_trajectories.py"] --> SETUP["Setup Environment<br/>state_function, reward_function"]
    SETUP --> AGENT_SELECT["Select Agent Type<br/>ChargeAsFastAsPossible or RoundRobin"]
    
    AGENT_SELECT --> TRAJ_LOOP["Trajectory Generation Loop"]
    TRAJ_LOOP --> RESET_ENV["env.reset()"]
    RESET_ENV --> GET_ACTION["agent.get_action(env)"]
    GET_ACTION --> STEP_ENV["env.step(actions)"]
    STEP_ENV --> STORE_DATA["Store: observations, actions, rewards, dones"]
    
    STORE_DATA --> CHECK_DONE{"Episode Done?"}
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| SAVE_TRAJ["Save Trajectory"]
    
    SAVE_TRAJ --> MORE_TRAJ{"More Trajectories?"}
    MORE_TRAJ -->|Yes| AGENT_SELECT
    MORE_TRAJ -->|No| SAVE_FILE["Save to .pkl File"]
```

**Sources:** [ev2gym/scripts/generate_trajectories.py:1-106]()

### Replay File System

Replay files enable deterministic evaluation by storing environment states and EV arrival/departure patterns:

```mermaid
graph TD
    CREATE_REPLAY["create_eval_replays.py"] --> INIT_ENV["Initialize EV2Gym<br/>save_replay=True"]
    INIT_ENV --> RUN_SIM["Run Simulation<br/>with simple actions"]
    RUN_SIM --> GUROBI_OPT["Solve Optimal Solution<br/>PowerTrackingErrorrMin"]
    
    GUROBI_OPT --> LOAD_REPLAY["Load Replay File<br/>deterministic environment"]
    LOAD_REPLAY --> APPLY_OPT["Apply Optimal Actions<br/>simulate optimal performance"]
    APPLY_OPT --> SAVE_RESULTS["Save Replay for<br/>algorithm comparison"]
    
    EVALUATOR["evaluator.py"] --> LOAD_EXISTING["Load Existing Replays<br/>for fair comparison"]
    LOAD_EXISTING --> MULTI_ALGO["Run Multiple Algorithms<br/>on same scenarios"]
```

**Sources:** [ev2gym/scripts/create_eval_replays.py:15-106](), [evaluator.py:174-178]()

## Model Management and Persistence

### Model Saving Structure

The training system organizes saved models in a hierarchical directory structure:

```
saved_models/
├── {group_name}/
│   ├── {algorithm}_{reward}_{state}/
│   │   ├── best_model.zip
│   │   └── last_model.zip
```

Where `group_name` follows the pattern: `{num_cs}cs_{scenario}` (e.g., `10cs_V2GProfitMax`)

**Sources:** [train_stable_baselines.py:74-78](), [train_stable_baselines.py:193-194]()

### Evaluation Callback Integration

The training system uses `EvalCallback` to automatically save the best performing models during training:

- Evaluation frequency: `simulation_length * 30` timesteps
- Evaluation episodes: 50 episodes per evaluation
- Deterministic evaluation for consistent performance measurement

**Sources:** [train_stable_baselines.py:82-87]()

## Results Analysis and Visualization

### Output Generation

The evaluation framework generates multiple output formats for comprehensive analysis:

| Output Type | Format | Content |
|-------------|--------|---------|
| Raw Data | CSV | Individual run statistics |
| Statistical Summary | LaTeX table | Mean and standard deviation by algorithm |
| Visualizations | PNG plots | Power profiles, SoC trajectories, price signals |
| Environment States | Pickle | Full environment state for detailed analysis |

**Sources:** [evaluator.py:302-313]()

### Integration with External Tools

- **Wandb Integration**: Real-time training monitoring and experiment tracking
- **Tensorboard Logging**: Training metrics visualization
- **Gurobi Integration**: Optimal solution benchmarking

**Sources:** [train_stable_baselines.py:55-60](), [train_stable_baselines.py:97]()

---

