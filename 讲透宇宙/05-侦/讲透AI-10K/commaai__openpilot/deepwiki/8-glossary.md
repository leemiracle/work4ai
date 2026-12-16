<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 8 Glossary · fetched 2026-11-19 -->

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