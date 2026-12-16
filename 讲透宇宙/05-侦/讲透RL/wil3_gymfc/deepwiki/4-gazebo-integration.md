<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 4 Gazebo Integration · fetched 2026-12-07 -->

# Gazebo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp)
- [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh](gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh)
- [gymfc/envs/assets/gazebo/worlds/attitude.world](gymfc/envs/assets/gazebo/worlds/attitude.world)

</details>



This document explains how GymFC integrates with the Gazebo simulator to provide realistic flight dynamics and sensor simulation. It covers the core plugin architecture, world configuration, and communication protocols that enable reinforcement learning training in a physics-based environment.

For information about the digital twin aircraft models and SDF structure, see [Aircraft Models](#4.3). For details about the communication layer protocols, see [Communication Layer](#3.3).

## Integration Architecture

GymFC integrates with Gazebo through a world plugin system that manages simulation stepping, sensor data collection, and motor command distribution. The integration enables synchronized communication between the Python training environment and the C++ physics simulation.

```mermaid
graph TB
    subgraph "GymFC Python Environment"
        FlightControlEnv["FlightControlEnv"]
        UDPClient["UDP Client"]
    end
    
    subgraph "Gazebo World"
        WorldPlugin["FlightControllerPlugin<br/>(World Plugin)"]
        UDPServer["UDP Server"]
        SimStepping["Simulation Stepping<br/>world->Step(1)"]
    end
    
    subgraph "Digital Twin Model"
        AircraftPlugin["AircraftConfigPlugin<br/>(Model Plugin)"]
        IMUSensor["IMU Sensor"]
        ESCSensors["ESC Sensors"]
        MotorActuators["Motor Actuators"]
    end
    
    subgraph "Training Rig"
        TrainingRig["attitude_control_training_rig"]
        BallJoint["Ball Joint Constraint"]
    end
    
    FlightControlEnv --> UDPClient
    UDPClient <--> UDPServer
    UDPServer --> WorldPlugin
    WorldPlugin --> SimStepping
    
    WorldPlugin --> AircraftPlugin
    AircraftPlugin --> IMUSensor
    AircraftPlugin --> ESCSensors
    AircraftPlugin --> MotorActuators
    
    WorldPlugin --> TrainingRig
    TrainingRig --> BallJoint
    BallJoint --> AircraftPlugin
```

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:155-199](), [gymfc/envs/assets/gazebo/worlds/attitude.world:50-54]()

## FlightControllerPlugin

The `FlightControllerPlugin` serves as the primary interface between GymFC and Gazebo, implemented as a world plugin that manages the simulation lifecycle and coordinates all communication.

### Plugin Initialization

The plugin initializes UDP communication, loads the digital twin model, and sets up sensor subscriptions during the `Load` phase:

```mermaid
sequenceDiagram
    participant Gazebo as "Gazebo"
    participant Plugin as "FlightControllerPlugin"
    participant DigitalTwin as "Digital Twin Model"
    participant Sensors as "Sensor Plugins"
    
    Gazebo->>Plugin: Load(world, sdf)
    Plugin->>Plugin: ProcessSDF()
    Plugin->>Plugin: LoadVars()
    Plugin->>Plugin: ParseDigitalTwinSDF()
    Plugin->>DigitalTwin: LoadDigitalTwin()
    Plugin->>Sensors: Subscribe to IMU/ESC topics
    Plugin->>Plugin: InitState()
    Plugin->>Gazebo: world->SetPaused(true)
    Plugin->>Plugin: Start LoopThread()
```

The plugin performs several key initialization steps:

| Phase | Function | Purpose |
|-------|----------|---------|
| SDF Processing | `ProcessSDF()` | Parse plugin configuration parameters |
| Environment Loading | `LoadVars()` | Read environment variables for port and digital twin path |
| Digital Twin Parsing | `ParseDigitalTwinSDF()` | Extract aircraft configuration from SDF |
| Model Loading | `LoadDigitalTwin()` | Insert aircraft model into world and create constraints |
| Sensor Setup | Sensor subscriptions | Subscribe to IMU and ESC sensor topics |
| Communication | UDP socket binding | Bind to specified port for environment communication |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:155-199](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:74-89]()

### Simulation Loop Management

The plugin manages the simulation through a dedicated thread that handles action reception, sensor synchronization, and state transmission:

```mermaid
graph TD
    LoopThread["LoopThread()"]
    ReceiveAction["ReceiveAction()"]
    CheckReset["Check world_control<br/>== RESET"]
    FlushSensors["FlushSensors()"]
    PublishMotors["Publish MotorCommand"]
    StepSim["world->Step(1)"]
    WaitSensors["WaitForSensorsThenSend()"]
    SendState["SendState()"]
    
    LoopThread --> ReceiveAction
    ReceiveAction --> CheckReset
    CheckReset -->|RESET| FlushSensors
    CheckReset -->|STEP| PublishMotors
    FlushSensors --> SendState
    PublishMotors --> StepSim
    StepSim --> WaitSensors
    WaitSensors --> SendState
    SendState --> ReceiveAction
```

The plugin implements precise sensor synchronization using a callback counting mechanism that ensures all expected sensor data is received before sending state back to the environment.

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:593-651](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:677-701]()

### Environment Variables

The plugin relies on environment variables for configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `GYMFC_SITL_PORT` | UDP communication port | 9002 |
| `GYMFC_DIGITAL_TWIN_SDF` | Path to aircraft SDF file | Required |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:37-40](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:218-240]()

## World Configuration

The Gazebo world is configured through the `attitude.world` file, which defines the physics engine, training rig, and plugin loading:

### Physics Configuration

The world uses the DART physics engine with specific parameters optimized for flight control training:

```xml
<physics type="dart">
  <real_time_update_rate>0</real_time_update_rate>
  <max_step_size>0.001</max_step_size> 
</physics>
```

Key physics settings include:
- **Gravity disabled**: `<gravity>0 0 0</gravity>` to isolate attitude control
- **DART physics engine**: Provides deterministic and stable simulation
- **1ms step size**: High-frequency updates for responsive control
- **No real-time constraint**: Allows faster-than-real-time training

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:5-17]()

### Training Rig Integration

The world includes the `attitude_control_training_rig` model that provides ball joint constraints for the aircraft:

```xml
<include>
  <uri>model://attitude_control_training_rig</uri>
</include>
```

The training rig constrains aircraft movement to rotation only, focusing training on attitude control while eliminating translational dynamics.

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:45-47](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:49]()

### Plugin Configuration

The `FlightControllerPlugin` is loaded as a world plugin with configuration parameters:

```xml
<plugin name="gymfc_plugin" filename="libFlightControllerPlugin.so">
  <connectionTimeoutMaxCount>5</connectionTimeoutMaxCount>
  <loopRate>1000.0</loopRate>
  <robotNamespace>gymfc</robotNamespace>
</plugin>
```

**Sources:** [gymfc/envs/assets/gazebo/worlds/attitude.world:50-54]()

## Communication Protocols

The plugin implements UDP-based communication using Protocol Buffers for message serialization:

### Message Flow

```mermaid
sequenceDiagram
    participant Env as "FlightControlEnv"
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo Sensors"
    
    Note over Env,Gazebo: Action Step
    Env->>Plugin: ActionPacket (UDP)
    Plugin->>Plugin: Parse motor commands
    Plugin->>Gazebo: Publish MotorCommand
    Plugin->>Gazebo: world->Step(1)
    
    Note over Env,Gazebo: Sensor Collection
    Gazebo->>Plugin: IMU data (callback)
    Gazebo->>Plugin: ESC data (callbacks)
    Plugin->>Plugin: WaitForSensorsThenSend()
    Plugin->>Env: StatePacket (UDP)
```

### Protocol Buffer Messages

The plugin handles several protobuf message types:

| Message Type | Direction | Content |
|-------------|-----------|---------|
| `Action` | Environment → Plugin | Motor commands, world control |
| `State` | Plugin → Environment | Sensor data, simulation time, status |
| `MotorCommand` | Plugin → Aircraft | Individual motor PWM values |
| `Imu` | Aircraft → Plugin | Angular velocity, acceleration, orientation |
| `EscSensor` | Aircraft → Plugin | Motor speed, temperature, current, voltage |

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:61-66](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.hh:31-35]()

## Digital Twin Loading

The plugin dynamically loads aircraft models from SDF files specified via environment variables:

### Loading Process

```mermaid
graph TD
    ParseSDF["ParseDigitalTwinSDF()"]
    ReadFile["sdf::readFile()"]
    FindPlugin["Find AircraftConfigPlugin"]
    ExtractConfig["Extract motor count<br/>CoT reference<br/>sensor config"]
    LoadModel["LoadDigitalTwin()"]
    InsertModel["world->InsertModelSDF()"]
    WaitModel["Wait for model insertion"]
    CreateConstraint["Create ball joint constraint"]
    AttachAircraft["Attach to training rig"]
    
    ParseSDF --> ReadFile
    ReadFile --> FindPlugin
    FindPlugin --> ExtractConfig
    ExtractConfig --> LoadModel
    LoadModel --> InsertModel
    InsertModel --> WaitModel
    WaitModel --> CreateConstraint
    CreateConstraint --> AttachAircraft
```

The plugin extracts critical configuration from the digital twin's `AircraftConfigPlugin`:
- **Motor count**: Number of actuators for ESC sensor subscriptions
- **Center of thrust**: Reference point for ball joint attachment
- **Sensor configuration**: Which sensors (IMU, ESC, battery) are available

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:366-440](), [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:441-543]()

### Constraint Creation

For DART physics, the plugin creates specialized ball joint constraints:

```cpp
// Create ball joint constraint with DART-specific implementation
dart::constraint::BallJointConstraintPtr mBallConstraint;
mBallConstraint = std::make_shared<dart::constraint::BallJointConstraint>(
    aircraftSkeleton->getBodyNode(centerOfThrustReferenceLink->GetName()), 
    location);
dartLink->DARTWorld()->getConstraintSolver()->addConstraint(mBallConstraint);
```

This provides precise constraint enforcement required for stable attitude control training.

**Sources:** [gymfc/envs/assets/gazebo/plugins/FlightControllerPlugin.cpp:500-531]()

---

