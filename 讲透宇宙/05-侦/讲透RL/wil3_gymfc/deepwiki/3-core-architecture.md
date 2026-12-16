<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)
- [gymfc/envs/assets/gazebo/plugins/build_plugin.sh](gymfc/envs/assets/gazebo/plugins/build_plugin.sh)
- [gymfc/envs/fc_env.py](gymfc/envs/fc_env.py)
- [setup.py](setup.py)

</details>



This document covers the fundamental architectural components of GymFC and how they interact to provide a reinforcement learning framework for flight control. It focuses on the core classes, communication protocols, and system integration patterns that form the foundation of the framework.

For information about specific environment implementations and reward functions, see [Environments](#5). For details about Gazebo plugin development and aircraft modeling, see [Gazebo Integration](#4).

## System Overview

GymFC implements a distributed architecture where Python-based reinforcement learning environments communicate with Gazebo-based physics simulations through UDP protocols. The system separates concerns between the RL framework layer (Python), the simulation engine (Gazebo/C++), and aircraft models (SDF files).

The core architecture consists of four primary layers:

**Environment Layer**: Python classes that implement OpenAI Gym interfaces and manage the training loop
**Communication Layer**: UDP-based protocols using Google Protocol Buffers for message serialization  
**Simulation Layer**: Gazebo plugins that control aircraft physics and sensor data collection
**Configuration Layer**: INI files and environment variables that configure system behavior

Sources: [README.md:40-70](), [gymfc/envs/fc_env.py:107-140]()

## Core Class Architecture

```mermaid
classDiagram
    class FlightControlEnv {
        +str aircraft_sdf_filepath
        +list enabled_sensor_measurements
        +int motor_count
        +ActionProtocol ac_protocol
        +loop asyncio.EventLoop
        +__init__(aircraft_config, config_filepath)
        +step_sim(ac) np.array
        +reset() np.array
        +_step_sim(ac, world_control) np.array
        +_flatten_ob() np.array
        +load_config(aircraft_config, config_filepath)
        +_parse_model_sdf()
        +_start_sim()
    }

    class ActionProtocol {
        +StatePacket state_message
        +bool packet_received
        +float timeout
        +write(motor_values, world_control) tuple
        +datagram_received(data, addr)
        +connection_made(transport)
    }

    class ActionPacket {
        +np.array motor
        +Action_pb2.Action ac
        +__init__(motor, world_control)
        +encode() bytes
    }

    class StatePacket {
        +decode(data) State_pb2.State
    }

    FlightControlEnv --> ActionProtocol : "communicates via"
    ActionProtocol --> ActionPacket : "sends"
    ActionProtocol --> StatePacket : "receives"
    ActionPacket --> "Action_pb2.Action" : "serializes to"
    StatePacket --> "State_pb2.State" : "deserializes from"
```

The `FlightControlEnv` class serves as the primary interface between RL algorithms and the Gazebo simulation. It manages the asyncio event loop for UDP communication and handles configuration parsing from SDF files.

Sources: [gymfc/envs/fc_env.py:107-174](), [gymfc/envs/fc_env.py:23-51](), [gymfc/envs/fc_env.py:53-106]()

## Communication Protocol Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FlightControlEnv"
    participant Protocol as "ActionProtocol" 
    participant Plugin as "FlightControllerPlugin"
    participant Gazebo as "Gazebo World"

    Agent->>Env: "step_sim(action)"
    Env->>Env: "loop.run_until_complete(_step_sim())"
    Env->>Protocol: "write(motor_values, STEP)"
    Protocol->>Protocol: "ActionPacket(motor_values).encode()"
    Protocol->>Plugin: "UDP: Action_pb2.Action"
    
    Plugin->>Gazebo: "world->Step(1)"
    Gazebo->>Plugin: "sensor callbacks"
    Plugin->>Protocol: "UDP: State_pb2.State"
    Protocol->>Protocol: "StatePacket().decode(data)"
    Protocol->>Env: "state_message, exception"
    Env->>Env: "_flatten_ob()"
    Env->>Agent: "observation array"
```

The communication uses a request-response pattern over UDP where each `step_sim()` call sends motor commands and waits for sensor data. The `ActionProtocol.write()` method implements timeout and retry logic to handle dropped UDP packets.

Sources: [gymfc/envs/fc_env.py:66-85](), [gymfc/envs/fc_env.py:275-321](), [gymfc/envs/fc_env.py:237-248]()

## Configuration and Initialization System

```mermaid
flowchart TD
    Start["FlightControlEnv.__init__()"] --> LoadConfig["load_config()"]
    LoadConfig --> ConfigPriority{"Config Source Priority"}
    
    ConfigPriority -->|1| Constructor["constructor config_filepath"]
    ConfigPriority -->|2| EnvVar["GYMFC_CONFIG environment variable"]  
    ConfigPriority -->|3| Default["../gymfc.ini"]
    
    Constructor --> ParseINI["configparser.ConfigParser.read()"]
    EnvVar --> ParseINI
    Default --> ParseINI
    
    ParseINI --> SetupFile["setup_file = SetupFile"]
    ParseINI --> World["world = World"] 
    ParseINI --> Ports["gz_port, aircraft_port"]
    
    Ports --> ParseSDF["_parse_model_sdf()"]
    ParseSDF --> MotorCount["motor_count from <motorCount>"]
    ParseSDF --> Sensors["enabled_sensor_measurements from <sensors>"]
    
    Sensors --> StartSim["_start_sim()"]
    StartSim --> EnvVars["GYMFC_SITL_PORT, GYMFC_DIGITAL_TWIN_SDF"]
    StartSim --> GazeboEnv["update_env_variables(setup_file)"]
    StartSim --> Paths["GAZEBO_MODEL_PATH, GAZEBO_PLUGIN_PATH"]
    StartSim --> Launch["subprocess.Popen(['gzserver', world])"]
```

The initialization process follows a hierarchical configuration system where constructor parameters override environment variables, which override default INI settings. The SDF parsing extracts aircraft-specific parameters like motor count and enabled sensors.

Sources: [gymfc/envs/fc_env.py:176-235](), [gymfc/envs/fc_env.py:370-419](), [gymfc/envs/fc_env.py:425-497]()

## Data Flow and Observation Processing

```mermaid
flowchart LR
    SensorData["State_pb2.State"] --> FlattenOb["_flatten_ob()"]
    
    FlattenOb --> EnabledMeasurements["enabled_sensor_measurements"]
    EnabledMeasurements --> IMU["imu_angular_velocity_rpy"]
    EnabledMeasurements --> ESC["esc_motor_angular_velocity"] 
    EnabledMeasurements --> Battery["vbat_voltage"]
    
    IMU --> DescriptorCheck["field.label == LABEL_REPEATED"]
    ESC --> DescriptorCheck
    Battery --> DescriptorCheck
    
    DescriptorCheck -->|Yes| ListExtend["ob += list(value)"]
    DescriptorCheck -->|No| SingleAppend["ob += [value]"]
    
    ListExtend --> FlatArray["np.array(ob).flatten()"]
    SingleAppend --> FlatArray
    
    FlatArray --> SetAttribute["setattr(self, key, value)"]
    SetAttribute --> Return["return observation"]
```

The `_flatten_ob()` method converts protobuf messages into numpy arrays while preserving the order defined in the aircraft SDF configuration. It handles both scalar and vector sensor measurements through protobuf descriptor inspection.

Sources: [gymfc/envs/fc_env.py:250-273](), [gymfc/envs/fc_env.py:388-419]()

## Plugin Integration Points

| Component | File Path | Interface | Purpose |
|-----------|-----------|-----------|---------|
| `FlightControllerPlugin` | `envs/assets/gazebo/plugins/` | UDP Socket | Motor command processing, sensor data collection |
| `AircraftConfigPlugin` | `envs/assets/gazebo/plugins/` | SDF Configuration | Aircraft parameter parsing, sensor setup |
| Action Messages | `gymfc/msgs/Action_pb2` | Protobuf | Motor commands + world control signals |
| State Messages | `gymfc/msgs/State_pb2` | Protobuf | IMU, ESC, battery sensor data |

The plugin system bridges the Python environment with Gazebo's C++ simulation engine. Plugins are built dynamically during installation and loaded through environment variable configuration.

Sources: [setup.py:9-32](), [gymfc/envs/fc_env.py:421-423](), [gymfc/envs/fc_env.py:450-482]()

## Environment Variable Configuration

The system uses specific environment variables to coordinate between components:

- `GYMFC_SITL_PORT`: UDP port for FlightControllerPlugin communication
- `GYMFC_DIGITAL_TWIN_SDF`: Path to aircraft model SDF file
- `GAZEBO_MASTER_URI`: Gazebo server network endpoint
- `GAZEBO_MODEL_PATH`: Aircraft model discovery paths
- `GAZEBO_PLUGIN_PATH`: Plugin library discovery paths

These variables are set dynamically during `_start_sim()` to enable multiple concurrent simulation instances with different configurations.

Sources: [gymfc/envs/fc_env.py:440-482](), [gymfc/envs/fc_env.py:327-368]()

---

