<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 7 Testing · fetched 2026-12-07 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/check_sim_stability.py](tests/check_sim_stability.py)
- [tests/test_axis.py](tests/test_axis.py)
- [tests/test_start_sim.py](tests/test_start_sim.py)
- [tests/test_step_sim.py](tests/test_step_sim.py)

</details>



This document covers the testing framework for validating GymFC installations and aircraft model configurations. The testing system provides tools to verify that the simulation environment, plugins, aircraft models, and sensor systems are functioning correctly before integration with reinforcement learning environments.

For information about training and monitoring, see [Training and Examples](#6). For details about the core simulation architecture being tested, see [Core Architecture](#3).

## Testing Framework Overview

GymFC includes a comprehensive testing suite designed to validate different aspects of the simulation stack in a specific order. The tests progress from basic connectivity verification to detailed stability analysis and sensor validation.

### Test Execution Sequence

```mermaid
flowchart TD
    Start["Start Testing"] --> TestStart["test_start_sim.py<br/>Basic Plugin Loading"]
    TestStart --> CheckStability["check_sim_stability.py<br/>(Optional) Model Stability"]
    CheckStability --> TestStep["test_step_sim.py<br/>Motor Command Validation"]
    TestStep --> TestAxis["test_axis.py<br/>IMU Orientation Validation"]
    TestAxis --> Complete["Testing Complete"]
    
    TestStart --> |"Failure"| Debug1["Debug Plugin/Model Issues"]
    CheckStability --> |"Instability Detected"| Debug2["Debug Physics Settings"]
    TestStep --> |"Wrong Motor Response"| Debug3["Debug Motor Configuration"]
    TestAxis --> |"Wrong IMU Response"| Debug4["Debug Sensor Configuration"]
```

Sources: [tests/README.md:1-54]()

### Test Architecture Components

The testing framework creates minimal `FlightControlEnv` subclasses that implement the required abstract methods with stub implementations, allowing focus on specific validation aspects.

```mermaid
graph TB
    subgraph "Test Environment Classes"
        TestSim["Sim Classes<br/>(test-specific)"]
        BaseEnv["FlightControlEnv<br/>(Base Class)"]
    end
    
    subgraph "Test Scripts"
        StartSim["test_start_sim.py"]
        StepSim["test_step_sim.py"] 
        AxisTest["test_axis.py"]
        StabilityCheck["check_sim_stability.py"]
    end
    
    subgraph "Validation Targets"
        PluginLoad["Plugin Loading"]
        MotorControl["Motor Commands"]
        SensorData["IMU/ESC Sensors"]
        ModelStability["Physics Stability"]
    end
    
    subgraph "External Dependencies"
        Gazebo["Gazebo Simulator"]
        PyGazebo["py3gazebo<br/>(Optional)"]
        Matplotlib["matplotlib<br/>(Optional)"]
    end
    
    TestSim --> BaseEnv
    StartSim --> TestSim
    StepSim --> TestSim
    AxisTest --> TestSim
    StabilityCheck --> TestSim
    
    StartSim --> PluginLoad
    StepSim --> MotorControl
    AxisTest --> SensorData
    StabilityCheck --> ModelStability
    
    TestSim --> Gazebo
    StabilityCheck --> PyGazebo
    StabilityCheck --> Matplotlib
```

Sources: [tests/test_start_sim.py:6-19](), [tests/test_step_sim.py:18-32](), [tests/test_axis.py:45-51]()

## Core Test Scripts

### Basic Connectivity Test

The `test_start_sim.py` script provides the simplest validation test, confirming that Gazebo plugins and aircraft models load correctly.

| Test Component | Validation |
|----------------|------------|
| Plugin Loading | FlightControllerPlugin and AircraftConfigPlugin initialize |
| Model Loading | Aircraft SDF file parses and loads in Gazebo |
| World Setup | Training rig and physics environment configure properly |

```mermaid
sequenceDiagram
    participant Script as "test_start_sim.py"
    participant Sim as "Sim Environment"
    participant Gazebo as "Gazebo Process"
    participant Plugin as "Flight Plugins"
    
    Script->>Sim: "Initialize with aircraft config"
    Sim->>Gazebo: "Launch with attitude.world"
    Gazebo->>Plugin: "Load FlightControllerPlugin"
    Gazebo->>Plugin: "Load AircraftConfigPlugin"
    Plugin-->>Gazebo: "Initialization complete"
    Gazebo-->>Sim: "World ready"
    Sim->>Gazebo: "render().wait()"
    Note over Script,Plugin: "GUI displays aircraft in training rig"
```

The test creates a minimal `Sim` class with stub implementations of required abstract methods from `FlightControlEnv`:

- `state()` - Returns aircraft state (stubbed)
- `desired_state()` - Returns target state (stubbed) 
- `is_done()` - Episode termination logic (stubbed)
- `on_observation()` - Observation processing (stubbed)
- `on_reset()` - Reset handling (stubbed)

Sources: [tests/test_start_sim.py:6-19](), [tests/README.md:7-21]()

### Motor Command Validation

The `test_step_sim.py` script validates motor command processing and simulation stepping with user-specified motor values.

```mermaid
graph LR
    subgraph "Input Processing"
        CLI["Command Line Arguments"]
        MotorValues["Motor Value Array"]
        Config["Aircraft Config Path"]
    end
    
    subgraph "Simulation Loop"
        Reset["env.reset()"]
        StepSim["env.step_sim(motor_values)"]
        ForceRead["Read env.force"]
        UserInput["User Input<br/>[enter] or 'q'"]
    end
    
    subgraph "Validation Points"
        MotorResponse["Motor Rotation Direction"]
        ForceGeneration["Force Vector Output"]
        StepTiming["Simulation Step Timing"]
    end
    
    CLI --> MotorValues
    CLI --> Config
    Config --> Reset
    Reset --> StepSim
    StepSim --> ForceRead
    ForceRead --> UserInput
    UserInput --> StepSim
    
    StepSim --> MotorResponse
    ForceRead --> ForceGeneration
    StepSim --> StepTiming
```

Key validation features:
- Manual motor value specification via command line arguments
- Interactive stepping with force vector display
- Configurable step delays for visual inspection
- Simulation time limit controls

Sources: [tests/test_step_sim.py:7-16](), [tests/test_step_sim.py:39-55](), [tests/README.md:38-44]()

### IMU and Sensor Validation

The `test_axis.py` script systematically tests IMU orientation and motor axis mapping using predefined motor command sequences.

```mermaid
graph TD
    subgraph "Motor Command Sequences"
        RollLeft["Roll Left<br/>[1,1,0,0]"]
        RollRight["Roll Right<br/>[0,0,1,1]"]
        PitchForward["Pitch Forward<br/>[1,0,1,0]"]
        PitchBack["Pitch Backwards<br/>[0,1,0,1]"]
        YawCCW["Yaw CCW<br/>[1,0,0,1]"]
        YawCW["Yaw CW<br/>[0,1,1,0]"]
    end
    
    subgraph "Sensor Readings"
        AngularVel["IMU Angular Velocity<br/>env.imu_angular_velocity_rpy"]
        LinearAccel["IMU Linear Acceleration<br/>env.imu_linear_acceleration_xyz"]
        Orientation["IMU Orientation<br/>env.imu_orientation_quat"]
        MotorSpeed["ESC Motor Speed<br/>env.esc_motor_angular_velocity"]
    end
    
    subgraph "Validation Checks"
        AxisMapping["Axis Direction Mapping"]
        SensorData["Sensor Data Availability"]
        ResponseMagnitude["Response Magnitude"]
    end
    
    RollLeft --> AngularVel
    RollRight --> AngularVel
    PitchForward --> AngularVel
    PitchBack --> AngularVel
    YawCCW --> AngularVel
    YawCW --> AngularVel
    
    AngularVel --> AxisMapping
    LinearAccel --> SensorData
    Orientation --> SensorData
    MotorSpeed --> ResponseMagnitude
```

The test systematically applies each motor command pattern and displays:
- Roll, Pitch, Yaw angular velocities in rad/s
- X, Y, Z linear accelerations
- Quaternion orientation (X, Y, Z, W)
- Individual motor angular velocities (when available)

Sources: [tests/test_axis.py:8-21](), [tests/test_axis.py:32-36](), [tests/README.md:46-53]()

## Stability Testing Tools

### Model Stability Analysis

The `check_sim_stability.py` script provides advanced stability testing by monitoring aircraft component positions during high-stress motor commands. This test requires optional dependencies `py3gazebo` and `matplotlib`.

```mermaid
graph TB
    subgraph "Data Collection"
        GazeboMsgs["Gazebo Pose Messages<br/>/gazebo/default/pose/info"]
        PoseCallback["pose_callback()<br/>60Hz Update Rate"]
        EdgeComputation["compute_edges()<br/>Distance Matrix"]
    end
    
    subgraph "Stability Analysis"
        DistanceTracking["Component Distance Tracking"]
        ThresholdCheck["Threshold Comparison<br/>(1e-6 meters default)"]
        DriftDetection["Model Drift Detection"]
    end
    
    subgraph "Motor Stress Testing"
        SingleMotor["Individual Motor Tests<br/>[1,0,0,0] variants"]
        AxisCombinations["Axis Combinations<br/>[1,1,0,0] variants"]
        ComplexPatterns["Complex Patterns<br/>[1,1,1,0] variants"]
    end
    
    subgraph "Visualization"
        Plot3D["3D Scatter Plot<br/>Angular Velocity Space"]
        ColorMapping["Color-Coded Stability<br/>Distance Sum"]
        StabilityBounds["Stability Region Boundary"]
    end
    
    GazeboMsgs --> PoseCallback
    PoseCallback --> EdgeComputation
    EdgeComputation --> DistanceTracking
    DistanceTracking --> ThresholdCheck
    ThresholdCheck --> DriftDetection
    
    SingleMotor --> DistanceTracking
    AxisCombinations --> DistanceTracking
    ComplexPatterns --> DistanceTracking
    
    DriftDetection --> Plot3D
    DriftDetection --> ColorMapping
    Plot3D --> StabilityBounds
```

The stability test uses a `GazeboMessageHandler` class that:
- Subscribes to Gazebo pose information at ~60Hz
- Computes distance matrices between aircraft subcomponents
- Tracks changes in component distances over time
- Identifies instability when distance changes exceed threshold

Sources: [tests/check_sim_stability.py:19-44](), [tests/check_sim_stability.py:70-86](), [tests/README.md:22-36]()

### Stability Data Processing

```mermaid
flowchart LR
    subgraph "Data Collection Phase"
        MotorRamp["Motor Command Ramping"]
        PoseTracking["Component Pose Tracking"]
        AngularVelLog["Angular Velocity Logging"]
    end
    
    subgraph "Analysis Phase"
        EdgeCalc["Edge Distance Calculation"]
        DriftSum["Total Drift Summation"]
        ThresholdComp["Threshold Comparison"]
    end
    
    subgraph "Visualization Phase"
        DataNorm["Data Normalization"]
        ColorMap["Color Mapping<br/>(plasma colormap)"]
        Plot3D["3D Visualization"]
    end
    
    MotorRamp --> PoseTracking
    PoseTracking --> AngularVelLog
    AngularVelLog --> EdgeCalc
    EdgeCalc --> DriftSum
    DriftSum --> ThresholdComp
    ThresholdComp --> DataNorm
    DataNorm --> ColorMap
    ColorMap --> Plot3D
```

The `DataLogger` class processes results by:
- Synchronizing pose data with angular velocity measurements
- Computing stability boundaries in angular velocity space
- Generating 3D visualizations with color-coded stability regions
- Identifying minimum rates where instability occurs

Sources: [tests/check_sim_stability.py:233-268](), [tests/check_sim_stability.py:323-377]()

## Test Configuration and Usage

### Command Line Interface

All test scripts follow a consistent command line interface pattern:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `aircraftconfig` | Path to aircraft SDF file | `../modules/digitaltwins/nf1/model.sdf` |
| `--gymfc-config` | Override default configuration | `./custom_gymfc.ini` |
| `--verbose` | Enable verbose logging | `--verbose` |
| `--max-sim-time` | Simulation duration limit | `--max-sim-time=5.0` |

### Test-Specific Parameters

**test_step_sim.py**:
- `value` (required): Motor command values (one per motor)
- `--delay`: Step delay for visual inspection

**test_axis.py**:
- `--scale`: Motor command scaling factor

**check_sim_stability.py**:
- `--gazebo-version`: Gazebo version for message compatibility
- `--gazebo-port`/`--gazebo-host`: Gazebo connection parameters
- `--render`: Launch Gazebo GUI during testing

Sources: [tests/test_step_sim.py:41-47](), [tests/test_axis.py:55-61](), [tests/check_sim_stability.py:398-406]()

### Integration with CI/CD

The testing framework integrates with the broader GymFC development workflow:

```mermaid
graph LR
    subgraph "Development Cycle"
        CodeChange["Code Changes"]
        LocalTest["Local Testing"]
        CITrigger["CI Pipeline"]
    end
    
    subgraph "Test Execution"
        BasicTests["Basic Connectivity"]
        StabilityTests["Stability Validation"]
        SensorTests["Sensor Validation"]
    end
    
    subgraph "Validation Gates"
        PluginCheck["Plugin Loading"]
        PhysicsCheck["Physics Stability"]
        SensorCheck["Sensor Accuracy"]
    end
    
    CodeChange --> LocalTest
    LocalTest --> CITrigger
    CITrigger --> BasicTests
    BasicTests --> StabilityTests
    StabilityTests --> SensorTests
    
    BasicTests --> PluginCheck
    StabilityTests --> PhysicsCheck
    SensorTests --> SensorCheck
```

The test suite provides validation checkpoints for ensuring that modifications to the GymFC codebase, Gazebo plugins, or aircraft models maintain simulation fidelity and stability.

Sources: [tests/README.md:1-6]()

---

