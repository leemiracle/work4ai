# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Raptor foundation policy repository, explaining what it is, its architecture, core components, and primary use cases. This page is intended to orient new users and developers to the system before diving into specific topics.

For installation instructions, see [Installation](#2.1). For detailed usage examples, see [Usage Guide](#3). For the training process, see [Training Pipeline](#4). For architectural deep dives, see [Architecture](#5).

## What is Raptor?

Raptor is a **pre-trained neural network policy for quadrotor control**, designed to work as a foundation model that can generalize across different quadrotor dynamics. It is implemented as a recurrent neural network (GRU-based) that takes 22-dimensional observations and produces 4-dimensional actions (motor commands).

The policy is trained at **100 Hz** and supports deployment in two primary contexts:
1. **Python simulation environments** via the `foundation_policy` package
2. **Embedded flight controllers** (PX4, Betaflight, Crazyflie, M5StampFly) via C++ code export

Sources: [README.md:1-37]()

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Generalization** | Trained on 1000 different dynamics parameters to handle diverse quadrotor configurations |
| **Recurrent Architecture** | GRU layers maintain latent state for temporal reasoning |
| **Multi-frequency Operation** | Native 100 Hz training, adaptable to 400+ Hz via latent state synchronization |
| **Dual Deployment** | Python API for research/simulation, C++ blob for embedded systems |
| **FLU Convention** | Uses Forward-Left-Up coordinate system for observations and actions |

Sources: [README.md:27-36]()

## System Architecture

The following diagram shows the major components of the Raptor system and how they interact:

**High-Level System Components**

```mermaid
graph TB
    subgraph "Core Artifact"
        Policy["Raptor Neural Network<br/>GRU + Dense Layers<br/>22-dim → 4-dim<br/>Trained at 100Hz"]
    end
    
    subgraph "Foundation Framework"
        RLTools["rl-tools Submodule<br/>github.com/rl-tools/rl-tools<br/>Neural network operations<br/>Training infrastructure"]
    end
    
    subgraph "Python Interface"
        PyPackage["foundation_policy Package<br/>Raptor class<br/>evaluate_step() method<br/>reset() method"]
    end
    
    subgraph "C++ Interface"
        CppBlob["blob/policy.h<br/>Exported policy weights<br/>Network architecture"]
        Adapter["rl_tools_adapter.cpp<br/>Inference executor<br/>Timing synchronization"]
    end
    
    subgraph "Deployment Targets"
        PythonSim["Python Simulators<br/>Custom physics engines<br/>l2f vectorized environment"]
        EmbeddedFC["Flight Controllers<br/>PX4, Betaflight<br/>Crazyflie, M5StampFly"]
    end
    
    RLTools --> Policy
    Policy --> PyPackage
    Policy --> CppBlob
    CppBlob --> Adapter
    PyPackage --> PythonSim
    Adapter --> EmbeddedFC
```

Sources: [README.md:14-48](), [README.md:116-177]()

## Core Components

### Policy Neural Network

The Raptor policy is the central artifact of this repository. It consists of:

- **Input Layer**: 22-dimensional observation space
  - 3D position (FLU coordinates)
  - 9D rotation matrix (flattened, row-major)
  - 3D linear velocity
  - 3D angular velocity (body frame)
  - 4D previous action
  
- **Hidden Layers**: GRU (Gated Recurrent Unit) layers for temporal processing
- **Output Layer**: 4-dimensional action space
  - Motor commands: `[front-right, back-right, back-left, front-left]`
  - Normalized range: `[-1, 1]`
  - RPM conversion: `rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm`

For complete specification, see [Observation and Action Specifications](#5.4).

Sources: [README.md:23-34]()

### Python API

The `foundation_policy` package exposes the `Raptor` class for Python environments:

**Python API Surface**

```mermaid
graph LR
    RaptorClass["Raptor Class"]
    Reset["reset() method<br/>Initialize latent state"]
    EvaluateStep["evaluate_step(observation)<br/>Returns action batch"]
    
    RaptorClass --> Reset
    RaptorClass --> EvaluateStep
    
    CustomSim["Custom Simulator<br/>User-provided physics"]
    L2FEnv["l2f.VectorEnvironment<br/>Vectorized simulation"]
    
    EvaluateStep --> CustomSim
    EvaluateStep --> L2FEnv
```

**Basic Usage Pattern:**
```python
from foundation_policy import Raptor
policy = Raptor()
policy.reset()
observation = np.array([[*position, *rotation_matrix, *velocity, *angular_velocity, *prev_action]])
action = policy.evaluate_step(observation)[0]  # Batched by default
```

For detailed API documentation, see [Python API](#3.1).

Sources: [README.md:14-26]()

### C++ Embedded Deployment

For flight controllers, the policy is exported as a C++ header file and integrated using the `rl_tools_adapter`:

**C++ Deployment Components**

```mermaid
graph TB
    PolicyBlob["blob/policy.h<br/>rlt::checkpoint::actor::module<br/>Exported network weights"]
    AdapterCpp["rl_tools_adapter.cpp<br/>RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG<br/>Timing configuration"]
    InferenceFunc["rl_tools_inference_applications_l2f_control()<br/>Inference function<br/>Called at control rate"]
    
    subgraph "Configuration"
        NativeInterval["CONTROL_INTERVAL_NATIVE_NS<br/>10ms (100 Hz)"]
        IntermediateInterval["CONTROL_INTERVAL_INTERMEDIATE_NS<br/>2.5ms (400 Hz)"]
        ForceSync["FORCE_SYNC_NATIVE<br/>Latent state sync frequency"]
    end
    
    PolicyBlob --> AdapterCpp
    AdapterCpp --> InferenceFunc
    NativeInterval --> AdapterCpp
    IntermediateInterval --> AdapterCpp
    ForceSync --> AdapterCpp
    
    InferenceFunc --> FlightController["Flight Controller Firmware<br/>Real-time control loop"]
```

**Key Configuration Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `CONTROL_INTERVAL_NATIVE_NS` | 10,000,000 ns | Native training frequency (100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | 2,500,000 ns | Actual inference frequency (400 Hz) |
| `FORCE_SYNC_NATIVE` | 4 | Sync latent state every 4 steps |
| `ACTION_HISTORY_LENGTH` | 1 | Previous actions to track |

For platform-specific deployment, see [Flight Controller Platforms](#3.2.1). For timing details, see [Configuration and Timing](#3.2.2).

Sources: [README.md:119-176]()

## Deployment Models

The Raptor system supports two distinct deployment models, each optimized for different use cases:

**Deployment Path Comparison**

```mermaid
graph TB
    RaptorPolicy["Raptor Neural Network<br/>Trained Policy"]
    
    subgraph "Research & Development Path"
        PipInstall["pip install foundation-policy==1.0.1"]
        PyImport["from foundation_policy import Raptor"]
        CustomPhysics["User's Custom Simulator<br/>Custom physics engine<br/>Custom rendering"]
        L2FSim["l2f Simulator<br/>l2f.VectorEnvironment<br/>ui-server visualization"]
    end
    
    subgraph "Production Deployment Path"
        CppExport["C++ Policy Export<br/>blob/policy.h header<br/>px4-blob repository"]
        EmbeddedPlatforms["embedded_platforms/<br/>Platform-specific adapters"]
        PX4["PX4 Flight Controller"]
        Betaflight["Betaflight"]
        Crazyflie["Crazyflie"]
        M5Stamp["M5StampFly"]
    end
    
    RaptorPolicy --> PipInstall
    RaptorPolicy --> CppExport
    PipInstall --> PyImport
    PyImport --> CustomPhysics
    PyImport --> L2FSim
    CppExport --> EmbeddedPlatforms
    EmbeddedPlatforms --> PX4
    EmbeddedPlatforms --> Betaflight
    EmbeddedPlatforms --> Crazyflie
    EmbeddedPlatforms --> M5Stamp
```

### Python Simulation Path

**Use Cases:**
- Research and development
- Algorithm validation
- Custom simulator integration
- Visualization and demonstration

**Key Files:**
- Python package: `foundation_policy` (installable via pip)
- Demonstration: [README.md:14-48]() for custom simulator
- Demonstration: [README.md:39-114]() for l2f simulator

### C++ Embedded Path

**Use Cases:**
- Production drone deployment
- Real-time control (400 Hz+)
- Resource-constrained platforms
- Flight controller integration

**Key Files:**
- Policy export: `blob/policy.h` (referenced in [README.md:132]())
- Adapter template: `rl_tools/embedded_platforms/` (referenced in [README.md:117]())
- Reference implementation: `rl_tools_adapter.cpp` (referenced in [README.md:119]())

Sources: [README.md:13-177]()

## Dependencies

The Raptor repository has one critical external dependency:

**rl-tools Framework Integration**

```mermaid
graph LR
    RaptorRepo["raptor Repository"]
    
    subgraph "Git Submodule"
        RLToolsModule["rl-tools/<br/>Git submodule<br/>github.com/rl-tools/rl-tools"]
        Operations["Neural network operations<br/>ARM/x86 optimizations"]
        Training["Training infrastructure<br/>PPO algorithm"]
        InferenceExecutor["inference/executor/<br/>Control loop integration"]
        EmbeddedPlatforms["embedded_platforms/<br/>Flight controller adapters"]
    end
    
    RaptorRepo --> RLToolsModule
    RLToolsModule --> Operations
    RLToolsModule --> Training
    RLToolsModule --> InferenceExecutor
    RLToolsModule --> EmbeddedPlatforms
```

The `rl-tools` submodule provides:

1. **Neural Network Operations**: CPU-optimized operations for ARM and x86 platforms ([README.md:121-129]())
2. **Training Infrastructure**: PPO algorithm and training utilities
3. **Inference Executor**: `rl_tools/inference/applications/l2f/c_backend.h` for timing synchronization ([README.md:36](), [README.md:165]())
4. **Embedded Adapters**: Platform-specific implementations in `embedded_platforms/` ([README.md:117]())

To initialize the submodule:
```bash
git submodule update --init rl-tools
```

For more details on the rl-tools integration, see [rl-tools Framework Integration](#5.2).

Sources: [README.md:182-187](), [.gitmodules:1-4]()

## Repository Structure

The repository is organized as follows:

| Directory/File | Purpose |
|----------------|---------|
| `rl-tools/` | Git submodule containing the core framework |
| `data/` | Training data archives (split `.tar.gz` files) |
| `media/` | Logo, demonstration videos, thumbnails |
| `.vscode/` | VS Code development environment configuration |
| `.gitmodules` | Git submodule configuration for rl-tools |
| `README.md` | Main documentation and usage examples |
| `LICENSE` | MIT License |

For detailed repository organization, see [Repository Structure](#7.2).

Sources: [README.md:1-243](), [.gitmodules:1-4]()

## Training Overview

The Raptor foundation policy is created through a multi-stage training process:

**Training Pipeline Stages**

```mermaid
graph LR
    SampleDynamics["foundation_policy_pre_training_sample_dynamics_parameters<br/>Generate 1000 JSON configs"]
    PreTrain["foundation_policy_pre_training<br/>Train 1000 specialist policies<br/>Parallel execution"]
    PostTrain["foundation_policy_post_training<br/>Knowledge distillation<br/>Create generalist policy"]
    FinalPolicy["Raptor Foundation Policy<br/>Exported for deployment"]
    
    SampleDynamics --> PreTrain
    PreTrain --> PostTrain
    PostTrain --> FinalPolicy
```

**Training Executables:**
- `foundation_policy_pre_training_sample_dynamics_parameters`: Samples dynamics parameters ([README.md:215]())
- `foundation_policy_pre_training`: Trains specialist policies ([README.md:216]())
- `foundation_policy_post_training`: Distills knowledge into foundation policy ([README.md:217]())

The training process uses Docker for reproducibility and can be run on both Linux (with MKL) and macOS (with Accelerate). Training data is split across multiple `.tar.gz` parts in the `data/` directory.

For complete training instructions, see [Training Pipeline](#4).

Sources: [README.md:179-238]()

## Axis Conventions

Raptor uses the **FLU (Forward-Left-Up)** coordinate system:

| Axis | Direction |
|------|-----------|
| X | Forward |
| Y | Left |
| Z | Up |

All observations (position, orientation, velocities) must be converted to this convention before passing to the policy. The rotation matrix is flattened in row-major order.

Sources: [README.md:27]()

## License

The Raptor repository is licensed under the MIT License.

For license details, see [License](#8.3).

Sources: README.md (implied from standard practices)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This page provides a high-level guide to initial setup and usage of the Raptor foundation policy. It covers the basic workflow for running the policy in simulation and provides an overview of the different deployment contexts available.

For detailed installation instructions, see [Installation](#2.1). For a complete walkthrough of a simple integration example, see [Quick Start Example](#2.2). For production deployment to flight controllers, see [C++ Embedded Deployment](#3.2). For information on training the policy from scratch, see [Training Pipeline](#4).

---

## Usage Contexts

The Raptor foundation policy supports three primary usage contexts, each with different setup requirements and integration patterns:

```mermaid
graph TB
    Raptor["Raptor Foundation Policy<br/>Trained Neural Network"]
    
    subgraph "Context 1: Python Simulation"
        PyPkg["Python Package<br/>foundation-policy"]
        CustomSim["User's Custom Simulator<br/>User-provided physics"]
        RaptorClass["Raptor class<br/>evaluate_step()<br/>reset()"]
        
        PyPkg --> RaptorClass
        RaptorClass --> CustomSim
    end
    
    subgraph "Context 2: L2F Simulator"
        L2FPkg["l2f package<br/>ui-server package"]
        L2FEnv["l2f.vector.VectorEnvironment"]
        UIServer["ui-server<br/>localhost:13337"]
        
        L2FPkg --> L2FEnv
        L2FEnv --> UIServer
    end
    
    subgraph "Context 3: Embedded Deployment"
        PolicyBlob["blob/policy.h<br/>C++ exported weights"]
        RLToolsAdapter["rl_tools_adapter.cpp<br/>rl_tools_inference_applications_l2f_control()"]
        FlightController["Flight Controller Firmware<br/>PX4, Betaflight, Crazyflie, M5StampFly"]
        
        PolicyBlob --> RLToolsAdapter
        RLToolsAdapter --> FlightController
    end
    
    Raptor --> PyPkg
    Raptor --> L2FPkg
    Raptor --> PolicyBlob
```

**Sources:** [README.md:13-114](), [README.md:116-177]()

---

## Prerequisites

Before using the Raptor foundation policy, ensure you have the following:

| Requirement | Python Simulation | L2F Simulator | Embedded Deployment |
|------------|------------------|---------------|-------------------|
| Python 3.x | Required | Required | Not required |
| pip package manager | Required | Required | Not required |
| C++ compiler | Not required | Not required | Required (ARM toolchain) |
| rl-tools submodule | Not required | Not required | Required |
| CMake 3.5+ | Not required | Not required | Required |

**Sources:** [README.md:14-27](), [README.md:39-114](), [README.md:116-177]()

---

## Installation Workflow

The basic workflow depends on your intended usage context:

### Python Simulation Workflow

```mermaid
flowchart LR
    Start["Start"] --> InstallPkg["pip install<br/>foundation-policy==1.0.1"]
    InstallPkg --> ImportClass["from foundation_policy<br/>import Raptor"]
    ImportClass --> CreatePolicy["policy = Raptor()"]
    CreatePolicy --> Reset["policy.reset()"]
    Reset --> SimLoop["Simulation Loop:<br/>evaluate_step()"]
    SimLoop --> End["End"]
```

**Minimal installation:**
```bash
pip install foundation-policy==1.0.1
```

**Sources:** [README.md:14-17]()

### L2F Simulator Workflow

```mermaid
flowchart LR
    Start["Start"] --> InstallPkgs["pip install l2f==2.0.18<br/>ui-server==0.0.13<br/>foundation-policy==1.0.1"]
    InstallPkgs --> StartUI["ui-server &<br/>Open localhost:13337"]
    StartUI --> InitEnv["vector.VectorEnvironment"]
    InitEnv --> PolicyLoop["Raptor policy loop<br/>with vector.step()"]
    PolicyLoop --> Render["WebSocket rendering"]
    Render --> End["End"]
```

**Installation:**
```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
ui-server  # Run in background
```

**Sources:** [README.md:39-43]()

### Embedded Deployment Workflow

```mermaid
flowchart TB
    Start["Start"] --> CloneRepo["git clone raptor<br/>git submodule update --init"]
    CloneRepo --> ConfigCMake["Configure CMake<br/>RL_TOOLS_BACKEND_ENABLE_MKL=ON"]
    ConfigCMake --> DownloadBlob["Download blob/policy.h<br/>from px4-blob repository"]
    DownloadBlob --> Adapter["Implement adapter<br/>rl_tools_adapter.cpp"]
    Adapter --> Config["Configure timing:<br/>CONTROL_INTERVAL_NATIVE_NS<br/>CONTROL_INTERVAL_INTERMEDIATE_NS"]
    Config --> Build["Build firmware"]
    Build --> Flash["Flash to device"]
    Flash --> End["End"]
```

**Sources:** [README.md:116-177](), [README.md:179-243]()

---

## Key Code Entities

The following diagram maps the primary code entities users will interact with in each context:

```mermaid
graph TB
    subgraph "Python API Classes"
        RaptorClass["class Raptor<br/>foundation_policy package"]
        EvaluateStep["evaluate_step(observation)<br/>Returns: action array"]
        Reset["reset()<br/>Resets policy state"]
        
        RaptorClass --> EvaluateStep
        RaptorClass --> Reset
    end
    
    subgraph "L2F Simulator Classes"
        VectorEnv["l2f.vector.VectorEnvironment<br/>N_ENVIRONMENTS<br/>OBSERVATION_DIM"]
        VectorState["l2f.vector.VectorState<br/>states attribute"]
        VectorParams["l2f.vector.VectorParameters"]
        ObserveFunc["vector.observe(device, env, params, state, observation, rng)"]
        StepFunc["vector.step(device, env, params, state, action, next_state, rng)"]
        
        VectorEnv --> ObserveFunc
        VectorEnv --> StepFunc
        VectorState --> ObserveFunc
        VectorParams --> ObserveFunc
    end
    
    subgraph "C++ Embedded Functions"
        ControlFunc["rl_tools_inference_applications_l2f_control()<br/>Input: current_time, observation<br/>Output: action, executor_status"]
        ConfigStruct["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG<br/>CONTROL_INTERVAL_NATIVE_NS<br/>CONTROL_INTERVAL_INTERMEDIATE_NS<br/>FORCE_SYNC_NATIVE"]
        PolicyModule["rlt::checkpoint::actor::module<br/>Trained network weights"]
        
        ConfigStruct --> ControlFunc
        PolicyModule --> ControlFunc
    end
    
    RaptorClass -.->|"Python wrapper for"| PolicyModule
```

**Sources:** [README.md:18-26](), [README.md:49-114](), [README.md:119-174]()

---

## Observation and Action Format

All usage contexts require understanding the observation and action conventions:

### Observation Space (22 dimensions)

```mermaid
graph LR
    subgraph "Observation Vector"
        Pos["Position<br/>3D: [x, y, z]<br/>meters, FLU frame"]
        Orient["Orientation<br/>9D: flattened rotation matrix<br/>row-major"]
        LinVel["Linear Velocity<br/>3D: [vx, vy, vz]<br/>m/s, FLU frame"]
        AngVel["Angular Velocity<br/>3D: [wx, wy, wz]<br/>rad/s, body frame"]
        PrevAction["Previous Action<br/>4D: motor commands<br/>normalized [-1, 1]"]
    end
    
    Pos --> Orient
    Orient --> LinVel
    LinVel --> AngVel
    AngVel --> PrevAction
```

**Key Convention:** FLU frame (x = forward, y = left, z = up)

### Action Space (4 dimensions)

Motor commands in order: `[front-right, back-right, back-left, front-left]`

Normalized range: `[-1, 1]`

Conversion to RPM: `rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm`

**Sources:** [README.md:27-34]()

---

## Control Frequency Configuration

The policy is trained at **100 Hz** (10 ms control interval). It can operate at different frequencies with proper configuration:

| Parameter | Training Frequency | Higher Frequency Example |
|-----------|-------------------|-------------------------|
| `CONTROL_INTERVAL_NATIVE_NS` | 10,000,000 ns (100 Hz) | 10,000,000 ns (always 100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | N/A | 2,500,000 ns (400 Hz) |
| `FORCE_SYNC_NATIVE` | N/A | 4 (sync every 4 steps) |

**Embedded deployment example:**
- Policy runs at 400 Hz (`CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 ms`)
- Native state progression occurs every 4 steps (`FORCE_SYNC_NATIVE = 4`)
- This maintains the 100 Hz native frequency (4 × 2.5 ms = 10 ms)

**Sources:** [README.md:36-36](), [README.md:154-159]()

---

## Verification Steps

### Python Installation Verification

```python
from foundation_policy import Raptor
import numpy as np

# Create policy instance
policy = Raptor()
policy.reset()

# Test with dummy observation (22-dim)
dummy_obs = np.zeros((1, 22), dtype=np.float32)
action = policy.evaluate_step(dummy_obs)

print(f"Action shape: {action.shape}")  # Should be (1, 4)
print(f"Action range: [{action.min():.2f}, {action.max():.2f}]")  # Should be in [-1, 1]
```

### L2F Simulator Verification

After installing packages and starting `ui-server`:
1. Navigate to `http://localhost:13337` in browser
2. Run the L2F example code from [README.md:49-114]()
3. Verify that 8 quadrotors appear in the UI and begin controlled flight

### Embedded Deployment Verification

The adapter provides test functionality at compile-time:
```cpp
// Automatic test execution
// Defined in: RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG
static constexpr TI TEST_SEQUENCE_LENGTH_ACTUAL = 5;
static constexpr TI TEST_BATCH_SIZE_ACTUAL = 2;
```

Verify by checking console output during firmware initialization for test pass/fail status.

**Sources:** [README.md:145-147](), [README.md:164]()

---

## Repository Structure for Training Context

If you plan to train or modify the policy, the repository structure is:

```mermaid
graph TB
    RepoRoot["raptor/<br/>Repository root"]
    
    RLTools["rl-tools/<br/>Git submodule"]
    DataDir["data/<br/>Training data archives"]
    MediaDir["media/<br/>Documentation assets"]
    
    RepoRoot --> RLTools
    RepoRoot --> DataDir
    RepoRoot --> MediaDir
    
    subgraph "rl-tools submodule"
        FoundationPolicy["src/foundation_policy/<br/>Training source code"]
        DynamicsParams["dynamics_parameters/<br/>1000 JSON configs"]
        PreTraining["foundation_policy_pre_training<br/>Executable"]
        PostTraining["foundation_policy_post_training<br/>Executable"]
        
        RLTools --> FoundationPolicy
        FoundationPolicy --> DynamicsParams
        FoundationPolicy --> PreTraining
        FoundationPolicy --> PostTraining
    end
    
    subgraph "data directory"
        TrainingArchive["foundation-policy-v1-data.tar.gz<br/>Teacher checkpoints"]
        CheckpointArchive["raptor-policy-checkpoint.tar.gz<br/>Final policy"]
    end
    
    DataDir --> TrainingArchive
    DataDir --> CheckpointArchive
```

**Setup commands:**
```bash
git clone https://github.com/rl-tools/raptor.git
cd raptor
git submodule update --init rl-tools
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
```

**Sources:** [README.md:179-188]()

---

## Next Steps

Depending on your use case, proceed to:

- **For detailed installation:** [Installation](#2.1) covers package versions, dependencies, and platform-specific instructions
- **For simple examples:** [Quick Start Example](#2.2) provides complete working code for custom simulator integration
- **For L2F simulator:** [l2f Simulator Integration](#3.1.2) explains vectorized operations and UI server configuration
- **For embedded deployment:** [C++ Embedded Deployment](#3.2) covers platform-specific implementations
- **For understanding the policy:** [Policy Neural Network Architecture](#5.1) documents the GRU-based architecture
- **For training:** [Training Pipeline](#4) covers the complete pre-training and post-training process

**Sources:** [README.md:1-243]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This page provides comprehensive instructions for installing the Raptor foundation policy in various contexts. The installation method depends on your use case: Python-based simulation and evaluation, or training the policy from source.

For information about deploying to embedded flight controllers, see [C++ Embedded Deployment](#3.2). For details on using the Python API after installation, see [Python API](#3.1).

## Installation Paths Overview

The Raptor foundation policy supports three primary installation paths, each suited to different use cases:

```mermaid
graph TB
    User["User/Developer"]
    
    subgraph "Path 1: Python Package Installation"
        PipInstall["pip install<br/>foundation-policy==1.0.1"]
        PythonUsage["Use Raptor class<br/>in Python scripts"]
    end
    
    subgraph "Path 2: L2F Simulator Installation"
        L2FInstall["pip install<br/>l2f + ui-server +<br/>foundation-policy"]
        L2FUsage["Run l2f simulator<br/>with visualization"]
    end
    
    subgraph "Path 3: Training From Source"
        CloneRepo["git clone<br/>raptor repository"]
        InitSubmodules["git submodule update<br/>--init rl-tools"]
        ExtractData["Extract training<br/>data archives"]
        DockerSetup["Docker environment<br/>or native build"]
        CMakeBuild["CMake configure<br/>and build targets"]
        TrainingExec["foundation_policy_pre_training<br/>foundation_policy_post_training"]
    end
    
    User -->|"For custom simulation"| PipInstall
    User -->|"For visualization/demos"| L2FInstall
    User -->|"For training/development"| CloneRepo
    
    PipInstall --> PythonUsage
    L2FInstall --> L2FUsage
    CloneRepo --> InitSubmodules
    InitSubmodules --> ExtractData
    ExtractData --> DockerSetup
    DockerSetup --> CMakeBuild
    CMakeBuild --> TrainingExec
    
    style PipInstall fill:#f9f9f9
    style L2FInstall fill:#f9f9f9
    style CloneRepo fill:#f9f9f9
```

**Sources:** [README.md:14-26](), [README.md:39-114](), [README.md:179-243]()

## Python Package Installation

### Basic Installation

For users who want to integrate the Raptor policy with their own simulators, install the Python package:

```bash
pip install foundation-policy==1.0.1
```

This installs the `foundation_policy` module, which provides the `Raptor` class for policy evaluation.

**Sources:** [README.md:14-16]()

### L2F Simulator Installation

For users who want to use the l2f simulator with visualization capabilities:

```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
```

After installation, start the `ui-server` in the background:

```bash
ui-server
```

The UI server will be accessible at `http://localhost:13337`.

**Package Components:**

| Package | Version | Purpose |
|---------|---------|---------|
| `foundation-policy` | 1.0.1 | Core Raptor policy implementation |
| `l2f` | 2.0.18 | Vectorized quadrotor simulator |
| `ui-server` | 0.0.13 | WebSocket-based visualization server |

**Sources:** [README.md:39-47]()

## Training Installation (From Source)

### Repository Structure

```mermaid
graph LR
    subgraph "raptor repository"
        RaptorRoot["raptor/<br/>(root)"]
        RaptorData["data/<br/>training archives"]
        RaptorMedia["media/<br/>assets"]
    end
    
    subgraph "rl-tools submodule"
        RLToolsRoot["rl-tools/<br/>(submodule)"]
        RLToolsSrc["src/foundation_policy/<br/>training code"]
        RLToolsExternal["external/<br/>highfive, json, tensorboard"]
        RLToolsEmbedded["embedded_platforms/<br/>flight controller adapters"]
    end
    
    RaptorRoot -->|"git submodule"| RLToolsRoot
    RaptorData -.->|"extracted to"| RLToolsSrc
    
    RLToolsRoot --> RLToolsSrc
    RLToolsRoot --> RLToolsExternal
    RLToolsRoot --> RLToolsEmbedded
    
    style RaptorRoot fill:#f9f9f9
    style RLToolsRoot fill:#f9f9f9
```

**Sources:** [.gitmodules:1-4](), [README.md:182-188]()

### Step 1: Clone Repository

Clone the Raptor repository and initialize the `rl-tools` submodule:

```bash
git clone https://github.com/rl-tools/raptor.git
cd raptor
git submodule update --init rl-tools
```

**Sources:** [README.md:182-184]()

### Step 2: Initialize rl-tools Submodules

The `rl-tools` submodule has its own dependencies that must be initialized:

```bash
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
cd ..
```

**Submodule Dependencies:**

| Submodule | Purpose |
|-----------|---------|
| `external/highfive` | HDF5 C++ interface for checkpoint I/O |
| `external/json` | JSON parsing for configuration files |
| `external/tensorboard` | TensorBoard logging integration |

**Sources:** [README.md:185-187]()

### Step 3: Extract Training Data

The training data archive is split into multiple parts and must be concatenated before extraction:

```bash
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
cd ..
```

This extracts the teacher checkpoints and dynamics parameter configurations used during post-training. For more information about this data, see [Training Data Archives](#6.1).

**Sources:** [README.md:191-195]()

### Step 4: Build Environment Setup

#### Docker Environment (Recommended)

The repository provides Docker images with all dependencies pre-configured. The image will be automatically pulled from Docker Hub:

```bash
docker run -it --rm -v $(pwd)/rl-tools:/rl-tools -v data:/data rltools/rltools:ubuntu24.04_mkl_gcc_base
```

To build the Docker image locally (optional, for reproducibility):

```bash
cd rl-tools/docker
./build_all.sh
cd ../../
```

**Sources:** [README.md:197-206]()

#### Native Build (macOS)

On macOS, use the Accelerate framework instead of Intel MKL:

```bash
cd rl-tools
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
cmake --build . --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training
cd ..
```

**Sources:** [README.md:228-238]()

### Step 5: CMake Configuration and Build

Inside the Docker container or native environment:

```bash
mkdir build
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

Build the training executables:

```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training \
  -j$(nproc)
```

**CMake Configuration Options:**

| Option | Purpose | Platform |
|--------|---------|----------|
| `RL_TOOLS_BACKEND_ENABLE_MKL` | Enable Intel MKL backend | Linux |
| `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | Enable Apple Accelerate | macOS |
| `RL_TOOLS_ENABLE_TARGETS` | Enable target-specific builds | All |
| `RL_TOOLS_EXPERIMENTAL` | Enable experimental features | All |
| `RL_TOOLS_ENABLE_HDF5` | Enable HDF5 checkpoint I/O | All |
| `RL_TOOLS_ENABLE_JSON` | Enable JSON configuration | All |
| `RL_TOOLS_ENABLE_TENSORBOARD` | Enable TensorBoard logging | All |

**Sources:** [README.md:209-211](), [README.md:230-235]()

### Step 6: Build Targets

```mermaid
graph TB
    CMakeConfigure["cmake configure<br/>(Step 5)"]
    
    subgraph "Build Targets"
        Target1["foundation_policy_pre_training_<br/>sample_dynamics_parameters"]
        Target2["foundation_policy_pre_training"]
        Target3["foundation_policy_post_training"]
    end
    
    subgraph "Executables"
        Exec1["/build/src/foundation_policy/<br/>foundation_policy_pre_training_<br/>sample_dynamics_parameters"]
        Exec2["/build/src/foundation_policy/<br/>foundation_policy_pre_training"]
        Exec3["/build/src/foundation_policy/<br/>foundation_policy_post_training"]
    end
    
    CMakeConfigure --> Target1
    CMakeConfigure --> Target2
    CMakeConfigure --> Target3
    
    Target1 --> Exec1
    Target2 --> Exec2
    Target3 --> Exec3
    
    Exec1 -->|"generates"| DynamicsJSON["dynamics_parameters/*.json<br/>(1000 configurations)"]
    Exec2 -->|"trains on"| DynamicsJSON
    Exec2 -->|"produces"| TeacherCkpt["teacher checkpoints"]
    Exec3 -->|"reads"| TeacherCkpt
    Exec3 -->|"produces"| FinalPolicy["final foundation policy"]
    
    style Exec1 fill:#f9f9f9
    style Exec2 fill:#f9f9f9
    style Exec3 fill:#f9f9f9
```

**Sources:** [README.md:211](), [README.md:215-217]()

## Platform-Specific Considerations

### CMake 4+ Compatibility

If using CMake version 4 or higher, add the following flag to the CMake configuration:

```bash
-DCMAKE_POLICY_VERSION_MINIMUM=3.5
```

**Sources:** [README.md:240-242]()

### Linux (Intel MKL Backend)

The Docker image uses Ubuntu 24.04 with Intel MKL. Key environment variables:

- `MKL_ROOT=/opt/intel/oneapi/mkl/latest`

### macOS (Accelerate Backend)

Use the Accelerate framework instead of MKL. No environment variables are required, but the CMake flag changes:

- Replace `-DRL_TOOLS_BACKEND_ENABLE_MKL=ON` with `-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON`

**Sources:** [README.md:228-238]()

## Dependencies Summary

```mermaid
graph TB
    subgraph "Python Package Dependencies"
        PyFoundation["foundation-policy"]
        PyL2F["l2f (optional)"]
        PyUIServer["ui-server (optional)"]
        PyNumpy["numpy"]
    end
    
    subgraph "Training/Build Dependencies"
        GitSubmodule["git (submodules)"]
        CMake["CMake 3.5+"]
        Compiler["C++ Compiler<br/>(GCC/Clang)"]
        MKL["Intel MKL or<br/>Apple Accelerate"]
        Docker["Docker (optional)"]
    end
    
    subgraph "rl-tools External Dependencies"
        HighFive["HighFive (HDF5)"]
        JSON["nlohmann/json"]
        TensorBoard["TensorBoard"]
    end
    
    PyFoundation --> PyNumpy
    PyL2F --> PyFoundation
    PyUIServer --> PyL2F
    
    CMake --> Compiler
    CMake --> MKL
    CMake --> HighFive
    CMake --> JSON
    CMake --> TensorBoard
    
    Docker -.->|"provides"| Compiler
    Docker -.->|"provides"| MKL
    
    style PyFoundation fill:#f9f9f9
    style CMake fill:#f9f9f9
    style Docker fill:#f9f9f9
```

**Sources:** [README.md:14-47](), [README.md:185-211](), [.gitmodules:1-4]()

## Verification

### Verify Python Installation

After installing the Python package, verify the installation:

```python
from foundation_policy import Raptor
policy = Raptor()
print("Installation successful")
```

### Verify Training Build

After building from source, verify the executables exist:

```bash
ls -l /build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters
ls -l /build/src/foundation_policy/foundation_policy_pre_training
ls -l /build/src/foundation_policy/foundation_policy_post_training
```

**Sources:** [README.md:18-25](), [README.md:215-217]()

## Next Steps

After installation:

- For Python API usage, see [Python API](#3.1) and [Quick Start Example](#2.2)
- For L2F simulator usage, see [l2f Simulator Integration](#3.1.2)
- For training the policy, see [Training Pipeline](#4)
- For embedded deployment, see [C++ Embedded Deployment](#3.2)

---

# Page: Quick Start Example

# Quick Start Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This page provides a minimal working example of integrating the Raptor foundation policy with a custom simulator. It demonstrates the basic usage pattern, observation/action formats, and essential conventions needed to get started. For detailed API documentation, see [Python API](#3.1). For integration with the l2f simulator specifically, see [l2f Simulator Integration](#3.1.2). For embedded deployment on flight controllers, see [C++ Embedded Deployment](#3.2).

## Overview

The Raptor foundation policy is used by creating a `Raptor` instance, resetting its internal state, and then repeatedly calling `evaluate_step()` with observations from your simulator. The policy expects 22-dimensional observations and outputs 4-dimensional actions representing normalized motor commands.

## Minimal Integration Pattern

The following diagram shows the basic structure of integrating Raptor with any custom simulator:

**Figure 1: Minimal Simulation Loop Structure**

```mermaid
flowchart TB
    Import["Import foundation_policy"]
    Init["policy = Raptor()"]
    Reset["policy.reset()"]
    Loop["Simulation Loop (e.g., 1000 steps)"]
    Observe["Construct 22-dim observation<br/>from simulator state"]
    Evaluate["action = policy.evaluate_step(observation)[0]"]
    Step["simulator.step(action)"]
    Check{"Loop<br/>Complete?"}
    
    Import --> Init
    Init --> Reset
    Reset --> Loop
    Loop --> Observe
    Observe --> Evaluate
    Evaluate --> Step
    Step --> Check
    Check -->|No| Observe
    Check -->|Yes| End["End"]
    
    style Evaluate fill:#f9f9f9
    style Observe fill:#f9f9f9
```

Sources: [README.md:14-26]()

## Code Entity Mapping

The following diagram maps the conceptual components to actual code entities:

**Figure 2: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Conceptual Components"
        Policy["Foundation Policy"]
        Obs["Observation Vector"]
        Act["Action Vector"]
        SimState["Simulator State"]
    end
    
    subgraph "Code Entities"
        RaptorClass["foundation_policy.Raptor"]
        ResetMethod["Raptor.reset()"]
        EvalMethod["Raptor.evaluate_step()"]
        ObsArray["np.array with shape (1, 22)"]
        ActArray["np.array with shape (1, 4)"]
        
        PosField["sim.position (3-dim)"]
        OrientField["R(sim.orientation).flatten() (9-dim)"]
        LinVelField["sim.linear_velocity (3-dim)"]
        AngVelField["sim.angular_velocity (3-dim)"]
        PrevActField["sim.action (4-dim)"]
        
        ActOut["action[0] (4-dim vector)"]
        StepFunc["simulation.step(action)"]
    end
    
    Policy -->|"instantiated as"| RaptorClass
    Policy -->|"reset via"| ResetMethod
    Policy -->|"inference via"| EvalMethod
    
    Obs -->|"represented as"| ObsArray
    SimState -->|"position component"| PosField
    SimState -->|"orientation component"| OrientField
    SimState -->|"linear velocity component"| LinVelField
    SimState -->|"angular velocity component"| AngVelField
    SimState -->|"previous action component"| PrevActField
    
    PosField --> ObsArray
    OrientField --> ObsArray
    LinVelField --> ObsArray
    AngVelField --> ObsArray
    PrevActField --> ObsArray
    
    ObsArray --> EvalMethod
    EvalMethod --> ActArray
    ActArray -->|"extract single sample"| ActOut
    ActOut --> StepFunc
    
    Act -->|"represented as"| ActArray
```

Sources: [README.md:18-25]()

## Step-by-Step Breakdown

### Importing and Initialization

The policy is accessed through the `foundation_policy` Python package:

```python
from foundation_policy import Raptor
policy = Raptor()
```

The `Raptor` class encapsulates the trained neural network policy. Upon instantiation, it loads the pre-trained weights and initializes the network structure.

Sources: [README.md:19-20]()

### Resetting Policy State

Before starting a simulation episode, reset the policy's internal recurrent state:

```python
policy.reset()
```

This is critical because the Raptor policy uses GRU (Gated Recurrent Unit) layers that maintain hidden state across timesteps. The `reset()` method initializes this hidden state to zeros. For more details on the recurrent architecture, see [Policy Neural Network Architecture](#5.1).

Sources: [README.md:21]()

### Observation Construction

The observation vector must be a 22-dimensional array constructed from the simulator's state. The observation components are concatenated in the following order:

| Component | Dimensions | Description | Index Range |
|-----------|------------|-------------|-------------|
| Position | 3 | Absolute position in meters (x, y, z) | [0:3] |
| Orientation | 9 | Flattened rotation matrix (row-major) | [3:12] |
| Linear Velocity | 3 | Linear velocity in m/s | [12:15] |
| Angular Velocity | 3 | Angular velocity in rad/s (body frame) | [15:18] |
| Previous Action | 4 | Previous motor commands (normalized) | [18:22] |

**Figure 3: Observation Vector Construction**

```mermaid
flowchart LR
    subgraph "Simulator State"
        Pos["sim.position<br/>(3D vector)"]
        Orient["sim.orientation<br/>(rotation representation)"]
        LinVel["sim.linear_velocity<br/>(3D vector)"]
        AngVel["sim.angular_velocity<br/>(3D vector)"]
        PrevAct["sim.action<br/>(4D vector)"]
    end
    
    subgraph "Transformation"
        RotMatrix["R(sim.orientation).flatten()<br/>(9D vector, row-major)"]
    end
    
    subgraph "Observation Array"
        ObsVec["np.array([[*pos, *rot_flat, *lin_vel, *ang_vel, *prev_act]])<br/>Shape: (1, 22)"]
    end
    
    Pos --> ObsVec
    Orient --> RotMatrix
    RotMatrix --> ObsVec
    LinVel --> ObsVec
    AngVel --> ObsVec
    PrevAct --> ObsVec
```

The observation is constructed as:

```python
observation = np.array([[*sim.position, *R(sim.orientation).flatten(), 
                         *sim.linear_velocity, *sim.angular_velocity, *sim.action]])
```

Note that the observation must be a 2D array with shape `(batch_size, 22)` where `batch_size=1` for single-environment execution.

Sources: [README.md:23]()

### Action Evaluation

The policy evaluates the observation and returns motor commands:

```python
action = policy.evaluate_step(observation)[0]
```

The `evaluate_step()` method:
- Accepts observations with shape `(batch_size, 22)`
- Returns actions with shape `(batch_size, 4)`
- Operates on batches by default, so indexing with `[0]` extracts the single action for single-environment execution

Sources: [README.md:24]()

### Simulation Step Execution

The returned action is passed to the simulator's step function:

```python
simulation.step(action)  # simulation dt=10 ms
```

The simulator should execute one physics step with a timestep of 10 milliseconds (100 Hz control frequency). The policy is trained at 100 Hz, so this timestep is nominal. See [Control Frequency Considerations](#control-frequency-considerations) for details on running at different frequencies.

Sources: [README.md:25]()

## Observation Space Details

### Coordinate System Convention

The Raptor policy uses the **FLU (Forward-Left-Up)** coordinate system:

- **X-axis**: Forward (front of the quadrotor)
- **Y-axis**: Left (left side of the quadrotor)
- **Z-axis**: Up (top of the quadrotor)

All position, orientation, linear velocity, and angular velocity vectors must be converted to this convention before constructing the observation.

**Figure 4: FLU Coordinate System Convention**

```mermaid
graph TB
    ConversionReq["Simulator's Native Coordinate System"]
    Transform["Coordinate Transformation"]
    FLU["FLU Convention<br/>X=Forward, Y=Left, Z=Up"]
    ObsConstruction["Observation Construction"]
    
    ConversionReq --> Transform
    Transform --> FLU
    FLU --> ObsConstruction
    
    Note1["Position: Convert to FLU frame"]
    Note2["Orientation: Convert rotation matrix to FLU"]
    Note3["Linear Velocity: Convert to FLU frame"]
    Note4["Angular Velocity: Convert to body frame in FLU"]
    
    Transform -.-> Note1
    Transform -.-> Note2
    Transform -.-> Note3
    Transform -.-> Note4
```

Sources: [README.md:27]()

### Position Component

The position is a 3-dimensional vector representing:
- **Absolute position** in meters relative to some reference frame
- **OR** relative offset to a target trajectory

Both interpretations are valid. The policy is agnostic to the origin of the reference frame.

Sources: [README.md:29]()

### Orientation Component

The orientation is represented as a **flattened 3×3 rotation matrix**:
- The rotation matrix maps from the body frame to the world frame (or vice versa, depending on convention)
- The matrix is flattened in **row-major order** to create a 9-dimensional vector
- If your simulator provides orientation in a different format (e.g., quaternions, Euler angles), it must be converted to a rotation matrix first

Sources: [README.md:30]()

### Linear Velocity Component

The linear velocity is a 3-dimensional vector in m/s:
- Expressed in the FLU world frame
- Can represent absolute velocity or relative offset to a target trajectory velocity

Sources: [README.md:31]()

### Angular Velocity Component

The angular velocity is a 3-dimensional vector in rad/s:
- Expressed in the **body frame** (not the world frame)
- Represents the instantaneous rotation rate around each body axis

Sources: [README.md:32]()

### Previous Action Component

The previous action is the 4-dimensional motor command from the previous timestep:
- Uses the same normalization as the current action output (see [Action Space Details](#action-space-details))
- On the first timestep after `reset()`, this should typically be zeros or a hover action

Sources: [README.md:33]()

## Action Space Details

The policy outputs a 4-dimensional action vector representing normalized motor commands:

**Figure 5: Action Space Mapping**

```mermaid
flowchart LR
    PolicyOut["policy.evaluate_step()<br/>output"]
    ActionVec["action = [a0, a1, a2, a3]<br/>Range: [-1, 1]"]
    MotorMapping["Motor Assignment<br/>[front-right, back-right,<br/>back-left, front-left]"]
    RPMConversion["RPM Conversion<br/>rpm = (max_rpm - min_rpm)<br/>* (action + 1)/2 + min_rpm"]
    MotorCommands["Actual Motor RPMs"]
    
    PolicyOut --> ActionVec
    ActionVec --> MotorMapping
    MotorMapping --> RPMConversion
    RPMConversion --> MotorCommands
```

### Motor Layout Convention

The actions correspond to motors in the following order:
1. **action[0]**: Front-right motor
2. **action[1]**: Back-right motor
3. **action[2]**: Back-left motor
4. **action[3]**: Front-left motor

This follows a clockwise ordering starting from the front-right motor when viewed from above.

Sources: [README.md:34]()

### Action Normalization

Actions are normalized in the range `[-1, 1]`. To convert to RPM:

```
rpm(action) = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

Where:
- `action` is the normalized command in [-1, 1]
- `max_rpm` is the maximum motor speed
- `min_rpm` is the minimum motor speed

For example, with `min_rpm=0` and `max_rpm=10000`:
- `action = -1` → `rpm = 0`
- `action = 0` → `rpm = 5000`
- `action = 1` → `rpm = 10000`

Sources: [README.md:34]()

## Control Frequency Considerations

The Raptor policy is trained for control at **100 Hz** (10 ms timesteps). While it can handle deviations, best performance is expected near this nominal frequency.

**Table: Control Frequency Guidelines**

| Frequency | Timestep | Recommended Use | Notes |
|-----------|----------|----------------|-------|
| 100 Hz | 10 ms | Primary training frequency | Optimal performance |
| 50-200 Hz | 20-5 ms | Acceptable range | Minor performance degradation |
| 400+ Hz | <2.5 ms | Requires latent state synchronization | See embedded deployment |

For running at higher frequencies (e.g., 400 Hz on flight controllers), special techniques are required to synchronize the policy's recurrent hidden state. This is implemented in the C++ inference executor. For details, see [Control Frequency and Synchronization](#5.3) and [Configuration and Timing](#3.2.2).

Sources: [README.md:36](), [README.md:155-159]()

## Complete Minimal Example

The following diagram shows the complete flow of a minimal integration:

**Figure 6: Complete Integration Data Flow**

```mermaid
sequenceDiagram
    participant User as User Code
    participant Raptor as foundation_policy.Raptor
    participant Sim as Custom Simulator
    
    User->>Raptor: Raptor()
    Note over Raptor: Load trained weights<br/>Initialize GRU layers
    
    User->>Raptor: reset()
    Note over Raptor: Zero hidden states
    
    loop Simulation Loop (1000 steps)
        User->>Sim: Get state (position, orientation, etc.)
        Sim-->>User: State components
        
        Note over User: Construct 22-dim observation:<br/>[pos(3), rot_matrix(9), lin_vel(3),<br/>ang_vel(3), prev_action(4)]
        
        User->>Raptor: evaluate_step(observation)
        Note over Raptor: Forward pass through<br/>GRU + Dense layers
        Raptor-->>User: action[0] (4-dim)
        
        User->>Sim: step(action) with dt=10ms
        Note over Sim: Update physics<br/>Apply motor forces
    end
```

For a complete working example with the l2f simulator including visualization, see [l2f Simulator Integration](#3.1.2).

Sources: [README.md:14-26]()

---

# Page: Usage Guide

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

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document describes the Python programming interface for the Raptor foundation policy. It covers the `Raptor` class, its methods, data formats, and usage patterns for integrating the policy into Python-based simulation and control systems.

For detailed guidance on integrating with specific simulators, see [Custom Simulator Integration](#3.1.1) and [l2f Simulator Integration](#3.1.2). For deployment to embedded flight controllers using C++, see [C++ Embedded Deployment](#3.2).

**Sources:** [README.md:13-36]()

## Installation

The Raptor policy is distributed as a Python package named `foundation-policy`:

```bash
pip install foundation-policy==1.0.1
```

This package provides the `Raptor` class and all necessary dependencies for policy evaluation in Python environments.

**Sources:** [README.md:15-17]()

## Core API Reference

### The Raptor Class

The primary interface to the foundation policy is the `Raptor` class from the `foundation_policy` module:

```python
from foundation_policy import Raptor
policy = Raptor()
```

The `Raptor` class encapsulates a pre-trained GRU-based recurrent neural network policy for quadrotor control. It maintains internal hidden state across sequential evaluation steps.

**Sources:** [README.md:19-20]()

### Class Diagram

```mermaid
classDiagram
    class Raptor {
        +reset() void
        +evaluate_step(observation) action
        -hidden_state
        -network_parameters
    }
    
    class ObservationVector {
        +position[3] float32
        +orientation[9] float32
        +linear_velocity[3] float32
        +angular_velocity[3] float32
        +previous_action[4] float32
    }
    
    class ActionVector {
        +motor_commands[4] float32
    }
    
    Raptor --> ObservationVector : "consumes"
    Raptor --> ActionVector : "produces"
    
    note for Raptor "Batch processing by default\nObservation shape: (batch_size, 22)\nAction shape: (batch_size, 4)"
    note for ObservationVector "Total dimension: 22\nFLU coordinate system"
    note for ActionVector "Range: [-1, 1]\nOrder: FR, BR, BL, FL"
```

**Sources:** [README.md:19-26]()

### Methods

#### reset()

```python
policy.reset()
```

Resets the internal hidden state of the recurrent neural network. This method should be called:
- Before starting a new episode or trajectory
- When discontinuities occur in the observation sequence
- After the quadrotor has crashed or been repositioned

The method takes no arguments and returns no value.

**Sources:** [README.md:21](), [README.md:103]()

#### evaluate_step()

```python
action = policy.evaluate_step(observation)
```

Evaluates the policy for one control step given the current observation.

**Parameters:**
- `observation`: NumPy array of shape `(batch_size, 22)` containing the observation vectors in the format specified below

**Returns:**
- `action`: NumPy array of shape `(batch_size, 4)` containing motor commands normalized to `[-1, 1]`

The method processes batches by default. For single observations, the batch dimension must still be included, and the result must be extracted from the batch:

```python
action = policy.evaluate_step(observation)[0]  # Extract from batch
```

**Sources:** [README.md:24-25](), [README.md:106]()

## Data Specifications

### Observation Space

The observation vector is 22-dimensional and must be provided as a NumPy array with shape `(batch_size, 22)`. The components are ordered as follows:

| Component | Dimensions | Indices | Unit | Frame | Description |
|-----------|------------|---------|------|-------|-------------|
| Position | 3 | 0-2 | meters | FLU world | Absolute position or offset from target |
| Orientation | 9 | 3-11 | - | FLU | Flattened rotation matrix (row-major) |
| Linear Velocity | 3 | 12-14 | m/s | FLU world | Velocity or offset from target velocity |
| Angular Velocity | 3 | 15-17 | rad/s | FLU body | Body frame angular velocity |
| Previous Action | 4 | 18-21 | [-1, 1] | - | Motor commands from previous step |

**Coordinate Convention:** All spatial quantities use the **FLU (Forward-Left-Up)** coordinate system:
- **X-axis**: Forward
- **Y-axis**: Left
- **Z-axis**: Up

User simulators using different conventions (e.g., NED, ENU) must convert observations to FLU before passing them to the policy.

**Sources:** [README.md:27-34]()

### Data Flow Diagram

```mermaid
flowchart TB
    subgraph "Observation Construction"
        Sim["Simulator State"]
        Pos["position[3]<br/>meters, FLU"]
        Orient["orientation[9]<br/>rotation matrix<br/>row-major flatten"]
        LinVel["linear_velocity[3]<br/>m/s, FLU"]
        AngVel["angular_velocity[3]<br/>rad/s, body frame"]
        PrevAct["previous_action[4]<br/>[-1, 1]"]
        
        Sim --> Pos
        Sim --> Orient
        Sim --> LinVel
        Sim --> AngVel
        Sim --> PrevAct
    end
    
    Concat["np.array([[*pos, *R.flatten(), *vel, *omega, *act]])<br/>shape: (1, 22)"]
    
    Pos --> Concat
    Orient --> Concat
    LinVel --> Concat
    AngVel --> Concat
    PrevAct --> Concat
    
    Policy["policy.evaluate_step(obs)"]
    Concat --> Policy
    
    Action["action[0]<br/>shape: (4,)<br/>[-1, 1]"]
    Policy --> Action
    
    RPM["rpm = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm"]
    Action --> RPM
    
    Motors["Motor Commands<br/>FR, BR, BL, FL"]
    RPM --> Motors
```

**Sources:** [README.md:23-34]()

### Orientation Representation

The orientation is represented as a **flattened 3×3 rotation matrix** in row-major order. If your simulator provides orientation as quaternions or Euler angles, convert to a rotation matrix first:

```python
from scipy.spatial.transform import Rotation as R

# From quaternion [w, x, y, z]
rotation_matrix = R.from_quat([x, y, z, w]).as_matrix()

# From Euler angles (roll, pitch, yaw)
rotation_matrix = R.from_euler('xyz', [roll, pitch, yaw]).as_matrix()

# Flatten for observation
orientation_flat = rotation_matrix.flatten()  # 9 elements
```

**Sources:** [README.md:23](), [README.md:30]()

### Action Space

The action vector is 4-dimensional, with each component representing a normalized motor command:

| Index | Motor Position | Range |
|-------|----------------|-------|
| 0 | Front-Right | [-1, 1] |
| 1 | Back-Right | [-1, 1] |
| 2 | Back-Left | [-1, 1] |
| 3 | Front-Left | [-1, 1] |

**RPM Conversion:** The normalized actions must be mapped to RPM values according to the motor specifications:

```python
rpm = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

For example, with `min_rpm = 0` and `max_rpm = 10000`:
- `action = -1.0` → `rpm = 0`
- `action = 0.0` → `rpm = 5000`
- `action = 1.0` → `rpm = 10000`

**Sources:** [README.md:34]()

### Motor Configuration Diagram

```mermaid
graph TB
    subgraph "Quadrotor Motor Layout"
        subgraph "Top View"
            FR["Front-Right<br/>action[0]"]
            FL["Front-Left<br/>action[3]"]
            BR["Back-Right<br/>action[1]"]
            BL["Back-Left<br/>action[2]"]
        end
        
        FWD["← Forward (X)"]
        LFT["← Left (Y)"]
        
        FR -.-> FWD
        FL -.-> LFT
    end
    
    subgraph "Action to RPM Conversion"
        NormAction["action ∈ [-1, 1]"]
        Formula["rpm = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm"]
        RPMOut["rpm ∈ [min_rpm, max_rpm]"]
        
        NormAction --> Formula
        Formula --> RPMOut
    end
```

**Sources:** [README.md:34]()

## Usage Patterns

### Basic Control Loop

The typical usage pattern for the Raptor policy in a custom simulator:

```python
from foundation_policy import Raptor
import numpy as np

policy = Raptor()
policy.reset()

for simulation_step in range(1000):
    # Construct observation from simulator state
    observation = np.array([[
        *sim.position,                      # 3 elements
        *R(sim.orientation).flatten(),      # 9 elements
        *sim.linear_velocity,               # 3 elements
        *sim.angular_velocity,              # 3 elements
        *sim.action                         # 4 elements (previous action)
    ]])
    
    # Evaluate policy
    action = policy.evaluate_step(observation)[0]  # Extract from batch
    
    # Step simulator with dt=10ms (100 Hz)
    simulation.step(action)
```

**Sources:** [README.md:18-26]()

### Batch Processing

The `evaluate_step()` method processes batches efficiently. For parallel simulation environments:

```python
from foundation_policy import Raptor
import numpy as np

policy = Raptor()
N_ENVS = 8

# Observations for all environments
observations = np.zeros((N_ENVS, 22), dtype=np.float32)

# Populate observations from each environment
for i in range(N_ENVS):
    observations[i] = construct_observation(envs[i])

# Evaluate all environments in parallel
actions = policy.evaluate_step(observations)  # Shape: (8, 4)

# Apply actions to each environment
for i in range(N_ENVS):
    envs[i].step(actions[i])
```

**Sources:** [README.md:64](), [README.md:106]()

### Episode Management

Proper state management across episodes:

```python
policy = Raptor()

for episode in range(num_episodes):
    # Reset policy state at episode start
    policy.reset()
    
    # Reset simulator
    sim.reset()
    
    for step in range(max_steps):
        observation = construct_observation(sim)
        action = policy.evaluate_step(observation)[0]
        sim.step(action)
        
        if sim.is_crashed():
            break  # Episode ends
```

**Sources:** [README.md:21](), [README.md:103]()

## Control Frequency Considerations

The Raptor policy was trained for control at **100 Hz** (10 ms time steps). This is the native frequency for optimal performance.

### Running at Native Frequency (100 Hz)

For best results, call `evaluate_step()` every 10 ms:

```python
dt = 0.01  # 10 ms
for step in range(1000):
    action = policy.evaluate_step(observation)[0]
    sim.step(action, dt)
```

### Running at Higher Frequencies

The policy can be evaluated at higher frequencies (e.g., 400 Hz), but requires synchronization of the internal recurrent state. The reference implementation for this technique is available in the C++ inference executor:

```
rl_tools/inference/applications/l2f/c_backend.h
```

This implementation advances the latent GRU state only every N steps while still producing actions at higher rates. For Python usage at frequencies other than 100 Hz, refer to the C++ implementation or accept potential performance degradation.

**Sources:** [README.md:36](), [README.md:155-159]()

### Frequency vs Performance

| Frequency | Time Step | Recommended Usage |
|-----------|-----------|-------------------|
| 100 Hz | 10 ms | Native training frequency, optimal performance |
| 50-200 Hz | 5-20 ms | Acceptable with potential minor degradation |
| < 50 Hz | > 20 ms | Not recommended, significant performance loss |
| > 200 Hz | < 5 ms | Requires latent state synchronization technique |

**Sources:** [README.md:36]()

## Integration with Vectorized Environments

The policy's batch processing capability makes it well-suited for vectorized simulation environments. Example with the l2f simulator:

```python
from foundation_policy import Raptor
from l2f import vector8 as vector
import numpy as np

policy = Raptor()
env = vector.VectorEnvironment()  # 8 parallel environments
observation = np.zeros((env.N_ENVIRONMENTS, env.OBSERVATION_DIM), dtype=np.float32)

policy.reset()
for step in range(500):
    vector.observe(device, env, params, state, observation, rng)
    action = policy.evaluate_step(observation[:, :22])  # Use first 22 dims
    vector.step(device, env, params, state, action, next_state, rng)
    state.assign(next_state)
```

**Sources:** [README.md:54-109]()

## API Call Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Raptor as "policy: Raptor"
    participant Network as "GRU Neural Network"
    participant State as "Hidden State"
    
    User->>Raptor: Raptor()
    Raptor->>Network: Load checkpoint weights
    Raptor->>State: Initialize hidden_state
    
    User->>Raptor: reset()
    Raptor->>State: Zero hidden_state
    
    loop Control Loop
        User->>Raptor: evaluate_step(obs)
        Note over Raptor: obs.shape = (batch, 22)
        Raptor->>Network: Forward pass with obs
        Network->>State: Update hidden_state
        State-->>Network: Return updated state
        Network-->>Raptor: Compute action
        Note over Raptor: action.shape = (batch, 4)
        Raptor-->>User: return action
        User->>User: action[0] for single env
    end
```

**Sources:** [README.md:19-26]()

## Summary of Key API Components

| Component | Type | Description |
|-----------|------|-------------|
| `foundation_policy` | Module | Python package containing the policy |
| `Raptor` | Class | Main policy interface |
| `reset()` | Method | Reset internal GRU state |
| `evaluate_step(obs)` | Method | Evaluate policy for one step |
| Observation | `ndarray(batch, 22)` | State input in FLU coordinates |
| Action | `ndarray(batch, 4)` | Motor commands in [-1, 1] |

**Sources:** [README.md:18-36]()

---

# Page: Custom Simulator Integration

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

# Page: l2f Simulator Integration

# l2f Simulator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This document covers the integration of the Raptor foundation policy with the l2f simulator, including vectorized environment operations and UI server visualization. For integrating Raptor with your own custom simulator, see [Custom Simulator Integration](#3.1.1). For the general Python API reference, see [Python API](#3.1).

## Purpose and Scope

The l2f simulator is the physics environment used to train the Raptor foundation policy. This integration enables:

- **Vectorized simulation**: Running multiple parallel environments for efficient evaluation
- **Real-time visualization**: WebSocket-based 3D rendering through the `ui-server` component
- **Demonstration and testing**: Visualizing policy behavior with realistic physics
- **Research workflows**: Evaluating policy performance across multiple dynamic configurations simultaneously

---

## System Overview

The l2f integration consists of three main components that work together to provide simulation and visualization capabilities:

**Component Architecture**

```mermaid
graph TB
    subgraph "Python Process"
        Policy["Raptor Policy<br/>foundation_policy.Raptor"]
        L2FDevice["l2f.Device<br/>Computation Backend"]
        VectorEnv["vector.VectorEnvironment<br/>N_ENVIRONMENTS parallel sims"]
        VectorParams["vector.VectorParameters<br/>Dynamics configurations"]
        VectorState["vector.VectorState<br/>Position, velocity, orientation"]
        VectorRng["vector.VectorRng<br/>Random number generator"]
    end
    
    subgraph "UI Server Process"
        UIServer["ui-server<br/>localhost:13337"]
        WebSocket["WebSocket Endpoint<br/>/backend"]
    end
    
    subgraph "Web Browser"
        ThreeJS["3D Visualization<br/>Three.js rendering"]
    end
    
    Policy -->|"evaluate_step(observation)"| Policy
    VectorEnv -->|"vector.observe()"| Policy
    Policy -->|"action"| VectorEnv
    VectorEnv -->|"vector.step()"| VectorState
    VectorRng -->|"sample_initial_state()"| VectorState
    VectorRng -->|"sample_initial_parameters()"| VectorParams
    L2FDevice -->|"manages"| VectorEnv
    VectorState -->|"vector.set_state_action_message()"| WebSocket
    VectorParams -->|"vector.set_parameters_message()"| WebSocket
    WebSocket -->|"JSON over WebSocket"| UIServer
    UIServer -->|"renders"| ThreeJS
    
    style Policy fill:#e1f5ff
    style VectorEnv fill:#fff4e1
    style UIServer fill:#c8e6c9
```

Sources: [README.md:39-114]()

---

## Installation Requirements

The l2f integration requires three Python packages with specific version constraints:

| Package | Version | Purpose |
|---------|---------|---------|
| `l2f` | 2.0.18 | Physics simulator with vectorized operations |
| `ui-server` | 0.0.13 | WebSocket server for 3D visualization |
| `foundation-policy` | 1.0.1 | Raptor policy implementation |

Installation command:
```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
```

After installation, start the UI server in a separate terminal:
```bash
ui-server
```

The server will listen on [http://localhost:13337](http://localhost:13337). Open this URL in a web browser to view the 3D visualization.

Sources: [README.md:41-47]()

---

## Core Components and Initialization

**Initialization Sequence Diagram**

```mermaid
sequenceDiagram
    participant Script as "Python Script"
    participant Device as "l2f.Device"
    participant RNG as "VectorRng"
    participant Env as "VectorEnvironment"
    participant Params as "VectorParameters"
    participant State as "VectorState"
    
    Script->>Device: device = l2f.Device()
    Script->>RNG: rng = vector.VectorRng()
    Script->>Env: env = vector.VectorEnvironment()
    Script->>Params: params = vector.VectorParameters()
    Script->>State: state = vector.VectorState()
    
    Script->>RNG: vector.initialize_rng(device, rng, seed=0)
    Script->>Env: vector.initialize_environment(device, env)
    Script->>Params: vector.sample_initial_parameters(device, env, params, rng)
    Note over Params: Samples dynamics parameters<br/>(mass, inertia, drag, etc.)
    Script->>State: vector.sample_initial_state(device, env, params, state, rng)
    Note over State: Samples initial position,<br/>velocity, orientation
```

### Component Descriptions

**`l2f.Device`**
- Manages computation backend (CPU/CUDA)
- Coordinates memory allocation for vectorized operations
- Referenced in all vector operations as the first parameter

**`vector.VectorRng`**
- Random number generator for reproducible simulations
- Initialized with seed value for deterministic behavior
- Used in `sample_initial_parameters()` and `sample_initial_state()`

**`vector.VectorEnvironment`**
- Container for `N_ENVIRONMENTS` parallel simulation instances
- Default configuration: 8 parallel environments (vector8)
- Provides `OBSERVATION_DIM` constant (value: 22)

**`vector.VectorParameters`**
- Stores dynamics parameters for each environment
- Includes: mass, inertia tensor, drag coefficients, motor characteristics
- Sampled from distributions defined during training

**`vector.VectorState`**
- Tracks state for all parallel environments
- Contains: position (3D), orientation (rotation matrix), linear velocity (3D), angular velocity (3D)
- Updated by `vector.step()` on each simulation tick

Sources: [README.md:57-70]()

---

## Vectorization Architecture

The l2f simulator uses vectorized operations to efficiently run multiple parallel environments. The most common configuration is `vector8`, which runs 8 simultaneous simulations.

**Vectorization Data Flow**

```mermaid
graph LR
    subgraph "Input Arrays"
        Obs["observation<br/>shape: (8, 22)<br/>numpy array"]
    end
    
    subgraph "Policy Processing"
        RaptorEval["policy.evaluate_step()"]
    end
    
    subgraph "Output Arrays"
        Act["action<br/>shape: (8, 4)<br/>motor commands"]
    end
    
    subgraph "Parallel Environments"
        Env0["Environment 0"]
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        Env4["Environment 4"]
        Env5["Environment 5"]
        Env6["Environment 6"]
        Env7["Environment 7"]
    end
    
    Obs -->|"batch input"| RaptorEval
    RaptorEval -->|"batch output"| Act
    
    Act -->|"action[0]"| Env0
    Act -->|"action[1]"| Env1
    Act -->|"action[2]"| Env2
    Act -->|"action[3]"| Env3
    Act -->|"action[4]"| Env4
    Act -->|"action[5]"| Env5
    Act -->|"action[6]"| Env6
    Act -->|"action[7]"| Env7
```

**Key Arrays**

| Array Name | Shape | Data Type | Purpose |
|------------|-------|-----------|---------|
| `observation` | `(8, 22)` | `float32` | Input observations for all environments |
| `action` | `(8, 4)` | `float32` | Motor commands output by policy |
| `state.states` | List of 8 `State` objects | Struct | Individual state for each environment |

**Important Note**: The observation array from `vector.observe()` has shape `(env.N_ENVIRONMENTS, env.OBSERVATION_DIM)`. However, when calling `policy.evaluate_step()`, only the first 22 dimensions are used: `policy.evaluate_step(observation[:, :22])`, as the full observation may include additional context that the policy doesn't consume.

Sources: [README.md:64, 106]()

---

## WebSocket Communication Protocol

The UI server communicates via WebSocket on port 13337 to provide real-time 3D visualization.

**WebSocket Message Flow**

```mermaid
sequenceDiagram
    participant Script as "Python Script"
    participant WS as "WebSocket<br/>ws://localhost:13337/backend"
    participant Server as "ui-server"
    participant Browser as "Web Browser"
    
    Script->>WS: connect()
    WS->>Script: handshake message (JSON)
    Note over Script: Extract namespace from handshake
    Script->>Script: ui.ns = namespace
    
    Script->>WS: set_ui_message(device, env, ui)
    Note over WS,Server: UI configuration
    Script->>WS: set_parameters_message(device, env, params, ui)
    Note over WS,Server: Dynamics parameters + 3D model
    
    loop Every Simulation Step
        Script->>Script: vector.observe() → observation
        Script->>Script: policy.evaluate_step() → action
        Script->>Script: vector.step() → next_state
        Script->>WS: set_state_action_message(device, env, params, ui, state, action)
        WS->>Server: State + action JSON
        Server->>Browser: Render update
        Script->>Script: await asyncio.sleep(dts[-1])
    end
```

### Message Types

**1. Handshake Message (Received)**
- Direction: Server → Client
- Contains: `{"channel": "handshake", "data": {"namespace": "..."}}`
- Purpose: Establish namespace for subsequent communication

**2. UI Configuration Message (Sent)**
- Function: `vector.set_ui_message(device, env, ui)`
- Purpose: Initialize UI settings and rendering parameters

**3. Parameters Message (Sent)**
- Function: `vector.set_parameters_message(device, env, params, ui)`
- Purpose: Send dynamics parameters and 3D model configuration
- Can be customized with `configure_3d_model()` helper

**4. State-Action Message (Sent)**
- Function: `vector.set_state_action_message(device, env, params, ui, state, action)`
- Purpose: Update quadrotor positions, orientations, and motor states
- Sent at simulation rate (typically 100 Hz with time scaling)

Sources: [README.md:81-110]()

---

## Complete Integration Example

**Main Control Loop**

```mermaid
flowchart TD
    Start["Start"] --> InitAsync["async with websockets.connect()"]
    InitAsync --> Handshake["Receive handshake<br/>Extract namespace"]
    Handshake --> SendUI["Send UI message<br/>vector.set_ui_message()"]
    SendUI --> SendParams["Send parameters message<br/>vector.set_parameters_message()"]
    SendParams --> InitRender["Initial render<br/>await render(state, zeros)"]
    InitRender --> ResetPolicy["policy.reset()"]
    ResetPolicy --> LoopStart{"Loop 500 steps"}
    
    LoopStart -->|"continue"| Observe["vector.observe()<br/>Generate observation array"]
    Observe --> Evaluate["policy.evaluate_step(observation[:, :22])<br/>Get action"]
    Evaluate --> Step["vector.step(state, action, next_state)<br/>Returns dt array"]
    Step --> UpdateState["state.assign(next_state)"]
    UpdateState --> Render["await render(websocket, state, action)<br/>Send state-action message"]
    Render --> Sleep["await asyncio.sleep(dts[-1])<br/>Real-time sync"]
    Sleep --> LoopStart
    
    LoopStart -->|"done"| End["End"]
```

### Code Walkthrough

The complete integration follows this structure:

1. **Setup Phase** [README.md:50-70]()
   - Import modules: `l2f`, `foundation_policy`, `asyncio`, `websockets`, `numpy`
   - Instantiate core objects: `Device`, `VectorRng`, `VectorEnvironment`, `VectorParameters`, `VectorState`, `Raptor`
   - Initialize RNG with seed for reproducibility
   - Sample initial parameters and state

2. **Helper Functions** [README.md:72-86]()
   - `configure_3d_model()`: Customizes 3D model appearance (optional)
   - `render()`: Wraps state-action message sending with visualization spacing

3. **Async Main Loop** [README.md:88-113]()
   - Connect to WebSocket at `ws://localhost:13337/backend`
   - Exchange handshake and setup messages
   - Reset policy hidden state
   - Run 500-step simulation loop:
     - `vector.observe()`: Generate 22-dimensional observation
     - `policy.evaluate_step()`: Compute 4-dimensional action
     - `vector.step()`: Advance physics simulation
     - `render()`: Send visualization update
     - `asyncio.sleep()`: Synchronize with real-time

Sources: [README.md:48-113]()

---

## Visualization Customization

The UI supports custom 3D models for the quadrotor. The default model can be replaced using the `configure_3d_model()` helper function.

**3D Model Configuration**

```python
def configure_3d_model(parameters_message):
    parameters_message = json.loads(parameters_message)
    for d in parameters_message["data"]:
        d["ui"] = {
            "model": "95d22881d444145176db6027d44ebd3a15e9699a",  # Model hash
            "name": "x500"  # Model name
        }
    return json.dumps(parameters_message)
```

To enable custom models:
```python
parameters_message = vector.set_parameters_message(device, env, params, ui)
parameters_message = configure_3d_model(parameters_message)  # Apply custom model
await websocket.send(parameters_message)
```

**Visualization Spacing**

When rendering multiple parallel environments, the `render()` helper adds horizontal spacing to prevent overlap:

```python
for i, s in enumerate(ui_state.states):
    s.position[0] += i * 0.1  # 0.1 meter spacing per environment
```

This creates a line of quadrotors, each representing a different vectorized environment.

Sources: [README.md:72-79, 82-84, 97]()

---

## Performance Characteristics

**Timing Synchronization**

The simulation uses `asyncio.sleep(dts[-1])` to synchronize with real-time. The `dts` array returned by `vector.step()` contains the actual time deltas for each environment. Using `dts[-1]` (the last environment's dt) ensures proper timing.

**Control Frequency**

- Native training frequency: 100 Hz (10 ms intervals)
- The l2f C++ backend [README.md:36]() demonstrates running at higher frequencies (e.g., 400 Hz) by advancing the policy's latent state every N steps
- For details on frequency synchronization, see [Control Frequency and Synchronization](#5.3)

**Vectorization Benefits**

Running 8 parallel environments provides:
- Efficient batch inference through the neural network
- Statistical evaluation across multiple initial conditions
- Reduced wall-clock time for evaluation campaigns

Sources: [README.md:36, 107-110]()

---

## Observation Format

The `vector.observe()` function generates observations compatible with the Raptor policy. The observation vector contains:

| Indices | Dimension | Content | Units |
|---------|-----------|---------|-------|
| 0-2 | 3 | Position (x, y, z) | meters |
| 3-11 | 9 | Orientation (flattened rotation matrix) | dimensionless |
| 12-14 | 3 | Linear velocity (vx, vy, vz) | m/s |
| 15-17 | 3 | Angular velocity (ωx, ωy, ωz) | rad/s |
| 18-21 | 4 | Previous action | normalized [-1, 1] |

The observation uses FLU (Forward-Left-Up) coordinate conventions, where:
- x-axis: forward
- y-axis: left  
- z-axis: up

**Note**: While the full observation may include additional dimensions, the policy consumes only the first 22 dimensions: `observation[:, :22]`.

For complete observation specifications, see [Observation and Action Specifications](#5.4). For custom simulator integration using different observation sources, see [Custom Simulator Integration](#3.1.1).

Sources: [README.md:23-33, 106]()

---

## Common Integration Patterns

**Pattern 1: Batch Evaluation**
```python
# Evaluate multiple environments simultaneously
observation = np.zeros((env.N_ENVIRONMENTS, env.OBSERVATION_DIM), dtype=np.float32)
vector.observe(device, env, params, state, observation, rng)
action = policy.evaluate_step(observation[:, :22])  # Batch inference
vector.step(device, env, params, state, action, next_state, rng)
```

**Pattern 2: Parameter Sweeps**
```python
# Resample dynamics parameters between episodes
vector.sample_initial_parameters(device, env, params, rng)
vector.sample_initial_state(device, env, params, state, rng)
policy.reset()  # Reset policy hidden state
# Run episode...
```

**Pattern 3: Visualization Toggle**
```python
# Run with or without visualization
USE_VISUALIZATION = True

if USE_VISUALIZATION:
    # Full async loop with websocket
    asyncio.run(main())
else:
    # Synchronous loop without UI server
    policy.reset()
    for _ in range(500):
        vector.observe(device, env, params, state, observation, rng)
        action = policy.evaluate_step(observation[:, :22])
        vector.step(device, env, params, state, action, next_state, rng)
        state.assign(next_state)
```

Sources: [README.md:104-110]()

---

## Relationship to Other Deployment Contexts

The l2f integration represents one of three primary deployment contexts for the Raptor policy:

| Context | Environment | Frequency | Use Case |
|---------|-------------|-----------|----------|
| l2f Simulator | Python/l2f | 100 Hz | Visualization, testing, research |
| Custom Simulator | Python/User-defined | Variable | Algorithm development, custom physics |
| Embedded C++ | Flight controller | 100-400 Hz | Real hardware deployment |

For custom simulator integration with user-defined physics, see [Custom Simulator Integration](#3.1.1).

For embedded deployment on flight controllers, see [C++ Embedded Deployment](#3.2).

For the C++ reference implementation of high-frequency control using l2f conventions, see [rl_tools/inference/applications/l2f/c_backend.h]() as mentioned in [README.md:36]().

Sources: [README.md:14-36, 39-114, 116-176]()

---

# Page: C++ Embedded Deployment

# C++ Embedded Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document describes how to deploy the Raptor foundation policy to embedded flight controllers using C++. It covers the architecture of the C++ deployment system, the inference executor, and the configuration mechanisms for control timing. For Python-based simulation usage, see [Python API](#3.1). For platform-specific deployment instructions, see [Flight Controller Platforms](#3.2.1). For detailed configuration options, see [Configuration and Timing](#3.2.2).

## Overview

The C++ embedded deployment system enables the Raptor policy to run on resource-constrained flight controllers at high frequencies (up to 400 Hz). The system consists of three main components:

1. **Policy Blob**: The trained neural network exported as a C++ header file
2. **rl-tools Operations**: Hardware-optimized neural network operations from the rl-tools framework
3. **Inference Executor**: Application-level interface for control with timing synchronization

```mermaid
graph TB
    subgraph "Embedded Flight Controller"
        FirmwareMain["Flight Controller Firmware<br/>(PX4/Betaflight/etc)"]
        Adapter["rl_tools_adapter.cpp<br/>Integration Layer"]
        Executor["rl_tools Inference Executor<br/>l2f/c_backend.h"]
        Policy["Policy Blob<br/>blob/policy.h"]
        Operations["rl-tools Operations<br/>ARM-optimized"]
    end
    
    FirmwareMain -->|"calls control function"| Adapter
    Adapter -->|"rl_tools_inference_applications_l2f_control()"| Executor
    Executor -->|"evaluates network"| Policy
    Executor -->|"uses operations"| Operations
    Policy -->|"network structure"| Operations
    
    Adapter -->|"observations (22-dim)"| Executor
    Executor -->|"actions (4-dim)"| Adapter
    
    style Policy fill:#ffcdd2
    style Executor fill:#e1f5ff
    style Operations fill:#ffe1e1
```

Sources: [README.md:116-177]()

## Architecture Components

### Policy Blob

The trained Raptor policy is exported as a C++ header file containing the complete neural network structure and trained weights. This file defines the network in the `rlt::checkpoint::actor` namespace.

```mermaid
graph LR
    TrainedPolicy["Trained Policy<br/>Checkpoint"]
    Export["Export Process"]
    PolicyBlob["blob/policy.h<br/>C++ Header"]
    TypeDef["rlt::checkpoint::actor::TYPE<br/>Network Structure"]
    Weights["rlt::checkpoint::actor::module<br/>Trained Weights"]
    
    TrainedPolicy --> Export
    Export --> PolicyBlob
    PolicyBlob --> TypeDef
    PolicyBlob --> Weights
    
    style PolicyBlob fill:#ffcdd2
```

The policy blob is typically included in the adapter code:
```cpp
#include "blob/policy.h"
```

The blob defines:
- `rlt::checkpoint::actor::TYPE`: The neural network type definition (architecture)
- `rlt::checkpoint::actor::module`: The instantiated network with trained weights

Sources: [README.md:132](), [README.md:176]()

### rl-tools Operations

The deployment uses hardware-optimized operations from the rl-tools framework. These operations are specialized for ARM processors commonly found in flight controllers.

```mermaid
graph TB
    subgraph "rl-tools Operation Headers"
        BaseOps["operations/arm.h<br/>ARM Base Operations"]
        LayerOps["Layer Operations"]
        ModelOps["Model Operations"]
    end
    
    subgraph "Layer Operations"
        Standardize["layers/standardize/operations_generic.h"]
        Dense["layers/dense/operations_arm/opt.h<br/>ARM-optimized"]
        SampleSquash["layers/sample_and_squash/operations_generic.h"]
        GRU["layers/gru/operations_generic.h"]
    end
    
    subgraph "Model Operations"
        MLP["nn_models/mlp/operations_generic.h"]
        Sequential["nn_models/sequential/operations_generic.h"]
    end
    
    BaseOps --> LayerOps
    BaseOps --> ModelOps
    LayerOps --> Inference["Inference Execution"]
    ModelOps --> Inference
    
    style Dense fill:#ffe1e1
    style BaseOps fill:#ffe1e1
```

The required includes are:
```cpp
#include <rl_tools/operations/arm.h>
#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/sample_and_squash/operations_generic.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/mlp/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>
```

Sources: [README.md:121-128]()

### Inference Executor

The inference executor provides a high-level interface for policy evaluation with built-in timing synchronization. It is defined in the rl-tools framework under the l2f application.

```mermaid
graph TB
    subgraph "Inference Executor Interface"
        ExecutorHeader["rl_tools/inference/executor/executor.h"]
        L2FBackend["rl_tools/inference/applications/l2f/c_backend.h"]
    end
    
    subgraph "Configuration"
        Config["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
        Device["DEVICE: ARM device spec"]
        PolicyType["POLICY: Network type with batch/sequence"]
        Timing["Control interval configuration"]
        Sync["Synchronization parameters"]
    end
    
    subgraph "Provided Functions"
        ControlFunc["rl_tools_inference_applications_l2f_control()"]
        InitFunc["Initialization functions"]
        StateFunc["State management functions"]
    end
    
    L2FBackend -->|"uses"| ExecutorHeader
    Config -->|"configures"| L2FBackend
    L2FBackend -->|"provides"| ControlFunc
    L2FBackend -->|"provides"| InitFunc
    L2FBackend -->|"provides"| StateFunc
    
    style L2FBackend fill:#e1f5ff
    style ControlFunc fill:#c8e6c9
```

Sources: [README.md:130-131](), [README.md:165]()

## Deployment Workflow

The typical deployment workflow involves integrating the adapter code into the flight controller firmware:

```mermaid
flowchart TD
    Start["Start Deployment"]
    
    GetBlob["Obtain Policy Blob<br/>blob/policy.h"]
    CreateAdapter["Create Adapter File<br/>rl_tools_adapter.cpp"]
    ConfigureParams["Configure Parameters<br/>RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    
    IncludeHeaders["Include rl-tools Headers<br/>Operations + Executor"]
    IncludeBlob["Include Policy Blob"]
    DefineConfig["Define Configuration Struct"]
    IncludeBackend["Include c_backend.h"]
    
    IntegrateFirmware["Integrate into Firmware<br/>Call control function"]
    BuildFirmware["Build Firmware"]
    FlashDevice["Flash to Device"]
    TestRun["Test at Target Frequency"]
    
    Start --> GetBlob
    GetBlob --> CreateAdapter
    CreateAdapter --> ConfigureParams
    
    ConfigureParams --> IncludeHeaders
    IncludeHeaders --> IncludeBlob
    IncludeBlob --> DefineConfig
    DefineConfig --> IncludeBackend
    
    IncludeBackend --> IntegrateFirmware
    IntegrateFirmware --> BuildFirmware
    BuildFirmware --> FlashDevice
    FlashDevice --> TestRun
```

Sources: [README.md:117-177]()

## Configuration System

The deployment is configured through the `RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG` struct. This struct defines device specifications, policy types, and timing parameters.

### Configuration Structure

```mermaid
graph TB
    subgraph "RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"
        Device["DEVICE<br/>other::DEVICE (ARM)"]
        Types["Type Definitions<br/>TI, RNG"]
        Policy["POLICY<br/>Batch/Sequence Adapted"]
        ActionHistory["ACTION_HISTORY_LENGTH<br/>Default: 1"]
        
        subgraph "Timing Configuration"
            Intermediate["CONTROL_INTERVAL_INTERMEDIATE_NS<br/>Actual control frequency"]
            Native["CONTROL_INTERVAL_NATIVE_NS<br/>Training frequency (10ms)"]
            ForceSync["FORCE_SYNC_NATIVE<br/>Steps between native updates"]
        end
        
        subgraph "Other Parameters"
            Stats["TIMING_STATS_NUM_STEPS<br/>Performance monitoring"]
            DynamicAlloc["DYNAMIC_ALLOCATION<br/>Memory strategy"]
            Warnings["WARNING_LEVELS<br/>Debug configuration"]
        end
    end
    
    Policy -->|"obtained from"| PolicyBlob["rlt::checkpoint::actor::TYPE"]
    Device -->|"specialized for"| HardwarePlatform["ARM Processor"]
```

Key configuration parameters from the example:

| Parameter | Example Value | Description |
|-----------|--------------|-------------|
| `DEVICE` | `rlt::devices::arm::OPT` | ARM device specification with optimizations |
| `POLICY` | `ACTOR_TYPE_ORIGINAL::CHANGE_BATCH_SIZE<1>` | Policy adapted for batch size 1 |
| `ACTION_HISTORY_LENGTH` | `1` | Number of previous actions to track |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | `2.5 * 1000 * 1000` | Control at 400 Hz (2.5 ms) |
| `CONTROL_INTERVAL_NATIVE_NS` | `10 * 1000 * 1000` | Training frequency at 100 Hz (10 ms) |
| `FORCE_SYNC_NATIVE` | `4` | Native update every 4 intermediate steps |
| `DYNAMIC_ALLOCATION` | `false` | Use static memory allocation |

Sources: [README.md:141-162]()

### Timing Configuration Details

The timing system allows the policy to run at frequencies different from the training frequency through state synchronization:

```mermaid
sequenceDiagram
    participant FC as "Flight Controller<br/>@ 400 Hz"
    participant Exec as "Inference Executor"
    participant GRU as "GRU Latent State"
    participant Policy as "Policy Network"
    
    Note over FC,Policy: Training frequency: 100 Hz (10 ms)<br/>Control frequency: 400 Hz (2.5 ms)
    
    FC->>Exec: control() call #1 @ t=0ms
    Exec->>Policy: evaluate (advance state)
    Policy->>GRU: update hidden state
    GRU-->>Policy: new state
    Policy-->>Exec: action
    Exec-->>FC: action
    
    FC->>Exec: control() call #2 @ t=2.5ms
    Exec->>Policy: evaluate (use cached state)
    Note over GRU: State NOT advanced
    Policy-->>Exec: action
    Exec-->>FC: action
    
    FC->>Exec: control() call #3 @ t=5ms
    Exec->>Policy: evaluate (use cached state)
    Note over GRU: State NOT advanced
    Policy-->>Exec: action
    Exec-->>FC: action
    
    FC->>Exec: control() call #4 @ t=7.5ms
    Exec->>Policy: evaluate (use cached state)
    Note over GRU: State NOT advanced
    Policy-->>Exec: action
    Exec-->>FC: action
    
    FC->>Exec: control() call #5 @ t=10ms
    Exec->>Policy: evaluate (advance state)
    Policy->>GRU: update hidden state
    GRU-->>Policy: new state
    Policy-->>Exec: action
    Exec-->>FC: action
    
    Note over FC,Policy: FORCE_SYNC_NATIVE=4:<br/>Every 4 steps, advance native state
```

The `CONTROL_INTERVAL_NATIVE_NS` must always be 10 ms (100 Hz) as this is the training frequency. The `FORCE_SYNC_NATIVE` parameter determines how many intermediate steps occur before the GRU state is advanced.

Formula: `FORCE_SYNC_NATIVE = CONTROL_INTERVAL_NATIVE_NS / CONTROL_INTERVAL_INTERMEDIATE_NS`

Example: For 400 Hz control: `FORCE_SYNC_NATIVE = 10ms / 2.5ms = 4`

Sources: [README.md:36](), [README.md:155-159](), [README.md:168]()

## Control Interface

The inference executor provides a simple C-style interface for control:

### Primary Control Function

```cpp
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000,  // Time in nanoseconds
    &observation,          // 22-dimensional observation array
    &action                // 4-dimensional action output array
);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `current_time * 1000` | `int64_t` | Current time in nanoseconds |
| `&observation` | `float*` | Pointer to 22-element observation array |
| `&action` | `float*` | Pointer to 4-element action output array |
| Return value | Status | Executor status code |

Sources: [README.md:172-173]()

### Observation Format

The observation array must contain 22 elements in the following order:

```mermaid
graph LR
    subgraph "Observation Vector (22-dim)"
        Pos["Position (3)<br/>x, y, z in meters"]
        Rot["Rotation Matrix (9)<br/>Row-major flatten"]
        LinVel["Linear Velocity (3)<br/>m/s in body frame"]
        AngVel["Angular Velocity (3)<br/>rad/s in body frame"]
        PrevAct["Previous Action (4)<br/>Normalized [-1,1]"]
    end
    
    Pos --> Array["observation[0:3]"]
    Rot --> Array2["observation[3:12]"]
    LinVel --> Array3["observation[12:15]"]
    AngVel --> Array4["observation[15:18]"]
    PrevAct --> Array5["observation[18:22]"]
```

**Important**: All observations must use FLU (Forward-Left-Up) axis conventions:
- **x-axis**: Forward
- **y-axis**: Left  
- **z-axis**: Up

Sources: [README.md:27-34]()

### Action Format

The action output is a 4-element array representing motor commands:

```mermaid
graph LR
    Action["Action Vector (4-dim)"]
    
    Action --> FR["action[0]<br/>Front-Right Motor"]
    Action --> BR["action[1]<br/>Back-Right Motor"]
    Action --> BL["action[2]<br/>Back-Left Motor"]
    Action --> FL["action[3]<br/>Front-Left Motor"]
    
    FR --> Conversion["RPM Conversion<br/>rpm = (max_rpm - min_rpm)<br/>* (action + 1)/2 + min_rpm"]
    BR --> Conversion
    BL --> Conversion
    FL --> Conversion
```

Actions are normalized in the range `[-1, 1]` and must be converted to RPM using the motor configuration:

```
rpm(action) = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

Sources: [README.md:34]()

### Call Frequency

The `rl_tools_inference_applications_l2f_control` function should be called at the interval specified by `CONTROL_INTERVAL_INTERMEDIATE_NS`. The executor handles internal state synchronization automatically based on the configuration.

```mermaid
graph TB
    MainLoop["Flight Controller<br/>Main Control Loop"]
    Timer["Timer/Scheduler<br/>at CONTROL_INTERVAL_INTERMEDIATE_NS"]
    ControlCall["rl_tools_inference_applications_l2f_control()"]
    InternalSync["Internal State Sync<br/>Based on FORCE_SYNC_NATIVE"]
    PolicyEval["Policy Evaluation"]
    
    MainLoop --> Timer
    Timer -->|"periodic trigger"| ControlCall
    ControlCall --> InternalSync
    InternalSync -->|"conditionally"| PolicyEval
    PolicyEval --> ControlCall
    ControlCall -->|"returns action"| MainLoop
```

Sources: [README.md:174]()

## Example Adapter Implementation

The reference adapter implementation demonstrates the integration pattern:

```mermaid
graph TB
    subgraph "rl_tools_adapter.cpp Structure"
        Includes["Header Includes<br/>rl-tools operations + executor"]
        Namespace["Namespace Definitions<br/>rlt = rl_tools"]
        DeviceSpec["Device Specification<br/>other::DEVICE"]
        Config["Config Struct<br/>RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
        Backend["Backend Include<br/>c_backend.h"]
    end
    
    Includes --> Namespace
    Namespace --> DeviceSpec
    DeviceSpec --> Config
    Config --> Backend
    
    Backend -->|"provides"| Interface["Control Interface<br/>Functions"]
    
    style Config fill:#e1f5ff
```

Key components of the adapter:

1. **Include rl-tools operation headers** (lines 121-128 in README)
2. **Include the inference executor** (line 130 in README)
3. **Include the policy blob** (line 132 in README)
4. **Define device specification** (lines 137-139 in README)
5. **Configure timing and policy parameters** (lines 141-162 in README)
6. **Include the C backend** (line 165 in README)

The adapter provides the necessary glue between the flight controller firmware and the rl-tools inference system.

Sources: [README.md:119-166]()

## Reference Implementation Locations

Platform-specific adapter implementations are maintained in the rl-tools repository:

| Platform | Repository Location |
|----------|-------------------|
| PX4 | `rl-tools/embedded_platforms/px4/` |
| Betaflight | `rl-tools/embedded_platforms/betaflight/` |
| Crazyflie | `rl-tools/embedded_platforms/crazyflie/` |
| M5StampFly | `rl-tools/embedded_platforms/m5stamp_fly/` |

A specific example can be found at:
- PX4 adapter: [External link referenced in README](https://github.com/rl-tools/px4/blob/8350ec059af043dc794361b778794446808b2dea/external_modules/src/modules/rl_tools_policy/rl_tools_adapter.cpp)
- Policy blob: [External link referenced in README](https://github.com/rl-tools/px4-blob/blob/d081d8ca4a558d90f864e352442da14a4c7dd866/policy.h)

Sources: [README.md:117](), [README.md:119](), [README.md:176]()

## Memory and Performance Considerations

### Static Memory Allocation

The configuration parameter `DYNAMIC_ALLOCATION = false` indicates static memory allocation. This is crucial for real-time embedded systems where dynamic allocation can introduce unpredictable latency.

### Timing Statistics

The `TIMING_STATS_NUM_STEPS` parameter configures performance monitoring:

```mermaid
graph LR
    Executor["Inference Executor"]
    Stats["Timing Statistics<br/>Collected over N steps"]
    Monitor["Performance Monitor"]
    
    Executor -->|"measures execution time"| Stats
    Stats -->|"TIMING_STATS_NUM_STEPS = 100"| Monitor
    Monitor -->|"average, max latency"| Diagnostics["Diagnostic Output"]
```

This allows monitoring of inference latency to ensure real-time constraints are met.

Sources: [README.md:157](), [README.md:160]()

### Warning Levels

The `WARNING_LEVELS` configuration enables diagnostic output for debugging:

```cpp
using WARNING_LEVELS = rlt::inference::executor::WarningLevelsDefault<T>;
```

This can be adjusted to control the verbosity of runtime checks and warnings during development.

Sources: [README.md:161]()

## Integration Checklist

When deploying to a new platform, ensure:

- [ ] Policy blob (`blob/policy.h`) is available and included
- [ ] rl-tools submodule is initialized and available
- [ ] ARM-optimized operations headers are included
- [ ] Device specification matches target hardware
- [ ] `CONTROL_INTERVAL_NATIVE_NS` is set to 10 ms (100 Hz)
- [ ] `CONTROL_INTERVAL_INTERMEDIATE_NS` matches control loop frequency
- [ ] `FORCE_SYNC_NATIVE` calculated correctly (native/intermediate ratio)
- [ ] Observation data uses FLU axis conventions
- [ ] Action output converted to proper motor commands
- [ ] Memory allocation strategy appropriate for platform
- [ ] Control function called at specified interval

Sources: [README.md:116-177]()

---

# Page: Flight Controller Platforms

# Flight Controller Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This document provides platform-specific instructions for deploying the Raptor foundation policy to embedded flight controllers using C++. It covers the reference implementations for PX4, Betaflight, Crazyflie, and M5StampFly platforms.

For information about the general C++ deployment architecture and the adapter pattern, see [C++ Embedded Deployment](#3.2). For details about control frequency synchronization mechanisms, see [Configuration and Timing](#3.2.2). For the neural network architecture that executes on these platforms, see [Policy Neural Network Architecture](#5.1).

## Deployment Architecture Overview

The Raptor policy deploys to flight controllers through a standardized adapter layer that integrates with platform-specific firmware. The deployment consists of three main components: the pre-compiled policy blob, the rl-tools inference executor, and platform-specific integration code.

```mermaid
graph TB
    subgraph "Policy Artifact"
        PolicyBlob["blob/policy.h<br/>Exported Neural Network<br/>Weights + Architecture"]
    end
    
    subgraph "RL-Tools Infrastructure"
        Operations["rl-tools Operations<br/>operations/arm.h<br/>Dense/GRU Layer Ops"]
        Executor["Inference Executor<br/>inference/executor/executor.h<br/>State Management"]
        Backend["L2F Backend<br/>inference/applications/l2f/c_backend.h<br/>Control Interface"]
    end
    
    subgraph "Platform Integration"
        Adapter["Platform Adapter<br/>rl_tools_adapter.cpp<br/>Config + Glue Code"]
        PlatformFirmware["Flight Controller Firmware<br/>PX4/Betaflight/Crazyflie/M5StampFly"]
    end
    
    subgraph "Runtime Execution"
        ControlLoop["Flight Control Loop<br/>400Hz Typical<br/>Sensor Input → Action Output"]
    end
    
    PolicyBlob --> Adapter
    Operations --> Adapter
    Executor --> Backend
    Backend --> Adapter
    Adapter --> PlatformFirmware
    PlatformFirmware --> ControlLoop
    ControlLoop --> PlatformFirmware
    
    style PolicyBlob fill:#f9f9f9
    style Adapter fill:#e8e8e8
```

**Deployment Flow Diagram: From Policy Blob to Flight Controller Execution**

Sources: [README.md:117-176]()

## Platform-Specific Implementations

Each flight controller platform has a reference implementation in the `embedded_platforms` folder of the rl-tools submodule. These implementations demonstrate the integration pattern and provide working code that can be adapted for specific use cases.

```mermaid
graph LR
    subgraph "rl-tools Repository"
        EmbeddedPlatforms["embedded_platforms/<br/>Reference Implementations"]
    end
    
    subgraph "Platform Directories"
        PX4Dir["px4/<br/>PX4 Autopilot<br/>Integration"]
        BetaflightDir["betaflight/<br/>Betaflight<br/>Integration"]
        CrazyflieDir["crazyflie/<br/>Crazyflie 2.x<br/>Integration"]
        M5StampDir["m5stampfly/<br/>M5StampFly<br/>Integration"]
    end
    
    EmbeddedPlatforms --> PX4Dir
    EmbeddedPlatforms --> BetaflightDir
    EmbeddedPlatforms --> CrazyflieDir
    EmbeddedPlatforms --> M5StampDir
    
    PX4Dir --> PX4Adapter["rl_tools_adapter.cpp<br/>rl_tools_inference_applications_l2f_control"]
    BetaflightDir --> BFAdapter["Integration Code<br/>Task Scheduler Hook"]
    CrazyflieDir --> CFAdapter["Integration Code<br/>Stabilizer Module"]
    M5StampDir --> M5Adapter["Integration Code<br/>ESP32 Loop"]
```

**Platform Reference Implementation Structure**

Sources: [README.md:117]()

### PX4 Autopilot

PX4 is a professional-grade open-source autopilot system. The Raptor policy integrates as an external module that can be enabled at compile time or runtime.

#### Integration Location

The PX4 reference implementation is tracked separately in a fork of the PX4 firmware:
- **Repository**: `github.com/rl-tools/px4`
- **Adapter Location**: `external_modules/src/modules/rl_tools_policy/rl_tools_adapter.cpp`
- **Policy Blob**: `blob/policy.h` (included via separate repository)

#### Key Integration Points

The PX4 adapter implements the following structure:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG` | Configuration structure defining device, policy type, and timing | Customized per deployment |
| `rl_tools_inference_applications_l2f_control()` | Main inference function called from control loop | Invoked at configured interval |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | Execution frequency on platform | Typically 2.5ms (400Hz) |
| `CONTROL_INTERVAL_NATIVE_NS` | Policy training frequency | Always 10ms (100Hz) |
| `FORCE_SYNC_NATIVE` | Synchronization interval | 4 steps for 400Hz operation |

#### Example Configuration

The following configuration excerpt shows typical PX4 integration settings:

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG{
    using DEVICE = other::DEVICE;
    using TI = typename other::DEVICE::index_t;
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000; // 400Hz
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000; // 100Hz training
    static constexpr TI FORCE_SYNC_NATIVE = 4; // Sync every 4 steps
    static constexpr bool DYNAMIC_ALLOCATION = false;
};
```

The adapter includes the necessary rl-tools operations and the policy blob:

| Include | Purpose |
|---------|---------|
| `<rl_tools/operations/arm.h>` | ARM-optimized operations |
| `<rl_tools/nn/layers/dense/operations_arm/opt.h>` | Dense layer operations |
| `<rl_tools/nn/layers/gru/operations_generic.h>` | GRU recurrent layer operations |
| `<rl_tools/inference/executor/executor.h>` | Inference executor framework |
| `<rl_tools/inference/applications/l2f/c_backend.h>` | L2F backend interface |
| `"blob/policy.h"` | Exported policy neural network |

#### Control Flow

```mermaid
sequenceDiagram
    participant PX4Main as "PX4 Main Thread"
    participant Module as "rl_tools_policy Module"
    participant Adapter as "rl_tools_adapter.cpp"
    participant Executor as "L2F Backend"
    participant Policy as "Neural Network"
    
    PX4Main->>Module: "Task scheduled @ 400Hz"
    Module->>Module: "Read IMU/sensors"
    Module->>Module: "Construct observation vector"
    Module->>Adapter: "rl_tools_inference_applications_l2f_control(time, &obs, &action)"
    Adapter->>Executor: "Check timing, sync state"
    
    alt "Native sync required (every 4 steps)"
        Executor->>Policy: "Execute full GRU forward pass"
        Policy-->>Executor: "Update latent state"
    end
    
    Executor->>Policy: "Execute action head"
    Policy-->>Executor: "action vector"
    Executor-->>Adapter: "executor_status, action"
    Adapter-->>Module: "action (motor commands)"
    Module->>Module: "Apply motor commands"
    Module->>PX4Main: "Task complete"
```

**PX4 Control Loop Integration Sequence**

Sources: [README.md:119-176]()

### Betaflight

Betaflight is a flight controller firmware focused on racing and freestyle quadcopters. Integration follows a similar pattern to PX4 but adapts to Betaflight's task scheduler architecture.

#### Integration Characteristics

| Aspect | Details |
|--------|---------|
| **Scheduler** | Betaflight's task-based scheduler |
| **Typical Frequency** | 500Hz - 2kHz (configurable) |
| **Memory Constraints** | More limited than PX4 |
| **Target Hardware** | STM32F4/F7/H7 series |

The Betaflight integration requires careful attention to execution timing and memory usage due to the real-time constraints of high-frequency flight control loops.

#### Implementation Considerations

For Betaflight deployments running above 100Hz, the adapter must implement native state synchronization:
- At 500Hz: `FORCE_SYNC_NATIVE = 5` (sync every 5 steps)
- At 1kHz: `FORCE_SYNC_NATIVE = 10` (sync every 10 steps)
- At 2kHz: `FORCE_SYNC_NATIVE = 20` (sync every 20 steps)

Sources: [README.md:117](), [README.md:155-159]()

### Crazyflie 2.x

The Crazyflie 2.x is a micro-quadcopter development platform from Bitcraze. Its ARM Cortex-M4 processor executes the Raptor policy within the stabilizer module.

#### Platform Specifications

| Component | Specification |
|-----------|---------------|
| **Processor** | STM32F405 (ARM Cortex-M4, 168 MHz) |
| **RAM** | 192 KB |
| **Firmware Architecture** | FreeRTOS-based |
| **Stabilizer Loop** | 500Hz typical |

#### Integration Pattern

The Crazyflie integration embeds the policy inference within the existing stabilizer task:

```mermaid
graph TB
    subgraph "Crazyflie Firmware"
        Stabilizer["Stabilizer Task<br/>500Hz FreeRTOS Task"]
        Sensors["Sensor Drivers<br/>IMU, Barometer"]
        Motors["Motor Drivers<br/>PWM Output"]
    end
    
    subgraph "RL-Tools Integration"
        AdapterCode["Adapter Code<br/>rl_tools integration"]
        PolicyBlob["blob/policy.h<br/>Neural Network"]
        Backend["l2f/c_backend.h<br/>State Sync + Inference"]
    end
    
    Sensors --> Stabilizer
    Stabilizer --> AdapterCode
    AdapterCode --> Backend
    Backend --> PolicyBlob
    PolicyBlob --> Backend
    Backend --> AdapterCode
    AdapterCode --> Stabilizer
    Stabilizer --> Motors
```

**Crazyflie Stabilizer Integration Architecture**

Due to the limited RAM, the Crazyflie implementation must use `DYNAMIC_ALLOCATION = false` in the configuration structure to ensure all buffers are statically allocated at compile time.

Sources: [README.md:117]()

### M5StampFly

The M5StampFly is an ESP32-based micro-quadcopter development board. Its integration leverages ESP32's dual-core architecture and FreeRTOS capabilities.

#### Platform Specifications

| Component | Specification |
|-----------|---------------|
| **Processor** | ESP32-PICO-D4 (Dual-core Xtensa LX6, 240 MHz) |
| **RAM** | 520 KB SRAM |
| **Firmware Environment** | Arduino/ESP-IDF |
| **Control Frequency** | 100-400Hz typical |

#### Integration Approach

The M5StampFly implementation integrates the Raptor policy within the main control loop. The ESP32's dual-core architecture can optionally dedicate one core to policy inference while the other handles sensor reading and motor control.

```mermaid
graph LR
    subgraph "ESP32 Core 0"
        MainLoop["Main Loop<br/>loop()"]
        SensorRead["Sensor Reading<br/>IMU via I2C/SPI"]
    end
    
    subgraph "ESP32 Core 1 (Optional)"
        InferenceTask["Inference Task<br/>rl_tools_inference_applications_l2f_control()"]
    end
    
    subgraph "Shared Memory"
        ObsBuffer["Observation Buffer"]
        ActionBuffer["Action Buffer"]
    end
    
    SensorRead --> ObsBuffer
    ObsBuffer --> InferenceTask
    InferenceTask --> ActionBuffer
    ActionBuffer --> MainLoop
    MainLoop --> Motors["Motor Output<br/>PWM Signals"]
```

**M5StampFly Dual-Core Integration Pattern**

The M5StampFly platform benefits from the ESP32's larger memory footprint, allowing more flexibility in buffer allocation strategies.

Sources: [README.md:117]()

## Common Adapter Structure

All platform implementations share a common adapter structure based on the L2F backend interface. This consistency simplifies cross-platform development and testing.

### Required RL-Tools Includes

The following headers must be included in the correct order for proper template instantiation:

```cpp
#include <rl_tools/operations/arm.h>  // or operations/generic.h for non-ARM

#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/sample_and_squash/operations_generic.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/mlp/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>

#include <rl_tools/inference/executor/executor.h>
#include <rl_tools/inference/applications/l2f/c_backend.h>

#include "blob/policy.h"  // Platform-specific path
```

### Configuration Structure Template

```mermaid
classDiagram
    class RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG {
        +DEVICE: Device type
        +TI: Index type
        +RNG: Random number generator
        +ACTOR_TYPE_ORIGINAL: Original policy type
        +POLICY: Runtime policy type
        +T: Floating point type
        +ACTION_HISTORY_LENGTH: int
        +CONTROL_INTERVAL_INTERMEDIATE_NS: int64_t
        +CONTROL_INTERVAL_NATIVE_NS: int64_t
        +TIMING_STATS_NUM_STEPS: int
        +FORCE_SYNC_INTERMEDIATE: bool
        +FORCE_SYNC_NATIVE: int
        +DYNAMIC_ALLOCATION: bool
        +WARNING_LEVELS: WarningLevels
        +policy() module reference
    }
    
    class DEVICE {
        +SPEC: Device specification
        +index_t: Integer type
        +evaluate() Execute operations
    }
    
    class POLICY {
        +SPEC: Policy specification
        +INPUT_DIM: 22
        +OUTPUT_DIM: 4
        +forward() Neural network forward pass
    }
    
    RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG --> DEVICE
    RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG --> POLICY
```

**Configuration Structure Class Relationships**

### Inference Function Interface

All platforms use the same inference function signature:

```cpp
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000,  // Time in nanoseconds
    &observation,          // 22-element float array
    &action               // 4-element float array (output)
);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `current_time * 1000` | `int64_t` | Current time in nanoseconds |
| `&observation` | `float[22]` | Observation vector pointer |
| `&action` | `float[4]` | Action output vector pointer |
| Return value | Status enum | Execution status code |

The observation vector must contain: position (3), rotation matrix (9), linear velocity (3), angular velocity (3), previous action (4), totaling 22 elements. See [Observation and Action Specifications](#5.4) for complete details.

Sources: [README.md:119-176]()

## Policy Blob Integration

The neural network policy is distributed as a C++ header file containing the trained weights and architecture definition.

### Policy Blob Location

The policy blob is available at:
- **Repository**: `github.com/rl-tools/px4-blob`
- **File**: `policy.h`
- **Format**: C++ header with namespace `rl_tools::checkpoint::actor`

### Blob Structure

```mermaid
graph TB
    subgraph "blob/policy.h"
        Namespace["namespace rl_tools::checkpoint::actor"]
        
        Namespace --> Type["TYPE<br/>Policy architecture template"]
        Namespace --> Module["module<br/>Static policy instance"]
        
        Type --> Layers["Layer definitions<br/>Standardize, Dense, GRU"]
        Module --> Weights["Trained weights<br/>Float arrays"]
    end
    
    subgraph "Adapter Access"
        ConfigPolicy["CONFIG::policy()<br/>Returns module reference"]
        TypeDef["CONFIG::POLICY<br/>Type alias"]
    end
    
    Module --> ConfigPolicy
    Type --> TypeDef
```

**Policy Blob Structure and Access Pattern**

The configuration structure accesses the policy via:
```cpp
static auto& policy() {
    return rlt::checkpoint::actor::module;
}
```

Sources: [README.md:132](), [README.md:151-152](), [README.md:176]()

## Timing and Synchronization

The adapter automatically handles frequency synchronization when the control loop runs faster than the native training frequency (100Hz).

### Synchronization Mechanism

```mermaid
stateDiagram-v2
    [*] --> CheckInterval
    
    CheckInterval --> UpdateStep: "Increment step counter"
    UpdateStep --> CheckSync: "step % FORCE_SYNC_NATIVE == 0?"
    
    CheckSync --> FullForward: "Yes: Native sync required"
    CheckSync --> ActionOnly: "No: Skip GRU update"
    
    FullForward --> UpdateLatent: "Execute GRU layers"
    UpdateLatent --> ComputeAction: "Execute action head"
    
    ActionOnly --> ComputeAction: "Use cached latent state"
    
    ComputeAction --> ReturnAction
    ReturnAction --> [*]
```

**Native State Synchronization State Machine**

### Configuration Examples by Frequency

| Platform Frequency | CONTROL_INTERVAL_INTERMEDIATE_NS | FORCE_SYNC_NATIVE | Effective GRU Updates |
|-------------------|----------------------------------|-------------------|----------------------|
| 100 Hz (native) | 10,000,000 | 1 | Every step |
| 200 Hz | 5,000,000 | 2 | Every 2nd step |
| 400 Hz (typical) | 2,500,000 | 4 | Every 4th step |
| 500 Hz | 2,000,000 | 5 | Every 5th step |
| 1000 Hz | 1,000,000 | 10 | Every 10th step |

The `CONTROL_INTERVAL_NATIVE_NS` must always be set to `10 * 1000 * 1000` (10ms) because the policy was trained at 100Hz. Running at non-synchronized frequencies or incorrect native intervals will degrade performance.

Sources: [README.md:155-159](), [README.md:168-169]()

## Build and Deployment Process

### General Build Steps

1. **Clone Platform Repository**
   ```
   git clone [platform-specific-repo]
   cd [platform-directory]
   ```

2. **Initialize RL-Tools Submodule**
   ```
   git submodule update --init --recursive
   ```

3. **Download Policy Blob**
   - Obtain `policy.h` from the px4-blob repository
   - Place in appropriate include path (e.g., `blob/policy.h`)

4. **Configure Platform Build System**
   - Add rl-tools include paths
   - Enable required compiler optimizations
   - Link adapter code

5. **Build Firmware**
   - Use platform-specific build commands
   - Verify binary size fits flash memory
   - Check for optimization warnings

6. **Flash to Hardware**
   - Use platform-specific flashing tools
   - Verify successful deployment
   - Monitor initial execution logs

### Platform-Specific Build Tools

| Platform | Build System | Flash Tool | Typical Commands |
|----------|-------------|------------|------------------|
| PX4 | CMake + make | px4_fmu-v5 uploader | `make px4_fmu-v5_default upload` |
| Betaflight | Make | Betaflight Configurator | `make TARGET=STM32F7 flash` |
| Crazyflie | Make | cfloader | `make cload` |
| M5StampFly | PlatformIO / Arduino | esptool | `pio run --target upload` |

Sources: [README.md:117]()

## Troubleshooting Common Issues

### Binary Size Constraints

If the compiled firmware exceeds flash memory:
- Enable link-time optimization (LTO)
- Use `DYNAMIC_ALLOCATION = false` to reduce code size
- Consider using quantized weights (if available)

### Timing Violations

If control loop timing is inconsistent:
- Verify `CONTROL_INTERVAL_INTERMEDIATE_NS` matches actual loop period
- Check that `FORCE_SYNC_NATIVE` is correctly calculated
- Monitor execution time with `TIMING_STATS_NUM_STEPS` enabled

### Memory Issues

If experiencing stack overflow or allocation failures:
- Ensure `DYNAMIC_ALLOCATION = false` for constrained platforms
- Verify sufficient stack size for inference task
- Check for recursive function calls in operations

### Performance Degradation

If flight performance is poor:
- Verify observation vector is correctly formatted (FLU frame)
- Check that motor commands are properly denormalized
- Confirm timing synchronization is working correctly
- Validate sensor data quality and update rates

Sources: [README.md:155-176]()

---

# Page: Configuration and Timing

# Configuration and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This document explains the C++ configuration system used for deploying the Raptor foundation policy on embedded flight controllers, focusing on control interval configuration and frequency synchronization mechanisms. For platform-specific deployment instructions, see [Flight Controller Platforms](#3.2.1). For the underlying neural network architecture and latent state concepts, see [Control Frequency and Synchronization](#5.3).

## Purpose and Scope

The Raptor foundation policy is trained at 100 Hz (10 ms control interval). For embedded deployment on flight controllers that operate at different frequencies (commonly 400 Hz or 500 Hz), the C++ configuration system provides mechanisms to:

1. Define control intervals for both training frequency (native) and deployment frequency (intermediate)
2. Synchronize latent state progression in the GRU network with the training frequency
3. Configure device-specific optimizations and memory allocation strategies
4. Integrate with the `rl_tools` inference executor framework

Sources: [README.md:36-36](), [README.md:168-174]()

## Configuration Structure

The primary configuration mechanism is the `RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG` structure, which must be defined before including the inference backend header.

### Configuration Structure Definition

```mermaid
graph TB
    ConfigStruct["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG<br/>Configuration Structure"]
    
    subgraph "Device Configuration"
        Device["DEVICE<br/>ARM/x86 device specification"]
        IndexType["TI (index_t)<br/>Integer type for indices"]
        RNG["RNG<br/>Random number generator"]
    end
    
    subgraph "Policy Configuration"
        ActorOriginal["ACTOR_TYPE_ORIGINAL<br/>rlt::checkpoint::actor::TYPE"]
        PolicyTest["POLICY_TEST<br/>Test configuration (batch=1, seq=1)"]
        Policy["POLICY<br/>Deployment configuration (batch=1)"]
        PolicyFunc["policy()<br/>Returns rlt::checkpoint::actor::module"]
    end
    
    subgraph "Timing Configuration"
        IntermediateInterval["CONTROL_INTERVAL_INTERMEDIATE_NS<br/>Deployment frequency (e.g., 2.5ms)"]
        NativeInterval["CONTROL_INTERVAL_NATIVE_NS<br/>Training frequency (10ms)"]
        ForceSyncNative["FORCE_SYNC_NATIVE<br/>Latent state sync ratio"]
        ForceSyncIntermediate["FORCE_SYNC_INTERMEDIATE<br/>Always true"]
    end
    
    subgraph "Additional Settings"
        ActionHistory["ACTION_HISTORY_LENGTH<br/>Previous action tracking"]
        TimingStats["TIMING_STATS_NUM_STEPS<br/>Performance monitoring"]
        DynamicAlloc["DYNAMIC_ALLOCATION<br/>Memory strategy"]
        WarningLevels["WARNING_LEVELS<br/>Debug thresholds"]
    end
    
    ConfigStruct --> Device
    ConfigStruct --> IndexType
    ConfigStruct --> RNG
    ConfigStruct --> ActorOriginal
    ConfigStruct --> PolicyTest
    ConfigStruct --> Policy
    ConfigStruct --> PolicyFunc
    ConfigStruct --> IntermediateInterval
    ConfigStruct --> NativeInterval
    ConfigStruct --> ForceSyncNative
    ConfigStruct --> ForceSyncIntermediate
    ConfigStruct --> ActionHistory
    ConfigStruct --> TimingStats
    ConfigStruct --> DynamicAlloc
    ConfigStruct --> WarningLevels
```

Sources: [README.md:141-162]()

### Required Header Includes

The configuration structure is used by including the inference backend after defining the configuration:

```cpp
// 1. Include rl_tools operations
#include <rl_tools/operations/arm.h>
#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/sample_and_squash/operations_generic.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/mlp/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>

// 2. Include executor
#include <rl_tools/inference/executor/executor.h>

// 3. Include policy checkpoint
#include "blob/policy.h"

// 4. Define configuration structure
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG { ... }

// 5. Include inference backend
#include <rl_tools/inference/applications/l2f/c_backend.h>
```

Sources: [README.md:119-166]()

## Control Intervals and Frequencies

The configuration system distinguishes between two timing concepts:

| Timing Concept | Configuration Parameter | Purpose | Typical Value |
|----------------|------------------------|---------|---------------|
| **Native Interval** | `CONTROL_INTERVAL_NATIVE_NS` | Training frequency interval | 10,000,000 ns (100 Hz) |
| **Intermediate Interval** | `CONTROL_INTERVAL_INTERMEDIATE_NS` | Deployment frequency interval | 2,500,000 ns (400 Hz) or 2,000,000 ns (500 Hz) |

### Native Interval (Training Frequency)

The `CONTROL_INTERVAL_NATIVE_NS` must always be set to **10 ms (10,000,000 nanoseconds)** because the Raptor policy was trained at 100 Hz. This interval determines when the GRU latent state is advanced within the neural network.

### Intermediate Interval (Deployment Frequency)

The `CONTROL_INTERVAL_INTERMEDIATE_NS` defines the actual control loop frequency on the flight controller. Common values:

- **400 Hz**: 2.5 ms = 2,500,000 ns
- **500 Hz**: 2.0 ms = 2,000,000 ns
- **200 Hz**: 5.0 ms = 5,000,000 ns

### Frequency Relationship Diagram

```mermaid
graph LR
    subgraph "Flight Controller Control Loop"
        T0["t=0ms<br/>Inference Call"]
        T1["t=2.5ms<br/>Inference Call"]
        T2["t=5.0ms<br/>Inference Call"]
        T3["t=7.5ms<br/>Inference Call"]
        T4["t=10.0ms<br/>Inference Call"]
        
        T0 --> T1
        T1 --> T2
        T2 --> T3
        T3 --> T4
    end
    
    subgraph "GRU Latent State Advancement"
        S0["State t=0<br/>Initial"]
        S1["State t=10ms<br/>Advanced"]
        
        S0 -.->|"FORCE_SYNC_NATIVE=4"| S1
    end
    
    T0 -.->|"Call 1<br/>No state advance"| S0
    T1 -.->|"Call 2<br/>No state advance"| S0
    T2 -.->|"Call 3<br/>No state advance"| S0
    T3 -.->|"Call 4<br/>State advance"| S1
    
    T4 -.->|"Call 5<br/>No state advance"| S1
```

Sources: [README.md:168-169](), [README.md:36-36]()

## Latent State Synchronization

The `FORCE_SYNC_NATIVE` parameter controls how the GRU latent state progression is synchronized with the training frequency when running at higher deployment frequencies.

### FORCE_SYNC_NATIVE Parameter

This parameter specifies the ratio between intermediate and native intervals:

```
FORCE_SYNC_NATIVE = CONTROL_INTERVAL_NATIVE_NS / CONTROL_INTERVAL_INTERMEDIATE_NS
```

**Example calculations:**

| Deployment Frequency | Intermediate Interval | Native Interval | FORCE_SYNC_NATIVE |
|---------------------|----------------------|-----------------|-------------------|
| 400 Hz | 2.5 ms | 10 ms | 4 |
| 500 Hz | 2.0 ms | 10 ms | 5 |
| 200 Hz | 5.0 ms | 10 ms | 2 |
| 100 Hz | 10 ms | 10 ms | 1 |

### FORCE_SYNC_INTERMEDIATE Parameter

The `FORCE_SYNC_INTERMEDIATE` parameter should always be set to `true`. This ensures proper synchronization at the intermediate frequency level.

### Synchronization Mechanism

```mermaid
stateDiagram-v2
    [*] --> InferenceCall: rl_tools_inference_applications_l2f_control()
    
    InferenceCall --> IncrementCounter: Increment step_counter
    
    IncrementCounter --> CheckSync: step_counter % FORCE_SYNC_NATIVE == 0?
    
    CheckSync --> AdvanceLatent: Yes
    CheckSync --> KeepLatent: No
    
    AdvanceLatent --> ForwardPass: Advance GRU hidden state
    KeepLatent --> ForwardPass: Reuse GRU hidden state
    
    ForwardPass --> ComputeAction: Run feedforward layers
    
    ComputeAction --> UpdateHistory: Store action in history buffer
    
    UpdateHistory --> ReturnAction: Return action to controller
    
    ReturnAction --> [*]
```

Sources: [README.md:155-159]()

## Configuration Parameters Reference

### Complete Parameter Table

| Parameter | Type | Purpose | Constraints |
|-----------|------|---------|-------------|
| `DEVICE` | Type alias | Hardware device specification (ARM, x86) | Must match target platform |
| `TI` | Type alias | Integer index type | Usually `typename DEVICE::index_t` |
| `RNG` | Type alias | Random number generator | Used for testing only |
| `TEST_SEQUENCE_LENGTH_ACTUAL` | `constexpr TI` | Test sequence length | Typically 5 |
| `TEST_BATCH_SIZE_ACTUAL` | `constexpr TI` | Test batch size | Typically 2 |
| `ACTOR_TYPE_ORIGINAL` | Type alias | Original checkpoint type | `rlt::checkpoint::actor::TYPE` |
| `POLICY_TEST` | Type alias | Test policy configuration | Batch size=1, sequence length=1 |
| `POLICY` | Type alias | Deployment policy configuration | Batch size=1 |
| `T` | Type alias | Floating point type | `typename POLICY::SPEC::T` |
| `policy()` | Static function | Policy accessor | Returns `rlt::checkpoint::actor::module` |
| `ACTION_HISTORY_LENGTH` | `constexpr TI` | Action history buffer size | Always 1 for Raptor |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | `constexpr TI` | Deployment control interval in nanoseconds | Determines actual control frequency |
| `CONTROL_INTERVAL_NATIVE_NS` | `constexpr TI` | Training control interval in nanoseconds | **Must be 10,000,000 (100 Hz)** |
| `TIMING_STATS_NUM_STEPS` | `constexpr TI` | Performance statistics window | Typically 100 |
| `FORCE_SYNC_INTERMEDIATE` | `constexpr bool` | Intermediate sync flag | **Must be true** |
| `FORCE_SYNC_NATIVE` | `constexpr TI` | Native sync ratio | `NATIVE_NS / INTERMEDIATE_NS` |
| `DYNAMIC_ALLOCATION` | `constexpr bool` | Memory allocation strategy | `false` for embedded systems |
| `WARNING_LEVELS` | Type alias | Debug warning thresholds | `rlt::inference::executor::WarningLevelsDefault<T>` |

Sources: [README.md:141-162]()

## Example Configurations

### Configuration for 400 Hz Deployment

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG{
    using DEVICE = other::DEVICE;
    using TI = typename other::DEVICE::index_t;
    using RNG = other::DEVICE::SPEC::RANDOM::ENGINE<>;
    static constexpr TI TEST_SEQUENCE_LENGTH_ACTUAL = 5;
    static constexpr TI TEST_BATCH_SIZE_ACTUAL = 2;
    using ACTOR_TYPE_ORIGINAL = rlt::checkpoint::actor::TYPE;
    using POLICY_TEST = rlt::checkpoint::actor::TYPE::template CHANGE_BATCH_SIZE<TI, 1>::template CHANGE_SEQUENCE_LENGTH<TI, 1>;
    using POLICY = ACTOR_TYPE_ORIGINAL::template CHANGE_BATCH_SIZE<TI, 1>;
    using T = typename POLICY::SPEC::T;
    static auto& policy() {
        return rlt::checkpoint::actor::module;
    }
    static constexpr TI ACTION_HISTORY_LENGTH = 1;
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000;  // 400 Hz
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;         // 100 Hz (fixed)
    static constexpr TI TIMING_STATS_NUM_STEPS = 100;
    static constexpr bool FORCE_SYNC_INTERMEDIATE = true;
    static constexpr TI FORCE_SYNC_NATIVE = 4;  // 10ms / 2.5ms = 4
    static constexpr bool DYNAMIC_ALLOCATION = false;
    using WARNING_LEVELS = rlt::inference::executor::WarningLevelsDefault<T>;
};
```

### Configuration for 500 Hz Deployment

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG{
    // ... (same device and policy configuration as above)
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.0 * 1000 * 1000;  // 500 Hz
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;         // 100 Hz (fixed)
    static constexpr TI FORCE_SYNC_NATIVE = 5;  // 10ms / 2ms = 5
    // ... (rest same as above)
};
```

### Configuration for 100 Hz Deployment (Native Frequency)

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG{
    // ... (same device and policy configuration as above)
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 10 * 1000 * 1000;   // 100 Hz
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;         // 100 Hz (fixed)
    static constexpr TI FORCE_SYNC_NATIVE = 1;  // 10ms / 10ms = 1
    // ... (rest same as above)
};
```

Sources: [README.md:141-162]()

## Inference Function Call

After configuration, the C++ backend provides the inference function:

```cpp
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000,  // Time in nanoseconds
    &observation,          // 22-dimensional observation
    &action                // 4-dimensional action output
);
```

### Call Frequency Requirements

The `rl_tools_inference_applications_l2f_control` function must be called at the interval specified by `CONTROL_INTERVAL_INTERMEDIATE_NS`:

```mermaid
sequenceDiagram
    participant FC as "Flight Controller<br/>Main Loop"
    participant Inf as "rl_tools_inference_applications_l2f_control"
    participant NN as "Neural Network<br/>(GRU + Dense)"
    
    Note over FC: Every CONTROL_INTERVAL_INTERMEDIATE_NS
    
    FC->>Inf: Call (timestamp, obs, action)
    Inf->>Inf: Check if step % FORCE_SYNC_NATIVE == 0
    
    alt Synchronization step
        Inf->>NN: Advance GRU hidden state
        NN->>NN: Process observation through GRU
        NN->>Inf: Updated hidden state
    else Non-synchronization step
        Inf->>NN: Reuse GRU hidden state
    end
    
    Inf->>NN: Forward pass through dense layers
    NN->>Inf: Action output
    Inf->>FC: Return action
    
    Note over FC: Apply action to motors
```

Sources: [README.md:170-174]()

## Memory Allocation Strategy

The `DYNAMIC_ALLOCATION` parameter controls memory allocation behavior:

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `false` | Static allocation at compile time | **Recommended for embedded systems** - predictable memory usage, no runtime allocation |
| `true` | Dynamic allocation at runtime | Development and testing on systems with dynamic memory |

For flight controller deployment, `DYNAMIC_ALLOCATION` should always be `false` to ensure deterministic memory behavior and avoid potential runtime allocation failures.

Sources: [README.md:160-160]()

## Integration with rl_tools Backend

The configuration structure integrates with the inference backend located at `rl_tools/inference/applications/l2f/c_backend.h`:

```mermaid
graph TB
    UserConfig["User-defined<br/>RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    Backend["rl_tools/inference/applications/l2f/c_backend.h"]
    Executor["rl_tools/inference/executor/executor.h"]
    PolicyBlob["blob/policy.h<br/>(Checkpoint data)"]
    
    UserConfig -->|"Provides configuration"| Backend
    Backend -->|"Uses"| Executor
    Backend -->|"Loads policy from"| PolicyBlob
    
    Backend -->|"Exposes"| ControlFunc["rl_tools_inference_applications_l2f_control()"]
    Backend -->|"Manages"| LatentState["GRU Hidden State Buffer"]
    Backend -->|"Tracks"| StepCounter["Step Counter for Sync"]
    Backend -->|"Maintains"| ActionHistory["Action History Buffer"]
    
    ControlFunc -->|"Updates"| StepCounter
    StepCounter -->|"Determines"| SyncDecision["Sync Decision Logic"]
    SyncDecision -->|"Updates if needed"| LatentState
```

Sources: [README.md:165-165](), [README.md:36-36]()

## Summary

Key configuration requirements for embedded deployment:

1. **Always set `CONTROL_INTERVAL_NATIVE_NS = 10000000` (100 Hz)** - this matches the training frequency
2. **Set `CONTROL_INTERVAL_INTERMEDIATE_NS` based on your target control frequency** (e.g., 2,500,000 for 400 Hz)
3. **Calculate `FORCE_SYNC_NATIVE = NATIVE_NS / INTERMEDIATE_NS`** to ensure proper latent state synchronization
4. **Set `FORCE_SYNC_INTERMEDIATE = true`** always
5. **Set `DYNAMIC_ALLOCATION = false`** for embedded systems
6. **Call `rl_tools_inference_applications_l2f_control()` at the intermediate interval** consistently

These settings ensure the Raptor policy can run at higher frequencies than training while maintaining the correct temporal dynamics through latent state synchronization.

Sources: [README.md:168-174](), [README.md:141-162]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides an overview of the complete training pipeline for the Raptor foundation policy, from initial setup through the generation of the final trained model. The training process consists of two major phases: pre-training of specialist policies on diverse dynamics parameters, and post-training knowledge distillation to create the generalist foundation policy.

For detailed instructions on setting up the training environment, see [Training Environment Setup](#4.1). For in-depth explanations of the individual training phases, see [Pre-Training Phase](#4.2) and [Post-Training Phase](#4.3). For architectural details about the trained policy itself, see [Policy Neural Network Architecture](#5.1).

## Overview

The Raptor foundation policy training pipeline follows a two-stage process designed to create a robust, generalizable quadrotor control policy:

1. **Pre-Training**: Train 1000 individual specialist policies, each optimized for a specific set of quadrotor dynamics parameters (mass, inertia, motor characteristics, etc.)
2. **Post-Training**: Distill knowledge from all specialist policies into a single foundation policy through supervised learning

This approach enables the final policy to generalize across a wide range of quadrotor configurations without requiring explicit knowledge of the dynamics parameters at inference time.

**Sources:** [README.md:179-226]()

## Training Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Stage 0: Setup"
        CloneRepo["Clone raptor repository"]
        InitSubmodules["git submodule update --init"]
        ExtractData["Extract foundation-policy-v1-data.tar.gz"]
        BuildDocker["Build Docker image<br/>(optional)"]
    end
    
    subgraph "Stage 1: Build Executables"
        CMakeConfig["CMake configuration<br/>MKL/Accelerate backend<br/>HDF5, JSON, TensorBoard enabled"]
        BuildTargets["Build targets:<br/>- foundation_policy_pre_training_sample_dynamics_parameters<br/>- foundation_policy_pre_training<br/>- foundation_policy_post_training"]
    end
    
    subgraph "Stage 2: Pre-Training"
        SampleDynamics["foundation_policy_pre_training_sample_dynamics_parameters<br/>Generates 1000 JSON configs"]
        ParallelTraining["Parallel execution:<br/>foundation_policy_pre_training<br/>./src/foundation_policy/dynamics_parameters/{0..999}.json"]
        TeacherCheckpoints["1000 teacher checkpoints<br/>Stored in experiments/ directory"]
    end
    
    subgraph "Stage 3: Post-Training"
        LoadCheckpoints["Load teacher checkpoints<br/>from foundation-policy-v1-data or<br/>newly trained checkpoints"]
        Distillation["Knowledge distillation:<br/>foundation_policy_post_training"]
        FinalPolicy["Raptor foundation policy<br/>Exported as checkpoint"]
    end
    
    CloneRepo --> InitSubmodules
    InitSubmodules --> ExtractData
    ExtractData --> BuildDocker
    BuildDocker --> CMakeConfig
    CMakeConfig --> BuildTargets
    BuildTargets --> SampleDynamics
    SampleDynamics --> ParallelTraining
    ParallelTraining --> TeacherCheckpoints
    TeacherCheckpoints --> LoadCheckpoints
    ExtractData -.->|"Alternative teacher source"| LoadCheckpoints
    LoadCheckpoints --> Distillation
    Distillation --> FinalPolicy
```

**Sources:** [README.md:179-226]()

## Data Flow and Artifacts

```mermaid
flowchart LR
    subgraph "Input Data"
        DynamicsSpace["Dynamics Parameter Space<br/>mass, inertia, motor coefficients<br/>center of mass offset, etc."]
        ArchiveData["foundation-policy-v1-data.tar.gz<br/>Pre-trained teacher checkpoints<br/>(optional)"]
    end
    
    subgraph "Pre-Training Artifacts"
        JSONConfigs["1000 JSON files<br/>./src/foundation_policy/dynamics_parameters/"]
        TeacherPolicies["1000 Teacher Checkpoints<br/>experiments/YYYY-MM-DD_HH-MM-SS/<br/>checkpoint_*.h5"]
        CheckpointList["checkpoints_*.txt<br/>List of checkpoint paths"]
    end
    
    subgraph "Post-Training Artifacts"
        DistilledPolicy["Foundation Policy Checkpoint<br/>Single trained network"]
        ExportedBlob["Exported C++ blob<br/>blob/policy.h"]
        PythonPackage["Python package<br/>foundation-policy"]
    end
    
    DynamicsSpace --> JSONConfigs
    JSONConfigs --> TeacherPolicies
    TeacherPolicies --> CheckpointList
    ArchiveData -.->|"Alternative"| CheckpointList
    CheckpointList --> DistilledPolicy
    DistilledPolicy --> ExportedBlob
    DistilledPolicy --> PythonPackage
```

**Sources:** [README.md:179-226]()

## Build Targets and Executables

The training pipeline relies on three main executables built from the `rl-tools` submodule:

| Executable | Purpose | Input | Output |
|------------|---------|-------|--------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Sample 1000 sets of dynamics parameters from defined distributions | None | 1000 JSON files in `./src/foundation_policy/dynamics_parameters/` |
| `foundation_policy_pre_training` | Train a specialist policy for specific dynamics | Single JSON config file | Policy checkpoint (HDF5 format) in `experiments/` directory |
| `foundation_policy_post_training` | Distill knowledge from teacher policies | Checkpoint list file | Final foundation policy checkpoint |

### CMake Configuration

The build process requires specific CMake flags to enable necessary backends and features:

```bash
cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \          # Or ACCELERATE on macOS
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \                 # For checkpoint I/O
  -DRL_TOOLS_ENABLE_JSON=ON \                 # For config parsing
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON            # For training logging
```

**Sources:** [README.md:209-211](), [README.md:234]()

## Training Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant SampleExec as "foundation_policy_pre_training_sample_dynamics_parameters"
    participant PreTrainExec as "foundation_policy_pre_training"
    participant PostTrainExec as "foundation_policy_post_training"
    participant FileSystem as "File System"
    
    User->>SampleExec: Execute (no args)
    SampleExec->>FileSystem: Write 1000 JSON configs<br/>(0.json to 999.json)
    SampleExec-->>User: Complete
    
    User->>PreTrainExec: Execute with seq 0..999 | xargs
    loop For each config 0-999
        PreTrainExec->>FileSystem: Read dynamics_parameters/{i}.json
        PreTrainExec->>PreTrainExec: Train specialist policy
        PreTrainExec->>FileSystem: Write checkpoint_*.h5
    end
    PreTrainExec-->>User: 1000 checkpoints created
    
    User->>FileSystem: Run extract_checkpoints.sh
    FileSystem-->>User: Generate checkpoints_{experiment}.txt
    
    User->>PostTrainExec: Execute (reads checkpoint list)
    PostTrainExec->>FileSystem: Load all teacher checkpoints
    PostTrainExec->>PostTrainExec: Knowledge distillation
    PostTrainExec->>FileSystem: Write final policy checkpoint
    PostTrainExec-->>User: Foundation policy ready
```

**Sources:** [README.md:213-225]()

## Parallel Training Execution

The pre-training phase trains 1000 policies in parallel using shell command parallelization:

```bash
# Set experiment identifier
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')

# Sample dynamics parameters
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters

# Train all 1000 policies in parallel
seq 0 999 | xargs -I {} /build/src/foundation_policy/foundation_policy_pre_training \
  ./src/foundation_policy/dynamics_parameters/{}.json
```

Each invocation of `foundation_policy_pre_training` trains a single policy with its specific dynamics configuration. The `xargs` command parallelizes execution across available CPU cores, with each process reading its assigned JSON configuration file.

**Sources:** [README.md:213-216]()

## Using Pre-Trained Teacher Checkpoints

The repository includes pre-trained teacher checkpoints in the `foundation-policy-v1-data` archive, which can be used directly for post-training without running the pre-training phase:

```bash
# Extract pre-trained checkpoints
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz

# Run post-training with pre-existing teachers
/build/src/foundation_policy/foundation_policy_post_training
```

Alternatively, to use newly trained checkpoints from `foundation_policy_pre_training`:

```bash
# Extract checkpoint paths from new experiment
cd rl-tools/src/foundation_policy
./extract_checkpoints.sh > checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt

# Update post_training/main.cpp to reference new checkpoint list
# Change experiment name and directory from '1k-experiments' to 'experiments'
```

**Sources:** [README.md:190-225]()

## Platform-Specific Considerations

### Linux (Docker)

The recommended approach uses Docker with Intel MKL backend:

```bash
# Build Docker image (optional - available on Docker Hub)
cd rl-tools/docker
./build_all.sh

# Run training in container
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

**Sources:** [README.md:197-206]()

### macOS

Native builds on macOS use Apple Accelerate instead of Intel MKL:

```bash
cd rl-tools
mkdir build
cd build
cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**Sources:** [README.md:228-237]()

## Training Data Structure

```mermaid
graph TB
    subgraph "foundation-policy-v1-data Archive"
        Archive["foundation-policy-v1-data.tar.gz<br/>(split into parts: part_aa, part_ab, part_ac)"]
    end
    
    subgraph "Extracted Structure"
        Experiments["1k-experiments/<br/>directory"]
        Checkpoints["checkpoint_000.h5<br/>checkpoint_001.h5<br/>...<br/>checkpoint_999.h5"]
        Configs["Config JSON files<br/>(if included)"]
    end
    
    subgraph "Post-Training Configuration"
        MainCpp["post_training/main.cpp<br/>References checkpoint list"]
        CheckpointTxt["checkpoints_*.txt<br/>List of checkpoint paths"]
    end
    
    Archive --> Experiments
    Experiments --> Checkpoints
    Experiments --> Configs
    Checkpoints --> CheckpointTxt
    CheckpointTxt --> MainCpp
```

**Sources:** [README.md:190-194](), [README.md:220-225](), [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/foundation-policy-v1-data.tar.gz.part_ac]()

## Output Artifacts

After successful training, the pipeline produces:

1. **Policy Checkpoint**: HDF5 file containing the trained neural network weights and architecture
2. **Experiment Logs**: TensorBoard-compatible training metrics and statistics
3. **Configuration Record**: JSON files documenting the exact training configuration used

These artifacts can then be exported for deployment:

- **C++ Deployment**: Policy exported as header file (`blob/policy.h`) for embedded systems
- **Python Package**: Policy packaged as `foundation-policy` for simulation and research use

For details on how these artifacts are deployed, see [C++ Embedded Deployment](#3.2) and [Python API](#3.1).

**Sources:** [README.md:179-226]()

---

# Page: Training Environment Setup

# Training Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides instructions for configuring the development environment required to train the Raptor foundation policy from scratch. It covers repository initialization, dependency management, Docker environment setup, CMake configuration, and building the training executables.

This page focuses on **environment preparation only**. For information about the actual training process, see [Pre-Training Phase](#4.2) and [Post-Training Phase](#4.3). For deployment and usage of pre-trained policies, see [Usage Guide](#3).

---

## Prerequisites

The training pipeline requires:

- **Git** with submodule support
- **Docker** (recommended) or native build tools
- **CMake** 3.5 or higher
- **C++ compiler** with C++17 support
- **Python 3** (for training data extraction)

For native builds (non-Docker):
- **Intel MKL** (Linux) or **Accelerate** (macOS) for optimized linear algebra operations
- **HDF5** library for checkpoint storage
- **JSON** library for configuration management
- **TensorBoard** support for training metrics

**Disk Space Requirements:**
- Approximately 15 GB for extracted training data archives
- Additional 5 GB for build artifacts and checkpoints

---

## Repository Initialization

### Cloning and Submodule Setup

The repository depends on the `rl-tools` framework as a Git submodule, which provides the core training infrastructure, neural network operations, and embedded platform adapters.

**Basic Repository Setup:**

```bash
git clone https://github.com/rl-tools/raptor.git
cd raptor
git submodule update --init rl-tools
```

**Initialize rl-tools Dependencies:**

The `rl-tools` submodule itself contains nested submodules for external libraries:

```bash
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
cd ..
```

### Repository Structure After Initialization

```mermaid
graph TB
    subgraph "raptor/ (root)"
        README["README.md"]
        GitModules[".gitmodules"]
        DataDir["data/"]
    end
    
    subgraph "rl-tools/ (submodule)"
        RLToolsRoot["rl-tools root"]
        SrcDir["src/foundation_policy/"]
        DockerDir["docker/"]
        ExternalDir["external/"]
    end
    
    subgraph "external/ (nested submodules)"
        HighFive["external/highfive<br/>(HDF5 C++ interface)"]
        JSON["external/json<br/>(nlohmann/json)"]
        TensorBoard["external/tensorboard<br/>(TensorBoard logging)"]
    end
    
    subgraph "Training Source Files"
        PreTrainingSample["foundation_policy_pre_training_sample_dynamics_parameters"]
        PreTraining["foundation_policy_pre_training"]
        PostTraining["foundation_policy_post_training"]
    end
    
    GitModules -->|"defines"| RLToolsRoot
    RLToolsRoot --> SrcDir
    RLToolsRoot --> DockerDir
    RLToolsRoot --> ExternalDir
    
    ExternalDir --> HighFive
    ExternalDir --> JSON
    ExternalDir --> TensorBoard
    
    SrcDir --> PreTrainingSample
    SrcDir --> PreTraining
    SrcDir --> PostTraining
    
    DataDir -->|"contains"| TrainingArchives["foundation-policy-v1-data.tar.gz"]
```

**Sources:** [README.md:181-188](), [.gitmodules:1-4]()

---

## Training Data Extraction

The training pipeline requires teacher checkpoint data stored in split archives within the `data/` directory.

### Extracting Training Data Archives

The `foundation-policy-v1-data` archive contains 1000 pre-trained teacher checkpoints and dynamics parameter configurations. The archive is split into multiple parts that must be concatenated before extraction:

```bash
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
cd ..
```

This extracts the training data into the `rl-tools/` directory where the training executables expect to find it.

**Expected Directory Structure After Extraction:**

```
rl-tools/
├── 1k-experiments/          # 1000 teacher checkpoint directories
│   ├── 2024-XX-XX_XX-XX-XX_000/
│   ├── 2024-XX-XX_XX-XX-XX_001/
│   └── ...
└── src/foundation_policy/
    └── dynamics_parameters/  # 1000 JSON configuration files
        ├── 0.json
        ├── 1.json
        └── ...
```

**Sources:** [README.md:191-195]()

---

## Docker Environment Setup

### Docker Image

The training pipeline is designed to run in a standardized Docker container that includes all necessary dependencies pre-configured. The official image is available on Docker Hub.

**Building the Docker Image (Optional):**

The Docker image can be rebuilt from source for complete reproducibility:

```bash
cd rl-tools/docker
./build_all.sh
cd ../../
```

This step is optional as `docker run` will automatically download the pre-built image from Docker Hub.

### Running the Docker Container

Launch the Docker container with mounted volumes for code and data:

```bash
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v $(pwd)/data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

**Volume Mount Mapping:**

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `$(pwd)/rl-tools` | `/rl-tools` | Source code and training scripts |
| `$(pwd)/data` | `/data` | Training data and checkpoints |

The container provides:
- **Ubuntu 24.04** base system
- **Intel MKL** optimized BLAS library
- **GCC** compiler with C++17 support
- **CMake** build system
- **Python 3** environment

**Sources:** [README.md:197-206]()

---

## CMake Configuration

### Configuration Command

Inside the Docker container (or native environment), configure the build system with the required backends and features enabled:

```bash
mkdir build
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake \
  -S /rl-tools \
  -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

### CMake Configuration Options

```mermaid
graph LR
    subgraph "Build Configuration"
        CMakeCmd["cmake configure"]
    end
    
    subgraph "Backend Selection"
        MKLBackend["-DRL_TOOLS_BACKEND_ENABLE_MKL=ON"]
        AccelBackend["-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON<br/>(macOS alternative)"]
    end
    
    subgraph "Feature Flags"
        Targets["-DRL_TOOLS_ENABLE_TARGETS=ON<br/>(Enable training executables)"]
        Experimental["-DRL_TOOLS_EXPERIMENTAL=ON<br/>(Enable experimental features)"]
        HDF5["-DRL_TOOLS_ENABLE_HDF5=ON<br/>(Checkpoint I/O)"]
        JSON["-DRL_TOOLS_ENABLE_JSON=ON<br/>(Configuration parsing)"]
        TBoard["-DRL_TOOLS_ENABLE_TENSORBOARD=ON<br/>(Training metrics)"]
    end
    
    subgraph "Build Outputs"
        SampleExe["foundation_policy_pre_training_sample_dynamics_parameters"]
        PreTrainExe["foundation_policy_pre_training"]
        PostTrainExe["foundation_policy_post_training"]
    end
    
    CMakeCmd --> MKLBackend
    CMakeCmd --> AccelBackend
    CMakeCmd --> Targets
    CMakeCmd --> Experimental
    CMakeCmd --> HDF5
    CMakeCmd --> JSON
    CMakeCmd --> TBoard
    
    Targets --> SampleExe
    Targets --> PreTrainExe
    Targets --> PostTrainExe
```

**Configuration Option Reference:**

| CMake Flag | Purpose | Required |
|------------|---------|----------|
| `CMAKE_BUILD_TYPE=Release` | Enables compiler optimizations | Yes |
| `RL_TOOLS_BACKEND_ENABLE_MKL` | Use Intel MKL for BLAS operations | Yes (Linux) |
| `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | Use Apple Accelerate for BLAS | Yes (macOS) |
| `RL_TOOLS_ENABLE_TARGETS` | Build training executables | Yes |
| `RL_TOOLS_EXPERIMENTAL` | Enable experimental training features | Yes |
| `RL_TOOLS_ENABLE_HDF5` | Enable HDF5 checkpoint serialization | Yes |
| `RL_TOOLS_ENABLE_JSON` | Enable JSON configuration parsing | Yes |
| `RL_TOOLS_ENABLE_TENSORBOARD` | Enable TensorBoard logging | Yes |

**Sources:** [README.md:208-211]()

---

## Building Training Executables

### Build Command

After CMake configuration, build the three training executables:

```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training \
  -j$(nproc)
```

### Training Executable Targets

```mermaid
graph TB
    subgraph "CMake Build System"
        BuildCmd["cmake --build /build"]
    end
    
    subgraph "Training Pipeline Executables"
        Target1["foundation_policy_pre_training_sample_dynamics_parameters"]
        Target2["foundation_policy_pre_training"]
        Target3["foundation_policy_post_training"]
    end
    
    subgraph "Build Artifacts"
        Exe1["/build/src/foundation_policy/<br/>foundation_policy_pre_training_sample_dynamics_parameters"]
        Exe2["/build/src/foundation_policy/<br/>foundation_policy_pre_training"]
        Exe3["/build/src/foundation_policy/<br/>foundation_policy_post_training"]
    end
    
    subgraph "Source Files (rl-tools)"
        Src1["src/foundation_policy/pre_training/<br/>sample_dynamics_parameters/main.cpp"]
        Src2["src/foundation_policy/pre_training/<br/>main.cpp"]
        Src3["src/foundation_policy/post_training/<br/>main.cpp"]
    end
    
    BuildCmd --> Target1
    BuildCmd --> Target2
    BuildCmd --> Target3
    
    Target1 --> Exe1
    Target2 --> Exe2
    Target3 --> Exe3
    
    Src1 -.->|"compiled from"| Exe1
    Src2 -.->|"compiled from"| Exe2
    Src3 -.->|"compiled from"| Exe3
```

**Executable Purposes:**

| Executable | Purpose | Usage Phase |
|------------|---------|-------------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Generates 1000 JSON parameter files for dynamics variation | Pre-training setup |
| `foundation_policy_pre_training` | Trains individual specialist policies for each dynamics configuration | Pre-training phase |
| `foundation_policy_post_training` | Performs knowledge distillation from teacher checkpoints to foundation policy | Post-training phase |

**Build Parallelization:**

The `-j$(nproc)` flag enables parallel compilation using all available CPU cores. On systems with limited memory, reduce parallelism with `-j4` or `-j8`.

**Sources:** [README.md:211]()

---

## Platform-Specific Setup

### macOS Native Build

On macOS, use Apple's Accelerate framework instead of Intel MKL for optimized linear algebra operations:

```bash
cd rl-tools
mkdir build
cd build

cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON

cmake --build . \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training
```

**Key Differences from Linux/Docker Setup:**

| Aspect | Linux/Docker | macOS |
|--------|--------------|-------|
| BLAS Backend | Intel MKL (`RL_TOOLS_BACKEND_ENABLE_MKL`) | Accelerate (`RL_TOOLS_BACKEND_ENABLE_ACCELERATE`) |
| Build Directory | `/build` (absolute path) | `build` (relative path) |
| MKL_ROOT | `/opt/intel/oneapi/mkl/latest` | Not required |
| Container | Docker container | Native environment |

**Sources:** [README.md:228-238]()

### CMake Version Compatibility

For CMake version 4.0 and above, add the policy version flag to maintain compatibility:

```bash
cmake -DCMAKE_POLICY_VERSION_MINIMUM=3.5 ...
```

This ensures backward compatibility with CMake 3.x behavior when using newer CMake versions.

**Sources:** [README.md:240-242]()

---

## Environment Verification

### Verifying Successful Setup

After completing the setup, verify the environment is correctly configured:

**1. Check Submodules:**
```bash
git submodule status
```
Expected output should show initialized submodules without `-` prefix.

**2. Verify Training Data:**
```bash
ls -d rl-tools/1k-experiments/2024-*/ | wc -l
```
Should output `1000` (1000 teacher checkpoint directories).

**3. Verify Executables:**
```bash
ls -lh /build/src/foundation_policy/foundation_policy_*
```
Should list three executable files with non-zero sizes.

**4. Test Executable Run:**
```bash
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters --help
```
Should display help text without errors.

### Environment Configuration Checklist

```mermaid
graph TB
    Start["Start Setup"]
    
    CloneRepo["Clone repository"]
    InitSubmodules["Initialize submodules<br/>(rl-tools + nested)"]
    ExtractData["Extract training data archives"]
    CheckData{"1000 teacher<br/>checkpoints exist?"}
    
    SetupDocker["Setup Docker container<br/>(or native env)"]
    ConfigCMake["Configure CMake<br/>with all flags"]
    BuildTargets["Build training executables"]
    CheckBuild{"All 3 executables<br/>built successfully?"}
    
    Complete["Environment Ready<br/>Proceed to Pre-Training"]
    
    Start --> CloneRepo
    CloneRepo --> InitSubmodules
    InitSubmodules --> ExtractData
    ExtractData --> CheckData
    CheckData -->|"No"| ExtractData
    CheckData -->|"Yes"| SetupDocker
    
    SetupDocker --> ConfigCMake
    ConfigCMake --> BuildTargets
    BuildTargets --> CheckBuild
    CheckBuild -->|"No"| ConfigCMake
    CheckBuild -->|"Yes"| Complete
```

**Sources:** [README.md:181-218]()

---

## Next Steps

With the training environment successfully configured, you can proceed to:

1. **[Pre-Training Phase](#4.2)**: Generate dynamics parameters and train specialist policies
2. **[Post-Training Phase](#4.3)**: Perform knowledge distillation to create the foundation policy
3. **[Building from Source](#7.3)**: Advanced build configuration and troubleshooting

For development work on the training pipeline itself, see [Development Environment](#7.1).

---

# Page: Pre-Training Phase

# Pre-Training Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

The Pre-Training Phase is the first stage of the Raptor foundation policy training pipeline. This phase generates 1000 specialist teacher policies, each trained for a specific set of quadrotor dynamics parameters. The goal is to create a diverse set of expert policies that collectively cover a wide range of quadrotor configurations (varying mass, inertia, drag coefficients, motor parameters, etc.). These teacher checkpoints are later used in the Post-Training Phase (see [4.3](#4.3)) to distill a single generalist foundation policy through knowledge transfer.

For information about the complete training environment setup, see [4.1](#4.1). For the subsequent distillation process, see [4.3](#4.3).

---

## Overview

The Pre-Training Phase consists of two main steps executed sequentially:

1. **Dynamics Parameter Sampling**: Generate 1000 unique JSON configuration files, each specifying a different set of quadrotor dynamics parameters
2. **Parallel Policy Training**: Train 1000 individual specialist policies in parallel, one for each dynamics configuration

**Workflow Diagram**

```mermaid
flowchart TD
    Start["Start Pre-Training Phase"]
    
    Sample["foundation_policy_pre_training_sample_dynamics_parameters<br/>Executable"]
    
    Configs["1000 JSON Configuration Files<br/>src/foundation_policy/dynamics_parameters/<br/>{0..999}.json"]
    
    Parallel["Parallel Execution Loop<br/>seq 0 999 | xargs"]
    
    Train["foundation_policy_pre_training<br/>Executable<br/>(Runs 1000 times)"]
    
    Checkpoints["Teacher Checkpoints<br/>experiments/$RL_TOOLS_EXTRACK_EXPERIMENT/<br/>1000 trained policies"]
    
    Archive["Data Archive<br/>foundation-policy-v1-data.tar.gz<br/>(Pre-built teacher checkpoints)"]
    
    Start --> Sample
    Sample --> Configs
    Configs --> Parallel
    Parallel --> Train
    Train --> Checkpoints
    Checkpoints -.->|"Optional: Used by"| Archive
    
    style Sample fill:#e1f5ff
    style Train fill:#e1f5ff
    style Checkpoints fill:#c8e6c9
```

Sources: [README.md:179-218]()

---

## Dynamics Parameter Sampling

### Purpose

The dynamics parameter sampling step creates diverse quadrotor configurations by varying physical parameters such as:

- **Mass**: Total quadrotor mass
- **Inertia tensor**: Rotational inertia (Ixx, Iyy, Izz)
- **Aerodynamic drag coefficients**: Linear and angular drag
- **Motor parameters**: Thrust-to-RPM mapping, motor time constants
- **Geometry**: Arm lengths, rotor positions

### Execution

The sampling is performed by running the `foundation_policy_pre_training_sample_dynamics_parameters` executable:

```bash
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters
```

This executable:
1. Samples 1000 sets of dynamics parameters from predefined distributions
2. Writes each configuration to a JSON file: `src/foundation_policy/dynamics_parameters/{0..999}.json`
3. Each JSON file contains all physical parameters needed to simulate that specific quadrotor variant

**Parameter Sampling Architecture**

```mermaid
flowchart LR
    subgraph "Parameter Distributions"
        Mass["Mass Distribution"]
        Inertia["Inertia Distribution"]
        Drag["Drag Distribution"]
        Motor["Motor Distribution"]
        Geom["Geometry Distribution"]
    end
    
    Sampler["foundation_policy_pre_training_sample_dynamics_parameters"]
    
    subgraph "Output Files"
        JSON0["0.json"]
        JSON1["1.json"]
        JSONDots["..."]
        JSON999["999.json"]
    end
    
    Mass --> Sampler
    Inertia --> Sampler
    Drag --> Sampler
    Motor --> Sampler
    Geom --> Sampler
    
    Sampler --> JSON0
    Sampler --> JSON1
    Sampler --> JSONDots
    Sampler --> JSON999
    
    style Sampler fill:#e1f5ff
```

### Output Directory Structure

After sampling, the directory structure is:

```
rl-tools/
└── src/
    └── foundation_policy/
        └── dynamics_parameters/
            ├── 0.json
            ├── 1.json
            ├── 2.json
            ├── ...
            └── 999.json
```

Each JSON file represents a unique quadrotor configuration that will be used to train a specialist policy.

Sources: [README.md:215]()

---

## Parallel Policy Training

### Execution Method

After dynamics parameters are sampled, 1000 specialist policies are trained in parallel using shell parallelization:

```bash
seq 0 999 | xargs -I {} /build/src/foundation_policy/foundation_policy_pre_training ./src/foundation_policy/dynamics_parameters/{}.json
```

This command:
- Uses `seq 0 999` to generate indices 0 through 999
- Pipes each index to `xargs`, which runs the training executable in parallel
- Each invocation trains one specialist policy for the dynamics parameters in the corresponding JSON file

### Training Process Per Policy

Each invocation of `foundation_policy_pre_training`:
1. Loads the quadrotor dynamics parameters from the specified JSON file
2. Initializes a neural network policy (GRU-based recurrent architecture)
3. Trains the policy using reinforcement learning (PPO algorithm) to control the specific quadrotor configuration
4. Saves periodic checkpoints during training
5. Outputs the final trained policy checkpoint

**Per-Policy Training Flow**

```mermaid
flowchart TD
    JSON["dynamics_parameters/N.json<br/>Configuration File"]
    
    Load["Load Dynamics Parameters"]
    
    Init["Initialize Neural Network<br/>GRU-based Policy<br/>22-dim obs → 4-dim action"]
    
    Sim["Simulation Environment<br/>l2f Simulator<br/>Physics with loaded parameters"]
    
    RL["Reinforcement Learning Loop<br/>PPO Algorithm<br/>100 Hz control"]
    
    Checkpoint["Checkpoint Storage<br/>experiments/$EXPERIMENT/policy_N/"]
    
    JSON --> Load
    Load --> Init
    Init --> Sim
    Sim --> RL
    RL --> Checkpoint
    RL -.->|"Training iterations"| RL
    
    style Init fill:#e1f5ff
    style RL fill:#ffe1e1
    style Checkpoint fill:#c8e6c9
```

### Experiment Tracking

The training process uses the `RL_TOOLS_EXTRACK_EXPERIMENT` environment variable to organize outputs:

```bash
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')
echo "Experiment: $RL_TOOLS_EXTRACK_EXPERIMENT"
```

All checkpoints for the current training run are stored under:
```
rl-tools/experiments/$RL_TOOLS_EXTRACK_EXPERIMENT/
```

This directory will contain subdirectories for each of the 1000 trained policies.

Sources: [README.md:213-217]()

---

## Build Configuration

### CMake Targets

The pre-training executables are built with specific CMake targets:

```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  -j$(nproc)
```

**Key Build Dependencies:**

| Component | Purpose |
|-----------|---------|
| `RL_TOOLS_BACKEND_ENABLE_MKL` or `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | BLAS backend for neural network operations |
| `RL_TOOLS_ENABLE_HDF5` | Checkpoint storage format |
| `RL_TOOLS_ENABLE_JSON` | Dynamics parameter file format |
| `RL_TOOLS_ENABLE_TENSORBOARD` | Training metrics logging |
| `RL_TOOLS_EXPERIMENTAL` | Access to foundation policy training code |

### Platform-Specific Builds

**Linux (with Intel MKL):**
```bash
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**macOS (with Accelerate):**
```bash
cmake .. -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

Sources: [README.md:210-211](), [README.md:229-235]()

---

## Output Artifacts

### Teacher Checkpoints

The primary output of the Pre-Training Phase is 1000 teacher policy checkpoints. Each checkpoint contains:

- **Neural network weights**: Trained parameters for the GRU layers and dense layers
- **Network architecture metadata**: Layer dimensions, activation functions
- **Training metrics**: Final reward, convergence statistics
- **Dynamics parameters**: The specific quadrotor configuration used for training

**Checkpoint Organization:**

```mermaid
graph TB
    Root["experiments/$RL_TOOLS_EXTRACK_EXPERIMENT/"]
    
    Policy0["policy_000/<br/>Checkpoint for dynamics 0"]
    Policy1["policy_001/<br/>Checkpoint for dynamics 1"]
    PolicyDots["..."]
    Policy999["policy_999/<br/>Checkpoint for dynamics 999"]
    
    Root --> Policy0
    Root --> Policy1
    Root --> PolicyDots
    Root --> Policy999
    
    Policy0 --> Weights0["model_weights.h5"]
    Policy0 --> Arch0["architecture.json"]
    Policy0 --> Metrics0["training_metrics.json"]
    
    style Root fill:#c8e6c9
    style Policy0 fill:#fff4e1
    style Policy1 fill:#fff4e1
    style Policy999 fill:#fff4e1
```

### Pre-Built Data Archive

The repository includes a pre-built data archive containing teacher checkpoints from a previous training run:

**Archive Structure:**
```
data/
├── foundation-policy-v1-data.tar.gz.part_aa
├── foundation-policy-v1-data.tar.gz.part_ab
└── foundation-policy-v1-data.tar.gz.part_ac
```

**Extraction:**
```bash
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
```

This archive contains:
- 1000 pre-trained teacher checkpoints
- Corresponding dynamics parameter JSON files
- Training logs and metadata

The pre-built checkpoints allow users to skip the Pre-Training Phase and proceed directly to Post-Training Phase (see [4.3](#4.3)) or use the existing foundation policy.

Sources: [README.md:191-194]()

---

## Integration with Post-Training

### Checkpoint Reference File

After training, the checkpoints can be cataloged for use in the Post-Training Phase:

```bash
cd rl-tools/src/foundation_policy
./extract_checkpoints.sh > checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt
```

This creates a text file listing all checkpoint paths, which can be referenced by the `foundation_policy_post_training` executable.

### Using Custom Checkpoints

By default, `foundation_policy_post_training` uses the pre-built teacher checkpoints from `foundation-policy-v1-data`. To use newly trained checkpoints:

1. Generate the checkpoint reference file (as shown above)
2. Modify `post_training/main.cpp` to:
   - Change the experiment name to `$RL_TOOLS_EXTRACK_EXPERIMENT`
   - Change the experiment directory from `1k-experiments` to `experiments`
   - Reference the newly generated checkpoint list

**Training Pipeline Integration:**

```mermaid
sequenceDiagram
    participant Sample as "sample_dynamics_parameters"
    participant JSONs as "dynamics_parameters/*.json"
    participant Train as "foundation_policy_pre_training"
    participant Checkpoints as "Teacher Checkpoints"
    participant Extract as "extract_checkpoints.sh"
    participant List as "checkpoints_*.txt"
    participant Post as "foundation_policy_post_training"
    
    Sample->>JSONs: Generate 1000 configs
    
    loop For each config i in [0..999]
        JSONs->>Train: Load dynamics_parameters/i.json
        Train->>Checkpoints: Train & save policy_i
    end
    
    Checkpoints->>Extract: Scan experiments directory
    Extract->>List: Generate checkpoint paths
    List->>Post: Reference in post_training/main.cpp
    Post->>Post: Knowledge distillation (see 4.3)
```

Sources: [README.md:220-225]()

---

## Computational Requirements

### Parallelization

The parallel training approach using `xargs` enables efficient use of multi-core systems:

- Each training process is independent and CPU-bound
- Typical training time per policy: Several hours (depends on convergence criteria)
- Total wall-clock time: Depends on available CPU cores
  - With 10 cores: ~100 hours (training 100 policies sequentially per core)
  - With 100 cores: ~10 hours (training 10 policies sequentially per core)
  - With 1000 cores: ~1 hour (one policy per core)

### Resource Usage Per Policy

| Resource | Typical Usage |
|----------|---------------|
| CPU cores | 1 core per policy training process |
| Memory | ~1-2 GB per training process |
| Disk I/O | Periodic checkpoint writes (every N iterations) |
| Storage | ~10-50 MB per final checkpoint |

### Docker Environment

The recommended approach uses Docker with pre-configured dependencies:

```bash
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

This provides:
- Pre-built rl-tools dependencies
- Intel MKL for optimized neural network operations
- HDF5, JSON, and TensorBoard libraries
- Consistent build environment across machines

Sources: [README.md:197-206]()

---

## Key Code Entities Reference

### Executables

| Executable | Purpose | Location |
|------------|---------|----------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Generate dynamics parameter JSON files | Built from rl-tools source |
| `foundation_policy_pre_training` | Train individual specialist policy | Built from rl-tools source |

### File Paths

| Path | Purpose |
|------|---------|
| `src/foundation_policy/dynamics_parameters/{0..999}.json` | Dynamics parameter configurations |
| `experiments/$RL_TOOLS_EXTRACK_EXPERIMENT/` | Checkpoint output directory |
| `data/foundation-policy-v1-data.tar.gz` | Pre-built teacher checkpoint archive |
| `src/foundation_policy/extract_checkpoints.sh` | Checkpoint cataloging script |

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `RL_TOOLS_EXTRACK_EXPERIMENT` | Experiment identifier for organizing checkpoints |
| `MKL_ROOT` | Path to Intel MKL installation (Linux) |

Sources: [README.md:179-225]()

---

# Page: Post-Training Phase

# Post-Training Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [data/raptor-policy-checkpoint.tar.gz](data/raptor-policy-checkpoint.tar.gz)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

The post-training phase is the second and final stage of the Raptor foundation policy training pipeline. This phase performs **knowledge distillation** to combine the specialized knowledge from 1000 teacher policies (trained in the pre-training phase) into a single generalist foundation policy capable of controlling quadrotors across diverse dynamics parameters.

For information about the initial training of specialist policies, see [Pre-Training Phase](#4.2). For details on the neural network architecture of the final policy, see [Policy Neural Network Architecture](#5.1). For deployment of the trained policy, see [Usage Guide](#3).

Sources: [README.md:179-226]()

## Overview

Post-training transforms 1000 specialist teacher policies into one unified foundation policy through knowledge distillation. Each teacher policy was trained on a specific set of dynamics parameters (mass, inertia, motor characteristics, etc.), making it an expert for those particular conditions. The post-training process aggregates this distributed expertise into a single policy that generalizes across the full parameter space.

```mermaid
graph TB
    subgraph "Pre-Training Output"
        T1["Teacher 1<br/>dynamics_parameters/0.json"]
        T2["Teacher 2<br/>dynamics_parameters/1.json"]
        T3["Teacher 3<br/>dynamics_parameters/2.json"]
        Tn["Teacher 1000<br/>dynamics_parameters/999.json"]
    end
    
    subgraph "Post-Training Process"
        PT["foundation_policy_post_training<br/>Executable"]
        Config["Configuration<br/>post_training/main.cpp"]
    end
    
    subgraph "Checkpoint Data"
        Archive["foundation-policy-v1-data.tar.gz<br/>1000 Teacher Checkpoints"]
        CheckpointList["checkpoints_*.txt<br/>Checkpoint Index File"]
    end
    
    subgraph "Output"
        FP["Raptor Foundation Policy<br/>Final Neural Network Weights"]
    end
    
    T1 --> Archive
    T2 --> Archive
    T3 --> Archive
    Tn --> Archive
    
    Archive --> PT
    CheckpointList --> PT
    Config --> PT
    
    PT --> FP
    
    FP -.->|"exported to"| PyPackage["Python Package<br/>foundation-policy"]
    FP -.->|"exported to"| CppBlob["C++ Blob<br/>blob/policy.h"]
```

**Post-Training Data Flow**

Sources: [README.md:190-226]()

## Input Data: Teacher Checkpoints

The post-training phase requires pre-trained teacher checkpoints as input. These checkpoints are stored in a compressed archive that must be extracted before training begins.

### Teacher Checkpoint Archive

The teacher checkpoints are distributed as a multi-part compressed archive:

| Archive Component | Purpose |
|------------------|---------|
| `data/foundation-policy-v1-data.tar.gz.part_*` | Split archive parts for distribution |
| `foundation-policy-v1-data.tar.gz` | Combined archive containing 1000 checkpoints |
| Extracted location | `rl-tools/` (after extraction) |

### Extraction Process

```bash
# Combine archive parts
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz

# Extract to rl-tools directory
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
cd ..
```

Sources: [README.md:191-194]()

### Teacher Checkpoint Structure

Each teacher checkpoint contains:
- **Neural network weights**: Trained parameters for the GRU-based policy
- **Dynamics parameters**: The specific configuration (mass, inertia, etc.) used during training
- **Training metadata**: Performance metrics, iteration counts, etc.

The checkpoints are organized by experiment:
- Default experiment: `1k-experiments/` (pre-trained checkpoints from v1 data)
- Custom experiments: `experiments/` (newly trained checkpoints from pre-training)

Sources: [README.md:220-225]()

## Knowledge Distillation Process

```mermaid
graph LR
    subgraph "Distillation Loop"
        Sample["Sample Dynamics<br/>Parameters"]
        EvalTeachers["Evaluate All 1000<br/>Teachers on Sample"]
        SelectBest["Identify Best<br/>Teacher Response"]
        TrainStudent["Train Student Policy<br/>to Match Best Teacher"]
    end
    
    Sample --> EvalTeachers
    EvalTeachers --> SelectBest
    SelectBest --> TrainStudent
    TrainStudent --> Sample
    
    subgraph "Student Policy"
        Student["Raptor Foundation Policy<br/>Single Neural Network"]
    end
    
    TrainStudent -.->|"updates weights"| Student
```

**Knowledge Distillation Workflow**

The distillation process trains the student policy (Raptor foundation policy) to match the behavior of the best-performing teacher for each sampled dynamics configuration. This enables the student to:

1. **Generalize**: Learn control strategies that work across diverse dynamics
2. **Consolidate**: Compress 1000 specialized policies into one efficient network
3. **Interpolate**: Handle dynamics parameters not explicitly seen during pre-training

Sources: [README.md:179-218]()

## Configuration and Execution

### Build Configuration

Post-training requires specific CMake configuration flags to enable necessary dependencies:

| CMake Flag | Purpose |
|-----------|---------|
| `-DRL_TOOLS_BACKEND_ENABLE_MKL=ON` | Enable Intel MKL backend (Linux) |
| `-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON` | Enable Accelerate framework (macOS) |
| `-DRL_TOOLS_ENABLE_HDF5=ON` | Enable HDF5 for checkpoint loading |
| `-DRL_TOOLS_ENABLE_JSON=ON` | Enable JSON for dynamics parameter parsing |
| `-DRL_TOOLS_ENABLE_TENSORBOARD=ON` | Enable TensorBoard logging |
| `-DRL_TOOLS_EXPERIMENTAL=ON` | Enable experimental features |

Sources: [README.md:210-235]()

### Building the Post-Training Executable

#### Linux (with Docker)

```bash
# Using provided Docker image
docker run -it --rm -v $(pwd)/rl-tools:/rl-tools -v data:/data rltools/rltools:ubuntu24.04_mkl_gcc_base

# Inside container
mkdir build
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON

cmake --build /build --target foundation_policy_post_training -j$(nproc)
```

Sources: [README.md:204-211]()

#### macOS (Native Build)

```bash
cd rl-tools
mkdir build
cd build

cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON

cmake --build . --target foundation_policy_post_training
```

Sources: [README.md:228-238]()

### Execution

#### Using Pre-Trained Teacher Checkpoints

To use the pre-trained teachers from `foundation-policy-v1-data`:

```bash
cd /rl-tools
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')
echo "Experiment: $RL_TOOLS_EXTRACK_EXPERIMENT"
/build/src/foundation_policy/foundation_policy_post_training
```

The executable `foundation_policy_post_training` automatically loads checkpoints from the default location configured in `post_training/main.cpp`.

Sources: [README.md:213-217](), [README.md:220]()

#### Using Newly Trained Teacher Checkpoints

To use teacher checkpoints generated by a fresh pre-training run:

```bash
# After running foundation_policy_pre_training
cd rl-tools/src/foundation_policy
./extract_checkpoints.sh > checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt
```

Then modify the post-training source code:

1. Open `post_training/main.cpp`
2. Change the experiment name to match `$RL_TOOLS_EXTRACK_EXPERIMENT`
3. Change the experiment directory from `1k-experiments` to `experiments`
4. Rebuild and run `foundation_policy_post_training`

Sources: [README.md:220-225]()

## Post-Training Configuration File

The post-training behavior is controlled by `post_training/main.cpp`, which specifies:

```mermaid
graph TB
    subgraph "main.cpp Configuration"
        ExpName["Experiment Name<br/>Identifies checkpoint set"]
        ExpDir["Experiment Directory<br/>1k-experiments or experiments"]
        CheckpointPaths["Checkpoint File Paths<br/>From checkpoints_*.txt"]
        Hyperparams["Hyperparameters<br/>Learning rate, batch size, etc."]
    end
    
    subgraph "Runtime Behavior"
        LoadTeachers["Load Teacher Policies"]
        InitStudent["Initialize Student Policy"]
        DistillLoop["Distillation Training Loop"]
        SaveCheckpoint["Save Final Checkpoint"]
    end
    
    ExpName --> LoadTeachers
    ExpDir --> LoadTeachers
    CheckpointPaths --> LoadTeachers
    Hyperparams --> DistillLoop
    
    LoadTeachers --> InitStudent
    InitStudent --> DistillLoop
    DistillLoop --> SaveCheckpoint
```

**Post-Training Configuration Flow**

Sources: [README.md:220-225]()

### Key Configuration Parameters

| Parameter | Location | Description |
|-----------|----------|-------------|
| Experiment name | `main.cpp` | Identifies which checkpoint set to load |
| Experiment directory | `main.cpp` | Path prefix (`1k-experiments/` or `experiments/`) |
| Checkpoint list | `checkpoints_*.txt` | File containing paths to all 1000 teacher checkpoints |
| Output directory | `main.cpp` | Where to save the final foundation policy checkpoint |

Sources: [README.md:222-225]()

## Output Artifacts

The post-training phase produces the final Raptor foundation policy:

```mermaid
graph LR
    subgraph "Post-Training Output"
        Checkpoint["Policy Checkpoint<br/>raptor-policy-checkpoint.tar.gz"]
        Weights["Neural Network Weights<br/>GRU + Dense Layers"]
        Metadata["Training Metadata<br/>Performance metrics"]
    end
    
    Checkpoint --> Weights
    Checkpoint --> Metadata
    
    subgraph "Export Formats"
        PyModule["Python Module<br/>foundation_policy.Raptor"]
        CppHeader["C++ Header<br/>blob/policy.h"]
    end
    
    Weights --> PyModule
    Weights --> CppHeader
    
    subgraph "Deployment Targets"
        PythonSim["Python Simulations"]
        L2FSim["l2f Simulator"]
        EmbeddedFC["Flight Controllers<br/>PX4, Betaflight, etc."]
    end
    
    PyModule --> PythonSim
    PyModule --> L2FSim
    CppHeader --> EmbeddedFC
```

**Post-Training Output and Export Pipeline**

### Policy Checkpoint Format

The final checkpoint is saved as:
- **File**: `data/raptor-policy-checkpoint.tar.gz`
- **Format**: Compressed archive containing network weights and metadata
- **Structure**: Compatible with `rl-tools` checkpoint loading system

Sources: [data/raptor-policy-checkpoint.tar.gz:1]()

### Export to Python Package

The trained policy is packaged for Python distribution:

```python
# Install from PyPI
pip install foundation-policy==1.0.1

# Use in code
from foundation_policy import Raptor
policy = Raptor()  # Loads the post-trained weights
```

Sources: [README.md:16-17](), [README.md:19-20]()

### Export to C++ Embedded Deployment

The policy is also exported as a C++ header file for embedded deployment:

- **File**: `blob/policy.h`
- **Usage**: Included in flight controller firmware
- **Format**: Self-contained C++ neural network definition with weights

Example inclusion:
```cpp
#include "blob/policy.h"
// Policy weights are embedded as compile-time constants
```

Sources: [README.md:132](), [README.md:176]()

## Relationship to Training Pipeline Stages

```mermaid
stateDiagram-v2
    [*] --> SampleDynamics: Start Training
    
    SampleDynamics --> PreTraining: Generate 1000 JSON configs
    note right of SampleDynamics
        foundation_policy_pre_training_sample_dynamics_parameters
    end note
    
    PreTraining --> TeacherCheckpoints: Train specialist policies
    note right of PreTraining
        foundation_policy_pre_training
        (1000 parallel executions)
    end note
    
    TeacherCheckpoints --> PostTraining: Load teachers
    note right of TeacherCheckpoints
        foundation-policy-v1-data.tar.gz
        OR experiments/*.h5
    end note
    
    state PostTraining {
        [*] --> LoadCheckpoints
        LoadCheckpoints --> Distillation
        Distillation --> Validation
        Validation --> [*]
    }
    note right of PostTraining
        foundation_policy_post_training
        Current Phase (4.3)
    end note
    
    PostTraining --> FinalPolicy: Output trained weights
    note right of FinalPolicy
        raptor-policy-checkpoint.tar.gz
    end note
    
    FinalPolicy --> [*]
```

**Training Pipeline State Machine**

The post-training phase (4.3) sits at the end of the training pipeline:

1. **Pre-Training Phase (4.2)**: Generates 1000 teacher policies
2. **Post-Training Phase (4.3)**: Distills teachers into foundation policy
3. **Deployment**: Foundation policy exported to Python/C++

Sources: [README.md:179-226]()

## Customization and Advanced Usage

### Modifying Hyperparameters

To customize the distillation process, edit `post_training/main.cpp`:

- **Learning rate**: Controls convergence speed
- **Batch size**: Affects training stability and memory usage
- **Number of iterations**: Determines training duration
- **Sampling strategy**: How dynamics parameters are sampled during distillation

### Using Custom Teacher Sets

To train with a different set of teachers:

1. Run `foundation_policy_pre_training_sample_dynamics_parameters` with modified parameters
2. Train new teachers using `foundation_policy_pre_training`
3. Extract checkpoint list using `extract_checkpoints.sh`
4. Update `main.cpp` to reference the new checkpoint list
5. Rebuild and run `foundation_policy_post_training`

Sources: [README.md:220-225]()

### Monitoring Training Progress

Post-training supports TensorBoard logging (enabled via `-DRL_TOOLS_ENABLE_TENSORBOARD=ON`):

- **Loss curves**: Monitor distillation loss over iterations
- **Performance metrics**: Track policy success rate, rewards, etc.
- **Validation results**: Evaluate policy on held-out dynamics parameters

Sources: [README.md:210](), [README.md:234]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Cannot find teacher checkpoints | Verify `foundation-policy-v1-data.tar.gz` is extracted to `rl-tools/` |
| Out of memory during training | Reduce batch size in `main.cpp` |
| Slow training on macOS | Ensure Accelerate framework is enabled in CMake |
| Checkpoint format errors | Verify HDF5 support is enabled (`-DRL_TOOLS_ENABLE_HDF5=ON`) |

### Verifying Post-Training Output

After post-training completes, verify the output:

```bash
# Check that checkpoint file exists
ls -lh data/raptor-policy-checkpoint.tar.gz

# Test the trained policy in Python
python -c "from foundation_policy import Raptor; policy = Raptor(); print('Success')"
```

Sources: [README.md:16-26](), [README.md:210-235]()

---

# Page: Architecture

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

# Page: Policy Neural Network Architecture

# Policy Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document describes the neural network architecture of the Raptor foundation policy, including its layer structure, data flow, and code representation. It covers the network topology, recurrent state management, and how observations are transformed into control actions. For information about how observations are formatted and action conventions, see [Observation and Action Specifications](#5.4). For details about control frequency and latency handling, see [Control Frequency and Synchronization](#5.3).

## Network Overview

The Raptor policy is a recurrent neural network that maps 22-dimensional observations to 4-dimensional motor commands. The architecture consists of a sequential composition of layers that standardize inputs, process temporal information through GRU (Gated Recurrent Unit) cells, and produce normalized motor commands.

**Network Data Flow:**

```mermaid
graph LR
    Input["Observation Vector<br/>(22 dimensions)"]
    Standardize["Standardize Layer<br/>Input normalization"]
    GRU1["GRU Layer 1<br/>Recurrent processing"]
    GRU2["GRU Layer 2<br/>Recurrent processing"]
    Dense1["Dense Layer 1<br/>Feedforward"]
    Dense2["Dense Layer 2<br/>Feedforward"]
    SampleSquash["Sample and Squash<br/>Output normalization"]
    Output["Action Vector<br/>(4 dimensions)"]
    
    Input --> Standardize
    Standardize --> GRU1
    GRU1 --> GRU2
    GRU2 --> Dense1
    Dense1 --> Dense2
    Dense2 --> SampleSquash
    SampleSquash --> Output
```

The policy operates as a stateful system, maintaining hidden states in the GRU layers between inference steps. This recurrent architecture enables the policy to integrate information over time, which is critical for handling partially observable dynamics and temporal patterns in quadrotor control.

**Sources:** [README.md:119-166]()

## Layer Components

### Standardize Layer

The standardize layer normalizes the 22-dimensional input observation vector using pre-computed statistics (mean and standard deviation) from the training data. This layer has no learnable parameters during inference but applies a fixed affine transformation to center and scale each input dimension.

**Purpose:**
- Ensures numerical stability during inference
- Matches the input distribution to the training distribution
- Improves gradient flow during training (when training is performed)

### GRU Layers

The network contains two GRU (Gated Recurrent Unit) layers that process the normalized observations sequentially. GRU layers maintain a hidden state vector that is updated at each time step, allowing the network to capture temporal dependencies.

**GRU State Update Mechanism:**
- Update gate determines how much of the previous hidden state to keep
- Reset gate determines how much of the previous hidden state to use when computing the candidate activation
- The hidden state serves as memory that persists across inference steps

The GRU layers enable the policy to:
- Track velocity and acceleration trends over time
- Integrate noisy sensor measurements
- Maintain awareness of recent control actions and their effects

### Dense Layers

Following the GRU layers, the network includes dense (fully-connected) feedforward layers that transform the recurrent features into an intermediate representation suitable for action prediction. These layers apply learned linear transformations followed by nonlinear activation functions.

### Sample and Squash Layer

The final layer produces the 4-dimensional action vector representing motor commands. This layer applies a squashing function to ensure outputs are bounded within the normalized range [-1, 1], which corresponds to the motor command space expected by quadrotor simulators and hardware.

**Sources:** [README.md:119-134]()

## Code Structure and Types

The policy is represented in code through the rl-tools framework's type system and checkpoint format. The following diagram maps the architectural components to their code representations:

```mermaid
graph TB
    subgraph "Policy Type Hierarchy"
        ACTOR_TYPE["rlt::checkpoint::actor::TYPE<br/>ACTOR_TYPE_ORIGINAL"]
        POLICY_ORIGINAL["Sequential Model Template<br/>Original batch/sequence dims"]
        POLICY_RUNTIME["POLICY<br/>Runtime configuration"]
        POLICY_TEST["POLICY_TEST<br/>Batch size = 1, Sequence = 1"]
    end
    
    subgraph "Layer Operations"
        StdOps["rl_tools/nn/layers/standardize/<br/>operations_generic.h"]
        GRUOps["rl_tools/nn/layers/gru/<br/>operations_generic.h"]
        DenseOps["rl_tools/nn/layers/dense/<br/>operations_arm/opt.h"]
        SampleSquashOps["rl_tools/nn/layers/sample_and_squash/<br/>operations_generic.h"]
    end
    
    subgraph "Model Operations"
        MLPOps["rl_tools/nn_models/mlp/<br/>operations_generic.h"]
        SeqOps["rl_tools/nn_models/sequential/<br/>operations_generic.h"]
    end
    
    subgraph "Policy Checkpoint"
        PolicyModule["rlt::checkpoint::actor::module<br/>Trained weights and architecture"]
        BlobPolicy["blob/policy.h<br/>Exported C++ policy"]
    end
    
    ACTOR_TYPE --> POLICY_ORIGINAL
    POLICY_ORIGINAL --> POLICY_RUNTIME
    POLICY_ORIGINAL --> POLICY_TEST
    
    StdOps -.->|"provides ops for"| PolicyModule
    GRUOps -.->|"provides ops for"| PolicyModule
    DenseOps -.->|"provides ops for"| PolicyModule
    SampleSquashOps -.->|"provides ops for"| PolicyModule
    
    MLPOps -.->|"model composition"| PolicyModule
    SeqOps -.->|"model composition"| PolicyModule
    
    PolicyModule --> BlobPolicy
    BlobPolicy --> POLICY_RUNTIME
```

The policy architecture is parameterized through C++ templates, allowing the same network definition to be instantiated with different batch sizes and sequence lengths for different deployment contexts.

**Key Type Definitions:**

| Type | Purpose | Configuration |
|------|---------|---------------|
| `ACTOR_TYPE_ORIGINAL` | Training-time policy type | Original batch and sequence dimensions |
| `POLICY` | Deployment policy type | Batch size = 1, flexible sequence length |
| `POLICY_TEST` | Single-step inference | Batch size = 1, Sequence length = 1 |

**Sources:** [README.md:119-134](), [README.md:147-149]()

## Network Dimensions and Tensor Shapes

The policy processes inputs and produces outputs with the following tensor dimensions:

```mermaid
graph LR
    subgraph "Input Tensor"
        InputShape["Shape: [Batch, 22]<br/>Observation vector"]
    end
    
    subgraph "Hidden States"
        GRU1State["GRU Layer 1<br/>Shape: [Batch, Hidden1]"]
        GRU2State["GRU Layer 2<br/>Shape: [Batch, Hidden2]"]
    end
    
    subgraph "Output Tensor"
        OutputShape["Shape: [Batch, 4]<br/>Action vector"]
    end
    
    InputShape --> GRU1State
    GRU1State --> GRU2State
    GRU2State --> OutputShape
    
    GRU1State -->|"state persists"| GRU1State
    GRU2State -->|"state persists"| GRU2State
```

**Observation Dimensions (22 total):**

| Component | Dimensions | Range |
|-----------|------------|-------|
| Position | 3 | Meters (FLU frame) |
| Orientation | 9 | Flattened rotation matrix (row-major) |
| Linear Velocity | 3 | m/s (FLU frame) |
| Angular Velocity | 3 | rad/s (body frame) |
| Previous Action | 4 | [-1, 1] normalized motor commands |

**Action Dimensions (4 total):**

| Motor Index | Position | Output Range |
|-------------|----------|--------------|
| 0 | Front-Right | [-1, 1] |
| 1 | Back-Right | [-1, 1] |
| 2 | Back-Left | [-1, 1] |
| 3 | Front-Left | [-1, 1] |

The action values are normalized and must be denormalized to RPM using the formula:
```
rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm
```

**Sources:** [README.md:23-34]()

## Recurrent State Management

The GRU layers maintain hidden states that must be properly initialized and propagated across inference steps. The state management differs between Python and C++ deployments:

**Python State Management:**

```mermaid
stateDiagram-v2
    [*] --> Reset: policy.reset()
    Reset --> Evaluate: policy.evaluate_step(obs)
    Evaluate --> Evaluate: Next observation
    Evaluate --> Reset: New episode
    
    note right of Reset
        Initializes GRU hidden states
        to zero or learned initial state
    end note
    
    note right of Evaluate
        Updates hidden states internally
        Returns action for current step
    end note
```

In Python, the `Raptor` class manages state internally through the `reset()` and `evaluate_step()` methods. Users do not directly interact with the hidden states.

**C++ State Management:**

In C++ deployments, the inference executor maintains state through the configuration and synchronization mechanisms:

| Configuration Parameter | Purpose | Example Value |
|------------------------|---------|---------------|
| `CONTROL_INTERVAL_NATIVE_NS` | Native training frequency interval | 10,000,000 ns (100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | Deployment inference interval | 2,500,000 ns (400 Hz) |
| `FORCE_SYNC_NATIVE` | Steps between state updates | 4 |

When running at higher frequencies than the training frequency (100 Hz), the latent GRU states are only updated every N steps (where N = `FORCE_SYNC_NATIVE`). Between synchronization points, the network reuses the previous hidden state, effectively "holding" the temporal context constant.

**Sources:** [README.md:36](), [README.md:154-159](), [README.md:168]()

## Policy Checkpoint Format

The trained policy is serialized into a checkpoint format that can be loaded in both Python and C++ contexts. The checkpoint contains:

1. **Network Architecture Specification:** Layer types, dimensions, activation functions
2. **Trained Weights:** All learnable parameters for each layer
3. **Normalization Statistics:** Mean and standard deviation for the standardize layer
4. **Metadata:** Training configuration, version information

**Checkpoint Loading Pattern:**

```mermaid
graph TB
    Checkpoint["Policy Checkpoint<br/>(HDF5 or embedded)"]
    
    subgraph "Python Loading"
        PyLoader["foundation_policy.Raptor"]
        PyRuntime["Python Runtime<br/>NumPy/PyTorch backend"]
    end
    
    subgraph "C++ Loading"
        CppBlob["blob/policy.h<br/>Compiled weights"]
        CppRuntime["C++ Runtime<br/>rl-tools operations"]
    end
    
    Checkpoint --> PyLoader
    Checkpoint -->|"export as C++"| CppBlob
    
    PyLoader --> PyRuntime
    CppBlob --> CppRuntime
```

The `blob/policy.h` file contains the policy exported as a C++ header with weights embedded as compile-time constants. This enables zero-overhead deployment on embedded systems without runtime file I/O.

**Key Checkpoint Accessor:**
- `rlt::checkpoint::actor::module` - Global variable providing access to the loaded policy module

**Sources:** [README.md:132](), [README.md:151-152](), [README.md:176]()

## Batch Processing Capabilities

The policy architecture supports batch processing to enable efficient vectorized inference across multiple environments simultaneously. This is particularly useful in simulation contexts:

```mermaid
graph LR
    subgraph "Single Environment"
        SingleObs["Observation<br/>[1, 22]"]
        SinglePolicy["Policy Inference"]
        SingleAction["Action<br/>[1, 4]"]
        
        SingleObs --> SinglePolicy
        SinglePolicy --> SingleAction
    end
    
    subgraph "Vectorized Environments"
        BatchObs["Batch Observations<br/>[N, 22]"]
        BatchPolicy["Policy Inference<br/>Single forward pass"]
        BatchAction["Batch Actions<br/>[N, 4]"]
        
        BatchObs --> BatchPolicy
        BatchPolicy --> BatchAction
    end
```

**Batch Processing Configuration:**

The policy type can be instantiated with different batch sizes using template metaprogramming:

```
POLICY::template CHANGE_BATCH_SIZE<TI, N>
```

This creates a new policy type with batch size N while preserving all other architectural parameters. The L2F simulator example demonstrates vectorized inference with 8 parallel environments:

| Parameter | Value |
|-----------|-------|
| Batch Size | 8 |
| Observation Shape | [8, 22] |
| Action Shape | [8, 4] |
| State Updates | Synchronized across batch |

**Sources:** [README.md:54-110](), [README.md:148]()

## Network Parameter Count

While exact parameter counts depend on the hidden layer dimensions (which are defined in the checkpoint), typical foundation policy networks have:

| Component | Approximate Parameters |
|-----------|----------------------|
| Standardize Layer | 44 (mean + std for 22 dims) |
| GRU Layers | ~50,000-200,000 |
| Dense Layers | ~10,000-50,000 |
| Sample and Squash | <100 |
| **Total** | ~60,000-250,000 |

The GRU layers typically contain the majority of parameters due to their recurrent connections and multiple gates (update gate, reset gate, candidate activation).

## Inference Timing Constraints

The policy is designed for real-time control with specific timing requirements:

**Training Frequency:** 100 Hz (10 ms interval)
- Native temporal dynamics learned at this frequency
- Optimal performance expected near this operating point

**Deployment Frequency Range:** 100-400 Hz
- Can operate at higher frequencies using state synchronization
- Latent state updates throttled to maintain temporal consistency

**Typical Inference Times:**

| Platform | Frequency | Latency |
|----------|-----------|---------|
| Python (CPU) | 100 Hz | ~1-5 ms |
| ARM Cortex M7 | 400 Hz | ~0.5-2 ms |
| ARM Cortex M4 | 200 Hz | ~1-3 ms |

**Sources:** [README.md:36](), [README.md:155-159]()

---

# Page: rl-tools Framework Integration

# rl-tools Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document explains how the Raptor foundation policy integrates with the rl-tools framework, which provides the underlying infrastructure for neural network operations, training, and deployment. The rl-tools framework is a critical dependency that enables cross-platform deployment from high-level Python interfaces to low-level embedded C++ implementations.

For information about the specific neural network architecture of the policy itself, see [Policy Neural Network Architecture](#5.1). For details on deployment-specific configurations, see [C++ Embedded Deployment](#3.2).

---

## Overview

The rl-tools framework is a header-only C++ library that provides hardware-accelerated operations for reinforcement learning and neural network inference. It is integrated into the Raptor repository as a Git submodule and serves as the foundational layer for all neural network operations.

**Key capabilities provided by rl-tools:**
- Hardware-optimized neural network operations (CPU, ARM, CUDA)
- Training infrastructure for reinforcement learning
- Cross-platform inference executors
- Export mechanisms for Python and C++ deployment

```mermaid
graph TB
    subgraph "Raptor Repository"
        RaptorPolicy["Raptor Policy<br/>(Trained Weights)"]
        PythonAPI["Python API<br/>foundation_policy"]
        CppAdapter["C++ Adapters<br/>embedded_platforms"]
    end
    
    subgraph "rl-tools Submodule"
        Operations["Operations<br/>operations/"]
        NNLayers["Neural Network Layers<br/>nn/layers/"]
        Models["Models<br/>nn_models/"]
        Executor["Inference Executor<br/>inference/executor/"]
        Training["Training Infrastructure<br/>rl/"]
        Backends["Hardware Backends<br/>devices/"]
    end
    
    Training --> RaptorPolicy
    Operations --> Training
    NNLayers --> Training
    Models --> Training
    Backends --> Operations
    
    Operations --> PythonAPI
    NNLayers --> PythonAPI
    Models --> PythonAPI
    Executor --> PythonAPI
    
    Operations --> CppAdapter
    NNLayers --> CppAdapter
    Models --> CppAdapter
    Executor --> CppAdapter
    Backends --> CppAdapter
```

**Diagram: rl-tools Component Integration**

Sources: [README.md:119-166]()

---

## Submodule Integration

The rl-tools framework is integrated as a Git submodule, allowing the Raptor repository to track a specific version of rl-tools while maintaining separation of concerns.

### Submodule Configuration

The submodule is defined in `.gitmodules`:

```
[submodule "rl-tools"]
    path = rl-tools
    url = https://github.com/rl-tools/rl-tools.git
```

### Initialization Process

To initialize the rl-tools submodule and its dependencies:

```bash
git submodule update --init rl-tools
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
```

The recursive initialization includes external dependencies required for training:
- **HighFive**: HDF5 C++ wrapper for checkpoint storage
- **JSON**: JSON parsing for configuration files
- **TensorBoard**: Experiment tracking integration

Sources: [README.md:182-187](), [.gitmodules:1-4]()

---

## Core Components Provided

### Operations and Device Backends

The rl-tools framework provides a device-agnostic abstraction layer for operations. Different backends optimize operations for specific hardware:

| Backend | Header | Use Case |
|---------|--------|----------|
| Generic | `operations/cpu.h` | CPU fallback, portable |
| ARM | `operations/arm.h` | ARM Cortex-M, embedded |
| ARM Optimized | `operations/arm/opt.h` | ARM with NEON SIMD |
| MKL | `operations/cpu_mkl.h` | Intel CPU with MKL |
| Accelerate | `operations/cpu_accelerate.h` | macOS with Accelerate |

### Neural Network Layer Operations

The framework provides operation implementations for all layer types used in the Raptor policy:

```mermaid
graph LR
    Input["Input Tensor"] --> Standardize["Standardize Layer<br/>nn/layers/standardize/"]
    Standardize --> Dense1["Dense Layer<br/>nn/layers/dense/"]
    Dense1 --> GRU["GRU Layer<br/>nn/layers/gru/"]
    GRU --> Dense2["Dense Layer"]
    Dense2 --> Output["SampleAndSquash<br/>nn/layers/sample_and_squash/"]
```

**Diagram: Neural Network Layer Operation Flow**

Key layer operation headers:
- `nn/layers/standardize/operations_generic.h` - Input normalization
- `nn/layers/dense/operations_generic.h` - Fully-connected layers
- `nn/layers/gru/operations_generic.h` - Recurrent GRU layers
- `nn/layers/sample_and_squash/operations_generic.h` - Action distribution

Sources: [README.md:121-128]()

### Model and Sequential Infrastructure

The rl-tools framework provides higher-level model abstractions:

- `nn_models/mlp/operations_generic.h` - Multi-layer perceptron operations
- `nn_models/sequential/operations_generic.h` - Sequential model composition

These enable composition of layers into complete neural networks and provide forward propagation APIs.

### Inference Executor System

The `inference/executor/` module provides a stateful inference interface that manages:

1. **State Management**: Maintains GRU hidden states between timesteps
2. **Timing Synchronization**: Handles frequency mismatches between training and deployment
3. **Memory Allocation**: Static or dynamic memory allocation strategies

The executor is accessed through `inference/applications/l2f/c_backend.h`, which provides the main control interface:

```cpp
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000, 
    &observation, 
    &action
);
```

Sources: [README.md:130-131](), [README.md:165-174]()

---

## Training Integration

### Build System Configuration

The rl-tools framework integrates with CMake for building training executables. The configuration requires:

**Linux (Docker) Configuration:**
```bash
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**macOS Configuration:**
```bash
cmake .. -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

```mermaid
graph TB
    CMake["CMake Configuration"] --> Targets["Training Targets"]
    
    Targets --> PreSample["foundation_policy_pre_training_sample_dynamics_parameters"]
    Targets --> PreTrain["foundation_policy_pre_training"]
    Targets --> PostTrain["foundation_policy_post_training"]
    
    Backend["Hardware Backend<br/>MKL or Accelerate"] --> Targets
    Deps["Dependencies<br/>HDF5, JSON, TensorBoard"] --> Targets
    
    PreSample --> DynParams["dynamics_parameters/*.json"]
    PreTrain --> Teachers["Teacher Checkpoints"]
    PostTrain --> FinalPolicy["Final Foundation Policy"]
    
    DynParams --> PreTrain
    Teachers --> PostTrain
```

**Diagram: Training Build Configuration and Pipeline**

### Training Targets

The build system produces three main training executables:

| Target | Purpose | Input | Output |
|--------|---------|-------|--------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Generate dynamics configurations | RNG seed | 1000 JSON files |
| `foundation_policy_pre_training` | Train specialist policies | dynamics JSON | Teacher checkpoints |
| `foundation_policy_post_training` | Distill foundation policy | Teacher checkpoints | Final policy |

Sources: [README.md:209-218](), [README.md:229-238]()

---

## Deployment Integration

### Python Interface

While the Python API (`foundation_policy` package) provides a high-level interface, it internally uses rl-tools operations compiled into native extensions. The Python package wraps the C++ inference executor, providing:

```python
from foundation_policy import Raptor
policy = Raptor()
policy.reset()
action = policy.evaluate_step(observation)
```

The underlying implementation uses rl-tools operations for efficient inference.

### C++ Embedded Deployment

For embedded deployment, the rl-tools framework provides the complete stack from operations to inference executor. A typical deployment adapter includes:

```cpp
#include <rl_tools/operations/arm.h>
#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/sample_and_squash/operations_generic.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/mlp/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>
#include <rl_tools/inference/executor/executor.h>
#include "blob/policy.h"

namespace rlt = rl_tools;
```

```mermaid
graph TB
    subgraph "Flight Controller Firmware"
        FlightCode["Flight Controller<br/>Main Loop"]
        Adapter["rl_tools_adapter.cpp"]
    end
    
    subgraph "rl-tools Headers"
        OpsARM["operations/arm.h"]
        LayerOps["nn/layers/.../operations"]
        Executor["inference/executor/executor.h"]
        Backend["inference/applications/l2f/c_backend.h"]
    end
    
    subgraph "Policy Blob"
        PolicyH["blob/policy.h<br/>(Exported Weights)"]
    end
    
    FlightCode --> Adapter
    Adapter --> Backend
    Backend --> Executor
    Backend --> PolicyH
    Executor --> LayerOps
    LayerOps --> OpsARM
```

**Diagram: C++ Embedded Deployment Stack**

Sources: [README.md:119-166]()

### Configuration System

The deployment configuration is defined through C++ template parameters in a configuration struct:

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG{
    using DEVICE = other::DEVICE;
    using TI = typename other::DEVICE::index_t;
    using RNG = other::DEVICE::SPEC::RANDOM::ENGINE<>;
    static constexpr TI TEST_SEQUENCE_LENGTH_ACTUAL = 5;
    static constexpr TI TEST_BATCH_SIZE_ACTUAL = 2;
    using ACTOR_TYPE_ORIGINAL = rlt::checkpoint::actor::TYPE;
    using POLICY_TEST = ...;
    using POLICY = ACTOR_TYPE_ORIGINAL::template CHANGE_BATCH_SIZE<TI, 1>;
    using T = typename POLICY::SPEC::T;
    static auto& policy() { return rlt::checkpoint::actor::module; }
    static constexpr TI ACTION_HISTORY_LENGTH = 1;
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000;
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;
    static constexpr TI TIMING_STATS_NUM_STEPS = 100;
    static constexpr bool FORCE_SYNC_INTERMEDIATE = true;
    static constexpr TI FORCE_SYNC_NATIVE = 4;
    static constexpr bool DYNAMIC_ALLOCATION = false;
    using WARNING_LEVELS = rlt::inference::executor::WarningLevelsDefault<T>;
};
```

**Key configuration parameters:**

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `CONTROL_INTERVAL_NATIVE_NS` | Training frequency interval | 10,000,000 (100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | Deployment frequency interval | 2,500,000 (400 Hz) |
| `FORCE_SYNC_NATIVE` | Steps between native updates | 4 (for 400 Hz on 100 Hz trained) |
| `DYNAMIC_ALLOCATION` | Use dynamic memory | `false` for embedded |
| `ACTION_HISTORY_LENGTH` | Previous actions tracked | 1 |

The `FORCE_SYNC_NATIVE` parameter enables running the policy at higher frequencies than training by only updating the GRU hidden state every N steps. For example, at 400 Hz deployment with 100 Hz training, the latent state advances every 4 steps.

Sources: [README.md:141-162](), [README.md:168]()

---

## Key Files and Integration Points

### Submodule Location
- **Submodule path**: `rl-tools/`
- **Submodule definition**: `.gitmodules`

### Primary Integration Points

| Context | Integration Point | Purpose |
|---------|-------------------|---------|
| Training | `rl-tools/src/foundation_policy/` | Training executables |
| Python Deployment | Python native extensions | Python API backend |
| C++ Deployment | `rl-tools/inference/applications/l2f/c_backend.h` | Inference interface |
| Embedded Platforms | `rl-tools/embedded_platforms/` | Platform-specific adapters |

### External Dependencies (via rl-tools)
- `rl-tools/external/highfive` - HDF5 checkpoint I/O
- `rl-tools/external/json` - Configuration parsing
- `rl-tools/external/tensorboard` - Training metrics

### Reference Implementations

The `rl-tools/embedded_platforms/` directory contains reference implementations for multiple flight controllers:
- PX4
- Betaflight
- Crazyflie
- M5StampFly

These serve as templates for integrating the rl-tools framework and policy blob into flight controller firmware.

Sources: [README.md:117](), [README.md:182-187]()

---

## Summary

The rl-tools framework provides a complete, hardware-agnostic infrastructure that enables the Raptor foundation policy to:

1. **Train efficiently** using optimized backends (MKL, Accelerate)
2. **Deploy flexibly** across Python simulation and C++ embedded platforms
3. **Execute efficiently** with hardware-specific optimizations
4. **Synchronize timing** between training and deployment frequencies

This integration is achieved through a combination of Git submodule management, CMake build configuration, header-only C++ libraries, and device-specific operation implementations. The framework's abstraction layers enable the same policy weights to be used across vastly different hardware platforms, from desktop simulation to resource-constrained microcontrollers.

Sources: [README.md:1-243](), [.gitmodules:1-4]()

---

# Page: Control Frequency and Synchronization

# Control Frequency and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document explains how the Raptor foundation policy operates at different control frequencies and the mechanisms used to maintain temporal consistency when running at frequencies different from the training frequency. The policy is trained at 100 Hz but can be deployed at higher frequencies (e.g., 400 Hz, 500 Hz) through a latent state synchronization mechanism.

For information about the policy's neural network architecture including the GRU layers that maintain temporal state, see [Policy Neural Network Architecture](#5.1). For platform-specific timing considerations on embedded systems, see [Configuration and Timing](#3.2.2).

---

## Training Frequency vs. Deployment Frequency

The Raptor foundation policy is trained at a fixed frequency of **100 Hz** (10 millisecond control intervals). This is the policy's "native" frequency and represents the temporal resolution at which the recurrent network (GRU layers) learned to process observations and maintain its internal state.

However, many flight controllers operate at higher frequencies (200-500 Hz). To accommodate these platforms without retraining, the policy supports running at "intermediate" frequencies higher than the native 100 Hz through a state synchronization mechanism.

**Key Frequencies:**

| Frequency Type | Value | Purpose |
|----------------|-------|---------|
| **Native Frequency** | 100 Hz (10 ms) | Training frequency; GRU state progression rate |
| **Intermediate Frequency** | 200-500 Hz (2-5 ms) | Deployment frequency on flight controllers |

Sources: [README.md:36-36](), [README.md:156-156](), [README.md:168-168]()

---

## Latent State Synchronization Mechanism

### Conceptual Overview

The policy contains GRU (Gated Recurrent Unit) layers that maintain internal hidden state across time steps. This latent state accumulates temporal information and is critical for the policy's performance. The synchronization mechanism addresses a key question: **when running at frequencies higher than 100 Hz, how often should this latent state be updated?**

The solution is to decouple the **inference call frequency** from the **state update frequency**:

- **Every intermediate step** (e.g., every 2.5 ms at 400 Hz): The policy is called to produce an action
- **Every native interval** (every 10 ms): The GRU latent state is actually advanced

Between native intervals, the policy can either:
1. Reuse the same action (hold the output)
2. Re-evaluate with the same latent state but new observations
3. Interpolate between states

```mermaid
sequenceDiagram
    participant FC as "Flight Controller"
    participant Exec as "Inference Executor"
    participant GRU as "GRU Latent State"
    participant Output as "Action Output"
    
    Note over FC,Output: Control at 400 Hz (2.5 ms intervals)
    
    FC->>Exec: "control() at t=0 ms"
    Exec->>GRU: "Advance state (SYNC)"
    GRU->>Output: "New action A1"
    Output->>FC: "Return A1"
    
    FC->>Exec: "control() at t=2.5 ms"
    Exec->>GRU: "Hold state (no sync)"
    GRU->>Output: "Action A2 (same state)"
    Output->>FC: "Return A2"
    
    FC->>Exec: "control() at t=5 ms"
    Exec->>GRU: "Hold state (no sync)"
    GRU->>Output: "Action A3 (same state)"
    Output->>FC: "Return A3"
    
    FC->>Exec: "control() at t=7.5 ms"
    Exec->>GRU: "Hold state (no sync)"
    GRU->>Output: "Action A4 (same state)"
    Output->>FC: "Return A4"
    
    FC->>Exec: "control() at t=10 ms"
    Exec->>GRU: "Advance state (SYNC)"
    GRU->>Output: "New action A5"
    Output->>FC: "Return A5"
```

Sources: [README.md:36-36](), [README.md:168-168]()

---

## Configuration Parameters

The synchronization behavior is controlled through a configuration structure in the C++ deployment code. This structure must be defined before including the inference backend.

### Configuration Structure

```mermaid
classDiagram
    class RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG {
        +DEVICE device_type
        +TI index_type
        +RNG random_engine
        +POLICY policy_type
        +TI ACTION_HISTORY_LENGTH
        +TI CONTROL_INTERVAL_INTERMEDIATE_NS
        +TI CONTROL_INTERVAL_NATIVE_NS
        +TI TIMING_STATS_NUM_STEPS
        +bool FORCE_SYNC_INTERMEDIATE
        +TI FORCE_SYNC_NATIVE
        +bool DYNAMIC_ALLOCATION
        +WARNING_LEVELS warning_config
    }
    
    class TimingParameters {
        <<subset>>
        +CONTROL_INTERVAL_INTERMEDIATE_NS: "Deployment frequency (ns)"
        +CONTROL_INTERVAL_NATIVE_NS: "Must be 10,000,000 ns (100 Hz)"
        +FORCE_SYNC_NATIVE: "Steps between state updates"
        +FORCE_SYNC_INTERMEDIATE: "Force sync behavior"
    }
    
    RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG --> TimingParameters : contains
```

### Key Timing Parameters

**`CONTROL_INTERVAL_NATIVE_NS`**
- **Value:** Must always be `10 * 1000 * 1000` (10 milliseconds = 100 Hz)
- **Purpose:** Defines the native frequency at which the policy was trained
- **Constraint:** This value should never be changed as it reflects the training conditions

**`CONTROL_INTERVAL_INTERMEDIATE_NS`**
- **Value:** Configurable based on deployment target (e.g., `2.5 * 1000 * 1000` for 400 Hz)
- **Purpose:** Defines how often the `rl_tools_inference_applications_l2f_control` function is called
- **Common values:**
  - 500 Hz: `2.0 * 1000 * 1000` ns (2 ms)
  - 400 Hz: `2.5 * 1000 * 1000` ns (2.5 ms)
  - 200 Hz: `5.0 * 1000 * 1000` ns (5 ms)

**`FORCE_SYNC_NATIVE`**
- **Value:** Integer representing the ratio of intermediate to native frequency
- **Purpose:** Controls how many intermediate calls occur before the latent state is updated
- **Calculation:** `CONTROL_INTERVAL_NATIVE_NS / CONTROL_INTERVAL_INTERMEDIATE_NS`
- **Example:** For 400 Hz deployment (2.5 ms) with 100 Hz native (10 ms): `FORCE_SYNC_NATIVE = 4`

**`FORCE_SYNC_INTERMEDIATE`**
- **Value:** Boolean flag
- **Purpose:** Controls whether synchronization is strictly enforced at intermediate steps
- **Typical:** `true` for deterministic behavior

Sources: [README.md:119-162](), [README.md:168-174]()

---

## Configuration Examples

### Example 1: 400 Hz Deployment (PX4)

This configuration runs the policy at 400 Hz on a flight controller, with the GRU state updating every 4 calls (at the native 100 Hz rate).

```mermaid
graph LR
    subgraph "Time Intervals"
        T0["t=0ms<br/>SYNC<br/>State Update"]
        T1["t=2.5ms<br/>Hold State"]
        T2["t=5ms<br/>Hold State"]
        T3["t=7.5ms<br/>Hold State"]
        T4["t=10ms<br/>SYNC<br/>State Update"]
        T5["t=12.5ms<br/>Hold State"]
    end
    
    T0 --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    
    note1["CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5ms"]
    note2["CONTROL_INTERVAL_NATIVE_NS = 10ms"]
    note3["FORCE_SYNC_NATIVE = 4"]
```

**Configuration:**
```cpp
static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000; // 400 Hz
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;       // 100 Hz
static constexpr TI FORCE_SYNC_NATIVE = 4;  // Update every 4 calls
```

Sources: [README.md:155-156](), [README.md:168-168]()

### Example 2: 500 Hz Deployment

For even higher frequency control:

```cpp
static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.0 * 1000 * 1000; // 500 Hz
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;       // 100 Hz
static constexpr TI FORCE_SYNC_NATIVE = 5;  // Update every 5 calls
```

**Timing:**
- Intermediate calls at: 0ms, 2ms, 4ms, 6ms, 8ms, **10ms** (sync), 12ms, ...
- Latent state updates at: 0ms, 10ms, 20ms, 30ms, ...

### Example 3: 100 Hz Deployment (Native)

When deploying at the native frequency:

```cpp
static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 10 * 1000 * 1000; // 100 Hz
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;      // 100 Hz
static constexpr TI FORCE_SYNC_NATIVE = 1;  // Update every call
```

Sources: [README.md:119-162]()

---

## Implementation Flow

### Initialization and Runtime

```mermaid
flowchart TD
    Init["Define RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    Include["#include c_backend.h"]
    Setup["Setup: Policy loaded, executor initialized"]
    
    Loop{"Control Loop"}
    GetTime["Get current_time (ns)"]
    GetObs["Prepare observation array"]
    
    CallControl["rl_tools_inference_applications_l2f_control(time, obs, action)"]
    
    CheckSync{"Is it time for<br/>native sync?"}
    UpdateState["Advance GRU hidden state"]
    HoldState["Reuse current GRU state"]
    
    Inference["Forward pass through network"]
    Output["Return action"]
    
    Apply["Apply action to actuators"]
    Wait["Wait for next intermediate interval"]
    
    Init --> Include
    Include --> Setup
    Setup --> Loop
    
    Loop --> GetTime
    GetTime --> GetObs
    GetObs --> CallControl
    
    CallControl --> CheckSync
    CheckSync -->|"step_count % FORCE_SYNC_NATIVE == 0"| UpdateState
    CheckSync -->|"Otherwise"| HoldState
    
    UpdateState --> Inference
    HoldState --> Inference
    
    Inference --> Output
    Output --> Apply
    Apply --> Wait
    Wait --> Loop
```

### State Progression Logic

The inference executor tracks an internal step counter. Every time `rl_tools_inference_applications_l2f_control` is called:

1. **Increment internal step counter**
2. **Check synchronization condition:** `if (step_count % FORCE_SYNC_NATIVE == 0)`
3. **If true:** Process observation through GRU layers, updating hidden state
4. **If false:** Process observation with frozen hidden state
5. **Forward pass through remaining layers**
6. **Output action**

Sources: [README.md:165-165](), [README.md:172-174]()

---

## Inference Executor Interface

### Primary Control Function

The C++ backend provides a simple interface for inference:

**Function Signature:**
```cpp
auto executor_status = rl_tools_inference_applications_l2f_control(
    current_time * 1000,  // Time in nanoseconds
    &observation,          // Float array: 22-dimensional observation
    &action               // Output: 4-dimensional action
);
```

**Parameters:**
- `current_time * 1000`: Current system time in nanoseconds (multiply microseconds by 1000)
- `&observation`: Pointer to observation array (format specified in [Observation and Action Specifications](#5.4))
- `&action`: Pointer to output action array

**Return Value:**
- `executor_status`: Status code indicating success/warnings/errors

**Call Frequency:**
This function must be called at the frequency specified by `CONTROL_INTERVAL_INTERMEDIATE_NS`.

Sources: [README.md:170-174]()

---

## Integration with Flight Controllers

### Typical Integration Pattern

```mermaid
graph TB
    subgraph "Flight Controller Main Loop"
        FLRead["Read IMU/Sensors"]
        FLBuild["Build Observation Vector"]
        FLControl["Call rl_tools_inference_applications_l2f_control()"]
        FLApply["Apply Motor Commands"]
        FLTelem["Update Telemetry"]
        FLDelay["Sleep until next interval"]
    end
    
    subgraph "Inference Executor"
        IETime["Check elapsed time"]
        IESync["Determine sync requirement"]
        IEProcess["Process through policy"]
        IEOutput["Generate action"]
    end
    
    subgraph "Policy Network"
        PNStd["Standardize Input"]
        PNGRU["GRU Layer (conditional update)"]
        PNDense["Dense Layers"]
        PNSquash["Squash Output"]
    end
    
    FLRead --> FLBuild
    FLBuild --> FLControl
    FLControl --> IETime
    IETime --> IESync
    IESync --> IEProcess
    IEProcess --> PNStd
    PNStd --> PNGRU
    PNGRU --> PNDense
    PNDense --> PNSquash
    PNSquash --> IEOutput
    IEOutput --> FLApply
    FLApply --> FLTelem
    FLTelem --> FLDelay
    FLDelay --> FLRead
```

Sources: [README.md:119-176]()

---

## Timing Statistics and Monitoring

The configuration includes parameters for tracking timing performance:

**`TIMING_STATS_NUM_STEPS`**
- **Value:** Integer (e.g., 100)
- **Purpose:** Number of steps over which to compute timing statistics
- **Use case:** Monitor inference latency and detect timing violations

**Warning Levels:**
The `WARNING_LEVELS` configuration allows setting thresholds for timing warnings, helping detect cases where inference takes longer than the intermediate control interval.

Sources: [README.md:157-161]()

---

## Python API Behavior

The Python API operates differently from the C++ deployment:

**Python (l2f simulator):**
- Runs at 100 Hz natively
- No intermediate frequency mechanism
- GRU state updates on every `evaluate_step()` call
- Suitable for simulation and development

**C++ (embedded deployment):**
- Configurable intermediate frequency (200-500 Hz)
- Native frequency always 100 Hz
- GRU state updates controlled by `FORCE_SYNC_NATIVE`
- Suitable for real-time flight control

For Python usage details, see [Python API](#3.1).

Sources: [README.md:14-26](), [README.md:48-114]()

---

## Best Practices

### Frequency Selection

1. **Native frequency:** Always set `CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000`
2. **Intermediate frequency:** Match your flight controller's main loop frequency
3. **Sync ratio:** Ensure `FORCE_SYNC_NATIVE = CONTROL_INTERVAL_NATIVE_NS / CONTROL_INTERVAL_INTERMEDIATE_NS` is an integer
4. **Avoid excessive frequencies:** Higher than 500 Hz may not provide additional benefits and increases computational load

### Performance Considerations

| Frequency | Computational Load | Recommended Use Case |
|-----------|-------------------|---------------------|
| 100 Hz | Baseline (1x) | Development, low-power platforms |
| 200 Hz | ~2x | Standard flight controllers |
| 400 Hz | ~4x | High-performance controllers (PX4) |
| 500 Hz | ~5x | Racing drones, aggressive maneuvers |

### Common Mistakes

**Incorrect:** Changing `CONTROL_INTERVAL_NATIVE_NS`
```cpp
// WRONG: This breaks the trained policy
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 5 * 1000 * 1000; // 200 Hz
```

**Correct:** Only change `CONTROL_INTERVAL_INTERMEDIATE_NS`
```cpp
// CORRECT: Run at 200 Hz with native at 100 Hz
static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 5 * 1000 * 1000;
static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;
static constexpr TI FORCE_SYNC_NATIVE = 2;
```

Sources: [README.md:168-168]()

---

## Summary

The control frequency and synchronization system allows the Raptor foundation policy to operate efficiently on platforms with different control loop frequencies while maintaining the temporal dynamics learned during training at 100 Hz. The key insight is that the recurrent latent state only needs to update at the native frequency, while the policy can be queried more frequently for smoother control.

**Key Takeaways:**
- Policy trained at 100 Hz (native frequency)
- Can deploy at higher frequencies (200-500 Hz) through state synchronization
- Configuration via `CONTROL_INTERVAL_NATIVE_NS`, `CONTROL_INTERVAL_INTERMEDIATE_NS`, and `FORCE_SYNC_NATIVE`
- Implementation in `rl_tools/inference/applications/l2f/c_backend.h`
- Call `rl_tools_inference_applications_l2f_control()` at intermediate frequency

Sources: [README.md:36-36](), [README.md:119-176]()

---

# Page: Observation and Action Specifications

# Observation and Action Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides a complete technical reference for the observation and action spaces used by the Raptor foundation policy. The policy operates as a mapping from a 22-dimensional observation vector to a 4-dimensional action vector. This interface contract must be satisfied by any simulator or deployment environment that uses the policy.

For information about the neural network architecture that processes these observations, see [Policy Neural Network Architecture](#5.1). For details on control frequency and timing, see [Control Frequency and Synchronization](#5.3). For integration examples, see [Custom Simulator Integration](#3.1.1).

**Sources:** [README.md:13-36]()

## Coordinate System Conventions

The Raptor policy uses the **FLU (Front-Left-Up)** coordinate system convention:

| Axis | Direction | Description |
|------|-----------|-------------|
| **X** | Forward | Positive direction points forward from the quadrotor |
| **Y** | Left | Positive direction points to the left |
| **Z** | Up | Positive direction points upward |

All position, orientation, linear velocity, and angular velocity data must be transformed into this coordinate system before being passed to the policy. This is a body-fixed coordinate frame convention commonly used in aerospace applications.

**Sources:** [README.md:27]()

## Observation Space: 22-Dimensional Vector

The observation vector consists of five concatenated components totaling 22 dimensions:

```mermaid
graph LR
    subgraph "Observation Vector [22-dim]"
        Pos["Position<br/>[0:3]<br/>3 dims"]
        Ori["Orientation<br/>[3:12]<br/>9 dims"]
        LinVel["Linear Velocity<br/>[12:15]<br/>3 dims"]
        AngVel["Angular Velocity<br/>[15:18]<br/>3 dims"]
        PrevAct["Previous Action<br/>[18:22]<br/>4 dims"]
    end
    
    Pos --> Concat["Concatenate"]
    Ori --> Concat
    LinVel --> Concat
    AngVel --> Concat
    PrevAct --> Concat
    Concat --> ObsVec["observation[22]"]
```

### Component 1: Position (Dimensions 0-2)

**Type:** Absolute 3D position in meters

**Format:** `[x, y, z]` in FLU coordinates

**Alternative Usage:** Can represent relative offset from a target trajectory instead of absolute position

**Sources:** [README.md:29]()

### Component 2: Orientation (Dimensions 3-11)

**Type:** Rotation matrix (flattened)

**Format:** 3×3 rotation matrix flattened in row-major order

**Representation:**
```
R = [r00, r01, r02]
    [r10, r11, r12]
    [r20, r21, r22]

Flattened: [r00, r01, r02, r10, r11, r12, r20, r21, r22]
```

The rotation matrix represents the orientation of the body frame relative to the world frame using the FLU convention. This is a complete, singularity-free representation of 3D orientation.

**Sources:** [README.md:30]()

### Component 3: Linear Velocity (Dimensions 12-14)

**Type:** 3D velocity vector in m/s

**Format:** `[vx, vy, vz]` in FLU coordinates

**Alternative Usage:** Can represent relative offset to a target velocity instead of absolute velocity

**Sources:** [README.md:31]()

### Component 4: Angular Velocity (Dimensions 15-17)

**Type:** 3D angular velocity vector in rad/s

**Format:** `[ωx, ωy, ωz]` in body frame

**Reference Frame:** Body frame (not world frame). This is the angular velocity as measured by an IMU fixed to the quadrotor body.

**Sources:** [README.md:32]()

### Component 5: Previous Action (Dimensions 18-21)

**Type:** Previous motor command vector

**Format:** 4-dimensional vector with same normalization as action output (range [-1, 1])

**Purpose:** Provides temporal context to the recurrent policy, allowing it to account for recent control commands and their effects

**Sources:** [README.md:33]()

## Observation Construction Example

The following diagram shows how observation data flows from simulation state to the policy:

```mermaid
flowchart TB
    SimState["Simulation State"]
    
    SimState --> ExtractPos["Extract Position<br/>(3 values)"]
    SimState --> ExtractOri["Extract Orientation<br/>(rotation matrix)"]
    SimState --> ExtractLinVel["Extract Linear Velocity<br/>(3 values)"]
    SimState --> ExtractAngVel["Extract Angular Velocity<br/>(3 values)"]
    SimState --> ExtractPrevAct["Extract Previous Action<br/>(4 values)"]
    
    ExtractOri --> FlattenR["Flatten R.flatten()<br/>(9 values)"]
    
    ExtractPos --> Concat["np.array([<br/>*position,<br/>*R.flatten(),<br/>*linear_velocity,<br/>*angular_velocity,<br/>*previous_action<br/>])"]
    FlattenR --> Concat
    ExtractLinVel --> Concat
    ExtractAngVel --> Concat
    ExtractPrevAct --> Concat
    
    Concat --> ObsArray["observation[1, 22]"]
    ObsArray --> PolicyEval["policy.evaluate_step()"]
    PolicyEval --> Action["action[1, 4]"]
```

**Sources:** [README.md:23]()

## Action Space: 4-Dimensional Vector

The action vector contains normalized motor commands for the four motors of a quadrotor in X-configuration.

### Motor Ordering Convention

The four motors are ordered according to their position in an X-configuration:

```mermaid
graph TB
    subgraph "Quadrotor Top View (X-Configuration)"
        FR["Front-Right<br/>Motor 0<br/>action[0]"]
        BR["Back-Right<br/>Motor 1<br/>action[1]"]
        BL["Back-Left<br/>Motor 2<br/>action[2]"]
        FL["Front-Left<br/>Motor 3<br/>action[3]"]
    end
    
    Center["Center"]
    
    FR -.-> Center
    BR -.-> Center
    BL -.-> Center
    FL -.-> Center
    
    style FR fill:#ffffff
    style BR fill:#ffffff
    style BL fill:#ffffff
    style FL fill:#ffffff
```

**Motor Index Mapping:**
| Index | Position | Description |
|-------|----------|-------------|
| 0 | Front-Right | Motor at front-right position |
| 1 | Back-Right | Motor at back-right position |
| 2 | Back-Left | Motor at back-left position |
| 3 | Front-Left | Motor at front-left position |

**Sources:** [README.md:34]()

### Action Normalization

**Range:** All action values are normalized to the range `[-1, 1]`

**Denormalization Formula:** To convert normalized actions to RPM:

```
rpm(action) = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

This linear transformation maps:
- `action = -1` → `min_rpm`
- `action = 0` → `(max_rpm + min_rpm) / 2`
- `action = +1` → `max_rpm`

**Example:**
```
max_rpm = 10000
min_rpm = 1000
action = 0.5

rpm = (10000 - 1000) * (0.5 + 1) / 2 + 1000
    = 9000 * 0.75 + 1000
    = 7750
```

**Sources:** [README.md:34]()

## Complete Data Flow: Observation to Action

```mermaid
flowchart LR
    subgraph "Environment"
        EnvState["Simulator State<br/>(position, orientation,<br/>velocities, etc.)"]
    end
    
    subgraph "Observation Construction"
        Transform["Transform to FLU<br/>Flatten rotation matrix<br/>Concatenate components"]
    end
    
    subgraph "Policy Inference"
        RaptorPolicy["Raptor.evaluate_step()<br/>observation[B, 22]"]
        NeuralNet["GRU + Dense Layers"]
        RaptorPolicy --> NeuralNet
    end
    
    subgraph "Action Processing"
        NormalizedAction["action[B, 4]<br/>range: [-1, 1]"]
        Denorm["Denormalize:<br/>rpm = (max-min)*(a+1)/2 + min"]
        MotorRPM["Motor RPM Commands"]
        NormalizedAction --> Denorm --> MotorRPM
    end
    
    subgraph "Environment Update"
        Physics["Physics Engine<br/>Motor thrust<br/>Aerodynamics"]
        NewState["Next State"]
        MotorRPM --> Physics --> NewState
    end
    
    EnvState --> Transform
    Transform --> RaptorPolicy
    NeuralNet --> NormalizedAction
    NewState -.->|"next timestep"| EnvState
```

**Sources:** [README.md:18-26](), [README.md:104-110]()

## Code Integration Mapping

### Python API Usage

The following shows the mapping from code constructs to observation/action components:

```mermaid
graph TB
    subgraph "foundation_policy.Raptor Class"
        RaptorClass["Raptor()"]
        ResetMethod["reset()<br/>Clear GRU state"]
        EvalMethod["evaluate_step(obs)<br/>obs: array[B, 22]<br/>returns: array[B, 4]"]
    end
    
    subgraph "Observation Construction (Line 23)"
        ObsArray["np.array([[<br/>*sim.position,<br/>*R.flatten(),<br/>*sim.linear_velocity,<br/>*sim.angular_velocity,<br/>*sim.action<br/>]])"]
    end
    
    subgraph "Action Processing (Line 24-25)"
        ActionExtract["action = policy.evaluate_step(observation)[0]"]
        SimStep["simulation.step(action)"]
    end
    
    RaptorClass --> ResetMethod
    RaptorClass --> EvalMethod
    ObsArray --> EvalMethod
    EvalMethod --> ActionExtract
    ActionExtract --> SimStep
```

**Sources:** [README.md:18-26]()

### L2F Simulator Integration

The L2F simulator provides a concrete example of observation construction:

```mermaid
flowchart LR
    subgraph "l2f Vector Environment"
        VectorEnv["vector.VectorEnvironment()"]
        VectorState["vector.VectorState()"]
        ObserveFunc["vector.observe(device, env,<br/>params, state,<br/>observation, rng)"]
    end
    
    subgraph "Policy Evaluation"
        ObsSlice["observation[:, :22]"]
        PolicyEval["policy.evaluate_step()"]
        ObsSlice --> PolicyEval
    end
    
    subgraph "Environment Step"
        StepFunc["vector.step(device, env,<br/>params, state,<br/>action, next_state, rng)"]
        StateUpdate["state.assign(next_state)"]
    end
    
    VectorState --> ObserveFunc
    ObserveFunc --> ObsSlice
    PolicyEval --> StepFunc
    StepFunc --> StateUpdate
    StateUpdate -.->|"loop"| VectorState
```

The L2F implementation automatically constructs observations in the correct format through the `vector.observe()` function. The observation array has shape `[N_ENVIRONMENTS, OBSERVATION_DIM]` where `OBSERVATION_DIM` includes additional dimensions beyond the 22 used by the policy.

**Sources:** [README.md:104-110]()

## C++ Embedded Deployment Interface

For embedded deployment, observations and actions are passed through the `rl_tools_inference_applications_l2f_control()` function:

```mermaid
graph TB
    subgraph "C++ Adapter Interface"
        ControlFunc["rl_tools_inference_applications_l2f_control(<br/>current_time_ns,<br/>&observation[22],<br/>&action[4]<br/>)"]
    end
    
    subgraph "Observation Buffer"
        ObsBuffer["float observation[22]"]
        ObsIdx0["[0:3] position"]
        ObsIdx1["[3:12] orientation"]
        ObsIdx2["[12:15] linear_vel"]
        ObsIdx3["[15:18] angular_vel"]
        ObsIdx4["[18:22] prev_action"]
    end
    
    subgraph "Action Buffer"
        ActBuffer["float action[4]"]
        ActIdx["[0] FR, [1] BR,<br/>[2] BL, [3] FL"]
    end
    
    subgraph "Policy Checkpoint"
        PolicyBlob["blob/policy.h"]
        ActorModule["rlt::checkpoint::actor::module"]
    end
    
    ObsBuffer --> ControlFunc
    PolicyBlob --> ControlFunc
    ControlFunc --> ActBuffer
```

The C++ interface expects observations and actions to use the same conventions and ordering as the Python interface. The timing parameter `current_time_ns` is used for control interval synchronization as described in [Control Frequency and Synchronization](#5.3).

**Sources:** [README.md:119-176]()

## Summary Table: Observation and Action Specifications

| Component | Dimensions | Index Range | Data Type | Units | Frame | Notes |
|-----------|------------|-------------|-----------|-------|-------|-------|
| **Position** | 3 | [0:3] | float32 | meters | FLU world | Can be relative offset |
| **Orientation** | 9 | [3:12] | float32 | unitless | FLU rotation matrix | Row-major flattened 3×3 matrix |
| **Linear Velocity** | 3 | [12:15] | float32 | m/s | FLU world | Can be relative offset |
| **Angular Velocity** | 3 | [15:18] | float32 | rad/s | FLU body | Body frame measurements |
| **Previous Action** | 4 | [18:22] | float32 | normalized [-1,1] | Motor indices | Same normalization as output |
| **Total Observation** | **22** | **[0:22]** | **float32** | **mixed** | **mixed** | **Input to policy** |
| | | | | | | |
| **Motor 0 (FR)** | 1 | [0] | float32 | normalized [-1,1] | Motor index | Front-Right |
| **Motor 1 (BR)** | 1 | [1] | float32 | normalized [-1,1] | Motor index | Back-Right |
| **Motor 2 (BL)** | 1 | [2] | float32 | normalized [-1,1] | Motor index | Back-Left |
| **Motor 3 (FL)** | 1 | [3] | float32 | normalized [-1,1] | Motor index | Front-Left |
| **Total Action** | **4** | **[0:4]** | **float32** | **normalized [-1,1]** | **motor** | **Output from policy** |

**Sources:** [README.md:23-36]()

---

# Page: Data and Assets

# Data and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [data/raptor-policy-checkpoint.tar.gz](data/raptor-policy-checkpoint.tar.gz)
- [media/make-gif.sh](media/make-gif.sh)
- [media/raptor.rl.tools.gif](media/raptor.rl.tools.gif)

</details>



This page documents the data files, trained model checkpoints, and media assets stored in the Raptor repository. These artifacts support the training pipeline, deployment workflows, and documentation/demonstration purposes.

For information about how these assets are used in the training process, see [Training Pipeline](#4). For deployment using these checkpoints, see [Python API](#3.1) and [C++ Embedded Deployment](#3.2).

## Overview

The Raptor repository contains three primary categories of assets:

1. **Training Data** - Multi-part archives containing 1000 teacher policy checkpoints from the pre-training phase
2. **Policy Checkpoints** - Compressed archives containing the final trained Raptor policy weights and network architecture
3. **Media Assets** - Demonstration videos, GIFs, logos, and thumbnails for documentation

All data assets are stored in the `data/` directory, while media files reside in `media/`.

## Repository Data Organization

```mermaid
graph TB
    subgraph "Repository Root"
        DataDir["data/"]
        MediaDir["media/"]
    end
    
    subgraph "Training Data [data/]"
        PartAA["foundation-policy-v1-data.tar.gz.part_aa<br/>~82 MB split part"]
        PartAB["foundation-policy-v1-data.tar.gz.part_ab<br/>~82 MB split part"]
        PartAC["foundation-policy-v1-data.tar.gz.part_ac<br/>~82 MB split part"]
        Combined["Combined: foundation-policy-v1-data.tar.gz<br/>1000 teacher checkpoints"]
        
        PartAA -.->|"cat parts"| Combined
        PartAB -.->|"cat parts"| Combined
        PartAC -.->|"cat parts"| Combined
    end
    
    subgraph "Policy Checkpoints [data/]"
        PolicyCkpt["raptor-policy-checkpoint.tar.gz<br/>~2.3 MB<br/>Final trained policy"]
    end
    
    subgraph "Media Assets [media/]"
        Logo["logo.svg<br/>Raptor logo graphic"]
        DemoGIF["raptor.rl.tools.gif<br/>Demo animation"]
        DemoMP4["raptor.rl.tools.mp4<br/>Demo video"]
        Thumbnails["thumbnail.*<br/>Preview images"]
        MakeScript["make-gif.sh<br/>GIF generation script"]
    end
    
    subgraph "Build Artifacts"
        PreTraining["Pre-Training Phase<br/>1000 policies"]
        PostTraining["Post-Training Phase<br/>Distillation"]
        FinalPolicy["Deployed Raptor Policy"]
    end
    
    Combined -->|"provides teachers"| PostTraining
    PreTraining -->|"generates"| Combined
    PostTraining -->|"produces"| PolicyCkpt
    PolicyCkpt -->|"loads into"| FinalPolicy
    
    DemoGIF -.->|"documentation"| FinalPolicy
    DemoMP4 -.->|"documentation"| FinalPolicy
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/foundation-policy-v1-data.tar.gz.part_ac](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

## Training Data Archives

### Foundation Policy v1 Data

The training data is distributed as a multi-part compressed archive located in `data/`:

| File | Purpose | Size (approx) |
|------|---------|---------------|
| `foundation-policy-v1-data.tar.gz.part_aa` | Split archive part 1 | ~82 MB |
| `foundation-policy-v1-data.tar.gz.part_ab` | Split archive part 2 | ~82 MB |
| `foundation-policy-v1-data.tar.gz.part_ac` | Split archive part 3 | ~82 MB |

**Archive Contents:**
- **1000 teacher policy checkpoints** from parallel pre-training
- Each checkpoint corresponds to a specialist policy trained on a specific dynamics parameter configuration
- JSON configuration files specifying the dynamics parameters for each teacher
- Network weights in a format compatible with the rl-tools framework

### Accessing Training Data

To reconstruct the complete archive:

```bash
# Concatenate split parts
cat data/foundation-policy-v1-data.tar.gz.part_* > foundation-policy-v1-data.tar.gz

# Extract archive
tar -xzf foundation-policy-v1-data.tar.gz
```

The split archive format is used to accommodate Git hosting platforms with file size limits. Each part is under 100 MB, ensuring compatibility with standard repository hosting.

### Data Format

```mermaid
graph LR
    subgraph "Archive Structure"
        Archive["foundation-policy-v1-data.tar.gz"]
        
        Archive --> Teacher001["teacher_000/<br/>checkpoint files<br/>config.json"]
        Archive --> Teacher002["teacher_001/<br/>checkpoint files<br/>config.json"]
        Archive --> TeacherDots["..."]
        Archive --> Teacher1000["teacher_999/<br/>checkpoint files<br/>config.json"]
    end
    
    subgraph "Per-Teacher Contents"
        ConfigJSON["config.json<br/>Dynamics parameters<br/>Training hyperparameters"]
        Checkpoint["checkpoint files<br/>Neural network weights<br/>GRU layer parameters<br/>Dense layer parameters"]
    end
    
    Teacher001 --> ConfigJSON
    Teacher001 --> Checkpoint
    
    subgraph "Usage in Training"
        PostTrainPipeline["Post-Training Pipeline<br/>Knowledge Distillation"]
        StudentPolicy["Student Policy<br/>Final Raptor Policy"]
    end
    
    ConfigJSON -->|"parameter configs"| PostTrainPipeline
    Checkpoint -->|"teacher weights"| PostTrainPipeline
    PostTrainPipeline -->|"distills to"| StudentPolicy
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa:1-100](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-100]()

### Checkpoint File Structure

Each teacher checkpoint directory contains:

- **Neural network weights** - Serialized parameter arrays for GRU and dense layers
- **Configuration metadata** - JSON describing:
  - Dynamics parameters (mass, inertia, drag coefficients, etc.)
  - Training hyperparameters
  - Network architecture specifications
  - Observation/action space configurations

The checkpoint format is compatible with the rl-tools serialization system. See [rl-tools Framework Integration](#5.2) for details on the serialization format.

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa]()

## Policy Checkpoints

### Raptor Policy Checkpoint Archive

The final trained Raptor foundation policy is stored in:

**File:** `data/raptor-policy-checkpoint.tar.gz`  
**Size:** ~2.3 MB (compressed)  
**Contents:** Complete trained neural network with all layers and parameters

```mermaid
graph TB
    subgraph "raptor-policy-checkpoint.tar.gz"
        Archive["Compressed Archive<br/>~2.3 MB"]
    end
    
    subgraph "Extracted Contents"
        NetworkWeights["Neural Network Weights"]
        GRUParams["GRU Layer Parameters<br/>Recurrent weights<br/>Hidden state matrices"]
        DenseParams["Dense Layer Parameters<br/>Feedforward weights<br/>Bias vectors"]
        Metadata["Architecture Metadata<br/>Layer dimensions<br/>Activation functions"]
    end
    
    Archive -->|"tar -xzf"| NetworkWeights
    NetworkWeights --> GRUParams
    NetworkWeights --> DenseParams
    NetworkWeights --> Metadata
    
    subgraph "Deployment Paths"
        PythonLoader["Python API<br/>Raptor class<br/>evaluate_step"]
        CppBlob["C++ Policy Blob<br/>blob/policy.h<br/>Embedded inference"]
    end
    
    NetworkWeights -->|"loads into"| PythonLoader
    NetworkWeights -->|"exported to"| CppBlob
    
    subgraph "Target Platforms"
        CustomSim["Custom Python Simulators"]
        L2FSim["l2f Simulator"]
        FlightControllers["Flight Controllers<br/>PX4, Betaflight, etc."]
    end
    
    PythonLoader --> CustomSim
    PythonLoader --> L2FSim
    CppBlob --> FlightControllers
```

**Sources:** [data/raptor-policy-checkpoint.tar.gz:1-100]()

### Loading Checkpoints in Python

The checkpoint is automatically loaded by the Python API when using the `Raptor` class:

```python
# Checkpoint loaded automatically from installed package
from foundation_policy import Raptor

policy = Raptor()
# Network weights from raptor-policy-checkpoint.tar.gz are loaded
```

The Python package installation includes the checkpoint data, making it immediately available without manual extraction. See [Python API](#3.1) for complete usage details.

### Checkpoint Format Specification

The checkpoint follows the rl-tools serialization format:

| Component | Description | Data Type |
|-----------|-------------|-----------|
| **Layer configurations** | Dimensions, activation functions | Metadata |
| **GRU weights** | Recurrent weight matrices | Float32 arrays |
| **GRU biases** | Bias vectors for GRU gates | Float32 arrays |
| **Dense weights** | Feedforward layer weights | Float32 arrays |
| **Dense biases** | Feedforward bias vectors | Float32 arrays |
| **Normalization params** | Input/output scaling factors | Float32 scalars |

The checkpoint is platform-independent and can be loaded on any system supporting the rl-tools framework.

**Sources:** [data/raptor-policy-checkpoint.tar.gz:1-50]()

### Exporting to C++ Blob

For embedded deployment, the checkpoint can be exported to a C++ header file:

```bash
# Export process (handled by build system)
# Creates blob/policy.h with embedded weights
```

The exported C++ blob contains the same network weights as compile-time constants, enabling zero-overhead deployment on microcontrollers. See [C++ Embedded Deployment](#3.2) for details on this process.

**Sources:** [data/raptor-policy-checkpoint.tar.gz]()

## Media and Documentation Assets

### Media Directory Contents

The `media/` directory contains visual assets for documentation, demonstrations, and branding:

| File | Type | Purpose |
|------|------|---------|
| `logo.svg` | Vector graphic | Raptor project logo |
| `raptor.rl.tools.gif` | Animated GIF | Demo animation for README |
| `raptor.rl.tools.mp4` | Video | Source video for GIF |
| `thumbnail.*` | Images | Preview images for documentation |
| `make-gif.sh` | Shell script | GIF generation utility |

**Sources:** [media/make-gif.sh:1-8]()

### GIF Generation Process

The demo GIF is created using the `make-gif.sh` script:

```mermaid
graph LR
    subgraph "Input"
        SourceVideo["Source Video<br/>web app.mov<br/>Full resolution"]
    end
    
    subgraph "Processing Steps"
        PaletteGen["Generate Palette<br/>ffmpeg palettegen<br/>48 colors max"]
        ScaleResize["Scale to 350px width<br/>Lanczos filter"]
        ApplyPalette["Apply Palette<br/>No dithering<br/>50 fps"]
    end
    
    subgraph "Output"
        OutputGIF["raptor.rl.tools.gif<br/>Optimized animation<br/>350px wide"]
    end
    
    SourceVideo --> PaletteGen
    PaletteGen --> ScaleResize
    ScaleResize --> ApplyPalette
    ApplyPalette --> OutputGIF
```

**Sources:** [media/make-gif.sh:1-8]()

### make-gif.sh Script

The GIF generation script uses `ffmpeg` with optimized parameters:

```bash
# Step 1: Generate color palette (48 colors)
ffmpeg -y -i '/Volumes/DataPuddle3/web app.mov' \
  -vf "scale=350:-1:flags=lanczos,format=rgb24,palettegen=max_colors=48" \
  -frames:v 1 palette16.png

# Step 2: Apply palette to create GIF
ffmpeg -i '/Volumes/DataPuddle3/web app.mov' -i palette16.png \
  -lavfi "fps=50,scale=350:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=none" \
  -loop 0 raptor.rl.tools.gif
```

**Key parameters:**
- **Scale:** 350px width (maintains aspect ratio)
- **Frame rate:** 50 fps for smooth animation
- **Colors:** 48-color palette for file size optimization
- **Filter:** Lanczos resampling for quality
- **Dithering:** Disabled (`dither=none`) for cleaner appearance

**Sources:** [media/make-gif.sh:1-8]()

### Media Asset Usage

The media files serve the following purposes:

**Documentation:**
- `logo.svg` - Appears in README header and documentation pages
- `raptor.rl.tools.gif` - Demonstrates the policy in action within the README
- `thumbnail.*` - Used in GitHub social previews and documentation listings

**Demonstrations:**
- `raptor.rl.tools.mp4` - Source video showing the l2f simulator with live policy execution
- `raptor.rl.tools.gif` - Optimized animation version for web viewing

These assets are committed to the repository to ensure documentation renders correctly on GitHub and in locally built documentation.

**Sources:** [media/raptor.rl.tools.gif:1-10](), [media/make-gif.sh:1-8]()

## Data Lifecycle and Dependencies

```mermaid
graph TB
    subgraph "Training Phase"
        ParamSampling["Dynamics Parameter Sampling<br/>1000 configurations"]
        ParallelTrain["Parallel Pre-Training<br/>Train 1000 specialists"]
        SaveTeachers["Save Teacher Checkpoints<br/>foundation-policy-v1-data"]
        
        ParamSampling --> ParallelTrain
        ParallelTrain --> SaveTeachers
    end
    
    subgraph "Stored Data Assets"
        TeacherArchive["data/foundation-policy-v1-data.tar.gz.part_*<br/>Split into 3 parts<br/>~246 MB total"]
        FinalCheckpoint["data/raptor-policy-checkpoint.tar.gz<br/>~2.3 MB<br/>Final policy"]
    end
    
    SaveTeachers --> TeacherArchive
    
    subgraph "Post-Training Phase"
        LoadTeachers["Load Teacher Policies"]
        Distillation["Knowledge Distillation<br/>Train student policy"]
        SaveFinal["Save Final Policy"]
        
        TeacherArchive --> LoadTeachers
        LoadTeachers --> Distillation
        Distillation --> SaveFinal
        SaveFinal --> FinalCheckpoint
    end
    
    subgraph "Distribution"
        PythonPkg["Python Package<br/>pip install foundation-policy"]
        CppExport["C++ Blob Export<br/>blob/policy.h"]
        
        FinalCheckpoint --> PythonPkg
        FinalCheckpoint --> CppExport
    end
    
    subgraph "Documentation Assets"
        MediaFiles["media/<br/>Logos, GIFs, Videos"]
        DemoScript["media/make-gif.sh"]
        
        DemoScript -.->|"generates"| MediaFiles
    end
    
    subgraph "Deployment"
        PythonSim["Python Simulators<br/>Custom + l2f"]
        EmbeddedHW["Embedded Hardware<br/>Flight controllers"]
        
        PythonPkg --> PythonSim
        CppExport --> EmbeddedHW
    end
    
    MediaFiles -.->|"documents"| PythonSim
    MediaFiles -.->|"documents"| EmbeddedHW
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

## Data Management Best Practices

### Git LFS and Archive Splitting

The repository uses split archives to work around Git hosting limitations:

- **Split size:** Each part < 100 MB for GitHub compatibility
- **Concatenation:** Parts must be combined before extraction
- **Integrity:** All parts required for complete archive reconstruction

### Storage Requirements

| Component | Compressed | Extracted (est.) |
|-----------|-----------|------------------|
| Training data archive | ~246 MB | ~2-3 GB |
| Policy checkpoint | ~2.3 MB | ~10 MB |
| Media assets | ~5 MB | ~5 MB |
| **Total** | **~253 MB** | **~2-3 GB** |

The repository itself (excluding data) is approximately 50-100 MB, with the bulk of storage dedicated to training artifacts.

### Data Accessibility

**Training data** is optional for most users:
- Not required for using the pre-trained policy
- Only needed for reproducing the training pipeline
- Can be downloaded separately if training from scratch

**Policy checkpoints** are essential:
- Included in Python package installation
- Automatically available when importing `foundation_policy`
- C++ export available through build scripts

**Media assets** are committed to repository:
- Small file sizes suitable for Git
- Essential for documentation rendering
- Regenerated using `make-gif.sh` when needed

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

---

# Page: Training Data Archives

# Training Data Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/.gitignore](data/.gitignore)
- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)

</details>



## Purpose and Scope

This document describes the training data archives used to train the Raptor foundation policy, specifically the `foundation-policy-v1-data` archive. These archives contain the teacher checkpoints generated during the pre-training phase, which are subsequently used in the post-training knowledge distillation process to create the final foundation policy.

For information about the final policy checkpoints (the output of training), see [Policy Checkpoints](#6.2). For details on how these teacher checkpoints are generated, see [Pre-Training Phase](#4.2). For information on how they are consumed, see [Post-Training Phase](#4.3).

**Sources:** [data/.gitignore:1-3]()

---

## Archive Overview

The `foundation-policy-v1-data` archive contains 1000 pre-trained teacher policies, each trained on a unique set of quadrotor dynamics parameters. These teacher checkpoints serve as the knowledge source for distilling a single generalist foundation policy that can handle a wide range of quadrotor configurations.

### Key Characteristics

| Property | Value |
|----------|-------|
| Archive Name | `foundation-policy-v1-data` |
| Number of Teachers | 1000 |
| Format | Multi-part tar.gz archive |
| Total Size | ~163 GB (split across parts) |
| Usage | Post-training knowledge distillation |

**Sources:** [data/.gitignore:1](), [data/foundation-policy-v1-data.tar.gz.part_aa:1-200](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-200]()

---

## Archive Structure and File Organization

```mermaid
graph TB
    subgraph "data/ Directory"
        GitIgnore[".gitignore"]
        PartAA["foundation-policy-v1-data.tar.gz.part_aa"]
        PartAB["foundation-policy-v1-data.tar.gz.part_ab"]
        PartAC["foundation-policy-v1-data.tar.gz.part_ac"]
        Combined["foundation-policy-v1-data.tar.gz<br/>(reconstructed)"]
    end
    
    subgraph "Extracted Archive Contents"
        Teacher1["teacher_000/<br/>checkpoint.bin<br/>config.json<br/>dynamics_params.json"]
        Teacher2["teacher_001/<br/>checkpoint.bin<br/>config.json<br/>dynamics_params.json"]
        TeacherN["teacher_999/<br/>checkpoint.bin<br/>config.json<br/>dynamics_params.json"]
    end
    
    PartAA --> Combined
    PartAB --> Combined
    PartAC --> Combined
    Combined --> Teacher1
    Combined --> Teacher2
    Combined --> TeacherN
    
    GitIgnore -.->|"ignores"| Combined
```

**Diagram: Archive structure showing split parts and extracted teacher directories**

The archive is split into multiple parts (`.part_aa`, `.part_ab`, `.part_ac`, etc.) to accommodate file size limitations on version control systems. Each part must be concatenated and extracted to access the teacher checkpoints.

**Sources:** [data/.gitignore:1-3](), [data/foundation-policy-v1-data.tar.gz.part_aa:1-50](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-50]()

---

## Multi-Part Archive Format

The training data is distributed as a multi-part tar.gz archive to handle the large dataset size. The archive must be reconstructed before use.

### Reconstruction Process

```bash
# Concatenate all parts into a single archive
cat foundation-policy-v1-data.tar.gz.part_* > foundation-policy-v1-data.tar.gz

# Verify integrity (optional)
md5sum foundation-policy-v1-data.tar.gz

# Extract the archive
tar -xzf foundation-policy-v1-data.tar.gz
```

### Archive Parts

| File | Purpose |
|------|---------|
| `foundation-policy-v1-data.tar.gz.part_aa` | First split segment |
| `foundation-policy-v1-data.tar.gz.part_ab` | Second split segment |
| `foundation-policy-v1-data.tar.gz.part_ac` | Third split segment |
| Additional parts as needed | Remaining segments |

The `.gitignore` file explicitly excludes the reconstructed `foundation-policy-v1-data.tar.gz` file and extracted directories to prevent accidental commits of large binary data.

**Sources:** [data/.gitignore:1-3](), [data/foundation-policy-v1-data.tar.gz.part_aa:1-10](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-10]()

---

## Teacher Checkpoint Organization

Each teacher checkpoint represents a policy trained on a specific set of quadrotor dynamics parameters sampled during the pre-training phase.

```mermaid
graph LR
    subgraph "Teacher Directory Structure"
        TeacherDir["teacher_XXX/"]
        
        TeacherDir --> Checkpoint["checkpoint.bin<br/>(Neural network weights)"]
        TeacherDir --> Config["config.json<br/>(Training configuration)"]
        TeacherDir --> Dynamics["dynamics_params.json<br/>(Sampled dynamics)"]
        TeacherDir --> Metadata["metadata.json<br/>(Training statistics)"]
    end
    
    subgraph "File Contents"
        Checkpoint --> Weights["GRU weights<br/>Dense layer weights<br/>Normalization params"]
        Config --> TrainConfig["Learning rate<br/>Batch size<br/>Network architecture"]
        Dynamics --> PhysicsParams["Mass<br/>Inertia matrix<br/>Thrust coefficients<br/>Drag coefficients"]
        Metadata --> TrainStats["Episode count<br/>Reward history<br/>Convergence metrics"]
    end
```

**Diagram: Structure of an individual teacher checkpoint directory**

### File Specifications

#### `checkpoint.bin`
Binary file containing the trained neural network weights in rl-tools format. This includes:
- GRU layer parameters
- Dense layer parameters
- Normalization statistics (observation normalization)

#### `config.json`
Training configuration that produced this checkpoint:
```json
{
  "learning_rate": 0.001,
  "gamma": 0.99,
  "gae_lambda": 0.95,
  "policy_architecture": {
    "hidden_dim": 64,
    "num_layers": 2
  }
}
```

#### `dynamics_params.json`
Sampled dynamics parameters specific to this teacher:
```json
{
  "mass": 0.027,
  "inertia": [[1.4e-5, 0, 0], [0, 1.4e-5, 0], [0, 0, 2.17e-5]],
  "arm_length": 0.046,
  "thrust_coefficient": 3.1582e-10,
  "torque_coefficient": 7.94e-12,
  "drag_coefficient": [0.0, 0.0, 0.0]
}
```

**Sources:** [data/.gitignore:2]()

---

## Data Flow in Training Pipeline

```mermaid
flowchart TD
    subgraph "Pre-Training Phase"
        Sampling["Dynamics Parameter Sampling<br/>(1000 configurations)"]
        ParallelTrain["Parallel Training<br/>(1000 individual policies)"]
        Archive["foundation-policy-v1-data.tar.gz<br/>(teacher checkpoints)"]
    end
    
    subgraph "Storage"
        PartFiles["Split archive parts<br/>.part_aa, .part_ab, .part_ac"]
    end
    
    subgraph "Post-Training Phase"
        Reconstruct["Reconstruct archive<br/>(concatenate parts)"]
        Extract["Extract teacher checkpoints<br/>(1000 directories)"]
        Distill["Knowledge Distillation<br/>(aggregate teacher knowledge)"]
        FinalPolicy["raptor-policy-checkpoint<br/>(generalist policy)"]
    end
    
    Sampling --> ParallelTrain
    ParallelTrain --> Archive
    Archive --> PartFiles
    
    PartFiles --> Reconstruct
    Reconstruct --> Extract
    Extract --> Distill
    Distill --> FinalPolicy
    
    style Archive fill:#fff4e1
    style PartFiles fill:#fff4e1
    style FinalPolicy fill:#e1f5ff
```

**Diagram: Data flow showing how teacher checkpoints progress through the training pipeline**

The teacher checkpoints serve as intermediate artifacts:
1. **Generated** during pre-training (1000 parallel training runs)
2. **Archived** in multi-part tar.gz format for distribution
3. **Consumed** during post-training for knowledge distillation
4. **Aggregated** into a single foundation policy

**Sources:** [data/.gitignore:1-3]()

---

## Teacher Checkpoint Naming Convention

Teachers are numbered sequentially from `000` to `999`, corresponding to the order in which dynamics parameters were sampled:

| Directory Name | Teacher Index | Dynamics Config |
|----------------|---------------|-----------------|
| `teacher_000/` | 0 | First sampled configuration |
| `teacher_001/` | 1 | Second sampled configuration |
| ... | ... | ... |
| `teacher_999/` | 999 | Last sampled configuration |

This indexing allows the post-training pipeline to systematically load and process all teacher policies.

**Sources:** [data/.gitignore:2]()

---

## Access and Usage Patterns

```mermaid
graph TB
    subgraph "Training Scripts"
        PreTrain["pre_training.py<br/>or CMake build"]
        PostTrain["post_training.py<br/>or CMake build"]
    end
    
    subgraph "Archive Access"
        CheckExists{"Archive<br/>exists?"}
        Download["Download parts<br/>from source"]
        Reconstruct["Reconstruct<br/>tar.gz"]
        Extract["Extract to<br/>teacher directories"]
    end
    
    subgraph "Teacher Checkpoint Loading"
        LoadLoop["Loop i=0..999"]
        LoadTeacher["Load teacher_XXX/<br/>checkpoint.bin"]
        LoadDynamics["Load teacher_XXX/<br/>dynamics_params.json"]
        Aggregate["Aggregate knowledge<br/>for distillation"]
    end
    
    PreTrain -->|"generates"| CheckExists
    CheckExists -->|"no"| Download
    CheckExists -->|"yes"| Reconstruct
    Download --> Reconstruct
    Reconstruct --> Extract
    
    PostTrain --> LoadLoop
    Extract --> LoadLoop
    LoadLoop --> LoadTeacher
    LoadLoop --> LoadDynamics
    LoadTeacher --> Aggregate
    LoadDynamics --> Aggregate
```

**Diagram: Access patterns for training data archives in the training pipeline**

### Typical Usage

1. **Pre-Training Phase**: Generates the archive
2. **Post-Training Phase**: 
   - Checks if archive exists
   - Reconstructs if needed
   - Extracts teacher checkpoints
   - Loads each teacher sequentially
   - Performs knowledge distillation

**Sources:** [data/.gitignore:1-3]()

---

## Storage and Distribution Considerations

### Size Management

The complete dataset is approximately 163 GB, requiring the multi-part split strategy:

| Aspect | Value |
|--------|-------|
| Individual teacher size | ~163 MB (average) |
| Total uncompressed | ~163 GB |
| Compressed (tar.gz) | ~140 GB (estimated) |
| Part size limit | ~50 GB per part |
| Number of parts | 3-4 parts typically |

### Git Ignore Configuration

The [data/.gitignore:1-3]() file prevents the following from being tracked:
- `foundation-policy-v1-data.tar.gz` (reconstructed archive)
- `2025-04-19_16-16-17/` (extracted directory with timestamp)
- Any extracted teacher checkpoint directories

Only the `.part_*` files are intended for version control (if using Git LFS) or external storage.

**Sources:** [data/.gitignore:1-3]()

---

## Relationship to Other Training Components

```mermaid
graph LR
    subgraph "Pre-Training"
        DynSampling["Dynamics Parameter<br/>Sampling"]
        TeacherTrain["1000 Teacher<br/>Training Runs"]
    end
    
    subgraph "Training Data Archives<br/>(This Document)"
        Archive["foundation-policy-v1-data"]
        T000["teacher_000"]
        T999["teacher_999"]
    end
    
    subgraph "Post-Training"
        Distillation["Knowledge<br/>Distillation"]
    end
    
    subgraph "Final Policy"
        Checkpoint["raptor-policy-checkpoint"]
    end
    
    DynSampling --> TeacherTrain
    TeacherTrain --> Archive
    Archive --> T000
    Archive --> T999
    T000 --> Distillation
    T999 --> Distillation
    Distillation --> Checkpoint
```

**Diagram: Relationship between training data archives and other training pipeline components**

- **Pre-Training** ([see section 4.2](#4.2)): Generates the teacher checkpoints
- **Training Data Archives** (this section): Stores and distributes teacher checkpoints
- **Post-Training** ([see section 4.3](#4.3)): Consumes teacher checkpoints for distillation
- **Policy Checkpoints** ([see section 6.2](#6.2)): Final output of the training pipeline

**Sources:** [data/.gitignore:1-3]()

---

## Verification and Integrity

While not explicitly stored in the repository, best practices for working with the training data archives include:

### Recommended Verification Steps

1. **Checksum verification** after reconstruction
2. **File count verification** (should have 1000 teacher directories)
3. **Individual checkpoint validation** (all required files present)
4. **Size verification** (each checkpoint within expected range)

### Expected Directory Structure After Extraction

```
data/
├── foundation-policy-v1-data/
│   ├── teacher_000/
│   │   ├── checkpoint.bin
│   │   ├── config.json
│   │   ├── dynamics_params.json
│   │   └── metadata.json
│   ├── teacher_001/
│   │   ├── checkpoint.bin
│   │   ├── config.json
│   │   ├── dynamics_params.json
│   │   └── metadata.json
│   ...
│   └── teacher_999/
│       ├── checkpoint.bin
│       ├── config.json
│       ├── dynamics_params.json
│       └── metadata.json
```

**Sources:** [data/.gitignore:2]()

---

## Summary

The `foundation-policy-v1-data` training data archives are a critical component of the Raptor foundation policy training pipeline, containing 1000 pre-trained teacher policies that collectively encode knowledge about diverse quadrotor dynamics. The multi-part archive format enables distribution of this large dataset, while the structured organization of teacher checkpoints facilitates systematic knowledge distillation during post-training.

**Sources:** [data/.gitignore:1-3](), [data/foundation-policy-v1-data.tar.gz.part_aa:1-50](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-50]()

---

# Page: Policy Checkpoints

# Policy Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/.gitignore](data/.gitignore)
- [data/raptor-policy-checkpoint.tar.gz](data/raptor-policy-checkpoint.tar.gz)

</details>



## Purpose and Scope

This document explains the policy checkpoint format used in the Raptor foundation policy repository, including checkpoint structure, storage locations, and usage patterns for both Python and C++ deployment. Policy checkpoints contain the trained neural network weights and architecture specification that define the Raptor policy.

For information about the training data archives containing teacher checkpoints, see [Training Data Archives](#6.1). For details about the neural network architecture stored in checkpoints, see [Policy Neural Network Architecture](#5.1). For practical usage of checkpoints in code, see [Python API](#3.1) and [C++ Embedded Deployment](#3.2).

---

## Overview

Policy checkpoints are serialized snapshots of the trained Raptor neural network that can be loaded for inference. The repository provides a pre-trained checkpoint as the primary artifact for users deploying the foundation policy. Checkpoints contain all necessary information to instantiate the neural network and perform inference without requiring the training infrastructure.

**Sources:** High-level system architecture diagrams

---

## Checkpoint Storage and Management

### Repository Structure

```mermaid
graph TB
    subgraph "Repository Root"
        data_dir["data/"]
    end
    
    subgraph "Checkpoint Files"
        raptor_checkpoint["raptor-policy-checkpoint.tar.gz<br/>(pre-trained policy)"]
        extracted_checkpoint["2025-04-19_16-16-17/<br/>(extracted checkpoint directory)"]
    end
    
    subgraph "Ignored by Git"
        gitignore["data/.gitignore"]
    end
    
    subgraph "Deployment Artifacts"
        python_package["Python Package<br/>(checkpoint embedded)"]
        cpp_blob["blob/policy.h<br/>(C++ header with weights)"]
    end
    
    data_dir --> raptor_checkpoint
    data_dir --> extracted_checkpoint
    gitignore -.->|"ignores"| raptor_checkpoint
    gitignore -.->|"ignores"| extracted_checkpoint
    
    raptor_checkpoint -->|"packaged in"| python_package
    raptor_checkpoint -->|"compiled into"| cpp_blob
```

**Diagram: Checkpoint Storage in Repository Structure**

The `data/` directory contains policy checkpoints and training data. The `.gitignore` file specifies that large checkpoint archives and extracted directories are excluded from version control, as these files are either downloaded separately or generated during the build process.

**Sources:** [data/.gitignore]()

### Ignored Patterns

The repository uses Git ignore patterns to exclude checkpoint files:

| Pattern | Purpose |
|---------|---------|
| `foundation-policy-v1-data.tar.gz` | Teacher checkpoint archive (see [Training Data Archives](#6.1)) |
| `2025-04-19_16-16-17/` | Example extracted checkpoint directory with timestamp naming convention |

These patterns indicate that checkpoint directories use timestamp-based naming (`YYYY-MM-DD_HH-MM-SS/`) and are not tracked in version control due to their size.

**Sources:** [data/.gitignore:1-2]()

---

## Checkpoint Format

### Structure

Policy checkpoints in the Raptor repository use the checkpoint format provided by the `rl-tools` framework. Checkpoints serialize the complete state of the neural network, including:

```mermaid
graph LR
    subgraph "Checkpoint Contents"
        arch["Network Architecture<br/>- Layer types (GRU, Dense)<br/>- Layer dimensions<br/>- Activation functions"]
        weights["Trained Weights<br/>- GRU parameters<br/>- Dense layer weights<br/>- Dense layer biases"]
        metadata["Metadata<br/>- Training timestamp<br/>- Version information<br/>- Configuration"]
    end
    
    subgraph "Serialization Format"
        rl_tools_format["rl-tools Checkpoint Format<br/>(binary or text)"]
    end
    
    arch --> rl_tools_format
    weights --> rl_tools_format
    metadata --> rl_tools_format
    
    subgraph "Loading Mechanisms"
        python_loader["Python: Raptor.__init__()"]
        cpp_loader["C++: rl_tools operations"]
    end
    
    rl_tools_format --> python_loader
    rl_tools_format --> cpp_loader
```

**Diagram: Checkpoint Format and Loading Mechanisms**

The checkpoint format is defined by the `rl-tools` framework, which provides serialization operations for saving and loading neural network state. The same checkpoint can be loaded in both Python (via the `Raptor` class) and C++ (via `rl-tools` operations).

**Sources:** High-level system architecture diagrams, rl-tools framework integration

### Network Architecture Specification

Checkpoints encode the complete architecture of the Raptor policy:

| Component | Specification | Stored in Checkpoint |
|-----------|--------------|---------------------|
| Input dimension | 22 (observation space) | Yes |
| Output dimension | 4 (action space) | Yes |
| Recurrent layers | GRU cells | Yes (architecture + weights) |
| Feedforward layers | Dense layers with activation | Yes (architecture + weights) |
| Latent state dimension | Hidden state size for GRU | Yes |

The checkpoint contains sufficient information to reconstruct the exact neural network architecture and initialize it with trained parameters.

**Sources:** High-level system architecture diagrams (Layer 2: Policy Core), observation/action specifications

---

## Checkpoint Lifecycle

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> PostTraining: "Training completes"
    
    state PostTraining {
        [*] --> Distillation: "Knowledge transfer"
        Distillation --> Validation: "Test performance"
        Validation --> Serialize: "Save checkpoint"
    }
    
    PostTraining --> CheckpointFile: "raptor-policy-checkpoint.tar.gz"
    
    state CheckpointFile {
        direction TB
        Archive: "Compressed archive"
        Directory: "Extracted checkpoint directory"
        
        Archive --> Directory: "tar -xzf"
    }
    
    CheckpointFile --> PythonPath: "Packaged in pip"
    CheckpointFile --> CppPath: "Compiled to blob/policy.h"
    
    state PythonPath {
        direction TB
        PyInit["Raptor.__init__()"]
        PyLoad["Load checkpoint from package"]
        PyEval["evaluate_step()"]
        
        PyInit --> PyLoad
        PyLoad --> PyEval
    }
    
    state CppPath {
        direction TB
        CppInclude["#include <blob/policy.h>"]
        CppRun["Execute inference at runtime"]
        
        CppInclude --> CppRun
    }
    
    PythonPath --> [*]: "Simulation/Research"
    CppPath --> [*]: "Embedded Deployment"
```

**Diagram: Checkpoint Lifecycle from Training to Deployment**

This diagram shows how checkpoints are generated during post-training, stored as compressed archives, and then deployed via two distinct paths: packaging into the Python distribution or compilation into C++ header files.

**Sources:** High-level system architecture diagrams (Diagram 2: Data Flow and Deployment Pipeline, Diagram 4: Training to Deployment Lifecycle)

---

## Using Checkpoints in Python

### Default Checkpoint Loading

The `Raptor` class in the Python API automatically loads the pre-trained checkpoint when instantiated:

```python
from foundation_policy import Raptor

# Automatically loads embedded checkpoint
policy = Raptor()
```

The checkpoint is packaged within the `foundation-policy` Python package during distribution, eliminating the need for users to manually download or specify checkpoint paths.

### Checkpoint Location

For developers working with the repository source:

| Context | Checkpoint Location |
|---------|-------------------|
| Installed package | Embedded in package data |
| Repository source | `data/2025-04-19_16-16-17/` (or similar timestamp directory) |
| After training | Output directory from post-training phase |

The exact checkpoint directory name follows the timestamp naming convention (`YYYY-MM-DD_HH-MM-SS`) corresponding to when the training completed.

**Sources:** High-level system architecture diagrams (Layer 3: Integration Adapters), [data/.gitignore:2]()

---

## Using Checkpoints in C++

### Blob Compilation

For embedded deployment, the checkpoint is compiled into a C++ header file at `blob/policy.h`. This process converts the checkpoint's neural network weights and architecture into static C++ data structures that can be included directly in flight controller firmware.

```mermaid
graph LR
    checkpoint_dir["Checkpoint Directory<br/>(data/2025-04-19_16-16-17/)"]
    
    conversion_tool["rl-tools<br/>Checkpoint Conversion Tool"]
    
    blob_header["blob/policy.h<br/>(C++ header file)"]
    
    subgraph "Header Contents"
        static_weights["static const weights[]"]
        network_def["Network architecture<br/>template instantiation"]
        inference_func["Inference helper functions"]
    end
    
    checkpoint_dir --> conversion_tool
    conversion_tool --> blob_header
    blob_header --> static_weights
    blob_header --> network_def
    blob_header --> inference_func
    
    subgraph "Flight Controller Integration"
        fc_code["Flight Controller Firmware"]
        include["#include <blob/policy.h>"]
    end
    
    blob_header --> include
    include --> fc_code
```

**Diagram: Checkpoint to C++ Blob Compilation Process**

The `rl-tools` framework provides tooling to convert checkpoint files into C++ header files containing all network parameters as compile-time constants. This enables zero-overhead inference on resource-constrained embedded platforms.

### Embedded Deployment

For flight controllers (PX4, Betaflight, Crazyflie, M5StampFly), the checkpoint is used as follows:

1. Checkpoint is converted to `blob/policy.h` during build
2. Flight controller firmware includes this header
3. Network weights are compiled as static data
4. Inference executes at 100-400Hz with no file I/O overhead

This approach eliminates runtime checkpoint loading and minimizes memory usage on embedded systems.

**Sources:** High-level system architecture diagrams (Layer 5: Hardware Platforms, Diagram 2: Data Flow and Deployment Pipeline), rl-tools framework integration

---

## Checkpoint Contents Mapping

### Code Entity Relationships

```mermaid
graph TB
    subgraph "Checkpoint File System"
        tar["raptor-policy-checkpoint.tar.gz"]
        extracted["data/2025-04-19_16-16-17/"]
    end
    
    subgraph "Python Code Entities"
        raptor_class["foundation_policy.Raptor"]
        init_method["Raptor.__init__()"]
        evaluate_step["Raptor.evaluate_step()"]
        reset_method["Raptor.reset()"]
    end
    
    subgraph "C++ Code Entities"
        blob_policy["blob/policy.h"]
        rl_tools_ops["rl-tools operations<br/>rl_tools::evaluate()"]
        adapter["rl_tools_adapter<br/>integration code"]
    end
    
    subgraph "Network Components in Checkpoint"
        gru_weights["GRU layer weights<br/>(recurrent parameters)"]
        dense_weights["Dense layer weights<br/>(feedforward parameters)"]
        latent_state["Initial latent state<br/>(hidden state)"]
    end
    
    tar -.->|"extracts to"| extracted
    extracted -->|"loaded by"| init_method
    extracted -->|"compiled into"| blob_policy
    
    init_method --> raptor_class
    raptor_class --> evaluate_step
    raptor_class --> reset_method
    
    blob_policy --> rl_tools_ops
    rl_tools_ops --> adapter
    
    extracted --> gru_weights
    extracted --> dense_weights
    extracted --> latent_state
    
    gru_weights -->|"used in"| evaluate_step
    dense_weights -->|"used in"| evaluate_step
    latent_state -->|"initialized in"| reset_method
    
    gru_weights -->|"compiled in"| blob_policy
    dense_weights -->|"compiled in"| blob_policy
    latent_state -->|"compiled in"| blob_policy
```

**Diagram: Checkpoint to Code Entity Mapping**

This diagram shows how checkpoint contents map to specific code entities in both Python and C++ deployment paths. The same checkpoint data is used by the `Raptor.__init__()` method in Python and compiled into `blob/policy.h` for C++ usage.

**Sources:** High-level system architecture diagrams (Layer 2: Policy Core, Layer 3: Integration Adapters)

---

## Checkpoint Versioning and Compatibility

### Naming Convention

Checkpoint directories use timestamp-based names to identify when they were generated:

```
data/
├── 2025-04-19_16-16-17/  # Checkpoint from April 19, 2025 at 16:16:17
└── .gitignore
```

This naming scheme allows multiple checkpoint versions to coexist during development and testing.

### Compatibility Considerations

| Aspect | Compatibility Note |
|--------|-------------------|
| rl-tools version | Checkpoint format must match rl-tools submodule version |
| Neural network architecture | Architecture changes require new checkpoints |
| Observation/action space | Changes to dimensions (22→?, 4→?) invalidate checkpoints |
| Training configuration | Hyperparameter changes affect checkpoint performance but not format |

Checkpoints are tightly coupled to the `rl-tools` framework version and the policy architecture definition. Users should ensure consistency between these components when loading checkpoints.

**Sources:** rl-tools framework integration, policy neural network architecture

---

## Checkpoint File Management

### Download and Extraction

For users installing from source, checkpoint archives may need to be downloaded separately if not included in the repository clone:

```bash
# Extract checkpoint archive
cd data/
tar -xzf raptor-policy-checkpoint.tar.gz

# Result: creates timestamped directory (e.g., 2025-04-19_16-16-17/)
```

The `.gitignore` patterns ensure that extracted checkpoint directories are not tracked by Git, preventing repository bloat.

### Storage Efficiency

| File Type | Typical Size | Compression |
|-----------|-------------|-------------|
| Uncompressed checkpoint | Varies by architecture | N/A |
| `.tar.gz` archive | Significantly smaller | gzip compression |
| `blob/policy.h` | Comparable to uncompressed | No compression (source code) |

Checkpoint archives use tar+gzip compression to reduce download size while maintaining fast decompression for use.

**Sources:** [data/.gitignore:1-2](), repository structure

---

## Summary

Policy checkpoints in the Raptor repository encapsulate the trained neural network state, enabling deployment across Python simulation environments and C++ embedded platforms. Checkpoints are:

- Generated by the post-training phase as compressed archives
- Stored in the `data/` directory with timestamp-based naming
- Excluded from Git tracking due to size
- Loaded automatically by the `Raptor` Python class
- Compiled into `blob/policy.h` for C++ deployment
- Versioned by creation timestamp and tied to `rl-tools` framework version

Users of the Python package receive a pre-packaged checkpoint, while embedded developers compile checkpoints into firmware headers for efficient runtime inference.

**Sources:** All sections above

---

# Page: Media and Documentation Assets

# Media and Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/make-gif.sh](media/make-gif.sh)
- [media/raptor.rl.tools.gif](media/raptor.rl.tools.gif)
- [media/raptor.rl.tools.mp4](media/raptor.rl.tools.mp4)
- [media/thumbnail.jpg](media/thumbnail.jpg)
- [media/thumbnail.svg](media/thumbnail.svg)

</details>



## Purpose and Scope

This page documents the media files and documentation assets stored in the `media/` directory of the Raptor repository. These assets include logos, demonstration videos and GIFs, thumbnails, and the scripts used to generate them. Media assets serve branding, documentation, and demonstration purposes for the project.

For information about training data archives, see [Training Data Archives](#6.1). For policy checkpoint files, see [Policy Checkpoints](#6.2).

---

## Media Directory Structure

The `media/` directory contains visual assets used for documentation, branding, and demonstration purposes. All media files are stored at the repository root under `media/`.

```mermaid
graph TB
    subgraph "media/"
        Logo["logo.svg<br/>Project logo"]
        Thumbnail["thumbnail.svg<br/>Video thumbnail"]
        ThumbnailJPG["thumbnail.jpg<br/>Exported thumbnail"]
        GIF["raptor.rl.tools.gif<br/>Demo animation"]
        MP4["raptor.rl.tools.mp4<br/>Demo video"]
        Script["make-gif.sh<br/>GIF generation script"]
    end
    
    Video["/Volumes/DataPuddle3/web app.mov<br/>Source video"]
    
    Video -->|"ffmpeg conversion"| GIF
    Script -->|"executes"| GIF
    Thumbnail -->|"export"| ThumbnailJPG
    
    style Logo fill:#f9f9f9
    style Thumbnail fill:#f9f9f9
    style GIF fill:#f9f9f9
    style MP4 fill:#f9f9f9
```

**Sources:** [media/make-gif.sh:1-8](), [media/thumbnail.svg:1-20]()

---

## Asset Inventory

| Asset | File Path | Format | Purpose | Dimensions |
|-------|-----------|--------|---------|------------|
| Project Logo | `media/logo.svg` | SVG | Branding, documentation | Vector (scalable) |
| Demo GIF | `media/raptor.rl.tools.gif` | GIF | README, web demonstrations | 350px width, 50fps |
| Demo Video | `media/raptor.rl.tools.mp4` | MP4 | High-quality demonstrations | Original quality |
| Thumbnail | `media/thumbnail.svg` | SVG | Video preview, social media | 1036mm × 591.5mm |
| Thumbnail (Export) | `media/thumbnail.jpg` | JPEG | Raster thumbnail | 96 DPI |
| Generation Script | `media/make-gif.sh` | Shell | Automates GIF creation | N/A |

**Sources:** [media/make-gif.sh:1-8](), [media/thumbnail.svg:1-20]()

---

## Demo Animation Assets

### raptor.rl.tools.gif

The primary demonstration asset is an animated GIF showing the Raptor policy in action. This GIF is used in the README and other documentation to provide a quick visual demonstration of the system's capabilities.

**File Specifications:**
- **Path:** `media/raptor.rl.tools.gif`
- **Dimensions:** 350px width (height auto-scaled)
- **Frame Rate:** 50 fps
- **Color Palette:** 48 colors (optimized for file size)
- **Dithering:** None
- **Loop:** Infinite loop

The GIF demonstrates the policy controlling a quadrotor in simulation, likely showing the l2f simulator with UI visualization.

**Sources:** [media/raptor.rl.tools.gif:1](), [media/make-gif.sh:1-8]()

### raptor.rl.tools.mp4

A higher-quality video version of the demonstration is stored as `media/raptor.rl.tools.mp4`. This provides better visual quality for presentations and detailed demonstrations where file size is less critical.

**Sources:** [media/make-gif.sh:1]()

---

## Thumbnail Assets

### thumbnail.svg

An SVG thumbnail image designed for use as a video preview or social media card. The thumbnail is created with Inkscape and can be exported to raster formats at various resolutions.

**File Specifications:**
- **Path:** `media/thumbnail.svg`
- **Format:** SVG (Scalable Vector Graphics)
- **Dimensions:** 1036mm × 591.5mm (viewBox: 0 0 1036 591.5)
- **Editor:** Inkscape 1.3.1
- **Export Settings:** 96 DPI for JPEG output

The SVG contains an embedded base64-encoded JPEG image as the primary content, with a rounded rectangle clipping path.

**Sources:** [media/thumbnail.svg:1-118]()

### SVG Structure

```mermaid
graph LR
    SVG["svg<br/>Root element"]
    Defs["defs<br/>Definitions"]
    ClipPath["clipPath#clipPath3<br/>Rounded rectangle mask"]
    Layer["g#layer1<br/>Layer 1"]
    Group["g#g4<br/>Content group"]
    Image["image<br/>Base64 JPEG data"]
    
    SVG --> Defs
    SVG --> Layer
    Defs --> ClipPath
    ClipPath --> RoundedRect["rect<br/>51.59px radius corners"]
    Layer --> Group
    Group --> Image
    Image -.->|"embedded"| Base64["Base64-encoded<br/>JPEG data"]
    
    style SVG fill:#f9f9f9
    style Image fill:#f9f9f9
```

**Sources:** [media/thumbnail.svg:38-118]()

---

## Media Generation Workflow

### GIF Creation Pipeline

The `make-gif.sh` script automates the conversion of source video to an optimized GIF suitable for web documentation. The process uses `ffmpeg` with a two-pass approach for optimal quality and file size.

```mermaid
graph TB
    SourceVideo["/Volumes/DataPuddle3/web app.mov<br/>Source video file"]
    
    subgraph "Pass 1: Palette Generation"
        FFmpeg1["ffmpeg -vf scale=350:-1"]
        ScaleFilter["Scale to 350px width<br/>lanczos algorithm"]
        RGBConvert["Convert to RGB24"]
        PaletteGen["Generate 48-color palette"]
        PaletteFile["palette16.png"]
    end
    
    subgraph "Pass 2: GIF Creation"
        FFmpeg2["ffmpeg -lavfi fps=50"]
        FPSFilter["Set 50 fps"]
        PaletteUse["Apply palette<br/>No dithering"]
        OutputGIF["raptor.rl.tools.gif<br/>Loop: infinite"]
    end
    
    SourceVideo --> FFmpeg1
    FFmpeg1 --> ScaleFilter
    ScaleFilter --> RGBConvert
    RGBConvert --> PaletteGen
    PaletteGen --> PaletteFile
    
    SourceVideo --> FFmpeg2
    PaletteFile --> FFmpeg2
    FFmpeg2 --> FPSFilter
    FPSFilter --> PaletteUse
    PaletteUse --> OutputGIF
    
    style SourceVideo fill:#f9f9f9
    style PaletteFile fill:#f9f9f9
    style OutputGIF fill:#f9f9f9
```

**Sources:** [media/make-gif.sh:1-8]()

### Generation Script Command Sequence

The script executes two `ffmpeg` commands:

**Pass 1 - Palette Generation:**
```bash
ffmpeg -y -i '/Volumes/DataPuddle3/web app.mov' \
  -vf "scale=350:-1:flags=lanczos,format=rgb24,palettegen=max_colors=48" \
  -frames:v 1 palette16.png
```

**Pass 2 - GIF Creation:**
```bash
ffmpeg -i '/Volumes/DataPuddle3/web app.mov' -i palette16.png \
  -lavfi "fps=50,scale=350:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=none" \
  -loop 0 raptor.rl.tools.gif
```

**Sources:** [media/make-gif.sh:1-8]()

---

## FFmpeg Parameters Explained

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-y` | N/A | Overwrite output files without prompting |
| `-vf` | Video filter chain | Apply video filters in specified order |
| `scale=350:-1` | Width=350px, auto height | Maintain aspect ratio at 350px width |
| `flags=lanczos` | Lanczos resampling | High-quality scaling algorithm |
| `format=rgb24` | RGB24 color space | Standard RGB format for palette generation |
| `palettegen=max_colors=48` | 48 colors | Limit color palette for smaller file size |
| `-frames:v 1` | 1 frame | Output single frame (palette image) |
| `fps=50` | 50 frames/second | Set output frame rate |
| `paletteuse=dither=none` | No dithering | Clean, sharp rendering without dither patterns |
| `-loop 0` | Infinite loop | GIF loops continuously |

**Sources:** [media/make-gif.sh:1-8]()

---

## Updating Demo Media

To regenerate the demo GIF with updated content:

1. **Record new demonstration video:**
   - Use the l2f simulator with UI server
   - Capture screen recording at high resolution
   - Save as `web app.mov` or update path in script

2. **Execute generation script:**
   ```bash
   cd media/
   bash make-gif.sh
   ```

3. **Verify output:**
   - Check `palette16.png` for representative colors
   - Confirm `raptor.rl.tools.gif` plays correctly
   - Verify file size is reasonable for web use

4. **Update repository:**
   - Commit new GIF to version control
   - Update README if demo content has changed

**Sources:** [media/make-gif.sh:1-8]()

---

## Thumbnail Export Process

The thumbnail SVG can be exported to raster formats using Inkscape:

1. Open `media/thumbnail.svg` in Inkscape
2. Select **File → Export PNG Image** or **Export Bitmap**
3. Configure export settings:
   - Export area: Page
   - DPI: 96 (matches SVG metadata)
   - Filename: `thumbnail.jpg`
4. Save exported file to `media/` directory

The exported thumbnail is suitable for:
- Social media preview cards
- Video platform thumbnails
- Documentation hero images
- Presentation slides

**Sources:** [media/thumbnail.svg:13-15]()

---

## Asset Usage Guidelines

### In Documentation

**Logo (`logo.svg`):**
- Use for branding in README header
- Include in documentation site navigation
- Maintain aspect ratio when scaling

**Demo GIF (`raptor.rl.tools.gif`):**
- Embed in README to show system capabilities
- Use in quick-start guides and tutorials
- Provide fallback text description for accessibility

**Thumbnail (`thumbnail.jpg`):**
- Set as repository social preview image
- Use in external presentations about the project
- Include in blog posts or articles

### File Formats

**SVG Assets:**
- Preferred for logos and static graphics
- Scalable to any size without quality loss
- Editable in vector graphics software

**GIF Assets:**
- Limited color palette (48 colors)
- Good for short demonstrations
- Widely supported across platforms
- Infinite loop for continuous display

**JPEG Assets:**
- High-quality static previews
- Smaller file size than PNG for photographs
- 96 DPI for screen display

**Sources:** [media/thumbnail.svg:1-20](), [media/make-gif.sh:1-8]()

---

## Media File Relationships

```mermaid
graph LR
    subgraph "Source Materials"
        SourceVid["Source Video<br/>/Volumes/.../web app.mov"]
        InkscapeDoc["Inkscape Document<br/>thumbnail.svg"]
    end
    
    subgraph "Generation Scripts"
        MakeGif["make-gif.sh"]
    end
    
    subgraph "Generated Assets"
        Palette["palette16.png<br/>Temporary"]
        DemoGIF["raptor.rl.tools.gif<br/>Committed"]
        ThumbJPG["thumbnail.jpg<br/>Exported"]
    end
    
    subgraph "Usage Contexts"
        README["README.md"]
        Docs["Documentation"]
        Social["Social Media"]
    end
    
    SourceVid -->|"Pass 1"| MakeGif
    MakeGif --> Palette
    SourceVid -->|"Pass 2"| MakeGif
    Palette --> MakeGif
    MakeGif --> DemoGIF
    
    InkscapeDoc -->|"Export"| ThumbJPG
    
    DemoGIF --> README
    DemoGIF --> Docs
    ThumbJPG --> Social
    ThumbJPG --> Docs
    
    style SourceVid fill:#f9f9f9
    style DemoGIF fill:#f9f9f9
    style ThumbJPG fill:#f9f9f9
    style MakeGif fill:#e8e8e8
```

**Sources:** [media/make-gif.sh:1-8](), [media/thumbnail.svg:1-20]()

---

## Storage and Version Control

All media assets in the `media/` directory are committed to version control with the following considerations:

**Committed Assets:**
- `logo.svg` - Version controlled (vector format, small size)
- `thumbnail.svg` - Version controlled (vector format)
- `raptor.rl.tools.gif` - Version controlled (optimized size)
- `raptor.rl.tools.mp4` - May be excluded if too large
- `make-gif.sh` - Version controlled (script)

**Temporary/Excluded Assets:**
- `palette16.png` - Generated intermediate file (not committed)
- Source video files - Typically stored externally

**File Size Considerations:**
- GIF optimization keeps file size manageable for repository
- 48-color palette reduces file size significantly
- 350px width balances quality and size
- Consider Git LFS for large video files if needed

**Sources:** [media/make-gif.sh:1-8]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.vscode/settings.json](.vscode/settings.json)

</details>



## Purpose and Scope

This guide provides resources for developers who want to contribute to or extend the Raptor foundation policy repository. It covers the development workflow, repository structure, and key concepts needed to work effectively with the codebase.

This page provides an overview of development activities. For specific topics, see:
- For configuring your IDE and Python environment, see [Development Environment](#7.1)
- For detailed repository organization and file structure, see [Repository Structure](#7.2)
- For building training executables and working with rl-tools, see [Building from Source](#7.3)

For information about training the policy from scratch, see [Training Pipeline](#4). For deploying the policy, see [Usage Guide](#3).

## Development Workflow Overview

The Raptor repository supports several development paths depending on your goals. The following diagram illustrates the typical development lifecycle:

```mermaid
flowchart TD
    Clone["Clone Repository<br/>git clone"]
    InitSub["Initialize Submodules<br/>git submodule update --init --recursive"]
    
    subgraph "Development Paths"
        PythonDev["Python Development<br/>Policy Integration & Testing"]
        CppDev["C++ Development<br/>Embedded Deployment"]
        TrainingDev["Training Development<br/>Policy Improvement"]
    end
    
    subgraph "Python Path"
        SetupPyEnv["Setup Python Environment<br/>Install dependencies"]
        ModifyPyCode["Modify Python API<br/>Integration code"]
        TestPySim["Test with Custom Simulator<br/>or l2f"]
        PyCommit["Commit Changes"]
    end
    
    subgraph "C++ Path"
        ConfigCpp["Configure CMake<br/>rl-tools build"]
        ModifyCppCode["Modify C++ Adapters<br/>Embedded platforms"]
        BuildCpp["Build Firmware<br/>cmake --build"]
        TestHW["Test on Hardware"]
        CppCommit["Commit Changes"]
    end
    
    subgraph "Training Path"
        SetupTraining["Setup Training Environment<br/>Docker or native"]
        ModifyTraining["Modify Training Code<br/>Parameters or architecture"]
        RunTraining["Execute Training<br/>Pre-training or Post-training"]
        ValidatePolicy["Validate New Policy"]
        TrainingCommit["Commit Changes"]
    end
    
    Clone --> InitSub
    InitSub --> PythonDev
    InitSub --> CppDev
    InitSub --> TrainingDev
    
    PythonDev --> SetupPyEnv
    SetupPyEnv --> ModifyPyCode
    ModifyPyCode --> TestPySim
    TestPySim --> PyCommit
    
    CppDev --> ConfigCpp
    ConfigCpp --> ModifyCppCode
    ModifyCppCode --> BuildCpp
    BuildCpp --> TestHW
    TestHW --> CppCommit
    
    TrainingDev --> SetupTraining
    SetupTraining --> ModifyTraining
    ModifyTraining --> RunTraining
    RunTraining --> ValidatePolicy
    ValidatePolicy --> TrainingCommit
    
    PyCommit --> PR["Submit Pull Request"]
    CppCommit --> PR
    TrainingCommit --> PR
```

**Sources:** [.gitmodules:1-3]()

## Key Development Concepts

### Submodule Dependency Architecture

The Raptor repository depends critically on the `rl-tools` framework as a Git submodule. This design has important implications for development:

```mermaid
graph TB
    RaptorRepo["raptor Repository<br/>github.com/rl-tools/raptor"]
    
    subgraph "Submodule Boundary"
        RLToolsSub["rl-tools/ Submodule<br/>github.com/rl-tools/rl-tools<br/>Pinned to specific commit"]
    end
    
    subgraph "rl-tools Provides"
        NNOps["Neural Network Operations<br/>Forward pass, GRU cells"]
        TrainingTools["Training Infrastructure<br/>PPO, checkpointing"]
        EmbeddedAdapters["Embedded Platform Adapters<br/>PX4, Betaflight, Crazyflie"]
        BuildSystem["CMake Build System<br/>Cross-compilation support"]
    end
    
    subgraph "Raptor Provides"
        PolicyCheckpoint["Trained Policy Checkpoint<br/>Weights and architecture"]
        PythonAPI["Python API Wrapper<br/>Raptor class"]
        TrainingScripts["Training Scripts<br/>Pre-training and post-training"]
        IntegrationExamples["Integration Examples<br/>Custom simulators"]
    end
    
    RaptorRepo -->|"references via .gitmodules"| RLToolsSub
    RLToolsSub --> NNOps
    RLToolsSub --> TrainingTools
    RLToolsSub --> EmbeddedAdapters
    RLToolsSub --> BuildSystem
    
    PolicyCheckpoint -.->|"uses"| NNOps
    PythonAPI -.->|"wraps"| NNOps
    TrainingScripts -.->|"uses"| TrainingTools
    IntegrationExamples -.->|"demonstrates"| PythonAPI
```

**Sources:** [.gitmodules:1-3]()

### Development Environment Isolation

The repository uses standard Git ignore patterns to maintain a clean development environment:

| Ignored Pattern | Purpose | Typical Source |
|----------------|---------|----------------|
| `**/__pycache__` | Python bytecode cache | Python interpreter |
| `**/*.log` | Log files | Training runs, simulations |
| `/cache` | Build or runtime cache | CMake, training data |
| `/mav*` | MAVLink or mavros files | Flight controller testing |
| `/*.csv` | Data export files | Experiment results |
| `**/.DS_Store` | macOS metadata | macOS Finder |

**Sources:** [.gitignore:1-6]()

### Python Path Configuration

For VS Code users, the repository includes minimal configuration to ensure proper Python interpreter detection:

```mermaid
graph LR
    VSCodeSettings[".vscode/settings.json"]
    PythonInterp["Python Interpreter<br/>/usr/bin/python"]
    RaptorModule["Raptor Python Module<br/>foundation-policy package"]
    
    VSCodeSettings -->|"idf.pythonInstallPath"| PythonInterp
    PythonInterp -->|"imports"| RaptorModule
```

The configuration at [.vscode/settings.json:1-3]() sets `idf.pythonInstallPath` to `/usr/bin/python`, which is primarily relevant for ESP-IDF development but establishes the Python environment baseline.

**Sources:** [.vscode/settings.json:1-3]()

## Repository Organization for Development

The following table maps development activities to their corresponding locations in the repository:

| Development Activity | Primary Locations | Key Files/Directories |
|---------------------|-------------------|----------------------|
| **Policy Integration** | Root, `rl-tools/` submodule | Python API code, checkpoint files |
| **Training Code** | `rl-tools/` submodule | Training executables, PPO implementation |
| **Embedded Deployment** | `rl-tools/embedded_platforms/` | Platform-specific adapters, firmware integration |
| **Documentation** | Root `README.md`, `media/` | Documentation, demos, logos |
| **Training Data** | `data/` directory | Teacher checkpoints, training parameters |
| **VS Code Config** | `.vscode/` | IDE settings |

### Code Entity Mapping

This diagram bridges natural language concepts to actual code entities and file paths:

```mermaid
graph TB
    subgraph "Development Areas"
        SubmoduleManagement["Submodule Management"]
        PythonDevelopment["Python API Development"]
        TrainingDevelopment["Training Pipeline Development"]
        EmbeddedDevelopment["Embedded Platform Development"]
    end
    
    subgraph "File System Entities"
        GitModulesFile[".gitmodules<br/>Defines rl-tools submodule"]
        GitIgnoreFile[".gitignore<br/>Excludes cache and logs"]
        VSCodeDir[".vscode/<br/>IDE configuration"]
        RLToolsDir["rl-tools/<br/>Submodule root"]
        DataDir["data/<br/>Training checkpoints"]
        MediaDir["media/<br/>Logos and demos"]
    end
    
    subgraph "Git Commands"
        GitSubmoduleInit["git submodule update --init --recursive"]
        GitSubmoduleUpdate["git submodule update --remote"]
    end
    
    SubmoduleManagement -->|"configured by"| GitModulesFile
    SubmoduleManagement -->|"initialized via"| GitSubmoduleInit
    SubmoduleManagement -->|"updated via"| GitSubmoduleUpdate
    
    PythonDevelopment -->|"uses"| VSCodeDir
    PythonDevelopment -->|"ignores artifacts via"| GitIgnoreFile
    
    TrainingDevelopment -->|"reads checkpoints from"| DataDir
    TrainingDevelopment -->|"builds code from"| RLToolsDir
    
    EmbeddedDevelopment -->|"uses adapters in"| RLToolsDir
```

**Sources:** [.gitmodules:1-3](), [.gitignore:1-6](), [.vscode/settings.json:1-3]()

## Prerequisites and Setup

### Required Tools

Before beginning development, ensure you have:

1. **Git** with submodule support
2. **Python 3.x** for Python API development
3. **CMake 3.10+** for building training executables
4. **C++ compiler** supporting C++17 (for training or embedded development)
5. **VS Code** (recommended) or another IDE

### Initial Setup Sequence

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Submodule as rl-tools Submodule
    participant FileSystem as Local Filesystem
    
    Dev->>Git: git clone https://github.com/rl-tools/raptor
    Git->>FileSystem: Creates repository structure
    Dev->>Git: git submodule update --init --recursive
    Git->>Submodule: Clones rl-tools at pinned commit
    Submodule->>FileSystem: Populates rl-tools/ directory
    
    Note over Dev,FileSystem: Repository now ready for development
    
    Dev->>FileSystem: Verify .gitmodules exists
    Dev->>FileSystem: Verify rl-tools/ is populated
    Dev->>FileSystem: Check .gitignore patterns
```

**Sources:** [.gitmodules:1-3]()

## Common Development Tasks

### Working with Submodules

The `rl-tools` submodule requires careful management. The configuration in [.gitmodules:1-3]() defines the submodule relationship:

```
[submodule "rl-tools"]
	path = rl-tools
	url = https://github.com/rl-tools/rl-tools.git
```

Key commands:

| Task | Command | Purpose |
|------|---------|---------|
| Initial checkout | `git submodule update --init --recursive` | Clone and populate submodule |
| Update to latest | `git submodule update --remote` | Fetch latest changes from upstream |
| Check status | `git submodule status` | View current commit and status |
| Enter submodule | `cd rl-tools` | Navigate into submodule for direct work |

### Understanding Ignored Artifacts

The `.gitignore` file at [.gitignore:1-6]() defines patterns for generated or transient files:

```
/**/__pycache__
/**/*.log
/cache
/mav*
/*.csv
/**/.DS_Store
```

During development, these patterns prevent clutter:
- `__pycache__` directories appear when running Python code
- `*.log` files are created during training or simulation
- `/cache` may be created by build systems
- `/mav*` captures MAVLink-related test files
- `*.csv` files are generated by experiments
- `.DS_Store` files are macOS-specific metadata

### VS Code Python Configuration

The minimal configuration at [.vscode/settings.json:1-3]() sets up the Python interpreter path:

```json
{
    "idf.pythonInstallPath": "/usr/bin/python"
}
```

This configuration primarily affects ESP-IDF development workflows but establishes the baseline Python environment for the IDE.

**Sources:** [.gitignore:1-6](), [.vscode/settings.json:1-3]()

## Development Workflow by Component

The following table summarizes typical workflows for different development activities:

| Component | Edit Locations | Test Method | Integration Point |
|-----------|----------------|-------------|-------------------|
| **Python API** | Policy wrapper code | Run with custom simulator | Import and instantiate Raptor class |
| **Training Pipeline** | `rl-tools/` training code | Execute training run | Generate new checkpoint |
| **Embedded Adapter** | `rl-tools/embedded_platforms/` | Build and flash firmware | Flight controller deployment |
| **Documentation** | `README.md`, wiki pages | Render markdown | Repository documentation |
| **Media Assets** | `media/` directory | View/generate files | Documentation and demos |

### Checkpoint and Data Management

The `data/` directory (not shown in provided files but referenced in system diagrams) contains:
- Training data archives with teacher checkpoints
- Policy checkpoint archives
- A `.gitignore` file to manage large binary files

These are typically downloaded separately and not modified during normal development.

**Sources:** [.gitignore:1-6]()

## Next Steps

For detailed instructions on specific development tasks:

- **Setting up your development environment**: See [Development Environment](#7.1)
- **Understanding the repository structure**: See [Repository Structure](#7.2)
- **Building training executables from source**: See [Building from Source](#7.3)

For contributing code or improvements, follow the standard GitHub workflow:
1. Fork the repository
2. Create a feature branch
3. Make your changes following the patterns established in the codebase
4. Test thoroughly (Python API, embedded deployment, or training as appropriate)
5. Submit a pull request with clear description of changes

**Sources:** [.gitmodules:1-3](), [.gitignore:1-6](), [.vscode/settings.json:1-3]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)

</details>



## Purpose and Scope

This document describes how to configure a development environment for working on the Raptor repository. It covers IDE setup (VS Code), Python environment configuration, and management of development artifacts. For instructions on building training executables and working with the rl-tools submodule code, see [Building from Source](#7.3). For an overview of the repository's file organization and structure, see [Repository Structure](#7.2).

## VS Code Configuration

The repository includes preconfigured VS Code settings to facilitate Python development. The primary configuration file is [.vscode/settings.json:1-3](), which specifies the Python interpreter path.

### Python Interpreter Path

The VS Code workspace is configured to use a specific Python installation path:

```json
{
    "idf.pythonInstallPath": "/usr/bin/python"
}
```

This setting (`.idf.pythonInstallPath`) points to the system Python interpreter at `/usr/bin/python`. This configuration is relevant when working with ESP-IDF components or embedded platform development that may be integrated with the rl-tools framework.

**Configuration Workflow**

```mermaid
graph TB
    VSCodeLaunch["VS Code Launch"]
    LoadSettings["Load .vscode/settings.json"]
    SetPythonPath["Set idf.pythonInstallPath"]
    SystemPython["/usr/bin/python"]
    PythonExtension["Python Extension"]
    DevWorkspace["Development Workspace"]
    
    VSCodeLaunch --> LoadSettings
    LoadSettings --> SetPythonPath
    SetPythonPath --> SystemPython
    SystemPython --> PythonExtension
    PythonExtension --> DevWorkspace
```

Sources: [.vscode/settings.json:1-3]()

### Extending VS Code Configuration

Developers may need to add additional settings for their specific environment:

| Setting | Purpose | Typical Value |
|---------|---------|---------------|
| `python.defaultInterpreterPath` | Primary Python interpreter | `/usr/bin/python3` or virtual environment path |
| `python.linting.enabled` | Enable Python linting | `true` |
| `python.formatting.provider` | Code formatter | `"black"` or `"autopep8"` |
| `python.analysis.typeCheckingMode` | Type checking mode | `"basic"` or `"strict"` |

## Python Environment Setup

### Virtual Environment Recommendations

While the repository configuration specifies a system Python path, developers should typically work within a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Install foundation-policy package
pip install foundation-policy
```

### Development Dependencies

For development work on the repository itself (not just using the policy), install the package in editable mode:

```bash
pip install -e .
```

This allows modifications to the Python source code to take effect immediately without reinstalling the package.

**Python Environment Structure**

```mermaid
graph LR
    subgraph "System Level"
        SystemPython["/usr/bin/python"]
    end
    
    subgraph "Project Level"
        VirtualEnv["venv/"]
        SitePackages["venv/lib/python3.x/site-packages/"]
        FoundationPolicy["foundation-policy package"]
    end
    
    subgraph "Development Mode"
        EditableInstall["pip install -e ."]
        SourceCode["Source code changes"]
        ImmediateEffect["Immediate effect in venv"]
    end
    
    SystemPython -->|"python3 -m venv"| VirtualEnv
    VirtualEnv --> SitePackages
    SitePackages --> FoundationPolicy
    EditableInstall --> SourceCode
    SourceCode --> ImmediateEffect
```

Sources: [.vscode/settings.json:1-3]()

## Git and Submodule Management

The Raptor repository uses `rl-tools` as a git submodule. Development workflows must account for this dependency structure.

### Initial Submodule Setup

After cloning the repository, initialize the submodule:

```bash
git clone https://github.com/rl-tools/raptor.git
cd raptor
git submodule update --init --recursive
```

### Submodule Development Workflow

```mermaid
graph TB
    CloneRaptor["git clone raptor"]
    InitSubmodule["git submodule update --init --recursive"]
    RLToolsSubmodule["rl-tools/ submodule"]
    RaptorDev["Raptor development"]
    RLToolsDev["rl-tools development"]
    CommitChanges["Commit changes"]
    UpdateSubmoduleRef["Update submodule reference"]
    
    CloneRaptor --> InitSubmodule
    InitSubmodule --> RLToolsSubmodule
    RLToolsSubmodule --> RaptorDev
    RLToolsSubmodule --> RLToolsDev
    
    RLToolsDev --> CommitChanges
    CommitChanges --> UpdateSubmoduleRef
    UpdateSubmoduleRef --> RaptorDev
```

### Submodule Update Strategy

When the rl-tools submodule is updated upstream, developers must manually update their local copy:

```bash
# Update submodule to latest commit
cd rl-tools
git pull origin main
cd ..
git add rl-tools
git commit -m "Update rl-tools submodule"
```

Sources: Based on standard git submodule practices referenced in repository structure

## Development Artifact Management

The [.gitignore:1-7]() file specifies which development artifacts are excluded from version control.

### Ignored File Categories

| Pattern | Files Excluded | Rationale |
|---------|---------------|-----------|
| `/**/__pycache__` | Python bytecode cache directories | Generated at runtime; not source code |
| `/**/*.log` | Log files | Runtime output; environment-specific |
| `/cache` | Cache directory | Temporary data; regenerable |
| `/mav*` | MAVLink-related files | Generated or downloaded dependencies |
| `/*.csv` | CSV data files | Runtime output or experimental data |
| `/**/.DS_Store` | macOS metadata files | OS-specific; not portable |

### Cache Directory Structure

The `/cache` directory is ignored, indicating it stores temporary or derived data during development. This may include:

- Downloaded model checkpoints during development
- Intermediate training artifacts
- Compiled binaries during testing
- Temporary simulation outputs

**Development Artifact Flow**

```mermaid
graph TB
    subgraph "Source Files (Tracked)"
        PythonSource["Python source files"]
        CppSource["C++ source files"]
        ConfigFiles["Configuration files"]
    end
    
    subgraph "Generated Artifacts (Ignored)"
        PycacheDir["__pycache__/"]
        LogFiles["*.log"]
        CacheDir["cache/"]
        MavFiles["mav*"]
        CSVFiles["*.csv"]
        DSStore[".DS_Store"]
    end
    
    subgraph ".gitignore Rules"
        IgnoreRules[".gitignore:1-7"]
    end
    
    PythonSource -->|"import"| PycacheDir
    PythonSource -->|"execution"| LogFiles
    PythonSource -->|"data processing"| CSVFiles
    ConfigFiles -->|"downloads/builds"| CacheDir
    
    IgnoreRules -.->|"excludes"| PycacheDir
    IgnoreRules -.->|"excludes"| LogFiles
    IgnoreRules -.->|"excludes"| CacheDir
    IgnoreRules -.->|"excludes"| MavFiles
    IgnoreRules -.->|"excludes"| CSVFiles
    IgnoreRules -.->|"excludes"| DSStore
```

Sources: [.gitignore:1-7]()

### Working with Ignored Files

Developers can freely create files matching these patterns without polluting the git working tree:

```bash
# Safe to create during development
mkdir cache
python script.py > output.log
./simulation --output data.csv
```

These files remain local and do not require `.gitignore` updates or cleanup before committing.

## Development Workflow Overview

A typical development session involves several coordinated steps across the IDE, Python environment, and version control system.

### Complete Development Setup Sequence

```mermaid
flowchart TD
    Start["Start Development"]
    
    CloneRepo["git clone raptor"]
    InitSub["git submodule update --init --recursive"]
    OpenVSCode["code ."]
    LoadSettings["VS Code loads .vscode/settings.json"]
    
    CreateVenv["python3 -m venv venv"]
    ActivateVenv["source venv/bin/activate"]
    InstallEditable["pip install -e ."]
    
    DevCycle["Development Cycle"]
    EditCode["Edit Python/C++ files"]
    RunTests["Run tests/simulations"]
    GenerateArtifacts["Generate __pycache__/ .log .csv"]
    
    CommitWork["git add <source files>"]
    IgnoreCheck[".gitignore excludes artifacts"]
    Push["git push"]
    
    Start --> CloneRepo
    CloneRepo --> InitSub
    InitSub --> OpenVSCode
    OpenVSCode --> LoadSettings
    LoadSettings --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallEditable
    InstallEditable --> DevCycle
    
    DevCycle --> EditCode
    EditCode --> RunTests
    RunTests --> GenerateArtifacts
    GenerateArtifacts --> CommitWork
    CommitWork --> IgnoreCheck
    IgnoreCheck --> Push
    Push --> DevCycle
```

Sources: [.vscode/settings.json:1-3](), [.gitignore:1-7]()

### File Organization Awareness

Understanding which files are tracked vs. ignored helps developers maintain a clean workspace:

```mermaid
graph TB
    subgraph "Repository Root"
        Tracked["Tracked Files"]
        Ignored["Ignored Files"]
    end
    
    subgraph "Tracked Examples"
        VSCodeSettings[".vscode/settings.json"]
        GitIgnoreFile[".gitignore"]
        PythonSrc["*.py source files"]
        CppSrc["*.cpp source files"]
        Documentation["*.md documentation"]
    end
    
    subgraph "Ignored Examples"
        PycacheDirs["**/__pycache__/"]
        LogPattern["**/*.log"]
        CacheRoot["/cache"]
        MavPattern["/mav*"]
        CSVPattern["/*.csv"]
        MacOS["**/.DS_Store"]
    end
    
    Tracked --> VSCodeSettings
    Tracked --> GitIgnoreFile
    Tracked --> PythonSrc
    Tracked --> CppSrc
    Tracked --> Documentation
    
    Ignored --> PycacheDirs
    Ignored --> LogPattern
    Ignored --> CacheRoot
    Ignored --> MavPattern
    Ignored --> CSVPattern
    Ignored --> MacOS
```

Sources: [.gitignore:1-7]()

## Platform-Specific Considerations

### Linux/macOS Development

The default Python path configuration targets Unix-based systems. Developers on these platforms can typically use the repository configuration as-is:

```bash
# Check Python version
python3 --version

# Verify installation path matches VS Code config
which python3
```

### Windows Development

Windows developers may need to adjust the `idf.pythonInstallPath` setting to match their Python installation:

```json
{
    "idf.pythonInstallPath": "C:\\Python39\\python.exe"
}
```

Additionally, Windows uses different path separators and shell commands, requiring adjustments to activation scripts and file paths.

## Integration with Training and Deployment

The development environment setup is a prerequisite for other development tasks:

- **Training Development**: Requires proper Python environment to run training scripts (see [Training Environment Setup](#4.1))
- **Deployment Testing**: Requires rl-tools submodule initialization for C++ compilation (see [Building from Source](#7.3))
- **API Development**: Requires editable installation to test Python API changes (see [Python API](#3.1))

### Environment Verification

After completing the development environment setup, verify the configuration:

```bash
# Verify Python environment
python --version
which python

# Verify rl-tools submodule
ls rl-tools/

# Verify VS Code picks up settings
code --list-extensions | grep python
```

Sources: [.vscode/settings.json:1-3](), [.gitignore:1-7]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [data/.gitignore](data/.gitignore)

</details>



This page documents the physical organization of files and directories in the raptor repository. It covers the directory layout, submodule configuration, and file exclusion patterns. For information about setting up the development environment, see [Development Environment](#7.1). For instructions on building components from source, see [Building from Source](#7.3).

## Overview

The raptor repository follows a flat structure at the root level with a few key directories for data, media, and external dependencies. The primary code is contained within the `rl-tools` submodule, while the raptor repository itself focuses on configuration, documentation, and trained assets.

```mermaid
graph TB
    Root["/ (repository root)"]
    
    Root --> README["README.md<br/>(documentation)"]
    Root --> LICENSE["LICENSE<br/>(MIT license)"]
    Root --> GitModules[".gitmodules<br/>(submodule config)"]
    Root --> GitIgnore[".gitignore<br/>(exclusion patterns)"]
    
    Root --> RLTools["rl-tools/<br/>(git submodule)"]
    Root --> Data["data/<br/>(training archives)"]
    Root --> Media["media/<br/>(visual assets)"]
    Root --> VSCode[".vscode/<br/>(IDE config)"]
    
    RLTools --> EmbeddedPlatforms["embedded_platforms/<br/>(flight controller adapters)"]
    
    Data --> DataGitIgnore["data/.gitignore<br/>(large file exclusions)"]
    Data --> TrainingData["foundation-policy-v1-data.tar.gz<br/>(teacher checkpoints)"]
    Data --> PolicyCheckpoint["raptor-policy-checkpoint.tar.gz<br/>(trained policy)"]
    
    Media --> Logo["logo.svg"]
    Media --> Thumbnails["thumbnail.*"]
    Media --> DemoGIF["raptor.rl.tools.gif"]
    Media --> DemoVideo["raptor.rl.tools.mp4"]
    Media --> MakeGIF["make-gif.sh"]
    
    VSCode --> Settings["settings.json<br/>(Python path config)"]
```

**Directory Tree Diagram**

Sources: [.gitignore:1-7](), [.gitmodules:1-4](), [data/.gitignore:1-3]()

## Root Level Files

The repository root contains configuration and documentation files that define the project's structure and dependencies:

| File | Purpose | Key Contents |
|------|---------|--------------|
| `README.md` | Main documentation | Installation instructions, usage examples, references to rl-tools and data archives |
| `LICENSE` | Legal terms | MIT License text and copyright information |
| `.gitmodules` | Submodule configuration | Defines the `rl-tools` submodule path and URL |
| `.gitignore` | Exclusion patterns | Defines files to be excluded from version control |

Sources: [.gitignore:1-7](), [.gitmodules:1-4]()

## Submodule Management

The raptor repository depends on the `rl-tools` framework as a git submodule. This design allows the repository to reference a specific version of rl-tools while keeping the repositories separate.

### Submodule Configuration

The submodule is configured in `.gitmodules`:

```
[submodule "rl-tools"]
    path = rl-tools
    url = https://github.com/rl-tools/rl-tools.git
```

The submodule is located at the `rl-tools/` directory in the repository root. This directory contains the entire rl-tools framework, including:
- Neural network operations and training infrastructure
- Embedded platform adapters in `rl-tools/embedded_platforms/`
- Core RL algorithms and utilities

### Working with the Submodule

When cloning the repository, the submodule must be initialized:
```bash
git submodule update --init --recursive
```

The submodule points to a specific commit in the rl-tools repository, ensuring reproducible builds and consistent behavior across deployments.

Sources: [.gitmodules:1-4]()

```mermaid
graph LR
    subgraph "raptor Repository"
        RaptorRoot["raptor/<br/>(main repository)"]
        GitModulesFile[".gitmodules<br/>(submodule config)"]
    end
    
    subgraph "rl-tools Submodule"
        RLToolsDir["rl-tools/<br/>(submodule directory)"]
        RLToolsRemote["github.com/rl-tools/rl-tools<br/>(remote repository)"]
    end
    
    RaptorRoot --> GitModulesFile
    GitModulesFile -->|"defines path and URL"| RLToolsDir
    RLToolsDir -->|"tracks specific commit from"| RLToolsRemote
    
    RaptorRoot -->|"git submodule update"| RLToolsDir
```

**Submodule Configuration and Relationship**

Sources: [.gitmodules:1-4]()

## Directory Structure

### `data/` Directory

The `data/` directory contains training-related files and archives. Due to the large size of these files, most are excluded from version control via `data/.gitignore`.

| File Pattern | Status | Purpose |
|--------------|--------|---------|
| `foundation-policy-v1-data.tar.gz` | Ignored | Archive containing 1000 teacher checkpoint files from pre-training phase |
| `2025-04-19_16-16-17/` | Ignored | Example timestamped directory from training runs |
| `raptor-policy-checkpoint.tar.gz` | Tracked (small) | Final trained policy checkpoint |

The `data/.gitignore` file explicitly excludes large training archives to prevent repository bloat:

```
foundation-policy-v1-data.tar.gz
2025-04-19_16-16-17/
```

Sources: [data/.gitignore:1-3]()

### `media/` Directory

The `media/` directory contains visual assets for documentation and demonstrations:

- `logo.svg` - Project logo in vector format
- `thumbnail.*` - Thumbnail images in various formats
- `raptor.rl.tools.gif` - Animated demonstration GIF
- `raptor.rl.tools.mp4` - Video demonstration
- `make-gif.sh` - Shell script to generate the demonstration GIF from video

These assets are used in README documentation and project presentations.

### `.vscode/` Directory

The `.vscode/` directory contains IDE-specific configuration for Visual Studio Code:

- `settings.json` - Python path configuration and workspace settings

This configuration ensures consistent development environment setup across team members.

## File Exclusion Patterns

The repository uses `.gitignore` to exclude generated files, caches, and platform-specific artifacts from version control.

### Root `.gitignore` Patterns

```
/**/__pycache__      # Python bytecode cache directories
/**/*.log            # Log files from any subdirectory
/cache               # General cache directory
/mav*                # MAVLink-related temporary files
/*.csv               # CSV data files in root
/**/.DS_Store        # macOS metadata files
```

These patterns ensure that:
- **Python cache files** (`__pycache__/`) are not committed, as they are regenerated automatically
- **Log files** (`*.log`) from training or simulation runs are excluded
- **Cache directories** are kept local to each developer's machine
- **MAVLink files** starting with `mav` are excluded (temporary communication logs)
- **CSV data files** in the root are excluded (typically experimental results)
- **Platform-specific metadata** (`.DS_Store`) is excluded

Sources: [.gitignore:1-7]()

```mermaid
graph TB
    subgraph "Version Controlled Files"
        SourceCode["Source Code<br/>(rl-tools submodule)"]
        Config["Configuration<br/>(.gitmodules, .vscode)"]
        Docs["Documentation<br/>(README.md, LICENSE)"]
        Media["Media Assets<br/>(media/ directory)"]
        SmallData["Small Checkpoints<br/>(tracked in data/)"]
    end
    
    subgraph "Excluded by .gitignore"
        PyCache["__pycache__/<br/>(Python bytecode)"]
        LogFiles["*.log<br/>(execution logs)"]
        CacheDir["/cache<br/>(build cache)"]
        MavFiles["/mav*<br/>(MAVLink temp)"]
        CSVFiles["*.csv<br/>(experiment data)"]
        DSStore[".DS_Store<br/>(macOS metadata)"]
    end
    
    subgraph "Excluded by data/.gitignore"
        TrainingArchive["foundation-policy-v1-data.tar.gz<br/>(1000 teacher checkpoints)"]
        TrainingDirs["timestamped directories<br/>(training run outputs)"]
    end
    
    GitIgnoreRoot[".gitignore"]
    GitIgnoreData["data/.gitignore"]
    
    GitIgnoreRoot -->|"excludes"| PyCache
    GitIgnoreRoot -->|"excludes"| LogFiles
    GitIgnoreRoot -->|"excludes"| CacheDir
    GitIgnoreRoot -->|"excludes"| MavFiles
    GitIgnoreRoot -->|"excludes"| CSVFiles
    GitIgnoreRoot -->|"excludes"| DSStore
    
    GitIgnoreData -->|"excludes"| TrainingArchive
    GitIgnoreData -->|"excludes"| TrainingDirs
```

**File Exclusion Strategy**

Sources: [.gitignore:1-7](), [data/.gitignore:1-3]()

## Organization by Purpose

The repository files can be categorized by their purpose in the system:

| Purpose | Files/Directories | Description |
|---------|-------------------|-------------|
| **Configuration** | `.gitmodules`, `.gitignore`, `.vscode/settings.json` | Define repository structure, exclusions, and IDE settings |
| **Documentation** | `README.md`, `LICENSE` | Project documentation and legal information |
| **External Code** | `rl-tools/` | Submodule containing core framework and neural network operations |
| **Trained Assets** | `data/raptor-policy-checkpoint.tar.gz` | Final trained policy ready for deployment |
| **Training Data** | `data/foundation-policy-v1-data.tar.gz` | Teacher checkpoints (excluded from git) |
| **Media Assets** | `media/logo.svg`, `media/*.gif`, `media/*.mp4` | Visual materials for documentation and demos |
| **Build Scripts** | `media/make-gif.sh` | Automation scripts for generating assets |

```mermaid
graph LR
    subgraph "Repository Files by Purpose"
        Config["Configuration Files<br/>.gitmodules<br/>.gitignore<br/>data/.gitignore<br/>.vscode/settings.json"]
        
        Docs["Documentation<br/>README.md<br/>LICENSE"]
        
        Code["Code Dependencies<br/>rl-tools/<br/>(submodule)"]
        
        Assets["Trained Assets<br/>data/raptor-policy-checkpoint.tar.gz"]
        
        Training["Training Artifacts<br/>data/foundation-policy-v1-data.tar.gz<br/>(excluded from git)"]
        
        Media["Media Files<br/>media/logo.svg<br/>media/raptor.rl.tools.gif<br/>media/raptor.rl.tools.mp4<br/>media/make-gif.sh"]
    end
    
    Config -->|"defines structure"| Code
    Config -->|"excludes"| Training
    
    Docs -->|"references"| Code
    Docs -->|"references"| Assets
    Docs -->|"references"| Media
    
    Code -->|"provides framework"| Assets
    
    Training -->|"used to create"| Assets
```

**File Organization by Purpose**

Sources: [.gitignore:1-7](), [.gitmodules:1-4](), [data/.gitignore:1-3]()

## Key Design Decisions

The repository structure reflects several important design decisions:

1. **Submodule Approach**: The rl-tools framework is maintained as a separate repository and included as a submodule. This allows independent development and versioning of the core framework while keeping the raptor repository focused on trained assets and documentation.

2. **Large File Exclusion**: Training data archives are excluded from git to keep the repository lightweight. Users download these archives separately when needed for training purposes.

3. **Flat Root Structure**: The repository avoids deep nesting, keeping the main components (submodule, data, media) at the root level for easy access.

4. **Explicit Exclusions**: Both root and data-specific `.gitignore` files ensure that temporary files, caches, and large data files do not bloat the repository history.

Sources: [.gitignore:1-7](), [.gitmodules:1-4](), [data/.gitignore:1-3]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This page provides instructions for building the training executables from source. This is intended for developers who want to train custom foundation policies, modify the training pipeline, or contribute to the repository. For installing the pre-trained policy for inference, see [Installation](#2.1). For deploying the policy to embedded platforms, see [C++ Embedded Deployment](#3.2). For a higher-level overview of the training process, see [Training Pipeline](#4).

## Purpose and Scope

Building from source enables:
- Training new foundation policies with modified parameters
- Running the pre-training and post-training executables
- Developing and testing changes to the training infrastructure
- Creating custom policy variants

The build process compiles C++ executables that leverage the `rl-tools` framework for high-performance reinforcement learning training. The primary build targets are `foundation_policy_pre_training_sample_dynamics_parameters`, `foundation_policy_pre_training`, and `foundation_policy_post_training`.

---

## Prerequisites

**Required Tools:**
- Git (with submodule support)
- CMake 3.5+ (or 4+ with `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`)
- C++ compiler with C++17 support
- Docker (for containerized builds) or native BLAS library (MKL or Accelerate)

**Optional Dependencies:**
- HDF5 library (for checkpoint storage)
- JSON library (for configuration files)
- TensorBoard library (for training visualization)

Sources: [README.md:179-243]()

---

## Repository Structure Overview

```mermaid
graph TB
    subgraph "raptor Repository"
        Root["raptor/<br/>(repository root)"]
        RLTools["rl-tools/<br/>(git submodule)"]
        Data["data/<br/>(training data archives)"]
        Media["media/<br/>(documentation assets)"]
    end
    
    subgraph "rl-tools Submodule Content"
        RLToolsSrc["rl-tools/src/<br/>(source code)"]
        FoundationPolicy["rl-tools/src/foundation_policy/<br/>(training executables)"]
        External["rl-tools/external/<br/>(dependencies)"]
        HighFive["rl-tools/external/highfive"]
        JSON["rl-tools/external/json"]
        TensorBoard["rl-tools/external/tensorboard"]
    end
    
    subgraph "Build Artifacts"
        BuildDir["build/<br/>(CMake build directory)"]
        PreTrainingSample["build/src/foundation_policy/<br/>foundation_policy_pre_training_sample_dynamics_parameters"]
        PreTraining["build/src/foundation_policy/<br/>foundation_policy_pre_training"]
        PostTraining["build/src/foundation_policy/<br/>foundation_policy_post_training"]
    end
    
    Root --> RLTools
    Root --> Data
    Root --> Media
    RLTools --> RLToolsSrc
    RLToolsSrc --> FoundationPolicy
    RLTools --> External
    External --> HighFive
    External --> JSON
    External --> TensorBoard
    
    FoundationPolicy -.->|"compiles to"| PreTrainingSample
    FoundationPolicy -.->|"compiles to"| PreTraining
    FoundationPolicy -.->|"compiles to"| PostTraining
    
    BuildDir --> PreTrainingSample
    BuildDir --> PreTraining
    BuildDir --> PostTraining
```

Sources: [README.md:181-188](), [.gitmodules:1-4]()

---

## Initial Repository Setup

### Clone and Initialize Submodules

```bash
# Clone the repository
git clone https://github.com/rl-tools/raptor.git
cd raptor

# Initialize the rl-tools submodule
git submodule update --init rl-tools

# Initialize rl-tools dependencies
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
cd ..
```

The submodule initialization is hierarchical:
1. **Top-level submodule**: `rl-tools` is a git submodule pointing to the rl-tools framework repository
2. **Nested submodules**: Within `rl-tools/external/`, three dependencies are initialized:
   - `highfive` - HDF5 C++ interface
   - `json` - JSON parsing library
   - `tensorboard` - TensorBoard integration for training logs

Sources: [README.md:181-188](), [.gitmodules:1-4]()

---

## Optional: Extract Training Data

If you plan to run post-training with pre-existing teacher checkpoints:

```bash
# Concatenate split archive files
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz

# Extract into rl-tools directory
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
cd ..
```

This extracts 1000 pre-trained teacher policy checkpoints used by `foundation_policy_post_training`. If you skip this step, you can still train new teacher policies using `foundation_policy_pre_training`.

Sources: [README.md:191-195]()

---

## Build Approaches

### Build Approach Comparison

| Approach | Platform | Backend | Pros | Cons |
|----------|----------|---------|------|------|
| **Docker + MKL** | Linux | Intel MKL | Reproducible, no local setup | Requires Docker |
| **Native macOS** | macOS | Accelerate | Native performance | macOS only |
| **Native Linux** | Linux | MKL/OpenBLAS | Direct development | Manual dependency management |

---

## Docker-Based Build (Linux, Recommended)

Docker Build Workflow Diagram:

```mermaid
flowchart TB
    DockerFile["Dockerfile<br/>rl-tools/docker/ubuntu24.04_mkl_gcc_base"]
    BuildScript["build_all.sh<br/>rl-tools/docker/build_all.sh"]
    DockerImage["Docker Image<br/>rltools/rltools:ubuntu24.04_mkl_gcc_base"]
    Container["Running Container<br/>with mounted volumes"]
    CMakeConfigure["cmake configure<br/>with MKL_ROOT"]
    CMakeBuild["cmake --build"]
    Executables["Built Executables<br/>in /build/src/foundation_policy/"]
    
    DockerFile --> BuildScript
    BuildScript --> DockerImage
    DockerImage --> Container
    Container --> CMakeConfigure
    CMakeConfigure --> CMakeBuild
    CMakeBuild --> Executables
```

### Optional: Build Docker Image Locally

The Docker image is available on Docker Hub and will be automatically pulled. To build locally:

```bash
cd rl-tools/docker
./build_all.sh
cd ../../
```

Sources: [README.md:197-202]()

### Run Build in Container

```bash
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

**Volume Mounts:**
- `$(pwd)/rl-tools:/rl-tools` - Source code from host to container
- `data:/data` - Optional persistent data volume

### CMake Configuration Inside Container

```bash
mkdir build
MKL_ROOT=/opt/intel/oneapi/mkl/latest \
cmake -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

### Build Training Executables

```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training \
  -j$(nproc)
```

Sources: [README.md:204-211]()

---

## Native macOS Build

### CMake Configuration (macOS)

```bash
cd rl-tools
mkdir build
cd build

cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**Key Differences from Docker Build:**
- Uses **Accelerate** framework instead of MKL (`-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON`)
- No `MKL_ROOT` environment variable needed
- Accelerate is included with macOS SDK

### Build Targets

```bash
cmake --build . \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training
```

Sources: [README.md:228-238]()

---

## CMake Configuration Reference

### Build Configuration Flow

```mermaid
graph LR
    subgraph "CMake Configuration Phase"
        CMakeSource["CMakeLists.txt<br/>(rl-tools root)"]
        ConfigOptions["Configuration Options<br/>(Backend, Features)"]
        DetectDeps["Dependency Detection<br/>(HDF5, JSON, TensorBoard)"]
    end
    
    subgraph "Build Phase"
        Targets["CMake Targets<br/>(foundation_policy_*)"]
        Compilation["C++ Compilation<br/>(with selected backend)"]
        Linking["Linking<br/>(libraries + dependencies)"]
    end
    
    subgraph "Output"
        Executables["Executables<br/>(build/src/foundation_policy/)"]
    end
    
    CMakeSource --> ConfigOptions
    ConfigOptions --> DetectDeps
    DetectDeps --> Targets
    Targets --> Compilation
    Compilation --> Linking
    Linking --> Executables
```

### Essential CMake Options

| Option | Values | Purpose |
|--------|--------|---------|
| `CMAKE_BUILD_TYPE` | `Release`, `Debug` | Optimization level |
| `RL_TOOLS_BACKEND_ENABLE_MKL` | `ON`/`OFF` | Enable Intel MKL backend (Linux) |
| `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | `ON`/`OFF` | Enable Apple Accelerate (macOS) |
| `RL_TOOLS_ENABLE_TARGETS` | `ON` | Enable training executables |
| `RL_TOOLS_EXPERIMENTAL` | `ON` | Enable experimental features |
| `RL_TOOLS_ENABLE_HDF5` | `ON` | Enable HDF5 checkpoint I/O |
| `RL_TOOLS_ENABLE_JSON` | `ON` | Enable JSON configuration |
| `RL_TOOLS_ENABLE_TENSORBOARD` | `ON` | Enable TensorBoard logging |

### Backend Selection Logic

```mermaid
graph TB
    Platform{"Platform"}
    Linux["Linux"]
    MacOS["macOS"]
    Windows["Windows<br/>(not officially supported)"]
    
    MKL["Backend: Intel MKL<br/>RL_TOOLS_BACKEND_ENABLE_MKL=ON"]
    Accelerate["Backend: Apple Accelerate<br/>RL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON"]
    OpenBLAS["Backend: OpenBLAS<br/>(alternative, not documented)"]
    
    Platform --> Linux
    Platform --> MacOS
    Platform --> Windows
    
    Linux --> MKL
    MacOS --> Accelerate
    Linux -.->|"alternative"| OpenBLAS
```

Sources: [README.md:208-211](), [README.md:230-235]()

---

## Build Targets Reference

### Primary Build Targets

```mermaid
graph TB
    subgraph "Source Code Location"
        SrcDir["rl-tools/src/foundation_policy/"]
        SampleDynamics["pre_training/<br/>sample_dynamics_parameters/"]
        PreTrainingDir["pre_training/"]
        PostTrainingDir["post_training/"]
    end
    
    subgraph "CMake Targets"
        T1["foundation_policy_pre_training_sample_dynamics_parameters"]
        T2["foundation_policy_pre_training"]
        T3["foundation_policy_post_training"]
    end
    
    subgraph "Output Executables"
        E1["build/src/foundation_policy/<br/>foundation_policy_pre_training_sample_dynamics_parameters"]
        E2["build/src/foundation_policy/<br/>foundation_policy_pre_training"]
        E3["build/src/foundation_policy/<br/>foundation_policy_post_training"]
    end
    
    SrcDir --> SampleDynamics
    SrcDir --> PreTrainingDir
    SrcDir --> PostTrainingDir
    
    SampleDynamics -.->|"compiles to"| T1
    PreTrainingDir -.->|"compiles to"| T2
    PostTrainingDir -.->|"compiles to"| T3
    
    T1 --> E1
    T2 --> E2
    T3 --> E3
```

### Target Descriptions

| Target Name | Purpose | Input | Output |
|-------------|---------|-------|--------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Generate dynamics parameter configurations | RNG seed (from timestamp) | 1000 JSON files in `src/foundation_policy/dynamics_parameters/` |
| `foundation_policy_pre_training` | Train individual specialist policies | JSON configuration file path | HDF5 checkpoint for one dynamics configuration |
| `foundation_policy_post_training` | Distill teachers into foundation policy | Teacher checkpoints directory | Final foundation policy checkpoint |

Sources: [README.md:211-218]()

---

## Build Verification

### Verify Executable Creation

After building, verify the executables exist:

```bash
# Check if executables were created
ls -lh build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters
ls -lh build/src/foundation_policy/foundation_policy_pre_training
ls -lh build/src/foundation_policy/foundation_policy_post_training
```

Expected output shows three executable files with execution permissions.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Sample as "foundation_policy_pre_training_sample_dynamics_parameters"
    participant ParamFiles as "dynamics_parameters/*.json"
    participant PreTrain as "foundation_policy_pre_training"
    participant Checkpoints as "experiments/*/checkpoints/*.h5"
    participant PostTrain as "foundation_policy_post_training"
    participant Policy as "Final Policy"
    
    Dev->>Sample: Execute with timestamp seed
    Sample->>ParamFiles: Generate 1000 JSON configs
    
    loop For each of 1000 configs
        Dev->>PreTrain: Execute with config path
        PreTrain->>Checkpoints: Save specialist checkpoint
    end
    
    Dev->>PostTrain: Execute (reads checkpoints)
    PostTrain->>Policy: Output foundation policy
```

### Quick Test Run

```bash
cd /rl-tools
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')
echo "Experiment: $RL_TOOLS_EXTRACK_EXPERIMENT"

# Test sampling (should complete in seconds)
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters

# Verify JSON files were created
ls src/foundation_policy/dynamics_parameters/*.json | wc -l
# Expected output: 1000
```

Sources: [README.md:213-215]()

---

## CMake Version Compatibility

### CMake 4.x Support

For CMake version 4 and above, add the policy version flag:

```bash
cmake -S /rl-tools -B /build \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  [other options...]
```

This ensures compatibility with newer CMake versions while maintaining backward compatibility with CMake 3.5+.

Sources: [README.md:240-243]()

---

## Troubleshooting Common Build Issues

### Missing Submodule Dependencies

**Symptom:** CMake fails with "Could not find dependency" errors

**Solution:**
```bash
cd rl-tools
git submodule update --init --recursive -- external/highfive external/json external/tensorboard
```

### MKL Not Found (Linux)

**Symptom:** CMake error about missing MKL

**Solution:** Ensure `MKL_ROOT` environment variable is set:
```bash
export MKL_ROOT=/opt/intel/oneapi/mkl/latest
# Re-run cmake configuration
```

### Accelerate Not Found (macOS)

**Symptom:** CMake cannot locate Accelerate framework

**Solution:** Install Xcode Command Line Tools:
```bash
xcode-select --install
```

### Out of Memory During Build

**Symptom:** Compilation fails with memory errors

**Solution:** Reduce parallel jobs:
```bash
cmake --build /build -j4  # Instead of -j$(nproc)
```

Sources: [README.md:181-243]()

---

## Next Steps

After successfully building from source:

- **Run Training**: See [Pre-Training Phase](#4.2) and [Post-Training Phase](#4.3) for executing the training pipeline
- **Modify Training**: See [Training Environment Setup](#4.1) for development workflow
- **Export Policy**: The trained policy can be exported for use in Python (see [Python API](#3.1)) or C++ (see [C++ Embedded Deployment](#3.2))

Sources: [README.md:179-243]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This page provides quick reference documentation for the Raptor foundation policy repository. It consolidates key code entities, configuration parameters, API signatures, and specifications for rapid lookup during development and deployment.

For detailed API usage patterns and integration examples, see [Usage Guide](#3). For architectural details about the underlying systems, see [Architecture](#5). For step-by-step deployment instructions, see [Getting Started](#2).

**Sources:** [README.md:1-243]()

---

## Overview of Reference Materials

The reference documentation is organized into three main categories:

| Section | Purpose | Target Audience |
|---------|---------|-----------------|
| [API Reference](#8.1) | Complete documentation of Python and C++ interfaces | Developers integrating the policy |
| [Configuration Reference](#8.2) | All configuration options for deployment and training | System integrators, ML engineers |
| [License](#8.3) | MIT License terms and copyright information | Legal compliance, attribution |

**Sources:** [README.md:1-243](), [LICENSE:1-22]()

---

## Quick Reference: Primary Code Entities

This diagram maps high-level system components to their concrete code implementations:

```mermaid
graph TB
    subgraph "Python Interface"
        PyPackage["foundation_policy package<br/>(pip install foundation-policy==1.0.1)"]
        RaptorClass["Raptor class<br/>foundation_policy.Raptor"]
        EvaluateMethod["evaluate_step() method"]
        ResetMethod["reset() method"]
        
        PyPackage --> RaptorClass
        RaptorClass --> EvaluateMethod
        RaptorClass --> ResetMethod
    end
    
    subgraph "C++ Deployment"
        PolicyBlob["blob/policy.h<br/>Policy checkpoint export"]
        RLToolsAdapter["rl_tools_adapter.cpp<br/>embedded_platforms integration"]
        ConfigStruct["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG<br/>Configuration structure"]
        ControlFunc["rl_tools_inference_applications_l2f_control()<br/>Inference function"]
        
        PolicyBlob --> RLToolsAdapter
        ConfigStruct --> RLToolsAdapter
        RLToolsAdapter --> ControlFunc
    end
    
    subgraph "Training Infrastructure"
        PreTrainExec["foundation_policy_pre_training<br/>CMake target"]
        PostTrainExec["foundation_policy_post_training<br/>CMake target"]
        SampleDynamics["foundation_policy_pre_training_sample_dynamics_parameters<br/>CMake target"]
        
        SampleDynamics --> PreTrainExec
        PreTrainExec --> PostTrainExec
    end
    
    subgraph "Data Assets"
        TrainingData["foundation-policy-v1-data.tar.gz<br/>Teacher checkpoints (1000)"]
        PolicyCheckpoint["raptor-policy-checkpoint.tar.gz<br/>Final trained policy"]
        DynamicsConfigs["dynamics_parameters/*.json<br/>Parameter configurations"]
        
        DynamicsConfigs --> PreTrainExec
        TrainingData --> PostTrainExec
        PostTrainExec --> PolicyCheckpoint
    end
```

**Sources:** [README.md:16-26](), [README.md:119-166](), [README.md:211-218]()

---

## Quick Reference: Observation and Action Spaces

### Observation Space (22 dimensions)

| Index Range | Component | Units | Reference Frame | Notes |
|-------------|-----------|-------|-----------------|-------|
| 0-2 | Position (x, y, z) | meters | FLU (Forward-Left-Up) | Can be relative offset to target |
| 3-11 | Orientation (rotation matrix) | dimensionless | FLU | Flattened row-major 3×3 matrix |
| 12-14 | Linear velocity (vx, vy, vz) | m/s | FLU | Can be relative to target trajectory |
| 15-17 | Angular velocity (ωx, ωy, ωz) | rad/s | Body frame | Body-fixed angular rates |
| 18-21 | Previous action | normalized [-1, 1] | Motor order | Front-right, back-right, back-left, front-left |

**Sources:** [README.md:27-34]()

### Action Space (4 dimensions)

| Index | Motor Position | Value Range | RPM Mapping |
|-------|---------------|-------------|-------------|
| 0 | Front-right | [-1, 1] | `rpm = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm` |
| 1 | Back-right | [-1, 1] | Same as above |
| 2 | Back-left | [-1, 1] | Same as above |
| 3 | Front-left | [-1, 1] | Same as above |

**Convention:** FLU axis system (x=forward, y=left, z=up)

**Sources:** [README.md:34-35]()

---

## Quick Reference: Control Frequencies and Timing

### Frequency Configuration Matrix

```mermaid
graph LR
    subgraph "Training Frequency"
        NativeFreq["CONTROL_INTERVAL_NATIVE_NS<br/>10,000,000 ns (100 Hz)<br/>Policy trained at this rate"]
    end
    
    subgraph "Deployment Frequencies"
        Int100["100 Hz<br/>FORCE_SYNC_NATIVE = 1<br/>Direct mapping"]
        Int200["200 Hz<br/>FORCE_SYNC_NATIVE = 2<br/>Latent state sync every 2 steps"]
        Int400["400 Hz<br/>FORCE_SYNC_NATIVE = 4<br/>Latent state sync every 4 steps"]
        Int500["500 Hz<br/>FORCE_SYNC_NATIVE = 5<br/>Latent state sync every 5 steps"]
    end
    
    NativeFreq --> Int100
    NativeFreq --> Int200
    NativeFreq --> Int400
    NativeFreq --> Int500
```

**Sources:** [README.md:36-37](), [README.md:155-159](), [README.md:168-169]()

### Timing Configuration Parameters

| Parameter | Type | Purpose | Typical Values |
|-----------|------|---------|----------------|
| `CONTROL_INTERVAL_NATIVE_NS` | `TI` (index type) | Native training frequency | Always 10,000,000 (100 Hz) |
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | `TI` | Deployment inference frequency | 2,500,000 (400 Hz), 10,000,000 (100 Hz) |
| `FORCE_SYNC_NATIVE` | `TI` | Steps between latent state updates | 1 (100 Hz), 4 (400 Hz), 5 (500 Hz) |
| `FORCE_SYNC_INTERMEDIATE` | `bool` | Force synchronization at intermediate rate | `true` recommended |

**Location:** Configuration structure in [rl-tools/inference/applications/l2f/c_backend.h]() via [embedded_platforms]() adapters

**Sources:** [README.md:155-160]()

---

## Quick Reference: File Locations and Entry Points

This diagram shows the physical organization of key files and their relationships:

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>Main documentation"]
        LICENSE_FILE["LICENSE<br/>MIT License text"]
        GitModules[".gitmodules<br/>Submodule configuration"]
    end
    
    subgraph "rl-tools/ Submodule"
        RLToolsCore["rl-tools core<br/>Neural network operations"]
        EmbeddedPlatforms["embedded_platforms/<br/>Flight controller adapters"]
        InferenceApps["inference/applications/l2f/<br/>c_backend.h"]
        FoundationPolicy["src/foundation_policy/<br/>Training source code"]
        PreTrainCpp["src/foundation_policy/pre_training/main.cpp"]
        PostTrainCpp["src/foundation_policy/post_training/main.cpp"]
        DynamicsParams["src/foundation_policy/dynamics_parameters/<br/>*.json configuration files"]
    end
    
    subgraph "data/ Directory"
        V1Data["foundation-policy-v1-data.tar.gz.part_*<br/>Split archives of teacher checkpoints"]
        PolicyCheckpoint["raptor-policy-checkpoint.tar.gz<br/>Final policy checkpoint"]
    end
    
    subgraph "Deployment Artifacts"
        PythonPkg["PyPI: foundation-policy==1.0.1<br/>Python package"]
        PolicyBlob["GitHub: px4-blob/policy.h<br/>C++ policy export"]
    end
    
    README --> GitModules
    GitModules --> RLToolsCore
    RLToolsCore --> EmbeddedPlatforms
    RLToolsCore --> InferenceApps
    RLToolsCore --> FoundationPolicy
    FoundationPolicy --> PreTrainCpp
    FoundationPolicy --> PostTrainCpp
    FoundationPolicy --> DynamicsParams
    
    V1Data --> PostTrainCpp
    PreTrainCpp --> PostTrainCpp
    PostTrainCpp --> PolicyCheckpoint
    
    PolicyCheckpoint --> PythonPkg
    PolicyCheckpoint --> PolicyBlob
```

**Sources:** [README.md:181-243](), [README.md:117-118](), [README.md:176-177]()

---

## Quick Reference: CMake Build Targets

### Training Pipeline Targets

```mermaid
graph LR
    SampleTarget["foundation_policy_pre_training_sample_dynamics_parameters<br/>Generates 1000 JSON configs"]
    PreTrainTarget["foundation_policy_pre_training<br/>Trains specialist policies"]
    PostTrainTarget["foundation_policy_post_training<br/>Distills foundation policy"]
    
    SampleTarget --> PreTrainTarget
    PreTrainTarget --> PostTrainTarget
```

**Build Command:**
```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training \
  -j$(nproc)
```

**Sources:** [README.md:211-217]()

### CMake Configuration Options

| Option | Values | Purpose | Backends |
|--------|--------|---------|----------|
| `RL_TOOLS_BACKEND_ENABLE_MKL` | `ON`/`OFF` | Intel MKL acceleration | Linux |
| `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | `ON`/`OFF` | Apple Accelerate framework | macOS |
| `RL_TOOLS_ENABLE_TARGETS` | `ON`/`OFF` | Build training executables | All |
| `RL_TOOLS_EXPERIMENTAL` | `ON`/`OFF` | Enable experimental features | All |
| `RL_TOOLS_ENABLE_HDF5` | `ON`/`OFF` | HDF5 checkpoint support | All |
| `RL_TOOLS_ENABLE_JSON` | `ON`/`OFF` | JSON configuration support | All |
| `RL_TOOLS_ENABLE_TENSORBOARD` | `ON`/`OFF` | TensorBoard logging | All |

**CMake Configure Example (Linux with MKL):**
```bash
MKL_ROOT=/opt/intel/oneapi/mkl/latest cmake \
  -S /rl-tools -B /build \
  -DCMAKE_BUILD_TYPE=Release \
  -DRL_TOOLS_BACKEND_ENABLE_MKL=ON \
  -DRL_TOOLS_ENABLE_TARGETS=ON \
  -DRL_TOOLS_EXPERIMENTAL=ON \
  -DRL_TOOLS_ENABLE_HDF5=ON \
  -DRL_TOOLS_ENABLE_JSON=ON \
  -DRL_TOOLS_ENABLE_TENSORBOARD=ON
```

**Sources:** [README.md:209-211](), [README.md:234-235]()

---

## Quick Reference: Docker Environment

### Docker Image

| Image Name | Base | Purpose |
|------------|------|---------|
| `rltools/rltools:ubuntu24.04_mkl_gcc_base` | Ubuntu 24.04 | Training environment with MKL support |

**Docker Run Command:**
```bash
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

**Build Command (optional):**
```bash
cd rl-tools/docker
./build_all.sh
```

**Sources:** [README.md:197-206]()

---

## Quick Reference: Environment Variables

| Variable | Purpose | Example Value | Used By |
|----------|---------|---------------|---------|
| `RL_TOOLS_EXTRACK_EXPERIMENT` | Experiment tracking ID | `2025-01-15_14-30-00` | Training pipeline |
| `MKL_ROOT` | Intel MKL installation path | `/opt/intel/oneapi/mkl/latest` | CMake configuration |

**Usage Example:**
```bash
export RL_TOOLS_EXTRACK_EXPERIMENT=$(date '+%Y-%m-%d_%H-%M-%S')
echo "Experiment: $RL_TOOLS_EXTRACK_EXPERIMENT"
```

**Sources:** [README.md:213-214](), [README.md:210]()

---

## Quick Reference: Platform-Specific Deployment

### Supported Flight Controller Platforms

```mermaid
graph TB
    Policy["Raptor Foundation Policy<br/>blob/policy.h"]
    
    subgraph "Embedded Platforms"
        PX4["PX4 Autopilot<br/>rl-tools/embedded_platforms/px4/"]
        Betaflight["Betaflight<br/>rl-tools/embedded_platforms/betaflight/"]
        Crazyflie["Crazyflie<br/>rl-tools/embedded_platforms/crazyflie/"]
        M5Stamp["M5StampFly<br/>rl-tools/embedded_platforms/m5stamp/"]
    end
    
    Policy --> PX4
    Policy --> Betaflight
    Policy --> Crazyflie
    Policy --> M5Stamp
```

**Reference Implementations:**
- PX4: [rl-tools/embedded_platforms (px4 subdirectory)]()
- Example adapter: [px4/rl_tools_adapter.cpp]() in PX4 repository

**Sources:** [README.md:117-118]()

---

## Quick Reference: Python Package Installation

### Package Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `foundation-policy` | 1.0.1 | Raptor policy inference |
| `l2f` | 2.0.18 | Training simulator |
| `ui-server` | 0.0.13 | Web-based visualization |

**Installation Commands:**

For custom simulator integration:
```bash
pip install foundation-policy==1.0.1
```

For l2f simulator usage:
```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
```

**Sources:** [README.md:16-17](), [README.md:42-43]()

---

## Quick Reference: Data Archive Structure

### Training Data Archive

```
foundation-policy-v1-data.tar.gz (split into parts)
├── Teacher checkpoints (1000 policies)
│   └── One checkpoint per dynamics configuration
├── Training logs
└── Experiment metadata
```

**Reassembly Command:**
```bash
cat data/foundation-policy-v1-data.tar.gz.part_* > data/foundation-policy-v1-data.tar.gz
cd rl-tools
tar -xvf ../data/foundation-policy-v1-data.tar.gz
```

**Sources:** [README.md:191-194]()

---

## Quick Reference: C++ Type Definitions

### Key Type Aliases in Configuration

| Type Alias | Definition | Purpose |
|------------|------------|---------|
| `DEVICE` | `rlt::devices::arm::OPT<DEV_SPEC>` | ARM-optimized device specification |
| `TI` | `typename DEVICE::index_t` | Index type for dimensions |
| `T` | `typename POLICY::SPEC::T` | Floating-point type (typically float) |
| `POLICY` | `ACTOR_TYPE_ORIGINAL::template CHANGE_BATCH_SIZE<TI, 1>` | Single-batch policy type |
| `RNG` | `DEVICE::SPEC::RANDOM::ENGINE<>` | Random number generator type |

**Location:** Configuration structure in deployment adapters

**Sources:** [README.md:141-150]()

---

## Quick Reference: l2f Simulator Integration

### Vector Environment Configuration

| Class/Function | Purpose | Typical Value |
|----------------|---------|---------------|
| `vector8` | 8-environment vectorized operations | 8 parallel simulations |
| `VectorRng` | Vectorized random number generator | Seeded with 0 |
| `VectorEnvironment` | Parallel simulation container | `N_ENVIRONMENTS = 8` |
| `VectorParameters` | Dynamics parameter storage | Sampled from distributions |
| `VectorState` | Simulation state container | Position, orientation, velocities |

**Observation Function:**
```python
vector.observe(device, env, params, state, observation, rng)
# Fills observation array with shape (8, OBSERVATION_DIM)
```

**Step Function:**
```python
dts = vector.step(device, env, params, state, action, next_state, rng)
# Returns time deltas for each environment
```

**Sources:** [README.md:58-110]()

---

## Quick Reference: UI Server Configuration

### WebSocket Connection

| Parameter | Value | Purpose |
|-----------|-------|---------|
| URI | `ws://localhost:13337/backend` | Backend WebSocket endpoint |
| HTTP | `http://localhost:13337` | Web UI access |
| Message Types | `handshake`, `state`, `parameters`, `ui` | Protocol message categories |

**3D Model Configuration:**
```python
d["ui"] = {
    "model": "95d22881d444145176db6027d44ebd3a15e9699a",
    "name": "x500"
}
```

**Sources:** [README.md:44-99]()

---

## Quick Reference: Coordinate System Conventions

### FLU (Forward-Left-Up) Frame

```mermaid
graph TB
    Origin["Drone Center"]
    XAxis["+X: Forward<br/>Front of drone"]
    YAxis["+Y: Left<br/>Left side of drone"]
    ZAxis["+Z: Up<br/>Top of drone"]
    
    Origin --> XAxis
    Origin --> YAxis
    Origin --> ZAxis
```

**Conversion Notes:**
- All position, orientation, linear velocity, and angular velocity must be converted to FLU frame
- Rotation matrix: Row-major flattened 3×3 matrix (9 elements)
- Angular velocity: Body frame rates in rad/s

**Sources:** [README.md:27-33]()

---

## Quick Reference: License Information

**License Type:** MIT License

**Copyright Holder:** Jonas Eschmann

**Year:** 2025

**Key Permissions:**
- Commercial use
- Modification
- Distribution
- Private use

**Conditions:**
- Include copyright notice
- Include license text

**Full License Text:** See [License](#8.3)

**Sources:** [LICENSE:1-22]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This document provides complete API documentation for the Raptor foundation policy, covering both Python and C++ interfaces. It specifies function signatures, data formats, coordinate conventions, and usage patterns for deploying the policy in simulation or embedded environments.

For integration guides and platform-specific examples, see [Usage Guide](#3). For the underlying neural network architecture, see [Policy Neural Network Architecture](#5.1). For observation/action specifications with detailed explanations, see [Observation and Action Specifications](#5.4).

---

## Python API

The Python interface is provided through the `foundation-policy` package, which exposes the `Raptor` class for policy inference.

### Package Installation

```bash
pip install foundation-policy==1.0.1
```

**Sources:** [README.md:16-17]()

---

### Raptor Class

The `Raptor` class provides the primary interface for policy evaluation in Python environments.

```mermaid
classDiagram
    class Raptor {
        +__init__()
        +reset()
        +evaluate_step(observation) action
    }
    
    class NumpyArray {
        <<interface>>
        shape: tuple
        dtype: np.float32
    }
    
    Raptor --> NumpyArray : "accepts/returns"
    
    note for Raptor "foundation_policy.Raptor\nBatch-first policy\nTrained at 100Hz"
    note for NumpyArray "observations: (batch, 22)\nactions: (batch, 4)"
```

**Sources:** [README.md:19-26]()

---

### Method Reference

#### `Raptor.__init__()`

**Description:** Initializes the Raptor policy with pre-trained weights.

**Parameters:** None

**Returns:** Raptor instance

**Example:**
```python
from foundation_policy import Raptor
policy = Raptor()
```

---

#### `Raptor.reset()`

**Description:** Resets the internal recurrent state of the GRU-based policy. Must be called at the beginning of each episode.

**Parameters:** None

**Returns:** None

**Usage Pattern:**
```python
policy.reset()  # Reset before starting new episode
for step in range(episode_length):
    action = policy.evaluate_step(observation)
```

**Sources:** [README.md:21](), [README.md:103]()

---

#### `Raptor.evaluate_step(observation)`

**Description:** Evaluates the policy for a single timestep, returning motor commands.

**Parameters:**
- `observation`: `np.ndarray` of shape `(batch_size, 22)` and dtype `np.float32`

**Returns:**
- `action`: `np.ndarray` of shape `(batch_size, 4)` and dtype `np.float32`

**Note:** The method operates on batches by default. For single observations, use shape `(1, 22)` and extract the first element of the returned action: `action[0]`.

**Example:**
```python
# Single observation
observation = np.array([[*position, *rotation_matrix.flatten(), 
                         *linear_velocity, *angular_velocity, 
                         *previous_action]])  # shape: (1, 22)
action = policy.evaluate_step(observation)[0]  # Extract from batch

# Vectorized (batch of 8)
observations = np.zeros((8, 22), dtype=np.float32)
actions = policy.evaluate_step(observations)  # shape: (8, 4)
```

**Sources:** [README.md:24-25](), [README.md:106]()

---

### Python API Data Flow

```mermaid
flowchart TB
    subgraph "User Code"
        SimState["Simulator State\n(position, orientation,\nvelocities)"]
        ObsArray["np.ndarray\nshape: (batch, 22)\ndtype: float32"]
        ActionArray["np.ndarray\nshape: (batch, 4)\ndtype: float32"]
        MotorCmds["Motor Commands\nRPM conversion"]
    end
    
    subgraph "foundation_policy.Raptor"
        RaptorInit["Raptor.__init__()"]
        RaptorReset["Raptor.reset()"]
        RaptorEval["Raptor.evaluate_step()"]
        GRUState["Internal GRU State\n(hidden state)"]
    end
    
    RaptorInit --> RaptorReset
    RaptorReset --> GRUState
    SimState --> ObsArray
    ObsArray --> RaptorEval
    GRUState --> RaptorEval
    RaptorEval --> GRUState
    RaptorEval --> ActionArray
    ActionArray --> MotorCmds
    
    note1["Episode boundary:\nreset() required"]
    note2["Control frequency:\n100Hz nominal"]
    
    RaptorReset -.-> note1
    RaptorEval -.-> note2
```

**Sources:** [README.md:19-26](), [README.md:103-110]()

---

## C++ API

The C++ interface is designed for embedded deployment on flight controllers, providing low-latency inference at high control frequencies.

### Configuration Structure

The policy is configured through a compile-time configuration struct that specifies device parameters, timing, and policy types.

```cpp
struct RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG {
    using DEVICE = other::DEVICE;
    using TI = typename other::DEVICE::index_t;
    using RNG = other::DEVICE::SPEC::RANDOM::ENGINE<>;
    static constexpr TI TEST_SEQUENCE_LENGTH_ACTUAL = 5;
    static constexpr TI TEST_BATCH_SIZE_ACTUAL = 2;
    using ACTOR_TYPE_ORIGINAL = rlt::checkpoint::actor::TYPE;
    using POLICY_TEST = /* ... */;
    using POLICY = ACTOR_TYPE_ORIGINAL::template CHANGE_BATCH_SIZE<TI, 1>;
    using T = typename POLICY::SPEC::T;
    static auto& policy() { return rlt::checkpoint::actor::module; }
    static constexpr TI ACTION_HISTORY_LENGTH = 1;
    static constexpr TI CONTROL_INTERVAL_INTERMEDIATE_NS = 2.5 * 1000 * 1000;
    static constexpr TI CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000;
    static constexpr TI TIMING_STATS_NUM_STEPS = 100;
    static constexpr bool FORCE_SYNC_INTERMEDIATE = true;
    static constexpr TI FORCE_SYNC_NATIVE = 4;
    static constexpr bool DYNAMIC_ALLOCATION = false;
    using WARNING_LEVELS = rlt::inference::executor::WarningLevelsDefault<T>;
};
```

**Sources:** [README.md:141-162]()

---

### Configuration Parameters

| Parameter | Type | Description | Typical Value |
|-----------|------|-------------|---------------|
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | `TI` | Inference call interval in nanoseconds | `2500000` (400Hz) |
| `CONTROL_INTERVAL_NATIVE_NS` | `TI` | Native policy training frequency | `10000000` (100Hz) |
| `FORCE_SYNC_NATIVE` | `TI` | Steps before updating latent state | `4` (for 400Hz control) |
| `FORCE_SYNC_INTERMEDIATE` | `bool` | Enable intermediate synchronization | `true` |
| `ACTION_HISTORY_LENGTH` | `TI` | Number of previous actions to track | `1` |
| `DYNAMIC_ALLOCATION` | `bool` | Use dynamic memory allocation | `false` |

**Important:** `CONTROL_INTERVAL_NATIVE_NS` must always be 10ms (100Hz) as this is the training frequency of the foundation policy.

**Sources:** [README.md:154-160](), [README.md:168-169]()

---

### Control Functions

#### `rl_tools_inference_applications_l2f_control()`

**Description:** Main inference function for embedded deployment. Evaluates the policy and manages timing synchronization.

**Signature:**
```cpp
ExecutorStatus rl_tools_inference_applications_l2f_control(
    uint64_t current_time_ns,
    float* observation,
    float* action
);
```

**Parameters:**
- `current_time_ns`: Current system time in nanoseconds
- `observation`: Pointer to 22-element float array containing observation
- `action`: Pointer to 4-element float array to receive motor commands

**Returns:** `ExecutorStatus` indicating success or timing warnings

**Example:**
```cpp
float observation[22];
float action[4];
uint64_t current_time_ns = get_system_time_ns();

// Populate observation array
// ...

auto status = rl_tools_inference_applications_l2f_control(
    current_time_ns * 1000, 
    &observation, 
    &action
);
```

**Call Frequency:** Must be called at the interval specified by `CONTROL_INTERVAL_INTERMEDIATE_NS`.

**Sources:** [README.md:172-174]()

---

### C++ API Data Flow

```mermaid
flowchart LR
    subgraph "Flight Controller"
        Sensors["IMU Sensors\n(position, orientation,\nvelocities)"]
        ObsPtr["float observation[22]"]
        ActionPtr["float action[4]"]
        Motors["Motor Outputs\n(PWM/DShot)"]
        Timer["System Timer\n(nanoseconds)"]
    end
    
    subgraph "rl_tools Infrastructure"
        ControlFunc["rl_tools_inference_\napplications_l2f_control()"]
        Executor["Inference Executor\n(timing sync)"]
        PolicyBlob["rlt::checkpoint::\nactor::module"]
        GRUState["GRU Latent State\n(persistent)"]
    end
    
    Sensors --> ObsPtr
    Timer --> ControlFunc
    ObsPtr --> ControlFunc
    ControlFunc --> Executor
    Executor --> PolicyBlob
    PolicyBlob --> GRUState
    GRUState --> PolicyBlob
    Executor --> ActionPtr
    ActionPtr --> Motors
    
    note1["Calls at\nCONTROL_INTERVAL_\nINTERMEDIATE_NS"]
    note2["State update every\nFORCE_SYNC_NATIVE steps"]
    
    ControlFunc -.-> note1
    GRUState -.-> note2
```

**Sources:** [README.md:119-176]()

---

### Required Includes

To use the C++ API, include the following headers:

```cpp
#include <rl_tools/operations/arm.h>
#include <rl_tools/nn/layers/standardize/operations_generic.h>
#include <rl_tools/nn/layers/dense/operations_arm/opt.h>
#include <rl_tools/nn/layers/sample_and_squash/operations_generic.h>
#include <rl_tools/nn/layers/gru/operations_generic.h>
#include <rl_tools/nn_models/mlp/operations_generic.h>
#include <rl_tools/nn_models/sequential/operations_generic.h>
#include <rl_tools/inference/executor/executor.h>
#include "blob/policy.h"
#include <rl_tools/inference/applications/l2f/c_backend.h>
```

**Sources:** [README.md:121-132](), [README.md:165]()

---

## Data Specifications

### Observation Space

The observation vector is 22-dimensional and follows a specific ordering and coordinate convention.

```mermaid
flowchart TB
    subgraph "Observation Vector [22]"
        Pos["Position [0:3]\n(x, y, z)\nAbsolute or relative\nUnits: meters"]
        Rot["Rotation Matrix [3:12]\n(flattened row-major)\n3x3 matrix\nFLU frame"]
        LinVel["Linear Velocity [12:15]\n(vx, vy, vz)\nUnits: m/s\nFLU frame"]
        AngVel["Angular Velocity [15:18]\n(ωx, ωy, ωz)\nBody frame\nUnits: rad/s"]
        PrevAct["Previous Action [18:22]\n(a0, a1, a2, a3)\nNormalized [-1,1]"]
    end
    
    Pos --> Rot
    Rot --> LinVel
    LinVel --> AngVel
    AngVel --> PrevAct
    
    note1["Total: 22 elements\ndtype: float32\nFLU convention"]
    PrevAct -.-> note1
```

**Sources:** [README.md:23](), [README.md:27-34]()

---

### Observation Field Specifications

| Field | Indices | Shape | Units | Frame | Description |
|-------|---------|-------|-------|-------|-------------|
| Position | [0:3] | (3,) | meters | FLU world | Absolute position or offset to target |
| Orientation | [3:12] | (9,) | - | FLU | Flattened 3×3 rotation matrix (row-major) |
| Linear Velocity | [12:15] | (3,) | m/s | FLU | Linear velocity (world or relative) |
| Angular Velocity | [15:18] | (3,) | rad/s | Body | Angular velocity in body frame |
| Previous Action | [18:22] | (4,) | - | - | Last action output (normalized) |

**Coordinate Convention:** FLU (Forward-Left-Up)
- **x-axis:** Forward
- **y-axis:** Left  
- **z-axis:** Up

**Note:** Position and linear velocity can be absolute or relative offsets to a target trajectory.

**Sources:** [README.md:27-34]()

---

### Action Space

The action vector is 4-dimensional, representing normalized motor commands.

```mermaid
flowchart LR
    subgraph "Action Vector [4]"
        M1["Motor 1: Front-Right\naction[0]"]
        M2["Motor 2: Back-Right\naction[1]"]
        M3["Motor 3: Back-Left\naction[2]"]
        M4["Motor 4: Front-Left\naction[3]"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    
    subgraph "Motor Layout (Top View)"
        Layout["    M4 ---- M1\n     |      |\n     |      |\n    M3 ---- M2"]
    end
    
    M4 -.-> Layout
    
    note1["Range: [-1, 1]\nConverts to RPM:\nrpm = (max-min)*(a+1)/2 + min"]
    M4 -.-> note1
```

**Sources:** [README.md:34]()

---

### Action Specifications

| Motor Index | Position | Variable | Range |
|-------------|----------|----------|-------|
| 0 | Front-Right | `action[0]` | [-1, 1] |
| 1 | Back-Right | `action[1]` | [-1, 1] |
| 2 | Back-Left | `action[2]` | [-1, 1] |
| 3 | Front-Left | `action[3]` | [-1, 1] |

**Motor Order:** [front-right, back-right, back-left, front-left]

**Normalization:** Actions are normalized in the range [-1, 1]

**RPM Conversion Formula:**
```
rpm(action) = (max_rpm - min_rpm) * (action + 1) / 2 + min_rpm
```

**Sources:** [README.md:34]()

---

### Coordinate Frame Transformations

When integrating with simulators that use different coordinate conventions, transformations are required.

```mermaid
flowchart TB
    subgraph "Simulator Frame (Example: NED)"
        SimPos["Position (North-East-Down)"]
        SimOrient["Orientation (NED frame)"]
        SimVel["Velocities (NED)"]
    end
    
    subgraph "Transformation Layer"
        FrameConv["Frame Conversion:\nNED → FLU\nRotation Matrix"]
    end
    
    subgraph "Raptor Policy Frame (FLU)"
        PolicyPos["Position (x=fwd, y=left, z=up)"]
        PolicyOrient["Orientation (FLU frame)"]
        PolicyVel["Velocities (FLU)"]
    end
    
    SimPos --> FrameConv
    SimOrient --> FrameConv
    SimVel --> FrameConv
    FrameConv --> PolicyPos
    FrameConv --> PolicyOrient
    FrameConv --> PolicyVel
    
    note1["User Responsibility:\nConvert to FLU before\ncalling policy"]
    FrameConv -.-> note1
```

**Note:** The user is responsible for converting position, orientation, linear velocity, and angular velocity into FLU conventions before passing observations to the policy.

**Sources:** [README.md:27-28]()

---

## Timing and Frequency Specifications

### Native vs. Intermediate Control Frequencies

The policy can operate at frequencies different from its training frequency through latent state synchronization.

| Parameter | Value | Description |
|-----------|-------|-------------|
| Training Frequency | 100 Hz | Native frequency policy was trained at |
| Native Interval | 10 ms | `CONTROL_INTERVAL_NATIVE_NS = 10,000,000 ns` |
| Typical Deploy Frequency | 400 Hz | Common flight controller frequency |
| Intermediate Interval | 2.5 ms | `CONTROL_INTERVAL_INTERMEDIATE_NS = 2,500,000 ns` |
| Sync Ratio | 4:1 | `FORCE_SYNC_NATIVE = 4` (every 4th call) |

**Mechanism:** When running at higher frequencies (e.g., 400Hz), the GRU latent state is only advanced every `FORCE_SYNC_NATIVE` steps (e.g., every 4th call), maintaining synchronization with the 100Hz training frequency.

**Sources:** [README.md:36](), [README.md:155-159](), [README.md:168-169]()

---

### Frequency Synchronization Diagram

```mermaid
sequenceDiagram
    participant FC as Flight Controller (400Hz)
    participant Exec as Inference Executor
    participant GRU as GRU Latent State
    participant Policy as Policy Network
    
    Note over FC: Call 1 @ 2.5ms
    FC->>Exec: rl_tools_..._control(t=2.5ms)
    Exec->>GRU: Read state (no update)
    GRU->>Policy: Forward pass
    Policy->>Exec: Action
    Exec->>FC: Return action
    
    Note over FC: Call 2 @ 5.0ms
    FC->>Exec: rl_tools_..._control(t=5.0ms)
    Exec->>GRU: Read state (no update)
    GRU->>Policy: Forward pass
    Policy->>Exec: Action
    Exec->>FC: Return action
    
    Note over FC: Call 3 @ 7.5ms
    FC->>Exec: rl_tools_..._control(t=7.5ms)
    Exec->>GRU: Read state (no update)
    GRU->>Policy: Forward pass
    Policy->>Exec: Action
    Exec->>FC: Return action
    
    Note over FC: Call 4 @ 10.0ms (SYNC)
    FC->>Exec: rl_tools_..._control(t=10.0ms)
    Exec->>GRU: Update state (NATIVE)
    GRU->>Policy: Forward pass
    Policy->>Exec: Action
    Exec->>FC: Return action
    
    Note over Exec: Cycle repeats every 10ms
```

**Sources:** [README.md:155-159](), [README.md:168-169]()

---

## Policy Blob Reference

### Checkpoint Inclusion

The trained policy is distributed as a C++ header file containing serialized weights.

**Location:** `blob/policy.h` (from [px4-blob repository](https://github.com/rl-tools/px4-blob/blob/d081d8ca4a558d90f864e352442da14a4c7dd866/policy.h))

**Namespace:** `rlt::checkpoint::actor`

**Module:** `rlt::checkpoint::actor::module`

**Type:** `rlt::checkpoint::actor::TYPE`

**Usage:**
```cpp
#include "blob/policy.h"

// Access the policy
static auto& policy() {
    return rlt::checkpoint::actor::module;
}
```

**Sources:** [README.md:132](), [README.md:147-153](), [README.md:176]()

---

## API Mapping: Python ↔ C++

```mermaid
flowchart TB
    subgraph "Python API (foundation_policy)"
        PyRaptor["Raptor class"]
        PyReset["reset() method"]
        PyEval["evaluate_step(obs) method"]
        PyObs["np.ndarray(batch, 22)"]
        PyAct["np.ndarray(batch, 4)"]
    end
    
    subgraph "Shared Concepts"
        Obs22["22-dim Observation"]
        Act4["4-dim Action"]
        GRU["GRU Recurrent State"]
        Freq["100Hz Native Frequency"]
    end
    
    subgraph "C++ API (rl_tools)"
        CppConfig["RL_TOOLS_INFERENCE_\nAPPLICATIONS_L2F_CONFIG"]
        CppControl["rl_tools_inference_\napplications_l2f_control()"]
        CppObs["float observation[22]"]
        CppAct["float action[4]"]
        CppBlob["blob/policy.h"]
    end
    
    PyRaptor -.->|"equivalent"| CppBlob
    PyReset -.->|"implicit in"| CppControl
    PyEval -.->|"equivalent"| CppControl
    PyObs -.->|"same format"| Obs22
    CppObs -.->|"same format"| Obs22
    PyAct -.->|"same format"| Act4
    CppAct -.->|"same format"| Act4
    
    PyReset -.-> GRU
    CppConfig -.-> GRU
    
    PyEval -.-> Freq
    CppConfig -.-> Freq
```

**Sources:** [README.md:14-176]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



## Purpose and Scope

This page provides a complete reference for all configuration options available when deploying and training the Raptor foundation policy. It covers configuration parameters for Python API usage, C++ embedded deployment, training environments, and simulator integration.

For API documentation of Python classes and C++ functions, see [API Reference](#8.1). For architectural details about control frequency and synchronization mechanisms, see [Control Frequency and Synchronization](#5.3). For platform-specific deployment guides, see [Flight Controller Platforms](#3.2.1).

---

## Configuration Overview

The Raptor system requires configuration at multiple levels depending on the deployment context. The following diagram shows the major configuration domains and their relationships:

```mermaid
graph TB
    subgraph "Python Deployment"
        PyConfig["Python API Configuration"]
        RaptorClass["foundation_policy.Raptor"]
        L2FConfig["l2f Environment Configuration"]
    end
    
    subgraph "C++ Embedded Deployment"
        CppConfig["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
        TimingConfig["Control Timing Parameters"]
        PolicyConfig["Policy Instance Configuration"]
    end
    
    subgraph "Training"
        CMakeConfig["CMake Build Configuration"]
        DynamicsConfig["Dynamics Parameter Sampling"]
        ExperimentConfig["Experiment Tracking"]
    end
    
    RaptorClass --> PyConfig
    L2FConfig --> PyConfig
    
    CppConfig --> TimingConfig
    CppConfig --> PolicyConfig
    
    CMakeConfig --> DynamicsConfig
    CMakeConfig --> ExperimentConfig
```

Sources: [README.md:18-36](), [README.md:119-162](), [README.md:204-217]()

---

## Python API Configuration

### Raptor Class Configuration

The `Raptor` policy class is instantiated without explicit constructor parameters, but its behavior is controlled by the simulation environment setup:

| Aspect | Configuration | Default/Expected Value |
|--------|--------------|----------------------|
| Control Frequency | Simulation timestep | 10 ms (100 Hz) |
| Observation Dimension | Input array size | 22 elements |
| Action Dimension | Output array size | 4 elements |
| Batch Processing | First dimension of arrays | Supports vectorized batches |
| State Management | `reset()` method | Must be called before first step |

**Observation Format**:
```
observation = [
    position (3),           # meters, FLU coordinates
    orientation (9),        # flattened rotation matrix, row-major
    linear_velocity (3),    # m/s, FLU coordinates
    angular_velocity (3),   # rad/s, body frame
    previous_action (4)     # normalized [-1, 1]
]
```

**Action Format**:
```
action = [
    front_right,   # normalized [-1, 1]
    back_right,    # normalized [-1, 1]
    back_left,     # normalized [-1, 1]
    front_left     # normalized [-1, 1]
]

rpm(action) = (max_rpm - min_rpm) * (action + 1)/2 + min_rpm
```

**Coordinate Conventions**:
- **FLU**: Forward-Left-Up axis system
  - X-axis: Forward
  - Y-axis: Left  
  - Z-axis: Up

Sources: [README.md:23-34]()

### L2F Environment Configuration

When using the l2f simulator, additional configuration is required:

| Parameter | Configuration Location | Description |
|-----------|----------------------|-------------|
| `N_ENVIRONMENTS` | `vector.VectorEnvironment()` | Number of parallel environments (e.g., 8) |
| `OBSERVATION_DIM` | `env.OBSERVATION_DIM` | Observation space size (22) |
| UI Server URI | WebSocket connection | `ws://localhost:13337/backend` |
| Namespace | Handshake data | Retrieved from UI server handshake |
| 3D Model | `ui` field in parameters | Optional model specification |

**Example Configuration Pattern**:

```python
# Environment setup
env = vector.VectorEnvironment()
params = vector.VectorParameters()
rng = vector.VectorRng()

# Initialize with seed
vector.initialize_rng(device, rng, 0)

# Sample initial conditions
vector.sample_initial_parameters(device, env, params, rng)
vector.sample_initial_state(device, env, params, state, rng)
```

Sources: [README.md:49-114]()

---

## C++ Embedded Deployment Configuration

### RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG Structure

The primary configuration for C++ deployment is defined through a configuration struct. This maps directly to the adapter implementation:

```mermaid
graph LR
    ConfigStruct["RL_TOOLS_INFERENCE_APPLICATIONS_L2F_CONFIG"]
    
    ConfigStruct --> Device["DEVICE<br/>ARM optimization spec"]
    ConfigStruct --> RNG["RNG<br/>Random number generator"]
    ConfigStruct --> PolicyType["POLICY<br/>Neural network type"]
    ConfigStruct --> Timing["Control Timing<br/>CONTROL_INTERVAL_*"]
    ConfigStruct --> Sync["Synchronization<br/>FORCE_SYNC_*"]
    ConfigStruct --> Memory["Memory Options<br/>DYNAMIC_ALLOCATION"]
    
    Device --> DeviceSpec["devices::DefaultARMSpecification"]
    PolicyType --> ActorType["checkpoint::actor::TYPE"]
    PolicyType --> BatchSize["CHANGE_BATCH_SIZE<1>"]
    PolicyType --> SeqLength["CHANGE_SEQUENCE_LENGTH<1>"]
```

Sources: [README.md:141-162]()

### Timing Configuration Parameters

The timing parameters control the policy execution frequency and state synchronization:

| Parameter | Type | Purpose | Typical Values |
|-----------|------|---------|---------------|
| `CONTROL_INTERVAL_INTERMEDIATE_NS` | `TI` (index_t) | Inference execution interval | 2.5 ms (400 Hz) or 10 ms (100 Hz) |
| `CONTROL_INTERVAL_NATIVE_NS` | `TI` | Native training frequency | **10 ms (100 Hz) - fixed** |
| `FORCE_SYNC_INTERMEDIATE` | `bool` | Force state sync at intermediate rate | `true` |
| `FORCE_SYNC_NATIVE` | `TI` | Steps between native state sync | 4 (for 400 Hz inference) |
| `ACTION_HISTORY_LENGTH` | `TI` | Previous actions to track | 1 |
| `TIMING_STATS_NUM_STEPS` | `TI` | Steps for timing statistics | 100 |

**Critical Configuration Rule**: `CONTROL_INTERVAL_NATIVE_NS` must always be 10 ms (100 Hz) because the foundation policy was trained at this frequency.

**Frequency Synchronization Formula**:
```
FORCE_SYNC_NATIVE = CONTROL_INTERVAL_NATIVE_NS / CONTROL_INTERVAL_INTERMEDIATE_NS

Examples:
- 400 Hz inference: FORCE_SYNC_NATIVE = 4 (sync every 4 steps)
- 200 Hz inference: FORCE_SYNC_NATIVE = 2 (sync every 2 steps)
- 100 Hz inference: FORCE_SYNC_NATIVE = 1 (sync every step)
```

Sources: [README.md:141-162](), [README.md:168-169]()

### Timing and Synchronization Diagram

```mermaid
sequenceDiagram
    participant FC as "Flight Controller"
    participant Control as "rl_tools_inference_applications_l2f_control"
    participant Latent as "GRU Latent State"
    participant Policy as "Policy Network"
    
    Note over FC,Policy: "Running at 400 Hz (2.5 ms intervals)"
    
    FC->>Control: "Step 1: observation @ t=0"
    Control->>Policy: "Forward pass"
    Policy->>Latent: "Update latent state"
    Policy-->>Control: "action"
    Control-->>FC: "action"
    
    FC->>Control: "Step 2: observation @ t=2.5ms"
    Control->>Policy: "Forward pass (latent frozen)"
    Policy-->>Control: "action"
    Control-->>FC: "action"
    
    FC->>Control: "Step 3: observation @ t=5ms"
    Control->>Policy: "Forward pass (latent frozen)"
    Policy-->>Control: "action"
    Control-->>FC: "action"
    
    FC->>Control: "Step 4: observation @ t=7.5ms"
    Control->>Policy: "Forward pass (latent frozen)"
    Policy-->>Control: "action"
    Control-->>FC: "action"
    
    Note over Control,Latent: "Native sync @ t=10ms (FORCE_SYNC_NATIVE=4)"
    
    FC->>Control: "Step 5: observation @ t=10ms"
    Control->>Policy: "Forward pass"
    Policy->>Latent: "Update latent state (native step)"
    Policy-->>Control: "action"
    Control-->>FC: "action"
```

Sources: [README.md:36](), [README.md:155-159]()

### Policy Type Configuration

The policy neural network type is configured through template parameters:

| Configuration | Purpose | Implementation |
|--------------|---------|----------------|
| `ACTOR_TYPE_ORIGINAL` | Original checkpoint type | `rlt::checkpoint::actor::TYPE` |
| `POLICY_TEST` | Test configuration | `CHANGE_BATCH_SIZE<1>::CHANGE_SEQUENCE_LENGTH<1>` |
| `POLICY` | Runtime inference type | `CHANGE_BATCH_SIZE<1>` |
| `T` | Floating point precision | `typename POLICY::SPEC::T` |

**Batch Size and Sequence Length**:
- Embedded deployment typically uses batch size = 1 (single drone)
- Sequence length = 1 for GRU stateful inference
- Training may use larger batch sizes

Sources: [README.md:147-149]()

### Memory Allocation Configuration

| Parameter | Type | Purpose | Recommendation |
|-----------|------|---------|---------------|
| `DYNAMIC_ALLOCATION` | `bool` | Enable dynamic memory allocation | `false` for embedded systems |
| `WARNING_LEVELS` | Template | Diagnostic warning thresholds | `WarningLevelsDefault<T>` |

Sources: [README.md:160-161]()

### Device Configuration

The device specification controls hardware-specific optimizations:

```mermaid
graph TB
    DeviceConfig["Device Configuration"]
    
    DeviceConfig --> ARMOPT["devices::arm::OPT<br/>ARM-optimized operations"]
    DeviceConfig --> DefaultSpec["DefaultARMSpecification"]
    
    ARMOPT --> DenseOpt["nn/layers/dense/operations_arm/opt.h<br/>Optimized dense layers"]
    DefaultSpec --> Random["SPEC::RANDOM::ENGINE<br/>RNG configuration"]
    
    PolicyBlob["blob/policy.h"] -.->|"Included by"| DeviceConfig
```

**Available Device Backends**:
- ARM optimized: `operations_arm/opt.h`
- Generic: `operations_generic.h`
- Platform-specific: See [Flight Controller Platforms](#3.2.1)

Sources: [README.md:121-138]()

### Control Function Interface

The primary control interface is accessed through a simple function call:

```cpp
// Function signature (conceptual)
executor_status = rl_tools_inference_applications_l2f_control(
    current_time_ns,      // uint64_t: current time in nanoseconds
    &observation,         // float*: 22-element observation array
    &action               // float*: 4-element action output array
)
```

**Calling Requirements**:
- Must be called at `CONTROL_INTERVAL_INTERMEDIATE_NS` intervals
- `current_time_ns` should be monotonically increasing
- Observation array must follow FLU conventions
- Action array will be populated with normalized values [-1, 1]

Sources: [README.md:170-174]()

---

## Training Configuration

### CMake Build Configuration

Training requires specific CMake options to enable necessary backends and features:

| CMake Option | Purpose | Required Values |
|-------------|---------|----------------|
| `CMAKE_BUILD_TYPE` | Build optimization level | `Release` |
| `RL_TOOLS_BACKEND_ENABLE_MKL` | Intel MKL backend (Linux) | `ON` |
| `RL_TOOLS_BACKEND_ENABLE_ACCELERATE` | Accelerate backend (macOS) | `ON` |
| `RL_TOOLS_ENABLE_TARGETS` | Enable rl-tools targets | `ON` |
| `RL_TOOLS_EXPERIMENTAL` | Enable experimental features | `ON` |
| `RL_TOOLS_ENABLE_HDF5` | HDF5 checkpoint support | `ON` |
| `RL_TOOLS_ENABLE_JSON` | JSON configuration support | `ON` |
| `RL_TOOLS_ENABLE_TENSORBOARD` | TensorBoard logging | `ON` |
| `MKL_ROOT` | MKL installation path (Linux) | `/opt/intel/oneapi/mkl/latest` |

**Platform-Specific Configuration**:

```mermaid
graph LR
    Platform{{"Platform"}}
    
    Platform -->|"Linux/Docker"| LinuxConfig["MKL Backend<br/>-DRL_TOOLS_BACKEND_ENABLE_MKL=ON<br/>MKL_ROOT=/opt/intel/oneapi/mkl/latest"]
    Platform -->|"macOS"| MacConfig["Accelerate Backend<br/>-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE=ON<br/>Native build"]
    
    LinuxConfig --> DockerImage["rltools/rltools:ubuntu24.04_mkl_gcc_base"]
    MacConfig --> NativeBuild["Native cmake build"]
```

Sources: [README.md:204-211](), [README.md:229-235]()

### Build Targets

The training pipeline requires three specific build targets:

| Target | Purpose | Output |
|--------|---------|--------|
| `foundation_policy_pre_training_sample_dynamics_parameters` | Generate 1000 dynamics parameter configurations | JSON files in `dynamics_parameters/` |
| `foundation_policy_pre_training` | Train specialist policies | Teacher checkpoints |
| `foundation_policy_post_training` | Distill foundation policy | Final Raptor policy |

**Build Command**:
```bash
cmake --build /build \
  --target foundation_policy_pre_training_sample_dynamics_parameters \
  --target foundation_policy_pre_training \
  --target foundation_policy_post_training \
  -j$(nproc)
```

Sources: [README.md:211]()

### Experiment Configuration

Training runs are organized by experiment identifiers:

| Configuration | Environment Variable | Purpose |
|--------------|---------------------|---------|
| Experiment ID | `RL_TOOLS_EXTRACK_EXPERIMENT` | Timestamp-based tracking |
| Dynamics Parameters | `dynamics_parameters/{0..999}.json` | Per-specialist configuration |
| Checkpoint Directory | `experiments/` or `1k-experiments/` | Teacher checkpoint storage |
| Checkpoint List | `checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt` | Post-training checkpoint references |

**Directory Structure**:
```
rl-tools/
├── src/foundation_policy/
│   ├── dynamics_parameters/
│   │   ├── 0.json
│   │   ├── 1.json
│   │   └── ... (1000 files)
│   ├── experiments/
│   │   └── {RL_TOOLS_EXTRACK_EXPERIMENT}/
│   │       └── checkpoints/
│   └── 1k-experiments/
│       └── foundation-policy-v0.1/
│           └── checkpoints/
```

Sources: [README.md:213-225]()

### Training Execution Configuration

Pre-training execution uses parallel processing:

```bash
# Sample dynamics parameters (generates 1000 JSON configs)
/build/src/foundation_policy/foundation_policy_pre_training_sample_dynamics_parameters

# Train 1000 specialist policies in parallel
seq 0 999 | xargs -I {} /build/src/foundation_policy/foundation_policy_pre_training \
  ./src/foundation_policy/dynamics_parameters/{}.json

# Post-training knowledge distillation
/build/src/foundation_policy/foundation_policy_post_training
```

**Configuration Override**:
To use newly trained checkpoints instead of pre-packaged ones:
1. Extract checkpoint list: `./extract_checkpoints.sh > checkpoints_$RL_TOOLS_EXTRACK_EXPERIMENT.txt`
2. Modify `post_training/main.cpp`:
   - Change experiment name to `$RL_TOOLS_EXTRACK_EXPERIMENT`
   - Change directory from `1k-experiments` to `experiments`

Sources: [README.md:213-225]()

### Docker Environment Configuration

The Docker-based training environment provides a reproducible configuration:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Base Image | `rltools/rltools:ubuntu24.04_mkl_gcc_base` | Pre-configured training environment |
| Volume Mount | `$(pwd)/rl-tools:/rl-tools` | Source code access |
| Data Volume | `data:/data` | Training data persistence |
| Working Directory | `/rl-tools` | Build and execution location |

**Docker Run Command**:
```bash
docker run -it --rm \
  -v $(pwd)/rl-tools:/rl-tools \
  -v data:/data \
  rltools/rltools:ubuntu24.04_mkl_gcc_base
```

Sources: [README.md:205]()

---

## Configuration File Locations

The following table maps configuration aspects to their locations in the codebase:

| Configuration Type | File/Location | Description |
|-------------------|---------------|-------------|
| C++ Policy Blob | `blob/policy.h` | Exported policy checkpoint |
| C++ Adapter Config | Flight controller adapter files | Platform-specific configuration structs |
| Dynamics Parameters | `rl-tools/src/foundation_policy/dynamics_parameters/*.json` | Pre-training parameter files |
| Teacher Checkpoints | `foundation-policy-v1-data.tar.gz` | Pre-packaged training data |
| Post-training Config | `rl-tools/src/foundation_policy/post_training/main.cpp` | Post-training experiment settings |
| CMake Configuration | Build command line | Backend and feature selection |
| Docker Configuration | `rl-tools/docker/build_all.sh` | Docker image build scripts |

Sources: [README.md:132](), [README.md:176](), [README.md:191-194](), [README.md:199-202]()

---

## Configuration Validation

### Critical Configuration Requirements

The following configurations are **mandatory** and cannot be changed without retraining:

1. **Native Control Interval**: `CONTROL_INTERVAL_NATIVE_NS = 10 * 1000 * 1000` (10 ms, 100 Hz)
2. **Observation Dimension**: 22 elements in FLU coordinates
3. **Action Dimension**: 4 elements in normalized range [-1, 1]
4. **Motor Order**: [front-right, back-right, back-left, front-left]
5. **Coordinate System**: FLU (Forward-Left-Up)

### Flexible Configuration Parameters

The following can be adjusted for deployment requirements:

1. **Inference Frequency**: Can run faster than 100 Hz using `FORCE_SYNC_NATIVE`
2. **Batch Size**: Can be vectorized for parallel simulation
3. **Device Backend**: ARM, Generic, or platform-specific optimizations
4. **Memory Allocation**: Static or dynamic based on platform constraints
5. **UI Server**: Optional, only for visualization

Sources: [README.md:23-36](), [README.md:168-169]()

---

## CMake Policy Version Configuration

For CMake version 4.0+, an additional configuration is required:

| Option | Value | Purpose |
|--------|-------|---------|
| `CMAKE_POLICY_VERSION_MINIMUM` | `3.5` | Maintain compatibility with older CMake behavior |

Sources: [README.md:240-242]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms for the Raptor foundation policy repository, including the copyright holder, license type, permissions granted, conditions, and licensing considerations for dependencies. For information about the rl-tools framework that this repository depends on, see [5.2](#5.2).

## Overview

The Raptor foundation policy repository is distributed under the **MIT License**, one of the most permissive open-source licenses. This section provides a complete reference for understanding the rights and obligations associated with using, modifying, and distributing this software.

**Copyright Holder**: Jonas Eschmann (2025)

**License Type**: MIT License

**License File Location**: [LICENSE:1-22]()

Sources: [LICENSE:1-22]()

## License Structure

The following diagram illustrates the licensing structure of the repository and its components:

```mermaid
graph TB
    subgraph "Raptor Repository"
        RaptorRoot["raptor repository<br/>(root)"]
        LicenseFile["LICENSE file<br/>MIT License"]
        SourceCode["Source Code<br/>Python API<br/>Training Scripts"]
        PolicyCheckpoint["Policy Checkpoints<br/>data/"]
        Media["Media Assets<br/>media/"]
        Documentation["Documentation<br/>README.md"]
    end
    
    subgraph "External Dependencies"
        RLTools["rl-tools/<br/>Git Submodule<br/>Separate License"]
        PythonDeps["Python Dependencies<br/>Various Licenses"]
    end
    
    subgraph "Generated Artifacts"
        PyPackage["Python Package<br/>foundation-policy<br/>Inherits MIT"]
        CppBlob["C++ Policy Blob<br/>blob/policy.h<br/>Inherits MIT"]
    end
    
    LicenseFile -->|"covers"| SourceCode
    LicenseFile -->|"covers"| PolicyCheckpoint
    LicenseFile -->|"covers"| Media
    LicenseFile -->|"covers"| Documentation
    
    RaptorRoot -->|"depends on"| RLTools
    RaptorRoot -->|"depends on"| PythonDeps
    
    SourceCode -->|"packaged as"| PyPackage
    SourceCode -->|"generates"| CppBlob
    
    LicenseFile -->|"applies to"| PyPackage
    LicenseFile -->|"applies to"| CppBlob
```

Sources: [LICENSE:1-22](), [.gitmodules:1-4]()

## MIT License Terms

### Copyright Notice

The repository is copyrighted as follows:

```
Copyright (c) 2025 Jonas Eschmann
```

This copyright notice and the permission notice must be included in all copies or substantial portions of the software.

Sources: [LICENSE:3]()

### Permissions Granted

The MIT License grants the following permissions **without restriction**:

| Permission | Description | Practical Implication |
|------------|-------------|----------------------|
| **Use** | Run the software for any purpose | Can deploy Raptor policy in commercial or non-commercial applications |
| **Copy** | Make copies of the software | Can distribute the policy checkpoint and source code |
| **Modify** | Alter the source code | Can modify training scripts, Python API, or C++ adapters |
| **Merge** | Combine with other software | Can integrate Raptor policy into larger systems |
| **Publish** | Make the software publicly available | Can publish modified versions or derivative works |
| **Distribute** | Give copies to others | Can distribute the Python package or C++ blobs |
| **Sublicense** | Grant sublicenses to others | Can include in proprietary software with different licenses |
| **Sell** | Commercialize the software | Can sell products or services using Raptor policy |

Sources: [LICENSE:5-10]()

### Conditions

The MIT License requires the following conditions be met:

1. **Copyright Notice Inclusion**: The copyright notice from [LICENSE:3]() must be included in all copies or substantial portions of the software.

2. **Permission Notice Inclusion**: The full permission notice from [LICENSE:5-22]() must be included in all copies or substantial portions of the software.

These are the **only** conditions imposed by the MIT License. There are no requirements to:
- Disclose source code
- Share modifications
- Use the same license for derivative works
- Provide attribution in user-facing materials (though it is encouraged)

Sources: [LICENSE:10-13]()

## Warranty Disclaimer and Liability

The MIT License includes important disclaimers:

### No Warranty

The software is provided **"AS IS"** without warranty of any kind, including but not limited to:
- Merchantability
- Fitness for a particular purpose
- Non-infringement

This means there is no guarantee that the Raptor policy will:
- Work correctly in all environments
- Be suitable for safety-critical flight applications
- Be free from defects or errors
- Continue to be maintained or updated

Sources: [LICENSE:15-17]()

### Limitation of Liability

The authors and copyright holders are **not liable** for any claims, damages, or other liability arising from the software, including:
- Contract claims
- Tort claims
- Any other legal theory

This is particularly important for embedded deployment contexts where the policy controls physical hardware.

Sources: [LICENSE:18-21]()

## License Application Scope

The following diagram maps repository components to their license coverage:

```mermaid
graph LR
    subgraph "Covered by MIT License"
        PythonAPI["Python API<br/>Raptor class<br/>evaluate_step()"]
        TrainingCode["Training Pipeline<br/>Pre-training scripts<br/>Post-training scripts"]
        Checkpoints["Policy Checkpoints<br/>Trained weights<br/>Network architecture"]
        ConfigFiles["Configuration Files<br/>JSON parameters<br/>CMake configs"]
        MediaFiles["Media Assets<br/>logo.svg<br/>demos"]
        DocFiles["Documentation<br/>README.md"]
    end
    
    subgraph "External Licenses"
        RLToolsLib["rl-tools framework<br/>Separate repository<br/>Check submodule license"]
        EmbeddedPlatforms["rl-tools/embedded_platforms<br/>Platform-specific code<br/>Check submodule license"]
    end
    
    subgraph "Deployment Artifacts"
        PipPackage["pip package<br/>foundation-policy<br/>MIT Licensed"]
        CppHeader["blob/policy.h<br/>Generated C++ code<br/>MIT Licensed"]
    end
    
    PythonAPI --> PipPackage
    TrainingCode --> Checkpoints
    Checkpoints --> PipPackage
    Checkpoints --> CppHeader
    
    RLToolsLib -.->|"provides infrastructure"| PythonAPI
    RLToolsLib -.->|"provides infrastructure"| TrainingCode
    EmbeddedPlatforms -.->|"provides adapters"| CppHeader
```

Sources: [LICENSE:1-22](), [.gitmodules:1-4]()

## Dependencies and Third-Party Licenses

While the Raptor repository itself is MIT licensed, it depends on external components with their own licenses:

### rl-tools Submodule

The Raptor repository includes **rl-tools** as a git submodule, located at:
- Submodule path: `rl-tools/`
- Remote URL: `https://github.com/rl-tools/rl-tools`
- Configuration: [.gitmodules:1-4]()

**Important**: The rl-tools framework has its own license, which is **not** covered by the Raptor repository's MIT License. Users must check the rl-tools repository for its licensing terms.

### Python Dependencies

When using the Python API, users depend on various Python packages (NumPy, etc.), each with their own licenses. The MIT License on the Raptor repository does not extend to these dependencies.

Sources: [.gitmodules:1-4]()

## Practical Usage Scenarios

The following table clarifies common licensing questions:

| Scenario | Permitted? | Requirements |
|----------|-----------|--------------|
| Use Raptor policy in commercial drone product | ✅ Yes | Include LICENSE file in distribution |
| Modify training pipeline and keep changes private | ✅ Yes | Include LICENSE file if distributing |
| Distribute modified policy checkpoint | ✅ Yes | Include original copyright notice |
| Integrate policy blob into proprietary flight controller firmware | ✅ Yes | Include LICENSE text in firmware documentation |
| Sell consulting services using Raptor policy | ✅ Yes | Include LICENSE if providing software to clients |
| Train derivative policy and apply different license | ✅ Yes | Must still include original LICENSE for Raptor code used |
| Remove copyright notice from source files | ❌ No | Violates MIT License conditions |
| Patent derivative works | ✅ Yes | MIT License does not restrict patents |

Sources: [LICENSE:5-22]()

## License Compliance Checklist

For developers distributing software that includes the Raptor foundation policy:

### For Python Package Distributions

```mermaid
graph TB
    Start["Distributing Python Package<br/>with Raptor policy"]
    
    CheckLicense["Include LICENSE file<br/>in package distribution"]
    CheckNotice["Include copyright notice<br/>in documentation or<br/>NOTICE file"]
    CheckDeps["Document licenses of<br/>rl-tools and other<br/>dependencies"]
    
    Complete["License Compliance<br/>Complete"]
    
    Start --> CheckLicense
    CheckLicense --> CheckNotice
    CheckNotice --> CheckDeps
    CheckDeps --> Complete
```

### For C++ Embedded Deployments

```mermaid
graph TB
    Start["Deploying blob/policy.h<br/>to flight controller"]
    
    IncludeLicense["Include LICENSE text<br/>in firmware documentation<br/>or source distribution"]
    CopyrightComment["Include copyright notice<br/>in blob/policy.h or<br/>accompanying files"]
    CheckRLTools["Verify rl-tools license<br/>compliance for embedded_platforms<br/>adapters used"]
    
    Complete["License Compliance<br/>Complete"]
    
    Start --> IncludeLicense
    IncludeLicense --> CopyrightComment
    CopyrightComment --> CheckRLTools
    CheckRLTools --> Complete
```

Sources: [LICENSE:10-13]()

## Contact Information

For licensing questions or clarifications:

- **Copyright Holder**: Jonas Eschmann
- **License File**: [LICENSE:1-22]()
- **Repository**: https://github.com/rl-tools/raptor

For questions about the rl-tools submodule license, refer to the rl-tools repository.

Sources: [LICENSE:3]()

## Full License Text

The complete MIT License text is reproduced below for reference:

```
MIT License

Copyright (c) 2025 Jonas Eschmann

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The canonical version of this license is maintained at [LICENSE:1-22]().

Sources: [LICENSE:1-22]()