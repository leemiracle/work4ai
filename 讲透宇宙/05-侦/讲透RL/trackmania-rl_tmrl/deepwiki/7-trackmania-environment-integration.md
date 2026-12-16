<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 7 TrackMania Environment Integration · fetched 2026-12-07 -->

# TrackMania Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/competition.md](readme/competition.md)
- [tmrl/__init__.py](tmrl/__init__.py)
- [tmrl/__main__.py](tmrl/__main__.py)
- [tmrl/tools/check_environment.py](tmrl/tools/check_environment.py)
- [tmrl/tuto/competition/competition_eval.py](tmrl/tuto/competition/competition_eval.py)
- [tmrl/tuto/competition/custom_actor_module.py](tmrl/tuto/competition/custom_actor_module.py)

</details>



This page provides a comprehensive overview of TMRL's integration with TrackMania 2020, covering the complete pipeline from game state extraction to action execution. This integration enables training reinforcement learning policies on real-time video game data using standard Gymnasium interfaces.

**Scope**: This page covers the architecture and data flow of the TrackMania environment integration. For detailed setup instructions, see [Windows Installation](#2.1) and [Linux Installation](#2.2). For training system details, see [Training System](#6). For environment verification, see [Environment Verification](#3.3).

## Architecture Overview

The TrackMania integration operates through multiple abstraction layers that connect the game to standard Gymnasium environments. The architecture separates concerns into distinct components: game data extraction, observation processing, real-time control, and reward computation.

```mermaid
graph TB
    subgraph "TrackMania 2020 Game"
        TM20["TrackMania.exe<br/>Game Process"]
        GameState["Game State<br/>Position, Velocity<br/>Gear, RPM"]
    end
    
    subgraph "OpenPlanet Layer"
        GrabData["TMRL_GrabData.op<br/>Socket Server<br/>Port 9000"]
        SaveGhost["TMRL_SaveGhost.op<br/>Replay Recording"]
        Socket["JSON Socket<br/>Protocol"]
    end
    
    subgraph "TMRL Client Layer"
        Client["TM2020OpenPlanetClient<br/>retrieve_data()"]
        WindowInt["WindowInterface<br/>screenshot()"]
    end
    
    subgraph "Interface Layer"
        FullInt["TM2020Interface<br/>Full Screenshots"]
        LidarInt["TM2020InterfaceLidar<br/>LIDAR Extraction"]
        ProgressInt["TM2020InterfaceLidarProgress<br/>LIDAR + Progress"]
    end
    
    subgraph "rtgym Layer"
        RTGym["rtgym.RealTimeGymInterface<br/>20Hz Control Loop"]
    end
    
    subgraph "Gymnasium Layer"
        GenericEnv["GenericGymEnv<br/>Gymnasium Wrapper"]
    end
    
    subgraph "Action Execution"
        VGamepad["vgamepad<br/>Virtual XBox Controller"]
    end
    
    subgraph "Reward System"
        RewardFile["reward.pkl<br/>Checkpoint Array"]
        DistCalc["Distance Calculation<br/>Nearest Checkpoint"]
        TermCheck["Termination Logic<br/>MAX_STRAY, FAILURE_COUNTDOWN"]
    end
    
    TM20 --> GameState
    GameState --> GrabData
    GrabData --> Socket
    Socket --> Client
    TM20 --> WindowInt
    
    Client --> FullInt
    Client --> LidarInt
    Client --> ProgressInt
    WindowInt --> FullInt
    WindowInt --> LidarInt
    WindowInt --> ProgressInt
    
    FullInt --> RTGym
    LidarInt --> RTGym
    ProgressInt --> RTGym
    
    RTGym --> GenericEnv
    
    GenericEnv --> VGamepad
    VGamepad --> TM20
    
    Client --> RewardFile
    RewardFile --> DistCalc
    DistCalc --> FullInt
    DistCalc --> LidarInt
    DistCalc --> ProgressInt
    DistCalc --> TermCheck
    
    SaveGhost -.-> TM20
```

**Diagram: TrackMania Integration Architecture**

Sources: [README.md:164-317](), [tmrl/__init__.py:38-46](), [tmrl/tools/check_environment.py:14-75]()

## Environment Flavors

TMRL provides three main environment interfaces for TrackMania 2020, each offering different observation spaces suitable for different research objectives. All three share the same action space (3 continuous values for gas, brake, steering) and operate at 20Hz.

### Environment Comparison Table

| Feature | TM2020Interface (Full) | TM2020InterfaceLidar | TM2020InterfaceLidarProgress |
|---------|------------------------|----------------------|------------------------------|
| **RTGYM_INTERFACE** | `"TM20FULL"` | `"TM20LIDAR"` | `"TM20LIDARPROGRESS"` |
| **Observation Space** | Screenshots (RGB/grayscale) + speed + gear + RPM | 19-beam LIDAR + speed | 19-beam LIDAR + speed + progress% |
| **Image Processing** | Direct resize/grayscale | Black border detection | Black border detection |
| **Track Requirements** | Any track, any camera | Plain road with black borders, front camera | Plain road with black borders, front camera |
| **Competition Legal** | Yes (official) | Yes | No (less generalizable) |
| **Network Complexity** | High (CNN required) | Low (MLP sufficient) | Low (MLP sufficient) |
| **Training Time** | Days | Hours to 1-2 days | Hours to 1-2 days |

Sources: [README.md:207-317](), [tmrl/tools/check_environment.py:14-32](), [tmrl/tools/check_environment.py:52-75]()

### Configuration Examples

Each environment is selected via the `"RTGYM_INTERFACE"` entry in `config.json`:

**Full Environment Configuration:**
```json
{
  "ENV": {
    "RTGYM_INTERFACE": "TM20FULL",
    "WINDOW_WIDTH": 256,
    "WINDOW_HEIGHT": 128,
    "IMG_HIST_LEN": 4,
    "IMG_WIDTH": 64,
    "IMG_HEIGHT": 64,
    "IMG_GRAYSCALE": true
  }
}
```

**LIDAR Environment Configuration:**
```json
{
  "ENV": {
    "RTGYM_INTERFACE": "TM20LIDAR",
    "WINDOW_WIDTH": 958,
    "WINDOW_HEIGHT": 488,
    "IMG_HIST_LEN": 4
  }
}
```

Sources: [README.md:212-243](), [README.md:253-281](), [README.md:289-317]()

## Component Interaction Flow

The following diagram illustrates how observations flow from the game through processing layers to the policy, and how actions flow back to the game.

```mermaid
sequenceDiagram
    participant TM as TrackMania.exe
    participant OP as OpenPlanet Plugin
    participant Client as TM2020OpenPlanetClient
    participant Window as WindowInterface
    participant Interface as TM2020Interface*
    participant RTGym as rtgym
    participant Env as GenericGymEnv
    participant Policy as ActorModule
    participant VG as vgamepad
    
    Note over TM,VG: Observation Collection Phase
    TM->>OP: Game state update
    OP->>Client: JSON via socket (port 9000)
    Client->>Interface: position, velocity, gear, rpm
    TM->>Window: Render frame
    Window->>Interface: screenshot (numpy array)
    Interface->>Interface: Process observation<br/>(LIDAR/resize/grayscale)
    Interface->>RTGym: observation dict
    RTGym->>Env: formatted observation
    
    Note over TM,VG: Policy Inference Phase
    Env->>Policy: step(obs)
    Policy->>Policy: Neural network forward pass
    Policy->>Env: action [gas, brake, steer]
    
    Note over TM,VG: Action Execution Phase
    Env->>RTGym: action
    RTGym->>Interface: action
    Interface->>VG: set controller state
    VG->>TM: Virtual XBox input
    
    Note over TM,VG: Reward Computation Phase
    Interface->>Interface: Load reward.pkl checkpoints
    Interface->>Interface: Find nearest forward checkpoint
    Interface->>Interface: Calculate distance reward
    Interface->>RTGym: reward, done, truncated
    RTGym->>Env: reward, done, truncated, info
```

**Diagram: Observation and Action Flow Sequence**

Sources: [tmrl/tools/check_environment.py:14-75](), [tmrl/__main__.py:21-43]()

## Observation Space Structure

Each environment interface produces observations with a consistent structure tailored to its mode. The observation space is a tuple of components that are batched together for neural network processing.

### Full Environment Observations

```mermaid
graph LR
    subgraph "Full Observation Tuple"
        Speed["obs[0]<br/>Speed (float)"]
        Gear["obs[1]<br/>Gear (float)"]
        RPM["obs[2]<br/>RPM (float)"]
        Images["obs[3]<br/>Image History<br/>(4, H, W) or (4, H, W, 3)"]
        Act1["obs[4]<br/>Previous Action 1<br/>(3,)"]
        Act2["obs[5]<br/>Previous Action 2<br/>(3,)"]
    end
    
    Images --> Preprocessing["Preprocessing:<br/>- Resize to IMG_WIDTH x IMG_HEIGHT<br/>- Grayscale conversion (optional)<br/>- Normalization to [0, 1]"]
```

**Diagram: Full Environment Observation Structure**

### LIDAR Environment Observations

```mermaid
graph LR
    subgraph "LIDAR Observation Tuple"
        Speed["obs[0]<br/>Speed (float)<br/>(1,)"]
        Lidars["obs[1]<br/>LIDAR History<br/>(4, 19)"]
        Act1["obs[2]<br/>Previous Action 1<br/>(3,)"]
        Act2["obs[3]<br/>Previous Action 2<br/>(3,)"]
    end
    
    Lidars --> LidarProc["LIDAR Processing:<br/>- 19 beams from -0.95π to +0.95π<br/>- Black pixel detection<br/>- Distance normalization"]
```

**Diagram: LIDAR Environment Observation Structure**

### LIDAR+Progress Environment Observations

```mermaid
graph LR
    subgraph "LIDAR+Progress Observation Tuple"
        Speed["obs[0]<br/>Speed (float)<br/>(1,)"]
        Progress["obs[1]<br/>Track Progress %<br/>(1,)"]
        Lidars["obs[2]<br/>LIDAR History<br/>(4, 19)"]
        Act1["obs[3]<br/>Previous Action 1<br/>(3,)"]
        Act2["obs[4]<br/>Previous Action 2<br/>(3,)"]
    end
    
    Progress --> ProgCalc["Progress Calculation:<br/>- Based on reward checkpoint index<br/>- Percentage of track completion"]
```

**Diagram: LIDAR+Progress Environment Observation Structure**

Sources: [README.md:172-186](), [tmrl/tools/check_environment.py:52-75]()

## Action Space

All TrackMania environments use the same continuous action space, enabling analog control through a virtual gamepad.

```mermaid
graph TB
    subgraph "Action Space"
        ActionArray["action: np.array([gas, brake, steer])"]
        Gas["gas: float in [-1.0, 1.0]<br/>Forward: +1.0<br/>Backward: -1.0"]
        Brake["brake: float in [-1.0, 1.0]<br/>Brake applied: +1.0"]
        Steer["steer: float in [-1.0, 1.0]<br/>Left: -1.0, Right: +1.0"]
    end
    
    ActionArray --> Gas
    ActionArray --> Brake
    ActionArray --> Steer
    
    Gas --> VGamepadExec["vgamepad Controller<br/>Virtual XBox360 Gamepad"]
    Brake --> VGamepadExec
    Steer --> VGamepadExec
    
    VGamepadExec --> TM["TrackMania Input<br/>Analog Control"]
```

**Diagram: Action Space and Execution**

The action buffer (2 previous actions) is included in observations to provide temporal context for the policy, which is critical for real-time control where actions have delayed effects.

Sources: [README.md:174-186](), [README.md:429-435]()

## Real-Time Control Loop

The integration uses `rtgym` (Real-Time Gym) to manage the 20Hz control loop with elastic timesteps that accommodate computational delays while maintaining real-time constraints.

```mermaid
graph TB
    subgraph "rtgym Configuration"
        TimeStep["time_step_duration: 0.05<br/>(20Hz control frequency)"]
        StartObs["start_obs_capture: 0.04<br/>(observation capture timing)"]
        Timeout["time_step_timeout_factor: 1.0<br/>(maximum elasticity)"]
        ActBuf["act_buf_len: 2<br/>(action history length)"]
        MaxLen["ep_max_length: 1000<br/>(max steps per episode)"]
    end
    
    TimeStep --> Scheduler["rtgym Scheduler"]
    StartObs --> Scheduler
    Timeout --> Scheduler
    ActBuf --> ObsBuilder["Observation Builder"]
    MaxLen --> EpisodeManager["Episode Manager"]
    
    Scheduler --> Interface["TM2020Interface*<br/>implements RealTimeGymInterface"]
    ObsBuilder --> Interface
    EpisodeManager --> Interface
    
    Interface --> GenericGym["GenericGymEnv<br/>wraps rtgym"]
```

**Diagram: rtgym Control Loop Configuration**

The `time_step_duration` of 0.05 seconds ensures the policy runs at 20Hz. The `start_obs_capture` parameter (0.04s) defines when within the timestep the observation is captured, allowing time for rendering. The `time_step_timeout_factor` allows timesteps to elastically stretch if computation takes longer than expected, preventing the environment from falling behind real-time.

Sources: [README.md:223-231](), [README.md:261-269](), [README.md:297-305]()

## Reward System Architecture

The reward system uses a demonstration-based approach where a single human demonstration is recorded and converted into a dense array of 3D checkpoints spaced 0.1 meters apart.

```mermaid
graph TB
    subgraph "Reward Recording"
        RecordCmd["python -m tmrl --record-reward"]
        HumanDemo["Human drives track<br/>(any performance level)"]
        Trajectory["3D trajectory points<br/>sampled at 20Hz"]
        Interpolate["Interpolate to 0.1m spacing"]
        RewardPKL["reward.pkl<br/>Checkpoint array saved"]
    end
    
    subgraph "Reward Computation at Runtime"
        CarPos["Current car position<br/>from OpenPlanet"]
        LastCheckpoint["Last checkpoint index<br/>from previous step"]
        SearchWindow["Search window:<br/>CHECK_FORWARD: 500<br/>CHECK_BACKWARD: 10"]
        FindNearest["Find nearest checkpoint<br/>within window"]
        CountPassed["Count checkpoints passed<br/>since last step"]
        RewardValue["reward = checkpoints_passed"]
    end
    
    subgraph "Termination Conditions"
        Stray["Distance > MAX_STRAY (100.0)<br/>Car too far from track"]
        NoProgress["No checkpoint for<br/>FAILURE_COUNTDOWN (10) steps<br/>after MIN_STEPS (70)"]
        EndTrack["Reached final checkpoint<br/>END_OF_TRACK reward (100.0)"]
    end
    
    RecordCmd --> HumanDemo
    HumanDemo --> Trajectory
    Trajectory --> Interpolate
    Interpolate --> RewardPKL
    
    RewardPKL --> FindNearest
    CarPos --> FindNearest
    LastCheckpoint --> SearchWindow
    SearchWindow --> FindNearest
    FindNearest --> CountPassed
    CountPassed --> RewardValue
    
    CarPos --> Stray
    CountPassed --> NoProgress
    FindNearest --> EndTrack
    
    Stray --> Done["done = True"]
    NoProgress --> Done
    EndTrack --> Done
```

**Diagram: Reward System Architecture**

The reward at each timestep equals the number of checkpoints passed since the previous timestep, effectively measuring progress along the demonstration trajectory. This encourages the agent to complete the track quickly while following a valid path. The `CHECK_FORWARD` parameter (500) limits how much the agent can "cut" ahead, while `CHECK_BACKWARD` (10) prevents excessive backtracking.

Sources: [README.md:405-428](), [README.md:233-240](), [README.md:270-278](), [README.md:306-314]()

## Integration with TMRL Training Pipeline

The environment integration connects to the broader TMRL training pipeline through the `get_environment()` function and configuration system.

```mermaid
graph TB
    subgraph "Configuration System"
        ConfigJSON["config.json<br/>ENV section"]
        ConfigConst["config_constants.py<br/>Load ENV parameters"]
        ConfigObj["config_objects.py<br/>ENV_CLS partial"]
    end
    
    subgraph "Environment Factory"
        GetEnv["get_environment()<br/>in tmrl/__init__.py"]
        EnvCLS["ENV_CLS = partial(GenericGymEnv,<br/>id=RTGYM_VERSION,<br/>gym_kwargs=CONFIG_DICT)"]
    end
    
    subgraph "Usage Contexts"
        Worker["RolloutWorker<br/>Sample collection"]
        Test["--test mode<br/>Policy evaluation"]
        CheckEnv["--check-environment<br/>Validation"]
        Custom["Custom scripts<br/>Direct Gymnasium usage"]
    end
    
    ConfigJSON --> ConfigConst
    ConfigConst --> ConfigObj
    ConfigObj --> EnvCLS
    EnvCLS --> GetEnv
    
    GetEnv --> Worker
    GetEnv --> Test
    GetEnv --> CheckEnv
    GetEnv --> Custom
    
    Worker --> Interface["TM2020Interface*<br/>instantiated at runtime"]
    Test --> Interface
    CheckEnv --> Interface
    Custom --> Interface
```

**Diagram: Environment Integration Points**

The environment can be instantiated in multiple ways:

1. **Via RolloutWorker** (standard training): [tmrl/__main__.py:21-43]()
2. **Via get_environment()** (simple usage): [tmrl/__init__.py:38-46]()
3. **Via custom scripts** (competition/research): [tmrl/tuto/competition/custom_actor_module.py:168-169]()

Sources: [tmrl/__init__.py:38-46](), [tmrl/__main__.py:21-43](), [tmrl/tools/check_environment.py:14-75]()

## Environment Validation Tools

TMRL provides utilities to verify correct environment setup before training.

```mermaid
graph TB
    subgraph "Validation Commands"
        CheckCmd["python -m tmrl<br/>--check-environment"]
        Pragma["PRAGMA_LIDAR flag<br/>in config.json"]
    end
    
    subgraph "LIDAR Validation"
        CheckLidar["check_env_tm20lidar()"]
        CreateEnv["Create LIDAR environment"]
        RunSteps["Run continuous steps"]
        VisLidar["Visualize LIDAR beams<br/>on screenshot"]
        LogInfo["Log reward, done, truncated"]
    end
    
    subgraph "Full Validation"
        CheckFull["check_env_tm20full()"]
        CreateFullEnv["Create Full environment"]
        RunFullSteps["Run continuous steps"]
        ShowImgs["Display stacked images<br/>with cv2.imshow()"]
        LogFullInfo["Log observation details"]
    end
    
    CheckCmd --> Pragma
    Pragma -->|LIDAR| CheckLidar
    Pragma -->|Full| CheckFull
    
    CheckLidar --> CreateEnv
    CreateEnv --> RunSteps
    RunSteps --> VisLidar
    RunSteps --> LogInfo
    
    CheckFull --> CreateFullEnv
    CreateFullEnv --> RunFullSteps
    RunFullSteps --> ShowImgs
    RunFullSteps --> LogFullInfo
```

**Diagram: Environment Validation Flow**

The validation tools verify:
- OpenPlanet socket connection is working
- Window capture produces valid screenshots
- LIDAR computation detects black borders correctly
- Observations have correct shape and range
- Reward function loads and computes properly
- Episode termination conditions trigger appropriately

Sources: [tmrl/tools/check_environment.py:14-75](), [tmrl/__main__.py:61-65]()

## Key Classes and Files

The following table maps high-level concepts to concrete code entities:

| Concept | Primary Classes/Functions | File Path |
|---------|---------------------------|-----------|
| Full Environment | `TM2020Interface` | `tmrl/custom/tm/tm_gym_interfaces.py` |
| LIDAR Environment | `TM2020InterfaceLidar` | `tmrl/custom/tm/tm_gym_interfaces.py` |
| LIDAR+Progress | `TM2020InterfaceLidarProgress` | `tmrl/custom/tm/tm_gym_interfaces.py` |
| OpenPlanet Client | `TM2020OpenPlanetClient` | `tmrl/custom/tm/tm_client.py` |
| Window Capture | `WindowInterface` | `tmrl/custom/tm/utils/window.py` |
| LIDAR Computation | `Lidar` | `tmrl/custom/tm/utils/tools.py` |
| Gymnasium Wrapper | `GenericGymEnv` | `tmrl/envs.py` |
| Virtual Gamepad | `vgamepad.VX360Gamepad` | External library |
| Reward Recording | `record_reward_dist()` | `tmrl/tools/record.py` |
| Environment Factory | `get_environment()` | `tmrl/__init__.py` |
| Validation Tools | `check_env_tm20lidar()`, `check_env_tm20full()` | `tmrl/tools/check_environment.py` |

Sources: [README.md:164-317](), [tmrl/__init__.py:38-46](), [tmrl/tools/check_environment.py:1-76]()

## Usage Example

The following code demonstrates basic environment usage for custom applications:

```python
from tmrl import get_environment
import numpy as np

# Get environment (configured via config.json)
env = get_environment()

# Reset environment
obs, info = env.reset()

# Run episode
for _ in range(200):  # rtgym ensures 20Hz
    # Compute action (example: simple LIDAR policy)
    if isinstance(obs, tuple) and len(obs) == 4:
        # LIDAR environment
        action = np.array([1.0, 0.0, 0.0])  # full throttle
    else:
        # Full environment  
        action = np.array([1.0, 0.0, 0.0])  # full throttle
    
    # Step environment
    obs, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        break

# Pause environment when done
env.unwrapped.wait()
```

Sources: [README.md:164-201]()

## Sub-Pages

For detailed information on specific aspects of the TrackMania integration:

- **[OpenPlanet Setup and Plugins](#7.1)**: Installation and configuration of TMRL_GrabData.op and TMRL_SaveGhost.op plugins, socket communication protocol
- **[Environment Interfaces](#7.2)**: Detailed API documentation for TM2020Interface, TM2020InterfaceLidar, and TM2020InterfaceLidarProgress
- **[Observation Processing](#7.3)**: Image capture, resizing, grayscale conversion, LIDAR computation algorithms, action buffer management
- **[Reward Functions](#7.4)**: Demonstration recording, checkpoint generation, distance calculation algorithms, termination logic
- **[Real-Time Control with rtgym](#7.5)**: rtgym configuration parameters, elastic timestep handling, 20Hz control loop implementation
- **[GenericGymEnv Wrapper](#7.6)**: Gymnasium wrapper implementation, observation scaling, type conversion, episode management

---

