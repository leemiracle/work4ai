<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 4 Control Systems · fetched 2026-12-07 -->

# Control Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)

</details>



This document covers the control system framework used in the OpenModelica Microgrid Gym. The control systems implement various inverter control strategies including PI controllers, droop controllers, and phase-locked loops (PLLs), along with safe optimization algorithms for automatic parameter tuning.

For information about the network components that these controllers operate on, see [Network Configuration](#3). For details about the simulation environment integration, see [ModelicaEnv Simulation Environment](#2.1).

## Control System Architecture

The control system framework is built around a hierarchical architecture that separates controller implementations from optimization algorithms. Controllers are defined as standalone components that can be used with different agents and optimization strategies.

### Controller Hierarchy

```mermaid
graph TD
    Controller["Controller Base"] --> PIController["PI Controller"]
    Controller --> DroopController["Droop Controller"]
    Controller --> PLLController["PLL Controller"]
    
    PIController --> MultiPhaseDQ0PIPIController["MultiPhaseDQ0PIPIController"]
    PIController --> MultiPhaseDQCurrentSourcingController["MultiPhaseDQCurrentSourcingController"]
    PIController --> MultiPhaseDQCurrentController["MultiPhaseDQCurrentController"]
    
    DroopController --> DroopParams["DroopParams"]
    DroopController --> InverseDroopParams["InverseDroopParams"]
    
    PLLController --> PLLParams["PLLParams"]
    
    subgraph "Parameter Management"
        PI_params["PI_params"]
        MutableFloat["MutableFloat"]
        StaticFloat["Static Values"]
    end
    
    PI_params --> MultiPhaseDQ0PIPIController
    PI_params --> MultiPhaseDQCurrentSourcingController
    PI_params --> MultiPhaseDQCurrentController
    
    MutableFloat --> PI_params
    StaticFloat --> PI_params
    
    DroopParams --> MultiPhaseDQ0PIPIController
    InverseDroopParams --> MultiPhaseDQCurrentController
    PLLParams --> MultiPhaseDQCurrentController
```

Sources: [examples/single_inverter_current_control_safe_opt.py:18-19](), [examples/single_inverter_voltage_current_control_safe_opt.py:19](), [examples/two_inverter_static_droop_control.py:17-18]()

### Control System Data Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent (SafeOptAgent/StaticControlAgent)"
    participant Controller as "Controller Implementation"
    participant Optimizer as "SafeOpt Algorithm"
    participant Env as "ModelicaEnv"
    participant FMU as "OpenModelica FMU"
    
    Agent->>Controller: "Initialize with parameters"
    Controller->>Controller: "Setup PI/Droop/PLL parameters"
    
    loop "Simulation Step"
        Env->>FMU: "Get measurements (i_abc, v_abc)"
        FMU->>Controller: "Sensor data"
        Controller->>Controller: "Transform abc → dq0"
        Controller->>Controller: "Calculate PI control outputs"
        Controller->>Controller: "Apply droop corrections"
        Controller->>Controller: "Transform dq0 → abc"
        Controller->>FMU: "Control signals (PWM)"
        FMU->>Env: "Updated state"
    end
    
    Env->>Agent: "Performance metrics"
    Agent->>Optimizer: "Evaluate performance"
    Optimizer->>Agent: "New parameter suggestions"
    Agent->>Controller: "Update mutable parameters"
```

Sources: [examples/single_inverter_current_control_safe_opt.py:151-168](), [examples/single_inverter_voltage_current_control_safe_opt.py:141-161]()

## Controller Types

### Voltage-Forming Controllers

The `MultiPhaseDQ0PIPIController` implements cascaded voltage and current control for grid-forming inverters. It combines voltage control, current control, and droop control in a hierarchical structure.

**Key Features:**
- Outer voltage control loop with PI controller
- Inner current control loop with PI controller  
- Active power droop control (P/f droop)
- Reactive power droop control (Q/V droop)
- Coordinate transformation between abc and dq0 reference frames

**Implementation:**
```python
# Voltage control PI parameters
voltage_dqp_iparams = PI_params(kP=0.025, kI=60, limits=(-i_lim, i_lim))
# Current control PI parameters  
current_dqp_iparams = PI_params(kP=0.012, kI=90, limits=(-1, 1))
# Droop parameters
droop_param = DroopParams(DroopGain, 0.005, freq_nom)
qdroop_param = DroopParams(QDroopGain, 0.002, v_nom)

# Controller instantiation
ctrl = MultiPhaseDQ0PIPIController(voltage_dqp_iparams, current_dqp_iparams, 
                                   droop_param, qdroop_param, ts_sim=delta_t)
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:127-144](), [examples/two_inverter_static_droop_control.py:55-64]()

### Current-Sourcing Controllers

The `MultiPhaseDQCurrentSourcingController` implements current control for grid-following inverters that track current references.

**Key Features:**
- Direct current control with PI controller
- Current limiting and saturation handling
- Reference tracking in dq0 coordinates

**Implementation:**
```python
# Current control PI parameters
current_dqp_iparams = PI_params(kP=5e-3, kI=115, limits=(-1, 1))

# Controller instantiation
ctrl = MultiPhaseDQCurrentSourcingController(current_dqp_iparams, ts_sim=net.ts, 
                                            f_nom=net.freq_nom, ts_ctrl=1e-4)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:139-153]()

### Grid-Following Controllers

The `MultiPhaseDQCurrentController` implements current control with phase-locked loop (PLL) for grid-following inverters.

**Key Features:**
- PLL for grid synchronization
- Current control with PI controller
- Inverse droop control for load sharing
- Frequency and voltage tracking

**Implementation:**
```python
# Current control and PLL parameters
current_dqp_iparams = PI_params(kP=0.005, kI=200, limits=(-1, 1))
pll_params = PLLParams(kP=10, kI=200, limits=None, f_nom=freq_nom)
droop_param = InverseDroopParams(DroopGain, delta_t, freq_nom, tau_filt=0.04)

# Controller instantiation
ctrl = MultiPhaseDQCurrentController(current_dqp_iparams, pll_params, i_lim,
                                    droop_param, qdroop_param, ts_sim=delta_t)
```

Sources: [examples/two_inverter_static_droop_control.py:69-78](), [examples/two_inverter_droop_safe_opt.py:157-164]()

## Parameter Management

### Mutable Parameters

The framework uses `MutableFloat` objects to enable parameter optimization while maintaining type safety and bounds checking.

```mermaid
graph TD
    MutableFloat["MutableFloat"] --> PI_params["PI_params"]
    MutableFloat --> DroopParams["DroopParams"]
    MutableFloat --> PLLParams["PLLParams"]
    
    PI_params --> kP["kP: Proportional Gain"]
    PI_params --> kI["kI: Integral Gain"]
    PI_params --> limits["limits: Output Limits"]
    
    DroopParams --> droop_gain["Droop Gain"]
    DroopParams --> tau_filt["tau_filt: Filter Time"]
    DroopParams --> nom_value["Nominal Value"]
    
    PLLParams --> pll_kP["PLL kP"]
    PLLParams --> pll_kI["PLL kI"]
    PLLParams --> f_nom["f_nom: Nominal Frequency"]
    
    subgraph "Optimization"
        SafeOptAgent["SafeOptAgent"]
        bounds["Parameter Bounds"]
        kernel["GP Kernel"]
    end
    
    SafeOptAgent --> MutableFloat
    bounds --> SafeOptAgent
    kernel --> SafeOptAgent
```

Sources: [examples/single_inverter_current_control_safe_opt.py:136-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-125]()

### Parameter Configuration Examples

**Single Parameter Optimization:**
```python
# Optimize only proportional gain
mutable_params = dict(currentP=MutableFloat(5e-3))
current_dqp_iparams = PI_params(kP=mutable_params['currentP'], kI=115, limits=(-1, 1))
```

**Multi-Parameter Optimization:**
```python
# Optimize current and voltage controller gains
mutable_params = dict(currentP=MutableFloat(10e-3), currentI=MutableFloat(10),
                      voltageP=MutableFloat(25e-3), voltageI=MutableFloat(60))
```

Sources: [examples/single_inverter_current_control_safe_opt.py:136-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-125]()

## Safe Optimization Framework

### SafeOpt Algorithm Integration

The `SafeOptAgent` implements safe Bayesian optimization using Gaussian processes to tune controller parameters while maintaining safety constraints.

```mermaid
graph TD
    SafeOptAgent["SafeOptAgent"] --> GPRegressor["Gaussian Process"]
    SafeOptAgent --> SafetyConstraints["Safety Constraints"]
    SafeOptAgent --> MutableParams["Mutable Parameters"]
    
    GPRegressor --> Kernel["Matern32 Kernel"]
    GPRegressor --> Hyperparams["Hyperparameters"]
    
    SafetyConstraints --> bounds["Parameter Bounds"]
    SafetyConstraints --> safe_threshold["Safe Threshold"]
    SafetyConstraints --> j_min["Minimum Performance"]
    
    MutableParams --> Controllers["Controller Parameters"]
    
    subgraph "Optimization Loop"
        EvaluateParams["Evaluate Parameters"]
        UpdateGP["Update GP Model"]
        SelectNext["Select Next Parameters"]
        CheckSafety["Check Safety Constraints"]
    end
    
    EvaluateParams --> UpdateGP
    UpdateGP --> SelectNext
    SelectNext --> CheckSafety
    CheckSafety --> EvaluateParams
    
    Controllers --> EvaluateParams
    GPRegressor --> SelectNext
    SafetyConstraints --> CheckSafety
```

Sources: [examples/single_inverter_current_control_safe_opt.py:88-128](), [examples/single_inverter_voltage_current_control_safe_opt.py:89-119]()

### Optimization Configuration

**Gaussian Process Setup:**
```python
# GP kernel configuration
kernel = GPy.kern.Matern32(input_dim=len(bounds), variance=prior_var, 
                          lengthscale=lengthscale, ARD=True)

# SafeOpt parameters
agent = SafeOptAgent(mutable_params, abort_reward, j_min, kernel,
                     dict(bounds=bounds, noise_var=noise_var, prior_mean=prior_mean,
                          safe_threshold=safe_threshold, explore_threshold=explore_threshold),
                     [ctrl], obs_template, history=FullHistory())
```

**Safety Constraints:**
- `bounds`: Parameter bounds defining feasible region
- `safe_threshold`: Minimum acceptable performance relative to initial performance
- `j_min`: Absolute minimum performance threshold
- `abort_reward`: Penalty for constraint violations

Sources: [examples/single_inverter_current_control_safe_opt.py:160-168](), [examples/two_inverter_droop_safe_opt.py:171-185]()

### Reward Functions

Custom reward functions evaluate controller performance and implement barrier functions for safety constraints.

**Current Control Reward:**
```python
def rew_fun(self, cols: List[str], data: np.ndarray, risk) -> float:
    # Calculate control error using mean-root-error metric
    error = (np.sum((np.abs((ISPabc_master - Iabc_master)) / i_lim) ** 0.5, axis=0) \
             + -np.sum(mu * np.log(1 - np.maximum(np.abs(Iabc_master) - i_nom, 0) / (i_lim - i_nom)), axis=0)) \
             / max_episode_steps
    return -error.squeeze()
```

**Voltage Control Reward:**
```python
def rew_fun(self, cols: List[str], data: np.ndarray, risk) -> float:
    # Combined current and voltage control error
    error = np.sum((np.abs((isp_abc_master - iabc_master)) / i_lim) ** 0.5, axis=0) \
            + -np.sum(mu * np.log(1 - np.maximum(np.abs(iabc_master) - i_nom, 0) / (i_lim - i_nom)), axis=0) \
            + np.sum((np.abs((vsp_abc_master - vabc_master)) / net.v_nom) ** 0.5, axis=0)
    return -error.squeeze()
```

Sources: [examples/single_inverter_current_control_safe_opt.py:54-84](), [examples/single_inverter_voltage_current_control_safe_opt.py:51-85]()

## Integration with Simulation Environment

### Agent-Controller Interface

Controllers are integrated with the simulation environment through agent classes that manage the control loop execution.

**StaticControlAgent:**
- Executes controllers with fixed parameters
- Used for validation and baseline comparison
- No parameter optimization

**SafeOptAgent:**
- Executes controllers with adaptive parameters
- Implements SafeOpt optimization algorithm
- Maintains safety constraints during optimization

```python
# Static control agent
agent = StaticControlAgent(ctrl, obs_template)

# Safe optimization agent
agent = SafeOptAgent(mutable_params, abort_reward, j_min, kernel,
                     safeopt_params, ctrl, obs_template, history=FullHistory())
```

Sources: [examples/two_inverter_static_droop_control.py:81-85](), [examples/single_inverter_current_control_safe_opt.py:160-168]()

### Observation Templates

Observation templates define which measurements from the FMU are provided to each controller.

```python
# Single inverter observation template
obs_template = dict(master=[[f'lc1.inductor{k}.i' for k in '123'],
                            [f'lc1.capacitor{k}.v' for k in '123']])

# Multi-inverter observation template  
obs_template = {'master': [[f'lc1.inductor{k}.i' for k in '123'],
                           [f'lc1.capacitor{k}.v' for k in '123']],
                'slave': [[f'lcl1.inductor{k}.i' for k in '123'],
                          [f'lcl1.capacitor{k}.v' for k in '123'],
                          np.zeros(3)]}
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:157-159](), [examples/two_inverter_static_droop_control.py:81-85]()

---

