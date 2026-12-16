<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 2 Getting Started · fetched 2026-12-07 -->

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

