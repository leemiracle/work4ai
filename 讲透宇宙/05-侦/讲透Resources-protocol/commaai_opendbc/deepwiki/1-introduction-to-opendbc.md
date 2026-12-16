<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/opendbc · page 1 Introduction to OpenDBC · fetched 2026-11-16 -->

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

