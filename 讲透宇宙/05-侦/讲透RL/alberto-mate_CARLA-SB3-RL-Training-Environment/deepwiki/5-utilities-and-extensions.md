<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 5 Utilities and Extensions · fetched 2026-12-07 -->

# Utilities and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/wrappers.py](carla_env/wrappers.py)
- [utils.py](utils.py)

</details>



This document covers the utility functions, wrapper classes, callback systems, and extensions that support the core CARLA-SB3 reinforcement learning training environment. These components provide additional functionality for environment modification, training monitoring, data recording, and simplified CARLA API interaction.

For information about the core training pipeline, see [Core Training System](#2). For details about the CARLA environment interface, see [CARLA Environment](#3).

## System Architecture Overview

The utilities and extensions system provides three main categories of functionality: Gym environment wrappers that modify behavior, training callbacks for monitoring and data collection, and CARLA-specific wrappers that simplify the CARLA API.

**Environment Wrapper Architecture**

```mermaid
graph TB
    subgraph "Base Environment"
        CarlaRouteEnv["CarlaRouteEnv<br/>Core Gym Interface"]
    end
    
    subgraph "Gym Wrappers"
        FrameSkip["FrameSkip<br/>Action Repetition"]
        HistoryWrapper["HistoryWrapperObsDict<br/>Temporal Context"]
    end
    
    subgraph "Wrapper Configuration"
        ParseWrapper["parse_wrapper_class<br/>String-based Configuration"]
        WrapperParams["Wrapper Parameters<br/>horizon, skip, obs_key"]
    end
    
    CarlaRouteEnv --> FrameSkip
    FrameSkip --> HistoryWrapper
    ParseWrapper --> FrameSkip
    ParseWrapper --> HistoryWrapper
    WrapperParams --> ParseWrapper
    
    subgraph "RL Algorithm"
        SB3Agent["Stable Baselines3<br/>PPO/SAC/DDPG"]
    end
    
    HistoryWrapper --> SB3Agent
```

Sources: [utils.py:153-269]()

**Training Callback System**

```mermaid
graph LR
    subgraph "SB3 Training Loop"
        TrainingStep["model.learn()<br/>Training Step"]
    end
    
    subgraph "Callback System"
        HParamCallback["HParamCallback<br/>Hyperparameter Logging"]
        TensorboardCallback["TensorboardCallback<br/>Custom Metrics"]
        VideoRecorderCallback["VideoRecorderCallback<br/>Video Recording"]
    end
    
    subgraph "Output Systems"
        TensorBoard["TensorBoard<br/>Metrics Dashboard"]
        VideoFile["Video Files<br/>Training Episodes"]
        HParamLogs["HParam Logs<br/>Configuration Tracking"]
    end
    
    TrainingStep --> HParamCallback
    TrainingStep --> TensorboardCallback
    TrainingStep --> VideoRecorderCallback
    
    HParamCallback --> HParamLogs
    TensorboardCallback --> TensorBoard
    VideoRecorderCallback --> VideoFile
```

Sources: [utils.py:43-122]()

## Gym Environment Wrappers

### HistoryWrapperObsDict

The `HistoryWrapperObsDict` class provides temporal context by maintaining a rolling history of observations and actions. This wrapper is essential for tasks requiring memory of previous states.

| Parameter | Type | Description |
|-----------|------|-------------|
| `horizon` | int | Number of timesteps to keep in history (default: 2) |
| `obs_key` | str | Dictionary key for observations to track (default: 'vae_latent') |

The wrapper concatenates observation and action histories along the last axis, creating a temporally-aware observation space. During reset, the history is flushed to zeros, and during each step, the histories are rolled and updated with new data.

**History Wrapper Data Flow**

```mermaid
graph TD
    subgraph "Observation Processing"
        CurrentObs["Current Observation<br/>obs_dict[obs_key]"]
        ObsHistory["obs_history<br/>Rolling Buffer"]
        ActionHistory["action_history<br/>Rolling Buffer"]
    end
    
    subgraph "History Management"
        Roll["np.roll()<br/>Shift History"]
        Update["Update Latest<br/>obs_history[..., -size:]"]
        Concatenate["np.concatenate()<br/>obs + action history"]
    end
    
    CurrentObs --> Roll
    Roll --> Update
    Update --> ObsHistory
    ActionHistory --> Concatenate
    ObsHistory --> Concatenate
    
    subgraph "Output"
        ModifiedObs["Modified obs_dict<br/>With History Context"]
    end
    
    Concatenate --> ModifiedObs
```

Sources: [utils.py:153-219]()

### FrameSkip Wrapper

The `FrameSkip` wrapper implements action repetition by executing the same action for multiple simulation steps. This reduces the effective temporal resolution while accumulating rewards.

The wrapper executes the provided action for `skip` number of steps, summing the rewards and terminating early if a done condition is encountered. This is particularly useful for reducing computational overhead in environments where high-frequency control is unnecessary.

Sources: [utils.py:221-252]()

### Wrapper Configuration System

The `parse_wrapper_class` function enables string-based wrapper configuration, parsing wrapper class names and parameters from formatted strings. The expected format is `"WrapperClass_param1_param2_..."` where parameters are automatically converted to integers if numeric.

Sources: [utils.py:254-269]()

## Training Callbacks

### TensorboardCallback

The `TensorboardCallback` logs custom metrics to TensorBoard when episodes complete. It extracts episode-specific information from the environment's info dictionary and records metrics including total reward, routes completed, distance traveled, center line deviation, and average speed.

| Metric | Description |
|--------|-------------|
| `custom/total_reward` | Cumulative episode reward |
| `custom/routes_completed` | Number of completed routes |
| `custom/total_distance` | Total distance traveled |
| `custom/avg_center_dev` | Average deviation from center line |
| `custom/avg_speed` | Average speed during episode |
| `custom/mean_reward` | Mean reward per step |

Sources: [utils.py:79-98]()

### HParamCallback

The `HParamCallback` logs hyperparameters and associated metrics to TensorBoard's HPARAMS tab, enabling hyperparameter comparison across runs. It processes the configuration dictionary at training start, converting values to appropriate types and defining metric relationships.

Sources: [utils.py:43-77]()

### VideoRecorderCallback

The `VideoRecorderCallback` records training episodes as video files using the `VideoRecorder` utility. It captures frames from the environment's display surface, applying frame skipping to reduce file size while maintaining visual continuity.

**Video Recording Pipeline**

```mermaid
graph LR
    subgraph "Frame Capture"
        Display["env.display<br/>Pygame Surface"]
        Extract["pygame.surfarray.array3d<br/>Frame Extraction"]
        Transform["transpose([1, 0, 2])<br/>Array Transformation"]
    end
    
    subgraph "Video Processing"
        VideoRecorder["VideoRecorder<br/>cv2.VideoWriter"]
        ColorConvert["cv2.cvtColor<br/>RGB2BGR Conversion"]
        WriteFrame["video_writer.write<br/>Frame Addition"]
    end
    
    subgraph "Configuration"
        FrameSkip["skip_frame<br/>Reduce File Size"]
        VideoLength["video_length<br/>Maximum Duration"]
    end
    
    Display --> Extract
    Extract --> Transform
    Transform --> ColorConvert
    ColorConvert --> VideoRecorder
    VideoRecorder --> WriteFrame
    
    FrameSkip --> VideoRecorder
    VideoLength --> VideoRecorder
```

Sources: [utils.py:99-122](), [utils.py:28-41]()

## CARLA Wrapper System

### CarlaActorBase

The `CarlaActorBase` class provides a foundation for all CARLA actor wrappers, managing actor lifecycle and providing unified destruction and access patterns. It maintains references to the world and underlying CARLA actor while providing cleanup mechanisms.

**CARLA Wrapper Hierarchy**

```mermaid
graph TB
    subgraph "Base Classes"
        CarlaActorBase["CarlaActorBase<br/>Lifecycle Management"]
    end
    
    subgraph "Vehicle System"
        Vehicle["Vehicle<br/>Tesla Model 3"]
        VehicleControl["carla.VehicleControl<br/>Throttle/Steer/Brake"]
    end
    
    subgraph "Sensor System"
        Camera["Camera<br/>RGB/Segmentation"]
        Lidar["Lidar<br/>Point Cloud"]
        CollisionSensor["CollisionSensor<br/>Collision Detection"]
        LaneInvasionSensor["LaneInvasionSensor<br/>Lane Boundary"]
    end
    
    subgraph "World Management"
        World["World<br/>Town02 Environment"]
        ActorList["actor_list<br/>Cleanup Management"]
    end
    
    CarlaActorBase --> Vehicle
    CarlaActorBase --> Camera
    CarlaActorBase --> Lidar
    CarlaActorBase --> CollisionSensor
    CarlaActorBase --> LaneInvasionSensor
    
    Vehicle --> VehicleControl
    World --> ActorList
    ActorList --> CarlaActorBase
```

Sources: [carla_env/wrappers.py:135-160]()

### Vehicle Wrapper

The `Vehicle` class wraps CARLA vehicle actors, providing simplified control interfaces and automatic sensor attachment. It maintains a `carla.VehicleControl` object and applies it during tick operations.

Key methods include:
- `get_speed()`: Returns current velocity in km/h
- `get_angle(waypoint)`: Calculates angle difference to waypoint
- `get_closest_waypoint()`: Finds nearest road waypoint

Sources: [carla_env/wrappers.py:360-400]()

### Camera Wrapper

The `Camera` class handles both RGB and segmentation cameras with configurable color conversion and custom palette mapping. It processes incoming image data through BGR conversion and optional semantic segmentation color mapping.

The camera supports multiple types:
- `sensor.camera.rgb`: Standard RGB camera
- `sensor.camera.semantic_segmentation`: Semantic segmentation with custom color palette

Sources: [carla_env/wrappers.py:288-354]()

### Sensor Wrappers

The system includes specialized sensor wrappers:

- **CollisionSensor**: Detects vehicle collisions and triggers callback functions
- **LaneInvasionSensor**: Monitors lane boundary violations
- **Lidar**: Processes point cloud data into 2D bird's-eye view representations

Each sensor uses weak references to prevent circular dependencies and provides callback-based event handling.

Sources: [carla_env/wrappers.py:166-282]()

## Utility Functions

### Geometric Calculations

The system provides several geometric utility functions for spatial reasoning:

| Function | Purpose |
|----------|---------|
| `get_displacement_vector` | Calculates car-relative waypoint positions |
| `angle_diff` | Computes signed angle differences between vectors |
| `distance_to_line` | Measures perpendicular distance to line segments |
| `vector` | Converts CARLA types to numpy arrays |

Sources: [carla_env/wrappers.py:11-86]()

### Action Smoothing

The `smooth_action` function implements exponential smoothing for vehicle control, reducing jerky movements by blending previous and current action values.

```python
# Exponential smoothing formula
return old_value * smooth_factor + new_value * (1.0 - smooth_factor)
```

Sources: [carla_env/wrappers.py:88-90]()

### Learning Rate Scheduling

The `lr_schedule` function creates exponential decay learning rate schedules, transitioning from initial to final values based on training progress.

Sources: [utils.py:124-151]()

## Data Export and Recording

### JSON Configuration Export

The `write_json` function serializes configuration dictionaries to JSON format, handling type conversion for numeric strings and nested dictionaries. This enables reproducible experiment tracking and configuration management.

Sources: [utils.py:12-26]()

### Video Recording System

The `VideoRecorder` class uses OpenCV to create XVID-encoded video files from numpy arrays, automatically handling color space conversion and frame rate management. It provides automatic resource cleanup through destructor methods.

Sources: [utils.py:28-41]()

---

