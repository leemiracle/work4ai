<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 4 Agents · fetched 2026-12-07 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/_autosummary/gym_anm.agents.rst](docs/source/topics/_autosummary/gym_anm.agents.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6.ANM6.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6.ANM6.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6_easy.ANM6Easy.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.anm6_easy.ANM6Easy.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.py.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.py.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rendering.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rst](docs/source/topics/_autosummary/gym_anm.envs.anm6_env.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.anm_env.ANMEnv.rst](docs/source/topics/_autosummary/gym_anm.envs.anm_env.ANMEnv.rst)
- [docs/source/topics/_autosummary/gym_anm.envs.rst](docs/source/topics/_autosummary/gym_anm.envs.rst)
- [docs/source/topics/_autosummary/gym_anm.rst](docs/source/topics/_autosummary/gym_anm.rst)
- [docs/source/topics/_autosummary/gym_anm.simulator.components.rst](docs/source/topics/_autosummary/gym_anm.simulator.components.rst)
- [docs/source/topics/_autosummary/gym_anm.simulator.rst](docs/source/topics/_autosummary/gym_anm.simulator.rst)
- [gym_anm/agents/__init__.py](gym_anm/agents/__init__.py)
- [gym_anm/agents/mpc.py](gym_anm/agents/mpc.py)
- [gym_anm/agents/mpc_constant.py](gym_anm/agents/mpc_constant.py)
- [gym_anm/agents/mpc_perfect.py](gym_anm/agents/mpc_perfect.py)

</details>



This page documents the agent implementations provided in the `gym-anm` framework. Agents are responsible for generating control actions to manage the electrical distribution network by interacting with the environments defined in [Environments](#3). This document focuses specifically on the Model Predictive Control (MPC) based agents that are included in the framework.

## Agent Architecture Overview

The `gym-anm` framework provides a set of MPC-based agents that implement control policies for Active Network Management. These agents interact with the environment by observing the state of the power grid and computing optimal control actions through solving a DC Optimal Power Flow (DC OPF) problem.

```mermaid
classDiagram
    class MPCAgent {
        +__init__(simulator, action_space, gamma, safety_margin, planning_steps)
        +act(env)
        +forecast(env)* 
        -_solve(simulator, load_forecasts, gen_forecasts)
        -_create_optimization_problem()
        -_single_step_optimization_problem()
        -_update_parameters()
    }
    
    class MPCAgentConstant {
        +__init__()
        +forecast(env)
    }
    
    class MPCAgentPerfect {
        +__init__()
        +forecast(env)
    }
    
    MPCAgent <|-- MPCAgentConstant: extends
    MPCAgent <|-- MPCAgentPerfect: extends
    
    note for MPCAgent "Abstract base class\nRequires subclasses to\nimplement forecast()"
```

Sources: [gym_anm/agents/mpc.py](), [gym_anm/agents/mpc_constant.py](), [gym_anm/agents/mpc_perfect.py](), [gym_anm/agents/__init__.py]()

## Agent-Environment Interaction Flow

The MPC agents interact with the environment following the standard reinforcement learning loop, but with a more sophisticated action selection mechanism that solves an optimization problem.

```mermaid
sequenceDiagram
    participant Agent as MPCAgent
    participant Env as ANMEnv
    participant Opt as "DC OPF Optimizer"
    
    Agent->>Env: act(env)
    Env-->>Agent: environment state
    Agent->>Agent: forecast(env)
    Note over Agent: Generate load/generation forecasts
    Agent->>Opt: _solve(simulator, forecasts)
    Opt->>Opt: _create_optimization_problem()
    Opt->>Opt: Solve DC OPF
    Opt-->>Agent: optimal control actions
    Agent->>Agent: Clip actions to action space
    Agent-->>Env: return action vector
```

Sources: [gym_anm/agents/mpc.py:321-343]()

## Model Predictive Control (MPC) Agents

### Base MPC Agent

The `MPCAgent` class is an abstract base class for MPC-based policies that solve a DC Optimal Power Flow problem. It accesses the full state of the distribution network and solves an N-stage optimization problem to determine the optimal control actions.

Key features of the `MPCAgent`:

- Implements the DC Optimal Power Flow algorithm which relies on specific power system assumptions
- Supports multi-step planning through the `planning_steps` parameter
- Requires subclasses to implement the `forecast()` method
- Constructs and solves the optimization problem using CVXPY

The `MPCAgent` initializer accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| simulator | Simulator | The electricity distribution network simulator |
| action_space | Box | The action space of the environment |
| gamma | float | Discount factor in [0, 1] |
| safety_margin | float | Safety margin constant for line constraints |
| planning_steps | int | Number of time steps in the optimization horizon |

Sources: [gym_anm/agents/mpc.py:8-31](), [gym_anm/agents/mpc.py:32-82]()

### Constant Forecast Agent (MPCAgentConstant)

The `MPCAgentConstant` class extends the base `MPCAgent` and implements a constant forecast strategy. It assumes that the future demand and generation remain constant over the optimization horizon, using the current values as the forecast.

Implementation details:
- Uses the current load power injections as the forecast for all future steps
- Uses the current maximum generation from non-slack generators as the forecast for all future steps
- Duplicates these values for each time step in the planning horizon

Sources: [gym_anm/agents/mpc_constant.py:7-35]()

### Perfect Forecast Agent (MPCAgentPerfect)

The `MPCAgentPerfect` class extends the base `MPCAgent` and implements a perfect forecast strategy. It assumes perfect knowledge of future demand and generation, which is typically available in the environment's time series data.

Implementation details:
- Extracts the time series of demand and maximum generation from the environment
- Selects the appropriate slice of the time series based on the current time index
- Handles cases where the planning horizon spans more than a single day

Sources: [gym_anm/agents/mpc_perfect.py:7-40]()

## Optimization Problem Structure

The MPC agents formulate and solve a DC Optimal Power Flow optimization problem to determine optimal control actions. This section details the structure of this optimization problem.

```mermaid
flowchart TD
    subgraph "Optimization Problem"
        Obj["Objective Function:\n- Minimize conventional generation\n- Minimize line congestion"]
        Vars["Variables:\n- Bus voltage angles\n- Device power injections"]
        Const["Constraints:\n- Power flow equations\n- Device limits\n- Line thermal limits\n- Storage constraints"]
    end
    
    subgraph "Forecast Methods"
        ForecastC["MPCAgentConstant:\nAssume constant values"]
        ForecastP["MPCAgentPerfect:\nUse perfect forecasts"]
    end
    
    Obj --> Solve
    Vars --> Solve
    Const --> Solve
    ForecastC --> Input
    ForecastP --> Input
    
    Input["Input Parameters:\n- Load forecasts\n- Generation forecasts\n- Current state of charge"]
    Solve["Solve with CVXPY"]
    Output["Output:\n- Generator set points\n- Storage device set points"]
    
    Input --> Solve
    Solve --> Output
```

Sources: [gym_anm/agents/mpc.py:161-200](), [gym_anm/agents/mpc.py:202-319]()

### DC OPF Formulation

The DC Optimal Power Flow problem is formulated based on several assumptions:

1. Transmission lines are lossless (r_{ij} = 0)
2. The difference between adjacent bus voltage angles is small
3. Nodal voltage magnitudes are close to unity (|V_{i}| = 1)

Key components of the optimization problem:

- **Variables**: Bus voltage angles, device power injections
- **Objective**: Minimize conventional generation and line congestion
- **Constraints**:
  - Power flow equations
  - Generator output limits
  - Storage unit state of charge limits
  - Line thermal limits

The optimization problem is solved for multiple time steps (N-stage) to account for future system states, with the control actions from the first stage being applied to the environment.

Sources: [gym_anm/agents/mpc.py:9-30](), [gym_anm/agents/mpc.py:125-140](), [gym_anm/agents/mpc.py:202-319]()

## Using MPC Agents

To use an MPC agent with a `gym-anm` environment:

```python
# Create an environment
env = gym.make('ANM6Easy-v0')

# Initialize an agent with appropriate parameters
agent = MPCAgentConstant(
    simulator=env.simulator,
    action_space=env.action_space,
    gamma=0.95,
    safety_margin=0.9,
    planning_steps=3
)

# Interact with the environment
obs, info = env.reset()
for _ in range(100):
    action = agent.act(env)
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()
```

Sources: [gym_anm/agents/mpc.py:321-343]()

## Customizing Agents

To create a custom MPC-based agent, you can extend the `MPCAgent` base class and implement the required `forecast()` method:

```python
class MyCustomMPCAgent(MPCAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add any custom initialization here
        
    def forecast(self, env):
        # Implement your custom forecasting logic
        # Must return P_load_forecast and P_gen_forecast
        # with appropriate shapes
        
        # Example:
        P_load_forecast = ...  # Shape: (n_load, planning_steps)
        P_gen_forecast = ...  # Shape: (n_gen-1, planning_steps)
        
        return P_load_forecast, P_gen_forecast
```

The `forecast()` method is a critical component of MPC agents, as it provides predictions of future load demand and maximum generation capacity that are used to solve the multi-stage optimization problem.

Sources: [gym_anm/agents/mpc.py:345-370](), [gym_anm/agents/mpc_constant.py:21-35](), [gym_anm/agents/mpc_perfect.py:21-40]()

---

