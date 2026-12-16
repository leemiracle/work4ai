<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · extra page Configuration and Timing · fetched 2026-12-07 -->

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

