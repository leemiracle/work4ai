<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 6 Sensor Framework · fetched 2026-11-12 -->

# Sensor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/sensors/base_sensor.py
- genesis/engine/sensors/camera.py
- genesis/engine/sensors/contact_force.py
- genesis/engine/sensors/imu.py
- genesis/engine/sensors/kinematic_tactile.py
- genesis/engine/sensors/raycaster.py
- genesis/engine/sensors/sensor_manager.py
- genesis/engine/sensors/temperature.py
- genesis/options/sensors/options.py

</details>





## Purpose and Scope

The Sensor Framework provides a unified system for measuring simulation state with realistic noise and delay characteristics. It supports proprioceptive sensors (IMU), exteroceptive sensors (contact, force, raycasting), rendering-based vision cameras, and specialized tactile/temperature probes, enabling realistic robotics and embodied AI applications.

For entity state queries without sensor characteristics, see [State Queries and Control](#4.4). For detailed technical specifications, refer to the child pages:
- [Sensor Architecture and Manager](#6.1) — Explain the `SensorManager`, sensor lifecycle, registration pattern, options schema, and shared metadata system.
- [Rigid Sensors](#6.2) — Document IMU (accelerometer, gyroscope, magnetometer), Contact, ContactForce, temperature, and probe sensors.
- [Raycaster and Vision Sensors](#6.3) — Explain `RaycasterSensor`, DepthCamera/LiDAR, ray casting patterns, and BVH integration for geometric queries.
- [Tactile Sensors](#6.4) — Document kinematic and point-cloud tactile sensors, surface distance probes, and their example workflows.
- [Sensor Noise and Delay Modeling](#6.5) — Detail the noise pipeline (bias, random walk, white noise, resolution quantization), delay implementation via ring buffers, and jitter.

Sources: [genesis/engine/sensors/base_sensor.py:1-150](), [genesis/engine/sensors/sensor_manager.py:1-79]()

## Architecture Overview

The sensor framework is built around three core components: `SensorManager` coordinates all sensors, individual `Sensor` subclasses implement measurement logic, and `SharedSensorMetadata` stores per-type shared data for efficient batch processing [genesis/engine/sensors/base_sensor.py:44-59](), [genesis/engine/sensors/sensor_manager.py:19-59]().

### Core Components Diagram

```mermaid
graph TB
    subgraph "User Interface"
        SceneAPI["scene.add_sensor(options)"]
        SensorRead["sensor.read()"]
        SensorReadGT["sensor.read_ground_truth()"]
    end
    
    subgraph "SensorManager"
        CreateSensor["create_sensor(sensor_options)"]
        Build["build()"]
        Step["step()"]
        ResetManager["reset(envs_idx)"]
        
        SensorsByType["_sensors_by_type:<br/>dict[Type[Sensor], list[Sensor]]"]
        SensorsMetadata["_sensors_metadata:<br/>dict[Type[Sensor], SharedSensorMetadata]"]
        GroundTruthCache["_ground_truth_intermediate_cache:<br/>dict[dtype, Tensor]"]
        MeasuredCache["_intermediate_cache:<br/>dict[dtype, Tensor]"]
        TimelineRing["_ground_truth_timeline_ring:<br/>dict[dtype, TensorRingBuffer]"]
    end
    
    subgraph "Sensor Registration"
        LazyDiscovery["_resolve_sensor_cls(options_cls)"]
        SensorTypesMap["SensorManager.SENSOR_TYPES_MAP"]
    end
    
    subgraph "Sensor Base Classes"
        Sensor["Sensor[OptionsT, ContextT, MetadataT]"]
        SharedSensorMetadata["SharedSensorMetadata"]
        SharedSensorContext["SharedSensorContext"]
        
        SensorMethods["_update_shared_cache()<br/>_get_cache_dtype()<br/>_get_return_format()"]
    end
    
    subgraph "Concrete Sensors"
        IMUSensor["IMUSensor"]
        ContactSensor["ContactSensor"]
        ContactForceSensor["ContactForceSensor"]
        RaycasterSensor["RaycasterSensor"]
        DepthCameraSensor["DepthCameraSensor"]
        KinematicTaxel["KinematicTaxel"]
        TemperatureGridSensor["TemperatureGridSensor"]
    end
    
    SceneAPI --> CreateSensor
    CreateSensor --> LazyDiscovery
    LazyDiscovery --> SensorTypesMap
    SensorTypesMap --> Sensor
    
    Build --> SensorsByType
    Build --> SensorsMetadata
    Build --> GroundTruthCache
    Build --> MeasuredCache
    
    Step --> GroundTruthCache
    Step --> MeasuredCache
    
    SensorRead --> MeasuredCache
    SensorReadGT --> GroundTruthCache
    
    Sensor --> SensorMethods
    Sensor --> SharedSensorMetadata
    Sensor --> SharedSensorContext
    
    IMUSensor --> Sensor
    ContactSensor --> Sensor
    ContactForceSensor --> Sensor
    RaycasterSensor --> Sensor
    DepthCameraSensor --> Sensor
    KinematicTaxel --> Sensor
    TemperatureGridSensor --> Sensor
```

Sources: [genesis/engine/sensors/sensor_manager.py:19-79](), [genesis/engine/sensors/base_sensor.py:44-150]()

### Registration Pattern

Sensors use a lazy discovery pattern. When `scene.add_sensor(options)` is called, the `SensorManager` resolves the corresponding sensor class by inspecting the generic parameters of the `SensorOptions` subclass [genesis/engine/sensors/sensor_manager.py:60-110]().

```python
class FakeSensorOptions(SensorOptions["FakeSensor"]):
    pass

class FakeSensor(Sensor[FakeSensorOptions, None, FakeSensorMetadata]):
    ...
```

The manager automatically discovers sensor classes from sibling modules of the options package to populate `SensorManager.SENSOR_TYPES_MAP` [genesis/engine/sensors/sensor_manager.py:82-126]().

For details, see [Sensor Architecture and Manager](#6.1).

Sources: [genesis/engine/sensors/sensor_manager.py:82-126]()

## Sensor Types

Genesis organizes sensors into several functional categories to handle diverse measurement tasks:

- **Rigid Sensors**: Includes `IMUSensor` for 9-axis inertial measurement, `ContactSensor` for boolean collision status, and `ContactForceSensor` for vector contact forces. For details, see [Rigid Sensors](#6.2).
- **Raycaster and Vision Sensors**: Includes `RaycasterSensor` for BVH-accelerated line/shape casting and `DepthCameraSensor` / camera options supporting Rasterizer, Raytracer, and BatchRenderer backends [genesis/engine/sensors/camera.py:1-45](), [genesis/options/sensors/options.py:1-45](). For details, see [Raycaster and Vision Sensors](#6.3).
- **Tactile Sensors**: Includes kinematic and point-cloud tactile taxels (`KinematicTaxel`), surface distance probes, and contact deformation models. For details, see [Tactile Sensors](#6.4).
- **Temperature Sensors**: Includes volumetric grids (`TemperatureGridSensor`) modeling thermal diffusion and contact heat generation. For details, see [Rigid Sensors](#6.2).

Sources: [genesis/engine/sensors/camera.py:1-45](), [genesis/options/sensors/options.py:1-45]()

## Sensor Noise and Delay Modeling

The framework implements a configurable hardware imperfection pipeline handled via `SimpleSensorMetadata` and `SensorOptions` [genesis/options/sensors/options.py:70-120](), [genesis/engine/sensors/base_sensor.py:76-97]().

### Noise Components

| Component | Class Property | Effect |
|-----------|----------------|--------|
| **Bias** | `metadata.bias` | Constant additive offset. |
| **Random Walk** | `metadata.random_walk` | Accumulated drift over time. |
| **White Noise** | `metadata.noise` | Random perturbation per step. |
| **Resolution** | `metadata.resolution` | Quantization to discrete steps. |
| **Delay** | `metadata.delays_ts` | Timesteps of history to read from. |
| **Jitter** | `metadata.jitter_ts` | Random variation in the delay amount. |

For details on buffer rings and stochastic noise generation, see [Sensor Noise and Delay Modeling](#6.5).

Sources: [genesis/engine/sensors/base_sensor.py:76-97](), [genesis/options/sensors/options.py:70-120]()

## Further Reading

For deep technical details, refer to the child pages:
- [Sensor Architecture and Manager](#6.1)
- [Rigid Sensors](#6.2)
- [Raycaster and Vision Sensors](#6.3)
- [Tactile Sensors](#6.4)
- [Sensor Noise and Delay Modeling](#6.5)

Sources: [genesis/engine/sensors/base_sensor.py:1-150](), [genesis/engine/sensors/sensor_manager.py:1-79]()

---

