<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Sensor System · fetched 2026-12-07 -->

# Sensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/index.rst](docs/source/sensors/index.rst)
- [docs/source/sensors/raycast_sensor.rst](docs/source/sensors/raycast_sensor.rst)
- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml](src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml)
- [src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml](src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml)
- [src/mjlab/envs/mdp/observations.py](src/mjlab/envs/mdp/observations.py)
- [src/mjlab/sensor/__init__.py](src/mjlab/sensor/__init__.py)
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
- [tests/test_projected_gravity_sensor.py](tests/test_projected_gravity_sensor.py)
- [tests/test_raycast_sensor.py](tests/test_raycast_sensor.py)
- [tests/test_sensor_caching.py](tests/test_sensor_caching.py)

</details>



The sensor system in `mjlab` provides a unified abstraction layer for gathering data from the physics simulation. It bridges the gap between raw MuJoCo sensor data and the batched, GPU-accelerated requirements of reinforcement learning. The system supports high-performance contact tracking, BVH-accelerated raycasting, and RGB-D camera rendering via `mujoco_warp`.

## Core Abstractions

All sensors in `mjlab` follow a common interface defined in `mjlab.sensor.sensor.py`.

### Sensor and SensorCfg
The system uses a configuration-instance pattern:
*   **`SensorCfg`**: A dataclass containing parameters (e.g., resolution, patterns, attachment points). It implements `build()` to instantiate the sensor and `edit_spec()` to modify the MuJoCo `MjSpec` [src/mjlab/sensor/sensor.py:22-36]().
*   **`Sensor`**: The base class for all sensor instances. It manages per-step data caching to ensure expensive computations (like raycasting or camera rendering) only happen once per simulation step [src/mjlab/sensor/sensor.py:38-55]().

### Data Flow and Caching
Sensors implement a "write-forward-read" pattern integrated with the `Simulation` and `Scene` classes.
1.  **`initialize()`**: Called after model compilation to cache MuJoCo indices and allocate GPU buffers [src/mjlab/sensor/sensor.py:75-93]().
2.  **`update()`**: Called after a simulation step to invalidate the internal cache [src/mjlab/sensor/sensor.py:141-151]().
3.  **`data` property**: When accessed, it calls the internal `_compute_data()` method only if the cache is invalid, returning structured tensors [src/mjlab/sensor/sensor.py:96-111]().

**Sensor Data Flow Diagram**
```mermaid
graph TD
    subgraph "Simulation_Loop"
        SIM_STEP["Simulation.step()"] --> SENSE["Simulation.sense()"]
        SENSE --> SENSOR_UPD["Sensor.update()"]
        SENSOR_UPD --> INV_CACHE["_cache_valid = False"]
    end

    subgraph "Observation_Access"
        MDP["MDP Observation Function"] --> DATA_PROP["Sensor.data"]
        DATA_PROP --> CHECK_CACHE{Cache Valid?}
        CHECK_CACHE -- "No" --> COMPUTE["Sensor._compute_data()"]
        COMPUTE --> VAL_CACHE["_cache_valid = True"]
        CHECK_CACHE -- "Yes" --> RETURN["Return _cached_data"]
        VAL_CACHE --> RETURN
    end
```
Sources: [src/mjlab/sensor/sensor.py:38-151](), [src/mjlab/sensor/sensor.py:96-111]()

## Sensor Types

### BuiltinSensor
Wraps standard MuJoCo sensors (e.g., accelerometers, gyros, joint sensors). It handles the mapping between the high-level `ObjRef` (referencing bodies, sites, or joints within an `Entity`) and the internal MuJoCo sensor array [src/mjlab/sensor/builtin_sensor.py:1-57]().

*   **`ObjRef`**: Specifies the target object and its entity namespace [src/mjlab/sensor/builtin_sensor.py:172-193]().
*   **Supported Types**: Includes `accelerometer`, `gyro`, `jointpos`, `force`, `rangefinder`, and more [src/mjlab/sensor/builtin_sensor.py:59-101]().

Sources: [src/mjlab/sensor/builtin_sensor.py:15-57](), [src/mjlab/sensor/builtin_sensor.py:196-212]()

### ContactSensor
Tracks collisions between a set of `primary` geoms/bodies and an optional `secondary` filter. It provides high-dimensional contact information including forces, normals, and air-time tracking [src/mjlab/sensor/contact_sensor.py:1-19]().

*   **Pattern Matching**: Uses regex to resolve groups of geoms (e.g., ".*_foot_collision") into tracking slots [src/mjlab/sensor/contact_sensor.py:69-89]().
*   **Reduction**: Can collapse multiple contacts on a single primary geom using `mindist`, `maxforce`, or `netforce` (summing all wrenches) [src/mjlab/sensor/contact_sensor.py:117-125]().
*   **Air-time Tracking**: Maintains accumulators for how long a primary has been in the air or in contact, essential for locomotion rewards [src/mjlab/sensor/contact_sensor.py:175-183]().

Sources: [src/mjlab/sensor/contact_sensor.py:91-159](), [src/mjlab/sensor/contact_sensor.py:186-210]()

### RayCastSensor
Provides BVH-accelerated raycasting using `mujoco_warp`. It supports various patterns for terrain scanning and obstacle detection [src/mjlab/sensor/raycast_sensor.py:1-8]().

*   **Patterns**:
    *   `GridPatternCfg`: Parallel rays in a 2D grid [src/mjlab/sensor/raycast_sensor.py:53-63]().
    *   `PinholeCameraPatternCfg`: Rays diverging from a point, matching camera optics [src/mjlab/sensor/raycast_sensor.py:103-118]().
    *   `RingPatternCfg`: Circular or LIDAR-like ray patterns [src/mjlab/sensor/raycast_sensor.py:228-243]().
*   **Alignment**: Rays can be aligned to the "base" (following robot tilt), "yaw" (fixed vertical, following heading), or "world" [src/mjlab/sensor/raycast_sensor.py:31-31]().

Sources: [src/mjlab/sensor/raycast_sensor.py:261-305](), [src/mjlab/sensor/raycast_sensor.py:316-339]()

### TerrainHeightSensor
A specialized `RayCastSensor` that calculates vertical clearance (`frame_z - hit_z`). It is optimized for height-map observations and supports reductions like `min` to find the closest terrain point per frame [src/mjlab/sensor/terrain_height_sensor.py:1-37]().

Sources: [src/mjlab/sensor/terrain_height_sensor.py:43-94]()

### CameraSensor
Handles RGB, Depth, and Segmentation rendering. It requires a `SensorContext` to manage the underlying `mujoco_warp` render context [src/mjlab/sensor/camera_sensor.py:1-13]().

*   **Data Types**: Supports `rgb` (uint8), `depth` (float32), and `segmentation` (int32 object IDs and types) [src/mjlab/sensor/camera_sensor.py:109-132]().
*   **Shared Context**: Multiple cameras share a single GPU render context via `SensorContext` for efficiency [src/mjlab/sensor/sensor_context.py:39-55]().

Sources: [src/mjlab/sensor/camera_sensor.py:25-95](), [src/mjlab/sensor/sensor_context.py:123-202]()

## System Architecture

The following diagram illustrates the relationship between the configuration classes and the runtime sensor entities.

**Entity Mapping: Configuration to Runtime**
```mermaid
graph LR
    subgraph "Configuration_Space"
        BCfg["BuiltinSensorCfg"]
        CCfg["ContactSensorCfg"]
        RCfg["RayCastSensorCfg"]
        CamCfg["CameraSensorCfg"]
    end

    subgraph "Runtime_Entity_Space"
        BS["BuiltinSensor"]
        CS["ContactSensor"]
        RS["RayCastSensor"]
        CamS["CameraSensor"]
        SCTX["SensorContext"]
    end

    BCfg -- "build()" --> BS
    CCfg -- "build()" --> CS
    RCfg -- "build()" --> RS
    CamCfg -- "build()" --> CamS

    RS -- "requires" --> SCTX
    CamS -- "requires" --> SCTX

    BS -- "reads" --> MJ_DATA["mujoco.MjData.sensordata"]
    CS -- "reads" --> MJ_DATA
    RS -- "uses" --> WP_BVH["warp.Bvh"]
    CamS -- "uses" --> MJW_RENDER["mjwarp.RenderContext"]
```
Sources: [src/mjlab/sensor/sensor.py:22-55](), [src/mjlab/sensor/sensor_context.py:39-87]()

## Integration with Scene and Simulation

Sensors are registered during `Scene` construction and initialized by the `Simulation`.

| Phase | Responsibility | Key Function |
| :--- | :--- | :--- |
| **Construction** | Sensors add themselves to the MuJoCo `MjSpec`. | `Sensor.edit_spec()` [src/mjlab/sensor/sensor.py:58-72]() |
| **Initialization** | Sensors find their IDs in the compiled `MjModel`. | `Sensor.initialize()` [src/mjlab/sensor/sensor.py:75-93]() |
| **Preparation** | Raycast sensors transform rays into world frame. | `SensorContext.prepare()` [src/mjlab/sensor/sensor_context.py:113-117]() |
| **Sensing** | Simulation executes MuJoCo/Warp sensing kernels. | `Simulation.sense()` [src/mjlab/sim/sim.py:127-130]() |
| **Post-processing** | Raycast hits are calculated; data is cached. | `SensorContext.finalize()` [src/mjlab/sensor/sensor_context.py:118-122]() |

Sources: [src/mjlab/sensor/sensor.py:57-93](), [src/mjlab/sensor/sensor_context.py:113-122]()

### Sensor Context Management
The `SensorContext` acts as a resource manager for GPU-heavy sensors. It coordinates the `mjwarp.RenderContext` and handles the unpacking of bit-packed RGB data into standard channels via `_unpack_rgb_kernel` [src/mjlab/sensor/sensor_context.py:19-33]().

**Sensor Context Resource Mapping**
```mermaid
graph TD
    SCTX["SensorContext"]
    MJW_RC["mjwarp.RenderContext"]
    WP_DEV["warp.Device"]

    SCTX --> MJW_RC
    SCTX --> WP_DEV

    subgraph "RayCast_Resources"
        RS["RayCastSensor"] --> SCTX
        RS --> PREP["prepare_rays()"]
        RS --> POST["postprocess_rays()"]
    end

    subgraph "Camera_Resources"
        CS["CameraSensor"] --> SCTX
        CS --> RGB["get_rgb()"]
        CS --> DEPTH["get_depth()"]
        CS --> SEG["get_segmentation()"]
    end
```
Sources: [src/mjlab/sensor/sensor_context.py:39-122](), [src/mjlab/sensor/sensor_context.py:123-230]()

---

