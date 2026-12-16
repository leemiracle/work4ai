<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 5 Running Inference · fetched 2026-11-22 -->

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vlash/run.py](vlash/run.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of deploying trained VLASH policies on real robot hardware for inference. It covers the command-line interface, inference pipeline architecture, control loop mechanics, and the role of key components in achieving real-time robot control.

For detailed information on specific topics:
- Inference pipeline internals: see [Inference Pipeline Overview](#5.1)
- Asynchronous execution management: see [VLASHAsyncManager](#5.2)
- Robot hardware setup: see [Robot Configuration](#5.3)
- Synchronous vs asynchronous modes: see [Inference Modes](#5.4)
- Complete configuration parameters: see [Inference Configuration Reference](#5.5)
- Performance optimization: see [Policy Model Optimization](#5.6)
- Debugging and visualization: see [Visualization and Debugging](#5.7)

**Sources:** [README.md:1-81](), [vlash/run.py:1-532]()

## Overview

VLASH inference enables real-time robot control using trained Vision-Language-Action (VLA) policies. The system achieves >30Hz control rates through asynchronous inference that overlaps policy computation with robot execution. The core innovation is future-state-aware prediction: when generating the next action chunk, the system conditions on the predicted final state of the current chunk rather than the actual robot state, compensating for temporal delays inherent in asynchronous execution.

The inference system integrates with LeRobot's robot interfaces and camera systems, using the same robot configurations as the LeRobot ecosystem while adding VLASH-specific async execution capabilities.

**Sources:** [README.md:18-35](), [vlash/run.py:16-29]()

## Command-Line Interface

The `vlash run` command is the main entry point for inference:

```bash
# Basic asynchronous inference
vlash run examples/inference/async.yaml

# Synchronous inference (no overlap)
vlash run examples/inference/sync.yaml

# With action quantization for 2x speedup
vlash run examples/inference/sync.yaml --action_quant_ratio=2

# Override task description
vlash run examples/inference/async.yaml --single_task="pick up the red cube"
```

The command accepts a YAML configuration file path and optional CLI argument overrides. All parameters in the configuration file can be overridden via command-line flags.

**Sources:** [README.md:57-66](), [vlash/run.py:463-523]()

## Inference System Architecture

The following diagram shows the complete inference architecture with code entity mappings:

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["vlash run<br/>CLI command"]
        RunFunc["run()<br/>vlash/run.py:463-523"]
    end
    
    subgraph "Configuration"
        RunConfig["RunConfig<br/>vlash/configs.py"]
        PolicyConfig["PreTrainedConfig<br/>lerobot.configs.policies"]
        RobotConfig["robot config<br/>cfg.robot"]
    end
    
    subgraph "Robot Hardware Layer"
        MakeRobot["make_robot_from_config()<br/>lerobot.robots"]
        Robot["Robot instance<br/>lerobot.robots.Robot"]
        Cameras["robot.cameras"]
        Actions["robot.action_features"]
        Observations["robot.observation_features"]
    end
    
    subgraph "Policy Layer"
        LoadPolicy["load_and_compile_policy()<br/>vlash/run.py:367-385"]
        PolicyClass["PreTrainedPolicy<br/>lerobot.policies.pretrained"]
        CompileWarmup["warmup_compiled_policy()<br/>vlash/run.py:388-443"]
    end
    
    subgraph "Execution Layer"
        RunLoop["run_loop()<br/>vlash/run.py:284-364"]
        AsyncMgr["VLASHAsyncManager<br/>vlash/run.py:57-246"]
        GetAction["get_action()<br/>vlash/run.py:214-245"]
    end
    
    subgraph "Data Flow"
        GetObs["robot.get_observation()"]
        BuildFrame["build_dataset_frame()<br/>lerobot.datasets.utils"]
        PrepObs["prepare_observation_for_inference()<br/>lerobot.utils.control_utils"]
        PredictChunk["policy.predict_action_chunk()"]
        SendAction["robot.send_action()"]
    end
    
    CLI --> RunFunc
    RunFunc --> RunConfig
    RunFunc --> MakeRobot
    RunFunc --> LoadPolicy
    RunFunc --> RunLoop
    
    RobotConfig --> MakeRobot
    MakeRobot --> Robot
    Robot --> Cameras
    Robot --> Actions
    Robot --> Observations
    
    PolicyConfig --> LoadPolicy
    LoadPolicy --> PolicyClass
    PolicyClass --> CompileWarmup
    
    RunLoop --> AsyncMgr
    RunLoop --> GetObs
    AsyncMgr --> GetAction
    
    GetObs --> BuildFrame
    BuildFrame --> GetAction
    GetAction --> PrepObs
    PrepObs --> PredictChunk
    PredictChunk --> AsyncMgr
    GetAction --> SendAction
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `run()` | [vlash/run.py:463-523]() | Main entry point, orchestrates initialization and execution |
| `VLASHAsyncManager` | [vlash/run.py:57-246]() | Manages action chunk execution and async inference |
| `run_loop()` | [vlash/run.py:284-364]() | Core control loop executing at target FPS |
| `load_and_compile_policy()` | [vlash/run.py:367-385]() | Loads pretrained policy from checkpoint |
| `validate_robot_cameras()` | [vlash/run.py:248-281]() | Ensures robot cameras match policy expectations |

**Sources:** [vlash/run.py:1-532](), [README.md:57-61]()

## Inference Pipeline Flow

The inference process follows this sequence of operations:

```mermaid
sequenceDiagram
    participant CLI as "vlash run command"
    participant Main as "run() function"
    participant Robot as "Robot instance"
    participant Policy as "PreTrainedPolicy"
    participant AsyncMgr as "VLASHAsyncManager"
    participant Loop as "run_loop()"
    
    CLI->>Main: Parse config
    Main->>Main: init_logging()
    Main->>Main: validate single_task
    Main->>Robot: make_robot_from_config()
    Main->>Main: validate_robot_cameras()
    Main->>Policy: load_and_compile_policy()
    Policy->>Policy: warmup_compiled_policy()
    Main->>Robot: robot.connect()
    Main->>Main: init_keyboard_listener()
    
    Main->>Loop: run_loop(robot, policy, ...)
    Loop->>AsyncMgr: Create VLASHAsyncManager
    
    loop "Control Loop @ target FPS"
        Loop->>AsyncMgr: should_fetch_observation()
        alt "Need observation"
            Loop->>Robot: robot.get_observation()
            Loop->>Loop: build_dataset_frame()
        end
        
        Loop->>AsyncMgr: get_action(observation_frame)
        
        AsyncMgr->>AsyncMgr: Check chunk state
        alt "Bootstrap / Switch chunk"
            AsyncMgr->>AsyncMgr: launch_next_inference()
            AsyncMgr->>AsyncMgr: prepare_observation_for_inference()
            AsyncMgr->>Policy: predict_action_chunk()
            Policy-->>AsyncMgr: action_chunk tensor
        end
        
        AsyncMgr->>AsyncMgr: get_current_action()
        AsyncMgr-->>Loop: action dict
        
        alt "Quantization step"
            Loop->>Robot: robot.send_action(action)
        end
        
        Loop->>Loop: busy_wait() to maintain FPS
    end
    
    Main->>Robot: robot.disconnect()
```

**Pipeline Stages:**

1. **Initialization** ([vlash/run.py:473-495]()): Parse configuration, setup logging, validate task description, initialize Rerun if requested
2. **Robot Setup** ([vlash/run.py:489-491]()): Create robot instance and validate camera configuration matches policy
3. **Policy Loading** ([vlash/run.py:494]()): Load pretrained policy and optionally compile with torch.compile
4. **Connection** ([vlash/run.py:498-499]()): Connect to robot hardware and setup keyboard listener
5. **Control Loop** ([vlash/run.py:505-516]()): Execute run_loop at target FPS until time limit or manual interrupt
6. **Cleanup** ([vlash/run.py:518-522]()): Disconnect robot and stop keyboard listener

**Sources:** [vlash/run.py:463-523](), [vlash/run.py:284-364]()

## Control Loop Execution

The `run_loop()` function implements the core real-time control logic:

```mermaid
flowchart TD
    Start["run_loop() starts<br/>vlash/run.py:284"]
    
    Init["Initialize:<br/>- Reset policy state<br/>- Create VLASHAsyncManager<br/>- Calculate effective_overlap_steps<br/>lines 315-327"]
    
    LoopStart["Loop iteration starts<br/>line 334"]
    
    CheckExit{"events['exit_early']?<br/>line 338"}
    
    CheckFetch{"async_manager.should_fetch_observation()?<br/>line 343"}
    
    FetchObs["robot.get_observation()<br/>build_dataset_frame()<br/>lines 344-345"]
    
    GetAction["action = async_manager.get_action()<br/>line 350"]
    
    CheckQuant{"(step_count+1) % action_quant_ratio == 0?<br/>line 353"}
    
    SendAction["robot.send_action(action)<br/>line 354"]
    
    LogData["log_rerun_data()<br/>if display_data<br/>lines 357-358"]
    
    BusyWait["busy_wait(1/fps - elapsed)<br/>line 362"]
    
    Increment["step_count += 1<br/>line 364"]
    
    CheckTime{"time < control_time_s?<br/>line 334"}
    
    End["Return from loop"]
    
    Start --> Init
    Init --> LoopStart
    LoopStart --> CheckExit
    CheckExit -->|"Yes"| End
    CheckExit -->|"No"| CheckFetch
    CheckFetch -->|"Yes"| FetchObs
    CheckFetch -->|"No"| GetAction
    FetchObs --> GetAction
    GetAction --> CheckQuant
    CheckQuant -->|"Yes"| SendAction
    CheckQuant -->|"No"| Increment
    SendAction --> LogData
    LogData --> BusyWait
    BusyWait --> Increment
    Increment --> CheckTime
    CheckTime -->|"Yes"| LoopStart
    CheckTime -->|"No"| End
```

**Key Control Loop Parameters:**

| Parameter | Type | Purpose | Location |
|-----------|------|---------|----------|
| `fps` | int | Target control frequency (Hz) | [vlash/run.py:288]() |
| `action_quant_ratio` | int | Action decimation factor for speedup | [vlash/run.py:292]() |
| `inference_overlap_steps` | int | Steps of overlap between chunks | [vlash/run.py:293]() |
| `control_time_s` | int/float | Total runtime duration | [vlash/run.py:295]() |
| `display_data` | bool | Enable Rerun visualization | [vlash/run.py:294]() |

**Timing Mechanism:**

The loop uses `busy_wait()` ([vlash/run.py:362]()) to maintain precise timing rather than `time.sleep()`, ensuring consistent FPS even with variable inference latency. The effective FPS is `fps / action_quant_ratio` when action quantization is enabled.

**Sources:** [vlash/run.py:284-364]()

## VLASHAsyncManager Component

The `VLASHAsyncManager` class ([vlash/run.py:57-246]()) is the core component enabling asynchronous inference. It manages:

**Chunk State Management:**

```mermaid
stateDiagram-v2
    [*] --> NotRunning: "Initialization"
    NotRunning --> Executing: "Bootstrap:<br/>launch_next_inference()<br/>current_chunk = result"
    
    Executing --> Computing: "At n_action_steps - overlap_steps:<br/>launch_next_inference()<br/>next_chunk = result (async)"
    
    Computing --> Computing: "Continue executing<br/>current_chunk[index]"
    
    Computing --> Switching: "Reach end of chunk:<br/>chunk_index == 0"
    
    Switching --> Executing: "Transfer:<br/>current_chunk = next_chunk.cpu()<br/>next_chunk = None"
    
    Executing --> Executing: "Execute action:<br/>get_current_action()"
```

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `should_fetch_observation()` | Determines when to capture camera frames | [vlash/run.py:150-160]() |
| `should_launch_next_inference()` | Triggers next chunk computation | [vlash/run.py:139-148]() |
| `launch_next_inference()` | Computes action chunk with future-state awareness | [vlash/run.py:179-212]() |
| `get_action()` | Main interface called each loop iteration | [vlash/run.py:214-245]() |
| `get_current_action()` | Extracts current action from executing chunk | [vlash/run.py:162-177]() |

**Future-State Awareness:**

The critical innovation is at [vlash/run.py:194-197](): when computing the next chunk, the observation state is replaced with the final action of the current chunk (`self.current_chunk[self.n_action_steps - 1]`). This conditions the policy on where the robot *will be* when the next chunk starts executing, compensating for the temporal delay between observation capture and action execution.

For detailed implementation, see [VLASHAsyncManager](#5.2).

**Sources:** [vlash/run.py:57-246]()

## Configuration System

Inference behavior is controlled via YAML configuration files and CLI overrides. The main configuration structure:

```yaml
# examples/inference/async.yaml structure
policy:
  type: "pi05_vlash"
  pretrained_path: "path/to/checkpoint"
  compile_model: true
  device: "cuda"

robot:
  type: "so101_follower"
  cameras: {...}
  
single_task: "pick up the cube"
fps: 30
inference_overlap_steps: 4  # Async mode
action_quant_ratio: 1
control_time_s: 60
display_data: false
```

**Configuration Classes:**

- `RunConfig` ([vlash/configs.py]()): Top-level inference configuration
- `PreTrainedConfig`: Policy-specific configuration loaded from checkpoint

**Key Inference Parameters:**

| Parameter | Description | Async | Sync |
|-----------|-------------|-------|------|
| `inference_overlap_steps` | Overlap between chunk execution and next inference | 4 | 0 |
| `action_quant_ratio` | Action decimation factor | 1 | 1-2 |
| `fps` | Target control frequency | 30 | 30 |
| `compile_model` | Enable torch.compile optimization | true | true |

For complete parameter reference, see [Inference Configuration Reference](#5.5).

**Sources:** [vlash/run.py:463-474](), [README.md:57-66]()

## Policy Loading and Optimization

The policy loading process includes several optimization steps:

```mermaid
flowchart LR
    Config["RunConfig<br/>policy.pretrained_path"]
    
    GetClass["get_policy_class()<br/>vlash/policies/factory.py"]
    
    FromPretrained["PreTrainedPolicy.from_pretrained()<br/>Load checkpoint + config"]
    
    CheckCompile{"cfg.policy.compile_model?"}
    
    Warmup["warmup_compiled_policy()<br/>vlash/run.py:388-443"]
    
    DummyObs["Create dummy observations<br/>Match policy input shapes<br/>lines 411-433"]
    
    WarmupLoop["Run inference 3x<br/>Trigger torch.compile<br/>lines 438-440"]
    
    Ready["Policy ready for inference"]
    
    Config --> GetClass
    GetClass --> FromPretrained
    FromPretrained --> CheckCompile
    CheckCompile -->|"true"| Warmup
    CheckCompile -->|"false"| Ready
    Warmup --> DummyObs
    DummyObs --> WarmupLoop
    WarmupLoop --> Ready
```

**Warmup Process:**

The `warmup_compiled_policy()` function ([vlash/run.py:388-443]()) executes several inference passes with dummy data to trigger `torch.compile` optimization before real robot control begins. This avoids latency spikes during actual operation.

**Dummy Observation Construction:**

- Image observations: `torch.zeros((1, channels, height, width))` matching `policy.config.image_features`
- State observations: `torch.zeros((1, state_dim))` matching `policy.config.input_features["observation.state"]`
- Task string: Uses `single_task` or empty string

For GPU optimization techniques, see [Policy Model Optimization](#5.6).

**Sources:** [vlash/run.py:367-443]()

## Robot Camera Validation

Camera configuration must exactly match between robot and policy:

```mermaid
flowchart TD
    Robot["Robot instance<br/>robot.cameras"]
    Policy["PreTrainedConfig<br/>policy.image_features"]
    
    GetRobotCams["robot_camera_names = robot.cameras.keys()"]
    PrefixRobot["robot_image_features =<br/>'observation.images.{name}'"]
    
    GetPolicyCams["policy_camera_features =<br/>policy.image_features.keys()"]
    
    Compare{"robot_image_features ==<br/>policy_camera_features?"}
    
    Success["Validation passed"]
    Error["ValueError: Camera mismatch"]
    
    Robot --> GetRobotCams
    GetRobotCams --> PrefixRobot
    Policy --> GetPolicyCams
    
    PrefixRobot --> Compare
    GetPolicyCams --> Compare
    
    Compare -->|"Yes"| Success
    Compare -->|"No"| Error
```

The `validate_robot_cameras()` function ([vlash/run.py:248-281]()) performs strict validation. Mismatches cause immediate failure with detailed error messages showing the difference between robot and policy camera sets.

**Sources:** [vlash/run.py:248-281]()

## Practical Examples

### Basic Asynchronous Inference

```bash
# Use async-trained policy with overlap
vlash run examples/inference/async.yaml
```

This runs with `inference_overlap_steps: 4`, enabling overlapped execution and inference for >30Hz control rates.

### Synchronous Inference

```bash
# No overlap, simpler execution
vlash run examples/inference/sync.yaml
```

This runs with `inference_overlap_steps: 0`, suitable for testing or when latency is not critical.

### Action Quantization for Speed

```bash
# 2x robot execution speed by decimating actions
vlash run examples/inference/sync.yaml --action_quant_ratio=2
```

Action quantization ([README.md:64-66]()) decimates the action sequence, sending every Nth action to the robot. This achieves faster physical motion at the cost of some smoothness.

### With Visualization

```bash
# Enable Rerun for debugging
vlash run examples/inference/async.yaml --display_data=true
```

Rerun visualization shows real-time camera feeds and action trajectories. See [Visualization and Debugging](#5.7) for details.

### Custom Runtime

```bash
# Run for 120 seconds instead of default 60
vlash run examples/inference/async.yaml --control_time_s=120
```

**Sources:** [README.md:57-66](), [vlash/run.py:284-364]()

## Error Handling and Safety

The inference system includes several safety mechanisms:

**Validation Checks:**

1. **Task Description** ([vlash/run.py:477-482]()): Ensures `single_task` is not empty or placeholder
2. **Camera Configuration** ([vlash/run.py:491]()): Validates robot cameras match policy expectations
3. **Overlap Steps** ([vlash/run.py:118-121]()): Ensures `overlap_steps < n_action_steps`

**Keyboard Interrupt:**

The system monitors for Escape key press via `events["exit_early"]` ([vlash/run.py:338-340]()), allowing manual interruption during execution.

**Cleanup:**

The `finally` block ([vlash/run.py:517-522]()) ensures robot disconnection and listener cleanup even on errors.

**Sources:** [vlash/run.py:463-523]()

## Integration with LeRobot

VLASH inference leverages LeRobot's ecosystem:

| Component | LeRobot Module | Purpose |
|-----------|----------------|---------|
| Robot interfaces | `lerobot.robots` | Hardware abstraction and control |
| Camera systems | `lerobot.robots.Robot.cameras` | Observation capture |
| Dataset utilities | `lerobot.datasets.utils` | Frame building |
| Control utilities | `lerobot.utils.control_utils` | Observation preprocessing |

**Key LeRobot Functions Used:**

- `make_robot_from_config()`: Robot instantiation ([vlash/run.py:489]())
- `build_dataset_frame()`: Convert observations to dataset format ([vlash/run.py:345]())
- `prepare_observation_for_inference()`: Normalize and batch observations ([vlash/run.py:201-206]())
- `busy_wait()`: Precise timing control ([vlash/run.py:362]())

For LeRobot integration details, see [LeRobot Integration](#7.1).

**Sources:** [vlash/run.py:39-51](), [README.md:31]()

---

