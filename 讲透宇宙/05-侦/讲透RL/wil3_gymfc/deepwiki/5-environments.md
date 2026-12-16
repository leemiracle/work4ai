<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 5 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gymfc_nf/envs/base.py](examples/gymfc_nf/envs/base.py)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)

</details>



This document covers the reinforcement learning environment system in GymFC, which provides the interface between RL agents and flight control simulation. Environments define how agents interact with quadcopter dynamics, including action spaces, observation spaces, reward functions, and episode management.

For information about the underlying simulation interface, see [FlightControlEnv](#3.1). For training examples using these environments, see [Training and Examples](#6).

## Environment Architecture

The GymFC environment system follows a layered architecture that bridges OpenAI Gym interfaces with flight control simulation:

```mermaid
graph TB
    subgraph "RL Agent Layer"
        Agent["RL Agent<br/>(PPO, etc.)"]
    end
    
    subgraph "OpenAI Gym Interface"
        GymEnv["gym.Env<br/>Standard Interface"]
        ActionSpace["action_space<br/>Box(-1,1)^4"]
        ObsSpace["observation_space<br/>Box(-inf,inf)"]
    end
    
    subgraph "GymFC Environment Layer"
        BaseEnv["BaseEnv<br/>examples/gymfc_nf/envs/base.py"]
        CustomEnvs["Custom Environments<br/>(User Implementations)"]
    end
    
    subgraph "Flight Control Interface"
        FlightControlEnv["FlightControlEnv<br/>gymfc.envs.fc_env"]
        StepSim["step_sim()"]
        ActionToControl["action_to_control_signal()"]
    end
    
    subgraph "Simulation Backend"
        GazeboSim["Gazebo Simulation<br/>+ Plugins"]
    end
    
    Agent --> GymEnv
    GymEnv --> ActionSpace
    GymEnv --> ObsSpace
    GymEnv --> BaseEnv
    
    BaseEnv --> CustomEnvs
    BaseEnv --> FlightControlEnv
    
    FlightControlEnv --> StepSim
    FlightControlEnv --> ActionToControl
    FlightControlEnv --> GazeboSim
    
    CustomEnvs -.-> "compute_reward()"
    CustomEnvs -.-> "update_setpoint()"
```

**Environment Hierarchy Overview**

Sources: [examples/gymfc_nf/envs/base.py:9-65](), [gymfc/envs/__init__.py:1-6]()

## Base Environment Classes

The environment system is built on a hierarchy of base classes that provide increasing levels of functionality:

| Class | Location | Purpose |
|-------|----------|---------|
| `gym.Env` | OpenAI Gym | Standard RL environment interface |
| `FlightControlEnv` | `gymfc.envs.fc_env` | Flight control simulation interface |
| `BaseEnv` | `examples/gymfc_nf/envs/base.py` | Complete environment foundation |

### BaseEnv Implementation

The `BaseEnv` class provides a complete environment implementation that custom environments can extend:

```mermaid
classDiagram
    class BaseEnv {
        +max_sim_time: float
        +state_fn: function
        +action_space: Box
        +observation_space: Box
        +np_random: RandomState
        +sample_noise: function
        +step_callback: function
        
        +__init__(max_sim_time, state_fn)
        +set_aircraft_model(model)
        +step(action) state, reward, done, info
        +reset() state
        +seed(seed) [seed]
        +action_to_control_signal(action, action_low, action_high)
        +compute_reward()* float
        +update_setpoint()*
    }
    
    class FlightControlEnv {
        +step_sim(control_signal)
        +reset()
        +aircraft_config: str
    }
    
    class gym_Env {
        +action_space: Space
        +observation_space: Space
        +step(action)
        +reset()
        +seed(seed)
    }
    
    BaseEnv --|> FlightControlEnv
    BaseEnv --|> gym_Env
    
    note for BaseEnv "Abstract methods marked with *\nmust be implemented by subclasses"
```

**Core Environment Class Structure**

Sources: [examples/gymfc_nf/envs/base.py:9-42](), [examples/gymfc_nf/envs/base.py:67-105]()

## Environment Interface

### Action and Observation Spaces

The `BaseEnv` defines standard action and observation spaces for flight control:

**Action Space**
- Type: `Box(-1, 1, shape=(4,), dtype=float32)`
- Represents normalized motor commands for roll, pitch, yaw, and thrust
- Values are converted to motor control signals via `action_to_control_signal()`

**Observation Space**  
- Type: `Box(-inf, inf, shape=(n,), dtype=float32)`
- Dimensionality determined by the `state_fn` function
- Typically includes angular velocity errors, control outputs, and sensor data

Sources: [examples/gymfc_nf/envs/base.py:37-41]()

### Step Cycle Implementation

The environment step cycle follows this sequence:

```mermaid
sequenceDiagram
    participant Agent
    participant BaseEnv
    participant FlightControlEnv
    participant Simulation
    
    Agent->>BaseEnv: "step(action)"
    BaseEnv->>BaseEnv: "action_to_control_signal()"
    BaseEnv->>FlightControlEnv: "step_sim(control_signal)"
    FlightControlEnv->>Simulation: "Send control commands"
    Simulation->>FlightControlEnv: "Return sensor data"
    FlightControlEnv->>BaseEnv: "obs (IMU data)"
    BaseEnv->>BaseEnv: "apply sample_noise()"
    BaseEnv->>BaseEnv: "compute_reward()"
    BaseEnv->>BaseEnv: "update_setpoint()"
    BaseEnv->>BaseEnv: "state_fn(self)"
    BaseEnv->>Agent: "state, reward, done, info"
```

**Environment Step Processing Flow**

Sources: [examples/gymfc_nf/envs/base.py:67-105]()

## Environment Lifecycle

### Initialization and Configuration

Environment initialization requires several steps:

1. **Base Initialization**: Set simulation parameters and state function
2. **Aircraft Model**: Call `set_aircraft_model()` with SDF path
3. **Seeding**: Call `seed()` to initialize random number generator
4. **Reset**: Call `reset()` to start first episode

```mermaid
graph LR
    Create["BaseEnv()"] --> SetModel["set_aircraft_model()"]
    SetModel --> Seed["seed()"]
    Seed --> Reset["reset()"]
    Reset --> Ready["Ready for Training"]
    
    Create --> StateFunc["state_fn parameter"]
    Create --> MaxTime["max_sim_time parameter"]
```

**Environment Setup Sequence**

Sources: [examples/gymfc_nf/envs/base.py:10-34](), [examples/gymfc_nf/envs/base.py:52-65]()

### State Management

The environment maintains several key state variables:

| Variable | Purpose | Source |
|----------|---------|---------|
| `angular_rate_sp` | Target angular velocity setpoint | `update_setpoint()` |
| `angular_rate` | Measured angular velocity (with noise) | IMU + `sample_noise()` |
| `true_error` | Actual error without noise | For reward computation |
| `measured_error` | Error with sensor noise | For agent observation |
| `y` | Current control outputs | `action_to_control_signal()` |

Sources: [examples/gymfc_nf/envs/base.py:118-142](), [examples/gymfc_nf/envs/base.py:84-88]()

## Custom Environment Development

To create custom environments, inherit from `BaseEnv` and implement the abstract methods:

### Required Implementations

**`compute_reward()`**: Calculate reward based on current state
- Access `self.true_error` for unnoised error measurements
- Access `self.measured_error` for noisy measurements  
- Access `self.y` for current control outputs
- Return float reward value

**`update_setpoint()`**: Generate next angular velocity target
- Modify `self.angular_rate_sp` with new setpoint
- Called after each step to advance episode progression
- Use `self.np_random` for consistent random sampling

### Extension Points

The `BaseEnv` provides several extension mechanisms:

- **`state_fn`**: Custom function defining observation vector
- **`sample_noise`**: Function for sensor noise simulation
- **`step_callback`**: Callback for custom step processing
- **`max_sim_time`**: Episode duration configuration

Sources: [examples/gymfc_nf/envs/base.py:154-159](), [examples/gymfc_nf/envs/base.py:46-50]()

### Domain Randomization Support

The environment supports domain randomization through the `sample_noise` function:

```mermaid
graph TB
    IMUData["IMU Angular Velocity<br/>imu_angular_velocity_rpy"] --> NoiseFunc["sample_noise(self)"]
    NoiseFunc --> MeasuredRate["angular_rate<br/>(with noise)"]
    MeasuredRate --> MeasuredError["measured_error<br/>(for agent)"]
    
    IMUData --> TrueError["true_error<br/>(for rewards)"]
    
    subgraph "Noise Function Interface"
        SampleNoise["sample_noise = lambda self: noise_vector"]
    end
```

**Sensor Noise Application Pipeline**

Sources: [examples/gymfc_nf/envs/base.py:84-87](), [examples/gymfc_nf/envs/base.py:46]()

---

