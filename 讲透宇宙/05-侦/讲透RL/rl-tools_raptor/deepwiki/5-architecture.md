<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 5 Architecture · fetched 2026-12-07 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This document provides a detailed technical overview of the Raptor foundation policy system architecture, including the neural network structure, framework integration, deployment mechanisms, and control specifications. For usage instructions, see [Usage Guide](#3). For neural network training details, see [Training Pipeline](#4).

## System Overview

The Raptor foundation policy is built on a layered architecture where the `rl-tools` framework provides the foundational infrastructure for neural network operations, training, and deployment. The system supports two primary deployment paths: Python integration for simulation and research, and C++ embedded deployment for flight controllers.

**Core Architectural Layers:**

```mermaid
graph TB
    subgraph Layer1["Layer 1: Foundation Framework"]
        RLTools["rl-tools Framework<br/>submodule: rl-tools/"]
        Operations["Neural Network Operations<br/>rl_tools/nn/layers/*"]
        Training["Training Infrastructure<br/>rl_tools/rl/algorithms/*"]
    end
    
    subgraph Layer2["Layer 2: Policy Specification"]
        Checkpoint["Policy Checkpoint<br/>rlt::checkpoint::actor::TYPE"]
        Module["Policy Module<br/>rlt::checkpoint::actor::module"]
        NetworkDef["Network Definition<br/>GRU + Dense Layers"]
    end
    
    subgraph Layer3["Layer 3: Integration Layer"]
        PythonRaptor["Python API<br/>foundation_policy.Raptor"]
        CppAdapter["C++ Inference Executor<br/>rl_tools_inference_applications_l2f_*"]
        ConfigStruct["Configuration Struct<br/>RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    end
    
    subgraph Layer4["Layer 4: Application Layer"]
        CustomSim["Custom Simulator Integration"]
        L2FSim["l2f Simulator Integration"]
        FlightController["Flight Controller Deployment<br/>PX4/Betaflight/Crazyflie/M5Stamp"]
    end
    
    RLTools --> Operations
    RLTools --> Training
    Operations --> Checkpoint
    Training --> Checkpoint
    Checkpoint --> Module
    Module --> NetworkDef
    
    Checkpoint --> PythonRaptor
    Module --> CppAdapter
    ConfigStruct --> CppAdapter
    
    PythonRaptor --> CustomSim
    PythonRaptor --> L2FSim
    CppAdapter --> FlightController
    
    NetworkDef -.->|"defines structure"| PythonRaptor
    NetworkDef -.->|"defines structure"| CppAdapter
```

Sources: [README.md:1-243]()

## Core Components

### Policy Neural Network Structure

The Raptor policy is a recurrent neural network with GRU (Gated Recurrent Unit) layers followed by dense feedforward layers. The network processes sequences of observations and maintains a latent state across timesteps.

**Network Architecture:**

```mermaid
graph LR
    Input["Input Observation<br/>22 dimensions<br/>[position, orientation,<br/>velocity, angular_velocity,<br/>previous_action]"]
    
    Standardize["Standardization Layer<br/>rlt::nn::layers::standardize"]
    
    GRU["GRU Recurrent Layers<br/>rlt::nn::layers::gru<br/>Hidden State Management"]
    
    Dense["Dense Feedforward Layers<br/>rlt::nn::layers::dense<br/>ReLU Activations"]
    
    SampleSquash["Sample and Squash Layer<br/>rlt::nn::layers::sample_and_squash"]
    
    Output["Output Action<br/>4 dimensions<br/>[motor_1, motor_2,<br/>motor_3, motor_4]<br/>Range: [-1, 1]"]
    
    Input --> Standardize
    Standardize --> GRU
    GRU --> Dense
    Dense --> SampleSquash
    SampleSquash --> Output
    
    LatentState["Latent State<br/>Maintained between steps<br/>Reset on episode boundary"]
    GRU -.->|"updates"| LatentState
    LatentState -.->|"fed back"| GRU
```

**Key Type Definitions:**

The policy type is defined through templated C++ structures:

- `ACTOR_TYPE_ORIGINAL`: Original policy type from checkpoint ([README.md:147]())
- `POLICY_TEST`: Test configuration with batch size 1 and sequence length 1 ([README.md:148]())
- `POLICY`: Production policy with batch size 1 ([README.md:149]())

**Network Layer Operations:**

```mermaid
graph TB
    subgraph Operations["Neural Network Operations"]
        StdOps["rlt::nn::layers::standardize::<br/>operations_generic"]
        DenseOps["rlt::nn::layers::dense::<br/>operations_arm/opt"]
        GRUOps["rlt::nn::layers::gru::<br/>operations_generic"]
        SampleOps["rlt::nn::layers::sample_and_squash::<br/>operations_generic"]
    end
    
    subgraph Models["Model Composition"]
        MLP["rlt::nn_models::mlp::<br/>operations_generic"]
        Sequential["rlt::nn_models::sequential::<br/>operations_generic"]
    end
    
    subgraph Inference["Inference Execution"]
        Executor["rlt::inference::executor::executor"]
        Backend["rl_tools/inference/applications/<br/>l2f/c_backend.h"]
    end
    
    StdOps --> Sequential
    DenseOps --> Sequential
    GRUOps --> Sequential
    SampleOps --> Sequential
    
    Sequential --> MLP
    MLP --> Executor
    Executor --> Backend
```

Sources: [README.md:119-166]()

### rl-tools Framework Integration

The `rl-tools` framework is integrated as a Git submodule and provides all core functionality for neural network operations, training algorithms, and deployment utilities.

**rl-tools Component Map:**

| Component | Location | Purpose |
|-----------|----------|---------|
| Device Abstraction | `rl_tools/devices/` | Hardware-specific implementations (ARM, x86) |
| Neural Network Layers | `rl_tools/nn/layers/` | Standardize, Dense, GRU, Sample-and-Squash |
| Network Models | `rl_tools/nn_models/` | MLP, Sequential model composition |
| RL Algorithms | `rl_tools/rl/algorithms/` | TD3, SAC training implementations |
| Inference Executor | `rl_tools/inference/executor/` | Runtime inference engine |
| L2F Application | `rl_tools/inference/applications/l2f/` | L2F-specific inference backend |
| Embedded Platforms | `rl_tools/embedded_platforms/` | Flight controller integrations |

**Submodule Configuration:**

The repository uses nested submodules for complete dependency management:

```mermaid
graph TB
    Raptor["raptor repository"]
    RLTools["rl-tools submodule<br/>.gitmodules"]
    HighFive["external/highfive<br/>HDF5 C++ interface"]
    JSON["external/json<br/>JSON parsing"]
    TensorBoard["external/tensorboard<br/>Logging"]
    
    Raptor -->|"git submodule"| RLTools
    RLTools -->|"git submodule"| HighFive
    RLTools -->|"git submodule"| JSON
    RLTools -->|"git submodule"| TensorBoard
```

Sources: [.gitmodules:1-4](), [README.md:181-188]()

### Deployment Adapters

#### Python API

The Python interface exposes the policy through the `Raptor` class in the `foundation_policy` package:

**Python API Structure:**

```python
from foundation_policy import Raptor

policy = Raptor()                    # Initialize policy
policy.reset()                       # Reset latent state
action = policy.evaluate_step(obs)   # Evaluate single step
```

**Key Methods:**
- `__init__()`: Loads policy checkpoint and initializes network
- `reset()`: Resets the GRU latent state to zeros
- `evaluate_step(observation)`: Processes observation batch and returns actions

Sources: [README.md:14-36]()

#### C++ Inference Adapter

The C++ deployment uses a configuration-based adapter that integrates the policy with embedded systems:

**C++ Configuration Structure:**

```mermaid
graph TB
    ConfigStruct["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    
    Device["DEVICE: rlt::devices::arm::OPT"]
    RNG["RNG: Random Number Generator"]
    ActorType["ACTOR_TYPE_ORIGINAL:<br/>rlt::checkpoint::actor::TYPE"]
    Policy["POLICY: Batch Size 1"]
    PolicyAccess["policy(): Returns<br/>rlt::checkpoint::actor::module"]
    
    Timing["Control Interval Configuration"]
    IntermediateNS["CONTROL_INTERVAL_INTERMEDIATE_NS:<br/>e.g., 2.5ms = 400Hz"]
    NativeNS["CONTROL_INTERVAL_NATIVE_NS:<br/>10ms = 100Hz (fixed)"]
    SyncConfig["FORCE_SYNC_NATIVE: 4<br/>(sync every 4 intermediate steps)"]
    
    ConfigStruct --> Device
    ConfigStruct --> RNG
    ConfigStruct --> ActorType
    ConfigStruct --> Policy
    ConfigStruct --> PolicyAccess
    ConfigStruct --> Timing
    
    Timing --> IntermediateNS
    Timing --> NativeNS
    Timing --> SyncConfig
```

**Core Functions:**

- `rl_tools_inference_applications_l2f_control(timestamp, observation, action)`: Main control function ([README.md:172]())
- Called at `CONTROL_INTERVAL_INTERMEDIATE_NS` frequency
- Automatically manages latent state synchronization

Sources: [README.md:119-176]()

## Control Frequency and Synchronization

The Raptor policy is trained at 100 Hz (`CONTROL_INTERVAL_NATIVE_NS = 10ms`) but supports deployment at higher frequencies through a latent state synchronization mechanism.

### Frequency Architecture

**Dual-Frequency Control System:**

```mermaid
graph TB
    subgraph Training["Training Frequency (Native)"]
        TrainFreq["100 Hz<br/>10ms intervals<br/>CONTROL_INTERVAL_NATIVE_NS"]
        FullForward["Full Network Forward Pass<br/>GRU state update"]
    end
    
    subgraph Deployment["Deployment Frequency (Intermediate)"]
        DeployFreq["Configurable: 100-500 Hz<br/>e.g., 400 Hz = 2.5ms<br/>CONTROL_INTERVAL_INTERMEDIATE_NS"]
        IntermediateStep["Intermediate Evaluation"]
    end
    
    subgraph Synchronization["Synchronization Logic"]
        StepCounter["Step Counter"]
        SyncCheck["if step % FORCE_SYNC_NATIVE == 0"]
        GRUUpdate["Advance GRU Latent State"]
        ActionCache["Use Cached Action"]
    end
    
    TrainFreq -.->|"designed for"| FullForward
    DeployFreq --> IntermediateStep
    
    IntermediateStep --> StepCounter
    StepCounter --> SyncCheck
    SyncCheck -->|"true"| GRUUpdate
    SyncCheck -->|"false"| ActionCache
    GRUUpdate --> FullForward
```

**Synchronization Configuration:**

For a 400 Hz deployment (2.5ms intervals) on a policy trained at 100 Hz (10ms intervals):

```cpp
static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000;  // 400 Hz
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;         // 100 Hz (fixed)
static constexpr bool FORCE_SYNC_INTERMEDIATE = true;
static constexpr TI FORCE_SYNC_NATIVE = 4;  // Sync every 4 steps: 4 * 2.5ms = 10ms
```

**Timing Diagram:**

```mermaid
sequenceDiagram
    participant FC as Flight Controller
    participant Adapter as Inference Adapter
    participant GRU as GRU Network
    
    Note over FC,GRU: Step 0 (t=0ms)
    FC->>Adapter: rl_tools_inference_applications_l2f_control(0, obs, action)
    Adapter->>Adapter: step_counter = 0, 0 % 4 == 0
    Adapter->>GRU: Full forward pass + GRU state update
    GRU-->>Adapter: New action + Updated latent state
    Adapter-->>FC: action
    
    Note over FC,GRU: Step 1 (t=2.5ms)
    FC->>Adapter: rl_tools_inference_applications_l2f_control(2500000, obs, action)
    Adapter->>Adapter: step_counter = 1, 1 % 4 != 0
    Adapter->>Adapter: Return cached action
    Adapter-->>FC: cached action
    
    Note over FC,GRU: Step 2 (t=5.0ms)
    FC->>Adapter: rl_tools_inference_applications_l2f_control(5000000, obs, action)
    Adapter->>Adapter: step_counter = 2, 2 % 4 != 0
    Adapter->>Adapter: Return cached action
    Adapter-->>FC: cached action
    
    Note over FC,GRU: Step 3 (t=7.5ms)
    FC->>Adapter: rl_tools_inference_applications_l2f_control(7500000, obs, action)
    Adapter->>Adapter: step_counter = 3, 3 % 4 != 0
    Adapter->>Adapter: Return cached action
    Adapter-->>FC: cached action
    
    Note over FC,GRU: Step 4 (t=10ms) - Sync Point
    FC->>Adapter: rl_tools_inference_applications_l2f_control(10000000, obs, action)
    Adapter->>Adapter: step_counter = 4, 4 % 4 == 0
    Adapter->>GRU: Full forward pass + GRU state update
    GRU-->>Adapter: New action + Updated latent state
    Adapter-->>FC: action
```

Sources: [README.md:155-168](), [README.md:36]()

## Observation and Action Specifications

### Observation Space

The Raptor policy expects a 22-dimensional observation vector with specific axis conventions and units.

**Observation Vector Structure:**

| Index | Dimension | Description | Units | Convention |
|-------|-----------|-------------|-------|------------|
| 0-2 | 3 | Position | meters | FLU (Forward-Left-Up) |
| 3-11 | 9 | Orientation (flattened rotation matrix) | - | Row-major R ∈ SO(3) |
| 12-14 | 3 | Linear velocity | m/s | FLU frame |
| 15-17 | 3 | Angular velocity | rad/s | Body frame |
| 18-21 | 4 | Previous action | [-1, 1] | Same as action space |

**Axis Convention (FLU):**

```mermaid
graph LR
    Origin["Origin"]
    XForward["X-axis: Forward"]
    YLeft["Y-axis: Left"]
    ZUp["Z-axis: Up"]
    
    Origin --> XForward
    Origin --> YLeft
    Origin --> ZUp
```

**Observation Construction Example:**

```python
# Python example from custom simulator
observation = np.array([
    [
        *sim.position,              # [x, y, z] in FLU
        *R(sim.orientation).flatten(),  # 3x3 rotation matrix flattened
        *sim.linear_velocity,       # [vx, vy, vz] in FLU
        *sim.angular_velocity,      # [wx, wy, wz] in body frame
        *sim.action                 # Previous action [4 values]
    ]
])
```

**Important Notes:**
- Position and linear velocity can be relative offsets to a target trajectory
- Orientation must be a proper rotation matrix in SO(3)
- Angular velocity is in the body frame, not world frame
- Previous action uses the same normalization as the action output

Sources: [README.md:23-34]()

### Action Space

The policy outputs a 4-dimensional action vector representing motor commands.

**Action Vector Structure:**

| Index | Motor Position | Description |
|-------|----------------|-------------|
| 0 | Front-Right | Motor 1 command |
| 1 | Back-Right | Motor 2 command |
| 2 | Back-Left | Motor 3 command |
| 3 | Front-Left | Motor 4 command |

**Motor Layout:**

```mermaid
graph TB
    subgraph Quadrotor["Quadrotor (Top View)"]
        FL["Front-Left<br/>Motor 4<br/>action[3]"]
        FR["Front-Right<br/>Motor 1<br/>action[0]"]
        BL["Back-Left<br/>Motor 3<br/>action[2]"]
        BR["Back-Right<br/>Motor 2<br/>action[1]"]
        
        Center["Center of Mass"]
        Forward["↑ Forward (X)"]
    end
    
    FL -.-> Center
    FR -.-> Center
    BL -.-> Center
    BR -.-> Center
    Center --> Forward
```

**Action Normalization:**

Actions are in the range `[-1, 1]` and are converted to RPM using:

```
rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm
```

Where:
- `action ∈ [-1, 1]`: Normalized motor command
- `max_rpm`: Maximum motor RPM (platform-specific)
- `min_rpm`: Minimum motor RPM (platform-specific)

**Example Conversion:**
- `action = -1.0` → `min_rpm` (motor off/minimum)
- `action = 0.0` → `(max_rpm + min_rpm)/2` (mid-range)
- `action = 1.0` → `max_rpm` (maximum thrust)

Sources: [README.md:34]()

## Deployment Architecture

### Python Deployment Path

**Python Integration Data Flow:**

```mermaid
graph LR
    UserSim["User's Custom Simulator<br/>or l2f.VectorEnvironment"]
    
    Observation["Observation Array<br/>shape: (batch, 22)<br/>dtype: float32"]
    
    RaptorClass["foundation_policy.Raptor<br/>evaluate_step()<br/>reset()"]
    
    PolicyModule["Loaded Checkpoint<br/>Neural network weights<br/>GRU latent state"]
    
    Action["Action Array<br/>shape: (batch, 4)<br/>range: [-1, 1]"]
    
    SimStep["Simulator Step<br/>dt = 10ms nominal"]
    
    UserSim -->|"generate"| Observation
    Observation -->|"input"| RaptorClass
    RaptorClass -->|"evaluate"| PolicyModule
    PolicyModule -->|"output"| Action
    Action -->|"execute"| SimStep
    SimStep -->|"update state"| UserSim
```

Sources: [README.md:14-114]()

### C++ Embedded Deployment Path

**Embedded System Integration:**

```mermaid
graph TB
    subgraph FlightController["Flight Controller Platform"]
        MainLoop["Main Control Loop<br/>400Hz typical"]
        StateEstimator["State Estimator<br/>IMU + Sensors"]
    end
    
    subgraph AdapterLayer["rl_tools Adapter Layer"]
        IncludePolicy["#include 'blob/policy.h'<br/>Compiled policy weights"]
        IncludeBackend["#include 'rl_tools/inference/<br/>applications/l2f/c_backend.h'"]
        ConfigStruct["RL_TOOLS_INFERENCE_<br/>APPLICATIONS_L2F_CONFIG"]
        ControlFunc["rl_tools_inference_<br/>applications_l2f_control()"]
    end
    
    subgraph RLToolsOps["rl_tools Operations"]
        DeviceOps["Device Operations<br/>rlt::devices::arm::OPT"]
        LayerOps["Layer Operations<br/>Dense, GRU, etc."]
        Executor["Inference Executor"]
    end
    
    subgraph MotorControl["Motor Control"]
        MotorMixer["Motor Mixer"]
        PWMOutput["PWM Output"]
    end
    
    MainLoop -->|"current_time,<br/>observation"| ControlFunc
    StateEstimator -->|"sensor data"| MainLoop
    
    ControlFunc --> ConfigStruct
    ConfigStruct --> IncludePolicy
    ConfigStruct --> IncludeBackend
    
    IncludeBackend --> DeviceOps
    DeviceOps --> LayerOps
    LayerOps --> Executor
    IncludePolicy --> Executor
    
    Executor -->|"action"| ControlFunc
    ControlFunc -->|"motor commands"| MotorMixer
    MotorMixer --> PWMOutput
```

**Platform-Specific Implementations:**

| Platform | Repository Location | Key Adapter |
|----------|-------------------|-------------|
| PX4 | `rl_tools/embedded_platforms/px4/` | `rl_tools_adapter.cpp` |
| Betaflight | `rl_tools/embedded_platforms/betaflight/` | Betaflight-specific integration |
| Crazyflie | `rl_tools/embedded_platforms/crazyflie/` | Crazyflie firmware module |
| M5StampFly | `rl_tools/embedded_platforms/m5stamp/` | ESP32-based controller |

Sources: [README.md:116-177]()

## Data Flow Architecture

**End-to-End Data Flow:**

```mermaid
graph TB
    subgraph Input["Input Stage"]
        Sensors["Sensors<br/>IMU, Position, etc."]
        InputConversion["Convert to FLU<br/>Flatten rotation matrix<br/>Assemble 22-dim vector"]
    end
    
    subgraph Processing["Processing Stage"]
        Standardization["Standardization Layer<br/>Mean/std normalization"]
        GRUForward["GRU Forward Pass<br/>Update latent state"]
        DenseForward["Dense Layer Forward<br/>Multiple layers + ReLU"]
        SampleSquash["Sample & Squash<br/>Output distribution → action"]
    end
    
    subgraph Output["Output Stage"]
        ActionNorm["Normalized Actions<br/>[-1, 1] range"]
        RPMConversion["RPM Conversion<br/>action → motor speed"]
        MotorCommand["Motor Commands<br/>PWM signals"]
    end
    
    subgraph State["State Management"]
        LatentMemory["GRU Latent State<br/>Maintained across steps<br/>Reset on episode boundary"]
        PreviousAction["Previous Action<br/>Fed back as observation"]
    end
    
    Sensors --> InputConversion
    InputConversion --> Standardization
    
    Standardization --> GRUForward
    LatentMemory -.->|"previous state"| GRUForward
    GRUForward --> DenseForward
    GRUForward -.->|"updated state"| LatentMemory
    
    DenseForward --> SampleSquash
    SampleSquash --> ActionNorm
    ActionNorm --> RPMConversion
    RPMConversion --> MotorCommand
    
    ActionNorm -.->|"store for next step"| PreviousAction
    PreviousAction -.->|"append to next observation"| InputConversion
```

Sources: [README.md:23-34](), [README.md:119-166]()

## Type System and Template Configuration

The C++ implementation uses extensive template metaprogramming for type safety and hardware optimization:

**Type Hierarchy:**

```mermaid
graph TB
    DeviceSpec["DEV_SPEC:<br/>DefaultARMSpecification"]
    Device["DEVICE:<br/>rlt::devices::arm::OPT"]
    
    IndexType["TI: index_t<br/>Platform-specific integer type"]
    FloatType["T: float or double<br/>Computation precision"]
    
    RNG["RNG:<br/>DEVICE::SPEC::RANDOM::ENGINE"]
    
    ActorOriginal["ACTOR_TYPE_ORIGINAL:<br/>rlt::checkpoint::actor::TYPE"]
    
    PolicyTest["POLICY_TEST:<br/>CHANGE_BATCH_SIZE<1>::<br/>CHANGE_SEQUENCE_LENGTH<1>"]
    
    Policy["POLICY:<br/>CHANGE_BATCH_SIZE<1>"]
    
    PolicyAccess["policy():<br/>Returns rlt::checkpoint::<br/>actor::module"]
    
    DeviceSpec --> Device
    Device --> IndexType
    Device --> FloatType
    Device --> RNG
    
    ActorOriginal --> PolicyTest
    ActorOriginal --> Policy
    
    Policy --> PolicyAccess
```

**Configuration Parameters:**

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG {
    using DEVICE = other::DEVICE;
    using TI = typename other::DEVICE::index_t;
    using RNG = other::DEVICE::SPEC::RANDOM::ENGINE<>;
    
    // Sequence and batch configuration
    static constexpr TI TEST_SEQUENCE_LENGTH_ACTUAL = 5;
    static constexpr TI TEST_BATCH_SIZE_ACTUAL = 2;
    
    // Type transformations
    using ACTOR_TYPE_ORIGINAL = rlt::checkpoint::actor::TYPE;
    using POLICY_TEST = /* ... */;
    using POLICY = /* ... */;
    using T = typename POLICY::SPEC::T;
    
    // Runtime configuration
    static auto& policy() { return rlt::checkpoint::actor::module; }
    static constexpr TI ACTION_HISTORY_LENGTH = 1;
    
    // Timing configuration
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000;
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;
    static constexpr TI TIMING_STATS_NUM_STEPS = 100;
    
    // Synchronization configuration
    static constexpr bool FORCE_SYNC_INTERMEDIATE = true;
    static constexpr TI FORCE_SYNC_NATIVE = 4;
    
    // Memory configuration
    static constexpr bool DYNAMIC_ALLOCATION = false;
    
    // Warning levels
    using WARNING_LEVELS = rlt::inference::executor::WarningLevelsDefault<T>;
};
```

Sources: [README.md:141-162]()

---

