<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 4 Observation System · fetched 2026-11-13 -->

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/const.py](rlbench/backend/const.py)
- [rlbench/backend/observation.py](rlbench/backend/observation.py)
- [rlbench/backend/utils.py](rlbench/backend/utils.py)
- [rlbench/observation_config.py](rlbench/observation_config.py)
- [rlbench/task_design.ttt](rlbench/task_design.ttt)
- [rlbench/utils.py](rlbench/utils.py)

</details>



The Observation System in RLBench provides the foundation for collecting, configuring, and accessing sensory data during robotic task execution. It defines what information agents receive about the environment state, allowing for flexible configuration of visual data (from multiple camera angles) and proprioceptive data (robot joint states, gripper state, etc.).

For information on how to configure observations specifically, see [Observation Configuration](#4.1). For information on loading demonstration data, see [Demo Loading](#4.3).

## Core Components

The observation system consists of three principal classes:

1. `Observation` - A container class that stores all sensory data collected during task execution
2. `ObservationConfig` - Controls which types of observations to collect
3. `CameraConfig` - Configures specific aspects of camera observations

### Component Relationship Diagram

```mermaid
classDiagram
    class ObservationConfig {
        +left_shoulder_camera: CameraConfig
        +right_shoulder_camera: CameraConfig
        +overhead_camera: CameraConfig
        +wrist_camera: CameraConfig
        +front_camera: CameraConfig
        +joint_velocities: bool
        +joint_positions: bool
        +joint_forces: bool
        +gripper_open: bool
        +gripper_pose: bool
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class CameraConfig {
        +rgb: bool
        +depth: bool
        +point_cloud: bool
        +mask: bool
        +image_size: tuple
        +rgb_noise: NoiseModel
        +depth_noise: NoiseModel
        +set_all(value)
    }
    
    class Observation {
        +left_shoulder_rgb: ndarray
        +left_shoulder_depth: ndarray
        +left_shoulder_mask: ndarray
        +left_shoulder_point_cloud: ndarray
        +joint_velocities: ndarray
        +joint_positions: ndarray
        +gripper_open: float
        +task_low_dim_state: ndarray
        +get_low_dim_data()
    }
    
    ObservationConfig "1" --> "5" CameraConfig : contains
    ObservationConfig --> Observation : configures
    Scene --> ObservationConfig : uses
    Scene --> Observation : creates
```

Sources:
- [rlbench/observation_config.py:35-108]()
- [rlbench/backend/observation.py:4-67]()

## Observation Class

The `Observation` class serves as a container for all sensory data collected during a single step of task execution. It provides a structured way to access different observation types.

### Available Observation Types

| Category | Observation Type | Description | Field Name |
|----------|-----------------|-------------|------------|
| **Visual** | RGB Images | Color images from cameras | `{camera}_rgb` |
| | Depth Maps | Distance to objects | `{camera}_depth` |
| | Segmentation Masks | Object instance masks | `{camera}_mask` |
| | Point Clouds | 3D point data | `{camera}_point_cloud` |
| **Proprioceptive** | Joint Positions | Robot joint angles | `joint_positions` |
| | Joint Velocities | Robot joint speeds | `joint_velocities` |
| | Joint Forces | Forces on robot joints | `joint_forces` |
| | Gripper Open | Whether gripper is open (float) | `gripper_open` |
| | Gripper Pose | Position and orientation | `gripper_pose` |
| | Gripper Matrix | Transformation matrix | `gripper_matrix` |
| | Gripper Joint Positions | Positions of gripper joints | `gripper_joint_positions` |
| | Gripper Touch Forces | Force sensor readings | `gripper_touch_forces` |
| **Task** | Low-Dim State | Task-specific state | `task_low_dim_state` |
| **Other** | Miscellaneous | Auxiliary data | `misc` |

Note: `{camera}` can be `left_shoulder`, `right_shoulder`, `overhead`, `wrist`, or `front`.

Sources:
- [rlbench/backend/observation.py:7-67]()

### Accessing Low-Dimensional Data

The `Observation` class provides a `get_low_dim_data()` method that concatenates all available low-dimensional observations into a single numpy array:

```mermaid
flowchart TD
    OBS["Observation"] --> GET["get_low_dim_data()"]
    GET --> ARRAY["Concatenated numpy array"]
    
    subgraph "Components included if available"
        GRIP["gripper_open"]
        JVEL["joint_velocities"]
        JPOS["joint_positions"]
        JF["joint_forces"]
        GPOS["gripper_pose"]
        GJP["gripper_joint_positions"]
        GTF["gripper_touch_forces"]
        TASK["task_low_dim_state"]
    end
    
    GET --> GRIP
    GET --> JVEL
    GET --> JPOS
    GET --> JF
    GET --> GPOS
    GET --> GJP
    GET --> GTF
    GET --> TASK
```

Sources:
- [rlbench/backend/observation.py:69-81]()

## ObservationConfig Class

The `ObservationConfig` class allows users to specify which observations should be collected during task execution. This is important for:

1. Reducing computational overhead by only collecting needed data
2. Tailoring the observation space to match the requirements of learning algorithms
3. Configuring noise models for domain randomization

### Configuration Structure

```mermaid
graph TD
    OBS_CONFIG["ObservationConfig"]
    
    OBS_CONFIG --> CAMERAS["Camera Configurations"]
    OBS_CONFIG --> JOINT_DATA["Joint Data"]
    OBS_CONFIG --> GRIPPER_DATA["Gripper Data"]
    OBS_CONFIG --> OTHER["Other Options"]
    
    CAMERAS --> LSC["left_shoulder_camera: CameraConfig"]
    CAMERAS --> RSC["right_shoulder_camera: CameraConfig"] 
    CAMERAS --> OHC["overhead_camera: CameraConfig"]
    CAMERAS --> WC["wrist_camera: CameraConfig"]
    CAMERAS --> FC["front_camera: CameraConfig"]
    
    JOINT_DATA --> JV["joint_velocities: bool"]
    JOINT_DATA --> JP["joint_positions: bool"]
    JOINT_DATA --> JF["joint_forces: bool"]
    
    GRIPPER_DATA --> GO["gripper_open: bool"]
    GRIPPER_DATA --> GP["gripper_pose: bool"]
    GRIPPER_DATA --> GM["gripper_matrix: bool"]
    
    OTHER --> TLS["task_low_dim_state: bool"]
```

Sources:
- [rlbench/observation_config.py:35-85]()

### Helper Methods

The `ObservationConfig` class provides methods to quickly configure multiple observation types:

- `set_all(value)`: Sets all observation types to the given boolean value
- `set_all_high_dim(value)`: Sets all camera-related observations to the given value
- `set_all_low_dim(value)`: Sets all low-dimensional observations to the given value

Sources:
- [rlbench/observation_config.py:87-108]()

## CameraConfig Class

The `CameraConfig` class controls specific aspects of camera observations including visual data types, image properties, and noise models.

### Camera Configuration Options

```mermaid
graph TD
    CC["CameraConfig"]
    
    CC --> VISUAL["Visual Observation Types"]
    CC --> PROPS["Image Properties"]
    CC --> NOISE["Noise Models"]
    
    VISUAL --> RGB["rgb: bool"]
    VISUAL --> DEPTH["depth: bool"]
    VISUAL --> PC["point_cloud: bool"]
    VISUAL --> MASK["mask: bool"]
    
    PROPS --> SIZE["image_size: tuple"]
    PROPS --> MODE["render_mode: RenderMode"]
    PROPS --> MASKS1C["masks_as_one_channel: bool"]
    PROPS --> DIM["depth_in_meters: bool"]
    
    NOISE --> RGBN["rgb_noise: NoiseModel"]
    NOISE --> DEPTHN["depth_noise: NoiseModel"]
```

Sources:
- [rlbench/observation_config.py:5-32]()

## Observation Flow

The following diagram illustrates how the observation system integrates with the rest of RLBench:

```mermaid
sequenceDiagram
    participant User
    participant TaskEnv as "TaskEnvironment"
    participant Scene
    participant ObsConfig as "ObservationConfig"
    participant Obs as "Observation"
    
    User->>TaskEnv: reset() or step(action)
    TaskEnv->>Scene: reset() or step()
    Scene->>ObsConfig: checks what to collect
    Scene->>Obs: creates with collected data
    Scene-->>TaskEnv: returns observation
    TaskEnv-->>User: returns observation
    
    Note over Obs: Contains camera images and robot state
```

Sources:
- [rlbench/observation_config.py]()
- [rlbench/backend/observation.py]()

## Demo Storage Structure

RLBench stores demonstrations as sequences of observations. When loading previously recorded demonstrations, the system filters and processes observations based on the provided `ObservationConfig`.

```mermaid
graph TD
    DR["Dataset Root"]
    DR --> TN["Task Name Folder"]
    TN --> VF["Variation Folder (variation0)"]
    VF --> EF["Episodes Folder"]
    EF --> EPF["Episode Folders (episode0, episode1, ...)"]
    
    EPF --> PKL["low_dim_obs.pkl (proprioceptive data)"]
    EPF --> CAMS["Camera Folders"]
    
    CAMS --> LSR["left_shoulder_rgb/"]
    CAMS --> LSD["left_shoulder_depth/"]
    CAMS --> LSM["left_shoulder_mask/"]
    CAMS --> RSR["right_shoulder_rgb/"]
    CAMS --> RSD["right_shoulder_depth/"]
    CAMS --> OHR["overhead_rgb/"]
    CAMS --> WR["wrist_rgb/"]
    CAMS --> FR["front_rgb/"]
    
    LSR --> IMGS["Image sequence (0.png, 1.png, ...)"]
```

Sources:
- [rlbench/backend/const.py:1-27]()
- [rlbench/utils.py:41-310]()

When loading demonstrations, the system:
1. Loads low-dimensional data from pickle files
2. Filters observations based on the provided ObservationConfig
3. Either returns file paths to images or loads the images into memory
4. Optionally applies processing to the loaded data (resizing, noise, etc.)

Sources:
- [rlbench/utils.py:41-310]()

## Depth Image Processing

RLBench includes utilities for processing depth images:

1. Converting floating-point depth arrays to RGB or grayscale images for storage
2. Converting RGB or grayscale images back to floating-point depth arrays
3. Converting RGB-encoded object masks to numeric handle IDs

Sources:
- [rlbench/backend/utils.py:42-232]()

---

