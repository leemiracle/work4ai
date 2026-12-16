<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · extra page Flight Controller Platforms · fetched 2026-12-07 -->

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

