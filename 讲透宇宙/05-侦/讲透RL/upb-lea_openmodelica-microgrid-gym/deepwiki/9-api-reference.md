<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 9 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)

</details>



This document provides comprehensive API documentation for all classes, methods, and interfaces in the OpenModelica Microgrid Gym framework. It covers the core simulation environment, agent framework, execution system, and utility components.

For high-level system overview and architecture, see [System Architecture](#1.1). For practical usage examples, see [Examples and Tutorials](#5). For network configuration specifics, see [Network API](#9.2).

## Core Environment API

### ModelicaEnv Class

The `ModelicaEnv` class implements the OpenAI Gym interface and serves as the primary simulation environment that wraps OpenModelica FMU models.

```mermaid
classDiagram
    class ModelicaEnv {
        +__init__(net, time_start, reward_fun, solver_method, max_episode_steps)
        +reset() np.ndarray
        +step(action) Tuple[np.ndarray, float, bool, dict]
        +render(mode) List[Figure]
        +close() Tuple[bool, Any]
        +is_done bool
        -_simulate() np.ndarray
        -_get_deriv(t, x) np.ndarray
        -_calc_jac(t, x) np.ndarray
        -_create_state(is_init) np.ndarray
        +model PyFMI_Wrapper
        +net Network
        +action_space Box
        +observation_space Box
        +history EmptyHistory
        +time_step_size float
        +max_episode_steps int
    }
    
    class gym_Env {
        <<interface>>
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    ModelicaEnv --|> gym_Env
```

**Key Constructor Parameters:**
- `net`: Network configuration (path to YAML file or Network object)
- `time_start`: Simulation start time offset
- `reward_fun`: Reward function callback
- `solver_method`: Scipy solver method (default: 'LSODA')
- `max_episode_steps`: Maximum steps per episode
- `model_path`: Path to FMU file
- `viz_mode`: Visualization mode ('episode', 'step', or None)

**Core Methods:**
- `reset()`: Initializes environment and returns initial observation
- `step(action)`: Executes one simulation step with given action
- `render()`: Visualizes current state based on viz_mode
- `close()`: Cleanup and final rendering

Sources: [openmodelica_microgrid_gym/env/modelica.py:22-445]()

### Environment Initialization Flow

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "ModelicaEnv" as Env
    participant "PyFMI_Wrapper" as FMU
    participant "Network" as Net
    participant "scipy.integrate" as Solver

    User->>Env: "__init__(net, model_path, ...)"
    Env->>FMU: "PyFMI_Wrapper.load(model_path)"
    Env->>Net: "Network.load(net)"
    Env->>Env: "Setup action/observation spaces"
    
    User->>Env: "reset()"
    Env->>Net: "net.reset()"
    Env->>FMU: "model.setup(time_start, outputs, params)"
    Env->>Env: "_create_state(is_init=True)"
    Env->>User: "return observation"
    
    User->>Env: "step(action)"
    Env->>FMU: "model.set(**actions)"
    Env->>Env: "_simulate()"
    Env->>Solver: "solve_ivp(_get_deriv, interval, x0)"
    Solver->>Env: "solution"
    Env->>User: "obs, reward, done, info"
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:98-136](), [openmodelica_microgrid_gym/env/modelica.py:259-287](), [openmodelica_microgrid_gym/env/modelica.py:289-367]()

## Agent Framework API

### Base Agent Class

The `Agent` class provides the abstract interface for all agent implementations.

```mermaid
classDiagram
    class Agent {
        +__init__(obs_varnames, history, env)
        +reset() void
        +act(obs) np.ndarray
        +observe(reward, terminated) void
        +measure(obs) np.ndarray
        +render() Figure
        +prepare_episode() void
        +has_improved bool
        +has_worsened bool
        +measurement_cols List[Union[List, str]]
        +obs_varnames List[str]
        +history EmptyHistory
        +env ModelicaEnv
    }
    
    class StaticControlAgent {
        +__init__(ctrls, obs_template, obs_varnames)
        +act(state) np.ndarray
        +observe(reward, terminated) void
        +measure(state) np.ndarray
        +prepare_episode() void
        +obs_template dict
        +controllers dict
        +episode_return float
    }
    
    class SafeOptAgent {
        +__init__(mutable_params, kernel, gp_params, ctrls, obs_template)
        +reset() void
        +observe(reward, terminated) void
        +update_params() void
        +render() Figure
        +prepare_episode() void
        +performance float
        +has_improved bool
        +has_worsened bool
        +params MutableParams
        +optimizer SafeOptSwarm
        +kernel Kern
    }
    
    Agent <|-- StaticControlAgent
    StaticControlAgent <|-- SafeOptAgent
```

**Agent Interface Methods:**
- `act(obs)`: Select action based on observation
- `observe(reward, terminated)`: Process environment feedback
- `measure(obs)`: Take measurements for environment augmentation
- `render()`: Visualize agent state/learning progress

Sources: [openmodelica_microgrid_gym/agents/agent.py:10-102]()

### StaticControlAgent

Implements basic controller-based agent without learning capabilities.

**Key Features:**
- `obs_template`: Maps observations to controller inputs
- `controllers`: Dictionary of Controller objects keyed by name
- `measure()`: Executes controller preparation and measurement

**ObsTemplate Structure:**
```python
obs_template = {
    'ctrl_name': [
        ['var1', 'var2'],  # Dynamic variables from observation
        np.array([1.0, 2.0])  # Static parameters
    ]
}
```

Sources: [openmodelica_microgrid_gym/agents/staticctrl.py:12-118]()

### SafeOptAgent

Extends StaticControlAgent with SafeOpt-based parameter optimization.

**Key Components:**
- `mutable_params`: Parameters to optimize
- `kernel`: GPy kernel for Gaussian process
- `gp_params`: GP configuration (bounds, noise_var, thresholds)
- `optimizer`: SafeOptSwarm instance
- `performance`: Normalized episode performance metric

**SafeOpt Integration:**
```python
# Performance calculation
performance = (episode_return - min_performance) / (initial_performance - min_performance)

# GP setup with safety constraints
gp = GPy.models.GPRegression(params, performance, kernel)
optimizer = SafeOptSwarm(gp, safe_threshold * performance, bounds=bounds)
```

Sources: [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

## Execution API

### Runner Class

The `Runner` class orchestrates the interaction between agents and environments across multiple episodes.

```mermaid
classDiagram
    class Runner {
        +__init__(agent, env, callback)
        +run(n_episodes, visualise) void
        +run_data dict
        +agent Agent
        +env ModelicaEnv
        +callback Callback
    }
    
    class Callback {
        <<interface>>
        +reset() void
        +__call__(cols, data) void
    }
    
    Runner --> Agent
    Runner --> ModelicaEnv
    Runner --> Callback
```

**Execution Flow:**
1. Agent reset and observation variable setup
2. Episode loop with environment reset
3. Step loop with agent-environment interaction
4. Performance tracking and visualization
5. Data collection in `run_data` dictionary

**Run Data Structure:**
- `'last_agent_plt'`: Final agent visualization
- `'best_env_plt'`: Best episode environment plots
- `'best_episode_idx'`: Index of best performing episode
- `'worst_env_plt'`: Worst episode environment plots
- `'worst_episode_idx'`: Index of worst performing episode

Sources: [openmodelica_microgrid_gym/execution/runner.py:10-80]()

### Execution Pattern

```mermaid
sequenceDiagram
    participant "Runner" as R
    participant "Agent" as A
    participant "ModelicaEnv" as E
    participant "Callback" as C

    R->>A: "reset()"
    R->>E: "history.cols = structured_cols + measurement_cols"
    
    loop "n_episodes"
        R->>E: "reset()"
        R->>C: "reset()"
        
        loop "max_episode_steps"
            R->>A: "observe(reward, done)"
            R->>A: "act(obs)"
            A->>R: "action"
            R->>E: "step(action)"
            E->>R: "obs, reward, done, info"
            R->>C: "__call__(cols, data)"
            
            alt "done"
                break
            end
        end
        
        R->>E: "close()"
        R->>A: "observe(reward, done)"
        R->>A: "render()"
        R->>R: "Update run_data"
    end
```

Sources: [openmodelica_microgrid_gym/execution/runner.py:35-80]()

## Key Interfaces and Patterns

### Observation Template Pattern

The `ObsTempl` class provides a flexible way to map environment observations to controller inputs.

```mermaid
graph TB
    subgraph "Environment Observation"
        obs["obs: np.ndarray"]
        cols["obs_varnames: List[str]"]
    end
    
    subgraph "ObsTemplate"
        template["obs_template: dict"]
        mapping["Variable name mapping"]
        static["Static parameters"]
    end
    
    subgraph "Controller Input"
        ctrl_params["Controller parameters"]
        ctrl_input["np.ndarray inputs"]
    end
    
    obs --> template
    cols --> mapping
    template --> ctrl_params
    mapping --> ctrl_input
    static --> ctrl_input
```

**Usage Pattern:**
```python
# Template definition
obs_template = {
    'voltage_ctrl': [['v_a', 'v_b', 'v_c'], np.array([reference_voltage])],
    'current_ctrl': [['i_a', 'i_b', 'i_c']]
}

# Runtime application
tmpl = ObsTempl(obs_varnames, template['voltage_ctrl'])
params = tmpl.fill(observation)  # Returns [voltage_values, reference_voltage]
```

Sources: [openmodelica_microgrid_gym/agents/staticctrl.py:42-51]()

### History and Measurement System

```mermaid
graph LR
    subgraph "Environment"
        env_state["Environment State"]
        env_obs["Raw Observations"]
    end
    
    subgraph "Agent"
        agent_measure["Agent.measure()"]
        agent_data["Agent Measurements"]
    end
    
    subgraph "History Storage"
        history["Environment History"]
        structured["Structured Columns"]
        measurements["Measurement Columns"]
    end
    
    env_obs --> agent_measure
    agent_measure --> agent_data
    env_state --> history
    agent_data --> measurements
    history --> structured
    measurements --> structured
```

**History Column Structure:**
- Environment variables: Direct FMU outputs
- Agent measurements: Controller states, PLL outputs, etc.
- Structured organization: Grouped by component/controller

Sources: [openmodelica_microgrid_gym/execution/runner.py:42-46](), [openmodelica_microgrid_gym/agents/staticctrl.py:87-99]()

### Action Space and Normalization

The framework uses normalized action spaces with automatic clipping:

```python
# Action space definition
action_space = gym.spaces.Box(low=np.full(n_inputs, -1), high=np.full(n_inputs, 1))

# Action processing in step()
action = np.clip(action, self.action_space.low, self.action_space.high)
```

**Action Flow:**
1. Agent generates normalized actions [-1, 1]
2. Environment clips actions to valid range
3. Optional action delay buffering
4. Mapping to FMU input variables
5. Network parameter augmentation

Sources: [openmodelica_microgrid_gym/env/modelica.py:175-178](), [openmodelica_microgrid_gym/env/modelica.py:321-342]()

---

