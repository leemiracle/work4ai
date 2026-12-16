<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 2 Core Components · fetched 2026-12-07 -->

# Core Components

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



This document covers the primary software components that form the simulation and control framework of the OpenModelica Microgrid Gym. These components include the simulation environment, agent architecture, and execution orchestration system. For network configuration details, see [Network Configuration](#3). For control system specifics, see [Control Systems](#4).

## Component Architecture Overview

The core framework consists of three main component layers that work together to provide a complete simulation and optimization environment:

### Core Component Structure

```mermaid
graph TB
    subgraph "Simulation Layer"
        ModelicaEnv["ModelicaEnv<br/>OpenAI Gym Environment"]
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Manager"]
    end
    
    subgraph "Agent Layer"
        Agent["Agent<br/>Base Class"]
        StaticControlAgent["StaticControlAgent<br/>Controller-based Agent"]
        SafeOptAgent["SafeOptAgent<br/>Bayesian Optimization Agent"]
        EpisodicLearnerAgent["EpisodicLearnerAgent<br/>Learning Interface"]
    end
    
    subgraph "Execution Layer"
        Runner["Runner<br/>Execution Orchestrator"]
        Callback["Callback<br/>Event Handler"]
    end
    
    subgraph "Utilities"
        EmptyHistory["EmptyHistory<br/>Data Storage"]
        ObsTempl["ObsTempl<br/>Observation Template"]
        MutableParams["MutableParams<br/>Parameter Management"]
    end
    
    ModelicaEnv --> PyFMI_Wrapper
    ModelicaEnv --> Network
    
    Agent --> StaticControlAgent
    StaticControlAgent --> SafeOptAgent
    Agent --> EpisodicLearnerAgent
    SafeOptAgent --> EpisodicLearnerAgent
    
    Runner --> ModelicaEnv
    Runner --> Agent
    Runner --> Callback
    
    StaticControlAgent --> ObsTempl
    SafeOptAgent --> MutableParams
    ModelicaEnv --> EmptyHistory
    
    StaticControlAgent -.-> Controller
    Controller["Controller<br/>Auxiliary Controllers"]
```

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:22-445](), [openmodelica_microgrid_gym/agents/agent.py:10-102](), [openmodelica_microgrid_gym/execution/runner.py:10-80]()

## ModelicaEnv Simulation Environment

The `ModelicaEnv` class is the central simulation environment that implements the OpenAI Gym interface for microgrid control tasks. It encapsulates FMU models and provides standardized environment interactions.

### ModelicaEnv Architecture

```mermaid
graph TB
    subgraph "OpenAI Gym Interface"
        reset["reset()<br/>Initialize Episode"]
        step["step(action)<br/>Execute Action"]
        render["render()<br/>Visualize Results"]
        close["close()<br/>Cleanup Resources"]
    end
    
    subgraph "FMU Integration"
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        _simulate["_simulate()<br/>Solver Integration"]
        _get_deriv["_get_deriv()<br/>State Derivatives"]
        _calc_jac["_calc_jac()<br/>Jacobian Matrix"]
    end
    
    subgraph "State Management"
        _state["_state<br/>Current State"]
        history["history<br/>Data History"]
        _create_state["_create_state()<br/>State Processing"]
        sim_time_interval["sim_time_interval<br/>Time Window"]
    end
    
    subgraph "Network Integration"
        net["net<br/>Network Instance"]
        model_input_names["model_input_names<br/>Input Variables"]
        model_output_names["model_output_names<br/>Output Variables"]
    end
    
    reset --> PyFMI_Wrapper
    step --> _simulate
    step --> _create_state
    
    _simulate --> _get_deriv
    _simulate --> _calc_jac
    _get_deriv --> PyFMI_Wrapper
    _calc_jac --> PyFMI_Wrapper
    
    _create_state --> _state
    _create_state --> history
    _create_state --> net
    
    step --> model_input_names
    reset --> model_output_names
    
    render --> history
    close --> render
```

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:22-445]()

### Key ModelicaEnv Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **FMU Integration** | `PyFMI_Wrapper.load(model_path)` | Loads and interfaces with OpenModelica FMUs |
| **Action Space** | `gym.spaces.Box(low=-1, high=1)` | Normalized continuous control actions |
| **Observation Space** | `gym.spaces.Box(low=-inf, high=inf)` | Environment state observations |
| **Reward Function** | `reward_fun(cols, obs, risk)` | Customizable episode performance evaluation |
| **Time Integration** | `scipy.integrate.solve_ivp()` | Numerical integration of differential equations |
| **Visualization** | `viz_mode` parameter | Episode or step-by-step rendering |

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:30-178](), [openmodelica_microgrid_gym/env/modelica.py:225-244]()

## Agent Framework

The agent framework provides a hierarchical structure for implementing different control and optimization strategies. All agents inherit from the base `Agent` class and implement specific learning or control behaviors.

### Agent Class Hierarchy

```mermaid
graph TB
    Agent["Agent<br/>Base Class<br/>act(), observe(), render()"]
    
    StaticControlAgent["StaticControlAgent<br/>Controller-based Agent<br/>obs_template, controllers"]
    
    EpisodicLearnerAgent["EpisodicLearnerAgent<br/>Learning Interface<br/>episode-based learning"]
    
    SafeOptAgent["SafeOptAgent<br/>Bayesian Optimization<br/>mutable_params, optimizer"]
    
    Agent --> StaticControlAgent
    Agent --> EpisodicLearnerAgent
    StaticControlAgent --> SafeOptAgent
    EpisodicLearnerAgent --> SafeOptAgent
    
    subgraph "Agent Responsibilities"
        act["act(obs)<br/>Action Selection"]
        observe["observe(reward, terminated)<br/>Learning Update"]
        measure["measure(state)<br/>Environment Measurement"]
        render_agent["render()<br/>Agent Visualization"]
    end
    
    Agent --> act
    Agent --> observe
    Agent --> measure
    Agent --> render_agent
```

**Sources:** [openmodelica_microgrid_gym/agents/agent.py:10-102](), [openmodelica_microgrid_gym/agents/staticctrl.py:12-118](), [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

### Agent Implementations

#### StaticControlAgent

The `StaticControlAgent` uses pre-configured auxiliary controllers to generate control actions without learning.

```mermaid
graph LR
    subgraph "StaticControlAgent Components"
        controllers["controllers<br/>Dict[str, Controller]"]
        obs_template["obs_template<br/>ObsTempl Mapping"]
        episode_return["episode_return<br/>Performance Tracking"]
    end
    
    subgraph "Controller Integration"
        Controller1["Controller<br/>name, step(), reset()"]
        Controller2["Controller<br/>name, step(), reset()"]
        ControllerN["Controller<br/>name, step(), reset()"]
    end
    
    obs_template --> controllers
    controllers --> Controller1
    controllers --> Controller2
    controllers --> ControllerN
    
    Controller1 --> act_output["act()<br/>Concatenated Actions"]
    Controller2 --> act_output
    ControllerN --> act_output
```

**Sources:** [openmodelica_microgrid_gym/agents/staticctrl.py:12-118]()

#### SafeOptAgent

The `SafeOptAgent` extends `StaticControlAgent` with Bayesian optimization capabilities for safe parameter tuning.

```mermaid
graph TB
    subgraph "SafeOptAgent Components"
        mutable_params["mutable_params<br/>MutableParams"]
        optimizer["optimizer<br/>SafeOptSwarm"]
        kernel["kernel<br/>GPy Kernel"]
        performance["performance<br/>Episode Performance"]
    end
    
    subgraph "Optimization Process"
        observe_method["observe()<br/>Episode Completion"]
        update_params["update_params()<br/>GP Update"]
        gp_regression["GPy.models.GPRegression<br/>Gaussian Process"]
        safe_opt["SafeOptSwarm<br/>Safe Optimization"]
    end
    
    observe_method --> update_params
    update_params --> gp_regression
    gp_regression --> safe_opt
    safe_opt --> mutable_params
    
    mutable_params --> optimizer
    kernel --> gp_regression
    performance --> update_params
```

**Sources:** [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

## Runner Execution System

The `Runner` class orchestrates the interaction between agents and environments, handling episode execution, data collection, and performance tracking.

### Runner Execution Flow

```mermaid
sequenceDiagram
    participant R as "Runner"
    participant A as "Agent"
    participant E as "ModelicaEnv"
    participant C as "Callback"
    
    R->>A: reset()
    R->>E: Set measurement function
    
    loop Episode Loop
        R->>E: reset()
        opt Callback
            R->>C: reset()
        end
        
        loop Step Loop
            R->>A: observe(reward, done)
            R->>A: act(obs)
            A->>R: action
            R->>E: step(action)
            E->>R: obs, reward, done, info
            
            opt Callback
                R->>C: callback(cols, data)
            end
            
            opt Visualization
                R->>E: render()
            end
        end
        
        R->>E: close()
        R->>A: observe(reward, done)
        
        opt Visualization
            R->>A: render()
        end
        
        R->>R: Update run_data
    end
```

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:35-80]()

### Runner Data Management

The `Runner` maintains execution data and performance metrics throughout the experiment:

| Data Field | Type | Purpose |
|------------|------|---------|
| `run_data['best_env_plt']` | `List[Figure]` | Environment plots from best episode |
| `run_data['best_episode_idx']` | `int` | Index of best performing episode |
| `run_data['worst_env_plt']` | `List[Figure]` | Environment plots from worst episode |
| `run_data['worst_episode_idx']` | `int` | Index of worst performing episode |
| `run_data['last_agent_plt']` | `Figure` | Most recent agent visualization |

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:25-80]()

## Component Interactions

The core components interact through well-defined interfaces that enable modular composition of different simulation and control strategies.

### Complete System Interaction

```mermaid
graph TB
    subgraph "Environment Setup"
        net_config["Network Config<br/>YAML/Network"]
        fmu_model["FMU Model<br/>.fmu file"]
        model_params["model_params<br/>Dict[str, Callable]"]
    end
    
    subgraph "Runtime Interaction"
        runner_run["Runner.run()<br/>n_episodes, visualise"]
        env_reset["env.reset()<br/>Initialize Episode"]
        agent_act["agent.act(obs)<br/>Generate Actions"]
        env_step["env.step(action)<br/>Simulate Step"]
        agent_observe["agent.observe(reward, done)<br/>Update Learning"]
    end
    
    subgraph "Data Flow"
        observations["observations<br/>np.ndarray"]
        actions["actions<br/>np.ndarray"]
        rewards["rewards<br/>float"]
        history_data["history.df<br/>DataFrame"]
    end
    
    net_config --> env_reset
    fmu_model --> env_reset
    model_params --> env_reset
    
    runner_run --> env_reset
    env_reset --> observations
    observations --> agent_act
    agent_act --> actions
    actions --> env_step
    env_step --> rewards
    rewards --> agent_observe
    agent_observe --> runner_run
    
    env_step --> history_data
    agent_observe --> history_data
```

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:35-80](), [openmodelica_microgrid_gym/env/modelica.py:259-367]()

## Utility Components

Several utility classes support the core components:

### Key Utility Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `EmptyHistory` | `openmodelica_microgrid_gym.util` | Data storage and retrieval |
| `ObsTempl` | `openmodelica_microgrid_gym.util` | Observation template processing |
| `MutableParams` | `openmodelica_microgrid_gym.agents.util` | Parameter management for optimization |
| `Fastqueue` | `openmodelica_microgrid_gym.util` | Action delay buffer implementation |

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:17](), [openmodelica_microgrid_gym/agents/staticctrl.py:9](), [openmodelica_microgrid_gym/agents/safeopt.py:14]()

The core components work together to provide a complete framework for microgrid simulation, control, and optimization. The `ModelicaEnv` provides the physical simulation environment, agents implement control strategies, and the `Runner` orchestrates the execution and data collection process.

---

