<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 5 Usage Examples · fetched 2026-12-07 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [ev2gym/data/Netherlands_day-ahead-2015-2024.csv](ev2gym/data/Netherlands_day-ahead-2015-2024.csv)
- [ev2gym/models/ev.py](ev2gym/models/ev.py)
- [ev2gym/models/ev2gym_env.py](ev2gym/models/ev2gym_env.py)
- [ev2gym/models/ev_charger.py](ev2gym/models/ev_charger.py)
- [ev2gym/models/replay.py](ev2gym/models/replay.py)
- [ev2gym/models/transformer.py](ev2gym/models/transformer.py)
- [ev2gym/utilities/loaders.py](ev2gym/utilities/loaders.py)
- [example.py](example.py)

</details>



This page provides practical examples demonstrating how to use EV2Gym for electric vehicle smart charging simulations. It covers basic usage patterns, configuration scenarios, algorithm selection, and advanced features like replay functionality and algorithm comparison.

For information about specific algorithm implementations, see [Control Algorithms](#3). For details about training reinforcement learning agents, see [Training RL Agents](#4.1). For system configuration options, see [Configuration System](#2.3).

## Overview

EV2Gym supports multiple usage patterns ranging from simple single-algorithm simulations to complex multi-algorithm evaluations. The system is designed around the `EV2Gym` environment class which orchestrates simulations using various control algorithms and configuration scenarios.

## Basic Simulation Workflow

The following diagram illustrates the typical workflow for running a simulation in EV2Gym:

```mermaid
flowchart TD
    CONFIG["Load Configuration File<br/>(YAML)"]
    ENV_INIT["Initialize EV2Gym Environment"]
    AGENT_SELECT["Select Control Algorithm"]
    ENV_RESET["env.reset()"]
    SIMULATION_LOOP["Simulation Loop"]
    GET_ACTION["agent.get_action(env)"]
    ENV_STEP["env.step(actions)"]
    CHECK_DONE["Check if done"]
    SAVE_RESULTS["Save Results & Plots"]
    
    CONFIG --> ENV_INIT
    ENV_INIT --> AGENT_SELECT
    AGENT_SELECT --> ENV_RESET
    ENV_RESET --> SIMULATION_LOOP
    SIMULATION_LOOP --> GET_ACTION
    GET_ACTION --> ENV_STEP
    ENV_STEP --> CHECK_DONE
    CHECK_DONE -->|No| GET_ACTION
    CHECK_DONE -->|Yes| SAVE_RESULTS
    
    style CONFIG fill:#e1f5fe
    style ENV_INIT fill:#f3e5f5
    style SIMULATION_LOOP fill:#e8f5e8
    style SAVE_RESULTS fill:#fce4ec
```

Sources: [example.py:22-108](), [ev2gym/models/ev2gym_env.py:29-659]()

## Simple Simulation Example

The most basic usage pattern involves initializing an environment with a configuration file and running a simulation with a selected algorithm:

```python
from ev2gym.models.ev2gym_env import EV2Gym
from ev2gym.baselines.heuristics import ChargeAsFastAsPossible

# Initialize environment with configuration
config_file = "ev2gym/example_config_files/PublicPST.yaml"
env = EV2Gym(config_file=config_file, save_plots=True)

# Reset environment and select agent
state, _ = env.reset()
agent = ChargeAsFastAsPossible()

# Run simulation
for t in range(env.simulation_length):
    actions = agent.get_action(env)
    new_state, reward, done, truncated, stats = env.step(actions)
    if done:
        break
```

Sources: [example.py:32-71](), [ev2gym/models/ev2gym_env.py:31-49]()

## Algorithm Integration Pattern

The following diagram shows how different types of algorithms integrate with the EV2Gym environment:

```mermaid
graph TB
    subgraph "EV2Gym Environment"
        ENV["EV2Gym"]
        GET_ACTION["get_action(env)"]
        STEP["step(actions)"]
        STATE["state, reward, done, stats"]
    end
    
    subgraph "Heuristic Algorithms"
        RR["RoundRobin"]
        CAFP["ChargeAsFastAsPossible"]
        CALP["ChargeAsLateAsPossible"]
        RAND["RandomAgent"]
    end
    
    subgraph "MPC Algorithms"
        EMPC_V2G["eMPC_V2G_v2"]
        EMPC_G2V["eMPC_G2V_v2"]
        OCMF_V2G["OCMF_V2G"]
        OCMF_G2V["OCMF_G2V"]
    end
    
    subgraph "Optimal Solutions"
        PROFIT_MAX["V2GProfitMaxOracle"]
        TRACKING["PowerTrackingErrorrMin"]
        GUROBI_PROFIT["V2GProfitMaxOracleGB"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPO (SB3)"]
        SAC["SAC (SB3)"]
        DDPG["DDPG (SB3)"]
        WRAPPERS["Action/Observation Wrappers"]
    end
    
    Heuristic Algorithms --> GET_ACTION
    MPC Algorithms --> GET_ACTION
    Optimal Solutions --> GET_ACTION
    RL Algorithms --> WRAPPERS
    WRAPPERS --> GET_ACTION
    
    GET_ACTION --> ENV
    ENV --> STEP
    STEP --> STATE
    STATE -.-> GET_ACTION
```

Sources: [example.py:7-16](), [example.py:47-58]()

## Configuration Scenarios

EV2Gym supports multiple predefined scenarios through YAML configuration files. Each scenario represents different charging use cases:

| Scenario | Configuration File | Description |
|----------|-------------------|-------------|
| Public Charging | `PublicPST.yaml` | Public charging stations with power setpoint tracking |
| Business Charging | `BusinessPST.yaml` | Workplace/business charging scenarios |
| V2G with Loads | `V2GProfitPlusLoads.yaml` | Vehicle-to-grid with profit maximization and load management |

### Scenario Selection Example

```python
# Different scenario configurations
scenarios = {
    'public': "ev2gym/example_config_files/PublicPST.yaml",
    'business': "ev2gym/example_config_files/BusinessPST.yaml", 
    'v2g_profit': "ev2gym/example_config_files/V2GProfitPlusLoads.yaml"
}

# Initialize environment for specific scenario
env = EV2Gym(
    config_file=scenarios['public'],
    save_replay=True,
    save_plots=True,
    verbose=False
)
```

Sources: [example.py:32-35]()

## Algorithm Comparison Example

The system supports comparing multiple algorithms by running them sequentially on the same scenario:

```python
algorithms = [
    ('Heuristic', ChargeAsFastAsPossible()),
    ('MPC', eMPC_V2G_v2(env, control_horizon=10)),
    ('Optimal', V2GProfitMaxOracle(env, verbose=True)),
    ('Random', RandomAgent(verbose=False))
]

results = {}
for name, agent in algorithms:
    env.reset()
    total_reward = 0
    
    for t in range(env.simulation_length):
        actions = agent.get_action(env)
        _, reward, done, _, stats = env.step(actions)
        total_reward += reward
        if done:
            break
    
    results[name] = {
        'total_reward': total_reward,
        'final_stats': stats
    }
```

Sources: [example.py:47-71]()

## Replay Functionality

EV2Gym supports saving and loading simulation replays for reproducible experiments and optimal solution comparison:

### Saving Replay Data

```python
# Run initial simulation with replay saving
env = EV2Gym(
    config_file=config_file,
    save_replay=True,
    save_plots=True
)

# Simulation generates replay file
replay_path = f"replay/replay_{env.sim_name}.pkl"
```

### Loading and Using Replay Data

```python
# Load previous simulation for comparison
env = EV2Gym(
    config_file=config_file,
    load_from_replay_path=replay_path,
    save_plots=True
)

# Run optimal algorithm on same scenario
agent = PowerTrackingErrorrMin(replay_path=replay_path)
```

Sources: [example.py:29-30](), [example.py:43](), [example.py:74-104]()

## Configuration and Environment Integration

The following diagram shows how configuration files, environment components, and algorithms interact:

```mermaid
graph TD
    subgraph "Configuration Layer"
        YAML["YAML Config Files"]
        PUBLIC["PublicPST.yaml"]
        BUSINESS["BusinessPST.yaml"] 
        V2G["V2GProfitPlusLoads.yaml"]
    end
    
    subgraph "EV2Gym Environment"
        ENV_CLASS["EV2Gym.__init__()"]
        LOADERS["Data Loaders"]
        TRANSFORMERS["load_transformers()"]
        CHARGERS["load_ev_charger_profiles()"]
        EVS["load_ev_profiles()"]
        PRICES["load_electricity_prices()"]
    end
    
    subgraph "Physical Components"
        TR["Transformer Objects"]
        CS["EV_Charger Objects"]
        EV["EV Objects"]
        PRICE_DATA["Price Data Arrays"]
    end
    
    subgraph "Algorithm Interface"
        GET_ACTION["agent.get_action(env)"]
        ENV_STEP["env.step(actions)"]
        REWARD["Reward Calculation"]
        STATE["State Observation"]
    end
    
    YAML --> ENV_CLASS
    PUBLIC --> ENV_CLASS
    BUSINESS --> ENV_CLASS
    V2G --> ENV_CLASS
    
    ENV_CLASS --> LOADERS
    LOADERS --> TRANSFORMERS
    LOADERS --> CHARGERS
    LOADERS --> EVS
    LOADERS --> PRICES
    
    TRANSFORMERS --> TR
    CHARGERS --> CS
    EVS --> EV
    PRICES --> PRICE_DATA
    
    TR --> GET_ACTION
    CS --> GET_ACTION
    EV --> GET_ACTION
    PRICE_DATA --> GET_ACTION
    
    GET_ACTION --> ENV_STEP
    ENV_STEP --> REWARD
    ENV_STEP --> STATE
```

Sources: [ev2gym/models/ev2gym_env.py:56-58](), [ev2gym/utilities/loaders.py:20-449]()

## Advanced Usage Patterns

### Custom Reward and State Functions

```python
from ev2gym.rl_agent.reward import profit_maximization
from ev2gym.rl_agent.state import V2G_profit_max

env = EV2Gym(
    config_file=config_file,
    reward_function=profit_maximization,
    state_function=V2G_profit_max,
    save_plots=True
)
```

### Environment Options

```python
env = EV2Gym(
    config_file=config_file,
    seed=42,                    # Reproducible randomization
    verbose=True,               # Print simulation progress
    save_replay=True,           # Save simulation data
    save_plots=True,            # Generate visualization plots
    lightweight_plots=False,    # Full plotting detail
    eval_mode="Normal"          # Evaluation mode
)
```

### Batch Simulation Example

```python
def run_batch_simulations(config_file, algorithms, num_runs=10):
    results = {alg_name: [] for alg_name, _ in algorithms}
    
    for run in range(num_runs):
        for alg_name, agent_class in algorithms:
            env = EV2Gym(config_file=config_file, seed=run)
            env.reset()
            
            if hasattr(agent_class, '__call__'):
                agent = agent_class(env)
            else:
                agent = agent_class
            
            total_reward = 0
            for t in range(env.simulation_length):
                actions = agent.get_action(env)
                _, reward, done, _, stats = env.step(actions)
                total_reward += reward
                if done:
                    break
            
            results[alg_name].append({
                'run': run,
                'total_reward': total_reward,
                'final_stats': stats
            })
    
    return results
```

Sources: [ev2gym/models/ev2gym_env.py:36-48](), [example.py:22-108]()

## Error Handling and Debugging

Common usage patterns include proper error handling and debugging:

```python
try:
    env = EV2Gym(config_file=config_file, verbose=True)
    state, _ = env.reset()
    agent = ChargeAsFastAsPossible()
    
    for t in range(env.simulation_length):
        actions = agent.get_action(env)
        new_state, reward, done, truncated, stats = env.step(actions)
        
        if done:
            print(f"Simulation completed at step {env.current_step}")
            print(f"Final statistics: {stats}")
            break
            
except Exception as e:
    print(f"Simulation error: {e}")
    print(f"Current step: {env.current_step if 'env' in locals() else 'N/A'}")
```

Sources: [example.py:68-71](), [ev2gym/models/ev2gym_env.py:535-543]()

---

