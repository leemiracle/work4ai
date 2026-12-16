<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 5 Sensors and Data · fetched 2026-11-13 -->

# Sensors and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [LibCarla/source/carla/streaming/detail/Stream.h](LibCarla/source/carla/streaming/detail/Stream.h)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.cpp](LibCarla/source/carla/streaming/detail/StreamStateBase.cpp)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.h](LibCarla/source/carla/streaming/detail/StreamStateBase.h)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)

</details>



CARLA sensors are actors that retrieve simulation data at regular intervals or when triggered by events. Sensors inherit from `carla.Sensor` (a subclass of `carla.Actor`) and produce data objects derived from `carla.SensorData`. The sensor system uses an asynchronous streaming architecture to deliver high-bandwidth data (images, point clouds) without blocking simulation ticks.

## Sensor Architecture

Sensors are spawned as child actors attached to parent actors (typically vehicles) using `carla.World.spawn_actor()` with `attach_to` and `attachment_type` parameters. The attachment type determines position update behavior relative to the parent.

### Core Components

**Server-Side (Unreal Engine):**
- `ASensor` — Base C++ class for all sensor actors.
- `ASceneCaptureCamera` — Camera sensor base implementation.
- `ARayCastLidar` — Raycasting LIDAR implementation.
- `carla::sensor::s11n` — Serialization namespace containing sensor-specific serializers.
- `FWorldObserver` — Broadcasts serialized sensor data to clients.
- `carla::streaming::Server` — Manages TCP streaming connections [[LibCarla/source/carla/streaming/detail/Stream.h:1-50]]().

**Client-Side (LibCarla):**
- `carla::client::Sensor` — Client-side sensor handle.
- `carla::streaming::Client` — Asynchronous data receiver with worker threads [[PythonAPI/docs/client.yml:29-34]]().
- `carla.SensorData` — Base class for all sensor measurements [[PythonAPI/docs/sensor_data.yml:5-33]]().
- User-provided callback functions — Invoked with deserialized `SensorData` objects via `listen()`.

### Sensor Data Flow Architecture

The following diagram bridges the high-level data flow with the internal code entities responsible for serialization and transport.

```mermaid
graph TB
    subgraph UnrealEngine["Unreal Engine (Server Space)"]
        ASensor["ASensor (C++)"]
        ASceneCaptureCamera["ASceneCaptureCamera"]
        ARayCastLidar["ARayCastLidar"]
        
        ASensor --> ASceneCaptureCamera
        ASensor --> ARayCastLidar
    end
    
    subgraph ServerProcessing["Server-Side Data Pipeline"]
        RawData["Raw Sensor Data"]
        ImageSerializer["s11n::ImageSerializer"]
        LidarSerializer["s11n::LidarSerializer"]
        StreamingServer["carla::streaming::Server"]
        
        ASceneCaptureCamera --> RawData
        ARayCastLidar --> RawData
        RawData --> ImageSerializer
        RawData --> LidarSerializer
        ImageSerializer --> StreamingServer
        LidarSerializer --> StreamingServer
    end
    
    subgraph ClientSide["Client-Side (LibCarla / Python API)"]
        StreamingClient["carla::streaming::Client"]
        SensorData["carla.SensorData (Python)"]
        UserCallback["User listen() Callback"]
        
        StreamingServer -->|"TCP Port 2001"| StreamingClient
        StreamingClient --> SensorData
        SensorData --> UserCallback
    end
```
Sources: [[PythonAPI/docs/sensor.yml:5-47]](), [[PythonAPI/docs/sensor_data.yml:5-17]](), [[Docs/ref_sensors.md:1-17]]()

### Sensor and Data Class Hierarchy

This diagram maps the Python API classes to their respective roles in the measurement system.

```mermaid
classDiagram
    class carla_Actor["carla.Actor"] {
        +int id
        +str type_id
        +dict attributes
    }
    class carla_Sensor["carla.Sensor"] {
        +listen(callback)
        +stop()
    }
    class carla_SensorData["carla.SensorData"] {
        +int frame
        +float timestamp
        +carla.Transform transform
    }
    class carla_Image["carla.Image"] {
        +int width
        +int height
        +bytes raw_data
        +save_to_disk(path)
    }

    carla_Actor <|-- carla_Sensor
    carla_SensorData <|-- carla_Image
    carla_SensorData <|-- carla_LidarMeasurement["carla.LidarMeasurement"]
    carla_SensorData <|-- carla_GnssMeasurement["carla.GnssMeasurement"]
    carla_SensorData <|-- carla_CollisionEvent["carla.CollisionEvent"]
```
Sources: [[PythonAPI/docs/actor.yml:5-50]](), [[PythonAPI/docs/sensor_data.yml:5-109]](), [[Docs/ref_sensors.md:22-41]]()

## Sensor Operation Modes

Sensors are categorized by how they generate data. For deep technical details on the underlying framework, see [Sensor Framework](#5.1).

### Tick-Based Sensors
These sensors capture data every simulation frame or at a fixed interval defined by the `sensor_tick` attribute [[Docs/ref_sensors.md:80]]().
- **Cameras**: RGB, Depth, Semantic/Instance Segmentation [[Docs/ref_sensors.md:45-112]]().
- **Scanning**: LIDAR (Raycast and Semantic), Radar [[Docs/ref_sensors.md:10-12]]().
- **Navigation**: GNSS, IMU [[Docs/ref_sensors.md:113-132]]().

### Event-Based Sensors
These sensors trigger only when a specific physical event occurs in the Unreal Engine world.
- **Collision Detector**: Fires `carla.CollisionEvent` on impact [[Docs/ref_sensors.md:22-41]]().
- **Lane Invasion**: Fires `carla.LaneInvasionEvent` when crossing road markings [[PythonAPI/docs/sensor_data.yml:13]]().
- **Obstacle Detector**: Fires `carla.ObstacleDetectionEvent` when objects enter a detection frustum [[PythonAPI/docs/sensor_data.yml:15]]().

## Data Types and Measurements

CARLA provides a wide array of measurement types. For a full catalog of attributes and configurations, see [Sensor Types](#5.2).

| Measurement Class | Primary Data | Source Sensor |
|-------------------|--------------|---------------|
| `carla.Image` | 32-bit BGRA pixels [[PythonAPI/docs/sensor_data.yml:108]]() | RGB, Depth, Semantic Cameras |
| `carla.LidarMeasurement` | Point Cloud (XYZI) | `sensor.lidar.ray_cast` |
| `carla.GnssMeasurement` | Lat/Lon/Alt [[Docs/ref_sensors.md:113]]() | `sensor.other.gnss` |
| `carla.IMUMeasurement` | Accel/Gyro/Compass | `sensor.other.imu` |
| `carla.CollisionEvent` | Normal Impulse [[Docs/ref_sensors.md:40]]() | `sensor.other.collision` |

## Data Serialization and Streaming

To maintain high performance, sensor data is serialized server-side using specialized serializers (e.g., `ImageSerializer`, `LidarSerializer`) and streamed via a dedicated TCP port (default 2001).

- **Serialization**: Converts Unreal Engine raw buffers into optimized formats like MsgPack or raw binary streams [[LibCarla/source/carla/streaming/detail/Stream.h:1-40]]().
- **Color Conversion**: The `carla.ColorConverter` class allows post-processing of raw image data into human-readable or machine-learning-ready formats like `LogarithmicDepth` or `CityScapesPalette` [[PythonAPI/docs/sensor_data.yml:35-53]]().

For implementation details on serializers and streaming protocols, see [Data Serialization and Streaming](#5.3).

## Coordinate System

All sensors use the Unreal Engine coordinate system:
- **X**: Forward
- **Y**: Right
- **Z**: Up
Coordinates are typically returned in local space relative to the sensor's parent [[Docs/ref_sensors.md:18-20]]().

Sources: [[Docs/ref_sensors.md:1-20]](), [[PythonAPI/docs/sensor_data.yml:1-34]](), [[LibCarla/source/carla/streaming/detail/Stream.h:1-50]]()

---

