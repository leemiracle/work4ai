<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 5 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)

</details>



This document provides practical examples and tutorials for using the OpenModelica Microgrid Gym framework. The examples demonstrate common use cases including single and multi-inverter control, SafeOpt parameter optimization, and advanced scenarios with dynamic loads.

For detailed information about the underlying components, see [Core Components](#2). For controller implementation details, see [Control Systems](#4). For network configuration specifics, see [Network Configuration](#3).

## Overview and Common Patterns

All examples in the repository follow a consistent pattern involving four main components: network configuration, controller setup, agent definition, and environment creation. The examples are located in the `examples/` directory and demonstrate progressively complex scenarios.

### Example Workflow Structure

```mermaid
graph TD
    Start["Example Script Start"] --> Config["Network Configuration"]
    Config --> Controllers["Controller Setup"]
    Controllers --> Agent["Agent Definition"]
    Agent --> Environment["Environment Creation"]
    Environment --> Runner["Runner Execution"]
    Runner --> Results["Results & Visualization"]
    
    Config --> NetLoad["Network.load()"]
    Controllers --> PIParams["PI_params"]
    Controllers --> DroopParams["DroopParams"]
    Controllers --> MultiPhaseControllers["MultiPhase*Controller"]
    Agent --> StaticAgent["StaticControlAgent"]
    Agent --> SafeOptAgent["SafeOptAgent"]
    Environment --> GymMake["gym.make()"]
    Runner --> RunnerRun["runner.run()"]
    
    style NetLoad fill:#f9f9f9
    style PIParams fill:#f9f9f9
    style DroopParams fill:#f9f9f9
    style MultiPhaseControllers fill:#f9f9f9
    style StaticAgent fill:#f9f9f9
    style SafeOptAgent fill:#f9f9f9
    style GymMake fill:#f9f9f9
    style RunnerRun fill:#f9f9f9
```

Sources: [examples/single_inverter_current_control_safe_opt.py:1-250](), [examples/single_inverter_voltage_current_control_safe_opt.py:1-248](), [examples/two_inverter_static_droop_control.py:1-108](), [examples/two_inverter_droop_safe_opt.py:1-307]()

### Key Code Entities and Their Roles

```mermaid
graph LR
    subgraph "Network Layer"
        Network["Network.load()"]
        NetFile["YAML Config Files"]
        Network --> NetFile
    end
    
    subgraph "Controller Layer"
        PIParams["PI_params"]
        DroopParams["DroopParams"]
        MultiPhaseDQ["MultiPhaseDQ*Controller"]
        PLLParams["PLLParams"]
        
        PIParams --> MultiPhaseDQ
        DroopParams --> MultiPhaseDQ
        PLLParams --> MultiPhaseDQ
    end
    
    subgraph "Agent Layer"
        StaticAgent["StaticControlAgent"]
        SafeOptAgent["SafeOptAgent"]
        MutableFloat["MutableFloat"]
        
        MutableFloat --> SafeOptAgent
    end
    
    subgraph "Environment Layer"
        GymMake["gym.make()"]
        ModelicaEnv["ModelicaEnv_test-v1"]
        PlotTmpl["PlotTmpl"]
        
        GymMake --> ModelicaEnv
        PlotTmpl --> ModelicaEnv
    end
    
    subgraph "Execution Layer"
        Runner["Runner"]
        FullHistory["FullHistory"]
        
        Runner --> FullHistory
    end
    
    Network --> StaticAgent
    Network --> SafeOptAgent
    MultiPhaseDQ --> StaticAgent
    MultiPhaseDQ --> SafeOptAgent
    StaticAgent --> Runner
    SafeOptAgent --> Runner
    ModelicaEnv --> Runner
```

Sources: [examples/single_inverter_current_control_safe_opt.py:15-21](), [examples/single_inverter_voltage_current_control_safe_opt.py:15-22](), [examples/two_inverter_static_droop_control.py:15-19](), [examples/two_inverter_droop_safe_opt.py:15-24]()

## Single Inverter Examples

### Current Control with SafeOpt

The `single_inverter_current_control_safe_opt.py` example demonstrates optimization of PI controller parameters for a current-controlled inverter using SafeOpt algorithm.

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Network | `Network.load('../net/net_single-inv-curr.yaml')` | Load single inverter network configuration |
| Controller | `MultiPhaseDQCurrentSourcingController` | Current sourcing control with PI parameters |
| Optimization | `SafeOptAgent` | Safe Bayesian optimization of controller gains |
| Reward | `Reward.rew_fun()` | Mean-root-error with barrier function |

The example supports three optimization modes controlled by the `adjust` parameter:
- `'Kp'`: Optimize only proportional gain (1D optimization)
- `'Ki'`: Optimize only integral gain (1D optimization)  
- `'Kpi'`: Optimize both gains simultaneously (2D optimization)

Key configuration parameters:
- `max_episode_steps = 600`: Simulation steps per episode
- `num_episodes = 10`: Number of SafeOpt iterations
- `i_ref = [15, 0, 0]`: Current reference in dq0 coordinates

Sources: [examples/single_inverter_current_control_safe_opt.py:23-42](), [examples/single_inverter_current_control_safe_opt.py:130-169]()

### Voltage-Current Cascaded Control

The `single_inverter_voltage_current_control_safe_opt.py` example shows cascaded PI-PI voltage and current control optimization.

```mermaid
graph TB
    subgraph "Control Structure"
        VoltagePI["Voltage PI Controller"]
        CurrentPI["Current PI Controller"]
        DroopCtrl["Droop Controller"]
        
        VoltagePI --> CurrentPI
        DroopCtrl --> VoltagePI
    end
    
    subgraph "Optimization Parameters"
        MutableParams["mutable_params"]
        CurrentP["currentP: MutableFloat"]
        CurrentI["currentI: MutableFloat"] 
        VoltageP["voltageP: MutableFloat"]
        VoltageI["voltageI: MutableFloat"]
        
        MutableParams --> CurrentP
        MutableParams --> CurrentI
        MutableParams --> VoltageP
        MutableParams --> VoltageI
    end
    
    subgraph "Controller Implementation"
        MultiPhaseDQ0["MultiPhaseDQ0PIPIController"]
        VoltagePIParams["voltage_dqp_iparams"]
        CurrentPIParams["current_dqp_iparams"]
        
        VoltagePIParams --> MultiPhaseDQ0
        CurrentPIParams --> MultiPhaseDQ0
    end
    
    CurrentP --> CurrentPIParams
    CurrentI --> CurrentPIParams
    VoltageP --> VoltagePIParams
    VoltageI --> VoltagePIParams
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:124-143]()

## Multi-Inverter Examples

### Static Droop Control

The `two_inverter_static_droop_control.py` example demonstrates parallel operation of two inverters with complementary control strategies.

| Inverter | Controller Type | Role | Key Parameters |
|----------|----------------|------|----------------|
| Master | `MultiPhaseDQ0PIPIController` | Voltage forming | Voltage PI + Current PI + Droop |
| Slave | `MultiPhaseDQCurrentController` | Current sourcing | Current PI + PLL + Inverse Droop |

The example includes a dynamic load step function that doubles the load resistance after 0.2 seconds:

```python
def load_step(t, gain):
    return 1 * gain if t < .2 else 2 * gain
```

Sources: [examples/two_inverter_static_droop_control.py:38-47](), [examples/two_inverter_static_droop_control.py:49-85]()

### Droop Parameter Optimization

The `two_inverter_droop_safe_opt.py` example optimizes droop controller parameters for both inverters using SafeOpt.

```mermaid
graph TB
    subgraph "Optimization Parameters"
        MutableParams["mutable_params"]
        PDroopMaster["pDroop_master: MutableFloat"]
        PDroopSlave["pDroop_slave: MutableFloat"]
        QDroopMaster["qDroop_master: MutableFloat"]
        QDroopSlave["qDroop_slave: MutableFloat"]
        
        MutableParams --> PDroopMaster
        MutableParams --> PDroopSlave
        MutableParams --> QDroopMaster
        MutableParams --> QDroopSlave
    end
    
    subgraph "Master Controller"
        DroopParamMaster["DroopParams"]
        QDroopParamMaster["DroopParams"]
        MultiPhaseDQ0Master["MultiPhaseDQ0PIPIController"]
        
        PDroopMaster --> DroopParamMaster
        QDroopMaster --> QDroopParamMaster
        DroopParamMaster --> MultiPhaseDQ0Master
        QDroopParamMaster --> MultiPhaseDQ0Master
    end
    
    subgraph "Slave Controller"
        InverseDroopParam["InverseDroopParams"]
        InverseQDroopParam["InverseDroopParams"]
        MultiPhaseDQSlave["MultiPhaseDQCurrentController"]
        
        PDroopSlave --> InverseDroopParam
        QDroopSlave --> InverseQDroopParam
        InverseDroopParam --> MultiPhaseDQSlave
        InverseQDroopParam --> MultiPhaseDQSlave
    end
```

Sources: [examples/two_inverter_droop_safe_opt.py:130-143](), [examples/two_inverter_droop_safe_opt.py:145-164]()

## SafeOpt Optimization Framework

### Common SafeOpt Configuration Pattern

All SafeOpt examples follow a consistent configuration pattern with these key components:

| Parameter | Purpose | Typical Values |
|-----------|---------|---------------|
| `bounds` | Parameter search space | Controller-specific ranges |
| `kernel` | Gaussian Process kernel | `GPy.kern.Matern32` |
| `safe_threshold` | Safety constraint factor | 0.0 to 1.0 |
| `explore_threshold` | Exploration stopping criterion | 0.0 |
| `abort_reward` | Penalty for constraint violation | Negative multiple of `j_min` |

### Reward Function Structure

```mermaid
graph TB
    subgraph "Reward Function Components"
        RewardClass["Reward Class"]
        SetIdx["set_idx()"]
        RewFun["rew_fun()"]
        
        RewardClass --> SetIdx
        RewardClass --> RewFun
    end
    
    subgraph "Error Calculation"
        ControlError["Control Error"]
        MRE["Mean Root Error"]
        BarrierFunction["Barrier Function"]
        
        ControlError --> MRE
        ControlError --> BarrierFunction
    end
    
    subgraph "Measurements"
        Observations["observations"]
        Setpoints["setpoints"]
        Limits["current/voltage limits"]
        
        Observations --> ControlError
        Setpoints --> ControlError
        Limits --> BarrierFunction
    end
    
    RewFun --> ControlError
    MRE --> NegativeReward["Negative Reward"]
    BarrierFunction --> NegativeReward
```

Sources: [examples/single_inverter_current_control_safe_opt.py:44-84](), [examples/single_inverter_voltage_current_control_safe_opt.py:40-84]()

### Gaussian Process Configuration

The examples use `GPy.kern.Matern32` kernels with automatic relevance determination (ARD):

```python
kernel = GPy.kern.Matern32(input_dim=len(bounds), variance=prior_var, 
                          lengthscale=lengthscale, ARD=True)
```

Parameter bounds and lengthscales are controller-specific:
- Current control: `Kp` bounds `(0.00, 0.03)`, `Ki` bounds `(0, 300)`
- Voltage control: Similar ranges for both voltage and current PI parameters
- Droop control: Power droop `(0, 100000)`, reactive droop `(0, 3000)`

Sources: [examples/single_inverter_current_control_safe_opt.py:95-127](), [examples/two_inverter_droop_safe_opt.py:103-124]()

## Visualization and Results

### Plot Configuration

All examples use `PlotTmpl` for customized visualization:

```python
PlotTmpl([f'lc1.inductor{i}.i' for i in '123'], callback=xylables)
```

Common plot types include:
- **Inductor currents**: Three-phase currents through LC filter inductors
- **Capacitor voltages**: Three-phase voltages across LC filter capacitors  
- **Power measurements**: Instantaneous power for each inverter
- **Frequency**: Grid frequency from PLL measurements

### Result Storage and Analysis

SafeOpt examples save results using `FullHistory`:

```python
agent.history.df.to_csv(save_folder + '/result.csv')
```

Results include:
- Parameter values for each iteration
- Performance metric `J` values
- Best parameter set identification
- Convergence plots and performance visualization

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:175-213](), [examples/two_inverter_droop_safe_opt.py:200-252]()

## Advanced Topics

### Dynamic Load Modeling

Examples include time-varying load functions using `functools.partial`:

```python
model_params={'rl1.resistor1.R': partial(load_step, gain=20)}
```

Load step functions simulate realistic disturbances:
- Load doubling at specific times
- Resistance and inductance variations
- Coordinated multi-phase load changes

### Parameter Bounds and Safety

Safety constraints prevent parameter values that could:
- Violate current limits (`i_lim`)
- Cause system instability
- Exceed hardware capabilities

The barrier function implementation uses logarithmic penalties:

```python
barrier = -np.sum(mu * np.log(1 - np.maximum(np.abs(current) - i_nom, 0) / (i_lim - i_nom)))
```

Sources: [examples/single_inverter_current_control_safe_opt.py:79-81](), [examples/two_inverter_static_droop_control.py:94-100]()

---

