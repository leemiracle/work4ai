<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/contributing/roadmap.md](docs/contributing/roadmap.md)
- [docs/how-to/connect-to-comma.md](docs/how-to/connect-to-comma.md)
- [docs/how-to/replay-a-drive.md](docs/how-to/replay-a-drive.md)
- [docs/how-to/turn-the-speed-blue.md](docs/how-to/turn-the-speed-blue.md)
- [docs/index.md](docs/index.md)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



openpilot is an open-source advanced driver assistance system (ADAS) and operating system for robotics that upgrades the driving capabilities of over 300 supported vehicles [README.md:3-9](). Operating on commodity hardware platforms such as the **comma 3X** and **comma four** [README.md:41-45](), openpilot integrates perception, planning, control, and user interface layers into a robust, message-driven distributed architecture.

The system adheres to rigorous safety standards, incorporating ISO 26262 guidelines where safety-critical interventions are enforced by the **Panda** hardware interface [README.md:89-91](). 

For full details on vehicle compatibility, connector hardware, and feature progression across software releases, see [Supported Vehicles and Releases](#1.1). For details on build tools, Python virtual environments, and dependency management via `uv` and `pyproject.toml`, see [Project Configuration and Dependencies](#1.2).

Sources: [README.md:3-9](), [README.md:41-45](), [README.md:89-91]()

## Core Runtime Architecture

openpilot executes as a collection of concurrent native and Python processes coordinated by `manager.py`. Inter-process communication (IPC) relies on `msgq` for zero-copy shared memory and `cereal` (Cap'n Proto definitions) for serialization. 

The primary runtime daemons interact to consume sensor data, compute trajectories, and drive vehicle actuators.

```mermaid
graph TB
    subgraph HardwareLayer["Hardware & Ingestion"]
        pandad["PythonProcess: pandad<br/>selfdrive/pandad/"]
        camerad["NativeProcess: camerad<br/>system/camerad/"]
        sensord["PythonProcess: sensord<br/>system/sensord/"]
    end
    
    subgraph CoreLogic["Core Processing & State"]
        card["PythonProcess: card<br/>selfdrive/car/card.py"]
        selfdrived["PythonProcess: selfdrived<br/>selfdrive/selfdrived/selfdrived.py"]
        modeld["NativeProcess: modeld<br/>selfdrive/modeld/"]
        controlsd["PythonProcess: controlsd<br/>selfdrive/controls/controlsd.py"]
    end

    subgraph MessagingBus["Messaging Infrastructure"]
        SubMaster["messaging.SubMaster<br/>openpilot/cereal/messaging.py"]
        PubMaster["messaging.PubMaster<br/>openpilot/cereal/messaging.py"]
    end

    pandad -->|"can"| card
    card -->|"carState"| SubMaster
    camerad -->|"roadCameraState"| modeld
    modeld -->|"modelV2"| SubMaster
    SubMaster --> controlsd
    selfdrived -->|"selfdriveState"| SubMaster
    controlsd -->|"carControl"| PubMaster
    PubMaster --> card
    card -->|"sendcan"| pandad
```
*Figure 1: High-level process interaction and messaging data flow across openpilot daemons.*

Sources: [SConstruct:1-25](), [pyproject.toml:17-53]()

## Supported Vehicles and Releases

openpilot supports over 300 vehicle models across manufacturers such as Acura, Audi, Chevrolet, Ford, Honda, Hyundai, Kia, Lexus, and Toyota [README.md:8](), [docs/CARS.md:7](). Vehicle integration requires specific physical harnesses and connector types (e.g., OBD-C, Honda Nidec/Bosch connectors, VW J533) [docs/CARS.md:11-24](). 

The platform undergoes continuous evolution, introducing end-to-end driving models, advanced driver monitoring, and expanded vehicle support with each version release [RELEASES.md:1-25]().

For comprehensive vehicle tables, required hardware harnesses, and release notes, see [Supported Vehicles and Releases](#1.1).

Sources: [README.md:8](), [docs/CARS.md:7-24](), [RELEASES.md:1-25]()

## Project Configuration and Dependencies

The project is configured via `pyproject.toml` [pyproject.toml:1-10](), which specifies Python version constraints (`>= 3.12.3, < 3.13`) [pyproject.toml:3](), core dependencies like `pycapnp` [pyproject.toml:25]() and `numpy` [pyproject.toml:26](), and vendored native packages. Dependency resolution and virtual environment synchronization are managed using `uv` [tools/setup_dependencies.sh:107-128]().

Development tools such as `ruff` for linting, `codespell` for spellchecking, and pytest configurations are integrated into the build pipeline alongside the SCons build system [pyproject.toml:56-61](), [pyproject.toml:104-135]().

For step-by-step environment setup, tool configurations, and IDE settings, see [Project Configuration and Dependencies](#1.2).

Sources: [pyproject.toml:1-135](), [tools/setup_dependencies.sh:107-128]()

***

### Child Pages
* [Supported Vehicles and Releases](#1.1) — Document the vehicles supported by openpilot, hardware requirements, connector types, and release history.
* [Project Configuration and Dependencies](#1.2) — Explain pyproject.toml configuration, dependency management with uv, development tool configurations, and environment setup.

---

