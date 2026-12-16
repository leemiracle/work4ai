<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · extra page Simulator · fetched 2026-12-07 -->

# Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/simulator.py](market_gym/envs/simulator.py)

</details>



This document covers the `Simulator` class that orchestrates the execution of reinforcement learning trading simulations. The Simulator manages the training and testing phases of agents within market environments, coordinates timing and visualization, and handles data persistence.

For information about the underlying environments that the Simulator orchestrates, see [Interest Rate Environment](#3.2.2) and [Stock and Option Environment](#3.2.3). For details about the core framework classes, see [Core Classes](#3.1).

## Overview

The `Simulator` class serves as the primary orchestration layer for running reinforcement learning experiments in market environments. It manages multiple training trials and sessions, coordinates the transition between training and testing phases, and provides real-time visualization capabilities.

The Simulator operates by repeatedly resetting environments, stepping through market data, and allowing agents to learn and act within the simulated trading environment. It automatically manages the progression from exploration-based learning to exploitation-based testing.

**Sources:** [market_gym/envs/simulator.py:76-101]()

## Class Structure and Initialization

The `Simulator` class is initialized with an environment object and optional configuration parameters for timing and visualization:

```mermaid
graph TD
    Simulator["Simulator"] --> env["env: Environment"]
    Simulator --> quit["quit: bool"]
    Simulator --> timing["Timing Attributes"]
    Simulator --> rendering["Rendering Function"]
    
    timing --> start_time["start_time: float"]
    timing --> current_time["current_time: float"] 
    timing --> last_updated["last_updated: float"]
    timing --> update_delay["update_delay: float"]
    
    rendering --> func_render["func_render()"]
    func_render --> render_env["_render_env()"]
    func_render --> render_not["_render_not()"]
    
    env --> primary_agent["primary_agent"]
    env --> order_matching["order_matching"]
    env --> done["done: bool"]
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | Environment | The market environment to simulate |
| `update_delay` | float | Seconds between visualization updates |
| `display` | bool | Whether to enable real-time rendering |

**Sources:** [market_gym/envs/simulator.py:80-101]()

## Simulation Execution Flow

The core simulation logic is implemented in the `run()` method, which manages nested loops for trials and sessions:

```mermaid
sequenceDiagram
    participant Sim as "Simulator"
    participant Env as "Environment"
    participant Agent as "primary_agent"
    participant Matching as "order_matching"
    
    Sim->>Env: "reset(testing, carry_pos)"
    Sim->>Env: "step() # first step"
    
    loop "Simulation Loop"
        Sim->>Matching: "f_time = order_matching.f_time"
        Sim->>Env: "step()"
        
        alt "Time for rendering"
            Sim->>Sim: "func_render()"
        end
        
        alt "StopIteration"
            Sim->>Sim: "quit = True"
        alt "KeyboardInterrupt"
            Sim->>Sim: "print_when_paused()"
        end
        
        alt "quit or env.done"
            break
        end
    end
    
    Sim->>Env: "log_trial()"
    Sim->>Agent: "save_q_table()"
```

The execution flow consists of:
- **Trial Loop**: Multiple iterations over the same data files for learning
- **Session Loop**: Processing different data files within each trial  
- **Step Loop**: Individual market data updates and agent actions
- **Rendering**: Periodic visualization updates based on `update_delay`

**Sources:** [market_gym/envs/simulator.py:102-176]()

## Training and Testing Phase Management

The Simulator automatically transitions between training and testing phases based on the agent's exploration parameter:

```mermaid
graph TD
    start["Start Simulation"] --> check_learning["primary_agent.learning?"]
    check_learning -->|"Yes"| check_epsilon["f_epsilon <= f_tolerance?"]
    check_learning -->|"No"| run_session["Run Session"]
    
    check_epsilon -->|"Yes"| set_testing["b_testing = True"]
    check_epsilon -->|"No"| continue_training["Continue Training"]
    
    set_testing --> log_test["Log: Starting test session"]
    continue_training --> run_session
    log_test --> run_session
    
    run_session --> reset_env["env.reset(testing=b_testing)"]
    reset_env --> step_loop["Step Through Market Data"]
    step_loop --> log_trial["env.log_trial()"]
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `n_trials` | int | 1 | Number of iterations over the same files |
| `n_sessions` | int | 1 | Number of different files to process |
| `f_tolerance` | float | 0.05 | Epsilon threshold for switching to testing |
| `b_testing` | bool | False | Force testing mode from start |

**Sources:** [market_gym/envs/simulator.py:112-127]()

## Timing and State Management

The Simulator maintains precise timing control for both simulation progression and visualization updates:

```mermaid
graph LR
    subgraph "Timing Control"
        start_time["start_time"] --> current_time["current_time"]
        current_time --> last_updated["last_updated"] 
        last_updated --> update_delay["update_delay"]
    end
    
    subgraph "Time Sources"
        wall_clock["time.time()"] --> start_time
        market_time["order_matching.f_time"] --> current_time
    end
    
    subgraph "Control Logic"
        time_step["f_time_step = current_time - last_updated"]
        time_step --> render_check["f_time_step >= update_delay?"]
        render_check -->|"Yes"| func_render["func_render()"]
        func_render --> update_last["last_updated = current_time"]
    end
```

The timing system uses market time from the order matching engine rather than wall clock time, ensuring consistent simulation behavior regardless of processing speed.

**Sources:** [market_gym/envs/simulator.py:132-149]()

## Data Persistence and Logging

The Simulator coordinates data persistence through helper functions that save agent learning progress and simulation logs:

```mermaid
graph TD
    subgraph "Persistence Functions"
        save_q_table["save_q_table(env, trial)"]
        save_log_info["save_log_info(env, trial)"]
    end
    
    subgraph "Data Sources"
        agent["env.primary_agent"]
        value_function["agent.value_function"]
        log_info["agent.log_info"]
    end
    
    subgraph "Output Files"
        qtable_file["log/qtables/{name}_valuefun_{trial}.dat"]
        loginfo_file["log/loginfo/{name}_loginfo_{trial}.pklz"]
    end
    
    save_q_table --> value_function
    save_q_table --> qtable_file
    save_log_info --> log_info  
    save_log_info --> loginfo_file
    
    agent --> value_function
    agent --> log_info
```

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `save_q_table()` | Saves agent's Q-table/value function | Pickle (.dat) |
| `save_log_info()` | Saves detailed simulation logs | Compressed pickle (.pklz) |

**Sources:** [market_gym/envs/simulator.py:29-70]()

## Error Handling and Interruption Support

The Simulator provides robust error handling and interactive debugging capabilities during simulation execution:

```mermaid
graph TD
    step_execution["env.step()"] --> exception_check{"Exception?"}
    
    exception_check -->|"StopIteration"| quit_true["quit = True"]
    exception_check -->|"KeyboardInterrupt"| print_info["print_when_paused()"]
    exception_check -->|"Other"| log_error["Log unexpected error"]
    exception_check -->|"None"| continue_sim["Continue simulation"]
    
    print_info --> user_prompt["Ask: Should quit trial?"]
    user_prompt -->|"y"| quit_true
    user_prompt -->|"n"| continue_sim
    
    quit_true --> cleanup["env.log_trial()"]
    log_error --> raise_exception["raise"]
    continue_sim --> step_execution
```

The interruption handler displays comprehensive debugging information including:
- Current PnL and position duration
- Recent trades by instrument and side
- Current open positions (disclosed and undisclosed)
- Best bid/ask prices in agent order trees
- Complete order book state for all instruments

**Sources:** [market_gym/envs/simulator.py:150-224]()

## Integration with Visualization

The Simulator supports optional real-time visualization through a configurable rendering system:

| Display Mode | Function | Behavior |
|--------------|----------|----------|
| Enabled | `_render_env()` | Calls `env.render()` periodically |
| Disabled | `_render_not()` | No rendering overhead |

The rendering frequency is controlled by the `update_delay` parameter, allowing balance between visualization quality and simulation performance.

**Sources:** [market_gym/envs/simulator.py:97-235]()

---

