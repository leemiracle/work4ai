<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 7 Sensors · fetched 2026-11-19 -->

# Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/sensors/__init__.py](genesis/engine/sensors/__init__.py)
- [genesis/engine/sensors/base_sensor.py](genesis/engine/sensors/base_sensor.py)
- [genesis/engine/sensors/camera.py](genesis/engine/sensors/camera.py)
- [genesis/engine/sensors/contact_force.py](genesis/engine/sensors/contact_force.py)
- [genesis/engine/sensors/imu.py](genesis/engine/sensors/imu.py)
- [genesis/engine/sensors/sensor_manager.py](genesis/engine/sensors/sensor_manager.py)
- [genesis/engine/sensors/temperature.py](genesis/engine/sensors/temperature.py)
- [genesis/options/sensors/__init__.py](genesis/options/sensors/__init__.py)
- [genesis/options/sensors/options.py](genesis/options/sensors/options.py)

</details>



The sensor framework in Genesis provides a high-performance, unified interface for gathering data from the simulation environment. It supports a wide range of modalities, including physical state sensors (IMU, contact, force), geometric sensors (Raycasters/Lidar), and visual sensors (Cameras).

The framework is designed for efficiency by batching updates for all sensors of the same type across multiple environments. Data is managed by the `SensorManager`, which maintains shared caches and handles asynchronous data retrieval with support for configurable delays and noise models.

---

### Sensor Architecture Overview

The sensor system is built upon a base `Sensor` class that uses a metadata-driven approach to manage shared state and batched computations. Sensors are automatically discovered at runtime based on the `SensorOptions` provided to the scene.

| Code Entity | Role |
| :--- | :--- |
| `gs.sensors.Sensor` | Base class for all sensors, defining the interface for `build()`, `reset()`, and `read()`. [genesis/engine/sensors/base_sensor.py:1-25]() |
| `gs.sensors.SensorManager` | Orchestrates all sensors in a `Scene`, managing shared caches and dispatching batch updates. [genesis/engine/sensors/sensor_manager.py:19-58]() |
| `gs.options.sensors.SensorOptions` | Pydantic-based configuration for sensor behavior (delay, jitter, history length). [genesis/options/sensors/options.py:69-95]() |
| `SharedSensorMetadata` | Stores data shared across all instances of a specific sensor type (e.g., ring buffer state). [genesis/engine/sensors/base_sensor.py:44-58]() |
| `SimpleSensorMetadata` | Per-class state for imperfection parameters (noise, bias, random walk, resolution). [genesis/engine/sensors/base_sensor.py:76-97]() |

#### System Entity Mapping: Sensors
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Sensor Instance"]
        M["Sensor Manager"]
        O["Sensor Configuration"]
        D["Sensor Data"]
    end

    subgraph "Code Entity Space"
        S_Class["genesis.engine.sensors.base_sensor.Sensor"]
        M_Class["genesis.engine.sensors.sensor_manager.SensorManager"]
        O_Class["genesis.options.sensors.options.SensorOptions"]
        D_Type["genesis.engine.sensors.base_sensor.DataT"]
    end

    S --> S_Class
    M --> M_Class
    O --> O_Class
    D --> D_Type

    M_Class -- "create_sensor" --> S_Class
    S_Class -- "uses" --> O_Class
    S_Class -- "read()" --> D_Type
```
Sources: [genesis/engine/sensors/base_sensor.py:1-25](), [genesis/options/sensors/options.py:69-95](), [genesis/engine/sensors/sensor_manager.py:19-58]()

---

### Physical Sensors

Physical sensors simulate analog and contact-based hardware attached to `RigidEntity` links. These sensors utilize specific mixins to handle common physical properties, such as `RigidSensorMixin` for physics-derived quantities and `KinematicSensorMixin` for purely kinematic outputs.

Available physical sensors include IMUs, contact force sensors, BVH-based raycasters, tactile sensors, and temperature grids. For detailed information on physical sensors, mixins, and sensor-specific solvers, see [Physical Sensors (IMU, Raycaster, Contact, Tactile, Proximity, Temperature)](#7.1).

Sources: [genesis/options/sensors/options.py:123-172](), [genesis/engine/sensors/imu.py:123-145](), [genesis/engine/sensors/contact_force.py:147-152]()

---

### Camera Sensor

Cameras in Genesis can be configured as sensors to provide visual observations integrated directly into the `SensorManager` pipeline. They support multiple rendering backends including Rasterizer, Raytracer, and BatchRenderer for massively parallel simulations.

For details on camera configurations, rendering backends, depth/segmentation/normal outputs, and point cloud generation, see [Camera Sensor](#7.2).

#### Sensor Data Flow
```mermaid
graph LR
    subgraph "Simulation"
        Solver["Rigid/Soft Solvers"]
    end

    subgraph "Sensor Pipeline"
        SM["SensorManager"]
        GTCache["_ground_truth_intermediate_cache"]
        Ring["TensorRingBuffer (Delay/History)"]
    end

    subgraph "Output"
        Read["sensor.read()"]
    end

    Solver -- "kernel_update" --> GTCache
    GTCache -- "rotate" --> Ring
    Ring -- "sample" --> Read
```
Sources: [genesis/engine/sensors/sensor_manager.py:19-58](), [genesis/engine/sensors/base_sensor.py:44-58]()

---

### Key Capabilities

| Feature | Description |
| :--- | :--- |
| **Lazy Discovery** | `SensorManager` automatically discovers sensor classes from the options class's generic parameters and sibling modules. [genesis/engine/sensors/sensor_manager.py:82-126]() |
| **Temporal Modeling** | Realistic modeling of hardware latency (`delay`) and timing instability (`jitter`) via ring buffers. [genesis/options/sensors/options.py:79-93](), [genesis/engine/sensors/base_sensor.py:44-58]() |
| **Hardware Imperfections** | Support for `noise`, `bias`, `random_walk`, and `resolution` (quantization) in `SimpleSensor`. [genesis/engine/sensors/base_sensor.py:76-97]() |
| **Debug Visualization** | Integrated debug drawing (e.g., ray lines or contact points) within the interactive viewer. [genesis/options/sensors/options.py:79-93]() |

Sources: [genesis/engine/sensors/sensor_manager.py:82-126](), [genesis/options/sensors/options.py:79-93](), [genesis/engine/sensors/base_sensor.py:76-97]()

---

