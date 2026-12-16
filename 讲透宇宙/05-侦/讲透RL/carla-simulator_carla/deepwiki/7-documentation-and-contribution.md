<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 7 Documentation and Contribution · fetched 2026-11-13 -->

# Documentation and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [Jenkinsfile](Jenkinsfile)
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
- [Util/CARLA.sublime-project](Util/CARLA.sublime-project)

</details>



This page provides an overview of CARLA's documentation infrastructure and contribution processes. It introduces the MkDocs-based documentation system used to generate the project's documentation and outlines the workflow for contributing code, documentation, and assets to CARLA.

For detailed information, see the subsections:
- **[Documentation System](#7.1)** — MkDocs structure, building documentation, and the `doc_gen.py` API reference generation system.
- **[Development Workflow](#7.2)** — Git workflow, CI/CD pipelines (Jenkins and GitHub Actions), and testing procedures.
- **[Coding Standards](#7.3)** — C++ and Python coding conventions, formatting requirements, and best practices.

---

## Documentation System

CARLA's documentation is built using **MkDocs** with the Material theme. The documentation sources are maintained as Markdown files in the `Docs/` directory and automatically deployed to Read the Docs.

### API Reference Generation
A unique aspect of CARLA's documentation is the automated generation of the Python API reference. Since the Python API is a wrapper around the C++ `libcarla` using Boost.Python, the documentation is synchronized using a generator script.

**API Documentation Data Flow**

```mermaid
graph TD
    subgraph "Source Definitions"
        YML["YAML Definitions<br/>PythonAPI/docs/*.yml"]
        SNIP["Code Snippets<br/>doc_gen_snipets.py"]
    end
    
    subgraph "Processing"
        GEN["doc_gen.py<br/>MarkdownFile Class"]
        VAL["YamlFile.validate()"]
    end
    
    subgraph "Output"
        REF_MD["Docs/python_api.md"]
        HTML["MkDocs Build<br/>Static Site"]
    end
    
    YML --> VAL
    VAL --> GEN
    SNIP --> GEN
    GEN --> REF_MD
    REF_MD --> HTML
```

The `doc_gen.py` script utilizes the `MarkdownFile` class to programmatically construct the reference [PythonAPI/docs/doc_gen.py:34-107](). It processes various YAML files (e.g., `actor.yml`, `sensor.yml`, `world.yml`) to ensure the documentation matches the exposed C++ entities [PythonAPI/docs/doc_gen.py:156-215]().

For detailed information on the documentation system and how to run the generator, see **[Documentation System](#7.1)**.

Sources: [PythonAPI/docs/doc_gen.py:1-215](), [Docs/python_api.md:1-50](), [PythonAPI/docs/actor.yml:1-50]()

---

## Contributing to CARLA

Contributing to CARLA involves submitting code, documentation, or assets through GitHub pull requests. The project follows a structured development workflow with continuous integration.

### Continuous Integration (CI/CD)
CARLA uses a multi-stage Jenkins pipeline to validate contributions. The pipeline automates the configuration and building of both the Python API and the Unreal Engine project.

**CI Pipeline Build Targets**

```mermaid
flowchart LR
    subgraph "Jenkins Pipeline"
        CONF["Stage: Configure<br/>cmake -G Ninja"]
        PY_B["Stage: Build Python API<br/>target: package"]
        UE_B["Stage: Build CARLA<br/>target: carla-unreal"]
        PKG["Stage: Package<br/>target: package"]
    end

    CONF --> PY_B
    PY_B --> UE_B
    UE_B --> PKG
```

The `Jenkinsfile` defines these stages, utilizing `CMake` to target specific build outputs like the Python "package" or the "carla-unreal" executable [Jenkinsfile:1-36]().

### Development Branches
- `ue5-dev`: The primary branch for active development on the Unreal Engine 5.5 platform.
- `master`: Stable releases.

For comprehensive information on the pull request workflow and CI/CD, see **[Development Workflow](#7.2)**.

Sources: [Jenkinsfile:1-36](), [PythonAPI/docs/client.yml:46-61]()

---

## Coding Standards

To maintain a high-quality codebase, CARLA enforces strict coding standards for both C++ and Python.

### Core Entities and Namespaces
The project is organized into several key areas, with specific naming conventions for classes and methods exposed to the API.

| Category | Key Code Entities | Role |
|----------|-------------------|------|
| **Simulation** | `carla.World`, `carla.Client` | Manage simulation state and RPC connection [PythonAPI/docs/client.yml:7-10]() |
| **Actors** | `carla.Actor`, `carla.Vehicle` | Entities within the simulation [PythonAPI/docs/actor.yml:5-8]() |
| **Control** | `VehicleControl`, `VehicleAckermannControl` | User/AI input structures [PythonAPI/docs/control.yml:6-92]() |
| **Sensors** | `carla.Sensor`, `carla.Image` | Data acquisition and serialization [PythonAPI/docs/sensor_data.yml:5-90]() |

### Code Style Best Practices
1. **Dunder Methods**: Python API classes should implement standard dunder methods (e.g., `__init__`, `__str__`, `__eq__`) to ensure a "Pythonic" interface [PythonAPI/docs/geom.yml:20-87]().
2. **Deterministic Logic**: Features like `deterministic_ragdolls` are preferred in the core to ensure simulation repeatability [PythonAPI/docs/world.yml:141-146]().
3. **Resource Management**: Actors should be explicitly managed using the `destroy()` method [PythonAPI/docs/actor.yml:94-99]().

For the full set of naming conventions and style requirements, see **[Coding Standards](#7.3)**.

Sources: [PythonAPI/docs/control.yml:1-152](), [PythonAPI/docs/world.yml:107-158](), [PythonAPI/docs/geom.yml:4-87]()

---

## Release Management

CARLA releases are coordinated with content updates. Because simulation assets (maps and vehicles) are large, they are versioned separately from the source code.

### Content Versioning
The `ContentVersions.txt` file is the source of truth for which asset package is compatible with a specific code version. This system allows the build scripts to download the correct assets from cloud storage during the setup process.

### Changelog and Versioning
Version history and breaking changes are tracked in `CHANGELOG.md`. Significant milestones, such as the migration to Unreal Engine 5 and the introduction of the `carla-ros2-native` library, are documented there to assist contributors in understanding the project's evolution.

Sources: [CHANGELOG.md:1-62](), [Util/ContentVersions.txt:1-42]()

---

