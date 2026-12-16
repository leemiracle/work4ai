<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Sensor API · fetched 2026-12-07 -->

# Sensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/index.rst](docs/source/sensors/index.rst)
- [docs/source/sensors/raycast_sensor.rst](docs/source/sensors/raycast_sensor.rst)
- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/sensor/builtin_sensor.py](src/mjlab/sensor/builtin_sensor.py)
- [src/mjlab/sensor/camera_sensor.py](src/mjlab/sensor/camera_sensor.py)
- [src/mjlab/sensor/contact_sensor.py](src/mjlab/sensor/contact_sensor.py)
- [src/mjlab/sensor/raycast_sensor.py](src/mjlab/sensor/raycast_sensor.py)
- [src/mjlab/sensor/sensor.py](src/mjlab/sensor/sensor.py)
- [src/mjlab/sensor/sensor_context.py](src/mjlab/sensor/sensor_context.py)
- [src/mjlab/sensor/terrain_height_sensor.py](src/mjlab/sensor/terrain_height_sensor.py)
- [src/mjlab/tasks/manipulation/mdp/observations.py](src/mjlab/tasks/manipulation/mdp/observations.py)
- [src/mjlab/viewer/viser/camera_viewer.py](src/mjlab/viewer/viser/camera_viewer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_camera_sensor.py](tests/test_camera_sensor.py)
- [tests/test_contact_sensor.py](tests/test_contact_sensor.py)
- [tests/test_foot_height_sensor.py](tests/test_foot_height_sensor.py)
- [tests/test_manipulation_observations.py](tests/test_manipulation_observations.py)
- [tests/test_raycast_sensor.py](tests/test_raycast_sensor.py)
- [tests/test_sensor_caching.py](tests/test_sensor_caching.py)

</details>



The `mjlab` sensor system provides a unified abstraction for gathering data from the simulation. It bridges MuJoCo's native sensing capabilities with high-performance GPU-accelerated processing via `mujoco_warp`. The system supports a variety of sensors including contact trackers, BVH-accelerated raycasters, RGB-D cameras, and standard MuJoCo builtin sensors.

## Core Abstractions

All sensors in `mjlab` derive from a common base class and follow a configuration-driven instantiation pattern.

### Sensor and SensorCfg
The `Sensor` base class [src/mjlab/sensor/sensor.py:38-48]() defines the lifecycle of a sensor:
1.  **`edit_spec`**: Modifies the MuJoCo `MjSpec` before compilation to add required elements (e.g., sites, cameras) [src/mjlab/sensor/sensor.py:57-72]().
2.  **`initialize`**: Sets up GPU buffers and caches indices after the model is compiled [src/mjlab/sensor/sensor.py:74-93]().
3.  **`data`**: A property that returns the processed sensor data, utilizing per-step caching to avoid redundant GPU computations [src/mjlab/sensor/sensor.py:95-111]().
4.  **`update`**: Invalidates the cache at every simulation step [src/mjlab/sensor/sensor.py:141-151]().

**Sources:** [src/mjlab/sensor/sensor.py:1-163]()

### SensorContext
The `SensorContext` [src/mjlab/sensor/sensor_context.py:39-45]() is a shared resource manager for sensors requiring rendering or spatial queries (Cameras and Raycasters). It manages the `mjwarp.RenderContext` [src/mjlab/sensor/sensor_context.py:97-98]() and provides methods to retrieve raw GPU buffers for RGB, depth, and segmentation [src/mjlab/sensor/sensor_context.py:123-202](). It also handles the conversion of packed ABGR uint32 pixels into R, G, B uint8 channels via the `_unpack_rgb_kernel` [src/mjlab/sensor/sensor_context.py:19-32]().

**Sources:** [src/mjlab/sensor/sensor_context.py:1-231]()

## Sensor Types

### 1. Contact Sensor
The `ContactSensor` [src/mjlab/sensor/contact_sensor.py:1-19]() tracks collisions between specified "primary" elements and an optional "secondary" filter. It is highly optimized for RL, supporting features like air-time tracking and contact force reduction.

*   **Pattern Matching**: Uses regex to resolve groups of geoms, bodies, or subtrees [src/mjlab/sensor/contact_sensor.py:69-89]().
*   **Reduction**: Multiple contacts on a single primary (e.g., a foot) can be reduced using `mindist`, `maxforce`, or `netforce` [src/mjlab/sensor/contact_sensor.py:54-59](), [src/mjlab/sensor/contact_sensor.py:117-131]().
*   **Air Time**: Automatically calculates `current_air_time` and `last_air_time` for gait-based rewards [src/mjlab/sensor/contact_sensor.py:135-137]().

**Sources:** [src/mjlab/sensor/contact_sensor.py:1-164](), [tests/test_contact_sensor.py:127-170]()

### 2. RayCast Sensor
The `RayCastSensor` [src/mjlab/sensor/raycast_sensor.py:1-8]() provides high-performance raycasting using MuJoCo-Warp's BVH acceleration. It supports several patterns:
*   **GridPatternCfg**: Parallel rays in a 2D grid [src/mjlab/sensor/raycast_sensor.py:53-63]().
*   **PinholeCameraPatternCfg**: Rays diverging from a point, mimicking camera optics. It can resolve parameters from a named MuJoCo camera at runtime [src/mjlab/sensor/raycast_sensor.py:103-135]().
*   **RingPatternCfg**: Circular ray patterns often used for lidar simulation [src/mjlab/sensor/raycast_sensor.py:18]().

It can be aligned to the "base" (robot orientation), "yaw" (robot heading), or "world" frames [src/mjlab/sensor/raycast_sensor.py:31]().

**Sources:** [src/mjlab/sensor/raycast_sensor.py:1-206](), [tests/test_raycast_sensor.py:28-58]()

### 3. Camera Sensor
The `CameraSensor` [src/mjlab/sensor/camera_sensor.py:1-11]() enables on-GPU rendering of RGB, Depth, and Segmentation maps.
*   **Data Types**: Supports `rgb` (uint8), `depth` (float32), and `segmentation` (int32) [src/mjlab/sensor/camera_sensor.py:109-132]().
*   **Segmentation**: Returns a 2-channel tensor containing MuJoCo Object IDs (Channel 0) and Object Types (Channel 1) [src/mjlab/sensor/camera_sensor.py:127-131]().

**Sources:** [src/mjlab/sensor/camera_sensor.py:1-231](), [src/mjlab/viewer/viser/camera_viewer.py:16-30]()

### 4. Terrain Height Sensor
A specialized version of the `RayCastSensor`, the `TerrainHeightSensor` [src/mjlab/sensor/terrain_height_sensor.py:43-48]() computes the vertical clearance (`frame_z - hit_z`) between a robot frame and the terrain. It includes logic to handle backface hits (inside terrain) and misses [src/mjlab/sensor/terrain_height_sensor.py:57-81]().

**Sources:** [src/mjlab/sensor/terrain_height_sensor.py:1-95]()

### 5. Builtin Sensor
The `BuiltinSensor` [src/mjlab/sensor/builtin_sensor.py:1-10]() wraps standard MuJoCo sensors such as accelerometers, gyros, joint position sensors, and force/torque sensors. It allows referencing objects via `ObjRef` to handle namespacing in multi-entity scenes [src/mjlab/sensor/builtin_sensor.py:172-193]().

**Sources:** [src/mjlab/sensor/builtin_sensor.py:1-212](), [tests/test_builtin_sensor.py:72-103]()

## Data Flow and Implementation

The following diagram illustrates the flow from sensor configuration to data retrieval within the simulation loop.

### Sensor Lifecycle Diagram
"Code Entity Space" mapping for sensor initialization and execution.

```mermaid
graph TD
    subgraph "Initialization_Phase"
        A["SceneCfg"] -- "contains" --> B["SensorCfg"]
        B -- "build()" --> C["Sensor_Instance"]
        C -- "edit_spec(scene_spec, entities)" --> D["mujoco.MjSpec"]
        D -- "compile" --> E["mujoco.MjModel"]
        C -- "initialize(mj_model, model, data, device)" --> F["GPU_Buffers_Caches"]
    end

    subgraph "Execution_Phase"
        G["Simulation.step()"] --> H["Simulation.sense()"]
        H -- "calls" --> I["SensorContext.prepare()"]
        I -- "prepare_rays()" --> J["RayCastSensor"]
        H -- "GPU_Kernels" --> K["mjwarp.RenderContext"]
        H -- "calls" --> L["SensorContext.finalize()"]
        L -- "postprocess_rays()" --> J
    end

    subgraph "Data_Retrieval"
        M["ObservationManager"] -- "access" --> N["Sensor.data"]
        N -- "if_cache_invalid" --> O["Sensor._compute_data()"]
        O -- "reads" --> P["mjwarp.Data.sensordata"]
    end
```
**Sources:** [src/mjlab/sensor/sensor.py:38-151](), [src/mjlab/sensor/sensor_context.py:113-121](), [src/mjlab/sensor/raycast_sensor.py:330-360]()

### Sensor Data Architecture
Relationship between sensor classes and their output data structures.

```mermaid
classDiagram
    class Sensor {
        <<abstract>>
        +data: T
        +update(dt)
        +reset(env_ids)
    }
    class ContactSensor {
        +primary_names: list[str]
        +_compute_data() ContactData
    }
    class RayCastSensor {
        +num_rays: int
        +_compute_data() RayCastData
    }
    class CameraSensor {
        +camera_idx: int
        +_compute_data() CameraSensorData
    }
    class TerrainHeightSensor {
        +_compute_data() TerrainHeightData
    }

    Sensor <|-- ContactSensor
    Sensor <|-- RayCastSensor
    Sensor <|-- CameraSensor
    RayCastSensor <|-- TerrainHeightSensor

    ContactSensor ..> ContactData : produces
    RayCastSensor ..> RayCastData : produces
    CameraSensor ..> CameraSensorData : produces
    TerrainHeightSensor ..> TerrainHeightData : produces
```
**Sources:** [src/mjlab/sensor/sensor.py:38-48](), [src/mjlab/sensor/contact_sensor.py:134-161](), [src/mjlab/sensor/raycast_sensor.py:270-280](), [src/mjlab/sensor/camera_sensor.py:134-146](), [src/mjlab/sensor/terrain_height_sensor.py:43-51]()

## Configuration Reference

### ContactSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `primary` | `ContactMatch` | Regex pattern for tracked geoms (e.g., feet) [src/mjlab/sensor/contact_sensor.py:149]() |
| `secondary` | `ContactMatch` | Optional filter for what to contact (e.g., floor) [src/mjlab/sensor/contact_sensor.py:150]() |
| `fields` | `tuple[str]` | Data to collect: `found`, `force`, `torque`, `dist`, `pos`, `normal`, `tangent` [src/mjlab/sensor/contact_sensor.py:151]() |
| `reduce` | `str` | How to aggregate multiple contacts: `maxforce`, `netforce`, `mindist`, `none` [src/mjlab/sensor/contact_sensor.py:152]() |
| `track_air_time`| `bool` | Enables gait accumulators [src/mjlab/sensor/contact_sensor.py:155]() |
| `history_length`| `int` | Rolling buffer for catching brief collisions [src/mjlab/sensor/contact_sensor.py:157]() |

**Sources:** [src/mjlab/sensor/contact_sensor.py:91-158]()

### RayCastSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `frame` | `ObjRef` | The MuJoCo object the sensor is attached to [src/mjlab/sensor/raycast_sensor.py:214]() |
| `pattern` | `PatternCfg` | `GridPatternCfg`, `RingPatternCfg`, or `PinholeCameraPatternCfg` [src/mjlab/sensor/raycast_sensor.py:217]() |
| `max_distance` | `float` | Maximum range of rays [src/mjlab/sensor/raycast_sensor.py:220]() |
| `alignment` | `RayAlignment` | `base`, `yaw`, or `world` [src/mjlab/sensor/raycast_sensor.py:223]() |
| `exclude_parent_body`| `bool` | Prevents rays from hitting the body they are attached to [src/mjlab/sensor/raycast_sensor.py:229]() |

**Sources:** [src/mjlab/sensor/raycast_sensor.py:210-265]()

### CameraSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `width` / `height` | `int` | Resolution in pixels [src/mjlab/sensor/camera_sensor.py:68-72]() |
| `data_types` | `tuple` | `rgb`, `depth`, `segmentation` [src/mjlab/sensor/camera_sensor.py:74]() |
| `fovy` | `float` | Vertical FOV in degrees [src/mjlab/sensor/camera_sensor.py:65]() |
| `parent_body` | `str` | Body to attach a new camera to [src/mjlab/sensor/camera_sensor.py:46]() |
| `orthographic` | `bool` | Use orthographic projection instead of perspective [src/mjlab/sensor/camera_sensor.py:87]() |

**Sources:** [src/mjlab/sensor/camera_sensor.py:25-95]()

---

