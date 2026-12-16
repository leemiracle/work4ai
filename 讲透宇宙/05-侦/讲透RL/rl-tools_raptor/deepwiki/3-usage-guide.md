<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 3 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This page provides comprehensive documentation on how to use the Raptor foundation policy across different deployment contexts. The Raptor policy is a pre-trained GRU-based neural network that can control quadrotors at 100 Hz. This guide covers:

- Python API usage for custom simulators and research
- L2F simulator integration with visualization
- C++ embedded deployment to flight controllers
- Observation and action specifications
- Control frequency configuration

For detailed API reference documentation, see [API Reference](#8.1). For information about the neural network architecture itself, see [Policy Neural Network Architecture](#5.1). For training the policy from scratch, see [Training Pipeline](#4).

Sources: [README.md:1-243]()

---

## Overview of Usage Contexts

The Raptor policy can be deployed in three primary contexts, each with different interfaces and requirements:

### Usage Context Comparison

| Context | Interface | Use Case | Control Frequency | Dependencies |
|---------|-----------|----------|-------------------|--------------|
| Custom Python Simulator | `foundation_policy.Raptor` class | Research, custom physics | 100 Hz nominal | `pip install foundation-policy` |
| L2F Simulator | `foundation_policy.Raptor` + `l2f` + `ui-server` | Visualization, demos | 100 Hz | `pip install l2f ui-server foundation-policy` |
| Embedded Flight Controller | C++ `rl_tools_adapter.cpp` | Real hardware deployment | 100-400 Hz | rl-tools submodule, flight controller firmware |

### Deployment Architecture by Context

```mermaid
graph TB
    subgraph "Context 1: Custom Python Simulator"
        CustomCode["User Python Script"]
        RaptorPy["foundation_policy.Raptor"]
        CustomSim["User Simulator<br/>(custom physics)"]
        
        CustomCode -->|"import"| RaptorPy
        CustomCode -->|"observation"| RaptorPy
        RaptorPy -->|"action"| CustomCode
        CustomCode -->|"step(action)"| CustomSim
        CustomSim -->|"state"| CustomCode
    end
    
    subgraph "Context 2: L2F Simulator"
        L2FScript["Python Script<br/>with asyncio"]
        RaptorL2F["foundation_policy.Raptor"]
        L2FEnv["l2f.vector.VectorEnvironment"]
        UIServer["ui-server<br/>localhost:13337"]
        Browser["Web Browser<br/>3D Visualization"]
        
        L2FScript -->|"evaluate_step()"| RaptorL2F
        L2FScript -->|"vector.step()"| L2FEnv
        L2FScript -->|"WebSocket"| UIServer
        UIServer -->|"render"| Browser
    end
    
    subgraph "Context 3: Embedded C++ Deployment"
        FirmwareLoop["Flight Controller<br/>Main Loop<br/>(400Hz)"]
        RLToolsAdapter["rl_tools_adapter.cpp<br/>rl_tools_inference_applications_l2f_control()"]
        PolicyBlob["blob/policy.h<br/>checkpoint::actor::module"]
        Hardware["IMU + Motors"]
        
        FirmwareLoop -->|"observation"| RLToolsAdapter
        RLToolsAdapter -->|"inference"| PolicyBlob
        PolicyBlob -->|"action"| RLToolsAdapter
        RLToolsAdapter -->|"motor commands"| Hardware
        Hardware -->|"sensor data"| FirmwareLoop
    end
```

Sources: [README.md:13-177]()

---

## Python API Usage

### Installation

Install the foundation policy package:

```bash
pip install foundation-policy==1.0.1
```

### Basic Python Integration

The core interface is the `Raptor` class from the `foundation_policy` module. The basic usage pattern involves:

1. Import and instantiate the `Raptor` class
2. Call `reset()` to initialize internal state
3. Call `evaluate_step(observation)` in a loop to get actions
4. Pass actions to your simulator

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Raptor as "foundation_policy.Raptor"
    participant Sim as "Simulator"
    
    User->>Raptor: "policy = Raptor()"
    User->>Raptor: "policy.reset()"
    
    loop "Simulation Loop (100 Hz)"
        Sim->>User: "position, orientation,<br/>velocity, angular_velocity"
        User->>User: "construct observation<br/>[pos, R.flatten(), vel, omega, action]"
        User->>Raptor: "evaluate_step(observation)"
        Raptor->>User: "action [4-dim]"
        User->>Sim: "simulation.step(action)"
    end
```

### Code Example: Custom Simulator

From [README.md:14-26]():

```python
from foundation_policy import Raptor
policy = Raptor()
policy.reset()
for simulation_step in range(1000):
    observation = np.array([[*sim.position, *R(sim.orientation).flatten(), 
                            *sim.linear_velocity, *sim.angular_velocity, 
                            *sim.action]])
    action = policy.evaluate_step(observation)[0]  # works on batches by default
    simulation.step(action)  # simulation dt=10 ms
```

### Observation and Action Format

**Observation (22-dimensional):**
- Position (3-dim): Absolute position in meters, FLU frame
- Orientation (9-dim): Flattened row-major rotation matrix
- Linear Velocity (3-dim): m/s in FLU frame
- Angular Velocity (3-dim): rad/s in body frame
- Previous Action (4-dim): Previous motor commands (same normalization)

**Action (4-dimensional):**
- Motor commands normalized to [-1, 1]
- Order: [front-right, back-right, back-left, front-left]
- Conversion: `rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm`

**Axis Convention:**
- FLU (Forward-Left-Up): x=forward, y=left, z=up
- All position, orientation, linear velocity, and angular velocity must be converted to FLU

Sources: [README.md:23-34]()

---

## L2F Simulator Integration

### Installation

The L2F simulator provides a vectorized physics engine and WebSocket-based 3D visualization:

```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
```

### L2F Components and Data Flow

```mermaid
graph LR
    subgraph "Python Process"
        MainLoop["main() async function"]
        VectorEnv["l2f.vector.VectorEnvironment<br/>(8 parallel envs)"]
        Policy["foundation_policy.Raptor"]
        RNG["l2f.vector.VectorRng"]
        Params["l2f.vector.VectorParameters"]
        State["l2f.vector.VectorState"]
    end
    
    subgraph "UI Server Process"
        UIServer["ui-server<br/>localhost:13337"]
        WebSocket["WebSocket<br/>/backend endpoint"]
    end
    
    subgraph "Browser"
        UI["3D Visualization"]
    end
    
    MainLoop -->|"vector.observe()"| VectorEnv
    VectorEnv -->|"observation[8x22]"| Policy
    Policy -->|"action[8x4]"| MainLoop
    MainLoop -->|"vector.step()"| VectorEnv
    VectorEnv -->|"next_state"| State
    MainLoop -->|"set_state_action_message()"| WebSocket
    WebSocket --> UIServer
    UIServer --> UI
```

### L2F Usage Pattern

From [README.md:39-114](), the key steps are:

1. Initialize `ui-server` in background
2. Create vectorized environment (`l2f.vector.VectorEnvironment`)
3. Connect to UI server via WebSocket
4. Sample initial parameters and state
5. Run simulation loop:
   - Observe state → observation
   - Policy inference → action
   - Step environment → next_state
   - Send state/action to UI server
   - Sleep for dt

### Key L2F Classes and Functions

| Class/Function | Purpose | Key Parameters |
|----------------|---------|----------------|
| `l2f.vector.VectorEnvironment` | Vectorized physics engine | `N_ENVIRONMENTS=8`, `OBSERVATION_DIM=22` |
| `l2f.vector.VectorState` | Container for 8 parallel states | `states[i].position`, `.orientation`, etc. |
| `vector.observe()` | Extract observations from state | `(device, env, params, state, observation, rng)` |
| `vector.step()` | Advance physics by dt | `(device, env, params, state, action, next_state, rng)` |
| `vector.set_state_action_message()` | Format for UI server | Returns JSON string for WebSocket |

Sources: [README.md:39-114]()

---

## C++ Embedded Deployment

### Architecture Overview

C++ deployment uses the `rl-tools` framework to execute the policy on embedded flight controllers. The policy is exported as a C++ header file (`blob/policy.h`) containing the trained weights and network structure.

```mermaid
graph TB
    subgraph "Flight Controller Firmware"
        MainLoop["Main Control Loop<br/>(e.g., 400 Hz)"]
        Adapter["rl_tools_adapter.cpp"]
        Config["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    end
    
    subgraph "rl-tools Framework"
        Operations["rl_tools/operations/arm.h<br/>Neural network operations"]
        Executor["rl_tools/inference/executor/executor.h"]
        Backend["rl_tools/inference/applications/l2f/c_backend.h"]
    end
    
    subgraph "Policy Blob"
        PolicyH["blob/policy.h<br/>rlt::checkpoint::actor::module"]
        Weights["Trained weights<br/>(GRU + Dense layers)"]
    end
    
    MainLoop -->|"current_time,<br/>observation"| Adapter
    Adapter -->|"rl_tools_inference_applications_l2f_control()"| Backend
    Backend -->|"inference"| Executor
    Executor -->|"forward pass"| PolicyH
    PolicyH -->|"read"| Weights
    Backend -->|"action"| Adapter
    Adapter -->|"motor commands"| MainLoop
    Config -.->|"compile-time config"| Backend
```

### C++ Integration Pattern

From [README.md:116-177](), the reference implementation structure:

```cpp
#include <rl_tools/operations/arm.h>
#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>
#include <rl_tools/inference/executor/executor.h>
#include "blob/policy.h"

// Call this in your control loop
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000,  // time in nanoseconds
    &observation,          // 22-dim float array
    &action               // 4-dim float output
);
```

### Configuration Structure

The `RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG` struct controls deployment behavior:

| Configuration Parameter | Purpose | Example Value |
|------------------------|---------|---------------|
| `CONTROL_INTERVAL_NATIVE_NS` | Native training frequency (always 10ms) | `10 * 1000 * 1000` (100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | Actual control loop frequency | `2.5 * 1000 * 1000` (400 Hz) |
| `FORCE_SYNC_NATIVE` | Steps between native state updates | `4` (for 400Hz / 100Hz) |
| `ACTION_HISTORY_LENGTH` | Previous actions to track | `1` |
| `TIMING_STATS_NUM_STEPS` | Performance measurement window | `100` |

### Control Frequency Configuration

```mermaid
stateDiagram-v2
    [*] --> ControlLoop: "Start at t=0"
    
    state ControlLoop {
        [*] --> Step1: "t=0ms"
        Step1 --> Step2: "2.5ms (INTERMEDIATE)"
        Step2 --> Step3: "5ms (INTERMEDIATE)"
        Step3 --> Step4: "7.5ms (INTERMEDIATE)"
        Step4 --> NativeUpdate: "10ms (NATIVE sync)"
        NativeUpdate --> Step1: "GRU state updated"
        
        note right of NativeUpdate
            Every 4 steps at 400Hz
            equals 10ms (100Hz native)
            FORCE_SYNC_NATIVE = 4
        end note
    }
    
    state if_state <<choice>>
    ControlLoop --> if_state
    if_state --> ControlLoop: "Continue"
    if_state --> [*]: "Stop"
```

**Key Principle:** The policy is trained at 100 Hz (`CONTROL_INTERVAL_NATIVE_NS = 10ms`). When running at higher frequencies (e.g., 400 Hz), the GRU latent state only advances every N steps, where N = (400 Hz / 100 Hz) = 4. This is configured via `FORCE_SYNC_NATIVE`.

Sources: [README.md:119-177]()

### Flight Controller Platform References

The repository provides reference implementations for multiple platforms in [rl-tools/embedded_platforms]():

| Platform | Repository | Key Integration File |
|----------|------------|---------------------|
| PX4 | `rl-tools/px4` | `external_modules/src/modules/rl_tools_policy/rl_tools_adapter.cpp` |
| Betaflight | `rl-tools/betaflight` | TBD in embedded_platforms |
| Crazyflie | `rl-tools/crazyflie-firmware` | TBD in embedded_platforms |
| M5StampFly | TBD | TBD in embedded_platforms |

Sources: [README.md:116-177]()

---

## Control Frequency and Latent State Synchronization

### Frequency Modes

The Raptor policy supports two control frequency modes:

1. **Native Mode (100 Hz)**: Policy runs at its training frequency
2. **Intermediate Mode (>100 Hz)**: Policy runs faster, GRU state advances every N steps

### Synchronization Mechanism

The rl-tools executor implements intelligent state management from [rl_tools/inference/applications/l2f/c_backend.h]():

```mermaid
graph LR
    subgraph "Every Call (e.g., 400 Hz)"
        A["rl_tools_inference_applications_l2f_control()"]
        B["Step counter++"]
        C{"step % FORCE_SYNC_NATIVE == 0?"}
    end
    
    subgraph "Conditional GRU Update"
        D["Advance GRU hidden state"]
        E["Full forward pass"]
    end
    
    subgraph "Every Call"
        F["Use cached GRU state"]
        G["Lightweight inference"]
        H["Return action"]
    end
    
    A --> B
    B --> C
    C -->|"Yes (every 4th)"| D
    C -->|"No (3 of 4)"| F
    D --> E
    E --> H
    F --> G
    G --> H
```

This technique allows the policy to run at high frequencies (e.g., 400 Hz on PX4) while maintaining the recurrent state progression at the training frequency (100 Hz), improving responsiveness without retraining.

Sources: [README.md:36-37](), [README.md:155-168]()

---

## Summary of Key Functions and Classes

### Python API

| Symbol | Type | Purpose | Location |
|--------|------|---------|----------|
| `foundation_policy.Raptor` | Class | Main policy interface | `pip install foundation-policy` |
| `.reset()` | Method | Initialize/reset internal state | Called once before simulation |
| `.evaluate_step(observation)` | Method | Inference on batch of observations | Returns actions, called at 100 Hz |
| `l2f.vector.VectorEnvironment` | Class | Vectorized physics engine | `pip install l2f` |
| `l2f.vector.observe()` | Function | Extract observations from state | Called before policy inference |
| `l2f.vector.step()` | Function | Advance physics simulation | Called after action received |

### C++ API

| Symbol | Type | Purpose | Location |
|--------|------|---------|----------|
| `rl_tools_inference_applications_l2f_control()` | Function | Main inference entry point | `rl_tools/inference/applications/l2f/c_backend.h` |
| `RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG` | Struct | Compile-time configuration | User-defined in adapter |
| `rlt::checkpoint::actor::module` | Variable | Policy neural network instance | `blob/policy.h` |
| `CONTROL_INTERVAL_NATIVE_NS` | Constant | Training frequency (10ms) | Configuration struct |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | Constant | Deployment frequency | Configuration struct |
| `FORCE_SYNC_NATIVE` | Constant | Steps per GRU update | Configuration struct |

Sources: [README.md:13-177]()

---

