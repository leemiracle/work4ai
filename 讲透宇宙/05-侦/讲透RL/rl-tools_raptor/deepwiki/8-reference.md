<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 8 Reference · fetched 2026-12-07 -->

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

