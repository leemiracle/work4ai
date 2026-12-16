<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 6 Logging and Playback · fetched 2026-11-19 -->

# Logging and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systems/log/CMakeLists.txt](src/systems/log/CMakeLists.txt)
- [src/systems/log/LogPlayback.cc](src/systems/log/LogPlayback.cc)
- [src/systems/log/LogPlayback.hh](src/systems/log/LogPlayback.hh)
- [src/systems/log/LogRecord.cc](src/systems/log/LogRecord.cc)
- [src/systems/log/LogRecord.hh](src/systems/log/LogRecord.hh)
- [test/helpers/EnvTestFixture.hh](test/helpers/EnvTestFixture.hh)
- [test/integration/log_system.cc](test/integration/log_system.cc)
- [test/worlds/log_playback.sdf](test/worlds/log_playback.sdf)
- [test/worlds/log_record_dbl_pendulum.sdf](test/worlds/log_record_dbl_pendulum.sdf)

</details>



This page covers the two system plugins that implement simulation state recording and replaying: `LogRecord` and `LogPlayback`. It also covers the file formats, transport topics, and path resolution rules involved.

For details on how the serialized state format (`SerializedStateMap`, `SerializedStepMap`) is structured, see [State Serialization](#6.3). For the `SceneBroadcaster` system that publishes live state to the GUI, see [Scene Broadcasting](#5.3).

---

## Overview

gz-sim supports recording a full simulation run to disk and replaying it later without re-running physics. Recording is handled by the `LogRecord` system plugin; playback is handled by `LogPlayback`. Both are implemented in `src/systems/log/` and linked via the `gz-sim-log-system` shared library [src/systems/log/CMakeLists.txt:1-7]().

**Recording** subscribes to `gz-transport` topics that carry simulation state and writes them to a SQLite-backed `.tlog` file via `gz::transport::log::Recorder` [src/systems/log/LogRecord.cc:116](). **Playback** reads that file back using `gz::transport::log::Log`, deserializes each message, and injects it into the `EntityComponentManager` every update step [src/systems/log/LogPlayback.cc:92]().

Neither system interacts with the physics engine during playback. The physics system is not loaded at all when a log is played back; `LogPlayback` drives the ECM directly.

---

## System Plugin Reference

### Code Entities

| Class | File | System Interfaces |
|---|---|---|
| `LogRecord` | [src/systems/log/LogRecord.hh:38-43]() | `ISystemConfigure`, `ISystemPreUpdate`, `ISystemPostUpdate` |
| `LogRecordPrivate` | [src/systems/log/LogRecord.cc:68-166]() | Internal data / logic |
| `LogPlayback` | [src/systems/log/LogPlayback.hh:40-45]() | `ISystemConfigure`, `ISystemReset`, `ISystemUpdate` |
| `LogPlaybackPrivate` | [src/systems/log/LogPlayback.cc:55-118]() | Internal data / logic |

Both plugins are registered with `GZ_ADD_PLUGIN` and `GZ_ADD_PLUGIN_ALIAS`:
- `gz::sim::systems::LogRecord` [src/systems/log/LogRecord.cc:36]()
- `gz::sim::systems::LogPlayback` [src/systems/log/LogPlayback.cc:31]()

---

## Log Recording

For details, see [Log Recording](#6.1).

### Activation

`LogRecord` can be activated in two ways:
1.  **SDF plugin element** — add `gz::sim::systems::LogRecord` as a plugin to the world in your SDF file [test/worlds/log_record_dbl_pendulum.sdf:28-30]().
2.  **ServerConfig API** — call `ServerConfig::SetUseLogRecord(true)` and `ServerConfig::SetLogRecordPath(path)`. The server will inject the plugin automatically.

### SDF Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `record_path` | string | `""` | Output directory [src/systems/log/LogRecord.cc:234](). |
| `record_resources` | bool | `false` | Copy mesh and texture files into the log directory [src/systems/log/LogRecord.cc:153](). |
| `record_period` | duration | `0` | Minimum time between state snapshots [src/systems/log/LogRecord.cc:162](). |
| `compress` | bool | `false` | Zip the log directory on shutdown [src/systems/log/LogRecord.cc:156](). |
| `record_topic` | string | — | Additional topics to record [src/systems/log/LogRecord.cc:343](). |

Sources: [src/systems/log/LogRecord.cc:207-246]()

### Output Directory Layout

When recording with `record_path = /path/to/mylog`:
```
/path/to/mylog/
  state.tlog           # SQLite database of all recorded messages
  <model_path>/        # Only present when record_resources=true
    meshes/
```
Sources: [src/systems/log/LogRecord.cc:272-330](), [test/integration/log_system.cc:324-415]()

### What Gets Recorded

`LogRecord::Start()` subscribes two default topics via `gz::transport::log::Recorder`:

| Topic | Message Type | Content |
|---|---|---|
| `/<logdir_basename>/sdf` | `gz.msgs.StringMsg` | Full world SDF string [src/systems/log/LogRecord.cc:326](). |
| `/world/<worldname>/changed_state` | `gz.msgs.SerializedStateMap` | Changed ECM state [src/systems/log/LogRecord.cc:315](). |

Sources: [src/systems/log/LogRecord.cc:296-360]()

### Recording Lifecycle

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LR as "LogRecord"
    participant Clock as "NetworkClock"
    participant SDF as "sdfPub"
    participant State as "statePub"
    participant Rec as "transport::log::Recorder"

    SR->>LR: "PreUpdate(_info, ecm)"
    LR->>Clock: "SetTime(_info.simTime)"

    SR->>LR: "PostUpdate(_info, ecm)"
    LR->>SDF: "Publish(sdfMsg) [once only]"
    LR->>LR: "Check recordPeriod"
    LR->>State: "Publish(stateMsg)"
    State-->>Rec: "captured by Recorder"
    Rec->>Rec: "Write to state.tlog"
```
Sources: [src/systems/log/LogRecord.cc:648-735]()

---

## Log Playback

For details, see [Log Playback](#6.2).

### Activation

Set `ServerConfig::SetLogPlaybackPath(path)` before constructing `Server`. The server injects `LogPlayback` automatically. CLI equivalent: `gz sim --playback /path/to/logdir`.

### Supported Input Formats

- **Directory**: must contain `state.tlog` [src/systems/log/LogPlayback.cc:217]().
- **`.zip` file**: extracted to a temporary directory [src/systems/log/LogPlayback.cc:172-186]().

### Playback Lifecycle

**Initialization (`Configure`):**
1. Resolve `playback_path` from SDF [src/systems/log/LogPlayback.cc:159]().
2. If input is a `.zip`, call `ExtractStateAndResources()` [src/systems/log/LogPlayback.cc:181]().
3. Call `LogPlaybackPrivate::Start(_ecm)` [src/systems/log/LogPlayback.cc:191]().

**`Start(_ecm)`:**
1. Open `state.tlog` via `transport::log::Log::Open()` [src/systems/log/LogPlayback.cc:224]().
2. Establish initial world state using `_ecm.SetState()` [src/systems/log/LogPlayback.cc:262]().
3. Update `components::LogPlaybackStatistics` on the world entity [src/systems/log/LogPlayback.cc:272]().

Sources: [src/systems/log/LogPlayback.cc:200-296]()

### Update Loop

On every `Update()` call, `LogPlayback` queries the `.tlog` for messages and calls `_ecm.SetState()` [src/systems/log/LogPlayback.cc:467-620]().

```mermaid
flowchart TD
    U["LogPlayback::Update(_info, ecm)"]
    CheckDt{"_info.dt < 0?"}
    SeekBack["SeekRewind: remove current entities"]
    QueryBatch["log->QueryMessages(timeRange)"]
    ParseState["ecm.SetState(SerializedStateMap)"]
    CheckEnd{"simTime >= log->EndTime()?"}
    PauseEvent["eventManager->Emit<events::Pause>(true)"]

    U --> CheckDt
    CheckDt -- "yes" --> SeekBack
    CheckDt -- "no" --> QueryBatch
    SeekBack --> QueryBatch
    QueryBatch --> ParseState
    ParseState --> CheckEnd
    CheckEnd -- "yes" --> PauseEvent
```
Sources: [src/systems/log/LogPlayback.cc:467-620]()

---

## Transport Topics and Services

| Topic / Service | Direction | Message Type | Purpose |
|---|---|---|---|
| `/world/<W>/changed_state` | Published | `gz.msgs.SerializedStateMap` | Recorded state [src/systems/log/LogRecord.cc:315](). |
| `/world/<W>/playback/control` | Service | `gz.msgs.LogPlaybackControl` | Seek/rewind control [src/systems/log/LogPlayback.cc:245](). |

Sources: [src/systems/log/LogRecord.cc:308-337](), [src/systems/log/LogPlayback.cc:262-290]()

---

## Single-Instance Enforcement

Both `LogRecord` and `LogPlayback` enforce that only one instance is active per process using a `static bool started` member [src/systems/log/LogRecord.cc:110](), [src/systems/log/LogPlayback.cc:120]().

---

## Relationship to Other Subsystems

```mermaid
flowchart TD
    ECM["EntityComponentManager\necm.ChangedState()"]
    LR["LogRecord\n(ISystemPostUpdate)"]
    LP["LogPlayback\n(ISystemUpdate)"]
    TLOG["state.tlog\n(SQLite)"]
    REC["transport::log::Recorder"]

    ECM -- "read" --> LR
    LR -- "publish" --> REC
    REC -- "write" --> TLOG
    TLOG -- "read" --> LP
    LP -- "SetState()" --> ECM
```
Sources: [src/systems/log/LogRecord.cc:309-315](), [src/systems/log/LogPlayback.cc:140-151]()

---

