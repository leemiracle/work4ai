<!-- source: DeepWiki mcp.deepwiki.com · repo GokulNC/Setting-Up-CARLA-Reinforcement-Learning · page 6 CARLA Integration · fetched 2026-12-07 -->

# CARLA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/carla_environment_wrapper.py](Environment/carla_environment_wrapper.py)
- [logs/CarlaLogs.txt](logs/CarlaLogs.txt)

</details>



This page documents how the system interfaces with the CARLA autonomous driving simulator, covering server process management, client-server communication, sensor configuration, and episode lifecycle. The integration is primarily handled by the `CarlaEnvironmentWrapper` class which manages CARLA server processes and provides a bridge between the simulator and reinforcement learning algorithms.

For information about the core environment interface and action/observation spaces, see [Core Environment System](#3). For configuration settings and utilities supporting CARLA integration, see [Configuration and Utilities](#5).

## Server Process Management

The system manages CARLA server processes through a sophisticated lifecycle that handles spawning, connecting, and terminating server instances. Each environment instance requires its own CARLA server running on a unique port.

### Server Spawning Process

```mermaid
flowchart TD
    Start["`CarlaEnvironmentWrapper.__init__()`"] --> GetPort["`get_open_port()`"]
    GetPort --> SetupCall["`setup_client_and_server()`"]
    SetupCall --> OpenServer["`_open_server()`"]
    OpenServer --> BuildCmd["Build CarlaUE4.sh command"]
    BuildCmd --> SetEnv["Set environment variables"]
    SetEnv --> Subprocess["subprocess.Popen()"]
    Subprocess --> ServerRunning["CARLA Server Process"]
    ServerRunning --> CreateClient["`CarlaClient(host, port)`"]
    CreateClient --> Connect["`game.connect()`"]
    Connect --> LoadSettings["`game.load_settings()`"]
    LoadSettings --> Ready["Server Ready"]
    
    Ready --> CheckConnection{"Connection Lost?"}
    CheckConnection -->|Yes| Reconnect["`close_client_and_server()`"]
    Reconnect --> SetupCall
    CheckConnection -->|No| Continue["Continue Operation"]
```

The server management system uses several key components:

- **Port Management**: The `get_open_port()` function allocates unique ports for each server instance to prevent conflicts
- **Process Spawning**: Server processes are spawned using `subprocess.Popen()` with specific command-line arguments
- **Environment Variables**: Supports offscreen rendering through `SDL_VIDEODRIVER=offscreen` for headless operation

**Sources**: [Environment/carla_environment_wrapper.py:206-223](), [Environment/carla_environment_wrapper.py:179-195](), [Environment/carla_environment_wrapper.py:52]()

### Server Termination and Cleanup

The system implements a multi-stage termination process to ensure clean shutdown of CARLA server processes:

| Termination Stage | Method | Signal | Retry Count |
|------------------|--------|--------|-------------|
| Graceful | `server.terminate()` | SIGTERM | 5 attempts |
| Forced | `server.kill()` | SIGKILL | 5 attempts |
| OS Level | `os.kill(pid, SIGTERM)` | SIGTERM | 5 attempts |
| Final | `os.kill(pid, SIGKILL)` | SIGKILL | Final attempt |

```mermaid
flowchart TD
    CloseRequest["Close Server Request"] --> KillCheck{"kill_when_connection_lost?"}
    KillCheck -->|True| ForceKill["`os.killpg(os.getpgid(pid), SIGKILL)`"]
    KillCheck -->|False| GracefulTerm["`server.terminate()`"]
    
    GracefulTerm --> Wait1["Wait 10 seconds"]
    Wait1 --> Check1{"Process alive?"}
    Check1 -->|No| Success["Cleanup Complete"]
    Check1 -->|Yes| Attempt2["`server.kill()`"]
    
    Attempt2 --> Wait2["Wait 10 seconds"] 
    Wait2 --> Check2{"Process alive?"}
    Check2 -->|No| Success
    Check2 -->|Yes| Attempt3["`os.kill(pid, SIGTERM)`"]
    
    Attempt3 --> Wait3["Wait 10 seconds"]
    Wait3 --> Check3{"Process alive?"}
    Check3 -->|No| Success
    Check3 -->|Yes| FinalKill["`os.kill(pid, SIGKILL)`"]
    
    FinalKill --> Success
    ForceKill --> Success
```

**Sources**: [Environment/carla_environment_wrapper.py:225-242](), [Environment/carla_environment_wrapper.py:197-204]()

## Client-Server Communication

The system establishes and maintains TCP connections between the Python client and CARLA server processes. Communication handling includes connection retry logic and error recovery mechanisms.

### Connection Establishment

The `CarlaClient` class manages the TCP connection to the server. Connection parameters are configured during initialization:

- **Host**: Defaults to `'localhost'` for local server instances
- **Port**: Dynamically allocated unique port for each server
- **Timeout**: Set to 99999999 seconds to handle long server startup times
- **Connection Attempts**: Up to 100 retry attempts during initial connection

```mermaid
sequenceDiagram
    participant ENV as CarlaEnvironmentWrapper
    participant CLIENT as CarlaClient
    participant SERVER as CARLA Server Process
    participant TCP as TCP Socket
    
    ENV->>SERVER: subprocess.Popen(CarlaUE4.sh)
    Note over SERVER: Server startup (~30 seconds)
    ENV->>CLIENT: CarlaClient(host, port, timeout=99999999)
    CLIENT->>TCP: Create TCP socket
    
    loop Connection Attempts (up to 100)
        CLIENT->>TCP: connect(host, port)
        TCP-->>SERVER: TCP SYN
        alt Server Ready
            SERVER-->>TCP: TCP SYN-ACK
            TCP-->>CLIENT: Connection established
        else Server Not Ready
            TCP-->>CLIENT: Connection refused
            Note over CLIENT: Retry after delay
        end
    end
    
    ENV->>CLIENT: game.load_settings(settings)
    CLIENT->>SERVER: Send CarlaSettings
    SERVER-->>CLIENT: Scene information
    ENV->>CLIENT: game.start_episode(position_index)
    CLIENT->>SERVER: Episode start request
    SERVER-->>CLIENT: Episode ready confirmation
```

**Sources**: [Environment/carla_environment_wrapper.py:186-188](), [Environment/carla_environment_wrapper.py:53](), [Environment/carla_environment_wrapper.py:58]()

### Error Recovery and Reconnection

The system implements automatic reconnection logic when TCP connections are lost during operation:

```python
# Connection loss detection in _update_state()
try:
    measurements, sensor_data = self.game.read_data()
except:
    if self.kill_when_connection_lost: 
        raise
    print("Connection to server lost while reading state. Reconnecting...")
    self.close_client_and_server()
    self.setup_client_and_server(reconnect_client_only=False)
    self.done = True
```

**Sources**: [Environment/carla_environment_wrapper.py:258-267](), [Environment/carla_environment_wrapper.py:361-370](), [Environment/carla_environment_wrapper.py:49]()

## Sensor Configuration and Data Pipeline

The system configures multiple camera sensors to capture different types of visual data from the CARLA simulation. Sensor configuration is managed through the `CarlaSettings` object and individual `Camera` instances.

### Camera Sensor Types

The system supports three primary sensor types, each with specific post-processing configurations:

| Sensor Type | Camera Name | Post-Processing | Purpose |
|-------------|-------------|----------------|---------|
| RGB Camera | `CameraRGB` | `SceneFinal` | Standard visual input |
| Depth Camera | `CameraDepth` | `Depth` | Distance information |
| Segmentation Camera | `CameraSegment` | `SemanticSegmentation` | Semantic labels |

### Sensor Setup Process

```mermaid
flowchart TD
    InitSensors["Initialize Sensor Configuration"] --> CheckRGB{"rgb_camera enabled?"}
    CheckRGB -->|Yes| CreateRGB["`create_camera('CameraRGB', 'SceneFinal')`"]
    CheckRGB -->|No| CheckDepth{"depth_camera enabled?"}
    CreateRGB --> AddRGB["`settings.add_sensor(camera)`"]
    AddRGB --> CheckDepth
    
    CheckDepth -->|Yes| CreateDepth["`create_camera('CameraDepth', 'Depth')`"]
    CheckDepth -->|No| CheckSeg{"segment_camera enabled?"}
    CreateDepth --> AddDepth["`settings.add_sensor(camera)`"]
    AddDepth --> CheckSeg
    
    CheckSeg -->|Yes| CreateSeg["`create_camera('CameraSegment', 'SemanticSegmentation')`"]
    CheckSeg -->|No| Complete["Sensor Configuration Complete"]
    CreateSeg --> AddSeg["`settings.add_sensor(camera)`"]
    AddSeg --> Complete
```

Camera settings are standardized across all sensor types:

```python
self.camera_settings = dict(
    ImageSizeX=carla_config.server_width,    # 1152px default
    ImageSizeY=carla_config.server_height,   # 360px default  
    FOV=90.0,                                # Field of view
    PositionX=2.0,                           # Forward offset
    PositionY=0.0,                           # Lateral offset
    PositionZ=1.40,                          # Vertical offset
    RotationPitch=0.0,                       # Camera pitch
    RotationRoll=0.0,                        # Camera roll
    RotationYaw=0.0                          # Camera yaw
)
```

**Sources**: [Environment/carla_environment_wrapper.py:106-109](), [Environment/carla_environment_wrapper.py:169-176](), [Environment/carla_environment_wrapper.py:61-71]()

### Data Processing Pipeline

Sensor data flows through a processing pipeline that formats and organizes the information for consumption by RL algorithms:

```mermaid
flowchart LR
    subgraph "CARLA Server"
        RGBSensor["RGB Camera Sensor"] --> RGBData["RGB Image Data"]
        DepthSensor["Depth Camera Sensor"] --> DepthData["Depth Map Data"]
        SegSensor["Segmentation Camera Sensor"] --> SegData["Segmentation Data"]
    end
    
    subgraph "Client Processing"
        RGBData --> RGBObs["`observation['rgb_image']`"]
        DepthData --> DepthObs["`observation['depth_map']`"]
        SegData --> SegObs["`observation['segmented_image']`"]
        SegData --> ColorSeg["`convert_segmented_to_rgb()`"]
        ColorSeg --> ColorObs["`observation['colored_segmented_image']`"]
    end
    
    subgraph "Optional Processing"
        SegObs --> Coalesce["`coalesce_depth_and_segmentation()`"]
        DepthObs --> Coalesce
        Coalesce --> CoalObs["`observation['coalesced_data']`"]
    end
    
    RGBObs --> ObsDict["Final Observation Dictionary"]
    DepthObs --> ObsDict
    SegObs --> ObsDict
    ColorObs --> ObsDict
    CoalObs --> ObsDict
```

**Sources**: [Environment/carla_environment_wrapper.py:317-329](), [Environment/carla_environment_wrapper.py:324-326](), [Environment/carla_environment_wrapper.py:328-329]()

## Episode Management

The system manages CARLA simulation episodes through a structured lifecycle that handles initialization, execution, and cleanup of individual training episodes.

### Episode Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotSetup: Environment Created
    NotSetup --> Connecting: setup_client_and_server()
    Connecting --> ServerReady: Server Connected
    ServerReady --> LoadingScene: game.load_settings()
    LoadingScene --> SceneLoaded: Settings Applied
    SceneLoaded --> StartingEpisode: game.start_episode()
    StartingEpisode --> Speedup: Episode Started
    Speedup --> Ready: Initial speedup steps
    Ready --> Running: is_game_ready_for_input = True
    Running --> Running: step() calls
    Running --> EpisodeEnd: Collision or timeout
    EpisodeEnd --> Restarting: _restart_environment_episode()
    Restarting --> StartingEpisode: New episode
    Running --> Terminated: Environment closed
    Terminated --> [*]: close_client_and_server()
```

### Episode Initialization Process

Episode initialization involves several coordinated steps between the client and server:

1. **Scene Loading**: The server loads the specified map (default: Town02)
2. **Settings Application**: Camera sensors and simulation parameters are configured  
3. **Start Position Selection**: Available vehicle spawn positions are cycled through
4. **Vehicle Spawning**: Player vehicle and NPC entities are placed in the world
5. **Speedup Phase**: Initial acceleration to establish proper vehicle dynamics

```python
def _restart_environment_episode(self, force_environment_reset=True):
    # Position cycling for variety
    self.iterator_start_positions += 1
    if self.iterator_start_positions >= self.num_pos:
        self.iterator_start_positions = 0
    
    # Start episode at selected position
    self.game.start_episode(self.iterator_start_positions)
    
    # Initial speedup for proper dynamics
    for i in range(self.num_speedup_steps):  # Default: 30 steps
        observation, reward, done, _ = self.step([1.0, 0])  # Full throttle, no steer
```

**Sources**: [Environment/carla_environment_wrapper.py:381-414](), [Environment/carla_environment_wrapper.py:392-394](), [Environment/carla_environment_wrapper.py:409-410]()

### State Update and Episode Termination

The system continuously monitors simulation state and determines episode termination conditions:

```mermaid
flowchart TD
    ReadData["`game.read_data()`"] --> ProcessMeasurements["Process Player Measurements"]
    ProcessMeasurements --> CheckCollision{"Collision Detected?"}
    CheckCollision -->|Yes| SetDone["self.done = True"]
    CheckCollision -->|No| CheckTimeout{"Episode Timeout?"}
    CheckTimeout -->|Yes| SetDone
    CheckTimeout -->|No| CheckEarly{"Early Termination?"}
    CheckEarly -->|Yes| SetDone  
    CheckEarly -->|No| UpdateReward["Calculate Reward"]
    
    UpdateReward --> UpdateObs["Update Observations"]
    UpdateObs --> Continue["Continue Episode"]
    SetDone --> EpisodeComplete["Episode Complete"]
    
    subgraph "Collision Detection"
        VehicleCollision["`collision_vehicles != 0`"]
        PedestrianCollision["`collision_pedestrians != 0`"] 
        OtherCollision["`collision_other != 0`"]
        StuckDetection["Vehicle stuck detection"]
    end
```

Episode termination is triggered by:
- Vehicle collisions with other vehicles, pedestrians, or static objects
- Episode timeout (default: 1,000,000 time units)
- Early termination conditions (if enabled)
- Vehicle stuck detection (no movement for 15+ steps)

**Sources**: [Environment/carla_environment_wrapper.py:255-339](), [Environment/carla_environment_wrapper.py:273-275](), [Environment/carla_environment_wrapper.py:282-287](), [Environment/carla_environment_wrapper.py:335-338]()

---

