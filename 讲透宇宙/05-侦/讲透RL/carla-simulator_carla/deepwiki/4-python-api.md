<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 4 Python API · fetched 2026-11-13 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/index.md](Docs/index.md)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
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
- [mkdocs.yml](mkdocs.yml)

</details>



The Python API provides the primary interface for users to interact with the CARLA simulator. It exposes a comprehensive set of classes and methods that wrap the underlying C++ LibCarla Client library through Boost.Python bindings. This API enables users to control simulation parameters, spawn and manage actors, collect sensor data, and query world state from Python scripts.

This document covers the architecture, structure, and implementation of the Python API binding layer. For detailed technical documentation on specific subsystems, refer to the child pages listed below.

## Child Pages

*   **[Python API Architecture](#4.1)** — Detailed explanation of the Boost.Python binding architecture, the `BOOST_PYTHON_MODULE` structure, and how C++ memory management and types are exposed to Python.
*   **[API Reference](#4.2)** — Comprehensive reference for core classes: `Client`, `World`, `Actor`, `Vehicle`, `Walker`, `Map`, `Sensor`, and `Blueprint`.
*   **[Example Scripts](#4.3)** — Documentation of provided utility and demonstration scripts such as `manual_control.py`, `generate_traffic.py`, and `no_rendering_mode.py`.
*   **[Agent Framework](#4.4)** — Overview of the autonomous driving agent classes (`BasicAgent`, `BehaviorAgent`) used for high-level navigation and behavior simulation.

---

## Boost.Python Binding Architecture

The Python API is implemented as a Boost.Python module that creates Python bindings for selected C++ classes from LibCarla Client. This binding layer translates Python calls into C++ method invocations and handles data type conversions.

### Module Initialization Structure

```mermaid
graph TB
    subgraph "Python Space"
        USER["User Script<br/>my_simulation.py"]
        CARLA_MOD["carla module<br/>import carla"]
    end
    
    subgraph "Boost.Python Layer"
        MODULE["BOOST_PYTHON_MODULE(carla)<br/>PythonAPI.cpp:31"]
        EXPORT_FUNCS["Export Functions<br/>export_client()<br/>export_world()<br/>export_actor()..."]
    end
    
    subgraph "C++ Binding Implementations"
        CLIENT_PY["Client.cpp<br/>Boost.Python bindings"]
        WORLD_PY["World.cpp<br/>Boost.Python bindings"]
        ACTOR_PY["Actor.cpp<br/>Boost.Python bindings"]
        SENSOR_PY["Sensor.cpp<br/>Boost.Python bindings"]
    end
    
    subgraph "LibCarla Client (C++)"
        CPP_CLIENT["carla::client::Client"]
        CPP_WORLD["carla::client::World"]
        CPP_ACTOR["carla::client::Actor"]
        CPP_SENSOR["carla::client::Sensor"]
    end
    
    USER --> CARLA_MOD
    CARLA_MOD --> MODULE
    MODULE --> EXPORT_FUNCS
    EXPORT_FUNCS --> CLIENT_PY
    EXPORT_FUNCS --> WORLD_PY
    EXPORT_FUNCS --> ACTOR_PY
    EXPORT_FUNCS --> SENSOR_PY
    
    CLIENT_PY --> CPP_CLIENT
    WORLD_PY --> CPP_WORLD
    ACTOR_PY --> CPP_ACTOR
    SENSOR_PY --> CPP_SENSOR
```

**Sources:** [PythonAPI/carla/src/PythonAPI.cpp:1-58]()

The module initialization occurs in [PythonAPI/carla/src/PythonAPI.cpp:31]() where `BOOST_PYTHON_MODULE(carla)` defines the Python module entry point. This function calls a series of `export_*()` functions that register C++ classes and their methods with the Python interpreter.

For details, see [Python API Architecture](#4.1).

---

## API Documentation System

The Python API documentation is generated from YAML specification files that define the structure and docstrings for all exposed classes and methods. This ensures consistency between the source code and the reference.

### Documentation Generation Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        CLIENT_YML["client.yml<br/>Client & TM specs"]
        WORLD_YML["world.yml<br/>World & Settings"]
        ACTOR_YML["actor.yml<br/>Actor hierarchy"]
        SENSOR_YML["sensor.yml<br/>Sensor classes"]
        DATA_YML["sensor_data.yml<br/>SensorData types"]
        MAP_YML["map.yml<br/>Map & Waypoint"]
        CONTROL_YML["control.yml<br/>Control classes"]
    end
    
    subgraph "Generator Script"
        DOC_GEN["doc_gen.py<br/>Python script"]
        YAML_PARSER["yaml.safe_load()<br/>Parse YAML"]
        MD_GEN["MarkdownFile class<br/>Generate markdown"]
    end
    
    subgraph "Generated Output"
        API_MD["python_api.md<br/>Comprehensive reference"]
    end
    
    CLIENT_YML --> YAML_PARSER
    WORLD_YML --> YAML_PARSER
    ACTOR_YML --> YAML_PARSER
    SENSOR_YML --> YAML_PARSER
    DATA_YML --> YAML_PARSER
    MAP_YML --> YAML_PARSER
    CONTROL_YML --> YAML_PARSER
    
    YAML_PARSER --> DOC_GEN
    DOC_GEN --> MD_GEN
    MD_GEN --> API_MD
```

**Sources:** [PythonAPI/docs/doc_gen.py:1-658](), [PythonAPI/docs/client.yml:1-8](), [PythonAPI/docs/world.yml:1-8]()

The generator script [PythonAPI/docs/doc_gen.py]() processes files in `PythonAPI/docs/` to produce the final reference. Each YAML file defines `classes`, `methods`, `instance_variables`, and their corresponding `doc` strings.

For details, see [API Reference](#4.2).

---

## Core API Classes

The Python API exposes several primary classes for simulation control:

### Client and World
*   **`carla.Client`**: Connects to the server. Manages world loading and the recorder [PythonAPI/docs/client.yml:7-344]().
*   **`carla.World`**: The main simulation object. Handles actor spawning, weather, and the simulation tick [PythonAPI/docs/world.yml:454-816]().
*   **`carla.WorldSettings`**: Configures `synchronous_mode`, `fixed_delta_seconds`, and rendering options [PythonAPI/docs/world.yml:107-236]().

### Actors and Blueprints
*   **`carla.Actor`**: Base class for all entities. Provides `get_transform()`, `set_location()`, and physics methods [PythonAPI/docs/actor.yml:5-199]().
*   **`carla.Vehicle`**: Extends Actor with driving controls like `apply_control()` and `set_autopilot()` [PythonAPI/docs/actor.yml:251-677]().
*   **`carla.BlueprintLibrary`**: A collection of `carla.ActorBlueprint` objects used to spawn specific models [PythonAPI/docs/blueprint.yml:337-371]().

### Sensors and Data
*   **`carla.Sensor`**: Actors that produce data. They use the `listen(callback)` method to stream data to Python [PythonAPI/docs/sensor.yml:33-62]().
*   **`carla.SensorData`**: Base class for all sensor outputs, such as `carla.Image` (Cameras), `carla.LidarMeasurement`, and `carla.GnssMeasurement` [PythonAPI/docs/sensor_data.yml:5-17]().

### Map and Navigation
*   **`carla.Map`**: Provides the road topology and OpenDRIVE information [PythonAPI/docs/map.yml:129-288]().
*   **`carla.Waypoint`**: Represents a specific point on a lane, allowing for navigation via `next(distance)` [PythonAPI/docs/map.yml:323-440]().

---

## API Usage Patterns

### Synchronous vs Asynchronous Mode
By default, CARLA runs in **Asynchronous mode**, where the server steps as fast as possible. In **Synchronous mode**, the client controls the simulation step using `world.tick()`. This is configured via `carla.WorldSettings` [PythonAPI/docs/world.yml:113-117]().

### Batch Commands
For high-performance operations (like spawning 100 vehicles), the API provides the `carla.command` module. Commands like `SpawnActor` or `DestroyActor` can be grouped and sent to the server in a single packet using `client.apply_batch()` [PythonAPI/docs/commands.yml:1-338](), [PythonAPI/docs/client.yml:38-61]().

### Example Scripts and Utilities
CARLA includes a suite of example scripts in the `PythonAPI/examples` directory to demonstrate these patterns. These include `manual_control.py` for human driving and `generate_traffic.py` for populating maps with NPC vehicles.

For details, see [Example Scripts](#4.3).

**Sources:** [Docs/python_api.md:1-100](), [PythonAPI/docs/client.yml:1-100](), [PythonAPI/docs/world.yml:1-100](), [PythonAPI/docs/actor.yml:1-100]()

---

