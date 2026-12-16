<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · extra page Custom Simulator Integration · fetched 2026-12-07 -->

# Custom Simulator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides detailed guidance for integrating the Raptor foundation policy with custom simulation environments. It covers the Python API, observation and action space specifications, coordinate system conventions, and control frequency requirements. For integration with the l2f simulator specifically, see [l2f Simulator Integration](#3.1.2). For the complete policy neural network architecture, see [Policy Neural Network Architecture](#5.1). For observation and action specifications at the architectural level, see [Observation and Action Specifications](#5.4).

**Sources:** [README.md:1-243]()

---

## Installation

Install the `foundation-policy` Python package from PyPI:

```bash
pip install foundation-policy==1.0.1
```

This package provides the `Raptor` class, which encapsulates the pre-trained foundation policy for quadrotor control.

**Sources:** [README.md:14-17]()

---

## Basic Integration Pattern

The core integration pattern consists of three steps: policy initialization, state reset, and the control loop.

### Minimal Integration Example

```python
from foundation_policy import Raptor
import numpy as np

policy = Raptor()
policy.reset()

for simulation_step in range(1000):
    # Construct observation from simulator state
    observation = np.array([[
        *sim.position,
        *R(sim.orientation).flatten(),
        *sim.linear_velocity,
        *sim.angular_velocity,
        *sim.action
    ]])
    
    # Evaluate policy
    action = policy.evaluate_step(observation)[0]
    
    # Step simulator
    simulation.step(action)  # dt = 10 ms
```

**Sources:** [README.md:18-26]()

### Interaction Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Raptor as "Raptor Policy"
    participant Sim as "Custom Simulator"
    
    User->>Raptor: policy = Raptor()
    User->>Raptor: policy.reset()
    
    loop "Control Loop (100 Hz)"
        User->>Sim: "Read state"
        Sim-->>User: "position, orientation, velocities"
        User->>User: "Construct observation array"
        User->>Raptor: "action = policy.evaluate_step(observation)"
        Raptor-->>User: "action (4-dim)"
        User->>Sim: "simulation.step(action)"
        Sim->>Sim: "Physics integration (dt=10ms)"
    end
```

**Sources:** [README.md:18-26]()

---

## Observation Space Specification

The Raptor policy expects a 22-dimensional observation vector constructed from the quadrotor's state. The observation must be provided as a 2D numpy array with shape `(batch_size, 22)`. For single-step inference, use `batch_size=1`.

### Observation Vector Structure

| Indices | Dimension | Component | Description |
|---------|-----------|-----------|-------------|
| 0-2 | 3 | Position | Absolute position in meters (x, y, z) in FLU frame |
| 3-11 | 9 | Orientation | Flattened rotation matrix (row-major order) |
| 12-14 | 3 | Linear Velocity | Linear velocity in m/s (vx, vy, vz) in FLU frame |
| 15-17 | 3 | Angular Velocity | Angular velocity in rad/s (ωx, ωy, ωz) in body frame |
| 18-21 | 4 | Previous Action | Previous motor commands (normalized [-1, 1]) |

**Sources:** [README.md:27-33]()

### Observation Construction Diagram

```mermaid
graph LR
    subgraph "Simulator State"
        Pos["Position<br/>(3D vector)"]
        Ori["Orientation<br/>(rotation matrix)"]
        LinVel["Linear Velocity<br/>(3D vector)"]
        AngVel["Angular Velocity<br/>(3D vector)"]
        PrevAct["Previous Action<br/>(4D vector)"]
    end
    
    subgraph "Observation Array Construction"
        Flat["Flatten Rotation Matrix<br/>(row-major)"]
        Concat["Concatenate Components"]
    end
    
    subgraph "Policy Input"
        ObsArray["observation<br/>np.array shape (1, 22)"]
    end
    
    Pos --> Concat
    Ori --> Flat
    Flat --> Concat
    LinVel --> Concat
    AngVel --> Concat
    PrevAct --> Concat
    Concat --> ObsArray
    ObsArray --> EvalStep["policy.evaluate_step()"]
```

**Sources:** [README.md:23-24](), [README.md:27-33]()

### Detailed Component Specifications

#### Position (Indices 0-2)

The position is a 3D vector in the FLU coordinate frame, measured in meters. It can represent:
- Absolute position in the world frame
- Relative offset to a target trajectory

The policy is agnostic to whether position is absolute or relative, as long as it's consistent with training.

**Sources:** [README.md:29]()

#### Orientation (Indices 3-11)

The orientation is represented as a 3×3 rotation matrix flattened in row-major order:

```
R = [r00, r01, r02,
     r10, r11, r12,
     r20, r21, r22]
```

Flattened: `[r00, r01, r02, r10, r11, r12, r20, r21, r22]`

The rotation matrix transforms vectors from the body frame to the world frame (FLU).

**Sources:** [README.md:30]()

#### Linear Velocity (Indices 12-14)

Linear velocity is a 3D vector in m/s expressed in the FLU coordinate frame. Like position, it can represent:
- Absolute velocity
- Relative offset to a target trajectory velocity

**Sources:** [README.md:31]()

#### Angular Velocity (Indices 15-17)

Angular velocity is a 3D vector in rad/s expressed in the body frame. The components are:
- ωx: Roll rate
- ωy: Pitch rate  
- ωz: Yaw rate

**Sources:** [README.md:32]()

#### Previous Action (Indices 18-21)

The previous action is the 4D motor command vector from the previous control step, using the same normalization as the policy output ([-1, 1] range). For the first step after `policy.reset()`, this should be initialized to a reasonable value (e.g., zeros or hover thrust).

**Sources:** [README.md:33]()

---

## Action Space Specification

The policy outputs a 4-dimensional action vector representing motor commands for the quadrotor. The action is returned as a 2D numpy array with shape `(batch_size, 4)`.

### Motor Command Structure

The action vector follows a specific motor ordering convention:

| Index | Motor Position | Description |
|-------|----------------|-------------|
| 0 | Front-Right | Front-right motor command |
| 1 | Back-Right | Back-right motor command |
| 2 | Back-Left | Back-left motor command |
| 3 | Front-Left | Front-left motor command |

**Sources:** [README.md:34]()

### Action Normalization

Motor commands are normalized in the range `[-1, 1]`. To convert to RPM:

```
rpm(action) = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

This formula maps:
- `action = -1` → `min_rpm`
- `action = 0` → `(max_rpm + min_rpm) / 2`
- `action = 1` → `max_rpm`

**Sources:** [README.md:34]()

### Motor Layout Diagram

```mermaid
graph TB
    subgraph "Quadrotor Top View (FLU Frame)"
        FL["Front-Left<br/>action[3]"]
        FR["Front-Right<br/>action[0]"]
        BL["Back-Left<br/>action[2]"]
        BR["Back-Right<br/>action[1]"]
        
        Center["Center<br/>(x: forward, y: left)"]
    end
    
    FL -.->|"Rotation"| Center
    FR -.->|"Rotation"| Center
    BL -.->|"Rotation"| Center
    BR -.->|"Rotation"| Center
    
    style Center fill:#f0f0f0
```

**Sources:** [README.md:34]()

### Action Extraction Example

```python
# Policy returns batched output
action_batch = policy.evaluate_step(observation)  # shape: (batch_size, 4)

# Extract single action
action = action_batch[0]  # shape: (4,)

# Map to motor RPMs
motor_rpms = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm

# Apply to simulator
sim.set_motor_rpms(motor_rpms)
```

**Sources:** [README.md:24](), [README.md:34]()

---

## Coordinate System Conventions

The Raptor policy uses the **FLU (Forward-Left-Up)** coordinate system convention. All position, orientation, and velocity observations must be transformed to this convention before being passed to the policy.

### FLU Frame Definition

| Axis | Direction | Description |
|------|-----------|-------------|
| **X** | Forward | Positive X points forward (nose direction) |
| **Y** | Left | Positive Y points to the left |
| **Z** | Up | Positive Z points upward |

**Sources:** [README.md:27]()

### Coordinate System Transformation

If your simulator uses a different convention (e.g., NED, ENU), you must transform all state vectors to FLU before constructing the observation:

```mermaid
graph LR
    subgraph "Simulator Coordinate System"
        SimState["Simulator State<br/>(NED/ENU/Other)"]
    end
    
    subgraph "Coordinate Transformation"
        Transform["Transform to FLU<br/>Position<br/>Orientation (R)<br/>Linear Velocity<br/>Angular Velocity"]
    end
    
    subgraph "Raptor Policy"
        FLUState["FLU State"]
        Observation["Construct Observation"]
        Policy["policy.evaluate_step()"]
    end
    
    SimState --> Transform
    Transform --> FLUState
    FLUState --> Observation
    Observation --> Policy
```

**Sources:** [README.md:27]()

### Body Frame vs. World Frame

- **Position**: World frame (FLU)
- **Orientation**: Rotation from body to world (FLU)
- **Linear Velocity**: World frame (FLU)
- **Angular Velocity**: Body frame

The angular velocity is the only component expressed in the body frame, which is the natural frame for gyroscope measurements.

**Sources:** [README.md:32]()

---

## Control Frequency Considerations

The Raptor foundation policy is trained for control at **100 Hz** (10 ms control interval). While it can handle deviations, best performance is expected around this nominal frequency.

### Nominal Control Frequency

| Parameter | Value |
|-----------|-------|
| Training Frequency | 100 Hz |
| Control Interval | 10 ms |
| Timestep (dt) | 0.01 s |

**Sources:** [README.md:36]()

### Running at Higher Frequencies

The policy can operate at higher frequencies (e.g., 400 Hz) using latent state synchronization. For higher-frequency execution, the GRU hidden state is only updated every N steps while the output is computed at the higher rate.

For details on implementing higher-frequency control, see the C++ inference executor implementation:

- Reference implementation: [rl_tools/inference/applications/l2f/c_backend.h]()
- Configuration example: [README.md:141-162]()

The technique advances the latent state of the network every N steps, allowing the policy to run at frequencies above 100 Hz while maintaining temporal consistency.

**Sources:** [README.md:36](), [README.md:155-169]()

### Frequency Configuration Diagram

```mermaid
graph TB
    subgraph "Native Frequency (100 Hz)"
        Native["Control Interval: 10 ms<br/>CONTROL_INTERVAL_NATIVE_NS"]
        NativeUpdate["Update GRU State<br/>Full Network Forward Pass"]
    end
    
    subgraph "Intermediate Frequency (e.g., 400 Hz)"
        Intermediate["Control Interval: 2.5 ms<br/>CONTROL_INTERVAL_INTERMEDIATE_NS"]
        IntermediateUpdate["Output Layer Only<br/>Latent State Held"]
    end
    
    subgraph "Synchronization"
        Sync["Every 4 steps:<br/>FORCE_SYNC_NATIVE = 4"]
    end
    
    Intermediate --> Sync
    Sync --> Native
    Native --> NativeUpdate
    Intermediate --> IntermediateUpdate
```

**Sources:** [README.md:155-169]()

---

## Integration Examples

### Example 1: Basic Single-Step Control

```python
from foundation_policy import Raptor
import numpy as np

# Initialize policy
policy = Raptor()
policy.reset()

# Initialize simulator (pseudocode)
sim = YourSimulator()
sim.reset()

# Control loop
for step in range(1000):
    # Extract state from simulator
    position = sim.get_position()  # 3D vector
    orientation_matrix = sim.get_orientation_matrix()  # 3x3 matrix
    linear_velocity = sim.get_linear_velocity()  # 3D vector
    angular_velocity = sim.get_angular_velocity()  # 3D vector (body frame)
    previous_action = sim.get_previous_action()  # 4D vector
    
    # Construct observation
    observation = np.array([[
        *position,
        *orientation_matrix.flatten(),
        *linear_velocity,
        *angular_velocity,
        *previous_action
    ]], dtype=np.float32)
    
    # Get action from policy
    action = policy.evaluate_step(observation)[0]
    
    # Apply action to simulator
    sim.step(action, dt=0.01)
```

**Sources:** [README.md:18-26]()

### Example 2: Trajectory Tracking

For trajectory tracking, provide position and velocity as offsets relative to the desired trajectory:

```python
# Define target trajectory
target_position = get_target_position(time)
target_velocity = get_target_velocity(time)

# Compute relative state
relative_position = sim.position - target_position
relative_velocity = sim.linear_velocity - target_velocity

# Construct observation with relative quantities
observation = np.array([[
    *relative_position,
    *sim.orientation_matrix.flatten(),
    *relative_velocity,
    *sim.angular_velocity,
    *previous_action
]], dtype=np.float32)
```

The policy can handle both absolute and relative representations, as noted in the position and velocity specifications.

**Sources:** [README.md:29](), [README.md:31]()

### Example 3: Batch Processing

The policy supports batch processing for parallel simulations:

```python
# Create batch of observations
batch_size = 8
observations = np.zeros((batch_size, 22), dtype=np.float32)

for i in range(batch_size):
    observations[i] = construct_observation(simulators[i])

# Batch inference
actions = policy.evaluate_step(observations)  # shape: (8, 4)

# Apply actions to simulators
for i in range(batch_size):
    simulators[i].step(actions[i])
```

**Sources:** [README.md:24]()

---

## Data Flow Architecture

The following diagram summarizes the complete data flow between a custom simulator and the Raptor policy:

```mermaid
graph TB
    subgraph "Custom Simulator"
        SimState["Simulator State"]
        PhysicsEngine["Physics Engine<br/>Integration: dt=10ms"]
        StateExtract["Extract State Components"]
    end
    
    subgraph "Observation Construction"
        PosTransform["Transform Position to FLU"]
        OriTransform["Extract Rotation Matrix"]
        VelTransform["Transform Velocities to FLU"]
        AngVelExtract["Extract Angular Velocity<br/>(body frame)"]
        PrevActionStore["Store Previous Action"]
        
        ObsAssembly["Assemble Observation<br/>np.array (1, 22)"]
    end
    
    subgraph "Raptor Policy"
        PolicyReset["policy.reset()<br/>Initialize GRU state"]
        PolicyEval["policy.evaluate_step(observation)<br/>GRU + Dense Layers"]
        ActionOut["Action Output<br/>np.array (1, 4)"]
    end
    
    subgraph "Action Processing"
        ActionExtract["Extract action[0]"]
        RPMConversion["Convert to RPM<br/>(max-min)*(a+1)/2 + min"]
        MotorMapping["Map to Motors<br/>FR, BR, BL, FL"]
    end
    
    SimState --> StateExtract
    StateExtract --> PosTransform
    StateExtract --> OriTransform
    StateExtract --> VelTransform
    StateExtract --> AngVelExtract
    StateExtract --> PrevActionStore
    
    PosTransform --> ObsAssembly
    OriTransform --> ObsAssembly
    VelTransform --> ObsAssembly
    AngVelExtract --> ObsAssembly
    PrevActionStore --> ObsAssembly
    
    ObsAssembly --> PolicyEval
    PolicyReset -.->|"Once at start"| PolicyEval
    PolicyEval --> ActionOut
    
    ActionOut --> ActionExtract
    ActionExtract --> RPMConversion
    RPMConversion --> MotorMapping
    MotorMapping --> PhysicsEngine
    PhysicsEngine --> SimState
    
    ActionExtract -.->|"Store for next step"| PrevActionStore
```

**Sources:** [README.md:18-36]()

---

## Common Integration Issues

### Issue 1: Coordinate System Mismatch

**Problem:** Policy produces unstable behavior due to incorrect coordinate transformations.

**Solution:** Verify that all state components are correctly transformed to FLU. Common mistakes include:
- Using NED coordinates without transformation
- Incorrect rotation matrix ordering
- Body-frame velocities instead of world-frame

**Sources:** [README.md:27]()

### Issue 2: Observation Dimension Mismatch

**Problem:** Runtime error due to incorrect observation shape.

**Solution:** Ensure observation is a 2D array with shape `(batch_size, 22)`, not a 1D array of length 22. Use:
```python
observation = np.array([[...]], dtype=np.float32)  # Double brackets for 2D
```

**Sources:** [README.md:23-24]()

### Issue 3: Action Normalization

**Problem:** Motors receive incorrect commands due to improper denormalization.

**Solution:** Apply the correct formula to convert normalized actions to RPM:
```python
rpm = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```
Verify that your simulator's motor model uses RPM values in a sensible range (e.g., 4000-10000 RPM for typical quadrotors).

**Sources:** [README.md:34]()

### Issue 4: Control Frequency Deviation

**Problem:** Policy performance degrades when running at non-nominal frequencies.

**Solution:** Maintain 100 Hz control as closely as possible. If higher frequencies are required, implement latent state synchronization as described in [Control Frequency and Synchronization](#5.3).

**Sources:** [README.md:36]()

---

## API Reference Summary

### Raptor Class

The `Raptor` class is the main interface to the foundation policy, provided by the `foundation_policy` Python package.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__()` | `Raptor()` | Initialize the policy with pre-trained weights |
| `reset()` | `reset() -> None` | Reset the GRU hidden state to initial conditions |
| `evaluate_step()` | `evaluate_step(observation: np.ndarray) -> np.ndarray` | Evaluate policy for one timestep |

#### Input Specification
- **observation**: numpy array of shape `(batch_size, 22)`, dtype `float32`
- Returns: numpy array of shape `(batch_size, 4)`, dtype `float32`

**Sources:** [README.md:18-26]()

---

## Next Steps

After successfully integrating the Raptor policy with your custom simulator:

- **For l2f integration**: See [l2f Simulator Integration](#3.1.2)
- **For embedded deployment**: See [C++ Embedded Deployment](#3.2)
- **For policy architecture details**: See [Policy Neural Network Architecture](#5.1)
- **For control synchronization**: See [Control Frequency and Synchronization](#5.3)
- **For complete specifications**: See [Observation and Action Specifications](#5.4)

**Sources:** [README.md:1-243]()

---

