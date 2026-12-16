<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 6 Observation System · fetched 2026-12-07 -->

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/controllers/keyboard_control.py](src/macad_gym/core/controllers/keyboard_control.py)
- [src/macad_gym/core/sensors/camera_manager.py](src/macad_gym/core/sensors/camera_manager.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)
- [src/macad_gym/envs/follow_leading_vehicle.py](src/macad_gym/envs/follow_leading_vehicle.py)
- [src/macad_gym/viz/render.py](src/macad_gym/viz/render.py)
- [tests/test_render.py](tests/test_render.py)

</details>



**Purpose**: This document describes how MACAD-Gym collects sensor data from CARLA, processes it, and returns observations to agents. The observation system is responsible for assembling multi-modal sensor data (images, collision events, lane invasions, vehicle state) into structured observation dictionaries that conform to OpenAI Gym's observation space specifications.

**Scope**: This page covers observation space definitions, sensor attachment and data collection, the observation processing pipeline, and the structure of the `py_measurements` dictionary. For information about how observations are used in reward computation, see [Rewards and Termination](#8). For details on rendering observations for visualization, see [Visualization and Rendering](#9).

## Overview

The observation system in MACAD-Gym operates in a multi-agent context where each actor receives its own observation. The system follows a sensor-callback architecture where CARLA sensor actors fire callbacks on each world tick, populating data that is then assembled into observations.

```mermaid
graph TB
    subgraph "Observation Components"
        CameraImage["Camera Image<br/>(RGB/Depth/Semseg)"]
        CollisionData["Collision Events<br/>(vehicles, pedestrians, other)"]
        LaneData["Lane Invasion Events<br/>(offlane, offroad %)"]
        VehicleState["Vehicle State<br/>(position, velocity, transform)"]
        Navigation["Navigation Data<br/>(distance_to_goal, next_command)"]
    end
    
    subgraph "Processing Pipeline"
        ReadObs["_read_observation()<br/>Assembles py_measurements"]
        ImageProc["preprocess_image()<br/>Resize & normalize"]
        FrameStack["Frame Stacking<br/>Concatenate with prev_image"]
        EncodeObs["_encode_obs()<br/>Final observation assembly"]
    end
    
    subgraph "Output"
        ObsSpace["observation_space<br/>Dict or Tuple"]
        ObsDict["obs_dict<br/>{actor_id: observation}"]
    end
    
    CameraImage --> ImageProc
    CollisionData --> ReadObs
    LaneData --> ReadObs
    VehicleState --> ReadObs
    Navigation --> ReadObs
    
    ImageProc --> FrameStack
    ReadObs --> EncodeObs
    FrameStack --> EncodeObs
    
    ObsSpace -.defines.-> ObsDict
    EncodeObs --> ObsDict
    
    style ReadObs fill:#d0d0d0
    style EncodeObs fill:#d0d0d0
```

**Observation Flow**: Each world tick triggers sensor callbacks that populate data structures. The `_read_observation()` method assembles this data into a `py_measurements` dictionary containing 23 fields. The `_encode_obs()` method combines processed images with measurements (if `send_measurements` is enabled) to produce the final observation.

**Sources**: [src/macad_gym/carla/multi_env.py:1222-1375]()

## Observation Space Definitions

MACAD-Gym defines observation spaces per actor using Gym's `Dict` space. The structure depends on the `send_measurements` configuration flag.

### Image-Only Observations

When `send_measurements` is `False` (default), observations contain only camera images:

```python
observation_space = Dict({
    actor_id: Box(
        low=-1.0, high=1.0, 
        shape=(y_res, x_res, 3 * framestack)
    )
    for actor_id in actor_configs.keys()
})
```

**Image Space Dimensions**:
- **RGB cameras**: `(y_res, x_res, 3 * framestack)` with range `[-1.0, 1.0]`
- **Depth cameras**: `(y_res, x_res, 1 * framestack)` with range `[0.0, 255.0]`

The negative-to-positive normalization for RGB images is applied by `preprocess_image()`.

**Sources**: [src/macad_gym/carla/multi_env.py:372-401]()

### Image + Measurements Observations

When `send_measurements` is `True`, observations are tuples containing image, command, and scalar measurements:

```python
observation_space = Dict({
    actor_id: Tuple([
        Box(-1.0, 1.0, shape=(y_res, x_res, 3 * framestack)),  # image
        Discrete(len(COMMANDS_ENUM)),                          # next_command
        Box(-128.0, 128.0, shape=(2,))                         # [forward_speed, dist_to_goal]
    ])
    for actor_id in actor_configs.keys()
})
```

This tuple structure provides both visual and scalar information to the agent.

**Sources**: [src/macad_gym/carla/multi_env.py:383-397]()

### Frame Stacking

The `framestack` parameter (default: 1) concatenates multiple consecutive frames along the channel dimension. For `framestack=2` with RGB:
- Shape becomes `(y_res, x_res, 6)` instead of `(y_res, x_res, 3)`
- Contains `[current_frame, previous_frame]` concatenated

**Sources**: [src/macad_gym/carla/multi_env.py:99, 319]()

## Sensor System Architecture

```mermaid
graph LR
    subgraph "CARLA Actors"
        VehicleActor["carla.Vehicle<br/>self._actors[actor_id]"]
    end
    
    subgraph "Sensor Actors"
        CameraSensor["carla.sensor.camera<br/>CameraManager.sensor"]
        CollisionSensor["carla.sensor.other.collision<br/>CollisionSensor.sensor"]
        LaneInvasionSensor["carla.sensor.other.lane_invasion<br/>LaneInvasionSensor.sensor"]
    end
    
    subgraph "Data Structures"
        CameraImage["CameraManager.image<br/>carla.Image"]
        CollisionHistory["CollisionSensor.history<br/>defaultdict(int)"]
        LaneInvasionEvents["LaneInvasionSensor.offlane_active<br/>LaneInvasionSensor.offroad_active"]
    end
    
    subgraph "Callbacks"
        ParseImage["CameraManager._parse_image"]
        OnCollision["CollisionSensor._on_collision"]
        OnInvasion["LaneInvasionSensor._on_invasion"]
    end
    
    VehicleActor -->|attached to| CameraSensor
    VehicleActor -->|attached to| CollisionSensor
    VehicleActor -->|attached to| LaneInvasionSensor
    
    CameraSensor -->|fires| ParseImage
    CollisionSensor -->|fires| OnCollision
    LaneInvasionSensor -->|fires| OnInvasion
    
    ParseImage -->|updates| CameraImage
    OnCollision -->|updates| CollisionHistory
    OnInvasion -->|updates| LaneInvasionEvents
```

**Sensor Attachment**: Sensors are spawned and attached to actors during the `_reset()` method after actor spawning completes.

**Sources**: [src/macad_gym/carla/multi_env.py:934-960]()

## Camera Manager

The `CameraManager` class manages camera sensors and provides image capture functionality.

### Camera Types

MACAD-Gym supports multiple camera sensor types defined in `CAMERA_TYPES`:

| Camera Type | CARLA Sensor | Color Converter | Description |
|-------------|--------------|-----------------|-------------|
| `rgb` | `sensor.camera.rgb` | `Raw` | Standard RGB camera |
| `depth_raw` | `sensor.camera.depth` | `Raw` | Raw depth values |
| `depth` | `sensor.camera.depth` | `Depth` | Gray scale depth |
| `semseg_raw` | `sensor.camera.semantic_segmentation` | `Raw` | Raw semantic segmentation |
| `semseg` | `sensor.camera.semantic_segmentation` | `CityScapesPalette` | Color-coded semantic segmentation |
| `lidar` | `sensor.lidar.ray_cast` | `None` | Lidar point cloud |

**Sources**: [src/macad_gym/core/sensors/camera_manager.py:14-18, 47-70]()

### Camera Transforms

The `CameraManager` supports three camera positions via `_camera_transforms`:

```python
_camera_transforms = [
    carla.Transform(carla.Location(x=1.8, z=1.7)),              # 0: Dashboard view
    carla.Transform(carla.Location(x=-5.5, z=2.8),              # 1: Tethered view
                    carla.Rotation(pitch=-15)),
    carla.Transform(carla.Location(                             # 2: Spring arm view
        x=-2.0*(0.5 + bounding_box.extent.x),
        y=0.0,
        z=2.0*(0.5 + bounding_box.extent.z)),
        carla.Rotation(pitch=8.0))
]
```

The camera position is selected using the `camera_position` actor config parameter (default: 0).

**Sources**: [src/macad_gym/core/sensors/camera_manager.py:35-44](), [src/macad_gym/carla/multi_env.py:954-963]()

### Image Callback

The `_parse_image()` static method is the callback invoked by CARLA when a new image is available:

```mermaid
sequenceDiagram
    participant CARLA as CARLA Sensor
    participant Callback as _parse_image
    participant Manager as CameraManager
    participant Disk as File System
    
    CARLA->>Callback: image (carla.Image)
    Callback->>Manager: self.image = image
    Callback->>Manager: self.callback_count += 1
    Callback->>Callback: Convert to numpy array
    Callback->>Callback: Apply color conversion
    Callback->>Manager: self._surface = pygame.Surface
    
    alt Recording enabled
        Callback->>Disk: image.save_to_disk()
    else Memory recording
        Callback->>Manager: self.image_list.append(image)
    end
```

The callback performs:
1. Stores the raw `carla.Image` object in `self.image`
2. Increments `callback_count` for synchronization
3. Converts the image to a numpy array
4. Applies the appropriate color converter
5. Creates a pygame surface for rendering
6. Optionally saves to disk or memory

**Sources**: [src/macad_gym/core/sensors/camera_manager.py:146-183]()

### Image Recording

The `CameraManager` supports two recording modes via `set_recording_option()`:

- **Option 1**: Save images to disk during runtime to `$CARLA_OUT/images/{actor.id}/%04d.png`
- **Option 2**: Store images in memory (`image_list`), save on exit

Recording is controlled by the `log_images` actor configuration parameter.

**Sources**: [src/macad_gym/core/sensors/camera_manager.py:86-104, 173-182]()

## Collision and Lane Invasion Sensors

### CollisionSensor

The `CollisionSensor` tracks collision events with different actor types:

```python
class CollisionSensor:
    def __init__(self, parent_actor, time_limit):
        self.sensor = None
        self._history = defaultdict(int)  # {actor_type: count}
        self._parent = parent_actor
        # Spawn collision sensor and attach callback
        
    def _on_collision(self, event):
        """Callback fired on collision"""
        # Increment count based on event.other_actor type
        if 'vehicle' in event.other_actor.type_id:
            self._history['collision_vehicles'] += 1
        elif 'walker.pedestrian' in event.other_actor.type_id:
            self._history['collision_pedestrians'] += 1
        else:
            self._history['collision_other'] += 1
```

The collision history is stored as a dictionary with keys:
- `collision_vehicles`: Collisions with vehicles
- `collision_pedestrians`: Collisions with pedestrians  
- `collision_other`: Collisions with other objects (props, buildings, etc.)

**Sources**: [src/macad_gym/core/sensors/derived_sensors.py]() (referenced in [multi_env.py:47-48]())

### LaneInvasionSensor

The `LaneInvasionSensor` tracks lane boundary crossings:

```python
class LaneInvasionSensor:
    def __init__(self, parent_actor, time_limit):
        self.sensor = None
        self._parent = parent_actor
        self.offlane_active = 0    # Count of crossed lane markings
        self.offroad_active = 0    # Indicates if off-road
        
    def _on_invasion(self, event):
        """Callback fired on lane invasion"""
        lane_types = set(x.type for x in event.crossed_lane_markings)
        text = ['%r' % str(x).split()[-1] for x in lane_types]
        # Update offlane_active and offroad_active
```

Lane invasion data is used to compute:
- **Offlane percentage**: `py_measurements["offlane"]`
- **Offroad percentage**: `py_measurements["offroad"]`

**Sources**: [src/macad_gym/core/sensors/derived_sensors.py]() (referenced in [multi_env.py:47-48]()), [src/macad_gym/carla/multi_env.py:1281-1288]()

## Observation Processing Pipeline

The observation processing pipeline consists of two main methods: `_read_observation()` and `_encode_obs()`.

```mermaid
graph TB
    subgraph "World Tick"
        Tick["world.tick()"]
    end
    
    subgraph "_read_observation(actor_id)"
        GetTransform["vehicle.get_transform()"]
        GetVelocity["vehicle.get_velocity()"]
        GetControl["vehicle.get_control()"]
        GetCollisions["collision_sensor.history"]
        GetLaneInvasion["lane_sensor.offlane/offroad"]
        GetPathTracker["path_tracker.get_distance_to_goal()"]
        GetCommand["path_tracker.get_next_command()"]
        AssemblePyMeas["Assemble py_measurements dict<br/>(23 fields)"]
    end
    
    subgraph "_encode_obs(actor_id, image, py_measurements)"
        PreprocessImg["preprocess_image(image)<br/>Resize to (x_res, y_res)<br/>Normalize to [-1, 1]"]
        FrameStackCheck{"framestack > 1?"}
        Concatenate["Concatenate with<br/>self._prev_image"]
        SendMeasCheck{"send_measurements?"}
        BuildTuple["Build Tuple:<br/>(image, command, [speed, distance])"]
        ReturnImage["Return image only"]
    end
    
    Tick --> GetTransform
    GetTransform --> GetVelocity
    GetVelocity --> GetControl
    GetControl --> GetCollisions
    GetCollisions --> GetLaneInvasion
    GetLaneInvasion --> GetPathTracker
    GetPathTracker --> GetCommand
    GetCommand --> AssemblePyMeas
    
    AssemblePyMeas --> PreprocessImg
    PreprocessImg --> FrameStackCheck
    FrameStackCheck -->|Yes| Concatenate
    FrameStackCheck -->|No| SendMeasCheck
    Concatenate --> SendMeasCheck
    SendMeasCheck -->|Yes| BuildTuple
    SendMeasCheck -->|No| ReturnImage
    
    style AssemblePyMeas fill:#d0d0d0
    style PreprocessImg fill:#d0d0d0
```

**Sources**: [src/macad_gym/carla/multi_env.py:1222-1375]()

### _read_observation Method

The `_read_observation(actor_id)` method is the core of the observation system. It queries all sensor data and assembles the `py_measurements` dictionary.

**Key Steps**:

1. **Get Vehicle State**:
   ```python
   location = self._actors[actor_id].get_transform().location
   velocity = self._actors[actor_id].get_velocity()
   forward_speed = velocity.x  # m/s
   ```

2. **Get Control Inputs**:
   ```python
   control = self._actors[actor_id].get_control()
   throttle, steer, brake = control.throttle, control.steer, control.brake
   ```

3. **Get Collision Data**:
   ```python
   collision_vehicles = self._collisions[actor_id].history.get('collision_vehicles', 0)
   collision_pedestrians = self._collisions[actor_id].history.get('collision_pedestrians', 0)
   collision_other = self._collisions[actor_id].history.get('collision_other', 0)
   ```

4. **Get Lane Invasion Data**:
   ```python
   offlane = 100 * self._lane_invasions[actor_id].offlane_active
   offroad = 100 * self._lane_invasions[actor_id].offroad_active
   ```

5. **Get Navigation Data** (if planner enabled):
   ```python
   distance_to_goal = self._path_trackers[actor_id].get_distance_to_goal(location)
   distance_to_goal_euclidean = float(np.linalg.norm([location.x - end_x, location.y - end_y]))
   next_command = self._path_trackers[actor_id].get_next_command(location)
   ```

**Sources**: [src/macad_gym/carla/multi_env.py:1222-1336]()

### py_measurements Dictionary Structure

The `py_measurements` dictionary contains 23 fields providing comprehensive state information:

| Field | Type | Description |
|-------|------|-------------|
| `x` | float | Location X coordinate |
| `y` | float | Location Y coordinate |
| `z` | float | Location Z coordinate |
| `pitch` | float | Pitch rotation (degrees) |
| `yaw` | float | Yaw rotation (degrees) |
| `roll` | float | Roll rotation (degrees) |
| `forward_speed` | float | Forward velocity (m/s) |
| `velocity_x` | float | Velocity X component (m/s) |
| `velocity_y` | float | Velocity Y component (m/s) |
| `velocity_z` | float | Velocity Z component (m/s) |
| `throttle` | float | Throttle input [0, 1] |
| `steer` | float | Steering input [-1, 1] |
| `brake` | float | Brake input [0, 1] |
| `hand_brake` | bool | Hand brake active |
| `reverse` | bool | Reverse gear engaged |
| `distance_to_goal` | float | Path distance to goal (m) |
| `distance_to_goal_euclidean` | float | Euclidean distance to goal (m) |
| `next_command` | str | Next navigation command |
| `collision_vehicles` | int | Vehicle collision count |
| `collision_pedestrians` | int | Pedestrian collision count |
| `collision_other` | int | Other collision count |
| `offlane` | float | Offlane percentage (0-100) |
| `offroad` | float | Offroad percentage (0-100) |

**Sources**: [src/macad_gym/carla/multi_env.py:1355-1375]()

### _encode_obs Method

The `_encode_obs(actor_id, image, py_measurements)` method performs final observation encoding:

1. **Image Preprocessing**:
   ```python
   obs = preprocess_image(image, self._actor_configs[actor_id])
   # Resizes to (x_res, y_res) and normalizes to [-1, 1]
   ```

2. **Frame Stacking** (if `framestack > 1`):
   ```python
   prev = self._prev_image[actor_id]
   obs = np.concatenate([obs, prev], axis=2)
   self._prev_image[actor_id] = obs[:, :, :3]  # Store current as previous
   ```

3. **Add Measurements** (if `send_measurements=True`):
   ```python
   command_ordinal = COMMAND_ORDINAL[py_measurements["next_command"]]
   forward_speed = py_measurements["forward_speed"]
   distance_to_goal = py_measurements["distance_to_goal"]
   obs = (obs, command_ordinal, np.array([forward_speed, distance_to_goal]))
   ```

**Sources**: [src/macad_gym/carla/multi_env.py:1338-1353]()

## Image Preprocessing

The `preprocess_image()` utility function handles image resizing and normalization:

```python
def preprocess_image(image, config):
    """Preprocess image for observation
    
    Args:
        image: carla.Image object
        config: Actor configuration dict
        
    Returns:
        np.ndarray: Preprocessed image array
    """
    # Convert carla.Image to numpy array
    array = np.frombuffer(image.raw_data, dtype=np.uint8)
    array = np.reshape(array, (image.height, image.width, 4))
    array = array[:, :, :3]  # Drop alpha channel
    array = array[:, :, ::-1]  # BGR to RGB
    
    # Resize to target resolution
    array = cv2.resize(array, (config["x_res"], config["y_res"]))
    
    # Normalize to [-1, 1] for RGB, [0, 255] for depth
    if not config["use_depth_camera"]:
        array = (array.astype(np.float32) - 128) / 128
    
    return array
```

**Normalization Strategy**:
- **RGB images**: Normalized to `[-1.0, 1.0]` range
- **Depth images**: Kept in `[0.0, 255.0]` range

**Sources**: [src/macad_gym/core/sensors/utils.py]() (referenced in [multi_env.py:36]())

## Multi-Agent Observation Dictionary

The final output of the observation system is `obs_dict`, a dictionary mapping actor IDs to observations:

```python
obs_dict = {
    "car1": observation_for_car1,
    "car2": observation_for_car2,
    # ... one entry per actor
}
```

This structure is returned by both `reset()` and `step()` methods, enabling each agent to receive its own observation.

**Observation Assembly in reset()**:
```python
for actor_id, actor_config in self._actor_configs.items():
    py_measurement = self._read_observation(actor_id)
    cam = self._cameras[actor_id]
    
    # Wait for camera to start streaming
    while cam.callback_count == 0:
        if self._sync_server:
            self.world.tick()
    
    obs = self._encode_obs(actor_id, cam.image, py_measurement)
    self._obs_dict[actor_id] = obs
    
return self._obs_dict
```

**Sources**: [src/macad_gym/carla/multi_env.py:706-730, 1002-1093]()

## Synchronization and Timing

The observation system relies on CARLA's synchronous mode for deterministic sensor data:

1. **World Tick**: `world.tick()` advances the simulation by one step
2. **Sensor Callbacks**: All sensor callbacks fire during the tick
3. **Data Access**: After the tick completes, sensor data is available via `CameraManager.image`, `CollisionSensor.history`, etc.

**Synchronous Mode Configuration**:
```python
world_settings.synchronous_mode = True
world_settings.fixed_delta_seconds = 0.05  # 20 FPS
```

This ensures observations are captured at consistent simulation timestamps, critical for reproducible training.

**Sources**: [src/macad_gym/carla/multi_env.py:596-604, 718-722]()

## Configuration Parameters

Key configuration parameters affecting observations:

### Environment-Level Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `x_res` | int | 84 | Image width in pixels |
| `y_res` | int | 84 | Image height in pixels |
| `framestack` | int | 1 | Number of frames to stack |
| `use_depth_camera` | bool | False | Use depth instead of RGB |
| `send_measurements` | bool | False | Include measurements in observation |

### Actor-Level Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `camera_type` | str | "rgb" | Camera sensor type |
| `camera_position` | int | 0 | Camera transform index (0-2) |
| `collision_sensor` | str | "on" | Enable collision sensor |
| `lane_sensor` | str | "on" | Enable lane invasion sensor |
| `log_images` | bool | False | Record images to disk |
| `send_measurements` | bool | False | Actor-specific override |

**Sources**: [src/macad_gym/carla/multi_env.py:88-134]()

---

