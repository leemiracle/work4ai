<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [pyproject.toml](pyproject.toml)
- [setup.sh](setup.sh)
- [test.sh](test.sh)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of OpenDBC's modular architecture, covering the build system, safety framework, CAN communication layer, and vehicle integration components. The architecture is designed to support safe vehicle control interfaces across multiple manufacturers while maintaining strict safety guarantees.

For detailed information about safety implementation, see [Safety Framework](#3). For manufacturer-specific implementations, see [Manufacturer Implementations](#6). For build system details, see [Build System and Dependencies](#2.1).

## Overview

OpenDBC is structured as a layered system with clear separation between build infrastructure, safety-critical components, communication protocols, and vehicle-specific implementations. The architecture emphasizes modularity, safety, and maintainability across a diverse ecosystem of vehicle manufacturers.

### System Layers

```mermaid
graph TB
    subgraph "Build & Test Infrastructure"
        CI["GitHub Actions CI/CD<br/>.github/workflows/tests.yml"]
        SCons["SCons Build System<br/>SConstruct"]
        TestSuite["Test Suite<br/>test.sh"]
    end
    
    subgraph "Safety Layer"
        SafetyHooks["Safety Hooks<br/>opendbc/safety/"]
        SafetyConfig["Safety Configuration<br/>vehicle-specific rules"]
        HardwareIntegration["Panda Integration<br/>hardware safety enforcement"]
    end
    
    subgraph "Communication Layer"  
        DBCFiles["DBC Database<br/>opendbc/dbc/"]
        CANParser["CANParser<br/>opendbc/can/parser.py"]
        CANPacker["CANPacker<br/>opendbc/can/packer.py"]
    end
    
    subgraph "Vehicle Integration Layer"
        CarInterfaceBase["CarInterfaceBase<br/>opendbc/car/interfaces.py"]
        CarState["CarState<br/>opendbc/car/car.capnp"]
        CarController["CarControllerBase<br/>opendbc/car/interfaces.py"]
        VehicleFingerprinting["Fingerprinting<br/>FW_VERSIONS"]
    end
    
    subgraph "Manufacturer Implementations"
        Toyota["Toyota<br/>opendbc/car/toyota/"]
        Ford["Ford<br/>opendbc/car/ford/"]
        GM["GM<br/>opendbc/car/gm/"]
        Tesla["Tesla<br/>opendbc/car/tesla/"]
    end
    
    CI --> SCons
    SCons --> TestSuite
    TestSuite --> SafetyHooks
    
    SafetyHooks --> CANParser
    
    DBCFiles --> CANParser
    CANParser --> CarInterfaceBase
    
    CarInterfaceBase --> CarState
    CarInterfaceBase --> CarController
    VehicleFingerprinting --> CarInterfaceBase
    
    CarInterfaceBase --> Toyota
    CarInterfaceBase --> Ford  
    CarInterfaceBase --> GM
    CarInterfaceBase --> Tesla
```

Sources: [opendbc/car/interfaces.py:80-116](), [README.md:69-74](), [.github/workflows/tests.yml:1-10]()

## Core Components

### Build System Architecture

The build system uses SCons for cross-platform compilation and specialized handling for safety-critical code validation. Dependency management is handled via `pyproject.toml` and `uv.lock`. For details, see [Build System and Dependencies](#2.1).

```mermaid
graph LR
    subgraph "Dependency Management"
        PyProject["pyproject.toml<br/>Project Metadata"]
        UVLock["uv.lock<br/>Pinned Dependencies"]
        SetupScript["setup.sh<br/>Environment Setup"]
    end
    
    subgraph "CI Pipeline"
        TestSh["test.sh<br/>Main Entrypoint"]
        SafetyTests["safety_tests<br/>C safety logic"]
        CarDiff["car_diff<br/>Regression tracking"]
        TestModels["test_models<br/>openpilot integration"]
    end
    
    subgraph "Tools"
        Ruff["Ruff<br/>Linting"]
        Lefthook["Lefthook<br/>Git Hooks"]
    end
    
    PyProject --> SetupScript
    UVLock --> SetupScript
    SetupScript --> TestSh
    TestSh --> SafetyTests
    TestSh --> CarDiff
    TestSh --> TestModels
    Lefthook --> TestSh
```

Sources: [pyproject.toml:1-50](), [test.sh:1-18](), [setup.sh:1-22](), [.github/workflows/tests.yml:9-119]()

### CAN Data Processing Pipeline

The CAN communication layer provides high-performance message parsing and packing. While previously C++ based, the system has evolved towards a self-contained Python API. For details, see [CAN Communication and DBC Processing](#2.2).

```mermaid
graph TB
    subgraph "DBC Source"
        DBCFiles["DBC Files<br/>opendbc/dbc/*.dbc"]
    end
    
    subgraph "Processing Core"
        CANParser["CANParser<br/>parser.py"]
        CANPacker["CANPacker<br/>packer.py"]
    end
    
    subgraph "Data Structures"
        RawCAN["Raw CAN Data<br/>CanData (List)"]
        CarStateStruct["CarState Struct<br/>car.capnp"]
        CarControlStruct["CarControl Struct<br/>car.capnp"]
    end
    
    DBCFiles --> CANParser
    DBCFiles --> CANPacker
    
    RawCAN --> CANParser
    CANParser --> CarStateStruct
    
    CarControlStruct --> CANPacker
    CANPacker --> RawCAN
```

Sources: [opendbc/car/car.capnp:155-220](), [opendbc/car/interfaces.py:18-21](), [opendbc/car/can_definitions.py:13-14]()

### Car Interface Architecture

The car interface system provides a standardized abstraction layer for vehicle integration across different manufacturers via `CarInterfaceBase`.

| Class / Struct | Code Entity | Purpose |
|-----------|-------------|---------|
| **CarInterfaceBase** | `CarInterfaceBase` | Abstract base class for all vehicle interfaces [opendbc/car/interfaces.py:95]() |
| **RadarInterfaceBase** | `RadarInterfaceBase` | Abstract base class for radar data processing [opendbc/car/interfaces.py:80]() |
| **CarParams** | `structs.CarParams` | Static vehicle parameters (mass, wheelbase, etc.) [opendbc/car/interfaces.py:131]() |
| **CarState** | `structs.CarState` | Dynamic vehicle state (speed, steering angle, etc.) [opendbc/car/car.capnp:155]() |
| **CarControl** | `structs.CarControl` | Control commands (actuators, cruise settings) [opendbc/car/interfaces.py:114]() |

Sources: [opendbc/car/interfaces.py:80-155](), [opendbc/car/car.capnp:155-220]()

## Integration Points

### Vehicle Fingerprinting System

Vehicle identification occurs through multiple mechanisms to ensure accurate vehicle detection and appropriate safety parameter selection. Identification is primarily driven by `FW_VERSIONS` databases for ECU firmware identification.

*   **ECU Firmware:** Identification via UDS queries and `CarFw` structs. [opendbc/car/interfaces.py:131]()
*   **Platform Config:** Parameters like `mass`, `wheelbase`, and `steerRatio` are loaded from `PLATFORMS` configs. [opendbc/car/interfaces.py:135-143]()
*   **Safety Config:** Safety models (e.g., `SafetyModel.gm`) and flags are assigned during initialization. [opendbc/car/gm/interface.py:88-96]()

Sources: [opendbc/car/interfaces.py:130-155](), [opendbc/car/gm/interface.py:88-100]()

### Lateral Tuning Data

Vehicle-specific lateral control parameters are managed through a set of TOML files located in the `torque_data/` directory, accessed via `get_torque_params`.

*   **params.toml:** Standard parameters for vehicle models. [opendbc/car/interfaces.py:28-53]()
*   **override.toml:** Model-specific exceptions or overrides. [opendbc/car/interfaces.py:29-55]()
*   **substitute.toml:** Mapping for models that share parameters with others. [opendbc/car/interfaces.py:30-51]()

Sources: [opendbc/car/interfaces.py:28-75]()

### Manufacturer Integration Pattern

Each manufacturer follows a standardized pattern for integration. The standard port structure in `opendbc/car/<brand>/` includes:

*   `interface.py`: High-level class for interfacing with the car (e.g., `gm/interface.py`). [opendbc/car/gm/interface.py:23]()
*   `carstate.py`: Parses relevant information from the CAN stream. [opendbc/car/gm/interface.py:8]()
*   `carcontroller.py`: Outputs CAN messages to control the car. [opendbc/car/gm/interface.py:7]()
*   `radar_interface.py`: Parses radar-specific CAN messages. [opendbc/car/gm/interface.py:9]()

Sources: [opendbc/car/gm/interface.py:1-26](), [README.md:89-101]()

---

