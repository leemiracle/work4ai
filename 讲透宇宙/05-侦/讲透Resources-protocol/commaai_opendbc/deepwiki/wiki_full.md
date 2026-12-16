# Page: Introduction to OpenDBC

# Introduction to OpenDBC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [examples/joystick.py](examples/joystick.py)
- [examples/kbhit.py](examples/kbhit.py)
- [opendbc/can/tests/benchmark.py](opendbc/can/tests/benchmark.py)
- [opendbc/car/panda_runner.py](opendbc/car/panda_runner.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [pyproject.toml](pyproject.toml)
- [setup.sh](setup.sh)
- [test.sh](test.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page introduces the opendbc repository: what it is, what problems it solves, how its four subsystems are organized, and how to build and run it. It covers the repository layout and the role each module plays in the overall data flow.

For deeper coverage of individual subsystems, see:
- CAN parsing and DBC file mechanics: [CAN Communication and DBC Processing](#2.2)
- The safety firmware layer: [Safety Framework](#3)
- The per-brand car interface pattern: [Car Interface Architecture](#5)
- Manufacturer-specific implementations: [Manufacturer Implementations](#6)

---

## What is OpenDBC?

opendbc is a Python API and C firmware package for reading and controlling vehicles over CAN bus. Its primary goals are:

1. Provide machine-readable CAN signal definitions (DBC files) for vehicles from many manufacturers.
2. Provide a fast parser and packer for converting raw CAN bytes to/from named signals.
3. Provide a high-level Python API, organized per car brand, that abstracts raw CAN into structured vehicle state and actuation commands.
4. Provide C safety firmware, running on [panda](https://github.com/commaai/panda) hardware, that enforces limits on all outgoing CAN messages at the hardware level.

The project is the foundation on which [openpilot](https://github.com/commaai/openpilot) is built, but it is designed to be usable independently as a self-contained car API package [RELEASES.md:25-36]().

> **Target vehicles:** Any car with factory LKAS (Lane Keep Assist) and ACC (Adaptive Cruise Control) — broadly, most models since ~2016 [README.md:39-40]().

Sources: [README.md:1-42](), [RELEASES.md:25-36](), [pyproject.toml:1-17]()

---

## Repository Layout

The repository is structured into four primary modules under `opendbc/` [README.md:69-73]():

| Directory | Language | Role |
|---|---|---|
| `opendbc/dbc/` | DBC (text) | CAN signal definitions, one file per vehicle variant |
| `opendbc/can/` | Python | Parser and packer: raw CAN bytes ↔ named signal values |
| `opendbc/car/` | Python | High-level car API, one sub-package per brand |
| `opendbc/safety/` | C (MISRA C:2012) | Safety firmware that runs on panda hardware |

Additionally:
- `examples/` — standalone programs demonstrating state reading and actuation (e.g., `joystick.py`) [README.md:66-67]()
- `docs/` — generated `CARS.md` supported car list [README.md:46]()

Sources: [README.md:69-73](), [pyproject.toml:133-135]()

---

## Module Dependency Graph

**Diagram: opendbc Module Dependencies**

```mermaid
flowchart TD
    DBC["opendbc/dbc/\n(.dbc files)"]
    CAN["opendbc/can/\n(CANParser, CANPacker)"]
    CAR["opendbc/car/\n(carstate.py, carcontroller.py,\ninterface.py per brand)"]
    SAF["opendbc/safety/\n(safety.h, safety_*.h)"]

    PANDA["panda hardware"]
    OPENPILOT["commaai/openpilot"]

    DBC -->|"parsed by"| CAN
    DBC -->|"referenced by"| CAR
    CAN -->|"used by"| CAR
    CAR -->|"consumed by"| OPENPILOT
    SAF -->|"flashed to"| PANDA
    PANDA -->|"raw CAN packets"| CAN
    SAF -->|"enforces safety for"| OPENPILOT
```

Sources: [README.md:69-73](), [.github/workflows/tests.yml:106-119]()

---

## The Four Subsystems

### 1. `opendbc/dbc/` — CAN Signal Definitions

DBC files encode information needed to understand vehicle CAN bus traffic in a human-readable way [opendbc/dbc/README.md:1-4](). Each entry specifies the message ID, byte layout, scaling factor, offset, and unit for signals.

Example signal definition:
```
SG_ VEHICLE_SPEED : 7|15@0+ (0.01,0) [0|250] "kph" PCM
```

The `opendbc/dbc/` directory contains hundreds of files. The `generator/` subdirectory uses a preprocessor to create DBC files from brand-common and model-specific sources to reduce duplication [opendbc/dbc/README.md:16-18]().

Sources: [opendbc/dbc/README.md:1-49](), [README.md:70]()

### 2. `opendbc/can/` — CAN Parser and Packer

This module provides the layer for decoding and encoding CAN messages. Recent versions have moved to pure Python implementations [RELEASES.md:24]().

- `CANParser` — reads raw CAN frames and decodes them into named signal values using a loaded DBC file [opendbc/can/tests/benchmark.py:7]().
- `CANPacker` — takes named signal values and encodes them into raw CAN bytes for transmission [opendbc/can/tests/benchmark.py:8]().

Sources: [RELEASES.md:24](), [README.md:71](), [opendbc/can/tests/benchmark.py:1-40]()

### 3. `opendbc/car/` — High-Level Car API

This is the main Python library, organized into sub-packages per manufacturer (e.g., `opendbc/car/honda/`). Each brand follows a standard layout [README.md:93-101]():

| File | Key Entity | Responsibility |
|---|---|---|
| `carstate.py` | `CarState` | Parses CAN signals into a structured state |
| `carcontroller.py` | `CarController` | Converts commands into CAN messages |
| `interface.py` | `CarInterface` | High-level interface and parameter definitions |
| `values.py` | `CAR` (enum) | Enumerates supported car models |
| `fingerprints.py` | `FW_VERSIONS` | Database for identifying car models via ECU firmware |
| `<brand>can.py` | (helpers) | Python helpers to build CAN messages |

The module uses Cap'n Proto schemas and TOML files for structured data and tuning [pyproject.toml:133]().

Sources: [README.md:93-101](), [RELEASES.md:33-36](), [pyproject.toml:133]()

### 4. `opendbc/safety/` — Safety Firmware

The safety module is written in C and targets MISRA C:2012 compliance [README.md:133-142](). It runs on panda hardware and gates every CAN message.

The firmware starts in `SAFETY_SILENT` mode by default, forcing CAN buses to be silent until a specific safety mode is selected [README.md:135](). It supports `controls_allowed` semantics to block actuation messages based on internal state [README.md:137-138](). The codebase uses static analysis tools like `cppcheck` with MISRA addons to ensure safety [opendbc/safety/tests/misra/checkers.txt:8]().

Sources: [README.md:133-142](), [opendbc/safety/tests/misra/checkers.txt:1-10](), [pyproject.toml:135]()

---

## Data Flow Through the Stack

**Diagram: Vehicle CAN Data Flow (code entities)**

```mermaid
flowchart LR
    V["Vehicle ECUs\n(EPS, PCM, VSA)"]

    subgraph panda["panda hardware"]
        SAF["safety_rx_hook()\nsafety_tx_hook()\n(safety.h)"]
    end

    subgraph can_layer["opendbc/can/"]
        PARSER["CANParser"]
        PACKER["CANPacker"]
    end

    subgraph car_layer["opendbc/car/<brand>/"]
        CS["CarState.update()\n(carstate.py)"]
        CC["CarController.update()\n(carcontroller.py)"]
    end

    OP["openpilot / PandaRunner\n(CarControl struct)"]

    V -->|"raw CAN"| SAF
    SAF -->|"validated packets"| PARSER
    PARSER -->|"decoded signals"| CS
    CS -->|"CarState struct"| OP
    OP -->|"CarControl struct"| CC
    CC -->|"encoded signals"| PACKER
    PACKER -->|"CAN messages"| SAF
    SAF -->|"safety-checked messages"| V
```

Sources: [README.md:69-73](), [README.md:93-101](), [README.md:133-142](), [opendbc/car/panda_runner.py:42-53]()

---

## Fit Within the openpilot Ecosystem

opendbc is a critical dependency for [openpilot](https://github.com/commaai/openpilot). The CI workflow in [.github/workflows/tests.yml]() runs `test_models` by checking out openpilot and running its tests against the local opendbc repository [ .github/workflows/tests.yml:96-120]().

- **opendbc**: Provides the vehicle abstraction layer (DBCs, car-specific logic, safety).
- **openpilot**: Provides the high-level planning and perception.
- **panda**: Executes the safety firmware to ensure hardware-level protection.

Sources: [.github/workflows/tests.yml:96-119](), [README.md:141-142]()

---

## Getting Started

### Prerequisites

- Python 3.11 or 3.12 (3.13 is not supported due to `pycapnp`) [pyproject.toml:8]()
- `uv` for dependency management [setup.sh:10-21]()

### Build and Test

The `test.sh` script is the canonical entry point [test.sh:1-18](). It runs `uv lock` checks and triggers `lefthook` for linting and testing [test.sh:10-13]().

```bash
git clone https://github.com/commaai/opendbc.git
cd opendbc
./test.sh
```

To run steps individually:

```bash
pip3 install -e .[testing]         # install dependencies [README.md:60]
scons -j8                          # build components [README.md:61]
unittest-parallel                  # run tests [README.md:62]
lefthook run lint                  # run static analysis [README.md:63]
```

Sources: [README.md:49-64](), [test.sh:1-18](), [setup.sh:1-22]()

---

## CI Pipeline Overview

**Diagram: GitHub Actions CI Jobs**

```mermaid
flowchart TD
    PR["Pull Request / Push to master"]

    PR --> J1["tests job\n(./test.sh)\nLinux + macOS"]
    PR --> J2["safety_tests job\n(opendbc/safety/tests/test.sh)"]
    PR --> J3["mutation job\n(opendbc/safety/tests/mutation.py)"]
    PR --> J4["car_diff job\n(opendbc/car/tests/car_diff.py)"]
    PR --> J5["test_models job\n(openpilot test_models.py)"]

    J1 -->|"ruff + ty + unittest"| R1["lint + unit tests"]
    J2 -->|"safety tests"| R2["safety logic validation"]
    J3 -->|"mutation runner"| R3["safety hardening check"]
    J4 -->|"car diff"| R4["track car support changes"]
    J5 -->|"integration"| R5["openpilot compatibility"]
```

Sources: [.github/workflows/tests.yml:1-119](), [RELEASES.md:26-27]()

---

## Key Terms

| Term | Meaning |
|---|---|
| **DBC** | CAN Database file defining message and signal layouts [opendbc/dbc/README.md:1]() |
| **Fingerprinting** | Identifying car models via ECU firmware versions [README.md:97]() |
| **Safety Mode** | Firmware state on panda that gates CAN bus access [README.md:135]() |
| **controls_allowed** | Flag that enables/blocks actuation messages [README.md:137]() |
| **MISRA C** | Coding standards for safety-critical C code [README.md:141-142]() |
| **uv** | Fast Python package installer and resolver used in setup [setup.sh:10]() |
| **PandaRunner** | Context manager for interfacing with a physical panda [opendbc/car/panda_runner.py:10]() |

Sources: [README.md:133-142](), [opendbc/dbc/README.md:1-4](), [setup.sh:10](), [opendbc/car/panda_runner.py:10-53]()

---

# Page: System Architecture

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

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update-cars-docs.yml](.github/workflows/update-cars-docs.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [lefthook.yml](lefthook.yml)
- [opendbc/__init__.py](opendbc/__init__.py)
- [opendbc/can/__init__.py](opendbc/can/__init__.py)
- [opendbc/can/packer.py](opendbc/can/packer.py)
- [opendbc/can/parser.py](opendbc/can/parser.py)
- [opendbc/can/tests/__init__.py](opendbc/can/tests/__init__.py)
- [opendbc/can/tests/test_checksums.py](opendbc/can/tests/test_checksums.py)
- [opendbc/can/tests/test_dbc_exceptions.py](opendbc/can/tests/test_dbc_exceptions.py)
- [opendbc/can/tests/test_packer_parser.py](opendbc/can/tests/test_packer_parser.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/dbc/generator/chrysler/_stellantis_common_ram.py](opendbc/dbc/generator/chrysler/_stellantis_common_ram.py)
- [opendbc/dbc/generator/generator.py](opendbc/dbc/generator/generator.py)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [pyproject.toml](pyproject.toml)
- [setup.sh](setup.sh)
- [test.sh](test.sh)
- [uv.lock](uv.lock)

</details>



This page documents the build system, dependency management, and CI/CD infrastructure for `opendbc`. It covers how the project ensures code quality through static analysis, how the Python environment is managed, and the automated workflows that validate vehicle safety and interface logic.

---

## Overview

The `opendbc` repository utilizes a multi-layered approach to building and testing. While recent versions have transitioned core CAN parsing to pure Python, the system maintains rigorous standards through automated task runners and a complex CI pipeline.

1.  **Dependency Management**: Handled by `pyproject.toml` and locked via `uv`.
2.  **Environment Orchestration**: Managed by `setup.sh` and `test.sh`.
3.  **Task Running**: Local linting and testing are coordinated by `lefthook`.
4.  **CI/CD**: GitHub Actions workflows handle everything from unit tests to mutation testing and car interface regression checks.

Sources: [pyproject.toml:1-50](), [setup.sh:1-22](), [test.sh:1-18](), [lefthook.yml:1-30]()

---

## Dependency Management

### Python Environment and `uv`
The project requires Python `>=3.11,<3.13` [pyproject.toml:8](). Environment setup is automated via `setup.sh`, which installs the `uv` package manager if missing and synchronizes the virtual environment using `uv sync --all-extras --all-groups` [setup.sh:10-21]().

*   **`pyproject.toml`**: Defines metadata, runtime dependencies (`numpy`, `tqdm`, `pycapnp`, `pycryptodome`), and optional groups for testing and examples [pyproject.toml:1-37]().
*   **`uv.lock`**: Ensures reproducible builds by pinning specific versions and hashes of all dependencies [uv.lock:1-16]().

### External C Dependencies
While `CANParser` and `CANPacker` were recently rewritten in pure Python [RELEASES.md:24-24](), the safety testing framework still utilizes C components. These are managed through `cffi` for Python bindings and specialized tools like `cppcheck` (sourced via a direct URL in `dependency-groups`) [pyproject.toml:21](), [pyproject.toml:45-45]().

Sources: [pyproject.toml:1-50](), [setup.sh:1-22](), [uv.lock:1-16](), [RELEASES.md:24-24]()

---

## Local Workflow and Task Runner

The project uses `lefthook` to manage a suite of linting and testing tools. This ensures that the same checks run on a developer's machine as in the CI environment.

### The `test.sh` Entry Point
The canonical way to run all checks is `./test.sh`. This script:
1.  Sources `setup.sh` to ensure the environment is ready [test.sh:7]().
2.  Performs a `uv lock --check` to verify the lockfile is synchronized with `pyproject.toml` [test.sh:10]().
3.  Executes `lefthook run test`, which triggers the parallel execution of the suite defined in `lefthook.yml` [test.sh:13]().

### Static Analysis and Linting
The `test` group in `lefthook.yml` runs the following tools in parallel [lefthook.yml:13-30]():

| Tool | Purpose | Configuration Source |
| :--- | :--- | :--- |
| `ruff` | Python linting and formatting | `[tool.ruff]` in `pyproject.toml` |
| `ty` | Static type checking | `[tool.ty]` in `pyproject.toml` |
| `codespell` | Spell checking (ignoring `.dbc` files) | `[tool.codespell]` in `pyproject.toml` |
| `cpplint` | C++ style enforcement for safety code | Inline filters in `lefthook.yml` |
| `misra` | Safety-critical C compliance | `opendbc/safety/tests/misra/test_misra.sh` |
| `unittest` | Parallel Python unit tests | `unittest-parallel -j4` |

Sources: [test.sh:1-18](), [lefthook.yml:1-30](), [pyproject.toml:52-128]()

---

## GitHub Actions CI/CD Workflow

The primary CI pipeline is defined in `.github/workflows/tests.yml`. It runs on every push to `master` and every pull request [tests.yml:3-8]().

### CI Job Architecture
```mermaid
graph TD
    subgraph "GitHub Actions Pipeline (.github/workflows/tests.yml)"
        TESTS["tests (./test.sh)"]
        SAFETY["safety_tests (opendbc/safety/tests/test.sh)"]
        MUTATION["mutation (mutation.py)"]
        CAR_DIFF["car_diff (car_diff.py)"]
        TEST_MODELS["test_models (Integration)"]
    end

    TESTS -->|Matrix| LINUX["Linux (amd64)"]
    TESTS -->|Matrix| MACOS["macOS (arm64)"]
    
    CAR_DIFF -->|Pull Request| DIFF_REPORT["Upload diff.txt"]
    CAR_DIFF -->|Master Merge| UPDATE_ARTIFACTS["Push to ci-artifacts/car_diff"]
    
    TEST_MODELS -->|Integration| OP_TESTS["test_models.py (openpilot replacement)"]
```

### Key Jobs
*   **`tests`**: Runs the full `./test.sh` suite on both Linux and macOS [tests.yml:10-24]().
*   **`safety_tests`**: Executes specialized tests for the C safety firmware headers [tests.yml:26-35]().
*   **`mutation`**: Injects faults into the safety code to verify that the test suite is capable of catching them [tests.yml:37-52]().
*   **`car_diff`**: A regression testing job that replays CAN logs. On PRs, it compares the current branch's `CarParams` and `CarState` against a known reference and uploads a `diff.txt` [tests.yml:54-71](). On master, it updates these references in the `ci-artifacts` repository [tests.yml:72-94]().
*   **`test_models`**: A large-scale integration test that validates the car interface against 4 parallel jobs of vehicle routes [tests.yml:96-120]().

Sources: [.github/workflows/tests.yml:1-119]()

---

## Build System Entity Mapping

This diagram maps the natural language concepts of the build system to their specific code identifiers and file locations.

```mermaid
graph LR
    subgraph "System Concepts"
        DEPS["Dependency Management"]
        TASKS["Task Runner"]
        LINT["Static Analysis"]
        CI["Automated Workflows"]
    end

    subgraph "Code Entities"
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
        LEFTHOOK["lefthook.yml"]
        RUFF["tool.ruff"]
        TY["tool.ty"]
        TESTS_YML["tests.yml"]
        CAR_DIFF_PY["car_diff.py"]
    end

    DEPS --- PYPROJ
    DEPS --- UVLOCK
    TASKS --- LEFTHOOK
    LINT --- RUFF
    LINT --- TY
    CI --- TESTS_YML
    CI --- CAR_DIFF_PY
```

Sources: [pyproject.toml:1-132](), [lefthook.yml:1-30](), [.github/workflows/tests.yml:1-119](), [uv.lock:1-16]()

---

# Page: CAN Communication and DBC Processing

# CAN Communication and DBC Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [lefthook.yml](lefthook.yml)
- [opendbc/can/__init__.py](opendbc/can/__init__.py)
- [opendbc/can/packer.py](opendbc/can/packer.py)
- [opendbc/can/parser.py](opendbc/can/parser.py)
- [opendbc/can/tests/test_checksums.py](opendbc/can/tests/test_checksums.py)
- [opendbc/can/tests/test_dbc_exceptions.py](opendbc/can/tests/test_dbc_exceptions.py)
- [opendbc/can/tests/test_packer_parser.py](opendbc/can/tests/test_packer_parser.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/dbc/generator/generator.py](opendbc/dbc/generator/generator.py)
- [opendbc/dbc/generator/honda/_bosch_2018.dbc](opendbc/dbc/generator/honda/_bosch_2018.dbc)
- [opendbc/dbc/generator/honda/_honda_common.dbc](opendbc/dbc/generator/honda/_honda_common.dbc)
- [opendbc/dbc/generator/honda/_nidec_common.dbc](opendbc/dbc/generator/honda/_nidec_common.dbc)
- [opendbc/dbc/generator/honda/honda_common_canfd.dbc](opendbc/dbc/generator/honda/honda_common_canfd.dbc)
- [opendbc/dbc/generator/toyota/_toyota_2017.dbc](opendbc/dbc/generator/toyota/_toyota_2017.dbc)
- [opendbc/dbc/generator/toyota/_toyota_adas_standard.dbc](opendbc/dbc/generator/toyota/_toyota_adas_standard.dbc)
- [opendbc/dbc/generator/toyota/toyota_new_mc_pt.dbc](opendbc/dbc/generator/toyota/toyota_new_mc_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_nodsu_pt.dbc](opendbc/dbc/generator/toyota/toyota_nodsu_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_secoc_pt.dbc](opendbc/dbc/generator/toyota/toyota_secoc_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_tnga_k_pt.dbc](opendbc/dbc/generator/toyota/toyota_tnga_k_pt.dbc)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [setup.sh](setup.sh)
- [test.sh](test.sh)

</details>



## Purpose and Scope

This page documents how opendbc represents CAN bus message schemas, how those schemas are parsed from DBC files, and how the resulting structures power signal decoding and encoding at runtime. It covers:

- The `.dbc` file format and the structure of messages, signals, and value tables.
- The Python-level `DBC` parser class in `opendbc/can/dbc.py`.
- The core parser and packer logic in `opendbc/can/parser.py` and `opendbc/can/packer.py`.
- The automated validation of checksums and counters.
- Concrete message structures illustrated by manufacturer DBCs.

For details on how specific manufacturers use these tools to implement `CarState` and `CarController`, see page 5.2. For the safety firmware that gates all CAN traffic, see page 3.

---

## DBC File Format

DBC (Database CAN) is an industry-standard text format for describing the messages on a CAN bus. Each `.dbc` file covers one logical CAN network for one vehicle platform. opendbc stores all DBC files under `opendbc/dbc/`.

### Message Declarations (`BO_`)

```
BO_ <address> <name>: <length_bytes> <transmitter>
```
[opendbc/can/dbc.py:70-70]()

| Field | Meaning |
|---|---|
| `address` | 11-bit or 29-bit CAN message ID (decimal) |
| `name` | Human-readable message name |
| `length_bytes` | Payload length in bytes (e.g., 8 for classic CAN) |
| `transmitter` | ECU name that sends this message |

### Signal Declarations (`SG_`)

```
SG_ <name> : <start_bit>|<size>@<order><sign> (<factor>,<offset>) [<min>|<max>] "<unit>" <receivers>
```
[opendbc/can/dbc.py:71-72]()

| Field | Values | Meaning |
|---|---|---|
| `start_bit` | integer | LSB position for little-endian; MSB position for big-endian |
| `size` | integer | Signal width in bits |
| `order` | `1` / `0` | `1` = little-endian (Intel), `0` = big-endian (Motorola) |
| `sign` | `+` / `-` | `+` = unsigned, `-` = signed |
| `factor` | float | Scale multiplier |
| `offset` | float | Additive offset |

**Physical value formula:** `physical = raw × factor + offset` [opendbc/can/parser.py:76-76]()

### Concrete DBC Example: Toyota 2017

From [opendbc/dbc/generator/toyota/_toyota_2017.dbc:43-46]():

```
BO_ 37 STEER_ANGLE_SENSOR: 8 XXX
 SG_ STEER_ANGLE : 3|12@0- (1.5,0) [-500|500] "deg" XXX
 SG_ STEER_RATE : 35|12@0- (1,0) [-2000|2000] "deg/s" XXX
```

Breaking down `STEER_ANGLE`:
- Start bit 3, 11 bits wide, big-endian (`@0`), signed (`-`).
- `physical = raw × 1.5 + 0` → range -500 to 500 degrees.

Sources: [opendbc/can/dbc.py:70-75](), [opendbc/dbc/generator/toyota/_toyota_2017.dbc:43-46](), [opendbc/can/parser.py:76-76]()

---

## Python DBC Parsing (`opendbc/can/dbc.py`)

The `DBC` class in `opendbc/can/dbc.py` is the primary parser. It uses regex to tokenize the file and is decorated with `@cache` to ensure each DBC is parsed only once per process [opendbc/can/dbc.py:77-78]().

**DBC Parsing Data Flow:**

```mermaid
flowchart TD
    DBCFile["opendbc/dbc/*.dbc"]

    subgraph parser["opendbc/can/dbc.py"]
        DBC_cls["DBC(name)\n@cache class"]
        BO_RE["BO_RE regex\n[opendbc/can/dbc.py:70]"]
        SG_RE["SG_RE regex\n[opendbc/can/dbc.py:71]"]
        VAL_RE["VAL_RE regex\n[opendbc/can/dbc.py:73]"]
        Signal_ds["Signal dataclass\n[opendbc/can/dbc.py:40]"]
        Msg_ds["Msg dataclass\n[opendbc/can/dbc.py:55]"]
    end

    DBCFile -->|"_parse_lines()"| DBC_cls
    DBC_cls --> BO_RE
    DBC_cls --> SG_RE
    DBC_cls --> VAL_RE
    BO_RE -->|"address, name, size"| Msg_ds
    SG_RE -->|"bit fields, scaling"| Signal_ds
    VAL_RE -->|"value mappings"| DBC_cls
    Signal_ds -->|"sigs dict"| Msg_ds
    Msg_ds -->|"name_to_msg / addr_to_msg"| DBC_cls
```
Sources: [opendbc/can/dbc.py:39-166]()

---

## Checksum and Counter Handling

opendbc automates the validation and generation of OEM-specific checksums and counters. The `dbc.py` parser assigns the correct algorithm to signals based on the DBC filename and signal name.

### Signal Type Assignment
Signals are assigned a `SignalType` (e.g., `COUNTER`, `HONDA_CHECKSUM`) during parsing [opendbc/can/dbc.py:22-36](). 

`get_checksum_state(dbc_name)` identifies the platform's requirements [opendbc/can/dbc.py:190-213]():
- **Honda:** 4-bit checksum, 2-bit counter [opendbc/can/dbc.py:191-192]().
- **Volkswagen MQB/MEB:** 8-bit CRC (CRC-8H2F/AUTOSAR) and 4-bit counter [opendbc/can/dbc.py:199-200]().

### Checksum Implementation
The `calc_checksum` attribute of a `Signal` is a callable that implements the specific algorithm [opendbc/can/dbc.py:51-51](). For example, `test_checksums.py` verifies these algorithms against known-good messages for platforms like FCA Giorgio and Volkswagen MQB [opendbc/can/tests/test_checksums.py:31-185]().

Sources: [opendbc/can/dbc.py:22-36](), [opendbc/can/dbc.py:170-214](), [opendbc/can/tests/test_checksums.py:8-30]()

---

## CAN Processing Engine

The repository provides `CANParser` for decoding and `CANPacker` for encoding raw CAN frames.

### CANParser Logic
The `CANParser` maintains the state of subscribed messages. Its `update()` method processes raw CAN data [opendbc/can/parser.py:128-150]().

1. **Extraction:** `get_raw_value` extracts bits from the byte array regardless of endianness [opendbc/can/parser.py:14-26]().
2. **Validation:** It verifies the checksum and increments internal counter failure states if the message counter is out of sequence [opendbc/can/parser.py:66-75](). A message is considered invalid if it fails the counter check more than `MAX_BAD_COUNTER` times [opendbc/can/parser.py:10-10]().
3. **Scaling:** Applies `raw * factor + offset` [opendbc/can/parser.py:76-76]().
4. **State:** Updates `vl` (latest values) and `vl_all` (history) [opendbc/can/parser.py:86-88]().

### CANPacker Logic
`CANPacker` converts a dictionary of physical values into a raw byte array [opendbc/can/packer.py:7-12]().

1. **Inverse Scaling:** `ival = int((value - offset) / factor)` [opendbc/can/packer.py:24-24]().
2. **Bit Packing:** `set_value` masks and shifts bits into the target bytearray [opendbc/can/packer.py:58-71]().
3. **Automated Fields:** If not provided in the values dict, the packer automatically increments the `COUNTER` and calculates the `CHECKSUM` [opendbc/can/packer.py:31-40]().

**Entity Association Diagram:**

```mermaid
flowchart LR
    subgraph Python_API["Python Space"]
        P_Parser["CANParser\n[opendbc/can/parser.py:128]"]
        P_Packer["CANPacker\n[opendbc/can/packer.py:7]"]
        P_DBC["DBC Class\n[opendbc/can/dbc.py:78]"]
    end

    subgraph Logic["Core Logic"]
        L_Raw["get_raw_value()\nBit extraction\n[opendbc/can/parser.py:14]"]
        L_Set["set_value()\nBit insertion\n[opendbc/can/packer.py:58]"]
        L_MsgState["MessageState\nChecksum/Counter tracking\n[opendbc/can/parser.py:30]"]
    end

    P_Parser --> L_MsgState
    L_MsgState --> L_Raw
    P_Packer --> L_Set
    P_DBC --> P_Parser
    P_DBC --> P_Packer
```

Sources: [opendbc/can/parser.py:14-150](), [opendbc/can/packer.py:7-71](), [opendbc/can/tests/test_packer_parser.py:11-50]()

---

## Data Structures Summary

| Class | Purpose | Source |
|---|---|---|
| `Signal` | Metadata for bit position, scaling, and checksum type. | [opendbc/can/dbc.py:40]() |
| `Msg` | Container for signals belonging to a specific CAN ID. | [opendbc/can/dbc.py:55]() |
| `MessageState` | Runtime state for a message (last values, frequency, valid status). | [opendbc/can/parser.py:30]() |
| `CANParser` | High-level interface to subscribe to and decode multiple CAN messages. | [opendbc/can/parser.py:128]() |
| `CANPacker` | High-level interface to generate valid OEM CAN frames. | [opendbc/can/packer.py:7]() |

Sources: [opendbc/can/dbc.py:39-67](), [opendbc/can/parser.py:29-51](), [opendbc/can/parser.py:128-140]()

---

# Page: Safety Framework

# Safety Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/subaru/interface.py](opendbc/car/subaru/interface.py)
- [opendbc/safety/__init__.py](opendbc/safety/__init__.py)
- [opendbc/safety/declarations.h](opendbc/safety/declarations.h)
- [opendbc/safety/helpers.h](opendbc/safety/helpers.h)
- [opendbc/safety/lateral.h](opendbc/safety/lateral.h)
- [opendbc/safety/longitudinal.h](opendbc/safety/longitudinal.h)
- [opendbc/safety/modes/ford.h](opendbc/safety/modes/ford.h)
- [opendbc/safety/safety.h](opendbc/safety/safety.h)
- [opendbc/safety/tests/mutation.py](opendbc/safety/tests/mutation.py)
- [opendbc/safety/tests/test_ford.py](opendbc/safety/tests/test_ford.py)

</details>



This page introduces the C safety firmware that runs on panda hardware, covering its purpose, the concept of safety modes, how the `controls_allowed` flag governs actuator access, and the structure of the global state it maintains. For a detailed breakdown of each hook function and per-OEM mode headers, see [Safety Hooks and Enforcement](#3.1). For test harness and validation details, see [Safety Testing and Validation](#3.2).

---

## Purpose

The safety firmware is a standalone C layer that acts as the final gatekeeper for all CAN messages flowing between openpilot and the vehicle. It runs directly on the panda hardware device, not on the host computer running openpilot. Every CAN message — both incoming from the car and outgoing from openpilot — is evaluated by the safety firmware before it is allowed to pass.

The firmware is written to comply with MISRA C:2012 and is intentionally kept separate from the higher-level Python car API. Even if openpilot crashes or misbehaves, panda continues enforcing safety constraints independently.

**What this layer does:**
- Permits or blocks outgoing actuator commands based on vehicle state.
- Validates incoming CAN messages (checksum, counter, frequency).
- Detects relay malfunctions (ECU conflicts on shared buses).
- Tracks `controls_allowed` — the single boolean that gates all active vehicle control.

**What this layer does not do:**
- Parse high-level drive plans.
- Implement per-brand CAN message structures (that is the car API, covered in [Car Interface Architecture](#5)).

---

## Position in the Data Flow

**Diagram: Safety Firmware Position in the CAN Data Path**

```mermaid
flowchart LR
    V["Vehicle ECUs"]
    subgraph panda["panda hardware"]
        RX["safety_rx_hook()"]
        TX["safety_tx_hook()"]
        FWD["safety_fwd_hook()"]
        TICK["safety_tick()"]
    end
    OP["openpilot / CarController"]

    V -- "raw CAN in" --> RX
    RX -- "validated signals" --> OP
    OP -- "actuator CAN out" --> TX
    TX -- "gated CAN" --> V
    RX -- "inter-bus relay" --> FWD
    TICK -- "1Hz lag check" --> RX
```

Sources: [opendbc/safety/safety.h:186-215](), [opendbc/safety/safety.h:231-243](), [opendbc/safety/safety.h:257-278](), [opendbc/safety/safety.h:311-335]()

---

## Safety Modes

Each supported OEM has a corresponding *safety mode* — a named configuration that defines:

- Which CAN messages are expected on RX (with address, bus, length, frequency, checksum, and counter requirements).
- Which CAN messages may be transmitted (address and bus whitelist).
- OEM-specific TX validation logic (torque limits, angle limits, acceleration limits).

A safety mode is selected at runtime by calling `set_safety_hooks()` with a mode identifier and an optional parameter.

**Diagram: Safety Mode Registry in `set_safety_hooks()`**

```mermaid
flowchart TD
    CALL["set_safety_hooks(mode, param)"]
    subgraph registry["safety_hook_registry[]"]
        S1["SAFETY_SILENT → nooutput_hooks"]
        S2["SAFETY_HONDA_NIDEC → honda_nidec_hooks"]
        S3["SAFETY_HONDA_BOSCH → honda_bosch_hooks"]
        S4["SAFETY_TOYOTA → toyota_hooks"]
        S5["SAFETY_TESLA → tesla_hooks"]
        S6["SAFETY_GM → gm_hooks"]
        S7["SAFETY_FORD → ford_hooks"]
        S8["SAFETY_HYUNDAI → hyundai_hooks"]
        S9["SAFETY_HYUNDAI_CANFD → hyundai_canfd_hooks"]
        S10["SAFETY_CHRYSLER → chrysler_hooks"]
        S11["SAFETY_VOLKSWAGEN_MQB → volkswagen_mqb_hooks"]
        S12["SAFETY_NISSAN → nissan_hooks"]
        S13["SAFETY_MAZDA → mazda_hooks"]
        S14["SAFETY_SUBARU → subaru_hooks"]
        S15["SAFETY_RIVIAN → rivian_hooks"]
        S16["SAFETY_MG → mg_hooks"]
        SDBG["SAFETY_ALLOUTPUT / PSA / VW_MLB / VW_PQ\n(ALLOW_DEBUG only)"]
    end

    CALL --> registry
    registry -- "matched hooks" --> INIT["hooks->init(param)\nproduces safety_config"]
    INIT --> CFG["current_safety_config\n(rx_checks, tx_msgs)"]
```

Sources: [opendbc/safety/safety.h:385-478](), [opendbc/safety/declarations.h:7-37]()

The `safety_hook_registry` maps each `SAFETY_*` mode identifier to a `safety_hooks` struct pointer. After a match, `set_safety_hooks()` calls the mode's `init(param)` to populate `current_safety_config` with the RX check list and TX message whitelist. All accumulated state (torque measurements, speed samples, brake state, etc.) is fully reset on every mode change.

Modes guarded by `#ifdef ALLOW_DEBUG` — `SAFETY_ALLOUTPUT`, `SAFETY_PSA`, `SAFETY_VOLKSWAGEN_MLB`, `SAFETY_VOLKSWAGEN_PQ`, `SAFETY_SUBARU_PREGLOBAL` — are excluded from production firmware builds.

---

## The `controls_allowed` Flag

`controls_allowed` is a single boolean ([opendbc/safety/safety.h:46]()) that determines whether active vehicle control commands (steering torque, acceleration, etc.) may be transmitted. It is the central safety interlock.

**Setting `controls_allowed = true`** happens through one specific mechanism per safety mode — typically the rising edge of the stock cruise control being engaged, captured via `pcm_cruise_check()`:

```c
pcm_cruise_check(bool cruise_engaged)
  → controls_allowed = true  (on rising edge of cruise_engaged)
  → controls_allowed = false (when cruise_engaged drops)
```

**Clearing `controls_allowed = false`** happens automatically on any of the following events, enforced in `generic_rx_checks()` and other hook paths:

| Trigger | Source |
|---|---|
| Rising edge of brake press while moving | `generic_rx_checks()` |
| Rising edge of regen braking while moving | `generic_rx_checks()` |
| Rising edge of steering disengage | `generic_rx_checks()` |
| Cruise control disengages | `pcm_cruise_check()` |
| RX message checksum or counter invalid | `is_msg_valid()` |
| Required RX message lagging or missing | `safety_tick()` |
| Speed mismatch between two sources | `speed_mismatch_check()` |
| Relay malfunction detected | `safety_tx_hook()` return path |

Sources: [opendbc/safety/safety.h:341-361](), [opendbc/safety/safety.h:515-524](), [opendbc/safety/safety.h:101-110](), [opendbc/safety/safety.h:311-335]()

Importantly, gas pedal input alone does **not** clear `controls_allowed`. Gas causes the safety firmware to block longitudinal commands but permits lateral control to remain active. This is the distinction between `controls_allowed` (lateral gate) and `longitudinal_allowed` (which is derived from gas state via `get_longitudinal_allowed()` in [opendbc/safety/longitudinal.h:3-5]()).

---

## Global State Variables

The safety firmware maintains a set of module-level global variables that are shared across all hook functions and reset on each call to `set_safety_hooks()`.

**Diagram: Global State Variables and Their Roles**

```mermaid
flowchart TD
    subgraph lateral["Lateral State"]
        DA["desired_torque_last\nrt_torque_last\ntorque_meas sample_t\ntorque_driver sample_t"]
        AA["desired_angle_last\nangle_meas sample_t\nrt_angle_msgs\nts_angle_check_last"]
        CS["curvature_state CurvatureSteeringState"]
    end
    subgraph longitudinal["Longitudinal / Speed State"]
        VS["vehicle_speed sample_t\nvehicle_speed_2 sample_t\nvehicle_moving"]
    end
    subgraph driver["Driver Input State"]
        DI["gas_pressed / gas_pressed_prev\nbrake_pressed / brake_pressed_prev\nregen_braking / regen_braking_prev\nsteering_disengage / steering_disengage_prev"]
    end
    subgraph cruise["Cruise / Controls State"]
        CI["controls_allowed\ncruise_engaged_prev\nacc_main_on\nheartbeat_engaged"]
    end
    subgraph relay["Relay / Mode State"]
        RI["relay_malfunction\nsafety_mode_cnt\ncurrent_safety_mode\ncurrent_safety_param\ncurrent_hooks\ncurrent_safety_config"]
    end
```

Sources: [opendbc/safety/safety.h:46-96]()

The `sample_t` struct stores the last 6 values of a measurement and tracks running `min` and `max` ([opendbc/safety/declarations.h:75-80]()). This is used for `torque_meas`, `torque_driver`, `vehicle_speed`, and `angle_meas` to smooth out instantaneous noise and prevent bypassing limits via single-frame spikes.

---

## Message Validation

### RX Path

Every incoming CAN packet passes through `safety_rx_hook()`, which performs three checks against the current safety config's `rx_checks` list:

1. **Checksum** — computed via `hooks->get_checksum()` and `hooks->compute_checksum()` and compared ([opendbc/safety/safety.h:167-172]()).
2. **Counter** — rolling counter checked with `update_counter()`; up to `MAX_WRONG_COUNTERS` (5) mismatches are tolerated before `controls_allowed` is cleared ([opendbc/safety/safety.h:175-180]()).
3. **Quality flag** — a per-message signal validity flag, checked via `hooks->get_quality_flag_valid()` ([opendbc/safety/safety.h:183]()).

If any check fails, `is_msg_valid()` returns false and `controls_allowed` is cleared ([opendbc/safety/safety.h:101-110]()). Only messages that pass validation and appear in the RX whitelist are passed to the OEM-specific `hooks->rx()` function.

### TX Path

Every outgoing CAN packet passes through `safety_tx_hook()`:

1. The packet address, bus, and length are checked against `current_safety_config.tx_msgs` (the TX whitelist) ([opendbc/safety/safety.h:217-229]()).
2. If whitelisted, the OEM-specific `hooks->tx()` is called to apply mode-specific limits (torque clamping, angle rate limiting, accel limits).
3. The message is allowed only if all three conditions hold: no relay malfunction, message is whitelisted, and `hooks->tx()` returns true ([opendbc/safety/safety.h:231-243]()).

### Forwarding

`safety_fwd_hook()` controls CAN bus relay (between bus 0 and bus 2). Messages flagged with `check_relay` in the TX message list are blocked from forwarding by default, preventing the original ECU from shadowing openpilot's commands ([opendbc/safety/safety.h:257-278]()). OEM hooks may override forwarding behavior via `hooks->fwd()` for selective AEB passthrough and similar use cases.

---

## Relay Malfunction Detection

The relay malfunction mechanism detects when a stock ECU is still active on a bus that the car harness is supposed to have severed. If a message in the TX whitelist (marked `check_relay = true`) is seen arriving on the *other* bus, it indicates the relay did not engage — `relay_malfunction` is set to true ([opendbc/safety/safety.h:337-375]()).

Once `relay_malfunction` is true:
- `safety_tx_hook()` returns false for all messages ([opendbc/safety/safety.h:242]()).
- `safety_fwd_hook()` returns -1 (block) for all messages ([opendbc/safety/safety.h:260]()).

A 1-second transition timeout (`RELAY_TRNS_TIMEOUT`) prevents false triggers immediately after mode change. The state is cleared only by calling `set_safety_hooks()` again.

---

## Periodic Check: `safety_tick()`

`safety_tick()` is called at 1 Hz. It checks each RX entry in the safety config to determine if any required message has not been received within an expected time window ([opendbc/safety/safety.h:311-335]()).

The lag threshold is: `max(timestep × MAX_MISSED_MSGS, 1s)`, where `MAX_MISSED_MSGS` is 10. If a message is lagging, `controls_allowed` is set to false and `safety_rx_checks_invalid` is set to true.

---

## Supported Safety Modes Summary

| Safety Mode Constant | Hook Struct | OEM |
|---|---|---|
| `SAFETY_SILENT` | `nooutput_hooks` | No output (default) |
| `SAFETY_HONDA_NIDEC` | `honda_nidec_hooks` | Honda/Acura (Nidec) |
| `SAFETY_HONDA_BOSCH` | `honda_bosch_hooks` | Honda/Acura (Bosch) |
| `SAFETY_TOYOTA` | `toyota_hooks` | Toyota/Lexus |
| `SAFETY_TESLA` | `tesla_hooks` | Tesla |
| `SAFETY_GM` | `gm_hooks` | General Motors |
| `SAFETY_FORD` | `ford_hooks` | Ford/Lincoln |
| `SAFETY_HYUNDAI` | `hyundai_hooks` | Hyundai/Kia/Genesis |
| `SAFETY_HYUNDAI_CANFD` | `hyundai_canfd_hooks` | Hyundai CAN FD |
| `SAFETY_HYUNDAI_LEGACY` | `hyundai_legacy_hooks` | Hyundai (legacy) |
| `SAFETY_CHRYSLER` | `chrysler_hooks` | Chrysler/FCA/Stellantis |
| `SAFETY_VOLKSWAGEN_MQB` | `volkswagen_mqb_hooks` | VW/Audi/Seat/Skoda MQB |
| `SAFETY_NISSAN` | `nissan_hooks` | Nissan/Infiniti |
| `SAFETY_MAZDA` | `mazda_hooks` | Mazda |
| `SAFETY_SUBARU` | `subaru_hooks` | Subaru (global) |
| `SAFETY_RIVIAN` | `rivian_hooks` | Rivian |
| `SAFETY_MG` | `mg_hooks` | MG |
| `SAFETY_BODY` | `body_hooks` | comma body |
| `SAFETY_ELM327` | `elm327_hooks` | ELM327 passthrough |
| `SAFETY_NOOUTPUT` | `nooutput_hooks` | No output |
| `SAFETY_ALLOUTPUT` *(debug)* | `alloutput_hooks` | All output allowed |
| `SAFETY_PSA` *(debug)* | `psa_hooks` | PSA |
| `SAFETY_VOLKSWAGEN_MLB` *(debug)* | `volkswagen_mlb_hooks` | VW MLB |
| `SAFETY_VOLKSWAGEN_PQ` *(debug)* | `volkswagen_pq_hooks` | VW PQ |
| `SAFETY_SUBARU_PREGLOBAL` *(debug)* | `subaru_preglobal_hooks` | Subaru pre-global |

Sources: [opendbc/safety/safety.h:10-32](), [opendbc/safety/safety.h:386-478](), [opendbc/safety/declarations.h:7-37]()

---

## Source File Layout

```
opendbc/safety/
├── safety.h                  # Core functions: set_safety_hooks, safety_rx_hook,
│                             # safety_tx_hook, safety_fwd_hook, safety_tick
├── helpers.h                 # Shared utility macros and types (SAFETY_CLAMP, etc.)
├── lateral.h                 # Shared lateral (torque/angle/curvature) check logic
├── longitudinal.h            # Shared longitudinal (accel/gas/brake) check logic
├── declarations.h            # Forward declarations, safety_hooks struct, constants
├── can.h                     # CANPacket_t and CAN utilities
└── modes/
    ├── defaults.h            # nooutput_hooks, alloutput_hooks
    ├── honda.h               # honda_nidec_hooks, honda_bosch_hooks
    ├── toyota.h              # toyota_hooks
    ├── tesla.h               # tesla_hooks
    ├── gm.h                  # gm_hooks
    ├── ford.h                # ford_hooks
    ├── hyundai.h             # hyundai_hooks, hyundai_legacy_hooks
    ├── hyundai_canfd.h       # hyundai_canfd_hooks
    ├── chrysler.h            # chrysler_hooks
    ├── volkswagen_mqb.h      # volkswagen_mqb_hooks
    ├── volkswagen_mlb.h      # volkswagen_mlb_hooks (debug)
    ├── volkswagen_pq.h       # volkswagen_pq_hooks (debug)
    ├── nissan.h              # nissan_hooks
    ├── mazda.h               # mazda_hooks
    ├── subaru.h              # subaru_hooks
    ├── subaru_preglobal.h    # subaru_preglobal_hooks (debug)
    ├── rivian.h              # rivian_hooks
    ├── psa.h                 # psa_hooks (debug)
    ├── mg.h                  # mg_hooks
    ├── body.h                # body_hooks
    └── elm327.h              # elm327_hooks
```

Sources: [opendbc/safety/safety.h:1-32]()

---

# Page: Safety Hooks and Enforcement

# Safety Hooks and Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/subaru/interface.py](opendbc/car/subaru/interface.py)
- [opendbc/safety/can.h](opendbc/safety/can.h)
- [opendbc/safety/declarations.h](opendbc/safety/declarations.h)
- [opendbc/safety/helpers.h](opendbc/safety/helpers.h)
- [opendbc/safety/ignition.h](opendbc/safety/ignition.h)
- [opendbc/safety/lateral.h](opendbc/safety/lateral.h)
- [opendbc/safety/longitudinal.h](opendbc/safety/longitudinal.h)
- [opendbc/safety/modes/body.h](opendbc/safety/modes/body.h)
- [opendbc/safety/modes/chrysler.h](opendbc/safety/modes/chrysler.h)
- [opendbc/safety/modes/chrysler_common.h](opendbc/safety/modes/chrysler_common.h)
- [opendbc/safety/modes/ford.h](opendbc/safety/modes/ford.h)
- [opendbc/safety/modes/gm.h](opendbc/safety/modes/gm.h)
- [opendbc/safety/modes/honda.h](opendbc/safety/modes/honda.h)
- [opendbc/safety/modes/hyundai.h](opendbc/safety/modes/hyundai.h)
- [opendbc/safety/modes/hyundai_canfd.h](opendbc/safety/modes/hyundai_canfd.h)
- [opendbc/safety/modes/mazda.h](opendbc/safety/modes/mazda.h)
- [opendbc/safety/modes/mg.h](opendbc/safety/modes/mg.h)
- [opendbc/safety/modes/nissan.h](opendbc/safety/modes/nissan.h)
- [opendbc/safety/modes/psa.h](opendbc/safety/modes/psa.h)
- [opendbc/safety/modes/rivian.h](opendbc/safety/modes/rivian.h)
- [opendbc/safety/modes/subaru_preglobal.h](opendbc/safety/modes/subaru_preglobal.h)
- [opendbc/safety/modes/tesla.h](opendbc/safety/modes/tesla.h)
- [opendbc/safety/modes/toyota.h](opendbc/safety/modes/toyota.h)
- [opendbc/safety/modes/volkswagen_mqb.h](opendbc/safety/modes/volkswagen_mqb.h)
- [opendbc/safety/modes/volkswagen_pq.h](opendbc/safety/modes/volkswagen_pq.h)
- [opendbc/safety/safety.h](opendbc/safety/safety.h)
- [opendbc/safety/tests/libsafety/fake_stm.h](opendbc/safety/tests/libsafety/fake_stm.h)
- [opendbc/safety/tests/mutation.py](opendbc/safety/tests/mutation.py)
- [opendbc/safety/tests/test_ford.py](opendbc/safety/tests/test_ford.py)

</details>



## Purpose and Scope

This page documents the C safety firmware's hook mechanism as implemented in `opendbc/safety/safety.h` and its supporting infrastructure headers. It covers how safety modes are registered, how incoming and outgoing CAN packets are gated, what the `controls_allowed` state means, and how per-OEM mode headers plug into the shared framework.

For an introduction to why this safety layer exists and how it fits into the broader system, see [Safety Framework](#3). For the Python test harness used to validate these hooks, see [Safety Testing and Validation](#3.2).

---

## Architecture Overview

The safety firmware runs entirely in C on panda hardware. All CAN packets passing through panda are inspected by one of four hook functions. These hooks enforce:

- **Message whitelisting** – only CAN messages on known addresses/buses are forwarded or acted upon.
- **Integrity validation** – checksums, rolling counters, and quality flags are verified.
- **Actuation limits** – steering torque/angle rate, acceleration, and lateral limits are bounded.
- **State consistency** – controls are disengaged when the driver overrides (brake, gas, steering).

**Safety Hook Call Flow**

```mermaid
flowchart TD
    CAN_IN["Incoming CAN packet (from vehicle)"]
    CAN_OUT["Outgoing CAN packet (from openpilot)"]

    safety_rx_hook["safety_rx_hook()"]
    safety_tx_hook["safety_tx_hook()"]
    safety_fwd_hook["safety_fwd_hook()"]
    safety_tick["safety_tick() (1 Hz)"]

    rx_msg_safety_check["rx_msg_safety_check()"]
    generic_rx_checks["generic_rx_checks()"]
    stock_ecu_check["stock_ecu_check()"]
    oem_rx["current_hooks->rx()"]
    oem_tx["current_hooks->tx()"]
    oem_fwd["current_hooks->fwd()"]
    tx_whitelist["tx_msg_safety_check()"]

    controls_allowed(["controls_allowed (bool)"])
    relay_malfunction(["relay_malfunction (bool)"])

    CAN_IN --> safety_rx_hook
    safety_rx_hook --> rx_msg_safety_check
    rx_msg_safety_check -->|"valid + whitelisted"| oem_rx
    safety_rx_hook --> generic_rx_checks
    safety_rx_hook --> stock_ecu_check
    generic_rx_checks --> controls_allowed
    rx_msg_safety_check --> controls_allowed
    stock_ecu_check --> relay_malfunction

    CAN_OUT --> safety_tx_hook
    safety_tx_hook --> tx_whitelist
    tx_whitelist -->|"whitelisted"| oem_tx
    relay_malfunction -->|"blocks all TX"| safety_tx_hook

    CAN_IN --> safety_fwd_hook
    relay_malfunction -->|"blocks all FWD"| safety_fwd_hook
    safety_fwd_hook --> oem_fwd

    safety_tick --> controls_allowed
```

Sources: [opendbc/safety/safety.h:186-278]()

---

## Global State Variables

All state is declared as global variables in `safety.h`. These are reset by `set_safety_hooks()` whenever the safety mode changes.

### Core Control State

| Variable | Type | Description |
|---|---|---|
| `controls_allowed` | `bool` | Master gate for actuator commands. TX hook blocks active control messages when false. |
| `relay_malfunction` | `bool` | Set when a stock ECU's TX address is observed on the panda-intercepted bus, indicating a hardware relay problem. Blocks all TX and FWD. |
| `safety_rx_checks_invalid` | `bool` | Set by `safety_tick()` when any monitored RX message is stale. |
| `current_safety_mode` | `uint16_t` | Numeric mode ID (e.g. `SAFETY_TOYOTA`). |
| `current_safety_param` | `uint16_t` | Mode-specific parameter (e.g. EPS scale factor for Toyota). |
| `current_hooks` | `const safety_hooks *` | Pointer to active OEM hook table. |
| `current_safety_config` | `safety_config` | Active RX check list and TX whitelist. |
| `alternative_experience` | `int` | Bit flags for non-default safety envelope options. |
| `safety_mode_cnt` | `uint32_t` | Microsecond counter since mode was set; used for relay malfunction hysteresis. |

Sources: [opendbc/safety/safety.h:43-95]()

### Driver Input Tracking State

| Variable | Description |
|---|---|
| `gas_pressed` / `gas_pressed_prev` | Current and previous gas pedal state. |
| `brake_pressed` / `brake_pressed_prev` | Current and previous brake pedal state. |
| `regen_braking` / `regen_braking_prev` | Current and previous regen paddle state. |
| `steering_disengage` / `steering_disengage_prev` | Set by OEM rx hook when driver torque override is detected. |
| `cruise_engaged_prev` | Previous cruise engagement state; used by `pcm_cruise_check()`. |
| `vehicle_speed` | `sample_t` — rolling window of last 6 speed readings. |
| `vehicle_moving` | True when speed exceeds the OEM standstill threshold. |
| `acc_main_on` | ACC main switch state. |

Sources: [opendbc/safety/safety.h:45-60]()

### Torque Steering State

| Variable | Description |
|---|---|
| `desired_torque_last` | Last torque commanded; used for rate-of-change checks. |
| `rt_torque_last` | Last torque for real-time rate check (250 ms window). |
| `valid_steer_req_count` | Consecutive frames with matching steer request bit. |
| `invalid_steer_req_count` | Consecutive frames with mismatching steer request bit. |
| `torque_meas` | `sample_t` — last 6 EPS motor torque readings. |
| `torque_driver` | `sample_t` — last 6 driver torque readings. |
| `ts_torque_check_last` | Timestamp of last real-time torque window reset. |

Sources: [opendbc/safety/safety.h:64-71]()

### Angle Steering State

| Variable | Description |
|---|---|
| `desired_angle_last` | Last angle commanded; used for rate-of-change checks. |
| `angle_meas` | `sample_t` — last 6 measured steering angles. |
| `rt_angle_msgs` | Count of angle messages sent in the current real-time window. |
| `ts_angle_check_last` | Timestamp of last real-time angle window reset. |

Sources: [opendbc/safety/safety.h:78-81]()

### Curvature Steering State

| Variable | Description |
|---|---|
| `curvature_state` | `CurvatureSteeringState` — tracks measured and desired curvature for curvature-based steering. |

Sources: [opendbc/safety/safety.h:84-84]()

---

## Infrastructure Headers

**Infrastructure Header Dependency Map**

```mermaid
flowchart TD
    safety_h["safety.h"]
    helpers_h["helpers.h\n(macros, sample_t, timer)"]
    lateral_h["lateral.h\n(angle/torque limit logic)"]
    longitudinal_h["longitudinal.h\n(accel limit logic)"]
    declarations_h["declarations.h\n(safety_hooks, safety_config, RxCheck, CanMsg structs)"]
    can_h["can.h\n(CANPacket_t, GET_LEN)"]
    modes_dir["modes/*.h\n(per-OEM hook tables)"]

    safety_h --> helpers_h
    safety_h --> lateral_h
    safety_h --> longitudinal_h
    safety_h --> declarations_h
    safety_h --> can_h
    safety_h --> modes_dir
    lateral_h --> helpers_h
    longitudinal_h --> helpers_h
    modes_dir --> declarations_h
    modes_dir --> helpers_h
    modes_dir --> lateral_h
    modes_dir --> longitudinal_h
```

Sources: [opendbc/safety/safety.h:1-8]()

| Header | Key Exports |
|---|---|
| `helpers.h` | `SAFETY_CLAMP`, `SAFETY_MAX`, `SAFETY_ABS`, `sample_t`, `update_sample()`, `microsecond_timer_get()`, `safety_get_ts_elapsed()` |
| `lateral.h` | `steer_torque_cmd_checks()`, `steer_angle_cmd_checks()`, `steer_curvature_cmd_checks()`, and real-time enforcement utilities. |
| `longitudinal.h` | `longitudinal_accel_checks()`, `longitudinal_gas_checks()`, `longitudinal_brake_checks()`. |
| `declarations.h` | `safety_hooks` struct, `safety_config` struct, `RxCheck` struct, `CanMsg` struct, `RxStatus` struct, `SAFETY_SILENT` and other mode constants. |
| `can.h` | `CANPacket_t`, `GET_LEN()`, `GET_BYTES()` |

---

## Core Data Structures

### `safety_hooks` Struct

Each OEM mode provides a `safety_hooks` instance as a compile-time constant. The fields are function pointers:

| Field | Signature | Purpose |
|---|---|---|
| `init` | `safety_config (*)(uint16_t param)` | Called once at mode activation. Returns RX check list and TX whitelist. |
| `rx` | `void (*)(const CANPacket_t *)` | Called for every whitelisted, valid incoming message. Updates global state. |
| `tx` | `bool (*)(CANPacket_t *)` | Called for every whitelisted outgoing message. Returns true if the message content is safe. |
| `fwd` | `bool (*)(int bus_num, int addr)` | Returns true if the message should be blocked from forwarding. Optional (NULL = no extra blocking). |
| `get_checksum` | `uint32_t (*)(const CANPacket_t *)` | Extracts embedded checksum from a message. |
| `compute_checksum` | `uint32_t (*)(const CANPacket_t *)` | Recomputes expected checksum. |
| `get_counter` | `uint8_t (*)(const CANPacket_t *)` | Extracts rolling counter from a message. |
| `get_quality_flag_valid` | `bool (*)(const CANPacket_t *)` | Returns false if a quality flag signals an unreliable signal. |

Sources: [opendbc/safety/safety.h:151-184]() (Contextual from `rx_msg_safety_check`)

### `safety_config` Struct

Returned by the `init` hook. Describes what the mode monitors and what it permits to transmit.

| Field | Type | Purpose |
|---|---|---|
| `rx_checks` | `RxCheck[]` | Messages the mode monitors on receive. |
| `rx_checks_len` | `int` | Length of `rx_checks`. |
| `tx_msgs` | `CanMsg[]` | Whitelist of messages the mode may transmit. |
| `tx_msgs_len` | `int` | Length of `tx_msgs`. |
| `disable_forwarding` | `bool` | If true, suppresses all bus 0↔2 passthrough. |

### `RxCheck` and `RxStatus` Structs

Each `RxCheck` entry describes one monitored message. It holds an array of up to `MAX_ADDR_CHECK_MSGS` address variants (to handle cases where different platforms use different CAN addresses for the same logical signal).

| `RxCheck` Field | Purpose |
|---|---|
| `msg[]` | Array of `{addr, bus, len, frequency, max_counter, ignore_checksum, ignore_counter, ignore_quality_flag}` |
| `status.msg_seen` | True once the address is seen on the bus. |
| `status.index` | Which of the variant addresses was observed. |
| `status.last_timestamp` | Microsecond timestamp of last receipt. |
| `status.valid_checksum` | Checksum passed on last frame. |
| `status.valid_quality_flag` | Quality flag passed on last frame. |
| `status.wrong_counters` | Running tally (±1 per frame), clamped to `[0, MAX_WRONG_COUNTERS=5]`. |

Sources: [opendbc/safety/safety.h:111-155]()

### `CanMsg` Struct

Each entry in the TX whitelist:

| Field | Purpose |
|---|---|
| `addr` | CAN address |
| `bus` | CAN bus number |
| `len` | Expected DLC |
| `check_relay` | If true, seeing this address on the vehicle bus triggers relay malfunction. |

---

## `set_safety_hooks()`

`set_safety_hooks(uint16_t mode, uint16_t param)` is the entry point for activating a safety mode. It performs a complete reset followed by mode lookup and initialization.

**Reset sequence:**
- Clears all global state flags (`controls_allowed`, `relay_malfunction`, `gas_pressed`, etc.).
- Zeros all `sample_t` structs via `reset_sample()`.
- Clears `current_safety_config`.

**Mode lookup:**
- Iterates over the `safety_hook_registry[]` mapping mode IDs to `safety_hooks` pointers.
- Sets `current_hooks`, `current_safety_mode`, `current_safety_param`.
- Calls `current_hooks->init(param)` to populate `current_safety_config`.

**Safety hook registry includes support for:**
- `SAFETY_HONDA_NIDEC` / `SAFETY_HONDA_BOSCH`
- `SAFETY_TOYOTA`
- `SAFETY_TESLA`
- `SAFETY_GM`
- `SAFETY_FORD`
- `SAFETY_HYUNDAI` / `SAFETY_HYUNDAI_CANFD`
- `SAFETY_CHRYSLER`
- `SAFETY_SUBARU`
- `SAFETY_VOLKSWAGEN_MQB` / `MLB` / `MEB` / `PQ`
- `SAFETY_RIVIAN`

Sources: [opendbc/safety/safety.h:10-31](), [opendbc/safety/safety.h:92-95]()

---

## `safety_rx_hook()`

Called for every CAN packet received from the vehicle. Returns `bool valid`.

**RX hook execution path:**

```mermaid
flowchart TD
    A["safety_rx_hook(msg)"]
    B["rx_msg_safety_check(msg, cfg, hooks)"]
    C{"valid?"}
    D{"whitelisted?"}
    E["current_hooks->rx(msg)\n(OEM state update)"]
    F["generic_rx_checks()\n(gas/brake/regen/steer)"]
    G["stock_ecu_check()\n(relay malfunction scan)"]
    H["return valid"]

    A --> B
    B --> C
    C -->|"yes"| D
    C -->|"no"| F
    D -->|"yes"| E
    D -->|"no"| F
    E --> F
    F --> G
    G --> H
```

Sources: [opendbc/safety/safety.h:157-215]()

### `rx_msg_safety_check()` Detail

1. Calls `get_addr_check_index()` to find the message in `rx_checks` by `(addr, bus, len)`.
2. Updates timestamp via `update_addr_timestamp()`.
3. **Checksum** — if `get_checksum` and `compute_checksum` are non-NULL:
   - Compares extracted vs computed checksum.
   - On mismatch: `valid_checksum = false` → `controls_allowed = false`.
4. **Counter** — if `get_counter` is non-NULL and `max_counter > 0`:
   - Calls `update_counter()` which tracks `wrong_counters` (increments on mismatch, decrements on match, clamped to `[0, MAX_WRONG_COUNTERS=5]`.
   - If `wrong_counters >= MAX_WRONG_COUNTERS`: `controls_allowed = false`.
5. **Quality flag** — if `get_quality_flag_valid` is non-NULL:
   - If invalid: `valid_quality_flag = false` → `controls_allowed = false`.
6. Returns result of `is_msg_valid()`.

Sources: [opendbc/safety/safety.h:157-184]()

### `generic_rx_checks()`

Called unconditionally on every received message. Sets `controls_allowed = false` on:
- **Rising edge of brake press** while the vehicle is moving.
- **Rising edge of regen braking** while moving.
- **Rising edge of steering disengage** (driver torque override detected by the OEM rx hook).

Sources: [opendbc/safety/safety.h:341-361]()

---

## `safety_tx_hook()`

Called for every CAN packet requested to be sent to the vehicle. Returns `bool` indicating whether to allow transmission.

```mermaid
flowchart TD
    A["safety_tx_hook(msg)"]
    B["tx_msg_safety_check(msg, tx_msgs, len)\n check (addr, bus, len) in whitelist"]
    C{"SAFETY_ALLOUTPUT?"}
    D["whitelisted = true"]
    E{"whitelisted?"}
    F["current_hooks->tx(msg)\n(OEM content validation)"]
    G["return !relay_malfunction\n && whitelisted\n && safety_allowed"]

    A --> C
    C -->|"yes"| D
    C -->|"no"| B
    B --> E
    D --> E
    E -->|"yes"| F
    E -->|"no"| G
    F --> G
```

Sources: [opendbc/safety/safety.h:231-243]()

The final return value is the logical AND of three conditions:
- `!relay_malfunction` — relay is healthy.
- `whitelisted` — address/bus/length is in the OEM's permitted TX list.
- `safety_allowed` — the OEM's `tx()` hook approved the message content (e.g., within torque limits).

---

## `safety_tick()`

Called at **1 Hz** by the panda main loop. Iterates over all entries in `current_safety_config.rx_checks` and checks message freshness:

- Computes `elapsed_time` since `status.last_timestamp`.
- Threshold: `max(timestep * MAX_MISSED_MSGS, 1_000_000 µs)` where `MAX_MISSED_MSGS = 10`.
- If the message is lagging: `controls_allowed = false`, `status.lagging = true`.
- Sets `safety_rx_checks_invalid` if any check is lagging or invalid.

Sources: [opendbc/safety/safety.h:311-335]()

---

## Per-OEM Mode Implementation

Every mode header under `opendbc/safety/modes/` defines:
1. Static arrays: `rx_checks[]` and `tx_msgs[]`.
2. An `init()` function that returns a `safety_config`.
3. An `rx()` function that parses CAN signals and updates global state (e.g., `gas_pressed`, `brake_pressed`, `torque_meas`).
4. A `tx()` function that enforces actuation limits (e.g., calling `steer_torque_cmd_checks`).

### Example: Steer Torque Enforcement (`lateral.h`)

`steer_torque_cmd_checks(int desired_torque, int steer_req, const TorqueSteeringLimits limits)`:
- **Global Limit**: Ensures `desired_torque` is within `limits.max_torque`.
- **Rate Limit**: Ensures torque does not change too fast relative to `desired_torque_last`.
- **Driver Limit**: Ensures torque does not fight the driver's measured torque (`torque_driver`) beyond `driver_torque_allowance`.
- **Real-Time Limit**: Ensures torque change over a 250ms window (`MAX_RT_INTERVAL`) is within `max_rt_delta`.

Sources: [opendbc/safety/lateral.h:60-151]()

---

## Complete Data Flow Summary

**Full RX→State→TX Enforcement Path**

```mermaid
sequenceDiagram
    participant V as "Vehicle ECU"
    participant RX as "safety_rx_hook()"
    participant OEM_RX as "hooks->rx()"
    participant STATE as "controls_allowed / global state"
    participant OP as "openpilot"
    participant TX as "safety_tx_hook()"
    participant OEM_TX as "hooks->tx()"

    V->>RX: "CANPacket_t (vehicle data)"
    RX->>RX: "rx_msg_safety_check()\nvalidate checksum, counter, quality"
    RX->>OEM_RX: "valid + whitelisted message"
    OEM_RX->>STATE: "update gas_pressed, brake_pressed,\nsteering_disengage, vehicle_speed,\npcm_cruise_check() → controls_allowed"
    RX->>STATE: "generic_rx_checks()\nbrake/regen/steer → controls_allowed=false"
    RX->>STATE: "stock_ecu_check()\nrelay_malfunction if needed"

    OP->>TX: "CANPacket_t (actuator command)"
    TX->>TX: "tx_msg_safety_check()\naddress/bus/len whitelist"
    TX->>OEM_TX: "whitelisted message"
    OEM_TX->>OEM_TX: "check controls_allowed\ncheck torque/angle/accel limits"
    OEM_TX-->>TX: "bool safety_allowed"
    TX-->>OP: "!relay_malfunction && whitelisted && safety_allowed"
```

Sources: [opendbc/safety/safety.h:157-243]()

---

# Page: Safety Testing and Validation

# Safety Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/carlog.py](opendbc/car/carlog.py)
- [opendbc/car/disable_ecu.py](opendbc/car/disable_ecu.py)
- [opendbc/car/ford/tests/test_ford.py](opendbc/car/ford/tests/test_ford.py)
- [opendbc/car/gm/tests/test_gm.py](opendbc/car/gm/tests/test_gm.py)
- [opendbc/car/rivian/riviancan.py](opendbc/car/rivian/riviancan.py)
- [opendbc/car/tests/test_models.py](opendbc/car/tests/test_models.py)
- [opendbc/dbc/chrysler_cusw.dbc](opendbc/dbc/chrysler_cusw.dbc)
- [opendbc/dbc/rivian_park_assist_can.dbc](opendbc/dbc/rivian_park_assist_can.dbc)
- [opendbc/dbc/rivian_primary_actuator.dbc](opendbc/dbc/rivian_primary_actuator.dbc)
- [opendbc/dbc/vw_pq.dbc](opendbc/dbc/vw_pq.dbc)
- [opendbc/safety/modes/chrysler_cusw.h](opendbc/safety/modes/chrysler_cusw.h)
- [opendbc/safety/modes/elm327.h](opendbc/safety/modes/elm327.h)
- [opendbc/safety/modes/hyundai_common.h](opendbc/safety/modes/hyundai_common.h)
- [opendbc/safety/modes/subaru.h](opendbc/safety/modes/subaru.h)
- [opendbc/safety/modes/volkswagen_common.h](opendbc/safety/modes/volkswagen_common.h)
- [opendbc/safety/modes/volkswagen_meb.h](opendbc/safety/modes/volkswagen_meb.h)
- [opendbc/safety/tests/common.py](opendbc/safety/tests/common.py)
- [opendbc/safety/tests/hyundai_common.py](opendbc/safety/tests/hyundai_common.py)
- [opendbc/safety/tests/libsafety/libsafety_py.py](opendbc/safety/tests/libsafety/libsafety_py.py)
- [opendbc/safety/tests/libsafety/safety.c](opendbc/safety/tests/libsafety/safety.c)
- [opendbc/safety/tests/misra/coverage_table](opendbc/safety/tests/misra/coverage_table)
- [opendbc/safety/tests/misra/main.c](opendbc/safety/tests/misra/main.c)
- [opendbc/safety/tests/misra/test_misra.sh](opendbc/safety/tests/misra/test_misra.sh)
- [opendbc/safety/tests/misra/test_mutation.py](opendbc/safety/tests/misra/test_mutation.py)
- [opendbc/safety/tests/safety_replay/__init__.py](opendbc/safety/tests/safety_replay/__init__.py)
- [opendbc/safety/tests/safety_replay/helpers.py](opendbc/safety/tests/safety_replay/helpers.py)
- [opendbc/safety/tests/safety_replay/replay_drive.py](opendbc/safety/tests/safety_replay/replay_drive.py)
- [opendbc/safety/tests/test.sh](opendbc/safety/tests/test.sh)
- [opendbc/safety/tests/test_body.py](opendbc/safety/tests/test_body.py)
- [opendbc/safety/tests/test_chrysler.py](opendbc/safety/tests/test_chrysler.py)
- [opendbc/safety/tests/test_chrysler_cusw.py](opendbc/safety/tests/test_chrysler_cusw.py)
- [opendbc/safety/tests/test_elm327.py](opendbc/safety/tests/test_elm327.py)
- [opendbc/safety/tests/test_gm.py](opendbc/safety/tests/test_gm.py)
- [opendbc/safety/tests/test_honda.py](opendbc/safety/tests/test_honda.py)
- [opendbc/safety/tests/test_hyundai.py](opendbc/safety/tests/test_hyundai.py)
- [opendbc/safety/tests/test_mazda.py](opendbc/safety/tests/test_mazda.py)
- [opendbc/safety/tests/test_mg.py](opendbc/safety/tests/test_mg.py)
- [opendbc/safety/tests/test_nissan.py](opendbc/safety/tests/test_nissan.py)
- [opendbc/safety/tests/test_rivian.py](opendbc/safety/tests/test_rivian.py)
- [opendbc/safety/tests/test_subaru.py](opendbc/safety/tests/test_subaru.py)
- [opendbc/safety/tests/test_subaru_preglobal.py](opendbc/safety/tests/test_subaru_preglobal.py)
- [opendbc/safety/tests/test_tesla.py](opendbc/safety/tests/test_tesla.py)
- [opendbc/safety/tests/test_toyota.py](opendbc/safety/tests/test_toyota.py)
- [opendbc/safety/tests/test_volkswagen_meb.py](opendbc/safety/tests/test_volkswagen_meb.py)
- [opendbc/safety/tests/test_volkswagen_mqb.py](opendbc/safety/tests/test_volkswagen_mqb.py)
- [opendbc/safety/tests/test_volkswagen_pq.py](opendbc/safety/tests/test_volkswagen_pq.py)
- [opendbc/testing.py](opendbc/testing.py)

</details>



This page documents the test harness that validates the C safety firmware in `opendbc/safety/`. It covers how the C code is compiled into a shared library, how Python test code loads and drives it via CFFI, the structure of the shared base test classes, the coverage enforcement pipeline, and the mutation testing workflow.

For a description of what the safety firmware itself does (hooks, enforcement logic, per-OEM mode headers), see the Safety Framework pages [3.1]().

---

## Overview

The safety firmware is written in C and runs on panda hardware in production. Testing it requires executing the C code in a controlled environment where individual CAN messages can be injected and the resulting state transitions can be asserted. The test harness achieves this by:

1.  Compiling the safety C source into a shared library (`libsafety.so`) with instrumentation flags.
2.  Loading that library into Python via CFFI.
3.  Running standard `unittest`-based tests against the loaded library using shared base classes.
4.  Enforcing 100% line coverage via `gcovr` after every test run.
5.  Running mutation tests to detect surviving mutants.

---

## Build System and CFFI Bindings

The safety C code is compiled into a shared library to be accessible by Python. While SCons is used in the root of the repository, `libsafety_py.py` provides a utility function `_build_libsafety` to compile the library on the fly for the test environment.

**Diagram: libsafety.so Build and Loading**

```mermaid
flowchart TD
    SAFC["opendbc/safety/tests/libsafety/safety.c\n(Wrapper for safety.h)"]
    LIBSOPY["opendbc/safety/tests/libsafety/libsafety_py.py\n(_build_libsafety)"]
    CC["System Compiler (cc)"]
    LIBSO["libsafety.so\n(Shared Library)"]
    CFFI["CFFI dlopen()"]
    PYTEST["Python Test Suite"]

    LIBSOPY -->|"defines CFLAGS/LDFLAGS"| CC
    SAFC --> CC
    CC -->|"produces"| LIBSO
    LIBSO --> CFFI
    CFFI --> PYTEST
```

Sources: [opendbc/safety/tests/libsafety/libsafety_py.py:13-37]()

### Compilation Flags
The `_build_libsafety` function [opendbc/safety/tests/libsafety/libsafety_py.py:13-37]() defines the build environment with notable flags:

| Flag | Purpose |
| :--- | :--- |
| `-nostdlib -fno-builtin` | Matches the bare-metal panda runtime environment. |
| `-fsanitize=undefined` | Catches undefined behavior at link/run time [opendbc/safety/tests/libsafety/libsafety_py.py:24](). |
| `-fprofile-arcs -ftest-coverage` | Generates `.gcda` / `.gcno` for `gcovr` coverage analysis [opendbc/safety/tests/libsafety/libsafety_py.py:27](). |
| `-DALLOW_DEBUG` | Enables debug safety modes in the C code [opendbc/safety/tests/libsafety/libsafety_py.py:27](). |

### C Interface Definition
The `ffi.cdef` block [opendbc/safety/tests/libsafety/libsafety_py.py:42-123]() declares the C functions and structures exposed to Python. This includes:
-   **Core Hooks**: `safety_rx_hook`, `safety_tx_hook`, `safety_fwd_hook` [opendbc/safety/tests/libsafety/libsafety_py.py:59-61]().
-   **State Setters/Getters**: `set_controls_allowed`, `set_safety_hooks`, `get_torque_meas_min/max`, `set_timer` [opendbc/safety/tests/libsafety/libsafety_py.py:62-104]().
-   **Initialization**: `init_tests()` resets internal C counters for a clean test state [opendbc/safety/tests/libsafety/libsafety_py.py:109]().

The `make_CANPacket` helper [opendbc/safety/tests/libsafety/libsafety_py.py:139-146]() handles the conversion of Python byte strings and addresses into the `CANPacket_t` bitfield structure used by the firmware.

---

## Common Test Infrastructure — `common.py`

The file `opendbc/safety/tests/common.py` defines reusable test base classes. Tests for each vehicle brand combine these classes via multiple inheritance to enforce standard safety properties.

**Diagram: Test Class Hierarchy and C-Linkage**

```mermaid
classDiagram
    class SafetyTestBase {
        +libsafety: libsafety_py.libsafety
        +_rx(msg) bool
        +_tx(msg) bool
    }
    class CarSafetyTest {
        +TX_MSGS: list
        +test_rx_hook()
        +test_tx_msgs_list()
    }
    class DriverTorqueSteeringSafetyTest {
        +DRIVER_TORQUE_ALLOWANCE: int
        +test_against_torque_driver()
    }
    class LongitudinalAccelSafetyTest {
        +MAX_ACCEL: float
        +test_accel_actuation_limits()
    }
    class AngleSteeringSafetyTest {
        +STEER_ANGLE_MAX: float
        +test_steer_angle_limits()
    }

    SafetyTestBase <|-- CarSafetyTest
    CarSafetyTest <|-- DriverTorqueSteeringSafetyTest
    CarSafetyTest <|-- LongitudinalAccelSafetyTest
    CarSafetyTest <|-- AngleSteeringSafetyTest
    
    SafetyTestBase --> libsafety_py : calls safety_rx_hook()
```

Sources: [opendbc/safety/tests/common.py:75-150](), [opendbc/safety/tests/common.py:151-200](), [opendbc/safety/tests/common.py:201-300]()

### Key Base Classes
-   **`CarSafetyTest`**: Provides standard tests for CAN message lists (`TX_MSGS`), relay malfunction checks, and forwarding logic (`safety_fwd_hook`).
-   **`DriverTorqueSteeringSafetyTest`**: Validates that steering torque commands stay within limits relative to the driver's input torque. Used by Rivian [opendbc/safety/tests/test_rivian.py:25](), Hyundai [opendbc/safety/tests/test_hyundai.py:48](), and Volkswagen PQ [opendbc/safety/tests/test_volkswagen_pq.py:17]().
-   **`LongitudinalAccelSafetyTest`**: Validates that acceleration requests are within the min/max bounds defined for the vehicle [opendbc/safety/tests/common.py:151-200]().
-   **`AngleSteeringSafetyTest`**: Validates angle-based steering limits, used for Tesla [opendbc/safety/tests/test_tesla.py:29]() and Toyota [opendbc/safety/tests/test_toyota.py:160]().

### `CANPackerSafety`
The `CANPackerSafety` class [opendbc/safety/tests/common.py:44-50]() extends the standard `CANPacker` to produce `CANPacket_t` objects. It includes a `make_can_msg_safety` method that can optionally apply a `fix_checksum` function to the data before packetization [opendbc/safety/tests/common.py:45]().

---

## Per-Manufacturer Implementation

Individual vehicle tests inherit from the common base classes and define manufacturer-specific parameters and message generators.

### Example: Rivian
The Rivian safety test suite [opendbc/safety/tests/test_rivian.py:25-177]() defines:
-   **Checksums**: A custom `checksum` function to match Rivian's ESP and VDM message requirements [opendbc/safety/tests/test_rivian.py:12-22]().
-   **Message Structures**: Helpers like `_torque_cmd_msg` [opendbc/safety/tests/test_rivian.py:49-51]() and `_accel_msg` [opendbc/safety/tests/test_rivian.py:77-79]() that use `CANPackerSafety`.
-   **Dynamic Limits**: Rivian uses a dynamic max torque limit based on speed, which is validated by checking two speed sources [opendbc/safety/tests/test_rivian.py:59-61]().

### Example: Volkswagen MEB
The VW MEB tests [opendbc/safety/tests/test_volkswagen_meb.py:33-180]() demonstrate testing for:
-   **Curvature Steering**: Inherits from `common.CurvatureSteeringSafetyTest` [opendbc/safety/tests/test_volkswagen_meb.py:33]().
-   **Power Limits**: `test_power_limit` ensures that the `Power` signal in `HCA_03` is gated correctly during engagement and wind-down [opendbc/safety/tests/test_volkswagen_meb.py:53-77]().
-   **Redundant Speed**: Validates redundant speed sources by sampling `ESC_51` and `ESP_21` [opendbc/safety/tests/test_volkswagen_meb.py:146-161]().

---

## Coverage and Validation Pipeline

### `test.sh` Coverage Pipeline
The `test.sh` script [opendbc/safety/tests/test.sh:1-38]() automates the execution of the full test suite and enforces 100% line coverage.

1.  **Reset**: Deletes old `.gcda` files [opendbc/safety/tests/test.sh:10]().
2.  **Execute**: Runs `python -m unittest discover` to trigger the Python tests [opendbc/safety/tests/test.sh:13]().
3.  **Report**: Uses `gcovr` to aggregate coverage data into an HTML report if the `--report` flag is passed [opendbc/safety/tests/test.sh:25-29]().
4.  **Enforce**: The script fails if coverage is under 100% using the `--fail-under-line=100` flag [opendbc/safety/tests/test.sh:32]().

### Mutation Testing
Mutation testing is used to ensure the tests are "high quality" (i.e., they actually catch logic errors).
-   **MISRA Mutation**: `test_mutation.py` [opendbc/safety/tests/misra/test_mutation.py:1-71]() applies specific code transformations and verifies that the static analysis tools detect them.
-   **Mull Workflow**: The repository supports mutation testing via `mull`, which injects mutants into the LLVM IR and runs the test suite to see if they are "killed" (detected).

### Safety Replay
The `safety_replay` tools allow replaying real drive logs through the safety library to ensure production behavior matches the test environment.
-   **`helpers.py`**: Provides `package_can_msg` to convert log messages into `CANPacket` format [opendbc/safety/tests/safety_replay/helpers.py:36-41]().
-   **`replay_drive.py`**: A script that iterates through a drive log, passing each CAN message to `safety_rx_hook` and `safety_tx_hook` to verify no safety violations occur during a known-good drive [opendbc/safety/tests/safety_replay/replay_drive.py:17-64]().

Sources:
- [opendbc/safety/tests/test.sh:1-38]()
- [opendbc/safety/tests/common.py:1-150]()
- [opendbc/safety/tests/test_rivian.py:1-177]()
- [opendbc/safety/tests/test_volkswagen_meb.py:1-180]()
- [opendbc/safety/tests/safety_replay/helpers.py:1-41]()
- [opendbc/safety/tests/safety_replay/replay_drive.py:1-64]()

---

# Page: Vehicle Fingerprinting and Identification

# Vehicle Fingerprinting and Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/can/tests/test_dbc_parser.py](opendbc/can/tests/test_dbc_parser.py)
- [opendbc/car/body/fingerprints.py](opendbc/car/body/fingerprints.py)
- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/chrysler/interface.py](opendbc/car/chrysler/interface.py)
- [opendbc/car/ecu_addrs.py](opendbc/car/ecu_addrs.py)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/fw_versions.py](opendbc/car/fw_versions.py)
- [opendbc/car/honda/carstate.py](opendbc/car/honda/carstate.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/honda/interface.py](opendbc/car/honda/interface.py)
- [opendbc/car/honda/values.py](opendbc/car/honda/values.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/isotp_parallel_query.py](opendbc/car/isotp_parallel_query.py)
- [opendbc/car/mazda/fingerprints.py](opendbc/car/mazda/fingerprints.py)
- [opendbc/car/nissan/fingerprints.py](opendbc/car/nissan/fingerprints.py)
- [opendbc/car/nissan/interface.py](opendbc/car/nissan/interface.py)
- [opendbc/car/subaru/fingerprints.py](opendbc/car/subaru/fingerprints.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/tests/test_can_fingerprint.py](opendbc/car/tests/test_can_fingerprint.py)
- [opendbc/car/tests/test_routes.py](opendbc/car/tests/test_routes.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/uds.py](opendbc/car/uds.py)
- [opendbc/car/vin.py](opendbc/car/vin.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)

</details>



## Purpose and Scope

This document describes the vehicle fingerprinting and identification system in opendbc, which automatically determines the exact car model by querying Electronic Control Units (ECUs) for their firmware versions and matching them against a known database. This system enables the platform to automatically configure itself for the correct vehicle without manual user selection.

For information about how the identified vehicle is used to initialize car-specific parameters and control interfaces, see [Car Interface Architecture]().

## System Overview

Vehicle fingerprinting is a multi-step process that queries ECUs via UDS (Unified Diagnostic Services) protocol, collects firmware version strings, and matches them against a comprehensive database. The system supports both exact matching (for known firmware combinations) and fuzzy matching (for new or unrecorded firmware variants).

### Natural Language to Code Entity Mapping: Identification Flow

The following diagram maps high-level system operations to specific code entities within the `opendbc/car` directory.

| System Name | Code Entity | File Path |
|:---|:---|:---|
| **Query Config** | `FwQueryConfig` | [opendbc/car/fw_query_definitions.py:84-118]() |
| **Parallel Query** | `IsoTpParallelQuery` | [opendbc/car/isotp_parallel_query.py:11-23]() |
| **Exact Matcher** | `match_fw_to_car_exact` | [opendbc/car/fw_versions.py:104-144]() |
| **Fuzzy Matcher** | `match_fw_to_car_fuzzy` | [opendbc/car/fw_versions.py:54-102]() |
| **Firmware DB** | `FW_VERSIONS` | [opendbc/car/hyundai/fingerprints.py:11-12]() |

```mermaid
graph TB
    subgraph "Vehicle Hardware"
        EPS["EPS ECU<br/>(0x7d4, 0x7a1, 0x742)"]
        ENGINE["Engine ECU<br/>(0x7e0, 0x700)"]
        ABS["ABS ECU<br/>(0x7b0, 0x747, 0x740)"]
        RADAR["Radar ECU<br/>(0x7d0, 0x750, 0x753)"]
        CAMERA["Camera ECU<br/>(0x7c4, 0x750, 0x707)"]
    end
    
    subgraph "UDS Query Layer"
        FW_QUERY_CONFIG["FwQueryConfig<br/>Brand-specific queries"]
        REQUEST["Request objects<br/>StdQueries + custom"]
        GET_FW["get_fw_versions_ordered()<br/>Sends UDS requests"]
    end
    
    subgraph "Response Collection"
        LIVE_FW["LiveFwVersions<br/>dict[AddrType, set[bytes]]"]
        CAR_FW["CarParams.carFw<br/>List[CarFw]"]
    end
    
    subgraph "Matching Engine"
        BUILD_DICT["build_fw_dict()<br/>Organize responses"]
        MATCH_EXACT["match_fw_to_car_exact()<br/>Exact matching"]
        MATCH_FUZZY["match_fw_to_car_fuzzy()<br/>Fuzzy matching"]
    end
    
    subgraph "Firmware Database"
        FW_VERSIONS_DICT["FW_VERSIONS<br/>dict[CAR, dict[EcuAddrSubAddr, list[bytes]]]"]
    end
    
    subgraph "Output"
        CAR_CANDIDATE["CAR platform enum<br/>(e.g. CAR.HONDA_ACCORD)"]
        CP["CarParams<br/>Configured parameters"]
    end
    
    EPS --> GET_FW
    ENGINE --> GET_FW
    ABS --> GET_FW
    RADAR --> GET_FW
    CAMERA --> GET_FW
    
    FW_QUERY_CONFIG --> REQUEST
    REQUEST --> GET_FW
    
    GET_FW --> LIVE_FW
    LIVE_FW --> CAR_FW
    
    CAR_FW --> BUILD_DICT
    BUILD_DICT --> MATCH_EXACT
    
    FW_VERSIONS_DICT --> MATCH_EXACT
    
    MATCH_EXACT -->|"No match"| MATCH_FUZZY
    MATCH_EXACT -->|"Match found"| CAR_CANDIDATE
    MATCH_FUZZY --> CAR_CANDIDATE
    
    CAR_CANDIDATE --> CP
```

**Sources:** [opendbc/car/fw_versions.py:54-144](), [opendbc/car/fw_query_definitions.py:84-118](), [opendbc/car/isotp_parallel_query.py:11-23]()

## Firmware Version Database Structure

The core of the fingerprinting system is the `FW_VERSIONS` database, maintained separately for each manufacturer in their respective `fingerprints.py` files.

### Database Schema

The structure is a nested dictionary where the top-level keys are members of the brand's `CAR` enum.

```mermaid
graph LR
    subgraph "FW_VERSIONS Dictionary"
        CAR_KEY["CAR.HYUNDAI_AZERA_6TH_GEN<br/>Platform enum"]
        ECU_DICT["ECU Dictionary"]
    end
    
    subgraph "ECU Address Tuple"
        ECU_TYPE["Ecu.eps<br/>ECU type enum"]
        ADDR["0x7d4<br/>CAN address"]
        SUBADDR["None<br/>Sub-address"]
    end
    
    subgraph "Firmware List"
        FW1["b'\xf1\x00IG MDPS C 1.00...'"]
        FW2["b'\xf1\x00IG MDPS C 1.00...'"]
    end
    
    CAR_KEY --> ECU_DICT
    ECU_DICT --> ECU_TYPE
    ECU_TYPE --> ADDR
    ADDR --> SUBADDR
    SUBADDR --> FW1
    SUBADDR --> FW2
```

**Type Definitions:**
- `EcuAddrSubAddr = tuple[Ecu, int, int | None]` - Identifies a specific ECU by type, address, and optional sub-address [opendbc/car/fw_query_definitions.py:11-16]().
- `FW_VERSIONS` - A dictionary mapping `CAR` enum members to a dictionary of `EcuAddrSubAddr` keys and lists of firmware byte strings [opendbc/car/hyundai/fingerprints.py:11-12]().

**Example from Hyundai Azera:**
[opendbc/car/hyundai/fingerprints.py:12-23]()

| ECU Type | Address | Sub-Addr | Firmware Versions |
|----------|---------|----------|-------------------|
| `Ecu.fwdRadar` | 0x7d0 | None | `b'\xf1\x00IG__ SCC F-CU- 1.00 1.00 99110-G8100 '` |
| `Ecu.eps` | 0x7d4 | None | `b'\xf1\x00IG MDPS C 1.00 1.02 56310G8510\x00 4IGSC103'` |
| `Ecu.fwdCamera` | 0x7c4 | None | `b'\xf1\x00IG MFC AT MES LHD 1.00 1.04 99211-G8100 200511'` |

**Sources:** [opendbc/car/hyundai/fingerprints.py:12-23](), [opendbc/car/honda/fingerprints.py:13-30](), [opendbc/car/toyota/fingerprints.py:7-33](), [opendbc/car/volkswagen/fingerprints.py:10-60]()

## ECU Query Process

The system uses UDS (Unified Diagnostic Services) to query ECUs. Each brand defines a `FW_QUERY_CONFIG` to specify which addresses to query and what data IDs to request.

### Query Configuration

`FwQueryConfig` [opendbc/car/fw_query_definitions.py:84-118]() contains:
- `requests`: A list of `Request` objects defining the UDS service and ID.
- `non_essential_ecus`: ECUs that may be missing without failing an exact match.
- `extra_ecus`: ECUs queried for data collection but not used for fingerprinting.

### Standard UDS Queries
Common queries are encapsulated in the `Request` class [opendbc/car/fw_query_definitions.py:48-69]():
- **Tester Present**: Service `0x3E`.
- **Read Data By Identifier**: Service `0x22`.
- **Standard IDs**: `0xF191` (Hardware Number), `0xF195` (Software Version).

**Sources:** [opendbc/car/fw_query_definitions.py:31-69](), [opendbc/car/honda/values.py:7]()

## Matching Algorithms

### Exact Matching
`match_fw_to_car_exact` [opendbc/car/fw_versions.py:104-144]() iterates through all candidates in `FW_VERSIONS`.
- A candidate is valid if every observed firmware version for an ECU matches one of the entries in the database for that `(Ecu, Address, SubAddress)` key.
- If an ECU is missing, it must be either non-essential or not in the `ESSENTIAL_ECUS` list.

### Fuzzy Matching
`match_fw_to_car_fuzzy` [opendbc/car/fw_versions.py:54-102]() provides a fallback when exact matches fail.
- It builds a lookup table from `(address, sub_address, fw)` to candidate cars.
- It excludes certain common ECUs like `Ecu.fwdCamera` and `Ecu.fwdRadar` to avoid false positives.
- A match is returned if at least 2 ECUs uniquely identify a single car model [opendbc/car/fw_versions.py:96]().

**Sources:** [opendbc/car/fw_versions.py:54-144]()

## Maintenance Tools

### format_fingerprints.py
The `format_fingerprints.py` tool is used to maintain the `fingerprints.py` files across all car folders. It ensures:
- Firmware strings are sorted consistently.
- Duplicates are removed.
- The `FW_VERSIONS` dictionary is pretty-printed for readability.

**Sources:** [opendbc/car/hyundai/fingerprints.py:1](), [opendbc/car/honda/fingerprints.py:1](), [opendbc/car/toyota/fingerprints.py:1](), [opendbc/car/volkswagen/fingerprints.py:1]()

## Identification Summary

The fingerprinting system transitions from raw CAN data and UDS responses to a specific `CarParams` configuration.

| Component | Code Identifier | Role |
|:---|:---|:---|
| **Entry Point** | `fingerprint()` | Orchestrates VIN, ECU, and CAN detection. |
| **Data Struct** | `CarFw` | Cap'n Proto struct storing ECU type, address, and version. |
| **VIN Query** | `get_vin()` | Retrieves the 17-character VIN [opendbc/car/vin.py:75](). |
| **CAN Matcher** | `can_fingerprint()` | Fallback matching using CAN message IDs/lengths. |

**Sources:** [opendbc/car/fw_versions.py:1-200](), [opendbc/car/vin.py:75]()

---

# Page: Car Interface Architecture

# Car Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/gm/carcontroller.py](opendbc/car/gm/carcontroller.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/secoc.py](opendbc/car/secoc.py)
- [opendbc/car/structs.py](opendbc/car/structs.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)

</details>



## Purpose and Scope

This page describes the overall architecture of `opendbc/car/`: the shared data structures, abstract base classes, and standard per-brand package layout that form the high-level car interface layer. This layer sits between the raw CAN bus and openpilot's planning and control logic.

Related pages:
- For full documentation of each type and base class method, see [Base Interfaces and Data Structures](#5.1).
- For how brand-specific `CarState` and `CarController` classes implement the pattern, see [CarState and CarController Pattern](#5.2).
- For the lateral torque TOML calibration files, see [Lateral Tuning Data](#5.3).
- For how the car model is identified before parameters are built, see [Vehicle Fingerprinting and Identification](#4).
- For how CAN messages are parsed and packed, see [CAN Communication and DBC Processing](#2.2).

---

## Per-Brand Package Structure

Each supported manufacturer is a Python package under `opendbc/car/`. Every package follows the same layout:

| File | Primary Symbol(s) | Inherits From | Role |
|------|-------------------|---------------|------|
| `values.py` | `CAR` (enum), `CarControllerParams` | — | Platform configs, brand flags, DBC name map |
| `fingerprints.py` | `FW_VERSIONS` (dict) | — | Firmware bytes → `CAR` member map |
| `carstate.py` | `CarState` | `CarStateBase` | Decodes CAN signals into a `CarState` struct |
| `carcontroller.py` | `CarController` | `CarControllerBase` | Encodes a `CarControl` struct into CAN messages |
| `interface.py` | `CarInterface` | `CarInterfaceBase` | Builds `CarParams`; owns the `CS` and `CC` instances |
| `radar_interface.py` | `RadarInterface` | `RadarInterfaceBase` | Processes radar CAN data into `RadarData` (optional) |

The base classes live in `opendbc/car/interfaces.py` [opendbc/car/interfaces.py:80-371](). All data types are defined as Cap'n Proto schemas in `opendbc/car/car.capnp` [opendbc/car/car.capnp:1-152]() and loaded via `opendbc/car/structs.py` [opendbc/car/structs.py:1-16]().

**Diagram: Package Layout and Class Relationships**

```mermaid
flowchart TD
    subgraph base["opendbc/car/interfaces.py"]
        CIB["CarInterfaceBase"]
        CSB["CarStateBase"]
        CCB["CarControllerBase"]
        RIB["RadarInterfaceBase"]
    end

    subgraph dtypes["opendbc/car/car.capnp + structs.py"]
        CP_t["CarParams"]
        CS_t["CarState"]
        CC_t["CarControl"]
        RD_t["RadarData"]
    end

    subgraph brand["opendbc/car/brand/"]
        CI["CarInterface\ninterface.py"]
        CS["CarState\ncarstate.py"]
        CC["CarController\ncarcontroller.py"]
        RI["RadarInterface\nradar_interface.py"]
        VAL["CAR, DBC, CarControllerParams\nvalues.py"]
        FP["FW_VERSIONS\nfingerprints.py"]
    end

    CIB -->|"subclass"| CI
    CSB -->|"subclass"| CS
    CCB -->|"subclass"| CC
    RIB -->|"subclass"| RI

    CI -->|"CarState ="| CS
    CI -->|"CarController ="| CC
    CI -->|"RadarInterface ="| RI

    VAL -->|"used by"| CI
    VAL -->|"used by"| CS
    VAL -->|"used by"| CC
    FP -->|"used by"| CI

    CI -->|"builds"| CP_t
    CS -->|"produces"| CS_t
    CC -->|"consumes"| CC_t
    RI -->|"produces"| RD_t
```

Sources: [opendbc/car/interfaces.py:95-113](), [opendbc/car/gm/interface.py:23-26](), [opendbc/car/structs.py:1-16]()

---

## Data Structures

The four primary types are defined in `car.capnp` [opendbc/car/car.capnp:1-152]() and exposed as capnp Python objects through `structs.py` [opendbc/car/structs.py:8-11]().

**Diagram: Data Type Flow Through the Interface Layer**

```mermaid
flowchart LR
    CAN["Raw CAN Packets"]
    CSup["CarStateBase.update()"]
    CSout["structs.CarState"]
    OP["openpilot"]
    CCin["structs.CarControl"]
    CCup["CarControllerBase.update()"]
    OUT["structs.CarControl.Actuators\n+ list[CanData]"]
    CP["structs.CarParams\n(built once at startup)"]

    CAN --> CSup --> CSout --> OP
    OP --> CCin --> CCup --> OUT
    CP -->|"configures"| CSup
    CP -->|"configures"| CCup
```

Sources: [opendbc/car/car.capnp:155-220](), [opendbc/car/structs.py:8-11]()

### `CarState`

[opendbc/car/car.capnp:155-220]() — Populated by `CarStateBase.update()` once per frame. Nested types include `WheelSpeeds`, `CruiseState`, `GearShifter` (enum), and `ButtonEvent`.

| Group | Key Fields |
|-------|-----------|
| Speed | `vEgo`, `aEgo`, `vEgoRaw`, `vEgoCluster`, `yawRate`, `standstill` |
| Pedals | `gasPressed`, `brakePressed`, `regenBraking`, `parkingBrake`, `brakeHoldActive` |
| Steering | `steeringAngleDeg`, `steeringTorque`, `steeringTorqueEps`, `steeringPressed`, `steerFaultTemporary`, `steerFaultPermanent` |
| Cruise | `cruiseState.enabled`, `cruiseState.available`, `cruiseState.speed` |
| Gear | `gearShifter` — enum values: park / reverse / neutral / drive / sport / low / eco / manumatic [opendbc/car/interfaces.py:32-42]() |
| Safety | `espDisabled`, `accFaulted`, `stockAeb`, `stockFcw`, `espActive` |
| CAN health | `canValid`, `canTimeout`, `canErrorCounter` |

### `CarControl`

[opendbc/car/car.capnp:342-445]() (Refers to structure in schema) — Sent from openpilot to `CarController.update()` each frame.

| Group | Key Fields |
|-------|-----------|
| State | `enabled`, `latActive`, `longActive` |
| Lateral actuators | `actuators.torque` [-1,1], `actuators.steeringAngleDeg`, `actuators.curvature` |
| Longitudinal actuators | `actuators.accel` (m/s²), `actuators.longControlState` (off/pid/stopping/starting) |
| HUD | `hudControl.setSpeed`, `hudControl.visualAlert` |

### `CarParams`

[opendbc/car/car.capnp:456-736]() (Refers to structure in schema) — Built once during fingerprinting; drives all runtime control behavior.

| Group | Key Fields |
|-------|-----------|
| Identity | `brand`, `carFingerprint`, `carFw` |
| Safety | `safetyConfigs` (list of `SafetyModel` + `safetyParam`), `flags` |
| Dynamics | `mass`, `wheelbase`, `steerRatio`, `centerToFront`, `rotationalInertia`, `tireStiffnessFront`, `tireStiffnessRear` |
| Control | `minEnableSpeed`, `minSteerSpeed`, `steerControlType` (torque/angle), `openpilotLongitudinalControl` |

---

## Abstract Base Classes

All four base classes are defined in [opendbc/car/interfaces.py](). Brand-specific classes subclass exactly one each.

**Diagram: Class Hierarchy and Key Methods**

```mermaid
classDiagram
    class CarInterfaceBase {
        +CS CarStateBase
        +CC CarControllerBase
        +can_parsers dict
        +frame int
        +apply() tuple
        +get_params() CarParams
        +_get_params() CarParams
        +get_std_params() CarParams
        +init()
        +deinit()
    }
    class CarStateBase {
        +CP CarParams
        +out CarState
        +update() CarState
        +get_can_parsers() dict
    }
    class CarControllerBase {
        +CP CarParams
        +frame int
        +update() tuple
    }
    class RadarInterfaceBase {
        +CP CarParams
        +pts dict
        +frame int
        +update() RadarDataT
    }
    CarInterfaceBase --> CarStateBase : "owns self.CS"
    CarInterfaceBase --> CarControllerBase : "owns self.CC"
```

Sources: [opendbc/car/interfaces.py:80-371]()

### `CarInterfaceBase`

[opendbc/car/interfaces.py:95-265]()

The top-level orchestrator for a brand. Brand-specific `CarInterface` implementations must override `_get_params` (abstract, static) to return a fully configured `CarParams` [opendbc/car/interfaces.py:157-161]().

`__init__` [opendbc/car/interfaces.py:102-112]() creates `self.CS = self.CarState(CP)` and `self.CC = self.CarController(dbc_names, CP)`.

### `CarStateBase`

[opendbc/car/interfaces.py:267-360]() (Refers to base class in file)

Subclasses implement the logic to update the `CarState` struct from CAN parsers. The base class provides common utilities for gear mapping [opendbc/car/interfaces.py:32-42]() and speed/steering processing.

### `CarControllerBase`

[opendbc/car/interfaces.py:363-371]()

Subclasses implement `update(CC, CS, now_nanos)` [opendbc/car/interfaces.py:370-371](). This method returns the post-rate-limit `Actuators` and a list of `CanData` packets to be transmitted [opendbc/car/gm/carcontroller.py:40-143]().

---

## `CarParams` Build Pipeline

`get_params` [opendbc/car/interfaces.py:131-155]() is a classmethod that assembles a complete `CarParams` in four stages:

1. **`get_std_params`**: Sets safe default values and basic longitudinal limits.
2. **Platform Specs**: Applies `mass`, `wheelbase`, and `steerRatio` from the `PlatformConfig` defined in `values.py` [opendbc/car/interfaces.py:135-143]().
3. **`_get_params`**: The brand-specific implementation sets safety configs, tuning, and manufacturer-specific flags [opendbc/car/interfaces.py:145]().
4. **Derived Dynamics**: Computes `rotationalInertia` and `tireStiffness` based on the final mass and wheelbase [opendbc/car/interfaces.py:152-153]().

Sources: [opendbc/car/interfaces.py:131-155](), [opendbc/car/gm/interface.py:88-149]()

---

## Torque Parameter Loading

[opendbc/car/interfaces.py:49-75]()

`get_torque_params()` is a `@cache`d function that merges three TOML files:
- `params.toml`: Primary measured data [opendbc/car/interfaces.py:28]().
- `override.toml`: Per-model exceptions [opendbc/car/interfaces.py:29, opendbc/car/torque_data/override.toml:1-115]().
- `substitute.toml`: Aliases one car to another car's entry [opendbc/car/interfaces.py:30, opendbc/car/torque_data/substitute.toml:1-89]().

These parameters are used to configure lateral tuning, specifically determining `LAT_ACCEL_FACTOR`, `MAX_LAT_ACCEL_MEASURED`, and `FRICTION` [opendbc/car/torque_data/override.toml:1]().

Sources: [opendbc/car/interfaces.py:49-75](), [opendbc/car/torque_data/override.toml:1-114](), [opendbc/car/torque_data/substitute.toml:1-88]()

---

## SecOC Module

[opendbc/car/secoc.py:1-49]() — Provides AES-CMAC message authentication for vehicles requiring Secure Onboard Communication. `add_mac` [opendbc/car/secoc.py:7-34]() handles the construction of freshness values and CMAC calculation for authenticated CAN messages.

Sources: [opendbc/car/secoc.py:1-49]()

---

# Page: Base Interfaces and Data Structures

# Base Interfaces and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-uv-lock.yml](.github/workflows/update-uv-lock.yml)
- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/ccp.py](opendbc/car/ccp.py)
- [opendbc/car/gm/carcontroller.py](opendbc/car/gm/carcontroller.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/isotp.py](opendbc/car/isotp.py)
- [opendbc/car/secoc.py](opendbc/car/secoc.py)
- [opendbc/car/structs.py](opendbc/car/structs.py)
- [opendbc/car/tests/test_vehicle_model.py](opendbc/car/tests/test_vehicle_model.py)
- [opendbc/car/vehicle_model.py](opendbc/car/vehicle_model.py)
- [opendbc/car/xcp.py](opendbc/car/xcp.py)

</details>



This page documents the foundational abstract base classes and data structures that define the standardized interface for all vehicle manufacturer implementations in OpenDBC. These components provide the common API that enables modular integration of different vehicle brands while maintaining consistent behavior and safety guarantees.

## Core Data Structures

OpenDBC uses Cap'n Proto serialization to define structured data types that flow through the vehicle interface system. These are defined in `car.capnp` and exposed via `structs.py` as Python classes.

### Code-to-System Mapping: Data Structures
The following diagram maps the high-level system concepts to the specific Cap'n Proto structs used in the codebase.

```mermaid
graph TD
    subgraph "car.capnp (Code Entity Space)"
        CP_Struct["struct CarParams"]
        CS_Struct["struct CarState"]
        CC_Struct["struct CarControl"]
        RD_Struct["struct RadarData"]
    end
    
    subgraph "Vehicle System Concepts (Natural Language Space)"
        StaticConfig["Vehicle Configuration & Capabilities"]
        SensorData["Real-time Telemetry & Sensor State"]
        ControlCmds["Desired Actuation & HUD Commands"]
        RadarPoints["Obstacle Detection & Tracking"]
    end
    
    StaticConfig --- CP_Struct
    SensorData --- CS_Struct
    ControlCmds --- CC_Struct
    RadarPoints --- RD_Struct
    
    subgraph "Python API (structs.py)"
        CarParams["structs.CarParams"]
        CarState["structs.CarState"]
        CarControl["structs.CarControl"]
    end
    
    CP_Struct --> CarParams
    CS_Struct --> CarState
    CC_Struct --> CarControl
```
Sources: [opendbc/car/car.capnp:4-435](), [opendbc/car/structs.py:5-16]()

### Key Data Structures Detail

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `CarParams` | Static vehicle configuration | `mass`, `wheelbase`, `steerRatio`, `minSteerSpeed`, `safetyConfigs` [opendbc/car/car.capnp:596-750]() |
| `CarState` | Real-time sensor readings | `vEgo`, `steeringAngleDeg`, `gasPressed`, `brakePressed`, `gearShifter`, `buttonEvents` [opendbc/car/car.capnp:155-222]() |
| `CarControl` | Commands to the vehicle | `actuators` (gas, brake, steer, accel), `hudControl`, `cruiseControl` [opendbc/car/car.capnp:378-435]() |
| `RadarData` | Object detection data | `points` (List of `RadarPoint` with `dRel`, `yRel`, `vRel`) [opendbc/car/car.capnp:337-376]() |
| `ButtonEvent` | User button interactions | `pressed`, `type` (e.g., cancel, resume, setCruise) [opendbc/car/car.capnp:224-245]() |

## Base Interface Classes

The interface system is built around abstract base classes defined in `interfaces.py`. These define the contract for brand-specific implementations.

### CarInterfaceBase
The primary coordinator for a vehicle brand. It handles the lifecycle of `CarState` and `CarController` instances [opendbc/car/interfaces.py:95-112]().

*   **`get_params()`**: A class method that populates a `CarParams` struct based on the vehicle `candidate` and its `fingerprint`. It scales rotational inertia and tire stiffness based on mass and wheelbase [opendbc/car/interfaces.py:131-155]().
*   **`apply()`**: Takes a `CarControl` struct and calls the `CarController.update()` to generate outgoing CAN messages [opendbc/car/interfaces.py:114-117]().
*   **`torque_from_lateral_accel_linear()`**: A default linear implementation for converting lateral acceleration to steering torque [opendbc/car/interfaces.py:179-183]().

### RadarInterfaceBase
An abstract base for processing radar CAN messages into a standardized `RadarData` format. It typically updates at a standard frequency of 20 Hz [opendbc/car/interfaces.py:80-92]().

Sources: [opendbc/car/interfaces.py:80-183]()

## Secure Communication (SecOC)

The `secoc.py` module implements the "Secure Onboard Communication" protocol, used for message authentication in modern vehicle networks.

*   **`add_mac()`**: Appends a Message Authentication Code (MAC) to a CAN message. It builds a 48-bit "Freshness Value" from trip, reset, and message counters, then calculates a truncated 28-bit CMAC using AES [opendbc/car/secoc.py:7-34]().
*   **`build_sync_mac()`**: Generates a synchronization MAC used to align freshness counters between ECUs [opendbc/car/secoc.py:37-49]().

Sources: [opendbc/car/secoc.py:1-49]()

## Vehicle Model and Dynamics

The `vehicle_model.py` module implements a dynamic bicycle model for vehicle lateral physics, based on the work of M. Guiggiani [opendbc/car/vehicle_model.py:1-14]().

### Code-to-System Mapping: Physics Model
This diagram shows how vehicle parameters in `CarParams` map to the physical constants used in the `VehicleModel` calculations.

```mermaid
graph LR
    subgraph "CarParams (structs.py)"
        Mass["mass"]
        Wheelbase["wheelbase"]
        Inertia["rotationalInertia"]
        StiffF["tireStiffnessFront"]
        StiffR["tireStiffnessRear"]
    end

    subgraph "VehicleModel (vehicle_model.py)"
        VM_m["self.m"]
        VM_l["self.l"]
        VM_j["self.j"]
        VM_cF["self.cF"]
        VM_cR["self.cR"]
    end

    Mass --- VM_m
    Wheelbase --- VM_l
    Inertia --- VM_j
    StiffF --- VM_cF
    StiffR --- VM_cR

    subgraph "Calculations"
        Curv["calc_curvature()"]
        Yaw["yaw_rate()"]
        Steer["get_steer_from_curvature()"]
    end

    VM_m --> Curv
    VM_l --> Curv
    Curv --> Yaw
    Curv --> Steer
```
Sources: [opendbc/car/vehicle_model.py:24-40](), [opendbc/car/vehicle_model.py:66-77](), [opendbc/car/vehicle_model.py:137-148]()

### Key Physics Functions
*   **`calc_curvature(sa, u, roll)`**: Calculates vehicle curvature ($1/m$) given steering angle, speed, and road roll, including roll compensation [opendbc/car/vehicle_model.py:66-77]().
*   **`steady_state_sol()`**: Switches between a kinematic model at low speeds ($< 0.1 m/s$) and a dynamic model at higher speeds [opendbc/car/vehicle_model.py:47-64]().
*   **`create_dyn_state_matrices()`**: Generates the state-space $A$ and $B$ matrices for the vehicle dynamics system [opendbc/car/vehicle_model.py:170-204]().

Sources: [opendbc/car/vehicle_model.py:1-229]()

## Diagnostic Protocols (XCP and CCP)

OpenDBC includes implementations for standard automotive calibration and measurement protocols.

*   **XCP (Universal Measurement and Calibration Protocol)**: Implemented in `xcp.py`. Supports `connect()`, `get_id()`, `get_seed()`, and `unlock()` for ECU memory access [opendbc/car/xcp.py:120-231]().
*   **CCP (CAN Calibration Protocol)**: Implemented in `ccp.py`. A legacy protocol used for data acquisition (DAQ) and memory transfer [opendbc/car/ccp.py:116-239]().
*   **ISO-TP**: A transport layer protocol implemented in `isotp.py` to handle segmented CAN messages longer than 8 bytes, supporting both standard and sub-addressed communication [opendbc/car/isotp.py:69-147]().

Sources: [opendbc/car/xcp.py:7-231](), [opendbc/car/ccp.py:40-239](), [opendbc/car/isotp.py:69-147]()

---

# Page: CarState and CarController Pattern

# CarState and CarController Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/__init__.py](opendbc/car/__init__.py)
- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/chrysler/carcontroller.py](opendbc/car/chrysler/carcontroller.py)
- [opendbc/car/ford/carcontroller.py](opendbc/car/ford/carcontroller.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/hyundai/carcontroller.py](opendbc/car/hyundai/carcontroller.py)
- [opendbc/car/hyundai/carstate.py](opendbc/car/hyundai/carstate.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/lateral.py](opendbc/car/lateral.py)
- [opendbc/car/mazda/carcontroller.py](opendbc/car/mazda/carcontroller.py)
- [opendbc/car/subaru/carcontroller.py](opendbc/car/subaru/carcontroller.py)
- [opendbc/car/toyota/carcontroller.py](opendbc/car/toyota/carcontroller.py)
- [opendbc/car/toyota/carstate.py](opendbc/car/toyota/carstate.py)
- [opendbc/car/toyota/toyotacan.py](opendbc/car/toyota/toyotacan.py)
- [opendbc/car/volkswagen/carstate.py](opendbc/car/volkswagen/carstate.py)

</details>



This document explains the standardized pattern used across all vehicle manufacturer implementations in `opendbc` for monitoring vehicle state and controlling vehicle actuators. Every manufacturer follows the same architectural pattern: `CarState` parses vehicle CAN messages into standardized state, `CarController` generates vehicle-specific control CAN messages, and the update cycle runs at fixed frequencies.

## Overview

Every brand package in `opendbc/car/<brand>/` implements the same three-class pattern:

| Class | Base Class | Responsibility |
|-------|-----------|----------------|
| `CarState` | `CarStateBase` | Parses CAN messages into `structs.CarState` |
| `CarController` | `CarControllerBase` | Converts `structs.CarControl` + `CarState` into CAN messages |
| `CarInterface` | `CarInterfaceBase` | Wires the above together; `_get_params()` builds `CarParams` |

Supporting infrastructure:
- **`CANParser`**: Decodes incoming CAN frames using DBC signal definitions [opendbc/car/toyota/carstate.py:54-56]().
- **`CANPacker`**: Encodes outgoing CAN frames using DBC signal definitions [opendbc/car/toyota/carcontroller.py:71-71]().

Each `CarInterface` subclass declares its implementations as class attributes, which `CarInterfaceBase` instantiates in its `__init__` method [opendbc/car/interfaces.py:108-112](). For example, in the GM implementation:

```python
# gm/interface.py
class CarInterface(CarInterfaceBase):
  CarState = CarState
  CarController = CarController
  RadarInterface = RadarInterface
```

Sources: [opendbc/car/gm/interface.py:23-26](), [opendbc/car/interfaces.py:95-113](), [opendbc/car/toyota/carcontroller.py:49-77](), [opendbc/car/toyota/carstate.py:25-54]()

## Class Hierarchy and Relationships

Each brand provides its own `CarState`, `CarController`, and `CarInterface` in `opendbc/car/<brand>/`. All share the same base classes from `opendbc/car/interfaces.py`.

**Title: CarState and CarController Class Hierarchy**

```mermaid
classDiagram
    class CarInterfaceBase["CarInterfaceBase\n(interfaces.py)"] {
        +CarState CS
        +CarController CC
        +dict can_parsers
        +get_params(candidate, fingerprint, car_fw, ...) CarParams
        +apply(CarControl, now_nanos) tuple
    }

    class CarStateBase["CarStateBase\n(interfaces.py)"] {
        <<abstract>>
        +update(can_parsers) CarState
        +get_can_parsers(CP) dict
        +update_speed_kf(v_ego_raw)
        +parse_wheel_speeds(ret, fl, fr, rl, rr)
        +parse_gear_shifter(gear)
    }

    class CarControllerBase["CarControllerBase\n(interfaces.py)"] {
        <<abstract>>
        +update(CC, CS, now_nanos) tuple
        +int frame
    }

    class VolkswagenCarState["volkswagen/carstate.py\nCarState(CarStateBase)"] {
        +update(can_parsers) CarState
        +update_mqb(pt_cp, cam_cp, ext_cp) CarState
    }

    class ToyotaCarState["toyota/carstate.py\nCarState(CarStateBase)"] {
        +FirstOrderFilter angle_offset
        +update(can_parsers) CarState
    }

    class HyundaiCarController["hyundai/carcontroller.py\nCarController(CarControllerBase)"] {
        +CarControllerParams params
        +CANPacker packer
        +update(CC, CS, now_nanos) tuple
    }

    class FordCarController["ford/carcontroller.py\nCarController(CarControllerBase)"] {
        +CANPacker packer
        +update(CC, CS, now_nanos) tuple
    }

    CarInterfaceBase <|-- HyundaiCarInterface
    CarStateBase <|-- VolkswagenCarState
    CarStateBase <|-- ToyotaCarState
    CarControllerBase <|-- HyundaiCarController
    CarControllerBase <|-- FordCarController

    CarInterfaceBase --> CarStateBase : "instantiates CS"
    CarInterfaceBase --> CarControllerBase : "instantiates CC"

    CarStateBase --> CANParser : "uses in update()"
    CarControllerBase --> CANPacker : "packer"
```

Sources: [opendbc/car/interfaces.py:80-165](), [opendbc/car/volkswagen/carstate.py:11-61](), [opendbc/car/toyota/carstate.py:25-54](), [opendbc/car/hyundai/carcontroller.py:51-65](), [opendbc/car/ford/carcontroller.py:35-51]()

## CarState Pattern Implementation

### Core Responsibilities

The `CarStateBase` class defines the standard interface for monitoring vehicle state. Each manufacturer implementation must implement the `update(can_parsers)` method to parse CAN messages into standardized state [opendbc/car/volkswagen/carstate.py:48-61]().

### Standard CarState Fields

All `CarState` implementations populate a standardized `structs.CarState` structure defined in `car.capnp` [opendbc/car/car.capnp:155-222]().

**Title: CarState Data Structure (Natural Language to Code Entity)**

```mermaid
graph TB
    CarState["structs.CarState (car.capnp)"] --> VehicleMotion["Vehicle Motion"]
    CarState --> UserInputs["User Inputs"] 
    CarState --> SystemStatus["System Status"]
    
    VehicleMotion --> vEgo["vEgo: filtered speed (m/s)"]
    VehicleMotion --> vEgoRaw["vEgoRaw: raw wheel speed"]
    VehicleMotion --> aEgo["aEgo: acceleration (m/s^2)"]
    VehicleMotion --> standstill["standstill: bool"]
    
    UserInputs --> steeringAngleDeg["steeringAngleDeg"]
    UserInputs --> steeringTorque["steeringTorque (Native CAN)"]
    UserInputs --> gasPressed["gasPressed: bool"]
    UserInputs --> brakePressed["brakePressed: bool"]
    UserInputs --> gearShifter["gearShifter: GearShifter enum"]
    
    SystemStatus --> cruiseState["cruiseState: CruiseState struct"]
    SystemStatus --> buttonEvents["buttonEvents: List(ButtonEvent)"]
    SystemStatus --> steerFaultTemporary["steerFaultTemporary: bool"]
```

Sources: [opendbc/car/car.capnp:155-222](), [opendbc/car/volkswagen/carstate.py:63-146](), [opendbc/car/toyota/carstate.py:54-145]()

### Implementation Example: CarInterface._get_params()

The `_get_params()` method is responsible for building a fully populated `CarParams` object based on the detected vehicle candidate and fingerprint. It is called by the base `get_params()` method which first populates standard platform specs [opendbc/car/interfaces.py:131-155]().

**Title: Hyundai CarParams Construction Flow**

```mermaid
graph TB
    Fingerprint["CAN Fingerprint"] --> GetParams["CarInterface.get_params()"]
    GetParams --> BaseSpecs["Load specs from PLATFORMS[candidate]"]
    BaseSpecs --> SubGetParams["CarInterface._get_params(ret, candidate, ...)"]
    
    SubGetParams --> CheckCANFD{"HyundaiFlags.CANFD?"}
    CheckCANFD -->|Yes| CANFDConfig["Set SafetyModel.hyundaiCanfd"]
    CheckCANFD -->|No| LegacyConfig["Set SafetyModel.hyundai"]
    
    SubGetParams --> LongConfig["Set openpilotLongitudinalControl"]
    SubGetParams --> LatConfig["Set lateralTuning (PID/Torque)"]
    
    LatConfig --> FinalRet["structs.CarParams"]
```

Sources: [opendbc/car/interfaces.py:131-161](), [opendbc/car/gm/interface.py:88-150](), [opendbc/car/hyundai/carstate.py:76-80]()

## CarController Pattern Implementation

### Core Responsibilities

The `CarController.update()` method converts `CarControl` structs into manufacturer-specific CAN messages. It receives the current `CarControl` (CC) and `CarState` (CS) [opendbc/car/toyota/carcontroller.py:78-79]().

**Title: CarController Data Flow (Natural Language to Code Entity)**

```mermaid
graph LR
    CC["structs.CarControl (CC)"] --> CCUpdate["CarController.update()"]
    CS["structs.CarState (CS)"] --> CCUpdate
    
    CCUpdate --> LatCtrl["Lateral Control Logic"]
    CCUpdate --> LongCtrl["Longitudinal Control Logic"]
    
    LatCtrl --> TorqueLimits["apply_driver_steer_torque_limits()"]
    LongCtrl --> PID["PIDController.update()"]
    
    TorqueLimits --> Packer["CANPacker.make_can_msg()"]
    PID --> Packer
    
    Packer --> CanSends["list[CanData]"]
```

Sources: [opendbc/car/toyota/carcontroller.py:78-160](), [opendbc/car/hyundai/carcontroller.py:65-126](), [opendbc/car/lateral.py:70-90]()

### Implementation Details: Steering Limits

Manufacturers apply specific limits to steering torque or angle to prevent faults and ensure safety:
- **Toyota**: Uses `apply_meas_steer_torque_limits` to compare commanded torque against the EPS motor torque [opendbc/car/toyota/carcontroller.py:106-107]().
- **Hyundai**: Uses `apply_driver_steer_torque_limits` to ensure commanded torque doesn't exceed driver override thresholds [opendbc/car/hyundai/carcontroller.py:70-71]().
- **Ford**: Applies curvature limits using `CurvatureSteeringLimits.apply_limits` to constrain lateral acceleration and jerk [opendbc/car/ford/carcontroller.py:91-92]().

### Implementation Details: Longitudinal Control

When `openpilotLongitudinalControl` is enabled:
- **Toyota**: Implements a PID controller in `CarController` that calculates desired acceleration, including pitch compensation filters [opendbc/car/toyota/carcontroller.py:62-69]().
- **Ford**: Compensates for engine creep at low speeds using `apply_creep_compensation` [opendbc/car/ford/carcontroller.py:122-123]().
- **Hyundai**: Sends `tester_present` messages to keep relevant ECUs (like the radar or ADAS ECU) disabled so openpilot can control longitudinal actuators [opendbc/car/hyundai/carcontroller.py:92-98]().

Sources: [opendbc/car/toyota/carcontroller.py:62-68](), [opendbc/car/hyundai/carcontroller.py:93-98](), [opendbc/car/ford/carcontroller.py:122](), [opendbc/car/lateral.py:49-67]()

---

# Page: Lateral Tuning Data

# Lateral Tuning Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)

</details>



## Purpose and Scope

This page documents the `torque_data/` directory, which contains three TOML files that supply lateral control tuning parameters for every supported vehicle platform. These parameters feed into the torque-based lateral controller used by openpilot when `lateralTuning` is set to `torque` mode.

This page covers the tuning data layer, its internal resolution logic, and how it is consumed by the vehicle interface code.

---

## The Three TOML Files

All three files share the same column legend, defined at the top of each file:

```toml
legend = ["LAT_ACCEL_FACTOR", "MAX_LAT_ACCEL_MEASURED", "FRICTION"]
```

| File | Role | Values |
|---|---|---|
| `opendbc/car/torque_data/params.toml` | Primary data; measured from logged driving data. | Floating-point tuples. |
| `opendbc/car/torque_data/override.toml` | Per-model manual exceptions; replaces entries in `params.toml`. | Floating-point tuples; `nan` where not applicable. |
| `opendbc/car/torque_data/substitute.toml` | Aliases; allows one model to reuse another model's parameters. | String → string mapping. |

Sources: [opendbc/car/torque_data/params.toml:1-1](), [opendbc/car/torque_data/override.toml:1-1](), [opendbc/car/torque_data/substitute.toml:1-1]()

---

## Parameter Definitions

### `LAT_ACCEL_FACTOR`
The scaling factor that converts a normalized torque command (in the range `[-1, 1]`) to a lateral acceleration in m/s². A higher value means a given torque command produces more lateral acceleration. For angle-control cars (Tesla, Nissan, Ford, some Toyota LTA, newer Subaru), this value is `nan` because the controller operates on steering angle rather than torque.

### `MAX_LAT_ACCEL_MEASURED`
The maximum lateral acceleration that was measured during data collection for this platform, in m/s². This defines the output ceiling for the controller. This value is meaningful for **both** torque-controlled and angle-controlled cars. In `override.toml`, angle-control cars often set this to a safe default like `1.5` or `2.5`.

### `FRICTION`
The friction term representing the static deadzone in the torque model. It accounts for the portion of EPS torque required to overcome internal steering friction rather than generating lateral acceleration. Like `LAT_ACCEL_FACTOR`, this is `nan` for angle-control cars.

Sources: [opendbc/car/torque_data/params.toml:1-81](), [opendbc/car/torque_data/override.toml:1-114]()

---

## Parameter Resolution Order

When a brand's `CarInterface` resolves parameters for a given car model (the `candidate`), it applies a specific precedence logic.

**Resolution diagram: lookup for a given car model**

```mermaid
graph TD
    subgraph "Natural Language Space"
    V["Vehicle Platform (e.g. HONDA_FREED)"]
    end

    subgraph "Code Entity Space"
    V --> SUB["substitute.toml Lookup"]
    SUB -->|"Found Alias"| ALIAS["Target Model (e.g. HONDA_ODYSSEY)"]
    SUB -->|"Not Found"| OVR["override.toml Lookup"]
    ALIAS --> OVR
    
    OVR -->|"Found"| OVR_VAL["Use Override Values"]
    OVR -->|"Not Found"| PAR["params.toml Lookup"]
    
    PAR -->|"Found"| PAR_VAL["Use Params Values"]
    PAR -->|"Not Found"| ERR["Missing Data Error"]
    
    OVR_VAL --> FIN["CarParams.lateralTuning.torque"]
    PAR_VAL --> FIN
    end
```

Sources: [opendbc/car/torque_data/substitute.toml:1-88](), [opendbc/car/torque_data/override.toml:1-114](), [opendbc/car/torque_data/params.toml:1-81]()

---

## `params.toml` — Measured Data

This file contains parameter sets derived statistically from logged vehicle data.

Representative entries:

| Car | LAT_ACCEL_FACTOR | MAX_LAT_ACCEL_MEASURED | FRICTION |
|---|---|---|---|
| `HONDA_ACCORD` | 1.689 | 0.325 | 0.212 |
| `HYUNDAI_SONATA` | 2.964 | 2.126 | 0.078 |
| `TOYOTA_CAMRY` | 2.057 | 1.758 | 0.109 |
| `VOLKSWAGEN_GOLF_MK7` | 1.375 | 1.581 | 0.202 |

Sources: [opendbc/car/torque_data/params.toml:13-13](), [opendbc/car/torque_data/params.toml:37-37](), [opendbc/car/torque_data/params.toml:62-62](), [opendbc/car/torque_data/params.toml:78-78]()

---

## `override.toml` — Manual Overrides

Entries in `override.toml` completely replace corresponding entries from `params.toml`.

### Angle-Control Exceptions
For cars where openpilot controls the steering angle directly, `LAT_ACCEL_FACTOR` and `FRICTION` are marked as `nan`.

```toml
"TESLA_MODEL_3" = [nan, 2.5, nan]
"NISSAN_ROGUE" = [nan, 1.5, nan]
"FORD_F_150_MK14" = [nan, 1.5, nan]
```

### Hand-Tuned New Support
Newly supported cars without a large data history are often manually tuned here:

```toml
"RAM_1500_5TH_GEN" = [2.0, 2.0, 0.05]
"RIVIAN_R1" = [2.8, 2.5, 0.07]
"GENESIS_G80_2ND_GEN_FL" = [2.5819, 2.5, 0.1124]
```

Sources: [opendbc/car/torque_data/override.toml:4-41](), [opendbc/car/torque_data/override.toml:47-47](), [opendbc/car/torque_data/override.toml:85-87]()

---

## `substitute.toml` — Parameter Aliasing

`substitute.toml` allows variant platforms to inherit the tuning of a "master" platform.

### Brand Examples

- **Mazda**: Most models map to the `MAZDA_CX9_2021` reference.
- **Toyota/Lexus**: Variants like `LEXUS_ES` map to `TOYOTA_CAMRY`.
- **Honda**: `HONDA_FREED` maps to `HONDA_ODYSSEY`.
- **Chrysler**: `DODGE_DURANGO` maps to `CHRYSLER_PACIFICA_2020`.

```toml
"MAZDA_3" = "MAZDA_CX9_2021"
"LEXUS_ES" = "TOYOTA_CAMRY"
"HONDA_FREED" = "HONDA_ODYSSEY"
"DODGE_DURANGO" = "CHRYSLER_PACIFICA_2020"
```

Sources: [opendbc/car/torque_data/substitute.toml:2-6](), [opendbc/car/torque_data/substitute.toml:8-8](), [opendbc/car/torque_data/substitute.toml:15-15](), [opendbc/car/torque_data/substitute.toml:49-49]()

---

## Data Consumption and Flow

The data is loaded during the `CarInterface._get_params()` call, which populates the `CarParams` object.

**System Data Flow Diagram**

```mermaid
flowchart LR
    subgraph "Data Storage"
    TOML["torque_data/*.toml"]
    end

    subgraph "Interface Layer"
    BASE["CarInterfaceBase.configure_torque_tune()"]
    HONDA["Honda CarInterface._get_params()"]
    TOYOTA["Toyota CarInterface._get_params()"]
    end

    subgraph "Output"
    CP["CarParams (structs.py)"]
    end

    TOML --> BASE
    BASE --> HONDA
    BASE --> TOYOTA
    HONDA --> CP
    TOYOTA --> CP
```

### Implementation Details
- **Parameter Loading**: The `CarParams` struct contains a `lateralTuning` union. When `torque` is selected, the TOML values are injected into the `torque` sub-struct.
- **Toyota Implementation**: Toyota uses `configure_torque_tune` to set up lateral acceleration limits based on the `MAX_LAT_ACCEL_MEASURED` value.
- **Test Routes**: Tuning parameters are validated against real-world logs defined in `opendbc/car/tests/routes.py` to ensure the model remains accurate across software updates.

Sources: [opendbc/car/structs.py:2-2](), [opendbc/car/tests/routes.py:41-47](), [opendbc/car/torque_data/params.toml:1-1]()

---

# Page: Manufacturer Implementations

# Manufacturer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yaml](.github/labeler.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [opendbc/car/chrysler/values.py](opendbc/car/chrysler/values.py)
- [opendbc/car/docs_definitions.py](opendbc/car/docs_definitions.py)
- [opendbc/car/fw_query_definitions.py](opendbc/car/fw_query_definitions.py)
- [opendbc/car/mg/__init__.py](opendbc/car/mg/__init__.py)
- [opendbc/car/mg/carcontroller.py](opendbc/car/mg/carcontroller.py)
- [opendbc/car/mg/carstate.py](opendbc/car/mg/carstate.py)
- [opendbc/car/mg/fingerprints.py](opendbc/car/mg/fingerprints.py)
- [opendbc/car/mg/interface.py](opendbc/car/mg/interface.py)
- [opendbc/car/mg/mgcan.py](opendbc/car/mg/mgcan.py)
- [opendbc/car/mg/values.py](opendbc/car/mg/values.py)
- [opendbc/car/rivian/values.py](opendbc/car/rivian/values.py)
- [opendbc/car/tests/test_fw_fingerprint.py](opendbc/car/tests/test_fw_fingerprint.py)
- [opendbc/car/values.py](opendbc/car/values.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [setup.sh](setup.sh)
- [test.sh](test.sh)

</details>



This page provides a technical overview of how different vehicle manufacturers are integrated into the OpenDBC framework. Each manufacturer implementation provides vehicle identification, CAN message definitions, safety parameters, and control logic specific to that manufacturer's vehicles. These implementations serve as the foundation for the standardized car interface system described in [Car Interface Architecture](#5).

## Core Implementation Pattern

Each manufacturer implementation follows a standardized pattern with specific Python classes and configuration structures. The implementations are organized under `opendbc/car/` with dedicated directories for each manufacturer.

### Manufacturer Implementation Structure

```mermaid
classDiagram
    class Platforms {
        <<abstract>>
        +create_dbc_map()
    }
    
    class CAR {
        <<Platforms>>
        +MANUFACTURER_MODEL_VARIANT
        +config: PlatformConfig
    }
    
    class PlatformConfig {
        +car_docs: CarDocs[]
        +specs: CarSpecs  
        +dbc_dict: DbcDict
        +flags: IntFlag
    }
    
    class CarControllerParams {
        +STEER_MAX: int
        +STEER_DELTA_UP: int
        +STEER_DELTA_DOWN: int
        +ACCEL_MIN: float
        +ACCEL_MAX: float
        +__init__(CP)
    }
    
    class FwQueryConfig {
        +requests: Request[]
        +non_essential_ecus: dict
        +extra_ecus: list
        +match_fw_to_car_fuzzy: Callable
    }
    
    Platforms <|-- CAR
    CAR --> PlatformConfig
    CAR --> CarControllerParams
    CAR --> FwQueryConfig
```

Sources: [opendbc/car/rivian/values.py:49-63](), [opendbc/car/chrysler/values.py:41-98](), [opendbc/car/fw_query_definitions.py:98-110]()

### Implemented Manufacturers

The following manufacturers have complete implementations in OpenDBC:

| Manufacturer | Key Models | Notable Features |
|--------------|------------|------------------|
| Honda/Acura | Civic, Accord, CR-V, Pilot | Bosch vs Nidec variants |
| Toyota/Lexus | Prius, Camry, RAV4 | TSS 2.0 systems, SecOC |
| Hyundai/Kia | Sonata, Ioniq 5, EV6 | CAN FD vs Legacy CAN |
| Volkswagen | Golf, ID.4, Audi A3 | MQB vs MLB vs MEB platforms |
| Ford | F-150, Mach-E | Co-Pilot360, Curvature limiting |
| Tesla | Model 3, Model Y | Autopark state handling |
| Rivian | R1T, R1S | Gen 2, Torque-based lateral control |
| Chrysler | Pacifica, Ram 1500 | CUSW vs RAM platform support |
| GM | Bolt, Volt, Silverado | SDGM vs Legacy architectures |
| Nissan | Leaf, Ariya | ProPILOT Assist |

Sources: [opendbc/car/values.py:1-22](), [opendbc/car/rivian/values.py:49-63](), [opendbc/car/chrysler/values.py:41-98]()

## Standard Implementation Components

All manufacturer implementations include these core components with manufacturer-specific customizations:

### Core Classes and Their Roles

| Class/Component | Purpose | Implementation Details |
|-----------------|---------|----------------------|
| `CAR(Platforms)` | Vehicle model enumeration | Platform configurations with `CarDocs`, `CarSpecs`, DBC mappings |
| `CarControllerParams` | Control parameter definitions | Steering limits, acceleration bounds, safety thresholds |
| `*Flags(IntFlag)` | Feature and variant flags | Vehicle capabilities, hardware variants (e.g., `RivianFlags.GEN2`) |
| `CarState` | CAN Signal Parsing | Inherits from `CarStateBase` to update vehicle state from CAN |
| `CarInterface` | Interface Wrapper | Inherits from `CarInterfaceBase` to bridge to openpilot |

Sources: [opendbc/car/rivian/values.py:41-42](), [opendbc/car/chrysler/values.py:17-21](), [opendbc/car/docs_definitions.py:28-42]()

### Example: Rivian Implementation Structure

The Rivian implementation uses speed-dependent steering torque limits and VIN-based fuzzy fingerprinting.

```mermaid
graph TB
    subgraph "Rivian Implementation (opendbc/car/rivian/values.py)"
        CAR_Rivian["CAR(Platforms)"]
        RivianFlags["RivianFlags(IntFlag)"]
        CarControllerParams_Rivian["CarControllerParams"]
        
        subgraph "Platform Configurations"
            RivianPlatformConfig["RivianPlatformConfig"]
        end
        
        subgraph "Vehicle Models"
            RIVIAN_R1["RIVIAN_R1"]
        end
        
        CAR_Rivian --> RivianPlatformConfig
        RivianPlatformConfig --> RIVIAN_R1
        
        RivianFlags --> CarControllerParams_Rivian
        CarControllerParams_Rivian --> SteerParams["STEER_MAX_LOOKUP: [9, 17], [350, 250]"]
        CarControllerParams_Rivian --> AccelParams["ACCEL_MIN: -3.5, ACCEL_MAX: 2.0"]
    end
```

Sources: [opendbc/car/rivian/values.py:41-42](), [opendbc/car/rivian/values.py:49-63](), [opendbc/car/rivian/values.py:120-140]()

## Firmware Query and Vehicle Identification

Each manufacturer implements a standardized vehicle identification system using ECU firmware queries. This system enables precise vehicle model identification.

### FW_QUERY_CONFIG Structure

```mermaid
flowchart TB
    subgraph "Vehicle Identification Flow"
        FW_QUERY_CONFIG["FW_QUERY_CONFIG"]
        Request_List["requests: Request[]"]
        UDS_Queries["UDS Query Requests"]
        ECU_Response["ECU Firmware Responses"]
        
        subgraph "Manufacturer-Specific Queries"
            Rivian_UDS["Rivian: RIVIAN_VERSION_REQUEST (0xf1a0)"]
            Chrysler_UDS["Chrysler: CHRYSLER_VERSION_REQUEST (0xf132)"]
        end
        
        FW_QUERY_CONFIG --> Request_List
        Request_List --> Rivian_UDS
        Request_List --> Chrysler_UDS
        
        ECU_Response --> match_fw_to_car["match_fw_to_car()"]
        match_fw_to_car --> CAR_Model["Identified CAR Model"]
    end
```

Sources: [opendbc/car/rivian/values.py:80-109](), [opendbc/car/chrysler/values.py:132-170](), [opendbc/car/fw_query_definitions.py:30-83]()

## Manufacturer-Specific Flags and Parameters

Each manufacturer implements flags systems and control parameters tailored to their specific vehicle architectures.

### CarControllerParams Implementation Examples

**Chrysler Multi-Platform Parameters:**
Chrysler differentiates steering limits based on whether the vehicle is a RAM HD truck, RAM DT truck, or a CUSW platform (Jeep Cherokee).
```python
if CP.carFingerprint in RAM_HD:
  self.STEER_MAX = 361
elif CP.carFingerprint in RAM_DT:
  self.STEER_MAX = 261
elif CP.carFingerprint in CUSW_CARS:
  self.STEER_MAX = 250
```
Sources: [opendbc/car/chrysler/values.py:101-122]()

**Rivian Torque Lookups:**
Rivian uses speed-dependent torque limits to account for steering rack variations and physical dynamics.
```python
STEER_MAX_LOOKUP = [9, 17], [350, 250] # Speed (m/s) to Torque limit
```
Sources: [opendbc/car/rivian/values.py:129-130]()

## CarState Parsing Patterns

Each manufacturer implements a `CarState` class to parse raw CAN signals into the standardized `CarState` struct. Notable deviations include:

| Brand | Notable Parsing Logic |
|-------|-----------------------|
| Rivian | Parsing across `pt`, `adas`, and `cam` buses with Gen 2 support. |
| Chrysler | Differentiates between standard FCA, RAM DT, and RAM HD CAN layouts. |
| MG | Dashcam-only implementation with torque-based steering monitoring. |

Sources: [opendbc/car/rivian/values.py:34-39](), [opendbc/car/chrysler/values.py:86-98]()

## Child Pages for Detailed Implementations

For in-depth technical details on each manufacturer's implementation, see the following child pages:

- [Honda Implementation](#6.1) — Bosch vs Nidec control strategies and HondaFlags.
- [Toyota Implementation](#6.2) — TSS-P vs TSS2, SecOC authentication, and angle control.
- [Hyundai/Kia Implementation](#6.3) — CAN FD support and LKAS11/CLU11 message creation.
- [Volkswagen Implementation](#6.4) — MQB/MLB/MEB platform distinctions and network topology.
- [Ford Implementation](#6.5) — Curvature limiting and RadarInterface cluster points.
- [Tesla Implementation](#6.6) — Model 3/Y Autopark state and gear mapping.
- [Rivian Implementation](#6.7) — Gen 2 R1T/R1S torque-based lateral control and VIN fuzzy matching.
- [Other Manufacturers](#6.8) — GM, Nissan, Chrysler, Subaru, Mazda, PSA, and MG.

---

# Page: Honda Implementation

# Honda Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/honda/carcontroller.py](opendbc/car/honda/carcontroller.py)
- [opendbc/car/honda/carstate.py](opendbc/car/honda/carstate.py)
- [opendbc/car/honda/hondacan.py](opendbc/car/honda/hondacan.py)
- [opendbc/car/honda/interface.py](opendbc/car/honda/interface.py)
- [opendbc/car/honda/tests/test_honda.py](opendbc/car/honda/tests/test_honda.py)
- [opendbc/car/honda/values.py](opendbc/car/honda/values.py)
- [opendbc/car/subaru/values.py](opendbc/car/subaru/values.py)
- [opendbc/dbc/generator/honda/_bosch_2018.dbc](opendbc/dbc/generator/honda/_bosch_2018.dbc)
- [opendbc/dbc/generator/honda/_bosch_standstill.dbc](opendbc/dbc/generator/honda/_bosch_standstill.dbc)
- [opendbc/dbc/generator/honda/_honda_common.dbc](opendbc/dbc/generator/honda/_honda_common.dbc)
- [opendbc/dbc/generator/honda/_nidec_common.dbc](opendbc/dbc/generator/honda/_nidec_common.dbc)
- [opendbc/dbc/generator/honda/_nidec_scm_group_a.dbc](opendbc/dbc/generator/honda/_nidec_scm_group_a.dbc)
- [opendbc/dbc/generator/honda/_nidec_scm_group_b.dbc](opendbc/dbc/generator/honda/_nidec_scm_group_b.dbc)
- [opendbc/dbc/generator/honda/_steering_control_b.dbc](opendbc/dbc/generator/honda/_steering_control_b.dbc)
- [opendbc/dbc/generator/honda/acura_ilx_2016_can.dbc](opendbc/dbc/generator/honda/acura_ilx_2016_can.dbc)
- [opendbc/dbc/generator/honda/acura_rdx_2018_can.dbc](opendbc/dbc/generator/honda/acura_rdx_2018_can.dbc)
- [opendbc/dbc/generator/honda/acura_rdx_2020_can.dbc](opendbc/dbc/generator/honda/acura_rdx_2020_can.dbc)
- [opendbc/dbc/generator/honda/honda_civic_hatchback_ex_2017_can.dbc](opendbc/dbc/generator/honda/honda_civic_hatchback_ex_2017_can.dbc)
- [opendbc/dbc/generator/honda/honda_civic_touring_2016_can.dbc](opendbc/dbc/generator/honda/honda_civic_touring_2016_can.dbc)
- [opendbc/dbc/generator/honda/honda_clarity_hybrid_2018_can.dbc](opendbc/dbc/generator/honda/honda_clarity_hybrid_2018_can.dbc)
- [opendbc/dbc/generator/honda/honda_common_canfd.dbc](opendbc/dbc/generator/honda/honda_common_canfd.dbc)
- [opendbc/dbc/generator/honda/honda_crv_touring_2016_can.dbc](opendbc/dbc/generator/honda/honda_crv_touring_2016_can.dbc)
- [opendbc/dbc/generator/honda/honda_insight_ex_2019_can.dbc](opendbc/dbc/generator/honda/honda_insight_ex_2019_can.dbc)
- [opendbc/dbc/generator/honda/honda_odyssey_exl_2018.dbc](opendbc/dbc/generator/honda/honda_odyssey_exl_2018.dbc)
- [opendbc/safety/tests/test_honda.py](opendbc/safety/tests/test_honda.py)

</details>



This document covers the Honda/Acura vehicle integration within OpenDBC, including the dual-platform architecture supporting both Bosch and Nidec-based Honda SENSING systems. This implementation handles vehicle fingerprinting, safety enforcement, and control interfaces for Honda and Acura vehicles from 2015-2026.

For information about the broader vehicle integration architecture, see [Car Interface Architecture](#5). For safety system details, see [Safety Framework](#3).

## Platform Architecture Overview

Honda's implementation in OpenDBC is structured around two distinct supplier platforms that Honda has used for their SENSING driver assistance systems: Bosch and Nidec. Each platform requires different communication protocols, safety parameters, and control strategies.

### Honda Platform Types

```mermaid
graph TB
    subgraph "Honda Platform Architecture"
        HondaInterface["CarInterface<br/>honda/interface.py"]
        
        subgraph "Bosch Platform"
            BoschConfig["HondaBoschPlatformConfig"]
            BoschController["Bosch CarController"]
            BoschSafety["SafetyModel.hondaBosch"]
            BoschDBC["honda_civic_hatchback_ex_2017_can_generated<br/>acura_rdx_2020_can_generated"]
        end
        
        subgraph "Nidec Platform"
            NidecConfig["HondaNidecPlatformConfig"]
            NidecController["Nidec CarController"]
            NidecSafety["SafetyModel.hondaNidec"]
            NidecDBC["acura_ilx_2016_can_generated<br/>honda_civic_touring_2016_can_generated"]
        end
        
        subgraph "Common Infrastructure"
            HondaFlags["HondaFlags<br/>BOSCH | NIDEC | BOSCH_RADARLESS | BOSCH_CANFD"]
            SafetyFlags["HondaSafetyFlags<br/>ALT_BRAKE | BOSCH_LONG | NIDEC_ALT | RADARLESS"]
            ControllerParams["CarControllerParams<br/>NIDEC_* | BOSCH_* parameters"]
        end
    end
    
    HondaInterface --> BoschConfig
    HondaInterface --> NidecConfig
    
    BoschConfig --> BoschController
    BoschConfig --> BoschDBC
    
    NidecConfig --> NidecController
    NidecConfig --> NidecDBC
    
    HondaFlags --> BoschConfig
    HondaFlags --> NidecConfig
    SafetyFlags --> BoschSafety
    SafetyFlags --> NidecSafety
    ControllerParams --> BoschController
    ControllerParams --> NidecController
```

Sources: [opendbc/car/honda/values.py:127-146](), [opendbc/car/honda/values.py:53-81](), [opendbc/car/honda/interface.py:16-19]()

## Bosch vs Nidec System Differentiation

Honda uses two different suppliers for their SENSING systems, each with distinct characteristics and implementation requirements.

### System Comparison

| Aspect | Nidec Platform | Bosch Platform |
|--------|----------------|----------------|
| **Years** | 2015-2018 primarily | 2017-present |
| **Acceleration Limits** | -4.0 to 1.6 m/s² | -3.5 to 2.0 m/s² |
| **Gas Control** | 0-198 (0xc6) | Lookup table based |
| **Brake Control** | 0-256 (1024//4) | PCM-based or alpha long |
| **CAN-FD Support** | No | Yes (Honda Accord 11G, Civic 11G) |
| **Radar Integration** | Integrated | Separate/Radarless options |

### Platform Configuration Classes

```mermaid
graph TB
    subgraph "Platform Inheritance"
        PlatformConfig["PlatformConfig<br/>(Base Class)"]
        
        HondaBoschConfig["HondaBoschPlatformConfig"]
        HondaNidecConfig["HondaNidecPlatformConfig"]
        HondaBoschCANFDConfig["HondaBoschCANFDPlatformConfig"]
        
        PlatformConfig --> HondaBoschConfig
        PlatformConfig --> HondaNidecConfig
        HondaBoschConfig --> HondaBoschCANFDConfig
        
        HondaBoschConfig --> BoschCars["HONDA_ACCORD<br/>HONDA_CIVIC_BOSCH<br/>HONDA_CRV_5G"]
        HondaNidecConfig --> NidecCars["ACURA_ILX<br/>HONDA_CIVIC<br/>HONDA_FIT<br/>HONDA_ODYSSEY"]
        HondaBoschCANFDConfig --> CANFDCars["HONDA_ACCORD_11G<br/>HONDA_CIVIC_2022"]
    end
    
    subgraph "Configuration Methods"
        BoschInit["init(): flags |= HondaFlags.BOSCH"]
        NidecInit["init(): flags |= HondaFlags.NIDEC"]
        CANFDInit["init(): flags |= HondaFlags.BOSCH_CANFD"]
        
        HondaBoschConfig -.-> BoschInit
        HondaNidecConfig -.-> NidecInit
        HondaBoschCANFDConfig -.-> CANFDInit
    end
```

Sources: [opendbc/car/honda/values.py:127-146](), [opendbc/car/honda/values.py:157-250]()

## CarState CAN Parsing

The `CarState.update` function in `honda/carstate.py` handles the extraction of vehicle telemetry from CAN messages. It utilizes the powertrain bus (`Bus.pt`), camera bus (`Bus.cam`), and body bus (`Bus.body`) for BSM.

### Key Parsing Details
- **Speed Calculation**: Blends wheel speeds from `WHEEL_SPEEDS` with transmission speed from `ENGINE_DATA` (`XMISSION_SPEED`) using a linear interpolation based on speed to ensure accuracy at low speeds [opendbc/car/honda/carstate.py:79-84]().
- **Steering Status**: Monitored via the `STEER_STATUS` message. The implementation checks for various faults like `LOW_SPEED_LOCKOUT` and `TMP_FAULT` [opendbc/car/honda/carstate.py:98-110]().
- **Cruise Buttons**: Extracted from `SCM_BUTTONS` message. Buttons include `RES_ACCEL`, `DECEL_SET`, `CANCEL`, and `MAIN` [opendbc/car/honda/carstate.py:68-70](), [opendbc/car/honda/values.py:85-90]().
- **Door States**: Bosch platforms often provide individual door states via `DOORS_STATUS`, while Nidec might only report the driver's door via `SCM_BUTTONS` or `SCM_FEEDBACK` [opendbc/car/honda/carstate.py:88-94]().

Sources: [opendbc/car/honda/carstate.py:53-155]()

## CarController Logic

The `CarController.update` function in `honda/carcontroller.py` generates the CAN messages required to control the vehicle.

### Lateral Control (Steering)
- **Torque Rate Limiting**: Steering torque is limited using `STEER_DELTA_UP` and `STEER_DELTA_DOWN` (both set to 3) to ensure smooth transitions [opendbc/car/honda/carcontroller.py:125-127](), [opendbc/car/honda/values.py:39-40]().
- **Message Creation**: Uses `hondacan.create_steering_control` to pack the `STEERING_CONTROL` message. For cars with `BOSCH_TJA_CONTROL`, it also sets the `STEER_DOWN_TO_ZERO` bit [opendbc/car/honda/carcontroller.py:153](), [opendbc/car/honda/hondacan.py:116-125]().

### Longitudinal Control (Gas/Brake)
- **Bosch Strategy**: Relies on the stock ACC system unless `openpilotLongitudinalControl` is enabled. If enabled, it sends `ACC_CONTROL` and `ACC_CONTROL_ON` messages [opendbc/car/honda/hondacan.py:72-114]().
- **Nidec Strategy**: Uses `compute_gb_honda_nidec` to convert requested acceleration into gas and brake commands. Gas is capped at `NIDEC_GAS_MAX` (198) [opendbc/car/honda/carcontroller.py:18-25](), [opendbc/car/honda/values.py:29](). Brakes are processed through `actuator_hysteresis` and `brake_pump_hysteresis` to avoid blinking and maintain pressure [opendbc/car/honda/carcontroller.py:36-73]().

Sources: [opendbc/car/honda/carcontroller.py:90-185](), [opendbc/car/honda/values.py:14-41]()

## Safety Implementation

### Safety Flags and Enforcement

Honda's safety implementation uses `HondaSafetyFlags` to communicate platform-specific requirements to the panda safety firmware.

```mermaid
graph TB
    subgraph "HondaSafetyFlags (IntFlag)"
        AltBrake["ALT_BRAKE = 1<br/>(Alternative brake message format)"]
        BoschLong["BOSCH_LONG = 2<br/>(Bosch longitudinal control)"]
        NidecAlt["NIDEC_ALT = 4<br/>(Alternative Nidec messages)"]
        Radarless["RADARLESS = 8<br/>(No radar sensor)"]
        BoschCanfd["BOSCH_CANFD = 16<br/>(CAN FD models)"]
    end
    
    subgraph "HondaFlags (IntFlag)"
        DetectedFlags["Detected Flags<br/>BOSCH_EXT_HUD = 1<br/>BOSCH_ALT_BRAKE = 2"]
        StaticFlags["Static Flags<br/>BOSCH = 4<br/>BOSCH_RADARLESS = 8<br/>NIDEC = 16<br/>BOSCH_CANFD = 128<br/>BOSCH_TJA_CONTROL = 4096"]
    end
```

Sources: [opendbc/car/honda/values.py:53-81]()

## Firmware Query and Identification

Honda uses a UDS-based firmware query system defined in `FW_QUERY_CONFIG`.

- **Queries**: Uses `StdQueries.UDS_VERSION_REQUEST` (0xF181) and a Honda-specific `0xF112` request [opendbc/car/honda/values.py:465]().
- **ECU Addresses**: Queries multiple ECUs including `vsa` (0x18da28f1), `eps` (0x18da30f1), `fwdRadar` (0x18dab0f1), and `fwdCamera` (0x18dab5f1) [opendbc/car/honda/values.py:465]().
- **EPS Modification Detection**: The `CarInterface` checks firmware versions for the presence of a comma (`,`), which indicates a modified EPS firmware, and sets the car to `dashcamOnly` if detected [opendbc/car/honda/interface.py:94-96]().

Sources: [opendbc/car/honda/values.py:465](), [opendbc/car/honda/interface.py:94-96]()

## Hardware and Documentation

The documentation system automatically selects the correct harness based on the `CarParams` flags.

- **Nidec**: Uses `CarHarness.nidec` [opendbc/car/honda/values.py:110]().
- **Bosch**:
    - `BOSCH_CANFD` -> `CarHarness.bosch_c` [opendbc/car/honda/values.py:104]().
    - `BOSCH_RADARLESS` -> `CarHarness.bosch_b` [opendbc/car/honda/values.py:106]().
    - Standard Bosch -> `CarHarness.bosch_a` [opendbc/car/honda/values.py:108]().

Sources: [opendbc/car/honda/values.py:98-112]()

---

# Page: Toyota Implementation

# Toyota Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/__init__.py](opendbc/car/__init__.py)
- [opendbc/car/toyota/carcontroller.py](opendbc/car/toyota/carcontroller.py)
- [opendbc/car/toyota/carstate.py](opendbc/car/toyota/carstate.py)
- [opendbc/car/toyota/interface.py](opendbc/car/toyota/interface.py)
- [opendbc/car/toyota/toyotacan.py](opendbc/car/toyota/toyotacan.py)
- [opendbc/car/toyota/values.py](opendbc/car/toyota/values.py)
- [opendbc/dbc/generator/toyota/_toyota_2017.dbc](opendbc/dbc/generator/toyota/_toyota_2017.dbc)
- [opendbc/dbc/generator/toyota/_toyota_adas_standard.dbc](opendbc/dbc/generator/toyota/_toyota_adas_standard.dbc)
- [opendbc/dbc/generator/toyota/toyota_new_mc_pt.dbc](opendbc/dbc/generator/toyota/toyota_new_mc_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_nodsu_pt.dbc](opendbc/dbc/generator/toyota/toyota_nodsu_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_secoc_pt.dbc](opendbc/dbc/generator/toyota/toyota_secoc_pt.dbc)
- [opendbc/dbc/generator/toyota/toyota_tnga_k_pt.dbc](opendbc/dbc/generator/toyota/toyota_tnga_k_pt.dbc)
- [opendbc/dbc/toyota_adas.dbc](opendbc/dbc/toyota_adas.dbc)
- [opendbc/dbc/toyota_tss2_adas.dbc](opendbc/dbc/toyota_tss2_adas.dbc)
- [opendbc/safety/modes/rivian.h](opendbc/safety/modes/rivian.h)
- [opendbc/safety/modes/toyota.h](opendbc/safety/modes/toyota.h)

</details>



This page documents the Toyota-specific implementation within the `opendbc` repository, focusing on the architecture for Toyota and Lexus vehicles, including TSS-P vs TSS2 distinctions, SecOC authentication, and longitudinal control strategies.

## 1. Architecture Overview

The Toyota implementation follows the standard brand-specific pattern, utilizing a `CarInterface` to manage the lifecycle of `CarState` and `CarController`.

#### Toyota Implementation Class Structure
```mermaid
flowchart TD
    subgraph "opendbc/car/toyota/"
        CarInterface["CarInterface (interface.py)"]
        CarController["CarController (carcontroller.py)"]
        CarState["CarState (carstate.py)"]
        RadarInterface["RadarInterface (radar_interface.py)"]
        
        subgraph "Configuration & Logic"
            CAR["CAR (values.py)"]
            ToyotaFlags["ToyotaFlags (values.py)"]
            CarControllerParams["CarControllerParams (values.py)"]
            toyotacan["toyotacan.py (Message Packers)"]
        end
        
        CarInterface --> CarController
        CarInterface --> CarState
        CarInterface --> RadarInterface
        
        CarController --> toyotacan
        CarController --> CarControllerParams
        CarState --> ToyotaFlags
    end
```

#### Data Flow Architecture
```mermaid
flowchart LR
    subgraph "Vehicle CAN Buses"
        PT["Bus.pt (PowerTrain)"]
        CAM["Bus.cam (Camera)"]
    end
    
    subgraph "State Processing"
        Parser["CANParser"]
        CS_Update["CarState.update()"]
    end
    
    subgraph "Control Loop"
        CC_Update["CarController.update()"]
        PID["Longitudinal PID"]
        SecOC["SecOC Auth"]
        Packer["CANPacker"]
    end
    
    PT --> Parser
    CAM --> Parser
    Parser --> CS_Update
    CS_Update --> CC_Update
    CC_Update --> PID
    CC_Update --> SecOC
    CC_Update --> Packer
    Packer --> PT
```

Sources: [opendbc/car/toyota/interface.py:13-17](), [opendbc/car/toyota/carcontroller.py:49-77](), [opendbc/car/toyota/carstate.py:25-56]()

## 2. Platform Distinctions: TSS-P vs TSS2

Toyota vehicles are broadly categorized by their Safety Sense generation, which dictates the control path used for lateral and longitudinal commands.

### 2.1 Feature Flags and Platforms
The `ToyotaFlags` IntFlag defines the capabilities detected during fingerprinting or statically assigned to a platform [opendbc/car/toyota/values.py:61-82]().

*   **TSS-P (Legacy):** Typically uses torque-based steering via the `STEERING_LKA` message.
*   **TSS2 / TSS 2.5:** Often uses angle-based steering via `STEERING_LTA` and supports full-speed range ACC (Stop and Go). These are identified by the `TSS2` flag [opendbc/car/toyota/values.py:67]().
*   **SecOC:** Newer TNGA-K platforms (e.g., 2022+ Sienna, Tundra) that require cryptographic message authentication [opendbc/car/toyota/values.py:75]().

### 2.2 DSU Disable via UDS
On vehicles where the DSU (Driver Support Unit) interferes with openpilot's longitudinal control, the system can perform an ECU reset or disable communication via UDS `COMMUNICATION_CONTROL` (Service 0x28) [opendbc/car/toyota/interface.py:127-131](). This is specifically handled in `CarInterface.init` when `ToyotaFlags.DISABLE_RADAR` is present.

Sources: [opendbc/car/toyota/values.py:61-82](), [opendbc/car/toyota/interface.py:126-133](), [opendbc/car/toyota/interface.py:52-59]()

## 3. Lateral Control Implementation

Toyota supports two primary lateral control paths: Torque and Angle.

### 3.1 Steer Torque Control (LKA)
Standard for TSS-P vehicles. The `CarController` applies torque limits using `apply_meas_steer_torque_limits` and monitors the steering rate to prevent EPS faults if the rate exceeds 100 deg/s for more than 17 frames [opendbc/car/toyota/carcontroller.py:29-30](), [opendbc/car/toyota/carcontroller.py:105-110]().

### 3.2 Steer Angle Control (LTA)
Used for vehicles where `ToyotaFlags.ANGLE_CONTROL` is set [opendbc/car/toyota/interface.py:39-42]().
*   **Path:** If `steerControlType` is `angle`, the controller bypasses torque commands and sends angle requests via `create_lta_steer_command` [opendbc/car/toyota/carcontroller.py:116-128]().
*   **Offset:** The system compensates for sensor bias by adding `steeringAngleOffsetDeg` [opendbc/car/toyota/carcontroller.py:122]().
*   **Limits:** Angular rate limits are applied based on vehicle speed via `apply_std_steer_angle_limits` [opendbc/car/toyota/carcontroller.py:125-127]().

Sources: [opendbc/car/toyota/carcontroller.py:105-128](), [opendbc/car/toyota/interface.py:39-46](), [opendbc/car/toyota/values.py:24-34]()

## 4. Longitudinal Control & PID

Toyota longitudinal control employs a PID controller with specific tuning for TSS2 vs legacy platforms.

### 4.1 PID Tuning and Pitch Compensation
The controller uses a `PIDController` for acceleration commands [opendbc/car/toyota/carcontroller.py:62]().
*   **Pitch Compensation:** To improve grade logic, the system calculates pitch using `orientationNED` and applies a high-pass filter. The maximum pitch compensation is capped at 1.5 m/s² [opendbc/car/toyota/carcontroller.py:25](), [opendbc/car/toyota/carcontroller.py:85-88]().
*   **GVC (G-Vectoring Control):** On non-SecOC cars, `CarState` parses `GVC` from the `VSC1S07` message to improve acceleration sensing [opendbc/car/toyota/carstate.py:62]().

### 4.2 Acceleration Limits
| Platform Flag | Max Accel (m/s²) | Min Accel (m/s²) |
| :--- | :--- | :--- |
| `RAISED_ACCEL_LIMIT` | 2.0 | -3.5 |
| Standard | 1.5 | -3.5 |

Sources: [opendbc/car/toyota/carcontroller.py:36-47](), [opendbc/car/toyota/carcontroller.py:61-69](), [opendbc/car/toyota/values.py:39-43]()

## 5. SecOC Message Authentication

For newer Toyota models, certain CAN messages (LKA, LTA, ACC) must be authenticated using the SecOC (Secure On-board Communication) protocol.

### 5.1 Synchronization and Counters
The `CarState` parses synchronization data from the `SECOC_SYNCHRONIZATION` message, including `TRIP_CNT` and `RESET_CNT` [opendbc/car/toyota/carstate.py:73]().
*   **Counter Reset:** If `RESET_CNT` changes, the `CarController` resets its local message counters [opendbc/car/toyota/carcontroller.py:94-98]().
*   **MAC Verification:** The system verifies the synchronization MAC using `build_sync_mac` [opendbc/car/toyota/carcontroller.py:100-101]().

### 5.2 Authenticated Transmission
When `ToyotaFlags.SECOC` is active, the `CarController` calls `add_mac` from the `secoc` module to append the Message Authentication Code to the CAN data before sending [opendbc/car/toyota/carcontroller.py:137-142]().

Sources: [opendbc/car/toyota/carcontroller.py:92-103](), [opendbc/car/toyota/carcontroller.py:135-142](), [opendbc/car/toyota/carstate.py:72-74](), [opendbc/car/secoc.py:1-25]()

## 6. Safety Enforcement

Safety is enforced via the `toyota` safety model in the panda firmware. Key checks include:
*   **Torque Rate:** Ensures the commanded torque does not rise or fall faster than allowed limits [opendbc/safety/modes/toyota.h:101-118]().
*   **Checksum/Counter:** Messages like `STEER_TORQUE_SENSOR` and `PCM_CRUISE` are validated for integrity [opendbc/safety/modes/toyota.h:65-80]().
*   **LTA/Angle Safety:** When `LTA` is enabled, the safety hook validates angle commands instead of torque [opendbc/safety/modes/toyota.h:62]().

Sources: [opendbc/safety/modes/toyota.h:1-150]()

---

# Page: Hyundai/Kia Implementation

# Hyundai/Kia Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/body/bodycan.py](opendbc/car/body/bodycan.py)
- [opendbc/car/chrysler/carcontroller.py](opendbc/car/chrysler/carcontroller.py)
- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/crc.py](opendbc/car/crc.py)
- [opendbc/car/hyundai/carcontroller.py](opendbc/car/hyundai/carcontroller.py)
- [opendbc/car/hyundai/carstate.py](opendbc/car/hyundai/carstate.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/hyundai/hyundaican.py](opendbc/car/hyundai/hyundaican.py)
- [opendbc/car/hyundai/hyundaicanfd.py](opendbc/car/hyundai/hyundaicanfd.py)
- [opendbc/car/hyundai/interface.py](opendbc/car/hyundai/interface.py)
- [opendbc/car/hyundai/tests/test_hyundai.py](opendbc/car/hyundai/tests/test_hyundai.py)
- [opendbc/car/hyundai/values.py](opendbc/car/hyundai/values.py)
- [opendbc/car/mazda/carcontroller.py](opendbc/car/mazda/carcontroller.py)
- [opendbc/car/nissan/nissancan.py](opendbc/car/nissan/nissancan.py)
- [opendbc/car/subaru/carcontroller.py](opendbc/car/subaru/carcontroller.py)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/toyota/tests/test_toyota.py](opendbc/car/toyota/tests/test_toyota.py)
- [opendbc/car/volkswagen/carstate.py](opendbc/car/volkswagen/carstate.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)
- [opendbc/dbc/generator/hyundai/_hyundai_canfd_common.dbc](opendbc/dbc/generator/hyundai/_hyundai_canfd_common.dbc)
- [opendbc/dbc/generator/hyundai/hyundai_can.dbc](opendbc/dbc/generator/hyundai/hyundai_can.dbc)
- [opendbc/dbc/generator/hyundai/hyundai_canfd.dbc](opendbc/dbc/generator/hyundai/hyundai_canfd.dbc)
- [opendbc/dbc/generator/hyundai/hyundai_palisade_2023.dbc](opendbc/dbc/generator/hyundai/hyundai_palisade_2023.dbc)
- [opendbc/safety/tests/test_hyundai_canfd.py](opendbc/safety/tests/test_hyundai_canfd.py)

</details>



This document details the implementation of Hyundai, Kia, and Genesis vehicle support in OpenDBC, with focus on CAN FD support, LKAS/LFA systems, and longitudinal control via ECU disabling.

## CAN FD Architecture Overview

The Hyundai/Kia implementation centers around a dual-protocol architecture supporting both traditional CAN and CAN FD vehicles. The key distinction is managed through the `HyundaiFlags.CANFD` flag and specialized bus routing in the `CanBus` class.

### CAN FD Bus Routing Architecture

```mermaid
flowchart TD
    subgraph "CanBus Class [opendbc/car/hyundai/hyundaicanfd.py]"
        CanBus["CanBus(CP, fingerprint, lka_steering)"]
        CanBus --> LKA_Check{"lka_steering?"}
        
        LKA_Check -->|"True"| LKA_Config["ACAN=0, ECAN=1"]
        LKA_Check -->|"False"| LFA_Config["ACAN=1, ECAN=0"]
        
        LKA_Config --> LKA_Buses["LKA Steering Buses"]
        LFA_Config --> LFA_Buses["LFA Steering Buses"]
    end
    
    subgraph "Message Routing"
        LKA_Buses --> LKAS_Msg["LKAS/LKAS_ALT on ACAN"]
        LKA_Buses --> LFA_Msg_Bus1["LFA on ECAN (if longitudinal)"]
        
        LFA_Buses --> LFA_Only["LFA on ECAN"]
    end
    
    subgraph "Safety Hooks"
        LKA_Buses --> Safety_LKA["hyundaiCanfd + CANFD_LKA_STEER_MSG"]
        LFA_Buses --> Safety_LFA["hyundaiCanfd + standard flags"]
    end
```

The `CanBus` class dynamically configures bus assignments based on steering type detection [opendbc/car/hyundai/hyundaicanfd.py:7-36]().

Sources:
- [opendbc/car/hyundai/hyundaicanfd.py:7-36]()
- [opendbc/car/hyundai/interface.py:33-35]()
- [opendbc/car/hyundai/interface.py:70-83]()

## LKAS vs LFA Steering Systems

### Steering System Detection and Configuration

The implementation distinguishes between two primary steering control architectures:

#### LKAS (Lane Keeping Assist System) Steering
- **Detection**: Presence of messages `0x50` or `0x110` on the camera CAN bus [opendbc/car/hyundai/interface.py:37]().
- **Architecture**: Camera forwards LKA commands to an ADAS ECU, which retransmits the steering command in LFA or LFA_ALT to the MDPS [opendbc/car/hyundai/interface.py:32-34]().
- **Messages**: `LKAS` (0x50) or `LKAS_ALT` (0x110) on ACAN.
- **Flag**: `HyundaiFlags.CANFD_LKA_STEER_MSG` [opendbc/car/hyundai/values.py:99]().

#### LFA (Lane Following Assist) Steering  
- **Detection**: Absence of LKA steering messages.
- **Architecture**: Camera sends LFA steering directly to MDPS (no ADAS ECU) [opendbc/car/hyundai/values.py:84]().
- **Messages**: `LFA` (0x12A) on ECAN.
- **Default**: Standard CAN FD configuration for HDA1 vehicles.

```mermaid
flowchart TD
    subgraph "Steering Detection [opendbc/car/hyundai/interface.py]"
        FP["Fingerprint Analysis"] --> Check_Msgs{"0x50 or 0x110 on CAM bus?"}
        
        Check_Msgs -->|"Yes"| LKA_Mode["LKA Steering Mode"]
        Check_Msgs -->|"No"| LFA_Mode["LFA Steering Mode"]
        
        LKA_Mode --> Set_LKA["Set CANFD_LKA_STEER_MSG flag"]
        LKA_Mode --> LKA_Safety["Configure LKA safety params"]
        
        LFA_Mode --> LFA_Safety["Standard CAN FD safety"]
    end
    
    subgraph "Message Flow - LKA"
        LKA_Cam["Camera"] --> LKA_Msg["LKAS/LKAS_ALT"]
        LKA_Msg --> ADAS_ECU["ADAS ECU"]
        ADAS_ECU --> LFA_Retrans["LFA retransmission"]
        LFA_Retrans --> MDPS_LKA["MDPS"]
    end
    
    subgraph "Message Flow - LFA"
        LFA_Cam["Camera"] --> LFA_Direct["LFA"]
        LFA_Direct --> MDPS_LFA["MDPS"]
    end
```

### CAN FD Platform Configuration

CAN FD vehicles use `HyundaiCanFDPlatformConfig`, which automatically sets the `CANFD` flag and assigns the `hyundai_canfd_generated` DBC [opendbc/car/hyundai/values.py:169-174]().

Sources:
- [opendbc/car/hyundai/interface.py:33-35]()
- [opendbc/car/hyundai/interface.py:50-61]()
- [opendbc/car/hyundai/values.py:169-174]()
- [opendbc/car/hyundai/values.py:71-91]()

## Safety System Architecture

### Safety Parameter Configuration

The safety system uses `HyundaiSafetyFlags` to map vehicle capabilities to panda safety enforcement [opendbc/car/hyundai/values.py:58-69]().

| Safety Flag | Code Entity | Description |
| :--- | :--- | :--- |
| `EV_GAS` | `HyundaiSafetyFlags.EV_GAS` | Uses EV-specific accelerator message [opendbc/car/hyundai/values.py:59]() |
| `HYBRID_GAS` | `HyundaiSafetyFlags.HYBRID_GAS` | Uses Hybrid-specific accelerator message [opendbc/car/hyundai/values.py:60]() |
| `LONG` | `HyundaiSafetyFlags.LONG` | Enables longitudinal control safety hooks [opendbc/car/hyundai/values.py:61]() |
| `CAMERA_SCC` | `HyundaiSafetyFlags.CAMERA_SCC` | SCC messages are on camera bus (Bus 2) [opendbc/car/hyundai/values.py:62]() |
| `ALT_LIMITS` | `HyundaiSafetyFlags.ALT_LIMITS` | Applies alternative steering torque limits [opendbc/car/hyundai/values.py:65]() |

### Safety Validation Framework

The `test_hyundai_canfd.py` suite validates different combinations of powertrain and SCC configurations using `ALL_GAS_EV_HYBRID_COMBOS` [opendbc/safety/tests/test_hyundai_canfd.py:13-22]().

| Test Class | Steering Type | Bus Config |
| :--- | :--- | :--- |
| `TestHyundaiCanfdLFASteering` | LFA (Direct) | Standard Bus Mapping [opendbc/safety/tests/test_hyundai_canfd.py:111]() |
| `TestHyundaiCanfdLKASteeringEV` | LKA (Forwarded) | `PT_BUS = 1`, `SCC_BUS = 1` [opendbc/safety/tests/test_hyundai_canfd.py:165-166]() |
| `TestHyundaiCanfdLKASteeringAltEV` | LKA (Alt Msg) | `STEER_MSG = "LKAS_ALT"` [opendbc/safety/tests/test_hyundai_canfd.py:186]() |

Sources:
- [opendbc/car/hyundai/interface.py:70-83]()
- [opendbc/safety/tests/test_hyundai_canfd.py:13-22]()
- [opendbc/car/hyundai/values.py:58-69]()

## CAN FD Message Implementation

### Steering Message Creation

The `create_steering_messages()` function in `hyundaicanfd.py` handles the logic for sending commands to the correct bus depending on whether the car uses LKA or LFA steering [opendbc/car/hyundai/hyundaicanfd.py:38-59]().

```mermaid
flowchart TD
    subgraph "create_steering_messages [opendbc/car/hyundai/hyundaicanfd.py]"
        Input["create_steering_messages(packer, CP, CAN, enabled, lat_active, apply_torque)"]
        Input --> CheckMode{"CP.flags & CANFD_LKA_STEER_MSG?"}
        
        CheckMode -->|"Yes"| LKA_Path["LKA Steering Path"]
        CheckMode -->|"No"| LFA_Path["LFA Steering Path"]
        
        LKA_Path --> LKA_Msg_Check{"CANFD_LKA_STEER_MSG_ALT?"}
        LKA_Msg_Check -->|"Yes"| LKAS_ALT["LKAS_ALT on ACAN"]
        LKA_Msg_Check -->|"No"| LKAS_STD["LKAS on ACAN"]
        
        LKA_Path --> Check_Long{"openpilotLongitudinalControl?"}
        Check_Long -->|"Yes"| LFA_Also["+ LFA on ECAN"]
        
        LFA_Path --> LFA_Only["LFA on ECAN"]
    end
```

### Longitudinal Control and ADRV Messages

When openpilot takes longitudinal control on CAN FD cars, the ADAS Driving ECU is typically disabled via UDS `COMMUNICATION_CONTROL` [opendbc/car/hyundai/interface.py:159-168](). To prevent dashboard errors, `create_adrv_messages` sends heartbeat-style messages to keep other ECUs "happy" [opendbc/car/hyundai/hyundaicanfd.py:193-233]().

| Function | Purpose |
| :--- | :--- |
| `create_acc_control` | Generates `SCC_CONTROL` for acceleration commands [opendbc/car/hyundai/hyundaicanfd.py:127]() |
| `create_acc_cancel` | Sends cancel command (ACCMode 4) [opendbc/car/hyundai/hyundaicanfd.py:86]() |
| `create_adrv_messages` | Sends ADRV_0x51, ADRV_0x1ea, ADRV_0x200 to mimic ADAS ECU [opendbc/car/hyundai/hyundaicanfd.py:193]() |
| `create_lfahda_cluster` | Controls HDA and LFA icons on the cluster [opendbc/car/hyundai/hyundaicanfd.py:119]() |

Sources:
- [opendbc/car/hyundai/hyundaicanfd.py:38-59]()
- [opendbc/car/hyundai/hyundaicanfd.py:193-233]()
- [opendbc/car/hyundai/interface.py:159-168]()

## CarController and CarState Logic

### Steering Fault Prevention
The `CarController` implements a counter to prevent steering faults that occur if torque is applied while the steering angle is above 90 degrees for more than 1 second [opendbc/car/hyundai/carcontroller.py:14-18](). This is handled via `common_fault_avoidance` [opendbc/car/hyundai/carcontroller.py:74-76]().

### CarState Gear Parsing
Hyundai/Kia vehicles use various messages for gear state depending on the powertrain and platform [opendbc/car/hyundai/carstate.py:33-49]().

```mermaid
flowchart TD
    subgraph "Gear Detection [opendbc/car/hyundai/carstate.py]"
        InitState["CarState.__init__"] --> CheckFlags{"Check HyundaiFlags"}
        
        CheckFlags -->|"EV"| GearEV["Msg: ACCELERATOR"]
        CheckFlags -->|"CANFD_ALT_GEARS"| GearAlt["Msg: GEAR_ALT"]
        CheckFlags -->|"CANFD_ALT_GEARS_2"| GearAlt2["Msg: GEAR_ALT_2"]
        CheckFlags -->|"Default CANFD"| GearStd["Msg: GEAR_SHIFTER"]
        
        CheckFlags -->|"Legacy Hybrid/EV"| GearElect["Msg: ELECT_GEAR"]
        CheckFlags -->|"TCU_GEARS"| GearTCU["Msg: TCU12"]
    end
```

Sources:
- [opendbc/car/hyundai/carcontroller.py:70-82]()
- [opendbc/car/hyundai/carstate.py:33-49]()
- [opendbc/car/hyundai/values.py:14-56]()

## Fingerprinting and DBCs

Hyundai vehicles are identified using firmware versions and CAN bus fingerprints [opendbc/car/hyundai/fingerprints.py:11-23]().

- **Legacy/CAN DBC**: `hyundai_can_generated` [opendbc/car/hyundai/values.py:158]()
- **CAN FD DBC**: `hyundai_canfd_generated` [opendbc/car/hyundai/values.py:170]()
- **Radar DBC**: `hyundai_kia_mando_front_radar_generated` (for MANDO_RADAR flagged cars) [opendbc/car/hyundai/values.py:162]()

Sources:
- [opendbc/car/hyundai/fingerprints.py:11-23]()
- [opendbc/car/hyundai/values.py:157-175]()

---

# Page: Volkswagen Implementation

# Volkswagen Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/hyundai/carstate.py](opendbc/car/hyundai/carstate.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/volkswagen/carcontroller.py](opendbc/car/volkswagen/carcontroller.py)
- [opendbc/car/volkswagen/carstate.py](opendbc/car/volkswagen/carstate.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)
- [opendbc/car/volkswagen/interface.py](opendbc/car/volkswagen/interface.py)
- [opendbc/car/volkswagen/mebcan.py](opendbc/car/volkswagen/mebcan.py)
- [opendbc/car/volkswagen/mqbcan.py](opendbc/car/volkswagen/mqbcan.py)
- [opendbc/car/volkswagen/pqcan.py](opendbc/car/volkswagen/pqcan.py)
- [opendbc/car/volkswagen/values.py](opendbc/car/volkswagen/values.py)
- [opendbc/dbc/generator/volkswagen/_vw_meb_common.dbc](opendbc/dbc/generator/volkswagen/_vw_meb_common.dbc)
- [opendbc/dbc/generator/volkswagen/vw_meb.dbc](opendbc/dbc/generator/volkswagen/vw_meb.dbc)
- [opendbc/dbc/generator/volkswagen/vw_meb_2024.dbc](opendbc/dbc/generator/volkswagen/vw_meb_2024.dbc)
- [opendbc/dbc/vw_mlb.dbc](opendbc/dbc/vw_mlb.dbc)
- [opendbc/dbc/vw_mqb.dbc](opendbc/dbc/vw_mqb.dbc)
- [opendbc/dbc/vw_pq.dbc](opendbc/dbc/vw_pq.dbc)
- [opendbc/safety/modes/volkswagen_meb.h](opendbc/safety/modes/volkswagen_meb.h)
- [opendbc/safety/modes/volkswagen_mlb.h](opendbc/safety/modes/volkswagen_mlb.h)
- [opendbc/safety/modes/volkswagen_mqb.h](opendbc/safety/modes/volkswagen_mqb.h)
- [opendbc/safety/modes/volkswagen_pq.h](opendbc/safety/modes/volkswagen_pq.h)
- [opendbc/safety/tests/test_body.py](opendbc/safety/tests/test_body.py)
- [opendbc/safety/tests/test_volkswagen_meb.py](opendbc/safety/tests/test_volkswagen_meb.py)
- [opendbc/safety/tests/test_volkswagen_mqb.py](opendbc/safety/tests/test_volkswagen_mqb.py)
- [opendbc/safety/tests/test_volkswagen_pq.py](opendbc/safety/tests/test_volkswagen_pq.py)

</details>



This page documents the Volkswagen Group implementation in `opendbc/car/volkswagen/`, covering the supported vehicle platforms (MQB, PQ, MLB, MEB), the multi-bus CAN network topology, platform configuration classes, CAN message helper modules, flag semantics, and VIN-based fingerprinting. For the general car interface pattern that this implementation follows, see [Car Interface Architecture](#5) and [CarState and CarController Pattern](#5.2). For the safety firmware layer, see [Safety Framework](#3).

---

## Supported Brands and Platforms

The Volkswagen implementation covers vehicles from Volkswagen, Audi, SEAT, ŠKODA, Porsche, and MAN. All share the same package at `opendbc/car/volkswagen/`. Four distinct hardware platforms are supported, each with its own platform config class, DBC file, and CAN message helpers.

| Platform | Config Class | DBC File | Flag | Examples |
|---|---|---|---|---|
| MQB (Modularer Querbaukasten) | `VolkswagenMQBPlatformConfig` | `vw_mqb` | *(default)* | Golf Mk7, Tiguan Mk2, Audi A3 Mk3 |
| PQ (PQ35/PQ46/NMS) | `VolkswagenPQPlatformConfig` | `vw_pq` | `VolkswagenFlags.PQ` | Jetta Mk6, Passat NMS, Caddy Mk3 |
| MLB (Modularer Längsbaukasten) | `VolkswagenMLBPlatformConfig` | `vw_mlb` | `VolkswagenFlags.MLB` | Porsche Macan Mk1 |
| MEB (Modularer E-Antriebs-Baukasten) | `VolkswagenMQBPlatformConfig` (shared) | `vw_mqb` | `VolkswagenFlags.MEB` | VW ID.3/ID.4, Audi Q4 e-tron |

`VolkswagenPQPlatformConfig` is a subclass of `VolkswagenMQBPlatformConfig` that overrides the DBC to `vw_pq` and sets `VolkswagenFlags.PQ`. `VolkswagenMLBPlatformConfig` is independent and sets `VolkswagenFlags.MLB`. MEB vehicles use the MQB config but are distinguished by `VolkswagenFlags.MEB`.

Sources: [opendbc/car/volkswagen/values.py:196-219](), [opendbc/car/volkswagen/interface.py:21-78]()

---

## Platform Flags

Flags are used to toggle platform-specific logic in `CarState`, `CarController`, and `CarInterface`.

[opendbc/car/volkswagen/values.py:181-193]()

```python
class VolkswagenFlags(IntFlag):
  STOCK_HCA_PRESENT = 1   # Detected: stock HCA_01 present on camera bus
  PQ                = 2   # Static: PQ35/PQ46/NMS platform
  KOMBI_PRESENT     = 4   # Detected: Kombi_03 instrument cluster present
  MLB               = 8   # Static: MLB platform
  MEB               = 16  # Static: MEB platform
  MEB_GEN2          = 32  # Static: Newer MEB (ID. Buzz, etc.)
```

`PQ`, `MLB`, and `MEB` are set statically by the platform config. `STOCK_HCA_PRESENT` and `KOMBI_PRESENT` are detected at runtime from the CAN fingerprint in `CarInterface._get_params()`.

Sources: [opendbc/car/volkswagen/values.py:181-193](), [opendbc/car/volkswagen/interface.py:17-98]()

---

## CAN Bus Topology

Volkswagen Group vehicles use a multi-bus CAN architecture. The `CanBus` class in `values.py` maps logical bus names to physical bus indices, adjusting for whether the device is placed at the gateway (J533 harness) or at the forward camera.

**Diagram: CanBus logical bus mapping**

```mermaid
flowchart TD
    subgraph "CanBus Class Properties"
        pt["pt (offset+0)\nPowertrain / ADAS / Extended CAN\ngateway side of relay"]
        alt["alt (offset+1)\nNetworkLocation.fwdCamera: radar-camera fusion\nNetworkLocation.gateway: powertrain"]
        cam["cam (offset+2)\nADAS / Extended CAN\ncamera side of relay"]
        ext["ext (offset or offset+2)\nSide of relay with ACC radar"]
    end

    GW["J533 Gateway\n(NetworkLocation.gateway)"]
    FWD["Forward Camera\n(NetworkLocation.fwdCamera)"]

    GW -->|"ext = offset + 2"| ext
    FWD -->|"ext = offset"| ext
```

The `NetworkLocation` is detected at runtime:
- **`NetworkLocation.gateway`**: confirmed when powertrain messages (e.g., `Airbag_01` 0x40, `ESP_21` 0xFD) appear on bus 1 or 2.
- **`NetworkLocation.fwdCamera`**: the device is integrated into the camera, fewer ECUs visible on primary buses.

Sources: [opendbc/car/volkswagen/values.py:20-48](), [opendbc/car/volkswagen/interface.py:31-93]()

---

## MEB Platform Specifics

The MEB (Modular Electric Drive) platform introduces significant changes to steering and longitudinal control compared to MQB.

- **Steering Control**: Uses curvature-based steering (`structs.CarParams.SteerControlType.curvature`) instead of torque.
- **Messages**: Uses `HCA_03` for lateral control and `ACC_18`/`ACC_19` for longitudinal control.
- **Safety**: MEB Gen2 vehicles require an alternate CRC calculation (`VolkswagenSafetyFlags.MEB_ALT_CRC`).
- **Longitudinal State**: Managed by `MebLongStateMachine` which handles the transitions between `HALTEN` (hold), `ANFAHREN` (start), and `LOESEN_UEBER_RAMPE` (ramp release).

Sources: [opendbc/car/volkswagen/interface.py:45-58](), [opendbc/car/volkswagen/carcontroller.py:72-103](), [opendbc/car/volkswagen/mebcan.py:69-137]()

---

## VIN-Based Fuzzy Fingerprinting

The `match_fw_to_car_fuzzy()` function in `values.py` handles vehicle identification for camera-integrated cars where fewer ECUs are accessible via UDS.

**Diagram: Fuzzy fingerprint matching logic**

```mermaid
flowchart TD
    A["Live ECU firmware versions\n+ VIN string"] --> B["Vin(vin) Class\nExtract wmi = vin[:3]\nExtract chassis_code = vin[6:8]"]
    B --> C["For each CAR platform\nin FW_VERSIONS"]
    C --> D{"Ecu.fwdRadar FW\nin CHECK_FUZZY_ECUS\nmatches candidate?"}
    D -->|"No match"| C
    D -->|"Match"| E{"vin.wmi in\nplatform.config.wmis\nAND chassis_code in\nplatform.config.chassis_codes?"}
    E -->|"No"| C
    E -->|"Yes"| F["Add platform to candidates set"]
    F --> C
    C --> G["Return set of matching CAR members"]
```

The `CHECK_FUZZY_ECUS` constant is `{Ecu.fwdRadar}`. The VIN check then disambiguates between platforms sharing the same radar firmware (e.g., Golf vs Tiguan).

Sources: [opendbc/car/volkswagen/values.py:506-546](), [opendbc/car/volkswagen/values.py:158-179]()

---

## FW Query Configuration

`FW_QUERY_CONFIG` in `values.py` defines UDS (ISO 14229) query parameters. Volkswagen Group ECUs use a multi-identifier read request.

| Name | Value | Purpose |
|---|---|---|
| `VOLKSWAGEN_RX_OFFSET` | `0x6a` | Response address = request address + 0x6a |
| `VOLKSWAGEN_VERSION_REQUEST_MULTI` | `0xF187, 0xF189, 0xF1AA` | Read part number, SW version, and app data |

Sources: [opendbc/car/volkswagen/values.py:557-588]()

---

## CarController and Message Helpers

`CarController` delegates CAN message construction to platform-specific helpers: `mqbcan.py`, `pqcan.py`, `mlbcan.py`, and `mebcan.py`.

**Diagram: CarController CCS Selection**

```mermaid
flowchart LR
    CC["CarController.update()"]
    CC --> FLAGS{"Check\nVolkswagenFlags"}
    FLAGS -->|"PQ"| PQ["self.CCS = pqcan"]
    FLAGS -->|"MLB"| MLB["self.CCS = mlbcan"]
    FLAGS -->|"MEB"| MEB["mebcan.py\n(explicitly called)"]
    FLAGS -->|"MQB"| MQB["self.CCS = mqbcan"]

    subgraph "Message Helpers"
        mqbcan["mqbcan.py\ncreate_steering_control()\ncreate_acc_accel_control()"]
        mebcan["mebcan.py\ncreate_steering_control()\ncreate_capacitive_wheel_touch()"]
        pqcan["pqcan.py\ncreate_steering_control()"]
    end
```

Sources: [opendbc/car/volkswagen/carcontroller.py:44-53](), [opendbc/car/volkswagen/carcontroller.py:101-114]()

### Steering Control Implementation
- **MQB/PQ/MLB**: Use `apply_driver_steer_torque_limits` and command torque via `HCA_01`.
- **MEB**: Commands curvature via `HCA_03`. It manages `steering_power` to avoid "HCA refused" states and provides a wind-down ramp when deactivating.

Sources: [opendbc/car/volkswagen/carcontroller.py:70-114](), [opendbc/car/volkswagen/mebcan.py:9-17]()

### Emergency Assist (EA) Mitigation
For MQB vehicles, `CarController` sends a synthetic `LH_EPS_03` message to the camera bus. This simulates driver torque to reset the stock Emergency Assist driver inactivity timer. For MEB vehicles, capacitive wheel touch messages (`KLR_01`) are used to pacify driver monitoring.

Sources: [opendbc/car/volkswagen/carcontroller.py:116-134](), [opendbc/car/volkswagen/mebcan.py:20-35]()

---

## Safety Implementation

Volkswagen safety logic is split into platform-specific safety modes in the panda firmware.

- **MEB Safety**: Validates curvature limits (`MAX_CURVATURE_TEST` = 0.195) and steering power limits (`MAX_POWER_TEST` = 50). It also supports `MEB_ALT_CRC` for newer hardware.
- **Longitudinal Safety**: When `LONG_CONTROL` is enabled, the safety layer gates acceleration commands within `MIN_ACCEL` (-3.5 m/s²) and `MAX_ACCEL` (2.0 m/s²).
- **HCA (Heading Control Assist)**: Safety modes enforce that HCA is only active when controls are allowed and that the requested torque or curvature does not exceed platform limits.

Sources: [opendbc/safety/tests/test_volkswagen_meb.py:11-12](), [opendbc/safety/tests/test_volkswagen_meb.py:36-40](), [opendbc/car/volkswagen/interface.py:125-128]()

---

# Page: Ford Implementation

# Ford Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/can/dbc.py](opendbc/can/dbc.py)
- [opendbc/car/chrysler/chryslercan.py](opendbc/car/chrysler/chryslercan.py)
- [opendbc/car/chrysler/radar_interface.py](opendbc/car/chrysler/radar_interface.py)
- [opendbc/car/docs.py](opendbc/car/docs.py)
- [opendbc/car/ford/carcontroller.py](opendbc/car/ford/carcontroller.py)
- [opendbc/car/ford/fingerprints.py](opendbc/car/ford/fingerprints.py)
- [opendbc/car/ford/fordcan.py](opendbc/car/ford/fordcan.py)
- [opendbc/car/ford/interface.py](opendbc/car/ford/interface.py)
- [opendbc/car/ford/radar_interface.py](opendbc/car/ford/radar_interface.py)
- [opendbc/car/ford/values.py](opendbc/car/ford/values.py)
- [opendbc/car/gm/radar_interface.py](opendbc/car/gm/radar_interface.py)
- [opendbc/car/honda/radar_interface.py](opendbc/car/honda/radar_interface.py)
- [opendbc/car/hyundai/radar_interface.py](opendbc/car/hyundai/radar_interface.py)
- [opendbc/car/lateral.py](opendbc/car/lateral.py)
- [opendbc/car/psa/carstate.py](opendbc/car/psa/carstate.py)
- [opendbc/car/rivian/radar_interface.py](opendbc/car/rivian/radar_interface.py)
- [opendbc/car/tesla/radar_interface.py](opendbc/car/tesla/radar_interface.py)
- [opendbc/car/toyota/radar_interface.py](opendbc/car/toyota/radar_interface.py)
- [opendbc/car/volkswagen/radar_interface.py](opendbc/car/volkswagen/radar_interface.py)
- [opendbc/dbc/FORD_CADS.dbc](opendbc/dbc/FORD_CADS.dbc)
- [opendbc/dbc/FORD_CADS_64.dbc](opendbc/dbc/FORD_CADS_64.dbc)
- [opendbc/dbc/generator/ford/FORD_CADS_64.sh](opendbc/dbc/generator/ford/FORD_CADS_64.sh)
- [opendbc/safety/safety.h](opendbc/safety/safety.h)
- [opendbc/safety/tests/test_ford.py](opendbc/safety/tests/test_ford.py)
- [opendbc/safety/tests/test_volkswagen_mlb.py](opendbc/safety/tests/test_volkswagen_mlb.py)

</details>



This document describes the Ford/Lincoln vehicle integration in opendbc, focusing on the curvature-based lateral control system, anti-overshoot logic for specific models, CAN-FD protocol support, and longitudinal control with creep and pitch compensation.

## Purpose and Scope

The Ford implementation provides vehicle control and state monitoring for Ford and Lincoln vehicles through curvature-based steering commands. Unlike torque-based systems (Honda, Toyota) or angle-based systems (Tesla), Ford's lateral control uses curvature requests that the vehicle's EPAS (Electric Power Assisted Steering) system converts to steering angles. This implementation handles both traditional CAN platforms and newer CAN-FD platforms, with distinct message formats and capabilities for each.

## Architecture Overview

The Ford integration follows the standard three-component pattern: `CarInterface`, `CarState`, and `CarController`.

```mermaid
graph TB
    subgraph "Ford Package Structure [opendbc/car/ford/]"
        INT["interface.py<br/>CarInterface"]
        ST["carstate.py<br/>CarState"]
        CTRL["carcontroller.py<br/>CarController"]
        VAL["values.py<br/>CAR enum, FordFlags, RADAR"]
        FP["fingerprints.py<br/>FW_VERSIONS"]
        FC["fordcan.py<br/>CAN message helpers"]
        RI["radar_interface.py<br/>RadarInterface"]
    end
    
    subgraph "Base Classes"
        CIB["CarInterfaceBase"]
        CSB["CarStateBase"]
        CCB["CarControllerBase"]
        RIB["RadarInterfaceBase"]
    end
    
    CIB --> INT
    CSB --> ST
    CCB --> CTRL
    RIB --> RI
    
    INT --> VAL
    INT --> FP
    
    ST --> VAL
    
    CTRL --> FC
    CTRL --> VAL
    
    RI --> VAL
    
    style CTRL fill:#e1f5ff,stroke:#333,stroke-width:3px
    style VAL fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [opendbc/car/ford/interface.py:15-18](), [opendbc/car/ford/carcontroller.py:35-51](), [opendbc/car/ford/values.py:119-176]()

## Platform Configurations and Flags

Ford uses `FordFlags` and `FordSafetyFlags` to differentiate between legacy CAN and modern CAN-FD platforms and to toggle longitudinal control features.

| Flag | Value | Description |
|------|-------|-------------|
| `FordFlags.CANFD` | 1 | Indicates a CAN-FD platform (e.g., F-150 MK14, Mach-E). |
| `FordSafetyFlags.LONG_CONTROL` | 1 | Enables openpilot longitudinal control in safety. |
| `FordSafetyFlags.CANFD` | 2 | Enables CAN-FD specific safety checks. |

Platform configurations define the DBC files used for each bus:
- **FordPlatformConfig**: Uses `ford_lincoln_base_pt` for the powertrain bus and `RADAR.DELPHI_MRR` (FORD_CADS) for radar. [opendbc/car/ford/values.py:83-88]()
- **FordCANFDPlatformConfig**: Inherits standard settings but adds the `CANFD` flag and defaults to powertrain-only DBC. [opendbc/car/ford/values.py:100-108]()

**Sources:** [opendbc/car/ford/values.py:42-50](), [opendbc/car/ford/values.py:83-108](), [opendbc/car/ford/interface.py:54-61]()

## Lateral Control System

### Curvature-Based Control
Ford vehicles accept curvature commands ($1/m$). The controller calculates these from openpilot's desired curvature, applying rate limits and model-specific smoothing. The EPS limits max curvature to an equivalent of approximately $2.0 m/s^2$ at all speeds. [opendbc/car/ford/values.py:25-30]()

```mermaid
sequenceDiagram
    participant OP as openpilot
    participant CC as CarController
    participant ANTI as anti_overshoot
    participant CAN as Vehicle EPAS
    
    OP->>CC: actuators.curvature
    
    alt Bronco Sport or F-150 MK14
        CC->>ANTI: anti_overshoot(curvature, last, v_ego)
        ANTI-->>CC: smoothed_curvature
    end
    
    CC->>CC: Apply Curvature Limits & Rate Limits
    
    alt CAN-FD Platform
        CC->>CAN: LatCtl2_FD1 (20Hz)
    else CAN Platform
        CC->>CAN: LateralMotionControl (20Hz)
    end
```

**Sources:** [opendbc/car/ford/carcontroller.py:76-106](), [opendbc/car/ford/values.py:16-31]()

### Anti-Overshoot Logic
Certain models (Bronco Sport, F-150 MK14) exhibit curvature overshoot. The `anti_overshoot` function smooths these requests using a 5-second time constant (`tau = 5`) and hysteresis. [opendbc/car/ford/carcontroller.py:12-26]()

**Sources:** [opendbc/car/ford/carcontroller.py:12-26](), [opendbc/car/ford/carcontroller.py:79-81]()

## Longitudinal Control

### Acceleration and Creep Compensation
Ford longitudinal control operates at 50Hz (`ACC_CONTROL_STEP = 2`). [opendbc/car/ford/values.py:18]() To handle low-speed behavior, the controller applies creep compensation to the requested acceleration. [opendbc/car/ford/carcontroller.py:118-123]()

The compensation linearly interpolates from $0.6 m/s^2$ at $1 m/s$ down to $0$ at $3 m/s$. [opendbc/car/ford/carcontroller.py:28-32]()

**Sources:** [opendbc/car/ford/carcontroller.py:28-32](), [opendbc/car/ford/carcontroller.py:122-123](), [opendbc/car/ford/values.py:18]()

### Pitch Compensation
The controller uses the vehicle's orientation to compensate for gravity on inclines. This prevents the car from rolling or applying insufficient braking on hills by adjusting the commanded acceleration based on the pitch angle. [opendbc/car/ford/carcontroller.py:136-140]()

**Sources:** [opendbc/car/ford/carcontroller.py:136-140](), [opendbc/car/ford/carcontroller.py:157-166]()

## Radar Interface

Ford utilizes two primary radar types, identified by the `RADAR` enum:
- `DELPHI_ESR`: `ford_fusion_2018_adas`
- `DELPHI_MRR`: `FORD_CADS`

### Cluster Points Logic
The `cluster_points` function correlates radar detection points across time frames by calculating squared Euclidean distances using the identity $dist^2 = ||pts2||^2 + ||pts||^2 - 2 \cdot pts2 \cdot pts^T$. Points in `pts2` are assigned to the closest cluster in `pts` if the distance is within `max_dist`. [opendbc/car/ford/radar_interface.py:32-69]()

**Sources:** [opendbc/car/ford/radar_interface.py:32-69](), [opendbc/car/ford/values.py:52-54]()

## CAN Message Helpers (fordcan.py)

The `fordcan.py` module provides helper functions to pack Ford-specific CAN messages.

| Function | Message | Frequency | Purpose |
|----------|---------|-----------|---------|
| `create_lat_ctl_msg` | `LateralMotionControl` | 20Hz | Lateral control for legacy CAN. |
| `create_lat_ctl2_msg` | `LateralMotionControl2` | 20Hz | Lateral control for CAN-FD (includes counter). |
| `create_acc_msg` | `ACCDATA` | 50Hz | Longitudinal acceleration and braking requests. |
| `create_button_msg` | `Steering_Data_FD1` | 10Hz | Simulates cruise control button presses (cancel/resume). |

**Sources:** [opendbc/car/ford/fordcan.py:48-85](), [opendbc/car/ford/fordcan.py:88-117](), [opendbc/car/ford/fordcan.py:120-145](), [opendbc/car/ford/carcontroller.py:16-21](), [opendbc/car/ford/carcontroller.py:103-104]()

## Safety Implementation

Ford safety logic is defined in `opendbc/safety/modes/ford.h`. It enforces curvature limits and acceleration boundaries.

### Curvature Limits
Safety limits are defined in the `FORD_STEERING_LIMITS` struct:
- `max_curvature`: 1000 CAN units ($0.02 rad/m$)
- `curvature_to_can`: 50000
- `max_curvature_error`: 100 CAN units ($0.002 rad/m$)

**Sources:** [opendbc/safety/tests/test_ford.py:77-79](), [opendbc/car/ford/values.py:30-31]()

### Longitudinal Limits
Acceleration commands are gated by `FORD_LONG_LIMITS`:
- `max_accel`: $2.0 m/s^2$
- `min_accel`: $-3.5 m/s^2$
- `inactive_accel`: $-5.0 m/s^2$ (indicated by `INACTIVE_GAS`)

**Sources:** [opendbc/car/ford/values.py:33-36](), [opendbc/car/ford/carcontroller.py:128-134]()

---

# Page: Tesla Implementation

# Tesla Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/can/tests/test_define.py](opendbc/can/tests/test_define.py)
- [opendbc/car/rivian/tests/__init__.py](opendbc/car/rivian/tests/__init__.py)
- [opendbc/car/rivian/tests/test_rivian.py](opendbc/car/rivian/tests/test_rivian.py)
- [opendbc/car/subaru/tests/test_subaru.py](opendbc/car/subaru/tests/test_subaru.py)
- [opendbc/car/tesla/carcontroller.py](opendbc/car/tesla/carcontroller.py)
- [opendbc/car/tesla/carstate.py](opendbc/car/tesla/carstate.py)
- [opendbc/car/tesla/fingerprints.py](opendbc/car/tesla/fingerprints.py)
- [opendbc/car/tesla/interface.py](opendbc/car/tesla/interface.py)
- [opendbc/car/tesla/teslacan.py](opendbc/car/tesla/teslacan.py)
- [opendbc/car/tesla/tests/__init__.py](opendbc/car/tesla/tests/__init__.py)
- [opendbc/car/tesla/tests/test_tesla.py](opendbc/car/tesla/tests/test_tesla.py)
- [opendbc/car/tesla/values.py](opendbc/car/tesla/values.py)
- [opendbc/dbc/generator/honda/_steering_control_a.dbc](opendbc/dbc/generator/honda/_steering_control_a.dbc)
- [opendbc/dbc/generator/tesla/_radar_common.py](opendbc/dbc/generator/tesla/_radar_common.py)
- [opendbc/dbc/generator/tesla/tesla_radar_bosch.py](opendbc/dbc/generator/tesla/tesla_radar_bosch.py)
- [opendbc/dbc/generator/tesla/tesla_radar_continental.py](opendbc/dbc/generator/tesla/tesla_radar_continental.py)
- [opendbc/dbc/tesla_model3_party.dbc](opendbc/dbc/tesla_model3_party.dbc)
- [opendbc/safety/modes/hyundai_canfd.h](opendbc/safety/modes/hyundai_canfd.h)
- [opendbc/safety/modes/nissan.h](opendbc/safety/modes/nissan.h)
- [opendbc/safety/modes/subaru_preglobal.h](opendbc/safety/modes/subaru_preglobal.h)
- [opendbc/safety/modes/tesla.h](opendbc/safety/modes/tesla.h)
- [opendbc/safety/tests/common.py](opendbc/safety/tests/common.py)
- [opendbc/safety/tests/hyundai_common.py](opendbc/safety/tests/hyundai_common.py)
- [opendbc/safety/tests/test_hyundai.py](opendbc/safety/tests/test_hyundai.py)
- [opendbc/safety/tests/test_tesla.py](opendbc/safety/tests/test_tesla.py)
- [opendbc/safety/tests/test_toyota.py](opendbc/safety/tests/test_toyota.py)

</details>



## Purpose and Scope

This document describes the Tesla vehicle integration in `opendbc`, covering Model 3, Model Y, and Model X with Hardware 3 (HW3) and Hardware 4 (HW4) autopilot computers. The implementation uses angle-based steering control with vehicle model limiting and communicates via the DAS (Driver Assistance System) protocol over the "party bus" CAN network.

For the general car interface architecture that Tesla implements, see [Car Interface Architecture](#5). For Tesla-specific safety enforcement, refer to [Safety Framework](#3).

---

## Platform Overview

### Supported Models

Tesla support is defined through the `CAR` enum with three platform configurations:

| Model | Hardware | Years | Mass (kg) | Wheelbase (m) | Steer Ratio |
|-------|----------|-------|-----------|---------------|-------------|
| TESLA_MODEL_3 | HW3 | 2019-23 | 1899 | 2.875 | 12.0 |
| TESLA_MODEL_3 | HW4 | 2024-25 | 1899 | 2.875 | 12.0 |
| TESLA_MODEL_Y | HW3 | 2020-23 | 2072 | 2.890 | 12.0 |
| TESLA_MODEL_Y | HW4 | 2024-25 | 2072 | 2.890 | 12.0 |
| TESLA_MODEL_X | HW4 | 2024 | 2495 | 2.960 | 12.0 |

The hardware type determines which harness is required (`tesla_a` for HW3, `tesla_b` for HW4) but does not affect the control protocol implementation.

**Sources:** [opendbc/car/tesla/values.py:43-64]()

### CAN Bus Architecture

Tesla uses a unique bus configuration called the "party bus" for openpilot communication:

```mermaid
graph TB
    subgraph "Tesla CAN Network"
        PARTY["Bus 0: party<br/>(openpilot → Tesla)"]
        VEHICLE["Bus 1: vehicle<br/>(Tesla internal)"]
        AUTO_PARTY["Bus 2: autopilot_party<br/>(Autopilot ↔ openpilot)"]
    end
    
    subgraph "openpilot Components"
        CC["CarController"]
        CS["CarState"]
    end
    
    subgraph "Tesla Components"
        EPS["EPS<br/>(Electric Power Steering)"]
        DAS["DAS<br/>(Driver Assistance System)"]
        GATEWAY["Gateway ECU"]
    end
    
    CC -->|"DAS_steeringControl<br/>DAS_control<br/>APS_eacMonitor"| PARTY
    PARTY --> EPS
    PARTY --> DAS
    
    DAS --> AUTO_PARTY
    AUTO_PARTY -->|"DAS_control counter"| CS
    
    VEHICLE --> GATEWAY
    GATEWAY -->|"Vehicle state"| CS

    CC -.->|reads| CS
```

**Diagram: Tesla CAN Bus Communication Architecture**

The `party` bus (bus 0) carries commands from openpilot to Tesla's systems, while the `vehicle` and `autopilot_party` buses provide state feedback. The DBC file `tesla_model3_party.dbc` defines the message structure.

**Sources:** [opendbc/car/tesla/values.py:94-98](), [opendbc/car/tesla/interface.py:27-28](), [opendbc/car/tesla/values.py:40-40]()

---

## Steering Control Architecture

### Angle-Based Control

Unlike most manufacturers that use torque-based steering, Tesla implements angle-based steering control. The `CarController` sends steering angle requests directly to the EPS:

```mermaid
graph LR
    subgraph "Control Flow (50 Hz)"
        ACTUATORS["actuators.steeringAngleDeg<br/>(from planner)"]
        LIMIT["apply_steer_angle_limits_vm()<br/>(vehicle model limiting)"]
        LAST["apply_angle_last<br/>(previous command)"]
        MSG["DAS_steeringControl<br/>message"]
    end
    
    subgraph "Vehicle Model"
        VM["VehicleModel<br/>(Model Y params)"]
        JERK_LIM["MAX_LATERAL_JERK<br/>3.6 m/s³"]
        ACCEL_LIM["MAX_LATERAL_ACCEL<br/>3.6 m/s²"]
        RATE_LIM["MAX_ANGLE_RATE<br/>5 deg/20ms"]
    end
    
    subgraph "Message Fields"
        ANGLE["DAS_steeringAngleRequest"]
        HAPTIC["DAS_steeringHapticRequest"]
        TYPE["DAS_steeringControlType<br/>(0=disabled, 1=enabled)"]
    end
    
    ACTUATORS --> LIMIT
    LAST --> LIMIT
    VM --> LIMIT
    JERK_LIM --> LIMIT
    ACCEL_LIM --> LIMIT
    RATE_LIM --> LIMIT
    
    LIMIT --> LAST
    LIMIT --> MSG
    
    MSG --> ANGLE
    MSG --> HAPTIC
    MSG --> TYPE
```

**Diagram: Steering Angle Control Data Flow**

The control logic in `CarController.update()` runs at 50 Hz (every 2 frames):

1. Apply vehicle model-based limiting via `apply_steer_angle_limits_vm()` [opendbc/car/tesla/carcontroller.py:37-40]().
2. Store the limited angle as `self.apply_angle_last` for the next iteration.
3. Create the `DAS_steeringControl` message with the negated angle (Tesla uses opposite sign convention) [opendbc/car/tesla/teslacan.py:24-24]().

**Sources:** [opendbc/car/tesla/carcontroller.py:37-42](), [opendbc/car/tesla/teslacan.py:18-30](), [opendbc/car/tesla/values.py:110-117]()

### FSD 14 Support

Tesla firmware versions corresponding to "FSD 14" require a specific steering control type bit-flip. The `get_steer_ctrl_type` helper in `teslacan.py` handles this inversion for the `DAS_steeringControlType` signal.

**Sources:** [opendbc/car/tesla/values.py:79-91](), [opendbc/car/tesla/teslacan.py:5-11](), [opendbc/car/tesla/interface.py:42-46]()

### Hands-On Detection and EPS Behavior

Tesla EPS enforces steering disabling on heavy lateral override force. At [opendbc/car/tesla/carcontroller.py:35](), the controller checks that `CS.hands_on_level < 3` before enabling steering (`lat_active`). This prevents openpilot from fighting the driver when high torque is detected on the steering rack.

**Sources:** [opendbc/car/tesla/carcontroller.py:32-36](), [opendbc/safety/modes/tesla.h:122-124]()

---

## Longitudinal Control

### DAS Control Protocol

When `openpilotLongitudinalControl` is enabled, the controller sends acceleration commands via the `DAS_control` message at 25 Hz:

```mermaid
graph TB
    subgraph "Message Fields (25 Hz)"
        STATE["DAS_accState<br/>(4=ACC_ON, 13=ACC_CANCEL)"]
        ACCEL_MIN["DAS_accelMin<br/>(braking accel)"]
        ACCEL_MAX["DAS_accelMax<br/>(gas accel)"]
        JERK_MIN["DAS_jerkMin<br/>(-4.9 m/s³)"]
        JERK_MAX["DAS_jerkMax<br/>(4.9 m/s³)"]
        SET_SPEED["DAS_setSpeed<br/>(target speed)"]
        COUNTER["DAS_controlCounter<br/>(0-7 sequence)"]
    end
    
    subgraph "Accel Processing"
        RAW["actuators.accel"]
        CLIP["Clip to [-3.48, 2.0] m/s²"]
    end
    
    RAW --> CLIP
    CLIP --> ACCEL_MIN
    CLIP --> ACCEL_MAX
    
    JERK_MIN --> STATE
    JERK_MAX --> STATE
```

**Diagram: DAS_control Message Construction**

The longitudinal control logic operates at 25 Hz (every 4th frame) [opendbc/car/tesla/carcontroller.py:49-49]():
- **Acceleration limits**: Clipped to `ACCEL_MIN` (-3.48) and `ACCEL_MAX` (2.0) [opendbc/car/tesla/values.py:119-120]().
- **Jerk limits**: Set to ±4.9 m/s³ to avoid ACC faults [opendbc/car/tesla/values.py:121-122]().
- **State encoding**: 4 for `ACC_ON`, 13 for `ACC_CANCEL_GENERIC_SILENT` [opendbc/car/tesla/carcontroller.py:50-50]().

**Sources:** [opendbc/car/tesla/carcontroller.py:48-60](), [opendbc/car/tesla/teslacan.py:31-44](), [opendbc/car/tesla/values.py:110-123]()

---

## Communication Protocol

### TeslaCAN Message Factory

The `TeslaCAN` class in `teslacan.py` provides helpers for packing DAS and APS messages.

| Message | Bus | Frequency | Purpose |
|---------|-----|-----------|---------|
| `DAS_steeringControl` | party (0) | 50 Hz | Steering angle and haptic requests [opendbc/car/tesla/teslacan.py:29]() |
| `DAS_control` | party (0) | 25 Hz | Longitudinal acceleration and ACC state [opendbc/car/tesla/teslacan.py:44]() |
| `APS_eacMonitor` | party (0) | 10 Hz | Electronic Assist Control (EAC) permission [opendbc/car/tesla/teslacan.py:51]() |

### Checksum Algorithm

Tesla uses a custom checksum implemented in both Python (`tesla_checksum`) and C (`tesla_compute_checksum`). It sums the CAN ID bytes and data bytes, excluding the checksum byte itself.

**Sources:** [opendbc/car/tesla/teslacan.py:54-60](), [opendbc/safety/modes/tesla.h:66-80]()

---

## Safety and Fingerprinting

### Autopark and Summon State

Tesla's safety mode in `tesla.h` monitors `DI_autoparkState`. Only rising edges of the autopark active states (ACTIVE, COMPLETE, SELFPARK_STARTED) are considered to transition safety state while controls are not allowed.

**Sources:** [opendbc/safety/modes/tesla.h:151-165]()

### Firmware Query Configuration

Tesla uses standard UDS queries on bus 0 to retrieve supplier software versions for fingerprinting.

**Sources:** [opendbc/car/tesla/values.py:67-75](), [opendbc/car/tesla/fingerprints.py:7-56]()

### Gear State Mapping

The `GEAR_MAP` converts Tesla's `DI_gear` signals to the standardized `CarState.GearShifter` enum.

| DBC Signal | CarState GearShifter |
|------------|---------------------|
| `DI_GEAR_P` | park |
| `DI_GEAR_R` | reverse |
| `DI_GEAR_N` | neutral |
| `DI_GEAR_D` | drive |

**Sources:** [opendbc/car/tesla/values.py:100-107]()

### Radar Implementation

Tesla vehicles built mid-2017 through early-2021 equipped with Continental ARS4-B radar are supported if the radar CAN lines are tapped and connected to CAN bus 1.

**Sources:** [opendbc/car/tesla/interface.py:30-35](), [opendbc/car/tesla/radar_interface.py:1-7]()

---

# Page: Rivian Implementation

# Rivian Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [opendbc/car/chrysler/radar_interface.py](opendbc/car/chrysler/radar_interface.py)
- [opendbc/car/chrysler/values.py](opendbc/car/chrysler/values.py)
- [opendbc/car/docs_definitions.py](opendbc/car/docs_definitions.py)
- [opendbc/car/ford/radar_interface.py](opendbc/car/ford/radar_interface.py)
- [opendbc/car/fw_query_definitions.py](opendbc/car/fw_query_definitions.py)
- [opendbc/car/gm/radar_interface.py](opendbc/car/gm/radar_interface.py)
- [opendbc/car/honda/radar_interface.py](opendbc/car/honda/radar_interface.py)
- [opendbc/car/hyundai/radar_interface.py](opendbc/car/hyundai/radar_interface.py)
- [opendbc/car/rivian/carcontroller.py](opendbc/car/rivian/carcontroller.py)
- [opendbc/car/rivian/carstate.py](opendbc/car/rivian/carstate.py)
- [opendbc/car/rivian/fingerprints.py](opendbc/car/rivian/fingerprints.py)
- [opendbc/car/rivian/interface.py](opendbc/car/rivian/interface.py)
- [opendbc/car/rivian/radar_interface.py](opendbc/car/rivian/radar_interface.py)
- [opendbc/car/rivian/riviancan.py](opendbc/car/rivian/riviancan.py)
- [opendbc/car/rivian/values.py](opendbc/car/rivian/values.py)
- [opendbc/car/tesla/radar_interface.py](opendbc/car/tesla/radar_interface.py)
- [opendbc/car/tests/test_fw_fingerprint.py](opendbc/car/tests/test_fw_fingerprint.py)
- [opendbc/car/toyota/radar_interface.py](opendbc/car/toyota/radar_interface.py)
- [opendbc/car/values.py](opendbc/car/values.py)
- [opendbc/car/volkswagen/radar_interface.py](opendbc/car/volkswagen/radar_interface.py)
- [opendbc/dbc/generator/rivian/.gitignore](opendbc/dbc/generator/rivian/.gitignore)
- [opendbc/dbc/generator/rivian/rivian_mando_front_radar.py](opendbc/dbc/generator/rivian/rivian_mando_front_radar.py)
- [opendbc/dbc/rivian_park_assist_can.dbc](opendbc/dbc/rivian_park_assist_can.dbc)
- [opendbc/dbc/rivian_primary_actuator.dbc](opendbc/dbc/rivian_primary_actuator.dbc)
- [opendbc/safety/tests/test_rivian.py](opendbc/safety/tests/test_rivian.py)

</details>



The Rivian implementation provides support for the R1 platform (R1T and R1S), covering both Gen 1 and Gen 2 hardware. The implementation utilizes a torque-based lateral control strategy and supports both stock longitudinal (via ADAS status manipulation) and openpilot longitudinal acceleration control.

## System Architecture

The Rivian implementation is distributed across several key modules within `opendbc/car/rivian/`. It interfaces with the vehicle via three primary CAN buses: the Powertrain (pt) bus, the ADAS bus, and the Camera (cam) bus.

### Bus Topology and Data Flow
The system interacts with multiple ECUs, primarily the Vehicle Dynamics Module (VDM), Electronic Power Assisted Steering (EPAS), and the Autonomy Control Module (ACM).

| Bus | Description | Key Messages |
| :--- | :--- | :--- |
| **PT** | Powertrain | `ESP_Status`, `VDM_PropStatus`, `EPAS_SystemStatus`, `EPAS_AdasStatus` |
| **ADAS** | ADAS/Chassis | `Cluster`, `ACM_tsrCmd`, `IndicatorLights` |
| **CAM** | Camera/Sensors | `ACM_Status`, `ACM_lkaHbaCmd`, `ACM_AebRequest` |

**Sources:** [opendbc/car/rivian/carstate.py:21-23](), [opendbc/car/rivian/carstate.py:102-107]()

### Entity Relationship Diagram
The following diagram illustrates how the Rivian-specific code entities interact to process vehicle state and generate control commands.

**Rivian Control Flow Architecture**
```mermaid
graph TD
  subgraph "opendbc/car/rivian/"
    CI["CarInterface"]
    CS["CarState"]
    CC["CarController"]
    RI["RadarInterface"]
    RC["riviancan.py"]
    VAL["values.py"]
  end

  CAN_PT["Bus.pt (Powertrain)"] --> CS
  CAN_ADAS["Bus.adas (ADAS)"] --> CS
  CAN_CAM["Bus.cam (Camera)"] --> CS

  CS --> CI
  CI --> CC
  CC --> RC
  
  RC --> CAN_PT
  RC --> CAN_CAM

  VAL --> CI
  VAL --> CS
  VAL --> CC
```
**Sources:** [opendbc/car/rivian/interface.py:9-12](), [opendbc/car/rivian/carcontroller.py:6-7](), [opendbc/car/rivian/carstate.py:11-20]()

## Vehicle Identification and Fingerprinting

Rivian uses a VIN-based fuzzy fingerprinting method to identify the vehicle platform, supplemented by CAN message detection for hardware generation.

### VIN-based Fuzzy Fingerprinting
The `match_fw_to_car_fuzzy` function uses the World Manufacturer Identifier (WMI), Vehicle Descriptor Section (VDS), and Vehicle Identifier Section (VIS) to resolve the specific model and year.

*   **WMI:** `7FC` (Truck/R1T) or `7PD` (MPV/R1S) [opendbc/car/rivian/values.py:10-13]().
*   **VDS:** The first character identifies the model line (`T` for R1T, `S` for R1S) [opendbc/car/rivian/values.py:15-18]().
*   **VIS:** The first character identifies the model year (e.g., `N`=2022, `P`=2023, `R`=2024, `S`=2025) [opendbc/car/rivian/values.py:20-26]().

### Hardware Generations (GEN2)
Hardware generation is detected by the presence of specific CAN messages. If `SCCM_WheelTouch` (ID `0x321`) is missing from the powertrain bus, the vehicle is flagged as `RivianFlags.GEN2` [opendbc/car/rivian/interface.py:21-22](). Gen 2 vehicles (2025+) handle driver interaction differently and do not expose the capacitive steering wheel sensor on the same bus.

**Sources:** [opendbc/car/rivian/values.py:66-77](), [opendbc/car/rivian/interface.py:21-22]()

## CarState: CAN Parsing

`CarState.update` parses signals from three CAN parsers corresponding to the pt, adas, and cam buses.

*   **Speed:** Derived from `ESP_Status` -> `ESP_Vehicle_Speed` (KPH) and converted to m/s using `CV.KPH_TO_MS` [opendbc/car/rivian/carstate.py:27-28]().
*   **Steering:** Torque is read from `EPAS_SystemStatus` -> `EPAS_TorsionBarTorque`, while the angle comes from `EPAS_AdasStatus` -> `EPAS_InternalSas` [opendbc/car/rivian/carstate.py:40-42]().
*   **Gears:** Mapped via `GEAR_MAP` using the `VDM_Prndl_Status` signal [opendbc/car/rivian/values.py:111-117](), [opendbc/car/rivian/carstate.py:70]().
*   **Cruise State:** `cruiseState.enabled` is determined by `ACM_Status` -> `ACM_FeatureStatus` from the camera bus [opendbc/car/rivian/carstate.py:50]().

**Sources:** [opendbc/car/rivian/carstate.py:20-99]()

## CarController: Vehicle Control

The `CarController` converts openpilot actuators into Rivian-specific CAN messages using the `riviancan.py` helper functions.

### Lateral Control
Rivian uses torque-based steering. The maximum allowable torque is speed-dependent, defined by `STEER_MAX_LOOKUP` in `CarControllerParams`.

| Speed (m/s) | Max Torque |
| :--- | :--- |
| 9.0 | 350 |
| 17.0 | 250 |

The controller applies limits using `apply_driver_steer_torque_limits` with a `STEER_DELTA_UP` of 3 and `STEER_DELTA_DOWN` of 5 [opendbc/car/rivian/values.py:130-133]().

### Longitudinal Control
If `openpilotLongitudinalControl` is enabled, the controller sends acceleration requests via `create_longitudinal`.
*   **Limits:** Acceleration is clipped between -3.5 m/s² and 2.0 m/s² [opendbc/car/rivian/values.py:138-139]().
*   **Message:** `ACM_longitudinalRequest` [opendbc/car/rivian/riviancan.py:66-77]().

When using stock longitudinal, the controller manipulates the `VDM_AdasInterfaceStatus` to cancel the factory cruise control when requested by sending an "available" status before "unavailable" [opendbc/car/rivian/carcontroller.py:42-52]().

**Sources:** [opendbc/car/rivian/carcontroller.py:23-52](), [opendbc/car/rivian/values.py:120-140]()

## Radar Interface

The Rivian `RadarInterface` parses tracks from the Mando front radar. It monitors 32 track messages starting at address `0x500` [opendbc/car/rivian/radar_interface.py:8-9]().

*   **Filtering:** The interface filters for valid states (1, 2, 3, 4, 7) and specific modes (2=LRR, 3=SRR_and_LRR) to reduce phantom braking from stationary objects like guardrails [opendbc/car/rivian/radar_interface.py:52-57]().
*   **Coordinate Transformation:** Azimuth and distance are converted to longitudinal (`dRel`) and lateral (`yRel`) offsets [opendbc/car/rivian/radar_interface.py:65-67]().

**Sources:** [opendbc/car/rivian/radar_interface.py:49-73]()

## Safety and Message Helpers

Safety is enforced via the `rivian` safety model in panda. Rivian CAN messages utilize a custom checksum calculated using a CRC-8 polynomial `0x1D` [opendbc/car/rivian/riviancan.py:1-11]().

### Message Helpers (`riviancan.py`)

| Function | Purpose | Target Message |
| :--- | :--- | :--- |
| `create_lka_steering` | Sends torque requests for Lane Keep Assist | `ACM_lkaHbaCmd` |
| `create_wheel_touch` | Forwards/spoofs steering wheel touch status (Gen 1 only) | `SCCM_WheelTouch` |
| `create_longitudinal` | Sends acceleration requests | `ACM_longitudinalRequest` |
| `create_adas_status` | Forwards VDM ADAS status and interface states | `VDM_AdasSts` |

**Sources:** [opendbc/car/rivian/riviancan.py:14-100]()

### Safety Validation Logic
The safety implementation ensures that:
1.  **Driver Torque:** Commands do not exceed limits relative to driver input [opendbc/safety/tests/test_rivian.py:32-40]().
2.  **Ignition:** Detected via `VDM_EpasPowerMode` in the `VDM_OutputSignals` message; requires two consecutive messages to change state [opendbc/safety/tests/test_rivian.py:153-173]().
3.  **Integrity:** Counters and checksums are validated for critical messages like `ESP_Status` and `VDM_PropStatus` [opendbc/safety/tests/test_rivian.py:92-110]().

**Sources:** [opendbc/safety/tests/test_rivian.py:12-22](), [opendbc/safety/tests/test_rivian.py:153-174]()

---

# Page: Other Manufacturers

# Other Manufacturers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yaml](.github/labeler.yaml)
- [opendbc/can/dbc.py](opendbc/can/dbc.py)
- [opendbc/car/body/fingerprints.py](opendbc/car/body/fingerprints.py)
- [opendbc/car/body/values.py](opendbc/car/body/values.py)
- [opendbc/car/chrysler/carstate.py](opendbc/car/chrysler/carstate.py)
- [opendbc/car/chrysler/chryslercan.py](opendbc/car/chrysler/chryslercan.py)
- [opendbc/car/chrysler/interface.py](opendbc/car/chrysler/interface.py)
- [opendbc/car/docs.py](opendbc/car/docs.py)
- [opendbc/car/ford/carstate.py](opendbc/car/ford/carstate.py)
- [opendbc/car/ford/fordcan.py](opendbc/car/ford/fordcan.py)
- [opendbc/car/fw_versions.py](opendbc/car/fw_versions.py)
- [opendbc/car/gm/carstate.py](opendbc/car/gm/carstate.py)
- [opendbc/car/gm/fingerprints.py](opendbc/car/gm/fingerprints.py)
- [opendbc/car/gm/gmcan.py](opendbc/car/gm/gmcan.py)
- [opendbc/car/gm/values.py](opendbc/car/gm/values.py)
- [opendbc/car/mazda/carstate.py](opendbc/car/mazda/carstate.py)
- [opendbc/car/mazda/fingerprints.py](opendbc/car/mazda/fingerprints.py)
- [opendbc/car/mazda/values.py](opendbc/car/mazda/values.py)
- [opendbc/car/mg/__init__.py](opendbc/car/mg/__init__.py)
- [opendbc/car/mg/carcontroller.py](opendbc/car/mg/carcontroller.py)
- [opendbc/car/mg/carstate.py](opendbc/car/mg/carstate.py)
- [opendbc/car/mg/fingerprints.py](opendbc/car/mg/fingerprints.py)
- [opendbc/car/mg/interface.py](opendbc/car/mg/interface.py)
- [opendbc/car/mg/mgcan.py](opendbc/car/mg/mgcan.py)
- [opendbc/car/mg/values.py](opendbc/car/mg/values.py)
- [opendbc/car/nissan/carcontroller.py](opendbc/car/nissan/carcontroller.py)
- [opendbc/car/nissan/carstate.py](opendbc/car/nissan/carstate.py)
- [opendbc/car/nissan/fingerprints.py](opendbc/car/nissan/fingerprints.py)
- [opendbc/car/nissan/interface.py](opendbc/car/nissan/interface.py)
- [opendbc/car/nissan/values.py](opendbc/car/nissan/values.py)
- [opendbc/car/psa/__init__.py](opendbc/car/psa/__init__.py)
- [opendbc/car/psa/carcontroller.py](opendbc/car/psa/carcontroller.py)
- [opendbc/car/psa/carstate.py](opendbc/car/psa/carstate.py)
- [opendbc/car/psa/fingerprints.py](opendbc/car/psa/fingerprints.py)
- [opendbc/car/psa/interface.py](opendbc/car/psa/interface.py)
- [opendbc/car/psa/psacan.py](opendbc/car/psa/psacan.py)
- [opendbc/car/psa/values.py](opendbc/car/psa/values.py)
- [opendbc/car/subaru/carstate.py](opendbc/car/subaru/carstate.py)
- [opendbc/car/subaru/fingerprints.py](opendbc/car/subaru/fingerprints.py)
- [opendbc/car/subaru/subarucan.py](opendbc/car/subaru/subarucan.py)
- [opendbc/dbc/bmw_e9x_e8x.dbc](opendbc/dbc/bmw_e9x_e8x.dbc)
- [opendbc/dbc/ford_lincoln_base_pt.dbc](opendbc/dbc/ford_lincoln_base_pt.dbc)
- [opendbc/dbc/generator/chrysler/_stellantis_common.dbc](opendbc/dbc/generator/chrysler/_stellantis_common.dbc)
- [opendbc/dbc/generator/chrysler/chrysler_pacifica_2017_hybrid.dbc](opendbc/dbc/generator/chrysler/chrysler_pacifica_2017_hybrid.dbc)
- [opendbc/dbc/generator/chrysler/chrysler_ram_hd.dbc](opendbc/dbc/generator/chrysler/chrysler_ram_hd.dbc)
- [opendbc/dbc/generator/gm/gm_global_a_powertrain.dbc](opendbc/dbc/generator/gm/gm_global_a_powertrain.dbc)
- [opendbc/dbc/generator/nissan/_nissan_common.dbc](opendbc/dbc/generator/nissan/_nissan_common.dbc)
- [opendbc/dbc/gwm_haval_h6_phev_2024.dbc](opendbc/dbc/gwm_haval_h6_phev_2024.dbc)
- [opendbc/dbc/mg.dbc](opendbc/dbc/mg.dbc)
- [opendbc/dbc/psa_aee2010_r3.dbc](opendbc/dbc/psa_aee2010_r3.dbc)
- [opendbc/dbc/volvo_v40_2017_pt.dbc](opendbc/dbc/volvo_v40_2017_pt.dbc)
- [opendbc/dbc/volvo_v60_2015_pt.dbc](opendbc/dbc/volvo_v60_2015_pt.dbc)
- [opendbc/safety/modes/mg.h](opendbc/safety/modes/mg.h)
- [opendbc/safety/modes/subaru.h](opendbc/safety/modes/subaru.h)
- [opendbc/safety/tests/test_chrysler.py](opendbc/safety/tests/test_chrysler.py)
- [opendbc/safety/tests/test_gm.py](opendbc/safety/tests/test_gm.py)
- [opendbc/safety/tests/test_mazda.py](opendbc/safety/tests/test_mazda.py)
- [opendbc/safety/tests/test_mg.py](opendbc/safety/tests/test_mg.py)
- [opendbc/safety/tests/test_nissan.py](opendbc/safety/tests/test_nissan.py)
- [opendbc/safety/tests/test_subaru.py](opendbc/safety/tests/test_subaru.py)
- [opendbc/safety/tests/test_subaru_preglobal.py](opendbc/safety/tests/test_subaru_preglobal.py)
- [opendbc/safety/tests/test_volkswagen_mlb.py](opendbc/safety/tests/test_volkswagen_mlb.py)

</details>



This page documents the technical implementation details for General Motors (GM), Nissan, Chrysler/FCA, Subaru, Mazda, PSA (Peugeot/Citroën), and MG. These manufacturers follow the standard OpenDBC integration pattern but utilize brand-specific flags, custom safety parameters, and distinct CAN parsing logic.

## General Motors (GM)

GM vehicles utilize the Global A architecture. The implementation supports both ASCM (Active Safety Control Module) based vehicles and newer Camera-based ACC platforms.

### CarState and CAN Parsing
GM `CarState` utilizes three primary CAN parsers: `pt` (powertrain), `cam` (camera), and `loopback` [opendbc/car/gm/carstate.py:44-46](). 
- **Wheel Speeds**: Rear wheel speeds are sampled specifically to match the safety firmware requirements [opendbc/car/gm/carstate.py:75-78]().
- **Brake Logic**: Different thresholds are applied based on `networkLocation`. For non-camera cars, a conservative `BrakePedalPos >= 8` is used to avoid intermittent faults caused by loose pedal rods [opendbc/car/gm/carstate.py:85-92]().
- **Regen Braking**: For EVs (direct transmission), regen paddle state is mapped to `regenBraking` [opendbc/car/gm/carstate.py:95-96]().

### CarControllerParams and Tuning
GM defines `STEER_MAX` at 300, corresponding to approximately 3Nm of torque [opendbc/car/gm/values.py:13](). 
- **Lateral Tuning**: GM uses a non-linear torque model for specific vehicles like the Bolt EUV and Silverado, implemented via a sigmoid-linear function `torque_from_lateral_accel_siglin_func` [opendbc/car/gm/interface.py:16-20, 50-60]().
- **Longitudinal Control**: The implementation supports `openpilotLongitudinalControl` for ASCM and specific Camera ACC vehicles [opendbc/car/gm/interface.py:118-128]().

### GM Brand-Specific Flags
| Flag | Description |
| :--- | :--- |
| `HW_CAM` | Hardware configuration for camera-based ACC [opendbc/car/gm/values.py:63](). |
| `HW_CAM_LONG` | Enables openpilot longitudinal control on camera hardware [opendbc/car/gm/values.py:64](). |
| `EV` | Configures safety parameters for Electric Vehicles [opendbc/car/gm/values.py:65](). |

Sources: [opendbc/car/gm/carstate.py:18-138](), [opendbc/car/gm/interface.py:23-149](), [opendbc/car/gm/values.py:12-65]()

---

## Nissan

Nissan's implementation focuses on ProPILOT integration, utilizing angle-based steering control for newer models.

### Control Strategy
Nissan utilizes `AngleSteeringLimits` for lateral control, with a reasonable limit of 600 degrees [opendbc/car/nissan/values.py:14-20]().
- **Steering Pressed**: Driver override is detected by filtering `STEER_TORQUE_DRIVER` samples over a window of 12 (defined as `TORQUE_SAMPLES`) [opendbc/car/nissan/carstate.py:11, 100-102]().
- **Speed Conversion**: The system checks `HUD_SETTINGS` or `HUD` messages to determine if the vehicle is using MPH or KPH for speed setpoint conversion [opendbc/car/nissan/carstate.py:82-86]().

### CarState Implementation
Nissan `CarState` parses data from three buses: `pt`, `cam`, and `adas` [opendbc/car/nissan/carstate.py:28-30](). 
- **Altima Deviation**: The Altima differs significantly from the Leaf/Rogue platforms, reading cruise state and set speed from different CAN messages (`CRUISE_STATE` vs `PRO_PILOT`) and requiring a different bus configuration in `get_can_parsers` [opendbc/car/nissan/carstate.py:58-80, 138-143]().

Sources: [opendbc/car/nissan/carstate.py:14-143](), [opendbc/car/nissan/values.py:13-78]()

---

## Chrysler / Stellantis

The Chrysler implementation supports the Pacifica, Jeep Grand Cherokee, and Ram truck platforms.

### Platform Distinctions
- **CUSW (Compact US Wide)**: Used by vehicles like the Jeep Cherokee. These use a distinct safety model `chryslerCusw` and a separate parsing function `update_cusw` [opendbc/car/chrysler/carstate.py:31-32, 104-149](), [opendbc/car/chrysler/interface.py:35-37]().
- **RAM_CARS**: Includes Ram 1500 (DT) and Heavy Duty (HD). These vehicles use `ESP_8` for speed data and `Transmission_Status` for gear state, whereas other Chrysler vehicles use `SPEED_1` and `GEAR` [opendbc/car/chrysler/carstate.py:53-58]().

### Safety and Steering
Chrysler vehicles utilize torque-based steering. A notable flag `HIGHER_MIN_STEERING_SPEED` is applied to newer EPS firmware (versions >= `6841`), raising the minimum steer speed to 17.5 m/s [opendbc/car/chrysler/interface.py:40-45, 79-82]().

Sources: [opendbc/car/chrysler/carstate.py:10-156](), [opendbc/car/chrysler/interface.py:10-87]()

---

## Subaru

Subaru's implementation covers Global (Gen1/Gen2) and Pre-global platforms.

### CarState and Safety Flags
Subaru uses a variety of flags to handle architectural shifts:
- **SubaruFlags.HYBRID**: Redirects throttle and wheel speed parsing to the `alt` bus [opendbc/car/subaru/carstate.py:24, 42]().
- **SubaruFlags.GLOBAL_GEN2**: Signals like `Brake` and `Wheel_Speeds` are moved to the `alt` bus [opendbc/car/subaru/carstate.py:29, 42]().
- **SubaruFlags.LKAS_ANGLE**: Newer models (e.g., 2024+ Crosstrek) use `Steering_2` for angle data instead of the traditional `Steering_Torque` message [opendbc/car/subaru/carstate.py:63-71]().

### Steering Rate Calculation
Since many Subaru platforms do not provide a native steering rate signal, OpenDBC calculates it using the `CanSignalRateCalculator` at a frequency of 50Hz [opendbc/car/subaru/carstate.py:16, 75]().

Sources: [opendbc/car/subaru/carstate.py:10-138](), [opendbc/car/subaru/values.py:6-76]()

---

## Mazda

Mazda implementation focuses on the CX-5 and CX-9 platforms.

### CarState Parsing
- **LKAS Block**: Mazda vehicles provide an `LKAS_BLOCK` signal in the `STEER_RATE` message. If active, it indicates steering is temporarily limited due to low speed or driver interference [opendbc/car/mazda/carstate.py:68, 101]().
- **Steering Threshold**: `steeringPressed` is determined by comparing `STEER_TORQUE_SENSOR` against `LKAS_LIMITS.STEER_THRESHOLD` [opendbc/car/mazda/carstate.py:52-53]().

Sources: [opendbc/car/mazda/carstate.py:10-133]()

---

## PSA (Peugeot / Citroën)

The PSA implementation is currently **dashcam-only**. It utilizes angle-based steering control via the `psa_aee2010_r3.dbc`.

### PSA Data Flow
PSA uses the `psa_aee2010_r3.dbc` to define its CAN network [opendbc/dbc/psa_aee2010_r3.dbc]().

PSA System Data Flow:
```mermaid
graph LR
    subgraph "CAN Bus Inputs"
        PT["Powertrain Bus"]
    end

    subgraph "CarState Parsing"
        PS["opendbc/car/psa/carstate.py"]
        SA["Steering Angle Signal"]
        SS["Speed / Wheel Speeds"]
    end

    subgraph "CarController Strategy"
        PC["opendbc/car/psa/carcontroller.py"]
        AC["Angle-based Steering Command"]
    end

    PT --> PS
    PS --> SA
    PS --> SS
    SA --> PC
    PC --> AC
```
Sources: [opendbc/car/psa/carstate.py](), [opendbc/car/psa/values.py](), [opendbc/dbc/psa_aee2010_r3.dbc]()

---

## MG (MG 5 EV)

The MG implementation specifically targets the MG 5 EV and is currently **dashcam-only**. Unlike PSA, it utilizes torque-based steering.

### MG Implementation Details
- **Steering**: Implements torque-based lateral control [opendbc/car/mg/carcontroller.py]().
- **Parsing**: `CarState` parses powertrain and camera messages to populate standard `structs.CarState` fields [opendbc/car/mg/carstate.py]().
- **Safety**: Uses a dedicated safety mode to gate torque commands and monitor driver override [opendbc/car/mg/interface.py]().

Sources: [opendbc/car/mg/carstate.py](), [opendbc/car/mg/carcontroller.py](), [opendbc/car/mg/values.py](), [opendbc/car/mg/interface.py]()

---

## Technical Architecture Diagram

The following diagram bridges the manufacturer-specific implementations to the common `CarInterfaceBase` and `CarStateBase` classes.

Manufacturer Class Mapping:
```mermaid
classDiagram
    class CarInterfaceBase {
        <<Abstract>>
        +_get_params()
    }
    class CarStateBase {
        <<Abstract>>
        +update()
    }

    class GM_CarInterface {
        +get_steer_feedforward_volt()
        +torque_from_lateral_accel()
    }
    class Nissan_CarState {
        +update()
        +get_can_parsers()
    }
    class Chrysler_CarState {
        +update_cusw()
    }
    class MG_CarInterface {
        +update()
    }

    CarInterfaceBase <|-- GM_CarInterface
    CarInterfaceBase <|-- MG_CarInterface
    CarStateBase <|-- Nissan_CarState
    CarStateBase <|-- Chrysler_CarState

    GM_CarInterface ..> GM_CarState : uses
    Nissan_CarState ..> Nissan_PlatformConfig : references
    MG_CarInterface ..> MG_CarState : uses
```
Sources: [opendbc/car/interfaces.py](), [opendbc/car/gm/interface.py:23-149](), [opendbc/car/nissan/carstate.py:14-136](), [opendbc/car/chrysler/carstate.py:10-102](), [opendbc/car/mg/interface.py]()

---

## Summary Table of Key Deviations

| Manufacturer | Steering Method | Primary Bus Layout | Notable Signal Handling |
| :--- | :--- | :--- | :--- |
| **GM** | Torque | pt, cam, loopback | Loopback used for counter-based fault avoidance [opendbc/car/gm/carstate.py:58-60](). |
| **Nissan** | Angle | pt, cam, adas | HUD speed is often 1 unit lower than CAN speed [opendbc/car/nissan/carstate.py:87](). |
| **Chrysler** | Torque | pt, cam | Separate parsing path for CUSW platforms [opendbc/car/chrysler/carstate.py:31](). |
| **Subaru** | Torque/Angle | pt, cam, alt | Heavy use of `alt` bus for Global Gen2/Hybrid [opendbc/car/subaru/carstate.py:21](). |
| **Mazda** | Torque | pt, cam | Uses `LKAS_BLOCK` to flag temporary steering faults [opendbc/car/mazda/carstate.py:101](). |
| **PSA** | Angle | pt | Dashcam-only implementation [opendbc/car/psa/carstate.py](). |
| **MG** | Torque | pt, cam | Dashcam-only implementation for MG 5 EV [opendbc/car/mg/carstate.py](). |

Sources: [opendbc/car/gm/carstate.py:44-60](), [opendbc/car/nissan/carstate.py:87](), [opendbc/car/chrysler/carstate.py:31](), [opendbc/car/subaru/carstate.py:21](), [opendbc/car/mazda/carstate.py:101](), [opendbc/car/psa/carstate.py](), [opendbc/car/mg/carstate.py]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/car_diff.yml](.github/workflows/car_diff.yml)
- [opendbc/car/fingerprints.py](opendbc/car/fingerprints.py)
- [opendbc/car/ford/tests/test_ford.py](opendbc/car/ford/tests/test_ford.py)
- [opendbc/car/gm/tests/test_gm.py](opendbc/car/gm/tests/test_gm.py)
- [opendbc/car/honda/fingerprints.py](opendbc/car/honda/fingerprints.py)
- [opendbc/car/logreader.py](opendbc/car/logreader.py)
- [opendbc/car/rlog.capnp](opendbc/car/rlog.capnp)
- [opendbc/car/tests/car_diff.py](opendbc/car/tests/car_diff.py)
- [opendbc/car/tests/routes.py](opendbc/car/tests/routes.py)
- [opendbc/car/tests/test_models.py](opendbc/car/tests/test_models.py)
- [opendbc/car/torque_data/override.toml](opendbc/car/torque_data/override.toml)
- [opendbc/car/torque_data/substitute.toml](opendbc/car/torque_data/substitute.toml)
- [opendbc/safety/tests/misra/test_mutation.py](opendbc/safety/tests/misra/test_mutation.py)
- [opendbc/testing.py](opendbc/testing.py)

</details>



## Purpose and Scope

This document covers the testing infrastructure used to validate opendbc functionality. The primary focus is the Python-level car testing layer: pytest configuration, the `CarTestRoute` route definitions in `routes.py`, the `car_diff` CI job and its reference snapshot workflow, and how `test_models.py` validates model behavior against real drive logs. The safety testing layer (C safety unit tests, mutation testing, and `libsafety_py` bindings) is documented in detail in [Safety Replay and Coverage](#7.2). For information about the build system, see [Build System and Dependencies](#2.1).

## Test Architecture Overview

The opendbc testing framework consists of multiple layers, from low-level safety C unit tests to high-level integration replays using real-world driving data.

**CI/CD Job Architecture**

```mermaid
graph TB
    CI[".github/workflows/tests.yml"]

    subgraph "tests_job"
        TESTSH["test.sh"]
        SCONS["scons -j8"]
        PYTEST["pytest opendbc/"]
    end

    subgraph "safety_tests_job"
        SAFETY_SH["opendbc/safety/tests/test.sh"]
        LIBSAFETY["libsafety_py.py"]
        SAFETYCOMMON["safety/tests/common.py"]
    end

    subgraph "mutation_job"
        TEST_MUTATION["opendbc/safety/tests/misra/test_mutation.py"]
    end

    subgraph "car_diff_job"
        CARDIFFPY["opendbc/car/tests/car_diff.py"]
        CIARTIFACTS["commaai/ci-artifacts (car_diff branch)"]
    end

    subgraph "test_models_job"
        TEST_MODELS["opendbc/car/tests/test_models.py"]
        ROUTESPY["opendbc/car/tests/routes.py"]
        LOGREADER["opendbc/car/logreader.py"]
    end

    CI --> TESTSH
    CI --> SAFETY_SH
    CI --> TEST_MUTATION
    CI --> CARDIFFPY
    CI --> TEST_MODELS

    TESTSH --> SCONS
    TESTSH --> PYTEST

    SAFETY_SH --> LIBSAFETY
    LIBSAFETY --> SAFETYCOMMON

    CARDIFFPY -->|"--update-refs on master"| CIARTIFACTS
    TEST_MODELS --> ROUTESPY
    TEST_MODELS --> LOGREADER
```

Sources: [.github/workflows/car_diff.yml:1-45](), [opendbc/car/tests/car_diff.py:1-32](), [opendbc/safety/tests/misra/test_mutation.py:49-71]()

## Python Testing Framework

### CarTestRoute and routes.py

`opendbc/car/tests/routes.py` serves as the database of ground-truth driving data for every supported vehicle. It maps `Platform` members (the `CAR` enum) to specific route segments.

*   **CarTestRoute Structure**: The `CarTestRoute` class is a `NamedTuple` that defines the data required to replay a vehicle's behavior: `route` (device_id/timestamp), `car_model` (the `Platform` enum member), and an optional `segment` index [opendbc/car/tests/routes.py:41-45]().
*   **Coverage**: The file maintains a list of `non_tested_cars` that currently lack suitable route data for full integration testing [opendbc/car/tests/routes.py:22-38]().

**Route Association Diagram**

```mermaid
graph LR
    subgraph "Code Entity Space (values.py)"
        HONDA_PLATFORM["HONDA.HONDA_ACCORD"]
        TOYOTA_PLATFORM["TOYOTA.TOYOTA_COROLLA"]
        FORD_PLATFORM["FORD.FORD_BRONCO_SPORT_MK1"]
    end

    subgraph "Data Entity Space (routes.py)"
        R_HONDA["CarTestRoute('08a3deb07573f157/2020-03-06--16-11-19', ...)"]
        R_TOYOTA["CarTestRoute('TOYOTA.TOYOTA_COROLLA', ...)"]
        R_FORD["CarTestRoute('54827bf84c38b14f/2023-01-25--14-14-11', ...)"]
    end

    HONDA_PLATFORM -- "defined in" --> R_HONDA
    TOYOTA_PLATFORM -- "defined in" --> R_TOYOTA
    FORD_PLATFORM -- "defined in" --> R_FORD
```

Sources: [opendbc/car/tests/routes.py:47-121](), [opendbc/car/tests/test_models.py:21-23]()

## car_diff CI Job

The `car_diff` job prevents unintended changes to vehicle parameters or state parsing logic. It works by replaying CAN messages from defined routes and comparing the resulting `CarParams` and `CarState` against a reference snapshot.

*   **Replay Mechanism**: `replay_segment` uses `can_fingerprint` to identify the car and then runs the `CarInterface.update()` loop for the entire segment [opendbc/car/tests/car_diff.py:61-80]().
*   **Comparison**: `dict_diff` compares the current `CarParams` (CP) and `CarState` (CS) against reference data, using a `TOLERANCE` of `1e-4` for floats and ignoring volatile fields like `cumLagMs` [opendbc/car/tests/car_diff.py:25-35]().
*   **Snapshot Workflow**: Reference snapshots are stored as compressed pickle files (`.zst`). The CI workflow downloads these from `ci-artifacts` and comments the diff on the Pull Request [opendbc/car/tests/car_diff.py:126-132](), [.github/workflows/car_diff.yml:38-45]().

Sources: [opendbc/car/tests/car_diff.py:1-109](), [.github/workflows/car_diff.yml:1-45]()

## Integration Testing (test_models.py)

The `test_models.py` script performs high-level validation by replaying segments and checking for safety violations or parsing errors.

*   **Log Processing**: It uses `LogReader` to parse `rlog.capnp` events, extracting `can` messages and `carParams` [opendbc/car/tests/test_models.py:108-147]().
*   **Safety Hook Validation**: The test instantiates `libsafety` and sets safety hooks based on the `CarParams` defined in the log [opendbc/car/tests/test_models.py:186-188]().
*   **Sharding**: To maintain performance, tests are sharded across multiple jobs using `NUM_JOBS` and `JOB_ID` environment variables [opendbc/car/tests/test_models.py:40-57]().

Sources: [opendbc/car/tests/test_models.py:1-188](), [opendbc/car/logreader.py:24-69](), [opendbc/car/rlog.capnp:34-121]()

## Sub-Pages

For detailed documentation on specific test suites, see the following child pages:

*   **[Car Interface Tests](#7.1)**: Details on `test_car_interfaces.py` (instantiation and parameter validation), `test_lateral_limits.py` (steering compliance), and `test_can_fingerprint.py`.
*   **[Safety Replay and Coverage](#7.2)**: Details on replaying drives through the safety layer, mutation testing (`test_mutation.py`), and the MISRA C coverage reports.

Sources: [opendbc/safety/tests/misra/test_mutation.py:49-71]()

---

# Page: Car Interface Tests

# Car Interface Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/can/tests/test_dbc_parser.py](opendbc/can/tests/test_dbc_parser.py)
- [opendbc/car/body/interface.py](opendbc/car/body/interface.py)
- [opendbc/car/car_helpers.py](opendbc/car/car_helpers.py)
- [opendbc/car/ford/tests/test_ford.py](opendbc/car/ford/tests/test_ford.py)
- [opendbc/car/gm/tests/test_gm.py](opendbc/car/gm/tests/test_gm.py)
- [opendbc/car/hyundai/interface.py](opendbc/car/hyundai/interface.py)
- [opendbc/car/hyundai/tests/test_hyundai.py](opendbc/car/hyundai/tests/test_hyundai.py)
- [opendbc/car/hyundai/values.py](opendbc/car/hyundai/values.py)
- [opendbc/car/mazda/interface.py](opendbc/car/mazda/interface.py)
- [opendbc/car/mock/interface.py](opendbc/car/mock/interface.py)
- [opendbc/car/tests/test_can_fingerprint.py](opendbc/car/tests/test_can_fingerprint.py)
- [opendbc/car/tests/test_car_interfaces.py](opendbc/car/tests/test_car_interfaces.py)
- [opendbc/car/tests/test_lateral_limits.py](opendbc/car/tests/test_lateral_limits.py)
- [opendbc/car/tests/test_models.py](opendbc/car/tests/test_models.py)
- [opendbc/car/tests/test_routes.py](opendbc/car/tests/test_routes.py)
- [opendbc/car/toyota/tests/test_toyota.py](opendbc/car/toyota/tests/test_toyota.py)
- [opendbc/safety/tests/misra/test_mutation.py](opendbc/safety/tests/misra/test_mutation.py)
- [opendbc/testing.py](opendbc/testing.py)

</details>



The Car Interface test suite provides automated validation for vehicle-specific logic within the `opendbc` repository. It ensures that the abstraction layer correctly translates raw CAN bus data into standardized `CarState` structures and that control commands are within safe physical and regulatory limits.

## Test Suite Overview

The testing framework is composed of unit tests for interface instantiation, physical limit verification, and replay-based regression testing.

| Test Module | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| `test_car_interfaces.py` | Validates `CarState` and `CarController` instantiation across all supported platforms using fuzzy data. | `TestCarInterfaces`, `get_fuzzy_car_interface` |
| `test_lateral_limits.py` | Verifies compliance with ISO lateral acceleration and jerk limits for torque-controlled cars. | `TestLateralLimits`, `calculate_0_5s_jerk` |
| `test_can_fingerprint.py` | Validates the logic for identifying a vehicle based on CAN message sets. | `can_fingerprint`, `eliminate_incompatible_cars` |
| `test_models.py` | Replays real drive segments (routes) to verify `CarInterface` and `RadarInterface` behavior against recorded logs. | `TestCarModelBase`, `LogReader` |

Sources: [opendbc/car/tests/test_car_interfaces.py:1-131](), [opendbc/car/tests/test_lateral_limits.py:1-69](), [opendbc/car/tests/test_models.py:98-188]()

## Car Interface Validation

`test_car_interfaces.py` uses randomized testing to ensure that `CarInterface` objects can be initialized and updated without crashing, even with unexpected or incomplete data.

### Initialization and Sanity Checks
The test suite iterates through every platform defined in `PLATFORMS` and performs the following checks:
*   **Physical Constants:** Asserts that vehicle metadata (mass, wheelbase, center-to-front ratio) falls within realistic physical ranges [opendbc/car/tests/test_car_interfaces.py:44-47]().
*   **Tuning Parameters:** Validates that PID or Torque-based lateral tuning parameters are mathematically sound (e.g., no `NaN` values, positive factors, and matching breakpoints/values lengths) [opendbc/car/tests/test_car_interfaces.py:54-63]().
*   **Interface Execution:** Simulates control cycles by calling `update([])` and `apply(CC, now_nanos)` to ensure the internal state machine transitions correctly under both disabled and enabled `CarControl` states [opendbc/car/tests/test_car_interfaces.py:69-82]().
*   **Radar Interface:** Verifies that a `RadarInterface` can be instantiated and handles empty CAN data or faults correctly [opendbc/car/tests/test_car_interfaces.py:85-98]().

### Fuzzy Testing Data Flow
This diagram illustrates how `get_fuzzy_car_interface` bridges the gap between randomized testing strategies and the concrete `CarInterface` implementations.

**Car Interface Fuzzy Testing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RandomData["Randomized CAN/FW Data"]
        Validation["Platform Sanity Validation"]
    end

    subgraph "Code Entity Space"
        Fuzzy["Fuzzy Object"]
        FuzzyCI["get_fuzzy_car_interface()"]
        CarInterface["CarInterface (brand-specific)"]
        CarParams["structs.CarParams"]
        TestLoop["_make_car_test()"]
    end

    RandomData --> Fuzzy
    Fuzzy -->|fuzzy.choice| FuzzyCI
    FuzzyCI -->|CarInterface.get_params()| CarParams
    CarParams --> CarInterface
    CarInterface --> TestLoop
    TestLoop --> Validation
```
Sources: [opendbc/car/tests/test_car_interfaces.py:21-35](), [opendbc/car/tests/test_car_interfaces.py:38-100]()

## Lateral Limits Verification

`test_lateral_limits.py` ensures that the steering commands generated by `CarController` do not exceed the safety limits defined by **ISO 11270**.

### Jerk and Acceleration Calculations
The test calculates the lateral jerk over a 0.5-second window using the platform's `STEER_DELTA_UP` and `STEER_DELTA_DOWN` parameters [opendbc/car/tests/test_lateral_limits.py:48-61]().

*   **Max Lateral Jerk Up:** Limited to 2.5 m/s³ (+ 0.5 m/s³ tolerance) [opendbc/car/tests/test_lateral_limits.py:13-15]().
*   **Max Lateral Jerk Down:** Limited to 5.0 m/s³ [opendbc/car/tests/test_lateral_limits.py:14-14]().
*   **Max Lateral Acceleration:** Must not exceed `ISO_LATERAL_ACCEL` (typically 3.0 m/s²) [opendbc/car/tests/test_lateral_limits.py:68-69]().

Sources: [opendbc/car/tests/test_lateral_limits.py:12-18](), [opendbc/car/tests/test_lateral_limits.py:48-69]()

## CAN Fingerprinting Logic

The fingerprinting system identifies a vehicle by observing the set of CAN IDs present on the bus and their respective data lengths.

### Implementation Detail
*   **`can_fingerprint()`**: The core loop that receives CAN packets and maintains a list of `candidate_cars`. It continues until only one candidate remains or a timeout (2.0s) occurs [opendbc/car/car_helpers.py:42-80]().
*   **`eliminate_incompatible_cars()`**: For every received message, this function checks if the message ID and length are valid for each remaining candidate. If a message is "alien" to a platform's fingerprint definition, that platform is removed from the candidates [opendbc/car/car_helpers.py:63-64]().

**Fingerprint Identification Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        BusTraffic["CAN Bus Traffic"]
        Identify["Vehicle Identification"]
    end

    subgraph "Code Entity Space"
        CanRecv["CanRecvCallable"]
        Helper["can_fingerprint()"]
        Eliminate["eliminate_incompatible_cars()"]
        Fingerprints["all_legacy_fingerprint_cars()"]
        Candidate["car_fingerprint (String)"]
    end

    BusTraffic --> CanRecv
    CanRecv --> Helper
    Helper --> Eliminate
    Fingerprints --> Eliminate
    Eliminate -->|Filter| Helper
    Helper --> Candidate
    Candidate --> Identify
```
Sources: [opendbc/car/car_helpers.py:42-80](), [opendbc/car/car_helpers.py:8-9]()

## Route-Based Integration Testing

`test_models.py` performs high-fidelity validation by replaying real drive segments (routes) through the `CarInterface`.

### Key Components
*   **`LogReader`**: Used to parse `rlog` files containing CAN traffic, `carParams`, and `pandaStates` [opendbc/car/tests/test_models.py:108-148]().
*   **`TestCarModelBase`**: A base class that sets up the `CarInterface` using the `CarParams` found in the log and executes the replay [opendbc/car/tests/test_models.py:98-188]().
*   **`libsafety_py`**: The test suite integrates with the C safety library to verify that the replayed CAN messages comply with panda safety models [opendbc/car/tests/test_models.py:186-188]().

### Reference Routes
Test routes are defined in `opendbc/car/tests/routes.py`. Every supported platform is required to have at least one valid route segment for testing, otherwise `test_routes.py` will fail the build [opendbc/car/tests/test_routes.py:8-13]().

Sources: [opendbc/car/tests/test_models.py:98-160](), [opendbc/car/tests/test_routes.py:8-13](), [opendbc/car/tests/routes.py:21-21]()

---

# Page: Safety Replay and Coverage

# Safety Replay and Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendbc/car/carlog.py](opendbc/car/carlog.py)
- [opendbc/car/disable_ecu.py](opendbc/car/disable_ecu.py)
- [opendbc/car/ford/tests/test_ford.py](opendbc/car/ford/tests/test_ford.py)
- [opendbc/car/gm/tests/test_gm.py](opendbc/car/gm/tests/test_gm.py)
- [opendbc/car/tests/test_models.py](opendbc/car/tests/test_models.py)
- [opendbc/safety/modes/elm327.h](opendbc/safety/modes/elm327.h)
- [opendbc/safety/modes/hyundai_common.h](opendbc/safety/modes/hyundai_common.h)
- [opendbc/safety/modes/volkswagen_common.h](opendbc/safety/modes/volkswagen_common.h)
- [opendbc/safety/tests/libsafety/libsafety_py.py](opendbc/safety/tests/libsafety/libsafety_py.py)
- [opendbc/safety/tests/libsafety/safety.c](opendbc/safety/tests/libsafety/safety.c)
- [opendbc/safety/tests/misra/coverage_table](opendbc/safety/tests/misra/coverage_table)
- [opendbc/safety/tests/misra/main.c](opendbc/safety/tests/misra/main.c)
- [opendbc/safety/tests/misra/test_misra.sh](opendbc/safety/tests/misra/test_misra.sh)
- [opendbc/safety/tests/misra/test_mutation.py](opendbc/safety/tests/misra/test_mutation.py)
- [opendbc/safety/tests/safety_replay/__init__.py](opendbc/safety/tests/safety_replay/__init__.py)
- [opendbc/safety/tests/safety_replay/helpers.py](opendbc/safety/tests/safety_replay/helpers.py)
- [opendbc/safety/tests/safety_replay/replay_drive.py](opendbc/safety/tests/safety_replay/replay_drive.py)
- [opendbc/safety/tests/test.sh](opendbc/safety/tests/test.sh)
- [opendbc/testing.py](opendbc/testing.py)

</details>



The Safety Replay and Coverage infrastructure provides a rigorous validation pipeline for the panda safety layer. This system ensures that the C-based safety logic correctly handles real-world driving data, maintains 100% code coverage, and adheres to MISRA C:2012 standards.

## Safety Replay Infrastructure

The safety replay system allows developers to pass historical CAN logs through the safety firmware to verify that legitimate openpilot commands are not blocked and that safety violations are correctly identified.

### Replay Data Flow

The replay process involves extracting CAN traffic from drive logs (typically `rlog` or `qlog` files) and feeding them into a compiled version of the safety engine.

1.  **Log Parsing**: `LogReader` is used to load messages from a route [opendbc/safety/tests/safety_replay/replay_drive.py:87-99]().
2.  **State Initialization**: `init_segment` prepares the safety state by finding the first steering message in the log and setting the initial safety state (torque, angle, or curvature) to match [opendbc/safety/tests/safety_replay/helpers.py:88-111]().
3.  **Hook Execution**: 
    *   `can` messages are passed to `safety_rx_hook` [opendbc/safety/tests/safety_replay/replay_drive.py:55]().
    *   `sendcan` messages (commands sent by openpilot) are passed to `safety_tx_hook` [opendbc/safety/tests/safety_replay/replay_drive.py:41]().
4.  **Validation**: The replay fails if any `sendcan` message is blocked while `controls_allowed` is true, or if any RX checks fail [opendbc/safety/tests/safety_replay/replay_drive.py:73]().

### Key Replay Components

| Component | Role |
| :--- | :--- |
| `replay_drive.py` | Orchestrates the replay of a full route or segment through a specific safety mode [opendbc/safety/tests/safety_replay/replay_drive.py:12-73](). |
| `helpers.py` | Contains vehicle-specific logic for identifying steering messages and extracting steer values (torque/angle) from raw CAN data [opendbc/safety/tests/safety_replay/helpers.py:15-81](). |
| `libsafety_py.py` | Python CFFI wrapper that compiles `safety.c` into `libsafety.so` for testing [opendbc/safety/tests/libsafety/libsafety_py.py:13-37](). |

### Replay Architecture Diagram

This diagram illustrates how the Python-based replay tools interface with the C safety logic via the `libsafety` shared object.

"Replay Logic to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Python Space"
        LR["LogReader (openpilot)"]
        RD["replay_drive.py"]
        H["helpers.py"]
        LS_PY["libsafety_py.py"]
    end

    subgraph "C Space (libsafety.so)"
        S_C["safety.c"]
        SH["safety.h"]
        HOOKS["safety_rx_hook / safety_tx_hook"]
    end

    LR -->|msgs| RD
    RD -->|extract steer| H
    RD -->|CFFI calls| LS_PY
    LS_PY -->|dlopen| S_C
    S_C -->|includes| SH
    RD -->|validate| HOOKS
```
Sources: [opendbc/safety/tests/safety_replay/replay_drive.py:7-14](), [opendbc/safety/tests/libsafety/libsafety_py.py:129-137](), [opendbc/safety/tests/libsafety/safety.c:12-14]()

## Code Coverage Pipeline

To ensure the safety layer is robustly tested, the repository enforces 100% line coverage on all safety-related C files.

### Gcovr Integration
The `test.sh` script manages the coverage lifecycle [opendbc/safety/tests/test.sh:1-38]():
1.  **Compilation**: `libsafety_py.py` compiles the safety code with coverage flags `-fprofile-arcs` and `-ftest-coverage` [opendbc/safety/tests/libsafety/libsafety_py.py:27-28]().
2.  **Execution**: Unit tests are discovered and run via `unittest` [opendbc/safety/tests/test.sh:13]().
3.  **Reporting**: `gcovr` processes the resulting `.gcda` and `.gcno` files to generate an HTML report or verify the 100% threshold [opendbc/safety/tests/test.sh:25-38]().

### Coverage Mapping

"Coverage Infrastructure to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Build & Test"
        TS["test.sh"]
        LSPY["libsafety_py.py"]
        UT["unittest discover"]
    end

    subgraph "Artifacts"
        GCDA["*.gcda files"]
        GCNO["*.gcno files"]
    end

    subgraph "Analysis"
        GCOVR["gcovr"]
        MISRA["test_misra.sh"]
    end

    TS --> LSPY
    LSPY -->|CC flags| UT
    UT --> GCDA
    UT --> GCNO
    GCDA --> GCOVR
    GCNO --> GCOVR
    GCOVR -->|--fail-under-line=100| TS
    MISRA -->|generate-table| CT["coverage_table"]
```
Sources: [opendbc/safety/tests/test.sh:10-38](), [opendbc/safety/tests/libsafety/libsafety_py.py:18-28](), [opendbc/safety/tests/misra/test_misra.sh:17-21]()

## MISRA C Compliance and Mutation Testing

The safety layer is subject to strict static analysis and mutation testing to prevent regressions in code quality and safety enforcement.

### MISRA C:2012 Coverage
Compliance is tracked using `cppcheck` and a dedicated `coverage_table` [opendbc/safety/tests/misra/coverage_table:1-156](). The `test_misra.sh` script runs exhaustive checks against the safety codebase, using a custom suppression list and specific platform definitions (`arm32-wchar_t4`) to match the panda hardware [opendbc/safety/tests/misra/test_misra.sh:40-47]().

### Mutation Testing (`test_mutation.py`)
Mutation testing ensures that the MISRA checks are actually effective. The `test_mutation.py` script performs the following [opendbc/safety/tests/misra/test_mutation.py:49-71]():
1.  **Injection**: Randomly selects a safety C file and injects a known MISRA violation (e.g., using `sizeof` on an expression with side effects, MISRA rule 13.6) [opendbc/safety/tests/misra/test_mutation.py:28-46]().
2.  **Execution**: Runs `test_misra.sh` on the modified codebase [opendbc/safety/tests/misra/test_mutation.py:65-66]().
3.  **Verification**: Asserts that the MISRA check fails and identifies the correct rule violation [opendbc/safety/tests/misra/test_mutation.py:69-71]().

| Mutation Rule | Description | Implementation |
| :--- | :--- | :--- |
| `misra-c2012-13.4` | Assignment in expression | `(x=2) && (y=2)` [opendbc/safety/tests/misra/test_mutation.py:26]() |
| `misra-c2012-14.4` | Non-boolean if condition | `if (len - 8)` [opendbc/safety/tests/misra/test_mutation.py:30]() |
| `misra-c2012-20.5` | Use of `#undef` | `#undef TEST` [opendbc/safety/tests/misra/test_mutation.py:33]() |

Sources: [opendbc/safety/tests/misra/test_misra.sh:28-57](), [opendbc/safety/tests/misra/test_mutation.py:18-46](), [opendbc/safety/tests/misra/coverage_table:1-10]()

---

# Page: Car Documentation System

# Car Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [docs/CARS.md](docs/CARS.md)
- [opendbc/can/dbc.py](opendbc/can/dbc.py)
- [opendbc/car/CARS_template.md](opendbc/car/CARS_template.md)
- [opendbc/car/chrysler/chryslercan.py](opendbc/car/chrysler/chryslercan.py)
- [opendbc/car/chrysler/values.py](opendbc/car/chrysler/values.py)
- [opendbc/car/docs.py](opendbc/car/docs.py)
- [opendbc/car/docs_definitions.py](opendbc/car/docs_definitions.py)
- [opendbc/car/extra_cars.py](opendbc/car/extra_cars.py)
- [opendbc/car/ford/fordcan.py](opendbc/car/ford/fordcan.py)
- [opendbc/car/fw_query_definitions.py](opendbc/car/fw_query_definitions.py)
- [opendbc/car/psa/carstate.py](opendbc/car/psa/carstate.py)
- [opendbc/car/rivian/values.py](opendbc/car/rivian/values.py)
- [opendbc/car/tests/test_docs.py](opendbc/car/tests/test_docs.py)
- [opendbc/car/tests/test_fw_fingerprint.py](opendbc/car/tests/test_fw_fingerprint.py)
- [opendbc/car/values.py](opendbc/car/values.py)
- [opendbc/safety/tests/test_volkswagen_mlb.py](opendbc/safety/tests/test_volkswagen_mlb.py)

</details>



This page documents the pipeline that produces `docs/CARS.md` — a human-readable table of every car model known to opendbc, its support level, and its hardware requirements. It covers the data model (`CarDocs`, `SupportType`), the extra-cars system for community and incompatible vehicles, the generation script, the template, and the GitHub Actions automation.

For information about how individual car platforms are structured in Python, see [Car Interface Architecture](#5). For the firmware fingerprinting system that identifies which car model is connected, see [Vehicle Fingerprinting and Identification](#4).

---

## Overview

`docs/CARS.md` is a fully **generated file**. It must not be edited by hand — the file header warns: `<!--- AUTOGENERATED FROM selfdrive/car/CARS_template.md, DO NOT EDIT. --->` [docs/CARS.md:1](). The pipeline that produces it runs:

1. Collects `CarDocs` instances from every platform in every brand package.
2. Supplements those with `ExtraCarDocs` instances from `extra_cars.py` (community and incompatible cars).
3. Initializes each `CarDocs` object against the platform's `CarParams`.
4. Sorts the resulting list and renders it via a template.
5. Writes the result to `docs/CARS.md`.

**Generation pipeline diagram**

```mermaid
flowchart TD
    A["Per-brand values.py\n(CarDocs in platform configs)"]
    B["extra_cars.py\n(CAR enum / ExtraPlatformConfig)"]
    C["docs.py: get_all_footnotes()"]
    D["docs.py: build_sorted_car_docs_list()"]
    E["docs.py: get_all_car_docs()"]
    F["docs.py: generate_cars_md()"]
    G["CARS_template.md\n(Template)"]
    H["docs/CARS.md\n(output)"]

    A -->|"platform.config.car_docs"| D
    B -->|"EXTRA_PLATFORMS"| D
    C -->|"all_footnotes dict"| D
    D -->|"sorted list[CarDocs]"| E
    E --> F
    G --> F
    F --> H
```

Sources: [opendbc/car/docs.py:22-117](), [opendbc/car/CARS_template.md:1-7](), [docs/CARS.md:1-5]()

---

## Data Model: `docs_definitions.py`

All documentation-related types live in `opendbc/car/docs_definitions.py`.

### `SupportType`

`SupportType` is an `Enum` that categorizes each vehicle's support status. It is the most visible field in the generated table.

| Enum Member | Display String | Meaning |
|---|---|---|
| `UPSTREAM` | `Upstream` | Actively maintained, plug-and-play |
| `REVIEW` | `Under review` | Merged but awaiting safety validation |
| `DASHCAM` | `Dashcam mode` | Won't engage; may work in community forks |
| `COMMUNITY` | `Community` | Not upstream; available in community forks |
| `CUSTOM` | `Custom` | Upstream but non-standard install |
| `INCOMPATIBLE` | `Not compatible` | Fundamental incompatibility (FlexRay, SecOC, etc.) |

Sources: [opendbc/car/docs_definitions.py:35-42]()

### `Column` and `ExtraCarsColumn`

Two enums control which columns appear in the rendered Markdown.

- `Column` — full column set used for the detailed per-car breakdown (make, model, package, longitudinal control type, minimum speeds, steering torque star, hardware list, video links).
- `ExtraCarsColumn` — simplified four-column set (`Make`, `Model`, `Package`, `Support Level`) used in `CARS.md`.

```python
class Column(Enum):
  MAKE = "Make"
  MODEL = "Model"
  PACKAGE = "Supported Package"
  LONGITUDINAL = "ACC"
  FSR_LONGITUDINAL = "No ACC accel below"
  FSR_STEERING = "No ALC below"
  STEERING_TORQUE = "Steering Torque"
  AUTO_RESUME = "Resume from stop"
  HARDWARE = "Hardware Needed"
  VIDEO = "Video"
  SETUP_VIDEO = "Setup Video"
```

Sources: [opendbc/car/docs_definitions.py:14-32]()

### `CarDocs`

`CarDocs` is a `@dataclass` that represents one car model entry. It is embedded directly in each platform config's `car_docs` list (e.g., in `rivian/values.py` [opendbc/car/rivian/values.py:50-63]()). For details, see [CarDocs Definitions and Support Types](#8.1).

**Key fields:**

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Full name: `"Make Model Year"` |
| `package` | `str` | Required trim / package for US market |
| `video` | `str \| None` | YouTube video URL |
| `footnotes` | `list[Enum]` | Footnote references for the table |
| `car_parts` | `CarParts` | Physical hardware (harness, cables, tools) |

Sources: [opendbc/car/docs_definitions.py:226-240]()

### `CarDocs` class diagram

```mermaid
classDiagram
    class CarDocs {
        +str name
        +str package
        +str video
        +list footnotes
        +CarParts car_parts
        +SupportType support_type
        +bool merged
        +__post_init__()
        +init(CP, all_footnotes)
        +init_make(CP)
        +get_column(column, star_icon, video_icon, footnote_tag)
        +get_extra_cars_column(column)
    }
    class ExtraCarDocs {
        +package = "All"
        +merged = False
    }
    class CommunityCarDocs {
        +init_make(CP)
    }
    class ToyotaSecurityCarDocs {
        +init_make(CP)
    }
    class GMSecurityCarDocs {
        +init_make(CP)
    }
    class FlexRayCarDocs {
        +init_make(CP)
    }

    CarDocs <|-- ExtraCarDocs
    ExtraCarDocs <|-- CommunityCarDocs
    ExtraCarDocs <|-- ToyotaSecurityCarDocs
    ExtraCarDocs <|-- GMSecurityCarDocs
    ExtraCarDocs <|-- FlexRayCarDocs
```

Sources: [opendbc/car/docs_definitions.py:226-391](), [opendbc/car/extra_cars.py:7-33]()

---

## Extra Cars: `extra_cars.py`

`extra_cars.py` defines vehicles that are **not** part of any active brand package but still appear in `CARS.md`. This covers community-supported cars, cars blocked by CAN bus security, and FlexRay cars.

### Structure

`extra_cars.py` defines a `CAR` class that inherits from `Platforms`. Each member is an `ExtraPlatformConfig` that holds a list of `ExtraCarDocs` subclass instances [opendbc/car/extra_cars.py:35-37]().

```
CAR (Platforms)
├── EXTRA_HONDA      → [CommunityCarDocs, GMSecurityCarDocs, ...]
├── EXTRA_HYUNDAI    → [CommunityCarDocs, ...]
├── EXTRA_TOYOTA     → [ToyotaSecurityCarDocs, ...]
└── EXTRA_VOLKSWAGEN → [FlexRayCarDocs, ...]
```

### `ExtraCarDocs` subclasses

Each subclass overrides `init_make(CP)` to set the correct `support_type` and `support_link`:

| Class | `support_type` | `support_link` |
|---|---|---|
| `CommunityCarDocs` | `COMMUNITY` | `"#community"` |
| `ToyotaSecurityCarDocs` | `INCOMPATIBLE` | `"#can-bus-security"` |
| `GMSecurityCarDocs` | `INCOMPATIBLE` | `"#can-bus-security"` |
| `FlexRayCarDocs` | `INCOMPATIBLE` | `"#flexray"` |

Sources: [opendbc/car/extra_cars.py:8-33]()

---

## Generation Script: `docs.py`

`opendbc/car/docs.py` is the entry point for generation. For details, see [CARS.md Generation Pipeline](#8.2).

### Key functions

**`get_params_for_docs(platform) -> CarParams`**
Calls `interfaces[platform].get_params(...)` with `docs=True`, `is_release=True`, and `alpha_long=True`. If the platform has no real interface (extra cars), it falls back to `MOCK.MOCK` [opendbc/car/docs.py:31-36]().

**`build_sorted_car_docs_list(platforms, footnotes=None) -> list[CarDocs]`**
Iterates every platform, initializes `CarDocs` via `init_make(CP)` and `init(CP, footnotes)`, and sorts them using a natural sort key [opendbc/car/docs.py:52-70]().

**`generate_cars_md(all_car_docs, template_fn, **kwargs) -> str`**
Loads the template from `template_fn`, then uses `string.Template.substitute` with the collected car data and formatting [opendbc/car/docs.py:105-117]().

### Data flow through `docs.py`

```mermaid
flowchart TD
    PL["Platform enum\n(all brand values.py)"]
    EP["extra_cars.CAR\n(EXTRA_PLATFORMS)"]
    UNION["ExtraPlatform union\nEXTRA_PLATFORMS dict"]
    GFD["get_params_for_docs(platform)\n→ CarParams"]
    BSDL["build_sorted_car_docs_list(platforms, footnotes)"]
    GAF["get_all_footnotes()\n→ dict[Enum, int]"]
    GACD["get_all_car_docs()\n→ list[CarDocs]"]
    GCM["generate_cars_md(all_car_docs, template_fn)\n→ str"]
    TMPL["CARS_template.md\n(Template)"]
    OUT["docs/CARS.md"]

    PL --> UNION
    EP --> UNION
    UNION --> BSDL
    GAF --> BSDL
    GFD --> BSDL
    BSDL --> GACD
    GACD --> GCM
    TMPL --> GCM
    GCM --> OUT
```

Sources: [opendbc/car/docs.py:26-117]()

---

## GitHub Actions Automation

The workflow `update-cars-docs` keeps `docs/CARS.md` current without manual intervention. It runs daily and on manual dispatch.

**Key Steps:**
1. **Build Extensions:** Runs `scons` to build C extensions (required for CAN parsing logic imported by `docs.py`).
2. **Generate Docs:** Executes `python opendbc/car/docs.py`.
3. **Commit Changes:** Uses a GitHub Action to push updates to `docs/CARS.md` automatically.

---

## End-to-End Component Map

```mermaid
flowchart LR
    subgraph "docs_definitions.py"
        CD["CarDocs\n(dataclass)"]
        ECD["ExtraCarDocs\n(dataclass)"]
        ST["SupportType\n(Enum)"]
        COL["Column\n(Enum)"]
        ECC["ExtraCarsColumn\n(Enum)"]
    end

    subgraph "extra_cars.py"
        ECAR["CAR\n(Platforms)"]
        CMTY["CommunityCarDocs"]
        TSEC["ToyotaSecurityCarDocs"]
        GSEC["GMSecurityCarDocs"]
        FLEX["FlexRayCarDocs"]
    end

    subgraph "docs.py"
        GACD2["get_all_car_docs()"]
        GCMD["generate_cars_md()"]
        GAF2["get_all_footnotes()"]
        BSDL2["build_sorted_car_docs_list()"]
    end

    subgraph "CARS_template.md"
        TMPL2["Template Strings"]
    end

    CD --> BSDL2
    ECD --> ECAR
    ECAR --> CMTY
    ECAR --> TSEC
    ECAR --> GSEC
    ECAR --> FLEX
    ECAR --> BSDL2
    ST --> CD
    COL --> CD
    ECC --> TMPL2
    GAF2 --> BSDL2
    BSDL2 --> GACD2
    GACD2 --> GCMD
    TMPL2 --> GCMD
    GCMD -->|"docs/CARS.md"| OUT2["Output"]
```

Sources: [opendbc/car/docs_definitions.py:1-400](), [opendbc/car/extra_cars.py:1-89](), [opendbc/car/docs.py:1-117](), [opendbc/car/CARS_template.md:1-7]()

---

# Page: CarDocs Definitions and Support Types

# CarDocs Definitions and Support Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [docs/CARS.md](docs/CARS.md)
- [opendbc/car/CARS_template.md](opendbc/car/CARS_template.md)
- [opendbc/car/chrysler/values.py](opendbc/car/chrysler/values.py)
- [opendbc/car/docs_definitions.py](opendbc/car/docs_definitions.py)
- [opendbc/car/extra_cars.py](opendbc/car/extra_cars.py)
- [opendbc/car/fw_query_definitions.py](opendbc/car/fw_query_definitions.py)
- [opendbc/car/rivian/values.py](opendbc/car/rivian/values.py)
- [opendbc/car/tests/test_docs.py](opendbc/car/tests/test_docs.py)
- [opendbc/car/tests/test_fw_fingerprint.py](opendbc/car/tests/test_fw_fingerprint.py)
- [opendbc/car/values.py](opendbc/car/values.py)

</details>



The Car Documentation (CarDocs) system is a structured framework within `opendbc` used to generate public-facing vehicle support information. It defines the capabilities, hardware requirements, and maturity levels of every supported vehicle platform. This data is primarily consumed by the `docs.py` script to generate the `CARS.md` file [docs/CARS.md:1-3]() and is used by external web services like `comma.ai/vehicles`.

## CarDocs Dataclass Lifecycle

The core of the documentation system is the `CarDocs` dataclass. It acts as a bridge between the raw `CarParams` (defined in `structs.py`) and human-readable documentation.

### Data Flow and Initialization
When the documentation pipeline runs, it iterates through every `PlatformConfig` and instantiates the associated `CarDocs` objects.

1.  **Instantiation**: `CarDocs` is defined in [opendbc/car/docs_definitions.py:202-212](). It requires a `name` (e.g., "Toyota Corolla 2020") and an optional `package` description.
2.  **`init_make(CP)`**: This method extracts the vehicle's make from the `CarParams.brand` attribute [opendbc/car/docs_definitions.py:236-238]().
3.  **`init(CP, footnotes)`**: The main initialization routine. It populates the `row` dictionary, which maps `Column` enums to their respective values (Stars, strings, or booleans) [opendbc/car/docs_definitions.py:240-272]().
4.  **Star Rating Logic**: During `init()`, the system determines steering torque capabilities by comparing `maxLateralAccel` against the `GOOD_TORQUE_THRESHOLD` (1.0 m/s²) [opendbc/car/docs_definitions.py:10-10](). If the vehicle meets this threshold, it receives a `Star.FULL` rating for steering torque [opendbc/car/docs_definitions.py:260-264]().

### Diagram: Documentation Lifecycle
```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["PlatformConfig (values.py)"]
        CD["CarDocs Instance"]
        CP["CarParams (structs.py)"]
        DP["docs.py"]
    end

    subgraph "Natural Language Space"
        MD["CARS.md"]
        WEB["comma.ai/vehicles"]
    end

    DP -- "calls get_params_for_docs()" --> CP
    DP -- "calls init_make(CP)" --> CD
    DP -- "calls init(CP)" --> CD
    PC -- "contains" --> CD
    CD -- "populates" --> ROW["CarDocs.row (Dict)"]
    ROW -- "rendered by Jinja2" --> MD
    ROW -- "exported to" --> WEB
```
**Sources:** [opendbc/car/docs_definitions.py:202-272](), [opendbc/car/docs.py:32-71]()

## Support Categories and Enums

The system uses several enums to standardize reporting across hundreds of models.

### SupportType
The `SupportType` enum [opendbc/car/docs_definitions.py:35-41]() categorizes the maturity and availability of a car port:
*   **UPSTREAM**: Actively maintained by comma, plug-and-play in release versions of openpilot.
*   **REVIEW**: Dashcam mode, but planned for official support after safety validation.
*   **DASHCAM**: Software support exists, but control is disabled due to safety/quality gaps.
*   **COMMUNITY**: Available in custom forks, not validated by comma. Defined in `extra_cars.py` [opendbc/car/extra_cars.py:8-12]().
*   **CUSTOM**: Upstream, but lacks a standard harness or requires unusual installation.
*   **INCOMPATIBLE**: Known fundamental issues like FlexRay or SecOC security [opendbc/car/docs_definitions.py:41-41]().

### Capability Columns and Stars
The `Column` enum [opendbc/car/docs_definitions.py:14-25]() defines what is reported in the documentation tables, such as `LONGITUDINAL` (ACC) and `STEERING_TORQUE`. 

The `Star` enum [opendbc/car/docs_definitions.py:44-47]() provides a visual representation of capability:
*   `FULL`: Feature is fully supported and meets performance thresholds.
*   `HALF`: Feature is supported but limited (e.g., no steering below a certain speed).
*   `EMPTY`: Feature is not supported.

**Sources:** [opendbc/car/docs_definitions.py:14-47](), [opendbc/car/extra_cars.py:4-41]()

## Bill of Materials (BOM) Definitions

`opendbc` maintains a structured list of hardware components required for each vehicle. This is managed through `CarParts` and `CarHarness`.

### CarParts and BasePart
A `BasePart` [opendbc/car/docs_definitions.py:51-55]() is a recursive dataclass that can contain other parts. For example, a `Device.four` automatically includes a `Mount.mount` and a `Cable.obd_c_cable_2ft` [opendbc/car/docs_definitions.py:150-150](). The `CarParts` class aggregates these [opendbc/car/docs_definitions.py:165-182]().

### CarHarness
The `CarHarness` enum [opendbc/car/docs_definitions.py:100-147]() defines the specific vehicle interface connector.
*   **Standard Parts**: Most harnesses include a `harness_box` and `comma_power` by default [opendbc/car/docs_definitions.py:95-96]().
*   **Custom Parts**: Some harnesses, like `CarHarness.subaru_a`, add specific tools like a `pry_tool` and `socket_8mm_deep` to the BOM [opendbc/car/docs_definitions.py:107-107]().
*   **OBD-II**: The `obd_ii` harness is marked with `has_connector=False` to hide it from standard harness connector pages [opendbc/car/docs_definitions.py:134-134]().

### Diagram: Hardware BOM Mapping
```mermaid
graph LR
    subgraph "Hardware Entities"
        CH["CarHarness (EnumBase)"]
        CP["CarParts (Dataclass)"]
        BP["BasePart"]
        PT["PartType (Enum)"]
    end

    subgraph "System Names"
        BOM["Bill of Materials"]
        CONN["Connector Type"]
    end

    CP -- "contains list of" --> CH
    CH -- "inherits from" --> BP
    BP -- "recursive parts" --> BP
    CH -- "associated with" --> PT
    CP -- "generates" --> BOM
    CH -- "identifies" --> CONN
```
**Sources:** [opendbc/car/docs_definitions.py:51-181]()

## Integration in Manufacturer Values

Each manufacturer implementation uses these definitions to declare its support status. 

*   **Rivian**: Uses `RivianCarDocs` [opendbc/car/rivian/values.py:28-30]() and defines the `CAR.RIVIAN_R1` platform with multiple entries for different years, specifying `CarHarness.rivian_a` [opendbc/car/rivian/values.py:49-61]().
*   **Chrysler**: Uses `ChryslerCarDocs` [opendbc/car/chrysler/values.py:22-26]() which defaults to `CarHarness.fca` and `package="Adaptive Cruise Control (ACC)"`.
*   **Extra Cars**: The `extra_cars.py` module defines non-upstream vehicles, such as `ToyotaSecurityCarDocs` for vehicles with SecOC [opendbc/car/extra_cars.py:15-18]() and `FlexRayCarDocs` for Audi models [opendbc/car/extra_cars.py:29-32]().

**Sources:** [opendbc/car/rivian/values.py:28-63](), [opendbc/car/chrysler/values.py:22-98](), [opendbc/car/extra_cars.py:1-89]()

## Validation and Constraints

The `test_docs.py` suite enforces strict rules on these definitions to ensure documentation quality:
*   **Duplicate Years**: Ensures no overlapping years for the same model under `UPSTREAM` support [opendbc/car/tests/test_docs.py:16-26]().
*   **Harness Requirements**: Every `UPSTREAM` car must specify exactly one `PartType.connector` and one `PartType.mount` [opendbc/car/tests/test_docs.py:68-79]().
*   **Naming Conventions**: Enforces standardized naming (e.g., using "Electric" instead of "EV" for Hyundai) [opendbc/car/tests/test_docs.py:34-49]().
*   **Torque Stars**: Validates brand-specific assumptions, such as ensuring certain Honda models have `Star.EMPTY` for torque [opendbc/car/tests/test_docs.py:50-59]().

**Sources:** [opendbc/car/tests/test_docs.py:11-79]()

---

# Page: CARS.md Generation Pipeline

# CARS.md Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-cars-docs.yml](.github/workflows/update-cars-docs.yml)
- [MANIFEST.in](MANIFEST.in)
- [docs/CARS.md](docs/CARS.md)
- [opendbc/__init__.py](opendbc/__init__.py)
- [opendbc/can/dbc.py](opendbc/can/dbc.py)
- [opendbc/can/tests/__init__.py](opendbc/can/tests/__init__.py)
- [opendbc/car/CARS_template.md](opendbc/car/CARS_template.md)
- [opendbc/car/chrysler/chryslercan.py](opendbc/car/chrysler/chryslercan.py)
- [opendbc/car/docs.py](opendbc/car/docs.py)
- [opendbc/car/extra_cars.py](opendbc/car/extra_cars.py)
- [opendbc/car/ford/fordcan.py](opendbc/car/ford/fordcan.py)
- [opendbc/car/psa/carstate.py](opendbc/car/psa/carstate.py)
- [opendbc/car/tests/test_docs.py](opendbc/car/tests/test_docs.py)
- [opendbc/dbc/generator/chrysler/_stellantis_common_ram.py](opendbc/dbc/generator/chrysler/_stellantis_common_ram.py)
- [opendbc/safety/tests/test_volkswagen_mlb.py](opendbc/safety/tests/test_volkswagen_mlb.py)

</details>



The `CARS.md` generation pipeline is an automated system responsible for aggregating vehicle support metadata from across the `opendbc` repository and rendering it into human-readable documentation. This pipeline ensures that the [docs/CARS.md]() file remains the single source of truth for supported vehicles, hardware requirements, and feature capabilities.

## Data Aggregation and Flow

The pipeline operates by traversing the car configurations defined in each manufacturer's sub-package, extracting `CarDocs` metadata, and merging it with community-maintained vehicle lists.

### Documentation Data Flow
The following diagram illustrates how vehicle data moves from static definitions in the car folders to the final Markdown output.

**Vehicle Metadata Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDocs["docs/CARS.md"]
    end

    subgraph "Code Entity Space"
        subgraph "Per-Brand Values"
            BrandCAR["CAR (Platforms Enum)"]
            BrandDocs["CarDocs / PlatformConfig"]
        end

        subgraph "Extra Cars"
            ExtraCars["extra_cars.py"]
            CommunityDocs["CommunityCarDocs"]
            IncompatibleDocs["FlexRay/SecurityDocs"]
        end

        Generator["docs.py"]
        Template["CARS_template.md"]
        
        BrandCAR -->|Contains| BrandDocs
        BrandDocs -->|Aggregated by| Generator
        ExtraCars -->|Merged by| Generator
        Template -->|Rendered by| Generator
        Generator -->|Writes| UserDocs
    end

    BrandCAR -- "Defines models like 'Rivian R1S'" --> BrandDocs
    UserDocs -- "Displays support level 'Upstream'" --> Generator
```
Sources: [opendbc/car/docs.py:23-30](), [opendbc/car/extra_cars.py:35-57]()

## Core Generation Logic

The generation script `opendbc/car/docs.py` handles the heavy lifting of sorting, filtering, and rendering.

### Key Functions

1.  **`get_params_for_docs(platform)`**: Instantiates a `CarParams` object for a specific vehicle platform. It calls the platform's `get_params` method with specific flags: `alpha_long=True`, `is_release=True`, and `docs=True`. This ensures the documentation reflects the features available in a production-ready environment. [opendbc/car/docs.py:31-36]()
2.  **`build_sorted_car_docs_list(platforms, ...)`**: Iterates through all platforms, initializes their `CarDocs` objects using the generated `CarParams`, and appends them to a master list. [opendbc/car/docs.py:52-67]()
3.  **`_natural_sort_key(s)`**: Implements a natural sort algorithm (e.g., "Model 9" comes before "Model 10") and uses NFKD normalization to ensure accented characters are sorted correctly with their base letters. [opendbc/car/docs.py:46-49]()
4.  **`get_all_car_docs()`**: The primary entry point for external consumers (like the comma.ai website). it aggregates all platforms including those defined in `EXTRA_PLATFORMS`. [opendbc/car/docs.py:74-77]()

### Rendering with Jinja2
The pipeline uses the Python `string.Template` engine (and `jinja2` in the CI environment) to render [opendbc/car/CARS_template.md](). The template utilizes logic to:
*   Substitute `$car_count` with the total number of vehicles. [opendbc/car/docs.py:110-111]()
*   Map `ExtraCarsColumn` enums to table headers and rows via `_build_cars_table`. [opendbc/car/docs.py:80-101]()
*   Apply conditional formatting based on `SupportType`. [opendbc/car/CARS_template.md:15-50]()

Sources: [opendbc/car/docs.py:105-117](), [opendbc/car/CARS_template.md:1-7]()

## Extra Cars and Community Support

Not all vehicles listed in `CARS.md` have full upstream support in the `opendbc` car folders. The `extra_cars.py` module defines vehicles that fall into special categories:

*   **`CommunityCarDocs`**: Vehicles supported by community forks but not yet upstreamed or validated by comma. [opendbc/car/extra_cars.py:7-12]()
*   **Incompatible Vehicles**: Explicitly documented vehicles that cannot be supported due to hardware limitations like **FlexRay** or **CAN Bus Security** (e.g., Toyota Security, GM Global B). [opendbc/car/extra_cars.py:15-33]()

These are merged into the `EXTRA_PLATFORMS` dictionary in `docs.py` before the final list is built. [opendbc/car/docs.py:26-28]()

Sources: [opendbc/car/extra_cars.py:35-89](), [opendbc/car/docs.py:19-30]()

## Automation and Validation

### GitHub Actions Workflow
The documentation is kept up-to-date via a daily GitHub Actions workflow: `update-cars-docs.yml`. This workflow runs `docs.py`, which generates the new `CARS.md`, and uses `git-auto-commit-action` to commit changes directly to the repository.

Sources: [.github/workflows/update-cars-docs.yml:1-24]()

### Test Suite
The `test_docs.py` suite ensures the integrity of the documentation:
*   **`test_duplicate_years`**: Verifies that a single model doesn't have overlapping year ranges in upstream support. [opendbc/car/tests/test_docs.py:16-26]()
*   **`test_missing_car_docs`**: Ensures every platform defined in the `interfaces` has a corresponding `CarDocs` entry. [opendbc/car/tests/test_docs.py:28-32]()
*   **`test_harnesses`**: Validates that every upstream vehicle specifies exactly one harness connector, one mount, and the required 2ft OBD-C cable. [opendbc/car/tests/test_docs.py:68-79]()

### Logic Flow: Document Generation
The following diagram describes the function call hierarchy during the execution of `docs.py`.

**`docs.py` Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as __main__
    participant GMD as generate_cars_md()
    participant GACD as get_all_car_docs()
    participant BSCDL as build_sorted_car_docs_list()
    participant GPFD as get_params_for_docs()
    participant Brand as BrandInterface

    CLI->>GMD: Call with template path
    GMD->>GACD: Request aggregated docs
    GACD->>BSCDL: Build list from EXTRA_PLATFORMS
    loop For Each Platform
        BSCDL->>GPFD: Get CarParams
        GPFD->>Brand: get_params(docs=True)
        Brand-->>GPFD: CarParams object
        GPFD-->>BSCDL: CarParams
        BSCDL->>BSCDL: car_docs.init(CP, footnotes)
    end
    BSCDL-->>GACD: Sorted List
    GACD-->>GMD: List[CarDocs]
    GMD->>GMD: Template.substitute()
    GMD-->>CLI: Final Markdown String
    CLI->>CLI: Write to docs/CARS.md
```
Sources: [opendbc/car/docs.py:31-36](), [opendbc/car/docs.py:52-70](), [opendbc/car/docs.py:105-115](), [opendbc/car/tests/test_docs.py:11-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [opendbc/car/__init__.py](opendbc/car/__init__.py)
- [opendbc/car/car.capnp](opendbc/car/car.capnp)
- [opendbc/car/chrysler/fingerprints.py](opendbc/car/chrysler/fingerprints.py)
- [opendbc/car/gm/interface.py](opendbc/car/gm/interface.py)
- [opendbc/car/hyundai/carstate.py](opendbc/car/hyundai/carstate.py)
- [opendbc/car/hyundai/fingerprints.py](opendbc/car/hyundai/fingerprints.py)
- [opendbc/car/interfaces.py](opendbc/car/interfaces.py)
- [opendbc/car/rivian/carcontroller.py](opendbc/car/rivian/carcontroller.py)
- [opendbc/car/rivian/carstate.py](opendbc/car/rivian/carstate.py)
- [opendbc/car/rivian/fingerprints.py](opendbc/car/rivian/fingerprints.py)
- [opendbc/car/rivian/interface.py](opendbc/car/rivian/interface.py)
- [opendbc/car/torque_data/params.toml](opendbc/car/torque_data/params.toml)
- [opendbc/car/toyota/carcontroller.py](opendbc/car/toyota/carcontroller.py)
- [opendbc/car/toyota/carstate.py](opendbc/car/toyota/carstate.py)
- [opendbc/car/toyota/fingerprints.py](opendbc/car/toyota/fingerprints.py)
- [opendbc/car/toyota/toyotacan.py](opendbc/car/toyota/toyotacan.py)
- [opendbc/car/volkswagen/carstate.py](opendbc/car/volkswagen/carstate.py)
- [opendbc/car/volkswagen/fingerprints.py](opendbc/car/volkswagen/fingerprints.py)
- [opendbc/dbc/README.md](opendbc/dbc/README.md)
- [opendbc/safety/tests/misra/checkers.txt](opendbc/safety/tests/misra/checkers.txt)
- [pyproject.toml](pyproject.toml)
- [setup.sh](setup.sh)
- [test.sh](test.sh)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific patterns used within `opendbc`. It serves as a reference for onboarding engineers to understand the intersection of automotive protocols, safety engineering, and control theory as implemented in this repository.

## CAN Bus & Communication

Terminology related to the Controller Area Network (CAN) and how `opendbc` processes these signals.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **DBC** | Database CAN. A text file format that defines the messages and signals sent over a vehicle's CAN bus. | `opendbc/dbc/` |
| **Bus** | A logical CAN network. Vehicles often have multiple (e.g., `pt` for powertrain, `cam` for camera, `alt` for alternate). | [opendbc/car/interfaces.py:49-55]() |
| **Packer** | A C++ backed utility that converts high-level Python dictionaries/structs into raw CAN byte arrays using a DBC. | [opendbc/car/toyota/carcontroller.py:12-12]() |
| **Parser** | A C++ backed utility that extracts signals from raw CAN byte arrays into usable Python values based on a DBC. | [opendbc/car/volkswagen/carstate.py:1-1]() |
| **Message** | A single frame on the CAN bus, identified by a unique ID (e.g., `0x1D2`). | [opendbc/car/volkswagen/carstate.py:38-46]() |
| **Signal** | A specific piece of data (e.g., Steering Angle) packed within a CAN Message's data bytes. | [opendbc/car/toyota/carstate.py:95-97]() |

**Sources:** [opendbc/car/interfaces.py:49-55](), [opendbc/car/toyota/carcontroller.py:12-12](), [opendbc/car/volkswagen/carstate.py:1-1](), [opendbc/car/toyota/carstate.py:95-97]()

---

## Safety System Concepts

The safety system is a hardware-in-the-loop gatekeeper that ensures `openpilot` commands do not exceed vehicle-specific physical limits.

### Safety Hooks
Functions defined in C that are executed when a CAN message is received (`rx`) or about to be transmitted (`tx`).
*   **`safety_rx_hook`**: Validates incoming data from the car (e.g., checking that the driver has not pressed the gas pedal).
*   **`safety_tx_hook`**: Validates outgoing commands from `openpilot` (e.g., ensuring steer torque is within limits).

### Key Acronyms & Variables
*   **`controls_allowed`**: A global boolean in the safety firmware. When `false`, all `tx` commands that could move the car are blocked.
*   **RT Check (Real Time)**: A safety mechanism that limits the rate of change of control signals over a sliding time window.
*   **MISRA C**: A set of software development guidelines for the C programming language to facilitate code safety and portability, enforced in the `safety/` directory. [opendbc/safety/tests/misra/checkers.txt:1-5]()

### Safety State Machine
The safety system tracks vehicle state to determine if autonomous intervention is permitted.

Map: **Safety State to Implementation**
```mermaid
graph TD
    subgraph "Natural Language State"
        A["Driver overrides with Gas"]
        B["System is Engaged"]
        C["Hardware Malfunction"]
    end

    subgraph "Code Entity (structs.CarState)"
        A --> gasPressed["bool gasPressed"]
        B --> cruiseEnabled["cruiseState.enabled"]
        C --> carFaulted["bool carFaultedNonCritical"]
    end

    subgraph "Logic Enforcement"
        gasPressed -- "If true" --> DISENGAGE["controls_allowed = false"]
        carFaulted -- "If true" --> ALERT["lowSpeedAlert or Fault"]
    end
```
**Sources:** [opendbc/car/car.capnp:155-220](), [opendbc/car/volkswagen/carstate.py:86-92](), [opendbc/car/toyota/carstate.py:119-123]()

---

## Vehicle Fingerprinting

The process of identifying the exact make, model, and year of a vehicle to load the correct DBC and safety parameters.

*   **FW Versions**: A dictionary mapping ECU addresses and descriptors to specific firmware byte strings. [opendbc/car/hyundai/fingerprints.py:11-40]()
*   **Fuzzy Fingerprinting**: Identifying a car based on the presence of certain CAN message IDs when firmware versions are unavailable or ambiguous.
*   **ECU (Electronic Control Unit)**: A generic term for any computer in the car (e.g., `fwdCamera`, `eps`, `fwdRadar`). [opendbc/car/hyundai/fingerprints.py:13-22]()
*   **UDS (Unified Diagnostic Services)**: The protocol used to query ECUs for their firmware versions (`FW_QUERY_CONFIG`).

**Sources:** [opendbc/car/hyundai/fingerprints.py:11-40](), [opendbc/car/volkswagen/fingerprints.py:10-60]()

---

## Control Theory & Vehicle Dynamics

Terms used in the `CarController` and `CarState` implementations to manage vehicle motion.

*   **`vEgo`**: The vehicle's longitudinal velocity, usually estimated using a Kalman Filter from wheel speeds. [opendbc/car/car.capnp:165-165]()
*   **`aEgo`**: The vehicle's longitudinal acceleration. [opendbc/car/car.capnp:166-166]()
*   **Lateral Control**: Managing the steering of the car (Torque-based or Angle-based). [opendbc/car/toyota/carcontroller.py:116-128]()
*   **Longitudinal Control**: Managing the gas and brakes (Acceleration-based). [opendbc/car/toyota/carcontroller.py:15-23]()
*   **`steerTorqueEps`**: The torque measured by the Electric Power Steering (EPS) motor. [opendbc/car/car.capnp:189-189]()
*   **`steeringPressed`**: A boolean indicating if the driver is applying enough torque to the wheel to override the system. [opendbc/car/toyota/carstate.py:119-120]()

### Control Flow Diagram
This diagram bridges the conceptual "Drive Loop" to the specific classes and methods in the `opendbc/car` interface.

Map: **Drive Loop to Code Entities**
```mermaid
graph LR
    subgraph "Input Space (CAN Bus)"
        RAW_CAN["Raw CAN Frames"]
    end

    subgraph "opendbc Car Interface"
        CS["CarState.update()"]
        CC["CarController.update()"]
        CP["CarParams"]
    end

    subgraph "Output Space (Actuators)"
        CMD_CAN["Command CAN Frames"]
    end

    RAW_CAN --> CS
    CS -- "structs.CarState" --> OP["openpilot Planner"]
    OP -- "structs.CarControl" --> CC
    CC --> CMD_CAN
    CP -- "Static Config" --> CS
    CP -- "Static Config" --> CC
```
**Sources:** [opendbc/car/toyota/carstate.py:54-140](), [opendbc/car/toyota/carcontroller.py:78-150](), [opendbc/car/interfaces.py:95-117]()

---

## Manufacturer Specific Jargon

| Term | Manufacturer | Definition |
|:---|:---|:---|
| **TSS2** | Toyota | Toyota Safety Sense 2.0; utilizes different steering (LTA) and longitudinal messages than TSS-P. [opendbc/car/toyota/carcontroller.py:37-40]() |
| **MQB / MLB / MEB** | VW | Modular platforms (Transverse / Longitudinal / Electric) that dictate CAN network topology. [opendbc/car/volkswagen/carstate.py:54-61]() |
| **CAN FD** | Hyundai/Rivian | Controller Area Network Flexible Data-rate; a faster CAN protocol. [opendbc/car/hyundai/carstate.py:76-78]() |
| **SecOC** | Toyota | Secure Onboard Communication; a message authentication protocol used on newer Toyota models to prevent unauthorized CAN commands. [opendbc/car/toyota/carcontroller.py:93-103]() |
| **SCC / MFC** | Hyundai | Smart Cruise Control (Radar) and Multi-Function Camera. [opendbc/car/hyundai/fingerprints.py:7-22]() |

**Sources:** [opendbc/car/toyota/carcontroller.py:37-40](), [opendbc/car/volkswagen/carstate.py:54-61](), [opendbc/car/hyundai/carstate.py:76-78](), [opendbc/car/toyota/carcontroller.py:93-103](), [opendbc/car/hyundai/fingerprints.py:7-22]()