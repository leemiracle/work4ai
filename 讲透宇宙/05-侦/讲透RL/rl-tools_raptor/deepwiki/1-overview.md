<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 1 Overview · fetched 2026-12-07 -->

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

