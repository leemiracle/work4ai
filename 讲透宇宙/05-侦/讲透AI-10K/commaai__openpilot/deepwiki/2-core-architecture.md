<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 2 Core Architecture · fetched 2026-11-19 -->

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

