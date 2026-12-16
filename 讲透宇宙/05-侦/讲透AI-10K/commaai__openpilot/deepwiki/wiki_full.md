# Page: Overview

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

# Page: Supported Vehicles and Releases

# Supported Vehicles and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [openpilot/selfdrive/car/CARS_template.md](openpilot/selfdrive/car/CARS_template.md)
- [openpilot/selfdrive/car/docs.py](openpilot/selfdrive/car/docs.py)
- [openpilot/selfdrive/car/tests/test_docs.py](openpilot/selfdrive/car/tests/test_docs.py)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the vehicles supported by openpilot, hardware requirements for installation, and the release history showing how vehicle support and features have evolved over time. openpilot is an open-source driver assistance system that performs the functions of Adaptive Cruise Control (ACC) and Automated Lane Centering (ALC) for over 300 supported car models.

---

## Vehicle Support Overview

openpilot currently supports **335 vehicles** as of version 0.11.2 [docs/CARS.md:7-9](). A supported vehicle is defined as one that "just works" when a comma device is installed, providing a superior experience compared to stock ADAS systems [docs/CARS.md:5]().

### Vehicle Identification and Fingerprinting

The system identifies vehicles through a process called "fingerprinting," which maps raw vehicle data to a specific `CarParams` configuration. This is achieved through CAN bus message analysis and ECU firmware version queries. Recent updates allow for fingerprinting without the OBD-II port on all supported cars [RELEASES.md:111]().

**Diagram: Vehicle Identification Flow (Code Entities)**

```mermaid
graph TD
    subgraph "Hardware Interface"
        PANDA[pandad] --> CAN_Bus_Data[CAN_Bus_Data]
    end

    subgraph "Fingerprinting Logic"
        fingerprint[fingerprint.py] --> fw_versions[fw_versions.py]
        fw_versions --> is_fuzzy_match[is_fuzzy_match]
    end

    subgraph "Car Database"
        PLATFORMS[PLATFORMS] --> CAR_Enum[CAR_Enum]
    end

    subgraph "Configuration Output"
        CAR_Enum --> CarParams[CarParams]
    end

    Panko["pandad<br/>selfdrive/pandad/"] --> PANDA
    Filt["fingerprint.py<br/>selfdrive/car/fingerprints.py"] --> fingerprint
    FwV["fw_versions.py<br/>selfdrive/car/fw_versions.py"] --> fw_versions
    Plat["PLATFORMS<br/>opendbc.car.values"] --> PLATFORMS
    CarEn["CAR Enum<br/>selfdrive/car/*/values.py"] --> CAR_Enum
    CarP["CarParams<br/>cereal/car.capnp"] --> CarParams
```
Sources: [docs/CARS.md:7-9](), [RELEASES.md:111-112](), [RELEASES.md:127]()

### Supported Platforms and Manufacturers

Support is organized by manufacturer "car folders" within `selfdrive/car/`. Major supported makes include:
*   **Acura/Honda**: Support for Nidec and Bosch platforms. Newer Bosch C connectors are required for 2025+ models like the MDX and TLX [docs/CARS.md:14-18]().
*   **Toyota/Lexus**: Extensive support for TSS2 and newer platforms. Recent additions include the 2024 Lexus LC and 2018 Lexus LS [RELEASES.md:28](), [RELEASES.md:133]()
*   **Hyundai/Kia/Genesis**: Support for HDA and HDA2 platforms, including recent additions like the 2023 Ioniq 6 and 2017 Kia K7 [RELEASES.md:27](), [RELEASES.md:147]().
*   **Volkswagen/Audi**: Support for MQB/PQ platforms using the J533 gateway connector, alongside recent additions such as the Volkswagen ID.4 (2021-2025) and CUPRA Born (2021-2023) [docs/CARS.md:19-24](), [RELEASES.md:10-11]().
*   **Ford**: Support for Q3 and Q4 platforms, including hybrid variants of the F-150 and Mach-E [RELEASES.md:96](), [RELEASES.md:99-100]().
*   **Rivian/Tesla**: Support for Rivian R1S/R1T (including 2025 models) and Tesla Model 3/Y [RELEASES.md:19](), [RELEASES.md:81](), [RELEASES.md:98]().

Sources: [docs/CARS.md:14-24](), [RELEASES.md:10-11](), [RELEASES.md:19](), [RELEASES.md:27-28](), [RELEASES.md:81](), [RELEASES.md:96](), [RELEASES.md:99-100](), [RELEASES.md:133](), [RELEASES.md:147]()

---

## Hardware Requirements

### comma Devices
openpilot requires specialized hardware to run vision models and interface with the car's CAN networks.

| Device | Introduced | Key Feature |
| :--- | :--- | :--- |
| **comma 3X** | v0.9.4 | Integrated panda, simplified wiring [RELEASES.md:157]() |
| **comma four** | v0.10.2 | High-performance hardware; reduced standby power (52 mW) [RELEASES.md:26](), [RELEASES.md:41]() |

### Connector and Harness Types
Installation requires a vehicle-specific harness that intercepts the factory ADAS camera or gateway.

*   **Honda Nidec/Bosch**: Different connectors for older Nidec systems vs newer Bosch A/B/C systems [docs/CARS.md:11-18]().
*   **VW J533**: Connects to the vehicle's gateway (J533) rather than the camera [docs/CARS.md:19-24]().
*   **GM**: Standard GM connector for models like Bolt EV/EUV [docs/CARS.md:25-26]().
*   **OBD-C**: Used for power and, in some cases, vehicle communication [docs/CARS.md:11-18]().

Sources: [docs/CARS.md:11-30](), [RELEASES.md:41](), [RELEASES.md:157]()

---

## Release History and Feature Evolution

The release history documents the transition from classical control theory (MPC) to end-to-end (E2E) deep learning models and the introduction of World Models and external GPU support.

### Recent Major Releases

| Version | Date | Major Features |
| :--- | :--- | :--- |
| **0.11.2** | 2026-08-12 | New 880M parameter model; live stream cameras; external GPU support [RELEASES.md:1-8]() |
| **0.11.1** | 2026-05-18 | New driver monitoring model; improved thermal policy for comma four [RELEASES.md:13-17]() |
| **0.11.0** | 2026-03-17 | Driving model trained using learned simulator; 77% standby power reduction [RELEASES.md:21-26]() |
| **0.10.3** | 2025-12-17 | New temporal policy architecture; new driver monitoring model [RELEASES.md:30-36]() |
| **0.10.2** | 2025-11-19 | Initial **comma four** hardware support [RELEASES.md:39-41]() |
| **0.10.1** | 2025-09-08 | World Model with 2x parameters and 4x training data [RELEASES.md:43-50]() |
| **0.10.0** | 2025-08-05 | **World Model** integration (CVPR: "Learning to Drive from a World Model") [RELEASES.md:58-64]() |
| **0.9.8** | 2025-02-28 | Image processing moved to ISP; localizer rewritten to remove GPS dependency [RELEASES.md:84-94]() |
| **0.9.4** | 2023-07-27 | **comma 3X** support; Navigate on openpilot in Experimental mode [RELEASES.md:155-162]() |

Sources: [RELEASES.md:1-165]()

### Feature Milestones

**Diagram: Feature Evolution Logic (Code Entities)**

```mermaid
graph LR
    subgraph "Classical Era"
        LongControl[LongControl] --> E2E_LONG[E2E_LONG]
        LatControlPID[LatControlPID] --> E2E_LAT[E2E_LAT]
    end

    subgraph "E2E Era"
        E2E_LAT --> WM[WM]
        E2E_LONG --> WM
    end

    subgraph "World Model Era"
        WM --> NAV[NAV]
    end

    LC["LongControl<br/>selfdrive/controls/lib/longcontrol.py"] --> LongControl
    LCP["LatControlPID<br/>selfdrive/controls/lib/latcontrol_pid.py"] --> LatControlPID
    E2ELat["E2E Lateral Planning<br/>modeld outputs curvature directly"] --> E2E_LAT
    E2ELong["E2E Longitudinal<br/>Experimental Mode"] --> E2E_LONG
    WorldM["World Model<br/>Learning to Drive from Simulation"] --> WM
    NavOp["Navigate on openpilot<br/>Navigation context in model"] --> NAV
```
Sources: [RELEASES.md:60-64](), [RELEASES.md:119](), [RELEASES.md:139-142](), [RELEASES.md:158-162]()

---

## Technical Implementation of Support

### The `CarInterface` Abstraction
Every supported vehicle must implement the `CarInterface` class. This class translates openpilot's generic `CarControl` messages into manufacturer-specific CAN signals and parses manufacturer CAN data into a unified `CarState`.

**Key Components for Adding Support:**
1.  **Interface**: `selfdrive/car/<brand>/interface.py` defines the `CarInterface` class.
2.  **State**: `selfdrive/car/<brand>/carstate.py` parses CAN messages into `CarState`.
3.  **Controller**: `selfdrive/car/<brand>/carcontroller.py` formats `CarControl` into CAN packets.
4.  **Values**: `selfdrive/car/<brand>/values.py` contains fingerprint data, platform-specific constants, and the `CAR` enum.

### Documentation and Release Management
The `docs/CARS.md` file is autogenerated from the vehicle database templates [docs/CARS.md:1](). This generation is performed by `openpilot/selfdrive/car/docs.py` using `get_all_car_docs()` from `opendbc` [openpilot/selfdrive/car/docs.py:7-12](). For developers, the `RELEASES.md` file serves as the primary source of truth for versioned changes and attribution for community-contributed car ports [RELEASES.md:10-20]().

Sources: [docs/CARS.md:1-10](), [RELEASES.md:1-50](), [openpilot/selfdrive/car/docs.py:7-12](), [openpilot/selfdrive/car/docs.py:42-63]()

---

# Page: Project Configuration and Dependencies

# Project Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lfsconfig](.lfsconfig)
- [.python-version](.python-version)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [docs/DEBUGGING_SAFETY.md](docs/DEBUGGING_SAFETY.md)
- [docs/concepts/logs.md](docs/concepts/logs.md)
- [docs/how-to/car-port.md](docs/how-to/car-port.md)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/tools/jotpluggler/custom_series.cc](openpilot/tools/jotpluggler/custom_series.cc)
- [pyproject.toml](pyproject.toml)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



This page details the project structure, dependency management, build system orchestration, development tool configurations (Ruff, codespell), Git LFS setup, and IDE environments for openpilot. All core configurations are centralized in `pyproject.toml` [pyproject.toml:1-163](), `.python-version` [/.python-version:1](), and `SConstruct` [SConstruct:1-197]().

## Project Metadata

The openpilot repository is structured as a modern Python package utilizing `hatchling` as the build backend [pyproject.toml:92-94](). 

| Property | Value |
|----------|-------|
| **Package Name** | `openpilot` [pyproject.toml:2]() |
| **Python Version** | `>= 3.12.3, < 3.13` [pyproject.toml:3]() |
| **License** | MIT License [pyproject.toml:4]() |
| **Version** | 0.1.0 [pyproject.toml:5]() |
| **Description** | "an open source driver assistance system" [pyproject.toml:6]() |

Python version locking is enforced via `.python-version` [/.python-version:1](), specifying `3.12.13` to match the runtime environment across developer workstations and target hardware.

Sources: [pyproject.toml:1-10](), [pyproject.toml:92-94](), [/.python-version:1]()

## Dependency Management with uv

Dependency resolution and installation are managed using `uv`, ensuring deterministic environments through `uv.lock` [uv.lock:1-3](). The dependencies list is strictly controlled to minimize external python packages outside core Linux and native libraries [pyproject.toml:11-16]().

### Core Runtime Dependencies

Core dependencies include audio handlers, serialization utilities, networking, and vendored native C/C++ packages [pyproject.toml:17-53]().

```mermaid
graph TB
    subgraph "Python Runtime Space"
        sounddevice["sounddevice (micd + soundd)"]
        inputs["inputs (joystickd)"]
        PyJWT["PyJWT[crypto] (athenad)"]
        websocket_client["websocket_client (athenad)"]
        pycapnp["pycapnp==2.1.0"]
        numpy["numpy >=2.0"]
    end

    subgraph "Vendored Native Dependencies"
        libusb["comma-deps-libusb"]
        pandacan["pandacan (submodule)"]
        acados["comma-deps-acados"]
        ffmpeg["comma-deps-ffmpeg"]
        zstd["comma-deps-zstd"]
        zeromq["comma-deps-zeromq"]
    end

    subgraph "Core Daemons and Processes"
        micd["micd"]
        soundd["soundd"]
        athenad["athenad"]
        pandad["pandad"]
        controlsd["controlsd"]
    end

    sounddevice --> micd
    sounddevice --> soundd
    inputs --> joystickd["joystickd"]
    PyJWT --> athenad
    websocket_client --> athenad
    libusb --> pandad
    pandacan --> pandad
    pycapnp --> controlsd
    acados --> controlsd
    numpy --> controlsd
```
Sources: [pyproject.toml:17-53](), [pyproject.toml:76-83]()

### Optional Dependency Groups and Submodules

`pyproject.toml` defines optional dependency groups and editable git submodules used during development and standalone packaging [pyproject.toml:55-90]().

| Group / Section | Purpose | Key Entries |
|-----------------|---------|-------------|
| `[project.optional-dependencies] testing` | CI linting, typing, and test execution | `coverage`, `ty`, `ruff`, `codespell` [pyproject.toml:56-61]() |
| `[project.optional-dependencies] tools` | Simulation and developer tools | `matplotlib`, `comma-deps-imgui`, `comma-deps-libusb` [pyproject.toml:63-73]() |
| `[project.submodules]` | Core source submodules | `msgq`, `opendbc`, `pandacan`, `rednose`, `teleoprtc`, `tinygrad` [pyproject.toml:75-82]() |
| `[dependency-groups] standalone` | Standalone execution profile | `openpilot[submodules]` [pyproject.toml:87-90]() |

Sources: [pyproject.toml:55-90]()

## Build System Configuration (SCons)

Native C/C++ compilation across openpilot is managed by SCons via `SConstruct` [SConstruct:1-197](). SCons enforces strict dependency whitelisting [SConstruct:83-102]() and cross-platform compilation targets [SConstruct:45-56]().

### Platform Detection and Flags

The build system inspects `uname -m` and `/AGNOS` to classify the target architecture into one of four build environments [SConstruct:13-56]():
- `comma_arm64`: Comma hardware running AGNOS [SConstruct:13, 49-50, 178-186]()
- `Darwin`: macOS ARM64 development environments [SConstruct:47-48, 187-192]()
- `x86_64` / `aarch64`: Standard Linux PC hosts [SConstruct:53-54]()

```mermaid
graph TD
    subgraph "Build Orchestration Space"
        SConstruct["SConstruct"]
        COMMA_HARDWARE["COMMA_HARDWARE = os.path.isfile('/AGNOS')"]
        arch["arch = subprocess.check_output(['uname', '-m'])"]
    end

    subgraph "Platform Targets"
        comma_arm64["comma_arm64 (AGNOS Device)"]
        Darwin["Darwin (macOS ARM64)"]
        linux_pc["x86_64 / aarch64 (Linux PC)"]
    end

    subgraph "Compilation Toolchain"
        compiler["Clang / GCC Toolchain"]
        acados_pkg["comma-deps-acados"]
        ffmpeg_pkg["comma-deps-ffmpeg"]
    end

    SConstruct --> COMMA_HARDWARE
    SConstruct --> arch
    arch -->|"/AGNOS present & aarch64"/| comma_arm64
    arch -->|"Darwin"/| Darwin
    arch -->|"Linux"/| linux_pc
    
    comma_arm64 --> compiler
    Darwin --> compiler
    linux_pc --> compiler
    
    compiler --> acados_pkg
    compiler --> ffmpeg_pkg
```
Sources: [SConstruct:13-56](), [SConstruct:120-197]()

## Development Tool Configurations

Code style, linting, spelling, and static analysis are enforced through automated tool configurations embedded in `pyproject.toml` [pyproject.toml:104-149]().

### Ruff Configuration

`ruff` handles linting and code formatting with strict API boundaries [pyproject.toml:112-145]().
- **Line Length**: `160` characters [pyproject.toml:132]().
- **Indentation**: `2` spaces [pyproject.toml:113]().
- **Banned APIs**: Restricts `time.time` in favor of `time.monotonic`, and bans direct raw `pyray` calls like `pyray.draw_text` or `pyray.is_mouse_button_pressed` in favor of openpilot wrapper helpers [pyproject.toml:135-142]().
- **Formatting**: Quote style is set to `preserve` [pyproject.toml:144]().

### Codespell Configuration

`codespell` scans code comments and documentation for typos, skipping auto-generated files, binary assets, translation catalogs (`.po`), and third-party submodules [pyproject.toml:104-110](). Custom domain-specific abbreviations (e.g., `uint`, `deque`, `stdio`, `arange`) are explicitly whitelisted [pyproject.toml:107]().

Sources: [pyproject.toml:104-149]()

## Git LFS Setup

Large binary assets (such as driving models, ONNX weights, and test segments) are managed via Git LFS. The repository configures Hugging Face as the LFS remote storage backend in `.lfsconfig` [.lfsconfig:1-4]():

```ini
[lfs]
	url = https://huggingface.co/commaai/openpilot-lfs.git/info/lfs
	pushurl = https://huggingface.co/commaai/openpilot-lfs.git/info/lfs
	locksverify = false
```
Sources: [.lfsconfig:1-4]()

## IDE and Debugging Configuration (.vscode)

Development environments are standardized using VS Code configuration files located in `.vscode/`.

### Editor Settings (`.vscode/settings.json`)

Enforces consistent editor formatting and excludes virtual environments and build artifacts from workspace searches [/.vscode/settings.json:1-21]().
- Tab size: `2` spaces with space insertion [/.vscode/settings.json:2-3]().
- Automatic trimming of trailing whitespace [/.vscode/settings.json:5]().
- Exclusion paths: `.git`, `.venv`, `__pycache__` [/.vscode/settings.json:6-20]().

### Launch Configurations (`.vscode/launch.json`)

Provides pre-configured debugging tasks for Python daemons (`controlsd.py`, `timed.py`), C++ binaries (`ui`), and Panda safety replay testing [/.vscode/launch.json:1-88]().

```mermaid
graph TD
    subgraph "VS Code Debug Targets"
        PythonProc["Python: openpilot Process"]
        CppProc["C++: openpilot Process"]
        ReplayDrive["Replay drive (debugpy)"]
        AttachLLDB["Attach LLDB to Replay drive"]
    end

    subgraph "Execution Target Space"
        controlsd["openpilot/selfdrive/controls/controlsd.py"]
        ui_bin["openpilot/selfdrive/ui/ui"]
        safety_replay["opendbc/safety/tests/safety_replay/replay_drive.py"]
    end

    PythonProc -->|Launch| controlsd
    CppProc -->|Launch| ui_bin
    ReplayDrive -->|Launch| safety_replay
    AttachLLDB -->|Attach| safety_replay
```
Sources: [/.vscode/settings.json:1-21](), [/.vscode/launch.json:1-88]()

## Setup and Bootstrapping Utilities

The repository provides automated provisioning scripts under `tools/` [tools/setup_dependencies.sh:1-153]().

- **`tools/setup_dependencies.sh`**: Installs essential system packages across various Linux distributions (`apt`, `dnf`, `yum`, `pacman`, `zypper`, `apk`), configures udev rules for Panda and comma hardware devices, installs `uv`, and synchronizes Python dependencies via `uv sync --frozen --all-extras` [tools/setup_dependencies.sh:22-128]().

Sources: [tools/setup_dependencies.sh:1-153]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/log.capnp](openpilot/cereal/log.capnp)
- [openpilot/selfdrive/assets/sounds/dm_critical_max.wav](openpilot/selfdrive/assets/sounds/dm_critical_max.wav)
- [openpilot/selfdrive/car/car_events.py](openpilot/selfdrive/car/car_events.py)
- [openpilot/selfdrive/selfdrived/events.py](openpilot/selfdrive/selfdrived/events.py)
- [openpilot/selfdrive/selfdrived/selfdrived.py](openpilot/selfdrive/selfdrived/selfdrived.py)
- [openpilot/selfdrive/test/process_replay/process_replay.py](openpilot/selfdrive/test/process_replay/process_replay.py)
- [openpilot/selfdrive/ui/soundd.py](openpilot/selfdrive/ui/soundd.py)
- [openpilot/system/loggerd/tests/test_loggerd.py](openpilot/system/loggerd/tests/test_loggerd.py)
- [openpilot/system/manager/manager.py](openpilot/system/manager/manager.py)
- [openpilot/system/manager/process.py](openpilot/system/manager/process.py)
- [openpilot/system/manager/process_config.py](openpilot/system/manager/process_config.py)
- [openpilot/system/tombstoned.py](openpilot/system/tombstoned.py)
- [openpilot/tools/clip/run.py](openpilot/tools/clip/run.py)

</details>



## 1. Purpose and Scope

openpilot is architected around a distributed process model where independent daemons communicate via a high-performance message bus [openpilot/system/manager/manager.py:24-188](). This design provides fault isolation, real-time determinism, and replay capabilities [openpilot/selfdrive/test/process_replay/process_replay.py:51-116](). This page provides an architectural overview of the core openpilot system, explaining how the major subsystems coordinate from perception through planning to control. 

For deep technical details, see the child pages:
- [Process Orchestration and System Management](#2.1)
- [Self-Drive State Machine and Control System](#2.2)
- [Vehicle Interface System](#2.3)
- [Vision and ML Pipeline](#2.4)
- [Messaging and Data Systems](#2.5)
- [Logging System](#2.6)
- [Planning and Localization](#2.7)

Sources: [openpilot/system/manager/manager.py:24-188](), [openpilot/selfdrive/test/process_replay/process_replay.py:51-116]()

---

## 2. Process Orchestration and System Management

The openpilot runtime environment consists of independent processes managed and monitored by `openpilot/system/manager/manager.py` [openpilot/system/manager/manager.py:100-174](). The system process registry is defined in `openpilot/system/manager/process_config.py` via `managed_processes`, which maps daemon names to execution wrappers (`PythonProcess`, `NativeProcess`, or `DaemonProcess`) [openpilot/system/manager/process_config.py:8-123](). 

```mermaid
graph TB
    manager["openpilot/system/manager/manager.py<br/>manager_thread"] --> config["openpilot/system/manager/process_config.py<br/>managed_processes"]
    config --> selfdrived["openpilot/selfdrive/selfdrived/selfdrived.py<br/>SelfdriveD"]
    config --> controlsd["openpilot/selfdrive/controls/controlsd.py<br/>ControlsD"]
    config --> card["openpilot/selfdrive/car/card.py<br/>CarD"]
    config --> modeld["openpilot/selfdrive/modeld/modeld.py<br/>ModelD"]
    config --> loggerd["openpilot/system/loggerd/loggerd<br/>LoggerD"]

    subgraph "Process Orchestration"
        manager
        config
    end
```

For details on process lifecycle management, launch scripts (`launch_env.sh`, `launch_chffrplus.sh`), and fault recovery through process restarts, see [Process Orchestration and System Management](#2.1).

Sources: [openpilot/system/manager/manager.py:100-174](), [openpilot/system/manager/process_config.py:8-123]()

---

## 3. Self-Drive State Machine and Control System

Vehicle engagement, state transitions, and high-frequency actuation are managed by `selfdrived.py` and `controlsd.py`. `selfdrived` runs the core state machine (`StateMachine`) and processes `OnroadEvent` items to generate user alerts via `AlertManager` and `soundd.py` [openpilot/selfdrive/selfdrived/selfdrived.py:114-134](), [openpilot/selfdrive/selfdrived/events.py:52-94](), [openpilot/selfdrive/ui/soundd.py:65-151](). Concurrently, `controlsd` executes a 100Hz control loop (`DT_CTRL = 0.01`) utilizing `LongControl` and `LatControl` (PID, torque, or angle controllers) to calculate vehicle commands [openpilot/selfdrive/selfdrived/selfdrived.py:98]().

```mermaid
sequenceDiagram
    participant sm as "SubMaster"
    participant selfdrived as "openpilot/selfdrive/selfdrived/selfdrived.py<br/>SelfdriveD"
    participant controlsd as "openpilot/selfdrive/controls/controlsd.py<br/>ControlsD"
    participant card as "openpilot/selfdrive/car/card.py<br/>CarD"

    sm->>selfdrived: "carState / modelV2"
    selfdrived->>selfdrived: "update_events() / StateMachine"
    selfdrived->>controlsd: "controlsState / longitudinalPlan"
    controlsd->>card: "carControl / sendcan"
```

For detailed coverage of state transitions, alert priorities, and lateral/longitudinal controllers, see [Self-Drive State Machine and Control System](#2.2).

Sources: [openpilot/selfdrive/selfdrived/selfdrived.py:49-146](), [openpilot/selfdrive/selfdrived/events.py:52-109](), [openpilot/selfdrive/ui/soundd.py:65-177]()

---

## 4. Vehicle Interface System

The vehicle interface layer is anchored by `card.py`, which abstracts underlying vehicle architectures through `CarInterface` and `RadarInterface` [openpilot/system/manager/process_config.py:98](). It parses raw CAN messages from the `panda` interface, updates the `CarState` data structure, handles safety model limits, and manages cruise control states (`v_cruise`) [openpilot/selfdrive/car/car_events.py:16-164]().

```mermaid
graph LR
    panda["pandad / Panda<br/>CAN bus"] -->|can messages| card["openpilot/selfdrive/car/card.py<br/>CarInterface"]
    card -->|carState| selfdrived["openpilot/selfdrive/selfdrived/selfdrived.py"]
    card -->|carState| controlsd["openpilot/selfdrive/controls/controlsd.py"]
```

For complete documentation on CAN message decoding, `CarState` updates, and brand-specific interfaces, see [Vehicle Interface System](#2.3).

Sources: [openpilot/system/manager/process_config.py:70-123](), [openpilot/selfdrive/car/car_events.py:16-190]()

---

## 5. Vision and ML Pipeline

Perception is driven by `modeld` (road driving vision model) and `dmonitoringmodeld` (driver monitoring model) [openpilot/system/manager/process_config.py:85-86](). These daemons consume raw camera frames distributed via `VisionIPC` from `camerad`, execute neural network inference using tinygrad or platform-specific runtimes (including the Chestnut eGPU big-model path), and publish structured perceptions (`modelV2`, `driverStateV2`) to inform planning and control [openpilot/selfdrive/selfdrived/selfdrived.py:91-96](), [openpilot/system/loggerd/tests/test_loggerd.py:110-144]().

```mermaid
graph LR
    camerad["openpilot/system/camerad/camerad<br/>Camera Driver"] -->|VisionIPC| modeld["openpilot/selfdrive/modeld/modeld.py<br/>ModelD"]
    modeld -->|modelV2| plannerd["openpilot/selfdrive/controls/plannerd.py<br/>PlannerD"]
```

For full details on model runtimes, inference pipelines, and driver monitoring policies, see [Vision and ML Pipeline](#2.4).

Sources: [openpilot/system/manager/process_config.py:70-123](), [openpilot/selfdrive/selfdrived/selfdrived.py:80-98](), [openpilot/system/loggerd/tests/test_loggerd.py:110-144]()

---

## 6. Messaging and Data Systems

All inter-process communication relies on `cereal`, which defines message schemas using **Cap'n Proto** (`openpilot/cereal/log.capnp`) and implements zero-copy shared memory transport via `msgq` [openpilot/cereal/log.capnp:1-18](). Processes interact with this messaging layer using `PubMaster` and `SubMaster`, governed by the centralized service registry in `services.py` [openpilot/selfdrive/selfdrived/selfdrived.py:75-98](). Persistent configuration and state are maintained via the key-value store `Params`.

```mermaid
graph TB
    pub["PubMaster"] -->|Cap'n Proto / msgq| shm["Shared Memory IPC"]
    shm --> sub["SubMaster"]
    sub --> services["openpilot/cereal/services.py<br/>SERVICE_LIST"]

    subgraph "Messaging Infrastructure"
        pub
        shm
        sub
        services
    end
```

For an in-depth breakdown of `cereal` serialization, `msgq` rings, and `Params` implementation, see [Messaging and Data Systems](#2.5).

Sources: [openpilot/cereal/log.capnp:1-143](), [openpilot/selfdrive/selfdrived/selfdrived.py:75-98]()

---

## 7. Logging System

The logging infrastructure captures telemetry, camera streams, and process outputs without introducing I/O blocking into real-time control loops. `loggerd` and `encoderd` record messages to rotating log segments, while `logmessaged` and `SwagLogger` provide unified logging [openpilot/system/manager/process_config.py:73-76](). Crash diagnostics are captured and processed by `tombstoned` [openpilot/system/tombstoned.py:1-168]().

```mermaid
graph LR
    procs["Runtime Daemons<br/>PubMaster"] --> loggerd["openpilot/system/loggerd/loggerd<br/>LoggerD"]
    loggerd --> files["Rotating Log Segments<br/>/data/media/"]
    tombstoned["openpilot/system/tombstoned.py<br/>Tombstoned"] --> crashes["Crash Capture<br/>/data/tombstones/"]
```

For details on file rotation, IPC logging via unix domain sockets, and tombstone reporting, see [Logging System](#2.6).

Sources: [openpilot/system/manager/process_config.py:70-123](), [openpilot/system/tombstoned.py:1-168]()

---

## 8. Planning and Localization

Longitudinal and lateral trajectory planning is handled by `plannerd` using Model Predictive Control (MPC) solvers [openpilot/system/manager/process_config.py:107](). Localization and sensor fusion are performed by the `locationd` stack (combining GPS, IMU data from `sensord`, calibration from `calibrationd`, and parameter estimation from `paramsd`, `torqued`, and `lagd`), alongside `radard` for object tracking [openpilot/system/manager/process_config.py:88-110]().

```mermaid
graph LR
    sensord["openpilot/system/sensord/sensord.py<br/>Sensors"] --> locationd["openpilot/selfdrive/locationd/locationd.py<br/>LocationD"]
    modeld["openpilot/selfdrive/modeld/modeld.py"] --> plannerd["openpilot/selfdrive/controls/plannerd.py<br/>PlannerD"]
    locationd --> plannerd
    plannerd --> controlsd["openpilot/selfdrive/controls/controlsd.py<br/>ControlsD"]
```

For detailed documentation on MPC solvers, sensor fusion filters, and calibration routines, see [Planning and Localization](#2.7).

Sources: [openpilot/system/manager/process_config.py:70-123]()

---

# Page: Process Orchestration and System Management

# Process Orchestration and System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch_chffrplus.sh](launch_chffrplus.sh)
- [launch_env.sh](launch_env.sh)
- [launch_openpilot.sh](launch_openpilot.sh)
- [openpilot/common/hardware/comma/__init__.py](openpilot/common/hardware/comma/__init__.py)
- [openpilot/common/hardware/comma/agnos.json](openpilot/common/hardware/comma/agnos.json)
- [openpilot/common/hardware/comma/agnos.py](openpilot/common/hardware/comma/agnos.py)
- [openpilot/common/hardware/comma/all-partitions.json](openpilot/common/hardware/comma/all-partitions.json)
- [openpilot/common/hardware/comma/amplifier.py](openpilot/common/hardware/comma/amplifier.py)
- [openpilot/selfdrive/test/chestnut.sh](openpilot/selfdrive/test/chestnut.sh)
- [openpilot/selfdrive/test/process_replay/process_replay.py](openpilot/selfdrive/test/process_replay/process_replay.py)
- [openpilot/selfdrive/test/setup_device_ci.sh](openpilot/selfdrive/test/setup_device_ci.sh)
- [openpilot/system/hardware/comma/agnos.json](openpilot/system/hardware/comma/agnos.json)
- [openpilot/system/hardware/tici/agnos.json](openpilot/system/hardware/tici/agnos.json)
- [openpilot/system/loggerd/tests/test_loggerd.py](openpilot/system/loggerd/tests/test_loggerd.py)
- [openpilot/system/manager/manager.py](openpilot/system/manager/manager.py)
- [openpilot/system/manager/process.py](openpilot/system/manager/process.py)
- [openpilot/system/manager/process_config.py](openpilot/system/manager/process_config.py)
- [openpilot/system/tombstoned.py](openpilot/system/tombstoned.py)
- [openpilot/tools/clip/run.py](openpilot/tools/clip/run.py)
- [openpilot/tools/jotpluggler/layout.cc](openpilot/tools/jotpluggler/layout.cc)
- [openpilot/tools/jotpluggler/sketch_layout.cc](openpilot/tools/jotpluggler/sketch_layout.cc)
- [system/hardware/tici/agnos.json](system/hardware/tici/agnos.json)

</details>



## Purpose and Scope

This page documents the process orchestration and system management layer in openpilot, which serves as the foundational runtime for the entire stack. Key components include:

- The `manager.py` entry point that spawns and monitors all openpilot daemons [openpilot/system/manager/manager.py:176-188]().
- Process lifecycle management including environment initialization, starting, monitoring, and cleanup [openpilot/system/manager/manager.py:24-97]().
- The `process_config.py` registry defining execution requirements for every process [openpilot/system/manager/process_config.py:70-121]().
- Launch scripts (`launch_env.sh`, `launch_chffrplus.sh`) that set up the environment, perform AGNOS checks, and execute manager [launch_env.sh:1-22](), [launch_chffrplus.sh:1-102]().
- System-level reliability mechanisms, such as process restart logic and the power watchdog [openpilot/system/manager/manager.py:156-162]().
- Interaction with hardware through the `HARDWARE` abstraction for reboots and uninstalls [openpilot/system/manager/manager.py:166-174]().

---

## Architecture Overview

The system manager acts as the "init" system for openpilot, ensuring that all necessary daemons are running based on the device state (onroad vs offroad) and hardware platform.

### System Manager Data Flow

Title: Manager Process Orchestration Architecture
```mermaid
graph TB
    subgraph "System_Manager_-_manager.py"
        MANAGER["manager.py<br/>manager_thread()"]
        PROC_CONFIG["process_config.py<br/>managed_processes registry"]
        MANAGER_STATE["managerState<br/>log.ManagerState"]
    end
    
    subgraph "State_Inputs"
        DEVICE_STATE["deviceState<br/>started / awake"]
        CAR_PARAMS["carParams<br/>Vehicle-specific config"]
        PANDA_STATES["pandaStates<br/>Ignition status"]
    end

    subgraph "Managed_Processes"
        CONTROLSD["controlsd<br/>Control Loop"]
        CARD["card<br/>Vehicle Interface"]
        SELFDRIVED["selfdrived<br/>State Machine"]
        PLANNERD["plannerd<br/>Path Planning"]
        MODELD["modeld<br/>Driving Model"]
        LOGGERD["loggerd<br/>Data Recording"]
    end
    
    DEVICE_STATE -.->|"sm.update()"| MANAGER
    CAR_PARAMS -.->|"sm.update()"| MANAGER
    PANDA_STATES -.->|"sm.update()"| MANAGER
    
    PROC_CONFIG -.->|"defines"| MANAGER
    MANAGER -->|"ensure_running()"| CONTROLSD
    MANAGER -->|"ensure_running()"| CARD
    MANAGER -->|"ensure_running()"| SELFDRIVED
    MANAGER -->|"ensure_running()"| PLANNERD
    MANAGER -->|"ensure_running()"| MODELD
    MANAGER -->|"ensure_running()"| LOGGERD
    
    MANAGER -->|"pm.send()"| MANAGER_STATE
    
    MANAGER -->|"watchdog"| WATCHDOG["/var/tmp/power_watchdog"]
```

The manager is responsible for:
- Initializing the environment, including clearing temporary parameters [openpilot/system/manager/manager.py:30-36]().
- Registering the device and setting the `DongleId` [openpilot/system/manager/manager.py:65-74]().
- Starting processes in the correct order via `ensure_running()` [openpilot/system/manager/manager.py:118-144]().
- Monitoring process health and publishing `managerState` [openpilot/system/manager/manager.py:151-154]().
- Kicking the AGNOS power monitoring watchdog to prevent hardware resets [openpilot/system/manager/manager.py:156-162]().

**Sources:** [openpilot/system/manager/manager.py:24-175](), [openpilot/system/manager/process.py:223-238]()

---

## Launch Scripts and Environment Setup

Before `manager.py` executes, shell scripts configure the execution environment, verify hardware states, and handle software updates.

### Environment Variables (`launch_env.sh`)
`launch_env.sh` sets thread pool limits for numerical libraries (`OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, etc.) to prevent thread contention across concurrent Python and C++ daemons [launch_env.sh:1-8](). It also exports `QCOM_PRIORITY=12` to give the UI priority over model workloads and sets `STAGING_ROOT="/data/safe_staging"` [launch_env.sh:16, 22]().

### Launch Orchestration (`launch_chffrplus.sh`)
`launch_chffrplus.sh` coordinates the hardware boot sequence on comma devices:
1. **AGNOS Initialization (`agnos_init`)**: Clears stale configuration locks, sets success flags for the active boot slot via `abctl --set_success`, fixes permissions on GPU and DSP device nodes (`/dev/adsprpc-smd`, `/dev/ion`, `/dev/kgsl-3d0`), and checks if an AGNOS system update is required against `agnos.json` [launch_chffrplus.sh:7-31]().
2. **Overlay Updates**: Checks for valid staging overlay updates in `/data/safe_staging/finalized/.overlay_consistent` and swaps directory trees atomically if present [launch_chffrplus.sh:37-69]().
3. **Python Path and Submodules**: Creates the `/data/pythonpath` symlink, exports `PYTHONPATH`, and links repository submodules (`msgq`, `opendbc`, `rednose`, `teleoprtc`, `tinygrad`) [launch_chffrplus.sh:71-82]().
4. **Daemon Launch**: Navigates to `openpilot/system/manager`, builds if necessary via `build.py`, and executes `./manager.py` [launch_chffrplus.sh:91-96]().

**Sources:** [launch_env.sh:1-22](), [launch_chffrplus.sh:1-102]()

---

## Process Configuration System

### The `managed_processes` Registry

The `managed_processes` dictionary is the central registry for all processes. Each entry is an instance of a process class (e.g., `PythonProcess`, `NativeProcess`, or `DaemonProcess`) that manages the lifecycle of a specific daemon [openpilot/system/manager/process_config.py:123]().

Title: managed_processes Registry Interaction
```mermaid
graph LR
    subgraph "Code_Entity:_system/manager/process_config.py"
        MANAGED["managed_processes<br/>dict[str, ManagerProcess]"]
    end
    
    subgraph "ManagerProcess_Methods"
        START["start()<br/>Spawn subprocess"]
        STOP["stop()<br/>Terminate/Kill"]
        GET_STATE["get_process_state_msg()"]
        SIGNAL["signal(sig)"]
    end
    
    subgraph "Consumers"
        MANAGER_PY["manager.py<br/>manager_thread()"]
        UPDATED_PY["updated.py<br/>Update Management"]
        PROCESS_PY["process.py<br/>Lifecycle Logic"]
    end
    
    MANAGED --> START
    MANAGED --> STOP
    MANAGED --> GET_STATE
    
    MANAGER_PY -->|"calls ensure_running"| MANAGED
    PROCESS_PY -->|"defines ABC"| MANAGED
```

**Sources:** [openpilot/system/manager/process_config.py:70-123](), [openpilot/system/manager/process.py:61-130](), [openpilot/system/manager/manager.py:90-95]()

### Process Runtime Conditions

Processes are spawned based on functional conditions defined in `process_config.py`. These conditions evaluate system state (started/offroad) and vehicle parameters.

| Process Type | Condition Function | Description |
|--------------|-------------------|-------------|
| `loggerd`    | `logging`         | Runs when started, unless logging is explicitly disabled [openpilot/system/manager/process_config.py:21-23, 73](). |
| `camerad`    | `or_(driverview, livestream)` | Runs during active driving, DriverView, or streaming [openpilot/system/manager/process_config.py:78](). |
| `controlsd`  | `and_(not_joystick, iscar)` | Runs when not in joystick mode and vehicle is recognized [openpilot/system/manager/process_config.py:95](). |
| `ubloxd`     | `ublox`           | Runs when Ublox GPS hardware is available [openpilot/system/manager/process_config.py:105](). |
| `ui`         | `always_run`      | Persistent process that runs in all states [openpilot/system/manager/process_config.py:89](). |
| `updated`    | `only_offroad`    | Manages updates only when the vehicle is offroad [openpilot/system/manager/process_config.py:114](). |

**Sources:** [openpilot/system/manager/process_config.py:12-121]()

---

## Manager Implementation

### Initialization Sequence

Before entering the main loop, `manager_init()` prepares the system state:
1. **Parameter Cleanup**: Clears parameters flagged with `ParamKeyFlag` variants like `CLEAR_ON_MANAGER_START` [openpilot/system/manager/manager.py:30-36]().
2. **Default Values**: Populates unset parameters with their default values from the key definitions [openpilot/system/manager/manager.py:40-44]().
3. **IPC Setup**: Creates the shared memory directory for `msgq` [openpilot/system/manager/manager.py:46-50]().
4. **Device Registration**: Calls `register()` to obtain a `DongleId` and sets it in the environment for `swaglog` [openpilot/system/manager/manager.py:65-74]().

**Sources:** [openpilot/system/manager/manager.py:24-87](), [openpilot/common/params_keys.h:8-128]()

### The Manager Loop

The `manager_thread()` runs a continuous loop that synchronizes process states with the vehicle's status.

Title: Manager Main Loop Sequence
```mermaid
sequenceDiagram
    participant SM as SubMaster (deviceState)
    participant MGR as manager.py
    participant PM as PubMaster (managerState)
    participant PROC as ManagerProcess

    loop Every cycle
        SM->>MGR: update(deviceState, carParams, pandaStates)
        Note over MGR: Check for state transitions
        alt Started Transition
            MGR->>MGR: clear_all(CLEAR_ON_ONROAD_TRANSITION)
        else Offroad Transition
            MGR->>MGR: clear_all(CLEAR_ON_OFFROAD_TRANSITION)
        end
        
        MGR->>PROC: ensure_running(procs, started, params, CP)
        Note over PROC: Start/Stop procs based on should_run()
        
        MGR->>PM: send(managerState)
        MGR->>MGR: atomic_write power_watchdog
    end
```

**Sources:** [openpilot/system/manager/manager.py:100-174](), [openpilot/system/manager/process.py:223-238]()

### Process Monitoring and Recovery

The manager monitors the health of each process's underlying subprocess. If a process that "should be running" is found dead, `ensure_running()` will attempt to restart it.

- **managerState**: A log message published every cycle containing a list of all processes, their running status, and exit codes [openpilot/system/manager/manager.py:151-154]().
- **Watchdog**: The manager writes the current monotonic time to `/var/tmp/power_watchdog`. The AGNOS system service checks this file; if it stops updating, the hardware may be rebooted [openpilot/system/manager/manager.py:156-162]().
- **Process Launcher**: Python processes are started via a `launcher` that sets the process title and initializes messaging contexts [openpilot/system/manager/process.py:20-35]().
- **Native Launcher**: C++ processes are started via `os.execvp` after setting the `MANAGER_DAEMON` environment variable [openpilot/system/manager/process.py:45-50]().

**Sources:** [openpilot/system/manager/process.py:20-52](), [openpilot/system/manager/manager.py:146-162]()

---

## Cleanup and Shutdown

When the manager exits (either due to a `SIGTERM` or a user request like `DoReboot`), it executes `manager_cleanup()`:
1. **Graceful Stop**: Sends signals (SIGINT or SIGKILL) to stop all managed processes [openpilot/system/manager/manager.py:89-91]().
2. **Forced Kill**: Ensures all processes are terminated by blocking until they exit [openpilot/system/manager/manager.py:93-95]().
3. **Hardware Action**: Depending on parameters like `DoUninstall`, `DoReboot`, or `DoShutdown`, the manager calls the corresponding `HARDWARE` methods [openpilot/system/manager/manager.py:166-174]().

**Sources:** [openpilot/system/manager/manager.py:88-97](), [openpilot/system/manager/process.py:74-104](), [openpilot/common/hardware/comma/hardware.py:91-97]()

---

# Page: Self-Drive State Machine and Control System

# Self-Drive State Machine and Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/log.capnp](openpilot/cereal/log.capnp)
- [openpilot/selfdrive/assets/sounds/dm_critical_max.wav](openpilot/selfdrive/assets/sounds/dm_critical_max.wav)
- [openpilot/selfdrive/car/car_events.py](openpilot/selfdrive/car/car_events.py)
- [openpilot/selfdrive/controls/lib/desire_helper.py](openpilot/selfdrive/controls/lib/desire_helper.py)
- [openpilot/selfdrive/controls/lib/longcontrol.py](openpilot/selfdrive/controls/lib/longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_longcontrol.py](openpilot/selfdrive/controls/tests/test_longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py](openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py)
- [openpilot/selfdrive/locationd/test/test_torqued.py](openpilot/selfdrive/locationd/test/test_torqued.py)
- [openpilot/selfdrive/selfdrived/events.py](openpilot/selfdrive/selfdrived/events.py)
- [openpilot/selfdrive/selfdrived/selfdrived.py](openpilot/selfdrive/selfdrived/selfdrived.py)
- [openpilot/selfdrive/ui/soundd.py](openpilot/selfdrive/ui/soundd.py)
- [openpilot/selfdrive/ui/tests/test_raylib_ui.py](openpilot/selfdrive/ui/tests/test_raylib_ui.py)
- [openpilot/selfdrive/ui/tests/test_translations.py](openpilot/selfdrive/ui/tests/test_translations.py)
- [openpilot/tools/jotpluggler/test_jotpluggler.py](openpilot/tools/jotpluggler/test_jotpluggler.py)
- [openpilot/tools/joystick/joystickd.py](openpilot/tools/joystick/joystickd.py)
- [openpilot/tools/longitudinal_maneuvers/maneuversd.py](openpilot/tools/longitudinal_maneuvers/maneuversd.py)

</details>



The control system forms the heart of openpilot's autonomous driving functionality, consisting of daemons that work together to process sensor inputs and generate vehicle control commands. This system implements the main control loop that translates high-level driving decisions into actual vehicle actuator commands while maintaining safety constraints.

## Architecture Overview

The control system is built around three main processes that operate at 100Hz:

- **controlsd**: The primary control loop that implements lateral and longitudinal control algorithms. [openpilot/selfdrive/controls/controlsd.py:32-64]()
- **selfdrived**: Manages the high-level state machine, engagement logic, and event/alert management. [openpilot/selfdrive/selfdrived/selfdrived.py:48-128]()
- **card**: The vehicle interface daemon that handles CAN communication and vehicle state management. [openpilot/selfdrive/car/card.py:1-50]()

Title: Control System Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Perception & Planning"
        A["modelV2<br/>(log.capnp)"]
        C["livePose<br/>(PoseCalibrator)"]
        D["vehicleParameters<br/>(log.capnp)"]
        L["longitudinalPlan<br/>(log.capnp)"]
    end
    
    subgraph "Control System Core"
        S["selfdrived.py<br/>(SelfdriveD)"]
        E["controlsd.py<br/>(Controls)"]
        F["card.py<br/>(CarInterface)"]
    end
    
    subgraph "Vehicle I/O"
        G["sendcan<br/>(CAN Commands)"]
        B["can<br/>(Raw CAN Input)"]
    end
    
    A --> S
    C --> E
    D --> E
    L --> E
    
    B --> F
    F --> S
    S --> E
    E --> F
    F --> G
```
Sources: [openpilot/selfdrive/controls/controlsd.py:41-43](), [openpilot/selfdrive/selfdrived/selfdrived.py:86-93](), [openpilot/selfdrive/selfdrived/selfdrived.py:65-66]()

## Main Control Loop (controlsd)

The `controlsd.py` process implements the core control algorithms through the `Controls` class. It subscribes to `selfdriveState` to determine if the system is active and `modelV2` or `lateralManeuverPlan` for the desired path. [openpilot/selfdrive/controls/controlsd.py:41-43]()

### Controls Class Structure
The `Controls` class coordinates specialized controllers and maintains vehicle dynamics models:
*   **VehicleModel (`VM`)**: Calculates vehicle curvature and dynamics based on steering ratio and stiffness factors. [openpilot/selfdrive/controls/controlsd.py:54](), [openpilot/selfdrive/controls/controlsd.py:76-80]()
*   **LongControl (`LoC`)**: Manages acceleration PID loops and longitudinal states. [openpilot/selfdrive/controls/controlsd.py:53](), [openpilot/selfdrive/controls/lib/longcontrol.py:38-45]()
*   **LatControl (`LaC`)**: Manages steering torque, angle, or curvature. [openpilot/selfdrive/controls/controlsd.py:55]()

### Longitudinal Control (LongControl)
`LongControl` manages the state transition between `off`, `pid`, and `stopping`. [openpilot/selfdrive/controls/lib/longcontrol.py:13-36]()
*   **PID Loop**: Uses a `PIDController` to minimize the error between `a_target` and `aEgo`. [openpilot/selfdrive/controls/lib/longcontrol.py:42-43](), [openpilot/selfdrive/controls/lib/longcontrol.py:68-71]()
*   **Stopping Logic**: When in `stopping` state, it applies a controlled deceleration rate until reaching `stopAccel`. [openpilot/selfdrive/controls/lib/longcontrol.py:60-66]()

### Lateral Control (LatControl)
`controlsd` dynamically instantiates a lateral controller based on the vehicle's `CarParams`:

| Mode | Class | Logic | Source |
| :--- | :--- | :--- | :--- |
| **Angle** | `LatControlAngle` | Controls steering angle directly. | [openpilot/selfdrive/controls/controlsd.py:56-57]() |
| **Curvature** | `LatControlCurvature` | Controls vehicle curvature directly. | [openpilot/selfdrive/controls/controlsd.py:58-59]() |
| **PID** | `LatControlPID` | Traditional proportional-integral-derivative on error. | [openpilot/selfdrive/controls/controlsd.py:60-61]() |
| **Torque** | `LatControlTorque` | Uses lateral acceleration factors and friction compensation. | [openpilot/selfdrive/controls/controlsd.py:62-63]() |

Sources: [openpilot/selfdrive/controls/controlsd.py:53-64](), [openpilot/selfdrive/controls/lib/longcontrol.py:38-74]()

## State Machine and Alert Management (selfdrived)

`selfdrived.py` handles the logic for engagement and generates `onroadEvents`. It utilizes a `StateMachine` to track the system's operational status. [openpilot/selfdrive/selfdrived/selfdrived.py:133]()

### State Machine Transitions
The `StateMachine` manages transitions between states defined in `log.SelfdriveState.OpenpilotState`:
*   **disabled**: System is off; monitoring only. [openpilot/selfdrive/selfdrived/selfdrived.py:36]()
*   **enabled**: System is engaged and actively controlling the vehicle. [openpilot/selfdrive/selfdrived/selfdrived.py:118]()
*   **softDisabling**: A fault occurred; providing a hand-over period with audible/visual alerts. [openpilot/selfdrive/selfdrived/events.py:43]()

### Event and Alert System
Events are categorized by their impact using the `ET` (Event Type) class. [openpilot/selfdrive/selfdrived/events.py:35-45]()
*   **IMMEDIATE_DISABLE**: Critical faults (e.g., sensor loss) requiring instant disengagement. [openpilot/selfdrive/selfdrived/events.py:44](), [openpilot/selfdrive/selfdrived/events.py:176-182]()
*   **SOFT_DISABLE**: Non-critical faults giving the driver time to take over. [openpilot/selfdrive/selfdrived/events.py:43](), [openpilot/selfdrive/selfdrived/events.py:161-167]()
*   **OVERRIDE_LATERAL/LONGITUDINAL**: Driver manual input while enabled. [openpilot/selfdrive/selfdrived/events.py:38-39]()

The `AlertManager` handles the visual and audible prioritization of these events. [openpilot/selfdrive/selfdrived/alertmanager.py:24]() Alerts are defined with specific text, priorities, and sounds. [openpilot/selfdrive/selfdrived/events.py:111-136]()

Title: State Machine and Alert Logic Entities
```mermaid
graph LR
    subgraph "selfdrived Process"
        SM["StateMachine<br/>(state.py)"]
        EV["Events<br/>(events.py)"]
        AM["AlertManager<br/>(alertmanager.py)"]
    end
    
    subgraph "Alert Types"
        SD["SoftDisableAlert"]
        ID["ImmediateDisableAlert"]
        NA["NoEntryAlert"]
    end
    
    SM --> EV
    EV --> AM
    AM --> SD
    AM --> ID
    AM --> NA
```
Sources: [openpilot/selfdrive/selfdrived/selfdrived.py:114-115](), [openpilot/selfdrive/selfdrived/selfdrived.py:133](), [openpilot/selfdrive/selfdrived/events.py:149-182]()

## Lane Change Logic

Lane changes are managed by the `DesireHelper` class, which monitors blinkers and driver torque to transition through lane change states. [openpilot/selfdrive/controls/lib/desire_helper.py:12-19]()

1.  **preLaneChange**: Triggered when a blinker is active and speed is above `LANE_CHANGE_SPEED_MIN` (20 MPH). [openpilot/selfdrive/controls/lib/desire_helper.py:8](), [openpilot/selfdrive/controls/lib/desire_helper.py:34-35]()
2.  **laneChangeStarting**: Triggered when the driver applies torque in the direction of the blinker and no blindspot is detected. [openpilot/selfdrive/controls/lib/desire_helper.py:55-56]()
3.  **Desire Output**: The system outputs `laneChangeLeft` or `laneChangeRight` to the planner while in the starting state. [openpilot/selfdrive/controls/lib/desire_helper.py:74-78]()

Sources: [openpilot/selfdrive/controls/lib/desire_helper.py:24-78]()

## Driver Monitoring Interaction

The control system interacts closely with `driverMonitoringState`. If the driver is distracted, the system can trigger alerts or lockout engagement. [openpilot/selfdrive/selfdrived/selfdrived.py:91-94]()

*   **Alert Levels**: Levels defined in `AlertLevel` (none, low, mid, high) trigger different audible alerts via `soundd`. [openpilot/selfdrive/monitoring/policy.py:14](), [openpilot/selfdrive/ui/soundd.py:42-49]()
*   **Lockout**: Excessive distraction triggers `lockout_active`, which persists via `DriverTooDistracted` parameter. [openpilot/selfdrive/monitoring/policy.py:155-158]()
*   **Policy Switching**: The system switches between `vision` and `wheeltouch` policies if the driver model is uncertain. [openpilot/selfdrive/monitoring/policy.py:160-162]()

Sources: [openpilot/selfdrive/monitoring/policy.py:130-171](), [openpilot/selfdrive/ui/soundd.py:36-50](), [openpilot/selfdrive/selfdrived/selfdrived.py:131-132]()

---

# Page: Vehicle Interface System

# Vehicle Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/log.capnp](openpilot/cereal/log.capnp)
- [openpilot/cereal/messaging/__init__.py](openpilot/cereal/messaging/__init__.py)
- [openpilot/selfdrive/assets/sounds/dm_critical_max.wav](openpilot/selfdrive/assets/sounds/dm_critical_max.wav)
- [openpilot/selfdrive/car/car_events.py](openpilot/selfdrive/car/car_events.py)
- [openpilot/selfdrive/selfdrived/events.py](openpilot/selfdrive/selfdrived/events.py)
- [openpilot/selfdrive/selfdrived/selfdrived.py](openpilot/selfdrive/selfdrived/selfdrived.py)
- [openpilot/selfdrive/test/mem_usage.py](openpilot/selfdrive/test/mem_usage.py)
- [openpilot/selfdrive/ui/soundd.py](openpilot/selfdrive/ui/soundd.py)
- [tools/car_porting/README.md](tools/car_porting/README.md)
- [tools/car_porting/auto_fingerprint.py](tools/car_porting/auto_fingerprint.py)
- [tools/car_porting/examples/find_segments_with_message.ipynb](tools/car_porting/examples/find_segments_with_message.ipynb)
- [tools/car_porting/examples/ford_vin_fingerprint.ipynb](tools/car_porting/examples/ford_vin_fingerprint.ipynb)
- [tools/car_porting/examples/hkg_canfd_gear_message.ipynb](tools/car_porting/examples/hkg_canfd_gear_message.ipynb)
- [tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb](tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb)
- [tools/car_porting/test_car_model.py](tools/car_porting/test_car_model.py)

</details>



## Purpose and Scope

The Vehicle Interface System acts as the critical abstraction layer between openpilot's high-level control daemons and the physical vehicle bus infrastructure. Implemented primarily via the `card` daemon (`selfdrive/car/card.py`), this subsystem manages vehicle fingerprinting, processes raw CAN traffic into standardized `car.CarState` structures, abstracts radar sensors through `RadarInterface`, dispatches control outputs via `CarInterface`, manages vehicle events (`openpilot/selfdrive/selfdrived/events.py:20-46]`, `openpilot/cereal/log.capnp:35-142]`), and maintains cruise speed targets (`v_cruise`).

Sources: [openpilot/cereal/log.capnp:35-142](), [openpilot/selfdrive/selfdrived/events.py:20-46]()

---

## System Architecture and Data Flow

The `card` process acts as the central hub for vehicle IO, driven by incoming CAN messages from the Panda hardware interface. It coordinates between `CarInterface`, `RadarInterface`, and message publishing queues (`messaging.PubMaster`).

```mermaid
graph TD
    subgraph "Hardware_Layer"
        Panda["Panda"] -->|Raw_CAN| CSOCK["messaging.sub_sock('can')"]
    end

    subgraph "Vehicle_Interface_Layer"
        CSOCK -->|drain_sock_raw| CARD["selfdrive/car/card.py:Car"]
        CARD -->|can_list| CI["CarInterfaceBase"]
        CARD -->|can_list| RI["RadarInterfaceBase"]
        CI -->|update| CSTATE["car.CarState"]
        RI -->|update| RDATA["structs.RadarDataT"]
    end

    subgraph "State_Management"
        CARD -->|update_v_cruise| VCH["selfdrive/car/cruise.py:VCruiseHelper"]
        VCH -->|v_cruise| CSTATE
    end

    subgraph "Publishers"
        CSTATE -->|Pub| MSGS["carState / carParams / carOutput"]
        RDATA -->|Pub| TRACKS["liveTracks"]
    end
```
*Figure 1: Vehicle interface data flow connecting hardware CAN streams to openpilot internal message structs.*

Sources: [openpilot/cereal/log.capnp:35-142]()

---

## CarInterface and RadarInterface Abstractions

To support diverse vehicle makes and models, openpilot relies on strict object-oriented base classes defined in `opendbc.car`.

### CarInterface (`CarInterfaceBase`)
*   **State Updates**: Translates manufacturer-specific CAN signal bitfields into the universal `car.CarState` schema (`CI.update`) [openpilot/selfdrive/selfdrived/selfdrived.py:113-113]().
*   **Control Translation**: Converts high-level `car.CarControl` commands from `controlsd` into low-level actuation messages through vehicle-specific `CarController` implementations.
*   **Parameters (`CarParams`)**: Exposes static configuration parameters (`CP`) including steer ratios, mass, wheelbases, and safety models (`SafetyModel`) [openpilot/selfdrive/selfdrived/selfdrived.py:42-42]().

### RadarInterface (`RadarInterfaceBase`)
*   **Radar Parsing**: Decodes manufacturer radar CAN streams into structured `RadarData` objects.
*   **Track Publishing**: Publishes serialized tracks to the `liveTracks` socket for consumption by `radard` [openpilot/selfdrive/selfdrived/selfdrived.py:93-93]().

Sources: [openpilot/selfdrive/selfdrived/selfdrived.py:42-113]()

---

## CAN Message Processing and CarState Updates

The message processing loop operates deterministically to ingest hardware packets and update vehicle states.

```mermaid
graph LR
    subgraph "CAN_Processing_Pipeline"
        S1["can_recv"] -->|Raw Bytes| S2["can_capnp_to_list"]
        S2 -->|CanData List| S3["CI.update(can_list)"]
        S3 -->|CarState| S4["RI.update(can_list)"]
        S4 -->|RadarData| S5["Publish carState / liveTracks"]
    end
```
*Figure 2: Step-by-step execution path for raw CAN ingestion and state publication.*

Sources: [openpilot/selfdrive/selfdrived/selfdrived.py:83-99]()

---

## Car Events and Alert Management

The vehicle interface and driving daemons monitor `CarState` conditions to generate events (`OnroadEvent`) and trigger appropriate UI/audio alerts. Events are categorized by type and priority in `Events` and `CarEvents` [openpilot/selfdrive/selfdrived/events.py:34-46]().

### Event Types (`ET`)
*   **`ENABLE` / `PRE_ENABLE`**: Conditions required to engage or ready the system [openpilot/selfdrive/selfdrived/events.py:36-37]().
*   **`WARNING`**: Non-disengaging driver notifications [openpilot/selfdrive/selfdrived/events.py:41-41]().
*   **`SOFT_DISABLE` / `IMMEDIATE_DISABLE`**: Critical conditions that drop openpilot out of active control [openpilot/selfdrive/selfdrived/events.py:43-44]().
*   **`OVERRIDE_LATERAL` / `OVERRIDE_LONGITUDINAL`**: User steering or pedal intervention detections [openpilot/selfdrive/selfdrived/events.py:38-39]().

Sources: [openpilot/cereal/log.capnp:20-142](), [openpilot/selfdrive/selfdrived/events.py:20-46]()

---

## Cruise Speed Management (`v_cruise`)

Target cruise speed (`v_cruise`) is managed via the `VCruiseHelper` helper class. It tracks current set speeds, processes stalk/steering wheel button inputs (e.g., `ButtonEvent.Type`), and handles metric/imperial conversions independently from the UI layer.

Sources: [openpilot/selfdrive/selfdrived/selfdrived.py:41-41]()

---

## Testing and Simulation

Validation tools ensure vehicle interfaces and safety models do not regress across software updates:
*   **Car Interface Tests**: `openpilot/selfdrive/car/tests/test_car_interfaces.py` verifies signal decoding and error handling without requiring physical hardware [tools/car_porting/README.md:28-30]().
*   **Model Testing**: `tools/car_porting/test_car_model.py` runs recorded routes against car interfaces to validate panda safety states and `CarState` synchronization [tools/car_porting/README.md:42-44]().

Sources: [tools/car_porting/README.md:28-58]()

---

## Key Files and Entities

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Car` | `selfdrive/car/card.py` | Main daemon process managing vehicle interface lifecycle |
| `CarInterfaceBase` | `opendbc/car/interfaces.py` | Abstract base class for vehicle signal decoding and control |
| `VCruiseHelper` | `selfdrive/car/cruise.py` | Cruise control set speed state machine and button logic |
| `Events` | `openpilot/selfdrive/selfdrived/events.py` | Onroad event definitions, priorities, and alert mapping |
| `OnroadEvent` | `openpilot/cereal/log.capnp` | Cap'n Proto schema for runtime system events and enumerants |

Sources: [openpilot/cereal/log.capnp:20-142](), [openpilot/selfdrive/selfdrived/events.py:20-46]()

---

# Page: Vision and ML Pipeline

# Vision and ML Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [openpilot/selfdrive/controls/controlsd.py](openpilot/selfdrive/controls/controlsd.py)
- [openpilot/selfdrive/modeld/SConscript](openpilot/selfdrive/modeld/SConscript)
- [openpilot/selfdrive/modeld/dmonitoringmodeld.py](openpilot/selfdrive/modeld/dmonitoringmodeld.py)
- [openpilot/selfdrive/modeld/helpers.py](openpilot/selfdrive/modeld/helpers.py)
- [openpilot/selfdrive/modeld/modeld.py](openpilot/selfdrive/modeld/modeld.py)
- [openpilot/selfdrive/modeld/models/big_driving_tinygrad.pkl](openpilot/selfdrive/modeld/models/big_driving_tinygrad.pkl)
- [openpilot/selfdrive/modeld/models/dmonitoring_model.onnx](openpilot/selfdrive/modeld/models/dmonitoring_model.onnx)
- [openpilot/selfdrive/modeld/models/driving_supercombo.onnx](openpilot/selfdrive/modeld/models/driving_supercombo.onnx)
- [openpilot/selfdrive/monitoring/policy.py](openpilot/selfdrive/monitoring/policy.py)
- [openpilot/selfdrive/monitoring/test_monitoring.py](openpilot/selfdrive/monitoring/test_monitoring.py)
- [openpilot/selfdrive/test/process_replay/model_replay.py](openpilot/selfdrive/test/process_replay/model_replay.py)
- [openpilot/tools/jotpluggler/layouts/driver-monitoring-debug.json](openpilot/tools/jotpluggler/layouts/driver-monitoring-debug.json)

</details>



## Purpose and Scope

This document describes openpilot's computer vision and machine learning inference pipeline. It covers:
- **Driving model inference** (`modeld`): Neural network execution for perception and planning using the driving vision and policy models [openpilot/selfdrive/modeld/modeld.py:1-42]().
- **Driver monitoring** (`dmonitoringmodeld`): Neural network execution for driver attention, face, and eye tracking [openpilot/selfdrive/modeld/dmonitoringmodeld.py:1-24]().
- **Model execution**: Hardware-accelerated inference using the `tinygrad` framework on Qualcomm and AMD hardware [openpilot/selfdrive/modeld/helpers.py:14-20]().
- **Output Parsing**: Transformation of raw network tensors into structured planning and perception data [openpilot/selfdrive/modeld/modeld.py:51-77]().

For information about the hardware camera interface and ISP processing, see **3.1 Camera System**.

---

## Driving Model Inference Pipeline (modeld)

### Model Architecture

The driving model uses a multi-stage architecture to separate perception from planning. The vision model processes camera images to extract features, while the policy model uses those features and temporal context to generate driving trajectories.

Title: "Driving Model Data Flow and Orchestration"
```mermaid
graph TB
    subgraph "Input_Sources [openpilot/selfdrive/modeld/modeld.py]"
        RoadCam["VisionIpcClient<br/>VISION_STREAM_ROAD"]
        WideCam["VisionIpcClient<br/>VISION_STREAM_BIG_ROAD"]
        SubMaster["SubMaster<br/>liveCalibration, carState"]
    end
    
    subgraph "ModelState [openpilot/selfdrive/modeld/modeld.py:ModelState]"
        Jits["load_oob<br/>driving_tinygrad.pkl"]
        Warp["ModelState.warp<br/>TinyJit"]
        Policy["ModelState.run_policy<br/>TinyJit"]
    end
    
    subgraph "Vision_Outputs [openpilot/selfdrive/modeld/parse_model_outputs.py]"
        Pose["pose<br/>6-DOF motion"]
        LaneLines["lane_lines<br/>Road geometry"]
        Leads["lead<br/>Lead vehicles"]
        RoadEdges["road_edges<br/>Boundary detection"]
    end
    
    subgraph "Policy_Outputs [openpilot/selfdrive/modeld/parse_model_outputs.py]"
        Plan["plan<br/>Trajectory Hypotheses"]
        DesireState["desire_state<br/>Current intent"]
    end
    
    subgraph "Action_Extraction [openpilot/selfdrive/modeld/modeld.py:get_action_from_model]"
        Curvature["desiredCurvature"]
        Accel["desiredAcceleration"]
        ShouldStop["shouldStop"]
    end
    
    RoadCam --> Warp
    WideCam --> Warp
    Warp --> Policy
    Policy --> Pose
    Policy --> LaneLines
    Policy --> Leads
    Policy --> RoadEdges
    
    SubMaster --> Policy
    Policy --> Plan
    Policy --> DesireState
    
    Plan --> get_action_from_model
    get_action_from_model --> Curvature
    get_action_from_model --> Accel
```

Sources: [openpilot/selfdrive/modeld/modeld.py:1-42](), [openpilot/selfdrive/modeld/helpers.py:10-20]()

### Temporal and Input Handling

The driving model operates with a temporal context managed via specialized input queues and states.

- **Frame Buffering**: Inputs are loaded through `input_view` to interface directly with `Buffer` abstractions without copying data unnecessarily [openpilot/selfdrive/modeld/modeld.py:135-138]().
- **Desire Input**: User desires (like lane change requests) are tracked using `prev_desire` to detect transitions [openpilot/selfdrive/modeld/modeld.py:140-151]().
- **Smoothing**: Model actions like curvature and acceleration are smoothed using `smooth_value` with specific time constants (`LONG_SMOOTH_SECONDS` = 0.3, `LAT_SMOOTH_SECONDS` = 0.0) [openpilot/selfdrive/modeld/modeld.py:45-47](), [openpilot/selfdrive/modeld/modeld.py:68-72]().

Sources: [openpilot/selfdrive/modeld/modeld.py:43-77](), [openpilot/selfdrive/modeld/modeld.py:135-152]()

---

## Driver Monitoring (dmonitoringmodeld)

The `dmonitoringmodeld` process runs a specialized model on the driver-facing camera to monitor driver attention and state.

### Architecture and Data Flow

Title: "Driver Monitoring Pipeline Data Flow"
```mermaid
graph LR
    subgraph "Inputs"
        DriverCam["VisionIpcClient<br/>VISION_STREAM_CABIN"]
        LiveCalib["SubMaster<br/>extrinsicsCalibration"]
    end
    
    subgraph "Inference [openpilot/selfdrive/modeld/dmonitoringmodeld.py]"
        DMModel["ModelState.model_run<br/>TinyJit"]
        ImageWarp["ModelState.image_warp<br/>TinyJit"]
    end
    
    subgraph "Processing [openpilot/selfdrive/modeld/dmonitoringmodeld.py:parse_model_output]"
        LHD["Left Hand Drive Data"]
        RHD["Right Hand Drive Data"]
        WheelProb["wheel_on_right_prob"]
    end
    
    subgraph "Messaging"
        DSV2["driverStateV2<br/>PubMaster"]
    end
    
    DriverCam --> ImageWarp
    ImageWarp --> DMModel
    LiveCalib --> DMModel
    DMModel --> WheelProb
    DMModel --> LHD
    DMModel --> RHD
    LHD --> DSV2
    RHD --> DSV2
```

**Key Implementation Details:**
- **Dual Configuration**: The model predicts states for both Left Hand Drive (LHD) and Right Hand Drive (RHD) simultaneously [openpilot/selfdrive/modeld/dmonitoringmodeld.py:73-82]().
- **Warping**: Driver camera images are warped using a pre-compiled `image_warp` function loaded from pickled model artifacts (`dm_warp_*_tinygrad.pkl`) [openpilot/selfdrive/modeld/dmonitoringmodeld.py:47-49]().
- **Outputs**: Key metrics include `faceOrientation`, `faceProb`, `leftEyeProb`, `rightEyeProb`, `sunglassesProb`, and `phoneProb` populated into `driverStateV2` packets [openpilot/selfdrive/modeld/dmonitoringmodeld.py:84-108]().

Sources: [openpilot/selfdrive/modeld/dmonitoringmodeld.py:25-50](), [openpilot/selfdrive/modeld/dmonitoringmodeld.py:73-108]()

---

## Model Execution and Compilation

openpilot leverages the `tinygrad` framework for hardware-accelerated inference. Models are stored as specialized pickles using an "out-of-band" (OOB) buffer strategy to manage large weight tensors efficiently.

### Tinygrad Integration
- **OOB Loading**: The `load_oob` function in `helpers.py` initializes a `Context` with the appropriate device (`QCOM`, `USB+AMD:LLVM`, `METAL`, or `CPU:LLVM`) and loads out-of-band pickle files [openpilot/selfdrive/modeld/helpers.py:14-20]().
- **Compilation**: SConscript tasks invoke `compile_onnx.py` and `compile_warp.py` to produce target `.pkl` files for both vision and warp steps [openpilot/selfdrive/modeld/SConscript:33-63]().

### Hardware Acceleration and Chestnut eGPU Path
The system supports external GPU acceleration via the "Chestnut" external AMD GPU module over USB.
- **Detection**: `chestnut_present` scans `/sys/bus/usb/devices` to verify vendor/product IDs (`CHESTNUT_USB_PRODUCT`) [openpilot/selfdrive/modeld/helpers.py:21-30]().
- **State Monitoring**: `ChestnutGpuState` queries the System Management Unit (SMU) via the `tinygrad` AMD backend interface to extract hardware telemetry such as `powerDrawW`, `gpuUsagePercent`, and `fanSpeedRpm`, publishing these metrics to the `chestnutGpuState` cereal topic [openpilot/selfdrive/modeld/modeld.py:79-123]().
- **Model Path Selection**: `modeld_pkl_path` selects `big_driving_tinygrad.pkl` when `chestnut=True`, targeting the high-parameter model [openpilot/selfdrive/modeld/helpers.py:10-13]().

Sources: [openpilot/selfdrive/modeld/helpers.py:1-35](), [openpilot/selfdrive/modeld/modeld.py:79-123](), [openpilot/selfdrive/modeld/SConscript:1-63]()

---

## Model Testing and Validation

Regression testing for models is handled via `model_replay.py`, which validates prediction consistency and execution timing against reference master logs.

- **Execution Timing Validation**: `EXEC_TIMINGS` specifies strict bounds on instant and average execution durations for `modelV2` and `driverStateV2` across hardware targets [openpilot/selfdrive/test/process_replay/model_replay.py:37-41]().
- **Visual Artifact Reporting**: The replay utility generates comparison plots between master and proposed branches for signals like `desiredCurvature`, `leadsV3.x`, and driver face probabilities, uploading artifacts to object storage for CI PR comments [openpilot/selfdrive/test/process_replay/model_replay.py:46-131]().

Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:37-131]()

---

## Summary Table: ML Models

| Model | Process | Source File | Purpose |
|-------|---------|-------------|---------|
| `driving_supercombo.onnx` | `modeld` | `models/driving_supercombo.onnx` | Base driving model for vision/policy [openpilot/selfdrive/modeld/models/driving_supercombo.onnx:1-3]() |
| `big_driving_supercombo.onnx` | `modeld` | `models/big_driving_tinygrad.pkl` | High-parameter driving model for Chestnut eGPU [openpilot/selfdrive/modeld/models/big_driving_tinygrad.pkl:1-3]() |
| `dmonitoring_model.onnx` | `dmonitoringmodeld` | `models/dmonitoring_model.onnx` | Driver state: Attention, eyes, and phone use [openpilot/selfdrive/modeld/models/dmonitoring_model.onnx:1-3]() |
| `dm_warp` | `dmonitoringmodeld` | `models/dm_warp_*_tinygrad.pkl` | Pre-inference driver camera image transformation [openpilot/selfdrive/modeld/dmonitoringmodeld.py:47-49]() |

Sources: [openpilot/selfdrive/modeld/models/driving_supercombo.onnx:1-3](), [openpilot/selfdrive/modeld/models/big_driving_tinygrad.pkl:1-3](), [openpilot/selfdrive/modeld/models/dmonitoring_model.onnx:1-3](), [openpilot/selfdrive/modeld/dmonitoringmodeld.py:47-49]()

---

# Page: Messaging and Data Systems

# Messaging and Data Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/tests/test_messaging.py](openpilot/cereal/messaging/tests/test_messaging.py)
- [openpilot/cereal/messaging/tests/test_pub_sub_master.py](openpilot/cereal/messaging/tests/test_pub_sub_master.py)
- [openpilot/common/SConscript](openpilot/common/SConscript)
- [openpilot/common/params.py](openpilot/common/params.py)
- [openpilot/common/params_c.cc](openpilot/common/params_c.cc)
- [openpilot/common/params_keys.h](openpilot/common/params_keys.h)
- [openpilot/common/tests/test_params.py](openpilot/common/tests/test_params.py)
- [openpilot/selfdrive/locationd/lagd.py](openpilot/selfdrive/locationd/lagd.py)
- [openpilot/selfdrive/locationd/test/test_lagd.py](openpilot/selfdrive/locationd/test/test_lagd.py)
- [openpilot/selfdrive/selfdrived/alerts_offroad.json](openpilot/selfdrive/selfdrived/alerts_offroad.json)
- [openpilot/selfdrive/ui/lib/prime_state.py](openpilot/selfdrive/ui/lib/prime_state.py)
- [openpilot/selfdrive/ui/mici/layouts/main.py](openpilot/selfdrive/ui/mici/layouts/main.py)
- [openpilot/selfdrive/ui/mici/layouts/offroad_alerts.py](openpilot/selfdrive/ui/mici/layouts/offroad_alerts.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/device/device_layout.py](openpilot/selfdrive/ui/mici/layouts/settings/device/device_layout.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/device/prime.py](openpilot/selfdrive/ui/mici/layouts/settings/device/prime.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/settings.py](openpilot/selfdrive/ui/mici/layouts/settings/settings.py)
- [openpilot/selfdrive/ui/tests/test_soundd.py](openpilot/selfdrive/ui/tests/test_soundd.py)
- [openpilot/selfdrive/ui/widgets/offroad_alerts.py](openpilot/selfdrive/ui/widgets/offroad_alerts.py)
- [openpilot/system/hardware/tests/test_power_monitoring.py](openpilot/system/hardware/tests/test_power_monitoring.py)
- [openpilot/system/loggerd/deleter.py](openpilot/system/loggerd/deleter.py)
- [openpilot/system/loggerd/tests/test_deleter.py](openpilot/system/loggerd/tests/test_deleter.py)
- [openpilot/system/loggerd/tests/test_uploader.py](openpilot/system/loggerd/tests/test_uploader.py)
- [openpilot/system/ui/README.md](openpilot/system/ui/README.md)
- [openpilot/system/ui/lib/wifi_manager.py](openpilot/system/ui/lib/wifi_manager.py)
- [openpilot/system/ui/widgets/scroller.py](openpilot/system/ui/widgets/scroller.py)
- [openpilot/tools/sim/lib/camerad.py](openpilot/tools/sim/lib/camerad.py)

</details>



This document details openpilot's core messaging infrastructure, which provides efficient inter-process communication (IPC), schema serialization, and persistent configuration storage across the distributed control system. The architecture relies on **cereal** (Cap'n Proto schemas) for message serialization, **msgq** for zero-copy shared memory IPC, **SubMaster/PubMaster** patterns for synchronization, and **Params** for key-value storage.

---

## 1. Schema Definition with Cereal and Cap'n Proto

openpilot uses **Cap'n Proto** for high-performance binary serialization. Schemas are defined in `.capnp` files under `cereal/` and compiled into C++ and Python bindings. The central registry of all messaging channels is defined in `openpilot/cereal/services.py` [openpilot/cereal/services.py:21-95]().

### Service Registry and Queue Sizing

Every topic in the system is registered in `SERVICE_LIST`, which specifies its transmission frequency, logging status, and buffer capacity (`QueueSize`). Queue sizes are categorized to handle different data bandwidths [openpilot/cereal/services.py:6-8]():

*   `BIG`: 10MB buffers for high-bandwidth data like video frames (`camerad`) and model outputs (`modelV2`) [openpilot/cereal/services.py:6]().
*   `MEDIUM`: 2MB buffers for high-frequency data such as raw CAN packets (`can`) and live streaming [openpilot/cereal/services.py:7]().
*   `SMALL`: 250KB buffers for standard control signals, states, and telemetry [openpilot/cereal/services.py:8]().

Title: Messaging Infrastructure Stack
```mermaid
graph TB
    subgraph "SchemaLayer"
        SCHEMAS["log.capnp<br/>(openpilot/cereal/log.capnp)"]
        SERVICES["SERVICE_LIST<br/>(openpilot/cereal/services.py)"]
    end
    
    subgraph "TransportLayer"
        MSGQ["msgq.so / msgq.pyx<br/>(Shared Memory IPC)"]
        CTX["Context<br/>(openpilot/cereal/messaging/__init__.py)"]
    end
    
    subgraph "ApplicationLayer"
        PUB["PubMaster<br/>(openpilot/cereal/messaging/__init__.py)"]
        SUB["SubMaster<br/>(openpilot/cereal/messaging/__init__.py)"]
        MSG["new_message()<br/>(openpilot/cereal/messaging/__init__.py)"]
    end
    
    SCHEMAS --> SERVICES
    SERVICES --> PUB
    SERVICES --> SUB
    MSGQ --> CTX
    CTX --> PUB
    CTX --> SUB
    MSG --> SCHEMAS
```

**Sources:** `openpilot/cereal/services.py:6-95`, `openpilot/cereal/messaging/__init__.py:1-50`

---

## 2. Zero-Copy IPC with msgq

Data transfer between asynchronous processes avoids expensive serialization copies using `msgq`, a zero-copy shared memory IPC mechanism. 

### VisionIPC Integration

For video streaming and high-resolution camera frames, openpilot builds `VisionIPC` on top of `msgq` [openpilot/selfdrive/modeld/modeld.py:14-17](). `VisionIpcServer` and `VisionIpcClient` manage shared memory segments containing `VisionBuf` structures (YUV / NV12 pixel buffers) which are passed between `camerad`, `modeld`, and `dmonitoringmodeld` with minimal overhead [openpilot/selfdrive/modeld/modeld.py:114-124]().

**Sources:** `openpilot/selfdrive/modeld/modeld.py:14-25`, `openpilot/selfdrive/modeld/dmonitoringmodeld.py:114-124`

---

## 3. PubMaster and SubMaster Patterns

Applications interact with `msgq` channels via high-level Python and C++ wrapper classes:

*   **`PubMaster`**: Manages publishing endpoints for specified service names, handling socket creation and message transmission [openpilot/cereal/messaging/tests/test_pub_sub_master.py:113-142]().
*   **`SubMaster`**: Subscribes to multiple topics simultaneously, providing a synchronized view of system state (`sm.update(timeout)`). It tracks message freshness (`sm.updated`), validity (`sm.valid`), and process aliveness (`sm.alive`) [openpilot/cereal/messaging/tests/test_pub_sub_master.py:13-36]().

`SubMaster` enforces message conflation (discarding stale queued messages when consumers lag) and performs average frequency checks against expectations defined in `services.py` [openpilot/cereal/messaging/tests/test_pub_sub_master.py:71-111]().

**Sources:** `openpilot/cereal/messaging/tests/test_pub_sub_master.py:13-142`

---

## 4. Key-Value Storage via Params

Persistent state, configuration flags, and runtime parameters are managed through the `Params` interface, backed by file storage under `/data/params` on device.

### Parameter Attributes and Lifecycle

Keys and their lifecycle behaviors are defined in `openpilot/common/params_keys.h`. Each parameter is mapped to attribute flags that dictate its cleanup behavior across reboots or driving transitions:

*   `PERSISTENT`: Retained across reboots and offroad/onroad transitions [openpilot/common/params_keys.h:10-19]().
*   `CLEAR_ON_MANAGER_START`: Reset when `manager.py` starts [openpilot/common/params_keys.h:20-24]().
*   `CLEAR_ON_ONROAD_TRANSITION`: Reset when entering or leaving the onroad state [openpilot/common/params_keys.h:23-32]().
*   `DONT_LOG`: Excluded from telemetry logs [openpilot/common/params_keys.h:9]().

Title: Params Key Storage and Attribute Flow
```mermaid
graph LR
    subgraph "CodeEntity"
        KEYS["keys (unordered_map)<br/>(openpilot/common/params_keys.h)"]
        PAR["Params class<br/>(openpilot/common/params.py)"]
    end
    
    subgraph "StorageFlags"
        PERSISTENT["PERSISTENT"]
        MGR["CLEAR_ON_MANAGER_START"]
        ONROAD["CLEAR_ON_ONROAD_TRANSITION"]
        NOLOG["DONT_LOG"]
    end
    
    KEYS --> PERSISTENT
    KEYS --> MGR
    KEYS --> ONROAD
    KEYS --> NOLOG
    PAR --> KEYS
```

**Sources:** `openpilot/common/params_keys.h:1-120`, `openpilot/common/params.py:1-50`

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/common/swaglog.py](openpilot/common/swaglog.py)
- [openpilot/selfdrive/locationd/test/test_locationd_scenarios.py](openpilot/selfdrive/locationd/test/test_locationd_scenarios.py)
- [openpilot/selfdrive/ui/translations/update_translations.py](openpilot/selfdrive/ui/translations/update_translations.py)
- [openpilot/system/loggerd/loggerd.cc](openpilot/system/loggerd/loggerd.cc)
- [openpilot/system/qcomgpsd/nmeaport.py](openpilot/system/qcomgpsd/nmeaport.py)
- [openpilot/system/ui/widgets/network.py](openpilot/system/ui/widgets/network.py)

</details>



## Purpose and Scope

The Logging System provides a custom infrastructure for openpilot that addresses the unique requirements of a real-time autonomous driving system. The system is built around `SwagLogger`, which implements a two-tier logging strategy: immediate IPC-based log transmission for aggregation and deferred file-based persistence with automatic rotation. This architecture prevents disk I/O operations from blocking critical real-time processes.

Beyond standard text logging, the system includes `loggerd` and `encoderd`, which handle high-bandwidth data logging (CAN messages and video) into structured, compressed segments.

**Sources:** [openpilot/common/swaglog.py:127-145](), [openpilot/system/loggerd/loggerd.cc:16-54]()

---

## Architecture Overview

The logging system consists of multiple layers that work together to provide non-blocking, persistent logging of both diagnostic text and high-frequency vehicle data.

```mermaid
graph TB
    subgraph "Python Process"
        CL_PY["SwagLogger (cloudlog)"]
        UD_SOCK["UnixDomainSocketHandler"]
    end
    
    subgraph "C++ Daemon"
        CL_CPP["SwagLogger (cloudlog_e)"]
        Z_SOCK_CPP["ZMQ_PUSH (sock)"]
    end
    
    subgraph "IPC Transport"
        IPC["ZMQ IPC (swaglog)"]
    end
    
    subgraph "loggerd"
        MSG_SUB["Messaging Subscriber"]
        LS["LoggerdState"]
        VW["VideoWriter"]
    end

    subgraph "encoderd"
        VIPC["VisionIpcClient"]
        VENC["V4LEncoder"]
        PUB["publisher_publish"]
    end
    
    CL_PY --> UD_SOCK
    UD_SOCK -->|"ZMQ_NOBLOCK"| IPC
    CL_CPP --> Z_SOCK_CPP
    Z_SOCK_CPP -->|"ZMQ_NOBLOCK"| IPC
    
    MSG_SUB --> LS
    LS -->|"rlog.zst / qlog.zst"| DISK["Storage (SD Card)"]
    
    VIPC --> VENC
    VENC --> PUB
    PUB -->|"roadEncodeData"| MSG_SUB
    MSG_SUB --> VW
    VW -->|".hevc / .ts"| DISK
```

**Architecture: openpilot Logging Infrastructure**

Each openpilot process uses the `SwagLogger` interface. High-bandwidth data follows a separate path through `loggerd` and `encoderd`:
1. **Diagnostic Logs**: Pushed via ZMQ IPC to a central sink for persistence. In Python, this is handled by `UnixDomainSocketHandler` [openpilot/common/swaglog.py:67-91]().
2. **Video Data**: `encoderd` consumes frames via `VisionIpcClient`, encodes them using hardware-accelerated encoders like `V4LEncoder`, and publishes them back to the messaging bus [openpilot/system/loggerd/encoderd.cc:85-115]().
3. **Structured Logging**: `loggerd` subscribes to all relevant services and writes them to compressed files [openpilot/system/loggerd/loggerd.cc:133-161](). It also manages `VideoWriter` instances to save the bitstreams produced by encoders into video files [openpilot/system/loggerd/loggerd.cc:139-146]().

**Sources:** [openpilot/common/swaglog.py:67-106](), [openpilot/common/swaglog.py:141-145](), [openpilot/system/loggerd/loggerd.cc:133-161](), [openpilot/system/loggerd/encoderd.cc:68-151]()

---

## SwagLogger and Non-Blocking I/O

The Python implementation of the logging system extends the standard `logging` module to support openpilot's specific IPC and rotation requirements while preventing thread or process stalls.

### Preventing I/O Blocking via IPC
To ensure that logging operations never block real-time control loops or perception pipelines, logs are sent through a Unix Domain Socket via ZeroMQ before writing to disk [openpilot/common/swaglog.py:144-145](). 

- **UnixDomainSocketHandler**: Implements a `zmq.PUSH` socket connected to `Paths.swaglog_ipc()` [openpilot/common/swaglog.py:86-90]().
- **Non-Blocking Transmits**: The `emit` method sends log messages using `zmq.NOBLOCK` [openpilot/common/swaglog.py:102](). If the downstream message queue is full or congested, `zmq.error.Again` is caught and the log message is dropped rather than blocking the calling thread [openpilot/common/swaglog.py:100-105]().

### SwaglogRotatingFileHandler
This class manages local file logging with both size-based and time-based rotation [openpilot/common/swaglog.py:20-31]().
- **Rotation Criteria**: A rollover is triggered if the file exceeds `max_bytes` (default 256KB) or if the `interval` (default 60s) has elapsed [openpilot/common/swaglog.py:51-54]().
- **Retention**: It maintains a `backup_count` (default 2500) of old log files, automatically deleting the oldest when the limit is reached [openpilot/common/swaglog.py:61-65]().

```mermaid
graph LR
    subgraph "Logging Source"
        LOG["cloudlog.info()"]
        EMIT["UnixDomainSocketHandler::emit"]
    end

    subgraph "IPC Layer"
        ZMQ["ZMQ_PUSH socket"]
        CHK{"zmq.NOBLOCK send"}
    end

    subgraph "Outcome"
        SUCCESS["Delivered to Daemon"]
        DROP["Dropped (zmq.error.Again)"]
    end

    LOG --> EMIT
    EMIT --> ZMQ
    ZMQ --> CHK
    CHK -->|Success| SUCCESS
    CHK -->|Would Block| DROP
```

**Code Entity Space: Non-Blocking Logging Data Flow**

**Sources:** [openpilot/common/swaglog.py:20-65](), [openpilot/common/swaglog.py:67-106](), [openpilot/common/swaglog.py:141-145]()

---

## High-Bandwidth Logging: loggerd

`loggerd` is the central daemon responsible for persisting all system messages and video bitstreams to disk.

### Segment Management and Rotation
Data is organized into 60-second segments tracked via `LoggerdState` [openpilot/system/loggerd/loggerd.cc:16-22](). Rotation is a coordinated event:
- **Coordinated Rotation**: `loggerd` tracks `ready_to_rotate`, a count of encoders that have reached the segment boundary [openpilot/system/loggerd/loggerd.cc:19-27]().
- **Fallback Logic**: `rotate_if_needed` evaluates whether `SEGMENT_LENGTH` has been exceeded and forces a rollover if camera packets are missing (`NO_CAMERA_PATIENCE`) or if segments become excessively long [openpilot/system/loggerd/loggerd.cc:32-54]().

### Video Writing and Encoder Message Handling
`loggerd` processes incoming encoder messages through `handle_encoder_msg`, ensuring synchronization between audio tracks, keyframes, and multi-camera segments [openpilot/system/loggerd/loggerd.cc:115-174]().
- **VideoWriter**: Manages container creation and writes raw bitstreams to `.hevc` or `.ts` files [openpilot/system/loggerd/loggerd.cc:139-146]().

**Sources:** [openpilot/system/loggerd/loggerd.cc:16-54](), [openpilot/system/loggerd/loggerd.cc:115-174]()

---

## Video Encoding: encoderd

`encoderd` handles the compression of raw camera frames. It supports multiple backends depending on the hardware platform.

### Encoder Backends
| Class | Platform | Technology | Use Case |
| :--- | :--- | :--- | :--- |
| `V4LEncoder` | TICI (comma 3/3X) | Hardware V4L2 (QCOM) | Production video encoding using Qualcomm's VENC hardware [openpilot/system/loggerd/encoder/v4l_encoder.cc:161-168]() |
| `V4LDecoder` | TICI (comma 3/3X) | Hardware V4L2 (QCOM) | Used for hardware-accelerated decoding during clip generation [openpilot/system/loggerd/encoder/v4l_decoder.cc:41-52]() |
| `JpegEncoder` | All | libavcodec (MJPEG) | Generating thumbnails for UI and cloud previews [openpilot/system/loggerd/encoderd.cc:96-98]() |

### V4LEncoder Implementation
The `V4LEncoder` interacts directly with V4L2 device nodes [openpilot/system/loggerd/encoder/v4l_encoder.cc:161]().
- **Buffer Management**: It manages a pool of input and output buffers [openpilot/system/loggerd/encoder/v4l_encoder.h:9-10]().
- **Dequeue Thread**: A dedicated `dequeue_handler` thread polls the V4L2 device to retrieve encoded packets without blocking the main encoding loop [openpilot/system/loggerd/encoder/v4l_encoder.cc:73-90]().

```mermaid
graph LR
    subgraph "encoder_thread"
        RECV["vipc_client.recv()"]
        SYNC["sync_encoders()"]
        ROT["Rotation Check"]
        ENC["V4LEncoder::encode_frame()"]
    end

    subgraph "V4LEncoder"
        QBUF["queue_buffer (VIDIOC_QBUF)"]
        DQ_THREAD["dequeue_handler thread"]
        DQBUF["dequeue_buffer (VIDIOC_DQBUF)"]
        CALLBACK["packet_callback / publisher_publish"]
    end

    RECV --> SYNC
    SYNC --> ROT
    ROT --> ENC
    ENC --> QBUF
    DQ_THREAD --> DQBUF
    DQBUF --> CALLBACK
```

**Code Entity Space: encoderd and V4LEncoder Interaction**

**Sources:** [openpilot/system/loggerd/encoder/v4l_encoder.cc:73-153](), [openpilot/system/loggerd/encoderd.cc:68-151](), [openpilot/system/loggerd/encoder/v4l_decoder.cc:41-74]()

---

## Clip Generation

The logging system also includes specialized logic for generating video clips from existing logged segments via `encode_clip`.

- **Workflow**: It uses `V4LDecoder` to decode existing HEVC segments and `V4LEncoder` to re-encode them into a new clip (often with a different bitrate or speedup) [openpilot/system/loggerd/clip_encoder.cc:55-74]().
- **Performance**: The `V4LEncoder` is initialized with `max_performance = true` to speed up the re-encoding process [openpilot/system/loggerd/clip_encoder.cc:65-70]().
- **Frame Selection**: The worker calculates `first_frame` and `end_frame` based on the requested `start_time` and `duration` to selectively decode only necessary data [openpilot/system/loggerd/clip_encoder.cc:75-78]().

**Sources:** [openpilot/system/loggerd/clip_encoder.cc:55-172](), [openpilot/system/loggerd/clip_encoder.h:8-10]()

---

# Page: Planning and Localization

# Planning and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/common/git.py](openpilot/common/git.py)
- [openpilot/common/stat_live.py](openpilot/common/stat_live.py)
- [openpilot/selfdrive/controls/lib/drive_helpers.py](openpilot/selfdrive/controls/lib/drive_helpers.py)
- [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py](openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py)
- [openpilot/selfdrive/controls/lib/longitudinal_planner.py](openpilot/selfdrive/controls/lib/longitudinal_planner.py)
- [openpilot/selfdrive/controls/plannerd.py](openpilot/selfdrive/controls/plannerd.py)
- [openpilot/selfdrive/controls/radard.py](openpilot/selfdrive/controls/radard.py)
- [openpilot/selfdrive/controls/tests/test_latcontrol.py](openpilot/selfdrive/controls/tests/test_latcontrol.py)
- [openpilot/selfdrive/controls/tests/test_latcontrol_torque_buffer.py](openpilot/selfdrive/controls/tests/test_latcontrol_torque_buffer.py)
- [openpilot/selfdrive/controls/tests/test_leads.py](openpilot/selfdrive/controls/tests/test_leads.py)
- [openpilot/selfdrive/locationd/locationd.py](openpilot/selfdrive/locationd/locationd.py)
- [openpilot/selfdrive/locationd/models/pose_kf.py](openpilot/selfdrive/locationd/models/pose_kf.py)
- [openpilot/selfdrive/locationd/paramsd.py](openpilot/selfdrive/locationd/paramsd.py)
- [openpilot/selfdrive/locationd/test/test_calibrationd.py](openpilot/selfdrive/locationd/test/test_calibrationd.py)
- [openpilot/selfdrive/locationd/test/test_paramsd.py](openpilot/selfdrive/locationd/test/test_paramsd.py)
- [openpilot/selfdrive/locationd/torqued.py](openpilot/selfdrive/locationd/torqued.py)
- [openpilot/selfdrive/modeld/fill_model_msg.py](openpilot/selfdrive/modeld/fill_model_msg.py)
- [openpilot/selfdrive/test/helpers.py](openpilot/selfdrive/test/helpers.py)
- [openpilot/selfdrive/test/longitudinal_maneuvers/maneuver.py](openpilot/selfdrive/test/longitudinal_maneuvers/maneuver.py)
- [openpilot/selfdrive/test/longitudinal_maneuvers/plant.py](openpilot/selfdrive/test/longitudinal_maneuvers/plant.py)
- [openpilot/selfdrive/test/longitudinal_maneuvers/test_longitudinal.py](openpilot/selfdrive/test/longitudinal_maneuvers/test_longitudinal.py)
- [openpilot/selfdrive/test/process_replay/migration.py](openpilot/selfdrive/test/process_replay/migration.py)
- [openpilot/selfdrive/ui/body/animations.py](openpilot/selfdrive/ui/body/animations.py)
- [openpilot/selfdrive/ui/layouts/settings/device.py](openpilot/selfdrive/ui/layouts/settings/device.py)
- [openpilot/selfdrive/ui/mici/onroad/model_renderer.py](openpilot/selfdrive/ui/mici/onroad/model_renderer.py)
- [openpilot/selfdrive/ui/onroad/model_renderer.py](openpilot/selfdrive/ui/onroad/model_renderer.py)
- [openpilot/tools/replay/lib/ui_helpers.py](openpilot/tools/replay/lib/ui_helpers.py)

</details>



The Planning and Localization stack in openpilot determines the vehicle's precise state in the world and computes optimal trajectories for longitudinal (acceleration/braking) and lateral (steering) control. This subsystem bridges raw perception inputs (vision, radar, IMU, GPS) with the vehicle control and actuation layer.

---

## 1. Planning System (`plannerd`)

The `plannerd` daemon serves as the central orchestration point for high-level driving logic, managing longitudinal trajectory generation, safety features like Lane Departure Warning (LDW), and driver assistance telemetry [openpilot/selfdrive/controls/plannerd.py:11-37]().

### Longitudinal Planning
The `LongitudinalPlanner` class computes desired acceleration and velocity profiles using Model Predictive Control (MPC) combined with end-to-end vision predictions and cruise control limits [openpilot/selfdrive/controls/lib/longitudinal_planner.py:56-149]().

* **Data Sources**: Subscribes to `modelV2`, `radarState`, `carState`, `controlsState`, `selfdriveState`, and `vehicleParameters` via `SubMaster` [openpilot/selfdrive/controls/plannerd.py:22-23]().
* **MPC Integration**: Instantiates `LongitudinalMpc` to solve optimal trajectory problems across a multi-second prediction horizon [openpilot/selfdrive/controls/lib/longitudinal_planner.py:59-114]().
* **Turn Limiting**: Dynamically constrains longitudinal acceleration during sharp turns based on lateral acceleration limits to prevent over-acceleration [openpilot/selfdrive/controls/lib/longitudinal_planner.py:36-43]().
* **Experimental Mode (E2E)**: Blends vision-model predicted desired accelerations with classical MPC solutions when experimental mode is enabled [openpilot/selfdrive/controls/lib/longitudinal_planner.py:130-144]().
* **Personality Modes**: Adjusts time-gap follow distances (`T_FOLLOW`) and jerk limits based on driver personality settings (Relaxed, Standard, Aggressive) [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:60-79]().
* **Coast Acceleration**: Computes natural coasting acceleration based on vehicle pitch to refine throttle response [openpilot/selfdrive/controls/lib/longitudinal_planner.py:33-34]().

### Lane Departure Warning (LDW)
`plannerd` runs `LaneDepartureWarning` to monitor the vehicle's position relative to detected lane boundaries, triggering warnings when an un-signaled lane departure is imminent [openpilot/selfdrive/controls/plannerd.py:19-36]().

Sources: [openpilot/selfdrive/controls/plannerd.py:1-40](), [openpilot/selfdrive/controls/lib/longitudinal_planner.py:56-149](), [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:60-79]()

---

## 2. Longitudinal MPC (`long_mpc`)

Longitudinal trajectory optimization is solved via `acados` using a non-linear least squares formulation [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:120-198]().

### State, Controls, and Cost Functions
* **State Vector ($x$)**: `[x_ego, v_ego, a_ego]` representing ego position, velocity, and acceleration [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:91-93]().
* **Control Input ($u$)**: `[j_ego]` representing ego jerk [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:96-97]().
* **QP Solver**: Uses HPIPM in `SPEED_ABS` mode with `SQP_RTI` to ensure bounded, deterministic execution time critical for real-time control [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:45](), [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:193-198]().

| Parameter | Role |
| :--- | :--- |
| `T_IDXS` | Non-uniform time steps over the 10-second prediction horizon [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:49-53]() |
| `T_FOLLOW` | Desired time gap to lead vehicle based on selected personality [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:71-79]() |
| `DANGER_ZONE_COST` | Penalty cost for entering unsafe distance buffers behind lead vehicles [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:41]() |
| `A_CHANGE_COST` | Cost penalty on rapid acceleration changes to guarantee smoothness [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:40]() |

Sources: [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:40-97](), [openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py:193-198]()

---

## 3. Localization and Parameter Learning

Localization and parameter learning fuse IMU, CAN vehicle state, and camera odometry across specialized daemons.

### Vehicle Parameter Learning (`paramsd`)
`paramsd` executes `VehicleParamsLearner` using `CarKalman` to estimate physical vehicle characteristics dynamically during operation [openpilot/selfdrive/locationd/paramsd.py:28-62]().
* **States Estimated**: `STEER_RATIO`, `STIFFNESS`, `ANGLE_OFFSET`, and `ROAD_ROLL` [openpilot/selfdrive/locationd/paramsd.py:33-35]().
* **Inputs**: Consumes `deviceMotion` (IMU), `extrinsicsCalibration`, and `carState` (CAN) [openpilot/selfdrive/locationd/paramsd.py:68-120]().

### Pose Estimation (`locationd`)
`locationd` runs `LocationEstimator` with `PoseKalman` (Extended Kalman Filter), fusing phone IMU measurements (`accelerometer`, `gyroscope`), camera odometry (`cameraOdometry`), and vehicle speed (`carState`) to estimate global orientation, velocity, and sensor biases [openpilot/selfdrive/locationd/locationd.py:54-150](), [openpilot/selfdrive/locationd/models/pose_kf.py:20-58]().

Sources: [openpilot/selfdrive/locationd/paramsd.py:28-120](), [openpilot/selfdrive/locationd/locationd.py:54-150](), [openpilot/selfdrive/locationd/models/pose_kf.py:20-58]()

---

## 4. Radar Processing (`radard`)

`radard` manages physical radar tracks and combines them with vision model outputs to build unified lead states [openpilot/selfdrive/controls/radard.py:179-185]().

* **Lead Matching**: Matches vision leads (`modelV2`) to physical radar tracks using Laplacian probability density functions across distance, lateral offset, and relative velocity [openpilot/selfdrive/controls/radard.py:113-134]().
* **Kalman Filtering**: Tracks are filtered using a 1D Kalman filter (`KF1D`) to smooth lead velocity and acceleration estimations (`vLeadK`, `aLeadK`) [openpilot/selfdrive/controls/radard.py:51-73]().
* **Low Speed Override**: Implements safety logic to detect stationary or low-speed lead objects even without vision confirmation [openpilot/selfdrive/controls/radard.py:98-101]().

Sources: [openpilot/selfdrive/controls/radard.py:51-185]()

---

## 5. System Architecture and Data Flow

```mermaid
graph TD
    subgraph "Perception"
        Model["modelV2"]
        Radar["radarState"]
        Motion["deviceMotion"]
        Car["carState"]
    end

    subgraph "Localization"
        Loc["locationd (PoseKalman)"]
        Params["paramsd (CarKalman)"]
        RadarD["radard (RadarD)"]
    end

    subgraph "Planning"
        PlannerD["plannerd"]
        LongPlan["LongitudinalPlanner"]
        Mpc["LongitudinalMpc (acados)"]
    end

    Model --> RadarD
    Radar --> RadarD
    Motion --> Loc
    Car --> Loc
    Motion --> Params
    Car --> Params
    
    RadarD --> LongPlan
    Model --> LongPlan
    Car --> LongPlan
    
    LongPlan --> Mpc
    Mpc --> Output["longitudinalPlan"]

    style PlannerD stroke-width:2px
    style Mpc stroke-width:2px
    style Loc stroke-width:2px
```
Sources: [openpilot/selfdrive/controls/plannerd.py:21-36](), [openpilot/selfdrive/locationd/locationd.py:100-150](), [openpilot/selfdrive/locationd/paramsd.py:67-120](), [openpilot/selfdrive/controls/radard.py:153-176]()

---

# Page: Hardware Components

# Hardware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/services.py](openpilot/cereal/services.py)
- [openpilot/common/hardware/__init__.py](openpilot/common/hardware/__init__.py)
- [openpilot/common/hardware/base.h](openpilot/common/hardware/base.h)
- [openpilot/common/hardware/comma/hardware.h](openpilot/common/hardware/comma/hardware.h)
- [openpilot/common/hardware/comma/hardware.py](openpilot/common/hardware/comma/hardware.py)
- [openpilot/common/hardware/comma/tests/test_amplifier.py](openpilot/common/hardware/comma/tests/test_amplifier.py)
- [openpilot/common/hardware/hw.h](openpilot/common/hardware/hw.h)
- [openpilot/common/hardware/usb.py](openpilot/common/hardware/usb.py)
- [openpilot/system/hardware/chestnut/firmware_wrapped.bin](openpilot/system/hardware/chestnut/firmware_wrapped.bin)
- [openpilot/system/hardware/chestnut/flash.py](openpilot/system/hardware/chestnut/flash.py)
- [openpilot/system/hardware/chestnut/monitoring.py](openpilot/system/hardware/chestnut/monitoring.py)
- [openpilot/system/hardware/chestnut/status.py](openpilot/system/hardware/chestnut/status.py)
- [openpilot/system/hardware/hardwared.py](openpilot/system/hardware/hardwared.py)
- [openpilot/system/loggerd/logger.cc](openpilot/system/loggerd/logger.cc)
- [openpilot/system/loggerd/logger.h](openpilot/system/loggerd/logger.h)

</details>



This page provides an overview of the physical hardware layer in openpilot, including the comma device line (comma 3, 3X, and 4), camera systems, the Panda CAN gateway, sensor suites, power/thermal management, and the AGNOS operating system. The hardware abstraction layer allows openpilot to run across different platforms while presenting a consistent interface for high-level daemons.

## Hardware Platform Architecture

The openpilot hardware platform consists of a Qualcomm System on a Chip (SoC) interfacing with vehicle buses, external accelerators, and specialized sensors. System management is handled via the `HardwareBase` abstract class [openpilot/common/hardware/base.py:10-25](), with platform-specific implementations like `HardwareComma` for comma devices [openpilot/common/hardware/comma/hardware.py:60-70]() and `Pc` for development environments.

The codebase supports several device codenames representing physical products:
*   **tici**: comma three
*   **tizi**: comma 3X
*   **mici**: comma four [openpilot/common/hardware/comma/hardware.py:63-65]()

### Hardware Interface to Code Entity Mapping

The following diagram maps physical hardware components to the specific Python and C++ classes that manage them.

```mermaid
graph TD
    subgraph "Hardware Abstraction [Code Space]"
        HB["HardwareBase (ABC)"]
        HC_PY["HardwareComma openpilot/common/hardware/comma/hardware.py"]
        HC_H["HardwareComma openpilot/common/hardware/comma/hardware.h"]
        HD_PY["hardwared.py openpilot/system/hardware/hardwared.py"]
    end

    subgraph "Physical Components [Hardware Space]"
        MODEM["Qualcomm Modem"]
        AMP["Speaker Amplifier"]
        THERMAL["Thermal Zones & HWMON"]
        CHESTNUT["ASM2464 Chestnut PCIe Bridge"]
        USB_BUS["USB Topology openpilot/common/hardware/usb.py"]
    end

    HB -- "Defines Interface" --> HC_PY
    HC_PY -- "get_modem_state()" --> MODEM
    HC_PY -- "amplifier property" --> AMP
    HC_H -- "get_voltage() /sys/class/hwmon" --> THERMAL
    
    HD_PY -- "manages" --> HC_PY
    HD_PY -- "Chestnut.flash()" --> CHESTNUT
    HD_PY -- "get_usb_topology()" --> USB_BUS
```

**Sources:** [openpilot/common/hardware/comma/hardware.py:60-82](), [openpilot/system/hardware/hardwared.py:40-85](), [openpilot/common/hardware/usb.py:12-23]()

### Device Specifications and Types

The hardware layer detects the specific device variant by reading the device tree model from `/sys/firmware/devicetree/base/model` [openpilot/common/hardware/comma/hardware.py:34-38]().

| Component | Specification | Purpose |
|-----------|--------------|---------|
| **SoC** | Qualcomm Snapdragon | Main processor running AGNOS and openpilot daemons. |
| **Network** | `wpa_supplicant` / Modem | Manages WiFi, Ethernet, and cellular connectivity [openpilot/common/hardware/comma/hardware.py:122-143](). |
| **Audio** | `Amplifier` Class | Controls audio routing and alerts (disabled on `mici` hardware) [openpilot/common/hardware/comma/hardware.py:73-75](). |
| **PCIe Bridge** | `Chestnut` (ASM2464) | External AMD GPU module managed by `hardwared` and `chestnut_state_thread` [openpilot/system/hardware/hardwared.py:43-84](), [openpilot/system/hardware/chestnut/monitoring.py:26-53](). |
| **Power/Thermal** | `ThermalBand` | Logic in `hardwared` defining `ok`, `overheated`, and `critical` thermal thresholds [openpilot/system/hardware/hardwared.py:92-106](). |

**Sources:** [openpilot/common/hardware/comma/hardware.py:34-143](), [openpilot/system/hardware/hardwared.py:86-107](), [openpilot/common/hardware/usb.py:4-10]()

---

## 3.1. Camera System

openpilot utilizes a multi-camera setup for road sensing and driver monitoring. Infrared (IR) LEDs provide driver monitoring illumination in low-light conditions, managed via sysfs brightness nodes through `set_ir_power` [openpilot/common/hardware/comma/hardware.py:110-120]().

For detailed information on the Spectra ISP pipeline, sensor drivers (OS04C10, OX03C10), VisionIPC frame distribution, and video encoding in `loggerd`, see [Camera System](#3.1).

**Sources:** [openpilot/common/hardware/comma/hardware.py:110-120]()

---

## 3.2. Hardware Communication and Panda

The Panda is the safety-critical microcontroller gateway between the SoC and the vehicle's CAN networks. Communication is handled via the `pandad` daemon, using USB/SPI protocols and Cap'n Proto serialization.

For detailed information on the Panda firmware, USB protocol, flashing utilities, and Cython bindings, see [Hardware Communication and Panda](#3.2).

**Sources:** [openpilot/system/manager/process_config.py:105-105]()

---

## 3.3. Firmware and System Updates

AGNOS is the custom Ubuntu-based operating system powering comma devices. It relies on an A/B partition redundancy scheme managed via `agnos.py` and manifest files to ensure safe over-the-air (OTA) updates.

For detailed information on the partition layout, `agnos.json` configurations, update daemons, and recovery mechanisms, see [Firmware and System Updates](#3.3).

**Sources:** [openpilot/system/hardware/tici/agnos.json:1-84]()

---

## 3.4. Sensors and GPS

The hardware suite includes an onboard IMU (gyroscope and accelerometer) managed by `sensord`, alongside GNSS sub-systems (`ubloxd`, `pigeond`, or `qcomgpsd`) for precise positioning and location fusion.

### Sensor Data Flow

The following diagram illustrates the path from physical sensors to openpilot messaging services.

```mermaid
graph LR
    subgraph "Hardware [Device Space]"
        MODEM_HW["Qualcomm Modem"]
        IMU_HW["I2C/SPI IMU"]
        UBLOX_HW["Ublox GNSS"]
        INPUT_HW["/dev/input/ (Touch)"]
    end

    subgraph "Daemons [Software Space]"
        QGPSD["qcomgpsd"]
        UBLOXD["ubloxd"]
        SENSORD["sensord"]
        HARDWARED["hardwared openpilot/system/hardware/hardwared.py"]
    end

    subgraph "Messaging [cereal Space]"
        GPS_MSG["gpsLocationExternal"]
        IMU_MSG["sensorEvents"]
        TOUCH_MSG["touch openpilot/cereal/services.py"]
    end
    
    MODEM_HW -- "Raw Data" --> QGPSD
    UBLOX_HW -- "Raw Data" --> UBLOXD
    IMU_HW -- "Raw Data" --> SENSORD
    INPUT_HW -- "Read Events" --> HARDWARED
    
    QGPSD --> GPS_MSG
    UBLOXD --> GPS_MSG
    SENSORD --> IMU_MSG
    HARDWARED -- "touch_thread" --> TOUCH_MSG
```

For detailed information on sensor stacks, IMU calibration, and GPS fusion, see [Sensors and GPS](#3.4).

**Sources:** [openpilot/system/manager/process_config.py:91-109](), [openpilot/system/hardware/hardwared.py:118-151](), [openpilot/cereal/services.py:24-30]()

---

## 3.5. Power, Thermal and Chestnut eGPU Hardware

`hardwared` governs system power, thermal bands, fan controls, and external hardware modules. For devices equipped with the Chestnut external AMD GPU module (ASM2464 bridge), `hardwared` and its sub-modules (`Chestnut`, `ChestnutStatus`, and `chestnut_state_thread`) monitor PCIe link health, power supply faults, and GPU temperatures [openpilot/system/hardware/hardwared.py:43-84](), [openpilot/system/hardware/chestnut/status.py:14-96](), [openpilot/system/hardware/chestnut/monitoring.py:26-53]().

For detailed information on thermal configurations, power monitoring, amplifier initialization, and Chestnut firmware flashing/monitoring scripts, see [Power, Thermal and Chestnut eGPU Hardware](#3.5).

**Sources:** [openpilot/system/hardware/hardwared.py:43-107](), [openpilot/system/hardware/chestnut/status.py:14-96](), [openpilot/system/hardware/chestnut/monitoring.py:26-53]()

---

## Child Pages
*   [Camera System](#3.1) — ISP processing, sensor drivers, and VisionIPC frame distribution.
*   [Hardware Communication and Panda](#3.2) — CAN interface, Panda firmware, and transport protocols.
*   [Firmware and System Updates](#3.3) — AGNOS operating system and A/B partition updates.
*   [Sensors and GPS](#3.4) — IMU stack, positioning, and GNSS daemons.
*   [Power, Thermal and Chestnut eGPU Hardware](#3.5) — Thermal management, power monitoring, and external GPU modules.

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/system/camerad/cameras/spectra.cc](openpilot/system/camerad/cameras/spectra.cc)
- [openpilot/system/camerad/cameras/spectra.h](openpilot/system/camerad/cameras/spectra.h)
- [openpilot/system/loggerd/SConscript](openpilot/system/loggerd/SConscript)
- [openpilot/system/loggerd/clip_encoder.cc](openpilot/system/loggerd/clip_encoder.cc)
- [openpilot/system/loggerd/clip_encoder.h](openpilot/system/loggerd/clip_encoder.h)
- [openpilot/system/loggerd/encoder/jpeg_encoder.cc](openpilot/system/loggerd/encoder/jpeg_encoder.cc)
- [openpilot/system/loggerd/encoder/jpeg_encoder.h](openpilot/system/loggerd/encoder/jpeg_encoder.h)
- [openpilot/system/loggerd/encoder/v4l_decoder.cc](openpilot/system/loggerd/encoder/v4l_decoder.cc)
- [openpilot/system/loggerd/encoder/v4l_decoder.h](openpilot/system/loggerd/encoder/v4l_decoder.h)
- [openpilot/system/loggerd/encoder/v4l_encoder.cc](openpilot/system/loggerd/encoder/v4l_encoder.cc)
- [openpilot/system/loggerd/encoder/v4l_encoder.h](openpilot/system/loggerd/encoder/v4l_encoder.h)
- [openpilot/system/loggerd/encoderd.cc](openpilot/system/loggerd/encoderd.cc)
- [openpilot/system/loggerd/loggerd.h](openpilot/system/loggerd/loggerd.h)
- [openpilot/system/loggerd/video_writer.cc](openpilot/system/loggerd/video_writer.cc)

</details>



## Purpose and Scope

The Camera System provides the hardware interface layer for image acquisition on Qualcomm platforms (such as TICI/TIZI devices). It manages three cameras (road, wide road, and driver), interfaces with the Qualcomm Spectra ISP (Image Signal Processor), performs auto-exposure control, and distributes processed frames to downstream components via shared memory IPC. Additionally, the system encompasses video encoding pipelines in `encoderd` and `loggerd` utilizing hardware-accelerated V4L2 encoders (`V4LEncoder`), FFmpeg, and JPEG thumbnail generation.

## System Architecture

The camera system operates via the `camerad` daemon managing physical camera hardware and streaming frames over VisionIPC, while `encoderd` consumes these streams to produce compressed H.265/H.264 recordings and live streams.

### High-Level Architecture and Data Flow

```mermaid
graph TB
    subgraph "Hardware Layer"
        OS_WIDE["OS04C10 Sensor<br/>(Wide Road)"]
        OX_ROAD["OX03C10 Sensor<br/>(Road)"]
        OS_CABIN["OS04C10 Sensor<br/>(Driver)"]
    end
    
    subgraph "Kernel Drivers (V4L2)"
        V4L2["V4L2 Request Manager<br/>/dev/v4l/by-path/.../video-index0"]
        CAM_SYNC["cam_sync<br/>/dev/v4l/by-path/.../cam_sync"]
        ISP_DRV["ISP/IFE Driver<br/>cam-isp"]
        ICP_DRV["ICP/BPS Driver<br/>cam-icp"]
    end
    
    subgraph "camerad Process"
        MASTER["SpectraMaster<br/>init(), video0_fd, isp_fd, icp_fd"]
        SPEC_CAM["SpectraCamera<br/>camera_open(), config_ife(), enqueue_frame()"]
        BUF["CameraBuf<br/>camera_bufs_raw"]
    end
    
    subgraph "IPC Layer"
        VIPC["VisionIpcServer<br/>create_buffers()"]
    end
    
    subgraph "loggerd / encoderd Process"
        ED["encoderd<br/>encoder_thread()"]
        V4LE["V4LEncoder<br/>V4LEncoder::dequeue_handler()"]
        VW["VideoWriter<br/>VideoWriter::write()"]
    end
    
    OS_WIDE --> V4L2
    OX_ROAD --> V4L2
    OS_CABIN --> V4L2
    V4L2 --> MASTER
    CAM_SYNC --> MASTER
    ISP_DRV --> MASTER
    ICP_DRV --> MASTER
    
    MASTER --> SPEC_CAM
    SPEC_CAM --> BUF
    BUF --> VIPC
    VIPC --> ED
    ED --> V4LE
    V4LE --> VW
```

Sources: `[system/camerad/cameras/spectra.cc:177-231]()`, `[system/camerad/cameras/spectra.h:84-215]()`, `[system/loggerd/encoder/v4l_encoder.cc:27-153]()`, `[system/loggerd/encoderd.cc:68-151]()`

### Main Event Loop

The `camerad` execution thread initializes hardware managers and processes V4L2 camera events synchronously.

```mermaid
graph TB
    START["camerad_thread()"] --> INIT_MASTER["SpectraMaster::init()"]
    INIT_MASTER --> INIT_CAMS["SpectraCamera::camera_open()"]
    INIT_CAMS --> POLL["poll() on video0_fd"]
    POLL --> DQEVENT["VIDIOC_DQEVENT"]
    DQEVENT --> HANDLE_EVENT["SpectraCamera::handle_camera_event()"]
    HANDLE_EVENT --> POLL
```

Sources: `[system/camerad/cameras/spectra.cc:177-231]()`, `[system/camerad/cameras/spectra.h:139-141]()`

## Hardware Interface Layer

### SpectraMaster: Shared Resource Manager

The `SpectraMaster` class manages shared device handles and queries MMU capabilities across all camera subsystems.

- **video0_fd**: Opened via `/dev/v4l/by-path/platform-soc:qcom_cam-req-mgr-video-index0` to manage request coordination `[system/camerad/cameras/spectra.cc:180-182]()`.
- **cam_sync_fd**: Opened via `/dev/v4l/by-path/platform-cam_sync-video-index0` for synchronization primitives `[system/camerad/cameras/spectra.cc:185-187]()`.
- **isp_fd / icp_fd**: Opened for Image Signal Processor and Image Computation Processor subdevices `[system/camerad/cameras/spectra.cc:190-196]()`.
- **IOMMU Queries**: Queries ISP capabilities to retrieve device and CDM IOMMU handles `[system/camerad/cameras/spectra.cc:200-208]()`.

Sources: `[system/camerad/cameras/spectra.cc:177-231]`, `[system/camerad/cameras/spectra.h:84-96]()`

### MemoryManager: Buffer Allocation

The `MemoryManager` class caches buffer allocations using `alloc_w_mmu_hdl()` to map shared memory backed by IOMMU handles `[system/camerad/cameras/spectra.cc:137-151]()`. Cached allocations are reused and properly freed upon destruction `[system/camerad/cameras/spectra.cc:153-173]()`.

Sources: `[system/camerad/cameras/spectra.cc:137-173]`, `[system/camerad/cameras/spectra.h:64-82]()`

### V4L2 Interface Helpers

| Function | Purpose | File:Lines |
|----------|---------|------------|
| `do_cam_control()` | Executes `VIDIOC_CAM_CONTROL` ioctl requests | `[system/camerad/cameras/spectra.cc:25-42]()` |
| `do_sync_control()` | Executes `CAM_PRIVATE_IOCTL_CMD` for sync objects | `[system/camerad/cameras/spectra.cc:44-62]()` |
| `device_acquire()` | Acquires device resources via `CAM_ACQUIRE_DEV` | `[system/camerad/cameras/spectra.cc:64-73]()` |
| `device_config()` | Configures hardware modules via `CAM_CONFIG_DEV` | `[system/camerad/cameras/spectra.cc:75-82]()` |
| `device_control()` | Controls device start, stop, and release states | `[system/camerad/cameras/spectra.cc:84-88]()` |

Sources: `[system/camerad/cameras/spectra.cc:25-88]()`

## Per-Camera Management

### SpectraCamera: Lifecycle and Configuration

Each `SpectraCamera` instance manages initialization, configuration, and frame acquisition for an individual sensor.

- **`camera_open()`**: Executes the sensor probe, ISP/ICP/CSIPHY configuration, and device linking sequence `[system/camerad/cameras/spectra.cc:277-470]()`.
- **`handle_camera_event()`**: Processes request manager events and dispatches completed frames `[system/camerad/cameras/spectra.h:140]()`.
- **`enqueue_frame()`**: Submits new processing requests to the V4L2 request manager pipeline `[system/camerad/cameras/spectra.h:147]()`.

Sources: `[system/camerad/cameras/spectra.cc:277-470]`, `[system/camerad/cameras/spectra.h:134-215]()`

## ISP and BPS Pipelines

### IFE Configuration

The Image Front End (IFE) configures real-time hardware blocks for linearization, lens shading correction (vignetting), and demosaicing `[system/camerad/cameras/spectra.cc:702-760]()`. Buffer allocation and command packets are structured using `SpectraBuf` instances `[system/camerad/cameras/spectra.h:98-132]()`.

Sources: `[system/camerad/cameras/spectra.cc:702-760]()`

### BPS Configuration

The Bayer Processing Segment (BPS) pipeline handles offline Bayer processing (utilized primarily for the cabin camera) using Camera Data Manager (CDM) programs and lookup tables `[system/camerad/cameras/spectra.cc:472-700]()`.

Sources: `[system/camerad/cameras/spectra.cc:472-700]()`

## Sensor Drivers and Auto-Exposure

### Sensor Information

Sensors inherit from `SensorInfo`, defining register maps, I2C sequences, and timing requirements.

| Sensor | Target Stream | Resolution | Bayer Pattern |
|--------|--------------|------------|---------------|
| `OS04C10` | Wide / Cabin | 2688×1520 | `CAM_ISP_PATTERN_BAYER_BGBGBG` |
| `OX03C10` | Road | 1928×1208 | `CAM_ISP_PATTERN_BAYER_GRGRGR` |

Sources: `[system/camerad/sensors/sensor.h:18-88]`, `[system/camerad/cameras/spectra.h:167-167]()`

## VisionIPC Frame Distribution

Frames captured by `camerad` are pushed into shared memory via `VisionIpcServer` instances associated with specific stream types (`VISION_STREAM_NARROW_ROAD`, `VISION_STREAM_WIDE_ROAD`, `VISION_STREAM_CABIN`) `[system/loggerd/loggerd.h:162-178]()`. Downstream consumers like `modeld` and `encoderd` connect to these servers to read frames with zero-copy overhead.

Sources: `[system/loggerd/encoderd.cc:73-74]`, `[system/loggerd/loggerd.h:162-178]()`

## Video Encoding in loggerd

The `encoderd` daemon and `loggerd` infrastructure consume VisionIPC frames and encode them into HEVC/H.264 files and thumbnails.

```mermaid
graph TB
    subgraph "VisionIPC Client"
    VIPC_CLI["VisionIpcClient::recv()"]
    end
    
    subgraph "encoderd Threads"
    ENC_THREAD["encoder_thread()"]
    SYNC["sync_encoders()"]
    end
    
    subgraph "V4L2 Encoder (QCOM hardware)"
    V4LE["V4LEncoder::encode_frame()"]
    DQ["V4LEncoder::dequeue_handler()"]
    end
    
    subgraph "Output Sinks"
    VW["VideoWriter::write()"]
    JPEG["JpegEncoder::pushThumbnail()"]
    end
    
    VIPC_CLI --> ENC_THREAD
    ENC_THREAD --> SYNC
    SYNC --> V4LE
    V4LE --> DQ
    DQ --> VW
    ENC_THREAD --> JPEG
```

Sources: `[system/loggerd/encoder/v4l_encoder.cc:27-153]`, `[system/loggerd/encoderd.cc:68-151]`, `[system/loggerd/encoder/jpeg_encoder.cc:52-62]`

### Key Encoding Classes and Functions

- **`V4LEncoder`**: Manages hardware-accelerated V4L2 video encoding (`msm_vidc`) for Qualcomm ARM64 platforms. Handles input queueing via `VIDIOC_QBUF` and output dequeueing via `VIDIOC_DQBUF` `[system/loggerd/encoder/v4l_encoder.cc:27-62]()`.
- **`VideoWriter`**: Writes encoded video packets to disk, supporting raw stream output and MP4/Matroska remuxing via FFmpeg libraries `[system/loggerd/video_writer.cc:7-50]()`.
- **`JpegEncoder`**: Generates low-resolution MJPEG thumbnails from input YUV frames at periodic intervals for logging and UI previews `[system/loggerd/encoder/jpeg_encoder.cc:52-88]()`.
- **`encoder_thread()`**: Coordinates frame reception across camera streams, synchronizes initial start frames, handles segment rotation every 60 seconds, and drives frame encoding `[system/loggerd/encoderd.cc:68-151]()`.

Sources: `[system/loggerd/encoder/v4l_encoder.cc:27-169]`, `[system/loggerd/encoderd.cc:68-151]`, `[system/loggerd/video_writer.cc:7-50]`, `[system/loggerd/encoder/jpeg_encoder.cc:11-44]()`

---

# Page: Hardware Communication and Panda

# Hardware Communication and Panda

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/selfdrive/pandad/pandad.cc](openpilot/selfdrive/pandad/pandad.cc)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)
- [pyproject.toml](pyproject.toml)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the Panda hardware interface and the `pandad` daemon (`openpilot/selfdrive/pandad/pandad.cc`), which serves as the low-level CAN communication gateway between openpilot and the vehicle's hardware [openpilot/selfdrive/pandad/pandad.cc:1-19](). The Panda acts as the primary physical interface, translating CAN bus communication over USB or SPI (on comma hardware) and enforcing safety rules in firmware.

For information about the vehicle interface abstraction layer, see [Vehicle Interface System (2.3)](). For the serialization format used in these messages, see [Messaging and Data Systems (2.5)]().

Sources: [openpilot/selfdrive/pandad/pandad.cc:1-19]()

---

## The `pandad` Daemon

`pandad` is the background process responsible for managing the connection to Panda hardware. It handles hardware initialization, firmware validation, and high-speed multiplexing of CAN messages between the Panda and the rest of the openpilot system via cereal messaging.

### Initialization and Connection

The daemon manages connection lifecycles via the `connect()` function in `pandad.cc`:

- **Firmware Validation**: The connection routine verifies whether the connected Panda is up-to-date using `panda->up_to_date()`. If out of date, it throws a runtime error prompting an update [openpilot/selfdrive/pandad/pandad.cc:52-54]().
- **Loopback & Configuration**: Supports loopback mode via the `BOARDD_LOOPBACK` environment variable and auto-configures CAN-FD across all channels (`PANDA_CAN_CNT`) [openpilot/selfdrive/pandad/pandad.cc:43-50]().
- **Daemon Launch**: Once the hardware is ready, the system spawns the main threads for handling transmission and reception [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:27-28]().

### Process Architecture and Threads

The `pandad` process utilizes a multi-threaded architecture to ensure low-latency communication:

1. **Main Thread**: Manages the `Panda` object, handles peripheral state polling, and executes the CAN receive loop (`can_recv()`) [openpilot/selfdrive/pandad/pandad.cc:89-106]().
2. **Send Thread (`can_send_thread`)**: Subscribes to the `sendcan` cereal socket, parses incoming `cereal::Event` messages using Cap'n Proto readers (`capnp::FlatArrayMessageReader`), and pushes them to the Panda [openpilot/selfdrive/pandad/pandad.cc:59-87](). Messages older than 1 second are dropped to prevent stale actuation commands [openpilot/selfdrive/pandad/pandad.cc:78-85]().

**pandad Data Flow and Code Entity Map**
```mermaid
graph TD
    subgraph "openpilot Processes"
        Card["card / controlsd"]
        SendcanSoc["sendcan Socket"]
        CanSoc["can Socket"]
    end

    subgraph "pandad Daemon [openpilot/selfdrive/pandad/pandad.cc]"
        SendThread["can_send_thread()"]
        RecvLoop["can_recv()"]
        PandaClass["Panda Class"]
    end

    subgraph "Hardware Interface"
        SpiHandle["PandaSpiHandle / USB"]
        SpiDev["/dev/spidev"]
    end

    Card -->|Publish| SendcanSoc
    SendcanSoc -->|Subscribe| SendThread
    SendThread -->|bulk_write| PandaClass
    PandaClass -->|spi_transfer| SpiHandle
    SpiHandle -->|ioctl| SpiDev

    SpiDev -->|Interrupt/Read| SpiHandle
    SpiHandle -->|bulk_read| PandaClass
    PandaClass -->|unpack_can_buffer| RecvLoop
    RecvLoop -->|Publish| CanSoc
    CanSoc -->|Subscribe| Card
```
Sources: [openpilot/selfdrive/pandad/pandad.cc:26-106](), [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:27-32]()

---

## USB and SPI Protocol

Communication with the Panda hardware occurs over USB (for development kits or external setups) or SPI (on integrated comma hardware via `PandaSpiHandle`).

- **Transport Abstraction**: The `Panda` class abstracts transport differences, allowing upper layers to interact identically regardless of whether USB endpoints or SPI device files (`/dev/spidev`) are utilized.
- **Health and Peripheral Monitoring**: The daemon periodically queries health packets (`health_t`) and CAN health statistics (`can_health_t`), translating them into structured cereal states such as `cereal::PandaState` and `cereal::PandaState::PandaCanState` [openpilot/selfdrive/pandad/pandad.cc:108-162]().

Sources: [openpilot/selfdrive/pandad/pandad.cc:108-180]()

---

## CAN Serialization and Cap'n Proto

Panda uses a packed binary layout for CAN frames over the wire, which `pandad` serializes into openpilot's Cap'n Proto messaging schema (`cereal/car.capnp`).

- **Transmission (`can_send`)**: Outbound `sendcan` messages contain arrays of CAN frames that are dispatched directly to the hardware buffer [openpilot/selfdrive/pandad/pandad.cc:79-82]().
- **Reception (`can_receive`)**: Inbound raw CAN buffers are unpacked into `can_frame` vectors, converted into `cereal::Event` messages containing `canData` entries (with fields like `address`, `dat`, and `src`), and published to the `can` socket [openpilot/selfdrive/pandad/pandad.cc:89-105]().

| Field | Description | Code Mapping |
| :--- | :--- | :--- |
| `src` | The CAN bus index | `canData[i].setSrc(raw_can_data[i].src)` [openpilot/selfdrive/pandad/pandad.cc:102]() |
| `address` | The CAN identifier (standard or extended) | `canData[i].setAddress(raw_can_data[i].address)` [openpilot/selfdrive/pandad/pandad.cc:100]() |
| `dat` | Raw CAN data payload bytes | `canData[i].setDat(...)` [openpilot/selfdrive/pandad/pandad.cc:101]() |

**Panda Hardware Entity Relationship**
```mermaid
classDiagram
    class Panda {
        +can_send(can_data_list)
        +can_receive(out_vec)
        +set_safety_model(model, param)
        +get_state()
    }
    class PandaSpiHandle {
        +bulk_read(endpoint, data, length)
        +bulk_write(endpoint, data, length)
        +control_read(request, p1, p2)
        +control_write(request, p1, p2)
    }
    class pandad {
        +can_send_thread()
        +can_recv()
        +send_panda_states()
    }
    class PandaState {
        +setVoltage()
        +setCurrent()
        +setSafetyModel()
    }
    Panda *-- PandaSpiHandle
    pandad --> Panda : interacts
    pandad --> PandaState : builds and publishes
```
Sources: [openpilot/selfdev/pandad/pandad.cc:59-162](), [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:62-79]()

---

## Firmware Flashing and Management

Panda firmware validation and flashing are managed to ensure safety rules and protocol versions match:

- **Version Checking**: Before starting normal operations, `pandad.py` compares the compiled firmware hash/version stored on the device with the expected binaries included in the repository.
- **Recovery Mode**: If a Panda is detected in DFU mode or bootstub mode, recovery scripts reflash the firmware image onto the STM32 microcontroller.

Sources: [pyproject.toml:78](), [openpilot/selfdrive/pandad/pandad.cc:52-54]()

---

## Python and Cython Bindings

The underlying panda communication driver (`pandacan` submodule, located at root `panda/`) provides Python and Cython bindings (`pandacan`). 

- **Submodule Configuration**: Defined in `pyproject.toml` under `submodules` and `tool.uv.sources`, pointing to the local editable `panda` directory [pyproject.toml:78, 160]().
- **Integration**: These bindings allow Python-based tools (such as Cabana, diagnostics scripts, and calibration tools) to communicate directly with Panda devices via USB or SPI without invoking the C++ daemon.

Sources: [pyproject.toml:78, 160]()

---

## Testing and Validation

The Panda communication stack undergoes rigorous integration and fault-injection testing:

- **SPI Corruption Testing (`TestBoarddSpi`)**: Validates robustness under transmission faults by injecting bit errors (via `SPI_ERR_PROB`) and ensuring `pandad` correctly handles dropped or corrupted frames while maintaining strict message frequency requirements [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:18-111]().
- **Performance Budget**: `pandad` is constrained by strict CPU usage and timing budgets during onroad testing to ensure real-time responsiveness [openpilot/selfdrive/test/test_onroad.py:71-84]().

Sources: [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:18-111](), [openpilot/selfdrive/test/test_onroad.py:71-84]()

---

# Page: Firmware and System Updates

# Firmware and System Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch_env.sh](launch_env.sh)
- [launch_openpilot.sh](launch_openpilot.sh)
- [openpilot/common/hardware/comma/__init__.py](openpilot/common/hardware/comma/__init__.py)
- [openpilot/common/hardware/comma/agnos.json](openpilot/common/hardware/comma/agnos.json)
- [openpilot/common/hardware/comma/agnos.py](openpilot/common/hardware/comma/agnos.py)
- [openpilot/common/hardware/comma/all-partitions.json](openpilot/common/hardware/comma/all-partitions.json)
- [openpilot/common/hardware/comma/amplifier.py](openpilot/common/hardware/comma/amplifier.py)
- [openpilot/common/hardware/comma/updater](openpilot/common/hardware/comma/updater)
- [openpilot/common/linux.py](openpilot/common/linux.py)
- [openpilot/system/hardware/comma/agnos.json](openpilot/system/hardware/comma/agnos.json)
- [openpilot/system/hardware/tici/agnos.json](openpilot/system/hardware/tici/agnos.json)
- [openpilot/system/ui/widgets/mici_keyboard.py](openpilot/system/ui/widgets/mici_keyboard.py)
- [openpilot/system/updated/updated.py](openpilot/system/updated/updated.py)
- [system/hardware/tici/agnos.json](system/hardware/tici/agnos.json)

</details>



## Purpose and Scope

This document describes the AGNOS operating system firmware and the over-the-air (OTA) update mechanism used by openpilot devices (comma 3/3X/4 hardware). It covers the partition layout, A/B update strategy, manifest formats, the `updated` daemon that safely applies software updates using OverlayFS, and low-level firmware flashing via `agnos.py`.

Sources: [launch_env.sh:1-22](), [openpilot/common/hardware/comma/agnos.json:1-84](), [openpilot/system/updated/updated.py:1-30]()

---

## AGNOS Operating System

AGNOS is the custom Linux-based operating system that runs on openpilot hardware. The system is built on top of Qualcomm Snapdragon platforms and provides a robust environment for driving applications.

The AGNOS version is tracked via the `AGNOS_VERSION` environment variable, which is set in `launch_env.sh` [launch_env.sh:18-20](). This version number identifies compatible firmware images and coordinates updates between the operating system and openpilot software.

Sources: [launch_env.sh:18-20](), [openpilot/common/hardware/comma/agnos.json:1-84]()

---

## Partition Layout

The AGNOS partition layout uses a combination of standard Linux partitions and Qualcomm-specific firmware partitions. The complete partition scheme is defined in JSON manifests [openpilot/common/hardware/comma/agnos.json:1-84]().

### Partition Categories

The system partitions fall into several categories defined in the AGNOS manifest [openpilot/common/hardware/comma/agnos.json:1-84]():

#### Bootloader and Firmware Partitions (A/B Enabled)
These partitions contain bootloader components and low-level firmware that support A/B updates [openpilot/common/hardware/comma/agnos.json:2-56]():

| Partition Name | Purpose |
|---------------|---------|
| `xbl` | eXtensible Bootloader - primary bootloader [openpilot/common/hardware/comma/agnos.json:3-12]() |
| `xbl_config` | XBL configuration data [openpilot/common/hardware/comma/agnos.json:14-23]() |
| `abl` | Android Bootloader - secondary bootloader [openpilot/common/hardware/comma/agnos.json:25-34]() |
| `aop` | Always-On Processor firmware [openpilot/common/hardware/comma/agnos.json:36-45]() |
| `devcfg` | Device configuration [openpilot/common/hardware/comma/agnos.json:47-56]() |

#### Main Operating System Partitions (A/B Enabled)
The primary OS components are also redundant [openpilot/common/hardware/comma/agnos.json:58-83]():

| Partition Name | Size (Uncompressed) | Purpose |
|---------------|------|---------|
| `boot` | ~46 MB | Linux kernel and ramdisk [openpilot/common/hardware/comma/agnos.json:58-67]() |
| `system` | ~4.7 GB | Root filesystem (sparse image) [openpilot/common/hardware/comma/agnos.json:69-83]() |

Sources: [openpilot/common/hardware/comma/agnos.json:1-84]()

---

## A/B Update Mechanism and `agnos.py`

AGNOS utilizes an A/B redundancy strategy for all critical system components to ensure that an update failure never leaves the device in an unbootable state. The Python utility `openpilot/common/hardware/comma/agnos.py` implements the partition flashing, verification, and slot-swapping logic.

### Key Functions in `agnos.py`

- `get_target_slot_number()`: Determines the active or target update slot (`_a` or `_b`) using `abctl` [openpilot/common/hardware/comma/agnos.py:94-96]().
- `slot_number_to_suffix(slot_number)`: Maps slot index `0` or `1` to string suffixes `_a` or `_b` [openpilot/common/hardware/comma/agnos.py:99-101]().
- `verify_partition()`: Validates partition contents against expected raw or compressed hashes [openpilot/common/hardware/comma/agnos.py:126-146]().
- `extract_compressed_image()`: Streams `.img.xz` archives via `StreamingDecompressor`, handling un-sparsification for sparse ext4 images before writing to disk [openpilot/common/hardware/comma/agnos.py:18-86, 158-185]().
- `flash_partition()`: Checks if a partition is already flashed, clears hashes if necessary, and executes image extraction [openpilot/common/hardware/comma/agnos.py:187-208]().

Sources: [openpilot/common/hardware/comma/agnos.py:18-216]()

---

## The `updated` Daemon and OverlayFS

The `updated` daemon (`openpilot/system/updated/updated.py`) manages the application of software (openpilot) updates. It uses an OverlayFS mechanism to stage changes without modifying the running system.

### OverlayFS Staging
To apply updates safely while openpilot is running, `updated` creates an OverlayFS mount [openpilot/system/updated/updated.py:126-173]():
- **Lower Layer**: The current `BASEDIR` (read-only).
- **Upper Layer**: `/data/safe_staging/upper` (`OVERLAY_UPPER`).
- **Work Directory**: `/data/safe_staging/metadata` (`OVERLAY_METADATA`).
- **Merged View**: `/data/safe_staging/merged` (`OVERLAY_MERGED`).

This allows `git fetch` and `git reset` to occur in the `OVERLAY_MERGED` directory without affecting active processes running from `BASEDIR`. Once the update is verified, it is finalized by copying the merged view to the `FINALIZED` directory [openpilot/system/updated/updated.py:176-187]().

### Connectivity Limits and Enforcement
Openpilot enforces periodic connectivity checks to ensure safety updates are applied. If the device remains offroad beyond configured thresholds, engagement is blocked:
- **Prompt Threshold**: `HOURS_NO_CONNECTIVITY_PROMPT = 23` hours or `ROUTES_NO_CONNECTIVITY_PROMPT = 80` routes [openpilot/system/updated/updated.py:37-38]().
- **Hard Limit**: `HOURS_NO_CONNECTIVITY_MAX = 27` hours or `ROUTES_NO_CONNECTIVITY_MAX = 84` routes [openpilot/system/updated/updated.py:34-35]().

Sources: [openpilot/system/updated/updated.py:23-45, 126-187]()

---

## System Update Architecture & Data Flow

The following diagrams illustrate the relationship between the high-level update daemon, the boot-time initialization logic, and the code-to-system mapping.

### Diagram: Update System Logic Flow

```mermaid
graph TD
    subgraph "updated Daemon [openpilot/system/updated/updated.py]"
        UD["updated.py"]
        IO["init_overlay()"]
        FU["finalize_update()"]
        WH["WaitTimeHelper"]
    end

    subgraph "Boot Initialization & Flashing"
        AI["agnos_init()"]
        UP["agnos.py"]
    end

    subgraph "External Entities"
        GIT["Git Remote"]
        AZ["Azure CDN agnosupdate"]
    end

    UD -->|"SIGHUP / SIGUSR1"| WH
    WH -->|"Triggers Check/Fetch"| UD
    UD -->|"Mounts OverlayFS"| IO
    IO -->|"Fetches Code"| GIT
    GIT -->|"Writes to"| M["OVERLAY_MERGED"]
    M -->|"Copy to"| FU
    FU -->|"Staged Update"| FIN["FINALIZED (/data/safe_staging/finalized)"]

    AI -->|"Verify Manifest"| UP
    UP -->|"StreamingDecompressor"| AZ
    UP -->|"Flash Partition"| PART["/dev/disk/by-partlabel/*"]
```

Sources: [openpilot/system/updated/updated.py:46-65, 126-198](), [openpilot/common/hardware/comma/agnos.py:18-110, 187-208]()

### Diagram: Code Entity to System Architecture Mapping

This diagram bridges natural language system concepts to exact code identifiers in the codebase.

```mermaid
graph TD
    subgraph CodeSpace["Code Entity Space"]
        AG_PY["openpilot/common/hardware/comma/agnos.py"]
        AG_JSON["openpilot/common/hardware/comma/agnos.json"]
        UPD_PY["openpilot/system/updated/updated.py"]
        STREAM_DEC["StreamingDecompressor"]
        UNSPARSE["unsparsify()"]
        WAIT_HLP["WaitTimeHelper"]
    end

    subgraph SystemSpace["System & Runtime Components"]
        SYS_MANIFEST["AGNOS Partition Manifest"]
        FW_FLASH["Firmware & OS Flasher"]
        OVERLAY_MGR["OverlayFS Manager"]
        SIGNAL_DISPATCH["Signal Dispatcher (SIGHUP/SIGUSR1)"]
    end

    AG_JSON -->|"Defines Partitions"| SYS_MANIFEST
    AG_PY -->|"Implements"| FW_FLASH
    STREAM_DEC -->|"Downloads & Decodes"| FW_FLASH
    UNSPARSE -->|"Parses Android Sparse Format"| FW_FLASH
    UPD_PY -->|"Implements"| OVERLAY_MGR
    WAIT_HLP -->|"Handles IPC Signals"| SIGNAL_DISPATCH
```

Sources: [openpilot/common/hardware/comma/agnos.json:1-84](), [openpilot/common/hardware/comma/agnos.py:18-86, 187-208](), [openpilot/system/updated/updated.py:23-65, 126-187]()

---

# Page: Sensors and GPS

# Sensors and GPS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [openpilot/common/hardware/comma/modem.py](openpilot/common/hardware/comma/modem.py)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/common/serial.py](openpilot/common/serial.py)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/qcomgpsd/modemdiag.py](openpilot/system/qcomgpsd/modemdiag.py)
- [openpilot/system/qcomgpsd/qcomgpsd.py](openpilot/system/qcomgpsd/qcomgpsd.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)
- [openpilot/system/ubloxd/pigeond.py](openpilot/system/ubloxd/pigeond.py)

</details>



The Sensors and GPS subsystem in openpilot is responsible for providing high-frequency Inertial Measurement Unit (IMU) data, ambient audio monitoring, and precise global positioning. This stack translates raw hardware signals from I2C sensors, microphones, and GNSS receivers into standardized messages used by the localization (`locationd`), planning (`plannerd`), and timing (`timed`) systems.

## Sensor Stack (sensord)

The `sensord` daemon manages the IMU hardware, including accelerometers, gyroscopes, and temperature sensors. It ensures that motion data is sampled at precise intervals and published for downstream consumption.

### Implementation and Threading Model
`sensord` operates using a multi-threaded architecture to handle different sensor sampling requirements:
*   **Interrupt Loop:** A high-priority thread that polls a file descriptor for GPIO events. On the comma three/3X/four, it monitors the interrupt line from the LSM6DS3. When an interrupt is detected, it reads the accelerometer and gyroscope data.
*   **Polling Loop:** Used for sensors that do not trigger hardware interrupts, such as the internal temperature sensor.
*   **Real-time Configuration:** The process is configured with real-time priority and pinned to specific CPU cores to minimize latency and jitter. It is budgeted for approximately 13% CPU usage [openpilot/selfdrive/test/test_onroad.py:49]().

### Testing and Validation
The reliability of the sensor stack is verified via `TestSensord`, which ensures:
*   **Sampling Frequency:** The LSM6DS3 measurements (accelerometer and gyroscope) are published at approximately 104Hz [openpilot/system/sensord/tests/test_sensord.py:108-111]().
*   **Timing Accuracy:** The diff between the message `logMonoTime` and the sensor sample timestamp is validated to be small (avg < 4ms) [openpilot/system/sensord/tests/test_sensord.py:123-142]().
*   **Interrupt Management:** The system verifies that interrupts are received after start and cease after the daemon stops using `/proc/interrupts` monitoring [openpilot/system/sensord/tests/test_sensord.py:169-188]().
*   **Sanity Checks:** Sensor values are checked against expected gravity (9.81 m/s²) and noise thresholds [openpilot/system/sensord/tests/test_sensord.py:155-167]().

### Data Flow and Code Entities
The following diagram maps the physical sensor interactions to the Python classes and messaging services.

**Diagram: sensord Internal Architecture**
```mermaid
graph TD
    subgraph "Hardware_I2C" ["Hardware (I2C Bus)"]
        HW_LSM["LSM6DS3_Chip"]
        IRQ_PIN["GPIO_Interrupt"]
    end

    subgraph "sensord_Process" ["openpilot.system.sensord.sensord"]
        direction TB
        subgraph "Threads"
            INT_LOOP["interrupt_loop"]
            POLL_LOOP["polling_loop"]
        end
        
        subgraph "SensorConfig_Entities" ["SensorConfig Entities"]
            ACCEL_CFG["accelerometer_config"]
            GYRO_CFG["gyroscope_config"]
            TEMP_CFG["temperature_config"]
        end
    end

    subgraph "Messaging"
        MS_ACCEL["'accelerometer'"]
        MS_GYRO["'gyroscope'"]
        MS_TEMP["'temperatureSensor'"]
    end

    IRQ_PIN --> INT_LOOP
    INT_LOOP --> ACCEL_CFG
    INT_LOOP --> GYRO_CFG
    POLL_LOOP --> TEMP_CFG
    
    ACCEL_CFG --> MS_ACCEL
    GYRO_CFG --> MS_GYRO
    TEMP_CFG --> MS_TEMP
    
    ACCEL_CFG -.-> HW_LSM
    GYRO_CFG -.-> HW_LSM
    TEMP_CFG -.-> HW_LSM
```
**Sources:** [openpilot/system/sensord/tests/test_sensord.py:17-26](), [openpilot/system/sensord/tests/test_sensord.py:87-115]()

---

## GPS Subsystem

The GPS stack provides absolute positioning and timing. It handles raw GNSS data, precise positioning through ephemeris data, and hardware-level management of the Qualcomm GNSS engine.

### qcomgpsd (Qualcomm GPS)
The `qcomgpsd` daemon interfaces with the Qualcomm Snapdragon GNSS engine via the modem's diagnostic port using the `ModemDiag` class [openpilot/system/qcomgpsd/modemdiag.py:29-32]().
*   **Modem Communication:** Communication occurs over `/dev/ttyUSB0` using HDLC encapsulation with CRC-16/X-25 checksums [openpilot/system/qcomgpsd/modemdiag.py:35-49]().
*   **Initialization:** It uses AT commands via `/dev/modem_at0` to enable the GNSS subsystem and configure logs [openpilot/system/qcomgpsd/modemdiag.py:78-116]().
*   **Data Parsing:** It decapsulates HDLC frames and verifies checksums before processing the payload [openpilot/system/qcomgpsd/modemdiag.py:51-58]().
*   **Resource Management:** It shares the modem serial resources with other system components, necessitating robust error handling for serial exceptions [openpilot/common/esim/lpa.py:192-198]().

### pigeond (u-blox GPS)
For devices using u-blox hardware, `pigeond.py` manages the serial interface over `/dev/ttyHS0` [openpilot/system/ubloxd/pigeond.py:21]().
*   **Baudrate:** It initializes the connection at 9600 baud and ramps up to 460800 baud for high-bandwidth raw data [openpilot/system/ubloxd/pigeond.py:160-168]().
*   **AssistNow:** It can fetch AssistNow ephemeris data from u-blox services or comma's AGPS proxy to accelerate Time-To-First-Fix (TTFF) [openpilot/system/ubloxd/pigeond.py:46-72]().
*   **Almanac Management:** It supports storing and restoring the satellite almanac in flash memory to maintain performance across reboots [openpilot/system/ubloxd/pigeond.py:149-159]().

### eSIM and LPA
Modern comma hardware includes an eSIM managed via the `LPABase` and `AtClient` classes. This system handles the SGP.22 standard for profile management [openpilot/common/esim/lpa.py:1-30]().
*   **AtClient:** Manages the AT command channel, including opening logical channels for the ISD-R (Issuer Security Domain Root) application [openpilot/common/esim/lpa.py:130-217]().
*   **Profile Management:** Supports downloading profiles via QR codes, switching between profiles, and updating nicknames [openpilot/common/esim/esim.py:43-86]().

### GPS Data Flow
**Diagram: GNSS Data and Timing Flow**
```mermaid
graph LR
    subgraph "Hardware"
        MODEM["Qualcomm_Modem_ttyUSB0"]
        UBLOX["u-blox_M8_M9_ttyHS0"]
    end

    subgraph "Daemons"
        QGPSD["qcomgpsd.py"]
        PIGEOND["pigeond.py"]
        TIMED["timed.py"]
    end

    subgraph "Cereal_Messages"
        QGNSS["'qcomGnss'"]
        GLOC["'gpsLocation'"]
        UBLOX_RAW["'ubloxRaw'"]
        GEXT["'gpsLocationExternal'"]
    end

    MODEM -- "ModemDiag_HDLC" --> QGPSD
    QGPSD --> QGNSS
    QGPSD --> GLOC
    UBLOX -- "UBX_Protocol" --> PIGEOND
    PIGEOND --> UBLOX_RAW
    PIGEOND --> GEXT
    
    GLOC --> TIMED
    GEXT --> TIMED
    TIMED -- "system_time_valid" --> OS["Linux_System_Clock"]
```
**Sources:** [openpilot/system/qcomgpsd/modemdiag.py:29-75](), [openpilot/system/ubloxd/pigeond.py:75-109](), [openpilot/common/esim/lpa.py:130-155]()

---

## Audio Monitoring and Feedback

The audio stack consists of `micd` for ambient noise sensing and `soundd` for audible alerts.

### micd (Microphone Daemon)
`micd` samples audio from the device microphones to calculate Sound Pressure Levels (SPL). It is budgeted for 5% CPU usage [openpilot/selfdrive/test/test_onroad.py:65]().

### soundd (Sound Daemon)
`soundd` manages the playback of alerts and dynamically adjusts volume based on ambient noise reported by `micd`. It is budgeted for 3% CPU usage [openpilot/selfdrive/test/test_onroad.py:59]().

---

## Summary of Key Sensor/GPS Files

| File Path | Role |
| :--- | :--- |
| `openpilot/system/sensord/sensord.py` | Main entry point for IMU sensor management |
| `openpilot/system/sensord/tests/test_sensord.py` | Unit tests for IMU timing and sanity [openpilot/system/sensord/tests/test_sensord.py:60]() |
| `openpilot/system/qcomgpsd/modemdiag.py` | Qualcomm Diag protocol and HDLC implementation [openpilot/system/qcomgpsd/modemdiag.py:29]() |
| `openpilot/system/ubloxd/pigeond.py` | Driver for u-blox GNSS hardware [openpilot/system/ubloxd/pigeond.py:75]() |
| `openpilot/common/serial.py` | Wrapper for serial communication [openpilot/common/serial.py:1]() |
| `openpilot/common/esim/lpa.py` | eSIM Local Profile Assistant and AT Client [openpilot/common/esim/lpa.py:130]() |
| `openpilot/common/esim/esim.py` | CLI tool for eSIM management [openpilot/common/esim/esim.py:43]() |

**Sources:** [openpilot/system/sensord/tests/test_sensord.py:1-191](), [openpilot/system/qcomgpsd/modemdiag.py:1-116](), [openpilot/system/ubloxd/pigeond.py:1-192](), [openpilot/common/esim/lpa.py:1-217](), [openpilot/selfdrive/test/test_onroad.py:39-73]()

---

# Page: Power, Thermal and Chestnut eGPU Hardware

# Power, Thermal and Chestnut eGPU Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch_env.sh](launch_env.sh)
- [launch_openpilot.sh](launch_openpilot.sh)
- [openpilot/cereal/services.py](openpilot/cereal/services.py)
- [openpilot/common/hardware/__init__.py](openpilot/common/hardware/__init__.py)
- [openpilot/common/hardware/base.h](openpilot/common/hardware/base.h)
- [openpilot/common/hardware/comma/__init__.py](openpilot/common/hardware/comma/__init__.py)
- [openpilot/common/hardware/comma/agnos.json](openpilot/common/hardware/comma/agnos.json)
- [openpilot/common/hardware/comma/agnos.py](openpilot/common/hardware/comma/agnos.py)
- [openpilot/common/hardware/comma/all-partitions.json](openpilot/common/hardware/comma/all-partitions.json)
- [openpilot/common/hardware/comma/amplifier.py](openpilot/common/hardware/comma/amplifier.py)
- [openpilot/common/hardware/comma/hardware.h](openpilot/common/hardware/comma/hardware.h)
- [openpilot/common/hardware/comma/hardware.py](openpilot/common/hardware/comma/hardware.py)
- [openpilot/common/hardware/comma/tests/test_amplifier.py](openpilot/common/hardware/comma/tests/test_amplifier.py)
- [openpilot/common/hardware/hw.h](openpilot/common/hardware/hw.h)
- [openpilot/common/hardware/usb.py](openpilot/common/hardware/usb.py)
- [openpilot/system/hardware/chestnut/firmware_wrapped.bin](openpilot/system/hardware/chestnut/firmware_wrapped.bin)
- [openpilot/system/hardware/chestnut/flash.py](openpilot/system/hardware/chestnut/flash.py)
- [openpilot/system/hardware/chestnut/monitoring.py](openpilot/system/hardware/chestnut/monitoring.py)
- [openpilot/system/hardware/chestnut/status.py](openpilot/system/hardware/chestnut/status.py)
- [openpilot/system/hardware/comma/agnos.json](openpilot/system/hardware/comma/agnos.json)
- [openpilot/system/hardware/hardwared.py](openpilot/system/hardware/hardwared.py)
- [openpilot/system/hardware/tici/agnos.json](openpilot/system/hardware/tici/agnos.json)
- [openpilot/system/loggerd/logger.cc](openpilot/system/loggerd/logger.cc)
- [openpilot/system/loggerd/logger.h](openpilot/system/loggerd/logger.h)
- [system/hardware/tici/agnos.json](system/hardware/tici/agnos.json)

</details>



This page documents the hardware management subsystem of openpilot, focusing on `hardwared`, thermal and power monitoring, fan control, USB device topology tracking, audio/amplifier initialization, and the Chestnut external AMD GPU (ASM2464) module (`flash.py`, `status.py`, `monitoring.py`, and firmware).

---

## 1. hardwared Architecture and Core Loops

`hardwared` is the central daemon responsible for system-level hardware management on comma devices. It runs continuously to monitor device health, regulate thermal states via fan control, track USB topology, and handle touch input.

The daemon orchestrates several background threads:
- **Touch Thread (`touch_thread`)**: Reads raw input events from `/dev/input/by-path/platform-894000.i2c-event`, parses them into structured `Touch` messages, and publishes them via cereal [openpilot/system/hardware/hardwared.py:118-151]().
- **Hardware State Thread (`hw_state_thread`)**: Periodically collects non-critical hardware metadata, such as network type, signal strength, modem statistics, and USB topologies [openpilot/system/hardware/hardwared.py:153-167]().

Thermal management relies on predefined `THERMAL_BANDS` and hysteresis thresholds to transition between `ok`, `overheated`, and `critical` thermal statuses depending on the device type (`tici`, `tizi`, or `mici`) [openpilot/system/hardware/hardwared.py:92-106]().

```mermaid
title "hardwared Process and Thread Architecture"
graph TD
    subgraph "hardwared.py"
        Main["Main Loop / Thermal & Fan Control"] --> HWState["hw_state_thread"]
        Main --> Touch["touch_thread"]
        Main --> ChestnutMonitor["Chestnut Management & Flash"]
    end

    subgraph "Hardware Drivers & OS"
        HWState --> USB[/sys/bus/usb/devices/]
        HWState --> Modem["Modem State /dev/shm/modem"]
        Touch --> I2C["/dev/input/.../i2c-event"]
    end

    subgraph "Messaging (cereal)"
        Touch --> PubTouch["PubMaster('touch')"]
        ChestnutMonitor --> PubState["PubMaster('chestnutState')"]
    end
```
Sources: [openpilot/system/hardware/hardwared.py:1-167]()

---

## 2. USB Management and Topology

USB device enumeration, lane mapping, and controller state are managed through utilities in `openpilot/common/hardware/usb.py`. 

Key components include:
- **`get_usb_state()`**: Scans `/sys/bus/usb/devices/`, parsing vendor IDs (`idVendor`), product IDs (`idProduct`), bus/device numbers, link error counts (`linkErrorCount`), and USB 3.0 lane orientations (`usb3Lane`) [openpilot/common/hardware/usb.py:54-72]().
- **Chestnut Identification**: Identifies Chestnut eGPU devices using predefined USB IDs (`CHESTNUT_USB_IDS` and `CHESTNUT_ROM_USB_IDS`) and validates firmware version strings (`CHESTNUT_FW_VERSION`) [openpilot/common/hardware/usb.py:4-15]() [openpilot/common/hardware/usb.py:90-93]().

```mermaid
title "USB Topology and Chestnut Detection Data Flow"
graph LR
    SysFS["/sys/bus/usb/devices/"] --> GetState["get_usb_state()"]
    GetState --> Parser["Parse IDs, Speeds, & Lanes"]
    Parser --> CheckID["is_chestnut_usb_id()"]
    CheckID --> SetState["set_usb_state()"]
    SetState --> DeviceState["deviceState.chestnutPresent"]
```
Sources: [openpilot/common/hardware/usb.py:1-93]()

---

## 3. Audio and Amplifier Initialization

On comma hardware platforms (such as `tici` and `tizi`), audio routing and amplification are initialized via the `Amplifier` class [openpilot/common/hardware/comma/hardware.py:71-76](). The amplifier configuration manages hardware-level audio gain, power states, and speaker initialization required for alerts and text-to-speech feedback. On `mici` (comma four), the amplifier abstraction returns `None` as audio routing is handled differently [openpilot/common/hardware/comma/hardware.py:73-74]().

Sources: [openpilot/common/hardware/comma/hardware.py:1-213]()

---

## 4. Chestnut External AMD GPU Module

The Chestnut module provides an external AMD GPU connected via PCIe-over-USB (using the ASMedia ASM2464 controller) to support heavy machine learning workloads (such as big-model inference via tinygrad). It consists of four primary components:

### 4.1 Firmware Flasher (`flash.py`)
`flash.py` acts as a specialized SPI flasher communicating over data-USB EP0 control transfers (`USBDEVFS_CONTROL`) [openpilot/system/hardware/chestnut/flash.py:1-37](). 
- **Driver Unbinding & Runtime PM**: Disables USB runtime power management and unbinds conflicting drivers (such as `usb-storage`) prior to flashing [openpilot/system/hardware/chestnut/flash.py:81-101]().
- **Rom Fallback**: Detects if the device has fallen back to its ROM bootloader (`ROM_VID_PIDS`) and handles recovery [openpilot/system/hardware/chestnut/flash.py:58-78]().

### 4.2 Status Manager (`status.py`)
`ChestnutStatus` tracks runtime health metrics, PCIe LTSSM link states, supply voltage, and thermal limits [openpilot/system/hardware/chestnut/status.py:14-96]().
- **Alerts Triggered**: Generates offroad alerts for branch mismatches (`Offroad_ChestnutBranch`), missing devices (`Offroad_ChestnutNotDetected`), overheating (`Offroad_ChestnutOverheated`), slow USB speeds (`Offroad_ChestnutUsbSlow`), PCIe unavailability (`Offroad_ChestnutPcieUnavailable`), and update failures (`Offroad_ChestnutUpdateFailed`) [openpilot/system/hardware/chestnut/status.py:83-95]().

### 4.3 Monitoring Daemon (`monitoring.py`)
`chestnut_state_thread` runs a background loop communicating with the Chestnut device over USB control endpoints to read supply voltage, current, faults, and PCIe LTSSM status [openpilot/system/hardware/chestnut/monitoring.py:10-53](). It packages these metrics into the `chestnutState` cereal service at 10 Hz [openpilot/cereal/services.py:28]() [openpilot/system/hardware/chestnut/monitoring.py:26-50]().

```mermaid
title "Chestnut Monitoring and Flash State Machine"
graph TD
    Start["Device Boot / Offroad"] --> Detect{"Chestnut USB Detected?"}
    Detect -->|No| AlertMissing["Set Offroad_ChestnutNotDetected"]
    Detect -->|Yes| CheckFW{"Firmware Version Matches?"}
    CheckFW -->|No| Flash["flash.py: EP0 SPI Flash"]
    CheckFW -->|Yes| Monitor["chestnut_state_thread"]
    
    Monitor --> ReadState["Read Voltage & LTSSM via USB Ctrl"]
    ReadState --> PubMessage["Publish 'chestnutState'"]
    PubMessage --> StatusCheck["ChestnutStatus.update()"]
    StatusCheck --> ThermalEval{"Temp > Limit or LTSSM != 0x78?"}
    ThermalEval -->|Yes| PcieAlert["Trigger Pcie / Overheat Alerts"]
    ThermalEval -->|No| Normal["Normal Operation"]
```
Sources: [openpilot/system/hardware/hardwared.py:43-84](), [openpilot/system/hardware/chestnut/flash.py:1-203](), [openpilot/system/hardware/chestnut/status.py:14-96](), [openpilot/system/hardware/chestnut/monitoring.py:10-53](), [openpilot/cereal/services.py:28]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf](openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf)
- [openpilot/selfdrive/assets/icons_mici/usb.png](openpilot/selfdrive/assets/icons_mici/usb.png)
- [openpilot/selfdrive/ui/SConscript](openpilot/selfdrive/ui/SConscript)
- [openpilot/selfdrive/ui/mici/layouts/home.py](openpilot/selfdrive/ui/mici/layouts/home.py)
- [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py](openpilot/selfdrive/ui/mici/onroad/hud_renderer.py)
- [openpilot/selfdrive/ui/ui_state.py](openpilot/selfdrive/ui/ui_state.py)
- [openpilot/system/ui/lib/application.py](openpilot/system/ui/lib/application.py)
- [openpilot/system/ui/lib/multilang.py](openpilot/system/ui/lib/multilang.py)

</details>



## Purpose and Scope

This document describes the openpilot user interface system, which provides the visual interface for both onroad driving and offroad configuration. The UI is built on [pyray](https://github.com/electronstudio/raylib-python-cffi) (Python bindings for raylib) and uses a widget-based architecture for composable UI elements.

The UI supports two primary variants: the "big UI" (`MainLayout`) optimized for comma 3/3X hardware, and the "mici" UI (`MiciMainLayout`) designed for the comma 4 [openpilot/system/ui/lib/application.py:33-33]().

For details on the primary UI framework and rendering orchestration, see [Main UI System](#4.1). For connectivity and settings, see [Network and Settings Management](#4.2). For shared widget library and assets, see [Shared Widget Library and Assets](#4.3). For audio and visual alerts, see [Sound and Alerts](#4.4).

**Sources:** [openpilot/system/ui/lib/application.py:1-40](), [openpilot/selfdrive/ui/mici/layouts/main.py:18-20]()

---

## System Architecture

The UI system follows a hierarchical architecture with `GuiApplication` at the core, managing the rendering loop, input handling, and widget rendering. The layout orchestrators manage transitions between different operational modes (home, settings, onroad), while `UIState` tracks vehicle state and synchronizes with the messaging system.

### Component Relationship Diagram

The following diagram bridges the high-level system concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Application Core [system/ui/lib/application.py]"
        GuiApp["GuiApplication<br/>Window & Rendering Loop"]
        MouseState["MouseState<br/>Touch Input Thread"]
        ModalOverlay["Modal Overlay System<br/>_modal_stack"]
    end
    
    subgraph "Layout Orchestration"
        MainLayout["MainLayout (Comma 3/3X)<br/>[selfdrive/ui/layouts/main.py]"]
        MiciMainLayout["MiciMainLayout (Comma 4)<br/>[selfdrive/ui/mici/layouts/main.py]"]
        HomeLayout["MiciHomeLayout<br/>[selfdrive/ui/mici/layouts/home.py]"]
        SettingsLayout["SettingsLayout<br/>[selfdrive/ui/mici/layouts/settings/settings.py]"]
        AugmentedRoadView["AugmentedRoadView<br/>[selfdrive/ui/mici/onroad/augmented_road_view.py]"]
    end
    
    subgraph "State Management [selfdrive/ui/ui_state.py]"
        UIState["UIState Singleton<br/>Vehicle Status"]
        Device["device Instance<br/>Interactive Timeout & Power"]
    end
    
    subgraph "Widget System [system/ui/widgets/]"
        Widget["Widget Base Class<br/>_render() / _update_state()"]
        IconWidget["IconWidget<br/>Asset Rendering"]
        UnifiedLabel["UnifiedLabel<br/>Text Rendering"]
    end
    
    subgraph "Backend Services"
        SubMaster["SubMaster<br/>cereal Messages"]
        PubMaster["PubMaster<br/>uiDebug Messages"]
    end
    
    GuiApp --> MouseState
    GuiApp --> MainLayout
    GuiApp --> MiciMainLayout
    
    MiciMainLayout --> SettingsLayout
    MiciMainLayout --> HomeLayout
    MiciMainLayout --> AugmentedRoadView
    
    MiciMainLayout -.->|reads| UIState
    MiciMainLayout -.->|reads| Device
    
    UIState --> SubMaster
    MiciMainLayout -.->|sends| PubMaster
```

**Sources:** [openpilot/system/ui/lib/application.py:204-210](), [openpilot/selfdrive/ui/ui_state.py:27-34](), [openpilot/selfdrive/ui/mici/layouts/main.py:18-58](), [openpilot/selfdrive/ui/mici/layouts/home.py:128-157]()

---

## Core Application Framework

### GuiApplication Class
The `GuiApplication` class [openpilot/system/ui/lib/application.py:204-210]() is the foundation of the UI system. It manages:
- **Window initialization** with raylib configuration flags and resolution scaling.
- **Rendering loop** that yields control to widgets each frame and manages the modal stack.
- **Font loading** and texture caching for icons and images [openpilot/system/ui/lib/application.py:208-209]().
- **FPS monitoring** to ensure smooth performance on mobile hardware [openpilot/system/ui/lib/application.py:25-28]().
- **Internationalization** via the `multilang` module, supporting fallback fonts for languages like Japanese, Korean, and Chinese [openpilot/system/ui/lib/multilang.py:22-28](), [openpilot/system/ui/lib/application.py:96-102]().

### Touch Input System
Touch input is handled in a dedicated thread running at 140Hz [openpilot/system/ui/lib/application.py:29-29](). The `MouseState` class [openpilot/system/ui/lib/application.py:145-146]() polls for touch events and buffers them for the main rendering thread to process during the next frame update.

```mermaid
sequenceDiagram
    participant TouchHW as Touch Controller<br/>(140Hz)
    participant MouseThread as MouseState Thread<br/>_run_thread()
    participant RenderLoop as Rendering Loop<br/>(60 FPS)
    participant Widget as Widget<br/>_handle_mouse_event()
    
    loop Input Polling
        TouchHW->>MouseThread: rl.poll_input_events()
        MouseThread->>MouseThread: _handle_mouse_event()
        MouseThread->>MouseThread: Append to event deque
    end
    
    loop Every Frame
        RenderLoop->>MouseThread: get_events()
        MouseThread-->>RenderLoop: MouseEvent list
        RenderLoop->>Widget: Pass events
        Widget->>Widget: Trigger internal callbacks
    end
```

**Sources:** [openpilot/system/ui/lib/application.py:145-202](), [openpilot/system/ui/lib/application.py:29-31]()

---

## Widget System

All UI elements inherit from the `Widget` base class, providing a composable architecture. The system uses specialized widgets for complex interactions:

| Widget | Purpose | File |
|--------|---------|------|
| `MiciHomeLayout` | Main offroad dashboard with status icons and version info | [openpilot/selfdrive/ui/mici/layouts/home.py:128-130]() |
| `AlertsPill` | Visual indicator for active offroad alerts with severity coloring | [openpilot/selfdrive/ui/mici/layouts/home.py:32-35]() |
| `NetworkIcon` | Dynamic WiFi/Cellular signal strength visualization | [openpilot/selfdrive/ui/mici/layouts/home.py:76-78]() |
| `Scroller` | Base container for horizontally or vertically scrollable layouts | [openpilot/selfdrive/ui/mici/layouts/main.py:18-18]() |

### Rendering Techniques
The UI utilizes advanced rendering techniques, including a specialized fragment shader for "Burn-In Mode" to highlight display risk areas [openpilot/system/ui/lib/application.py:58-84]().

**Sources:** [openpilot/system/ui/lib/application.py:58-84](), [openpilot/selfdrive/ui/mici/layouts/home.py:32-74]()

---

## State and Layout Management

### UIState: Vehicle State Tracking
The `UIState` singleton [openpilot/selfdrive/ui/ui_state.py:27-34]() subscribes to cereal messages via `SubMaster`. It tracks critical status such as whether the vehicle is started, the current engagement state, and device-specific parameters like the light sensor value [openpilot/selfdrive/ui/ui_state.py:38-63](), [openpilot/selfdrive/ui/ui_state.py:152-157]().

### MainLayout Orchestration
The `MiciMainLayout` class manages transitions between operational states using a `Scroller` container [openpilot/selfdrive/ui/mici/layouts/main.py:42-47]().

```mermaid
stateDiagram-v2
    [*] --> HOME: App Start
    
    HOME --> SETTINGS: Settings Icon Click
    HOME --> ALERTS: Alerts Pill Click
    HOME --> ONROAD: Vehicle Started & Delay Passed
    
    SETTINGS --> HOME: Back/Close
    ALERTS --> HOME: Scroll/Click
    
    ONROAD --> HOME: Vehicle Stopped
    ONROAD --> HOME: Standstill + Interactive Timeout
    
    state HOME {
        MiciHomeLayout
        StatusBar: Icons (WiFi, Exp, etc.)
    }
    
    state ONROAD {
        AugmentedRoadView
        BodyLayout: (If is_body)
    }
```

**Sources:** [openpilot/selfdrive/ui/mici/layouts/main.py:105-130](), [openpilot/selfdrive/ui/ui_state.py:110-119](), [openpilot/selfdrive/ui/mici/layouts/home.py:128-161]()

---

## Specialized UI Modules

### AugmentedRoadView
`AugmentedRoadView` provides the primary driving interface. It coordinates the camera stream with model overlays and supports user bookmarks.

### Mici UI (comma 4)
The `MiciMainLayout` is optimized for the comma 4. It includes specific components like the `OnboardingWindow` to ensure terms and training are completed before use [openpilot/selfdrive/ui/mici/layouts/main.py:59-62](). It also adapts for "Body" mode if the hardware is detected as such [openpilot/selfdrive/ui/mici/layouts/main.py:150-152]().

**Sources:** [openpilot/selfdrive/ui/mici/layouts/main.py:59-66](), [openpilot/selfdrive/ui/ui_state.py:161-166]()

---

## Performance and Debugging

The UI includes built-in tools for monitoring and optimization:
- **FPS Monitoring:** The system logs warnings if FPS drops below 90% of the target [openpilot/system/ui/lib/application.py:26-28]().
- **Recording:** Support for recording UI output to MP4 for debugging or presentation [openpilot/system/ui/lib/application.py:42-46]().
- **Strict Mode:** Optional strict execution mode for development [openpilot/system/ui/lib/application.py:37-37]().

**Sources:** [openpilot/system/ui/lib/application.py:25-47]()

---

# Page: Main UI System

# Main UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf](openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf)
- [openpilot/selfdrive/assets/icons_mici/settings/device/green_settings.png](openpilot/selfdrive/assets/icons_mici/settings/device/green_settings.png)
- [openpilot/selfdrive/assets/icons_mici/usb.png](openpilot/selfdrive/assets/icons_mici/usb.png)
- [openpilot/selfdrive/ui/SConscript](openpilot/selfdrive/ui/SConscript)
- [openpilot/selfdrive/ui/mici/layouts/home.py](openpilot/selfdrive/ui/mici/layouts/home.py)
- [openpilot/selfdrive/ui/mici/layouts/onboarding.py](openpilot/selfdrive/ui/mici/layouts/onboarding.py)
- [openpilot/selfdrive/ui/mici/onroad/augmented_road_view.py](openpilot/selfdrive/ui/mici/onroad/augmented_road_view.py)
- [openpilot/selfdrive/ui/mici/onroad/cabin_camera_dialog.py](openpilot/selfdrive/ui/mici/onroad/cabin_camera_dialog.py)
- [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py](openpilot/selfdrive/ui/mici/onroad/hud_renderer.py)
- [openpilot/selfdrive/ui/mici/tests/test_widget_leaks.py](openpilot/selfdrive/ui/mici/tests/test_widget_leaks.py)
- [openpilot/selfdrive/ui/mici/widgets/qr.py](openpilot/selfdrive/ui/mici/widgets/qr.py)
- [openpilot/selfdrive/ui/onroad/augmented_road_view.py](openpilot/selfdrive/ui/onroad/augmented_road_view.py)
- [openpilot/selfdrive/ui/onroad/cabin_camera_dialog.py](openpilot/selfdrive/ui/onroad/cabin_camera_dialog.py)
- [openpilot/selfdrive/ui/ui_state.py](openpilot/selfdrive/ui/ui_state.py)
- [openpilot/selfdrive/ui/widgets/pairing_dialog.py](openpilot/selfdrive/ui/widgets/pairing_dialog.py)
- [openpilot/system/ui/lib/application.py](openpilot/system/ui/lib/application.py)
- [openpilot/system/ui/lib/multilang.py](openpilot/system/ui/lib/multilang.py)
- [openpilot/tools/replay/ui.py](openpilot/tools/replay/ui.py)

</details>



## Purpose and Scope

The Main UI System provides a `pyray` (raylib) based graphical user interface supporting both onroad driving visualization and offroad configuration/settings. It targets two primary hardware form-factors: the comma 3/3X ("tici") and the comma 4 ("mici"). 

The scope of this page covers:
- **GuiApplication framework**: Initialization, rendering loop, asset caching, and frame timing management in `openpilot/system/ui/lib/application.py:204-263`().
- **Touch Input Handling**: The 140Hz `MouseState` thread capturing multi-touch inputs and generating `MouseEvent` sequences in `openpilot/system/ui/lib/application.py:145-202`().
- **Layout Orchestration**: Container layouts including `MiciMainLayout`, `MiciHomeLayout`, and `AugmentedRoadView`.
- **UIState and Device Management**: Centralized messaging ingestion via `SubMaster` and parameter synchronization in `openpilot/selfdrive/ui/ui_state.py:38-146`().
- **Onroad Rendering Components**: Instrument cluster rendering via `HudRenderer`, `TurnIntent`, and `TorqueBar` in `openpilot/selfdrive/ui/mici/onroad/hud_renderer.py:42-179`().
- **Onboarding and Localization**: Multi-step onboarding workflows, QR pairing components, and dynamic translation via `Multilang`.

Sources: [openpilot/system/ui/lib/application.py:145-263](), [openpilot/selfdrive/ui/ui_state.py:38-146](), [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py:42-179]()

---

## GuiApplication and Rendering Loop

The UI is hosted inside a singleton `GuiApplication` instance (`gui_app`) defined in `openpilot/system/ui/lib/application.py`. It coordinates window creation, raylib context management, font loading, texture caching, and frame rate throttling.

- **Window Initialization**: Configures raylib with multi-sample anti-aliasing (MSAA 4X) and handles platform-specific OpenGL shader profiles (`GL_VERSION`) [openpilot/system/ui/lib/application.py:49-84]().
- **Rendering Generator**: The main loop executes via a generator function that yields control back to the operating system or tests while maintaining target frame rates (60 FPS on Tici, 20 FPS on Tizi/Mici) [openpilot/system/ui/lib/application.py:25]() [openpilot/system/ui/lib/application.py:465-546]().
- **Touch Input Polling**: A dedicated `MouseState` background thread runs at 140Hz (`MOUSE_THREAD_RATE`), polling touch slots via `rl.get_touch_position(slot)` to prevent latency and smooth out scroll kinetics [openpilot/system/ui/lib/application.py:29]() [openpilot/system/ui/lib/application.py:157-204]().

### Input Event Processing

```mermaid
sequenceDiagram
    participant MS as "MouseStateThread [system/ui/lib/application.py]"
    participant RL as "Raylib [pyray]"
    participant GA as "GuiApplication [gui_app]"
    participant W as "Widget [system/ui/widgets/__init__.py]"

    loop Every 1/140s (140Hz)
        MS->>RL: poll_input_events()
        loop For slot in 0..MAX_TOUCH_SLOTS
            MS->>RL: get_touch_position(slot)
            MS->>GA: append MouseEvent(pos, slot, pressed, released)
        end
    end
    GA->>W: _process_mouse_events()
    W->>W: check_collision_point_rec(mouse_event.pos, hit_rect)
    alt Mouse Pressed Inside Rect
        W->>W: _handle_mouse_press()
    else Mouse Released
        W->>W: _handle_mouse_release()
    end
```
Sources: [openpilot/system/ui/lib/application.py:145-202]()

---

## Core Architecture & Entity Mapping

The UI system bridges low-level message passing (`SubMaster`) with high-level graphical widgets. `UIState` maintains synchronization with openpilot daemons by consuming shared memory topics.

### System Architecture to Code Entities

```mermaid
graph TD
    subgraph "Application Layer [system/ui/lib/application.py]"
        GA["GuiApplication (gui_app)"]
        MS["MouseState (_run_thread)"]
    end

    subgraph "State & IPC Layer [selfdrive/ui/ui_state.py]"
        US["UIState (UIState)"]
        SM["messaging.SubMaster (sm)"]
        PS["PrimeState (prime_state)"]
    end

    subgraph "Layout Container [selfdrive/ui/mici/layouts/]"
        MML["MiciMainLayout"]
        MHL["MiciHomeLayout"]
    end

    subgraph "Onroad View [selfdrive/ui/mici/onroad/]"
        ARV["AugmentedRoadView"]
        HR["HudRenderer"]
        TI["TurnIntent"]
        TB["TorqueBar"]
    end

    GA --> MML
    MML --> MHL
    MML --> ARV
    ARV --> HR
    HR --> TI
    HR --> TB
    US --> SM
    US --> PS
    MHL --> US
    HR --> US
```
Sources: [openpilot/system/ui/lib/application.py:145-263](), [openpilot/selfdrive/ui/ui_state.py:38-146](), [openpilot/selfdrive/ui/mici/layouts/main.py:18-65]()

---

## Mici UI Components (comma 4) and Layout Orchestration

On the comma 4 (`mici`) hardware platform, the interface utilizes portrait-optimized widgets and scrollers. `MiciMainLayout` acts as the root container, orchestrating transitions between the home screen, settings, onboarding, and the augmented road view.

- **MiciHomeLayout**: Houses the status bar (`NetworkIcon`, `AlertsPill`), version metadata, and shortcuts for experimental mode, USB state, Chestnut eGPU status, and body teleoperation [openpilot/selfdrive/ui/mici/layouts/home.py:123-158]().
- **AlertsPill**: Displays active system alert counts and severity icons retrieved via callbacks [openpilot/selfdrive/ui/mici/layouts/home.py:35-70]().
- **HudRenderer**: Renders vehicle speed, cruise set speed, and critical wheel status icons [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py:99-173]().
- **TurnIntent**: Filters and animates lane-change indicator arrows based on `onroadEvents` extracted from the `SubMaster` stream [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py:42-97]().
- **TorqueBar**: Visualizes real-time lateral control steering torque applied by the system [openpilot/selfdrive/ui/mici/onroad/torque_bar.py:1-50]().

### Layout Component Hierarchy

```mermaid
graph TD
    subgraph "Root Layout [selfdrive/ui/mici/layouts/main.py]"
        MML["MiciMainLayout (Scroller)"]
    end

    subgraph "Home & Settings [selfdrive/ui/mici/layouts/home.py]"
        MHL["MiciHomeLayout"]
        AP["AlertsPill"]
        NI["NetworkIcon"]
    end

    subgraph "Onroad Rendering [selfdrive/ui/mici/onroad/]"
        ARV["AugmentedRoadView"]
        HR["HudRenderer"]
        TI["TurnIntent"]
        TB["TorqueBar"]
    end

    MML --> MHL
    MML --> ARV
    MHL --> AP
    MHL --> NI
    ARV --> HR
    HR --> TI
    HR --> TB
```
Sources: [openpilot/selfdrive/ui/mici/layouts/home.py:35-158](), [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py:42-135]()

---

## UIState and Device Management

Global state synchronization is handled by the `UIState` singleton in `openpilot/selfdrive/ui/ui_state.py`.

- **SubMaster Subscription**: Manages a central `messaging.SubMaster` (`self.sm`) subscribed to over 20 cereal topics including `modelV2`, `controlsState`, `carState`, `deviceState`, `pandaStates`, and `onroadEvents` [openpilot/selfdrive/ui/ui_state.py:48-73]().
- **Param Refresh Worker**: Runs a daemon background thread (`_params_refresh_worker`) refreshing configuration parameters at 5Hz (`PARAM_UPDATE_TIME`) [openpilot/selfdrive/ui/ui_state.py:137-151]().
- **Panda and Ignition Integration**: Evaluates connection status across all detected `pandaStates`, determining ignition validity and device started state (`self.started = self.sm["deviceState"].started and self.ignition`) [openpilot/selfdrive/ui/ui_state.py:153-176]().
- **Transition Callbacks**: Exposes registration hooks for `add_offroad_transition_callback`, `add_engaged_transition_callback`, and `add_on_body_changed_callbacks` [openpilot/selfdrive/ui/ui_state.py:116-124]().

Sources: [openpilot/selfdrive/ui/ui_state.py:38-176]()

---

## Multilingual Support and Asset Management

The user interface supports localization and dynamic font fallbacks through the `Multilang` framework and `raylib` asset managers.

- **Translation Engine**: `Multilang` parses GNU gettext `.po` catalog files located in `openpilot/selfdrive/ui/translations/` [openpilot/system/ui/lib/multilang.py:75-150](). Plural forms are evaluated using language-specific lambda selectors (`PLURAL_SELECTORS`) [openpilot/system/ui/lib/multilang.py:31-44]().
- **Font Fallbacks**: Automatically detects when the active language requires non-Latin character sets (such as Thai, Chinese, Korean, or Japanese) and loads the corresponding `NotoSans` font via `gui_app.fallback_font()` [openpilot/system/ui/lib/multilang.py:22-28]() [openpilot/system/ui/lib/application.py:130-134]().
- **QR Pairing Integration**: The `QR` widget wraps `openpilot.common.qrcode` to generate pairing textures on-demand for device registration and cloud setup workflows [openpilot/selfdrive/ui/mici/widgets/qr.py:10-37]().

Sources: [openpilot/system/ui/lib/multilang.py:31-150](), [openpilot/system/ui/lib/application.py:130-134](), [openpilot/selfdrive/ui/mici/widgets/qr.py:10-37]()

---

# Page: Network and Settings Management

# Network and Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/tests/test_services.py](openpilot/cereal/messaging/tests/test_services.py)
- [openpilot/common/SConscript](openpilot/common/SConscript)
- [openpilot/common/esim/base.py](openpilot/common/esim/base.py)
- [openpilot/common/esim/esim.py](openpilot/common/esim/esim.py)
- [openpilot/common/esim/lpa.py](openpilot/common/esim/lpa.py)
- [openpilot/common/hardware/base.py](openpilot/common/hardware/base.py)
- [openpilot/common/params.py](openpilot/common/params.py)
- [openpilot/common/params_c.cc](openpilot/common/params_c.cc)
- [openpilot/common/params_keys.h](openpilot/common/params_keys.h)
- [openpilot/common/tests/test_params.py](openpilot/common/tests/test_params.py)
- [openpilot/common/utils.py](openpilot/common/utils.py)
- [openpilot/selfdrive/selfdrived/alerts_offroad.json](openpilot/selfdrive/selfdrived/alerts_offroad.json)
- [openpilot/selfdrive/ui/layouts/settings/software.py](openpilot/selfdrive/ui/layouts/settings/software.py)
- [openpilot/selfdrive/ui/lib/prime_state.py](openpilot/selfdrive/ui/lib/prime_state.py)
- [openpilot/selfdrive/ui/mici/layouts/main.py](openpilot/selfdrive/ui/mici/layouts/main.py)
- [openpilot/selfdrive/ui/mici/layouts/offroad_alerts.py](openpilot/selfdrive/ui/mici/layouts/offroad_alerts.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/developer.py](openpilot/selfdrive/ui/mici/layouts/settings/developer.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/device/device_layout.py](openpilot/selfdrive/ui/mici/layouts/settings/device/device_layout.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/device/prime.py](openpilot/selfdrive/ui/mici/layouts/settings/device/prime.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/network/__init__.py](openpilot/selfdrive/ui/mici/layouts/settings/network/__init__.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/network/esim_ui.py](openpilot/selfdrive/ui/mici/layouts/settings/network/esim_ui.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/network/network_layout.py](openpilot/selfdrive/ui/mici/layouts/settings/network/network_layout.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/settings.py](openpilot/selfdrive/ui/mici/layouts/settings/settings.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/software.py](openpilot/selfdrive/ui/mici/layouts/settings/software.py)
- [openpilot/selfdrive/ui/mici/layouts/settings/toggles.py](openpilot/selfdrive/ui/mici/layouts/settings/toggles.py)
- [openpilot/selfdrive/ui/mici/widgets/button.py](openpilot/selfdrive/ui/mici/widgets/button.py)
- [openpilot/selfdrive/ui/mici/widgets/dialog.py](openpilot/selfdrive/ui/mici/widgets/dialog.py)
- [openpilot/selfdrive/ui/mici/widgets/info.py](openpilot/selfdrive/ui/mici/widgets/info.py)
- [openpilot/selfdrive/ui/widgets/offroad_alerts.py](openpilot/selfdrive/ui/widgets/offroad_alerts.py)
- [openpilot/system/hardware/tests/test_fan_controller.py](openpilot/system/hardware/tests/test_fan_controller.py)
- [openpilot/system/ui/README.md](openpilot/system/ui/README.md)
- [openpilot/system/ui/lib/cellular_manager.py](openpilot/system/ui/lib/cellular_manager.py)
- [openpilot/system/ui/lib/wifi_manager.py](openpilot/system/ui/lib/wifi_manager.py)
- [openpilot/system/ui/mici_reset.py](openpilot/system/ui/mici_reset.py)
- [openpilot/system/ui/tici_reset.py](openpilot/system/ui/tici_reset.py)
- [openpilot/system/ui/widgets/__init__.py](openpilot/system/ui/widgets/__init__.py)
- [openpilot/system/ui/widgets/scroller.py](openpilot/system/ui/widgets/scroller.py)
- [openpilot/tools/sim/lib/camerad.py](openpilot/tools/sim/lib/camerad.py)

</details>



This document covers openpilot's network configuration and settings management system, including the settings layouts (`device`, `software`, `toggles`, `developer`), `NetworkUI`, `WifiManager` D-Bus integration, cellular/eSIM (`LPA`) configuration, prime state, keyboard widget, and settings persistence via `Params`.

## Overview

The network and settings management system provides Wi-Fi configuration, cellular and eSIM management, device registration, and toggles through a layered architecture:

1.  **Settings Layouts**: Structured scrollers and panels (`device`, `software`, `toggles`, `developer`) that expose configurations via `Params`.
2.  **NetworkUI & WifiManager**: Business logic layer and UI for managing Wi-Fi connectivity via NetworkManager D-Bus integration.
3.  **Cellular & eSIM (LPA)**: eSIM profile management via `CellularManager` and `LPABase` abstraction layers.
4.  **Prime State**: Asynchronous subscription and pairing status tracking via `PrimeState`.
5.  **Keyboard Widget**: Virtual keyboard for text input, secure password masking, and modal overlay integration.
6.  **Settings Persistence**: System parameters stored through `Params` and network profiles managed via NetworkManager.

**Network and Settings Management Architecture**

```mermaid
graph TD
    subgraph "UI Space"
        SettingsLayout["SettingsLayout (selfdrive/ui/mici/layouts/settings/settings.py)"]
        NetworkLayout["NetworkLayoutMici"]
        DeviceLayout["DeviceLayoutMici"]
        SoftwareLayout["SoftwareLayoutMici"]
        TogglesLayout["TogglesLayoutMici"]
        DeveloperLayout["DeveloperLayoutMici"]
        PrimeScroller["PrimeScroller (selfdrive/ui/mici/layouts/settings/device/prime.py)"]
        Keyboard["Keyboard (system/ui/widgets/keyboard.py)"]
    end

    subgraph "Logic Space"
        WifiManager["WifiManager (system/ui/lib/wifi_manager.py)"]
        CellularManager["CellularManager (system/ui/lib/cellular_manager.py)"]
        PrimeState["PrimeState (selfdrive/ui/lib/prime_state.py)"]
        Params["Params (common/params.py)"]
    end

    subgraph "System Space"
        DBus["D-Bus System Bus"]
        NM["NetworkManager Daemon"]
        LPA["LPABase / eUICC"]
        Updated["updated (system/updated/updated.py)"]
    end

    SettingsLayout --> NetworkLayout
    SettingsLayout --> DeviceLayout
    SettingsLayout --> SoftwareLayout
    SettingsLayout --> TogglesLayout
    SettingsLayout --> DeveloperLayout
    DeviceLayout --> PrimeScroller
    NetworkLayout --> WifiManager
    NetworkLayout --> CellularManager
    PrimeScroller --> PrimeState
    WifiManager --> DBus
    DBus --> NM
    CellularManager --> LPA
    SoftwareLayout -- "SIGUSR1 / SIGHUP" --> Updated
    NetworkLayout --> Keyboard
```

Sources: [selfdrive/ui/mici/layouts/settings/settings.py:18-54](), [system/ui/lib/wifi_manager.py:157-174](), [system/ui/lib/cellular_manager.py:12-32](), [selfdrive/ui/lib/prime_state.py:31-51]()

## Settings Layouts

The settings interface is organized into distinct panels accessible from the main settings scroller (`SettingsLayout`) [selfdrive/ui/mici/layouts/settings/settings.py:18-54](). 

### Settings Panels Overview

| Panel | Class / Module | Purpose |
| :--- | :--- | :--- |
| **Toggles** | `TogglesLayoutMici` [selfdrive/ui/mici/layouts/settings/toggles.py]() | User preferences (e.g., experimental mode, metric units, recording audio/front). |
| **Network** | `NetworkLayoutMici` [selfdrive/ui/mici/layouts/settings/network/network_layout.py]() | Wi-Fi configuration, cellular/eSIM profiles, and tethering. |
| **Device** | `DeviceLayoutMici` [selfdrive/ui/mici/layouts/settings/device/device_layout.py]() | Pairing, prime subscription, Panda flashing, reboot/power down. |
| **Software** | `SoftwareLayoutMici` [selfdrive/ui/mici/layouts/settings/software.py]() | Version information, branch selection, and manual update triggers. |
| **Developer** | `DeveloperLayoutMici` [selfdrive/ui/mici/layouts/settings/developer.py]() | Debugging parameters, SSH keys, continuous integration flags. |

Sources: [selfdrive/ui/mici/layouts/settings/settings.py:18-54]()

## WifiManager and D-Bus Integration

The `WifiManager` class provides the business logic layer for Wi-Fi management, using D-Bus to communicate with the system NetworkManager daemon [system/ui/lib/wifi_manager.py:157-174]().

**WifiManager D-Bus Architecture**

```mermaid
graph TD
    WM["WifiManager (system/ui/lib/wifi_manager.py)"]
    
    subgraph "Threads & Loops"
        SCAN["_network_scanner()"]
        STATE["_monitor_state()"]
    end
    
    subgraph "D-Bus Channels"
        ROUTER["_router_main (DBusRouter - Threading)"]
        MONITOR["_conn_monitor (DBusConnection - Blocking)"]
    end
    
    subgraph "NetworkManager Daemons"
        NM_IFACE["NM_IFACE"]
        NM_DEVICE_IFACE["NM_DEVICE_IFACE"]
        NM_SETTINGS_IFACE["NM_SETTINGS_IFACE"]
    end

    WM --> ROUTER
    WM --> MONITOR
    ROUTER --> SCAN
    MONITOR --> STATE
    SCAN --> NM_IFACE
    STATE --> NM_DEVICE_IFACE
    SCAN --> NM_SETTINGS_IFACE
```

### D-Bus Connection Architecture

`WifiManager` initializes two separate D-Bus connections to handle threading requirements [system/ui/lib/wifi_manager.py:164-168]():
1.  **`_router_main` (`DBusRouter`)**: Threading-based connection used for general method calls, scanning, and connection requests.
2.  **`_conn_monitor` (`DBusConnection`)**: Blocking connection used by the state monitor thread to listen for NetworkManager signals.

Sources: [system/ui/lib/wifi_manager.py:157-174]()

## Cellular and eSIM (LPA) Configuration

Cellular hardware and eSIM profiles are managed via `CellularManager` [system/ui/lib/cellular_manager.py:12-32]() in conjunction with eUICC Profile Access (`LPA`) implementations [common/esim/base.py]().

### Cellular Profile Lifecycle

```mermaid
graph TD
    CM["CellularManager (system/ui/lib/cellular_manager.py)"] -->|Polls Profiles| LPA["LPABase / eUICC"]
    LPA -->|Returns list[Profile]| CM
    CM -->|Switch / Download / Delete| LPA
    CM -->|Triggers UI Update| UI["EsimProfileButton / EsimLayout"]
```

*   **Polling**: `CellularManager` periodically polls modem state and eSIM profiles via `LPABase.list_profiles()` [system/ui/lib/cellular_manager.py:37-47]().
*   **Operations**: Supports switching active profiles (`switch_profile`), deleting profiles (`delete_profile`), downloading profiles via QR code (`download_profile`), and updating nicknames (`nickname_profile`) [system/ui/lib/cellular_manager.py:139-158]().
*   **QR Scanner Integration**: `QRScannerDialog` captures frames from `camerad` and decodes eSIM LPA activation codes using `qrcode.decode()` [selfdrive/ui/mici/layouts/settings/network/esim_ui.py:56-119]().

Sources: [system/ui/lib/cellular_manager.py:12-158](), [selfdrive/ui/mici/layouts/settings/network/esim_ui.py:56-119]()

## Prime State and Device Pairing

The `PrimeState` class tracks comma prime subscriptions, pairing status, and cloud connectivity asynchronously [selfdrive/ui/lib/prime_state.py:31-51]().

### Prime State Lifecycle

```mermaid
graph TD
    PS["PrimeState (selfdrive/ui/lib/prime_state.py)"] -->|Worker Thread| API["comma.ai API (v1.1/devices/{dongle_id})"]
    API -->|Returns pairing/prime JSON| PS
    PS -->|Updates Param| Params["Params (PrimeType, PairingProvider, PairingEmail)"]
    PS -->|Toggles Alert| Alert["set_offroad_alert('Offroad_Pairing')"]
```

*   **Background Worker**: Periodically queries device status from the comma backend (`v1.1/devices/{dongle_id}`) every `FETCH_INTERVAL` seconds when the device is awake and offroad [selfdrive/ui/lib/prime_state.py:31-35, 146-158]().
*   **State Enum**: Maintains `PrimeType` (`UNKNOWN`, `UNPAIRED`, `NONE`, `MAGENTA`, `LITE`, `BLUE`, `PURPLE`, etc.) [selfdrive/ui/lib/prime_state.py:16-25]().
*   **Offroad Alerts**: Automatically raises or clears `Offroad_Pairing` alerts based on whether the device is paired [selfdrive/ui/lib/prime_state.py:47]().

Sources: [selfdrive/ui/lib/prime_state.py:31-110](), [selfdrive/ui/mici/layouts/settings/device/prime.py:15-159]()

## Keyboard Widget

Virtual keyboard implementations provide text input capabilities for network passwords, APN names, and SSH keys.

*   **Layouts**: Supports switching between lowercase, uppercase (`Shift`), numbers (`123`), and special characters (`#+=`) [system/ui/widgets/keyboard.py]()
*   **Backspace Repeat**: Implements continuous deletion when backspace is held down using repeat delay and interval timers [system/ui/widgets/keyboard.py]().
*   **Password Masking**: Includes visual toggles to mask and unmask sensitive text input fields.

Sources: [system/ui/widgets/keyboard.py:1-180]()

## Settings Persistence via Params

Settings and configurations are persisted via two primary backends:

1.  **NetworkManager**: Wi-Fi connection profiles, encryption keys, and APNs are stored by the system `NetworkManager` daemon.
2.  **Params Key-Value Storage**: Core openpilot configuration flags, system states, and debug toggles are stored via the `Params` interface [common/params_keys.h:1-120]().

### Key Persistence Parameters

| Parameter Key | Type | Description |
| :--- | :--- | :--- |
| `GsmApn` | String | Cellular Access Point Name [common/params_keys.h:54]() |
| `GsmMetered` | Bool | Whether the cellular connection is metered [common/params_keys.h:55]() |
| `GsmRoaming` | Bool | Cellular roaming permission flag [common/params_keys.h:56]() |
| `PrimeType` | Int | Comma Prime subscription tier [common/params_keys.h:117]() |
| `OpenpilotEnabledToggle` | Bool | Master toggle for openpilot longitudinal/lateral control [common/params_keys.h:113]() |
| `ExperimentalMode` | Bool | Enables end-to-end neural network driving models [common/params_keys.h:43]() |

Sources: [common/params_keys.h:8-120](), [system/ui/widgets/network.py:106-174]()

---

# Page: Shared Widget Library and Assets

# Shared Widget Library and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/common/qrcode.py](openpilot/common/qrcode.py)
- [openpilot/common/tests/fixtures/qrcode_0.npz](openpilot/common/tests/fixtures/qrcode_0.npz)
- [openpilot/common/tests/fixtures/qrcode_1.npz](openpilot/common/tests/fixtures/qrcode_1.npz)
- [openpilot/common/tests/fixtures/qrcode_2.npz](openpilot/common/tests/fixtures/qrcode_2.npz)
- [openpilot/common/tests/fixtures/qrcode_3.npz](openpilot/common/tests/fixtures/qrcode_3.npz)
- [openpilot/common/tests/fixtures/qrcode_eci.npz](openpilot/common/tests/fixtures/qrcode_eci.npz)
- [openpilot/common/tests/test_qrcode.py](openpilot/common/tests/test_qrcode.py)
- [openpilot/selfdrive/assets/icons/fire.png](openpilot/selfdrive/assets/icons/fire.png)
- [openpilot/selfdrive/assets/icons/yellow_warning.png](openpilot/selfdrive/assets/icons/yellow_warning.png)
- [openpilot/selfdrive/assets/icons_mici/chestnut.png](openpilot/selfdrive/assets/icons_mici/chestnut.png)
- [openpilot/selfdrive/assets/icons_mici/chestnut_green.png](openpilot/selfdrive/assets/icons_mici/chestnut_green.png)
- [openpilot/selfdrive/assets/icons_mici/chestnut_orange.png](openpilot/selfdrive/assets/icons_mici/chestnut_orange.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/apple.png](openpilot/selfdrive/assets/icons_mici/settings/device/apple.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/commacare.png](openpilot/selfdrive/assets/icons_mici/settings/device/commacare.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/github.png](openpilot/selfdrive/assets/icons_mici/settings/device/github.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/google.png](openpilot/selfdrive/assets/icons_mici/settings/device/google.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/green_cell.png](openpilot/selfdrive/assets/icons_mici/settings/device/green_cell.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/paired_apple.png](openpilot/selfdrive/assets/icons_mici/settings/device/paired_apple.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/paired_github.png](openpilot/selfdrive/assets/icons_mici/settings/device/paired_github.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/paired_google.png](openpilot/selfdrive/assets/icons_mici/settings/device/paired_google.png)
- [openpilot/selfdrive/assets/icons_mici/settings/device/phone.png](openpilot/selfdrive/assets/icons_mici/settings/device/phone.png)
- [openpilot/selfdrive/ui/mici/layouts/settings/device/__init__.py](openpilot/selfdrive/ui/mici/layouts/settings/device/__init__.py)
- [openpilot/selfdrive/ui/tests/diff/replay_script.py](openpilot/selfdrive/ui/tests/diff/replay_script.py)
- [openpilot/selfdrive/ui/widgets/setup.py](openpilot/selfdrive/ui/widgets/setup.py)
- [openpilot/system/camerad/snapshot.py](openpilot/system/camerad/snapshot.py)
- [openpilot/system/ui/lib/text_measure.py](openpilot/system/ui/lib/text_measure.py)
- [openpilot/system/ui/tici_setup.py](openpilot/system/ui/tici_setup.py)
- [openpilot/system/ui/widgets/icon_widget.py](openpilot/system/ui/widgets/icon_widget.py)
- [openpilot/system/ui/widgets/label.py](openpilot/system/ui/widgets/label.py)
- [openpilot/system/ui/widgets/list_view.py](openpilot/system/ui/widgets/list_view.py)

</details>



### Purpose and Scope
This section documents openpilot's reusable system UI widget library and asset resource tree. Built on top of `pyray` (raylib bindings), the UI framework provides modular components including buttons, labels, list views, scrollers, dialogs, QR codes, and virtual keyboards. Additionally, this page catalogs the asset hierarchy (icons, `icons_mici`, fonts, sounds) and standalone UI setup and testing utilities.

---

### 1. Reusable Widget Library
Openpilot's widget architecture provides modular, stateful UI components utilized across both the main application layouts and settings sub-menus.

- **Labels and Text Rendering (`Label`, `gui_label`):** Renders static strings or dynamic callable values supporting multi-weight fonts, text elision (`elide_right`), multi-line wrapping (`wrap_text`), and embedded icons [openpilot/system/ui/widgets/label.py:28-105]().
- **List Views and Item Actions (`ListView`, `ItemAction`):** Organizes settings options into rows with scrollable containers. Concrete subclasses implement specific input controls: `ToggleAction`, `ButtonAction`, `TextAction`, and `DualButtonAction` [openpilot/system/ui/widgets/list_view.py:42-181]().
- **QR Codes (`_Qr`, `decode`, `decode_matrix`):** Encodes and decodes QR codes entirely in pure Python and NumPy for features such as eSIM activation (`LPA` profiles), device pairing, and URL connectivity [openpilot/common/qrcode.py:1-170](). Correctness is validated through comprehensive test suites [openpilot/common/tests/test_qrcode.py:62-110]().

**Widget Component Architecture**
```mermaid
graph TD
    subgraph "Widget_Base" ["Widget Base Class"]
        "Widget"["Widget"] --> "Label"["Label"]
        "Widget" --> "ItemAction"["ItemAction"]
    end

    subgraph "Item_Actions" ["Item Actions"]
        "ItemAction" --> "ToggleAction"["ToggleAction"]
        "ItemAction" --> "ButtonAction"["ButtonAction"]
        "ItemAction" --> "TextAction"["TextAction"]
        "ItemAction" --> "DualButtonAction"["DualButtonAction"]
    end

    subgraph "Standalone_Utils" ["Standalone & Utilities"]
        "QRCode"["_Qr / qrcode.py"]
        "Keyboard"["Virtual Keyboard"]
        "Scroller"["Scroller Component"]
    end
```
**Sources:** [openpilot/system/ui/widgets/label.py:28-105](), [openpilot/system/ui/widgets/list_view.py:42-181](), [openpilot/common/qrcode.py:1-170](), [openpilot/common/tests/test_qrcode.py:62-110]().

---

### 2. Assets Tree and Resource Management
Openpilot houses graphical assets, fonts, and notification sounds within structured asset directories.

- **General Icons (`openpilot/selfdrive/assets/icons/`):** Contains status indicators, navigation arrows, and warning signals such as `yellow_warning.png`.
- **Mici Icons (`openpilot/selfdrive/assets/icons_mici/`):** Houses comma 4-specific iconography, including brand logos, pairing graphics (`apple.png`, `google.png`, `github.png`, paired variants), and hardware accents like `chestnut.png`, `chestnut_orange.png`, and `chestnut_green.png` [openpilot/selfdrive/assets/icons_mici/chestnut_orange.png:1-3](), [openpilot/selfdrive/assets/icons_mici/settings/device/apple.png:1-3]().
- **Typography and Audio:** System text is rendered using variable or multi-weight TrueType fonts loaded via `gui_app`, while audio feedback relies on WAV and PCM files triggered by `soundd`.

**Asset Organization and Loading Flow**
```mermaid
graph LR
    subgraph "Asset_Directories" ["Asset Directories"]
        "IconsDir"["icons/"]
        "MiciIconsDir"["icons_mici/"]
        "FontsDir"["Fonts (Inter/Roboto)"]
        "SoundsDir"["Audio / soundd"]
    end

    subgraph "UI_Loading" ["UI Loading & Caching"]
        "GuiApplication"["GuiApplication"]
        "TextureCache"["Texture Cache"]
        "SoundPlayer"["Audio Player"]
    end

    "IconsDir" --> "TextureCache"
    "MiciIconsDir" --> "TextureCache"
    "FontsDir" --> "GuiApplication"
    "SoundsDir" --> "SoundPlayer"
```
**Sources:** [openpilot/selfdrive/assets/icons_mici/chestnut_orange.png:1-3](), [openpilot/selfdrive/assets/icons_mici/settings/device/apple.png:1-3]().

---

### 3. Standalone UI Apps and Setup Utilities
Standalone setup flows and testing scripts allow configuring device parameters and verifying UI states outside the active runtime loop.

- **Setup Applications (`tici_setup.py`):** Handles out-of-box device provisioning, Wi-Fi configuration, and onboarding sequences.
- **UI Replay and Testing Scripts (`replay_script.py`):** Simulates programmatic user interactions (mouse clicks, drag gestures, state injection) to drive automated UI regression testing [openpilot/selfdrive/ui/tests/diff/replay_script.py:49-112](). It configures mock parameters such as calibration status, offroad alerts, and updater branches [openpilot/selfdrive/ui/tests/diff/replay_script.py:122-157]().

**Setup & Replay Data Flow**
```mermaid
graph TD
    subgraph "Replay_Script" ["Replay Script (replay_script.py)"]
        "Script"["Script Class"] -- "Adds Events" --> "ScriptEvent"["ScriptEvent"]
        "Script" -- "Mouse Actions" --> "Click/Drag"["click() / drag()"]
    end

    subgraph "Param_Injection" ["Parameter Injection"]
        "Params"["Params Key-Value Store"]
        "AlertManager"["set_offroad_alert"]
    end

    subgraph "UI_Application" ["UI Application"]
        "GuiApp"["GuiApplication"] -- "Renders" --> "Layouts"["MainLayout / MiciMainLayout"]
    end

    "Click/Drag" --> "GuiApp"
    "ScriptEvent" -- "Setup Callables" --> "Params"
    "Params" --> "GuiApp"
```
**Sources:** [openpilot/selfdrive/ui/tests/diff/replay_script.py:49-157]().

---

# Page: Sound and Alerts

# Sound and Alerts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/log.capnp](openpilot/cereal/log.capnp)
- [openpilot/selfdrive/assets/sounds/critical.wav](openpilot/selfdrive/assets/sounds/critical.wav)
- [openpilot/selfdrive/assets/sounds/disengage.wav](openpilot/selfdrive/assets/sounds/disengage.wav)
- [openpilot/selfdrive/assets/sounds/dm_critical.wav](openpilot/selfdrive/assets/sounds/dm_critical.wav)
- [openpilot/selfdrive/assets/sounds/dm_critical_max.wav](openpilot/selfdrive/assets/sounds/dm_critical_max.wav)
- [openpilot/selfdrive/assets/sounds/dm_warning.wav](openpilot/selfdrive/assets/sounds/dm_warning.wav)
- [openpilot/selfdrive/assets/sounds/engage.wav](openpilot/selfdrive/assets/sounds/engage.wav)
- [openpilot/selfdrive/assets/sounds/pre_alert.wav](openpilot/selfdrive/assets/sounds/pre_alert.wav)
- [openpilot/selfdrive/assets/sounds/refuse.wav](openpilot/selfdrive/assets/sounds/refuse.wav)
- [openpilot/selfdrive/assets/sounds/warning.wav](openpilot/selfdrive/assets/sounds/warning.wav)
- [openpilot/selfdrive/car/car_events.py](openpilot/selfdrive/car/car_events.py)
- [openpilot/selfdrive/selfdrived/events.py](openpilot/selfdrive/selfdrived/events.py)
- [openpilot/selfdrive/selfdrived/selfdrived.py](openpilot/selfdrive/selfdrived/selfdrived.py)
- [openpilot/selfdrive/ui/body/layouts/onroad.py](openpilot/selfdrive/ui/body/layouts/onroad.py)
- [openpilot/selfdrive/ui/layouts/home.py](openpilot/selfdrive/ui/layouts/home.py)
- [openpilot/selfdrive/ui/layouts/onboarding.py](openpilot/selfdrive/ui/layouts/onboarding.py)
- [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py](openpilot/selfdrive/ui/mici/onroad/alert_renderer.py)
- [openpilot/selfdrive/ui/onroad/alert_renderer.py](openpilot/selfdrive/ui/onroad/alert_renderer.py)
- [openpilot/selfdrive/ui/soundd.py](openpilot/selfdrive/ui/soundd.py)
- [openpilot/system/ui/mici_setup.py](openpilot/system/ui/mici_setup.py)
- [openpilot/system/ui/mici_updater.py](openpilot/system/ui/mici_updater.py)

</details>



The Sound and Alerts system in openpilot is responsible for providing real-time audio-visual feedback to the driver. This system ensures that the driver is aware of the system's state (engagement, disengagement) and critical safety warnings. It consists of `micd` for ambient noise monitoring, `selfdrived` for alert logic and event management, `soundd` for audio playback, and the UI for visual rendering.

## System Architecture

The audio-visual alert pipeline follows a distributed model where events are detected in various daemons, aggregated in `selfdrived`, and finally rendered by `soundd` (audio) and the UI (visual).

### Audio-Visual Data Flow

The following diagram illustrates how an event transitions from detection to an audible and visual alert.

**Alert Trigger and Rendering Pipeline**

```mermaid
graph TD
  subgraph "Detection Layer"
    A["controlsd.py"] -- "onroadEvents" --> B["selfdrived.py"]
    L["dmonitoringmodeld"] -- "driverMonitoringState" --> B
  end

  subgraph "Event Logic (events.py)"
    B -- "Processes" --> C["Events Class"]
    C -- "Creates" --> D["Alert Object"]
    D -- "Priority Check" --> E["Highest Priority Alert"]
  end

  subgraph "Alert Dispatch"
    E -- "selfdriveState.alertSound" --> F["soundd.py"]
    E -- "selfdriveState.alertText1/2" --> G["alert_renderer.py"]
  end

  subgraph "Audio Feedback Loop"
    H["micd.py"] -- "soundPressure" --> F
    F -- "Adjusts volume" --> I["calculate_volume()"]
  end

  F -- "sounddevice" --> J["Speaker"]
  G -- "UnifiedLabel" --> K["Screen Display"]
```

Sources: [openpilot/selfdrive/selfdrived/events.py:77-94](), [openpilot/selfdrive/ui/soundd.py:143-152](), [openpilot/selfdrive/selfdrived/selfdrived.py:114-115](), [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py:120-150]()

## Microphone Daemon (`micd`)

The `micd` process monitors the device's microphone to calculate ambient noise levels. This data is used by `soundd` to dynamically adjust the volume of alerts, ensuring they are audible over road noise without being unnecessarily loud.

- **Sampling**: Audio is sampled at 16kHz [openpilot/system/micd.py:14]().
- **Output**: It publishes `soundPressure` messages containing weighted decibel (dB) levels [openpilot/system/micd.py:72-77]().
- **Frequency Analysis**: It performs FFT to calculate the sound pressure level (SPL) across the frequency spectrum and applies A-weighting to approximate human-perceived loudness [openpilot/system/micd.py:35-42](), [openpilot/system/micd.py:45-51]().

Sources: [openpilot/system/micd.py:11-32](), [openpilot/system/micd.py:80-103]()

## Sound Daemon (`soundd`)

`soundd` is the central audio playback engine. It manages a library of `.wav` files and coordinates playback based on the `selfdriveState` message [openpilot/selfdrive/ui/soundd.py:65-87]().

### Volume Management
`soundd` subscribes to `soundPressure` from `micd`. It uses a `FirstOrderFilter` to smooth the ambient noise input [openpilot/selfdrive/ui/soundd.py:76](), [openpilot/selfdrive/ui/soundd.py:175-175]().
- **Minimum Volume**: 0.1 [openpilot/selfdrive/ui/soundd.py:20]().
- **Maximum Volume**: 1.0 [openpilot/selfdrive/ui/soundd.py:19]().
- **Ambient Scaling**: Volume scales based on `AMBIENT_DB` and `DB_SCALE` [openpilot/selfdrive/ui/soundd.py:26-27]().
- **Ramping**: Immediate warnings (`AudibleAlert.warningImmediate`) ramp from current volume to max volume over 4 seconds (`ALERT_RAMP_TIME`) [openpilot/selfdrive/ui/soundd.py:21](), [openpilot/selfdrive/ui/soundd.py:141-143]().

### Sound Assets
The system maps `AudibleAlert` enums to specific audio files in `sound_list` [openpilot/selfdrive/ui/soundd.py:38-53]().

| AudibleAlert | File Name | Play Count |
| :--- | :--- | :--- |
| `engage` | `engage.wav` | 1 |
| `disengage` | `disengage.wav` | 1 |
| `refuse` | `refuse.wav` | 1 |
| `prompt` | `warning.wav` | 1 |
| `promptRepeat`| `warning.wav` | Infinite (`None`) |
| `warningSoft` | `critical.wav` | Infinite (`None`) |
| `warningImmediate`| `dm_critical.wav` | Infinite (`None`) |

Sources: [openpilot/selfdrive/ui/soundd.py:38-53](), [openpilot/selfdrive/ui/soundd.py:148-151]()

## Alert Logic and Events

Alerts are encapsulated in the `Alert` class and managed by the `Events` class in `selfdrived`.

### The `Alert` Class
The `Alert` class defines the properties of a notification [openpilot/selfdrive/selfdrived/events.py:111-137]():
- **Text**: `alert_text_1` (primary) and `alert_text_2` (secondary).
- **Visual**: `visual_alert` (HUD icons like `steerRequired`).
- **Audible**: `audible_alert` (mapped to `soundd` assets).
- **Priority**: An `IntEnum` (LOWEST to HIGHEST) used to determine which alert to display when multiple events occur [openpilot/selfdrive/selfdrived/events.py:25-31]().

### Event Triggering
Events are represented by the `OnroadEvent` message [openpilot/cereal/log.capnp:20-33](). Daemons populate these events based on vehicle state or driver state. The `Events` class aggregates these and selects the highest priority alert for the current state [openpilot/selfdrive/selfdrived/events.py:52-72]().

**Code Entity Relationship: Events to Alerts**

```mermaid
classDiagram
  class Events {
    +list events
    +add(event_name, static)
    +create_alerts(event_types)
    +to_msg()
  }
  class Alert {
    +str alert_text_1
    +str alert_text_2
    +Priority priority
    +AudibleAlert audible_alert
    +VisualAlert visual_alert
    +float duration
  }
  class ImmediateDisableAlert {
    +TAKE CONTROL IMMEDIATELY
    +AudibleAlert.warningImmediate
  }
  class SoftDisableAlert {
    +TAKE CONTROL IMMEDIATELY
    +AudibleAlert.warningSoft
  }
  class NoEntryAlert {
    +openpilot Unavailable
    +AudibleAlert.refuse
  }

  Events ..> Alert : instantiates
  Alert <|-- ImmediateDisableAlert
  Alert <|-- SoftDisableAlert
  Alert <|-- NoEntryAlert
```

Sources: [openpilot/selfdrive/selfdrived/events.py:52-110](), [openpilot/selfdrive/selfdrived/events.py:149-182]()

### Critical Alert Templates
Standard alert templates include:
- **ImmediateDisableAlert**: Red critical alert, triggers `AudibleAlert.warningImmediate` [openpilot/selfdrive/selfdrived/events.py:176-181]().
- **SoftDisableAlert**: Orange user prompt alert, triggers `AudibleAlert.warningSoft` [openpilot/selfdrive/selfdrived/events.py:161-166]().
- **NoEntryAlert**: "openpilot Unavailable", triggers `AudibleAlert.refuse` [openpilot/selfdrive/selfdrived/events.py:149-158]().

## UI Alert Rendering

The `AlertRenderer` widget in the UI process is responsible for the visual presentation of alerts on the screen. There are separate renderers for the big UI (comma 3/3X) and the mici UI (comma 4).

- **Alert Levels**: Maps `AlertStatus` to specific colors (e.g., Red for `critical`, Orange for `userPrompt`) [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py:29-33](), [openpilot/selfdrive/ui/onroad/alert_renderer.py:34-38]().
- **Dynamic Text**: Uses labels to render primary and secondary alert text with specific font weights and sizes [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py:94-97](), [openpilot/selfdrive/ui/onroad/alert_renderer.py:79-82]().
- **Icon Support**: Can render context-specific icons like turn signals or blind spot warnings based on the `alert_type` string in the mici variant [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py:156-194]().

Sources: [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py:90-150](), [openpilot/selfdrive/ui/onroad/alert_renderer.py:72-116]()

## Implementation Details

### Selfdrive Timeout Protection
`soundd` includes a safety mechanism `check_selfdrive_timeout_alert`. If it stops receiving `selfdriveState` messages for more than 5 seconds (`SELFDRIVE_STATE_TIMEOUT`) while the system is enabled, it triggers an immediate warning [openpilot/selfdrive/ui/soundd.py:55-62](), [openpilot/selfdrive/ui/soundd.py:152-154]().

### Hardware Specifics
- **comma 4 (MICI)**: Swaps primary and secondary text for `NoEntryAlert` [openpilot/selfdrive/selfdrived/events.py:154-155]().
- **Tizi Hardware**: Uses a different `AMBIENT_DB` (30) and `VOLUME_BASE` (10) for audio scaling [openpilot/selfdrive/ui/soundd.py:30-32]().

Sources: [openpilot/selfdrive/ui/soundd.py:29-33](), [openpilot/selfdrive/selfdrived/events.py:154-158]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [openpilot/common/fuzzy.py](openpilot/common/fuzzy.py)
- [openpilot/common/test.py](openpilot/common/test.py)
- [openpilot/selfdrive/car/tests/test_car_interfaces.py](openpilot/selfdrive/car/tests/test_car_interfaces.py)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/selfdrive/test/process_replay/test_fuzzy.py](openpilot/selfdrive/test/process_replay/test_fuzzy.py)
- [openpilot/system/athena/tests/helpers.py](openpilot/system/athena/tests/helpers.py)
- [openpilot/tools/lib/tests/test_logreader.py](openpilot/tools/lib/tests/test_logreader.py)
- [openpilot/tools/sim/tests/test_sim_bridge.py](openpilot/tools/sim/tests/test_sim_bridge.py)
- [pyproject.toml](pyproject.toml)
- [scripts/post-commit](scripts/post-commit)
- [tools/op.sh](tools/op.sh)
- [tools/release/check-dirty.sh](tools/release/check-dirty.sh)
- [tools/release/check-submodules.sh](tools/release/check-submodules.sh)
- [tools/scripts/adb_ssh.sh](tools/scripts/adb_ssh.sh)
- [tools/setup.sh](tools/setup.sh)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [tools/test_runner.py](tools/test_runner.py)
- [uv.lock](uv.lock)

</details>



This page provides an architectural overview of openpilot's development and testing infrastructure. It covers the build system, testing frameworks, multi-layered validation frameworks (unit tests, process replay, model validation, hardware testing), CI/CD pipelines, release packaging, simulation tools, and documentation.

For specific details on these topics, see the following child pages:
- [Build System and Environment Setup](#5.1) — Document the SCons build system (`SConstruct`), C++/Cython compilation, MPC solver generation with `acados`, platform configs (`comma_arm64`/PC/macOS), the `tools/op.sh` developer CLI, and setup scripts.
- [Testing Framework Overview](#5.2) — Explain the pytest-based framework, `tools/test_runner.py`, conftest fixtures, `OpenpilotPrefix` for IPC isolation, fuzzy helpers, and parallel test isolation.
- [Hardware Testing on Device](#5.3) — Detail `test_onroad.py` system integration testing, power draw measurement, CPU/memory budgets, camera sync, `sensord`/`pandad`/encoder device tests, and timing requirements on comma hardware.
- [Process Replay Testing](#5.4) — Explain the `process_replay` framework for deterministic testing, `ProcessConfig` definitions, `ReplayContext` message interception, log migration, and regression detection.
- [Model Testing and Validation](#5.5) — Document `model_replay` for ML validation, driver monitoring policy tests, comparison against reference outputs, execution timing validation, and CI report generation.
- [CI/CD Pipeline](#5.6) — Overview of continuous integration: GitHub Actions for lightweight tasks and Jenkins for hardware-in-the-loop testing, plus linting and PR automation.
- [Release Packaging and Translations](#5.7) — Document the release pipeline (`build_release.sh`, `build_stripped.sh`, `release_files.py`, LFS setup, file size checks) and the translation pipeline (`update_translations.py`, `.po` catalogs, `test_translations.py`).
- [Simulation and Car Porting Tools](#5.8) — Document the MetaDrive simulation bridge for testing without hardware, the car porting workflow (`auto_fingerprint.py`, `test_car_model.py`, example notebooks), and longitudinal/lateral maneuver testing.
- [Documentation Site and Contributing](#5.9) — Document the `docs/` tree (index, concepts, how-to guides, SAFETY.md, roadmap), the docs build/serve tooling, generated `CARS.md`, and contribution guidelines.

---

## 5.1 Build System and Environment Setup

The openpilot build system is driven by SCons configured via `SConstruct` [SConstruct:1-197](), managing C++ and Cython compilation across multiple target platforms including `comma_arm64` (comma devices running AGNOS), `x86_64` Linux, and ARM64 macOS (`Darwin`) [SConstruct:45-56](). It enforces strict vendored library whitelisting and compiles specialized solver dependencies such as `acados` for model predictive control [SConstruct:58-81]().

Developer environment provisioning and daily operations are coordinated through the `tools/op.sh` developer CLI [tools/op.sh:1-212]() and `tools/setup_dependencies.sh` [tools/setup_dependencies.sh:1-153](). These scripts handle git submodules, system packages, git LFS asset synchronization, and Python virtual environment creation using `uv sync` [tools/setup_dependencies.sh:107-128]().

For details, see [Build System and Environment Setup](#5.1).

### Build System and Environment Code Entities
```mermaid
graph TD
    OpSh["tools/op.sh:op_setup()"] --> SetupScript["tools/setup_dependencies.sh:install_python_deps()"]
    SetupScript --> UVSync["uv sync --frozen --all-extras"]
    UVSync --> SConsBuild["SConstruct:Environment()"]
    SConsBuild --> CythonModules["cython compilation"]
    SConsBuild --> AcadosSolver["acados MPC generation"]
```
Sources: [SConstruct:120-168](), [tools/op.sh:166-212](), [tools/setup_dependencies.sh:107-128]()

---

## 5.2 Testing Framework Overview

Testing in openpilot is centered around `pytest` and a custom test runner framework (`tools/test_runner.py`) [tools/test_runner.py:1-211]() that handles parallel test suite discovery, fixture scheduling, and output capture. Test cases inherit from `OpenpilotTestCase` defined in `openpilot/common/test.py` [openpilot/common/test.py:24-79]().

To guarantee test determinism and prevent inter-process state leakage, `OpenpilotTestCase` instantiates an isolated `OpenpilotPrefix` for every individual test case [openpilot/common/test.py:61-78](). Furthermore, fuzzy testing decorators (`openpilot/common/fuzzy.py`) are utilized in test suites such as `TestCarInterfaces` to validate robustness against random car frame inputs and capnproto serialization bounds [openpilot/selfdrive/car/tests/test_car_interfaces.py:26-37]().

For details, see [Testing Framework Overview](#5.2).

### Testing Framework Code Entities
```mermaid
graph TD
    TestRunner["tools/test_runner.py:collect()"] --> TestSuite["unittest.TestSuite"]
    TestSuite --> TestCase["openpilot.common.test.OpenpilotTestCase"]
    TestCase --> Prefix["openpilot.common.prefix.OpenpilotPrefix"]
    TestCase --> CarInterfaceTest["openpilot.selfdrive.car.tests.test_car_interfaces.TestCarInterfaces"]
    CarInterfaceTest --> Fuzzy["openpilot.common.fuzzy.fuzzy_test()"]
```
Sources: [tools/test_runner.py:137-178](), [openpilot/common/test.py:24-79](), [openpilot/selfdrive/car/tests/test_car_interfaces.py:24-37]()

---

## 5.3 Hardware Testing on Device

On-device hardware integration testing is driven by system integration scripts such as `test_onroad.py`, verifying power draw, CPU and memory budgets, camera synchronization, and communication daemons (`sensord`, `pandad`) on physical comma hardware (`COMMA_HARDWARE`) [openpilot/common/test.py:9-10](). 

These tests execute directly on target devices to ensure strict real-time timing constraints, encoder serialization performance, and thermal management rules are satisfied under live operating conditions.

For details, see [Hardware Testing on Device](#5.3).

Sources: [openpilot/common/test.py:9-10]()

---

## 5.4 Process Replay Testing

The `process_replay` framework provides deterministic regression testing by passing recorded log segments through individual daemons in isolation. It intercepts messages via `ReplayContext`, matches outputs against reference expectations defined in `ProcessConfig`, and flags regressions in control decisions or sensor processing.

For details, see [Process Replay Testing](#5.4).

Sources: [.github/workflows/tests.yaml:113-129]()

---

## 5.5 Model Testing and Validation

Machine learning validation is managed via `model_replay` and associated test harnesses, which test driving and driver monitoring neural network outputs against reference baselines. These suites validate execution timing, precision, and policy compliance across successive model iterations.

For details, see [Model Testing and Validation](#5.5).

Sources: [RELEASES.md:1-160]()

---

## 5.6 CI/CD Pipeline

Continuous integration combines GitHub Actions for software unit tests, linting, and PR automation with Jenkins for hardware-in-the-loop (HIL) testing on physical devices [.github/workflows/tests.yaml:1-176](). Static analysis and style rules are strictly enforced through `scripts/lint/lint.sh` and Ruff configurations specified in `pyproject.toml` [pyproject.toml:112-145]().

For details, see [CI/CD Pipeline](#5.6).

Sources: [.github/workflows/tests.yaml:1-176](), [pyproject.toml:112-145]()

---

## 5.7 Release Packaging and Translations

Release packaging scripts (`build_release.sh`, `build_stripped.sh`, `release_files.py`) bundle openpilot for OTA distribution, managing Git LFS assets and binary stripping. Translation pipelines utilize `update_translations.py` and `.po` catalogs to handle internationalization across the UI.

For details, see [Release Packaging and Translations](#5.7).

Sources: [SConstruct:23]()

---

## 5.8 Simulation and Car Porting Tools

Simulation tools such as the MetaDrive bridge [pyproject.toml:73]() enable end-to-end testing without physical hardware. Car porting utilities (`auto_fingerprint.py`, `test_car_model.py`) automate vehicle identification and interface validation across supported makes and models [openpilot/selfdrive/car/tests/test_car_interfaces.py:25-37]().

For details, see [Simulation and Car Porting Tools](#5.8).

Sources: [pyproject.toml:73](), [openpilot/selfdrive/car/tests/test_car_interfaces.py:25-37]()

---

## 5.9 Documentation Site and Contributing

The documentation ecosystem in `docs/` houses conceptual guides, architecture notes, safety policies (`SAFETY.md`), and automatically generated reference material like `docs/CARS.md` [docs/CARS.md:1-25](). Contribution guidelines govern PR workflows and coding standards.

For details, see [Documentation Site and Contributing](#5.9).

Sources: [docs/CARS.md:1-25]()

---

# Page: Build System and Environment Setup

# Build System and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [openpilot/selfdrive/assets/prep-svg.sh](openpilot/selfdrive/assets/prep-svg.sh)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/selfdrive/test/scons_build_test.sh](openpilot/selfdrive/test/scons_build_test.sh)
- [openpilot/selfdrive/ui/translations/auto_translate.sh](openpilot/selfdrive/ui/translations/auto_translate.sh)
- [openpilot/system/camerad/test/stress_restart.sh](openpilot/system/camerad/test/stress_restart.sh)
- [openpilot/tools/sim/launch_openpilot.sh](openpilot/tools/sim/launch_openpilot.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/apply-pr.sh](scripts/apply-pr.sh)
- [scripts/checkout-pr.sh](scripts/checkout-pr.sh)
- [scripts/jenkins_loop_test.sh](scripts/jenkins_loop_test.sh)
- [scripts/launch_corolla.sh](scripts/launch_corolla.sh)
- [scripts/post-commit](scripts/post-commit)
- [scripts/retry.sh](scripts/retry.sh)
- [tools/op.sh](tools/op.sh)
- [tools/release/check-dirty.sh](tools/release/check-dirty.sh)
- [tools/release/check-submodules.sh](tools/release/check-submodules.sh)
- [tools/scripts/adb_ssh.sh](tools/scripts/adb_ssh.sh)
- [tools/setup.sh](tools/setup.sh)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the openpilot build system based on SCons, including compilation configuration, environment setup, code generation workflows, platform-specific configurations (`comma_arm64`/PC/macOS), the `op.sh` developer CLI, and environment setup scripts.

For information about testing infrastructure, see [Testing Framework Overview](#5.2). For CI/CD pipeline integration, see [CI/CD Pipeline](#5.6).

---

## SCons Build System Architecture

The openpilot build system uses **SCons** as its build orchestrator. The main build configuration is defined in `SConstruct`, which detects target platforms, configures compiler settings, includes vendored packages, and orchestrates C++, Cython, and ACADOS solver compilation.

### Platform Detection and Architecture Support

The build system supports four platform architectures, with specific logic for comma hardware:

| Architecture | Description | Detection Method |
|--------------|-------------|------------------|
| `comma_arm64` | Linux ARM64 on comma hardware (AGNOS) | Checks for `/AGNOS` file on `aarch64` [SConstruct:13-13](), [SConstruct:49-50]() |
| `aarch64` | Standard Linux ARM64 (PC) | `uname -m` returns `aarch64` [SConstruct:46-46](), [SConstruct:53-53]() |
| `x86_64` | Linux x86-64 (PC) | `uname -m` returns `x86_64` [SConstruct:46-46](), [SConstruct:54-54]() |
| `Darwin` | macOS ARM64 | `platform.system()` returns `Darwin` [SConstruct:47-48](), [SConstruct:55-55]() |

**Sources:** [SConstruct:13-56]()

### Build System Flow

The following diagram maps the high-level build flow to the specific SCons entities and scripts that manage them.

**Diagram: Build Orchestration and Code Entities**

```mermaid
graph TB
    SConstruct["SConstruct<br/>(Main Build File)"]
    
    subgraph "Platform Configuration"
        PlatformDetect["arch = uname -m / AGNOS check<br/>SConstruct:13-56"]
        CompilerSetup["env['CC'] = 'clang'<br/>SConstruct:179-180"]
        FlagsConfig["env.Append(CCFLAGS=arch_flags)<br/>SConstruct:185-186"]
    end
    
    subgraph "Build Environments"
        BaseEnv["Base Environment<br/>Environment(...)<br/>SConstruct:120-168"]
        CythonEnv["Cython Environment<br/>tools=['cython']<br/>SConstruct:166"]
    end
    
    subgraph "Subsystem Components"
        CommonBuild["common/<br/>SConstruct:156"]
        MsgqBuild["msgq_repo/<br/>SConstruct:157"]
        CerealBuild["cereal/gen/cpp<br/>SConstruct:150"]
        PandaBuild["selfdrive/pandad/<br/>SConstruct:158"]
    end
    
    subgraph "Build Artifacts"
        Binaries["C++ Binaries<br/>(camerad, ui, pandad)"]
        PythonExts["Cython Modules<br/>(.so / .cpp)"]
        GenCode["ACADOS Solvers<br/>(Generated C)"]
    end
    
    SConstruct --> PlatformDetect
    PlatformDetect --> CompilerSetup
    CompilerSetup --> FlagsConfig
    FlagsConfig --> BaseEnv
    BaseEnv --> CythonEnv
    
    BaseEnv --> CommonBuild
    BaseEnv --> MsgqBuild
    BaseEnv --> CerealBuild
    BaseEnv --> PandaBuild
    
    CythonEnv --> PythonExts
    BaseEnv --> Binaries
    BaseEnv --> GenCode
```

**Sources:** [SConstruct:1-212]()

---

## Build Environment Configuration

### Base Compiler Configuration

The build system uses **Clang** for compilation on comma hardware and standard system compilers elsewhere, with strict warning settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `CC` | `clang` (`comma_arm64`) | C compiler [SConstruct:179]() |
| `CXX` | `clang++` (`comma_arm64`) | C++ compiler [SConstruct:180]() |
| `CFLAGS` | `-std=gnu11` | C11 with GNU extensions [SConstruct:142]() |
| `CXXFLAGS` | `-std=c++1z` | C++17 [SConstruct:143]() |
| Optimization | `-O2` | Performance optimization [SConstruct:132]() |
| Debug | `-g` | Include debug symbols [SConstruct:129]() |
| Warnings | `-Werror` | Treat warnings as errors [SConstruct:134]() |

**Include Paths:**
The build system configures unified include paths (`CPPPATH`) accessible to all compilation units, including cereal generated headers and acados [SConstruct:144-154](). It also enforces a strict whitelist of system libraries (`allowed_system_libs`) to prevent silent reliance on non-vendored packages [SConstruct:83-102]().

**Sources:** [SConstruct:83-168]()

### Platform-Specific Configuration

Each platform requires specific compiler flags and library paths:

**AGNOS (`comma_arm64`):**
- CPU optimization: `-mcpu=cortex-a57` [SConstruct:184-185]()
- System libraries in `/usr/lib/aarch64-linux-gnu` [SConstruct:181-183]()
- `__COMMA_HARDWARE__` preprocessor define [SConstruct:184]()

**macOS (`Darwin`):**
- OpenGL framework library paths [SConstruct:188-190]()
- OpenGL deprecation warnings silenced [SConstruct:191-192]()

**Sources:** [SConstruct:177-193]()

---

## Environment Setup and Dependencies

### System Dependency Installation

The `tools/setup_dependencies.sh` script automates system-level package installation across supported Linux distributions (apt, dnf, yum, pacman, zypper, apk, xbps) and configures udev rules [tools/setup_dependencies.sh:22-105]().

**Udev Rules:**
Configures `11-openpilot.rules` for Panda, Panda Jungle, and ADB device access permissions [tools/setup_dependencies.sh:74-104]().

### Python Dependency Management and uv

openpilot manages Python environments using **uv** and `pyproject.toml` [tools/setup_dependencies.sh:107-128]().

**Core and Vendored Dependencies:**
- Core dependencies include `scons`, `numpy >=2.0`, and `pycapnp==2.1.0` [pyproject.toml:23-26]().
- Vendored native dependencies are integrated as comma packages (`comma-deps-capnproto`, `comma-deps-acados`, `comma-deps-ffmpeg`, `comma-deps-zstd`, `comma-deps-zeromq`, `comma-deps-raylib`) [pyproject.toml:28-37](), [pyproject.toml:52-52]().
- Git submodules (`msgq`, `opendbc`, `pandacan`, `rednose`, `teleoprtc`, `tinygrad`) are linked via `uv.sources` [pyproject.toml:75-82](), [pyproject.toml:157-163]().

**Sources:** [pyproject.toml:1-163](), [tools/setup_dependencies.sh:1-153]()

---

## MPC Solver Generation (acados)

openpilot uses **acados** to generate efficient C code for Model Predictive Control (MPC) solvers.

### Workflow
The build system integrates the acados toolchain by configuring environment variables within SCons:
- `ACADOS_SOURCE_DIR`
- `ACADOS_PYTHON_INTERFACE_PATH`
- `TERA_PATH` [SConstruct:124-126]()

These environment settings enable the template-based code generator to compile custom MPC solvers during the SCons build pass, pulling headers from `acados_include_dirs` (`blasfeo` and `hpipm`) [SConstruct:76-80]().

**Sources:** [SConstruct:76-80](), [SConstruct:124-127](), [pyproject.toml:30-30]()

---

## Developer CLI and Setup Scripts

### The `op.sh` Developer CLI
The `tools/op.sh` utility provides a unified CLI for developer workflows, managing environment validation (`op_check_openpilot_dir`, `op_check_git`, `op_check_os`, `op_check_venv`) and subcommand orchestration [tools/op.sh:84-164]().

**Diagram: Development Setup Flow**

```mermaid
graph TD
    Start["op.sh setup"] --> Submodules["git submodule update --init --recursive<br/>tools/op.sh:188"]
    Submodules --> SysDeps["tools/setup_dependencies.sh<br/>tools/op.sh:198"]
    SysDeps --> UV["uv sync --frozen --all-extras<br/>tools/setup_dependencies.sh:126"]
    UV --> LFS["git lfs pull<br/>tools/op.sh:207"]
    LFS --> Success["Environment Ready"]
```

**Sources:** [tools/op.sh:1-212](), [tools/setup_dependencies.sh:1-153]()

### PC Installer (`setup.sh`)
For new development machines, `tools/setup.sh` clones the repository and invokes the `op` setup pipeline [tools/setup.sh:114-151](). It includes safety checks to prevent execution on AGNOS hardware (`/AGNOS`) [tools/setup.sh:36-41]().

**Sources:** [tools/setup.sh:1-151]()

---

## Build Options and Optimization

### Command-Line Options
- `--ccflags`: Pass arbitrary flags to the compiler [SConstruct:21]().
- `--verbose`: Show full build commands [SConstruct:22]().
- `--minimal`: Build only the minimum required components to run openpilot, omitting tests and tools [SConstruct:24-28]().

### Build Speed and Caching
- **Parallel Jobs:** Automatically configures job count based on CPU cores (halved when running outside CI) [SConstruct:19-19]().
- **Decider:** Uses `MD5-timestamp` to track file modification status efficiently [SConstruct:17-17]().

**Sources:** [SConstruct:15-28]()

---

# Page: Testing Framework Overview

# Testing Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/tests/test_messaging.py](openpilot/cereal/messaging/tests/test_messaging.py)
- [openpilot/cereal/messaging/tests/test_pub_sub_master.py](openpilot/cereal/messaging/tests/test_pub_sub_master.py)
- [openpilot/common/fuzzy.py](openpilot/common/fuzzy.py)
- [openpilot/common/prefix.h](openpilot/common/prefix.h)
- [openpilot/common/test.py](openpilot/common/test.py)
- [openpilot/selfdrive/car/tests/test_car_interfaces.py](openpilot/selfdrive/car/tests/test_car_interfaces.py)
- [openpilot/selfdrive/locationd/lagd.py](openpilot/selfdrive/locationd/lagd.py)
- [openpilot/selfdrive/locationd/test/test_lagd.py](openpilot/selfdrive/locationd/test/test_lagd.py)
- [openpilot/selfdrive/test/process_replay/test_fuzzy.py](openpilot/selfdrive/test/process_replay/test_fuzzy.py)
- [openpilot/selfdrive/ui/tests/test_soundd.py](openpilot/selfdrive/ui/tests/test_soundd.py)
- [openpilot/system/athena/tests/helpers.py](openpilot/system/athena/tests/helpers.py)
- [openpilot/system/hardware/tests/test_power_monitoring.py](openpilot/system/hardware/tests/test_power_monitoring.py)
- [openpilot/system/loggerd/deleter.py](openpilot/system/loggerd/deleter.py)
- [openpilot/system/loggerd/tests/test_deleter.py](openpilot/system/loggerd/tests/test_deleter.py)
- [openpilot/system/loggerd/tests/test_uploader.py](openpilot/system/loggerd/tests/test_uploader.py)
- [openpilot/tools/lib/tests/test_logreader.py](openpilot/tools/lib/tests/test_logreader.py)
- [openpilot/tools/sim/tests/test_sim_bridge.py](openpilot/tools/sim/tests/test_sim_bridge.py)
- [tools/test_runner.py](tools/test_runner.py)

</details>



## Purpose and Scope

This document details the testing framework and execution infrastructure used across the openpilot codebase. It covers the `unittest`/`pytest`-compatible architecture centered around `OpenpilotTestCase`, IPC and environment isolation via `OpenpilotPrefix`, parallel test execution through `tools/test_runner.py`, and systematic data generation with fuzzy testing helpers (`openpilot/common/fuzzy.py`).

For related testing subsystems, see:
- Hardware integration tests on device: [5.3 Hardware Testing on Device]()
- Deterministic process replay: [5.4 Process Replay Testing]()
- Machine learning model validation: [5.5 Model Testing and Validation]()
- CI/CD pipeline orchestration: [5.6 CI/CD Pipeline]()

## Core Testing Architecture and Isolation

openpilot tests run in a distributed environment where multiple daemons communicate via `cereal` message queues (`msgq`) in shared memory (`/dev/shm`) and store configurations in `Params`. To prevent cross-test interference during parallel execution, tests use `OpenpilotTestCase` [openpilot/common/test.py:24-123]() and `OpenpilotPrefix` [openpilot/common/prefix.h:10-43]().

### Natural Language to Code Entity Mapping: Testing Core

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **Test Case Base** | `OpenpilotTestCase` | [openpilot/common/test.py:24-123]() |
| **IPC Prefix Isolation** | `OpenpilotPrefix` | [openpilot/common/prefix.h:10-43]() |
| **Environment Sandbox** | `clean_env` | [openpilot/common/test.py:15-22]() |
| **Parallel Runner** | `test_runner.py` | [tools/test_runner.py:1-223]() |
| **Process Cleanup** | `manager_cleanup` | [openpilot/system/manager/manager.py]() |
| **Fuzzy Data Generator** | `Fuzzy` / `fuzzy_test` | [openpilot/common/fuzzy.py:33-185]() |

### Architecture Diagram: Test Isolation Lifecycle

```mermaid
graph TB
    subgraph "Execution Space"
        TR["test_runner.py<br/>tools/test_runner.py"]
        OTC["OpenpilotTestCase<br/>openpilot/common/test.py"]
    end

    subgraph "Isolation Layer"
        CE["clean_env()<br/>openpilot/common/test.py"]
        OP["OpenpilotPrefix<br/>openpilot/common/prefix.h"]
    end

    subgraph "Isolated System Resources"
        SHM["Shared Memory IPC<br/>/dev/shm/msgq_*"]
        PAR["Params Key-Value Store<br/>Params()"]
        CLN["manager_cleanup()<br/>openpilot/system/manager/manager.py"]
    end

    TR -->|"Executes Batch"| OTC
    OTC -->|"Wraps Run"| CE
    OTC -->|"Instantiates"| OP
    OP -->|"Creates Prefix"| SHM
    OP -->|"Isolates Paths"| PAR
    OTC -->|"Tears Down"| CLN
```

**Sources:** [openpilot/common/test.py:61-79](), [openpilot/common/prefix.h:10-43](), [tools/test_runner.py:180-211]()

## `OpenpilotTestCase` and Environment Isolation

The `OpenpilotTestCase` base class overrides `unittest.TestCase.run()` to guarantee an isolated environment for every test method [openpilot/common/test.py:61-79]().

### Key Mechanisms in `OpenpilotTestCase`
- **Environment Snapshots (`clean_env`)**: `clean_env()` captures `os.environ` prior to test execution and restores it upon completion, preventing global environment pollution [openpilot/common/test.py:15-22]().
- **Prefix Isolation (`OpenpilotPrefix`)**: Allocates a unique runtime identifier (`OPENPILOT_PREFIX`) and creates an isolated message queue directory (`/dev/shm/msgq_{prefix}`) [openpilot/common/prefix.h:10-24](). Upon destruction, it purges temporary files, download caches, and shared memory paths [openpilot/common/prefix.h:26-39]().
- **Cleanup and Garbage Collection**: Invokes `manager.manager_cleanup()` and forces a garbage collection cycle (`gc.collect()`) after each test to reclaim file descriptors and shared resources [openpilot/common/test.py:74-77]().

**Sources:** [openpilot/common/test.py:15-79](), [openpilot/common/prefix.h:10-43]()

## Parallel Test Runner (`test_runner.py`)

The custom test runner `tools/test_runner.py` discovers tests, groups them into batches, and executes them concurrently using `ProcessPoolExecutor` [tools/test_runner.py:4-197]().

### Natural Language to Code Entity Mapping: Test Runner

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **Test Collection** | `collect()` | [tools/test_runner.py:137-177]() |
| **Batch Partitioning** | `make_batches()` | [tools/test_runner.py:180-197]() |
| **Output Capture** | `Capture` | [tools/test_runner.py:38-68]() |
| **Result Recording** | `Result` | [tools/test_runner.py:73-123]() |

### Architecture Diagram: Parallel Execution Flow

```mermaid
graph LR
    subgraph "Collection & Batching"
        COL["collect()<br/>tools/test_runner.py"] --> BAT["make_batches()<br/>tools/test_runner.py"]
    end

    subgraph "Concurrency"
        BAT --> PPE["ProcessPoolExecutor<br/>concurrent.futures"]
        PPE --> RB["run_batch()<br/>tools/test_runner.py"]
    end

    subgraph "Execution & Capture"
        RB --> CAP["Capture<br/>tools/test_runner.py"]
        CAP --> RES["Result<br/>unittest.TestResult"]
    end
```

**Sources:** [tools/test_runner.py:38-123](), [tools/test_runner.py:137-197]()

## Systematic Fuzzy Testing (`openpilot/common/fuzzy.py`)

To stress-parse complex structs, Cap'n Proto messages, and car interfaces, openpilot utilizes a deterministic fuzzy testing engine [openpilot/common/fuzzy.py:33-185]().

### Key Fuzzy Components
- **`Fuzzy` Class**: Generates deterministic values (booleans, integers, floats, binary blobs, strings, and lists) based on a shared seed combined with the test ID [openpilot/common/fuzzy.py:33-168](). It interatively explores edge slots (such as bit shifts, zero, max/min limits, NaN/infinity) alongside random draws [openpilot/common/fuzzy.py:41-54]().
- **`fuzzy_test` Decorator**: Iterates a test method across a configured number of examples (`max_examples`), supplying an instance of `Fuzzy` to the test function [openpilot/common/fuzzy.py:170-185]().

**Sources:** [openpilot/common/fuzzy.py:33-185]()

## Subsystem Test Examples

The framework powers comprehensive unit and integration suites across openpilot modules:
- **Car Interfaces**: `TestCarInterfaces` uses `fuzzy_test` with `capnp_random_dict` to exercise vehicle platform handlers under boundary conditions [openpilot/selfdrive/car/tests/test_car_interfaces.py:24-69]().
- **Messaging Infrastructure**: `TestSubMaster` and `TestPubMaster` validate pub/sub zero-copy IPC semantics, timeout tracking, and conflation behavior over `msgq` [openpilot/cereal/messaging/tests/test_pub_sub_master.py:13-142]().
- **Power Monitoring**: `TestPowerMonitoring` tests battery capacity integration, offroad shutdown criteria, and voltage drop policies using mock clocks and `OpenpilotTestCase` [openpilot/system/hardware/tests/test_power_monitoring.py:29-161]().

**Sources:** [openpilot/selfdrive/car/tests/test_car_interfaces.py:24-69](), [openpilot/cereal/messaging/tests/test_pub_sub_master.py:13-142](), [openpilot/system/hardware/tests/test_power_monitoring.py:29-161]()

---

# Page: Hardware Testing on Device

# Hardware Testing on Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)

</details>



Hardware testing validates openpilot's behavior on actual TICI/TIZI/MICI devices, ensuring real-world performance, resource usage, and hardware integration meet specifications. These tests run the complete system stack including camera capture, sensor processing, model inference, and control loops, measuring CPU usage, memory consumption, power draw, and timing characteristics under realistic conditions on AGNOS-powered hardware.

## Testing Infrastructure Overview

Hardware tests execute on physical devices in a managed pool, coordinated by Jenkins. Tests validate both functional correctness and performance constraints, ensuring openpilot meets real-time requirements and resource budgets.

### Hardware Testing Architecture

```mermaid
graph TB
    subgraph "Jenkins Controller"
        Jenkinsfile["Jenkinsfile<br/>Test Orchestration"]
        DevicePool["Device Pool<br/>Lock Manager<br/>TICI/TIZI Resources"]
        LoopTest["jenkins_loop_test.sh<br/>Stress & Reliability"]
    end
    
    subgraph "Test Device (TICI/TIZI/MICI)"
        setup["setup_device_ci.sh<br/>Git Checkout<br/>Environment Setup"]
        
        subgraph "Test Categories"
            onroad["test_onroad.py<br/>25s Integrated Test<br/>CPU/Memory/Timing"]
            sensord_test["test_sensord.py<br/>IMU & Interrupt Validation"]
            power_test["test_power_draw.py<br/>Power Consumption (W)"]
            encoder_test["test_encoder.py<br/>Video Rotation & Encoding"]
        end
        
        subgraph "System Under Test"
            manager["manager.py<br/>Process Orchestration"]
            processes["openpilot Processes<br/>Full System Stack"]
            pandad["pandad<br/>SPI & CAN Communication"]
        end
        
        logs["rlog.zst<br/>qlog.zst<br/>Video Files"]
    end
    
    subgraph "Validation"
        metrics["Performance Metrics<br/>CPU Budgets<br/>Timing Tolerances"]
        results["Test Results<br/>GitHub PR Comments"]
    end
    
    Jenkinsfile -->|"SSH + Lock Resource"| DevicePool
    DevicePool -->|"Exclusive Access"| setup
    setup --> onroad
    setup --> sensord_test
    
    onroad --> manager
    manager --> processes
    processes --> pandad
    
    onroad --> logs
    
    logs --> metrics
    metrics --> results
    results --> Jenkinsfile
    LoopTest -->|"Trigger N Builds"| Jenkinsfile
```

**Sources:** [openpilot/selfdrive/test/test_onroad.py:107-168](), [openpilot/system/sensord/tests/test_sensord.py:60-86](), [Jenkinsfile:12-124]()

## Integrated System Test (test_onroad.py)

The `TestOnroad` class runs the complete openpilot stack for `TEST_DURATION` (25 seconds) and validates system behavior through log analysis [openpilot/selfdrive/test/test_onroad.py:35, 107-109]().

### Test Execution Sequence

The `setup_class` method prepares the device by clearing existing logs and setting necessary parameters like `RecordFront` [openpilot/selfdrive/test/test_onroad.py:124-132](). It then spawns `manager.py` and waits for `carState` messages to confirm the system is operational [openpilot/selfdrive/test/test_onroad.py:137-144]().

| Phase | Action | Code Reference |
|-------|--------|----------------|
| **Setup** | Set `REPLAY=1`, `MSGQ_PREALLOC=1` | [openpilot/selfdrive/test/test_onroad.py:128-129]() |
| **Execution** | Start `system/manager/manager.py` | [openpilot/selfdrive/test/test_onroad.py:137-139]() |
| **Validation** | Wait for `carState` on `SubMaster` | [openpilot/selfdrive/test/test_onroad.py:141-144]() |
| **Cleanup** | Terminate manager process | [openpilot/selfdrive/test/test_onroad.py:153-157]() |

**Sources:** [openpilot/selfdrive/test/test_onroad.py:107-161]()

### Resource Budgets

The test enforces strict CPU budgets defined in the `PROCS` dictionary [openpilot/selfdrive/test/test_onroad.py:39-73](). Total CPU usage across all 8 cores should not exceed `MAX_TOTAL_CPU` (350.0) [openpilot/selfdrive/test/test_onroad.py:38]().

| Process Name | Budget (%) | Role |
|--------------|------------|------|
| `openpilot.selfdrive.car.card` | 26.0 | Vehicle CAN Interface [openpilot/selfdrive/test/test_onroad.py:43]() |
| `openpilot.selfdrive.modeld.modeld` | 22.0 | Driving Model Execution [openpilot/selfdrive/test/test_onroad.py:51]() |
| `openpilot.selfdrive.ui.ui` | 40.0 | Graphics Rendering [openpilot/selfdrive/test/test_onroad.py:48]() |
| `openpilot.selfdrive.locationd.locationd` | 25.0 | Localization & Fusion [openpilot/selfdrive/test/test_onroad.py:56]() |
| `openpilot.system.loggerd.uploader` | 15.0 | Log Cloud Upload [openpilot/selfdrive/test/test_onroad.py:68]() |
| `./pandad` | 40.0 | SPI communication to Panda [openpilot/selfdrive/test/test_onroad.py:70]() |

**Sources:** [openpilot/selfdrive/test/test_onroad.py:38-73]()

### Timing and Frequency Validation

The `TIMINGS` dictionary specifies allowed jitter and relative standard deviation for message intervals [openpilot/selfdrive/test/test_onroad.py:75-93](). `test_service_frequencies` ensures each service publishes at its expected rate defined in `SERVICE_LIST` [openpilot/selfdrive/test/test_onroad.py:174-185]().

**Sources:** [openpilot/selfdrive/test/test_onroad.py:75-93](), [openpilot/selfdrive/test/test_onroad.py:174-185]()

## Power Draw and Thermal Testing

The `TestPowerDraw` class measures the incremental power consumption of specific processes by starting them individually and sampling the device power monitor [openpilot/selfdrive/test/test_power_draw.py:44-46, 107-115]().

### Power Consumption Budgets
Power is measured in Watts (W) using `get_power()` from the hardware power monitor [openpilot/selfdrive/test/test_power_draw.py:16, 100]().

| Process Group | Expected Power (W) | Code Reference |
|---------------|-------------------|----------------|
| `camerad` | 1.65 | [openpilot/selfdrive/test/test_power_draw.py:37]() |
| `modeld` | 1.50 | [openpilot/selfdrive/test/test_power_draw.py:38]() |
| `dmonitoringmodeld` | 0.65 | [openpilot/selfdrive/test/test_power_draw.py:39]() |
| `encoderd` | 0.23 | [openpilot/selfdrive/test/test_power_draw.py:40]() |

**Sources:** [openpilot/selfdrive/test/test_power_draw.py:36-41, 100-128]()

## Sensor and Camera Hardware Validation

### Sensor Hardware Testing
The `TestSensord` suite validates the IMU stack on device hardware, specifically targeting the LSM6DS3 sensor [openpilot/system/sensord/tests/test_sensord.py:60, 91]().
*   **Interrupt Validation**: Monitors `/sys/kernel/irq/{irq}/per_cpu_count` to ensure hardware interrupts are generated [openpilot/system/sensord/tests/test_sensord.py:26-29, 169-188]().
*   **LSM6DS3 Timing**: Verifies measurements are published at 104Hz with a standard deviation < 2.0ms [openpilot/system/sensord/tests/test_sensord.py:91-114]().

### Camera System Testing
`TestCamerad` ensures camera stability and synchronization on TICI hardware [openpilot/system/camerad/test/test_camerad.py:75-76]().
*   **Exposure Stability**: Checks that exposure converges and stays within `EXPOSURE_RANGE` (0.15 - 0.35) [openpilot/system/camerad/test/test_camerad.py:18, 84-102]().
*   **Frame Sync**: Validates that `narrowRoadCameraState` and `wideRoadCameraState` are synchronized within 1.1ms [openpilot/system/camerad/test/test_camerad.py:108-119]().
*   **Cabin Stagger**: Ensures the cabin camera is staggered by ~25ms from the road cameras [openpilot/system/camerad/test/test_camerad.py:121-125]().

**Sources:** [openpilot/system/sensord/tests/test_sensord.py:26-114](), [openpilot/system/camerad/test/test_camerad.py:18, 84-125]()

## Panda and SPI Communication Testing

The SPI interface between the SoC and the Panda microcontroller is a critical hardware path tested for corruption and latency [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:18-28]().

*   **SPI Corruption**: Tests the system's resilience to SPI errors by injecting `SPI_ERR_PROB` and verifying message validity [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:23, 61]().
*   **Loopback Validation**: `TestBoarddLoopback` sends random CAN messages and verifies they are correctly received back through the Panda loopback mode [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py:75-84, 101-107]().
*   **Recovery**: `TestPandad` validates the ability to recover the Panda from DFU mode or bad bootstub states [openpilot/selfdrive/pandad/tests/test_pandad.py:48-91]().

**Sources:** [openpilot/selfdrive/pandad/tests/test_pandad_spi.py:23-61](), [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py:75-120](), [openpilot/selfdrive/pandad/tests/test_pandad.py:48-91]()

## Code Entity Map

The following diagram maps high-level hardware testing concepts to their specific code implementations and configuration constants.

```mermaid
graph TD
    subgraph "Testing Logic"
        Onroad["TestOnroad<br/>test_onroad.py"]
        SensordTest["TestSensord<br/>test_sensord.py"]
        PowerDraw["TestPowerDraw<br/>test_power_draw.py"]
        CameraTest["TestCamerad<br/>test_camerad.py"]
        EncoderTest["TestEncoder<br/>test_encoder.py"]
    end

    subgraph "Budgets & Specs"
        CPUBudget["PROCS (CPU %)<br/>test_onroad.py"]
        PowerBudget["PROCS (Watts)<br/>test_power_draw.py"]
        SensorSpec["SENSOR_CONFIGS<br/>test_sensord.py"]
        CamSpec["EXPOSURE_RANGE<br/>test_camerad.py"]
    end

    subgraph "Hardware Abstractions"
        IRQ["get_irq_count()<br/>test_sensord.py"]
        PwrMon["get_power()<br/>power_monitor.py"]
        ProcCfg["managed_processes<br/>process_config.py"]
        PandaDFU["PandaDFU<br/>test_pandad.py"]
    end

    Onroad --> CPUBudget
    SensordTest --> SensorSpec
    SensordTest --> IRQ
    PowerDraw --> PowerBudget
    PowerDraw --> PwrMon
    CameraTest --> CamSpec
    Onroad --> ProcCfg
    PowerDraw --> ProcCfg
    EncoderTest --> ProcCfg
```

**Sources:** [openpilot/selfdrive/test/test_onroad.py:39-93](), [openpilot/selfdrive/test/test_power_draw.py:36-41](), [openpilot/system/sensord/tests/test_sensord.py:19-29](), [openpilot/system/camerad/test/test_camerad.py:18](), [openpilot/selfdrive/pandad/tests/test_pandad.py:11-14]()

---

# Page: Process Replay Testing

# Process Replay Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/common/git.py](openpilot/common/git.py)
- [openpilot/common/stat_live.py](openpilot/common/stat_live.py)
- [openpilot/selfdrive/controls/lib/drive_helpers.py](openpilot/selfdrive/controls/lib/drive_helpers.py)
- [openpilot/selfdrive/controls/lib/longitudinal_planner.py](openpilot/selfdrive/controls/lib/longitudinal_planner.py)
- [openpilot/selfdrive/controls/plannerd.py](openpilot/selfdrive/controls/plannerd.py)
- [openpilot/selfdrive/modeld/fill_model_msg.py](openpilot/selfdrive/modeld/fill_model_msg.py)
- [openpilot/selfdrive/test/process_replay/migration.py](openpilot/selfdrive/test/process_replay/migration.py)
- [openpilot/selfdrive/test/process_replay/process_replay.py](openpilot/selfdrive/test/process_replay/process_replay.py)
- [openpilot/selfdrive/test/process_replay/test_processes.py](openpilot/selfdrive/test/process_replay/test_processes.py)
- [openpilot/selfdrive/ui/body/animations.py](openpilot/selfdrive/ui/body/animations.py)
- [openpilot/system/loggerd/tests/test_loggerd.py](openpilot/system/loggerd/tests/test_loggerd.py)
- [openpilot/system/manager/manager.py](openpilot/system/manager/manager.py)
- [openpilot/system/manager/process.py](openpilot/system/manager/process.py)
- [openpilot/system/manager/process_config.py](openpilot/system/manager/process_config.py)
- [openpilot/system/tombstoned.py](openpilot/system/tombstoned.py)
- [openpilot/tools/clip/run.py](openpilot/tools/clip/run.py)

</details>



Process replay testing is a deterministic regression testing framework that validates individual openpilot processes by replaying recorded log data and comparing outputs against reference logs. This ensures code changes do not introduce unintended behavioral changes in critical daemons like `controlsd`, `plannerd`, and `locationd`.

For hardware-level testing on actual devices, see [Hardware Testing on Device](#5.3). For neural network validation, see [Model Testing and Validation](#5.5).

## Purpose and Scope

The process replay framework provides:
- **Deterministic execution**: Processes receive identical inputs across test runs via fake messaging.
- **Isolated testing**: Each process runs independently in a controlled environment using `OpenpilotPrefix` to sandbox filesystem and IPC [openpilot/selfdrive/test/process_replay/process_replay.py:144-144]().
- **Output validation**: Comparison of process outputs against known-good references with defined tolerances [openpilot/selfdrive/test/process_replay/process_replay.py:35-36]().
- **Log Compatibility**: A migration framework ensures legacy logs can be replayed through modern process logic [openpilot/selfdrive/test/process_replay/migration.py:33-58]().

Sources: [openpilot/selfdrive/test/process_replay/process_replay.py:35-50](), [openpilot/selfdrive/test/process_replay/migration.py:33-58]()

## Architecture Overview

The following diagram bridges high-level testing concepts to specific code entities within the replay framework.

### System to Code Entity Mapping
```mermaid
graph TB
    subgraph "ExecutionOrchestration"
        PCFG["ProcessConfig"]
        PCONT["ProcessContainer"]
        RC["ReplayContext"]
        PCFG --> PCONT
        PCONT --> RC
    end
    
    subgraph "MessagingAndInterception"
        FEH["fake_event_handle"]
        TFE["toggle_fake_events"]
        RC --> TFE
        RC --> FEH
    end
    
    subgraph "DataPreparation"
        MA["migrate_all"]
        MOP["MigrationOps"]
        MA --> MOP
    end
    
    subgraph "TargetProcesses"
        Target["controlsd / plannerd / locationd<br/>managed_processes"]
        PCONT --> Target
    end
    
    MOP --> PCONT
```

Sources: [openpilot/selfdrive/test/process_replay/process_replay.py:51-141](), [openpilot/selfdrive/test/process_replay/migration.py:33-58]()

## Core Implementation

### ProcessConfig and Container
Testing behavior for each process is defined via `ProcessConfig`. This class specifies which messages the process publishes (`pubs`), subscribes to (`subs`), and which messages to ignore during comparison [openpilot/selfdrive/test/process_replay/process_replay.py:118-135]().

The `ProcessContainer` manages the lifecycle of the process under test, including setting up the `OpenpilotPrefix` environment, initializing `VisionIpcServer` for camera-dependent processes, and handling the message queue [openpilot/selfdrive/test/process_replay/process_replay.py:142-208]().

### ReplayContext and Message Interception
The `ReplayContext` is responsible for intercepting standard `messaging` calls. It enables "fake events," which allow the test runner to synchronize message delivery [openpilot/selfdrive/test/process_replay/process_replay.py:51-77]().

- **`send_sync`**: Blocks until the process calls `recv`, then sends the next message from the log [openpilot/selfdrive/test/process_replay/process_replay.py:92-96]().
- **`unlock_sockets`**: Releases blocked sockets to allow process termination or state transitions [openpilot/selfdrive/test/process_replay/process_replay.py:98-104]().

Sources: [openpilot/selfdrive/test/process_replay/process_replay.py:118-135](), [openpilot/selfdrive/test/process_replay/process_replay.py:142-168](), [openpilot/selfdrive/test/process_replay/process_replay.py:92-115]()

## Log Migration Framework

Because openpilot's Cap'n Proto schemas evolve, the `migration.py` module provides a mechanism to upgrade old logs to the current format before replaying them.

### Migration Logic
Migrations are defined using the `@migration` decorator, which specifies required input messages and the resulting product [openpilot/selfdrive/test/process_replay/migration.py:95-103](). 

Key migration functions include:
- **`migrate_longitudinalPlan`**: Recalculates acceleration targets and stop signals from raw plan data [openpilot/selfdrive/test/process_replay/migration.py:117-135]().
- **`migrate_drivingModelData`**: Converts `modelV2` outputs into the modern `drivingModelData` format [openpilot/selfdrive/test/process_replay/migration.py:147-161]().
- **`migrate_carState`**: Handles legacy fields and safety flags for various car makes (Toyota, Ford, Hyundai, GM) [openpilot/selfdrive/test/process_replay/migration.py:41-41]().

### Data Flow for Migration
```mermaid
graph LR
    Log["Raw LogReader Data"] --> MA["migrate_all"]
    subgraph "MigrationFunctions"
        MA --> M1["migrate_carParams"]
        MA --> M2["migrate_controlsState"]
        MA --> M3["migrate_longitudinalPlan"]
    end
    M1 --> MOPS["MigrationOps"]
    M2 --> MOPS
    M3 --> MOPS
    MOPS --> Final["Upgraded LogIterable"]
```

Sources: [openpilot/selfdrive/test/process_replay/migration.py:33-58](), [openpilot/selfdrive/test/process_replay/migration.py:117-161]()

## Regression Detection

The framework detects regressions by comparing replayed output messages against a reference log. 

1. **Output Capture**: The `ProcessOutputCapture` class (linked via `LauncherWithCapture`) intercepts all messages published by the process during replay [openpilot/selfdrive/test/process_replay/process_replay.py:41-49]().
2. **Field Filtering**: Certain fields (like timestamps or specific event IDs) are ignored to prevent false positives [openpilot/selfdrive/test/process_replay/test_processes.py:125-125]().
3. **Tolerance**: For floating-point values (common in model outputs and control logic), a `NUMPY_TOLERANCE` of `1e-2` is applied to account for CPU architecture differences [openpilot/selfdrive/test/process_replay/process_replay.py:35-36]().

### Supported Processes
The following processes are currently validated via this framework:
- `controlsd`, `radard`, `plannerd`, `calibrationd`, `dmonitoringd`, `locationd`, `paramsd`, `ubloxd`, `torqued`, `modeld`, `dmonitoringmodeld` [openpilot/selfdrive/test/process_replay/test_processes.py:132-132]().

Sources: [openpilot/selfdrive/test/process_replay/process_replay.py:35-49](), [openpilot/selfdrive/test/process_replay/test_processes.py:125-132]()

---

# Page: Model Testing and Validation

# Model Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/controls/controlsd.py](openpilot/selfdrive/controls/controlsd.py)
- [openpilot/selfdrive/modeld/models/dmonitoring_model.onnx](openpilot/selfdrive/modeld/models/dmonitoring_model.onnx)
- [openpilot/selfdrive/monitoring/policy.py](openpilot/selfdrive/monitoring/policy.py)
- [openpilot/selfdrive/monitoring/test_monitoring.py](openpilot/selfdrive/monitoring/test_monitoring.py)
- [openpilot/selfdrive/test/process_replay/model_replay.py](openpilot/selfdrive/test/process_replay/model_replay.py)
- [openpilot/tools/jotpluggler/layouts/driver-monitoring-debug.json](openpilot/tools/jotpluggler/layouts/driver-monitoring-debug.json)
- [scripts/ci_results.py](scripts/ci_results.py)

</details>



## Purpose and Scope

This document describes the testing and validation methodology for machine learning models in openpilot, specifically the driving model (`modeld`) and driver monitoring model (`dmonitoringmodeld`). It covers how model outputs and execution performance are validated against reference baselines using the `model_replay` utility, execution timing validation, automated plot generation for regressions, and integration with `GithubUtils` for CI reporting.

For testing of non-model processes (e.g., `controlsd`, `plannerd`), see [Process Replay Testing](#5.4).

Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:1-42]()

## Model Replay Architecture

The `model_replay.py` tool provides deterministic validation of model execution. It replays recorded camera frames and sensor data through the ML processes and compares the resulting logs against a known "master" reference [openpilot/selfdrive/test/process_replay/model_replay.py:3-21]().

### Data Flow and Code Entities
The following diagram maps the testing steps to the specific code entities in `model_replay.py` and the supporting `process_replay` framework.

```mermaid
graph TB
    subgraph "Input Configuration"
        Config["TEST_ROUTE: 98395b7c5b27882e|0000002b--2686b5a2d0<br/>SEGMENT: 1<br/>START_FRAME: 0, END_FRAME: 60"]
    end
    
    subgraph "Data Loading & Preparation"
        LR["LogReader(rlog.zst)"]
        FR["FrameReader(video.hevc)"]
        Trim["trim_logs()"]
        
        Config --> LR
        Config --> FR
        LR --> Trim
    end
    
    subgraph "Model Execution Core"
        RP["replay_process()"]
        M_Cfg["get_process_config('modeld')"]
        DM_Cfg["get_process_config('dmonitoringmodeld')"]
        
        Trim --> RP
        FR --> RP
        M_Cfg --> RP
        DM_Cfg --> RP
    end
    
    subgraph "Validation Logic"
        Timing["EXEC_TIMINGS Validation"]
        Comp["compare_logs()"]
        Plot["generate_report()"]
        
        RP --> Timing
        RP --> Comp
        Comp --> Plot
    end

    subgraph "CI Integration"
        GH["GithubUtils.comment_on_pr()"]
        Plot --> GH
    end
```
Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:23-41](), [openpilot/selfdrive/test/process_replay/model_replay.py:132-160](), [openpilot/selfdrive/test/process_replay/process_replay.py:18-19]()

### Log Trimming and Setup
To ensure deterministic results, `model_replay` performs specific setup on the input logs:
1. **`trim_logs()`**: Extracts a specific window of messages (60 frames) based on camera state counts to minimize processing time while ensuring enough data for convergence [openpilot/selfdrive/test/process_replay/model_replay.py:132-147]().
2. **Initial State Injection**: Essential messages like `extrinsicsCalibration` and `deviceState` are manually inserted at the start of the replay buffer to provide the model with necessary spatial context [openpilot/selfdrive/test/process_replay/model_replay.py:161-163]().

Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:132-163]()

## Hardware Performance Validation

A critical part of model validation is ensuring that changes do not exceed the real-time compute budget of the target hardware (e.g., comma 3/3X or Chestnut eGPU). `model_replay` enforces strict execution timing thresholds defined in `EXEC_TIMINGS` [openpilot/selfdrive/test/process_replay/model_replay.py:37-41]().

| Model Process | Instant Max Latency (s) | Average Max Latency (s) | Chestnut Average Max (s) |
| :--- | :--- | :--- | :--- |
| `modelV2` | 0.05 | 0.03 | 0.05 |
| `driverStateV2` | 0.05 | 0.018 | 0.018 |

If a pull request exceeds these limits, the `model_replay` check fails in CI, preventing performance regressions that could lead to dropped frames on device.

Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:37-41]()

## Automated Regression Reporting

When `model_replay` detects a mismatch between the proposed changes and the master reference, it generates visual reports via `generate_report()` and comments on GitHub PRs via `comment_replay_report()` [openpilot/selfdrive/test/process_replay/model_replay.py:66-130]().

### Plot Generation
The `generate_report()` function creates comparison plots for key model outputs [openpilot/selfdrive/test/process_replay/model_replay.py:66-89]():
- **Driving Model (`modelV2`)**: `velocity.x`, `desiredCurvature`, `desiredAcceleration`, `leadsV3.x`, `laneLines.y`, and state probabilities (`desireState`, `gasPressProbs`) [openpilot/selfdrive/test/process_replay/model_replay.py:67-76]().
- **Driver Monitoring (`driverStateV2`)**: `wheelOnRightProb`, `faceProb`, `faceOrientation0`, `leftBlinkProb`, `phoneProb`, and `sleepProb` [openpilot/selfdrive/test/process_replay/model_replay.py:77-85]().

### GithubUtils Integration
For Pull Requests, the system uses `GithubUtils` to upload artifacts and comment on the PR [openpilot/selfdrive/test/process_replay/model_replay.py:105-130]():
1. **File Upload**: Plots and full replay logs are uploaded to an Azure-backed storage bucket (e.g., `model_replay_master`) [openpilot/selfdrive/test/process_replay/model_replay.py:34](), [openpilot/selfdrive/test/process_replay/model_replay.py:116-123]().
2. **PR Comment**: A table is generated showing the differences. If a plot is bit-identical, it is hidden in a collapsed "All Plots" section; if there is a difference, it is highlighted in the "Model Replay Differences" section [openpilot/selfdrive/test/process_replay/model_replay.py:125-130]().

```mermaid
sequenceDiagram
    participant MR as "model_replay.py"
    participant PL as "Matplotlib"
    participant GH as "GithubUtils"
    participant PR as "GitHubPR"

    MR->>PL: "generate_report(proposed, master)"
    PL-->>MR: ".png plot files"
    MR->>GH: "upload_files(DATA_BUCKET, plots)"
    MR->>GH: "upload_file(DATA_BUCKET, log_zst)"
    MR->>GH: "comment_on_pr(diff_table)"
    GH->>PR: "Post comment with image links"
```
Sources: [openpilot/selfdrive/test/process_replay/model_replay.py:46-55](), [openpilot/selfdrive/test/process_replay/model_replay.py:105-130]()

## Driver Monitoring Policy Validation

While `model_replay` validates the raw model outputs, the `DriverMonitoring` policy logic defined in `openpilot/selfdrive/monitoring/policy.py` is rigorously tested via `test_monitoring.py`. This ensures that the state machine (awareness levels, alert escalation, and lockouts) reacts correctly to model signals and driver interactions [openpilot/selfdrive/monitoring/test_monitoring.py:51-63]().

### Key Test Scenarios
- **Attentive Driver (`test_fully_aware_driver`)**: Validates that a face with high probability and low blink probability results in `AlertLevel.none` under the vision policy [openpilot/selfdrive/monitoring/test_monitoring.py:67-70]().
- **Distracted Lockout (`test_distracted_lockout`)**: Simulates sustained distraction past the red alert timeout to ensure the system triggers a lockout and increments `lockout_count` [openpilot/selfdrive/monitoring/test_monitoring.py:86-91]().
- **Invisible Driver (`test_invisible_lockout`)**: Validates the automatic fallback to `MonitoringPolicy.wheeltouch` when no face is detected continuously, leading to appropriate timeouts and lockouts [openpilot/selfdrive/monitoring/test_monitoring.py:94-98]().
- **Normal Driver Recovery (`test_normal_driver`)**: Tests recovery behavior when a distracted driver returns to paying attention or touches the steering wheel [openpilot/selfdrive/monitoring/test_monitoring.py:115-126]().

Sources: [openpilot/selfdrive/monitoring/policy.py:131-161](), [openpilot/selfdrive/monitoring/test_monitoring.py:51-126]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/repo-maintenance.yaml](.github/workflows/repo-maintenance.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [Jenkinsfile](Jenkinsfile)
- [docs/README.md](docs/README.md)
- [docs/assets/comma-logo.png](docs/assets/comma-logo.png)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)

</details>



This document provides a high-level overview of openpilot's continuous integration and continuous deployment (CI/CD) pipeline, which handles automated testing, building, static analysis, and hardware-in-the-loop (HIL) validation. The pipeline combines GitHub Actions for software testing, code formatting, and linting with Jenkins for device-specific hardware testing.

For information about the testing framework itself, see [Testing Framework Overview](#5.2). For details about model validation specifically, see [Model Testing and Validation](#5.5).

## Overview

openpilot's CI/CD infrastructure splits responsibilities across two primary execution environments: GitHub Actions processes lightweight tasks, repository maintenance, unit tests, and process replay simulations on standard runners, while Jenkins coordinates device provisioning and execution against physical comma hardware.

### High-Level Pipeline Architecture

The following diagram illustrates how developer contributions flow through GitHub Actions validation checks and optional Jenkins device verification gates before reaching integration branches.

```mermaid
graph TB
    subgraph "Code Submission"
        [PR] "Pull Request / Push"
        [GH] "GitHub Repository"
    end
    
    subgraph "GitHub Actions Workers"
        [LINT] "scripts/lint/lint.sh"
        [TEST] "tools/op.sh test"
        [REPLAY] "openpilot/selfdrive/test/process_replay/test_processes.py"
        [RELEASE] "build_stripped.sh"
    end
    
    subgraph "Jenkins HIL Orchestrator"
        [JENKINS] "Jenkinsfile"
        [DEVICE] "setup_device_ci.sh"
        [ONROAD] "openpilot/selfdrive/test/test_onroad.py"
    end
    
    [PR] --> [GH]
    [GH] --> [LINT]
    [GH] --> [TEST]
    [GH] --> [REPLAY]
    [GH] --> [RELEASE]
    
    [GH] -- "jenkins-pr-trigger" --> [JENKINS]
    [JENKINS] --> [DEVICE]
    [DEVICE] --> [ONROAD]
```

**Sources:** [.github/workflows/tests.yaml:1-137](), [Jenkinsfile:1-124](), [scripts/lint/lint.sh:1-50]()

## GitHub Actions Workflows

GitHub Actions executes the primary pull request validation gate. The core orchestration occurs in [.github/workflows/tests.yaml](), running parallel jobs for static analysis, unit tests, process replays, and release builds. 

Repository maintenance tasks, documentation builds, and UI diff previews are handled by dedicated workflows (such as [.github/workflows/repo-maintenance.yaml]() and [.github/workflows/docs.yaml]()).

For details on all workflow files, triggers, and artifacts, see [GitHub Actions Workflows](#5.6.1).

**Sources:** [.github/workflows/tests.yaml:1-183](), [.github/workflows/repo-maintenance.yaml:1-128](), [.github/workflows/docs.yaml:1-69]()

## Jenkins Device Testing

Hardware-in-the-loop (HIL) verification runs on physical comma devices managed via Jenkins. The Groovy pipeline script ([Jenkinsfile]()) handles device pool locking, environment synchronization, and test command execution.

### Device Execution Flow

```mermaid
graph LR
    subgraph "Jenkins Runtime"
        [JStage] "Jenkinsfile::deviceStage"
        [JLock] "lock(label: deviceType)"
    end
    
    subgraph "Device Target"
        [Setup] "setup_device_ci.sh"
        [Test] "test_onroad.py"
    end
    
    [JStage] -- "Acquires" --> [JLock]
    [JLock] -- "SSH" --> [Setup]
    [Setup] -- "Provisioning" --> [Test]
```

Before tests execute, the device environment is provisioned using `setup_device_ci.sh`, cleaning temporary states and restarting necessary systemd services [Jenkinsfile:40-63](). Integration tests like `openpilot/selfdrive/test/test_onroad.py` validate process stability, CPU usage budgets, and messaging timings on target hardware [openpilot/selfdrive/test/test_onroad.py:33-87]().

For details on orchestration stages, device locking, and environment setup, see [Jenkins Device Testing](#5.6.2).

**Sources:** [Jenkinsfile:1-130](), [openpilot/selfdrive/test/test_onroad.py:1-100]()

## Linting and Static Analysis

Code style enforcement and static checks are centralized under `scripts/lint/lint.sh`. These checks run as part of the GitHub Actions `static_analysis` job to catch style violations, incorrect shebangs, dependency issues, and forbidden merge artifacts early in the PR lifecycle [.github/workflows/tests.yaml:79-93]().

For details on specific linters, ruff rules, and post-commit hooks, see [Linting and Static Analysis](#5.6.3).

**Sources:** [.github/workflows/tests.yaml:79-93](), [scripts/lint/lint.sh:1-40]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/labeler.yaml](.github/labeler.yaml)
- [.github/workflows/auto_pr_review.yaml](.github/workflows/auto_pr_review.yaml)
- [.github/workflows/diff_report.yaml](.github/workflows/diff_report.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/jenkins-pr-trigger.yaml](.github/workflows/jenkins-pr-trigger.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/repo-maintenance.yaml](.github/workflows/repo-maintenance.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/ui_preview.yaml](.github/workflows/ui_preview.yaml)
- [docs/README.md](docs/README.md)
- [docs/assets/comma-logo.png](docs/assets/comma-logo.png)

</details>



## Purpose and Scope

This document details the GitHub Actions workflows used for automated repository maintenance, testing, and release management in openpilot. These workflows handle translation updates, dependency management, release builds, documentation publishing, visual UI previews, pull request triage, and Jenkins hardware-in-the-loop (HIL) triggering. While hardware-based testing on physical devices is managed by Jenkins (see [Jenkins Device Testing]()), GitHub Actions provides the primary CI/CD entry point for lightweight validation, static analysis, and repository health.

Sources: [.github/workflows/tests.yaml:1-9](), [.github/workflows/ui_preview.yaml:1-14](), [.github/workflows/repo-maintenance.yaml:1-8]()

## Workflow Overview & Orchestration

The openpilot repository utilizes several primary GitHub Actions workflows triggered by schedules, repository events (`push`, `pull_request`, `issue_comment`), or manual dispatch (`workflow_dispatch`).

Title: Workflow Orchestration and Event Triggers
```mermaid
graph TB
    subgraph "Triggers"
        SCHEDULE["SCHEDULED_CRON<br/>(.github/workflows/repo-maintenance.yaml)"]
        PR_EVENT["PULL_REQUEST_EVENT<br/>(.github/workflows/tests.yaml)"]
        PUSH_EVENT["PUSH_MASTER<br/>(.github/workflows/release.yaml)"]
    end
    
    subgraph "GitHub Actions Workflows"
        TESTS["tests.yaml<br/>CI Validation"]
        UI_PREVIEW["ui_preview.yaml<br/>Visual Diff"]
        REPO_MAINT["repo-maintenance.yaml<br/>Maint & Packages"]
        RELEASE["release.yaml<br/>Nightly Build"]
        DOCS["docs.yaml<br/>Documentation"]
    end
    
    subgraph "Code Entities / Outputs"
        UNIT_TESTS["unit_tests<br/>(tools/op.sh test)"]
        PROCESS_REPLAY["process_replay<br/>(test_processes.py)"]
        PR_COMMENT["PR UI Diff Report<br/>(diff_report.yaml)"]
        UPDATE_PRS["auto-package-updates<br/>(repo-maintenance.yaml)"]
        NIGHTLY_BR["__nightly branch<br/>(build_stripped.sh)"]
        DOCS_SITE["docs.comma.ai<br/>(docs.yaml)"]
    end
    
    PR_EVENT --> TESTS
    PR_EVENT --> UI_PREVIEW
    PUSH_EVENT --> TESTS
    PUSH_EVENT --> RELEASE
    PUSH_EVENT --> DOCS
    
    SCHEDULE --> REPO_MAINT
    SCHEDULE --> RELEASE
    
    TESTS --> UNIT_TESTS
    TESTS --> PROCESS_REPLAY
    UI_PREVIEW --> PR_COMMENT
    REPO_MAINT --> UPDATE_PRS
    RELEASE --> NIGHTLY_BR
    DOCS --> DOCS_SITE
```

Sources: [.github/workflows/tests.yaml:1-9](), [.github/workflows/ui_preview.yaml:1-14](), [.github/workflows/repo-maintenance.yaml:1-8](), [.github/workflows/release.yaml:1-5](), [.github/workflows/docs.yaml:1-8]()

## Core CI Validation (`tests.yaml`)

The `tests.yaml` workflow is the primary gatekeeper for code quality. It utilizes a matrix of jobs running on both standard GitHub runners and specialized high-performance runners (e.g., `namespace-profile-amd64-8x16`) [.github/workflows/tests.yaml:30-35]().

### Key Jobs and Implementation

| Job Name | Implementation | Purpose |
| :--- | :--- | :--- |
| `static_analysis` | Calls `scripts/lint/lint.sh` | Runs ruff, codespell, and static checks [.github/workflows/tests.yaml:79-92]() |
| `unit_tests` | Runs `tools/op.sh test` | Executes the core test suite with `RAYLIB_BACKEND: headless` [.github/workflows/tests.yaml:94-111]() |
| `process_replay` | Runs `test_processes.py` | Deterministic regression testing of core daemons [.github/workflows/tests.yaml:113-129]() |
| `build_release` | Runs `build_stripped.sh` | Validates that the release-ready code compiles via `build.py` [.github/workflows/tests.yaml:28-56]() |
| `build_mac` | Runs `scons` on macOS | Ensures cross-platform build compatibility [.github/workflows/tests.yaml:66-77]() |

### Process Replay and Comparison Logic
The `process_replay` job compares current process outputs against reference logs. If changes are detected, it writes diff logs and uploads artifacts [.github/workflows/tests.yaml:130-149](). The comparison logic is executed via `openpilot/selfdrive/test/process_replay/test_processes.py` [.github/workflows/tests.yaml:129]().

For pushes to `master`, the workflow automatically updates reference data in the `ci-artifacts` repository's `process-replay` branch by copying `.zst` files from `fakedata/` [.github/workflows/tests.yaml:150-175]().

Sources: [.github/workflows/tests.yaml:1-176]()

## Visual Regression and Diff Reports (`ui_preview.yaml`, `diff_report.yaml`)

The `ui_preview.yaml` and `diff_report.yaml` workflows provide visual feedback and automated comment reporting on UI changes and process replay differences.

Title: UI Preview and Diff Reporting Pipeline
```mermaid
graph TD
    subgraph "Triggers"
        PR_TARGET["pull_request_target<br/>(ui_preview.yaml)"]
        PR_DIFF["pull_request_target<br/>(diff_report.yaml)"]
    end
    
    subgraph "Code Entities"
        WAIT_CHECK["lewagon/wait-on-check-action"]
        DIFF_PY["openpilot/selfdrive/ui/tests/diff/diff.py"]
        GH_API["gh api / workflow_runs"]
        COMMENT_PR["thollander/actions-comment-pull-request"]
    end
    
    PR_TARGET --> WAIT_CHECK
    WAIT_CHECK --> DIFF_PY
    DIFF_PY --> REPORT_GEN["Generate HTML/MP4 Report"]
    
    PR_DIFF --> GH_API
    GH_API --> DOWNLOAD_ARTIFACT["actions/download-artifact<br/>(diff_report_${{ github.event.number }})"]
    DOWNLOAD_ARTIFACT --> COMMENT_PR
```

The `ui_preview.yaml` workflow triggers on changes to UI-related paths [.github/workflows/ui_preview.yaml:10-13](). It uses `diff.py` to compare recorded UI sessions for variants defined in `VARIANTS`, specifically `mici` (`mici_ui_replay`) and `big` (`tizi_ui_replay`) [.github/workflows/ui_preview.yaml:24, 119-122](). Reports are pushed to the `mici-raylib-ui-reports` branch of the `ci-artifacts` repo [.github/workflows/ui_preview.yaml:21, 154-164]().

Simultaneously, `diff_report.yaml` waits for the `tests.yaml` workflow to complete, retrieves the `process_replay` artifact, and comments the diff summary directly on the pull request [.github/workflows/diff_report.yaml:17-58]().

Sources: [.github/workflows/ui_preview.yaml:1-166](), [.github/workflows/diff_report.yaml:1-58]()

## Repository Maintenance and Package Updates (`repo-maintenance.yaml`)

This workflow runs weekly via cron schedule (`0 14 * * 1`) or manual dispatch to automate housekeeping tasks [.github/workflows/repo-maintenance.yaml:4-8]().

### Package and Submodule Management
The `package_updates` job performs the following:
1. **Dependency Lock:** Runs `uv lock --upgrade` to refresh Python dependencies [.github/workflows/repo-maintenance.yaml:29]().
2. **Submodule Bumping:** Executes `git submodule update --remote` [.github/workflows/repo-maintenance.yaml:52]().
3. **Car Docs:** Runs `python openpilot/selfdrive/car/docs.py` to update the supported vehicle list in `docs/CARS.md` [.github/workflows/repo-maintenance.yaml:55-57]().
4. **PR Generation:** Creates a comprehensive PR using `peter-evans/create-pull-request`, including a `uv pip tree` and `.venv` size report [.github/workflows/repo-maintenance.yaml:58-80]().

### Closed Branch Cleanup
The `cleanup_closed_branches` job iterates through closed pull requests and deletes the associated head branch if it exists within the `commaai/openpilot` repository [.github/workflows/repo-maintenance.yaml:82-128]().

Sources: [.github/workflows/repo-maintenance.yaml:1-128]()

## Release and Nightly Builds (`release.yaml`)

Every day at 9am UTC (or via manual dispatch), the `release` workflow builds stripped versions of openpilot [.github/workflows/release.yaml:3-5](). It waits for CI checks to pass on `master` [.github/workflows/release.yaml:21-29]() before running `tools/release/build_stripped.sh`:
- **Nightly Standard:** Builds with `BRANCH=__nightly` [.github/workflows/release.yaml:36]().
- **Chestnut Nightly:** Pulls LFS models and builds with `INCLUDE_BIG_MODEL=1 BRANCH=__nightly-chestnut` [.github/workflows/release.yaml:39-40]().

Sources: [.github/workflows/release.yaml:1-40]()

## Documentation and Site Publication (`docs.yaml`)

The `docs.yaml` workflow manages the public documentation site at `docs.comma.ai`. It uses `docs/README.md` tooling (`./tools/op.sh docs --build`) to generate the static site [.github/workflows/docs.yaml:35-39](), [.github/README.md:1-15](). On pushes to `master`, it pushes the built site to the `gh-pages` branch of the `commaai/openpilot-docs` repository [.github/workflows/docs.yaml:41-70]().

Sources: [.github/workflows/docs.yaml:1-70](), [docs/README.md:1-14]()

## PR Automation, Review, and Labeling (`auto_pr_review.yaml`, `.github/labeler.yaml`)

Handles initial PR triage and enforcement:
- **Labeling:** Uses `actions/labeler` with `.github/labeler.yaml` to categorize changes based on paths [.github/workflows/auto_pr_review.yaml:19-22](). For example, changes in `openpilot/selfdrive/car/**` or `opendbc_repo` trigger the `car` label [.github/labeler.yaml:5-8](), while changes in UI paths trigger `ui` [.github/labeler.yaml:13-15]().
- **Branch Enforcement:** Ensures PRs are targeted at branches other than `master` (i.e. PRs must target `master`), excluding commaai internal PRs [.github/workflows/auto_pr_review.yaml:25-35]().

Sources: [.github/workflows/auto_pr_review.yaml:1-35](), [.github/labeler.yaml:1-27]()

## Jenkins HIL Integration (`jenkins-pr-trigger.yaml`)

Manages the interface between GitHub issues/PR comments and Jenkins hardware-in-the-loop (HIL) testing:
- **Comment Scanning:** Scans pull request comments for the `trigger-jenkins` phrase [.github/workflows/jenkins-pr-trigger.yaml:53-70]().
- **Permission Check:** Verifies that the commenter has `write` or `admin` access to the repository [.github/workflows/jenkins-pr-trigger.yaml:62-70]().
- **Branch Creation:** If authorized, checks out the PR head and pushes it to a `tmp-jenkins-${{ github.event.issue.number }}` branch to trigger Jenkins testing [.github/workflows/jenkins-pr-trigger.yaml:73-86]().
- **Cleanup:** Periodically deletes stale `tmp-jenkins` and `__jenkins` branches older than 24 hours [.github/workflows/jenkins-pr-trigger.yaml:8-45]().

Sources: [.github/workflows/jenkins-pr-trigger.yaml:1-96]()

## Stale PR Management (`stale.yaml`)

This workflow runs daily via cron (`30 1 * * *`) to manage inactive PRs [.github/workflows/stale.yaml:3-4]():
- **Regular PRs:** Marked stale after 24 days of inactivity and closed 7 days later [.github/workflows/stale.yaml:8-9, 21-27]().
- **Draft PRs:** Given a 30-day threshold before being marked stale and closed after 7 additional days [.github/workflows/stale.yaml:10, 42-49]().
- **Exemptions:** PRs labeled with `ignore stale` or `needs testing` are exempt [.github/workflows/stale.yaml:25, 46]().

Sources: [.github/workflows/stale.yaml:1-52]()

## Issue Templates (`.github/ISSUE_TEMPLATE/config.yml`)

The repository disables blank issues and provides direct contact links for community support, car bug reports (linking to `opendbc`), Discord access, and driving feedback [.github/ISSUE_TEMPLATE/config.yml:1-14]().

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-14]()

---

# Page: Jenkins Device Testing

# Jenkins Device Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [launch_chffrplus.sh](launch_chffrplus.sh)
- [openpilot/common/hardware/comma/power_monitor.py](openpilot/common/hardware/comma/power_monitor.py)
- [openpilot/selfdrive/assets/prep-svg.sh](openpilot/selfdrive/assets/prep-svg.sh)
- [openpilot/selfdrive/pandad/tests/test_pandad.py](openpilot/selfdrive/pandad/tests/test_pandad.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_loopback.py](openpilot/selfdrive/pandad/tests/test_pandad_loopback.py)
- [openpilot/selfdrive/pandad/tests/test_pandad_spi.py](openpilot/selfdrive/pandad/tests/test_pandad_spi.py)
- [openpilot/selfdrive/test/chestnut.sh](openpilot/selfdrive/test/chestnut.sh)
- [openpilot/selfdrive/test/scons_build_test.sh](openpilot/selfdrive/test/scons_build_test.sh)
- [openpilot/selfdrive/test/setup_device_ci.sh](openpilot/selfdrive/test/setup_device_ci.sh)
- [openpilot/selfdrive/test/test_onroad.py](openpilot/selfdrive/test/test_onroad.py)
- [openpilot/selfdrive/test/test_power_draw.py](openpilot/selfdrive/test/test_power_draw.py)
- [openpilot/selfdrive/ui/translations/auto_translate.sh](openpilot/selfdrive/ui/translations/auto_translate.sh)
- [openpilot/system/camerad/test/stress_restart.sh](openpilot/system/camerad/test/stress_restart.sh)
- [openpilot/system/camerad/test/test_camerad.py](openpilot/system/camerad/test/test_camerad.py)
- [openpilot/system/loggerd/tests/test_encoder.py](openpilot/system/loggerd/tests/test_encoder.py)
- [openpilot/system/manager/test/test_manager.py](openpilot/system/manager/test/test_manager.py)
- [openpilot/system/sensord/tests/test_sensord.py](openpilot/system/sensord/tests/test_sensord.py)
- [openpilot/tools/jotpluggler/layout.cc](openpilot/tools/jotpluggler/layout.cc)
- [openpilot/tools/jotpluggler/sketch_layout.cc](openpilot/tools/jotpluggler/sketch_layout.cc)
- [openpilot/tools/sim/launch_openpilot.sh](openpilot/tools/sim/launch_openpilot.sh)
- [scripts/apply-pr.sh](scripts/apply-pr.sh)
- [scripts/checkout-pr.sh](scripts/checkout-pr.sh)
- [scripts/jenkins_loop_test.sh](scripts/jenkins_loop_test.sh)
- [scripts/launch_corolla.sh](scripts/launch_corolla.sh)
- [scripts/retry.sh](scripts/retry.sh)

</details>



## Purpose and Scope

This document describes the Jenkins-based device testing infrastructure used by openpilot for hardware-in-the-loop (HIL) testing. Jenkins orchestrates tests on a pool of physical TICI and TIZI devices, executing comprehensive test suites that validate camera systems, CAN communication, sensor integration, and full system behavior. This infrastructure complements the GitHub Actions workflows (see [5.6.1]()) by providing device-based validation that cannot be performed in containerized environments.

For information about specific test implementations (onroad tests, process replay, model replay, and Chestnut eGPU workflows), see [5.3](), [5.4](), [5.5](), and [3.5]() respectively.

Sources: [Jenkinsfile:1-202](), [openpilot/selfdrive/test/setup_device_ci.sh:1-161]()

---

## Architecture Overview

Title: "Jenkins Device Testing Architecture"
```mermaid
graph TB
    subgraph "Jenkins Controller"
        JF["Jenkinsfile"]
        CREDS["setupCredentials()"]
        GIT["checkout(scm)"]
    end
    
    subgraph "Device Pool Management"
        LOCK["lock(resource, label: deviceType)"]
        
        subgraph "Device Types & Pools"
            TIZI_CAN["tizi-needs-can"]
            TIZI_COMMON["tizi-common"]
            MICI_CHESTNUT["mici-chestnut-ci"]
            TICI_OS["tici-os04c10"]
            TIZI["tizi"]
        end
    end
    
    subgraph "SSH Execution Layer"
        ALPINE["docker.image('ghcr.io/commaai/alpine-ssh')"]
        SSH_WRAP["device(ip, step_label, cmd)"]
    end
    
    subgraph "Device Provisioning & Execution"
        SETUP["setup_device_ci.sh"]
        CHESTNUT_SH["chestnut.sh"]
        BUILD["system/manager/build.py"]
        TESTS["pytest test_onroad.py / model_replay.py"]
    end
    
    JF --> CREDS
    JF --> GIT
    JF --> LOCK
    LOCK --> TIZI_CAN
    LOCK --> TIZI_COMMON
    LOCK --> MICI_CHESTNUT
    LOCK --> TICI_OS
    LOCK --> TIZI
    
    LOCK --> SSH_WRAP
    SSH_WRAP --> ALPINE
    ALPINE --> SETUP
    SETUP --> CHESTNUT_SH
    CHESTNUT_SH --> BUILD
    BUILD --> TESTS
```
Sources: [Jenkinsfile:12-124](), [openpilot/selfdrive/test/setup_device_ci.sh:1-161]()

---

## Jenkinsfile Pipeline Structure

The Jenkins pipeline is defined in the `Jenkinsfile` at the repository root [Jenkinsfile:1-202](). It implements a multi-stage testing strategy with conditional execution, resource locking, and specialized hardware stages (such as the AMD eGPU Chestnut module).

### Core Pipeline Functions

Title: "Pipeline Orchestration Functions"
```mermaid
graph TB
    subgraph "Pipeline Entry"
        NODE["node"]
        SETUP["setupCredentials()"]
    end
    
    subgraph "Orchestration Functions"
        DS["deviceStage(stageName, deviceType, extra_env, steps)"]
        DEV["device(ip, step_label, cmd)"]
        CHESTNUT["chestnutStage(name)"]
        HPC["hasPathChanged(gitDiff, paths)"]
        IR["isReplay()"]
    end
    
    NODE --> SETUP
    SETUP --> DS
    DS --> DEV
    DS --> HPC
    DS --> IR
    DS --> CHESTNUT
    CHESTNUT --> DS
```
Sources: [Jenkinsfile:81-170]()

The `deviceStage` function [Jenkinsfile:81-124]() manages resource locking, environment setup, repository provisioning via `setup_device_ci.sh`, and step iteration. The `chestnutStage` function [Jenkinsfile:164-170]() configures `UNSAFE=1` and `CHESTNUT=1` for testing the external AMD GPU module.

Sources: [Jenkinsfile:81-170]()

---

## Device Pool Management and Chestnut Integration

Jenkins manages physical devices labeled by capability. Resources are locked exclusively using Jenkins' `lock` step [Jenkinsfile:95]().

### Device Pool Labels & Chestnut eGPU Stage

| Resource Label | Description / Hardware | Key Test Scripts |
|----------------|------------------------|------------------|
| `tizi-needs-can` | TIZI with CAN bus access | `test_onroad.py` |
| `tizi-common` | Standard sensors and CAN | Unit tests, hardware checks |
| `mici-chestnut-ci` | Comma 4 device with Chestnut AMD eGPU | `chestnut.sh`, `model_replay.py --chestnut`, `TestChestnutOnroad` |
| `tici-os04c10` | TICI camera test rig | Camera pipeline tests |

The `chestnutStage` workflow executes:
1. Flashing the eGPU firmware: `sudo python3 openpilot/system/hardware/chestnut/flash.py` [openpilot/selfdrive/test/chestnut.sh:1-4]()
2. Building manager with SCons: `./openpilot/system/manager/build.py` [openpilot/selfdrive/test/chestnut.sh:6]()
3. Running model replay with `--chestnut`: `openpilot/selfdrive/test/process_replay/model_replay.py --chestnut` [Jenkinsfile:167]()
4. Running Chestnut onroad integration tests: `./openpilot/selfdrive/test/test_onroad.py TestChestnutOnroad` [Jenkinsfile:168]()

Sources: [Jenkinsfile:95-122](), [Jenkinsfile:164-170](), [openpilot/selfdrive/test/chestnut.sh:1-6]()

---

## Repository Provisioning (`setup_device_ci.sh`)

The `setup_device_ci.sh` script [openpilot/selfdrive/test/setup_device_ci.sh:1-161]() provisions the target device workspace (`TEST_DIR`) from the source repository (`SOURCE_DIR`).

Title: "Repository Provisioning Workflow"
```mermaid
graph TB
    subgraph "Provisioning Script"
        START["setup_device_ci.sh"]
        CHECK_UNSAFE["Check UNSAFE env var"]
        SAFE["safe_checkout()"]
        UNSAFE["unsafe_checkout()"]
        LFS["pull_lfs()"]
        SYMLINKS["Create Submodule Symlinks"]
    end
    
    START --> CHECK_UNSAFE
    CHECK_UNSAFE -->|Set| UNSAFE
    CHECK_UNSAFE -->|Unset| SAFE
    UNSAFE -->|Error/Fallback| SAFE
    SAFE --> LFS
    UNSAFE --> LFS
    LFS --> SYMLINKS
```
Sources: [openpilot/selfdrive/test/setup_device_ci.sh:59-161]()

### Checkout Modes and LFS
- **Safe Checkout (`safe_checkout`)**: Cleans `$SOURCE_DIR`, fetches `$GIT_COMMIT` with depth 1, runs `git clean -xdff`, updates submodules recursively, and rsyncs to `$TEST_DIR` (`/data/openpilot`) [openpilot/selfdrive/test/setup_device_ci.sh:86-111]().
- **Unsafe Checkout (`unsafe_checkout`)**: Performs checkout directly inside `$TEST_DIR` to preserve existing build products, falling back to `safe_checkout` if errors occur [openpilot/selfdrive/test/setup_device_ci.sh:113-151]().
- **LFS Handling (`pull_lfs`)**: Pulls Git LFS objects while excluding large reference models unless `CHESTNUT` is enabled (`big_driving_tinygrad.pkl`) [openpilot/selfdrive/test/setup_device_ci.sh:59-84]().

Sources: [openpilot/selfdrive/test/setup_device_ci.sh:59-161]()

---

## Conditional Test Execution

To minimize unnecessary device occupation, Jenkins inspects git changes between `master` and `GIT_BRANCH` using GitHub API comparisons [Jenkinsfile:93]().

- `hasPathChanged(gitDiff, diffPaths)` [Jenkinsfile:126-133] scans the diff for specific file path patterns.
- If a step defines `diffPaths` and no matching files have changed on a non-master branch, the step is skipped [Jenkinsfile:111-113]().
- `isReplay()` prevents manual Jenkins UI pipeline replaying [Jenkinsfile:135-138]().

Sources: [Jenkinsfile:93](), [Jenkinsfile:108-118](), [Jenkinsfile:126-138]()

---

## Retry and Error Handling

The pipeline incorporates multiple levels of resilience:
- `retryWithDelay` [Jenkinsfile:1-10]() handles transient network or execution failures.
- Setup steps are wrapped in `retry(3)` blocks inside `deviceStage` [Jenkinsfile:98-102]() to ensure SSH connectivity and time synchronization succeed.
- Timeouts (`timeout(time: 35, unit: 'MINUTES')`) prevent hung device tests [Jenkinsfile:97]().

Sources: [Jenkinsfile:1-10](), [Jenkinsfile:81-124]()

---

# Page: Linting and Static Analysis

# Linting and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lint/check_dependencies.py](scripts/lint/check_dependencies.py)
- [scripts/lint/check_nomerge_comments.sh](scripts/lint/check_nomerge_comments.sh)
- [scripts/lint/check_shebang_format.sh](scripts/lint/check_shebang_format.sh)
- [scripts/lint/lint.sh](scripts/lint/lint.sh)
- [scripts/post-commit](scripts/post-commit)
- [tools/op.sh](tools/op.sh)
- [tools/release/check-dirty.sh](tools/release/check-dirty.sh)
- [tools/release/check-submodules.sh](tools/release/check-submodules.sh)
- [tools/scripts/adb_ssh.sh](tools/scripts/adb_ssh.sh)
- [tools/setup.sh](tools/setup.sh)

</details>



## Purpose and Scope
The linting and static analysis infrastructure in openpilot ensures code cleanliness, consistency, type safety, and prevents performance or dependency regressions. Centered around `scripts/lint/lint.sh`, the framework runs a suite of automated checks encompassing Python linters, shell script checkers, dependency footprint limits, shebang standards, and merge conflict protections `[scripts/lint/lint.sh:1-60]()`. This page details the implementation of these checks, the local post-commit hook integration, and how verification is executed.

---

## The Linter Runner Architecture (`lint.sh`)
The core entry point for static checks is `scripts/lint/lint.sh` `[scripts/lint/lint.sh:1-127]()`. It utilizes a custom helper function `run()` that captures command output, suppresses or displays logs depending on pass/fail status, and aggregates errors into a unified exit status `[scripts/lint/lint.sh:16-42]()`.

The script parses command-line arguments to support selective testing, skipping, or fast-mode execution via `--fast` (which bypasses slower checks like `ty` and `codespell`) `[scripts/lint/lint.sh:54-57, 96-103]()`. Target files are dynamically harvested using `git ls-files` to ensure only tracked openpilot source files and relevant shell scripts are evaluated `[scripts/lint/lint.sh:108-125]()`.

```mermaid
graph TD
    A["lint.sh"] --> B["parse_arguments"]
    B --> C["gather_git_files"]
    C --> D["run_tests"]
    D --> E["ruff"]
    D --> F["check_shell.py"]
    D --> G["check_dependencies.py"]
    D --> H["check_indentation.py"]
    D --> I["check_shebang_format.sh"]
    D --> J["check_nomerge_comments.sh"]
    D --> K["ty & codespell (if not --fast)"]
    
    subgraph "Code Entity Space"
      E
      F
      G
      H
      I
      J
      K
    end
```
*Figure 1: Control flow and component mapping of `scripts/lint/lint.sh`.*

Sources: `[scripts/lint/lint.sh:1-127]()`

---

## Detailed Breakdown of Static Checks

### 1. Ruff and Type Checking (`ty`)
Python code formatting and style compliance are verified using `ruff check openpilot --quiet` `[scripts/lint/lint.sh:45]()`. For deep type verification, `ty check openpilot` is executed during full test runs (`[scripts/lint/lint.sh:55]()`).

### 2. Shebang Format Validation (`check_shebang_format.sh`)
To maintain consistency across executable Python and shell scripts, `scripts/lint/check_shebang_format.sh` enforces strict shebang standards `[scripts/lint/check_shebang_format.sh:1-15]()`. It searches target files for python or bash shebangs and ensures they precisely match `#!/usr/bin/env python3` or `#!/usr/bin/env bash` `[scripts/lint/check_shebang_format.sh:5-13]()`.

```mermaid
graph TD
    A["check_shebang_format.sh"] --> B["grep python shebangs"]
    A --> C["grep bash shebangs"]
    B --> D{"Matches #!/usr/bin/env python3?"}
    C --> E{"Matches #!/usr/bin/env bash?"}
    D -- No --> F["FAIL = 1"]
    E -- No --> F
    D -- Yes --> G["PASS"]
    E -- Yes --> G

    subgraph "Code Entity Space"
      A
      F
      G
    end
```
*Figure 2: Validation logic inside `scripts/lint/check_shebang_format.sh`.*

Sources: `[scripts/lint/lint.sh:51]()`, `[scripts/lint/check_shebang_format.sh:1-15]()`

### 3. Dependency Footprint and Environment Limits (`check_dependencies.py`)
To prevent unchecked dependency bloat, `scripts/lint/check_dependencies.py` verifies the size of the virtual environment and package counts against hardcoded limits `[scripts/lint/check_dependencies.py:1-37]()`. It inspects `pyproject.toml` and queries installed distributions via `importlib.metadata` `[scripts/lint/check_dependencies.py:13-16]`.

| Metric Checked | Description | Upper Limit | Source |
| --- | --- | --- | --- |
| Direct dependencies (all extras) | Count of direct project dependencies plus optional extras | 37 | `[scripts/lint/check_dependencies.py:27]()` |
| Total dependencies | Count of all installed packages (including transitive) | 65 | `[scripts/lint/check_dependencies.py:28]()` |
| Venv size (MiB) | Logical file size summation of `sys.prefix` | 550 | `[scripts/lint/check_dependencies.py:29]()` |

Sources: `[scripts/lint/lint.sh:47]()`, `[scripts/lint/check_dependencies.py:1-37]()`

### 4. Merge Artifact Protection (`check_nomerge_comments.sh`)
To prevent accidental merging of work-in-progress code or conflict markers, `scripts/lint/check_nomerge_comments.sh` scans files for `NOMERGE` tags in comments (`#` or `//`) `[scripts/lint/check_nomerge_comments.sh:1-10]()`. If any match is found, the check fails with a non-zero exit status `[scripts/lint/check_nomerge_comments.sh:5-8]()`.

Sources: `[scripts/lint/lint.sh:52]()`, `[scripts/lint/check_nomerge_comments.sh:1-10]()`

### 5. Additional Python and Shell Helpers
Other checks integrated into the runner include:
- `check_shell.py`: Validates shell script syntax and formatting `[scripts/lint/lint.sh:46]()`.
- `check_indentation.py`: Ensures consistent Python indentation across `PYTHON_FILES` `[scripts/lint/lint.sh:48]()`.
- `check_added_large_files.py`: Ensures no newly added files exceed 120 KiB `[scripts/lint/lint.sh:49]()`.
- `check_shebang_scripts_are_executable.py`: Verifies that scripts with shebang headers possess execute permissions `[scripts/lint/lint.sh:50]()`.
- `codespell`: Scans `ALL_FILES` for common spelling mistakes (run during full passes) `[scripts/lint/lint.sh:56]()`.

Sources: `[scripts/lint/lint.sh:44-60]()`

---

## Post-Commit Hook Integration
Openpilot encourages immediate feedback by installing a Git post-commit hook that triggers a fast lint run (`tools/op.sh lint --fast`) immediately following a local commit `[scripts/post-commit:1-7]()`.

```mermaid
graph TD
    A["git commit"] --> B["scripts/post-commit"]
    B --> C["tools/op.sh"]
    C --> D["lint.sh --fast"]
    D --> E{"Tests pass?"}
    E -- Yes --> F["Success"]
    E -- No --> G["Print Lint Errors"]

    subgraph "Code Entity Space"
      B
      C
      D
    end
```
*Figure 3: Post-commit automation workflow.*

### Hook Installation
The post-commit hook is automatically configured during local environment setup (`tools/setup.sh` calling `tools/op.sh post-commit`) `[tools/setup.sh:129-131]()`. The installation logic in `tools/op.sh` sets up a `post-commit.d` directory structure and establishes a symbolic link to `scripts/post-commit` inside `.git/hooks` `[tools/op.sh:74-82]()`.

Sources: `[tools/op.sh:74-82]()`, `[tools/setup.sh:129-131]()`, `[scripts/post-commit:1-7]()`

---

## Continuous Integration (CI) Usage
In addition to local development usage via `tools/op.sh lint` or direct execution of `scripts/lint/lint.sh`, the linter runs as part of the continuous integration pipeline on GitHub Actions and Jenkins. This guarantees that contributions adhere strictly to formatting rules, dependency boundaries, and type safety constraints before merging.

Sources: `[scripts/lint/lint.sh:1-60]()`

---

# Page: Release Packaging and Translations

# Release Packaging and Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [openpilot/common/swaglog.py](openpilot/common/swaglog.py)
- [openpilot/selfdrive/locationd/test/test_locationd_scenarios.py](openpilot/selfdrive/locationd/test/test_locationd_scenarios.py)
- [openpilot/selfdrive/modeld/models/big_driving_warp_1344x760_tinygrad.pkl](openpilot/selfdrive/modeld/models/big_driving_warp_1344x760_tinygrad.pkl)
- [openpilot/selfdrive/modeld/models/big_driving_warp_1928x1208_tinygrad.pkl](openpilot/selfdrive/modeld/models/big_driving_warp_1928x1208_tinygrad.pkl)
- [openpilot/selfdrive/ui/translations/app.pot](openpilot/selfdrive/ui/translations/app.pot)
- [openpilot/selfdrive/ui/translations/app_de.po](openpilot/selfdrive/ui/translations/app_de.po)
- [openpilot/selfdrive/ui/translations/app_en.po](openpilot/selfdrive/ui/translations/app_en.po)
- [openpilot/selfdrive/ui/translations/app_es.po](openpilot/selfdrive/ui/translations/app_es.po)
- [openpilot/selfdrive/ui/translations/app_fr.po](openpilot/selfdrive/ui/translations/app_fr.po)
- [openpilot/selfdrive/ui/translations/app_ja.po](openpilot/selfdrive/ui/translations/app_ja.po)
- [openpilot/selfdrive/ui/translations/app_ko.po](openpilot/selfdrive/ui/translations/app_ko.po)
- [openpilot/selfdrive/ui/translations/app_pt-BR.po](openpilot/selfdrive/ui/translations/app_pt-BR.po)
- [openpilot/selfdrive/ui/translations/app_th.po](openpilot/selfdrive/ui/translations/app_th.po)
- [openpilot/selfdrive/ui/translations/app_tr.po](openpilot/selfdrive/ui/translations/app_tr.po)
- [openpilot/selfdrive/ui/translations/app_uk.po](openpilot/selfdrive/ui/translations/app_uk.po)
- [openpilot/selfdrive/ui/translations/update_translations.py](openpilot/selfdrive/ui/translations/update_translations.py)
- [openpilot/system/qcomgpsd/nmeaport.py](openpilot/system/qcomgpsd/nmeaport.py)
- [openpilot/system/ui/widgets/network.py](openpilot/system/ui/widgets/network.py)
- [tools/release/README.md](tools/release/README.md)
- [tools/release/build_release.sh](tools/release/build_release.sh)
- [tools/release/build_stripped.sh](tools/release/build_stripped.sh)
- [tools/release/check_file_sizes.sh](tools/release/check_file_sizes.sh)
- [tools/release/release_files.py](tools/release/release_files.py)
- [tools/release/setup_lfs.sh](tools/release/setup_lfs.sh)

</details>



## Purpose and Scope

This document details the release packaging pipeline and the translation management infrastructure for openpilot. The release pipeline handles source stripping, worktree setup, Git LFS configuration, compilation, size checks, and automated pushing for device deployments. The translation pipeline manages the extraction of translatable strings, maintenance of GNU gettext catalogs (`.po`, `.pot`), and quality validation tests for the user interface.

For context on the UI system consuming these translations, see [Main UI System](). For broader continuous integration workflows, see [CI/CD Pipeline]().

---

## Release Pipeline Architecture

The release pipeline is responsible for turning the development repository state into optimized, prebuilt release artifacts suitable for deployment on comma devices. The primary orchestration scripts reside in `tools/release/`.

### Key Scripts and Components

| Script / File | Purpose |
|---------------|---------|
| `tools/release/build_release.sh` | Builds a full prebuilt release worktree, compiles C++/Python assets, runs onroad tests, and pushes to release branches [tools/release/build_release.sh:1-109]() |
| `tools/release/build_stripped.sh` | Creates a stripped standalone git repository containing only release-eligible files, adds version metadata, and pushes staging/release branches [tools/release/build_stripped.sh:1-79]() |
| `tools/release/release_files.py` | Filters tracked files using a blacklist/whitelist pattern to exclude development artifacts, caches, and workflow files [tools/release/release_files.py:1-41]() |
| `tools/release/setup_lfs.sh` | Configures local Git LFS filters and hooks for large binary assets like the Chestnut big driving model [tools/release/setup_lfs.sh:1-9]() |
| `tools/release/check_file_sizes.sh` | Enforces the 95 MiB Git blob size limit prior to releasing [tools/release/check_file_sizes.sh:1-8]() |

### Release Workflow Data Flow

```mermaid
graph TD
    subgraph "Source Repository"
        SRC["Git Workspace"]
        RF["release_files.py"]
    end

    subgraph "Build Orchestration"
        BR["build_release.sh / build_stripped.sh"]
        LFS["setup_lfs.sh"]
        SCONS["scons compilation"]
    end

    subgraph "Validation & Checks"
        SZ["check_file_sizes.sh"]
        TEST["test_onroad.py"]
    end

    subgraph "Remote Deployment"
        PUSH["Git Push to Release Branches"]
    end

    SRC --> RF
    RF --> BR
    BR --> LFS
    LFS --> SCONS
    SCONS --> SZ
    SZ --> TEST
    TEST --> PUSH
```

**Sources**: [tools/release/build_release.sh:1-109](), [tools/release/build_stripped.sh:1-79](), [tools/release/release_files.py:1-41](), [tools/release/setup_lfs.sh:1-9](), [tools/release/check_file_sizes.sh:1-8]()

---

## File Filtering and LFS Integration

To keep release bundles lightweight and secure, `release_files.py` queries `git ls-files` and applies a strict blacklist [tools/release/release_files.py:10-41](). Blacklisted paths include `.git/`, `.venv/`, `.github/workflows/`, and documentation source files [tools/release/release_files.py:10-22](). 

Large machine learning models, such as the Chestnut big driving model (`big_*_tinygrad.pkl`), are managed via Git LFS [.gitattributes:1-15](). When `INCLUDE_BIG_MODEL` is set, `setup_lfs.sh` configures `.gitattributes` and initializes LFS locally [tools/release/setup_lfs.sh:1-9]().

File size enforcement is handled by `check_file_sizes.sh`, which parses `git ls-tree` output and aborts the pipeline if any Git blob exceeds 95 MiB [tools/release/check_file_sizes.sh:1-8]().

**Sources**: [.gitattributes:1-15](), [tools/release/release_files.py:10-41](), [tools/release/setup_lfs.sh:1-9](), [tools/release/check_file_sizes.sh:1-8]()

---

## Translation File Format and Catalogs

openpilot uses the GNU gettext format (`.po`) for managing localized strings in the user interface.

| File Type | Purpose | Example |
|-----------|---------|---------|
| `.po` | Portable Object — language-specific translation catalogs | `app_pt-BR.po`, `app_ja.po` [openpilot/selfdrive/ui/translations/app_pt-BR.po:1-219]() |
| `.pot` | Portable Object Template — base source string template | `app.pot` |

Supported languages include Brazilian Portuguese (`app_pt-BR.po`), Spanish, French, German, Korean, Japanese, and Ukrainian [openpilot/selfdrive/ui/translations/app_pt-BR.po:1-219]().

**Sources**: [openpilot/selfdrive/ui/translations/app_pt-BR.po:1-219]()

---

## Translation Pipeline and Mapping

The translation workflow connects natural language user interface strings to code entities through an automated extraction script (`update_translations.py`).

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        MSG_ID["\"Steering torque response calibration is complete.\""]
    end

    subgraph "Code Entity Space"
        SRC_FILE["openpilot/selfdrive/ui/layouts/settings/device.py"]
        TR_CALL["self.tr(\"Steering torque...\")"]
        EXTRACT["update_translations.py"]
    end

    subgraph "Translation Storage"
        POT["app.pot"]
        PO_CAT["app_pt-BR.po"]
    end

    MSG_ID -- "Rendered in" --> SRC_FILE
    SRC_FILE -- "Invokes" --> TR_CALL
    TR_CALL -- "Parsed by" --> EXTRACT
    EXTRACT -- "Updates" --> POT
    POT -- "Merged into" --> PO_CAT
```

**Sources**: [openpilot/selfdrive/ui/translations/app_pt-BR.po:7-9](), [openpilot/selfdrive/ui/translations/update_translations.py:1-20]()

---

## Translation Validation Framework

The validation framework guarantees that translation catalogs are technically sound, preserve variable placeholders, and avoid formatting corruption.

### Validation Rules

1. **Placeholder Preservation**: Translated strings must contain identical variable placeholders (`{}` or percent-formatting tokens) as the source string [openpilot/selfdrive/ui/translations/app_pt-BR.po:12-13]().
2. **Clean Source References**: To minimize git diff churn, `.po` catalog headers reference file paths without exact source line numbers (e.g., `#: openpilot/selfdrive/ui/layouts/settings/device.py`) [openpilot/selfdrive/ui/translations/app_pt-BR.po:7]().
3. **Plural Rules**: Complex pluralization forms are defined per language header (e.g., nplurals configurations) [openpilot/selfdrive/ui/translations/app_pt-BR.po:5]().

**Sources**: [openpilot/selfdrive/ui/translations/app_pt-BR.po:1-219]()

---

## Logging and Diagnostics Integration

During release execution and runtime operation, log events are managed via `swaglog.py`. The `SwaglogRotatingFileHandler` handles disk rotation and limits backup files to prevent storage exhaustion [openpilot/common/swaglog.py:20-66](). To avoid blocking real-time control loops, log records are transmitted via ZeroMQ Unix domain sockets (`UnixDomainSocketHandler`) before being persisted to disk [openpilot/common/swaglog.py:67-106](), [openpilot/common/swaglog.py:144-145]().

**Sources**: [openpilot/common/swaglog.py:20-145]()

---

# Page: Simulation and Car Porting Tools

# Simulation and Car Porting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/__init__.py](openpilot/cereal/messaging/__init__.py)
- [openpilot/selfdrive/controls/lib/longcontrol.py](openpilot/selfdrive/controls/lib/longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_longcontrol.py](openpilot/selfdrive/controls/tests/test_longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py](openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py)
- [openpilot/selfdrive/locationd/test/test_torqued.py](openpilot/selfdrive/locationd/test/test_torqued.py)
- [openpilot/selfdrive/test/mem_usage.py](openpilot/selfdrive/test/mem_usage.py)
- [openpilot/selfdrive/ui/tests/test_raylib_ui.py](openpilot/selfdrive/ui/tests/test_raylib_ui.py)
- [openpilot/selfdrive/ui/tests/test_translations.py](openpilot/selfdrive/ui/tests/test_translations.py)
- [openpilot/tools/jotpluggler/test_jotpluggler.py](openpilot/tools/jotpluggler/test_jotpluggler.py)
- [openpilot/tools/joystick/joystickd.py](openpilot/tools/joystick/joystickd.py)
- [openpilot/tools/longitudinal_maneuvers/maneuversd.py](openpilot/tools/longitudinal_maneuvers/maneuversd.py)
- [tools/car_porting/README.md](tools/car_porting/README.md)
- [tools/car_porting/auto_fingerprint.py](tools/car_porting/auto_fingerprint.py)
- [tools/car_porting/examples/find_segments_with_message.ipynb](tools/car_porting/examples/find_segments_with_message.ipynb)
- [tools/car_porting/examples/ford_vin_fingerprint.ipynb](tools/car_porting/examples/ford_vin_fingerprint.ipynb)
- [tools/car_porting/examples/hkg_canfd_gear_message.ipynb](tools/car_porting/examples/hkg_canfd_gear_message.ipynb)
- [tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb](tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb)
- [tools/car_porting/examples/subaru_long_accel.ipynb](tools/car_porting/examples/subaru_long_accel.ipynb)
- [tools/car_porting/examples/subaru_steer_temp_fault.ipynb](tools/car_porting/examples/subaru_steer_temp_fault.ipynb)
- [tools/car_porting/test_car_model.py](tools/car_porting/test_car_model.py)

</details>



This section documents the specialized toolsets used to develop, test, and port openpilot to new vehicle platforms. These tools bridge the gap between pure software development and physical vehicle integration by providing high-fidelity simulation environments, automated diagnostic scripts, and longitudinal performance validation.

## MetaDrive Simulation Bridge

The MetaDrive bridge allows openpilot to run in a simulated 3D environment, enabling testing of the entire vision and control stack without physical hardware. It replaces the physical camera and CAN bus with simulated counterparts.

### Architecture and Data Flow

The simulation is orchestrated by the `SimulatorBridge` [tools/sim/bridge/common.py:37-39](), which manages the lifecycle of the simulation world and the interface with openpilot processes. It initializes parameters like `AlphaLongitudinalEnabled` to ensure the full control stack is active [tools/sim/bridge/common.py:41-43]().

**Key Components:**
*   **`MetaDriveWorld`**: Manages the `metadrive_process` via a `multiprocessing.Process` [tools/sim/bridge/metadrive/metadrive_world.py:40-46](). It handles the exchange of vehicle state and control commands using `Pipe` objects [tools/sim/bridge/metadrive/metadrive_world.py:27-29]().
*   **`SimulatedCar`**: Acts as a bridge between the simulator and openpilot's CAN messaging system. It packs simulated vehicle data (speed, steering angle, cruise buttons) into CAN messages using `CANPacker` [tools/sim/lib/simulated_car.py:12-14]() and publishes `pandaStates` to satisfy openpilot's safety requirements [tools/sim/lib/simulated_car.py:82-99]().
*   **`SimulatedSensors`**: Provides simulated camera images to the vision stack. It uses `send_camera_images` to distribute frames at 20Hz [tools/sim/bridge/common.py:113-115]().
*   **`metadrive_process`**: The core simulation loop that runs the MetaDrive environment, handles physics steps, and renders camera views as RGB arrays [tools/sim/bridge/metadrive/metadrive_process.py:51-155]().

### Process Interaction Diagram

The following diagram illustrates how the simulation bridge interfaces with the core openpilot daemons, bridging natural language to concrete code entities.

**Simulation Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Simulation Environment"
        MD["metadrive_process"]
        World["MetaDriveWorld"]
    end

    subgraph "Bridge Logic"
        Bridge["SimulatorBridge"]
        SimCar["SimulatedCar"]
        SimSens["SimulatedSensors"]
    end

    subgraph "openpilot Daemons"
        Controlsd["controlsd"]
        Modeld["modeld"]
        Camerad["camerad (simulated)"]
    end

    MD -- "metadrive_vehicle_state" --> World
    World -- "Shared Memory Array" --> SimSens
    SimSens -- "VisionIPC" --> Modeld
    
    Controlsd -- "carControl" --> SimCar
    SimCar -- "can / pandaStates" --> Bridge
    Bridge -- "steer/gas/reset" --> World
```
Sources: [tools/sim/bridge/common.py:101-115](), [tools/sim/bridge/metadrive/metadrive_world.py:40-46](), [tools/sim/lib/simulated_car.py:17-19](), [tools/sim/bridge/metadrive/metadrive_process.py:102-108]()

### Execution and Control
The simulation is typically launched via `tools/sim/launch_openpilot.sh`. Users can control the simulation manually via keyboard inputs captured in `keyboard_poll_thread` [tools/sim/lib/keyboard_ctrl.py:58-61](), which sends `QueueMessage` types like `CONTROL_COMMAND` to the bridge [tools/sim/bridge/common.py:132-135]().

**Keyboard Controls Mapping:**
| Key | Function | Code Command |
| :--- | :--- | :--- |
| `1` | Cruise Resume | `cruise_up` [tools/sim/lib/keyboard_ctrl.py:63-64]() |
| `2` | Cruise Set | `cruise_down` [tools/sim/lib/keyboard_ctrl.py:65-66]() |
| `w`/`s` | Gas/Brake | `throttle_1.0` / `brake_1.0` [tools/sim/lib/keyboard_ctrl.py:69-74]() |
| `r` | Reset | `reset` [tools/sim/lib/keyboard_ctrl.py:83-84]() |

Sources: [tools/sim/bridge/common.py:37-43](), [tools/sim/bridge/metadrive/metadrive_world.py:27-46](), [tools/sim/lib/simulated_car.py:12-99]()

---

## Car Porting Workflow

Porting openpilot involves defining a vehicle's CAN fingerprint and verifying that the `CarInterface` correctly interprets and commands the vehicle's ECUs.

### Automated Fingerprinting
The `auto_fingerprint.py` utility automates the process of adding firmware (FW) versions to the codebase from a recorded route [tools/car_porting/auto_fingerprint.py:12-14](). It extracts `carFw` from `carParams` [tools/car_porting/auto_fingerprint.py:18-19](), determines the platform using `match_fw_to_car` if not provided [tools/car_porting/auto_fingerprint.py:28-30](), and formats the FW versions using `format_brand_fw_versions` for the appropriate brand database [tools/car_porting/auto_fingerprint.py:5](), [tools/car_porting/auto_fingerprint.py:45]().

### Port Validation Tools
Several tools are used to validate a new car port before on-road testing:
*   **`test_car_interfaces.py`**: Discovers common bugs in car interfaces (e.g., typos in signal names) without requiring a route [tools/car_porting/README.md:28-30]().
*   **`test_car_model.py`**: Runs the car interface against a recorded route using `create_test_models_suite` and `TestCarModelBase` to check for missing signals, blocked panda messages, and safety mismatches [tools/car_porting/test_car_model.py:6-17](), [tools/car_porting/README.md:42-48]().
*   **`measure_steering_accuracy.py`**: Analyzes lateral control performance by comparing `steeringAngleDeg` (actual) against `steeringAngleDesiredDeg` (desired) across different speed groups.

**Car Porting Analysis Flow**
```mermaid
graph TD
    subgraph "Data Acquisition"
        Route["Route / Log"]
        LR["LogReader"]
    end

    subgraph "Fingerprinting"
        AF["auto_fingerprint.py"]
        MF["match_fw_to_car"]
    end

    subgraph "Validation"
        TCM["test_car_model.py"]
        MSA["measure_steering_accuracy.py"]
    end

    Route --> LR
    LR -- "carParams.carFw" --> AF
    AF --> MF
    LR -- "carState / controlsState" --> MSA
    LR -- "carControl" --> TCM
```
Sources: [tools/car_porting/auto_fingerprint.py:12-45](), [tools/car_porting/test_car_model.py:6-17](), [tools/car_porting/README.md:28-48]()

### Analysis Notebooks
The `tools/car_porting/examples/` directory contains Jupyter notebooks for deep-dive signal analysis:
*   **`subaru_steer_temp_fault.ipynb`**: Demonstrates searching for EPS steering warnings using `CANParser` and plotting them against steering angle to find mechanical limits [tools/car_porting/examples/subaru_steer_temp_fault.ipynb:27-64]().
*   **`subaru_long_accel.ipynb`**: Plots the relationship between `Brake_Pressure` and `Acceleration` (`aEgo`) to validate actuator response [tools/car_porting/examples/subaru_long_accel.ipynb:37-62]().
*   **`ford_vin_fingerprint.ipynb`**: Evaluates the feasibility of VIN-based fingerprinting for specific brands using `get_comma_car_segments_database` [tools/car_porting/examples/ford_vin_fingerprint.ipynb:24-27]().
*   **`find_segments_with_message.ipynb`**: Searches the public segment database via `LogReader` for specific CAN message IDs, useful for identifying cross-platform signal patterns [tools/car_porting/examples/find_segments_with_message.ipynb:63-81]().
*   **`subaru_fuzzy_fingerprint.ipynb`**: Tests fuzzy ECU version matching rules across Subaru platform models and year codes [tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb:10-73]().

Sources: [tools/car_porting/auto_fingerprint.py:1-45](), [tools/car_porting/test_car_model.py:1-35](), [tools/car_porting/README.md:1-124]()

---

## Longitudinal Maneuver Testing

To validate the performance of longitudinal control (acceleration and braking), openpilot uses a specialized maneuver framework (`maneuversd.py`). This allows developers to test step responses and stopping behavior deterministically.

### Maneuver Execution
Maneuvers are defined as a series of `Action` dataclasses with acceleration (`accel_bp`) and time (`time_bp`) breakpoints [openpilot/tools/longitudinal_maneuvers/maneuversd.py:13-20](). The `Maneuver` class computes target accelerations through step-by-step interpolation [openpilot/tools/longitudinal_maneuvers/maneuversd.py:23-60]().

**Key Maneuver Logic:**
*   **`get_accel`**: Validates readiness (e.g., checking if `v_ego` matches `initial_speed` within tolerance) and steps through the defined acceleration sequence [openpilot/tools/longitudinal_maneuvers/maneuversd.py:62-74]().
*   **`MANEUVERS` Registry**: Contains predefined test cases such as coming to a stop, starting from a stop, creep cycles, and brake/gas step responses from specific speeds [openpilot/tools/longitudinal_maneuvers/maneuversd.py:90-137]().

### Longitudinal Control Integration
The `LongControl` class in `longcontrol.py` manages state transitions (`off`, `stopping`, `pid`) via `long_control_state_trans` [openpilot/selfdrive/controls/lib/longcontrol.py:10-36](). It uses a `PIDController` to track `a_target` against actual vehicle acceleration `CS.aEgo` [openpilot/selfdrive/controls/lib/longcontrol.py:38-74](), verified by unit tests in `test_longcontrol.py` [openpilot/selfdrive/controls/tests/test_longcontrol.py:5-41]().

**Longitudinal State Transitions**
```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Stopping: !starting_condition
    Off --> PID: starting_condition
    Stopping --> PID: starting_condition
    PID --> Stopping: should_stop
    Stopping --> Off: !active
    PID --> Off: !active
```
Sources: [openpilot/selfdrive/controls/lib/longcontrol.py:10-74](), [openpilot/tools/longitudinal_maneuvers/maneuversd.py:13-137](), [openpilot/selfdrive/controls/tests/test_longcontrol.py:5-41]()

### Development and Debugging
For manual testing, `joystickd.py` reads inputs from a connected joystick via `testJoystick` messages and commands `carControl` actuators directly when `CC.longActive` or `CC.latActive` are asserted [openpilot/tools/joystick/joystickd.py:24-64]().

Sources: [openpilot/tools/longitudinal_maneuvers/maneuversd.py:1-196](), [openpilot/selfdrive/controls/lib/longcontrol.py:1-74](), [openpilot/tools/joystick/joystickd.py:1-84](), [openpilot/selfdrive/controls/tests/test_longcontrol.py:1-41]()

---

# Page: Documentation Site and Contributing

# Documentation Site and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/SAFETY.md](docs/SAFETY.md)
- [docs/assets/favicon.svg](docs/assets/favicon.svg)
- [docs/contributing/roadmap.md](docs/contributing/roadmap.md)
- [docs/how-to/connect-to-comma.md](docs/how-to/connect-to-comma.md)
- [docs/how-to/replay-a-drive.md](docs/how-to/replay-a-drive.md)
- [docs/how-to/turn-the-speed-blue.md](docs/how-to/turn-the-speed-blue.md)
- [docs/index.md](docs/index.md)
- [docs/serve.py](docs/serve.py)
- [docs/template.html](docs/template.html)
- [openpilot/selfdrive/car/CARS_template.md](openpilot/selfdrive/car/CARS_template.md)
- [openpilot/selfdrive/car/docs.py](openpilot/selfdrive/car/docs.py)
- [openpilot/selfdrive/car/tests/test_docs.py](openpilot/selfdrive/car/tests/test_docs.py)

</details>



## Purpose and Scope
This page documents the structure, build tooling, and generation pipelines for openpilot's documentation site (`https://docs.comma.ai`), hosted within the `docs/` tree of the repository. It covers the local documentation server (`docs/serve.py`), the HTML template engine (`docs/template.html`), automated vehicle documentation generation (`CARS.md`), safety requirements (`SAFETY.md`), project roadmaps, and contribution standards defined in `docs/CONTRIBUTING.md`.

---

## 1. The `docs/` Tree Organization and Content
The repository root contains a `docs/` directory housing all user-facing documentation, concepts, how-to guides, and contribution guidelines. 

- **`index.md`**: Serves as the landing page ("What is openpilot?"), introducing core capabilities like Adaptive Cruise Control (ACC), Automated Lane Centering (ALC), Forward Collision Warning (FCW), and Lane Departure Warning (LDW) [docs/index.md:1-12]().
- **`SAFETY.md`**: Outlines functional safety standards (ISO26262), driver monitoring prerequisites, actuator limits under ISO11270/ISO15622, and safety requirements for forks [docs/SAFETY.md:1-46]().
- **`contributing/roadmap.md`**: Outlines the path to openpilot 1.0, including end-to-end longitudinal control, sleep detection, and automated release pipelines [docs/contributing/roadmap.md:1-17]().
- **`how-to/`**: Practical guides for developers and users, such as connecting via SSH/ADB/serial console (`docs/how-to/connect-to-comma.md`) [docs/how-to/connect-to-comma.md:1-100]() and getting started with code modifications (`docs/how-to/turn-the-speed-blue.md`) [docs/how-to/turn-the-speed-blue.md:1-111]().

```mermaid
graph TD
  A["docs/ Root Directory"] --> B["docs/index.md"]
  A --> C["docs/SAFETY.md"]
  A --> D["docs/contributing/roadmap.md"]
  A --> E["docs/how-to/connect-to-comma.md"]
  A --> F["docs/how-to/turn-the-speed-blue.md"]
  A --> G["docs/serve.py"]
  A --> H["docs/template.html"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
```

Sources: [docs/index.md:1-12](), [docs/SAFETY.md:1-46](), [docs/contributing/roadmap.md:1-17](), [docs/how-to/connect-to-comma.md:1-100](), [docs/how-to/turn-the-speed-blue.md:1-111]()

---

## 2. Documentation Build and Serve Tooling
The documentation site uses a custom lightweight static site generator and development server implemented in `docs/serve.py` [docs/serve.py:1-43](). 

### Key Components
- **`DOCS_DIR` & `SITE_DIR`**: Resolves the documentation root and output destination `_site/` [docs/serve.py:14-15]().
- **`NAV` Registry**: A list of `(title, target)` tuples defining the sidebar navigation tree, supporting internal markdown files, external links, and section headers [docs/serve.py:21-43]().
- **`inject_glossary`**: Automatically scans parsed HTML bodies to inject glossary tooltips for recognized terms defined in `GLOSSARY_DESCRIPTIONS` [docs/serve.py:45-166]().
- **`template.html`**: Provides the structural layout, responsive CSS variables, sidebars, header social links, and glossary tooltip positioning styles [docs/template.html:1-160]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    S["docs/serve.py"]
    T["docs/template.html"]
    MD["docs/**/*.md"]
  end

  MD -->|"Parsed & Injected"| S
  T -->|"HTML Wrapper"| S
  S -->|"Generates static site"| OUT["docs/_site/"]

  style S fill:none,stroke:#000,stroke-width:1px
  style T fill:none,stroke:#000,stroke-width:1px
  style MD fill:none,stroke:#000,stroke-width:1px
  style OUT fill:none,stroke:#000,stroke-width:1px
```

Sources: [docs/serve.py:1-43](), [docs/template.html:1-160]()

---

## 3. Generated Vehicle Documentation (`CARS.md`)
Vehicle support documentation is automatically generated from vehicle definitions and configurations in the codebase.

- **`openpilot/selfdrive/car/docs.py`**: Gathers all supported car configurations and compiles them against templates to produce accurate vehicle capability matrices.
- **`openpilot/selfdrive/car/tests/test_docs.py`**: Contains `TestCarDocs` which executes `generate_cars_md` during test cycles to ensure `CARS.md` stays synchronized with code changes [openpilot/selfdrive/car/tests/test_docs.py:1-12]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    D["opendbc.car.docs / get_all_car_docs()"] --> T["openpilot.selfdrive.car.docs.generate_cars_md"]
    TC["openpilot.selfdrive.car.tests.test_docs.TestCarDocs"] -->|"Verifies generator"| T
  end
  T --> CARS["docs/CARS.md"]

  style D fill:none,stroke:#000,stroke-width:1px
  style T fill:none,stroke:#000,stroke-width:1px
  style TC fill:none,stroke:#000,stroke-width:1px
  style CARS fill:none,stroke:#000,stroke-width:1px
```

Sources: [openpilot/selfdrive/car/tests/test_docs.py:1-12]()

---

## 4. Contribution Guidelines and Policies
Open-source contributions to openpilot are governed by `docs/CONTRIBUTING.md`. Development is coordinated via GitHub pull requests and Discord [docs/CONTRIBUTING.md:1-6]().

### Core Priorities
1. **Safety**: Strictly maintained via `SAFETY.md` rules and `opendbc/safety` checks [docs/CONTRIBUTING.md:15]().
2. **Stability & Quality**: Well-tested bug fixes are prioritized over large feature additions [docs/CONTRIBUTING.md:15-22]().
3. **Scope Restrictions**: Style-only changes, large PRs (>500 lines), and unsolicited major UI design changes are discouraged or automatically closed [docs/CONTRIBUTING.md:30-36]().

### Pull Request Expectations
- Clearly stated purpose with direct contribution from every changed line [docs/CONTRIBUTING.md:48-50]().
- Verification steps (benchmarks for optimizations, before/after plots for tuning) [docs/CONTRIBUTING.md:51-54]().
- Successful CI test execution [docs/CONTRIBUTING.md:55]().

Sources: [docs/CONTRIBUTING.md:1-73](), [docs/SAFETY.md:1-46]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/system/camerad/webcam/README.md](openpilot/system/camerad/webcam/README.md)
- [openpilot/tools/cabana/SConscript](openpilot/tools/cabana/SConscript)
- [openpilot/tools/cabana/streams/abstractstream.h](openpilot/tools/cabana/streams/abstractstream.h)
- [openpilot/tools/cabana/streams/devicestream.cc](openpilot/tools/cabana/streams/devicestream.cc)
- [openpilot/tools/cabana/streams/devicestream.h](openpilot/tools/cabana/streams/devicestream.h)
- [openpilot/tools/cabana/streams/replaystream.cc](openpilot/tools/cabana/streams/replaystream.cc)
- [openpilot/tools/cabana/utils/util.cc](openpilot/tools/cabana/utils/util.cc)
- [openpilot/tools/cabana/utils/util.h](openpilot/tools/cabana/utils/util.h)
- [openpilot/tools/plotjuggler/README.md](openpilot/tools/plotjuggler/README.md)
- [tools/CTF.md](tools/CTF.md)
- [tools/README.md](tools/README.md)
- [tools/scripts/get_fingerprint.py](tools/scripts/get_fingerprint.py)

</details>



## Purpose and Scope

This document provides an overview of the development and debugging tools available in openpilot. These tools enable developers to analyze CAN bus data, debug system behavior, validate changes, and iterate on implementations efficiently. For detailed information about testing frameworks and CI/CD infrastructure, see [Development and Testing](#5).

## Overview

The openpilot development toolchain consists of interactive GUI applications for data analysis, specialized command-line utilities for system introspection, and a unified environment setup process. The ecosystem is designed to support both native development on Ubuntu 24.04/macOS and remote debugging on comma hardware [tools/README.md:3-12]().

| Category | Primary Tools | Purpose |
|----------|--------------|---------|
| **Interactive Analysis** | Cabana | CAN bus analysis, DBC editing, and signal visualization [tools/README.md:57]() |
| **Log Replay & Libraries** | Replay, `tools/lib` | High-fidelity re-running of recorded drives and log file parsing [tools/README.md:60-62]() |
| **Visualization** | JotPluggler / PlotJuggler | Time-series telemetry plotting and synchronized visualization [tools/README.md:61-62]() |
| **Vehicle & ECU Tools** | `fw_versions.py`, `get_fingerprint.py` | Firmware version fingerprinting and ECU configuration [tools/scripts/get_fingerprint.py:3-11]() |
| **Device Access & Misc** | `ssh.py`, `adb_ssh.sh`, joysticks | Remote device access, scripting, and auxiliary debugging utilities [tools/README.md:58-60]() |

Sources: [tools/README.md:1-64](), [openpilot/tools/cabana/SConscript:1-64](), [tools/scripts/get_fingerprint.py:1-31]()

## Development Tool Architecture

The following diagram illustrates how various data sources interface with the primary development tools through unified log and route abstractions.

Title: Tooling Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Data Sources"
        LiveDevice["Live Device<br/>msgq/zmq"]
        PandaHW["Panda Hardware<br/>USB/SPI"]
        LogFiles["Log Files<br/>rlog/qlog"]
        SocketCAN["SocketCAN<br/>Linux CAN"]
    end
    
    subgraph "Cabana - Interactive CAN Analysis"
        MainWindow["MainWindow<br/>tools/cabana/mainwin.cc"]
        
        subgraph "Stream Abstractions"
            DeviceStream["DeviceStream<br/>tools/cabana/streams/devicestream.cc"]
            PandaStream["PandaStream<br/>tools/cabana/streams/pandastream.cc"]
            ReplayStream["ReplayStream<br/>tools/cabana/streams/replaystream.cc"]
            SocketCanStream["SocketCanStream<br/>tools/cabana/streams/socketcanstream.cc"]
            AbstractStream["AbstractStream<br/>tools/cabana/streams/abstractstream.h"]
        end
        
        DeviceStream --> AbstractStream
        PandaStream --> AbstractStream
        ReplayStream --> AbstractStream
        SocketCanStream --> AbstractStream
        
        AbstractStream --> MainWindow
    end
    
    subgraph "Plotting and Replay"
        ReplayLib["Replay Tool<br/>tools/replay/replay.cc"]
        PlotJuggler["PlotJuggler / JotPluggler<br/>tools/plotjuggler/README.md"]
    end
    
    LogFiles --> ReplayLib
    ReplayLib --> PlotJuggler
    LiveDevice --> DeviceStream
    PandaHW --> PandaStream
    SocketCAN --> SocketCanStream
```

Sources: [openpilot/tools/cabana/SConscript:38-43](), [openpilot/tools/cabana/streams/abstractstream.h:23-113](), [tools/README.md:54-64]()

## Sub-Topics and Child Pages

### 6.1 Cabana CAN Analysis Tool
Cabana is an interactive CAN analyzer and DBC editor built with ImGui and C++ [tools/README.md:57](). It provides application shells, docking workspaces, settings management, and multiple stream sources (`ReplayStream`, `DeviceStream`, `PandaStream`, `SocketCanStream`) [openpilot/tools/cabana/SConscript:38-43]().
- For details, see [Cabana CAN Analysis Tool](#6.1).

Sources: [openpilot/tools/cabana/SConscript:38-43](), [tools/README.md:57]()

### 6.2 Replay and Log Libraries
The replay ecosystem encompasses segment managers, route and log readers (`LogReader`), frame readers (`FrameReader`), downloaders, and file management utilities under `tools/lib` [tools/README.md:60-62]().
- For details, see [Replay and Log Libraries](#6.2).

Sources: [tools/README.md:60-62]()

### 6.3 JotPluggler and PlotJuggler Visualization
Visualization tools include JotPluggler (an ImGui-based time-series plotter with custom series and DBC event extractors) and PlotJuggler plugins tailored for openpilot telemetry logs [tools/README.md:61]().
- For details, see [JotPluggler and PlotJuggler Visualization](#6.3).

Sources: [tools/README.md:61](), [openpilot/tools/plotjuggler/README.md:1-10]()

### 6.4 Vehicle Fingerprinting and ECU Tools
Tools for vehicle identification, ISO-TP parallel queries, VIN reading, and per-brand fingerprint databases under `tools/scripts/car` and `tools/scripts/get_fingerprint.py` [tools/scripts/get_fingerprint.py:1-31]().
- For details, see [Vehicle Fingerprinting and ECU Tools](#6.4).

Sources: [tools/scripts/get_fingerprint.py:1-31]()

### 6.5 Device Access and Misc Scripts
Utilities for SSH/ADB access helpers (`ssh.py`, `setup_ssh_keys.py`, `adb_ssh.sh`), joystick control, general maintenance scripts (`waste.py`, `retry.sh`), and profiling helpers [tools/README.md:58-60]().
- For details, see [Device Access and Misc Scripts](#6.5).

Sources: [tools/README.md:58-60]()

---

# Page: Cabana CAN Analysis Tool

# Cabana CAN Analysis Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/tools/cabana/SConscript](openpilot/tools/cabana/SConscript)
- [openpilot/tools/cabana/dbc/dbcmanager.cc](openpilot/tools/cabana/dbc/dbcmanager.cc)
- [openpilot/tools/cabana/dbc/dbcmanager.h](openpilot/tools/cabana/dbc/dbcmanager.h)
- [openpilot/tools/cabana/settings.cc](openpilot/tools/cabana/settings.cc)
- [openpilot/tools/cabana/settings.h](openpilot/tools/cabana/settings.h)
- [openpilot/tools/cabana/streams/abstractstream.cc](openpilot/tools/cabana/streams/abstractstream.cc)
- [openpilot/tools/cabana/streams/abstractstream.h](openpilot/tools/cabana/streams/abstractstream.h)
- [openpilot/tools/cabana/streams/devicestream.cc](openpilot/tools/cabana/streams/devicestream.cc)
- [openpilot/tools/cabana/streams/devicestream.h](openpilot/tools/cabana/streams/devicestream.h)
- [openpilot/tools/cabana/streams/livestream.cc](openpilot/tools/cabana/streams/livestream.cc)
- [openpilot/tools/cabana/streams/livestream.h](openpilot/tools/cabana/streams/livestream.h)
- [openpilot/tools/cabana/streams/replaystream.cc](openpilot/tools/cabana/streams/replaystream.cc)
- [openpilot/tools/cabana/ui/chart/chart.cc](openpilot/tools/cabana/ui/chart/chart.cc)
- [openpilot/tools/cabana/ui/chart/chartswidget.cc](openpilot/tools/cabana/ui/chart/chartswidget.cc)
- [openpilot/tools/cabana/ui/chart/chartswidget.h](openpilot/tools/cabana/ui/chart/chartswidget.h)
- [openpilot/tools/cabana/ui/chart/tiplabel.cc](openpilot/tools/cabana/ui/chart/tiplabel.cc)
- [openpilot/tools/cabana/ui/chart/tiplabel.h](openpilot/tools/cabana/ui/chart/tiplabel.h)
- [openpilot/tools/cabana/ui/dialogs/settingsdialog.cc](openpilot/tools/cabana/ui/dialogs/settingsdialog.cc)
- [openpilot/tools/cabana/ui/inistate.cc](openpilot/tools/cabana/ui/inistate.cc)
- [openpilot/tools/cabana/ui/inistate.h](openpilot/tools/cabana/ui/inistate.h)
- [openpilot/tools/cabana/ui/mainwin.cc](openpilot/tools/cabana/ui/mainwin.cc)
- [openpilot/tools/cabana/ui/mainwin.h](openpilot/tools/cabana/ui/mainwin.h)
- [openpilot/tools/cabana/ui/tools/findsignal.cc](openpilot/tools/cabana/ui/tools/findsignal.cc)
- [openpilot/tools/cabana/ui/tools/findsimilarbits.cc](openpilot/tools/cabana/ui/tools/findsimilarbits.cc)
- [openpilot/tools/cabana/ui/tools/routeinfo.cc](openpilot/tools/cabana/ui/tools/routeinfo.cc)
- [openpilot/tools/cabana/ui/widgets/historylog.cc](openpilot/tools/cabana/ui/widgets/historylog.cc)
- [openpilot/tools/cabana/ui/widgets/messageswidget.cc](openpilot/tools/cabana/ui/widgets/messageswidget.cc)
- [openpilot/tools/cabana/ui/widgets/videowidget.cc](openpilot/tools/cabana/ui/widgets/videowidget.cc)
- [openpilot/tools/cabana/utils/util.cc](openpilot/tools/cabana/utils/util.cc)
- [openpilot/tools/cabana/utils/util.h](openpilot/tools/cabana/utils/util.h)

</details>



Cabana is a Dear ImGui-based desktop application for real-time and recorded CAN bus message analysis, signal reverse engineering, and DBC editing [openpilot/tools/cabana/ui/mainwin.cc:38-76](), [openpilot/tools/cabana/SConscript:44-58](). It provides interactive binary message visualization, multi-signal time-series charting, camera/video synchronization, and tools for finding signal patterns.

For deep technical details on UI components, charts, and video rendering, see [Cabana UI Widgets and Charts](#6.1.1). For details on stream backends, DBC core data types, and the test suite, see [Cabana Streams, DBC Core and Tests](#6.1.2).

## Application Architecture & Shell

Cabana is built around a custom Dear ImGui application shell powered by GLFW and OpenGL [openpilot/tools/cabana/ui/mainwin.cc:11-39](), [openpilot/tools/cabana/SConscript:45-63](). The `MainWindow` class coordinates the application menu bar, dockable windows, file management, and tool dialogs [openpilot/tools/cabana/ui/mainwin.cc:38-178]().

```mermaid
graph TB
    MainWindow["MainWindow<br/>(mainwin.cc)"]
    
    subgraph "Application Shell"
        MenuBar["Menu Bar & File/Edit/View/Tools<br/>(mainwin.cc)"]
        SettingsDialog["SettingsDialog<br/>(settingsdialog.cc)"]
    end
    
    subgraph "Dockable Panels"
        MessagesWidget["MessagesWidget<br/>(messageswidget.cc)"]
        VideoWidget["VideoWidget<br/>(videowidget.cc)"]
        ChartsWidget["ChartsWidget<br/>(chartswidget.cc)"]
    end
    
    subgraph "Core Subsystems"
        DBCManager["DBCManager<br/>(dbcmanager.cc)"]
        AbstractStream["AbstractStream<br/>(abstractstream.cc)"]
        UndoStack["UndoStack<br/>(commands.cc)"]
    end
    
    MainWindow --> MenuBar
    MainWindow --> SettingsDialog
    MainWindow --> MessagesWidget
    MainWindow --> VideoWidget
    MainWindow --> ChartsWidget
    
    MainWindow --> DBCManager
    MainWindow --> AbstractStream
    MainWindow --> UndoStack
```

**Sources:** [openpilot/tools/cabana/ui/mainwin.cc:38-178](), [openpilot/tools/cabana/ui/dialogs/settingsdialog.cc:43-101](), [openpilot/tools/cabana/SConscript:38-40]()

## Stream Sources

Cabana supports multiple data backends via the `AbstractStream` interface hierarchy [openpilot/tools/cabana/SConscript:38-42](). Startup options select between recorded routes, live connected devices, Panda hardware interfaces, or SocketCAN sockets [openpilot/tools/cabana/ui/mainwin.cc:67-75]().

For details on stream implementations, see [Cabana Streams, DBC Core and Tests](#6.1.2).

**Sources:** [openpilot/tools/cabana/ui/mainwin.cc:67-75](), [openpilot/tools/cabana/SConscript:38-42]()

## DBC Management and Signal Editing

Cabana manages CAN message databases through `DBCManager`, supporting multiple simultaneous DBC files mapped to individual bus sources [openpilot/tools/cabana/ui/mainwin.cc:61-127](), [openpilot/tools/cabana/dbc/dbcmanager.cc:1](). It automatically loads vehicle-specific DBC files by matching car fingerprints against `car_fingerprint_to_dbc.json` [openpilot/tools/cabana/ui/mainwin.cc:44-90](), [openpilot/tools/cabana/SConscript:83-88]().

For details on DBC core structures and file parsers, see [Cabana Streams, DBC Core and Tests](#6.1.2).

**Sources:** [openpilot/tools/cabana/ui/mainwin.cc:44-127](), [openpilot/tools/cabana/SConscript:83-88]()

## UI Widgets, Charts, and Video

Cabana's interface is organized into specialized panels:
- **MessagesWidget**: Displays active CAN messages with frequency, count, and live byte views [openpilot/tools/cabana/ui/widgets/messageswidget.cc:23-81]().
- **ChartsWidget & ChartView**: Time-series visualization supporting custom ranges, tabbed views, downsampling via `SegmentTree`, and value tooltips (`TipLabel`) [openpilot/tools/cabana/ui/chart/chartswidget.cc:25-117](), [openpilot/tools/cabana/ui/chart/chart.cc:42-125](), [openpilot/tools/cabana/ui/chart/tiplabel.cc:75-129](), [openpilot/tools/cabana/utils/util.h:16-27]().
- **VideoWidget**: Renders route video frames using `libavcodec` for JPEG decoding alongside playback control tools [openpilot/tools/cabana/ui/widgets/videowidget.cc:61-114](), [openpilot/tools/cabana/ui/widgets/videowidget.cc:142-153]().
- **Analysis Tools**: Advanced diagnostic features including `FindSignalDlg` and `FindSimilarBitsDlg` [openpilot/tools/cabana/ui/tools/findsignal.cc:64-100](), [openpilot/tools/cabana/ui/tools/findsimilarbits.cc:11-79]().

For deep architectural details on widgets, charts, and video rendering, see [Cabana UI Widgets and Charts](#6.1.1).

**Sources:** [openpilot/tools/cabana/ui/widgets/messageswidget.cc:23-81](), [openpilot/tools/cabana/ui/chart/chartswidget.cc:25-117](), [openpilot/tools/cabana/ui/chart/chart.cc:42-125](), [openpilot/tools/cabana/ui/widgets/videowidget.cc:61-153](), [openpilot/tools/cabana/ui/tools/findsignal.cc:64-100](), [openpilot/tools/cabana/ui/tools/findsimilarbits.cc:11-79](), [openpilot/tools/cabana/utils/util.h:16-27]()

## Settings, Themes, and Preferences

The `SettingsDialog` manages user preferences including color themes (Light/Dark), cache time limits (`max_cached_minutes`), chart layout dimensions, and live stream logging configuration [openpilot/tools/cabana/ui/dialogs/settingsdialog.cc:43-111](). Settings are persisted across sessions to govern stream caching and rendering behaviors.

**Sources:** [openpilot/tools/cabana/ui/dialogs/settingsdialog.cc:43-111]()

---

# Page: Cabana UI Widgets and Charts

# Cabana UI Widgets and Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/tools/cabana/core/color.h](openpilot/tools/cabana/core/color.h)
- [openpilot/tools/cabana/core/settings.h](openpilot/tools/cabana/core/settings.h)
- [openpilot/tools/cabana/ui/app.cc](openpilot/tools/cabana/ui/app.cc)
- [openpilot/tools/cabana/ui/chart/chart.h](openpilot/tools/cabana/ui/chart/chart.h)
- [openpilot/tools/cabana/ui/chart/signalselector.cc](openpilot/tools/cabana/ui/chart/signalselector.cc)
- [openpilot/tools/cabana/ui/chart/sparkline.cc](openpilot/tools/cabana/ui/chart/sparkline.cc)
- [openpilot/tools/cabana/ui/chart/sparkline.h](openpilot/tools/cabana/ui/chart/sparkline.h)
- [openpilot/tools/cabana/ui/dialogs/filedialog.cc](openpilot/tools/cabana/ui/dialogs/filedialog.cc)
- [openpilot/tools/cabana/ui/dialogs/routesdialog.cc](openpilot/tools/cabana/ui/dialogs/routesdialog.cc)
- [openpilot/tools/cabana/ui/dialogs/streamselector.cc](openpilot/tools/cabana/ui/dialogs/streamselector.cc)
- [openpilot/tools/cabana/ui/dropdown.h](openpilot/tools/cabana/ui/dropdown.h)
- [openpilot/tools/cabana/ui/helpoverlay.cc](openpilot/tools/cabana/ui/helpoverlay.cc)
- [openpilot/tools/cabana/ui/helpoverlay.h](openpilot/tools/cabana/ui/helpoverlay.h)
- [openpilot/tools/cabana/ui/icons.h](openpilot/tools/cabana/ui/icons.h)
- [openpilot/tools/cabana/ui/theme.cc](openpilot/tools/cabana/ui/theme.cc)
- [openpilot/tools/cabana/ui/theme.h](openpilot/tools/cabana/ui/theme.h)
- [openpilot/tools/cabana/ui/tools/tooldialog.h](openpilot/tools/cabana/ui/tools/tooldialog.h)
- [openpilot/tools/cabana/ui/util.cc](openpilot/tools/cabana/ui/util.cc)
- [openpilot/tools/cabana/ui/util.h](openpilot/tools/cabana/ui/util.h)
- [openpilot/tools/cabana/ui/widgets/binaryview.cc](openpilot/tools/cabana/ui/widgets/binaryview.cc)
- [openpilot/tools/cabana/ui/widgets/cameraview.cc](openpilot/tools/cabana/ui/widgets/cameraview.cc)
- [openpilot/tools/cabana/ui/widgets/cameraview.h](openpilot/tools/cabana/ui/widgets/cameraview.h)
- [openpilot/tools/cabana/ui/widgets/detailwidget.cc](openpilot/tools/cabana/ui/widgets/detailwidget.cc)
- [openpilot/tools/cabana/ui/widgets/detailwidget.h](openpilot/tools/cabana/ui/widgets/detailwidget.h)
- [openpilot/tools/cabana/ui/widgets/messagebytes.cc](openpilot/tools/cabana/ui/widgets/messagebytes.cc)
- [openpilot/tools/cabana/ui/widgets/messagebytes.h](openpilot/tools/cabana/ui/widgets/messagebytes.h)
- [openpilot/tools/cabana/ui/widgets/scrollabletabbar.cc](openpilot/tools/cabana/ui/widgets/scrollabletabbar.cc)
- [openpilot/tools/cabana/ui/widgets/signalview.cc](openpilot/tools/cabana/ui/widgets/signalview.cc)
- [openpilot/tools/cabana/ui/widgets/signalview.h](openpilot/tools/cabana/ui/widgets/signalview.h)
- [openpilot/tools/cabana/ui/widgets/videowidget.h](openpilot/tools/cabana/ui/widgets/videowidget.h)

</details>



This page details the implementation, architecture, and data flow of Cabana's user interface layer, built using Dear ImGui and ImPlot. Cabana provides an interactive CAN analysis and DBC editing environment, featuring real-time signal inspection, bit-level binary views, sparklines, full charts, video playback synchronized with route segments, and custom styling systems.

---

## 1. Theming and Styling Engine

Cabana implements a dynamic theming engine capable of switching between dark and light palettes (`DARK_PALETTE` and `LIGHT_PALETTE`) at runtime [openpilot/tools/cabana/ui/theme.cc:14-40](). The color system manages UI hierarchy using semantic roles defined in the `Palette` structure [openpilot/tools/cabana/ui/theme.h:8-22]().

Fonts are loaded dynamically via FreeType through `loadFonts()`, combining proportional UI fonts (`Inter-Regular.ttf`, `Inter-SemiBold.ttf`), monospace fonts (`JetBrainsMono-Medium.ttf`), and embedded Bootstrap Icon glyph ranges [openpilot/tools/cabana/ui/theme.cc:48-68,104-115]().

```mermaid
graph TD
    A[loadFonts] --> B[Inter-Regular.ttf]
    A --> C[Inter-SemiBold.ttf]
    A --> D[JetBrainsMono-Medium.ttf]
    A --> E[Bootstrap Icons TTF]
    F[applyTheme] --> G[Palette Selection]
    G --> H[DARK_PALETTE]
    G --> I[LIGHT_PALETTE]
    H --> J[ImGuiStyle Configuration]
    I --> J
```
**Sources**: `openpilot/tools/cabana/ui/theme.cc:14-115` [openpilot/tools/cabana/ui/theme.cc:14-115](), `openpilot/tools/cabana/ui/theme.h:8-22` [openpilot/tools/cabana/ui/theme.h:8-22]()

---

## 2. Core UI Widgets

### DetailWidget
`DetailWidget` serves as the primary message inspection container [openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82](). It manages tab navigation for messages, integrates heatmaps for message activity across time ranges or live streams, and hosts both `BinaryView` and `SignalView`.

### SignalView and SignalModel
`SignalView` provides a hierarchical tree view representing individual CAN signals parsed via a DBC file. Backed by `SignalModel`, it handles signal addition, modification, removal, and properties such as endianness, signedness, scaling factors, offsets, and value descriptions [openpilot/tools/cabana/ui/widgets/signalview.cc:71-170]().

### BinaryView
`BinaryView` renders a byte-and-bit grid visualization for a selected CAN message [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-87](). It tracks bit flips (`bit_flip_tracker_`) and displays heatmaps indicating frequency of change over the selected time range or in live streaming mode [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-68](). It also binds keyboard shortcuts (`X`, `Backspace`, `Delete`, `E`, `S`, `C`, `P`, `G`) for quick signal manipulation [openpilot/tools/cabana/ui/widgets/binaryview.cc:89-122]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    DetailWidget["DetailWidget (detailwidget.cc)"] --> BinaryView["BinaryView (binaryview.cc)"]
    DetailWidget --> SignalView["SignalView (signalview.cc)"]
    SignalView --> SignalModel["SignalModel (signalview.cc)"]
    BinaryView --> UndoStack["UndoStack (commands.h)"]
    SignalModel --> DBC["DBC Manager (dbc.h)"]
```
**Sources**: `openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82` [openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82](), `openpilot/tools/cabana/ui/widgets/signalview.cc:71-170` [openpilot/tools/cabana/ui/widgets/signalview.cc:71-170](), `openpilot/tools/cabana/ui/widgets/binaryview.cc:58-122` [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-122]()

---

## 3. Sparklines and Charts

### Sparkline Implementation
`Sparkline` renders lightweight time-series curves directly inside signal lists without incurring the performance overhead of full ImPlot chart instances [openpilot/tools/cabana/ui/chart/sparkline.cc:9-54](). 

Data points are filtered and scaled based on a rolling time window (`window_end - range`) [openpilot/tools/cabana/ui/chart/sparkline.cc:25-38]() and snapped to framebuffer pixel boundaries to prevent shimmering artifacts during smooth scrolling [openpilot/tools/cabana/ui/chart/sparkline.cc:119-130](). Sharp inflection points are automatically segmented to preserve peak fidelity [openpilot/tools/cabana/ui/chart/sparkline.cc:137-156]().

### SignalSelector and Charts
`SignalSelector` provides a modal dialog interface allowing engineers to query available signals across all received CAN messages and assign them to multi-signal chart views [openpilot/tools/cabana/ui/chart/signalselector.cc:13-104]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    Sparkline["Sparkline::update (sparkline.cc)"] --> PointExtraction["Filter & Scale Points"]
    PointExtraction --> RenderPath["Sparkline::render (sparkline.cc)"]
    RenderPath --> DrawPath["Sparkline::draw (sparkline.cc)"]
    SignalSelector["SignalSelector::draw (signalselector.cc)"] --> MsgCombo["Message ComboBox Filter"]
    MsgCombo --> AvailableList["Available Signals List"]
    AvailableList --> SelectedList["Selected Signals List"]
```
**Sources**: `openpilot/tools/cabana/ui/chart/sparkline.cc:9-164` [openpilot/tools/cabana/ui/chart/sparkline.cc:9-163](), `openpilot/tools/cabana/ui/chart/signalselector.cc:13-161` [openpilot/tools/cabana/ui/chart/signalselector.cc:13-160]()

---

## 4. Video Widget and Camera View

`VideoWidget`, `StreamCameraView`, and `Slider` coordinate route video playback with CAN telemetry data [openpilot/tools/cabana/ui/widgets/videowidget.h:22-121]().

- **`Slider`**: Manages timeline scrubbing, scaling timestamps into integer ranges, and reporting drag states and hover intervals [openpilot/tools/cabana/ui/widgets/videowidget.h:22-56]().
- **`StreamCameraView`**: Extends `CameraWidget` to render road or wide-angle camera streams alongside asynchronous qlog thumbnail decoding handled via background worker pools (`parseQLog`) [openpilot/tools/cabana/ui/widgets/videowidget.h:58-81]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    VideoWidget["VideoWidget (videowidget.h)"] --> Slider["Slider (videowidget.h)"]
    VideoWidget --> StreamCameraView["StreamCameraView (videowidget.h)"]
    StreamCameraView --> LogReader["LogReader (logreader.h)"]
    StreamCameraView --> ThreadPool["ThreadPool (threadpool.cc)"]
```
**Sources**: `openpilot/tools/cabana/ui/widgets/videowidget.h:22-121` [openpilot/tools/cabana/ui/widgets/videowidget.h:22-121]()

---

## 5. Dialogs and UI Utility Helpers

Cabana's utility layer (`util.cc` / `util.h`) provides common UI components tailored for Dear ImGui workflows:
- **Validated Inputs**: `validatedInput()` and `validatedText()` integrate real-time filter callbacks (`nameValidator`, `doubleValidator`, `ipValidator`) to restrict malformed input before committing changes to memory [openpilot/tools/cabana/ui/util.cc:33-161]().
- **Dialogs**: `dialogButtons()` standardizes cancel/accept layouts with built-in escape handling [openpilot/tools/cabana/ui/util.h:114-121]().
- **`RoutesDialog`**: Manages remote route fetching, cloud authentication (Google, Apple, GitHub via `PyDownloader`), and device dongle selection [openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    RoutesDialog["RoutesDialog::open (routesdialog.cc)"] --> FetchDev["fetchDevices()"]
    FetchDev --> DeviceList["setDeviceList()"]
    DeviceList --> FetchRoutes["fetchRoutes()"]
    FetchRoutes --> RouteList["setRouteList()"]
    RouteList --> Auth["PyDownloader::authenticate (py_downloader.h)"]
```
**Sources**: `openpilot/tools/cabana/ui/util.cc:33-161` [openpilot/tools/cabana/ui/util.cc:33-161](), `openpilot/tools/cabana/ui/util.h:114-121` [openpilot/tools/cabana/ui/util.h:114-121](), `openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175` [openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175]()

---

# Page: Cabana Streams, DBC Core and Tests

# Cabana Streams, DBC Core and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/tools/cabana/.gitignore](openpilot/tools/cabana/.gitignore)
- [openpilot/tools/cabana/core/can_data.h](openpilot/tools/cabana/core/can_data.h)
- [openpilot/tools/cabana/core/heatmap.h](openpilot/tools/cabana/core/heatmap.h)
- [openpilot/tools/cabana/core/message_id.h](openpilot/tools/cabana/core/message_id.h)
- [openpilot/tools/cabana/routes.cc](openpilot/tools/cabana/routes.cc)
- [openpilot/tools/cabana/routes.h](openpilot/tools/cabana/routes.h)
- [openpilot/tools/cabana/streams/pandastream.cc](openpilot/tools/cabana/streams/pandastream.cc)
- [openpilot/tools/cabana/streams/pandastream.h](openpilot/tools/cabana/streams/pandastream.h)
- [openpilot/tools/cabana/streams/replaystream.h](openpilot/tools/cabana/streams/replaystream.h)
- [openpilot/tools/cabana/streams/socketcanstream.cc](openpilot/tools/cabana/streams/socketcanstream.cc)
- [openpilot/tools/cabana/streams/socketcanstream.h](openpilot/tools/cabana/streams/socketcanstream.h)
- [openpilot/tools/cabana/tests/test_cabana.cc](openpilot/tools/cabana/tests/test_cabana.cc)
- [openpilot/tools/cabana/tests/test_cabana_ui.py](openpilot/tools/cabana/tests/test_cabana_ui.py)
- [openpilot/tools/cabana/ui/dialogs/routesdialog.h](openpilot/tools/cabana/ui/dialogs/routesdialog.h)
- [openpilot/tools/cabana/ui/widgets/binarysignals.h](openpilot/tools/cabana/ui/widgets/binarysignals.h)
- [openpilot/tools/cabana/ui/widgets/binaryview.h](openpilot/tools/cabana/ui/widgets/binaryview.h)
- [openpilot/tools/cabana/utils/strings.cc](openpilot/tools/cabana/utils/strings.cc)

</details>



## Purpose and Scope
This document details the architectural design and implementation of Cabana's data streaming abstractions, the DBC database core and manager, remote route fetching dialogs, and the comprehensive test suite. Cabana relies on a flexible streaming layer (`AbstractStream`) to ingest CAN data from diverse sources (replay files, live shared memory, physical devices, Panda hardware, and SocketCAN interfaces), a robust DBC parsing and management core, and automated native and UI tests.

---

## 1. AbstractStream and Stream Backends

Cabana abstracts data ingestion through the `AbstractStream` interface, allowing UI widgets and analysis algorithms to remain agnostic to whether CAN messages originate from recorded route logs, live shared memory processes, hardware devices, or Linux network sockets.

### ReplayStream
`ReplayStream` inherits from `AbstractStream` [tools/cabana/streams/replaystream.h:11]() and wraps the core `Replay` engine [tools/cabana/streams/replaystream.h:39](). It manages time seeking, speed adjustment, pause/resume state, and route segment merging.

- **Key Functions**:
  - `loadRoute(...)`: Loads segment logs from disk or remote blob storage into the replay context [tools/cabana/streams/replaystream.h:16]().
  - `seekTo(double ts)`: Seeks the replay timeline to the specified timestamp `ts` [tools/cabana/streams/replaystream.h:18]().
  - `pause(bool pause)`: Toggles playback state [tools/cabana/streams/replaystream.h:32]().

### Hardware and Network Stream Backends
Physical and live interfaces inherit from `AbstractStream` variants:
- **PandaStream**: Connects to comma Panda hardware via serial number [tools/cabana/streams/pandastream.cc:7-16](), configures CAN speeds and CAN-FD data bitrates [tools/cabana/streams/pandastream.cc:24-36](), and polls raw CAN frames in a dedicated thread to package them into Cap'n Proto event messages [tools/cabana/streams/pandastream.cc:40-73]().
- **SocketCanStream**: Interfaces with Linux SocketCAN devices (e.g., `vcan0`) [tools/cabana/streams/socketcanstream.cc:12]() by opening a raw CAN socket (`PF_CAN`), enabling CAN-FD frames [tools/cabana/streams/socketcanstream.cc:45-47](), binding to the network interface [tools/cabana/streams/socketcanstream.cc:49-66](), and translating raw `canfd_frame` structs into Cap'n Proto events [tools/cabana/streams/socketcanstream.cc:75-93]().

```mermaid
graph TD
    A["AbstractStream"] --> B["ReplayStream"]
    A --> C["PandaStream"]
    A --> D["SocketCanStream"]
    A --> E["LiveStream / DeviceStream"]
    
    B -->|Wraps| F["Replay (tools/replay/replay.h)"]
    C -->|Polls USB/SPI| G["Panda Hardware"]
    D -->|Reads Socket| H["Linux SocketCAN (vcan0)"]
    E -->|Subscribes| I["msgq / cereal IPC"]

    subgraph "Code Entities"
    B
    C
    D
    F
    end
```
*Sources: [tools/cabana/streams/replaystream.h:11-43](), [tools/cabana/streams/pandastream.cc:7-73](), [tools/cabana/streams/socketcanstream.cc:12-93]()*

---

## 2. DBC Manager and Message/Signal Core Types

The DBC subsystem parses, modifies, and queries Vector DBC files, associating raw CAN message addresses with structured signals, multiplexors, value descriptions, and comments.

### MessageId and Addressing
CAN messages are identified by the `MessageId` struct, which pairs a bus source byte (`source`) with a 32-bit CAN identifier (`address`) [tools/cabana/core/message_id.h:12-14](). 
- **Parsing**: `MessageId::parse(const std::string &s)` strictly parses strings formatted as `bus:HEX` (e.g., `0:160`), returning an `std::optional<MessageId>` [tools/cabana/core/message_id.h:16-26]().
- **Hashing**: A custom `std::hash<MessageId>` specialization enables efficient storage in hash maps across views [tools/cabana/core/message_id.h:34-36]().

### DBCManager and DBCFile
`DBCManager` coordinates multiple DBC files loaded across different message sources [tools/cabana/tests/test_cabana.cc:188](). It exposes signals for state updates:
- `signalAdded`: Triggered when a new signal is added to a message [tools/cabana/tests/test_cabana.cc:193]().
- `fileChanged`: Triggered when a DBC file is loaded or modified [tools/cabana/tests/test_cabana.cc:194]().
- `maskUpdated`: Triggered when bit extraction masks change [tools/cabana/tests/test_cabana.cc:195]().

`DBCFile` parses text contents, handling message definitions (`BO_`), signal bit ranges, scaling factors, offsets, value descriptions (`VAL_`), and comments (`CM_`) [tools/cabana/tests/test_cabana.cc:36-169]().

### Heatmap and Multiplexing Core
- **HeatmapCounts**: Tracks byte-level and bit-level change frequencies (`bits`, `bytes`, `previous`) to render real-time binary view heatmaps [tools/cabana/core/heatmap.h:9-28]().
- **binaryViewSignals**: Determines which signals own payload bits for a given message by evaluating multiplexor switch values against raw payload bytes [tools/cabana/ui/widgets/binarysignals.h:11-31]().

```mermaid
graph TD
    A["DBCManager"] -->|Manages| B["DBCFile"]
    B -->|Contains| C["Msg Struct"]
    C -->|Has Signals| D["cabana::Signal"]
    C -->|Has Multiplexor| E["Multiplexor Selector"]
    
    F["MessageId (source:address)"] -->|Identifies| C
    G["BinaryView"] -->|Queries Active Signals| H["binaryViewSignals()"]
    H -->|Evaluates Payload| E
    
    subgraph "Core Data Types"
    F
    C
    D
    end
```
*Sources: [tools/cabana/core/message_id.h:12-36](), [tools/cabana/core/heatmap.h:9-28](), [tools/cabana/ui/widgets/binarysignals.h:11-31](), [tools/cabana/tests/test_cabana.cc:128-205]()*

---

## 3. Routes Dialog and Remote Route Fetching

The `RoutesDialog` class provides an interactive remote route browser, enabling users to authenticate, query available comma devices, and fetch route segments from cloud storage [tools/cabana/ui/dialogs/routesdialog.h:13-55]().

### Implementation Architecture
- **Authentication**: Supports token acquisition and sign-in via designated identity providers (`signIn(provider)`) [tools/cabana/ui/dialogs/routesdialog.h:22]().
- **Device & Route Lists**: Asynchronous worker threads fetch device identifiers (`fetchDevices()`) and route lists (`fetchRoutes()`) [tools/cabana/ui/dialogs/routesdialog.h:21, 26]().
- **Lifecycle Guarding**: Uses `std::shared_ptr<bool> alive_` to guard main-thread callbacks from detached worker threads if the dialog is destroyed mid-fetch [tools/cabana/ui/dialogs/routesdialog.h:53-54]().
- **Request Dropping**: Tracks `fetch_id` to discard responses from obsolete or superseded network requests [tools/cabana/ui/dialogs/routesdialog.h:45]().

```mermaid
graph TD
    A["RoutesDialog::open()"] -->|Spawns Worker| B["fetchDevices()"]
    B -->|Populates| C["State::devices"]
    C -->|User Selects Device| D["fetchRoutes()"]
    D -->|Queries API| E["routes::RouteInfo"]
    E -->|Populates| F["State::routes"]
    F -->|User Selects Route| G["on_done Callback (accepted=true)"]
    
    subgraph "Dialog State Management"
    C
    F
    end
```
*Sources: [tools/cabana/ui/dialogs/routesdialog.h:13-55]()*, [tools/cabana/routes.cc](), [tools/cabana/routes.h]()

---

## 4. Cabana Test Suite

Cabana maintains a rigorous test suite comprising native C++ unit tests and Python-based UI integration tests.

### Native Tests (`test_cabana.cc`)
The native test suite (`tools/cabana/tests/test_cabana.cc`) exercises core non-UI modules:
- **`test_message_id_parsing`**: Validates strict parsing rules, boundary conditions (`255:FFFFFFFF`), and rejection of malformed message IDs (`"1:1junk"`, `"-1:123"`) [tools/cabana/tests/test_cabana.cc:24-34]().
- **`test_generate_dbc`**: Ensures round-trip fidelity by parsing `tesla_can.dbc`, generating DBC text, re-parsing it, and verifying identical message and signal structures [tools/cabana/tests/test_cabana.cc:36-55]().
- **`test_comment_order` & `test_escaped_quotes`**: Verifies comment serialization ordering (`CM_ BO_` followed by `CM_ SG_`) and string quote escaping [tools/cabana/tests/test_cabana.cc:57-103]().
- **`test_parse_opendbc`**: Iterates through all `.dbc` files in the `OPENDBC_FILE_PATH` directory to verify parsing compliance across openpilot's entire vehicle database [tools/cabana/tests/test_cabana.cc:171-185]().
- **`test_dbc_manager`**: Tests signal addition, file changing, and mask updating callbacks emitted by `DBCManager` [tools/cabana/tests/test_cabana.cc:187-205]().

### UI Tests (`test_cabana_ui.py`)
Python integration tests validate executable compilation and command-line arguments [tools/cabana/tests/test_cabana_ui.py:1-14](). For instance, `TestCabanaUi::test_help` invokes `./cabana -h` and asserts a zero return code and valid usage output [tools/cabana/tests/test_cabana_ui.py:10-14]().

```mermaid
graph TD
    A["test_runner / Make"] -->|Executes| B["test_cabana (Native C++)"]
    A -->|Executes| C["test_cabana_ui.py (Python)"]
    
    B --> D["test_message_id_parsing()"]
    B --> E["test_generate_dbc()"]
    B --> F["test_parse_opendbc()"]
    B --> G["test_dbc_manager()"]
    
    C --> H["subprocess.run(./cabana -h)"]

    subgraph "Test Execution Suite"
    D
    E
    F
    G
    H
    end
```
*Sources: [tools/cabana/tests/test_cabana.cc:24-205](), [tools/cabana/tests/test_cabana_ui.py:1-14]()*

---

# Page: Replay and Log Libraries

# Replay and Log Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/common/yuv.cc](openpilot/common/yuv.cc)
- [openpilot/common/yuv.h](openpilot/common/yuv.h)
- [openpilot/system/loggerd/encoder/ffmpeg_encoder.cc](openpilot/system/loggerd/encoder/ffmpeg_encoder.cc)
- [openpilot/tools/cabana/ui/chart/downsample.h](openpilot/tools/cabana/ui/chart/downsample.h)
- [openpilot/tools/cabana/ui/threadpool.h](openpilot/tools/cabana/ui/threadpool.h)
- [openpilot/tools/camerastream/README.md](openpilot/tools/camerastream/README.md)
- [openpilot/tools/camerastream/compressed_vipc.py](openpilot/tools/camerastream/compressed_vipc.py)
- [openpilot/tools/camerastream/ffmpeg_decoder.py](openpilot/tools/camerastream/ffmpeg_decoder.py)
- [openpilot/tools/jotpluggler/SConscript](openpilot/tools/jotpluggler/SConscript)
- [openpilot/tools/jotpluggler/runtime.cc](openpilot/tools/jotpluggler/runtime.cc)
- [openpilot/tools/lib/auth.py](openpilot/tools/lib/auth.py)
- [openpilot/tools/lib/auth_config.py](openpilot/tools/lib/auth_config.py)
- [openpilot/tools/lib/file_downloader.py](openpilot/tools/lib/file_downloader.py)
- [openpilot/tools/lib/route.py](openpilot/tools/lib/route.py)
- [openpilot/tools/replay/.gitignore](openpilot/tools/replay/.gitignore)
- [openpilot/tools/replay/SConscript](openpilot/tools/replay/SConscript)
- [openpilot/tools/replay/filereader.cc](openpilot/tools/replay/filereader.cc)
- [openpilot/tools/replay/framereader.cc](openpilot/tools/replay/framereader.cc)
- [openpilot/tools/replay/framereader.h](openpilot/tools/replay/framereader.h)
- [openpilot/tools/replay/logreader.cc](openpilot/tools/replay/logreader.cc)
- [openpilot/tools/replay/py_downloader.cc](openpilot/tools/replay/py_downloader.cc)
- [openpilot/tools/replay/py_downloader.h](openpilot/tools/replay/py_downloader.h)
- [openpilot/tools/replay/replay.cc](openpilot/tools/replay/replay.cc)
- [openpilot/tools/replay/replay.h](openpilot/tools/replay/replay.h)
- [openpilot/tools/replay/route.cc](openpilot/tools/replay/route.cc)
- [openpilot/tools/replay/seg_mgr.cc](openpilot/tools/replay/seg_mgr.cc)
- [openpilot/tools/replay/seg_mgr.h](openpilot/tools/replay/seg_mgr.h)
- [openpilot/tools/replay/tests/test_route.cc](openpilot/tools/replay/tests/test_route.cc)
- [openpilot/tools/replay/util.cc](openpilot/tools/replay/util.cc)
- [openpilot/tools/replay/util.h](openpilot/tools/replay/util.h)

</details>



This page documents the internal architecture, implementation, and data flow of openpilot's replay tool and support libraries (`tools/replay`, `tools/lib`, and `tools/camerastream`). These libraries provide deterministic playback of recorded drives, segment caching, video decoding, log parsing, authentication against comma servers, and remote route/file downloading.

---

## 1. Purpose and Scope

The `replay` subsystem and `tools/lib` modules bridge raw driving logs (`rlog`, `qlog`, `.hevc` camera streams) with developer tools like Cabana, JotPluggler, and custom analysis scripts. 

* **Segment Management (`SegmentManager`, `Route`)**: Orchestrates local and remote segment discovery, caching, and background loading.
* **Log and Frame Readers (`LogReader`, `FrameReader`)**: Parses Cap'n Proto `cereal::Event` messages and decodes H.265/HEVC or TS video streams using hardware or software decoders.
* **Download & Auth Subsystem (`PyDownloader`, `file_downloader.py`, `auth.py`)**: Manages OAuth authentication (`auth.py`) against comma endpoints and streams compressed route files through local caches.

Sources: [openpilot/tools/replay/SConscript:1-14](), [openpilot/tools/replay/seg_mgr.h:1-68](), [openpilot/tools/replay/py_downloader.h:1-30]()

---

## 2. Replay Core Architecture and Segment Management

The C++ replay engine is structured around route parsing, segment caching, and background thread management.

### Route Parsing and Identification (`Route`)
The `Route` class (`tools/replay/route.cc`) parses route identifiers, supporting modern dongle-timestamp strings as well as legacy path structures and range specifiers (`/:15`, `--5`).

```cpp
// Example route range parsing logic
RouteIdentifier Route::parseRoute(const std::string &str);
```

`Route::load()` delegates to `loadFromServer()`, `loadFromLocal()`, or `loadFromAutoSource()` depending on whether data resides on the comma server, a local directory, or via `auto_source.py`.

Title: "Route and Segment Management Code Entities"
```mermaid
graph TD
    subgraph "Code Entity Space: Route & Segments"
        RS["Route::parseRoute(str)"] --> LD["Route::load()"]
        LD --> LFS["Route::loadFromServer()"]
        LD --> LFL["Route::loadFromLocal()"]
        LD --> LFAS["Route::loadFromAutoSource()"]
        LFS --> PD["PyDownloader::getRouteFiles()"]
        
        SM["SegmentManager::load()"] --> RT["Route route_"]
        SM --> MCC["SegmentManager::manageSegmentCache()"]
        MCC --> LIR["SegmentManager::loadSegmentsInRange()"]
        LIR --> SEG["Segment::Segment()"]
        SEG --> MERGE["SegmentManager::mergeSegments()"]
    end
```
Sources: [openpilot/tools/replay/route.cc:16-172](), [openpilot/tools/replay/seg_mgr.cc:18-84](), [openpilot/tools/replay/tests/test_route.cc:5-33]()

### Segment Caching and Background Loading (`SegmentManager`)
`SegmentManager` (`tools/replay/seg_mgr.cc`) maintains a sliding window cache of segments around the current playback position (`cur_seg_num_`). 

* **Cache Limit**: Governed by `MIN_SEGMENTS_CACHE` (default 5 segments).
* **Retry Backoff**: Failed segment loads are retried up to `MAX_SEGMENT_LOAD_ATTEMPTS` with exponential/linear backoff timepoints stored in `load_attempts_`.
* **Merging**: `SegmentManager::mergeSegments` combines events from adjacent loaded segments into a unified, chronologically sorted `EventData` structure using `std::inplace_merge`.

Sources: [openpilot/tools/replay/seg_mgr.cc:51-123](), [openpilot/tools/replay/seg_mgr.h:12-68]()

---

## 3. Log Reading and Frame Decoding

### LogReader (`logreader.cc`)
`LogReader` parses binary Cap'n Proto log files (`rlog`, `qlog`), supporting uncompressed files as well as `bz2` and `zst` compression formats. It deserializes bytes into `cereal::Event::Reader` objects and handles schema migration or event filtering.

### FrameReader and DecoderManager (`framereader.cc`)
Video streams (`fcamera.hevc`, `ecamera.hevc`, `dcamera.hevc`, `qcamera.ts`) are processed by `FrameReader`. 
* Depending on platform configuration, decoding is handled via hardware acceleration (VideoToolbox on macOS, CUDA/V4L on Linux) or software FFmpeg fallbacks.
* `DecoderManager` caches decoder instances to prevent repeated context initialization overhead across segments.

Title: "Log and Frame Replay Pipeline"
```mermaid
graph LR
    subgraph "Storage & Files"
        RF["rlog.zst / qlog"]
        VF["fcamera.hevc"]
    end

    subgraph "Replay Pipeline Code Entities"
        LR["LogReader::LogReader()"]
        FR["FrameReader::getFrameAt()"]
        DM["DecoderManager"]
        VPC["VisionIPC / PubMaster"]
    end

    RF --> LR
    VF --> FR
    FR --> DM
    LR --> VPC
    DM --> VPC
```
Sources: [openpilot/tools/replay/SConscript:9-12](), [openpilot/tools/replay/py_downloader.cc:36-110]()

---

## 4. Downloaders, Authentication, and Remote Data

### PyDownloader Bridge (`py_downloader.cc`)
Because complex networking and OAuth flows are implemented in Python, the C++ replay engine invokes Python helper scripts via `posix_spawnp` pipes. `py_downloader.cc` executes `openpilot.tools.lib.file_downloader` and captures stdout/stderr.

* **Progress Reporting**: Stderr lines matching `PROGRESS:cur:total` are parsed and forwarded to `DownloadProgressHandler`.
* **Environment Sanitization**: `OPENPILOT_PREFIX` is stripped from child environments to prevent isolation conflicts during segment downloads.

```cpp
// Example execution flow in py_downloader.cc
std::string runPython(const char *module, const std::vector<std::string> &args, std::atomic<bool> *abort);
```

Sources: [openpilot/tools/replay/py_downloader.cc:36-135](), [openpilot/tools/replay/py_downloader.h:1-30]()

### File Downloader CLI (`file_downloader.py`)
`openpilot/tools/lib/file_downloader.py` acts as the backend utility called by C++. It supports subcommands:
* `route-files <route>`: Queries comma API (`v1/route/<route>/files`) for segment URLs.
* `download <url>`: Streams route files, detects bz2/zst compression headers, materializes files into `Paths.download_cache_root()`, and computes SHA-256 cache paths.
* `decompress <path>`: Decompresses local log files on demand.

Sources: [openpilot/tools/lib/file_downloader.py:1-216]()

### Authentication (`auth.py` & `auth_config.py`)
`openpilot/tools/lib/auth.py` handles user authentication via Google, Apple, GitHub, or direct JWT injection.
* Spawns a local `ClientRedirectServer` on a random port.
* Opens the user's default browser to the comma OAuth redirect URL.
* Captures the authorization code callback, exchanges it for an access token via `CommaApi`, and persists it using `auth_config.py` in `~/.comma/auth.json` (or device config paths).

Sources: [openpilot/tools/lib/auth.py:31-144](), [openpilot/tools/lib/auth_config.py:1-30]()

---

## 5. Python Tools and `tools/lib` Utilities

The `tools/lib` package provides core Python utilities used across replay scripts, Cabana, and visualization tools:

| Module | Primary Class / Function | Responsibility |
| `route.py` | `Route` | Python representation of route segments and file mappings |
| `file_downloader.py` | `URLFile`, caching | Stream-based file fetching with progress hooks |
| `auth.py` | `login()`, `CommaApi` | OAuth browser flow and API token exchange |
| `camerastream` | `CompressedVipcServer` | Streams compressed camera feeds over network sockets |

### Camera Stream (`tools/camerastream`)
The `tools/camerastream` package (`compressed_vipc.py`, `ffmpeg_decoder.py`) enables streaming vision frames from a running openpilot device or replay instance to remote clients, converting VisionIPC frames into compressed video streams.

Sources: [openpilot/tools/replay/py_downloader.cc:19-23](), [openpilot/tools/lib/auth.py:35-37]()

---

# Page: JotPluggler and PlotJuggler Visualization

# JotPluggler and PlotJuggler Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch_chffrplus.sh](launch_chffrplus.sh)
- [openpilot/selfdrive/test/chestnut.sh](openpilot/selfdrive/test/chestnut.sh)
- [openpilot/selfdrive/test/setup_device_ci.sh](openpilot/selfdrive/test/setup_device_ci.sh)
- [openpilot/system/camerad/webcam/README.md](openpilot/system/camerad/webcam/README.md)
- [openpilot/tools/jotpluggler/app.cc](openpilot/tools/jotpluggler/app.cc)
- [openpilot/tools/jotpluggler/app.h](openpilot/tools/jotpluggler/app.h)
- [openpilot/tools/jotpluggler/common.cc](openpilot/tools/jotpluggler/common.cc)
- [openpilot/tools/jotpluggler/common.h](openpilot/tools/jotpluggler/common.h)
- [openpilot/tools/jotpluggler/layout.cc](openpilot/tools/jotpluggler/layout.cc)
- [openpilot/tools/jotpluggler/layout_io.cc](openpilot/tools/jotpluggler/layout_io.cc)
- [openpilot/tools/jotpluggler/session.cc](openpilot/tools/jotpluggler/session.cc)
- [openpilot/tools/jotpluggler/sketch_layout.cc](openpilot/tools/jotpluggler/sketch_layout.cc)
- [openpilot/tools/jotpluggler/thumbnail.cc](openpilot/tools/jotpluggler/thumbnail.cc)
- [openpilot/tools/jotpluggler/thumbnail.h](openpilot/tools/jotpluggler/thumbnail.h)
- [openpilot/tools/plotjuggler/README.md](openpilot/tools/plotjuggler/README.md)
- [tools/CTF.md](tools/CTF.md)
- [tools/README.md](tools/README.md)
- [tools/scripts/get_fingerprint.py](tools/scripts/get_fingerprint.py)

</details>



## Purpose and Scope
This document covers openpilot's time-series visualization and log analysis tooling, focusing on **JotPluggler**—the modern C++ ImGui-based desktop telemetry plotter—and the legacy **PlotJuggler** integration (`tools/plotjuggler/`). JotPluggler serves as the native, high-performance visualization environment for openpilot logs, supporting interactive plots, multi-pane docking layouts, live streaming, DBC-based CAN signal decoding, custom Python series evaluation, geographic mapping, and camera/thumbnail frame syncing.

Sources: `openpilot/tools/plotjuggler/README.md` [openpilot/tools/plotjuggler/README.md:1-77](), `tools/README.md` [tools/README.md:54-64]()

## 1. JotPluggler Architecture and Core Runtime
JotPluggler is built as a standalone C++ application using Dear ImGui, ImPlot, and GLFW. It processes Cap'n Proto log files (`rlog`, `qlog`) and live cereal/msgq streams, mapping data series to multi-pane workspace layouts.

### Application Entry Point and Options (`tools/jotpluggler/app.cc`)
The application is configured via the `Options` structure (`[tools/jotpluggler/app.h:26-38]`), which specifies layout files, route names, data directories, stream addresses, and window dimensions. The core rendering loop runs via `run(const Options &options)` (`[tools/jotpluggler/app.h:40]`), initializing OpenGL (`[tools/jotpluggler/app.cc:11]`), GLFW (`[tools/jotpluggler/app.cc:15]`), and ImPlot (`[tools/jotpluggler/app.cc:13]`).

```mermaid
graph TD
    A["Options Struct [tools/jotpluggler/app.h:26-38]"] -->|Passes config| B["run() [tools/jotpluggler/app.h:40]"]
    B -->|Initializes| C["GLFW & OpenGL Impl [tools/jotpluggler/app.cc:8-15]"]
    B -->|Initializes| D["ImPlot Context [tools/jotpluggler/app.cc:13]"]
    C --> E["GuiApplication Main Loop [tools/jotpluggler/app.cc]"]
    D --> E
    E -->|Renders| F["Workspace Panes & Layouts [tools/jotpluggler/layout.cc]"]
```
Sources: `tools/jotpluggler/app.h` [tools/jotpluggler/app.h:26-40](), `tools/jotpluggler/app.cc` [tools/jotpluggler/app.cc:1-33]()

### Session State and Workspace Layouts
`AppSession` and `UiState` maintain the runtime workspace. Workspaces are divided into tabs (`WorkspaceTab`) (`[tools/jotpluggler/app.h:116-120]`) and hierarchical trees of `WorkspaceNode` splitters (`[tools/jotpluggler/app.h:108-114]`). Panes (`Pane`) can be regular time-series plots or specialized items (`PaneKind`: `Plot`, `Map`, `Thumbnail`, `Camera`) (`[tools/jotpluggler/app.h:81-86]`). Layouts can be serialized and loaded as JSON files from the layouts directory (`[tools/jotpluggler/app.cc:52-95]`).

```mermaid
graph TD
    subgraph "Workspace State"
        S1["AppSession"] --> T["WorkspaceTab [tools/jotpluggler/app.h:116]"]
        T --> N["WorkspaceNode [tools/jotpluggler/app.h:108]"]
        N --> P["Pane [tools/jotpluggler/app.h:95]"]
    end
    subgraph "Pane Kinds"
        P --> K1["Plot ImPlot [tools/jotpluggler/app.h:82]"]
        P --> K2["Map [tools/jotpluggler/app.h:83]"]
        P --> K3["Thumbnail [tools/jotpluggler/app.h:84]"]
        P --> K4["Camera [tools/jotpluggler/app.h:85]"]
    end
```
Sources: `tools/jotpluggler/app.h` [tools/jotpluggler/app.h:81-120](), `tools/jotpluggler/app.cc` [tools/jotpluggler/app.cc:52-95]()

### Custom Series and Python Evaluation
Curves can incorporate a `CustomPythonSeries` specification (`[tools/jotpluggler/app.h:58-63]`), allowing runtime transformation of linked data sources using global definitions and custom python/expression snippets evaluated inside the plotter environment. Each `Curve` contains time-series coordinate buffers (`xs`, `ys`) alongside formatting and styling configurations (`[tools/jotpluggler/app.h:65-79]`).

Sources: `tools/jotpluggler/app.h` [tools/jotpluggler/app.h:58-79]()

---

## 2. DBC Event Extractors and CAN Decoding
JotPluggler integrates with openpilot's DBC (Database CAN) subsystem to parse and decode raw CAN frames (`CanMessageData`, `CanFrameSample`) into time-series signals.

- **`SeriesAccumulator`**: Accumulates fixed series, dynamic series, list scalar slots, and CAN message mappings during log ingestion (`[tools/jotpluggler/sketch_layout.cc:63-73]`).
- **`generated_event_extractors.h`**: Auto-generated or custom event extractors convert Cap'n Proto events into flattened time-series paths (`[tools/jotpluggler/sketch_layout.cc:94]`).
- **`decode_can_messages`**: Uses the active DBC definition (or overrides specified via `session->dbc_override`) to translate raw bus frames into signal values (`[tools/jotpluggler/app.cc:176-184]`).

```mermaid
graph TD
    A["Raw Log / Stream Events"] -->|Parsed by| B["SchemaIndex / SeriesAccumulator [tools/jotpluggler/sketch_layout.cc:54-73]"]
    B -->|Extracted via| C["generated_event_extractors.h [tools/jotpluggler/sketch_layout.cc:94]"]
    D["Raw CAN Frames [tools/jotpluggler/app.h:219]"] -->|Decoded with DBC| E["decode_can_messages() [tools/jotpluggler/app.cc:183]"]
    C --> F["RouteSeries Time-Series Paths [tools/jotpluggler/app.h:122]"]
    E --> F
    F --> G["ImPlot Curves [tools/jotpluggler/app.h:65]"]
```
Sources: `tools/jotpluggler/sketch_layout.cc` [tools/jotpluggler/sketch_layout.cc:54-94](), `tools/jotpluggler/app.cc` [tools/jotpluggler/app.cc:176-184](), `tools/jotpluggler/app.h` [tools/jotpluggler/app.h:65-79,122-126,219-222]()

---

## 3. Specialized Views: Map, Thumbnail, and Camera Feeds
JotPluggler provides specialized visualizers beyond standard time-series charts:
- **Map View (`PaneKind::Map`)**: Plots GPS traces (`GpsTrace`, `GpsPoint`) (`[tools/jotpluggler/app.h:238-252]`) linked to the global timeline cursor, allowing spatial inspection of drives.
- **Thumbnail View (`PaneKind::Thumbnail`)**: Renders compressed JPEG frames (`ThumbnailFrame`) synchronized with the scrubber position (`[tools/jotpluggler/app.h:145-149]`).
- **Camera Views (`PaneKind::Camera`)**: Supports road, cabin, wide road, and q-road camera feeds (`CameraViewKind`, `kCameraViewSpecs`) (`[tools/jotpluggler/common.cc]`, `[tools/jotpluggler/common.h:8-29]`) indexed by timestamp and segment file (`CameraFeedIndex`, `CameraFrameIndexEntry`) (`[tools/jotpluggler/app.h:133-143]`).

```mermaid
graph TD
    A["Global Timeline Cursor"] -->|Syncs Timestamp| B["Map View [tools/jotpluggler/app.h:238]"]
    A -->|Syncs Timestamp| C["Thumbnail View [tools/jotpluggler/app.h:145]"]
    A -->|Syncs Timestamp| D["Camera Feed Index [tools/jotpluggler/app.h:133]"]
    D -->|Renders Frame| E["Road / Cabin / Wide Camera [tools/jotpluggler/common.h:24]"]
```
Sources: `tools/jotpluggler/app.h` [tools/jotpluggler/app.h:133-149,238-252](), `tools/jotpluggler/common.h` [tools/jotpluggler/common.h:8-29]()

---

## 4. Legacy PlotJuggler Integration
Prior to JotPluggler, openpilot relied on **PlotJuggler** via custom plugins (`tools/plotjuggler/`) (`[tools/plotjuggler/README.md:1-3]`).

### The `juggle.py` Helper
The `juggle.py` script acts as the entry point for running PlotJuggler on openpilot routes (`[tools/plotjuggler/README.md:14-34]`). It supports:
- Route and segment name parsing (including Cabana share URLs) (`[tools/plotjuggler/README.md:21-22]`).
- Demo route selection (`--demo`) (`[tools/plotjuggler/README.md:26]`).
- CAN data parsing (`--can`) (`[tools/plotjuggler/README.md:27]`).
- Live streaming mode (`--stream`) (`[tools/plotjuggler/README.md:28]`).
- Pre-defined layout files (`--layout layouts/tuning.xml`) (`[tools/plotjuggler/README.md:29,64]`).

### Streaming Mode
Live streaming from a comma device to a local machine involves:
1. Running the messaging bridge on the device: `cd /data/openpilot && ./openpilot/cereal/messaging/bridge` (`[tools/plotjuggler/README.md:54]`).
2. Starting PlotJuggler with `ZMQ=1 ./juggle.py --stream` and activating the `Cereal Subscriber` plugin (`[tools/plotjuggler/README.md:56]`).

Sources: `tools/plotjuggler/README.md` [tools/plotjuggler/README.md:1-78]()

---

# Page: Vehicle Fingerprinting and ECU Tools

# Vehicle Fingerprinting and ECU Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/__init__.py](openpilot/cereal/messaging/__init__.py)
- [openpilot/selfdrive/test/mem_usage.py](openpilot/selfdrive/test/mem_usage.py)
- [openpilot/system/camerad/webcam/README.md](openpilot/system/camerad/webcam/README.md)
- [openpilot/tools/plotjuggler/README.md](openpilot/tools/plotjuggler/README.md)
- [tools/CTF.md](tools/CTF.md)
- [tools/README.md](tools/README.md)
- [tools/car_porting/README.md](tools/car_porting/README.md)
- [tools/car_porting/auto_fingerprint.py](tools/car_porting/auto_fingerprint.py)
- [tools/car_porting/examples/find_segments_with_message.ipynb](tools/car_porting/examples/find_segments_with_message.ipynb)
- [tools/car_porting/examples/ford_vin_fingerprint.ipynb](tools/car_porting/examples/ford_vin_fingerprint.ipynb)
- [tools/car_porting/examples/hkg_canfd_gear_message.ipynb](tools/car_porting/examples/hkg_canfd_gear_message.ipynb)
- [tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb](tools/car_porting/examples/subaru_fuzzy_fingerprint.ipynb)
- [tools/car_porting/test_car_model.py](tools/car_porting/test_car_model.py)
- [tools/scripts/get_fingerprint.py](tools/scripts/get_fingerprint.py)

</details>



Vehicle fingerprinting is the process by which openpilot identifies the specific make, model, and software configuration of a connected car. This identification is critical for selecting the correct CAN message sets (`opendbc`), safety parameters, and control logic. The system relies on a combination of CAN bus traffic observation, ECU firmware version querying via ISO-TP, and VIN retrieval.

## Firmware Version Fingerprinting

Modern openpilot primarily uses **Firmware Fingerprinting** to identify vehicles. This method queries specific ECUs for their firmware part numbers and versions to uniquely identify the vehicle platform, providing a more robust identification than simple CAN message ID observation.

### Data Flow and Implementation
The fingerprinting logic is orchestrated during the initialization of the vehicle interface. The system matches observed firmware versions against a comprehensive database of known vehicle configurations.

1.  **FW Version Matching**: The `match_fw_to_car` function is the primary entry point for identification, matching observed firmware versions against the database [tools/car_porting/auto_fingerprint.py:8-8]().
2.  **Brand Databases**: Each car brand maintains a mapping of specific platforms to a set of expected `(Address, SubAddress, FW_Version)` tuples.
3.  **Auto-Fingerprinting**: Tools like `auto_fingerprint.py` extract firmware versions from a recorded route and format them for inclusion in the codebase [tools/car_porting/auto_fingerprint.py:17-45]().
4.  **Fuzzy Matching**: If an exact match is not found in the database, the system attempts a fuzzy match to identify the closest supported vehicle platform.

**Figure 1: Firmware Identification Logic (Natural Language to Code Space)**
```mermaid
graph TD
    subgraph "VehicleBus"
        [ECU_Engine]
        [ECU_Camera]
        [ECU_EPS]
    end

    subgraph "opendbc_car_fw_versions"
        MATCH["match_fw_to_car()"]
        FW_DB["VERSIONS database"]
    end

    subgraph "openpilot_tools_car_porting"
        AF["auto_fingerprint.py"]
        LR["LogReader()"]
    end

    [ECU_Engine] -- "ISO-TP Response" --> AF
    [ECU_Camera] -- "ISO-TP Response" --> AF
    [ECU_EPS] -- "ISO-TP Response" --> AF

    AF --> LR
    LR --> MATCH
    FW_DB --> MATCH
    MATCH -- "matches" --> OUTPUT["Car Platform"]
```
**Sources:** [tools/car_porting/auto_fingerprint.py:8-45]()

## ECU Communication and ISO-TP

Communication with ECUs for fingerprinting and diagnostics is handled via the ISO 15765-2 (ISO-TP) protocol. This allows for the transfer of data packets up to 4095 bytes over CAN, which is necessary for reading long firmware strings and VINs.

### Key Components
*   **ISO-TP Queries**: The system performs parallel queries to multiple ECUs to minimize startup latency.
*   **VIN Reading**: VINs are retrieved via standard UDS requests, acting as a secondary signal for platform identification and verification [tools/car_porting/examples/ford_vin_fingerprint.ipynb:50-65]().
*   **OBD Multiplexing**: To communicate with ECUs behind a gateway, openpilot toggles the Panda's OBD multiplexing hardware, switching between standard OBD pins and internal vehicle CAN buses.

**Sources:** [tools/car_porting/examples/ford_vin_fingerprint.ipynb:50-65]()

## Development and Diagnostic Tools

openpilot includes specialized scripts for interacting with vehicle ECUs, extracting fingerprints, and validating hardware configurations under `tools/car_porting/` and `tools/scripts/`.

### Diagnostic and Debug Tools
*   **`auto_fingerprint.py`**: Automatically extracts ECU firmware versions from a route and formats them for `fingerprints.py` [tools/car_porting/auto_fingerprint.py:12-45]().
*   **`test_car_model.py`**: Runs unit test suites against routes to catch missing signals, panda safety mismatches, and car interface bugs [tools/car_porting/test_car_model.py:10-17]().
*   **`get_fingerprint.py`**: A simple utility script to connect to a Panda and print raw CAN messages and message counts from a stock vehicle [tools/scripts/get_fingerprint.py:3-31]().

**Figure 2: Auto-Fingerprinting Pipeline (Natural Language to Code Space)**
```mermaid
graph LR
    subgraph "Input_Layer"
        ROUTE["Route Name / Qlog"]
    end

    subgraph "Processing_Scripts"
        LR["LogReader()"]
        AF["auto_fingerprint.py"]
        FB["format_brand_fw_versions()"]
    end

    subgraph "Output_Layer"
        FP_PY["fingerprints.py"]
    end

    ROUTE --> LR
    LR --> AF
    AF -- "Extract CP.carFw" --> FB
    FB --> FP_PY
```
**Sources:** [tools/car_porting/auto_fingerprint.py:17-45]()

| Tool | Purpose | Source |
| :--- | :--- | :--- |
| `auto_fingerprint.py` | Extract firmware versions from route to fingerprints | [tools/car_porting/auto_fingerprint.py]() |
| `test_car_model.py` | Run test suites on route data for car ports | [tools/car_porting/test_car_model.py]() |
| `get_fingerprint.py` | Print raw CAN messages for live fingerprinting | [tools/scripts/get_fingerprint.py]() |

**Sources:** [tools/car_porting/auto_fingerprint.py:1-45](), [tools/car_porting/test_car_model.py:1-35](), [tools/scripts/get_fingerprint.py:1-31]()

---

# Page: Device Access and Misc Scripts

# Device Access and Misc Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/assets/prep-svg.sh](openpilot/selfdrive/assets/prep-svg.sh)
- [openpilot/selfdrive/controls/lib/longcontrol.py](openpilot/selfdrive/controls/lib/longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_longcontrol.py](openpilot/selfdrive/controls/tests/test_longcontrol.py)
- [openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py](openpilot/selfdrive/controls/tests/test_torqued_lat_accel_offset.py)
- [openpilot/selfdrive/locationd/test/test_torqued.py](openpilot/selfdrive/locationd/test/test_torqued.py)
- [openpilot/selfdrive/test/scons_build_test.sh](openpilot/selfdrive/test/scons_build_test.sh)
- [openpilot/selfdrive/ui/tests/test_raylib_ui.py](openpilot/selfdrive/ui/tests/test_raylib_ui.py)
- [openpilot/selfdrive/ui/tests/test_translations.py](openpilot/selfdrive/ui/tests/test_translations.py)
- [openpilot/selfdrive/ui/translations/auto_translate.sh](openpilot/selfdrive/ui/translations/auto_translate.sh)
- [openpilot/system/camerad/test/stress_restart.sh](openpilot/system/camerad/test/stress_restart.sh)
- [openpilot/tools/jotpluggler/test_jotpluggler.py](openpilot/tools/jotpluggler/test_jotpluggler.py)
- [openpilot/tools/joystick/joystickd.py](openpilot/tools/joystick/joystickd.py)
- [openpilot/tools/longitudinal_maneuvers/maneuversd.py](openpilot/tools/longitudinal_maneuvers/maneuversd.py)
- [openpilot/tools/sim/launch_openpilot.sh](openpilot/tools/sim/launch_openpilot.sh)
- [scripts/apply-pr.sh](scripts/apply-pr.sh)
- [scripts/checkout-pr.sh](scripts/checkout-pr.sh)
- [scripts/jenkins_loop_test.sh](scripts/jenkins_loop_test.sh)
- [scripts/launch_corolla.sh](scripts/launch_corolla.sh)
- [scripts/retry.sh](scripts/retry.sh)
- [scripts/waste.py](scripts/waste.py)
- [tools/scripts/setup_ssh_keys.py](tools/scripts/setup_ssh_keys.py)
- [tools/scripts/ssh.py](tools/scripts/ssh.py)

</details>



## Purpose and Scope
This section documents the auxiliary tooling used for remote device access (SSH/ADB), interactive testing via joysticks, developer workflow scripts (PR management, CI testing loops), and profiling/load generation utilities. These tools live primarily in `tools/scripts/`, `tools/joystick/`, and the root `scripts/` directory.

---

## 1. SSH and ADB Remote Access Utilities

Interacting with comma devices in the field or on a desk requires bridging local development environments to the device's internal SSH or ADB daemons. openpilot provides helper scripts to simplify authentication, key provisioning, and proxy routing through Comma Prime infrastructure.

### Remote SSH Proxy (`ssh.py`)
The `ssh.py` script connects to devices remotely over the Comma Prime SSH proxy (`ssh.comma.ai`) using either a 16-character dongle ID or an alias registered to the user's Comma account [tools/scripts/ssh.py:12-38]().

- **Authentication**: Uses `CommaApi` and token retrieval from auth config to fetch the user's devices [tools/scripts/ssh.py:8-22]().
- **Proxy Command**: Constructs an SSH command executing a `ProxyCommand` jump through the jump server, specifying a private key (defaulting to `openpilot/common/hardware/comma/id_rsa`) [tools/scripts/ssh.py:17-47]().

```mermaid
graph TD
    A["User Input (Alias or Dongle ID)"] --> B["CommaApi.get('v1/me/devices')"]
    B --> C{{"Resolved Dongle ID?"}}
    C -->|Valid 16-char ID| D["Build SSH Command"]
    C -->|Alias Match| D
    D --> E["ProxyCommand: ssh -W %h:%p -p %p %h@ssh.comma.ai"]
    E --> F["Target Device: comma@comma-{dongle_id}"]

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [tools/scripts/ssh.py:1-58]*

### SSH Key Provisioning (`setup_ssh_keys.py`)
To enable passwordless or key-based SSH access on a physical device, `setup_ssh_keys.py` fetches public keys associated with a specified GitHub username and writes them into device parameters [tools/scripts/setup_ssh_keys.py:1-23]().
- Requests `https://github.com/<username>.keys` [tools/scripts/setup_ssh_keys.py:14]()
- Sets `SshEnabled = True`, writes `GithubSshKeys`, and saves `GithubUsername` via `Params` [tools/scripts/setup_ssh_keys.py:17-20]()

### Sources
- [tools/scripts/ssh.py:1-57]()
- [tools/scripts/setup_ssh_keys.py:1-23]()

---

## 2. Joystick Control (`joystickd.py`)

The joystick daemon (`joystickd.py`) enables manual testing and control of openpilot-equipped vehicles or simulated environments using an external joystick controller [openpilot/tools/joystick/joystickd.py:1-84]().

### Core Execution Loop
1. **Initialization**: Blocks until `CarParams` is loaded from `Params`, initializes a `VehicleModel`, and sets up `SubMaster` and `PubMaster` message channels (`cereal`) [openpilot/tools/joystick/joystickd.py:19-25]().
2. **Axis Mapping**: Reads axes data from the `testJoystick` message. If no joystick input is received within 0.2 seconds, it resets axes to zero for safety [openpilot/tools/joystick/joystickd.py:44-49]().
3. **Actuator Generation**:
   - **Longitudinal**: Scales axis input to target acceleration and determines longitudinal control state (`stopping` vs `pid`) [openpilot/tools/joystick/joystickd.py:51-54]().
   - **Lateral**: Computes maximum curvature based on ego speed and maps torque/steering angle degrees [openpilot/tools/joystick/joystickd.py:56-61]().
4. **Publishing**: Broadcasts `carControl` and `controlsState` messages to drive downstream simulation or vehicle interfaces [openpilot/tools/joystick/joystickd.py:63-74]().

```mermaid
graph TD
    subgraph "Joystick Input"
        A["testJoystick (cereal)"]
    end

    subgraph "joystickd.py"
        B["joystickd_thread()"] --> C{{"Recv Timeout > 0.2s?"}}
        C -->|Yes| D["Reset Axes (0.0, 0.0)"]
        C -->|No| E["Read joystick_axes"]
        E --> F["Map Axes to Actuators (accel, steeringAngleDeg, torque)"]
    end

    subgraph "Outputs"
        F --> G["carControl (PubMaster)"]
        F --> H["controlsState (PubMaster)"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Sources: [openpilot/tools/joystick/joystickd.py:1-85]*

### Sources
- [openpilot/tools/joystick/joystickd.py:1-84]()

---

## 3. Developer Utilities and Scripts

The `scripts/` directory contains various shell and python helpers for managing git pull requests, local test runners, and continuous integration loops.

### Pull Request Management (`checkout-pr.sh`, `apply-pr.sh`)
- **`checkout-pr.sh`**: Fetches a specific GitHub pull request by number and checks it out into a local tracking branch (`tmp-pr<NUM>`) [scripts/checkout-pr.sh:1-16]().
- **`apply-pr.sh`**: Downloads a pull request's patch file (`.patch`) and applies it to the current working tree with 3-way merge conflict resolution (`git apply -3`) [scripts/apply-pr.sh:1-11]().

### Jenkins Loop Testing (`jenkins_loop_test.sh`)
Automates running iterative test builds against a specific branch on the internal Jenkins instance [scripts/jenkins_loop_test.sh:1-129]().
- Acquires CSRF crumbs via `curl` and cookies [scripts/jenkins_loop_test.sh:13-14]().
- Dynamically creates looping test branches, pushes commits, and triggers multiple build runs while polling build status via the Jenkins JSON API (`jq`) [scripts/jenkins_loop_test.sh:18-86]().

### Sources
- [scripts/checkout-pr.sh:1-16]()
- [scripts/apply-pr.sh:1-11]()
- [scripts/jenkins_loop_test.sh:1-129]()

---

## 4. Profiling and Load Testing Helpers (`waste.py`)

The `waste.py` utility is a CPU load generator and scheduling verification helper [scripts/waste.py:1-33]().
- **Process Affinity**: Spawns worker processes via `multiprocessing.Process` and binds each worker to a specific CPU core using `os.sched_setaffinity` [scripts/waste.py:8-9]() [scripts/waste.py:28-30]().
- **Matrix Multiplication**: Continuously executes matrix dot products (`np.matmul`) to saturate CPU execution units and test thermal/power throttling or core scheduling behavior [scripts/waste.py:11-24]().
- **Process Title**: Updates the process title via `setproctitle` to display iteration counts per core for monitoring [scripts/waste.py:6]() [scripts/waste.py:19]().

```mermaid
graph TD
    A["main()"] --> B["Loop over os.cpu_count()"]
    B --> C["Spawn Process(target=waste, args=(core,))"]
    C --> D["waste(core)"]
    D --> E["os.sched_setaffinity(0, [core])"]
    E --> F["Continuous np.matmul(m1, m2)"]
    F --> G["Update setproctitle with iteration metrics"]

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: [scripts/waste.py:1-34]*

### Sources
- [scripts/waste.py:1-33]()

---

# Page: Cloud and Connectivity

# Cloud and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/system/athena/athenad.py](openpilot/system/athena/athenad.py)
- [openpilot/system/athena/registration.py](openpilot/system/athena/registration.py)
- [openpilot/system/athena/rpc.py](openpilot/system/athena/rpc.py)
- [openpilot/system/loggerd/uploader.py](openpilot/system/loggerd/uploader.py)
- [openpilot/system/webrtc/device/video.py](openpilot/system/webrtc/device/video.py)
- [openpilot/system/webrtc/helpers.py](openpilot/system/webrtc/helpers.py)
- [openpilot/system/webrtc/tests/test_stream_session.py](openpilot/system/webrtc/tests/test_stream_session.py)
- [openpilot/system/webrtc/webrtcd.py](openpilot/system/webrtc/webrtcd.py)

</details>



The openpilot cloud and connectivity layer enables remote device management, data telemetry, and live interaction between the vehicle and the comma cloud infrastructure. This system is designed to operate over various network conditions, prioritizing critical data and maintaining security through authenticated communication channels.

## System Architecture

The connectivity stack is composed of three primary daemons that handle different aspects of geothermal and device-to-cloud relationships:

*   **`athenad`**: A WebSocket daemon maintaining a persistent connection to comma's servers for remote management and JSON-RPC command execution [openpilot/system/athena/athenad.py:51-52]().
*   **`uploader.py`**: A background process responsible for delivering drive logs and camera segments to cloud storage [openpilot/system/loggerd/uploader.py:74-79]().
*   **`webrtcd.py`**: A high-performance streaming daemon used for low-latency video and audio transmission using WebRTC [openpilot/system/webrtc/webrtcd.py:1-20]().

### Code Entity Map: Connectivity Layer

The following diagram illustrates the relationship between the primary connectivity processes and the external cloud entities they interact with, specifically highlighting the JSON-RPC dispatcher used in `athenad.py`.

```mermaid
graph TD
  subgraph "Device_openpilot" ["Device (openpilot)"]
    ATH["athenad.py (athenad)"]
    RPC["rpc.py (Dispatcher)"]
    UP["uploader.py (Uploader)"]
    WRTC["webrtcd.py (webrtcd)"]
    PM["Params (openpilot/common/params.py)"]
  end

  subgraph "Cloud_Infrastructure" ["Cloud (comma.ai / Azure)"]
    ATH_SRV["Athena Server (wss://athena.comma.ai)"]
    API["Api (openpilot/common/api.py)"]
    BLOB["Azure Blob Storage"]
  end

  ATH -- "WebSocket (JSON-RPC)" --> ATH_SRV
  ATH -- "uses" --> RPC
  ATH -- "get_key_pair" --> API
  UP -- "do_upload" --> API
  UP -- "PUT Logs" --> BLOB
  ATH -- "AthenadUploadQueue" --> PM
  WRTC -- "teleoprtc" --> ATH_SRV
  
  style RPC stroke-width:2px
```
Sources: [openpilot/system/athena/athenad.py:48-52](), [openpilot/system/athena/rpc.py:20-28](), [openpilot/system/loggerd/uploader.py:140-149](), [openpilot/system/webrtc/webrtcd.py:22-26]()

---

## Athena Remote Management

`athenad` acts as the primary gateway for remote interaction, maintaining a persistent WebSocket connection to `ATHENA_HOST` [openpilot/system/athena/athenad.py:51-52](). 

Key responsibilities include:
*   **JSON-RPC Dispatcher**: Handles remote requests using a minimal implementation of JSON-RPC 2.0 [openpilot/system/athena/rpc.py:5-7](). Supported methods include `echo` [openpilot/system/athena/athenad.py:137]().
*   **Persistent Parameters**: Uses the `Params` class to manage persistent state like `AthenadUploadQueue` [openpilot/system/athena/athenad.py:39](), [openpilot/system/athena/athenad.py:167-170]().
*   **Upload Management**: Maintains a `PriorityQueue` of `UploadItem` objects to manage data delivery, with support for priority levels where lower numbers indicate higher priority [openpilot/system/athena/athenad.py:109-129](), [openpilot/system/athena/athenad.py:140]().
*   **Device Registration**: The `registration.py` module handles the initial pairing of a device to a `DongleId` using `pilotauth` and RSA key pairs [openpilot/system/athena/registration.py:20-84]().

For details, see [Athena Remote Management](#7.1).

Sources: [openpilot/system/athena/athenad.py:39-170](), [openpilot/system/athena/rpc.py:5-28](), [openpilot/system/athena/registration.py:20-84]()

---

## Log Upload and Data Pipeline

The logging system ensures that driving data is safely offloaded from the device to prevent storage exhaustion while providing developers with data for model training and debugging.

*   **Uploader**: Monitors the log directory and uploads completed segments. It uses extended file attributes (specifically `user.upload`) to track upload status across reboots [openpilot/system/loggerd/uploader.py:23-24](), [openpilot/system/loggerd/uploader.py:74-115]().
*   **Priority Management**: Data is handled with specific Type of Service (ToS) settings, such as `UPLOAD_TOS` (0x20) for low-priority background traffic [openpilot/system/athena/athenad.py:72-86]().
*   **Cloud Notifications**: System events and upload exceptions are reported via `cloudlog` [openpilot/system/athena/athenad.py:45](), [openpilot/system/loggerd/uploader.py:20]().
*   **Registration Alerts**: If the device is not paired, the system triggers `Offroad_UnregisteredHardware` via the alert manager [openpilot/system/athena/registration.py:100-101]().

For details, see [Log Upload and Data Pipeline](#7.2).

Sources: [openpilot/system/athena/athenad.py:45-86](), [openpilot/system/athena/registration.py:100-101](), [openpilot/system/loggerd/uploader.py:20-115]()

---

## WebRTC and Body Teleop

The `webrtcd.py` daemon provides a low-latency pipeline for streaming video and bidirectional messaging, utilized for remote vehicle monitoring and the "Body" robot platform.

*   **LiveStream Tracks**: `LiveStreamVideoStreamTrack` manages the delivery of encoded video from `livestreamNarrowRoadEncodeData`, `livestreamWideRoadEncodeData`, and `livestreamCabinEncodeData` [openpilot/system/webrtc/device/video.py:33-38]().
*   **Bitrate Control**: `LivestreamBitrateController` dynamically adjusts video quality based on network packet loss [openpilot/system/webrtc/webrtcd.py:152-202]().
*   **Cereal Proxying**: `CerealOutgoingMessageProxy` and `CerealIncomingMessageProxy` bridge openpilot's internal `msgq` messages to the WebRTC data channels in JSON format [openpilot/system/webrtc/webrtcd.py:71-138]().
*   **Teleop Integration**: Integration with the `teleoprtc` library allows for secure SDP exchange and peer connection establishment [openpilot/system/webrtc/webrtcd.py:1-20]().

For details, see [WebRTC and Body Teleop](#7.3).

Sources: [openpilot/system/webrtc/webrtcd.py:71-202](), [openpilot/system/webrtc/device/video.py:33-38]()

---

## Shared Connectivity Utilities

Many connectivity features rely on the `Params` system for cross-process state management and the `Api` class for authenticated requests.

### Connectivity State Management

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Params` | Persistent storage for upload queues and DongleId | [openpilot/common/params.py]() |
| `Api` | Handles RSA key pair retrieval and API token management | [openpilot/common/api.py]() |
| `UploadItem` | Dataclass representing a file pending cloud delivery | [openpilot/system/athena/athenad.py:109-125]() |
| `Dispatcher` | JSON-RPC method registry for remote commands | [openpilot/system/athena/rpc.py:20-28]() |

```mermaid
sequenceDiagram
    participant D as athenad.py
    participant P as Params
    participant C as Athena Server

    C->>D: JSON-RPC Call e.g. "echo"
    D->>D: rpc.py handle(raw)
    D-->>C: JSON-RPC Result
    Note over D,P: State Persistence
    D->>P: put("AthenadUploadQueue", items)
    P-->>D: UploadQueueCache.initialize(upload_queue)
```
Sources: [openpilot/system/athena/athenad.py:39-182](), [openpilot/system/athena/rpc.py:90-116]()

---

# Page: Athena Remote Management

# Athena Remote Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/assets/sounds/make_beeps.py](openpilot/selfdrive/assets/sounds/make_beeps.py)
- [openpilot/selfdrive/locationd/helpers.py](openpilot/selfdrive/locationd/helpers.py)
- [openpilot/selfdrive/ui/mici/onroad/cameraview.py](openpilot/selfdrive/ui/mici/onroad/cameraview.py)
- [openpilot/system/athena/athenad.py](openpilot/system/athena/athenad.py)
- [openpilot/system/athena/registration.py](openpilot/system/athena/registration.py)
- [openpilot/system/athena/rpc.py](openpilot/system/athena/rpc.py)
- [openpilot/system/athena/tests/test_athenad.py](openpilot/system/athena/tests/test_athenad.py)
- [openpilot/system/loggerd/uploader.py](openpilot/system/loggerd/uploader.py)
- [openpilot/system/webrtc/device/video.py](openpilot/system/webrtc/device/video.py)
- [openpilot/system/webrtc/helpers.py](openpilot/system/webrtc/helpers.py)
- [openpilot/system/webrtc/tests/test_stream_session.py](openpilot/system/webrtc/tests/test_stream_session.py)
- [openpilot/system/webrtc/webrtcd.py](openpilot/system/webrtc/webrtcd.py)
- [openpilot/tools/lib/framereader.py](openpilot/tools/lib/framereader.py)
- [openpilot/tools/sim/bridge/metadrive/metadrive_process.py](openpilot/tools/sim/bridge/metadrive/metadrive_process.py)
- [scripts/lint/check_indentation.py](scripts/lint/check_indentation.py)

</details>



Athena is openpilot's remote management layer, implemented primarily via the `athenad` daemon. It maintains a persistent connection between the device and comma's backend servers, enabling remote control, data synchronization, and diagnostic capabilities.

## Architecture Overview

`athenad` is a WebSocket-based daemon that facilitates bidirectional communication using JSON-RPC 2.0. It handles a variety of tasks including remote command execution, log upload scheduling, and secure shell (SSH) tunneling.

### Key Components
*   **athenad**: The main daemon process that manages the WebSocket connection and dispatches incoming requests [openpilot/system/athena/athenad.py:1-49]().
*   **JSON-RPC Dispatcher**: A routing mechanism that maps incoming method calls from the server to local Python functions [openpilot/system/athena/rpc.py:20-28](), [openpilot/system/athena/athenad.py:48]().
*   **Upload Queue**: A priority-based queue for managing file uploads to comma's storage backend [openpilot/system/athena/athenad.py:140]().
*   **SSH Tunneling**: A mechanism to proxy local ports (like port 22 for SSH) over the Athena WebSocket connection [openpilot/system/athena/athenad.py:53]().

### Athena System Interaction
The following diagram illustrates the interaction between the device, the comma backend, and the local openpilot messaging system.

"Athena System Interaction"
```mermaid
graph TD
    subgraph "Device [athenad.py]"
        A["WebSocket Connection (ATHENA_HOST)"] <--> B["ws_recv / ws_send Threads"]
        B <--> C["recv_queue / send_queue"]
        C <--> D["jsonrpc_handler (worker threads)"]
        D <--> E["dispatcher (rpc.py)"]
        E <--> F["Method Handlers (e.g. echo, getMessage)"]
        G["upload_queue (PriorityQueue)"] --> H["upload_handler Thread"]
        H --> I["UPLOAD_SESS (Requests)"]
    end

    subgraph "Comma Cloud"
        J["Athena Backend (athena.comma.ai)"] <--> A
        K["Storage (Azure/Blob Storage)"] <--> I
    end

    subgraph "openpilot IPC"
        L["Messaging (SubMaster/PubMaster)"] <--> F
    end
```
Sources: [openpilot/system/athena/athenad.py:51](), [openpilot/system/athena/athenad.py:138-142](), [openpilot/system/athena/athenad.py:187-199](), [openpilot/system/athena/rpc.py:20-28]()

---

## WebSocket and JSON-RPC Dispatcher

The daemon connects to the host defined by `ATHENA_HOST`, defaulting to `wss://athena.comma.ai` [openpilot/system/athena/athenad.py:51](). Once established, it listens for JSON-RPC requests using a minimal implementation of the JSON-RPC 2.0 specification [openpilot/system/athena/rpc.py:5-17]().

### Threading Model
`athenad` uses multiple threads to ensure that long-running tasks do not block the heartbeat or command processing [openpilot/system/athena/athenad.py:184-202]():
*   **ws_manage**: Monitors the WebSocket connection health [openpilot/system/athena/athenad.py:188]().
*   **ws_recv**: Handles incoming WebSocket frames and places them in the `recv_queue` [openpilot/system/athena/athenad.py:189]().
*   **ws_send**: Processes the `send_queue` (a `PriorityQueue`) to transmit data back to the server [openpilot/system/athena/athenad.py:139](), [openpilot/system/athena/athenad.py:190]().
*   **jsonrpc_handler**: Workers (defined by `HANDLER_THREADS`, default 4) that pull from the `recv_queue` and execute methods via the `dispatcher` [openpilot/system/athena/athenad.py:52](), [openpilot/system/athena/athenad.py:197-199]().
*   **upload_handler**: Multiple threads (4 by default) dedicated to executing file uploads from the `upload_queue` [openpilot/system/athena/athenad.py:191-194]().
*   **log_handler**: Manages local logging and system messages [openpilot/system/athena/athenad.py:195]().

### Common Remote Methods
The `dispatcher` handles several JSON-RPC methods [openpilot/system/athena/rpc.py:20-28]():

| Method | Description |
| :--- | :--- |
| `echo` | Simple connectivity test returning the input string [openpilot/system/athena/athenad.py:137](). |
| `getMessage` | Retrieves the last message from a specified cereal service [openpilot/system/athena/tests/test_athenad.py:120-142](). |
| `listDataDirectory` | Lists files in the device's log directory [openpilot/system/athena/tests/test_athenad.py:144-183](). |
| `uploadFileToUrl` | Adds a file to the upload queue for cloud storage [openpilot/system/athena/athenad.py:102-104](). |

Sources: [openpilot/system/athena/athenad.py:184-202](), [openpilot/system/athena/rpc.py:90-116](), [openpilot/system/athena/tests/test_athenad.py:117-183]()

---

## Log Upload Management

Athena manages an asynchronous upload queue with priority levels. This allows the system to prioritize critical data (like crash logs) over routine driving data.

### Priority Management
The system uses a `PriorityQueue` where a lower numerical value indicates higher priority [openpilot/system/athena/athenad.py:126-134]().
*   **High Priority**: `SEND_PRIORITY_HIGH` (0) [openpilot/system/athena/athenad.py:67]().
*   **Default Priority**: `DEFAULT_UPLOAD_PRIORITY` (99) [openpilot/system/athena/athenad.py:64]().
*   **Upload Items**: Represented by the `UploadItem` class, which tracks path, URL, headers, and progress [openpilot/system/athena/athenad.py:109-120]().

### Persistence and Connectivity
*   **Persistence**: The queue is cached in `Params` under the key `AthenadUploadQueue` to survive reboots [openpilot/system/athena/athenad.py:165-181]().
*   **TOS Marking**: Upload traffic is marked with `UPLOAD_TOS` (0x20 - CS1) to indicate low-priority background traffic via `UploadTOSAdapter` [openpilot/system/athena/athenad.py:72](), [openpilot/system/athena/athenad.py:83-91]().
*   **Cellular Control**: `UploadItem` includes an `allow_cellular` flag to control data usage on metered connections [openpilot/system/athena/athenad.py:118]().

"Upload Queue Logic"
```mermaid
graph LR
    subgraph "Queue Management [athenad.py]"
        A["uploadFileToUrl Request"] --> B["UploadItem.from_dict"]
        B --> C["upload_queue (PriorityQueue)"]
        C --> D["UploadQueueCache.cache"]
    end

    subgraph "Execution [athenad.py]"
        C --> E["upload_handler Thread"]
        E --> F{"Network Check"}
        F -- "WiFi / Allowed Cellular" --> G["requests.put (UPLOAD_SESS)"]
        F -- "Restricted" --> H["Re-queue"]
        G -- "Success" --> I["setxattr (user.upload)"]
    end
```
Sources: [openpilot/system/athena/athenad.py:83-120](), [openpilot/system/athena/athenad.py:162-181](), [openpilot/system/athena/athenad.py:72](), [openpilot/system/athena/athenad.py:55]()

---

## SSH Tunneling and Connectivity Tools

Athena provides a mechanism to bypass NAT/Firewalls for remote debugging via SSH.

1.  **Request**: The comma backend sends a `startLocalProxy` request via JSON-RPC.
2.  **Dispatcher**: Athena opens a connection back to an Athena proxy server and bridges the traffic to local ports [openpilot/system/athena/athenad.py:53]().
3.  **Traffic Forwarding**: Athena forwards raw TCP traffic from the WebSocket connection to `LOCAL_PORT_WHITELIST`, which includes port 22 (SSH) [openpilot/system/athena/athenad.py:53]().
4.  **TOS Marking**: SSH proxy traffic is marked with `SSH_TOS` (0x90 - AF42) for minimum delay [openpilot/system/athena/athenad.py:73]().

### Developer Tools
Several scripts facilitate connecting to the device:
*   **ssh.py**: A helper for connecting to devices over the comma prime SSH proxy using `ssh.comma.ai` [tools/scripts/ssh.py:12-57]().
*   **adb_ssh.sh**: Forwards all openpilot service ports and SSH (port 22) over ADB for local development [tools/scripts/adb_ssh.sh:4-42]().
*   **op.sh**: A general-purpose tool for environment setup, which handles git submodules and dependency installation [tools/op.sh:182-232]().

Sources: [openpilot/system/athena/athenad.py:53](), [openpilot/system/athena/athenad.py:73](), [tools/scripts/ssh.py:1-57](), [tools/scripts/adb_ssh.sh:1-42]()

---

## Device Registration and Pairing

Athena relies on device identification for cloud communication.

*   **DongleId**: Every device is identified by a unique `DongleId` stored in `Params` [openpilot/system/athena/tests/test_athenad.py:67]().
*   **API Authentication**: `athenad` uses `Api` and `get_key_pair` for authenticated requests to comma servers [openpilot/system/athena/athenad.py:36]().
*   **Pairing**: The `tools/setup.sh` script prepares the environment, ensuring the device is ready to communicate with the cloud [tools/setup.sh:129-142]().

Sources: [openpilot/system/athena/athenad.py:36](), [openpilot/system/athena/tests/test_athenad.py:65-71](), [tools/setup.sh:129-142]()

---

# Page: Log Upload and Data Pipeline

# Log Upload and Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/cereal/messaging/tests/test_messaging.py](openpilot/cereal/messaging/tests/test_messaging.py)
- [openpilot/cereal/messaging/tests/test_pub_sub_master.py](openpilot/cereal/messaging/tests/test_pub_sub_master.py)
- [openpilot/selfdrive/locationd/lagd.py](openpilot/selfdrive/locationd/lagd.py)
- [openpilot/selfdrive/locationd/test/test_lagd.py](openpilot/selfdrive/locationd/test/test_lagd.py)
- [openpilot/selfdrive/ui/tests/test_soundd.py](openpilot/selfdrive/ui/tests/test_soundd.py)
- [openpilot/system/hardware/tests/test_power_monitoring.py](openpilot/system/hardware/tests/test_power_monitoring.py)
- [openpilot/system/loggerd/SConscript](openpilot/system/loggerd/SConscript)
- [openpilot/system/loggerd/clip_encoder.cc](openpilot/system/loggerd/clip_encoder.cc)
- [openpilot/system/loggerd/clip_encoder.h](openpilot/system/loggerd/clip_encoder.h)
- [openpilot/system/loggerd/deleter.py](openpilot/system/loggerd/deleter.py)
- [openpilot/system/loggerd/encoder/v4l_decoder.cc](openpilot/system/loggerd/encoder/v4l_decoder.cc)
- [openpilot/system/loggerd/encoder/v4l_decoder.h](openpilot/system/loggerd/encoder/v4l_decoder.h)
- [openpilot/system/loggerd/encoder/v4l_encoder.cc](openpilot/system/loggerd/encoder/v4l_encoder.cc)
- [openpilot/system/loggerd/encoder/v4l_encoder.h](openpilot/system/loggerd/encoder/v4l_encoder.h)
- [openpilot/system/loggerd/encoderd.cc](openpilot/system/loggerd/encoderd.cc)
- [openpilot/system/loggerd/loggerd.cc](openpilot/system/loggerd/loggerd.cc)
- [openpilot/system/loggerd/loggerd.h](openpilot/system/loggerd/loggerd.h)
- [openpilot/system/loggerd/tests/test_deleter.py](openpilot/system/loggerd/tests/test_deleter.py)
- [openpilot/system/loggerd/tests/test_uploader.py](openpilot/system/loggerd/tests/test_uploader.py)
- [openpilot/system/loggerd/video_writer.cc](openpilot/system/loggerd/video_writer.cc)

</details>



The openpilot data pipeline is responsible for capturing high-bandwidth sensor data, segmenting it for reliability, and delivering it to comma's cloud infrastructure. This system ensures that driving data is preserved for model training and debugging while managing limited on-device storage and varying network conditions.

## Loggerd Segment Rotation

`loggerd` is the primary C++ daemon responsible for writing cereal messages and encoded video to the device's storage. It organizes data into **segments**, which are typically 60-second chunks of a drive [system/loggerd/loggerd.cc:24-30]().

### Segment Management and Rotation
Rotation is synchronized across multiple encoders to ensure that logs (`rlog`), low-resolution video (`qcamera.ts`), and high-resolution video (`fcamera.hevc`, `ecamera.hevc`, `dcamera.hevc`) all align to the same time boundaries.

*   **Triggering Rotation**: Rotation occurs when all active encoders report they are ready for a new segment. The `LoggerdState` tracks this via `ready_to_rotate` [system/loggerd/loggerd.cc:16-22]().
*   **Fallback Logic**: If an encoder or camera malfunctions, `loggerd` will force a rotation after a timeout or if the segment length exceeds standard limits (e.g., `SEGMENT_LENGTH * 1.2`) [system/loggerd/loggerd.cc:37-50]().
*   **Remote Encoders**: `loggerd` handles messages from `encoderd` using `RemoteEncoder` structures, which manage segment offsets and queue packets until audio is initialized or the segment aligns [system/loggerd/loggerd.cc:56-66](), [system/loggerd/loggerd.cc:115-131]().
*   **Video Writing**: The `write_encode_data` function writes raw encoded buffers to disk using `VideoWriter` and simultaneously logs the `EncodeIndex` to the log stream [system/loggerd/loggerd.cc:68-113]().

### Loggerd Data Flow
The following diagram illustrates how `loggerd.cc` receives encoded data and manages segment transitions, bridging the high-level architecture to specific C++ functions and classes.

**Diagram: Loggerd Segment Orchestration**
```mermaid
sequenceDiagram
    participant E as "encoderd (encoderd.cc)"
    participant L as "LoggerdState (loggerd.cc)"
    participant W as "VideoWriter (video_writer.cc)"
    participant FS as "File System"

    E->>L: "handle_encoder_msg()" (via Messaging)
    alt New Segment Detected
        L->>L: "rotate_if_needed()"
        L->>L: "logger_rotate()"
    end
    L->>W: "write_encode_data()" -> "writer->write()"
    W->>FS: Append to .hevc / .ts file
    L->>FS: "s->logger.write(EncodeIndex)"
```
Sources: [system/loggerd/loggerd.cc:16-54](), [system/loggerd/loggerd.cc:68-113](), [system/loggerd/loggerd.cc:115-167]()

---

## Encoder Pipeline and V4LEncoder

The video encoding pipeline leverages hardware acceleration through Video4Linux2 (`v4l2`) on Qualcomm platforms, implemented via `V4LEncoder` [system/loggerd/encoder/v4l_encoder.cc:155-169]() and managed alongside `encoderd.cc`.

*   **V4L2 Interfacing**: `V4LEncoder` opens the Qualcomm video encoder device (e.g., `/dev/v4l/by-path/platform-aa00000.qcom_vidc-video-index1`) in non-blocking mode [system/loggerd/encoder/v4l_encoder.cc:161]().
*   **Queueing and Polling**: The `dequeue_handler` thread uses `poll()` to monitor capture and output file descriptors, dequeuing encoded bitstreams and queueing input vision buffers (`VisionBuf`) [system/loggerd/encoder/v4l_encoder.cc:73-153]().
*   **Encoder Settings**: Configurations such as bitrates, GOP sizes, and stream types are structured via `EncoderSettings` and `EncoderInfo` definitions [system/loggerd/loggerd.h:48-88](). For example, main road encoders target 5 to 10 Mbps depending on resolution [system/loggerd/loggerd.h:54-60](), while qcamera encoders use 256 kbps [system/loggerd/loggerd.h:62-64]().

Sources: [system/loggerd/encoder/v4l_encoder.cc:73-181](), [system/loggerd/loggerd.h:48-88]()

---

## Cloud Delivery with Uploader.py

The `uploader.py` daemon manages the background delivery of logged segments to the comma cloud via Azure Blob Storage.

### Selection and Priority
The `Uploader` class selects files based on a priority queue to ensure critical small files are delivered before large video files [system/loggerd/uploader.py:74-87]().
*   **Immediate Folders**: Files in `crash/` or `boot/` are prioritized for immediate upload [system/loggerd/uploader.py:85-87]().
*   **File Priority**: `qlog` and `qcamera` have higher priority (defined in `immediate_priority`) than full-resolution `.hevc` files [system/loggerd/uploader.py:86-87]().
*   **Metered Connections**: If the device is on a metered connection, the uploader restricts large file transfers and prioritizes recently viewed routes [system/loggerd/uploader.py:117-123]().

### Upload Process
1.  **Request URL**: The uploader calls the comma API `v1.4/dongle_id/upload_url/` to get a signed Azure Blob Storage URL [system/loggerd/uploader.py:141-149]().
2.  **Stream Data**: It reads the file, potentially compressing it with `zstd` on the fly using `get_upload_stream` [system/loggerd/uploader.py:155-158]().
3.  **Tagging**: Upon successful upload (HTTP 200/201), the file is tagged using the extended attribute (`xattr`) `user.upload` set to `b'1'` [system/loggerd/uploader.py:203-209]().

**Table: Upload Constraints**
| Attribute | Value | Source |
| :--- | :--- | :--- |
| `MAX_UPLOAD_SIZES (qlog)` | 25 MB | [system/loggerd/uploader.py:27]() |
| `MAX_UPLOAD_SIZES (qcam)` | 5 MB | [system/loggerd/uploader.py:29]() |
| `UPLOAD_ATTR_NAME` | `user.upload` | [system/loggerd/uploader.py:23]() |

Sources: [system/loggerd/uploader.py:74-138](), [system/loggerd/uploader.py:140-161](), [system/loggerd/uploader.py:163-211]()

---

## Storage Management: Deleter.py

`deleter.py` ensures the device does not run out of storage by deleting old segments.

*   **Deletion Criteria**: Files are eligible for deletion if they have the `user.upload` xattr set [system/loggerd/deleter.py:35-45]().
*   **Preservation**: Files tagged with `user.preserve` are skipped by the deleter to allow users to save specific drives [system/loggerd/deleter.py:48-52]().
*   **Safety**: The deleter avoids deleting active segments by checking for `.lock` files created by `loggerd` [system/loggerd/deleter.py:62-65]().
*   **Free Space Monitoring**: Deletion is triggered when available space on the data partition falls below a threshold (typically 10% or 5GB) [system/loggerd/deleter.py:120-135]().

Sources: [system/loggerd/deleter.py:35-65](), [system/loggerd/tests/test_deleter.py:26-30](), [system/loggerd/tests/test_deleter.py:76-81]()

---

## Athena Integration

While `uploader.py` handles bulk data, `athenad.py` provides a WebSocket-based JSON-RPC interface for real-time cloud interaction and user-requested uploads.

*   **Upload Queue**: `athenad` maintains an `upload_queue` (a `PriorityQueue`) for specific files requested via the comma app [system/athena/athenad.py:140]().
*   **UploadItem**: Tracks the state of a specific upload, including progress, retry count, and priority [system/athena/athenad.py:109-135]().
*   **Persistence**: The queue is cached in system parameters (`AthenadUploadQueue`) to survive reboots [system/athena/athenad.py:162-182]().
*   **Network Quality of Service**: Athena uses specific Type of Service (ToS) bits (`UPLOAD_TOS = 0x20`) for uploads to prioritize interactive traffic over background data delivery [system/athena/athenad.py:72-86]().

**Diagram: Athena Upload Pipeline**
```mermaid
graph TD
    subgraph "athenad.py Entities"
        A["athenad dispatcher"] -- "add to" --> B["upload_queue (PriorityQueue)"]
        B -- "consumed by" --> C["upload_handler (Thread)"]
        C -- "requests.put" --> E["Azure Blob Storage"]
    end
    subgraph "Storage Entities"
        E -- "success" --> F["setxattr(user.upload)"]
        G["UploadQueueCache"] -- "Params.put" --> H["AthenadUploadQueue"]
    end
```
Sources: [system/athena/athenad.py:94-135](), [system/athena/athenad.py:138-150](), [system/athena/athenad.py:162-182](), [system/athena/athenad.py:191-194]()

---

## Data Pipeline Analytics: Lagd

The data pipeline also includes specialized daemons like `lagd.py` that analyze logged signals in real-time or from logs to estimate system latencies.

*   **Lateral Lag Estimation**: `LateralLagEstimator` uses `masked_normalized_cross_correlation` to compare `desiredCurvature` (from `controlsState`) against actual vehicle yaw rate (from `deviceMotion`) [selfdrive/locationd/lagd.py:55-109](), [selfdrive/locationd/lagd.py:173-180]().
*   **Block Averaging**: Estimates are smoothed over time using `BlockAverage` to ensure stability before being published as `lateralDelay` [selfdrive/locationd/lagd.py:137-171]().

Sources: [selfdrive/locationd/lagd.py:55-109](), [selfdrive/locationd/lagd.py:173-200](), [selfdrive/locationd/test/test_lagd.py:123-135]()

---

# Page: WebRTC and Body Teleop

# WebRTC and Body Teleop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/ui/body/layouts/onroad.py](openpilot/selfdrive/ui/body/layouts/onroad.py)
- [openpilot/selfdrive/ui/layouts/home.py](openpilot/selfdrive/ui/layouts/home.py)
- [openpilot/selfdrive/ui/layouts/onboarding.py](openpilot/selfdrive/ui/layouts/onboarding.py)
- [openpilot/selfdrive/ui/mici/onroad/alert_renderer.py](openpilot/selfdrive/ui/mici/onroad/alert_renderer.py)
- [openpilot/selfdrive/ui/onroad/alert_renderer.py](openpilot/selfdrive/ui/onroad/alert_renderer.py)
- [openpilot/system/athena/athenad.py](openpilot/system/athena/athenad.py)
- [openpilot/system/athena/registration.py](openpilot/system/athena/registration.py)
- [openpilot/system/athena/rpc.py](openpilot/system/athena/rpc.py)
- [openpilot/system/loggerd/uploader.py](openpilot/system/loggerd/uploader.py)
- [openpilot/system/ui/mici_setup.py](openpilot/system/ui/mici_setup.py)
- [openpilot/system/ui/mici_updater.py](openpilot/system/ui/mici_updater.py)
- [openpilot/system/webrtc/device/video.py](openpilot/system/webrtc/device/video.py)
- [openpilot/system/webrtc/helpers.py](openpilot/system/webrtc/helpers.py)
- [openpilot/system/webrtc/tests/test_stream_session.py](openpilot/system/webrtc/tests/test_stream_session.py)
- [openpilot/system/webrtc/webrtcd.py](openpilot/system/webrtc/webrtcd.py)

</details>



This page documents the WebRTC infrastructure in openpilot, specifically the `webrtcd` daemon and its integration with the "comma body" robot for teleoperation. The system enables low-latency, bidirectional streaming of video, audio, and cereal messages between an openpilot device and a web browser.

## Overview of webrtcd

`webrtcd` is an asyncio-based daemon that serves as a WebRTC gateway. It bridges openpilot's internal `msgq` messaging system (cereal) and hardware video encoders to a standard WebRTC `PeerConnection`.

The daemon handles:
1.  **SDP Negotiation**: Processing Session Description Protocol (SDP) offers from clients to establish connections [system/webrtc/webrtcd.py:270-285]().
2.  **Video Streaming**: Wrapping hardware-encoded video streams (H.264) into WebRTC video tracks [system/webrtc/device/video.py:33-49]().
3.  **Data Bridging**: Proxying cereal messages between the device's `PubMaster`/`SubMaster` and WebRTC `DataChannels` [system/webrtc/webrtcd.py:71-138]().
4.  **Bitrate Control**: Dynamically adjusting the video encoder bitrate based on network packet loss reported via RTCP [system/webrtc/webrtcd.py:152-218]().

### Data Flow Architecture

The following diagram illustrates the flow of video data from the cameras and control messages from the browser to the robot's actuators.

**WebRTC Teleop Data Flow**

```mermaid
graph TD
    subgraph "Browser_Client" ["Browser (Client)"]
        UI["Web UI (JS)"]
        DC["RTCDataChannel"]
        VT["Video Element"]
    end

    subgraph "webrtcd_Daemon" ["openpilot Device (webrtcd)"]
        WRTC["webrtcd.py"]
        CIP["CerealIncomingMessageProxy"]
        COP["CerealOutgoingMessageProxy"]
        LSVT["LiveStreamVideoStreamTrack"]
        BC["LivestreamBitrateController"]
    end

    subgraph "openpilot_Services" ["openpilot Services"]
        CAM["loggerd (Encoder)"]
        PM["messaging.PubMaster"]
        SM["messaging.SubMaster"]
        PAR["Params (LivestreamEncoderBitrate)"]
    end

    UI -- "Joystick Input (JSON)" --> DC
    DC -- "Encoded Bytes" --> CIP
    CIP -- "messaging.new_message" --> PM
    PM -- "testJoystick" --> SM
    
    CAM -- "livestreamNarrowRoadEncodeData" --> LSVT
    LSVT -- "EncodedVideoFrame (H264)" --> VT
    
    SM -- "carState" --> COP
    COP -- "JSON.dumps" --> DC
    DC -- "Status Updates" --> UI

    VT -- "getStats (RTCP Fraction Lost)" --> BC
    BC -- "params.put" --> PAR
```

Sources: [system/webrtc/webrtcd.py:71-218](), [system/webrtc/device/video.py:33-101]()

## Cereal Message Proxying

To allow the browser to interact with the vehicle/robot, `webrtcd` provides bidirectional proxying of cereal messages.

### Outgoing Proxy (Device to Browser)
The `CerealOutgoingMessageProxy` class monitors specific cereal services using a `messaging.SubMaster` [system/webrtc/webrtcd.py:72-75](). When new messages arrive, it converts the Cap'n Proto structures to JSON and broadcasts them over the WebRTC `RTCDataChannel` [system/webrtc/webrtcd.py:85-111]().

-   **Key Function**: `to_json()` recursively converts `capnp._DynamicStructReader`, lists, and `bytes` into JSON-serializable formats [system/webrtc/webrtcd.py:85-95]().
-   **Execution**: Managed as an `AsyncTaskRunner`, running an async loop calling `update()` every 10ms [system/webrtc/webrtcd.py:112-122]().

### Incoming Proxy (Browser to Device)
The `CerealIncomingMessageProxy` receives JSON strings from the browser, parses them, and publishes them to the local `msgq` bus using a `messaging.PubMaster` [system/webrtc/webrtcd.py:124-138]().

-   **Dynamic Publishing**: The `DynamicPubMaster` class extends `PubMaster` to lazily create publisher sockets for services requested by the client session only when needed [system/webrtc/webrtcd.py:140-150]().

Sources: [system/webrtc/webrtcd.py:71-150]()

## Video Streaming and Bitrate Control

### Video Tracks
Video tracks are implemented in `LiveStreamVideoStreamTrack`, which inherits from `teleoprtc.tracks.TiciVideoStreamTrack` [system/webrtc/device/video.py:33](). It maps camera types (driver, wideRoad, road) to corresponding "livestream" cereal sockets, such as `livestreamNarrowRoadEncodeData` [system/webrtc/device/video.py:34-38](). 

The `recv()` method waits for encoded frames from the `SubSocket` [system/webrtc/device/video.py:83-96](). It handles keyframe synchronization by monitoring the `V4L2_BUF_FLAG_KEYFRAME` flag and can request keyframes by setting the `LivestreamRequestKeyframe` parameter [system/webrtc/device/video.py:66-68, 92-94]().

### Bitrate Controller
The `LivestreamBitrateController` monitors network conditions via a provided `get_stats` callback [system/webrtc/webrtcd.py:162](). It implements a three-tier bitrate system:
- **Low**: 500,000 bps
- **Med**: 1,500,000 bps
- **High**: 5,000,000 bps (default, configurable via `STREAM_BITRATE` env) [system/webrtc/webrtcd.py:153-154]().

The controller uses the `fraction_lost` field from RTCP reports [system/webrtc/webrtcd.py:203-214](). If the loss rate exceeds the `med_level` (0.05) for `down_samples` intervals, it reduces the bitrate and applies exponential backoff to the recovery time [system/webrtc/webrtcd.py:186-195]().

Sources: [system/webrtc/webrtcd.py:152-218](), [system/webrtc/device/video.py:33-101]()

## Body Teleop UI and Animations

The "comma body" teleoperation interface includes a visual feedback system on the device screen, implemented in `BodyLayout` [selfdrive/ui/body/layouts/onroad.py:20]().

### State Management
The `BodyLayout` class monitors `carState` and `testJoystick` to determine the robot's activity [selfdrive/ui/body/layouts/onroad.py:46-71]().
- **Idle Timeout**: If no significant steering or speed input is detected for 30 seconds, the animation transitions to `INQUISITIVE` [selfdrive/ui/body/layouts/onroad.py:14, 61-62]().
- **Joystick Feedback**: Steering inputs from `testJoystick.axes[1]` trigger directional animation changes (removing specific dots for left/right turns) [selfdrive/ui/body/layouts/onroad.py:69-71, 82-87]().

### Dot Grid Rendering
Animations are rendered as a grid of dots (16 columns x 8 rows) [selfdrive/ui/body/layouts/onroad.py:10-11](). The `FaceAnimator` provides the dot coordinates for states like `ASLEEP`, `NORMAL`, or `SLEEPY` [selfdrive/ui/body/layouts/onroad.py:8, 80]().

Sources: [selfdrive/ui/body/layouts/onroad.py:1-94]()

## Code Entity Map

**System Entity Mapping**

```mermaid
classDiagram
    class WebRTC_Daemon {
        <<Python Daemon>>
        webrtcd.py
        CerealOutgoingMessageProxy
        CerealIncomingMessageProxy
        LivestreamBitrateController
    }
    
    class Video_Pipeline {
        <<Module>>
        video.py
        LiveStreamVideoStreamTrack
        EncodedVideoFrame
    }
    
    class Body_UI {
        <<UI Component>>
        onroad.py
        BodyLayout
        FaceAnimator
    }

    WebRTC_Daemon --> Video_Pipeline : "uses LiveStreamVideoStreamTrack"
    Video_Pipeline --> WebRTC_Daemon : "subscribes to livestream*EncodeData"
    WebRTC_Daemon --> Body_UI : "proxies testJoystick to UI"
```

Sources: [system/webrtc/webrtcd.py:71-218](), [system/webrtc/device/video.py:33-101](), [selfdrive/ui/body/layouts/onroad.py:20-94]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [SConstruct](SConstruct)
- [docs/CARS.md](docs/CARS.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/how-to/connect-to-comma.md](docs/how-to/connect-to-comma.md)
- [docs/how-to/replay-a-drive.md](docs/how-to/replay-a-drive.md)
- [docs/how-to/turn-the-speed-blue.md](docs/how-to/turn-the-speed-blue.md)
- [launch_env.sh](launch_env.sh)
- [launch_openpilot.sh](launch_openpilot.sh)
- [openpilot/cereal/log.capnp](openpilot/cereal/log.capnp)
- [openpilot/common/hardware/comma/__init__.py](openpilot/common/hardware/comma/__init__.py)
- [openpilot/common/hardware/comma/agnos.json](openpilot/common/hardware/comma/agnos.json)
- [openpilot/common/hardware/comma/agnos.py](openpilot/common/hardware/comma/agnos.py)
- [openpilot/common/hardware/comma/all-partitions.json](openpilot/common/hardware/comma/all-partitions.json)
- [openpilot/common/hardware/comma/amplifier.py](openpilot/common/hardware/comma/amplifier.py)
- [openpilot/selfdrive/assets/sounds/dm_critical_max.wav](openpilot/selfdrive/assets/sounds/dm_critical_max.wav)
- [openpilot/selfdrive/car/car_events.py](openpilot/selfdrive/car/car_events.py)
- [openpilot/selfdrive/pandad/__init__.py](openpilot/selfdrive/pandad/__init__.py)
- [openpilot/selfdrive/selfdrived/events.py](openpilot/selfdrive/selfdrived/events.py)
- [openpilot/selfdrive/selfdrived/selfdrived.py](openpilot/selfdrive/selfdrived/selfdrived.py)
- [openpilot/selfdrive/ui/soundd.py](openpilot/selfdrive/ui/soundd.py)
- [openpilot/system/hardware/comma/agnos.json](openpilot/system/hardware/comma/agnos.json)
- [openpilot/system/hardware/tici/agnos.json](openpilot/system/hardware/tici/agnos.json)
- [pyproject.toml](pyproject.toml)
- [system/hardware/tici/agnos.json](system/hardware/tici/agnos.json)
- [tools/setup_dependencies.sh](tools/setup_dependencies.sh)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the openpilot repository. It serves as a technical reference for onboarding engineers to understand the mapping between high-level architectural ideas, ADAS terminology, hardware identifiers, and their exact implementations in code.

---

## 1. Core System & ADAS Terms

*   **AGNOS**: The custom Ubuntu-based immutable operating system designed for comma hardware devices. It manages kernel versions, partition layouts, and system updates.
    *   *Code Reference:* [launch_env.sh:18-20](), [SConstruct:13-13]()
*   **CarParams (CP)**: A Cap'n Proto data structure containing static vehicle-specific parameters, such as vehicle mass, steering ratio, wheel base, and safety configuration models.
    *   *Code Reference:* [openpilot/cereal/log.capnp:4-4](), [openpilot/selfdrive/selfdrived/selfdrived.py:58-58]()
*   **CarState (CS)**: A real-time Cap'n Proto struct that aggregates current vehicle telemetry from CAN messages, including wheel speeds, steering angle, gear position, and button events.
    *   *Code Reference:* [openpilot/cereal/log.capnp:4-4](), [openpilot/selfdrive/selfdrived/selfdrived.py:83-83]()
*   **Fingerprinting**: The process of automatically identifying a vehicle's make, model, and year based on scanned CAN bus traffic or ECU diagnostic firmware version queries.
    *   *Code Reference:* [RELEASES.md:111-112](), [docs/CARS.md:1-5]()
*   **Panda**: The microcontroller-based safety and communication interface hardware that sits between the comma device and the vehicle's CAN buses, enforcing strict physical limits and executing safety checks.
    *   *Code Reference:* [README.md:89-94](), [openpilot/cereal/log.capnp:171-198]()
*   **vEgo**: The estimated longitudinal vehicle speed computed by openpilot based on wheel speeds and sensor fusion.
    *   *Code Reference:* [openpilot/selfdrive/selfdrived/selfdrived.py:10-15]()
*   **vCruise**: The target cruise control speed set by the driver via steering wheel buttons or UI inputs.
    *   *Code Reference:* [RELEASES.md:165-165]()
*   **ACC / ALC**: Adaptive Cruise Control and Automated Lane Centering, representing core longitudinal and lateral automation functions provided by openpilot.
    *   *Code Reference:* [docs/CARS.md:9-10]()

Sources: [launch_env.sh:18-20](), [SConstruct:13-13](), [openpilot/cereal/log.capnp:4-4](), [openpilot/selfdrive/selfdrived/selfdrived.py:58-83](), [RELEASES.md:111-165](), [README.md:89-94](), [docs/CARS.md:1-10]()

---

## 2. Architecture & Messaging Concepts

openpilot relies on a distributed process architecture where individual daemons communicate asynchronously using specialized messaging primitives.

*   **cereal**: The serialization framework built on Cap'n Proto (`pycapnp`) that defines all inter-process message structures, logs, and telemetry schemas.
    *   *Code Reference:* [pyproject.toml:25-25](), [openpilot/cereal/log.capnp:1-12]()
*   **msgq**: A zero-copy shared memory inter-process communication (IPC) messaging layer that powers pub/sub communication between openpilot daemons via `PubMaster` and `SubMaster`.
    *   *Code Reference:* [pyproject.toml:76-76](), [pyproject.toml:158-158]()
*   **VisionIPC (VIPC)**: A zero-copy shared memory mechanism used specifically for streaming high-bandwidth camera frames from `camerad` to perception models like `modeld` and `dmonitoringmodeld`.
    *   *Code Reference:* [openpilot/cereal/visionipc/__init__.py](), [openpilot/selfdrive/selfdrived/selfdrived.py:10-12]()
*   **DBC (Database CAN)**: Database files managed via the `opendbc` submodule that define CAN message layouts, signal bit positions, scaling factors, and multiplexors for vehicle communication.
    *   *Code Reference:* [pyproject.toml:77-77](), [pyproject.toml:159-159]()

### Process Interaction Diagram

"Data flow and messaging topology between daemons"
```mermaid
graph TD
    subgraph "Hardware Layer"
        CAM["camerad"]
        PANDA["pandad"]
    end

    subgraph "IPC Layer"
        MSGQ["msgq (shared memory)"]
        CEREAL["cereal (Cap'n Proto)"]
    end

    subgraph "Process Layer"
        MODELD["modeld"]
        SELFD["selfdrived"]
        UI["ui (pyray)"]
    end

    CAM -- "VisionIPC" --> MODELD
    PANDA -- "carState" --> SELFD
    MODELD -- "modelV2" --> MSGQ
    MSGQ -- "sub/pub" --> CEREAL
    CEREAL --> SELFD
    SELFD -- "onroadEvents" --> UI
```
Sources: [pyproject.toml:25-77](), [openpilot/cereal/log.capnp:1-12](), [openpilot/selfdrive/selfdrived/selfdrived.py:75-98]()

---

## 3. Platform & Hardware Identifiers

openpilot supports several generations of comma hardware platforms and specialized processing modules:

*   **TICI**: Internal codename for the comma three hardware platform (Qualcomm Snapdragon SC8180X).
    *   *Code Reference:* [openpilot/cereal/log.capnp:186-187]()
*   **TIZI**: Internal codename for the comma 3X hardware platform.
    *   *Code Reference:* [openpilot/cereal/log.capnp:188-189]()
*   **MICI**: Internal codename for the comma four hardware platform, featuring alternative layout variants (`MiciMainLayout`) and customized power policies.
    *   *Code Reference:* [openpilot/cereal/log.capnp:189-191](), [RELEASES.md:41-42]()
*   **Chestnut**: Codename for an external AMD GPU module connected to support large-scale neural network models (e.g., 880M parameter driving models).
    *   *Code Reference:* [RELEASES.md:3-5](), [openpilot/selfdrive/selfdrived/selfdrived.py:162-166]()

Sources: [openpilot/cereal/log.capnp:186-191](), [RELEASES.md:3-42](), [openpilot/selfdrive/selfdrived/selfdrived.py:162-166]()

---

## 4. State, Events, and Alert Management

openpilot tracks vehicle and driver state using an explicit state machine and centralized event/alert evaluation pipelines.

*   **StateMachine**: The central logic unit inside `selfdrived` managing transitions between states (`disabled`, `preEnabled`, `enabled`, `softDisabling`).
    *   *Code Reference:* [openpilot/selfdrive/selfdrived/state.py](), [openpilot/selfdrive/selfdrived/selfdrived.py:133-134]()
*   **EventName**: An enumeration defining every recognized system condition, error, or driver action (e.g., `steerOverride`, `pedalPressed`, `carUnrecognized`).
    *   *Code Reference:* [openpilot/cereal/log.capnp:35-144]()
*   **Alert / AlertManager**: The rendering and audio subsystem that evaluates active `Events`, maps them to corresponding `Alert` definitions, and triggers visual UI warnings alongside synthesized audio sounds (`soundd`).
    *   *Code Reference:* [openpilot/selfdrive/selfdrived/events.py:111-133](), [openpilot/selfdrive/selfdrived/alertmanager.py]()

### Natural Language to Code Entity Mapping

"Mapping natural language ADAS events to codebase structures"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_STEER["Driver Steering Override"]
        NL_GEAR["Transmission in Reverse"]
    end

    subgraph "Code Entity Space"
        EV_ENUM["EventName (log.capnp:35)"]
        EV_CLS["Events Class (events.py:52)"]
        AM_MGR["AlertManager (alertmanager.py)"]
    end

    NL_STEER --> EV_ENUM
    NL_GEAR --> EV_ENUM
    EV_ENUM -- "add()" --> EV_CLS
    EV_CLS -- "create_alerts()" --> AM_MGR
```
Sources: [openpilot/cereal/log.capnp:35-144](), [openpilot/selfdrive/selfdrived/events.py:52-133](), [openpilot/selfdrive/selfdrived/selfdrived.py:133-153]()

---

## 5. Machine Learning & Testing Vocabulary

*   **World Model**: A predictive neural network architecture trained to anticipate future driving environment dynamics, utilized for end-to-end (E2E) planning in Experimental Mode.
    *   *Code Reference:* [RELEASES.md:46-48](), [RELEASES.md:62-64]()
*   **Desire**: High-level discrete intent parameters (e.g., lane change left, lane change right, or keep lane) passed as policy inputs to the driving model.
    *   *Code Reference:* [openpilot/selfdrive/modeld/modeld.py:26-30]()
*   **process_replay**: A deterministic regression testing framework that replays recorded segment logs through individual openpilot daemons to verify output parity across code changes.
    *   *Code Reference:* [openpilot/selfdrive/test/process_replay/]()
*   **OpenpilotPrefix**: An environment isolation mechanism utilizing distinct IPC and shared memory prefixes (`COMMA_PREFIX`) to allow multiple parallel test suites or openpilot instances to run concurrently on the same host without cross-talk.
    *   *Code Reference:* [openpilot/common/prefix.py]()

Sources: [RELEASES.md:46-64](), [openpilot/selfdrive/modeld/modeld.py:26-30](), [openpilot/selfdrive/test/process_replay/](), [openpilot/common/prefix.py]()